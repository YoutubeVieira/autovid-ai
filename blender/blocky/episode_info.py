"""Episode 7 « ALERTE INFO »: studio (presentatrice originale Camille), cartes (Californie, New York), maquette d'aeroport, ferme de New York avec
uniquement des animaux. Plusieurs decors a des endroits differents, une camera par plan (marqueurs de la timeline).
    python episode_info.py -- --voice dossier_voix --out frames [--res 540 960] [--samples 8] [--range a b] [--blend f.blend]"""
import argparse, json, math, os, random, sys
import bpy
from mathutils import Vector, geometry

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import blocky as bk
import city
import animaux as A
import look

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--voice", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--res", type=int, nargs=2, default=[540, 960])
ap.add_argument("--samples", type=int, default=8)
ap.add_argument("--range", type=int, nargs=2)
ap.add_argument("--blend")
args = ap.parse_args(argv)
FPS = 24
fr = lambda t: int(round(t * FPS)) + 1
cues = json.load(open(os.path.join(args.voice, "voice.json"), encoding="utf-8"))["cues"]
END = cues[-1]["end"] + 0.25
H = city.H

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
col = bpy.data.collections.new("Info")
sc.collection.children.link(col)
city.build_world(sc)
look.relight(sc, "golden")
sun = bpy.data.objects["Sun"]
sun.data.energy = 2.2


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


# ================= DECOR A: studio d'info (0,0)
box("sol_studio", (0, 0, -0.06), (14, 10, 0.12), H("#1B2A4A"), 0.35)
box("mur_studio", (0, 3.2, 2.4), (14, 0.2, 5), H("#0E1B3C"), 0.5)
box("plafond", (0, -3.5, 5.0), (16, 18, 0.2), H("#0A1226"), 0.6)
box("mur_g", (-7, -3.5, 2.4), (0.2, 18, 5), H("#0E1B3C"), 0.5)
box("mur_d", (7, -3.5, 2.4), (0.2, 18, 5), H("#0E1B3C"), 0.5)
box("ecran_cadre", (0, 3.05, 2.2), (6.2, 0.12, 2.9), H("#05080F"), 0.2)
ecran = box("ecran", (0, 2.97, 2.2), (5.9, 0.04, 2.6), H("#101C3A"), 0.1)
alerte = txt("ALERTE INFO", (0, 2.9, 2.5), 0.62, (1.0, 0.12, 0.1), rot=(90, 0, 0), emit=6.0)
txt("LE MONDE INFO", (0, 2.9, 1.7), 0.32, (1, 1, 1), rot=(90, 0, 0), emit=3.0)
box("bureau", (0, -0.35, 0.35), (2.6, 0.9, 0.7), H("#F4F4F2"), 0.35)
box("bureau_bande", (0, -0.82, 0.5), (2.62, 0.02, 0.16), H("#E5252A"), 0.3)
box("micro_pied", (0.7, -0.4, 0.8), (0.04, 0.04, 0.18), H("#222222"))
box("micro", (0.7, -0.4, 0.92), (0.08, 0.08, 0.1), H("#222222"))
camille, _ = bk.make_character("Camille", col, shirt=H("#1E4FA8"), pants=H("#14213D"), hair="long", hair_color=H("#7B4A2A"), skin=bk.SKINS[1],
                               accessory="sash", face="smile", faces=["smile", "happy", "surprise", "sad", "angry", "laugh"], seed=88)
camille.location = (0, 0.6, 0.05)
camille.scale = (1.25, 1.25, 1.25)
bk.idle(camille, 1, fr(END), 12)
for t0, face in ((0.0, "surprise"), (3.6, "angry"), (12.0, "happy"), (17.0, "surprise"), (21.0, "smile"), (37.5, "happy"), (42.0, "laugh")):
    bk.set_face(camille, fr(t0), face)
bpy.ops.object.light_add(type='AREA', location=(0, -5, 4))
kl = bpy.context.active_object
kl.data.energy, kl.data.size, kl.rotation_euler = 900, 6, (math.radians(60), 0, 0)
bpy.ops.object.light_add(type='AREA', location=(-4, -2, 3))
fl = bpy.context.active_object
fl.data.energy, fl.data.size, fl.data.color, fl.rotation_euler = 500, 5, (0.6, 0.75, 1.0), (math.radians(70), 0, math.radians(-40))

