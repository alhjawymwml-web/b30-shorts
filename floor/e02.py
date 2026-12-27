"""Story 2, the ninth floor: nobody may say "I am full".
python floor/e02.py DIR OUTDIR PART PARTS WIDTH SAMPLES [hook:0.5,eat:0.9 or picture numbers]   (DIR has t.json, tomorrow.png, bold.ttf)"""
from play import *

corridor(9, F); L = Lift(F); LIT += [(o, o.data.energy) for o in SETS["hall"] if o.type == "LIGHT"]
for o in SETS["lift"]:
    if o.type == "LIGHT" and o.data.type == "POINT": o.visible_glossy = False  # its round light would stand in the mirror
boy, eng, sam, old, sua, kar, has, bib = alawi(), engineer(), samer(), yousif(), suad(), karrar(), hassan(), bibi(); ALL += [boy, eng, sam, old, sua, kar, has, bib]
chairbound(sua); chairbound(bib); rnd = random.Random(9)
china, gold, steel = [mat(c, 0.2, coat=1) for c in ("#fbf7ef", "#dff0f2")], mat("#d9a63a", 0.25, metal=1), mat("#d9dde0", 0.25, metal=1)
rice, saffron, leaf, onion, beet, cookie, date, sauce = mat("#fff6dc", 0.8, bump=0.9, scale=230), mat("#ffc23c", 0.8), mat("#5f7a2a", 0.45, coat=0.3, bump=0.4, scale=40), mat("#d98a4a", 0.35, coat=0.4), mat("#a3263f", 0.35, coat=0.5), mat("#dca257", 0.7, bump=0.3, scale=50), mat("#5b2c14", 0.6), mat("#c8401c", 0.3, coat=0.6)


def ricehill(e, r=0.12, h=0.09, z=0.012):
    lathe([(r, 0), (r * 0.96, h * 0.25), (r * 0.72, h * 0.66), (r * 0.36, h * 0.93), (0.0, h)], rice, e, (0, 0, z), n=36, k=16, wav=0.05)
    for _ in range(34): a, q = rnd.uniform(0, 2 * PI), r * 0.9 * math.sqrt(rnd.random()); ball((0.0085, 0.0035, 0.0035), saffron if rnd.random() < 0.6 else rice, e, (q * math.cos(a), q * math.sin(a), z + h * (1 - (q / r) ** 2.2) + 0.001), (0, 0, rnd.uniform(0, 3)), n=8)
def rolls(e, n=14, r=0.10, z=0.02):  # dolma: vine leaves, onions, beet, in a pile
    for k in range(n): f = k / n; a, q = k * 2.4, r * (1 - f) ** 0.6 * (0.9 if k % 2 else 0.55); tube([(-0.034, 0, 0), (0, 0, 0.003), (0.034, 0, 0)], [0.013, 0.0185, 0.013], (leaf, leaf, onion, leaf, beet)[k % 5], e, 4).matrix_basis = Matrix.Translation((q * math.cos(a), q * math.sin(a), z + 0.095 * f)) @ Euler((0, rnd.uniform(-0.2, 0.2), a + 1.2)).to_matrix().to_4x4()
def cookies(e, n=9, r=0.08, z=0.02):  # kleicha: a roll with dates, cut in slices
    for k in range(n):
        a, lay = k * 2.4, k // 4; c = empty(e, ((r - 0.028 * lay) * math.cos(a) * (0.3 if k == n - 1 else 1), (r - 0.028 * lay) * math.sin(a) * (0.3 if k == n - 1 else 1), z + 0.026 * lay), (rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), a)); lathe([(0.034, 0), (0.040, 0.008), (0.038, 0.020), (0.0, 0.023)], cookie, c, n=22, k=8)
        tube([((0.005 + 0.0042 * t) * math.cos(t), (0.005 + 0.0042 * t) * math.sin(t), 0.0225) for t in [0.8 * v for v in range(9)]], [0.0042] * 9, date, c, 2)
MAKE = dict(rice=ricehill, dolma=rolls, kleicha=cookies)
class Dish:  # a plate and what lies on it; fill() grows the food
    def __init__(s, kinds, par=None, loc=(0, 0, 0), size=1.0, col=0):
        s.o = empty(par, loc); s.o.scale = (size,) * 3; lathe([(0.0, 0.0), (0.075, 0.001), (0.145, 0.020), (0.152, 0.025), (0.075, 0.009), (0.0, 0.007)], china[col % 2], s.o, n=44, k=16, cap=False); lathe([(0.140, 0.0205), (0.146, 0.0235), (0.151, 0.0262)], gold, s.o, n=44, k=4, cap=False); s.food = []
        for k in kinds: e = empty(s.o); MAKE[k](e); s.food.append(e)
    def fill(s, k, i=None):
        for e in ([s.food[i]] if i is not None else s.food): e.scale = (max(0.001, min(1, k * 1.6)), max(0.001, min(1, k * 1.6)), max(0.001, k))
