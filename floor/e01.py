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
sack = bag(f"{DIR}/bag.png", boy.body); phone = Phone(f"{DIR}/phone.png"); seat = chair(); table = empty(None, (0, -0.42, 0)); lathe([(0.0, 0.60), (0.47, 0.60), (0.49, 0.615), (0.47, 0.63), (0.0, 0.63)], mat("#f6ead0", 0.5), table, n=48, k=12, cap=False); lathe([(0.20, 0.0), (0.05, 0.05), (0.04, 0.55), (0.12, 0.61)], mat("#7d4522", 0.5), table, n=24); pot = teapot(); cup, cup2 = istikan(table, (0.08, 0.05, 0.63), 1.35), istikan(table, (-0.22, -0.12, 0.63), 1.35)
two = [bread(None) for _ in range(2)]; plates = empty(bib.body); [lathe([(0.0, 0.0), (0.07, 0.002), (0.135, 0.022), (0.14, 0.026), (0.07, 0.008), (0.0, 0.006)], mat(["#fbf7ef", "#e8f2f4"][k % 2], 0.2, coat=1), plates, (0.006 * math.sin(k * 3), 0, k * 0.022), n=36, k=14, cap=False) for k in range(9)]; [bread(plates, (0.03 * (k - 1), 0.02 * k, 0.225 + 0.03 * k), (0, 0, k * 1.3)) for k in range(3)]; ladle = empty(None); tube([(0, 0, 0), (0, 0, 0.34)], [0.011, 0.011], mat("#d9dde0", 0.25, metal=1), ladle, 4); ball((0.055, 0.055, 0.035), mat("#d9dde0", 0.25, metal=1), ladle, (0, -0.03, 0.37))
tears = [ball((0.014, 0.010, 0.019), mat("#d8f0ff", 0.05, coat=1, emit=0.35), old.h, n=14) for _ in (0, 1)]
rnd = random.Random(7); PILE = []; H_, R_ = 1.10, 1.02  # the mountain of 340 loaves
hill = lathe([(R_ * 0.97, 0), (R_ * 0.72, H_ * 0.27), (R_ * 0.45, H_ * 0.52), (0.30, H_ * 0.78), (0.23, H_ * 0.90)], mat("#b87434", 0.8, bump=1.0, scale=16), None, n=40)
for k in range(340):
    a, q = rnd.uniform(0, 2 * PI), math.sqrt(rnd.random()) * R_; z = H_ * (1 - (max(0.0, q - 0.20) / (R_ - 0.20)) ** 0.92) - 0.02 if q > 0.20 else H_ * 0.93; PILE.append((bread(None), Vector((q * math.cos(a), q * math.sin(a), max(0.03, z + rnd.uniform(-0.02, 0.05)))), (rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7), rnd.uniform(0, 6)), rnd.random()))
PROPS = {"sack": [sack] + list(sack.children_recursive), "phone": [phone.o] + list(phone.o.children_recursive), "chair": [seat] + list(seat.children_recursive), "table": [table, pot] + list(table.children_recursive) + list(pot.children_recursive), "two": two, "bib": [plates, ladle] + list(plates.children_recursive) + list(ladle.children_recursive), "tears": tears, "pile": [hill] + [b for b, *_ in PILE]}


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


def hook(T, s, m):
    stage(("hall", "lift", "front", "doors"), (boy, eng, sam, old, sua, kar, has), ("sack",)); L.doors(0.50 + 0.50 * P(T, 0, 0.5)); L.floor(8); carry((0.02, 0.19, 0.03), (-0.12, 0, PI)); b = 0.42 + 0.16 * P(T, 0.1, 1.1)
    boy.at(0.0, b, PI); boy.pose(bob=0.006 * math.sin(T * 5), walk=T * 9 if T < 1.1 else None, step=0.06, turn=(0.10, 0.05 * math.sin(T * 2), 0.18 * math.sin(T * 1.7)))
    for k, (p, x, y, t0, fe) in enumerate(((eng, -0.98, 2.75, 0.25, "smile"), (sam, 1.0, 3.35, 0.9, "bored"), (kar, -0.86, 4.7, 0.5, "calm"), (old, 0.62, 5.0, 0.7, "sad"), (sua, -0.30, 6.6, 0.4, "calm"), (has, 0.92, 7.4, 0.6, "smile"))):
        a = 0.55 * (1 if x < 0 else -1); p.at(x, y, a); q = P(T, t0, t0 + 0.35); h = mix(-a * 1.5, toward(p, 0, b), q); p.face(fe, look=(mix(-0.4 if x < 0 else 0.4, 0, q), -0.22 * q), blink=blink(T, k))
        if p is old: sit(old, x, y, a, on=False, turn=(0.1, 0, h))
        else: p.pose(turn=(0.10 * q, 0, h), bob=0.004 * math.sin(T * 3 + k), **(dict(right=(0.12, -0.33, 0.30)) if p is sam else {}))
    lens((0.05, -1.60 + 0.30 * T / s.len, 1.56), (0, 3.0, 1.10), 30, (0, 2.9, 1.2), k=2.2, f=5)