# ================= DECOR B: carte (Californie / New York) a X0
X0 = 2000.0
P = lambda lon, lat: (X0 + lon * 0.7, lat)
geo = json.load(open(os.path.join(ROOT, "packs", "geo", "ne_50m_admin_0_countries.geojson"), encoding="utf-8"))
bpy.ops.mesh.primitive_plane_add(size=1, location=(X0 - 60, 40, -0.08))
oc = link(bpy.context.object)
oc.scale = (700, 400, 1)
oc.data.materials.append(bk.mat("ocean", H("#1B63B0"), 0.15))
LAND = [H("#6FB04F"), H("#8DBB5B"), H("#B5BE62"), H("#5FA05A")]
for f in geo["features"]:
    nm, g = f["properties"]["NAME"], f["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    verts, faces = [], []
    for pl in polys:
        ext = pl[0]
        cx, cy = sum(p[0] for p in ext) / len(ext), sum(p[1] for p in ext) / len(ext)
        if not (-135 < cx < -50 and 15 < cy < 62) and nm != "France":
            continue
        if len(ext) > 60:
            ext = ext[::2]
        pts = [P(x, y) for x, y in ext]
        n0 = len(verts)
        try:
            tris = geometry.tessellate_polygon([[Vector((x, y, 0.4)) for x, y in pts]])
        except Exception:
            continue
        verts += [(x, y, 0.4) for x, y in pts] + [(x, y, -0.1) for x, y in pts]
        n = len(pts)
        faces += [(n0 + t[0], n0 + t[1], n0 + t[2]) for t in tris]
        faces += [(n0 + i, n0 + (i + 1) % n, n0 + n + (i + 1) % n, n0 + n + i) for i in range(n)]
    if faces:
        me = bpy.data.meshes.new(nm)
        me.from_pydata(verts, [], faces)
        me.update()
        ob = bpy.data.objects.new(nm, me)
        col.objects.link(ob)
        me.materials.append(bk.mat("land" + nm, H("#9BD35F") if nm == "United States of America" else LAND[hash(nm) % 4], 0.8))
LA, NY = P(-118.24, 34.05), P(-74.0, 40.71)


def repere(pos, color, label, t, ring_color):
    objs = []
    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.0, radius2=1.3, depth=4.4, location=(pos[0], pos[1], 2.8))
    objs.append(link(bpy.context.object))
    objs[-1].data.materials.append(bk.mat("pin" + label, color, 0.3))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.4, location=(pos[0], pos[1], 5.6))
    objs.append(link(bpy.context.object))
    objs[-1].data.materials.append(bk.mat("pinb" + label, color, 0.3))
    objs.append(txt(label, (pos[0], pos[1] - 1.5, 8.6), 1.9, (1, 1, 1), rot=(62, 0, 0)))
    for o in objs:
        sz = tuple(o.scale)
        o.scale = (0.0001,) * 3
        o.keyframe_insert("scale", frame=1)
        o.keyframe_insert("scale", frame=fr(t) - 1)
        o.scale = sz
        o.keyframe_insert("scale", frame=fr(t) + 5)
    # onde de choc: anneaux qui grandissent
    for k in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.08, location=(pos[0], pos[1], 0.6))
        r = link(bpy.context.object)
        r.data.materials.append(emissive("onde" + label + str(k), ring_color, 4.0))
        r.scale = (0.0001,) * 3
        r.keyframe_insert("scale", frame=fr(t) - 1)
        for step in range(3):
            tt = t + 0.4 + 0.5 * k + 1.3 * step
            r.scale = (0.3,) * 3
            r.keyframe_insert("scale", frame=fr(tt))
            r.scale = (4.5,) * 3
            r.keyframe_insert("scale", frame=fr(tt + 1.2))
    return objs


repere(LA, H("#E0301E"), "LOS ANGELES · M5", cues[1]["start"] + 0.3, (1.0, 0.2, 0.1))
repere(NY, H("#1C86E0"), "NEW YORK", cues[4]["start"] + 0.3, (0.3, 0.6, 1.0))