def spoon(par=None): e = empty(par); tube([(0, 0, -0.02), (0, 0, 0.12)], [0.005, 0.004], steel, e, 3); ball((0.017, 0.007, 0.026), steel, e, (0, 0, 0.14), n=16); b = ball((0.017, 0.012, 0.022), rice, e, (0, -0.008, 0.142), n=14); return e, b


TOP, Y0, Y1 = 0.74, 2.35, 4.72
table = empty(); cloth = mat("#c9342c", 0.9, bump=0.15, scale=220); white = mat("#fff8ea", 0.9)
box((0.92, Y1 - Y0, 0.05), cloth, table, (0, (Y0 + Y1) / 2, TOP - 0.025), bev=0.012); box((0.93, Y1 - Y0 + 0.01, 0.24), cloth, table, (0, (Y0 + Y1) / 2, TOP - 0.13), bev=0.01); box((0.34, Y1 - Y0 + 0.012, 0.004), white, table, (0, (Y0 + Y1) / 2, TOP + 0.001))
for q in (-1, 1): box((0.935, 0.006, 0.05), white, table, (0, Y0 - 0.007 if q < 0 else Y1 + 0.007, TOP - 0.21)); box((0.006, Y1 - Y0, 0.05), white, table, (q * 0.469, (Y0 + Y1) / 2, TOP - 0.21)); [box((0.07, 0.07, 0.6), mat("#7d4522", 0.5), table, (q * 0.36, y, 0.3), bev=0.01) for y in (Y0 + 0.12, Y1 - 0.12)]
SEAT = {has: (-0.80, 2.78), eng: (-0.80, 3.42), old: (-0.80, 4.06), boy: (0.80, 2.78), sam: (0.80, 3.42), sua: (0.80, 4.06)}; chairs = {}; plate = {}
for i, (p, (x, y)) in enumerate(SEAT.items()):
    a = PI / 2 if x < 0 else -PI / 2; chairs[p] = chair(None, (x + 0.10 * (1 if x > 0 else -1), y, 0), (0, 0, a), 0.42 if p is not boy else 0.60); plate[p] = Dish((["rice", "dolma"][i % 2],), table, (0.30 * (1 if x > 0 else -1), y, TOP + 0.002), 1.0, i)
feast = empty(table); trays = [Dish((k,), feast, (x, y, TOP + 0.004), z, i) for i, (k, x, y, z) in enumerate((("dolma", 0.0, 2.95, 1.25), ("rice", 0.02, 3.55, 1.45), ("kleicha", -0.02, 4.12, 1.2)))]; [bread(feast, (0.03 * (-1) ** k + 0.01 * k, y + 0.03 * k, TOP + 0.022 + 0.028 * (k % 2)), (0, 0, k * 1.1), 0.95) for y in (2.55, 3.22, 3.84) for k in range(3)]
for x, y in ((0.36, 3.10), (-0.36, 3.10), (0.36, 3.74), (-0.36, 3.74)): istikan(feast, (x, y, TOP + 0.002), 1.05)
hers = Dish(("rice", "dolma"), table, (0.0, 4.50, TOP + 0.002), 1.0, 0); hers.food[1].location = (0.02, -0.01, 0.055); hers.food[1].scale = (0.7,) * 3; hers_spoon, bit = spoon(table); bit.hide_render = True; hers_spoon.location = (0.19, 4.44, TOP + 0.012); hers_spoon.rotation_euler = (PI / 2, 0, 0.1); throne = chair(None, (0, 5.16, 0), (0, 0, 0))
ladle = empty(); tube([(0, 0, 0), (0, 0, 0.36)], [0.011, 0.011], steel, ladle, 4); ball((0.062, 0.062, 0.040), steel, ladle, (0, -0.03, 0.39)); lump = ball((0.055, 0.055, 0.045), rice, ladle, (0, -0.03, 0.42), n=20)
lock = empty(); box((0.30, 0.10, 0.26), gold, lock, bev=0.04); shackle = tube([(-0.09, 0, 0.10), (-0.09, 0, 0.20), (0, 0, 0.30), (0.09, 0, 0.20), (0.09, 0, 0.10)], [0.022] * 5, steel, lock, 5); ball((0.026, 0.01, 0.026), mat("#2a2320", 0.5), lock, (0, 0.052, 0.02), n=16); box((0.016, 0.012, 0.07), mat("#2a2320", 0.5), lock, (0, 0.052, -0.03)); chain = [tube([(q * 0.60 * k / 6, 0, 0.10 + 0.05 * (k / 6) ** 2) for k in range(1, 7)], [0.020, 0.012, 0.020, 0.012, 0.020, 0.012], steel, lock, 4) for q in (-1, 1)]
stack = empty(); [lathe([(0.0, 0.0), (0.075, 0.001), (0.145, 0.018), (0.150, 0.022), (0.0, 0.010)], china[k % 2], stack, (0.012 * math.sin(k * 2.3), 0.012 * math.cos(k * 1.7), 0.024 * k), n=36, k=8, cap=False) for k in range(22)]
tower = empty(); tw = [Dish((k,), tower, (0, 0, 0), 1.12, i) for i, k in enumerate(("dolma", "rice", "kleicha"))]; teardrops = [ball((0.017, 0.012, 0.024), mat("#bfe4ff", 0.05, coat=1, emit=0.25), bib.h, n=16) for _ in (0, 1)]
card, tape = [mat(c, 0.85, bump=0.1, scale=30) for c in ("#c99a62", "#b98650", "#d6aa74")], mat("#efe0bd", 0.5); tom = picture(f"{DIR}/tomorrow.png"); cartons = []
def carton(w, d, h, k):
    e = empty(); box((w, d, h), card[k % 3], e, bev=0.008); box((0.07, d + 0.004, h + 0.004), tape, e, bev=0.004); sheet(lambda u, v: ((0.5 - u) * w * 0.86, d / 2 + 0.004, (v - 0.5) * w * 0.42), 2, 2, tom, e); return e
