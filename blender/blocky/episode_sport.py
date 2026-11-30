"""Episode 8 « Léa, prof de sport »: fond TOUJOURS bleu (studio), Léa en tenue de la France (maillot bleu, short blanc, casquette rouge, sifflet),
4 exercices articulés (squats, planche, fentes, sauts étoiles), étiquettes « pilule », calendrier 30 jours. Aucune musique.
    python episode_sport.py -- --voice dossier_voix --out frames [--res 540 960] [--samples 8] [--range a b] [--no-render]"""
import argparse, json, math, os, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import blocky as bk

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--voice", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--res", type=int, nargs=2, default=[540, 960])
ap.add_argument("--samples", type=int, default=8)
ap.add_argument("--range", type=int, nargs=2)
args = ap.parse_args(argv)
FPS = 24
fr = lambda t: int(round(t * FPS)) + 1
cues = json.load(open(os.path.join(args.voice, "voice.json"), encoding="utf-8"))["cues"]
END = cues[-1]["end"] + 0.25
hexc = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
col = bpy.data.collections.new("Sport")
sc.collection.children.link(col)
BLEU, BLEU_SOL = hexc("#1F5FD6"), hexc("#2B6FE8")

# --- fond bleu (monde + sol), lumiere douce
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs["Color"].default_value = (*BLEU, 1)
bg.inputs["Strength"].default_value = 1.0
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
floor = bpy.context.object
floor.scale = (60, 60, 1)
floor.data.materials.append(bk.mat("sol", BLEU_SOL, 0.55))
col.objects.link(floor); bpy.context.scene.collection.objects.unlink(floor)
bpy.ops.object.light_add(type='SUN', location=(3, -5, 8))
sun = bpy.context.object
sun.data.energy, sun.rotation_euler = 2.6, (math.radians(50), math.radians(10), math.radians(25))
bpy.ops.object.light_add(type='AREA', location=(0, -3, 3))
fill = bpy.context.object
fill.data.energy, fill.data.size = 220, 4
FONT = bpy.data.fonts.load(os.path.join(ROOT, "packs", "fonts", "Poppins-ExtraBold.ttf"))


def emissive(rgb, strength):
    m = bpy.data.materials.new("e")
    m.use_nodes = True
    n = m.node_tree.nodes; n.clear()
    e = n.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*rgb, 1); e.inputs["Strength"].default_value = strength
    o = n.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(e.outputs[0], o.inputs[0])
    return m


def box(loc, size, rgb, rough=0.5):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = size
    o.data.materials.append(bk.mat("b", rgb, rough))
    col.objects.link(o); bpy.context.scene.collection.objects.unlink(o)
    return o


def txt(text, loc, size, rgb, emit=None):
    cu = bpy.data.curves.new("t", 'FONT')
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y, cu.font = text, size, 0.004, 'CENTER', 'CENTER', FONT
    o = bpy.data.objects.new("t", cu)
    col.objects.link(o)
    o.location, o.rotation_euler = loc, (math.radians(90), 0, 0)
    cu.materials.append(emissive(rgb, emit) if emit else bk.mat("tx", rgb, 0.5))
    return o


def pop(objs, t, hide_at=None):
    f0 = fr(t)
    for o in objs:
        sz = tuple(o.scale)
        o.scale = (0.0001,) * 3; o.keyframe_insert("scale", frame=1); o.keyframe_insert("scale", frame=f0 - 1)
        o.scale = tuple(v * 1.15 for v in sz); o.keyframe_insert("scale", frame=f0 + 3)
        o.scale = sz; o.keyframe_insert("scale", frame=f0 + 6)
        if hide_at is not None:
            o.keyframe_insert("scale", frame=fr(hide_at) - 2)
            o.scale = (0.0001,) * 3; o.keyframe_insert("scale", frame=fr(hide_at))


def pill(text, t, t_end, y=0.15, z=1.78, w=None, fg="#101830", bgc="#FFFFFF"):
    w = w or (0.07 * len(text) + 0.25)
    b = box((0, y, z), (w, 0.02, 0.2), hexc(bgc), 0.4)
    tx = txt(text, (0, y - 0.02, z), 0.105, hexc(fg))
    pop([b, tx], t, t_end)


