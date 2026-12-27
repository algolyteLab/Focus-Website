"""Render published CMS records on the public side of the local site."""

from contextlib import closing
from html import escape
import re
from xml.etree.ElementTree import Element, SubElement, tostring

from cms import DETAIL_BASE, INDEX_PATHS, SLUG, item_image


INDEX_NAMES = {
    'content/services': ('Services', 'Find the cargo you are moving.'),
    'content/facilities': ('Facilities', 'Purpose-built ground at Kipevu.'),
    'content/news': ('News', 'Updates from Focus CFS.'),
    'content/careers': ('Careers', 'Work with Focus CFS.'),
    'content/faqs': ('FAQs', 'Practical answers for the people collecting cargo.'),
}
LOGO = '/_next/static/immutable/media/focus-mark.1ecu3kmpn1il2.png'


def paragraphs(copy):
    result = []
    for block in re.split(r'\n\s*\n', copy.strip()):
        if not block:
            continue
        lines = block.splitlines()
        if all(line.startswith('- ') for line in lines):
            result.append('<ul>' + ''.join(f'<li>{escape(line[2:])}</li>' for line in lines) + '</ul>')
        elif block.startswith('## ') and len(lines) == 1:
            result.append(f'<h2>{escape(block[3:])}</h2>')
        elif block.startswith('### ') and len(lines) == 1:
            result.append(f'<h3>{escape(block[4:])}</h3>')
        else:
            result.append('<p>' + '<br>'.join(map(escape, lines)) + '</p>')
    return ''.join(result)


def anchor(destination, title, css=''):
    return f'<a href="{escape(destination, quote=True)}" class="{css}">{escape(title)}</a>'


def photograph(item, css, private=False):
    source = item_image(item, private=private)
    if not source:
        return ''
    return f'<img class="{css}" src="{escape(source, quote=True)}" alt="{escape(item.get("alt", ""), quote=True)}">'


def wrap(admin, path, category, heading, description, interior, image=None, private=False):
    nav_items = [
        item for item in admin.records('navigation', published=True)
        if item['status'] != 'Hidden' and item['destination'] not in (
            '/contact', '/quote', '/sustainability', '/careers', '/facilities', '/news'
        )
    ]
    nav = anchor('/', 'Home') + ''.join(anchor(item['destination'], item['title'])
                                         for item in nav_items if item['destination'] != '/')
    seo = next((item for item in admin.records('seo', published=True, overrides=True)
                if item['destination'] == path), {})
    title = seo.get('title') or (image or {}).get('meta_title') or f'{heading} | Focus CFS'
    meta = seo.get('body') or (image or {}).get('meta_description') or description or heading
    intro = f'<p class="cms-intro">{escape(description)}</p>' if description else ''
    picture = photograph(image, 'cms-feature', private) if image else ''
    return (
        '<!doctype html><html lang="en-KE"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{escape(title)}</title><meta name="description" content="{escape(meta, quote=True)}">'
        '<script src="/_archive/theme-init.js"></script>'
        '<link rel="/_archive/cms-public.css">'
        '<link rel="stylesheet" href="/_archive/responsive-fixes-20261227.css">'
        '<script src="/_archive/mobile-nav-20261227b.js" defer></script></head><body class="focus-site cms-public">'
        '<a class="cms-skip" href="#main">Skip to content</a>'
        '<div class="cms-contact"><div class="cms-wrap">Kipevu, Mombasa'
        '<div><a href="tel:+254202171576">+254 020 217 1576</a><a href="mailto:info@focus.co.ke">info@focus.co.ke</a></div></div></div>'
        f'<header class="cms-header"><div class="cms-wrap"><a class="cms-brand" href="/">'
        f'<img src="{LOGO}" alt=""><span>Focus CFS</span></a>'
        f'<nav aria-label="Main navigation" class="cms-desktop-nav">{nav}</nav>'
        f'<details class="cms-mobile-nav"><summary>Menu</summary><nav aria-label="Mobile navigation">{nav}</nav></details>'
        '</div></header>'
        f'<main id="main"><section class="cms-hero"><div class="cms-wrap"><p class="cms-kicker">{escape(category)}</p>'
        f'<h1>{escape(heading)}</h1>{intro}</div></section>'
        f'<div class="cms-wrap cms-body">{picture}{interior}</div></main>'
        '<footer class="cms-footer"><div class="cms-wrap"><div><strong>Focus CFS</strong>'
        '<p>Container Freight Station · Pipeline Road, Kipevu, Mombasa</p></div>'
        '<nav aria-label="Footer navigation"><a href="/contact">Contact</a><a href="/services">Services</a>'
        '<a href="https://kwatos.kpa.co.ke/" target="_blank" rel="noopener noreferrer">KPA KWATOS</a><a href="https://icms.kra.go.ke/" target="_blank" rel="noopener noreferrer">KRA iCMS</a>'
        '<a href="https://www.maersk.com/" target="_blank" rel="noopener noreferrer">Maersk</a><a href="https://www.msc.com/" target="_blank" rel="noopener noreferrer">MSC</a>'
        '<a href="https://www.cma-cgm.com/" target="_blank" rel="noopener noreferrer">CMA CGM</a><a href="https://www.hapag-lloyd.com/" target="_blank" rel="noopener noreferrer">Hapag-Lloyd</a>'
        '<a href="/privacy">Privacy</a><a href="/admin">Staff sign-in</a></nav></div></footer></body></html>'
    )


