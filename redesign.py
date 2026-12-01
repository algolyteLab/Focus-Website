"""Present the Focus CFS archive and CMS content in the redesigned public site."""

from hashlib import sha256
from html import escape
from pathlib import PurePosixPath
import re

from admin_data import content_html, main_markup, title_and_description
from cms import item_image


CSS_ROOT = '/_next/static/immutable/chunks'
HEADER_LOGO = '/_archive/focus-header-logo.png'
SERVICE_PHOTO = '/images/container-stacks.jpg'
CARGO_LIFECYCLE_VIDEO = '/_archive/contact-media/cargo-lifecycle.mp4'
CONTACT = '<a href="tel:+254202171576">+254 020 217 1576</a><a href="mailto:info@focus.co.ke">info@focus.co.ke</a>'


def link(path, label, style='', current=''):
    active = ' aria-current="page"' if path == current else ''
    return f'<a class="{style}" href="{escape(path, quote=True)}"{active}>{escape(label)}</a>'


def image(source, alt='', eager=False):
    if not source:
        return ''
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="{escape(source, quote=True)}" alt="{escape(alt, quote=True)}" {loading} decoding="async">'


def brand(in_footer=False):
    return (
        '<a class="focus-brand" href="/" aria-label="Focus CFS home">'
        f'{image(HEADER_LOGO, eager=not in_footer)}'
        '<strong class="focus-brand-fallback">Focus CFS</strong></a>'
    )


def menu(label, links, current):
    if not links:
        return ''
    return (
        f'<details class="focus-group"><summary>{escape(label)}</summary>'
        '<div class="focus-dropdown">' +
        ''.join(link(path, text, current=current) for path, text in links) + '</div></details>'
    )


def header(path, navigation, services):
    main = {item['destination']: item['title'] for item in navigation if item['status'] != 'Hidden'}
    company = ['/about', '/sustainability', '/careers']
    groups = {
        '/services': [(target['destination'], target['title']) for target in services],
        '/about': [(target, main[target]) for target in company[1:] if target in main],
    }
    items = []
    for target, label in main.items():
        if target == '/' or (target in company[1:] and '/about' in main):
            continue
        children = groups.get(target, [])
        items.append(menu(label, [(target, 'All services' if target == '/services' else label), *children], path)
                     if children else link(target, label, current=path))
    return (
        '<header class="focus-header"><div class="focus-wrap focus-header-row">'
        f'{brand()}<button type="button" class="focus-toggle" aria-expanded="false" aria-controls="focus-nav">Menu</button>'
        f'<nav id="focus-nav" class="focus-nav" aria-label="Main navigation">{"".join(items)}'
        f'{link("/tracking", "Shipment enquiry", "focus-nav-enquiry", path)}</nav>'
        f'{link("/quote", "Request a quote", "focus-button focus-nav-quote", path)}</div></header>'
    )


def footer():
    columns = (
        ('Company', [('/about', 'About Focus CFS'), ('/facilities', 'Facilities'),
                     ('/sustainability', 'Sustainability'), ('/careers', 'Careers'), ('/news', 'News')]),
        ('Customer resources', [('/services', 'All services'), ('/tracking', 'Shipment enquiry'),
                                ('/quote', 'Request a quote'), ('/faqs', 'FAQs'), ('/contact', 'Contact')]),
    )
    lists = ''.join(f'<div><h2>{title}</h2><ul>' + ''.join(
        f'<li>{link(path, label)}</li>' for path, label in entries) + '</ul></div>' for title, entries in columns)
    return (
        '<footer class="focus-footer"><div class="focus-wrap"><div class="focus-footer-grid">'
        f'<div>{brand(in_footer=True)}<p>Container Freight Station<br>Pipeline Road, Kipevu, Mombasa, Kenya</p></div>'
        f'{lists}<div><h2>Contact the station</h2><address>{CONTACT}</address></div></div>'
        '<div class="focus-footer-base"><span>© Focus Container Freight Station Ltd</span>'
        '<nav aria-label="Legal"><a href="/privacy">Privacy</a><a href="/terms">Terms</a>'
        '<a href="/admin">Staff sign-in</a></nav></div></div></footer>'
    )