# ================= DECOR C: maquette d'aeroport a AIR
AIR = Vector((0, -300, 0))
box("piste", AIR + Vector((0, 0, 0.05)), (60, 5, 0.1), H("#2B2B33"), 0.8)
for i in range(-10, 11):
    box("ligne", AIR + Vector((i * 2.6, 0, 0.11)), (1.2, 0.18, 0.02), H("#F4F4F2"))
box("herbe_a", AIR + Vector((0, 0, -0.1)), (200, 120, 0.1), H("#6FB04F"), 0.9)
box("terminal", AIR + Vector((-8, 9, 1.6)), (14, 4, 3.2), H("#E8E3D6"), 0.5)
box("terminal_vitre", AIR + Vector((-8, 6.95, 1.6)), (13, 0.1, 1.6), H("#4F9BE0"), 0.1)
box("tour", AIR + Vector((8, 10, 3.2)), (1.6, 1.6, 6.4), H("#D9D9DE"), 0.5)
box("tour_haut", AIR + Vector((8, 10, 6.9)), (2.6, 2.6, 1.2), H("#4F9BE0"), 0.1)
plane = bpy.data.objects.new("avion", None)
col.objects.link(plane)
plane.scale = (2.4, 2.4, 2.4)
box("fuselage", (0, 0, 0), (4.2, 0.9, 0.9), H("#F4F4F2"), 0.35).parent = plane
box("nez", (2.2, 0, 0), (0.7, 0.7, 0.7), H("#E5252A"), 0.35).parent = plane
box("aile", (0.2, 0, 0), (1.2, 5.0, 0.12), H("#D0D3DA"), 0.4).parent = plane
box("derive", (-1.9, 0, 0.7), (0.8, 0.12, 1.1), H("#E5252A"), 0.35).parent = plane
box("stab", (-1.9, 0, 0.2), (0.7, 2.0, 0.1), H("#D0D3DA"), 0.4).parent = plane
c2 = cues[2]
for t, loc, rz in ((c2["start"], (-30, 4, 9), 0), (c2["start"] + 2.0, (-6, 0.2, 2.2), 0), (c2["start"] + 2.6, (-1, 0.0, 2.0), 0), (c2["start"] + 3.8, (14, -3, 10), 8)):
    plane.location = tuple(AIR + Vector(loc))
    plane.rotation_euler = (math.radians(-8 if t > c2["start"] + 2.5 else 6), 0, math.radians(rz))
    plane.keyframe_insert("location", frame=fr(t))
    plane.keyframe_insert("rotation_euler", frame=fr(t))

# ================= DECOR D: ferme de New York a FARM (uniquement des animaux)
FARM = Vector((-300, 0, 0))
box("herbe", FARM + Vector((0, 8, -0.06)), (50, 40, 0.12), H("#6FB04F"), 0.9)
box("grange", FARM + Vector((9, 16, 2.0)), (6, 5, 4), H("#B02A20"), 0.6)
box("grange_toit", FARM + Vector((9, 16, 4.5)), (6.6, 5.6, 1.0), H("#5A2A20"), 0.6)
box("grange_porte", FARM + Vector((9, 13.45, 1.3)), (2, 0.1, 2.6), H("#F4F4F2"), 0.6)
for i in range(-6, 7):
    box("cloture", FARM + Vector((i * 2.0, -0.2, 0.55)), (0.12, 0.12, 1.1), H("#8A5A2B"))
box("cloture_h", FARM + Vector((0, -0.2, 0.85)), (26, 0.08, 0.1), H("#8A5A2B"))
rz = random.Random(5)
for i in range(7):
    x, y = rz.uniform(-9, 3), rz.uniform(14, 22)
    s = rz.uniform(1.5, 2.2)
    box("arbre_t", FARM + Vector((x, y, 0.8 * s)), (0.5 * s, 0.5 * s, 1.6 * s), H("#6B3F1F"))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.3 * s, location=tuple(FARM + Vector((x, y, 2.4 * s))))
    link(bpy.context.object).data.materials.append(bk.mat("feuilles" + str(i), H("#2F8F3A"), 0.8))
