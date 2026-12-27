"""Objets 3D du film « milieu » (Blender Cycles), en images fixes à caméra orthographique : le film les déplace sans fausser la perspective.
  python milieu3d.py escargot dossier part parts [noms]    l'escargot : il rampe, rentre dans sa coquille, regarde derrière lui, roule
  python milieu3d.py objets dossier part parts [noms]      baskets, carnet, gradins, ciseaux, drapeau, lampadaire, livre, blocs…
  python milieu3d.py vallee dossier part parts [noms]      le paysage : plat, puis creusé en son milieu, puis coupé en quatre petits creux
Ensuite : python milieu_images.py dossier"""
import random
from ours3d import *
from mathutils import Matrix, noise
V3 = Vector
M_ = {}
def mm(nom, *a, **k):                                                          # une matière par nom
    if nom not in M_: M_[nom] = mat(nom, *a, **k)
    return M_[nom]
def tube(pts, rayons, m, parent=None, n=18):                                   # tige souple qui suit des points
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 1; c.bevel_resolution = n // 4; c.use_fill_caps = True; s = c.splines.new("NURBS"); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 4; c.resolution_u = 10
    for p, q, r_ in zip(s.points, pts, rayons): p.co = (*q, 1); p.radius = r_
    o = bpy.data.objects.new("t", c); S.collection.objects.link(o); c.materials.append(m); o.parent = parent; return o
# ---------- l'escargot : long de 2,4, il va vers +x, le sol est en z = 0 ----------
COULEURS = dict(corail=((.95, .085, .030), (1.0, .72, .40)), bleu=((.10, .22, .80), (.62, .80, 1.0)), vert=((.03, .46, .30), (.70, .95, .70)), jaune=((1.0, .52, .03), (1.0, .90, .55)), violet=((.36, .10, .62), (.84, .70, 1.0)), rose=((.95, .16, .42), (1.0, .76, .84)), menthe=((.05, .55, .60), (.75, 1.0, .95)))
RC, TOURS = .50, 2.55
def coquille(couleur="corail", parent=None, fin=False):
    """tube enroulé en spirale, plus gros vers l'ouverture (en bas, vers +x), bombé des deux côtés, avec une bande claire ; centre en (0, 0, 0)"""
    a, b = COULEURS[couleur]; m1, m2, noir2 = mm("coq_" + couleur, a, .20, coat=.9), mm("bande_" + couleur, b, .30, coat=.6), mm("trou", (.05, .015, .03), .9); g = vide((0, 0, 0), parent); N, K = (60, 18) if fin else (150, 32)
    for cote in (-1, 1):
        vs, fs, mi = [], [], []
        for i in range(N + 1):
            u = i / N; th = rad(-72) - 2 * math.pi * TOURS * u; r_ = RC * (1 - u) ** 1.06 * .98 + .012; t = .345 * (1 - u) ** .92 + .020; e = min(1, .80 + u * 3); cx, cz = r_ * math.cos(th), r_ * math.sin(th); y = cote * (.06 + .37 * u ** 1.5)
            for j in range(K): al = 2 * math.pi * j / K; rr = t * (1.0 + .05 * (math.cos(3 * al) if u < .03 else 0)); vs.append(((r_ + rr * math.cos(al)) * math.cos(th), y + rr * math.sin(al) * 1.0, (r_ + rr * math.cos(al)) * math.sin(th)))
        for i in range(N):
            for j in range(K): fs.append((i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j)); q = (j + .5) / K; q = q if cote > 0 else 1 - q; mi.append(1 if .17 < q < .27 else 0)
        me = bpy.data.meshes.new("c"); me.from_pydata(vs, [], fs); [me.materials.append(x) for x in (m1, m2)]
        for p, k in zip(me.polygons, mi): p.material_index = k; p.use_smooth = True
        o = bpy.data.objects.new("c", me); S.collection.objects.link(o); o.parent = g; boule((0, cote * .40, 0), .062, m1, g)
    th = rad(-72); c = (RC * .98 * math.cos(th), 0, RC * .98 * math.sin(th)); bpy.ops.mesh.primitive_torus_add(major_radius=.355, minor_radius=.052, location=c, rotation=(math.pi / 2, 0, 0)); o = fini(m2, g); o.rotation_euler = (0, -th + math.pi / 2, 0); o.rotation_euler = (rad(90), 0, 0); o.rotation_euler = Matrix(((0, 0, 1), (0, 1, 0), (-1, 0, 0))).to_euler(); o.scale = (1, 1.24, 1); o.rotation_euler = (0, rad(90 - 18), 0)
    d = ovale(c, .335, (.10, 1.26, 1.0), noir2, (0, rad(-18), 0), g); return g
