"""Present the Focus CFS archive and CMS content in the redesigned public site."""

from hashlib import sha256
from html import escape
from pathlib import PurePosixPath
import re

from admin_data import HERO_DESCRIPTION, HERO_TITLE, SERVICES, content_html, main_markup, title_and_description
from cms import item_image


CSS_ROOT = '/_next/static/immutable/chunks'
HEADER_LOGO = '/_archive/focus-logo-original.png'
SERVICE_PHOTO = '/images/container-stacks.jpg'
CARGO_LIFECYCLE_VIDEO = '/_archive/contact-media/cargo-lifecycle.mp4'
CONTACT = '<a href="tel:+254202171576">+254 020 217 1576</a><a href="mailto:info@focus.co.ke">info@focus.co.ke</a>'

PAGE_INTROS = {
    '/about': (
        'About Focus CFS',
        'Focus CFS supports importers, exporters and logistics partners with cargo handling, storage and release through the Port of Mombasa.',
    ),
    '/facilities': (
        'Our facilities at Kipevu',
        'Our container yard, vehicle terminal and warehouse are on one secure site, with separate areas for different types of cargo.',
    ),
    '/quote': (
        'Plan your next cargo move with Focus CFS',
        'Share your cargo type, quantity, timing and destination. Our team will confirm suitable handling and storage options at Kipevu.',
    ),
    '/contact': (
        'Contact Focus CFS',
        'Visit us on Pipeline Road in Kipevu, Changamwe, or call, email or message our team.',
    ),
    '/faqs': (
        'Answers to common cargo questions',
        'Find information about documents, payment, gate passes and cargo collection.',
    ),
    '/sustainability': (
        'Safe work. Responsible operations.',
        'We train our team, manage safety risks and look for ways to reduce our impact on the environment.',
    ),
    '/careers': (
        'Build your career at Focus CFS',
        'Join our team at Kipevu and help handle cargo moving through the Port of Mombasa.',
    ),
    '/tracking': (
        'Get an update on your shipment',
        'Provide your shipment reference. Our operations team will review the details and contact you with an update.',
    ),
}

SERVICE_COPY = {
    'container-handling': (
        'Efficient Container Handling. Secure Storage. Controlled Release.',
        'Focus CFS provides professional container handling and storage for import and transit cargo moving through the Port of Mombasa. Our dedicated 5,000 TEU yard, operational infrastructure and established procedures support shipping lines, major importers, clearing agents and transporters.',
        'From container receipt to authorised release, we maintain structured cargo management, operational oversight and documented handling procedures.',
    ),
    'motor-vehicle-transfer': (
        'Dedicated Vehicle Handling. Organised Storage. Controlled Release.',
        'Focus CFS operates a dedicated vehicle terminal with capacity for up to 3,000 units. We serve vehicle importers, dealers, clearing agents and fleet operators moving vehicles through the Port of Mombasa.',
        'Vehicles are received, recorded and stored separately from container cargo. Authorised representatives collect vehicles after the required release documents are confirmed.',
    ),
    'reefer-handling': (
        'Specialist Reefer Handling. Coordinated Cargo Release.',
        'Focus CFS coordinates the receipt, placement and release of reefer containers carrying perishable and other temperature-sensitive cargo through the Port of Mombasa. The facility has 36 plug-in points for reefer containers.',
        'Our team works with appointed agents to confirm handling arrangements. Provide the shipment reference, cargo type, expected arrival date and any specific requirements before transfer.',
    ),
    'project-cargo': (
        'Planned Handling for Heavy and Project Cargo.',
        'Focus CFS coordinates the receipt, handling and staging of heavy or complex project cargo moving through the Port of Mombasa. Arrangements are assessed for each consignment.',
        'Our operations team reviews cargo dimensions, weight, lifting points, shipment details and timing to determine the handling and staging requirements before transfer.',
    ),
    'out-of-gauge-cargo': (
        'Specialist Handling for Out-of-Gauge Cargo.',
        'Focus CFS assesses handling and staging requirements for out-of-gauge cargo moving through the Port of Mombasa. Each load is reviewed before transfer.',
        'Provide the cargo dimensions, weight and lifting details so our operations team can evaluate the requirements and coordinate the next steps.',
    ),
    'warehousing': (
        'Covered Warehousing. Organised Inventory. Controlled Release.',
        'Focus CFS provides covered storage for accepted palletised and loose cargo moving through the Port of Mombasa. Designated storage areas and cargo records support orderly handling and inventory control.',
        'Goods are held pending collection or onward movement and released to authorised parties. Provide the cargo description, package count and expected storage period so our team can confirm arrangements.',
    ),
    'loose-cargo': (
        'LCL Cargo Handling. Accurate Sorting. Organised Release.',
        'Focus CFS handles less-than-container-load (LCL) cargo received in shared containers. Shipments are unloaded, identified by recipient or reference, recorded and prepared for storage and release.',
        'Provide the shipment reference, cargo description, package count and planned collection details. Confirm release documents with your clearing agent before collection.',
    ),
    'export-cargo': (
        'Export Cargo Handling. Coordinated Preparation. Port Transfer.',
        'Focus CFS receives and prepares export cargo for transfer through the Port of Mombasa. Services include cargo staging and consolidation in accordance with the shipment plan.',
        'Provide the shipment reference, cargo description, package count and planned dispatch date so our operations team can coordinate preparation and transfer requirements.',
    ),
}

