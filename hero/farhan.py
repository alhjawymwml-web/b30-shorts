# Farhan in 3D: python f.py calm|angry OUT.png WIDTH SAMPLES
import bpy, sys, math, random
from mathutils import Vector, Euler
mode, OUT, WID, SAM = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); ANG = mode == "angry"
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; C = bpy.context; random.seed(4)
def mat(n, col, rough=.6, sss=0, bump=0, scale=80, spec=.4, coat=0, tint=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec; b.inputs["Coat Weight"].default_value = coat
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (1, .35, .2); b.inputs["Subsurface Scale"].default_value = .06
    if bump or tint:
        c = t.nodes.new("ShaderNodeTexCoord"); z = t.nodes.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = scale; z.inputs["Detail"].default_value = 6; t.links.new(c.outputs["Object"], z.inputs["Vector"])
        if bump: u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .02; t.links.new(z.outputs["Fac"], u.inputs["Height"]); t.links.new(u.outputs["Normal"], b.inputs["Normal"])
        if tint: r = t.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (*tint, 1); r.color_ramp.elements[1].color = (*col, 1); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .62; z2 = t.nodes.new("ShaderNodeTexNoise"); z2.inputs["Scale"].default_value = 3; t.links.new(c.outputs["Object"], z2.inputs["Vector"]); t.links.new(z2.outputs["Fac"], r.inputs["Fac"]); t.links.new(r.outputs["Color"], b.inputs["Base Color"])
    return m
SKIN = mat("skin", (.58, .17, .08) if ANG else (.46, .22, .115), .48, .25, .25, 60, tint=(.58, .08, .045) if ANG else (.40, .15, .075))
CLOTH = mat("cloth", (.30, .27, .21), .9, 0, .35, 220); CAP = mat("cap", (.86, .84, .78), .95, 0, .6, 130); HAIR = mat("hair", (.10, .095, .09), .55); GREY = mat("grey", (.42, .40, .38), .6); WHITE = mat("w", (.9, .88, .84), .12, .1, coat=1); IRIS = mat("i", (.10, .04, .015), .15, coat=1); BLK = mat("b", (.004, .004, .004), .1, coat=1); MOUTH = mat("m", (.16, .015, .015), .4); TONG = mat("t", (.55, .09, .08), .35, .3); TEETH = mat("te", (.82, .74, .52), .25, .1); GOLD = mat("g", (.9, .55, .12), .2); LEA = mat("l", (.20, .08, .035), .5, 0, .3)
def ob(o, m, smooth=True):
    o.data.materials.clear(); o.data.materials.append(m)
    if smooth and o.type == "MESH":
        for p in o.data.polygons: p.use_smooth = True
    return o
def ball(p, r, m=None, rot=(0, 0, 0), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=p, rotation=rot); o = C.object; o.scale = r if isinstance(r, tuple) else (r, r, r); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return ob(o, m or SKIN)
def tube(pts, rad, m, cap=True):
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1; cu.bevel_resolution = 8; cu.resolution_u = 14; cu.use_fill_caps = cap; s = cu.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for q, p, r in zip(s.bezier_points, pts, rad): q.co = p; q.radius = r; q.handle_left_type = q.handle_right_type = "AUTO"
    o = bpy.data.objects.new("tube", cu); sc.collection.objects.link(o); o.data.materials.append(m); return o
def mesh(o): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); C.view_layer.objects.active = o; bpy.ops.object.convert(target="MESH"); return C.object
def blend(os, vox, m, it=8):
    bpy.ops.object.select_all(action="DESELECT")
    for o in os: o.select_set(True)
    C.view_layer.objects.active = os[0]; bpy.ops.object.join(); o = C.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    a = o.modifiers.new("r", "REMESH"); a.mode = "VOXEL"; a.voxel_size = vox; a.use_smooth_shade = True; b = o.modifiers.new("s", "SMOOTH"); b.factor = .6; b.iterations = it; return mesh(o)
def cut(o, k, f="DIFFERENCE"):
    a = o.modifiers.new("b", "BOOLEAN"); a.object = k; a.operation = f; a.solver = "EXACT"; mesh(o); bpy.data.objects.remove(k)
