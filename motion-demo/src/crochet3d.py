"""Objets 3D du film « crochet » (Blender Cycles), fond transparent.
  python crochet3d.py boite    dossier de a [taille%]     vues 0 à 20 : boîte fermée, de -12,5° à +12,5°
  python crochet3d.py ouvre    dossier de a [taille%]     images 0 à 35 : le couvercle se soulève, la lumière sort
  python crochet3d.py crochet  dossier de a [taille%]     vues 0 à 12 : hameçon, de -40° à +40°
  python crochet3d.py tetine   dossier de a [taille%]     vues 0 à 20
Écrit repere_boite.json : centre et largeur de la boîte à l'image."""
import json, os, sys
from blend import *
quoi, D = sys.argv[1:3]; de, a = int(sys.argv[3]), int(sys.argv[4]); taille = int(sys.argv[5]) if len(sys.argv) > 5 else 100; os.makedirs(D, exist_ok=True); rad = math.radians
ORANGE, ROSE, VIOLET = (1, .22, .02), (1, .04, .22), (.22, .05, 1)
def degrade(nom, k):
    """Lumière dégradée orange → rose → violet, de gauche à droite de l'objet."""
    m = mat(nom, ORANGE, emit=k); N, K = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); c = N.new("ShaderNodeTexCoord"); s = N.new("ShaderNodeSeparateXYZ"); r = N.new("ShaderNodeValToRGB"); f = N.new("ShaderNodeMapRange")
    f.inputs["From Min"].default_value, f.inputs["From Max"].default_value = -1, 1; e = r.color_ramp.elements; e[0].color = (*ORANGE, 1); e[1].color = (*VIOLET, 1); x = r.color_ramp.elements.new(.52); x.color = (*ROSE, 1)
    K.new(c.outputs["Object"], s.inputs[0]); K.new(s.outputs["X"], f.inputs[0]); K.new(f.outputs[0], r.inputs[0]); K.new(r.outputs[0], b.inputs["Emission Color"]); K.new(r.outputs[0], b.inputs["Base Color"]); return m
def reflets(l):
    """Panneaux lumineux : ce que reflètent la laque et le chrome."""
    for p, (w, h), c, f in l: bpy.ops.mesh.primitive_plane_add(size=1, location=p); o = bpy.context.object; o.scale = (w, h, 1); vise(o, p, (0, 0, 0)); o.data.materials.append(mat("panneau", c, emit=f)); o.visible_camera = False; o.visible_shadow = False
if quoi in ("boite", "ouvre"):
    debut(40, 6, True, int(1000 * taille / 100), int(1300 * taille / 100), 2); monde((.10, .06, .13), .55); g = vide(); BASE = 36
    laque, bord, joint = mat("laque", (.030, .018, .040), .20, coat=1), mat("bord", (.30, .20, .30), .14, 1), degrade("joint", 3.4)
    corps = boite((0, 0, -.22), (2.0, 2.0, 1.52), laque, g, .13, seg=10); trou = boite((0, 0, .30), (1.66, 1.66, 1.3), laque, g, .08); b = corps.modifiers.new("t", "BOOLEAN"); b.object = trou; b.solver = "EXACT"; trou.hide_render = True
    boite((0, 0, -.30), (1.64, 1.64, .06), degrade("dedans", 3.0), g, .01); lisere = [boite((x, y, .575), (w, h, .10), joint, g, .012) for x, y, w, h in ((0, -.90, 1.88, .08), (0, .90, 1.88, .08), (-.90, 0, .08, 1.88), (.90, 0, .08, 1.88))]
    for q in (0, 1, 2, 3): v = vide((0, 0, 0), g); v.rotation_euler = (0, 0, rad(90 * q)); boite((0, -1.004, -.24), (1.40, .03, 1.02), bord, v, .012); boite((0, -1.012, -.24), (1.36, .034, .98), laque, v, .014)
    cv = vide((0, 1.02, .625), g); boite((0, -1.02, .20), (2.12, 2.12, .40), laque, cv, .13, seg=10)                       # couvercle, charnière derrière
    cyl((0, -1.03, -.24), .27, .05, bord, g, (rad(90), 0, 0), .02); cyl((0, -1.058, -.24), .22, .04, laque, g, (rad(90), 0, 0), .01); boule((0, -1.08, -.19), .068, joint, g, (1, .3, 1)); boite((0, -1.08, -.29), (.055, .03, .17), joint, g, .01)      # serrure
    dedans = lampe((0, 0, -.1), (0, 0, 5), 1.4, 0, (1, .30, .28), g)
    reflets([((-5, -4.5, 2.6), (1.0, 5), (1, .86, .80), 7), ((5.2, -2.2, 1.6), (1.4, 5), ORANGE, 9), ((-3.4, 4.6, 3.6), (4, 1.2), VIOLET, 9), ((2.2, 4.4, 4.6), (4, 1.2), ROSE, 8), ((0, -6.5, 5.2), (5, .8), (1, .9, .95), 3)])
    lampe((-4.2, -5.4, 4.2), (0, 0, 0), 2.6, 420, (1, .88, .84)); lampe((5.2, -1.2, 2.0), (0, 0, 0), 3, 420, (1, .24, .14)); lampe((-4.8, 2.4, 1.2), (0, 0, 0), 3, 460, (.40, .24, 1)); lampe((0, 4.2, 4.6), (0, 0, .8), 3, 300, (1, .3, .5))
    cam = camera((0, -10.6, 4.7), (0, 0, .62), 74)
    from bpy_extras.object_utils import world_to_camera_view as vue
    g.rotation_euler = (0, 0, rad(BASE)); bpy.context.view_layer.update(); q = [vue(S, cam, g.matrix_world @ Vector(p)) for p in ((-1, -1, -.98), (1, -1, -.98), (-1, 1, -.98), (0, 0, .56), (0, -1.05, -.22), (0, 0, -.2))]; json.dump({n: [round(v.x, 4), round(1 - v.y, 4)] for n, v in zip(("bas", "bas_d", "bas_g", "dessus", "serrure", "centre"), q)}, open(D + "/repere_boite.json", "w"))
    for i in range(de, a):
        if quoi == "boite": g.rotation_euler = (0, 0, rad(BASE - 12.5 + 1.25 * i)); sauve(f"{D}/boite_{i:02d}.png")
        else:
            p = i / 35; o = 1 - math.exp(-5.2 * p) * math.cos(6.4 * p); cv.rotation_euler = (rad(-112 * o * min(1, i / 6)), 0, 0); dedans.data.energy = 150 * min(1, i / 10); sauve(f"{D}/ouvre_{i:02d}.png")
        top(i)