def escargot(phi=0., c=0., yaw=0., tete=30, plie=0., tige=1., paupiere=0., regard=(.75, -.62, .05), bandeau=True, couleur="corail", heureux=False, etire=0., fin=False, incline=0.):
    """phi : phase de la marche ; c : 0 = sorti, 1 = rentré ; plie : -1 = les yeux regardent derrière ; tige : longueur des yeux"""
    peau, joue, blanc2 = mm("peau", (1.0, .66, .30), .48, coat=.25), mm("jouee", (1.0, .30, .26), .7), mm("oeil", (1, 1, 1), .12, coat=1); bsdf(peau).inputs["Subsurface Weight"].default_value = .12; bsdf(peau).inputs["Subsurface Radius"].default_value = (.5, .22, .10)
    g = vide(); g.rotation_euler = (0, rad(incline), rad(yaw)); w = lambda x: math.sin(2.6 * x - phi); s = 1 - c; bouche = V3((.22, 0, .30)); av = .06 * math.sin(phi) * s + etire
    co = coquille(couleur, g, fin); zc = mix(.98 + .025 * math.sin(phi + .8), RC + .345 - .005, min(1, c * 1.15)); co.location = (-.22 + .02 * math.sin(phi), 0, zc); co.rotation_euler = (0, rad(-7 * s), 0)
    if c < .97:
        P = [(-1.30, .10, (1.5, .7, .55)), (-1.05, .17, (1.4, .9, .62)), (-.72, .22, (1.3, 1.1, .75)), (-.36, .26, (1.2, 1.2, .82)), (0, .28, (1.2, 1.2, .85)), (.34, .28, (1.2, 1.15, .88)), (.66, .27, (1.15, 1.08, .92))]; B = []
        for x, r_, e in P: h = .035 * max(0, w(x)) * s; q = V3((x + av * (x + .3) * .5, 0, r_ * e[2] * .93 + h)); q = q.lerp(bouche, c); B.append(ovale(q, max(.05, r_ * mix(1, .45, c)), e))
        cou = [(.86, .34, .27), (.99, .55, .25), (1.06, .76, .27), (1.10, .92, .315)]
        for x, z, r_ in cou: q = V3((x + av, 0, z)).lerp(bouche, c); B.append(ovale(q, max(.05, r_ * mix(1, .5, c)), (1, 1, 1)))
        o = soude(B, .024, 10); o.data.materials.clear(); o.data.materials.append(peau); [setattr(p, "use_smooth", True) for p in o.data.polygons]; o.parent = g
    if c < .80:
        k = 1 - c * 1.05; T_ = vide(V3((1.10 + av, 0, .92)).lerp(bouche, c), g); T_.rotation_euler = (0, 0, rad(-tete)); T_.scale = (max(.15, k),) * 3                 # repère de la tête, tournée vers nous
        for sy in (-1, 1):
            L_ = .66 * tige * (1 - min(1, c * 1.1)); base = V3((.03, sy * .13, .22)); bout = base + V3((.13 - .62 * max(0, -plie) + .22 * max(0, plie), sy * (.115 + .02 * L_), L_ * (1 - .30 * abs(plie)))); mil = base.lerp(bout, .5) + V3((.10 * plie + .02, sy * .015, .06 * abs(plie)))
            tube([base - V3((0, 0, .08)), base.lerp(mil, .7), mil, mil.lerp(bout, .7), bout], [.088, .075, .066, .064, .070], peau, T_); ov = boule(bout + V3((0, 0, .07)), .168, peau if heureux else blanc2, T_)
            rd = V3(regard).normalized(); rl = Matrix.Rotation(rad(tete) - rad(yaw), 3, "Z") @ rd; C = bout + V3((0, 0, .07))
            if heureux:
                bpy.ops.mesh.primitive_torus_add(major_radius=.092, minor_radius=.023, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0)); a = fini(noir, None); a.location = C + rl * .152 + V3((0, 0, -.045)); bpy.context.view_layer.update(); coupe2(a, C.z - .045); a.rotation_euler = (math.pi / 2, 0, math.atan2(rl.y, rl.x) + math.pi / 2); a.parent = T_
            else:
                boule(C + rl * .088, .096, noir, T_); boule(C + rl * .150 + V3((-.02, 0, .05)) , .026, reflet, T_)
            if paupiere > .02 or heureux: demi(C, .180, peau, T_, 1.0 if heureux else paupiere, rl, heureux)
        ovale((.115, -.268, -.085), .075, (1, .42, .72), joue, (0, 0, rad(16)), T_); ovale((.115, .268, -.085), .075, (1, .42, .72), joue, (0, 0, rad(-16)), T_)
        tube([(.285, -.115, -.02), (.300, -.05, -.062), (.306, .01, -.074), (.300, .07, -.062), (.285, .135, -.02)], [.016, .020, .021, .020, .016], noir, T_)
        if bandeau:
            tissu, raie = mm("bandeau", (.02, .50, .56), .9), mm("raie", (1, 1, 1), .9)
            for z, m, r_, e in ((.135, tissu, .305, .056), (.135, raie, .350, .024)): bpy.ops.mesh.primitive_torus_add(major_radius=r_ - .012, minor_radius=e, location=(-.015, 0, z), rotation=(0, rad(-10), 0)); q = fini(m, T_); q.scale = (1, 1.0, 1.35 if m is tissu else 1.0)
            for sy, a in ((-1, .10), (1, -.06)): tube([(-.31, 0, .09), (-.44, sy * .05, .10 + a * .4), (-.58, sy * .11, .02 + a), (-.72, sy * .12, .03 + a + .04 * math.sin(phi * 2))], [.040, .050, .056, .030], tissu, T_)
    return g
