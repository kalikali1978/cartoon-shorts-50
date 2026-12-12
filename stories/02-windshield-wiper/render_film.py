"""FILM 01 proof: "The Lever That Cleaned Every Car" — 02-windshield-wiper.
GitHub render20 contract script (adapted from film01.py, same scene/staging):
  blender -b -y --factory-startup -P stories/02-windshield-wiper/render_film.py -- \
      --frames A-B --out DIR --samples N --pct N
1080x1920@24 base scaled by --pct; writes frame_%04d.png per frame into DIR;
env KIT_ROOT / ASSETS_DIR / BLENDER_BIN honoured; no baked absolute paths.
Per-film inputs (cards/ + tex/, 97 files) ship as story-inputs.zip beside this
script and are extracted next to it on first run if cards/ is absent (the
workflow only unzips kit-code.zip). Local extras kept: --frames 1,50,200,
--stills, --w/--h (only when --pct absent), --oidn.
Actual rick-style-short kit only: sets.py / props_lib.py / shotlib.EaseCam /
kit2/flatshade card_material. No substitute painter. Cycles CPU, seed 0
flicker lock (sets.render_settings), lean config: 4 spp default, no haze
volume, no grass scatter, OIDN BALANCED/FAST. 1584 frames @24fps incl. hold.
"""
import bpy, os, sys, json, math, random, time
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
# per-film inputs: extract story-inputs.zip (cards/ + tex/) on first run
if not os.path.isdir(os.path.join(HERE, "cards")):
    _zip = os.path.join(HERE, "story-inputs.zip")
    if os.path.isfile(_zip):
        import zipfile
        with zipfile.ZipFile(_zip) as _z: _z.extractall(HERE)
        print("extracted story-inputs.zip ->", HERE, flush=True)
def _find_rick():
    """rick-match dir (holds props_lib.py, kit2/, stories/01-salted-cows/sets.py).
    Runner: $KIT_ROOT/rick-match. Local dev layouts also recognised."""
    cands = []
    if os.environ.get("KIT_ROOT"):
        cands += [os.path.join(os.environ["KIT_ROOT"], "rick-match"), os.environ["KIT_ROOT"]]
    cands += [os.path.abspath(os.path.join(HERE, "..", "..", "kit", "rick-match")),   # repo: stories/<film> + kit/
              os.path.abspath(os.path.join(HERE, "..", "..", "..", "work", "rick-match")),  # redo/github-package/stories/<film>
              os.path.abspath(os.path.join(HERE, "..", ".."))]                        # original: rick-match/stories/<film>
    for c in cands:
        if os.path.isfile(os.path.join(c, "stories", "01-salted-cows", "sets.py")):
            return c
    raise SystemExit("render_film: kit not found (set KIT_ROOT); tried %r" % (cands,))
ROOT = _find_rick()
SALT = os.path.join(ROOT, "stories", "01-salted-cows")
for p in (SALT, ROOT, os.path.join(ROOT, "kit2")):
    if p not in sys.path: sys.path.insert(0, p)
import sets as S
import props_lib as P
import flatshade
from shotlib import EaseCam
if os.environ.get("ASSETS_DIR"):   # contract env wins over kit-relative default
    S.A = os.path.abspath(os.environ["ASSETS_DIR"]); P.ASSETS = S.A

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d=None): return a[a.index(k) + 1] if k in a else d
SPP = int(arg("--samples", "4"))
PCT = int(arg("--pct", "100")) if "--pct" in a else None
if PCT is not None:
    W, H = 1080, 1920   # contract base; resolution_percentage=PCT scales it
else:
    W = int(arg("--w", "540")); H = int(arg("--h", "960"))
OIDN = arg("--oidn", "BALANCED"); OUT = os.path.abspath(arg("--out", os.path.join(HERE, "frames")))
FPS = 24; TOTAL = 1584
# shot starts (frame, 1-based) from scaled word timings; sentences in comment
SHOTS = [  # (start_frame, name)
    (1, "01_hook"), (79, "02_streetcar"), (150, "03_scrape"), (234, "04_passengers"),
    (380, "05_nowipers"), (538, "06_sketch"), (670, "07_maker"), (812, "08_patent"),
    (880, "09_company"), (999, "10_distract"), (1057, "11_unused"), (1164, "12_years"),
    (1331, "13_expired"), (1487, "14_finale"), (TOTAL + 1, "end")]
def shot_of(f):
    for i in range(len(SHOTS) - 1):
        if SHOTS[i][0] <= f < SHOTS[i + 1][0]: return i, f - SHOTS[i][0], SHOTS[i + 1][0] - SHOTS[i][0]
    return len(SHOTS) - 2, f - SHOTS[-2][0], SHOTS[-1][0] - SHOTS[-2][0]

t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
S.render_settings(SPP, w=W, h=H)
if PCT is not None: bpy.context.scene.render.resolution_percentage = PCT
sc = bpy.context.scene
sc.cycles.denoising_quality = OIDN; sc.cycles.denoising_prefilter = "FAST"
sc.render.fps = FPS; sc.view_settings.exposure = 0.15
print("device", sc.cycles.device, "samples", SPP, "seed", sc.cycles.seed, "oidn", OIDN, W, H, "pct", PCT, "kit", ROOT, "assets", S.A, flush=True)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 32; cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36.0
cam.data.clip_start = 0.05; cam.data.clip_end = 2000
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.0; cam.data.dof.aperture_blades = 7

# ---------------------------------------------------------------- light (one key, no haze volume)
S.sky("kloofendal_48d_partly_cloudy_puresky_4k.hdr", 1.0, sky_only=(1.05, 0.85),
      sun_az=200, sat=1.3, grad=("#cfdcee", "#e8eef6", "#9fb4cc"))
sun = S.sun(S.sky_sun_az(200), 34.0, 7.5, "#ffeccc", angle=S.KEY_ANGLE)
KEY = S.key_from_sun(sun); S.bounce_fill(sun, 0.4, "#c8d4f0")

# ---------------------------------------------------------------- helpers
def box(name, loc, size, mat, rot=(0, 0, 0), bevel=0.0, parent=None):
    mb = P.MB(); P.box(mb, (0, 0, 0), size, bevel=bevel, grain=2)
    o = mb.build(name, [mat], parent, sharp=30)
    o.location = loc; o.rotation_euler = rot; return o