def ask(T, s, m):
    stage(("hall",), (boy, eng, sam, kar), ("sack",)); carry((0.0, 0.19, 0.03), (-0.12, 0, PI)); w, q = s.at("شنو"), s.at("سكتوا"); look = mix(-0.75, 0.75, P(T, 0.45, 1.25)) * (1 - P(T, q, q + 0.4)); boy.at(0, 2.5, 0); boy.pose(turn=(-0.30 + 0.25 * P(T, q + 0.1, q + 0.5), 0, look * 0.8), left=(-0.20, -0.17, 0.20) if T < q else None, right=(0.20, -0.17, 0.20) if T < q else None); boy.face("wow", "bored", P(T, q + 0.15, q + 0.5), talk=m if w - 0.05 < T < q - 0.25 else None, look=(look * 0.35, 0.30 * (1 - P(T, q, q + 0.4))), blink=blink(T, 1))
    for k, (p, x, y, side) in enumerate(((eng, -0.64, 2.82, -1), (sam, 0.64, 2.86, 1), (kar, 0.02, 3.62, 1))):
        p.at(x, y, 0.55 if x < -0.1 else -0.55 if x > 0.1 else 0); a = P(T, q + 0.05 * k, q + 0.05 * k + 0.28); h = mix(toward(p, 0, 2.5), side * 0.75, a); p.face("calm", "think", a, look=(0.55 * side * a, mix(-0.35, 0.35, a)), blink=blink(T, k + 2)); p.pose(turn=(mix(0.22, -0.18, a), 0, h), bob=0.004 * math.sin(T * 3 + k))
    lens((0.0, 0.30 + 0.12 * T / s.len, 1.12), (0, 2.7, 1.10), 36, (0, 2.55, 1.0), k=5)
def idea(T, s, m):
    stage(("hall",), (boy,), ("sack",), signs=False); a, b = s.at("فگلت"), s.at("أكيد"); carry(); boy.at(0, 2.4, 0); j = hop((T - b) / 0.28) * 0.06; g = P(T, b - 0.12, b + 0.05); wv = P(T, 0.05, 0.25) * (1 - P(T, 0.95, 1.2)); r = vmix((0.165, -0.17, 0.12), (0.30, -0.12, 0.47 + 0.02 * math.sin(T * 18)), max(g, wv)); boy.fingers(1, 0, point=g > 0.5)
    boy.pose(left=HUG["left"], right=r, bob=j + 0.006 * math.sin(T * 5), turn=(-0.05, 0.10 * math.sin(T * 1.8), 0.10 * math.sin(T * 1.3))); boy.face("smile" if T < a else "think" if T < b else "happy", look=((0, 0.05) if T < a else (0.35, 0.40) if T < b else (0, 0.05)), talk=None, blink=blink(T, 2)); lens((0.10, 1.05 - 0.10 * T / s.len, 0.92), (0.02, 2.4, 0.76), 40, (0, 2.2, 0.85), k=9)
def engs(T, s, m):
    stage(("hall",), (boy, eng), ("pile",), signs=(eng,)); a = s.at("انطيته"); e = a + 1.45; X, Y = -0.10, 3.5; up = P(T, a + 0.10, e); eng.at(X, Y, 0.05); fe = P(T, a - 0.1, a + 0.15); end = P(T, e, e + 0.2); eng.face("smile" if T < a else "wow", "bored" if T > e + 0.25 else None, end, look=(0.25 * math.sin(T * 9) * fe * (1 - end), mix(-0.25, 0.45, fe) * (1 - end)), blink=blink(T, 1)); eng.pose(left=vmix((-0.27, -0.02, -0.05), (-0.62, -0.10, 0.62), fe), right=vmix((0.27, -0.02, -0.05), (0.62, -0.10, 0.62), fe), turn=(-0.15 * fe * (1 - end), 0.10 * end, 0))
    hill.location = (X, Y, -0.02); hill.scale = (0.4 + 0.6 * up, 0.4 + 0.6 * up, max(0.001, up * 0.97)); hill.hide_render = up < 0.03
    for k, (o, p, r, u) in enumerate(PILE):
        t1 = a + 0.12 + 1.30 * (0.55 * p.z / H_ + 0.45 * u); d = t1 - T; z = p.z * (min(1, up + 0.25) if d <= 0 else 1) + (max(0, d) * 5.2 + 2.5 * max(0, d) ** 2) + (0.05 * hop(-d / 0.16) if d <= 0 else 0); o.location = (X + p.x, Y + p.y, z); o.rotation_euler = (r[0] + 5 * max(0, d), r[1], r[2]); o.hide_render = d > 0.75
    o = PILE[0][0]; d = max(0, e + 0.12 - T); o.location = (X + 0.02, Y - 0.05, 1.93 + 6 * d + 0.05 * hop((T - e - 0.12) / 0.2)); o.rotation_euler = (0.1, 0.05, 0.5); o.hide_render = d > 0.4
    boy.at(0.98, 2.95, -0.75); boy.face("happy" if T < e else "smile", look=(0, 0.25), blink=blink(T, 3)); c = 0.10 * math.sin(T * 16) * (T > e); boy.pose(left=(-0.10, -0.22, 0.22 + c), right=(0.10, -0.22, 0.22 - c), turn=(-0.2, 0, -0.25), bob=0.02 * abs(math.sin(T * 7)) * fe)
    lens((0.42, 0.55, 1.30), (0.12, 3.3, 0.98), 35, (X, Y - 0.4, 1.2), k=5, f=5)
