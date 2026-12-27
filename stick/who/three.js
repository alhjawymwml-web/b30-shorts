// Three stick characters for channel 1, to choose from: node stick/who/three.js OUT.png
const { createCanvas, GlobalFonts } = require("@napi-rs/canvas"), fs = require("fs"); GlobalFonts.registerFromPath(process.env.FONT, "S");
const W = 1620, H = 1500, K = 1.5, C = createCanvas(W * K, H * K), x = C.getContext("2d"), INK = "#17131c"; x.scale(K, K);
const path = (p) => { x.beginPath(); p.forEach((q, i) => i ? (q.length === 6 ? x.bezierCurveTo(...q) : q.length === 4 ? x.quadraticCurveTo(...q) : x.lineTo(...q)) : x.moveTo(...q)); };
const line = (p, w = 17, c = INK) => { path(p); x.lineWidth = w; x.strokeStyle = c; x.lineCap = x.lineJoin = "round"; x.stroke(); };
const fill = (p, c, l = 10) => { path(p); x.closePath(); x.fillStyle = c; x.fill(); if (l) { x.lineWidth = l; x.strokeStyle = INK; x.lineJoin = "round"; x.stroke(); } };
const E = (X, Y, a, b, c, l = 0, r = 0) => { x.beginPath(); x.ellipse(X, Y, a, b, r, 0, 7); if (c) { x.fillStyle = c; x.fill(); } if (l) { x.lineWidth = l; x.strokeStyle = INK; x.stroke(); } };
const T = (s, X, Y, z, c = INK) => { x.font = `${z}px S`; x.textAlign = "center"; x.textBaseline = "middle"; x.direction = "rtl"; x.fillStyle = c; x.fillText(s, X, Y); };
// eyes: lid 0 open to 1 shut, px py where he looks
const eye = (X, Y, r, lid, px, py, skin) => { x.save(); x.beginPath(); x.ellipse(X, Y, r * 0.86, r, 0, 0, 7); x.clip(); x.fillStyle = "#fff"; x.fillRect(X - r, Y - r, 2 * r, 2 * r); E(X + px * r * 0.42, Y + py * r * 0.42, r * 0.4, r * 0.46, INK); x.fillStyle = skin; x.fillRect(X - r, Y - r - 2, 2 * r, 2 * r * lid); x.fillStyle = INK; x.fillRect(X - r, Y - r + 2 * r * lid - 4, 2 * r, 8); x.restore(); E(X, Y, r * 0.86, r, null, 7); };
const hand = (X, Y, c = "#fff") => E(X, Y, 17, 17, c, 9);
const foot = (X, Y, d = 1, c = INK) => { fill([[X - 16 * d, Y - 26], [X + 30 * d, Y - 26, X + 58 * d, Y], [X - 20 * d, Y]], c, 8); };
const card = (X, bg) => { x.fillStyle = bg; x.fillRect(X, 0, 540, H); x.fillStyle = "rgba(0,0,0,0.13)"; x.beginPath(); x.ellipse(X + 270, 1062, 170, 24, 0, 0, 7); x.fill(); };