SERVICE_PROCESS_INTROS = {
    'container-handling': 'Containers are received, recorded, positioned and released through a coordinated yard process.',
    'motor-vehicle-transfer': 'Vehicles are transferred, recorded, stored and released through a dedicated terminal process.',
    'reefer-handling': 'Refrigerated containers are coordinated from arrival and positioning through verified release.',
    'project-cargo': 'Each project cargo consignment is assessed, staged and dispatched to its agreed plan.',
    'out-of-gauge-cargo': 'Each out-of-gauge load is assessed, staged and prepared for authorised onward dispatch.',
    'warehousing': 'Cargo is received, recorded, stored and prepared for authorised collection or onward movement.',
    'loose-cargo': 'Shared-container cargo is received, sorted, recorded and released by consignment.',
    'export-cargo': 'Export consignments are received, staged, documented and prepared for port transfer.',
}
def link(path, label, style='', current=''):
    active = ' aria-current="page"' if path == current else ''
    external = ''
    if path.startswith(('http://', 'https://')):
        external = ' target="_blank" rel="noopener noreferrer"'
    return f'<a class="{style}" href="{escape(path, quote=True)}"{active}{external}>{escape(label)}</a>'


def image(source, alt='', eager=False):
    if not source:
        return ''
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="{escape(source, quote=True)}" alt="{escape(alt, quote=True)}" {loading} decoding="async">'


def replace_text_lead(content, copy):
    pattern = r'(<(?:p|div)\b[^>]*class="[^"]*\btext-lead\b[^"]*"[^>]*>).*?(</(?:p|div)>)'
    return re.sub(pattern, lambda match: match.group(1) + escape(copy) + match.group(2),
                  content, count=1, flags=re.S)


def replace_paragraphs(content, copies):
    index = 0

    def replace(match):
        nonlocal index
        if index >= len(copies):
            return match.group(0)
        copy = copies[index]
        index += 1
        return match.group(1) + escape(copy) + match.group(2)

    return re.sub(r'(<p\b[^>]*>).*?(</p>)', replace, content, count=len(copies), flags=re.S)


