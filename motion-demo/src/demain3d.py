"""Objets 3D du film « demain » (« On est demain ! »), Blender Cycles, images fixes à caméra orthographique.
  python demain3d.py dossier part parts [noms]     reveil_a_00…20 (jaune) et reveil_b_00…20 (rouge) sous 21 angles, gants, chambre, téléphone, abribus…
Le visage du réveil (yeux, aiguilles-sourcils, bouche) n'est pas ici : demain.js le dessine, calé sur la voix.
Ensuite : python demain_images.py dossier"""
import math, os, sys
from blend import *
dossier, part, parts = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); seuls = sys.argv[4:]; os.makedirs(dossier, exist_ok=True); PC = int(os.environ.get("PC", 100)); rad = math.radians
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def ortho(cible, larg, pente=4, d=20): a = rad(pente); c = camera((cible[0], cible[1] - d * math.cos(a), cible[2] + d * math.sin(a)), cible, 50); c.data.type = "ORTHO"; c.data.ortho_scale = larg; c.data.clip_end = 200; return c
def eclairage(f=1.0, bord=(1.0, .62, .40)): lampe((-4.2, -6.5, 6.5), (0, 0, 0), 3.4, 1150 * f, (1, .97, .93)); lampe((6, -2.0, 1.5), (0, 0, 0), 4, 260 * f, bord); lampe((1.5, 5.0, 5.0), (0, 0, .3), 3, 620 * f, (1, .93, .85)); monde((1, .95, .92), .62)
def soude(l, vox=.02, tours=12):
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in l]; bpy.context.view_layer.objects.active = l[0]
    if len(l) > 1: bpy.ops.object.join()
    o = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = vox; r.use_smooth_shade = True; s = o.modifiers.new("s", "SMOOTH"); s.factor = .5; s.iterations = tours; bpy.ops.object.convert(target="MESH"); return o
def tore(p, R1, r, m, parent=None, rot=(math.pi / 2, 0, 0)): bpy.ops.mesh.primitive_torus_add(major_radius=R1, minor_radius=r, major_segments=96, minor_segments=24, location=p, rotation=rot); return fini(m, parent)
def capsule(a, b, r, m, parent=None, r2=None):
    a, b = Vector(a), Vector(b); d = b - a; o = [boule(a, r, m), boule(b, r2 or r, m)]; bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r, radius2=r2 or r, depth=d.length, location=(a + b) / 2, rotation=d.to_track_quat("Z", "Y").to_euler()); o.append(fini(m)); return o
encre, creme, or_, blanc = mat("encre", (.045, .012, .035), .35, coat=.4), mat("creme", (1.0, .90, .74), .55), mat("or", (1.0, .60, .10), .20, metal=.85), mat("blanc", (.97, .96, .95), .5)
JAUNE, ROUGE = (1.0, .50, .035), (.90, .035, .022)
# ---------- le réveil : rayon 1, centre du cadran à l'origine, regarde vers -y ----------
def reveil(coul, angle, gonfle=0.0):
    c = mat("coque", coul, .28, coat=.8); fonce = mat("fonce", tuple(x * .55 for x in coul), .35, coat=.5); g = vide(); k = 1 + gonfle
    cyl((0, .12, 0), 1.0 * k, .78, c, g, (math.pi / 2, 0, 0), bis=.20, cotes=128); tore((0, -.265, 0), .885 * k, .085, or_, g); cyl((0, -.265, 0), .86 * k, .06, creme, g, (math.pi / 2, 0, 0), bis=.01, cotes=128)
    for i in range(12):
        a = rad(30 * i); gros = i % 3 == 0; l, e = (.13, .055) if gros else (.075, .034); r = .745 * k; boite((r * math.sin(a), -.300, r * math.cos(a)), (e, .03, l), encre, g, .012, (0, a, 0), 3)
    for s in (-1, 1):                                                           # deux cloches sur leur tige, deux pieds
        q = vide((0, .10, 0), g); q.rotation_euler = (0, rad(s * 33), 0); cyl((0, 0, 1.08), .055, .26, or_, q, bis=.01)
        b = boule((0, 0, 1.19), .37, c, q, (1, 1, .82)); coupe(b); cyl((0, 0, 1.185), .385, .055, or_, q, bis=.02, cotes=96); boule((0, 0, 1.515), .065, or_, q)
        p = vide((0, .10, 0), g); p.rotation_euler = (0, rad(180 - s * 30), 0); cyl((0, 0, 1.05), .085, .30, fonce, p, bis=.02); boule((0, 0, 1.23), .135, fonce, p, (1.15, 1.25, .85))
    arc = [(.36 * math.cos(math.pi * i / 24), .10, 1.42 + .30 * math.sin(math.pi * i / 24)) for i in range(25)]; pts = [(.36, .10, .92)] + arc + [(-.36, .10, .92)]
    cu = bpy.data.curves.new("anse", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .048; cu.bevel_resolution = 6; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1); [setattr(sp.points[i], "co", (*q, 1)) for i, q in enumerate(pts)]; o = bpy.data.objects.new("anse", cu); S.collection.objects.link(o); cu.materials.append(or_); sp.use_smooth = True; o.parent = g
    g.rotation_euler = (0, 0, rad(angle)); return g
