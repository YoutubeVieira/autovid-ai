"""Episode 4 (terrains gratuits, actions fictives, proches: appel aux commentaires; figurines anonymes) - meme moteur que episode_monde.py.
Les temps suivent la voix (voice.json).
Usage (episode 0, pub de la ville): python episode_zero.py -- --spec episode.json --voice <dossier voice.json> --out frames/ [--res 540 960] [--samples 10] [--range a b] [--blend f.blend] [--no-render]"""
import argparse
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blocky as bk  # noqa: E402
import city  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--spec", required=True)
ap.add_argument("--voice", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--res", type=int, nargs=2, default=[540, 960])
ap.add_argument("--samples", type=int, default=10)
ap.add_argument("--range", type=int, nargs=2)
ap.add_argument("--blend")
ap.add_argument("--decoupage", help="decoupage.json de realisation/realisation.py: remplace les plans de camera par defaut")
ap.add_argument("--no-render", action="store_true")
args = ap.parse_args(argv)
FPS = 24
spec = json.load(open(args.spec, encoding="utf-8"))
cues = json.load(open(os.path.join(args.voice, "voice.json"), encoding="utf-8"))["cues"]
fr = lambda t: int(round(t * FPS)) + 1
END = cues[-1]["end"] + 0.25
prefs = bpy.context.preferences.edit

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
col = bpy.data.collections.new("Monde")
sc.collection.children.link(col)
city.build_city(col)
city.build_world(sc)

PAL = city.PAL
COLORS = {"bleu_ciel": PAL["primaires"]["bleu_ciel"], "bleu_profond": PAL["primaires"]["bleu_profond"], "rouge": PAL["primaires"]["rouge"],
          "or": PAL["primaires"]["or"], "vert": PAL["primaires"]["vert"], "brun": PAL["bois_brique"]["brun"], "brun_fonce": PAL["bois_brique"]["brun_fonce"],
          "creme": PAL["pierre_sable"]["creme"], "quasi_noir": PAL["neutres"]["quasi_noir"], "blanc": "#F4F4F2", "gris": "#7A7A80"}
HAIR = [city.H(PAL["bois_brique"]["brun_fonce"]), city.H(PAL["neutres"]["quasi_noir"]), city.H(PAL["bois_brique"]["brun"]), city.H(PAL["bois_brique"]["ocre"]), city.H(PAL["primaires"]["rouge"])]
Z0 = 0.05


def spawn(h):
    lk = h["look"]
    c = lambda k: city.H(COLORS[k]) if k else None
    arm, _ = bk.make_character(f"{h['prenom']}_{h['id']}", col, shirt=c(lk["shirt"]), pants=c(lk["pants"]), hair=lk["hair"],
                               hair_color=HAIR[lk["hair_color"]], skin=bk.SKINS[lk["skin"]], hat=lk.get("hat"), hat_color=c(lk.get("hat_color")) or (0.1, 0.1, 0.1),
                               accessory=lk.get("accessory"), face="smile", faces=(["smile", lk["face"], "happy", "surprise", "scared", "sad", "angry", "love"] if args.decoupage else ["smile", lk["face"], "happy", "surprise"]), seed=h["id"])
    arm.scale = (0.0001,) * 3
    bk.reset_pose(arm, 1)
    return arm


def name_tag(arm, h):
    cu = bpy.data.curves.new("tag", 'FONT')
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = f"{h['prenom'].upper()}\n{h['metier_dit'].upper()[:16]}", 0.13, 0.01, 'CENTER', 'CENTER'
    tg = bpy.data.objects.new("tag", cu)
    col.objects.link(tg)
    tg.parent = arm
    tg.location = (0, -0.1, 1.38)
    tg.rotation_euler = (math.radians(90), 0, 0)
    cu.materials.append(bk.mat("tag_ink", city.H(PAL["primaires"]["or"]), 0.4))
    tg.scale = (0.0001,) * 3
    return tg


OFF = spec.get("decalage_cues", 0)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "monde"))
import monde as M
chars = {}
spots = {}
shots = []
prefs.keyframe_new_interpolation_type = 'LINEAR'
events = [{"t": 0.0, "type": "hud_sub", "text": "TERRAINS GRATUITS À GAGNER"}]
rz = random.Random(4)
_n = [0]


def anon(key):
    """Figurine anonyme (jamais un vrai spectateur)."""
    _n[0] += 1
    h = {"id": 900 + _n[0], "prenom": f"anon{_n[0]}", "look": M.look_for(f"anon{_n[0]}", key, _n[0])}
    return spawn(h)