f_ = fr
cows = [A.cow(col, f"vache{i}", tuple(FARM + Vector(p)), yaw=-90 + y_, s=2.0) for i, (p, y_) in enumerate((((-5.5, 6, 0), 20), ((-2.0, 8.5, 0), -15), ((-8.0, 9.5, 0), 40)))]
hens = [A.hen(col, f"poule{i}", tuple(FARM + Vector(p)), yaw=-90 + rz.uniform(-60, 60), s=2.2) for i, p in enumerate(((3.0, 5, 0), (4.5, 7, 0), (6.0, 5.5, 0), (7.0, 8, 0), (5.0, 9.5, 0)))]
dogs = [A.dog(col, f"chien{i}", tuple(FARM + Vector(p)), yaw=-90 + y_, s=2.0) for i, (p, y_) in enumerate((((0.5, 4.5, 0), 20), ((1.8, 6.5, 0), -30)))]
cats = [A.cat(col, f"chat{i}", tuple(FARM + Vector(p)), yaw=-90 + y_, s=2.2, color=cl) for i, (p, y_, cl) in enumerate((((-1.0, 3.5, 0), 10, "#8D8D95"), ((9.0, 3.5, 0), -20, "#E39A3D")))]
c5, c6, c7, c8 = cues[5], cues[6], cues[7], cues[8]
for c_ in cows:
    A.graze(c_, 1, fr(c5["start"] + 0.5))
    A.alert_up(c_, fr(c6["start"]))
    A.graze(c_, fr(c6["start"]) + 20, fr(c7["start"]))
    A.alert_up(c_, fr(c8["start"]))
rz2 = random.Random(9)
for h_ in hens:
    p0 = h_.location.copy()
    pts = [p0] + [Vector((p0.x + rz2.uniform(-2.5, 2.5), p0.y + rz2.uniform(-1.5, 2.0), p0.z)) for _ in range(6)] + [p0]
    A.hen_run(h_, fr(c7["start"]), fr(c8["start"]), [tuple(p) for p in pts])
for d_ in dogs:
    A.bark(d_, fr(c8["start"]), fr(c8["start"] + 2.0))
    A.wag(d_, fr(c8["start"] + 2.0), fr(END), 12, 20)
A.sleep(cats[0], fr(c8["start"]), fr(END))
A.sleep(cats[1], fr(c8["start"]), fr(END))

# ================= EVENTS (habillage monte ensuite) + CAMERAS
events = [{"t": 0.0, "type": "hud_sub", "text": "ALERTE INFO · SÉISME EN CALIFORNIE"}]
def ev(t, kind, **kw):
    events.append({"t": round(t, 2), "type": kind, **kw})
