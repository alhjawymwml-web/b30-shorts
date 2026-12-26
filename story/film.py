"""Pictures of story 2 ("the seventh floor") in Blender, seen through the eyes of the hero:
python film.py T.json NOTE.png OUTDIR FIRST LAST STEP WIDTH SAMPLES   (pictures of the whole film, 24 a second; needs pip bpy==5.2.6, Python 3.13)"""
import bpy, sys, math, json, time, addon_utils
from mathutils import Vector
tj, notepng, out = sys.argv[1:4]; A, B, ST, W, SMP = map(int, sys.argv[4:9]); FPS = 24
tm = json.load(open(tj))
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("cycles"); sc = bpy.context.scene
SETS = {"hall": [], "home": [], "lift": []}; now = [None]

def keep(o):
    if now[0]: SETS[now[0]].append(o)
    return o
def mat(n, c, rough=.6, tex=None, bump=0, emit=0, metal=0, dark=.42, lite=1.35):
    m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*c, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    if emit: p.inputs["Emission Color"].default_value = (*c, 1); p.inputs["Emission Strength"].default_value = emit
    if tex:
        co = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = tex; nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3; nz.inputs["Detail"].default_value = 7; nz.inputs["Distortion"].default_value = .8
        r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[1].position = .32, .7; e[0].color = (*[x * dark for x in c], 1); e[1].color = (*[min(1, x * lite) for x in c], 1)
        L.new(co.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs["Vector"]); L.new(nz.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs["Base Color"])
        if bump: bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = bump; bu.inputs["Distance"].default_value = .01; L.new(nz.outputs[0], bu.inputs["Height"]); L.new(bu.outputs[0], p.inputs["Normal"])
    return m
