import * as THREE from "three";

const W = 1080, H = 1920;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const mix = (a, b, t) => a + (b - a) * t;
const smooth = (x) => { const c = clamp(x); return c * c * (3 - 2 * c); };
const outCubic = (x) => 1 - (1 - clamp(x)) ** 3;
const inCubic = (x) => clamp(x) ** 3;
const seeded = (s) => () => {
  s = (s + 0x6d2b79f5) | 0;
  let t = Math.imul(s ^ (s >>> 15), 1 | s);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const hash = (i, j, k) => { const v = Math.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453; return v - Math.floor(v); };
const vn = (x, y, z) => {
  const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z);
  const f = (q) => q * q * (3 - 2 * q), a = f(x - i), b = f(y - j), c = f(z - k);
  const l = (dj, dk) => mix(hash(i, j + dj, k + dk), hash(i + 1, j + dj, k + dk), a);
  return mix(mix(l(0, 0), l(1, 0), b), mix(l(0, 1), l(1, 1), b), c);
};
const fbm = (x, y, z, n = 5) => { let s = 0, a = 0.5, t = 0; for (let i = 0; i < n; i++) { s += a * vn(x, y, z); t += a; x = x * 2.03 + 17; y = y * 2.03 + 31; z = z * 2.03 + 7; a *= 0.5; } return s / t; };
const C = (h) => new THREE.Color(h);

function grid(nu, nv, f) {
  const p = new Float32Array((nu + 1) * (nv + 1) * 3), uv = new Float32Array((nu + 1) * (nv + 1) * 2), ix = [];
  for (let a = 0, q = 0; a <= nu; a++) for (let b = 0; b <= nv; b++, q++) {
    p.set(f(a / nu, b / nv), q * 3);
    uv.set([a / nu, b / nv], q * 2);
    if (a < nu && b < nv) { const m = q + nv + 1; ix.push(q, m, q + 1, m, m + 1, q + 1); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(p, 3));
  g.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  g.setIndex(ix);
  g.computeVertexNormals();
  return g;
}
function paint(g, fn) {
  const p = g.attributes.position, uv = g.attributes.uv, c = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) fn(p.getX(i), p.getY(i), p.getZ(i), uv ? uv.getX(i) : 0, uv ? uv.getY(i) : 0, g.attributes.normal ? g.attributes.normal.getY(i) : 0).toArray(c, i * 3);
  g.setAttribute("color", new THREE.BufferAttribute(c, 3));
  return g;
}
const std = (color, rough = 0.6, metal = 0, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal, ...extra });
const put = (parent, geo, mat, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  m.rotation.set(rx, ry, rz);
  parent.add(m);
  return m;
};

const NOISE = `float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.,1.)),f.x),f.y);}`;

function water() {
  const u = { s: { value: 0 }, rays: { value: 1 }, scroll: { value: 0 }, top: { value: new THREE.Vector3() }, bot: { value: new THREE.Vector3() } };
  const sc = new THREE.Scene();
  sc.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
    uniforms: u, depthTest: false, depthWrite: false,
    vertexShader: "varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }",
    fragmentShader: `varying vec2 v; uniform float s,rays,scroll; uniform vec3 top,bot; ${NOISE}
    void main(){ vec2 p=(v-vec2(.42,1.1))*vec2(1.,1.78); float a=atan(p.x,-p.y), r=length(p);
      float n=n2(vec2(a*9.+s*.16,s*.18))*.6+n2(vec2(a*24.-s*.13,s*.25+9.))*.4;
      vec3 c=mix(bot,top,smoothstep(0.,1.,v.y));
      c+=vec3(.55,.92,1.)*rays*pow(n,2.4)*exp(-r*1.25)*1.5+vec3(.75,.97,1.)*rays*exp(-r*4.6)*.95;
      float f=n2(v*vec2(3.,5.)+vec2(s*.05,-scroll*.35))*.6+n2(v*vec2(7.,11.)+vec2(-s*.04,-scroll*.7))*.4;
      c*=.78+.44*f; c+=(h(gl_FragCoord.xy+s)-.5)/200.; gl_FragColor=vec4(c,1.); }`,
  })));
  return { sc, u };
}

function snow(n, seed) {
  const r = seeded(seed), p = new Float32Array(n * 3), z = new Float32Array(n);
  for (let i = 0; i < n; i++) { p.set([(r() * 2 - 1) * 4, r() * 16 - 8, r() * 14 - 7], i * 3); z[i] = 0.012 + r() ** 4 * 0.05; }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(p, 3));
  g.setAttribute("size", new THREE.BufferAttribute(z, 1));
  const u = { s: { value: 0 }, scroll: { value: 0 }, glow: { value: 0.5 } };
  const m = new THREE.Points(g, new THREE.ShaderMaterial({
    uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `attribute float size; uniform float s,scroll; varying float a; void main(){ vec3 q=position; q.y=mod(q.y+scroll+8.,16.)-8.; q.x+=sin(s*.5+position.z*9.)*.12;
      vec4 e=modelViewMatrix*vec4(q,1.); a=smoothstep(2.,5.,-e.z)*smoothstep(18.,9.,-e.z); gl_PointSize=clamp(size*3045./max(-e.z,.1),1.5,26.); gl_Position=projectionMatrix*e; }`,
    fragmentShader: "varying float a; uniform float glow; void main(){ vec2 q=gl_PointCoord-.5; float k=exp(-dot(q,q)*16.)-.018; if(k<=0.)discard; gl_FragColor=vec4(vec3(.7,.88,1.)*k*a*glow,1.); }",
  }));
  m.frustumCulled = false;
  return { obj: m, u };
}