def coupe(o):                                                    # ne garde que la moitié haute
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); r = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
    b.to_mesh(o.data); b.free()
def vue(coul, angle, **k): reveil(coul, angle, **k); ortho((0, 0, .16), 3.6); eclairage()
def marteau(): cyl((0, 0, .12), .035, .42, or_, bis=.01); cyl((0, 0, .36), .105, .26, encre, None, (0, math.pi / 2, 0), bis=.03); ortho((0, 0, .15), 1.0); eclairage()
# ---------- gants : main droite vue par nous, paume vers nous ou poing ----------
def gant(doigts, pouce=1, poing=False, rot=(0, 0, 0), larg=2.3):
    """doigts : quatre valeurs de 0 (replié) à 1 (tendu), de l'index à l'auriculaire (ici trois doigts et le pouce, comme dans les dessins animés)"""
    m = mat("gant", (.98, .965, .95), .62); l = [boule((0, 0, 0), .40, m, None, (1.05, .66, 1.0)), boule((0, .02, -.18), .33, m, None, (1.0, .72, .9))]
    for i, (x, a, L) in enumerate(((-.27, -13, .60), (.0, 0, .68), (.27, 13, .58))):
        v = doigts[i]
        if v > .5: d = Vector((math.sin(rad(a)), 0, math.cos(rad(a)))); b = Vector((x, -.02, .22)); l += capsule(b, b + d * L * v, .150, m, r2=.140)
        else: l += [boule((x, -.21, .27), .165, m, None, (.95, 1, 1.05)), boule((x, -.31, .08), .150, m, None, (.95, .95, 1.1))]
    if pouce == 1: l += capsule((-.30, -.05, -.10), (-.68, -.10, .22), .150, m, r2=.140)
    else: l += capsule((-.33, -.16, -.12), (.02, -.42, -.02), .145, m, r2=.140)
    o = soude(l, .017, 10); poignet = tore((0, .02, -.50), .235, .105, m, rot=(0, 0, 0)); g = vide(); o.parent = g; poignet.parent = g; g.rotation_euler = tuple(rad(x) for x in rot); ortho((0, 0, .12), larg, 0); eclairage(1.0, (1, .75, .6))
G = {"g_un": lambda: gant((1, 0, 0), 0, rot=(0, 9, 0)), "g_deux": lambda: gant((1, 1, 0), 0), "g_trois": lambda: gant((1, 1, 1), 0), "g_paume": lambda: gant((1, 1, 1), 1), "g_poing": lambda: gant((0, 0, 0), 0),
     "g_toi": lambda: gant((1, 0, 0), 0, rot=(64, 0, -20)), "g_cote": lambda: gant((1, 0, 0), 1, rot=(0, 13, 0))}
T = {f"reveil_{v}_{i:02d}": (1000, 1000, 1, 24, lambda c=c, i=i: vue(c, (i - 10) * 1.5)) for v, c in (("a", JAUNE), ("b", ROUGE)) for i in range(21)}
T |= {n: (560, 560, 1, 48, f) for n, f in G.items()} | {"marteau": (300, 300, 1, 48, marteau)}
# ---------- décors et accessoires ----------
def lum(f=1.0, bord=(.55, .70, 1.0), ciel=.55): lampe((-5, -7, 8), (0, 0, .8), 4, 1500 * f, (1, .97, .93)); lampe((6.5, -2.5, 3), (0, 0, .8), 4, 420 * f, bord); lampe((1.5, 6, 6), (0, 0, 1), 4, 650 * f, (.85, .90, 1)); monde((.92, .94, 1), ciel)
def drap(nx, ny, f, m, ep=.10):                                                # tissu : grille (x, y) -> (x, y, z), épaissie et lissée
    me = bpy.data.meshes.new("drap"); v = [f(i / nx, j / ny) for j in range(ny + 1) for i in range(nx + 1)]; w = nx + 1; me.from_pydata(v, [], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(ny) for i in range(nx)]); o = bpy.data.objects.new("drap", me); S.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; q = o.modifiers.new("e", "SOLIDIFY"); q.thickness = ep; q.offset = 1; u = o.modifiers.new("s", "SUBSURF"); u.levels = u.render_levels = 1; return fini(m)