def glow(m): return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
def box(x, y, z, w, d, h, m, bev=0, par=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (w, d, h); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if bev: q = o.modifiers.new("b", "BEVEL"); q.width = bev; q.segments = 3
    if par: o.parent = par
    return keep(o)
def cyl(x, y, z, r, d, m, rot=(math.pi / 2, 0, 0), par=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=(x, y, z), rotation=rot, vertices=40); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    q = o.modifiers.new("e", "EDGE_SPLIT")
    if par: o.parent = par
    return keep(o)
def word(s, x, y, z, size, m, back=False, par=None):  # upright text that looks to -y (or to +y with back)
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size; c.align_x = c.align_y = "CENTER"; c.extrude = .001; o = bpy.data.objects.new("t", c); o.location = (x, y, z); o.rotation_euler = (math.pi / 2, 0, math.pi if back else 0); c.materials.append(m); sc.collection.objects.link(o)
    if par: o.parent = par
    return keep(o)
def lamp(t, loc, e, c, size=.3, look=None, sy=None):
    l = bpy.data.lights.new("l", t); l.energy = e; l.color = c; o = bpy.data.objects.new("l", l); o.location = loc; sc.collection.objects.link(o)
    if look: o.rotation_euler = (Vector(look) - Vector(loc) if t != "SUN" else Vector(look)).to_track_quat("-Z", "Y").to_euler()
    if t == "AREA": l.size = size; l.shape = "RECTANGLE"; l.size_y = sy or size
    elif t == "SUN": l.angle = .012
    else: l.shadow_soft_size = size
    return keep(o)
def empty(n): o = bpy.data.objects.new(n, None); sc.collection.objects.link(o); return o

wood = mat("door", (.20, .075, .032), .38, (9, 9, .7), .35); frame = mat("frame", (.085, .035, .02), .4, (9, 9, .7), .3); planks = mat("planks", (.13, .06, .032), .22, (6, .6, 6), .15)
blue = mat("blue", (.10, .15, .17), .85, (2, 2, 2), .2); cream = mat("cream", (.42, .33, .23), .85, (2, 2, 2), .1, dark=.8, lite=1.15); low = mat("low", (.055, .05, .055), .5, (2, 2, 8), .1); green = mat("green", (.20, .27, .22), .8, (1.5, 1.5, 1.5), .15, dark=.6, lite=1.15); green2 = mat("green2", (.045, .085, .065), .45, (3, 3, 3), .05, dark=.7, lite=1.2)
tile = mat("tile", (.20, .20, .185), .16, (1.4, 1.4, 1.4), .03, dark=.7, lite=1.2); tile2 = mat("tile2", (.06, .065, .06), .16, (1.4, 1.4, 1.4), .03, dark=.7, lite=1.2)
brass = mat("brass", (.75, .48, .16), .22, metal=1); steel = mat("steel", (.42, .43, .45), .32, (1, 1, 40), .03, metal=1, dark=.85, lite=1.1); steel2 = mat("steel2", (.20, .21, .23), .38, metal=1); black = mat("black", (.004, .004, .005), .5); ceil = mat("ceil", (.12, .12, .12), .9); cloth = mat("cloth", (.02, .02, .025), .95, (8, 8, 8), .4)
warm = mat("warm", (1, .62, .28), .5, emit=26); led = mat("led", (1, .012, .004), .5, emit=2.2); tube = mat("tube", (.80, 1, .86), .5, emit=7); white = mat("white", (.92, .96, 1), .5, emit=1.1); wine = mat("wine", (.17, .05, .045), .35, (7, 7, .7), .15); lit = mat("lit", (1, .30, .06), .5, emit=5); num = mat("num", (.9, .9, .9), .5, emit=.5)

LY = -6.6  # the lift end of the corridor; the door of the flat is at y = 0
for nm, wl, w2 in (("hall", green, green2), ("home", cream, low)):
    now[0] = nm
    if nm == "hall":
        for i in range(6):
            for j in range(17): box(-1 + .4 * i, -.2 - .4 * j, -.02, .394, .394, .04, tile if (i + j) % 2 else tile2, .003)
        box(-1.25, LY / 2, 1.5, .1, -LY, 3, wl)
    else:
        for k in range(12): box(-1.1 + k * .2, LY / 2, -.02, .196, -LY, .04, planks, .003)
        for y0, y1, z0, z1 in ((LY, -2.9, 0, 3), (-1.9, 0, 0, 3), (-2.9, -1.9, 0, 1.0), (-2.9, -1.9, 2.3, 3)): box(-1.25, (y0 + y1) / 2, (z0 + z1) / 2, .1, y1 - y0, z1 - z0, wl)
        box(-1.2, -2.4, 1.65, .05, .05, 1.3, frame); box(-1.2, -2.4, 1.65, .05, 1, .05, frame)
        box(1.17, -1.35, 1.95, .04, .6, .08, frame, .01)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(1.06, -1.35, 1.42), segments=40, ring_count=24); c = keep(bpy.context.object); c.scale = (.11, .22, .52); c.data.materials.append(cloth); bpy.ops.object.shade_smooth()
        tx = bpy.data.textures.new("n", "CLOUDS"); tx.noise_scale = .35; q = c.modifiers.new("d", "DISPLACE"); q.texture = tx; q.strength = .35
        box(0, LY, 1.5, 2.6, .1, 3, wl)
    box(1.25, LY / 2, 1.5, .1, -LY, 3, wl); box(0, LY / 2, 3.03, 2.6, -LY, .06, ceil); box(0, LY / 2, -.08, 2.8, -LY, .06, black)
    for s in (-1, 1):
        box(s * 1.19, LY / 2, .45, .03, -LY, .9, w2); box(s * 1.17, LY / 2, .92, .05, -LY, .05, frame if nm == "home" else green2, .01)
        box(s * .93, .05, 1.5, .8, .1, 3, wl)
    box(0, .051, 2.62, 1.16, .1, .8, wl)