def page_hero(label, title, body, picture='', alt='', home=False):
    kicker = f'<p class="focus-kicker">{escape(label)}</p>'
    headline = (' ' if home else '<br>').join(escape(line) for line in title.splitlines())
    actions = (
        '<div class="focus-actions"><a class="focus-button" href="#services">Explore services</a>'
        '<a class="focus-button focus-button-outline" href="/quote">Request a quote</a></div>'
    ) if home else ''
    if not home:
        return (
            f'<section class="focus-page-hero"><div class="focus-page-media">{image(picture, alt, eager=True)}</div>'
            '<div class="focus-wrap">'
            f'{kicker}<h1>{headline}</h1><p class="focus-hero-copy">{escape(body)}</p></div></section>'
        )
    return (
        f'<section class="focus-hero" aria-labelledby="focus-home-title"><div class="focus-hero-media">{image(picture, alt, eager=True)}</div>'
        '<div class="focus-wrap"><div class="focus-hero-inner"><div class="focus-hero-message">'
        f'{kicker}<h1 id="focus-home-title">{headline}</h1>'
        f'<p class="focus-hero-copy">{escape(body)}</p></div>{actions}</div></div></section>'
    )


def organization_logos(organizations):
    logos = ''.join(
        f'<li>{image("/_archive/organizations/" + filename, name)}</li>'
        for filename, name in organizations
    )
    return (
        '<div class="focus-logo-viewport"><div class="focus-logo-track">'
        f'<ul>{logos}</ul><ul aria-hidden="true">{logos}</ul></div></div>'
    )


def organizations():
    clients = (
        ('maersk.svg', 'Maersk'),
        ('diamond-shipping.png', 'Diamond Shipping Services'),
        ('hapag-lloyd.png', 'Hapag-Lloyd'),
        ('msc.png', 'MSC Mediterranean Shipping Company'),
        ('cosco.png', 'COSCO Shipping'),
        ('cma-cgm.svg', 'CMA CGM'),
    )
    industry = (
        ('kpa.png', 'Kenya Ports Authority'),
        ('kra.jpg', 'Kenya Revenue Authority'),
        ('ntsa.svg', 'National Transport and Safety Authority'),
        ('kebs.png', 'Kenya Bureau of Standards'),
        ('kenya-railways.png', 'Kenya Railways'),
        ('kma.webp', 'Kenya Maritime Authority'),
    )
    return (
        '<section class="focus-organizations" aria-labelledby="focus-organizations-title"><div class="focus-wrap">'
        '<h2 id="focus-organizations-title">Our clients</h2>'
        f'{organization_logos(clients)}'
        '<h3>Industry organizations</h3>'
        f'{organization_logos(industry)}'
        '<button class="focus-logo-motion" type="button" hidden>Pause logo scrolling</button>'
        '</div></section>'
    )


def why_focus():
    return (
        '<section class="focus-award" aria-labelledby="focus-award-title"><div class="focus-wrap">'
        '<div class="focus-award-photo">'
        f'{image("/_archive/focus-cfs-award-2025.jpg", "Focus CFS accepting its trophy on stage at the Mombasa Business Awards")}'
        '</div><div class="focus-award-copy"><h2 id="focus-award-title">Why our clients pick us</h2>'
        '<p>At the 2025 Mombasa Business Awards, the Kenya National Chamber of Commerce and Industry '
        'named Focus CFS <strong>Best Container Freight Station</strong>.</p>'
        '<p>We’ve worked with businesses moving cargo through the Port of Mombasa since 2008. '
        'At our Kipevu station, we handle containers, vehicles, refrigerated shipments and oversized cargo '
        'bound for destinations across East Africa.</p>'
        '<div class="focus-actions">'
        f'{link("/about", "Read our story", "focus-button")}'
        f'{link("https://x.com/FocusCFS/status/1997315982394806336", "See the award announcement", "focus-button focus-button-outline")}'
        '</div></div></div></section>'
    )