def sams(T, s, m):
    stage(("hall",), (boy, sam), ("phone", "two"), signs=(sam,)); a = s.at("انطيته"); g = s.at("وما"); sam.at(0, 3.1, 0.0); lift = P(T, g - 0.15, g + 0.40); take = P(T, a + 0.25, a + 0.55); h = vmix(vmix((0.27, -0.03, -0.08), (0.36, -0.26, 0.20), P(T, a - 0.2, a + 0.2)), (0.285, -0.10, 0.70), lift); sam.pose(left=(-0.06, -0.33, 0.34), right=h, turn=(0.24, -0.05 * lift, 0.06 * math.sin(T)), way=[None, (0.9, 0.2, -0.5)]); sam.face("bored", look=(-0.12, -0.50), talk=m * 0.8 if T > g + 0.45 else None, blink=blink(T, 1)); sam.fingers(0, 0.55); sam.fingers(1, 0.55 * take)
    phone.o.parent = sam.body; phone.o.location = (-0.035, -0.375, 0.40); phone.o.rotation_euler = (-0.75, 0, PI); phone.ring(False)
    boy.at(0.66, 2.52, -2.15); gv = P(T, a - 0.05, a + 0.25) * (1 - P(T, a + 0.55, a + 0.85)); boy.face("smile", look=(0, 0.4), blink=blink(T, 2)); boy.pose(right=None, left=vmix((-0.19, 0.0, -0.05), (-0.10, -0.33, 0.30), gv), turn=(-0.30, 0, 0.0))
    for k, o in enumerate(two):
        if take < 0.5: o.parent = boy.hands[0]; o.location = (-0.02 + 0.05 * k, -0.045, 0.10 + 0.02 * k); o.rotation_euler = (0.2, 1.2, 0.3 * k)
        else: o.parent = sam.hands[1]; o.location = (-0.03 + 0.055 * k, -0.075, 0.10); o.rotation_euler = (0.2, PI / 2, 0.2)
        o.hide_render = T < a - 0.15
    lens((-0.12, 0.98 - 0.08 * T / s.len, 1.36), (0.08, 3.0, 1.24), 42, (0, 2.9, 1.35), k=7)
def zero(T, s, m):
    stage(("hall",), (boy, old), ("chair", "sack"), signs=(old,)); a, b = s.at("گلت"), s.at("هم"); X, Y = -0.62, 4.6; seat.location = (X, Y + 0.10, 0); seat.rotation_euler = (0, 0, 0.30); sit(old, X, Y, 0.30, turn=(0.12, 0, 0.18), left=(-0.12, -0.36, 0.08), right=(0.13, -0.34, 0.08)); old.face("sad", look=(0.25, -0.15), blink=blink(T, 1)); u = P(T, a - 0.45, a - 0.1); sh = math.sin(T * 30) * 0.02 * (a - 0.1 < T < b + 0.5)
    boy.at(0.42, 4.0, -0.25); carry((0.0, -0.30, mix(0.02, 0.60, u) + sh), (mix(0, PI * 0.93, u), 0, 0)); wipe = P(T, b + 0.1, b + 0.35); boy.pose(left=vmix((-0.165, -0.17, 0.12), (-0.17, -0.27, 0.36 + sh), u), right=vmix((0.165, -0.17, 0.12), (0.17, -0.27, 0.36 + sh), u), turn=(0.1 * (1 - wipe), 0, 0.15)); boy.face("think" if T < b else "laugh", look=(0, -0.2 if T < b else 0.05), blink=blink(T, 3))
    for o in list(sack.children_recursive)[2:]: o.hide_render = u > 0.3
    lens((0.30, 1.75, 1.18), (-0.12, 4.4, 0.98), 37, (-0.1, 4.3, 0.95), k=6, f=5)
