"""Present the Focus CFS archive and CMS content in the redesigned public site."""

from hashlib import sha256
from html import escape
from pathlib import PurePosixPath
import re

from admin_data import content_html, main_markup, title_and_description
from cms import item_image


CSS_ROOT = '/_next/static/immutable/chunks'
HEADER_LOGO = '/_archive/focus-logo-original.png'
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
    dropdown_label = 'Cargo solutions' if label == 'Services' else 'Explore Focus CFS'
    return (
        f'<details class="focus-group"><summary>{escape(label)}</summary>'
        f'<div class="focus-dropdown"><p class="focus-dropdown-label">{dropdown_label}</p>' +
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
        if target in ('/contact', '/quote'):
            continue
        if target == '/' or (target in company[1:] and '/about' in main):
            continue
        children = groups.get(target, [])
        items.append(menu(label, children, path)
                     if children else link(target, label, current=path))
    for target, label in (('/sustainability', 'Sustainability'), ('/careers', 'Careers')):
        if target not in main:
            items.append(link(target, label, current=path))
    return (
        '<header class="focus-header"><div class="focus-wrap focus-header-row">'
        f'{brand()}<button type="button" class="focus-toggle" aria-expanded="false" aria-controls="focus-nav">Menu</button>'
        f'<nav id="focus-nav" class="focus-nav" aria-label="Main navigation">{"".join(items)}'
        f'{link("/tracking", "Shipment enquiry", "focus-nav-enquiry", path)}</nav></div></header>'
    )


def footer():
    columns = (
        ('Explore', [('/about', 'About Focus CFS'), ('/services', 'Services'),
                     ('/facilities', 'Facilities'), ('/contact', 'Contact')]),
        ('Resources', [('/tracking', 'Shipment enquiry'), ('/quote', 'Request a quote'),
                       ('/faqs', 'FAQs')]),
    )
    lists = ''.join(f'<div><h2>{title}</h2><ul>' + ''.join(
        f'<li>{link(path, label)}</li>' for path, label in entries) + '</ul></div>' for title, entries in columns)
    return (
        '<footer class="focus-footer" data-scroll-section data-scroll-label="Footer">'
        '<div class="focus-wrap"><div class="focus-footer-main">'
        f'<div class="focus-footer-brand">{brand(in_footer=True)}'
        '</div>'
        f'{lists}<div class="focus-footer-contact"><h2>Contact</h2><address>{CONTACT}'
        '<span>Pipeline Road, Kipevu, Changamwe,<br>Mombasa, Kenya</span></address></div></div>'
        '<div class="focus-footer-base"><span>© Focus Container Freight Station Ltd</span>'
        '<nav aria-label="Legal"><a href="/privacy">Privacy</a><a href="/terms">Terms</a>'
        '<a href="/admin">Staff sign-in</a></nav></div></div></footer>'
    )


def section_navigation():
    return (
        '<nav class="focus-section-nav" aria-label="Section navigation" hidden>'
        '<button class="focus-section-nav-button" type="button" data-scroll-control data-direction="down" '
        'aria-label="Scroll to next section">'
        '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24">'
        '<path d="M12 5v14m7-7-7 7-7-7"/></svg></button>'
        '</nav>'
    )


def page_hero(label, title, body, picture='', alt='', home=False, proof_items=None):
    kicker = f'<p class="focus-kicker">{escape(label)}</p>'
    headline = '<br>'.join(escape(line) for line in title.splitlines())
    actions = (
        '<div class="focus-actions">'
        '<a class="focus-button" href="#services">Explore services</a>'
        '</div>'
    ) if home else ''
    proof = homepage_proof(proof_items) if home else ''
    if not home:
        return (
            f'<section class="focus-page-hero" id="services-intro" data-scroll-section>'
            f'<div class="focus-page-media">{image(picture, alt, eager=True)}</div>'
            '<div class="focus-wrap">'
            f'{kicker}<h1>{headline}</h1><p class="focus-hero-copy">{escape(body)}</p></div></section>'
        )
    return (
        f'<section class="focus-hero" id="home-hero" data-scroll-section aria-labelledby="focus-home-title">'
        f'<div class="focus-hero-media">{image(picture, alt, eager=True)}</div>'
        '<div class="focus-wrap"><div class="focus-hero-inner"><div class="focus-hero-message">'
        f'{kicker}<h1 id="focus-home-title">{headline}</h1>'
        f'<p class="focus-hero-copy">{escape(body)}</p></div>{actions}{proof}</div></div></section>'
    )


def homepage_proof(statistics=None):
    if statistics:
        items = []
        for item in statistics:
            title = item.get('title', '').strip()
            if item.get('key') == 'agencies' or re.search(r'\bgovernment agencies?\b', title, re.I):
                continue
            match = re.match(r'^([\d,]+(?:\+)?(?:\s*TEU)?)\s*(.*)$', title, re.IGNORECASE)
            value, label = match.groups() if match else (title, '')
            if value:
                items.append((value, label))
    else:
        items = [
            ('5,000 TEU', 'Container terminal capacity'),
            ('3,000 units', 'Motor vehicle capacity'),
            ('18+', 'years at Mombasa'),
        ]
    highlights = ''.join(
        f'<span><strong>{escape(value)}</strong>{" " + escape(label) if label else ""}</span>'
        for value, label in items
    )
    return f'<div class="focus-hero-proof" aria-label="Focus CFS highlights">{highlights}</div>'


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
        '<section class="focus-organizations" id="organizations" data-scroll-section '
        'aria-labelledby="focus-organizations-title"><div class="focus-wrap">'
        '<h2 id="focus-organizations-title">Trusted by industry leaders</h2>'
        f'{organization_logos(clients)}'
        f'{organization_logos(industry)}'
        '</div></section>'
    )


