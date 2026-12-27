"""Objets 3D du film « ours » (Blender Cycles). Tout est rendu en images fixes à caméra orthographique : le film les déplace sans fausser la perspective.
  python ours3d.py ours dossier part parts [noms]      l'ours : assis sous 25 angles, coucou, caché, glissade, cravate, lunettes
  python ours3d.py objets dossier part parts [noms]    gâteau qui devient ours, chocolat, cœur, bulle, voiture (avec et sans passager), jante, collines
  python ours3d.py lieux dossier part parts [noms]     plage, parasol, lit
Ensuite : python ours_images.py dossier"""
import json, math, os, sys
from blend import *
from bpy_extras.object_utils import world_to_camera_view as ecran
quoi, dossier, part, parts = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); seuls = sys.argv[5:]; os.makedirs(dossier, exist_ok=True); PC = int(os.environ.get("PC", 100)); POILS = os.environ.get("POILS", "1") == "1"
rad = math.radians
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def ortho(cible, larg, pente=9, d=20): a = rad(pente); c = camera((cible[0], cible[1] - d * math.cos(a), cible[2] + d * math.sin(a)), cible, 50); c.data.type = "ORTHO"; c.data.ortho_scale = larg; c.data.clip_end = 200; bpy.context.view_layer.update(); return c
def eclairage(f=1.0, bord=(.55, .78, 1.0)): lampe((-4, -6.5, 7.5), (0, 0, .8), 3.2, 1250 * f, (1, .975, .94)); lampe((5.5, -2.5, 3.2), (0, 0, .9), 4, 230 * f, bord); lampe((1.5, 5.5, 4.5), (0, 0, 1.2), 3, 520 * f, (.80, .91, 1.0)); monde((.84, .92, 1.0), .72)
def soude(l, vox=.022, tours=14):                                              # plusieurs boules fondues en une seule peau
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in l]; bpy.context.view_layer.objects.active = l[0]
    if len(l) > 1: bpy.ops.object.join()
    o = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = vox; r.use_smooth_shade = True; s = o.modifiers.new("s", "SMOOTH"); s.factor = .5; s.iterations = tours; bpy.ops.object.convert(target="MESH"); return o
def poils(o, n=42000, long=.030):                                              # duvet court, comme une peluche
    if not POILS: return o
    m = o.modifiers.new("poils", "PARTICLE_SYSTEM"); s = m.particle_system.settings; s.type = "HAIR"; s.count = n; s.hair_length = long; s.hair_step = 2; s.render_step = 2; s.brownian_factor = .007; s.use_advanced_hair = True; s.normal_factor = .012; s.child_type = "NONE"; s.root_radius = .8; s.tip_radius = .25; s.radius_scale = .0078; s.length_random = .5; return o
def ovale(p, r, e=(1, 1, 1), m=None, rot=(0, 0, 0), parent=None): o = boule(p, r, m or blanc, parent, e); o.rotation_euler = rot; return o
blanc, creme, noir, reflet = mat("poil", (.965, .965, .97), .85), mat("creme", (.50, .60, .78), .8), mat("noir", (.012, .014, .028), .16, coat=1), mat("reflet", (1, 1, 1), .3, emit=1.6)
for m in (blanc, creme): bsdf(m).inputs["Sheen Weight"].default_value = .3
def visage(t, ferme=0, lunettes=False):                                        # yeux, truffe, bouche, posés sur la tête t (repère local : centre de la tête)
    P = []
    for s in (-1, 1):
        if ferme: bpy.ops.mesh.primitive_torus_add(major_radius=.055, minor_radius=.013, location=(s * .175, -.435, .075), rotation=(math.pi / 2, 0, 0)); o = fini(noir, t); o.scale = (1, .55, 1); P.append(o)
        else: P.append(ovale((s * .175, -.437, .080), .068, (.90, .62, 1.14), noir, parent=t)); P.append(ovale((s * .175 - .020, -.482, .110), .020, m=reflet, parent=t))
        P.append(ovale((s * .305, -.375, -.060), .080, (1, .42, .72), rose, parent=t))
    P.append(ovale((0, -.640, -.005), .078, (1.28, .70, .88), noir, parent=t)); P.append(ovale((-.024, -.694, .026), .016, (1.6, .6, .8), reflet, parent=t))
    for s in (-1, 1): bpy.ops.mesh.primitive_torus_add(major_radius=.052, minor_radius=.0095, location=(s * .052, -.628, -.095), rotation=(rad(76), 0, 0)); o = fini(noir, t); coupe(o, -.095); P.append(o)
    if lunettes:
        for s in (-1, 1): P.append(boite((s * .185, -.50, .075), (.27, .05, .19), noir, t, .07)); P.append(boite((s * .36, -.33, .09), (.03, .36, .035), noir, t, .01))
        P.append(boite((0, -.52, .095), (.12, .035, .035), noir, t, .01))
    return P
