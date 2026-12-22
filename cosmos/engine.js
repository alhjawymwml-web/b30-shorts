import * as THREE from "three";

const W = 1080, H = 1920, F = 8;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const mix = (a, b, t) => a + (b - a) * t;
const quart = (x) => (x < 0.5 ? 8 * x ** 4 : 1 - (-2 * x + 2) ** 4 / 2);
const smooth = (x) => x * x * (3 - 2 * x);
const LIGHT = new THREE.Vector3(-0.62, 0.42, 0.66).normalize();

const seeded = (s) => () => {
  s = (s + 0x6d2b79f5) | 0;
  let t = Math.imul(s ^ (s >>> 15), 1 | s);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

const VS = `varying vec2 vUv; varying vec3 vN; varying vec3 vP; varying vec3 vW;
void main(){ vUv=uv; vN=normalize(normalMatrix*normal); vW=normalize(mat3(modelMatrix)*normal); vec4 p=modelViewMatrix*vec4(position,1.); vP=p.xyz; gl_Position=projectionMatrix*p; }`;

const sphere = new THREE.SphereGeometry(1, 128, 96);

function shell(color, power, strength, scale) {
  const m = new THREE.Mesh(sphere, new THREE.ShaderMaterial({
    vertexShader: VS, side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { c: { value: new THREE.Color(...color) }, L: { value: LIGHT } },
    fragmentShader: `varying vec3 vN; varying vec3 vP; varying vec3 vW; uniform vec3 c; uniform vec3 L;
    void main(){ float k=abs(dot(normalize(vN),normalize(vP))); float a=pow(clamp(k*${(1.9).toFixed(2)},0.,1.),${power.toFixed(2)}); float d=clamp(dot(vW,L)*.75+.45,0.,1.); gl_FragColor=vec4(c*a*d*${strength.toFixed(2)},1.); }`,
  }));
  m.scale.setScalar(scale);
  return m;
}

function earth(t) {
  const g = new THREE.Group();
  const ball = new THREE.Mesh(sphere, new THREE.ShaderMaterial({
    vertexShader: VS,
    uniforms: { day: { value: t.day }, night: { value: t.night }, clouds: { value: t.clouds }, spec: { value: t.spec }, L: { value: LIGHT }, shift: { value: 0 } },
    fragmentShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vP; varying vec3 vW; uniform sampler2D day,night,clouds,spec; uniform vec3 L; uniform float shift;
    void main(){ float d=dot(vW,L); float lit=smoothstep(-.12,.55,d); vec3 V=normalize(-vP);
    vec3 c=pow(texture2D(day,vUv).rgb,vec3(.92))*1.25; float cl=texture2D(clouds,vUv+vec2(shift,0.)).r; float sh=texture2D(clouds,vUv+vec2(shift+.004,-.004)).r;
    c*=1.-.45*sh; c=mix(c,vec3(1.),cl*.9);
    vec3 Lv=normalize((viewMatrix*vec4(L,0.)).xyz); float s=pow(max(dot(reflect(-Lv,normalize(vN)),V),0.),26.)*texture2D(spec,vUv).r*(1.-cl);
    vec3 col=c*(lit*1.18+.012)+vec3(1.,.86,.62)*s*.85*lit; col+=vec3(1.,.72,.38)*pow(texture2D(night,vUv).r,1.3)*2.*(1.-smoothstep(-.25,.12,d))*(1.-cl*.6);
    float fr=pow(1.-max(dot(normalize(vN),V),0.),3.); col+=vec3(.25,.55,1.)*fr*(lit*1.15+.05); gl_FragColor=vec4(col,1.); }`,
  }));
  const tilt = new THREE.Group();
  tilt.rotation.set(0.42, 0, 0.12);
  tilt.add(ball);
  const pin = new THREE.Object3D(), pu = ((44.4 + 180) * Math.PI) / 180, pv = ((90 - 33.3) * Math.PI) / 180;
  pin.position.set(-Math.cos(pu) * Math.sin(pv), Math.cos(pv), Math.sin(pu) * Math.sin(pv));
  ball.add(pin);
  g.add(tilt, shell([0.28, 0.58, 1], 3.2, 1.5, 1.09));
  return { obj: g, pin, update: (s) => { ball.rotation.y = -2.55 + s * 0.045; ball.material.uniforms.shift.value = s * 0.0012; } };
}

function jupiter(t) {
  const g = new THREE.Group();
  const ball = new THREE.Mesh(sphere, new THREE.ShaderMaterial({
    vertexShader: VS, uniforms: { map: { value: t.jupiter }, L: { value: LIGHT } },
    fragmentShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vP; varying vec3 vW; uniform sampler2D map; uniform vec3 L;
    void main(){ float d=dot(vW,L); float lit=smoothstep(-.1,.75,d); float f=max(dot(normalize(vN),normalize(-vP)),0.); vec3 c=texture2D(map,vUv).rgb; c=pow(c,vec3(1.4))*1.0;
    vec3 col=c*(lit*1.1+.01)*mix(.62,1.,pow(f,.5)); col+=vec3(1.,.72,.45)*pow(1.-f,3.5)*lit*.55; gl_FragColor=vec4(col,1.); }`,
  }));
  const tilt = new THREE.Group();
  tilt.rotation.set(0.16, 0, 0.14);
  tilt.add(ball);
  g.add(tilt, shell([1, 0.66, 0.38], 4, 0.55, 1.05));
  return { obj: g, update: (s) => { ball.rotation.y = -0.95 + s * 0.09; } };
}

function star(t, o) {
  const g = new THREE.Group();
  const uni = { map: { value: t.star }, noise: { value: t.noise }, s: { value: 0 }, A: { value: new THREE.Color(...o.deep) }, B: { value: new THREE.Color(...o.mid) }, C: { value: new THREE.Color(...o.hot) } };
  const ball = new THREE.Mesh(sphere, new THREE.ShaderMaterial({
    vertexShader: VS, uniforms: uni,
    fragmentShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vP; uniform sampler2D map; uniform float s; uniform vec3 A,B,C;
    void main(){ vec3 a=texture2D(map,vUv+vec2(s*.0022,0.)).rgb; vec3 b=texture2D(map,vUv*vec2(1.,1.)+vec2(-s*.003+.37,.0)).rgb; float f=max(dot(normalize(vN),normalize(-vP)),0.);
    float v=a.r*.35+b.r*.25+a.g*b.g*.45+a.b*${o.cells.toFixed(2)}; v=v*${o.gain.toFixed(2)}-${o.bias.toFixed(2)}; v+=.22*pow(1.-f,2.);
    vec3 c=mix(A,B,smoothstep(0.,.55,v)); c=mix(c,C,smoothstep(.45,1.05,v)); c*=mix(.72,1.12,pow(f,.6)); c+=B*pow(1.-f,3.)*1.1; gl_FragColor=vec4(c,1.); }`,
  }));
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(9, 9), new THREE.ShaderMaterial({
    vertexShader: VS, uniforms: uni, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    fragmentShader: `varying vec2 vUv; uniform sampler2D noise; uniform float s; uniform vec3 A,B,C;
    void main(){ vec2 p=(vUv-.5)*9.; float r=length(p); float an=atan(p.y,p.x)/6.2831853; float n=texture2D(noise,vec2(an*2.,r*.09-s*.03)).r; float n2=texture2D(noise,vec2(an*5.+.3,r*.16-s*.05)).r;
    float e=max(r-1.,0.); float g=exp(-e*5.5)*.95+exp(-e*1.7)*.42*(.45+n*.9)+pow(n2,2.)*exp(-e*3.2)*.6; g*=smoothstep(4.5,2.6,r); gl_FragColor=vec4(mix(B,A,clamp(e*.8,0.,1.))*g*${o.glow.toFixed(2)},1.); }`,
  }));
  ball.rotation.z = 0.2;
  g.add(glow, ball);
  return { obj: g, update: (s, cam) => { uni.s.value = s; ball.rotation.y = s * 0.05; glow.quaternion.copy(cam.quaternion); } };
}

function hole(t) {
  const uni = { noise: { value: t.noise }, s: { value: 0 } };
  const q = new THREE.Mesh(new THREE.PlaneGeometry(4.8, 4.8), new THREE.ShaderMaterial({
    vertexShader: VS, uniforms: uni, transparent: true, depthWrite: false,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation,
    fragmentShader: `varying vec2 vUv; uniform sampler2D noise; uniform float s;
    void main(){ vec2 p=(vUv-.5)*4.8/.205; float ro=.34; p=mat2(cos(ro),-sin(ro),sin(ro),cos(ro))*p;
    float el=.17; mat2 R=mat2(cos(el),sin(el),-sin(el),cos(el));
    vec3 pos=vec3(p,14.); vec3 vel=vec3(0.,0.,-1.); pos.yz=R*pos.yz; vel.yz=R*vel.yz;
    vec3 cr=cross(pos,vel); float h2=dot(cr,cr); vec3 col=vec3(0.); float al=0.; bool cap=false;
    for(int i=0;i<130;i++){ float r2=dot(pos,pos); float r=sqrt(r2); if(r<1.02){cap=true;break;} if(r>16.&&dot(pos,vel)>0.)break; if(al>.985)break;
      float dt=clamp(.11*r,.04,1.1); vel+=-1.5*h2*pos/(r2*r2*r)*dt; vec3 np=pos+vel*dt;
      if(pos.y*np.y<0.){ vec3 c=mix(pos,np,pos.y/(pos.y-np.y)); float rc=length(c.xz); if(rc>2.5&&rc<8.4){ float an=atan(c.z,c.x)/6.2831853; float w=s*1.1/pow(rc,1.5);
        float n=texture2D(noise,vec2(an*2.+w,rc*.21)).r; float n2=texture2D(noise,vec2(an*3.+w*1.2+.4,rc*.62)).r; float d=smoothstep(2.5,3.2,rc)*smoothstep(8.4,4.6,rc)*(.22+1.25*n*n2+.35*n2);
        float dp=1.+.62*dot(normalize(vec3(-c.z,0.,c.x)),normalize(vel)); float x=clamp((rc-2.6)/4.6,0.,1.); vec3 k=mix(vec3(1.,.93,.82),vec3(1.,.55,.18),smoothstep(0.,.38,x)); k=mix(k,vec3(.75,.16,.04),smoothstep(.35,1.,x));
        col+=(1.-al)*k*d*pow(dp,2.6)*mix(2.6,.95,x); al+=(1.-al)*clamp(d*.8,0.,1.); } }
      pos=np; }
    float rr=length(p); col+=vec3(1.,.45,.16)*exp(-max(rr-2.6,0.)*.42)*.13*(cap?0.:1.); if(cap)al=1.; float ed=smoothstep(11.6,8.5,rr); col=1.-exp(-col*1.35); gl_FragColor=vec4(col*ed,al*ed); }`,
  }));
  return { obj: q, update: (s, cam) => { uni.s.value = s + 20; q.quaternion.copy(cam.quaternion); } };
}

const PV = `attribute float size; attribute vec3 tint; varying vec3 vC; varying float vA; uniform float k; uniform float maxS;
void main(){ vC=tint; vec4 p=modelViewMatrix*vec4(position,1.); float z=size*k/max(-p.z,.0001); vA=clamp(z,.0,1.); gl_PointSize=clamp(z,1.,maxS); gl_Position=projectionMatrix*p; }`;
const PF = `varying vec3 vC; varying float vA; uniform float gain; void main(){ vec2 q=gl_PointCoord-.5; float a=exp(-dot(q,q)*18.)-.011; if(a<=0.)discard; gl_FragColor=vec4(vC*a*vA*gain,1.); }`;

function points(n, fn, k, maxS, gain) {
  const pos = new Float32Array(n * 3), tint = new Float32Array(n * 3), size = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const o = fn(i);
    pos.set(o.p, i * 3); tint.set(o.c, i * 3); size[i] = o.s;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  g.setAttribute("tint", new THREE.BufferAttribute(tint, 3));
  g.setAttribute("size", new THREE.BufferAttribute(size, 1));
  const m = new THREE.Points(g, new THREE.ShaderMaterial({ vertexShader: PV, fragmentShader: PF, uniforms: { k: { value: k }, maxS: { value: maxS }, gain: { value: gain } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
  m.frustumCulled = false;
  return m;
}

function backdrop(t) {
  const r = seeded(5), g = new THREE.Group();
  const neb = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 32), new THREE.MeshBasicMaterial({ color: 0x9a9aaa, map: t.nebula, side: THREE.BackSide, depthWrite: false }));
  neb.renderOrder = -10;
  const st = points(6500, () => {
    const z = r() * 2 - 1, a = r() * 6.2832, q = Math.sqrt(1 - z * z), b = r() ** 6, h = r();
    return { p: [q * Math.cos(a) * 800, z * 800, q * Math.sin(a) * 800], s: 2.4 + b * 9, c: h < 0.25 ? [1, 0.8, 0.6] : h < 0.6 ? [0.7, 0.82, 1] : [1, 1, 1] };
  }, 800, 14, 1.7);
  st.renderOrder = -9;
  g.add(neb, st);
  g.rotation.set(0.5, 1.1, 0.3);
  return g;
}

function milky(t) {
  const r = seeded(9), g = new THREE.Group(), spin = new THREE.Group();
  const gauss = () => (r() + r() + r() + r() - 2) / 2;
  const cloud = points(65000, (i) => {
    if (i < 9000) {
      const q = Math.abs(gauss()) * 0.2;
      const a = r() * 6.2832;
      return { p: [Math.cos(a) * q, gauss() * 0.07, Math.sin(a) * q], s: 0.0035 + r() * 0.004, c: [1, 0.8, 0.55].map((v) => v * 0.32) };
    }
    const rad = 0.08 + Math.pow(r(), 0.75) * 0.95;
    const arm = Math.floor(r() * 2) * Math.PI;
    const loose = r() < 0.3 ? r() * 6.28 : gauss() * 0.75;
    const a = Math.log(rad) * 3.1 + arm + loose;
    const h = r(), pink = r() < 0.025;
    const c = pink ? [1, 0.35, 0.55] : h < 0.6 ? [0.55, 0.72, 1] : h < 0.85 ? [1, 1, 1] : [1, 0.78, 0.5];
    const b = 0.25 + r() ** 4 * 1.4;
    return { p: [Math.cos(a) * rad, gauss() * 0.022, -Math.sin(a) * rad], s: 0.0022 + r() ** 5 * 0.011 + (pink ? 0.008 : 0), c: c.map((v) => v * b) };
  }, 3100, 26, 0.9);
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(2.1, 2.1), new THREE.MeshBasicMaterial({ map: t.galaxy, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
  plane.rotation.x = -Math.PI / 2;
  spin.add(plane, cloud);
  g.add(spin);
  g.rotation.set(0.95, 0, 0.32);
  const here = new THREE.Object3D();
  const ha = Math.log(0.54) * 3.1 + Math.PI;
  here.position.set(Math.cos(ha) * 0.54, 0, -Math.sin(ha) * 0.54);
  spin.add(here);
  return { obj: g, here, update: (s, cam) => { spin.rotation.y = 0.6 + s * 0.05; const k = 0.06 + 0.94 * clamp(Math.log(cam.position.length() / 0.06) / Math.log(60)) ** 2; plane.material.color.setScalar(k); cloud.material.uniforms.gain.value = 0.9 * k; } };
}

function deep(t) {
  const r = seeded(21), g = new THREE.Group(), n = 1300;
  const mesh = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: t.galaxy, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }), n);
  const o = new THREE.Object3D(), c = new THREE.Color();
  const tints = [[1, 0.86, 0.7], [0.72, 0.85, 1.1], [1, 1, 1], [1.05, 0.7, 0.6], [0.85, 0.8, 1.15]];
  for (let i = 0; i < n; i++) {
    const z = -70 + r() * 145, reach = (78 - z) * 0.36 + 2;
    let x, y;
    do { x = (r() * 2 - 1) * reach * 0.62; y = (r() * 2 - 1) * reach; } while (z > -4 && Math.hypot(x, y) < Math.min(1.7 + Math.max(0, z) * 0.05, reach * 0.6));
    o.position.set(x, y, z);
    o.rotation.set(r() * 6.3, r() * 6.3, r() * 6.3);
    o.scale.setScalar(0.7 + r() ** 2 * 2.3);
    o.updateMatrix();
    mesh.setMatrixAt(i, o.matrix);
    const q = tints[Math.floor(r() * 5)], b = 0.55 + r() * 0.6;
    mesh.setColorAt(i, c.setRGB(q[0] * b, q[1] * b, q[2] * b));
  }
  mesh.frustumCulled = false;
  const far = points(16000, () => {
    const z = -80 - r() * 260, h = r();
    return { p: [(r() * 2 - 1) * (90 - z) * 0.24, (r() * 2 - 1) * (90 - z) * 0.4, z], s: 0.35 + r() ** 3 * 1.3, c: h < 0.5 ? [1, 0.8, 0.6] : [0.7, 0.8, 1] };
  }, 900, 9, 0.7);
  g.add(mesh, far);
  return g;
}

export function createEngine(canvas, t) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  THREE.ColorManagement.enabled = false;
  const cam = new THREE.PerspectiveCamera(35, W / H, 0.01, 2000);
  cam.setViewOffset(W, H, 0, -40, W, H);
  const make = {
    earth: () => earth(t), jupiter: () => jupiter(t),
    sun: () => star(t, { deep: [0.85, 0.2, 0.01], mid: [1, 0.55, 0.06], hot: [1, 0.95, 0.62], cells: 0.2, gain: 1.25, bias: 0.12, glow: 1.15 }),
    betel: () => star(t, { deep: [0.36, 0.02, 0.01], mid: [0.95, 0.2, 0.05], hot: [1, 0.68, 0.28], cells: 0.75, gain: 1.35, bias: 0.38, glow: 0.95 }),
    hole: () => hole(t),
  };
  const ratio = { jupiter: 1 / 11, sun: 1 / 10, betel: 1 / 700, hole: 1 / 242 };
  const order = ["earth", "jupiter", "sun", "betel", "hole"];
  const worlds = {};
  const world = (id) => {
    if (worlds[id]) return worlds[id];
    const sc = new THREE.Scene(), bg = backdrop(t), w = { sc, bg, bodies: [] };
    sc.add(bg);
    if (order.includes(id)) {
      const main = make[id]();
      sc.add(main.obj);
      w.bodies.push(main);
      w.pin = main.pin;
      if (ratio[id]) {
        const pv = make[order[order.indexOf(id) - 1]](), rp = ratio[id];
        const side = id === "sun" || id === "hole" ? 1 : -1;
        w.prev = new THREE.Vector3(0.7 * side, -0.72, 0.12).normalize().multiplyScalar(id === "hole" ? 1.12 : 1.05 + rp * 1.35);
        const holder = new THREE.Group();
        holder.position.copy(w.prev);
        holder.scale.setScalar(rp);
        holder.add(pv.obj);
        sc.add(holder);
        w.bodies.push(pv);
        w.rp = rp;
      }
    } else {
      const m = milky(t);
      sc.add(m.obj);
      w.bodies.push(m);
      w.here = m.here;
      if (id === "universe") sc.add(deep(t));
    }
    worlds[id] = w;
    return w;
  };
  const v = new THREE.Vector3(), target = new THREE.Vector3();
  const shoot = (w, d, yaw, s) => {
    cam.near = d * 0.04;
    cam.far = 2600;
    cam.position.set(target.x + Math.sin(yaw) * d, target.y + 0.03 * d, target.z + Math.cos(yaw) * d);
    cam.lookAt(target);
    cam.updateProjectionMatrix();
    cam.updateMatrixWorld();
    w.bg.position.copy(cam.position);
    w.bodies.forEach((b) => b.update(s, cam));
    renderer.render(w.sc, cam);
  };
  const project = (p) => {
    v.copy(p).project(cam);
    return { x: (v.x * 0.5 + 0.5) * W, y: (0.5 - v.y * 0.5) * H };
  };
  return {
    draw(id, t, dur, s) {
      const T = Math.min(1.9, 0.62 * dur), e = quart(clamp(t / T)), post = smooth(clamp((t - T) / Math.max(0.1, dur - T)));
      const yaw = 0.16 * Math.sin(Math.PI * clamp(t / dur));
      target.set(0, 0, 0);
      if (id === "earth") {
        const q = 1 - (1 - clamp(t / dur)) ** 3;
        shoot(world(id), mix(4.6, F * 0.92, q), yaw, s);
        return { flash: 0, shake: 0 };
      }
      if (order.includes(id)) {
        const w = world(id), d0 = F * 0.92 * w.rp;
        const d = t < T ? Math.exp(mix(Math.log(d0), Math.log(F), e)) : F * (1 - 0.08 * post);
        const k = clamp((d - d0) / (F * 0.92 - d0));
        target.copy(w.prev).multiplyScalar(1 - k);
        shoot(w, d, yaw, s);
        const m = project(w.prev);
        const rad = (w.rp / d) / Math.tan((17.5 * Math.PI) / 180) * (H / 2);
        return { mark: { ...m, r: Math.max(rad * 1.25, 22), o: clamp((t - T * 0.62) / 0.3) * clamp((dur - t) / 0.25) }, flash: 0, shake: Math.exp(-Math.max(0, t - T * 0.5) * 5) * (t > T * 0.5 ? 1 : 0) };
      }
      if (id === "galaxy") {
        const w = world(id);
        const d = t < T ? Math.exp(mix(Math.log(0.03), Math.log(3.9), e)) : 3.9 * (1 - 0.06 * post);
        shoot(w, d, yaw, s);
        w.here.getWorldPosition(v);
        const m = project(v.clone());
        return { mark: { ...m, r: 24, o: clamp((t - T) / 0.35) * clamp((dur - t) / 0.25) }, flash: 0.7 * Math.exp(-t * 9), shake: Math.exp(-Math.max(0, t - T * 0.5) * 5) * (t > T * 0.5 ? 1 : 0) };
      }
      if (id === "universe") {
        const T2 = Math.min(3, dur * 0.85), e2 = quart(clamp(t / T2));
        shoot(world(id), Math.exp(mix(Math.log(3.9 * 0.94), Math.log(70), e2)) * (1 + 0.05 * clamp((t - T2) / 2)), yaw * 0.6, s);
        return { flash: 0, shake: 0 };
      }
      const D = 0.75;
      if (t < D) {
        shoot(world("universe"), Math.exp(mix(Math.log(72), Math.log(0.05), (t / D) ** 2.2)), 0, s);
        return { flash: clamp((t / D - 0.6) / 0.4) ** 2, shake: (t / D) * 0.8 };
      }
      const q = 1 - (1 - clamp((t - D) / (dur - D))) ** 4;
      const he = world("earth");
      shoot(he, mix(22, F, q), 0.1 * (1 - q), t - D + 2);
      he.pin.getWorldPosition(v);
      return { mark: { ...project(v.clone()), r: 22, o: clamp((t - D - 0.7) / 0.35) }, flash: Math.exp(-(t - D) * 4.5), shake: 0 };
    },
  };
}

export const loadTextures = async (url) => {
  const L = new THREE.TextureLoader();
  const files = { day: "earth_day.jpg", night: "earth_night.png", clouds: "earth_clouds.png", spec: "earth_spec.jpg", jupiter: "jupiter.jpg", star: "star.jpg", nebula: "nebula.jpg", galaxy: "galaxy.jpg", noise: "noise.png" };
  const out = {};
  await Promise.all(Object.entries(files).map(async ([k, f]) => {
    const x = await L.loadAsync(url(`cosmos/${f}`));
    x.wrapS = THREE.RepeatWrapping;
    if (k === "noise") x.wrapT = THREE.RepeatWrapping;
    x.colorSpace = THREE.NoColorSpace;
    x.anisotropy = 4;
    out[k] = x;
  }));
  return out;
};
