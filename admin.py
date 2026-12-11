"""Local Focus CFS admin preview. The production service is never called."""

from contextlib import closing, contextmanager
from contextvars import ContextVar
from html import escape
import secrets
import sqlite3
from urllib.parse import quote

from accounts import COOKIE, Accounts, AccountError, PASSWORD_MAX, PASSWORD_MIN, ROLES, SESSION_SECONDS, can_visit
from admin_data import (
    EDITOR_FIELDS, GROUPS, HERO_DESCRIPTION, HERO_TITLE, LEAD_COLUMNS, LEADS, TITLES,
    row, seed,
)
from cms import ADD_LABELS, DETAIL_BASE, IMAGE_SECTIONS, MAX_BODY, ContentError, ContentStore, item_image
from public_cms import preview as preview_public_item


LOGO = '/_next/static/immutable/media/focus-mark.1ecu3kmpn1il2.png'
ICONS = {'gauge': '◴', 'home': '⌂', 'box': '◇', 'building': '▥', 'chart': '▥',
         'file': '▤', 'briefcase': '▣', 'message': '▱', 'image': '▧', 'search': '⌕',
         'inbox': '▾', 'trend': '⌁', 'target': '◎', 'links': '∞', 'users': '♙',
         'shield': '⬡', 'list': '☷', 'gear': '⚙'}


def link(path, label, css=''):
    return f'<a class="{css}" href="{escape(path, quote=True)}">{escape(label)}</a>'


def input_field(name, label, value='', multiline=False, limit=240, required=True):
    constraint = f'maxlength="{limit}"' + (' required' if required else '')
    if multiline:
        field = f'<textarea name="{name}" {constraint} rows="4">{escape(value)}</textarea>'
    else:
        field = f'<input name="{name}" {constraint} value="{escape(value, quote=True)}">'
    return f'<label>{escape(label)}{field}</label>'


def password_fields(required=True):
    constraint = ' required' if required else ''
    return (f'<label>New password<input type="password" name="password" autocomplete="new-password" '
            f'minlength="{PASSWORD_MIN}" maxlength="{PASSWORD_MAX}"{constraint}></label>'
            f'<label>Confirm password<input type="password" name="confirmation" autocomplete="new-password" '
            f'maxlength="{PASSWORD_MAX}"{constraint}></label>')


def role_field(selected):
    options = ''.join(f'<option value="{key}"{" selected" if key == selected else ""}>{title}</option>'
                      for key, (title, _) in ROLES.items())
    return f'<label>Role<select name="role">{options}</select></label>'


def table(columns, rows):
    heading = ''.join(f'<th scope="col">{escape(label)}</th>' for label in columns)
    body = ''.join('<tr>' + ''.join(f'<td>{value}</td>' for value in values) + '</tr>' for values in rows)
    if not body:
        body = f'<tr><td colspan="{len(columns)}" class="empty">No records to display.</td></tr>'
    return f'<div class="table-wrap"><table><thead><tr>{heading}</tr></thead><tbody>{body}</tbody></table></div>'


def plate(title, body):
    return f'<section class="card"><h2>{escape(title)}</h2>{body}</section>'


def badge(status):
    return f'<span class="badge">{escape(status)}</span>'


def chart(values, label):
    peak = max(values)
    bars = ''.join(f'<i style="--height:{max(2, round(v * 100 / peak))}%" title="{v}"></i>' for v in values)
    return f'<div class="chart" role="img" aria-label="{escape(label)}">{bars}</div>'


def metric(label, value, foot):
    return f'<div class="card metric"><span>{label}</span><strong>{value}</strong><small>{foot}</small></div>'


def head(title, body_class=''):
    return (f'<!doctype html><html lang="en-KE"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{escape(title)} | Focus CFS Admin</title>'
            f'<link rel="stylesheet" href="/_archive/admin.css"></head><body class="{body_class}">')


