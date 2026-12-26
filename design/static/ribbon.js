// The form on the cover: two glossy ribbons winding around each other. Original work, drawn in plain WebGL.
// The ribbons flow along their own path, lean towards the pointer, and turn a little as the page scrolls.
window.Ribbon = { mount(canvas, { still = false } = {}) {
  const gl = canvas.getContext('webgl', { alpha: true, antialias: true, premultipliedAlpha: true }); if (!gl) throw 0;
  const vs = `attribute vec2 a;uniform mat3 R;uniform vec2 f,off;uniform float t,s;varying vec3 N,P;varying float U;
  vec3 path(float u){float x=(u-.5)*9.4,q=x*1.02+s*3.14159+t*.38,r=1.12+.16*sin(x*.8-t*.3+s);return vec3(x+.22*sin(q*2.),r*cos(q),r*sin(q));}
  vec3 skin(float u,float v){vec3 c=path(u),d=normalize(path(u+.002)-path(u-.002)),e=normalize(vec3(0.,c.yz));e=normalize(e-d*dot(e,d));vec3 b=cross(d,e);
    float k=.42*sin(u*7.+t*.25+s*2.);vec3 e2=e*cos(k)+b*sin(k),b2=b*cos(k)-e*sin(k);float w=.6+.1*sin(u*9.-t*.2+s*3.);
    return c+e2*.2*cos(v)+b2*w*sin(v)*(1.-.12*cos(v)*cos(v));}
  void main(){vec3 p=skin(a.x,a.y);vec3 n=cross(skin(a.x+.0015,a.y)-p,skin(a.x,a.y+.015)-p);N=R*n;P=R*p;U=a.x;float d=9.-P.z;gl_Position=vec4(P.xy*f+off*d,(d-9.)*.15*d,d);}`;
  const fs = `precision highp float;varying vec3 N,P;varying float U;uniform float s,t;
  float box(float x,float a,float b,float e){return smoothstep(a-e,a+e,x)*(1.-smoothstep(b-e,b+e,x));}
  vec3 room(vec3 r){vec3 c=mix(vec3(.05,.08,.72),vec3(.24,.38,1.),smoothstep(-.9,.4,r.y));c=mix(c,vec3(.6,.7,1.),smoothstep(.1,.95,r.y));
    return mix(c,vec3(1.),.9*smoothstep(.3,.72,r.y)*(1.-smoothstep(.72,1.05,r.y))*smoothstep(-1.,-.1,r.x+.2)*(1.-smoothstep(.1,.9,r.x)));}
  void main(){vec3 n=normalize(N),v=normalize(vec3(0.,0.,9.)-P);if(dot(n,v)<0.)n=-n;vec3 r=reflect(-v,n);
    vec3 base=mix(vec3(.07,.13,.95),vec3(.36,.3,1.),s);float d=dot(n,normalize(vec3(-.4,.8,.6)))*.5+.5,fr=pow(1.-max(dot(n,v),0.),3.);
    vec3 c=base*(.22+.95*d*d);vec3 e=room(r);c=mix(c,e,mix(.3,.85,fr));c+=(1.-c)*smoothstep(.55,1.,min(e.r,e.g))*.62;c+=pow(max(dot(r,normalize(vec3(-.35,.75,.6))),0.),90.)*.9;
    c=mix(c,vec3(.86,.88,1.),smoothstep(.5,-1.9,P.z)*.72);float a=smoothstep(.0,.05,U)*smoothstep(1.,.95,U);gl_FragColor=vec4(c*a,a);}`;
  const pr = gl.createProgram();
  for (const [k, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(k); gl.shaderSource(o, src); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); gl.attachShader(pr, o); }
  gl.linkProgram(pr); gl.useProgram(pr);
  const A = 420, B = 48, grid = new Float32Array((A + 1) * (B + 1) * 2), faces = new Uint16Array(A * B * 6); let i = 0;
  for (let a = 0; a <= A; a++) for (let b = 0; b <= B; b++) { grid[i++] = a / A; grid[i++] = b / B * Math.PI * 2; }
  i = 0; for (let a = 0; a < A; a++) for (let b = 0; b < B; b++) { const k = a * (B + 1) + b; faces.set([k, k + 1, k + B + 1, k + 1, k + B + 2, k + B + 1], i); i += 6; }
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, grid, gl.STATIC_DRAW); const at = gl.getAttribLocation(pr, 'a'); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, faces, gl.STATIC_DRAW); gl.enable(gl.DEPTH_TEST);
  const u = {}; ['R', 'f', 'off', 't', 's'].forEach(n => u[n] = gl.getUniformLocation(pr, n));
  let time = still ? 5 : 2, last = 0, held = still, seen = true, x = 0, y = 0, mx = 0, my = 0, turn = 0, goal = 0, w = 0, h = 0;
  const draw = () => {
    if (!w || !h) return; const side = document.documentElement.dir === 'rtl' ? -1 : 1;
    const a = side * .3 + mx * .16, b = .16 + my * .1, c = -side * (1.12 - turn * .45), [ca, sa, cb, sb, cc, sc] = [Math.cos(a), Math.sin(a), Math.cos(b), Math.sin(b), Math.cos(c), Math.sin(c)];
    // turn on itself (z), then sideways (y), then a nod (x)
    const m = [[ca * cc, -ca * sc, sa], [cb * sc + sb * sa * cc, cb * cc - sb * sa * sc, -sb * ca], [sb * sc - cb * sa * cc, sb * cc + cb * sa * sc, cb * ca]];
    gl.uniformMatrix3fv(u.R, false, [0, 1, 2].flatMap(k => [m[0][k], m[1][k], m[2][k]])); const wide = w > 900, z = wide ? 2.6 * Math.min(1, w / h / 1.5) : 3.5; gl.uniform2f(u.f, z * h / w, z); gl.uniform2f(u.off, wide ? side * .72 : side * .1, 0); gl.uniform1f(u.t, time);
    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    for (const s of [0, 1]) { gl.uniform1f(u.s, s); gl.drawElements(gl.TRIANGLES, faces.length, gl.UNSIGNED_SHORT, 0); }
  };
  const size = () => { const r = Math.min(devicePixelRatio || 1, 2); w = canvas.clientWidth; h = canvas.clientHeight; canvas.width = w * r; canvas.height = h * r; gl.viewport(0, 0, canvas.width, canvas.height); draw(); };
  const loop = now => { if (held || !seen) return; time += Math.min((now - last) / 1000, .05); last = now; mx += (x - mx) * .05; my += (y - my) * .05; turn += (goal - turn) * .08; draw(); requestAnimationFrame(loop); };
  const wake = () => { if (!held && seen) { last = performance.now(); requestAnimationFrame(loop); } };
  new ResizeObserver(size).observe(canvas); size();
  new IntersectionObserver(([e]) => { const was = seen; seen = e.isIntersecting; if (seen && !was) wake(); }).observe(canvas);
  if (!still) addEventListener('pointermove', e => { x = e.clientX / innerWidth * 2 - 1; y = e.clientY / innerHeight * 2 - 1; }, { passive: true });
  wake();
  return { hold(v) { if (still) return; held = v; if (!v) wake(); }, go(v) { goal = v; } };
} };
