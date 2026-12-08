"""Build the portfolio into dist/.

Run:  python3 src/complete_site.py   (then the Tailwind CLI compiles src/input.css)

dist/ is generated output. This script deletes it and rebuilds every page from
src/content.py and copies src/static/ into dist/assets/, so running the build
twice produces identical files and never stacks duplicate sections.
"""
import json
import shutil
from datetime import date
from html import escape
from pathlib import Path

from content import (CATEGORIES, CATEGORY_ICON, EXPERIENCE_AREAS, FEATURED, GITHUB_WORK, OTHER_TOOLS,
                     PERSON, PROCESS, PROJECTS, SKILL_GROUPS, SKILL_ORDER, SKILLS)

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
STATIC = Path(__file__).resolve().parent / 'static'
SITE = 'https://shoaibdev4.github.io/'
V = '20261208-qa2'  # cache-busting version for CSS, JS, icons, and favicon
YEAR = date.today().year

BY_N = {p['n']: p for p in PROJECTS}
TOTAL = len(PROJECTS)

NAV = (('index', 'Home', '/'), ('about', 'About', '/about.html'), ('skills', 'Skills', '/skills.html'),
       ('experience', 'Experience', '/experience.html'), ('projects', 'Projects', '/projects.html'),
       ('contact', 'Contact', '/contact.html'))


def e(text):
    return escape(str(text), quote=True)


def icon(name, cls='icon'):
    return (f'<svg class="{cls}" aria-hidden="true" focusable="false">'
            f'<use href="/assets/icons.svg?v={V}#{name}"></use></svg>')



def btn(href, text, variant='primary', icon_name='arrow-right'):
    trailing = icon(icon_name) if icon_name else ''
    return f'<a class="btn btn-{variant}" href="{e(href)}">{e(text)}{trailing}</a>'



def skill_url(key):
    return f'/skill-{key}.html'


PORTRAIT_CSS = """
.portrait-composition { position: relative; isolation: isolate; padding: .45rem .65rem 1.7rem 1.05rem; }
.portrait-composition::before,
.portrait-composition::after {
  content: ""; position: absolute; z-index: -1; pointer-events: none;
}
.portrait-composition::before {
  inset: 11% 12% 5% 0; border-radius: 1.7rem;
  background: #a84b20;
  transform: rotate(-4deg);
}
.portrait-composition::after {
  inset: 2% 0 11% 11%; border-radius: 1.25rem;
  background: #dbe7ff; transform: rotate(4deg);
}
.portrait-composition .portrait { padding: .45rem; }
.portrait-contact {
  position: absolute; z-index: 1; bottom: .42rem; inset-inline-start: .3rem; display: flex;
  flex-wrap: wrap; align-items: center; gap: .45rem; max-width: calc(100% - .6rem);
}
.portrait-call {
  display: inline-flex; align-items: center; gap: .65rem; min-height: 48px;
  padding: .55rem .8rem .55rem .55rem; background: #fff; color: #192334;
  border: 1px solid #dbe4f2; border-radius: .9rem; text-decoration: none;
  box-shadow: 0 10px 30px #19233426;
}
.portrait-whatsapp {
  display: inline-flex; align-items: center; gap: .35rem; min-height: 44px; padding: .55rem .7rem;
  border-radius: .75rem; color: #fff; background: #176b44; text-decoration: none;
  font-size: .86rem; font-weight: 700;
}
.portrait-whatsapp:hover { background: #115335; color: white; }
.portrait-whatsapp .icon { width: 1rem; height: 1rem; }
.portrait-call:hover { color: #1b42a5; border-color: #2454c6; }
.portrait-call:focus-visible { outline: 3px solid #2454c6; outline-offset: 3px; }
.portrait-call-icon {
  flex: 0 0 auto; display: grid; place-items: center; width: 2.35rem; height: 2.35rem;
  border-radius: .55rem; background: #2454c6; color: #fff;
}
.portrait-call strong, .portrait-call-number { display: block; line-height: 1.3; }
.portrait-call strong { font-size: .9rem; }
.portrait-call-number { margin-top: .15rem; font-size: .82rem; white-space: nowrap; color: #435169; }
@media (max-width: 30rem) {
  .hero-grid .hero-media, .page-hero-grid .hero-media { width: min(100%, 20rem); justify-self: center; }
  .portrait-composition { padding-right: .55rem; padding-bottom: .3rem; }
  .portrait-contact { position: relative; inset: auto; margin-top: -.55rem; max-width: 100%; }
}
"""


WHATSAPP_URL = 'https://wa.me/' + PERSON['phone_href'].removeprefix('tel:+')


def portrait(eager, sizes='(min-width: 64rem) 26rem, (min-width: 40rem) 22rem, 82vw'):
    loading = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return ('<div class="portrait-composition"><figure class="portrait"><img src="/assets/img/shoaib-ahmad-portrait-720.webp" '
            'srcset="/assets/img/shoaib-ahmad-portrait-480.webp 480w, /assets/img/shoaib-ahmad-portrait-720.webp 720w" '
            f'sizes="{sizes}" width="720" height="720" alt="Portrait of Shoaib Ahmad wearing a black outfit" {loading}></figure>'
            f'<div class="portrait-contact"><a class="portrait-call" href="{e(PERSON["phone_href"])}">'
            f'<span class="portrait-call-icon">{icon("phone")}</span><span><strong>Call Shoaib</strong>'
            f'<span class="portrait-call-number">{e(PERSON["phone_display"])}</span></span></a>'
            f'<a class="portrait-whatsapp" href="{e(WHATSAPP_URL)}">{icon("send")}WhatsApp</a></div></div>')


def tags(items, label='Technologies'):
    return f'<ul class="tags" aria-label="{e(label)}">' + ''.join(f'<li>{e(t)}</li>' for t in items) + '</ul>'


def check_list(items, cls='check-list'):
    return f'<ul class="{cls}">' + ''.join(f'<li>{icon("check")}<span>{e(i)}</span></li>' for i in items) + '</ul>'


def section(body, title=None, eyebrow=None, intro=None, sid=None, tint=False, link=None, cls=''):
    sid = sid or (title and ''.join(ch if ch.isalnum() else '-' for ch in title.lower()).strip('-'))
    classes = ' '.join(c for c in ('section', 'section-tint' if tint else '', cls) if c)
    head = ''
    if title:
        kicker = f'<p class="eyebrow">{e(eyebrow)}</p>' if eyebrow else ''
        lead = f'<p class="section-intro">{e(intro)}</p>' if intro else ''
        side = (f'<a class="text-link" href="{e(link[1])}">{e(link[0])}{icon("arrow-right")}</a>') if link else ''
        head = (f'<div class="section-head"><div>{kicker}<h2 id="{sid}-title">{e(title)}</h2>{lead}</div>{side}</div>')
    label = f' aria-labelledby="{sid}-title"' if title else ''
    return f'<section class="{classes}" id="{sid}"{label}><div class="container">{head}{body}</div></section>'


def breadcrumb(*trail):
    items = ['<li><a href="/">Home</a></li>']
    for text, href in trail[:-1]:
        items.append(f'<li><a href="{e(href)}">{e(text)}</a></li>')
    items.append(f'<li><span aria-current="page">{e(trail[-1][0])}</span></li>')
    return '<nav class="breadcrumb" aria-label="Breadcrumb"><ol>' + ''.join(items) + '</ol></nav>'


def page_hero(title, lead, trail, eyebrow=None, actions='', extra='', media='', icon_name=None):
    kicker = f'<p class="eyebrow">{e(eyebrow)}</p>' if eyebrow else ''
    tile = f'<span class="icon-tile icon-tile-lg">{icon(icon_name)}</span>' if icon_name else ''
    acts = f'<div class="actions">{actions}</div>' if actions else ''
    text = f'<div class="page-hero-text">{tile}{kicker}<h1>{e(title)}</h1><p class="lead">{e(lead)}</p>{extra}{acts}</div>'
    inner = f'<div class="page-hero-grid">{text}{media}</div>' if media else text
    return f'<section class="page-hero"><div class="container">{breadcrumb(*trail)}{inner}</div></section>'


def cta_band(title='Have a project in mind?', text='Tell me what you want to build and what visitors or users need to do. I’ll reply by email.'):
    return (f'<section class="cta-band" aria-labelledby="cta-title"><div class="container cta-inner">'
            f'<div><h2 id="cta-title">{e(title)}</h2><p>{e(text)}</p></div>'
            f'<div class="actions">{btn("/contact.html", "Contact me", "light")}'
            f'<a class="btn btn-outline-light" href="mailto:{PERSON["email"]}">{icon("mail")}Email directly</a></div>'
            f'</div></section>')


# ---------------------------------------------------------------- project parts
def project_card(p, i=0, filterable=False):
    category = f' data-category="{e(p["category"])}"' if filterable else ''
    return (f'<article class="card project-card project-text-card"{category} data-reveal style="--i:{i % 6}">'
            f'<div class="card-body"><h3><a class="card-link" href="/project-{p["n"]}.html">{e(p["title"])}</a></h3>'
            f'<p class="project-summary">{e(p["summary"])}</p>'
            f'<div class="project-layout"><p><strong>Technologies used</strong></p>'
            f'{tags([name for name, _ in p["tech"]])}</div></div></article>')


def project_grid(numbers, filterable=False):
    return '<div class="card-grid">' + ''.join(project_card(BY_N[n], i, filterable) for i, n in enumerate(numbers)) + '</div>'


