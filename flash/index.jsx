import React, { useEffect, useState } from "react";
import { AbsoluteFill, Audio, Composition, continueRender, delayRender, Img, interpolate, random, registerRoot, spring, staticFile, useCurrentFrame } from "remotion";
import { loadFont } from "@remotion/google-fonts/Alexandria";

const font = loadFont("normal", { weights: ["500", "800"], subsets: ["arabic", "latin"] });
const FONT = "Alexandria", FPS = 30;
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };
const lerp = (f, a, b, c, d) => interpolate(f, [a, b], [c, d], cl);
const sp = (f, delay = 0, damping = 12) => spring({ frame: f - delay, fps: FPS, config: { damping, stiffness: 150, mass: 0.7 } });
const ease = (p) => 1 - (1 - p) ** 4;

// [dark, mid, glow, accent]
const PAL = {
  night: ["#070B24", "#1B2A7A", "#4F6BFF", "#FFC93C"],
  fire: ["#1F0508", "#8A1B12", "#FF5A2C", "#FFD54A"],
  sea: ["#021A2B", "#05607A", "#19C3D6", "#FFE066"],
  leaf: ["#04201A", "#0B6B4B", "#2EE59D", "#FFE45C"],
  grape: ["#170627", "#5A1A8B", "#C04BFF", "#FFD23F"],
  sand: ["#24140A", "#8A5420", "#F0A33C", "#FFF0B8"],
  rose: ["#26061A", "#9A1750", "#FF4F8B", "#FFE07A"],
  ice: ["#08182E", "#2B6CB0", "#8FD8FF", "#FFD666"],
};
const slug = (n) => n.toLowerCase().replace(/ /g, "_");
const Ico = ({ n, x, y, s, r = 0, o = 1, sh = true, flip = false }) => (
  <Img src={staticFile(`flash/icons/${slug(n)}.svg`)} style={{ position: "absolute", left: x - s / 2, top: y - s / 2, width: s, height: s, opacity: o, transform: `rotate(${r}deg) scaleX(${flip ? -1 : 1})`, filter: sh ? "drop-shadow(0 26px 30px rgba(0,0,0,.45))" : undefined }} />
);
const Svg = ({ children }) => <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>{children}</svg>;
const Pill = ({ x, y, children, c, s = 1, size = 54 }) => (
  <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) scale(${s})`, whiteSpace: "nowrap", direction: "rtl", fontFamily: FONT, fontWeight: 800, fontSize: size, lineHeight: 1.3, color: "#10101c", background: c, padding: "8px 34px 14px", borderRadius: 60, boxShadow: "0 16px 40px rgba(0,0,0,.35)" }}>{children}</div>
);

const Back = ({ p, f, seed }) => (
  <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 46%, ${p[1]} 0%, ${p[0]} 72%)` }}>
    {[0, 1, 2].map((i) => {
      const x = 540 + Math.sin(f / 40 + i * 2.1 + seed) * 430, y = 900 + Math.cos(f / 48 + i * 2.6 + seed) * 640;
      return <div key={i} style={{ position: "absolute", left: x - 420, top: y - 420, width: 840, height: 840, borderRadius: 420, background: `radial-gradient(circle, ${i === 1 ? p[3] : p[2]}${i === 1 ? "2e" : "55"} 0%, transparent 68%)` }} />;
    })}
    <Svg>
      {Array.from({ length: 34 }, (_, i) => {
        const z = 0.4 + random(`z${seed}${i}`) * 1.2, y = (random(`y${seed}${i}`) * 2000 - f * 2.4 * z + 4000) % 2000;
        return <circle key={i} cx={random(`x${seed}${i}`) * 1080} cy={y} r={2 + 4 * z} fill="#fff" opacity={0.1 + 0.16 * z} />;
      })}
    </Svg>
  </AbsoluteFill>
);
const Rays = ({ f, c, y = 930, o = 0.12 }) => (
  <Svg><g transform={`translate(540 ${y}) rotate(${f * 0.7})`} fill={c} opacity={o}>{Array.from({ length: 12 }, (_, i) => <path key={i} d="M0 0 L-120 -1500 L120 -1500 Z" transform={`rotate(${i * 30})`} />)}</g></Svg>
);
const Burst = ({ f, at = 0, c, y = 930 }) => {
  const g = f - at;
  if (g < 0 || g > 26) return null;
  const p = ease(g / 26);
  return <Svg><circle cx={540} cy={y} r={120 + 640 * p} fill="none" stroke={c} strokeWidth={46 * (1 - p)} opacity={1 - p} />
    {Array.from({ length: 14 }, (_, i) => { const a = i * 25.7 * Math.PI / 180, r = 220 + 480 * p; return <circle key={i} cx={540 + Math.cos(a) * r} cy={y + Math.sin(a) * r} r={16 * (1 - p)} fill={c} />; })}</Svg>;
};

