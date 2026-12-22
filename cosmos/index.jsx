import React, { useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, Audio, Composition, continueRender, delayRender, interpolate, registerRoot, spring, staticFile, useCurrentFrame } from "remotion";
import { loadFont } from "@remotion/google-fonts/Alexandria";
import { createEngine, loadTextures } from "./engine";

loadFont("normal", { weights: ["500", "800"], subsets: ["arabic", "latin"] });
const FONT = "Alexandria", FPS = 30;
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };

const Label = ({ sc, f, dur }) => {
  const last = sc.id === "home";
  const T = Math.min(1.9 * FPS, 0.62 * dur);
  const from = sc.id === "earth" ? -14 : last ? 34 : T * 0.45;
  const s = spring({ frame: f - from, fps: FPS, config: { damping: 15, stiffness: 120 } });
  const out = last ? 1 : interpolate(f, [dur - 6, dur], [1, 0], cl);
  if (f < from || (!sc.big && !sc.text)) return null;
  const p = interpolate(f, [from, from + 26], [0, 1], cl);
  const n = sc.big ? Math.round(sc.big * (1 - (1 - p) ** 4)).toLocaleString("en-US") : sc.text;
  const long = String(n).length > 7;
  return (
    <div style={{ position: "absolute", top: 175, left: 0, right: 0, textAlign: "center", fontFamily: FONT, color: "#fff", opacity: out * Math.min(1, s), transform: `translateY(${(1 - s) * 50}px)`, direction: "rtl", textShadow: "0 4px 40px rgba(0,0,0,.85)" }}>
      {sc.name && <div style={{ fontSize: 50, fontWeight: 500, color: "#FFD27A" }}>{sc.name}</div>}
      <div style={{ fontSize: last ? 230 : String(n).length > 10 ? 116 : String(n).length > 10 ? 116 : String(n).length > 10 ? 116 : long ? 138 : 200, fontWeight: 800, lineHeight: 1.22, letterSpacing: 0 }}>
        <span dir={sc.big ? "ltr" : "rtl"}>{sc.approx ? "~" : ""}{n}{sc.plus ? "+" : ""}</span>
      </div>
      <div style={{ fontSize: 60, fontWeight: 500, lineHeight: 1.25 }}>{sc.unit}</div>
    </div>
  );
};

const Captions = ({ scenes }) => {
  const frame = useCurrentFrame();
  const sc = [...scenes].reverse().find((x) => x.words.length && frame >= x.words[0][1] - 3);
  if (!sc) return null;
  const groups = [];
  for (let k = 0; k < sc.words.length; k += 3) groups.push(sc.words.slice(k, k + 3));
  if (groups.length > 1 && groups[groups.length - 1].length === 1) {
    const x = groups.pop();
    groups[groups.length - 1] = groups[groups.length - 1].concat(x);
  }
  const g = [...groups].reverse().find((x) => frame >= x[0][1] - 3);
  const end = sc.words[sc.words.length - 1][2] + 10;
  if (!g || frame > end) return null;
  const s = spring({ frame: frame - g[0][1] + 3, fps: FPS, config: { damping: 14, stiffness: 190 } });
  return (
    <div style={{ position: "absolute", top: 1470, left: 0, right: 0, display: "flex", justifyContent: "center", direction: "rtl", gap: 22, fontFamily: FONT, fontWeight: 800, fontSize: g.length > 3 ? 66 : 78, transform: `scale(${0.85 + 0.15 * s})`, opacity: s, textShadow: "0 0 26px rgba(0,0,0,.95), 0 4px 10px rgba(0,0,0,.9)" }}>
      {g.map(([w, a], k) => <span key={k} style={{ color: frame >= a - 1 && frame < (g[k + 1] ? g[k + 1][1] - 1 : 1e9) ? "#FFC24A" : "#fff" }}>{w}</span>)}
    </div>
  );
};

const Cosmos = ({ scenes }) => {
  const frame = useCurrentFrame();
  const canvas = useRef(null), mark = useRef(null), flash = useRef(null), stage = useRef(null), engine = useRef(null);
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender("textures", { timeoutInMilliseconds: 170000 }));
  const i = Math.max(0, scenes.findIndex((s) => frame >= s.start && frame < s.end));
  const sc = scenes[i], f = frame - sc.start, dur = sc.end - sc.start;

  useLayoutEffect(() => {
    loadTextures(staticFile).then((t) => {
      engine.current = createEngine(canvas.current, t);
      setReady(true);
    }).catch((e) => { throw e; });
  }, []);

  useLayoutEffect(() => {
    if (!ready) return;
    const r = engine.current.draw(sc.id, f / FPS, dur / FPS, frame / FPS);
    const m = mark.current;
    if (r.mark && sc.prev) {
      m.style.opacity = r.mark.o;
      m.style.left = `${r.mark.x}px`;
      m.style.top = `${r.mark.y}px`;
      m.firstChild.style.width = m.firstChild.style.height = `${r.mark.r * 2}px`;
      m.lastChild.style.top = `${r.mark.r + 10}px`;
    } else m.style.opacity = 0;
    flash.current.style.opacity = r.flash || 0;
    const k = (r.shake || 0) * 13;
    stage.current.style.transform = `translate(${Math.sin(frame * 2.7) * k}px, ${Math.cos(frame * 3.4) * k}px) scale(${1 + k * 0.0022})`;
    continueRender(handle);
  }, [ready, frame]);

  return (
    <AbsoluteFill style={{ backgroundColor: "#02030a", overflow: "hidden" }}>
      <div ref={stage} style={{ position: "absolute", inset: 0 }}>
        <canvas ref={canvas} width={1080} height={1920} style={{ width: 1080, height: 1920, display: "block" }} />
        <div ref={mark} style={{ position: "absolute", width: 0, height: 0, opacity: 0 }}>
          <div style={{ position: "absolute", transform: "translate(-50%,-50%)", border: "4px solid #FFC24A", borderRadius: "50%", boxShadow: "0 0 18px rgba(255,194,74,.7)" }} />
          <div style={{ position: "absolute", transform: "translateX(-50%)", whiteSpace: "nowrap", fontFamily: FONT, fontWeight: 800, fontSize: 40, lineHeight: 1.3, padding: "2px 20px 6px", borderRadius: 26, background: "rgba(2,3,14,.78)", color: "#FFC24A", textShadow: "0 2px 14px #000, 0 0 6px #000", direction: "rtl" }}>{sc.prev || ""}</div>
        </div>
      </div>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,10,.72) 0%, rgba(0,0,10,0) 34%, rgba(0,0,10,0) 66%, rgba(0,0,10,.6) 100%)" }} />
      <div ref={flash} style={{ position: "absolute", inset: 0, backgroundColor: "#FFF4E0", opacity: 0 }} />
      <Label sc={sc} f={f} dur={dur} />
      <Captions scenes={scenes} />
      <Audio src={staticFile("cosmos/mix.wav")} />
    </AbsoluteFill>
  );
};

const demo = { frames: 30, scenes: [{ id: "earth", say: "", start: 0, end: 30, words: [] }] };
registerRoot(() => (
  <Composition id="Cosmos" component={Cosmos} width={1080} height={1920} fps={FPS} durationInFrames={30} defaultProps={demo} calculateMetadata={({ props }) => ({ durationInFrames: props.frames })} />
));
