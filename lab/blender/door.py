# Blender test: the door scene of the story "do not open the door". python door.py OUT FIRST LAST STEP W SAMPLES
import bpy, sys, math, time
import addon_utils
addon_utils.enable("cycles")
out, a, b, st, W, SMP = sys.argv[1], *map(int, sys.argv[2:7])
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("cycles")
sc = bpy.context.scene; FPS = 30
def mat(n, c, rough=.6, tex=None, bump=.0, emit=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*c, 1); p.inputs["Roughness"].default_value = rough
    if emit: p.inputs["Emission Color"].default_value = (*c, 1); p.inputs["Emission Strength"].default_value = emit
    if tex:
        co = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = tex; nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3; nz.inputs["Detail"].default_value = 7; nz.inputs["Distortion"].default_value = .8
        r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .7
        r.color_ramp.elements[0].color = (*[x * .42 for x in c], 1); r.color_ramp.elements[1].color = (*[min(1, x * 1.35) for x in c], 1)
        L.new(co.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs["Vector"]); L.new(nz.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs["Base Color"])
        if bump: bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = bump; bu.inputs["Distance"].default_value = .01; L.new(nz.outputs[0], bu.inputs["Height"]); L.new(bu.outputs[0], p.inputs["Normal"])
    return m
def box(x, y, z, w, d, h, m, bev=0, par=None):  # centre and size
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (w, d, h); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if bev: q = o.modifiers.new("b", "BEVEL"); q.width = bev; q.segments = 3
    if par: o.parent = par
    return o
wood = mat("door", (.20, .075, .032), .38, (9, 9, .7), .35); frame = mat("frame", (.085, .035, .02), .4, (9, 9, .7), .3)
fl = mat("floor", (.13, .06, .032), .22, (6, .6, 6), .15); wall = mat("wall", (.10, .15, .17), .85, (2, 2, 2), .2); low = mat("low", (.055, .05, .055), .5, (2, 2, 8), .1)
brass = mat("brass", (.75, .48, .16), .22); brass.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
black = mat("black", (.004, .004, .005), .9); ceil = mat("ceil", (.09, .09, .10), .9); cloth = mat("cloth", (.02, .02, .025), .95, (8, 8, 8), .4); warm = mat("warm", (1, .62, .28), .5, emit=26); em = warm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
LEN = 9
for k in range(12): box(-1.2 + .1 + k * .2, -LEN / 2, -.02, .196, LEN, .04, fl, .003)
for s in (-1, 1):
    if s < 0:  # the window of the left wall is a hole for the moon
        for y0, y1, z0, z1 in ((-LEN, -2.9, 0, 3), (-1.9, 0, 0, 3), (-2.9, -1.9, 0, 1.0), (-2.9, -1.9, 2.3, 3)): box(-1.25, (y0 + y1) / 2, (z0 + z1) / 2, .1, y1 - y0, z1 - z0, wall)
        box(-1.2, -2.4, 1.65, .05, .05, 1.3, frame); box(-1.2, -2.4, 1.65, .05, 1, .05, frame)
    else: box(1.25, -LEN / 2, 1.5, .1, LEN, 3, wall)
    box(s * 1.19, -LEN / 2, .45, .03, LEN, .9, low); box(s * 1.17, -LEN / 2, .92, .05, LEN, .05, frame, .01); box(s * 1.17, -LEN / 2, .07, .05, LEN, .14, frame, .01)
    for k in range(9): box(s * 1.17, -.5 - k, .5, .02, .62, .5, low, .012)
box(0, -LEN / 2, 3.03, 2.6, LEN, .06, ceil); box(0, -LEN / 2, -.08, 2.8, LEN, .06, black)
DW, DH, GAP = 1.06, 2.2, .035
for s in (-1, 1): box(s * (DW / 2 + .4), .05, 1.5, .8, .1, 3, wall); box(s * (DW / 2 + .06), -.03, DH / 2 + .02, .14, .12, DH + .1, frame, .015)
box(0, .051, (3 + DH) / 2 + .02, DW + .1, .1, 3 - DH, wall); box(0, -.03, DH + .09, DW + .3, .13, .15, frame, .015)
hinge = bpy.data.objects.new("hinge", None); sc.collection.objects.link(hinge)
def d(x, y, z, w, dd, h, m, bev=0): return box(x, y, z, w, dd, h, m, bev, hinge)
d(0, .02, GAP + DH / 2, DW - .012, .05, DH - GAP, wood, .004)
for x in (-.245, .245):
    for z, h in ((.62, .72), (1.52, .82)):
        for o, t in ((0, .0), (1, .0)): pass
        d(x, -.012, z, .40, .03, h, wood, .014); d(x, -.03, z, .30, .03, h - .1, wood, .02)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.036, location=(.43, -.085, 1.04)); k = bpy.context.object; k.data.materials.append(brass); k.parent = hinge; bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=.012, depth=.08, location=(.43, -.04, 1.04), rotation=(math.pi / 2, 0, 0)); k = bpy.context.object; k.data.materials.append(brass); k.parent = hinge
