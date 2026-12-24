"""Objets 3D du film « domino » (Blender Cycles).
  python domino3d.py chaine dossier part parts [de à]      chaque domino renverse le suivant, 1,5 fois plus grand ; la caméra recule en même temps
  python domino3d.py ampoule dossier part parts            40 positions de manivelle, éteinte (off) puis allumée (on)
  python domino3d.py petit dossier part parts              le petit domino, 21 vues de -12,5° à +12,5°
  python domino3d.py faces dossier part parts              les huit autres dominos, une vue chacun
Ensuite : python domino_images.py dossier   (range tout dans assets/domino/)"""
import json, math, os, sys
from blend import *
quoi, dossier, part, parts = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(dossier, exist_ok=True)
BLANC, ENCRE, ORANGE = (.93, .90, .86), (.022, .015, .05), (1.0, .125, .012)
P6 = [(1, 1), (2, 1), (3, 2), (5, 4), (2, 6), (6, 3), (4, 5), (6, 6)]                 # points de chaque domino
N, K, EP, LA, DUREE = 9, 1.5, .20, .62, 5.0                                   # nombre de dominos, rapport de taille, épaisseur et largeur (en hauteur), durée (s)
def yeux(parent, h, y, noir, blanc, sens=1):
    """deux yeux sur la face x = y d'un domino de hauteur h"""
    for c in (-1, 1): boule((y, c * .13 * h, .70 * h), .055 * h, noir, parent, (.45, .85, 1.3)); boule((y + sens * .02 * h, c * .13 * h - .018 * h, .735 * h), .015 * h, blanc, parent)
def domino(h, points, parent, corps, noir, blanc, regard=False, dos=False):
    """posé debout, axe de chute au bas de sa face avant : x de -EP*h à 0"""
    b = boite((-EP * h / 2, 0, h / 2), (EP * h, LA * h, h), corps, parent, .035 * h, seg=6)
    f = -EP * h if dos else 0                        # face qui porte les points
    if regard: yeux(parent, h, f, noir, blanc, -1 if dos else 1); return b
    boite((f, 0, h / 2), (.012 * h, LA * h * .74, .018 * h), noir, parent, .004 * h, seg=2)
    P = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)], 6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}
    for n, z0 in zip(points, (.75, .25)):
        for a, c in P[n]: cyl((f, a * .165 * h, (z0 + c * .135) * h), .05 * h, .016 * h, noir, parent, (0, math.pi / 2, 0), .004 * h, 40)
    return b