def tearf(T, s, m):
    stage(("hall",), (old,), ("chair", "tears"), dim=0.72); X, Y = -0.62, 4.6; seat.location = (X, Y + 0.10, 0); seat.rotation_euler = (0, 0, 0.0); a = s.at("نزلت") - 0.1; q = P(T, 0.2, a + 0.2); sit(old, X, Y, 0.0, turn=(0.10 + 0.10 * q, 0.04, 0.05), left=(-0.12, -0.36, 0.08), right=(0.13, -0.34, 0.08)); old.face("sad", "cry", q, look=(0.05, -0.35), blink=blink(T, 1) if T < a else 0)
    for k, o in enumerate(tears): u = clamp((T - a - 0.35 * k) / 1.25); o.hide_render = u <= 0 or u >= 1; q_ = (-1, 1)[k]; R = old.R; x, z = q_ * mix(0.44, 0.60, u) * R, mix(-0.12, -0.78, u ** 1.4) * R; o.location = old.front(x, z, 0.006); o.scale = (1, 1, 1 + 0.5 * u)
    lens((X + 0.10, 2.85 - 0.22 * T / s.len, 1.25), (X, 4.6, 1.19), 62, (X, 4.35, 1.15), k=7, side=1)
def kind(T, s, m):
    stage(("hall",), (boy, old), ("chair", "two"), signs=False, dim=0.8); X, Y = -0.30, 4.95; seat.location = (X, Y - 0.10, 0); seat.rotation_euler = (0, 0, PI); sit(old, X, Y, PI, turn=(0.15, 0, -0.1), left=(-0.12, -0.36, 0.08), right=(0.13, -0.34, 0.08)); boy.at(-0.02, 5.75, 0.10); q = P(T, 0.4, 0.8); boy.pose(left=vmix((-0.19, 0, -0.05), (-0.06, -0.36, 0.26), q), right=vmix((0.19, 0, -0.05), (0.07, -0.36, 0.26), q), turn=(-0.12, 0.12, -0.10), bob=0.006 * math.sin(T * 5)); boy.face("hurt", "smile", P(T, s.at("أجيبلك"), s.at("أجيبلك") + 0.3), talk=m if T > s.at("لا") - 0.05 else None, look=(-0.12, 0.10), blink=blink(T, 2))
    two[0].parent = boy.body; two[0].location = (0.005, -0.40, 0.31); two[0].rotation_euler = (0.25, 0, 0.1); two[0].hide_render = q < 0.2; two[1].hide_render = True; lens((0.14, 4.05, 1.22), (0.0, 5.75, 0.84), 44, (0, 5.6, 0.9), k=8)
def smile(T, s, m):
    stage(("hall",), (boy, old), ("chair",), signs=(old,), dim=0.85); X, Y = -0.40, 4.6; seat.location = (X, Y + 0.10, 0); seat.rotation_euler = (0, 0, 0.75); a = s.at("ومسح"); q = P(T, a - 0.3, a + 0.1); r = 0.045 * math.sin((T - a) * 9) * (T > a); talk = m if s.who == "o" else None; sit(old, X, Y, 0.75, turn=(0.10, 0.05, 0.12), left=(-0.12, -0.36, 0.08), right=vmix((0.13, -0.34, 0.08), (0.03 + r, -0.60, 0.60), q)); old.face("cry", "tender", P(T, 0, 0.5), talk=talk, look=(0.05, -0.30), blink=blink(T, 1)); boy.at(0.24, 4.20, -0.72); boy.pose(turn=(-0.22, 0.10 + r, -0.10)); boy.face("calm", look=(-0.05, 0.35), blink=blink(T, 3)); boy.hands
    lens((0.42, 2.10, 1.12), (-0.10, 4.45, 1.06), 40, (-0.15, 4.4, 1.05), k=6)
def say(T, s, m):
    stage(("hall",), (old,), ("chair",), dim=0.8); X, Y = -0.40, 4.6; seat.location = (X, Y + 0.10, 0); seat.rotation_euler = (0, 0, 0.3); sit(old, X, Y, 0.30, turn=(0.06 + 0.04 * math.sin(T * 3), 0.04, 0.05), left=(-0.12, -0.36, 0.08), right=(0.13, -0.34, 0.08)); old.face("tender", talk=m, look=(0.12, -0.25), blink=blink(T, 1)); lens((0.02, 2.75, 1.22), (X, 4.6, 1.22), 52, (X, 4.35, 1.2), k=7)
def reveal(T, s, m):
    q = P(T, s.at("مرة"), s.at("تشوف") + 0.1); stage(("hall",), (old,), ("chair",), dim=mix(0.8, 0.16, q)); X, Y = -0.40, 4.6; seat.location = (X, Y + 0.10, 0); seat.rotation_euler = (0, 0, 0.3); sit(old, X, Y, 0.30, turn=(0.05 - 0.22 * q, 0.04, 0.05), left=(-0.12, -0.36, 0.08), right=(0.13, -0.34, 0.08)); old.face("tender", "sad", q, talk=m, look=(0.10 * (1 - q), mix(-0.25, 0.42, q)), blink=blink(T, 1)); lens((0.02 - 0.20 * q, 2.75 - 0.10 * q, 1.22), (X, 4.6, mix(1.22, 1.50, q)), mix(52, 60, q), (X, 4.35, 1.3), k=mix(7, 1.2, q))
