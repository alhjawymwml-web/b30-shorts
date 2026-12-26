"""Rooms of the building: the corridor of a floor, the lift, and the bakery on the ground floor. Used by the episodes."""
from kit import *

CW, CH, CL = 3.3, 2.95, 13.0  # the corridor: width, height, length. It starts at y = 0 (the lift door) and goes to +y


def tiles(x0, x1, y0, y1, s=0.44, a="#efe2c6", b="#b9603f", c="#2f6f73"):  # the old cement tiles of Baghdad homes, made as one mesh with colours
    m = bpy.data.materials.get("tiles")
    if not m:
        m = bpy.data.materials.new("tiles"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.22; p.inputs["Coat Weight"].default_value = 0.25; t = N.new("ShaderNodeTexCoord"); q = N.new("ShaderNodeSeparateXYZ"); L.new(t.outputs["Object"], q.inputs[0])
        def M(op, x, y=None):
            n = N.new("ShaderNodeMath"); n.operation = op
            for i, v in enumerate((x, y)):
                if v is None: continue
                if isinstance(v, (int, float)): n.inputs[i].default_value = v
                else: L.new(v, n.inputs[i])
            return n.outputs[0]
        u, v = (M("SUBTRACT", M("FRACT", M("DIVIDE", q.outputs[k], s)), 0.5) for k in (0, 1)); au, av = M("ABSOLUTE", u), M("ABSOLUTE", v); star = M("ADD", M("POWER", au, 0.62), M("POWER", av, 0.62)); r = M("SQRT", M("ADD", M("MULTIPLY", u, u), M("MULTIPLY", v, v))); edge = M("GREATER_THAN", M("MAXIMUM", au, av), 0.488); corner = M("LESS_THAN", M("ADD", M("SUBTRACT", 0.5, au), M("SUBTRACT", 0.5, av)), 0.20)
        def over(base, col, f): x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L.new(f, x.inputs[0]); (L.new(base, x.inputs[6]) if not isinstance(base, tuple) else setattr(x.inputs[6], "default_value", base)); x.inputs[7].default_value = (*rgb(col), 1); return x.outputs[2]
        o = over((*rgb(a), 1), b, M("LESS_THAN", star, 0.98)); o = over(o, a, M("LESS_THAN", r, 0.13)); o = over(o, c, M("LESS_THAN", r, 0.085)); o = over(o, c, corner); o = over(o, "#cdbb98", edge); L.new(o, p.inputs["Base Color"])
    return mesh([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [(0, 1, 2, 3)], m, smooth=False)


def flat(x, y, col, num, side, font=None):  # the door of a flat in the side wall; side -1 = left wall
    e = empty(None, (x, y, 0), (0, 0, PI / 2 * -side)); wood, fr = mat(col, 0.45, coat=0.25), mat("#f2ead9", 0.6)
    box((1.0, 0.10, 2.14), fr, e, (0, 0.02, 1.07), bev=0.02); box((0.84, 0.07, 2.02), wood, e, (0, -0.02, 1.01), bev=0.012)
    for z, h in ((0.52, 0.66), (1.42, 0.86)): box((0.62, 0.04, h), wood, e, (0, -0.055, z), bev=0.018); box((0.46, 0.03, h - 0.16), wood, e, (0, -0.075, z), bev=0.02)
    g = mat("#e7b84a", 0.22, metal=1); ball(0.034, g, e, (0.33, -0.11, 0.98), n=16); box((0.05, 0.02, 0.17), g, e, (0.33, -0.065, 0.98), bev=0.01); box((0.17, 0.02, 0.10), mat("#1d4f91", 0.3, coat=0.5), e, (0, -0.10, 1.80), bev=0.01); word(str(num), 0.075, mat("#ffffff", emit=0.4), e, (0, -0.113, 1.80), font=font, deep=0.001); return e


def plant(x, y, h=0.9, pot="#d9a441", r=0.17):  # a plant in an old oil tin
    e = empty(None, (x, y, 0)); lathe([(r, 0), (r, 0.26)], mat(pot, 0.35, metal=0.3), e, n=24, k=4); [lathe([(r * 1.03, z - 0.008), (r * 1.05, z), (r * 1.03, z + 0.008)], mat(pot, 0.3, metal=0.4), e, n=24, k=5, cap=False) for z in (0.06, 0.13, 0.20)]; ball((r * 0.96, r * 0.96, 0.03), mat("#4a2f1c", 0.95), e, (0, 0, 0.26), n=20); rnd = random.Random(int(x * 91 + y * 7)); lm = mat("#3f8f3e", 0.45, tint="#2b6d35", scale=9)
    for k in range(17):
        a = k * 2.4 + rnd.random(); L = h * rnd.uniform(0.45, 0.85); tip = Vector((math.cos(a) * L * 0.62, math.sin(a) * L * 0.62, 0.28 + L * rnd.uniform(0.5, 0.95))); mid = Vector((math.cos(a) * L * 0.24, math.sin(a) * L * 0.24, 0.28 + L * 0.62)); tube([(0, 0, 0.26), mid, tip], [0.008, 0.007, 0.003], lm, e, 2); d = (tip - mid).normalized(); ball((0.055 * h + 0.012, 0.016, 0.15 * h + 0.03), lm, e, mid.lerp(tip, 0.75), d.to_track_quat("Z", "Y").to_euler(), n=12)
    return e


def corridor(floor=8, font=None):
    NOW[0] = "hall"; w = CW / 2; up, low, trim = mat("#f3dfb4", 0.85, bump=0.06, scale=14), mat("#3fa3a0", 0.35, coat=0.3), mat("#fff6e2", 0.5)
    tiles(-w, w, -0.2, CL)
    for q in (-1, 1): box((0.12, CL + 0.4, CH), up, None, (q * (w + 0.06), CL / 2, CH / 2)); box((0.03, CL, 1.02), low, None, (q * (w - 0.012), CL / 2, 0.51)); box((0.05, CL, 0.05), trim, None, (q * (w - 0.02), CL / 2, 1.04), bev=0.015); box((0.045, CL, 0.13), mat("#7a4326", 0.4), None, (q * (w - 0.018), CL / 2, 0.065), bev=0.01)
    cols = ["#c2412d", "#2b62a8", "#3d8b4d", "#d98a1f", "#7a3f8f", "#1f8a93"]
    for i, y in enumerate((1.9, 4.5, 7.1, 9.7)):
        for k, q in enumerate((-1, 1)): flat(q * (w - 0.02), y + (0.0 if q < 0 else 0.7), cols[(i * 2 + k) % 6], floor * 10 + i * 2 + k + 1, q, font)
    # the end: a big window with coloured glass, the sun and the roofs of the city
    end = mat("#f0d9aa", 0.9); box((CW, 0.12, 0.72), end, None, (0, CL, 0.36)); [box((0.62, 0.12, 1.88), end, None, (q * (w - 0.31), CL, 1.66)) for q in (-1, 1)]; box((CW, 0.12, 0.35), end, None, (0, CL, 2.775)); fr = mat("#7b4a26", 0.5)
    for x in (-1.0, -0.5, 0, 0.5, 1.0): box((0.05, 0.08, 1.9), fr, None, (x, CL - 0.04, 1.66), bev=0.01)
    for z in (0.74, 1.95, 2.58): box((2.08, 0.09, 0.055), fr, None, (0, CL - 0.045, z), bev=0.01)
    for i, x in enumerate((-0.75, -0.25, 0.25, 0.75)): box((0.45, 0.01, 0.58), mat(["#ff5b4a", "#ffc83d", "#37b6a4", "#4a8dff"][i], emit=2.2), None, (x, CL + 0.02, 2.27))
    box((9, 0.02, 5), mat("#ffe2a8", emit=2.6), None, (0, CL + 6, 2.2)); rnd = random.Random(4)
    for k in range(11): h = rnd.uniform(0.5, 1.5); box((0.7, 0.4, h), mat(["#e2b77a", "#d49a62", "#eccb94"][k % 3], 0.9), None, (-3.4 + k * 0.68, CL + 4.2 + rnd.random(), 0.1 + h / 2))
    for x in (-1.3, 1.1): tube([(x, CL + 3.4, 0), (x + 0.05, CL + 3.4, 1.0), (x, CL + 3.4, 1.75)], [0.05, 0.04, 0.035], mat("#8a5a33"), None, 3); [tube([(x, CL + 3.4, 1.75), (x + math.cos(a) * 0.35, CL + 3.4, 1.95 + 0.1 * math.sin(a)), (x + math.cos(a) * 0.62, CL + 3.4, 1.62 + 0.25 * math.sin(a))], [0.02, 0.05, 0.01], mat("#3a7a3a"), None, 2) for a in [PI * v / 7 for v in range(8)]]
    # things that stand in every Iraqi corridor
    plant(-w + 0.24, 3.2, 1.0); plant(w - 0.24, 3.75, 0.8, "#c9402f"); plant(-w + 0.24, 8.4, 1.1, "#2b62a8"); plant(w - 0.24, 11.7, 1.1)
    e = empty(None, (w - 0.26, 0.95, 0)); lathe([(0.15, 0.02), (0.165, 0.10), (0.165, 0.52), (0.13, 0.62), (0.05, 0.66), (0.05, 0.70)], mat("#3f8ad0", 0.35, coat=0.4), e, n=32); lathe([(0.10, 0.70), (0.10, 0.80)], mat("#3f8ad0", 0.35, coat=0.4), e, n=24, k=3, cap=False).modifiers.new("s", "SOLIDIFY").thickness = 0.012; ball(0.035, mat("#d6a03a", 0.3, metal=1), e, (0, 0, 0.74), n=14)  # a gas bottle
    for i, (x, y, r) in enumerate(((-w + 0.30, 1.52, 0.3), (-w + 0.42, 1.55, 0.1), (w - 0.32, 5.0, -0.2), (w - 0.45, 4.96, 0.1))): ball((0.045, 0.115, 0.035), mat(["#8a4b2a", "#8a4b2a", "#2b2f3a", "#2b2f3a"][i], 0.5), None, (x, y, 0.035), (0, 0, r), n=16)
    for y in (2.2, 6.0, 9.8): box((0.34, 0.34, 0.05), mat("#fff3d6", emit=5), None, (0, y, CH - 0.03), bev=0.02); lamp("AREA", (0, y, CH - 0.08), 38, "#ffe8cc", 0.7, (0, y, 0))
    lamp("AREA", (0, CL - 0.3, 1.8), 95, "#ffdca3", 1.9, (0, 5, 0.6)); lamp("AREA", (0, -0.1, 2.4), 26, "#cfe2ff", 1.4, (0, 3, 0.9)); box((CW, CL, 0.04), mat("#fff4dc", 0.95), None, (0, CL / 2, CH + 0.02)); NOW[0] = None


LW, LD, LH = 1.7, 1.6, 2.5
class Lift:  # the lift stands at y -LD-0.25 .. -0.25; its doors are at y = -0.2
    def __init__(s, font=None):
        NOW[0] = "lift"; st, st2, wood = mat("#c9ced2", 0.42, metal=0.35, coat=0.2), mat("#7e868f", 0.35, metal=0.9), mat("#7a2f22", 0.35, coat=0.5, tint="#5b1f18", scale=5); y1 = -0.27; y0 = y1 - LD; yc = (y0 + y1) / 2; g = mat("#e0b04a", 0.25, metal=1)
        box((LW, LD, 0.06), mat("#4d6b72", 0.4), None, (0, yc, -0.03)); box((LW, LD, 0.05), mat("#dfe5ea", 0.6), None, (0, yc, LH + 0.02)); box((0.9, 0.7, 0.02), mat("#fff6e4", emit=2.5), None, (0, yc, LH - 0.012)); box((LW, 0.05, LH), st, None, (0, y0 - 0.02, LH / 2)); s.mirror = box((LW * 0.86, 0.012, 1.42), mat("#f4f8fa", 0.03, metal=1, name="glass"), None, (0, y0 + 0.012, 1.62)); tube([(-LW * 0.4, y0 + 0.07, 0.86), (LW * 0.4, y0 + 0.07, 0.86)], [0.018] * 2, g)
        for q in (-1, 1): box((0.05, LD, LH), st, None, (q * (LW / 2 + 0.02), yc, LH / 2)); box((0.02, LD * 0.94, 0.72), wood, None, (q * (LW / 2 - 0.01), yc, 0.40), bev=0.008); tube([(q * (LW / 2 - 0.06), y0 + 0.1, 0.86), (q * (LW / 2 - 0.06), y1 - 0.12, 0.86)], [0.018] * 2, g)
        for q in (-1, 1): box((0.30, 0.06, 2.12), st, None, (q * (LW / 2 - 0.15), y1 + 0.02, 1.06), bev=0.01)
        box((LW, 0.06, 0.37), st, None, (0, y1 + 0.02, 2.31), bev=0.01); lamp("AREA", (0, yc, LH - 0.05), 26, "#fff3df", 0.8, (0, yc, 0)); lamp("POINT", (0, yc + 0.3, 1.7), 7, "#ffe2bd", 0.35); s.inside = Sign(None, (0, y1 - 0.045, LH - 0.19), 0.17, 2); s.inside.o.rotation_euler = (0, 0, 0)
        s.panel = empty(None, (LW / 2 - 0.13, y1 - 0.02, 1.18)); box((0.21, 0.02, 0.70), mat("#5b636c", 0.35, metal=0.9), s.panel, bev=0.01); s.keys = {}
        for k in range(10): x, z = (-0.048, 0.048)[k % 2], -0.24 + 0.115 * (k // 2); r = lathe([(0.036, 0), (0.036, 0.012), (0.03, 0.018)], mat("#e9edf0", 0.3, metal=0.5), s.panel, (x, -0.012, z), (PI / 2, 0, 0), n=20, k=5); m = bpy.data.materials.new("ring"); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (0.1, 0.1, 0.1, 1); p.inputs["Emission Color"].default_value = (*rgb("#ff9a1f"), 1); p.inputs["Emission Strength"].default_value = 0; lathe([(0.044, 0), (0.044, 0.010)], m, s.panel, (x, -0.011, z), (PI / 2, 0, 0), n=20, k=3); word(str(k), 0.042, mat("#1b1d22"), s.panel, (x, -0.033, z), font=font, deep=0.001); s.keys[k] = p.inputs["Emission Strength"]
        NOW[0] = "front"  # the wall around the lift on the floor
        f = mat("#f3dfb4", 0.85); w = CW / 2
        for q in (-1, 1): box((w - 0.58, 0.14, CH), f, None, (q * (w + 0.58) / 2, -0.12, CH / 2)); box((0.09, 0.18, 2.2), st2, None, (q * 0.60, -0.10, 1.1), bev=0.012)
        box((1.158, 0.14, CH - 2.15), f, None, (0, -0.12, 2.15 + (CH - 2.15) / 2)); box((1.29, 0.18, 0.09), st2, None, (0, -0.10, 2.19), bev=0.012); s.outside = Sign(None, (0, -0.02, 2.48), 0.20, 2); s.outside.o.rotation_euler = (0, 0, PI); NOW[0] = "doors"
        s.leaf = [box((0.57, 0.035, 2.14), st, None, (q * 0.285, -0.19, 1.07), bev=0.006) for q in (-1, 1)]; NOW[0] = None
    def doors(s, k):  # 0 = shut, 1 = open
        for q, o in zip((-1, 1), s.leaf): o.location.x = q * (0.285 + 0.55 * k)
    def floor(s, n): s.inside.set(n); s.outside.set(n)
    def light(s, k, v=6): s.keys[k].default_value = v


def bakery():  # the samoon oven of the family on the ground floor
    NOW[0] = "oven"; brick = bpy.data.materials.new("brick"); brick.use_nodes = True; N, L = brick.node_tree.nodes, brick.node_tree.links; t = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (PI / 2, 0, 0); b = N.new("ShaderNodeTexBrick"); L.new(t.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], b.inputs["Vector"]); b.inputs["Scale"].default_value = 3.6; b.inputs["Color1"].default_value = (*rgb("#cf9563"), 1); b.inputs["Color2"].default_value = (*rgb("#bb7a4b"), 1); b.inputs["Mortar"].default_value = (*rgb("#e9d8b6"), 1); b.inputs["Mortar Size"].default_value = 0.018; L.new(b.outputs[0], N["Principled BSDF"].inputs["Base Color"]); N["Principled BSDF"].inputs["Roughness"].default_value = 0.85; b.inputs["Bias"].default_value = -0.2
    tiles(-3, 3, -3.5, 2); r, zc, w, h = 0.62, 1.12, 5.2, 3.0; vs, fs, n = [], [], 40  # a wall with a round mouth
    for i in range(n): a = 2 * PI * i / n; c, d = math.cos(a), math.sin(a); k = min(w / 2 / max(1e-6, abs(c)), (h - zc if d > 0 else zc) / max(1e-6, abs(d))); vs += [(r * c, 0, zc + r * max(d, -0.55)), (c * k, 0, zc + d * k), (r * c, 0.7, zc + r * max(d, -0.55))]
    for i in range(n): j = (i + 1) % n; fs += [(i * 3, j * 3, j * 3 + 1, i * 3 + 1), (i * 3 + 2, j * 3 + 2, j * 3, i * 3)]
    mesh(vs, fs, brick, None, (0, 1.2, 0), smooth=False); tube([(1.08 * r * math.cos(a), 1.18, zc + 1.08 * r * math.sin(a)) for a in [mix(-0.55, PI + 0.55, k / 16) for k in range(17)]], [0.07] * 17, mat("#8c4a24", 0.8), None, 4); ball((0.60, 0.3, 0.55), mat("#ff8a2a", emit=5), None, (0, 1.85, zc - 0.05)); lamp("POINT", (0, 1.35, zc), 26, "#ff9a45", 0.3); box((1.7, 0.5, 0.09), mat("#e9d9b8", 0.6), None, (0, 1.02, zc - 0.42), bev=0.02)
    tab = mat("#9a5b2e", 0.5, tint="#7d4522", scale=4)
    for q in (-1, 1):
        box((1.15, 0.72, 0.08), tab, None, (q * 1.55, 0.30, 0.84), bev=0.02); [box((0.08, 0.08, 0.82), tab, None, (q * 1.55 + a * 0.5, 0.30 + c * 0.28, 0.41), bev=0.01) for a in (-1, 1) for c in (-1, 1)]; rnd = random.Random(q)
        for k in range(26): bread(None, (q * 1.55 + rnd.uniform(-0.45, 0.45), 0.30 + rnd.uniform(-0.25, 0.25), 0.91 + 0.045 * (k // 9)), (rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), rnd.uniform(0, 3)), 1.05)
    lamp("AREA", (-1.6, -2.6, 2.9), 90, "#ffdca8", 1.2, (0, 0, 0.9)); lamp("AREA", (2.2, -2.0, 2.4), 36, "#ffb36b", 1.2, (0, 0, 0.9)); NOW[0] = None


def bag(png=None, par=None, loc=(0, 0, 0), n=16):  # a cloth bag full of samoon. Gives the bag and its breads
    e = empty(par, loc); m = mat("#f3ead6", 0.95, bump=0.35, scale=70); pro = [(0.02, 0.0), (0.14, 0.01), (0.18, 0.06), (0.185, 0.18), (0.165, 0.30), (0.155, 0.36), (0.175, 0.40)]; lathe(pro, m, e, sy=0.80, cap=False).modifiers.new("s", "SOLIDIFY").thickness = 0.008; rnd = random.Random(5); r = lambda z: float(np.interp(z, [b for _, b in pro], [a for a, _ in pro]))
    if png: sheet(lambda u, v: ((u - 0.5) * 0.235, -0.80 * math.sqrt(max(0, r(0.105 + v * 0.155) ** 2 - ((u - 0.5) * 0.235) ** 2)) - 0.0065, 0.105 + v * 0.155), 13, 7, picture(png), e)
    e_, top = [], 0.33
    for k in range(n): a = k * 2.4; q = 0.02 + 0.07 * ((k % 8) / 8); e_.append(bread(e, (q * math.cos(a), q * 0.7 * math.sin(a), top + 0.035 * (k // 6) + 0.02 * rnd.random()), (rnd.uniform(-0.5, 0.5), -PI / 2 + rnd.uniform(-0.45, 0.45), rnd.uniform(-1.2, 1.2)), 0.95))
    return e, e_
