"""f11, last picture: three men who smile and walk to an open hole (31-12: a new viewer waited for the fall, nobody fell). Cuts them out and paints the street behind them. Numbers in a 900 x 1600 grid.
python3 draw/fall.py PICTURE-big.png  ->  draw/pic/f11-13-hole.jpg (then: node draw/street.js draw/pic/f11-13-hole.jpg draw/pic/f11-13-bg.jpg), f11-13-m1.png .. m3.png (draw/fall.js moves them)"""
import sys
import numpy as np, cv2
im = cv2.imread(sys.argv[1]); H, W = im.shape[:2]; k = W / 900
P = lambda q: (np.array(q) * k).astype(np.int32)
ALL = [(100, 385), (265, 385), (265, 560), (345, 575), (385, 555), (375, 385), (550, 385), (545, 555), (600, 575), (655, 560), (655, 385), (825, 385), (825, 560), (875, 580), (899, 905), (840, 915), (815, 1170), (655, 1175), (640, 915), (580, 915), (535, 1140), (480, 1195), (395, 1195), (365, 915), (296, 915), (265, 1165), (105, 1172), (80, 925), (2, 915), (2, 590), (95, 565)]
CUT = [[(0, 0), (350, 0), (350, 590), (326, 700), (320, 830), (302, 838), (302, 1600), (0, 1600)], [(350, 0), (602, 0), (602, 690), (626, 830), (640, 900), (600, 1600), (302, 1600), (302, 838), (320, 830), (326, 700), (350, 590)], [(602, 0), (900, 0), (900, 1600), (600, 1600), (640, 900), (626, 830), (602, 690)]]
ink = im.max(2) < 92; masks = []; zone = np.zeros((H, W), np.uint8); cv2.fillPoly(zone, [P(ALL)], 1); free = (zone == 1) & ~ink; n, lab = cv2.connectedComponents(free.astype(np.uint8), connectivity=4)  # what touches the edge of the zone without crossing ink or a suit is street
rim = zone - cv2.erode(zone, np.ones((5, 5), np.uint8)); out = np.unique(lab[(rim == 1) & free]); men = (zone == 1) & ~(np.isin(lab, out[out > 0]) & free)
for x, y in ((205, 1000), (480, 960), (738, 1000), (595, 900)): men[lab == lab[int(y * k), int(x * k)]] = False if lab[int(y * k), int(x * k)] else men[lab == lab[int(y * k), int(x * k)]]  # between the legs
hand = np.zeros((H, W), np.uint8); cv2.fillPoly(hand, [P([(24, 828), (72, 828), (72, 868), (62, 887), (48, 888), (30, 872), (25, 850)])], 1); men |= hand == 1  # its outline is open
men = cv2.morphologyEx(men.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
for q in CUT:
    z = np.zeros((H, W), np.uint8); cv2.fillPoly(z, [P(q)], 1); n, lab, st, _ = cv2.connectedComponentsWithStats(men * z); masks.append((lab == 1 + st[1:, 4].argmax()).astype(np.uint8))
bg = im.copy(); c = lambda x, y: tuple(int(v) for v in im[int(y * k), int(x * k)]); INK = (17, 17, 23)
def poly(q, col, line=0): cv2.fillPoly(bg, [P(q)], col, cv2.LINE_AA); line and cv2.polylines(bg, [P(q)], True, INK, int(line * k), cv2.LINE_AA)
gone = np.zeros((H, W), np.uint8)
gone |= cv2.dilate(men, np.ones((21, 21), np.uint8))
for x, y, a, b in ((184, 1144, 134, 38), (484, 1152, 128, 38), (748, 1140, 132, 38)): cv2.ellipse(gone, (int(x * k), int(y * k)), (int(a * k), int(b * k)), 0, 0, 360, 1, -1)
road = c(300, 1050)
poly([(290, 330), (640, 330), (640, 760), (290, 760)], c(560, 480)); green = c(330, 560); cv2.ellipse(bg, tuple(int(v) for v in P((322, 470))), (int(76 * k), int(94 * k)), 0, 0, 360, green, -1, cv2.LINE_AA)
for x, y, r in ((400, 640, 62), (470, 668, 54), (545, 650, 58)): cv2.circle(bg, tuple(int(v) for v in P((x, y))), int(r * k), green, -1, cv2.LINE_AA)
poly([(290, 500), (400, 600), (600, 640), (600, 740), (290, 740)], green); poly([(588, 488), (622, 430), (650, 430), (650, 740), (598, 712)], c(612, 560), 2.5)
poly([(625, 370), (690, 300), (795, 300), (795, 900), (642, 740)], c(652, 420), 2.5); poly([(795, 300), (900, 300), (900, 980), (795, 880)], c(850, 420), 2.5)
poly([(118, 170), (205, 170), (288, 330), (288, 735), (205, 790), (118, 860)], c(270, 500), 2.5); poly([(118, 190), (204, 190), (204, 790), (118, 860)], c(135, 300), 2.5); poly([(0, 440), (118, 440), (118, 860), (0, 940)], c(108, 460), 2.5)
walk, curb = c(60, 905), c(40, 962); poly([(0, 905), (0, 1012), (300, 742), (300, 726)], curb); poly([(0, 860), (118, 850), (300, 722), (300, 730), (0, 975)], walk); poly([(900, 830), (900, 992), (612, 738), (612, 720), (795, 850)], curb); poly([(900, 830), (900, 955), (612, 728), (612, 718), (795, 850)], walk)
poly([(0, 1016), (300, 742), (612, 738), (900, 996), (900, 1230), (0, 1230)], road)
for a, b, wa, wb in ((1040, 1120, 20, 23), (900, 960, 13, 16), (800, 838, 8, 10)): poly([(453 - wa, a), (453 + wa, a), (453 + wb, b), (453 - wb, b)], c(452, 1192))
a = cv2.GaussianBlur((gone * 255).astype(np.uint8), (0, 0), 1.5)[..., None] / 255.0; final = (im * (1 - a) + bg * a).astype(np.uint8); s = (1080, 1920)
cv2.imwrite("draw/pic/f11-13-hole.jpg", cv2.resize(final, s, interpolation=cv2.INTER_AREA), [1, 93])
for i, m in enumerate(masks, 1): cv2.imwrite(f"draw/pic/f11-13-m{i}.png", cv2.resize(np.dstack([im, cv2.GaussianBlur(m * 255, (0, 0), 1.2)]), s, interpolation=cv2.INTER_AREA))