def phones(T, s, m):
    a, c = s.at("دگ"), s.at("وكتم") + 0.12; stage(("hall",), (boy, sam), ("phone",), signs=False, dim=0.55); sam.at(0, 3.1, 0.0)
    for o in [sam.h] + list(sam.h.children_recursive): o.hide_render = True
    v = 0.004 * math.sin(T * 130) * (a < T < c and (T - a) % 1.3 < 0.45); sam.pose(left=(-0.045 + v, -0.42, 0.30), right=vmix((0.27, -0.03, -0.08), vmix((0.13, -0.46, 0.26), (0.045, -0.47, 0.27), P(T, c - 0.18, c)), P(T, a + 0.9, c - 0.2)), turn=(0.3, 0, 0)); sam.fingers(0, 0.75); sam.fingers(1, 0, point=True); phone.o.parent = sam.body; phone.o.location = (-0.015 + v, -0.48, 0.42); phone.o.rotation_euler = (-0.62, 0.02, PI); phone.ring(a <= T < c)
    boy.at(0.05, 1.92, PI); q = P(T, c, c + 0.25); boy.pose(turn=(-0.45, 0, 0)); boy.face("calm", "hurt", q, look=(-0.05, 0.3), blink=blink(T, 1)); lens((0.0, 2.98, 1.52), (0.0, 2.42, 0.92), 36, (0, 2.62, 1.0), k=5)
def dropf(T, s, m):
    a = s.at("واحد"); stage(("hall",), (sam,), (), dim=0.5); q = T >= a; sam.sign.set(1 if q else 2); sh = 0.03 * math.exp(-(T - a) * 7) * math.sin((T - a) * 60) if q else 0; f = not q and T > a - 0.35 and int(T * 24) % 3 == 0; sam.sign.o.scale = (1 + 0.5 * math.exp(-(T - a) * 8) if q else 1,) * 3; sam.sign.hide(f)
    sam.sign.o.rotation_euler.y = sh * 2; sam.at(0, 3.1, 0.12); sam.pose(left=(-0.06, -0.33, 0.34), turn=(0.26, 0, 0.0)); sam.face("bored", look=(-0.1, -0.5), blink=blink(T, 1)); lens((0.20, 1.55 - 0.10 * T / s.len, 1.36), (0.0, 3.1, 1.70), 48, (0, 3.0, 1.9), k=4)
def grab(T, s, m):
    stage(("hall",), (boy, sam), ("phone",), signs=(sam,), dim=0.9); sam.sign.set(1); sam.sign.o.scale = (1,) * 3; sam.sign.o.rotation_euler.y = 0; j = hop((T - 0.05) / 0.50); g = 0.28; q = T > g; a = s.at("خالة"); X = mix(0.62, 0.52, P(T, 0, 0.5)); sam.at(-0.22, 3.1, 0.10); sam.face("bored" if not q else "wow", look=(0.35, -0.35), blink=0); sam.pose(left=(-0.20, -0.30, 0.42) if q else (-0.06, -0.33, 0.34), right=(0.30, -0.28, 0.46) if q else (0.10, -0.33, 0.32), turn=(0.12, 0, 0.35), lean=(-0.10 * P(T, g, g + 0.2), 0, 0))
    boy.at(X, 2.62, mix(-1.3, -0.12, P(T, 0.35, 0.65)), z=0.42 * j); sh = T > a - 0.1; boy.face("angry" if not sh else "shout", talk=(0.35 + m * 0.75) if sh and m > 0.05 else (m if T > s.at("وصحت") else None), look=(-0.1, 0.05)); hold = (-0.12, -0.24, 0.42); boy.pose(left=vmix((-0.10, -0.30, 0.52), hold, P(T, 0.4, 0.65)), right=vmix((0.05, -0.30, 0.52), (0.26, -0.18, 0.36), P(T, 0.4, 0.65)), turn=(-0.05, 0.08 * math.sin(T * 14) * sh, 0), bob=0.015 * abs(math.sin(T * 15)) * sh); boy.fingers(0, 0.6 if q else 0.1)
    if q: phone.o.parent = boy.hands[0]; phone.o.location = (0.02, -0.055, 0.12); phone.o.rotation_euler = (0.2, 0, 0.5)
    else: phone.o.parent = sam.body; phone.o.location = (-0.035, -0.375, 0.40); phone.o.rotation_euler = (-0.75, 0, PI)
    phone.ring(True); z = P(T, a - 0.25, a + 0.05); lens(vmix((0.20, 0.65, 1.12), (0.42, 1.30, 0.94), z), vmix((0.05, 3.0, 1.10), (0.42, 2.6, 0.80), z), mix(35, 38, z), vmix((0.3, 2.7, 1), (0.5, 2.5, 0.8), z), k=8)