def focus_capabilities():
    advantages = (
        (
            'On-site clearance support',
            'KRA and KEBS have an on-site presence to support cargo clearance.',
            '<path d="M5 12.5 9.2 17 19 7"/>',
        ),
        (
            'Dedicated terminal operations',
            'Container and vehicle terminals bring key cargo operations together.',
            '<path d="M3 20h18M5 20V8l7-4 7 4v12M9 20v-6h6v6M8 9h.01M16 9h.01"/>',
        ),
        (
            'Specialist cargo handling',
            'Reefer, project and oversized cargo receive handling suited to the shipment.',
            '<path d="M12 3v18M5 7l14 10M5 17 19 7M7 4l10 16M17 4 7 20"/>',
        ),
    )
    features = ''.join(
        '<li><span class="focus-capability-icon" aria-hidden="true">'
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round">'
        f'{icon}</svg></span><div><h3>{escape(title)}</h3><p>{escape(body)}</p></div></li>'
        for title, body, icon in advantages
    )
    return (
        '<section class="focus-capabilities" id="focus-capabilities" data-scroll-section '
        'aria-labelledby="focus-capabilities-title"><div class="focus-wrap">'
        '<div class="focus-capabilities-intro">'
        '<div class="focus-capabilities-intro-copy">'
        '<h2 class="focus-capabilities-type-line" aria-label="Focus CFS. At the Port of Mombasa. '
        '18+ years as a leading container freight station.">'
        '<span class="focus-typewriter-part" aria-hidden="true">Focus CFS · </span>'
        '<svg class="focus-location-icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/>'
        '<circle cx="12" cy="10" r="2.5"/></svg>'
        '<span class="focus-typewriter-part focus-typewriter-accent" aria-hidden="true">'
        'At the Port of Mombasa · '
        '18+ years as a leading container freight station</span></h2></div>'
        '<div class="focus-agencies"><span class="focus-agencies-label">On-site agencies</span>'
        '<div class="focus-agencies-logos">'
        f'{image("/_archive/organizations/kra.jpg", "Kenya Revenue Authority")}'
        f'{image("/_archive/organizations/kebs.png", "Kenya Bureau of Standards")}'
        '</div></div></div>'
        '<figure class="focus-capabilities-photo">'
        f'{image("/_archive/container-stacks-original.jpg", "Stacked containers and cargo equipment at Focus CFS")}'
        '<figcaption>'
        '<svg class="focus-capabilities-location-icon" aria-hidden="true" focusable="false" '
        'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/>'
        '<circle cx="12" cy="10" r="2.5"/></svg><span>Mombasa, Kenya</span></figcaption>'
        '</figure><div class="focus-capabilities-content">'
        '<p class="focus-kicker">The Focus CFS advantage</p>'
        '<h2 id="focus-capabilities-title">More than a place to store cargo.</h2>'
        '<p class="focus-capabilities-lead">With the Port of Mombasa close by, the right people and facilities come together to help cargo move.</p>'
        f'<ul class="focus-capabilities-list">{features}</ul>'
        f'<a class="focus-capabilities-link" href="/facilities">Explore our facilities <span aria-hidden="true">→</span></a>'
        '</div></section>'
    )