if quoi == "chaine":
    debut(8, 2, False, 1280, 720); monde((1.0, .93, .88), .45); corps, noir, blanc = mat("os", BLANC, .32, coat=.35), mat("noir", ENCRE, .35), mat("reflet", (1, 1, 1), .3, emit=1.5)
    H = [K ** i for i in range(N)]; X = [0];
    for i in range(1, N): X.append(X[-1] + .50 * H[i - 1] + EP * H[i])                       # bas de la face avant de chaque domino
    os_ = [vide((x, 0, 0)) for x in X]; [domino(h, P6[(i - 1) % 8], o, corps, noir, blanc, i == 0, True) for i, (h, o) in enumerate(zip(H, os_))]
    bpy.ops.mesh.primitive_plane_add(size=4000); sol = fini(mat("sol", (1.0, .10, .010), 1, emit=.15), lisse=False); sol.visible_diffuse = sol.visible_glossy = False      # l'horizon est hors cadre : le sol fait tout le fond, sans teinter les dominos
    n = next(n for n in sol.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED"); n.inputs["Base Color"].default_value = (.75, .075, .0075, 1); n.inputs["Specular IOR Level"].default_value = 0
    def suit(i, phi):                                                                        # angle du domino i appuyé contre le domino i+1 incliné de phi
        a, b = 0, math.pi / 2
        for _ in range(40):
            m = (a + b) / 2; x, z = X[i] + H[i] * math.sin(m) - X[i + 1], H[i] * math.cos(m)
            if -x * math.cos(phi) + z * math.sin(phi) > EP * H[i + 1]: a = m
            else: b = m
        return a
    contact = [suit(i, 0) for i in range(N - 1)] + [math.pi / 2]
    PAS = [.62] + [.40 * 1.035 ** i for i in range(N - 2)] + [.62]; DEB = [.25 + sum(PAS[:i]) for i in range(N)]      # instant où chaque domino commence à tomber
    json.dump(dict(images=int(DUREE * 60), chute=[round(d, 3) for d in DEB[1:]] + [round(DEB[-1] + PAS[-1], 3)]), open(os.path.join(dossier, "chaine.json"), "w")); print(DEB)
    cam = camera((0, -1, 0), (0, 0, 0), 46); 
    for d, w, col in (((-4.2, -3.2, 5.0), 3.1, (1, 1, 1)), ((1.5, 5.0, 2.2), 1.2, (1, .45, .25))):         # deux soleils : même lumière à toutes les tailles
        bpy.ops.object.light_add(type="SUN"); o = bpy.context.object; o.data.energy = w; o.data.color = col; o.data.angle = math.radians(24); vise(o, d, (0, 0, 0))
    lis = lambda x: x * x * (3 - 2 * x)
    toutes = [f for f in range(int(DUREE * 60)) if f >= 14][part::parts]                   # avant l'image 14, rien ne bouge
    if len(sys.argv) > 5: toutes = [int(x) for x in sys.argv[5:]]
    for f in toutes:
        ch = os.path.join(dossier, f"chaine_{f:03d}.jpg")
        if os.path.exists(ch): continue
        t = f / 60; k = max([i for i in range(N) if t >= DEB[i]], default=-1); ang = [0.0] * N
        if k >= 0:
            u = min(1, (t - DEB[k]) / PAS[k]); v = u ** 1.75 if k else (-.09 * math.sin(math.pi * min(1, u / .45)) if u < .45 else ((u - .45) / .55) ** 1.9)      # le premier prend son élan
            ang[k] = contact[k] * v
            if k == N - 1 and u >= 1: q = t - DEB[k] - PAS[k]; ang[k] = math.pi / 2 - .05 * abs(math.sin(q * 11)) * math.exp(-q * 7)
            for i in range(k - 1, -1, -1): ang[i] = max(contact[i], suit(i, ang[i + 1]))
        for o, a in zip(os_, ang): o.rotation_euler = (0, a, 0)
        p = max(0, sum(lis(max(0, min(1, (t - DEB[i] - .05) / (PAS[i] * 1.15)))) for i in range(N - 1))); s = K ** (p * 1.0); i = min(N - 2, int(p)); xc = X[i] + (X[i + 1] - X[i]) * (p - i)
        choc = 0 if t < DEB[-1] + PAS[-1] else math.exp(-9 * (t - DEB[-1] - PAS[-1])) * math.sin(70 * (t - DEB[-1] - PAS[-1]))
        c = (xc + .62 * s, 0, (.66 + .05 * choc) * s); a = math.radians(-50 + 12 * p / N); d = 5.4 * s
        vise(cam, (c[0] + d * math.sin(a), c[1] - d * math.cos(a), c[2] + .30 * d), c); cam.data.clip_start = .01 * s; cam.data.clip_end = 400 * s
        sauve(ch)
elif quoi == "ampoule":
    debut(16, 4, True, 900, 900); monde((.62, .60, .95), .50); indigo, orange, or_, noir, blanc = mat("indigo", (.075, .05, .21), .3, coat=.5), mat("orange", ORANGE, .3, coat=.5), mat("metal", (.95, .62, .38), .22, 1), mat("noir", ENCRE, .15, coat=1), mat("reflet", (1, 1, 1), .3, emit=1.5)
    g = vide(); boite((0, 0, -1.02), (2.0, 1.15, 1.02), indigo, g, .24, seg=10); cyl((0, 0, -.46), .52, .16, or_, g, bis=.05); [cyl((0, 0, -.34 + .1 * i), .40, .075, or_, g, bis=.034) for i in range(4)]
    verre = mat("opale", (.80, .78, .90), .22, coat=.6); allume = mat("allume", (1.0, .60, .20), .4, emit=2.6)
    b1 = boule((0, 0, .86), .80, verre, g); cou = cyl((0, 0, .16), .42, .5, verre, g, bis=.1); bpy.context.view_layer.update()
    # l'ampoule d'un seul tenant : boule et col fondus par remaillage
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in (b1, cou)]; bpy.context.view_layer.objects.active = b1; [bpy.ops.object.convert(target="MESH")]; bpy.ops.object.join(); am = bpy.context.object; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m = am.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .035; l = am.modifiers.new("l", "SMOOTH"); l.iterations = 14; l.factor = .5; bpy.ops.object.convert(target="MESH"); bpy.ops.object.shade_smooth()
    ouverts = []; fermes = []
    for c in (-1, 1):
        y = -math.sqrt(.80 ** 2 - .24 ** 2 - .02 ** 2) + .02; ouverts += [boule((c * .24, y, .84), .085, noir, g, (.85, .5, 1.3)), boule((c * .24 - .02, y - .05, .89), .024, blanc, g)]
        bpy.ops.mesh.primitive_torus_add(major_radius=.085, minor_radius=.02, major_segments=40, minor_segments=12, location=(c * .24, y - .005, .86), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object
        import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > .012], context="VERTS"); bm.to_mesh(o.data); bm.free(); fermes.append(fini(noir, g))
    ax = vide((0, -.60, -1.02), g); cyl((0, .0, 0), .30, .14, orange, ax, (math.pi / 2, 0, 0), .04); boite((.36, -.10, 0), (.86, .10, .19), orange, ax, .045); cyl((.70, -.30, 0), .125, .36, blanc if False else mat("creme", (.95, .85, .74), .3, coat=.4), ax, (math.pi / 2, 0, 0), .05); cyl((0, -.13, 0), .10, .1, or_, ax, (math.pi / 2, 0, 0), .03)
    lampe((-3.4, -4.4, 4.6), (0, 0, 0), 3, 560); lampe((4.2, 1.6, 2.2), (0, 0, 0), 2.6, 420, (1, .42, .22)); lampe((-4, 2.6, -.5), (0, 0, 0), 2.2, 240, (.5, .42, 1)); lueur = lampe((0, -1.1, 1.6), (0, -.6, -1.2), .9, 0, (1, .62, .28))
    camera((2.6, -8.6, 1.5), (.06, 0, -.10), 72)
    for i in [int(x) for x in sys.argv[5:]] or list(range(80))[part::parts]:
        on, k = i >= 40, i % 40; ch = os.path.join(dossier, f"ampoule_{i:03d}.png")
        if os.path.exists(ch): continue
        ax.rotation_euler = (0, 2 * math.pi * k / 40, 0); am.data.materials[0] = allume if on else verre; lueur.data.energy = 130 if on else 0
        for o in ouverts: o.hide_render = not on
        for o in fermes: o.hide_render = on
        sauve(ch)