def climb(T, s, m):
    stage(("hall",), (sam,), ("tears",)); ts = [s.at("عشرة"), s.at("ومية"), s.at("وألف")]; k = sum(T >= a for a in ts); sam.sign.set((1, 10, 100, 1000)[k]); la = ts[k - 1] if k else -9; sam.sign.o.scale = (1 + 0.45 * math.exp(-(T - la) * 7),) * 3; q = P(T, ts[2] + 0.1, ts[2] + 0.5); sam.at(0, 3.1, 0.0); sam.pose(turn=(-0.16, 0.04, 0.0), left=(-0.24, -0.12, 0.12), right=vmix((0.24, -0.12, 0.12), (0.09, -0.30, 0.46), q)); sam.face("wow", "tender", q, look=(0, 0.42), blink=0)
    for i, o in enumerate(tears): o.parent = sam.h; u = clamp((T - ts[2] - 0.1 - 0.2 * i) / 1.1); o.hide_render = u <= 0 or u >= 1; o.location = sam.front((-1, 1)[i] * mix(0.42, 0.56, u) * sam.R, mix(-0.14, -0.70, u) * sam.R, 0.006); o.scale = (1.0,) * 3
    lens((0.05, 1.25 - 0.10 * T / s.len, 1.42), (0, 3.1, 1.58), 42, (0, 2.9, 1.6), k=7)
CROWD = [(kar, -0.40, -0.92, 0.10, 0.10), (sam, 0.34, -1.02, -0.16, 0.0), (eng, 0.02, -0.72, 0.0, 0.22), (sua, -0.52, -0.52, 0.2, 0.3), (has, 0.52, -0.50, -0.2, 0.35)]
def rush(T, s, m):
    e = s.end + 0.1; stage(("hall", "lift", "front", "doors"), (eng, sam, kar, sua, has), ("two",)); L.floor(8); shut = P(T, e, e + 0.45); L.doors(1 - shut)
    for k, (p, x, y, tz, d) in enumerate(CROWD):
        t1 = 0.75 + d * 1.4; u = clamp(T / t1); run = u < 1; yy = mix(6.4 + k * 0.7, y, u ** 0.9); xx = mix((-0.9, 0.7, 0.1, -0.4, 0.8)[k], x, ez(u)); sq = 0.10 * math.exp(-max(0, T - t1) * 6) * math.cos((T - t1) * 22) if not run else 0; p.at(xx, yy, 0.0 if run else tz * 1.5); p.root.scale = (1 + sq, 1 + sq, 1 - sq); p.pose(walk=T * 17 + k if run else None, step=0.30, bob=0.05 * abs(math.sin(T * 17 + k)) if run else 0, turn=(-0.05, tz * (not run), 0), lean=(0.18 if run else 0, 0, 0), left=(-0.30, -0.26 * math.sin(T * 17 + k), 0.26) if run else (-0.22, -0.30, 0.50), right=(0.30, 0.26 * math.sin(T * 17 + k), 0.26) if run else (0.22, -0.30, 0.50)); p.face("shout" if run else ("laugh", "wow", "happy", "happy", "wow")[k], look=(0, 0), blink=0)
        if p is sam: p.sign.set(1000)
    two[1].hide_render = True; two[0].parent = eng.h; two[0].location = (0.02, 0, 0.36); two[0].rotation_euler = (0, 0, 0.6); lens((0.0, -1.80, 1.30), (0, 1.0, 1.26), 21, (0, 0.0, 1.3), k=2.0, f=6)
def mirror(T, s, m):
    stage(("lift", "doors"), (boy, old), (), signs=(boy, old)); L.doors(0); L.floor(8); a, b = s.at("رقمي"), s.at("بس"); q = P(T, a - 0.35, a); w = P(T, b, b + 0.5); boy.sign.set(9125); boy.at(-0.27, -0.74, 0.06); sit(old, 0.27, -0.58, -0.08, on=False, turn=(0.10, -0.05, 0.12 * w)); old.face("tender", "sad", w * 0.7, look=(-0.10 * w, -0.05 - 0.2 * w), blink=blink(T, 1)); boy.pose(turn=(-0.12 * q * (1 - w), 0.02, 0.45 * w)); boy.face("calm" if T < a else "wow", "sad" if T > b else None, w, look=(0.45 * w, 0.42 * q * (1 - w) + 0.30 * w), blink=blink(T, 3) if T < a else 0); L.light(0)
    lens((0.0, -1.83, 1.24), (0.0, -0.5, 1.24), 21, (0, -0.75, 1.2), k=1.6, f=6)