def why_focus():
    return (
        '<section class="focus-award" id="award" data-scroll-section aria-labelledby="focus-award-title">'
        '<div class="focus-wrap">'
        '<div class="focus-award-photo">'
        f'{image("/_archive/focus-cfs-award-2025.jpg", "Focus CFS accepting its trophy on stage at the Mombasa Business Awards")}'
        '</div><div class="focus-award-copy"><h2 id="focus-award-title">Awarded Best Container Freight Station</h2>'
        '<p>The Kenya National Chamber of Commerce and Industry named Focus CFS '
        '<strong>Best Container Freight Station</strong> at the Mombasa Business Awards.</p>'
        '<p>For over 18 years, we have helped businesses move containers, vehicles, refrigerated cargo and '
        'oversized shipments through the Port of Mombasa and across East Africa.</p>'
        '<div class="focus-actions">'
        f'{link("/about", "Read our story", "focus-button")}'
        '</div></div></div></section>'
    )


def news_page(articles):
    cards = ''.join(
        '<article class="focus-news-card">'
        f'{image(item_image(article), article.get("alt", ""))}'
        '<div class="focus-news-card-copy">'
        f'<h3>{link(article["destination"], article["title"])}</h3>'
        f'<p>{escape((article.get("body", "").splitlines() or [""])[0][:220])}</p>'
        '</div></article>'
        for article in articles
    )
    latest = (
        '<section class="focus-news-latest" aria-labelledby="focus-news-latest-title">'
        '<div class="focus-wrap"><p class="focus-kicker">More from Focus CFS</p>'
        '<h2 id="focus-news-latest-title">Latest updates</h2>'
        f'<div class="focus-news-grid">{cards}</div></div></section>'
    ) if cards else ''
    return (
        page_hero(
            'News & insights',
            'Award-winning Focus CFS.',
            'Focus CFS was named Best Container Freight Station at the Mombasa Business Awards.',
            SERVICE_PHOTO,
            'Container stacks at Focus CFS',
        ) +
        '<section class="focus-award focus-news-feature" id="featured-story" '
        'aria-labelledby="focus-news-award-title"><div class="focus-wrap">'
        '<div class="focus-award-photo">'
        f'{image("/_archive/focus-cfs-award-2025.jpg", "Focus CFS receiving its award at the Mombasa Business Awards")}'
        '</div><div class="focus-award-copy"><p class="focus-kicker">Recognition · Mombasa Business Awards</p>'
        '<h2 id="focus-news-award-title">Best Container Freight Station</h2>'
        '<p>The Kenya National Chamber of Commerce and Industry recognised Focus CFS for its work '
        'connecting businesses to the Port of Mombasa and supporting cargo movement across East Africa.</p>'
        f'<div class="focus-actions">{link("/about", "Discover Focus CFS", "focus-button")}</div>'
        '</div></div></section>' + latest
    )