function beam(len, rad, color, power) {
  const g = new THREE.ConeGeometry(rad, len, 64, 1, true);
  g.translate(0, -len / 2, 0);
  g.rotateZ(Math.PI / 2);
  return new THREE.Mesh(g, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    uniforms: { c: { value: C(color) }, k: { value: power } },
    vertexShader: "varying vec2 v; varying vec3 n,p; void main(){ v=uv; n=normalize(normalMatrix*normal); vec4 e=modelViewMatrix*vec4(position,1.); p=e.xyz; gl_Position=projectionMatrix*e; }",
    fragmentShader: "varying vec2 v; varying vec3 n,p; uniform vec3 c; uniform float k; void main(){ float f=pow(abs(dot(normalize(n),normalize(p))),1.6); gl_FragColor=vec4(c*k*f*pow(v.y,1.7),1.); }",
  }));
}

function submarine() {
  const g = new THREE.Group();
  const yel = std(0xf5b012, 0.36, 0.15), dark = std(0x1b2129, 0.5, 0.5), steel = std(0x8d99a6, 0.35, 0.8);
  put(g, new THREE.CapsuleGeometry(0.52, 1.0, 24, 48), yel, -0.15, 0, 0, 0, 0, Math.PI / 2);
  put(g, new THREE.TorusGeometry(0.5, 0.065, 16, 64), dark, 0.42, 0, 0, 0, Math.PI / 2);
  put(g, new THREE.SphereGeometry(0.33, 32, 24), std(0xffc772, 0.8, 0, { emissive: C(0xff9c3a), emissiveIntensity: 0.9 }), 0.38, -0.05, 0);
  put(g, new THREE.SphereGeometry(0.49, 48, 32), std(0xaee8ff, 0.06, 0.1, { transparent: true, opacity: 0.32 }), 0.46, 0, 0);
  put(g, new THREE.CylinderGeometry(0.2, 0.25, 0.26, 32), yel, -0.2, 0.58, 0);
  put(g, new THREE.CylinderGeometry(0.22, 0.22, 0.05, 32), dark, -0.2, 0.72, 0);
  put(g, new THREE.CylinderGeometry(0.018, 0.018, 0.4, 8), steel, -0.34, 0.9, 0);
  for (const s of [-1, 1]) {
    put(g, new THREE.CapsuleGeometry(0.06, 1.25, 8, 16), dark, -0.08, -0.68, s * 0.36, 0, 0, Math.PI / 2);
    for (const x of [-0.45, 0.25]) put(g, new THREE.CylinderGeometry(0.03, 0.03, 0.3, 8), steel, x, -0.54, s * 0.34, s * 0.12);
    put(g, new THREE.TorusGeometry(0.17, 0.045, 12, 32), dark, -0.72, 0.05, s * 0.62, 0, Math.PI / 2);
    put(g, new THREE.CylinderGeometry(0.06, 0.06, 0.2, 16), steel, -0.72, 0.05, s * 0.62, 0, 0, Math.PI / 2);
    put(g, new THREE.BoxGeometry(0.1, 0.05, 0.25), dark, -0.72, 0.05, s * 0.5);
    put(g, new THREE.CylinderGeometry(0.085, 0.07, 0.12, 24), dark, 0.56, -0.5, s * 0.24, 0, 0, Math.PI / 2);
    put(g, new THREE.SphereGeometry(0.075, 24, 16), new THREE.MeshBasicMaterial({ color: 0xfffbe8 }), 0.62, -0.5, s * 0.24);
    for (const x of [-0.5, -0.12]) put(g, new THREE.TorusGeometry(0.1, 0.022, 10, 32), dark, x, 0.08, s * 0.51);
  }
  put(g, new THREE.BoxGeometry(0.4, 0.42, 0.05), yel, -0.92, 0.3, 0, 0, 0, 0.3);
  const rotor = new THREE.Group();
  rotor.position.set(-1.24, 0, 0);
  for (let i = 0; i < 4; i++) put(rotor, new THREE.BoxGeometry(0.03, 0.5, 0.1), steel, 0, 0, 0, (i * Math.PI) / 4, 0.3);
  g.add(rotor);
  put(g, new THREE.TorusGeometry(0.3, 0.04, 12, 40), dark, -1.24, 0, 0, 0, Math.PI / 2);
  const lamp = new THREE.Group();
  for (const s of [-1, 1]) { const b = beam(4.2, 0.95, 0xcfeaff, 0.34); b.position.set(0.66, -0.5, s * 0.24); b.rotation.z = -0.2; lamp.add(b); }
  g.add(lamp);
  return { obj: g, lamp, update: (s) => { rotor.rotation.x = s * 9; } };
}

