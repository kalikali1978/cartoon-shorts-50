"""FILM 02: "Why Judges Called Tomatoes Vegetables" — 05-tomatoes-vegetables.
32 shots, 1469 frames @24fps (61.2s est: 214 words at film01 Brad 1.25x pace;
narration NOT yet generated - credits exhausted, no voice substitute, so no
lipsync track; mouths act deadpan, never chatter). Picture follows narration
LITERALLY, shot list directed by parent plan (crate into courtroom -> bench
reveal -> taste/seeds/salad -> money/tax/law -> port 10% vs free fruit ->
scientists -> refusal/bill/laughing customs -> years of stairs -> nine
judges -> dictionaries/cookbooks -> vines/dinners/desserts -> soup/salad/
sauce -> ordinary language -> market -> unanimous gavel -> pay every crate
-> FRUIT sign ignored -> VEGETABLE stamp -> labelled-crate shrug payoff).

Skill-first (kit rick-style-short references, cross-checked):
- camera.md: move-land-hold (EaseCam, repeated key = hold), push lands on a
  readable MS/INSERT then holds while the character acts, new place opens
  wider, locked/near-still for payoff, hard cuts only.
- animation.md: anticipation 4-8f opposite the move, action, overshoot
  5-10% + settle 6-10f, follow-through (rig hat/tails/head springs in
  solve()), secondary motion every visible character (blink/breath/look/
  tilt keys, never in sync), planted walk steps, pose-to-pose deadpan-led
  expression beats (eyes/brows), hand-prop contact via grab IK.
- characters.md: kit toonrig cards, clothes in body outline, face front-on,
  cast locks seller suit+glasses / judge beard+black robe / cook curly.
- world.md: lit painted sets FG/MG/BG every shot, textured mats (props_lib
  tex_mat over Poly Haven CC0), signage painted in world, dust/steam/flags/
  water/gulls motion, one hard sun + bounce + points, no bare areas.
Gaps (recorded, code-built props authorised): no kit tomato/crate-of-
tomatoes/gavel/microscope/ship asset - all code-built here; glasses added
to cast.face (kit had monocle only); narration absent (see above).

GitHub render20 contract (same as film01 v2):
  blender -b -y --factory-startup -P stories/05-tomatoes-vegetables/render_film.py -- \
      --frames A-B --out DIR --samples N --pct N
Frames 1-based (frame_0001.png = plan f0); 1080x1920@24 scaled by --pct;
env KIT_ROOT / ASSETS_DIR / BLENDER_BIN honoured; no baked absolute paths.
Per-film inputs (rig/ chars/) ship as story-inputs.zip beside this script
and self-extract on first run if rig/parts is absent.
Local extras: --frames 1,50,200 / --stills (1 per shot) / --w --h / --oidn.
Deterministic per frame: all motion is a pure function of plan frame f.
"""
import bpy, os, sys, math, random, time
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if not os.path.isdir(os.path.join(HERE, "rig", "parts")):
    _zip = os.path.join(HERE, "story-inputs.zip")
    if os.path.isfile(_zip):
        import zipfile
        with zipfile.ZipFile(_zip) as _z: _z.extractall(HERE)
        print("extracted story-inputs.zip ->", HERE, flush=True)

def _find_rick():
    cands = []
    if os.environ.get("KIT_ROOT"):
        cands += [os.path.join(os.environ["KIT_ROOT"], "rick-match"), os.environ["KIT_ROOT"]]
    cands += [os.path.abspath(os.path.join(HERE, "..", "..", "kit", "rick-match")),
              os.path.abspath(os.path.join(HERE, "..", "..", "..", "work", "rick-match")),
              os.path.abspath(os.path.join(HERE, "..", ".."))]
    for c in cands:
        if os.path.isfile(os.path.join(c, "stories", "01-salted-cows", "sets.py")):
            return c
    raise SystemExit("render_film: kit not found (set KIT_ROOT); tried %r" % (cands,))

ROOT = _find_rick()
SALT = os.path.join(ROOT, "stories", "01-salted-cows")
os.environ.setdefault("KIT_ROOT", os.path.dirname(ROOT) if os.path.basename(ROOT) == "rick-match" else ROOT)
os.environ.setdefault("KIT2_DIR", os.path.join(ROOT, "kit2"))
for p in (HERE, os.path.join(HERE, "rig"), os.path.join(HERE, "chars"), SALT, ROOT, os.path.join(ROOT, "kit2")):
    if p not in sys.path: sys.path.insert(0, p)
import sets as S
import props_lib as P
import flatshade  # noqa: F401  (kit card shading, used by toonrig)
from shotlib import EaseCam
import toonrig as TR
if os.environ.get("ASSETS_DIR"):
    S.A = os.path.abspath(os.environ["ASSETS_DIR"]); P.ASSETS = S.A

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d=None): return a[a.index(k) + 1] if k in a else d
SPP = int(arg("--samples", "4"))
PCT = int(arg("--pct", "100")) if "--pct" in a else None
if PCT is not None: W, H = 1080, 1920
else: W = int(arg("--w", "540")); H = int(arg("--h", "960"))
OIDN = arg("--oidn", "HIGH"); OUT = os.path.abspath(arg("--out", os.path.join(HERE, "frames")))
FPS = 24; TOTAL = 1469          # contract frames 1..1469 = plan f0..f1468

t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
S.render_settings(SPP, w=W, h=H)
sc = bpy.context.scene
if PCT is not None: sc.render.resolution_percentage = PCT
sc.cycles.denoising_quality = OIDN; sc.cycles.denoising_prefilter = "ACCURATE"
sc.render.fps = FPS; sc.view_settings.exposure = 0.08
print("device", sc.cycles.device, "samples", SPP, "seed", sc.cycles.seed, "oidn", OIDN, W, H,
      "pct", PCT, "kit", ROOT, "assets", S.A, flush=True)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 32; cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36.0
cam.data.clip_start = 0.05; cam.data.clip_end = 2000
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.0; cam.data.dof.aperture_blades = 7

# ---------------------------------------------------------------- light: bright day sky, per-set states
S.sky("kloofendal_48d_partly_cloudy_puresky_4k.hdr", 1.0, sky_only=(1.0, 0.8),
      sun_az=200, sat=1.05, grad=("#bcd6f2", "#e8f2fc", "#7fb0e0"))
sun = S.sun(S.sky_sun_az(200), 34.0, 6.5, "#fff0d8", angle=S.KEY_ANGLE)
KEY = S.key_from_sun(sun); bounce = S.bounce_fill(sun, 0.42, "#cfe0f2")
_wt = sc.world.node_tree
SKY_SAT = next((n for n in _wt.nodes if n.type == "HUE_SATURATION"), None)
SKY_RAMP = next((n for n in _wt.nodes if n.type == "VALTORGB"), None)
SKY_MAP = next((n for n in _wt.nodes if n.type == "MAPPING"), None)

# light presets: sun_e, sun_col, bounce_e, exposure, sky_sat, grad, point_scale
LIGHTS = {
    "court":   (2.6, "#ffe2b8", 1.5, 0.20, 0.55, ("#c8b490", "#e8dcc2", "#8a7a62"), 1.15),
    "bright":  (7.5, "#fff2dc", 3.0, 0.05, 1.15, ("#bcd6f2", "#e8f2fc", "#7fb0e0"), 0.65),
    "port":    (7.0, "#fff0d4", 2.8, 0.06, 1.1, ("#a8cdea", "#e2f0fa", "#6fa4d4"), 0.7),
    "lab":     (2.4, "#e2ecf6", 1.6, 0.18, 0.5, ("#aebfc8", "#dde6ea", "#72828c"), 1.1),
    "kitchen": (2.8, "#ffdca8", 1.5, 0.22, 0.6, ("#d8bc96", "#f0e2c8", "#9a8468"), 1.2),
    "office":  (2.5, "#ffe4bc", 1.4, 0.20, 0.55, ("#cbb694", "#eadfc6", "#8f7f66"), 1.15),
    "dusk":    (2.6, "#ffb070", 1.1, 0.04, 1.05, ("#e8a878", "#c8b8c8", "#5e6a94"), 1.25),
}
POINTS = []
def point(loc, energy, color, radius, name, set_name):
    o = S.point(loc, energy, color, radius, name); o.data.use_shadow = False
    POINTS.append((o, energy, set_name)); return o

def set_light(name, mix=None, mix_t=0.0):
    A = LIGHTS[name]; B = LIGHTS[mix] if mix else A; t = mix_t
    def L(x, y): return x + (y - x) * t
    def LC(h1, h2):
        c1, c2 = S.lin(h1), S.lin(h2); return tuple(L(c1[i], c2[i]) for i in range(3))
    sun.data.energy = L(A[0], B[0]); sun.data.color = LC(A[1], B[1])
    bounce.data.energy = L(A[2], B[2])
    sc.view_settings.exposure = L(A[3], B[3])
    if SKY_SAT: SKY_SAT.inputs["Saturation"].default_value = L(A[4], B[4])
    if SKY_RAMP:
        e = SKY_RAMP.color_ramp.elements
        cols = [LC(A[5][0], B[5][0]), LC(A[5][1], B[5][1]), LC(A[5][2], B[5][2])]
        e[0].color = cols[0] + (1.0,); e[1].color = cols[2] + (1.0,)
        if len(e) > 2: e[2].color = cols[1] + (1.0,)
    ps = L(A[6], B[6])
    for o, base, _sn in POINTS: o.data.energy = base * ps

# ---------------------------------------------------------------- helpers (pure functions of f)
def smoother(t): t = max(0.0, min(1.0, t)); return t * t * t * (t * (t * 6 - 15) + 10)
def clamp(v, lo, hi): return max(lo, min(hi, v))
def seg(f, keys):
    if f <= keys[0][0]: return keys[0][1]
    if f >= keys[-1][0]: return keys[-1][1]
    for i in range(len(keys) - 1):
        (x0, y0), (x1, y1) = keys[i], keys[i + 1]
        if x0 <= f <= x1:
            return y0 + (y1 - y0) * smoother((f - x0) / max(1e-6, x1 - x0))
    return keys[-1][1]
def seg_lin(f, keys):
    if f <= keys[0][0]: return keys[0][1]
    if f >= keys[-1][0]: return keys[-1][1]
    for i in range(len(keys) - 1):
        (x0, y0), (x1, y1) = keys[i], keys[i + 1]
        if x0 <= f <= x1:
            return y0 + (y1 - y0) * ((f - x0) / max(1, x1 - x0))
    return keys[-1][1]
def segv(f, keys):
    return Vector((seg(f, [(k[0], k[1][0]) for k in keys]),
                   seg(f, [(k[0], k[1][1]) for k in keys]),
                   seg(f, [(k[0], k[1][2]) for k in keys])))
def pulse(f, f0, f1):
    if f < f0 or f > f1: return 0.0
    m = (f0 + f1) / 2
    return smoother((f - f0) / (m - f0)) if f < m else 1 - smoother((f - m) / (f1 - m))
def overshoot(f, f0, f1, amt=0.08):
    """0->1 with 5-10% overshoot then settle (animation.md 1.5), pure in f."""
    if f <= f0: return 0.0
    if f >= f1 + 8: return 1.0
    if f < f1: return (1.0 + amt) * smoother((f - f0) / max(1, f1 - f0))
    return 1.0 + amt * math.cos((f - f1) / 8.0 * math.pi) * (1 - (f - f1) / 8.0)

def box(name, loc, size, mat, rot=(0, 0, 0), bevel=0.0, parent=None):
    mb = P.MB(); P.box(mb, (0, 0, 0), size, bevel=bevel, grain=2)
    o = mb.build(name, [mat], parent, sharp=30)
    o.location = loc; o.rotation_euler = rot; return o
# Shared unit meshes: bpy.ops primitives force a depsgraph update per call and
# made set build O(n^2) (240 crate tomatoes); data-API copies build in seconds.
_UNIT = {}
def _unit_mesh(kind, verts=20):
    key = (kind, verts)
    if key in _UNIT: return _UNIT[key]
    if kind == "sph":
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=20, ring_count=14)
    else:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=1.0, depth=1.0)
    o = bpy.context.active_object; me = o.data
    bpy.data.objects.remove(o)
    _ca = me.color_attributes.new("var", "FLOAT_COLOR", "POINT")  # tex_mat use_var
    _ca.data.foreach_set("color", [1.0, 1.0, 1.0, 1.0] * len(me.vertices))
    for poly in me.polygons: poly.use_smooth = True
    _UNIT[key] = me; return me
