"""Writes the subject on the cover of the drawn notes of Hamni 4, so that people know them again as the wrapper of the falafel (wrapper.py: the same words and colours). SC=... python3 cover.py  (draw-33 in SC/hv33). Multiplied with the picture: spider, webs and shadows stay on top of the ink."""
import cv2, numpy as np, os, subprocess, tempfile
S = os.environ["SC"] + "/hv33/"; B = "/home/user/b30-shorts/stick/hamni/bank/"
JS = """const {createCanvas,GlobalFonts}=require('@napi-rs/canvas'),fs=require('fs');GlobalFonts.registerFromPath(process.env.FONT,'F');const c=createCanvas(1000,1000),x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,1000,1000);x.textAlign='center';x.textBaseline='middle';x.direction='rtl';const T=JSON.parse(process.argv[2]);for(const [t,X,Y,s,k,q] of T){x.save();x.translate(X,Y);x.scale(1,q);x.fillStyle=k;x.font='800 '+s+'px F';x.fillText(t,0,0);x.restore();}fs.writeFileSync(process.argv[1],c.toBuffer('image/png'));"""
def cover(src, out, quad, texts):
    import json
    f = tempfile.mktemp(suffix=".png"); subprocess.run(["node", "-e", JS, f, json.dumps(texts)], check=True); t = cv2.imread(f); im = cv2.resize(cv2.imread(S + src), (1512, 2688), interpolation=cv2.INTER_AREA)
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [1000, 0], [1000, 1000], [0, 1000]]), np.float32(quad)); w = cv2.warpPerspective(t, M, (1512, 2688), flags=cv2.INTER_AREA, borderValue=(255, 255, 255)).astype(np.float32) / 255
    cv2.imwrite(B + out, (im * w).clip(0, 255).astype(np.uint8), [1, 88])
q = lambda pts, dy: [[a / .62, b / .62 + dy] for a, b in pts]; R, N = "#b3261e", "#1d3a7a"
cover("hv-weba-7-big.png", "web.jpg", q([(48, 165), (632, 43), (1126, 189), (520, 368)], 1100), [["فيزياء", 255, 770, 180, R, 1.25]])
cover("../hw35/hw-bookca-7-big.png", "book.jpg", q([(48, 165), (632, 43), (1126, 189), (520, 368)], 1100), [["فيزياء", 255, 770, 180, R, 1.25]])
cover("hv-naila-7-big.png", "nails.jpg", [[205, 1565], [760, 1472], [1165, 1600], [690, 1750]], [["استمارة تبديل اسم", 500, 200, 92, "#222831", 1.0], ["حمني", 500, 560, 340, "#1f4fc4", 1.1]])  # Hamni 6: the form he nails down
k = 1512 / 390
cover("../hw35/hw-hita-7-big.png", "hit.jpg", [[a * k, b * k] for a, b in ((205, 155), (410, 337), (210, 562), (5, 380))], [["حمني", 560, 760, 250, "#1f4fc4", 1.0]])  # Hamni 6: first picture
k = 1512 / 325
cover("../hx36/hx-salea-7-big.png", "sale.jpg", [[a * k, b * k] for a, b in ((60, 72), (281, 55), (282, 306), (58, 312))], [["للبيع", 500, 330, 380, "#111111", 1.15], ["البيت بيتي", 500, 660, 150, "#111111", 1.1], ["حمني", 500, 850, 130, "#111111", 1.1]])  # Hamni 9: the house is sold (black on red: the picture is multiplied)
print("COVER_OK")
