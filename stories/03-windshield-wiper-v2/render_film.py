"""FILM 01 V2 proof: "The Lever That Cleaned Every Car" — 03-windshield-wiper-v2.
Built to redo/V2_SHOT_PLAN.md (34 shots, plan frames f0-f1526, 1527f @24fps,
63.6s) + 2026-12-12 03:05 amendment: PICTURE FOLLOWS NARRATION LITERALLY,
fast-directed — moving vehicles with characters INSIDE, wheels turning by
distance, world passing; camera flies/travels to each place and lands
6-12f before the key word (EaseCam move-land-hold, repeated key = hold);
no standing-and-watching. Characters are the kit rig (rig/toonrig.Toon:
.key pose-to-pose channels, .grab/.plant IK, .solve() breath/blink/overlap,
walk planter pattern from anim_r5_wallst). Sets/lighting/windshield rig/
sleet shader/snowfall adapted from v1 film01.py per V2_KIT_AUDIT.md;
sky re-graded grey for snow/storm beats, cars rebuilt rounder with
windows/wheels/headlamps, expressions deadpan-led.

GitHub render20 contract:
  blender -b -y --factory-startup -P stories/03-windshield-wiper-v2/render_film.py -- \
      --frames A-B --out DIR --samples N --pct N
Frames are 1-based on the contract (frame_0001.png = plan f0, frame_1527.png
= plan f1526); 1080x1920@24 base scaled by --pct; env KIT_ROOT / ASSETS_DIR /
BLENDER_BIN honoured; no baked absolute paths. Per-film inputs (rig/ chars/
tex/) ship as story-inputs.zip beside this script and are extracted next to
it on first run if rig/parts is absent (workflow only unzips kit-code.zip).
Local extras: --frames 1,50,200 / --stills (1 per shot) / --w --h / --oidn.
Deterministic per frame: all motion is a pure function of plan frame f.
"""
import bpy, os, sys, json, math, random, time
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
if not os.path.isdir(os.path.join(HERE, "rig", "parts")):
    _zip = os.path.join(HERE, "story-inputs.zip")
    if os.path.isfile(_zip):
        import zipfile
        with zipfile.ZipFile(_zip) as _z: _z.extractall(HERE)
        print("extracted story-inputs.zip ->", HERE, flush=True)

def _find_rick():
    """rick-match dir (props_lib.py, kit2/, stories/01-salted-cows/sets.py)."""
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
import flatshade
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
FPS = 24; TOTAL = 1527          # contract frames 1..1527 = plan f0..f1526

t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
S.render_settings(SPP, w=W, h=H)
sc = bpy.context.scene
if PCT is not None: sc.render.resolution_percentage = PCT
sc.cycles.denoising_quality = OIDN; sc.cycles.denoising_prefilter = "ACCURATE"
sc.render.fps = FPS; sc.view_settings.exposure = 0.1
print("device", sc.cycles.device, "samples", SPP, "seed", sc.cycles.seed, "oidn", OIDN, W, H,
      "pct", PCT, "kit", ROOT, "assets", S.A, flush=True)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 32; cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36.0
cam.data.clip_start = 0.05; cam.data.clip_end = 2000
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.0; cam.data.dof.aperture_blades = 7

# ---------------------------------------------------------------- light: grey snow sky (v1 sunny-blue fixed)
S.sky("kloofendal_48d_partly_cloudy_puresky_4k.hdr", 1.0, sky_only=(1.0, 0.8),
      sun_az=200, sat=0.34, grad=("#77879c", "#aeb9c9", "#57687e"))
sun = S.sun(S.sky_sun_az(200), 26.0, 5.2, "#e6ecf6", angle=S.KEY_ANGLE)
KEY = S.key_from_sun(sun); bounce = S.bounce_fill(sun, 0.42, "#b9c8e2")
# animatable sky nodes (per-shot light presets + time-lapse)
_wt = sc.world.node_tree
SKY_SAT = next((n for n in _wt.nodes if n.type == "HUE_SATURATION"), None)
SKY_RAMP = next((n for n in _wt.nodes if n.type == "VALTORGB"), None)
SKY_MAP = next((n for n in _wt.nodes if n.type == "MAPPING"), None)

# light presets: sun_e, sun_col, bounce_e, exposure, sky_sat, grad(horizon,mid,overhead), point_scale
LIGHTS = {
    "cold":    (5.2, "#e6ecf6", 2.2, 0.10, 0.34, ("#77879c", "#aeb9c9", "#57687e"), 1.0),
    "storm":   (3.6, "#d4deee", 1.7, 0.06, 0.24, ("#5f7089", "#93a3b8", "#43536a"), 1.5),
    "warm":    (2.2, "#ffd8a0", 1.2, 0.26, 0.34, ("#77879c", "#aeb9c9", "#57687e"), 1.05),
    "company": (2.0, "#d8e2f2", 1.1, 0.22, 0.4, ("#6d7f96", "#a2b0c4", "#4f6076"), 1.0),
    "bright":  (8.0, "#fff2dc", 3.2, 0.05, 1.22, ("#bcd6f2", "#e8f2fc", "#7fb0e0"), 0.7),
    "shower":  (5.6, "#f2ecdc", 2.4, 0.10, 0.62, ("#8b9db4", "#c2cedd", "#647891"), 0.9),
    "dusk":    (2.4, "#ffb070", 1.0, 0.02, 1.05, ("#e8a878", "#c8b8c8", "#5e6a94"), 1.2),
}
POINTS = []   # (light_obj, base_energy, set_name)
def point(loc, energy, color, radius, name, set_name):
    o = S.point(loc, energy, color, radius, name); o.data.use_shadow = False
    POINTS.append((o, energy, set_name)); return o

def set_light(name, mix=None, mix_t=0.0):
    """apply preset (optionally lerped toward mix preset by mix_t)"""
    A = LIGHTS[name]; B = LIGHTS[mix] if mix else A; t = mix_t
    def L(x, y): return x + (y - x) * t
    def LC(h1, h2):
        c1, c2 = S.lin(h1), S.lin(h2); return tuple(L(c1[i], c2[i]) for i in range(3))
    sun.data.energy = L(A[0], B[0]); sun.data.color = LC(A[1], B[1])
    bounce.data.energy = L(A[2], B[2]); bounce.data.color = LC("#b9c8e2", "#fff4e4") if name == "bright" else S.lin("#b9c8e2")[:3]
    sc.view_settings.exposure = L(A[3], B[3])
    if SKY_SAT: SKY_SAT.inputs["Saturation"].default_value = L(A[4], B[4])
    if SKY_RAMP:
        e = SKY_RAMP.color_ramp.elements
        cols = [LC(A[5][0], B[5][0]), LC(A[5][1], B[5][1]), LC(A[5][2], B[5][2])]
        # ramp elements order: 0=horizon(0.5) 1=overhead(0.75) 2=mid(0.53) as built in sets.sky
        e[0].color = cols[0] + (1.0,); e[1].color = cols[2] + (1.0,)
        if len(e) > 2: e[2].color = cols[1] + (1.0,)
    ps = L(A[6], B[6])
    for o, base, _sn in POINTS: o.data.energy = base * ps

# ---------------------------------------------------------------- helpers
def smoother(t): t = max(0.0, min(1.0, t)); return t * t * t * (t * (t * 6 - 15) + 10)
def clamp(v, lo, hi): return max(lo, min(hi, v))
def seg(f, keys):
    """piecewise smootherstep through [(frame, value)] — pure function of f"""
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
def pulse(f, f0, f1):  # 0->1->0 smoother bump
    if f < f0 or f > f1: return 0.0
    m = (f0 + f1) / 2
    return smoother((f - f0) / (m - f0)) if f < m else 1 - smoother((f - m) / (f1 - m))

def box(name, loc, size, mat, rot=(0, 0, 0), bevel=0.0, parent=None):
    mb = P.MB(); P.box(mb, (0, 0, 0), size, bevel=bevel, grain=2)
    o = mb.build(name, [mat], parent, sharp=30)
    o.location = loc; o.rotation_euler = rot; return o
def cyl(name, loc, r, h, mat, rot=(math.pi / 2, 0, 0), parent=None, verts=20):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(mat)
    if parent: o.parent = parent
    return o
def sph(name, loc, r, mat, scale=(1, 1, 1), parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = scale; o.data.materials.append(mat)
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
_gb.inputs["Base Color"].default_value = S.lin("#bcd8e8"); _gb.inputs["Alpha"].default_value = 0.14
_gb.inputs["Roughness"].default_value = 0.06
WARMWIN = mat("warmwin", "#ffca7a", 0.4, emit=1.5)
HEADLAMP = mat("headlamp", "#ffe9b8", 0.3, emit=2.2)

def sleet_mat(name):
    """frost texture, alpha cleared in the sector the blade has swept (value node = sweep angle)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.92
    b.inputs["Emission Color"].default_value = S.lin("#dfeaf6"); b.inputs["Emission Strength"].default_value = 0.2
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

def fog_mat(name):
    """cabin window fog: frost alpha = fog value, cleared in a circle of radius value (UV space)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.9
    b.inputs["Emission Color"].default_value = S.lin("#e4ecf6"); b.inputs["Emission Strength"].default_value = 0.18
    tc = N.new("ShaderNodeTexCoord")
    tx = N.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(HERE, "tex", "frost.png"), check_existing=True)
    L(tc.outputs["UV"], tx.inputs["Vector"]); L(tx.outputs["Color"], b.inputs["Base Color"])
    sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["UV"], sep.inputs[0])
    def mathnode(op, a_in, bval):
        n = N.new("ShaderNodeMath"); n.operation = op; L(a_in, n.inputs[0]); n.inputs[1].default_value = bval; return n
    dx = mathnode("SUBTRACT", sep.outputs["X"], 0.5); dy = mathnode("SUBTRACT", sep.outputs["Y"], 0.52)
    dx2 = mathnode("MULTIPLY", dx.outputs[0], 0.0); L(dx.outputs[0], dx2.inputs[1])
    dy2 = mathnode("MULTIPLY", dy.outputs[0], 0.0); L(dy.outputs[0], dy2.inputs[1])
    add = N.new("ShaderNodeMath"); add.operation = "ADD"; L(dx2.outputs[0], add.inputs[0]); L(dy2.outputs[0], add.inputs[1])
    dist = N.new("ShaderNodeMath"); dist.operation = "SQRT"; L(add.outputs[0], dist.inputs[0])
    rad = N.new("ShaderNodeValue"); rad.name = "clear_r"; rad.outputs[0].default_value = 0.0
    mr = N.new("ShaderNodeMapRange")
    L(dist.outputs[0], mr.inputs["Value"]); L(rad.outputs[0], mr.inputs["From Min"])
    mr.inputs["From Max"].default_value = 0.45; mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = 1.0
    fog = N.new("ShaderNodeValue"); fog.name = "fog"; fog.outputs[0].default_value = 0.9
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(mr.outputs["Result"], mu.inputs[0]); L(fog.outputs[0], mu.inputs[1])
    L(mu.outputs[0], b.inputs["Alpha"])
    return m, fog, rad