def plain_language_copy(content, path):
    if path.startswith('/services/'):
        slug = path.rstrip('/').rsplit('/', 1)[-1]
        service_copy = SERVICE_COPY.get(slug)
        if not service_copy:
            return content
        content = re.sub(
            r'(<section\b(?=[^>]*\bid="capabilities")[^>]*)(>)',
            r'\1 data-focus-service-scope="true"\2', content, count=1,
        )
        content = replace_text_lead(content, service_copy[0])
        overview = re.search(r'<section\b[^>]*id="overview"[^>]*>.*?</section>', content, re.S)
        if overview:
            section = replace_paragraphs(overview.group(0), service_copy[1:])
            content = content[:overview.start()] + section + content[overview.end():]
        content = content.replace('Good to know', 'Collection guidance')
        content = content.replace('>Related</p>', '>Explore services</p>')
        content = content.replace('KEBS, KRA and KPS', 'KRA | KEBS | KPS')
        if slug == 'container-handling':
            content = content.replace('What happens if my Delivery Order expires before I process my gate pass?',
                                      'What should I do if my Delivery Order expires before I get a gate pass?')
        elif slug == 'reefer-handling':
            content = content.replace(
                'We coordinate reefer container receipt, designated placement, applicable connection arrangements and release.',
                'We coordinate the receipt, handling, designated positioning and applicable electrical connection of refrigerated containers, alongside the necessary documentation and release arrangements to support the proper handling of temperature-sensitive cargo.',
            )
            content = re.sub(
                r'(<section\b[^>]*data-focus-page="reefer"[^>]*>.*?<h2\b[^>]*>)Reefer Handling(</h2>)',
                r'\1Reefer Container Handling\2', content, count=1, flags=re.S,
            )
            content = content.replace(
                'A coordinated process for receiving, positioning and releasing reefer containers.',
                'A structured operational process for receiving, positioning and releasing refrigerated containers.',
            )
            replacements = {
                'Reefer Container Receipt': 'Container Receipt &amp; Verification',
                'Reefer Transfer and Receipt': 'Container Receipt &amp; Verification',
                'Designated Reefer Handling Area': 'Designated Positioning &amp; Connection',
                'Designated Placement and Connection': 'Designated Positioning &amp; Connection',
                'Shipment Documentation Coordination': 'Documentation &amp; Release Verification',
                'Pre-release Documentation and Checks': 'Documentation &amp; Release Verification',
                'Authorised Cargo Release': 'Authorised Container Release',
                'Reefer units are transferred to the facility and received in the designated handling area.':
                    'Reefer containers are received and relevant shipment and container details recorded.',
                'Reefer containers carrying temperature-sensitive cargo are received and recorded.':
                    'Reefer containers are received and relevant shipment and container details recorded.',
                'Units are placed in the designated reefer handling area.':
                    'Containers are positioned in designated reefer areas, with electrical connection arrangements made where applicable.',
                'Shipment documents and release requirements are coordinated with appointed agents.':
                    'Relevant shipment documentation and release requirements are coordinated and verified.',
                'Shipment details and required documents are coordinated with appointed agents before transfer.':
                    'Shipment details, arrival information and relevant documentation are coordinated with appointed agents ahead of arrival.',
                'Units are positioned and connected at designated points where required.':
                    'Containers are positioned in designated reefer areas, with electrical connection arrangements made where applicable.',
                'Applicable checks and release documents are coordinated before cargo is released.':
                    'Relevant shipment documentation and release requirements are coordinated and verified.',
            }
            for original, updated in replacements.items():
                content = content.replace(original, updated)
            content = content.replace(
                'A coordinated process for receiving, positioning and releasing reefer containers.',
                'A structured operational process for receiving, positioning and releasing refrigerated containers.',
            )
            content = content.replace(
                'Shipment documents are coordinated with the appointed agent before release.',
                'Relevant shipment documentation and release requirements are coordinated and verified.',
            )
            content = content.replace(
                'Containers are released to authorised parties after required checks are complete.',
                'Containers are released to authorised representatives upon fulfilment of applicable release requirements.',
            )
            content = content.replace(
                'Cargo is released to authorised representatives after release documents are confirmed.',
                'Containers are released to authorised representatives upon fulfilment of applicable release requirements.',
            )
        process_intro = SERVICE_PROCESS_INTROS.get(slug)
        process_section = re.search(
            r'<section\b(?=[^>]*\bid="process")[^>]*>.*?</section>', content, re.S,
        )
        if process_intro and process_section:
            section = re.sub(
                r'(<div\b[^>]*class="[^"]*\btext-lead\b[^"]*"[^>]*>).*?(</div>)',
                lambda match: match.group(1) + escape(process_intro) + match.group(2),
                process_section.group(0), count=1, flags=re.S,
            )
            section = re.sub(
                r'<p\b(?=[^>]*\bclass="[^"]*\beyebrow\b[^"]*")[^>]*>.*?Workflow.*?</p>',
                '', section, count=1, flags=re.S,
            )
            section = re.sub(
                r'(<h2\b[^>]*class="[^"]*)\bmt-6\s+', r'\1', section, count=1,
            )
            content = content[:process_section.start()] + section + content[process_section.end():]
        content = content.replace('Every stage happens inside the same perimeter, with the agencies that release your cargo already on site.',
                                  'Each step happens at Kipevu, with KRA, Kenya Police and KEBS on site. Customized free storage days and 24/7 operations keep cargo moving.')
        content = content.replace('Get a quote for this', 'Request a quote')
        return content

    page_copy = PAGE_INTROS.get(path)
    if not page_copy:
        return content
    title, lead = page_copy
    content = re.sub(r'(<h1\b[^>]*>).*?(</h1>)',
                     lambda match: match.group(1) + escape(title) + match.group(2),
                     content, count=1, flags=re.S)
    content = replace_text_lead(content, lead)

    if path == '/about':
        overview = re.search(r'<section\b[^>]*id="overview"[^>]*>.*?</section>', content, re.S)
        if overview:
            section = re.sub(r'(<h2\b[^>]*>).*?(</h2>)',
                             r'\1Experience and capacity in cargo handling\2',
                             overview.group(0), count=1, flags=re.S)
            lead_copy = (
                'Focus Container Freight Station is a premier Container handling and storage facility at the Port of Mombasa, serving leading global brands, shipping lines and trade partners with efficient, reliable cargo solutions.'
            )
            section = re.sub(
                r'(<(?:p|div)\b[^>]*class="[^"]*\btext-lead\b[^"]*"[^>]*>).*?(</(?:p|div)>)',
                lambda match: match.group(1) + lead_copy + match.group(2),
                section,
                count=1,
                flags=re.S,
            )
            cargo_copy = (
                'With capacity for <strong>5,000 TEUs</strong> and a dedicated vehicle terminal accommodating '
                '<strong>3,000 units</strong>, we provide professional container handling, vehicle storage, '
                'reefer, project cargo, out-of-gauge cargo and secure warehousing — backed by efficient '
                'operations and a commitment to excellence.'
            )
            section = re.sub(
                r'(<p class="mt-5 text-\[1rem\] leading-relaxed text-steel-700">).*?(</p>)',
                lambda match: match.group(1) + cargo_copy + match.group(2),
                section,
                count=1,
                flags=re.S,
            )
            content = content[:overview.start()] + section + content[overview.end():]
    elif path == '/tracking':
        content = content.replace('Submit Your Reference', 'Submit a Shipment Enquiry')
        content = content.replace('Submit Shipment Enquiry', 'Submit Enquiry')
        content = content.replace('Reference received', 'Enquiry received')
        content = content.replace(
            'The container number, bill of lading or your own reference — plus how to reach you.',
            'We receive your shipment reference and contact details to identify the consignment concerned.',
        )
        content = content.replace('Operational review', 'Verification &amp; Review')
        content = content.replace(
            'Our team checks the relevant yard and documentation records.',
            'Our operations team reviews the relevant cargo records, yard information and documentation status.',
        )
        content = content.replace('>Response<', '>Feedback &amp; Guidance<')
        content = content.replace(
            'We contact you with the available update and any actions required before release.',
            'We provide an update on the shipment status and advise on any outstanding requirements or next steps relating to cargo release or collection.',
        )
    return content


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
    groups = {
        '/services': [(target['destination'], target['title']) for target in services],
    }
    items = []
    if '/' in main:
        items.append(link('/', 'Home', current=path))
    for target, label in main.items():
        if target in ('/contact', '/quote', '/facilities', '/news'):
            continue
        if target in ('/', '/sustainability', '/careers'):
            continue
        children = groups.get(target, [])
        items.append(menu(label, children, path)
                     if children else link(target, label, current=path))
    return (
        '<header class="focus-header"><div class="focus-wrap focus-header-row">'
        f'{brand()}<button type="button" class="focus-toggle" aria-expanded="false" aria-controls="focus-nav">Menu</button>'
        f'<nav id="focus-nav" class="focus-nav" aria-label="Main navigation">{"".join(items)}'
        f'{link("/tracking", "Shipment enquiry", "focus-nav-enquiry", path)}</nav></div></header>'
    )