def coupe(o, z):                                                               # ne garde que le bas d'un anneau : un sourire
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; m = o.data
    import bmesh; b = bmesh.new(); b.from_mesh(m); M = o.matrix_local; bmesh.ops.delete(b, geom=[q for q in b.verts if (M @ q.co).z > z + .004], context="VERTS"); b.to_mesh(m); b.free()
def tete(parent, ferme=0, lunettes=False):
    t = vide((0, -.08, 1.50), parent); o = soude([ovale((0, 0, 0), .47, (1.13, .96, .93)), ovale((0, -.40, -.09), .225, (1.12, .92, .80)), ovale((-.38, .04, .37), .165, (1, .62, 1)), ovale((.38, .04, .37), .165, (1, .62, 1)), ovale((-.24, -.16, -.16), .25), ovale((.24, -.16, -.16), .25)]); o.parent = t; poils(o)
    for s in (-1, 1): ovale((s * .385, -.085, .372), .105, (1, .34, 1), creme, parent=t)
    visage(t, ferme, lunettes); return t
def bras(parent, s, leve=0, avant=0):                                          # pivot à l'épaule ; leve en degrés
    p = vide((s * .47, -.10, 1.02), parent); o = soude([ovale((s * .05, 0, -.02), .20), ovale((s * .13, -.05, -.20), .185), ovale((s * .17, -.12, -.38), .175), ovale((s * .17, -.17, -.50), .180, (1, 1.05, .9))]); o.parent = p; poils(o, 15000); p.rotation_euler = (rad(-avant), rad(-s * leve), 0); return p
def ours_assis(parent=None, ferme=0, lunettes=False, cravate=False, leve=(0, 0), avant=(0, 0)):
    g = vide((0, 0, 0), parent); o = soude([ovale((0, .02, .62), .60, (1.02, .90, 1.02)), ovale((0, -.02, 1.02), .42, (1.08, .92, .8)), ovale((-.42, -.36, .24), .25, (1, 1.35, .92)), ovale((.42, -.36, .24), .25, (1, 1.35, .92)), ovale((-.47, -.66, .27), .215, (1, .72, 1.12)), ovale((.47, -.66, .27), .215, (1, .72, 1.12)), ovale((0, .58, .42), .13)]); o.parent = g; poils(o, 64000)
    for s in (-1, 1): ovale((s * .47, -.832, .235), .105, (1.1, .36, .90), creme, parent=g); [ovale((s * .47 + dx, -.815, .385 + dz), .042, (1, .5, 1), creme, parent=g) for dx, dz in ((-.10, -.012), (0, .022), (.10, -.012))]
    t = tete(g, ferme, lunettes); b = [bras(g, s, leve[i], avant[i]) for i, s in enumerate((-1, 1))]
    if cravate: r = mat("cravate", (.03, .10, .42), .55); boite((0, -.545, 1.075), (.13, .07, .10), r, g, .03, (rad(-14), 0, 0)); c = boite((0, -.615, .80), (.17, .035, .46), r, g, .015, (rad(-7), 0, 0)); col = mat("col", (.45, .68, 1.0), .6); [boite((s * .150, -.520, 1.115), (.27, .06, .105), col, g, .025, (rad(-16), rad(s * 24), rad(s * 16))) for s in (-1, 1)]
    return g, t, b
rose = mat("joue", (1.0, .56, .58), .9)
def ombres(z=0): ombre((0, 0, z), 60)
def profil(pts, y0, y1, m, parent=None, bis=.06, seg=5):                       # silhouette (x, z) extrudée entre y0 et y1, arêtes adoucies
    n = len(pts); me = bpy.data.meshes.new("p"); me.from_pydata([(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts], [], [list(range(n))[::-1], [n + i for i in range(n)]] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]); me.validate(); o = bpy.data.objects.new("p", me); S.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); b = o.modifiers.new("b", "BEVEL"); b.width = bis; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = rad(40); return fini(m, parent)
