// The form on the cover: one line of liquid glass in the shape of a heartbeat. Original work, modelled and rendered for this site (glass.webp).
// This script keeps the glass moving: it sways, light runs along it, and it gives way a little under the pointer.
window.Ribbon = { mount(canvas, { still = false } = {}) {
  const own = new URL(document.querySelector('script[src*="ribbon.js"]').src), src = new URL('glass.webp' + own.search, own).href, cover = canvas.closest('.front'), flip = document.documentElement.dir === 'rtl' ? 0 : 1;
  const gl = canvas.getContext('webgl', { alpha: true, premultipliedAlpha: true }); if (!gl) throw 0;
  const vs = 'attribute vec2 a;varying vec2 p;void main(){p=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0.,1.);}';
  const fs = `precision highp float;varying vec2 p;uniform sampler2D g;uniform vec4 crop;uniform vec2 m;uniform float t,flip,k,ratio;
  void main(){vec2 q=vec2(mix(p.x,1.-p.x,flip),p.y),d=(q-m)*vec2(ratio,1.);float near=exp(-dot(d,d)*22.)*k;
    vec2 u=crop.xy+q*crop.zw;float x=u.x*6.2832;
    u.y+=.013*sin(x*.9-t*.55)+.006*sin(x*2.1-t*.8+1.)+near*.022*sin(t*1.3+x);
    u.x+=.007*sin(u.y*8.+t*.45)+.0025*sin(u.y*26.-t*.9+x*2.)-near*d.x*.10;
    if(u.y<0.||u.y>1.)discard;vec4 c=texture2D(g,clamp(u,.001,.999));
    float run=pow(.5+.5*sin(x*.8+u.y*3.-t*.7),6.),deep=c.a-min(c.r,c.g);
    c.rgb+=vec3(.45,.74,1.)*deep*run*.38+c.a*(run*.05+near*.06);gl_FragColor=vec4(min(c.rgb,c.a),c.a);}`;
  const pr = gl.createProgram();
  for (const [kind, text] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(kind); gl.shaderSource(o, text); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); gl.attachShader(pr, o); }
  gl.linkProgram(pr); gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); const at = gl.getAttribLocation(pr, 'a'); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
  const u = {}; ['crop', 'm', 't', 'flip', 'k', 'ratio'].forEach(n => u[n] = gl.getUniformLocation(pr, n));
  let ready = false, held = still, seen = true, time = 0, last = 0, w = 0, h = 0, x = .5, y = .5, mx = .5, my = .5, k = 0, on = 0, turn = 0, goal = 0;
  const draw = () => {
    if (!ready || !w || !h) return;
    // wide cover: the whole line; small screen: only the beat; inner pages: the beat, at its natural size
    const wide = w > 900, part = wide ? 1 : .47, crop = wide && cover ? [0, turn * .10, 1, 1] : [0, wide ? .02 : -.02, part, part * 1.6 * h / w];
    gl.uniform4f(u.crop, ...crop); gl.uniform2f(u.m, flip ? 1 - mx : mx, my); gl.uniform1f(u.t, time); gl.uniform1f(u.flip, flip); gl.uniform1f(u.k, k); gl.uniform1f(u.ratio, w / h);
    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  };
  const size = () => { const r = Math.min(devicePixelRatio || 1, 2); w = canvas.clientWidth; h = canvas.clientHeight; canvas.width = w * r; canvas.height = h * r; gl.viewport(0, 0, canvas.width, canvas.height); draw(); };
  const loop = now => { if (held || !seen) return; time += Math.min((now - last) / 1000, .05); last = now; mx += (x - mx) * .06; my += (y - my) * .06; k += (on - k) * .05; turn += (goal - turn) * .08; draw(); requestAnimationFrame(loop); };
  const wake = () => { if (!held && seen && ready) { last = performance.now(); requestAnimationFrame(loop); } };
  const img = new Image(); img.alt = '';
  img.onload = () => {
    try {
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
      for (const [a, b] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
      ready = true; canvas.classList.add('ready'); draw(); wake();
    } catch (e) { img.className = 'glass'; canvas.replaceWith(img); } // opened straight from a folder: the picture without the motion
  };
  img.src = src;
  new ResizeObserver(size).observe(canvas); size();
  new IntersectionObserver(([e]) => { const was = seen; seen = e.isIntersecting; if (seen && !was) wake(); }).observe(canvas);
  if (!still) { addEventListener('pointermove', e => { const r = canvas.getBoundingClientRect(); x = (e.clientX - r.left) / r.width; y = (e.clientY - r.top) / r.height; on = 1; }, { passive: true }); document.addEventListener('pointerleave', () => on = 0); }
  return { hold(v) { if (still) return; held = v; if (!v) wake(); }, go(v) { goal = v; } };
} };