def pop(a, t, x, y, rot=0.0):
    f0 = fr(t)
    bk.key_obj(a, f0 - 1, scale=0.0001, loc=(x, y, Z0), rot_z=rot)
    bk.key_obj(a, f0, scale=1.0, loc=(x, y, Z0), rot_z=rot)


def block(name, loc, size, color, rough=0.6):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name, o.scale = name, size
    o.data.materials.append(bk.mat(name + "_m", color, rough))
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    return o


def label(text, loc, size, color, parent=None):
    cu = bpy.data.curves.new("txt", 'FONT')
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = text, size, 0.01, 'CENTER', 'CENTER'
    o = bpy.data.objects.new("txt", cu)
    col.objects.link(o)
    o.location, o.rotation_euler = loc, (math.radians(90), 0, 0)
    cu.materials.append(bk.mat("txt_ink", color, 0.4))
    return o


GREEN, GOLD, WOOD, WHITE = city.H("#7DBB5A"), city.H(PAL["primaires"]["or"]), city.H(PAL["bois_brique"]["brun_fonce"]), city.H("#F4F4F2")
PLOTS = [("TOUR EIFFEL", -3.8, 12.5), ("LOUVRE", 3.8, 12.5), ("ARC DE TRIOMPHE", -3.8, 17.5), ("CHAMPS-ÉLYSÉES", 3.8, 17.5), ("NOTRE-DAME", -3.8, 22.5), ("VERSAILLES", 3.8, 22.5)]
for name, x, y in PLOTS:                               # terrains vides: sol vert, bordure doree, panneau « TERRAIN LIBRE »
    block("bord_" + name, (x, y, Z0 + 0.01), (3.5, 3.5, 0.03), GOLD)
    block("sol_" + name, (x, y, Z0 + 0.03), (3.2, 3.2, 0.03), GREEN)
    block("poteau_" + name, (x - 1.3, y - 1.55, Z0 + 0.8), (0.1, 0.1, 1.6), WOOD)
    block("panneau_" + name, (x - 1.3, y - 1.55, Z0 + 1.55), (1.7, 0.06, 0.62), WHITE)
    label("TERRAIN LIBRE\n" + name, (x - 1.3, y - 1.6, Z0 + 1.55), 0.15, city.H(PAL["primaires"]["rouge"]))
# cue 2: le premier qui commente gagne son terrain, gratuit (un coureur plante son drapeau sur la tour Eiffel)
c2 = cues[2 + OFF]
runner = anon("proprietaire_terrain")
t0 = c2["start"] + 0.2
bk.key_obj(runner, fr(t0) - 1, scale=0.0001, loc=(-3.8, 40.0, Z0))
bk.key_obj(runner, fr(t0), scale=1.0, loc=(-3.8, 40.0, Z0))
bk.walk(runner, fr(t0), fr(t0 + 1.4), (-3.8, 40.0, Z0), (-3.8, 12.5, Z0), speed_cycle=8)
bk.cheer(runner, fr(t0 + 1.5), fr(END), base_z=Z0)
pole = block("drapeau_mat", (-3.8 + 0.9, 12.0, Z0 + 0.7), (0.05, 0.05, 1.4), WOOD)
flag = block("drapeau", (-3.8 + 1.15, 12.0, Z0 + 1.25), (0.5, 0.03, 0.3), city.H(PAL["primaires"]["rouge"]))
for o in (pole, flag):
    o.scale = (0.0001,) * 3
    o.keyframe_insert("scale", frame=fr(t0 + 1.4) - 1)
bk_s = {pole: (0.05, 0.05, 1.4), flag: (0.5, 0.03, 0.3)}
for o, sz in bk_s.items():
    o.scale = sz
    o.keyframe_insert("scale", frame=fr(t0 + 1.4))
