"""Apply the portfolio theme and publish the expanded project catalog."""
from base64 import b64decode
from html import escape, unescape
from pathlib import Path
from re import DOTALL, escape as regex_escape, findall, search, sub
from xml.etree import ElementTree as ET

DIST = Path(__file__).resolve().parents[1] / 'dist'
SITE = 'https://shoaibdev4.github.io/'
GITHUB = 'https://github.com/shoaibdev4'
THEME = '<link rel="stylesheet" href="assets/site-theme.css?v=4">'
MARKER = '<!-- portfolio-theme-v2 -->'

PROJECTS = (
    (12, 'Oman Society of Engineers — Professional Bodies', 'WordPress',
     'A bilingual Elementor page that makes professional body profiles easier to browse.',
     ('Built responsive cards for names, qualifications, designations, and biographies.',
      'Organized English and Arabic content and provided expandable biographies for smaller screens.'),
     'WordPress · Elementor · Bilingual content', None),
    (13, 'Show and Hide Oracle APEX Regions', 'Enterprise UI',
     'A worked example of controlling visibility in Oracle APEX with buttons and Dynamic Actions.',
     ('Configured button-driven Show and Hide actions.',
      'Documented the page structure, startup behavior, action order, and runtime results.'),
     'Oracle APEX · Dynamic Actions', f'{GITHUB}/hide-region-width-dynamic-action'),
    (14, 'CRUD Interface Demo', 'Web application',
     'A GitHub practice project for managing records through a small web interface.',
     ('Built a form and a record-management interface.',
      'Used JavaScript for interactions and included a PHP handler in the source.'),
     'HTML · CSS · JavaScript · PHP', f'{GITHUB}/CRUD'),
    (15, 'Restaurant Menu Interface', 'Frontend',
     'A restaurant menu interface with separate pages for dishes and offers.',
     ('Built menu pages for starters, pasta, salads, and other categories.',
      'Used Bootstrap and custom styles to organize navigation and menu cards.'),
     'HTML · CSS · Bootstrap', f'{GITHUB}/working_cardsweb'),
)

HOME_SECTIONS = """
    <!-- expanded-home -->
    <section class="section" id="about" aria-labelledby="about-title">
      <div class="wrap home-split">
        <div data-reveal>
          <p class="kicker">About me</p>
          <h2 id="about-title">A developer focused on everyday usability</h2>
          <p class="intro">I work across WordPress, frontend development, and Oracle APEX, with experience building bilingual interfaces, dashboards, and responsive sites.</p>
          <div class="actions">
            <a class="button outline" href="about.html">About me ↗</a>
            <a class="text-link" href="experience.html">View experience ↗</a>
          </div>
        </div>
        <aside class="card" data-reveal aria-label="Professional profile">
          <h3>Based in Lahore, Pakistan</h3>
          <p>3+ years of frontend and WordPress development.</p>
          <p>English and Urdu. I also build bilingual English and Arabic interfaces.</p>
        </aside>
      </div>
    </section>

    <section class="section grid-paper" aria-labelledby="process-title">
      <div class="wrap">
        <div class="section-head"><h2 id="process-title">How I work</h2></div>
        <div class="cards">
          <article class="card" data-reveal>
            <h3>Understand the requirements</h3>
            <p>Map the content, user flows, and actions people need to complete.</p>
          </article>
          <article class="card" data-reveal>
            <h3>Design and build</h3>
            <p>Build reusable layouts and components that fit the project's platform and content.</p>
          </article>
          <article class="card" data-reveal>
            <h3>Test and refine</h3>
            <p>Check responsive layouts, navigation, and core interactions before delivery.</p>
          </article>
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="github-title">
      <div class="wrap">
        <div class="section-head">
          <h2 id="github-title">GitHub projects</h2>
          <a class="text-link" href="https://github.com/shoaibdev4">GitHub profile ↗</a>
        </div>
        <div class="cards">
          <article class="card" data-reveal>
            <h3>Show and Hide Oracle APEX Regions</h3>
            <p>A practical guide to button-driven Dynamic Actions.</p>
            <a class="text-link" href="project-13.html">Read the APEX project overview ↗</a>
          </article>
          <article class="card" data-reveal>
            <h3>CRUD Interface Demo</h3>
            <p>A practice app for record management using JavaScript and PHP.</p>
            <a class="text-link" href="project-14.html">Explore the CRUD demo ↗</a>
          </article>
          <article class="card" data-reveal>
            <h3>Restaurant Menu Interface</h3>
            <p>Bootstrap pages for browsing dishes and offers.</p>
            <a class="text-link" href="project-15.html">Explore the menu interface ↗</a>
          </article>
        </div>
      </div>
    </section>
"""

