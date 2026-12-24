"""Objets 3D du film « memoire » (Blender Cycles), sur fond transparent.
  python objets.py citron|cle|nuage dossier 10 31 1 20                      vues 10 à 30 : rotation de -12,5° à +12,5°
  python objets.py scene dossier part parts 1 10 chrono.json                le citron ouvre le nuage (une part sur parts, à lancer en parallèle)
  python objets.py assemble dossier scene.mp4"""
import json, math, os, sys, time
if sys.argv[1] == "assemble":                             # images sautées = moyenne des deux voisines, puis vidéo
    import subprocess, numpy as np; from PIL import Image
    d, sortie = sys.argv[2:4]; lire = lambda i: np.asarray(Image.open(f"{d}/scene_{i:03d}.jpg")).astype(np.uint16); la = sorted(int(f[6:9]) for f in os.listdir(d) if f.startswith("scene_")); n = la[-1] + 1; h, w = lire(0).shape[:2]
    P = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "60", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv444p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", sortie], stdin=subprocess.PIPE)
    for i in range(n): x = lire(i) if i in la else (lire(i - 1) + lire(i + 1) + 1) // 2; P.stdin.write(x.astype(np.uint8).tobytes())
    P.stdin.close(); assert P.wait() == 0; print(f"{n} images, dont {n - len(la)} intercalées"); sys.exit()
import bpy
T0 = time.time(); top = lambda n: print(f"[{time.time() - T0:.1f} s] {n}", flush=True)
from mathutils import Vector, noise
quoi, dossier = sys.argv[1:3]; de, a, pas, ech = [int(x) for x in (sys.argv[3:7] + ["0", "41", "1", "48"][len(sys.argv[3:7]):])]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; R = S.render
R.engine = "CYCLES"; S.cycles.samples = ech; S.cycles.use_denoising = True; S.cycles.max_bounces = 6 if quoi != "scene" else 3; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .04; R.threads_mode = "FIXED"; R.threads = 1; R.use_persistent_data = True
R.film_transparent = quoi != "scene"; R.image_settings.file_format = "PNG" if quoi != "scene" else "JPEG"; R.image_settings.quality = 95
R.image_settings.color_mode = "RGBA" if quoi != "scene" else "RGB"; S.view_settings.view_transform = "Khronos PBR Neutral"
def mat(nom, col, rough=.5, metal=0, sss=0, coat=0, emit=0, bosse=None):
    if quoi == "scene" and sss: sss = 0; emit = .10         # diffusion sous la peau : trop lente image par image
    m = bpy.data.materials.new(nom); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    for k, v in (("Base Color", (*col, 1)), ("Roughness", rough), ("Metallic", metal), ("Subsurface Weight", sss), ("Coat Weight", coat), ("Emission Color", (*col, 1)), ("Emission Strength", emit)): b.inputs[k].default_value = v
    if sss: b.inputs["Subsurface Radius"].default_value = (.25, .2, .16)
    if bosse: t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = bosse[0]; u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bosse[1]; u.inputs["Distance"].default_value = .03; c = N.new("ShaderNodeTexCoord"); K.new(c.outputs["Object"], t.inputs["Vector"]); K.new(t.outputs["Fac"], u.inputs["Height"]); K.new(u.outputs["Normal"], b.inputs["Normal"])
    return m
def fini(m, parent=None, lisse=True):
    o = bpy.context.object; o.data.materials.append(m)
    if lisse: bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def vide(p=(0, 0, 0), parent=None): e = bpy.data.objects.new("v", None); S.collection.objects.link(e); e.location = p; e.parent = parent; return e
def boite(p, s, m, parent=None, bis=.04, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p, rotation=rot); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); b = o.modifiers.new("b", "BEVEL"); b.width = bis; b.segments = 5; return fini(m, parent)
def cyl(p, r, h, m, parent=None, rot=(0, 0, 0), bis=.02):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=h, location=p, rotation=rot); o = bpy.context.object; b = o.modifiers.new("b", "BEVEL"); b.width = bis; b.segments = 4; b.limit_method = "ANGLE"; return fini(m, parent)
def lampe(p, cible, taille, w, col=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=p); o = bpy.context.object; o.data.size = taille; o.data.energy = w; o.data.color = col; o.rotation_euler = (Vector(cible) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); return o
def camera(p, cible, f):
    bpy.ops.object.camera_add(location=p); o = bpy.context.object; o.data.lens = f; S.camera = o; o.rotation_euler = (Vector(cible) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); return o
