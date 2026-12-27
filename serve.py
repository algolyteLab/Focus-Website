"""Replay the saved Focus CFS website on localhost."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from getpass import GetPassWarning, getpass
from html import escape
import json
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import os
from pathlib import Path
from posixpath import normpath
import re
import ssl
from urllib.error import URLError
from urllib.parse import parse_qs, unquote, urlsplit
from urllib.request import Request, urlopen
import warnings
import webbrowser

from accounts import COOKIE, AccountError, PASSWORD_MIN, can_visit
from admin import AdminPreview
from cms import MAX_FORM, parse_form
from public_cms import render as render_public_page, sitemap
from redesign import CARGO_LIFECYCLE_VIDEO, Redesign


ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
MANIFEST = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
ORIGIN = MANIFEST["source"]
ASSETS = MANIFEST["binaryAssets"]
IMAGES = {asset["url"].split("?")[0]: asset for asset in ASSETS}
ASSET_PATHS = {asset["path"]: asset for asset in ASSETS}
PHOTO_ORIGINS = " ".join(sorted({
    f"https://{urlsplit(asset['url']).netloc}" for asset in ASSETS
}))


def asset_file(asset, cache=SITE):
    relative = asset["path"].lstrip("/")
    bundled = SITE / relative
    return bundled if bundled.is_file() else cache / relative


def ensure_theme_assets(html):
    head = []
    if '/_archive/theme-init.js' not in html:
        head.append('<script src="/_archive/theme-init.js"></script>')
    if '/_archive/responsive-fixes-20261227.css' not in html:
        head.append('<link rel="stylesheet" href="/_archive/responsive-fixes-20261227.css">')
    if '/_archive/mobile-nav-20261227b.js' not in html:
        head.append('<script src="/_archive/mobile-nav-20261227b.js" defer></script>')
    if not head:
        return html
    return html.replace('</head>', ''.join(head) + '</head>', 1)


def is_asset(asset, data):
    suffix = asset_file(asset).suffix.lower()
    if suffix == ".png":
        return data.startswith(b"\x89PNG\r\n\x1a\n")
    if suffix in (".jpg", ".jpeg"):
        return data.startswith(b"\xff\xd8\xff")
    if suffix == ".woff2":
        return data.startswith(b"wOF2")
    return False


def download(asset, cache=SITE):
    target = asset_file(asset, cache)
    if target.is_file():
        return None
    request = Request(asset["url"], headers={"User-Agent": "Mozilla/5.0 FocusCFSArchive/1.0"})
    temporary = target.with_suffix(target.suffix + ".download")
    try:
        with urlopen(request, timeout=20) as response:
            data = response.read()
        if not is_asset(asset, data):
            raise ValueError("The response did not contain the expected file type")
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary.write_bytes(data)
        temporary.replace(target)
    except (OSError, URLError, ValueError, ssl.SSLError) as error:
        temporary.unlink(missing_ok=True)
        return f"{asset['path']}: {error}"
    return None


def sync_assets(cache=SITE):
    missing = [asset for asset in ASSETS if not asset_file(asset, cache).is_file()]
    if not missing:
        print(f"All {len(ASSETS)} image and font files are available locally.")
        return True
    print(f"Downloading {len(missing)} original image and font files...", flush=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        failures = [error for error in pool.map(partial(download, cache=cache), missing) if error]
    for failure in failures:
        print(f"  {failure}")
    print(f"{len(ASSETS) - len(failures)} of {len(ASSETS)} image and font files available locally.")
    return not failures


class ArchiveHandler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".woff2": "font/woff2", ".avif": "image/avif"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE), **kwargs)

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            # Browsers may cancel an in-flight response when seeking or navigating away.
            self.close_connection = True

    def end_headers(self):
        origins = "" if self.server.offline else f" {PHOTO_ORIGINS}"
        maps = "'none'" if self.server.offline else "https://www.openstreetmap.org"
        self.send_header("Content-Security-Policy", (
            "default-src 'self'; script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline'; connect-src 'self'; "
            f"img-src 'self' data:{origins}; font-src 'self'{origins}; frame-src {maps}; "
            "object-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"
        ))
        path = urlsplit(self.path).path.rstrip('/')
        admin_page = path == '/admin' or path.startswith('/admin/')
        self.send_header("Referrer-Policy", "same-origin" if admin_page else "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        if path == CARGO_LIFECYCLE_VIDEO:
            self.send_header('Accept-Ranges', 'bytes')
        super().end_headers()

    def redirect(self, location):
        self.send_response(HTTPStatus.FOUND)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def admin_response(self, status, headers, body, content_type='text/html'):
        data = body.encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', content_type + '; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        for name, value in headers.items():
            self.send_header(name, value)
        self.end_headers()
        return BytesIO(data)

    def trusted_host(self):
        # Localhost keeps working for desktop use; a reverse proxy deployment adds
        # its public hostname through FOCUS_PUBLIC_URL.
        host = (self.headers.get('Host') or '').lower()
        port = self.server.server_port
        allowed = {f'127.0.0.1:{port}', f'localhost:{port}', f'[::1]:{port}'}
        if self.server.public_host:
            allowed.add(self.server.public_host)
            if ':' not in self.server.public_host:
                allowed.add(f'{self.server.public_host}:{port}')
        return host in allowed

    def same_origin(self):
        origin = self.headers.get('Origin')
        if origin is None:
            return True
        origin = origin.rstrip('/').lower()
        host = (self.headers.get('Host') or '').lower()
        if not host:
            return False
        expected = {f'http://{host}', f'https://{host}'}
        if self.server.public_url:
            expected.add(self.server.public_url.lower())
        forwarded = self.headers.get('X-Forwarded-Proto', '').split(',')[0].strip().lower()
        if forwarded in {'http', 'https'}:
            expected.add(f'{forwarded}://{host}')
        return origin in expected

    def image_response(self, image):
        if image is None:
            self.send_error(HTTPStatus.NOT_FOUND, 'Image unavailable')
            return None
        mime, data = image
        self.send_response(HTTPStatus.OK)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        return BytesIO(data)

    def cargo_video_response(self):
        # The standard static handler ignores Range, which prevents seeking in streamed video.
        requested = re.fullmatch(r'bytes=([0-9]*)-([0-9]*)', self.headers.get('Range', ''))
        if not requested or not any(requested.groups()):
            return super().send_head()

        video = SITE / CARGO_LIFECYCLE_VIDEO.lstrip('/')
        try:
            source = video.open('rb')
        except FileNotFoundError:
            return super().send_head()
        with source:
            stat = os.fstat(source.fileno())
            size = stat.st_size
            modified = self.date_time_string(stat.st_mtime)
            if self.headers.get('If-Range', modified) != modified:
                return super().send_head()
            first, last = requested.groups()
            try:
                start = int(first) if first else max(0, size - int(last))
                end = min(int(last), size - 1) if first and last else size - 1
            except ValueError:
                return super().send_head()
            if start > end:
                self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                self.send_header('Content-Range', f'bytes */{size}')
                self.send_header('Content-Length', '0')
                self.end_headers()
                return None

            length = end - start + 1
            source.seek(start)
            body = BytesIO(source.read(length)) if self.command == 'GET' else BytesIO()
        self.send_response(HTTPStatus.PARTIAL_CONTENT)
        self.send_header('Content-Type', 'video/mp4')
        self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
        self.send_header('Content-Length', str(length))
        self.send_header('Last-Modified', modified)
        self.end_headers()
        return body

    def send_head(self):
        parsed = urlsplit(self.path)
        decoded = unquote(parsed.path)
        if '\\' in decoded or '\x00' in decoded:
            self.send_error(HTTPStatus.BAD_REQUEST)
            return None
        route = normpath('/' + decoded.lstrip('/'))
        if route == '/healthz':
            return self.admin_response(200, {}, 'ok\n', 'text/plain')
        if route == CARGO_LIFECYCLE_VIDEO:
            return self.cargo_video_response()
        if route.startswith('/cms-media/'):
            return self.image_response(self.server.admin.get_image(route.removeprefix('/cms-media/'), public=True))
        if route == '/admin' or route.startswith('/admin/'):
            if not self.trusted_host():
                self.send_error(HTTPStatus.MISDIRECTED_REQUEST)
                return None
            with self.server.admin.request_session(self.headers) as session:
                if route.startswith('/admin/media/file/'):
                    if not session or not can_visit(session.user.role, 'media'):
                        self.send_error(HTTPStatus.NOT_FOUND, 'Image unavailable')
                        return None
                    return self.image_response(self.server.admin.get_image(route.removeprefix('/admin/media/file/'), public=False))
                return self.admin_response(*self.server.admin.get(route, parse_qs(parsed.query)))
        if route == '/_archive/site-content.json':
            return self.admin_response(200, {}, json.dumps(self.server.admin.public_content()), 'application/json')
        if route in MANIFEST["redirects"]:
            self.redirect(MANIFEST["redirects"][route])
            return None

        if route == '/sitemap.xml':
            origin = (self.server.public_url
                      or f'http://{self.headers.get("Host") or f"127.0.0.1:{self.server.server_port}"}')
            return self.admin_response(200, {}, sitemap(self.server.admin, origin, self.server.pages), 'application/xml')

        public_route = (route.removesuffix('/index.html') or '/') if route.endswith('/index.html') else route
        if public_route in self.server.pages or public_route.startswith(('/services/', '/news/', '/careers/', '/pages/')):
            page = render_public_page(self.server.admin, public_route)
            if self.server.redesign:
                page = self.server.redesign.render(public_route, page)
            if page is not None:
                status, body = page
                return self.admin_response(status, {}, body)
        if public_route in self.server.pages:
            seo = next((item for item in self.server.admin.records('seo', published=True, overrides=True)
                        if item['destination'] == public_route), None)
            html = (SITE / self.server.pages[public_route]).read_text(encoding='utf-8')
            if seo:
                title = f'<title>{escape(seo["title"])}</title>'
                meta = f'<meta name="description" content="{escape(seo["body"], quote=True)}">'
                html = re.sub(r'<title>[^<]*</title>', lambda _: title, html, count=1)
                html = re.sub(r'<meta name="description" content="[^"]*"[^>]*>', lambda _: meta, html, count=1)
            return self.admin_response(200, {}, self.ensure_theme_assets(html))
        elif route.endswith('.html') or route.startswith(('/services/', '/news/', '/careers/', '/pages/')):
            self.send_error(HTTPStatus.NOT_FOUND)
            return None

        if route == "/_next/image":
            source = parse_qs(parsed.query).get("url", [""])[0]
            source = ORIGIN + source if source.startswith("/") else source
            asset = IMAGES.get(source.split("?")[0])
            if asset is None:
                self.send_error(HTTPStatus.NOT_FOUND, "Image is outside the archive")
                return None
            self.path = asset["path"]
        else:
            asset = ASSET_PATHS.get(route)

        if asset:
            stored = asset_file(asset, self.server.asset_cache)
            exists = stored.is_file()
            if exists and stored != SITE / asset["path"].lstrip("/"):
                original_directory = self.directory
                self.directory = str(self.server.asset_cache)
                self.path = asset["path"]
                try:
                    return super().send_head()
                finally:
                    self.directory = original_directory
            if not exists:
                if self.server.redesign:
                    bundled = self.server.redesign.bundled_photo(asset["path"])
                    if bundled:
                        self.path = bundled
                        return super().send_head()
                if not self.server.offline:
                    self.redirect(asset["url"])
                    return None

        # Directory URLs are served at their original route without a trailing slash.
        if route in self.server.pages:
            self.path = "/" + self.server.pages[route]
        return super().send_head()

    def list_directory(self, path):
        self.send_error(HTTPStatus.NOT_FOUND)
        return None

    def do_POST(self):
        route = unquote(urlsplit(self.path).path).rstrip('/')
        if not route.startswith('/admin/'):
            self.send_error(HTTPStatus.METHOD_NOT_ALLOWED, 'Public forms are preview-only')
            return
        if not self.trusted_host():
            self.send_error(HTTPStatus.MISDIRECTED_REQUEST)
            return
        if not self.same_origin():
            self.send_error(HTTPStatus.FORBIDDEN)
            return
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= MAX_FORM or self.headers.get('Transfer-Encoding'):
                raise ValueError
            payload = self.rfile.read(length)
            if len(payload) != length:
                raise ValueError
            values, upload = parse_form(self.headers.get('Content-Type', ''), payload)
        except (ValueError, UnicodeError):
            self.send_error(HTTPStatus.BAD_REQUEST)
            return
        with self.server.admin.request_session(self.headers):
            response = self.server.admin.post(route, values, upload)
        with self.admin_response(*response) as body:
            self.copyfile(body, self.wfile)


class ArchiveServer(ThreadingHTTPServer):
    request_queue_size = 64
    asset_cache = SITE
    redesign = None
    public_url = ''
    public_host = ''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("archive", "redesign"), default=os.getenv("FOCUS_VARIANT", "archive"))
    parser.add_argument("--port", type=int, default=os.getenv("FOCUS_PORT", "8422"))
    parser.add_argument("--bind", default="127.0.0.1", help="Listen address")
    parser.add_argument("--data-dir", type=Path, default=ROOT, help="Directory for the CMS database")
    parser.add_argument("--asset-cache", type=Path, default=SITE, help="Directory for downloaded archive assets")
    parser.add_argument("--offline", action="store_true", default=os.getenv("FOCUS_OFFLINE") == "1", help="Use local assets only")
    parser.add_argument("--public-url", default=os.getenv("FOCUS_PUBLIC_URL", ""),
                        help="Public URL when the site runs behind a reverse proxy, for example https://focus.example.com")
    parser.add_argument("--sync-only", action="store_true", help="Download missing asset files and exit")
    parser.add_argument("--no-open", action="store_true", help="Start without opening a browser")
    parser.add_argument("--seed-admin", action="store_true", help="Create the first CMS administrator and exit")
    options = parser.parse_args()
    if options.seed_admin:
        if options.sync_only:
            parser.error("Choose either --seed-admin or --sync-only")
        options.data_dir.mkdir(parents=True, exist_ok=True)
        admin = AdminPreview(options.data_dir / '.focus-local.sqlite3', SITE, MANIFEST)
        if admin.accounts.ready():
            parser.error("The CMS already has user accounts. Sign in with an existing account.")
        try:
            name = input("Admin name: ")
            email = input("Admin email: ")
            with warnings.catch_warnings():
                warnings.simplefilter("error", GetPassWarning)
                password = getpass(f"Admin password (at least {PASSWORD_MIN} characters): ")
                confirmation = getpass("Confirm password: ")
            admin.accounts.create(name, email, password, confirmation, 'admin')
        except AccountError as error:
            parser.error(str(error))
        except (EOFError, KeyboardInterrupt, GetPassWarning):
            parser.error("Seeding requires an interactive terminal with hidden password input.")
        print("Administrator created. Sign in with the seeded email and password.")
        return 0
    if not 0 <= options.port <= 65535:
        parser.error("Choose a port from 0 to 65535")
    if options.offline and options.sync_only:
        parser.error("Choose either --offline or --sync-only")

    if not options.offline:
        complete = sync_assets(options.asset_cache)
        if options.sync_only:
            return 0 if complete else 1

    options.data_dir.mkdir(parents=True, exist_ok=True)
    public_url = options.public_url.strip().rstrip('/')
    with ArchiveServer((options.bind, options.port), ArchiveHandler) as server:
        server.offline = options.offline
        server.asset_cache = options.asset_cache
        server.public_url = public_url
        server.public_host = urlsplit(public_url).netloc.lower() if public_url else ''
        server.pages = {page["route"]: page["path"] for page in MANIFEST["pages"]}
        cookie_name = 'focus_redesign_admin_session' if options.variant == 'redesign' else COOKIE
        server.admin = AdminPreview(options.data_dir / '.focus-local.sqlite3', SITE, MANIFEST,
                                    cookie_name=cookie_name, secure_cookies=public_url.startswith('https://'))
        if options.variant == 'redesign':
            server.redesign = Redesign(server.admin, SITE, server.pages)
        url = public_url.rstrip('/') or f"http://127.0.0.1:{server.server_port}"
        print(f"Focus CFS {options.variant} is ready at {url}/\nAdmin: {url}/admin", flush=True)
        print("Press Ctrl+C to stop.", flush=True)
        if not options.no_open:
            webbrowser.open(f"http://127.0.0.1:{server.server_port}/")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