events = [{"t": 0.0, "type": "hud_sub", "text": "COACH LÉA"}]
ev = lambda t, k, **kw: events.append({"t": round(t, 2), "type": k, **kw})

# --- Léa: tenue de la France
lea, _ = bk.make_character("Lea", col, shirt=hexc("#1D3F9E"), pants=hexc("#F4F4F2"), shoes=hexc("#F4F4F2"), hair="long", hair_color=hexc("#2A1810"),
                           skin=bk.SKINS[2], hat="bandana", hat_color=hexc("#E0301E"), accessory="whistle", face="happy", style="mannequin",
                           faces=["happy", "wink", "laugh", "surprise", "smile"], seed=8)
Z0 = 0.05
lea.location = (0, 0, Z0)
bk.key_obj(lea, 1, loc=(0, 0, Z0), rot_z=0, scale=1.0)
c = cues
T = lambda i: c[i]["start"]
bk.idle(lea, 1, fr(T(2)), 12)
bk.set_face(lea, 1, "happy")
POSE0 = {"thigh__L": (0, 0, 0), "thigh__R": (0, 0, 0), "shin__L": (0, 0, 0), "shin__R": (0, 0, 0), "spine": (0, 0, 0), "head": (0, 0, 0),
         "upper_arm__L": (0, 0, 0), "upper_arm__R": (0, 0, 0), "forearm__L": (0, 0, 0), "forearm__R": (0, 0, 0)}


def key(f, z=0.0, rx=0.0, yaw=0.0, x=0.0, **p):
    lea.location = (x, 0, Z0 + z)
    lea.rotation_euler = (math.radians(rx), 0, math.radians(yaw))
    lea.keyframe_insert("location", frame=f)
    lea.keyframe_insert("rotation_euler", frame=f)
    bk.pose(lea, f, **{**POSE0, **p})