# ---------------------------------------------------------------- skill parts
def evidence_label(key):
    s = SKILLS[key]
    if s['evidence'] == 'cv':
        return 'Listed on CV'
    if s['evidence'] == 'experience':
        return 'Work experience'
    n = len(s['projects'])
    return f'Used in {n} portfolio project{"s" if n != 1 else ""}'


def skill_card(key, i=0):
    s = SKILLS[key]
    badge_cls = 'badge badge-muted' if s['evidence'] == 'cv' else 'badge'
    return (f'<article class="card skill-card" data-reveal style="--i:{i % 6}">'
            f'<span class="icon-tile">{icon(s["icon"])}</span>'
            f'<h3><a class="card-link" href="{skill_url(key)}" aria-label="{e("View " + s["title"] + " skill details")}">{e(s["title"])}</a></h3>'
            f'<p>{e(s["card"])}</p>'
            f'<div class="card-actions"><span class="{badge_cls}">{e(evidence_label(key))}</span>'
            f'<span class="card-cta" aria-hidden="true">View details{icon("arrow-right")}</span></div></article>')


# ---------------------------------------------------------------- chrome
AR_OM = {
    'Remote services': 'خدمات عن بُعد', 'View remote services': 'عرض الخدمات عن بُعد',
    'Available for remote projects': 'متاح للعمل على مشاريع عن بُعد',
    'Remote WordPress & Oracle APEX development': 'تطوير ووردبريس وOracle APEX عن بُعد',
    'Remote development services': 'خدمات التطوير عن بُعد', 'Countries I serve remotely': 'الدول التي أخدمها عن بُعد',
    'United Kingdom': 'المملكة المتحدة', 'United States': 'الولايات المتحدة',
    'United Arab Emirates': 'الإمارات العربية المتحدة', 'Oman': 'عُمان',
    'Saudi Arabia': 'المملكة العربية السعودية', 'Bahrain': 'البحرين',
    'Based in Lahore, Pakistan, and available for projects in the UK, US, UAE, Oman, Saudi Arabia, and Bahrain.':
        'أعمل من لاهور، باكستان، ومتاح للمشاريع عن بُعد في المملكة المتحدة والولايات المتحدة والإمارات وعُمان والسعودية والبحرين.',
    'Home': 'الرئيسية', 'About': 'نبذة عني', 'About me': 'نبذة عني',
    'Skills': 'المهارات', 'Experience': 'الخبرة', 'Projects': 'المشاريع',
    'Contact': 'التواصل', 'Contact me': 'تواصل معي', 'Menu': 'القائمة', 'Close': 'إغلاق',
    'Main': 'القائمة الرئيسية', 'Footer': 'روابط التذييل', 'Explore': 'استكشف',
    'Back to top': 'العودة إلى الأعلى', 'Skip to main content': 'انتقل إلى المحتوى الرئيسي',
    'Shoaib Ahmad': 'شعيب أحمد', 'Shoaib Ahmad — home': 'شعيب أحمد — الرئيسية',
    'Portrait of Shoaib Ahmad wearing a black outfit': 'صورة شعيب أحمد بملابس سوداء',
    'Call Shoaib': 'اتصل بشعيب', 'Email': 'البريد الإلكتروني', 'Phone': 'الهاتف',
    'Lahore, Pakistan': 'لاهور، باكستان', 'Location': 'الموقع', 'Education': 'التعليم',
    'Languages': 'اللغات', 'English and Urdu': 'الإنجليزية والأردية',
    'View projects': 'عرض المشاريع', 'See the projects': 'عرض المشاريع', 'All projects': 'جميع المشاريع',
    'Featured work': 'أعمال مختارة', 'Selected projects': 'مشاريع مختارة', 'Portfolio': 'معرض الأعمال',
    'What I worked on': 'مساهمتي في المشروع', 'View case study': 'عرض تفاصيل المشروع',
    'My verified role': 'دوري المؤكد',
    'What I built': 'ما قمت ببنائه',
    'Project overview': 'نظرة عامة على المشروع',
    'Evidence and links': 'الأدلة والروابط',
    'Project type': 'نوع المشروع',
    'Scope': 'النطاق',
    'Project': 'مشروع',
    'Practice or reference project': 'مشروع تدريبي أو مرجعي',
    'Practice project': 'مشروع تدريبي',
    'Visit live website': 'زيارة الموقع المباشر',
    'View source on GitHub': 'عرض المصدر على GitHub',
    'Back to archive': 'العودة إلى الأرشيف',
    'Previous project': 'المشروع السابق',
    'Next project': 'المشروع التالي',
    'View project': 'عرض المشروع',
    'Project scope': 'نطاق المشروع',
    'Practice / fork scope': 'نطاق التدريب أو الفرع', 'View case study': 'عرض تفاصيل المشروع',
    'Read case study': 'اقرأ تفاصيل المشروع', 'Case study': 'تفاصيل المشروع',
    'Visit live site': 'زيارة الموقع', 'Visit live website': 'زيارة الموقع', 'Live site': 'الموقع المباشر',
    'View source on GitHub': 'عرض الكود على GitHub', 'GitHub repository': 'مستودع GitHub',
    'Source': 'الكود المصدري', 'What I work with': 'الأدوات التي أستخدمها', 'All skills': 'جميع المهارات',
    'More about me': 'المزيد عني', 'View experience': 'عرض الخبرة', 'How I work': 'طريقة عملي',
    'Process': 'مراحل العمل', 'Selected GitHub work': 'أعمال مختارة من GitHub', 'Open source': 'مفتوح المصدر',
    'GitHub profile': 'حساب GitHub', 'Let’s talk about your project': 'خلّنا نتكلم عن مشروعك',
    'Go to contact form': 'فتح نموذج التواصل', 'Filter by category': 'التصفية حسب الفئة',
    'All': 'الكل', 'all categories': 'جميع الفئات', 'Enterprise UI': 'واجهات الأعمال',
    'Web application': 'تطبيق ويب', 'Frontend': 'واجهات أمامية',
    'No projects in this category.': 'لا توجد مشاريع في هذه الفئة.',
    'Department': 'القسم', 'Accounting': 'المحاسبة', 'Research': 'الأبحاث', 'Sales': 'المبيعات',
    'Employee': 'الموظف', 'Job': 'الوظيفة', 'President': 'الرئيس', 'Manager': 'المدير',
    'Clerk': 'كاتب', 'Analyst': 'محلل', 'Salesman': 'مندوب مبيعات', 'Session State:': 'حالة الجلسة:',
    'Enter your name.': 'أدخل اسمك.',
    'Enter a valid email address.': 'أدخل عنوان بريد إلكتروني صالحًا.',
    'Enter at least 10 characters.': 'أدخل 10 أحرف على الأقل.',
    'Please correct the marked fields.': 'صحّح الحقول المحددة.',
    'Draft copied. Paste it into your email app.': 'تم نسخ المسودة. ألصقها في تطبيق البريد.',
    'Email draft': 'مسودة البريد الإلكتروني',
    'Previous project': 'المشروع السابق', 'Next project': 'المشروع التالي',
    'Back to archive': 'العودة إلى المشاريع',
    'Browse projects': 'تصفح المشاريع', 'Error 404': 'خطأ 404',
    'The page you’re looking for doesn’t exist or may have moved.': 'هذه الصفحة غير موجودة أو ربما نُقلت.',
    'Breadcrumb': 'مسار التنقل', 'Project navigation': 'التنقل بين المشاريع',
    'What I work on': 'مجالات عملي', 'How I approach projects': 'كيف أتعامل مع المشاريع',
    'Background': 'الخلفية', 'Work I’m proud of': 'أعمال أفتخر بها',
    'Have a project in mind?': 'عندك مشروع في بالك؟',
    'Current role': 'الدور الحالي',
    'Type of work': 'مجالات العمل', 'Projects by type': 'المشاريع حسب الفئة',
    'Tools and related skills': 'الأدوات والمهارات المرتبطة',
    'What I can build for you': 'ما يمكنني تنفيذه لك',
    'What it’s used for': 'الاستخدامات',
    'Contact Shoaib Ahmad': 'تواصل مع شعيب أحمد',
    'Remote WordPress, frontend & Oracle APEX development': 'تطوير ووردبريس والواجهات وOracle APEX عن بُعد',
    'Palace Event Booking': 'حجز قاعات المناسبات',
    'Healthcare Services & Appointments': 'الخدمات الصحية والمواعيد',
    'Study Visa': 'تأشيرة الدراسة',
    'Enterprise Technology Services': 'خدمات التقنية للمؤسسات',
    'Radiation Safety Services': 'خدمات السلامة الإشعاعية',
    'Video Streaming Interface': 'واجهة بث الفيديو',
    'Job Application Portal': 'بوابة التقديم للوظائف',
    'Accounting Dashboard Interface': 'واجهة لوحة معلومات محاسبية',
    'Interior Design Services': 'خدمات التصميم الداخلي',
    'Bilingual Professional Directory': 'دليل مهني ثنائي اللغة',
    'Technologies used': 'التقنيات المستخدمة',
    'Templates & layout': 'القوالب والتخطيط', 'Templates and technologies': 'القوالب والتقنيات',
    'WhatsApp': 'واتساب', 'Chat on WhatsApp': 'راسلني عبر واتساب',
    'Overview': 'نظرة عامة', 'The project': 'المشروع', 'Purpose': 'هدف المشروع',
    'At a glance': 'لمحة سريعة', 'Category': 'الفئة', 'Technologies': 'التقنيات',
    'Focus': 'التركيز', 'Links': 'الروابط', 'Features and technology': 'المزايا والتقنيات',
    'Details': 'التفاصيل', 'Key features': 'المزايا الرئيسية', 'Technology': 'التقنية',
    'How it was used': 'كيف استُخدمت', 'Related skills': 'مهارات ذات صلة',
    'Previous project': 'المشروع السابق', 'Next project': 'المشروع التالي',
    'Send a message': 'أرسل رسالة', 'Your message': 'رسالتك', 'Your name': 'اسمك',
    'Email address': 'عنوان البريد الإلكتروني', '(required)': '(مطلوب)', 'Topic': 'الموضوع',
    'Project details': 'تفاصيل المشروع', 'Open email draft': 'افتح مسودة البريد',
    'Copy draft': 'نسخ المسودة',
    'Draft copied. Paste it into your email app.': 'تم نسخ المسودة. الصقها في تطبيق البريد.',
    'Could not access the clipboard. Select and copy the draft below.': 'تعذر الوصول إلى الحافظة. حدّد المسودة وانسخها أدناه.',
    'Could not access the clipboard. Copy the text shown below.': 'تعذر الوصول إلى الحافظة. انسخ النص الظاهر أدناه.',
    'Email draft': 'مسودة البريد الإلكتروني',
    'Please correct the marked fields.': 'يرجى تصحيح الحقول المحددة.',
    'Enter your name.': 'أدخل اسمك.',
    'Enter a valid email address.': 'أدخل بريدًا إلكترونيًا صحيحًا.',
    'Enter at least 10 characters.': 'أدخل 10 أحرف على الأقل.',
    'Contact directly': 'تواصل مباشرة', 'Email me directly': 'راسلني مباشرة',
    'Website or WordPress': 'موقع ويب أو ووردبريس', 'Oracle APEX application': 'تطبيق Oracle APEX',
    'Frontend or UI work': 'تطوير الواجهات', 'Job opportunity': 'فرصة عمل', 'Something else': 'موضوع آخر',
    'Page not found': 'الصفحة غير موجودة', 'Back to home': 'العودة إلى الرئيسية',
    'Frontend, WordPress & Oracle APEX developer': 'مطوّر واجهات أمامية وووردبريس وOracle APEX',
    'I build responsive WordPress websites, Oracle APEX business applications, and custom frontend interfaces that help visitors and staff find what they need quickly.':
        'أطوّر مواقع ووردبريس متجاوبة، وتطبيقات أعمال باستخدام Oracle APEX، وواجهات مخصّصة تساعد الزوار والموظفين في الوصول إلى ما يحتاجونه بسرعة.',
    'I build responsive WordPress websites and Oracle APEX applications, with clear frontend interfaces.':
        'أبني مواقع ووردبريس متجاوبة وتطبيقات Oracle APEX بواجهات أمامية واضحة.',
    'I’m Shoaib Ahmad, a frontend and WordPress developer in Lahore, Pakistan, with 3+ years of experience building responsive websites, dashboards, and web application interfaces.':
        'أنا شعيب أحمد، مطوّر واجهات أمامية وووردبريس من لاهور، باكستان. لدي أكثر من ثلاث سنوات من الخبرة في بناء مواقع متجاوبة ولوحات معلومات وواجهات لتطبيقات الويب.',
    'The tools I use to build business websites, database-driven applications, and responsive interfaces. Each skill page explains what the technology is for and shows related work.':
        'الأدوات التي أستخدمها لبناء مواقع الأعمال والتطبيقات المرتبطة بقواعد البيانات والواجهات المتجاوبة. تشرح كل صفحة مهارة استخدام التقنية وتعرض الأعمال المرتبطة بها.',
    '3+ years building responsive websites, WordPress sites, and Oracle APEX application screens.':
        'أكثر من ثلاث سنوات في بناء مواقع متجاوبة ومواقع ووردبريس وواجهات تطبيقات Oracle APEX.',
    'Client websites, business applications, and GitHub projects. Filter by category, then open a project to see what it does, what I built, and the technologies involved.':
        'مواقع عملاء وتطبيقات أعمال ومشاريع GitHub. اختر فئة، ثم افتح المشروع لمعرفة هدفه ومساهمتي فيه والتقنيات المستخدمة.',
    'Tell me about your website, WordPress, or Oracle APEX project, or contact me directly by email or phone.':
        'خبرني عن مشروع موقعك أو ووردبريس أو Oracle APEX، أو تواصل معي مباشرة بالبريد الإلكتروني أو الهاتف.',
    'This form opens your email app.': 'يفتح هذا النموذج تطبيق البريد الإلكتروني.',
    'It prepares a draft addressed to me. Nothing is sent until you press send in your email app.':
        'يجهّز مسودة رسالة موجّهة إليّ. تبقى المسودة في تطبيق البريد حتى تضغط على إرسال.',
    'So I can reply to you.': 'حتى أتمكّن من الرد عليك.',
    'What you want to build, your timeline, and any links. At least 10 characters.':
        'اذكر ما ترغب في بنائه والمدة المطلوبة وأي روابط. اكتب 10 أحرف على الأقل.',
    'Frontend, WordPress, and Oracle APEX developer based in Lahore, Pakistan.':
        'مطوّر واجهات أمامية وووردبريس وOracle APEX، مقيم في لاهور، باكستان.',
    'Client websites and business applications, with what each one does and what I built.':
        'مواقع للعملاء وتطبيقات للأعمال، مع شرح وظيفة كل مشروع ومساهمتي فيه.',
    'Each skill links to a page with practical examples and related projects.':
        'لكل مهارة صفحة تعرض أمثلة عملية ومشاريع مرتبطة بها.',
}

