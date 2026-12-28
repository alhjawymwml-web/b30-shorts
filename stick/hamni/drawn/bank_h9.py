"""Bank and stages of Hamni 9 (the house is yours), 10 (the taxi), 11 (the wedding present). SC=... python3 bank_h9.py   needs $SC/cut (flood.py) and $SC/hx36, $SC/hy37 (draw-36, draw-37). Pictures that are not there yet are left out."""
import cv2, json, os
S = os.environ["SC"] + "/"; H = "/home/user/b30-shorts/stick/hamni/"; B = H + "bank/"
for k, v in {"host": "hosta", "driver": "driver", "groom": "groom", "gift": "gift", "host-shock": "hostshock", "driver-shock": "drivershock", "groom-shock": "groomshock"}.items():
    a = cv2.imread(f"{S}cut/{v}.png", -1)
    if a is not None: cv2.imwrite(B + k + ".webp", a, [cv2.IMWRITE_WEBP_QUALITY, 92])
for n, f in {"dash": "hx36/hx-metera-7", "car": "hx36/hx-cara-7", "moth": "hx36/hx-motha-7", "present": "hx36/hx-giftb-21", "hall": "hx36/hx-halla-7", "closet": "hy37/hy-closetb-21", "drives": "hy37/hy-drivesa-7", "shelf": "hy37/hy-shelfa-7"}.items():
    a = cv2.imread(S + f + "-big.png")
    if a is not None: cv2.imwrite(B + n + ".jpg", cv2.resize(a, (1512, 2688), interpolation=cv2.INTER_AREA), [1, 88])
K = json.load(open(B + "marks.json")); K.update({
"host": {"mouth": [303, 319, 321, 322, 338, 320], "chin": 376, "neck": [322, 388], "brows": [[295, 250], [352, 248]], "open": 15, "drop": 7, "skin": [322, 345], "hands": []},
"driver": {"mouth": [297, 350.5, 327, 354, 357, 349.5], "chin": 430, "neck": [330, 440], "brows": [[282, 208], [372, 207]], "open": 22, "drop": 10, "skin": [300, 368], "hands": []},
"groom": {"mouth": [274, 380, 318, 384, 362, 379], "chin": 460, "neck": [318, 470], "brows": [[262, 234], [368, 232]], "open": 22, "drop": 10, "skin": [300, 396], "hands": []},
"gift": {"mouth": [295, 441.5, 322, 439, 348, 441.5], "chin": 511, "neck": [322, 520], "eyes": [[236, 331, 294, 330, 350], [351, 330, 411, 332, 349]], "brows": [[266, 292], [372, 286]], "open": 22, "drop": 11, "skin": [322, 470], "hands": []}})
K.update({"host-shock": {**K["seller-shock"], "mouth": [300, 366, 312, 356, 324, 366], "chin": 400, "neck": [312, 412], "brows": [[285, 308], [342, 306]]}, "driver-shock": {**K["seller-shock"], "mouth": [300, 400, 330, 390, 355, 400], "chin": 455, "neck": [330, 470], "brows": [[285, 212], [375, 212]]}, "groom-shock": {**K["seller-shock"], "mouth": [290, 396, 312, 384, 335, 396], "chin": 455, "neck": [315, 470], "brows": [[270, 230], [360, 230]]}})
for n in ("host", "driver", "groom", "gift"): K[n]["ink"] = 1
json.dump(K, open(B + "marks.json", "w"), indent=0)
C = lambda *a: list(a); W = lambda p, x, y, z, act, talk=0: {"p": p, "x": x, "y": y, "z": z, "act": act, **({"talk": 1} if talk else {})}
Q = lambda at, bg, blur, cam, *who, **k: {"at": at, "bg": bg, "blur": blur, "cam": cam, "who": list(who), **k}
T = {"h09": [Q("home", "home", 3, C(540, 840, 1.3, 1.02), W("host", 545, 2560, 2.35, "proud", 1)), Q("sold-0.12", "sale", 0, C(540, 760, 1.35, 1.2), shake=14, cap=1650), Q("sold+0.95", "sale", 0, C(540, 960, 1.0, 1.05), cap=1650),
  Q("mine", "home", 3, C(540, 820, 1.05, 1.14), W("tea", 545, 1960, 1.73, "calm", 1), cap=1650), Q("mine.end+0.1", "home", 3, C(540, 820, 1.05, 1.15), W("host-shock", 545, 1990, 1.75, "shock"), shake=8),
  Q("room", "home", 3, C(540, 800, 1.1, 1.22), W("tea", 545, 1960, 1.73, "proud", 1), cap=1650), Q("room.end+0.15", "closet", 0, C(540, 960, 1.25, 1.02), ask=1)],
"h10": [Q("price", "dash", 0, C(540, 900, 1.45, 1.3)), Q("price+0.45", "car", 3, C(540, 820, 1.05, 1.1), W("tea", 545, 1960, 1.73, "calm", 1), cap=1650), Q("heart", "dash", 4, C(540, 840, 1.0, 1.1), W("driver", 545, 1970, 1.75, "proud", 1)),
  Q("empty-0.4", "moth", 0, C(540, 1330, 1.9, 1.5), cap=1650), Q("what", "dash", 4, C(540, 820, 1.05, 1.15), W("driver-shock", 545, 1990, 1.75, "shock"), shake=12), Q("wait", "car", 3, C(540, 800, 1.1, 1.22), W("tea", 545, 1960, 1.73, "calm", 1), cap=1650),
  Q("thanks-0.1", "car", 3, C(540, 780, 1.3, 1.36), W("tea", 545, 1960, 1.73, "proud", 1), cap=1650), Q("thanks.end+0.15", "drives", 0, C(540, 960, 1.15, 1.0), ask=1)],
"h11": [Q("gift", "present", 0, C(540, 560, 1.7, 1.45), cap=1650), Q("gift+0.7", "hall", 3, C(540, 840, 1.0, 1.06), W("groom", 545, 1970, 1.75, "proud", 1)), Q("card", "hall", 3, C(540, 820, 1.05, 1.15), W("gift", 545, 1960, 1.73, "calm", 1), cap=1650),
  Q("yes", "hall", 3, C(540, 820, 1.1, 1.18), W("groom", 545, 1970, 1.75, "calm", 1)), Q("bill", "hall", 3, C(540, 800, 1.1, 1.25), W("gift", 545, 1960, 1.73, "proud", 1), cap=1650), Q("bill.end+0.15", "hall", 3, C(540, 820, 1.0, 1.12), W("groom-shock", 545, 1990, 1.75, "shock"), shake=8), Q("bill.end+0.85", "shelf", 0, C(540, 960, 1.2, 1.0), ask=1)]}
for k, s in T.items():
    d = json.load(open(H + k + ".json", encoding="utf-8")); d["stage"] = s; json.dump(d, open(H + k + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("BANK_OK", [f for f in ("closet", "drives", "shelf", "hall") if not os.path.exists(B + f + ".jpg")])
