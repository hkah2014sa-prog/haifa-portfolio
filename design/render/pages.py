"""Turns checked content into HTML pages, once per language."""
import html, json, re, shutil
from . import figures, strings

LOGOS = {'Python': 'python', 'MATLAB': 'matlab', 'Fusion 360': 'fusion360', 'Autodesk Fusion': 'fusion360', 'HTML5': 'html5', 'CSS3': 'css3', 'JavaScript': 'javascript', 'Flask': 'flask', 'Git': 'git', 'GitHub': 'github', 'VS Code': 'vscode', 'Figma': 'figma', 'n8n': 'n8n', 'Canva': 'canva', 'IBM watsonx.ai': 'ibm', 'Microsoft Word': 'word', 'Word': 'word', 'Excel': 'excel', 'PowerPoint': 'powerpoint', 'Google Docs': 'googledocs', 'Google Sheets': 'googlesheets'}
ICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='9' fill='%23070b1f'/%3E%3Cpath d='M10 8v16M22 8v16M10 16h12' stroke='%23a9b4ff' stroke-width='3' fill='none'/%3E%3C/svg%3E"
esc = lambda v: html.escape(str(v), quote=True)


def rich(text):
    """Blank line = new paragraph, "- " = bullet, **bold**, [link](https://...)."""
    def inline(t):
        t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', esc(t))
        return re.sub(r'\[([^\]]+)\]\((https://[^\s)]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)
    out = []
    for part in re.split(r'\n\s*\n', str(text or '').strip()):
        lines = [l.strip() for l in part.split('\n') if l.strip()]
        plain = [l for l in lines if not l.startswith('- ')]
        if plain:
            out.append('<p>' + inline(' '.join(plain)) + '</p>')
        items = [l[2:] for l in lines if l.startswith('- ')]
        if items:
            out.append('<ul class="ticks">' + ''.join('<li>' + inline(i) + '</li>' for i in items) + '</ul>')
    return ''.join(out)


class Site:
    def __init__(self, data, root, out, lang):
        self.d, self.root, self.out, self.lang = data, root, out, lang
        self.ar = lang == 'ar'
        self.up = '../' if self.ar else ''
        self.profile = data['profile']

    # --- small helpers
    def L(self, en, ar):
        return ar if self.ar else en

    def t(self, key):
        return self.L(*strings.T[key])

    def raw(self, holder, key):
        value = holder.get(key)
        return str(value.get(self.lang) or '').strip() if isinstance(value, dict) else ''

    def v(self, holder, key):
        return esc(self.raw(holder, key))

    def media(self, value):
        """Copies a used file into the site. Files nobody uses are never published."""
        rel = str(value).lstrip('/')
        target = self.out / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copyfile(self.root / rel, target)
        return self.up + esc(rel)

    def external(self, url, label, cls):
        return f'<a class="{cls}" href="{esc(url)}" target="_blank" rel="noopener">{label}</a>' if url else ''

    def cv(self, cls):
        return f'<a class="{cls}" href="{self.media((self.ar and self.profile.get("cv_ar")) or self.profile["cv"])}" download data-cv>{self.t("cv")}</a>' if self.profile.get('cv') else ''

    # --- page frame
    def page(self, file, title, description, body, current):
        p, t = self.profile, self.t
        links = [('profile', 'index.html#profile'), ('work', 'index.html#work'), ('agents', 'index.html#agents'), ('leadership', 'leadership.html'), ('certifications', 'index.html#certifications'), ('contact', '#contact')]
        nav = ''.join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if k == current else '', t(k)) for k, h in links) + self.cv('nav-cv').replace(t('cv'), t('cv_short'))
        other = ('../' if self.ar else 'ar/') + file
        en_href, ar_href = (other, file) if self.ar else (file, other)
        on = ' aria-current="true"'
        switch = f'<div class="lang" role="group" aria-label="{t("language")}"><a href="{en_href}" data-lang="en" lang="en"{"" if self.ar else on}>EN</a><a href="{ar_href}" data-lang="ar" lang="ar"{on if self.ar else ""}>العربية</a></div>'
        # applies the saved language before anything is drawn
        redirect = "<script>try{var w=localStorage.getItem('lang');if(w&&w!=='%s')location.replace('%s'+location.hash)}catch(e){}</script>" % (self.lang, other)
        names = p['name']
        person = json.dumps({'@context': 'https://schema.org', '@type': 'Person', 'name': names[self.lang], 'alternateName': names['en' if self.ar else 'ar'], 'description': self.raw(p, 'role'), 'affiliation': {'@type': 'CollegeOrUniversity', 'name': self.raw(p, 'university')}, 'sameAs': [x for x in (p['linkedin'], p.get('github') if p.get('show_github') else '', p.get('credly')) if x]}, ensure_ascii=False).replace('<', '\\u003c')
        share = ''
        if p.get('share_image') and p.get('site_url'):
            self.media(p['share_image'])
            base = p['site_url'].rstrip('/') + '/'
            share = f'\n<meta property="og:url" content="{esc(base)}{"ar/" if self.ar else ""}{"" if file == "index.html" else file}">\n<meta property="og:image" content="{esc(base)}{esc(str(p["share_image"]).lstrip("/"))}">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">'
        github = self.external(p.get('github') if p.get('show_github') else '', 'GitHub', 'btn line')
        phone = f'<li><span>{t("phone")}</span><a href="tel:{esc(str(p["phone"]).replace(" ", ""))}" dir="ltr">{esc(p["phone"])}</a></li>' if p.get('show_phone') and p.get('phone') else ''
        path = self.out / ('ar' if self.ar else '') / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f'''<!doctype html>
<html lang="{self.lang}" dir="{'rtl' if self.ar else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="author" content="{self.v(p, 'name')}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{self.v(p, 'name')}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">{share}
<meta name="theme-color" content="#f0f4fb">
<link rel="alternate" hreflang="{'en' if self.ar else 'ar'}" href="{other}">
<link rel="icon" href="{ICON}">
<link rel="stylesheet" href="{self.up}styles.css">
{redirect}
<script type="application/ld+json">{person}</script>
</head>
<body class="page-{current}">
<div id="air" aria-hidden="true"><i></i><i></i><i></i></div>
<a class="skip" href="#main">{t('skip')}</a>
<header class="top"><div class="wrap"><a class="brand" href="index.html">{self.v(p, 'name')}</a>{switch}<button class="menu" type="button" aria-expanded="false" aria-controls="nav">{t('menu')}</button><nav id="nav" aria-label="{t('main')}">{nav}</nav></div></header>
<main id="main">
{body}
</main>
<footer id="contact" class="dark"><div class="wrap">
<h2>{self.v(p, 'contact_line')}</h2>
<ul class="reach"><li><span>{t('email')}</span><a href="mailto:{esc(p['email'])}" dir="ltr">{esc(p['email'])}</a></li>{phone}</ul>
<div class="actions"><button class="btn solid" id="copy" type="button" data-done="{t('copied')}">{t('copy')}</button>{self.external(p['linkedin'], 'LinkedIn', 'btn line')}{github}{self.external(p.get('credly'), 'Credly', 'btn line')}{self.cv('btn line')}</div>
<div class="foot"><span>{self.v(p, 'location')}</span><span>{self.v(p, 'languages')}</span><a href="#main">{t('top')}</a></div></div></footer>
<script src="{self.up}main.js"></script>{'<script src="../type-ar.js" defer></script>' if self.ar else ''}
</body>
</html>
''', encoding='utf-8')

    # --- certificates
    def cert_rows(self, certs):
        rows = ''
        for c in certs:
            who = ' · '.join(x for x in (self.v(c, 'issuer'), esc(c.get('year') or '')) if x)
            if not c.get('image') and c.get('verify_url'):
                rows += f'<li class="cert" data-cat="{esc(c["category"])}"{" data-best" if c.get("featured") else ""}><a class="open" href="{esc(c["verify_url"])}" target="_blank" rel="noopener"><span class="n"><bdi>{self.v(c, "name")}</bdi></span><span class="who">{who}</span></a></li>'
                continue
            if not c.get('image'):
                rows += f'<li class="cert" data-cat="{esc(c["category"])}"{" data-best" if c.get("featured") else ""}><div class="open flat"><span class="n"><bdi>{self.v(c, "name")}</bdi></span><span class="who">{who}</span></div></li>'
                continue
            rows += f'<li class="cert" data-cat="{esc(c["category"])}"{" data-best" if c.get("featured") else ""}><button type="button" class="open" aria-haspopup="dialog" data-full="{self.media(c["image"])}" data-url="{esc(c.get("verify_url") or "")}" data-note="{self.v(c, "note")}"><span class="n"><bdi>{self.v(c, "name")}</bdi></span><span class="who">{who}</span></button></li>'
        return f'<ul class="certs">{rows}</ul>'

    def viewer(self):
        return f'<dialog id="viewer" aria-labelledby="vt"><form method="dialog"><h3 id="vt"></h3><button class="btn dark-btn">{self.t("close")}</button></form><img alt=""><p id="vn"></p><a id="vu" target="_blank" rel="noopener">{self.t("verify")}</a></dialog>'

    # --- home
    def home(self):
        p, t, v, d = self.profile, self.t, self.v, self.d
        words = v(p, 'name').rsplit(' ', 1)
        name = ' '.join(f'<span>{w}</span>' for w in words)
        def card(x):
            href = x['_slug'] + '.html'
            lead = v(x, 'question') or v(x, 'summary')
            part = next((h for h in x.get('highlights') or [] if (h.get('title') or {}).get('en') == 'My part'), None)
            part = f'<p class="part"><strong>{t("my_part")}</strong> {v(part, "text")}</p>' if part else ''
            if x.get('cover_figure'):
                visual = '<div class="show figure">' + getattr(figures, x['cover_figure'])(self.L) + '</div>'
            else:
                visual = f'<figure class="show{" full" if x.get("cover_full") else ""}"><img src="{self.media(x["cover"])}" alt="{v(x, "cover_alt")}" loading="lazy"></figure>'
            award = f'<p class="award">{v(x, "award")}</p>' if v(x, 'award') else ''
            badge = f'<img class="partner" src="{self.media(x.get("logo_on_dark") or x["logo"])}" alt="">' if x.get('show_logo') and x.get('logo') else ''
            return f'<article class="project{" wide" if x.get("wide") else ""}">{visual}<div class="info">{badge}{award}<p class="tag">{v(x, "context")}</p><h3><a href="{href}">{v(x, "title")}</a></h3><p class="lead-line">{lead}</p>{part}{self.people(x)}<a class="btn dark-btn" href="{href}">{t("read")}</a></div></article>'
        cards = ''.join(card(x) for x in d['projects'] if not x.get('agent'))
        g = d['agents']
        soon = ''.join(f'<li><span class="orbit" aria-hidden="true"><i></i><i></i><i></i></span><h3>{v(i, "title")}</h3><p>{t("soon")}</p></li>' for i in g.get('soon') or [])
        ready = ''.join(card(x) for x in d['projects'] if x.get('agent'))
        agents = f'<section class="dark agents" id="agents"><div class="wrap"><div class="head"><h2>{v(g, "title")}</h2><p>{v(g, "intro")}</p></div><div class="crew">{ready}' + (f'<ul class="soon">{soon}</ul>' if soon else '') + '</div></div></section>'
        tools = ''
        for x in d['skills'].get('tools') or []:
            logo = LOGOS.get(str(x['name']).strip())
            tools += '<li>%s<span dir="ltr">%s</span></li>' % (f'<img src="{self.up}logos/{logo}.svg" alt="" width="44" height="44">' if logo else '', esc(x['name']))
        rows = ''.join(f'<div><h3>{v(g, "title")}</h3><ul>' + ''.join('<li>%s</li>' % v({'i': i}, 'i') for i in g.get('items') or []) + '</ul></div>' for g in d['skills'].get('pillars') or [])
        page = d['leadership_page']
        led = [x for x in d['leadership'] if x['kind'] == 'lead']
        top = next((x for x in led if x.get('results')), None)
        # the path runs in time: oldest first, the initiative with results last
        stops = ''.join(f'<li>{self.mark(x)}<div><span>{v(r, "period")}</span><h3>{v(r, "title")}</h3><p>{v(x, "name")}</p>{self.about(x)}</div></li>' for x in reversed(led) if x is not top for r in x.get('roles') or [])
        if top:
            lines = ''.join(f'<h3>{v(r, "title")}</h3><span>{v(r, "period")}</span>' for r in reversed(top.get('roles') or []))
            stops += f'<li>{self.mark(top)}<div>{lines}<p>{v(top, "name")}</p>{self.about(top)}</div></li>'
        o = d['organizations']
        marks = lambda i: ''.join(f'<img src="{self.media(l["logo"])}" alt="{v(l, "name")}" loading="lazy">' for l in i.get('logos') or [])
        programs = ''.join(f'<li><div class="of-program n{len(i.get("logos") or [])}">{marks(i)}</div><span dir="ltr">{esc(i.get("year") or "")}</span><h3>{v(i, "title")}</h3><p>{v(i, "text")}</p></li>' for i in o.get('programs') or [])
        orgs = f'<section class="light tint" id="programs"><div class="wrap panel"><div class="head"><h2>{v(o, "title")}</h2></div><ol class="told">{programs}</ol></div></section>'
        members = [v(x, 'name') for x in d['leadership'] if x['kind'] == 'member']
        if self.ar:
            members = ' و'.join(members)
        else:
            members = ', '.join(members[:-1]) + (' and ' if members[1:] else '') + ''.join(members[-1:])
        also = f'<p class="also">{t("also")} {members}</p>' if members else ''
        credly = ' ' + self.external(p.get('credly'), t('credly'), 'more') if p.get('credly') else ''
        home_certs = [c for c in d['certificates'] if c['category'] != 'vol']
        best = [c for c in home_certs if c.get('featured')]
        used = [k for k in strings.CATEGORIES if any(c['category'] == k for c in home_certs)]
        tabs = f'<button type="button" data-cat="best" aria-pressed="true">{t("best")}</button>' if best else ''
        tabs += ''.join('<button type="button" data-cat="%s" aria-pressed="%s">%s (%d)</button>' % (k, 'true' if i == 0 and not best else 'false', self.L(*strings.CATEGORIES[k]), sum(c['category'] == k for c in home_certs)) for i, k in enumerate(used))
        # the stretched spelling is only for the eye; search and screen readers get the plain name
        stretched = f'<span class="sr">{v(p, "name")}</span><span aria-hidden="true">{esc(p["name_stretched"])}</span>' if self.ar and p.get('name_stretched') else v(p, 'name')
        about = self.raw(p, 'about').strip().split('\n\n', 1)
        counts = [(len(d['projects']), t('count_projects')), (len(led), t('count_roles')), (len(d['leadership']), t('count_joined'))]
        numbers = ''.join(f'<div><dd>{n}</dd><dt>{label}</dt></div>' for n, label in counts)
        body = f'''<section class="front" id="cover" data-script="{self.up}ribbon.js"><div class="stage" aria-hidden="true"><canvas></canvas></div>
<div class="wrap"><div class="hello"><h1>{stretched}</h1><p class="grad">{v(p, 'major')}</p>
<div class="actions"><a class="btn dark-btn" href="#work">{t('see_work')}</a>{self.cv('btn glass')}</div></div>
<dl class="facts-bar"><div><dt>{t('university')}</dt><dd>{v(p, 'university')}</dd></div><div><dt>{t('focus')}</dt><dd>{v(p, 'focus')}</dd></div><div><dt>{t('graduation')}</dt><dd>{esc(p['graduation'])}</dd></div></dl></div>
<button type="button" class="motion" id="motion" hidden data-play="{t('play')}">{t('pause')}</button></section>

<section class="light" id="profile"><div class="wrap"><div class="bento"><div class="tell"><h2>{v(p, 'about_title')}</h2><div class="big">{rich(about[0])}</div>{rich(about[1]) if about[1:] else ''}</div><dl class="counts">{numbers}</dl></div></div></section>

<section class="light tint" id="work"><div class="wrap"><div class="head"><h2>{t('selected')}</h2></div><div class="works">{cards}</div></div></section>

{agents}

<section class="light path" id="leadership"><div class="wrap panel"><div class="head"><h2>{v(page, 'title')}</h2></div><div class="way"><svg aria-hidden="true"><path/><path/></svg><ol>{stops}</ol></div><div class="after"><a class="btn dark-btn" href="leadership.html">{t('details')}</a>{also}</div></div></section>

{orgs}

<section class="dark scene" id="skills" data-script="{self.up}cloud.js"><div class="stage" aria-hidden="true"><canvas></canvas></div><div class="wrap"><div class="head"><h2>{t('skills_title')}</h2></div><div class="columns">{rows}</div></div><div class="glide kit" aria-label="{t('tools')}" role="group"><ul>{tools}</ul><ul aria-hidden="true">{tools}</ul></div></section>

<section class="light tint" id="certifications"><div class="wrap panel"><div class="head"><h2>{t('certifications')}</h2><p>{t('cert_help')}{credly}</p></div>
<div class="tabs" role="group" aria-label="{t('filter')}">{tabs}</div>{self.cert_rows(home_certs)}{self.viewer()}</div></section>'''
        self.page('index.html', f'{v(p, "name")} | {v(p, "role")}', v(p, 'description'), body, 'home')

    # --- one project
    def section(self, s, i):
        v, kind, items = self.v, s['_block'], s.get('items') or []
        text = rich(self.raw(s, 'body'))
        if kind == 'steps':
            inner = '<ol class="timeline">' + ''.join(f'<li><strong>{v(x, "title")}</strong><p>{v(x, "text")}</p></li>' for x in items) + '</ol>'
        elif kind == 'cards':
            inner = f'<div class="cards n{min(len(items), 4)}">' + ''.join(f'<div><h3>{v(x, "title")}</h3>{rich(self.raw(x, "text"))}</div>' for x in items) + '</div>'
        elif kind == 'facts':
            inner = '<dl class="facts">' + ''.join(f'<div><dt>{v(x, "title")}</dt><dd><bdi>{v(x, "text")}</bdi></dd></div>' for x in items) + '</dl>'
        elif kind == 'bars':
            percent = s.get('unit') == 'percent'
            top = 100 if percent else max(x['value'] for x in items) or 1
            show = lambda n: f'{n:.2f}%' if percent else f'{n:,}'
            mark = f'<u style="inset-inline-start:{s["reference"] / top * 100:.1f}%"></u>' if isinstance(s.get('reference'), (int, float)) else ''
            inner = '<ul class="funnel">' + ''.join(f'<li><div><span>{v(x, "label")}</span><b dir="ltr">{show(x["value"])}</b></div><div class="track"><i style="width:{x["value"] / top * 100:.1f}%"></i>{mark}</div></li>' for x in items) + '</ul>'
        elif kind == 'gallery':
            pick = lambda x, k: (self.ar and x.get(k + '_ar')) or x[k]
            film = lambda x: f'<video src="{self.media(pick(x, "video"))}" poster="{self.media(pick(x, "image"))}" aria-label="{v(x, "alt")}" muted loop playsinline controls preload="metadata"></video>' if x.get('video') else f'<img src="{self.media(x["image"])}" alt="{v(x, "alt")}" loading="lazy">'
            if len(items) > 3 and not any(x.get('video') for x in items):
                # several screens: a grid, and each one opens large
                inner = '<div class="shots">' + ''.join(f'<button type="button" class="open" aria-haspopup="dialog" data-full="{self.media(x["image"])}" data-url="" data-note=""><img src="{self.media(x["image"])}" alt="{v(x, "alt")}" loading="lazy"><span class="n">{v(x, "caption") or v(x, "alt")}</span></button>' for x in items) + '</div>'
            else:
                inner = ''.join(f'<figure class="shot">{film(x)}' + (f'<figcaption>{v(x, "caption")}</figcaption>' if v(x, 'caption') else '') + '</figure>' for x in items)
        elif kind == 'figure':
            inner = getattr(figures, s['figure'])(self.L)
        else:
            inner = ''
        head = v(s, 'heading')
        if s.get('technical'):
            return f'<section id="s{i}"><details class="tech"><summary><h2>{head}</h2><span>{self.t("technical")}</span></summary>{text}{inner}</details></section>'
        return f'<section id="s{i}"><h2>{head}</h2>{text}{inner}</section>'

    def project(self, x):
        v, t = self.v, self.t
        sections = x.get('sections') or []
        logo = f'<img class="hh" src="{self.media(x["logo"])}" alt="">' if x.get('logo') else ''
        lead = v(x, 'subtitle') or v(x, 'question') or v(x, 'summary')
        note = f'<p class="disclaimer">{v(x, "disclaimer")}</p>' if v(x, 'disclaimer') else ''
        links = self.external(x.get('demo'), t('demo'), 'btn solid') + self.external(x.get('repository'), t('code'), 'btn line')
        top = f'<header class="phead" data-script="{self.up}ribbon.js"><div class="stage" aria-hidden="true"><canvas></canvas></div><div class="wrap">{logo}<p class="role">{v(x, "context")}</p>{f'<p class="award">{v(x, "award")}</p>' if v(x, "award") else ""}<h1 class="{"long" if len(self.raw(x, "title")) > 26 else ""}">{v(x, "title")}</h1><p>{lead}</p>{self.people(x)}{f"<div class=actions>{links}</div>" if links else ""}{note}</div></header>'
        glance = '<dl class="glance4">' + ''.join(f'<div><dt>{v(h, "title")}</dt><dd>{v(h, "text")}</dd></div>' for h in x.get('highlights') or []) + '</dl>' if x.get('highlights') else ''
        toc = ''.join(f'<li><a href="#s{i}">{v(s, "heading")}</a></li>' for i, s in enumerate(sections, 1))
        nav = f'<nav class="toc" aria-label="{t("on_page")}"><details open><summary>{t("on_page")}</summary><ol>{toc}</ol></details></nav>'
        # the summary is already under the title when there is no subtitle or question
        intro = f'<div class="prose intro">{rich(self.raw(x, "summary"))}</div>' if not glance and lead != v(x, 'summary') else ''
        shown = {str(i.get('image')) for s in sections if s['_block'] == 'gallery' for i in s.get('items') or []}
        if x.get('cover') and not x.get('cover_home_only') and str(x['cover']) not in shown:
            intro += f'<figure class="shot cover"><img src="{self.media(x["cover"])}" alt="{v(x, "cover_alt")}"></figure>'
        if not sections:
            nav = ''
        rest = self.d['projects'][self.d['projects'].index(x) + 1:]
        following = (rest[0]['_slug'] + '.html', v(rest[0], 'title')) if rest else ('leadership.html', v(self.d['leadership_page'], 'title'))
        back = f'<a class="btn dark-btn" href="index.html#work">{t("all_work")}</a>'
        body = top + f'<div class="sheet light"><div class="wrap">{glance}{intro}<div class="doc{"" if sections else " empty"}">{nav}<article>' + ''.join(self.section(s, i) for i, s in enumerate(sections, 1)) + f'</article></div>{self.viewer().replace("<dialog ", '<dialog class="wide" ', 1) if 'class="shots"' in ''.join(self.section(s, i) for i, s in enumerate(sections, 1)) else ''}{self.onward(*following, back)}</div></div>'
        self.page(x['_slug'] + '.html', f'{v(x, "title")} | {v(self.profile, "name")}', v(x, 'summary'), body, 'work')

    # --- leadership
    def proofs(self, x):
        """Buttons that open the certificates behind a role."""
        found = [c for f in x.get('proof') or [] for c in self.d['certificates'] if c['_file'] == f and c.get('image')]
        return ''.join(f'<button type="button" class="open proof" aria-haspopup="dialog" data-full="{self.media(c["image"])}" data-url="{esc(c.get("verify_url") or "")}" data-note="{self.v(c, "note")}"><bdi class="n">{self.v(c, "name")}</bdi></button>' for c in found)

    def stats(self, x):
        rows = ''.join(f'<div><dt>{self.v(r, "label")}</dt><dd dir="ltr">{esc(r["value"])}</dd></div>' for r in x.get('results') or [])
        return f'<div class="results"><p><strong>{self.v(x, "name")}.</strong> {self.v(x, "results_note")}</p><dl>{rows}</dl></div>' if rows else ''

    def people(self, x):
        rows = ''.join(f'<div><dt>{self.v(w, "role")}</dt><dd>{self.v(w, "name").replace(chr(10), "<br>")}</dd></div>' for w in x.get('people') or [])
        return f'<dl class="people">{rows}</dl>' if rows else ''

    def mark(self, x):
        if x.get('logo'):
            return f'<span class="mark"><img src="{self.media(x["logo"])}" alt="" loading="lazy"></span>'
        return f'<span class="mark letter" aria-hidden="true">{self.v(x, "name")[:1]}</span>'

    def about(self, x):
        return f'<p class="what">{self.v(x, "about")}</p>' if x.get('about') else ''

    def terms(self, x):
        out = ''
        for r in x.get('roles') or []:
            chip = f'<em class="{r["status"]}">{self.t(r["status"])}</em>' if r.get('status') else ''
            out += f'<li><strong>{self.v(r, "title")}</strong><span>{self.v(r, "period")}</span>{chip}</li>'
        return f'<ul class="terms">{out}</ul>' if out else ''

    def leadership(self):
        v, t, page = self.v, self.t, self.d['leadership_page']
        steps = ''.join(f'<li><strong>{v(s, "title")}</strong><p>{v(s, "text")}</p></li>' for s in page.get('steps') or [])
        body = f'<section class="growth panel"><div><h2>{v(page, "growth_title")}</h2>{rich(self.raw(page, "growth"))}</div><ol class="timeline">{steps}</ol></section>'
        for kind in strings.KINDS:
            entries = [x for x in self.d['leadership'] if x['kind'] == kind]
            if not entries:
                continue
            if kind != 'lead':
                rows = ''.join(f'<li>{self.mark(x)}<h3>{v(x, "name")}</h3><p class="of">{v(x, "affiliation")}</p>' + self.about(x) + ''.join(f'<p>{v(r, "title")}</p><span>{v(r, "period")}</span>' for r in x.get('roles') or []) + (f'<p class="proofs">{self.proofs(x)}</p>' if self.proofs(x) else '') + '</li>' for x in entries)
                body += f'<section class="kind of-{kind}"><h2>{t("kind_" + kind)}</h2><ul class="clubs many">{rows}</ul></section>'
                continue
            rows = ''
            for x in entries:
                stats = self.stats(x)
                proof = self.proofs(x)
                rows += f'<article class="exp"><div class="org">{self.mark(x)}<h3>{v(x, "name")}</h3><p>{v(x, "affiliation")}</p></div><div>{self.terms(x)}{self.about(x)}{rich(self.raw(x, "description"))}{f"<p class=proofs>{proof}</p>" if proof else ""}</div>{stats}</article>'
            body += f'<section class="kind of-{kind}"><h2>{t("kind_" + kind)}</h2>{rows}</section>'
        # a certificate that no role refers to is still listed
        used = {f for x in self.d['leadership'] for f in x.get('proof') or []}
        rest = [c for c in self.d['certificates'] if c['category'] == 'vol' and c['_file'] not in used]
        if rest:
            body += f'<section class="kind"><h2>{t("other_certs")}</h2>{self.cert_rows(rest)}</section>'
        body = f'<header class="phead" data-script="{self.up}ribbon.js"><div class="stage" aria-hidden="true"><canvas></canvas></div><div class="wrap"><h1 class="long">{v(page, "title")}</h1><p>{v(page, "intro")}</p></div></header><div class="sheet light"><div class="wrap exps">{body}{self.viewer()}{self.onward("index.html#certifications", t("certifications"))}</div></div>'
        self.page('leadership.html', f'{v(page, "title")} | {v(self.profile, "name")}', v(page, 'intro'), body, 'leadership')

    def onward(self, href, label, back=''):
        """The link at the end of a page that leads to the next part of the story."""
        return f'<nav class="onward" aria-label="{self.t("next")}">{back}<a class="go" href="{href}"><span>{self.t("next")}</span><strong>{label}</strong></a></nav>'


def write(data, root, out):
    shutil.copytree(root / 'design' / 'static', out, dirs_exist_ok=True)
    for lang in ('en', 'ar'):
        site = Site(data, root, out, lang)
        site.home()
        site.leadership()
        for project in data['projects']:
            site.project(project)