INNER_CSS = """
:root {
  --navy: #08213c;
  --green: #277d2e;
  --dark-green: #1f6525;
  --burgundy: #8a1420;
  --muted: #4a5d73;
  --border: #c5cfda;
  --paper: #f3f7f0;
  --radius: 1rem;
}
html { scroll-padding-top: 6rem; }
body { color: var(--navy); background: white; }
.site-header, .site-footer, main { overflow-wrap: anywhere; }
body > .site-header {
  position: sticky;
  top: 0;
  z-index: 10;
  width: 100%;
  max-width: none;
  min-height: 4.5rem;
  margin: 0;
  padding-inline: max(1rem, calc((100% - 74rem) / 2));
  border-top: 3px solid var(--burgundy);
  border-bottom: 1px solid var(--border);
  background: #fff;
}
.site-header .brand { display: inline-flex; align-items: center; gap: .6rem; color: var(--navy); font-weight: 800; }
.brand-mark {
  display: grid;
  place-items: center;
  width: 2.35rem;
  height: 2.35rem;
  flex: none;
  border-radius: .65rem;
  background: var(--navy);
  color: white;
}
nav a[aria-current], nav a:hover, a:hover, .accent, .text-link, .page-heading h1 .accent,
.detail-breadcrumb a, .detail-section-nav a, .detail-hero em { color: var(--burgundy); }
nav a[aria-current]::after { background: var(--burgundy); }
a:focus-visible, button:focus-visible, input:focus-visible, textarea:focus-visible, select:focus-visible {
  outline: 3px solid var(--burgundy);
  outline-offset: 3px;
}
.site-header .menu-btn { min-height: 2.75rem; color: var(--navy); border-color: var(--border); }
.header-contact, .button, .filter[aria-pressed=true] {
  color: #fff;
  background: var(--green);
  border: 1px solid var(--green);
  box-shadow: none;
}
.header-contact:hover, .button:hover { background: var(--dark-green); color: white; }
.button.secondary { color: var(--burgundy); background: white; border: 1px solid var(--burgundy); box-shadow: none; }
.button.secondary:hover { background: var(--burgundy); color: white; }
.skip { background: var(--navy); }
.page-heading, .detail-hero {
  margin-block: 1.25rem 2rem;
  padding: clamp(1.1rem, 5vw, 3.6rem);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background-color: var(--paper);
  background-image: linear-gradient(#277d2e12 1px, transparent 1px), linear-gradient(90deg, #277d2e12 1px, transparent 1px);
  background-size: 28px 28px;
}
.page-heading h1, .detail-hero h1 { color: var(--navy); font-size: clamp(2rem, 5.5vw, 4rem); }
.page-heading .eyebrow, .eyebrow, .section-kicker, .detail-hero .pill, .pill {
  color: var(--dark-green);
  background: #eaf3e6;
  border-color: #dce6d5;
}
.panel, .compact-project, .detail-at-a-glance, .detail-section-nav, .detail-chip, .table-scroll, .demo-card,
.technology-card, .enquiry-form, .component-form {
  min-width: 0;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: white;
  box-shadow: none;
}
.compact-project:hover, .compact-project:focus-within { border-color: var(--green); }
.compact-project > a > span, .detail-section-nav a:hover, .detail-chip strong { color: var(--dark-green); }
.detail-section-nav { position: static; }
.detail-hero::before { content: none; }
.profile-photo { aspect-ratio: 1; object-fit: cover; mix-blend-mode: normal; }
.contact-compose { margin-bottom: clamp(2rem, 7vw, 5rem); }
.contact-compose h2 { margin-bottom: .75rem; font-size: 1.6rem; font-weight: 750; }
.contact-compose > p { margin-bottom: 1rem; color: var(--muted); }
@media (prefers-reduced-motion: no-preference) {
  .inner-reveal { animation: inner-rise .4s ease-out both; }
  @keyframes inner-rise { from { translate: 0 10px; } }
}
.cta, .project-enquiry { border: 1px solid var(--border); border-radius: var(--radius); }
.cta, .project-enquiry { background: var(--paper); }
.cta h2 em, .project-enquiry h2 em { color: var(--burgundy); }
.cta-art { display: none; }
.cta { grid-template-columns: 1fr; }
.muted, .footer-main a, .footer-main p, .footer-bottom { color: var(--muted); }
.site-footer { background: #f2f5f8; border-top: 1px solid var(--border); }
.site-header .brand img, .site-footer .portfolio-logo { width: clamp(8.5rem, 22vw, 11.875rem); height: auto; }
.case-body { display: grid; gap: 1.25rem; margin-block: 0 3rem; }
.case-body .panel { padding: clamp(1rem, 4vw, 2rem); }
.case-body h2 { color: var(--navy); font-size: 1.5rem; font-weight: 750; margin-bottom: .65rem; }
.case-body ul { list-style: disc; padding-left: 1.2rem; }
.case-body .detail-actions { margin-top: 1rem; }
.detail-main, .detail-main > *, .detail-hero > *, .detail-section > *, .grid > * { min-width: 0; }
@media (max-width: 767px) {
  html { scroll-padding-top: 5rem; }
  body > .site-header { min-height: 4rem; flex-wrap: wrap; gap: .6rem; padding: .55rem .8rem !important; }
  .site-header nav { gap: .4rem 1rem; }
  .site-header nav a { padding-block: .45rem; }
  .detail-hero, .page-heading { padding: 1rem; }
  .detail-main, main.max-w-7xl { padding-inline: .85rem; }
  .panel { padding: 1rem; }
  .detail-actions { flex-wrap: wrap; }
}
.cta > div > p, .site-footer .footer-bottom p, .site-footer .footer-bottom span,
.detail-breadcrumb > span:last-child, .detail-preview-bar > span, .detail-at-a-glance dt,
.technology-table tbody td, .demo-stats > div > span, .form-note, .component-form .form-note,
.reset-demo, .table-search-label, .remove-component, .project-enquiry .form-note {
  color: #4a5d73;
}
.technology-table tbody td a, .draft-fallback a, .enquiry-form noscript a {
  color: var(--burgundy);
  text-decoration: underline;
}
.enquiry-form .form-note, .component-form .form-note { color: #4a5d73 !important; }
.draft-fields { border: 0; padding: 0; margin: 0; min-width: 0; }
.draft-fields:disabled { display: none; }
.draft-fallback { margin-top: .75rem; }
.enquiry-form:has(.draft-fields:disabled) .draft-fallback { display: none; }
.detail-pagination { margin-bottom: 2rem; flex-wrap: wrap; }
@media (max-width: 767px) {
  body:not(.menu-enhanced) .site-header { position: static; }
  body:not(.menu-enhanced) .site-header nav { display: flex; }
  body:not(.menu-enhanced) .site-header .menu-btn { display: none; }
}
@media (hover: none), (prefers-reduced-motion: reduce) {
  .compact-project:hover, .button:hover { transform: none; }
}
"""

HOME_CSS = """
    .brand img, .footer-brand img { width: clamp(8.5rem, 22vw, 11.875rem); height: auto; }
    .hero-image.portrait { width: min(100%, 26rem); justify-self: center; aspect-ratio: 1; object-fit: cover; }
    .home-split { display: grid; grid-template-columns: 1.4fr 1fr; align-items: center; gap: clamp(1rem, 5vw, 4rem); }
    .home-split .kicker { margin-bottom: .5rem; }
    @media (max-width: 45rem) { .home-split { grid-template-columns: minmax(0, 1fr); } }
"""


def read(name):
    return (DIST / name).read_text(encoding='utf-8')


def write(name, content):
    (DIST / name).write_text(content, encoding='utf-8')


def inner_theme(html, name):
    if MARKER in html:
        return html
    html = html.replace('assets/app.js?v=details-icons-v11', 'assets/app.js?v=portfolio-v3')
    html = html.replace('</head>', f'{THEME}{MARKER}</head>', 1)
    html = html.replace('content="#ffffff" name="theme-color"', 'content="#08213c" name="theme-color"')
    html = sub(r'(<a aria-label="Shoaib Ahmad home" class="brand" href=")index.html(">).*?</a>',
               r'\1./\2<span class="brand-mark" aria-hidden="true">SA</span> Shoaib Ahmad</a>', html, count=1)
    html = html.replace('href="index.html"', 'href="./"')
    html = sub(r'<img alt="Shoaib Ahmad personal logo"[^>]+/>',
               '<strong><span class="brand-mark" aria-hidden="true">SA</span> Shoaib Ahmad</strong>', html)
    html = html.replace('id="menu">Menu +', 'id="menu" type="button">Menu')
    if name in ('about', 'skills', 'experience', 'projects', 'contact'):
        titles = {'about': 'About me', 'skills': 'Technical skills', 'experience': 'Professional experience',
                  'projects': 'Project archive', 'contact': 'Contact me'}
        html = sub(r'(<section class="page-heading">)<p class="eyebrow">.*?</p><h1[^>]*>.*?</h1>',
                   lambda match: f'{match[1]}<h1>{titles[name]}</h1>', html, count=1, flags=DOTALL)
    return html