events += [{"t": round(t0 + 1.4, 2), "type": "badge", "text": "TERRAIN GRATUIT", "color": "yellow"}, {"t": round(t0 + 1.4, 2), "type": "sfx", "name": "level_up", "gain": 0.7}]
# cue 3: dans notre monde on devient riche avec des actions (monnaie fictive): graphique qui monte + pieces
c3 = cues[3 + OFF]
inv = anon("investisseur")
pop(inv, c3["start"] + 0.1, 0.0, 10.0)
bk.cheer(inv, fr(c3["start"]) + 2, fr(END), base_z=Z0)
for i, hgt in enumerate((0.5, 0.8, 0.7, 1.3, 1.9)):
    bar = block(f"barre{i}", (-1.0 + i * 0.5, 11.2, Z0 + 0.0), (0.38, 0.2, 0.01), city.H(PAL["primaires"]["vert"]))
    tt = c3["start"] + 0.3 + 0.35 * i
    bar.scale = (0.0001,) * 3
    bar.keyframe_insert("scale", frame=1)
    bar.scale = (0.38, 0.2, 0.01)
    bar.keyframe_insert("scale", frame=fr(tt) - 1)
    bar.location.z = Z0 + hgt / 2
    bar.scale = (0.38, 0.2, hgt)
    bar.keyframe_insert("scale", frame=fr(tt + 0.35))
    bar.keyframe_insert("location", frame=fr(tt + 0.35))
    bar.location.z = Z0
    bar.keyframe_insert("location", frame=fr(tt) - 1)
    events.append({"t": round(tt, 2), "type": "sfx", "name": "coin", "gain": 0.5})
events.append({"t": round(c3["start"], 2), "type": "hud_sub", "text": "MONNAIE FICTIVE · JEU"})
# cue 4: les proches loin ou partis ont leur place (un voyageur arrive de loin, un souvenir avec auréole)
c4 = cues[4 + OFF]
far = anon("loin")
t4 = c4["start"] + 0.2
bk.key_obj(far, fr(t4) - 1, scale=0.0001, loc=(6.5, 45.0, Z0))
bk.key_obj(far, fr(t4), scale=1.0, loc=(6.5, 45.0, Z0))
bk.walk(far, fr(t4), fr(t4 + 2.2), (6.5, 45.0, Z0), (0.7, 10.0, Z0), speed_cycle=8)
bk.wave(far, fr(t4 + 2.3), fr(END), side="R")
mem = anon("souvenir")
pop(mem, c4["start"] + 1.4, -0.7, 10.0, rot=10)
bk.idle(mem, fr(c4["start"] + 1.4) + 1, fr(END), 12)
events += [{"t": round(c4["start"] + 1.4, 2), "type": "sfx", "name": "sparkle", "gain": 0.6},
           {"t": round(c4["start"], 2), "type": "badge", "text": "AJOUTE UN PROCHE", "color": "yellow"}]
# la cue 4 est pour les proches: l'investisseur et le graphique s'effacent
bk.key_obj(inv, fr(c4["start"]) - 1, scale=1.0)
bk.key_obj(inv, fr(c4["start"]), scale=0.0001)
for o in bpy.data.objects:
    if o.name.startswith("barre"):
        o.keyframe_insert("scale", frame=fr(c4["start"]) - 1)
        o.scale = (0.0001,) * 3
        o.keyframe_insert("scale", frame=fr(c4["start"]))