def hand(T, s, m):
    stage(("lift", "doors"), (boy, old), (), signs=False); L.doors(0); g = P(T, 0.10, s.at("إيده") + 0.05); boy.at(-0.27, -0.74, 0.06); q = P(T, s.at("ونزلنا"), s.at("ونزلنا") + 0.45); sit(old, 0.27, -0.58, -0.08, on=False, turn=(0.22 * q, 0.10 * q, -0.45 * q), left=vmix((-0.27, -0.03, -0.12), (-0.245, -0.17, 0.02), g)); boy.pose(right=vmix((0.19, 0, -0.05), (0.245, -0.08, 0.27), g), turn=(-0.25 * q, 0, 0.50 * q)); boy.face("sad", "smile", q, look=(0.35, 0.3), blink=blink(T, 1)); old.face("sad", "tender", q, look=(-0.35, -0.4), blink=blink(T, 2)); old.fingers(0, 0.6 * g); boy.fingers(1, 0.7 * g); L.floor(max(1, 8 - int(max(0, T - s.at("ونزلنا")) * 6)))
    lens(vmix((0.02, -1.78, 0.72), (0.02, -1.80, 1.06), q), vmix((0.0, -0.75, 0.55), (0.0, -0.62, 1.02), q), mix(40, 24, q), (0, -0.78, 0.7), k=2.2, f=5)
def mums(T, s, m):
    stage(("oven",), (boy, ma), (), signs=False, air=0.6); q = P(T, 0.05, 0.45); ma.at(0.30, 0.05, mix(2.6, 5.05, q) - 2 * PI * 0); u = clamp(T / (s.len * 1.0)); X, Y = mix(-1.55, -0.55, u), mix(-1.75, -0.40, u); boy.at(X, Y, yaw(X, Y, 0.25, 0.0)); boy.pose(walk=T * 17, step=0.16, bob=0.03 * abs(math.sin(T * 17)), left=(-0.24, -0.16, 0.30), right=(0.24, -0.16, 0.30), lean=(0.15, 0, 0)); boy.face("hurt", look=(0, 0.2)); ma.face("calm", "wow", P(T, 0.2, 0.5) * 0.6, talk=m, look=(-0.1, -0.35), blink=blink(T, 1)); ma.pose(left=(-0.20, -0.30, 0.20), right=(0.20, -0.30, 0.20), turn=(0.20, 0.05, 0)); lens((0.35, -3.3, 1.18), (-0.05, 0, 0.93), 38, (0.2, -0.1, 1), k=6, col="#ffe6c4")
def hug(T, s, m):
    stage(("oven",), (boy, ma), (), signs=False, air=0.6); q = P(T, 0, 0.35); w = P(T, s.at("بس"), s.at("بس") + 0.4); ma.at(0.24, -0.10, -1.05); boy.at(mix(-0.40, -0.205, q), mix(-0.32, -0.26, q), 1.05); boy.pose(left=vmix((-0.20, -0.15, 0.2), (-0.17, -0.31, 0.22), q), right=vmix((0.2, -0.15, 0.2), (0.17, -0.31, 0.20), q), turn=(-0.10, 0.16 * q, -0.75 * q)); boy.face("hurt", "smile", q, look=(-0.1, 0.1), blink=1.0 if w > 0.5 else 0.0); ma.pose(left=vmix((-0.2, -0.3, 0.2), (-0.12, -0.36, 0.04), q), right=vmix((0.2, -0.3, 0.2), (0.13, -0.33, 0.30), q), turn=(0.42 * q, 0.10, 0.18), lean=(0.10 * q, 0, 0)); ma.face("wow", "tender", P(T, 0.2, 0.7), look=(0.1, -0.5), blink=1.0 if T > s.at("أشوفچ") + 0.2 else 0.0)
    lens((0.05, -2.75 + 0.35 * T / s.len, 1.02), (0.0, -0.15, 0.92), 42, (0, -0.3, 0.95), k=6, col="#ffe6c4")
def teas(T, s, m):
    a = s.at("انطفى"); stage(("oven",), (boy, ma, old), ("table", "chair"), signs=(old,), air=0.6); X, Y = 0.18, 0.02; seat.location = (X, Y + 0.10, 0); seat.rotation_euler = (0, 0, 0); dr = P(T, 1.5, 1.9); look = P(T, a - 0.1, a + 0.2); sit(old, X, Y, 0.0, turn=(0.08 - 0.25 * look, 0, -0.10), left=(-0.12, -0.36, 0.14), right=vmix((0.02, -0.40, 0.24), (0.03, -0.30, 0.42), dr * (1 - look))); old.face("tender", "happy", P(T, a + 0.25, a + 0.6), look=(-0.1 * (1 - look), mix(-0.3, 0.4, look * (1 - P(T, a + 0.6, a + 0.9)))), blink=blink(T, 1)); cup.location = (0.18 + 0.02, 0.05, 0.63 + 0.0); pt = P(T, 0.0, 0.25) * (1 - P(T, 1.5, 1.8)); ma.at(-0.52, 0.02, 0.62); ma.pose(right=vmix((0.18, -0.28, 0.16), (0.24, -0.38, 0.36), pt), left=(-0.08, -0.30, 0.18), turn=(0.18, 0, 0.12)); ma.face("tender", look=(0.15, -0.35), blink=blink(T, 2)); h = ma.hands[1]; pot.parent = ma.body; pot.location = (0.26, -0.47, mix(0.10, 0.32, pt)); pot.rotation_euler = (0, 0.62 * pt, -0.35)
    boy.at(0.80, -0.36, -0.75); boy.pose(left=(-0.10, -0.24, 0.30), right=(0.10, -0.24, 0.30), turn=(0.05, 0.12, 0.05)); boy.face("smile" if T < a else "happy", look=(-0.2, 0.25 * look), blink=blink(T, 3)); f = a - 0.45 < T < a and int(T * 24) % 4 < 2; gone = P(T, a + 0.35, a + 0.6); old.sign.set(" " if f or T >= a else 0); old.sign.o.scale = (max(0.001, 1 - gone),) * 3; old.sign.hide(gone >= 0.99); lens((0.05, -2.95 + 0.15 * T / s.len, 1.22), (0.10, 0, 1.04), 38, (0.1, -0.1, 1.05), k=5, col="#ffe6c4", f=5)