def case_page(project, base):
    number, title, category, summary, details, tools, url = project
    filename = f'project-{number}.html'
    nav = base[base.index('<header'):base.index('<main')].replace(
        'aria-current="page" href="projects.html"', 'href="projects.html"')
    footer = base[base.index('<footer'):base.index('</footer>') + len('</footer>')]
    name, desc = escape(title), escape(summary)
    anchor = f'<a class="button" href="{escape(url)}">View GitHub repository ↗</a>' if url else ''
    points = ''.join(f'<li>{escape(point)}</li>' for point in details)
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name} | Shoaib Ahmad</title>
<meta name="description" content="{desc}"><meta name="theme-color" content="#08213c">
<link rel="canonical" href="{SITE}{filename}"><meta property="og:url" content="{SITE}{filename}">
<meta property="og:title" content="{name} | Shoaib Ahmad"><meta property="og:description" content="{desc}">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/styles.css?v=portfolio-v2">{THEME}{MARKER}
<script src="assets/app.js?v=portfolio-v3" defer></script>
</head><body><a class="skip" href="#main">Skip to content</a>
{nav}
<main class="max-w-7xl mx-auto px-6" id="main">
<nav class="detail-breadcrumb" aria-label="Breadcrumb"><a href="./">Home</a><span aria-hidden="true">/</span><a href="projects.html">Projects</a><span aria-hidden="true">/</span><span aria-current="page">{name}</span></nav>
<section class="page-heading"><h1>{name}</h1><p class="muted mt-6">{desc}</p>
<div class="detail-actions">{anchor}<a class="button secondary" href="projects.html">All projects</a></div></section>
<section class="case-body" aria-label="Project details">
<div class="panel"><h2>Project highlights</h2><ul>{points}</ul></div>
<div class="panel"><h2>Technology</h2><p>{escape(tools)}</p></div>
</section></main>{footer}</body></html>
"""


def add_listings(html):
    if 'href="project-12.html"' in html:
        return html
    cards = []
    for number, title, category, *_ in PROJECTS:
        cards.append(f'<article class="project compact-project" data-category="{category}">'
                     f'<a href="project-{number}.html"><h2>{escape(title)}</h2><span aria-hidden="true">↗</span></a></article>')
    html = html.replace('</article></section><section class="cta', '</article>' + ''.join(cards) + '</section><section class="cta', 1)
    html = html.replace('>11 projects</p>', '>15 projects</p>')
    return html.replace('Explore every project from my CV, one by one. Choose a category or open a project to learn more.',
                        'Browse client websites, business applications, and GitHub projects. Filter by category or open a project to see the details.')


def add_live_link(html, url):
    if url in html:
        return html
    link = f'<a class="button secondary" href="{url}">Visit live website ↗</a>'
    return html.replace('<div class="detail-actions">', '<div class="detail-actions">' + link, 1)


def update_sitemap():
    path = DIST / 'sitemap.xml'
    namespace = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('', namespace)
    tree = ET.parse(path)
    root = tree.getroot()
    tag = '{' + namespace + '}'
    urls = {node.text for node in root.iter(tag + 'loc')}
    for number, *_ in PROJECTS:
        url = f'{SITE}project-{number}.html'
        if url not in urls:
            item = ET.SubElement(root, tag + 'url')
            ET.SubElement(item, tag + 'loc').text = url
    ET.indent(tree)
    tree.write(path, encoding='utf-8', xml_declaration=True)


def repair_page(html, name):
    html = html.replace('site-theme.css?v=2', 'site-theme.css?v=4').replace('site-theme.css?v=3', 'site-theme.css?v=4')
    html = html.replace('app.js?v=portfolio-v2', 'app.js?v=portfolio-v3')
    html = sub(r'(<main\b[^>]* id="main")(?=>)', r'\1 tabindex="-1"', html, count=1)
    if 'data-safe-draft' not in html:
        html = sub(
            r'(<form class="enquiry-form"[^>]*)(>)(.*?)(</form>)',
            lambda m: m[1] + ' method="post" data-safe-draft>'
            + '<fieldset class="draft-fields" disabled>' + m[3] + '</fieldset>'
            + '<noscript><p>The draft form requires JavaScript. '
            + '<a href="mailto:Shoaibahmad6342@gmail.com">Email Shoaib directly</a>.</p></noscript>'
            + '<p class="draft-fallback"><a href="mailto:Shoaibahmad6342@gmail.com">Email Shoaib directly</a></p>'
            + m[4],
            html, count=1, flags=DOTALL,
        )
    if name.startswith('project-'):
        number = int(name.split('-')[1])
        last = max(project[0] for project in PROJECTS)
        previous = number - 1 if number > 1 else last
        following = number + 1 if number < last else 1
        pagination = (
            '<nav aria-label="Project navigation" class="detail-pagination">'
            f'<a href="project-{previous}.html">← Previous project</a>'
            '<a href="projects.html">All projects</a>'
            f'<a href="project-{following}.html">Next project →</a></nav>'
        )
        if 'aria-label="Project navigation"' in html:
            html = sub(r'<nav aria-label="Project navigation"[^>]*>.*?</nav>',
                       pagination, html, count=1, flags=DOTALL)
        else:
            html = html.replace('</main>', pagination + '</main>', 1)
    return html


def repair_interactions(app):
    app = app.replace(
        "row.status=select.value;render();announce(",
        "row.status=select.value;const position=[...tbody.querySelectorAll('.component-status')].indexOf(select);render();tbody.querySelectorAll('.component-status')[position]?.focus();announce(",
    )
    if '// Enable enhanced navigation and draft form' not in app:
        app += """
// Enable enhanced navigation and draft form only after their handlers are installed.
if (menu) document.body.classList.add('menu-enhanced');
document.querySelectorAll('[data-safe-draft] .draft-fields').forEach(fields => {
  fields.disabled = false;
});
"""
    return app


PALETTE = {
    '#08213c': '#12211e',
    '#277d2e': '#28634f',
    '#1f6525': '#1e503f',
    '#8a1420': '#28634f',
    '#4a5d73': '#47554f',
    '#c5cfda': '#ccd8d0',
    '#f3f7f0': '#f6f4ed',
    '#f2f5f8': '#f6f4ed',
    '#eaf3e6': '#edf3ee',
    '#dce6d5': '#d9e4db',
    '#e7f1e4': '#edf3ee',
}

HOME_REFRESH_CSS = """
    .site-header { border-top-width: 2px; }
    .hero.grid-paper { background-image: none; }
    .hero { padding-block: clamp(2.6rem, 6vw, 5rem); }
    .hero-image.portrait { width: min(100%, 350px); }
    h1 span { color: var(--navy); }
    #work.grid-paper { background-color: #fff; background-image: none; }
    #expertise { background: #f6f4ed; border-block: 1px solid var(--border); }
    .project { border-top: 3px solid var(--green); }
    .contact-panel { background: var(--navy); color: white; }
    .footer-row nav a { min-height: 2.75rem; display: inline-flex; align-items: center; }
    @media (max-width: 52rem) {
      .hero-image.portrait { width: min(100%, 21rem); }
      .site-header:has(.menu[hidden]) { position: static; }
    }
    @media (prefers-reduced-motion: no-preference) {
      @keyframes fade-up { from { translate: 0 8px; } to { translate: 0 0; } }
    }
