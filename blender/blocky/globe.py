"""Globe 3D: TOUS les pays du monde (Natural Earth, domaine public) extrudés sur une sphère qui tourne, planète Mars au loin, flotte d'extraterrestres qui se prépare.
    python globe.py -- --out dossier [--res 540 960] [--samples 12] [--frames 40 150 300] [--blend globe.blend] [--seconds 30]
Rendu d'images fixes aux numéros demandés (24 i/s) ou animation complète si --frames absent."""
import argparse, json, math, os, random, sys
import bpy, bmesh
from mathutils import Vector, geometry

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import blocky as bk
import city

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--res", type=int, nargs=2, default=[540, 960])
ap.add_argument("--samples", type=int, default=12)
ap.add_argument("--frames", type=int, nargs="*")
ap.add_argument("--blend")
ap.add_argument("--seconds", type=float, default=30.0)
ap.add_argument("--geo", default=os.path.join(ROOT, "packs", "geo", "ne_50m_admin_0_countries.geojson"))
args = ap.parse_args(argv)
FPS = 24
N = int(args.seconds * FPS)
fr = lambda t: int(round(t * FPS)) + 1

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
col = bpy.data.collections.new("Espace")
sc.collection.children.link(col)
H = city.H


def link(o):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    return o


def mat_em(name, rgb, strength):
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


# ---------- espace: fond noir + etoiles + soleil
w = bpy.data.worlds.new("Espace")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.006, 0.02, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
rnd = random.Random(7)
star_mat = mat_em("etoile", (1, 1, 0.95), 9.0)
for i in range(420):
    v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * rnd.uniform(260, 420)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rnd.uniform(0.25, 0.7), location=v)
    o = bpy.context.object
    o.data.materials.append(star_mat)
    link(o)
bpy.ops.object.light_add(type='SUN', location=(0, 0, 0))
sun = bpy.context.active_object
sun.data.energy, sun.data.color = 4.2, (1.0, 0.95, 0.85)
sun.rotation_euler = (math.radians(70), 0, math.radians(-120))

# ---------- Terre: ocean + pays en relief sur la sphere
R = 10.0
EARTH = (0.0, 0.0, 0.0)
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=R, location=EARTH)
ocean = link(bpy.context.object)
ocean.data.materials.append(bk.mat("ocean", H("#1B5FB0"), 0.12))
bpy.ops.object.shade_smooth()
earth_root = bpy.data.objects.new("Terre", None)
col.objects.link(earth_root)
earth_root.rotation_euler = (math.radians(0), math.radians(23), 0)   # axe incline
ocean.parent = earth_root


def sph(lon, lat, r):
    lam, phi = math.radians(lon), math.radians(lat)
    return (r * math.cos(phi) * math.cos(lam), r * math.cos(phi) * math.sin(lam), r * math.sin(phi))


def densify(ring, maxd=2.5):
    out = []
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        d = max(abs(x1 - x0), abs(y1 - y0))
        n = max(1, int(d / maxd))
        for k in range(n):
            out.append((x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n))
    return out


def subdiv(tri, maxd=3.0):
    stack, res = [tri], []
    while stack:
        a, b, c = stack.pop()
        e = max(math.hypot(a[0] - b[0], a[1] - b[1]), math.hypot(b[0] - c[0], b[1] - c[1]), math.hypot(c[0] - a[0], c[1] - a[1]))
        if e <= maxd:
            res.append((a, b, c))
            continue
        ab, bc, ca = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2), ((c[0] + a[0]) / 2, (c[1] + a[1]) / 2)
        stack += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
    return res