def reveal_mat(name, png):
    """sketch paper: drawing revealed left-to-right by value node (pencil sync)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.85
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["UV"], sep.inputs[0])
    tx = N.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(png, check_existing=True)
    L(tc.outputs["UV"], tx.inputs["Vector"])
    val = N.new("ShaderNodeValue"); val.name = "reveal"; val.outputs[0].default_value = 0.0
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.04; mr.inputs["From Max"].default_value = 0.04
    mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0
    sub = N.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; L(sep.outputs["X"], sub.inputs[0]); L(val.outputs[0], sub.inputs[1])
    L(sub.outputs[0], mr.inputs["Value"])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; L(mr.outputs["Result"], mix.inputs[0])
    mix.inputs[6].default_value = S.lin("#f6efdc"); L(tx.outputs["Color"], mix.inputs[7])
    L(mix.outputs[2], b.inputs["Base Color"])
    return m, val

RIGS = {}
def windshield_rig(name, w=2.2, h=1.9, stand=True):
    """hero prop at local origin, facing -Y: framed glass + sleet sector +
    blade (outside) + lever (inside). Parent root to vehicle / place in room."""
    root = empty(name, (0, 0, 0))
    frame_m = tmat("rig_frame", "rough_wood", "#5a3d28", contrast=0.8, size=0.8, rough=0.8, bump=0.3)
    brass = mat("brass", "#c8a040", 0.35, metal=0.7)
    t = 0.11
    box(name + "_ft", (0, 0, h / 2), (w + t, 0.12, t), frame_m, parent=root)
    box(name + "_fb", (0, 0, -h / 2), (w + t, 0.12, t), frame_m, parent=root)
    box(name + "_fl", (-w / 2, 0, 0), (t, 0.12, h), frame_m, parent=root)
    box(name + "_fr", (w / 2, 0, 0), (t, 0.12, h), frame_m, parent=root)
    box(name + "_snowcap", (0, 0, h / 2 + 0.07), (w + 0.16, 0.2, 0.09), SNOWM, bevel=0.03, parent=root)
    gp = S.plane(name + "_glass", w, h, GLASS, (0, 0.02, 0)); gp.parent = root; gp.location = (0, 0.02, 0)
    piv_z = h / 2 - 0.08
    me = bpy.data.meshes.new(name + "_sleet")
    me.from_pydata([(-w / 2, 0, -h / 2 - piv_z), (w / 2, 0, -h / 2 - piv_z),
                    (w / 2, 0, h / 2 - piv_z), (-w / 2, 0, h / 2 - piv_z)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    sm, val = sleet_mat(name + "_sleetm"); me.materials.append(sm)
    so = bpy.data.objects.new(name + "_sleet", me); sc.collection.objects.link(so)
    so.parent = root; so.location = (0, -0.03, piv_z); so.visible_shadow = False
    blade = empty(name + "_blade", (0, -0.09, piv_z), parent=root)
    bl = h - 0.18
    box(name + "_arm", (0, 0, -bl / 2), (0.045, 0.03, bl), mat("steel", "#3a3f46", 0.4, metal=0.6), parent=blade)
    box(name + "_rubber", (0, 0, -bl + 0.28), (0.62, 0.045, 0.09), mat("rubber", "#17181c", 0.9), parent=blade)
    cyl(name + "_hub", (0, -0.09, piv_z), 0.075, 0.07, brass, parent=root)
    lever = empty(name + "_lever", (-w / 2 + 0.18, -0.22, -h / 2 + 0.22), parent=root)
    box(name + "_larm", (-0.34, 0, 0.10), (0.72, 0.035, 0.045), brass, rot=(0, 0.28, 0), parent=lever)
    knob = sph(name + "_knob", (-0.68, 0, 0.20), 0.085, mat("plumknob", "#7a2e4d", 0.35), parent=lever)
    if stand:
        for sx in (-w / 2 + 0.15, w / 2 - 0.15):
            box(name + "_leg", (sx, 0.05, -(h / 2) - (1.72 - h / 2) / 2 + 0.0), (0.09, 0.09, 1.72 - h / 2 + 0.9), frame_m, parent=root)
        box(name + "_shelf", (0, 0.05, -h / 2 - 0.82), (w * 0.9, 0.5, 0.08), frame_m, parent=root)
    RIGS[name] = dict(root=root, blade=blade, lever=lever, sweep=val, w=w, h=h, ang=-0.78)
    return RIGS[name]

def set_rig(name, ang, cleared=None):
    r = RIGS[name]; r["ang"] = ang
    r["blade"].rotation_euler = (0, -ang, 0)
    r["lever"].rotation_euler = (0, ang * 0.45, 0)
    r["sweep"].outputs[0].default_value = ang if cleared is None else cleared

def knob_world(name):
    """lever knob world pos (grab target) — needs updated matrices"""
    bpy.context.view_layer.update()
    r = RIGS[name]
    return r["lever"].matrix_world @ Vector((-0.68, 0, 0.20))

BLADE_MAX = 0.78
def pull_angle(f, f_ant, f_pull, f_hold_end, f_return_end, start=-BLADE_MAX):
    """anticipation dip -> pull sweep -> hold -> return (glass stays clear)"""
    if f < f_ant: return start, start
    if f < f_pull:  # anticipation: dip opposite 12%
        a = start - 0.1 * smoother((f - f_ant) / max(1, f_pull - f_ant)); return a, start
    if f < f_pull + 9:
        a = (start - 0.1) + (BLADE_MAX - start + 0.1) * smoother((f - f_pull) / 9); return a, a
    if f < f_hold_end:
        a = BLADE_MAX + 0.03 * math.sin((f - f_pull - 9) / 3.0) * math.exp(-(f - f_pull - 9) / 8.0)
        return a, BLADE_MAX
    if f < f_return_end:
        a = BLADE_MAX - 2 * BLADE_MAX * smoother((f - f_hold_end) / max(1, f_return_end - f_hold_end))
        return a, BLADE_MAX
    return -BLADE_MAX, BLADE_MAX

# ---------------------------------------------------------------- SETS (adapted from v1; grey sky, road, parallax)
SET_OBJS = {}
def snapshot_set(name, prev):
    now = list(bpy.data.objects)
    SET_OBJS[name] = [o for o in now if o not in prev]
    return now

def street_ground(cx, snow=True):
    if snow:
        gm = S.ground_mat("snowg%d" % cx, [("white_plaster_rough_01", "#dfe7f2", 3.0, 0.5),
                                           ("gravel_road", "#aebdd2", 2.5, 0.65),
                                           ("dirt_floor", "#7e90aa", 2.0, 0.8)],
                          haze_col="#c3cedd", haze_d=(60, 500, 0.85))
    else:
        gm = S.ground_mat("roadg%d" % cx, [("gravel_road", "#565c64", 2.5, 0.6),
                                           ("dirt_floor", "#666c74", 2.0, 0.7),
                                           ("white_plaster_rough_01", "#98a2ac", 3.0, 0.4)],
                          haze_col="#cfd8e2", haze_d=(60, 500, 0.8))
    S.ground("ground%d" % cx, (64, 100), (64, 60), lambda x, y: 0.0, gm,
             {"g1": lambda x, y: max(0.0, 1.0 - math.hypot(x - cx, y - 4) / 16.0),
              "g2": lambda x, y: max(0.0, 1.0 - math.hypot(x - cx - 6, y - 8) / 12.0)}, center=(cx, 14))
    # road strip + centre dashes (world passes the vehicles -> parallax)
    road_m = tmat("road%d" % cx, "gravel_road", "#4c525a" if not snow else "#8b99ad", contrast=0.7, size=2.0, rough=0.9)
    box("road%d" % cx, (cx, 3.6, 0.012), (64, 7.6, 0.025), road_m)
    dash_m = mat("dash", "#e8e2cc", 0.8)
    for i in range(22):
        box("dash%d_%d" % (cx, i), (cx - 30 + i * 2.9, 3.6, 0.032), (1.5, 0.16, 0.012), dash_m)
    box("kerb%d" % cx, (cx, -0.35, 0.07), (64, 0.5, 0.14), mat("kerb", "#9aa4ae", 0.9))

_prev = list(bpy.data.objects)
street_ground(0, snow=True)
rail_m = mat("railsteel", "#7a828c", 0.3, metal=0.8)
for dy in (-0.75, 0.75):
    box("rail", (0, 6.2 + dy, 0.045), (64, 0.07, 0.09), rail_m)
for i in range(44):
    box("sleeper", (-30 + i * 1.4, 6.2, 0.02), (0.34, 2.1, 0.04), tmat("sleeperw", "rough_wood", "#4a3a2c", size=0.7))
for i, (fx, col, sign) in enumerate([(-11, "#6d7c8c", "HARDWARE"), (-3.7, "#7d5f54", "CAFE"),
                                     (3.7, "#54685e", "BOOKS"), (11, "#5f5470", "HOTEL")]):
    S.facade(fx, 13.5, 7.0, 4.6, col, seed=3 + i, porch=True, name="shop%d" % i)
    box("signboard%d" % i, (fx, 13.28, 5.55), (5.6, 0.08, 0.85), mat("signbd", "#2e2a33", 0.7))
    S.text_mesh(sign, 0.52, (fx, 13.2, 5.55), (math.pi / 2, 0, 0), col="#f2e4c4")
    box("shopsnow%d" % i, (fx, 12.2, 3.62), (7.4, 2.6, 0.12), SNOWM, rot=(math.radians(10), 0, 0))
    # warm shop windows
    for wx in (-2.0, 0.0, 2.0):
        S.plane("shopwin%d" % i, 1.3, 1.7, WARMWIN, (fx + wx, 13.32, 1.45))
for lx in (-9, -3, 3, 9):
    try: S.asset("dl_ph_models/street_lamp_01", (lx, 8.6, 0), 0.3, height=3.6)
    except Exception as e: print("lamp asset skip", e)
    sph("lampglobe", (lx, 8.6, 3.55), 0.16, HEADLAMP)
    point((lx, 8.3, 3.4), 16, "#ffb060", 0.25, "lamp_pt", "street")
for tx in (-9, 9.5, -14, 14):
    try: S.asset("dl_ph_models/dead_tree_trunk", (tx, 10.5, 0), tx, height=4.2)
    except Exception as e: print("tree asset skip", e)
for i, (bx, by, s) in enumerate([(-5.5, 7.9, 1.4), (5.8, 8.0, 1.7), (-3.2, -1.6, 1.1), (4.6, -1.8, 1.3),
                                 (-8.5, -1.4, 1.5), (8.8, -1.5, 1.2)]):
    o = sph("snowbank%d" % i, (bx, by, -s * 0.55), s, SNOWM, scale=(1.4, 1.0, 0.62))
# telegraph poles (parallax layer)
for i, px in enumerate(range(-18, 19, 6)):
    cyl("pole%d" % i, (px, 9.8, 2.6), 0.07, 5.2, tmat("polew", "rough_wood", "#4a3a2c", size=0.8), rot=(0, 0, 0))
    box("polearm%d" % i, (px, 9.8, 4.9), (1.5, 0.06, 0.08), INK)
_prev = snapshot_set("street", _prev)

# ---------------------------------------------------------------- interior shell x=60, redressed
IX = 60
floor_m = tmat("floorw", "weathered_planks", "#8a6a4a", contrast=0.8, size=1.6, rough=0.85, bump=0.3)
wall_m = tmat("wallp", "white_plaster_rough_01", "#d8cbb2", contrast=0.55, size=2.2, rough=0.95, bump=0.25)
box("floor", (IX, 4.5, -0.05), (13, 11, 0.1), floor_m)
box("backwall", (IX, 9.6, 3.0), (13, 0.25, 6.0), wall_m)
box("ceiling", (IX, 4.5, 4.55), (13, 11, 0.2), tmat("ceilw", "white_plaster_rough_01", "#cbbca2", size=2.2))
box("leftwall", (IX - 6.4, 4.5, 3.0), (0.25, 11, 6.0), wall_m)
box("rightwall", (IX + 6.4, 4.5, 3.0), (0.25, 11, 6.0), wall_m)
S.plane("win_glow", 2.2, 3.0, mat("winglow", "#dfe8f4", 0.4, emit=1.0), (IX - 3.6, 9.44, 2.3))
for dx in (-1.14, 0, 1.14): box("win_mull", (IX - 3.6 + dx, 9.42, 2.3), (0.09, 0.06, 3.1), INK)
box("win_sill", (IX - 3.6, 9.42, 0.78), (2.5, 0.1, 0.1), INK)
# storm window right (patent shelf, shot 23)
S.plane("stormwin", 2.0, 2.6, mat("stormglow", "#aebdd2", 0.4, emit=0.7), (IX + 3.9, 9.44, 2.35))
for dx in (-1.02, 0, 1.02): box("storm_mull", (IX + 3.9 + dx, 9.42, 2.35), (0.09, 0.06, 2.7), INK)
point((IX - 3.4, 8.4, 2.6), 150, "#ffd8a0", 0.5, "win_pt", "interior")
point((IX + 1.5, 3.2, 2.9), 95, "#ffb060", 0.3, "room_pt", "interior")
point((IX - 1.0, 0.8, 2.4), 55, "#ffcf9a", 0.3, "front_pt", "interior")
GROUPS = {"home": [], "work": [], "patent": [], "company": [], "shelf": []}
def gbox(group, name, loc, size, mat_, **kw):
    o = box(name, loc, size, mat_, **kw); GROUPS[group].append(o); return o
desk_m = tmat("deskw", "lacquered_cherry_wood", "#7a4a30", contrast=0.75, size=1.0, rough=0.6)
gbox("home", "desk_top", (IX - 0.6, 4.6, 0.98), (2.6, 1.15, 0.09), desk_m)
for dx in (-1.15, 1.15):
    for dy in (-0.45, 0.45): gbox("home", "desk_leg", (IX - 0.6 + dx, 4.6 + dy, 0.48), (0.09, 0.09, 0.96), desk_m)
try:
    lamp_o = S.asset("Lantern_01", (IX - 1.9, 4.9, 1.02), 0.4, height=0.42); GROUPS["home"].append(lamp_o)
except Exception as e: print("lantern skip", e)
point((IX - 1.9, 4.6, 1.5), 34, "#ffb060", 0.15, "desk_pt", "interior")
# stove (home/work) with pipe
gbox("home", "stove", (IX - 4.6, 6.8, 0.55), (0.9, 0.9, 1.1), mat("stoveiron", "#2c2c30", 0.5, metal=0.4))
cyl("stovepipe", (IX - 4.6, 6.8, 2.6), 0.13, 3.2, mat("stoveiron", "#2c2c30", 0.5, metal=0.4), rot=(0, 0, 0))
GROUPS["home"].append(bpy.context.active_object)
sph("stoveglow", (IX - 4.6, 6.32, 0.55), 0.16, mat("fireglow", "#ff9a40", 0.4, emit=2.0), scale=(1, 0.4, 1))
GROUPS["home"].append(bpy.context.active_object)
gbox("work", "bench_top", (IX - 1.6, 5.2, 0.95), (3.2, 1.2, 0.1), tmat("benchw", "rough_wood", "#8a6242", size=1.0))
for dx in (-1.45, 1.45):
    for dy in (-0.5, 0.5): gbox("work", "bench_leg", (IX - 1.6 + dx, 5.2 + dy, 0.47), (0.11, 0.11, 0.95), desk_m)
for i, (ax, ay, ah) in enumerate([(IX - 3.9, 6.6, 0.7), (IX - 3.1, 6.8, 0.55), (IX + 3.6, 6.4, 0.8)]):
    try: GROUPS["work"].append(S.asset("dl_ph_models/wooden_crate_01", (ax, ay, 0), i * 0.5, height=ah))
    except Exception as e: print("crate skip", e)
try: GROUPS["work"].append(S.asset("barrel_03", (IX + 4.5, 5.8, 0), 0.7, height=0.9))
except Exception as e: print("barrel skip", e)
try: GROUPS["work"].append(S.asset("painted_wooden_stool", (IX - 0.4, 3.4, 0), 0.2, height=0.55))
except Exception as e: print("stool skip", e)
gbox("work", "vice", (IX - 2.9, 4.85, 1.12), (0.42, 0.3, 0.26), mat("steel", "#3a3f46", 0.4, metal=0.6))
for i in range(5):
    gbox("work", "tool%d" % i, (IX - 2.1 + i * 0.42, 5.5, 1.04), (0.3, 0.05, 0.04),
         mat("steel", "#3a3f46", 0.4, metal=0.6), rot=(0, 0, 0.4 * i))
# hanging tools sway (animated in pose_frame)
HANGTOOLS = []
for i in range(4):
    o = gbox("work", "hangtool%d" % i, (IX + 1.2 + i * 0.55, 9.35, 2.5), (0.07, 0.05, 0.85),
             mat("steel", "#3a3f46", 0.4, metal=0.6))
    HANGTOOLS.append(o)
gbox("patent", "counter", (IX, 5.6, 0.62), (4.6, 0.9, 1.24), desk_m)
gbox("patent", "counter_top", (IX, 5.6, 1.28), (4.9, 1.1, 0.08), tmat("counterw", "lacquered_cherry_wood", "#9a6a42", size=1.0))
for r_ in range(3):
    for c_ in range(7):
        gbox("patent", "pigeon", (IX + 2.0 + c_ * 0.52, 9.3, 1.5 + r_ * 0.62), (0.46, 0.3, 0.54),
             tmat("pigeonw", "rough_wood", "#7a5a3e", size=0.6))
        if (r_ * 7 + c_) % 3 == 0:
            o = cyl("roll", (IX + 2.0 + c_ * 0.52, 9.1, 1.5 + r_ * 0.62), 0.09, 0.34,
                    mat("paperw", "#f2ead6", 0.9), rot=(math.pi / 2, 0, 0))
            GROUPS["patent"].append(o)
# wall clock + pendulum (patent office)
cyl("clock", (IX - 3.4, 9.42, 3.5), 0.42, 0.07, mat("paperw", "#f2ead6", 0.8))
GROUPS["patent"].append(bpy.context.active_object)
PENDULUM = box("pendulum", (IX - 3.4, 9.4, 2.95), (0.05, 0.04, 0.7), mat("brass", "#c8a040", 0.35, metal=0.7))
GROUPS["patent"].append(PENDULUM)
gbox("company", "longdesk", (IX + 0.6, 5.9, 0.66), (5.2, 1.0, 1.32), desk_m)
gbox("company", "longdesk_top", (IX + 0.6, 5.9, 1.36), (5.5, 1.2, 0.08), desk_m)
SHELF_TYRES = []
for sh in range(2):
    gbox("company", "shelf%d" % sh, (IX + 3.4, 9.25, 1.7 + sh * 1.05), (4.6, 0.35, 0.07), desk_m)
    for i in range(4):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.34, minor_radius=0.13,
                                         location=(IX + 1.7 + i * 1.1, 9.2, 2.12 + sh * 1.05))
        o = bpy.context.active_object; o.name = "tyre"; o.data.materials.append(mat("rubber", "#17181c", 0.9))
        GROUPS["company"].append(o); SHELF_TYRES.append(o)
sign_o = S.text_mesh("MOTOR PARTS", 0.62, (IX - 0.6, 9.4, 3.65), (math.pi / 2, 0, 0), col="#3a2c1c")
GROUPS["company"].append(sign_o)
gbox("company", "signbd2", (IX - 0.6, 9.48, 3.65), (4.4, 0.06, 0.95), mat("signbd2m", "#e8dcc0", 0.8))
# patent shelf by storm window (shot 23)
gbox("shelf", "pshelf", (IX + 2.2, 8.6, 1.35), (2.2, 0.5, 0.07), desk_m)
gbox("shelf", "pshelf2", (IX + 2.2, 8.6, 2.3), (2.2, 0.5, 0.07), desk_m)
for i in range(3):
    gbox("shelf", "shelfbook%d" % i, (IX + 1.5 + i * 0.3, 8.6, 1.62), (0.2, 0.34, 0.48),
         mat("book%d" % i, ["#6a3a3a", "#3a4a6a", "#4a6a4a"][i], 0.8))
_prev = snapshot_set("interior", _prev)

# ---------------------------------------------------------------- modern street x=-60
MX = -60
street_ground(MX, snow=False)
for i, (fx, col, sign) in enumerate([(-11, "#aebac6", "CAFE"), (-3.7, "#bcae9e", "SHOP"),
                                     (3.7, "#9cb4aa", "GARAGE"), (11, "#b2a6c0", "HOTEL")]):
    S.facade(MX + fx, 13.5, 7.0, 4.6, col, seed=13 + i, porch=False, name="mshop%d" % i)
    box("msignboard%d" % i, (MX + fx, 13.28, 5.55), (5.6, 0.08, 0.85), mat("msignbd", "#24303c", 0.7))
    S.text_mesh(sign, 0.52, (MX + fx, 13.2, 5.55), (math.pi / 2, 0, 0), col="#ffffff")
    for wx in (-2.0, 0.0, 2.0):
        S.plane("mshopwin%d" % i, 1.3, 1.7, mat("mwinglass", "#8fb8d4", 0.15, emit=0.35), (MX + fx + wx, 13.32, 1.45))
for lx in (-9, -3, 3, 9):
    try: S.asset("dl_ph_models/street_lamp_01", (MX + lx, 8.6, 0), 0.3, height=3.6)
    except Exception as e: print("lamp skip", e)
    sph("mlampglobe", (MX + lx, 8.6, 3.55), 0.16, HEADLAMP)
# traffic light (animated colour spheres)
cyl("tlpole", (MX + 5.6, 7.6, 1.7), 0.06, 3.4, INK, rot=(0, 0, 0))
box("tlbox", (MX + 5.6, 7.6, 3.55), (0.34, 0.24, 0.95), INK)
TL = {}
for nm, col, dz in (("red", "#e83a30", 0.3), ("amber", "#f2b81e", 0.0), ("green", "#3ac85e", -0.3)):
    TL[nm] = sph("tl_" + nm, (MX + 5.6, 7.44, 3.55 + dz), 0.11, mat("tl_" + nm, col, 0.4, emit=0.25))
_prev = snapshot_set("modern", _prev)
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type == "POINT": o.data.use_shadow = False

# ---------------------------------------------------------------- vehicles (proper, wheels turn, character inside)
VEHICLES = []   # dict(root, wheels=[(pivot,r)], set, wiper=(pivot,sweep_val)|None, x0)
def make_wheel(name, parent, loc, r, tyre_col="#17181c", hub_col="#c8a040", spokes=True, width=0.13):
    piv = empty(name + "_piv", loc, parent=parent)
    cyl(name + "_tyre", (0, 0, 0), r, width, mat("tyre" + tyre_col, tyre_col, 0.9), parent=piv)
    cyl(name + "_hub", (0, -width * 0.55, 0), r * 0.34, width * 0.5, mat("hub" + hub_col, hub_col, 0.35, metal=0.6), parent=piv)
    if spokes:
        for i in range(3):
            box(name + "_spoke", (0, -width * 0.52, 0), (r * 1.72, 0.03, r * 0.11),
                mat("spoke" + hub_col, hub_col, 0.5, metal=0.4), rot=(0, i * math.pi / 3, 0), parent=piv)
    return piv

def car_wiper(name, parent, loc, w, h):
    """windshield pane facing -Y with sleet sector + sweeping blade (modern cars)"""
    root = empty(name, loc, parent=parent)
    gp = S.plane(name + "_glass", w, h, GLASS, (0, 0.01, 0))
    gp.parent = root; gp.location = (0, 0.01, 0)
    piv_z = h / 2 - 0.04
    me = bpy.data.meshes.new(name + "_sleet")
    me.from_pydata([(-w / 2, 0, -h / 2 - piv_z), (w / 2, 0, -h / 2 - piv_z),
                    (w / 2, 0, h / 2 - piv_z), (-w / 2, 0, h / 2 - piv_z)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    sm, val = sleet_mat(name + "_sleetm"); me.materials.append(sm)
    so = bpy.data.objects.new(name + "_sleet", me); sc.collection.objects.link(so)
    so.parent = root; so.location = (0, -0.015, piv_z); so.visible_shadow = False
    blade = empty(name + "_blade", (0, -0.045, piv_z), parent=root)
    bl = h - 0.08
    box(name + "_arm", (0, 0, -bl / 2), (0.03, 0.02, bl), INK, parent=blade)
    box(name + "_rubber", (0, 0, -bl + 0.16), (w * 0.42, 0.03, 0.055), INK, parent=blade)
    box(name + "_frame", (0, 0.02, h / 2 + 0.03), (w + 0.08, 0.05, 0.06), INK, parent=root)
    box(name + "_frameb", (0, 0.02, -h / 2 - 0.03), (w + 0.08, 0.05, 0.06), INK, parent=root)
    return blade, val

def make_streetcar():
    root = empty("streetcar", (0, 6.2, 0))
    green = tmat("tram_green", "weathered_plank_siding", "#2e5c4a", contrast=0.75, size=1.4, rough=0.8, bump=0.3)
    cream = tmat("tram_cream", "weathered_planks", "#e8dcc0", contrast=0.7, size=1.2, rough=0.85)
    # lower body + interior back + bench (cutaway window band: passengers INSIDE, visible)
    box("tram_low", (-0.4, 0, 1.02), (8.6, 2.3, 1.1), green, bevel=0.05, parent=root)
    box("tram_back", (-0.4, 1.02, 2.05), (8.6, 0.14, 1.15), tmat("tram_in", "weathered_planks", "#7a5a3e", size=1.0), parent=root)
    box("tram_bench", (-1.6, 0.55, 0.98), (5.6, 0.55, 0.12), tmat("benchw2", "rough_wood", "#8a6242", size=1.0), parent=root)
    box("tram_benchback", (-1.6, 0.85, 1.35), (5.6, 0.1, 0.7), tmat("benchw2", "rough_wood", "#8a6242", size=1.0), parent=root)
    for i in range(7):  # window pillars (open band between)
        box("tram_pillar%d" % i, (-4.35 + i * 1.32, -1.08, 2.05), (0.17, 0.14, 1.15), cream, parent=root)
    box("tram_rail_t", (-0.4, -1.08, 2.62), (8.6, 0.14, 0.16), cream, parent=root)
    box("tram_rail_b", (-0.4, -1.08, 1.52), (8.6, 0.14, 0.14), cream, parent=root)
    box("tram_end_l", (-4.68, 0, 2.05), (0.14, 2.3, 1.15), cream, parent=root)
    box("tram_roof", (-0.4, 0, 2.86), (9.0, 2.65, 0.3), mat("tramroof", "#3a3f46", 0.7), bevel=0.1, parent=root)
    box("tram_snow", (-0.4, 0, 3.06), (8.8, 2.45, 0.13), SNOWM, bevel=0.05, parent=root)
    box("tram_skirt", (-0.4, 0, 0.34), (8.2, 2.0, 0.45), mat("tramdark", "#22262c", 0.8), parent=root)
    # front platform (right end): floor, railing, controls, headlamp
    box("tram_plat", (4.15, -0.2, 0.62), (1.1, 1.9, 0.14), tmat("platw", "rough_wood", "#6a5138", size=0.8), parent=root)
    for i in range(4):
        cyl("tram_railpost", (4.62, -1.05 + i * 0.58, 1.12), 0.03, 0.95, mat("brass", "#c8a040", 0.35, metal=0.7), rot=(0, 0, 0), parent=root)
    box("tram_railbar", (4.62, -0.2, 1.6), (0.05, 1.9, 0.05), mat("brass", "#c8a040", 0.35, metal=0.7), parent=root)
    box("tram_ctrl", (3.55, 0.55, 1.15), (0.5, 0.45, 1.05), mat("tramdark", "#22262c", 0.8), parent=root)
    sph("tram_lamp", (4.78, -0.2, 2.2), 0.19, HEADLAMP, parent=root)
    cyl("tram_lampcup", (4.66, -0.2, 2.2), 0.22, 0.16, mat("brass", "#c8a040", 0.35, metal=0.7), rot=(0, 0, math.pi / 2), parent=root)
    box("trolley", (0.4, 0, 3.75), (0.05, 0.05, 1.7), INK, rot=(0, 0.45, 0), parent=root)
    sph("trolley_spark", (0.78, 0, 4.55), 0.05, mat("spark", "#bfe0ff", 0.3, emit=3.0), parent=root)
    txt = S.text_mesh("CITY LINE", 0.34, (0, 0, 0), (math.pi / 2, 0, 0), col="#f2e4c4")
    txt.parent = root; txt.location = (-1.6, -1.18, 1.02)
    wheels = []
    for wx in (-3.4, -1.6, 1.8, 3.6):
        wheels.append((make_wheel("tram_wheel", root, (wx, -0.95, 0.44), 0.44, hub_col="#5a626c"), 0.44))
        cyl("tram_axle", (wx, 0, 0.44), 0.07, 1.9, INK, parent=root)
    rig = windshield_rig("street", w=1.9, h=1.7, stand=False)
    rig["root"].parent = root; rig["root"].location = (3.62, -0.72, 1.92)
    pt = point((0, 0, 0), 22, "#ffb060", 0.4, "tram_pt", "street"); pt.parent = root; pt.location = (-0.6, 0.2, 2.3)
    v = dict(root=root, wheels=wheels, set="street", wiper=None, name="streetcar")
    VEHICLES.append(v); return v

def make_early_car(name, col):
    root = empty(name, (0, 2.4, 0))
    body = tmat(name + "b", "rusty_metal_04", col, contrast=0.65, size=1.0, rough=0.6)
    dark = mat(name + "dark", "#22262c", 0.8)
    box(name + "_body", (0, 0, 0.82), (3.5, 1.55, 0.8), body, bevel=0.14, parent=root)
    box(name + "_hood", (1.35, 0, 1.12), (1.15, 1.3, 0.42), body, bevel=0.12, parent=root)
    box(name + "_grille", (1.95, 0, 0.95), (0.14, 0.95, 0.75), mat("grille", "#3a3f46", 0.4, metal=0.6), bevel=0.04, parent=root)
    # cabin: pillars + roof, open window band, driver INSIDE
    box(name + "_cabback", (-0.55, 0.68, 1.62), (1.7, 0.12, 0.95), body, parent=root)
    box(name + "_cabfloor", (-0.55, 0, 1.18), (1.8, 1.45, 0.1), dark, parent=root)
    box(name + "_seat", (-0.85, 0.25, 1.32), (0.55, 1.1, 0.14), tmat("seatleather", "rough_wood", "#5a3a2a", size=0.7), parent=root)
    for px in (-1.38, 0.28):
        box(name + "_pillar", (px, -0.7, 1.68), (0.13, 0.12, 1.0), body, parent=root)
        box(name + "_pillar_b", (px, 0.7, 1.68), (0.13, 0.12, 1.0), body, parent=root)
    box(name + "_roof", (-0.55, 0, 2.24), (2.0, 1.65, 0.13), mat("ecroof", "#2a2c30", 0.8), bevel=0.05, parent=root)
    box(name + "_snow", (-0.55, 0, 2.34), (1.9, 1.55, 0.08), SNOWM, bevel=0.03, parent=root)
    # frosted windshield facing camera (readable story pane) + side window frame
    S.plane(name + "_frost", 0.95, 0.78, S.image_mat(name + "_fm", os.path.join(HERE, "tex", "frost.png"), 0.9, emit=0.22),
            (0, 0, 0)).parent = root
    frost = bpy.data.objects[name + "_frost"]; frost.location = (0.18, -0.74, 1.72)
    box(name + "_winframe", (0.18, -0.76, 2.14), (1.1, 0.05, 0.07), INK, parent=root)
    # openable side window (animated glass, shots 10-11): thin pane that slides down
    win = S.plane(name + "_sidewin", 1.3, 0.72, GLASS, (0, 0, 0)); win.parent = root; win.location = (-0.55, -0.78, 1.72)
    for hx in (1.85,):
        for hy in (-0.62, 0.62):
            sph(name + "_lamp", (hx, hy, 1.28), 0.14, HEADLAMP, parent=root)
            cyl(name + "_lampcup", (hx - 0.1, hy, 1.28), 0.16, 0.14, mat("brass", "#c8a040", 0.35, metal=0.7), rot=(0, 0, math.pi / 2), parent=root)
    box(name + "_board", (0, -0.88, 0.48), (2.6, 0.3, 0.07), dark, parent=root)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.34, minor_radius=0.12, location=(-1.85, 0, 1.0), rotation=(0, math.pi / 2, 0))
    spare = bpy.context.active_object; spare.name = name + "_spare"; spare.data.materials.append(mat("rubber", "#17181c", 0.9)); spare.parent = root
    wheels = []
    for wx in (-1.25, 1.3):
        wheels.append((make_wheel(name + "_wh", root, (wx, -0.8, 0.44), 0.44), 0.44))
        sph(name + "_fender", (wx, -0.8, 0.62), 0.55, body, scale=(1.15, 0.32, 0.62), parent=root)
    v = dict(root=root, wheels=wheels, set="street", wiper=None, name=name, sidewin=win)
    VEHICLES.append(v); return v

def make_modern_car(name, col, s=1.0):
    root = empty(name, (MX, 3.0, 0))
    body = mat(name + "paint", col, 0.26, metal=0.25)
    box(name + "_body", (0, 0, 0.6 * s), (4.0 * s, 1.78 * s, 0.72 * s), body, bevel=0.2 * s, parent=root)
    box(name + "_nose", (1.85 * s, 0, 0.52 * s), (0.55 * s, 1.6 * s, 0.5 * s), body, bevel=0.18 * s, parent=root)
    box(name + "_cabback", (-0.25 * s, 0.74 * s, 1.24 * s), (2.1 * s, 0.12, 0.72 * s), mat("carglass", "#22303e", 0.12, metal=0.3), parent=root)
    box(name + "_seat", (-0.55 * s, 0.15 * s, 0.92 * s), (0.6 * s, 1.3 * s, 0.16), mat("mseat", "#3a4048", 0.85), parent=root)
    for px in (-1.28, 0.78):
        box(name + "_pillar", (px * s, -0.82 * s, 1.26 * s), (0.14, 0.12, 0.78 * s), body, parent=root)
    box(name + "_roof", (-0.25 * s, 0, 1.68 * s), (2.25 * s, 1.66 * s, 0.11), body, bevel=0.05, parent=root)
    blade, sweep = car_wiper(name + "_ws", root, (0.28 * s, -0.86 * s, 1.27 * s), 1.18 * s, 0.68 * s)
    for hx in (2.08,):
        for hy in (-0.58, 0.58):
            sph(name + "_lamp", (hx * s, hy * s, 0.62 * s), 0.13 * s, HEADLAMP, scale=(0.6, 1, 0.8), parent=root)
    box(name + "_grille", (2.12 * s, 0, 0.5 * s), (0.1, 0.95 * s, 0.3 * s), mat("mgrille", "#2c343c", 0.35, metal=0.6), bevel=0.04, parent=root)
    box(name + "_bumper_f", (2.18 * s, 0, 0.3 * s), (0.16, 1.7 * s, 0.16), mat("bumper", "#c8ccd2", 0.3, metal=0.7), bevel=0.05, parent=root)
    box(name + "_bumper_r", (-2.08 * s, 0, 0.32 * s), (0.16, 1.7 * s, 0.16), mat("bumper", "#c8ccd2", 0.3, metal=0.7), bevel=0.05, parent=root)
    sph(name + "_mirror", (0.85 * s, -0.98 * s, 1.32 * s), 0.09 * s, body, scale=(1, 0.5, 0.8), parent=root)
    wheels = []
    for wx in (-1.35, 1.4):
        wheels.append((make_wheel(name + "_wh", root, (wx * s, -0.86 * s, 0.38 * s), 0.38 * s,
                                  hub_col="#d4d8de", width=0.17), 0.38 * s))
    v = dict(root=root, wheels=wheels, set="modern", wiper=(blade, sweep), name=name, s=s)
    VEHICLES.append(v); return v

STREETCAR = make_streetcar()
EARLY1 = make_early_car("early1", "#5a4040")
EARLY2 = make_early_car("early2", "#3c4c5a")
EARLY3 = make_early_car("early3", "#4a5240")
MCARS = [make_modern_car("mcar0", "#c83a30", 1.0), make_modern_car("mcar1", "#2a6ac8", 1.08),
         make_modern_car("mcar2", "#e8b81e", 0.95), make_modern_car("mcar3", "#3aa85e", 1.15)]
DEMO = windshield_rig("demo", w=2.0, h=1.7, stand=True)
DEMO["root"].location = (IX + 1.9, 3.1, 1.72)
# cabin side-window insert pane (shot 07) mounted on streetcar side
CABWIN_M, CABWIN_FOG, CABWIN_R = fog_mat("cabwin_fog")
cabwin = S.plane("cabwin", 1.5, 1.05, CABWIN_M, (0, 0, 0))
cabwin.parent = STREETCAR["root"]; cabwin.location = (-2.6, -1.16, 2.05); cabwin.visible_shadow = False
box("cabwin_frame_t", (-2.6, -1.18, 2.6), (1.62, 0.06, 0.08), INK, parent=STREETCAR["root"])
box("cabwin_frame_b", (-2.6, -1.18, 1.5), (1.62, 0.06, 0.08), INK, parent=STREETCAR["root"])

# ---------------------------------------------------------------- hand props (paths defined per shot; hands grab them)
PROPS = {}
def prop_root(name, set_name):
    r = empty(name, (0, 0, -5)); PROPS[name] = dict(root=r, set=set_name); return r
# scraper (driver)
r = prop_root("scraper", "street")
box("scraper_blade", (0, 0, 0.1), (0.3, 0.03, 0.16), mat("steel", "#3a3f46", 0.4, metal=0.6), parent=r)
cyl("scraper_grip", (0, 0, -0.08), 0.035, 0.2, tmat("gripw", "rough_wood", "#8a6242", size=0.5), rot=(0, 0, 0), parent=r)
# pencil / hammer / stamp / bucket / ledger / newspaper / parcel / purse / coin / sketch / patent / model rig parts
r = prop_root("pencil", "interior")
cyl("pencil_body", (0, 0, 0), 0.022, 0.42, mat("pencily", "#e8b81e", 0.6), rot=(0, 1.1, 0), parent=r)
r = prop_root("hammer", "interior")
cyl("hammer_grip", (0, 0, -0.12), 0.03, 0.44, tmat("gripw", "rough_wood", "#8a6242", size=0.5), rot=(0, 0, 0), parent=r)
box("hammer_head", (0, 0, 0.16), (0.3, 0.09, 0.11), mat("steel", "#3a3f46", 0.4, metal=0.6), parent=r)
r = prop_root("stamp", "interior")
box("stamp_base", (0, 0, -0.14), (0.34, 0.24, 0.09), mat("stampwood", "#5a3d28", 0.7), parent=r)
cyl("stamp_grip", (0, 0, 0.05), 0.045, 0.26, mat("stampwood", "#5a3d28", 0.7), rot=(0, 0, 0), parent=r)
sph("stamp_knob", (0, 0, 0.2), 0.075, mat("stampwood", "#5a3d28", 0.7), parent=r)
r = prop_root("bucket", "interior")
cyl("bucket_body", (0, 0, 0), 0.24, 0.36, mat("bucketm", "#7a828c", 0.4, metal=0.6), rot=(0, 0, 0), parent=r)
cyl("bucket_sleet", (0, 0, 0.17), 0.21, 0.04, mat("sleetfill", "#dfeaf6", 0.9, emit=0.15), rot=(0, 0, 0), parent=r)
r = prop_root("ledger", "interior")
box("ledger_book", (0, 0, 0), (0.5, 0.07, 0.68), mat("ledgerc", "#4a2e3a", 0.8), bevel=0.02, parent=r)
box("ledger_pages", (0.02, -0.045, 0), (0.44, 0.02, 0.62), mat("paperw", "#f2ead6", 0.9), parent=r)
r = prop_root("newspaper", "street")
box("news_sheet", (0, 0, 0), (0.72, 0.02, 0.52), mat("newsp", "#e8e2d2", 0.9), parent=r)
box("news_head", (0, -0.015, 0.16), (0.6, 0.01, 0.12), mat("newsink", "#3a3a42", 0.9), parent=r)
r = prop_root("parcel", "street")
box("parcel_box", (0, 0, 0), (0.46, 0.34, 0.36), tmat("parcelw", "rough_wood", "#a8845e", size=0.6), bevel=0.02, parent=r)
box("parcel_string", (0, 0, 0.01), (0.48, 0.36, 0.05), mat("stringm", "#5a4632", 0.9), parent=r)
r = prop_root("purse", "modern")
sph("purse_body", (0, 0, -0.1), 0.17, mat("pursec", "#4a2e4a", 0.6), scale=(1.15, 0.7, 1.25), parent=r)
box("purse_clasp", (0, 0, 0.1), (0.2, 0.06, 0.05), mat("brass", "#c8a040", 0.35, metal=0.7), parent=r)
r = prop_root("coin", "modern")
cyl("coin_disc", (0, 0, 0), 0.075, 0.02, mat("coinm", "#e8c84a", 0.3, metal=0.8), rot=(math.pi / 2, 0, 0), parent=r)
# sketch paper (reveal shader) + model windshield on desk (shot 14)
SKETCH_M, SKETCH_REVEAL = reveal_mat("sketchm", os.path.join(HERE, "tex", "sketch.png"))
sketch_paper = S.plane("sketch_paper", 1.05, 1.3, SKETCH_M, (IX + 0.55, 4.15, 1.52), rot=(math.radians(-14), 0, 0))
MODEL = windshield_rig("model", w=1.15, h=0.95, stand=True)
MODEL["root"].location = (IX + 1.55, 4.35, 1.55); MODEL["root"].scale = (0.72, 0.72, 0.72)
# patent documents
patent_big = S.plane("patent_big", 1.15, 1.44, S.image_mat("patentm", os.path.join(HERE, "tex", "patent.png"), 0.85, emit=0.12),
                     (IX + 0.35, 5.05, 1.45), rot=(math.radians(-14), 0, 0))
patent_shelf = S.plane("patent_shelf", 0.95, 1.19, S.image_mat("patentm2", os.path.join(HERE, "tex", "patent.png"), 0.85, emit=0.1),
                       (IX + 2.45, 8.45, 1.98), rot=(math.radians(-8), 0, 0))
patent_exp = S.plane("patent_exp", 0.95, 1.19, S.image_mat("patexpm", os.path.join(HERE, "tex", "patent_expired.png"), 0.85, emit=0.12),
                     (MX + 1.5, 0.75, 1.22), rot=(math.radians(-10), 0, 0))
try: S.asset("dl_ph_models/wooden_crate_01", (MX + 1.5, 1.0, 0), 0.2, height=0.72)
except Exception as e: print("crate skip", e)
# cobweb strands + spider (shot 23)
WEB = []
for i in range(5):
    o = cyl("web%d" % i, (IX + 2.9, 8.4, 2.45), 0.006, 0.85, mat("webm", "#e8ecf2", 0.9),
            rot=(0, 0.5 + i * 0.42, 0))
    WEB.append(o)
SPIDER = sph("spider", (IX + 3.15, 8.35, 2.3), 0.055, INK, scale=(1, 0.8, 0.9))
cyl("spider_thread", (IX + 3.15, 8.35, 2.75), 0.004, 0.9, mat("webm", "#e8ecf2", 0.9), rot=(0, 0, 0))
SPIDER_THREAD = bpy.context.active_object
# rolling tyre (shot 22 payoff)
bpy.ops.mesh.primitive_torus_add(major_radius=0.34, minor_radius=0.13, location=(IX + 3.4, 5.2, 0.47))
ROLL_TYRE = bpy.context.active_object; ROLL_TYRE.name = "roll_tyre"
ROLL_TYRE.data.materials.append(mat("rubber", "#17181c", 0.9))
# ice chips (shot 05/08): small white tetra-ish spheres cycling off the glass
CHIPS = []
for i in range(14):
    CHIPS.append(sph("chip%d" % i, (0, 0, -5), 0.028, mat("chipm", "#eef4fc", 0.6, emit=0.25)))
# sleet spray droplets (shot 18 bucket splash)
SPRAY = []
for i in range(18):
    SPRAY.append(sph("spray%d" % i, (0, 0, -5), 0.03, mat("spraym", "#e4eef8", 0.6, emit=0.2)))

# snowfall: two depth layers, wind drift, wrap (never pops within frame area)
def make_snow(name, n, seed, rlo, rhi, area=(-16, 16, -2, 14, 0, 7.5)):
    rng = random.Random(seed)
    pts = [(rng.uniform(area[0], area[1]), rng.uniform(area[2], area[3]), rng.uniform(area[4], area[5])) for _ in range(n)]
    me = S.chunk_mesh(name, pts, [rng.uniform(rlo, rhi) for _ in pts])
    me.materials.append(mat("snowflake", "#ffffff", 0.9, emit=0.32))
    return me
SNOW_MESH_A = make_snow("snowfall_a", 650, 5, 0.009, 0.022)
SNOW_MESH_B = make_snow("snowfall_b", 500, 9, 0.014, 0.03)
SNOW_OBJS = []
for cx, set_name in ((0, "street"), (MX, "modern")):
    for mesh, layer in ((SNOW_MESH_A, "a"), (SNOW_MESH_B, "b")):
        o = bpy.data.objects.new("snowfall_%s_%s" % (set_name, layer), mesh)
        sc.collection.objects.link(o); o.location = (cx, 0, 0); o.visible_shadow = False
        SNOW_OBJS.append((o, cx, set_name, layer))
# breath puffs
PUFFS = []
for i in range(4):
    m = bpy.data.materials.new("puff%d" % i); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = S.lin("#eef4fc"); b.inputs["Alpha"].default_value = 0.0
    b.inputs["Roughness"].default_value = 1.0
    o = sph("puff%d" % i, (0, 0, -5), 0.09, m, scale=(1.3, 0.7, 0.9))
    o.visible_shadow = False
    PUFFS.append((o, b))
S.one_shadow_check()
print("set built %.1fs objects=%d" % (time.time() - t0, len(bpy.data.objects)), flush=True)

# ---------------------------------------------------------------- cast: kit toonrig, pose-to-pose
CAST = {  # name: (role, height m, seed) — distinct blink/sway seeds, never in sync
    "heroine": ("heroine", 1.78, 21), "heroine_old": ("heroine_old", 1.74, 31),
    "driver": ("driver", 1.85, 22), "driver2": ("driver2", 1.80, 27),
    "maker": ("maker", 1.80, 23), "company_a": ("company_a", 1.82, 24),
    "company_b": ("company_b", 1.95, 25), "clerk": ("clerk", 1.75, 26),
    "extra0": ("extra0", 1.72, 41), "extra1": ("extra1", 1.80, 42),
    "extra2": ("extra2", 1.74, 43), "extra3": ("extra3", 1.66, 44),
    "child": ("child", 1.18, 45),
    "modern0": ("modern0", 1.80, 61), "modern1": ("modern1", 1.86, 62), "modern2": ("modern2", 1.74, 63),
}
SHOTS = [  # (start, end, name, set, group, light, weather) plan frames f0-f1526
    (0, 33, "01_lever", "street", None, "cold", "light"),
    (34, 74, "02_clean", "street", None, "cold", "light"),
    (75, 143, "03_ride", "street", None, "cold", "light"),
    (144, 183, "04_stopping", "street", None, "cold", "heavy"),
    (184, 223, "05_scraping", "street", None, "cold", "heavy"),
    (224, 252, "06_shiver", "street", None, "cold", "light"),
    (253, 295, "07_fogged", "street", None, "cold", "light"),
    (296, 364, "08_thought", "street", None, "cold", "light"),
    (365, 430, "09_nowipers", "street", None, "cold", "light"),
    (431, 467, "10_windows", "street", None, "storm", "heavy"),
    (468, 516, "11_storms", "street", None, "storm", "heavy"),
    (517, 546, "12_home", "interior", "home", "warm", "none"),
    (547, 581, "13_sketch", "interior", "home", "warm", "none"),
    (582, 643, "14_handle", "interior", "home", "warm", "none"),
    (644, 673, "15_maker", "interior", "work", "warm", "none"),
    (674, 710, "16_device", "interior", "work", "warm", "none"),
    (711, 748, "17_pull", "interior", "work", "warm", "none"),
    (749, 779, "18_again", "interior", "work", "warm", "none"),
    (780, 844, "19_patent", "interior", "patent", "warm", "none"),
    (845, 898, "20_offered", "interior", "company", "company", "none"),
    (899, 957, "21_laughed", "interior", "company", "company", "none"),
    (958, 1014, "22_distract", "interior", "company", "company", "none"),
    (1015, 1058, "23_unused", "interior", "shelf", "company", "none"),
    (1059, 1116, "24_blinding", "street", None, "storm", "heavy"),
    (1117, 1162, "25_years", "street", None, "cold", "light"),
    (1163, 1202, "26_cabins", "modern", None, "shower", "light"),
    (1203, 1242, "27_finally", "modern", None, "shower", "heavy"),
    (1243, 1277, "28_clear", "modern", None, "shower", "heavy"),
    (1278, 1310, "29_expired", "modern", None, "bright", "light"),
    (1311, 1351, "30_standard", "modern", None, "bright", "light"),
    (1352, 1389, "31_nothing", "modern", None, "bright", "light"),
    (1390, 1426, "32_journeys", "modern", None, "bright", "light"),
    (1427, 1462, "33_everycar", "modern", None, "bright", "light"),
    (1463, 1526, "34_wiper", "modern", None, "bright", "light"),
]
def shot_of(f):
    f = clamp(int(f), 0, TOTAL - 1)
    for i, s in enumerate(SHOTS):
        if s[0] <= f <= s[1]: return i, f - s[0], s[1] - s[0] + 1
    return len(SHOTS) - 1, f - SHOTS[-1][0], SHOTS[-1][1] - SHOTS[-1][0] + 1

ROOT_SEG, GRAB_SEG, PLANT_SEG, VISIBLE, HAT_OFF = {}, {}, {}, {}, set()
def _seg_fn(v):
    if callable(v): return v
    vv = Vector(v); return lambda lf, f: vv.copy()
def stage(shot, name, root, poses, grabL=None, grabR=None, plantL=None, plantR=None, hat=True):
    """poses: [(local_frame, pose_dict)] full-pose keys; root/grabs: Vector or fn(lf,f)->Vector"""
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

# pose library (rig plane head-units: feet 0, hips ~2.25, shoulders ~3.8, head centre ~4.95)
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
PROUD = dict(eo=0.52, ew=0.0, brow=-0.02, mo_open=0.04, mo_smile=0.45, mo_teeth=0.08)
SAD = dict(eo=0.72, ew=0.25, brow=0.14, brow_lift=0.05, mo_open=0.03, mo_smile=-0.35)
SHOCK = dict(eo=1.0, ew=0.85, brow=0.12, brow_lift=0.1, mo_open=0.55, mo_smile=0.05, mo_wide=0.7)
LAUGH = dict(eo=0.05, arc=0.95, brow=0.05, mo_open=0.72, mo_smile=0.95, mo_teeth=0.85, mo_wide=1.15, red=0.3)
STRAIN = dict(eo=0.5, ew=0.0, brow=-0.16, mo_open=0.18, mo_smile=-0.2, mo_teeth=0.6, red=0.22)
SLEEPY = dict(eo=0.12, arc=-0.55, brow=0.04, mo_open=0.08, mo_smile=0.02)
GRIN = dict(eo=0.4, arc=0.45, brow=0.02, mo_open=0.14, mo_smile=0.65, mo_teeth=0.3)
THINK = dict(eo=0.66, ew=0.1, brow=-0.06, mo_open=0.02, mo_smile=0.18)
STAND = P(DEADPAN)
PRESENT_R = P(DEADPAN, lean=5, aRx=1.55, aRy=3.3, fR=1, look=0.35)
POINT_R = P(DEADPAN, lean=6, aRx=1.95, aRy=3.75, fR=1, look=0.5)
HANDS_HIPS = P(PROUD, aLx=-0.72, aLy=2.85, aRx=0.82, aRy=2.85, eL=-1, eR=-1, lean=-2)
FOLD = P(DEADPAN, aLx=-0.02, aLy=3.05, aRx=0.28, aRy=2.9, fL=1, fR=1)
SHRUG = P(DEADPAN, aLx=-1.25, aLy=3.35, aRx=1.35, aRy=3.35, tilt=9, squash=0.97)
SEAT = dict(lLx=-0.44, lLy=0.88, lRx=0.52, lRy=0.88)
SEAT_DEAD = P(DEADPAN, **SEAT, squash=0.97)
SHIVER = P(SAD, squash=0.94, lean=-3, aLx=-0.25, aLy=3.25, aRx=0.35, aRy=3.25, fL=1, fR=1, red=0.18)

TOONS = {}
def _root_dispatch(name):
    def fn(f):
        si, lf, _ = shot_of(f)
        seg = ROOT_SEG.get((name, si))
        return seg(lf, f) if seg else Vector((0, 0, -10))
    return fn
def _grab_dispatch(name, side):
    def fn(f):
        si, lf, _ = shot_of(f)
        seg = GRAB_SEG.get((name, side, si))
        if seg: return seg(lf, f)
        return _root_dispatch(name)(f) + Vector((0, 0, 1.1))
    return fn
def _plant_dispatch(name, side):
    def fn(f):
        si, lf, _ = shot_of(f)
        seg = PLANT_SEG.get((name, side, si))
        if seg: return seg(lf, f)
        return _root_dispatch(name)(f)
    return fn
for _name, (_role, _h, _seed) in CAST.items():
    _t = TR.Toon(_name, _role, _h, KEY, cam, seed=_seed, root=_root_dispatch(_name))
    _t.cuts = set(s[0] for s in SHOTS)
    _t.grab["L"] = _grab_dispatch(_name, "L"); _t.grab["R"] = _grab_dispatch(_name, "R")
    _t.plant["L"] = _plant_dispatch(_name, "L"); _t.plant["R"] = _plant_dispatch(_name, "R")
    TOONS[_name] = _t

# walk planter (kit pattern, anim_r5_wallst make_steps/plant_fn, adapted to local frames)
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
def walk_stage(shot, name, p0, p1, lf0, lf1, poses, period=12, dir_=1, grabL=None, grabR=None, hat=True, arm_pose=None):
    """root travels p0->p1 (smootherstep) lf0..lf1 with planted steps + arm counter-swing keys"""
    p0, p1 = Vector(p0), Vector(p1)
    def root_fn(lf, f):
        u = smoother((lf - lf0) / max(1, lf1 - lf0)) if lf > lf0 else 0.0
        return p0.lerp(p1, u)
    steps = make_steps(lambda lf: root_fn(lf, 0), lf0, lf1, period=period)
    startL = p0 + Vector((-0.1 * dir_, 0.09, 0)); startR = p0 + Vector((0.1 * dir_, -0.09, 0))
    pl = plant_fn(steps["L"], startL); pr = plant_fn(steps["R"], startR)
    # pose keys: walk cycle keys merged under author poses at same frames
    keys = {}
    for lf in range(int(lf0), int(lf1) + 1, 6):
        ph = (lf - lf0) / period * math.pi
        swing = 0.42 * math.sin(ph)
        base = dict(turn=0.82, dir=dir_, lean=9 * dir_, pL=1, pR=1, squash=1.0 + 0.02 * abs(math.sin(ph)),
                    hop=0.035 * abs(math.sin(ph)), aLx=-0.55 - swing * dir_, aLy=2.6, aRx=0.65 + swing * dir_, aRy=2.6)
        if arm_pose: base.update(arm_pose)
        keys[lf] = P(DEADPAN, **base)
    for lf, pose in poses: keys[lf] = pose
    stage(shot, name, root_fn, sorted(keys.items()), grabL=grabL, grabR=grabR,
          plantL=lambda lf, f: pl(lf), plantR=lambda lf, f: pr(lf), hat=hat)

# ---------------------------------------------------------------- vehicle tracks (pure functions of plan frame)
def SC_X(f):  # streetcar centre x
    return seg(f, [(0, -2.3), (74, -1.55), (75, -5.2), (143, 1.1), (160, 1.75), (183, 2.0),
                   (364, 2.15), (430, 2.4), (1058, -7.5), (1116, 5.0), (1162, 15.0), (1526, 15.0)])
def EARLY_X(i, f):
    if i == 0:
        return seg_lin(f, [(365, -7.0), (430, -2.2), (467, -1.1), (516, 0.6), (1058, -8.0), (1116, 2.0),
                       (1117, -11.0), (1131, 11.0), (1132, -11.0), (1145, 11.0), (1146, -11.0), (1162, 7.0), (1526, 7.0)])
    if i == 1:
        return seg_lin(f, [(365, 7.5), (430, 2.6), (467, 3.4), (516, 4.6), (1058, 9.0), (1116, -3.0),
                       (1117, 11.0), (1133, -11.0), (1134, 11.0), (1149, -11.0), (1150, 11.0), (1162, -5.0), (1526, -5.0)])
    return seg_lin(f, [(365, -12.0), (430, -6.4), (516, -3.6), (1058, -13.0), (1116, -5.5),
                   (1117, -12.0), (1136, 12.0), (1137, -12.0), (1162, 3.0), (1526, 3.0)])
EARLY_Y = (2.3, 4.55, 2.3)
def MCAR_X(i, f):
    # lanes: 0 near y2.7 ->, 1 far y5.4 <-, 2 near y2.7 -> (offset), 3 far y5.4 <-
    tracks = [
        [(1163, MX - 11), (1202, MX + 2), (1203, MX - 9), (1242, MX + 3), (1243, MX - 6), (1277, MX + 1),
         (1278, MX - 11), (1310, MX + 6), (1311, MX - 12), (1351, MX + 4), (1352, MX - 10), (1389, MX + 7),
         (1390, MX - 11), (1426, MX + 6), (1427, MX - 6.5), (1462, MX - 1.9), (1492, MX + 0.15), (1526, MX + 3.9)],
        [(1163, MX + 11), (1202, MX - 3), (1203, MX + 10), (1242, MX - 4), (1278, MX + 12), (1310, MX - 6),
         (1311, MX + 9), (1351, MX - 5), (1352, MX + 11), (1389, MX - 7), (1390, MX + 10), (1426, MX - 6),
         (1427, MX + 12), (1462, MX - 2), (1526, MX - 9)],
        [(1163, MX + 4), (1202, MX + 14), (1203, MX - 14), (1242, MX - 2), (1278, MX - 4), (1310, MX + 13),
         (1352, MX + 2), (1389, MX + 14), (1390, MX - 4), (1426, MX + 12), (1427, MX + 3.5), (1462, MX + 10.5),
         (1526, MX + 17)],
        [(1163, MX - 4), (1202, MX - 14), (1243, MX + 8), (1277, MX - 3), (1311, MX - 8), (1351, MX + 8),
         (1390, MX + 3), (1426, MX - 13), (1427, MX + 5), (1462, MX - 8), (1526, MX - 14)],
    ]
    return seg_lin(f, tracks[i])
MCAR_Y = (2.7, 5.4, 2.7, 5.4)
def wiper_cycle(f, period=38, phase=0):
    """(blade angle, cleared edge): sweep up clears, hold, return stays clear, re-frost at cycle start"""
    u = ((f + phase) % period) / period
    if u < 0.42:
        a = -0.75 + 1.5 * smoother(u / 0.42); return a, a
    if u < 0.58: return 0.75, 0.75
    a = 0.75 - 1.5 * smoother((u - 0.58) / 0.42); return a, 0.75
def street_rig_angles(f):
    """(blade, cleared) for streetcar hero rig across the film"""
    if f < 74:
        if f < 47: return _pull1(f)
        a = BLADE_MAX - 2 * BLADE_MAX * smoother((f - 47) / 14); return a, BLADE_MAX
    # re-frosts during ride/stop; parked sleeted after
    cleared = seg(f, [(74, BLADE_MAX), (150, 0.1), (220, -BLADE_MAX), (1526, -BLADE_MAX)])
    return -BLADE_MAX, cleared
def _pull1(f):
    if f < 2: return -BLADE_MAX, -BLADE_MAX
    if f < 7:
        a = -BLADE_MAX - 0.1 * smoother((f - 2) / 5); return a, -BLADE_MAX
    if f < 17:
        a = (-BLADE_MAX - 0.1) + (BLADE_MAX + BLADE_MAX + 0.1) * smoother((f - 7) / 10); return a, a
    return BLADE_MAX, BLADE_MAX
def demo_rig_angles(f):
    if f < 711: return -BLADE_MAX, -BLADE_MAX
    if f < 749:  # shot17: beat, pull at 733
        if f < 733:
            a = -BLADE_MAX - 0.08 * pulse(f, 722, 733); return a, -BLADE_MAX
        if f < 742:
            a = (-BLADE_MAX) + 2 * BLADE_MAX * smoother((f - 733) / 9); return a, a
        return BLADE_MAX, BLADE_MAX
    if f < 780:  # shot18: splash re-sleet + pull x2 faster
        for (splash, pull) in ((752, 758), (766, 771)):
            if splash <= f < pull: return -BLADE_MAX, -BLADE_MAX
            if pull <= f < pull + 7:
                a = -BLADE_MAX + 2 * BLADE_MAX * smoother((f - pull) / 7); return a, a
            if pull + 7 <= f < pull + 12: return BLADE_MAX, BLADE_MAX
        return BLADE_MAX, BLADE_MAX
    if f < 845: return -BLADE_MAX, -BLADE_MAX
    if f < 899:  # shot20 offer pull ~872
        if f < 868: return -BLADE_MAX, -BLADE_MAX
        if f < 877:
            a = -BLADE_MAX + 2 * BLADE_MAX * smoother((f - 868) / 9); return a, a
        return BLADE_MAX, BLADE_MAX
    if f < 958: return BLADE_MAX, BLADE_MAX
    if f < 1015:  # shot22 metronome
        a, c = wiper_cycle(f, period=26, phase=4); return a * (BLADE_MAX / 0.75), c * (BLADE_MAX / 0.75)
    return -BLADE_MAX, -BLADE_MAX
def model_rig_angles(f):
    if f < 603: return -BLADE_MAX, -BLADE_MAX
    if f < 615:
        a = -BLADE_MAX + 2 * BLADE_MAX * smoother((f - 603) / 12); return a, a
    if f < 628: return BLADE_MAX, BLADE_MAX
    if f < 634:
        a = BLADE_MAX - 2 * BLADE_MAX * smoother((f - 628) / 6); return a, BLADE_MAX
    if f < 642:
        a = -BLADE_MAX + 2 * BLADE_MAX * smoother((f - 634) / 8); return a, a
    return BLADE_MAX, BLADE_MAX

# ---------------------------------------------------------------- staging: acts + camera per shot (V2_SHOT_PLAN + amendment)
CAM_KEYS = {}
def cam_keys(shot, keys): CAM_KEYS[shot] = EaseCam(keys)
def car_root(dx, dy, dz):
    return lambda lf, f: Vector((SC_X(f) + dx, 6.2 + dy, dz))
def early_root(i, dx, dy, dz):
    return lambda lf, f: Vector((EARLY_X(i, f) + dx, EARLY_Y[i] + dy, dz))
def mcar_root(i, dx, dy, dz):
    return lambda lf, f: Vector((MCAR_X(i, f) + dx, MCAR_Y[i] + dy, dz))
def knob_grab(rig):
    return lambda lf, f: knob_world(rig)
GRIP_R = dict(gR=1, fR=1)
WHEEL_POSE = P(DEADPAN, **SEAT, lean=6, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1, look=0.3)

# Shot 01 (f0-33) lever pull hook INSIDE moving streetcar; land f9 before "lever" f17
stage(0, "heroine", car_root(1.92, -1.28, 0.69), [
    (0, P(DEADPAN, lean=7, tilt=4, look=0.55, **GRIP_R)),
    (2, P(DEADPAN, lean=3, squash=0.96, tilt=2, look=0.55, brow_lift=0.06, **GRIP_R)),
    (6, P(DEADPAN, lean=2, squash=0.95, look=0.55, **GRIP_R)),
    (16, P(SMIRK, lean=11, squash=1.03, tilt=6, look=0.5, **GRIP_R)),
    (22, P(PROUD, lean=7, squash=1.0, tilt=8, look=0.25, **GRIP_R)),
    (33, P(PROUD, lean=6, tilt=7, look=0.1, **GRIP_R))], grabR=knob_grab("street"))
stage(0, "driver", car_root(1.45, 0.4, 0.55), [
    (0, P(DEADPAN, lean=5, aLx=-0.2, aLy=3.15, aRx=1.1, aRy=3.15, fL=1, fR=1, look=0.4)),
    (16, P(DEADPAN, lean=6, aLx=-0.2, aLy=3.15, aRx=1.1, aRy=3.15, fL=1, fR=1, look=0.65)),
    (20, P(SHOCK, lean=2, squash=0.96, aLx=-0.5, aLy=3.4, aRx=1.35, aRy=3.4, fL=1, fR=1, look=0.7)),
    (33, P(GRIN, lean=5, aLx=-0.2, aLy=3.15, aRx=1.1, aRy=3.15, fL=1, fR=1, look=0.5))])
stage(0, "extra0", car_root(-1.4, 0.45, 0.35), [
    (0, P(DEADPAN, **SEAT, look=0.3)), (18, P(SMIRK, **SEAT, tilt=6, look=0.55)), (33, P(DEADPAN, **SEAT, look=0.4))])
cam_keys(0, [(0, (-0.85, -0.35, 2.05), (0.55, 5.55, 1.72), 34),
             (9, (-0.65, 0.05, 2.0), (0.65, 5.55, 1.7), 34),
             (33, (-0.65, 0.05, 2.0), (0.65, 5.55, 1.7), 34)])
# Shot 02 (f34-74) whole windshield clean INSERT; land f43 (lf9) before "clean" f51
stage(1, "heroine", car_root(1.92, -1.28, 0.69), [
    (0, P(PROUD, lean=6, tilt=7, look=0.35, **GRIP_R)),
    (12, P(PROUD, lean=5, tilt=6, look=0.45, **GRIP_R)),
    (22, P(PROUD, lean=3, aRx=1.35, aRy=3.55, fR=1, look=0.5)),
    (30, P(SMIRK, lean=4, aRx=1.42, aRy=3.62, fR=1, look=0.5)),
    (38, P(PROUD, lean=3, aRx=1.35, aRy=3.55, fR=1, look=0.4)),
    (40, P(SMIRK, lean=4, aRx=1.42, aRy=3.62, fR=1, look=0.4))], grabR=knob_grab("street"))
stage(1, "driver", car_root(1.45, 0.4, 0.55), [
    (0, P(GRIN, lean=5, aLx=-0.2, aLy=3.15, aRx=1.1, aRy=3.15, fL=1, fR=1, look=0.55)),
    (40, P(DEADPAN, lean=6, aLx=-0.2, aLy=3.15, aRx=1.1, aRy=3.15, fL=1, fR=1, look=0.35))])
cam_keys(1, [(0, (0.55, 0.55, 2.05), (1.15, 5.5, 1.88), 35),
             (9, (0.75, 0.9, 2.0), (1.25, 5.5, 1.86), 35),
             (40, (0.75, 0.9, 2.0), (1.25, 5.5, 1.86), 35)])
# Shot 03 (f75-143) streetcar MOVING through busy city, heroine inside; land WS lf43 before "city" f126
stage(2, "heroine", car_root(-2.6, 0.45, 0.35), [
    (0, P(DEADPAN, **SEAT, look=-0.5, tilt=-6)),
    (18, P(DEADPAN, **SEAT, look=0.45, tilt=7)),
    (44, P(DEADPAN, **SEAT, lean=6, aRx=1.25, aRy=4.15, fR=1, look=0.4)),
    (56, P(SMIRK, **SEAT, lean=7, aRx=1.45, aRy=4.3, fR=1, look=0.45)),
    (68, P(DEADPAN, **SEAT, lean=4, aRx=1.1, aRy=3.7, fR=1, look=0.35))])
stage(2, "driver", car_root(1.45, 0.4, 0.55), [
    (0, P(DEADPAN, lean=6, aLx=-0.2, aLy=3.15, aRx=1.1, aRy=3.15, fL=1, fR=1, look=0.3)),
    (34, P(STRAIN, lean=9, aLx=-0.3, aLy=3.0, aRx=1.2, aRy=3.3, fL=1, fR=1, look=0.45)),
    (68, P(DEADPAN, lean=6, aLx=-0.2, aLy=3.15, aRx=1.1, aRy=3.15, fL=1, fR=1, look=0.3))])
for _nm, _dx, _ph in (("extra0", -4.0, 0), ("extra1", -1.2, 9), ("child", 0.1, 18)):
    stage(2, _nm, car_root(_dx, 0.45, 0.35), [
        (0, P(DEADPAN, **SEAT, look=0.2, tilt=3)), (30 + _ph, P(SMIRK, **SEAT, look=-0.35, tilt=-6)),
        (68, P(DEADPAN, **SEAT, look=0.3, tilt=4))])
walk_stage(2, "extra2", (-7.5, 1.7, 0), (7.5, 1.7, 0), 0, 68,
           [(0, P(DEADPAN, turn=0.82, dir=1, lean=10, pL=1, pR=1))], period=9, dir_=1)
walk_stage(2, "extra3", (6.5, 2.1, 0), (-2.0, 2.1, 0), 0, 40,
           [(0, P(DEADPAN, turn=0.82, dir=-1, lean=-10, pL=1, pR=1))], period=10, dir_=-1)
stage(2, "extra3", lambda lf, f: Vector((6.5 - 8.5 * smoother(min(lf, 40) / 40) - 0.05 * max(0, lf - 40), 2.1, 0)), [  # slip + windmill recovery (own arc)
    (41, P(SHOCK, lean=-22, squash=0.9, hop=0.12, aLx=-1.5, aLy=4.6, aRx=1.7, aRy=4.4, lLx=-0.8, lRx=0.9)),
    (47, P(SHOCK, lean=14, squash=0.94, aLx=-1.4, aLy=3.4, aRx=1.6, aRy=5.2, lLx=-0.5, lRx=0.7)),
    (54, P(DEADPAN, lean=-6, squash=0.97, aLx=-1.1, aLy=3.2, aRx=1.3, aRy=3.2)),
    (68, P(SMIRK, lean=0, tilt=6))])
cam_keys(2, [(0, (-4.3, -4.4, 2.7), (-3.2, 5.5, 1.7), 29),
             (43, (-1.7, -6.1, 3.0), (-0.55, 5.6, 1.75), 28),
             (68, (-1.7, -6.1, 3.0), (-0.55, 5.6, 1.75), 28)])
# Shot 04 (f144-183) driver brakes to stop, leans out; land lf19 before "leaning" f171
stage(3, "driver", car_root(3.25, -0.3, 0.69), [
    (0, P(STRAIN, lean=-13, squash=0.95, aLx=-0.4, aLy=3.3, aRx=1.25, aRy=3.1, fL=1, fR=1, look=0.5)),
    (12, P(STRAIN, lean=-7, squash=0.92, hop=-0.02, aRx=1.3, aRy=3.5, fR=1, look=0.55)),
    (18, P(DEADPAN, lean=-4, squash=0.9, aRx=1.35, aRy=3.7, fR=1, look=0.6)),
    (34, P(STRAIN, lean=19, turn=0.62, dir=1, tilt=8, look=0.7, red=0.3, **GRIP_R)),
    (39, P(STRAIN, lean=20, turn=0.62, dir=1, tilt=10, look=0.7, red=0.35, squash=0.98, **GRIP_R))],
    grabR=lambda lf, f: Vector((SC_X(f) + 4.55, 5.15, 1.62)))
stage(3, "heroine", car_root(2.15, 0.25, 0.69), [
    (0, P(DEADPAN, lean=4, tilt=8, look=0.55, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
    (20, P(DEADPAN, lean=6, tilt=12, look=0.65, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
    (39, P(SAD, lean=5, tilt=10, look=0.6, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1))])
cam_keys(3, [(0, (2.2, -2.6, 2.3), (4.3, 5.6, 1.7), 31),
             (19, (3.35, -1.35, 2.1), (5.0, 5.7, 1.72), 32),
             (39, (3.35, -1.35, 2.1), (5.0, 5.7, 1.72), 32)])
# Shot 05 (f184-223) scraping ice INSERT; land lf1 before "ice" f193, still for strokes
def scraper_path(lf, f):
    if lf < 30:
        u = lf / 10.0; ph = u - int(u)
        return Vector((SC_X(f) + 3.62 + 0.34 * math.sin(ph * math.pi * 2 - 1.2), 5.3, 2.28 - 0.62 * ph))
    return Vector((SC_X(f) + 3.35, 5.45, 1.55))
stage(4, "driver", car_root(3.1, -0.45, 0.69), [
    (0, P(STRAIN, lean=14, turn=0.45, dir=1, look=0.6, red=0.35, **GRIP_R)),
    (15, P(STRAIN, lean=16, turn=0.45, dir=1, look=0.6, red=0.4, squash=0.97, **GRIP_R)),
    (29, P(STRAIN, lean=13, turn=0.4, dir=1, look=0.55, red=0.4, **GRIP_R)),
    (33, P(SAD, lean=6, aRx=1.55, aRy=3.9, fR=1, look=0.3, red=0.45)),
    (37, P(SAD, lean=4, aRx=1.3, aRy=4.15, fR=1, tilt=-7, red=0.45)),
    (41, P(SAD, lean=7, aRx=0.75, aRy=4.35, fR=1, aLx=-0.55, aLy=3.2, fL=1, mo_open=0.32, mo_wide=0.6, red=0.45)),
    (39, P(SAD, lean=6, aRx=0.8, aRy=4.3, fR=1, mo_open=0.28, mo_wide=0.6, red=0.45))], grabR=scraper_path)
stage(4, "heroine", car_root(2.05, -0.1, 0.69), [
    (0, P(DEADPAN, lean=5, tilt=9, look=0.6, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
    (39, P(SAD, lean=6, tilt=11, look=0.65, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1))])
cam_keys(4, [(0, (3.95, 0.35, 2.15), (5.35, 5.5, 1.92), 35),
             (1, (4.1, 0.6, 2.12), (5.45, 5.5, 1.9), 35),
             (39, (4.1, 0.6, 2.12), (5.45, 5.5, 1.9), 35)])
# Shot 06 (f224-252) passengers shiver INSIDE cabin; land lf16 before "glass" f248
def shiver_keys(ph, base_pose):
    ks = []
    for lf in range(0, 29, 4):
        s = 1 if ((lf // 4 + ph) % 2) else -1
        d = dict(base_pose); d["squash"] = base_pose["squash"] + 0.022 * s; d["lean"] = base_pose["lean"] + 2.2 * s
        d["tilt"] = base_pose["tilt"] - 3 * s
        ks.append((lf, d))
    return ks
stage(5, "extra0", car_root(-3.9, 0.45, 0.35), shiver_keys(0, P(SAD, **SEAT, aLx=-0.55, aLy=3.55, aRx=0.75, aRy=3.55, fL=1, fR=1, look=0.1)))
stage(5, "child", car_root(-2.6, 0.45, 0.35), shiver_keys(1, P(SAD, **SEAT, lean=9, aLx=-0.5, aLy=3.9, aRx=0.7, aRy=3.9, fL=1, fR=1, look=0.4)))
stage(5, "heroine", car_root(-1.1, 0.45, 0.35), [
    (0, P(DEADPAN, **SEAT, squash=0.98, look=0.55, tilt=6, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
    (14, P(DEADPAN, **SEAT, squash=0.965, lean=3, look=0.65, tilt=8, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
    (28, P(THINK, **SEAT, squash=0.98, lean=4, look=0.7, tilt=9, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1))])
stage(5, "extra1", car_root(0.25, 0.45, 0.35), shiver_keys(2, P(SAD, **SEAT, aLx=-0.2, aLy=3.3, aRx=0.35, aRy=3.3, fL=1, fR=1, mo_open=0.22, mo_teeth=0.7)))
stage(5, "extra3", car_root(1.35, 0.45, 0.35), shiver_keys(3, P(SLEEPY, **SEAT, lean=-4, tilt=-11, aLx=-0.3, aLy=3.0, aRx=0.4, aRy=3.0, fL=1, fR=1)))
stage(5, "driver", car_root(3.1, -0.3, 0.69), [
    (0, P(STRAIN, lean=15, turn=0.5, dir=1, look=0.6, red=0.35, **GRIP_R)),
    (28, P(STRAIN, lean=17, turn=0.5, dir=1, look=0.6, red=0.4, **GRIP_R))], grabR=scraper_path)
cam_keys(5, [(0, (-2.9, -2.2, 2.25), (-0.9, 5.9, 1.65), 31),
             (16, (-1.55, -1.7, 2.15), (-0.15, 5.9, 1.62), 32),
             (28, (-1.55, -1.7, 2.15), (-0.15, 5.9, 1.62), 32)])
# Shot 07 (f253-295) glass fogged/filled INSERT; land lf16 before "sleet" f277
def mitten_path(lf, f):
    if lf < 12: return Vector((SC_X(f) - 2.95, 5.02, 1.78))
    if lf < 26:
        u = (lf - 12) / 14 * math.pi * 2
        return Vector((SC_X(f) - 2.6 + 0.32 * math.cos(u), 5.0, 2.05 + 0.3 * math.sin(u)))
    return Vector((SC_X(f) - 3.0, 5.1, 1.7))
stage(6, "child", car_root(-2.6, 0.45, 0.35), [
    (0, P(SAD, **SEAT, lean=8, look=0.4, gR=0.0, aRx=0.9, aRy=3.6, fR=1)),
    (8, P(DEADPAN, **SEAT, lean=9, look=0.45, gR=1, fR=1)),
    (26, P(DEADPAN, **SEAT, lean=10, look=0.45, gR=1, fR=1)),
    (34, P(SAD, **SEAT, lean=11, tilt=7, look=0.4, aRx=0.85, aRy=3.5, fR=1)),
    (42, P(SAD, **SEAT, lean=10, tilt=8, look=0.35, aRx=0.8, aRy=3.4, fR=1))], grabR=mitten_path)
stage(6, "heroine", car_root(-1.15, 0.4, 0.35), [
    (0, P(DEADPAN, **SEAT, lean=5, look=-0.45, tilt=-7, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
    (30, P(THINK, **SEAT, lean=7, look=-0.5, tilt=-8, gR=1, fR=1)),
    (36, P(THINK, **SEAT, lean=7, look=-0.5, gR=0, aRx=1.15, aRy=3.9, fR=1)),
    (42, P(THINK, **SEAT, lean=6, look=-0.4, tilt=-6, aRx=0.9, aRy=3.5, fR=1))],
    grabR=lambda lf, f: Vector((SC_X(f) - 2.05, 5.02, 2.0)))
stage(6, "extra0", car_root(-3.9, 0.45, 0.35), shiver_keys(1, P(SAD, **SEAT, aLx=-0.55, aLy=3.55, aRx=0.75, aRy=3.55, fL=1, fR=1)))
cam_keys(6, [(0, (-1.5, 0.9, 2.2), (-0.55, 5.6, 2.0), 35),
             (16, (-1.25, 1.35, 2.15), (-0.45, 5.6, 1.98), 36),
             (42, (-1.25, 1.35, 2.15), (-0.45, 5.6, 1.98), 36)])
# Shot 08 (f296-364) frozen fingers; she thinks MCU; land lf4 / re-land lf43 before "better" f347
stage(7, "heroine", car_root(-1.1, 0.45, 0.35), [
    (0, P(DEADPAN, **SEAT, lean=5, look=0.65, tilt=8, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
    (20, P(DEADPAN, **SEAT, lean=7, look=0.75, tilt=10, brow_lift=0.05, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
    (26, P(THINK, **SEAT, lean=8, look=-0.55, tilt=-9, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
    (32, P(THINK, **SEAT, lean=8, look=0.7, tilt=9, brow_lift=0.08, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
    (38, P(THINK, **SEAT, lean=4, squash=0.94, look=0.45, tilt=4, aLx=-0.35, aLy=3.0, aRx=0.45, aRy=2.95, fL=1, fR=1)),
    (45, P(SHOCK, **SEAT, lean=8, squash=1.04, hop=0.05, ew=0.95, look=0.4, tilt=14, aRx=1.15, aRy=4.9, fR=1, aLx=-0.5, aLy=3.1, fL=1)),
    (54, P(SMIRK, **SEAT, lean=6, look=0.35, tilt=10, aRx=1.05, aRy=4.55, fR=1, aLx=-0.45, aLy=3.05, fL=1)),
    (68, P(PROUD, **SEAT, lean=5, look=0.3, tilt=8, aRx=0.8, aRy=3.6, fR=1, aLx=-0.4, aLy=3.0, fL=1))])
stage(7, "driver", car_root(3.1, -0.3, 0.69), [
    (0, P(STRAIN, lean=15, turn=0.5, dir=1, look=0.6, red=0.38, **GRIP_R)),
    (40, P(STRAIN, lean=17, turn=0.5, dir=1, look=0.6, red=0.42, **GRIP_R)),
    (52, P(SAD, lean=7, aRx=1.5, aRy=3.95, fR=1, red=0.45)),
    (68, P(SAD, lean=9, aRx=0.8, aRy=4.3, fR=1, mo_open=0.3, mo_wide=0.6, red=0.45))], grabR=scraper_path)
stage(7, "child", car_root(-2.6, 0.45, 0.35), shiver_keys(0, P(SAD, **SEAT, lean=8, look=0.4)))
cam_keys(7, [(0, (0.15, 0.35, 2.05), (1.05, 6.0, 1.72), 35),
             (4, (0.3, 0.6, 2.02), (1.1, 6.0, 1.7), 35),
             (26, (1.15, 0.75, 2.05), (2.4, 5.9, 1.78), 35),
             (43, (0.35, 0.65, 2.02), (1.12, 6.0, 1.7), 35),
             (68, (0.35, 0.65, 2.02), (1.12, 6.0, 1.7), 35)])
# Shot 09 (f365-430) no wipers: blind cars DRIVING past, heroine presenter; land lf30 before "wipers" f403
walk_stage(8, "heroine", (-4.6, 0.55, 0), (-2.15, 0.55, 0), 0, 30,
           [(0, P(DEADPAN, turn=0.82, dir=1, lean=10, pL=1, pR=1)),
            (30, P(DEADPAN, squash=0.95, lean=4, look=0.3))], period=9, dir_=1)
stage(8, "heroine", None, [
    (31, P(DEADPAN, lean=3, look=0.35)),
    (38, P(DEADPAN, lean=6, aRx=1.85, aRy=3.55, fR=1, look=0.55)),
    (48, P(DEADPAN, lean=7, aRx=1.95, aRy=3.85, fR=1, look=0.6)),
    (56, P(DEADPAN, lean=5, tilt=-9, look=-0.3, aRx=1.2, aRy=3.3, fR=1)),
    (62, P(DEADPAN, lean=5, tilt=9, look=0.35, aRx=0.9, aRy=2.9, fR=1)),
    (65, P(SMIRK, lean=4, tilt=5, look=0.25))])
stage(8, "driver", early_root(0, -0.55, 0.1, 0.32), [
    (0, P(STRAIN, **SEAT, lean=10, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1, look=0.2)),
    (40, P(DEADPAN, **SEAT, lean=8, aRx=1.45, aRy=4.3, fR=1, aLx=-0.3, aLy=3.1, fL=1, look=-0.4)),
    (52, P(DEADPAN, **SEAT, lean=8, aRx=1.6, aRy=4.5, fR=1, tilt=8, look=-0.45)),
    (65, P(SAD, **SEAT, lean=9, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1, look=0.25))])
stage(8, "driver2", early_root(1, -0.55, 0.1, 0.32), [
    (0, P(STRAIN, **SEAT, lean=11, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1, look=0.3)),
    (65, P(STRAIN, **SEAT, lean=12, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1, look=0.35))])
stage(8, "extra1", early_root(2, -0.55, 0.1, 0.32), [
    (0, P(DEADPAN, **SEAT, lean=9, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1)),
    (65, P(DEADPAN, **SEAT, lean=10, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1))])
cam_keys(8, [(0, (-3.9, -5.2, 2.5), (-1.4, 3.2, 1.55), 30),
             (30, (-2.35, -4.15, 2.3), (-1.15, 3.0, 1.58), 31),
             (65, (-2.35, -4.15, 2.3), (-1.15, 3.0, 1.58), 31)])
# Shot 10 (f431-467) drivers open windows while crawling; land lf12 before "windows" f451
def crank_keys(ph):
    ks = [(0, P(STRAIN, **SEAT, lean=10, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1, look=0.3))]
    for lf in range(6, 30, 4):
        u = (lf - 6) / 24 * math.pi * 4 + ph
        ks.append((lf, P(DEADPAN, **SEAT, lean=9, aLx=-0.15, aLy=3.2,
                         aRx=1.35 + 0.34 * math.cos(u), aRy=3.35 + 0.34 * math.sin(u), fL=1, fR=1, look=0.55)))
    ks += [(32, P(SHOCK, **SEAT, lean=4, squash=0.95, aRx=1.5, aRy=3.9, fR=1, red=0.3)),
           (36, P(DEADPAN, **SEAT, lean=8, aRx=0.8, aRy=4.35, fR=1, red=0.32, tilt=-8))]
    return ks
stage(9, "driver", early_root(0, -0.55, 0.1, 0.32), crank_keys(0))
stage(9, "driver2", early_root(1, -0.55, 0.1, 0.32), crank_keys(2.2))
walk_stage(9, "extra0", (5.5, 0.65, 0), (-5.5, 0.65, 0), 0, 36,
           [(0, P(DEADPAN, turn=0.82, dir=-1, lean=-12, pL=1, pR=1, tilt=-6))], period=10, dir_=-1)
cam_keys(9, [(0, (-0.6, -4.9, 2.45), (0.7, 3.6, 1.6), 30),
             (12, (0.15, -3.95, 2.28), (1.05, 3.6, 1.62), 31),
             (36, (0.15, -3.95, 2.28), (1.05, 3.6, 1.62), 31)])
# Shot 11 (f468-516) leaned into storms; land lf24 before "luck" f500, still for gag
stage(10, "driver", early_root(0, -0.55, -0.5, 0.32), [
    (0, P(STRAIN, **SEAT, lean=21, turn=0.6, dir=1, tilt=9, look=0.7, red=0.35, aLx=-0.4, aLy=3.2, aRx=1.35, aRy=3.3, fL=1, fR=1)),
    (14, P(STRAIN, **SEAT, lean=23, turn=0.6, dir=1, tilt=11, look=0.72, red=0.4, mo_open=0.35, aLx=-0.4, aLy=3.2, aRx=1.35, aRy=3.3, fL=1, fR=1)),
    (20, P(SHOCK, **SEAT, lean=17, turn=0.55, dir=1, tilt=-12, squash=0.94, red=0.45, mo_open=0.6, mo_wide=0.75, hat_lift=0.22, hat_tilt=16)),
    (24, P(SHOCK, **SEAT, lean=19, turn=0.55, dir=1, tilt=13, red=0.45, mo_open=0.5, aRx=1.15, aRy=5.3, fR=1, hat_lift=0.3, hat_tilt=20)),
    (30, P(DEADPAN, **SEAT, lean=20, turn=0.6, dir=1, tilt=8, red=0.42, aRx=0.85, aRy=4.4, fR=1, hat_lift=0.02)),
    (48, P(SAD, **SEAT, lean=21, turn=0.6, dir=1, tilt=9, look=0.65, red=0.4, aLx=-0.4, aLy=3.2, aRx=1.3, aRy=3.3, fL=1, fR=1))])
stage(10, "driver2", early_root(1, -0.55, -0.5, 0.32), [
    (0, P(STRAIN, **SEAT, lean=20, turn=0.6, dir=1, tilt=8, look=0.68, red=0.32, aLx=-0.4, aLy=3.2, aRx=1.35, aRy=3.3, fL=1, fR=1)),
    (22, P(DEADPAN, **SEAT, lean=21, turn=0.6, dir=1, tilt=10, look=0.6, red=0.35, aLx=-0.4, aLy=3.2, aRx=1.35, aRy=3.3, fL=1, fR=1)),
    (34, P(GRIN, **SEAT, lean=18, turn=0.5, dir=1, tilt=6, look=0.2, aRx=1.55, aRy=4.7, fR=1, aLx=-0.4, aLy=3.2, fL=1)),
    (48, P(GRIN, **SEAT, lean=19, turn=0.55, dir=1, look=0.35, aRx=1.45, aRy=4.45, fR=1, aLx=-0.4, aLy=3.2, fL=1))])
cam_keys(10, [(0, (0.5, -4.3, 2.35), (1.7, 3.5, 1.62), 31),
              (24, (1.05, -3.55, 2.22), (2.0, 3.5, 1.64), 32),
              (48, (1.05, -3.55, 2.22), (2.0, 3.5, 1.64), 32)])

# Shot 12 (f517-546) back home: camera FLIES to desk, she enters/sits/sketches; land lf8 before "sketched" f533
def pencil_path(lf, f):
    u = clamp((lf - 20) / 22, 0, 1)
    return Vector((IX - 0.28 + 0.62 * u, 4.02, 1.34 + 0.16 * math.sin(u * 9.0)))
walk_stage(11, "heroine", (IX - 4.4, 2.3, 0), (IX - 0.42, 3.55, 0), 0, 15,
           [(0, P(DEADPAN, turn=0.82, dir=1, lean=9, pL=1, pR=1, aLx=-0.7, aLy=4.35, fL=1)),
            (15, P(DEADPAN, squash=0.95, lean=4, aLx=-0.7, aLy=4.2, fL=1))], period=11, dir_=1, hat=False)
stage(11, "heroine", lambda lf, f: Vector((IX - 0.42, 3.55, 0.09 * smoother((lf - 15) / 9) if lf > 15 else 0)), [
    (16, P(DEADPAN, lean=6, squash=0.93, aLx=-0.6, aLy=3.4, fL=1, look=0.3)),
    (24, P(THINK, **SEAT, lean=11, tilt=7, look=0.35, gR=1, fR=1, aLx=-0.45, aLy=3.15, fL=1)),
    (29, P(THINK, **SEAT, lean=12, tilt=9, look=0.4, gR=1, fR=1, aLx=-0.45, aLy=3.15, fL=1))],
    grabR=pencil_path, hat=False)
cam_keys(11, [(0, (IX - 3.9, -2.9, 2.6), (IX - 1.2, 4.2, 1.5), 29),
              (8, (IX - 1.15, -0.9, 2.1), (IX - 0.25, 4.1, 1.42), 32),
              (29, (IX - 1.15, -0.9, 2.1), (IX - 0.25, 4.1, 1.42), 32)])
# Shot 13 (f547-581) sketch INSERT blade/arm; land lf5 before "swinging" f560
def pencil_path13(lf, f):
    if lf < 8: return Vector((IX - 0.05, 4.0, 1.62 + 0.07 * math.sin(lf * 1.6)))
    u = clamp((lf - 8) / 20, 0, 1)
    return Vector((IX - 0.3 + 0.68 * u, 4.02, 1.36 + 0.2 * math.sin(u * 7.0)))
stage(12, "heroine", (IX - 0.42, 3.55, 0.09), [
    (0, P(THINK, **SEAT, lean=12, tilt=8, look=0.4, gR=1, fR=1, aLx=-0.45, aLy=3.15, fL=1)),
    (20, P(THINK, **SEAT, lean=13, tilt=10, look=0.42, gR=1, fR=1, aLx=-0.45, aLy=3.15, fL=1)),
    (28, P(SMIRK, **SEAT, lean=8, tilt=13, look=0.3, aRx=1.25, aRy=3.9, fR=1, aLx=-0.45, aLy=3.15, fL=1)),
    (34, P(PROUD, **SEAT, lean=7, tilt=11, look=0.25, aRx=1.1, aRy=3.7, fR=1, aLx=-0.45, aLy=3.15, fL=1))],
    grabR=pencil_path13, hat=False)
cam_keys(12, [(0, (IX - 0.75, 0.55, 1.95), (IX + 0.05, 4.15, 1.45), 35),
              (5, (IX - 0.55, 0.95, 1.9), (IX + 0.1, 4.15, 1.44), 36),
              (34, (IX - 0.55, 0.95, 1.9), (IX + 0.1, 4.15, 1.44), 36)])
# Shot 14 (f582-643) handle inside moves model blade; land lf13 before "move" f603, re-land lf37 before "glass" f627
stage(13, "heroine", (IX - 0.2, 3.25, 0), [
    (0, P(DEADPAN, lean=5, tilt=-8, look=-0.45, gL=1, fL=1, aRx=0.85, aRy=3.2, fR=1)),
    (10, P(DEADPAN, lean=6, tilt=8, look=0.55, gL=1, fL=1, gR=1, fR=1)),
    (16, P(DEADPAN, lean=3, squash=0.96, look=0.55, gL=1, fL=1, gR=1, fR=1)),
    (27, P(SMIRK, lean=10, squash=1.03, look=0.5, gL=1, fL=1, gR=1, fR=1)),
    (36, P(PROUD, lean=6, tilt=7, look=0.35, gL=1, fL=1, gR=1, fR=1)),
    (48, P(PROUD, lean=8, look=0.45, gL=1, fL=1, gR=1, fR=1)),
    (61, P(PROUD, lean=5, tilt=6, look=0.25, gL=1, fL=1, aRx=1.3, aRy=3.6, fR=1))],
    grabL=lambda lf, f: Vector((IX - 0.62, 3.72, 1.62)), grabR=knob_grab("model"), hat=False)
cam_keys(13, [(0, (IX - 1.15, -0.75, 2.05), (IX + 0.15, 4.0, 1.5), 32),
              (13, (IX - 0.55, -0.35, 1.98), (IX + 0.55, 4.05, 1.52), 33),
              (37, (IX - 0.3, -0.2, 1.95), (IX + 0.75, 4.1, 1.52), 33),
              (61, (IX - 0.3, -0.2, 1.95), (IX + 0.75, 4.1, 1.52), 33)])
# Shot 15 (f644-673) hired a maker: camera flies across workshop; land lf8 before "maker" f660
def hammer_path(lf, f):
    if lf < 15:
        u = (lf % 10) / 10
        return Vector((IX - 1.95, 4.75, 1.62 - 0.42 * math.sin(u * math.pi)))
    return Vector((IX - 1.75, 4.55, 1.25))
stage(14, "maker", (IX - 1.85, 4.15, 0), [
    (0, P(DEADPAN, lean=11, look=0.25, gR=1, fR=1, aLx=-0.45, aLy=3.15, fL=1)),
    (10, P(DEADPAN, lean=13, look=0.3, gR=1, fR=1, aLx=-0.45, aLy=3.15, fL=1)),
    (16, P(SHOCK, lean=3, squash=0.95, brow_lift=0.1, aRx=1.45, aRy=4.35, fR=1, look=-0.5)),
    (24, P(DEADPAN, lean=8, tilt=13, look=-0.45, gL=1, fL=1, aRx=1.0, aRy=3.3, fR=1)),
    (29, P(SHRUG, SMIRK, tilt=12, look=-0.35))],
    grabR=hammer_path, grabL=lambda lf, f: Vector((IX - 1.32, 3.85, 1.55)))
walk_stage(14, "heroine", (IX - 4.5, 2.5, 0), (IX - 1.05, 3.15, 0), 0, 17,
           [(0, P(DEADPAN, turn=0.82, dir=1, lean=9, pL=1, pR=1, gL=1, fL=1)),
            (17, P(DEADPAN, squash=0.96, lean=5, gL=1, fL=1, look=0.45))], period=11, dir_=1, hat=False,
           grabL=lambda lf, f: Vector((IX - 1.32, 3.85, 1.55)) if lf > 12 else None)
stage(14, "heroine", None, [
    (22, P(DEADPAN, lean=6, aLx=-0.55, aLy=3.45, fL=1, aRx=0.95, aRy=3.4, fR=1, look=0.5)),
    (29, P(FOLD, SMIRK, tilt=7, look=0.45))], hat=False)
cam_keys(14, [(0, (IX - 3.7, -2.7, 2.55), (IX - 1.3, 4.3, 1.5), 29),
              (8, (IX - 1.5, -1.15, 2.15), (IX - 1.15, 4.2, 1.52), 31),
              (29, (IX - 1.5, -1.15, 2.15), (IX - 1.15, 4.2, 1.52), 31)])
# Shot 16 (f674-710) build the device; land lf11 before "device" f693
build_keys = []
for lf in range(0, 37, 6):
    ph = (lf // 6) % 2
    build_keys.append((lf, P(DEADPAN, lean=12 + 3 * ph, look=0.4, brow=-0.08,
                             aRx=1.35 + 0.3 * ph, aRy=3.25 - 0.25 * ph, fR=1, aLx=-0.4, aLy=3.15, fL=1)))
build_keys += [(32, P(SHOCK, lean=4, squash=0.96, look=0.45, aRx=1.5, aRy=4.2, fR=1)),
               (36, P(GRIN, lean=2, tilt=7, look=-0.35, aRx=1.25, aRy=3.6, fR=1))]
stage(15, "maker", (IX + 0.75, 3.6, 0), build_keys)
stage(15, "heroine", (IX - 0.35, 3.15, 0), [
    (0, P(DEADPAN, lean=6, look=0.55, aRx=1.55, aRy=3.7, fR=1)),
    (14, P(DEADPAN, lean=7, look=0.6, aRx=1.7, aRy=3.95, fR=1, tilt=8)),
    (24, P(THINK, lean=8, look=0.6, aRx=1.6, aRy=3.8, fR=1)),
    (32, P(SMIRK, lean=3, tilt=9, look=0.45, aRx=1.15, aRy=3.5, fR=1)),
    (36, P(HANDS_HIPS, PROUD, tilt=7, look=0.35))], hat=False)
cam_keys(15, [(0, (IX - 1.9, -2.5, 2.45), (IX + 0.35, 3.9, 1.55), 30),
              (11, (IX - 0.75, -1.35, 2.2), (IX + 0.75, 3.8, 1.58), 31),
              (36, (IX - 0.75, -1.35, 2.2), (IX + 0.75, 3.8, 1.58), 31)])
# Shot 17 (f711-748) one easy pull; land lf19 before "pull" f738, still for payoff
stage(16, "heroine", (IX + 0.55, 2.75, 0), [
    (0, P(DEADPAN, lean=6, look=0.5, **GRIP_R)),
    (14, P(DEADPAN, lean=5, brow_lift=0.07, look=0.55, **GRIP_R)),
    (21, P(DEADPAN, lean=2, squash=0.95, look=0.55, **GRIP_R)),
    (30, P(SMIRK, lean=11, squash=1.03, look=0.5, **GRIP_R)),
    (37, P(PROUD, lean=6, tilt=8, look=-0.35, **GRIP_R))], grabR=knob_grab("demo"), hat=False)
stage(16, "maker", (IX + 3.15, 3.3, 0), [
    (0, P(FOLD, DEADPAN, lean=-3, look=-0.5, brow=-0.06)),
    (21, P(DEADPAN, lean=7, look=-0.55, aLx=-0.5, aLy=3.0, aRx=0.7, aRy=3.0, fL=1, fR=1)),
    (31, P(SHOCK, lean=-4, squash=0.93, hop=0.07, hat_lift=0.24, hat_tilt=13, aLx=-1.25, aLy=4.15, aRx=1.5, aRy=4.15, fL=1, fR=1, look=-0.5)),
    (37, P(GRIN, lean=4, tilt=-8, look=-0.55, aLx=-0.7, aLy=3.5, aRx=1.15, aRy=3.5, fL=1, fR=1))])
cam_keys(16, [(0, (IX - 0.7, -2.6, 2.4), (IX + 1.6, 3.5, 1.6), 30),
              (19, (IX - 0.1, -1.85, 2.25), (IX + 1.85, 3.45, 1.62), 31),
              (37, (IX - 0.1, -1.85, 2.25), (IX + 1.85, 3.45, 1.62), 31)])
# Shot 18 (f749-779) again and again: bucket splash + pulls, faster
def bucket_path(lf, f):
    if lf < 3 or 12 <= lf < 17 or lf >= 27: return Vector((IX + 2.95, 3.55, 1.05))
    u = pulse(lf, 3, 12) if lf < 12 else pulse(lf, 17, 27)
    return Vector((IX + 2.95 - 0.55 * u, 3.55 - 0.25 * u, 1.05 + 0.85 * u))
stage(17, "heroine", (IX + 0.55, 2.75, 0), [
    (0, P(PROUD, lean=6, look=0.5, **GRIP_R)),
    (8, P(DEADPAN, lean=2, squash=0.96, look=0.55, **GRIP_R)),
    (15, P(SMIRK, lean=11, squash=1.03, look=0.5, **GRIP_R)),
    (21, P(DEADPAN, lean=3, squash=0.96, look=0.55, **GRIP_R)),
    (27, P(PROUD, lean=11, squash=1.03, look=0.45, **GRIP_R)),
    (30, P(PROUD, lean=5, tilt=11, look=0.3, **GRIP_R))], grabR=knob_grab("demo"), hat=False)
stage(17, "maker", (IX + 3.15, 3.3, 0), [
    (0, P(GRIN, lean=6, look=-0.5, gR=1, fR=1, aLx=-0.6, aLy=3.2, fL=1)),
    (7, P(GRIN, lean=13, look=-0.55, gR=1, fR=1, aLx=-1.0, aLy=3.9, fL=1)),
    (14, P(LAUGH, lean=5, look=-0.5, gR=1, fR=1)),
    (21, P(GRIN, lean=14, look=-0.55, gR=1, fR=1, aLx=-1.0, aLy=3.95, fL=1)),
    (26, P(LAUGH, lean=6, look=-0.45, aLx=-0.85, aLy=3.8, aRx=1.3, aRy=3.8, fL=1, fR=1)),
    (28, P(GRIN, lean=4, aLx=-0.35, aLy=3.85, aRx=0.75, aRy=3.85, fL=1, fR=1)),
    (30, P(GRIN, lean=5, aLx=-0.75, aLy=3.65, aRx=1.15, aRy=3.65, fL=1, fR=1))], grabR=bucket_path)
cam_keys(17, [(0, (IX - 0.3, -2.0, 2.3), (IX + 1.75, 3.45, 1.62), 31),
              (6, (IX + 0.0, -1.65, 2.2), (IX + 1.9, 3.45, 1.64), 32),
              (30, (IX + 0.0, -1.65, 2.2), (IX + 1.9, 3.45, 1.64), 32)])
# Shot 19 (f780-844) 1903 patent: counter travel -> stamp -> INSERT read; land lf26 before "patent" f814
def stamp_path(lf, f):
    z = seg(lf, [(0, 1.52), (18, 1.52), (26, 2.08), (30, 1.47), (36, 1.47), (44, 1.72), (64, 1.72)])
    return Vector((IX - 1.35, 5.5, z))
stage(18, "clerk", (IX - 1.55, 6.15, 0), [
    (0, P(DEADPAN, lean=8, look=-0.3, gR=1, fR=1, aLx=-0.5, aLy=3.15, fL=1)),
    (18, P(DEADPAN, lean=6, brow=-0.05, look=0.15, gR=1, fR=1, aLx=-0.5, aLy=3.15, fL=1)),
    (26, P(DEADPAN, lean=-5, squash=1.04, look=0.25, gR=1, fR=1, aLx=-0.7, aLy=3.4, fL=1)),
    (30, P(PROUD, lean=13, squash=0.93, look=0.25, gR=1, fR=1, aLx=-0.5, aLy=3.15, fL=1)),
    (40, P(DEADPAN, lean=9, aRx=1.45, aRy=3.25, fR=1, look=-0.35, aLx=-0.5, aLy=3.15, fL=1)),
    (52, P(DEADPAN, lean=6, tilt=6, look=0.45, aRx=1.3, aRy=3.4, fR=1, aLx=-0.5, aLy=3.15, fL=1)),
    (64, P(DEADPAN, lean=8, look=0.5, aRx=1.2, aRy=3.3, fR=1, aLx=-0.5, aLy=3.15, fL=1))], grabR=stamp_path)
stage(18, "heroine", (IX - 1.05, 3.65, 0), [
    (0, P(DEADPAN, lean=5, tilt=7, look=0.45, aLx=-0.4, aLy=3.35, aRx=0.65, aRy=3.35, fL=1, fR=1)),
    (26, P(DEADPAN, lean=7, brow_lift=0.07, look=0.5, aLx=-0.4, aLy=3.35, aRx=0.65, aRy=3.35, fL=1, fR=1)),
    (32, P(SHOCK, lean=3, squash=0.96, look=0.5, aLx=-0.7, aLy=3.7, aRx=1.0, aRy=3.7, fL=1, fR=1)),
    (44, P(PROUD, lean=6, tilt=8, look=0.3, aLx=-0.55, aLy=3.75, aRx=0.85, aRy=3.75, fL=1, fR=1)),
    (64, P(PROUD, lean=5, tilt=7, look=0.15, aLx=-0.55, aLy=3.8, aRx=0.85, aRy=3.8, fL=1, fR=1))], hat=False)
walk_stage(18, "extra2", (IX + 4.2, 7.5, 0), (IX + 1.6, 7.5, 0), 0, 52,
           [(0, P(DEADPAN, turn=0.82, dir=-1, lean=-9, pL=1, pR=1, aLx=-0.5, aLy=3.4, aRx=0.7, aRy=3.4, fL=1, fR=1))],
           period=12, dir_=-1)
cam_keys(18, [(0, (IX - 2.5, -1.6, 2.3), (IX - 0.9, 5.2, 1.55), 31),
              (26, (IX - 1.15, 0.15, 2.0), (IX - 0.75, 4.9, 1.58), 34),
              (64, (IX - 1.15, 0.15, 2.0), (IX - 0.75, 4.9, 1.58), 34)])
# Shot 20 (f845-898) offered to company; land lf11 before "company" f864
stage(19, "heroine", (IX + 0.55, 2.75, 0), [
    (0, P(DEADPAN, lean=5, tilt=-6, look=-0.4, aLx=-0.55, aLy=3.7, aRx=0.8, aRy=3.7, fL=1, fR=1)),
    (12, P(DEADPAN, lean=6, look=0.45, **GRIP_R)),
    (21, P(DEADPAN, lean=2, squash=0.96, look=0.5, **GRIP_R)),
    (30, P(SMIRK, lean=11, squash=1.03, look=0.45, **GRIP_R)),
    (42, P(PROUD, lean=5, tilt=-7, look=-0.45, **GRIP_R)),
    (53, P(PROUD, lean=5, tilt=-6, look=-0.4, **GRIP_R))], grabR=knob_grab("demo"), hat=False)
stage(19, "company_a", (IX - 0.7, 6.6, 0), [
    (0, P(DEADPAN, lean=9, look=0.55, aRx=1.55, aRy=3.6, fR=1, brow=-0.06)),
    (10, P(DEADPAN, lean=11, look=0.6, aRx=1.7, aRy=3.85, fR=1)),
    (16, P(DEADPAN, lean=8, look=0.55, aRx=1.35, aRy=3.45, fR=1)),
    (30, P(DEADPAN, lean=12, look=0.6, aLx=-0.6, aLy=3.2, aRx=1.0, aRy=3.2, fL=1, fR=1)),
    (42, P(DEADPAN, lean=10, eo=0.4, look=0.55, aLx=-0.6, aLy=3.2, aRx=1.0, aRy=3.2, fL=1, fR=1)),
    (53, P(SMIRK, lean=8, look=0.5, aLx=-0.6, aLy=3.2, aRx=1.0, aRy=3.2, fL=1, fR=1))])
stage(19, "company_b", (IX + 2.7, 6.6, 0), [
    (0, P(SLEEPY, lean=7, tilt=-13, look=-0.2, aLx=-0.45, aLy=3.25, aRx=0.7, aRy=3.25, fL=1, fR=1)),
    (14, P(SLEEPY, lean=9, tilt=-16, squash=0.97, aLx=-0.45, aLy=3.25, aRx=0.7, aRy=3.25, fL=1, fR=1)),
    (28, P(SLEEPY, lean=7, tilt=-12, aLx=-0.45, aLy=3.25, aRx=0.7, aRy=3.25, fL=1, fR=1)),
    (36, P(SHOCK, lean=2, squash=0.94, hop=0.05, hat_lift=0.18, look=-0.5, aLx=-0.8, aLy=3.7, aRx=1.1, aRy=3.7, fL=1, fR=1)),
    (53, P(DEADPAN, lean=8, look=-0.5, aLx=-0.45, aLy=3.25, aRx=0.7, aRy=3.25, fL=1, fR=1))])
cam_keys(19, [(0, (IX - 1.7, -2.8, 2.55), (IX + 0.9, 4.6, 1.6), 29),
              (11, (IX - 0.55, -1.5, 2.25), (IX + 1.15, 4.4, 1.62), 31),
              (53, (IX - 0.55, -1.5, 2.25), (IX + 1.15, 4.4, 1.62), 31)])
# Shot 21 (f899-957) they laughed; camera landed at start, drift to heroine re-land lf22 before "never" f929
def laugh_keys(ph, dur=58):
    ks = [(0, P(DEADPAN, lean=9, eo=0.45, look=0.5, aLx=-0.6, aLy=3.2, aRx=1.0, aRy=3.2, fL=1, fR=1)),
          (5, P(SMIRK, lean=7, squash=0.97, look=0.5, aLx=-0.6, aLy=3.3, aRx=1.0, aRy=3.3, fL=1, fR=1))]
    for lf in range(9, dur, 6):
        s = 1 if ((lf // 6 + ph) % 2) else -1
        ks.append((lf, P(LAUGH, lean=6 + 7 * s, squash=0.93 + 0.05 * s, hop=0.03 * abs(s), tilt=10 * s,
                         hat_tilt=9 * s, aLx=-0.55, aLy=3.15, aRx=0.85 + 0.45 * s, aRy=3.1 - 0.55 * s, fL=1, fR=1,
                         lRx=0.75, lRy=0.35 * abs(s))))
    return ks
stage(20, "company_a", (IX - 0.7, 6.6, 0), laugh_keys(0))
stage(20, "company_b", (IX + 2.7, 6.6, 0), laugh_keys(1))
stage(20, "heroine", (IX + 0.55, 2.75, 0), [
    (0, P(PROUD, lean=5, tilt=-6, look=-0.45, **GRIP_R)),
    (12, P(DEADPAN, lean=4, tilt=-5, look=-0.5, **GRIP_R)),
    (28, P(DEADPAN, lean=3, eo=0.55, look=-0.4, aRx=1.05, aRy=3.3, fR=1)),
    (42, P(DEADPAN, lean=2, eo=0.5, tilt=4, look=0.05, aRx=0.95, aRy=2.7, fR=1)),
    (58, P(DEADPAN, lean=2, eo=0.55, tilt=5, look=0.1))], grabR=knob_grab("demo"), hat=False)
cam_keys(20, [(0, (IX + 0.35, -0.85, 2.2), (IX + 1.35, 5.4, 1.68), 32),
              (14, (IX + 0.35, -0.85, 2.2), (IX + 1.35, 5.4, 1.68), 32),
              (22, (IX - 0.05, -0.7, 2.15), (IX + 0.85, 4.6, 1.66), 32),
              (58, (IX - 0.05, -0.7, 2.15), (IX + 0.85, 4.6, 1.66), 32)])
# Shot 22 (f958-1014) distract: walks watching blade into tyre shelf; land lf11 before "blade" f977
walk_stage(21, "company_a", (IX + 0.55, 2.7, 0), (IX + 2.95, 4.9, 0), 8, 36,
           [(0, P(DEADPAN, lean=8, look=0.6, gR=1, fR=1)),
            (8, P(DEADPAN, turn=0.7, dir=1, lean=10, pL=1, pR=1, look=-0.65, tilt=-12)),
            (22, P(DEADPAN, turn=0.7, dir=1, lean=11, pL=1, pR=1, look=-0.7, tilt=-14, aRx=1.3, aRy=3.5, fR=1))],
           period=12, dir_=1, grabR=knob_grab("demo"))
stage(21, "company_a", None, [
    (38, P(SHOCK, lean=16, squash=0.88, hat_tilt=34, hat_lift=-0.06, aLx=-1.3, aLy=4.2, aRx=1.6, aRy=4.2, fL=1, fR=1, look=0.3)),
    (46, P(DEADPAN, lean=8, hat_tilt=22, aRx=1.15, aRy=5.15, fR=1, look=-0.55, tilt=-9)),
    (56, P(DEADPAN, lean=7, hat_tilt=4, look=-0.6, tilt=-10, aRx=1.0, aRy=3.4, fR=1))])
stage(21, "company_b", (IX + 2.7, 6.6, 0), [
    (0, P(DEADPAN, lean=8, look=-0.55, aRx=1.5, aRy=3.9, fR=1, brow=-0.08)),
    (24, P(DEADPAN, lean=9, look=-0.6, aRx=1.6, aRy=4.05, fR=1)),
    (40, P(DEADPAN, lean=10, tilt=9, look=-0.5, aRx=1.2, aRy=3.5, fR=1)),
    (50, P(DEADPAN, lean=11, tilt=-4, squash=0.97, look=-0.45, aLx=-0.5, aLy=3.3, aRx=0.75, aRy=3.3, fL=1, fR=1)),
    (56, P(DEADPAN, lean=10, tilt=5, look=-0.45, aLx=-0.5, aLy=3.3, aRx=0.75, aRy=3.3, fL=1, fR=1))])
stage(21, "heroine", (IX - 0.75, 2.9, 0), [
    (0, P(FOLD, DEADPAN, tilt=6, look=0.55)),
    (30, P(FOLD, DEADPAN, tilt=8, look=0.65)),
    (40, P(DEADPAN, lean=4, tilt=10, look=0.6, aRx=0.72, aRy=4.85, fR=1, aLx=-0.5, aLy=3.0, fL=1)),
    (56, P(SAD, lean=4, tilt=9, look=0.55, aRx=0.75, aRy=4.8, fR=1, aLx=-0.5, aLy=3.0, fL=1))], hat=False)
cam_keys(21, [(0, (IX - 0.45, -1.5, 2.25), (IX + 1.35, 4.2, 1.62), 31),
              (11, (IX + 0.05, -0.95, 2.15), (IX + 1.7, 4.2, 1.64), 32),
              (56, (IX + 0.05, -0.95, 2.15), (IX + 1.7, 4.2, 1.64), 32)])
# Shot 23 (f1015-1058) patent unused (absence beat); land lf21 before "unused" f1044
cam_keys(22, [(0, (IX + 0.7, 3.9, 2.15), (IX + 2.45, 8.5, 2.0), 33),
              (21, (IX + 1.05, 4.55, 2.08), (IX + 2.5, 8.5, 1.98), 34),
              (36, (IX + 1.05, 4.55, 2.08), (IX + 2.5, 8.5, 1.98), 34),
              (43, (IX + 1.7, 5.6, 2.1), (IX + 3.4, 9.3, 2.3), 34)])
# Shot 24 (f1059-1116) storms blinding drivers: blind cars DRIVING; land WS lf6 before "blinding" f1073
stage(23, "driver", early_root(0, -0.55, -0.45, 0.32), [
    (0, P(STRAIN, **SEAT, lean=20, turn=0.55, dir=1, look=0.65, red=0.38, aRx=1.5, aRy=3.9, fR=1, aLx=-0.4, aLy=3.2, fL=1)),
    (18, P(STRAIN, **SEAT, lean=22, turn=0.55, dir=1, look=0.68, red=0.42, aRx=1.65, aRy=4.15, fR=1, aLx=-0.4, aLy=3.2, fL=1)),
    (34, P(SAD, **SEAT, lean=12, look=0.4, red=0.42, aLx=-0.3, aLy=3.2, aRx=1.1, aRy=3.2, fL=1, fR=1)),
    (57, P(SAD, **SEAT, lean=10, tilt=8, look=0.35, red=0.4, aLx=-0.3, aLy=3.2, aRx=1.1, aRy=3.2, fL=1, fR=1))])
stage(23, "driver2", early_root(1, -0.55, -0.45, 0.32), [
    (0, P(STRAIN, **SEAT, lean=19, turn=0.55, dir=-1, look=-0.6, red=0.35, aLx=-1.45, aLy=3.9, fL=1, aRx=0.7, aRy=3.2, fR=1)),
    (28, P(STRAIN, **SEAT, lean=21, turn=0.55, dir=-1, look=-0.62, red=0.4, aLx=-1.6, aLy=4.1, fL=1, aRx=0.7, aRy=3.2, fR=1)),
    (57, P(SAD, **SEAT, lean=14, look=-0.4, red=0.38, aLx=-0.3, aLy=3.2, aRx=1.1, aRy=3.2, fL=1, fR=1))])
stage(23, "extra1", early_root(2, -0.55, 0.1, 0.32), [
    (0, P(DEADPAN, **SEAT, lean=12, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1, look=0.35)),
    (57, P(DEADPAN, **SEAT, lean=13, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1, look=0.4))])
walk_stage(23, "extra0", (7.5, 0.6, 0), (-7.5, 0.6, 0), 0, 57,
           [(0, P(DEADPAN, turn=0.82, dir=-1, lean=-16, pL=1, pR=1, tilt=-9, aLx=-0.6, aLy=4.4, fL=1))],
           period=9, dir_=-1)
cam_keys(23, [(0, (-1.6, -6.8, 3.1), (0.2, 4.2, 1.65), 28),
              (6, (-1.25, -6.15, 2.95), (0.35, 4.2, 1.68), 28),
              (57, (-1.25, -6.15, 2.95), (0.35, 4.2, 1.68), 28)])
# Shot 25 (f1117-1162) years passed LOCKED lapse, traffic accelerates
stage(24, "driver", early_root(0, -0.55, 0.1, 0.32), [
    (0, P(DEADPAN, **SEAT, lean=10, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1)),
    (45, P(DEADPAN, **SEAT, lean=11, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1))])
stage(24, "driver2", early_root(1, -0.55, 0.1, 0.32), [
    (0, P(DEADPAN, **SEAT, lean=10, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1)),
    (45, P(DEADPAN, **SEAT, lean=11, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1))])
walk_stage(24, "extra2", (-8.5, 0.65, 0), (8.5, 0.65, 0), 0, 45,
           [(0, P(DEADPAN, turn=0.82, dir=1, lean=11, pL=1, pR=1))], period=8, dir_=1)
cam_keys(24, [(0, (-1.25, -6.15, 2.95), (0.35, 4.2, 1.68), 28),
              (45, (-1.25, -6.15, 2.95), (0.35, 4.2, 1.68), 28)])
# Shot 26 (f1163-1202) closed cabins common, cars stream; pull EWS land lf21
for _nm, _ci in (("modern0", 0), ("modern1", 1), ("modern2", 2)):
    stage(25, _nm, mcar_root(_ci, -0.55, 0.1, -0.02), [
        (0, P(DEADPAN, **SEAT, lean=8, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1, look=0.3)),
        (39, P(DEADPAN, **SEAT, lean=9, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1, look=0.35))])
walk_stage(25, "extra3", (MX - 7.5, 0.65, 0), (MX + 7.5, 0.65, 0), 0, 39,
           [(0, P(DEADPAN, turn=0.82, dir=1, lean=10, pL=1, pR=1, aRx=1.25, aRy=4.5, fR=1))], period=10, dir_=1)
cam_keys(25, [(0, (MX - 1.25, -6.15, 2.95), (MX + 0.35, 4.2, 1.68), 28),
              (13, (MX - 1.25, -6.15, 2.95), (MX + 0.35, 4.2, 1.68), 28),
              (21, (MX - 1.7, -7.6, 3.5), (MX + 0.3, 4.6, 1.7), 27),
              (39, (MX - 1.7, -7.6, 3.5), (MX + 0.3, 4.6, 1.7), 27)])
# Shot 27 (f1203-1242) every driver finally: sleeve-wipe fog staggered; land lf23 before "finally" f1234
def sleeve_keys(ph):
    ks = []
    for lf in range(0, 40, 8):
        s = 1 if ((lf // 8 + ph) % 2) else -1
        ks.append((lf, P(STRAIN, **SEAT, lean=11, look=0.45, aRx=1.35 + 0.35 * s, aRy=3.95 + 0.3 * s, fR=1,
                         aLx=-0.3, aLy=3.2, fL=1)))
    ks.append((39, P(SAD, **SEAT, lean=10, look=0.4, aRx=1.2, aRy=3.6, fR=1, aLx=-0.3, aLy=3.2, fL=1)))
    return ks
for _nm, _ci, _ph in (("modern0", 0, 0), ("modern1", 1, 1), ("modern2", 2, 2)):
    stage(26, _nm, mcar_root(_ci, -0.55, 0.1, 0.38), sleeve_keys(_ph))
cam_keys(26, [(0, (MX - 2.6, -4.6, 2.5), (MX - 0.6, 3.8, 1.6), 30),
              (23, (MX - 1.7, -3.7, 2.32), (MX - 0.15, 3.8, 1.62), 31),
              (39, (MX - 1.7, -3.7, 2.32), (MX - 0.15, 3.8, 1.62), 31)])
# Shot 28 (f1243-1277) needed clear glass MCU driver inside cabin; land lf7 before "glass" f1258
stage(27, "modern0", mcar_root(0, -0.55, 0.05, -0.02), [
    (0, P(STRAIN, **SEAT, lean=12, look=0.45, aRx=1.7, aRy=4.25, fR=1, aLx=-0.3, aLy=3.2, fL=1)),
    (8, P(DEADPAN, **SEAT, lean=9, look=0.45, aRx=1.25, aRy=3.7, fR=1, aLx=-0.3, aLy=3.2, fL=1)),
    (12, P(STRAIN, **SEAT, lean=13, squash=0.97, look=0.48, aRx=1.05, aRy=3.75, fR=1, aLx=-0.3, aLy=3.2, fL=1)),
    (20, P(STRAIN, **SEAT, lean=14, look=0.5, aRx=1.85, aRy=4.4, fR=1, aLx=-0.3, aLy=3.2, fL=1)),
    (27, P(SAD, **SEAT, lean=13, tilt=9, look=0.45, aRx=1.15, aRy=3.55, fR=1, aLx=-0.3, aLy=3.2, fL=1)),
    (34, P(SAD, **SEAT, lean=11, tilt=-8, look=0.35, aLx=-0.25, aLy=3.2, aRx=1.1, aRy=3.2, fL=1, fR=1))])
stage(27, "modern1", mcar_root(1, -0.55, 0.1, 0.38), sleeve_keys(1))
cam_keys(27, [(0, (MX - 2.15, -1.55, 2.05), (MX - 0.9, 2.9, 1.5), 34),
              (7, (MX - 1.95, -1.2, 2.0), (MX - 0.75, 2.9, 1.52), 35),
              (34, (MX - 1.95, -1.2, 2.0), (MX - 0.75, 2.9, 1.52), 35)])
# Shot 29 (f1278-1310) patent expired INSERT, traffic behind; land lf2 before "expired" f1288
stage(28, "modern1", mcar_root(1, -0.55, 0.1, -0.02), [
    (0, P(DEADPAN, **SEAT, lean=8, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1)),
    (32, P(DEADPAN, **SEAT, lean=9, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1))])
cam_keys(28, [(0, (MX + 0.55, -2.35, 1.95), (MX + 1.5, 0.85, 1.28), 34),
              (2, (MX + 0.7, -2.1, 1.92), (MX + 1.52, 0.85, 1.27), 35),
              (32, (MX + 0.7, -2.1, 1.92), (MX + 1.52, 0.85, 1.27), 35)])
# Shot 30 (f1311-1351) wipers standard: new car drives in, wiper clears, drives on; land lf6 before "standard" f1325
stage(29, "modern0", mcar_root(0, -0.55, 0.05, -0.02), [
    (0, P(DEADPAN, **SEAT, lean=8, look=0.3, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1)),
    (12, P(DEADPAN, **SEAT, lean=9, look=0.45, aRx=1.45, aRy=3.55, fR=1, aLx=-0.3, aLy=3.2, fL=1)),
    (22, P(SMIRK, **SEAT, lean=8, tilt=7, look=0.4, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1)),
    (40, P(DEADPAN, **SEAT, lean=8, look=0.3, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1))])
stage(29, "modern2", mcar_root(2, -0.55, 0.1, -0.02), [
    (0, P(DEADPAN, **SEAT, lean=8, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1)),
    (40, P(DEADPAN, **SEAT, lean=9, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1))])
cam_keys(29, [(0, (MX - 2.9, -4.4, 2.45), (MX - 0.7, 3.2, 1.55), 30),
              (6, (MX - 2.15, -3.7, 2.3), (MX - 0.25, 3.2, 1.58), 31),
              (40, (MX - 2.15, -3.7, 2.3), (MX - 0.25, 3.2, 1.58), 31)])
# Shot 31 (f1352-1389) earned almost nothing: empty purse, coin rolls, cars pass; land lf5 before "nothing" f1365
stage(30, "heroine_old", (MX - 0.85, 0.65, 0), [
    (0, P(DEADPAN, lean=9, tilt=10, look=0.15, aLx=-0.42, aLy=3.35, aRx=0.62, aRy=3.35, fL=1, fR=1)),
    (7, P(DEADPAN, lean=11, squash=0.97, tilt=12, look=0.1, aLx=-0.42, aLy=3.5, aRx=0.62, aRy=3.5, fL=1, fR=1)),
    (13, P(SHOCK, lean=12, ew=0.7, tilt=13, look=0.2, aLx=-0.5, aLy=3.45, aRx=0.75, aRy=3.3, fL=1, fR=1)),
    (22, P(SAD, lean=10, tilt=-11, look=0.55, aLx=-0.45, aLy=3.3, aRx=0.7, aRy=3.25, fL=1, fR=1)),
    (30, P(SHRUG, SAD, tilt=8, look=0.2)),
    (37, P(SMIRK, lean=4, tilt=7, look=0.3, aLx=-0.5, aLy=3.0, aRx=0.7, aRy=3.0, fL=1, fR=1))])
stage(30, "modern1", mcar_root(1, -0.55, 0.1, -0.02), [
    (0, P(DEADPAN, **SEAT, lean=8, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1)),
    (37, P(DEADPAN, **SEAT, lean=9, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1))])
cam_keys(30, [(0, (MX - 1.85, -3.3, 2.15), (MX - 0.55, 1.6, 1.42), 33),
              (5, (MX - 1.6, -2.85, 2.08), (MX - 0.45, 1.6, 1.44), 34),
              (37, (MX - 1.6, -2.85, 2.08), (MX - 0.45, 1.6, 1.44), 34)])
# Shot 32 (f1390-1426) saved countless journeys: traffic streams, she watches/nods; pull-out
stage(31, "heroine_old", (MX - 0.85, 0.65, 0), [
    (0, P(SMIRK, lean=4, tilt=7, look=0.3, aLx=-0.5, aLy=3.0, aRx=0.7, aRy=3.0, fL=1, fR=1)),
    (10, P(DEADPAN, lean=3, squash=0.98, look=0.55, tilt=9, aLx=-0.5, aLy=2.95, aRx=0.7, aRy=2.95, fL=1, fR=1)),
    (20, P(SMIRK, lean=4, look=-0.45, tilt=-8, aLx=-0.5, aLy=2.9, aRx=0.7, aRy=2.9, fL=1, fR=1)),
    (28, P(PROUD, lean=2, tilt=6, look=0.15, aLx=-0.45, aLy=2.85, aRx=0.65, aRy=2.85, fL=1, fR=1)),
    (36, P(PROUD, lean=2, tilt=5, look=0.2, aLx=-0.45, aLy=2.85, aRx=0.65, aRy=2.85, fL=1, fR=1))])
for _nm, _ci in (("modern0", 0), ("modern1", 1)):
    stage(31, _nm, mcar_root(_ci, -0.55, 0.1, -0.02), [
        (0, P(DEADPAN, **SEAT, lean=8, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1)),
        (36, P(DEADPAN, **SEAT, lean=9, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1))])
cam_keys(31, [(0, (MX - 1.6, -2.85, 2.08), (MX - 0.45, 1.6, 1.44), 34),
              (18, (MX - 2.15, -4.3, 2.45), (MX - 0.25, 2.6, 1.55), 31),
              (36, (MX - 2.15, -4.3, 2.45), (MX - 0.25, 2.6, 1.55), 31)])
# Shot 33 (f1427-1462) every car: EWS, heroine INSIDE nearest car; pull lands at start, drift-hold
stage(32, "heroine_old", mcar_root(0, 0.32, 0.05, -0.02), [
    (0, P(SMIRK, **SEAT, lean=5, tilt=7, look=0.35, aLx=-0.4, aLy=3.05, aRx=0.6, aRy=3.05, fL=1, fR=1)),
    (18, P(PROUD, **SEAT, lean=5, tilt=8, look=0.4, aLx=-0.4, aLy=3.05, aRx=0.6, aRy=3.05, fL=1, fR=1)),
    (35, P(PROUD, **SEAT, lean=5, tilt=7, look=0.35, aLx=-0.4, aLy=3.05, aRx=0.6, aRy=3.05, fL=1, fR=1))])
stage(32, "modern0", mcar_root(0, -0.8, 0.05, -0.02), [
    (0, P(DEADPAN, **SEAT, lean=8, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1, look=0.3)),
    (35, P(GRIN, **SEAT, lean=8, tilt=-6, look=-0.35, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1))])
for _nm, _ci in (("modern1", 1), ("modern2", 2)):
    stage(32, _nm, mcar_root(_ci, -0.55, 0.1, -0.02), [
        (0, P(DEADPAN, **SEAT, lean=8, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1)),
        (35, P(DEADPAN, **SEAT, lean=9, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1))])
walk_stage(32, "extra3", (MX + 7.5, 0.65, 0), (MX - 7.5, 0.65, 0), 0, 35,
           [(0, P(DEADPAN, turn=0.82, dir=-1, lean=-10, pL=1, pR=1, aRx=1.25, aRy=4.5, fR=1))], period=10, dir_=-1)
cam_keys(32, [(0, (MX - 2.6, -7.9, 3.7), (MX + 0.2, 4.4, 1.65), 27),
              (35, (MX - 2.35, -7.45, 3.55), (MX + 0.3, 4.4, 1.65), 27)])
# Shot 34 (f1463-1526) payoff INSIDE car: wiper sweeps on "wiper" lf29, her nod, moving hold to f1526
stage(33, "heroine_old", mcar_root(0, 0.32, 0.05, -0.02), [
    (0, P(SMIRK, **SEAT, lean=5, tilt=7, look=0.4, aLx=-0.4, aLy=3.05, aRx=0.6, aRy=3.05, fL=1, fR=1)),
    (15, P(DEADPAN, **SEAT, lean=4, squash=0.98, look=0.45, tilt=8, aLx=-0.4, aLy=3.05, aRx=0.6, aRy=3.05, fL=1, fR=1)),
    (24, P(DEADPAN, **SEAT, lean=7, tilt=12, look=0.45, aLx=-0.4, aLy=3.05, aRx=0.6, aRy=3.05, fL=1, fR=1)),
    (34, P(PROUD, **SEAT, lean=5, tilt=6, look=0.35, aLx=-0.4, aLy=3.05, aRx=0.6, aRy=3.05, fL=1, fR=1)),
    (63, P(PROUD, **SEAT, lean=5, tilt=7, look=0.3, aLx=-0.4, aLy=3.05, aRx=0.6, aRy=3.05, fL=1, fR=1))])
stage(33, "modern0", mcar_root(0, -0.8, 0.05, -0.02), [
    (0, P(DEADPAN, **SEAT, lean=8, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1, look=0.3)),
    (30, P(GRIN, **SEAT, lean=8, tilt=-7, look=-0.4, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1)),
    (63, P(DEADPAN, **SEAT, lean=8, look=0.3, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1))])
stage(33, "modern1", mcar_root(1, -0.55, 0.1, -0.02), [
    (0, P(DEADPAN, **SEAT, lean=8, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1)),
    (63, P(DEADPAN, **SEAT, lean=9, aLx=-0.15, aLy=3.2, aRx=1.15, aRy=3.2, fL=1, fR=1))])
cam_keys(33, [(0, (MX - 2.2, -4.6, 2.5), (MX - 0.4, 3.1, 1.55), 31),
              (21, (MX - 1.75, -3.8, 2.32), (MX - 0.1, 3.1, 1.58), 32),
              (63, (MX - 1.75, -3.8, 2.32), (MX - 0.1, 3.1, 1.58), 32)])

# umbrella + dust motes (secondary life)
r = prop_root("umbrella", "modern")
bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.62, radius2=0.03, depth=0.34, location=(0, 0, 0.32))
_umb = bpy.context.active_object; _umb.name = "umbrella_canopy"
_umb.data.materials.append(mat("umbrellac", "#3a4a6a", 0.8)); _umb.parent = r
cyl("umbrella_stick", (0, 0, -0.25), 0.02, 0.85, INK, rot=(0, 0, 0), parent=r)
try:
    MOTES = S.motes((IX + 1.8, 7.6, 2.1), (3.2, 2.2, 2.6), 130)
except Exception as e:
    print("motes skip", e); MOTES = None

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

def pose_frame(f, shot_override=None):
    if shot_override is None: si, lf, dur = shot_of(f)
    else:
        si = shot_override; lf = f - SHOTS[si][0]; dur = SHOTS[si][1] - SHOTS[si][0] + 1
    _s, _e, _nm, set_name, group, light, weather = SHOTS[si]
    loc, look, lens = CAM_KEYS[si].at(lf)
    cam.location = loc; cam.data.lens = lens; cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (look - loc).to_track_quat("-Z", "Y")
    cam.data.dof.focus_distance = max(0.6, (look - loc).length)
    # Flush camera matrix_world before toonrig pose(): rig to_plane() reads
    # cam.matrix_world; on a chunk's first frame it is still identity at the
    # origin, so ground-level roots (z=0) made t=0 -> ZeroDivisionError in
    # toonrig.to_plane (failed chunks 78/386/463/617/1079/1156 starts).
    bpy.context.view_layer.update()
    # light (time-lapse shot 25 relights in locked frame, clouds race)
    if si == 24:
        if lf < 15: set_light("cold", "dusk", smoother(lf / 15))
        elif lf < 32: set_light("dusk", "bright", smoother((lf - 15) / 17))
        else: set_light("bright")
        if SKY_MAP: SKY_MAP.inputs["Rotation"].default_value = (0, 0, math.radians(28 * smoother(lf / 45)))
    else:
        set_light(light)
        if SKY_MAP: SKY_MAP.inputs["Rotation"].default_value = (0, 0, math.radians(0.35 * f / 24.0))
    for sname, objs in SET_OBJS.items():
        for o in objs: o.hide_render = (sname != set_name)
    for gname, objs in GROUPS.items():
        vis = (group == gname) or (gname == "shelf" and si == 22)
        for o in objs:
            o.hide_render = not vis
            for ch in o.children_recursive: ch.hide_render = not vis
    if MOTES: MOTES.hide_render = set_name != "interior"
    # vehicles: position by track, wheels turn by distance, suspension bob/rock
    scx = SC_X(f); speed = abs(SC_X(f + 1) - SC_X(f - 1)) / 2
    STREETCAR["root"].location = (scx, 6.2, 0.018 * math.sin(f / 6.5) * min(1, speed * 8))
    STREETCAR["root"].rotation_euler = (0.007 * math.sin(f / 8.0) * min(1, speed * 8), 0, 0)
    for piv, r_ in STREETCAR["wheels"]: piv.rotation_euler = (0, -scx / r_, 0)
    set_hide(STREETCAR["root"], set_name != "street")
    for i, veh in enumerate((EARLY1, EARLY2, EARLY3)):
        x = EARLY_X(i, f)
        veh["root"].location = (x, EARLY_Y[i], 0.016 * math.sin(f / 5.5 + i * 2) )
        veh["root"].rotation_euler = (0.009 * math.sin(f / 7.0 + i), 0, 0)
        for piv, r_ in veh["wheels"]: piv.rotation_euler = (0, -x / r_, 0)
        win_z = 1.72 - 0.58 * (smoother((lf - 6) / 20) if si == 9 else (1.0 if si == 10 else 0.0))
        veh["sidewin"].location = (-0.55, -0.78, win_z)
        set_hide(veh["root"], set_name != "street")
    for i, veh in enumerate(MCARS):
        x = MCAR_X(i, f); y = MCAR_Y[i]
        if si == 27 and i == 2 and lf >= 28:  # foreground wipe car crosses lens (shot 28 -> 29)
            x = MX + 7.5 - 15 * smoother((lf - 28) / 7); y = 1.15
        veh["root"].location = (x, y, 0.01 * math.sin(f / 6.0 + i * 1.7))
        for piv, r_ in veh["wheels"]: piv.rotation_euler = (0, -x / r_, 0)
        blade, sweep = veh["wiper"]
        if si == 29 and i == 0:  # factory wiper first sweep on cue
            if lf < 13: ang, clr = -0.75, -0.75
            elif lf < 22: ang = -0.75 + 1.5 * smoother((lf - 13) / 9); clr = ang
            elif lf < 30: ang, clr = 0.75, 0.75
            else: ang, clr = wiper_cycle(f, 38, 0)
        elif si == 33 and i == 0:  # payoff sweep exactly on "wiper" (lf29)
            if lf < 24: ang, clr = -0.75, -0.75
            elif lf < 33: ang = -0.75 + 1.5 * smoother((lf - 24) / 9); clr = ang
            else: ang, clr = wiper_cycle(f, 38, 20)
        elif si == 27 and i == 0:  # fog floods back after sleeve wipe
            ang, clr = -0.75, seg(lf, [(0, -0.2), (20, 0.55), (34, -0.75)])
        else:
            ang, clr = wiper_cycle(f, 38, i * 13)
        blade.rotation_euler = (0, -ang, 0); sweep.outputs[0].default_value = clr
        set_hide(veh["root"], set_name != "modern")
    # hero rigs
    set_rig("street", *street_rig_angles(f))
    demo_ang, demo_clr = demo_rig_angles(f)
    if si == 15 and 28 <= lf <= 36:  # maker spins blade once by hand
        demo_ang = -BLADE_MAX + 2 * BLADE_MAX * smoother((lf - 28) / 8); demo_clr = demo_ang
    set_rig("demo", demo_ang, demo_clr)
    set_rig("model", *model_rig_angles(f))
    set_hide(DEMO["root"], not (set_name == "interior" and si in (14, 15, 16, 17, 19, 20, 21)))
    set_hide(MODEL["root"], si != 13)
    # cabin window fog (shots 06-08)
    if si == 5: CABWIN_FOG.outputs[0].default_value = 0.55; CABWIN_R.outputs[0].default_value = 0.0
    elif si == 6:
        CABWIN_FOG.outputs[0].default_value = seg(lf, [(0, 0.62), (42, 0.96)])
        CABWIN_R.outputs[0].default_value = seg(lf, [(0, 0.0), (12, 0.0), (26, 0.34), (42, 0.03)])
    elif si == 7: CABWIN_FOG.outputs[0].default_value = 0.92; CABWIN_R.outputs[0].default_value = 0.05
    else: CABWIN_FOG.outputs[0].default_value = 0.85; CABWIN_R.outputs[0].default_value = 0.0
    cabwin.hide_render = si not in (5, 6, 7)
    # sketch paper: desk -> held -> presented -> pinned
    sketch_paper.hide_render = si not in (11, 12, 13, 14, 15)
    if si in (11, 12):
        sketch_paper.location = (IX + 0.08, 4.18, 1.42); sketch_paper.rotation_euler = (math.radians(-14), 0, 0)
        SKETCH_REVEAL.outputs[0].default_value = seg(f, [(537, 0.0), (546, 0.35), (555, 0.35), (575, 1.0)])
    elif si == 13:
        sketch_paper.location = (IX - 0.62, 3.78, 1.58); sketch_paper.rotation_euler = (math.radians(-10), 0, 0.06)
        SKETCH_REVEAL.outputs[0].default_value = 1.0
    elif si == 14:
        u = smoother((lf - 12) / 12)
        sketch_paper.location = (IX - 1.32 + 0.0 * u, 3.9, 1.52); sketch_paper.rotation_euler = (math.radians(-10), 0, 0.3 * u)
    elif si == 15:
        sketch_paper.location = (IX + 0.1, 5.62, 1.78); sketch_paper.rotation_euler = (math.radians(-6), 0, 0.05 * math.sin(f / 9.0))
    # patent documents
    patent_big.hide_render = si not in (18, 19)
    if si == 18:
        u = smoother((lf - 40) / 12)
        patent_big.location = (IX - 0.95 + 0.42 * u, 5.12 - 1.18 * u, 1.44 + 0.24 * u)
        patent_big.rotation_euler = (math.radians(-14 + 6 * u), 0, 0)
    elif si == 19:
        patent_big.location = (IX - 0.35, 3.7, 1.55); patent_big.rotation_euler = (math.radians(-10), 0, 0.05)
    patent_shelf.hide_render = si != 22
    if si == 22:
        patent_shelf.rotation_euler = (math.radians(-8 + 2.5 * math.sin(f / 11.0) * pulse(lf, 8, 30)), 0, 0.02 * math.sin(f / 13.0))
    patent_exp.hide_render = si not in (28, 29)
    for i, o in enumerate(WEB):
        o.hide_render = si != 22
        if si == 22:
            s_ = seg(lf, [(0, 0.15), (10 + i * 6, 0.15), (22 + i * 6, 1.0), (43, 1.0)])
            o.scale = (1, 1, s_)
    SPIDER.hide_render = SPIDER_THREAD.hide_render = si != 22
    if si == 22:
        SPIDER.location = (IX + 3.15 + 0.12 * math.sin(f / 7.0), 8.35, seg(lf, [(0, 2.72), (26, 2.18), (43, 2.3)]))
        SPIDER_THREAD.location = (SPIDER.location.x, 8.35, (SPIDER.location.z + 3.2) / 2)
        SPIDER_THREAD.scale = (1, 1, max(0.1, (3.2 - SPIDER.location.z) / 0.9))
    ROLL_TYRE.hide_render = si != 21
    if si == 21:
        if lf < 38: ROLL_TYRE.location = (IX + 3.4, 8.9, 2.12); ROLL_TYRE.rotation_euler = (0, 0, 0)
        else:
            u = smoother((lf - 38) / 18)
            ROLL_TYRE.location = (IX + 3.4 - 2.3 * u, 8.9 - 4.6 * u, 2.12 - 1.65 * min(1, u * 2.2))
            ROLL_TYRE.rotation_euler = (0, -2.3 * u / 0.47, 0)
    for i, o in enumerate(SHELF_TYRES):
        o.rotation_euler = (0.05 * math.sin(f / 4.0 + i) * math.exp(-max(0, lf - 38) / 9.0), 0, 0) if si == 21 and lf >= 38 else (0, 0, 0)
    for i, o in enumerate(HANGTOOLS):
        o.rotation_euler = (0.06 * math.sin(f / 10.0 + i * 1.4), 0, 0)
    PENDULUM.rotation_euler = (0, 0.32 * math.sin(f / 9.0), 0)
    for nm, o in TL.items():
        on = (f // 64) % 3 == ("red", "green", "amber").index(nm)
        o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.4 if on else 0.2
    # hand props
    def show_prop(name, loc, rot=(0, 0, 0), scale=1.0):
        pr = PROPS[name]; set_hide(pr["root"], False)
        pr["root"].location = loc; pr["root"].rotation_euler = rot; pr["root"].scale = (scale,) * 3
    for pr in PROPS.values(): set_hide(pr["root"], True)
    if si in (4, 5, 7): show_prop("scraper", scraper_path(lf, f), (0.3, 0, 0.2))
    if si == 11: show_prop("pencil", pencil_path(lf, f), (0, 0, 0.4))
    if si == 12: show_prop("pencil", pencil_path13(lf, f), (0, 0, 0.4))
    if si == 14: show_prop("hammer", hammer_path(lf, f), (0.5, 0, 0))
    if si == 18: show_prop("stamp", stamp_path(lf, f))
    if si == 17: show_prop("bucket", bucket_path(lf, f), (0.55 * pulse(lf, 3, 12) + 0.55 * pulse(lf, 17, 27), 0, 0))
    if si in (19, 20, 21): show_prop("ledger", (IX + 2.7, 6.02, 1.44 + (0.05 * math.sin(f / 5.0) if si == 20 else 0)), (0.25, 0, 0.08))
    if si in (5, 6): show_prop("newspaper", (scx - 3.9, 5.9, 1.62), (0.15 * math.sin(f / 6.0), 0, 0.06 * math.sin(f / 8.0)))
    if si == 3: show_prop("parcel", (scx + 2.15, 5.72, 1.38))
    if si in (5, 7): show_prop("parcel", (scx - 1.1, 5.92, 1.18))
    if si in (30, 31):
        shake = 0.05 * math.sin(lf * 2.2) if si == 30 and 7 <= lf <= 13 else 0
        show_prop("purse", (MX - 0.85 + shake, 0.28, 1.06 + abs(shake)), (0.3, 0, shake * 3))
    if si == 30 and lf >= 13:
        if lf < 20:
            u = (lf - 13) / 7; loc = (MX - 0.8 + 0.25 * u, 0.3, 0.95 - 0.88 * u * u + 0.18 * math.sin(u * math.pi))
        else:
            u = smoother((lf - 20) / 17); loc = (MX - 0.55 + 1.35 * u, 0.3 - 0.12 * u, 0.08)
        show_prop("coin", loc, (0, (lf - 13) * 0.55, 0))
    if si == 31: show_prop("coin", (MX + 0.8, 0.18, 0.08), (0, 2.4, 0))
    if si == 25:
        ux = MX - 7.5 + 15 * smoother(lf / 39)
        show_prop("umbrella", (ux + 0.35, 0.5, 1.95), (0.12, 0, -0.1), scale=seg(lf, [(0, 0.25), (24, 0.25), (32, 1.0), (39, 1.0)]))
    if si == 32:
        ux = MX + 7.5 - 15 * smoother(lf / 35)
        show_prop("umbrella", (ux - 0.35, 0.5, 1.9), (0.3, 0, 0.25), scale=seg(lf, [(0, 1.0), (16, 1.0), (26, 0.3), (35, 0.3)]))
    # ice chips / sleet spray
    for i, o in enumerate(CHIPS):
        o.hide_render = si not in (4, 7)
        if si in (4, 7):
            ph = ((lf * 1.7 + i * 3.1) % 12) / 12
            base = scraper_path(min(lf, 29), f)
            o.location = (base.x + 0.22 * math.sin(i * 2.4) * ph, base.y - 0.12 * ph, base.z - 0.85 * ph * ph)
    for i, o in enumerate(SPRAY):
        o.hide_render = si != 17
        if si == 17:
            win = pulse(lf, 3, 12) if lf < 15 else pulse(lf, 17, 27)
            ph = ((lf * 2.3 + i * 1.7) % 9) / 9
            o.location = (IX + 2.55 - 0.75 * ph + 0.18 * math.sin(i * 2.1), 3.3 - 0.25 * ph,
                          1.75 + 0.75 * math.sin(ph * math.pi) - 0.3 * ph)
            o.scale = (max(0.01, win),) * 3
    # snowfall wrap + wind
    fall = -((f * 0.052) % 7.5); drift = ((f * 0.021) % 4.0) - 2.0
    for o, cx, sn, layer in SNOW_OBJS:
        o.location = (cx + drift * (1.6 if weather == "heavy" else 1.0), 0, fall)
        o.hide_render = (sn != set_name) or (layer == "b" and weather != "heavy")
    # characters
    vis = VISIBLE.get(si, [])
    for name, t in TOONS.items():
        if name in vis:
            t.pose(f, FACEPNG.get((name, f)))
            for o in toon_objects(t): o.hide_render = False
            if t.o_hat and (name, si) in HAT_OFF: t.o_hat.hide_render = True
        else:
            for o in toon_objects(t): o.hide_render = True
    # breath puffs (outdoor beats)
    puff_chars = [n for n in ("heroine", "driver", "heroine_old", "company_a") if n in vis]
    for i, (o, bsdf) in enumerate(PUFFS):
        if set_name != "interior" and i < len(puff_chars):
            root = _root_dispatch(puff_chars[i])(f)
            cyc = ((f + i * 11) % 30) / 30
            o.hide_render = False
            o.location = root + Vector((0.3 + 0.35 * cyc, -0.42, 1.58 + 0.12 * cyc))
            s_ = 0.5 + 1.5 * cyc; o.scale = (1.3 * s_, 0.7 * s_, 0.9 * s_)
            bsdf.inputs["Alpha"].default_value = 0.34 * math.sin(cyc * math.pi)
        else:
            o.hide_render = True
    bpy.context.view_layer.update()

# ---------------------------------------------------------------- solve (breath/blink/overlap) + mouth chatter
_words = os.path.join(HERE, "tex", "vo_words.json")
if os.path.isfile(_words):
    TOONS["heroine"].speak([(0, 3.12), (12.35, 15.2), (15.2, 17.97), (22.8, 26.82), (29.62, 31.22), (35.22, 37.44)],
                           1.0 / FPS, _words, fps=FPS, gain=0.22, nf=TOTAL)
    TOONS["heroine_old"].speak([(56.35, 59.46), (60.96, 62.58)], 1.0 / FPS, _words, fps=FPS, gain=0.22, nf=TOTAL)
_ts = time.time()
for _t in TOONS.values(): _t.solve(range(0, TOTAL))
print("solve %.1fs" % (time.time() - _ts), flush=True)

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
    jobs = [(1, "shot01_f0001")] + [((SHOTS[i][0] + SHOTS[i][1]) // 2 + 1,
                                     "shot%02d_%s" % (i + 1, SHOTS[i][2].split("_", 1)[1])) for i in range(34)]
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
    pose_frame(pf)  # hard cuts only (SKILL.md rule 15: no dissolves)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("FRAME %d %s RENDER_SECONDS %.2f" % (f, name, time.time() - tr), flush=True)
print("DONE total %.1fs" % (time.time() - t0), flush=True)