def pli(x, y): return .030 * math.sin(3.6 * x + 2.2 * y) + .022 * math.sin(5.1 * y - 2.7 * x + 1) + .012 * math.sin(7.3 * x + 4.1 * y + 2)
def bosse(x, y, x0, y0, rx, ry): d = ((x - x0) / rx) ** 2 + ((y - y0) / ry) ** 2; return math.exp(-d)
def lit(couvert):
    bois, drapm, oreiller, couette = mat("bois", (.50, .20, .10), .45, coat=.3), mat("matelas", (.93, .90, .92), .8), mat("oreiller", (1, .97, .93), .8), mat("couette", (.16, .24, .86), .75); bsdf(couette).inputs["Sheen Weight"].default_value = .4
    boite((-2.35, 0, .95), (.22, 2.3, 1.9), bois, bis=.10); boite((2.30, 0, .55), (.20, 2.3, 1.0), bois, bis=.09); boite((0, 0, .38), (4.6, 2.1, .34), bois, bis=.08); boite((0, 0, .72), (4.4, 2.05, .46), drapm, bis=.16); [boite((x, y, .10), (.18, .18, .30), bois, bis=.04) for x in (-2.3, 2.25) for y in (-.95, .95)]
    o = boite((-1.72, 0, 1.08), (.86, 1.45, .36), oreiller, bis=.17, rot=(0, rad(-14), 0)); o.modifiers["b"].segments = 8
    if couvert:                                                                  # quelqu'un est roulé en boule dessous
        def f(u, v):
            x, y = -1.72 + 3.92 * u, -1.28 + 2.56 * v; z = 1.04 + .62 * bosse(x, y, -.95, 0, .62, .72) + .50 * bosse(x, y, .10, .05, .95, .62) + .30 * bosse(x, y, 1.20, -.1, .6, .5) + pli(x, y) * 1.5; bord = max(0, abs(y) - 1.0); y2 = math.copysign(min(abs(y), 1.0 + bord * .35), y); return (x, y2, z - bord * 2.0 - .05 * (bord > 0))
        drap(80, 56, f, couette)
    else:
        noir = mat("coque_tel", (.03, .02, .06), .3, coat=.6); g = vide((-.55, -.35, 1.05)); g.rotation_euler = (rad(24), 0, rad(6)); boite((0, 0, 0), (.62, 1.06, .09), noir, g, .06); boite((0, 0, .046), (.54, .96, .02), mat("ecran_allume", (.45, .72, 1.0), .4, emit=5), g, .02)
        l = bpy.data.lights.new("lueur", "POINT"); l.energy = 60; l.color = (.45, .70, 1); l.shadow_soft_size = .3; q = bpy.data.objects.new("lueur", l); S.collection.objects.link(q); q.location = (-.6, -.7, 1.75)
    ombre(); ortho((0, 0, .95), 5.6, 16); lum(.8)
def couette_vole():
    m = mat("couette", (.16, .24, .86), .75); drap(70, 50, lambda u, v: ((u - .5) * 3.4 + .25 * math.sin(4 * v), .5 * math.sin(6 * u + 2 * v) + .3 * math.sin(9 * v - 3 * u), (v - .5) * 2.4 + .45 * math.sin(5 * u + 1) + .12 * math.sin(14 * u)), m); ortho((0, 0, .05), 4.6, 6); lum(.9)
def tel():                                                                      # grand téléphone de face ; l'écran est dessiné par le film
    c, n = mat("coque_corail", (1.0, .17, .08), .35, coat=.6), mat("vitre", (.02, .015, .04), .12, coat=1); boite((0, 0, 0), (2.10, .26, 4.10), c, bis=.13, seg=8); boite((0, -.10, 0), (1.94, .12, 3.94), n, bis=.05); boite((1.07, .02, .75), (.07, .10, .60), c, bis=.03); ortho((0, 0, 0), 4.6, 0); lum(1, (1, .7, .5))
