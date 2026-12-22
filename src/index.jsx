import React from "react";
import { AbsoluteFill, Audio, Composition, interpolate, registerRoot, staticFile, useCurrentFrame } from "remotion";
import { loadFont } from "@remotion/google-fonts/Lalezar";
import { ART, CREAM, FONT, INK, YEL, sp } from "./Art";

loadFont("normal", { weights: ["400"], subsets: ["arabic", "latin"] });

const dark = (hex) => {
  const n = parseInt(hex.slice(1), 16);
  return (0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255)) < 110;
};

const Big = ({ f, n, unit, bg }) => {
  const v = Math.round(interpolate(f, [5, 24], [0, n], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const s = sp(f, 3) * (1 + 0.14 * Math.max(0, 1 - Math.abs(f - 26) / 5));
  return (
    <div style={{ position: "absolute", top: 170, left: 0, right: 0, display: "flex", direction: "rtl", justifyContent: "center", alignItems: "baseline", gap: 28, fontFamily: FONT, color: dark(bg) ? CREAM : INK, transform: `scale(${s})` }}>
      <span style={{ fontSize: 270, lineHeight: 1 }}>{v}</span>
      <span style={{ fontSize: 112, lineHeight: 1 }}>{unit}</span>
    </div>
  );
};

const Scene = ({ sc, i }) => {
  const f = useCurrentFrame() - sc.start;
  const d = sc.end - sc.start;
  if (f < 0 || f > d + 12) return null;
  const Art = ART[sc.art];
  const spots = ["50% 50%", "15% 40%", "85% 60%", "50% 90%"];
  const wipe = i === 0 ? undefined : `circle(${interpolate(f, [0, 10], [0, 150], { extrapolateRight: "clamp" })}% at ${spots[i % 4]})`;
  const mid = d / 2;
  const punch = d > 70 && f > mid;
  const zoom = punch ? 1.08 + 0.03 * ((f - mid) / mid) : 1 + 0.03 * (f / d);
  return (
    <AbsoluteFill style={{ backgroundColor: sc.bg, clipPath: wipe }}>
      <AbsoluteFill style={{ transform: `scale(${zoom})`, transformOrigin: "50% 50%" }}>
        <svg viewBox="0 0 1080 1920" width={1080} height={1920}><Art f={f} d={d} /></svg>
      </AbsoluteFill>
      {sc.big !== undefined && <Big f={f} n={sc.big} unit={sc.unit} bg={sc.bg} />}
    </AbsoluteFill>
  );
};

const Captions = ({ scenes }) => {
  const frame = useCurrentFrame();
  const sc = [...scenes].reverse().find((s) => frame >= s.start) || scenes[0];
  let words = sc.words;
  if (!words.length) {
    const list = sc.say.split(" ");
    const step = (sc.end - sc.start) / list.length;
    words = list.map((w, k) => [w, sc.start + k * step, sc.start + (k + 1) * step]);
  }
  const groups = [];
  for (let k = 0; k < words.length; k += 3) groups.push(words.slice(k, k + 3));
  if (groups.length > 1 && groups[groups.length - 1].length === 1) {
    const last = groups.pop();
    groups[groups.length - 1] = groups[groups.length - 1].concat(last);
  }
  const g = [...groups].reverse().find((x) => frame >= x[0][1] - 2);
  if (!g) return null;
  const s = 0.75 + 0.25 * sp(frame - g[0][1] + 2, 0, 12);
  return (
    <div style={{ position: "absolute", top: 1390, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
      <div style={{ direction: "rtl", display: "flex", gap: 24, padding: "18px 44px 14px", borderRadius: 34, backgroundColor: INK, transform: `scale(${s})`, fontFamily: FONT, fontSize: g.length > 3 ? 78 : 92, lineHeight: 1.25, whiteSpace: "nowrap" }}>
        {g.map(([w, a], k) => {
          const next = g[k + 1] ? g[k + 1][1] : Infinity;
          return <span key={k} style={{ color: frame >= a && frame < next ? YEL : "#fff" }}>{w}</span>;
        })}
      </div>
    </div>
  );
};

const Short = ({ scenes }) => (
  <AbsoluteFill style={{ backgroundColor: INK }}>
    {scenes.map((sc, i) => <Scene key={i} sc={sc} i={i} />)}
    <Captions scenes={scenes} />
    <Audio src={staticFile("mix.wav")} />
  </AbsoluteFill>
);

registerRoot(() => (
  <Composition
    id="Short"
    component={Short}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={900}
    defaultProps={{ frames: 900, scenes: [] }}
    calculateMetadata={({ props }) => ({ durationInFrames: props.frames })}
  />
));
