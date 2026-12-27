"""What every story after the first one shares: times, stage, camera, small helpers. A story does "from play import *", fills ALL, PROPS and DO, and calls run(DO)."""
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
F = bpy.data.fonts.load(f"{DIR}/bold.ttf"); ALL, PROPS, LIT = [], {}, []
cam = camera(); sky = world("#ffeedb", 0.55); render(WID, SAM); key = lamp("AREA", (0, 0, 2), 0, "#fff0dc", 0.9); key.visible_glossy = False


def stage(rooms, people, props=(), signs=False, dim=1.0, air=0.55):  # who and what is in the picture. The rest is hidden
    if stage.last != (rooms, people, props, signs):
        show(*rooms); stage.last = (rooms, people, props, signs)
        for p in ALL: p.hide(p not in people)
        for p in people:
            p.sign.hide(not signs)
            for o in getattr(p, "knees", []): o.hide_render = True  # who does not sit has no lap; seated() turns it on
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
kids = lambda *e: [q for o in e for q in [o] + list(o.children_recursive)]
def seated(p, x, y, face=0.0, seat=0.44, **k):  # on a chair: long dress or trousers
    if p.dress: sit(p, x, y, face, seat=seat, **k)
    else: h = seat - p.leg; p.at(x, y, face, z=h); p.pose(feet=[(q * p.wide * 0.5, -0.36, max(0, -h)) for q in (-1, 1)], **k)
def tear(p, os_, T, t0):  # two tears run down the cheeks of p
    for k, o in enumerate(os_):
        q, u = (-1, 1)[k], clamp((T - t0 - 0.45 * k) / 1.5); o.parent = p.h; o.hide_render = u <= 0 or u >= 1; o.location = p.front(q * mix(0.40, 0.50, u ** 0.6) * p.R, mix(-0.16, -0.72, u ** 1.5) * p.R, 0.004); o.scale = (1, 1, min(1, u * 5) * (1 + 0.4 * u))


def run(DO, reset=lambda: None):
    last = None
    for v in FR:
        t = v / FPS; s = SCENES[max(0, max(i for i, s in enumerate(SCENES) if s.t <= t + 1e-6))]
        if s.name != last:  # everything back to the start, so that a part can begin anywhere
            stage.last = None; last = s.name; reset()
            for p in ALL: p.root.scale = (1,) * 3; p.fingers(0, 0.12); p.fingers(1, 0.12)
        DO[s.name](t - s.t, s, tm["mouth"][v] if v < len(tm["mouth"]) else 0); shot(f"{OUT}/{v:05d}.jpg"); print("FRAME", v, s.name, flush=True)
