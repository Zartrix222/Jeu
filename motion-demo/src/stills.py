"""Trois images 3D (Blender Cycles). Usage : python stills.py arche|verre|chrome [samples] [plein]
"plein" : 1080×1920 au lieu de 720×900 (fichiers *_v.jpg)."""
import bpy, math, os, sys
from mathutils import Vector
which = sys.argv[1]; samples = int(sys.argv[2]) if len(sys.argv) > 2 else 40
PLEIN = sys.argv[3:] == ['plein']
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = 'CYCLES'; S.cycles.samples = samples; S.cycles.use_denoising = True
S.render.threads_mode = 'FIXED'; S.render.threads = 1
S.render.resolution_x, S.render.resolution_y = (1080, 1920) if PLEIN else (720, 900)
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
S.cycles.max_bounces = 8

def mat(name, col, rough=.5, metal=0, trans=0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Transmission Weight'].default_value = trans
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    return m
def put(m, smooth=False):
    o = bpy.context.object; o.data.materials.append(m)
    if smooth: bpy.ops.object.shade_smooth()
    return o
def ball(p, r, m): bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=r, location=p); return put(m, True)
def box(p, s, m, bev=.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p); o = bpy.context.object; o.scale = s
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 4; return o
def area(p, target, size, energy, col=(1, 1, 1)):
    bpy.ops.object.light_add(type='AREA', location=p); o = bpy.context.object
    o.data.size = size; o.data.energy = energy; o.data.color = col
    o.rotation_euler = (Vector(target) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
def cam(p, target, lens=70, focus=None, f=2.8):
    bpy.ops.object.camera_add(location=p); o = bpy.context.object; o.data.lens = lens * (.703 if PLEIN else 1); S.camera = o
    o.rotation_euler = (Vector(target) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    if focus: o.data.dof.use_dof = True; o.data.dof.focus_distance = (Vector(focus) - Vector(p)).length; o.data.dof.aperture_fstop = f
def world(col, k):
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = k

VERM = (1.0, .085, .012); CREAM = (.83, .74, .62)
if which == 'arche':                       # escalier crème, bille vermillon, ombre dure
    world((.95, .8, .75), .3); c = mat('c', CREAM, .85); v = mat('v', VERM, .35); f = mat('f', (.10, .035, .05), .8)
    box((0, 6, 0), (30, .2, 30), f); box((0, 0, -.1), (30, 14, .2), f)
    for i in range(6): box((-1.5 + i * .72, 1.0, .25 + i * .25), (.72, 1.5, .5 + i * .5), c)
    ball((-.06, .75, 1.5 + .36), .36, v)
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 8)); L = bpy.context.object
    L.data.energy = 4.2; L.data.angle = .012; L.data.color = (1, .9, .78); L.rotation_euler = (math.radians(48), math.radians(-14), math.radians(-38))
    cam((-1.6, -10.5, 3.6), (.15, 1, 1.45), 62)
elif which == 'verre':                     # sphère de verre qui contient la bille
    world((1, .93, .86), .55); c = mat('c', (.86, .78, .68), .7); v = mat('v', VERM, .3); g = mat('g', (1, 1, 1), 0, 0, 1)
    box((0, 5, 0), (30, .2, 30), c); box((0, 0, -.1), (30, 14, .2), c)
    ball((0, 0, 1.1), 1.1, g); ball((1.55, .5, .32), .32, v); ball((-.1, 2.6, 1.0), .75, v)
    area((-5, -2, 6), (0, 0, 1), 2.2, 900, (1, .92, .82)); area((5, -4, 3), (0, 0, 1), 4, 160, (.8, .88, 1))
    cam((.2, -8.5, 2.0), (.15, 0, 1.1), 74)
else:                                      # anneaux chromés dans le noir, bille lumineuse
    world((.02, .02, .03), .5); m = mat('m', (.9, .9, .92), .09, 1); d = mat('d', (.012, .011, .014), .28); v = mat('v', VERM, .4, emit=.9)
    box((0, 0, -1.75), (30, 30, .2), d)
    for i, (r, e) in enumerate([(1.55, (1.2, .3, 0)), (1.12, (.5, 1.0, .4)), (.74, (1.5, -.5, 1.0))]):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.095, major_segments=160, minor_segments=32, rotation=e); put(m, True)
    ball((0, 0, 0), .34, v)
    area((-4, -3, 4), (0, 0, 0), 3, 420, (1, .95, .9)); area((4, 3, 2), (0, 0, 0), 2.5, 500, (1, .3, .1)); area((0, -6, 5), (0, 0, 0), 1, 140)
    cam((0, -9, 1.1), (0, 0, -.05), 72)
S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 94
S.render.filepath = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'assets', which + ('_v' if PLEIN else '') + '.jpg'))
bpy.ops.render.render(write_still=True)