PAL = [H("#7DBA4D"), H("#E2B04A"), H("#D9772B"), H("#B8C95A"), H("#5FAF8F"), H("#C98B5A"), H("#9AC94F"), H("#E8C86A")]
geo = json.load(open(args.geo, encoding="utf-8"))
n_pays, n_poly = 0, 0
for f in geo["features"]:
    nm = f["properties"]["NAME"]
    if nm == "Antarctica":
        continue
    g = f["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    verts, faces = [], []
    for pl in polys:
        ext = [(p[0], p[1]) for p in pl[0]][:-1] if pl[0][0] == pl[0][-1] else [(p[0], p[1]) for p in pl[0]]
        if len(ext) < 3:
            continue
        ring = densify(ext)
        try:
            tris = geometry.tessellate_polygon([[Vector((x, y, 0)) for x, y in ring]])
        except Exception:
            continue
        h = 0.28 if nm == "France" else 0.2
        base = len(verts)
        verts += [sph(x, y, R + h) for x, y in ring] + [sph(x, y, R - 0.05) for x, y in ring]
        n = len(ring)
        # triangles du dessus: sous-divises pour epouser la courbure
        for t in tris:
            for a, b, c in subdiv((ring[t[0]], ring[t[1]], ring[t[2]])):
                i0 = len(verts)
                verts += [sph(*a, R + h), sph(*b, R + h), sph(*c, R + h)]
                faces.append((i0, i0 + 1, i0 + 2))
        faces += [(base + i, base + (i + 1) % n, base + n + (i + 1) % n, base + n + i) for i in range(n)]
        n_poly += 1
    if not faces:
        continue
    me = bpy.data.meshes.new(nm)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new("pays_" + nm.replace(" ", "_"), me)
    col.objects.link(o)
    o.parent = earth_root
    color = H("#9BD35F") if nm == "France" else PAL[sum(map(ord, nm)) % len(PAL)]
    me.materials.append(bk.mat("pays_" + str(n_pays), color, 0.75))
    n_pays += 1
print(f"[globe] {n_pays} pays, {n_poly} polygones")
# rotation du globe
earth_root.rotation_mode = 'XYZ'
for t, a in ((0.0, 0), (args.seconds, 360 * 0.55)):
    earth_root.rotation_euler = (0, math.radians(23), math.radians(a))
    earth_root.keyframe_insert("rotation_euler", frame=fr(t))
for fc in earth_root.animation_data.action.fcurves if hasattr(earth_root.animation_data.action, "fcurves") else []:
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'

# ---------- atmosphere (halo bleu)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=R * 1.04, location=EARTH)
atm = link(bpy.context.object)
am = bpy.data.materials.new("atmo")
am.use_nodes = True
nt = am.node_tree
nt.nodes.clear()
tr = nt.nodes.new("ShaderNodeBsdfTransparent")
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (0.35, 0.65, 1.0, 1)
em.inputs["Strength"].default_value = 1.6
fres = nt.nodes.new("ShaderNodeFresnel")
fres.inputs["IOR"].default_value = 1.8
mix = nt.nodes.new("ShaderNodeMixShader")
out = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(fres.outputs["Fac"], mix.inputs["Fac"])
nt.links.new(tr.outputs[0], mix.inputs[1])
nt.links.new(em.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], out.inputs[0])
atm.data.materials.append(am)

# ---------- Mars au loin
MARS = Vector((95.0, 150.0, 28.0))
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=5.2, location=MARS)
mars = link(bpy.context.object)
mm = bpy.data.materials.new("mars")
mm.use_nodes = True
nt = mm.node_tree
bsdf = nt.nodes["Principled BSDF"]
noise = nt.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 6.0
noise.inputs["Detail"].default_value = 8.0
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (0.30, 0.09, 0.04, 1)
ramp.color_ramp.elements[1].color = (0.85, 0.38, 0.17, 1)
nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.9
mars.data.materials.append(mm)
bpy.ops.object.shade_smooth()
# anneau rouge d'alerte autour de Mars
bpy.ops.mesh.primitive_torus_add(major_radius=7.4, minor_radius=0.08, location=MARS, rotation=(math.radians(70), 0, math.radians(20)))
ring = link(bpy.context.object)
ring.data.materials.append(mat_em("alerte", (1.0, 0.1, 0.05), 6.0))

# ---------- flotte d'extraterrestres: soucoupes + vaisseau-mere
def saucer(pos, s, name):
    parts = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.0 * s, depth=0.16 * s, location=pos)
    d = link(bpy.context.object); d.data.materials.append(bk.mat("soucoupe_" + name, H("#8A93A6"), 0.3)); parts.append(d)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=0.48 * s, location=(pos[0], pos[1], pos[2] + 0.1 * s))
    dm = link(bpy.context.object); dm.scale.z = 0.8; dm.data.materials.append(mat_em("dome_" + name, (0.2, 1.0, 0.35), 3.0)); parts.append(dm)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.92 * s, minor_radius=0.05 * s, location=(pos[0], pos[1], pos[2] - 0.02 * s))
    lt = link(bpy.context.object); lt.data.materials.append(mat_em("feux_" + name, (1.0, 0.85, 0.2), 5.0)); parts.append(lt)
    root = bpy.data.objects.new("vaisseau_" + name, None)
    col.objects.link(root)
    root.location = pos
    for p in parts:
        p.parent = root
        p.location = p.location - Vector(pos)
    return root


mother = saucer(tuple(MARS + Vector((-14, -14, 4))), 4.2, "mere")
ships = []
for i in range(16):
    ang = i / 16 * math.tau
    p = MARS + Vector((-14 + 9 * math.cos(ang) - 4, -14 + 9 * math.sin(ang) - 6, 4 + 2.5 * math.sin(ang * 2)))
    ships.append(saucer(tuple(p), 1.3, str(i)))