def mix(a, b, p): return a + (b - a) * p
def coupe2(o, z):                                                              # ne garde que le haut d'un anneau : œil rieur
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bpy.context.view_layer.update(); W_ = o.matrix_world; bmesh.ops.delete(b, geom=[q for q in b.verts if (W_ @ q.co).z < z], context="VERTS"); b.to_mesh(o.data); b.free()
def demi(C, r_, m, parent, p, d, plein=False):                                 # paupière : calotte qui descend sur l'œil
    if plein: return
    import bmesh; bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=r_, location=(0, 0, 0)); o = bpy.context.object; b = bmesh.new(); b.from_mesh(o.data); z = r_ * mix(1, -.55, p); bmesh.ops.delete(b, geom=[q for q in b.verts if q.co.z < z], context="VERTS"); b.to_mesh(o.data); b.free(); o.location = C; fini(m, parent)
def peau_guette(couleur="corail", regard=(0, -1, .1), ouv=1.0, yaw=0):         # rentré, mais deux yeux brillent dans l'ouverture
    g = escargot(c=1., couleur=couleur, yaw=yaw); bl = mm("oeil", (1, 1, 1), .12, coat=1); a = vide((-.22 + RC * .98 * math.cos(rad(-72)) + .10, 0, .84 + RC * .98 * math.sin(rad(-72)) + .02), g)
    for sy in (-1, 1): e = boule((.02, -.10 + sy * .125, .0), .105, bl, a, (1, 1, ouv)); rd = (Matrix.Rotation(-rad(yaw), 3, "Z") @ V3(regard)).normalized(); boule(V3((.02, -.10 + sy * .125, 0)) + rd * .060, .058, noir, a, (1, 1, ouv))
    return g
# ---------- objets ----------
def baskets():
    toile, semelle, lacet, dedans = mm("toile", (.02, .52, .58), .7), mm("semelle", (.98, .97, .95), .45), mm("lacet", (1, 1, 1), .7), mm("dedans", (.95, .42, .20), .9)
    for k, (dx, dy, a) in enumerate(((.10, .62, -4), (-.10, -.42, 10))):
        g = vide((dx, dy, 0)); o = soude([ovale((mix(.68, -.52, i / 11), 0, mix(.33, .50, (i / 11) ** 1.4)), .36, (1.15, mix(1.0, .90, i / 11), mix(.72, 1.34, (i / 11) ** 1.5))) for i in range(12)], .022, 26); o.data.materials.clear(); o.data.materials.append(toile); [setattr(p, "use_smooth", True) for p in o.data.polygons]
        tr = cyl((-.40, 0, 1.22), .27, 1.0, dedans, None, (0, rad(7), 0), .01); tr.scale = (1.18, .92, 1); t = [tr, boite((0, 0, -.42), (4, 2, 1), dedans, None, .01)]; o = creuse(o, *t); [setattr(p, "use_smooth", True) for p in o.data.polygons]; o.parent = g
        bpy.ops.mesh.primitive_torus_add(major_radius=.265, minor_radius=.058, location=(-.41, 0, .790), rotation=(0, rad(7), 0)); q = fini(dedans, g); q.scale = (1.20, .98, 1); s = soude([ovale((mix(.70, -.46, i / 11), 0, .13), .40, (1.0, 1.0, .40)) for i in range(12)], .022, 8); s.data.materials.clear(); s.data.materials.append(semelle); [setattr(p, "use_smooth", True) for p in s.data.polygons]; s.parent = g; ovale((.86, 0, .30), .245, (.92, 1.12, .62), semelle, parent=g)
        for i in range(4): x, z = .42 - .15 * i, .585 + .070 * i; tube([(x + .02, -.22, z - .07), (x, -.10, z + .035), (x - .02, .10, z + .035), (x - .04, .22, z - .07)], [.030] * 4, lacet, g)
        for sy, b in ((-1, 1), (1, 1)): tube([(-.06, 0, .88), (.02, sy * .12, 1.02), (.14, sy * .24, .90), (.03, sy * .06, .87)], [.024] * 4, lacet, g)
        ovale((-.20, -.345, .46), .13, (1, .20, 1), lacet, parent=g); ovale((-.885, 0, .62), .10, (.35, .8, 1.5), dedans, parent=g); g.rotation_euler = (0, 0, rad(a - 14))
