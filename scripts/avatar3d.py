import math
import os
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def lin(h):
    out = []
    for i in (1, 3, 5):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1)


def mat(name, color, rough=0.35, metal=0.0, coat=0.0, glow=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.08
    if glow:
        b.inputs["Emission Color"].default_value = lin(color)
        b.inputs["Emission Strength"].default_value = glow
    return m


TEAL = mat("teal", "#0FB3A4", 0.28, 0, 0.6)
CREAM = mat("cream", "#FFF1D6", 0.45)
INK = mat("ink", "#1B1420", 0.25, 0, 0.6)
WHITE = mat("white", "#FFFFFF", 0.12, 0, 0.8)
SHINE = mat("shine", "#FFFFFF", 0.3, 0, 0, 1.5)
YELLOW = mat("yellow", "#FFC21F", 0.22, 0.25, 0.7)
PINK = mat("pink", "#FF4F7B", 0.35, 0, 0.3)
BACK = mat("back", "#FF5E1F", 0.75)
RAY = mat("ray", "#FF9A2E", 0.75)

root = bpy.data.objects.new("Clock", None)
scene.collection.objects.link(root)


def finish(material, parent=True, smooth=True):
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(material)
    if smooth:
        bpy.ops.object.shade_smooth()
    if parent:
        o.parent = root
    return o


def ball(loc, scale, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1, location=loc, rotation=rot)
    bpy.context.object.scale = scale
    return finish(material)


def disc(loc, radius, depth, material, bevel=0.05, rot=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=160, radius=radius, depth=depth, location=loc, rotation=rot)
    o = finish(material, smooth=False)
    b = o.modifiers.new("Bevel", "BEVEL")
    b.width = bevel
    b.segments = 6
    b.limit_method = "ANGLE"
    try:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
    except Exception as e:
        print("auto smooth", e)
    return o


def ring(loc, major, minor, material):
    bpy.ops.mesh.primitive_torus_add(major_segments=160, minor_segments=48, major_radius=major, minor_radius=minor,
                                     location=loc, rotation=(math.pi / 2, 0, 0))
    return finish(material)


def shape(points, loc, extrude, bevel, material):
    c = bpy.data.curves.new("shape", "CURVE")
    c.dimensions = "2D"
    c.fill_mode = "BOTH"
    c.extrude = extrude
    c.bevel_depth = bevel
    c.bevel_resolution = 6
    s = c.splines.new("POLY")
    s.points.add(len(points) - 1)
    for p, (x, y) in zip(s.points, points):
        p.co = (x, y, 0, 1)
    s.use_cyclic_u = True
    o = bpy.data.objects.new("shape", c)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (math.pi / 2, 0, 0)
    c.materials.append(material)
    o.parent = root
    return o


disc((0, 0.05, 0), 1.52, 0.8, TEAL, 0.2)
ring((0, -0.34, 0), 1.38, 0.23, TEAL)
disc((0, -0.36, 0), 1.24, 0.12, CREAM, 0.03)
ring((0, -0.42, 0), 1.185, 0.045, INK)

for i in range(12):
    a = i * math.pi / 6
    r = 0.99
    bpy.ops.mesh.primitive_cube_add(size=1, location=(r * math.sin(a), -0.43, r * math.cos(a)), rotation=(0, a, 0))
    o = bpy.context.object
    o.scale = (0.065, 0.05, 0.2 if i % 3 == 0 else 0.13)
    finish(INK, smooth=False)

for side in (-1, 1):
    x = 0.4 * side
    ball((x, -0.43, 0.2), (0.37, 0.15, 0.37), INK)
    ball((x, -0.47, 0.2), (0.32, 0.17, 0.32), WHITE)
    ball((x + 0.04, -0.6, 0.2), (0.19, 0.065, 0.19), INK)
    ball((x + 0.105, -0.655, 0.275), (0.06, 0.02, 0.06), SHINE)
    ball((0.74 * side, -0.41, -0.2), (0.15, 0.035, 0.1), PINK)

smile = [(0.36 * math.cos(math.pi + math.pi * k / 40), 0.38 * math.sin(math.pi + math.pi * k / 40)) for k in range(41)]
shape(smile, (0, -0.45, -0.24), 0.03, 0.045, INK)
tongue = [(0.2 * math.cos(2 * math.pi * k / 40), 0.12 * math.sin(2 * math.pi * k / 40)) for k in range(40)]
shape(tongue, (0, -0.54, -0.47), 0.01, 0.02, PINK)

for side in (-1, 1):
    tilt = side * math.radians(34)
    bx, bz = 0.93 * side, 1.52
    d = (math.sin(tilt), math.cos(tilt))
    disc((bx - d[0] * 0.3, 0, bz - d[1] * 0.3), 0.09, 0.6, INK, 0.02, rot=(0, tilt, 0))
    ball((bx, 0, bz), (0.58, 0.58, 0.47), YELLOW, rot=(0, tilt, 0))
    ball((bx + d[0] * 0.5, 0, bz + d[1] * 0.5), (0.12, 0.12, 0.12), INK)

disc((0, 0, 1.75), 0.09, 0.7, INK, 0.02, rot=(0, 0, 0))
ball((0, 0, 2.12), (0.36, 0.17, 0.15), INK)

root.rotation_euler = (0, math.radians(-7), 0)

bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 1.9, 0), rotation=(math.pi / 2, 0, 0))
finish(BACK, parent=False, smooth=False)
verts, faces = [], []
for i in range(12):
    a = i * math.pi / 6 + 0.13
    h = math.pi / 24
    k = len(verts)
    verts += [(0, 0, 0), (30 * math.sin(a - h), 0, 30 * math.cos(a - h)), (30 * math.sin(a + h), 0, 30 * math.cos(a + h))]
    faces.append((k, k + 1, k + 2))
me = bpy.data.meshes.new("Rays")
me.from_pydata(verts, [], faces)
me.materials.append(RAY)
rays = bpy.data.objects.new("Rays", me)
rays.location = (0, 1.87, 0.2)
scene.collection.objects.link(rays)

aim = bpy.data.objects.new("Aim", None)
aim.location = (0, 0, 0.33)
scene.collection.objects.link(aim)


def track(o):
    c = o.constraints.new("TRACK_TO")
    c.target = aim
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"


def light(loc, energy, size, color):
    d = bpy.data.lights.new("Area", "AREA")
    d.energy, d.size, d.color = energy, size, color
    o = bpy.data.objects.new("Area", d)
    o.location = loc
    scene.collection.objects.link(o)
    track(o)


light((-5, -7, 7), 900, 3.5, (1, 0.96, 0.9))
light((6, -6, 1), 260, 5, (1, 0.85, 0.75))
light((0, -9, -3), 120, 6, (1, 0.9, 0.85))

world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (1, 0.93, 0.87, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.45

cam = bpy.data.cameras.new("Cam")
cam.lens = 104
camera = bpy.data.objects.new("Cam", cam)
camera.location = (-1.7, -13.8, 1.5)
scene.collection.objects.link(camera)
track(camera)
scene.camera = camera

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 160
try:
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception as e:
    print("denoiser", e)
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x = 1024
scene.render.resolution_y = 1024
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.abspath("brand/avatar3d.png")
bpy.ops.render.render(write_still=True)
print("AVATAR_OK")
