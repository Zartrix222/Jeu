"""Objets 3D du film « canard » (Blender Cycles).
  python canard3d.py decor dossier <avant|apres> <bleu|vert> [taille %]     le décor complet, sans gobelets : quatre images fondues par le film
  python canard3d.py objets dossier part parts                             gobelet rouge et violet, balle, canard (13 vues), gorille (fond transparent)
Ensuite : python canard_images.py dossier"""
import json, math, os, sys
from blend import *
from bpy_extras.object_utils import world_to_camera_view as ecran
quoi, dossier = sys.argv[1], sys.argv[2]; os.makedirs(dossier, exist_ok=True)
PENTE, DIST, LARG = math.radians(27), 16, 4.7                      # caméra : plongée, distance, largeur vue au niveau des gobelets
CREME, ENCRE, BLANC = (.92, .82, .68), (.02, .013, .05), (.95, .92, .88)
def vue(cible, larg, d=DIST): c = camera((cible[0], cible[1] - d * math.cos(PENTE), cible[2] + d * math.sin(PENTE)), cible, 36 * d / larg); c.data.sensor_fit = "HORIZONTAL"; c.data.clip_end = 200; bpy.context.view_layer.update(); return c
def tore(p, r, e, m, parent=None, rot=(0, 0, 0)): bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=e, major_segments=72, minor_segments=16, location=p, rotation=rot); return fini(m, parent)
def disque(p, r, m, ep=.02, parent=None): return cyl(p, r, ep, m, parent, (math.pi / 2, 0, 0), .004)
def eclairage(f=1.0): lampe((-4.5, -6, 8.5), (0, .5, .5), 5, 1150 * f); lampe((5, -3, 5), (0, 1, 1), 4, 260 * f, (1, .72, .55)); monde((.80, .84, 1.0), .42)
if quoi == "decor":
    apres, vert, pc = sys.argv[3] == "apres", sys.argv[4] == "vert", int(sys.argv[5]) if len(sys.argv) > 5 else 100
    debut(40 if pc == 100 else 12, 4, False, 1296, 2304, 1 if pc == 100 else 2); R.resolution_percentage = pc; eclairage(); cam = vue((0, 0, 1.70), LARG)
    mur = mat("mur", (.02, .20, .085) if vert else (.035, .10, .46), .75); boite((0, 3.0, 2), (30, .3, 24), mur, bis=.01)
    bois, terre, plante, noir, blanc = mat("bois", (.50, .24, .10), .5, coat=.2), mat("terre", (.72, .20, .07), .6), mat("plante", (.05, .33, .10), .45, coat=.2), mat("noir", ENCRE, .4), mat("blanc", BLANC, .4, coat=.3)
    nappe = mat("nappe", CREME, .8); boite((0, -7.6, -.25), (24, 19, .5), nappe, bis=.12)                       # bord arrière de la table à y = 1,9
    if apres:
        n = nappe.node_tree; b = next(x for x in n.nodes if x.type == "BSDF_PRINCIPLED"); g, k = n.nodes.new("ShaderNodeNewGeometry"), n.nodes.new("ShaderNodeTexChecker"); m = n.nodes.new("ShaderNodeMapping"); m.inputs["Location"].default_value = (.35, .0, .37)
        k.inputs["Scale"].default_value = 1.43; k.inputs["Color1"].default_value = (*CREME, 1); k.inputs["Color2"].default_value = (.86, .27, .16, 1); n.links.new(g.outputs["Position"], m.inputs["Vector"]); n.links.new(m.outputs["Vector"], k.inputs["Vector"]); n.links.new(k.outputs["Color"], b.inputs["Base Color"])
    Y = 2.85                                                                                                    # face du mur
    cx, cz = -1.12, 1.95; boite((cx, Y - .05, cz), (1.75, .12, 1.95), bois, bis=.04); ciel = mat("ciel", (.05, .035, .20) if apres else (1.0, .46, .16), .7); boite((cx, Y - .115, cz), (1.50, .03, 1.70), ciel, bis=.004)
    y = Y - .14; astre = (cx + .12, y, cz + .28)
    if apres:
        disque(astre, .36, mat("lune", (1, .93, .74), .5, emit=.25)); disque((astre[0] + .19, y - .012, astre[2] + .10), .33, ciel); [disque((cx + a, y, cz + b), r, blanc) for a, b, r in ((-.52, .62, .028), (-.40, .22, .02), (.56, -.02, .024), (-.10, .72, .018), (.60, .68, .03))]
    else: disque(astre, .36, mat("soleil", (1, .80, .10), .5, emit=.35))
    def colline(dx, l, h, col, dy):                                                                             # demi-ellipse coupée au bas du tableau
        N = 40; v = [(cx + dx + l * math.cos(math.pi * i / N), y - dy, cz - .85 + h * math.sin(math.pi * i / N)) for i in range(N + 1)]; v = [(min(cx + .75, max(cx - .75, a)), b, c) for a, b, c in v]; me = bpy.data.meshes.new("c"); me.from_pydata(v, [], [list(range(N + 1))]); o = bpy.data.objects.new("c", me); S.collection.objects.link(o); o.data.materials.append(col)
    colline(-.35, .75, .62, mat("c1", (.10, .09, .32) if apres else (.80, .17, .10), .8), .008); colline(.42, .80, .48, mat("c2", (.045, .04, .17) if apres else (.42, .05, .09), .8), .016)
    ex, ez = 1.12, .98; boite((ex, Y - .27, ez), (1.62, .54, .09), bois, bis=.02); [boite((ex + d, Y - .12, ez - .16), (.07, .22, .26), bois, bis=.015) for d in (-.55, .55)]
    px_, py, pz = ex + .22, Y - .28, ez + .045; bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=.17, radius2=.23, depth=.32, location=(px_, py, pz + .16)); fini(terre); tore((px_, py, pz + .32), .225, .032, terre); cyl((px_, py, pz + .315), .20, .02, mat("sol", (.09, .04, .02), .9))
    def branche(p, r, h, k=1):
        for i in range(12): a = 2 * math.pi * i / 12; o = boule((p[0] + r * .52 * math.cos(a), p[1] + r * .52 * math.sin(a), p[2] + h / 2), 1, plante, None, (r * .52, r * .52, h / 2))
    if apres:
        branche((px_, py, pz + .26), .175, 1.02); [(branche((px_ + s * .27, py, pz + z), .095, .46), boule((px_ + s * .19, py, pz + z + .10), .075, plante, None, (1.6, 1, 1))) for s, z in ((-1, .50), (1, .66))]
        fleur = mat("fleur", (1.0, .16, .36), .5); [boule((px_ + .075 * math.cos(a), py - .02 + .05 * math.sin(a), pz + 1.30), .06, fleur, None, (1, .8, .7)) for a in [2 * math.pi * i / 6 for i in range(6)]]; boule((px_, py - .03, pz + 1.33), .04, mat("coeur", (1, .7, .1), .5))
    else: branche((px_, py, pz + .26), .155, .46)
    boite((ex - .46, py, pz + .055), (.52, .36, .11), mat("livre1", (.95, .62, .10), .6), bis=.02); boite((ex - .44, py, pz + .155), (.44, .32, .09), mat("livre2", (.86, .84, .80), .6), bis=.02, rot=(0, 0, .12))      # rien ne change ici
    hx, hz = 1.30, 2.86; tore((hx, Y - .06, hz), .37, .055, mat("cadran", (.90, .10, .07), .35, coat=.4), None, (math.pi / 2, 0, 0)); disque((hx, Y - .05, hz), .37, blanc, .05)
    for i in range(12): a = math.pi * i / 6; boite((hx + .30 * math.sin(a), Y - .08, hz + .30 * math.cos(a)), (.018 if i % 3 else .03, .012, .05 if i % 3 else .075), noir, bis=.003, rot=(0, a, 0))
    def aiguille(a, l, e): a = math.radians(a); boite((hx + l / 2 * math.sin(a), Y - .095, hz + l / 2 * math.cos(a)), (e, .014, l), noir, bis=.005, rot=(0, a, 0))
    h, mi = (7, 25) if apres else (10, 10); aiguille(30 * h + mi / 2, .17, .042); aiguille(6 * mi, .26, .028); disque((hx, Y - .11, hz), .032, noir)
    def boites(**zones): return {n: [round(f(x), 4) for f, x in zip((min, max, min, max), ([ecran(S, cam, Vector(p)).x for p in pts], [ecran(S, cam, Vector(p)).x for p in pts], [1 - ecran(S, cam, Vector(p)).y for p in pts], [1 - ecran(S, cam, Vector(p)).y for p in pts]))] for n, pts in zones.items()}
    coins = lambda x0, x1, z0, z1, y=Y: [(x0, y, z0), (x1, y, z0), (x0, y, z1), (x1, y, z1)]
    P = lambda x, y, z: [round(ecran(S, cam, Vector((x, y, z))).x * 1080, 2), round((1 - ecran(S, cam, Vector((x, y, z))).y) * 1920, 2)]
    json.dump(dict(zones=boites(tableau=coins(cx - 1.0, cx + 1.0, cz - 1.1, cz + 1.1), horloge=coins(hx - .5, hx + .5, hz - .5, hz + .5), cactus=coins(px_ - .52, px_ + .52, pz + .2, pz + 1.5), nappe=coins(-3, 3, .02, .02, 1.9)),
                   sol=[[P(x, y, 0) for x in (-1.35, 0, 1.35)] for y in (-.9, 0, .9, 1.2)], unite=[round(P(1, y, 0)[0] - P(0, y, 0)[0], 2) for y in (-.9, 0, .9, 1.2)]), open(f"{dossier}/repere_{'apres' if apres else 'avant'}.json", "w"))
    sauve(f"{dossier}/decor_{'apres' if apres else 'avant'}_{'vert' if vert else 'bleu'}.png" if pc == 100 else f"{dossier}/essai_{'apres' if apres else 'avant'}_{'vert' if vert else 'bleu'}.png")