def carnet():
    g = vide((0, 0, 1.02)); g.rotation_euler = (rad(-12), rad(-7), rad(20)); c, p, e = mm("couv", (.95, .115, .055), .5, coat=.3), mm("page", (.98, .95, .88), .8), mm("elastique", (.12, .03, .16), .6); boite((0, .13, 0), (1.42, .06, 1.92), c, g, .05); boite((0, -.13, 0), (1.42, .06, 1.92), c, g, .05); boite((-.69, 0, 0), (.07, .30, 1.92), c, g, .04); boite((.02, 0, 0), (1.32, .20, 1.82), p, g, .02); boite((.46, 0, 0), (.07, .36, 1.94), e, g, .02); boite((-.10, -.165, .42), (.72, .02, .34), p, g, .008)
    q = vide((.98, -.30, -.02), g); q.rotation_euler = (0, rad(14), 0); j = mm("crayon", (1.0, .60, .04), .35, coat=.6); cyl((0, 0, .12), .072, 1.38, j, q, bis=.01, cotes=6); bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=.072, radius2=.012, depth=.22, location=(0, 0, -.68), rotation=(math.pi, 0, 0)); fini(mm("bois", (.93, .72, .47), .7), q); boule((0, 0, -.775), .022, noir, q); cyl((0, 0, .85), .075, .10, mm("alu2", (.80, .84, .90), .2, metal=1), q, bis=.01); cyl((0, 0, .95), .068, .12, mm("gomme", (1, .42, .50), .8), q, bis=.03)
def gradin(plein):
    b, b2 = mm("banc", (.60, .52, .95), .6), mm("banc2", (.34, .28, .70), .7); rnd = random.Random(4); cs = [c for c in COULEURS if c != "corail"]
    for r_ in range(3):
        boite((0, r_ * 1.0, .30 + .62 * r_), (7.6, 1.0, .10), b, None, .04); boite((0, r_ * 1.0 - .44, .02 + .62 * r_), (7.5, .06, .56), b2, None, .02)
        for i in range(8 if plein else 0):
            if rnd.random() < .06: continue
            e = escargot(tete=62, yaw=-28 + rnd.uniform(-14, 14), bandeau=False, couleur=rnd.choice(cs), fin=True, tige=rnd.uniform(.8, 1.15), regard=(.35, -1, .15), heureux=(i + r_) % 3 == 0); z = .36 + .62 * r_; e.scale = (.40,) * 3; e.location = (-3.25 + .93 * i + rnd.uniform(-.07, .07), r_ * 1.0 - .05, z)
    for x in (-3.7, 3.7): boite((x, 1.0, .85), (.10, 3.0, .08), b2, None, .03, (rad(31.8), 0, 0))
def virevoltant():
    m = mm("brindille", (.50, .30, .16), .9); rnd = random.Random(7); g = vide((0, 0, 1))
    for i in range(70):
        r_ = rnd.uniform(.55, .92); q = Matrix.Rotation(rnd.uniform(0, 6.28), 3, "X") @ Matrix.Rotation(rnd.uniform(0, 6.28), 3, "Z"); a0, d = rnd.uniform(0, 6.28), rnd.uniform(1.6, 3.6); tube([q @ V3((r_ * (1 + .10 * math.sin(5 * t + i)) * math.cos(a0 + d * t), r_ * math.sin(a0 + d * t), .12 * math.sin(4 * t + i))) for t in [k / 8 for k in range(9)]], [.017] * 9, m, g, 8)
def telephone():
    n, p = mm("tel", (.03, .02, .05), .25, coat=.8), mm("pied", (.34, .28, .70), .5); g = vide((0, 0, 2.05)); g.rotation_euler = (rad(-4), 0, rad(-16)); boite((0, 0, 0), (1.02, .12, 1.90), n, g, .055, seg=8); boite((0, -.062, 0), (.92, .01, 1.78), mm("ecran", (.10, .11, .26), .25, coat=.4), g, .004); cyl((0, .10, .0), .09, .20, p, g, (math.pi / 2, 0, 0)); [tube([(0, .12, .02), (.34 * math.cos(a), .12 + .34 * math.sin(a), -1.0), (.72 * math.cos(a), .12 + .72 * math.sin(a), -2.05)], [.045] * 3, p, g) for a in (rad(200), rad(340), rad(90))]