function fish() {
  const n = 46, r = seeded(3), g = grid(16, 12, (a, b) => { const w = Math.sin(Math.PI * Math.min(1, a * 1.02)) ** 0.8 * 0.13 + (a > 0.86 ? (a - 0.86) * 0.95 : 0), t = b * 6.2832; return [0.5 - a, Math.cos(t) * w, Math.sin(t) * w * (a > 0.86 ? 0.15 : 0.42)]; });
  const m = new THREE.InstancedMesh(g, std(0x9fd4e6, 0.35, 0.45, { side: THREE.DoubleSide }), n), o = new THREE.Object3D();
  const q = Array.from({ length: n }, () => [r() * 3.4 - 1.7, r() * 1.9 - 0.95, r() * 3 - 3.4, 0.2 + r() * 0.16, r() * 6]);
  m.frustumCulled = false;
  return { obj: m, update: (s) => {
    q.forEach(([x, y, z, k, f], i) => {
      o.position.set(((x + s * 0.42 + 2.6) % 5.2) - 2.6, y + Math.sin(s * 1.1 + f) * 0.07, z);
      o.rotation.set(0, Math.sin(s * 9 + f) * 0.22, Math.sin(s * 1.1 + f) * 0.1);
      o.scale.setScalar(k);
      o.updateMatrix();
      m.setMatrixAt(i, o.matrix);
    });
    m.instanceMatrix.needsUpdate = true;
  } };
}

function diver() {
  const root = new THREE.Group(), g = new THREE.Group();
  const suit = std(0x26303b, 0.75), teal = std(0x10b8ae, 0.5), tank = std(0xe9edf0, 0.3, 0.5), skin = std(0xc98f68, 0.7), fin = std(0xffb11f, 0.45);
  const lay = Math.PI / 2;
  put(g, new THREE.CapsuleGeometry(0.2, 0.5, 16, 32), suit, 0.3, 0, 0, 0, 0, lay);
  put(g, new THREE.CapsuleGeometry(0.205, 0.2, 16, 32), teal, 0.36, 0, 0, 0, 0, lay);
  put(g, new THREE.SphereGeometry(0.165, 32, 24), suit, 0.86, 0.03, 0);
  put(g, new THREE.SphereGeometry(0.12, 24, 16), skin, 0.93, 0, 0);
  put(g, new THREE.BoxGeometry(0.09, 0.12, 0.22), std(0x7fe6ff, 0.08, 0.2, { emissive: C(0x1c8fb0), emissiveIntensity: 0.5 }), 1.0, 0.05, 0);
  put(g, new THREE.BoxGeometry(0.08, 0.07, 0.1), std(0x11151a, 0.5), 1.04, -0.07, 0);
  for (const s of [-1, 1]) {
    put(g, new THREE.CapsuleGeometry(0.1, 0.52, 12, 24), tank, 0.28, 0.27, s * 0.115, 0, 0, lay);
    put(g, new THREE.CylinderGeometry(0.035, 0.035, 0.12, 12), std(0x222222, 0.4, 0.7), 0.68, 0.27, s * 0.115, 0, 0, lay);
    const arm = put(g, new THREE.CapsuleGeometry(0.066, 0.62, 10, 20), suit, 0.9, -0.2, s * 0.2, 0, 0, lay - 0.28);
    arm.name = "arm";
    put(g, new THREE.SphereGeometry(0.075, 16, 12), std(0x15191e, 0.6), 1.25, -0.31, s * 0.18);
  }
  const hose = new THREE.CatmullRomCurve3([new THREE.Vector3(0.72, 0.27, 0.1), new THREE.Vector3(0.95, 0.24, 0.28), new THREE.Vector3(1.06, 0, 0.2), new THREE.Vector3(1.05, -0.07, 0.05)]);
  put(g, new THREE.TubeGeometry(hose, 24, 0.022, 8), std(0x0d0f12, 0.5));
  put(g, new THREE.CylinderGeometry(0.05, 0.04, 0.24, 16), std(0x333b44, 0.3, 0.8), 1.36, -0.32, 0.18, 0, 0, lay);
  const light = beam(3, 0.8, 0xfff0c8, 0.5);
  light.position.set(1.46, -0.32, 0.18);
  g.add(light);
  const legs = [-1, 1].map((s) => {
    const hip = new THREE.Group(), knee = new THREE.Group();
    hip.position.set(-0.1, -0.02, s * 0.11);
    put(hip, new THREE.CapsuleGeometry(0.1, 0.36, 10, 20), suit, -0.24, 0, 0, 0, 0, lay);
    knee.position.set(-0.5, 0, 0);
    put(knee, new THREE.CapsuleGeometry(0.078, 0.36, 10, 20), suit, -0.22, 0, 0, 0, 0, lay);
    const sh = new THREE.Shape([[0, -0.06], [-0.55, -0.15], [-0.6, 0], [-0.55, 0.15], [0, 0.06]].map(([x, y]) => new THREE.Vector2(x, y)));
    put(knee, new THREE.ExtrudeGeometry(sh, { depth: 0.022, bevelEnabled: false }), fin, -0.44, 0, 0, lay);
    hip.add(knee);
    g.add(hip);
    return { hip, knee, s };
  });
  g.rotation.set(0, 0.42, -0.6);
  g.position.set(-0.05, -0.2, 0);
  root.add(g);
  const rope = std(0xf2efe6, 0.8);
  put(root, new THREE.CylinderGeometry(0.014, 0.014, 30, 8), rope, 1.32, 0, -0.6);
  for (let i = -12; i < 12; i++) put(root, new THREE.BoxGeometry(0.16, 0.09, 0.02), std(i % 2 ? 0xff5a36 : 0xffffff, 0.6), 1.41, i * 1.1, -0.6);
  return { obj: root, update: (s) => {
    legs.forEach(({ hip, knee, s: k }) => { hip.rotation.z = Math.sin(s * 4.4) * 0.3 * k; knee.rotation.z = 0.12 + Math.sin(s * 4.4 - 0.9) * 0.24 * k; });
    g.position.y = -0.2 + Math.sin(s * 1.6) * 0.05;
  } };
}