else:
    part, parts = int(sys.argv[3]), int(sys.argv[4]); seuls = sys.argv[5:]
    debut(32, 4, True, 900, 900); eclairage(); cam = vue((0, 0, .85), 2.25); G = {n: vide() for n in ("gobelet", "balle", "canard", "gorille")}
    noir, reflet, creme = mat("noir", ENCRE, .15, coat=1), mat("reflet", (1, 1, 1), .3, emit=1.5), mat("creme", (.95, .86, .74), .4, coat=.4)
    g = G["gobelet"]; robe = mat("robe", (.80, .022, .03), .28, coat=.7); bpy.ops.mesh.primitive_cone_add(vertices=128, radius1=.50, radius2=.385, depth=1.12, location=(0, 0, .57)); o = bpy.context.object; b = o.modifiers.new("b", "BEVEL"); b.width = .05; b.segments = 6; b.limit_method = "ANGLE"; fini(robe, g)
    tore((0, 0, .045), .505, .045, robe, g); tore((0, 0, 1.125), .335, .028, robe, g); [tore((0, 0, z), .50 - .115 * (z / 1.12) - .010, .016, creme, g) for z in (.78, .88)]
    boule((0, 0, .21), .21, mat("balle", (1.0, .045, .24), .3, coat=.7), G["balle"])
    c = G["canard"]; jaune, bec = mat("jaune", (1.0, .60, .015), .32, coat=.5), mat("bec", (1.0, .19, .015), .35, coat=.4); P = lambda p, r, e=(1, 1, 1), m=jaune: boule(p, r, m, c, e)       # le canard regarde vers +x
    P((-.05, 0, .42), .44, (1.22, .92, .92)); P((-.52, 0, .60), .17, (1.3, .8, .9)); P((-.68, 0, .72), .09, (1.3, .8, .9)); P((.25, 0, .96), .33); P((.12, 0, .68), .27)
    [P((-.10, s * .37, .46), .22, (1.35, .42, .85)) for s in (-1, 1)]; P((.58, 0, .90), .13, (1.35, 1.05, .36), bec); P((.56, 0, .845), .105, (1.2, .95, .32), bec); [(P((.25 + .262, s * .182, 1.055), .062, (.9, .9, 1.25), noir), P((.25 + .302, s * .204, 1.085), .018, (1, 1, 1), reflet)) for s in (-1, 1)]; P((.20, 0, 1.29), .06, (1.5, .6, 1.2)); P((.12, 0, 1.31), .045, (1.7, .6, 1))
    k = G["gorille"]; poil, peau = mat("poil", (.045, .032, .075), .7), mat("peau", (.20, .14, .22), .5, coat=.2); Q = lambda p, r, e=(1, 1, 1), m=poil: boule(p, r, m, k, e)                 # le gorille regarde vers -y
    Q((0, 0, .50), .52, (1.05, .85, 1.0)); [(Q((s * .52, -.05, .42), .20, (.9, .95, 1.9)), Q((s * .56, -.12, .10), .17, (1, 1.1, .75), peau), Q((s * .35, .0, 1.27), .10, (.6, .8, 1), peau)) for s in (-1, 1)]; Q((0, -.06, 1.24), .36, (1, .95, 1.02)); Q((0, -.33, 1.10), .20, (1.12, .75, .82), peau); Q((0, -.30, 1.33), .19, (1.35, .62, .62), peau); Q((0, -.40, .55), .30, (1, .45, 1), peau)
    [(Q((s * .115, -.405, 1.335), .042, (1, .7, 1.2), noir), Q((s * .115 - .012, -.437, 1.355), .013, (1, 1, 1), reflet), Q((s * .05, -.485, 1.13), .020, (1, .6, .8), noir)) for s in (-1, 1)]
    taches = [("gobelet_rouge", "gobelet", 0), ("gobelet_violet", "gobelet", 0), ("balle", "balle", 0), ("gorille", "gorille", -12)] + [(f"canard_{i:02d}", "canard", -90 * i / 12) for i in range(13)]
    json.dump(dict(pied=[round(ecran(S, cam, Vector((0, 0, 0))).x, 4), round(1 - ecran(S, cam, Vector((0, 0, 0))).y, 4)], unite=round((ecran(S, cam, Vector((1, 0, 0))).x - .5), 4)), open(f"{dossier}/repere_objets.json", "w"))
    for nom, groupe, tour in [t for t in taches if not seuls or t[0] in seuls][part::parts]:
        for n, v in G.items():
            for o in v.children: o.hide_render = n != groupe
        G[groupe].rotation_euler = (0, 0, math.radians(tour)); next(x for x in robe.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.16, .045, .62, 1) if nom.endswith("violet") else (.80, .022, .03, 1); sauve(f"{dossier}/{nom}.png")