const L = {
  hero: ({ f, sc, p }) => {
    const [a, ...rest] = sc.i, s = sp(f, 0, 9);
    return <><Rays f={f} c={p[3]} /><Burst f={f} at={3} c={p[2]} />
      {rest.map((n, k) => { const an = f / 26 + (k * 2 * Math.PI) / rest.length, q = sp(f, 7 + k * 4); return <Ico key={k} n={n} x={540 + Math.cos(an) * 400 * q} y={940 + Math.sin(an) * 330 * q} s={210 * q} r={Math.sin(f / 9 + k) * 10} />; })}
      <Ico n={a} x={540} y={940 + Math.sin(f / 9) * 16} s={600 * s} r={Math.sin(f / 13) * 5 + (1 - s) * -40} /></>;
  },
  rain: ({ f, sc, p }) => {
    const [a, b] = sc.i, n = sc.n || 46;
    return <>{Array.from({ length: n }, (_, i) => { const z = 0.5 + random(`r${i}`), y = ((random(`q${i}`) * 2300 + f * 15 * z) % 2300) - 180; return <Ico key={i} n={b} sh={false} x={random(`p${i}`) * 1080} y={y} s={110 * z} r={f * 3 * (random(`t${i}`) - 0.5) + i * 40} o={lerp(f, i * 0.4, i * 0.4 + 6, 0, 0.9)} />; })}
      <div style={{ position: "absolute", left: 190, top: 590, width: 700, height: 700, borderRadius: 350, background: `radial-gradient(circle, ${p[0]}dd 30%, transparent 70%)` }} />
      <Ico n={a} x={540} y={940} s={540 * sp(f, 2, 9)} r={Math.sin(f / 8) * 7} /></>;
  },
  vs: ({ f, sc, p }) => {
    const [a, b] = sc.i, q = sp(f, 0, 14), w = sc.w, late = sp(f, 24, 9);
    const sz = (k) => 370 * (w === undefined ? 1 : w === k ? 1 + 0.32 * late : 1 - 0.28 * late);
    return <><Svg><path d={`M0 420 L1080 ${420 + 0} L1080 860 L0 1010 Z`} fill={p[2]} opacity={0.32 * q} /><path d="M0 1010 L1080 860 L1080 1420 L0 1420 Z" fill={p[3]} opacity={0.2 * q} /><path d={`M${-1100 + 1100 * q} 1010 L${1080 * q} 860`} stroke="#fff" strokeWidth={10} /></Svg>
      <Ico n={a} x={lerp(q, 0, 1, 1400, 740)} y={650} s={sz(0)} r={Math.sin(f / 8) * 5} /><Ico n={b} x={lerp(q, 0, 1, -300, 340)} y={1180} s={sz(1)} r={-Math.sin(f / 8) * 5} />
      {sc.a && <Pill x={300} y={690} c="#fff" s={sp(f, 9)}>{sc.a}</Pill>}{sc.b && <Pill x={770} y={1210} c={p[3]} s={sp(f, 16)}>{sc.b}</Pill>}</>;
  },
  bar: ({ f, sc, p }) => {
    const n = sc.i.length, w = n > 2 ? 210 : 270, gap = 1080 / (n + 0.4), mx = Math.max(...sc.v);
    return <>{sc.i.map((ic, k) => { const x = 1080 - gap * (k + 0.7), g = ease(lerp(f, 6 + k * 7, 30 + k * 7, 0, 1)), h = Math.max(14, (540 * sc.v[k]) / mx) * g, top = 1310 - h;
      return <React.Fragment key={k}><div style={{ position: "absolute", left: x - w / 2, top, width: w, height: h, borderRadius: "34px 34px 10px 10px", background: `linear-gradient(180deg, ${k === n - 1 ? p[3] : "#fff"} 0%, ${p[2]} 100%)`, boxShadow: `0 0 60px ${p[2]}66` }} /><Ico n={ic} x={x} y={top - 120} s={210 * sp(f, 3 + k * 7)} r={Math.sin(f / 7 + k) * 6} /><Pill x={x} y={1358} c="#fff" size={42} s={sp(f, 14 + k * 7)}>{sc.lab[k]}</Pill></React.Fragment>; })}</>;
  },
  grid: ({ f, sc, p }) => {
    const c = sc.c || 10, n = sc.n || 100, r = n / c, cell = Math.min(920 / c, 820 / r);
    return <>{Array.from({ length: n }, (_, i) => { const x = 540 + ((c - 1) / 2 - (i % c)) * cell, y = 940 + (Math.floor(i / c) - (r - 1) / 2) * cell, on = i < sc.k, t = 16 + i * (22 / Math.max(1, sc.k)), q = sp(f, i * 0.12), z = on ? sp(f, t, 8) : 0;
      return <Ico key={i} n={on && f > t ? sc.i[1] || sc.i[0] : sc.i[0]} sh={false} x={x} y={y} s={cell * 0.82 * q * (1 + 0.16 * z)} o={on && f > t ? 1 : 0.34} />; })}</>;
  },
  path: ({ f, d, sc, p }) => {
    const t = interpolate(f, [6, Math.max(30, d * 0.8)], [0, 1], cl), e = t < 0.5 ? 2 * t * t : 1 - (2 - 2 * t) ** 2 / 2;
    const P0 = [880, 1230], P1 = [560, 300], P2 = [200, 1080], at = (u) => [0, 1].map((k) => (1 - u) ** 2 * P0[k] + 2 * u * (1 - u) * P1[k] + u * u * P2[k]);
    const [x, y] = at(sc.i[2] ? e * 0.8 : e);
    return <><Svg><path d="M880 1230 Q560 300 200 1080" fill="none" stroke="#ffffff55" strokeWidth={12} strokeDasharray="6 34" strokeLinecap="round" /><path d="M880 1230 Q560 300 200 1080" fill="none" stroke={p[3]} strokeWidth={16} strokeLinecap="round" pathLength={1} strokeDasharray={`${e} 2`} /></Svg>
      {sc.i[1] && <Ico n={sc.i[1]} x={880} y={1230} s={300 * sp(f, 0)} />}{sc.i[2] && <Ico n={sc.i[2]} x={200} y={1080} s={300 * sp(f, 5) * (1 + 0.2 * sp(f, d * 0.8, 7))} />}<Ico n={sc.i[0]} x={x} y={y} s={230} r={Math.sin(f / 5) * 9} /></>;
  },
  size: ({ f, sc }) => {
    const q = sp(f, 12, 13);
    return <><Ico n={sc.i[1]} x={lerp(q, 0, 1, 1500, 600)} y={900} s={lerp(q, 0, 1, 300, 900)} r={Math.sin(f / 16) * 3} /><Ico n={sc.i[0]} x={lerp(q, 0, 1, 540, 190)} y={lerp(q, 0, 1, 940, 1280)} s={lerp(q, 0, 1, 560, 190)} r={Math.sin(f / 5) * 6} /></>;
  },
  ring: ({ f, sc, p }) => {
    const v = ease(lerp(f, 6, 36, 0, 1)) * sc.p, R = 370, C = 2 * Math.PI * R;
    return <><Svg><g transform="translate(540 940) rotate(-90)"><circle r={R} fill={`${p[0]}99`} stroke="#ffffff26" strokeWidth={64} /><circle r={R} fill="none" stroke={p[3]} strokeWidth={64} strokeLinecap="round" strokeDasharray={`${C * v} ${C}`} />{Array.from({ length: 60 }, (_, i) => <path key={i} d="M300 0 L318 0" stroke="#fff" opacity={i % 5 ? 0.25 : 0.8} strokeWidth={6} transform={`rotate(${i * 6})`} />)}</g></Svg><Ico n={sc.i[0]} x={540} y={940} s={400 * sp(f, 2, 9) * (1 + 0.05 * Math.max(0, Math.sin(f / 4)))} /></>;
  },
  stack: ({ f, sc }) => {
    const n = sc.n || 21; const out = []; let row = 6, k = 0, y = n < 12 ? 1080 : 1300;
    while (k < n && row > 0) { for (let j = 0; j < row && k < n; j++, k++) out.push([540 + (j - (row - 1) / 2) * 160, y, k]); row--; y -= 126; }
    return <>{out.map(([x, yy, i]) => { const q = sp(f, i * 1.3, 13); return <Ico key={i} n={sc.i[i % sc.i.length]} sh={false} x={x} y={lerp(q, 0, 1, -300, yy)} s={186} r={(random(`k${i}`) - 0.5) * 16} />; })}</>;
  },
  zoom: ({ f, sc, p }) => (
    <><Svg>{Array.from({ length: 9 }, (_, i) => { const u = ((i / 9 + f / 46) % 1) ** 2.2; return <circle key={i} cx={540} cy={940} r={40 + 1250 * u} fill="none" stroke={i % 3 ? p[2] : p[3]} strokeWidth={6 + 60 * u} opacity={0.75 * (1 - u)} />; })}</Svg>
      <Ico n={sc.i[0]} x={540 + Math.sin(f * 1.3) * 7} y={940 + Math.cos(f * 1.7) * 7} s={520 * sp(f, 0, 9)} r={Math.sin(f / 6) * 8} />
      {sc.i.slice(1).map((n, k) => <Ico key={k} n={n} x={k ? 230 : 850} y={k ? 1230 : 650} s={240 * sp(f, 12 + k * 6, 8)} r={Math.sin(f / 7 + k) * 12} />)}</>
  ),
  earth: ({ f, d, sc }) => {
    const z = lerp(ease(lerp(f, 0, d * 0.6, 0, 1)), 0, 1, sc.z0 || 1, sc.z1 || 1), dep = ease(lerp(f, 4, d * 0.65, 0, 1)) * sc.dp, top = 940 - 430, tip = top + 430 * dep;
    const rings = [[430, "#4fae5b"], [422, "#7a4a2a"], [408, "#c23b16"], [330, "#e2571a"], [236, "#ff8f1f"], [160, "#ffb93a"], [84, "#fff3c4"]];
    return <><Svg><g transform={`translate(540 ${sc.fy || 1030}) scale(${z}) translate(-540 ${-lerp(lerp(f, 0, d * 0.6, 0, 1), 0, 1, sc.y0 || 940, sc.y1 || 940)})`}>{rings.map(([r, c], i) => <circle key={i} cx={540} cy={940} r={r + (i > 3 ? Math.sin(f / 6 + i) * 3 : 0)} fill={c} />)}<path d={`M540 ${top - 30} L540 ${tip}`} stroke="#111" strokeWidth={16 / Math.sqrt(z)} strokeLinecap="round" /><path d={`M540 ${top - 30} L540 ${tip}`} stroke="#fff" strokeWidth={7 / Math.sqrt(z)} strokeDasharray={`${12 / z} ${10 / z}`} strokeDashoffset={-f * 1.5} /></g></Svg>{sc.i[0] && <Ico n={sc.i[0]} x={840} y={660} s={250 * sp(f, 8, 9)} r={Math.sin(f / 7) * 10} />}</>;
  },
  ask: ({ f, sc, p }) => (
    <><Rays f={f} c={p[3]} o={0.16} /><Ico n={sc.i[0]} x={540} y={900 - Math.abs(Math.sin(f / 7)) * 46} s={480 * sp(f, 0, 9)} r={Math.sin(f / 9) * 6} />
      {[["Speech balloon", 230, 1220], ["Red question mark", 850, 1200], [sc.i[1] || "Eyes", 860, 640]].map(([n, x, y], k) => <Ico key={k} n={n} x={x} y={y + Math.sin(f / 8 + k * 2) * 16} s={220 * sp(f, 8 + k * 5, 8)} r={Math.sin(f / 10 + k) * 12} />)}</>
  ),
};