def creuse(o, *outils):
    for c in outils: b = o.modifiers.new("t", "BOOLEAN"); b.object = c; b.operation = "DIFFERENCE"; b.solver = "EXACT"; c.hide_render = True
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.convert(target="MESH"); return bpy.context.object
def rond(f, n, *a): return [f(2 * math.pi * i / n, *a) for i in range(n)]
# ---------- objets ----------
def gateau(k):                                                                 # k : 0 = un gâteau ; 1 = c'est l'ours
    glace, bleu, plat, bougie = mat("glacage", (.97, .96, .95), .38, coat=.25), mat("coulis", (.10, .42, .95), .22, coat=.8), mat("plat", (.62, .82, 1.0), .25, coat=.8), mat("bougie", (1.0, .74, .10), .4)
    cyl((0, 0, .05), .30, .10, plat, bis=.04); cyl((0, 0, .26), .09, .40, plat, bis=.02); cyl((0, 0, .50), 1.08, .075, plat, bis=.035); cyl((0, 0, .98), .86, .90, glace, bis=.16)
    n = 15; c = [cyl((0, 0, 1.40), .872, .10, bleu, bis=.045)]
    for i in range(n): a = 2 * math.pi * i / n + .1; l = .16 + .20 * abs(math.sin(i * 2.3)); x, y = .862 * math.cos(a), .862 * math.sin(a); c += [cyl((x, y, 1.38 - l / 2), .075, l, bleu, bis=.02), boule((x, y, 1.38 - l), .078, bleu)]
    soude(c, .020, 8)
    for i in range(16): a = 2 * math.pi * i / 16; boule((.90 * math.cos(a), .90 * math.sin(a), .575), .085, glace, None, (1, 1, .9))
    cyl((0, .10, 1.62), .042, .42, bougie, bis=.012); [cyl((0, .10, 1.50 + .13 * i), .0435, .035, mat("raie", (1, 1, 1), .4), bis=.005) for i in range(3)]; boule((0, .10, 1.93), .052, mat("flamme", (1.0, .55, .10), .4, emit=5), None, (.8, .8, 1.7))
    for s in (-1, 1):                                                          # oreilles de meringue qui sortent, yeux qui s'ouvrent
        z = 1.20 + .42 * k; boule((s * .56, .02, z), .23, glace, None, (1, .62, 1)); boule((s * .56, -.115, z + .01), .135, creme, None, (1, .34, 1))
        if k > .12: e = min(1, (k - .12) / .6); boule((s * .27, -.835, 1.10), .085, noir, None, (.92, .55, 1.12 * e)); boule((s * .27 - .028, -.885, 1.10 + .04 * e), .026, reflet, None, (1, 1, e)); boule((s * .50, -.71, .93), .095 * e, rose, None, (1, .5, .72))
    if k > .12: e = min(1, (k - .12) / .6); boule((0, -.885, .965), .10 * e, noir, None, (1.28, .6, .88))
def chocolat():
    brun, papier, alu = mat("chocolat", (.16, .055, .020), .30, coat=.5), mat("papier", (.08, .30, .85), .45), mat("alu", (.80, .86, .95), .22, metal=.9); g = vide((0, 0, 1.0)); g.rotation_euler = (rad(-8), rad(14), rad(-16)); boite((0, 0, .18), (1.16, .13, 1.42), brun, g, .04)
    for i in range(3):
        for j in range(4):
            if (i, j) != (2, 3): boite((-.38 + .38 * i, -.09, -.36 + .37 * j), (.34, .12, .32), brun, g, .055)
    boite((0, 0, -.52), (1.26, .22, .80), papier, g, .05); boite((0, 0, -.10), (1.24, .20, .10), alu, g, .03); boite((0, -.115, -.55), (.80, .02, .20), mat("etiq", (1, 1, 1), .5), g, .008)
    m = boule((.64, -.02, .96), .24, brun, g); t = next(o for o in g.children if o.name.startswith("Cube")); creuse(t, m); t.parent = g
def coeur():                                                                   # cœur brisé en deux morceaux
    m = mat("coeur", (1.0, .07, .26), .22, coat=.9); f = lambda a: (.056 * 16 * math.sin(a) ** 3, .056 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))); C = [f(2 * math.pi * i / 90) for i in range(91)]; Z = [(.02, .0), (-.13, .12), (.11, -.10), (-.11, -.34), (.08, -.56)]
    for s in (-1, 1):
        demi = [q for q in (C[:46] if s > 0 else C[45:])]; bord = Z if s < 0 else Z[::-1]; pts = demi + bord; pts = [q for i, q in enumerate(pts) if i == 0 or (q[0] - pts[i - 1][0]) ** 2 + (q[1] - pts[i - 1][1]) ** 2 > 1e-4]; o = profil(pts, -.20, .20, m, None, .10, 6); o.location = (s * .10, 0, 1.05 - (.05 if s > 0 else 0)); o.rotation_euler = (0, rad(s * 9), rad(-10))