def cyl(name, loc, r, h, mat, rot=(math.pi / 2, 0, 0), parent=None, verts=20):
    me = _unit_mesh("cyl", verts).copy(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = (r, r, h)
    if parent: o.parent = parent
    return o
def sph(name, loc, r, mat, scale=(1, 1, 1), parent=None):
    me = _unit_mesh("sph").copy(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.location = loc; o.scale = (r * scale[0], r * scale[1], r * scale[2])
    if parent: o.parent = parent
    return o
def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e
def tube(name, p0, p1, r, mat, parent=None):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    o = cyl(name, (p0 + p1) / 2, r, d.length, mat, rot=(0, 0, 0), parent=parent, verts=10)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return o

M = {}
def mat(name, col, rough=0.7, emit=0.0, metal=0.0):
    if name not in M: M[name] = S.flat_mat(name, col, rough, emit, metal)
    return M[name]
def tmat(name, tex, col, **kw):
    if name not in M: M[name] = P.tex_mat(name, tex, col, **kw)
    return M[name]
INK = mat("ink", "#1b1622", 0.6)
PAPER = mat("paper", "#f2ead6", 0.9)
BRASS = mat("brass", "#c8a040", 0.35, metal=0.7)
STEEL = mat("steel", "#8a929c", 0.3, metal=0.8)
GOLDM = mat("gold", "#e8c84a", 0.28, metal=0.85)
TOM = mat("tomato", "#d8321e", 0.32)
TOM_D = mat("tomato_d", "#a81e12", 0.4)
LEAF = mat("leaf", "#3e7a2e", 0.8)
LEAF_L = mat("leaf_l", "#5a9a3e", 0.8)
GLASS = bpy.data.materials.new("glass"); GLASS.use_nodes = True
_gb = GLASS.node_tree.nodes["Principled BSDF"]
_gb.inputs["Base Color"].default_value = S.lin("#bcd8e8"); _gb.inputs["Alpha"].default_value = 0.16
_gb.inputs["Roughness"].default_value = 0.06
WARMWIN = mat("warmwin", "#ffca7a", 0.4, emit=1.4)
DAYWIN = mat("daywin", "#cfe4f4", 0.3, emit=0.85)

# ---------------------------------------------------------------- dressing helpers (world.md: FG/MG/BG, busy frames)
ANIM = {"flags": [], "gulls": [], "steam": [], "motes": [], "waves": [], "vines": []}
BOOK_COLS = ["#6a3a3a", "#3a4a6a", "#4a6a4a", "#7a5a2a", "#4a2e4a", "#2e5a5e", "#8a4a2c"]
def book_row(cx, cy, cz, n, w=0.09, h=0.42, seed=1, parent=None):
    rng = random.Random(seed)
    for i in range(n):
        hh = h * rng.uniform(0.82, 1.12)
        box("book", (cx + (i - n / 2) * (w + 0.015), cy, cz + hh / 2), (w, 0.26, hh),
            mat("bk" + BOOK_COLS[i % len(BOOK_COLS)], BOOK_COLS[i % len(BOOK_COLS)], 0.85),
            rot=(0, rng.uniform(-0.03, 0.03), 0), parent=parent)
        box("bookband", (cx + (i - n / 2) * (w + 0.015), cy - 0.135, cz + hh * 0.78), (w * 0.8, 0.01, 0.035), BRASS, parent=parent)
def paper_stack(cx, cy, cz, n=5, s=0.42, seed=2, parent=None):
    rng = random.Random(seed)
    for i in range(n):
        box("paper", (cx + rng.uniform(-0.02, 0.02), cy + rng.uniform(-0.02, 0.02), cz + i * 0.016),
            (s, s * 0.72, 0.014), PAPER, rot=(0, 0, rng.uniform(-0.16, 0.16)), parent=parent)
def column(cx, cy, h=4.6, r=0.3, mat_=None):
    m = mat_ or tmat("marble", "white_plaster_rough_01", "#e2d8c2", contrast=0.45, size=1.6, rough=0.7)
    box("col_base", (cx, cy, 0.22), (r * 2.7, r * 2.7, 0.44), m)
    cyl("col_shaft", (cx, cy, h / 2 + 0.3), r, h - 0.6, m, rot=(0, 0, 0), verts=24)
    for i in range(8):  # fluting ribs
        a_ = i / 8 * math.pi * 2
        cyl("col_flute", (cx + math.cos(a_) * r * 0.97, cy + math.sin(a_) * r * 0.97, h / 2 + 0.3),
            0.035, h - 0.7, m, rot=(0, 0, 0), verts=8)
    box("col_cap", (cx, cy, h + 0.12), (r * 2.8, r * 2.8, 0.3), m)
    cyl("col_neck", (cx, cy, h - 0.12), r * 1.25, 0.22, m, rot=(0, 0, 0), verts=24)
def flag(cx, cy, cz, col="#2e4a7a", s=1.0, pole_h=2.6):
    cyl("flagpole", (cx, cy, cz + pole_h / 2), 0.03, pole_h, BRASS, rot=(0, 0, 0))
    sph("flagball", (cx, cy, cz + pole_h + 0.05), 0.06, BRASS)
    root = empty("flag_root", (cx, cy, cz + pole_h - 0.32 * s))
    box("flag_cloth", (0.42 * s, 0, 0), (0.84 * s, 0.02, 0.5 * s), mat("flag" + col, col, 0.85), parent=root)
    box("flag_stripe", (0.42 * s, -0.015, 0.1 * s), (0.84 * s, 0.01, 0.13 * s), mat("flagw", "#f2ead6", 0.85), parent=root)
    box("flag_stripe2", (0.42 * s, -0.015, -0.14 * s), (0.84 * s, 0.01, 0.13 * s), mat("flagr", "#b03a30", 0.85), parent=root)
    ANIM["flags"].append((root, cx))
    return root
def sconce(cx, cy, cz, set_name, energy=26):
    cyl("sconce_arm", (cx, cy - 0.12, cz), 0.025, 0.3, BRASS)
    sph("sconce_globe", (cx, cy - 0.28, cz + 0.1), 0.13, mat("lampglow", "#ffd9a0", 0.4, emit=2.0))
    point((cx, cy - 0.55, cz + 0.15), energy, "#ffb060", 0.22, "sconce_pt", set_name)
def chair(cx, cy, cz=0.0, rot_z=0.0, col="#5a3d28"):
    root = empty("chair", (cx, cy, cz)); root.rotation_euler = (0, 0, rot_z)
    wm = tmat("chairw", "lacquered_cherry_wood", col, contrast=0.7, size=0.7)
    box("chair_seat", (0, 0, 0.46), (0.52, 0.48, 0.07), wm, parent=root)
    box("chair_back", (0, 0.24, 0.85), (0.52, 0.06, 0.8), wm, parent=root)
    box("chair_rail", (0, 0.24, 1.08), (0.44, 0.04, 0.12), mat("chairpad", "#6a2e2e", 0.85), parent=root)
    for dx in (-0.22, 0.22):
        for dy in (-0.2, 0.2):
            cyl("chair_leg", (dx, dy, 0.23), 0.03, 0.46, wm, rot=(0, 0, 0), parent=root)
    return root
def table(cx, cy, cz, w, d, h=0.92, col="#7a4a30"):
    wm = tmat("tablew" + col, "lacquered_cherry_wood", col, contrast=0.75, size=1.0, rough=0.6)
    box("table_top", (cx, cy, cz + h), (w, d, 0.09), wm, bevel=0.02)
    box("table_apron", (cx, cy, cz + h - 0.14), (w - 0.2, d - 0.2, 0.16), wm)
    for dx in (-w / 2 + 0.14, w / 2 - 0.14):
        for dy in (-d / 2 + 0.14, d / 2 - 0.14):
            box("table_leg", (cx + dx, cy + dy, cz + h / 2), (0.11, 0.11, h), wm)
    return cz + h + 0.045
def tomato_at(parent, loc, r=0.11, seed=0):
    root = empty("tomato", loc, parent=parent)
    sph("tom_body", (0, 0, 0), r, TOM, scale=(1, 1, 0.88), parent=root)
    sph("tom_shine", (-r * 0.35, -r * 0.75, r * 0.45), r * 0.28, mat("tomshine", "#ff8a70", 0.25, emit=0.35),
        scale=(1, 0.4, 0.7), parent=root)
    for i in range(5):  # calyx star
        a_ = i / 5 * math.pi * 2 + seed
        box("tom_leaf", (math.cos(a_) * r * 0.45, math.sin(a_) * r * 0.45, r * 0.82),
            (r * 0.85, r * 0.3, 0.015), LEAF, rot=(0, 0.35, a_), parent=root)
    cyl("tom_stem", (0, 0, r * 1.0), r * 0.12, r * 0.55, mat("stem", "#4a6a2a", 0.8), rot=(0.25, 0.15, 0), parent=root)
    return root
def crate_build(parent, loc, w=0.92, d=0.66, h=0.52, tomatoes=True, label=None, label_col="#8a2a1e"):
    """slatted crate, readable construction: corner posts, 3 slats/side, rim, label board."""
    root = empty("crate", loc, parent=parent)
    wm = tmat("cratew", "rough_wood", "#9a7248", contrast=0.85, size=0.7, rough=0.85, bump=0.35)
    wm2 = tmat("cratew2", "weathered_planks", "#7d5c38", contrast=0.8, size=0.7, rough=0.9)
    box("crate_floor", (0, 0, 0.04), (w, d, 0.08), wm2, parent=root)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("crate_post", (sx * (w / 2 - 0.05), sy * (d / 2 - 0.05), h / 2), (0.1, 0.1, h), wm2, parent=root)
    for i, zz in enumerate((0.16, 0.32, 0.47)):
        box("crate_slat_f", (0, -d / 2 + 0.03, zz * h / 0.52), (w, 0.055, 0.11), wm if i % 2 else wm2, parent=root)
        box("crate_slat_b", (0, d / 2 - 0.03, zz * h / 0.52), (w, 0.055, 0.11), wm2 if i % 2 else wm, parent=root)
        box("crate_slat_l", (-w / 2 + 0.03, 0, zz * h / 0.52), (0.055, d, 0.11), wm, parent=root)
        box("crate_slat_r", (w / 2 - 0.03, 0, zz * h / 0.52), (0.055, d, 0.11), wm2, parent=root)
    box("crate_rim_f", (0, -d / 2 + 0.02, h), (w + 0.06, 0.09, 0.07), wm2, parent=root)
    box("crate_rim_b", (0, d / 2 - 0.02, h), (w + 0.06, 0.09, 0.07), wm2, parent=root)
    box("crate_rim_l", (-w / 2 + 0.02, 0, h), (0.09, d + 0.06, 0.07), wm, parent=root)
    box("crate_rim_r", (w / 2 - 0.02, 0, h), (0.09, d + 0.06, 0.07), wm, parent=root)
    if tomatoes:
        rng = random.Random(7)
        for ix in range(4):
            for iy in range(3):
                tomato_at(root, (-w / 2 + 0.16 + ix * (w - 0.32) / 3 + rng.uniform(-0.02, 0.02),
                                 -d / 2 + 0.15 + iy * (d - 0.3) / 2, h - 0.02 + (0.05 if (ix + iy) % 3 == 0 else 0)),
                          r=0.105, seed=ix + iy)
    if label:
        box("crate_label", (0, -d / 2 - 0.015, h * 0.55), (w * 0.82, 0.02, h * 0.52), PAPER, parent=root)
        t = S.text_mesh(label, 0.17, (0, 0, 0), (math.pi / 2, 0, 0), col=label_col)
        t.parent = root; t.location = (0, -d / 2 - 0.045, h * 0.55)
    return root
def produce_pile(cx, cy, cz, kind="tomato", n=14, r=0.1, seed=3, parent=None):
    rng = random.Random(seed)
    cols = {"tomato": TOM, "apple": mat("apple", "#c82a2a", 0.3), "orange": mat("orange", "#e8841e", 0.45),
            "lemon": mat("lemon", "#e8c83a", 0.45), "greens": LEAF_L, "berry": mat("berry", "#5a2a6a", 0.35)}
    for i in range(n):
        layer = 0 if i < 8 else (1 if i < 12 else 2)
        a_ = rng.uniform(0, math.pi * 2); rr = (0.3 - layer * 0.11) * rng.uniform(0.2, 1.0)
        loc = (cx + math.cos(a_) * rr, cy + math.sin(a_) * rr * 0.7, cz + r * 0.8 + layer * r * 1.25)
        if kind == "tomato" and i % 3 == 0:
            tomato_at(parent, loc, r=r, seed=i)
        else:
            sph("produce", loc, r * rng.uniform(0.85, 1.1), cols[kind], scale=(1, 1, 0.9), parent=parent)
            if kind in ("apple", "orange"):
                cyl("fruit_stem", (loc[0], loc[1], loc[2] + r * 0.95), 0.012, 0.07, mat("stem", "#4a6a2a", 0.8),
                    rot=(0.3, 0, 0), parent=parent)
def bowl_build(parent, loc, r=0.3, col="#e8e2d2", fill="#7ab04a", fill_kind="salad"):
    root = empty("bowl", loc, parent=parent)
    sph("bowl_body", (0, 0, r * 0.32), r, mat("bowl" + col, col, 0.35), scale=(1, 1, 0.55), parent=root)
    cyl("bowl_rim", (0, 0, r * 0.62), r * 0.97, 0.03, mat("bowlrim", "#b03a30", 0.4), rot=(0, 0, 0), parent=root)
    cyl("bowl_foot", (0, 0, 0.02), r * 0.45, 0.05, mat("bowl" + col, col, 0.35), rot=(0, 0, 0), parent=root)
    if fill_kind == "salad":
        rng = random.Random(4)
        for i in range(16):
            a_ = rng.uniform(0, 6.28); rr = rng.uniform(0, r * 0.75)
            sph("salad_leaf", (math.cos(a_) * rr, math.sin(a_) * rr, r * 0.66 + rng.uniform(0, 0.05)),
                0.07, LEAF_L if i % 2 else LEAF, scale=(1.3, 1, 0.35), parent=root)
        for i in range(5):
            a_ = i * 1.26
            sph("salad_tom", (math.cos(a_) * r * 0.55, math.sin(a_) * r * 0.55, r * 0.74), 0.055, TOM, parent=root)
    elif fill_kind in ("soup", "sauce"):
        cyl("bowl_fill", (0, 0, r * 0.6), r * 0.88, 0.025, mat("fill" + fill, fill, 0.25, emit=0.12), rot=(0, 0, 0), parent=root)
        sph("fill_swirl", (r * 0.3, 0, r * 0.64), r * 0.3, mat("cream", "#f6ecd8", 0.4), scale=(1, 1, 0.25), parent=root)
    elif fill_kind == "berries":
        rng = random.Random(6)
        for i in range(18):
            a_ = rng.uniform(0, 6.28); rr = rng.uniform(0, r * 0.7)
            sph("berry", (math.cos(a_) * rr, math.sin(a_) * rr, r * 0.66 + rng.uniform(0, 0.06)), 0.045,
                mat("berry" + str(i % 3), ["#8a2a4a", "#3a2a6a", "#c83a4a"][i % 3], 0.3), parent=root)
    return root
def sign_board(cx, cy, cz, text, w=2.2, h=0.62, board="#2e2a33", col="#f2e4c4", size=0.4, parent=None):
    box("sign_board", (cx, cy, cz), (w, 0.07, h), mat("signbd" + board, board, 0.75), parent=parent)
    box("sign_frame", (cx, cy - 0.02, cz + h / 2), (w + 0.1, 0.05, 0.07), BRASS, parent=parent)
    box("sign_frame2", (cx, cy - 0.02, cz - h / 2), (w + 0.1, 0.05, 0.07), BRASS, parent=parent)
    t = S.text_mesh(text, size, (0, 0, 0), (math.pi / 2, 0, 0), col=col)
    if parent: t.parent = parent
    t.location = (cx, cy - 0.07, cz)
    return t
def steam_at(cx, cy, cz, n=5, scale=1.0):
    for i in range(n):
        m = bpy.data.materials.new("steam%d_%d" % (int(cx), i)); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = S.lin("#f4f6f8"); b.inputs["Alpha"].default_value = 0.0
        b.inputs["Roughness"].default_value = 1.0
        o = sph("steam", (cx, cy, cz), 0.09 * scale, m, scale=(1.2, 0.8, 0.9))
        o.visible_shadow = False
        ANIM["steam"].append((o, b, Vector((cx, cy, cz)), i / n, scale))
def dust(cx, cy, cz, size=(9, 6, 3.4)):
    try:
        o = S.motes((cx, cy, cz), size, 260, seed=int(cx) + 3)
        ANIM["motes"].append((o, cx))
    except Exception as e:
        print("motes skip", e)

# ---------------------------------------------------------------- SETS
SET_OBJS = {}
def snapshot_set(name, prev):
    now = list(bpy.data.objects)
    SET_OBJS[name] = [o for o in now if o not in prev]
    return now
def room_shell(ox, floor_tex, floor_col, wall_col, w=15.0, back_y=9.8, h=6.2, set_name="court"):
    fm = tmat("floor" + set_name, floor_tex, floor_col, contrast=0.8, size=1.7, rough=0.8, bump=0.3)
    wm = tmat("wall" + set_name, "white_plaster_rough_01", wall_col, contrast=0.5, size=2.4, rough=0.95, bump=0.22)
    box("floor", (ox, 4.2, -0.06), (w, 13.5, 0.12), fm)
    box("backwall", (ox, back_y, h / 2), (w, 0.3, h), wm)
    box("leftwall", (ox - w / 2, 4.2, h / 2), (0.3, 13.5, h), wm)
    box("rightwall", (ox + w / 2, 4.2, h / 2), (0.3, 13.5, h), wm)
    box("ceiling", (ox, 4.2, h + 0.1), (w, 13.5, 0.2), tmat("ceil" + set_name, "white_plaster_rough_01", "#d8ccb4", size=2.4))
    box("wainscot", (ox, back_y - 0.18, 0.75), (w, 0.08, 1.5),
        tmat("wains" + set_name, "lacquered_cherry_wood", "#5e3d26", contrast=0.7, size=1.2))
    box("cornice", (ox, back_y - 0.2, h - 0.35), (w, 0.14, 0.5), mat("cornice" + set_name, "#e6dbc4", 0.85))
    return fm, wm
def tall_window(ox, cx, cy, cz, w=1.7, h=3.4, glow=DAYWIN):
    S.plane("win_glow", w, h, glow, (ox + cx, cy, cz))
    for dx in (-w / 2, 0, w / 2):
        box("win_mull", (ox + cx + dx, cy - 0.04, cz), (0.09, 0.07, h + 0.1), INK)
    for dz in (-h / 2, -h / 6, h / 6, h / 2):
        box("win_bar", (ox + cx, cy - 0.04, cz + dz), (w + 0.1, 0.07, 0.09), INK)
    box("win_sill", (ox + cx, cy - 0.12, cz - h / 2 - 0.08), (w + 0.35, 0.22, 0.12),
        tmat("sillw", "lacquered_cherry_wood", "#6a4630", size=0.8))

# ===== COURT x=0: columns, bench, flags, lamps, books, papers, doors, dust
_prev = list(bpy.data.objects)
room_shell(0, "weathered_planks", "#8a6a4a", "#dccdb0", set_name="court")
box("carpet", (0, 3.4, 0.015), (2.6, 10.5, 0.03), tmat("carpet", "rough_wood", "#7a2430", contrast=0.55, size=1.4, rough=0.95))
box("carpet_edge", (0, 3.4, 0.008), (3.0, 10.9, 0.016), mat("carpetgold", "#b08a3e", 0.9))
for cx in (-4.6, -3.1, 3.1, 4.6):
    column(cx, 8.6, h=5.0, r=0.3)
for cx in (-5.6, 5.6):
    column(cx, 3.2, h=5.0, r=0.34)   # FG framing columns
tall_window(0, -6.2, 9.6, 3.1); tall_window(0, 6.2, 9.6, 3.1)
sign_board(0, 9.55, 5.15, "SUPREME COURT", w=4.6, h=0.8, board="#3a2c1c", size=0.52)
# bench: long panelled desk, platform, seal, name plates, papers, water glasses, gavel block
bench_m = tmat("benchw", "lacquered_cherry_wood", "#5e3a24", contrast=0.75, size=1.1, rough=0.55)
box("bench_platform", (0, 7.5, 0.21), (8.6, 2.2, 0.42), bench_m)
box("bench_front", (0, 6.62, 0.62), (8.2, 0.28, 1.24), bench_m, bevel=0.03)
box("bench_top", (0, 6.95, 1.28), (8.5, 0.95, 0.12), tmat("benchtop", "lacquered_cherry_wood", "#7d5230", size=1.0, rough=0.45))
for i in range(9):
    bx = -3.2 + i * 0.8
    box("bench_panel", (bx, 6.46, 0.64), (0.62, 0.05, 0.92), tmat("benchpanel", "lacquered_cherry_wood", "#6e452a", size=0.7))
    box("nameplate", (bx, 6.43, 1.12), (0.5, 0.03, 0.14), BRASS)
    paper_stack(bx + 0.18, 6.85, 1.35, n=3, s=0.34, seed=i + 3)
    cyl("waterglass", (bx - 0.26, 6.8, 1.44), 0.045, 0.13, GLASS, rot=(0, 0, 0))
    chair(bx, 7.65, 0.42, rot_z=math.pi, col="#4a2e1e")
cyl("seal", (0, 6.44, 0.66), 0.42, 0.05, BRASS)
cyl("seal_in", (0, 6.41, 0.66), 0.32, 0.05, mat("sealblue", "#2e4a7a", 0.5))
flag(-4.35, 8.9, 0.42, col="#2e4a7a", s=1.15); flag(4.35, 8.9, 0.42, col="#7a2430", s=1.15)
# counsel tables + chairs + books/papers (MG), railing + gallery benches (FG)
for sx in (-1.9, 1.9):
    top = table(sx, 4.55, 0, 2.3, 0.95, h=0.9)
    book_row(sx - 0.55, 4.75, top, 5, seed=int(sx * 10) + 20)
    paper_stack(sx + 0.55, 4.4, top, n=6, s=0.46, seed=int(sx * 10) + 30)
    cyl("inkwell", (sx + 0.15, 4.75, top + 0.05), 0.05, 0.09, INK, rot=(0, 0, 0))
    chair(sx - 0.55, 3.75, 0, rot_z=0); chair(sx + 0.55, 3.75, 0, rot_z=0)
for i in range(13):
    cyl("rail_post", (-3.6 + i * 0.6, 2.15, 0.45), 0.035, 0.9, bench_m, rot=(0, 0, 0))
box("rail_top", (0, 2.15, 0.92), (7.6, 0.09, 0.09), bench_m)
box("gallery_bench", (-3.4, 0.6, 0.3), (3.4, 0.6, 0.16), bench_m)
box("gallery_bench2", (3.4, 0.6, 0.3), (3.4, 0.6, 0.16), bench_m)
box("gallery_back", (-3.4, 0.95, 0.75), (3.4, 0.1, 0.8), bench_m)
box("gallery_back2", (3.4, 0.95, 0.75), (3.4, 0.1, 0.8), bench_m)
# bookshelves on side walls
for sx in (-6.9, 6.9):
    for sh in range(4):
        box("shelf", (sx, 7.6, 0.9 + sh * 0.85), (0.5, 3.4, 0.07), bench_m)
        for i in range(9):
            hh = 0.55 + (i % 3) * 0.08
            box("shelfbook", (sx, 6.15 + i * 0.36, 0.94 + sh * 0.85 + hh / 2), (0.34, 0.3, hh),
                mat("bk" + BOOK_COLS[(i + sh) % 7], BOOK_COLS[(i + sh) % 7], 0.85))
# double doors back-left (shot 1 entrance), hinged panels animated
box("door_frame", (-5.9, 9.62, 1.85), (2.5, 0.22, 3.9), bench_m)
box("door_dark", (-5.9, 9.78, 1.8), (2.05, 0.1, 3.5), mat("doordark", "#241a12", 0.95))
DOORS = []
for sx, nm in ((-1, "door_l"), (1, "door_r")):
    hinge = empty(nm + "_hinge", (-5.9 + sx * 1.02, 9.58, 0))
    box(nm, (-sx * 0.51, 0, 1.75), (1.02, 0.09, 3.5),
        tmat("doorw", "lacquered_cherry_wood", "#6e452a", contrast=0.7, size=0.9), parent=hinge)
    box(nm + "_panel", (-sx * 0.51, -0.06, 2.35), (0.72, 0.04, 1.5), bench_m, parent=hinge)
    box(nm + "_panel2", (-sx * 0.51, -0.06, 0.85), (0.72, 0.04, 1.3), bench_m, parent=hinge)
    sph(nm + "_knob", (-sx * 0.14, -0.12, 1.55), 0.06, BRASS, parent=hinge)
    DOORS.append((hinge, sx))
sign_board(-5.9, 9.5, 4.15, "COURT", w=1.7, h=0.55, size=0.42)
# chandelier + sconces + points + dust
cyl("chand_rod", (0, 4.6, 5.7), 0.03, 1.1, BRASS, rot=(0, 0, 0))
CHANDELIER = empty("chandelier", (0, 4.6, 5.15))
bpy.ops.mesh.primitive_torus_add(major_radius=0.85, minor_radius=0.045, location=(0, 0, 0))
_ring = bpy.context.active_object; _ring.name = "chand_ring"; _ring.data.materials.append(BRASS); _ring.parent = CHANDELIER
for i in range(8):
    a_ = i / 8 * math.pi * 2
    sph("chand_bulb", (math.cos(a_) * 0.85, math.sin(a_) * 0.85, 0.16), 0.09,
        mat("lampglow", "#ffd9a0", 0.4, emit=2.0), parent=CHANDELIER)
    cyl("chand_candle", (math.cos(a_) * 0.85, math.sin(a_) * 0.85, 0.02), 0.025, 0.18, PAPER, rot=(0, 0, 0), parent=CHANDELIER)
for cx in (-6.2, 6.2):
    sconce(cx, 9.6, 3.4, "court")
point((0, 3.2, 3.6), 130, "#ffd8a0", 0.6, "court_pt", "court")
point((-3.5, 6.5, 2.8), 70, "#ffcf9a", 0.4, "court_pt2", "court")
point((3.5, 6.5, 2.8), 70, "#ffcf9a", 0.4, "court_pt3", "court")
dust(0, 5.0, 2.6)
_prev = snapshot_set("court", _prev)

# ===== STAIRS x=60: courthouse facade, pediment, steps, calendar, flags, lamps
SX = 60
ground_m = S.ground_mat("stairsg", [("gravel_road", "#9a948a", 3.0, 0.6), ("dirt_floor", "#7d7668", 2.2, 0.7),
                                    ("white_plaster_rough_01", "#b0a898", 2.6, 0.5)], haze_col="#cfd8e2", haze_d=(60, 500, 0.8))
S.ground("stairs_ground", (70, 60), (40, 30), lambda x, y: 0.0, ground_m,
         {"g1": lambda x, y: 0.6, "g2": lambda x, y: 0.2}, center=(SX, 10))
box("plaza", (SX, 1.5, 0.03), (17, 12, 0.06), tmat("plaza", "gravel_road", "#a89e90", contrast=0.65, size=2.2, rough=0.95))
facade_m = tmat("facade", "white_plaster_rough_01", "#ddd0b4", contrast=0.5, size=2.2, rough=0.9)
box("courthouse", (SX, 13.5, 3.4), (16, 2.2, 6.8), facade_m)
box("pediment_base", (SX, 12.6, 7.0), (13, 1.4, 0.5), facade_m)
for i in range(9):  # triangular pediment steps
    box("pediment", (SX, 12.6, 7.35 + i * 0.24), (12.4 - i * 1.35, 1.2, 0.26), facade_m)
cyl("pediment_seal", (SX, 11.95, 7.9), 0.55, 0.1, BRASS)
sign_board(SX, 12.3, 6.35, "COURT", w=3.4, h=0.85, board="#3a2c1c", size=0.62)
for cx in (-5.4, -3.6, -1.8, 1.8, 3.6, 5.4):
    column(SX + cx, 11.6, h=5.4, r=0.34)
box("portico_roof", (SX, 11.6, 5.95), (13.4, 2.6, 0.35), facade_m)
box("court_door", (SX, 12.35, 1.9), (2.4, 0.18, 3.8), tmat("doorw", "lacquered_cherry_wood", "#5e3a24", size=0.9))
for cx in (-6.6, -4.5, 4.5, 6.6):
    tall_window(SX, cx, 12.36, 3.6, w=1.4, h=3.0)
for i in range(8):  # wide stairs descending to plaza
    box("stair", (SX, 10.6 - i * 0.78, 1.32 - i * 0.19), (11.5, 0.85, 0.24),
        tmat("stairm", "white_plaster_rough_01", "#cfc2a8", contrast=0.5, size=1.8, rough=0.9))
for sx in (-6.1, 6.1):
    box("stair_rail", (SX + sx, 7.9, 1.15), (0.35, 6.4, 0.3), facade_m, rot=(math.radians(13.5), 0, 0))
    cyl("stair_post", (SX + sx, 4.9, 0.65), 0.16, 1.3, facade_m, rot=(0, 0, 0))
    sph("stair_ball", (SX + sx, 4.9, 1.42), 0.22, facade_m)
    try: S.asset("dl_ph_models/street_lamp_01", (SX + sx * 1.25, 3.6, 0), 0.3, height=3.8)
    except Exception as e: print("lamp skip", e)
    sph("lampglobe", (SX + sx * 1.25, 3.6, 3.75), 0.17, mat("lampglow", "#ffd9a0", 0.4, emit=1.6))
    # planters with shrubs + flowers
    box("planter", (SX + sx * 0.82, 3.4, 0.35), (1.7, 0.9, 0.7), tmat("planterw", "weathered_planks", "#6a5138", size=0.8))
    for j in range(5):
        sph("shrub", (SX + sx * 0.82 - 0.6 + j * 0.3, 3.4, 0.95), 0.3, LEAF if j % 2 else LEAF_L, scale=(1, 1, 0.8))
        sph("flower", (SX + sx * 0.82 - 0.45 + j * 0.3, 3.15, 1.12), 0.07,
            mat("flower" + str(j % 3), ["#d84a6a", "#e8b81e", "#e8e2f2"][j % 3], 0.6))
flag(SX - 7.6, 8.5, 0, col="#2e4a7a", s=1.3, pole_h=4.6)
flag(SX + 7.6, 8.5, 0, col="#7a2430", s=1.3, pole_h=4.6)
for tx in (-11, 11, -14.5, 14.5):
    cyl("tree_trunk", (SX + tx, 7.5, 1.4), 0.18, 2.8, tmat("bark", "rough_wood", "#5a4632", size=0.6), rot=(0, 0, 0))
    for j, (dx, dz, r) in enumerate(((0, 3.6, 1.5), (-0.9, 3.0, 1.05), (0.9, 3.1, 1.1))):
        sph("tree_top", (SX + tx + dx, 7.5, dz), r, LEAF if j % 2 else LEAF_L, scale=(1, 0.85, 0.9))
# calendar board FG right: pages flip (years pass)
CAL = empty("calendar", (SX + 2.05, 5.1, 0))
box("cal_post", (0, 0, 0.75), (0.12, 0.12, 1.5), bench_m, parent=CAL)
box("cal_board", (0, 0, 1.95), (1.35, 0.08, 1.5), PAPER, parent=CAL)
box("cal_header", (0, -0.05, 2.52), (1.35, 0.03, 0.34), mat("calred", "#a82a2a", 0.7), parent=CAL)
_ct = S.text_mesh("1893", 0.3, (0, 0, 0), (math.pi / 2, 0, 0), col="#ffffff")
_ct.parent = CAL; _ct.location = (0, -0.09, 2.52)
CAL_PAGES = []
for i in range(6):
    hinge = empty("cal_page_hinge", (0, -0.06, 2.32), parent=CAL)
    box("cal_page", (0, 0, -0.52), (1.18, 0.015, 1.04), PAPER, parent=hinge)
    for r_ in range(4):
        box("cal_line", (0, -0.015, -0.25 - r_ * 0.2), (0.95, 0.008, 0.045), mat("calline", "#8a94a2", 0.9), parent=hinge)
    CAL_PAGES.append(hinge)
_prev = snapshot_set("stairs", _prev)

# ===== PORT x=120: ship, water, crane, crates, cart, gulls, customs house, gate
PX = 120
box("dock", (PX, 2.5, -0.08), (26, 11, 0.16), tmat("dockw", "weathered_planks", "#7d6242", contrast=0.85, size=1.5, rough=0.9, bump=0.35))
for i in range(16):
    box("dock_seam", (PX - 12 + i * 1.6, 2.5, 0.012), (0.07, 11, 0.02), mat("dockdark", "#4a3826", 0.95))
box("dock_edge", (PX, 8.05, 0.12), (26, 0.4, 0.4), tmat("dockedge", "rough_wood", "#5e4630", size=1.0))
water_m = mat("water", "#1e5a7a", 0.12, metal=0.1)
box("water", (PX, 15.5, -0.28), (60, 15, 0.1), water_m)
for i in range(14):  # moving wave strips (animated in pose_frame)
    o = box("wave", (PX - 14 + i * 2.1, 9.6 + (i % 4) * 1.7, -0.18), (1.5, 0.16, 0.05),
            mat("foam", "#dceef6", 0.5, emit=0.25))
    ANIM["waves"].append((o, o.location.x, i))
for bx in (-7.5, -2.5, 2.5, 7.5):
    cyl("bollard", (PX + bx, 7.4, 0.32), 0.16, 0.64, mat("iron", "#2c2c30", 0.5, metal=0.5), rot=(0, 0, 0))
    sph("bollard_top", (PX + bx, 7.4, 0.66), 0.19, mat("iron", "#2c2c30", 0.5, metal=0.5))
# ship (bobbing root): hull, masts, sails, rigging, crates on deck, flag
SHIP = empty("ship", (PX - 2.5, 13.2, 0))
hull_m = tmat("hull", "weathered_plank_siding", "#4a3a30", contrast=0.8, size=1.6, rough=0.85)
box("hull", (0, 0, 0.9), (11.5, 2.6, 1.9), hull_m, bevel=0.25, parent=SHIP)
box("hull_stripe", (0, -1.32, 1.45), (11.2, 0.06, 0.4), mat("hullred", "#8a2a22", 0.7), parent=SHIP)
box("deck", (0, 0, 1.9), (11.0, 2.4, 0.14), tmat("deckw", "weathered_planks", "#9a7a52", size=1.2), parent=SHIP)
box("bow", (6.1, 0, 1.15), (1.6, 1.7, 1.5), hull_m, rot=(0, 0, 0.0), bevel=0.3, parent=SHIP)
for i in range(7):
    cyl("porthole", (-4.5 + i * 1.5, -1.34, 0.95), 0.17, 0.06, BRASS, parent=SHIP)
sail_m = tmat("sail", "white_plaster_rough_01", "#efe4cc", contrast=0.4, size=1.6, rough=0.9)
SAILS = []
for mx, mh in ((-3.4, 6.4), (0.2, 7.6), (3.6, 6.0)):
    cyl("mast", (mx, 0, 1.9 + mh / 2), 0.09, mh, tmat("mastw", "rough_wood", "#6a5138", size=0.8), rot=(0, 0, 0), parent=SHIP)
    for j, (sy, sw) in enumerate(((0.78, 2.6), (0.52, 3.1), (0.27, 3.5))):
        sail = box("sail", (mx, -0.12, 1.9 + mh * sy), (sw, 0.05, mh * 0.21), sail_m,
                   rot=(0.04 * (j - 1), 0, 0.02), parent=SHIP)
        SAILS.append(sail)
        cyl("yard", (mx, -0.12, 1.9 + mh * (sy + 0.115)), 0.04, sw + 0.5,
            tmat("mastw", "rough_wood", "#6a5138", size=0.8), rot=(0, 0, math.pi / 2), parent=SHIP)
    tube("rigging", (mx, 0, 1.9 + mh), (mx - 2.6, -1.1, 2.0), 0.016, INK, parent=SHIP)
    tube("rigging2", (mx, 0, 1.9 + mh), (mx + 2.6, -1.1, 2.0), 0.016, INK, parent=SHIP)
crate_build(SHIP, (-4.6, 0.4, 1.97), tomatoes=True)
crate_build(SHIP, (4.7, 0.3, 1.97), tomatoes=False)
crate_build(SHIP, (4.7, 0.3, 2.52), tomatoes=True)
for i in range(3):
    try:
        o = S.asset("barrel_03", (PX - 8.6 + i * 0.85, 5.6, 0), i * 0.7, height=0.92)
    except Exception as e: print("barrel skip", e)
# crane with swinging crate
CRANE = empty("crane", (PX + 5.6, 6.6, 0))
crane_m = tmat("crane", "rusty_metal_04", "#5e4a3a", contrast=0.7, size=1.0, rough=0.7)
for dx in (-0.7, 0.7):
    box("crane_leg", (dx, 0, 2.4), (0.22, 0.22, 4.8), crane_m, parent=CRANE)
    box("crane_leg2", (dx, 1.4, 2.4), (0.22, 0.22, 4.8), crane_m, parent=CRANE)
box("crane_top", (0, 0.7, 4.85), (1.8, 1.9, 0.28), crane_m, parent=CRANE)
box("crane_arm", (-1.9, 0.2, 5.35), (4.6, 0.2, 0.24), crane_m, rot=(0, math.radians(7), 0), parent=CRANE)
tube("crane_tie", (0.6, 0.7, 5.0), (-3.9, 0.2, 5.75), 0.025, INK, parent=CRANE)
CRANE_HOOK = empty("crane_hook", (-3.7, 0.2, 5.68), parent=CRANE)
cyl("crane_cable", (0, 0, -1.15), 0.022, 2.3, INK, rot=(0, 0, 0), parent=CRANE_HOOK)
crate_build(CRANE_HOOK, (0, 0, -2.85), tomatoes=True)
# customs house + gate arch (fruit enters free) + warehouse
box("customs_house", (PX - 8.6, 6.4, 2.1), (5.2, 2.4, 4.2),
    tmat("customsw", "weathered_plank_siding", "#8a6a4e", contrast=0.75, size=1.5, rough=0.9))
box("customs_roof", (PX - 8.6, 6.4, 4.45), (5.8, 3.0, 0.28), mat("roofred", "#7a3a2e", 0.85), rot=(math.radians(7), 0, 0))
sign_board(PX - 8.6, 5.15, 3.55, "CUSTOMS", w=3.2, h=0.7, size=0.5)
tall_window(PX, -9.8, 5.18, 1.9, w=1.2, h=2.0, glow=WARMWIN)
box("customs_door", (PX - 7.4, 5.18, 1.05), (1.05, 0.1, 2.1), bench_m)
for gx in (-1.7, 1.7):
    column(PX + 8.3 + gx, 5.2, h=3.6, r=0.26)
box("gate_top", (PX + 8.3, 5.2, 4.05), (4.6, 0.7, 0.55), facade_m)
sign_board(PX + 8.3, 4.8, 4.05, "FRUIT FREE", w=3.4, h=0.62, board="#2e5a3a", size=0.46)
flag(PX + 8.3, 5.2, 4.3, col="#3a7a4a", s=0.9, pole_h=1.6)
# crate stacks + sacks + ropes + lamp FG
for i, (cx, cy, cz, tom) in enumerate(((-5.6, 4.6, 0, True), (-5.6, 4.6, 0.55, True), (-4.5, 4.7, 0, False),
                                        (3.4, 5.9, 0, True), (4.5, 6.0, 0, True), (-1.2, 6.3, 0, False),
                                        (6.9, 2.2, 0, True), (-7.2, 1.6, 0, True))):
    c = crate_build(None, (PX + cx, cy, cz), tomatoes=tom)
    c.rotation_euler = (0, 0, (i % 3 - 1) * 0.14)
for i in range(5):
    sph("sack", (PX - 3.2 + i * 0.55, 5.9 + (i % 2) * 0.3, 0.34), 0.36,
        tmat("sackm", "rough_wood", "#b09a72", contrast=0.6, size=0.6, rough=0.95), scale=(1, 0.85, 0.95))
for i in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.34, minor_radius=0.07, location=(PX + 1.8 + i * 1.7, 6.9, 0.08))
    o = bpy.context.active_object; o.name = "rope_coil"
    o.data.materials.append(tmat("ropem", "rough_wood", "#9a7f56", size=0.5))
try: S.asset("dl_ph_models/street_lamp_01", (PX - 6.4, 0.8, 0), 0.3, height=3.8)
except Exception as e: print("lamp skip", e)
sph("port_lamp_globe", (PX - 6.4, 0.8, 3.75), 0.17, mat("lampglow", "#ffd9a0", 0.4, emit=1.4))
# hand cart (animated: crates moving, wheels turn by distance)
CART = empty("cart", (PX, 3.4, 0))
box("cart_bed", (0, 0, 0.62), (2.1, 1.05, 0.1), tmat("cartw", "rough_wood", "#8a6242", size=0.9), parent=CART)
for sy in (-0.52, 0.52):
    box("cart_side", (0, sy, 0.85), (2.1, 0.06, 0.4), tmat("cartw", "rough_wood", "#8a6242", size=0.9), parent=CART)
CART_WHEELS = []
for wx in (-0.75, 0.75):
    piv = empty("cart_wheel_piv", (wx, -0.58, 0.42), parent=CART)
    cyl("cart_wheel", (0, 0, 0), 0.42, 0.09, mat("wheelw", "#5e4630", 0.8), parent=piv)
    cyl("cart_hub", (0, -0.06, 0), 0.13, 0.08, BRASS, parent=piv)
    for i in range(3):
        box("cart_spoke", (0, -0.055, 0), (0.76, 0.03, 0.07), mat("spokew", "#a8845e", 0.8),
            rot=(0, i * math.pi / 3, 0), parent=piv)
    CART_WHEELS.append(piv)
for sx in (-1, 1):
    tube("cart_handle", (sx * 1.05, -0.35, 0.62), (sx * 1.75, -0.35, 0.95), 0.035,
         tmat("cartw", "rough_wood", "#8a6242", size=0.9), parent=CART)
    tube("cart_handle2", (sx * 1.05, 0.35, 0.62), (sx * 1.75, 0.35, 0.95), 0.035,
         tmat("cartw", "rough_wood", "#8a6242", size=0.9), parent=CART)
crate_build(CART, (-0.5, 0, 0.67), w=0.85, d=0.8, tomatoes=True)
crate_build(CART, (0.48, 0, 0.67), w=0.85, d=0.8, tomatoes=True)
# pay-row crates are hero props (crate3-6), shown only in shot 28
# gulls: white bodies, flapping wings, circling (animated)
for i in range(5):
    g = empty("gull", (PX - 6 + i * 3, 11, 5.5 + i * 0.4))
    sph("gull_body", (0, 0, 0), 0.16, mat("gullw", "#f4f6f8", 0.8), scale=(1.7, 0.8, 0.75), parent=g)
    sph("gull_head", (0.3, 0, 0.08), 0.1, mat("gullw", "#f4f6f8", 0.8), parent=g)
    cyl("gull_beak", (0.46, 0, 0.06), 0.03, 0.16, mat("beak", "#e8a81e", 0.6), rot=(0, 0, math.pi / 2), parent=g)
    wl = box("gull_wing_l", (-0.05, -0.42, 0.05), (0.5, 0.8, 0.03), mat("gullg", "#c8d2da", 0.85), parent=g)
    wr = box("gull_wing_r", (-0.05, 0.42, 0.05), (0.5, 0.8, 0.03), mat("gullg", "#c8d2da", 0.85), parent=g)
    ANIM["gulls"].append((g, wl, wr, i))
_prev = snapshot_set("port", _prev)

# ===== LAB x=180: benches, flasks, microscope, shelves, chalkboard, plants
LX = 180
room_shell(LX, "weathered_planks", "#7d6a52", "#ccd4c8", set_name="lab")
box("lab_tiles", (LX, 4.0, 0.012), (12, 8.5, 0.025), tmat("tiles", "white_plaster_rough_01", "#aebbb2", contrast=0.55, size=1.1, rough=0.6))
tall_window(LX, -4.8, 9.6, 3.3, glow=DAYWIN); tall_window(LX, 4.8, 9.6, 3.3, glow=DAYWIN)
sign_board(LX, 9.55, 5.3, "PLANT SCIENCE", w=4.2, h=0.72, board="#2e4438", size=0.46)
# chalkboard with tomato diagram (painted in world: circles + labels)
box("chalkboard", (LX + 2.9, 9.58, 3.1), (3.6, 0.1, 2.3), mat("chalk", "#2e4438", 0.9))
box("chalk_frame", (LX + 2.9, 9.6, 3.1), (3.85, 0.06, 2.55), bench_m)
cyl("chalk_tom", (LX + 2.1, 9.5, 3.25), 0.52, 0.04, mat("chalkred", "#d86a5a", 0.9))
cyl("chalk_tom_in", (LX + 2.1, 9.47, 3.25), 0.4, 0.04, mat("chalkpink", "#e8a898", 0.9))
for i in range(6):
    a_ = i / 6 * math.pi * 2
    sph("chalk_seed", (LX + 2.1 + math.cos(a_) * 0.24, 9.44, 3.25 + math.sin(a_) * 0.24), 0.055,
        mat("chalkw", "#f2f2ea", 0.9), scale=(0.7, 0.4, 1.1))
for i, txt in enumerate(("SEEDS", "FRUIT")):
    t = S.text_mesh(txt, 0.34, (LX + 3.85, 9.48, 3.65 - i * 0.75), (math.pi / 2, 0, 0), col="#f2f2ea")
for i in range(3):
    box("chalk_line", (LX + 3.85, 9.5, 2.95 - i * 0.28), (1.3, 0.03, 0.05), mat("chalkw", "#f2f2ea", 0.9))
def flask(cx, cy, cz, col, s=1.0, parent=None):
    root = empty("flask", (cx, cy, cz), parent=parent)
    sph("flask_body", (0, 0, 0.16 * s), 0.17 * s, mat("flask" + col, col, 0.15, emit=0.35), scale=(1, 1, 0.95), parent=root)
    cyl("flask_neck", (0, 0, 0.42 * s), 0.055 * s, 0.3 * s, GLASS, rot=(0, 0, 0), parent=root)
    cyl("flask_lip", (0, 0, 0.58 * s), 0.075 * s, 0.05 * s, GLASS, rot=(0, 0, 0), parent=root)
    sph("flask_bubble", (0.05 * s, -0.1 * s, 0.24 * s), 0.045 * s, mat("bubble", "#ffffff", 0.3, emit=0.5), parent=root)
    return root
for bx in (-3.4, 0.6, 4.2):
    top = table(LX + bx, 5.6, 0, 3.4, 1.15, h=0.98, col="#6a5138")
    for i, col in enumerate(("#3aa85e", "#2a7ac8", "#d84a3a", "#e8b81e", "#7a4ac8")):
        flask(LX + bx - 1.3 + i * 0.62, 5.95, top, col, s=0.9 + (i % 3) * 0.18)
    paper_stack(LX + bx + 1.15, 5.35, top, n=4, s=0.44, seed=int(bx * 10) + 40)
    book_row(LX + bx - 1.15, 5.3, top, 4, seed=int(bx * 10) + 50)
    try: S.asset("painted_wooden_stool", (LX + bx - 0.7, 4.55, 0), 0.4, height=0.58)
    except Exception as e: print("stool skip", e)
    chair(LX + bx + 0.8, 4.5, 0, rot_z=0.2)
# hero microscope bench centre-left
top = table(LX - 1.5, 3.4, 0, 2.6, 1.1, h=0.98, col="#5e4630")
MICRO = empty("microscope", (LX - 1.5, 3.55, top))
box("micro_base", (0, 0, 0.05), (0.62, 0.5, 0.1), mat("microiron", "#2c3038", 0.4, metal=0.6), parent=MICRO)
box("micro_stage", (0, -0.05, 0.42), (0.58, 0.48, 0.05), mat("microiron", "#2c3038", 0.4, metal=0.6), parent=MICRO)
box("micro_slide", (0, -0.08, 0.46), (0.34, 0.2, 0.015), GLASS, parent=MICRO)
sph("micro_seed", (0, -0.1, 0.48), 0.045, mat("seedm", "#e8d8a8", 0.6), scale=(0.7, 0.5, 1.1), parent=MICRO)
tube("micro_arm", (0, 0.22, 0.1), (0, 0.05, 0.95), 0.055, mat("microiron", "#2c3038", 0.4, metal=0.6), parent=MICRO)
tube("micro_tube", (0, 0.12, 1.18), (0, -0.12, 0.62), 0.085, BRASS, parent=MICRO)
cyl("micro_eye", (0, 0.16, 1.26), 0.065, 0.14, mat("microiron", "#2c3038", 0.4, metal=0.6), rot=(0.42, 0, 0), parent=MICRO)
cyl("micro_lens", (0, -0.14, 0.58), 0.055, 0.12, STEEL, rot=(0.42, 0, 0), parent=MICRO)
for sx in (-1, 1):
    cyl("micro_knob", (sx * 0.2, 0.1, 0.78), 0.075, 0.06, BRASS, rot=(0, 0, math.pi / 2), parent=MICRO)
tomato_at(None, (LX - 0.55, 3.3, top + 0.11), r=0.12)
crate_build(None, (LX + 2.6, 3.2, 0), tomatoes=True)
# shelves of bottles + plant pots + hanging lamp
for sx in (-6.6, 6.6):
    for sh in range(4):
        box("lab_shelf", (LX + sx, 7.8, 1.0 + sh * 0.8), (0.55, 3.6, 0.07), bench_m)
        for i in range(7):
            flask(LX + sx, 6.35 + i * 0.48, 1.04 + sh * 0.8,
                  ["#3aa85e", "#2a7ac8", "#d84a3a", "#e8b81e"][i % 4], s=0.62)
for px in (-5.6, 5.9, -2.2):
    cyl("plant_pot", (LX + px, 8.7, 0.32), 0.34, 0.64, mat("terra", "#a85a38", 0.85), rot=(0, 0, 0))
    tube("plant_stem", (LX + px, 8.7, 0.6), (LX + px + 0.1, 8.7, 1.7), 0.035, LEAF)
    for j in range(6):
        a_ = j * 1.05
        sph("plant_leaf", (LX + px + math.cos(a_) * 0.42, 8.7 + math.sin(a_) * 0.3, 1.45 + (j % 3) * 0.22),
            0.3, LEAF if j % 2 else LEAF_L, scale=(1.25, 0.7, 0.55))
    tomato_at(None, (LX + px + 0.45, 8.45, 1.25), r=0.1)
cyl("lab_lamp_rod", (LX, 4.6, 5.5), 0.025, 1.2, INK, rot=(0, 0, 0))
cyl("lab_lamp_shade", (LX, 4.6, 4.82), 0.55, 0.4, mat("shade", "#2e5a4a", 0.5, metal=0.3), rot=(0, 0, 0))
sph("lab_bulb", (LX, 4.6, 4.6), 0.14, mat("lampglow", "#fff2d8", 0.4, emit=2.2))
point((LX, 3.6, 3.4), 120, "#e8f0e2", 0.6, "lab_pt", "lab")
point((LX - 3.5, 6.5, 2.8), 60, "#d8e8f2", 0.4, "lab_pt2", "lab")
dust(LX, 5.0, 2.6)
_prev = snapshot_set("lab", _prev)

# ===== MARKET x=240: stalls, awnings, produce, signs, cobbles, buildings
MX = 240
gm = S.ground_mat("marketg", [("gravel_road", "#8d8578", 2.6, 0.65), ("dirt_floor", "#776c5c", 2.0, 0.7),
                              ("white_plaster_rough_01", "#a39a8c", 2.4, 0.5)], haze_col="#cfd8e2", haze_d=(60, 500, 0.8))
S.ground("market_ground", (70, 55), (40, 28), lambda x, y: 0.0, gm,
         {"g1": lambda x, y: 0.6, "g2": lambda x, y: 0.25}, center=(MX, 9))
box("cobbles", (MX, 3.6, 0.025), (19, 11, 0.05), tmat("cobble", "gravel_road", "#989084", contrast=0.7, size=1.3, rough=0.95))
for i, (fx, col, sign) in enumerate([(-11, "#a88a6a", "BAKERY"), (-3.7, "#7d8a6a", "MARKET"), (3.7, "#8a6a7a", "GROCER"), (11, "#6a7a8a", "HOTEL")]):
    S.facade(MX + fx, 13.5, 7.0, 4.8, col, seed=23 + i, porch=True, name="mshop%d" % i)
    sign_board(MX + fx, 13.24, 5.7, sign, w=4.6, h=0.8, size=0.52)
    for wx in (-2.0, 0.0, 2.0):
        S.plane("mshopwin", 1.3, 1.7, WARMWIN, (MX + fx + wx, 13.32, 1.5))
AWNINGS = []
def stall(cx, cy, awn_col, sign, kind, seed=1):
    root = empty("stall", (MX + cx, cy, 0))
    wm = tmat("stallw", "rough_wood", "#8a6242", size=0.9)
    top = 1.02
    box("stall_counter", (0, 0, top - 0.06), (3.3, 1.25, 0.12), wm, parent=root)
    box("stall_front", (0, -0.58, 0.5), (3.3, 0.09, 1.0),
        tmat("stallfront", "weathered_plank_siding", "#7d5c38", size=1.0), parent=root)
    for dx in (-1.55, 1.55):
        for dy in (-0.55, 0.55):
            cyl("stall_post", (dx, dy, 1.55), 0.055, 3.1, wm, rot=(0, 0, 0), parent=root)
    awn = empty("awning", (0, 0, 3.05), parent=root)
    for i in range(8):
        box("awn_stripe", (-1.75 + i * 0.5, -0.25, 0), (0.5, 2.1, 0.045),
            mat("awn" + (awn_col if i % 2 else "w"), awn_col if i % 2 else "#f2ead6", 0.9),
            rot=(math.radians(16), 0, 0), parent=awn)
    for i in range(8):  # scalloped valance
        sph("awn_scallop", (-1.75 + i * 0.5, -1.22, -0.32), 0.26,
            mat("awn" + (awn_col if i % 2 else "w"), awn_col if i % 2 else "#f2ead6", 0.9),
            scale=(1, 0.25, 0.6), parent=awn)
    AWNINGS.append((awn, cx))
    sign_board(0, -0.72, 2.42, sign, w=2.7, h=0.58, board="#3a2c1c", size=0.42, parent=root)
    crate_build(root, (-1.05, -0.05, top), w=0.95, d=0.85, tomatoes=(kind == "tomato"))
    if kind != "tomato":
        produce_pile(-1.05, -0.05, top + 0.52, kind=kind, n=12, r=0.1, seed=seed, parent=root)
    crate_build(root, (0.05, 0.1, top), w=0.95, d=0.85, tomatoes=False)
    produce_pile(0.05, 0.1, top + 0.52, kind="greens" if kind == "tomato" else "orange", n=12, r=0.1, seed=seed + 2, parent=root)
    crate_build(root, (1.12, -0.05, top), w=0.95, d=0.85, tomatoes=False)
    produce_pile(1.12, -0.05, top + 0.52, kind="apple" if kind == "tomato" else "lemon", n=12, r=0.1, seed=seed + 4, parent=root)
    # hanging scale + baskets + sacks
    cyl("scale_pole", (1.55, -0.55, 1.85), 0.03, 1.1, BRASS, rot=(0, 0, 0), parent=root)
    box("scale_beam", (1.55, -0.55, 2.38), (0.85, 0.04, 0.04), BRASS, parent=root)
    for sx in (-0.38, 0.38):
        cyl("scale_pan", (1.55 + sx, -0.55, 2.02), 0.19, 0.05, BRASS, rot=(0, 0, 0), parent=root)
        tube("scale_chain", (1.55 + sx, -0.55, 2.38), (1.55 + sx, -0.55, 2.06), 0.012, INK, parent=root)
    tomato_at(root, (1.17, -0.55, 2.13), r=0.09)
    for i in range(3):
        cyl("basket", (-1.3 + i * 0.62, -1.05, 0.24), 0.27, 0.48,
            tmat("basketm", "rough_wood", "#b08a52", contrast=0.7, size=0.45, rough=0.95), rot=(0, 0, 0), parent=root)
        produce_pile(-1.3 + i * 0.62, -1.05, 0.48, kind=["tomato", "apple", "greens"][i], n=7, r=0.085, seed=seed + i, parent=root)
    return root
stall(-3.6, 5.6, "#b03a30", "VEGETABLES", "tomato", seed=11)
stall(3.7, 5.9, "#2e6a4a", "FRUIT", "apple", seed=21)
stall(-8.6, 7.2, "#2e4a7a", "GREENS", "greens", seed=31)
stall(8.8, 7.4, "#c8842a", "ORANGES", "orange", seed=41)
for lx in (-6.2, 6.4):
    try: S.asset("dl_ph_models/street_lamp_01", (MX + lx, 1.4, 0), 0.3, height=3.8)
    except Exception as e: print("lamp skip", e)
    sph("market_lamp", (MX + lx, 1.4, 3.75), 0.17, mat("lampglow", "#ffd9a0", 0.4, emit=1.3))
for i in range(4):
    crate_build(None, (MX - 6.8 + i * 0.2, 2.0 + i * 0.05, i * 0.55), tomatoes=(i % 2 == 0))
flag(MX, 10.5, 0, col="#b03a30", s=1.2, pole_h=5.2)
_prev = snapshot_set("market", _prev)

# ===== KITCHEN x=300: stove, steam, pots, table, shelves, hanging pans
KX = 300
room_shell(KX, "weathered_planks", "#8a6a4a", "#e2d2b2", set_name="kitchen")
box("kitchen_tiles", (KX, 9.58, 1.7), (13, 0.08, 2.2), tmat("ktiles", "white_plaster_rough_01", "#b8c8bc", contrast=0.5, size=0.8, rough=0.55))
tall_window(KX, -4.6, 9.6, 3.4, glow=WARMWIN); tall_window(KX, 5.2, 9.6, 3.4, glow=DAYWIN)
sign_board(KX + 0.4, 9.55, 5.25, "DINNER", w=2.8, h=0.66, board="#5e3a24", size=0.46)
# stove with pots + steam (MG left)
box("stove", (KX - 4.3, 7.6, 0.62), (2.5, 1.5, 1.24), mat("stoveiron", "#2c2c30", 0.45, metal=0.45))
box("stove_top", (KX - 4.3, 7.6, 1.28), (2.6, 1.6, 0.09), mat("stovetop", "#1e1e22", 0.4, metal=0.5))
for dx in (-0.6, 0.6):
    cyl("burner", (KX - 4.3 + dx, 7.6, 1.35), 0.34, 0.05, mat("burner", "#3a3a40", 0.5, metal=0.5), rot=(0, 0, 0))
    sph("flame", (KX - 4.3 + dx, 7.6, 1.4), 0.2, mat("flame", "#e8842a", 0.4, emit=1.8), scale=(1, 1, 0.35))
for i, (dx, r, fill) in enumerate(((-0.6, 0.42, "#c84a2a"), (0.62, 0.34, "#e8b84a"))):
    cyl("pot", (KX - 4.3 + dx, 7.6, 1.62), r, 0.52, STEEL, rot=(0, 0, 0))
    cyl("pot_fill", (KX - 4.3 + dx, 7.6, 1.89), r * 0.92, 0.04, mat("potfill" + fill, fill, 0.3, emit=0.15), rot=(0, 0, 0))
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.11, minor_radius=0.025,
                                         location=(KX - 4.3 + dx + sx * (r + 0.06), 7.6, 1.72), rotation=(0, math.pi / 2, 0))
        o = bpy.context.active_object; o.name = "pot_handle"; o.data.materials.append(STEEL)
    steam_at(KX - 4.3 + dx, 7.45, 2.05, n=5, scale=1.15)