def you(T, s, m):
    stage(("oven",), (boy, ma, old), ("table", "chair"), signs=False, air=0.6); seat.location = (0.75, 0.52, 0); sit(old, 0.75, 0.42, -0.3, turn=(0.0, 0, 0.35)); old.face("happy"); ma.at(0.02, 0.55, 0.5); ma.pose(right=(0.12, -0.3, 0.2)); ma.face("happy"); pot.parent = None; pot.location = (0.25, -0.02, 0.63); pot.rotation_euler = (0, 0, 0); table.location = (0.42, -0.02, 0); g = P(T, 0.0, 0.22); j = 0.02 * hop((T - s.at("شگد")) / 0.3); boy.at(-0.22, -1.35, 0.10); boy.fingers(1, 0, point=True); boy.pose(right=vmix((0.19, 0, -0.05), (0.16, -0.36, 0.30 + 0.015 * math.sin(T * 8)), g), turn=(0, 0.14 * g, 0), bob=j); boy.face("smile", look=(0, 0.06), talk=None, blink=blink(T, 1)); lens((-0.05, -2.85, 0.98), (-0.12, -1.3, 0.84), 40, (-0.2, -1.55, 0.85), k=9, f=2.4, col="#ffe6c4")
def nexts(T, s, m):
    a = s.at("شبعت"); e = s.end + 0.05; stage(("hall", "lift", "front", "doors"), (bib,), ("bib",)); o = P(T, 0.30, 0.80) * (1 - P(T, e, e + 0.42)); L.doors(0.92 * o); L.floor(8 if T < 0.12 else 9); bib.at(0, -0.62, PI); u = T > a - 0.08; j = 0.03 * hop((T - a) / 0.25); bib.pose(right=(0.05, -0.34, 0.16), left=vmix((-0.30, -0.16, 0.20), (-0.34, -0.20, 0.66 + 0.03 * math.sin(T * 25) * u), P(T, a - 0.15, a + 0.08)), turn=(0.04, 0.06 * math.sin(T * 3), 0), bob=j); bib.face("smile" if not u else "wow", look=(0, 0.05), blink=blink(T, 1) if not u else 0); plates.location = (0.04, -0.40, 0.14); ladle.parent = bib.hands[0]; ladle.location = (0, -0.03, 0.02); ladle.rotation_euler = (0, 0, 0); bib.fingers(0, 0.8); lens((0, 2.75 - 0.35 * T / s.len, 1.36), (0, 0, 1.30), 40, (0, -0.4, 1.2), k=5, f=5)
DO = dict(hook=hook, ask=ask, idea=idea, eng=engs, sam=sams, zero=zero, tear=tearf, kind=kind, smile=smile, say=say, reveal=reveal, phone=phones, drop=dropf, grab=grab, climb=climb, rush=rush, mirror=mirror, hand=hand, mum=mums, hug=hug, tea=teas, you=you, next=nexts)
last = None
for v in FR:
    t = v / FPS; k = max(0, max(i for i, s in enumerate(SCENES) if s.t <= t + 1e-6)); s = SCENES[k]
    if s.name != last:  # everything back to the start, so that a part can begin anywhere
        stage.last = None; last = s.name; table.location = (0, -0.42, 0)
        for p in ALL: p.root.scale = (1,) * 3; p.sign.o.scale = (1,) * 3; p.sign.o.rotation_euler = (0, 0, 0); p.fingers(0, 0.12); p.fingers(1, 0.12)
        for o in tears: o.parent = old.h
    DO[s.name](t - s.t, s, tm["mouth"][v] if v < len(tm["mouth"]) else 0); shot(f"{OUT}/{v:05d}.jpg"); print("FRAME", v, s.name, flush=True)