def bulle():
    m = mat("bulle", (.08, .42, 1.0), .22, coat=.9); g = vide((0, 0, 1.05)); g.rotation_euler = (0, 0, rad(-14)); boite((0, 0, .06), (1.66, .42, 1.02), m, g, .20, seg=8); o = profil([(-.60, -.30), (-.18, -.36), (-.66, -.80)], -.13, .13, m, g, .05); [boule((-.42 + .42 * i, -.22, .06), .115, mat("pt", (1, 1, 1), .3, coat=.6), g, (1, .55, 1)) for i in range(3)]
def voiture(ours=None):                                                        # roule vers +x ; ours : hauteur du passager (0 = caché, 1 = bien assis)
    rouge, cuir, chrome, pneu, verre, sombre = mat("rouge", (.86, .010, .016), .16, coat=1), mat("cuir", (.93, .80, .62), .5), mat("chrome", (.88, .90, .94), .12, metal=1), mat("pneu", (.020, .020, .026), .62), mat("verre", (.75, .92, 1.0), .05, coat=1), mat("sombre", (.03, .02, .03), .7)
    c = soude([boite((0, 0, .66), (3.60, 1.50, .50), rouge, None, .22, seg=6), ovale((1.02, 0, .84), .62, (1.22, 1.14, .54), rouge), ovale((-1.26, 0, .86), .56, (.98, 1.20, .52), rouge), ovale((1.12, -.56, .72), .40, (1.42, .60, .96), rouge), ovale((-1.12, -.56, .72), .42, (1.40, .60, .98), rouge), ovale((1.12, .56, .72), .40, (1.42, .60, .96), rouge), ovale((-1.12, .56, .72), .42, (1.40, .60, .98), rouge)], .026, 12)
    c.data.materials.clear(); c.data.materials.append(rouge); t = [boite((-.18, 0, 1.12), (1.36, 1.08, 1.10), rouge, None, .20)] + [cyl((x, 0, .40), .475, 2.4, rouge, None, (math.pi / 2, 0, 0), .01) for x in (1.12, -1.12)]; c = creuse(c, *t); [setattr(p, "use_smooth", True) for p in c.data.polygons]
    boite((-.18, 0, .50), (1.60, 1.16, .30), sombre, None, .05); boite((-.62, 0, .98), (.26, 1.02, .62), cuir, None, .11, (0, rad(-12), 0)); boite((-.18, 0, .72), (.80, 1.02, .22), cuir, None, .09)
    for y in (-.54, .54): boite((-.18, y * 1.02, .985), (1.44, .09, .075), cuir, None, .035)
    for y in (-.60, .60): cyl((.55, y, 1.22), .026, .56, chrome, None, (0, rad(-26), 0), .008)
    cyl((.425, 0, 1.475), .028, 1.24, chrome, None, (math.pi / 2, 0, 0), .008); v = boite((.55, 0, 1.22), (.018, 1.18, .50), verre, None, .004, (0, rad(-26), 0)); b = bsdf(verre); b.inputs["Transmission Weight"].default_value = .96; b.inputs["Alpha"].default_value = .35
    bpy.ops.mesh.primitive_torus_add(major_radius=.17, minor_radius=.022, location=(.30, 0, 1.10), rotation=(0, rad(-64), 0)); fini(sombre)
    for x in (1.12, -1.12):
        for y in (-.60, .60): cyl((x, y, .40), .40, .30, pneu, None, (math.pi / 2, 0, 0), .09); cyl((x, y * 1.02, .40), .255, .30, chrome, None, (math.pi / 2, 0, 0), .03)
    for y in (-.52, .52): boule((1.70, y, .80), .135, mat("phare", (1, .95, .70), .15, coat=1, emit=1.3), None, (.62, 1, 1)); boule((-1.75, y, .78), .085, mat("feu", (1.0, .22, .02), .2, coat=1, emit=.8), None, (.5, 1.2, 1))
    for x in (1.80, -1.82): boite((x, 0, .47), (.12, 1.36, .13), chrome, None, .055)
    boite((0, -.79, .58), (1.30, .03, .035), chrome, None, .012); boite((-.42, -.80, .84), (.18, .04, .04), chrome, None, .015); boule((.62, -.72, 1.06), .075, chrome, None, (.6, .9, .8))
    if ours is not None: e = vide((-.26, .02, .52 - 1.05 * (1 - ours))); e.scale = (.72,) * 3; g, t, b = ours_assis(e, lunettes=True, avant=(62, 62)); t.rotation_euler = (rad(4), 0, rad(10)); g.rotation_euler = (0, 0, rad(38))