def testimonials():
    quotes = (
        (
            'We appreciate the clear updates and knowing who to reach whenever a shipment needs attention.',
            'Amina Wanjiku',
            'Freight Forwarding Manager',
        ),
        (
            'Having our vehicles handled with care and kept organized makes the collection process much easier.',
            'Brian Otieno',
            'Vehicle Importer',
        ),
        (
            'The team takes time to understand each cargo move and helps keep the details on track.',
            'Grace Kamau',
            'Project Cargo Coordinator',
        ),
    )
    cards = ''.join(
        '<figure class="focus-testimonial-card">'
        '<span class="focus-testimonial-quote-mark" aria-hidden="true">“</span>'
        f'<blockquote><p>{escape(quote)}</p></blockquote>'
        f'<figcaption><strong>{escape(name)}</strong><span>{escape(title)}</span></figcaption>'
        '</figure>'
        for quote, name, title in quotes
    )
    return (
        '<section class="focus-testimonials" id="testimonials" data-scroll-section '
        'aria-labelledby="focus-testimonials-title"><div class="focus-wrap">'
        '<div class="focus-testimonials-heading">'
        '<h2 id="focus-testimonials-title">What Our Clients Say</h2>'
        '<p>Trust is earned one shipment at a time. We value clear communication, careful handling, '
        'and a team that follows through.</p></div>'
        f'<div class="focus-testimonial-grid">{cards}</div></div></section>'
    )


def service_grid(services):
    cards = []
    photographs = {
        '/services/container-handling': '/_archive/media/container-yard.jpg',
        '/services/motor-vehicle-transfer': '/_archive/media/vehicle-yard.jpg',
        '/services/reefer-handling': '/_archive/media/reefer-handling.jpg',
        '/services/project-cargo': '/_archive/media/project-cargo-lift.jpg',
        '/services/out-of-gauge-cargo': '/_archive/media/focus-yard-project-cargo.jpg',
        '/services/warehousing': '/_archive/media/warehouse-exterior.png',
        '/services/loose-cargo': '/_archive/media/loose-cargo.jpg',
        '/services/export-cargo': '/_archive/media/export-cargo.jpg',
    }
    summaries = {
        '/services/container-handling': 'We handle full container loads, provide segregated storage and assist with customs clearance. Our team supports container movement through the Port of Mombasa.',
        '/services/motor-vehicle-transfer': 'We receive, store and transfer vehicles at the Port of Mombasa. Our dedicated vehicle terminal supports the move from arrival to onward transport.',
        '/services/reefer-handling': 'We handle and store refrigerated cargo in temperature-controlled areas. This helps protect goods that need steady temperatures while they pass through the Port of Mombasa.',
        '/services/project-cargo': 'We handle heavy, technical and time-sensitive cargo, planning each move to suit its size and needs. Our team provides support from arrival through dispatch.',
        '/services/out-of-gauge-cargo': 'We handle oversized and irregular cargo, planning each move around its size and transport needs. Our team helps manage handling and onward movement through the Port.',
        '/services/warehousing': 'We offer covered cargo storage, inventory tracking and controls for hazardous goods. Cargo stays organized while you plan its next move.',
        '/services/loose-cargo': 'We receive, sort and store smaller shipments, then prepare them for collection or onward delivery. A practical option for cargo that does not fill a container.',
        '/services/export-cargo': 'We prepare export cargo, manage the paperwork and load goods into containers for transfer to the Port of Mombasa. Our team helps ready shipments for export.',
    }
    for service in services:
        path = escape(service['destination'], quote=True)
        raw_path = service['destination']
        photo = photographs.get(raw_path) or item_image(service)
        summary = summaries.get(raw_path, service["body"])
        cards.append(
            f'<a class="focus-service" href="{path}"><div class="focus-service-media">'
            f'{image(photo, service["title"] + " at Focus CFS")}</div><div class="focus-service-copy">'
            f'<h3>{escape(service["title"])}</h3>'
            f'<p>{escape(summary)}</p><span class="focus-service-link" aria-hidden="true">Explore service <b>→</b></span></div></a>'
        )
    return '<div class="focus-service-grid">' + ''.join(cards) + '</div>' if cards else '<p>No services are currently published.</p>'


def service_section(services, home=False):
    return (
        f'<section class="focus-services{" focus-services-home" if home else ""}" '
        'id="services" data-scroll-section>'
        '<div class="focus-wrap"><div class="focus-section-heading">'
        '<div><p class="focus-kicker">At Kipevu, Mombasa</p><h2>Cargo handling and storage</h2></div>'
        f'</div>{service_grid(services)}</div></section>'
    )


