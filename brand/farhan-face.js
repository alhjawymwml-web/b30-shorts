// Abu Farhan's face drawn by our own code, sharp at any size: node brand/farhan-face.js OUTDIR [boom,calm,half,laugh,boom-cut,calm-cut]  -> face-NAME.png (1600 x 1600; -cut = without the ground, for the banner)
const { createCanvas } = require("@napi-rs/canvas"), fs = require("fs"), [OUT, LIST = "boom,calm,half,laugh,boom-cut,calm-cut"] = process.argv.slice(2), INK = "#1d120f";
const mix = (a, b, k) => "#" + [1, 3, 5].map((i) => Math.round(parseInt(a.slice(i, i + 2), 16) * (1 - k) + parseInt(b.slice(i, i + 2), 16) * k).toString(16).padStart(2, "0")).join("");
function make(name) {
  const Z = 2, c = createCanvas(800 * Z, 800 * Z), x = c.getContext("2d"); x.scale(Z, Z); x.lineJoin = x.lineCap = "round";
  const P = (q, close = 1) => { x.beginPath(); x.moveTo(q[0][0], q[0][1]); for (const p of q.slice(1)) p.length === 2 ? x.lineTo(...p) : p.length === 4 ? x.quadraticCurveTo(...p) : x.bezierCurveTo(...p); if (close) x.closePath(); };
  const D = (q, fill, lw = 8, shade) => { P(q); x.fillStyle = fill; x.fill(); if (shade) { x.save(); x.clip(); shade(); x.restore(); P(q); } if (lw) { x.strokeStyle = INK; x.lineWidth = lw; x.stroke(); } };
  const L = (q, lw = 6, col = INK) => { P(q, 0); x.strokeStyle = col; x.lineWidth = lw; x.stroke(); }, E = (X, Y, a, b, fill, lw = 8, r = 0) => { x.beginPath(); x.ellipse(X, Y, a, b, r, 0, 7); if (fill) { x.fillStyle = fill; x.fill(); } if (lw) { x.strokeStyle = INK; x.lineWidth = lw; x.stroke(); } };
  const rays = (a, b, n = 16) => { x.fillStyle = a; x.fillRect(0, 0, 800, 800); x.fillStyle = b; for (let i = 0; i < n; i++) { const q = ((i + 0.25) / n) * Math.PI * 2, d = Math.PI / n; x.beginPath(); x.moveTo(400, 420); x.lineTo(400 + Math.cos(q) * 900, 420 + Math.sin(q) * 900); x.lineTo(400 + Math.cos(q + d) * 900, 420 + Math.sin(q + d) * 900); x.fill(); } };
  const puff = (X, Y, s, k) => { x.save(); x.translate(X, Y); x.scale(s * k, s); const B = [[0, 0, 24], [40, -24, 36], [96, -36, 50], [152, -8, 42], [108, 18, 42], [54, 14, 32]]; x.strokeStyle = INK; x.lineWidth = 15 / s; for (const [a, b, r] of B) { x.beginPath(); x.arc(a, b, r, 0, 7); x.stroke(); } for (const [a, b, r] of B) { x.beginPath(); x.arc(a, b, r, 0, 7); x.fillStyle = "#fff"; x.fill(); } x.save(); x.beginPath(); for (const [a, b, r] of B) { x.moveTo(a + r, b); x.arc(a, b, r, 0, 7); } x.clip(); x.fillStyle = "#dfe6ea"; x.beginPath(); x.ellipse(90, 52, 120, 34, 0, 0, 7); x.fill(); x.restore(); x.restore(); };
  // the whole head for one mood; 0 = calm brown, 1 = red
  const head = (m) => {
    const red = { boom: 1, calm: 0, laugh: 0.12 }[m], skin = mix("#cf8f63", "#ee3b2c", red), dark = mix("#b57549", "#c4231c", red), light = mix("#e0a679", "#ff6a55", red), hair = "#8f9499", hair2 = "#74797e";
    for (const k of [-1, 1]) { x.save(); x.translate(400 + k * 208, 452); x.scale(k, 1); D([[-20, -62], [30, -84, 58, -30], [66, 20, 34, 62], [8, 88, -20, 66]], k > 0 ? dark : skin, 8); L([[8, -34], [36, -22, 26, 14], [18, 34, 2, 40]], 6); x.restore(); }
    // neck and collar
    D([[70, 830], [96, 735, 210, 712], [300, 694, 330, 660], [470, 660], [500, 694, 590, 712], [704, 735, 730, 830]], "#fbf5e6", 8, () => { x.fillStyle = "#e5dbc4"; P([[560, 680], [690, 730, 720, 840], [820, 840], [820, 660]]); x.fill(); });
    D([[322, 690], [340, 750, 392, 776], [400, 800], [408, 776], [460, 750, 478, 690]], dark, 0); D([[318, 672], [316, 742, 392, 780], [376, 806, 356, 800], [280, 760, 290, 690]], "#fffaf0", 8); D([[482, 672], [484, 742, 408, 780], [424, 806, 444, 800], [520, 760, 510, 690]], "#e9dfc9", 8);
    const jaw = m === "boom" ? 34 : m === "laugh" ? 12 : 0, face = [[208, 330], [196, 470, 214, 560], [236, 672 + jaw, 340, 712 + jaw], [400, 734 + jaw, 460, 712 + jaw], [564, 672 + jaw, 586, 560], [604, 470, 592, 330], [570, 210, 400, 206], [230, 210, 208, 330]];
    D(face, skin, 9, () => {
      x.fillStyle = dark; P([[548, 250], [576, 480, 500, 760], [660, 760], [660, 250]]); x.fill(); x.fillStyle = light; P([[214, 330], [204, 470, 222, 560], [240, 520, 236, 440], [236, 380, 250, 330]]); x.fill();
      if (m !== "boom") for (const k of [-1, 1]) { const g = x.createRadialGradient(400 + k * 128, 520, 4, 400 + k * 128, 520, 66); g.addColorStop(0, "#e2563bcc"); g.addColorStop(1, "#e2563b00"); x.fillStyle = g; x.fillRect(0, 380, 800, 260); }
    });
    for (const k of [-1, 1]) { x.save(); x.translate(400 + k * 194, 392); x.scale(k, 1); D([[-22, -74], [14, -78], [14, 34], [6, 60, -8, 66], [-20, 20, -22, -74]], k > 0 ? hair2 : hair, 7); x.restore(); }
    if (m === "boom") { D([[222, 312], [236, 224, 400, 216], [564, 224, 578, 312], [480, 268, 400, 268], [320, 268, 222, 312]], skin, 0); x.fillStyle = light; x.beginPath(); x.ellipse(322, 262, 46, 20, -0.35, 0, 7); x.fill(); }
    // skullcap
    x.save(); if (m === "boom") { x.translate(452, 112); x.rotate(0.24); x.scale(0.9, 0.9); x.translate(-400, -210); }
    D([[196, 332], [186, 92, 400, 88], [614, 92, 604, 332], [500, 282, 400, 282], [300, 282, 196, 332]], "#fff", 9, () => { x.fillStyle = "#dbe0e6"; P([[540, 110], [612, 200, 596, 350], [700, 350], [700, 90]]); x.fill(); x.strokeStyle = "#cfd5dc"; x.lineWidth = 5; for (const q of [0, 1]) { x.beginPath(); x.moveTo(190, 304 - q * 28); x.quadraticCurveTo(400, 212 - q * 28, 610, 304 - q * 28); x.stroke(); } x.setLineDash([3, 15]); for (let q = 0; q < 5; q++) { x.beginPath(); x.moveTo(210, 246 - q * 26); x.quadraticCurveTo(400, 158 - q * 26, 590, 246 - q * 26); x.stroke(); } x.setLineDash([]); });
    if (m === "boom") D([[196, 332], [300, 282, 400, 282], [500, 282, 604, 332], [510, 352, 400, 352], [290, 352, 196, 332]], "#b9c0c8", 9); x.restore();
    // eyes and eyebrows
    const wide = m === "boom", lid = { boom: -1, calm: 0.46, laugh: 9 }[m];
    for (const k of [-1, 1]) {
      const X = 400 + k * 92, Y = 432, a = wide ? 62 : 56, b = wide ? 60 : 44;
      if (lid === 9) L([[X - 46, Y + 10], [X, Y - 44, X + 46, Y + 10]], 11);
      else { E(X, Y, a, b, "#fff", 0); const px = X + (wide ? -k * 10 : k < 0 ? 12 : 12), py = Y + (wide ? 4 : 6); E(px, py, wide ? 15 : 22, wide ? 15 : 22, "#1d120f", 0); E(px - 6, py - 7, wide ? 4 : 7, wide ? 4 : 7, "#fff", 0);
        if (!wide) { const ly = Y - b + 2 * b * (k > 0 ? lid - 0.2 : lid), lw = a * Math.sqrt(1 - ((ly - Y) / b) ** 2); x.save(); x.beginPath(); x.ellipse(X, Y, a, b, 0, 0, 7); x.clip(); x.fillStyle = dark; x.fillRect(X - 70, Y - 60, 140, ly - Y + 60); x.restore(); E(X, Y, a, b, null, 7); L([[X - lw, ly], [X + lw, ly]], 9); } else E(X, Y, a, b, null, 8); }
      L([[X - 48, Y + 58], [X, Y + 80, X + 48, Y + 56]], 5, mix(dark, INK, 0.35)); if (m === "laugh") L([[X + k * 66, Y - 8], [X + k * 84, Y - 20]], 6), L([[X + k * 68, Y + 10], [X + k * 90, Y + 12]], 6);
      x.save(); x.translate(X, wide ? 348 : m === "laugh" ? 346 : k > 0 ? 352 : 374); x.scale(k, 1); x.rotate(wide ? -0.36 : m === "laugh" ? 0.1 : k > 0 ? -0.02 : 0.0); D([[-68, 20], [-76, -14, -48, -22], [10, -46, 78, -20], [96, -8, 82, 10], [30, -2, -20, 24], [-54, 40, -68, 20]], hair, 7, () => { x.strokeStyle = hair2; x.lineWidth = 5; for (const q of [-30, 6, 42]) { x.beginPath(); x.moveTo(q, 30); x.quadraticCurveTo(q + 6, 0, q + 24, -16); x.stroke(); } }); x.restore();
    }
    if (wide) { L([[378, 372], [388, 396, 376, 418]], 7); L([[422, 372], [412, 396, 424, 418]], 7); } else L([[330, 312], [400, 296, 470, 312]], 5, dark);
    // mouth
    if (m === "boom") D([[276, 610], [300, 570, 400, 574], [500, 570, 524, 610], [536, 700, 470, 730], [400, 748, 330, 730], [264, 700, 276, 610]], "#43070a", 9, () => { x.fillStyle = "#fff"; x.fillRect(250, 560, 300, 58); L([[250, 618], [550, 618]], 6); for (const q of [340, 380, 420, 460]) L([[q, 560], [q, 616]], 4); E(400, 742, 88, 52, "#ff8a8a", 6); });
    if (m === "laugh") D([[282, 588], [400, 622, 518, 588], [512, 690, 400, 700], [288, 690, 282, 588]], "#43070a", 9, () => { x.fillStyle = "#fff"; P([[270, 570], [400, 612, 530, 570], [530, 606], [400, 646, 270, 606]]); x.fill(); E(400, 706, 76, 44, "#e8606a", 0); });
    if (m === "calm") L([[352, 652], [402, 662, 452, 642]], 8);
    const up = m === "boom" ? -10 : 0, tip = m === "laugh" ? -46 : m === "boom" ? 20 : 12;
    D([[400, 540 + up], [330, 512 + up, 278, 562 + up], [246, 600 + up, 204, 608 + up + tip], [226, 648 + up + tip * 0.4, 304, 634 + up], [366, 622 + up, 400, 592 + up], [434, 622 + up, 496, 634 + up], [574, 648 + up + tip * 0.4, 596, 608 + up + tip], [554, 600 + up, 522, 562 + up], [470, 512 + up, 400, 540 + up]], hair, 8, () => { x.strokeStyle = hair2; x.lineWidth = 6; for (const k of [-1, 1]) for (const q of [0, 1, 2]) { x.beginPath(); x.moveTo(400 + k * (40 + q * 34), 552 + up + q * 10); x.quadraticCurveTo(400 + k * (90 + q * 34), 566 + up + q * 10, 400 + k * (120 + q * 32), 602 + up + q * 5); x.stroke(); } x.strokeStyle = "#b3b8bd"; x.lineWidth = 7; x.beginPath(); x.moveTo(300, 566 + up); x.quadraticCurveTo(330, 540 + up, 366, 546 + up); x.stroke(); });
    E(400, 514 + up, 56, 46, mix("#e25a43", "#ff2a1c", red), 8); E(382, 496 + up, 13, 9, "#ffffffcc", 0, -0.4);
    if (m === "calm") {}
  };
  const pic = (m, bare) => { if (!bare) rays("#ffc928", "#ffb80f"); if (m === "boom") { puff(604, 452, 0.86, 1); puff(196, 452, 0.86, -1); } x.save(); if (m === "boom") { x.translate(400, 470); x.scale(0.88, 0.88); x.translate(-400, -418); } else { x.translate(400, 430); x.scale(1.02, 1.02); x.translate(-400, -418); } head(m); x.restore(); };
  if (name !== "half") pic(name.replace("-cut", ""), name.endsWith("-cut")); else { pic("calm"); x.save(); x.beginPath(); x.moveTo(430, 0); x.lineTo(360, 210); x.lineTo(430, 330); x.lineTo(380, 470); x.lineTo(430, 600); x.lineTo(380, 800); x.lineTo(800, 800); x.lineTo(800, 0); x.closePath(); x.clip(); rays("#ff5a3c", "#ff7a4d"); x.translate(400, 430); x.scale(1.02, 1.02); x.translate(-400, -418); head("boom"); x.restore(); L([[430, 0], [360, 210], [430, 330], [380, 470], [430, 600], [380, 800]], 12, "#fff"); }
  fs.writeFileSync(`${OUT}/face-${name}.png`, c.toBuffer("image/png"));
}
LIST.split(",").forEach(make);