// 1. the match
card(0, "#ffd9a8"); {
  const cx = 270, sway = 14;
  line([[cx - 4, 760], [cx - 40, 900], [cx - 62, 1040]], 17); line([[cx + 4, 760], [cx + 44, 900], [cx + 58, 1040]], 17); foot(cx - 66, 1056, -1); foot(cx + 62, 1056, 1);
  line([[cx - 14, 560], [cx - 120, 620], [cx - 34, 706]], 17); hand(cx - 40, 706, "#f0c58b"); line([[cx + 14, 560], [cx + 120, 600], [cx + 146, 470]], 17); hand(cx + 148, 456, "#f0c58b"); line([[cx + 152, 446], [cx + 158, 396]], 15);
  fill([[cx - 24, 470], [cx + 24, 470], [cx + 20, 780], [cx - 20, 780]], "#f0c58b", 10); line([[cx - 6, 540], [cx - 8, 640]], 5, "#c9985a"); line([[cx + 8, 600], [cx + 6, 730]], 5, "#c9985a");
  x.save(); const g = x.createRadialGradient(cx, 210, 20, cx, 240, 260); g.addColorStop(0, "rgba(255,190,40,0.75)"); g.addColorStop(1, "rgba(255,190,40,0)"); x.fillStyle = g; x.fillRect(0, 0, 540, 520); x.restore();
  fill([[cx + sway, 62], [cx + 40, 150, cx + 118, 170, cx + 98, 300], [cx - 98, 300], [cx - 122, 200, cx - 50, 190, cx - 44, 120], [cx - 16, 160, cx + 6, 120, cx + sway, 62]], "#ff7a1a", 10);
  fill([[cx + 8, 150], [cx + 22, 210, cx + 66, 220, cx + 56, 300], [cx - 60, 300], [cx - 66, 240, cx - 10, 230, cx + 8, 150]], "#ffd22e", 0);
  E(cx, 370, 122, 132, "#e5342b", 13); x.save(); x.globalAlpha = 0.35; E(cx - 58, 292, 30, 17, "#fff", 0, -0.6); x.restore();
  eye(cx - 42, 362, 36, 0.42, 0.5, 0.2, "#e5342b"); eye(cx + 46, 362, 36, 0.42, 0.5, 0.2, "#e5342b"); line([[cx - 82, 318], [cx - 44, 306], [cx - 10, 322]], 14); line([[cx + 12, 300], [cx + 50, 272], [cx + 88, 292]], 14); line([[cx - 26, 432], [cx + 20, 450, cx + 58, 418]], 11); line([[cx + 54, 410], [cx + 66, 426]], 9);
}
// 2. amba
card(540, "#cfe8d8"); {
  const cx = 810, Y = "#f7b719";
  line([[cx - 10, 780], [cx - 42, 910], [cx - 58, 1040]], 17); line([[cx + 10, 780], [cx + 44, 910], [cx + 60, 1040]], 17); foot(cx - 62, 1056, -1); foot(cx + 64, 1056, 1);
  line([[cx + 40, 580], [cx + 130, 640], [cx + 118, 520]], 17); line([[cx - 40, 580], [cx - 122, 690], [cx - 46, 740]], 17);
  fill([[cx - 46, 520], [cx + 46, 520], [cx + 78, 590], [cx + 50, 616], [cx + 52, 790], [cx - 52, 790], [cx - 50, 616], [cx - 78, 590]], Y, 11); hand(cx - 48, 742);
  x.save(); x.translate(cx + 124, 468); x.rotate(-0.25); fill([[-86, 10], [-40, -50, 40, -50, 86, 10], [40, 52, -40, 52, -86, 10]], "#e0a253", 10); fill([[-60, 8], [-30, -12, 30, -12, 60, 8], [30, 22, -30, 22, -60, 8]], Y, 6); E(-22, 4, 13, 10, "#8a5a2b"); E(16, 4, 13, 10, "#8a5a2b"); x.restore(); fill([[cx + 92, 494], [cx + 88, 540], [cx + 98, 556, cx + 108, 540], [cx + 106, 490]], Y, 0); hand(cx + 116, 524);
  E(cx, 380, 126, 130, "#fff", 13); fill([[cx - 122, 330], [cx - 118, 190, cx + 118, 190, cx + 122, 330], [cx + 60, 306, cx - 60, 306, cx - 122, 330]], Y, 12); line([[cx - 118, 332], [cx - 60, 308, cx + 60, 308, cx + 118, 332]], 26, "#d8930a"); E(cx, 214, 20, 20, "#d8930a", 9);
  eye(cx - 40, 386, 34, 0.5, -0.6, 0.1, "#fff"); eye(cx + 44, 386, 34, 0.5, -0.6, 0.1, "#fff"); line([[cx - 82, 352], [cx - 8, 356]], 17); line([[cx + 10, 344], [cx + 84, 326]], 17); line([[cx - 40, 452], [cx + 30, 446]], 11);
}
// 3. the mess
card(1080, "#cddcf6"); {
  const cx = 1350, G = "#2f9e63";
  const leaf = (X, Y, r) => { x.save(); x.translate(X, Y); x.rotate(r); fill([[-34, -44], [34, -44], [34, 44], [-34, 44]], "#fff", 7); for (const q of [-22, -4, 14]) line([[-20, q], [18, q]], 5, "#8b93a8"); x.restore(); };
  leaf(cx - 196, 300, -0.4); leaf(cx + 200, 210, 0.5); leaf(cx + 214, 640, -0.25); leaf(cx - 206, 800, 0.3);
  line([[cx - 10, 780], [cx - 92, 880], [cx - 66, 1040]], 17); line([[cx + 10, 780], [cx + 66, 900], [cx + 74, 1040]], 17); foot(cx - 70, 1056, -1, G); line([[cx + 70, 1050], [cx + 112, 1050]], 17);
  x.save(); x.translate(cx + 176, 1010); x.rotate(-0.7); fill([[-46, 0], [-46, -18, 46, -18, 46, 0], [46, 16, -46, 16, -46, 0]], G, 8); line([[-14, -8], [6, -26], [22, -8]], 9); x.restore();
  line([[cx - 34, 580], [cx - 150, 560], [cx - 150, 440]], 17); hand(cx - 150, 430); line([[cx + 34, 580], [cx + 150, 560], [cx + 152, 446]], 17); hand(cx + 152, 436);
  fill([[cx - 46, 520], [cx + 46, 520], [cx + 70, 592], [cx + 50, 612], [cx + 64, 770], [cx - 44, 802], [cx - 50, 612], [cx - 70, 592]], "#fff", 11); fill([[cx - 6, 530], [cx + 14, 530], [cx + 30, 680], [cx + 8, 716], [cx - 8, 676]], "#d8364a", 8);
  for (const [a, r] of [[-2.7, 70], [-2.35, 92], [-2.0, 78], [-1.7, 104], [-1.4, 84], [-1.1, 100], [-0.8, 74], [-0.45, 86]]) line([[cx + Math.cos(a) * 110, 380 + Math.sin(a) * 116], [cx + Math.cos(a) * (120 + r) + 20, 380 + Math.sin(a) * (118 + r * 0.8)]], 15);
  E(cx, 380, 124, 130, "#fff", 13); eye(cx - 42, 366, 40, 0, 0.1, 0.1, "#fff"); eye(cx + 46, 366, 32, 0, -0.3, 0.2, "#fff"); line([[cx - 84, 300], [cx - 24, 312]], 14); line([[cx + 18, 318], [cx + 84, 296]], 14); line([[cx - 44, 452], [cx - 22, 436], [cx, 452], [cx + 22, 436], [cx + 46, 452]], 10);
}
const names = [["شخّاط", "عود شخاط", "يشعلها ويمشي", "#c9281f"], ["عمبة", "لسانه حار وهو بارد", "يذوّگك من عمبتك", "#a86a00"], ["مطشّر", "خريج ومحتاس", "كلشي يصير براسه", "#1f7a49"]];
names.forEach(([a, b, c, k], i) => { const X = 270 + 540 * i; x.fillStyle = "#fff"; x.fillRect(540 * i, 1110, 540, 390); T(a, X, 1216, 124, k); T(b, X, 1334, 50); T(c, X, 1410, 50, "#6b6475"); x.fillStyle = k; x.beginPath(); x.ellipse(540 * i + 70, 70, 46, 46, 0, 0, 7); x.fill(); x.save(); x.direction = "ltr"; T(String(i + 1), 540 * i + 70, 74, 60, "#fff"); x.restore(); });
fs.writeFileSync(process.argv[2], C.toBuffer("image/png"));