CART = [(-0.42, 0.02, 0.46, 0.36, 0.36, 0.05), (0.42, 0.0, 0.44, 0.36, 0.40, -0.06), (-0.40, 0.02, 0.38, 0.32, 0.30, -0.10), (0.41, 0.0, 0.40, 0.30, 0.28, 0.09), (-0.41, 0.0, 0.34, 0.30, 0.30, 0.12), (0.42, 0.0, 0.32, 0.30, 0.32, -0.1)]; hgt = {-1: 0.0, 1: 0.0}
for k, (x, y, w, d, h, a) in enumerate(CART): q = -1 if x < 0 else 1; cartons.append((carton(w, d, h, k), (x, -0.95 + y, hgt[q] + h / 2), a)); hgt[q] += h
big = carton(0.46, 0.34, 0.34, 1); spoons = [spoon() for _ in range(3)]
PROPS.update(table=[o for o in kids(table) if o not in kids(feast, hers.o, *[d.o for d in plate.values()])], feast=kids(feast), hers=kids(hers.o), throne=kids(throne), ladle=kids(ladle), lock=kids(lock), stack=kids(stack), tower=kids(tower), tears=teardrops, cartons=kids(big, *[c for c, *_ in cartons]), spoons=kids(*[e for e, _ in spoons]))
for i, p in enumerate(SEAT): PROPS[f"c{i}"] = kids(chairs[p]); PROPS[f"p{i}"] = kids(plate[p].o)
IDX = {p: i for i, p in enumerate(SEAT)}; SET = lambda *ps: tuple(f"c{IDX[p]}" for p in ps) + tuple(f"p{IDX[p]}" for p in SEAT); GUESTS = (has, eng, old, boy, sam, sua)


def guest(p, turn=(0, 0, 0), left=None, right=None, **k):  # at his place at the table
    x, y = SEAT[p]; h = 0.62 if p is boy else 0.44; z = TOP + 0.05 - h; a = PI / 2 if x < 0 else -PI / 2; w = p.wide; f = -0.40 if p is not boy else -0.30; seated(p, x, y, a, h, turn=turn, left=left or (-w * 0.85, f, z), right=right or (w * 0.85, f, z), **k)
def eating(p, T, k, face="happy", turn=None):  # the right hand goes from the plate to the mouth
    u = 0.5 + 0.5 * math.sin(T * 6 + k * 1.9); w = p.wide; z = TOP + 0.08 - (0.62 if p is boy else 0.44); t = turn or (0.10 + 0.08 * (1 - u), 0.03 * math.sin(T * 2 + k), 0); m = (0.07, -0.33, p.torso + 0.15 * p.R + 0.05); guest(p, t, right=vmix((w * 0.6, -0.42, z), m, ez(u))); p.fingers(1, 0.7); p.face(face, talk=0.35 + 0.3 * math.sin(T * 13 + k) if u < 0.6 else 0.7, look=(0, -0.25 * (1 - u)), blink=blink(T, k))
def grip(full=True): ladle.scale = (1.3,) * 3; ladle.parent = bib.hands[0]; ladle.location = (0, -0.03, 0.02); ladle.rotation_euler = (0, 0, 0); bib.fingers(0, 0.8); lump.hide_render = not full
def doors(T, shut):  # the way out with the lock on it
    L.doors(1 - shut); L.floor(9)


def hook(T, s, m):
    a = s.at("شبعت"); stage(("hall",), GUESTS + (bib,), ("table", "feast", "ladle") + SET(*GUESTS)); q = P(T, a - 0.05, a + 0.12); hers.fill(0.001); [plate[p].fill(1.0) for p in SEAT]; grip()
    for k, p in enumerate(GUESTS):
        if T < a: eating(p, T, k)
        else: guest(p, (0.02 - 0.05 * q, 0, toward(p, 0, 0.3) * 0.9 * q)); p.face("happy", "wow", q, look=(0, 0.05), blink=0)
    j = 0.05 * hop((T - a) / 0.25); bib.at(0, 5.08, 0, z=0.26); wag = math.sin(T * 15) * 0.05 * (T > s.at("ممنوع")); u = P(T, 0.0, 0.3); bib.pose(left=(-0.37 + wag, -0.24, 0.60), right=(0.30, -0.22, 0.20) if T < s.at("ممنوع") else (0.22, -0.32, 0.42), turn=(0.06, 0.06 * math.sin(T * 3), 0), bob=j); bib.fingers(1, 0, point=T > s.at("ممنوع")); bib.face("smile", "angry", P(T, s.at("ممنوع") - 0.1, s.at("ممنوع") + 0.15) * (1 - 0.6 * q), look=(0, -0.05), blink=blink(T, 1)); lens((0.0, 0.42 + 0.42 * T / s.len, 1.86), (0, 4.0, 1.08), 30, (0, 4.3, 1.3), k=2.0, f=7)