def jante(): chrome = mat("chrome", (.88, .90, .94), .16, metal=1); blanc2 = mat("jb", (.96, .95, .92), .3, coat=.6); g = vide((0, 0, 1)); cyl((0, 0, 0), .255, .06, blanc2, g, (math.pi / 2, 0, 0), .02); cyl((0, -.05, 0), .07, .08, chrome, g, (math.pi / 2, 0, 0), .02); [cyl((.155 * math.cos(a), -.032, .155 * math.sin(a)), .046, .02, pneu2, g, (math.pi / 2, 0, 0), .004) for pneu2 in [mat("trou", (.05, .05, .07), .5)] for a in rond(lambda a: a, 5)]
PERIODE = 12.0                                                                 # décor de route : se répète tous les 12 mètres
def bandeau(quel):
    palme2 = mat("palme2", (.16, .52, .22), .6); tronc, palme, cypres, mur, toit, volet, sable = mat("tronc", (.42, .24, .12), .8), mat("palme", (.10, .42, .20), .6), mat("cypres", (.045, .24, .15), .85), mat("mur", (.97, .93, .86), .8), mat("toit", (.93, .42, .20), .7), mat("volet", (.05, .34, .72), .5), mat("sable", (.96, .78, .52), .9)
    for d in (-PERIODE, 0, PERIODE):
        if quel == "loin":
            for x, r_, h, c in ((-4.6, 2.6, .52, (.52, .66, .80)), (-1.2, 3.2, .42, (.60, .74, .86)), (2.8, 2.4, .60, (.50, .64, .79)), (5.2, 1.9, .40, (.62, .76, .87))): boule((x + d, 3 + r_ * .1, -.35), r_, mat("mont", c, .95), None, (1, .5, h))
            continue
        for x, h, i in ((-4.9, 2.5, 0), (.9, 2.6, 1), (4.3, 2.2, 2)):              # palmiers
            [cyl((x + d + .16 * math.sin(k * .5 + i), 0, k * h / 9 + .1), .085 - .004 * k, h / 8, tronc, None, (0, rad(6 * math.cos(k * .5 + i)), 0), .02) for k in range(9)]; X = x + d + .16 * math.sin(4 + i)
            for k in range(10):                                                # palme : une feuille courbe, large au milieu
                a = 2 * math.pi * k / 10 + i; l = 1.0 + .18 * math.sin(3 * k); V = []; N = 10
                for u in range(N + 1):
                    f = u / N; c = Vector((X + l * f * math.cos(a), l * f * math.sin(a), h + .34 * math.sin(f * 2.4) - .78 * f * f)); w = .19 * math.sin(math.pi * min(1, .12 + .88 * f) ** .8) + .004; t = Vector((-math.sin(a), math.cos(a), 0)); V += [c + t * w - Vector((0, 0, w * .55)), c, c - t * w - Vector((0, 0, w * .55))]
                me = bpy.data.meshes.new("f"); me.from_pydata(V, [], [q for u in range(N) for q in ((3 * u, 3 * u + 1, 3 * u + 4, 3 * u + 3), (3 * u + 1, 3 * u + 2, 3 * u + 5, 3 * u + 4))]); o = bpy.data.objects.new("f", me); S.collection.objects.link(o); o.data.materials.append(palme if k % 2 else palme2); o.modifiers.new("s", "SOLIDIFY").thickness = .02
        for x, h in ((-3.3, 1.7), (-2.95, 1.35), (2.5, 1.55)): ovale((x + d, .6, h / 2), .5, (.44, .44, h), cypres)
        for x, l, h, p in ((-1.35, 1.15, 1.0, 0), (5.6, 1.0, .85, 1)):
            boite((x + d, 1.1, h / 2), (l, 1.0, h), mur, None, .05); profil([(x + d - l * .62, h - .02), (x + d + l * .62, h - .02), (x + d, h + .42)], .5, 1.7, toit, None, .04); boite((x + d - .22, .58, h * .52), (.22, .05, .34), volet, None, .02); boite((x + d + .24, .58, h * .30), (.26, .05, .58), volet, None, .02)
        boite((d, -.7, .13), (PERIODE + .02, .22, .26), mur, None, .001)
        for x in range(6): boite((d - 5 + 2 * x, -.7, .20), (.30, .30, .40), mur, None, .05)