DW, DH, GAP = 1.06, 2.2, .035; now[0] = None
for s in (-1, 1): box(s * (DW / 2 + .06), -.03, DH / 2 + .02, .14, .12, DH + .1, frame, .015)
box(0, -.03, DH + .09, DW + .3, .13, .15, frame, .015)
door = empty("door"); lever = empty("lever"); lever.parent = door; lever.location = (.40, -.075, 1.05)
def d(x, y, z, w, dd, h, m, bev=0): return box(x, y, z, w, dd, h, m, bev, door)
d(0, .02, GAP + DH / 2, DW - .012, .05, DH - GAP, wood, .004)
for x in (-.245, .245):
    for z, h in ((.62, .72), (1.55, .80)): d(x, -.012, z, .40, .03, h, wood, .014); d(x, -.03, z, .30, .03, h - .1, wood, .02)
d(.40, -.030, 1.01, .055, .014, .24, brass, .006); cyl(.40, -.045, 1.05, .017, .06, brass, par=door); box(-.055, 0, 0, .135, .02, .024, brass, .009, lever); cyl(0, 0, 0, .019, .03, brass, par=lever)
eye = cyl(0, -.012, 1.62, .016, .01, warm, par=door)
bpy.ops.mesh.primitive_torus_add(major_radius=.02, minor_radius=.006, location=(0, -.014, 1.62), rotation=(math.pi / 2, 0, 0)); k = bpy.context.object; k.data.materials.append(brass); k.parent = door
box(0, -.75, .006, .95, .55, .012, cloth, .005)
now[0] = "home"; bolt = box(.40, -.05, 1.30, .15, .035, .035, brass, .008); box(.36, -.030, 1.30, .11, .02, .085, steel2, .006); box(.505, -.075, 1.30, .05, .05, .085, steel2, .006); box(.375, -.075, 1.315, .022, .035, .05, brass, .006, None).parent = None; knob = SETS["home"][-1]
# the paper on the door
now[0] = "hall"; img = bpy.data.images.load(notepng); pm = bpy.data.materials.new("note"); pm.use_nodes = True; N = pm.node_tree.nodes; t = N.new("ShaderNodeTexImage"); t.image = img; pm.node_tree.links.new(t.outputs[0], N["Principled BSDF"].inputs["Base Color"]); N["Principled BSDF"].inputs["Roughness"].default_value = .9
bpy.ops.mesh.primitive_grid_add(x_subdivisions=24, y_subdivisions=24, size=1, location=(0, -.058, 1.36), rotation=(math.pi / 2, math.radians(-3), 0)); note = keep(bpy.context.object); note.scale = (.36, .30, 1); note.data.materials.append(pm); bpy.ops.object.shade_smooth()
for v in note.data.vertices: v.co.z += .035 * max(0, -v.co.y - .1) ** 1.5 * (1 + v.co.x) + .004 * math.sin(v.co.x * 9)
box(0, -.062, 1.50, .10, .003, .035, mat("tape", (.55, .50, .32), .35), 0)
# lights of the hall and the lift end
tubes = []
for y in (-1.3, -3.6, -5.6): box(0, y, 2.985, .16, 1.0, .03, tube); tubes.append(lamp("AREA", (0, y, 2.95), 17, (.72, 1, .80), .16, (0, y, 0), 1.0))
for s in (-1, 1): box(s * .9, LY - .06, 1.5, .8, .12, 3, green); box(s * .54, LY + .01, 1.08, .08, .06, 2.2, steel, .006)
box(0, LY - .06, 2.62, 1.0, .12, .84, green); box(0, LY + .01, 2.2, 1.16, .06, .10, steel, .006); box(0, LY + .03, 2.47, .44, .05, .28, black, .012); outer7 = word("7", 0, LY + .06, 2.47, .27, led, True)
box(.78, LY + .012, 1.1, .09, .02, .20, steel, .006); cyl(.78, LY + .025, 1.12, .022, .012, lit)
# the lift; its doors slide away to both sides
now[0] = "lift"; y0, y1, CW = LY - .16, LY - 1.75, .86
box(0, (y0 + y1) / 2, -.02, 1.8, 1.7, .04, tile2); box(0, (y0 + y1) / 2, 2.55, 1.8, 1.7, .05, steel2); box(0, y1, 1.25, 1.8, .06, 2.6, wine); box(0, y1 + .04, 1.25, .02, .02, 2.4, brass); cyl(0, y1 + .09, .95, .018, 1.5, brass, (0, math.pi / 2, 0))
for s in (-1, 1):
    box(s * (CW + .03), (y0 + y1) / 2, 1.25, .06, 1.7, 2.6, steel); box(s * (.52 + .18), y0 - .02, 1.25, .36, .06, 2.6, steel); cyl(s * (CW - .06), (y0 + y1) / 2, .95, .018, 1.4, brass)