def index(admin, path, section):
    name, intro = INDEX_NAMES[section]
    entries = [item for item in admin.records(section, published=True) if item['status'] == 'Published']
    if section == 'content/faqs':
        items = ''.join(f'<details class="cms-faq"><summary>{escape(item["title"])}</summary>'
                        f'<div class="cms-prose">{paragraphs(item["body"])}</div></details>' for item in entries)
    elif section == 'content/facilities':
        items = '<div class="cms-grid">' + ''.join(
            f'<article class="cms-card" id="{escape(item.get("anchor") or item["key"], quote=True)}">'
            f'{photograph(item, "cms-card-image")}<div class="cms-card-copy"><h2>{escape(item["title"])}</h2>'
            f'<div class="cms-prose">{paragraphs(item["body"])}</div></div></article>' for item in entries) + '</div>'
    else:
        items = '<div class="cms-grid">' + ''.join(
            f'<article class="cms-card">{photograph(item, "cms-card-image")}<div class="cms-card-copy">'
            f'<h2>{anchor(item["destination"], item["title"]) if section in DETAIL_BASE else escape(item["title"])}</h2>'
            f'<p>{escape(item["body"] if section == "content/services" else item["body"].splitlines()[0][:220] if item["body"] else "")}</p>'
            f'{anchor(item["destination"], "Read more", "cms-more") if section in DETAIL_BASE else ""}</div></article>'
            for item in entries) + '</div>'
    return wrap(admin, path, 'Focus CFS', name, intro, items if entries else '<p>No items are currently published.</p>')


def preview(admin, section, key):
    item = next((item for item in admin.records(section) if item['key'] == key), None)
    if item is None:
        return None
    service = section == 'content/services'
    heading_only = service or section == 'content/homepage'
    copy = item.get('content', '') if service else '' if heading_only else item['body']
    nav = '<p>' + anchor('/admin/' + section, 'Back to editor') + '</p>'
    return wrap(admin, '', 'Private preview', item['title'], item['body'] if heading_only else '',
                nav + '<article class="cms-prose">' + paragraphs(copy) + '</article>', item, private=True)


def render(admin, path):
    """Return a response for a route controlled by a publication, otherwise None."""
    if path.startswith(('/services/', '/news/', '/careers/', '/pages/')):
        for section, prefix in DETAIL_BASE.items():
            if path.startswith(prefix) and not SLUG.fullmatch(path[len(prefix):]):
                return None
    for section in (*INDEX_NAMES, 'content/pages'):
        changes = admin.records(section, published=True, overrides=True)
        if not changes:
            continue
        if section in INDEX_NAMES and INDEX_PATHS[section] == path:
            return 200, index(admin, path, section)
        if section not in DETAIL_BASE:
            continue
        item = next((item for item in changes if item['destination'] == path), None)
        if item is None:
            continue
        if item['status'] != 'Published':
            return 404, wrap(admin, path, 'Focus CFS', 'Page unavailable', '', '<p>This page is currently unavailable.</p>')
        service = section == 'content/services'
        copy = item.get('content', '') if service else item['body']
        category = INDEX_NAMES.get(section, ('Focus CFS', ''))[0]
        backlink = f'<p>{anchor(INDEX_PATHS[section], f"Back to {category.lower()}", "cms-more")}</p>' if section in INDEX_PATHS else ''
        body = backlink + '<article class="cms-prose">' + paragraphs(copy) + '</article>'
        return 200, wrap(admin, path, category, item['title'], item['body'] if service else '', body, item)
    return None


def sitemap(admin, origin, paths):
    route_set = dict.fromkeys(paths)
    with closing(admin.connect()) as db:
        for section in DETAIL_BASE:
            for item in admin.content_rows(db, section, published=True, overrides=True):
                path = item['destination']
                if item['status'] == 'Published':
                    route_set[path] = None
                else:
                    route_set.pop(path, None)
    xml = Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for path in route_set:
        SubElement(SubElement(xml, 'url'), 'loc').text = origin + path
    return tostring(xml, encoding='unicode', xml_declaration=True)
