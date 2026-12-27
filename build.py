#!/usr/bin/env python3
"""Builds the website from content/ into site/.

    python3 build.py            build the site
    python3 build.py --serve    build it and open it on this computer

Nothing in site/ is replaced unless every check passes, so a bad edit can never
overwrite the last good copy. Needs Python 3.9 or later and nothing else.
"""
import html, os, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / 'design' / 'vendor'), str(ROOT / 'design')]
import yaml  # noqa: E402  (bundled in design/vendor)

LANGS = ('en', 'ar')
IMAGE_TYPES = {'.jpg': (b'\xff\xd8',), '.jpeg': (b'\xff\xd8',), '.png': (b'\x89PNG',), '.webp': (b'RIFF',)}
MAX_IMAGE = 3 * 1024 * 1024
BLOCKS = ('text', 'steps', 'cards', 'facts', 'bars', 'gallery', 'figure')
FIGURES = ('cardio_model', 'fusion_methods', 'agent_flow')
RESERVED = ('index', 'leadership')


class Problems(list):
    """Collects every problem, so one run reports all of them."""

    def add(self, file, where, message):
        self.append((file, where, message))


def load(path, problems):
    name = path.relative_to(ROOT).as_posix()
    try:
        data = yaml.safe_load(path.read_text(encoding='utf-8'))
    except (yaml.YAMLError, UnicodeDecodeError) as error:
        mark = getattr(error, 'problem_mark', None)
        problems.add(name, 'line %d' % (mark.line + 1) if mark else '', 'الملف مكتوب بصيغة غلط وما ينقرأ (YAML)')
        return None
    if not isinstance(data, dict):
        problems.add(name, '', 'الملف فاضي أو بصيغة غلط')
        return None
    data['_file'], data['_slug'] = name, path.stem
    return data


class Check:
    """Validation helpers bound to one content file."""

    def __init__(self, entry, problems):
        self.entry, self.file, self.problems = entry, entry['_file'], problems

    def bad(self, where, message):
        self.problems.add(self.file, where, message)

    def both(self, holder, key, where='', required=True):
        """A text that must exist in English and Arabic."""
        label, value = where + key, (holder or {}).get(key)
        value = value if isinstance(value, dict) else {}
        given = {l: str(value.get(l) or '').strip() for l in LANGS}
        if not any(given.values()):
            if required:
                self.bad(label, 'النص ناقص باللغتين')
            return
        for lang, title in (('en', 'الإنجليزي'), ('ar', 'العربي')):
            if not given[lang]:
                self.bad(label, 'النص %s ناقص' % title)
        prose = ('growth', 'intro', 'body', 'summary', 'description', 'about', 'headline', 'goal', 'question', 'disclaimer', 'role')
        if given['ar'] and key in prose and not re.search('[\u0600-\u06ff]', given['ar']):
            self.bad(label, 'خانة العربي ما فيها كلام عربي')

    def media(self, value, where, folder='images', required=True):
        value = str(value or '').strip()
        if not value:
            if required:
                self.bad(where, 'الصورة ناقصة' if folder == 'images' else 'الملف ناقص')
            return
        relative = value.lstrip('/')
        path = ROOT / relative
        if not relative.startswith(folder + '/') or '..' in relative:
            return self.bad(where, 'المسار لازم يبدأ بـ /%s/ : %s' % (folder, value))
        # exact spelling: GitHub treats Photo.jpg and photo.jpg as two files, a Mac does not
        if not path.is_file() or path.name not in os.listdir(path.parent):
            return self.bad(where, 'الملف مو موجود: %s' % value)
        if folder == 'images':
            kind = IMAGE_TYPES.get(path.suffix.lower())
            if not kind:
                return self.bad(where, 'نوع الصورة غير مدعوم، استخدمي jpg أو png أو webp: %s' % value)
            with path.open('rb') as handle:
                if not handle.read(8).startswith(kind):
                    return self.bad(where, 'الصورة تالفة أو امتدادها غلط: %s' % value)
            if path.stat().st_size > MAX_IMAGE:
                self.bad(where, 'الصورة أكبر من 3MB: %s' % value)

    def link(self, value, where, required=False):
        value = str(value or '').strip()
        if not value:
            if required:
                self.bad(where, 'الرابط ناقص')
        elif not re.match(r'https://[^\s/]+\.[^\s]+$', value):
            self.bad(where, 'الرابط لازم يبدأ بـ https:// : %s' % value)