# ---- head, centre (0,0,2.0), looks to -Y
Z = 2.0; op = 1 if ANG else .35
hd = [ball((0, 0, Z + .10), (.60, .60, .62)), ball((0, -.06, Z - .28), (.60, .54, .42)), ball((0, -.13, Z - .55 - .08 * op), (.40, .38, .24)), ball((0, .02, Z - .62), (.52, .44, .22))]
for q in (-1, 1): hd += [ball((q * .33, -.38, Z - .20), (.21, .18, .19)), ball((q * .20, -.50, Z + .19), (.21, .09, .07), SKIN, (0, 0, q * -.25))]
nose = [ball((0, -.70, Z - .10), (.185, .19, .155)), ball((0, -.56, Z + .06), (.09, .14, .22))] + [ball((q * .135, -.61, Z - .13), (.10, .11, .085)) for q in (-1, 1)]
ears = [ball((q * .62, .04, Z - .03), (.075, .13, .19), SKIN, (0, 0, q * .45)) for q in (-1, 1)] + [ball((q * .60, .02, Z - .19), (.07, .08, .08)) for q in (-1, 1)]
head = blend(hd + nose + ears, .017, SKIN, 14)
for q in (-1, 1): cut(head, ball((q * .225, -.60, Z + .075), (.145, .16, .135)))
mw, mh = (.27, .185) if ANG else (.235, .055)
sm = [(X, y, Z - .47 + abs(X) ** 1.7 * 1.5) for X, y in ((-.25, -.50), (-.13, -.56), (0, -.58), (.13, -.56), (.25, -.50))]
if ANG: cut(head, ball((0, -.56, Z - .43), (mw, .30, mh)))
else:
    for y in (0, -.05, -.10): cut(head, mesh(tube([(a, b + y, c) for a, b, c in sm], [.02, .058, .068, .058, .02], SKIN)))
ob(head, SKIN)
if ANG: ball((0, -.42, Z - .43), (mw * 1.08, .24, mh * 1.1), MOUTH)
else: tube([(a * 1.03, b + .055, c) for a, b, c in sm], [.03, .07, .08, .07, .03], MOUTH)
if ANG: ball((0, -.52, Z - .54), (.16, .16, .075), TONG)
for k, X in enumerate((-.165, -.10, .035, .10, .165)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(X, -.645 + abs(X) * .5, Z - .43 + mh * .74 - .035 - abs(X) * .16 if ANG else Z - .447 + abs(X) ** 1.7 * 1.5)); o = C.object; o.scale = (.058, .035, .085 if ANG else .062); a = o.modifiers.new("b", "BEVEL"); a.width = .014; a.segments = 4; ob(o, GOLD if k == 3 else TEETH)
if ANG:
    for X in (-.09, -.03, .09):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(X, -.63 + abs(X) * .5, Z - .43 - mh * .74)); o = C.object; o.scale = (.05, .03, .07); a = o.modifiers.new("b", "BEVEL"); a.width = .012; a.segments = 4; ob(o, TEETH)
for q in (-1, 1):  # eyes with lids
    e = Vector((q * .225, -.475, Z + .075)); r = .158; ball(e, r, WHITE); look = Vector((0 if ANG else .28, -1, .02 if ANG else .10)).normalized(); ir = .055 if ANG else .072
    ball(e + look * (r - .012), ir, IRIS); ball(e + look * (r + ir * .48), ir * .60, BLK)
    for up in (1, -1):
        l = ball(e, r * 1.09, SKIN, seg=40); h = (.050 if ANG else .015) if up == 1 else (.105 if ANG else .06)
        bpy.ops.mesh.primitive_cube_add(size=1, location=e + Vector((0, 0, -up * (.5 - h)))); k = C.object; k.rotation_euler = (0, (q * .42 if ANG else -q * .10) * (1 if up == 1 else -.15), 0); cut(l, k); ob(l, SKIN)