class AdminPreview(ContentStore):
    def __init__(self, database, site, manifest, *, cookie_name=COOKIE, secure_cookies=False):
        self.database = database
        self.csrf = secrets.token_urlsafe(24)
        self.request_user = ContextVar('focus_admin_session', default=None)
        self.defaults = seed(site, manifest)
        with closing(self.connect()) as db, db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS edits (
                    section TEXT NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL,
                    PRIMARY KEY (section, key)
                );
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY, at TEXT NOT NULL, what TEXT NOT NULL
                );
            ''')
            self.initialize_cms(db)
        self.accounts = Accounts(self.connect, cookie_name=cookie_name, secure_cookies=secure_cookies)

    def connect(self):
        return sqlite3.connect(self.database)

    @contextmanager
    def request_session(self, headers):
        session = self.accounts.session(headers)
        token = self.request_user.set(session)
        try:
            yield session
        finally:
            self.request_user.reset(token)

    def public_content(self):
        output = {key: self.records(section, published=True, overrides=True) for key, section in (
            ('hero', 'content/homepage'), ('navigation', 'navigation'), ('seo', 'seo'),
            ('statistics', 'content/statistics'), ('services', 'content/services'))}
        initial_nav = {item['key']: item['destination'] for item in self.defaults['navigation']}
        navigation = []
        for item in output['navigation']:
            if item['status'] != 'Hidden':
                navigation.append(item)
            elif item['key'] in initial_nav:
                old_path = initial_nav[item['key']]
                navigation.append(dict(key=item['key'], status='Hidden', destination=old_path, original_destination=old_path))
        output['navigation'] = navigation
        if output['statistics']:
            output['statistics'] = [item for item in self.records('content/statistics', published=True)
                                    if item['status'] == 'Published'] + [{'status': 'Managed'}]
        for key in ('hero', 'services'):
            output[key] = [
                {**{field: item.get(field, '') for field in ('key', 'status', 'destination')},
                 **({'title': item['title'], 'body': item['body'], 'image': item_image(item),
                     'alt': item.get('alt', '')} if item['status'] == 'Published' else {})}
                for item in output[key]
            ]
        return output

    def hidden(self, name, value):
        return f'<input type="hidden" name="{name}" value="{escape(value, quote=True)}">'

    def form(self, action, body, css='', multipart=False):
        encoding = ' enctype="multipart/form-data"' if multipart else ''
        session = self.request_user.get()
        csrf = session.csrf if session else self.csrf
        return f'<form method="post" action="{action}" class="{css}"{encoding}>{self.hidden("csrf", csrf)}{body}</form>'

    def auth_page(self, title, description, action, fields, message=''):
        note = f'<p class="notice" role="alert">{escape(message)}</p>' if message else ''
        return (head(title, 'login-page') + f'<main class="login-card card"><img src="{LOGO}" alt="">'
                f'<p class="eyebrow">Focus CFS</p><h1>{title}</h1><p class="muted">{description}</p>' + note +
                self.form(action, fields, 'stack') + link('/', 'Back to public site') + '</main></body></html>')

    def login(self, message='', email=''):
        fields = (f'<label>Email<input type="email" name="email" maxlength="254" autocomplete="username" '
                  f'value="{escape(email, quote=True)}" required autofocus></label>'
                  f'<label>Password<input type="password" name="password" maxlength="{PASSWORD_MAX}" '
                  'autocomplete="current-password" required></label><button class="primary">Sign in</button>')
        return self.auth_page('Sign in to admin', 'Use your CMS account email and password.', '/admin/login', fields, message)

    def chrome(self, route, content, saved=False, title=None):
        title = title or TITLES[route]
        user = self.request_user.get().user
        navigation = []
        for group, links in GROUPS:
            items = []
            for key, label, icon in links:
                if not can_visit(user.role, key):
                    continue
                current = ' aria-current="page"' if route == key else ''
                items.append(f'<li><a href="/admin/{key}"{current}><span aria-hidden="true">{ICONS[icon]}</span>{label}</a></li>')
            heading = f'<h2 class="eyebrow">{group}</h2>' if group else ''
            if items:
                navigation.append(heading + '<ul>' + ''.join(items) + '</ul>')
        logout = self.form('/admin/logout', '<button type="submit">Sign out</button>')
        message = {'publish': 'Published to the local site.', 'draft': 'Draft saved.', 'unpublish': 'Unpublished from the local site.',
                   'upload': 'Image uploaded.', 'saved': 'Changes saved.'}.get(saved, '')
        notice = f'<p class="notice" role="status">{message}</p>' if message else ''
        return (
            head(title) + '<input class="sidebar-toggle" type="checkbox" id="sidebar-toggle">'
            '<aside class="sidebar"><a class="brand" href="/admin/dashboard">'
            f'<img src="{LOGO}" alt=""><span><strong>Focus CFS</strong><small>Website platform</small></span></a>'
            '<nav aria-label="Admin navigation">' + ''.join(navigation) + '</nav>'
            f'<div class="account"><span class="avatar">{escape(user.name[0].upper())}</span>'
            f'<div class="account-ident"><strong>{escape(user.name)}</strong><small>{ROLES[user.role][0]}</small>'
            f'{link("/admin/account", "My account")}</div>{logout}</div></aside>'
            '<div class="workspace"><header class="topbar">'
            '<label for="sidebar-toggle" title="Toggle sidebar">☰<span class="sr-only">Toggle sidebar</span></label>'
            f'<strong>{escape(title)}</strong>{link("/", "View public site ↗", "public-link")}</header>'
            f'<main>{notice}{content}</main></div></body></html>'
        )

    def dashboard(self):
        user = self.request_user.get().user
        greeting = f'<p class="eyebrow">Dashboard</p><h1>Welcome back, {escape(user.name)}.</h1>'
        if user.role != 'admin':
            links = []
            for route, label in (('content/pages', 'Manage pages'), ('media', 'Browse media'), ('leads/quotes', 'View quotes'),
                                 ('analytics', 'View analytics')):
                if can_visit(user.role, route):
                    links.append(link('/admin/' + route, label))
            return greeting + plate(ROLES[user.role][0], '<div class="quick-links">' + ''.join(links) + '</div>')
        metrics = ''.join([
            metric('Quote requests', '3', 'Sample activity'), metric('Contact messages', '2', 'Sample activity'),
            metric('Tracking enquiries', '1', 'Sample activity'), metric('Waiting for a reply', '3', 'Across the sample inboxes'),
        ])
        latest = table(('Reference', 'Form', 'Status', 'Received'),
                       [(link(f'/admin/leads/submissions/{r[0]}', r[0]), escape(r[1]), badge(r[2]), escape(r[3]))
                        for r in LEADS['leads/submissions']])
        pipeline = table(('Status', 'Quotes'), [('New', '1'), ('In review', '1'), ('Closed', '1')])
        return (greeting +
                '<p class="intro">Review website content and the sample enquiry activity.</p>'
                '<div class="section-heading"><div><h2>Enquiries</h2><p>Sample activity for the local preview.</p></div>'
                + link('/admin/leads/quotes', 'All quotes →') + '</div>'
                f'<div class="metrics">{metrics}</div>' + plate('Latest enquiries', latest) +
                '<div class="split">' + plate('Quote pipeline', pipeline) + self.traffic_card('Traffic') + '</div>' +
                plate('Content', '<div class="quick-links">' + link('/admin/content/homepage', 'Edit homepage →') +
                      link('/admin/content/services', 'Review services →') + link('/admin/media', 'Browse media →') + '</div>'))

    def image_fields(self, item):
        image = item_image(item, private=True)
        existing = f'<img class="thumbnail" src="{escape(image, quote=True)}" alt="{escape(item.get("alt", ""), quote=True)}">' if image else ''
        options = ''.join(f'<option value="{escape(entry["key"], quote=True)}">{escape(entry["title"])}</option>'
                          for entry in self.records('media'))
        return (existing + '<label>Image from the media library<select name="media">'
                '<option value="keep">Keep current image</option><option value="none">No image</option>' + options +
                '</select></label><label>Or upload an image (JPG, PNG, WebP; 8 MB max)'
                '<input type="file" name="image" accept="image/jpeg,image/png,image/webp"></label>' +
                input_field('alt', 'Image alt text', item.get('alt', ''), required=False))

    def publish_buttons(self, unpublish=False):
        actions = '<button name="intent" value="draft">Save draft</button>'
        if self.request_user.get().user.role == 'editor':
            return actions
        actions += '<button name="intent" value="publish" class="primary">Publish</button>'
        if unpublish:
            actions += '<button name="intent" value="unpublish" class="text-danger" formnovalidate>Unpublish</button>'
        return f'<div class="editor-actions">{actions}</div>'

    def editor(self, route, item, is_live=False):
        first, second = EDITOR_FIELDS[route]
        fields = self.hidden('key', item['key']) + input_field('title', first, item['title'])
        if route in DETAIL_BASE and not item['key']:
            fields += input_field('slug', 'URL slug (optional)', item.get('slug', ''), limit=72, required=False)
        if route != 'navigation':
            fields += input_field('body', second, item['body'], multiline=True, limit=MAX_BODY, required=False)
        if route == 'content/services':
            fields += input_field('content', 'Service page content', item.get('content', ''), multiline=True, limit=MAX_BODY, required=False)
        if route in DETAIL_BASE:
            fields += '<small class="muted">Use blank lines between paragraphs. Start a heading with ## or a bullet with -.</small>'
            fields += input_field('meta_title', 'Search title (optional)', item.get('meta_title', ''), limit=150, required=False)
            fields += input_field('meta_description', 'Search description (optional)', item.get('meta_description', ''), limit=320, required=False)
        if route in IMAGE_SECTIONS:
            fields += self.image_fields(item)
        if route == 'navigation':
            fields += input_field('destination', 'Link path', item['destination'])
            options = ''.join(f'<option{" selected" if status == item["status"] else ""}>{status}</option>' for status in ('Shown', 'Hidden'))
            fields += f'<label>Visibility<select name="status">{options}</select></label>'
        fields += ('<button class="primary">Save changes</button>' if route in {'seo', 'media', 'navigation'}
                   else self.publish_buttons(is_live))
        return self.form(f'/admin/{route}', fields, 'stack editor', multipart=route in IMAGE_SECTIONS)

    def collection(self, route, invalid=None):
        title = TITLES[route]
        rows = []
        live = {item['key'] for item in self.records(route, published=True) if item['status'] in {'Published', 'Shown'}}
        for item in self.records(route):
            destination = item['destination']
            is_live = item['key'] in live
            preview = link(destination, 'Open public page') if destination and is_live and route != 'media' else ''
            if route in ADD_LABELS and route != 'navigation':
                preview += link(f'/admin/preview?section={quote(route)}&key={quote(item["key"])}', 'Preview editor content')
            if route == 'media':
                preview = f'<img class="thumbnail" src="{escape(destination, quote=True)}" alt="{escape(item["body"], quote=True)}">'
                if item.get('image_id') and self.request_user.get().user.role != 'editor':
                    removal = self.hidden('key', item['key']) + '<button class="text-danger">Delete unused image</button>'
                    preview += self.form('/admin/media/delete', removal)
            invalid_item = invalid is not None and invalid['key'] == item['key']
            edited = {**item, **invalid} if invalid_item else item
            status = 'Draft changes · live' if item['status'] == 'Draft' and is_live else item['status']
            detail = (f'<details{" open" if invalid_item else ""}><summary><strong>{escape(item["title"])}</strong>{badge(status)}</summary>'
                      f'<div class="item-body">{preview}{self.editor(route, edited, is_live)}</div></details>')
            rows.append(detail)
        add = ''
        if route in ADD_LABELS:
            open_new = invalid is not None and not invalid['key']
            new = {**row('', '', status='Draft'), **(invalid if open_new else {})}
            add = (f'<details class="add-record"{" open" if open_new else ""}><summary><strong>{ADD_LABELS[route]}</strong></summary>'
                   f'<div class="item-body">{self.editor(route, new)}</div></details>')
        elif route == 'media':
            fields = ('<label>Image file<input type="file" name="image" accept="image/jpeg,image/png,image/webp" required></label>'
                      '<button class="primary">Upload image</button>')
            add = '<details class="add-record"><summary><strong>Upload an image</strong></summary><div class="item-body">' + self.form('/admin/media/upload', fields, 'stack editor', multipart=True) + '</div></details>'
        hint = ('Edits to labels and visibility appear in the public header.' if route == 'navigation' else
                'Page title and description changes appear on the local site.' if route == 'seo' else
                'Upload and reuse photos across the site.' if route == 'media' else
                'Save a draft and preview your changes.' if self.request_user.get().user.role == 'editor' else
                'Save a draft to keep working, or publish the item to the local site.')
        return f'<h1>{title}</h1><p class="intro">{hint}</p><div class="card records">{add}{"".join(rows)}</div>'

    def homepage(self, invalid=None):
        item = next(iter(self.records('content/homepage')), row('hero', HERO_TITLE, HERO_DESCRIPTION))
        item = {**item, **(invalid or {})}
        fields = (input_field('title', 'Headline', item['title'], multiline=True) +
                  input_field('body', 'Description', item['body'], multiline=True, limit=600) +
                  self.image_fields(item) + self.publish_buttons())
        sections = ('Statistics band', 'Trust introduction', 'Services', 'Cargo workflow', 'Facilities showcase',
                    'Security band', 'Regional reach', 'Why Focus CFS', 'Call to action')
        captured = ''.join(f'<div><strong>{label}</strong>{badge("Shown")}</div>' for label in sections)
        return ('<h1>Homepage</h1><p class="intro">Edit the hero shown on the local public homepage.</p>' +
                plate('Hero', self.form('/admin/content/homepage', fields, 'stack editor', multipart=True) +
                      '<div class="quick-links">' + link('/', 'View homepage') +
                      link('/admin/preview?section=content/homepage&key=hero', 'Preview editor content') + '</div>') +
                plate('Homepage sections', f'<div class="section-list">{captured}</div>'))

    def leads(self, route, query, key=''):
        title = TITLES[route]
        columns = LEAD_COLUMNS[route]
        if key:
            values = next((record for record in LEADS[route] if record[0] == key), None)
            if values is None:
                return None
            return f'<h1>{escape(key)}</h1><p class="intro">Sample submission</p>' + plate(
                title, '<dl>' + ''.join(f'<dt>{escape(k)}</dt><dd>{escape(v)}</dd>' for k, v in zip(columns, values)) + '</dl>')
        q = query.get('q', [''])[0][:120]
        records = [values for values in LEADS[route] if q.casefold() in ' '.join(values).casefold()]
        status = columns.index('Status')
        rendered = [[link(f'/admin/{route}/{quote(values[0])}', values[0])] +
                    [badge(v) if i == status else escape(v) for i, v in enumerate(values) if i] for values in records]
        search = ('<form class="search" method="get"><label><span class="sr-only">Search records</span>'
                  f'<input type="search" name="q" placeholder="Search reference, name or status" value="{escape(q, quote=True)}"></label>'
                  '<button>Search</button></form>')
        return f'<h1>{title}</h1><p class="intro">Sample records for checking the lead workflow.</p>{search}' + table(columns, rendered)

    def traffic_card(self, title):
        return plate(title, chart((5, 10, 9, 13, 8, 14, 17, 10, 15, 18, 13, 15, 19, 16, 11, 21, 18, 23, 17, 20, 25, 22),
                                  'Sample daily traffic'))

    def analytics(self, route):
        title = TITLES[route]
        intro = f'<h1>{title}</h1><p class="intro">Sample reporting for the last 30 days.</p>'
        if route == 'analytics/conversions':
            return intro + plate('The path to a quote', table(('Stage', 'Count'), [
                ('Visited the site', '640'), ('Looked at a service', '190'), ('Clicked through', '62'),
                ('Started a quote', '24'), ('Submitted a quote', '3')])) + plate('Where enquiries came from',
                table(('Source', 'Enquiries'), [('Direct', '3'), ('Search', '2'), ('Referral', '1')]))
        metrics = '<div class="metrics">' + metric('Visitors', '420', 'Sample total') + metric('Page views', '640', 'Sample total') + '</div>'
        pages = plate('Most-read pages', table(('Page', 'Views'), [('/', '284'), ('/services', '126'), ('/contact', '74')]))
        sources = plate('Sources', table(('Source', 'Visitors'), [('Direct', '232'), ('Search', '153'), ('Referral', '35')]))
        return intro + metrics + self.traffic_card('Visitors by day' if route == 'analytics' else 'Page views by day') + '<div class="split">' + sources + pages + '</div>'

    def user_settings(self):
        user = self.request_user.get().user
        fields = (f'<label>Current password<input type="password" name="current_password" maxlength="{PASSWORD_MAX}" '
                  'autocomplete="current-password" required></label>' + password_fields() +
                  '<button class="primary">Change password</button>')
        return (f'<h1>My account</h1><p class="intro">{escape(user.email)} · {ROLES[user.role][0]}</p>' +
                plate('Change password', self.form('/admin/account', fields, 'stack editor')))

    def manage_users(self):
        viewer = self.request_user.get().user
        fields = (input_field('name', 'Name', limit=100) +
                  '<label>Email<input type="email" name="email" maxlength="254" required></label>' +
                  role_field('editor') + password_fields() + '<button class="primary">Add user</button>')
        create = plate('Add a user', self.form('/admin/users', fields, 'stack editor'))
        entries = []
        for user in self.accounts.users():
            identity = f'<strong>{escape(user.name)}</strong><br><span class="muted">{escape(user.email)}</span>'
            if user.id == viewer.id:
                actions = link('/admin/account', 'My account')
            else:
                options = ''.join(f'<option value="{value}"{" selected" if value == user.active else ""}>{label}</option>'
                                  for value, label in ((1, 'Active'), (0, 'Disabled')))
                change = (self.hidden('user_id', str(user.id)) + role_field(user.role) +
                          f'<label>Status<select name="active">{options}</select></label>' +
                          '<p class="muted">Enter a new password to reset this user’s password.</p>' +
                          password_fields(required=False) + '<button class="primary">Save account</button>')
                actions = '<details><summary>Manage</summary>' + self.form('/admin/users', change, 'stack editor') + '</details>'
            entries.append((identity, ROLES[user.role][0], badge('Active' if user.active else 'Disabled'),
                            escape(user.last_sign_in or 'Never'), actions))
        return create + plate('Accounts', table(('Name', 'Role', 'Status', 'Last sign-in (UTC)', 'Actions'), entries))

    def system(self, route):
        if route == 'users':
            body = self.manage_users()
        elif route == 'roles':
            body = table(('Role', 'Access'), ROLES.values())
        elif route == 'audit-log':
            with closing(self.connect()) as db:
                events = db.execute('SELECT at, actor, what FROM events ORDER BY id DESC LIMIT 100').fetchall()
            body = table(('When (UTC)', 'Who', 'What'),
                         [(escape(at), escape(actor or 'Local access code'), escape(what)) for at, actor, what in events])
        else:
            body = plate('Local archive', '<p>Public pages and the admin preview share this server. Preview edits are stored locally.</p>' + link('/', 'View public site →'))
        return f'<h1>{TITLES[route]}</h1>{body}'

    def route_content(self, route, query, key):
        if route in LEADS:
            return self.leads(route, query, key)
        if key:
            return None
        if route in EDITOR_FIELDS:
            return self.collection(route)
        if route == 'content/homepage':
            return self.homepage()
        if route == 'dashboard':
            return self.dashboard()
        if route.startswith('analytics'):
            return self.analytics(route)
        return self.system(route) if route in TITLES else None

    def route(self, path):
        route = path.removeprefix('/admin/').strip('/')
        if route in TITLES:
            return route, ''
        parent, _, end = route.rpartition('/')
        return (parent, end) if parent in LEADS else ('', '')

    def get(self, path, query):
        session = self.request_user.get()
        if path == '/admin/login':
            if session:
                return self.redirect('/admin/dashboard')
            if not self.accounts.ready():
                return 200, {}, self.login('Ask your deployment administrator to seed the first account.')
            return 200, {}, self.login('Password changed. Sign in with your new password.' if 'changed' in query else '')
        if not session:
            return self.redirect('/admin/login')
        user = session.user
        if path == '/admin':
            return self.redirect('/admin/dashboard')
        if path == '/admin/account':
            return 200, {}, self.chrome('dashboard', self.user_settings(), title='My account')
        if path == '/admin/preview':
            if not can_visit(user.role, 'preview'):
                return self.forbidden()
            section = query.get('section', [''])[0]
            if section == 'content/homepage' or section in (ADD_LABELS.keys() - {'navigation'}):
                body = preview_public_item(self, section, query.get('key', [''])[0])
                if body is not None:
                    return 200, {}, body
            return 404, {}, self.chrome('dashboard', '<h1>Preview unavailable</h1>')
        route, key = self.route(path)
        if route and not can_visit(user.role, route):
            return self.forbidden()
        content = self.route_content(route, query, key)
        if content is None:
            return 404, {}, self.chrome('dashboard', '<h1>Page unavailable</h1>')
        return 200, {}, self.chrome(route, content, query.get('saved', [''])[0], key or None)

    def forbidden(self):
        return 403, {}, self.chrome('dashboard', '<h1>Access denied</h1><p>Your role does not have access to this action.</p>')

    def post(self, path, values, upload=None):
        field = lambda name: values.get(name, [''])[0]
        session = self.request_user.get()
        expected = session.csrf if session else self.csrf
        if not secrets.compare_digest(field('csrf').encode(), expected.encode()):
            return 403, {}, self.login('Refresh the page before trying again.')
        if path == '/admin/login':
            if session:
                return self.redirect('/admin/dashboard')
            if not self.accounts.allow_attempt():
                return 429, {'Retry-After': '60'}, self.login('Too many attempts. Try again in a minute.')
            signed_in = self.accounts.sign_in(field('email'), field('password'))
            if not signed_in:
                return 401, {}, self.login('The email or password is incorrect.', field('email'))
            return self.redirect('/admin/dashboard', self.accounts.cookie(signed_in.token, SESSION_SECONDS))
        if not session:
            return self.redirect('/admin/login')
        user = session.user
        if path == '/admin/logout':
            self.accounts.sign_out(session.token)
            return self.redirect('/admin/login', self.accounts.cookie())

        if path == '/admin/account':
            try:
                self.accounts.change_password(user, field('current_password'), field('password'), field('confirmation'))
            except AccountError as error:
                notice = f'<p class="notice" role="alert">{escape(str(error))}</p>'
                return 400, {}, self.chrome('dashboard', notice + self.user_settings(), title='My account')
            self.accounts.sign_out(session.token)
            return self.redirect('/admin/login?changed=1', self.accounts.cookie())

        if path == '/admin/users':
            if user.role != 'admin':
                return self.forbidden()
            try:
                if field('user_id'):
                    self.accounts.update(field('user_id'), field('role'), field('active'), field('password'), field('confirmation'), user)
                else:
                    self.accounts.create(field('name'), field('email'), field('password'), field('confirmation'), field('role'), user)
            except AccountError as error:
                return 400, {}, self.chrome('users', f'<p class="notice" role="alert">{escape(str(error))}</p>' + self.system('users'))
            return self.redirect('/admin/users?saved=saved')

        if path in {'/admin/media/upload', '/admin/media/delete'}:
            uploading = path.endswith('/upload')
            if not can_visit(user.role, 'media') or (not uploading and user.role == 'editor'):
                return self.forbidden()
            try:
                if uploading:
                    self.upload_photo(upload, actor=user.email)
                else:
                    self.delete_photo(field('key'), actor=user.email)
            except ContentError as error:
                return 400, {}, self.chrome('media', f'<p class="notice" role="alert">{escape(str(error))}</p>' + self.collection('media'))
            return self.redirect('/admin/media?saved=' + ('upload' if uploading else 'saved'))

        route, detail = self.route(path)
        if detail or (route != 'content/homepage' and route not in EDITOR_FIELDS):
            return 404, {}, self.chrome('dashboard', '<h1>Page unavailable</h1>')
        if not can_visit(user.role, route) or (user.role == 'editor' and route.startswith('content/') and field('intent') != 'draft'):
            return self.forbidden()
        try:
            self.update_content(route, values, upload, actor=user.email)
        except ContentError as error:
            submitted = {key: field(key) for key in ('key', 'title', 'body', 'content', 'alt', 'slug', 'destination',
                                                      'meta_title', 'meta_description') if key in values}
            submitted.setdefault('key', '')
            editor = self.homepage(submitted) if route == 'content/homepage' else self.collection(route, submitted)
            return 400, {}, self.chrome(route, f'<p class="notice" role="alert">{escape(str(error))}</p>' + editor)
        saved = ('saved' if route in {'navigation', 'seo', 'media'} else field('intent') or 'publish')
        return self.redirect(f'/admin/{route}?saved={saved}')

    @staticmethod
    def redirect(location, cookie=''):
        headers = {'Location': location}
        if cookie:
            headers['Set-Cookie'] = cookie
        return 303, headers, ''
