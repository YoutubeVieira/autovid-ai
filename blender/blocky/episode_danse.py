"""Episode 5 « La danse du monde »: parc d'attractions de nuit (la STAR originale, seule), carte France (Paris/Nantes), rue du village: Robin, Mamie,
chats, chiens, souris et mannequins qui dansent; la nuit tombe. Aucune chanson dans le fichier (ajoutee dans TikTok).
    python episode_danse.py -- --voice dossier_voix --out frames [--res 540 960] [--samples 8] [--range a b]"""
import argparse, json, math, os, random, sys
import bpy
from mathutils import Vector, geometry

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "monde"))
import blocky as bk
import city
import animaux as A
import look
import monde as M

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
H = city.H

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
col = bpy.data.collections.new("Danse")
sc.collection.children.link(col)
city.build_city(col)
city.build_world(sc)
look.relight(sc, "dusk")
Z0 = 0.05
sun = bpy.data.objects["Sun"]
world_bg = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND')
PAL = city.PAL
COLORS = {"bleu_ciel": PAL["primaires"]["bleu_ciel"], "bleu_profond": PAL["primaires"]["bleu_profond"], "rouge": PAL["primaires"]["rouge"],
          "or": PAL["primaires"]["or"], "vert": PAL["primaires"]["vert"], "brun": PAL["bois_brique"]["brun"], "brun_fonce": PAL["bois_brique"]["brun_fonce"],
          "creme": PAL["pierre_sable"]["creme"], "quasi_noir": PAL["neutres"]["quasi_noir"], "blanc": "#F4F4F2", "gris": "#7A7A80"}
HAIR = [H(PAL["bois_brique"]["brun_fonce"]), H(PAL["neutres"]["quasi_noir"]), H(PAL["bois_brique"]["brun"]), H(PAL["bois_brique"]["ocre"]), H(PAL["primaires"]["rouge"])]


def link(o):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    return o


