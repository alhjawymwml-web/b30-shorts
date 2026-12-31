"""Bank of Hamni 12 (the Bologna interview). SC=... python3 bank_h12.py   needs $SC/cut (flood.py) and $SC/hq (draw-52)."""
import cv2, json, os
S = os.environ["SC"] + "/"; B = "/home/user/b30-shorts/stick/hamni/bank/"
for k, v in {"guest": "guest12", "tvhost": "tvhost"}.items(): cv2.imwrite(B + k + ".webp", cv2.imread(f"{S}cut/{v}.png", -1), [cv2.IMWRITE_WEBP_QUALITY, 92])
for n, f in {"night": "hq-nightb-21", "gotit": "hq-gota-7", "gone": "hq-goneb-21", "fall": "hq-fallb-21", "studio": os.environ.get("ROOM", "hq-room-7")}.items():
    a = cv2.imread(f"{S}hq/{f}-big.png")
    print(n, a is not None)
    if a is not None: cv2.imwrite(B + n + ".jpg", cv2.resize(a, (1512, 2688), interpolation=cv2.INTER_AREA), [1, 88])
K = json.load(open(B + "marks.json"))
K["guest"] = {"mouth": [290, 396.5, 320, 395.5, 348.5, 396.5], "chin": 462, "neck": [321, 474], "eyes": [[234, 294, 290, 293.5, 311.5], [345, 293.5, 403.5, 293, 312.5]], "brows": [[264, 265], [371, 263]], "open": 20, "drop": 10, "skin": [312, 428], "hands": [], "ink": 1}
K["tvhost"] = {"mouth": [290, 400, 324, 397, 357, 397], "chin": 470, "neck": [322, 482], "brows": [[260, 250], [375, 248]], "open": 24, "drop": 12, "skin": [322, 438], "hands": [], "ink": 1}
json.dump(K, open(B + "marks.json", "w"), indent=0)