def add_about_sustainability(content, sustainability_source):
    sustainability_main = main_markup(sustainability_source)
    sections = []
    for section_id in ('policy', 'practice', 'quality'):
        match = re.search(
            rf'<section\b(?=[^>]*\bid="{section_id}")[^>]*>.*?</section>',
            sustainability_main,
            re.S,
        )
        if match:
            sections.append(match.group(0))
    if not sections:
        return content

    tab = (
        '<li class="shrink-0"><a href="#sustainability" class="relative flex h-11 items-center '
        'rounded-full px-3.5 text-[0.8125rem] font-medium whitespace-nowrap transition-colors sm:h-9 '
        'text-steel-600 hover:text-navy-900">Sustainability</a></li>'
    )
    pattern = r'(<nav\b[^>]*aria-label="On this page"[^>]*>.*?<ul\b[^>]*>.*?)(</ul>\s*</div>\s*</nav>)'
    content = re.sub(pattern, lambda match: match.group(1) + tab + match.group(2), content,
                     count=1, flags=re.S)
    sustainability = (
        '<div id="sustainability" class="scroll-mt-36" aria-label="Sustainability, health and safety">'
        + ''.join(sections) + '</div>'
    )
    return content + sustainability


def embed_about_proof(content):
    section_pattern = r'<section aria-label="Company at a glance"[^>]*>.*?</section>'
    section = re.search(section_pattern, content, re.S)
    if not section:
        return content

    metrics = []
    pattern = r'<span role="img" aria-label="([^"]+)"[^>]*>.*?</span>.*?<p class="mt-5[^\"]*">(.*?)</p>'
    for value, label in re.findall(pattern, section[0], re.S):
        label = re.sub(r'<[^>]+>', '', label).strip()
        if label.lower() in {'government agencies', 'on-site agencies'}:
            continue
        value = value.replace(',', '').strip()
        if value.startswith('18+'):
            metrics.append('<span><strong>18+</strong> years in operation</span>')
            continue
        metrics.append(f'<span><strong>{escape(value)}</strong> {escape(label)}</span>')
    if not metrics:
        return content

    proof = (
        '<div class="focus-about-proof"><div class="focus-hero-proof" aria-label="Focus CFS highlights">'
        + ''.join(metrics) + '</div></div>'
    )
    content = content[:section.start()] + content[section.end():]
    hero_end = content.find('</section>')
    shell_end = content.rfind('</div>', 0, hero_end)
    if shell_end < 0:
        return content
    return content[:shell_end] + proof + content[shell_end:]