def page():                                                                     # page de calendrier vide : le jour est écrit par le film
    p, r = mat("papier", (1, .975, .94), .7), mat("bandeau", (.95, .10, .045), .5); boite((0, .06, -.02), (1.62, .10, 1.72), mat("dos", (.80, .74, .70), .8), bis=.08); boite((0, 0, 0), (1.60, .10, 1.70), p, bis=.09); boite((0, -.012, .62), (1.60, .11, .46), r, bis=.09)
    for x in (-.42, .42): cyl((x, -.02, .86), .05, .34, or_, bis=.02)
    ortho((0, 0, .05), 2.1, 6); lum(1, (1, .75, .6))
def abribus():
    metal, verre, bois, sol = mat("metal", (.10, .16, .42), .35, coat=.5), mat("verre", (.62, .80, 1.0), .15), mat("banc", (1.0, .48, .10), .5), mat("trottoir", (.55, .50, .72), .8)
    boite((0, .2, -.16), (7.4, 2.6, .32), sol, bis=.08); [boite((x, .95, 1.55), (.12, .12, 3.1), metal, bis=.03) for x in (-2.5, .9)]; boite((-.8, .55, 3.14), (3.9, 1.7, .18), metal, bis=.08); boite((-.8, .97, 1.62), (3.2, .05, 2.3), verre, bis=.02)
    boite((-.8, .45, .72), (2.7, .55, .13), bois, bis=.05); [boite((x, .45, .35), (.12, .4, .70), metal, bis=.03) for x in (-1.8, .2)]
    cyl((2.35, .2, 1.75), .065, 3.5, metal, bis=.01); boite((2.35, .12, 3.30), (2.05, .16, .86), mat("plaque", (1.0, .62, .06), .4, coat=.4), bis=.10); boite((2.35, .12, 2.42), (1.70, .14, .62), mat("affichage", (.02, .015, .04), .3, coat=.6), bis=.06)
    f = mat("fil", (.95, .95, 1), .6)                                               # toile d'araignée dans l'angle : personne n'est passé depuis longtemps
    c0 = Vector((-2.44, .70, 3.02)); ray = [Vector((math.cos(rad(a)), 0, -math.sin(rad(a)))) for a in (4, 26, 48, 70, 88)]
    for d in ray: baton(c0, c0 + d * .95, .009, f)
    for r in (.28, .48, .68, .88): [baton(c0 + ray[i] * r, c0 + ray[i + 1] * r, .008, f) for i in range(4)]
    ombre((0, 0, -.32)); ortho((0, 0, 1.75), 7.6, 7); lum(.95, (1, .55, .35), .5)
def baton(a, b, r, m): a, b = Vector(a), Vector(b); d = b - a; bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=r, depth=d.length, location=(a + b) / 2, rotation=d.to_track_quat("Z", "Y").to_euler()); return fini(m)
def bus():                                                                      # roues à part : le film les fait tourner
    c, b, v, n = mat("bus", (1.0, .30, .05), .3, coat=.8), mat("bus_blanc", (1, .95, .88), .4, coat=.4), mat("vitres", (.10, .16, .32), .12, coat=1), mat("pneu", (.04, .03, .06), .7); boite((0, 0, 1.55), (6.0, 1.7, 2.30), c, bis=.32, seg=8); boite((0, -.03, .82), (6.06, 1.72, .30), b, bis=.05); [boite((x, -.84, 1.98), (.92, .08, .80), v, bis=.10) for x in (-2.35, -1.30, -.25, .80)]
    boite((2.30, -.84, 1.72), (.92, .08, 1.50), v, bis=.10); boite((0, -.60, 2.78), (3.7, .60, .56), mat("affichage", (.02, .015, .04), .3, coat=.6), bis=.10); boule((2.99, -.45, .98), .15, mat("phare", (1, .92, .6), .3, emit=6)); [cyl((x, -.70, .45), .56, .5, n, None, (math.pi / 2, 0, 0), bis=.05) for x in (-1.75, 1.85)]
    ombre((0, 0, -.02)); ortho((0, 0, 1.45), 7.0, 5); lum(.95, (1, .55, .35), .5)
