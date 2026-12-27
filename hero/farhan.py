# Farhan in 3D. EP=f01: minister of electricity, EP=f02: he changes dollars (needs bill.png and board-NNN.png next to name.png, see plate.js), EP=f03: he sells one tomato like gold (bill.png, board-1.png), EP=f04: a course in keeping calm with a drawn guest (board-120 ... board-0.png, smile.png): python hero/farhan.py s/t.json s/name.png OUTDIR PART PARTS WIDTH SAMPLES [frame,frame]   (needs bpy==5.2.6)
import bpy, sys, math, random, json, os
from mathutils import Vector, Euler
from mathutils.bvhtree import BVHTree
tm, PLATE, OUT, PART, PARTS, WID, SAM = json.load(open(sys.argv[1])), os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]), *map(int, sys.argv[4:8]); FPS = 24; TOM = os.environ.get("EP") == "f03"; COURSE = os.environ.get("EP") == "f04"; EX = TOM or COURSE or os.environ.get("EP") == "f02"; N = int(tm["total"] * FPS); REAL = bool(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.environ.get("EP", "f01") + ".json"))).get("real")); ER = .132 if REAL else .158; K = ER / .158; HM = 3 if REAL else 1; HT = .42 if REAL else 1  # "real": 1 in the json: closer to a real man (skin, fine hair, smaller eyes, folds in the cloth)
FR = [int(v) for v in sys.argv[8].split(",")] if len(sys.argv) > 8 else list(range(N * PART // PARTS, N * (PART + 1) // PARTS))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; C = bpy.context
def mat(n, col, rough=.6, sss=0, bump=0, scale=80, spec=.4, coat=0, tint=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec; b.inputs["Coat Weight"].default_value = coat
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (1, .35, .2); b.inputs["Subsurface Scale"].default_value = .06
    if bump or tint:
        c = t.nodes.new("ShaderNodeTexCoord"); z = t.nodes.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = scale; z.inputs["Detail"].default_value = 6; t.links.new(c.outputs["Object"], z.inputs["Vector"])
        if bump: u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .02; t.links.new(z.outputs["Fac"], u.inputs["Height"]); t.links.new(u.outputs["Normal"], b.inputs["Normal"])
        if tint: r = t.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (*tint, 1); r.color_ramp.elements[1].color = (*col, 1); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .62; z2 = t.nodes.new("ShaderNodeTexNoise"); z2.inputs["Scale"].default_value = 3; t.links.new(c.outputs["Object"], z2.inputs["Vector"]); t.links.new(z2.outputs["Fac"], r.inputs["Fac"]); t.links.new(r.outputs["Color"], b.inputs["Base Color"])
    return m
SKIN = mat("skin", (.46, .22, .115), .48, .25, .25, 60, tint=(.40, .15, .075)); LID = SKIN
def real_skin(m):  # red nose and cheeks, dark under the eyes, pores, lines on the forehead and beside the eyes; coordinates of the head
    t = m.node_tree; b = t.nodes["Principled BSDF"]; L = t.links.new; c = t.nodes.new("ShaderNodeTexCoord"); src = b.inputs["Base Color"].links[0].from_socket; nn = lambda k, **a: [n := t.nodes.new(k), [setattr(n, x, y) for x, y in a.items()]][0]
    def spot(p, r0, r1, col, amt, src):
        d = nn("ShaderNodeVectorMath", operation="DISTANCE"); L(c.outputs["Object"], d.inputs[0]); d.inputs[1].default_value = p; q = nn("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); L(d.outputs["Value"], q.inputs["Value"]); q.inputs["From Min"].default_value = r0; q.inputs["From Max"].default_value = r1; q.inputs["To Min"].default_value = amt; q.inputs["To Max"].default_value = 0
        x = nn("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); L(q.outputs["Result"], x.inputs["Factor"]); L(src, x.inputs[6]); x.inputs[7].default_value = (*col, 1); return x.outputs[2]
    src = spot((0, -.80, 1.88), .06, .24, (1.0, .56, .50), .75, src)
    for q in (-1, 1): src = spot((q * .36, -.52, 1.80), .05, .26, (1.0, .66, .58), .6, src); src = spot((q * .225, -.60, 1.96), .06, .17, (.66, .50, .50), .7, src); src = spot((q * .62, .04, 1.95), .05, .22, (1, .62, .55), .6, src)
    v = nn("ShaderNodeTexNoise"); v.inputs["Scale"].default_value = 26; v.inputs["Detail"].default_value = 8; L(c.outputs["Object"], v.inputs["Vector"]); a = nn("ShaderNodeValToRGB"); a.color_ramp.elements[0].position = .36; a.color_ramp.elements[1].position = .60; a.color_ramp.elements[0].color = (.72, .62, .58, 1); a.color_ramp.elements[1].color = (1.06, 1.03, 1, 1); L(v.outputs["Fac"], a.inputs["Fac"]); x = nn("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); x.inputs["Factor"].default_value = .75; L(src, x.inputs[6]); L(a.outputs["Color"], x.inputs[7]); L(x.outputs[2], b.inputs["Base Color"])
    ro = nn("ShaderNodeMapRange"); L(v.outputs["Fac"], ro.inputs["Value"]); ro.inputs["To Min"].default_value = .36; ro.inputs["To Max"].default_value = .62; L(ro.outputs["Result"], b.inputs["Roughness"])
    po = nn("ShaderNodeTexVoronoi"); po.inputs["Scale"].default_value = 75; L(c.outputs["Object"], po.inputs["Vector"]); b1 = nn("ShaderNodeBump"); b1.inputs["Strength"].default_value = .34; b1.inputs["Distance"].default_value = .010; L(po.outputs["Distance"], b1.inputs["Height"])
    mp = nn("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.2, 2.2, 17); L(c.outputs["Object"], mp.inputs["Vector"]); w = nn("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = 1.7; w.inputs["Detail"].default_value = 3; L(mp.outputs["Vector"], w.inputs["Vector"]); b2 = nn("ShaderNodeBump"); zz = nn("ShaderNodeSeparateXYZ"); L(c.outputs["Object"], zz.inputs[0]); zm = nn("ShaderNodeMapRange"); L(zz.outputs["Z"], zm.inputs["Value"]); zm.inputs["From Min"].default_value = 2.12; zm.inputs["From Max"].default_value = 2.32; zm.inputs["To Min"].default_value = .13; zm.inputs["To Max"].default_value = .46; L(zm.outputs["Result"], b2.inputs["Strength"]); b2.inputs["Distance"].default_value = .045; L(w.outputs["Fac"], b2.inputs["Height"]); L(b1.outputs["Normal"], b2.inputs["Normal"]); L(b2.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Subsurface Weight"].default_value = .32; b.inputs["Subsurface Scale"].default_value = .045; b.inputs["Specular IOR Level"].default_value = .45
if REAL: real_skin(SKIN)
CLOTH = mat("cloth", (.52, .50, .44) if EX else (.36, .33, .27), .9, 0, .35, 220); JACK = mat("jacket", (.018, .024, .055), .75, 0, .3, 260); TIE = mat("tie", (.42, .012, .015), .45); CAP = mat("cap", (.86, .84, .78), .95, 0, .6, 130); HAIR = mat("hair", (.10, .095, .09), .55); GREY = mat("grey", (.42, .40, .38), .6); WHITE = mat("w", (.9, .88, .84), .12, .1, coat=1); IRIS = mat("i", (.10, .04, .015), .15, coat=1); BLK = mat("b", (.004, .004, .004), .1, coat=1); MOUTH = mat("m", (.16, .015, .015), .4); TONG = mat("t", (.55, .09, .08), .35, .3); TEETH = mat("te", (.82, .74, .52), .25, .1); GOLD = mat("g", (.9, .55, .12), .2)
WOOD = mat("wood", (.20, .075, .028), .35, 0, .15, 12, tint=(.11, .035, .014), coat=.4); WALL = mat("wall", (.10, .21, .27), .9, 0, .28, 14, tint=(.085, .175, .225)) if REAL else mat("wall", (.10, .21, .27), .9, 0, .2, 30); MET = mat("met", (.05, .05, .055), .35); SHIRT = mat("shirt", (.75, .75, .72), .85); PUFF = mat("puff", (.9, .9, .9), 1)
def glow(n, col, st): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = st; b.inputs["Base Color"].default_value = (*col, 1); return m
if REAL:  # an iris with rays and a dark ring, a white that is not white, cloth with folds
    t = IRIS.node_tree; b = t.nodes["Principled BSDF"]; c = t.nodes.new("ShaderNodeTexCoord"); x_ = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(c.outputs["Object"], x_.inputs[0]); at = t.nodes.new("ShaderNodeMath"); at.operation = "ARCTAN2"; t.links.new(x_.outputs["X"], at.inputs[0]); t.links.new(x_.outputs["Z"], at.inputs[1]); nz = t.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = "1D"; nz.inputs["Scale"].default_value = 9; nz.inputs["Detail"].default_value = 5; t.links.new(at.outputs[0], nz.inputs["W"]); rr_ = t.nodes.new("ShaderNodeValToRGB"); rr_.color_ramp.elements[0].color = (.035, .012, .004, 1); rr_.color_ramp.elements[1].color = (.30, .12, .035, 1); rr_.color_ramp.elements[0].position = .32; rr_.color_ramp.elements[1].position = .68; t.links.new(nz.outputs["Fac"], rr_.inputs["Fac"]); t.links.new(rr_.outputs["Color"], b.inputs["Base Color"])
    t = WHITE.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.80, .74, .66, 1); b.inputs["Roughness"].default_value = .08
FOLD = bpy.data.textures.new("fold", "CLOUDS"); FOLD.noise_scale = .22; FOLD.noise_depth = 2
def folds(o, k):  # soft creases of worn cloth
    if REAL: a = o.modifiers.new("f", "DISPLACE"); a.texture = FOLD; a.strength = k; a.mid_level = .5; a.texture_coords = "GLOBAL"
    return o
BULB = glow("bulb", (1, .72, .32), 0); ARC = glow("arc", (.25, .55, 1), 14)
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
def hairs(pts, m, th):
    cu = bpy.data.curves.new("h", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = th * HT; cu.bevel_resolution = 1; cu.resolution_u = 3
    for a, b, c in pts:
        s = cu.splines.new("NURBS"); s.points.add(2); s.order_u = 3; s.use_endpoint_u = True
        for p, v, r in zip(s.points, (a, b, c), (1, .8, .15)): p.co = (*v, 1); p.radius = r
    o = bpy.data.objects.new("h", cu); sc.collection.objects.link(o); cu.materials.append(m)
def on(p, d=Vector((0, 1, 0))): h = bv.ray_cast(p, d); return h[0], h[1]
def lathe(pro, m, wav=0, n=96, loc=(0, 0, 0), sy=1):
    vs, fs = [], []
    for j, (r, z) in enumerate(pro):
        for i in range(n): a = 2 * math.pi * i / n; w = 1 + wav * (j / len(pro)) * (math.sin(a * 9 + j * .35) * .6 + math.sin(a * 5 + 1) * .4); vs.append((r * w * math.cos(a), r * w * math.sin(a) * sy, z))
    for j in range(len(pro) - 1):
        for i in range(n): fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    me = bpy.data.meshes.new("l"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("l", me); sc.collection.objects.link(o); o.location = loc; a = o.modifiers.new("s", "SOLIDIFY"); a.thickness = .02; b = o.modifiers.new("u", "SUBSURF"); b.levels = b.render_levels = 2; return ob(o, m)
def box(p, s, m, bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p); o = C.object; o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); ob(o, m, False)
    if bev: a = o.modifiers.new("b", "BEVEL"); a.width = bev; a.segments = 3
    return o
def light(p, e, size, col, tgt=(0, 0, 1.7)):
    l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new("l", l); o.location = p; o.rotation_euler = (Vector(tgt) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
Z = 2.0
BLACK = mat("black", (.012, .010, .009), .32, spec=.5); G_ON = ("ask", "smile", "why", "flip") if COURSE else ()  # scenes in which the guest is on the camera
def ghead(lev):  # the guest, a drawn caricature: hair combed back, brows that always frown, a big moustache, a short beard
    global on, bv; random.seed(7); had = set(sc.objects); f = lev / 3
    hd = [ball((0, .02, Z + .14), (.57, .60, .64)), ball((0, -.08, Z - .30), (.50, .50, .42)), ball((0, -.16, Z - .60 - .07 * f), (.36, .36, .22)), ball((0, .02, Z - .60), (.44, .42, .24))]
    for q in (-1, 1): hd += [ball((q * .31, -.38, Z - .16), (.17, .15, .16)), ball((q * .20, -.52, Z + .20), (.21, .09, .075), SKIN, (0, 0, q * -.25)), ball((q * .105, -.62, Z - .12), (.085, .10, .075)), ball((q * .585, .06, Z - .02), (.06, .11, .17), SKIN, (0, 0, q * .45)), ball((q * .34, -.02, Z - .50), (.17, .28, .20))]
    hd += [ball((0, -.70, Z - .10), (.145, .18, .135)), ball((0, -.57, Z + .07), (.080, .14, .24))]
    hd = blend(hd, .017, SKIN, 14)
    for q in (-1, 1): cut(hd, ball((q * .225, -.60, Z + .075), (.145 * K, .16, .125 * K)))
    mw, mh, mz = .165 + .035 * f, .028 + .105 * f, Z - .455
    cut(hd, ball((0, -.58, mz), (mw, .30, mh))); ball((0, -.33, mz), (mw * 1.10, .20, mh * 1.25), MOUTH); ob(hd, SKIN)
    if f > .3:
        ball((0, -.46, mz - mh * .62), (.12, .13, .045), TONG)
        for X in (-.10, -.05, 0, .05, .10): bpy.ops.mesh.primitive_cube_add(size=1, location=(X, -.575 + abs(X) * .5, mz + mh * .72 - .012 - abs(X) * .15)); o = C.object; o.scale = (.047, .03, .040); a = o.modifiers.new("b", "BEVEL"); a.width = .012; a.segments = 4; ob(o, WHITE)
    for q in (-1, 1):
        e = Vector((q * .225, -.475 - (.158 - ER) * .8, Z + .075)); r = ER
        for up in (1, -1): l = ball(e, r * 1.09, SKIN, seg=40); h = (.034 if up == 1 else .075) * K; bpy.ops.mesh.primitive_cube_add(size=1, location=e + Vector((0, 0, -up * (.5 - h)))); k = C.object; k.rotation_euler = (0, q * .30 * (1 if up == 1 else -.15), 0); cut(l, k); ob(l, SKIN)
    hr = ball((0, .06, Z + .17), (.588, .600, .648), BLACK); k = box((0, -.62, Z - .02), (3, 1.0, 1.02), BLACK); k.rotation_euler = (-.16, 0, 0); cut(hr, k); k = box((0, 0, Z - .62), (3, 3, 1.0), BLACK); cut(hr, k)  # the dark ground under the hair
    C.view_layer.update(); bv = BVHTree.FromObject(hd, C.evaluated_depsgraph_get()); bh = BVHTree.FromObject(hr, C.evaluated_depsgraph_get())
    def on(p, d=Vector((0, 1, 0))): h = bv.ray_cast(p, d); return h[0], h[1]
    br, mu, be, tp = [], [], [], []
    for q in (-1, 1):
        for i in range(1100 * (2 if REAL else 1)):
            u = random.random(); p, n = on(Vector((q * (.03 + .37 * u), -2, Z + .215 + .16 * u - .05 * u * u * 2 + random.gauss(0, .027) * (1.3 - u * .6))))
            if p: d = Vector((q * (.6 + u * .5), -.12, .55 - u * .7 + random.gauss(0, .15))).normalized(); L = random.uniform(.07, .12); br.append((p - n * .005, p + n * .032 + d * L * .5, p + n * .026 + d * L))
    for i in range(2600 * (2 if REAL else 1)):
        X = random.uniform(-.235, .235); p, n = on(Vector((X, -2, Z - .285 - abs(X) * .26 + random.uniform(-.05, .05) * (1.2 - abs(X) * 2))))
        if p: d = Vector((X * 3.2, -.25, -1 + abs(X) * 1.4)).normalized(); L = random.uniform(.055, .095); mu.append((p, p + n * .045 + d * L * .4, p + n * .034 + d * L))
    for i in range(11000):
        a = random.uniform(-1.62, 1.62); p, n = on(Vector((math.sin(a) * 2, -math.cos(a) * 2, Z - random.uniform(.10, .92))), Vector((-math.sin(a), math.cos(a), 0)))
        if not p or (abs(p.x) < mw + .02 and abs(p.z - mz) < mh + .03): continue
        edge = Z - .43 - .16 * max(0, 1 - abs(p.x) / .34) + .42 * max(0, abs(p.x) - .38) / .2
        if p.z < edge and not (abs(p.x) < .20 and p.z > mz - .05): be.append((p, p + n * .006 + Vector((0, 0, -.006)), p + n * .007 + Vector((p.x * .02, 0, -.018))))
    for i in range(9000 * (2 if REAL else 1)):  # combed back, a little wave at the front
        a, b = random.uniform(-math.pi, math.pi), random.uniform(-.1, 1.5); o_ = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); h = bh.ray_cast(o_ * 3, -o_)
        if h[0] is None or h[1].dot(o_) < .3: continue
        p, n = h[0] + hr.location, h[1]; fr = max(0, -p.y) * max(0, p.z - Z - .3); d = (Vector((p.x * .25, 1, .15 - max(0, p.y) * 1.6)) - n * n.dot(Vector((p.x * .25, 1, .15 - max(0, p.y) * 1.6)))).normalized(); L = random.uniform(.17, .28); tp.append((p - n * .01, p + n * (.030 + .10 * fr) + d * L * .45, p + n * (.012 + .03 * fr) + d * L))
    hairs(br, BLACK, .0075); hairs(mu, BLACK, .0070); hairs(be, BLACK, .0030); hairs(tp, BLACK, .0085); return [o for o in sc.objects if o not in had]
def head(A, lev):  # one replaceable head: A = angry, lev = 0..3 how open the mouth is
    global HEAD_BV, on; random.seed(4); had = set(sc.objects); f = lev / 3; op = f * (1 if A else .6); hd = [ball((0, 0, Z + .10), (.575 if REAL else .60, .60, .62)), ball((0, -.06, Z - .28), (.545 if REAL else .60, .54, .42)), ball((0, -.13, Z - .55 - .08 * op), (.40, .38, .24)), ball((0, .02, Z - .62), (.52, .44, .22))]
    for q in (-1, 1): hd += [ball((q * .33, -.38, Z - .20), (.18, .165, .18) if REAL else (.21, .18, .19)), ball((q * .20, -.50, Z + .19), (.21, .09, .07), SKIN, (0, 0, q * -.25)), ball((q * (.120 if REAL else .135), -.61, Z - .13), (.080, .105, .070) if REAL else (.10, .11, .085)), ball((q * .62, .04, Z - .03), (.075, .13, .19), SKIN, (0, 0, q * .45)), ball((q * .60, .02, Z - .19), (.07, .08, .08))]
    hd += [ball((0, -.70, Z - .10), (.148, .18, .128) if REAL else (.185, .19, .155)), ball((0, -.56, Z + .06), (.09, .14, .22))]
    if REAL:
        for k, z in enumerate((.34, .41, .48)): hd.append(mesh(tube([(X, -math.sqrt(max(0, 1 - (X / .60) ** 2 - ((z - .10) / .62) ** 2)) * .60 + .004, Z + z + .012 * math.cos(X * 9 + k)) for X in (-.30, -.15, 0, .15, .30)], [.004, .020, .022, .020, .004], SKIN)))
        for q in (-1, 1): hd.append(mesh(tube([(q * .15, -.66, Z - .17), (q * .27, -.60, Z - .28), (q * .33, -.53, Z - .42), (q * .32, -.46, Z - .55)], [.022, .036, .034, .010], SKIN)))
    head = blend(hd, .0125 if REAL else .017, SKIN, 9 if REAL else 14)
    for q in (-1, 1): cut(head, ball((q * .225, -.60, Z + .075), (.145 * K, .16, .135 * K)))
    mw, mh = (.21 + .06 * f, .045 + .15 * f) if A else (.235, .055)
    g = .045 + .062 * f; sm = [(X, y, Z - .455 - .055 * f + abs(X) ** 1.7 * 1.5) for X, y in ((-.25, -.50), (-.13, -.56), (0, -.58), (.13, -.56), (.25, -.50))]; ra = [.02, g * .85, g, g * .85, .02]
    if A: cut(head, ball((0, -.56, Z - .43), (mw, .30, mh))); ball((0, -.33 if REAL else -.42, Z - .43), (mw * 1.1, .21, mh * 1.2) if REAL else (mw * 1.08, .24, mh * 1.1), MOUTH)
    else:
        for y in (0, -.05, -.10): cut(head, mesh(tube([(a, b + y, c) for a, b, c in sm], ra, SKIN)))
        tube([(a * 1.03, b + .055, c) for a, b, c in sm], [v + .012 for v in ra], MOUTH)
    ob(head, SKIN)
    if f > .5: ball((0, -.52 if A else -.50, Z - .43 - mh * .6 if A else Z - .455 - .055 * f - g * .62), (.15, .15, .06), TONG)
    def tooth(X, z, s, m): bpy.ops.mesh.primitive_cube_add(size=1, location=(X, -.64 + abs(X) * .5, z)); o = C.object; o.scale = s; a = o.modifiers.new("b", "BEVEL"); a.width = .013; a.segments = 4; ob(o, m)
    for k, X in enumerate((-.165, -.10, .035, .10, .165)): tooth(X, Z - .43 + mh * .74 - .035 - abs(X) * .16 if A else Z - .455 - .055 * f + g * .62 + abs(X) ** 1.7 * 1.5, (.058, .035, .085 if A and f > .3 else .05), GOLD if k == 3 else TEETH)
    if A and f > .3:
        for X in (-.09, -.03, .09): tooth(X, Z - .43 - mh * .74, (.05, .03, .06), TEETH)
    for q in (-1, 1):
        e = Vector((q * .225, -.475 - (.158 - ER) * .8, Z + .075)); r = ER
        for up in (1, -1):
            l = ball(e, r * 1.09, SKIN, seg=40); h = ((.050 if A else .015) if up == 1 else (.105 if A else .06)) * K; bpy.ops.mesh.primitive_cube_add(size=1, location=e + Vector((0, 0, -up * (.5 - h)))); k = C.object; k.rotation_euler = (0, (q * .42 if A else -q * .10) * (1 if up == 1 else -.15), 0); cut(l, k); ob(l, SKIN)
    C.view_layer.update(); bv = BVHTree.FromObject(head, C.evaluated_depsgraph_get())
    def on(p, d=Vector((0, 1, 0))): h = bv.ray_cast(p, d); return h[0], h[1]
    br, br2 = [], []
    for q in (-1, 1):
        for i in range(620 * HM):
            u = random.random(); X = q * (.035 + .36 * u); zz = Z + (.245 + (.16 * u - .06 if A else .06 * math.sin(u * 3) + .035)) + random.gauss(0, .024) * (1.25 - u * .5); p, n = on(Vector((X, -2, zz)))
            if not p: continue
            d = Vector((q * (.35 + u * .6), -.15, .75 - u * .75 + random.gauss(0, .2))).normalized(); L = random.uniform(.07, .13); (br if random.random() > .25 else br2).append((p - n * .005, p + n * .035 + d * L * .5, p + n * .03 + d * L))
    hairs(br, HAIR, .0065); hairs(br2, GREY, .0065)
    mu = [[], []]; st = [[], []]
    for i in range(800 * HM):  # moustache under the nose only, short like a brush
        X = random.uniform(-.20, .20); p, n = on(Vector((X, -2, Z - .285 - abs(X) * .16 + random.uniform(-.035, .035))))
        if p: d = Vector((X * 1.6, -.2, -1)).normalized(); L = random.uniform(.05, .085); mu[random.random() > .45].append((p, p + n * .03 + d * L * .4, p + n * .022 + d * L))
    hairs(mu[0], HAIR, .006); hairs(mu[1], GREY, .006)
    for i in range(7000 * (2 if REAL else 1)):  # three days without a razor
        a = random.uniform(-1.75, 1.75); p, n = on(Vector((math.sin(a) * 2, -math.cos(a) * 2, Z - random.uniform(.22, .84))), Vector((-math.sin(a), math.cos(a), 0)))
        if p and not (abs(p.x) < mw + .02 and abs(p.z - (Z - .43)) < mh + (.03 if A else .06)) and p.z < Z - .24 - .14 * max(0, 1 - abs(p.x) / .42): st[random.random() > .5].append((p, p + n * .005, p + n * .007 + Vector((0, 0, -.007))))
    hairs(st[0], HAIR, .0026); hairs(st[1], GREY, .0026)
    sd = [[], []]
    for i in range(1500 * HM):
        q = random.choice((-1, 1)); a = random.uniform(1.15, 2.9) * q; p, n = on(Vector((math.sin(a) * 2, -math.cos(a) * 2, Z + random.uniform(-.12, .30))), Vector((-math.sin(a), math.cos(a), 0)))
        if p and n.dot(Vector((math.sin(a), -math.cos(a), 0))) > .4: d = Vector((math.sin(a) * .5, .5, -.7)); sd[random.random() > .4].append((p, p + n * .03 + d * .03, p + n * .035 + d * .09))
    hairs(sd[0], HAIR, .006); hairs(sd[1], GREY, .006)
    return [o for o in sc.objects if o not in had]
H = bpy.data.objects.new("H", None); H.location = (0, .02, 1.40); sc.collection.objects.link(H); C.view_layer.update()
def child(os):
    for o in os: o.parent = H; o.matrix_parent_inverse = H.matrix_world.inverted()
    return os
said = [tm["mouth"][v] if v < len(tm["mouth"]) else 0 for v in range(N)]
S = tm["scenes"]; sid = lambda t: max(0, max((k for k, s in enumerate(S) if s["t"] <= t + 1e-6), default=0)); ST = {s["name"]: s for s in S}; since = lambda n, t: t - ST[n]["t"]
def state(v):
    t = v / FPS; s = S[sid(t)]; n = s["name"]; T = t - s["t"]; G = n in G_ON; m = said[v] if s["who"] == ("g" if G else "f") else 0; mad = n in ("no", "boom", "again", "sell") or (n == "red") or (n == "angry" and T > .25)
    dark = not EX and ST["calm"]["t"] + ST["calm"]["end"] + .15 <= t < ST["angry"]["t"]; red = {"angry": .25, "no": .45, "red": .75, "boom": 1, "back": .6, "sell": .9 if TOM else .7, "up": .1, "again": 1, "what": .15}.get(n, 0)
    if COURSE and n == "red": red = .25 + .2 * sum(w_["t"] <= t for w_ in tm["words"] if s["t"] <= w_["t"] < s["t"] + s["len"]); mad = red > .3
    lev = min(3, int(m * 3.6)) if n not in ("boom", "again") else (3 if m > .28 else 2 if m > .08 else 1 if T < s["end"] else 0); lev = min(lev, 1) if n == "no" else lev; lev = min(3, int(m * 3.4)) if G else lev; return t, s, n, T, m, ("G" if G else mad), dark, red, lev
heads = {}
for v in FR:
    q = state(v); k = (q[5], q[8])
    if k not in heads: heads[k] = child(ghead(k[1]) if k[0] == "G" else head(*k)); print("HEAD", k, flush=True)
EY = []
for q in (-1, 1): e = Vector((q * .225, -.475 - (.158 - ER) * .8, Z + .075)); w = ball(e, ER, WHITE); i_ = ball(e, .070 * K, IRIS); p_ = ball(e, .040 * K, BLK); lid = ball(e, (.176 * K,) * 3, SKIN); child([w, i_, p_, lid]); EY.append((e, i_, p_, lid, i_.location.copy()))
cp = lathe([(.615, .0), (.625, .03), (.62, .10), (.60, .21), (.54, .30), (.38, .37), (.18, .395), (.01, .40)], CAP); cp.parent = H
for k in range(3): rr = lathe([(.629, .035 + k * .04), (.638, .045 + k * .04), (.629, .055 + k * .04)], GREY); rr.parent = cp
# ---- body: a jacket and a tie on the dishdasha
tube([(0, .02, 1.05), (0, 0, 1.5)], [.24, .23], SKIN)
pro = [(.20, 1.36), (.27, 1.35), (.42, 1.29), (.53, 1.16), (.60, .98), (.68, .76), (.72, .52), (.70, .25), (.68, -.1), (.70, -.5)]
bd = lathe(pro, CLOTH, .03, sy=.88); bd.location = (0, .04, 0); ONLY_F, ONLY_G = [bd, cp, *cp.children], []; folds(bd, .11)
if COURSE: b2 = lathe(pro, SHIRT, .0, sy=.88); b2.location = (0, .04, 0); ONLY_G.append(b2)
vs, fs, jp, n_ = [], [], [(r * 1.055 + .012, z + .012) for r, z in pro[1:]], 72
for a_, (r, z) in enumerate(jp):
    g = .05 + .60 * max(0, z - .33)
    for i in range(n_ + 1): a = -math.pi / 2 + g + (2 * math.pi - 2 * g) * i / n_; vs.append((r * math.cos(a), r * math.sin(a) * .90, z))
for a_ in range(len(jp) - 1): fs += [(a_ * (n_ + 1) + i, a_ * (n_ + 1) + i + 1, (a_ + 1) * (n_ + 1) + i + 1, (a_ + 1) * (n_ + 1) + i) for i in range(n_)]
me = bpy.data.meshes.new("j"); me.from_pydata(vs, [], fs); jk = bpy.data.objects.new("j", me); sc.collection.objects.link(jk); jk.location = (0, .04, 0); a = jk.modifiers.new("s", "SOLIDIFY"); a.thickness = .05; a = jk.modifiers.new("u", "SUBSURF"); a.levels = a.render_levels = 2; ob(jk, JACK)
if EX: jk.hide_render = True
ONLY_G.append(jk)
for q in (0, n_) if not EX or COURSE else (): ONLY_G.append(tube([Vector(vs[a_ * (n_ + 1) + q]) + Vector((0, .02, 0)) for a_ in range(len(jp) - 3)], [.03, .05, .062, .062, .052, .035, .03][: len(jp) - 3], JACK))  # the collar
C.view_layer.update(); bb = BVHTree.FromObject(bd, C.evaluated_depsgraph_get()); pt = lambda z, x_=0: (bb.ray_cast(Vector((x_, -3, z)), Vector((0, 1, 0)))[0] or Vector((x_, -.5, z)))
co = lathe([(.262, 1.31), (.275, 1.36), (.268, 1.42), (.25, 1.43)], SHIRT); co.location = (0, .03, 0)
if REAL:  # the strip with the buttons, a pocket and the pen
    had = set(sc.objects); tube([pt(z) + Vector((0, .012, 0)) for z in (1.27, 1.1, .9, .7, .5)], [.030, .034, .034, .034, .034], CLOTH); PX = pt(.86, .30); o = box(PX + Vector((0, .012, 0)), (.26, .035, .27), CLOTH, .012); o.rotation_euler = (-.10, 0, .42); tube([PX + Vector((.03, -.045, .05)), PX + Vector((.03, -.030, .24))], [.012, .012], JACK); tube([PX + Vector((.045, -.058, .12)), PX + Vector((.045, -.045, .235))], [.005, .005], GOLD); ONLY_F += [o for o in sc.objects if o not in had]
if EX:  # buttons of the dishdasha
    for z in (1.16, 1.02, .88): ball(pt(z) + Vector((0, -.012, 0)), (.022, .014, .022), WHITE, seg=16)
else: ball(pt(1.24) + Vector((0, -.05, .02)), (.075, .05, .06), TIE); ti = tube([pt(z) + Vector((0, -.03, 0)) for z in (1.20, 1.0, .8, .6, .42)], [.045, .062, .078, .092, .02], TIE); ti.data.bevel_resolution = 4
TMP = []
def arm(q, el, ha, fist, rot, cl=CLOTH if EX else JACK, sh=None):
    had = set(sc.objects); sh = Vector(sh) if sh else Vector((q * .44, .02, 1.10)); el, ha = Vector(el), Vector(ha); folds(mesh(tube([sh, el, ha], [.185, .172, .150], cl)) if REAL else tube([sh, el, ha], [.185, .172, .150], cl), .055); d = (ha - el).normalized(); tube([ha - d * (.14 if REAL else .05), ha + d * .035], [.140 if REAL else .125, .128 if REAL else .122], SHIRT); tube([ha - d * .05, ha + d * .11], [.082, .078], SKIN); w = ha + d * .20; e = Euler(rot).to_quaternion()
    if fist: ps = [ball(w, (.125, .115, .125))] + [mesh(tube([w + e @ Vector((X, -.085, .075)), w + e @ Vector((X, -.155, .02)), w + e @ Vector((X, -.10, -.05))], [.036, .038, .034], SKIN)) for X in (-.085, -.03, .028, .082)] + [mesh(tube([w + e @ Vector((-q * .10, -.02, -.03)), w + e @ Vector((-q * .10, -.12, -.06)), w + e @ Vector((0, -.17, -.05))], [.042, .042, .036], SKIN))]
    else: ps = [ball(w, (.115, .075, .125), rot=rot)] + [mesh(tube([w + e @ Vector((X, 0, .06)), w + e @ Vector((X * 1.25, -.02, .17)), w + e @ Vector((X * 1.4, -.05, L))], [.036, .034, .028], SKIN)) for X, L in ((-.082, .23), (-.028, .27), (.028, .265), (.08, .22))] + [mesh(tube([w + e @ Vector((-q * .07, 0, -.03)), w + e @ Vector((-q * .16, -.03, .03)), w + e @ Vector((-q * .20, -.05, .10))], [.044, .038, .032], SKIN))]
    blend(ps, .011, SKIN, 5); return [o for o in sc.objects if o not in had]
DESKL = ((-.84, -.10, .62), (-.52, -.62, .74), False, (1.35, 0, .7)); DESKR = ((.84, -.10, .62), (.52, -.62, .74), False, (1.35, 0, -.7))
POSE = {"desk": (DESKL, DESKR), "calm": (DESKL, ((.92, -.12, .80), (.90, -.50, 1.12), False, (.25, 0, -.35))), "no": (((-.86, -.16, .70), (-.50, -.62, .92), True, (.6, 0, .5)), ((.86, -.16, .70), (.50, -.62, .92), True, (.6, 0, -.5))), "boom": (((-.96, -.12, .92), (-1.0, -.32, 1.40), True, (.3, 0, .3)), ((.96, -.12, .92), (1.0, -.32, 1.40), True, (.3, 0, -.3)))}
POSE["show"] = (DESKL, ((.92, -.30, .82), (.60, -.98, .98), False, (.9, 0, .75)))
PO = {"show": "show", "ask": "desk", "calm": "calm", "dark": "calm", "rest": "calm", "angry": "desk", "no": "no", "red": "no", "boom": "boom", "back": "desk", "up": "calm", "sell": "desk", "again": "boom", "teach": "calm", "smile": "desk", "why": "calm", "what": "desk", "flip": "point"}
POSE["point"] = (DESKL, ((.88, -.24, .80), (.62, -.86, 1.16), False, (.7, 0, .35)))
ease = lambda k: (lambda k: k * k * (3 - 2 * k))(max(0, min(1, k)))
# ---- the room: desk, name plate, microphones, bulb
box((0, 1.9, 2), (12, .2, 9), WALL)
for X in range(-7, 8): box((X * .62, 1.78, 2), (.06, .06, 9), WALL, .02)
box((0, -.98, .10), (3.4, .85, 1.18), WOOD, .03); box((0, -1.02, .71), (3.6, 1.0, .07), WOOD, .025)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -1.545, .50), rotation=(math.pi / 2, 0, 0)); pn = C.object; pn.scale = (1.25, .30, 1); pm = bpy.data.materials.new("pl"); pm.use_nodes = True; im = pm.node_tree.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(PLATE); pm.node_tree.links.new(im.outputs[0], pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"]); ob(pn, pm, False); box((0, -1.50, .50), (1.31, .08, .36), GOLD, .02)
def mic(b, t_, m): tube([b, tuple((a + c) / 2 + (.0, -.03, .05)[i] for i, (a, c) in enumerate(zip(b, t_))), t_], [.018, .018, .018], MET); ball(t_, (.068, .068, .085), m, seg=24); ball(b, (.10, .10, .025), MET, seg=24)
PLT2 = [pn, C.object] if COURSE else []; RED = mat("red", (.6, .03, .02), .8, 0, .8, 300); BLU = mat("blu", (.02, .12, .5), .8, 0, .8, 300)
def pic(f, p, sc_, rot=(math.pi / 2, 0, 0), em=0):  # a picture on a flat piece
    bpy.ops.mesh.primitive_plane_add(size=1, location=p, rotation=rot); o = C.object; o.scale = (*sc_, 1); m = bpy.data.materials.new("pic"); m.use_nodes = True; i = m.node_tree.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(os.path.join(os.path.dirname(PLATE), f), check_existing=True); b = m.node_tree.nodes["Principled BSDF"]; em or m.node_tree.links.new(i.outputs[0], b.inputs["Base Color"])
    if em: b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; b.inputs["Roughness"].default_value = 1; m.node_tree.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = em
    ob(o, m, False); return o, i
if TOM:  # the jeweller of tomatoes: one on a gold foot with red velvet, a ring box, small ones on a tray, gold scales, the board
    TRED = mat("tred", (.70, .018, .008), .16, .12, .04, 14, coat=1, tint=(.62, .05, .01)); LEAF = mat("leaf", (.05, .24, .025), .5, .1, .3, 60); VELV = mat("velv", (.22, .004, .02), .95, 0, .5, 300); GOLD2 = mat("gold2", (1, .66, .22), .22); GOLD2.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1; STAR = glow("star", (1, .93, .7), 26)
    def leaves(p, r, m=None, n=6, drop=.55, th=.018, seed=1):  # the green star of a tomato and its stem; r = how far the leaves reach
        q = random.Random(seed); vs, fs = [], []
        for i in range(n):
            a = 2 * math.pi * i / n + q.uniform(-.12, .12); L = r * q.uniform(.88, 1.1); b0 = len(vs)
            for k in range(7):
                u = k / 6; wd = r * .20 * math.sin(math.pi * min(1, .22 + u * .80)) * (1 if u < 1 else .02); z = -drop * r * u ** 2.2 + .10 * r * math.sin(u * 3) + (.10 * r if u > .95 else 0)
                for e in (-1, 0, 1): vs.append((math.cos(a) * L * u - math.sin(a) * wd * e, math.sin(a) * L * u + math.cos(a) * wd * e, z + (0 if e else .03 * r)))
            for k in range(6):
                for e in (0, 1): c_ = b0 + k * 3 + e; fs.append((c_, c_ + 1, c_ + 4, c_ + 3))
        me = bpy.data.meshes.new("lv"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("lv", me); sc.collection.objects.link(o); o.location = p; a = o.modifiers.new("s", "SOLIDIFY"); a.thickness = th; a = o.modifiers.new("u", "SUBSURF"); a.levels = a.render_levels = 2; ob(o, m or LEAF)
        st = tube([p, tuple(Vector(p) + Vector((.02, 0, r * .30))), tuple(Vector(p) + Vector((.10 * r, 0, r * .55)))], [r * .10, r * .075, r * .095], m or LEAF); return [o, st]
    def tomato(p, r, green=True):  # five soft ribs, a dent on top
        vs, fs, a, b = [], [], 60, 28
        for i in range(b + 1):
            f = math.pi * i / b
            for k in range(a): g = 2 * math.pi * k / a; q = r * (1 + .045 * math.cos(5 * g + .6) * math.sin(f) ** .7); z = .84 * r * math.cos(f) - .20 * r * math.exp(-(f / .42) ** 2); vs.append((q * math.sin(f) * math.cos(g), q * math.sin(f) * math.sin(g), z))
        for i in range(b): fs += [(i * a + k, (i + 1) * a + k, (i + 1) * a + (k + 1) % a, i * a + (k + 1) % a) for k in range(a)]
        me = bpy.data.meshes.new("tom"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("tom", me); sc.collection.objects.link(o); o.location = p; ob(o, TRED); return [o] + (leaves((p[0], p[1], p[2] + .70 * r), r * .72, drop=.40, th=r * .06) if green else [])
    TP = Vector((0, -1.24, 1.115)); lathe([(.20, .0), (.20, .02), (.07, .045), (.045, .09), (.06, .13), (.21, .16), (.235, .175)], GOLD2, loc=(0, -1.24, .75)); ball((0, -1.24, .945), (.205, .205, .052), VELV); BIG = tomato(tuple(TP), .185)
    lathe([(.17, .0), (.17, .02), (.03, .04), (.025, .30), (.028, .52), (.05, .54), (.01, .58)], GOLD2, loc=(1.02, -.98, .75)); tube([(.66, -.98, 1.25), (1.02, -.98, 1.285), (1.38, -.98, 1.19)], [.016, .024, .016], GOLD2)
    for X, z in ((.66, 1.0), (1.38, .94)):
        lathe([(.02, .0), (.12, .012), (.165, .045), (.17, .052)], GOLD2, loc=(X, -.98, z))
        for a_ in range(3): g = 2.1 * a_ + .5; tube([(X, -.98, z + (.25 if X < 1 else .25)), (X + .16 * math.cos(g), -.98 + .16 * math.sin(g), z + .05)], [.005, .005], GOLD2)
    tomato((.66, -.98, 1.085), .062); ball((1.38, -.98, 1.0), (.045, .045, .04), GOLD2, seg=20); ball((1.33, -1.03, .985), (.03, .03, .028), GOLD2, seg=20)
    box((-.98, -1.14, .80), (.50, .34, .10), BLK, .02); box((-.98, -1.14, .845), (.45, .29, .03), VELV, .01); SMALL = [tomato((-1.14 + .16 * i, -1.21 + .14 * k, .905), .058) for i in range(3) for k in range(2)]; box((-.98, -.955, .99), (.50, .03, .36), BLK, .015).rotation_euler = (-.25, 0, 0)
    box((0, 1.70, 3.88), (1.98, .10, .84), MET, .03); BOARD, BIM = pic("board-1.png", (0, 1.64, 3.88), (1.86, .72), em=.9)
    CAL = leaves((0, 0, .415), .60, drop=.62, th=.035, seed=4)
    for o in CAL: o.parent = cp
    SKIN2 = SKIN.copy(); capb = CAP.node_tree.nodes["Principled BSDF"]
    def star(p, k):  # a glint, faces the camera
        if k <= 0: return
        vs, L = [], .30 * k
        for i in range(8): a = math.pi * i / 4 + .3; q = L if i % 4 == 0 else L * .62 if i % 2 == 0 else L * .10; vs.append((q * math.cos(a), 0, q * math.sin(a)))
        me = bpy.data.meshes.new("st"); me.from_pydata([(0, 0, 0)] + vs, [], [(0, i + 1, (i + 1) % 8 + 1) for i in range(8)]); o = bpy.data.objects.new("st", me); sc.collection.objects.link(o); o.location = p; ob(o, STAR, False); o.visible_diffuse = o.visible_glossy = False
elif COURSE:  # the course: days without anger on the board, tea and a yellow ball that smiles; for the guest an armchair and a sign "smile"
    had = set(sc.objects); SKIN2 = SKIN.copy(); [setattr(e_, "color", (*c_, 1)) for e_, c_ in zip([n_ for n_ in SKIN2.node_tree.nodes if n_.type == "VALTORGB"][0].color_ramp.elements, ((.50, .22, .125), (.56, .30, .18)))]
    box((0, 1.70, 3.88), (1.98, .10, .84), MET, .03); BOARD, BIM = pic("board-120.png", (0, 1.64, 3.88), (1.86, .72), em=.9); BIMG = {k: bpy.data.images.load(os.path.join(os.path.dirname(PLATE), f"board-{k}.png")) for k in (120, 90, 60, 30, 0)}
    lathe([(.055, .0), (.05, .05), (.045, .09), (.06, .15), (.066, .17)], mat("tea", (.30, .06, .012), .15, coat=1), loc=(1.12, -1.20, .75)); lathe([(.10, .0), (.115, .015)], WHITE, loc=(1.12, -1.20, .748))
    YEL = mat("yel", (.95, .62, .03), .35, coat=.6); BALLY = [ball((-.93, -1.18, .93), .185, YEL)] + [ball((-.93 + q * .062, -1.348, .985), (.020, .014, .034), BLK, seg=20) for q in (-1, 1)] + [tube([(-1.035, -1.325, .915), (-.98, -1.352, .868), (-.93, -1.358, .855), (-.88, -1.352, .868), (-.825, -1.325, .915)], [.010, .013, .013, .013, .010], BLK)]
    ONLY_F += [o for o in sc.objects if o not in had] + [o for o in PLT2]
    had = set(sc.objects); LEA = mat("lea", (.13, .035, .018), .38, 0, .12, 40, coat=.3); box((0, .62, 1.35), (1.75, .30, 2.15), LEA, .14)
    for X in (-.80, .80): tube([(X, .50, .3), (X, .50, 1.4), (X * .93, .50, 2.36)], [.10, .11, .09], LEA)
    for X in (-.5, 0, .5):
        for z in (1.05, 1.55, 2.05): ball((X, .455, z), (.035, .02, .035), GOLD, seg=16)
    box((0, 1.72, 3.98), (1.28, .06, 1.28), GOLD, .03); pic("smile.png", (0, 1.68, 3.98), (1.18, 1.18)); ONLY_G += [o for o in sc.objects if o not in had]
elif EX:
    GRN = mat("grn", (.10, .30, .14), .8, 0, .2, 200); BAND = mat("band", (.85, .82, .70), .7); rg = random.Random(3)
    def bundle(p, rz=0, rx=0): a = box(p, (.40, .19, .085), GRN, .008); b = box(p, (.075, .196, .091), BAND, .004); c, _ = pic("bill.png", (p[0], p[1], p[2] + .0445), (.39, .18), (0, 0, 0)); os_ = [a, b, c]; piv = Vector(p); R_ = Euler((rx, 0, rz)).to_matrix().to_4x4(); from_ = [o.matrix_world.copy() for o in os_]; C.view_layer.update(); [setattr(o, "matrix_world", __import__("mathutils").Matrix.Translation(piv) @ R_ @ __import__("mathutils").Matrix.Translation(-piv) @ o.matrix_world) for o in os_]; return os_
    for X, y, k in ((-1.18, -.92, 4), (1.15, -.90, 5), (.98, -1.22, 2), (-.98, -1.24, 2)):
        for i in range(k): bundle((X + rg.uniform(-.02, .02), y, .79 + i * .088), rg.uniform(-.12, .12))
    lathe([(.055, .0), (.05, .05), (.045, .09), (.06, .15), (.066, .17)], mat("tea", (.30, .06, .012), .15, coat=1), loc=(.36, -1.28, .75)); lathe([(.10, .0), (.115, .015)], WHITE, loc=(.36, -1.28, .748)); box((-.30, -1.30, .765), (.24, .30, .035), BLK, .01)
    for i in range(12): box((-.375 + .05 * (i % 4), -1.37 + .06 * (i // 4), .787), (.034, .04, .012), BAND, .004)
    box((0, 1.70, 3.88), (1.98, .10, .84), MET, .03); BOARD, BIM = pic("board-150.png", (0, 1.64, 3.88), (1.86, .72), em=.9); BIMG = {}
    def rate(t, s, n, T):
        a, b = {"ask": (150, 150), "calm": (150, 150), "up": (150, 155), "angry": (155, 157), "no": (157, 165), "red": (165, 172), "boom": (172, 200), "sell": (200, 200), "again": (200, 300)}[n]; k = min(1, T / (.35 if n == "up" else max(.3, s["end"]))); return int(a + (b - a) * k)
else: mic((-.24, -1.18, .75), (-.17, -.98, 1.02), MET); mic((.24, -1.18, .75), (.17, -.98, 1.02), BLU)
BP = Vector((-.62, -.15, 3.42)); LAMP = set(sc.objects); tube([BP + Vector((0, 0, .16)), BP + Vector((0, 0, 2))], [.014, .014], MET); ball(BP + Vector((0, 0, .15)), (.06, .06, .09), GOLD, seg=24); ball(BP, (.135, .135, .16), BULB, seg=32); LAMP = set(sc.objects) - LAMP
if TOM: light((.5, -2.6, 2.6), 26, .35, (1, .9, .72), (0, -1.24, 1.1))
light((-2.6, -3.4, 4.2), 300, 1.6, (1, .87, .70)); light((3.2, -3.0, 2.2), 85, 2.5, (.65, .8, 1)); light((1.8, 1.4, 4.0), 230, .9, (1, .72, .42)); light((0, -.2, 5), 150, 2.5, (1, .85, .65), (0, 1.9, 1.6)); KEY = [(o, o.data.energy) for o in sc.objects if o.type == "LIGHT"]
light((2.6, 1.2, 3.2), 0, 1.2, (.35, .5, 1)); MOON = sc.objects[-1]; light(tuple(BP + Vector((0, -.25, -.1))), 0, .25, (1, .7, .35), (0, -.6, 1.9)); BL = sc.objects[-1]; light((-1.2, -5.5, 2.4), 0, .5, (1, 1, 1)); FL = sc.objects[-1]
MOON = [o for o in sc.objects if o.type == "LIGHT" and o.data.color[2] == 1 and o.data.color[0] < .4][0]; BL = [o for o in sc.objects if o.type == "LIGHT" and abs(o.data.size - .25) < 1e-3][0]; FL = [o for o in sc.objects if o.type == "LIGHT" and abs(o.data.size - .5) < 1e-3][0]
if EX:
    for o in LAMP: o.hide_render = True
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; BG = w.node_tree.nodes["Background"]; BG.inputs[0].default_value = (.55, .68, .9, 1)
cam = bpy.data.cameras.new("c"); CO = bpy.data.objects.new("c", cam); sc.collection.objects.link(CO); sc.camera = CO; cam.dof.use_dof = True; cam.dof.aperture_fstop = 2.2
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAM; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.resolution_x = WID; sc.render.resolution_y = WID * 16 // 9; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -.25; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 94
SHOT = {"ask": ((0, 1.95), 6.9, 0), "calm": ((0, 2.02), 6.0, -.15), "dark": ((0, 2.02), 5.8, 0), "rest": ((0, 2.05), 4.6, -.25), "angry": ((0, 2.02), 5.6, 0), "no": ((0, 1.92), 3.7, -.2), "red": ((0, 1.92), 3.4, -.1), "boom": ((0, 2.12), 6.3, -.2), "back": ((0, 2.12), 6.3, 0), "again": ((0, 2.2), 6.2, -.35)}
if EX: SHOT = {"ask": ((0, 2.06), 7.2, 0), "calm": ((0, 2.22), 6.2, -.15), "up": ((0, 2.24), 6.0, 0), "angry": ((0, 2.26), 5.7, 0), "no": ((0, 2.36), 4.8, -.15), "red": ((0, 2.38), 4.65, -.1), "boom": ((0, 2.22), 6.2, -.15), "sell": ((0, 2.18), 6.4, 0), "again": ((0, 2.24), 6.0, -.25)}
if TOM: SHOT |= {"ask": ((0, 1.90), 6.6, -.1), "calm": ((0, 2.02), 5.7, -.15), "show": ((.04, 1.24), 4.3, -.12), "angry": ((0, 2.10), 5.4, 0), "no": ((0, 2.20), 4.4, -.15), "red": ((0, 2.30), 4.6, -.1), "boom": ((0, 2.18), 5.9, -.15), "sell": ((0, 2.18), 5.9, 0), "again": ((0, 2.26), 5.6, -.25)}
if COURSE: SHOT |= {"ask": ((0, 2.24), 6.3, 0), "calm": ((0, 2.06), 7.2, 0), "smile": ((0, 2.06), 4.0, 0), "teach": ((0, 2.24), 6.0, .1), "why": ((0, 2.08), 5.0, .15), "what": ((0, 2.30), 5.5, -.1), "red": ((0, 2.20), 6.0, -.1), "flip": ((0, 2.10), 4.8, 0)}
skin_ramp = [n_ for n_ in SKIN.node_tree.nodes if n_.type == "VALTORGB"][0].color_ramp; base = [((.40, .15, .075), (.60, .05, .03)), ((.46, .22, .115), (.62, .11, .055))]; wb = WHITE.node_tree.nodes["Principled BSDF"]; wb.inputs["Emission Color"].default_value = (.8, .87, 1, 1)
for v in FR:
    t, s, n, T, m, mad, dark, red, lev = state(v); R = random.Random(v); shout = n in ("boom", "again") and T < s["end"]; rage = 1 if shout else 0
    for o in TMP: bpy.data.objects.remove(o)
    TMP = []
    for k, os_ in heads.items():
        for o in os_: o.hide_render = k != (mad, lev)
    j = [0.0, 0.0] if not shout else [R.uniform(-1, 1), R.uniform(-1, 1)]
    look = {"ask": (-.45, .10), "dark": (.5 * math.sin(t * 5), .02), "rest": (-.4, -.04), "angry": (-.45, .05), "up": (-.1, .55) if T > .5 else (-.45, .05), "sell": (-.6, -.12), "show": (.0, -.62), "red": (-.5, .02), "back": (-.6, .5) if T < .9 else (-.4, .05), "calm": (-.25, .10), "ask": (-.10, .05) if COURSE else (-.45, .10), "smile": (0, .03), "why": (.30, .16), "flip": (0, .02), "what": (-.4, .06), "teach": (0, .06)}.get(n, (-.05, .03)); d = Vector((look[0], -1, look[1])).normalized(); ir = (.055 if mad else .072) * K; blink = (t % 2.3) > 2.2 or (n == "red" and 0 < math.sin(t * 38) * (T > .2) and False)
    for e, i_, p_, lid, _ in EY: off_ = e; i_.scale = (ir / .070 / K,) * 3; i_.location = e + d * (ER - .012 * K); p_.location = e + d * (ER + ir * .48); p_.scale = (ir / .070 / K,) * 3; lid.hide_render = not blink
    H.rotation_euler = (m * -.07 + .02 * math.sin(t * 2) + j[0] * .035 + (-.16 if n == "again" else 0) + (.10 if n in ("no", "red") else 0), (.05 * math.sin(t * 1.7) + j[1] * .04 + (.06 if n == "rest" else 0)), -.10 + .10 * math.sin(t * 1.3) + (.18 * math.sin(t * 9) * ease(T * 4) * (1 - ease((T - 1.1) * 4)) if n == "rest" else 0) + (-.12 if n in ("ask", "dark", "angry", "red", "back", "up", "sell") else 0)); H.location = (j[0] * .02, .02, 1.40 + (.012 * math.sin(t * 60) if n == "red" else 0) + (.05 * ease(T * 8) if shout else 0) + m * .012); G = mad == "G"; H.rotation_euler = (m * -.05 + .03, .02 * math.sin(t * 1.3), .04 * math.sin(t * 1.1)) if G else H.rotation_euler
    for o in ONLY_F if COURSE else (): o.hide_render = G
    for o in ONLY_G if COURSE else (): o.hide_render = not G
    H.scale = (1 + .05 * rage, 1 + .05 * rage, 1 + .04 * rage)
    up = 0; ro = (0, 0)
    if n in ("boom", "again"): k = min(1, T / .22); up = (.20 if EX else .62) * (1 - (1 - k) ** 2) + .05 * math.sin(t * 40) * rage; ro = (.25 * k, .30 * k + .05 * math.sin(t * 31)); end = s["end"]; up *= 1 - ease((T - end) * 5); ro = tuple(a * (1 - .6 * ease((T - end) * 5)) for a in ro)
    elif n == "back": up = .07 * abs(math.sin(T * 14)) * math.exp(-T * 5); ro = (.04, .16)
    elif n == "red": up = .025 * abs(math.sin(t * 24))
    cp.location = (0, .01, Z + .36 - 1.40 + up); cp.rotation_euler = (-.05 + ro[0], .06 + ro[1], 0)
    for el, (a, b) in zip(skin_ramp.elements, base if not G else (((.50, .22, .125),) * 2, ((.56, .30, .18),) * 2)): el.color = (*[p + (q - p) * red for p, q in zip(a, b)], 1)
    pn_ = S[max(0, sid(t) - 1)]["name"]; k1 = POSE[PO[n]]; k0 = k1 if (pn_ in G_ON) != G else POSE[PO[pn_]]; u = ease(T / (.16 if n in ("boom", "again") else .32))
    for q, a, b in zip((-1, 1), k0, k1):
        L = lambda x_, y_: tuple(c + (d_ - c) * u for c, d_ in zip(x_, y_)); wv = (0, 0, 0) if not (n == "calm" and q == 1) else (.06 * math.sin(t * 7), 0, .05 * math.sin(t * 7 + 1)); hh = L(a[1], b[1]); TMP += arm(q, L(a[0], b[0]), tuple(c + w_ + j_ for c, w_, j_ in zip(hh, wv, (j[0] * .03, 0, j[1] * .04))), (b if u > .5 else a)[2], L(a[3], b[3]), JACK if G else CLOTH if EX else JACK)
    if TOM:  # his head becomes a tomato at the word "الطماطة"; the customer's hand, at "sell" with his one note; small tomatoes jump
        g = t - ST["red"]["t"] - ST["red"].get("mark", .5); on_ = g >= 0; k = 0 if g < 0 else 1 + 2.7 * (min(1, g / .22) - 1) ** 3 + 1.7 * (min(1, g / .22) - 1) ** 2
        for o in CAL: o.hide_render = not on_; o.scale = (max(.01, k),) * 3
        capb.inputs["Base Color"].default_value = (*[a + (b - a) * ease(g / .18) for a, b in zip((.86, .84, .78), (.55, .022, .010))], 1); capb.inputs["Roughness"].default_value = .95 - .6 * ease(g / .18)
        if on_:
            for el, c_ in zip(skin_ramp.elements, ((.52, .022, .010), (.60, .040, .018))): el.color = (*c_, 1)
        had = set(sc.objects); jj = tm["mouth"][v] if s["who"] == "j" and v < len(tm["mouth"]) else 0
        hop = .30 * abs(math.sin(min(1, T / .5) * math.pi)) if n in ("boom", "again") else 0
        for o in BIG:
            if "z0" not in o: o["z0"] = o.location.z
            o.location.z = o["z0"] + hop
        if s["who"] == "j":
            pay = n == "sell"; bx = Vector((-.70 if pay else -.92, -1.52, 1.10 + .035 * math.sin(t * 7) * (1 + jj))); arm(-1, tuple(bx + Vector((-.55, -.30, -.42))), tuple(bx + Vector((-.14, -.03, -.06))), pay, (0, .5, .8) if pay else (.3, .2, .6), BLU, tuple(bx + Vector((-1.0, -.5, -.9))))
            for o in sc.objects:  # his own colour, not the red one
                if o not in had and o.type in ("MESH", "CURVE") and o.data.materials and o.data.materials[0] == SKIN: o.data.materials[0] = SKIN2
            if pay: pic("bill.png", tuple(bx + Vector((.20, -.04, .24))), (.36, .165), (math.pi / 2 - .15, -.5 + .06 * math.sin(t * 8), .1))
        if n in ("boom", "again"):
            for i in range(14):
                q = random.Random(i); T0 = T - .02 * (i % 5); X, Y = q.uniform(.55, .95) * (1 if i % 2 else -1), q.uniform(-1.1, -.2)
                if T0 > 0 and (z := .95 + q.uniform(2.0, 3.2) * T0 - 1.5 * T0 * T0) > .8: tomato((X * (1 + .3 * T0), Y, z), q.uniform(.05, .085), i % 3 == 0)
        if n in ("ask", "show"): star(tuple(TP + Vector((-.075, -.20, .085))), max(0, 1 - abs(T - .28) / .26)); star(tuple(TP + Vector((.10, -.19, .02))), .6 * max(0, 1 - abs(T - s["end"] - .02) / .22) if n == "show" else 0)
        TMP += [o for o in sc.objects if o not in had]
    elif COURSE:  # the days fall with every word, the guest's hand counts, the yellow ball jumps
        ws = [w_["t"] for w_ in tm["words"] if ST["red"]["t"] <= w_["t"] < ST["boom"]["t"] - .01]; BIM.image = BIMG[0 if t >= ST["boom"]["t"] + .1 else (120, 90, 60, 30)[min(3, sum(w_ <= t for w_ in ws))]]
        hop = .5 * abs(math.sin(min(1, T / .7) * math.pi * 1.5)) * (1 - min(1, T / .7)) if n in ("boom", "again") else 0
        for o in BALLY:
            if "z0" not in o: o["z0"] = o.location.z
            o.location.z = o["z0"] + hop
        if n == "red":
            had = set(sc.objects); jj = tm["mouth"][v]; bx = Vector((-.90, -1.52, 1.12 + .10 * jj + .02 * math.sin(t * 7))); arm(-1, tuple(bx + Vector((-.55, -.30, -.42))), tuple(bx + Vector((-.14, -.03, -.06))), False, (.3, .2, .6), JACK, tuple(bx + Vector((-1.0, -.5, -.9))))
            for o in sc.objects:
                if o not in had and o.type in ("MESH", "CURVE") and o.data.materials and o.data.materials[0] == SKIN: o.data.materials[0] = SKIN2
            TMP += [o for o in sc.objects if o not in had]
    elif EX:  # the rate, the customer's hand (his dollars come out at the word "sell"), notes that fly
        val = rate(t, s, n, T); BIMG.setdefault(val, None); BIMG[val] = BIMG[val] or bpy.data.images.load(os.path.join(os.path.dirname(PLATE), f"board-{val}.png")); BIM.image = BIMG[val]
        jj = tm["mouth"][v] if s["who"] == "j" and v < len(tm["mouth"]) else 0; sold = n == "again" or (n == "sell" and T > s.get("mark", .8) - .15); had = set(sc.objects)
        if s["who"] == "j" or n == "again":
            bx = Vector((-.92, -1.52, 1.05 + .035 * math.sin(t * 7) * (1 + jj))) if not sold else Vector((-.74, -1.50, 1.12 + .05 * abs(math.sin(t * 9)))); arm(-1, tuple(bx + Vector((-.55, -.30, -.42))), tuple(bx + Vector((-.14, -.03, -.06))), sold, (0, .5, .8) if sold else (.3, .2, .6), BLU, tuple(bx + Vector((-1.0, -.5, -.9))))
            if sold:
                for i in range(3): bundle(tuple(bx + Vector((.17 + .02 * i, -.02 + .02 * i, .10 + .085 * i))), -.15 + .12 * i, .9)
        if n in ("boom", "again"):
            for i in range(20):
                q = random.Random(i); T0 = T - .02 * (i % 5); X, Y = q.uniform(.60, .85) * (1 if i % 2 else -1), q.uniform(-1.1, -.1)
                if T0 > 0: z = 1.0 + q.uniform(2.2, 3.4) * T0 - 1.15 * T0 * T0; a = 6 * T0 + i; pic("bill.png", (X * (1 + .25 * T0), Y, z), (.34, .155), (a * q.uniform(.4, 1), a * q.uniform(.3, .8), a))
        TMP += [o for o in sc.objects if o not in had]
    elif s["who"] == "j" or n in ("boom", "again"): # the reporter's hand
        jj = said_j = tm["mouth"][v] if s["who"] == "j" and v < len(tm["mouth"]) else 0; back = .22 if rage else 0; bx = Vector((-1.05 - back, -1.50, .98 + .03 * math.sin(t * 6) * (1 + jj))); had = set(sc.objects); arm(-1, tuple(bx + Vector((-.55, -.30, -.42))), tuple(bx + Vector((-.14, -.03, -.06))), True, (0, .5, .8), BLU, tuple(bx + Vector((-1.0, -.5, -.9)))); tube([tuple(bx + Vector((-.05, 0, -.12))), tuple(bx + Vector((.16, .10, .26)))], [.045, .055], MET); ball(bx + Vector((.19, .115, .33)), (.10, .10, .11), RED, seg=32); TMP += [o for o in sc.objects if o not in had]
    if red >= .7 and n not in ("back", "sell"):
        for q in (-1, 1):
            for k in range(4): z = (t * 1.6 + k / 4) % 1; TMP.append(ball((q * (.72 + z * .55), 0, 1.98 + z * .42 + .05 * math.sin(k * 9 + t * 5)), .03 + .13 * math.sin(z * math.pi) ** .8, PUFF, seg=20))
    if shout and not EX:
        for k in range(3):
            a, b = Vector((R.uniform(-.35, .2), -.25, 2.62)), BP + Vector((R.uniform(-.08, .08), -.05, -.10)); TMP.append(tube([a + (b - a) * (i / 6) + Vector((R.uniform(-.12, .12), R.uniform(-.05, .05), R.uniform(-.08, .08))) * (0 < i < 6) for i in range(7)], [.012] * 7, ARC)); TMP[-1].data.splines[0].type = "POLY"
    pw = .035 if dark else (.55 if n == "angry" and T < .35 and int(T * 24) % 3 == 0 else 1); fk = (1.15 + R.uniform(-.25, .5)) if shout and not EX else 1
    if n == "calm" and not EX and t > ST["calm"]["t"] + ST["calm"]["end"] and not dark: pw = .5 if v % 2 else 1
    for o, e_ in KEY: o.data.energy = 0 if dark else e_ * pw * fk
    MOON.data.energy = 60 if dark else 0; BL.data.energy = 0 if dark or EX else 14 * pw * (5 * fk if shout else 1); BULB.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .02 if dark else (60 * fk if shout else 9 * pw); BG.inputs[1].default_value = .012 if dark else .22 * pw * (1.3 if shout else 1); wb.inputs["Emission Strength"].default_value = .55 if dark else 0
    FL.data.energy = 900 * max(0, 1 - T * 9) + 700 * max(0, 1 - abs(T - .74) * 12) if n == "ask" and not EX else 0
    (cx, cz), D, px = SHOT[n]; D *= 1 - .025 * min(T, 3); sh = .035 if shout else 0; CO.location = (px + R.uniform(-1, 1) * sh, -D, cz + (.05 if n != "again" or EX else -.55) + R.uniform(-1, 1) * sh); CO.rotation_euler = (Vector((cx, 0, cz)) - CO.location).to_track_quat("-Z", "Y").to_euler(); CO.rotation_euler.rotate_axis("Z", .05 * (n == "again") + R.uniform(-1, 1) * sh * .2); cam.lens = 58; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36; cam.dof.focus_distance = D - (1.25 if n == "show" else .55)
    sc.render.filepath = f"{OUT}/{v:05d}.jpg"; bpy.ops.render.render(write_still=True); print("FRAME", v, flush=True)