box(0, y0 - .02, 2.36, 1.06, .06, .5, steel); box(0, y0 - .058, 2.36, .42, .03, .24, black, .01)
inner = {n: word(n, 0, y0 - .078, 2.36, .23, led) for n in ("5", "6", "7")}
box(.70, y0 - .062, 1.36, .25, .03, .86, steel2, .012); box(.70, y0 - .080, 1.68, .15, .012, .13, black, .006); small = {n: word(n, .70, y0 - .090, 1.68, .125, led) for n in ("5", "6", "7")}
ring5 = None
for k in range(6):
    X, Z = .645 + .11 * (k % 2), 1.10 + .145 * (k // 2); cyl(X, y0 - .083, Z, .040, .02, steel); m5 = mat("ring%d" % k, (.05, .05, .05), .4, emit=.001); m5.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, .16, .02, 1); q = cyl(X, y0 - .080, Z, .048, .012, m5); word(str(k + 1), X, y0 - .096, Z, .05, black)
    if k == 4: ring5 = glow(m5)
box(0, (y0 + y1) / 2 - .1, 2.52, .55, .55, .02, white); cab = lamp("AREA", (0, (y0 + y1) / 2, 2.49), 15, (.86, .94, 1), .9, (0, (y0 + y1) / 2, 0))
now[0] = None; leaf = [box(s * .265, LY - .10, 1.08, .53, .03, 2.16, steel, .004) for s in (-1, 1)]
# light in the home; the bright landing and two legs behind the door
now[0] = "home"; hl = lamp("AREA", (0, -1.9, 2.95), 30, (1, .66, .36), .6, (0, -1.0, 0)); lamp("SUN", (0, 0, 5), 12, (.45, .62, 1), look=(.62, .62, -1)); fill = lamp("AREA", (0, -4.6, 2.9), 45, (.30, .46, 1), 1.6, (0, 0, 1)); top = lamp("AREA", (0, -1.4, 2.95), 8, (1, .58, .30), .5, (0, 0, 1.2))
now[0] = None; box(0, .9, -.02, 3, 1.7, .04, mat("out", (.5, .4, .3), .5)); out_l = lamp("AREA", (0, 1.3, .10), 60, (1, .60, .26), .16, (0, 0, .10), .16); legs = [box(x, .20, .2, .125, .22, .4, black) for x in (-.13, .13)]

wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"].inputs; bg[0].default_value = (.012, .02, .05, 1)
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36; cam.clip_start = .02; cam.dof.use_dof = True; cam.dof.aperture_fstop = 3.2
r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = W, W * 16 // 9; r.use_persistent_data = True; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 95
y = sc.cycles; y.samples = SMP; y.use_adaptive_sampling = True; y.adaptive_threshold = .05; y.use_denoising = True; y.denoiser = "OPENIMAGEDENOISE"; y.max_bounces = 5; y.diffuse_bounces = 3; y.glossy_bounces = 3; y.sample_clamp_indirect = 4; y.caustics_reflective = y.caustics_refractive = False; y.seed = 1
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
S = math.sin; ez = lambda t: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, t))); mix = lambda a, b, t: a + (b - a) * t
def look(p, at, lens, roll=0, foc=None):
    co.location = p; co.rotation_euler = (Vector(at) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); co.rotation_euler.rotate_axis("Z", roll); cam.lens = lens; cam.dof.focus_distance = foc or (Vector(at) - Vector(p)).length