def cyl(name, loc, r, h, mat, rot=(math.pi / 2, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e

M = {}
def mat(name, col, rough=0.7, emit=0.0, metal=0.0):
    if name not in M: M[name] = S.flat_mat(name, col, rough, emit, metal)
    return M[name]
def tmat(name, tex, col, **kw):
    if name not in M: M[name] = P.tex_mat(name, tex, col, **kw)
    return M[name]

INK = mat("ink", "#1b1622", 0.6); SNOWM = mat("snow", "#eef3fa", 0.95)
GLASS = bpy.data.materials.new("glass"); GLASS.use_nodes = True
_gb = GLASS.node_tree.nodes["Principled BSDF"]
_gb.inputs["Base Color"].default_value = S.lin("#bcd8e8"); _gb.inputs["Alpha"].default_value = 0.16
_gb.inputs["Roughness"].default_value = 0.06
WARMWIN = mat("warmwin", "#ffca7a", 0.4, emit=1.6)

def sleet_mat(name):
    """frost texture, alpha cleared in the sector the blade has swept (value node = sweep angle)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.92
    b.inputs["Emission Color"].default_value = S.lin("#dfeaf6"); b.inputs["Emission Strength"].default_value = 0.22
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
    neg = N.new("ShaderNodeMath"); neg.operation = "MULTIPLY"; neg.inputs[1].default_value = -1.0
    L(sep.outputs["Z"], neg.inputs[0])
    ang = N.new("ShaderNodeMath"); ang.operation = "ARCTAN2"
    L(sep.outputs["X"], ang.inputs[0]); L(neg.outputs[0], ang.inputs[1])
    val = N.new("ShaderNodeValue"); val.name = "sweep"; val.outputs[0].default_value = -0.78
    sub = N.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
    L(ang.outputs[0], sub.inputs[0]); L(val.outputs[0], sub.inputs[1])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.06; mr.inputs["From Max"].default_value = 0.06
    mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = 1.0
    L(sub.outputs[0], mr.inputs["Value"])
    tx = N.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(HERE, "tex", "frost.png"), check_existing=True)
    L(tc.outputs["UV"], tx.inputs["Vector"]); L(tx.outputs["Color"], b.inputs["Base Color"])
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 0.94
    L(mr.outputs["Result"], mu.inputs[0]); L(mu.outputs[0], b.inputs["Alpha"])
    return m, val

RIGS = {}
def windshield_rig(name, cx, cy, cz, w=2.2, h=1.9, stand=True):
    """hero prop: framed glass + sleet sector + blade (outside) + lever (inside), facing -Y.
    cz = centre height. Blade/lever pivots returned via RIGS[name]."""
    root = empty(name, (cx, cy, cz))
    frame_m = tmat("rig_frame", "rough_wood", "#5a3d28", contrast=0.8, size=0.8, rough=0.8, bump=0.3)
    brass = mat("brass", "#c8a040", 0.35, metal=0.7)
    t = 0.11
    box(name + "_ft", (0, 0, h / 2), (w + t, 0.12, t), frame_m, parent=root)
    box(name + "_fb", (0, 0, -h / 2), (w + t, 0.12, t), frame_m, parent=root)
    box(name + "_fl", (-w / 2, 0, 0), (t, 0.12, h), frame_m, parent=root)
    box(name + "_fr", (w / 2, 0, 0), (t, 0.12, h), frame_m, parent=root)
    box(name + "_snowcap", (0, 0, h / 2 + 0.07), (w + 0.16, 0.2, 0.09), SNOWM, bevel=0.03, parent=root)
    S.plane(name + "_glass", w, h, GLASS, (cx, cy + 0.02, cz))
    # sleet plane: mesh in XZ, origin at blade pivot (top centre) for the sector shader
    piv_z = cz + h / 2 - 0.08
    me = bpy.data.meshes.new(name + "_sleet")
    me.from_pydata([(-w / 2, 0, cz - h / 2 - piv_z), (w / 2, 0, cz - h / 2 - piv_z),
                    (w / 2, 0, cz + h / 2 - piv_z), (-w / 2, 0, cz + h / 2 - piv_z)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    sm, val = sleet_mat(name + "_sleetm"); me.materials.append(sm)
    so = bpy.data.objects.new(name + "_sleet", me); sc.collection.objects.link(so)
    so.location = (cx, cy - 0.03, piv_z); so.visible_shadow = False
    # blade: pivot empty at top centre, arm down, rubber strip across at the end
    blade = empty(name + "_blade", (cx, cy - 0.09, piv_z))
    bl = h - 0.18
    box(name + "_arm", (0, 0, -bl / 2), (0.045, 0.03, bl), mat("steel", "#3a3f46", 0.4, metal=0.6), parent=blade)
    box(name + "_rubber", (0, 0, -bl + 0.28), (0.62, 0.045, 0.09), mat("rubber", "#17181c", 0.9), parent=blade)
    cyl(name + "_hub", (cx, cy - 0.09, piv_z), 0.075, 0.07, brass)
    # lever: pivot lower-left inside, arm + plum knob toward the heroine
    lever = empty(name + "_lever", (cx - w / 2 + 0.18, cy - 0.22, cz - h / 2 + 0.22))
    box(name + "_larm", (-0.34, 0, 0.10), (0.72, 0.035, 0.045), brass, rot=(0, 0.28, 0), parent=lever)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.085, location=(cx - w / 2 - 0.48, cy - 0.22, cz - h / 2 + 0.30))
    knob = bpy.context.active_object; knob.name = name + "_knob"
    knob.data.materials.append(mat("plumknob", "#7a2e4d", 0.35)); knob.parent = lever
    knob.location = (-0.68, 0, 0.20)
    if stand:
        for sx in (-w / 2 + 0.15, w / 2 - 0.15):
            box(name + "_leg", (cx + sx, cy + 0.05, (cz - h / 2) / 2), (0.09, 0.09, cz - h / 2), frame_m)
        box(name + "_shelf", (cx, cy + 0.05, 0.06), (w * 0.9, 0.5, 0.08), frame_m)
    RIGS[name] = dict(blade=blade, lever=lever, sweep=val, root=root)
    return RIGS[name]

def set_rig(name, ang, cleared=None):
    """ang: blade angle rad; cleared: sector edge (defaults to ang). Return stroke keeps glass clear."""
    r = RIGS[name]
    r["blade"].rotation_euler = (0, -ang, 0)
    r["lever"].rotation_euler = (0, ang * 0.45, 0)
    r["sweep"].outputs[0].default_value = ang if cleared is None else cleared

# ---------------------------------------------------------------- cards
CARDS = {}
def make_card(name):
    path = os.path.join(HERE, "cards", name + ".png")
    meta = json.load(open(path[:-4] + ".json"))
    me = bpy.data.meshes.new(name)
    me.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    m = flatshade.card_material(name, path, path[:-4] + "_n.png", KEY,
                                emit=1.05, lo=0.42, hi=1.25, lit=0.5, sat=1.3, val=1.04)
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.rotation_mode = "QUATERNION"; o.visible_glossy = True; o.hide_render = True
    CARDS[name] = (o, meta); return o

CARD_NAMES = ["heroine_pull", "heroine_pull2", "heroine_stand", "heroine_blink", "heroine_point",
              "heroine_sketch", "heroine_proud", "heroine_sad", "heroine_old_purse", "heroine_old_stand",
              "driver_scrape", "driver_scrape2", "driver_lean", "driver_stand", "maker_hammer",
              "maker_stand", "maker_shock", "company_a_laugh", "company_a_slap", "company_a_stand",
              "company_b_laugh", "company_b_stand", "clerk_stamp", "clerk_stand", "extra0_shiver",
              "extra1_shiver", "extra2_stand", "extra3_stand", "modern0_stand", "modern1_stand", "modern2_stand"]
for n in CARD_NAMES: make_card(n)

def place_card(name, pos, height, cam_q, bob=0.0, squash=0.0):
    o, meta = CARDS[name]
    u = height / meta["units_top_to_feet"]; mpp = u / meta["R"]
    w, h = meta["w"] * mpp, meta["h"] * mpp
    fx, fy = meta["cx"] * mpp, (meta["h"] - meta["feet"]) * mpp
    me = o.data
    for v, co in zip(me.vertices, [(-fx, -fy, 0), (w - fx, -fy, 0), (w - fx, h - fy, 0), (-fx, h - fy, 0)]):
        v.co = co
    o.location = (pos[0], pos[1], pos[2] + bob)
    o.rotation_quaternion = cam_q
    o.scale = (1.0 + squash, 1.0, 1.0 - squash)
    o.hide_render = False

# ---------------------------------------------------------------- SET A: snowy street + streetcar (origin)
def street_ground(cx, snow=True):
    if snow:
        gm = S.ground_mat("snowg%d" % cx, [("white_plaster_rough_01", "#e6edf7", 3.0, 0.5),
                                           ("gravel_road", "#c3d0e2", 2.5, 0.65),
                                           ("dirt_floor", "#8fa0b8", 2.0, 0.8)],
                          haze_col="#d8e2f0", haze_d=(60, 500, 0.85))
    else:
        gm = S.ground_mat("roadg%d" % cx, [("gravel_road", "#5a6068", 2.5, 0.6),
                                           ("dirt_floor", "#6a7078", 2.0, 0.7),
                                           ("white_plaster_rough_01", "#9aa4ae", 3.0, 0.4)],
                          haze_col="#cfd8e2", haze_d=(60, 500, 0.8))
    S.ground("ground%d" % cx, (56, 100), (56, 60), lambda x, y: 0.0, gm,
             {"g1": lambda x, y: max(0.0, 1.0 - math.hypot(x - cx, y - 4) / 16.0),
              "g2": lambda x, y: max(0.0, 1.0 - math.hypot(x - cx - 6, y - 8) / 12.0)}, center=(cx, 14))

street_ground(0, snow=True)
# tram rails + sleepers
rail_m = mat("railsteel", "#7a828c", 0.3, metal=0.8)
for dx in (-0.75, 0.75):
    box("rail", (dx, 4.6, 0.035), (0.07, 34, 0.07), rail_m)
for i in range(26):
    box("sleeper", (0, -9 + i * 1.25, 0.015), (2.1, 0.34, 0.03), tmat("sleeperw", "rough_wood", "#4a3a2c", size=0.7))
# shopfront row (kit facade, cold colours, painted signs in world)
for i, (fx, col, sign) in enumerate([(-11, "#7a8898", "HARDWARE"), (-3.7, "#8a6a5e", "CAFE"),
                                     (3.7, "#5e7268", "BOOKS"), (11, "#6a5e7e", "HOTEL")]):
    S.facade(fx, 13.5, 7.0, 4.6, col, seed=3 + i, porch=True, name="shop%d" % i)
    box("signboard%d" % i, (fx, 13.28, 5.55), (5.6, 0.08, 0.85), mat("signbd", "#2e2a33", 0.7))
    S.text_mesh(sign, 0.52, (fx, 13.2, 5.55), (math.pi / 2, 0, 0), col="#f2e4c4")
    box("shopsnow%d" % i, (fx, 12.2, 3.62), (7.4, 2.6, 0.12), SNOWM, rot=(math.radians(10), 0, 0))
pass # skyline removed: grey domes read wrong at this scale
for lx in (-6.5, 6.5):
    try: S.asset("dl_ph_models/street_lamp_01", (lx, 8.5, 0), 0.3, height=3.6)
    except Exception as e: print("lamp asset skip", e)
    S.point((lx, 8.2, 3.3), 14, "#ffb060", 0.25, "lamp_pt")
for tx in (-9, 9.5):
    try: S.asset("dl_ph_models/dead_tree_trunk", (tx, 10.5, 0), tx, height=4.2)
    except Exception as e: print("tree asset skip", e)
for i, (bx, by, s) in enumerate([(-5.5, 7.5, 1.6), (5.8, 7.0, 2.0), (-3.2, -2.5, 1.3), (4.6, -3.0, 1.5)]):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=s, location=(bx, by, -s * 0.55))
    o = bpy.context.active_object; o.name = "snowbank%d" % i; o.scale = (1.4, 1.0, 0.62)
    o.data.materials.append(SNOWM)

# streetcar (code-built, green/cream, warm windows) behind the hero windshield
car_root = empty("streetcar", (-1.6, 5.2, 0))
green = tmat("tram_green", "weathered_plank_siding", "#2e5c4a", contrast=0.75, size=1.4, rough=0.8, bump=0.3)
cream = tmat("tram_cream", "weathered_planks", "#e8dcc0", contrast=0.7, size=1.2, rough=0.85)
box("tram_low", (0, 0, 1.05), (8.4, 2.3, 1.15), green, parent=car_root)
box("tram_up", (0, 0, 2.25), (8.4, 2.3, 1.25), cream, parent=car_root)
box("tram_roof", (0, 0, 3.02), (8.8, 2.6, 0.28), mat("tramroof", "#3a3f46", 0.7), bevel=0.08, parent=car_root)
box("tram_snow", (0, 0, 3.22), (8.6, 2.4, 0.14), SNOWM, bevel=0.05, parent=car_root)
box("tram_skirt", (0, 0, 0.32), (8.0, 2.0, 0.5), mat("tramdark", "#22262c", 0.8), parent=car_root)
for i in range(6):
    wx = -3.4 + i * 1.36
    S.plane("tram_win%d" % i, 1.0, 0.95, WARMWIN, (-1.6 + wx, 4.02, 2.3))
    box("tram_winf%d" % i, (wx, -1.12, 2.3), (1.12, 0.05, 1.07), INK, parent=car_root)
for wx in (-3.2, -1.1, 1.1, 3.2):
    cyl("tram_wheel", (wx, 0, 0.34), 0.34, 1.9, INK, rot=(math.pi / 2, 0, 0), parent=car_root)
S.point((-1.6, 4.4, 2.3), 10, "#ffb060", 0.4, "tram_pt")
box("trolley", (0.8, 0, 3.9), (0.05, 0.05, 1.6), INK, rot=(0, 0.5, 0), parent=car_root)
S.text_mesh("CITY LINE", 0.34, (-1.6, 4.0, 1.15), (math.pi / 2, 0, 0), col="#f2e4c4")

windshield_rig("street", 2.9, 1.35, 1.78, w=2.3, h=1.95, stand=True)
windshield_rig("demo", 61.9, 3.1, 1.72, w=2.0, h=1.7, stand=True)   # interior demo rig (set B)

# early blind cars (shot 5/11): boxy, sleeted pane, no wiper
def early_car(name, cx, cy, col):
    root = empty(name, (cx, cy, 0))
    body = tmat(name + "b", "rusty_metal_04", col, contrast=0.7, size=1.0, rough=0.65)
    box(name + "_body", (0, 0, 0.85), (2.6, 1.5, 0.85), body, bevel=0.06, parent=root)
    box(name + "_cab", (-0.15, 0, 1.62), (1.5, 1.4, 0.8), body, bevel=0.05, parent=root)
    box(name + "_roof", (-0.15, 0, 2.08), (1.7, 1.55, 0.1), mat("ecroof", "#2a2c30", 0.8), parent=root)
    box(name + "_snow", (-0.15, 0, 2.17), (1.6, 1.45, 0.08), SNOWM, parent=root)
    S.plane(name + "_sleet", 1.25, 0.62, S.image_mat(name + "_sm", os.path.join(HERE, "tex", "frost.png"), 0.9, emit=0.25),
            (cx - 0.15, cy - 0.72, 1.66))
    for wx in (-0.95, 0.95):
        for wy in (-0.72, 0.72):
            cyl(name + "_wh", (wx, wy, 0.42), 0.42, 0.12, INK, rot=(math.pi / 2, 0, 0), parent=root)
            cyl(name + "_hub", (wx, wy * 1.02, 0.42), 0.16, 0.14, mat("brass", "#c8a040", 0.35, metal=0.7),
                rot=(math.pi / 2, 0, 0), parent=root)
    return root
early1 = early_car("early1", -3.9, 0.9, "#4a3a3a")
early2 = early_car("early2", 5.6, 6.8, "#33424e")

SET_OBJS={"street":list(bpy.data.objects)}
# ---------------------------------------------------------------- SET B: interior shell x=60, redressed
IX = 60
floor_m = tmat("floorw", "weathered_planks", "#8a6a4a", contrast=0.8, size=1.6, rough=0.85, bump=0.3)
wall_m = tmat("wallp", "white_plaster_rough_01", "#d8cbb2", contrast=0.55, size=2.2, rough=0.95, bump=0.25)
box("floor", (IX, 4.5, -0.05), (13, 11, 0.1), floor_m)
box("backwall", (IX, 9.6, 3.0), (13, 0.25, 6.0), wall_m)
box("ceiling", (IX, 4.5, 4.55), (13, 11, 0.2), tmat("ceilw", "white_plaster_rough_01", "#cbbca2", size=2.2))
box("leftwall", (IX - 6.4, 4.5, 3.0), (0.25, 11, 6.0), wall_m)
box("rightwall", (IX + 6.4, 4.5, 3.0), (0.25, 11, 6.0), wall_m)
# tall window on back wall (key source look) + frame
S.plane("win_glow", 2.2, 3.0, mat("winglow", "#ffe2b0", 0.4, emit=1.1), (IX - 3.6, 9.44, 2.3))
for dx in (-1.14, 0, 1.14): box("win_mull", (IX - 3.6 + dx, 9.42, 2.3), (0.09, 0.06, 3.1), INK)
box("win_sill", (IX - 3.6, 9.42, 0.78), (2.5, 0.1, 0.1), INK)
S.point((IX - 3.4, 8.6, 2.6), 160, "#ffd8a0", 0.5, "win_pt")
S.point((IX + 1.5, 3.5, 2.8), 80, "#ffb060", 0.3, "room_pt")
GROUPS = {"home": [], "work": [], "patent": [], "company": []}
def gbox(group, name, loc, size, mat_, **kw):
    o = box(name, loc, size, mat_, **kw); GROUPS[group].append(o); return o
desk_m = tmat("deskw", "lacquered_cherry_wood", "#7a4a30", contrast=0.75, size=1.0, rough=0.6)
# home: desk + sketch + lamp
gbox("home", "desk_top", (IX - 0.6, 4.6, 0.98), (2.6, 1.15, 0.09), desk_m)
for dx in (-1.15, 1.15):
    for dy in (-0.45, 0.45): gbox("home", "desk_leg", (IX - 0.6 + dx, 4.6 + dy, 0.48), (0.09, 0.09, 0.96), desk_m)
sk = S.plane("sketch_paper", 1.05, 1.3, S.image_mat("sketchm", os.path.join(HERE, "tex", "sketch.png"), 0.85),
             (IX + 0.85, 4.3, 1.5), rot=(math.radians(-14), 0, 0))
GROUPS["home"].append(sk)
try:
    lamp_o = S.asset("Lantern_01", (IX - 1.9, 4.9, 1.02), 0.4, height=0.42); GROUPS["home"].append(lamp_o)
except Exception as e: print("lantern skip", e)
S.point((IX - 1.9, 4.7, 1.45), 30, "#ffb060", 0.15, "desk_pt")
# workshop: bench, crates, barrel, stool, tools
gbox("work", "bench_top", (IX - 1.6, 5.2, 0.95), (3.2, 1.2, 0.1), tmat("benchw", "rough_wood", "#8a6242", size=1.0))
for dx in (-1.45, 1.45):
    for dy in (-0.5, 0.5): gbox("work", "bench_leg", (IX - 1.6 + dx, 5.2 + dy, 0.47), (0.11, 0.11, 0.95), desk_m)
for i, (ax, ay, ah) in enumerate([(IX - 3.6, 6.4, 0.7), (IX - 2.8, 6.6, 0.55), (IX + 3.4, 6.2, 0.8)]):
    try: GROUPS["work"].append(S.asset("dl_ph_models/wooden_crate_01", (ax, ay, 0), i * 0.5, height=ah))
    except Exception as e: print("crate skip", e)
try: GROUPS["work"].append(S.asset("barrel_03", (IX + 4.3, 5.6, 0), 0.7, height=0.9))
except Exception as e: print("barrel skip", e)
try: GROUPS["work"].append(S.asset("painted_wooden_stool", (IX - 0.4, 3.4, 0), 0.2, height=0.55))
except Exception as e: print("stool skip", e)
gbox("work", "vice", (IX - 2.7, 4.85, 1.12), (0.42, 0.3, 0.26), mat("steel", "#3a3f46", 0.4, metal=0.6))
for i in range(5):
    gbox("work", "tool%d" % i, (IX - 1.9 + i * 0.42, 5.45, 1.04), (0.3, 0.05, 0.04),
         mat("steel", "#3a3f46", 0.4, metal=0.6), rot=(0, 0, 0.4 * i))
# patent office: counter, pigeonholes, big patent
gbox("patent", "counter", (IX, 5.6, 0.62), (4.6, 0.9, 1.24), desk_m)
gbox("patent", "counter_top", (IX, 5.6, 1.28), (4.9, 1.1, 0.08), tmat("counterw", "lacquered_cherry_wood", "#9a6a42", size=1.0))
for r_ in range(3):
    for c_ in range(7):
        gbox("patent", "pigeon", (IX + 2.2 + c_ * 0.52, 9.3, 1.5 + r_ * 0.62), (0.46, 0.3, 0.54),
             tmat("pigeonw", "rough_wood", "#7a5a3e", size=0.6))
        if (r_ * 7 + c_) % 3 == 0:
            cyl("roll", (IX + 2.2 + c_ * 0.52, 9.12, 1.5 + r_ * 0.62), 0.09, 0.34,
                mat("paperw", "#f2ead6", 0.9), rot=(math.pi / 2, 0, 0))
            GROUPS["patent"].append(bpy.context.active_object)
pat = S.plane("patent_big", 1.15, 1.44, S.image_mat("patentm", os.path.join(HERE, "tex", "patent.png"), 0.85, emit=0.12),
              (IX + 0.55, 4.55, 1.62), rot=(math.radians(-14), 0, 0))
GROUPS["patent"].append(pat)
# company office: long desk, shelves of tyres/parts, sign
gbox("company", "longdesk", (IX + 0.6, 5.9, 0.66), (5.2, 1.0, 1.32), desk_m)
gbox("company", "longdesk_top", (IX + 0.6, 5.9, 1.36), (5.5, 1.2, 0.08), desk_m)
for sh in range(2):
    gbox("company", "shelf%d" % sh, (IX + 3.4, 9.25, 1.7 + sh * 1.05), (4.6, 0.35, 0.07), desk_m)
    for i in range(4):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.34, minor_radius=0.13,
                                         location=(IX + 1.7 + i * 1.1, 9.2, 2.12 + sh * 1.05))
        o = bpy.context.active_object; o.name = "tyre"; o.data.materials.append(mat("rubber", "#17181c", 0.9))
        GROUPS["company"].append(o)
sign_o = S.text_mesh("MOTOR PARTS", 0.62, (IX - 0.6, 9.4, 3.65), (math.pi / 2, 0, 0), col="#3a2c1c")
GROUPS["company"].append(sign_o)
gbox("company", "signbd2", (IX - 0.6, 9.48, 3.65), (4.4, 0.06, 0.95), mat("signbd2m", "#e8dcc0", 0.8))

SET_OBJS["interior"]=[o for o in bpy.data.objects if o not in SET_OBJS["street"]]
# ---------------------------------------------------------------- SET C: modern street x=-60
MX = -60
street_ground(MX, snow=False)
for i, (fx, col, sign) in enumerate([(-11, "#b8c4d0", "CAFE"), (-3.7, "#c8b8a8", "SHOP"),
                                     (3.7, "#a8c0b8", "GARAGE"), (11, "#c0b4cc", "HOTEL")]):
    S.facade(MX + fx, 13.5, 7.0, 4.6, col, seed=13 + i, porch=False, name="mshop%d" % i)
    box("msignboard%d" % i, (MX + fx, 13.28, 5.55), (5.6, 0.08, 0.85), mat("msignbd", "#24303c", 0.7))
    S.text_mesh(sign, 0.52, (MX + fx, 13.2, 5.55), (math.pi / 2, 0, 0), col="#ffffff")
pass
for lx in (-6.5, 6.5):
    try: S.asset("dl_ph_models/street_lamp_01", (MX + lx, 8.5, 0), 0.3, height=3.6)
    except Exception as e: print("lamp skip", e)

MODERN = []
def modern_car(name, cx, cy, col, s=1.0):
    root = empty(name, (cx, cy, 0))
    body = mat(name + "paint", col, 0.28, metal=0.25)
    box(name + "_body", (0, 0, 0.62 * s), (3.6 * s, 1.7 * s, 0.72 * s), body, bevel=0.16 * s, parent=root)
    box(name + "_cab", (-0.15 * s, 0, 1.22 * s), (1.9 * s, 1.55 * s, 0.62 * s),
        mat("carglass", "#22303e", 0.12, metal=0.3), bevel=0.14 * s, parent=root)
    box(name + "_roof", (-0.15 * s, 0, 1.56 * s), (1.7 * s, 1.45 * s, 0.09 * s), body, bevel=0.04, parent=root)
    # windshield facing camera (-Y side of cab) + own wiper
    S.plane(name + "_ws", 1.55 * s, 0.55 * s, mat("wsglass", "#9fc4dc", 0.1, emit=0.25),
            (cx - 0.15 * s, cy - 0.79 * s, 1.24 * s))
    wip = empty(name + "_wip", (cx - 0.15 * s, cy - 0.83 * s, 1.02 * s))
    box(name + "_warm", (0, 0, 0.24 * s), (0.035, 0.025, 0.5 * s), INK, parent=wip)
    box(name + "_wrub", (0, 0, 0.48 * s), (0.55 * s, 0.035, 0.06), INK, parent=wip)
    for wx in (-1.25, 1.25):
        for wy in (-0.82, 0.82):
            cyl(name + "_wh", (wx * s, wy * s, 0.36 * s), 0.36 * s, 0.16, INK, rot=(math.pi / 2, 0, 0), parent=root)
            cyl(name + "_hub", (wx * s, wy * s * 1.03, 0.36 * s), 0.17 * s, 0.17,
                mat("hubm", "#c8ccd2", 0.3, metal=0.7), rot=(math.pi / 2, 0, 0), parent=root)
    for hx in (-1.78, 1.78):
        pass
    MODERN.append(dict(root=root, wip=wip, x0=cx, y=cy, s=s))
    return root
modern_car("mcar0", MX - 4.2, 3.4, "#c83a30")
modern_car("mcar1", MX + 0.6, 5.6, "#2a6ac8", 1.08)
modern_car("mcar2", MX + 5.2, 3.2, "#e8b81e", 0.95)
modern_car("mcar3", MX - 0.8, 8.6, "#3aa85e", 1.15)
# expired patent foreground prop (shot 13, modern street) + patent on crate (shot 11, street)
pat2 = S.plane("patent_exp", 0.95, 1.19, S.image_mat("patexpm", os.path.join(HERE, "tex", "patent_expired.png"), 0.85, emit=0.12),
               (MX + 1.35, 0.9, 1.25), rot=(math.radians(-10), 0, 0))
try: S.asset("dl_ph_models/wooden_crate_01", (MX + 1.35, 1.15, 0), 0.2, height=0.72)
except Exception as e: print("crate skip", e)
pat3 = S.plane("patent_street", 0.9, 1.12, S.image_mat("patstreetm", os.path.join(HERE, "tex", "patent.png"), 0.85, emit=0.1),
               (-1.85, 0.4, 1.18), rot=(math.radians(-10), 0, 0))

# falling snow (one chunk mesh, two placements; animated fall, never pops: wrap in z)
rng = random.Random(5)
pts = [(rng.uniform(-13, 13), rng.uniform(-1, 13), rng.uniform(0, 7)) for _ in range(700)]
snow_me = S.chunk_mesh("snowfall", pts, [rng.uniform(0.008, 0.02) for _ in pts])
snow_me.materials.append(mat("snowflake", "#ffffff", 0.9, emit=0.35))
snow_objs = []
for cx in (0, MX):
    o = bpy.data.objects.new("snowfall%d" % cx, snow_me); sc.collection.objects.link(o)
    o.location = (cx, 0, 0); o.visible_shadow = False; snow_objs.append(o)
SET_OBJS["modern"]=[o for o in bpy.data.objects if o not in SET_OBJS["street"] and o not in SET_OBJS["interior"]]
for o in bpy.data.objects:  # practicals: no shadow casting (one-key rule + speed)
    if o.type=="LIGHT" and o.data.type=="POINT": o.data.use_shadow=False
S.one_shadow_check()
print("set built %.1fs objects=%d" % (time.time() - t0, len(bpy.data.objects)), flush=True)

# ---------------------------------------------------------------- shot staging
# placement: (card, (x,y,z), height, bob_amp, bob_phase) ; alt swaps handled per shot below
def P_(card, x, y, h=1.78, bob=0.012, ph=0.0, z=0.0): return (card, (x, y, z), h, bob, ph)
STAGE = {
    0: [P_("heroine_pull", 1.02, 0.55, 1.78, 0.008), P_("driver_stand", 4.9, 2.6, 1.85, 0.01, 2.0),
        P_("extra2_stand", -0.6, 3.4, 1.7, 0.012, 4.0)],
    1: [P_("heroine_stand", 1.6, 1.2, 1.78, 0.014), P_("driver_stand", 4.4, 2.4, 1.85, 0.012, 2.0),
        P_("extra0_shiver", -3.4, 1.0, 1.72, 0.02, 1.0), P_("extra1_shiver", -5.2, 2.6, 1.8, 0.02, 3.0),
        P_("extra3_stand", 6.4, 1.4, 1.68, 0.014, 5.0), P_("extra2_stand", -1.8, 0.2, 1.74, 0.016, 2.5)],
    2: [P_("driver_scrape", 4.65, 0.95, 1.85, 0.01), P_("heroine_stand", 0.7, 0.9, 1.78, 0.01, 3.0),
        P_("extra0_shiver", -1.6, 2.8, 1.72, 0.02, 1.0)],
    3: [P_("extra0_shiver", -2.3, 1.3, 1.72, 0.026, 0.0), P_("extra1_shiver", -1.0, 1.9, 1.8, 0.026, 2.1),
        P_("heroine_stand", 0.55, 0.9, 1.78, 0.008, 4.0), P_("extra3_stand", 4.75, 1.6, 1.66, 0.02, 1.2),
        P_("driver_scrape2", 5.6, 2.6, 1.85, 0.012, 5.0)],
    4: [P_("heroine_point", -0.9, 0.6, 1.78, 0.012), P_("driver_lean", -5.6, 0.7, 1.85, 0.03, 1.0),
        P_("extra1_shiver", 4.3, 5.2, 1.8, 0.03, 3.0), P_("extra0_shiver", 1.8, 2.0, 1.72, 0.024, 5.0)],
    5: [P_("heroine_sketch", IX - 0.55, 3.35, 1.78, 0.008)],
    6: [P_("maker_hammer", IX - 1.25, 3.9, 1.8, 0.02), P_("heroine_proud", IX + 0.55, 2.4, 1.78, 0.012, 2.0)],
    7: [P_("clerk_stamp", IX - 2.3, 5.0, 1.75, 0.012), P_("heroine_proud", IX - 0.85, 3.4, 1.78, 0.01, 2.0),
        P_("extra2_stand", IX + 3.6, 6.8, 1.72, 0.012, 4.0)],
    8: [P_("heroine_pull", IX + 0.75, 2.35, 1.78, 0.01), P_("company_a_laugh", IX - 0.7, 5.0, 1.82, 0.035, 0.0),
        P_("company_b_laugh", IX + 3.6, 5.3, 1.95, 0.035, 1.6)],
    9: [P_("company_a_stand", IX + 0.7, 2.5, 1.82, 0.02), P_("company_b_stand", IX + 3.6, 5.3, 1.95, 0.008, 2.0),
        P_("heroine_sad", IX - 1.5, 2.6, 1.78, 0.008, 4.0)],
    10: [P_("driver_lean", 4.2, 5.4, 1.85, 0.03), P_("extra0_shiver", -4.9, 1.2, 1.72, 0.026, 2.0),
         P_("extra1_shiver", 0.4, 2.6, 1.8, 0.026, 4.0)],
    11: [P_("modern0_stand", MX - 2.2, 1.6, 1.8, 0.014), P_("modern1_stand", MX + 2.8, 2.0, 1.86, 0.014, 2.0),
         P_("modern2_stand", MX + 6.4, 1.8, 1.74, 0.014, 4.0)],
    12: [P_("heroine_old_purse", MX - 0.7, 0.9, 1.74, 0.01), P_("modern1_stand", MX + 4.4, 2.4, 1.86, 0.012, 2.0)],
    13: [P_("heroine_old_stand", MX - 1.5, 0.4, 1.74, 0.012), P_("modern0_stand", MX - 4.6, 2.2, 1.8, 0.016, 1.0),
         P_("modern2_stand", MX + 4.9, 2.0, 1.74, 0.016, 3.0), P_("modern1_stand", MX + 1.2, 6.9, 1.86, 0.014, 5.0)],
}
GROUPS_BY_SHOT = {5: "home", 6: "work", 7: "patent", 8: "company", 9: "company"}
# camera: EaseCam keys (local frame, loc, look, lens) move-land-hold per shot
CAM = {
    0: [(0, (1.55, -4.6, 1.85), (2.15, 1.2, 1.55), 34), (34, (1.75, -4.15, 1.8), (2.2, 1.2, 1.5), 34),
        (78, (1.95, -4.45, 1.82), (2.2, 1.2, 1.5), 33)],
    1: [(0, (0.5, -6.2, 2.3), (0.4, 3.6, 1.6), 30), (46, (-0.5, -8.6, 2.8), (0.2, 4.2, 1.7), 28),
        (71, (-0.75, -8.35, 2.76), (0.2, 4.2, 1.7), 28)],
    2: [(0, (2.6, -4.8, 1.9), (3.6, 1.8, 1.5), 33), (44, (3.1, -3.9, 1.85), (3.85, 1.9, 1.55), 35),
        (84, (3.25, -4.1, 1.86), (3.85, 1.9, 1.55), 35)],
    3: [(0, (-0.4, -5.6, 1.95), (0.7, 1.8, 1.45), 32), (72, (0.35, -4.7, 1.88), (1.1, 1.4, 1.45), 34),
        (146, (0.55, -4.9, 1.9), (1.15, 1.4, 1.45), 34)],
    4: [(0, (-1.3, -6.4, 2.1), (-0.9, 2.4, 1.5), 30), (80, (0.6, -7.6, 2.3), (0.6, 3.4, 1.5), 29),
        (158, (0.9, -7.3, 2.28), (0.7, 3.4, 1.5), 29)],
    5: [(0, (IX - 0.5, -2.2, 1.9), (IX - 0.45, 3.8, 1.35), 33), (58, (IX - 0.35, -1.4, 1.82), (IX - 0.35, 3.9, 1.4), 35),
        (132, (IX - 0.2, -1.7, 1.85), (IX - 0.3, 3.9, 1.4), 35)],
    6: [(0, (IX - 0.4, -4.4, 2.1), (IX + 0.1, 3.6, 1.45), 30), (66, (IX + 0.3, -3.6, 2.0), (IX + 0.6, 3.2, 1.5), 31),
        (142, (IX + 0.5, -3.85, 2.02), (IX + 0.65, 3.2, 1.5), 31)],
    7: [(0, (IX - 0.4, -2.6, 1.9), (IX - 0.2, 4.4, 1.45), 33), (40, (IX + 0.15, -1.5, 1.84), (IX + 0.4, 4.4, 1.5), 35),
        (68, (IX + 0.3, -1.75, 1.86), (IX + 0.45, 4.4, 1.5), 35)],
    8: [(0, (IX + 0.4, -3.8, 2.05), (IX + 0.7, 4.2, 1.5), 30), (60, (IX + 0.9, -3.0, 1.95), (IX + 1.2, 4.4, 1.5), 32),
        (119, (IX + 1.05, -3.25, 1.97), (IX + 1.25, 4.4, 1.5), 32)],
    9: [(0, (IX + 0.5, -3.2, 1.95), (IX + 1.0, 3.4, 1.5), 32), (58, (IX + 0.85, -3.5, 1.98), (IX + 1.1, 3.5, 1.5), 31)],
    10: [(0, (-1.2, -5.2, 1.95), (-0.6, 2.2, 1.45), 32), (58, (-0.2, -8.6, 2.6), (0.3, 3.6, 1.6), 28),
         (107, (-0.45, -8.3, 2.55), (0.3, 3.6, 1.6), 28)],
    11: [(0, (MX + 0.2, -8.8, 2.7), (MX + 0.3, 4.2, 1.6), 28), (84, (MX - 0.5, -6.6, 2.3), (MX - 0.2, 3.8, 1.5), 30),
         (167, (MX - 0.75, -6.9, 2.32), (MX - 0.2, 3.8, 1.5), 30)],
    12: [(0, (MX + 0.5, -4.6, 1.9), (MX + 0.7, 1.4, 1.45), 33), (78, (MX - 0.1, -3.9, 1.85), (MX + 0.1, 1.2, 1.42), 34),
         (156, (MX - 0.3, -4.15, 1.87), (MX + 0.05, 1.2, 1.42), 34)],
    13: [(0, (MX - 0.4, -4.8, 2.0), (MX + 0.1, 3.0, 1.5), 31), (52, (MX - 0.2, -7.8, 2.7), (MX + 0.3, 4.0, 1.6), 28),
         (97, (MX - 0.45, -7.55, 2.66), (MX + 0.3, 4.0, 1.6), 28)],
}
CAMS = {i: EaseCam(k) for i, k in CAM.items()}

def smoother(t): t = max(0.0, min(1.0, t)); return t * t * t * (t * (t * 6 - 15) + 10)
BLADE_MAX=0.78
def sweep_cycle(lf, period, phase=0.0):
    """(blade angle, cleared-sector edge): park/re-frost, pull clears, hold, return stays clear"""
    u = ((lf + phase) % period) / period
    if u < 0.18: return -BLADE_MAX, -BLADE_MAX
    if u < 0.42:
        a = -BLADE_MAX + 2*BLADE_MAX * smoother((u - 0.18) / 0.24); return a, a
    if u < 0.62: return BLADE_MAX, BLADE_MAX
    return BLADE_MAX - 2*BLADE_MAX * smoother((u - 0.62) / 0.38), BLADE_MAX

def pose_frame(f):
    si, lf, dur = shot_of(f)
    loc, look, lens = CAMS[si].at(lf)
    cam.location = loc; cam.data.lens = lens
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (look - loc).to_track_quat("-Z", "Y")
    cam.data.dof.focus_distance = (look - loc).length
    bpy.context.view_layer.update()
    cam_q = cam.matrix_world.to_quaternion()
    active = "interior" if si in (5,6,7,8,9) else ("modern" if si in (11,12,13) else "street")
    for sname, objs in SET_OBJS.items():
        for o in objs: o.hide_render = (sname != active)
    for o, _ in CARDS.values(): o.hide_render = True
    for card, pos, h, bob, ph in STAGE[si]:
        name = card
        # pose swaps / blink (snap, never melt)
        if card == "heroine_stand" and (f + int(ph * 10)) % 79 < 4: name = "heroine_blink"
        if card == "driver_scrape" and (lf // 7) % 2: name = "driver_scrape2"
        if card == "maker_hammer" and lf > dur * 0.55: name = "maker_shock"
        if card == "company_a_laugh" and (lf // 9) % 2: name = "company_a_slap"
        if card == "heroine_pull" and sweep_cycle(lf, 44)[0] > 0.2: name = "heroine_pull2"
        if card == "clerk_stamp" and lf > dur * 0.5: name = "clerk_stand"
        b = bob * math.sin(2 * math.pi * (f / 46.0) + ph) + 0.006 * math.sin(2 * math.pi * f / 23.0 + ph)
        sq = 0.012 * math.sin(2 * math.pi * f / 46.0 + ph)
        place_card(name, pos, h, cam_q, bob=b, squash=sq)
    for gname, objs in GROUPS.items():
        vis = GROUPS_BY_SHOT.get(si) == gname
        for o in objs:
            o.hide_render = not vis
            for ch in o.children_recursive: ch.hide_render = not vis
    # windshield rigs per shot
    if si == 0: set_rig("street", *sweep_cycle(lf, 44))
    elif si in (1, 2, 3): set_rig("street", -BLADE_MAX + 0.2 * math.sin(lf / 30.0))  # sleeting over
    elif si == 4: set_rig("street", -BLADE_MAX)
    elif si in (6, 8): set_rig("demo", *sweep_cycle(lf, 40, 6))
    elif si == 9: set_rig("demo", *sweep_cycle(lf, 26))          # distraction: fast metronome
    elif si == 5: set_rig("demo", -BLADE_MAX + 2*BLADE_MAX * smoother(lf / max(1, dur)))  # sketch come alive, slow clear
    else:
        set_rig("street", -BLADE_MAX); set_rig("demo", -0.95)
    # streetcar creep in shot 2, modern cars pass in 12/14
    car_root.location = (-1.6 + (0.9 * smoother(lf / dur) if si == 1 else 0.0), 5.2, 0)
    for i, mc in enumerate(MODERN):
        dx = 0.0
        if si == 11: dx = (lf / dur - 0.5) * (2.2 + i * 0.7) * (1 if i % 2 else -1)
        if si == 13: dx = math.sin(lf / 26.0 + i * 1.7) * 0.55
        mc["root"].location = (mc["x0"] + dx, mc["y"], 0)
        mc["wip"].location = (mc["x0"] + dx - 0.15 * mc["s"], mc["y"] - 0.83 * mc["s"], 1.02 * mc["s"])
        mc["wip"].rotation_euler = (0, 0.75 * math.sin(2 * math.pi * lf / 38.0 + i * 1.9), 0)
    # snowfall wrap
    fall = -((f * 0.045) % 7.0)
    for o in snow_objs:
        o.location = (o.location.x, 0, fall)
        o.hide_render = si in (5, 6, 7, 8, 9)
    for o in bpy.data.objects:
        if o.name.startswith("demo"): o.hide_render = si not in (5, 6, 7, 8, 9)
    pat3.hide_render = si != 10
    pat2.hide_render = si != 12
    bpy.context.view_layer.update()

# ---------------------------------------------------------------- render
def parse_frames(spec):
    out = []
    for part in spec.split(","):
        if "-" in part:
            lo, hi = part.split("-"); out += list(range(int(lo), int(hi) + 1))
        elif part.strip(): out.append(int(part))
    return [f for f in out if 1 <= f <= TOTAL]

os.makedirs(OUT, exist_ok=True)
if "--stills" in a:
    jobs = [(1, "shot01_f0001")] + [(SHOTS[i][0] + (SHOTS[i + 1][0] - SHOTS[i][0]) // 2,
                                     "shot%02d_%s" % (i + 1, SHOTS[i][1].split("_", 1)[1])) for i in range(14)]
else:
    jobs = [(f, "frame_%04d" % f) for f in parse_frames(arg("--frames", "1"))]
if not jobs:
    raise SystemExit("render_film: no frames in range 1-%d to render" % TOTAL)
print("frames", [j[0] for j in jobs], "->", OUT, flush=True)
for f, name in jobs:
    pose_frame(f)
    sc.render.filepath = os.path.join(OUT, name + ".png")
    tr = time.time(); bpy.ops.render.render(write_still=True)
    if not os.path.isfile(sc.render.filepath):
        raise SystemExit("render_film: frame %d produced no %s" % (f, sc.render.filepath))
    print("FRAME %d %s RENDER_SECONDS %.2f" % (f, name, time.time() - tr), flush=True)
print("DONE total %.1fs" % (time.time() - t0), flush=True)
