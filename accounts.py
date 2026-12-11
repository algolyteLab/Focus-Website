"""Individual CMS accounts, passwords, and sessions for the local server."""

from collections import deque
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import scrypt
from http.cookies import CookieError, SimpleCookie
import re
import secrets
import sqlite3
from threading import BoundedSemaphore, Lock
from time import monotonic


COOKIE = 'focus_admin_session'
SESSION_SECONDS = 8 * 60 * 60
PASSWORD_MIN = 12
PASSWORD_MAX = 128
ROLES = {
    'admin': ('Super Admin', 'All sections and user management'),
    'manager': ('Content Manager', 'Website content, media, publishing, SEO and navigation'),
    'editor': ('Editor', 'Content drafts, previews, and media uploads'),
    'sales': ('Sales Manager', 'Leads and submissions'),
    'analyst': ('Analyst', 'Analytics and reporting'),
}


def can_visit(role, route):
    if role == 'admin' or route in {'dashboard', 'account'}:
        return True
    if route.startswith('content/') or route in {'media', 'preview'}:
        return role in {'manager', 'editor'}
    if route in {'seo', 'navigation'}:
        return role == 'manager'
    if route.startswith('leads/'):
        return role == 'sales'
    if route == 'analytics' or route.startswith('analytics/'):
        return role == 'analyst'
    return False


def event(db, what, actor=None):
    at = datetime.now(timezone.utc).isoformat(timespec='seconds')
    db.execute('INSERT INTO events (at, what, actor) VALUES (?, ?, ?)', (at, what, actor))


class AccountError(ValueError):
    pass


@dataclass(frozen=True)
class User:
    id: int
    email: str
    name: str
    role: str
    active: int
    version: int
    last_sign_in: str | None


@dataclass(frozen=True)
class Session:
    token: str
    user: User
    csrf: str