def service_grid(services):
    cards = []
    for service in services:
        path = escape(service['destination'], quote=True)
        cards.append(
            f'<a class="focus-service" href="{path}"><div class="focus-service-media">'
            f'{image(item_image(service))}</div><div class="focus-service-copy">'
            f'<h3>{escape(service["title"])}</h3>'
            f'<p>{escape(service["body"])}</p></div></a>'
        )
    return '<div class="focus-service-grid">' + ''.join(cards) + '</div>' if cards else '<p>No services are currently published.</p>'


def service_section(services, home=False):
    browse = link('/services', 'All services', 'focus-button focus-button-light') if home else ''
    return (
        f'<section class="focus-services{" focus-services-home" if home else ""}" id="services">'
        '<div class="focus-wrap"><div class="focus-section-heading">'
        '<div><p class="focus-kicker">Our services</p><h2>Cargo handling and storage.</h2></div>'
        f'{browse}</div>{service_grid(services)}</div></section>'
    )


def station_capacity(statistics, managed):
    metrics = (
        ('5,000 TEU', 'Container handling capacity'),
        ('3,000 units', 'Motor vehicle terminal capacity'),
        ('2008', 'Focus CFS incorporated'),
    )
    if managed:
        stats = ''.join(f'<li><strong>{escape(item["title"])}</strong></li>' for item in statistics)
    else:
        stats = ''.join(f'<li><strong>{value}</strong><span>{label}</span></li>' for value, label in metrics)
    return (
        f'<ul class="focus-wrap focus-metrics" aria-label="Station at a glance">{stats}</ul>'
    ) if stats else ''


def contact_panel():
    return (
        '<section class="focus-contact-panel"><div class="focus-wrap"><div>'
        '<p class="focus-kicker">Focus CFS · Kipevu</p><h2>Let’s move your cargo forward.</h2></div>'
        '<div class="focus-actions"><a class="focus-button" href="/quote">Request a quote</a>'
        '<a class="focus-button focus-button-outline" href="/contact">Contact us</a></div></div></section>'
    )


def homepage_contact(services):
    options = ''.join(f'<option>{escape(service["title"])}</option>' for service in services)
    return (
        '<section class="focus-home-contact" aria-labelledby="focus-contact-title"><div class="focus-wrap">'
        '<div class="focus-contact-intro"><div><h2 id="focus-contact-title">Get in touch</h2>'
        '<address><ul class="focus-contact-details" role="list">'
        '<li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3H4a1 1 0 0 0-1 1 17 17 0 0 0 17 17 1 1 0 0 0 1-1v-3l-5-2-2 2a13 13 0 0 1-7-7l2-2z"/></svg>'
        '<a href="tel:+254202171576">+254 20 217 1576</a></li>'
        '<li><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>'
        '<a href="mailto:info@focus.co.ke">info@focus.co.ke</a></li>'
        '<li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 10c0 5-7 11-7 11S5 15 5 10a7 7 0 0 1 14 0z"/><circle cx="12" cy="10" r="2.5"/></svg>'
        '<span>Pipeline Road, Kipevu, Changamwe, Mombasa</span></li>'
        '</ul></address></div><div class="focus-world-map">'
        f'{image("/_archive/contact-media/world.svg")}'
        '<a class="focus-map-marker" href="https://www.google.com/maps/search/?api=1&amp;query=Focus+Container+Freight+Station+Ltd%2C+Kipevu+Pipeline+Road%2C+Mombasa" '
        'target="_blank" rel="noopener" aria-label="Open Focus CFS in Google Maps (new tab)">'
        '<span class="focus-map-pulse" aria-hidden="true"></span>'
        '<span class="focus-map-label" aria-hidden="true">Kipevu, Mombasa</span></a></div></div></div>'
        '<div class="focus-contact-body"><div class="focus-wrap focus-contact-grid">'
        '<div class="focus-enquiry"><h3>Tell us about your cargo</h3>'
        '<form class="focus-enquiry-form" method="post" action="/contact" hidden>'
        '<label>Name<input name="name" autocomplete="name" required maxlength="120"></label>'
        '<label>Phone <span>(optional)</span><input name="phone" type="tel" autocomplete="tel" maxlength="40"></label>'
        '<label>Email<input name="email" type="email" autocomplete="email" required maxlength="254"></label>'
        '<label>Service<select name="service"><option>General enquiry</option>'
        f'{options}</select></label>'
        '<label class="focus-enquiry-wide">Message<textarea name="message" rows="4" required maxlength="1500"></textarea></label>'
        '<div class="focus-enquiry-wide"><button class="focus-button" type="submit">Open email draft</button>'
        '<p>Your email app opens with your enquiry ready to send.</p></div></form>'
        '<noscript><p>Email info@focus.co.ke with your enquiry.</p></noscript></div>'
        '<div class="focus-contact-video"><video id="focus-cargo-video" muted playsinline loop controls preload="none" '
        'poster="/_archive/contact-media/cargo-lifecycle.jpg" '
        'aria-label="Focus CFS cargo lifecycle">'
        f'<source src="{CARGO_LIFECYCLE_VIDEO}" type="video/mp4"></video>'
        '</div></div></div></section>'
    )


