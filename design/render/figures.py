"""Drawn diagrams that a project can use by name."""


def cardio_model(L):
    return '''<div class="map" role="img" aria-label="%s">
<div class="in"><div><strong>%s</strong><span dir="ltr">1D CNN, BiLSTM</span></div><div><strong>%s</strong><span>%s</span></div></div>
<svg viewBox="0 0 200 60" preserveAspectRatio="none" aria-hidden="true"><path d="M50 0C50 35 100 25 100 60M150 0C150 35 100 25 100 60"/></svg>
<div class="fuse"><strong>%s</strong><span>%s</span></div>
<div class="out"><span>%s</span><span>%s</span><span>%s</span></div>
<p class="cap">%s</p></div>''' % (
        L('Planned design: an ECG branch and a clinical branch are fused and classified into Critical, Admitted or Discharged', 'التصميم المقترح: فرع لتخطيط القلب وفرع للبيانات السريرية، يُدمجان ثم تُصنَّف الحالة: حرجة أو تنويم أو خروج'),
        L('12-lead ECG', 'تخطيط القلب (‎12-lead)'), L('Vital signs, age, sex', 'العلامات الحيوية والعمر والجنس'), L('Clinical network', 'شبكة البيانات السريرية'),
        L('Fusion', 'الدمج'), L('late, gated and joint to be compared', 'سنقارن بين Late وGated وJoint'),
        L('Critical', 'حرجة'), L('Admitted', 'تنويم'), L('Discharged', 'خروج'), L('Planned model design', 'تصميم النموذج المقترح'))


def fusion_methods(L):
    ecg, clinical = L('ECG', 'التخطيط'), L('clinical', 'سريري')
    out, comb, gate, cat, clf = L('output', 'ناتج'), L('combine', 'تجميع'), L('gate', 'بوابة'), L('concatenate', 'دمج'), L('classifier', 'Classifier')
    mids = [
        (L('Late fusion', 'Late fusion'), L('Each branch predicts, then the two predictions are combined.', 'كل فرع يعطي نتيجته وحده، ثم تُجمع النتيجتان.'),
         f'<rect x="20" y="62" width="60" height="26" rx="6"/><rect x="120" y="62" width="60" height="26" rx="6"/><path d="M50 40V62M150 40V62M50 88C50 112 100 100 100 122M150 88C150 112 100 100 100 122"/><text x="50" y="79">{out}</text><text x="150" y="79">{out}</text><rect class="f" x="62" y="122" width="76" height="26" rx="6"/><text class="w" x="100" y="139">{comb}</text>'),
        (L('Gated fusion', 'Gated fusion'), L('A gate learns how much weight each source gets.', 'بوابة تتعلم كم تعتمد على كل مصدر.'),
         f'<path d="M50 40C50 70 84 60 84 82M150 40C150 70 116 60 116 82M100 106V122"/><circle class="f" cx="100" cy="88" r="18"/><text class="w" x="100" y="92">{gate}</text><rect x="62" y="122" width="76" height="26" rx="6"/><text x="100" y="139">{clf}</text>'),
        (L('Joint fusion', 'Joint fusion'), L('The two representations are joined and learned together.', 'يُجمع المصدران داخل النموذج، ويتعلم منهما معاً.'),
         f'<path d="M50 40C50 66 100 54 100 78M150 40C150 66 100 54 100 78M100 104V122"/><rect class="f" x="40" y="78" width="120" height="26" rx="6"/><text class="w" x="100" y="95">{cat}</text><rect x="62" y="122" width="76" height="26" rx="6"/><text x="100" y="139">{clf}</text>'),
    ]
    one = lambda name, text, mid: f'<figure class="fx"><svg viewBox="0 0 200 152" role="img" aria-label="{name}: {text}"><rect x="20" y="14" width="60" height="26" rx="6"/><rect x="120" y="14" width="60" height="26" rx="6"/><text x="50" y="31">{ecg}</text><text x="150" y="31">{clinical}</text>{mid}</svg><figcaption><strong>{name}</strong>{text}</figcaption></figure>'
    return '<div class="arch"><div class="fusions">' + ''.join(one(*m) for m in mids) + '</div></div>'


def agent_flow(L):
    out = ''.join('<span>%s</span>' % x for x in (L('Engineer', 'المهندس'), L('Priority', 'الأولوية'), L('Fault type', 'نوع العطل')))
    return '''<div class="map agent" role="img" aria-label="%s">
<div class="say">%s</div>
<svg viewBox="0 0 200 60" preserveAspectRatio="none" aria-hidden="true"><path d="M100 0V60"/></svg>
<div class="fuse"><strong>%s</strong><span>%s</span></div>
<svg viewBox="0 0 200 60" preserveAspectRatio="none" aria-hidden="true"><path d="M100 0C100 35 50 25 50 60M100 0C100 35 150 25 150 60"/></svg>
<div class="in"><div><strong>%s</strong><span>%s</span></div><div><strong>%s</strong><span>%s</span></div></div>
<svg viewBox="0 0 200 60" preserveAspectRatio="none" aria-hidden="true"><path d="M50 0C50 35 100 25 100 60M150 0C150 35 100 25 100 60"/></svg>
<div class="out">%s</div></div>''' % (
        L('A fault report goes to the agent, which reads the device and engineer lists and returns a ticket with the engineer, priority and fault type', 'يصل البلاغ إلى الوكيل، فيقرأ بيانات الأجهزة والمهندسين، ويفتح تذكرة فيها المهندس والأولوية ونوع العطل'),
        L('“The ventilator in ICU bed 4 keeps alarming.”', '«جهاز التنفس في سرير 4 بالعناية يعطي إنذاراً مستمراً»'),
        L('Agent', 'الوكيل'), L('follows written rules', 'يتبع قواعد مكتوبة'), L('Devices', 'الأجهزة'), L('specialty, life-critical', 'التخصص، وارتباطها بحياة المريض'),
        L('Engineers', 'المهندسون'), L('on shift, open tickets', 'المناوبة، والبلاغات المفتوحة'), out)


def art_slices():
    """Slices through a body, as in a scan."""
    rows = ''.join('<ellipse cx="160" cy="%d" rx="%d" ry="%d" style="--i:%d"/>' % (22 + i * 13, w, w // 5, i) for i, w in enumerate((34, 56, 70, 76, 72, 58, 38)))
    return '<svg viewBox="0 0 320 124" aria-hidden="true">%s</svg>' % rows


def art_network():
    layers = [[(60, y) for y in (32, 62, 92)], [(160, y) for y in (18, 48, 78, 108)], [(260, y) for y in (42, 84)]]
    lines = ''.join('<path d="M%d %dL%d %d" style="--i:%d"/>' % (*a, *c, n % 9) for n, (a, c) in enumerate((a, c) for L, R in zip(layers, layers[1:]) for a in L for c in R))
    dots = ''.join('<circle cx="%d" cy="%d" r="6"/>' % p for L in layers for p in L)
    return '<svg viewBox="0 0 320 124" aria-hidden="true">%s%s</svg>' % (lines, dots)


def art_people():
    around = [(70, 34), (52, 88), (130, 108), (196, 108), (268, 88), (250, 34), (160, 16)]
    lines = ''.join('<path d="M160 62L%d %d" style="--i:%d"/>' % (x, y, i) for i, (x, y) in enumerate(around))
    dots = ''.join('<circle cx="%d" cy="%d" r="8"/>' % p for p in around)
    return '<svg viewBox="0 0 320 124" aria-hidden="true">%s%s<circle cx="160" cy="62" r="16"/></svg>' % (lines, dots)