def roue(): n = mat("pneu", (.04, .03, .06), .7); cyl((0, 0, 0), .46, .3, n, None, (math.pi / 2, 0, 0), bis=.06); cyl((0, -.12, 0), .28, .12, mat("jante", (.95, .90, .85), .3, metal=.4), None, (math.pi / 2, 0, 0), bis=.03); [cyl((.17 * math.cos(a), -.19, .17 * math.sin(a)), .045, .05, n, None, (math.pi / 2, 0, 0), bis=.01) for a in (0, 1.257, 2.513, 3.770, 5.027)]; ortho((0, 0, 0), 1.0, 0); lum(.95)
def rideau(s):                                                                  # rideau de théâtre, moitié gauche (-1) ou droite (1)
    m = mat("velours", (.62, .012, .045), .7); bsdf(m).inputs["Sheen Weight"].default_value = .6; drap(170, 24, lambda u, v: ((u - .5) * 4.0, .16 * math.sin(2 * math.pi * 9 * u + .5 * math.sin(3 * v)) + .05 * math.sin(40 * u), (v - .5) * 5.0), m, .04); boite((-s * 1.96, -.1, 0), (.14, .34, 5.0), or_, bis=.05); ortho((0, 0, 0), 5.0, 0); lum(.95, (1, .5, .4), .35)
def assiette(n):
    b, l = mat("faience", (.97, .97, .99), .22, coat=.8), mat("lisere", (.10, .38, .95), .3, coat=.6); alea = lambda i, k: math.sin(i * 12.9 + k * 78.2) * .5
    for i in range(n):
        g = vide((alea(i, 1) * .24 * (i > 0), 0, .10 + .135 * i)); g.rotation_euler = (rad(alea(i, 2) * 7), rad(alea(i, 3) * 9) if i else 0, 0); r = 1.0 - .10 * (i % 3 == 1); cyl((0, 0, -.03), .55 * r, .06, b, g, bis=.02); bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=.60 * r, radius2=1.05 * r, depth=.12, location=(0, 0, .04)); fini(b, g); tore((0, 0, .10), 1.04 * r, .032, l if i % 2 == 0 else b, g, (0, 0, 0))
    if n > 1: boite((-.15, -.2, .10 + .135 * n + .14), (.62, .40, .22), mat("eponge", (1.0, .72, .08), .9), None, .05, (rad(6), rad(-8), rad(18))); boite((-.15, -.2, .10 + .135 * n + .28), (.62, .40, .07), mat("grattoir", (.05, .50, .20), .95), None, .02, (rad(6), rad(-8), rad(18)))
    ombre(); z = .10 + .0675 * n; ortho((0, 0, max(.25, z)), 3.2, 20); lum(1)
def haltere():
    a, n, r = mat("acier", (.80, .82, .88), .25, metal=.9), mat("fonte", (.05, .04, .08), .4, coat=.4), mat("fonte_r", (.95, .10, .045), .4, coat=.4); y = math.pi / 2; cyl((0, 0, 1.0), .055, 5.0, a, None, (0, y, 0), bis=.01)
    for s in (-1, 1): [cyl((s * x, 0, 1.0), R1, w, m, None, (0, y, 0), bis=.05) for x, R1, w, m in ((1.45, 1.0, .24, n), (1.75, .86, .22, r), (2.0, .64, .20, n), (2.2, .16, .12, a))]
    ombre(); g = ortho((0, 0, 1.0), 5.6, 14); g.location = (-7.5, -18, 5.5); vise(g, g.location, (0, 0, 1.0)); lum(1)
LIEUX = {"lit_plein": (1500, 900, 1, 22, lambda: lit(1)), "lit_vide": (1500, 900, 1, 22, lambda: lit(0)), "couette": (900, 700, 1, 22, couette_vole), "tel": (1100, 1100, 1, 22, tel), "page": (420, 420, 1, 22, page), "abribus": (1700, 1150, 1, 22, abribus), "bus": (1500, 850, 1, 22, bus), "roue": (300, 300, 1, 22, roue),
         "rideau_g": (1100, 1100, 1, 22, lambda: rideau(-1)), "rideau_d": (1100, 1100, 1, 22, lambda: rideau(1)), "pile": (800, 1000, 1, 22, lambda: assiette(17)), "assiette": (800, 600, 1, 22, lambda: assiette(1)), "haltere": (1000, 700, 1, 22, haltere)}
if __name__ == "__main__":
    T |= LIEUX
    for n in [n for n in T if not seuls or n in seuls][part::parts]:
        w, h, tr, ech, f = T[n]
        if os.path.exists(f"{dossier}/{n}.png"): continue
        for c in (bpy.data.objects, bpy.data.meshes, bpy.data.curves, bpy.data.lights, bpy.data.cameras): [c.remove(o) for o in list(c)]      # table rase, matières gardées
        debut(ech, 5, bool(tr), w, h, int(os.environ.get("FILS", 1))); R.resolution_percentage = PC; f(); sauve(f"{dossier}/{n}.png"); top(n)