# The tuple order matches the stable project inventory numbers.
PROJECT_COPY_AR = (
    ('واجهات ولوحات معلومات مخصصة في Oracle APEX', 'بطاقات ولوحات معلومات وتقارير تفاعلية ونماذج وشاشات بحث مخصصة لتطبيقات الأعمال باستخدام Oracle APEX.'),
    ('متتبع مالي شخصي مع توقع النفقات', 'تطبيق Django لتتبع الدخل والنفقات، وعرض التقارير وتصدير البيانات وتوقع النفقات بالتعلم الآلي.'),
    ('حجز قاعات المناسبات', 'موقع ووردبريس متجاوب لحجز المناسبات حسب الفئة والوقت المتاح، مع موافقة الإدارة.'),
    ('الخدمات الصحية والمواعيد', 'موقع للرعاية الصحية يعرض الخدمات وملفات الأطباء وخيارات حجز المواعيد.'),
    ('تأشيرة الدراسة', 'موقع استشاري يعرض خدمات التأشيرات ومعلومات الدول وآراء العملاء والأسئلة الشائعة، مع خيارات طلب الاستشارة.'),
    ('خدمات التقنية للمؤسسات', 'موقع ووردبريس يعرض خدمات المؤسسات والحلول التقنية عبر أقسام واضحة للخدمات والقطاعات والعلامات التجارية.'),
    ('خدمات السلامة الإشعاعية', 'موقع لخدمات السلامة الإشعاعية، يشمل تقييم المواد المشعة الطبيعية والتدريب والمعايرة والمنتجات وخدمات الشارات.'),
    ('واجهة بث الفيديو', 'واجهة ترفيه متجاوبة لتصفح الأفلام والفيديوهات والمقاطع القصيرة والرسومات والموسيقى.'),
    ('بوابة التقديم للوظائف', 'واجهة للتقديم على الوظائف تدعم ملفات المتقدمين ورفع المستندات والتنقل السهل.'),
    ('واجهة لوحة معلومات محاسبية', 'لوحة مالية لتنظيم السجلات المحاسبية وعرض التقارير وتبسيط قراءة البيانات المالية.'),
    ('خدمات التصميم الداخلي', 'موقع متجاوب يعرض خدمات التصميم الداخلي والأفكار وخيارات تطوير المساحات المنزلية.'),
    ('دليل مهني ثنائي اللغة', 'صفحة Elementor ثنائية اللغة تسهّل تصفح الملفات المهنية.'),
    ('إظهار وإخفاء مناطق Oracle APEX', 'مثال موثق في Oracle APEX لإظهار المناطق وإخفائها باستخدام الأزرار والإجراءات الديناميكية.'),
    ('واجهة تجريبية لإدارة السجلات', 'مشروع تدريبي لإدارة سجلات المستخدمين عبر واجهة ويب بسيطة.'),
    ('واجهة قائمة مطعم', 'واجهة قائمة مطعم تضم صفحات مستقلة للأطباق والعروض الخاصة.'),
    ('ملف أعمال مطوّر', 'ملف أعمال يستضيفه GitHub Pages ويضم نظام تصميم موحدًا وتخطيطات متجاوبة وفلاتر للمشاريع وصفحات للمهارات.'),
    ('نسخة سابقة من ملف الأعمال', 'نسخة سابقة من ملف أعمالي، تتضمن صفحات HTML وملفات صور محلية.'),
    ('نموذج عروض خاصة لمطعم', 'نموذج لقائمة مطعم يتضمن قائمة للملف الشخصي وأدوات للعروض الخاصة وبطاقات للأطباق.'),
    ('نموذج قائمة مطعم للجوال', 'مشروع تدريبي لقائمة مطعم على الجوال، مع صفحات منفصلة للقائمة والفلاتر وتجربة الأزرار.'),
    ('نموذج بطاقات أطباق باستخدام Bootstrap', 'مشروع تدريبي صغير باستخدام Bootstrap، يتضمن بطاقات أطباق وقسمًا للعروض ومثالًا منفصلًا على الأزرار.'),
    ('تجربة تصميم بطاقات الأطباق', 'تمرين لتطوير الواجهات يتضمن شريط تنقل وبطاقات أطباق وتنسيقات CSS مخصصة.'),
    ('قائمة عناصر باستخدام JavaScript', 'تمرين JavaScript يتضمن قائمة عناصر وأدوات لإضافة عناصر ومثالًا منفصلًا لشريط التنقل.'),
    ('تمرين على واجهة جدولة المواعيد', 'صفحة تدريبية باستخدام HTML وCSS لاختيار مواعيد فردية أو جماعية أو مشتركة.'),
    ('تمرين تصميم ملف مطوّر', 'تمرين لتصميم ملف أعمال ثابت يضم نموذجًا لملف مطوّر وتنقلًا ورابط تواصل.'),
    ('قوالب بريد إلكتروني باستخدام HTML', 'مجموعة تجارب لتصميم رسائل HTML، منها دعوة لندوة عبر الإنترنت وتصاميم لرسائل بسيطة.'),
    ('تجربة تصميم رسالة بريد إلكتروني', 'تجربة من صفحة واحدة لتصميم رسالة HTML، بنص تجريبي وتخطيط مختصر.'),
    ('تجارب البريد الإلكتروني والنماذج', 'مجموعة تدريبية تتضمن قوالب بريد HTML وتخطيطات نماذج وجداول باستخدام Bootstrap ومثالًا على jQuery.'),
    ('إضافات رفع الملفات', 'مرجع تدريبي لإنشاء صور مصغرة وتنظيم عمليات رفع الملفات في قائمة انتظار.'),
)
for project, (title, summary) in zip(PROJECTS, PROJECT_COPY_AR, strict=True):
    AR_OM[project['title']] = title
    AR_OM[project['summary']] = summary


