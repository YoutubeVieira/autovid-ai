"""Eclairage cinema pour les scenes (apres city.build_world): heure doree a contre-jour ou nuit avec lampadaires, ciel sature, ombres longues.
    look.relight(scene, "golden" | "night" | "day")"""
import math

import bpy


def _sun():
    return bpy.data.objects["Sun"]


def relight(scene, mood="golden"):
    world = scene.world
    sky = next(n for n in world.node_tree.nodes if n.type == 'TEX_SKY')
    bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
    sun = _sun()
    if mood == "golden":                     # soleil bas, lumiere chaude de 3/4 arriere: ombres longues, halo orange, ciel bleu-rose
        sky.sun_elevation = math.radians(9)
        sky.sun_rotation = math.radians(150)
        sky.sun_size = math.radians(1.2)
        bg.inputs["Strength"].default_value = 0.55
        sun.data.energy = 7.5
        sun.data.color = (1.0, 0.62, 0.32)
        sun.rotation_euler = (math.radians(76), 0, math.radians(-150))     # vient de derriere-gauche, rase le sol
        _fill(scene, (0.55, 0.7, 1.0), 260, (-2.5, 2.0, 3.0))
    elif mood == "night":                    # nuit bleue, lune froide, lampadaires orange
        sky.sun_elevation = math.radians(-9)
        bg.inputs["Strength"].default_value = 0.22
        sun.data.energy = 1.6
        sun.data.color = (0.45, 0.58, 1.0)
        sun.rotation_euler = (math.radians(60), 0, math.radians(-140))
        for i, y in enumerate(range(6, 44, 6)):
            for sx in (-1, 1):
                bpy.ops.object.light_add(type='POINT', location=(sx * 3.3, y, 3.1))
                L = bpy.context.active_object
                L.data.energy = 350
                L.data.color = (1.0, 0.62, 0.28)
                L.data.shadow_soft_size = 0.35
        _fill(scene, (0.5, 0.6, 1.0), 120, (0, 3.0, 2.5))
    elif mood == "dusk":                     # crepuscule: ciel orange-bleu, soleil rasant, lampadaires allumes (le plus proche des references)
        sky.sun_elevation = math.radians(2.5)
        sky.sun_rotation = math.radians(150)
        sky.sun_size = math.radians(1.5)
        bg.inputs["Strength"].default_value = 0.45
        sun.data.energy = 4.5
        sun.data.color = (1.0, 0.5, 0.25)
        sun.rotation_euler = (math.radians(80), 0, math.radians(-150))
        for y in range(6, 44, 5):
            for sx in (-1, 1):
                bpy.ops.object.light_add(type='POINT', location=(sx * 3.3, y, 3.1))
                L = bpy.context.active_object
                L.data.energy = 520
                L.data.color = (1.0, 0.66, 0.32)
                L.data.shadow_soft_size = 0.35
        _fill(scene, (0.55, 0.65, 1.0), 220, (-2.5, 2.0, 3.0))
    else:
        return
    scene.view_settings.exposure = {"golden": -0.2, "dusk": -0.15, "night": -0.1}[mood]


def _fill(scene, color, energy, loc):
    bpy.ops.object.light_add(type='AREA', location=loc)
    a = bpy.context.active_object
    a.data.energy, a.data.color, a.data.size = energy, color, 6.0
    a.rotation_euler = (math.radians(75), 0, math.radians(15))