cyl("stovepipe", (KX - 5.2, 8.2, 3.4), 0.17, 4.2, mat("stoveiron", "#2c2c30", 0.45, metal=0.45), rot=(0, 0, 0))
box("oven_door", (KX - 4.3, 6.82, 0.62), (1.5, 0.07, 0.85), mat("ovendoor", "#3a3a40", 0.4, metal=0.5))
sph("oven_glow", (KX - 4.3, 6.76, 0.62), 0.3, mat("fireglow", "#ff9a40", 0.4, emit=1.9), scale=(1.6, 0.25, 0.8))
# counter + shelves jars + hanging pans (BG right)
top = table(KX + 3.6, 7.9, 0, 4.6, 1.25, h=1.0, col="#7a5a3e")
for i in range(6):
    cyl("jar", (KX + 1.8 + i * 0.68, 8.25, top + 0.24), 0.17, 0.48,
        mat("jar" + str(i), ["#d8b84a", "#b03a30", "#5a8a4a", "#e8e2d2", "#c8842a", "#7a4a6a"][i], 0.35), rot=(0, 0, 0))
    cyl("jar_lid", (KX + 1.8 + i * 0.68, 8.25, top + 0.51), 0.18, 0.06, bench_m, rot=(0, 0, 0))
crate_build(None, (KX + 5.6, 6.9, 0), tomatoes=True)
crate_build(None, (KX + 5.6, 6.9, 0.55), tomatoes=True)
HANGPANS = []
box("pan_rail", (KX + 0.6, 9.35, 3.85), (4.6, 0.07, 0.07), STEEL)
for i in range(5):
    px = KX - 1.1 + i * 0.85
    pan = empty("hangpan", (px, 9.3, 3.85))
    cyl("pan_hook", (0, 0, -0.18), 0.018, 0.36, STEEL, rot=(0, 0, 0), parent=pan)
    cyl("pan_body", (0, 0, -0.62), 0.3 - (i % 2) * 0.05, 0.07, mat("paniron", "#3a3a40", 0.35, metal=0.65), parent=pan)
    box("pan_handle", (0, 0, -0.28), (0.07, 0.04, 0.3), mat("paniron", "#3a3a40", 0.35, metal=0.65), parent=pan)
    HANGPANS.append((pan, i))