def lockd(T, s, m):
    c, b, r = s.at("انقفل") - 0.05, s.at("الباب"), s.at("وانترس") - 0.10
    if T < r:  # he runs, and the way out shuts in front of him
        stage(("hall", "lift", "front", "doors"), (has,), ("lock",)); doors(T, P(T, c - 0.05, c + 0.13)); run_ = T < c + 0.05; y = mix(1.9, 0.62, clamp(T / (c + 0.05))); q = P(T, b + 0.15, b + 0.45); has.at(0.02, y, mix(0, 2.6, q)); d = T - (b - 0.12); fall = clamp(d / 0.12); lock.location = (0, -0.11, 1.12 + 0.9 * (1 - fall) ** 2 + 0.04 * hop((d - 0.12) / 0.15)); lock.rotation_euler = (0, 0.25 * math.exp(-max(0, d - 0.12) * 5) * math.sin(d * 22), 0)
        for o in PROPS["lock"]: o.hide_render = d < 0
        has.pose(walk=T * 17 if run_ else None, step=0.28, bob=0.04 * abs(math.sin(T * 17)) if run_ else 0, lean=(0.14 if run_ else 0, 0, 0), turn=(0, 0, 0.45 * q), left=(-0.26, -0.26, 0.30) if run_ else vmix((-0.32, -0.20, 0.62), (-0.30, -0.12, 0.10), q), right=(0.26, -0.20, 0.30) if run_ else vmix((0.32, -0.20, 0.62), (0.30, -0.12, 0.10), q)); has.face("wow", "hurt", q, look=(0, 0.05)); lens((0.30, 2.75 - 0.2 * T, 1.52), (0.0, 0.0, 1.20), 33, (0, 0.4, 1.3), k=4, f=6); return
    stage(("hall",), (has, bib), ("table", "feast", "ladle") + SET(has)); a = s.at("صحنه"); g = max(0.05, 0.15 + 1.0 * P(T, a - 0.25, a - 0.05) + 0.9 * P(T, s.at("من"), s.at("من") + 0.2) + 1.0 * P(T, s.at("جديد"), s.at("جديد") + 0.2)); plate[has].fill(g); w = 1.0 if T > s.at("جديد") else 0
    guest(has, (0.10 - 0.10 * w, 0.0, 0.25)); has.face("hurt", "wow", P(T, a - 0.2, a), look=(0, -0.35 + 0.2 * w)); tip = 0.5 + 0.5 * math.sin((T - a) * 14); bib.at(-0.66, 3.62, 0.45, z=0.12); bib.pose(left=(-0.10, -0.46, 0.46 + 0.10 * tip), right=(0.28, -0.2, 0.1), turn=(0.15, 0, -0.15), lean=(0.10, 0, 0)); grip(); ladle.rotation_euler = (0.9, 0, -0.5); bib.face("happy", look=(-0.1, -0.35), blink=blink(T, 2)); lens((1.22, 2.36, 1.42), (-0.62, 3.05, 1.08), 34, (-0.6, 2.9, 1.2), k=6, f=5)
def hassans(T, s, m):
    a = s.at("مرتين"); stage(("hall",), (has,), ("table", "stack") + SET(has)); plate[has].fill(2.4); stack.location = (-0.24, 2.46, TOP + 0.004); slow = math.sin(T * 2.2); guest(has, (0.16 + 0.05 * slow, 0.16 + 0.03 * slow, 0.20), left=(-0.17, -0.27, TOP + 0.10 - 0.44)); z = P(T, s.at("البارحة") - 0.2, s.at("البارحة") + 0.3); has.face("hurt", "bored", z, look=(0.05, -0.2), blink=1.0 if T > s.at("هنا") + 0.25 else 0.0); lens((1.10 - 0.18 * T / s.len, 3.12, 1.36), (-0.62, 2.70, 1.06), 38, (-0.7, 2.75, 1.2), k=6, f=5)
