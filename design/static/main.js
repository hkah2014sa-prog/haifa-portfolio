(() => {
  // If the browser is showing a saved copy from before the last update, fetch the page again, once
  const root = document.documentElement, here = root.dataset.version, base = document.currentScript.src;
  if (here && location.protocol !== 'file:') fetch(new URL('version.txt', base), { cache: 'no-store' }).then(r => r.ok ? r.text() : here).then(now => {
    now = now.trim(); if (now === here || !/^[0-9a-f]{12}$/.test(now) || sessionStorage.getItem('fresh') === now + location.pathname) return;
    sessionStorage.setItem('fresh', now + location.pathname); return fetch(location.pathname, { cache: 'reload' }).then(() => location.reload());
  }).catch(() => {});

  const $ = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)];
  const menu = $('.menu');
  menu.onclick = () => menu.setAttribute('aria-expanded', menu.getAttribute('aria-expanded') !== 'true');
  all('#nav a').forEach(a => a.addEventListener('click', () => menu.setAttribute('aria-expanded', false)));
  addEventListener('keydown', e => { if (e.key === 'Escape') menu.setAttribute('aria-expanded', false); });
  const top = $('.top'), mark = () => top.classList.toggle('stuck', scrollY > 24);
  addEventListener('scroll', mark, { passive: true }); mark();

  const copy = $('#copy');
  if (copy) copy.onclick = () => {
    const mail = $('.reach a').textContent;
    navigator.clipboard.writeText(mail).then(() => copy.textContent = copy.dataset.done, () => copy.textContent = mail);
  };

  all('.lang a').forEach(a => a.addEventListener('click', e => {
    try { localStorage.setItem('lang', a.dataset.lang); } catch (x) {}
    if (location.hash) { e.preventDefault(); location.href = a.getAttribute('href') + location.hash; }
  }));
  const cats = all('#certifications .tabs button');
  const show = cat => all('.cert').forEach(c => c.hidden = cat === 'best' ? !('best' in c.dataset) : c.dataset.cat !== cat);
  cats.forEach(b => b.onclick = () => {
    cats.forEach(x => x.setAttribute('aria-pressed', x === b));
    show(b.dataset.cat);
  });
  if (cats.length) show(cats[0].dataset.cat);
  const viewer = $('#viewer');
  all('.open[data-full]').forEach(p => p.onclick = () => {
    const img = viewer.querySelector('img'), link = $('#vu'), name = p.querySelector('.n').textContent;
    img.src = p.dataset.full; img.alt = name; $('#vt').textContent = name; $('#vn').textContent = p.dataset.note;
    link.hidden = !p.dataset.url; if (p.dataset.url) link.href = p.dataset.url;
    viewer.showModal();
  });
  if (viewer) viewer.addEventListener('click', e => { if (e.target === viewer) viewer.close(); });

  const toc = $('.toc details');
  if (toc && innerWidth < 900) toc.open = false;
  if (toc) {
    const links = all('.toc a');
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) links.forEach(a => a.classList.toggle('now', a.hash === '#' + e.target.id));
    }), { rootMargin: '-20% 0px -70% 0px' });
    all('.doc article section').forEach(s => io.observe(s));
  }

  // A link to a folded technical section opens it.
  const unfold = () => { const d = location.hash.length > 1 && document.getElementById(location.hash.slice(1))?.querySelector('details'); if (d) d.open = true; };
  addEventListener('hashchange', unfold); unfold();

  // Motion on scroll. Without JavaScript or with reduced motion everything is simply visible.
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const belt = $('.loud'), hold = $('.hold');
  if (hold && !calm) {
    const label = hold.textContent; hold.hidden = false;
    hold.onclick = () => hold.textContent = belt.classList.toggle('held') ? hold.dataset.play : label;
  }
  if (!calm && 'IntersectionObserver' in window) {
    document.documentElement.classList.add('moves');
    const count = el => {
      const end = el.textContent, m = end.match(/[\d,.]+/); if (!m) return;
      const goal = parseFloat(m[0].replace(/,/g, '')), places = (m[0].split('.')[1] || '').length, group = m[0].includes(',');
      let from; el.style.minWidth = el.offsetWidth + 'px';
      const step = now => {
        from = from ?? now; const k = Math.min((now - from) / 2200, 1), n = goal * (1 - Math.pow(1 - k, 4));
        el.textContent = k === 1 ? end : end.replace(m[0], n.toLocaleString('en', { minimumFractionDigits: places, maximumFractionDigits: places, useGrouping: group }));
        if (k < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    };
    // The figures roll into place each time they come into view, and again when pointed at.
    // Every digit is a column that slides, so the browser only moves layers and nothing jumps.
    all('.counts > div, .results dl > div').forEach(box => {
      const el = box.querySelector('dd'), text = el.textContent, reels = []; if (!/\d/.test(text)) return;
      const face = document.createElement('span'); face.className = 'reels'; face.setAttribute('aria-hidden', 'true'); face.dir = 'ltr';
      for (const ch of text) {
        const cell = document.createElement('span'); face.append(cell); if (!/\d/.test(ch)) { cell.textContent = ch; continue; }
        const strip = document.createElement('span'), n = +ch + 10; cell.className = 'reel'; strip.className = 'digit-wheel';
        for (let i = 0; i <= n; i++) { const d = document.createElement('i'); d.textContent = i % 10; strip.append(d); }
        cell.append(strip); reels.push([strip, n]);
      }
      const plain = document.createElement('span'); plain.className = 'sr'; plain.textContent = text; el.replaceChildren(plain, face);
      const order = [...box.parentElement.children].indexOf(box); let last = 0;
      const roll = wait => { const now = performance.now(); if (now - last < 1900) return; last = now;
        reels.forEach(([strip, n], i) => strip.animate([{ transform: 'translate3d(0,0,0)' }, { transform: `translate3d(0,${(-n * 1.2).toFixed(1)}em,0)` }], { duration: 1500 + i * 180, delay: wait, easing: 'cubic-bezier(.22,.9,.24,1)', fill: 'both' })); };
      reels.forEach(([strip, n]) => strip.style.transform = `translate3d(0,${(-n * 1.2).toFixed(1)}em,0)`);
      new IntersectionObserver(([e]) => { if (e.isIntersecting) roll(order * 140); }, { threshold: .9, rootMargin: '-80px 0px -10% 0px' }).observe(box);
      box.addEventListener('pointerenter', () => roll(0));
    });
    const groups = ['.head', '.project', '.soon > li', '.tell', '.counts', '.columns > div', '.kit', '.results', '.clubs > li', '.told > li', '.tabs', '.certs > li', '.growth > div', '.timeline > li', '.kind > h2', '.exp', '.glance4 > div', 'article > section', '.cards > div', '.fx', '.funnel > li', 'footer h2', 'footer .reach > li', 'footer .actions'];
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return;
      io.unobserve(e.target); e.target.classList.add('in-view');
      e.target.matches('.funnel > li') && count(e.target.querySelector('b'));
    }), { threshold: .12, rootMargin: '0px 0px -7% 0px' });
    all(groups.join()).forEach(el => {
      el.classList.add('mv'); el.style.setProperty('--n', Math.min([...el.parentElement.children].indexOf(el), 7)); io.observe(el);
    });
    const hero = $('.hero');
    if (hero) {
      let due = false;
      const drift = () => { due = false; hero.style.setProperty('--y', Math.min(scrollY / hero.offsetHeight, 1).toFixed(3)); };
      addEventListener('scroll', () => { if (!due) { due = true; requestAnimationFrame(drift); } }, { passive: true }); drift();
    }
  }

  // Certificate picture that follows the pointer over the list of names
  const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  if (fine && !calm && $('#certifications .certs')) {
    const peek = document.createElement('img'); peek.className = 'peek'; peek.alt = ''; document.body.append(peek);
    let x = 0, y = 0, cx = 0, cy = 0, on = false;
    const follow = () => { cx += (x - cx) * .14; cy += (y - cy) * .14; peek.style.transform = `translate(${cx}px,${cy}px) translate(-50%,-50%) perspective(900px) rotateY(${(x - cx) * .12}deg) rotateX(${(cy - y) * .12}deg)`; if (on || Math.abs(x - cx) > 1) requestAnimationFrame(follow); };
    all('#certifications .open[data-full]').forEach(o => {
      o.addEventListener('pointerenter', e => { peek.src = o.dataset.full; if (!on) { on = true; cx = x = e.clientX; cy = y = e.clientY - 170; follow(); } peek.classList.add('on'); });
      o.addEventListener('pointerleave', () => { on = false; peek.classList.remove('on'); });
      o.addEventListener('click', () => { on = false; peek.classList.remove('on'); });
    });
    addEventListener('pointermove', e => { x = e.clientX; y = Math.max(e.clientY - 170, 150); }, { passive: true });
  }
  // Cards lean towards the pointer
  if (fine && !calm) all('.show').forEach(c => {
    const big = false;
    c.addEventListener('pointermove', e => { const r = c.getBoundingClientRect(), a = (e.clientX - r.left) / r.width - .5, b = (e.clientY - r.top) / r.height - .5;
      c.style.rotate = `${(-b).toFixed(3)} ${a.toFixed(3)} 0 ${(Math.hypot(a, b) * (big ? 5 : 14)).toFixed(2)}deg`; c.style.setProperty('--gx', (a + .5) * 100 + '%'); c.style.setProperty('--gy', (b + .5) * 100 + '%'); });
    c.addEventListener('pointerleave', () => c.style.rotate = '');
  });

  const clouds = [], gl = () => { try { return !!document.createElement('canvas').getContext('webgl'); } catch (e) { return false; } };
  const lib = src => window.Cloud ? Promise.resolve() : lib.p = lib.p || new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = no; document.body.append(s); });
  const scene = $('.scene'), cover = $('.front, .phead');
  if (scene && gl()) {
    const near = new IntersectionObserver(([e]) => { if (e.isIntersecting) { near.disconnect(); lib(scene.dataset.script).then(() => { scene.classList.add('live'); clouds.push(window.Cloud.mount(scene.querySelector('canvas'), { order: ['surface', 'surface'], still: calm })); }).catch(() => scene.classList.remove('live')); } }, { rootMargin: '900px' });
    near.observe(scene);
  }
  // The glass line on the cover
  if (cover && gl()) {
    const add = src => new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = no; document.body.append(s); });
    cover.dataset.script.split(' ').reduce((p, src) => p.then(() => add(src)), Promise.resolve()).then(() => {
      cover.classList.add('live'); const form = window.Ribbon.mount(cover.querySelector('canvas'), { still: calm || cover.matches('.phead') }); clouds.push(form);
      const place = () => form.go(Math.min(1, scrollY / innerHeight)); addEventListener('scroll', place, { passive: true }); place();
    }).catch(() => cover.classList.remove('live'));
  }

  // The path of roles: a line through every stop, drawn as you scroll
  const way = $('.way');
  if (way) {
    const svg = way.querySelector('svg'), [base, line] = svg.querySelectorAll('path'), stops = [...way.querySelectorAll('li')], ns = 'http://www.w3.org/2000/svg';
    const dots = stops.map(() => svg.appendChild(document.createElementNS(ns, 'circle')));
    let length = 0, ys = [];
    const lay = () => {
      const w = way.clientWidth, h = way.clientHeight, rtl = document.documentElement.dir === 'rtl', phone = innerWidth < 900, flip = rtl ? -1 : 1; svg.setAttribute('viewBox', `0 0 ${w} ${h}`);
      const p = stops.map((s, i) => [phone ? (rtl ? w - 16 : 16) + (i % 2 ? 8 : -8) : w / 2 + (i % 2 ? 1 : -1) * flip * Math.min(120, w * .1), s.offsetTop + s.offsetHeight / 2]);
      const all = [[p[0][0], 0], ...p, ]; const end = p[p.length - 1];
      const d = all.reduce((o, [x, y], i) => { if (!i) return `M${x} ${y}`; const [a, b] = all[i - 1], m = (y - b) * .5; return `${o}C${a} ${b + m} ${x} ${y - m} ${x} ${y}`; }, '');
      base.setAttribute('d', d); line.setAttribute('d', d); length = line.getTotalLength(); ys = p.map(q => q[1]); line.style.strokeDasharray = length; dots.forEach((c, i) => { c.setAttribute('cx', p[i][0]); c.setAttribute('cy', p[i][1]); c.setAttribute('r', 9); }); draw();
    };
    const draw = () => { const r = way.getBoundingClientRect(), k = calm ? 1 : Math.max(0, Math.min(1, (innerHeight * .62 - r.top) / r.height)); line.style.strokeDashoffset = length * (1 - k); dots.forEach((c, i) => { const on = ys[i] <= k * r.height + 4; c.classList.toggle('on', on); stops[i].classList.toggle('on', on); }); };
    addEventListener('scroll', draw, { passive: true }); new ResizeObserver(lay).observe(way); lay();
  }

  // One button on the cover pauses everything that moves by itself
  const b = $('#motion');
  if (b && !calm) {
    const pause = b.textContent; let still = false; b.hidden = false;
    b.onclick = () => { still = !still; clouds.forEach(c => c.hold(still)); document.documentElement.classList.toggle('held', still); b.textContent = still ? b.dataset.play : pause; };
  }

  // Films start by themselves only when they are on screen and the visitor has not asked for less motion
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) all('video[muted]').forEach(f => new IntersectionObserver(([e]) => { if (e.isIntersecting) f.play().catch(() => {}); else f.pause(); }, { threshold: .4 }).observe(f));
})();