def box(name, loc, size, color, rough=0.6, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name, o.scale = name, size
    o.rotation_euler = tuple(math.radians(v) for v in rot)
    o.data.materials.append(bk.mat(name + str(len(bpy.data.materials)), color, rough))
    return link(o)


def emissive(name, rgb, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes
    n.clear()
    e = n.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*rgb, 1)
    e.inputs["Strength"].default_value = strength
    o = n.new("ShaderNodeOutputMaterial")
    m.node_tree.links.new(e.outputs[0], o.inputs[0])
    return m


FONT = bpy.data.fonts.load(os.path.join(ROOT, "packs", "fonts", "Poppins-ExtraBold.ttf"))


def txt(text, loc, size, color, rot=(90, 0, 0), emit=None):
    cu = bpy.data.curves.new("t", 'FONT')
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y, cu.font = text, size, 0.01 * size, 'CENTER', 'CENTER', FONT
    o = bpy.data.objects.new("t", cu)
    col.objects.link(o)
    o.location, o.rotation_euler = loc, tuple(math.radians(v) for v in rot)
    cu.materials.append(emissive("te" + str(len(bpy.data.materials)), color, emit) if emit else bk.mat("tx" + str(len(bpy.data.materials)), color, 0.4))
    return o


def figure(name, lk, seed, faces=("smile", "happy", "laugh", "surprise", "sleepy")):
    c = lambda k: H(COLORS[k]) if k else None
    a, _ = bk.make_character(name, col, shirt=c(lk["shirt"]), pants=c(lk["pants"]), hair=lk["hair"], hair_color=HAIR[lk["hair_color"]], skin=bk.SKINS[lk["skin"]],
                             hat=lk.get("hat"), hat_color=c(lk.get("hat_color")) or (0.1, 0.1, 0.1), accessory=lk.get("accessory"), face="smile", faces=list(faces), seed=seed)
    return a


def pop_in(o, t, final=None):
    f0 = fr(t)
    sz = tuple(o.scale) if final is None else final
    o.scale = (0.0001,) * 3
    o.keyframe_insert("scale", frame=1)
    o.keyframe_insert("scale", frame=f0 - 1)
    o.scale = sz
    o.keyframe_insert("scale", frame=f0 + 4)


events = [{"t": 0.0, "type": "hud_sub", "text": "ÉTATS-UNIS"}]
ev = lambda t, k, **kw: events.append({"t": round(t, 2), "type": k, **kw})
st = M.load()
hab = {h["prenom"]: h for h in st["habitants"]}

# ======= DECOR 1: parc d'attractions de nuit (USA) a PARK, avec la STAR seule
PARK = Vector((0, 600, 0))
box("sol_parc", PARK + Vector((0, 0, -0.1)), (120, 90, 0.2), H("#1F3B2C"), 0.9)
box("allee", PARK + Vector((0, 4, 0.02)), (6, 70, 0.06), H("#B7A98B"), 0.8)
wheel = bpy.data.objects.new("grande_roue", None)
col.objects.link(wheel)
wheel.location = PARK + Vector((-14, 30, 9))
for i in range(8):
    a_ = i / 8 * math.tau
    sp = box("rayon", (0, 0, 0), (0.18, 0.18, 17), H("#C9CED8"), 0.4, rot=(0, math.degrees(a_), 0))
    sp.parent = wheel
    g = box("nacelle", (8.5 * math.sin(a_), 0, 8.5 * math.cos(a_)), (1.4, 1.2, 1.2), [H("#E0301E"), H("#FFC21A"), H("#1C86E0"), H("#2F9E44")][i % 4], 0.4)
    g.parent = wheel
    bulb = box("ampoule", (8.5 * math.sin(a_ + 0.2), 0, 8.5 * math.cos(a_ + 0.2)), (0.4, 0.4, 0.4), (1, 1, 1))
    bulb.data.materials.clear()
    bulb.data.materials.append(emissive("amp" + str(i), (1.0, 0.8, 0.3), 8.0))
    bulb.parent = wheel
for t, ang in ((0.0, 0), (END, 360)):
    wheel.rotation_euler = (math.radians(90), 0, 0)
    wheel.rotation_euler.y = math.radians(ang)
    wheel.keyframe_insert("rotation_euler", frame=fr(t))
box("pied_roue1", PARK + Vector((-14, 30, 4.4)), (0.6, 0.6, 9), H("#8A93A6"), 0.4, rot=(0, 0, 0)).location.x += 0
for k in range(14):                                         # montagnes russes en briques
    x = -34 + k * 2.2
    z = 4 + 4 * math.sin(k / 2.2)
    box("rail", PARK + Vector((x, 38, z)), (2.4, 0.5, 0.35), H("#E5252A"), 0.4)
    box("pilier", PARK + Vector((x, 38, z / 2)), (0.3, 0.3, z), H("#8A93A6"), 0.5)
lamp_mat = emissive("lampe", (1.0, 0.75, 0.35), 10.0)
for k in range(10):
    for sx in (-1, 1):
        box("poteau", PARK + Vector((sx * 3.6, -8 + k * 6, 1.6)), (0.12, 0.12, 3.2), H("#222222"))
        b_ = box("lanterne", PARK + Vector((sx * 3.6, -8 + k * 6, 3.3)), (0.5, 0.5, 0.5), (1, 1, 1))
        b_.data.materials.clear()
        b_.data.materials.append(lamp_mat)
for nom_ in ("P1", "P2"):
    bpy.ops.object.light_add(type='POINT', location=tuple(PARK + Vector((0 if nom_ == "P1" else -6, 8, 4))))
    pl = bpy.context.active_object
    pl.data.energy, pl.data.color = 1500, (1.0, 0.7, 0.35)
star_look = {"shirt": "bleu_profond", "pants": "quasi_noir", "hair": "spiky", "hair_color": 1, "skin": 3, "accessory": None, "hat": None}
star = bk.make_character("Star", col, shirt=H("#7B3FBF"), pants=H("#14102B"), hair="spiky", hair_color=H("#14102B"), skin=bk.SKINS[3], hat=None, face="sad",
                         faces=["sad", "surprise", "happy", "laugh", "wink"], seed=21)[0]
star.location = tuple(PARK + Vector((0, 2.0, 0.05)))
bk.idle(star, 1, fr(END), 12)
for t0, f_ in ((0.0, "sad"), (cues[1]["start"], "sad"), (cues[7]["start"], "surprise"), (cues[8]["start"], "happy"), (cues[9]["start"], "laugh")):
    bk.set_face(star, fr(t0), f_)
txt("SEULE", tuple(PARK + Vector((0, 1.4, 3.3))), 0.5, (1, 1, 1), rot=(90, 0, 0), emit=2.0)

# ======= DECOR 2: carte (France) a X0
X0 = 2000.0
P = lambda lon, lat: (X0 + lon * 0.7, lat)
geo = json.load(open(os.path.join(ROOT, "packs", "geo", "ne_50m_admin_0_countries.geojson"), encoding="utf-8"))
bpy.ops.mesh.primitive_plane_add(size=1, location=(X0 - 20, 45, -0.08))
oc = link(bpy.context.object)
oc.scale = (300, 200, 1)
oc.data.materials.append(bk.mat("ocean", H("#1B63B0"), 0.15))
for f in geo["features"]:
    nm, g = f["properties"]["NAME"], f["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    verts, faces = [], []
    for pl_ in polys:
        ext = pl_[0]
        cx, cy = sum(p[0] for p in ext) / len(ext), sum(p[1] for p in ext) / len(ext)
        if not (-12 < cx < 30 and 34 < cy < 62):
            continue
        pts = [P(x, y) for x, y in ext]
        n0 = len(verts)
        try:
            tris = geometry.tessellate_polygon([[Vector((x, y, 0.4)) for x, y in pts]])
        except Exception:
            continue
        verts += [(x, y, 0.5 if nm == "France" else 0.3) for x, y in pts] + [(x, y, -0.1) for x, y in pts]
        n = len(pts)
        faces += [(n0 + t[0], n0 + t[1], n0 + t[2]) for t in tris]
        faces += [(n0 + i, n0 + (i + 1) % n, n0 + n + (i + 1) % n, n0 + n + i) for i in range(n)]
    if faces:
        me = bpy.data.meshes.new(nm)
        me.from_pydata(verts, [], faces)
        me.update()
        ob = bpy.data.objects.new(nm, me)
        col.objects.link(ob)
        me.materials.append(bk.mat("land" + nm, H("#9BD35F") if nm == "France" else [H("#6FB04F"), H("#8DBB5B"), H("#B5BE62")][hash(nm) % 3], 0.8))
PARIS, NANTES = P(2.3522, 48.8566), P(-1.5536, 47.2184)
for pos, nom, t in ((PARIS, "ROBIN · PARIS", cues[3]["start"] + 0.3), (NANTES, "MAMIE · NANTES", cues[3]["start"] + 1.6)):
    objs = []
    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.0, radius2=0.35, depth=1.3, location=(pos[0], pos[1], 1.1))
    objs.append(link(bpy.context.object))
    objs[-1].data.materials.append(bk.mat("pin" + nom, H("#E0301E"), 0.3))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.38, location=(pos[0], pos[1], 1.9))
    objs.append(link(bpy.context.object))
    objs[-1].data.materials.append(bk.mat("pinb" + nom, H("#E0301E"), 0.3))
    objs.append(txt(nom, (pos[0], pos[1] - 0.6, 3.0), 0.5, (1, 1, 1), rot=(62, 0, 0)))
    for o in objs:
        pop_in(o, t)
    ev(t, "sfx", name="pop", gain=0.6)

