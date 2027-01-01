// People of the street in the look of the house of Abu Farhan (draw/house.js): one body, many persons. Feet at 0, top of the head at about -750, like the father.
// New person = one line in CAST: kind shirt | jacket | dish (+ top, legs), hair curly | flat | side | none (+ hc), mous thin | thick, beard 0..1 (1 = to the floor), cap (white skullcap), specs, old, slim, bag, tie, towel.
// Options while acting are those of the father: look, up, blink, wide, brow, talk, tilt, arm [x y  x y  x y], arm2; "stamp" = 0..1 the red stamp on the forehead.
const { kit } = require("./house.js"), INK = "#15110f", SK = "#d9a273", TAU = Math.PI * 2;
const CAST = {
  hamni: { kind: "jacket", top: "#f08a24", legs: "#2d3550", hair: "curly", mous: "thin", slim: 0.88, sleepy: 0.3 },
  clerk: { kind: "shirt", top: "#a58d63", legs: "#4a3b2b", hair: "side", hc: "#6b6560", mous: "thick", specs: 1, pens: 1 },
  grandpa: { kind: "dish", top: "#e9e6da", hair: "side", hc: "#e8e6e0", mous: "thick", mc: "#f1efe8", beard: 0.12, cap: 1, old: 1, slim: 0.74, sk: "#cf9a6e" },
  driver: { kind: "shirt", top: "#3f8fbf", legs: "#3a3f4a", hair: "flat", mous: "thick", towel: 1, open: 1 },
  beard: { kind: "shirt", top: "#f4f4ef", legs: "#6f7480", hair: "flat", hc: "#ecebe6", mous: "thick", mc: "#ecebe6", beard: 1, old: 1, slim: 0.82, tie: 1 },
  beard2: { kind: "shirt", top: "#c9584f", legs: "#3a3f4a", hair: "side", hc: "#ecebe6", mous: "thick", mc: "#ecebe6", beard: 0.62, old: 1, slim: 0.9 },
  beard3: { kind: "dish", top: "#9fb7c9", hair: "flat", hc: "#dcdad2", mous: "thick", mc: "#dcdad2", beard: 0.8, old: 1, slim: 0.92, sk: "#c98f62" },
  rider: { kind: "shirt", top: "#4aa35b", legs: "#2d3550", hair: "flat", hc: "#2a1d16", slim: 0.9, bag: 1 },
};
const man = (x, p0, o) => { const p = o.dish ? { ...p0, top: o.dish } : p0;
  const { P, E, arm, eyes, mouth } = kit(x), sk = p.sk || SK, hc = p.hc || "#1d1715", mc = p.mc || "#1d1715", b = p.slim || 1;
  if (p.kind === "dish") {
    for (const k of [-1, 1]) { P(`M${k * 44 - 24} -40 L${k * 44 - 24} 6 L${k * 44 + 24} 6 L${k * 44 + 24} -40 Z`, sk); P(`M${k * 50 - 44} 22 C${k * 50 - 44} -10 ${k * 50 + 44} -10 ${k * 50 + 44} 22 Z`, "#6b4423"); }
    P(`M${-92 * b} -452 C${-150 * b} -420 ${-166 * b} -250 ${-146 * b} -26 L${146 * b} -26 C${166 * b} -250 ${150 * b} -420 ${92 * b} -452 Z`, p.top); P("M0 -440 L0 -330", null, 6); for (const y of [-408, -372]) E(14, y, 5, 5, INK, 0);
  } else {
    for (const k of [-1, 1]) { P(`M${k * 42 - 36} -210 L${k * 46 - 32} -4 L${k * 46 + 32} -4 L${k * 42 + 36} -210 Z`, p.legs); P(`M${k * 54 - 46} 20 C${k * 54 - 46} -16 ${k * 54 + 46} -16 ${k * 54 + 46} 20 Z`, p.kind === "jacket" ? "#f2f2f2" : "#2a211b"); }
    P(`M${-86 * b} -452 C${-146 * b} -430 ${-142 * b} -270 ${-128 * b} -176 L${128 * b} -176 C${142 * b} -270 ${146 * b} -430 ${86 * b} -452 Z`, p.top);
    if (p.kind === "jacket") { P("M0 -430 L0 -180", null, 7); for (const k of [-1, 1]) P(`M${k * 62 * b} -446 C${k * 96 * b} -400 ${k * 104 * b} -300 ${k * 96 * b} -184`, null, 0), (x.lineWidth = 9, x.strokeStyle = "#fff", x.stroke()); }
    else { P("M0 -420 L0 -180", null, 5); for (const y of [-380, -320, -260]) E(0, y, 5, 5, INK, 0); P("M44 -372 L98 -372 L98 -306 L44 -306 Z", null, 5); if (p.pens) P("M58 -400 L62 -372 M76 -402 L76 -372 M90 -398 L88 -372", null, 7); }
    if (p.tie) P("M-14 -430 L14 -430 L10 -402 L20 -300 L0 -276 L-20 -300 L-10 -402 Z", "#2a5fae", 6);
  }
  arm(o.arm2 || [-112 * b, -404, -196 * b, -300, -126 * b, -226], p.top, sk, 52, 27);
  if (p.towel) P("M-74 -466 C-96 -400 -96 -330 -84 -270 L-44 -270 C-52 -340 -46 -400 -24 -436 L24 -436 C46 -400 52 -340 44 -270 L84 -270 C96 -330 96 -400 74 -466 Z", "#fff", 7);
  P("M-44 -474 L44 -474 L38 -424 Q0 -404 -38 -424 Z", sk);
  if (p.kind === "jacket") P("M-58 -452 L-46 -486 L0 -462 L46 -486 L58 -452 Q0 -410 -58 -452 Z", p.top, 7);
  x.save(); x.translate(0, -470); x.rotate(o.tilt || 0); x.translate(0, 470);
  for (const k of [-1, 1]) E(k * 108, -566, 21, 31, sk);
  P("M-104 -640 C-110 -716 110 -716 104 -640 L106 -540 C98 -448 -98 -448 -106 -540 Z", sk);
  if (p.hair === "flat") P("M-110 -612 C-130 -752 -20 -752 28 -742 C118 -746 130 -668 110 -608 C96 -660 58 -680 10 -674 C-48 -670 -90 -670 -110 -612 Z", hc);
  if (p.hair === "side") for (const k of [-1, 1]) P(`M${k * 110} -592 C${k * 132} -672 ${k * 96} -694 ${k * 78} -684 C${k * 92} -650 ${k * 94} -622 ${k * 96} -592 Z`, hc, 6);
  if (p.hair === "curly") { const C = [[-104, -622, 30], [-112, -664, 36], [-84, -706, 40], [-40, -734, 42], [10, -742, 42], [58, -728, 42], [96, -694, 38], [112, -650, 34], [104, -614, 26], [-60, -676, 38], [-14, -694, 40], [34, -690, 40], [74, -668, 34], [-88, -652, 28]]; for (const [X, Y, r] of C) E(X, Y, r + 7, r + 7, INK, 0); for (const [X, Y, r] of C) E(X, Y, r, r, hc, 0); x.strokeStyle = "#4a3b36"; x.lineWidth = 5; for (const [X, Y, r] of C.slice(1, 9)) { x.beginPath(); x.arc(X, Y, r * 0.55, 0.4, 3.6); x.stroke(); } }
  if (p.cap) { x.save(); if (o.stamp != null || o.bare) { x.translate(0, -44); x.rotate(0.05); } P("M-96 -650 C-96 -744 96 -744 96 -650 Q0 -676 -96 -650 Z", "#fff"); P("M-70 -690 Q0 -716 70 -690 M-84 -670 Q0 -698 84 -670", null, 4); x.restore(); }  // "bare" = pushed back, the forehead is free
  const ex = { look: o.look ?? 0.5, up: o.up, blink: o.blink, lid: o.wide ? null : sk, shut: p.sleepy ?? 0.15 };
  if (o.stamp) { x.save(); x.globalAlpha = Math.min(1, o.stamp); x.translate(2, -667); x.rotate(-0.07); x.strokeStyle = "#d4161f"; x.fillStyle = "#d4161f"; x.lineWidth = 6; x.beginPath(); x.ellipse(0, 0, 70, 25, 0, 0, TAU); x.stroke(); x.textAlign = "center"; x.direction = "rtl"; x.textBaseline = "middle"; x.font = "34px S"; x.fillText("عايش", 0, -3); x.restore(); }
  eyes(4, -590, 38, ex);
  if (o.cross) for (const k of [-1, 1]) { E(4 + k * 38, -590, 24, 27, "#fff", 6); E(4 + k * 38 - k * 9, -603, 8, 9, INK, 0); }
  for (const k of [-1, 1]) { x.beginPath(); x.moveTo(4 + k * 14, -632 + (o.brow || 0) * -k); x.lineTo(4 + k * 68, -638 + (o.brow || 0) * k); x.lineWidth = p.old ? 13 : 15; x.strokeStyle = mc; x.stroke(); }
  if (p.old) P("M-62 -556 Q-48 -546 -36 -552 M70 -556 Q56 -546 44 -552 M-78 -520 Q-66 -508 -70 -494 M84 -520 Q72 -508 76 -494", null, 4);
  if (p.specs) { for (const k of [-1, 1]) { x.beginPath(); x.ellipse(4 + k * 38, -574, 33, 27, 0, 0, TAU); x.fillStyle = "rgba(210,235,255,.28)"; x.fill(); x.lineWidth = 7; x.strokeStyle = INK; x.stroke(); } P("M-98 -578 L-68 -576 M78 -576 L106 -578", null, 7); }
  if (p.beard) { const L = 470 * p.beard, w = 92 + 20 * p.beard, d = 10 * Math.sin((o.t || 0) * 2.2); P(`M-100 -548 C-112 -470 ${-w} ${-430 + L * 0.2} ${-w * 0.8 + d} ${-440 + L * 0.7} C${-w * 0.5 + d} ${-440 + L} ${-20 + d} ${-400 + L} ${d * 1.4} ${-452 + L * 1.02 + 30} C${22 + d} ${-400 + L} ${w * 0.5 + d} ${-440 + L} ${w * 0.8 + d} ${-440 + L * 0.7} C${w} ${-430 + L * 0.2} 112 -470 100 -548 C70 -500 -70 -500 -100 -548 Z`, mc); if (L > 150) for (const a of [-40, 0, 40]) P(`M${a} -440 Q${a + d} ${-440 + L * 0.4} ${a * 0.8 + d} ${-440 + L * 0.78}`, null, 4); }
  P("M0 -572 C-18 -542 -16 -530 8 -528 C30 -528 34 -542 20 -550", sk, 6);
  mouth(4, -484, 30, o.talk ?? 0);
  if (p.mous === "thick") P("M4 -522 C-32 -538 -70 -514 -78 -484 C-50 -496 -30 -494 4 -498 C40 -494 62 -496 88 -484 C80 -514 42 -538 4 -522 Z", mc, 5);
  if (o.grow) { const g = 120 * o.grow; P(`M-96 -540 C-96 -470 -70 ${-436 + g * 0.3} 0 ${-440 + g} C70 ${-436 + g * 0.3} 96 -470 104 -540 C70 -490 60 -470 40 -462 Q4 -440 -36 -462 C-60 -470 -70 -490 -96 -540 Z`, "#ecebe6", 6); mouth(4, -484, 30, o.talk ?? 0); }  // the first white beard
  if (p.mous === "thin") P("M4 -516 C-20 -526 -48 -514 -56 -500 C-36 -506 -16 -504 4 -506 C26 -504 46 -506 64 -500 C56 -514 28 -526 4 -516 Z", mc, 4);
  x.restore();
  arm(o.arm || [112 * b, -404, 196 * b, -300, 126 * b, -226], p.top, sk, 52, 27);
  if (p.bag) { P("M-96 -440 L60 -240", null, 12); P("M40 -262 L170 -262 L170 -150 L40 -150 Z", "#7a4f2b", 7); }
};
module.exports = Object.fromEntries(Object.entries(CAST).map(([n, p]) => [n, (x, o) => man(x, p, o)]));