def ciseaux(a):                                                                # à plat face à nous, pointe vers +x ; a : demi-ouverture en degrés
    ac, an = mm("acier", (.80, .84, .90), .22, metal=1), mm("anse", (.95, .115, .055), .3, coat=.8)
    for s in (-1, 1):
        g = vide((0, s * .03, 0)); profil([(-.18, -.10 * s), (1.95, .0), (1.90, .055 * s), (.10, .15 * s), (-.20, .12 * s)][::s], -.022, .022, ac, g, .008, 2); tube([(-.12, 0, .02 * s), (-.42, 0, -.06 * s), (-.66, 0, -.20 * s)], [.085, .085, .080], an, g); bpy.ops.mesh.primitive_torus_add(major_radius=.30, minor_radius=.078, location=(-.98, 0, -.34 * s), rotation=(math.pi / 2, 0, 0)); o = fini(an, g); o.scale = (1.22, 1, 1); o.rotation_euler = (math.pi / 2, 0, 0); g.rotation_euler = (0, rad(-a * s), 0)
    cyl((0, -.06, 0), .068, .06, mm("vis", (.45, .47, .55), .3, metal=1), None, (math.pi / 2, 0, 0), .015)
def drapeau(k):                                                                # k : phase de l'ondulation, 0 à 1
    m1, m2, mt = mm("damier1", (.98, .97, .95), .7), mm("damier2", (.055, .018, .075), .7), mm("mat2", (1.0, .60, .04), .35, coat=.6); cyl((0, 0, 1.9), .055, 3.8, mt); boule((0, 0, 3.86), .12, mt); n, h = 60, 36; w = lambda u, v: (.06 + 1.96 * u - .05 * u * math.sin(6.28 * (u - k)), .20 * u ** .7 * math.sin(6.28 * (1.15 * u - k) + v * .7), 3.62 - 1.36 * v - .10 * u + .05 * u * math.sin(6.28 * (u - k) + 1))
    me = bpy.data.meshes.new("d"); me.from_pydata([w(i / n, j / h) for j in range(h + 1) for i in range(n + 1)], [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(h) for i in range(n)]); [me.materials.append(x) for x in (m1, m2)]
    for q, p in enumerate(me.polygons): p.material_index = ((q % n) // 10 + (q // n) // 9) % 2; p.use_smooth = True
    o = bpy.data.objects.new("d", me); S.collection.objects.link(o); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .035
def panneau():
    b, c = mm("poteau", (.55, .33, .20), .8), mm("planche", (1.0, .60, .04), .55); cyl((0, .10, 1.0), .085, 2.0, b); boite((0, 0, 1.95), (2.7, .13, .92), c, None, .10, seg=6); [boule((x, -.075, 1.95), .045, mm("clou", (.42, .22, .10), .4), None, (1, .4, 1)) for x in (-1.18, 1.18)]
def lampadaire(on):
    f, v = mm("fonte", (.10, .06, .22), .35, coat=.6), mm("verre_on" if on else "verre_off", (1.0, .72, .28) if on else (.42, .40, .62), .3, emit=5 if on else 0); cyl((0, 0, .09), .24, .18, f, bis=.05); cyl((0, 0, .26), .15, .20, f, bis=.04); cyl((0, 0, 1.75), .062, 3.0, f); boule((0, 0, .95), .10, f); cyl((0, 0, 3.24), .19, .08, f, bis=.02); boule((0, 0, 3.52), .27, v); bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=.36, radius2=.05, depth=.20, location=(0, 0, 3.80)); fini(f); boule((0, 0, 3.93), .06, f)
def livre(ep):                                                                 # ep : épaisseur ; le gros livre ou un seul chapitre
    g = vide((0, 0, 1.12)); g.rotation_euler = (rad(-6), 0, rad(38)); c, p = mm("livre", (.20, .10, .55), .45, coat=.4), mm("page", (.98, .95, .88), .8); boite((0, -ep / 2, 0), (1.62, .07, 2.24), c, g, .04); boite((0, ep / 2, 0), (1.62, .07, 2.24), c, g, .04); boite((-.80, 0, 0), (.08, ep + .06, 2.24), c, g, .04); boite((.0, 0, 0), (1.52, max(.03, ep - .03), 2.12), p, g, .012); o = mm("or", (1.0, .62, .10), .3, metal=.7); boite((.02, -ep / 2 - .037, .52), (1.05, .012, .09), o, g, .004); boite((.02, -ep / 2 - .037, .32), (.70, .012, .06), o, g, .004); ovale((.02, -ep / 2 - .035, -.42), .22, (1, .06, 1), o, parent=g)
    if ep < .3: tube([(.30, -.01, 1.10), (.31, -.03, 1.30), (.42, -.14, 1.34), (.46, -.20, 1.08)], [.05, .05, .05, .05], mm("signet", (.95, .115, .055), .6), g)
