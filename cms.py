"""CMS publication, upload validation, and local SQLite storage."""

from contextlib import closing
from email import policy
from email.parser import BytesParser
from hashlib import sha256
import json
import re
import secrets
import unicodedata
from urllib.parse import parse_qs, urlsplit

from accounts import event
from admin_data import TITLES, row

ADD_LABELS = {
    'content/services': 'New service', 'content/facilities': 'New facility',
    'content/statistics': 'Add a statistic', 'content/news': 'New article',
    'content/careers': 'Add a vacancy', 'content/faqs': 'Add an answer',
    'content/pages': 'New page', 'navigation': 'Add a link',
}
DETAIL_BASE = {'content/services': '/services/', 'content/news': '/news/',
               'content/careers': '/careers/', 'content/pages': '/pages/'}
INDEX_PATHS = {'content/services': '/services', 'content/facilities': '/facilities',
               'content/news': '/news', 'content/careers': '/careers', 'content/faqs': '/faqs',
               'content/statistics': '/'}
IMAGE_SECTIONS = frozenset((*DETAIL_BASE, 'content/facilities', 'content/homepage'))
MAX_IMAGE = 8 * 1024 * 1024
MAX_FORM = MAX_IMAGE + 256 * 1024
MAX_BODY = 32000
MEDIA_ID = re.compile(r'[a-f0-9]{64}\Z')
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*\Z')


class ContentError(ValueError):
    pass


def parse_form(content_type, payload):
    if content_type.startswith('application/x-www-form-urlencoded'):
        return parse_qs(payload.decode('utf-8'), keep_blank_values=True, max_num_fields=24), None
    if not content_type.startswith('multipart/form-data;') or '\r' in content_type or '\n' in content_type:
        raise ContentError('Form encoding is not supported.')
    message = BytesParser(policy=policy.default).parsebytes(
        b'Content-Type: ' + content_type.encode('ascii') + b'\r\nMIME-Version: 1.0\r\n\r\n' + payload)
    if not message.is_multipart() or message.defects:
        raise ContentError('The upload could not be read.')
    values, upload = {}, None
    for count, part in enumerate(message.iter_parts()):
        if count >= 24 or part.is_multipart() or part.defects:
            raise ContentError('The upload form is invalid.')
        name = part.get_param('name', header='content-disposition')
        data = part.get_payload(decode=True) or b''
        filename = part.get_filename()
        if part.get_content_disposition() != 'form-data' or not name:
            raise ContentError('The upload form is invalid.')
        if filename is not None:
            if name != 'image' or upload is not None:
                raise ContentError('Choose one image at a time.')
            if filename:
                upload = (filename, data)
        else:
            values.setdefault(name, []).append(data.decode('utf-8'))
    return values, upload