def monde(col, k): w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = k

def citron(parent):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=96, radius=1, rotation=(0, 0, 0)); o = bpy.context.object
    for v in o.data.vertices:                         # ovale, deux bouts pointus, léger galbe irrégulier
        z = v.co.z; r = math.hypot(v.co.x, v.co.y); bout = max(0, abs(z) - .80) / .2
        k = 1 - .10 * bout; n = noise.noise(v.co * 1.3) * .035
        v.co.x *= (.96 + n) * k; v.co.y *= (.96 + n) * k; v.co.z = z * (1.17 + n) + math.copysign(.20 * bout ** 2.2, z)
    j = fini(mat("citron", (1.0, .62, .012), .34, sss=.12, coat=.25, bosse=(26, .22)), parent); j.rotation_euler = (math.radians(14), math.radians(62), 0)
    v = mat("feuille", (.045, .30, .055), .38, coat=.3); t = mat("tige", (.10, .16, .04), .6)
    axe = Vector((0, 0, 1)); axe.rotate(j.rotation_euler); p = axe * 1.34; cyl(p + axe * .06, .055, .2, t, parent, j.rotation_euler)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=20, size=1); f = bpy.context.object
    for w in f.data.vertices: x, y = w.co.x + .5, w.co.y * 2; l = math.sin(math.pi * min(1, x * .97 + .02) ** .82) * .27; w.co = (x * 1.15, y * l, .42 * math.sin(x * 2.3) * .7 + abs(y) * .085 + .012 * math.sin(x * 40) * abs(y))
    s = f.modifiers.new("s", "SOLIDIFY"); s.thickness = .018; fini(v, parent); f.location = p + axe * .05; f.rotation_euler = (math.radians(20), math.radians(-28), math.radians(200)); return j
def cle(parent):
    o = mat("or", (1.0, .56, .13), .2, 1, coat=.3)
    bpy.ops.mesh.primitive_torus_add(major_radius=.52, minor_radius=.15, major_segments=96, minor_segments=32, location=(-1.0, 0, 0), rotation=(math.pi / 2, 0, 0)); fini(o, parent)
    Y = (0, math.pi / 2, 0); cyl((.42, 0, 0), .125, 1.9, o, parent, Y); cyl((-.42, 0, 0), .2, .12, o, parent, Y, .03); cyl((-.22, 0, 0), .17, .08, o, parent, Y, .03); cyl((1.38, 0, 0), .15, .1, o, parent, Y, .03)
    boite((1.12, 0, -.32), (.17, .13, .46), o, parent, .03); boite((.80, 0, -.26), (.17, .13, .34), o, parent, .03)
PUFFS = [(-1.28, 0, -.34, .50), (-.78, .05, .06, .66), (-.12, .1, .44, .80), (.58, .05, .26, .66), (1.14, 0, -.24, .56), (-.72, -.30, -.36, .52), (-.05, -.42, -.22, .66), (.62, -.32, -.34, .56), (.18, .3, -.1, .7), (-.38, -.25, .16, .52)]
def nuage(parent, puffs=PUFFS, trou=None, lissage=7):
    for k, (x, y, z, q) in enumerate(puffs): bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=28, radius=q, location=(x, y, max(z, -.62 + q * .86) if z < 0 else z)); bpy.context.object.name = f"puff{k}"
    ps = [o for o in bpy.data.objects if o.name.startswith("puff")]; bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in ps]; bpy.context.view_layer.objects.active = ps[0]; bpy.ops.object.join(); o = bpy.context.object; bpy.ops.object.transform_apply(location=True)
    m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .03; l = o.modifiers.new("l", "SMOOTH"); l.iterations = lissage; l.factor = .5
    if trou: b = o.modifiers.new("b", "BOOLEAN"); b.object = trou; b.operation = "DIFFERENCE"; b.solver = "EXACT"; trou.hide_render = True
    o.parent = parent; bpy.context.view_layer.update()                      # rattaché avant de figer, sinon le trou est percé ailleurs
    bpy.ops.object.convert(target="MESH"); return fini(mat("nuage", (.96, .98, .99), .8, sss=.25), parent)   # géométrie figée : calculée une fois