def bloc3(on): boite((0, 0, .5), (.94, .94, .94), mm("bloc_on", (1.0, .55, .03), .35, coat=.6) if on else mm("bloc_off", (.62, .58, .92), .55), None, .15, seg=8)
def nuage(): bl = mm("nuage", (.97, .97, 1.0), .95); o = soude([ovale(p, r_, (1.1, .8, .9), bl) for p, r_ in (((-1.0, 0, .55), .42), ((-.45, -.05, .78), .56), ((.25, 0, .88), .62), ((.85, -.05, .66), .48), ((1.30, 0, .48), .34), ((0, 0, .48), .50), ((.6, 0, .46), .44), ((-.6, 0, .44), .42))], .03, 12)
# ---------- le paysage : hauteur du sol, recopiée à l'identique dans milieu.js ----------
HP, UX = 2.7, 12.0                                                             # le bord est à +HP, le fond à -HP ; la vallée va de x = -12 à x = 12
def sol(x, a, q):                                                              # a : profondeur (0 = plat, 1 = vallée) ; q : 0 = une vallée, 1 = quatre petits creux
    u = max(-1, min(1, x / UX)); return HP - (1 - q) * a * HP * (1 + math.cos(math.pi * u)) - q * 1.15 * math.sin(2 * math.pi * u) ** 2