# ---------- lieux ----------
def persp3(p, cible, f): c = camera(p, cible, f); c.data.sensor_fit = "VERTICAL"; c.data.clip_end = 400; bpy.context.view_layer.update(); return c
def bosses(o, force, taille, axe=1): t = bpy.data.textures.new("b", "CLOUDS"); t.noise_scale = taille; d = o.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = force; d.mid_level = .5
def grille(w, h, n, p, m): bpy.ops.mesh.primitive_grid_add(x_subdivisions=n, y_subdivisions=n, size=1, location=p); o = bpy.context.object; o.scale = (w, h, 1); bpy.ops.object.transform_apply(location=False, scale=True); return fini(m)
def plage(quel):
    sable, mer, ecume = mat("sable", (.98, .80, .53), .95), mat("mer", (.02, .56, .72), .12, coat=.6), mat("ecume", (.98, 1, 1), .7); persp3((0, -15.5, 3.3), (0, 0, 2.25), 50)
    lampe((-7, -9, 11), (0, 0, 0), 2.0, 3600, (1, .95, .85)); lampe((6, 2, 6), (0, 0, 0), 5, 500, (.75, .9, 1)); monde((.75, .90, 1.0), .85); f = quel == "fond"; rive = lambda x: 1.6 + .30 * math.sin(x * .55 + .4) + .12 * math.sin(x * 1.4 + 1)
    s = grille(44, 16, 260, (0, -6.0, 0), sable); bosses(s, .035, .16)
    for v in s.data.vertices: x, y = v.co.x, v.co.y - 6; v.co.z = (.07 * math.sin(x * .9 + y * .7) + .05 * math.sin(x * 1.7 - y * 1.3 + 1)) * min(1, max(0, (rive(x) - y) / 2)) + .055 * (rive(x) - y) * (1 if y > rive(x) - 1 else 0) + (.055 if y <= rive(x) - 1 else 0)
    s.visible_camera = f
    if f:
        e = grille(160, 90, 400, (0, 45.6, 0), mer)
        for v in e.data.vertices: x, y = v.co.x, v.co.y; k = min(1, max(0, (y + 44.6) / 5)); v.co.z = k * (.05 * math.sin(y * 2.2 + .5 * math.sin(x * .7)) + .03 * math.sin(x * 1.3 + y * 3.1)) - .004
        for q, l, dy in ((0, .34, -.10), (1.7, .13, .62), (3.1, .09, 1.5)): n = 240; me = bpy.data.meshes.new("ec"); bord = lambda x, c: rive(x) + dy + c * l * (.65 + .35 * math.sin(x * 2.3 + q)) + .05 * math.sin(x * 4.1 + 3 * c + q); me.from_pydata([(-14 + 28 * i / n, bord(-14 + 28 * i / n, 0), .016) for i in range(n + 1)] + [(-14 + 28 * i / n, bord(-14 + 28 * i / n, 1), .016) for i in range(n + 1)], [], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]); o = bpy.data.objects.new("ec", me); S.collection.objects.link(o); o.data.materials.append(ecume)
    L = [mat("r%d" % i, c, .6, coat=.2) for i, c in enumerate(((1.0, .74, .10), (.98, .98, .97)))]; g = vide((.55, -.9, 0)); g.rotation_euler = (rad(6), rad(-13), 0); n = 12; c = []; c.append(cyl((0, 0, 1.45), .045, 3.0, mat("mat", (.97, .97, .98), .3), g))
    for i in range(n):                                                         # toile du parasol, par quartiers
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = 9; k = 5; V = []; F = []
        for u in range(q + 1):
            for v in range(k + 1): a = a0 + (a1 - a0) * v / k; r_ = 1.85 * math.sin(u / q * 1.22) / math.sin(1.22); V.append((r_ * math.cos(a), r_ * math.sin(a), 2.95 - .95 * (1 - math.cos(u / q * 1.22)) / (1 - math.cos(1.22)) - .09 * math.sin(math.pi * v / k) * (u / q) ** 2))
        F = [(u * (k + 1) + v, u * (k + 1) + v + 1, (u + 1) * (k + 1) + v + 1, (u + 1) * (k + 1) + v) for u in range(q) for v in range(k)]; me = bpy.data.meshes.new("t"); me.from_pydata(V, [], F); o = bpy.data.objects.new("t", me); S.collection.objects.link(o); o.parent = g; o.data.materials.append(L[i % 2]); [setattr(p, "use_smooth", True) for p in me.polygons]; so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .03; c.append(o)
    c.append(boule((0, 0, 3.0), .085, L[0], g)); x = boite((-1.05, -2.5, .20), (1.15, 2.1, .05), mat("serviette", (.10, .42, .95), .85), None, .02, (0, 0, rad(16))); bosses(x, .05, .5); c.append(x)
    s1, s2 = mat("seau", (1.0, .74, .10), .35, coat=.5), mat("etoile", (1.0, .52, .22), .7); c.append(cyl((1.75, -3.0, .34), .26, .46, s1, bis=.05))
    for o in c: o.visible_camera = not f                                       # sur le fond, on ne garde que leur ombre