def eat(T, s, m):
    e = s.end - 0.05; stage(("hall",), (bib,), ("table", "feast", "ladle") + SET()); [plate[p].fill(1.4) for p in SEAT]; q = P(T, e - 0.25, e); bib.at(0, 5.02, 0, z=0.24); bib.pose(left=vmix((-0.50, -0.14, 0.46), (-0.20, -0.50, 0.42), q), right=(0.20, -0.33, 0.36 + 0.03 * math.sin(T * 12)), turn=(0.05, 0.10 * math.sin(T * 4), 0.05), lean=(0.10 * q, 0, 0)); grip(); ladle.rotation_euler = (0.9 * q, 0, 0); bib.face("happy", talk=m, look=(0, -0.08), blink=blink(T, 1)); lens((0.12, 3.05 + 0.15 * T / s.len, 1.60), (-0.04, 5.0, 1.40), 36, (0, 4.85, 1.45), k=6, f=4.5)
def me(T, s, m):
    ts = [s.at("دولمة"), s.at("وتمن"), s.at("وكليچة")]; stage(("hall",), (boy,), ("table", "tower") + tuple(x for x in SET(boy) if x != f"p{IDX[boy]}")); x, y = SEAT[boy]; tower.location = (0.36, y, TOP + 0.002); hs, z = (0.155, 0.125, 0.12), 0.0
    for k, (d, t0) in enumerate(zip(tw, ts)): u = T - (t0 - 0.10); d.fill(1.0); d.o.location = (0.008 * k * math.sin(k * 2), 0.01 * k, z + 1.3 * max(0, 0.12 - u) / 0.12 * (0.5 if u > -0.2 else 1) + 0.02 * hop((u - 0.12) / 0.15)); [setattr(o, "hide_render", u < 0) for o in kids(d.o)]; z += hs[k]
    n = sum(T >= t - 0.02 for t in ts); la = ts[n - 1] if n else -9; sh = 0.03 * math.exp(-(T - la) * 7); tower.rotation_euler = (0, 0.03 * math.sin(T * 7) * n / 3, 0); up = P(T, ts[2], ts[2] + 0.3); guest(boy, (-0.05 - 0.22 * up, 0.12 * up * math.sin(T * 5), -0.30 + 0.3 * up), left=(-0.24, -0.18, 0.26 + 0.12 * up), right=(0.24, -0.18, 0.26 + 0.12 * up), bob=-sh); boy.face("think" if T < s.at("تورطت") else "wow", "hurt" if T > ts[2] + 0.5 else None, P(T, ts[2] + 0.5, ts[2] + 0.8), look=(0, 0.05 + 0.25 * up), blink=blink(T, 1)); lens((-1.18 + 0.1 * T / s.len, 2.42, 1.42), (0.62, 2.80, 1.08), 40, (0.70, 2.78, 1.15), k=6, f=5)
def table_run(T, s, m, whose=False):
    dim = 0.85; stage(("hall",), (eng, old, sam, sua) + ((bib,) if whose else ()), ("table", "feast", "hers") + SET(eng, old, sam, sua) + (("ladle",) if whose else ()), dim=dim); hers.fill(0.001); [plate[p].fill(1.5) for p in SEAT]; [eating(p, T * 0.7, k) for k, p in enumerate((eng, old, sam, sua))]; hers_spoon.location = (0.19, 4.44, TOP + 0.012)
def empty_(T, s, m):
    table_run(T, s, m); u = P(T, 0.0, s.at("فارغ") + 0.1); y = mix(1.35, 3.62, u); lens((0.10 * (1 - u), y, mix(1.72, 1.40, u)), (0.0, y + mix(1.35, 0.88, u), TOP + 0.02), 36, None, k=4, f=5)
def whose(T, s, m):
    table_run(T, s, m, True); q = P(T, 0.0, 0.55); grip(False); bib.at(0.0, 5.08, 0, z=0.24); bib.pose(left=(-0.16, -0.30, 0.24), right=(0.13, -0.31, 0.20), turn=(0.12 - 0.05 * q, 0.05, 0.22)); ladle.rotation_euler = (0.2, 0, 0); bib.face("smile", "tender", q, look=(0.25, -0.25), blink=blink(T, 1)); lens((0.0, 3.62 - 0.25 * q, mix(1.40, 1.52, q)), (0.0, mix(4.50, 5.0, q), mix(TOP + 0.02, 1.32, q)), 36, (0, mix(4.5, 4.9, q), mix(TOP, 1.4, q)), k=5, f=5)
def pair(T, dim=0.8, props=("table", "hers")):  # the boy beside her chair
    stage(("hall",), (boy, bib), props + ("ladle",) + SET(), dim=dim); hers.fill(0.001); [plate[p].fill(1.5) for p in SEAT]; boy.at(-0.56, 4.98, 1.25, z=0.10)
