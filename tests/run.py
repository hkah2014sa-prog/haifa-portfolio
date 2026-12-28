#!/usr/bin/env python3
"""Breaks a copy of the site in different ways and checks that the build refuses each one.

    python3 tests/run.py
"""
import re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = 'content/projects/cardiotriage-app.yml'
failed = 0


def edit(file, pattern, new):
    def run(root):
        path = root / file
        text, count = re.subn(pattern, new, path.read_text(encoding='utf-8'), count=1, flags=re.S)
        assert count, 'nothing to change in ' + file
        path.write_text(text, encoding='utf-8')
    return run


def both(*steps):
    return lambda root: [step(root) for step in steps]


def new_project(root):
    (root / 'content/projects/course-project.yml').write_text('''title: {en: Course project, ar: مشروع مقرر}
published: true
order: 9
context: {en: Course work, ar: عمل مقرر}
summary: {en: A short summary., ar: ملخص قصير.}
cover: /images/projects/cardiotriage-pitch.jpg
cover_alt: {en: A screen, ar: شاشة}
''', encoding='utf-8')


NO_ARABIC = edit(APP, r"(summary:\n  en: [^\n]*\n  ar: )[^\n]*", r"\1''")
CASES = [
    ('unchanged content', lambda r: None, True, None),
    ('Arabic text missing', NO_ARABIC, False, 'summary: النص العربي ناقص'),
    ('English text missing', edit(APP, r"(summary:\n  en: )[^\n]*", r"\1''"), False, 'summary: النص الإنجليزي ناقص'),
    ('Arabic missing in a hidden project', both(NO_ARABIC, edit(APP, 'published: true', 'published: false')), True, None),
    ('picture deleted', lambda r: (r / 'images/projects/app-voice.jpg').unlink(), False, 'الملف مو موجود'),
    ('picture name with wrong capital letter', edit(APP, 'cover: /images/projects/cardiotriage-pitch', 'cover: /images/projects/Cardiotriage-pitch'), False, 'الملف مو موجود'),
    ('damaged picture', lambda r: (r / 'images/projects/app-voice.jpg').write_text('x'), False, 'الصورة تالفة'),
    ('picture without a description', edit(APP, r'cover_alt:\n  en: [^\n]*\n  ar: [^\n]*\n', ''), False, 'cover_alt'),
    ('project without a picture', edit(APP, r'cover: [^\n]*\n', ''), False, 'الصورة ناقصة'),
    ('unsafe link', edit('content/profile.yml', 'https://www.linkedin', 'http://www.linkedin'), False, 'https://'),
    ('wrong graduation year', edit('content/profile.yml', "graduation: '2028'", "graduation: '28'"), False, 'graduation'),
    ('unreadable file', lambda r: (r / 'content/skills.yml').write_text('a: [b'), False, 'YAML'),
    ('data file added', lambda r: (r / 'patients.csv').write_text('1'), False, 'ملف بيانات'),
    ('ID number in a text', edit('content/profile.yml', 'Riyadh, Saudi Arabia', 'ID 10' + '0' * 8), False, 'رقم الهوية'),
    ('certificate behind a role is hidden', edit('content/certificates/numu-initiative-28-hours.yml', 'published: true', 'published: false'), False, 'proof'),
    ('role without a type', edit('content/leadership/darb.yml', 'kind: lead\n', ''), False, 'kind'),
    ('role without a period', edit('content/leadership/darb.yml', r'  period:\n    en: [^\n]*\n    ar: [^\n]*\n', ''), False, 'period'),
    ('new project', new_project, True, None),
]
for name, change, should_pass, message in CASES:
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / 'site-copy'
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns('.git', 'site', '__pycache__'))
        (copy / 'site').mkdir()
        (copy / 'site/index.html').write_text('last good copy')
        change(copy)
        run = subprocess.run([sys.executable, 'build.py'], cwd=copy, capture_output=True, text=True, encoding='utf-8')
        kept = (copy / 'site/index.html').read_text(encoding='utf-8') == 'last good copy'
        good = (run.returncode == 0) == should_pass and kept != should_pass and (not message or message in run.stdout)
        failed += not good
        print('%s  %s: %s' % ('PASS' if good else 'FAIL', name, 'built' if run.returncode == 0 else 'refused, last good copy kept'))
        if not good:
            print(run.stdout, run.stderr)
sys.exit(1 if failed else 0)