# la flotte se met en route vers la Terre (par vagues)
target = Vector((0, 0, 0))
for i, sh in enumerate([mother] + ships):
    p0 = sh.location.copy()
    direction = (target - p0).normalized()
    t0 = 12.0 + 0.35 * i
    sh.keyframe_insert("location", frame=fr(t0))
    sh.location = p0 + direction * (0.55 * (p0 - target).length)
    sh.keyframe_insert("location", frame=fr(t0 + 12.0))
    sh.location = p0
    sh.rotation_euler = (0, 0, 0)
    sh.keyframe_insert("rotation_euler", frame=fr(t0))
    sh.rotation_euler = (0, 0, math.radians(360))
    sh.keyframe_insert("rotation_euler", frame=fr(t0 + 12.0))

# ---------- chef extraterrestre (figurine en blocs, peau verte, antennes) sur un rocher devant Mars
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=2.2, location=tuple(MARS + Vector((-40, -42, -2))))
rock = link(bpy.context.object)
rock.data.materials.append(bk.mat("rocher", H("#5A3A2E"), 0.95))
rock.scale = (1.6, 1.6, 0.5)
aliens = []
for i, (dx, dy) in enumerate(((0, 0), (-1.6, 0.9), (1.7, 0.7), (-0.6, 2.0), (0.9, 2.1))):
    a, _ = bk.make_character(f"alien{i}", col, shirt=H("#4B2A7A"), pants=H("#1E1B3A"), hair="cap", hair_color=H("#1E1B3A"), skin=(0.30, 0.82, 0.28), hat="antenna", hat_color=H("#7CFF8A"),
                             accessory="vest", face="angry", faces=["angry", "laugh", "surprise"], seed=40 + i)
    a.location = (rock.location.x + dx, rock.location.y + dy, rock.location.z + 0.6)
    a.rotation_euler.z = math.radians(180 + 20 * dx)
    a.scale = (1.5, 1.5, 1.5)
    bk.reset_pose(a, 1)
    bk.cheer(a, 1, N, base_z=a.location.z)
    aliens.append(a)


# ---------- maisons qui apparaissent petit a petit: ecologistes (bois, toit vert, eolienne) vs capitalistes (tours grises et or)
FAC = json.load(open(os.path.join(ROOT, "monde", "globe", "factions.json"), encoding="utf-8"))
ECO_W, ECO_R, CAP_B, CAP_G = H("#B98A55"), H("#2F9E44"), H("#7C8696"), H("#FFC21A")
def box(name, loc, size, color, parent, rough=0.6):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name, o.scale = name, size
    o.data.materials.append(bk.mat(name + str(len(bpy.data.materials)), color, rough))
    link(o)
    o.parent = parent
    return o
events = [{"t": 0.0, "type": "hud_sub", "text": "LE MONDE SE DIVISE"}]
n_eco = n_capi = 0
house_pts = []
for i, m_ in enumerate(FAC["maisons"]):
    t = 3.0 + 0.4 * i
    nrm = Vector(sph(m_["lon"], m_["lat"], 1.0)).normalized()
    root_ = bpy.data.objects.new(f"maison{i}", None)
    col.objects.link(root_)
    root_.parent = earth_root
    root_.location = nrm * (R + 0.2)
    root_.rotation_mode = 'QUATERNION'
    root_.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(nrm)
    if m_["camp"] == "eco":
        box("eco_mur", (0, 0, 0.3), (0.55, 0.55, 0.5), ECO_W, root_)
        box("eco_toit", (0, 0, 0.66), (0.66, 0.66, 0.12), ECO_R, root_)
        box("eco_mat", (0.42, 0, 0.8), (0.05, 0.05, 1.2), H("#F4F4F2"), root_)
        for k_ in range(3):
            b_ = box("eco_pale", (0.42, 0.0, 1.4), (0.04, 0.5, 0.08), H("#F4F4F2"), root_)
            b_.rotation_euler = (math.radians(120 * k_), 0, 0)
        n_eco += 1
    else:
        box("capi_tour", (0, 0, 0.8), (0.5, 0.5, 1.6), CAP_B, root_)
        box("capi_or", (0, 0, 1.68), (0.56, 0.56, 0.14), CAP_G, root_, rough=0.25)
        box("capi_vitre", (0.0, -0.26, 0.9), (0.36, 0.02, 1.1), H("#4F9BE0"), root_, rough=0.1)
        n_capi += 1
    kids = [root_] + list(root_.children)
    for o_ in kids:
        sz = tuple(o_.scale)
        o_.scale = (0.0001,) * 3
        o_.keyframe_insert("scale", frame=1)
        o_.keyframe_insert("scale", frame=fr(t) - 1)
        o_.scale = (1, 1, 1) if o_ is root_ else sz
        o_.keyframe_insert("scale", frame=fr(t) + 6)
    house_pts.append((m_["lon"], m_["lat"], m_["camp"]))
    events += [{"t": round(t, 2), "type": "sfx", "name": "pop", "gain": 0.5},
               {"t": round(t, 2), "type": "hud_sub", "text": f"ÉCOLOGISTES {n_eco} · CAPITALISTES {n_capi}"}]