function jellies() {
  const root = new THREE.Group(), r = seeded(12), all = [];
  const V = `varying vec3 n,p; varying float f; uniform float s,ph,amp; void main(){ vec3 q=position; f=clamp(-q.y/1.9,0.,1.); q.x+=sin(q.y*3.2+s*2.2+ph)*.13*amp*f*2.; q.z+=cos(q.y*2.6+s*1.8+ph)*.1*amp*f*2.;
    n=normalize(normalMatrix*normal); vec4 e=modelViewMatrix*vec4(q,1.); p=e.xyz; gl_Position=projectionMatrix*e; }`;
  const make = (x, y, z, k, color) => {
    const g = new THREE.Group(), u = { s: { value: 0 }, ph: { value: r() * 6 }, amp: { value: 0 }, c: { value: C(color) } }, ut = { s: u.s, ph: u.ph, c: u.c, amp: { value: 1 } };
    const m = (uni, frag) => new THREE.ShaderMaterial({ uniforms: uni, vertexShader: V, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fragmentShader: `varying vec3 n,p; varying float f; uniform vec3 c; void main(){ float e=1.-abs(dot(normalize(n),normalize(p))); ${frag} }` });
    const bell = [];
    for (let i = 0; i <= 26; i++) { const a = (i / 26) * 1.72; bell.push(new THREE.Vector2(Math.sin(a) * 0.5 + 0.0001, Math.cos(a) * 0.44)); }
    const top = put(g, new THREE.LatheGeometry(bell, 56), m(u, "gl_FragColor=vec4(c*(.1+pow(e,2.2)*1.35),1.);"));
    put(g, new THREE.SphereGeometry(0.2, 24, 16), m(u, "gl_FragColor=vec4(mix(c,vec3(1.),.4)*(1.-e)*.75,1.);"), 0, 0.12, 0);
    for (let i = 0; i < 18; i++) {
      const a = (i / 18) * 6.2832, l = 1.1 + r() * 0.8, t = new THREE.CylinderGeometry(0.007, 0.004, l, 5, 26);
      t.translate(Math.cos(a) * 0.44, -l / 2 - 0.02, Math.sin(a) * 0.44);
      put(g, t, m(ut, "gl_FragColor=vec4(c*(1.-f)*.95,1.);"));
    }
    for (let i = 0; i < 4; i++) {
      const a = i * 1.57 + 0.5, t = new THREE.CylinderGeometry(0.05, 0.01, 1.25, 8, 26);
      t.translate(Math.cos(a) * 0.1, -0.62, Math.sin(a) * 0.1);
      put(g, t, m(ut, "gl_FragColor=vec4(mix(c,vec3(1.),.25)*(1.-f)*(.15+e*.5),1.);"));
    }
    g.position.set(x, y, z);
    root.add(g);
    all.push({ g, top, u, y, k });
  };
  make(-0.62, -0.05, 0.4, 1.0, 0x35c8ff);
  make(1.0, -0.55, -1.2, 0.8, 0xff5fc4);
  make(0.35, 1.3, -3.5, 0.75, 0x8f7bff);
  make(-1.7, 1.2, -4.5, 0.8, 0x45ffc8);
  make(1.7, -2.2, -3, 0.9, 0x3aa0ff);
  return { obj: root, update: (s) => all.forEach(({ g, u, y, k }) => {
    const b = Math.sin(s * 2.6 + u.ph.value);
    u.s.value = s;
    g.scale.set(k * (1 + b * 0.09), k * (1 - b * 0.08), k * (1 + b * 0.09));
    g.position.y = y + Math.sin(s * 1.3 + u.ph.value) * 0.09;
  }) };
}

