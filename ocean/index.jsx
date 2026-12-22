import React, { useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, Audio, Composition, continueRender, delayRender, interpolate, registerRoot, spring, staticFile, useCurrentFrame } from "remotion";
import { loadFont } from "@remotion/google-fonts/Alexandria";
import { createEngine } from "./engine";

loadFont("normal", { weights: ["500", "800"], subsets: ["arabic", "latin"] });
const FONT = "Alexandria", FPS = 30, GOLD = "#FFC24A";
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };

const Label = ({ sc, f, dur }) => {
  const first = sc.id === "surface", last = sc.id === "unseen";
  const from = first ? -14 : last ? Math.round(dur * 0.42) : 14;
  if (f < from || (!sc.big && !sc.text)) return null;
  const s = spring({ frame: f - from, fps: FPS, config: { damping: 15, stiffness: 120 } });
  const out = last ? 1 : interpolate(f, [dur - 6, dur], [1, 0], cl);
  const p = interpolate(f, [from, from + 26], [0, 1], cl);
  const n = sc.big ? Math.round(sc.big * (1 - (1 - p) ** 4)).toLocaleString("en-US") : sc.text;
  return (
    <div style={{ position: "absolute", top: 175, left: 0, right: 0, textAlign: "center", fontFamily: FONT, color: "#fff", opacity: out * Math.min(1, s), transform: `translateY(${(1 - s) * 50}px)`, direction: "rtl", textShadow: "0 4px 40px rgba(0,0,0,.85)" }}>
      {sc.name && <div style={{ fontSize: 50, fontWeight: 500, color: "#FFD27A" }}>{sc.name}</div>}
      <div style={{ fontSize: sc.big ? 200 : 112, fontWeight: 800, lineHeight: 1.22 }}><span dir={sc.big ? "ltr" : "rtl"}>{n}</span></div>
      {sc.unit && <div style={{ fontSize: 60, fontWeight: 500, lineHeight: 1.25 }}>{sc.unit}</div>}
    </div>
  );
};

const Captions = ({ scenes }) => {
  const frame = useCurrentFrame();
  const sc = [...scenes].reverse().find((x) => x.words.length && frame >= x.words[0][1] - 3);
  if (!sc) return null;
  const groups = [];
  for (let k = 0; k < sc.words.length;) { const n = k === 0 && sc.first ? sc.first : 3; groups.push(sc.words.slice(k, k + n)); k += n; }
  if (groups.length > 1 && groups[groups.length - 1].length === 1) {
    const x = groups.pop();
    groups[groups.length - 1] = groups[groups.length - 1].concat(x);
  }
  const g = [...groups].reverse().find((x) => frame >= x[0][1] - 3);
  if (!g || frame > sc.words[sc.words.length - 1][2] + 10) return null;
  const s = spring({ frame: frame - g[0][1] + 3, fps: FPS, config: { damping: 14, stiffness: 190 } });
  return (
    <div style={{ position: "absolute", top: 1470, left: 0, right: 0, display: "flex", justifyContent: "center", direction: "rtl", gap: 22, fontFamily: FONT, fontWeight: 800, fontSize: g.length > 3 ? 66 : 78, transform: `scale(${0.85 + 0.15 * s})`, opacity: s, textShadow: "0 0 26px rgba(0,0,0,.95), 0 4px 10px rgba(0,0,0,.9)" }}>
      {g.map(([w, a], k) => <span key={k} style={{ color: frame >= a - 1 && frame < (g[k + 1] ? g[k + 1][1] - 1 : 1e9) ? GOLD : "#fff" }}>{w}</span>)}
    </div>
  );
};

const plate = { position: "absolute", transform: "translateX(-50%)", whiteSpace: "nowrap", fontFamily: FONT, fontWeight: 800, fontSize: 40, lineHeight: 1.3, padding: "2px 20px 6px", borderRadius: 26, background: "rgba(2,3,14,.78)", color: GOLD, direction: "rtl", opacity: 0 };

const Ocean = ({ scenes }) => {
  const frame = useCurrentFrame();
  const canvas = useRef(null), engine = useRef(null), gauge = useRef(null), knob = useRef(null), marks = [useRef(null), useRef(null)];
  const [handle] = useState(() => delayRender("ocean", { timeoutInMilliseconds: 170000 }));
  const i = Math.max(0, scenes.findIndex((s) => frame >= s.start && frame < s.end));
  const sc = scenes[i], f = frame - sc.start, dur = sc.end - sc.start;

  useLayoutEffect(() => {
    if (!engine.current) engine.current = createEngine(canvas.current);
    const r = engine.current.draw(sc.id, f / FPS, dur / FPS, frame / FPS);
    marks.forEach((m, k) => {
      const q = r.marks[k];
      m.current.style.opacity = q ? q.o : 0;
      if (q) { m.current.textContent = q.text; m.current.style.left = `${q.x}px`; m.current.style.top = `${q.y + q.dy}px`; }
    });
    const y = Math.log10(1 + r.depth / 60) / Math.log10(1 + 10935 / 60);
    knob.current.style.top = `${y * 100}%`;
    knob.current.lastChild.textContent = `${Math.round(r.depth).toLocaleString("en-US")} م`;
    gauge.current.style.opacity = i === 0 ? Math.min(1, f / 20) : sc.id === "everest" ? Math.max(0, 1 - Math.max(0, f - dur * 0.25) / 8) : sc.id === "unseen" ? 0 : 1;
    continueRender(handle);
  }, [frame]);

  return (
    <AbsoluteFill style={{ backgroundColor: "#01060f", overflow: "hidden" }}>
      <canvas ref={canvas} width={1080} height={1920} style={{ width: 1080, height: 1920, display: "block" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,6,18,.66) 0%, rgba(0,6,18,0) 32%, rgba(0,6,18,0) 66%, rgba(0,6,18,.6) 100%)" }} />
      <div ref={gauge} style={{ position: "absolute", left: 46, top: 620, height: 760, width: 6, borderRadius: 3, background: "linear-gradient(180deg, #7fe9ff, #0d3b66)", opacity: 0 }}>
        <div ref={knob} style={{ position: "absolute", left: -9, width: 24, height: 24, marginTop: -12, borderRadius: 12, background: GOLD, boxShadow: "0 0 18px rgba(255,194,74,.8)" }}>
          <div style={{ position: "absolute", left: 38, top: -10, whiteSpace: "nowrap", fontFamily: FONT, fontWeight: 800, fontSize: 34, color: "#fff", direction: "rtl", textShadow: "0 2px 12px #000" }} />
        </div>
      </div>
      {marks.map((m, k) => <div key={k} ref={m} style={plate} />)}
      <Label sc={sc} f={f} dur={dur} />
      <Captions scenes={scenes} />
      <Audio src={staticFile("ocean/mix.wav")} />
    </AbsoluteFill>
  );
};

const demo = { frames: 30, scenes: [{ id: "surface", say: "", start: 0, end: 30, words: [] }] };
registerRoot(() => (
  <Composition id="Ocean" component={Ocean} width={1080} height={1920} fps={FPS} durationInFrames={30} defaultProps={demo} calculateMetadata={({ props }) => ({ durationInFrames: props.frames })} />
));