"""

INNER_REFRESH_CSS = """
body > .site-header { border-top-width: 2px; }
.page-heading, .detail-hero { background-image: none; }
.compact-project, .panel { border-color: var(--border); }
.detail-preview-card, .detail-at-a-glance, .technology-table, .ui-demo, .project-enquiry {
  --blue: var(--green);
}
.detail-preview-card, .project-enquiry, .detail-at-a-glance { background: #f6f4ed; }
.detail-orbit { border-color: var(--border); }
.profile-photo { max-width: 350px; margin-inline: auto; }
.page-heading > p.muted, .detail-hero > div > p:not(.eyebrow),
.detail-preview-body .preview-identity > span:last-child, .detail-section .detail-source-note { color: #47554f !important; }
.detail-section-nav, .detail-pagination { gap: .65rem; }
.detail-section-nav a, .detail-pagination a, .draft-fallback a { color: var(--dark-green); }
a:focus-visible, button:focus-visible { scroll-margin-block: .5rem; }
"""


def use_palette(content):
    for previous, current in PALETTE.items():
        content = content.replace(previous, current)
    return content


def refresh_home(html):
    if '<!-- portfolio-emerald-v1 -->' in html:
        return html
    html = sub(r'(?m)^[ \t]*</style>', HOME_REFRESH_CSS + '</style><!-- portfolio-emerald-v1 -->', html, count=1)
    html = html.replace('href="#expertise">Skills', 'href="skills.html">Skills')
    html = html.replace('href="#work">Projects', 'href="projects.html">Projects')
    html = html.replace('Websites &amp; application interfaces</span>', 'WordPress &amp; Oracle APEX developer</span>')
    html = html.replace(
        'I build responsive WordPress sites, custom frontend interfaces, and Oracle APEX dashboards. I have over three years of experience making websites and business applications easier to use.',
        'I build responsive WordPress websites, Oracle APEX dashboards, and custom frontend interfaces. I’m based in Lahore and have over three years of development experience.',
    )
    html = html.replace('A developer focused on everyday usability', 'About Shoaib')
    html = html.replace(
        'I work across WordPress, frontend development, and Oracle APEX, with experience building bilingual interfaces, dashboards, and responsive sites.',
        'My work includes bilingual English and Arabic websites, data-driven reports, and responsive layouts for business applications.',
    )
    html = html.replace('3+ years of frontend and WordPress development.', 'Frontend, WordPress, and Oracle APEX.')
    html = html.replace('English and Urdu. I also build bilingual English and Arabic interfaces.', 'English and Urdu.')
    html = html.replace('Tell me what you need for your website or application.',
                        'Share your goals, timeline, and what you need visitors to do.')
    services = search(r'    <section[^>]* id="expertise".*?</section>', html, DOTALL)
    work = search(r'    <section[^>]* id="work".*?</section>', html, DOTALL)
    if services and work and services.start() < work.start():
        html = (html[:services.start()] + work[0] + html[services.end():work.start()]
                + services[0] + html[work.end():])
    html = html.replace(
        '<nav aria-label="Social links">',
        '<nav aria-label="Footer links"><a href="projects.html">Projects</a><a href="contact.html">Contact</a>',
        1,
    )
    return html


COBALT_PALETTE = {
    '#12211e': '#192334',
    '#28634f': '#2454c6',
    '#1e503f': '#1b42a5',
    '#47554f': '#435169',
    '#ccd8d0': '#d5deec',
    '#f6f4ed': '#f8f6f0',
    '#edf3ee': '#eef3ff',
    '#d9e4db': '#d8e3ff',
}

NAV_LINKS = (
    ('index', 'Home', '/'),
    ('about', 'About', '/about.html'),
    ('skills', 'Skills', '/skills.html'),
    ('experience', 'Experience', '/experience.html'),
    ('projects', 'Projects', '/projects.html'),
    ('contact', 'Contact', '/contact.html'),
)

NAV_CSS = """
#portfolio-header {
  position: sticky; top: 0; z-index: 20; width: 100%; min-height: 0;
  margin: 0; padding: 0 !important; background: #fff; border: 0;
  border-top: 2px solid #2454c6; border-bottom: 1px solid #d5deec; box-sizing: border-box; color: #192334;
  font: 600 15px/1.35 system-ui, sans-serif;
}
#portfolio-header *, #portfolio-header *::before, #portfolio-header *::after { box-sizing: border-box; }
#portfolio-header .portfolio-header-inner {
  width: min(74rem, calc(100% - clamp(1.5rem, 7vw, 6rem))); margin: 0 auto; min-height: 4.5rem;
  display: flex; align-items: center; justify-content: space-between; gap: .75rem 1.75rem;
}
#portfolio-header .portfolio-brand { display: inline-flex; align-items: center; min-width: 0; flex: none; padding: 0; }
#portfolio-header .portfolio-brand img { display: block; width: clamp(8.4rem, 16vw, 11.875rem); height: auto; }
#portfolio-header nav { display: flex; flex-wrap: wrap; width: auto; align-items: center; gap: .25rem; margin: 0; padding: 0; font: inherit; }
#portfolio-header a, #portfolio-header button { font: inherit; letter-spacing: normal; text-decoration: none; text-transform: none; }
#portfolio-header nav a, #portfolio-header button {
  position: static; display: inline-flex; align-items: center; min-height: 44px; padding: .45rem .7rem;
  color: #192334; background: transparent; border: 1px solid transparent; border-radius: .45rem;
}
#portfolio-header nav a::after { display: none; }
#portfolio-header nav a[aria-current], #portfolio-header nav a:hover { color: #1b42a5; background: #eef3ff; }
#portfolio-header nav a.portfolio-contact { color: white; background: #2454c6; }
#portfolio-header nav a.portfolio-contact:hover, #portfolio-header nav a.portfolio-contact[aria-current] { background: #1b42a5; color: white; }
#portfolio-header button { border-color: #d5deec; cursor: pointer; }
#portfolio-header :focus-visible { outline: 3px solid #2454c6; outline-offset: 2px; }
#portfolio-header [hidden] { display: none !important; }
html { scroll-padding-top: 5.5rem; }
@media (max-width: 52rem) {
  #portfolio-header .portfolio-header-inner { flex-wrap: wrap; padding-block: .6rem; min-height: 4rem; }
  #portfolio-header nav { width: 100%; }
  #portfolio-header:not([data-enhanced]) { position: static; }
}
"""

NAV_JS = """
(() => {
  const header = document.querySelector('#portfolio-header');
  const toggle = header.querySelector('button');
  const nav = header.querySelector('nav');
  const mobile = matchMedia('(max-width: 52rem)');

  function setOpen(open) {
    nav.hidden = mobile.matches && !open;
    toggle.setAttribute('aria-expanded', String(open));
    toggle.textContent = open ? 'Close menu' : 'Menu';
  }

  function sync() {
    const focusInNav = nav.contains(document.activeElement);
    toggle.hidden = !mobile.matches;
    setOpen(false);
    if (mobile.matches && focusInNav) toggle.focus();
  }

  header.dataset.enhanced = '';
  sync();
  mobile.addEventListener('change', sync);
  toggle.addEventListener('click', () => setOpen(nav.hidden));
  header.addEventListener('keydown', event => {
    if (event.key === 'Escape' && mobile.matches && !nav.hidden) {
      setOpen(false);
      toggle.focus();
    }
  });
})();
"""


def apply_cobalt(content):
    for previous, current in COBALT_PALETTE.items():
        content = content.replace(previous, current)
    return content


def shared_header(page):
    current = ('projects' if page.startswith('project-') else
               'skills' if page.startswith('skill-') else page)
    links = []
    for key, text, href in NAV_LINKS:
        state = f' aria-current="{"page" if current == page else "location"}"' if key == current else ''
        cls = ' class="portfolio-contact"' if key == 'contact' else ''
        links.append(f'<a href="{href}"{cls}{state}>{text}</a>')
    return (
        '<header id="portfolio-header"><div class="portfolio-header-inner">'
        '<a href="/" class="portfolio-brand" aria-label="Shoaib Ahmad home">'
        '<img src="/assets/logo.svg?v=cobalt-v1" alt="" width="190" height="46"></a>'
        '<button type="button" aria-controls="portfolio-navigation" aria-expanded="false" hidden>Menu</button>'
        '<nav id="portfolio-navigation" aria-label="Main navigation">'
        + ''.join(links) + '</nav></div></header>'
    )


def unify_page(html, name):
    html = sub(r'<link\b(?=[^>]*\brel=["\'](?:shortcut )?icon["\'])[^>]*>\s*', '', html)
    html = sub(r'<link rel="stylesheet" href="/assets/navigation.css[^"]*">\s*', '', html)
    html = sub(r'<script src="/assets/navigation.js[^"]*" defer></script>\s*', '', html)
    head_assets = """
