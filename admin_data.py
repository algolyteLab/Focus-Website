"""Route inventory and starter content for the offline admin preview."""

from html import unescape
from pathlib import Path
import re


GROUPS = (
    ('', [('dashboard', 'Dashboard', 'gauge')]),
    ('Content', [
        ('content/homepage', 'Homepage', 'home'), ('content/services', 'Services', 'box'),
        ('content/facilities', 'Facilities', 'building'), ('content/statistics', 'Statistics', 'chart'),
        ('content/news', 'News', 'file'), ('content/careers', 'Careers', 'briefcase'),
        ('content/faqs', 'FAQs', 'message'), ('content/pages', 'Pages', 'file'),
        ('media', 'Media', 'image'),
    ]),
    ('Leads', [
        ('leads/quotes', 'Quotes', 'file'), ('leads/contacts', 'Contacts', 'message'),
        ('leads/inquiries', 'Enquiries', 'search'), ('leads/submissions', 'Submissions', 'inbox'),
    ]),
    ('Analytics', [
        ('analytics', 'Overview', 'chart'), ('analytics/traffic', 'Traffic', 'trend'),
        ('analytics/conversions', 'Conversions', 'target'),
    ]),
    ('Optimisation', [('seo', 'SEO', 'search'), ('navigation', 'Navigation', 'links')]),
    ('System', [
        ('users', 'Users', 'users'), ('roles', 'Roles', 'shield'),
        ('audit-log', 'Audit log', 'list'), ('settings', 'Settings', 'gear'),
    ]),
)

TITLES = {route: title for _, links in GROUPS for route, title, _ in links}
TITLES.update({
    'leads/quotes': 'Quote requests', 'leads/contacts': 'Contact messages',
    'leads/inquiries': 'Shipment enquiries', 'leads/submissions': 'Form submissions',
})

SERVICES = (
    ('container-handling', 'Container Handling'), ('motor-vehicle-transfer', 'Motor Vehicle Transfer'),
    ('reefer-handling', 'Reefer Handling'), ('project-cargo', 'Project Cargo'),
    ('out-of-gauge-cargo', 'Out-of-Gauge Cargo'), ('warehousing', 'Warehousing'),
    ('loose-cargo', 'Loose Cargo Handling'), ('export-cargo', 'Export Cargo Handling'),
)

FACILITIES = (
    'Container Yard', 'Motor Vehicle Terminal', 'Warehouse & LCL Facility',
    'Reefer Handling', 'Cargo Examination & Clearance', 'Security Infrastructure',
    'Handling Equipment', 'Gates, Access & Offices',
)

NAV = (
    ('/', 'Home'), ('/about', 'About'), ('/services', 'Services'), ('/facilities', 'Facilities'),
    ('/sustainability', 'Sustainability'), ('/careers', 'Careers'), ('/news', 'News'),
    ('/contact', 'Contact'),
)

HERO_TITLE = 'Cargo handling\nat the Port of Mombasa'
HERO_DESCRIPTION = 'Reliable container, vehicle, reefer and project cargo handling, storage and customs clearance at Kipevu, Mombasa.'

EDITOR_FIELDS = {
    'content/services': ('Service', 'Summary'), 'content/facilities': ('Facility', 'Description'),
    'content/statistics': ('Statistic', 'Source'), 'content/news': ('Headline', 'Article'),
    'content/careers': ('Vacancy', 'Description'), 'content/faqs': ('Question', 'Answer'),
    'media': ('Filename', 'Alternative text'), 'seo': ('Page title', 'Meta description'),
    'navigation': ('Label', 'Destination'), 'content/pages': ('Page heading', 'Page content'),
}

LEAD_COLUMNS = {
    'leads/quotes': ('Reference', 'Customer', 'Service', 'Status', 'Priority', 'Received'),
    'leads/contacts': ('Reference', 'From', 'Subject', 'Status', 'Assigned', 'Received'),
    'leads/inquiries': ('Reference', 'Cargo reference', 'From', 'Status', 'Received'),
    'leads/submissions': ('Reference', 'Form', 'Status', 'Received'),
}

LEADS = {
    'leads/quotes': [
        ('DEMO-Q-001', 'Demo Shipping Co.', 'Container Handling', 'New', 'Normal', '12 Nov 2026'),
        ('DEMO-Q-002', 'Demo Motor Imports', 'Motor Vehicle Transfer', 'In review', 'Normal', '10 Nov 2026'),
        ('DEMO-Q-003', 'Demo Cold Chain', 'Reefer Handling', 'Closed', 'High', '6 Nov 2026'),
    ],
    'leads/contacts': [
        ('DEMO-C-001', 'Preview customer', 'Cargo clearance procedure', 'Unread', 'Unassigned', '12 Nov 2026'),
        ('DEMO-C-002', 'Sample importer', 'Visiting the station', 'Replied', 'Local operator', '8 Nov 2026'),
    ],
    'leads/inquiries': [('DEMO-E-001', 'DEMO-CARGO-123', 'Demo Freight Ltd.', 'New', '9 Nov 2026')],
    'leads/submissions': [
        ('DEMO-Q-001', 'Quote request', 'New', '12 Nov 2026'),
        ('DEMO-C-001', 'Contact message', 'Unread', '12 Nov 2026'),
        ('DEMO-E-001', 'Shipment enquiry', 'New', '9 Nov 2026'),
    ],
}