for sh in range(2):
    box("kitchen_shelf", (KX - 0.6, 9.35, 2.5 + sh * 0.75), (3.8, 0.4, 0.07), bench_m)
    for i in range(6):
        cyl("plate", (KX - 2.1 + i * 0.6, 9.3, 2.72 + sh * 0.75), 0.21, 0.035,
            mat("platew", "#f0ead8", 0.35), rot=(math.radians(78), 0, 0))
# dining table centre (hero surface) + cloth + chairs + sideboard
box("cloth", (KX, 3.9, 0.99), (3.7, 1.9, 0.07), tmat("cloth", "white_plaster_rough_01", "#e8e0cc", contrast=0.45, size=0.9, rough=0.9))
for i in range(6):
    box("cloth_stripe", (KX - 1.55 + i * 0.62, 3.9, 1.035), (0.3, 1.9, 0.012), mat("clothred", "#b03a30", 0.9))
table(KX, 3.9, 0, 3.5, 1.7, h=0.95)
chair(KX - 1.2, 2.75, 0, rot_z=0.15); chair(KX + 1.25, 2.75, 0, rot_z=-0.1)
chair(KX - 0.2, 5.15, 0, rot_z=math.pi)
bowl_build(None, (KX - 1.25, 4.25, 1.03), r=0.3, fill_kind="salad")
bowl_build(None, (KX + 1.3, 4.2, 1.03), r=0.27, fill="#d86a2a", fill_kind="soup")
steam_at(KX + 1.3, 4.2, 1.35, n=4, scale=0.85)
tomato_at(None, (KX + 0.75, 3.55, 1.14), r=0.11)
tomato_at(None, (KX - 0.7, 3.5, 1.14), r=0.1)
try: S.asset("Lantern_01", (KX - 6.2, 5.2, 0), 0.4, height=0.55)
except Exception as e: print("lantern skip", e)
point((KX, 3.4, 3.5), 125, "#ffd8a0", 0.6, "kitchen_pt", "kitchen")
point((KX - 4.2, 6.2, 2.6), 65, "#ffb060", 0.4, "kitchen_pt2", "kitchen")
dust(KX, 5.0, 2.6)
_prev = snapshot_set("kitchen", _prev)

# ===== GARDEN x=360: vine trellis, soil rows, fence, house, watering can
GX = 360
gm = S.ground_mat("gardeng", [("sparse_grass", "#6a8a44", 3.2, 0.65), ("dirt_floor", "#6a5138", 2.2, 0.75),
                              ("park_dirt", "#7d6a4a", 2.6, 0.6)], haze_col="#cfd8e2", haze_d=(60, 500, 0.8))
S.ground("garden_ground", (75, 60), (44, 30), lambda x, y: 0.0, gm,
         {"g1": lambda x, y: 0.65, "g2": lambda x, y: 0.3}, center=(GX, 10))
box("garden_path", (GX, 2.6, 0.03), (2.2, 10.5, 0.06), tmat("path", "gravel_road", "#b0a28c", contrast=0.65, size=1.4, rough=0.95))
for row in range(3):
    ry = 5.2 + row * 2.1
    box("soil_row", (GX, ry, 0.16), (13.5, 1.25, 0.34), tmat("soil", "dirt_floor", "#4e3826", contrast=0.85, size=1.2, rough=0.98, bump=0.4))
    for i in range(7):
        px = GX - 5.4 + i * 1.8
        vine = empty("vine", (px, ry, 0.3))
        cyl("vine_pole", (0, 0, 1.15), 0.045, 2.3, tmat("polew", "rough_wood", "#7d6242", size=0.7), rot=(0, 0, 0), parent=vine)
        tube("vine_stem", (0, 0, 0.1), (0.22, 0.05, 1.5), 0.03, LEAF, parent=vine)
        tube("vine_stem2", (0.22, 0.05, 1.5), (-0.15, -0.05, 2.25), 0.025, LEAF, parent=vine)
        for j in range(7):
            a_ = j * 0.95 + row
            sph("vine_leaf", (math.cos(a_) * 0.42, math.sin(a_) * 0.3, 0.75 + j * 0.24), 0.3,
                LEAF if j % 2 else LEAF_L, scale=(1.3, 0.75, 0.55), parent=vine)
        for j in range(4):
            a_ = j * 1.7 + i
            tomato_at(vine, (math.cos(a_) * 0.48, -0.32, 0.95 + j * 0.36), r=0.115, seed=j)
        ANIM["vines"].append((vine, px + row * 3))
    tube("trellis_wire", (GX - 6.2, ry, 2.35), (GX + 6.2, ry, 2.35), 0.015, INK)
    tube("trellis_wire2", (GX - 6.2, ry, 1.55), (GX + 6.2, ry, 1.55), 0.015, INK)
# fence + house BG + sunflowers + can + crate FG
for i in range(22):
    box("picket", (GX - 10.5 + i * 1.0, 12.6, 0.62), (0.16, 0.06, 1.25),
        tmat("picketw", "weathered_planks", "#e2d8c2", size=0.7), rot=(0, 0, (i % 3 - 1) * 0.02))
