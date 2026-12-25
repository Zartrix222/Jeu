"""Objets 3D du film « lapin » (Blender Cycles).
  python lapin3d.py decor dossier [taille %]        théâtre : rideau, table, chapeau, boule de cristal, baguette
  python lapin3d.py devant dossier [taille %]       l'avant du chapeau seul, même caméra, fond transparent (le lapin se glisse entre les deux)
  python lapin3d.py lapin dossier part parts        lapin : 13 vues de face à profil, plus un bond (fond transparent)
Ensuite : python lapin_images.py dossier"""
import json, math, os, sys
from blend import *
from bpy_extras.object_utils import world_to_camera_view as ecran
quoi, dossier = sys.argv[1], sys.argv[2]; os.makedirs(dossier, exist_ok=True)
PENTE, DIST, LARG = math.radians(16), 17, 5.0; HX, HY = -1.38, .10             # caméra ; place du chapeau
def vue(cible, larg, d=DIST): c = camera((cible[0], cible[1] - d * math.cos(PENTE), cible[2] + d * math.sin(PENTE)), cible, 36 * d / larg); c.data.sensor_fit = "HORIZONTAL"; c.data.clip_end = 200; bpy.context.view_layer.update(); return c
def tore(p, r, e, m, parent=None, rot=(0, 0, 0)): bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=e, major_segments=96, minor_segments=18, location=p, rotation=rot); return fini(m, parent)
def eclairage(f=1.0): lampe((-4.2, -6.5, 8.5), (0, .3, 1.2), 3.6, 1250 * f, (1, .95, .88)); lampe((5.5, -3, 4.5), (0, 1, 1), 4, 300 * f, (1, .62, .50)); monde((.85, .78, 1.0), .34)
def surface(nom, f, nu, nv, m):                                                # surface réglée (u, v) -> point, lissée
    me = bpy.data.meshes.new(nom); v = [f(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; me.from_pydata(v, [], [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)])
    o = bpy.data.objects.new(nom, me); S.collection.objects.link(o); o.data.materials.append(m); [setattr(p, "use_smooth", True) for p in me.polygons]; return o
def chapeau(devant=False):                                                     # posé à l'envers, ouvert vers le haut ; devant=True : seulement la moitié face caméra
    noir, ruban = mat("feutre", (.018, .014, .035), .42, coat=.25), mat("ruban", (1.0, .52, .05), .35, coat=.4); a0, a1 = (math.pi, 2 * math.pi) if devant else (0, 2 * math.pi)
    P = [(.0, .02), (.40, .02), (.445, .06), (.452, .12), (.47, .50), (.50, .86), (.53, .93), (.66, .965), (.76, .99), (.785, 1.015), (.76, 1.03), (.65, 1.00), (.52, .965), (.485, .90), (.455, .50), (.43, .10), (.0, .08)]      # profil tourné
    def tour(u, v): k = v * (len(P) - 1); i = min(int(k), len(P) - 2); f = k - i; r, z = (P[i][q] * (1 - f) + P[i + 1][q] * f for q in (0, 1)); a = a0 + (a1 - a0) * u; b = 1 + .03 * math.cos(2 * a) if r > .55 else 1; return (HX + r * b * math.cos(a), HY + r * b * math.sin(a), z + (.05 * math.cos(2 * a) if r > .6 else 0) * (r - .6) * 4)
    surface("chapeau", tour, 96 if devant else 160, 96, noir)
    surface("ruban", lambda u, v: (HX + (.489 + .012 * v) * math.cos(a0 + (a1 - a0) * u), HY + (.489 + .012 * v) * math.sin(a0 + (a1 - a0) * u), .66 + .17 * v - .0), 160, 4, ruban).scale = (1, 1, 1)
if quoi in ("decor", "devant"):
    pc = int(sys.argv[3]) if len(sys.argv) > 3 else 100; debut(48 if pc == 100 else 14, 5, quoi == "devant", 1620, 2880, 2); R.resolution_percentage = pc; eclairage(); cam = vue((0, 0, 2.28), LARG)
    if quoi == "decor":
        velours, or_, nappe, bois = mat("velours", (.36, .012, .05), .62), mat("or", (1.0, .50, .07), .28, metal=.65), mat("nappe", (.035, .025, .16), .8), mat("bois", (.02, .015, .03), .3, coat=.6)
        for n in (velours, nappe): next(x for x in n.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Sheen Weight"].default_value = .5
        pli = lambda x: .20 * math.sin(x * 4.6) + .07 * math.sin(x * 9.9 + 1.2) + .05 * math.sin(x * 2.1 + .5)
        surface("rideau", lambda u, v: (-7 + 14 * u, 3.1 + pli(-7 + 14 * u) * (.75 + .35 * (1 - v)), -4 + 13 * v), 1400, 6, velours)
        def feston(x0, l):                                                      # lambrequin : drapé et frange dorée
            def f(u, v): c = 1 - (2 * u - 1) ** 2; return (x0 + l * u, 2.55 - .22 * math.sin(math.pi * v) - .10 * math.sin(v * 22) * c, 6.78 - (.40 + .62 * c) * v)
            surface("feston", f, 60, 80, velours); surface("frange", lambda u, v: (x0 + l * u, 2.50 + .02 * math.sin(u * 260), 6.78 - (.40 + .62 * (1 - (2 * u - 1) ** 2)) - .11 * v), 900, 2, or_)
        [feston(-4.0 + 1.6 * i, 1.6) for i in range(5)]
        boite((0, .10, -.10), (5.6, 2.5, .20), nappe, bis=.05); surface("jupe", lambda u, v: (-2.9 + 5.8 * u, -1.15 - .05 * math.sin((-2.9 + 5.8 * u) * 7) * (1 - v) - .02, -4.0 + 3.95 * v), 700, 4, nappe)
        surface("galon", lambda u, v: (-2.9 + 5.8 * u, -1.225, -.30 + .13 * v), 4, 2, or_)
        etoile = mat("etoile", (1.0, .56, .10), .35, metal=.4)
        for k, (x, z, r) in enumerate(((-1.75, -.78, .13), (-.95, -1.25, .08), (-.35, -.72, .10), (.45, -1.20, .13), (1.10, -.74, .08), (1.80, -1.12, .11), (-1.45, -1.62, .09), (.02, -1.66, .08), (1.30, -1.70, .10))):
            v = [(x + (r if i % 2 == 0 else r * .42) * math.sin(math.pi * i / 5 + k), -1.245, z + (r if i % 2 == 0 else r * .42) * math.cos(math.pi * i / 5 + k)) for i in range(10)]; me = bpy.data.meshes.new("e"); me.from_pydata(v, [], [list(range(10))]); o = bpy.data.objects.new("e", me); S.collection.objects.link(o); o.data.materials.append(etoile)
        chapeau()
        bx, by = 1.42, .25; tore((bx, by, .07), .34, .07, or_); cyl((bx, by, .13), .25, .14, or_, bis=.03); tore((bx, by, .24), .27, .045, or_)       # boule de cristal
        cristal = mat("cristal", (.34, .16, .95), .06, coat=1.0); b = next(x for x in cristal.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); nt = cristal.node_tree; t = nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 2.4; t.inputs["Distortion"].default_value = 2.2; r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[0].color = (.05, .02, .30, 1); r.color_ramp.elements[1].position = .72; r.color_ramp.elements[1].color = (.75, .30, 1.0, 1)
        co = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(co.outputs["Object"], t.inputs["Vector"]); nt.links.new(t.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"]); nt.links.new(r.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .55; boule((bx, by, .74), .48, cristal)
        cyl((.10, -.62, .045), .042, 1.10, bois, None, (0, math.pi / 2, .16), .01); d = Vector((math.cos(.16), math.sin(.16), 0)); [cyl(Vector((.10, -.62, .045)) + d * s * .50, .0435, .16, mat("bout", (.95, .92, .86), .3, coat=.5), None, (0, math.pi / 2, .16), .01) for s in (-1, 1)]      # baguette
        P = lambda x, y, z: [round(ecran(S, cam, Vector((x, y, z))).x * 1080, 2), round((1 - ecran(S, cam, Vector((x, y, z))).y) * 1920, 2)]
        json.dump(dict(chapeau=P(HX, HY, 0), bord=P(HX, HY, 1.0), sol=[P(x, HY - .35, 0) for x in (-2, 0, 2)], unite=round(P(1, HY, 0)[0] - P(0, HY, 0)[0], 2), uniteDevant=round(P(1, HY - .35, 0)[0] - P(0, HY - .35, 0)[0], 2), table=P(0, 1.35, 0)[1]), open(f"{dossier}/repere_decor.json", "w"))
    else: chapeau(True)
    sauve(f"{dossier}/{quoi}.png" if pc == 100 else f"{dossier}/essai_{quoi}.png")
else:
    part, parts = int(sys.argv[3]), int(sys.argv[4]); seuls = sys.argv[5:]; debut(32, 4, True, 900, 900); eclairage(); cam = vue((0, 0, .85), 2.25); G = {n: vide() for n in ("assis", "bond")}
    poil, rose, noir, reflet, noeud = mat("poil", (.93, .90, .88), .75), mat("rose", (1.0, .36, .42), .6), mat("noir", (.02, .013, .05), .15, coat=1), mat("reflet", (1, 1, 1), .3, emit=1.5), mat("noeud", (1.0, .45, .02), .35, coat=.5)
    next(x for x in poil.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Sheen Weight"].default_value = .35
    def oeuf(g, p, r, e=(1, 1, 1), m=poil, rot=(0, 0, 0)): o = boule(p, r, m, g, e); o.rotation_euler = rot; return o
    def tete(g, x, z, arriere=0):                                             # le lapin regarde vers +x ; arriere : oreilles couchées par la vitesse
        oeuf(g, (x, 0, z), .30, (1.06, .97, .95)); [oeuf(g, (x + .235, s * .075, z - .085), .105, (1, .95, .85)) for s in (-1, 1)]; oeuf(g, (x + .325, 0, z - .015), .034, (.6, 1.25, .85), rose)
        for s in (-1, 1):
            oeuf(g, (x + .215, s * .178, z + .055), .052, (.8, .8, 1.2), noir); oeuf(g, (x + .245, s * .197, z + .083), .016, (1, 1, 1), reflet); a = -arriere * 1.15 - .06; w = (s * -.13, a, 0); l = .46
            c = Vector((x - .03, s * .125, z + .24)) + Vector((math.sin(a) * l * .8, s * .06, math.cos(a) * l * .8)); oeuf(g, c, .115, (.42, .95, 3.4), poil, w); oeuf(g, c + Vector((.030 * math.cos(a), 0, -.030 * math.sin(a))), .075, (.42, .95, 3.7), rose, w)
        oeuf(g, (x + .11, 0, z - .30), .06, (.9, 1, 1), noeud); [oeuf(g, (x + .11, s * .12, z - .30), .085, (.55, 1.15, .95), noeud) for s in (-1, 1)]
    g = G["assis"]; oeuf(g, (-.10, 0, .40), .38, (1.12, .88, .98)); oeuf(g, (.12, 0, .46), .27); oeuf(g, (-.56, 0, .33), .135); tete(g, .24, .90)
    [(oeuf(g, (-.20, s * .24, .30), .27, (1.08, .62, 1)), oeuf(g, (.06, s * .27, .07), .095, (2.1, .9, .72)), oeuf(g, (.32, s * .13, .20), .085, (1, .9, 2.2))) for s in (-1, 1)]
    b = G["bond"]; oeuf(b, (-.05, 0, .62), .33, (1.45, .86, .88), rot=(0, -.18, 0)); oeuf(b, (.26, 0, .70), .25); oeuf(b, (-.58, 0, .62), .13); tete(b, .52, .98, .75)
    [(oeuf(b, (-.42, s * .20, .52), .20, (1.5, .62, .9), rot=(0, -.6, 0)), oeuf(b, (-.74, s * .22, .28), .085, (2.3, .9, .75), rot=(0, -.75, 0)), oeuf(b, (.62, s * .13, .52), .08, (2.3, .9, .9), rot=(0, .35, 0))) for s in (-1, 1)]
    taches = [("bond", "bond", 0)] + [(f"lapin_{i:02d}", "assis", -90 * i / 12) for i in range(13)]; json.dump(dict(pied=[round(ecran(S, cam, Vector((0, 0, 0))).x, 4), round(1 - ecran(S, cam, Vector((0, 0, 0))).y, 4)], unite=round(ecran(S, cam, Vector((1, 0, 0))).x - .5, 4)), open(f"{dossier}/repere_lapin.json", "w"))
    for nom, groupe, tour in [t for t in taches if not seuls or t[0] in seuls][part::parts]:
        for n, v in G.items():
            for o in v.children: o.hide_render = n != groupe
        G[groupe].rotation_euler = (0, 0, math.radians(tour)); sauve(f"{dossier}/{nom}.png")