function whale() {
  const g = new THREE.Group(), u = { value: 0 };
  const swim = (m) => { m.onBeforeCompile = (sh) => { sh.uniforms.sw = u; sh.vertexShader = `uniform float sw;\n${sh.vertexShader}`.replace("#include <begin_vertex>", "#include <begin_vertex>\n float q=clamp((1.55-position.x)/3.1,0.,1.); transformed.y+=sin(sw*2.3-q*3.2)*.2*q*q;"); }; return m; };
  const prof = [[0, 0.01], [0.015, 0.055], [0.05, 0.095], [0.1, 0.155], [0.18, 0.245], [0.34, 0.335], [0.52, 0.325], [0.68, 0.235], [0.82, 0.125], [0.92, 0.065], [1, 0.03]];
  const rad = (q) => { for (let i = 1; i < prof.length; i++) if (q <= prof[i][0]) { const a = prof[i - 1], b = prof[i], z = prof[Math.max(0, i - 2)], y = prof[Math.min(prof.length - 1, i + 1)], h = b[0] - a[0], t = (q - a[0]) / h; const ma = ((b[1] - z[1]) / (b[0] - z[0] || 1)) * h, mb = ((y[1] - a[1]) / (y[0] - a[0] || 1)) * h; return Math.max(0.005, (2 * t ** 3 - 3 * t * t + 1) * a[1] + (t ** 3 - 2 * t * t + t) * ma + (3 * t * t - 2 * t ** 3) * b[1] + (t ** 3 - t * t) * mb); } return 0.03; };
  const body = grid(240, 72, (a, b) => { const t = b * 6.2832, w = rad(a); return [1.55 - a * 3.1, Math.cos(t) * w * 1.02 - (a < 0.16 ? (0.16 - a) * 0.3 : 0), Math.sin(t) * w * 0.9]; });
  paint(body, (x, y, z, a) => {
    const c = C(0x6f6a68).lerp(C(0x8a7362), fbm(x * 3, y * 4, z * 4)).lerp(C(0xe2d6c4), smooth((0.3 - a) / 0.22) * 0.85);
    const scratch = Math.abs(vn(x * 5 + y * 13, y * 7 - x * 4, z * 5) - 0.5) < 0.014 || Math.abs(vn(x * 6 - y * 11 + 40, y * 6 + x * 5, z * 5) - 0.5) < 0.012;
    return scratch ? c.lerp(C(0xf4ece0), 0.65) : c;
  });
  put(g, body, swim(std(0xffffff, 0.5, 0, { vertexColors: true, side: THREE.DoubleSide })));
  const skin = swim(std(0x6a6462, 0.55, 0, { side: THREE.DoubleSide }));
  const flat = (pts, d) => new THREE.ExtrudeGeometry(new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y))), { depth: d, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.01, bevelSegments: 2 });
  const fluke = flat([[-1.42, 0], [-1.5, 0.2], [-1.78, 0.56], [-1.76, 0.3], [-1.66, 0], [-1.76, -0.3], [-1.78, -0.56], [-1.5, -0.2]], 0.02);
  fluke.rotateX(Math.PI / 2);
  put(g, fluke, skin);
  put(g, flat([[-0.3, 0.24], [-0.62, 0.47], [-0.6, 0.2]], 0.03), skin, 0, 0, -0.015);
  for (const s of [-1, 1]) {
    const f = flat([[0.75, 0], [0.6, 0.34], [0.46, 0.36], [0.52, 0]], 0.02);
    f.rotateX(s * (Math.PI - 0.95));
    f.translate(0, -0.14, s * 0.26);
    put(g, f, skin);
    put(g, new THREE.SphereGeometry(0.026, 16, 12), swim(std(0x050505, 0.1)), 1.06, 0.0, s * 0.205);
  }
  return { obj: g, update: (s) => { u.value = s; } };
}

const floor = (y, tone, seed) => {
  const g = grid(190, 190, (a, b) => { const x = (a - 0.5) * 22, z = (0.5 - b) * 22 - 2; return [x, y + (fbm(x * 0.8 + seed, 3, z * 0.8, 5) - 0.5) * 0.55 + (fbm(x * 5, 9, z * 5, 3) - 0.5) * 0.07, z]; });
  paint(g, (x, yy, z) => C(tone).multiplyScalar(0.55 + 0.9 * fbm(x * 2.5, 1, z * 2.5)));
  return new THREE.Mesh(g, std(0xffffff, 0.95, 0, { vertexColors: true, side: THREE.DoubleSide }));
};

function titanic() {
  const root = new THREE.Group(), g = new THREE.Group();
  root.add(floor(-0.92, 0x77705f, 4));
  const half = (u, v) => 0.6 * Math.pow(clamp((1 - u) / 0.52), 0.6) * (0.45 + 0.55 * Math.pow(v, 0.55));
  const P = (u, v, s) => [-2.3 + 4.2 * u + 0.06 * v * u, -0.55 + 1.35 * v + 0.16 * u * u * v, s * half(u, v)];
  const rust = (x, y, z) => {
    const a = fbm(x * 3, y * 3, z * 3 + 5), d = fbm(x * 16, y * 1.6, z * 16 + 2, 4);
    return C(0x2a1b15).lerp(C(0x9a4d20), clamp(a * 1.5 - 0.25)).lerp(C(0xc98a4a), clamp((d - 0.56) * 3.2)).lerp(C(0x3f5a55), clamp((fbm(x * 2 + 30, y * 2, z * 2) - 0.55) * 2.2));
  };
  const rm = std(0xffffff, 0.9, 0.05, { vertexColors: true, side: THREE.DoubleSide });
  for (const s of [-1, 1]) put(g, paint(grid(190, 60, (a, b) => { const q = P(a, b, s); q[2] += s * (fbm(q[0] * 9, q[1] * 1.5, 3, 3) - 0.5) * 0.035 * Math.min(1, (1 - a) * 8); return q; }), rust), rm);
  put(g, paint(grid(120, 24, (a, b) => { const q = P(a, 0.93, 1); return [q[0], q[1], q[2] * (b * 2 - 1)]; }), (x, y, z) => rust(x, y, z).multiplyScalar(0.8)), rm);
  put(g, paint(grid(4, 30, (a, b) => { const q = P(0, b, 1); return [q[0], q[1], q[2] * (a * 2 - 1)]; }), rust), rm);
  const hole = new THREE.MeshBasicMaterial({ color: 0x020202 }), ring = std(0x6b4a30, 0.8, 0.3);
  for (const s of [-1, 1]) for (const [v, n] of [[0.8, 26], [0.64, 24]]) for (let i = 0; i < n; i++) {
    const a = 0.03 + (i / n) * 0.88, q = P(a, v, s), q2 = P(a + 0.01, v, s), ry = Math.atan2(-(q2[2] - q[2]), q2[0] - q[0]) + (s > 0 ? 0 : Math.PI);
    put(g, new THREE.CircleGeometry(0.021, 14), hole, q[0], q[1], q[2] + s * 0.028, 0, ry);
    put(g, new THREE.TorusGeometry(0.024, 0.006, 6, 16), ring, q[0], q[1], q[2] + s * 0.026, 0, ry);
  }
  const bar = std(0x8c5a34, 0.8, 0.2);
  for (const s of [-1, 1]) {
    for (const h of [0.09, 0.16]) put(g, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({ length: 24 }, (_, i) => { const q = P(0.42 + (i / 23) * 0.575, 1, s); return new THREE.Vector3(q[0], q[1] + h + (hash(i, s, 1) - 0.5) * 0.015, q[2]); })), 90, 0.009, 6), bar);
    for (let i = 0; i < 24; i++) { const q = P(0.42 + (i / 23) * 0.575, 1, s); put(g, new THREE.CylinderGeometry(0.008, 0.008, 0.17, 6), bar, q[0], q[1] + 0.08, q[2]); }
    put(g, new THREE.TorusGeometry(0.07, 0.022, 8, 20, 4.2), ring, 1.42, 0.38, s * 0.3, 0, s * 0.5);
  }
  [[-1.75, 0.98, 1.0, 0.34, 0.86], [-1.85, 1.26, 0.75, 0.26, 0.7]].forEach(([x, y, l, h, w], k) => {
    const b = new THREE.BoxGeometry(l, h, w, 24, 10, 16);
    const p = b.attributes.position;
    for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) + (fbm(p.getX(i) * 3 + k, 2, p.getZ(i) * 3) - 0.5) * 0.12);
    b.computeVertexNormals();
    put(g, paint(b, rust), rm, x, y, 0);
    for (const s of [-1, 1]) for (let i = 0; i < 8; i++) put(g, new THREE.PlaneGeometry(0.06, 0.1), hole, x - l * 0.42 + (i / 7) * l * 0.84, y, s * (w / 2 + 0.006), 0, s > 0 ? 0 : Math.PI);
  });
  put(g, new THREE.CylinderGeometry(0.03, 0.045, 2.1, 12), bar, -0.45, 1.25, 0.05, 0.05, 0, 1.02);
  put(g, new THREE.CylinderGeometry(0.02, 0.03, 0.42, 10), bar, 1.25, 1.12, 0, 0, 0, -0.55);
  for (const x of [0.35, 0.75]) put(g, new THREE.CylinderGeometry(0.07, 0.08, 0.13, 20), ring, x, 0.95, 0.16);
  g.rotation.set(0.05, -0.78, 0.05);
  g.position.set(0.05, -0.42, 0);
  g.scale.setScalar(0.92);
  root.add(g);
  return { obj: root, update: () => {} };
}