box("fence_rail", (GX, 12.66, 0.85), (22, 0.06, 0.12), tmat("picketw", "weathered_planks", "#e2d8c2", size=0.7))
box("house", (GX - 8.5, 16.5, 2.2), (6.5, 3.0, 4.4), tmat("housew", "weathered_plank_siding", "#c8b294", contrast=0.7, size=1.5))
box("house_roof", (GX - 8.5, 16.5, 4.75), (7.2, 3.8, 0.3), mat("roofred", "#7a3a2e", 0.85), rot=(math.radians(10), 0, 0))
tall_window(GX, -9.6, 14.96, 2.6, w=1.2, h=1.9, glow=WARMWIN)
box("house_door", (GX - 7.2, 14.96, 1.15), (1.05, 0.12, 2.3), bench_m)
for i in range(6):
    px = GX + 7.6 + (i % 3) * 0.85; py = 8.6 + (i // 3) * 1.6
    tube("sun_stem", (px, py, 0), (px + 0.1, py, 2.1), 0.035, LEAF)
    cyl("sun_head", (px + 0.1, py - 0.08, 2.3), 0.34, 0.09, mat("sunpetal", "#e8b81e", 0.7))
    cyl("sun_centre", (px + 0.1, py - 0.14, 2.3), 0.2, 0.09, mat("suncentre", "#5e4020", 0.85))
try: S.asset("dl_ph_models/watering_can_metal_01", (GX + 2.6, 2.9, 0), 0.6, height=0.55)
except Exception as e: print("can skip", e)
crate_build(None, (GX - 3.1, 2.4, 0), tomatoes=True)
crate_build(None, (GX + 4.4, 3.4, 0), tomatoes=False)
flag(GX + 6.8, 11.8, 0, col="#3a7a4a", s=1.0, pole_h=4.0)
_prev = snapshot_set("garden", _prev)

# ===== OFFICE x=420: customs counter, TAX sign, safe, ledgers, clock
OX = 420
room_shell(OX, "weathered_planks", "#8a6a4a", "#d8c8a8", set_name="office")
tall_window(OX, -5.2, 9.6, 3.3, glow=DAYWIN)
for i in range(7):  # blinds
    box("blind", (OX - 5.2, 9.5, 4.65 - i * 0.34), (1.8, 0.04, 0.2), mat("blindm", "#e8e0cc", 0.9), rot=(math.radians(24), 0, 0))
sign_board(OX + 0.6, 9.55, 5.0, "CUSTOMS  TAX 10%", w=5.4, h=0.85, board="#24344a", size=0.52)
sign_board(OX + 4.9, 9.55, 3.7, "VEGETABLES", w=3.0, h=0.62, board="#5e3a24", size=0.44)
# long counter with grille, ledgers, coin trays, stamp pad, bell
box("counter", (OX, 6.1, 0.62), (8.6, 1.15, 1.24), bench_m, bevel=0.03)
box("counter_top", (OX, 6.1, 1.29), (8.9, 1.4, 0.1), tmat("countertop", "lacquered_cherry_wood", "#8a5c36", size=1.0, rough=0.5))
for i in range(9):
    box("counter_panel", (OX - 3.6 + i * 0.9, 5.5, 0.62), (0.68, 0.05, 0.95),
        tmat("benchpanel", "lacquered_cherry_wood", "#6e452a", size=0.7))
for i in range(15):
    cyl("grille_bar", (OX - 3.5 + i * 0.5, 6.62, 1.95), 0.022, 1.25, BRASS, rot=(0, 0, 0))
box("grille_top", (OX, 6.62, 2.6), (7.6, 0.07, 0.09), BRASS)
for bx in (-2.9, 2.9):
    book_row(OX + bx, 6.35, 1.34, 5, seed=int(bx * 10) + 60)
    paper_stack(OX + bx * 0.55, 5.85, 1.34, n=7, s=0.48, seed=int(bx * 10) + 70)
    cyl("coin_tray", (OX + bx * 0.28, 6.3, 1.38), 0.3, 0.05, BRASS, rot=(0, 0, 0))
    for j in range(7):
        cyl("tray_coin", (OX + bx * 0.28 - 0.14 + (j % 3) * 0.14, 6.22 + (j // 3) * 0.14, 1.43),
            0.06, 0.018, GOLDM, rot=(0, 0, 0))
sph("desk_bell", (OX + 1.5, 5.8, 1.42), 0.11, BRASS, scale=(1, 1, 0.75))
box("stamp_pad", (OX - 1.4, 5.85, 1.37), (0.55, 0.4, 0.06), mat("padred", "#7a2430", 0.85))
# safe, shelves, clock pendulum, queue rope, crates FG
box("safe", (OX - 6.3, 8.3, 0.85), (1.5, 1.1, 1.7), mat("safem", "#2e343c", 0.4, metal=0.6), bevel=0.05)
cyl("safe_dial", (OX - 6.3, 7.72, 1.05), 0.24, 0.08, BRASS)
box("safe_handle", (OX - 5.85, 7.7, 0.7), (0.3, 0.06, 0.07), STEEL)
for sh in range(4):
    box("office_shelf", (OX + 6.7, 8.2, 0.95 + sh * 0.85), (0.55, 3.4, 0.07), bench_m)
    for i in range(8):
        hh = 0.52 + (i % 3) * 0.09
        box("ledger_shelf", (OX + 6.7, 6.85 + i * 0.38, 0.99 + sh * 0.85 + hh / 2), (0.36, 0.3, hh),
            mat("bk" + BOOK_COLS[(i + sh) % 7], BOOK_COLS[(i + sh) % 7], 0.85))
cyl("clock", (OX - 2.6, 9.58, 4.15), 0.48, 0.08, PAPER)
cyl("clock_rim", (OX - 2.6, 9.62, 4.15), 0.54, 0.06, bench_m)
box("clock_hand", (OX - 2.6, 9.52, 4.32), (0.05, 0.03, 0.36), INK)
box("clock_hand2", (OX - 2.44, 9.52, 4.15), (0.3, 0.03, 0.05), INK)
PENDULUM = box("pendulum", (OX - 2.6, 9.55, 3.35), (0.05, 0.04, 0.75), BRASS)
sph("pendulum_bob", (OX - 2.6, 9.55, 2.95), 0.11, BRASS)
for qx in (-3.2, 3.2):
    cyl("queue_post", (OX + qx, 3.1, 0.55), 0.045, 1.1, BRASS, rot=(0, 0, 0))
    sph("queue_ball", (OX + qx, 3.1, 1.14), 0.08, BRASS)
tube("queue_rope", (OX - 3.2, 3.1, 1.05), (OX, 3.1, 0.82), 0.035, mat("rope_red", "#8a2432", 0.9))
tube("queue_rope2", (OX, 3.1, 0.82), (OX + 3.2, 3.1, 1.05), 0.035, mat("rope_red", "#8a2432", 0.9))
crate_build(None, (OX - 4.6, 3.6, 0), tomatoes=True, label="TAX 10%")
crate_build(None, (OX + 4.7, 3.8, 0), tomatoes=True)
crate_build(None, (OX + 4.7, 3.8, 0.55), tomatoes=False)
chair(OX - 1.8, 7.6, 0, rot_z=math.pi); chair(OX + 1.8, 7.6, 0, rot_z=math.pi)
point((OX, 3.6, 3.5), 125, "#ffd8a0", 0.6, "office_pt", "office")
point((OX - 3.5, 7.0, 2.8), 60, "#ffcf9a", 0.4, "office_pt2", "office")
dust(OX, 5.2, 2.6)
_prev = snapshot_set("office", _prev)
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type == "POINT": o.data.use_shadow = False
print("sets built %.1fs objects=%d" % (time.time() - t0, len(bpy.data.objects)), flush=True)

# ---------------------------------------------------------------- hand props (detailed, readable; paths per shot, hands grab)
PROPS = {}
def prop_root(name):
    r = empty("prop_" + name, (0, 0, -6)); PROPS[name] = r; return r
# hero crate of tomatoes + VEGETABLE label (label scale pops on stamp, shot 31/32)
r = prop_root("crate"); crate_build(r, (0, 0, 0), tomatoes=True)
CRATE_LABEL = empty("crate_label_root", (0, -0.36, 0.3), parent=r)
box("crate_label_board", (0, 0, 0), (0.78, 0.02, 0.3), PAPER, parent=CRATE_LABEL)
_lt = S.text_mesh("VEGETABLE", 0.16, (0, 0, 0), (math.pi / 2, 0, 0), col="#8a2a1e")
_lt.parent = CRATE_LABEL; _lt.location = (0, -0.035, 0)
CRATE_LABEL.scale = (0.001, 0.001, 0.001)
r = prop_root("crate2"); crate_build(r, (0, 0, 0), tomatoes=True, label="FRUIT", label_col="#2e6a3a")
for _i in range(3, 7):
    r = prop_root(f"crate{_i}"); crate_build(r, (0, 0, 0), tomatoes=True, label="TAX 10%")
r = prop_root("tomato"); tomato_at(r, (0, 0, 0), r=0.17)
# cut tomato: two halves, pale flesh, seed pockets, stem (shot 4 insert)
r = prop_root("tomcut")
TOM_HALVES = []
for sx in (-1, 1):
    half = empty("tom_half", (sx * 0.02, 0, 0), parent=r)
    sph("tom_half_body", (0, 0, 0), 0.34, TOM, scale=(0.55, 1, 0.92), parent=half)
    cyl("tom_flesh", (-sx * 0.16, 0, 0), 0.29, 0.035, mat("tomflesh", "#f08a6a", 0.45), rot=(0, math.pi / 2, 0), parent=half)
    cyl("tom_core", (-sx * 0.185, 0, 0), 0.11, 0.03, mat("tomcore", "#f6c8a8", 0.5), rot=(0, math.pi / 2, 0), parent=half)
    for i in range(8):
        a_ = i / 8 * math.pi * 2
        sph("tom_seed", (-sx * 0.2, math.cos(a_) * 0.19, math.sin(a_) * 0.19), 0.045,
            mat("seedm", "#f6e2b0", 0.5), scale=(0.45, 0.75, 1.15), parent=half)
        box("tom_wall", (-sx * 0.185, math.cos(a_ + 0.4) * 0.15, math.sin(a_ + 0.4) * 0.15),
            (0.02, 0.05, 0.16), mat("tomwall", "#e86a52", 0.5), rot=(a_, 0, 0), parent=half)
    TOM_HALVES.append((half, sx))
tomato_at(r, (0, 0, 0.34), r=0.001)  # placeholder keeps stem builder referenced
cyl("tomcut_stem", (0.1, 0, 0.36), 0.035, 0.2, mat("stem", "#4a6a2a", 0.8), rot=(0.3, 0.4, 0), parent=r)
for i in range(5):
    a_ = i / 5 * math.pi * 2
    box("tomcut_leaf", (0.1 + math.cos(a_) * 0.13, math.sin(a_) * 0.13, 0.32), (0.24, 0.09, 0.015),
        LEAF, rot=(0, 0.35, a_), parent=r)
# knife, spoon, ladle
r = prop_root("knife")
box("knife_blade", (0, 0, 0.28), (0.035, 0.11, 0.52), STEEL, parent=r)
box("knife_edge", (0, -0.06, 0.28), (0.02, 0.02, 0.5), mat("edge", "#d8e2ea", 0.15, metal=0.9), parent=r)
cyl("knife_grip", (0, 0, -0.12), 0.045, 0.3, tmat("gripw", "rough_wood", "#5e3a24", size=0.5), rot=(0, 0, 0), parent=r)
r = prop_root("spoon")
cyl("spoon_handle", (0, 0, -0.05), 0.022, 0.52, STEEL, rot=(0, 0, 0), parent=r)
sph("spoon_bowl", (0, 0, 0.3), 0.1, STEEL, scale=(0.85, 0.45, 1.25), parent=r)
sph("spoon_sauce", (0, -0.025, 0.31), 0.075, mat("sauce", "#c84a2a", 0.3), scale=(0.8, 0.4, 1.15), parent=r)
r = prop_root("ladle")
cyl("ladle_handle", (0, 0, 0.1), 0.025, 0.72, STEEL, rot=(0, 0, 0), parent=r)
sph("ladle_cup", (0, 0, -0.32), 0.14, STEEL, scale=(1, 0.8, 0.65), parent=r)
sph("ladle_soup", (0, 0, -0.27), 0.11, mat("soup", "#d86a2a", 0.3), scale=(1, 0.8, 0.4), parent=r)
r = prop_root("salad"); bowl_build(r, (0, 0, 0), r=0.34, fill_kind="salad")
r = prop_root("soup"); bowl_build(r, (0, 0, 0), r=0.3, fill="#d86a2a", fill_kind="soup")
r = prop_root("berries"); bowl_build(r, (0, 0, 0), r=0.3, fill_kind="berries")
r = prop_root("appleplate")
cyl("plate", (0, 0, 0.03), 0.42, 0.045, mat("platew", "#f0ead8", 0.35), rot=(0, 0, 0), parent=r)
cyl("plate_rim", (0, 0, 0.06), 0.44, 0.025, mat("bowlrim", "#b03a30", 0.4), rot=(0, 0, 0), parent=r)
for i, (dx, dy) in enumerate(((-0.18, 0.05), (0.16, -0.08), (0.02, 0.2))):
    sph("apple", (dx, dy, 0.2), 0.15, mat("apple", "#c82a2a", 0.28), scale=(1, 1, 0.92), parent=r)
    cyl("apple_stem", (dx, dy, 0.36), 0.016, 0.1, mat("stem", "#4a6a2a", 0.8), rot=(0.3, 0, 0), parent=r)
    sph("apple_leaf", (dx + 0.08, dy, 0.38), 0.07, LEAF_L, scale=(1.4, 0.6, 0.3), parent=r)
# coins (counted one by one), coin stack
COINS = []
for i in range(8):
    r = prop_root("coin%d" % i)
    cyl("coin_disc", (0, 0, 0), 0.085, 0.022, GOLDM, rot=(0, 0, 0), parent=r)
    cyl("coin_face", (0, 0, 0.014), 0.062, 0.006, mat("coinface", "#f6dc7a", 0.25, metal=0.85), rot=(0, 0, 0), parent=r)
    COINS.append(r)
# stamp (TAX / VEGETABLE)
r = prop_root("stamp")
box("stamp_base", (0, 0, -0.16), (0.46, 0.32, 0.11), tmat("stampw", "lacquered_cherry_wood", "#5e3a24", size=0.6), parent=r)
box("stamp_rubber", (0, 0, -0.24), (0.42, 0.28, 0.05), mat("rubber", "#7a2430", 0.85), parent=r)
cyl("stamp_grip", (0, 0, 0.04), 0.055, 0.3, tmat("stampw", "lacquered_cherry_wood", "#5e3a24", size=0.6), rot=(0, 0, 0), parent=r)
sph("stamp_knob", (0, 0, 0.23), 0.09, tmat("stampw", "lacquered_cherry_wood", "#5e3a24", size=0.6), parent=r)
# books: law book / dictionary / cookbook with flipping page + readable cover text
def book_prop(name, cover, title, title_col="#f2e4c4"):
    r = prop_root(name)
    box("book_cover", (0, -0.035, 0), (0.72, 0.13, 0.95), mat("cover" + cover, cover, 0.75), bevel=0.02, parent=r)
    box("book_pages", (0.03, 0.045, 0), (0.66, 0.08, 0.88), PAPER, parent=r)
    for i in range(5):
        box("page_line", (0.03, -0.005, -0.3 + i * 0.15), (0.5, 0.008, 0.035), mat("calline", "#8a94a2", 0.9), parent=r)
    box("book_spine_band", (-0.34, 0, 0.28), (0.05, 0.15, 0.09), BRASS, parent=r)
    box("book_spine_band2", (-0.34, 0, -0.28), (0.05, 0.15, 0.09), BRASS, parent=r)
    t = S.text_mesh(title, 0.17, (0, 0, 0), (math.pi / 2, 0, 0), col=title_col)
    t.parent = r; t.location = (0, -0.115, 0.22)
    hinge = empty(name + "_page_hinge", (-0.3, -0.11, 0), parent=r)
    box("flip_page", (0.3, 0, 0), (0.6, 0.012, 0.84), PAPER, parent=hinge)
    for i in range(5):
        box("flip_line", (0.3, -0.012, -0.28 + i * 0.14), (0.44, 0.006, 0.032), mat("calline", "#8a94a2", 0.9), parent=hinge)
    return r, hinge
BOOK_LAW, PAGE_LAW = book_prop("lawbook", "#3a2e4a", "LAW")
BOOK_DICT, PAGE_DICT = book_prop("dictionary", "#6a2e2e", "DICTIONARY")
BOOK_COOK, PAGE_COOK = book_prop("cookbook", "#2e5a3a", "COOKBOOK")
BOOK_DICT2, PAGE_DICT2 = book_prop("dictionary2", "#2e4a6a", "DICTIONARY")
# dictionary definition card (shot 25 insert)
r = prop_root("defcard")
box("def_board", (0, 0, 0), (1.5, 0.05, 1.0), PAPER, parent=r)
box("def_frame", (0, 0.03, 0), (1.62, 0.04, 1.12), bench_m, parent=r)
_dt = S.text_mesh("VEGETABLE", 0.3, (0, 0, 0), (math.pi / 2, 0, 0), col="#8a2a1e")
_dt.parent = r; _dt.location = (0, -0.05, 0.24)
_dt2 = S.text_mesh("ordinary speech", 0.17, (0, 0, 0), (math.pi / 2, 0, 0), col="#3a3440")
_dt2.parent = r; _dt2.location = (0, -0.05, -0.16)
tomato_at(r, (0.55, -0.12, -0.32), r=0.1)
# bill / paper handed to government
r = prop_root("bill")
box("bill_paper", (0, 0, 0), (0.62, 0.02, 0.82), PAPER, parent=r)
_bt = S.text_mesh("BILL", 0.24, (0, 0, 0), (math.pi / 2, 0, 0), col="#8a2a1e")
_bt.parent = r; _bt.location = (0, -0.03, 0.22)
for i in range(4):
    box("bill_line", (0, -0.02, -0.02 - i * 0.13), (0.44, 0.008, 0.04), mat("calline", "#8a94a2", 0.9), parent=r)
cyl("bill_seal", (0.18, -0.03, -0.3), 0.09, 0.02, mat("sealred", "#a82a2a", 0.6), parent=r)
# signs held in hand
def sign_prop(name, text, board, col="#f2e4c4"):
    r = prop_root(name)
    box("held_sign", (0, 0, 0.25), (1.45, 0.06, 0.62), mat("signbd" + board, board, 0.75), parent=r)
    t = S.text_mesh(text, 0.34, (0, 0, 0), (math.pi / 2, 0, 0), col=col)
    t.parent = r; t.location = (0, -0.06, 0.25)
    cyl("sign_stick", (0, 0, -0.35), 0.035, 0.75, tmat("gripw", "rough_wood", "#8a6242", size=0.5), rot=(0, 0, 0), parent=r)
    return r
sign_prop("signV", "VEGETABLE", "#5e3a24")
sign_prop("signF", "FRUIT", "#2e6a3a")
sign_prop("signTAX", "TAX 10%", "#24344a")
# gavel + sound block
r = prop_root("gavel")
cyl("gavel_head", (0, 0, 0.34), 0.11, 0.42, tmat("gavelw", "lacquered_cherry_wood", "#6e452a", size=0.5),
    rot=(0, 0, math.pi / 2), parent=r)
for sx in (-0.2, 0.2):
    cyl("gavel_cap", (sx, 0, 0.34), 0.125, 0.05, BRASS, rot=(0, 0, math.pi / 2), parent=r)
cyl("gavel_handle", (0, 0, 0.02), 0.04, 0.62, tmat("gavelw", "lacquered_cherry_wood", "#6e452a", size=0.5), rot=(0, 0, 0), parent=r)
r = prop_root("gavelblock")
cyl("block_disc", (0, 0, 0.05), 0.26, 0.1, tmat("gavelw", "lacquered_cherry_wood", "#6e452a", size=0.5), rot=(0, 0, 0), parent=r)
cyl("block_top", (0, 0, 0.12), 0.19, 0.05, BRASS, rot=(0, 0, 0), parent=r)
# easel boards DINNER / DESSERT (shot 22 argue)
def easel_prop(name, text, kind):
    r = prop_root(name)
    for sx in (-0.45, 0.45):
        tube("easel_leg", (sx, 0, 0), (sx * 0.7, 0.15, 1.9), 0.035, bench_m, parent=r)
    box("easel_board", (0, 0, 1.45), (1.25, 0.06, 1.05), PAPER, parent=r)
    t = S.text_mesh(text, 0.3, (0, 0, 0), (math.pi / 2, 0, 0), col="#3a2c1c")
    t.parent = r; t.location = (0, -0.06, 1.72)
    if kind == "dinner":
        bowl_build(r, (-0.3, -0.14, 1.12), r=0.2, fill_kind="salad")
        tomato_at(r, (0.35, -0.14, 1.28), r=0.11)
    else:
        sph("easel_apple", (-0.3, -0.14, 1.28), 0.14, mat("apple", "#c82a2a", 0.28), parent=r)
        bowl_build(r, (0.32, -0.14, 1.1), r=0.19, fill_kind="berries")
    return r
easel_prop("easelDinner", "DINNER", "dinner")
easel_prop("easelDessert", "DESSERT", "dessert")
print("props built %.1fs objects=%d" % (time.time() - t0, len(bpy.data.objects)), flush=True)

# ---------------------------------------------------------------- cast: kit toonrig, pose-to-pose
CAST = {  # name: (role, height m, seed) distinct blink/sway seeds, never in sync
    "seller": ("seller", 1.82, 71), "cook": ("cook", 1.72, 72),
    "shopper0": ("shopper0", 1.7, 73), "shopper1": ("shopper1", 1.8, 74),
    "lawyer0": ("lawyer0", 1.84, 75), "lawyer1": ("lawyer1", 1.88, 76),
    "officer0": ("officer0", 1.8, 77), "officer1": ("officer1", 1.84, 78),
    "sci0": ("sci0", 1.86, 79), "sci1": ("sci1", 1.78, 80),
}
for _i in range(9):
    CAST["judge%d" % _i] = ("judge%d" % _i, 1.74 + 0.025 * (_i % 5), 90 + _i)
_DUR = [49, 43, 35, 35, 35, 37, 39, 39, 53, 49, 57, 57, 51, 53, 43, 41,
        57, 55, 43, 43, 39, 43, 51, 51, 53, 51, 55, 49, 39, 39, 35, 50]
assert sum(_DUR) == TOTAL, sum(_DUR)
_SHOTDEF = [  # name, set, light  (literal narration beat per parent shot list)
    ("01_crate_doors", "court", "court"), ("02_bench_reveal", "court", "court"),
    ("03_taste_spoon", "kitchen", "kitchen"), ("04_seeds_insert", "kitchen", "kitchen"),
    ("05_salad_push", "court", "court"), ("06_coins_count", "office", "office"),
    ("07_tax_stamp", "office", "office"), ("08_law_book", "office", "office"),
    ("09_port_ship", "port", "port"), ("10_veg_tax10", "port", "port"),
    ("11_fruit_free", "port", "port"), ("12_scientists", "lab", "lab"),
    ("13_refuse_coin", "office", "office"), ("14_bill_gov", "office", "office"),
    ("15_customs_laugh", "office", "office"), ("16_veg_sign", "office", "office"),
    ("17_stairs_years", "stairs", "bright"), ("18_nine_judges", "court", "court"),
    ("19_lawyers_dict", "court", "court"), ("20_cookbooks", "court", "court"),
    ("21_vine_garden", "garden", "bright"), ("22_argue_dinner", "court", "court"),
    ("23_dessert_reject", "kitchen", "kitchen"), ("24_soup_salad_sauce", "kitchen", "kitchen"),
    ("25_dictionary", "court", "court"), ("26_market", "market", "bright"),
    ("27_gavel_unanimous", "court", "court"), ("28_pay_crates", "port", "port"),
    ("29_fruit_sign", "lab", "lab"), ("30_cooks_ignore", "kitchen", "kitchen"),
    ("31_stamp_vegetable", "office", "office"), ("32_payoff_shrug", "court", "court"),
]
SHOTS = []
_f = 0
for (_nm, _set, _li), _d in zip(_SHOTDEF, _DUR):
    SHOTS.append((_f, _f + _d - 1, _nm, _set, _li)); _f += _d
def shot_of(f):
    f = clamp(int(f), 0, TOTAL - 1)
    for i, s in enumerate(SHOTS):
        if s[0] <= f <= s[1]: return i, f - s[0], s[1] - s[0] + 1
    return len(SHOTS) - 1, f - SHOTS[-1][0], SHOTS[-1][1] - SHOTS[-1][0] + 1
def DUR(i): return SHOTS[i][1] - SHOTS[i][0] + 1

ROOT_SEG, GRAB_SEG, PLANT_SEG, VISIBLE, HAT_OFF = {}, {}, {}, {}, set()
def _seg_fn(v):
    if callable(v): return v
    vv = Vector(v); return lambda lf, f: vv.copy()
def stage(shot, name, root, poses, grabL=None, grabR=None, plantL=None, plantR=None, hat=True):
    if name not in VISIBLE.setdefault(shot, []): VISIBLE[shot].append(name)
    if root is not None: ROOT_SEG[(name, shot)] = _seg_fn(root)
    if grabL: GRAB_SEG[(name, "L", shot)] = _seg_fn(grabL)
    if grabR: GRAB_SEG[(name, "R", shot)] = _seg_fn(grabR)
    if plantL: PLANT_SEG[(name, "L", shot)] = _seg_fn(plantL)
    if plantR: PLANT_SEG[(name, "R", shot)] = _seg_fn(plantR)
    if not hat: HAT_OFF.add((name, shot))
    start, end = SHOTS[shot][0], SHOTS[shot][1]
    keys = sorted(poses, key=lambda x: x[0])
    if keys[0][0] > 0: keys = [(0, keys[0][1])] + keys
    if keys[-1][0] < end - start: keys = keys + [(end - start, keys[-1][1])]
    for lf, pose in keys:
        TOONS[name].key(start + lf, **pose)

# pose library (rig plane head-units: feet 0, hips ~2.25, shoulders ~3.8, head ~4.95)
BASE = dict(lean=0, squash=1.0, hop=0, dx=0, turn=0, tilt=0, hdx=0, hdy=0, hsq=1.0,
            hat_lift=0, hat_tilt=0, gL=0, gR=0, eL=1, eR=1, fL=0, fR=0, pL=0, pR=0, kL=1, kR=1, dir=1,
            eo=0.68, ew=0.0, arc=0.0, look=0.0, brow=0.0, brow_lift=0.0, mo_open=0.02, mo_smile=0.12,
            mo_wide=0.9, mo_asym=0.25, mo_teeth=0.0, red=0.0, sweat=0.0, vein=0.0,
            aLx=-0.95, aLy=2.45, aRx=1.05, aRy=2.45, lLx=-0.34, lLy=0.02, lRx=0.44, lRy=0.02)
def P(*dicts, **over):
    d = dict(BASE)
    for x in dicts: d.update(x)
    d.update(over); return d
DEADPAN = dict(eo=0.62, ew=0.0, arc=0.0, brow=0.02, mo_open=0.02, mo_smile=0.08, mo_teeth=0.0)
SMIRK = dict(eo=0.58, ew=0.05, brow=-0.03, mo_open=0.03, mo_smile=0.42, mo_asym=0.55)
PROUD = dict(eo=0.52, ew=0.0, brow=-0.02, mo_open=0.03, mo_smile=0.34, mo_teeth=0.0)
SAD = dict(eo=0.72, ew=0.25, brow=0.14, brow_lift=0.05, mo_open=0.03, mo_smile=-0.35)
SHOCK = dict(eo=1.0, ew=0.85, brow=0.12, brow_lift=0.1, mo_open=0.55, mo_smile=0.05, mo_wide=0.7)
LAUGH = dict(eo=0.05, arc=0.95, brow=0.05, mo_open=0.72, mo_smile=0.95, mo_teeth=0.85, mo_wide=1.15, red=0.3)
STRAIN = dict(eo=0.5, ew=0.0, brow=-0.16, mo_open=0.18, mo_smile=-0.2, mo_teeth=0.6, red=0.22)
GRIN = dict(eo=0.42, arc=0.4, brow=0.02, mo_open=0.07, mo_smile=0.5, mo_teeth=0.1)
THINK = dict(eo=0.66, ew=0.1, brow=-0.06, mo_open=0.02, mo_smile=0.18)
SERIOUS = dict(eo=0.55, ew=0.0, brow=-0.1, mo_open=0.02, mo_smile=-0.08)
STAND = P(DEADPAN)
SEAT = dict(lLx=-0.44, lLy=0.88, lRx=0.52, lRy=0.88)
SEAT_DEAD = P(DEADPAN, **SEAT, squash=0.97, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)
CARRY = dict(gL=1, gR=1, fL=1, fR=1)
POINT_R = P(DEADPAN, lean=6, aRx=1.95, aRy=3.75, fR=1, look=0.5)
POINT_L = P(DEADPAN, lean=-6, aLx=-1.9, aLy=3.75, fL=1, look=-0.5)
FOLD = P(DEADPAN, aLx=-0.02, aLy=3.05, aRx=0.28, aRy=2.9, fL=1, fR=1)
SHRUG_P = P(DEADPAN, aLx=-1.3, aLy=3.4, aRx=1.4, aRy=3.4, tilt=9, squash=0.96, fL=1, fR=1)
HOLD_BOOK = dict(gL=1, gR=1, fL=1, fR=1)

TOONS = {}
def _root_dispatch(name):
    def fn(f):
        si, lf, _ = shot_of(f)
        seg_ = ROOT_SEG.get((name, si))
        return seg_(lf, f) if seg_ else Vector((0, 0, -10))
    return fn
def _grab_dispatch(name, side):
    def fn(f):
        si, lf, _ = shot_of(f)
        seg_ = GRAB_SEG.get((name, side, si))
        if seg_: return seg_(lf, f)
        return _root_dispatch(name)(f) + Vector((0, 0, 1.1))
    return fn
def _plant_dispatch(name, side):
    def fn(f):
        si, lf, _ = shot_of(f)
        seg_ = PLANT_SEG.get((name, side, si))
        if seg_: return seg_(lf, f)
        return _root_dispatch(name)(f)
    return fn
for _name, (_role, _h, _seed) in CAST.items():
    _t = TR.Toon(_name, _role, _h, KEY, cam, seed=_seed, root=_root_dispatch(_name))
    _t.cuts = set(s[0] for s in SHOTS)
    _t.grab["L"] = _grab_dispatch(_name, "L"); _t.grab["R"] = _grab_dispatch(_name, "R")
    _t.plant["L"] = _plant_dispatch(_name, "L"); _t.plant["R"] = _plant_dispatch(_name, "R")
    TOONS[_name] = _t

# planted walk (kit pattern from v2; feet plant, no skating - animation.md)
def make_steps(root_fn, f_a, f_b, period=12, swing=7, lead=0.3, side=0.09, phase=0.0, arc=0.16):
    def fwd(f):
        d = root_fn(f + 0.5) - root_fn(f - 0.5); d.z = 0
        return d.normalized() if d.length > 1e-5 else Vector((1, 0, 0))
    ev = {"L": [], "R": []}; k = 0
    while True:
        for s_, off in (("L", 0.0), ("R", period / 2)):
            fl = f_a + phase + k * period + off; fd = fl + swing
            r_ = root_fn(fd); F_ = fwd(fd); Sd = Vector((F_.y, -F_.x, 0)) * (side if s_ == "L" else -side)
            p = r_ + F_ * lead + Sd; p.z = root_fn(fd).z
            ev[s_].append((fl, fd, p, arc))
        k += 1
        if f_a + phase + k * period > f_b + period: break
    return ev
def plant_fn(ev, start):
    def fn(f):
        cur = start.copy()
        for (fl, fd, tgt, arc) in ev:
            if f < fl: return cur.copy()
            if f < fd:
                t = (f - fl) / (fd - fl); e = t * t * (3 - 2 * t)
                p = cur.lerp(tgt, e); p.z += arc * math.sin(math.pi * t); return p
            cur = tgt
        return cur.copy()
    return fn
def walk_stage(shot, name, p0, p1, lf0, lf1, poses, period=11, dir_=1, grabL=None, grabR=None,
               hat=True, arm_pose=None, root_fn_extra=None):
    p0, p1 = Vector(p0), Vector(p1)
    def root_fn(lf, f):
        u = smoother((lf - lf0) / max(1, lf1 - lf0)) if lf > lf0 else 0.0
        v = p0.lerp(p1, u)
        if root_fn_extra: v = root_fn_extra(v, lf)
        return v
    steps = make_steps(lambda lf: root_fn(lf, 0), lf0, lf1, period=period)
    startL = p0 + Vector((-0.1 * dir_, 0.09, 0)); startR = p0 + Vector((0.1 * dir_, -0.09, 0))
    pl = plant_fn(steps["L"], startL); pr = plant_fn(steps["R"], startR)
    keys = {}
    for lf in range(int(lf0), int(lf1) + 1, 5):
        ph = (lf - lf0) / period * math.pi
        swing = 0.42 * math.sin(ph)
        base = dict(turn=0.82, dir=dir_, lean=9 * dir_, pL=1, pR=1, squash=1.0 + 0.02 * abs(math.sin(ph)),
                    hop=0.035 * abs(math.sin(ph)), aLx=-0.55 - swing * dir_, aLy=2.6,
                    aRx=0.65 + swing * dir_, aRy=2.6)
        if arm_pose: base.update(arm_pose)
        keys[lf] = P(DEADPAN, **base)
    for lf, pose in poses: keys[lf] = pose
    stage(shot, name, root_fn, sorted(keys.items()), grabL=grabL, grabR=grabR,
          plantL=lambda lf, f: pl(lf), plantR=lambda lf, f: pr(lf), hat=hat)
    return root_fn

# ---- acting helpers: anticipation -> action -> overshoot -> settle; reactions lag 4-8f
def react(shot, name, root, delay, before, after, look=0.45, seated=False, tilt=8):
    """other-character reaction: hold, anticipation dip, overshoot take, settle (animation.md 1.3-1.5, 2.2)."""
    d = DUR(shot) - 1
    base = dict(SEAT) if seated else {}
    stage(shot, name, root, [
        (0, P(before, **base, look=look * 0.4, tilt=tilt * 0.4)),
        (max(1, delay - 5), P(before, **base, look=look * 0.5, tilt=tilt * 0.5, squash=0.985)),
        (delay, P(before, **base, look=look, tilt=tilt * 0.7, squash=0.955, brow_lift=0.07)),  # anticipation
        (delay + 6, P(after, **base, look=look, tilt=tilt * 1.25, squash=1.035, hop=0.03)),      # overshoot
        (delay + 13, P(after, **base, look=look * 0.9, tilt=tilt, squash=0.99)),
        (d, P(after, **base, look=look * 0.75, tilt=tilt * 0.8, squash=1.0))])
def idle_keys(shot, expr, look=0.3, tilt=5, seated=False, phase=0):
    """secondary motion: look/tilt/squash drift keys so nobody freezes (animation.md 1.10)."""
    d = DUR(shot) - 1; base = dict(SEAT) if seated else {}
    ks = []
    for lf in range(0, d + 1, 11):
        s = math.sin((lf + phase * 7) / 13.0)
        ks.append((lf, P(expr, **base, look=look + 0.16 * s, tilt=tilt + 3.2 * s,
                         squash=(0.975 if seated else 1.0) + 0.012 * math.cos((lf + phase * 5) / 11.0),
                         brow_lift=0.02 + 0.02 * s)))
    if ks[-1][0] < d: ks.append((d, ks[-1][1]))
    return ks
def judge_root(i): return Vector((-3.2 + i * 0.8, 7.62, 0.58))
def judges_row(shot, before, after, delay0=16, skip=(), look=-0.35):
    for i in range(9):
        if i in skip: continue
        react(shot, "judge%d" % i, judge_root(i), delay0 + (i % 4) * 2 + (2 if i > 4 else 0),
              before, after, look=look + (i - 4) * 0.05, seated=True, tilt=(6 if i % 2 else -6))
# prop show registry: SHOW[shot] = [(prop_name, fn(lf)->(loc,rot,scale))]
SHOW = {}
def show(shot, prop, fn): SHOW.setdefault(shot, []).append((prop, fn))
def at(loc, rot=(0, 0, 0), scale=1.0):
    v = Vector(loc)
    return lambda lf: (v.copy(), rot, scale)
def grab_at(fn, off):
    o = Vector(off)
    return lambda lf, f: fn(lf)[0] + o
CAM_KEYS = {}
def cam_keys(shot, keys): CAM_KEYS[shot] = EaseCam(keys)
def cam_move(shot, loc0, look0, loc1, look1, lens0=31, lens1=33, land=None):
    """camera.md rule 1-2: move, land before key word, hold (repeated key)."""
    d = DUR(shot) - 1; land = land if land is not None else max(8, int(d * 0.42))
    cam_keys(shot, [(0, loc0, look0, lens0), (land, loc1, look1, lens1), (d, loc1, look1, lens1)])

# ---------------------------------------------------------------- staging shots 1-16
# Shot 01 crate carry through courtroom doors (doors swing in pose_frame), judges turn
def seller1_pos(lf):
    u = smoother(clamp(lf / 44, 0, 1))
    p = Vector((-5.9, 8.55, 0)).lerp(Vector((-1.15, 4.2, 0)), u)
    p.x -= 0.55 * math.sin(math.pi * u); p.y -= 1.85 * math.sin(math.pi * u)
    return p
def crate1(lf):
    u = smoother(clamp(lf / 44, 0, 1))
    p = seller1_pos(lf)
    return (p + Vector((0.35, -0.62, 0.78 + 0.035 * math.sin(lf / 3.4))), (0.03 * math.sin(lf / 3.4), 0, -0.5 + 0.5 * u), 1.0)
show(0, "crate", crate1)
walk_stage(0, "seller", (-5.9, 8.55, 0), (-1.15, 4.2, 0), 2, 46,
           [(0, P(DEADPAN, **CARRY, turn=0.5, dir=1, look=0.4)),
            (10, P(DEADPAN, **CARRY, turn=0.82, dir=1, lean=11, squash=0.96, look=0.5)),   # anticipation dip under load
            (30, P(SERIOUS, **CARRY, turn=0.7, dir=1, lean=8, look=0.55, brow_lift=0.05)),
            (44, P(DEADPAN, **CARRY, turn=0.35, dir=1, lean=5, squash=0.97, look=0.35)),
            (48, P(DEADPAN, **CARRY, turn=0.2, dir=1, lean=4, look=0.3))],
           period=11, dir_=1, arm_pose=dict(gL=1, gR=1, fL=1, fR=1),
           root_fn_extra=lambda v, lf: seller1_pos(lf),
           grabL=grab_at(crate1, (-0.48, -0.1, 0.38)), grabR=grab_at(crate1, (0.48, -0.1, 0.38)))
judges_row(0, DEADPAN, THINK, delay0=24, look=-0.55)
react(0, "lawyer0", Vector((-4.5, 4.3, 0)), 28, DEADPAN, SMIRK, look=-0.5)
react(0, "lawyer1", Vector((3.7, 4.1, 0)), 32, DEADPAN, THINK, look=-0.45)
cam_move(0, (0.6, -2.8, 2.2), (-3.4, 6.6, 1.55), (-0.1, -1.7, 2.0), (-2.2, 5.7, 1.4), 31, 34, land=30)

# Shot 02 bench reveal: crate set down on counsel table, pull back to nine judges
def crate2(lf):
    u = overshoot(lf, 8, 22, 0.04)
    p = Vector((-1.35, 4.55, 0.82)).lerp(Vector((-1.85, 4.62, 0.98)), u)
    p.z += 0.16 * math.sin(math.pi * clamp((lf - 8) / 14, 0, 1)) if 8 <= lf <= 22 else 0
    return (p, (0, 0, 0.06 * (1 - u)), 1.0)
show(1, "crate", crate2)
stage(1, "seller", Vector((-0.85, 4.35, 0)), [
    (0, P(DEADPAN, **CARRY, lean=7, look=-0.3)),
    (7, P(DEADPAN, **CARRY, lean=10, squash=0.95, look=-0.4, brow_lift=0.05)),   # anticipation
    (20, P(SERIOUS, **CARRY, lean=13, squash=0.96, look=-0.35)),
    (25, P(DEADPAN, lean=2, squash=1.03, hop=0.03, aLx=-0.9, aLy=3.1, aRx=1.5, aRy=3.5, fR=1, look=0.45)),  # overshoot present
    (33, P(PROUD, lean=4, aRx=1.65, aRy=3.65, fR=1, look=0.5, tilt=6)),
    (42, P(DEADPAN, lean=3, aRx=1.2, aRy=3.2, fR=1, look=0.4, tilt=4))],
    grabL=grab_at(crate2, (-0.48, -0.1, 0.38)), grabR=grab_at(crate2, (0.48, -0.1, 0.38)))
judges_row(1, THINK, SHOCK, delay0=20, look=-0.3)
# centre judge recovers to deadpan authority by the end
stage(1, "judge4", judge_root(4), [
    (0, P(THINK, **SEAT, look=-0.3)), (19, P(THINK, **SEAT, squash=0.95, brow_lift=0.08, look=-0.35)),
    (26, P(SHOCK, **SEAT, squash=1.03, hop=0.04, tilt=7, look=-0.3)),
    (36, P(SERIOUS, **SEAT, tilt=3, look=-0.15, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
    (42, P(DEADPAN, **SEAT, tilt=2, look=-0.1, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1))])
react(1, "lawyer0", Vector((-3.1, 3.7, 0)), 24, DEADPAN, SHOCK, look=-0.4)
react(1, "lawyer1", Vector((2.7, 3.7, 0)), 27, THINK, DEADPAN, look=-0.5)
cam_keys(1, [(0, (-1.5, -0.6, 1.95), (-1.5, 5.0, 1.35), 34),
             (26, (0.3, -5.6, 2.95), (0, 6.5, 1.7), 30), (42, (0.3, -5.6, 2.95), (0, 6.5, 1.7), 30)])

# Shot 03 taste spoon, judge pushes salad away (kitchen table)
def spoon3(lf):
    p = segv(lf, [(0, (KX + 0.55, 3.7, 1.35)), (8, (KX + 0.3, 3.75, 1.5)),
                  (16, (KX - 0.95, 4.15, 1.62)), (21, (KX - 0.95, 4.15, 1.62)),
                  (30, (KX + 0.45, 3.8, 1.3)), (34, (KX + 0.45, 3.8, 1.3))])
    return (p, (0.7, 0, -0.5), 1.0)
def salad3(lf):
    u = overshoot(lf, 22, 30, 0.1)
    return (Vector((KX - 0.55, 3.95, 1.03)).lerp(Vector((KX - 1.55, 3.8, 1.03)), u), (0, 0, 0.25 * u), 1.0)
show(2, "spoon", spoon3); show(2, "salad", salad3)
stage(2, "cook", Vector((KX + 1.05, 3.65, 0)), [
    (0, P(DEADPAN, lean=-4, look=-0.55, gR=1, fR=1)),
    (7, P(DEADPAN, lean=-7, squash=0.96, look=-0.6, gR=1, fR=1, brow_lift=0.05)),
    (16, P(SMIRK, lean=-11, squash=1.02, look=-0.6, gR=1, fR=1, tilt=-7)),
    (24, P(SHOCK, lean=-2, squash=0.96, look=-0.55, gR=1, fR=1, aLx=-1.2, aLy=3.6, fL=1)),
    (34, P(DEADPAN, lean=2, look=-0.4, gR=1, fR=1, tilt=6))], grabR=grab_at(spoon3, (0, 0, -0.22)))
stage(2, "judge0", Vector((KX - 1.35, 4.6, 0.3)), [
    (0, P(DEADPAN, **SEAT, lean=4, look=0.55, tilt=6)),
    (12, P(THINK, **SEAT, lean=9, squash=0.96, look=0.6, mo_open=0.3, mo_wide=0.55)),
    (18, P(DEADPAN, **SEAT, lean=10, look=0.55, mo_open=0.42, mo_wide=0.6)),
    (22, P(STRAIN, **SEAT, lean=2, squash=0.94, look=0.4, tilt=-8, gR=1, fR=1, red=0.25)),
    (29, P(SAD, **SEAT, lean=-6, squash=1.02, look=0.2, tilt=-11, gR=1, fR=1)),
    (34, P(DEADPAN, **SEAT, lean=-4, look=0.15, tilt=-8, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1))],
    grabR=grab_at(salad3, (0.3, 0.1, 0.22)))
react(2, "seller", Vector((KX + 2.15, 4.6, 0)), 23, PROUD, SAD, look=-0.55)
cam_move(2, (KX + 1.1, -1.2, 2.05), (KX - 0.05, 4.15, 1.3), (KX + 0.35, -0.3, 1.92), (KX - 0.15, 4.15, 1.28), 33, 36, land=15)

# Shot 04 tomato cut, seeds INSERT (halves separate in pose_frame)
def knife4(lf):
    p = segv(lf, [(0, (KX + 0.55, 3.55, 1.95)), (7, (KX + 0.4, 3.6, 2.05)),
                  (16, (KX + 0.02, 3.72, 1.42)), (22, (KX + 0.02, 3.72, 1.42)),
                  (31, (KX + 0.75, 3.6, 1.55)), (34, (KX + 0.75, 3.6, 1.55))])
    return (p, (0.15, 0, 0.1), 1.0)
show(3, "tomcut", at((KX, 3.78, 1.42), scale=1.32)); show(3, "knife", knife4)
stage(3, "cook", Vector((KX + 1.15, 3.9, 0)), [
    (0, P(DEADPAN, lean=-5, look=-0.5, gR=1, fR=1, gL=1, fL=1)),
    (7, P(SERIOUS, lean=-3, squash=0.95, hop=0.04, look=-0.5, gR=1, fR=1, gL=1, fL=1, brow_lift=0.06)),
    (16, P(STRAIN, lean=-12, squash=0.97, look=-0.45, gR=1, fR=1, gL=1, fL=1)),
    (24, P(PROUD, lean=-6, squash=1.03, look=-0.35, tilt=-8, gR=1, fR=1)),
    (34, P(DEADPAN, lean=-3, look=-0.3, tilt=-5, gR=1, fR=1))],
    grabR=grab_at(knife4, (0, 0, -0.2)), grabL=lambda lf, f: Vector((KX - 0.42, 3.7, 1.32)))
react(3, "seller", Vector((KX - 1.55, 4.15, 0)), 19, THINK, SHOCK, look=0.6)
react(3, "sci0", Vector((KX - 2.5, 4.9, 0)), 22, DEADPAN, PROUD, look=0.55)
cam_move(3, (KX + 0.8, 0.9, 2.0), (KX, 3.85, 1.38), (KX + 0.2, 1.55, 1.88), (KX, 3.85, 1.36), 35, 39, land=18)

# Shot 05 salad bowl pushed away on the bench
def salad5(lf):
    u = overshoot(lf, 16, 26, 0.12)
    return (Vector((0.15, 6.78, 1.34)).lerp(Vector((-1.15, 6.55, 1.34)), u), (0, 0, 0.4 * u), 0.92)
show(4, "salad", salad5); show(4, "crate", at((-1.85, 4.62, 0.98)))
stage(4, "seller", Vector((-0.7, 4.3, 0)), [
    (0, P(PROUD, lean=5, aRx=1.6, aRy=3.8, fR=1, look=0.25, tilt=6)),
    (12, P(PROUD, lean=7, squash=0.97, aRx=1.7, aRy=3.9, fR=1, look=0.3, brow_lift=0.05)),
    (22, P(SHOCK, lean=-3, squash=0.95, hop=0.04, aLx=-1.3, aLy=3.7, aRx=1.5, aRy=3.7, fL=1, fR=1, look=0.1)),
    (30, P(SAD, lean=-2, tilt=-9, look=-0.2)),
    (34, P(DEADPAN, lean=0, tilt=-6, look=-0.1))])
judges_row(4, DEADPAN, SMIRK, delay0=18, skip=(4,), look=-0.15)
stage(4, "judge4", judge_root(4), [
    (0, P(DEADPAN, **SEAT, look=-0.1, tilt=3)),
    (11, P(THINK, **SEAT, lean=-4, squash=0.95, look=-0.15, brow_lift=0.07, gR=1, fR=1)),
    (20, P(SERIOUS, **SEAT, lean=-9, squash=1.02, look=-0.3, tilt=-8, gR=1, fR=1)),
    (28, P(DEADPAN, **SEAT, lean=-3, look=-0.2, tilt=-5, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
    (34, P(DEADPAN, **SEAT, look=-0.1, tilt=-3, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1))],
    grabR=grab_at(salad5, (0.28, 0.12, 0.2)))
cam_move(4, (-2.6, -2.2, 2.4), (-0.3, 5.6, 1.6), (-1.1, -0.9, 2.15), (-0.25, 6.0, 1.65), 31, 34, land=14)

# Shot 06 coins counted on customs counter
def coin6(i):
    def fn(lf):
        f0 = 4 + i * 4
        start = Vector((OX - 1.15, 5.15, 1.62)); end = Vector((OX + 0.18 + (i % 2) * 0.06, 5.42, 1.42 + i * 0.034))
        if lf < f0: return (start + Vector((0, 0, -i * 0.03)), (0, 0, 0), 1.0)
        u = smoother(clamp((lf - f0) / 5, 0, 1))
        p = start.lerp(end, u); p.z += 0.22 * math.sin(math.pi * u)
        return (p, (u * 2.2, 0, 0), 1.55)
    return fn
for _i in range(7): show(5, "coin%d" % _i, coin6(_i))
show(5, "crate", at((OX - 2.7, 4.1, 0)))
def count_grab(lf, f):
    i = clamp(int((lf - 4) // 4), 0, 6)
    return coin6(i)(lf)[0] + Vector((0, -0.05, 0.06))
stage(5, "seller", Vector((OX - 1.25, 4.35, 0)), [
    (0, P(DEADPAN, lean=6, look=0.35, gR=1, fR=1, tilt=5)),
    (10, P(THINK, lean=9, squash=0.97, look=0.4, gR=1, fR=1, tilt=8, brow_lift=0.04)),
    (20, P(SERIOUS, lean=8, look=0.38, gR=1, fR=1, tilt=6, mo_open=0.14, mo_wide=0.6)),
    (30, P(SAD, lean=5, squash=0.97, look=0.3, gR=1, fR=1, tilt=3)),
    (36, P(DEADPAN, lean=4, look=0.35, tilt=4))], grabR=count_grab)
react(5, "officer0", Vector((OX + 0.55, 7.25, 0.42)), 14, DEADPAN, SMIRK, look=-0.5)
react(5, "officer1", Vector((OX + 2.3, 7.25, 0.42)), 20, THINK, DEADPAN, look=-0.55)
cam_move(5, (OX - 2.9, -0.4, 2.3), (OX - 0.7, 5.6, 1.45), (OX - 1.5, 0.9, 2.05), (OX - 0.65, 5.7, 1.4), 32, 36, land=14)

# Shot 07 TAX stamp slams, sign pops
def stamp7(lf):
    z = seg(lf, [(0, 2.15), (9, 2.3), (15, 1.62), (19, 1.6), (27, 2.05), (38, 2.0)])
    return (Vector((OX - 0.2, 5.95, z)), (0.06 * math.sin(lf / 5), 0, 0), 1.45)
def signtax7(lf):
    s = overshoot(lf, 16, 23, 0.22) * 1.0
    return (Vector((OX + 1.35, 5.75, 1.34)), (0, 0, -0.06), max(0.001, s))
show(6, "stamp", stamp7); show(6, "signTAX", signtax7); show(6, "crate", at((OX - 2.7, 4.1, 0)))
stage(6, "officer0", Vector((OX - 0.15, 7.25, 0.42)), [
    (0, P(DEADPAN, lean=5, look=-0.2, gR=1, fR=1)),
    (9, P(SERIOUS, lean=-2, squash=0.94, hop=0.05, look=-0.2, gR=1, fR=1, brow_lift=0.07)),
    (16, P(STRAIN, lean=13, squash=0.93, look=-0.15, gR=1, fR=1, red=0.2)),
    (22, P(PROUD, lean=6, squash=1.03, look=-0.3, gR=1, fR=1, tilt=-6)),
    (38, P(DEADPAN, lean=4, look=-0.35, gR=1, fR=1, tilt=-4))], grabR=grab_at(stamp7, (0, 0, 0.3)))
react(6, "seller", Vector((OX - 1.9, 4.35, 0)), 17, THINK, SHOCK, look=0.5)
react(6, "officer1", Vector((OX + 2.0, 7.25, 0.42)), 20, DEADPAN, PROUD, look=-0.4)
cam_move(6, (OX + 2.8, -0.2, 2.4), (OX + 0.2, 5.9, 1.55), (OX + 1.3, 1.1, 2.1), (OX + 0.15, 5.9, 1.5), 32, 36, land=13)

# Shot 08 law book flipped, seller confused
def lawbook8(lf):
    bob = 0.03 * math.sin(lf / 6)
    return (Vector((OX - 0.3, 4.82, 1.5 + bob)), (-0.28, 0, 0.08 * math.sin(lf / 9)), 1.05)
show(7, "lawbook", lawbook8)
stage(7, "seller", Vector((OX - 0.95, 4.15, 0)), [
    (0, P(THINK, **HOLD_BOOK, look=0.15, tilt=7)),
    (10, P(THINK, **HOLD_BOOK, lean=7, squash=0.97, look=0.2, tilt=11, brow_lift=0.06)),
    (20, P(SHOCK, lean=3, squash=1.02, look=0.05, tilt=-9, gL=1, fL=1, aRx=1.15, aRy=4.75, fR=1)),  # scratch head
    (28, P(SAD, lean=5, look=0.1, tilt=-12, gL=1, fL=1, aRx=1.05, aRy=4.6, fR=1, sweat=0.7)),
    (38, P(DEADPAN, **HOLD_BOOK, look=0.2, tilt=-6))],
    grabL=grab_at(lawbook8, (-0.36, 0, -0.2)), grabR=grab_at(lawbook8, (0.36, 0, -0.2)))
stage(7, "officer0", Vector((OX + 1.15, 7.25, 0.42)), [
    (0, P(DEADPAN, look=-0.5, tilt=-5)), (16, P(DEADPAN, squash=0.97, look=-0.55, tilt=-7, brow_lift=0.05)),
    (24, P(SMIRK, aLx=-1.3, aLy=3.4, aRx=1.4, aRy=3.4, tilt=9, squash=0.96, fL=1, fR=1, look=-0.5)),
    (38, P(DEADPAN, aLx=-1.05, aLy=3.15, aRx=1.15, aRy=3.15, tilt=6, fL=1, fR=1, look=-0.45))])
react(7, "officer1", Vector((OX + 2.8, 7.25, 0.42)), 22, DEADPAN, GRIN, look=-0.55)
cam_move(7, (OX - 3.1, -0.3, 2.35), (OX - 0.7, 5.2, 1.55), (OX - 1.7, 0.95, 2.1), (OX - 0.75, 5.15, 1.5), 32, 36, land=14)

# Shot 09 port: cart of crates moving, ship/crane/gulls, pushers planted-walk
walk_stage(8, "seller", (PX - 6.3, 2.75, 0), (PX - 0.4, 2.75, 0), 3, 47,
           [(0, P(DEADPAN, turn=0.82, dir=1, lean=13, pL=1, pR=1, gL=1, gR=1, fL=1, fR=1, look=0.45)),
            (24, P(STRAIN, turn=0.82, dir=1, lean=16, pL=1, pR=1, gL=1, gR=1, fL=1, fR=1, look=0.5)),
            (52, P(DEADPAN, lean=6, look=0.35, tilt=5))],
           period=10, dir_=1, arm_pose=dict(gL=1, gR=1, fL=1, fR=1),
           grabL=lambda lf, f: Vector((cart_x(8, lf) - 1.78, 3.05, 0.95)),
           grabR=lambda lf, f: Vector((cart_x(8, lf) - 1.78, 3.75, 0.95)))
walk_stage(8, "officer1", (PX - 6.5, 4.35, 0), (PX - 0.6, 4.35, 0), 5, 49,
           [(0, P(DEADPAN, turn=0.82, dir=1, lean=11, pL=1, pR=1, gR=1, fR=1, look=0.4)),
            (52, P(SMIRK, lean=5, look=0.3, tilt=-5))],
           period=11, dir_=1, arm_pose=dict(gR=1, fR=1),
           grabR=lambda lf, f: Vector((cart_x(8, lf) - 1.78, 3.75, 0.95)))
react(8, "officer0", Vector((PX + 3.4, 4.6, 0)), 30, DEADPAN, PROUD, look=-0.6)
walk_stage(8, "shopper1", (PX + 6.5, 1.7, 0), (PX - 3.5, 1.7, 0), 0, 52,
           [(0, P(DEADPAN, turn=0.82, dir=-1, lean=-10, pL=1, pR=1, look=-0.4))], period=10, dir_=-1)
cam_keys(8, [(0, (PX - 8.2, -5.2, 3.0), (PX - 4.2, 6.2, 2.1), 29),
             (26, (PX - 3.6, -4.6, 2.75), (PX - 0.7, 6.5, 2.2), 30),
             (52, (PX - 1.6, -4.6, 2.75), (PX + 1.0, 6.5, 2.2), 30)])

# Shot 10 vegetable crates stamped TAX 10%
def stamp10(lf):
    z = seg(lf, [(0, 1.95), (12, 2.12), (19, 1.18), (24, 1.16), (34, 1.85), (48, 1.8)])
    return (Vector((PX - 0.9, 3.55, z)), (0, 0, 0), 1.2)
def signtax10(lf):
    s = max(0.001, overshoot(lf, 20, 28, 0.22))
    return (Vector((PX + 0.85, 3.5, 0.55)), (0, 0, 0.05), s)
show(9, "crate", at((PX - 0.9, 3.55, 0))); show(9, "stamp", stamp10); show(9, "signTAX", signtax10)
stage(9, "officer0", Vector((PX - 0.75, 4.65, 0)), [
    (0, P(DEADPAN, lean=6, look=-0.15, gR=1, fR=1)),
    (12, P(SERIOUS, lean=-2, squash=0.94, hop=0.06, look=-0.15, gR=1, fR=1, brow_lift=0.07)),
    (20, P(STRAIN, lean=14, squash=0.92, look=-0.1, gR=1, fR=1, red=0.2)),
    (28, P(PROUD, lean=6, squash=1.03, look=0.35, gR=1, fR=1, tilt=6, aLx=-1.5, aLy=3.6, fL=1)),
    (48, P(DEADPAN, lean=4, look=0.3, gR=1, fR=1, tilt=4))], grabR=grab_at(stamp10, (0, 0, 0.32)))
react(9, "seller", Vector((PX - 2.6, 3.3, 0)), 21, THINK, SAD, look=0.55)
react(9, "officer1", Vector((PX + 2.2, 4.5, 0)), 24, DEADPAN, PROUD, look=-0.5)
cam_move(9, (PX - 4.6, -2.4, 2.6), (PX - 0.6, 4.6, 1.5), (PX - 2.4, -1.0, 2.25), (PX - 0.55, 4.4, 1.35), 30, 34, land=17)

# Shot 11 fruit crates enter free through gate (cart rolls, officer waves through)
walk_stage(10, "shopper0", (PX + 3.2, 4.15, 0), (PX + 8.6, 4.15, 0), 4, 48,
           [(0, P(DEADPAN, turn=0.82, dir=1, lean=10, pL=1, pR=1, gL=1, gR=1, fL=1, fR=1, look=0.45)),
            (30, P(GRIN, turn=0.6, dir=1, lean=7, pL=1, pR=1, gL=1, gR=1, fL=1, fR=1, look=0.4)),
            (56, P(PROUD, lean=4, look=-0.2, tilt=7))],
           period=10, dir_=1, arm_pose=dict(gL=1, gR=1, fL=1, fR=1),
           grabL=lambda lf, f: Vector((cart_x(10, lf) - 1.78, 4.9, 0.95)),
           grabR=lambda lf, f: Vector((cart_x(10, lf) - 1.78, 5.6, 0.95)))
stage(10, "officer0", Vector((PX + 6.1, 4.1, 0)), [
    (0, P(DEADPAN, look=0.4, tilt=5)),
    (14, P(DEADPAN, squash=0.96, look=0.5, tilt=7, brow_lift=0.06)),
    (24, P(GRIN, lean=6, squash=1.03, look=0.55, aRx=1.65, aRy=4.35, fR=1, tilt=9)),
    (34, P(GRIN, lean=4, look=0.5, aRx=1.35, aRy=4.6, fR=1, tilt=12)),
    (44, P(DEADPAN, lean=3, look=0.35, aRx=1.55, aRy=3.9, fR=1, tilt=6)),
    (56, P(SMIRK, look=0.25, tilt=4))])
react(10, "seller", Vector((PX + 5.5, 3.05, 0)), 26, DEADPAN, SHOCK, look=0.6)
show(10, "appleplate", lambda lf: (Vector((PX + 5.5 + 0.75, 2.72, 1.25 + 0.04 * math.sin(lf / 5))), (0.1, 0, 0), 0.9))
stage(10, "seller", None, [(30, P(SHOCK, lean=4, squash=1.02, look=0.6, gR=1, fR=1)),
                           (56, P(SAD, lean=2, look=0.45, tilt=-7, gR=1, fR=1))],
      grabR=lambda lf, f: Vector((PX + 4.65, 2.55, 1.18)))
cam_keys(10, [(0, (PX + 2.0, -3.8, 2.7), (PX + 6.4, 5.9, 1.95), 30),
              (28, (PX + 4.6, -3.1, 2.55), (PX + 8.1, 5.7, 1.85), 31),
              (56, (PX + 4.6, -3.1, 2.55), (PX + 8.1, 5.7, 1.85), 31)])

# Shot 12 scientists: microscope seeds + tomato held to chalkboard truth
def tom12(lf):
    p = segv(lf, [(0, (LX + 1.15, 4.35, 1.5)), (14, (LX + 1.35, 4.3, 1.85)),
                  (30, (LX + 1.3, 4.3, 1.8)), (56, (LX + 1.2, 4.35, 1.65))])
    return (p, (0, 0, 0.15 * math.sin(lf / 8)), 1.25)
show(11, "tomato", tom12)
stage(11, "sci0", Vector((LX - 2.45, 2.75, 0)), [
    (0, P(DEADPAN, lean=9, look=0.35, tilt=8, gR=1, fR=1)),
    (12, P(THINK, lean=13, squash=0.96, look=0.4, tilt=12, gR=1, fR=1, brow_lift=0.06)),
    (24, P(SHOCK, lean=7, squash=1.04, hop=0.04, look=0.45, tilt=6, aRx=1.6, aRy=4.2, fR=1)),
    (36, P(PROUD, lean=8, look=0.4, tilt=8, gR=1, fR=1)),
    (56, P(DEADPAN, lean=7, look=0.35, tilt=6, gR=1, fR=1))],
    grabR=lambda lf, f: Vector((LX - 1.28, 3.62, 1.82)))
stage(11, "sci1", Vector((LX + 1.85, 4.15, 0)), [
    (0, P(DEADPAN, lean=-4, look=-0.45, gR=1, fR=1)),
    (13, P(DEADPAN, lean=-6, squash=0.96, look=-0.5, gR=1, fR=1, brow_lift=0.05)),
    (24, P(PROUD, lean=-9, squash=1.03, look=-0.55, tilt=-8, gR=1, fR=1, aLx=-1.7, aLy=3.9, fL=1)),
    (40, P(SMIRK, lean=-6, look=-0.5, tilt=-6, gR=1, fR=1)),
    (56, P(DEADPAN, lean=-4, look=-0.45, tilt=-4, gR=1, fR=1))], grabR=grab_at(tom12, (0, 0.1, -0.12)))
react(11, "seller", Vector((LX + 0.25, 2.9, 0)), 25, THINK, GRIN, look=-0.4)
cam_move(11, (LX - 4.2, -2.2, 2.6), (LX - 0.65, 4.6, 1.6), (LX - 2.1, -0.9, 2.3), (LX - 0.55, 4.45, 1.55), 30, 33, land=22)

# Shot 13 seller refuses: pushes coins back, folds arms
def coin13(i):
    def fn(lf):
        u = overshoot(lf, 14, 26, 0.1)
        start = Vector((OX - 0.55 + (i % 3) * 0.17, 5.8 + (i // 3) * 0.16, 1.38))
        end = Vector((OX + 0.75 + (i % 3) * 0.17, 6.25 + (i // 3) * 0.16, 1.38))
        return (start.lerp(end, u), (0, 0, u * 1.5), 1.0)
    return fn
for _i in range(6): show(12, "coin%d" % _i, coin13(_i))
show(12, "crate", at((OX - 2.7, 4.1, 0)))
stage(12, "seller", Vector((OX - 1.15, 4.35, 0)), [
    (0, P(DEADPAN, lean=5, look=0.45, tilt=5)),
    (9, P(SERIOUS, lean=2, squash=0.95, look=0.5, tilt=3, brow_lift=0.06, gR=1, fR=1)),
    (20, P(STRAIN, lean=12, squash=0.97, look=0.5, gR=1, fR=1, red=0.18)),
    (30, P(DEADPAN, aLx=-0.02, aLy=3.05, aRx=0.28, aRy=2.9, fL=1, fR=1, tilt=-11, look=0.35)),
    (38, P(DEADPAN, aLx=-0.02, aLy=3.05, aRx=0.28, aRy=2.9, fL=1, fR=1, tilt=9, look=0.3)),
    (50, P(SMIRK, aLx=-0.02, aLy=3.05, aRx=0.28, aRy=2.9, fL=1, fR=1, tilt=-5, look=0.4))],
    grabR=lambda lf, f: coin13(1)(lf)[0] + Vector((-0.12, -0.15, 0.08)))
react(12, "officer0", Vector((OX + 0.9, 7.25, 0.42)), 24, SMIRK, SHOCK, look=-0.55)
react(12, "officer1", Vector((OX + 2.7, 7.25, 0.42)), 28, DEADPAN, THINK, look=-0.5)
cam_move(12, (OX - 3.4, -0.6, 2.4), (OX - 0.4, 5.7, 1.5), (OX - 1.9, 0.8, 2.1), (OX - 0.3, 5.7, 1.45), 31, 35, land=16)

# Shot 14 bill handed to government officer
def bill14(lf):
    p = segv(lf, [(0, (OX - 1.35, 4.95, 1.55)), (12, (OX - 1.15, 5.1, 1.7)),
                  (26, (OX + 0.15, 5.95, 1.85)), (34, (OX + 0.75, 6.45, 1.9)),
                  (52, (OX + 0.85, 6.5, 1.88))])
    return (p, (-0.35, 0, 0.1 * math.sin(lf / 7)), 1.1)
show(13, "bill", bill14); show(13, "crate", at((OX - 2.7, 4.1, 0)))
stage(13, "seller", Vector((OX - 1.55, 4.3, 0)), [
    (0, P(DEADPAN, lean=5, look=0.5, gR=1, fR=1, tilt=5)),
    (11, P(SERIOUS, lean=2, squash=0.95, look=0.55, gR=1, fR=1, brow_lift=0.06)),
    (26, P(PROUD, lean=11, squash=1.02, look=0.55, gR=1, fR=1, tilt=7)),
    (38, P(DEADPAN, lean=6, look=0.45, aRx=1.85, aRy=3.7, fR=1, aLx=-0.4, aLy=3.1, fL=1)),
    (52, P(SMIRK, lean=4, look=0.4, tilt=5))], grabR=grab_at(bill14, (-0.28, 0, -0.3)))
stage(13, "officer0", Vector((OX + 1.15, 7.25, 0.42)), [
    (0, P(DEADPAN, look=-0.5, tilt=-5)),
    (18, P(THINK, squash=0.97, look=-0.55, tilt=-7, brow_lift=0.06, gR=1, fR=1)),
    (30, P(SHOCK, lean=-6, squash=1.02, look=-0.5, gR=1, fR=1, tilt=-9)),
    (42, P(SERIOUS, lean=-4, look=-0.35, gR=1, fR=1, tilt=-6)),
    (52, P(DEADPAN, look=-0.3, gR=1, fR=1, tilt=-4))], grabR=grab_at(bill14, (0.28, 0.05, -0.3)))
react(13, "officer1", Vector((OX + 2.9, 7.25, 0.42)), 32, DEADPAN, THINK, look=-0.55)
cam_move(13, (OX + 3.2, -0.5, 2.45), (OX - 0.2, 5.8, 1.55), (OX + 1.6, 0.9, 2.15), (OX - 0.15, 5.8, 1.5), 31, 35, land=20)

# Shot 15 customs officers laugh, seller deadpan
def laugh_keys(phase, dur):
    ks = [(0, P(DEADPAN, look=-0.5, tilt=-4))]
    for lf in range(6, dur - 6, 5):
        s = 1 if ((lf // 5 + phase) % 2) else -1
        ks.append((lf, P(LAUGH, lean=7 * s, squash=0.95 + 0.035 * s, hop=0.045 * abs(s),
                         tilt=13 * s, look=-0.55, aLx=-1.25, aLy=3.9 + 0.25 * s,
                         aRx=1.45, aRy=3.9 - 0.25 * s, fL=1, fR=1)))
    ks.append((dur, P(GRIN, lean=3, tilt=6, look=-0.5, squash=0.99)))
    return ks
stage(14, "officer0", Vector((OX + 0.7, 7.2, 0.42)), laugh_keys(0, DUR(14) - 1))
stage(14, "officer1", Vector((OX + 2.45, 7.2, 0.42)), laugh_keys(1, DUR(14) - 1))
stage(14, "seller", Vector((OX - 1.0, 4.35, 0)), idle_keys(14, DEADPAN, look=0.55, tilt=3))
show(14, "bill", at((OX + 0.35, 5.95, 1.36), rot=(-1.35, 0, 0.2), scale=1.0))
show(14, "crate", at((OX - 2.7, 4.1, 0)))
cam_move(14, (OX - 3.2, -0.3, 2.45), (OX + 0.6, 6.0, 1.6), (OX - 1.6, 0.9, 2.2), (OX + 0.65, 6.0, 1.55), 31, 34, land=16)

# Shot 16 VEGETABLE sign planted in crate
def signv16(lf):
    p = segv(lf, [(0, (OX + 1.5, 5.3, 2.15)), (10, (OX + 1.35, 5.2, 2.35)),
                  (22, (OX - 2.7, 4.15, 0.72)), (40, (OX - 2.7, 4.15, 0.72))])
    return (p, (0, 0, seg(lf, [(0, 0.25), (22, -0.04), (30, 0.05), (40, 0.0)])), 1.15)
show(15, "signV", signv16); show(15, "crate", at((OX - 2.7, 4.1, 0)))
stage(15, "officer0", Vector((OX + 0.6, 5.15, 0)), [
    (0, P(DEADPAN, lean=-5, look=-0.55, gR=1, fR=1)),
    (10, P(SERIOUS, lean=-3, squash=0.94, hop=0.05, look=-0.6, gR=1, fR=1, brow_lift=0.06)),
    (22, P(STRAIN, lean=-13, squash=0.95, look=-0.6, gR=1, fR=1, red=0.18)),
    (30, P(PROUD, lean=-5, squash=1.03, look=-0.45, tilt=-7, aRx=1.5, aRy=3.7, fR=1)),
    (40, P(DEADPAN, lean=-3, look=-0.4, tilt=-5))], grabR=grab_at(signv16, (0, 0, -0.55)))
react(15, "seller", Vector((OX - 1.25, 3.7, 0)), 23, THINK, SAD, look=-0.45)
react(15, "officer1", Vector((OX + 2.5, 6.9, 0)), 26, DEADPAN, PROUD, look=-0.6)
cam_move(15, (OX + 2.4, -0.7, 2.45), (OX - 1.35, 4.8, 1.32), (OX + 0.5, 0.4, 2.22), (OX - 1.8, 4.6, 1.22), 30, 34, land=18)

# Shot 17 fight climbs court stairs, calendar pages flip, years light-cycle
def crate17(lf):
    u = smoother(clamp((lf - 3) / 46, 0, 1))
    p = Vector((SX - 2.3, 2.7, 0)).lerp(Vector((SX - 0.7, 9.55, 1.5)), u)
    return (p + Vector((0.3, -0.6, 0.8 + 0.03 * math.sin(lf / 3.2))), (0, 0, -0.35 + 0.35 * u), 0.95)
show(16, "crate", crate17)
walk_stage(16, "seller", (SX - 2.3, 2.7, 0), (SX - 0.7, 9.55, 1.5), 3, 49,
           [(0, P(DEADPAN, **CARRY, turn=0.7, dir=1, lean=10, look=0.4)),
            (26, P(STRAIN, **CARRY, turn=0.75, dir=1, lean=14, squash=0.96, look=0.45, sweat=0.6)),
            (50, P(SERIOUS, **CARRY, turn=0.3, dir=1, lean=7, look=0.3)),
            (56, P(DEADPAN, **CARRY, turn=0.15, dir=1, lean=5, look=0.25))],
           period=10, dir_=1, arm_pose=dict(gL=1, gR=1, fL=1, fR=1),
           grabL=grab_at(crate17, (-0.45, -0.1, 0.36)), grabR=grab_at(crate17, (0.45, -0.1, 0.36)))
walk_stage(16, "lawyer0", (SX + 2.6, 2.5, 0), (SX + 1.5, 9.3, 1.5), 8, 52,
           [(0, P(DEADPAN, turn=0.75, dir=-1, lean=-10, pL=1, pR=1, look=-0.4)),
            (56, P(SERIOUS, lean=-4, look=-0.3, tilt=-6))], period=11, dir_=-1)
react(16, "cook", Vector((SX - 5.6, 3.6, 0)), 26, DEADPAN, THINK, look=0.55)
react(16, "officer0", Vector((SX + 4.6, 5.6, 0.55)), 30, DEADPAN, THINK, look=-0.55)
cam_keys(16, [(0, (SX - 4.0, -4.8, 2.9), (SX + 0.1, 7.4, 2.3), 30),
              (30, (SX - 1.5, -3.6, 2.65), (SX + 0.35, 7.8, 2.45), 31),
              (56, (SX - 1.5, -3.6, 2.65), (SX + 0.35, 7.8, 2.45), 31)])

# Shot 18 nine judges enter and sit
for _i in range(9):
    _side = -1 if _i < 4 else (1 if _i > 4 else (-1 if _i % 2 else 1))
    _start = (judge_root(_i).x + _side * 5.2, 8.45, 0.58)
    _end = tuple(judge_root(_i))
    walk_stage(17, "judge%d" % _i, _start, _end, 2 + abs(_i - 4) * 2, 34 + abs(_i - 4),
               [(0, P(SERIOUS, turn=0.82, dir=-_side, lean=9 * -_side, pL=1, pR=1, look=-0.3 * _side)),
                (38, P(SERIOUS, squash=0.94, lean=4, look=-0.15, brow_lift=0.05)),
                (46, P(DEADPAN, **SEAT, squash=0.96, tilt=5 if _i % 2 else -5, look=-0.1,
                       aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
                (54, P(DEADPAN, **SEAT, tilt=3 if _i % 2 else -3, look=-0.05,
                       aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1))],
               period=11, dir_=-_side)
react(17, "seller", Vector((-0.8, 4.25, 0)), 36, THINK, SERIOUS, look=0.2)
react(17, "lawyer0", Vector((-2.7, 3.7, 0)), 38, DEADPAN, SERIOUS, look=0.3)
react(17, "lawyer1", Vector((2.7, 3.7, 0)), 40, DEADPAN, SERIOUS, look=-0.3)
show(17, "crate", at((-1.85, 4.62, 0.98)))
cam_keys(17, [(0, (-4.2, -3.8, 2.85), (0, 7.1, 1.85), 30),
              (34, (0.2, -5.0, 3.0), (0, 6.9, 1.8), 31),
              (54, (0.2, -5.0, 3.0), (0, 6.9, 1.8), 31)])

# Shot 19 lawyers bring dictionaries
def dict19(side):
    def fn(lf):
        u = smoother(clamp((lf - 3) / 26, 0, 1))
        p = Vector((side * 4.6, 3.1, 0)).lerp(Vector((side * 2.05, 3.95, 0)), u)
        z = seg(lf, [(0, 1.32), (28, 1.32), (36, 1.02), (42, 1.02)])
        return (Vector((p.x - side * 0.25, 4.35 if lf > 28 else p.y - 0.55, z)), (-0.3, 0, side * 0.08), 1.0)
    return fn
show(18, "dictionary", dict19(-1)); show(18, "dictionary2", dict19(1))
for _nm, _side, _fn in (("lawyer0", -1, dict19(-1)), ("lawyer1", 1, dict19(1))):
    walk_stage(18, _nm, (_side * 4.6, 3.1, 0), (_side * 2.05, 3.95, 0), 3, 29,
               [(0, P(SERIOUS, **HOLD_BOOK, turn=0.7, dir=-_side, lean=-9 * _side, look=-0.4 * _side)),
                (32, P(SERIOUS, **HOLD_BOOK, lean=8, squash=0.95, look=-0.2 * _side, brow_lift=0.05)),
                (38, P(PROUD, lean=3, squash=1.03, aRx=1.55, aRy=3.75, fR=1, look=-0.25 * _side, tilt=6 * _side)),
                (42, P(DEADPAN, lean=3, look=-0.2 * _side, tilt=4 * _side))],
               period=11, dir_=-_side, arm_pose=dict(gL=1, gR=1, fL=1, fR=1),
               grabL=grab_at(_fn, (-0.34, 0, -0.25)), grabR=grab_at(_fn, (0.34, 0, -0.25)))
judges_row(18, DEADPAN, THINK, delay0=30, look=-0.1)
react(18, "seller", Vector((0, 3.55, 0)), 32, DEADPAN, THINK, look=0.4)
cam_move(18, (-4.0, -2.8, 2.65), (0, 5.4, 1.6), (-1.3, -3.9, 2.55), (0, 5.8, 1.65), 30, 32, land=26)

# Shot 20 cookbooks + serious faces
def cook20(lf):
    bob = 0.025 * math.sin(lf / 6)
    return (Vector((1.15, 4.55, 1.5 + bob)), (-0.32, 0, -0.06), 1.08)
show(19, "cookbook", cook20); show(19, "dictionary", at((-1.95, 4.45, 1.02), rot=(-0.2, 0, 0.1)))
stage(19, "lawyer1", Vector((1.55, 3.95, 0)), [
    (0, P(SERIOUS, **HOLD_BOOK, lean=-5, look=-0.35, tilt=-6)),
    (10, P(SERIOUS, **HOLD_BOOK, lean=-3, squash=0.95, look=-0.4, brow_lift=0.06)),
    (20, P(SERIOUS, **HOLD_BOOK, lean=-10, squash=1.02, look=-0.45, tilt=-9)),
    (32, P(DEADPAN, **HOLD_BOOK, lean=-6, look=-0.4, tilt=-6)),
    (42, P(DEADPAN, **HOLD_BOOK, lean=-5, look=-0.35, tilt=-5))],
    grabL=grab_at(cook20, (-0.34, 0, -0.25)), grabR=grab_at(cook20, (0.34, 0, -0.25)))
stage(19, "lawyer0", Vector((-1.7, 3.95, 0)), [
    (0, P(SERIOUS, lean=5, look=0.4, tilt=6)),
    (14, P(SERIOUS, lean=8, squash=0.97, look=0.45, aRx=1.9, aRy=3.8, fR=1, brow_lift=0.05)),
    (26, P(SERIOUS, lean=6, look=0.4, aRx=1.75, aRy=3.65, fR=1, tilt=8)),
    (42, P(DEADPAN, lean=4, look=0.35, tilt=5))])
judges_row(19, THINK, SERIOUS, delay0=18, look=0.05)
react(19, "seller", Vector((0, 3.4, 0)), 24, DEADPAN, THINK, look=0.45)
cam_move(19, (3.2, -2.0, 2.5), (0.4, 5.5, 1.65), (1.5, -2.9, 2.4), (0.3, 5.8, 1.65), 31, 33, land=18)

# Shot 21 tomato vine in garden
def tom21(lf):
    p = segv(lf, [(0, (GX - 0.4, 4.55, 1.55)), (14, (GX - 0.15, 4.5, 1.8)),
                  (28, (GX - 0.2, 4.5, 1.75)), (38, (GX - 0.35, 4.55, 1.62))])
    return (p, (0, 0, 0.12 * math.sin(lf / 7)), 1.3)
show(20, "tomato", tom21); show(20, "crate", at((GX - 2.2, 3.1, 0)))
stage(20, "cook", Vector((GX + 0.55, 4.15, 0)), [
    (0, P(DEADPAN, lean=-5, look=-0.5, gR=1, fR=1, tilt=-6)),
    (12, P(DEADPAN, lean=-7, squash=0.96, look=-0.55, gR=1, fR=1, brow_lift=0.05)),
    (22, P(PROUD, lean=-11, squash=1.03, look=-0.55, gR=1, fR=1, tilt=-9, aLx=-1.65, aLy=3.85, fL=1)),
    (38, P(SMIRK, lean=-6, look=-0.45, gR=1, fR=1, tilt=-6))], grabR=grab_at(tom21, (0, 0.08, -0.14)))
react(20, "seller", Vector((GX - 1.65, 3.95, 0)), 18, THINK, PROUD, look=0.55)
react(20, "shopper0", Vector((GX + 2.3, 4.5, 0)), 22, DEADPAN, GRIN, look=-0.5)
cam_move(20, (GX - 4.6, -2.2, 2.7), (GX - 0.2, 5.6, 1.7), (GX - 2.0, -0.9, 2.3), (GX - 0.25, 5.3, 1.6), 29, 33, land=16)

# Shot 22 argue dinners vs desserts at easels
show(21, "easelDinner", at((-2.15, 4.9, 0))); show(21, "easelDessert", at((2.15, 4.9, 0)))
stage(21, "lawyer0", Vector((-3.15, 4.15, 0)), [
    (0, P(SERIOUS, lean=6, look=0.5, tilt=6)),
    (8, P(SERIOUS, lean=3, squash=0.95, look=0.55, brow_lift=0.06)),
    (16, P(STRAIN, lean=11, squash=1.02, look=0.6, aRx=1.95, aRy=3.95, fR=1, red=0.15)),
    (28, P(SERIOUS, lean=7, look=0.5, aRx=1.8, aRy=3.8, fR=1, tilt=8)),
    (42, P(DEADPAN, lean=5, look=0.45, tilt=5))])
stage(21, "lawyer1", Vector((3.15, 4.15, 0)), [
    (0, P(SERIOUS, lean=-6, look=-0.5, tilt=-6)),
    (16, P(DEADPAN, lean=-4, squash=0.97, look=-0.55, tilt=-8, brow_lift=0.05)),
    (26, P(STRAIN, lean=-11, squash=1.02, look=-0.6, aLx=-1.95, aLy=3.95, fL=1, red=0.15)),
    (36, P(SERIOUS, lean=-7, look=-0.5, aLx=-1.8, aLy=3.8, fL=1, tilt=-8)),
    (42, P(DEADPAN, lean=-5, look=-0.45, tilt=-5))])
for _i in range(9):  # heads swing between easels, staggered secondary motion
    _ks = []
    for _lf in range(0, DUR(21), 9):
        _s = math.sin((_lf + _i * 3) / 10.0)
        _ks.append((_lf, P(THINK if _lf < 30 else DEADPAN, **SEAT, look=0.55 * _s, tilt=8 * _s,
                           squash=0.97 + 0.012 * math.cos(_lf / 8 + _i),
                           aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)))
    stage(21, "judge%d" % _i, judge_root(_i), _ks)
stage(21, "seller", Vector((0, 3.5, 0)), [
    (0, P(DEADPAN, look=0.4, tilt=5)), (16, P(THINK, squash=0.97, look=-0.45, tilt=-8, brow_lift=0.05)),
    (28, P(DEADPAN, aLx=-1.3, aLy=3.4, aRx=1.4, aRy=3.4, tilt=9, squash=0.96, fL=1, fR=1, look=0.2)),
    (42, P(DEADPAN, aLx=-1.05, aLy=3.15, aRx=1.15, aRy=3.15, tilt=6, fL=1, fR=1, look=0.1))])
cam_move(21, (-3.8, -2.6, 2.65), (0, 5.7, 1.65), (-0.5, -4.3, 2.7), (0, 6.0, 1.7), 30, 32, land=20)

# Shot 23 dessert apples/berries, tomato rejected
def tom23(lf):
    u = overshoot(lf, 24, 36, 0.1)
    p = Vector((KX + 0.15, 3.85, 1.22)).lerp(Vector((KX - 1.7, 3.55, 1.1)), u)
    return (p, (0, 0, u * 2.0), 1.05)
show(22, "appleplate", at((KX + 0.85, 4.15, 1.03))); show(22, "berries", at((KX + 1.75, 3.75, 1.03)))
show(22, "tomato", tom23)
stage(22, "cook", Vector((KX + 1.35, 4.6, 0)), [
    (0, P(PROUD, lean=-5, look=-0.45, tilt=-6, aLx=-1.4, aLy=3.5, fL=1)),
    (14, P(PROUD, lean=-7, squash=0.97, look=-0.5, brow_lift=0.05, aLx=-1.55, aLy=3.65, fL=1)),
    (28, P(SHOCK, lean=-2, squash=0.96, look=-0.55, aLx=-1.25, aLy=3.8, aRx=1.35, aRy=3.8, fL=1, fR=1)),
    (50, P(DEADPAN, lean=-3, look=-0.4, tilt=-5))])
stage(22, "judge0", Vector((KX - 0.55, 4.8, 0.3)), [
    (0, P(DEADPAN, **SEAT, look=0.45, tilt=6)),
    (14, P(THINK, **SEAT, lean=6, squash=0.96, look=0.5, brow_lift=0.06, gR=1, fR=1)),
    (30, P(SERIOUS, **SEAT, lean=-7, squash=1.02, look=0.25, tilt=-10, gR=1, fR=1)),
    (42, P(DEADPAN, **SEAT, tilt=-12, look=0.3, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
    (50, P(DEADPAN, **SEAT, tilt=8, look=0.4, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1))],
    grabR=grab_at(tom23, (0.14, 0.08, 0.05)))
react(22, "seller", Vector((KX - 2.15, 4.1, 0)), 31, PROUD, SAD, look=0.55)
cam_move(22, (KX + 2.7, -1.0, 2.35), (KX + 0.35, 4.3, 1.3), (KX + 1.15, -0.25, 2.08), (KX + 0.25, 4.25, 1.26), 32, 36, land=20)

# Shot 24 soup, salad, sauce served
def ladle24(lf):
    p = segv(lf, [(0, (KX + 0.9, 4.0, 1.75)), (14, (KX + 0.55, 3.95, 1.95)),
                  (28, (KX - 0.55, 3.9, 1.8)), (40, (KX + 0.7, 4.05, 1.7)), (50, (KX + 0.7, 4.05, 1.7))])
    return (p, (0.55, 0, -0.35), 1.0)
def soup24(lf):
    u = overshoot(lf, 26, 38, 0.08)
    return (Vector((KX - 0.15, 4.3, 1.03)).lerp(Vector((KX - 1.05, 4.05, 1.03)), u), (0, 0, 0.15 * u), 1.0)
show(23, "ladle", ladle24); show(23, "soup", soup24)
show(23, "salad", at((KX + 0.55, 4.45, 1.03)))
stage(23, "cook", Vector((KX + 1.2, 4.3, 0)), [
    (0, P(DEADPAN, lean=-6, look=-0.5, gR=1, fR=1, tilt=-6)),
    (13, P(DEADPAN, lean=-8, squash=0.96, look=-0.55, gR=1, fR=1, brow_lift=0.05)),
    (28, P(PROUD, lean=-12, squash=1.02, look=-0.55, gR=1, fR=1, tilt=-9)),
    (42, P(SMIRK, lean=-6, look=-0.45, gR=1, fR=1, tilt=-6)),
    (50, P(DEADPAN, lean=-5, look=-0.4, gR=1, fR=1))], grabR=grab_at(ladle24, (0, 0, 0.42)))
react(23, "seller", Vector((KX - 1.75, 4.55, 0.1)), 30, THINK, GRIN, look=0.55, seated=True)
react(23, "shopper0", Vector((KX + 2.45, 3.6, 0)), 34, DEADPAN, PROUD, look=-0.35)
cam_move(23, (KX - 3.0, -1.2, 2.4), (KX - 0.15, 4.3, 1.3), (KX - 1.3, -0.35, 2.12), (KX - 0.2, 4.25, 1.26), 32, 36, land=22)

# Shot 25 dictionary VEGETABLE ordinary language INSERT
def dict25(lf):
    bob = 0.02 * math.sin(lf / 6)
    return (Vector((-1.15, 4.7, 1.52 + bob)), (-0.3, 0, 0.07), 1.12)
def def25(lf):
    s = max(0.001, overshoot(lf, 18, 27, 0.18))
    return (Vector((0.35, 4.95, 1.85)), (-0.12, 0, -0.03), s)
show(24, "dictionary", dict25); show(24, "defcard", def25)
stage(24, "lawyer0", Vector((-1.55, 4.0, 0)), [
    (0, P(SERIOUS, **HOLD_BOOK, lean=5, look=0.4, tilt=6)),
    (12, P(SERIOUS, **HOLD_BOOK, lean=3, squash=0.95, look=0.45, brow_lift=0.06)),
    (24, P(PROUD, **HOLD_BOOK, lean=9, squash=1.02, look=0.5, tilt=8)),
    (40, P(DEADPAN, **HOLD_BOOK, lean=6, look=0.45, tilt=5)),
    (52, P(DEADPAN, **HOLD_BOOK, lean=5, look=0.4, tilt=4))],
    grabL=grab_at(dict25, (-0.36, 0, -0.25)), grabR=grab_at(dict25, (0.36, 0, -0.25)))
judges_row(24, SERIOUS, DEADPAN, delay0=26, look=-0.2)
react(24, "seller", Vector((1.9, 3.8, 0)), 30, THINK, SAD, look=-0.5)
cam_move(24, (-2.7, -1.0, 2.35), (-0.25, 5.0, 1.68), (-0.8, 0.5, 2.1), (-0.1, 5.05, 1.68), 32, 36, land=22)

# Shot 26 market cooks and shoppers treat tomatoes as vegetables
def tom26(lf):
    p = segv(lf, [(0, (MX - 3.1, 4.55, 1.55)), (16, (MX - 2.7, 4.45, 1.75)),
                  (30, (MX - 1.55, 4.25, 1.6)), (50, (MX - 1.45, 4.25, 1.58))])
    return (p, (0, 0, 0.1 * math.sin(lf / 7)), 1.2)
show(25, "tomato", tom26); show(25, "crate", at((MX - 4.9, 3.3, 0)))
stage(25, "cook", Vector((MX - 3.55, 4.9, 0)), [
    (0, P(DEADPAN, lean=5, look=0.5, gR=1, fR=1, tilt=6)),
    (14, P(DEADPAN, lean=3, squash=0.96, look=0.55, gR=1, fR=1, brow_lift=0.05)),
    (28, P(PROUD, lean=11, squash=1.02, look=0.55, gR=1, fR=1, tilt=8)),
    (42, P(SMIRK, lean=6, look=0.45, tilt=5)),
    (50, P(DEADPAN, lean=5, look=0.4, tilt=4))], grabR=grab_at(tom26, (0, 0.08, -0.13)))
stage(25, "shopper0", Vector((MX - 1.15, 4.05, 0)), [
    (0, P(DEADPAN, lean=-4, look=-0.5, tilt=-6)),
    (18, P(THINK, squash=0.97, look=-0.55, tilt=-8, brow_lift=0.06, gR=1, fR=1)),
    (32, P(GRIN, lean=-8, squash=1.02, look=-0.5, gR=1, fR=1, tilt=-9)),
    (50, P(PROUD, lean=-5, look=-0.4, gR=1, fR=1, tilt=-6))], grabR=grab_at(tom26, (0.1, 0.05, -0.13)))
react(25, "shopper1", Vector((MX + 1.6, 4.3, 0)), 24, DEADPAN, GRIN, look=-0.55)
react(25, "seller", Vector((MX - 4.55, 2.55, 0)), 30, THINK, SAD, look=0.55)
cam_move(25, (MX - 6.8, -3.4, 3.0), (MX - 2.4, 5.4, 1.7), (MX - 4.2, -1.8, 2.5), (MX - 2.45, 5.1, 1.6), 29, 33, land=24)

# Shot 27 unanimous gavel, nine nod
def gavel27(lf):
    z = 1.72
    for f0 in (14, 28, 42):
        z -= 0.34 * pulse(lf, f0 - 5, f0 + 4) if lf < f0 + 4 else 0
        if f0 <= lf <= f0 + 3: z = 1.44
    z += 0.05 * math.sin(lf / 6) if lf < 9 else 0
    return (Vector((0.15, 6.72, z)), (0.5, 0, 0), 1.45)
show(26, "gavel", gavel27); show(26, "gavelblock", at((0.15, 6.72, 1.34)))
show(26, "crate", at((-1.85, 4.62, 0.98)))
for _i in range(9):
    if _i == 4: continue
    _ks = [(0, P(SERIOUS, **SEAT, look=-0.05, tilt=4 if _i % 2 else -4,
                 aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1))]
    for _n, _f0 in enumerate((16, 30, 44)):
        _d = _f0 + (_i % 4) * 1.5
        _ks += [(_d - 4, P(SERIOUS, **SEAT, squash=0.96, tilt=2, look=-0.05,
                           aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
                (_d + 3, P(DEADPAN, **SEAT, squash=0.97, lean=9, tilt=7 if _i % 2 else -7, look=-0.05,
                           aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
                (_d + 9, P(DEADPAN, **SEAT, squash=1.0, lean=2, tilt=3 if _i % 2 else -3, look=-0.05,
                           aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1))]
    stage(26, "judge%d" % _i, judge_root(_i), _ks)
stage(26, "judge4", judge_root(4), [
    (0, P(SERIOUS, **SEAT, look=-0.1, gR=1, fR=1)),
    (9, P(SERIOUS, **SEAT, squash=0.94, hop=0.05, look=-0.1, gR=1, fR=1, brow_lift=0.07)),
    (15, P(STRAIN, **SEAT, lean=11, squash=0.95, look=-0.1, gR=1, fR=1, red=0.15)),
    (23, P(SERIOUS, **SEAT, squash=0.96, hop=0.04, look=-0.1, gR=1, fR=1)),
    (29, P(STRAIN, **SEAT, lean=11, squash=0.95, look=-0.1, gR=1, fR=1, red=0.15)),
    (37, P(SERIOUS, **SEAT, squash=0.96, hop=0.04, look=-0.1, gR=1, fR=1)),
    (43, P(STRAIN, **SEAT, lean=12, squash=0.94, look=-0.1, gR=1, fR=1, red=0.18)),
    (54, P(DEADPAN, **SEAT, lean=4, look=-0.05, gR=1, fR=1))], grabR=grab_at(gavel27, (0, 0, -0.28)))
stage(26, "seller", Vector((-0.8, 4.25, 0)), [
    (0, P(THINK, look=0.25, tilt=6)), (15, P(SHOCK, squash=0.95, hop=0.04, look=0.2, tilt=3)),
    (30, P(SAD, lean=6, tilt=-10, look=0.05)), (45, P(SAD, lean=8, tilt=-13, look=0.0)),
    (54, P(DEADPAN, lean=6, tilt=-10, look=0.05))])
react(26, "lawyer0", Vector((-2.7, 3.7, 0)), 17, SERIOUS, PROUD, look=0.35)
react(26, "lawyer1", Vector((2.7, 3.7, 0)), 19, SERIOUS, SMIRK, look=-0.35)
cam_move(26, (-3.2, -2.9, 2.8), (0, 6.5, 1.8), (-0.8, -4.4, 2.7), (0, 6.6, 1.8), 30, 32, land=12)

# Shot 28 pay tax on every crate (port row)
def coin28(i):
    def fn(lf):
        f0 = 6 + i * 7
        start = Vector((PX - 1.7, 3.6, 1.5)); end = Vector((PX + 0.9, 4.35, 1.35 + i * 0.03))
        if lf < f0: return (start + Vector((0, 0, -i * 0.03)), (0, 0, 0), 1.0)
        u = smoother(clamp((lf - f0) / 6, 0, 1))
        p = start.lerp(end, u); p.z += 0.3 * math.sin(math.pi * u)
        return (p, (u * 3.0, 0, 0), 1.5)
    return fn
for _i in range(5): show(27, "coin%d" % _i, coin28(_i))
for _i, _cx in enumerate((-3.4, -2.25, -1.1, 0.05, 1.2)):
    show(27, ("crate3", "crate4", "crate", "crate5", "crate6")[_i],
         at((PX + _cx, 2.55, 0.48), rot=(0, 0, 0.04 if _i % 2 else -0.03)))
def pay_grab(lf, f):
    i = clamp(int((lf - 6) // 7), 0, 4)
    return coin28(i)(lf)[0] + Vector((0, -0.05, 0.06))
stage(27, "seller", Vector((PX - 1.85, 3.35, 0)), [
    (0, P(SAD, lean=6, look=0.5, gR=1, fR=1, tilt=6)),
    (12, P(SAD, lean=9, squash=0.97, look=0.55, gR=1, fR=1, tilt=8)),
    (26, P(DEADPAN, lean=7, look=0.5, gR=1, fR=1, tilt=5, mo_open=0.12, mo_wide=0.6)),
    (40, P(SAD, lean=5, squash=0.97, look=0.45, gR=1, fR=1, tilt=3)),
    (48, P(DEADPAN, lean=4, look=0.4, tilt=4))], grabR=pay_grab)
react(27, "officer0", Vector((PX + 1.15, 4.6, 0)), 16, DEADPAN, PROUD, look=-0.55)
react(27, "officer1", Vector((PX + 2.7, 4.35, 0)), 24, THINK, SMIRK, look=-0.5)
cam_move(27, (PX - 5.4, -3.0, 2.9), (PX - 0.6, 4.2, 1.4), (PX - 3.0, -1.6, 2.5), (PX - 0.55, 4.1, 1.3), 29, 33, land=18)

# Shot 29 scientists keep calling them FRUIT
def signf29(lf):
    bob = 0.04 * math.sin(lf / 5)
    return (Vector((LX + 1.55, 4.35, 1.85 + bob)), (0, 0, 0.08 * math.sin(lf / 6)), 1.15)
show(28, "signF", signf29); show(28, "tomato", at((LX - 0.55, 3.25, 1.16), scale=1.1))
stage(28, "sci1", Vector((LX + 2.35, 4.3, 0)), [
    (0, P(DEADPAN, lean=-5, look=-0.45, gR=1, fR=1, tilt=-6)),
    (9, P(DEADPAN, lean=-3, squash=0.95, hop=0.04, look=-0.5, gR=1, fR=1, brow_lift=0.06)),
    (18, P(PROUD, lean=-10, squash=1.03, look=-0.55, gR=1, fR=1, tilt=-9, aLx=-1.6, aLy=3.85, fL=1)),
    (38, P(SMIRK, lean=-6, look=-0.45, gR=1, fR=1, tilt=-6))], grabR=grab_at(signf29, (0, 0, -0.62)))
stage(28, "sci0", Vector((LX - 2.65, 2.85, 0)), [
    (0, P(DEADPAN, lean=7, look=0.4, tilt=7, gR=1, fR=1)),
    (14, P(THINK, lean=10, squash=0.97, look=0.45, tilt=10, gR=1, fR=1)),
    (24, P(PROUD, lean=6, squash=1.02, look=0.5, aRx=1.85, aRy=3.9, fR=1, tilt=8)),
    (38, P(DEADPAN, lean=6, look=0.4, tilt=6, gR=1, fR=1))],
    grabR=lambda lf, f: Vector((LX - 1.28, 3.62, 1.82)))
react(28, "seller", Vector((LX + 0.35, 3.0, 0)), 20, SAD, GRIN, look=0.5)
cam_move(28, (LX - 4.4, -2.2, 2.65), (LX + 0.05, 4.8, 1.68), (LX - 2.3, -0.9, 2.32), (LX + 0.1, 4.7, 1.63), 30, 33, land=16)

# Shot 30 cooks ignore scientists, stir sauce
def ladle30(lf):
    a_ = lf / 7.0
    return (Vector((KX - 2.95 + 0.22 * math.cos(a_), 6.55 + 0.18 * math.sin(a_), 2.0)), (0.5, 0, -0.3), 1.0)
def signf30(lf):
    bob = 0.03 * math.sin(lf / 5)
    return (Vector((KX + 0.3, 4.85, 1.8 + bob)), (0, 0, 0.07 * math.sin(lf / 6)), 1.05)
show(29, "ladle", ladle30); show(29, "signF", signf30)
stage(29, "cook", Vector((KX - 2.6, 5.95, 0)), [
    (0, P(DEADPAN, lean=-6, look=-0.55, gR=1, fR=1, tilt=-7)),
    (12, P(DEADPAN, lean=-8, squash=0.97, look=-0.6, gR=1, fR=1, tilt=-9)),
    (22, P(SMIRK, lean=-5, look=-0.65, gR=1, fR=1, tilt=-12, aLx=-0.75, aLy=2.9, fL=1)),
    (38, P(DEADPAN, lean=-6, look=-0.6, gR=1, fR=1, tilt=-10))], grabR=grab_at(ladle30, (0, 0, 0.42)))
stage(29, "sci0", Vector((KX + 0.65, 5.05, 0)), [
    (0, P(PROUD, lean=-5, look=-0.55, gR=1, fR=1, tilt=-6)),
    (14, P(PROUD, lean=-7, squash=0.97, look=-0.6, gR=1, fR=1, brow_lift=0.05)),
    (26, P(THINK, lean=-3, squash=0.96, look=-0.55, gR=1, fR=1, tilt=-10)),
    (38, P(SAD, lean=-2, look=-0.5, gR=1, fR=1, tilt=-12))], grabR=grab_at(signf30, (0, 0, -0.6)))
react(29, "seller", Vector((KX - 1.05, 4.55, 0)), 24, THINK, SMIRK, look=-0.5)
cam_move(29, (KX - 6.2, -0.4, 2.55), (KX - 1.2, 5.9, 1.68), (KX - 5.0, 0.5, 2.35), (KX - 1.25, 5.85, 1.64), 29, 33, land=16)

# Shot 31 stamp VEGETABLE onto tomato crate label INSERT
def stamp31(lf):
    z = seg(lf, [(0, 2.3), (9, 2.48), (16, 1.78), (20, 1.76), (29, 2.25), (34, 2.2)])
    return (Vector((OX - 0.55, 5.55, z)), (0.35, 0, 0), 1.25)
show(30, "crate", at((OX - 0.55, 5.85, 1.34))); show(30, "stamp", stamp31)
stage(30, "officer0", Vector((OX + 0.65, 7.15, 0.42)), [
    (0, P(DEADPAN, lean=-5, look=-0.45, gR=1, fR=1)),
    (9, P(SERIOUS, lean=-2, squash=0.94, hop=0.06, look=-0.45, gR=1, fR=1, brow_lift=0.07)),
    (17, P(STRAIN, lean=-13, squash=0.92, look=-0.4, gR=1, fR=1, red=0.2)),
    (25, P(PROUD, lean=-6, squash=1.03, look=-0.5, gR=1, fR=1, tilt=-7)),
    (34, P(DEADPAN, lean=-4, look=-0.45, gR=1, fR=1, tilt=-5))], grabR=grab_at(stamp31, (0, 0, 0.32)))
react(30, "seller", Vector((OX - 2.0, 4.5, 0)), 18, THINK, SHOCK, look=0.55)
cam_move(30, (OX - 2.9, 0.8, 2.45), (OX - 0.65, 5.9, 1.7), (OX - 1.6, 1.8, 2.2), (OX - 0.65, 5.9, 1.66), 33, 37, land=14)

# Shot 32 payoff: labelled crate FG, deadpan shrug, judges nod (locked hold)
show(31, "crate", at((0.62, 3.0, 0.92), rot=(0, 0, -0.05), scale=1.28))
show(31, "tomato", at((0.62, 2.85, 1.82), scale=1.5))
stage(31, "seller", Vector((-1.0, 3.4, 0)), [
    (0, P(DEADPAN, look=0.35, tilt=5)),
    (10, P(DEADPAN, squash=0.96, look=0.4, tilt=7, brow_lift=0.05)),
    (20, P(DEADPAN, aLx=-1.35, aLy=3.45, aRx=1.45, aRy=3.45, tilt=10, squash=0.95, fL=1, fR=1, look=0.3)),
    (30, P(DEADPAN, aLx=-1.25, aLy=3.35, aRx=1.35, aRy=3.35, tilt=8, squash=0.97, fL=1, fR=1, look=0.25)),
    (42, P(SMIRK, aLx=-1.05, aLy=3.1, aRx=1.15, aRy=3.1, tilt=6, fL=1, fR=1, look=0.2)),
    (49, P(DEADPAN, tilt=5, look=0.2))])
for _i in range(9):
    _ks = [(0, P(DEADPAN, **SEAT, look=-0.1, tilt=4 if _i % 2 else -4,
                 aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
           (18 + (_i % 4) * 2, P(DEADPAN, **SEAT, squash=0.96, lean=8, tilt=6 if _i % 2 else -6, look=-0.1,
                                 aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
           (30 + (_i % 4) * 2, P(DEADPAN, **SEAT, squash=1.0, lean=2, tilt=3 if _i % 2 else -3, look=-0.05,
                                 aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
           (49, P(DEADPAN, **SEAT, look=-0.05, tilt=3 if _i % 2 else -3,
                  aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1))]
    stage(31, "judge%d" % _i, judge_root(_i), _ks)
react(31, "lawyer0", Vector((-3.0, 3.8, 0)), 22, SERIOUS, SMIRK, look=0.45)
react(31, "lawyer1", Vector((3.0, 3.8, 0)), 24, SERIOUS, DEADPAN, look=-0.45)
cam_keys(31, [(0, (-1.5, -2.4, 2.35), (0.1, 4.7, 1.5), 33),
              (14, (-0.55, -1.7, 2.2), (0.05, 4.8, 1.55), 34),
              (49, (-0.55, -1.7, 2.2), (0.05, 4.8, 1.55), 34)])
print("staged shots=%d visible=%s" % (len(SHOTS), {k: len(v) for k, v in sorted(VISIBLE.items())}), flush=True)

# ---------------------------------------------------------------- per-frame pose (pure function of plan frame)
def cart_x(shot, lf):
    if shot == 8: return PX - 4.4 + 5.9 * smoother(clamp((lf - 3) / 44, 0, 1))
    if shot == 10: return PX + 5.0 + 5.4 * smoother(clamp((lf - 4) / 44, 0, 1))
    return PX + 4.6
FACEPNG = {}
def toon_objects(t):
    objs = [t.o_body, t.o_head, t.o_face, t.o_hat, t.o_tails] + list(t.limbs.values()) \
        + list(t.hands.values()) + list(t.feet.values())
    objs = [o for o in objs if o is not None]
    if t._shadow: objs += [sh for _p, sh in t._shadow]
    return objs
def set_hide(root, hide):
    root.hide_render = hide
    for ch in root.children_recursive: ch.hide_render = hide

def pose_frame(f):
    si, lf, dur = shot_of(f)
    _s, _e, _nm, set_name, light = SHOTS[si]
    loc, look, lens = CAM_KEYS[si].at(lf)
    cam.location = loc; cam.data.lens = lens; cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (look - loc).to_track_quat("-Z", "Y")
    cam.data.dof.focus_distance = max(0.6, (look - loc).length)
    # Flush camera matrix_world before toonrig pose(): rig to_plane() reads
    # cam.matrix_world; on a chunk's first frame it is still identity at the
    # origin (stale-camera fix from film01 v2 - keep everywhere).
    bpy.context.view_layer.update()
    if si == 16:  # years pass in held frame: day -> dusk -> day (camera.md rule 3)
        if lf < 20: set_light("bright", "dusk", smoother(lf / 20))
        elif lf < 38: set_light("dusk", "bright", smoother((lf - 20) / 18))
        else: set_light("bright")
    else:
        set_light(light)
    if SKY_MAP: SKY_MAP.inputs["Rotation"].default_value = (0, 0, math.radians(0.35 * f / 24.0))
    for sname, objs in SET_OBJS.items():
        for o in objs: o.hide_render = (sname != set_name)
    # ambient world motion (world.md: everything moves, nothing frozen)
    for root, cx in ANIM["flags"]:
        root.rotation_euler = (0, 0.14 * math.sin(f / 7.0 + cx), 0.1 * math.sin(f / 5.3 + cx * 2))
        root.scale = (1 + 0.06 * math.sin(f / 4.7 + cx), 1, 1)
    for o, x0, i in ANIM["waves"]:
        o.location.x = x0 + ((f * 0.045 + i * 0.7) % 2.1) - 1.05
        o.location.z = -0.18 + 0.035 * math.sin(f / 6.0 + i * 1.7)
    for g, wl, wr, i in ANIM["gulls"]:
        a_ = f / 55.0 + i * 1.35
        g.location = (PX - 2 + 7.5 * math.cos(a_), 11.5 + 2.2 * math.sin(a_), 5.6 + i * 0.45 + 0.35 * math.sin(f / 9 + i))
        g.rotation_euler = (0, 0, -a_ - math.pi / 2)
        flap = 0.65 * math.sin(f / 2.6 + i * 2.1)
        wl.rotation_euler = (flap, 0, 0); wr.rotation_euler = (-flap, 0, 0)
    for o, bsdf, base, ph, scale in ANIM["steam"]:
        cyc = ((f / 42.0) + ph) % 1.0
        o.location = base + Vector((0.16 * math.sin(cyc * 9 + ph * 20) * scale, -0.05 * cyc, 0.85 * cyc * scale))
        s_ = (0.55 + 1.6 * cyc) * scale; o.scale = (0.11 * s_, 0.075 * s_, 0.085 * s_)
        bsdf.inputs["Alpha"].default_value = 0.3 * math.sin(cyc * math.pi)
    for o, cx in ANIM["motes"]:
        o.location = (0.25 * math.sin(f / 38.0 + cx), 0.18 * math.cos(f / 47.0 + cx), 0.12 * math.sin(f / 31.0 + cx))
    for vine, ph in ANIM["vines"]:
        vine.rotation_euler = (0.02 * math.sin(f / 11.0 + ph), 0, 0.025 * math.sin(f / 9.0 + ph * 1.7))
    for awn, cx in AWNINGS:
        awn.rotation_euler = (0.035 * math.sin(f / 8.0 + cx), 0, 0.02 * math.sin(f / 6.5 + cx))
    for pan, i in HANGPANS:
        pan.rotation_euler = (0.07 * math.sin(f / 9.0 + i * 1.4), 0, 0.05 * math.sin(f / 11.0 + i))
    CHANDELIER.rotation_euler = (0.018 * math.sin(f / 13.0), 0, 0.022 * math.sin(f / 10.0))
    PENDULUM.rotation_euler = (0, 0.3 * math.sin(f / 8.0), 0)
    # ship bob/rock + sails breathe; crane crate swings (follow-through)
    SHIP.location.z = 0.07 * math.sin(f / 16.0)
    SHIP.rotation_euler = (0.008 * math.sin(f / 13.0), 0.01 * math.sin(f / 18.0), 0)
    for i, sail in enumerate(SAILS):
        sail.scale = (1 + 0.035 * math.sin(f / 10.0 + i), 1, 1)
    CRANE_HOOK.rotation_euler = (0.09 * math.sin(f / 14.0), 0, 0.13 * math.sin(f / 11.0 + 1))
    # cart position/wheels by shot (wheels turn by distance travelled)
    if si == 8:
        cx = cart_x(8, lf); CART.location = (cx, 3.4, 0.015 * math.sin(f / 4.5))
    elif si == 10:
        cx = cart_x(10, lf); CART.location = (cx, 5.25, 0.015 * math.sin(f / 4.5))
    elif si == 9:
        cx = PX + 4.7; CART.location = (cx, 6.1, 0)
    elif si == 27:
        cx = PX + 4.9; CART.location = (cx, 3.1, 0)
    else:
        cx = PX + 4.6; CART.location = (cx, 3.4, 0)
    for piv in CART_WHEELS: piv.rotation_euler = (0, -cx / 0.42, 0)
    # court doors swing open as seller enters (shot 1), settle after
    for hinge, sx in DOORS:
        if si == 0:
            ang = 1.85 * overshoot(lf, 1, 16, 0.06) + 0.05 * math.sin(max(0, lf - 16) / 6.0) * math.exp(-max(0, lf - 16) / 14.0)
        else:
            ang = 0.12
        hinge.rotation_euler = (0, 0, sx * ang)
    # calendar pages flip one by one (shot 17 years)
    for i, hinge in enumerate(CAL_PAGES):
        if si == 16:
            hinge.rotation_euler = (-2.7 * smoother(clamp((lf - 6 - i * 8) / 7, 0, 1)), 0, 0)
        else:
            hinge.rotation_euler = (0, 0, 0)
    # cut tomato halves separate after knife lands (shot 4)
    sep = overshoot(lf, 17, 27, 0.08) if si == 3 else 0.0
    for half, sx in TOM_HALVES:
        half.location = (sx * (0.02 + 0.3 * sep), -0.05 * sep, 0.03 * sep)
        half.rotation_euler = (0, sx * 0.35 * sep, 0)
    # book pages flip (law 8, cookbook 20, dictionary 25)
    def page_flip(hinge, shot, f0, f1, cycles=1):
        if si != shot: hinge.rotation_euler = (0, 0, 0); return
        u = clamp((lf - f0) / max(1, f1 - f0), 0, 1) * cycles
        hinge.rotation_euler = (0, 0, -2.75 * (u - int(u)) if u < cycles else -2.75)
    page_flip(PAGE_LAW, 7, 6, 30, cycles=3)
    page_flip(PAGE_COOK, 19, 14, 30, cycles=1)
    page_flip(PAGE_DICT, 24, 8, 24, cycles=2)
    page_flip(PAGE_DICT2, 18, 30, 40, cycles=1)
    # VEGETABLE label pops on stamp (31), stays for payoff (32)
    if si == 30:
        s_ = max(0.001, overshoot(lf, 17, 25, 0.25))
    elif si == 31:
        s_ = 1.0
    else:
        s_ = 0.001
    CRATE_LABEL.scale = (s_, s_, s_)
    # hand props: hide all, show this shot's with path transforms
    for r in PROPS.values(): set_hide(r, True)
    for prop, fn in SHOW.get(si, []):
        loc, rot, scale = fn(lf)
        r = PROPS[prop]; set_hide(r, False)
        r.location = loc; r.rotation_euler = rot; r.scale = (scale,) * 3
    # characters
    vis = VISIBLE.get(si, [])
    for name, t in TOONS.items():
        if name in vis:
            t.pose(f, FACEPNG.get((name, f)))
            for o in toon_objects(t): o.hide_render = False
            if t.o_hat and (name, si) in HAT_OFF: t.o_hat.hide_render = True
        else:
            for o in toon_objects(t): o.hide_render = True
    bpy.context.view_layer.update()

# ---------------------------------------------------------------- solve (breath/blink/overlap springs)
_ts = time.time()
for _t in TOONS.values(): _t.solve(range(0, TOTAL))
print("solve %.1fs toons=%d" % (time.time() - _ts, len(TOONS)), flush=True)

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
    jobs = [((SHOTS[i][0] + SHOTS[i][1]) // 2 + 1,
             "shot%02d_%s" % (i + 1, SHOTS[i][2].split("_", 1)[1])) for i in range(len(SHOTS))]
else:
    jobs = [(f, "frame_%04d" % f) for f in parse_frames(arg("--frames", "1"))]
plan_frames = sorted(set(f - 1 for f, _n in jobs))
vis_toons = []
for _f in plan_frames:
    for _n in VISIBLE.get(shot_of(_f)[0], []):
        if TOONS[_n] not in vis_toons: vis_toons.append(TOONS[_n])
_ts = time.time()
FACEPNG = TR.paint_faces(vis_toons, plan_frames) if vis_toons else {}
print("faces painted %.1fs toons=%d frames=%d" % (time.time() - _ts, len(vis_toons), len(plan_frames)), flush=True)

print("frames", [j[0] for j in jobs], "->", OUT, flush=True)
for f, name in jobs:
    pf = f - 1
    path = os.path.join(OUT, name + ".png")
    tr = time.time()
    pose_frame(pf)  # hard cuts only (no dissolves)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("FRAME %d %s RENDER_SECONDS %.2f" % (f, name, time.time() - tr), flush=True)
print("DONE total %.1fs" % (time.time() - t0), flush=True)