# ======= DECOR 3: la rue du village (origine): Robin, Mamie, animaux, mannequins
robin = figure("Robin", hab["Robin"]["look"], 2)
mamie = figure("Mamie", hab["Mamie"]["look"], 1)
for a_, x, rot in ((robin, 1.4, -10), (mamie, -1.4, 10)):
    a_.location = (x, 12.0, Z0)
    a_.rotation_euler.z = math.radians(rot)
    bk.key_obj(a_, 1, loc=(x, 12.0, Z0), rot_z=rot, scale=1.0)
c5, c6, c7, c8 = cues[5], cues[6], cues[7], cues[8]
animaux = []
rz = random.Random(3)
for i, (kind, x, y) in enumerate((("chat", -3.0, 15.0), ("chat", 3.2, 15.4), ("chien", -1.8, 16.5), ("chien", 1.8, 16.8), ("souris", -0.5, 14.2), ("souris", 0.7, 14.6), ("souris", 2.4, 13.6))):
    fn = {"chat": A.cat, "chien": A.dog, "souris": A.mouse}[kind]
    a_ = fn(col, f"{kind}{i}", (x, y, Z0), yaw=-90 + rz.uniform(-20, 20), s={"chat": 2.0, "chien": 1.9, "souris": 2.6}[kind])
    pop_in(a_, c5["start"] + 0.25 * i)
    animaux.append(a_)
    ev(c5["start"] + 0.25 * i, "sfx", name="pop", gain=0.4)
