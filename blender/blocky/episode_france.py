"""Episode 3 (qui gouverne la France: chef, gouvernement, premier arrive premier servi; figurines anonymes) - meme moteur que episode_monde.py.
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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look  # noqa: E402
look.relight(sc, os.environ.get("AMBIANCE", spec.get("ambiance", "golden")))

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
events = [{"t": 0.0, "type": "hud_sub", "text": "LA FRANCE A UN CHEF A CHOISIR"}]
rz = random.Random(4)
_n = [0]


def anon(key):
    """Figurine anonyme (jamais un vrai spectateur)."""
    _n[0] += 1
    h = {"id": 900 + _n[0], "prenom": f"anon{_n[0]}", "look": M.look_for(f"anon{_n[0]}", key, _n[0])}
    return spawn(h)


def pop(a, t, x, y, rot=0.0, z=0.0):
    f0 = fr(t)
    bk.key_obj(a, f0 - 1, scale=0.0001, loc=(x, y, Z0 + z), rot_z=rot)
    bk.key_obj(a, f0, scale=1.0, loc=(x, y, Z0 + z), rot_z=rot)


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


GREEN, GOLD, WOOD, WHITE = city.H("#6FB04F"), city.H(PAL["primaires"]["or"]), city.H(PAL["bois_brique"]["brun_fonce"]), city.H("#F4F4F2")
RED, BLUE = city.H(PAL["primaires"]["rouge"]), city.H(PAL["primaires"]["bleu_profond"])
def tag(text, loc, size, color, rot=(90, 0, 0)):
    o = label(text, loc, size, color)
    o.rotation_euler = tuple(math.radians(v) for v in rot)
    return o
# la France (l'Hexagone) en grand: sol vert + bordure doree + etoile sur Paris
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=5.2, depth=0.06, location=(0, 19.5, Z0 + 0.01))
hexa = bpy.context.object
hexa.rotation_euler = (0, 0, math.radians(30))
hexa.scale = (1.0, 0.95, 1.0)
hexa.data.materials.append(bk.mat("hex_bord", GOLD, 0.5))
for c_ in list(hexa.users_collection):
    c_.objects.unlink(hexa)
col.objects.link(hexa)
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=4.9, depth=0.06, location=(0, 19.5, Z0 + 0.04))
hexb = bpy.context.object
hexb.rotation_euler = (0, 0, math.radians(30))
hexb.scale = (1.0, 0.95, 1.0)
hexb.data.materials.append(bk.mat("hex_sol", GREEN, 0.7))
for c_ in list(hexb.users_collection):
    c_.objects.unlink(hexb)
col.objects.link(hexb)
# --- Leo l'agriculteur (vrai commentateur, prenom seulement) au CENTRE de la France: champ, cloture, deux vaches
LEO = {"id": 7001, "prenom": "Léo", "metier_dit": "agriculteur", "look": M.look_for("Léo", "agriculteur", 7001)}
WHEAT, FENCE, COWW, COWB = city.H("#D9B24A"), city.H("#8A5A2B"), city.H("#F4F4F2"), city.H("#222222")
for i_ in range(5):                                      # rangees de ble
    block(f"ble{i_}", (-1.2 + i_ * 0.6, 20.6, Z0 + 0.1), (0.35, 1.8, 0.2), WHEAT)
for x_, y_, w_, d_ in ((0, 18.0, 3.4, 0.08), (0, 21.7, 3.4, 0.08), (-1.7, 19.85, 0.08, 3.7), (1.7, 19.85, 0.08, 3.7)):
    block("cloture", (x_, y_, Z0 + 0.3), (w_, d_, 0.08), FENCE)
for k_, (cx, cy, rot) in enumerate(((-2.7, 19.0, 15), (2.8, 20.3, -20))):   # vaches en blocs
    block(f"vache{k_}_corps", (cx, cy, Z0 + 0.55), (0.9, 0.5, 0.5), COWW).rotation_euler.z = math.radians(rot)
    block(f"vache{k_}_tache", (cx + 0.1, cy, Z0 + 0.82), (0.4, 0.3, 0.05), COWB).rotation_euler.z = math.radians(rot)
    block(f"vache{k_}_tete", (cx + 0.55 * math.cos(math.radians(rot)), cy + 0.55 * math.sin(math.radians(rot)), Z0 + 0.7), (0.35, 0.35, 0.35), COWW)
    for dx, dy in ((-0.3, -0.15), (-0.3, 0.15), (0.3, -0.15), (0.3, 0.15)):
        block(f"vache{k_}_patte", (cx + dx, cy + dy, Z0 + 0.15), (0.12, 0.12, 0.3), COWB)
leo = spawn(LEO)
tg_leo = name_tag(leo, LEO)
bk.key_obj(leo, 1, loc=(0.0, 19.8, Z0), rot_z=0, scale=1.0)
bk.idle(leo, 1, fr(END), 12)
bk.set_face(leo, 1, "happy")
spots["Léo"] = ((0.0, 19.8, Z0), leo)
tg_leo.data.materials[0] = bk.mat("tag_leo_ink", city.H("#0B1E4A"), 0.4)   # encre marine: lisible sur le batiment orange
tg_leo.scale = (1.0,) * 3
# --- les autres habitants (Mamie, Robin le T-rex, Kenzo le chanteur): meme histoire, a leur place, etiquettes lisibles et espacees
_st = M.load()
for nom_, (x_, y_), rot_ in (("Mamie", (-2.5, 17.6), 12), ("Robin", (2.5, 17.6), -12), ("Kenzo", (0.0, 22.9), 0)):
    h_ = next((h for h in _st["habitants"] if h["prenom"] == nom_), None)
    if not h_:
        continue
    a_ = spawn(h_)
    tg_ = name_tag(a_, h_)
    tg_.data.materials[0] = bk.mat("tag_ink_" + nom_, city.H("#0B1E4A"), 0.4)
    t_ = cues[2]["start"] + 0.35 * ["Mamie", "Robin", "Kenzo"].index(nom_)
    bk.key_obj(a_, fr(t_) - 1, scale=0.0001, loc=(x_, y_, Z0), rot_z=rot_)
    bk.key_obj(a_, fr(t_), scale=1.0, loc=(x_, y_, Z0), rot_z=rot_)
    bk.idle(a_, fr(t_) + 1, fr(END), 12)
    tg_.scale = (0.0001,) * 3
    tg_.keyframe_insert("scale", frame=1)
    tg_.keyframe_insert("scale", frame=fr(t_) + 2)
    tg_.scale = (1.0,) * 3
    tg_.keyframe_insert("scale", frame=fr(t_) + 8)
    spots[nom_] = ((x_, y_, Z0), a_)
    events.append({"t": round(t_, 2), "type": "sfx", "name": "pop", "gain": 0.5})
# trois estrades (president / roi / empereur)
EST = [("PRESIDENT", "president", -2.6, BLUE), ("ROI", "roi", 0.0, RED), ("EMPEREUR", "empereur", 2.6, city.H(PAL["primaires"]["or"]))]
for nom, _k, x, colr in EST:
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.7, depth=0.6, location=(x, 11.5, Z0 + 0.3))
    p_ = bpy.context.object
    p_.data.materials.append(bk.mat("estrade_" + nom, colr, 0.5))
    for c_ in list(p_.users_collection):
        c_.objects.unlink(p_)
    col.objects.link(p_)
    tag(nom, (x, 10.7, Z0 + 0.25), 0.15, WHITE)
# cue 1: les trois choix de chef apparaissent un par un
c1 = cues[1 + OFF]
for i, (nom, k, x, _c) in enumerate(EST):
    a_ = anon(k)
    t = c1["start"] + 0.5 + 0.9 * i
    pop(a_, t, x, 11.5, rot=0, z=0.6)
    bk.cheer(a_, fr(t) + 2, fr(END), base_z=Z0 + 0.6)
    events.append({"t": round(t, 2), "type": "sfx", "name": "pop", "gain": 0.6})
events += [{"t": round(c1["start"], 2), "type": "hud_sub", "text": "LE CHEF DE LETAT"}, {"t": round(c1["start"] + 0.5, 2), "type": "badge", "text": "1 CHEF DE LA FRANCE", "color": "yellow"}]
# cue 2: le gouvernement (premier ministre, ministres) puis maires et patrons
c2 = cues[2 + OFF]
rows = [("premier_ministre", 0.0, 17.0, 0.0)] + [("ministre", x, 18.2, 0.0) for x in (-3.0, -1.5, 1.5, 3.0)] + [("maire", x, 20.6, 0.0) for x in (-2.4, 0.0, 2.4)] + [("patron", x, 22.0, 0.0) for x in (-3.0, -1.0, 1.0, 3.0)]
for i, (k, x, y, _z) in enumerate(rows):
    a_ = anon(k)
    t = c2["start"] + 0.3 + 0.28 * i
    pop(a_, t, x, y, rot=rz.uniform(-10, 10))
    bk.cheer(a_, fr(t) + 2, fr(END), base_z=Z0)
events += [{"t": round(c2["start"], 2), "type": "hud_sub", "text": "LE GOUVERNEMENT"}, {"t": round(c2["start"] + 0.3, 2), "type": "sfx", "name": "pop_double", "gain": 0.6},
           {"t": round(c2["start"] + 1.5, 2), "type": "badge", "text": "15 MINISTRES A GAGNER", "color": "yellow"}]
# cue 3: premier arrive, premier servi (une course: le coureur arrive le premier sur l'estrade doree « 1ER »)
c3 = cues[3 + OFF]
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.65, depth=0.35, location=(0, 8.6, Z0 + 0.17))
gold = bpy.context.object
gold.data.materials.append(bk.mat("estrade_or", GOLD, 0.3))
for c_ in list(gold.users_collection):
    c_.objects.unlink(gold)
col.objects.link(gold)
tag("1ER", (0, 8.0, Z0 + 0.2), 0.25, RED)
t3 = c3["start"] + 0.1
runner = anon("president")
bk.key_obj(runner, fr(t3) - 1, scale=0.0001, loc=(0.0, 40.0, Z0))
bk.key_obj(runner, fr(t3), scale=1.0, loc=(0.0, 40.0, Z0))
bk.walk(runner, fr(t3), fr(t3 + 1.3), (0.0, 40.0, Z0), (0.0, 8.6, Z0 + 0.35), speed_cycle=6)
bk.cheer(runner, fr(t3 + 1.4), fr(END), base_z=Z0 + 0.35)
for j, x in enumerate((-2.0, 2.0, -3.5, 3.5)):          # les autres arrivent plus tard
    o_ = anon("citoyen" if False else "boulanger")
    bk.key_obj(o_, fr(t3) - 1, scale=0.0001, loc=(x, 40.0, Z0))
    bk.key_obj(o_, fr(t3), scale=1.0, loc=(x, 40.0, Z0))
    bk.walk(o_, fr(t3), fr(t3 + 2.2 + 0.1 * j), (x, 40.0, Z0), (x, 9.2, Z0), speed_cycle=10)
    bk.idle(o_, fr(t3 + 2.4 + 0.1 * j), fr(END), 12)
events += [{"t": round(c3["start"], 2), "type": "hud_sub", "text": "PREMIER ARRIVE, PREMIER SERVI"}, {"t": round(c3["start"] + 0.1, 2), "type": "sfx", "name": "riser", "gain": 0.6},
           {"t": round(t3 + 1.4, 2), "type": "sfx", "name": "stamp", "gain": 0.8}, {"t": round(t3 + 1.4, 2), "type": "impact"}]
# cue 4: « ton prenom + ton poste » (tableau + foule)
c4 = cues[4 + OFF]
_tb = [block("tableau", (0, 13.4, Z0 + 1.3), (2.8, 0.1, 1.4), WOOD), block("tableau_in", (0, 13.34, Z0 + 1.3), (2.6, 0.06, 1.2), city.H("#1E3A2B")),
       tag("TON PRENOM\n+ TON POSTE", (0, 13.25, Z0 + 1.3), 0.22, WHITE)]
for o_ in _tb:                                          # le tableau n'apparait qu'a la cue 4
    sz = tuple(o_.scale)
    o_.scale = (0.0001,) * 3
    o_.keyframe_insert("scale", frame=1)
    o_.keyframe_insert("scale", frame=fr(c4["start"]) - 1)
    o_.scale = sz
    o_.keyframe_insert("scale", frame=fr(c4["start"]) + 4)
for j in range(14):
    x, y = -4.0 + (j % 7) * 1.35, 15.0 + (j // 7) * 1.5
    a_ = anon(rz.choice(["ministre", "patron", "maire", "boulanger", "pompier", "premier_ministre"]))
    t = c4["start"] + 0.1 * j
    pop(a_, t, x, y, rot=rz.uniform(-15, 15))
    bk.cheer(a_, fr(t) + 2, fr(END), base_z=Z0)
events += [{"t": round(c4["start"], 2), "type": "hud_sub", "text": "TON POSTE"}, {"t": round(c4["start"] + 0.2, 2), "type": "sfx", "name": "crowd_cheer", "gain": 0.6}]
# cue 5: invite un ami (deux amis se retrouvent)
c5 = cues[5 + OFF]
for s_, x in ((1, -0.7), (2, 0.7)):
    a_ = anon("ministre" if s_ == 1 else "habitant")
    t = c5["start"] + 0.3 * s_
    pop(a_, t, x, 9.8, rot=-s_ * 15)
    bk.wave(a_, fr(t) + 3, fr(END), side="R" if s_ == 1 else "L")
events += [{"t": round(c5["start"], 2), "type": "hud_sub", "text": "INVITE UN AMI"}, {"t": round(c5["start"] + 0.5, 2), "type": "sfx", "name": "fanfare", "gain": 0.5},
           {"t": round(c5["start"] + 0.6, 2), "type": "badge", "text": "TON AMI = TON MINISTRE", "color": "yellow"}]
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
    cd.dof.aperture_fstop = 1.8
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
sc.view_settings.exposure = sc.view_settings.exposure - 0.35
if args.blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.blend))
if not args.no_render:
    if args.range:
        sc.frame_start, sc.frame_end = args.range
    sc.render.filepath = os.path.join(os.path.abspath(args.out), "f_")
    bpy.ops.render.render(animation=True)