const BASE = -1.4, SURF = 1.12, KM = (SURF - BASE) / 10.935;
function everest() {
  const root = new THREE.Group(), g = new THREE.Group();
  const raw = (x, z) => { const r = Math.hypot(x * 0.9, z), rg = 1 - Math.abs(2 * fbm(x * 2 + 5, 2, z * 2 + 9, 6) - 1); return Math.pow(clamp(1 - r / 1.85), 1.35) * (0.62 + 0.55 * rg) + 0.035 * fbm(x * 4, 4, z * 4, 4); };
  let top = 0, tx = 0, tz = 0;
  for (let i = 0; i <= 240; i++) for (let j = 0; j <= 240; j++) { const x = (i / 240 - 0.5) * 7, z = (0.5 - j / 240) * 7, h = raw(x, z); if (h > top) { top = h; tx = x; tz = z; } }
  const peak = 8.849 * KM;
  root.add(floor(BASE + 0.02, 0x6f675b, 11));
  const m = grid(240, 240, (a, b) => { const x = (a - 0.5) * 7, z = (0.5 - b) * 7; return [x - tx, (raw(x, z) / top) * peak, z - tz]; });
  paint(m, (x, y, z, a, b, ny) => {
    const k = y / peak, n = fbm(x * 6, y * 6, z * 6);
    return C(0x4b4038).lerp(C(0x7c7068), n).lerp(C(0xf4f9ff), smooth((k - 0.42 + (n - 0.5) * 0.4) / 0.14) * smooth((ny - 0.18) / 0.22));
  });
  put(g, m, std(0xffffff, 0.85, 0, { vertexColors: true, side: THREE.DoubleSide }));
  g.position.y = BASE;
  root.add(g);
  const surf = put(root, new THREE.PlaneGeometry(14, 9), new THREE.MeshBasicMaterial({ color: 0x5fd8ff, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false, fog: false }), 0, SURF, -1, Math.PI / 2);
  const line = put(root, new THREE.BoxGeometry(14, 0.014, 0.01), new THREE.MeshBasicMaterial({ color: 0xc9f5ff, transparent: true, opacity: 0, fog: false }), 0, SURF, 2);
  return { obj: root, g, surf, line, tip: new THREE.Vector3(0, BASE + peak, 0), update: () => {} };
}