def plain(html):
    html = re.sub(r'<(?:br|/p|/li)\b[^>]*>', ' ', html, flags=re.I)
    return ' '.join(unescape(re.sub(r'<[^>]+>', '', html)).split())


def content_html(site, relative):
    source = (site / relative).read_text(encoding='utf-8')
    return re.sub(r'<script\b[^>]*>[\s\S]*?</script>', '', source, flags=re.I)


def title_and_description(html):
    title = re.search(r'<title>(.*?)</title>', html, re.S)
    description = re.search(r'<meta name="description" content="([^"]*)"', html)
    return plain(title[1]) if title else '', unescape(description[1]) if description else ''


def row(key, title, body='', status='Published', destination=''):
    return dict(key=key, title=title, body=body, status=status, destination=destination)


def main_markup(html):
    match = re.search(r'<main\b[^>]*>(.*?)</main>', html, re.S)
    return match[1] if match else ''


def page_copy(html):
    blocks = re.findall(r'<(p|h[23]|li)\b[^>]*>(.*?)</\1>', main_markup(html), re.S)
    return '\n\n'.join(value for _, block in blocks if (value := plain(block)))


def first_image(html):
    image = re.search(r'<img\b[^>]+>', html)
    if not image:
        return '', ''
    attributes = {name: unescape(value) for name, value in re.findall(r'\b(src|alt)="([^"]*)"', image[0])}
    source = attributes.get('src', '')
    return (source if source.startswith('/') and not source.startswith('//') else '', attributes.get('alt', ''))


def seed(site: Path, manifest):
    services = []
    list_html = content_html(site, 'services/index.html')
    service_cards = re.split(r'<(?:article|div)\b[^>]*data-slot="card"[^>]*>', main_markup(list_html))
    for slug, name in SERVICES:
        relative = f'services/{slug}/index.html'
        detail = content_html(site, relative)
        _, description = title_and_description(detail)
        card = next((card for card in service_cards if f'href="/services/{slug}"' in card and '<img ' in card), '')
        image, alt = first_image(card or main_markup(detail))
        services.append({**row(slug, name, description, destination=f'/services/{slug}'),
                         'content': page_copy(detail), 'original_image': image, 'alt': alt})

    facilities_html = content_html(site, 'facilities/index.html')
    facility_blocks = re.findall(r'<article id="([^"]+)"[^>]*>(.*?)</article>', main_markup(facilities_html), re.S)
    facilities = []
    for index, name in enumerate(FACILITIES):
        description, image, alt, target = '', '', '', ''
        for target_id, block in facility_blocks:
            heading = re.search(r'<h2\b[^>]*>(.*?)</h2>', block, re.S)
            if heading and plain(heading[1]) == name:
                details = re.findall(r'<(p|li)\b[^>]*>(.*?)</\1>', block, re.S)
                description = '\n\n'.join(value for _, copy in details if (value := plain(copy)))
                image, alt = first_image(block)
                target = target_id
                break
        destination = '/facilities' + (f'#{target}' if target else '')
        facilities.append({**row(str(index + 1), name, description, destination=destination),
                           'original_image': image, 'alt': alt, 'anchor': target})

    faq_html = content_html(site, 'faqs/index.html')
    faqs = []
    for heading, rest in re.findall(r'<h3\b[^>]*>(.*?)</h3>(.*?)(?=<h[23]\b|</main>)', faq_html, re.S):
        question = plain(heading)
        if question.endswith('?'):
            blocks = re.findall(r'<(p|li)\b[^>]*>(.*?)</\1>', rest, re.S)
            answer = '\n\n'.join(value for _, copy in blocks if (value := plain(copy)))
            faqs.append(row(str(len(faqs) + 1), question, answer, destination='/faqs'))

    pages = []
    for key in ('about', 'sustainability', 'privacy', 'terms'):
        markup = content_html(site, f'{key}/index.html')
        title = re.search(r'<h1\b[^>]*>(.*?)</h1>', main_markup(markup), re.S)
        pages.append(row(key, plain(title[1]) if title else key.title(), page_copy(markup), destination=f'/{key}'))
    hero_image, hero_alt = first_image(main_markup(content_html(site, 'index.html')))
    listing = {
        'content/homepage': [{**row('hero', HERO_TITLE, HERO_DESCRIPTION, destination='/'),
                              'original_image': hero_image, 'alt': hero_alt}],
        'content/services': services,
        'content/facilities': facilities,
        'content/statistics': [
            row('years', '17+ Years of operation', 'Corporate brochure. Incorporation date.'),
            row('containers', '5000 Container handling capacity', 'Corporate brochure. Infrastructure.'),
            row('vehicles', '3000 Motor vehicle capacity', 'Corporate brochure. Infrastructure.'),
            row('agencies', '3 Government agencies', 'Corporate brochure. Core business.'),
        ],
        'content/news': [], 'content/careers': [], 'content/faqs': faqs,
        'content/pages': pages,
        'media': [row(str(i), Path(asset['path']).name, '', 'Archived', asset['path'])
                  for i, asset in enumerate(manifest['binaryAssets'])
                  if Path(asset['path']).suffix.lower() in {'.png', '.jpg', '.jpeg'}],
        'seo': [row(str(i), *title_and_description(content_html(site, page['path'])),
                    destination=page['route']) for i, page in enumerate(manifest['pages'])],
        'navigation': [row(str(i), title, url, 'Shown', url) for i, (url, title) in enumerate(NAV)],
    }
    return listing