PROJECT_CARD_CSS = """
.contact-layout > *, .contact-card > span { min-width: 0; }
.contact-card > span { overflow-wrap: anywhere; }
.project-text-card { border-block-start: 3px solid var(--selected); }
#all-projects .project-text-card .card-body { padding: clamp(.85rem, 2.5vw, 1.35rem); }
.project-text-card .project-summary { margin-block: .5rem 1rem; }
.project-layout {
  margin-block: auto 0; padding: .7rem .85rem; border-radius: 9px;
  background: var(--accent-soft); color: var(--ink);
}
.project-stack > div { padding-block: .75rem; border-block-end: 1px solid var(--line); }
.project-stack dt { font-weight: 700; }
.project-stack dd { margin: .25rem 0 0; }
"""

LANGUAGE_CSS = """
.language-switch { display: flex; gap: .25rem; margin-inline-start: .45rem; }
.language-switch[hidden] { display: none; }
.language-switch button {
  padding: .35rem .55rem; min-height: 2.75rem; background: white; color: #192334;
  border: 1px solid var(--line-strong); border-radius: 8px; font: 650 .85rem system-ui, sans-serif;
  cursor: pointer; white-space: nowrap;
}
.language-switch button:hover { background: var(--accent-soft); color: var(--accent-strong); border-color: var(--accent); }
.language-switch button:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
[dir="rtl"] .site-nav a.nav-cta { margin-inline: .35rem 0; margin-left: 0; }
[dir="rtl"] .portrait-call-number, [dir="rtl"] .footer-contact a[href^="tel:"],
[dir="rtl"] .contact-card[href^="tel:"] { direction: ltr; unicode-bidi: isolate; }
[dir="rtl"] .project-card p[lang="en"], [dir="rtl"] .prose p[lang="en"] { text-align: start; }
@media (min-width: 52.01rem) and (max-width: 66rem) {
  .site-nav a { padding-inline: .4rem; }
  .language-switch { margin-inline-start: .2rem; }
  .language-switch button { padding-inline: .4rem; }
}
@media (max-width: 52rem) {
  .language-switch { margin: .5rem 0 0; }
}
"""

LANGUAGE_JS = r"""
(() => {
  const controls = document.querySelector('.language-switch');
  const switchButton = controls.querySelector('button');
  const englishTitle = document.title;
  const dictionary = JSON.parse(document.querySelector('#ar-om-translations').textContent);
  const originals = new WeakMap();
  const rendered = new WeakMap();
  const attributes = new WeakMap();
  let language = 'en';

  const departmentNames = ['Accounting', 'Research', 'Sales'];
  function normalize(value) {
    return value.replace(/^(\d+ employees in )(.+)$/, (text, prefix, department) => {
      const original = departmentNames.find(name => dictionary[name] === department);
      return original ? prefix + original : text;
    });
  }

  function arabic(value) {
    if (Object.hasOwn(dictionary, value)) return dictionary[value];
    let match = value.match(/^Showing (\d+) of (\d+) projects \((.+)\)$/);
    if (match) return `عرض ${match[1]} من أصل ${match[2]} مشروعًا (${dictionary[match[3]] ?? match[3]})`;
    match = value.match(/^All (\d+) projects$/);
    if (match) return `عرض جميع المشاريع (${match[1]})`;
    match = value.match(/^(\d+) projects$/);
    if (match) return `${match[1]} مشروعًا`;
    match = value.match(/^(\d+) employees in (.+)$/);
    if (match) return `عدد الموظفين: ${match[1]} — ${dictionary[match[2]] ?? match[2]}`;
    match = value.match(/^Opening your email app with a draft to (.+?)\. Review it and press send there\. If nothing opens, email .+ directly\.$/);
    if (match) return `جارٍ فتح مسودة في تطبيق البريد إلى ${match[1]}. راجعها وأرسلها من التطبيق. إذا لم يُفتح التطبيق، راسلني مباشرة.`;
    return value;
  }

  function updateText(node) {
    if (node.parentElement?.closest('.language-switch, script, style, svg, code, textarea, noscript')) return;
    const value = node.nodeValue;
    if (!value.trim()) return;
    if (!originals.has(node) || rendered.get(node) !== value) originals.set(node, value);
    const source = originals.get(node);
    const key = source.trim();
    const english = normalize(key);
    const next = source.replace(key, () => language === 'ar-OM' ? arabic(english) : english);
    rendered.set(node, next);
    if (value !== next) node.nodeValue = next;
    const parent = node.parentElement;
    // Mark an English fallback only when this entire static text label is English.
    if (parent?.matches('main h1, main h2, main h3, main p, main dt, main dd') &&
        parent.childNodes.length === 1 && (!parent.hasAttribute('lang') || parent.hasAttribute('data-language-fallback'))) {
      if (language === 'ar-OM' && next.trim() === english && /[a-z]{3}/i.test(next)) {
        parent.lang = 'en';
        parent.setAttribute('data-language-fallback', '');
      } else if (parent.hasAttribute('data-language-fallback')) {
        parent.removeAttribute('lang');
        parent.removeAttribute('data-language-fallback');
      }
    }
  }

  function apply(next) {
    language = next === 'ar-OM' ? 'ar-OM' : 'en';
    const isArabic = language === 'ar-OM';
    document.documentElement.lang = language;
    document.documentElement.dir = isArabic ? 'rtl' : 'ltr';
    const section = document.querySelector('main h1')?.textContent.trim();
    const sourceHeading = originals.get(document.querySelector('main h1')?.firstChild)?.trim() || section;
    document.title = isArabic && sourceHeading
      ? `${arabic(sourceHeading)} | ${dictionary['Shoaib Ahmad']}`
      : englishTitle;
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    for (const node of nodes) updateText(node);
    for (const element of document.querySelectorAll('[aria-label], img[alt]')) {
      if (element.closest('.language-switch')) continue;
      const name = element.hasAttribute('aria-label') ? 'aria-label' : 'alt';
      if (!attributes.has(element)) attributes.set(element, element.getAttribute(name));
      const source = attributes.get(element);
      element.setAttribute(name, isArabic ? arabic(source) : source);
    }
    switchButton.lang = isArabic ? 'en' : 'ar-OM';
    switchButton.dir = isArabic ? 'ltr' : 'rtl';
    switchButton.textContent = isArabic ? 'English' : 'العربية (عُمان)';
  }

  let initial = 'en';
  try { initial = localStorage.getItem('portfolio-language') || 'en'; } catch {}
  apply(initial);
  controls.hidden = false;
  switchButton.addEventListener('click', () => {
    apply(switchButton.lang);
    try { localStorage.setItem('portfolio-language', language); } catch {}
  });

  const dynamic = new MutationObserver(records => {
    for (const { target } of records) {
      if (target.closest?.('[data-draft-form]') && !target.closest('[data-inline-error], [data-draft-status]') &&
          !Array.from(target.children || []).some(child => child.matches('[data-inline-error]'))) continue;
      if (target.nodeType === Node.TEXT_NODE) updateText(target);
      else for (const node of target.childNodes) {
        if (node.nodeType === Node.TEXT_NODE) updateText(node);
        else if (node.nodeType === Node.ELEMENT_NODE && !rendered.has(node)) {
          const walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
          while (walker.nextNode()) updateText(walker.currentNode);
        }
      }
    }
  });
  for (const element of document.querySelectorAll('.nav-toggle-label, [data-project-count], [data-draft-status], [data-draft-form], [data-lov-summary], [data-lov-rows]')) {
    dynamic.observe(element, { childList: true, characterData: true, subtree: true });
  }
})();
"""