<link rel="icon" href="/assets/favicon.svg?v=cobalt-v1" type="image/svg+xml">
<link rel="stylesheet" href="/assets/navigation.css?v=1">
<script src="/assets/navigation.js?v=1" defer></script>
"""
    html = html.replace('</head>', head_assets + '</head>', 1)
    header = shared_header(name)
    if '<header' in html:
        html = sub(r'<header\b[^>]*>.*?</header>', lambda _: header, html, count=1, flags=DOTALL)
    else:
        html = html.replace('<body>', '<body>' + header, 1)
    html = html.replace('emerald-v1', 'cobalt-v1').replace('site-theme.css?v=4', 'site-theme.css?v=5')
    return apply_cobalt(html)


def branded_favicon(logo):
    shapes = search(r'<svg[^>]*>(.*?)<text', logo, DOTALL)[1]
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            '<rect width="64" height="64" rx="13" fill="#eef3ff"/>'
            '<g transform="translate(10.5 9.5)">' + shapes + '</g></svg>\n')


SECTION_CSS = """
:root {
  --section-ink: #192334;
  --section-muted: #435169;
  --section-blue: #2454c6;
  --section-blue-dark: #1b42a5;
  --section-soft: #eef3ff;
  --section-ivory: #f8f6f0;
  --section-line: #d5deec;
  --section-radius: 16px;
}
body { margin: 0; }
.portfolio-main, #portfolio-footer { font: 400 16px/1.6 system-ui, sans-serif; color: var(--section-ink); }
.portfolio-main *, #portfolio-footer * { box-sizing: border-box; }
.portfolio-main :is(h1,h2,h3,p,ul), #portfolio-footer :is(p,h2) { margin: 0; }
.portfolio-main :is(h1,h2,h3), #portfolio-footer h2 { font-weight: 750; line-height: 1.15; }
.portfolio-main p, .portfolio-main li, #portfolio-footer p { color: var(--section-muted); }
.portfolio-wrap { width: min(74rem, calc(100% - clamp(1.5rem, 7vw, 6rem))); margin-inline: auto; }
.portfolio-band { padding-block: clamp(2.5rem, 5.2vw, 4.5rem); }
.portfolio-band + .portfolio-band { border-top: 1px solid var(--section-line); }
.portfolio-tint { background: var(--section-ivory); }
.portfolio-hero {
  background: linear-gradient(128deg, #f7f9ff, var(--section-soft) 70%, #e3ebff);
  padding-block: clamp(2.7rem, 6.2vw, 5rem);
}
.portfolio-hero h1 { font-size: clamp(2.2rem, 6vw, 4.5rem); letter-spacing: -.06em; overflow-wrap: anywhere; }
.portfolio-hero p { max-width: 59ch; margin-top: .75rem; font-size: clamp(1rem, 2vw, 1.15rem); }
.portfolio-hero .portfolio-role { margin-top: .55rem; color: var(--section-blue-dark); font-weight: 740; }
.portfolio-heading { margin-bottom: clamp(1.15rem, 3vw, 1.75rem); }
.portfolio-heading h2 { font-size: clamp(1.7rem, 3.7vw, 2.65rem); letter-spacing: -.045em; }
.portfolio-heading p { margin-top: .45rem; max-width: 62ch; }
.portfolio-grid, .portfolio-split { display: grid; gap: clamp(.8rem, 2vw, 1.35rem); min-width: 0; }
.portfolio-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.portfolio-split { grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr); align-items: start; }
.portfolio-hero .portfolio-split { align-items: center; }
.portfolio-card, .portfolio-portrait {
  min-width: 0; background: white; border: 1px solid var(--section-line);
  border-radius: var(--section-radius); box-shadow: 0 6px 18px #1923340a;
}
.portfolio-card { display: flex; flex-direction: column; align-items: flex-start; gap: .65rem; padding: clamp(1rem, 2.5vw, 1.55rem); overflow-wrap: anywhere; }
.portfolio-card h3 { font-size: clamp(1.1rem, 2vw, 1.35rem); }
.portfolio-card .portfolio-label { color: var(--section-blue-dark); font-size: .87rem; font-weight: 700; }
.portfolio-card a:last-child { margin-top: auto; }
.portfolio-portrait { display: block; width: min(100%, 350px); height: auto; aspect-ratio: 1; object-fit: cover; justify-self: center; }
.portfolio-actions, .portfolio-filters { display: flex; gap: .55rem; flex-wrap: wrap; }
.portfolio-actions { margin-top: 1.25rem; }
.portfolio-main .portfolio-button, .portfolio-main .portfolio-filters button {
  display: inline-flex; align-items: center; justify-content: center; min-height: 44px; padding: .55rem .9rem;
  border: 1px solid var(--section-blue); border-radius: .56rem; background: var(--section-blue);
  color: white; font: 700 .95rem/1.3 system-ui,sans-serif; text-decoration: none;
}
.portfolio-main .portfolio-button:hover { background: var(--section-blue-dark); }
.portfolio-main .portfolio-outline, .portfolio-main .portfolio-filters button {
  background: white; color: var(--section-blue-dark); border-color: var(--section-line);
}
.portfolio-main .portfolio-outline:hover, .portfolio-main .portfolio-filters button:hover { background: var(--section-soft); }
.portfolio-main .portfolio-filters button[aria-pressed=true] { color: white; background: var(--section-blue); border-color: var(--section-blue); }
.portfolio-main .portfolio-link, #portfolio-footer a { color: var(--section-blue-dark); text-decoration: underline; text-underline-offset: .22em; }
.portfolio-main .portfolio-link { font-weight: 700; }
.portfolio-main :focus-visible, #portfolio-footer :focus-visible { outline: 3px solid var(--section-blue); outline-offset: 3px; }
.portfolio-main .portfolio-filters { margin-bottom: .75rem; }
.portfolio-main #results { margin-bottom: 1rem; }
.portfolio-main .portfolio-list { list-style: disc; padding-left: 1.1rem; }
.portfolio-main .portfolio-list li + li { margin-top: .35rem; }
.portfolio-main .enquiry-form { align-self: stretch; border: 0; box-shadow: none; padding: 0; width: 100%; }
.portfolio-main .enquiry-form .draft-fallback a { margin: 0; }
.portfolio-main .enquiry-form label { font-size: .9rem; color: var(--section-ink); }
.portfolio-main .enquiry-form input, .portfolio-main .enquiry-form textarea {
  background: white; border: 1px solid var(--section-line); border-radius: .55rem; font: inherit;
}
.portfolio-main .enquiry-form .form-note { font-size: .85rem !important; }

