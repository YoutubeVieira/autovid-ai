"""Insert « carte » (monde -> France -> village): ou habitent les habitants, combien; donnees monde/carte/spec.json - meme moteur que episode_monde.py.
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
import json as _json
from mathutils import Vector, geometry
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FONT = bpy.data.fonts.load(os.path.join(ROOT, "packs", "fonts", "LilitaOne-Regular.ttf"))
X0 = 2000.0
def P(lon, lat):
    return (X0 + lon * 0.7, lat * 1.0)
def txt(text, loc, size, color, rot=(62, 0, 0)):
    cu = bpy.data.curves.new("t", 'FONT')
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y, cu.font = text, size, 0.02 * size, 'CENTER', 'CENTER', FONT
    o = bpy.data.objects.new("t", cu)
    col.objects.link(o)
    o.location, o.rotation_euler = loc, tuple(math.radians(v) for v in rot)
    cu.materials.append(bk.mat("txt_" + str(len(bpy.data.materials)), color, 0.4))
    return o
def appear(objs, t, final=None):
    for o_ in objs:
        sz = tuple(final.get(o_.name, o_.scale)) if final else tuple(o_.scale)
        o_.scale = (0.0001,) * 3
        o_.keyframe_insert("scale", frame=1)
        o_.keyframe_insert("scale", frame=fr(t) - 1)
        o_.scale = sz
        o_.keyframe_insert("scale", frame=fr(t) + 5)
# --- carte: ocean + pays extrudes (Natural Earth, domaine public)
cs = _json.load(open(os.path.join(ROOT, "monde", "carte", "spec.json"), encoding="utf-8"))
geo = _json.load(open(os.path.join(ROOT, "packs", "geo", "ne_50m_admin_0_countries.geojson"), encoding="utf-8"))
bpy.ops.mesh.primitive_plane_add(size=1, location=(X0 - 40, 40, -0.08))
oc = bpy.context.object
oc.scale = (900, 500, 1)
oc.data.materials.append(bk.mat("ocean", city.H("#1B63B0"), 0.15))
for c_ in list(oc.users_collection):
    c_.objects.unlink(oc)
col.objects.link(oc)
def land(name, rings, color, h):
    verts, faces = [], []
    for ring in rings:
        pts = [P(x, y) for x, y in ring]
        n0 = len(verts)
        poly = [Vector((x, y, h)) for x, y in pts]
        try:
            tris = geometry.tessellate_polygon([poly])
        except Exception:
            continue
        verts += [(x, y, h) for x, y in pts] + [(x, y, -0.1) for x, y in pts]
        n = len(pts)
        faces += [(n0 + t[0], n0 + t[1], n0 + t[2]) for t in tris]
        faces += [(n0 + i, n0 + (i + 1) % n, n0 + n + (i + 1) % n, n0 + n + i) for i in range(n)]
    if not faces:
        return None
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    me.materials.append(bk.mat("land_" + name, color, 0.8))
    return o
LAND = [city.H("#6FB04F"), city.H("#8DBB5B"), city.H("#B5BE62"), city.H("#5FA05A")]
for f in geo["features"]:
    nm = f["properties"]["NAME"]
    g = f["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    rings = []
    for pl in polys:
        ext = pl[0]
        lons = [p[0] for p in ext]; lats = [p[1] for p in ext]
        cx, cy = sum(lons) / len(lons), sum(lats) / len(lats)
        if not (-130 < cx < 40 and 12 < cy < 72):
            continue
        if nm != "France" and len(ext) > 60:
            ext = ext[::2]
        if nm == "France" and not (-6 < cx < 10 and 41 < cy < 52):
            continue
        rings.append([(p[0], p[1]) for p in ext])
    if rings:
        land(nm.replace(" ", "_"), rings, city.H("#9BD35F") if nm == "France" else LAND[hash(nm) % 4], 0.5 if nm == "France" else 0.3)
# --- epingles et etiquettes
def pin(x, y, z, color, s, nom, sous, t, vue):
    objs = []
    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.0, radius2=0.32 * s, depth=1.2 * s, location=(x, y, z + 0.6 * s))
    c1 = bpy.context.object
    c1.data.materials.append(bk.mat("pin_" + nom, color, 0.3))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.34 * s, location=(x, y, z + 1.35 * s))
    c2 = bpy.context.object
    c2.data.materials.append(bk.mat("pinb_" + nom, color, 0.3))
    for o_ in (c1, c2):
        for cc in list(o_.users_collection):
            cc.objects.unlink(o_)
        col.objects.link(o_)
        objs.append(o_)
    objs.append(txt(nom.upper(), (x, y - 0.5 * s, z + 2.4 * s), 0.55 * s, WHITE))
    objs.append(txt(sous, (x, y - 0.5 * s, z + 1.85 * s), 0.34 * s, city.H("#FFE08A")))
    appear(objs, t)
    events.append({"t": round(t, 2), "type": "sfx", "name": "pop", "gain": 0.5})
RED_, BLUE_, GOLD_ = city.H("#E0301E"), city.H("#1C86E0"), city.H("#FFC21A")
LONG = len(cues) >= 7
T_US = cues[3]["start"] + 0.3 if LONG else 0.5
T_FR = (cues[2]["start"] + 0.5) if LONG else 2.2
STEP = 1.2 if LONG else 0.5
T_FRL = cues[1]["start"] + 0.3 if LONG else 1.95
events = [{"t": 0.0, "type": "hud_sub", "text": "OÙ VIVENT-ILS ?" if LONG else "OÙ HABITENT-ILS ?"}]
compte = 0
if LONG:
    cs["pins"].sort(key=lambda p_: ["Robin", "Mamie", "Léo"].index(p_["nom"]) if p_["nom"] in ("Robin", "Mamie", "Léo") else 9)
# vue 1: le monde -- la star (personnage) en Floride, puis les habitants en France
for p_ in cs["personnages"]:
    x, y = P(p_["lon"], p_["lat"])
    pin(x, y, 0.3, GOLD_, 4.5, p_["nom"], p_["ville"] + " · " + p_["pays"], T_US, "monde")
for i, p_ in enumerate(cs["pins"]):
    x, y = P(p_["lon"], p_["lat"])
    pin(x, y, 0.5, RED_ if p_["nom"] != "Léo" else city.H("#F2A413"), 1.5, p_["nom"], p_["ville"] + " · " + p_["metier"], T_FR + STEP * i, "france")
    compte += 1
    events.append({"t": round(T_FR + STEP * i, 2), "type": "counter", "value": compte})
fx_, fy_ = P(2.5, 53.2)
fr_lbl = txt(f"FRANCE · {cs['par_pays'].get('France', 0)} HABITANTS", (fx_ + 0.4, fy_ - 1.2, 4.5), 1.05, WHITE, rot=(62, 0, 0))
appear([fr_lbl], T_FRL)
ux, uy = P(-81.38, 36)
us_lbl = txt("ÉTATS-UNIS · 1 PERSONNAGE", (ux + 6, uy - 4, 5.5), 2.0, WHITE)
appear([us_lbl], T_US)
# vue 3: le village vu du ciel (position de chaque habitant dans la ville)
V_T = cues[4]["start"] if len(cues) >= 7 else cues[2]["start"]
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 19.8, Z0 + 0.04))
dom = bpy.context.object
dom.scale = (3.4, 3.4, 1)
dom.data.materials.append(bk.mat("domaine", city.H("#E2B94B"), 0.8))
for c_ in list(dom.users_collection):
    c_.objects.unlink(dom)
col.objects.link(dom)
appear([dom], V_T)
for i, p_ in enumerate(cs["pins"]):
    vx, vy = p_["village"]
    pin(vx, vy, Z0, RED_ if p_["nom"] != "Léo" else city.H("#F2A413"), 1.7, p_["nom"], p_.get("domaine", p_["metier"]), V_T + 0.25 + 0.3 * i, "village")
if not LONG:
  events += [{"t": round(cues[1]["start"], 2), "type": "hud_sub", "text": "LA FRANCE"}, {"t": round(V_T, 2), "type": "hud_sub", "text": "LE VILLAGE"},
             {"t": round(cues[0]["start"] + 0.05, 2), "type": "sfx", "name": "whoosh_fast", "gain": 0.7}, {"t": round(cues[1]["start"], 2), "type": "sfx", "name": "whoosh_fast", "gain": 0.7},
             {"t": round(V_T, 2), "type": "sfx", "name": "whoosh_fast", "gain": 0.7},
             {"t": round(V_T + 0.9, 2), "type": "badge", "text": f"{cs['total']} HABITANTS · {cs['places']} PLACÉS", "color": "yellow"}]
mx, my = P(-28, 38)
fx, fy = P(1.7, 46.6)
ux_, uy_ = P(-81.38, 28.54)
if len(cues) >= 7:
    shots = [(cues[0]["start"], cues[0]["end"], (mx - 14, -8.0, 62.0), (mx + 4, 6.0, 46.0), (mx - 16, 34.0, 0), (mx + 12, 40.0, 0), 20),
             (cues[1]["start"], cues[1]["end"], (fx - 2.0, 30.0, 17.0), (fx + 2.5, 36.0, 10.0), (fx, 46.2, 0), (fx + 0.2, 47.2, 0), 28),
             (cues[2]["start"], cues[2]["end"], (fx - 3.0, 36.5, 9.0), (fx + 3.0, 38.5, 7.5), (fx, 47.4, 0.5), (fx + 0.4, 47.6, 0.5), 28),
             (cues[3]["start"], cues[3]["end"], (ux_ - 12, uy_ - 12, 20), (ux_ + 3, uy_ - 6, 10), (ux_ - 4, uy_ + 4, 0), (ux_, uy_, 1), 26),
             (cues[4]["start"], cues[4]["end"], (0.0, 3.0, 24.0), (0.0, 9.0, 31.0), (0.0, 17.0, 0), (0.0, 18.0, 0), 30),
             (cues[5]["start"], cues[5]["end"], (fx, 26.0, 20.0), (fx + 1.0, 32.0, 15.0), (fx, 47.0, 0), (fx, 47.2, 0), 26),
             (cues[6]["start"], END, (mx, -10.0, 60.0), (mx + 6, 0.0, 50.0), (mx, 38.0, 0), (mx + 4, 38.0, 0), 22)]
    for k_, lab in enumerate(("OÙ VIVENT-ILS ?", "LA FRANCE : 3 HABITANTS", "PARIS · NANTES · CENTRE", "ÉTATS-UNIS : 1 PERSONNAGE", "LES DOMAINES", "TA VILLE · TON DOMAINE", "INVITE UN AMI")):
        events.append({"t": round(cues[k_]["start"], 2), "type": "hud_sub", "text": lab})
        if k_ > 0:
            events.append({"t": round(cues[k_]["start"], 2), "type": "sfx", "name": "whoosh_fast", "gain": 0.6})
    events.append({"t": round(cues[5]["start"] + 0.3, 2), "type": "badge", "text": f"{cs['total']} HABITANTS · {cs['places']} PLACÉS", "color": "yellow"})
else:
    shots = [(cues[0]["start"], cues[0]["end"], (mx - 14, -8.0, 62.0), (mx + 4, 6.0, 46.0), (mx - 16, 34.0, 0), (mx + 12, 40.0, 0), 20),
             (cues[1]["start"], cues[1]["end"], (fx - 2.0, 30.0, 17.0), (fx + 2.5, 36.0, 10.0), (fx, 46.2, 0), (fx + 0.2, 47.2, 0), 28),
             (cues[2]["start"], cues[2]["end"] + 0.2, (0.0, 3.0, 24.0), (0.0, 9.0, 31.0), (0.0, 17.0, 0), (0.0, 18.0, 0), 30)]
ci = 2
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