C.view_layer.update()
from mathutils.bvhtree import BVHTree
bv = BVHTree.FromObject(head, C.evaluated_depsgraph_get())
def hairs(pts, m, th):
    cu = bpy.data.curves.new("h", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = th; cu.bevel_resolution = 1; cu.resolution_u = 3
    for a, b, c in pts:
        s = cu.splines.new("NURBS"); s.points.add(2); s.order_u = 3; s.use_endpoint_u = True
        for p, v, r in zip(s.points, (a, b, c), (1, .8, .15)): p.co = (*v, 1); p.radius = r
    o = bpy.data.objects.new("h", cu); sc.collection.objects.link(o); cu.materials.append(m)
def on(p, d=Vector((0, 1, 0))): h = bv.ray_cast(p, d); return h[0], h[1]
br, br2 = [], []
for q in (-1, 1):
    for i in range(620):
        u = random.random(); X = q * (.035 + .36 * u); zz = Z + (.245 + (.16 * u - .06 if ANG else .06 * math.sin(u * 3) + .035)) + random.gauss(0, .024) * (1.25 - u * .5); p, n = on(Vector((X, -2, zz)))
        if not p: continue
        d = Vector((q * (.35 + u * .6), -.15, .75 - u * .75 + random.gauss(0, .2))).normalized(); L = random.uniform(.07, .13); (br if random.random() > .25 else br2).append((p - n * .005, p + n * .035 + d * L * .5, p + n * .03 + d * L))
hairs(br, HAIR, .0065); hairs(br2, GREY, .0065)
mu = [[], []]; st = [[], []]
for i in range(800):  # moustache under the nose only, short like a brush
    X = random.uniform(-.20, .20); p, n = on(Vector((X, -2, Z - .285 - abs(X) * .16 + random.uniform(-.035, .035))))
    if p: d = Vector((X * 1.6, -.2, -1)).normalized(); L = random.uniform(.05, .085); mu[random.random() > .45].append((p, p + n * .03 + d * L * .4, p + n * .022 + d * L))
hairs(mu[0], HAIR, .006); hairs(mu[1], GREY, .006)
for i in range(7000):  # three days without a razor
    a = random.uniform(-1.75, 1.75); p, n = on(Vector((math.sin(a) * 2, -math.cos(a) * 2, Z - random.uniform(.22, .84))), Vector((-math.sin(a), math.cos(a), 0)))
    if p and not (abs(p.x) < mw + .02 and abs(p.z - (Z - .43)) < mh + (.03 if ANG else .06)) and p.z < Z - .24 - .14 * max(0, 1 - abs(p.x) / .42): st[random.random() > .5].append((p, p + n * .005, p + n * .007 + Vector((0, 0, -.007))))
hairs(st[0], HAIR, .0026); hairs(st[1], GREY, .0026)
sd = [[], []]
for i in range(1500):
    q = random.choice((-1, 1)); a = random.uniform(1.15, 2.9) * q; p, n = on(Vector((math.sin(a) * 2, -math.cos(a) * 2, Z + random.uniform(-.12, .30))), Vector((-math.sin(a), math.cos(a), 0)))
    if p and n.dot(Vector((math.sin(a), -math.cos(a), 0))) > .4: d = Vector((math.sin(a) * .5, .5, -.7)); sd[random.random() > .4].append((p, p + n * .03 + d * .03, p + n * .035 + d * .09))
hairs(sd[0], HAIR, .006); hairs(sd[1], GREY, .006)
# ---- cap: jumps up when he is angry
def lathe(pro, m, wav=0, n=96, loc=(0, 0, 0), sy=1):
    vs, fs = [], []
    for j, (r, z) in enumerate(pro):
        for i in range(n): a = 2 * math.pi * i / n; w = 1 + wav * (j / len(pro)) * (math.sin(a * 9 + j * .35) * .6 + math.sin(a * 5 + 1) * .4); vs.append((r * w * math.cos(a), r * w * math.sin(a) * sy, z))
    for j in range(len(pro) - 1):
        for i in range(n): fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    me = bpy.data.meshes.new("l"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("l", me); sc.collection.objects.link(o); o.location = loc; a = o.modifiers.new("s", "SOLIDIFY"); a.thickness = .02; b = o.modifiers.new("u", "SUBSURF"); b.levels = b.render_levels = 2; return ob(o, m)
cp = lathe([(.615, .0), (.625, .03), (.62, .10), (.60, .21), (.54, .30), (.38, .37), (.18, .395), (.01, .40)], CAP); cp.location = (0, .03, Z + .36 + (.36 if ANG else 0)); cp.rotation_euler = (.12, .32, 0) if ANG else (-.05, .10, 0)
for k in range(3): rr = lathe([(.629, .035 + k * .04), (.638, .045 + k * .04), (.629, .055 + k * .04)], GREY); rr.parent = cp
# ---- body
tube([(0, .02, 1.05), (0, 0, 1.5)], [.24, .23], SKIN)
bd = lathe([(.20, 1.36), (.27, 1.35), (.42, 1.29), (.53, 1.16), (.60, .98), (.68, .76), (.72, .52), (.70, .25), (.68, -.1), (.70, -.5), (.73, -.78)], CLOTH, .05, sy=.88); bd.location = (0, .04, 0)
C.view_layer.update(); bb = BVHTree.FromObject(bd, C.evaluated_depsgraph_get())
co = lathe([(.262, 1.31), (.275, 1.36), (.268, 1.42), (.25, 1.43)], CLOTH); co.location = (0, .03, 0)
pl = []
for k in range(12):
    zz = 1.28 - k * .06; h = bb.ray_cast(Vector((0, -3, zz)), Vector((0, 1, 0)))
    if h[0]: pl.append(h[0] + Vector((0, -.012, 0)))
    if h[0] and k % 3 == 1: ball(h[0] + Vector((0, -.045, 0)), (.024, .012, .024), WHITE, seg=24)
tube(pl, [.035] * len(pl), CLOTH)
def arm(q, el, ha, fist, rot):
    sh = Vector((q * .43, .02, 1.10)); el, ha = Vector(el), Vector(ha); tube([sh, el, ha], [.175, .165, .15], CLOTH); d = (ha - el).normalized(); tube([ha - d * .05, ha + d * .11], [.082, .078], SKIN); w = ha + d * .20; e = Euler(rot).to_quaternion()
    if fist: ps = [ball(w, (.125, .115, .125))] + [mesh(tube([w + e @ Vector((X, -.085, .075)), w + e @ Vector((X, -.155, .02)), w + e @ Vector((X, -.10, -.05))], [.036, .038, .034], SKIN)) for X in (-.085, -.03, .028, .082)] + [mesh(tube([w + e @ Vector((-q * .10, -.02, -.03)), w + e @ Vector((-q * .10, -.12, -.06)), w + e @ Vector((0, -.17, -.05))], [.042, .042, .036], SKIN))]
    else: ps = [ball(w, (.115, .075, .125), rot=rot)] + [mesh(tube([w + e @ Vector((X, 0, .06)), w + e @ Vector((X * 1.25, -.02, .17)), w + e @ Vector((X * 1.4, -.05, L))], [.036, .034, .028], SKIN)) for X, L in ((-.082, .23), (-.028, .27), (.028, .265), (.08, .22))] + [mesh(tube([w + e @ Vector((-q * .07, 0, -.03)), w + e @ Vector((-q * .16, -.03, .03)), w + e @ Vector((-q * .20, -.05, .10))], [.044, .038, .032], SKIN))]
    blend(ps, .011, SKIN, 5)
if ANG: arm(-1, (-.93, -.12, .90), (-.98, -.32, 1.36), True, (.3, 0, .3)); arm(1, (.93, -.12, .90), (.98, -.32, 1.36), True, (.3, 0, -.3))
else: arm(-1, (-.84, .02, .68), (-.60, -.52, .52), False, (1.2, 0, .9)); arm(1, (.90, -.10, .78), (.88, -.48, 1.08), False, (.25, 0, -.35))
# ---- the lane: brick wall, blue door, floor
br_ = bpy.data.materials.new("brick"); br_.use_nodes = True; t = br_.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .95; c = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (math.pi / 2, 0, 0); k = t.nodes.new("ShaderNodeTexBrick"); k.inputs["Color1"].default_value = (.62, .42, .22, 1); k.inputs["Color2"].default_value = (.50, .31, .15, 1); k.inputs["Mortar"].default_value = (.36, .27, .18, 1); k.inputs["Scale"].default_value = 2.4; k.inputs["Mortar Size"].default_value = .014; u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .5; u.invert = True
t.links.new(c.outputs["Object"], mp.inputs["Vector"]); t.links.new(mp.outputs["Vector"], k.inputs["Vector"]); t.links.new(k.outputs["Color"], b.inputs["Base Color"]); t.links.new(k.outputs["Fac"], u.inputs["Height"]); t.links.new(u.outputs["Normal"], b.inputs["Normal"])
def box(p, s, m, bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p); o = C.object; o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); ob(o, m, False)
    if bev: a = o.modifiers.new("b", "BEVEL"); a.width = bev; a.segments = 3
    return o
box((0, 2.6, 2), (14, .2, 9), br_); box((0, 0, -.85), (14, 14, .1), mat("fl", (.36, .30, .24), .95, 0, .5, 9)); DOOR = mat("door", (.03, .22, .33), .45, 0, .2, 20, tint=(.05, .14, .18)); box((1.75, 2.45, 1.15), (1.7, .12, 4.0), DOOR, .02)
for X in (1.35, 2.15):
    for zz in (.2, 1.3, 2.4): box((X, 2.36, zz), (.62, .06, .9), DOOR, .03)
box((-1.9, 2.42, 2.35), (1.3, .1, 1.3), mat("win", (.9, .62, .25), .3), .02)
for k_ in range(5): box((-2.4 + k_ * .25, 2.34, 2.35), (.035, .04, 1.3), BLK)
def light(p, e, size, col, tgt=(0, 0, 1.7)):
    l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new("l", l); o.location = p; o.rotation_euler = (Vector(tgt) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
light((-2.6, -3.4, 4.2), 330, 1.6, (1, .87, .70)); light((3.2, -3.0, 2.2), 90, 2.5, (.65, .8, 1)); light((1.8, 1.7, 4.0), 230, .9, (1, .72, .42)); light((-3, .5, 5), 200, 2, (1, .85, .65), (0, 2.6, 1.6))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, .9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .28
cam = bpy.data.cameras.new("c"); cam.lens = 58; co_ = bpy.data.objects.new("c", cam); sc.collection.objects.link(co_); co_.location = (-.55, -5.9, 1.9); co_.rotation_euler = (Vector((0, 0, 1.42)) - co_.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = co_; cam.dof.use_dof = True; cam.dof.focus_distance = 5.4; cam.dof.aperture_fstop = 1.6
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAM; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.resolution_x = WID; sc.render.resolution_y = WID * 4 // 3; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -.45
sc.render.image_settings.file_format = "PNG"; sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