def header(current):
    links = []
    for key, text, href in NAV:
        state = ''
        if key == current:
            state = ' aria-current="page"'
        elif current in ('project', 'skill') and key == ('projects' if current == 'project' else 'skills'):
            state = ' data-current-section'
        cls = ' class="nav-cta"' if key == 'contact' else ''
        links.append(f'<li><a href="{href}"{cls}{state}>{text}</a></li>')
    return ('<header class="site-header" data-header><div class="container header-inner">'
            '<a class="brand" href="/"><img src="/assets/logo.svg?v=' + V + '" alt="Shoaib Ahmad — home" width="190" height="46"></a>'
            '<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">'
            + icon('menu') + '<span class="nav-toggle-label">Menu</span></button>'
            '<nav id="site-nav" class="site-nav" aria-label="Main"><ul>' + ''.join(links)
            + '<li><div class="language-switch" role="group" aria-label="Language / اللغة" hidden>'
            '<button type="button" lang="ar-OM" dir="rtl">العربية (عُمان)</button>'
            '</div></li></ul></nav>'
            '</div></header>')


def footer():
    explore = ''.join(f'<li><a href="{href}">{text}</a></li>' for _, text, href in NAV)
    explore += '<li><a href="/remote-services.html">Remote services</a></li>'
    skills = ''.join(f'<li><a href="{skill_url(k)}">{e(SKILLS[k]["title"])}</a></li>'
                     for k in ('wordpress', 'apex', 'frontend', 'php', 'powerbi'))
    contact = (f'<li><a href="mailto:{PERSON["email"]}">{icon("mail")}Email</a></li>'
               f'<li><a href="{PERSON["phone_href"]}">{icon("phone")}{e(PERSON["phone_display"])}</a></li>'
               f'<li><a href="{PERSON["github"]}" rel="me">{icon("github")}GitHub</a></li>'
               f'<li><a href="{PERSON["linkedin"]}" rel="me">{icon("linkedin")}LinkedIn</a></li>')
    return ('<footer class="site-footer"><div class="container">'
            '<div class="footer-grid"><div class="footer-brand">'
            f'<a href="/" class="footer-logo"><img src="/assets/logo.svg?v={V}" alt="Shoaib Ahmad — home" width="190" height="46" loading="lazy"></a>'
            '<p>Frontend, WordPress, and Oracle APEX developer based in Lahore, Pakistan.</p></div>'
            f'<nav aria-label="Footer"><h2>Explore</h2><ul>{explore}</ul></nav>'
            f'<div><h2>Skills</h2><ul>{skills}</ul></div>'
            f'<div><h2>Contact</h2><ul class="footer-contact">{contact}</ul></div></div>'
            f'<div class="footer-bottom"><p>&copy; <span data-year>{YEAR}</span> Shoaib Ahmad</p>'
            f'<a href="#top" class="text-link">Back to top{icon("arrow-up")}</a></div>'
            '</div></footer>')


def person_ld():
    return {'@type': 'Person', '@id': SITE + '#shoaib-ahmad', 'name': PERSON['name'],
            'jobTitle': 'Frontend, WordPress and Oracle APEX Developer', 'url': SITE,
            'address': {'@type': 'PostalAddress', 'addressLocality': 'Lahore', 'addressCountry': 'PK'},
            'sameAs': [PERSON['github'], PERSON['linkedin']],
            'knowsAbout': ['WordPress', 'Elementor', 'Oracle APEX', 'Frontend development', 'PHP', 'Tailwind CSS', 'Bootstrap']}