function dots() {
  const px = (20 * Math.tan((17.5 * Math.PI) / 180)) / 1920, nx = 216, ny = 480, dx = 5 * px, dy = 4 * px, r = seeded(8), p = new Float32Array(nx * ny * 3), t = new Float32Array(nx * ny);
  for (let i = 0, q = 0; i < nx; i++) for (let j = 0; j < ny; j++, q++) { p.set([(i - nx / 2) * dx, (j - ny / 2) * dy, 0], q * 3); t[q] = i === nx / 2 && j === ny / 2 ? 0 : 0.35 + r() * 0.65; }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(p, 3));
  g.setAttribute("t", new THREE.BufferAttribute(t, 1));
  const u = { z: { value: 1 }, o: { value: 1 } };
  const F = (c) => `varying float a; uniform float o,z; void main(){ vec2 q=gl_PointCoord-.5; ${c} }`;
  const root = new THREE.Group();
  const all = new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false,
    vertexShader: "attribute float t; varying float a; uniform float z; void main(){ a=t; gl_PointSize=clamp(2.4*z,3.,46.); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }",
    fragmentShader: F("float k=smoothstep(.5,.36,length(q)); if(a<.01||k<=0.)discard; gl_FragColor=vec4(vec3(.09,.4,.72)*a*mix(1.75,1.,clamp((z-1.)/5.,0.,1.)),k*o);") }));
  const og = new THREE.BufferGeometry();
  og.setAttribute("position", new THREE.BufferAttribute(new Float32Array(3), 3));
  const one = new THREE.Points(og, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: "varying float a; uniform float z; void main(){ a=1.; gl_PointSize=clamp(46.*z,120.,240.); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }",
    fragmentShader: F("float r=length(q); if(r>.5)discard; gl_FragColor=vec4((vec3(1.,.78,.3)*exp(-r*11.)*1.3+vec3(1.,.95,.8)*smoothstep(.09,.05,r))*smoothstep(.5,.3,r)*o,1.);") }));
  all.frustumCulled = one.frustumCulled = false;
  all.renderOrder = 20;
  one.renderOrder = 21;
  root.add(all, one);
  return { obj: root, u, update: () => {} };
}

export const DEPTH = { surface: 0, light: 200, diver: 332, dark: 1000, whale: 2992, titanic: 3800, everest: 10935, unseen: 10935 };
const R = Math.PI;
const POSE = {
  surface: { x: 0, y: -0.15, k: 1.0, r: -0.55, amb: 1.7, sun: 3.4, key: 0, rim: 1.2, lamp: 0 },
  light: { x: 0.05, y: -0.1, k: 0.86, r: -0.42, amb: 0.75, sun: 1.5, key: 0.6, rim: 1.2, lamp: 0.25 },
  diver: { x: 0.98, y: 0.98, k: 0.34, r: R + 0.45, amb: 0.55, sun: 0.8, key: 4.5, rim: 2.2, lamp: 0.6 },
  dark: { x: 0.62, y: 0.88, k: 0.4, r: R + 0.5, amb: 0.35, sun: 0.1, key: 1.5, rim: 1.2, lamp: 1 },
  whale: { x: 1.12, y: 1.02, k: 0.24, r: R + 0.4, amb: 0.35, sun: 0.1, key: 6.5, rim: 2.4, lamp: 1 },
  titanic: { x: -1.0, y: 0.98, k: 0.24, r: -0.35, amb: 0.3, sun: 0.1, key: 7.5, rim: 1.6, lamp: 1 },
  everest: { x: 0, y: -0.2, k: 0.62, r: -0.5, amb: 0.4, sun: 0.4, key: 5, rim: 1.5, lamp: 1 },
  unseen: { x: 0, y: 0, k: 0.001, r: -0.5, amb: 0, sun: 0, key: 0, rim: 0, lamp: 0 },
};
const ORDER = Object.keys(POSE);
const STOPS = [
  [0, [0.12, 0.62, 0.78], [0.01, 0.25, 0.47], 1], [200, [0.02, 0.2, 0.38], [0.004, 0.06, 0.16], 0.34], [332, [0.012, 0.12, 0.25], [0.002, 0.03, 0.09], 0.14],
  [1000, [0.004, 0.024, 0.06], [0.001, 0.007, 0.02], 0], [11000, [0.003, 0.014, 0.036], [0.001, 0.005, 0.015], 0],
];
const COLUMN = [0, [0.06, 0.44, 0.62], [0.004, 0.035, 0.09], 0.35];
const tone = (d) => { for (let i = 1; i < STOPS.length; i++) if (d <= STOPS[i][0]) return blend(STOPS[i - 1], STOPS[i], (d - STOPS[i - 1][0]) / (STOPS[i][0] - STOPS[i - 1][0])); return STOPS[STOPS.length - 1]; };
const blend = (a, b, t) => [0, a[1].map((v, i) => mix(v, b[1][i], t)), a[2].map((v, i) => mix(v, b[2][i], t)), mix(a[3], b[3], t)];