def nuage_ours(): m = mat("nuage", (1, 1, 1), .95, emit=.10); soude([ovale((0, 0, 1.0), .56, (1.15, .9, .92), m), ovale((-.46, 0, 1.46), .22, m=m), ovale((.46, 0, 1.46), .22, m=m), ovale((-.85, .05, .66), .34, (1.3, 1, .8), m), ovale((.88, .05, .64), .36, (1.35, 1, .8), m), ovale((.1, -.1, .60), .42, (1.7, 1, .75), m), ovale((0, -.42, .92), .20, (1.2, 1, .8), m)], .030, 16)
def lit(ferme):
    drap, bois, oreiller, couv = mat("drap", (.30, .40, .72), .9), mat("bois", (.050, .026, .055), .5, coat=.3), mat("oreiller", (.42, .55, .90), .9), mat("couv", (.010, .026, .13), .9); bsdf(couv).inputs["Sheen Weight"].default_value = .25
    persp3((0, -4.5, 6.75), (0, 1.15, 2.2), 50); lampe((-3.6, -2.4, 7.0), (0, .8, 1.0), 1.1, 980, (.80, .89, 1.0)); lampe((4.2, -2, 2.6), (0, .6, 1.0), 1.6, 130, (1.0, .62, .34)); monde((.07, .11, .34), .40); boite((0, 3.4, 3), (16, .2, 12), mat("mur", (.035, .055, .19), .9), None, .01)
    boite((0, 0, .30), (5.4, 6.4, .7), drap, None, .22); boite((0, 2.75, 1.05), (5.8, .28, 2.3), bois, None, .12)
    for x in (-1.80, 1.80): o = boite((x, 1.62, .98), (2.5, 1.5, .62), oreiller, None, .30, (rad(24), 0, rad(-3 * x)), 8); bosses(o, .10, .9)
    e = vide((.0, .95, .62)); g, t, b = ours_assis(e, ferme, avant=(18, 18), leve=(14, 14)); g.rotation_euler = (rad(-52), 0, 0); g.location = (0, .1, -.55); e.scale = (1.12,) * 3; t.rotation_euler = (rad(14), 0, rad(4))
    c = grille(5.7, 4.6, 150, (0, -1.55, .98), couv); so = c.modifiers.new("so", "SOLIDIFY"); so.thickness = .10
    for v in c.data.vertices: x, y = v.co.x, v.co.y; v.co.z = .52 * math.exp(-(x / 1.05) ** 2) * (1 if y > -.6 else math.exp(-((y + .6) / 1.3) ** 2)) + .07 * math.sin(x * 2.1 + y * 1.3) * math.exp(-(x / 3) ** 2) + .035 * math.sin(x * 5.2 - y * 2.4) - .9 * max(0, abs(x) - 2.55)
    r_ = grille(5.72, .62, 90, (0, .60, 1.06), oreiller); [setattr(v.co, "z", .52 * math.exp(-(v.co.x / 1.05) ** 2) + .07 * math.sin(v.co.x * 2.1 + 2.6) * math.exp(-(v.co.x / 3) ** 2) + .035 * math.sin(v.co.x * 5.2 - 5.2)) for v in r_.data.vertices]; so = r_.modifiers.new("so", "SOLIDIFY"); so.thickness = .10
# ---------- liste des images : nom -> (largeur, hauteur, transparent, échantillons, montage) ----------
def pose(f, larg=2.9, pente=9, cz=1.0): return lambda: (eclairage(), ortho((0, 0, cz) if cz else (0, -.0608, .6158), larg, pente), f())
def tourne(a, **k): g, t, b = ours_assis(**k); g.rotation_euler = (0, 0, rad(a)); return g, t, b
def tete_seule(a): g, t, b = ours_assis(); t.rotation_euler = (0, 0, rad(a)); [setattr(o, "hide_render", True) for o in g.children if o.type == "MESH"]; [setattr(o, "hide_render", True) for q in b for o in q.children]
def pattes(): [poils(soude([ovale((s * .44, -.50, 1.06), .17, (1, .9, .95)), ovale((s * .44, -.52, .96), .15, (1.05, .8, 1.0))]), 9000) for s in (-1, 1)]; [ovale((s * .44 + dx, -.655, .905 + dz), .030, (1, .5, 1), creme) for s in (-1, 1) for dx, dz in ((-.075, 0), (0, -.018), (.075, 0))]
def glisse(a):                                                                 # à plat ventre, vers +x
    o = soude([ovale((0, 0, .46), .50, (1.55, .98, .84)), ovale((.62, 0, .52), .40, (1, 1, .88)), ovale((-.92, -.26, .26), .20, (1.55, .9, .8)), ovale((-.92, .26, .26), .20, (1.55, .9, .8)), ovale((-1.20, -.26, .30), .165, (.8, 1, 1.15)), ovale((-1.20, .26, .30), .165, (.8, 1, 1.15)), ovale((-.78, 0, .66), .12)]); poils(o, 64000)
    for s in (-1, 1): p = soude([ovale((.80, s * .42, .34), .19, (1.5, .9, .85)), ovale((1.08, s * .47, .26), .175, (1.4, 1, .8))]); poils(p, 12000)
    t = tete(None); t.location = (.98, -.04, .86); t.rotation_euler = (rad(-4), rad(-6), rad(a))