def service_get_started_section(content, path):
    service_name = dict(SERVICES).get(path.rstrip('/').rsplit('/', 1)[-1])
    if not service_name:
        return content

    def update_section(match):
        section = match.group(0)
        if 'Get started' not in section or not re.search(r'<h2\b[^>]*>Moving\b', section):
            return section
        section = section.replace('>Get started</p>', f'>{escape(service_name)}</p>', 1)
        return re.sub(r'(<h2\b[^>]*>)Moving\b.*?(</h2>)', r'\1Get started\2',
                      section, count=1, flags=re.S)

    return re.sub(r'<section\b[^>]*>.*?</section>', update_section, content, count=0, flags=re.S)


def footer():
    columns = (
        ('Explore', [('/about', 'About Focus CFS'), ('/services', 'Services'),
                     ('/facilities', 'Facilities'), ('https://app.algolytech.com', 'Track & Trace'),
                     ('/contact', 'Contact')]),
        ('Resources', [('/tracking', 'Shipment enquiry'), ('/quote', 'Request a quote'),
                       ('/faqs', 'FAQs')]),
        ('Useful links', [
            ('https://kwatos.kpa.co.ke/', 'KPA KWATOS'),
            ('https://icms.kra.go.ke/', 'KRA iCMS'),
            ('https://www.maersk.com/', 'Maersk'),
            ('https://www.msc.com/', 'MSC'),
            ('https://www.cma-cgm.com/', 'CMA CGM'),
            ('https://www.hapag-lloyd.com/', 'Hapag-Lloyd'),
        ]),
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


def page_hero(label, title, body, picture='', alt='', home=False, proof_items=None):
    kicker = f'<p class="focus-kicker">{escape(label)}</p>'
    headline = '<br>'.join(escape(line) for line in title.splitlines())
    actions = (
        '<div class="focus-actions">'
        '<a class="focus-button" href="/quote">Plan a cargo move</a>'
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
        ('kra.png', 'Kenya Revenue Authority'),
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
            'On-site agencies',
            'KEBS, KRA and Kenya Police (KPS) are represented at the station. Contact our team about the requirements for your cargo.',
            '<path d="M5 12.5 9.2 17 19 7"/>',
        ),
        (
            'Separate cargo terminals',
            'Container storage and vehicle handling use separate terminals, with designated areas for each cargo type.',
            '<path d="M3 20h18M5 20V8l7-4 7 4v12M9 20v-6h6v6M8 9h.01M16 9h.01"/>',
        ),
        (
            'Specialist cargo handling',
            'We handle reefer, perishable, project and out-of-gauge cargo. Contact our team to discuss your shipment requirements.',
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
        '<h2 class="focus-capabilities-type-line" aria-label="Focus CFS. Kipevu, Mombasa.'
'">'
        '<span class="focus-typewriter-part" aria-hidden="true">Focus CFS · </span>'
        '<svg class="focus-location-icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/>'
        '<circle cx="12" cy="10" r="2.5"/></svg>'
        '<span class="focus-typewriter-part focus-typewriter-accent" aria-hidden="true">'
        'Kipevu, Mombasa'
        '</span></h2></div>'
        '<div class="focus-agencies"><span class="focus-agencies-label">On-site agencies</span>'
        '<div class="focus-agencies-logos">'
        f'{image("/_archive/organizations/kra.png", "Kenya Revenue Authority")}'
        f'{image("/_archive/organizations/kebs.png", "Kenya Bureau of Standards")}'
        f'{image("/_archive/organizations/kenya-police.png", "Kenya Police")}'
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
        '<h2 id="focus-capabilities-title">The Focus CFS Advantage</h2>'
        '<p class="focus-capabilities-lead">Port access. Dedicated terminals. On-site agencies.</p>'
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
        '</div><div class="focus-award-copy"><h2 id="focus-award-title">Recognised as Mombasa’s best container freight station</h2>'
        '<p>The Kenya National Chamber of Commerce and Industry named Focus CFS '
        '<strong>Best Container Freight Station</strong> at the Mombasa Business Awards.</p>'
        '<p>Since 2008, we have helped move containers, vehicles, reefer and perishable goods, and oversized cargo through Mombasa.</p>'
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
            'News',
            'Updates from Focus CFS',
            'Company news, service updates and stories from our work in Mombasa.',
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
        '<h2 id="focus-testimonials-title">Client Testimonials</h2>'
        '<p>Building Trust Through Reliable Service.</p></div>'
        f'<div class="focus-testimonial-grid">{cards}</div></div></section>'
    )


def service_grid(services, unwrapped=False):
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
        '/services/container-handling': 'Professional handling, storage and controlled release for import and transit containers.',
        '/services/motor-vehicle-transfer': 'Coordinated port transfer, dedicated vehicle storage and authorised collection.',
        '/services/reefer-handling': 'Reefer handling with 36 plug-in points for temperature-sensitive cargo.',
        '/services/project-cargo': 'Planned handling and staging for heavy or complex project cargo.',
        '/services/out-of-gauge-cargo': 'Planned handling for cargo exceeding standard container dimensions.',
        '/services/warehousing': 'Covered storage with structured inventory management for palletised and loose cargo.',
        '/services/loose-cargo': 'Shared-container cargo sorted, recorded and prepared for authorised collection.',
        '/services/export-cargo': 'Export cargo receipt, staging and preparation for transfer through Mombasa.',
    }
    for service in services:
        path = escape(service['destination'], quote=True)
        raw_path = service['destination']
        photo = photographs.get(raw_path) or item_image(service)
        summary = summaries.get(raw_path, service["body"])
        action_label = 'View Service' if unwrapped else 'Explore service'
        cards.append(
            f'<a class="focus-service" href="{path}"><div class="focus-service-media">'
            f'{image(photo, service["title"] + " at Focus CFS")}</div><div class="focus-service-copy">'
            f'<h3>{escape(service["title"])}</h3>'
            f'<p>{escape(summary)}</p><span class="focus-service-link" aria-hidden="true">{action_label} <b>→</b></span></div></a>'
        )
    if not cards:
        return '<p>No services are currently published.</p>'
    return ''.join(cards) if unwrapped else '<div class="focus-service-grid">' + ''.join(cards) + '</div>'