const Head = ({ sc, f, first, p }) => {
  const from = first ? -20 : 4;
  if (!sc.t && sc.big === undefined) return null;
  const s = sp(f, from, 11), v = ease(lerp(f, from + 2, from + 26, 0, 1));
  const num = sc.big !== undefined ? (sc.big * v).toLocaleString("en-US", { useGrouping: ![1750, 2560, 1883, 2007].includes(sc.big), maximumFractionDigits: sc.dec || 0, minimumFractionDigits: sc.dec || 0 }) : "";
  const len = (sc.t || "").length, nl = sc.big !== undefined ? `${sc.pre || ""}${sc.big.toLocaleString("en-US")}${sc.suf || ""}`.length : 0;
  return (
    <div style={{ position: "absolute", top: 180, left: 60, right: 60, textAlign: "center", direction: "rtl", fontFamily: FONT, color: "#fff", fontWeight: 800, transform: `scale(${0.6 + 0.4 * s})`, opacity: Math.min(1, s * 1.4), textShadow: "0 6px 40px rgba(0,0,0,.6)" }}>
      {sc.big !== undefined && <div dir="ltr" style={{ fontSize: nl > 9 ? 134 : nl > 7 ? 160 : 214, lineHeight: 1.12, color: p[3], fontVariantNumeric: "tabular-nums" }}>{sc.pre || ""}{num}{sc.suf || ""}</div>}
      {sc.t && <div style={{ fontSize: sc.big !== undefined ? 70 : len < 15 ? 128 : len < 26 ? 104 : 86, lineHeight: 1.28 }}>{sc.t}</div>}
    </div>
  );
};