def check_project(p, problems):
    c = Check(p, problems)
    if not re.match(r'^[a-z0-9][a-z0-9-]*$', p['_slug']) or p['_slug'] in RESERVED:
        c.bad('', 'اسم الملف لازم يكون حروف إنجليزية صغيرة وأرقام وشرطات')
    for key in ('title', 'context', 'summary'):
        c.both(p, key)
    for key in ('subtitle', 'question', 'disclaimer', 'award'):
        c.both(p, key, required=False)
    for i, who in enumerate(p.get('people') or [], 1):
        c.both(who, 'role', 'people %d › ' % i)
        c.both(who, 'name', 'people %d › ' % i)
    c.media(p.get('logo'), 'logo', required=False)
    c.media(p.get('cover'), 'cover', required=not p.get('cover_figure'))
    if p.get('cover'):
        c.both(p, 'cover_alt')
    if p.get('cover_figure') and p['cover_figure'] not in FIGURES:
        c.bad('cover_figure', 'الرسم غير معروف: %s' % p['cover_figure'])
    c.link(p.get('repository'), 'repository')
    c.link(p.get('demo'), 'demo')
    for i, item in enumerate(p.get('highlights') or [], 1):
        c.both(item, 'title', 'highlights %d › ' % i)
        c.both(item, 'text', 'highlights %d › ' % i)
    for i, s in enumerate(p.get('sections') or [], 1):
        at = 'sections %d › ' % i
        kind = (s or {}).get('_block')
        if kind not in BLOCKS:
            c.bad(at, 'نوع القسم غير معروف: %s' % kind)
            continue
        c.both(s, 'heading', at)
        c.both(s, 'body', at, required=kind == 'text')
        if kind == 'figure' and s.get('figure') not in FIGURES:
            c.bad(at + 'figure', 'اختاري الرسم')
        if kind in ('steps', 'cards', 'facts', 'bars', 'gallery') and not s.get('items'):
            c.bad(at + 'items', 'القسم فاضي، أضيفي عنصر واحد على الأقل')
        for n, item in enumerate(s.get('items') or [], 1):
            sub = '%sitem %d › ' % (at, n)
            if kind == 'gallery':
                c.media(item.get('image'), sub + 'image')
                c.media(item.get('image_ar'), sub + 'image_ar', required=False)
                for key in ('video', 'video_ar'):
                    film = str(item.get(key) or '').lstrip('/')
                    if film and not (film.startswith('images/') and film.endswith('.mp4') and '..' not in film and (ROOT / film).is_file()):
                        c.bad(sub + key, 'الفيديو لازم يكون ملف mp4 موجود داخل /images/')
                c.both(item, 'alt', sub)
                c.both(item, 'caption', sub, required=False)
            elif kind == 'bars':
                c.both(item, 'label', sub)
                if not isinstance(item.get('value'), (int, float)) or item['value'] < 0:
                    c.bad(sub + 'value', 'القيمة لازم تكون رقم')
            else:
                c.both(item, 'title', sub)
                c.both(item, 'text', sub, required=kind == 'facts')


def check_certificate(x, problems, categories):
    c = Check(x, problems)
    c.both(x, 'name')
    c.both(x, 'issuer')
    c.both(x, 'note', required=False)
    c.media(x.get('image'), 'image', required=False)
    c.link(x.get('verify_url'), 'verify_url')
    if x.get('category') not in categories:
        c.bad('category', 'التصنيف غير معروف: %s' % x.get('category'))