elif quoi == "crochet":
    debut(48, 7, True, int(600 * taille / 100), int(800 * taille / 100), 2); monde((.05, .03, .07), .6); g = vide(); chrome = mat("chrome", (.96, .93, .95), .07, 1); c = bpy.data.curves.new("h", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .115; c.bevel_resolution = 14; c.use_fill_caps = True; c.resolution_u = 24
    pts = [(0, 1.55), (0, .9), (0, .1)] + [(-.62 + .62 * math.cos(t), -.45 + .72 * math.sin(t)) for t in [rad(-q) for q in range(10, 186, 15)]] + [(-1.22, -.10), (-1.16, .20), (-1.08, .52)]; s = c.splines.new("NURBS"); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 4
    for p, (x, z) in zip(s.points, pts): p.co = (x + .32, 0, z, 1)
    for k, r in ((1, .03), (2, .72), (3, .96)): s.points[len(pts) - k].radius = r
    o = bpy.data.objects.new("hamecon", c); S.collection.objects.link(o); c.materials.append(chrome); o.parent = g
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=.085, radius2=.004, depth=.34, location=(-.70, 0, -.02), rotation=(0, rad(142), 0)); fini(chrome, g)                                 # ardillon
    bpy.ops.mesh.primitive_torus_add(major_radius=.20, minor_radius=.075, major_segments=64, minor_segments=24, location=(.32, 0, 1.72), rotation=(rad(90), 0, 0)); fini(chrome, g)           # œillet
    reflets([((-4.5, -3.5, 1), (1.1, 8), (1, .95, .95), 9), ((4.8, -1.6, .5), (1.6, 8), ORANGE, 11), ((-3.6, 4.2, 0), (2, 8), VIOLET, 11), ((3, 5, 2), (2, 7), ROSE, 9), ((.8, -7, -4), (5, 1.4), ROSE, 5), ((1.6, -7, 2), (.5, 6), (1, .9, .9), 5)]); camera((0, -9, .5), (0, 0, .33), 72)
    for i in range(de, a): g.rotation_euler = (0, 0, rad(-40 + 80 * i / 12)); sauve(f"{D}/crochet_{i:02d}.png"); top(i)
else:
    debut(40, 6, True, int(640 * taille / 100), int(640 * taille / 100), 2); monde((.9, .85, .9), .5); g = vide(); inc = vide((0, 0, 0), g); inc.rotation_euler = (rad(-24), 0, rad(-28))
    pl, an, te = mat("plastique", (1, .20, .05), .25, coat=.8), mat("anneau", (.99, .95, .92), .3, coat=.6), mat("tetine", (1, .72, .48), .22, coat=.8)
    d = boule((0, 0, 0), 1, pl, inc, (1.12, .20, .84)); boule((0, -.17, 0), .42, an, inc, (1, .42, 1)); bpy.ops.mesh.primitive_torus_add(major_radius=.50, minor_radius=.085, major_segments=96, minor_segments=28, location=(0, -.42, -.36), rotation=(rad(62), 0, 0)); fini(an, inc)
    boule((0, .62, .03), .30, te, inc, (1, 1.05, .9)); cyl((0, .34, .01), .19, .5, te, inc, (rad(90), 0, 0), .05)
    for x in (-.72, .72): boule((x, -.13, 0), .10, an, inc, (1, .35, 1.4))
    lampe((-3.6, -4.2, 5), (0, 0, 0), 3.2, 520); lampe((4.6, 1.8, 1.2), (0, 0, 0), 2.6, 320, (1, .5, .6)); lampe((0, -6, -2), (0, 0, 0), 4, 90); camera((0, -9, 1), (0, 0, 0), 92)
    for i in range(de, a): g.rotation_euler = (0, 0, rad(-25 + 2.5 * i)); sauve(f"{D}/tetine_{i:02d}.png"); top(i)