def service_section(services, home=False):
    cards = service_grid(services, unwrapped=home)
    carousel = ''
    if home and services:
        dot_buttons = []
        for index, service in enumerate(services):
            current = ' aria-current="true"' if index == 0 else ''
            dot_buttons.append(
                f'<button type="button" data-carousel-dot="{index}" '
                f'aria-label="Show {escape(service["title"], quote=True)}"{current}></button>'
            )
        dots = ''.join(dot_buttons)
        carousel = (
            '<div class="focus-services-carousel" data-services-carousel role="region" aria-label="Focus CFS services" aria-roledescription="carousel">'
            f'<div class="focus-services-viewport" data-services-viewport><div class="focus-service-grid" data-services-track tabindex="0">{cards}</div></div>'
            '<div class="focus-carousel-arrows">'
            '<button class="focus-carousel-arrow" type="button" data-carousel-prev aria-label="Previous services" disabled>←</button>'
            '<button class="focus-carousel-arrow" type="button" data-carousel-next aria-label="Next services">→</button>'
            '</div><div class="focus-carousel-controls">'
            f'<div class="focus-carousel-dots" role="group" aria-label="Choose a service">{dots}</div>'
            '</div></div>'
        )
    else:
        carousel = cards
    return (
        f'<section class="focus-services{" focus-services-home" if home else ""}" '
        'id="services" data-scroll-section>'
        '<div class="focus-wrap"><div class="focus-section-heading">'
        '<div><p class="focus-kicker">At Kipevu, Mombasa</p><h2>Cargo handling and storage</h2></div>'
        f'</div>{carousel}</div></section>'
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
        '<p class="focus-enquiry-intro">For a quote or operational enquiry, share your cargo type, reference, timing and what your team needs from the station.</p>'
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
            hero_title = hero.get('title') or HERO_TITLE
            hero_body = hero.get('body') or HERO_DESCRIPTION
            if hero_title in {
                'Cargo handling\nat the Port of Mombasa',
                'Your cargo operations\nstart at Kipevu',
            }:
                hero_title = HERO_TITLE
            if hero_body in {
                'We handle containers, vehicles, reefer and project cargo at Kipevu, Mombasa. Our team supports storage and clearance with 24/7 operations and customized free storage days.',
                'Reliable container, vehicle, reefer and project cargo handling, storage and customs clearance at Kipevu, Mombasa.',
            }:
                hero_body = HERO_DESCRIPTION
            hero_photo = hero.get('original_image') or '/photos/site-ready/home-container-yard.jpg'
            hero_alt = hero.get('alt') or 'Container stacks and handling equipment in the Focus CFS yard at Kipevu, Mombasa'
            main = (
                page_hero('For freight forwarders · Shipping agents · Clearing agents',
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
                page_hero('Our services', 'Cargo handling at Kipevu',
                          'Container, vehicle, reefer and project cargo services at Kipevu, with 24/7 operations and customized free storage days.',
                          SERVICE_PHOTO) +
                service_section(services) + contact_panel()
            )
        elif path == '/news':
            main = news_page(self.published('content/news'))
        else:
            content = main_markup(source)
            content = plain_language_copy(content, path)
            if path == '/about':
                content = embed_about_proof(content)
                content = add_about_sustainability(content, self.pages.get('/sustainability', ''))
            elif path.startswith('/services/'):
                content = service_get_started_section(content, path)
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
            '<script src="/_archive/theme-init.js"></script>'
            f'<link rel="stylesheet" href="{CSS_ROOT}/0oorjurf6ixqp.css">{captured_styles}'
            f'<link rel="stylesheet" href="{self.stylesheet_url}">'
            '<link rel="stylesheet" href="/_archive/responsive-fixes.css">'
            f'<script src="{self.script_url}" defer></script>'
            '<script src="/_archive/mobile-nav.js" defer></script></head><body class="focus-site">'
            f'<a class="focus-skip" href="#main">Skip to content</a>{header(path, navigation, services)}'
            f'<main id="main">{main}</main>'
            f'{footer()}</body></html>'
        )