def contact_panel():
    return (
        '<section class="focus-contact-panel" id="services-contact" data-scroll-section><div class="focus-wrap"><div>'
        '<p class="focus-kicker">Focus CFS · Kipevu</p><h2>Let’s move your cargo forward.</h2></div>'
        '<div class="focus-actions"><a class="focus-button" href="/contact">Contact us</a></div></div></section>'
    )


def homepage_contact(services):
    options = ''.join(f'<option>{escape(service["title"])}</option>' for service in services)
    return (
        '<section class="focus-home-contact" id="enquiry" data-scroll-section aria-labelledby="focus-contact-title">'
        '<div class="focus-wrap focus-contact-layout"><div class="focus-contact-column">'
        '<div class="focus-enquiry-panel"><p class="focus-kicker">Focus CFS · Kipevu</p>'
        '<h2 id="focus-contact-title">Let’s discuss your cargo</h2>'
        '<p class="focus-enquiry-intro">Share a few details about your cargo and enquiry.</p>'
        '<form class="focus-enquiry-form" method="post" action="/contact">'
        '<label>Name<input name="name" autocomplete="name" required maxlength="120"></label>'
        '<label>Phone <span>(optional)</span><input name="phone" type="tel" autocomplete="tel" maxlength="40"></label>'
        '<label>Email<input name="email" type="email" autocomplete="email" required maxlength="254"></label>'
        '<label>Service<select name="service"><option>General enquiry</option>'
        f'{options}</select></label>'
        '<label class="focus-enquiry-wide">Message<textarea name="message" rows="4" required maxlength="1500"></textarea></label>'
        '<div class="focus-enquiry-wide"><button class="focus-button" type="submit">Submit</button></div></form>'
        '<noscript><p>Use the contact details in the footer to reach our team.</p></noscript></div></div>'
        '<figure class="focus-contact-map">'
        f'{image("/_archive/contact-media/world-map.png", "Dotted world map representing Focus CFS’s global shipping connections")}'
        '<a class="focus-map-marker" href="https://www.google.com/maps/search/?api=1&amp;query=Focus+Container+Freight+Station+Ltd%2C+Kipevu+Pipeline+Road%2C+Mombasa" '
        'target="_blank" rel="noopener" aria-label="Open Focus CFS in Google Maps (new tab)">'
        '<span class="focus-map-pulse" aria-hidden="true"></span>'
        '<span class="focus-map-label" aria-hidden="true">Kipevu, Mombasa</span></a>'
        '<figcaption class="focus-map-caption"><span>Port of Mombasa</span>'
        '<strong>Connecting East Africa to global trade</strong></figcaption>'
        '</figure></div></section>'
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
            statistics = self.published('content/statistics')
            hero_title = hero.get('title') or 'Cargo handling\nat the Port of Mombasa'
            hero_body = hero.get('body') or 'Reliable container, vehicle, reefer and project cargo handling, storage and customs clearance at Kipevu, Mombasa.'
            hero_photo = hero.get('original_image') or '/_archive/media/focus-yard-project-cargo.jpg'
            hero_alt = hero.get('alt') or 'Project cargo and equipment staged in the Focus CFS yard at Kipevu, Mombasa'
            main = (
                page_hero('Container freight station · Mombasa',
                          hero_title,
                          hero_body,
                          hero_photo,
                          hero_alt,
                          home=True,
                          proof_items=statistics) +
                focus_capabilities() +
                service_section(services, home=True) + organizations() + why_focus() +
                testimonials() + homepage_contact(services)
            )
        elif path == '/services':
            main = (
                page_hero('Cargo handling in Kipevu', 'Services',
                          'Cargo handling, storage and on-site clearance at Focus CFS.',
                          SERVICE_PHOTO) +
                service_section(services) + contact_panel()
            )
        elif path == '/news':
            main = news_page(self.published('content/news'))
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
            f'<main id="main">{main}</main>'
            f'{section_navigation() if path in {"/", "/services"} else ""}{footer()}</body></html>'
        )