.portfolio-main .enquiry-form .button { background: var(--section-blue); border-color: var(--section-blue); }
.portfolio-main .enquiry-form .button:hover { background: var(--section-blue-dark); }
.portfolio-main [hidden] { display: none !important; }
.portfolio-skip { position: fixed; inset: .5rem auto auto .5rem; z-index: 25; padding: .6rem 1rem; background: #fff; color: #192334; }
.portfolio-skip:not(:focus) { clip-path: inset(50%); width: 1px; height: 1px; overflow: hidden; white-space: nowrap; }
.portfolio-main .portfolio-sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
#portfolio-footer { background: var(--section-ivory); border-top: 1px solid var(--section-line); font-size: 16px !important; }
#portfolio-footer .portfolio-foot-grid { display: grid; grid-template-columns: minmax(0,1.4fr) minmax(0,1fr) minmax(0,1fr); gap: 1.5rem 2rem; padding-block: clamp(1.6rem,4vw,2.6rem); }
#portfolio-footer h2 { font-size: 1rem; margin: 0 0 .5rem; }
#portfolio-footer img { width: min(190px, 100%); height: auto; display: block; }
#portfolio-footer .portfolio-foot-brand > p { margin-top: .45rem; max-width: 34ch; }
#portfolio-footer nav { display: flex; flex-wrap: wrap; gap: .35rem 1rem; color: inherit; margin: 0; padding: 0; font: inherit; }
#portfolio-footer nav a, #portfolio-footer .portfolio-foot-contact a { padding: .15rem 0; line-height: 1.5; font-size: .95rem; font-weight: 600; letter-spacing: normal; }
#portfolio-footer .portfolio-foot-contact { overflow-wrap: anywhere; }
#portfolio-footer .portfolio-foot-contact a { display: block; }
#portfolio-footer .portfolio-foot-bottom { border-top: 1px solid var(--section-line); padding-block: .85rem; font-size: .9rem; }
.detail-main .detail-hero, .detail-main .case-body .panel { border-radius: var(--section-radius); }
.detail-main .detail-hero { background: linear-gradient(128deg, #f7f9ff, var(--section-soft)); }
@media (hover:hover) and (prefers-reduced-motion:no-preference) {
  .portfolio-card { transition: border-color .18s, transform .18s; }
  .portfolio-card:has(a):hover { transform: translateY(-2px); border-color: var(--section-blue); }
}
@media (max-width: 52rem) {
  .portfolio-grid, #portfolio-footer .portfolio-foot-grid { grid-template-columns: repeat(2,minmax(0,1fr)); }
  .portfolio-split { grid-template-columns: minmax(0,1fr); }
}
@media (max-width: 34rem) {
  .portfolio-grid, #portfolio-footer .portfolio-foot-grid { grid-template-columns: minmax(0,1fr); }
}
"""


def button(text, href, secondary=False):
    modifier = ' portfolio-outline' if secondary else ''
    return f'<a class="portfolio-button{modifier}" href="{href}">{escape(text)}</a>'


def section(title, content, intro='', tint=False, section_id=''):
    modifier = ' portfolio-tint' if tint else ''
    identity = f' id="{section_id}"' if section_id else ''
    description = f'<p>{escape(intro)}</p>' if intro else ''
    return (f'<section class="portfolio-band{modifier}"{identity}><div class="portfolio-wrap">'
            f'<div class="portfolio-heading"><h2>{escape(title)}</h2>{description}</div>'
            f'{content}</div></section>')


def card(title, description, label='', href='', link_text='View details'):
    category = f'<p class="portfolio-label">{escape(label)}</p>' if label else ''
    link = (f'<a class="portfolio-link" href="{href}">{escape(link_text)}'
            f'<span class="portfolio-sr"> for {escape(title)}</span></a>') if href else ''
    return f'<article class="portfolio-card">{category}<h3>{escape(title)}</h3><p>{escape(description)}</p>{link}</article>'


def grid(cards):
    return '<div class="portfolio-grid">' + ''.join(cards) + '</div>'


def title_panel(title, summary, extra='', portrait=False, role=''):
    role_html = f'<p class="portfolio-role">{escape(role)}</p>' if role else ''
    text = f'<div><h1>{escape(title)}</h1>{role_html}<p>{escape(summary)}</p>{extra}</div>'
    if portrait:
        text = '<div class="portfolio-split">' + text + portrait_image('fetchpriority="high"') + '</div>'
    return '<section class="portfolio-hero"><div class="portfolio-wrap">' + text + '</div></section>'


def portrait_image(extra='loading="lazy"'):
    return ('<img class="portfolio-portrait" src="/assets/shoaib-ahmad-portrait.webp?v=restored-v1" '
            f'alt="Shoaib Ahmad wearing a black outfit" width="720" height="720" {extra}>')


def project_cards(html):
    cards = {}
    for category, href, title in findall(
        r'<article[^>]+data-category="([^"]+)"[^>]*>\s*<a href="(project-\d+\.html)"[^>]*>\s*<h[23]>(.*?)</h[23]>',
        html, DOTALL,
    ):
        cards[href] = (unescape(title), unescape(category))
    if not cards:
        for category, title, href in findall(
            r'<article class="portfolio-card" data-category="([^"]+)">.*?<h3>(.*?)</h3>.*?<a[^>]+href="/(project-\d+\.html)"',
            html, DOTALL,
        ):
            cards[href] = (unescape(title), unescape(category))
    if len(cards) != 15:
        raise ValueError(f'Expected 15 project cards, found {len(cards)}')
    return cards


def project_description(filename):
    html = read(filename)
    found = search(r'<meta name="description" content="([^"]+)"|<meta content="([^"]+)" name="description"', html)
    return unescape(next(value for value in found.groups() if value is not None))


def project_card(filename, projects, filterable=False):
    title, category = projects[filename]
    html = card(title, project_description(filename), category, '/' + filename, 'View project')
    if filterable:
        html = html.replace('class="portfolio-card"', f'class="portfolio-card" data-category="{escape(category)}"', 1)
    return html


def contact_band():
    return section('Have a project in mind?', button('Get in touch', '/contact.html'),
                   'Tell me what you want to build and the outcome you need.', tint=True)


def common_footer():
    primary = ''.join(f'<a href="{href}">{name}</a>' for _, name, href in NAV_LINKS)
    return (
        '<footer id="portfolio-footer"><div class="portfolio-wrap">'
        '<div class="portfolio-foot-grid"><div class="portfolio-foot-brand">'
        '<a href="/" aria-label="Shoaib Ahmad home"><img src="/assets/logo.svg?v=cobalt-v1" alt="" width="190" height="46"></a>'
        '<p>WordPress, frontend development, and Oracle APEX.</p></div>'
        '<div><h2>Explore</h2><nav aria-label="Footer navigation">' + primary + '</nav></div>'
        '<div class="portfolio-foot-contact"><h2>Get in touch</h2>'
        '<a href="mailto:Shoaibahmad6342@gmail.com">Email Shoaib</a>'
        '<a href="https://github.com/shoaibdev4">GitHub</a>'
        '<a href="https://www.linkedin.com/in/shoaib-ahmad-b007b3178/">LinkedIn</a></div></div>'
        '<p class="portfolio-foot-bottom">&copy; <span id="year">2026</span> Shoaib Ahmad</p></div></footer>'
    )


def redesign_sections():
    write('assets/sections.css', SECTION_CSS.lstrip())
    projects = project_cards(read('projects.html'))
    intro_actions = ('<div class="portfolio-actions">' + button('Explore projects', '/projects.html')
                     + button('Get in touch', '/contact.html', True) + '</div>')
    skill_items = (
        ('Frontend', 'Responsive interfaces using HTML, CSS, JavaScript, React, Bootstrap, and Tailwind CSS.', 'skill-frontend.html'),
        ('WordPress', 'Elementor layouts and WordPress customization using PHP and CSS.', 'skill-wordpress.html'),
        ('Oracle APEX', 'Data-driven dashboards, forms, and reports using SQL and PL/SQL.', 'skill-apex.html'),
        ('Python', 'Data handling and application logic using Python, pandas, and scikit-learn.', 'skill-python.html'),
        ('Django', 'Data-driven web applications with Django and SQLite.', 'skill-django.html'),
        ('Power BI', 'Business intelligence reports and data visualization.', 'skill-powerbi.html'),
    )
    core_skills = tuple(card(title, description, href='/' + path, link_text='Explore skill')
                        for title, description, path in skill_items)
    shared_cta = contact_band()
    work = grid(project_card(f'project-{number}.html', projects) for number in (4, 1, 5))
    home = (
        title_panel('Shoaib Ahmad', 'I build responsive WordPress websites, Oracle APEX dashboards, and custom frontend interfaces.',
                    intro_actions, portrait=True, role='WordPress, frontend & Oracle APEX developer')
        + section('Selected projects', work, 'Client websites and application interfaces.', section_id='work')
        + section('What I build', grid(core_skills[:3]), tint=True, section_id='expertise')
        + section('About my work', grid((
            card('About me', 'I’m based in Lahore and have over three years of development experience.', href='/about.html', link_text='Read more'),
            card('How I work', 'I map the user flow, build reusable layouts, and test navigation and responsive behavior.', href='/experience.html', link_text='See experience'),
            card('GitHub projects', 'Explore practical APEX, CRUD, and frontend examples.', href='/projects.html', link_text='Browse projects'),
        )))
        + section('GitHub projects', grid(project_card(f'project-{number}.html', projects)
                                         for number in (13, 14, 15)), tint=True)
        + shared_cta
    )
    about = (
        title_panel('About me', 'I’m Shoaib Ahmad, a frontend and WordPress developer based in Lahore, Pakistan.',
                    intro_actions, portrait=True)
        + section('What I bring to a project', grid((
            card('Development experience', 'Over three years building responsive websites, dashboards, and interfaces with WordPress, JavaScript, and Oracle APEX.'),
            card('How I approach the work', 'I use reusable components, clear navigation, and layouts shaped around the people using them.'),
            card('Education', 'Bachelor of Computer Science, Virtual University of Pakistan.'),
        ))) + shared_cta
    )
    skills = (
        title_panel('Technical skills', 'The tools I use to build client websites, business applications, and data-driven interfaces.')
        + section('Explore my skills', grid(core_skills))
        + section('Tools and technologies', grid((
            card('Frontend', 'HTML5, CSS3, SCSS, JavaScript, React, Bootstrap, Tailwind CSS, and jQuery.'),
            card('Platforms and backend', 'WordPress, Elementor, PHP, Laravel, Oracle APEX, PL/SQL, Django, and Python.'),
            card('Data and reporting', 'SQL, MySQL, SQLite, Chart.js, ECharts, Power BI, and Git.'),
        )), tint=True) + shared_cta
    )
    experience = (
        title_panel('Professional experience', 'More than three years creating responsive websites, dashboards, and application interfaces.')
        + section('Frontend Developer / Software Engineer', grid((
            card('Frontend development', 'Built responsive pages and reusable UI components with HTML, CSS, JavaScript, Bootstrap, and Tailwind CSS.'),
            card('WordPress development', 'Built WordPress websites and customized Elementor page layouts and styling.'),
            card('Oracle APEX development', 'Worked on forms, reports, dashboard cards, navigation, and search and filter interfaces.'),
        )), 'Lahore, Pakistan.')
        + section('Examples of my work', work, tint=True) + shared_cta
    )
    filters = ('<div class="portfolio-filters" role="group" aria-label="Project filters">' +
               ''.join(f'<button type="button" data-filter="{category}" aria-pressed="{str(category == "All").lower()}">{category}</button>'
                       for category in ('All', 'Enterprise UI', 'Web application', 'WordPress', 'Frontend'))
               + f'</div><p id="results" aria-live="polite">{len(projects)} projects</p>')
    archive = (title_panel('Project archive', 'Browse client websites, business applications, and GitHub projects.')
               + section('All projects', filters + grid(project_card(name, projects, True) for name in projects))
               + shared_cta)
    form = search(r'<form class="enquiry-form".*?</form>', read('contact.html'), DOTALL)[0]
    form = form.replace('class="button" type="submit"', 'class="portfolio-button" type="submit"')
    contact_details = ('<div class="portfolio-card"><h3>Contact details</h3><p>Lahore, Pakistan</p>'
                       '<a class="portfolio-link" href="mailto:Shoaibahmad6342@gmail.com">Email Shoaib directly</a>'
                       '<a class="portfolio-link" href="tel:+923446342205">Call +92 344 6342205</a></div>')
    contact = (title_panel('Contact me', 'Tell me about your website, dashboard, or application project.')
               + section('Tell me about your project',
                         '<div class="portfolio-split"><div class="portfolio-card">' + form
                         + '</div>' + contact_details + '</div>',
                         'Prepare an email draft or contact me directly.'))
    content = dict(index=home, about=about, skills=skills, experience=experience, projects=archive, contact=contact)
    for path in sorted(DIST.glob('*.html')):
        html = read(path.name)
        if path.stem in content:
            main = f'<main id="main" class="portfolio-main" tabindex="-1">{content[path.stem]}</main>'
            html = sub(r'<main\b[^>]*>.*?</main>', lambda _: main, html, count=1, flags=DOTALL)
        if path.stem == 'index':
            html = sub(r'<style>.*?</style>\s*', '', html, count=1, flags=DOTALL)
            html = sub(r'<script>\s*if \(\x27IntersectionObserver\x27.*?</script>\s*', '', html, count=1, flags=DOTALL)
            html = html.replace('<a class="skip" href="#main">', '<a class="portfolio-skip" href="#main">')
        html = sub(r'<link rel="stylesheet" href="/assets/sections.css[^"]*">\s*', '', html)
        html = html.replace('</head>', '<link rel="stylesheet" href="/assets/sections.css?v=1">\n</head>', 1)
        footer = common_footer()
        if '<footer' in html:
            html = sub(r'<footer\b[^>]*>.*?</footer>', lambda _: footer, html, count=1, flags=DOTALL)
        else:
            html = html.replace('</body>', footer + '</body>', 1)
        write(path.name, html)


def main():
    write('assets/site-theme.css', apply_cobalt(use_palette(INNER_CSS.lstrip() + INNER_REFRESH_CSS)))
    new_logo = apply_cobalt(use_palette(read('assets/logo.svg').replace('#2563eb', '#277d2e')))
    write('assets/logo.svg', new_logo)
    write('assets/favicon.svg', branded_favicon(new_logo))
    write('assets/navigation.css', NAV_CSS.lstrip())
    write('assets/navigation.js', NAV_JS.lstrip())
    logo = '<img class="portfolio-logo" src="assets/logo.svg?v=emerald-v1" alt="Shoaib Ahmad — Frontend &amp; WordPress" width="190" height="46">'
    home = read('index.html').replace('<span aria-hidden="true">SA</span> Shoaib Ahmad', logo)
    footer_brand = '<div class="footer-brand">' + logo + '<p>&copy; 2026 Shoaib Ahmad</p></div>'
    home = sub(r'(?:<div class="footer-brand"><img[^>]+>)+<p>&copy; 2026 Shoaib Ahmad</p>(?:</div>)+',
               lambda _: footer_brand, home, count=1)
    if 'class="footer-brand"' not in home:
        home = home.replace('<p>&copy; 2026 Shoaib Ahmad</p>', footer_brand, 1)
    home = sub(r"const menu = document.querySelector\('\.menu'\);.*?(?=if \('IntersectionObserver')",
               '', home, count=1, flags=DOTALL)
    portrait = Path(__file__).with_name('portrait.webp.base64')
    portrait_url = 'assets/shoaib-ahmad-portrait.webp?v=restored-v1'
    old_portrait_url = 'assets/shoaib-ahmad-canva.webp'
    if portrait.exists():
        (DIST / portrait_url.split('?')[0]).write_bytes(b64decode(portrait.read_text(encoding='ascii')))
        home = home.replace(SITE + 'assets/workspace-3d.webp', SITE + portrait_url)
        home = home.replace(old_portrait_url, portrait_url.split('?')[0])
        home = home.replace(f'src="{portrait_url.split("?")[0]}"', f'src="{portrait_url}"')
        home = home.replace('width="350" height="350" fetchpriority', 'width="720" height="720" fetchpriority')
        home = home.replace('width="1024" height="1024" fetchpriority', 'width="720" height="720" fetchpriority')
        home = home.replace(
            'class="hero-image" src="assets/workspace-3d.webp" alt="" width="768" height="512"',
            f'class="hero-image portrait" src="{portrait_url}" alt="Shoaib Ahmad wearing a black outfit" width="720" height="720"'
        )
    if '<!-- expanded-home -->' not in home:
        home = home.replace('  </style>', HOME_CSS + '  </style>', 1)
        cta = '    <section class="section" aria-labelledby="contact-title">'
        home = home.replace(cta, HOME_SECTIONS + '\n' + cta, 1)
        home = home.replace('Visa consultancy website</h3>', 'AD-WISE Study Visa Consultancy</h3>')
        home = home.replace('for the visa consultancy website', 'for AD-WISE Study Visa Consultancy')
        view = '<a class="text-link" href="https://github.com/shoaibdev4/hide-region-width-dynamic-action">View GitHub tutorial <span aria-hidden="true">↗</span></a>'
        featured = '<p class="category">WordPress · Elementor</p>\n            <h3>Oman Society of Engineers</h3>\n            <p>A bilingual directory of professional bodies with profile cards and expandable biographies.</p>\n            <a class="text-link" href="project-12.html">Case study <span class="sr-only">for Oman Society of Engineers</span> <span aria-hidden="true">↗</span></a>'
        home = sub(r'<p class="category">GitHub · Oracle APEX</p>.*?' + regex_escape(view), lambda _: featured, home, count=1, flags=DOTALL)
    write('index.html', unify_page(use_palette(refresh_home(home)), 'index'))

    for path in sorted(DIST.glob('*.html')):
        if path.stem in ('index', '404'):
            continue
        html = inner_theme(read(path.name), path.stem)
        html = html.replace('<span class="brand-mark" aria-hidden="true">SA</span> Shoaib Ahmad', logo)
        if path.stem in ('projects', 'project-9'):
            html = sub(r'(?<!Helpknx — )Job Application Platform', 'Helpknx — Job Application Platform', html)
        if path.stem in ('projects', 'project-5'):
            html = html.replace('Visa Consultancy Website', 'AD-WISE Study Visa Consultancy')
        if path.stem == 'about' and portrait.exists():
            html = html.replace(old_portrait_url, portrait_url).replace('width="350" height="350"', 'width="720" height="720"')
            html = sub(
                r'<img alt="[^"]+" class="about-visual"[^>]+/>',
                f'<img class="about-visual profile-photo" alt="Shoaib Ahmad wearing a black outfit" src="{portrait_url}" width="350" height="350">',
                html, count=1,
            )
        if path.stem == 'project-4':
            html = add_live_link(html, 'https://zahidamedicalcomplex.com/')
        if path.stem == 'project-5':
            html = add_live_link(html, 'https://adwiseconsultant.com/')
        if path.stem == 'projects':
            html = add_listings(html)
        if path.stem == 'contact':
            html = sub(r'<section class="cta cta-white">.*?</section>', '', html, count=1, flags=DOTALL)
            if 'id="contact-compose"' not in html:
                form = search(r'<form class="enquiry-form".*?</form>', read('project-1.html'), DOTALL)[0]
                form = sub(r'data-topic="[^"]+"', 'data-topic="Portfolio enquiry"', form, count=1)
                section = ('<section class="contact-compose" id="contact-compose" aria-labelledby="contact-compose-title">'
                           '<h2 id="contact-compose-title">Tell me about your project</h2>'
                           '<p>Prepare a draft to review and send from your email app.</p>' + form + '</section>')
                html = html.replace('</main>', section + '</main>', 1)
        write(path.name, unify_page(use_palette(repair_page(html, path.stem)), path.stem))

    base = read('projects.html')
    for project in PROJECTS:
        name = f'project-{project[0]}'
        write(f'{name}.html', unify_page(use_palette(repair_page(case_page(project, base), name)), name))

    write('404.html', unify_page(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>Page not found | Shoaib Ahmad</title>
<link rel="stylesheet" href="/assets/styles.css?v=portfolio-v2">
<link rel="stylesheet" href="/assets/site-theme.css?v=4">
</head><body><main class="max-w-7xl mx-auto px-6" id="main">
<section class="page-heading"><h1>Page not found</h1><p class="muted mt-6">The address may have changed.</p>
<div class="detail-actions mt-6"><a class="button" href="/">Back to homepage</a><a class="button secondary" href="/projects.html">Browse projects</a></div>
</section></main></body></html>
""", '404'))
    update_sitemap()
    app = read('assets/app.js')
    if 'Portfolio mobile navigation' not in app:
        app += """
// Portfolio mobile navigation
menu?.addEventListener('click', () => {
  menu.textContent = menu.getAttribute('aria-expanded') === 'true' ? 'Close menu' : 'Menu';
});
menu?.closest('header').addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    menu.click();
    menu.focus();
  }
});

if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting) {
        entry.target.classList.add('inner-reveal');
        observer.unobserve(entry.target);
      }
    }
  }, { threshold: 0.1 });
  document.querySelectorAll('main .panel, main .compact-project, main .detail-section').forEach(element => observer.observe(element));
}
"""
    write('assets/app.js', repair_interactions(app))
    redesign_sections()


if __name__ == '__main__':
    main()
