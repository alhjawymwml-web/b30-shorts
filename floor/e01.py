"""Story 1, the eighth floor: everybody has a number over the head.
python floor/e01.py DIR OUTDIR PART PARTS WIDTH SAMPLES [hook:0.5,eng:0.9 or picture numbers]   (DIR has t.json, phone.png, bag.png, bold.ttf)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
from people import *
DIR, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); PART, PARTS, WID, SAM = map(int, sys.argv[3:7]); tm = json.load(open(f"{DIR}/t.json", encoding="utf-8")); FPS = 24; N = int(tm["total"] * FPS)


class Sc:
    def __init__(s, d): s.__dict__.update(d)
    def at(s, word, off=0.0): return next(b for a, b in s.w if a.startswith(word)) + off
SCENES = [Sc(d) for d in tm["scenes"]]; ST = {s.name: s for s in SCENES}
FR = list(range(N * PART // PARTS, N * (PART + 1) // PARTS))
if len(sys.argv) > 7: FR = [int((ST[a].t + ST[a].len * float(b)) * FPS) if b else int(a) for a, _, b in (q.partition(":") for q in sys.argv[7].split(","))]

F = bpy.data.fonts.load(f"{DIR}/bold.ttf"); corridor(8, F); L = Lift(F); bakery(); LIT = [(o, o.data.energy) for n in ("hall",) for o in SETS[n] if o.type == "LIGHT"]
boy, eng, sam, old, ma, sua, kar, has, bib = alawi(), engineer(), samer(), yousif(), mum(), suad(), karrar(), hassan(), bibi(); ALL = [boy, eng, sam, old, ma, sua, kar, has, bib]
for p, n in ((eng, 340), (sam, 2), (old, 0), (sua, 57), (kar, 129), (has, 2600), (boy, 9125), (ma, 0), (bib, 0)): p.sign.set(n)
cam = camera(); sky = world("#ffeedb", 0.55); render(WID, SAM); key = lamp("AREA", (0, 0, 2), 0, "#fff0dc", 0.9)
sack, loaves = bag(f"{DIR}/bag.png", boy.body); sack.scale = (0.74,) * 3; phone = Phone(f"{DIR}/phone.png"); seat = chair(); table = empty(None, (0, -0.60, 0)); lathe([(0.0, 0.60), (0.47, 0.60), (0.49, 0.615), (0.47, 0.63), (0.0, 0.63)], mat("#f6ead0", 0.5), table, n=48, k=12, cap=False); lathe([(0.20, 0.0), (0.05, 0.05), (0.04, 0.55), (0.12, 0.61)], mat("#7d4522", 0.5), table, n=24); pot = teapot(); cup, cup2 = istikan(table, (0.08, 0.05, 0.63), 1.35), istikan(table, (-0.22, -0.12, 0.63), 1.35); stream = tube([(0, 0, 0), (0, 0, -1)], [0.0065, 0.0045], mat("#a33310", 0.1, coat=1), None, 2)
two = [bread(None) for _ in range(2)]; plates = empty(bib.body); [lathe([(0.0, 0.0), (0.07, 0.002), (0.135, 0.022), (0.14, 0.026), (0.07, 0.008), (0.0, 0.006)], mat(["#fbf7ef", "#e8f2f4"][k % 2], 0.2, coat=1), plates, (0.006 * math.sin(k * 3), 0, k * 0.022), n=36, k=14, cap=False) for k in range(9)]; [bread(plates, (0.03 * (k - 1), 0.02 * k, 0.225 + 0.03 * k), (0, 0, k * 1.3)) for k in range(3)]; ladle = empty(None); tube([(0, 0, 0), (0, 0, 0.34)], [0.011, 0.011], mat("#d9dde0", 0.25, metal=1), ladle, 4); ball((0.055, 0.055, 0.035), mat("#d9dde0", 0.25, metal=1), ladle, (0, -0.03, 0.37))
tears = [ball((0.017, 0.012, 0.024), mat("#bfe4ff", 0.05, coat=1, emit=0.25), old.h, n=16) for _ in (0, 1)]
rnd = random.Random(7); PILE = []; H_, R_ = 1.10, 1.02  # the mountain of 340 loaves
hill = lathe([(R_ * 0.97, 0), (R_ * 0.72, H_ * 0.27), (R_ * 0.45, H_ * 0.52), (0.30, H_ * 0.78), (0.23, H_ * 0.90)], mat("#7a4218", 0.9, bump=1.0, scale=16), None, n=40)
slope = lambda q: H_ * (1 - (max(0.0, q - 0.20) / (R_ - 0.20)) ** 0.92) if q > 0.20 else H_ * 0.95
FILL = []
for k in range(430):  # more loaves on the side of the camera, so that nothing of the hill shows
    a, q = rnd.uniform(-PI, 0) + 0.25 * rnd.uniform(-1, 1), 0.16 + math.sqrt(rnd.random()) * (R_ - 0.16); t_ = math.atan2(H_, R_ - 0.20); FILL.append(bread(hill, (q * math.cos(a), q * math.sin(a), max(0.02, slope(q) + rnd.uniform(-0.03, 0.03))), (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.4, 0.4) + t_ * 0.6 * math.cos(a), rnd.uniform(0, 6)), rnd.uniform(1.15, 1.45)))
for k in range(340):
    a, q = rnd.uniform(0, 2 * PI), math.sqrt(rnd.random()) * R_; z = H_ * (1 - (max(0.0, q - 0.20) / (R_ - 0.20)) ** 0.92) - 0.02 if q > 0.20 else H_ * 0.93; PILE.append((bread(None), Vector((q * math.cos(a), q * math.sin(a), max(0.03, z + rnd.uniform(-0.02, 0.05)))), (rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7), rnd.uniform(0, 6)), rnd.random()))
CRUMB = [ball((0.006, 0.006, 0.004), mat("#d9a45c", 0.8), None, n=8) for _ in range(6)]
PROPS = {"sack": [sack] + list(sack.children_recursive), "phone": [phone.o] + list(phone.o.children_recursive), "chair": [seat] + list(seat.children_recursive), "table": [table, pot, stream] + list(table.children_recursive) + list(pot.children_recursive), "two": two, "bib": [plates, ladle] + list(plates.children_recursive) + list(ladle.children_recursive), "tears": tears, "pile": [hill] + FILL + [b for b, *_ in PILE], "crumb": CRUMB}


def stage(rooms, people, props=(), signs=True, dim=1.0, air=0.55):  # who and what is in the picture. The rest is hidden
    if stage.last != (rooms, people, props, signs):
        show(*rooms); stage.last = (rooms, people, props, signs)
        for p in ALL: p.hide(p not in people)
        for p in people: p.sign.hide(not (signs if isinstance(signs, bool) else p in signs) or p in (ma, bib))
        for n, os_ in PROPS.items():
            for o in os_: o.hide_render = n not in props
    for o, e in LIT: o.data.energy = e * dim
    sky[1].default_value = air * mix(0.30, 1, dim)
stage.last = None
def lens(pos, to, mm=40, focus=None, k=9.0, f=3.5, roll=0.0, side=-1, col="#fff0dc"):  # the camera, and a soft light beside it on the faces
    aim(cam, pos, to, mm, focus, roll, f); a, b = Vector(pos), Vector(focus or to); d = (b - a).normalized(); r = d.cross(Vector((0, 0, 1))).normalized(); key.location = a + d * min(0.5, (b - a).length * 0.3) + r * side * 0.75 + Vector((0, 0, 0.55)); key.rotation_euler = (b - key.location).to_track_quat("-Z", "Y").to_euler(); key.data.energy = k * (b - Vector(key.location)).length ** 2; key.data.color = rgb(col)
P = lambda T, a, b: ez((T - a) / max(1e-6, b - a))
yaw = lambda x, y, tx, ty: math.atan2(tx - x, -(ty - y))
wrap = lambda a: (a + PI) % (2 * PI) - PI
def toward(p, tx, ty, lim=1.15): r = p.root; return clamp(wrap(yaw(r.location.x, r.location.y, tx, ty) - r.rotation_euler.z), -lim, lim)
blink = lambda t, k=0.0: 1.0 if (t + k * 1.37) % (2.6 + (k % 3) * 0.5) < 0.12 else 0.0
hop = lambda x: 4 * x * (1 - x) if 0 < x < 1 else 0.0
HUG = dict(left=(-0.165, -0.17, 0.12), right=(0.165, -0.17, 0.12))
def carry(at=(0, -0.205, 0.02), rot=(0, 0, 0)): sack.location, sack.rotation_euler = at, rot


def seated(x, y, a): seat.location = (x - 0.10 * math.sin(a), y + 0.10 * math.cos(a), 0); seat.rotation_euler = (0, 0, a)
LAP = dict(left=(-0.12, -0.36, 0.08), right=(0.13, -0.34, 0.08))
def weep(p, T, t0, wide=0.0):  # two tears run down the cheeks of p
    for k, o in enumerate(tears):
        q, u = (-1, 1)[k], clamp((T - t0 - 0.45 * k) / 1.5); o.parent = p.h; o.hide_render = u <= 0 or u >= 1; o.location = p.front(q * mix(0.40, 0.50, u ** 0.6) * p.R, mix(-0.16, -0.72, u ** 1.5) * p.R, 0.004); o.scale = (1, 1, min(1, u * 5) * (1 + 0.4 * u))
def beat(p, T, t0, k=0.35): p.sign.o.scale = (1 + (k * math.exp(-(T - t0) * 7) if T >= t0 else 0),) * 3


def hook(T, s, m):
    stage(("hall", "lift", "front", "doors"), (boy, eng, sam, old, sua, kar, has), ("sack",), signs=(eng, sam, old, sua, kar, has)); L.doors(0.62 + 0.38 * P(T, 0, 0.45)); L.floor(8); carry((0.02, 0.17, 0.05), (-0.12, 0, PI)); b = 0.42 + 0.16 * P(T, 0.1, 1.1); n = s.at("رقم")
    boy.at(0.0, b, PI); boy.pose(bob=0.006 * math.sin(T * 5), walk=T * 9 if T < 1.1 else None, step=0.06, turn=(0.10 - 0.12 * P(T, n - 0.3, n), 0.05 * math.sin(T * 2), 0.18 * math.sin(T * 1.7)))
    for k, (p, x, y, t0, fe) in enumerate(((eng, -0.92, 2.75, 0.25, "smile"), (sam, 0.94, 3.30, 0.9, "bored"), (kar, -0.86, 4.7, 0.5, "calm"), (old, 0.56, 5.1, 0.7, "sad"), (sua, -0.22, 6.4, 0.4, "calm"), (has, 1.10, 6.9, 0.6, "smile"))):
        a = 0.55 * (1 if x < 0 else -1); p.at(x, y, a); q = P(T, t0, t0 + 0.35); h = mix(-a * 1.5, toward(p, 0, b), q); p.face(fe, look=(mix(-0.4 if x < 0 else 0.4, 0, q), -0.22 * q), blink=blink(T, k)); p.sign.o.scale = ((1.25 if y < 4 else 1.45) * (1 + 0.22 * math.exp(-max(0, T - n - 0.05 * k) * 7) * (T > n + 0.05 * k)),) * 3; p.sign.o.rotation_euler.z = -a
        if p is old: sit(old, x, y, a, on=False, turn=(0.1, 0, h))
        else: p.pose(turn=(0.10 * q, 0, h), bob=0.004 * math.sin(T * 3 + k), **(dict(right=(0.12, -0.33, 0.30)) if p is sam else {}))
    lens((0.05, -1.60 + 0.34 * T / s.len, 1.56), (0, 3.0, 1.14), 30, (0, 2.9, 1.2), k=2.2, f=6)
def ask(T, s, m):
    stage(("hall",), (boy, eng, sam, kar), ("sack",), signs=(eng, sam, kar)); carry((0.0, 0.17, 0.05), (-0.12, 0, PI)); w, q = s.at("شنو"), s.at("سكتوا"); look = mix(-0.75, 0.75, P(T, 0.45, 1.25)) * (1 - P(T, q, q + 0.4)); boy.at(0, 2.5, 0); boy.pose(turn=(-0.30 + 0.25 * P(T, q + 0.1, q + 0.5), 0, look * 0.8), left=(-0.20, -0.17, 0.20) if T < q else None, right=(0.20, -0.17, 0.20) if T < q else None); boy.face("wow", "bored", P(T, q + 0.15, q + 0.5), talk=m if w - 0.05 < T < q - 0.25 else None, look=(look * 0.35, 0.30 * (1 - P(T, q, q + 0.4))), blink=blink(T, 1))
    for k, (p, x, y, side) in enumerate(((eng, -0.52, 2.86, -1), (sam, 0.52, 2.90, 1), (kar, 0.02, 3.72, 1))):
        p.at(x, y, 0.55 if x < -0.1 else -0.55 if x > 0.1 else 0); a = P(T, q + 0.05 * k, q + 0.05 * k + 0.28); h = mix(toward(p, 0, 2.5), side * 0.75, a); p.face("calm", "think", a, look=(0.55 * side * a, mix(-0.35, 0.35, a)), blink=blink(T, k + 2)); p.pose(turn=(mix(0.22, -0.18, a), 0, h), bob=0.004 * math.sin(T * 3 + k)); p.sign.o.rotation_euler.z = -p.root.rotation_euler.z
    lens((0.0, 0.22 + 0.12 * T / s.len, 1.18), (0, 2.7, 1.16), 32, (0, 2.55, 1.0), k=5)
def idea(T, s, m):
    c = s.at("فگلت") - 0.08; b = s.at("الصمون!") if any(w == "الصمون!" for w, _ in s.w) else s.w[-1][1]
    if T < c:  # he walks through the corridor with his bag
        stage(("hall",), (boy,), ("sack",), signs=False); carry(); y = 5.4 - 0.86 * T; boy.at(0.02, y, 0.06 * math.sin(T * 2)); boy.pose(**HUG, walk=T * 10.4, step=0.13, bob=0.018 * abs(math.sin(T * 10.4)), turn=(-0.04, 0.09 * math.sin(T * 5.2), 0.10 * math.sin(T * 1.3))); boy.face("happy", look=(0.10 * math.sin(T * 2), 0.05), blink=blink(T, 2)); lens((0.24, y - 1.95, 0.86), (0, y, 0.74), 38, (0, y - 0.15, 0.8), k=9); return
    stage(("hall",), (boy,), ("sack", "two"), signs=False); carry(); boy.at(0, 2.4, 0); g = P(T, b - 0.22, b + 0.02); j = hop((T - b) / 0.28) * 0.06; boy.pose(left=HUG["left"], right=vmix((0.165, -0.17, 0.12), (0.30, -0.20, 0.48), g), bob=j + 0.006 * math.sin(T * 5), turn=(-0.05, 0.10 * math.sin(T * 1.8) + 0.08 * g, 0.06)); boy.fingers(1, 0.55 * g); boy.face("think", "happy", P(T, b - 0.12, b + 0.05), look=mix_look((-0.35, 0.40), (0.05, 0.05), g), blink=blink(T, 2)); two[1].hide_render = True; two[0].hide_render = g < 0.05; two[0].parent = boy.hands[1]; two[0].location = (0, -0.035, 0.105); two[0].rotation_euler = (PI / 2, 0.25, 0); lens((0.10, 0.92 - 0.08 * (T - c), 0.92), (0.07, 2.4, 0.82), 40, (0, 2.2, 0.85), k=9)
mix_look = lambda a, b, k: (mix(a[0], b[0], k), mix(a[1], b[1], k))
def engs(T, s, m):
    a = s.at("انطيته") - 0.06; e = a + 1.45; X, Y = -0.10, 3.5; eng.at(X, Y, 0.05)
    if T < a:
        stage(("hall",), (eng,), (), signs=(eng,)); n = s.at("ثلثمية"); beat(eng, T, n); eng.pose(turn=(0.02, 0.05 * math.sin(T * 2), 0.10 * math.sin(T * 1.4)), right=(0.20, -0.20, 0.36 + 0.02 * math.sin(T * 7))); eng.face("smile", look=(0, 0.10 + 0.3 * P(T, n - 0.1, n + 0.1)), blink=blink(T, 1)); lens((0.12, 1.75 - 0.10 * T, 1.52), (X, 3.5, 1.60), 44, (X, 3.25, 1.5), k=7); return
    stage(("hall",), (boy, eng), ("pile",), signs=(eng,)); eng.sign.o.scale = (1,) * 3; up = P(T, a + 0.10, e); fe = P(T, a - 0.1, a + 0.15); end = P(T, e, e + 0.2); eng.face("wow", "bored", P(T, e + 0.1, e + 0.25), look=(0.25 * math.sin(T * 9) * fe * (1 - end), mix(-0.25, 0.45, fe) * (1 - end)), blink=1.0 if e + 0.45 < T < e + 0.57 else 0); eng.pose(left=vmix((-0.27, -0.02, -0.05), (-0.62, -0.10, 0.62), fe), right=vmix((0.27, -0.02, -0.05), (0.62, -0.10, 0.62), fe), turn=(-0.15 * fe * (1 - end), 0.10 * end, 0))
    hill.location = (X, Y, -0.02); hill.scale = (0.4 + 0.6 * up, 0.4 + 0.6 * up, max(0.001, up * 0.97)); hill.hide_render = up < 0.03
    for o in FILL: o.hide_render = up < 0.12
    for k, (o, p, r, u) in enumerate(PILE):
        t1 = a + 0.12 + 1.30 * (0.55 * p.z / H_ + 0.45 * u); d = t1 - T; r0 = math.hypot(p.x, p.y) or 0.01; f = 1 + (max(r0, 0.47) / r0 - 1) * clamp(d / 0.1); fx, fy = p.x * f, p.y * f; fy += (-0.34 if fy < 0 else 0.34) * clamp(d / 0.1) * (abs(fy + 0.05) < 0.22 and abs(fx) < 0.85)  # a falling loaf goes past him, not through him
        z = p.z * (min(1, up + 0.25) if d <= 0 else 1) + (max(0, d) * 5.2 + 2.5 * max(0, d) ** 2) + (0.05 * hop(-d / 0.16) if d <= 0 else 0); o.location = (X + fx, Y + fy, z); o.rotation_euler = (r[0] + 5 * max(0, d), r[1], r[2]); o.scale = (1.25,) * 3; o.hide_render = d > 0.75
    o = PILE[0][0]; d = max(0, e + 0.12 - T); h = eng.on(0, 0, 1.42); o.location = (h.x, h.y, h.z + 6 * d + 0.05 * hop((T - e - 0.12) / 0.2)); o.rotation_euler = (0.1, 0.05, 0.5); o.hide_render = d > 0.4
    boy.at(0.80, 2.62, -0.95); boy.face("happy" if T < e else "smile", look=(0, 0.25), blink=blink(T, 3)); c = 0.10 * math.sin(T * 16) * (T > e); boy.pose(left=(-0.10, -0.22, 0.22 + c), right=(0.10, -0.22, 0.22 - c), turn=(-0.2, 0, -0.25), bob=0.02 * abs(math.sin(T * 7)) * fe)
    lens((0.42, 0.42, 1.30), (0.16, 3.3, 0.98), 34, (X, Y - 0.4, 1.2), k=5, f=5)
def sams(T, s, m):
    a = s.at("انطيته") - 0.06; g = s.at("وما"); sam.at(0, 3.1, 0.0); phone.o.parent = sam.body; phone.o.location = (-0.035, -0.375, 0.40); phone.o.rotation_euler = (-0.75, 0, PI); phone.ring(False); sam.fingers(0, 0.55); hold = (-0.06, -0.33, 0.34)
    if T < a:
        stage(("hall",), (sam,), ("phone",), signs=(sam,)); beat(sam, T, s.at("اثنين")); sam.pose(left=hold, turn=(0.22, -0.03, 0.05 * math.sin(T)), right=(0.05, -0.36, 0.38 + 0.012 * math.sin(T * 14))); sam.fingers(1, 0, point=True); sam.face("bored", look=(-0.10, -0.50), blink=blink(T, 1)); lens((-0.15, 1.40 - 0.10 * T, 1.40), (0.0, 3.1, 1.52), 42, (0, 2.85, 1.4), k=7); return
    stage(("hall",), (boy, sam), ("phone", "two"), signs=(sam,)); sam.sign.o.scale = (1,) * 3; give = P(T, a, a + 0.25); take = T > a + 0.42; put_ = P(T, a + 0.45, a + 0.80); up = P(T, g - 0.10, g + 0.35); tk = up > 0.95; sam.face("bored", look=(-0.12, -0.50), talk=m * 0.8 if tk else None, blink=blink(T, 1)); sam.pose(turn=(0.24, -0.08 * up, 0.05 * math.sin(T)), left=hold)
    ear = sam.on(1.12, -0.22, -0.20); h = vmix(vmix((0.27, -0.03, -0.08), (0.36, -0.28, 0.16), P(T, a - 0.05, a + 0.35)), sam.reach(ear + Vector((0.055, -0.03, -0.05))), up); sam.pose(turn=(0.24, -0.08 * up, 0.05 * math.sin(T)), left=hold, right=h, way=[None, (0.9, 0.2, -0.5)]); sam.fingers(1, 0.55 if take else 0.1)
    boy.at(0.62, 2.56, -2.25); gv = give * (1 - P(T, a + 0.55, a + 0.85)); boy.pose(turn=(-0.30, 0, 0.10)); boy.pose(left=vmix((-0.19, 0.0, -0.05), boy.reach(W(sam.root) @ Vector((0.34, -0.40, 0.86))), gv), turn=(-0.30, 0, 0.10)); boy.face("smile", look=(0, 0.4), blink=blink(T, 2))
    for k, o in enumerate(two):
        if not take: o.parent = boy.hands[0]; o.location = (0.05 * k - 0.02, -0.035, 0.11 + 0.02 * k); o.rotation_euler = (PI / 2, 0.3 * k, 0)
        elif k == 0: o.parent = sam.body; o.location = sam.chest(0.095, 0.66, 0.012); o.rotation_euler = (0.1, PI / 2 - 0.15, 0)  # one in the pocket of the jacket
        elif up < 0.6: o.parent = sam.hands[1]; o.location = (0, -0.04, 0.10); o.rotation_euler = (PI / 2, 0, 0)
        else: o.parent = sam.h; o.location = (1.10 * sam.R, -0.36 * sam.R, -0.34 * sam.R); o.rotation_euler = Vector((-0.10, -0.52, -0.78)).to_track_quat("X", "Z").to_euler()  # and one at his ear, like a telephone
    lens((-0.10, 0.92 - 0.06 * T / s.len, 1.34), (0.10, 3.0, 1.24), 42, (0, 2.9, 1.35), k=7)
def zero(T, s, m):
    stage(("hall",), (boy, old), ("chair", "sack", "crumb"), signs=(old,)); a, b = s.at("گلت"), s.at("هم"); X, Y = -0.55, 4.5; seated(X, Y, 0.30); sit(old, X, Y, 0.30, turn=(0.12, 0, 0.18), **LAP); beat(old, T, s.at("صفر")); old.face("sad", look=(0.25, -0.15), blink=blink(T, 1)); u = P(T, a - 0.45, a - 0.1); sh = math.sin(T * 30) * 0.02 * (a - 0.1 < T < b + 0.5)
    boy.at(0.42, 3.9, -0.25); carry((0.0, -0.27, mix(0.05, 0.51, u) + sh), (mix(0, PI * 0.93, u), 0, 0)); boy.pose(left=vmix((-0.165, -0.17, 0.12), (-0.15, -0.25, 0.37 + sh), u), right=vmix((0.165, -0.17, 0.12), (0.15, -0.25, 0.37 + sh), u), turn=(0.12 * u * (1 - P(T, b + 0.2, b + 0.5)), 0, 0.15)); boy.face("think" if T < b else "laugh", look=(0, -0.25 if T < b else 0.05), blink=blink(T, 3))
    for o in loaves: o.hide_render = T > 0.02 and u > 0.12
    for k, o in enumerate(CRUMB): d = T - a - 0.10 * k; w = W(boy.root) @ Vector((0.05 * math.sin(k * 2.2), -0.27, 0)); o.location = (w.x, w.y, max(0.006, 0.52 - 4.9 * max(0, d) ** 2)); o.hide_render = d < 0
    lens((0.30, 1.55, 1.20), (-0.10, 4.4, 1.02), 36, (-0.1, 4.2, 0.95), k=6, f=5)
def tearf(T, s, m):
    stage(("hall",), (old,), ("chair", "tears"), dim=0.72); X, Y = -0.62, 4.6; seated(X, Y, 0); a = s.at("نزلت") - 0.15; q = P(T, 0.2, a + 0.2); sit(old, X, Y, 0.0, turn=(0.08 + 0.10 * q, 0.04, 0.05), **LAP); old.face("sad", "cry", q, look=(0.05, -0.35), blink=blink(T, 1) if T < a else 0); weep(old, T, a); lens((X + 0.10, 2.72 - 0.26 * T / s.len, 1.28), (X, 4.6, 1.42), 55, (X, 4.35, 1.2), k=7, side=1)
def kind(T, s, m):
    stage(("hall",), (boy, old), ("chair", "two"), signs=False, dim=0.8); X, Y = -0.30, 4.95; seated(X, Y, PI); sit(old, X, Y, PI, turn=(0.15, 0, -0.1), **LAP); boy.at(-0.02, 5.75, 0.10); q = P(T, 0.4, 0.8); boy.pose(left=vmix((-0.19, 0, -0.05), (-0.06, -0.36, 0.24), q), right=vmix((0.19, 0, -0.05), (0.07, -0.36, 0.24), q), turn=(-0.12, 0.12, -0.10), bob=0.006 * math.sin(T * 5)); boy.face("hurt", "smile", P(T, s.at("أجيبلك"), s.at("أجيبلك") + 0.3), talk=m if T > s.at("لا") - 0.05 else None, look=(-0.12, 0.10), blink=blink(T, 2))
    two[0].parent = boy.body; two[0].location = (0.005, -0.40, 0.29); two[0].rotation_euler = (0.25, 0, 0.1); two[0].hide_render = q < 0.2; two[1].hide_render = True; lens((0.14, 4.05, 1.22), (0.0, 5.75, 0.84), 44, (0, 5.6, 0.9), k=8)
def smile(T, s, m):
    stage(("hall",), (boy, old), ("chair",), signs=(old,), dim=0.85); X, Y = -0.42, 4.62; seated(X, Y, 0.80); a = s.at("ومسح"); q = P(T, a - 0.3, a + 0.1); r = math.sin((T - a) * 8) * (T > a); boy.at(0.17, 4.20, -1.05); boy.pose(turn=(-0.20 + 0.04 * r, 0.10 * r, 0.10)); boy.face("calm", "smile", q, look=(-0.10, 0.35), blink=blink(T, 3)); h = boy.on(-0.25 + 0.16 * r, -0.10, 1.26)
    kw = dict(turn=(0.12, 0.05, 0.12), right=LAP["right"]); sit(old, X, Y, 0.80, **kw, left=LAP["left"]); h = old.reach(h); sit(old, X, Y, 0.80, **kw, left=vmix(LAP["left"], h, q)); old.fingers(0, 0.25); old.face("teary", "love" if T > a else "tender", P(T, a - 0.2, a + 0.2), look=(0.05, -0.30), blink=0); lens((0.44, 2.05, 1.18), (-0.12, 4.45, 1.14), 40, (-0.12, 4.4, 1.05), k=6)
def say(T, s, m):
    stage(("hall",), (old,), ("chair",), dim=0.8); X, Y = -0.40, 4.6; seated(X, Y, 0.3); sit(old, X, Y, 0.30, turn=(0.06 + 0.04 * math.sin(T * 3), 0.04, 0.05), **LAP); old.face("tender", talk=m, look=(0.12, -0.25), blink=blink(T, 1)); lens((0.02, 2.62, 1.24), (X, 4.6, 1.41), 52, (X, 4.35, 1.2), k=7)
def reveal(T, s, m):
    a = s.at("تشوف"); q = P(T, a - 0.45, a + 0.15); stage(("hall",), (old,), ("chair",), dim=mix(0.8, 0.16, q)); X, Y = -0.40, 4.6; seated(X, Y, 0.3); z = P(T, a, s.len); sit(old, X, Y, 0.30, turn=(0.05 - 0.22 * q, 0.04, 0.05), **LAP); beat(old, T, s.end + 0.2, 0.12); old.face("tender", "sad", q, talk=m, look=(0.10 * (1 - q), mix(-0.25, 0.42, q)), blink=blink(T, 1) if T < a else 0); lens((0.02 - 0.20 * q, 2.62 - 0.30 * z, 1.24), (X, 4.6, mix(1.41, 1.56, q)), mix(52, 60, q), (X, 4.35, 1.3), k=mix(7, 1.2, q))
def phones(T, s, m):
    a, c = s.at("دگ"), s.at("وكتم") + 0.12; n = s.at("أمه"); stage(("hall",), (boy, sam), ("phone",), signs=False, dim=0.55); sam.at(0, 3.1, 0.0)
    for o in [sam.h] + list(sam.h.children_recursive): o.hide_render = True
    v = 0.004 * math.sin(T * 130) * (a < T < c and (T - a) % 1.3 < 0.45); sam.pose(left=(-0.045 + v, -0.42, 0.30), right=vmix((0.27, -0.03, -0.08), vmix((0.13, -0.46, 0.26), (0.045, -0.47, 0.27), P(T, c - 0.18, c)), P(T, n + 0.2, c - 0.2)), turn=(0.3, 0, 0)); sam.fingers(0, 0.75); sam.fingers(1, 0, point=True); phone.o.parent = sam.body; phone.o.location = (-0.015 + v, -0.48, 0.42); phone.o.rotation_euler = (-0.62, 0.02, PI); phone.ring(a <= T < c); z = 0.55 * P(T, n - 0.1, n + 0.1)
    boy.at(0.05, 1.92, PI); q = P(T, c, c + 0.25); boy.pose(turn=(-0.45, 0, 0)); boy.face("calm", "hurt", q, look=(-0.05, 0.3), blink=blink(T, 1)); lens((0.0, 2.98 - 0.10 * z, 1.52 - 0.10 * z), vmix((0.0, 2.42, 0.92), (-0.01, 2.60, 1.02), z), 36 + 12 * z, (0, 2.62, 1.0), k=5)
def dropf(T, s, m):
    a = s.at("واحد"); stage(("hall",), (sam,), (), dim=0.5); q = T >= a; sam.sign.set(1 if q else 2); sh = 0.03 * math.exp(-(T - a) * 7) * math.sin((T - a) * 60) if q else 0; f = not q and T > a - 0.35 and int(T * 24) % 3 == 0; sam.sign.o.scale = (1.15 + 0.5 * math.exp(-(T - a) * 8) if q else 1.15,) * 3; sam.sign.hide(f)
    sam.sign.o.rotation_euler.y = sh * 2; sam.at(0, 3.1, 0.12); sam.pose(left=(-0.06, -0.33, 0.34), turn=(0.26, 0, 0.0)); sam.face("bored", look=(-0.1, -0.5), blink=blink(T, 1)); lens((0.16, 1.50 - 0.14 * T / s.len, 1.44), (0.0, 3.1, 1.74), 58, (0, 3.0, 1.9), k=4)
def grab(T, s, m):
    stage(("hall",), (boy, sam), ("phone",), signs=(sam,), dim=0.9); sam.sign.set(1); sam.sign.o.scale = (1,) * 3; sam.sign.o.rotation_euler.y = 0; j = hop((T - 0.05) / 0.50); g = 0.28; q = T > g; a = s.at("خالة"); X = mix(0.62, 0.52, P(T, 0, 0.5)); sam.at(-0.22, 3.1, 0.10); sam.face("bored" if not q else "wow", look=(0.35, -0.35), blink=0); sam.pose(left=(-0.20, -0.30, 0.42) if q else (-0.06, -0.33, 0.34), right=(0.30, -0.28, 0.46) if q else (0.10, -0.33, 0.32), turn=(0.12, 0, 0.35), lean=(-0.10 * P(T, g, g + 0.2), 0, 0))
    boy.at(X, 2.62, mix(-1.3, -0.12, P(T, 0.35, 0.65)), z=0.42 * j); sh = T > a - 0.1; boy.face("angry" if not sh else "shout", talk=(0.35 + m * 0.75) if sh and m > 0.05 else (m if T > s.at("وصحت") else None), look=(-0.1, 0.05)); up = P(T, 0.4, 0.65); boy.pose(left=vmix((-0.10, -0.30, 0.52), (-0.13, -0.27, 0.24), up), right=vmix((0.05, -0.30, 0.52), (0.26, -0.18, 0.36), up), turn=(0.03, 0.08 * math.sin(T * 14) * sh, 0), bob=0.015 * abs(math.sin(T * 15)) * sh); boy.fingers(0, 0.6 if q else 0.1)
    if q: phone.o.parent = boy.body; phone.o.location = vmix((-0.05, -0.36, 0.60), (-0.035, -0.33, 0.305), up); phone.o.rotation_euler = vmix((0.2, 0, 0.5), (-1.05, 0, PI + 0.15), up)
    else: phone.o.parent = sam.body; phone.o.location = (-0.035, -0.375, 0.40); phone.o.rotation_euler = (-0.75, 0, PI)
    phone.ring(True); z = P(T, a - 0.25, a + 0.05); lens(vmix((0.20, 0.65, 1.12), (0.42, 1.30, 1.06), z), vmix((0.05, 3.0, 1.10), (0.44, 2.6, 0.80), z), mix(35, 38, z), vmix((0.3, 2.7, 1), (0.5, 2.5, 0.8), z), k=8)
def call(T, lh):  # Samer with the telephone at his ear
    sam.at(0, 3.1, 0.0); sam.pose(turn=(-0.05, 0.05, 0.0), left=lh); ear = sam.on(1.12, -0.22, -0.20); phone.ring(True); phone.o.parent = sam.h; phone.o.location = (1.16 * sam.R, -0.30 * sam.R, -0.30 * sam.R); phone.o.rotation_euler = (-0.30, 0.10, PI / 2 + 0.25)
    return dict(left=lh, right=sam.reach(ear + Vector((0.075, -0.03, -0.09))), way=[None, (0.9, 0.2, -0.5)])
def promise(T, s, m):  # he takes the telephone and says it himself
    stage(("hall",), (sam,), ("phone", "tears"), signs=(sam,), dim=0.8); sam.sign.set(1); h = call(T, (-0.06, -0.31, 0.30)); q = P(T, 0.0, 0.5); sam.pose(turn=(0.02 + 0.05 * math.sin(T * 2.2), 0.04, 0.0), **h); sam.fingers(1, 0.6); sam.fingers(0, 0.5); sam.face("hurt", "teary", q, talk=m, look=(-0.12, 0.10 - 0.25 * (1 - q)), blink=blink(T, 1)); weep(sam, T, 0.35); lens((0.02, 1.42 - 0.12 * T / s.len, 1.46), (0.10, 3.1, 1.62), 43, (0, 2.85, 1.5), k=6)
def climb(T, s, m):
    stage(("hall",), (sam,), ("tears", "phone")); ts = [s.at("عشرة"), s.at("ومية"), s.at("وألف")]; k = sum(T >= a for a in ts); sam.sign.set((1, 10, 100, 1000)[k]); la = ts[k - 1] if k else -9; sam.sign.o.scale = (1 + 0.45 * math.exp(-(T - la) * 7),) * 3; q = P(T, ts[2] + 0.1, ts[2] + 0.5); sam.at(0, 3.1, 0.0); h = call(T, vmix((-0.24, -0.12, 0.12), (-0.09, -0.30, 0.46), q)); sam.pose(turn=(-0.16, 0.04, 0.0), **h); sam.fingers(1, 0.6); sam.face("wow", "teary", q, look=(0, 0.42), blink=0); weep(sam, T, ts[2]); lens((0.05, 1.25 - 0.10 * T / s.len, 1.42), (0, 3.1, 1.58), 42, (0, 2.9, 1.6), k=7)
CROWD = [(sam, 0.02, -0.62, 0.0, 0.0, 0.10), (kar, 0.43, -0.60, -0.12, 0.10, 0.10), (eng, -0.42, -0.58, 0.12, 0.20, 0.08), (sua, -0.27, -0.98, 0.10, 0.30, -0.17), (has, 0.29, -0.98, -0.12, 0.38, -0.25)]
def rush(T, s, m):
    e = s.end + 0.1; stage(("hall", "lift", "front", "doors"), (eng, sam, kar, sua, has), ("two",)); L.floor(8); shut = P(T, e, e + 0.45); L.doors(1 - shut)
    for k, (p, x, y, tz, d, z) in enumerate(CROWD):
        t1 = 0.75 + d * 1.4; u = clamp(T / t1); run = u < 1; yy = mix(6.4 + k * 0.7, y, u ** 0.9); xx = mix((0.1, 0.8, -0.9, -0.4, 0.7)[k], x, ez(u)); sq = 0.10 * math.exp(-max(0, T - t1) * 6) * math.cos((T - t1) * 22) if not run else 0; p.at(xx, yy, 0.0 if run else tz * 1.5, z=z * ez((u - 0.6) / 0.4)); p.root.scale = (1 + sq, 1 + sq, 1 - sq); p.pose(walk=T * 17 + k if run else None, step=0.30, bob=0.05 * abs(math.sin(T * 17 + k)) if run else 0, turn=(-0.05, tz * (not run), 0), lean=(0.18 if run else 0, 0, 0), left=(-0.30, -0.26 * math.sin(T * 17 + k), 0.26) if run else (-0.20, -0.20, 0.16), right=(0.30, 0.26 * math.sin(T * 17 + k), 0.26) if run else (0.20, -0.20, 0.16)); p.face("shout" if run else ("happy", "laugh", "wow", "happy", "laugh")[k], look=(0, 0.05), blink=0)
        if p is sam: p.sign.set(1000)
    two[1].hide_render = True; two[0].parent = eng.h; two[0].location = (0.02, 0, 0.36); two[0].rotation_euler = (0, 0, 0.6); lens((0.0, -1.83, 1.46), (0, 1.0, 1.38), 21, (0, -0.2, 1.3), k=5.0, f=7, side=0.3)
def mirror(T, s, m):
    a, r, b = s.at("باوعت") - 0.08, s.at("رقمي"), s.at("بس"); L.floor(8); L.doors(0); boy.sign.set(9125); boy.at(-0.27, -0.74, 0.06)
    if T < a:  # the two in the empty lift
        stage(("lift", "doors"), (boy, old), (), signs=False); sit(old, 0.27, -0.58, -0.08, on=False, turn=(0.14, 0, 0.0)); old.face("sad", look=(0, -0.3), blink=blink(T, 1)); boy.pose(turn=(0, 0, 0.30)); boy.face("calm", look=(0.35, 0.25), blink=blink(T, 3)); lens((0.0, -1.83, 1.62), (0.0, -0.6, 0.92), 19, (0, -0.75, 1.0), k=2.2, f=6); return
    q = P(T, r - 0.35, r); w = P(T, b, b + 0.5); stage(("lift", "doors"), (boy, old), (), signs=(boy, old) if T >= r - 0.12 else (old,)); beat(boy, T, r); sit(old, 0.27, -0.58, -0.08, on=False, turn=(0.10, -0.05, 0.12 * w)); old.face("tender", "sad", w * 0.7, look=(-0.10 * w, -0.05 - 0.2 * w), blink=blink(T, 1)); boy.pose(turn=(-0.12 * q * (1 - w), 0.02, 0.45 * w)); boy.face("calm" if T < r else "wow", "sad" if T > b else None, w, look=(0.45 * w, 0.42 * q * (1 - w) + 0.30 * w), blink=blink(T, 3) if T < r else 0)
    if T < b - 0.05: lens((-0.16, -1.83, 1.12), (-0.25, -0.74, 1.12), 26, (-0.25, -0.95, 1.0), k=4.5, f=5)
    else: lens((0.0, -1.83, 1.24), (0.0, -0.5, 1.24), 21, (0, -0.75, 1.2), k=3.0, f=6)
def hand(T, s, m):
    stage(("lift", "doors"), (boy, old), (), signs=False); L.doors(0); c = s.at("ونزلنا") - 0.08; boy.at(-0.27, -0.74, 0.06); L.floor(max(1, 8 - int(max(0, T - c) * 6))); old.fingers(0, 0.6 * P(T, 0.4, 0.7)); boy.fingers(1, 0.7 * P(T, 0.4, 0.7))
    if T < c:
        g = P(T, 0.05, s.at("إيده")); M = Vector((0.0, -0.82, 0.47)); boy.pose(turn=(0, 0, 0.2)); boy.pose(right=vmix((0.19, 0, -0.05), boy.reach(M + Vector((-0.02, -0.035, 0.0))), g)); sit(old, 0.27, -0.58, -0.08, on=False); sit(old, 0.27, -0.58, -0.08, on=False, left=vmix((-0.27, -0.03, -0.12), old.reach(M + Vector((0.015, 0.035, 0.02))), g)); lens((0.0, -1.82, 0.66), (0.0, -0.80, 0.47), 54, (0.0, -0.86, 0.47), k=4, f=4); return
    q = P(T, c, c + 0.45); sit(old, 0.27, -0.58, -0.08, on=False, turn=(0.22 * q, 0.10 * q, -0.45 * q), left=(-0.245, -0.17, 0.02)); boy.pose(right=(0.245, -0.08, 0.27), turn=(-0.25 * q, 0, 0.50 * q)); boy.face("sad", "smile", q, look=(0.35, 0.3), blink=blink(T, 1)); old.face("sad", "tender", q, look=(-0.35, -0.4), blink=blink(T, 2)); lens((0.02, -1.80, 1.06), (0.0, -0.62, 1.04), 24, (0, -0.78, 0.9), k=2.4, f=5)
def mums(T, s, m):
    stage(("oven",), (boy, ma), (), signs=False, air=0.6); q = P(T, 0.0, 0.40); ma.at(0.16, 0.12, mix(2.5, -0.12, q)); u = clamp(T / s.len); X, Y = mix(-0.75, -0.30, u), mix(-2.25, -0.62, u); boy.at(X, Y, yaw(X, Y, 0.16, 0.12)); boy.pose(walk=T * 17, step=0.16, bob=0.03 * abs(math.sin(T * 17)), left=(-0.24, -0.16, 0.30), right=(0.24, -0.16, 0.30), lean=(0.15, 0, 0)); boy.face("hurt", look=(0, 0.2)); ma.face("calm", "hurt", P(T, 0.1, 0.4), talk=m, look=(-0.15, -0.30), blink=0); ma.pose(left=(-0.22, -0.28, 0.24), right=(0.22, -0.28, 0.24), turn=(0.16, 0.06, 0.05 - 0.12 * u)); lens((0.42, -2.55, 1.30), (0.04, 0.1, 1.10), 40, (0.16, -0.1, 1.2), k=6, col="#ffe6c4")
def hug(T, s, m):
    stage(("oven",), (boy, ma), (), signs=False, air=0.6); q = P(T, 0, 0.35); w = P(T, s.at("بس"), s.at("بس") + 0.4); ma.at(0.24, -0.10, -0.90); boy.at(mix(-0.40, -0.205, q), mix(-0.32, -0.26, q), 1.05); boy.pose(left=vmix((-0.20, -0.15, 0.2), (-0.17, -0.31, 0.22), q), right=vmix((0.2, -0.15, 0.2), (0.17, -0.31, 0.20), q), turn=(-0.10, 0.16 * q, -0.75 * q)); boy.face("hurt", "smile", q, look=(-0.1, 0.1), blink=1.0 if w > 0.5 else 0.0); ma.pose(left=vmix((-0.2, -0.3, 0.2), (-0.12, -0.36, 0.04), q), right=vmix((0.2, -0.3, 0.2), (0.17, -0.37, 0.13), q), turn=(0.20 * q, 0.16, 0.10), lean=(0.12 * q, 0, 0)); ma.face("wow", "love", P(T, 0.2, 0.7), look=(0.1, -0.5), blink=1.0 if T > s.at("أشوفچ") + 0.2 else 0.0)
    lens((0.05, -2.70 + 0.40 * T / s.len, 1.04), (0.02, -0.15, 0.98), 42, (0, -0.3, 0.95), k=6, col="#ffe6c4")
def table3(T, dr=0.0, look=0.0, pt=0.0):  # the old man at the table, the mother with the tea, the boy
    X, Y = 0.16, 0.02; seated(X, Y, 0); sit(old, X, Y, 0.0, turn=(0.08 - 0.25 * look, 0, -0.10 * (1 - look)), left=(-0.23, -0.40, 0.21), right=vmix((0.22, -0.40, 0.21), (0.03, -0.30, 0.42), dr * (1 - look))); ma.at(-0.56, -0.22, 0.62); ma.pose(right=vmix((0.18, -0.28, 0.16), (0.24, -0.38, 0.36), pt), left=(-0.08, -0.30, 0.18), turn=(0.18, 0, 0.12)); pot.parent = ma.body; tip = lambda q: (setattr(pot, "location", (0.26, -0.47, mix(0.16, 0.33, q))), setattr(pot, "rotation_euler", (0, 0.62 * q, -0.35)), W(pot) @ Vector((0.168, 0, 0.146)))[2]
    c = tip(1) - table.location; cup.location = (c.x + 0.010, c.y, 0.63); a = tip(pt); stream.location = a; stream.scale = (1, 1, a.z - 0.72); stream.hide_render = pt < 0.93
    boy.at(0.78, -0.30, -0.75); boy.pose(left=(-0.10, -0.24, 0.30), right=(0.10, -0.24, 0.30), turn=(0.05, 0.12, 0.05))
def home(T, s, m):
    stage(("oven",), (boy, ma, old), ("table", "chair"), signs=(old,), air=0.6); pt = P(T, 0.0, 0.25) * (1 - P(T, s.end - 0.5, s.end - 0.2)); table3(T, pt=pt); old.sign.set(0); old.face("tender", look=(-0.35, 0.1), blink=blink(T, 1)); ma.face("smile", talk=m, look=(0.25, -0.05), blink=blink(T, 2)); boy.face("smile", look=(-0.2, 0.1), blink=blink(T, 3)); lens((0.05, -3.05 + 0.15 * T / s.len, 1.24), (0.08, 0, 1.06), 38, (0.0, -0.1, 1.05), k=5, col="#ffe6c4", f=5)
def teas(T, s, m):
    a = s.at("انطفى"); look = P(T, 0.35, 0.75); lv = a + 0.42; joy = P(T, a + 0.30, a + 0.70); stage(("oven",), (boy, ma, old), ("table", "chair", "tears"), signs=(old,), air=0.6); table3(T, look=look * (1 - joy)); f = a - 0.55 < T < a and int(T * 24) % 5 < 2; old.sign.set("♥" if T >= lv else " " if f or T >= a else 0); old.sign.o.scale = (1.1 + (0.55 * math.exp(-(T - lv) * 7) + 0.07 * abs(math.sin((T - lv) * 5)) if T >= lv else 0),) * 3; old.face("tender", "teary", joy, look=(0.05 * joy, mix(0.42 * look, 0.02, joy)), blink=0); weep(old, T, a + 0.35); ma.face("smile"); boy.face("smile"); lens((0.12, -2.10 + 0.12 * T / s.len, 1.30), (0.16, 0, 1.40), 50, (0.16, -0.25, 1.2), k=6, col="#ffe6c4")
def you(T, s, m):
    stage(("oven",), (boy, ma, old), ("table", "chair"), signs=False, air=0.6); seated(0.62, 0.62, -0.25); sit(old, 0.62, 0.62, -0.25, turn=(0.0, 0, 0.30)); old.face("happy"); ma.at(-0.62, 0.75, 0.35); ma.pose(right=(0.12, -0.3, 0.2)); ma.face("smile"); stream.hide_render = True; pot.parent = None; pot.location = (0.30, 0.12, 0.63); pot.rotation_euler = (0, 0, 0); table.location = (0.42, 0.10, 0); g = P(T, 0.0, 0.22); j = 0.02 * hop((T - s.at("شگد")) / 0.3); boy.at(-0.04, -1.30, 0.06); boy.fingers(1, 0, point=True); boy.pose(right=vmix((0.19, 0, -0.05), (0.13, -0.36, 0.26 + 0.015 * math.sin(T * 8)), g), turn=(0, 0.14 * g, 0), bob=j); boy.face("smile", look=(0, 0.06), blink=blink(T, 1)); lens((0.02, -2.95 + 0.10 * T / s.len, 1.00), (0.0, -1.3, 0.80), 38, (0, -1.5, 0.85), k=9, f=3.2, col="#ffe6c4")
def nexts(T, s, m):
    a = s.at("شبعت"); e = s.end + 0.70; stage(("hall", "lift", "front", "doors"), (bib,), ("bib",)); o = P(T, 0.25, 0.75) * (1 - P(T, e, e + 0.42)); L.doors(0.94 * o); L.floor(8 if T < 0.15 else 9); bib.at(0, mix(-1.12, -0.66, P(T, 0.45, 0.95) * (1 - P(T, e - 0.25, e + 0.05))), PI); u = T > a - 0.08; j = 0.03 * hop((T - a) / 0.25); bib.pose(right=(0.05, -0.34, 0.16), left=vmix((-0.30, -0.16, 0.20), (-0.34, -0.20, 0.66 + 0.03 * math.sin(T * 25) * u), P(T, a - 0.15, a + 0.08)), turn=(0.04, 0.06 * math.sin(T * 3), 0), bob=j); bib.face("smile" if not u else "wow", look=(0, 0.05), blink=blink(T, 1) if not u else 0); plates.location = (0.04, -0.40, 0.14); ladle.parent = bib.hands[0]; ladle.location = (0, -0.03, 0.02); ladle.rotation_euler = (0, 0, 0); bib.fingers(0, 0.8); lens((0, 2.75 - 0.35 * T / s.len, 1.40), (0, 0, 1.52), 38, (0, -0.4, 1.2), k=5, f=5)
DO = dict(hook=hook, ask=ask, idea=idea, eng=engs, sam=sams, zero=zero, tear=tearf, kind=kind, smile=smile, say=say, reveal=reveal, phone=phones, drop=dropf, grab=grab, promise=promise, climb=climb, rush=rush, mirror=mirror, hand=hand, mum=mums, hug=hug, home=home, tea=teas, you=you, next=nexts)
last = None
for v in FR:
    t = v / FPS; k = max(0, max(i for i, s in enumerate(SCENES) if s.t <= t + 1e-6)); s = SCENES[k]
    if s.name != last:  # everything back to the start, so that a part can begin anywhere
        stage.last = None; last = s.name; table.location = (0, -0.60, 0)
        for p in ALL: p.root.scale = (1,) * 3; p.sign.o.scale = (1,) * 3; p.sign.o.rotation_euler = (0, 0, 0); p.fingers(0, 0.12); p.fingers(1, 0.12)
        for o in tears: o.parent = old.h
    DO[s.name](t - s.t, s, tm["mouth"][v] if v < len(tm["mouth"]) else 0); shot(f"{OUT}/{v:05d}.jpg"); print("FRAME", v, s.name, flush=True)