CHAUD, MOYEN, FROID, NUIT_ = (1.0, .50, .14), (.80, .27, .36), (.13, .13, .62), (.045, .05, .30)
def degrade(z): t = max(0, min(1, (z + HP) / (2 * HP))); L_ = [(0, FROID), (.5, MOYEN), (1, CHAUD)]; k = 0 if t < .5 else 1; p = (t - L_[k][0]) * 2; p = p * p * (3 - 2 * p); return tuple(mix(a, b, p) for a, b in zip(L_[k][1], L_[k + 1][1]))
def matiere_sol():
    if "sol3" in M_: return M_["sol3"]
    m = bpy.data.materials.new("sol3"); m.use_nodes = True; n = m.node_tree; b = bsdf(m); a = n.nodes.new("ShaderNodeVertexColor"); a.layer_name = "teinte"; n.links.new(a.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .88; b.inputs["Sheen Weight"].default_value = .25; M_["sol3"] = m; return m
def paysage(a=1., q=0., arbres=True):
    XM, NX, Y0, Y1, NY = 17.0, 380, -1.5, 8.0, 60; vs, fs, cs = [], [], []; X = [-XM + 2 * XM * i / NX for i in range(NX + 1)]
    def z(x, y): r_ = max(0, y - .3); return sol(x, a, q) + (.55 * noise.noise(V3((x * .16, y * .22, 3.1))) + .10 * noise.noise(V3((x * .6, y * .7, 9.4)))) * min(1, r_ / 2.2) + .10 * r_ * (.4 + .6 * noise.noise(V3((x * .09, 1.7, 0)))) - .13 * max(0, -(y + 1.12)) ** 1.5
    ys = [Y0 + (Y1 - Y0) * (j / NY) ** 1.35 for j in range(NY + 1)]
    for y in ys:
        for x in X: h = z(x, y); vs.append((x, y, h)); c = degrade(sol(x, a, q)); s = .92 if y > -.95 else 1.0; sent = 1 if -.95 < y < .10 else 0; cs.append(tuple(min(1, v * (1.0 if not sent else 1.0) + (.10 if sent else 0)) for v in c))       # chemin plus clair
    k = len(vs); LIM = [(0, 1.0), (.17, 1.0), (.17, .70), (.66, .70), (.66, .47), (1.35, .47), (1.35, .28), (2.35, .28), (2.35, .12), (4.5, .05), (16, .0)]; NB = len(LIM) - 1     # coupe de terrain : des couches de plus en plus sombres
    for j, (d0, f) in enumerate(LIM):
        for i, x in enumerate(X): h0 = vs[i][2]; d = 0 if j == 0 else d0 + min(1, d0 * 2) * (.09 * math.sin(x * .8 + d0) + .05 * math.sin(x * 2.1 + d0 * 3)); vs.append((x, Y0 - (.0 if j == 0 else .05 + .05 * ((j // 2) % 2)), h0 - d)); c = degrade(sol(x, a, q)); cs.append(tuple(v * f + (1 - f) * w for v, w in zip(c, (.17, .022, .16))))
    for j in range(NY):
        for i in range(NX): p = j * (NX + 1) + i; fs.append((p, p + 1, p + NX + 2, p + NX + 1))
    for j in range(NB):
        for i in range(NX): p = k + j * (NX + 1) + i; fs.append((p + NX + 1, p + NX + 2, p + 1, p))
    me = bpy.data.meshes.new("sol"); me.from_pydata(vs, [], fs); t = me.color_attributes.new("teinte", "FLOAT_COLOR", "POINT"); [t.data.__getitem__(i).__setattr__("color", (*c, 1)) for i, c in enumerate(cs)]; me.materials.append(matiere_sol()); [setattr(p, "use_smooth", True) for p in me.polygons]; o = bpy.data.objects.new("sol", me); S.collection.objects.link(o)
    if arbres:
        rnd = random.Random(11); tr = mm("tronc3", (.33, .14, .16), .8)
        for i in range(92):
            x, y = rnd.uniform(-16.5, 16.5), rnd.uniform(1.0, 7.2); u = abs(x) / UX; g_ = rnd.random(); s = rnd.uniform(.55, 1.0) * (1 if y < 4 else 1.15); r2 = rnd.random()
            if g_ > u ** 1.5 * .95 + .05 or (u < .30): continue                 # de moins en moins d'arbres vers le milieu
            c = degrade(sol(x, a, q)); f = (c[0] * .75, c[1] * .55 + .10, c[2] * .8 + .10) if r2 < .5 else (min(1, c[0] * 1.0), min(1, c[1] * 1.25 + .03), c[2] * .9 + .03); m = mm(f"feuille{i}", f, .8); bsdf(m).inputs["Base Color"].default_value = (*f, 1); b = z(x, y); cyl((x, y, b + .22 * s), .055 * s, .55 * s, tr, bis=.01, cotes=16)
            if i % 3: [cone((x, y, b + (.62 + .38 * k_) * s), (.46 - .11 * k_) * s, .66 * s, m) for k_ in range(3)]
            else: boule((x, y, b + .85 * s), .48 * s, m, None, (1, 1, 1.12))
        for i in range(26): x, y = rnd.uniform(-16, 16), rnd.uniform(.5, 5); c = degrade(sol(x, a, q)); r_ = rnd.uniform(.07, .20); ovale((x, y, z(x, y) + r_ * .3), r_, (1.3, 1, .75), mm(f"pierre{i}", tuple(min(1, v * .7 + .16) for v in c), .9))
def cone(p, r_, h, m): bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r_, radius2=.01, depth=h, location=p); o = bpy.context.object; b = o.modifiers.new("b", "BEVEL"); b.width = .05; b.segments = 3; return fini(m)
def jour(): lampe((-9, -13, 16), (0, 0, 0), 7, 5200, (1, .95, .88)); lampe((12, -8, 8), (0, 0, 0), 9, 1500, (1, .80, .70)); lampe((2, 16, 11), (0, 2, 0), 8, 2200, (.80, .82, 1.0)); monde((.95, .90, 1.0), .80)
def cadre(x, z, larg): return ortho((x, 0, z), larg, 11, 40)
# ---------- liste des images : nom -> (largeur, hauteur, transparent, échantillons, montage) ----------
def vue(f, larg=3.8, cz=.98, pente=8, cx=.10): return lambda: (eclairage(1.0, (.80, .72, 1.0)), ortho((cx, 0, cz), larg, pente), f())
E_ = {}; NM, NR, NH = 16, 12, 14
for i in range(NM): E_[f"marche_{i:02d}"] = (900, 720, 1, 24, vue(lambda i=i: escargot(phi=2 * math.pi * i / NM)))
for i in range(NR): E_[f"rentre_{i:02d}"] = (900, 720, 1, 24, vue(lambda i=i: escargot(c=i / (NR - 1), regard=(.55, -.8, .0))))
for i in range(NH): E_[f"hero_{i:02d}"] = (1500, 1200, 1, 24, vue(lambda i=i: escargot(c=max(0, i - 1) / (NH - 2), yaw=-34, tete=36, regard=(.10, -1, .06), tige=1.08 if i == 0 else 1.0), 3.8, .98))
for i in range(5): E_[f"hero_p{i}"] = (1500, 1200, 1, 24, vue(lambda i=i: escargot(yaw=-34, tete=36, regard=(.10, -1, .06), tige=1.0 - .10 * i / 4, paupiere=.62 * i / 4), 3.8, .98))      # il fatigue
for i in range(3): E_[f"guette_{i}"] = (1500, 1200, 1, 24, vue(lambda i=i: peau_guette(yaw=-34, ouv=(.12, .6, 1)[i]), 3.8, .98))
for i in range(9): E_[f"derriere_{i}"] = (900, 720, 1, 24, vue(lambda i=i: escargot(plie=-i / 8, regard=(mix(.75, -.85, i / 8), -.55, mix(.05, .0, i / 8)), tete=mix(30, 52, i / 8))))
for i in range(6): E_[f"bas_{i}"] = (900, 720, 1, 24, vue(lambda i=i: escargot(plie=.95 * i / 5, regard=(.60, -.42, mix(.05, -.75, i / 5)), etire=.10 * i / 5)))
for i in range(4): E_[f"joie_{i}"] = (900, 720, 1, 24, vue(lambda i=i: escargot(heureux=True, tete=48, yaw=-14, tige=1 + .10 * math.sin(math.pi * i / 2), etire=.03 * i, phi=i)))
for i in range(6): E_[f"las_{i}"] = (900, 720, 1, 24, vue(lambda i=i: escargot(phi=2 * math.pi * i / 6, paupiere=.55, tige=.72, plie=.35, regard=(.55, -.7, -.35))))
for i in range(12): E_[f"roule_{i:02d}"] = (640, 640, 1, 24, lambda i=i: (eclairage(1.0, (.80, .72, 1.0)), ortho((0, 0, 0), 2.1, 8), coquille().__setattr__("rotation_euler", (0, rad(30 * i), 0))))
for i in range(8): E_[f"bleu_{i}"] = (900, 720, 1, 24, vue(lambda i=i: escargot(c=1 - i / 7, couleur="bleu", bandeau=False, tete=60, regard=(.35, -.75, .55), tige=1.05)))
O_ = dict(baskets=(900, 720, 1, 32, vue(baskets, 2.9, .60, 21, cx=0)), carnet=(900, 900, 1, 32, vue(carnet, 2.9, 1.0, 9, cx=0)), gradin_0=(1800, 900, 1, 32, vue(lambda: gradin(0), 8.4, 1.25, 11, cx=0)), gradin_1=(1800, 900, 1, 32, vue(lambda: gradin(1), 8.4, 1.25, 11, cx=0)), virevoltant=(600, 600, 1, 24, vue(virevoltant, 2.1, 1.0, cx=0)), telephone=(700, 1000, 1, 24, vue(telephone, 3.35, 1.52, cx=0)), panneau=(1000, 900, 1, 24, vue(panneau, 3.0, 1.25, cx=0)),
          lampe_0=(500, 1200, 1, 24, vue(lambda: lampadaire(0), 4.3, 2.02, cx=0)), lampe_1=(500, 1200, 1, 24, vue(lambda: lampadaire(1), 4.3, 2.02, cx=0)), livre=(900, 900, 1, 24, vue(lambda: livre(.92), 2.9, 1.1, 10, cx=0)), chapitre=(900, 900, 1, 24, vue(lambda: livre(.12), 2.9, 1.1, 10, cx=0)), bloc_0=(400, 400, 1, 24, vue(lambda: bloc3(0), 1.5, .5, 22, cx=0)), bloc_1=(400, 400, 1, 24, vue(lambda: bloc3(1), 1.5, .5, 22, cx=0)), nuage=(1000, 600, 1, 24, vue(nuage, 3.6, .8, cx=0)))
for i in range(6): O_[f"ciseaux_{i}"] = (1000, 700, 1, 24, vue(lambda i=i: ciseaux(2 + 4.4 * i), 4.0, .0, 12, .15))
for i in range(16): O_[f"drapeau_{i:02d}"] = (700, 1000, 1, 20, lambda i=i: (eclairage(1.0, (.80, .72, 1.0)), ortho((1.02, 0, 2.02), 4.25, 8), drapeau(i / 16)))
V_ = {}; NA, NQ = 14, 18; PAN = 1.25                                          # images plus larges que l'écran : le film s'y déplace
for i in range(NA): V_[f"creuse_{i:02d}"] = (2400, 1350, 1, 20, lambda i=i: (jour(), cadre(0, 0, 24 * PAN), paysage(i / (NA - 1), 0)))
for i in range(1, NQ): V_[f"coupe_{i:02d}"] = (2400, 1350, 1, 20, lambda i=i: (jour(), cadre(0, 0, 24 * PAN), paysage(1, i / (NQ - 1))))
for n, x, z_, l in (("depart", -11.6, 3.6, 8.4), ("fond", 0, -1.5, 9.0), ("arrivee", 10.2, 3.5, 8.4)): V_[n] = (*((3200, 1800) if n == "fond" else (2400, 1350)), 1, 28, lambda x=x, z_=z_, l=l: (jour(), cadre(x, z_, l * PAN), paysage(1, 0)))
if __name__ == "__main__":
    T = {"escargot": E_, "objets": O_, "vallee": V_}[quoi]; noms = [n for n in T if not seuls or n in seuls][part::parts]
    for n in noms:
        w, h, tr, ech, f = T[n]
        if os.path.exists(f"{dossier}/{n}.png"): continue
        for c in (bpy.data.objects, bpy.data.meshes, bpy.data.curves, bpy.data.lights, bpy.data.cameras): [c.remove(o) for o in list(c)]      # table rase, matières gardées
        debut(ech, 5, bool(tr), w, h, int(os.environ.get("FILS", 1))); R.resolution_percentage = PC; f(); sauve(f"{dossier}/{n}.png"); top(n)