def ask(T, s, m):
    a, b = s.at("أكلتي"), s.end; pair(T); g = P(T, s.at("بيبي") - 0.3, s.at("بيبي")); st = P(T, b + 0.05, b + 0.3); look = P(T, s.at("بيبي"), s.at("بيبي") + 0.35); bib.at(0.06, 5.10, 0, z=0.16); boy.pose(right=vmix((0.19, 0, -0.05), (0.06, -0.34, 0.24 + 0.012 * math.sin(T * 13) * (T < a)), g), turn=(-0.30, 0.08, 0.05)); boy.face("calm", "hurt", P(T, a, a + 0.4), talk=m if T > s.at("بيبي") - 0.05 else None, look=(0.05, 0.30), blink=blink(T, 2)); bib.pose(left=vmix((-0.16, -0.32, 0.26), (-0.26, -0.24, 0.10), st), right=(0.20, -0.30, 0.18), turn=(0.12 + 0.12 * look, 0, mix(0.25, -0.62, look))); bib.face("smile", "hurt", st, look=(-0.30 * look, -0.25 - 0.1 * look), blink=blink(T, 1) if T < b else 0)
    d = T - b - 0.05
    if d < 0: grip(False); ladle.rotation_euler = (0.2, 0, 0)
    else: ladle.parent = None; u = clamp(d / 0.2); ladle.location = (mix(-0.20, -0.34, u), 4.72 - 0.08 * u, mix(0.92, TOP + 0.03, u * u) + 0.03 * hop((d - 0.2) / 0.15)); ladle.rotation_euler = (mix(0.4, 1.45, u), 0, -0.25)
    z = P(T, b, s.len); lens((-0.10 + 0.05 * z, 3.05 + 0.18 * z, 1.36), (-0.24 + 0.08 * z, 5.0, 1.17 + 0.03 * z), 35, (-0.1, 4.9, 1.2), k=5, f=4.5)
def reveal(T, s, m):
    a = s.at("محد"); q = P(T, a - 0.2, a + 0.4); stage(("hall",), (bib,), ("tears",), dim=mix(0.7, 0.35, q)); bib.at(0.06, 5.10, 0, z=0.16); bib.pose(turn=(0.10 + 0.10 * q, 0.05, -0.25 + 0.15 * q), left=(-0.10, -0.32, 0.22), right=(0.10, -0.32, 0.20)); bib.face("hurt", "sad", q, talk=m * 0.7, look=(-0.18 * (1 - q), -0.15 - 0.18 * q), blink=blink(T, 1) if T < a else 0); tear(bib, teardrops, T, s.end - 0.25); lens((-0.10, 3.22 + 0.22 * T / s.len, 1.34), (0.05, 5.0, 1.34), 50, (0.05, 4.86, 1.35), k=mix(5, 3, q), side=1)
def fill(T, s, m):
    b = s.at("وترس") - 0.05; stage(("hall",), (has, bib, boy), ("table", "hers", "ladle", "throne") + SET(), dim=0.9); [plate[p].fill(1.5) for p in SEAT]; seated(bib, 0.0, 5.02, 0, 0.50, turn=(0.16, 0.04, 0.18), left=(-0.17, -0.34, 0.27), right=(0.17, -0.34, 0.27)); bib.face("teary", look=(0.20, -0.25)); boy.at(-0.60, 4.92, 0.9, z=0.10); boy.pose(turn=(-0.05, 0.1, 0.1), left=(-0.10, -0.24, 0.26), right=(0.10, -0.24, 0.26)); boy.face("smile", look=(0.2, 0.1), blink=blink(T, 2)); g = P(T, 0, 0.55); has.at(mix(1.25, 0.60, g), mix(4.2, 4.86, g), -0.70); walk = g < 0.98; ks = [s.at("وترس"), s.at("صحنها"), s.at("بإيده")]; pour = max(math.exp(-((T - k) / 0.12) ** 2) for k in ks); hers.fill(0.001 + 0.45 * sum(P(T, k, k + 0.12) for k in ks)); has.pose(walk=T * 14 if walk else None, step=0.14, turn=(0.22, 0, -0.15), left=(-0.12, -0.44, 0.44 - 0.12 * pour), right=(0.26, -0.18, 0.12), lean=(0.08, 0, 0)); ladle.parent = has.hands[0]; ladle.location = (0, -0.03, 0.02); ladle.rotation_euler = (0.5 + 0.7 * pour, 0, -0.2); has.fingers(0, 0.8); lump.hide_render = pour > 0.6; has.face("tender", "smile", P(T, 0.5, 1.2), look=(-0.1, -0.30), blink=blink(T, 1)); lens((-0.10, 2.95 + 0.10 * T / s.len, 1.52), (0.04, 4.9, 1.20), 36, (0, 4.8, 1.2), k=5, f=5.5)