def image_type(data):
    if len(data) > MAX_IMAGE:
        raise ContentError('Choose an image of 8 MB or less.')
    if (len(data) >= 45 and data.startswith(b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR')
            and data.endswith(b'\x00\x00\x00\x00IEND\xaeB\x60\x82')):
        return 'image/png'
    if len(data) >= 24 and data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'):
        return 'image/jpeg'
    if (len(data) >= 24 and data.startswith(b'RIFF') and data[8:12] == b'WEBP'
            and data[12:16] in {b'VP8 ', b'VP8L', b'VP8X'} and int.from_bytes(data[4:8], 'little') + 8 == len(data)):
        return 'image/webp'
    raise ContentError('Choose a valid JPG, PNG, or WebP image.')


def slug_for(value):
    value = unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', value.lower()).strip('-')[:72].rstrip('-')


class ContentStore:
    def initialize_cms(self, db):
        db.executescript('''
            CREATE TABLE IF NOT EXISTS releases (
                section TEXT NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL,
                PRIMARY KEY (section, key)
            );
            CREATE TABLE IF NOT EXISTS images (
                id TEXT PRIMARY KEY, filename TEXT NOT NULL, type TEXT NOT NULL, data BLOB NOT NULL
            );
            CREATE TABLE IF NOT EXISTS cms_schema (version INTEGER PRIMARY KEY);
        ''')
        db.execute('BEGIN IMMEDIATE')
        if not db.execute('SELECT 1 FROM cms_schema WHERE version = 1').fetchone():
            for section, key, value in db.execute('SELECT section, key, value FROM edits').fetchall():
                item = json.loads(value)
                if not item.get('destination') and section in DETAIL_BASE:
                    item['destination'] = DETAIL_BASE[section] + key
                    value = json.dumps(item)
                    db.execute('UPDATE edits SET value = ? WHERE section = ? AND key = ?', (value, section, key))
                if section != 'media' and item.get('status') in {'Published', 'Archived', 'Shown', 'Hidden'}:
                    db.execute('INSERT OR IGNORE INTO releases VALUES (?, ?, ?)', (section, key, value))
            db.execute('INSERT INTO cms_schema VALUES (1)')

    def content_rows(self, db, route, published=False, overrides=False):
        defaults = {item['key']: item for item in self.defaults.get(route, [])}
        entries = {} if overrides else defaults.copy()
        source = 'releases' if published else 'edits'
        if route == 'media' and not published:
            for image_id, filename in db.execute('SELECT id, filename FROM images ORDER BY rowid DESC'):
                key = 'upload:' + image_id
                entries[key] = {**row(key, filename, status='Uploaded', destination=f'/admin/media/file/{image_id}'),
                                'image_id': image_id}
        for key, value in db.execute(f'SELECT key, value FROM {source} WHERE section = ? ORDER BY rowid', (route,)):
            item = json.loads(value)
            entries[key] = {**defaults.get(key, {}), **item}
        return list(entries.values())

    def records(self, route, published=False, overrides=False):
        with closing(self.connect()) as db:
            return self.content_rows(db, route, published, overrides)

    @staticmethod
    def write_record(db, route, item, release=False, actor=None):
        value = json.dumps(item)
        db.execute('INSERT INTO edits VALUES (?, ?, ?) ON CONFLICT(section, key) '
                   'DO UPDATE SET value = excluded.value', (route, item['key'], value))
        if release:
            if item['status'] == 'Archived':
                value = json.dumps({field: item[field] for field in ('key', 'status', 'destination')})
            db.execute('INSERT INTO releases VALUES (?, ?, ?) ON CONFLICT(section, key) '
                       'DO UPDATE SET value = excluded.value', (route, item['key'], value))
        event(db, f'{TITLES[route]}: {item["status"]}', actor)

    @staticmethod
    def file_upload(db, upload):
        filename, data = upload
        mime = image_type(data)
        image_id = sha256(data).hexdigest()
        name = filename.replace('\\', '/').rsplit('/', 1)[-1][:180] or 'Photograph'
        db.execute('INSERT OR IGNORE INTO images VALUES (?, ?, ?, ?)', (image_id, name, mime, data))
        return image_id

    def upload_photo(self, upload, actor=None):
        if not upload:
            raise ContentError('Choose an image to upload.')
        with closing(self.connect()) as db, db:
            self.file_upload(db, upload)
            event(db, 'Media: image uploaded', actor)

    def get_image(self, key, public):
        if not MEDIA_ID.fullmatch(key):
            return None
        with closing(self.connect()) as db:
            if public and not db.execute('''
                SELECT 1 FROM releases WHERE json_extract(value, '$.status') = 'Published'
                AND json_extract(value, '$.image_id') = ? LIMIT 1
            ''', (key,)).fetchone():
                return None
            return db.execute('SELECT type, data FROM images WHERE id = ?', (key,)).fetchone()

    def delete_photo(self, key, actor=None):
        image_id = key.removeprefix('upload:')
        if not key.startswith('upload:') or not MEDIA_ID.fullmatch(image_id):
            raise ContentError('Choose an uploaded image.')
        with closing(self.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            for table in ('edits', 'releases'):
                if db.execute(f"SELECT 1 FROM {table} WHERE section != 'media' AND json_extract(value, '$.image_id') = ? "
                              "AND (? = 'edits' OR json_extract(value, '$.status') != 'Archived') LIMIT 1",
                              (image_id, table)).fetchone():
                    raise ContentError('This image is attached to a draft or published item. Remove the attachment first.')
            if not db.execute('DELETE FROM images WHERE id = ?', (image_id,)).rowcount:
                raise ContentError('This image is no longer available.')
            db.execute("DELETE FROM edits WHERE section = 'media' AND key = ?", (key,))
            event(db, 'Media: unused image deleted', actor)

    def resolve_image(self, db, item, chosen, upload):
        if upload:
            item.update(image_id=self.file_upload(db, upload), original_image='')
        elif chosen == 'none':
            item.update(image_id='', original_image='')
        elif chosen and chosen != 'keep':
            media = next((entry for entry in self.content_rows(db, 'media') if entry['key'] == chosen), None)
            if media is None:
                raise ContentError('Choose an image from the media library.')
            item.update(image_id=media.get('image_id', ''), original_image='' if media.get('image_id') else media['destination'])
            item['alt'] = item['alt'] or media['body']

    def update_content(self, route, values, upload, actor=None):
        field = lambda name: values.get(name, [''])[0].strip()
        key = 'hero' if route == 'content/homepage' else field('key')
        action = field('intent') or 'publish'
        with closing(self.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            current = {item['key']: item for item in self.content_rows(db, route)}
            previous = current.get(key)
            if action == 'unpublish':
                if route not in ADD_LABELS or route == 'navigation' or not previous:
                    raise ContentError('This item cannot be unpublished.')
                self.write_record(db, route, {**previous, 'status': 'Archived'}, release=True, actor=actor)
                return
            if action not in {'draft', 'publish'}:
                raise ContentError('Choose Save draft or Publish.')
            title, body, content, alt = (field(name) for name in ('title', 'body', 'content', 'alt'))
            if not title or len(title) > 240 or len(body) > MAX_BODY or len(content) > MAX_BODY or len(alt) > 240:
                raise ContentError('Check the required fields and their lengths.')
            if route == 'content/homepage' and len(body) > 600:
                raise ContentError('Use 600 characters or fewer for the homepage description.')
            if key and not previous and route != 'content/homepage':
                raise ContentError('This item is no longer available.')
            if not previous and route not in ADD_LABELS and route != 'content/homepage':
                raise ContentError('This section does not allow new items.')

            item = dict(previous or row(key, title))
            if not previous and route in DETAIL_BASE:
                slug = field('slug') or slug_for(title)
                if len(slug) > 72 or not SLUG.fullmatch(slug):
                    raise ContentError('Use a URL slug with lower-case letters, numbers and hyphens.')
                if slug in current:
                    raise ContentError('This URL slug is already in use.')
                item.update(key=slug, destination=DETAIL_BASE[route] + slug)
            elif not previous and route in ADD_LABELS:
                item.update(key=secrets.token_hex(8), destination=INDEX_PATHS.get(route, ''))

            item.update(title=title, body=body, status='Draft' if action == 'draft' else 'Published')
            if route == 'content/services':
                item['content'] = content
            if route in DETAIL_BASE:
                meta_title, meta_description = field('meta_title'), field('meta_description')
                if len(meta_title) > 150 or len(meta_description) > 320:
                    raise ContentError('Search title and description exceed the allowed length.')
                item.update(meta_title=meta_title, meta_description=meta_description)
            if route in IMAGE_SECTIONS:
                item['alt'] = alt
                self.resolve_image(db, item, field('media'), upload)
            elif upload:
                raise ContentError('This section does not accept image uploads.')
            if route == 'navigation':
                path = field('destination') or item['destination']
                parts = urlsplit(path)
                if (not path.startswith('/') or path.startswith('//') or '\\' in path or
                        parts.netloc or parts.scheme or len(path) > 240 or any(ch.isspace() for ch in path)):
                    raise ContentError('Use a local link such as /about or /pages/terminal-guide.')
                item.update(destination=path, body=path, status='Hidden' if field('status') == 'Hidden' else 'Shown',
                            original_destination=item.get('original_destination', item['destination']))
            if route == 'media':
                item['status'] = previous['status']
            self.write_record(db, route, item, release=(action == 'publish' and route != 'media'), actor=actor)


def item_image(item, private=False):
    if item.get('image_id'):
        return ('/admin/media/file/' if private else '/cms-media/') + item['image_id']
    return item.get('original_image', '')