ev(0.2, "sfx", name="riser", gain=0.8)
ev(cues[1]["start"], "hud_sub", text="LOS ANGELES · MAGNITUDE 5"); ev(cues[1]["start"] + 0.2, "sfx", name="rumble", gain=0.7)
ev(cues[2]["start"], "hud_sub", text="AÉROPORT : UN AVION RENONCE À ATTERRIR"); ev(cues[2]["start"] + 0.5, "sfx", name="whoosh_fast", gain=0.6)
ev(cues[3]["start"], "hud_sub", text="AUCUNE VICTIME · ALERTE LEVÉE"); ev(cues[3]["start"], "badge", text="AUCUNE VICTIME", color="green"); ev(cues[3]["start"], "sfx", name="ding", gain=0.7)
ev(cues[4]["start"], "hud_sub", text="NEW YORK"); ev(cues[4]["start"] + 0.2, "sfx", name="rumble", gain=0.5)
ev(cues[5]["start"], "hud_sub", text="NEW YORK : 0 HABITANT · 12 ANIMAUX"); ev(cues[5]["start"], "badge", text="0 HABITANT · 12 ANIMAUX", color="yellow")
ev(cues[5]["start"] + 0.5, "sfx", name="wind_ash", gain=0.4)
ev(cues[6]["start"], "sfx", name="gasp", gain=0.3)
ev(cues[7]["start"], "sfx", name="whoosh", gain=0.5)
ev(cues[8]["start"], "sfx", name="pop", gain=0.6)
ev(cues[9]["start"], "hud_sub", text="AUCUN BLESSÉ"); ev(cues[10]["start"], "hud_sub", text="NEW YORK ATTEND SON 1ER HABITANT"); ev(cues[10]["start"] + 0.2, "badge", text="1ER HABITANT ?", color="yellow"); ev(cues[10]["start"] + 0.3, "sfx", name="fanfare", gain=0.4)
ev(cues[11]["start"], "hud_sub", text="ÉCRIS TON PRÉNOM + TON MÉTIER")
cx = lambda x, y, z: (x, y, z)
SHOTS = [  # (t0, t1, cam0, cam1, cible0, cible1, focale)
    (cues[0]["start"], cues[1]["start"], (0, -9.0, 2.4), (0, -6.0, 2.0), (0, 0.6, 1.9), (0, 0.6, 1.9), 30),
    (cues[1]["start"], cues[2]["start"], (LA[0] + 30, LA[1] - 24, 26), (LA[0] + 7, LA[1] - 8, 11), (LA[0] + 14, LA[1] + 4, 0), (LA[0], LA[1], 1), 26),
    (cues[2]["start"], cues[3]["start"], tuple(AIR + Vector((-14, -15, 6))), tuple(AIR + Vector((4, -13, 5))), tuple(AIR + Vector((-8, 0, 3))), tuple(AIR + Vector((0, 0, 2.5))), 28),
    (cues[3]["start"], cues[4]["start"], (0, -4.6, 2.0), (0, -3.6, 2.0), (0, 0.6, 1.9), (0, 0.6, 1.9), 40),
    (cues[4]["start"], cues[5]["start"], (NY[0] - 22, NY[1] - 22, 26), (NY[0] - 5, NY[1] - 7, 11), (NY[0] - 12, NY[1] + 2, 0), (NY[0], NY[1], 1), 26),
    (cues[5]["start"], cues[6]["start"], tuple(FARM + Vector((0, -14, 15))), tuple(FARM + Vector((0, -7, 9))), tuple(FARM + Vector((0, 7, 0))), tuple(FARM + Vector((0, 8, 0.5))), 28),
    (cues[6]["start"], cues[7]["start"], tuple(FARM + Vector((-9, 0.5, 2.2))), tuple(FARM + Vector((-6.5, 1.5, 2.0))), tuple(FARM + Vector((-5, 7, 1.2))), tuple(FARM + Vector((-4.5, 7.5, 1.3))), 30),
    (cues[7]["start"], cues[8]["start"], tuple(FARM + Vector((4.0, 0.0, 2.8))), tuple(FARM + Vector((5.0, 1.5, 2.4))), tuple(FARM + Vector((5.2, 7, 0.8))), tuple(FARM + Vector((5.2, 8, 0.8))), 30),
    (cues[8]["start"], cues[8]["start"] + 2.0, tuple(FARM + Vector((0.4, 1.2, 1.5))), tuple(FARM + Vector((1.0, 2.0, 1.4))), tuple(FARM + Vector((1.1, 5.5, 1.0))), tuple(FARM + Vector((1.2, 5.6, 1.0))), 32),
    (cues[8]["start"] + 2.0, cues[9]["start"], tuple(FARM + Vector((-2.8, 0.2, 1.2))), tuple(FARM + Vector((-1.6, 0.8, 1.1))), tuple(FARM + Vector((-1.0, 3.5, 0.6))), tuple(FARM + Vector((-0.9, 3.6, 0.6))), 32),
    (cues[9]["start"], cues[10]["start"], tuple(FARM + Vector((0, -9, 6))), tuple(FARM + Vector((0, -6, 5))), tuple(FARM + Vector((1, 7, 0.8))), tuple(FARM + Vector((1, 7, 0.8))), 24),
    (cues[10]["start"], END, (0, -4.6, 2.0), (0, -3.4, 2.0), (0, 0.6, 1.9), (0, 0.6, 1.9), 40),
]
cams = []
for n, (t0, t1, c0, c1, g0, g1, lens) in enumerate(SHOTS, 1):
    cd = bpy.data.cameras.new(f"Cam{n}")
    cd.lens = lens
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 2.2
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
    cams.append(co)
    if n > 1:
        ev(t0, "cut")
sc.camera = cams[0]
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
sc.view_settings.exposure = -0.7
if args.blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.blend))
sc.render.filepath = os.path.join(os.path.abspath(args.out), "f_")
if args.range:
    sc.frame_start, sc.frame_end = args.range
    bpy.ops.render.render(animation=True)
elif "--no-render" not in argv:
    bpy.ops.render.render(animation=True)