class Redesign:
    def __init__(self, admin, site, paths):
        self.admin = admin
        self.site = site
        self.stylesheet_url = self.versioned_asset('redesign.css')
        self.script_url = self.versioned_asset('redesign.js')
        self.pages = {path: content_html(site, relative) for path, relative in paths.items()}

    def versioned_asset(self, filename):
        asset = self.site / '_archive' / filename
        version = sha256(asset.read_bytes()).hexdigest()[:12]
        return f'/_archive/{filename}?v={version}'

    def bundled_photo(self, asset_path):
        path = '/_archive/redesign-media' + str(PurePosixPath(asset_path).with_suffix('.avif'))
        return path if (self.site / path.lstrip('/')).is_file() else None

    def published(self, section):
        return [entry for entry in self.admin.records(section, published=True) if entry['status'] == 'Published']

    def render(self, path, publication):
        source = self.pages.get(path)
        status = 200
        if publication:
            status, source = publication
        if source is None:
            return None

        services = self.published('content/services')
        navigation = self.admin.records('navigation', published=True)
        title, description = title_and_description(source)
        seo = next((item for item in self.admin.records('seo', published=True, overrides=True)
                    if item['destination'] == path), {})
        if title.endswith(' | Focus CFS | Focus CFS'):
            title = title.removesuffix(' | Focus CFS')
        title = seo.get('title') or title
        description = seo.get('body') or description

        if path == '/':
            hero = next(iter(self.published('content/homepage')), self.admin.defaults['content/homepage'][0])
            managed = self.admin.records('content/statistics', published=True, overrides=True)
            main = (
                page_hero('Container freight station · Mombasa', hero['title'], hero['body'],
                          item_image(hero), hero['alt'], home=True) +
                station_capacity(self.published('content/statistics'), managed) +
                organizations() + why_focus() + service_section(services, home=True) + homepage_contact(services)
            )
        elif path == '/services':
            main = (
                page_hero('Cargo handling in Kipevu', 'Services',
                          'Cargo handling, storage and on-site clearance at Focus CFS.',
                          SERVICE_PHOTO) +
                service_section(services) + contact_panel()
            )
        else:
            content = main_markup(source)
            main = f'<div class="focus-captured">{content}</div>'

        captured_styles = ''
        if path not in {'/', '/services'}:
            captured_styles = (
                '<link rel="stylesheet" href="/_archive/cms-public.css">' if publication else
                f'<link rel="stylesheet" href="{CSS_ROOT}/0-po6z9-hf80i.css">'
            )
        return status, (
            '<!doctype html><html lang="en-KE"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{escape(title)}</title><meta name="description" content="{escape(description, quote=True)}">'
            '<link rel="icon" href="/icon.png">'
            f'<link rel="stylesheet" href="{CSS_ROOT}/0oorjurf6ixqp.css">{captured_styles}'
            f'<link rel="stylesheet" href="{self.stylesheet_url}">'
            f'<script src="{self.script_url}" defer></script></head><body class="focus-site">'
            f'<a class="focus-skip" href="#main">Skip to content</a>{header(path, navigation, services)}'
            f'<main id="main">{main}</main>{footer()}</body></html>'
        )
