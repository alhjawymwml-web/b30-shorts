"""People, things and rooms for the stories "every floor has one strange rule" (channel الطابق الجاي). Needs bpy==5.2.6, Python 3.13.
Everything is made here with code: no outside models or pictures. A person looks to -Y. All sizes are in metres."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Euler, Matrix

PI = math.pi
clamp = lambda v, a=0.0, b=1.0: max(a, min(b, v))
ez = lambda t: (lambda k: k * k * (3 - 2 * k))(clamp(t))
mix = lambda a, b, t: a + (b - a) * t
vmix = lambda a, b, t: tuple(mix(p, q, t) for p, q in zip(a, b))
back = lambda t: 0 if t <= 0 else 1 if t >= 1 else 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2  # a jump with a small overshoot
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
SETS, NOW, SIGNS = {}, [None], []


def rgb(h):
    h = h.lstrip("#"); return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))


_m = {}
def mat(col, rough=0.62, spec=0.35, coat=0.0, emit=0.0, bump=0.0, scale=60, tint=None, metal=0.0, name=None):
    key = name or (col, rough, spec, coat, emit, bump, scale, tint, metal)
    if key in _m: return _m[key]
    m = bpy.data.materials.new(str(key)[:50]); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; c = rgb(col)
    I = p.inputs; I["Base Color"].default_value = (*c, 1); I["Roughness"].default_value = rough; I["Specular IOR Level"].default_value = spec; I["Coat Weight"].default_value = coat; I["Metallic"].default_value = metal
    if emit: I["Emission Color"].default_value = (*c, 1); I["Emission Strength"].default_value = emit
    if bump or tint:
        t = N.new("ShaderNodeTexCoord"); z = N.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = scale; z.inputs["Detail"].default_value = 4; L.new(t.outputs["Object"], z.inputs["Vector"])
        if bump: b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = 0.01; L.new(z.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], I["Normal"])
        if tint: r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[1].position = 0.38, 0.64; e[0].color = (*rgb(tint), 1); e[1].color = (*c, 1); L.new(z.outputs[0], r.inputs[0]); L.new(r.outputs[0], I["Base Color"])
    _m[key] = m; return m


def skinmat(col, blush, R, shave=None):  # soft red cheeks, and the shadow of a beard for men
    m = bpy.data.materials.new("skin"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.5; p.inputs["Specular IOR Level"].default_value = 0.3
    p.inputs["Subsurface Weight"].default_value = 0.0
    t = N.new("ShaderNodeTexCoord"); s = N.new("ShaderNodeSeparateXYZ"); a = N.new("ShaderNodeMath"); a.operation = "ABSOLUTE"; c = N.new("ShaderNodeCombineXYZ"); L.new(t.outputs["Object"], s.inputs[0]); L.new(s.outputs[0], a.inputs[0]); L.new(a.outputs[0], c.inputs[0]); L.new(s.outputs[1], c.inputs[1]); L.new(s.outputs[2], c.inputs[2])
    def near(pt, r0, r1): d = N.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; L.new(c.outputs[0], d.inputs[0]); d.inputs[1].default_value = pt; q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; L.new(d.outputs["Value"], q.inputs[0]); q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value, q.inputs[4].default_value = r0, r1, 1, 0; return q.outputs[0]
    def over(base, col2, f, k): x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; g = N.new("ShaderNodeMath"); g.operation = "MULTIPLY"; g.inputs[1].default_value = k; L.new(f, g.inputs[0]); L.new(g.outputs[0], x.inputs[0]); (L.new(base, x.inputs[6]) if not isinstance(base, tuple) else setattr(x.inputs[6], "default_value", base)); x.inputs[7].default_value = (*rgb(col2), 1); return x.outputs[2]
    o = (*rgb(col), 1)
    if shave: o = over(o, shave, near((0, -0.75 * R, -0.62 * R), 0.45 * R, 0.80 * R), 0.42)
    o = over(o, blush, near((0.56 * R, -0.72 * R, -0.26 * R), 0.05 * R, 0.36 * R), 0.62)
    L.new(o, p.inputs["Base Color"]); return m


def keep(o):
    if NOW[0]: SETS.setdefault(NOW[0], []).append(o)
    return o
def put(o, par=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    sc.collection.objects.link(o); o.parent = par; o.location = loc; o.rotation_euler = rot; return keep(o)
def empty(par=None, loc=(0, 0, 0), rot=(0, 0, 0)): return put(bpy.data.objects.new("e", None), par, loc, rot)
def mesh(vs, fs, m, par=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True):
    me = bpy.data.meshes.new("m"); me.from_pydata([tuple(map(float, v)) for v in vs], [], fs)
    if m: me.materials.append(m)
    if smooth: me.shade_smooth()
    return put(bpy.data.objects.new("m", me), par, loc, rot)
def same(o, par=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1):  # another copy that shares the mesh
    k = put(bpy.data.objects.new("i", o.data), par, loc, rot); k.scale = (scale,) * 3 if not isinstance(scale, tuple) else scale; return k
def rings(nu, nv, wrap=True): w = nu if wrap else nu - 1; return [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv - 1) for i in range(w)]
def ball(r, m, par=None, loc=(0, 0, 0), rot=(0, 0, 0), n=28):
    r = r if isinstance(r, tuple) else (r,) * 3; k = n // 2 + 1
    vs = [(r[0] * math.cos(2 * PI * i / n) * math.sin(PI * j / (k - 1)), r[1] * math.sin(2 * PI * i / n) * math.sin(PI * j / (k - 1)), -r[2] * math.cos(PI * j / (k - 1))) for j in range(k) for i in range(n)]
    return mesh(vs, rings(n, k), m, par, loc, rot)
def box(size, m, par=None, loc=(0, 0, 0), rot=(0, 0, 0), bev=0.0, seg=3):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=size, verts=b.verts)
    if bev: bmesh.ops.bevel(b, geom=list(b.edges), offset=min(bev, min(size) * 0.49), segments=seg, profile=0.5, affect="EDGES", clamp_overlap=True)
    me = bpy.data.meshes.new("b"); b.to_mesh(me); b.free(); me.materials.append(m)
    if bev: me.shade_smooth(); me.set_sharp_from_angle(angle=0.9)
    return put(bpy.data.objects.new("b", me), par, loc, rot)
def lathe(pro, m, par=None, loc=(0, 0, 0), rot=(0, 0, 0), sx=1.0, sy=1.0, n=48, k=40, wav=0.0, cap=True):
    p = np.array(pro, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.linspace(0, s[-1], k)
    def smooth(c):  # Catmull-Rom through the points of the outline
        o = []
        for v in q:
            i = min(len(s) - 2, max(0, np.searchsorted(s, v, "right") - 1)); u = (v - s[i]) / max(1e-9, s[i + 1] - s[i]); a, b, d, e = c[max(0, i - 1)], c[i], c[i + 1], c[min(len(c) - 1, i + 2)]
            o.append(0.5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u * u + (3 * b - a - 3 * d + e) * u ** 3))
        return np.maximum(0, np.array(o)) if c is p[:, 0] or True else o
    r, z = smooth(p[:, 0]), np.interp(q, s, p[:, 1])
    vs = [(r[j] * (1 + wav * (1 - j / k) * math.sin(6 * 2 * PI * i / n + 1)) * sx * math.cos(2 * PI * i / n), r[j] * (1 + wav * (1 - j / k) * math.sin(6 * 2 * PI * i / n + 1)) * sy * math.sin(2 * PI * i / n), z[j]) for j in range(k) for i in range(n)]
    fs = rings(n, k) + ([tuple(range(n - 1, -1, -1)), tuple((k - 1) * n + i for i in range(n))] if cap else []); return mesh(vs, fs, m, par, loc, rot)
def tube(pts, rad, m, par=None, res=6, cap=True):
    c = bpy.data.curves.new("c", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 1; c.bevel_resolution = res; c.resolution_u = 10; c.use_fill_caps = cap; s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1); c.materials.append(m)
    o = put(bpy.data.objects.new("t", c), par); bend(o, pts, rad); return o
def bend(o, pts, rad=None):
    for i, (q, p) in enumerate(zip(o.data.splines[0].bezier_points, pts)):
        q.co = p; q.handle_left_type = q.handle_right_type = "AUTO"
        if rad: q.radius = rad[i] if isinstance(rad, (list, tuple)) else rad
def word(s, size, m, par=None, loc=(0, 0, 0), rot=(PI / 2, 0, 0), font=None, deep=0.004):
    c = bpy.data.curves.new("w", "FONT"); c.body = s; c.size = size; c.align_x = c.align_y = "CENTER"; c.extrude = deep; c.materials.append(m)
    if font: c.font = font
    return put(bpy.data.objects.new("w", c), par, loc, rot)
def lamp(kind, loc, watt, col="#ffffff", size=0.5, look=None, par=None, sy=None):
    l = bpy.data.lights.new("l", kind); l.energy = watt; l.color = rgb(col); o = put(bpy.data.objects.new("l", l), par, loc)
    if look: o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if kind == "AREA": l.size = size; l.shape = "RECTANGLE"; l.size_y = sy or size
    elif kind == "SUN": l.angle = size
    else: l.shadow_soft_size = size
    return o
def show(*names):  # only these rooms are drawn
    for n, os in SETS.items():
        for o in os: o.hide_render = n not in names
    for g in SIGNS:
        if g.room: g.hide(g.room not in names)


def W(o):  # where a thing is in the world, right now
    m = o.matrix_basis.copy()
    while o.parent: o = o.parent; m = o.matrix_basis @ m
    return m
def ik(a, b, l1, l2, way):  # the elbow or knee between a and b, and the end that the arm can reach
    a, b, way = Vector(a), Vector(b), Vector(way); d = b - a; L = clamp(d.length, 0.02, (l1 + l2) * 0.999); d.normalize(); c = (l1 * l1 - l2 * l2 + L * L) / (2 * L); n = way - d * way.dot(d)
    n = n.normalized() if n.length > 1e-4 else Vector((0, 0, -1)); return a + d * c + n * math.sqrt(max(0, l1 * l1 - c * c)), a + d * L


RED_ON, RED_OFF = mat("#ff1c02", emit=1.5, name="led"), mat("#2a0b08", 0.4, name="ledoff")
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", " ": "", "-": "g"}
class Sign:  # the floor display of a lift. It floats over the head of a person
    def __init__(s, par=None, loc=(0, 0, 0), h=0.12, places=4):
        s.o = empty(par, loc); s.h, s.places, s.w, s.room = h, places, h * 0.62, NOW[0]; SIGNS.append(s); s.case = box((1, 0.05, h * 1.55), mat("#15161c", 0.35, coat=0.4), s.o, bev=0.022); s.rim = box((1, 0.036, h * 1.68), mat("#8d939c", 0.3, metal=1), s.o, (0, 0.012, 0), bev=0.026); s.d = []
        t, w, u = h * 0.13, h * 0.42, h * 0.5
        for k in range(places):
            e = empty(s.o, (0, -0.0275, 0)); g = {}
            for n, (x, z, a, b) in dict(a=(0, u, w, t), g=(0, 0, w, t), d=(0, -u, w, t), f=(-w / 2, u / 2, t, u), b=(w / 2, u / 2, t, u), e=(-w / 2, -u / 2, t, u), c=(w / 2, -u / 2, t, u)).items(): g[n] = box((a - t * 0.35 if a > b else a, 0.008, b - t * 0.35 if b > a else b), RED_OFF, e, (x + z * 0.10, 0, z), bev=t * 0.3, seg=2)
            s.d.append((e, g))
        s.set("0")
    def set(s, n):
        n = str(n); s.n = n; k = len(n); W = k * s.w + s.h * 0.45; love = n == "♥"
        if love and not hasattr(s, "love"):  # a heart of light in place of the number
            q = [(0.053 * s.h * 16 * math.sin(a) ** 3 / 1.7, 0.053 * s.h * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 1.7 + 0.04 * s.h) for a in (2 * PI * i / 40 for i in range(40))]
            s.love = mesh([(0, -0.034, 0)] + [(x, -0.034, z) for x, z in q], [(0, i + 1, (i + 1) % 40 + 1) for i in range(40)], mat("#f0142c", 0.4, emit=1.1, name="heart"), s.o)
        if hasattr(s, "love"): s.love.hide_render = not love or bool(getattr(s, "gone", False))
        for q in (s.case, s.rim): q.scale = (W * (1.05 if q is s.rim else 1), 1, 1)
        for i, (e, g) in enumerate(s.d):
            on = i < k and not love; e.location.x = (i - (k - 1) / 2) * s.w
            for a, o in g.items(): o.hide_render = not on or bool(getattr(s, "gone", False)); o.data.materials[0] = RED_ON if on and a in SEG[n[i]] else RED_OFF
        for q in (s.case, s.rim): q.hide_render = bool(getattr(s, "gone", False))
    def hide(s, v=True): s.gone = v; s.set(s.n)


WHITE, BLACK, MOUTH, TONGUE, TEETH, SHINE = mat("#f7f4ee", 0.18, coat=0.5, name="eye"), mat("#0c0a0c", 0.12, coat=1, name="pupil"), mat("#4a0f16", 0.7, name="mouth"), mat("#d9606a", 0.5, name="tongue"), mat("#fbf8f0", 0.3, name="teeth"), mat("#ffffff", emit=1.6, name="shine")
FEEL = {  # lids open (0-1.3), tilt of the lids, brows (height, inner end, outer end), mouth (half width, open up, open down, corners up)
    "calm": (0.80, 0.00, (0.00, 0.035, 0.00), (0.26, 0.0, 0.0, 0.05)), "smile": (0.78, -0.05, (0.03, 0.045, 0.00), (0.34, 0.0, 0.0, 0.13)), "happy": (0.88, -0.05, (0.07, 0.02, 0.00), (0.34, 0.02, 0.24, 0.12)),
    "laugh": (0.24, -0.10, (0.08, 0.02, 0.00), (0.38, 0.03, 0.34, 0.14)), "wow": (1.30, 0.00, (0.13, 0.02, 0.00), (0.17, 0.16, 0.20, 0.00)), "think": (0.72, 0.00, (0.05, 0.00, 0.05), (0.20, 0.0, 0.0, -0.02)),
    "sad": (0.62, 0.22, (0.03, 0.08, -0.05), (0.24, 0.0, 0.0, -0.10)), "cry": (0.40, 0.26, (0.04, 0.11, -0.06), (0.24, 0.02, 0.10, -0.12)), "hurt": (0.95, 0.20, (0.08, 0.10, -0.04), (0.20, 0.0, 0.0, -0.08)),
    "angry": (0.62, -0.24, (-0.05, -0.08, 0.05), (0.24, 0.0, 0.0, -0.07)), "bored": (0.46, 0.02, (-0.01, 0.00, 0.00), (0.24, 0.0, 0.0, -0.02)), "shout": (1.15, 0.05, (0.10, 0.03, 0.00), (0.30, 0.10, 0.36, 0.03)), "tender": (0.66, 0.12, (0.05, 0.08, -0.04), (0.28, 0.0, 0.0, 0.09)),
    "love": (0.30, 0.16, (0.10, 0.17, -0.10), (0.30, 0.0, 0.0, 0.13)), "teary": (0.70, 0.18, (0.06, 0.12, -0.06), (0.32, 0.015, 0.16, 0.10)),
}


class Person:
    def __init__(s, skin="#d79a6c", R=0.25, leg=0.62, torso=0.56, wide=0.20, top="#3b6ea5", low="#2f3440", shoe="#3a2a22", hair="#1b1412", style="short", kind="man", nose=0.16, brow=0.075, brows=None, blush="#d8604a", shave=None, eye="#4a2a16", ears=True, dress=None, sign=True, flat=0.78, hand=1.0):
        s.R, s.Rx, s.Ry, s.Rz, s.leg, s.torso, s.kind = R, R, R * 0.93, R * 1.04, leg, torso, kind; s.skin = skinmat(skin, blush, R, shave); s.root = empty(); s.body = empty(s.root, (0, 0, leg)); s.top, s.dress = mat(top, 0.85, 0.2, bump=0.25, scale=190), dress; s.wide = wide
        s.neck = empty(s.body, (0, 0, torso)); s.h = empty(s.neck, (0, -0.01, 0.80 * s.Rz)); s.brow, s.hw = brow, hand
        # body
        w = wide
        if dress:  # a long dress or a dishdasha, down to the feet
            q = lambda z: leg * (z - 1) + 0.03
            s.gown = lathe([(w * 1.22, q(0.04)), (w * 1.20, q(0.10)), (w * 1.06, q(0.5)), (w * 0.98, 0), (w * 1.02, torso * 0.35), (w * 0.98, torso * 0.68), (w * 0.72, torso * 0.90), (w * 0.36, torso * 0.99), (w * 0.30, torso * 1.03)], mat(dress, 0.85, 0.2, bump=0.2, scale=170), s.body, sy=flat, wav=0.05)
            tors = [(w * 0.98, -0.075), (w * 1.09, -0.055), (w * 1.09, 0.0), (w * 1.07, torso * 0.15), (w * 1.07, torso * 0.4), (w * 1.02, torso * 0.68), (w * 0.76, torso * 0.90), (w * 0.40, torso * 0.985), (w * 0.34, torso * 1.02)] if top != dress else None
        else: tors = [(w * 0.80, -0.05), (w * 0.95, -0.02), (w * 1.02, torso * 0.15), (w * 1.0, torso * 0.45), (w * 0.96, torso * 0.70), (w * 0.74, torso * 0.89), (w * 0.40, torso * 0.98), (w * 0.34, torso * 1.02)]
        if tors: s.shirt = lathe(tors, s.top, s.body, sy=flat)
        s.flat = flat; tube([(0, 0, torso * 0.92), (0, 0, torso + 0.25 * R)], [w * 0.30, w * 0.30], s.skin, s.body); s.sh = (w * 0.94, 0, torso * 0.755); s.al = (torso * 0.52 + 0.05) * (0.86 if kind == "boy" else 1); ar = w * 0.27
        s.arms = [tube([(0, 0, 0)] * 4, [ar * 0.95, ar * 1.10, ar, ar * 0.92], s.top, s.body) for q in (-1, 1)]; s.hands = [s.makehand(q, ar * 1.05 * hand) for q in (-1, 1)]
        s.lr = w * 0.36; pants = mat(low, 0.85, 0.2, bump=0.2, scale=170); s.legs = [tube([(q * w * 0.45, 0, leg), (q * w * 0.45, 0, leg / 2), (q * w * 0.45, 0, 0.06)], [s.lr * 1.1, s.lr, s.lr * 0.86], pants, s.root) for q in (-1, 1)] if not dress else [tube([(0, 0, 0)] * 2, [s.lr * 0.7] * 2, s.skin, s.root) for q in (-1, 1)]
        k = 0.105 if kind != "boy" else 0.085; s.feet = [empty(s.root, (q * w * 0.45, 0, 0)) for q in (-1, 1)]
        for f in s.feet: ball((k * 0.56, k * 1.08, k * 0.52), mat(shoe, 0.4, coat=0.3), f, (0, -k * 0.38, k * 0.46)); ball((k * 0.60, k * 1.12, 0.016), mat("#efe8d8", 0.6), f, (0, -k * 0.38, 0.014))
        # head: one outline for the mesh and for everything that lies on the face
        n, r = 56, 41; z = [-math.cos(PI * j / (r - 1)) for j in range(r)]; vs = []
        for zn in z:
            f = s.ring(zn)
            for i in range(n): c, d = math.cos(2 * PI * i / n), math.sin(2 * PI * i / n); vs.append((s.Rx * f * math.copysign(abs(c) ** 0.92, c), s.Ry * f * math.copysign(abs(d) ** 0.92, d), s.Rz * zn))
        s.skull = mesh(vs, rings(n, r), s.skin, s.h)
        if ears:
            for q in (-1, 1): ball((0.13 * R, 0.17 * R, 0.24 * R), s.skin, s.h, (q * 1.02 * s.Rx * s.ring(-0.06), 0.02, -0.06 * R), (0, q * 0.12, q * -0.35)); ball((0.06 * R, 0.09 * R, 0.14 * R), mat("#b5674a", 0.6), s.h, (q * 1.09 * s.Rx * s.ring(-0.06), -0.018, -0.06 * R), (0, q * 0.12, q * -0.35))
        ball((nose * R * 1.05, nose * R * 1.1, nose * R * 0.95), s.skin, s.h, (0, s.front(0, -0.16 * R)[1] - 0.05 * R, -0.16 * R)); s.eyes = []; er = 0.30 * R; s.er = er; lidm = s.skin
        for q in (-1, 1):
            x, y, z = s.front(q * 0.385 * R, 0.13 * R); c = Vector((x, y + er * 0.42, z)); w_ = ball(er, WHITE, s.h, c); ir = ball((er * 0.60, er * 0.16, er * 0.60), mat(eye, 0.25, coat=1), s.h); pu = ball((er * 0.37, er * 0.16, er * 0.37), BLACK, s.h); sh = ball((er * 0.13, er * 0.06, er * 0.13), SHINE, s.h); up, dn = [s.lid(er * 1.075, k_, lidm) for k_ in (1, -1)]
            for o in (up, dn): o.parent = s.h; o.location = c
            s.eyes.append((q, c, ir, pu, sh, up, dn))
        bm = mat(brows or hair, 0.8); s.brows = [tube([(0, 0, 0)] * 3, [brow * R] * 3, bm, s.h) for _ in (0, 1)]
        g = [(0, 0)] + [(a / 7, b) for a in range(1, 8) for b in range(32)]; f = [(0, 1 + b, 1 + (b + 1) % 32) for b in range(32)] + [(1 + (a - 1) * 32 + b, 1 + a * 32 + b, 1 + a * 32 + (b + 1) % 32, 1 + (a - 1) * 32 + (b + 1) % 32) for a in range(1, 7) for b in range(32)]; s.mg = g
        s.hole, s.ton, s.tee = [mesh([(0, 0, 0)] * len(g), f, m, s.h) for m in (MOUTH, TONGUE, TEETH)]; s.lip = tube([(0, 0, 0)] * 5, [0.022 * R] * 5, mat("#8a3a30", 0.6), s.h); s.style(style, hair); s.sign = Sign(s.root, (0, 0, leg + torso + 2.02 * s.Rz + (0.20 if kind == "boy" else 0.17))) if sign else None
        s.feel = dict(zip(("lid", "tilt", "brow", "mouth"), FEEL["calm"])); s.look = (0, 0); s.pose()
    def ring(s, zn): b = max(0.0, 1 - abs(zn) ** 2.25) ** (1 / 2.25); return b * (1 + 0.07 * math.exp(-((zn + 0.38) / 0.33) ** 2) - 0.035 * math.exp(-((zn - 0.55) / 0.3) ** 2))
    def front(s, x, z, out=0.0):  # the point of the face at x, z
        f = s.ring(clamp(z / s.Rz, -0.999, 0.999)); X, Y = s.Rx * f, s.Ry * f; q = max(0.0, 1 - min(1, abs(x / max(1e-6, X)) ** (1 / 0.92)) ** 2) ** 0.5; y = -Y * q ** 0.92
        if out: v = Vector((x / s.Rx ** 2, y / s.Ry ** 2, z / s.Rz ** 2)).normalized() * out; return (x + v.x, y + v.y, z + v.z)
        return (x, y, z)
    def lid(s, r, k, m):
        n, j_ = 28, 9; vs = [(r * math.cos(2 * PI * i / n) * math.cos(PI / 2 * j / (j_ - 1)), r * math.sin(2 * PI * i / n) * math.cos(PI / 2 * j / (j_ - 1)), k * r * math.sin(PI / 2 * j / (j_ - 1))) for j in range(j_) for i in range(n)]; o = mesh(vs, rings(n, j_), m); a = o.modifiers.new("s", "SOLIDIFY"); a.thickness = r * 0.10; a.offset = -1 if k == 1 else 1; return o
    def makehand(s, q, r):
        e = empty(s.body); ball((r * 0.98, r * 0.66, r * 1.12), s.skin, e, (0, 0, r * 0.75)); f = []
        for i, (x, l) in enumerate(((-0.62, 0.92), (-0.21, 1.12), (0.21, 1.10), (0.62, 0.88))): f.append(tube([(x * r, 0, r * 1.35), (x * r * 1.12, -0.10 * r, r * (1.45 + l * 0.6)), (x * r * 1.16, -0.35 * r, r * (1.4 + l))], [r * 0.31, r * 0.30, r * 0.24], s.skin, e, 4))
        tube([(-q * r * 0.7, -0.1 * r, r * 0.5), (-q * r * 1.18, -0.3 * r, r * 0.95), (-q * r * 1.22, -0.5 * r, r * 1.4)], [r * 0.34, r * 0.32, r * 0.25], s.skin, e, 4); e["r"] = r; s.fing = getattr(s, "fing", []) + [(q, r, f)]; return e
    def fingers(s, i, curl=0.0, point=False):  # 0 = open hand, 1 = fist; point: only the first finger stays open
        q, r, f = s.fing[i]
        for k, (x, l) in enumerate(((-0.62, 0.92), (-0.21, 1.12), (0.21, 1.10), (0.62, 0.88))):
            c = 0.0 if point and k == (0 if q == 1 else 3) else 1.0 if point else curl; a = 0.35 + 1.5 * c; b = 0.3 + 2.4 * c; L = l * r * 0.62; p0 = Vector((x * r, 0, r * 1.35)); p1 = p0 + Vector((0, -math.sin(a * 0.6), math.cos(a * 0.6))) * L; p2 = p1 + Vector((0, -math.sin(b), math.cos(b))) * L; bend(f[k], (p0, p1, p2))
    def patch(s, o, line):  # line(angle) = (x, z) of the edge; fills it on the face
        cx, cz, out, L = line; v = np.empty((len(s.mg), 3)); e = [L(2 * PI * b / 32) for b in range(32)]
        for i, (a, b) in enumerate(s.mg): x, z = (cx + a * (e[b][0] - cx), cz + a * (e[b][1] - cz)) if i else (cx, cz); v[i] = s.front(x, z, out)
        o.data.vertices.foreach_set("co", v.ravel()); o.data.update()
    def face(s, feel="calm", feel2=None, k=1.0, talk=None, look=(0, 0), blink=0.0):  # from one feeling to the next (k 0-1); talk = loudness of the voice 0-1; look = right, up
        R = s.R; A, B = FEEL[feel], FEEL[feel2 or feel]; lid, tilt = mix(A[0], B[0], k), mix(A[1], B[1], k); br, mo = vmix(A[2], B[2], k), vmix(A[3], B[3], k); s.look = look
        if talk is not None and talk > 0.04: mo = (mo[0] * (0.86 + 0.1 * talk), 0.02 + 0.07 * talk, 0.05 + 0.26 * talk, mo[3] * 0.8)
        lid *= 1 - blink
        for q, c, ir, pu, sh, up, dn in s.eyes:
            d = Vector((look[0] - q * 0.05, -1, look[1])).normalized(); r = d.to_track_quat("-Y", "Z").to_euler()
            for o, f in ((ir, 0.900), (pu, 0.945)): o.location = c + d * s.er * f; o.rotation_euler = r
            sh.location = c + (d + Vector((-0.24, -0.05, 0.26))).normalized() * s.er * 1.045; up.rotation_euler = (mix(math.radians(-36), math.radians(58), lid), q * -tilt, 0); up.rotation_euler = (-mix(math.radians(-36), math.radians(58), lid), q * tilt, 0); dn.rotation_euler = (math.radians(38 if lid > 0.3 else mix(34, 38, lid / 0.3)), 0, 0)
        for q, b in zip((-1, 1), s.brows):
            h, i_, o_ = br; zz = 0.56 + h; P = [s.front(q * x * R, (zz + d) * R, s.brow * R * 0.55) for x, d in ((0.14, i_), (0.40, 0.055 + (i_ + o_) / 2), (0.66, o_ - 0.03))]; bend(b, P, [s.brow * R * 0.95, s.brow * R, s.brow * R * 0.55])
        w, a, b_, c_ = [v * R for v in mo]; z0 = -0.50 * R; cu = lambda x: c_ * (x / max(1e-6, w)) ** 2; op = a + b_ > 0.012 * R
        for o in (s.hole, s.ton, s.tee): o.hide_render = not op or (o is not s.hole and b_ < 0.10 * R)
        s.lip.hide_render = op
        if op:
            zt = lambda x: a * (max(0, 1 - (x / w) ** 2)) ** 0.5 + cu(x); zb = lambda x: -b_ * (max(0, 1 - (x / w) ** 2)) ** 0.62 + cu(x)
            s.patch(s.hole, (0, z0 - (b_ - a) / 2, 0.004, lambda t: (w * math.cos(t), z0 + (zt if math.sin(t) >= 0 else zb)(w * math.cos(t))))); w2 = w * 0.62; s.patch(s.ton, (0, z0 - b_ * 0.72, 0.007, lambda t: (w2 * math.cos(t), max(z0 + zb(w2 * math.cos(t)) + 0.012 * R, z0 - b_ * 0.74 + b_ * 0.22 * math.sin(t))))); w3 = w * 0.74; h3 = min(0.10 * R, (a + b_) * 0.30)
            s.patch(s.tee, (0, z0 + a - h3 / 2, 0.0065, lambda t: (w3 * math.cos(t), z0 + zt(w3 * math.cos(t)) - 0.008 * R - (h3 if math.sin(t) < 0 else 0))))
        else: bend(s.lip, [s.front(x * w, z0 + cu(x * w), 0.004) for x in (-1, -0.5, 0, 0.5, 1)], [0.018 * R, 0.030 * R, 0.032 * R, 0.030 * R, 0.018 * R])
    def pose(s, left=None, right=None, turn=(0, 0, 0), lean=(0, 0, 0), bob=0.0, walk=None, step=0.16, way=None, head=None, sit=False, feet=None):
        """left/right: where the hands are, from the hips (x, y, z); None = hanging. turn: head up/down, tilt, left/right. walk: phase of the steps."""
        s.body.location = (0, 0, s.leg + bob); s.body.rotation_euler = lean; s.neck.rotation_euler = (turn[0], turn[1], turn[2]); w, t = s.wide, s.torso; sw = math.sin(walk) if walk is not None else 0
        for i, (q, h) in enumerate(((-1, left), (1, right))):
            a = (q * s.sh[0], s.sh[1], s.sh[2]); h = h or (q * (w * 1.32), -0.03 + q * sw * -0.55 * step * 1.4, t * 0.80 - 1.86 * s.al * (1 - 0.06 * abs(sw))); e, b = ik(a, h, s.al, s.al, (way or [None, None])[i] or (q * 0.55, 0.55, -0.75)); bend(s.arms[i], ((q * w * 0.45, 0, t * 0.80), a, e, b)); d = (Vector(b) - Vector(e)).normalized(); s.hands[i].location = Vector(b) - d * 0.012; s.hands[i].rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        for i, q in enumerate((-1, 1)):
            x = q * w * 0.45; hip = (x, 0, s.leg + bob); f = feet[i] if feet else (x, 0, 0)
            if walk is not None: p = walk + (PI if q == 1 else 0); f = (x, math.sin(p) * step, max(0, math.cos(p)) * step * 0.55)
            k, b = ik(hip, (f[0], f[1], f[2] + 0.07), s.leg * 0.49, s.leg * 0.49, (0, -1, 0)); bend(s.legs[i], (hip, k, b) if not s.dress else ((b.x, b.y, b.z + 0.10), b)); s.feet[i].location = (b.x, b.y, b.z - 0.07); s.feet[i].rotation_euler = ((-0.5 * max(0, math.cos(walk + (PI if q == 1 else 0))) if walk is not None else 0), 0, q * 0.12)
    def at(s, x, y, face=0.0, z=0.0): s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, face); return s
    def reach(s, pt, lean=(0, 0, 0), bob=0.0): return tuple((W(s.root) @ Matrix.Translation((0, 0, s.leg + bob)) @ Euler(lean).to_matrix().to_4x4()).inverted() @ Vector(pt))  # a place in the world -> left / right of pose()
    def on(s, x=0, y=0, z=0): return W(s.h) @ Vector((x * s.R, y * s.R, z * s.R))  # a place on the head in the world, in head sizes
    def all(s): return [s.root] + list(s.root.children_recursive)
    def hide(s, v=True):
        for o in s.all(): o.hide_render = v
        if s.sign: s.sign.gone = v; s.sign.set(s.sign.n)
    # hair and hats
    def cap(s, line, thick, m, groove=0.0, lump=0.0, out=0.0):  # a cover on the head down to line(angle) = height; angle 0 = front
        n, r = 72, 22; vs = []
        for j in range(r):
            for i in range(n):
                a = 2 * PI * i / n; b = line(math.atan2(math.sin(a), math.cos(a))); u = j / (r - 1); zn = math.cos(mix(0.02, math.acos(clamp(b, -0.98, 0.98)), u)); f = s.ring(zn); th = (thick * (1 - max(0, (u - 0.72) / 0.28) ** 2) + 0.004) * (1 + groove * math.sin(a * 17 + 3 * math.sin(u * 5)) * u) + lump * math.sin(a * 5 + u * 7) * math.sin(u * PI); c, d = math.sin(a), -math.cos(a)
                vs.append(((s.Rx * f + th) * math.copysign(abs(c) ** 0.92, c), (s.Ry * f + th) * math.copysign(abs(d) ** 0.92, d), s.Rz * zn + th * zn + out))
        return mesh(vs, [f[::-1] for f in rings(n, r)] + [tuple(range(n))], m, s.h)
    def style(s, st, col):
        R, m = s.R, mat(col, 0.55, 0.45, bump=0.35, scale=90); rnd = random.Random(3)
        if st == "curly":
            s.cap(lambda a: 0.42 if abs(a) < 0.9 else mix(0.42, -0.22, ez((abs(a) - 0.9) / 0.6)), 0.05 * R, m)
            for k in range(150):
                a, zn = rnd.uniform(-PI, PI), rnd.uniform(-0.25, 1.0); lo = 0.50 if abs(a) < 0.85 else mix(0.50, -0.16, ez((abs(a) - 0.85) / 0.6))
                if zn < lo: continue
                f = s.ring(min(zn, 0.985)); r = rnd.uniform(0.15, 0.23) * R; p = Vector((s.Rx * f * math.sin(a), -s.Ry * f * math.cos(a), s.Rz * zn)); p += p.normalized() * r * 0.35; ball((r, r, r * 0.92), m, s.h, p, n=16)
        elif st == "short": s.cap(lambda a: (0.52 + 0.06 * math.sin(a * 3)) if abs(a) < 0.95 else mix(0.52, -0.02, ez((abs(a) - 0.95) / 0.35)) if abs(a) < 1.75 else mix(-0.02, -0.55, ez((abs(a) - 1.75) / 0.5)), 0.11 * R, m, 0.12)
        elif st == "part":
            s.cap(lambda a: (0.50 - 0.05 * a) if abs(a) < 0.95 else mix(0.50, -0.08, ez((abs(a) - 0.95) / 0.35)) if abs(a) < 1.75 else mix(-0.08, -0.60, ez((abs(a) - 1.75) / 0.5)), 0.12 * R, m, 0.10); f = [(-0.42, 0.74), (-0.10, 0.93), (0.30, 0.90), (0.62, 0.62)]; tube([s.front(x * R, z * R, 0.13 * R) for x, z in f], [0.08 * R, 0.17 * R, 0.17 * R, 0.07 * R], m, s.h)
        elif st == "old":  # white hair at the sides, a small white cap on top
            s.cap(lambda a: 0.62 if abs(a) < 1.15 else mix(0.62, -0.10, ez((abs(a) - 1.15) / 0.25)) if abs(a) < 1.8 else mix(-0.10, -0.55, ez((abs(a) - 1.8) / 0.4)), 0.09 * R, m, 0.15); s.cap(lambda a: 0.60 + 0.05 * math.cos(a), 0.13 * R, mat("#efe9dc", 0.9, bump=0.5, scale=260))
        elif st == "scarf":  # a scarf around the head, open at the face
            m = mat(col, 0.88, 0.2, bump=0.15, scale=150); n, r = 72, 26; vs = []; hx, hz, z0 = 0.80 * R, 0.90 * R, 0.02 * R
            for j in range(r):
                for i in range(n):
                    t = 2 * PI * i / n; ex, ez_ = hx * math.cos(t), z0 + hz * math.sin(t); p0 = Vector(s.front(ex, ez_, 0)); u = j / (r - 1); d = (p0.normalized() * (1 - u) + Vector((0, 1, 0.05)) * u) if u < 1 else Vector((0, 1, 0.05)); d.normalize(); zn = clamp(d.z / (d.length or 1), -0.98, 0.98); k = 1 / math.sqrt((d.x / s.Rx) ** 2 + (d.y / s.Ry) ** 2 + (d.z / s.Rz) ** 2); th = 0.045 * R + 0.12 * R * ez(u * 6) + 0.014 * R * math.sin(t * 5 + u * 9) * ez(u * 4); vs.append((p0 + p0.normalized() * th) if j == 0 else d * (k * 1.04 + th))
            mesh(vs, [f[::-1] for f in rings(n, r)], m, s.h); tube([s.front(hx * math.cos(t) * 0.99, z0 + hz * math.sin(t) * 0.99, 0.06 * R) for t in [2 * PI * k / 24 for k in range(25)]], [0.085 * R] * 25, m, s.h); lathe([(0.78 * R, 0.34 * R), (0.88 * R, 0.10 * R), (1.02 * R, -0.18 * R), (1.08 * R, -0.42 * R), (0.96 * R, -0.60 * R)], m, s.neck, sy=0.88, wav=0.03, cap=False).modifiers.new("s", "SOLIDIFY").thickness = 0.02
        elif st == "helmet":
            s.cap(lambda a: 0.50 if abs(a) < 0.95 else mix(0.50, -0.05, ez((abs(a) - 0.95) / 0.35)) if abs(a) < 1.75 else mix(-0.05, -0.55, ez((abs(a) - 1.75) / 0.5)), 0.08 * R, m, 0.1); h = mat("#ffb90f", 0.35, coat=0.6); z = 0.40 * s.Rz; ball((1.24 * R, 1.30 * R, 0.055 * R), h, s.h, (0, -0.10 * R, z), n=48); n, k = 48, 14
            mesh([(1.10 * R * math.cos(2 * PI * i / n) * math.cos(PI / 2 * j / (k - 1)), 1.10 * R * math.sin(2 * PI * i / n) * math.cos(PI / 2 * j / (k - 1)), 0.92 * R * math.sin(PI / 2 * j / (k - 1))) for j in range(k) for i in range(n)], rings(n, k), h, s.h, (0, 0, z))
            for x in (-0.34, 0, 0.34): tube([(x * R, 1.12 * R * math.cos(t) * (1 - 0.18 * abs(x)), z + 0.94 * R * math.sin(t) * (1 - 0.16 * abs(x))) for t in [PI * v / 10 for v in range(11)]], [0.05 * R] * 11, h, s.h, 4)
        elif st == "sidara":  # the folded hat of old gentlemen in Baghdad
            s.cap(lambda a: 0.84 if abs(a) < 1.15 else mix(0.84, -0.10, ez((abs(a) - 1.15) / 0.25)) if abs(a) < 1.8 else mix(-0.10, -0.55, ez((abs(a) - 1.8) / 0.4)), 0.055 * R, m, 0.08); n, k = 64, 18; vs = []; b = mat("#1b1a1d", 0.92, 0.15, bump=0.3, scale=220); z0 = 0.67 * s.Rz; f = s.ring(0.60)
            for j in range(k):
                u = j / (k - 1); hx, hy = (s.Rx * f + 0.10 * R) * math.sqrt(max(0.0, 1 - (0.97 * u) ** 2.2)), (s.Ry * f + 0.12 * R) * mix(1, 1.12, u)
                for i in range(n): t = 2 * PI * i / n; vs.append((hx * math.cos(t), hy * math.sin(t), z0 + 0.66 * R * u + 0.12 * R * u * math.sin(t) ** 2))
            mesh(vs, rings(n, k) + [tuple((k - 1) * n + i for i in range(n))], b, s.h, (0, 0, 0), (-0.06, 0, 0)); tube([((s.Rx * f + 0.115 * R) * math.cos(t), (s.Ry * f + 0.135 * R) * math.sin(t), z0 + 0.05 * R) for t in [2 * PI * v / 24 for v in range(25)]], [0.06 * R] * 25, b, s.h, 4)
    # small things for one person
    def moustache(s, col, size=1.0):
        R = s.R; m = mat(col, 0.8, bump=0.4, scale=120)
        for q in (-1, 1): tube([s.front(q * x * R, z * R, 0.05 * R) for x, z in ((0.01, -0.325), (0.17 * size, -0.35), (0.36 * size, -0.42))], [0.085 * R * size, 0.085 * R * size, 0.02 * R], m, s.h)
    def glasses(s, col="#22242c", r=0.36):
        R, m = s.R, mat(col, 0.3, coat=0.5)
        for q, c, *_ in s.eyes: tube([(c.x + r * R * math.cos(t), c.y - s.er * 1.02 + 0.10 * R * abs(math.cos(t)) * (1 if math.cos(t) * q > 0 else 0), c.z + r * R * 0.92 * math.sin(t)) for t in [2 * PI * k / 12 for k in range(13)]], [0.032 * R] * 13, m, s.h); tube([(q * 0.72 * R, c.y - s.er * 0.8, c.z + 0.05 * R), (q * 1.0 * R, c.y + 0.5 * R, c.z + 0.05 * R), (q * 1.0 * R, 0.05 * R, c.z)], [0.03 * R] * 3, m, s.h)
        c = s.eyes[0][1]; tube([(-0.05 * R, c.y - s.er * 1.02, c.z + 0.06 * R), (0, c.y - s.er * 1.08, c.z + 0.09 * R), (0.05 * R, c.y - s.er * 1.02, c.z + 0.06 * R)], [0.03 * R] * 3, m, s.h)
    def chest(s, x, u, out=0.006):  # a point on the front of the shirt; u = height 0-1
        w, t = s.wide * 1.0, s.torso; z = u * t; p = [(-0.02, 0.95), (0.15, 1.02), (0.45, 1.0), (0.70, 0.96), (0.89, 0.74), (0.98, 0.40)]; r = w * np.interp(u, [a for a, _ in p], [b for _, b in p]); return (x, -s.flat * math.sqrt(max(0, r * r - x * x)) - out, z)
    def suit(s, tie="#b3261e"):
        w = s.wide; sh = mat("#f3f1ea", 0.8); m = s.top
        n = 9; vs, fs = [], []
        for k in range(n):
            u = mix(0.50, 0.93, k / (n - 1)); a = mix(0.02, 0.40, (k / (n - 1)) ** 0.9) * w; vs += [s.chest(q * a, u, 0.008) for q in (-1, -0.5, 0, 0.5, 1)]
        for k in range(n - 1): fs += [(k * 5 + i, k * 5 + i + 1, k * 5 + i + 6, k * 5 + i + 5) for i in range(4)]
        mesh(vs, fs, sh, s.body); tube([s.chest(0, u, 0.016) for u in (0.90, 0.84, 0.70, 0.53)], [0.020, 0.013, 0.024, 0.010], mat(tie, 0.5), s.body, 3)
        for q in (-1, 1): tube([s.chest(q * mix(0.42, 0.03, v) * w, mix(0.93, 0.48, v), 0.010) for v in (0, 0.35, 0.7, 1)], [0.022, 0.030, 0.026, 0.012], m, s.body, 3)
        for u in (0.40, 0.24): ball(0.011, mat("#0d0e12", 0.3), s.body, s.chest(0, u, 0.004), n=12)
    def apron(s, col="#f4efe3"):
        w, t = s.wide, s.torso; n, k = 11, 12; vs = []; fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]
        for j in range(k):
            u = mix(-0.75, 0.72, j / (k - 1)); a = w * (0.86 if u < 0.28 else mix(0.86, 0.46, (u - 0.28) / 0.44))
            for i in range(n): x = a * mix(-1, 1, i / (n - 1)); r = w * (1.10 if u < 0.2 else 1.06); z = u * t; vs.append((x, -s.flat * math.sqrt(max(0.0, r * r - x * x)) * (1.10 if u < 0 else 1.03) - 0.012, z))
        o = mesh(vs, fs, mat(col, 0.9, bump=0.2, scale=160), s.body); o.modifiers.new("s", "SOLIDIFY").thickness = 0.008; tube([s.chest(q * 0.44 * w, 0.72, 0.012) if h < 1 else (q * 0.30 * w, 0.02, t * 1.0) for q, h in ((-1, 0), (-1, 1))], [0.009] * 2, mat(col, 0.9), s.body, 2); tube([s.chest(0.44 * w, 0.72, 0.012), (0.30 * w, 0.02, t)], [0.009] * 2, mat(col, 0.9), s.body, 2); return o


def bread(par=None, loc=(0, 0, 0), rot=(0, 0, 0), size=1.0, _b=[]):  # Iraqi samoon: a small boat with a cut on top
    if not _b:
        n, r = 24, 13; vs = []
        for j in range(r):
            for i in range(n):
                a, b = 2 * PI * i / n, PI * j / (r - 1); x, y, z = math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), -math.cos(b); k = max(0.0, 1 - abs(x) ** 1.7); cut = 0.30 * math.exp(-(y / 0.16) ** 2) * k if z > 0 else 0; vs.append((x * 0.105, y * 0.054 * (0.22 + 0.78 * k), z * (0.034 if z > 0 else 0.018) * (0.35 + 0.65 * k) * (1 - cut)))
        g = NOW[0]; NOW[0] = None; m = bpy.data.materials.new("bread"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; t = N.new("ShaderNodeTexCoord"); q = N.new("ShaderNodeSeparateXYZ"); L.new(t.outputs["Object"], q.inputs[0]); w = N.new("ShaderNodeMapRange"); L.new(q.outputs[2], w.inputs[0]); w.inputs[1].default_value, w.inputs[2].default_value = 0.004, 0.034; z = N.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 28; L.new(t.outputs["Object"], z.inputs["Vector"]); ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; L.new(z.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = 0.5; L.new(w.outputs[0], ad.inputs[2]); ra = N.new("ShaderNodeValToRGB"); e = ra.color_ramp.elements; e[0].position, e[1].position = 0.25, 1.05; e[0].color = (*rgb("#dba75f"), 1); e[1].color = (*rgb("#a65a1e"), 1); L.new(ad.outputs[0], ra.inputs[0]); L.new(ra.outputs[0], N["Principled BSDF"].inputs["Base Color"]); N["Principled BSDF"].inputs["Roughness"].default_value = 0.6
        _b.append(mesh(vs, rings(n, r), m)); _b[0].hide_render = True; NOW[0] = g
    return same(_b[0], par, loc, rot, size)


def sheet(fn, nu, nv, m, par=None, loc=(0, 0, 0), rot=(0, 0, 0)):  # a curved picture: fn(u, v) = place, u to the right, v up, 0-1
    o = mesh([fn(i / (nu - 1), j / (nv - 1)) for j in range(nv) for i in range(nu)], [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], m, par, loc, rot); uv = o.data.uv_layers.new()
    for l in o.data.loops: k = l.vertex_index; uv.data[l.index].uv = ((k % nu) / (nu - 1), (k // nu) / (nv - 1))
    return o
def picture(png, emit=0.0):  # a material made of a png with see-through parts
    m = bpy.data.materials.new("pic"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(png); p = N["Principled BSDF"]; L.new(t.outputs[0], p.inputs["Base Color"]); L.new(t.outputs[1], p.inputs["Alpha"]); p.inputs["Roughness"].default_value = 0.8
    if emit: L.new(t.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit
    return m


def camera():
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); sc.camera = o; c.sensor_fit = "VERTICAL"; c.sensor_height = 36; c.clip_start = 0.02; c.dof.use_dof = True; c.dof.aperture_fstop = 3.5; return o
def aim(o, pos, to, mm=40, focus=None, roll=0.0, f=3.5):
    o.location = pos; o.rotation_euler = (Vector(to) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); o.rotation_euler.rotate_axis("Z", roll); o.data.lens = mm; o.data.dof.focus_distance = (Vector(focus or to) - Vector(pos)).length; o.data.dof.aperture_fstop = f
def render(width=1080, samples=4, look="AgX - Medium High Contrast", exposure=0.35):
    r, y = sc.render, sc.cycles; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = width, width * 16 // 9; r.use_persistent_data = True; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 95; y.device = "CPU"; y.samples = samples; y.use_adaptive_sampling = True; y.adaptive_threshold = 0.05; y.use_denoising = True; y.denoiser = "OPENIMAGEDENOISE"; y.max_bounces = 3; y.diffuse_bounces = 2; y.glossy_bounces = 1; y.transmission_bounces = 1; y.use_light_tree = False; y.use_fast_gi = True; y.fast_gi_method = "REPLACE"; y.ao_bounces = y.ao_bounces_render = 1; y.denoising_prefilter = "FAST"; y.sample_clamp_indirect = 4; y.caustics_reflective = y.caustics_refractive = False; y.seed = 1; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = look; sc.view_settings.exposure = exposure
def world(col="#bcd3ff", power=0.5):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"].inputs; b[0].default_value = (*rgb(col), 1); b[1].default_value = power; w.light_settings.distance = 1.2; return b
def shot(path): sc.render.filepath = path; bpy.ops.render.render(write_still=True)