L = {}
for i in range(25): L[f"assis_{i:02d}"] = (900, 900, 1, 24, pose(lambda i=i: tourne(-42 + 3.5 * i)))
for i in range(4): L[f"leve_{i}"] = (900, 900, 1, 24, pose(lambda i=i: tourne(6, leve=(4, (14, 34, 56, 79)[i]))))
for i in range(6): L[f"coucou_{i}"] = (900, 900, 1, 24, pose(lambda i=i: tourne(6, leve=(4, 100 + 11 * i))))
for i in range(9): L[f"lunettes_{i}"] = (900, 900, 1, 24, pose(lambda i=i: tourne(-14 + 3.5 * i, lunettes=True))); L[f"cravate_{i}"] = (900, 900, 1, 24, pose(lambda i=i: tourne(0, cravate=True)[1].__setattr__("rotation_euler", (0, 0, rad(-20 + 5 * i))))); L[f"cache_{i}"] = (900, 900, 1, 24, pose(lambda i=i: tete_seule(-24 + 6 * i)))
L["clin"] = (900, 900, 1, 24, pose(lambda: tourne(0, ferme=1))); L["pattes"] = (900, 900, 1, 24, pose(pattes)); L["glisse"] = (1100, 700, 1, 24, pose(lambda: glisse(48), 3.6, 9, .62)); L["gros"] = (2000, 2000, 1, 20, pose(lambda: tourne(6)))
L["macro"] = (1080, 1920, 1, 16, pose(lambda: tourne(6), .651, 9, None))                 # la fourrure de « gros », vue 9,5 fois plus près : première image du film
L["place_0"] = (900, 900, 1, 24, pose(lambda: tourne(4), 2.9, 32, .9)); L["place_1"] = (900, 900, 1, 24, pose(lambda: tourne(-16, leve=(118, 118)), 2.9, 32, .9))
O = {f"gateau_{k}": (900, 900, 1, 24, pose(lambda k=k: gateau(k / 6), 2.7, 12, 1.05)) for k in range(7)}
O.update(chocolat=(700, 700, 1, 24, pose(chocolat, 2.5)), coeur=(700, 700, 1, 24, pose(coeur, 2.5)), bulle=(700, 700, 1, 24, pose(bulle, 2.5)), jante=(300, 300, 1, 24, pose(jante, .60)), nuage=(900, 700, 1, 20, pose(nuage_ours, 3.2)), voiture=(1500, 1000, 1, 32, pose(voiture, 4.5, 9, 1.05)), voiture_p=(1500, 1000, 1, 32, pose(voiture, 4.5, 32, .8)))
for k in range(7): O[f"passager_{k}"] = (1500, 1000, 1, 28, pose(lambda k=k: voiture(k / 6), 4.5, 9, 1.05))
for q in ("loin", "pres"): O[q] = (3600, 1050, 1, 20, pose(lambda q=q: bandeau(q), PERIODE, 9, 1.55))
X = dict(plage=(1080, 1920, 1, 32, lambda: plage("fond")), parasol=(1080, 1920, 1, 32, lambda: plage("devant")), lit_0=(1080, 1920, 0, 40, lambda: lit(0)), lit_1=(1080, 1920, 0, 40, lambda: lit(1)))
if __name__ == "__main__":
    T = {"ours": L, "objets": O, "lieux": X}[quoi]; noms = [n for n in T if not seuls or n in seuls][part::parts]
    for n in noms:
        w, h, tr, ech, f = T[n]
        if os.path.exists(f"{dossier}/{n}.png") or os.path.exists(f"{dossier}/{n}.jpg"): continue
        for c in (bpy.data.objects, bpy.data.meshes, bpy.data.particles, bpy.data.lights, bpy.data.cameras, bpy.data.textures): [c.remove(o) for o in list(c)]      # table rase, matières gardées
        debut(ech, 5, bool(tr), w, h, int(os.environ.get("FILS", 1))); R.resolution_percentage = PC; f(); sauve(f"{dossier}/{n}.{'png' if tr else 'jpg'}"); top(n)