class Accounts:
    columns = 'id, email, name, role, active, version, last_sign_in'

    def __init__(self, connect, *, cookie_name=COOKIE, secure_cookies=False):
        self.connect = connect
        self.cookie_name = cookie_name
        self.secure_cookies = secure_cookies
        self.lock = Lock()
        self.hash_slots = BoundedSemaphore(2)
        self.sessions = {}
        self.attempts = deque()
        with closing(connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('''CREATE TABLE IF NOT EXISTS admin_users (
                id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, name TEXT NOT NULL,
                role TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1, version INTEGER NOT NULL DEFAULT 1,
                salt BLOB NOT NULL, password_hash BLOB NOT NULL, last_sign_in TEXT
            )''')
            if 'actor' not in {column[1] for column in db.execute('PRAGMA table_info(events)')}:
                db.execute('ALTER TABLE events ADD COLUMN actor TEXT')

    def ready(self):
        with closing(self.connect()) as db:
            return db.execute('SELECT 1 FROM admin_users LIMIT 1').fetchone() is not None

    def users(self):
        with closing(self.connect()) as db:
            return [User(*row) for row in db.execute(f'SELECT {self.columns} FROM admin_users ORDER BY name, email')]

    def password_hash(self, password, salt):
        with self.hash_slots:
            return scrypt(password.encode('utf-8'), salt=salt, n=2**17, r=8, p=1, maxmem=160 * 1024 * 1024)

    @staticmethod
    def validate_password(password, confirmation):
        if not PASSWORD_MIN <= len(password) <= PASSWORD_MAX:
            raise AccountError(f'Enter a password of {PASSWORD_MIN} to {PASSWORD_MAX} characters.')
        if password != confirmation:
            raise AccountError('The passwords do not match.')

    @staticmethod
    def validate_identity(name, email):
        name, email = name.strip(), email.strip().casefold()
        if not name or len(name) > 100:
            raise AccountError('Enter a name of 1 to 100 characters.')
        if len(email) > 254 or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email):
            raise AccountError('Enter a valid email address.')
        return name, email

    def create(self, name, email, password, confirmation, role, actor=None):
        name, email = self.validate_identity(name, email)
        self.validate_password(password, confirmation)
        if role not in ROLES:
            raise AccountError('Choose a role for this user.')
        salt = secrets.token_bytes(16)
        digest = self.password_hash(password, salt)
        with closing(self.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            if actor:
                self.require_admin(db, actor)
            elif db.execute('SELECT 1 FROM admin_users LIMIT 1').fetchone():
                raise AccountError('The administrator account has already been created.')
            try:
                db.execute('INSERT INTO admin_users (email, name, role, salt, password_hash) VALUES (?, ?, ?, ?, ?)',
                           (email, name, role, salt, digest))
            except sqlite3.IntegrityError as error:
                raise AccountError('An account with this email already exists.') from error
            event(db, f'Account created: {email}', actor.email if actor else email)

    def allow_attempt(self):
        now = monotonic()
        with self.lock:
            while self.attempts and self.attempts[0] <= now - 60:
                self.attempts.popleft()
            if len(self.attempts) >= 16:
                return False
            self.attempts.append(now)
            return True

    def sign_in(self, email, password):
        if not password or len(password) > PASSWORD_MAX or len(email) > 254:
            return None
        with closing(self.connect()) as db, db:
            row = db.execute(f'SELECT {self.columns}, salt, password_hash FROM admin_users WHERE email=?',
                             (email.strip().casefold(),)).fetchone()
            salt, expected = row[-2:] if row else (b'\0' * 16, b'\0' * 64)
            digest = self.password_hash(password, salt)
            if not secrets.compare_digest(digest, expected) or not row or not row[4]:
                return None
            user = User(*row[:-2])
            now = datetime.now(timezone.utc).isoformat(timespec='seconds')
            if not db.execute('UPDATE admin_users SET last_sign_in=? WHERE id=? AND active=1 AND version=?',
                              (now, user.id, user.version)).rowcount:
                return None
        token, csrf = secrets.token_urlsafe(32), secrets.token_urlsafe(24)
        with self.lock:
            now = monotonic()
            self.sessions = {key: session for key, session in self.sessions.items() if session[3] > now}
            self.sessions[token] = (user.id, user.version, csrf, now + SESSION_SECONDS)
        return Session(token, user, csrf)

    def session(self, headers):
        try:
            cookie = SimpleCookie(headers.get('Cookie', ''))
        except CookieError:
            return None
        token = cookie[self.cookie_name].value if self.cookie_name in cookie else ''
        with self.lock:
            session = self.sessions.get(token)
        if not session:
            return None
        user_id, version, csrf, expiry = session
        if expiry > monotonic():
            with closing(self.connect()) as db:
                row = db.execute(f'SELECT {self.columns} FROM admin_users WHERE id=? AND active=1 AND version=?',
                                 (user_id, version)).fetchone()
            if row:
                return Session(token, User(*row), csrf)
        self.sign_out(token)
        return None

    def cookie(self, token='', lifetime=0):
        secure = '; Secure' if self.secure_cookies else ''
        return f'{self.cookie_name}={token}; Path=/admin; HttpOnly; SameSite=Strict; Max-Age={lifetime}{secure}'

    def sign_out(self, token):
        with self.lock:
            self.sessions.pop(token, None)

    @staticmethod
    def require_admin(db, actor):
        if not db.execute("SELECT 1 FROM admin_users WHERE id=? AND version=? AND active=1 AND role='admin'",
                          (actor.id, actor.version)).fetchone():
            raise AccountError('Sign in as an active administrator.')

    def update(self, user_id, role, active, password, confirmation, actor):
        if role not in ROLES or active not in {'0', '1'}:
            raise AccountError('Select a valid role and account status.')
        salt, digest = None, None
        if password or confirmation:
            self.validate_password(password, confirmation)
            salt = secrets.token_bytes(16)
            digest = self.password_hash(password, salt)
        with closing(self.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            self.require_admin(db, actor)
            previous = db.execute('SELECT email, role, active FROM admin_users WHERE id=?', (user_id,)).fetchone()
            if not previous:
                raise AccountError('The selected user was not found.')
            if str(user_id) == str(actor.id):
                raise AccountError('Manage your own password from My account.')
            if role == previous[1] and int(active) == previous[2] and digest is None:
                return
            db.execute('''UPDATE admin_users SET role=?, active=?, salt=COALESCE(?, salt),
                          password_hash=COALESCE(?, password_hash), version=version+1 WHERE id=?''',
                       (role, int(active), salt, digest, user_id))
            event(db, f'Account updated: {previous[0]}', actor.email)

    def change_password(self, user, current, password, confirmation):
        self.validate_password(password, confirmation)
        with closing(self.connect()) as db, db:
            row = db.execute('SELECT salt, password_hash FROM admin_users WHERE id=? AND active=1 AND version=?',
                             (user.id, user.version)).fetchone()
            if not row or not current or len(current) > PASSWORD_MAX or not secrets.compare_digest(self.password_hash(current, row[0]), row[1]):
                raise AccountError('The current password is incorrect.')
            salt = secrets.token_bytes(16)
            digest = self.password_hash(password, salt)
            if not db.execute('''UPDATE admin_users SET salt=?, password_hash=?, version=version+1
                                 WHERE id=? AND active=1 AND version=?''', (salt, digest, user.id, user.version)).rowcount:
                raise AccountError('The account changed. Sign in again.')
            event(db, 'Password changed', user.email)