def document(path, title, description, body, current, og_image='/assets/img/shoaib-ahmad-portrait-720.webp',
             og_alt='Portrait of Shoaib Ahmad', ld=None, noindex=False):
    url = SITE + ('' if path == 'index.html' else path)
    data = ld or {'@context': 'https://schema.org', **person_ld()}
    meta_index = ('<meta name="robots" content="noindex">' if noindex else
                  f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">')
    portrait_style = f"<style>{PORTRAIT_CSS}</style>" if path in ("index.html", "about.html") else ""
    return f"""<!doctype html>
<html lang="en" id="top">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
{meta_index}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Shoaib Ahmad">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:image" content="{SITE.rstrip('/')}{og_image}">
<meta property="og:image:alt" content="{e(og_alt)}">
<meta name="twitter:card" content="summary">
<meta name="theme-color" content="#2454c6">
<link rel="icon" href="/assets/favicon.svg?v={V}" type="image/svg+xml">
<link rel="icon" href="/assets/favicon-32.png?v={V}" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png?v={V}">
<link rel="stylesheet" href="/assets/styles.css?v={V}">
{portrait_style}
<style>{LANGUAGE_CSS}{PROJECT_CARD_CSS}</style>
<script src="/assets/site.js?v={V}" defer></script>
<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip-link" href="#main">Skip to main content</a>
{header(current)}
<main id="main" tabindex="-1">
{body}
</main>
{footer()}
<script type="application/json" id="ar-om-translations">{json.dumps(AR_OM, ensure_ascii=False)}</script>
<script>{LANGUAGE_JS}</script>
</body>
</html>
"""


# ---------------------------------------------------------------- pages
def home():
    facts = ('<ul class="hero-facts">'
             f'<li>{icon("pin")}{e(PERSON["location"])}</li>'
             f'<li>{icon("briefcase")}{e(PERSON["experience"])} experience</li>'
             f'<li>{icon("folder")}{TOTAL} projects</li></ul>')
    hero = ('<section class="hero"><div class="container hero-grid">'
            '<div class="hero-text">'
            '<h1>Shoaib Ahmad</h1>'
            f'<p class="hero-role">{e(PERSON["role"])}</p>'
            '<p class="lead">I build responsive WordPress websites and Oracle APEX applications, with clear frontend interfaces.</p>'
            f'<div class="actions">{btn("/projects.html", "View projects")}{btn("/contact.html", "Contact me", "secondary", "mail")}</div>'
            f'{facts}</div>'
            f'<div class="hero-media">{portrait(True)}</div></div></section>')
    featured = section(project_grid(FEATURED), 'Featured work',
                       'Selected projects', 'Client websites and business applications, with what each one does and what I built.',
                       sid='work', link=(f'All {TOTAL} projects', '/projects.html'))
    groups = ''
    for i, (name, desc, keys) in enumerate(SKILL_GROUPS):
        first = SKILLS[keys[0]]
        links = ''.join(f'<li><a href="{skill_url(k)}">{e(SKILLS[k]["title"])}</a></li>' for k in keys)
        groups += (f'<article class="card group-card" data-reveal style="--i:{i}"><span class="icon-tile">{icon(first["icon"])}</span>'
                   f'<h3>{e(name)}</h3><p>{e(desc)}</p><ul class="link-chips" aria-label="{e(name)} skills">{links}</ul></article>')
    skills = section(f'<div class="card-grid card-grid-4">{groups}</div>', 'What I work with', 'Skills',
                     'Each skill links to a page with practical examples and related projects.', sid='skills-overview',
                     tint=True, link=('All skills', '/skills.html'))
    about = section(
        '<div class="split">'
        '<div class="prose" data-reveal><p>I’m a frontend and WordPress developer in Lahore, Pakistan, with more than three years of experience '
        'building business websites, reusable UI, dashboards, and Oracle APEX application screens.</p>'
        '<p>I contribute the complete implementation: clear information structure, responsive layouts, accessible controls, and bilingual English and Arabic where needed.</p>'
        f'<div class="actions">{btn("/about.html", "More about me", "secondary")}{btn("/experience.html", "View experience", "ghost")}</div></div>'
        '<dl class="facts card" data-reveal>'
        f'<div><dt>{icon("pin")}Location</dt><dd>{e(PERSON["location"])}</dd></div>'
        f'<div><dt>{icon("briefcase")}Experience</dt><dd>{e(PERSON["experience"])} in frontend, WordPress, and Oracle APEX</dd></div>'
        f'<div><dt>{icon("cap")}Education</dt><dd>{e(PERSON["education"][0])}, {e(PERSON["education"][1])}</dd></div>'
        f'<div><dt>{icon("globe")}Languages</dt><dd>{e(PERSON["languages"])}</dd></div></dl></div>',
        'About me', 'About', sid='about')
    process = section(process_steps(), 'How I work', 'Process', 'A simple, repeatable process for websites and applications.',
                      sid='process', tint=True)
    github = section(project_grid(GITHUB_WORK), 'Selected GitHub work', 'Open source',
                     'Practice projects and technical guides.', sid='github')
    contact = ('<section class="contact-band" id="contact" aria-labelledby="contact-title"><div class="container contact-grid">'
               '<div><p class="eyebrow eyebrow-light">Contact</p><h2 id="contact-title">Let’s talk about your project</h2>'
               '<p>Share your goals, timeline, and what you need visitors or users to do. The contact form prepares an email you can review before sending.</p>'
               f'<div class="actions">{btn("/contact.html", "Go to contact form", "light")}</div></div>'
               '<ul class="contact-list">'
               f'<li><a href="mailto:{PERSON["email"]}"><span class="icon-tile">{icon("mail")}</span><span><strong>Email</strong>{e(PERSON["email"])}</span></a></li>'
               f'<li><a href="{PERSON["phone_href"]}"><span class="icon-tile">{icon("phone")}</span><span><strong>Phone</strong>{e(PERSON["phone_display"])}</span></a></li>'
               f'<li><a href="{PERSON["linkedin"]}" rel="me"><span class="icon-tile">{icon("linkedin")}</span><span><strong>LinkedIn</strong>Shoaib Ahmad</span></a></li>'
               '</ul></div></section>')
    remote = section(btn('/remote-services.html', 'View remote services', 'secondary'),
                     'Available for remote projects',
                     intro='Based in Lahore, Pakistan, and available for projects in the UK, US, UAE, Oman, Saudi Arabia, and Bahrain.',
                     sid='remote-services', tint=True)
    body = hero + featured + skills + about + process + github + remote + contact
    ld = {'@context': 'https://schema.org', '@type': 'ProfilePage', '@id': SITE + '#profile', 'url': SITE,
          'name': 'Shoaib Ahmad | Developer Portfolio', 'mainEntity': person_ld()}
    return document('index.html', 'Shoaib Ahmad | WordPress, Frontend & Oracle APEX Developer',
                    'Shoaib Ahmad is a WordPress and Oracle APEX developer in Lahore, available for remote projects in the UK, US, UAE and Oman.', body, 'index', ld=ld)


REMOTE_MARKETS = (
    ('United Kingdom', 'Remote WordPress and Elementor work for UK businesses, including service pages, enquiry forms, and responsive landing pages.'),
    ('United States', 'Remote frontend and WordPress support for US teams, including reusable components, website updates, and responsive interfaces.'),
    ('United Arab Emirates', 'English and Arabic website layouts for UAE businesses, including right-to-left navigation and clear mobile forms.'),
    ('Oman', 'Bilingual WordPress pages and Oracle APEX interfaces, including forms, dashboards, and searchable reports.'),
    ('Saudi Arabia', 'Arabic and English website layouts, with mobile-friendly navigation, forms, and service pages.'),
    ('Bahrain', 'Remote WordPress website development and responsive frontend updates for businesses and teams.'),
)


def remote_services_page():
    lead = ('I’m based in Lahore, Pakistan, and available for remote website and application work with teams in the UK, US, UAE, Oman, Saudi Arabia, and Bahrain.')
    hero = page_hero('Remote WordPress, frontend & Oracle APEX development', lead,
                     [('Remote services', '')],
                     actions=btn('/contact.html', 'Contact me') + btn('/projects.html', 'View projects', 'secondary'))
    services = (
        ('wordpress', 'WordPress and Elementor', 'Business websites, landing pages, and responsive Elementor layouts.'),
        ('apex', 'Oracle APEX applications', 'Database-driven forms, reports, dashboards, and search interfaces.'),
        ('frontend', 'Responsive frontend development', 'Accessible interfaces and reusable components for mobile and desktop.'),
    )
    service_cards = ''.join(
        f'<article class="card topic-card" data-reveal><h3>{e(title)}</h3><p>{e(summary)}</p>'
        f'<a class="text-link" href="{skill_url(skill)}">{e("Explore " + title)}{icon("arrow-right")}</a></article>'
        for skill, title, summary in services
    )
    market_cards = ''.join(
        f'<article class="card topic-card" data-reveal><h3>{e(country)}</h3><p>{e(summary)}</p></article>'
        for country, summary in REMOTE_MARKETS
    )
    body = hero + section(f'<div class="card-grid">{service_cards}</div>', 'Remote development services',
                          sid='remote-development')
    body += section(f'<div class="card-grid">{market_cards}</div>', 'Countries I serve remotely',
                    sid='countries', tint=True)
    body += cta_band('Discuss a remote project', 'Share the pages or features you need, your preferred language, and your timeline.')
    data = {
        '@context': 'https://schema.org',
        '@graph': [person_ld(), {
            '@type': 'Service', '@id': SITE + 'remote-services.html#service',
            'name': 'Remote WordPress, frontend and Oracle APEX development',
            'url': SITE + 'remote-services.html',
            'serviceType': ['WordPress development', 'Frontend development', 'Oracle APEX development'],
            'provider': {'@id': SITE + '#shoaib-ahmad'},
            'areaServed': [{'@type': 'Country', 'name': name} for name, _ in REMOTE_MARKETS],
        }],
    }
    return document('remote-services.html', 'Remote WordPress, Frontend & Oracle APEX Developer | Shoaib Ahmad',
                    'Remote WordPress, Elementor, frontend and Oracle APEX development for businesses in the UK, US, UAE, Oman, Saudi Arabia and Bahrain.',
                    body, 'remote-services', ld=data)



def process_steps():
    steps = ''.join(f'<li class="step" data-reveal style="--i:{i}"><span class="icon-tile">{icon(ic)}</span>'
                    f'<p class="step-num">Step {i + 1}</p><h3>{e(t)}</h3><p>{e(d)}</p></li>'
                    for i, (ic, t, d) in enumerate(PROCESS))
    return f'<ol class="steps">{steps}</ol>'


def about_page():
    hero = page_hero('About me',
                     'I’m Shoaib Ahmad, a frontend and WordPress developer in Lahore, Pakistan, with 3+ years of experience '
                     'building responsive websites, dashboards, and web application interfaces.',
                     [('About', '')], 'About',
                     actions=btn('/projects.html', 'View projects') + btn('/contact.html', 'Contact me', 'secondary', 'mail'),
                     extra='<p>I work across frontend development, WordPress, and Oracle APEX, turning requirements into clear, mobile-friendly experiences.</p>',
                     media=f'<div class="hero-media">{portrait(True, "(min-width: 64rem) 24rem, (min-width: 40rem) 20rem, 82vw")}</div>')
    areas = ''
    blurbs = {
        'frontend': ('Responsive pages and reusable components with HTML, CSS, JavaScript, Bootstrap, and Tailwind CSS.', 8),
        'wordpress': ('Business websites built with Elementor and custom CSS, from healthcare to consultancy and bookings.', 4),
        'apex': ('Oracle APEX forms, interactive reports, dashboards, and search screens built on SQL and PL/SQL.', 1),
    }
    for i, (key, (text, n)) in enumerate(blurbs.items()):
        s = SKILLS[key]
        areas += (f'<article class="card area-card" data-reveal style="--i:{i}"><span class="icon-tile">{icon(s["icon"])}</span>'
                  f'<h3>{e(s["page"])}</h3><p>{e(text)}</p>'
                  f'<p class="small">Example: {e(BY_N[n]["title"])}</p>'
                  f'<a class="text-link" href="/project-{n}.html">View project example{icon("arrow-right")}</a></article>')
    principles = [
        ('code', 'Clean, readable code', 'Shared page sections keep WordPress and this portfolio easier to maintain.'),
        ('grid', 'Reusable components', 'Cards and navigation patterns stay consistent across project and skill pages.'),
        ('layout', 'Clear navigation', 'The archive, breadcrumbs, and category links keep the next step obvious.'),
        ('check-circle', 'Responsive by default', 'Narrow layouts use wrapping controls and internal overflow instead of page-wide scrolling.'),
    ]
    approach = '<div class="card-grid card-grid-4">' + ''.join(
        f'<article class="card mini-card" data-reveal style="--i:{i}"><span class="icon-tile">{icon(ic)}</span><h3>{e(t)}</h3><p>{e(d)}</p></article>'
        for i, (ic, t, d) in enumerate(principles)) + '</div>'
    details = ('<dl class="facts facts-grid">'
               f'<div class="card"><dt>{icon("cap")}Education</dt><dd>{e(PERSON["education"][0])}<br>{e(PERSON["education"][1])}</dd></div>'
               f'<div class="card"><dt>{icon("globe")}Languages</dt><dd>{e(PERSON["languages"])}</dd></div>'
               f'<div class="card"><dt>{icon("pin")}Location</dt><dd>{e(PERSON["location"])}</dd></div>'
               f'<div class="card"><dt>{icon("user")}Beyond the code</dt><dd>Web development, user interface design, reading, and continuous learning.</dd></div></dl>')
    body = (hero + section(f'<div class="card-grid">{areas}</div>', 'What I work on', 'Focus areas',
                           'Three areas, one goal: interfaces people can use without thinking twice.')
            + section(approach, 'How I approach projects', 'Approach', tint=True)
            + section(details, 'Background', 'Details')
            + section('<ul class="selected-work-list">' + ''.join(
                f'<li><a href="/project-{n}.html"><span><strong>{e(BY_N[n]["title"])}</strong>'
                f'<small>{e(BY_N[n]["category"])}</small></span>{icon("arrow-right")}</a></li>' for n in FEATURED
            ) + '</ul>', 'Work I’m proud of', 'Projects', link=('All projects', '/projects.html'), tint=True)
            + cta_band())
    return document('about.html', 'About Shoaib Ahmad | Frontend & WordPress Developer',
                    'Shoaib Ahmad is a frontend, WordPress, and Oracle APEX developer in Lahore, Pakistan. '
                    'Learn about his experience, education, and approach to projects.', body, 'about')


def skills_page():
    hero = page_hero('Skills', 'The tools I use to build business websites, database-driven applications, and responsive interfaces. '
                     'Each skill page explains what the technology is for and shows related work.', [('Skills', '')], 'Skills',
                     extra='<ul class="evidence-key" aria-label="Evidence labels">'
                           '<li><span class="badge">Used in portfolio projects</span> Verified in work shown on this site</li>'
                           '<li><span class="badge badge-muted">Listed on CV</span> On my CV; no public project yet</li></ul>')
    groups = ''
    for gi, (name, desc, keys) in enumerate(SKILL_GROUPS):
        cards = ''.join(skill_card(k, i) for i, k in enumerate(keys))
        groups += section(f'<div class="card-grid">{cards}</div>', name, None, desc, tint=gi % 2 == 1)
    other = section(tags(OTHER_TOOLS, 'Other tools') +
                    '<p class="small note-text">These appear on my CV and in the projects above. Skill levels are described through examples rather than percentages or ratings.</p>',
                    'Also in my toolkit', 'Tools', sid='toolkit')
    return document('skills.html', 'Skills | Shoaib Ahmad — WordPress, Oracle APEX, PHP & Frontend',
                    'WordPress, Oracle APEX, frontend development, Tailwind CSS, Bootstrap, PHP, Laravel, Power BI, Python, '
                    'and Django: what each is used for and related projects by Shoaib Ahmad.',
                    hero + groups + other + cta_band(), 'skills')


def lov_demo():
    return ('<div class="demo card" data-lov-demo>'
            '<div class="demo-head"><span class="badge badge-muted">Illustrative example</span>'
            '<p class="small">Sample data from Oracle’s classic EMP and DEPT demo tables, recreated in plain JavaScript. Not a client application.</p></div>'
            '<div class="demo-grid"><div>'
            '<label for="P10_DEPT_ID">Department <span class="small">(Page Item P10_DEPT_ID, LOV)</span></label>'
            '<select id="P10_DEPT_ID"><option value="10">Accounting</option><option value="20" selected>Research</option><option value="30">Sales</option></select>'
            '<p class="small">Session State: <code data-lov-state>P10_DEPT_ID = 20</code></p>'
            '<pre tabindex="0" dir="ltr" lang="en"><code>-- LOV query (display value, return value)\nselect dname d, deptno r\n  from dept\n order by 1\n\n-- Employees report region\nselect ename, job\n  from emp\n where deptno = :P10_DEPT_ID</code></pre>'
            '<p class="small">In APEX, a Dynamic Action on <em>Change</em> of P10_DEPT_ID refreshes the report, with P10_DEPT_ID listed in “Page Items to Submit” so the new value reaches Session State.</p>'
            '</div><div><p class="demo-summary" data-lov-summary aria-live="polite">4 employees in Research</p>'
            '<div class="table-wrap"><table><caption class="sr-only">Employees in the selected department</caption>'
            '<thead><tr><th scope="col">Employee</th><th scope="col">Job</th></tr></thead><tbody data-lov-rows>'
            '<tr><td>JONES</td><td>Manager</td></tr><tr><td>SCOTT</td><td>Analyst</td></tr><tr><td>ADAMS</td><td>Clerk</td></tr><tr><td>FORD</td><td>Analyst</td></tr>'
            '</tbody></table></div></div></div></div>')


def skill_page(key):
    s = SKILLS[key]
    projects = s['projects']
    actions = ''
    if projects and key != 'python':
        related_label = 'See related PHP work' if key == 'laravel' else (
            'See related dashboard work' if key == 'powerbi' else (
                'See related finance tracker' if key == 'python' else 'See related work'
            )
        )
        actions += btn('#related-projects', related_label, 'primary', 'arrow-right')
    actions += btn('/contact.html', 'Discuss a project', 'secondary', 'mail')
    honesty = f'<p class="callout">{icon("check-circle")}<span>{e(s["honesty"])}</span></p>' if s.get('honesty') else ''
    n_proj = len(projects)
    work = ('No public project yet' if not n_proj else
            f'{n_proj} related project{"s" if n_proj != 1 else ""}' + (' (other tools)' if s['evidence'] == 'cv' else ''))
    aside = ('<aside class="card hero-aside" aria-label="Quick facts"><dl>'
             f'<div><dt>Evidence</dt><dd><span class="{"badge badge-muted" if s["evidence"] == "cv" else "badge"}">{e(evidence_label(key))}</span></dd></div>'
             f'<div><dt>Work shown</dt><dd>{e(work)}</dd></div>'
             f'<div><dt>Main tools</dt><dd>{e(", ".join(s["tools"][:4]))}</dd></div>'
             f'<div><dt>Area</dt><dd>{e(s["group"])}</dd></div></dl></aside>')
    hero = page_hero(s['page'], s['lead'], [('Skills', '/skills.html'), (s['title'], '')], s['group'],
                     actions=actions, extra=honesty, icon_name=s['icon'], media=aside)
    demonstrated_title = 'Related work' if s['evidence'] == 'cv' else 'Demonstrated in my work'
    overview = ('<div class="card-grid card-grid-3">'
                f'<article class="card" data-reveal><h3>What it’s used for</h3>{check_list(s["used_for"])}</article>'
                f'<article class="card card-accent" data-reveal style="--i:1"><h3>{demonstrated_title}</h3>{check_list(s["demonstrated"])}</article>'
                f'<article class="card" data-reveal style="--i:2"><h3>What I can build for you</h3>'
                f'<p class="small">Services I offer, separate from the evidence above.</p>{check_list(s["capabilities"])}</article></div>')
    body = hero + section(overview, f'{s["title"]} at a glance', 'Overview', sid='overview')
    if key == 'python' and projects:
        body += section(project_grid(projects), 'Related project', 'Evidence', sid='related-projects', tint=True)
    if s.get('topics'):
        cards = ''.join(f'<article class="card topic-card" data-reveal style="--i:{i % 6}"><h3>{e(t)}</h3><p>{e(d)}</p></article>'
                        for i, (t, d) in enumerate(s['topics']))
        note = f'<p class="callout">{icon("check-circle")}<span>{e(s["topics_note"])}</span></p>' if s.get('topics_note') else ''
        body += section(f'<div class="card-grid">{cards}</div>{note}', s['topics_title'], 'In practice', s.get('topics_intro'),
                        sid='topics', tint=True)
    if s.get('example') == 'apex':
        body += section(lov_demo(), 'Example: filter employees by department', 'Try it',
                        'Selecting a department updates a Page Item, stores it in Session State, and filters the report.', sid='example')
    if s.get('code'):
        caption, code = s['code']
        body += section(f'<figure class="code-figure" data-reveal><figcaption>{e(caption)}</figcaption><pre tabindex="0" dir="ltr" lang="en"><code>{e(code)}</code></pre></figure>',
                        'Example', 'Code', sid='example')
    extra = f'<p class="note-text">{e(s["also"])}</p>' if s.get('also') else ''
    related_skills = ''.join(f'<li><a href="{skill_url(k)}">{e(SKILLS[k]["title"])}</a></li>' for k in s['related'])
    body += section(tags(s['tools'], 'Tools') + extra +
                    f'<p class="small related-label">Related skills</p><ul class="link-chips">{related_skills}</ul>',
                    'Tools and related skills', 'Toolkit', sid='tools')
    if projects:
        title = {'cv': 'Related work in other tools', 'projects': 'Related projects'}.get(s['evidence'], 'Related projects')
        if key == 'laravel':
            title = 'Related PHP work (not Laravel)'
        body += section(project_grid(projects), title, 'Projects', sid='related-projects', tint=True)
    body += cta_band(f'Need help with {s["title"]}?')
    return document(f'skill-{key}.html', f'{s["page"]} | Shoaib Ahmad',
                    f'{s["lead"].split(". ")[0]}. What Shoaib Ahmad builds with {s["title"]}, with practical examples and related projects.',
                    body, 'skill')


def experience_page():
    hero = page_hero('Experience', '3+ years building responsive websites, WordPress sites, and Oracle APEX application screens.',
                     [('Experience', '')], 'Experience',
                     actions=btn('/projects.html', 'See the projects') + btn('/contact.html', 'Contact me', 'secondary', 'mail'))
    role = ('<article class="card role-card" data-reveal><span class="icon-tile icon-tile-lg">' + icon('briefcase') + '</span>'
            '<div><h3>Frontend Developer / Software Engineer</h3>'
            f'<p class="role-meta">{icon("pin")}{e(PERSON["location"])}</p>'
            '<p>Developed responsive web pages, reusable UI components, Oracle APEX dashboards, and WordPress websites using modern frontend technologies.</p></div></article>')
    areas = ''
    for i, a in enumerate(EXPERIENCE_AREAS):
        links = ''.join(f'<li><a href="/project-{n}.html">{e(BY_N[n]["title"])}</a></li>' for n in a['projects'])
        areas += (f'<article class="card exp-card" data-reveal style="--i:{i}"><div class="exp-head"><span class="icon-tile">{icon(a["icon"])}</span>'
                  f'<h3>{e(a["title"])}</h3></div>{check_list(a["points"])}'
                  f'<p class="small related-label">Tools</p>{tags(a["tools"])}'
                  f'<p class="small related-label">Relevant projects</p><ul class="plain-links">{links}</ul>'
                  f'<a class="text-link" href="{skill_url(a["skill"])}">Skill details{icon("arrow-right")}</a></article>')
    counts = ''.join(
        f'<a class="stat card" href="/projects.html?category={e(c.replace(" ", "%20"))}" data-reveal style="--i:{i}"><span class="stat-num">{sum(p["category"] == c for p in PROJECTS)}</span>'
        f'<span class="stat-label">{icon(CATEGORY_ICON[c])}{e(c)}</span></a>' for i, c in enumerate(CATEGORIES))
    edu = (f'<article class="card role-card" data-reveal><span class="icon-tile icon-tile-lg">{icon("cap")}</span>'
           f'<div><h3>{e(PERSON["education"][0])}</h3><p class="role-meta">{e(PERSON["education"][1])}</p></div></article>')
    body = (hero + section(role, 'Current role', 'Role', sid='role')
            + section(f'<div class="card-grid card-grid-3">{areas}</div>', 'Type of work', 'Responsibilities',
                      'What I did, the tools I used, and where to see the results.', sid='work-types', tint=True)
            + section(f'<div class="stats">{counts}</div>', 'Projects by type', 'Portfolio',
                      f'{TOTAL} projects across client websites, business applications, and GitHub work.', sid='by-type',
                      link=('Browse all projects', '/projects.html'))
            + section(edu, 'Education', 'Education', sid='education', tint=True)
            + cta_band())
    return document('experience.html', 'Experience | Shoaib Ahmad — Frontend, WordPress & Oracle APEX',
                    'Shoaib Ahmad’s experience as a frontend developer and software engineer: responsive interfaces, '
                    'WordPress websites, and Oracle APEX dashboards, with tools and related projects.', body, 'experience')


def projects_page():
    hero = page_hero('Projects', 'Browse client websites, business applications, and GitHub projects. Each card shows the layout and technologies used.', [('Projects', '')], 'Portfolio')
    filters = ('<div class="filters" data-filters hidden><p class="filters-label" id="filter-label">'
               + icon('filter') + 'Filter by category</p><div class="filter-buttons" role="group" aria-labelledby="filter-label">'
               + ''.join(f'<button type="button" class="filter-btn" data-filter="{c}" aria-pressed="{"true" if c == "All" else "false"}">'
                         f'{c}<span class="filter-count">{TOTAL if c == "All" else sum(p["category"] == c for p in PROJECTS)}</span></button>'
                         for c in ('All',) + CATEGORIES)
               + f'</div></div><p class="results" data-project-count role="status">Showing {TOTAL} of {TOTAL} projects (all categories)</p>')
    grid = project_grid([p['n'] for p in PROJECTS], filterable=True)
    empty = '<p class="empty" data-filter-empty hidden>No projects in this category.</p>'
    body = hero + section(filters + grid + empty, 'All projects', sid='all-projects') + cta_band()
    return document('projects.html', 'Projects | Shoaib Ahmad — WordPress, Oracle APEX & Frontend Work',
                    f'Explore {TOTAL} projects by Shoaib Ahmad: WordPress websites, Oracle APEX dashboards, '
                    'web applications, and frontend interfaces.', body, 'projects')


def project_page(p):
    hero = page_hero(p['title'], p['summary'], [('Projects', '/projects.html'), (p['title'], '')], p['category'])
    tech = '<dl class="project-stack">' + ''.join(
        f'<div><dt>{e(name)}</dt><dd>{e(description)}</dd></div>' for name, description in p['tech']
    ) + '</dl>'
    body = hero + section(f'<div class="prose">{tech}</div>', 'Technologies used', sid='details')
    prev_n = p['n'] - 1 if p['n'] > 1 else TOTAL
    next_n = p['n'] + 1 if p['n'] < TOTAL else 1
    body += ('<nav class="container pager" aria-label="Project navigation">'
             f'<a class="pager-link" href="/project-{prev_n}.html">{icon("arrow-left")}<span><small>Previous project</small>{e(BY_N[prev_n]["title"])}</span></a>'
             f'<a class="pager-all" href="/projects.html?category={e(p["category"].replace(" ", "%20"))}">Back to archive</a>'
             f'<a class="pager-link pager-next" href="/project-{next_n}.html"><span><small>Next project</small>{e(BY_N[next_n]["title"])}</span>{icon("arrow-right")}</a>'
             '</nav>')
    return document(f'project-{p["n"]}.html', f'{p["title"]} | Shoaib Ahmad', p['summary'], body, 'project')


def contact_page():
    hero = page_hero('Contact me', 'Tell me about your website, WordPress, or Oracle APEX project, or contact me directly by email or phone.',
                     [('Contact', '')], 'Contact')
    topics = ['Website or WordPress', 'Oracle APEX application', 'Frontend or UI work', 'Job opportunity', 'Something else']
    form = (f'<form class="card form" data-draft-form data-address="{PERSON["email"]}" method="post" aria-labelledby="form-title" novalidate>'
            '<h2 id="form-title">Send a message</h2>'
            f'<p class="callout">{icon("mail")}<span><strong>This form opens your email app.</strong> It prepares a draft addressed to me. '
            'Nothing is sent until you press send in your email app.</span></p>'
            '<fieldset disabled><legend class="sr-only">Your message</legend>'
            '<div class="field-row"><div class="field"><label for="name">Your name <span class="req">(required)</span></label>'
            '<input id="name" name="name" autocomplete="name" maxlength="100" required></div>'
            '<div class="field"><label for="email">Email address <span class="req">(required)</span></label>'
            '<input id="email" name="email" type="email" autocomplete="email" maxlength="254" required aria-describedby="email-hint">'
            '<p class="hint" id="email-hint">So I can reply to you.</p></div></div>'
            '<div class="field"><label for="topic">Topic</label><select id="topic" name="topic">'
            + ''.join(f'<option>{e(t)}</option>' for t in topics) + '</select></div>'
            '<div class="field"><label for="message">Project details <span class="req">(required)</span></label>'
            '<textarea id="message" name="message" rows="6" minlength="10" maxlength="3000" required aria-describedby="message-hint"></textarea>'
            '<p class="hint" id="message-hint">What you want to build, your timeline, and any links. At least 10 characters.</p></div>'
            f'<button class="btn btn-primary" type="submit">{icon("send")}Open email draft</button>'
            '<button class="btn btn-secondary" type="button" data-copy-draft hidden>Copy draft</button>'
            '<p class="form-status" data-draft-status role="status" aria-live="polite"></p></fieldset>'
            f'<noscript><p class="callout"><span>The draft form needs JavaScript. Please email <a href="mailto:{PERSON["email"]}">{PERSON["email"]}</a> directly.</span></p></noscript>'
            f'<p class="small">Prefer not to use the form? <a href="mailto:{PERSON["email"]}">Email me directly</a>.</p></form>')
    cards = [
        ('mail', 'Email', PERSON['email'], f'mailto:{PERSON["email"]}', False),
        ('phone', 'Phone', PERSON['phone_display'], PERSON['phone_href'], False),
        ('send', 'WhatsApp', PERSON['phone_display'], WHATSAPP_URL, True),
        ('github', 'GitHub', 'github.com/shoaibdev4', PERSON['github'], True),
        ('linkedin', 'LinkedIn', 'Shoaib Ahmad', PERSON['linkedin'], True),
    ]
    items = ''.join(
        f'<li><a class="card contact-card" href="{e(h)}"' + (' target="_blank" rel="noopener me"' if ext else '') + '>'
        f'<span class="icon-tile">{icon(ic)}</span><span><strong>{e(t)}</strong>{e(v)}</span>'
        + ('<span class="sr-only"> (opens in a new tab)</span>' if ext else '') + '</a></li>' for ic, t, v, h, ext in cards)
    aside = (f'<aside class="contact-aside" aria-labelledby="direct-title"><h2 id="direct-title" class="sub-title">Contact directly</h2>'
             f'<ul class="contact-cards">{items}</ul>'
             f'<div class="card"><h3 class="sub-title">{icon("pin")}Based in {e(PERSON["location"])}</h3>'
             '<p class="small">Helpful to include:</p>'
             + check_list(['What the site or app should do', 'Pages or screens you need', 'Your timeline', 'Links to examples you like'])
             + '</div></aside>')
    body = hero + section(f'<div class="contact-layout">{form}{aside}</div>', None, sid='contact-form')
    return document('contact.html', 'Contact Shoaib Ahmad | WordPress, Frontend & Oracle APEX Developer',
                    'Contact Shoaib Ahmad about a WordPress website, an Oracle APEX application, or frontend work. '
                    'Email, phone, GitHub, and LinkedIn.', body, 'contact')


def not_found_page():
    body = ('<section class="page-hero not-found"><div class="container">'
            '<p class="big-code" aria-hidden="true">404</p><p class="eyebrow">Error 404</p><h1>Page not found</h1>'
            '<p class="lead">The page you’re looking for doesn’t exist or may have moved.</p>'
            f'<div class="actions">{btn("/", "Back to home", "primary", "home")}{btn("/projects.html", "Browse projects", "secondary")}</div>'
            '<ul class="link-chips">'
            + ''.join(f'<li><a href="{h}">{t}</a></li>' for _, t, h in NAV[1:]) + '</ul></div></section>')
    return document('404.html', 'Page not found | Shoaib Ahmad', 'This page could not be found.', body, '404', noindex=True)


# ---------------------------------------------------------------- build
def write(name, text):
    path = DIST / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8', newline='\n')


def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    def exclude_project_images(directory, names):
        if Path(directory) == STATIC / 'img':
            return set(names) - {'shoaib-ahmad-portrait-480.webp', 'shoaib-ahmad-portrait-720.webp'}
        return ()

    shutil.copytree(STATIC, DIST / 'assets', ignore=exclude_project_images)
    # Keep the previous social-preview image URL working for links shared before this redesign.
    shutil.copyfile(STATIC / 'img' / 'shoaib-ahmad-portrait-720.webp', DIST / 'assets' / 'shoaib-ahmad-portrait.webp')
    pages = {'index.html': home(), 'about.html': about_page(), 'skills.html': skills_page(),
             'experience.html': experience_page(), 'projects.html': projects_page(), 'contact.html': contact_page(),
             'remote-services.html': remote_services_page(), '404.html': not_found_page()}
    pages.update({f'project-{p["n"]}.html': project_page(p) for p in PROJECTS})
    pages.update({f'skill-{k}.html': skill_page(k) for k in SKILL_ORDER})
    for name, text in pages.items():
        write(name, text)
    urls = [SITE] + [SITE + n for n in pages if n not in ('index.html', '404.html')]
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n')
    write('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
    write('.nojekyll', '')
    print(f'Built {len(pages)} pages into {DIST}')


if __name__ == '__main__':
    build()