def check_role(x, problems, certificates):
    c = Check(x, problems)
    c.both(x, 'name')
    c.both(x, 'description', required=False)
    c.both(x, 'results_note', required=bool(x.get('results')))
    c.both(x, 'affiliation')
    c.both(x, 'about', required=False)
    c.media(x.get('logo'), 'logo', required=False)
    c.media(x.get('logo_on_dark'), 'logo_on_dark', required=False)
    if x.get('kind') not in ('lead', 'member', 'event'):
        c.bad('kind', 'اختاري النوع: منصب قيادي، عضوية، أو تنظيم وتطوع')
    for i, file in enumerate(x.get('proof') or [], 1):
        if file not in certificates:
            c.bad('proof %d' % i, 'الشهادة محذوفة أو مخفية: %s' % file)
    if not x.get('roles') and not x.get('description'):
        c.bad('roles', 'أضيفي مسمى واحد على الأقل')
    for i, r in enumerate(x.get('roles') or [], 1):
        c.both(r, 'title', 'roles %d › ' % i)
        c.both(r, 'period', 'roles %d › ' % i)
        if r.get('status') not in (None, '', 'current', 'past'):
            c.bad('roles %d › status' % i, 'الحالة لازم تكون حالياً أو سابقاً أو فاضية')
    for i, r in enumerate(x.get('results') or [], 1):
        c.both(r, 'label', 'results %d › ' % i)
        if not str(r.get('value') or '').strip():
            c.bad('results %d › value' % i, 'الرقم ناقص')


def check_leadership_page(x, problems):
    c = Check(x, problems)
    for key in ('title', 'intro', 'growth_title', 'growth'):
        c.both(x, key)
    for i, s in enumerate(x.get('steps') or [], 1):
        c.both(s, 'title', 'steps %d › ' % i)
        c.both(s, 'text', 'steps %d › ' % i)


def check_profile(x, problems):
    c = Check(x, problems)
    for key in ('name', 'role', 'major', 'headline', 'focus', 'about_title', 'about', 'contact_line', 'degree', 'university', 'languages', 'location', 'description'):
        c.both(x, key)
    if not re.match(r'^20\d\d$', str(x.get('graduation') or '')):
        c.bad('graduation', 'السنة لازم تكون 4 أرقام، مثل 2028')
    if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', str(x.get('email') or '')):
        c.bad('email', 'البريد ناقص أو مكتوب غلط')
    if x.get('show_phone') and not re.match(r'^\+?\d[\d ]{7,17}$', str(x.get('phone') or '')):
        c.bad('phone', 'رقم الجوال ناقص أو مكتوب غلط')
    c.link(x.get('linkedin'), 'linkedin', required=True)
    c.link(x.get('github'), 'github')
    c.link(x.get('credly'), 'credly')
    c.media(x.get('cv'), 'cv', folder='files', required=False)
    c.media(x.get('cv_ar'), 'cv_ar', folder='files', required=False)
    c.media(x.get('share_image'), 'share_image', required=False)
    c.link(x.get('site_url'), 'site_url')
    c.media(x.get('university_logo'), 'university_logo', required=False)


def check_organizations(x, problems):
    c = Check(x, problems)
    c.both(x, 'title')
    c.both(x, 'intro')
    for i, o in enumerate(x.get('programs') or [], 1):
        c.both(o, 'title', 'programs %d › ' % i)
        c.both(o, 'text', 'programs %d › ' % i)
        for n, l in enumerate(o.get('logos') or [], 1):
            c.both(l, 'name', 'programs %d › logos %d › ' % (i, n))
            c.media(l.get('logo'), 'programs %d › logos %d › logo' % (i, n))


def check_agents(x, problems):
    c = Check(x, problems)
    c.both(x, 'title')
    c.both(x, 'intro')
    for i, a in enumerate(x.get('soon') or [], 1):
        c.both(a, 'title', 'soon %d › ' % i)


