"""Animaux en blocs (vache, poule, chien, chat) avec animations simples (brouter, courir, aboyer, dormir). Parent = empties pivots."""
import math

import bpy

import blocky as bk


def H(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def part(col, parent, name, loc, size, color, rough=0.7):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object
    o.name, o.scale = name, size
    o.data.materials.append(bk.mat(name + str(len(bpy.data.materials)), color, rough))
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    o.parent = parent
    o.location = loc
    return o


def pivot(col, parent, name, loc):
    e = bpy.data.objects.new(name, None)
    col.objects.link(e)
    e.parent = parent
    e.location = loc
    return e


def kf(o, f, rot=None, loc=None, scale=None):
    if rot is not None:
        o.rotation_euler = tuple(math.radians(v) for v in rot)
        o.keyframe_insert("rotation_euler", frame=f)
    if loc is not None:
        o.location = loc
        o.keyframe_insert("location", frame=f)
    if scale is not None:
        o.scale = scale
        o.keyframe_insert("scale", frame=f)


def cow(col, name, pos, yaw=0.0, s=1.0):
    r = pivot(col, None, name, pos)
    r.rotation_euler.z = math.radians(yaw)
    r.scale = (s, s, s)
    W, K, P = H("#F4F4F2"), H("#222222"), H("#F2A7B0")
    part(col, r, name + "_corps", (0, 0, 0.75), (1.1, 0.55, 0.55), W)
    part(col, r, name + "_tache1", (0.1, 0, 1.03), (0.4, 0.45, 0.05), K)
    part(col, r, name + "_tache2", (-0.3, 0.2, 0.75), (0.25, 0.1, 0.3), K)
    hp = pivot(col, r, name + "_tete", (0.6, 0, 1.0))
    part(col, hp, name + "_crane", (0.2, 0, 0), (0.4, 0.38, 0.38), W)
    part(col, hp, name + "_museau", (0.45, 0, -0.08), (0.18, 0.3, 0.2), P)
    part(col, hp, name + "_corne1", (0.15, 0.15, 0.25), (0.06, 0.06, 0.16), H("#E8D9A0"))
    part(col, hp, name + "_corne2", (0.15, -0.15, 0.25), (0.06, 0.06, 0.16), H("#E8D9A0"))
    part(col, hp, name + "_oeil1", (0.36, 0.12, 0.08), (0.04, 0.04, 0.06), K)
    part(col, hp, name + "_oeil2", (0.36, -0.12, 0.08), (0.04, 0.04, 0.06), K)
    for i, (x, y) in enumerate(((0.4, 0.2), (0.4, -0.2), (-0.4, 0.2), (-0.4, -0.2))):
        part(col, r, f"{name}_patte{i}", (x, y, 0.28), (0.14, 0.14, 0.56), W)
    tp = pivot(col, r, name + "_queue", (-0.58, 0, 0.9))
    part(col, tp, name + "_queue_b", (0, 0, -0.2), (0.06, 0.06, 0.45), K)
    r["tete"], r["queue"] = hp.name, tp.name
    return r


def hen(col, name, pos, yaw=0.0, s=1.0):
    r = pivot(col, None, name, pos)
    r.rotation_euler.z = math.radians(yaw)
    r.scale = (s, s, s)
    W, O, RD = H("#F7F0E6"), H("#F2A413"), H("#D62828")
    part(col, r, name + "_corps", (0, 0, 0.32), (0.34, 0.26, 0.28), W)
    hp = pivot(col, r, name + "_tete", (0.2, 0, 0.5))
    part(col, hp, name + "_t", (0.05, 0, 0.05), (0.16, 0.14, 0.16), W)
    part(col, hp, name + "_bec", (0.17, 0, 0.03), (0.08, 0.06, 0.04), O)
    part(col, hp, name + "_crete", (0.05, 0, 0.17), (0.07, 0.04, 0.07), RD)
    part(col, hp, name + "_oeil", (0.12, 0.07, 0.08), (0.025, 0.025, 0.03), H("#111111"))
    wl = pivot(col, r, name + "_aileG", (0, 0.15, 0.4))
    part(col, wl, name + "_ag", (-0.02, 0.04, -0.05), (0.2, 0.04, 0.16), W)
    wr = pivot(col, r, name + "_aileD", (0, -0.15, 0.4))
    part(col, wr, name + "_ad", (-0.02, -0.04, -0.05), (0.2, 0.04, 0.16), W)
    part(col, r, name + "_queue", (-0.22, 0, 0.45), (0.1, 0.06, 0.2), O)
    for i, y in enumerate((0.06, -0.06)):
        part(col, r, f"{name}_patte{i}", (0.0, y, 0.09), (0.03, 0.03, 0.18), O)
    r["tete"], r["aileG"], r["aileD"] = hp.name, wl.name, wr.name
    return r


def dog(col, name, pos, yaw=0.0, s=1.0):
    r = pivot(col, None, name, pos)
    r.rotation_euler.z = math.radians(yaw)
    r.scale = (s, s, s)
    B, D, K = H("#B5773A"), H("#7A4A22"), H("#111111")
    part(col, r, name + "_corps", (0, 0, 0.42), (0.7, 0.34, 0.34), B)
    hp = pivot(col, r, name + "_tete", (0.4, 0, 0.62))
    part(col, hp, name + "_t", (0.1, 0, 0), (0.3, 0.28, 0.28), B)
    part(col, hp, name + "_museau", (0.3, 0, -0.05), (0.18, 0.18, 0.14), H("#E8C9A0"))
    part(col, hp, name + "_nez", (0.4, 0, -0.01), (0.05, 0.07, 0.05), K)
    part(col, hp, name + "_oreille1", (0.05, 0.16, 0.0), (0.08, 0.06, 0.2), D)
    part(col, hp, name + "_oreille2", (0.05, -0.16, 0.0), (0.08, 0.06, 0.2), D)
    part(col, hp, name + "_oeil1", (0.22, 0.09, 0.07), (0.04, 0.04, 0.05), K)
    part(col, hp, name + "_oeil2", (0.22, -0.09, 0.07), (0.04, 0.04, 0.05), K)
    for i, (x, y) in enumerate(((0.25, 0.12), (0.25, -0.12), (-0.25, 0.12), (-0.25, -0.12))):
        part(col, r, f"{name}_patte{i}", (x, y, 0.15), (0.1, 0.1, 0.3), B)
    tp = pivot(col, r, name + "_queue", (-0.38, 0, 0.55))
    part(col, tp, name + "_qb", (-0.12, 0, 0.1), (0.3, 0.07, 0.07), D)
    r["tete"], r["queue"] = hp.name, tp.name
    return r


def cat(col, name, pos, yaw=0.0, s=1.0, color="#8D8D95"):
    r = pivot(col, None, name, pos)
    r.rotation_euler.z = math.radians(yaw)
    r.scale = (s, s, s)
    G, W, K = H(color), H("#F4F4F2"), H("#111111")
    part(col, r, name + "_corps", (0, 0, 0.28), (0.5, 0.26, 0.26), G)
    hp = pivot(col, r, name + "_tete", (0.3, 0, 0.42))
    part(col, hp, name + "_t", (0.05, 0, 0), (0.22, 0.24, 0.2), G)
    part(col, hp, name + "_oreille1", (0.05, 0.09, 0.15), (0.07, 0.05, 0.1), G)
    part(col, hp, name + "_oreille2", (0.05, -0.09, 0.15), (0.07, 0.05, 0.1), G)
    part(col, hp, name + "_museau", (0.17, 0, -0.04), (0.06, 0.1, 0.07), W)
    part(col, hp, name + "_oeil1", (0.15, 0.07, 0.04), (0.03, 0.04, 0.04), K)
    part(col, hp, name + "_oeil2", (0.15, -0.07, 0.04), (0.03, 0.04, 0.04), K)
    for i, (x, y) in enumerate(((0.18, 0.09), (0.18, -0.09), (-0.18, 0.09), (-0.18, -0.09))):
        part(col, r, f"{name}_patte{i}", (x, y, 0.1), (0.07, 0.07, 0.2), G)
    tp = pivot(col, r, name + "_queue", (-0.26, 0, 0.35))
    part(col, tp, name + "_qb", (-0.15, 0, 0.1), (0.34, 0.05, 0.05), G)
    r["tete"], r["queue"] = hp.name, tp.name
    return r


# ---------- animations (frames)
def graze(a, f0, f1, period=48):
    h = bpy.data.objects[a["tete"]]
    for f in range(f0, f1, period):
        kf(h, f, rot=(0, 55, 0))
        kf(h, f + period // 2, rot=(0, 5, 0))
    kf(h, f1, rot=(0, 5, 0))


def alert_up(a, f):
    h = bpy.data.objects[a["tete"]]
    kf(h, f, rot=(0, -20, 0))
    t = bpy.data.objects[a["queue"]]
    kf(t, f, rot=(0, -40, 0))


def wag(a, f0, f1, period=8, amp=35):
    t = bpy.data.objects[a["queue"]]
    for i, f in enumerate(range(f0, f1, period)):
        kf(t, f, rot=(0, 0, amp if i % 2 else -amp))


def hen_run(a, f0, f1, pts):
    """pts: liste de positions (x,y,z) parcourues en zigzag; bat des ailes et rebondit."""
    n = len(pts) - 1
    for i, p in enumerate(pts):
        f = f0 + (f1 - f0) * i // max(1, n)
        kf(a, f, loc=p)
    for f in range(f0, f1, 4):
        up = ((f - f0) // 4) % 2
        for k in ("aileG", "aileD"):
            kf(bpy.data.objects[a[k]], f, rot=((-60 if up else 20) * (1 if k == "aileG" else -1), 0, 0))
        h = bpy.data.objects[a["tete"]]
        kf(h, f, rot=(0, -10 if up else 10, 0))


def bark(a, f0, f1, period=10):
    h = bpy.data.objects[a["tete"]]
    for i, f in enumerate(range(f0, f1, period)):
        kf(h, f, rot=(0, -25 if i % 2 == 0 else 5, 0))
    wag(a, f0, f1, 6, 25)


def sleep(a, f0, f1):
    h = bpy.data.objects[a["tete"]]
    kf(h, f0, rot=(0, 40, 0))
    kf(a, f0, scale=(a.scale[0], a.scale[1], a.scale[2] * 0.7))
    t = bpy.data.objects[a["queue"]]
    for i, f in enumerate(range(f0, f1, 40)):
        kf(t, f, rot=(0, 0, 12 if i % 2 else -12))


def mouse(col, name, pos, yaw=0.0, s=1.0):
    r = pivot(col, None, name, pos)
    r.rotation_euler.z = math.radians(yaw)
    r.scale = (s, s, s)
    G, P, K = H("#A8A8B0"), H("#F2A7B0"), H("#111111")
    part(col, r, name + "_corps", (0, 0, 0.18), (0.32, 0.2, 0.2), G)
    hp = pivot(col, r, name + "_tete", (0.2, 0, 0.24))
    part(col, hp, name + "_t", (0.04, 0, 0), (0.16, 0.16, 0.15), G)
    part(col, hp, name + "_nez", (0.14, 0, 0.0), (0.04, 0.05, 0.04), P)
    part(col, hp, name + "_oreille1", (-0.01, 0.1, 0.1), (0.1, 0.03, 0.1), P)
    part(col, hp, name + "_oreille2", (-0.01, -0.1, 0.1), (0.1, 0.03, 0.1), P)
    part(col, hp, name + "_oeil1", (0.11, 0.05, 0.04), (0.025, 0.025, 0.03), K)
    part(col, hp, name + "_oeil2", (0.11, -0.05, 0.04), (0.025, 0.025, 0.03), K)
    for i, (x, y) in enumerate(((0.1, 0.07), (0.1, -0.07), (-0.1, 0.07), (-0.1, -0.07))):
        part(col, r, f"{name}_patte{i}", (x, y, 0.05), (0.05, 0.05, 0.1), G)
    tp = pivot(col, r, name + "_queue", (-0.18, 0, 0.2))
    part(col, tp, name + "_qb", (-0.15, 0, 0), (0.32, 0.025, 0.025), P)
    r["tete"], r["queue"] = hp.name, tp.name
    return r


def hop(o, f0, f1, period=12, amp=0.3, sway=12):
    """Danse d'un animal / figurine: rebonds et balancement, calés sur la période (images)."""
    z0, ry = o.location.z, o.rotation_euler.z
    for i, f in enumerate(range(f0, f1, period)):
        o.location.z = z0 + (amp if i % 2 == 0 else 0.0)
        o.keyframe_insert("location", index=2, frame=f)
        o.rotation_euler.z = ry + math.radians(sway if i % 2 == 0 else -sway)
        o.keyframe_insert("rotation_euler", index=2, frame=f)