const Scene = ({ sc, i, pal }) => {
  const f = useCurrentFrame() - sc.start, d = sc.end - sc.start;
  if (f < 0 || f > d + 10) return null;
  const p = PAL[pal[i % pal.length]], g = ease(lerp(f, 0, 10, 0, 1)), first = i === 0, m = i % 3;
  const st = first ? {} : m === 0 ? { clipPath: `circle(${150 * g}% at 50% 50%)` } : m === 1 ? { transform: `translateY(${(1 - g) * 1920}px)` } : { transform: `translateX(${(1 - g) * -1080}px)` };
  const punch = d > 80 && f > d * 0.55 ? 1.07 : 1, zoom = punch + 0.04 * (f / d), shake = first && f < 12 ? Math.sin(f * 2.6) * (12 - f) : 0;
  const Lay = L[sc.l];
  return (
    <AbsoluteFill style={{ overflow: "hidden", ...st }}>
      <Back p={p} f={f} seed={i * 1.7} />
      <AbsoluteFill style={{ transform: `translateX(${shake}px) scale(${zoom})`, transformOrigin: "50% 49%" }}><Lay f={first ? f + 8 : f} d={d} sc={sc} p={p} /></AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,.42) 0%, transparent 27%, transparent 68%, rgba(0,0,0,.55) 100%)" }} />
      <Head sc={sc} f={f} first={first} p={p} />
    </AbsoluteFill>
  );
};

