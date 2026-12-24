"""Outils Blender partagés par objets.py et domino3d.py. Appeler debut() d'abord."""
import bpy, math, time
from mathutils import Vector
T0 = time.time(); top = lambda n: print(f"[{time.time() - T0:.1f} s] {n}", flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; R = S.render
def debut(ech, rebonds, transparent, w, h, fils=1):
    R.engine = "CYCLES"; c = S.cycles; c.samples = ech; c.use_denoising = True; c.max_bounces = rebonds; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_light_tree = False; c.denoising_prefilter = "FAST"
    R.threads_mode = "FIXED"; R.threads = fils; R.use_persistent_data = True; R.film_transparent = transparent; R.resolution_x, R.resolution_y = w, h
    R.image_settings.file_format = "PNG" if transparent else "JPEG"; R.image_settings.quality = 95; R.image_settings.color_mode = "RGBA" if transparent else "RGB"; S.view_settings.view_transform = "Khronos PBR Neutral"
def mat(nom, col, rough=.5, metal=0, coat=0, emit=0):
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for k, v in (("Base Color", (*col, 1)), ("Roughness", rough), ("Metallic", metal), ("Coat Weight", coat), ("Emission Color", (*col, 1)), ("Emission Strength", emit)): b.inputs[k].default_value = v
    return m
def fini(m, parent=None, lisse=True):
    o = bpy.context.object; o.data.materials.append(m)
    if lisse: bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def vide(p=(0, 0, 0), parent=None): e = bpy.data.objects.new("v", None); S.collection.objects.link(e); e.location = p; e.parent = parent; return e
def boite(p, s, m, parent=None, bis=.04, rot=(0, 0, 0), seg=5):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p, rotation=rot); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); b = o.modifiers.new("b", "BEVEL"); b.width = bis; b.segments = seg; return fini(m, parent)
def cyl(p, r, h, m, parent=None, rot=(0, 0, 0), bis=.02, cotes=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=cotes, radius=r, depth=h, location=p, rotation=rot); o = bpy.context.object; b = o.modifiers.new("b", "BEVEL"); b.width = bis; b.segments = 4; b.limit_method = "ANGLE"; return fini(m, parent)
def boule(p, r, m, parent=None, ech=(1, 1, 1)): bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=28, radius=r, location=p); o = bpy.context.object; o.scale = ech; return fini(m, parent)
def vise(o, p, cible): o.location = p; o.rotation_euler = (Vector(cible) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
def lampe(p, cible, taille, w, col=(1, 1, 1), parent=None): bpy.ops.object.light_add(type="AREA"); o = bpy.context.object; o.data.size = taille; o.data.energy = w; o.data.color = col; vise(o, p, cible); o.parent = parent; return o
def camera(p, cible, f): bpy.ops.object.camera_add(); o = bpy.context.object; o.data.lens = f; S.camera = o; vise(o, p, cible); return o
def monde(col, k): w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = k
def ombre(p=(0, 0, 0), t=400): bpy.ops.mesh.primitive_plane_add(size=t, location=p); o = bpy.context.object; o.is_shadow_catcher = True; o.data.materials.append(mat("sol", (.8, .8, .8), .9)); return o     # sol invisible qui ne garde que les ombres
def sauve(chemin): R.filepath = chemin; bpy.ops.render.render(write_still=True)