d(.43, -.008, 1.0, .06, .012, .24, brass, .004)
bpy.ops.mesh.primitive_torus_add(major_radius=.02, minor_radius=.006, location=(0, -.012, 1.62), rotation=(math.pi / 2, 0, 0)); k = bpy.context.object; k.data.materials.append(brass); k.parent = hinge
bpy.ops.mesh.primitive_cylinder_add(radius=.016, depth=.01, location=(0, -.01, 1.62), rotation=(math.pi / 2, 0, 0)); eye = bpy.context.object; eye.data.materials.append(warm); eye.parent = hinge
box(0, -.75, .006, .95, .55, .012, cloth, .005)  # mat
# a coat on a hook, right wall; a picture, left wall
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(1.06, -1.7, 1.42), segments=40, ring_count=24); c = bpy.context.object; c.scale = (.11, .23, .52); c.data.materials.append(cloth); bpy.ops.object.shade_smooth()
tx = bpy.data.textures.new("n", "CLOUDS"); tx.noise_scale = .35; q = c.modifiers.new("d", "DISPLACE"); q.texture = tx; q.strength = .35
box(1.17, -1.7, 1.95, .04, .5, .08, frame, .01)
box(-1.17, -1.5, 1.75, .03, .5, .68, frame, .01); box(-1.152, -1.5, 1.75, .01, .4, .58, mat("pic", (.05, .07, .09), .15))
# outside: a lit landing and two legs in front of the light
box(0, .9, -.02, 3, 1.7, .04, mat("out", (.5, .4, .3), .5)); 
def lamp(t, loc, e, c, size=.3, rot=(0, 0, 0), sy=None):
    l = bpy.data.lights.new("l", t); l.energy = e; l.color = c; o = bpy.data.objects.new("l", l); o.location = loc; o.rotation_euler = rot; sc.collection.objects.link(o)
    if t == "AREA": l.size = size; l.shape = "RECTANGLE"; l.size_y = sy or size
    elif t == "SUN": l.angle = .012
    else: l.shadow_soft_size = size
    return o
lamp("AREA", (0, 1.3, .10), 60, (1, .60, .26), .16, (math.radians(-90), 0, 0), .16)
legs = [box(x, .20, .2, .125, .22, .4, black) for x in (-.13, .13)]
lamp("SUN", (0, 0, 5), 14, (.45, .62, 1), rot=__import__('mathutils').Vector((.62, .62, -1)).to_track_quat('-Z', 'Y').to_euler())
lamp("AREA", (0, -5.4, 2.9), 60, (.30, .46, 1), 1.6, (math.radians(48), 0, 0)); lamp("AREA", (0, -1.5, 2.95), 9, (1, .58, .30), .5, (math.radians(38), 0, 0))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.012, .02, .05, 1)
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36; cam.lens = 27; cam.dof.use_dof = True; cam.dof.aperture_fstop = 2.2
r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = W, W * 16 // 9; r.fps = FPS; r.use_persistent_data = True; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 95
y = sc.cycles; y.samples = SMP; y.use_adaptive_sampling = True; y.adaptive_threshold = .05; y.use_denoising = True; y.denoiser = "OPENIMAGEDENOISE"; y.max_bounces = 5; y.diffuse_bounces = 3; y.glossy_bounces = 3; y.sample_clamp_indirect = 4; y.caustics_reflective = y.caustics_refractive = False; y.seed = 1
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = 1.0
KN = [.29, .61, .93]; ez = lambda t: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, t)))
for f in range(a, b, st):
    t = f / FPS; hit = max([math.exp(-(t - q) * 11) if t >= q else 0 for q in KN])
    hinge.location = (0, -.012 * hit * abs(math.cos(t * 60)), 0); hinge.rotation_euler = (0, 0, .004 * hit * math.sin(t * 85))
    g = ez((t - 1.5) / 3.6); wk = ez((t - 1.4) / .6) * (1 - ez((t - 4.6) / .4))
    co.location = (.10 - .08 * g + .018 * math.sin(t * 3.6) * wk + .006 * hit * math.sin(t * 90), -4.6 + 1.55 * g + .08 * t, 1.42 + .02 * g + .018 * abs(math.sin(t * 3.6)) * wk)
    co.rotation_euler = (math.radians(85 - 3 * g) + .004 * hit * math.sin(t * 70), .006 * math.sin(t * 1.8), math.radians(1.2 * (1 - g)))
    cam.dof.focus_distance = abs(co.location.y)
    sh = .9 * ez((t - 3.1) / .9)  # the legs shift: somebody moves behind the door
    legs[0].location.x = -.13 + .16 * sh; legs[1].location.x = .13 + .16 * ez((t - 3.5) / .9)
    peek = ez((t - 3.9) / .12); em.default_value = 26 * (1 - peek) + .15 * peek  # an eye covers the peephole
    r.filepath = f"{out}/{f:04d}.jpg"; q = time.time(); bpy.ops.render.render(write_still=True); print("FRAME", f, round(time.time() - q, 1), flush=True)