manns = []
for j in range(8):
    lk = {"shirt": "gris", "pants": "quasi_noir", "hair": "cap", "hair_color": 1, "skin": 0, "accessory": None, "hat": None}
    m_ = figure(f"Mannequin{j}", lk, 50 + j, faces=("sleepy", "smile"))
    x, y = -4.5 + (j % 4) * 3.0, 19.0 + (j // 4) * 2.2
    m_.location = (x, y, Z0)
    m_.rotation_euler.z = math.radians(rz.uniform(-15, 15))
    pop_in(m_, c6["start"] + 0.2 * j)
    bk.set_face(m_, fr(c6["start"] + 0.2 * j) + 4, "smile")
    manns.append(m_)
# la nuit tombe au moment des mannequins: soleil et ciel s'eteignent, lampadaires s'allument
def key_val(sock_owner, attr, t, v):
    setattr(sock_owner, attr, v)
    sock_owner.keyframe_insert(attr, frame=fr(t))
key_val(sun.data, "energy", c6["start"] - 0.4, sun.data.energy)
key_val(sun.data, "energy", c6["start"] + 1.0, 0.5)
sk = world_bg.inputs["Strength"]
sk.keyframe_insert("default_value", frame=fr(c6["start"]) - 10)
sk.default_value = 0.07
sk.keyframe_insert("default_value", frame=fr(c6["start"]) + 24)
for y in range(8, 40, 6):
    for sx in (-1, 1):
        bpy.ops.object.light_add(type='POINT', location=(sx * 3.3, y, 3.1))
        L = bpy.context.active_object
        L.data.color = (1.0, 0.66, 0.32)
        L.data.energy = 0
        L.data.keyframe_insert("energy", frame=fr(c6["start"]) - 6)
        L.data.energy = 650
        L.data.keyframe_insert("energy", frame=fr(c6["start"]) + 20)
# danses (rebonds/balancement)
for a_ in animaux:
    A.hop(a_, fr(c5["start"] + 0.6), fr(END), period=10, amp=0.28, sway=14)
for m_ in manns:
    A.hop(m_, fr(c6["start"] + 1.0), fr(END), period=12, amp=0.22, sway=10)
bk.cheer(robin, fr(cues[7]["start"]), fr(END), base_z=Z0)
bk.cheer(mamie, fr(cues[7]["start"]), fr(END), base_z=Z0)
bk.wave(robin, fr(cues[3]["start"]), fr(cues[7]["start"]), side="R")
bk.wave(mamie, fr(cues[3]["start"]), fr(cues[7]["start"]), side="L")
# la star n'est plus seule (cue 8): une partie de la foule apparait dans le parc
for j, (kind, x) in enumerate((("chat", -2.4), ("chien", 2.2), ("souris", -1.2), ("chat", 1.4))):
    fn = {"chat": A.cat, "chien": A.dog, "souris": A.mouse}[kind]
    a_ = fn(col, f"parc_{kind}{j}", tuple(PARK + Vector((x, 5.5 + 0.6 * j, 0.05))), yaw=-90, s={"chat": 2.0, "chien": 1.9, "souris": 2.6}[kind])
    pop_in(a_, cues[8]["start"] + 0.3 * j)
    A.hop(a_, fr(cues[8]["start"] + 0.5 + 0.3 * j), fr(END), period=10, amp=0.28, sway=14)
bk.cheer(star, fr(cues[8]["start"]), fr(END), base_z=0.05)
# habillage (montage): chapitres, sons
labels = ["ÉTATS-UNIS", "LA STAR EST SEULE", "FRANCE : 2 HABITANTS", "PARIS · NANTES", "LA MUSIQUE COMMENCE", "ILS DANSENT", "LA NUIT", "ILS MÈNENT LA DANSE", "LA STAR N'EST PLUS SEULE", "INVITE UN AMI"]
for k_, lab in enumerate(labels):
    ev(cues[min(k_, len(cues) - 1)]["start"], "hud_sub", text=lab)
    if k_ > 0:
        ev(cues[min(k_, len(cues) - 1)]["start"], "sfx", name="whoosh_fast", gain=0.5)
ev(cues[6]["start"], "sfx", name="rumble", gain=0.6)
ev(cues[8]["start"], "sfx", name="fanfare", gain=0.4)
ev(cues[9]["start"], "badge", text="INVITE UN AMI", color="yellow")

# ======= cameras (une par plan)
FX = P(2.0, 47.6)
mp = P(-1.0, 48.0)
SHOTS = [
    (cues[0]["start"], cues[1]["start"], tuple(PARK + Vector((0, -12, 6))), tuple(PARK + Vector((0, -4, 3))), tuple(PARK + Vector((0, 26, 7))), tuple(PARK + Vector((0, 12, 4))), 26),
    (cues[1]["start"], cues[2]["start"], tuple(PARK + Vector((3, -4, 1.6))), tuple(PARK + Vector((1.5, -0.8, 1.7))), tuple(PARK + Vector((0, 2, 1.5))), tuple(PARK + Vector((0, 2, 1.6))), 34),
    (cues[2]["start"], cues[3]["start"], (FX[0] - 3, 30, 18), (FX[0], 36, 11), (FX[0], 47, 0), (FX[0], 47.6, 0), 26),
    (cues[3]["start"], cues[4]["start"], (mp[0] - 1, 40.5, 8.0), (mp[0] + 2.5, 42.0, 7.5), (mp[0] + 1.5, 47.8, 0.5), (mp[0] + 1.8, 48.0, 0.5), 28),
    (cues[4]["start"], cues[5]["start"], (0, 6.5, 2.4), (0, 8.5, 2.2), (0, 13.5, 1.3), (0, 13.5, 1.3), 30),
    (cues[5]["start"], cues[6]["start"], (0, 8.0, 2.8), (0, 10.5, 2.2), (0, 15.0, 0.9), (0, 15.2, 0.9), 26),
    (cues[6]["start"], cues[7]["start"], (0, 10.5, 2.6), (0, 12.5, 2.0), (0, 20.0, 1.2), (0, 20.0, 1.3), 24),
    (cues[7]["start"], cues[8]["start"], (0, 6.0, 2.0), (0, 8.0, 1.8), (0, 12.5, 1.5), (0, 12.5, 1.6), 30),
    (cues[8]["start"], cues[9]["start"], tuple(PARK + Vector((0, -7, 2.4))), tuple(PARK + Vector((0, -4, 2.0))), tuple(PARK + Vector((0, 4, 1.4))), tuple(PARK + Vector((0, 4.5, 1.5))), 30),
    (cues[9]["start"], END, (0, 5.0, 2.8), (0, 7.0, 2.4), (0, 15.5, 1.3), (0, 15.5, 1.3), 24),
]
for n, (t0, t1, c0, c1, g0, g1, lens) in enumerate(SHOTS, 1):
    cd = bpy.data.cameras.new(f"Cam{n}")
    cd.lens = lens
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 2.4
    co = bpy.data.objects.new(f"Cam{n}", cd)
    col.objects.link(co)
    tgt = bpy.data.objects.new(f"Tgt{n}", None)
    col.objects.link(tgt)
    c = co.constraints.new('TRACK_TO')
    c.target, c.track_axis, c.up_axis = tgt, 'TRACK_NEGATIVE_Z', 'UP_Y'
    cd.dof.focus_object = tgt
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
sc.view_settings.exposure = -0.3
sc.render.filepath = os.path.join(os.path.abspath(args.out), "f_")
if args.range:
    sc.frame_start, sc.frame_end = args.range
if "--no-render" not in argv:
    bpy.ops.render.render(animation=True)