def feed(T, s, m):
    ts = [s.at("مني"), s.at("منه"), s.at("الجيران")]; stage(("hall",), (has, bib, boy, eng, sua, sam, old), ("table", "hers", "throne", "spoons") + SET()); hers.fill(1.2); [plate[p].fill(1.2) for p in SEAT]; full = sum(T > t + 0.1 for t in ts); side = (-1 if T < ts[1] - 0.25 else 1 if T < ts[2] else 0.6 * math.sin((T - ts[2]) * 6)); seated(bib, 0.0, 5.02, 0, 0.52, turn=(0.04, 0.05 * math.sin(T * 8), 0.45 * side), left=(-0.17, -0.34, 0.27), right=(0.17, -0.34, 0.27)); chew = 0.5 + 0.5 * math.sin(T * 17); bib.face("teary" if full < 1 else "happy", talk=0.9 if any(-0.12 < T - t < 0.12 for t in ts) else 0.15 + 0.35 * chew, look=(0.25 * side, -0.05), blink=1.0 if any(0.3 < T - t < 0.42 for t in ts) else 0)
    mouth = bib.on(0, -1.25, -0.5)
    for k, (p, x, y, a, h, z, t0) in enumerate(((boy, -0.54, 4.70, 1.0, 1, 0.24, ts[0]), (has, 0.62, 4.70, -0.95, 0, 0, ts[1]))):
        u = P(T, t0 - 0.35, t0) * (1 - P(T, t0 + 0.15, t0 + 0.45)); u = max(u, 0.75 * P(T, ts[2], ts[2] + 0.2) * (0.6 + 0.4 * math.sin(T * 11 + k * 3))); p.at(x, y, a, z=z); d = Vector((p.root.location.x - mouth.x, p.root.location.y - mouth.y, -0.05)).normalized(); hold = (-0.10, -0.32, 0.24) if h == 0 else (0.10, -0.32, 0.24); g = p.reach(mouth + d * mix(0.42, 0.19, u)); kw = {("left", "right")[h]: vmix(hold, g, max(0.55, u))}; p.pose(turn=(0.02, 0, 0.05), **kw); p.fingers(h, 0.7); e, b = spoons[k]; e.parent = None; w = W(p.hands[h]) @ Vector((0, -0.03, 0.05)); e.location = w; e.rotation_euler = (mouth - w).to_track_quat("Z", "Y").to_euler(); p.face("happy", look=(0.1 * (1 if k else -1), 0.05), blink=blink(T, k)); b.hide_render = T > t0 + 0.08 and T < ts[2]
    for k, (p, x, y, a, h) in enumerate(((eng, -0.92, 5.55, 0.55, 1), (sua, 0.96, 5.55, -0.55, 0), (sam, 0.36, 5.85, -0.12, 0), (old, -0.36, 5.90, 0.12, 1))):
        g = P(T, ts[2] - 0.45 + 0.1 * k, ts[2] + 0.05 + 0.1 * k); yy = mix(7.6, y, g); w = g < 0.98; arm = {("left", "right")[h]: ((-0.10 if h == 0 else 0.10), -0.44, 0.50 + 0.05 * math.sin(T * 10 + k))}
        if p in (sua, old): sit(p, x, yy, a, on=False, bob=0.03 * abs(math.sin(T * 12 + k)), turn=(0.12, 0, 0), **arm)
        else: p.at(x, yy, a); p.pose(walk=T * 15 + k if w else None, bob=0.03 * abs(math.sin(T * 12 + k)), turn=(0.12, 0, 0), **arm)
        p.fingers(h, 0.6); p.face("laugh" if k % 2 else "happy", look=(0, -0.2)); LOAF[k].parent = p.hands[h]; LOAF[k].location = (0, -0.035, 0.12); LOAF[k].rotation_euler = (PI / 2, 0.3, 0); LOAF[k].hide_render = False
    e, b = spoons[2]; e.hide_render = b.hide_render = True; [setattr(o, "hide_render", True) for o in kids(e)]; q = P(T, ts[2] - 0.4, ts[2] + 0.2); lens((0.0, mix(2.86, 2.62, q), mix(1.42, 1.62, q)), (0.0, 5.0, mix(1.26, 1.24, q)), mix(40, 32, q), (0, 4.9, 1.3), k=5, f=6)
LOAF = [bread(None) for _ in range(4)]; PROPS["loaf"] = LOAF
def full(T, s, m):
    a = s.at("شبعت"); stage(("hall",), (has, bib, boy), ("table", "hers", "throne") + SET()); hers.fill(0.5); [plate[p].fill(1.2) for p in SEAT]; q = P(T, 0, 0.2); r = P(T, a + 0.35, a + 0.6); seated(bib, 0.0, 5.02, 0, 0.52, turn=(-0.06 * q, 0.08 * math.sin(T * 9), 0.10 * math.sin(T * 5)), left=(-0.36, -0.26, 0.42 + 0.04 * math.sin(T * 14)), right=(0.36, -0.26, 0.42 - 0.04 * math.sin(T * 14))); bib.face("laugh", "love", r * (T > s.end + 0.1), talk=m if T < s.end else None, look=(0, 0), blink=0)
    for k, (p, x, y, an, z) in enumerate(((boy, -0.60, 4.86, 0.85, 0.20), (has, 0.64, 4.90, -0.75, 0))): j = 0.05 * abs(math.sin((T - a) * 9)) * r; p.at(x, y, an, z=z); p.pose(turn=(-0.05, 0, -0.35 * (1 if k == 0 else -1) * r), bob=j, left=(-0.2, -0.2, 0.3 + 0.2 * r), right=(0.2, -0.2, 0.3 + 0.2 * r)); p.face("wow" if a < T < a + 0.35 else "happy", "laugh" if r else None, r, look=(0, 0), blink=0)
    lens((0.0, 2.85 + 0.15 * T / s.len, 1.42), (0.0, 5.0, 1.26), 34, (0, 4.85, 1.35), k=5.5, f=5)