// A caption line is never wider than 940 of 1080 pixels: measured with the real font, then made smaller.
const LINE = 940, GAP = 20;
let pen;
const fit = (words, size) => {
  pen = pen || document.createElement("canvas").getContext("2d");
  pen.font = `800 ${size}px ${FONT}`;
  const text = words.reduce((n, w) => n + pen.measureText(w).width, 0), room = LINE - GAP * (words.length - 1);
  return text > room ? Math.floor((size * room) / text) : size;
};

const Captions = ({ scenes }) => {
  const frame = useCurrentFrame();
  const [wait] = useState(() => delayRender("caption font"));
  const [, ready] = useState(false);
  useEffect(() => { font.waitUntilDone().then(() => { ready(true); continueRender(wait); }); }, [wait]);
  const sc = [...scenes].reverse().find((x) => x.words.length && frame >= x.words[0][1] - 3) || scenes[0];
  if (!sc || !sc.words.length) return null;
  const groups = [];
  for (let k = 0; k < sc.words.length; k += 3) groups.push(sc.words.slice(k, k + 3));
  if (groups.length > 1 && groups[groups.length - 1].length === 1) { const x = groups.pop(); groups[groups.length - 1] = groups[groups.length - 1].concat(x); }
  const g = [...groups].reverse().find((x) => frame >= x[0][1] - 3) || groups[0];
  const s = spring({ frame: frame - g[0][1] + 4, fps: FPS, config: { damping: 13, stiffness: 210 } });
  const chars = g.map((w) => w[0]).join(" ").length;
  return (
    <div style={{ position: "absolute", top: 1480, left: 0, right: 0, display: "flex", justifyContent: "center", direction: "rtl", gap: GAP, fontFamily: FONT, fontWeight: 800, fontSize: fit(g.map((w) => w[0]), chars > 24 ? 62 : chars > 18 ? 74 : 86), transform: `scale(${0.82 + 0.18 * s})`, textShadow: "0 0 24px rgba(0,0,0,.95), 0 5px 10px rgba(0,0,0,.9)", whiteSpace: "nowrap" }}>
      {g.map(([w, a], k) => <span key={k} style={{ color: frame >= a - 1 && frame < (g[k + 1] ? g[k + 1][1] - 1 : 1e9) ? "#FFD23F" : "#fff" }}>{w}</span>)}
    </div>
  );
};

const Flash = ({ id, scenes, pal }) => (
  <AbsoluteFill style={{ backgroundColor: "#05060f" }}>
    {scenes.map((sc, i) => <Scene key={i} sc={sc} i={i} pal={pal} />)}
    <Captions scenes={scenes} />
    {id && <Audio src={staticFile(`flash/${id}.wav`)} />}
  </AbsoluteFill>
);
registerRoot(() => (
  <Composition id="Flash" component={Flash} width={1080} height={1920} fps={FPS} durationInFrames={30} defaultProps={{ id: "", frames: 30, scenes: [], pal: ["night"] }} calculateMetadata={({ props }) => ({ durationInFrames: props.frames })} />
));