def check_skills(x, problems):
    c = Check(x, problems)
    for i, g in enumerate(x.get('pillars') or [], 1):
        c.both(g, 'title', 'pillars %d › ' % i)
        for n, item in enumerate(g.get('items') or [], 1):
            c.both({'title': item}, 'title', 'pillars %d › item %d › ' % (i, n))
    for i, t in enumerate(x.get('tools') or [], 1):
        if not str(t.get('name') or '').strip():
            c.bad('tools %d' % i, 'اسم الأداة ناقص')


def check_privacy(problems):
    """Files and numbers that must never reach a public repository."""
    for path in ROOT.rglob('*'):
        rel = path.relative_to(ROOT).as_posix()
        if rel.split('/')[0] in ('site', '.git', '.build') or not path.is_file():
            continue
        if path.suffix.lower() in ('.csv', '.tsv', '.parquet', '.dat', '.hea', '.npy', '.h5', '.pkl', '.xlsx'):
            problems.add(rel, '', 'ملف بيانات. ما ينرفع هنا أي ملف بيانات')
        text = rel
        if rel.startswith('content/'):
            text += path.read_text(encoding='utf-8', errors='ignore')
        if re.search(r'(?<![\w.-])[12]\d{9}(?!\d)', re.sub(r'https?://\S+', '', text)) or re.search(r'(?<!\d)[12]\d{9}(?!\d)', path.name):
            problems.add(rel, '', 'فيه رقم يشبه رقم الهوية. احذفيه قبل النشر')


def collect(problems):
    """Reads and checks all content. Hidden entries only need to be readable."""
    from render import strings
    folder = lambda name: [e for e in (load(f, problems) for f in sorted((ROOT / 'content' / name).glob('*.yml'))) if e]
    shown = lambda entries: [e for e in entries if e.get('published') is True]
    order = lambda e: (e.get('order') if isinstance(e.get('order'), int) else 999, e['_slug'])
    data = {
        'profile': load(ROOT / 'content/profile.yml', problems),
        'skills': load(ROOT / 'content/skills.yml', problems),
        'agents': load(ROOT / 'content/agents.yml', problems),
        'organizations': load(ROOT / 'content/organizations.yml', problems),
        'leadership_page': load(ROOT / 'content/leadership-page.yml', problems),
        'projects': sorted(shown(folder('projects')), key=order),
        'certificates': sorted(shown(folder('certificates')), key=order),
        'leadership': sorted(shown(folder('leadership')), key=order),
    }
    for p in data['projects']:
        check_project(p, problems)
    for x in data['certificates']:
        check_certificate(x, problems, strings.CATEGORIES)
    for x in data['leadership']:
        check_role(x, problems, {e['_file'] for e in data['certificates']})
    if data['profile']:
        check_profile(data['profile'], problems)
    if data['agents']:
        check_agents(data['agents'], problems)
    if data['organizations']:
        check_organizations(data['organizations'], problems)
    if data['leadership_page']:
        check_leadership_page(data['leadership_page'], problems)
    if data['skills']:
        check_skills(data['skills'], problems)
    if not data['projects']:
        problems.add('content/projects', '', 'ما فيه أي مشروع ظاهر')
    check_privacy(problems)
    return data