def open_(T, s, m):
    a, b = s.at("وانفتح"), s.at("بس") - 0.08
    if T < b:
        stage(("hall", "lift", "front", "doors"), (), ("lock",)); L.floor(9); o = P(T, a + 0.30, a + 0.85); L.doors(o); d = max(0, T - a - 0.08); lock.location = (0.05 * d, -0.09 + 0.25 * d, max(0.13, 1.12 - 4.9 * d * d)); lock.rotation_euler = (min(1.5, d * 3), 0.3 * d, 0); lens((0.25, 2.60 - 0.25 * T, 1.40), (0, 0, 1.05), 34, (0, 0, 1.1), k=4, f=6); return
    stage(("hall",), GUESTS + (bib,), ("table", "feast", "hers", "throne") + SET(*GUESTS)); hers.fill(1.0); [plate[p].fill(1.2) for p in SEAT]; [eating(p, T, k, "laugh" if k % 2 else "happy") for k, p in enumerate(GUESTS)]; u = 0.5 + 0.5 * math.sin(T * 5); seated(bib, 0.0, 5.02, 0, 0.56, turn=(0.06, 0.05 * math.sin(T * 3), 0.2 * math.sin(T * 1.7)), left=(-0.17, -0.34, 0.22), right=vmix((0.12, -0.42, 0.22), (0.06, -0.34, 0.56), u)); bib.fingers(1, 0.7); bib.face("happy", talk=0.4 * u, look=(0, 0), blink=blink(T, 1)); v = P(T, b, s.len); lens((0.0, 0.95 - 0.35 * v, 1.90), (0, 4.0, 1.02), 30, (0, 4.2, 1.2), k=2.2, f=7)
def you(T, s, m):
    stage(("hall",), GUESTS + (bib,), ("table", "feast", "hers", "throne") + tuple(x for x in SET(*[p for p in GUESTS if p is not boy]))); hers.fill(1.0); [plate[p].fill(1.2) for p in SEAT]; [eating(p, T, k) for k, p in enumerate(GUESTS) if p is not boy]; seated(bib, 0.0, 5.02, 0, 0.56, turn=(0.04, 0.05, 0.0), left=(-0.17, -0.34, 0.27), right=(0.17, -0.34, 0.27)); bib.face("love"); g = P(T, 0.0, 0.22); j = 0.02 * hop((T - s.at("منو")) / 0.3); boy.at(0.0, 1.62, 0.04); boy.fingers(1, 0, point=True); boy.pose(right=vmix((0.19, 0, -0.05), (0.13, -0.36, 0.26 + 0.015 * math.sin(T * 8)), g), turn=(0, 0.14 * g, 0), bob=j); boy.face("smile", look=(0, 0.06), blink=blink(T, 1)); lens((0.02, -0.02 + 0.08 * T / s.len, 1.16), (0.0, 1.62, 0.92), 36, (0, 1.42, 0.9), k=9, f=4)
def nexts(T, s, m):
    a = s.at("باچر"); e = s.end + 0.70; stage(("hall", "lift", "front", "doors"), (kar,), ("cartons",)); o = P(T, 0.25, 0.75) * (1 - P(T, e, e + 0.42)); L.doors(0.94 * o); L.floor(9 if T < 0.15 else 10)
    for c, (x, y, z), an in cartons: c.location = (x, y, z); c.rotation_euler = (0, 0, an)
    kar.at(0, -0.86, PI); u = T - a + 0.12; f = clamp(u / 0.16); q = P(T, a, a + 0.12); kar.pose(left=vmix((-0.27, -0.05, 0.0), (-0.24, -0.38, 0.30), q), right=vmix((0.27, -0.05, 0.0), (0.24, -0.38, 0.30), q), turn=(0.03, 0.05 * math.sin(T * 3), 0), bob=-0.07 * math.exp(-max(0, T - a) * 6) * (T > a)); kar.face("smile", "wow", q, look=(0, 0.1 * q), blink=blink(T, 1) if T < a else 0); h = kar.leg + 0.44; big.location = (0, -0.86 + 0.42, mix(2.6, h, f * f) + 0.02 * hop((u - 0.16) / 0.15) - 0.07 * math.exp(-max(0, T - a) * 6) * (T > a)); big.rotation_euler = (0, 0.04 * math.sin(T * 9) * (T > a), 0); [setattr(x, "hide_render", u < 0) for x in kids(big)]; lens((0, 2.75 - 0.35 * T / s.len, 1.42), (0, 0, 1.50), 38, (0, -0.4, 1.2), k=5, f=5)
def reset():
    for o in teardrops: o.parent = bib.h
run(dict(hook=hook, lock=lockd, hassan=hassans, eat=eat, me=me, empty=empty_, whose=whose, ask=ask, reveal=reveal, fill=fill, feed=feed, full=full, open=open_, you=you, next=nexts), reset)