# cue 5-6: la foule arrive, tout le monde fete
for j in range(16):
    x, y = -5.0 + (j % 8) * 1.4, 26.0 + (j // 8) * 1.6
    a = anon(rz.choice(("investisseur", "proprietaire_terrain", "loin", "boulanger", "pompier")))
    t = cues[5 + OFF]["start"] + 0.1 * j
    pop(a, t, x, y, rot=rz.uniform(-20, 20))
    bk.cheer(a, fr(t) + 2, fr(END), base_z=Z0)
events.append({"t": round(cues[5 + OFF]["start"], 2), "type": "sfx", "name": "crowd_cheer", "gain": 0.6})
ci = 5 + OFF
total = 0

if args.decoupage:                                      # --- plans de camera, expressions, sons et effets pilotes par le decoupage
    DEC = json.load(open(args.decoupage, encoding="utf-8"))
    LENS = 35.0
    PLAN = {"large": (11.0, 2.4, 1.4, 0.0), "moyen": (4.6, 1.3, 1.0, 0.0), "gros_plan": (2.3, 1.05, 1.0, 0.0), "insert": (1.7, 0.7, 0.55, 0.0),
            "contre_plongee": (3.6, 0.35, 1.3, 0.0), "reaction": (2.6, 1.05, 1.0, 0.0)}   # distance, hauteur camera, hauteur cible
    shots, dec_cam = [], []
    faces_ok = {}
    for n_, d in enumerate(DEC):
        who = spots.get(d["sujet"])
        dist, hz, tz, _ = PLAN.get("gros_plan" if (who and d["plan"] == "insert") else d["plan"], PLAN["moyen"])   # un personnage se cadre en plan moyen/serre, pas en insert
        if who and d["plan"] in ("gros_plan", "insert"):
            dist, hz, tz = 2.7, 1.1, 0.95
        if who:
            (sx, sy, _z), arm_ = who
            tgt = (sx, sy, tz)
        else:
            arm_, tgt = None, (tuple(d["cible"]) if d.get("cible") else (0.0, 14.0, tz + 0.3))
        side_ = 0.5 if n_ % 2 else -0.5
        cam = d["camera"]
        c0 = [tgt[0] + side_, tgt[1] - dist, hz]
        c1 = list(c0)
        t1_ = list(tgt)
        if cam.startswith("push_in") or cam == "punch_in":
            c1[1] += dist * 0.15
        elif cam == "pull_out_lent":
            c0[1] += dist * 0.12
        elif cam == "orbite_legere":
            c0[0], c1[0] = tgt[0] - 0.8, tgt[0] + 0.8
        elif cam == "tilt_up":
            t1_[2] += 0.5
        elif "shake" in cam:
            c1[0] += 0.05
        shots.append((d["debut"], d["fin"], tuple(c0), tuple(c1), tuple(tgt), tuple(t1_), LENS * d["zoom"][0]))
        dec_cam.append(LENS * d["zoom"][1])
        if arm_ is not None:
            try:
                bk.set_face(arm_, fr(d["debut"]), d["visage"])
            except Exception:
                pass
        if d.get("son"):
            events.append({"t": round(d["debut"], 2), "type": "sfx", "name": d["son"], "gain": 0.6})
        if d.get("effet") in ("flash", "shake"):
            events.append({"t": round(d["debut"], 2), "type": d["effet"]})
        if d.get("punch_in") and d.get("texte_ecran"):
            txt, mot = d["texte_ecran"].lower(), d["punch_in"]["mot"].lower()
            pos = txt.find(mot)
            if pos >= 0:
                ratio = pos / max(1, len(txt))
                events.append({"t": round(d["debut"] + ratio * (d["fin"] - d["debut"]) * 2.4, 2), "type": "punch"})
    shots[-1] = shots[-1][:1] + (END,) + shots[-1][2:]
prefs.keyframe_new_interpolation_type = 'BEZIER'
for mu in spec.get("musique", []):                      # fond sonore different a chaque episode (choisi par monde.py)
    t_mu = cues[ci]["start"] if mu.get("role") == "palier" else 0.0
    events.append({"t": round(t_mu, 2), "type": "sfx", "name": mu["role"], "file": mu["file"], "gain": mu.get("gain", 0.3), "dur": round(END - t_mu, 2)})

cams = []
for n, (t0, t1, l0, l1, g0, g1, lens) in enumerate(shots, 1):
    cd = bpy.data.cameras.new(f"Cam{n}")
    cd.lens = lens
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 3.2
    co = bpy.data.objects.new(f"Cam{n}", cd)
    col.objects.link(co)
    tgt = bpy.data.objects.new(f"Tgt{n}", None)
    col.objects.link(tgt)
    c = co.constraints.new('TRACK_TO')
    c.target, c.track_axis, c.up_axis = tgt, 'TRACK_NEGATIVE_Z', 'UP_Y'
    cd.dof.focus_object = tgt
    for f, l, g in ((fr(t0), l0, g0), (fr(t1) - 1, l1, g1)):
        co.location, tgt.location = l, g
        co.keyframe_insert("location", frame=f)
        tgt.keyframe_insert("location", frame=f)
    if args.decoupage:
        cd.lens = shots[n - 1][6]
        cd.keyframe_insert("lens", frame=fr(t0))
        cd.lens = dec_cam[n - 1]
        cd.keyframe_insert("lens", frame=fr(t1) - 1)
    sc.timeline_markers.new(f"shot{n}", frame=fr(t0)).camera = co
    cams.append(co)
    if n > 1:
        events.append({"t": round(t0, 2), "type": "cut"})
sc.camera = cams[0]
sc.frame_start, sc.frame_end = 1, fr(END)
events.sort(key=lambda e: e["t"])
os.makedirs(args.out, exist_ok=True)
json.dump({"fps": FPS, "content_duration": round(END, 2), "events": events}, open(os.path.join(args.out, "events.json"), "w"), indent=2, ensure_ascii=False)

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = args.samples
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = args.res
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Khronos PBR Neutral'
sc.view_settings.exposure = -0.75
if args.blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.blend))
if not args.no_render:
    if args.range:
        sc.frame_start, sc.frame_end = args.range
    sc.render.filepath = os.path.join(os.path.abspath(args.out), "f_")
    bpy.ops.render.render(animation=True)