def sauve(i): top(i); R.filepath = os.path.join(dossier, f"{quoi}_{i:03d}"); bpy.ops.render.render(write_still=True)

os.makedirs(dossier, exist_ok=True); VERT = (.30, 1.0, .62)
if quoi != "scene":
    R.resolution_x = R.resolution_y = 640; monde((.75, .9, .85), .35); g = vide(); {"citron": citron, "cle": cle, "nuage": nuage}[quoi](g)
    lampe((-3.6, -4.2, 5), (0, 0, 0), 3.2, 620); lampe((4.6, 1.8, 1.2), (0, 0, 0), 2.6, 420, VERT); lampe((3.2, -5, -1.5), (0, 0, 0), 4, 90, (.8, .95, 1)); lampe((-4.5, 2.5, -1), (0, 0, 0), 2, 160, (.7, .85, 1))
    if quoi == "cle": lampe((0, -6, 3.4), (0, 0, 0), 5, 260)
    camera((0, -9, 1.0), (0, 0, 0), {"citron": 88, "cle": 84, "nuage": 82}[quoi])
    for i in range(de, a, pas): t = math.radians(-25 + 1.25 * i); g.rotation_euler = (0, math.radians({"citron": 0, "cle": 38, "nuage": 0}[quoi]), t) if quoi != "cle" else (0, math.radians(38), t); sauve(i)