def digit(n):
    for q in (inner, small):
        for a, o in q.items(): o.hide_render = a != n
def flick(T): return .25 if S(T * 31) * S(T * 7.3 + 1) > .62 else 1

def shot(n, T, s):
    if n == "stay": n, T, s = "back", T + 2.0, {"len": 6, "end": 2, "mark": 0}  # again: he pressed 5 and the screen says 7
    elif n == "paper":
        c = s["end"] + .3
        if T < c: n, T, s = "note", T + 2.2, {"len": c + 2.4, "end": 1}
        else: n, T, s = "end", T - c, {"len": s["len"] - c, "end": 0}
    L, e, m = s["len"], s["end"], s.get("mark", 0); u = T / L
    home, inlift = n in ("home", "knock", "end"), n in ("lift", "open", "back", "peep", "seven")
    for k, v in (("hall", not home), ("home", home), ("lift", inlift)):
        for o in SETS[k]: o.hide_render = not v
    digit("7"); op = 0; hall = 1; ring5.default_value = 0; door.location = (0, 0, 0); door.rotation_euler = (0, 0, 0); lever.rotation_euler = (0, 0, 0); note.hide_render = home
    legs[0].location.x, legs[1].location.x = -.13, .13; legs[0].hide_render = legs[1].hide_render = not (n in ("knock", "end")); eg = 14; sc.view_settings.exposure = .5
    bob = lambda k, a: (a * S(T * k / 2), 0, a * abs(S(T * k / 2)))
    if n == "lift":  # 5, 6 ... 7: the number that must not be there
        digit("5" if T < m * .45 else "6" if T < m else "7"); z = ez((T - m + .5) / .9); sh = .006 * math.exp(-max(0, T - m) * 6) * S(T * 80) * (T > m)
        look((.05 * S(T * .8), y0 - 1.32 + .30 * z, 1.62 + sh), (mix(.24, .02, z), y0, mix(1.80, 2.22, z)), mix(19, 25, z), .01 * S(T))
    elif n == "open":
        op = ez((T - .25) / 1.1); g = ez((T - .9) / (L - .9)); hall = flick(T); b = bob(7, .012 * g); look((b[0], y0 - 1.25 + .95 * g, 1.60 + b[2]), (0, 0, 1.45), 23, .008 * S(T * 1.3))
    elif n == "walk":
        op = 1; g = T / L; b = bob(11.4, .02); hall = flick(T + 3); look((.12 * (1 - g) + b[0], mix(-4.9, -1.75, g), 1.58 + b[2]), (0, 0, 1.42 - .05 * g), 27, .01 * S(T * 2))
    elif n == "note": look((.03 + .015 * S(T * .9), mix(-.98, -.66, ez(u)), 1.31), (0, -.05, 1.29), 30, -.03 + .01 * S(T * .7)); hall = .8
    elif n == "handle":
        a = max(0, S((T - m) * 6.5)) if 0 < T - m < .97 else 0; a2 = ez((T - e - .2) / .35) * (1 - .15 * abs(S(T * 30))); q = max(a, a2); lever.rotation_euler = (0, -.62 * q, 0); door.location = (0, .003 * S(T * 60) * q, 0)
        look((.14, -.62 + .10 * u, 1.17), (.33, -.04, 1.07), 30, .03, .60); hall = .55 + .45 * flick(T * 1.7); sc.view_settings.exposure = 1.1
    elif n == "back":
        op = 1 - ez((T - .5) / 1.3); hall = flick(T * 2); g = ez((T - .35) / .9); sh = (1 - ez(T / 1.2)) * .03; ring5.default_value = 5 if T > m else 0
        look((.26 * g + sh * S(T * 13), y0 - mix(1.35, .74, g), 1.50 + sh * S(T * 26)), (mix(0, .66, g), y0, mix(1.4, 1.36, g)), mix(22, 24, g), .012 * S(T * 2))
    elif n == "home":
        hl.data.energy, fill.data.energy, top.data.energy = 17, 8, 4; g = ez(T / 1.2); f = ez((T - m - .12) / .25); bolt.location.x = .40 + .06 * f; knob.location.x = .375 + .06 * f; eg = 5
        look((.16 + .06 * g, mix(-2.1, -1.15, g), 1.55), (mix(.05, .30, g), 0, mix(1.35, 1.24, g)), 27, .015 * S(T * 1.7)); door.rotation_euler = (0, 0, 0)
    elif n in ("knock", "end"):
        hl.data.energy, fill.data.energy, top.data.energy = 0, 45, 8; bolt.location.x = .46; knob.location.x = .435; eg = 26; sc.view_settings.exposure = 1.0
        if n == "knock":
            hit = max([math.exp(-(T - e - .15 - q) * 9) if T >= e + .15 + q else 0 for q in (0, .32, .64)]); door.location = (0, -.022 * hit * abs(math.cos(T * 60)), 0); door.rotation_euler = (0, 0, .009 * hit * S(T * 85))
            look((.06 + .010 * hit * S(T * 90), mix(-3.9, -3.2, u), 1.45 + .008 * hit * S(T * 70)), (0, 0, 1.12), 27, .01 * S(T) + .006 * hit * S(T * 77))
        else:
            pk = ez((T - .35) / .12); eg = 26 * (1 - pk) + .1 * pk; q = ez((T - 2.2) / .5) * (1 - .12 * abs(S(T * 26))); hit = max([math.exp(-(T - .45 - k) * 9) if T >= .45 + k else 0 for k in (0, .32, .64)]); door.location = (0, -.022 * hit * abs(math.cos(T * 60)), 0); door.rotation_euler = (0, 0, .009 * hit * S(T * 85)); lever.rotation_euler = (0, -.62 * q, 0); sf = ez((T - 1.5) / .5); legs[0].location.x += .10 * sf; legs[1].location.x += .10 * sf
            look((.04, mix(-1.55, -3.0, ez(T / (L - .8))), mix(1.55, 1.42, u)), (0, 0, mix(1.45, 1.10, ez(T / (L - .8)))), 27, .012 * S(T * .9))
    elif n in ("peep", "seven"):  # through the peephole: the lift stands open, and its number is 7
        op = 1; hall = flick(T * 1.3 + (4 if n == "seven" else 0)); g = ez(T / .9) if n == "seven" else 0
        look((0, -.20, 1.62), (.03 * S(T * 1.1) * (1 - g), LY, mix(1.45 if n == "peep" else 1.45, 2.42, g)), mix(20, 74, g), 0); cam.dof.focus_distance = 6; door.location = (0, 1, 0)
    for k, o in enumerate(tubes): o.data.energy = 17 * (hall if k != 1 else 1 - .3 * (1 - hall))
    glow(tube).default_value = 7 * hall; glow(warm).default_value = eg; out_l.hide_render = n not in ("knock", "end", "home")
    for i, s0 in enumerate((-1, 1)): leaf[i].location.x = s0 * (.265 + .53 * op); leaf[i].hide_render = home
    if n in ("lift", "open", "back"): cam.dof.aperture_fstop = 5.6
    else: cam.dof.aperture_fstop = 2.8 if n != "note" else 5.6

if __name__ == "__main__":
    F = [int(q) for q in sys.argv[9].split(",")] if len(sys.argv) > 9 else range(A, B, ST)
    for f in F:
        t = f / FPS; k = max(i for i, s in enumerate(tm["scenes"]) if s["t"] <= t + 1e-6); s = tm["scenes"][k]; q = time.time(); shot(s["name"], t - s["t"], s)
        r.filepath = f"{out}/{f:05d}.jpg"; bpy.ops.render.render(write_still=True); print("FRAME", f, s["name"], round(time.time() - q, 1), flush=True)