# -- salut (cue 0-1)
bk.wave(lea, fr(T(0)) + 4, fr(T(2)) - 6, side="R")
# -- echauffement (cue 2): grands cercles de bras
f, per = fr(T(2)), 24
n = 0
while f < fr(T(3)):
    for k, (x, z) in enumerate(((0, 90), (-60, 100), (-120, 60), (-60, 100))):
        key(f + k * per // 4, upper_arm__L=(x, 0, z), upper_arm__R=(x, 0, -z), spine=(0, 0, 3 * (1 if k < 2 else -1)))
    f += per
# -- squats (cues 3-5): 10 repetitions
sq0, sq1 = fr(T(3)) + 8, fr(T(6)) - 6
per = (sq1 - sq0) // 10
for r in range(10):
    f = sq0 + r * per
    for k, (dz, th, sh, sp, ar) in enumerate(((0, 0, 0, 0, -50), (-0.15, -78, 92, 14, -90), (0, 0, 0, 0, -50))):
        key(f + k * per // 2, z=dz, thigh__L=(th, 0, 6), thigh__R=(th, 0, -6), shin__L=(sh, 0, 0), shin__R=(sh, 0, 0), spine=(sp, 0, 0),
            upper_arm__L=(ar, 0, 0), upper_arm__R=(ar, 0, 0), forearm__L=(-10, 0, 0), forearm__R=(-10, 0, 0))
# -- planche (cues 6-7): de profil, la tete vers -X
f0, f1 = fr(T(6)), fr(T(8))
for f, rx, z in ((f0 - 1, 0, 0), (f0 + 10, 62, 0.0), (f1 - 12, 62, 0.0), (f1 - 1, 0, 0)):
    key(f, z=z, rx=rx, yaw=-90 if rx else 0, x=0.5 if rx else 0.0, upper_arm__L=(-rx, 0, 0), upper_arm__R=(-rx, 0, 0), head=(-rx * 0.15, 0, 0))
# -- fentes (cue 8)
f, per = fr(T(8)), 32
while f < fr(T(9)):
    for k, (dz, tl, sl, tr, sr) in enumerate(((0, 0, 0, 0, 0), (-0.13, -70, 75, 25, 100), (0, 0, 0, 0, 0), (-0.13, 25, 100, -70, 75))):
        key(f + k * per // 4, z=dz, thigh__L=(tl, 0, 4), shin__L=(sl, 0, 0), thigh__R=(tr, 0, -4), shin__R=(sr, 0, 0),
            upper_arm__L=(0, 0, 8), upper_arm__R=(0, 0, -8), forearm__L=(-60, 0, 0), forearm__R=(-60, 0, 0))
    f += per
# -- sauts etoiles (cue 9)
f, per = fr(T(9)), 12
while f < fr(T(10)):
    for k, (z, arm, leg) in enumerate(((0, 20, 4), (0.20, 150, 24), (0, 20, 4))):
        key(f + k * per // 2, z=z, upper_arm__L=(0, 0, arm), upper_arm__R=(0, 0, -arm), thigh__L=(0, 0, leg), thigh__R=(0, 0, -leg))
    f += per
# -- etirements (cue 10): bras en haut, inclinaison de cote
f, per = fr(T(10)), 36
while f < fr(T(11)):
    for k, side in enumerate((1, -1)):
        key(f + k * per // 2, upper_arm__L=(0, 0, 165), upper_arm__R=(0, 0, -165), spine=(0, 0, 12 * side), head=(0, 0, 6 * side))
    f += per
# -- final (cues 11-12): salut
bk.reset_pose(lea, fr(T(11)) + 1)
bk.key_obj(lea, fr(T(11)) + 1, loc=(0, 0, Z0), rot_z=0)
bk.wave(lea, fr(T(11)) + 2, fr(END), side="R")
for i, fc in enumerate(("happy", "wink", "happy", "laugh", "surprise", "happy", "laugh", "wink", "happy", "surprise", "happy", "wink", "laugh")):
    bk.set_face(lea, fr(T(i)), fc)

# --- etiquettes: pilule de chapitre, compteur, calendrier
pill("COACH LÉA · BRÉSIL", T(0), T(1), z=1.5, w=2.1)
cal = [box((0.6, 0.15, 1.1), (0.5, 0.02, 0.55), hexc("#FFFFFF"), 0.4), box((0.6, 0.14, 1.32), (0.5, 0.02, 0.12), hexc("#E0301E"), 0.4),
       txt("30", (0.6, 0.12, 1.07), 0.3, hexc("#101830")), txt("JOURS", (0.6, 0.12, 0.92), 0.075, hexc("#101830"))]
pop(cal, T(1) + 0.3, T(2))
CH = ((3, 6, "1 · SQUATS", "DOS DROIT"), (6, 8, "2 · PLANCHE", "VENTRE SERRÉ"), (8, 9, "3 · FENTES", "UNE JAMBE, PUIS L'AUTRE"), (9, 10, "4 · SAUTS ÉTOILES", "RESPIRE"))
pill("ÉCHAUFFEMENT", T(2), T(3), z=1.5, w=2.0)
ev(T(2), "hud_sub", text="ÉCHAUFFEMENT")
for a, b, lab, tip in CH:
    pill(lab, T(a), T(b), z=1.5, w=0.075 * len(lab) + 0.3, fg="#FFFFFF", bgc="#E0301E")
    pill(tip, T(a) + 1.5, T(b), z=1.27, y=0.15, w=0.07 * len(tip) + 0.3)
    ev(T(a), "hud_sub", text=lab)
    ev(T(a), "sfx", name="pop", gain=0.6)
    ev(T(a), "sfx", name="whoosh_fast", gain=0.5)
for r in range(10):                                           # compteur de repetitions
    t_ = (sq0 - 1 + r * ((sq1 - sq0) // 10) + ((sq1 - sq0) // 10) // 2) / FPS
    num = txt(str(r + 1), (-0.65, 0.15, 1.0), 0.5, hexc("#FFC21A"), emit=2.0)
    pop([num], t_, t_ + (((sq1 - sq0) // 10) / FPS))
    ev(t_, "sfx", name="coin", gain=0.35)
for k, s_ in enumerate(("20", "30", "40")):                    # chrono de la planche
    t_ = T(7) + 0.2 + k * 1.3
    num = txt(s_ + " s", (-0.1, 0.15, 1.0), 0.4, hexc("#FFC21A"), emit=2.0)
    pop([num], t_, t_ + 1.3)
    ev(t_, "sfx", name="ding", gain=0.4)
ev(T(10), "hud_sub", text="ÉTIREMENTS")
pill("ÉTIREMENTS", T(10), T(11), z=1.5, w=2.0)
pill("ÉCRIS TON PRÉNOM + TON SPORT", T(11), END, z=1.5, w=2.6)
ev(T(1), "hud_sub", text="30 JOURS · 4 EXERCICES")
ev(T(11), "hud_sub", text="TON PRÉNOM + TON SPORT")
ev(T(11), "badge", text="+1 HABITANT", color="yellow")
ev(T(12), "sfx", name="level_up", gain=0.5)

# --- cameras (une par plan, fond toujours bleu): personnage entier, labels dans le cadre
D = -2.6
SHOTS = [
    (T(0), T(1), (0.0, -2.2, 1.0), (0.0, -1.9, 0.95), (0, 0, 0.82), (0, 0, 0.84), 36),
    (T(1), T(2), (0.2, D, 0.95), (0.1, D + 0.3, 0.95), (0.1, 0, 0.8), (0.1, 0, 0.8), 36),
    (T(2), T(3), (0.0, D, 1.0), (0.0, D + 0.3, 1.0), (0, 0, 0.8), (0, 0, 0.8), 36),
    (T(3), T(6), (0.0, D, 0.9), (0.0, D + 0.4, 0.85), (0, 0, 0.7), (0, 0, 0.72), 38),
    (T(6), T(8), (0.0, -3.3, 0.6), (0.2, -3.1, 0.55), (0.05, 0, 0.32), (0.05, 0, 0.32), 38),
    (T(8), T(9), (0.0, D, 0.9), (0.0, D + 0.3, 0.85), (0, 0, 0.7), (0, 0, 0.7), 38),
    (T(9), T(10), (0.0, D - 0.3, 1.0), (0.0, D, 0.95), (0, 0, 0.75), (0, 0, 0.8), 36),
    (T(10), T(11), (0.0, D, 1.0), (0.0, D + 0.3, 1.0), (0, 0, 0.8), (0, 0, 0.8), 36),
    (T(11), END, (0.0, D + 0.2, 1.0), (0.0, D + 0.6, 0.95), (0, 0, 0.8), (0, 0, 0.82), 36),
]
for n, (t0, t1, c0, c1, g0, g1, lens) in enumerate(SHOTS, 1):
    cd = bpy.data.cameras.new(f"Cam{n}")
    cd.lens = lens
    co = bpy.data.objects.new(f"Cam{n}", cd)
    col.objects.link(co)
    tgt = bpy.data.objects.new(f"Tgt{n}", None)
    col.objects.link(tgt)
    cn = co.constraints.new('TRACK_TO')
    cn.target, cn.track_axis, cn.up_axis = tgt, 'TRACK_NEGATIVE_Z', 'UP_Y'
    for f, l, g in ((fr(t0), c0, g0), (fr(t1) - 1, c1, g1)):
        co.location, tgt.location = l, g
        co.keyframe_insert("location", frame=f)
        tgt.keyframe_insert("location", frame=f)
    sc.timeline_markers.new(f"shot{n}", frame=fr(t0)).camera = co
    if n == 1:
        sc.camera = co
    else:
        ev(t0, "cut")
sc.frame_start, sc.frame_end = 1, fr(END)
os.makedirs(args.out, exist_ok=True)
json.dump({"fps": FPS, "content_duration": round(END, 2), "events": sorted(events, key=lambda e: e["t"])}, open(os.path.join(args.out, "events.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = args.samples
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = args.res
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Khronos PBR Neutral'
sc.view_settings.exposure = -0.2
sc.render.filepath = os.path.join(os.path.abspath(args.out), "f_")
if args.range:
    sc.frame_start, sc.frame_end = args.range
if "--no-render" not in argv:
    bpy.ops.render.render(animation=True)