def stamp(out):
    """Browsers keep old copies of files. A mark taken from the content makes them fetch a file again once it changes."""
    import hashlib
    marks = {}

    def mark(path):
        if path not in marks:
            text = path.read_bytes()
            if path.name == 'ribbon.js':
                text += (out / 'glass.webp').read_bytes()
            marks[path] = hashlib.sha256(text).hexdigest()[:10]
        return marks[path]

    files = sorted(out.rglob('*.html'))
    for f in files:
        def add(m):
            goal = (f.parent / m.group(2)).resolve()
            return '%s="%s?v=%s"' % (m.group(1), m.group(2), mark(goal)) if goal.is_file() else m.group(0)
        f.write_text(re.sub(r'\b(href|src|poster|data-full|data-script)="((?!https?:|data:)[^"?#:]+\.(?:css|js|jpg|png|webp|svg|pdf|mp4))"', add, f.read_text(encoding='utf-8')), encoding='utf-8')
    version = hashlib.sha256(b''.join(f.read_bytes() for f in files)).hexdigest()[:12]
    for f in files:
        f.write_text(f.read_text(encoding='utf-8').replace('<html ', '<html data-version="%s" ' % version, 1), encoding='utf-8')
    (out / 'version.txt').write_text(version, encoding='utf-8')


def check_output(out, problems):
    """Every link, image and section in the finished pages has to exist."""
    from html.parser import HTMLParser

    class Page(HTMLParser):
        def __init__(self):
            super().__init__()
            self.links, self.ids = [], set()

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if attrs.get('id'):
                self.ids.add(attrs['id'])
            for key in ('href', 'src', 'poster', 'data-full'):
                if attrs.get(key):
                    self.links.append(attrs[key])

    pages = {}
    for f in out.rglob('*.html'):
        page = Page()
        page.feed(f.read_text(encoding='utf-8'))
        pages[f] = page
    for f, page in pages.items():
        for link in page.links:
            if re.match(r'(https:|mailto:|tel:|data:)', link):
                continue
            target, _, anchor = link.partition('#')
            target = target.partition('?')[0]
            goal = (f.parent / target).resolve() if target else f
            if not goal.is_file():
                problems.add(f.relative_to(out).as_posix(), '', 'رابط مكسور: %s' % link)
            elif anchor and goal in pages and anchor not in pages[goal].ids:
                problems.add(f.relative_to(out).as_posix(), '', 'رابط لقسم غير موجود: %s' % link)
    names = lambda d: {p.name for p in d.glob('*.html')}
    if names(out) != names(out / 'ar'):
        problems.add('site', '', 'صفحات العربي والإنجليزي غير متطابقة')


def report(problems):
    lines = ['%s%s: %s' % (f, ' › ' + w if w else '', m) for f, w, m in problems]
    print('\nالموقع ما انبنى. فيه %d مشكلة لازم تتصلح:\n' % len(problems))
    print('\n'.join('  - ' + l for l in lines))
    print('\nالنسخة السابقة من الموقع ما تغيّرت.\n')
    if os.environ.get('GITHUB_ACTIONS'):
        for f, w, m in problems:
            print('::error file=%s,title=%s::%s' % (f, 'محتوى ناقص', (w + ': ' if w else '') + m))
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a', encoding='utf-8') as out:
            out.write('## الموقع ما تحدّث، والنسخة السابقة لسا شغالة\n\n' + '\n'.join('- ' + l for l in lines) + '\n')


def build():
    problems = Problems()
    data = collect(problems)
    if not problems:
        from render import pages
        temp = ROOT / '.build'
        shutil.rmtree(temp, ignore_errors=True)
        temp.mkdir()
        pages.write(data, ROOT, temp)
        stamp(temp)
        check_output(temp, problems)
        if not problems:
            site = ROOT / 'site'
            shutil.rmtree(site, ignore_errors=True)
            temp.rename(site)
        shutil.rmtree(temp, ignore_errors=True)
    if problems:
        report(problems)
        return 1
    print('تم بناء الموقع: %d مشاريع، %d شهادة، %d خبرة' % (len(data['projects']), len(data['certificates']), len(data['leadership'])))
    return 0


def serve():
    import functools, http.server, webbrowser
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT / 'site'))
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    address = 'http://127.0.0.1:%d/' % server.server_port
    print('الموقع شغال على جهازك: %s\nللإيقاف: Ctrl + C' % address)
    webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    code = build()
    if code == 0 and '--serve' in sys.argv:
        serve()
    sys.exit(code)