else:
    C = json.load(open(sys.argv[7])); IPS = 60; R.resolution_x, R.resolution_y = 1120, 630; S.cycles.use_light_tree = False; S.cycles.denoising_prefilter = "FAST"; monde((.70, .95, .84), .55)
    P = lambda t, a, b: min(1, max(0, (t - a) / (b - a))); io = lambda p: 4 * p ** 3 if p < .5 else 1 - 4 * (1 - p) ** 3; out = lambda p: 1 - (1 - p) ** 3
    vert, bois, creux, noir = mat("fond", (.025, .36, .20), .7), mat("porte", (.02, .42, .22), .35, coat=.4), mat("lumiere", (1, .93, .55), .5, emit=C.get("lumiere", 7)), mat("noir", (.01, .02, .015), .4); o = mat("or2", (1.0, .56, .13), .2, 1, coat=.3)
    boite((0, 5.2, 0), (40, .2, 24), vert, bis=.01); boite((0, 0, -1.62), (40, 14, .2), vert, bis=.01)
    n = vide((1.72, .3, -.45)); n.scale = (1.35,) * 3; n.rotation_euler = (0, 0, math.radians(-48)); PY = -1.10
    trou = boite((-.06, PY + .28, -.16), (.62, .9, .86), noir, n, .25); bm = trou.modifiers["b"]; bm.width = .26; bm.segments = 12
    top('decor'); nuage(n, PUFFS + [(-.52, -.66, -.38, .44), (.40, -.66, -.38, .46), (-.06, -.62, .24, .52), (-.06, -.6, -.5, .4)], trou); f = boite((-.06, PY + .66, -.16), (.60, .06, .84), creux, n, .02)
    cadre = boite((-.06, PY - .02, -.16), (.74, .14, .98), o, n, .3); cadre.modifiers["b"].segments = 12; t2 = boite((-.06, PY, -.16), (.60, .6, .84), noir, n, .25); t2.modifiers["b"].segments = 12; b = cadre.modifiers.new("t", "BOOLEAN"); b.object = t2; b.solver = "EXACT"; t2.hide_render = True; bpy.ops.object.select_all(action="DESELECT"); cadre.select_set(True); bpy.context.view_layer.objects.active = cadre; bpy.ops.object.convert(target="MESH")
    gond = vide((.24, PY - .03, -.16), n); po = boite((-.30, 0, 0), (.59, .08, .83), bois, gond, .25); po.modifiers["b"].segments = 12
    cyl((-.50, -.05, .02), .062, .03, o, gond, (math.pi / 2, 0, 0)); cyl((-.50, -.066, .03), .022, .02, noir, gond, (math.pi / 2, 0, 0)); boite((-.50, -.066, .0), (.018, .02, .05), noir, gond, .004)
    top('nuage perce')
    for z in (.2, -.2): boite((-.27, -.045, z), (.30, .02, .24), bois, gond, .02)
    L1 = lampe((-4, -5, 6.5), (0, 0, 0), 3, 900); lampe((5, 1, 4), (1, 0, 0), 3, 300, VERT); lampe((-1, -7, 2), (0, 0, 0), 5, 140); dedans = lampe((0, 0, 0), (0, -1, 0), .5, 0, (1, .85, .4)); dedans.parent = n; dedans.location = (-.06, PY + .5, -.1); dedans.rotation_euler = (math.radians(90), 0, 0)
    g = vide(); corps = vide((0, 0, 0), g); j = citron(corps); bpy.context.view_layer.update(); oeil, blanc = mat("oeil", (.012, .012, .014), .12, coat=1), mat("reflet", (1, 1, 1), .3, emit=1.5)
    for x, z in ((-.30, .16), (.10, .24)):              # yeux posés sur la peau par lancer de rayon
        I = j.matrix_world.inverted(); ok, h, *_ = j.ray_cast(I @ Vector((x, -4, z)), (I.to_3x3() @ Vector((0, 1, 0))).normalized()); h = j.matrix_world @ h
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=.095, location=h); q = fini(oeil, corps); q.scale = (.85, .5, 1.25); bpy.ops.mesh.primitive_uv_sphere_add(radius=.026, location=h + Vector((-.025, -.05, .05))); fini(blanc, corps)
    k = vide((0, 0, 0), g); axe = vide((0, 0, 0), k); cle(axe); axe.scale = (.42,) * 3
    cam = camera((-1.3, -10.6, 1.3), (.05, 0, -.47), 58); cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.2
    bpy.context.view_layer.update(); serrure = n.matrix_world @ Vector((.24 - .50, PY - .1, -.13)); dirp = (n.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()   # vers la porte
    rapide = lambda t: t < .95 or C["entre"] - .1 < t < C["ouvre"] + .55       # une image sur deux quand rien ne va vite
    for i in [i for i in range(C["images"]) if i % 2 == 0 or rapide(i / IPS) or i == C["images"] - 1][de::a]:
        if os.path.exists(os.path.join(dossier, f"scene_{i:03d}.jpg")): continue              # déjà calculée
        t = i / IPS; ar, en, to, ou = C["arrive"], C["entre"], C["tourne"], C["ouvre"]
        u = out(P(t, 0, ar)); e = io(P(t, en, en + .32)); tr = io(P(t, to, to + .34)); op = 1 - math.exp(-4.6 * max(0, t - ou)) * math.cos(5.2 * max(0, t - ou)); rec = io(P(t, ou - .02, ou + .5))
        saut = abs(math.sin(math.pi * 2.0 * u)) * (1 - u) ** .7
        bout = serrure - dirp * (.12 + .75 * (1 - e)) ; k.rotation_euler = (dirp.to_track_quat("X", "Z")).to_euler(); axe.rotation_euler = (math.radians(90) * tr, 0, 0); centre = bout - dirp * (1.43 * .42)
        g.location = (-5.2 * (1 - u) - .25 * rec, 0, .75 * saut); k.location = centre; anneau = centre - dirp * (1.0 * .42)
        corps.location = (anneau.x - .70, anneau.y + .42, -.80); corps.scale = (.72 * (1 + .05 * math.sin(9 * t) * (1 - u)), .72, .72 * (1 - .07 * saut + .06 * rec * math.sin(math.pi * P(t, ou, ou + .5)))); corps.rotation_euler = (0, math.radians(-4 + 10 * e - 16 * rec + 8 * (1 - u)), math.radians(6))
        gond.rotation_euler = (0, 0, math.radians(108) * op * (t > ou)); dedans.data.energy = 260 * io(P(t, ou, ou + .4)); av = out(P(t, 0, C["fin"])); cam.location = (-1.3 + .5 * av, -10.6 + 1.3 * av, 1.3); cam.data.dof.focus_distance = (Vector((.4, 0, 0)) - cam.location).length; sauve(i)
