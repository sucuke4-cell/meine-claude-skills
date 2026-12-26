"""DO NOT FEED - own short scene: a boy keeps a tiny black hole in a jam jar. python jar_film.py SHOT OUT.png [scale] [samples]
SHOT = feed, grow, crack, inside, burst, last      env FONTS = folder with PatrickHand-Regular.ttf (free, OFL). Pictures for the look; the film follows after the OK."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from breach import *
import tempfile
from PIL import Image, ImageDraw, ImageFont
SHOT, OUT = sys.argv[1:3]; SC = float(sys.argv[3]) if len(sys.argv) > 3 else .5; SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 32
FONT = os.path.join(os.environ.get("FONTS", "."), "PatrickHand-Regular.ttf"); TMP = tempfile.mkdtemp(); rnd = np.random.RandomState(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
AGE = .15                                                                                 # burst: seconds after the glass gives way

# ------------------------------------------------------------ materials
def mat(name, col, rough=.55, metal=0., bump=0., bscale=60., sss=0., vary=0., coat=0., wood=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; N, L = n.nodes.new, n.links.new; p = n.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = lin(col); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal; p.inputs["Coat Weight"].default_value = coat
    if sss: p.inputs["Subsurface Weight"].default_value = sss; p.inputs["Subsurface Radius"].default_value = (.02, .008, .004); p.inputs["Subsurface Scale"].default_value = .6
    tc, mp = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"); L(tc.outputs["Object"], mp.inputs[0])
    if wood or vary:
        t, r = N("ShaderNodeTexNoise"), N("ShaderNodeValToRGB"); mp.inputs["Scale"].default_value = wood or (3, 3, 3); t.inputs["Scale"].default_value = 6 if wood else 2; t.inputs["Detail"].default_value = 6; t.inputs["Distortion"].default_value = 1.2 if wood else 0; L(mp.outputs[0], t.inputs[0]); L(t.outputs[0], r.inputs[0])
        c = np.array(lin(col)[:3]); d = .55 if wood else vary; e = r.color_ramp.elements; e[0].position, e[1].position = .32, .68; e[0].color = (*(c * (1 - d)), 1); e[1].color = (*np.minimum(c * (1 + d * .6), 1), 1); L(r.outputs[0], p.inputs["Base Color"])
    if bump: b, q = N("ShaderNodeBump"), N("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = bscale; q.inputs["Detail"].default_value = 4; L((mp if wood else tc).outputs[0 if wood else "Object"], q.inputs[0]); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .002; L(q.outputs[0], b.inputs["Height"]); L(b.outputs[0], p.inputs["Normal"])
    return m
def picture(name, size, draw, rough=.7, emit=0.):
    """a flat thing with something drawn on it: draw(ImageDraw, w, h, font)"""
    im = Image.new("RGB", size, (243, 233, 208)); draw(ImageDraw.Draw(im), *size, lambda s: ImageFont.truetype(FONT, s)); f = f"{TMP}/{name}.png"; im.save(f); m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; t = n.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f); p = n.nodes["Principled BSDF"]; n.links.new(t.outputs[0], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = rough
    if emit: n.links.new(t.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit
    return m
WOOD = mat("wood", "8A5A38", .42, wood=(1.2, 9, 9), bump=.15, bscale=30); DARKW = mat("darkwood", "4A2E22", .5, wood=(9, 9, 1.1), bump=.15); FLOOR = mat("floor", "6B4530", .45, wood=(9, 1, 9), bump=.1); WALL = mat("wall", "3F5873", .85, bump=.25, bscale=90, vary=.12); PANEL = mat("panel", "9DB0BC", .6, bump=.05)
SKIN = mat("skin", "EFB48E", .45, sss=.35); LIP = mat("lip", "7A2B2A", .5); HAIR = mat("hair", "3A2117", .42, vary=.35, coat=.2); PJ = mat("pj", "2F6F8F", .85, bump=.35, bscale=240, vary=.10); PJ2 = mat("pj2", "F0E2C0", .85, bump=.35, bscale=240)
SOCK = mat("sock", "C9553A", .9, bump=.6, bscale=260); WHITE = mat("eyewhite", "F7F5F0", .12, coat=.6); IRIS = mat("iris", "5B8C3E", .15, coat=1); BLACK = mat("black", "0B0A0C", .12, coat=1); SPARK = glow("spark", "FFFFFF", 6); COOKIE = mat("cookie", "C98B4A", .85, bump=.9, bscale=70, vary=.25); CHOC = mat("choc", "3B1C10", .35); TIN = mat("tin", "C9B27A", .3, .9, bump=.05); CORK = mat("cork", "B98A5A", .9, bump=.6, bscale=120, vary=.3)
GLASS = glass("glass", "E6F4F2", bump=.05 if SHOT != "inside" else .008); CRACK = glow("crack", "FFE3B0", 9); EMBER = glow("ember", "FF9A3C", 7); SPLIT = glass("split", "EAF6F4", lit=.10); MILK = mat("milk", "F6F1E6", .3, sss=.2)

# ------------------------------------------------------------ shapes
def rbox(name, size, m, loc=(0, 0, 0), r=.02, rot=None, parent=None, seg=5, taper=1.):
    x, y, z = (s / 2 for s in size); v = [(a * x * (taper if c < 0 else 1), b * y * (taper if c < 0 else 1), c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]; o = mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, True)
    b = o.modifiers.new("b", "BEVEL"); b.width = min(r, min(size) * .499); b.segments = seg; b.harden_normals = False; o.matrix_basis = Matrix.Translation(loc) @ (rot or Matrix.Identity(4)); o.parent = parent; return o
def lathe(name, prof, m, loc=(0, 0, 0), n=72, parent=None, sub=0):
    v = [(r * math.cos(6.28318 * i / n), r * math.sin(6.28318 * i / n), z) for r, z in prof for i in range(n)]; f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    for j, up in ((0, 0), (len(prof) - 1, 1)):
        if prof[j][0] > 1e-6: f.append(tuple(j * n + i for i in (range(n) if up else range(n - 1, -1, -1))))
    o = mesh(name, v, f, m, True); o.location = loc; o.parent = parent; o.data.set_sharp_from_angle(angle=math.radians(50)); return o
def ball(name, r, m, loc, parent=None, rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20); o = bpy.context.object; o.name = name; o.data.materials.append(m); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.parent = parent; o.matrix_basis = Matrix.Translation(loc) @ (rot or Matrix.Identity(4)) @ Matrix.Diagonal((*r, 1)); return o
def lock(name, pts, r, m, parent=None, flat=.55, n=14):
    """one thick lock of hair: a bent strand, flat, pointed at the end"""
    P = [V(p) for p in pts]; path = []
    for i in range(n + 1):
        u = i / n * (len(P) - 1); k = min(int(u), len(P) - 2); f = u - k; a, b, c, d = P[max(k - 1, 0)], P[k], P[k + 1], P[min(k + 2, len(P) - 1)]; path.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    v, s = [], 10; side = None
    for i, p in enumerate(path):
        d = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized(); out = (p - V((0, .01, .10))).normalized(); side = d.cross(out).normalized(); up = side.cross(d); w = r * min(1, .45 + 2 * i / n) * max(.02, 1 - (i / n) ** 2.6) ** .85
        v += [p + side * w * math.cos(6.283 * j / s) + up * w * flat * math.sin(6.283 * j / s) for j in range(s)]
    f = [(i * s + j, i * s + (j + 1) % s, (i + 1) * s + (j + 1) % s, (i + 1) * s + j) for i in range(n) for j in range(s)] + [tuple(range(s - 1, -1, -1)), tuple(range(n * s, n * s + s))]; o = mesh(name, v, f, m, True); o.parent = parent; return o
def rope(name, pts, r, m, res=3, parent=None):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True; s = c.splines.new("NURBS"); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 3
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    c.materials.append(m); o = link(bpy.data.objects.new(name, c)); o.parent = parent; return o
def rot(x=0, y=0, z=0): return Matrix.Rotation(math.radians(z), 4, "Z") @ Matrix.Rotation(math.radians(y), 4, "Y") @ Matrix.Rotation(math.radians(x), 4, "X")

# ------------------------------------------------------------ the boy
class Kid:
    """block boy in pyjamas. face(): eyes 0..1.4 open, look (side, up) -1..1, brow (height, worry), mouth 'o', 'smile', 'line', 'grin'"""
    H = (.33, .29, .29)
    def __init__(s, loc=(0, .43, 0), lean=0, sit=False):
        s.root = link(bpy.data.objects.new("kid", None)); s.root.location = loc; h = .10 if sit else .50; s.chest = link(bpy.data.objects.new("chest", None)); s.chest.parent = s.root; s.chest.matrix_basis = Matrix.Translation((0, 0, h)) @ rot(lean)
        rbox("torso", (.30, .19, .38), PJ, (0, 0, .19), .05, parent=s.chest); [rbox("button", (.022, .012, .022), PJ2, (0, -.098, .09 + i * .085), .005, parent=s.chest) for i in range(3)]; rope("collar", [(-.085, -.075, .375), (-.05, -.105, .345), (0, -.108, .315), (.05, -.105, .345), (.085, -.075, .375), (.06, .07, .385), (-.06, .07, .385), (-.085, -.075, .375)], .014, PJ2, parent=s.chest)
        for q in (-1, 1): rope("pipe", [(q * .118, -.099, .03), (q * .118, -.099, .34)], .004, PJ2, parent=s.chest)
        s.neck = link(bpy.data.objects.new("neck", None)); s.neck.parent = s.chest; s.neck.location = (0, 0, .385); ball("throat", (.055, .055, .05), SKIN, (0, 0, 0), s.chest).location = (0, 0, .385)
        for q in (-1, 1):
            if sit: rbox("leg", (.135, .42, .135), PJ, (q * .078, -.22, .07), .045, parent=s.root); rbox("cuff", (.143, .035, .143), PJ2, (q * .078, -.42, .07), .012, parent=s.root); rbox("foot", (.125, .09, .19), SOCK, (q * .08, -.475, .10), .045, rot(-8, 0, q * 8), s.root)
            else: rbox("leg", (.14, .17, .46), PJ, (q * .078, 0, .29), .045, parent=s.root); rbox("cuff", (.148, .178, .035), PJ2, (q * .078, 0, .075), .012, parent=s.root); rbox("foot", (.13, .22, .075), SOCK, (q * .08, -.035, .038), .035, parent=s.root)
    def head(s, yaw=0, nod=0, roll=0, eyes=1., look=(0, 0), brow=(0, 0), mouth="o", pull=0.):
        s.neck.matrix_basis = Matrix.Translation((0, 0, .385)) @ rot(nod, roll, yaw); n = s.neck; w, d, h = s.H; F = -d / 2; rbox("head", (w, d, h), SKIN, (0, 0, .03 + h / 2), .085, parent=n, seg=9)
        for q in (-1, 1):
            e = Matrix.Translation((q * .076, F + .004, .160)); eh = .043 * eyes; ball("white", (.036, .016, eh), WHITE, e.translation, n); x, z = q * .076 + look[0] * .010 - q * .004, .160 + look[1] * .012
            ball("iris", (.0225, .008, min(.0265, eh * .95)), IRIS, (x, F - .0085, z), n); ball("pupil", (.0145, .006, min(.018, eh * .8)), BLACK, (x, F - .0125, z), n); ball("shine", (.0052, .003, .0065), SPARK, (x - .008, F - .0178, z + .010), n); ball("shine", (.0025, .002, .003), SPARK, (x + .007, F - .0178, z - .009), n)
            rope("lash", [(q * .076 + .037 * math.cos(a), F - .0095, .160 + eh * 1.02 * math.sin(a)) for a in np.linspace(.25, 2.9, 9)], .0042, HAIR, parent=n); b = .222 + .014 * brow[0]; rope("brow", [(q * .040, F - .006, b + .018 * brow[1]), (q * .075, F - .010, b + .010 + .006 * brow[1]), (q * .112, F - .002, b - .012 * brow[1])], .0072, HAIR, parent=n)
            ball("cheek", (.024, .006, .015), mat("blush", "F0907A", .6), (q * .112, F + .006, .102), n); ball("ear", (.022, .032, .04), SKIN, (q * (w / 2 + .004), .012, .148), n); ball("earin", (.008, .018, .025), mat("earin", "D98C6C", .6), (q * (w / 2 + .021), .006, .148), n)
        ball("nose", (.017, .016, .014), SKIN, (0, F - .006, .124), n)
        if mouth == "o": ball("mouth", (.021, .010, .027), LIP, (0, F - .001, .076), n); ball("tongue", (.014, .006, .011), mat("tongue", "D8685F", .4), (0, F - .007, .063), n)
        elif mouth == "grin": ball("mouth", (.040, .010, .022), LIP, (0, F - .001, .080), n); rbox("teeth", (.056, .008, .013), WHITE, (0, F - .008, .091), .003, parent=n)
        else: k = {"smile": -.013, "line": 0, "sad": .010}[mouth]; rope("mouth", [(-.036, F - .002, .082), (-.018, F - .006, .082 + k * .8), (0, F - .007, .082 + k), (.018, F - .006, .082 + k * .8), (.036, F - .002, .082)], .0042, LIP, parent=n)
        r = np.random.RandomState(5); top = .03 + h; rbox("cap", (w + .022, d + .022, .12), HAIR, (0, .006, top - .035), .058, parent=n, seg=7); rbox("backhair", (w + .02, .09, .23), HAIR, (0, d / 2 - .028, top - .11), .042, parent=n)
        p = lambda a: V(a) + V((0, -pull * .075, 0))                                       # pull = hair drawn forwards by the hole
        for i, x in enumerate(np.linspace(-.150, .150, 9)): L = .058 + .022 * r.rand(); lock("fringe", [(x * .8, -.02, top + .024), (x * .98, F - .008, top + .006), p((x * 1.04 + .010, F - .026, top - .035)), p((x * 1.0 + .026 * (r.rand() - .3), F - .024 - pull * .05, top - L))], .024 + .004 * r.rand(), HAIR, n)
        for i in range(16):
            a = r.rand() * 6.283; q = .4 + .6 * r.rand(); x, y = math.cos(a) * w * .42 * q, math.sin(a) * d * .42 * q; u = .035 + .035 * r.rand(); lock("tuft", [(x * .7, y * .7, top + .004), (x * .95, y * .95, top + .020), p((x * 1.25, y * 1.25 - pull * .02, top + .016 + u * .25)), p((x * 1.55 + .012, y * 1.55 - pull * .04, top - .006 + u * .25))], .030 + .006 * r.rand(), HAIR, n)
        for q in (-1, 1):
            for i in range(4): y = .075 - i * .05; lock("side", [(q * (w / 2 - .02), y, top + .01), (q * (w / 2 + .013), y - .004, top - .035), p((q * (w / 2 + .017), y - .010, top - .08)), p((q * (w / 2 + .008), y - .022, top - .125 + .02 * (i == 1)))], .025, HAIR, n)
    def arm(s, q, hand, elbow=(0, 0, 0), palm=None, grip=False):
        bpy.context.view_layer.update(); sh = s.chest.matrix_world @ V((q * .178, 0, .315)); H = V(hand); L = .19; d = H - sh; dist = min(d.length, 2 * L * .985); H = sh + d.normalized() * dist; mid = (sh + H) / 2; pole = V((q * .9, .35, -.55)) + V(elbow); pole = (pole - d.normalized() * pole.dot(d.normalized())).normalized(); E = mid + pole * math.sqrt(max(L * L - dist * dist / 4, 0))
        def seg(a, b, w, m, name, ext=.04): k = (b - a).normalized(); return rbox(name, (w, w, (b - a).length + ext), m, (a + b) / 2, w * .36, k.to_track_quat("Z", "Y").to_matrix().to_4x4())
        ball("shoulder", (.063, .063, .063), PJ, sh); seg(sh, E, .098, PJ, "upper", .05); seg(E, H, .090, PJ, "fore", 0); k = (H - E).normalized(); rbox("cuff", (.10, .10, .03), PJ2, H - k * .015, .012, k.to_track_quat("Z", "Y").to_matrix().to_4x4())
        R = k.to_track_quat("Z", "Y").to_matrix().to_4x4() if palm is None else palm; M = Matrix.Translation(H + k * .02) @ R; ball("wrist", (.034, .034, .034), SKIN, H + k * .012); h = link(bpy.data.objects.new("hand", None)); h.matrix_world = M                          # hand: z = fingers, -y = inside
        rbox("palm", (.078, .038, .066), SKIN, (0, 0, .030), .018, parent=h)
        for i in range(4):
            x = (i - 1.5) * .0195; ln = (.040, .046, .044, .034)[i]; c = 58 if grip else 16
            a = V((x, 0, .056)); b = a + V((0, -math.sin(math.radians(c * .5)) * ln * .6, math.cos(math.radians(c * .5)) * ln * .6)); e = b + V((0, -math.sin(math.radians(c * 1.35)) * ln * .55, math.cos(math.radians(c * 1.35)) * ln * .55)); rope("finger", [a, b, b, e], .0098, SKIN, 5, h)
        t = V((-q * .036, -.004, .018)); rope("thumb", [t, t + V((-q * .018, -.016, .016)), t + V((-q * (.006 if grip else .020), -.036, .040))], .0112, SKIN, 5, h); return h

# ------------------------------------------------------------ the room
DESK = .75; JAR = V((0, -.06, DESK + .006)); JR, JH = .078, .190
def room(empty=False):
    mesh("floor", [(-2, -3, 0), (2, -3, 0), (2, 1.5, 0), (-2, 1.5, 0)], [(0, 1, 2, 3)], FLOOR); [rbox("gap", (.006, 4.5, .002), DARKW, (x, -.75, 0), .0008) for x in np.arange(-1.9, 2, .16)]
    rbox("wall", (4, .1, 2.8), WALL, (0, 1.55, 1.4), .002); rbox("wallL", (.1, 5, 2.8), WALL, (-1.6, -.9, 1.4), .002); rbox("wallR", (.1, 5, 2.8), WALL, (1.6, -.9, 1.4), .002); rbox("skirting", (4, .03, .16), PANEL, (0, 1.49, .08), .008); rbox("rail", (4, .035, .05), PANEL, (0, 1.49, .88), .01); [rbox("board", (.105, .02, .72), PANEL, (x, 1.495, .5), .006) for x in np.arange(-1.55, 1.6, .115)]; rbox("skirtingL", (.03, 5, .16), PANEL, (-1.545, -.9, .08), .008)
    # window with moon
    wx, wz = -.50, 1.55; sky = bpy.data.materials.new("sky"); sky.use_nodes = True; n = sky.node_tree; n.nodes.clear(); im = np.zeros((512, 384, 4), "f4"); y, x = np.mgrid[0:1:512j, 0:1:384j]; im[..., 0], im[..., 1], im[..., 2], im[..., 3] = .02 + .05 * (1 - y), .05 + .12 * (1 - y), .16 + .22 * (1 - y), 1
    m = np.hypot((x - .62) * .75, y - .66); im[..., :3] += (np.exp(-(m / .16) ** 2) * .25)[..., None] * np.array([.6, .8, 1]); d = np.clip((.075 - m) * 160, 0, 1)[..., None]; im[..., :3] = im[..., :3] * (1 - d) + d * np.array([2.2, 2.3, 2.1]) * (1 - .22 * np.clip(np.sin(x * 60) * np.sin(y * 47), 0, 1))[..., None]
    for _ in range(90): i, j = rnd.randint(200, 512), rnd.randint(0, 384); im[i:i + 2, j:j + 2, :3] += rnd.rand() * 1.3 * (m[i, j] > .1)
    hill = .22 + .05 * np.sin(x * 7) + .03 * np.sin(x * 17 + 1); im[y < hill, :3] = (.012, .025, .05); I = bpy.data.images.new("sky", 384, 512, float_buffer=True); I.pixels.foreach_set(im.ravel()); I.pack(); t, e, o = n.nodes.new("ShaderNodeTexImage"), n.nodes.new("ShaderNodeEmission"), n.nodes.new("ShaderNodeOutputMaterial"); t.image = I; n.links.new(t.outputs[0], e.inputs[0]); n.links.new(e.outputs[0], o.inputs[0]); e.inputs[1].default_value = 1.3
    s = mesh("sky", [(wx - .33, 1.488, wz - .44), (wx + .33, 1.488, wz - .44), (wx + .33, 1.488, wz + .44), (wx - .33, 1.488, wz + .44)], [(0, 1, 2, 3)], sky); s.data.uv_layers.new().data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    for a, b in (((.72, .06, .05), (wx, 1.47, wz - .45)), ((.72, .06, .05), (wx, 1.47, wz + .45)), ((.05, .058, 1.0), (wx - .345, 1.47, wz - .01)), ((.05, .058, 1.0), (wx + .345, 1.47, wz - .01)), ((.022, .04, .9), (wx, 1.475, wz)), ((.68, .04, .022), (wx, 1.475, wz + .04)), ((.84, .13, .035), (wx, 1.44, wz - .49))): rbox("frame", a, PANEL, b, .008)
    if empty: return
    for q in (-1, 1):                                                                       # curtains: a folded sheet
        v = [(wx + q * (.46 + .015 * math.sin(i * .9)) + (i / 23 - .5) * .24, 1.40 + .026 * math.sin(i * 1.55), z) for z in np.linspace(.92, 2.12, 8) for i in range(24)]; o = mesh("curtain", v, [(j * 24 + i, j * 24 + i + 1, (j + 1) * 24 + i + 1, (j + 1) * 24 + i) for j in range(7) for i in range(23)], CURT, True); o.modifiers.new("s", "SOLIDIFY").thickness = .006
    rope("rod", [(wx - .66, 1.40, 2.14), (wx + .66, 1.40, 2.14)], .012, TIN)
    # shelf wall on the right
    for z in (1.02, 1.38, 1.74): rbox("shelf", (.98, .24, .03), DARKW, (.72, 1.38, z), .005)
    rbox("side", (.03, .24, 1.1), DARKW, (.24, 1.38, 1.45), .005); cols = ["B5442F", "D9A23C", "2F6B5E", "7A3E63", "35557F", "C9C0A6", "8C5A34", "4E7A4A"]
    for z, a, b in ((1.035, .28, .72), (1.395, .52, 1.12), (1.755, .28, .66)):
        x = a
        while x < b: w, h = .025 + .028 * rnd.rand(), .18 + .09 * rnd.rand(); c = cols[rnd.randint(8)]; rbox("book", (w, .16, h), mat("bk", c, .6, bump=.1), (x + w / 2, 1.36 + .02 * rnd.rand(), z + h / 2), .004, rot(0, 6 * (rnd.rand() < .12), 0)); [rbox("band", (w + .002, .162, .006), TIN, (x + w / 2, 1.36, z + h * k), .001) for k in (.16, .84)]; x += w + .003
    rocket(V((.95, 1.35, 1.035))); rbox("plantpot", (.11, .11, .10), mat("pot", "C2673F", .8, bump=.2), (.36, 1.34, 1.446), .02, taper=.75)
    for i in range(13): a = i * 2.4; lock("leaf", [(.36, 1.34, 1.49), (.36 + .04 * math.cos(a), 1.34 + .04 * math.sin(a), 1.56 + .02 * (i % 3)), (.36 + .11 * math.cos(a), 1.34 + .08 * math.sin(a), 1.56 + .03 * (i % 4)), (.36 + .15 * math.cos(a), 1.34 + .10 * math.sin(a), 1.50 + .03 * (i % 4))], .018, LEAF, flat=.12)
    ball("globe", (.085, .085, .085), GLOBE, (.86, 1.35, 1.90)); lathe("globefoot", [(.05, 0), (.05, .012), (.012, .02), (.012, .055)], TIN, (.86, 1.35, 1.755)); rope("arc", [(.86 + .1 * math.sin(a), 1.35, 1.90 - .1 * math.cos(a)) for a in np.linspace(0, 3.0, 9)], .005, TIN)
    pts = [(-1.5 + 3.0 * i / 40, 1.42, 2.36 - .10 * abs(math.sin(i / 40 * 9.42))) for i in range(41)]; rope("wire", pts, .003, BLACK); [ball("bulb", (.014, .014, .019), BULB, (p[0], p[1] - .004, p[2] - .022)) for p in pts[1::2]]
    rbox("poster", (.42, .006, .56), POSTER, (-1.18, 1.493, 1.62), .001); uvq = None
def rocket(p):
    lathe("rocket", [(.0, .27), (.018, .245), (.036, .20), (.044, .14), (.040, .07), (.028, .03), (.02, .03)], mat("rk", "E9E3D3", .3, coat=.5), p); lathe("nose", [(0, .275), (.019, .248), (.0375, .20), (.0375, .195)], RED, p); [rbox("rfin", (.006, .045, .08), RED, p + V((.045 * math.cos(a), .045 * math.sin(a), .045)), .002, Matrix.Rotation(a + 1.571, 4, "Z")) for a in (.4, 2.5, 4.6)]; ball("port", (.014, .006, .014), IRIS, p + V((0, -.042, .15)))
def label(m, h=.064, half=.62, seg=24, r=JR + .0012, z0=.020):
    v = [(JAR.x + r * math.sin(a), JAR.y - r * math.cos(a), JAR.z + z0 + z) for z in (0, h) for a in np.linspace(-half, half, seg + 1)]; o = mesh("label", v, [(i, i + 1, seg + 2 + i, seg + 1 + i) for i in range(seg)], m, True); o.visible_shadow = False; o.data.uv_layers.new().data.foreach_set("uv", [c for i in range(seg) for c in (i / seg, 0, (i + 1) / seg, 0, (i + 1) / seg, 1, i / seg, 1)]); return o
def jar(p=JAR, lid=True):
    R, H, T = JR, JH, .0045; prof = [(0, .002), (R * .8, 0), (R * .96, .006), (R, .02), (R, H * .80), (R * .95, H * .87), (R * .80, H * .92), (R * .78, H * .94), (R * .83, H * .95), (R * .83, H * .975), (R * .78, H * .985), (R * .80, H), (R * .75, H), (R * .72, H * .985), (R * .72, H * .93), (R * .90, H * .86), (R - T, H * .79), (R - T, .024), (R * .90, .011), (0, .010)]
    if p.z > .5: lathe("coaster", [(0, 0), (.088, 0), (.090, .002), (.089, .0062), (0, .0062)], CORK, p - V((0, 0, .0063)))      # without it the jar seems to float
    return lathe("jar", prof, GLASS, p)
def lid(p, m): lathe("lid", [(0, .004), (JR * .80, .004), (JR * .86, 0), (JR * .87, .004), (JR * .87, .026), (JR * .84, .030), (0, .031)], TIN, p).matrix_basis = Matrix.Translation(p) @ m
def cookie(p, m=None, r=.036, bite=False, seed=1):
    q = np.random.RandomState(seed); n = 40; pr = [(0, .010), (.6, .0115), (.88, .009), (1, .004), (.97, -.002), (.8, -.005), (0, -.005)]; v = []
    for a, z in pr:
        for i in range(n):
            t = 6.283 * i / n; R = r * a * (1 + .03 * math.sin(3 * t + seed) + .02 * math.sin(7 * t)); x, y = R * math.cos(t), R * math.sin(t)
            if bite:
                for bx, by, br in ((r * 1.02, 0, r * .42), (r * .80, r * .62, r * .38), (r * .80, -r * .60, r * .36)):
                    d = math.hypot(x - bx, y - by)
                    if d < br: k = br / max(d, 1e-6); x, y = bx + (x - bx) * k, by + (y - by) * k
            v.append((x, y, z * r / .036))
    o = mesh("cookie", v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(pr) - 1) for i in range(n)][::-1], COOKIE, True); o.matrix_world = Matrix.Translation(p) @ (m or Matrix.Identity(4))
    for i in range(9):
        a, s = q.rand() * 6.283, r * (.15 + .65 * q.rand()); x, y = s * math.cos(a), s * math.sin(a)
        if bite and x > r * .28: continue
        ball("chip", (.0055, .0048, .004), CHOC, (x, y, .0105 * r / .036), o)
    return o
def pencil(p, m, col, L=.16):
    e = link(bpy.data.objects.new("pencil", None)); e.matrix_world = Matrix.Translation(p) @ m; lathe("body", [(.0042, .012), (.0042, L * .86)], mat("pc", col, .35, coat=.4), n=6, parent=e); lathe("tip", [(.0042, L * .86), (.0012, L * .97)], PJ2, n=6, parent=e); lathe("lead", [(.0012, L * .97), (0, L)], BLACK, n=6, parent=e); lathe("rubber", [(.0043, 0), (.0043, .012)], RED, n=12, parent=e); return e
def sheet(p, m, mt, w=.15, h=.20, curl=.03):
    n = 10; v = [((i / n - .5) * w, (j / n - .5) * h, curl * math.sin(i / n * 3.1) * (j / n) + curl * .8 * (j / n) ** 2) for j in range(n + 1) for i in range(n + 1)]; o = mesh("paper", v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], mt, True); o.data.uv_layers.new().data.foreach_set("uv", [c for j in range(n) for i in range(n) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)) for c in (a / n, b / n)]); o.matrix_world = Matrix.Translation(p) @ m; return o
def book(p, m, col, size=(.17, .23, .03)):
    e = link(bpy.data.objects.new("book", None)); e.matrix_world = Matrix.Translation(p) @ m; w, d, h = size; c = mat("cover", col, .55, bump=.12); rbox("pages", (w - .008, d - .010, h - .006), PAGES, (.002, 0, 0), .002, parent=e); [rbox("cover", (w, d, .004), c, (0, 0, z), .0018, parent=e) for z in (-h / 2, h / 2)]; rbox("spine", (.005, d, h + .003), c, (-w / 2, 0, 0), .002, parent=e); return e

CURT = mat("curtain", "8E3B46", .9, bump=.3, bscale=200, vary=.2); LEAF = mat("leaf", "3F7D46", .5, vary=.35); RED = mat("red", "B83A2B", .35, coat=.4); GLOBE = mat("globe", "2E6C95", .3, vary=.0, coat=.5); BULB = glow("bulb", "FFCB8A", 3.2); PAGES = mat("pages", "EADFC4", .9, bump=.4, bscale=300)
def lab(text, size=118, ink=(150, 32, 26), emit=0.):
    def d(D, w, h, f):
        for i in range(260): x, y = rnd.randint(w), rnd.randint(h); D.point((x, y), (222, 208, 176))
        D.rounded_rectangle((16, 16, w - 16, h - 16), 26, outline=ink, width=9); L = text.split("\n"); s = size
        for i, l in enumerate(L): F = f(s); b = D.textbbox((0, 0), l, font=F); y = h / 2 + (i - (len(L) - 1) / 2) * s * .92; D.text((w / 2 - (b[0] + b[2]) / 2, y - (b[1] + b[3]) / 2), l, font=F, fill=ink, stroke_width=3, stroke_fill=ink)
    return picture("lab", (640, 448), d, emit=emit)
def draw_poster(D, w, h, f):
    D.rectangle((0, 0, w, h), fill=(26, 38, 66)); D.ellipse((w * .2, h * .22, w * .8, h * .22 + w * .6), fill=(226, 160, 74)); D.ellipse((w * .03, h * .22 + w * .25, w * .97, h * .22 + w * .35), outline=(240, 224, 190), width=9)
    for i in range(70): x, y = rnd.randint(w), rnd.randint(h); D.ellipse((x, y, x + 3, y + 3), fill=(240, 232, 210))
    F = f(76); b = D.textbbox((0, 0), "PLANETS", font=F); D.text((w / 2 - b[2] / 2, h * .82), "PLANETS", font=F, fill=(240, 224, 190))
POSTER = picture("poster", (420, 560), draw_poster)
def draw_home(D, w, h, f):
    [D.line((0, y, w, y), fill=(178, 200, 214), width=2) for y in range(60, h, 34)]; D.text((30, 16), "My Pet  by Tim", font=f(46), fill=(50, 60, 110)); D.ellipse((w * .3, h * .35, w * .7, h * .35 + w * .4), fill=(30, 28, 34)); D.ellipse((w * .16, h * .35 + w * .13, w * .84, h * .35 + w * .27), outline=(224, 130, 40), width=9); D.text((w * .3, h * .74), "He is small.", font=f(44), fill=(50, 60, 110))
HOME = picture("home", (420, 560), draw_home)
def desk():
    rbox("top", (1.5, .66, .04), WOOD, (0, -.03, DESK - .02), .008); [rbox("dleg", (.06, .06, .71), WOOD, (x, y, .355), .01) for x in (-.70, .70) for y in (-.31, .25)]; rbox("apron", (1.38, .02, .09), WOOD, (0, -.32, DESK - .085), .004)
def plate(p): lathe("plate", [(0, .004), (.055, .004), (.062, .006), (.092, .015), (.094, .017), (.092, .019), (.060, .011), (0, .009)], mat("plate", "DCE6EA", .2, coat=.6), p)
def milk(p): lathe("mug", [(0, .0), (.030, 0), (.033, .004), (.036, .10), (.034, .10), (.031, .008), (0, .008)], glass("mug", "F2FAF8"), p); lathe("milk", [(0, .0085), (.0305, .0085), (.0325, .062), (0, .062)], MILK, p)
def cup(p):
    lathe("cup", [(0, 0), (.034, 0), (.036, .004), (.038, .09), (.035, .09), (.033, .006), (0, .006)], RED, p)

# ------------------------------------------------------------ light, camera, picture
def lights(moon=1., fill=1., rim=1.):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = lin("28405F"); w.node_tree.nodes["Background"].inputs[1].default_value = .16 * fill
    for p, at, e, s, c in (((-.5, 1.10, 1.95), (.1, -.2, .8), 24 * moon, .6, "9CC4FF"), ((-1.35, -1.7, 2.1), (0, .2, 1), 9 * fill, 1.2, "6E9BDA"), ((1.2, 1.1, 2.0), (0, .4, 1.2), 14 * rim, .5, "7FB2FF")):
        l = bpy.data.lights.new("a", "AREA"); l.energy, l.size, l.color = e, s, lin(c)[:3]; o = link(bpy.data.objects.new("a", l)); o.location = p; o.rotation_euler = (V(at) - V(p)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = o.visible_transmission = False
def shoot(pos, at, fov=38, roll=0, focus=None, fstop=2.8, expo=0.):
    cam = link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))); sc.camera = cam; C.apply_camera(cam, {"cam": dict(pos=pos, at=at, fov=fov, roll=roll), "shake": [0] * 5}); cam.data.clip_start = .004
    if focus is not None: cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (V(focus) - V(pos)).length; cam.data.dof.aperture_fstop = fstop
    r = sc.render; r.engine = "CYCLES"; c = sc.cycles; c.samples = SPP; c.use_denoising = True; c.max_bounces = 12; c.transmission_bounces = 12; c.transparent_max_bounces = 64; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False; r.resolution_x, r.resolution_y = int(1080 * SC), int(1920 * SC); r.threads_mode = "FIXED"; r.threads = int(os.environ.get("THREADS", 2)); sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = expo; r.filepath = OUT; bpy.ops.render.render(write_still=True)
    import cv2; im = cv2.imread(OUT).astype("f4") / 255; H, W = im.shape[:2]; k = H / 1920; hot = im * np.clip((im.max(2) - .72) / .28, 0, 1)[..., None] ** 1.5; g = sum(cv2.GaussianBlur(hot, (0, 0), s * k) * w for s, w in ((6, .30), (26, .26), (80, .22))); im = 1 - (1 - im) * (1 - np.clip(g, 0, 1) * .7); y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; im *= (1 - .30 * np.clip(x * x * .55 + y * y * .8 - .35, 0, 2))[..., None]; im += np.random.RandomState(1).normal(0, .008, (H, W, 1)); cv2.imwrite(OUT, np.clip(im * 255, 0, 255).astype("u1"))
def on_jar(cx, cz): return lambda x, y: (lambda a, z: None if not .012 < z < JH * .82 else ((JAR.x + (JR + .0004) * math.sin(a), JAR.y - (JR + .0004) * math.cos(a), JAR.z + z), (math.sin(a), -math.cos(a), 0)))(cx + x / JR, cz + y)
def dust(n, box, seed=2, m=None, r=.0011): q = np.random.RandomState(seed); a, b = np.array(box[0]), np.array(box[1]); streaks("dust", [(p, p, r * (.5 + q.rand())) for p in (a + (b - a) * q.rand(3) for _ in range(n))], m or glow("mote", "BFD6FF", 1.2))
def flying(items, centre, u, floor=DESK):
    """things of the desk on their way into the jar: every one at its own place of the same spiral"""
    for i, (make, p, k) in enumerate(items): q = C.spiral(p, tuple(centre), u * k, 1.1); make(V(q), rot(40 * k + i * 71 % 360, i * 47 % 90, i * 133 % 360))

if SHOT == "feed":
    room(); desk(); jar(); label(lab("DO NOT\nFEED")); lid(JAR + V((.165, -.10, -.006)), rot()); H = Hole(); e = (.26, -1.42, 1.17); H.set(JAR + V((0, 0, .118)), .0125, e, .4, (1.2, .25), 1.1)
    plate(V((-.33, -.13, DESK))); cookie(V((-.35, -.14, DESK + .016)), seed=2); cookie(V((-.305, -.105, DESK + .021)), rot(8, 10, 40), seed=3); cookie(V((-.33, -.15, DESK + .033)), rot(-4, 5, 90), seed=4); milk(V((-.45, .06, DESK))); cup(V((.40, .12, DESK))); [pencil(V((.40 + .012 * math.cos(i * 1.3), .12 + .012 * math.sin(i * 1.3), DESK + .01)), rot(9 * math.sin(i * 2.1), 11 * math.cos(i * 1.7), 0), c) for i, c in enumerate(("D9A23C", "2F6B5E", "35557F", "B5442F", "E9E3D3"))]; sheet(V((.30, -.22, DESK + .003)), rot(0, 0, -14), HOME, curl=.004); pencil(V((.19, -.27, DESK + .005)), rot(90, 0, 60), "D9A23C")
    book(V((.60, -.02, DESK + .017)), rot(0, 0, 12), "2F6B5E"); book(V((.605, -.025, DESK + .049)), rot(0, 0, -6), "B5442F", (.16, .21, .028))
    k = Kid((-.13, .42, .05), 10); k.head(14, 10, 4, 1.12, (.45, -.7), (1, .3), "smile"); h = k.arm(1, (.140, .09, .995), (3, .3, -.4), grip=True); bpy.context.view_layer.update(); p = h.matrix_world @ V((0, -.040, .085)); cookie(p, rot(78, 0, 12) @ rot(0, 0, 200), .032, True, 5); k.arm(-1, (-.25, .18, .80), (0, 0, 0), palm=rot(95, 0, 10))
    ball("crumb", (.0085, .007, .0075), COOKIE, p + V((-.030, 0, -.028))); [ball("crumb", (r, r * .8, r * .9), COOKIE, JAR + V((x, .004 * i, z))) for i, (x, z, r) in enumerate(((.014, .235, .0060), (.004, .212, .0040), (-.004, .196, .0030), (.007, .182, .0023)))]
    dust(90, ((-.7, -.4, .8), (.7, 1, 1.9)), r=.0008); lights(1.3, 2.0); shoot(e, (-.01, .1, 1.09), 39, 0, JAR + V((0, 0, .1)), 7, .75)
elif SHOT == "grow":
    room(); desk(); jar(); label(lab("DO NOT\nFEED")); H = Hole(); e = (-.36, -1.05, 1.05); c = JAR + V((0, 0, .118)); H.set(c, .021, e, 1.1, (1.2, .3), 2.6); lid(JAR + V((.16, .05, .06)), rot(50, 30, 0)); plate(V((-.24, -.02, DESK)))
    top = JAR + V((0, 0, .25)); q = np.random.RandomState(8)
    cookie(V((-.045, -.10, .985)), rot(62, 20, 30), .030, seed=2); cookie(V((.10, -.10, 1.035)), rot(70, 30, 10), .030, True, 3); sheet(V((.235, .08, 1.10)), rot(58, -24, -30), HOME, curl=.05); [pencil(V(p), rot(*r), c_, .13) for p, r, c_ in (((-.245, -.10, 1.005), (0, 108, 0), "D9A23C"), ((.10, -.12, .945), (-50, 60, 0), "2F6B5E"), ((.12, .0, 1.20), (150, 20, 0), "B5442F"))]
    P = [V((math.cos(a) * d + top.x, math.sin(a) * d * .5 + top.y - .03, .950 + (.02 + d * .32) * q.rand())) for a, d in ((q.rand() * 6.283, .02 + .24 * q.rand() ** 1.3) for _ in range(190))]; P = [p for p in P if p.x > -.13]; streaks("crumbs", [(p, p + (V((top.x, top.y, .93)) - p).cross(V((0, .3, 1))).normalized() * .012 + (V((top.x, top.y, .93)) - p) * .06, .0006 + .0011 * q.rand()) for p in P], EMBER)
    k = Kid((.0, .54, .05), -4); k.head(-8, 8, -4, 1.32, (-.1, -.85), (1.5, 1.2), "o", pull=.8); k.arm(1, (.27, .24, .815), (0, 0, 0), palm=rot(95, 0, -10)); k.arm(-1, (-.33, .24, .815), (0, 0, 0), palm=rot(95, 0, 10)); book(V((.55, -.02, DESK + .017)), rot(0, 0, 12), "2F6B5E")
    dust(120, ((-.5, -.4, .8), (.5, .3, 1.5)), r=.0008); lights(1., 1.2); shoot(e, (-.025, .05, 1.045), 41, 4, c, 6, .5)
elif SHOT == "crack":
    room(); desk(); jar(); label(lab("DO NOT\nFEED")); H = Hole(); e = (.15, -.60, .965); c = JAR + V((0, 0, .112)); H.set(c, .025, e, 1.7, (1.2, -.35), 2.2, size=1.02); marks = [4.6, 5.2, 5.6, 5.85]; g = C.steps(5.7, marks)
    crack_mesh("cracks", [web(3, 13, .095)], on_jar(.55, .105), .095 * (.35 + .65 * g), .0006, CRACK); crack_mesh("cracks2", [web(9, 8, .06, 3)], on_jar(-.62, .115), .045, .0004, CRACK); lid(V((-.135, .10, .815)), rot(62, 30, 0)); q = np.random.RandomState(4)
    streaks("splinter", [(p, p + d * (.004 + .012 * q.rand()), .0005 + .0007 * q.rand()) for p, d in ((V((JAR.x + (JR + .004 + .09 * q.rand() ** 2) * math.sin(a), JAR.y - (JR + .004 + .09 * q.rand() ** 2) * math.cos(a), JAR.z + .128 + .07 * (q.rand() - .5))), V((math.sin(a), -math.cos(a), q.normal() * .6)).normalized()) for a in (.55 + q.normal() * .35 for _ in range(80)))], EMBER)
    k = Kid((-.10, .56, -.01), 2); k.head(4, 10, 0, 1.4, (.1, -.85), (1.6, 1.3), "o", pull=.8); dust(60, ((-.3, -.2, .8), (.3, .3, 1.2)), r=.0006); lights(1, 1.2); shoot(e, (.0, -.02, .925), 35, -5, JAR + V((.03, -.07, .12)), 9, .4)
elif SHOT == "inside":
    room(); desk(); jar(); H = Hole(); e = V((0, JAR.y - .060, DESK + .070)); c = JAR + V((.018, .040, .052)); H.set(c, .0105, e, 2.2, (1.28, .42), .5); k = Kid((0, .50, -.13), 12); k.head(3, -6, 5, 1.38, (.12, -.45), (1.6, 1.1), "o", pull=.4)
    k.arm(1, (.24, .42, .45)); k.arm(-1, (-.24, .42, .45)); q = np.random.RandomState(6)
    ln = []
    for _ in range(420): a, d, z = q.rand() * 6.283, .016 + .05 * q.rand(), (q.rand() - .5) * .10; p = V((c.x + math.cos(a) * d, c.y + math.sin(a) * d * .9, c.z + z)); (math.hypot(p.x, p.y - JAR.y) < JR * .9 and (p - e).length > .026 and z < .012) and ln.append((p, p + V((-math.sin(a), math.cos(a), -z * 6)) * (.001 + .005 * q.rand()), .00014 + .00022 * q.rand()))
    streaks("in", ln, EMBER); lights(1, 1.6); shoot(e, (.0, .27, .895), 72, 0, (0, .27, .9), 22, .5)
elif SHOT == "burst":
    room(); c = JAR + V((0, 0, .12)); e = (.52, -1.95, .92); H = Hole(); H.set(c + V((-.02, 0, -.04)), .075, e, 2.6, (1.2, -.32), 20, size=1.15); q = np.random.RandomState(12)
    shards("shards", lambda u, v: (JAR.x + JR * math.cos(6.283 * u), JAR.y + JR * math.sin(6.283 * u), JAR.z + JH * v), 17, 11, c, AGE, SPLIT, 5, (1.6, 6.0), .003); shards("spray", lambda u, v: (JAR.x + JR * math.cos(6.283 * u), JAR.y + JR * math.sin(6.283 * u), JAR.z + JH * v), 34, 14, c, AGE * 1.2, SPLIT, 6, (1.2, 7.5), .0015)
    o = bpy.data.objects.new("d", None); rbox("top", (1.5, .66, .04), WOOD, (0, .02, DESK - .10), .008, rot(-7, 5, 3)); [rbox("dleg", (.06, .06, .71), WOOD, (x, y, .30), .01, rot(-7, 5, 3)) for x in (-.70, .70) for y in (-.27, .30)]
    k = Kid((-.05, .62, .30), -14); k.head(3, 14, -5, 1.4, (.1, -.8), (1.6, 1.2), "o", pull=-.9); k.arm(1, (.36, .50, 1.42), (.5, 0, -.5), palm=rot(10, 25, 10)); k.arm(-1, (-.44, .50, 1.36), (-.5, 0, -.5), palm=rot(10, -25, -10))
    for i in range(7): a = i * .9 + .3; d = .34 + .30 * q.rand(); cookie(c + V((math.cos(a) * d, -.12 - .3 * q.rand(), .10 + math.sin(a) * d)), rot(q.rand() * 360, q.rand() * 360, 0), .036, i % 3 == 0, i)
    for i, (p, r, col) in enumerate((((-.50, .10, 1.78), (30, 40, 20), "2F6B5E"), ((.50, .25, 1.62), (70, -30, 50), "B5442F"), ((.50, -.35, 1.08), (-40, 50, 10), "7A3E63"), ((-.44, -.55, .74), (20, 60, -40), "D9A23C"))): book(V(p), rot(*r), col)
    for i, (p, r) in enumerate((((-.42, -.30, 1.22), (50, 20, 30)), ((.24, .05, 1.88), (100, 40, 10)), ((.33, -.60, 1.33), (60, -50, 80)), ((-.13, -.75, .58), (30, 30, 0)))): sheet(V(p), rot(*r), HOME, curl=.06)
    for i in range(8):
        a = i * .8 + .1; d = .30 + .32 * q.rand(); i != 1 and pencil(c + V((math.cos(a) * d, -.1 - .5 * q.rand(), .08 + math.sin(a) * d)), rot(q.rand() * 360, q.rand() * 360, 0), ("D9A23C", "2F6B5E", "35557F", "B5442F")[i % 4])
    ln = []
    for _ in range(650): d = V(q.normal(size=3)).normalized(); d.z = d.z * .8 + .15; s = .10 + 1.0 * q.rand() ** 1.3; p = c + d * s; ln.append((p, p + d * (.008 + .05 * q.rand() * s), .0005 + .0013 * q.rand() ** 3))
    ln = [l for l in ln if (l[1] - V(e)).length > .7]; streaks("sparks", ln, EMBER); lights(1, 1.6, 1.6); shoot(e, (.0, .15, 1.13), 47, -6, (0, .5, 1.3), 8, .45)
elif SHOT == "last":
    room(True); e = (.62, -1.70, .74); k = Kid((0, .35, 0), 4, True); k.head(9, 13, 6, 1.0, (.35, -.7), (.5, .7), "smile"); h = k.arm(1, (.165, .02, .335), (.3, 0, -.6), palm=rot(82, 0, 10) @ rot(0, 0, 180)); H = Hole(); bpy.context.view_layer.update(); p = h.matrix_world @ V((0, -.02, .045)) + V((0, 0, .050)); H.set(p, .0125, e, 3.1, (1.2, .3), .9); g = k.arm(-1, (-.130, .10, .47), (-3, .3, -.4), grip=True); bpy.context.view_layer.update(); g = g.matrix_world @ V((0, -.040, .085)); cookie(g, rot(72, 0, 12), .034, True, 3); q = np.random.RandomState(3)
    for i in range(6): r = .0014 + .002 * q.rand(); f = i / 6; ball("crumb", (r, r, r), COOKIE, (g + V((.034, 0, -.004))).lerp(p, .15 + .75 * f) + V((0, 0, .018 * math.sin(3.14 * f))))
    global_p = JAR.copy(); JAR.xyz = (.33, -.12, 0); jar(JAR); label(lab("OK.\nONE MORE", 126, (40, 80, 120), .10)); JAR.xyz = global_p
    dust(110, ((-.9, -.6, .1), (.9, 1.2, 1.9))); lights(1.8, 2.2); shoot(e, (.03, .2, .47), 38, 0, (.05, .1, .5), 7, .8)
print("OK", SHOT)