events.append({"t": round(3.0 + 0.4 * len(FAC["maisons"]) + 0.3, 2), "type": "badge", "text": f"{n_eco} ÉCOLOGISTES · {n_capi} CAPITALISTES", "color": "yellow"})
# les pays prennent la couleur du camp majoritaire (vert / or) quand les maisons sont posees
def in_ring(px, py, ring):
    ins = False
    j = len(ring) - 1
    for i_ in range(len(ring)):
        xi, yi = ring[i_]; xj, yj = ring[j]
        if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi:
            ins = not ins
        j = i_
    return ins
t_tint = 3.0 + 0.4 * len(FAC["maisons"]) + 1.0
for f in geo["features"]:
    nm = f["properties"]["NAME"]
    g = f["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    votes = {"eco": 0, "capi": 0}
    for lon, lat, camp in house_pts:
        if any(in_ring(lon, lat, [(p[0], p[1]) for p in pl[0]]) for pl in polys):
            votes[camp] += 1
    if votes["eco"] == votes["capi"]:
        continue
    camp = "eco" if votes["eco"] > votes["capi"] else "capi"
    ob = bpy.data.objects.get("pays_" + nm.replace(" ", "_"))
    if not ob or not ob.data.materials:
        continue
    bs = ob.data.materials[0].node_tree.nodes["Principled BSDF"]
    sock = bs.inputs["Base Color"]
    sock.keyframe_insert("default_value", frame=fr(t_tint) - 1)
    sock.default_value = (*(H("#3FBF55") if camp == "eco" else H("#F2B316")), 1)
    sock.keyframe_insert("default_value", frame=fr(t_tint) + 18)
os.makedirs(args.out, exist_ok=True)
json.dump({"fps": FPS, "content_duration": args.seconds, "events": sorted(events, key=lambda e: e["t"])}, open(os.path.join(os.path.abspath(args.out), "events.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# ---------- camera (plans cle) : globe -> pays -> Mars -> flotte -> face a face
cam_d = bpy.data.cameras.new("Cam")
cam_d.lens = 30
cam_d.clip_end = 2000
cam = bpy.data.objects.new("Cam", cam_d)
col.objects.link(cam)
tgt = bpy.data.objects.new("Cible", None)
col.objects.link(tgt)
tc = cam.constraints.new('TRACK_TO')
tc.target, tc.track_axis, tc.up_axis = tgt, 'TRACK_NEGATIVE_Z', 'UP_Y'
sc.camera = cam
KEYS = [  # t, camera, cible, focale
    (0.0, (0, -34, 4), (0, 0, 0), 32),
    (5.0, (0, -26, 4), (0, 0, 0), 32),
    (7.0, (6, -18, 4), (3.5, 0, 6.5), 38),             # zoom sur l'Europe/France
    (10.0, (10, -22, 5), (2, 0, 4), 34),
    (12.0, tuple(MARS + Vector((-30, -52, 8))), tuple(MARS + Vector((-12, -8, 2))), 28),   # Mars et la flotte
    (17.0, tuple(MARS + Vector((-28, -40, 4))), tuple(MARS + Vector((-14, -10, 3))), 30),
    (20.0, (rock.location.x + 2.5, rock.location.y - 7.0, rock.location.z + 3.0), tuple(rock.location + Vector((0.2, 1.0, 2.6))), 40),  # le chef alien
    (24.0, (rock.location.x + 4.0, rock.location.y - 9.0, rock.location.z + 5.0), tuple(rock.location + Vector((0, 0, 2.5))), 36),
    (27.0, (-6, -46, 12), (4, 10, 6), 26),             # face a face Terre / flotte
    (30.0, (-6, -44, 10), (3, 8, 5), 26),
]
for t, c, g, lens in KEYS:
    cam.location, tgt.location, cam_d.lens = c, g, lens
    for o in (cam, tgt):
        o.keyframe_insert("location", frame=fr(t))
    cam_d.keyframe_insert("lens", frame=fr(t))

# ---------- rendu
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = args.samples
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = args.res
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Khronos PBR Neutral'
sc.view_settings.exposure = -0.1
if args.blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.blend))
os.makedirs(args.out, exist_ok=True)
if args.frames is not None and len(args.frames):
    for f in args.frames:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(os.path.abspath(args.out), f"g_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = os.path.join(os.path.abspath(args.out), "g_")
    bpy.ops.render.render(animation=True)
