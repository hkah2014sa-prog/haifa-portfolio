// The moving surface of light points behind the skills. Plain WebGL, no library.
(() => {
  const TAU = Math.PI * 2, { sin, cos, sqrt, abs, min, max, floor, hypot, pow, PI } = Math;
  let seed = 11; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const swell = (x, z) => .5 * sin(x * .42 + z * .5 + 1) + .26 * sin(x * .23 - z * .8) + .18 * sin(x * .9 + z * .3);

  const shapes = {
    surface: (i, q) => { const row = floor(q[1] * 34), z = 6 - row * .6, x = (q[2] * 2 - 1) * (10 + row * .45), h = swell(x, z), s = max(0, swell(x + .12, z) - h) * 8; return [x, -2.75 + h * .8 + row * .035, z, max(.3, .5 + .7 * min(1, s) - row * .008)]; },
  };
  // tilt, turn at rest, turning speed, sway, size, side shift, lift
  const VIEW = { surface: [.05, 0, 0, .05, 1, 0, .1, 1]}, TURN = [.34, 0, .16, 0, 1, 2.35, 0, .65];

  const mount = (canvas, { order, still = false, grow = false, cycle = 0 } = {}) => {
    const gl = canvas.getContext('webgl', { alpha: true, antialias: false, premultipliedAlpha: true }); if (!gl) throw 0;
    const small = innerWidth < 900, voyage = /surface/.test(order[0]), count = voyage ? (small ? 14000 : 40000) : small ? 5200 : 12000, dpr = min(devicePixelRatio, small ? 1.5 : 2);
    const vs = `attribute vec4 a,b,r;uniform mat3 m;uniform vec3 t;uniform vec2 f;uniform float s,g,time,px,x,sea,spin,lift;varying float v;
      void main(){float o=step(5.,r.w),j=r.w-10.*o,k=smoothstep(0.,1.,clamp((s-.18-j*.13-.13)/.42,0.,1.));vec4 q=mix(a,b,k);
      q.xyz+=r.xyz*sin(k*3.14159)*.75+.014*sin(time*1.2+r.xyz*9.);
      float e=smoothstep(0.,1.,g);float cs=cos(spin*o),sn=sin(spin*o);q.xz=mat2(cs,sn,-sn,cs)*q.xz;float ct=cos(.3*o),st=sin(.3*o);q.yz=mat2(ct,st,-st,ct)*q.yz;q.y+=lift*o;float dim=mix(1.,mix(1.,.1,smoothstep(lift-.2,lift-1.3,q.y))*mix(1.,.35,smoothstep(lift+1.95,lift+2.75,q.y)),o);q.xyz*=1.+o*(e-1.)*.6;q.y+=(1.-o)*sea*(.16*sin(q.x*.55+q.z*.6+time*.55)+.08*sin(q.x*1.1-q.z*.4-time*.4));
      v=q.w*dim*(.35+.65*e)*(1.+.22*sin(time*1.7+j*40.));vec3 p=m*q.xyz+t;gl_Position=vec4(p.xy*f,(p.z+30.)*-.02*p.z-.0,-p.z);gl_Position.z=0.;gl_Position.x+=x*gl_Position.w;gl_PointSize=px*(1.3+2.2*q.w)*(13./-p.z);}`;
    const fs = `precision mediump float;varying float v;void main(){float d=length(gl_PointCoord-.5);if(d>.5)discard;
      vec3 c=v<.5?mix(vec3(.05,.27,.80),vec3(.40,.64,1.),v*2.):mix(vec3(.40,.64,1.),vec3(.96,.985,1.),min((v-.5)*1.6,1.));float o=smoothstep(.5,.05,d)*min(1.,.22+.75*v);gl_FragColor=vec4(c*o,o*.0);}`;
    const pr = gl.createProgram(); for (const [k, x] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(k); gl.shaderSource(o, x); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw gl.getShaderInfoLog(o); gl.attachShader(pr, o); }
    ['a', 'b', 'r'].forEach((n, i) => gl.bindAttribLocation(pr, i, n)); gl.linkProgram(pr); gl.useProgram(pr);
    const U = {}; ['m', 't', 'f', 's', 'g', 'time', 'px', 'x', 'sea', 'spin', 'lift'].forEach(n => U[n] = gl.getUniformLocation(pr, n));
    const buffer = data => { const o = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, o); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); return o; };
    seed = 11; const Q = Array.from({ length: count }, () => [rnd(), rnd(), rnd(), rnd(), rnd(), rnd()]);
    const sets = order.map(n => { const a = new Float32Array(count * 4), f = shapes[n]; for (let i = 0; i < count; i++) a.set(f(i, Q[i]), i * 4); return buffer(a); });
    const jit = new Float32Array(count * 4); for (let i = 0; i < jit.length; i++) jit[i] = rnd() * 2 - 1; const J = buffer(jit);
    [0, 1, 2].forEach(i => gl.enableVertexAttribArray(i)); gl.bindBuffer(gl.ARRAY_BUFFER, J); gl.vertexAttribPointer(2, 4, gl.FLOAT, false, 0, 0);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.clearColor(0, 0, 0, 0);
    let W = 1, H = 1, now = 0, goal = 0, time = 0, last = 0, seen = true, held = false, mx = 0, my = 0, tx = 0, ty = 0, g = grow && !still ? 0 : 1;
    const draw = () => {
      const n = min(order.length - 1, floor(now + 1e-6)), k = min(order.length - 1, n + 1), s = now - n, e = max(0, min(1, (s - .2) / .55)), w = e * e * (3 - 2 * e), A = VIEW[order[n]] || TURN, B = VIEW[order[k]] || TURN, L = i => A[i] + (B[i] - A[i]) * w;
      const wide = W / H > 1.1, rtl = document.documentElement.dir === 'rtl' ? -1 : 1, rx = L(0) + my, ry = time * L(2) + sin(time * .35) * L(3) + mx, z = wide ? L(4) : L(7), F = 1 / Math.tan(.279), [cx, sx, cy, sy] = [cos(rx), sin(rx), cos(ry), sin(ry)];
      gl.uniformMatrix3fv(U.m, false, [cy * z, sx * sy * z, -cx * sy * z, 0, cx * z, sx * z, sy * z, -sx * cy * z, cx * cy * z]);
      gl.uniform3f(U.t, 0, wide || voyage ? L(6) : .85, -13); gl.uniform1f(U.x, wide ? -L(5) / 13 * rtl * -1 * F * H / W : 0); gl.uniform2f(U.f, F * H / W, F);
      gl.uniform1f(U.s, s); gl.uniform1f(U.g, g); gl.uniform1f(U.sea, voyage ? 1 : 0); gl.uniform1f(U.spin, time * .22); gl.uniform1f(U.lift, wide ? .6 : 2.1); gl.uniform1f(U.time, time); gl.uniform1f(U.px, dpr * H / dpr / 900 * (wide ? 1 : 1.25));
      gl.bindBuffer(gl.ARRAY_BUFFER, sets[n]); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, sets[k]); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.POINTS, 0, count);
    };
    const size = () => { const b = canvas.getBoundingClientRect(); if (!b.width) return; canvas.width = b.width * dpr; canvas.height = b.height * dpr; W = b.width; H = b.height; gl.viewport(0, 0, canvas.width, canvas.height); draw(); };
    new ResizeObserver(size).observe(canvas); size();
    addEventListener('pointermove', e => { tx = (e.clientX / innerWidth - .5) * (voyage ? .08 : .5); ty = voyage ? 0 : (e.clientY / innerHeight - .5) * .16; }, { passive: true });
    new IntersectionObserver(([e]) => seen = e.isIntersecting).observe(canvas);
    const loop = t => { requestAnimationFrame(loop); const d = min(t - last, 50) / 1000; last = t; if (!seen || document.hidden) return; const moving = abs(goal - now) > .0005; if (held && !moving) return; if (!held) { time += d; if (cycle && time > (loop.at = loop.at || cycle)) { loop.at = time + cycle; goal = Math.round(goal) + 1; } if (cycle && now > order.length - 1.002) { now = goal = 0; } } g = min(1, g + d / 2); mx += (tx - mx) * .05; my += (ty - my) * .05; now += cycle ? max(0, min(goal - now, d / 2.6)) : (goal - now) * .09; if (cycle) now = min(now, order.length - 1.001); draw(); };
    if (!still) requestAnimationFrame(loop);
    return { go: n => { goal = max(0, min(order.length - 1.0001, n)); if (still) { now = Math.round(goal); if (now > order.length - 1) now = order.length - 1; draw(); } }, hold: v => held = v };
  };
  window.Cloud = { mount };
})();