else:
    debut(24, 4, True, 640, 640); monde((1.0, .93, .88), .5); g = vide(); M3 = mat("os", BLANC, .32, coat=.35), mat("noir", ENCRE, .15, coat=1), mat("reflet", (1, 1, 1), .3, emit=1.5); qs = [vide((.1, 0, -.5), g) for _ in range(1 if quoi == "petit" else 8)]
    if quoi == "petit": domino(1, (1, 1), qs[0], *M3, True)
    else: [domino(1, n, o, *M3) for n, o in zip(P6, qs)]
    lampe((3.6, -4.2, 5), (0, 0, 0), 3.2, 520); lampe((-2, 4.6, 1.6), (0, 0, 0), 2.6, 420, (1, .42, .22)); lampe((2, 4.4, -1), (0, 0, 0), 2, 160, (.6, .5, 1)); camera((9, -1.2, 1.0), (0, 0, 0), 190)
    if quoi == "faces":
        for i in list(range(8))[part::parts]:
            g.rotation_euler = (0, 0, math.radians(-14))
            for j, o in enumerate(qs):
                for e in o.children: e.hide_render = j != i
            sauve(os.path.join(dossier, f"face_{i}.png"))
    else:
      for i in [int(x) for x in sys.argv[5:]] or list(range(21))[part::parts]: g.rotation_euler = (0, 0, math.radians(-14 - 12.5 + 1.25 * i)); sauve(os.path.join(dossier, f"petit_{i:03d}.png"))