export function createEngine(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(W, H, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  renderer.autoClear = false;
  const cam = new THREE.PerspectiveCamera(35, W / H, 0.1, 60), flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const sc = new THREE.Scene(), bg = water(), flakes = snow(1500, 6), sub = submarine();
  sc.fog = new THREE.FogExp2(0x000000, 0.042);
  const amb = new THREE.HemisphereLight(0xbfeaff, 0x16324a, 1), sun = new THREE.DirectionalLight(0xd9f6ff, 1), key = new THREE.DirectionalLight(0xfff2dc, 1), rim = new THREE.DirectionalLight(0x4fb8ff, 1);
  sun.position.set(-2, 6, 3);
  rim.position.set(3, 3, -5);
  sc.add(amb, sun, key, key.target, rim, flakes.obj, sub.obj);
  const make = { fish, diver, dark: jellies, whale, titanic, everest, unseen: dots }, groups = {};
  const get = (id) => { if (!groups[id]) { groups[id] = make[id](); sc.add(groups[id].obj); } return groups[id]; };
  const v = new THREE.Vector3();
  const project = (p) => { v.copy(p).project(cam); return { x: (v.x * 0.5 + 0.5) * W, y: (0.5 - v.y * 0.5) * H }; };
  return {
    draw(id, t, dur, s) {
      const i = ORDER.indexOf(id), P = POSE[id], Q = POSE[ORDER[Math.max(0, i - 1)]], e = i ? smooth(t / 1.1) : 1;
      const p = {};
      for (const k in P) p[k] = mix(Q[k], P[k], e);
      const enter = i ? -6.8 * (1 - outCubic(t / 0.95)) : 0, leave = 6.8 * inCubic((t - (dur - 0.42)) / 0.42);
      const depth = mix(DEPTH[ORDER[Math.max(0, i - 1)]], DEPTH[id], i ? outCubic(t / 1.3) : 0);
      const speed = i * 9 + (i ? 7 * outCubic(t / 1.1) : 0) + s * 0.55;
      Object.values(groups).forEach((g) => { g.obj.visible = false; });
      let look = tone(depth);
      const marks = [];
      cam.position.set(Math.sin(s * 0.5) * 0.12, Math.sin(s * 0.37) * 0.05, 10);
      if (i === 0) { p.y += 2.9 * (1 - outCubic((t + 0.55) / 1.7)); cam.position.z = mix(9.2, 10, smooth(t / dur)); }
      cam.lookAt(0, 0, 0);
      cam.updateMatrixWorld();
      if (i < 2) { const f = get("fish"); f.obj.visible = true; f.obj.position.y = i ? 6.8 * outCubic(t / 1.4) : 0; f.update(s); }
      if (["diver", "dark", "whale", "titanic"].includes(id)) {
        const g = get(id);
        g.obj.visible = true;
        g.obj.position.set(0, enter + leave, 0);
        if (id === "whale") { g.obj.scale.setScalar(0.9); g.obj.position.x = mix(0.42, 0.08, smooth(t / dur)); g.obj.position.y -= 0.2; g.obj.rotation.set(0.12, -0.5 + 0.18 * (t / dur), -0.12); }
        if (id === "titanic") g.obj.rotation.y = mix(-0.12, 0.12, t / dur);
        g.update(s);
      }
      if (id === "everest") {
        const g = get("everest"), T = dur * 0.3, k = smooth((t - T) / 1.15);
        g.obj.visible = true;
        g.obj.position.y = enter;
        g.g.scale.set(1, Math.max(k, 0.001), 1);
        g.g.visible = t > T;
        g.g.rotation.y = 0.35 + t * 0.06;
        g.surf.material.opacity = 0.09 * k;
        g.line.material.opacity = 0.95 * k;
        look = blend(look, COLUMN, k);
        p.k = mix(p.k, 0.07, k);
        p.x = mix(p.x, 1.35, k);
        p.y = mix(p.y, -1.12, k);
        p.sun = mix(p.sun, 3.6, k);
        p.amb = mix(p.amb, 0.8, k);
        p.key = mix(p.key, 0, k);
        const o = clamp((t - T - 0.9) / 0.3) * clamp((dur - t) / 0.2);
        marks.push({ ...project(g.tip), text: "قمة إيفرست", o, dy: -84 }, { x: 215, y: project(new THREE.Vector3(0, SURF, 2)).y, text: "سطح البحر", o, dy: 12 });
      }
      if (id === "unseen") {
        const g = get("unseen"), k = smooth(t / (dur * 0.62)), z = Math.exp(mix(Math.log(38), 0, k));
        g.obj.visible = true;
        g.obj.scale.setScalar(z);
        g.obj.position.set(0, 0, 0);
        cam.position.set(0, 0, 10);
        cam.lookAt(0, 0, 0);
        cam.updateMatrixWorld();
        g.u.z.value = z;
        g.u.o.value = clamp(t / 0.35);
        marks.push({ ...project(new THREE.Vector3(0, 0, 0)), text: "اللي شفناه", o: clamp((t - dur * 0.5) / 0.35), dy: 44 });
      }
      const sr = (c) => c.map((x) => x);
      bg.u.s.value = s;
      bg.u.scroll.value = speed;
      bg.u.rays.value = look[3];
      bg.u.top.value.set(...sr(look[1]));
      bg.u.bot.value.set(...sr(look[2]));
      sc.fog.color.setRGB(...look[2].map((x, n) => (x + look[1][n]) / 2), THREE.SRGBColorSpace);
      flakes.u.s.value = s;
      flakes.u.scroll.value = speed;
      flakes.u.glow.value = id === "unseen" ? 0.55 * (1 - clamp(t / 0.4)) : 0.55;
      amb.intensity = p.amb;
      sun.intensity = p.sun;
      key.intensity = p.key;
      rim.intensity = p.rim;
      key.position.set(p.x * 2.2, 2.4, 5);
      sub.obj.position.set(p.x, p.y + Math.sin(s * 1.4) * 0.045, 0.4);
      sub.obj.rotation.set(0, p.r, Math.sin(s * 1.1) * 0.04);
      sub.obj.scale.setScalar(p.k);
      sub.lamp.visible = p.lamp > 0.02;
      sub.lamp.children.forEach((b) => { b.material.uniforms.k.value = 0.36 * p.lamp; });
      sub.update(s);
      renderer.clear();
      renderer.render(bg.sc, flat);
      renderer.clearDepth();
      renderer.render(sc, cam);
      return { marks, depth };
    },
  };
}
