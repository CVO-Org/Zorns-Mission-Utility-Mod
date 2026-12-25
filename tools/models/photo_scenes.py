"""
Renders the pictures of photo.py and idcard.py: simple own scenes seen through a long lens. They only have to look right on a few centimetres.
Called by scenes() in photo.py:  blender -b --factory-startup --python tools/models/photo_scenes.py -- <folder> <scene>...
Saves <folder>/scene_<scene>.png, square.
"""

import math
import random
import sys

import bpy
from mathutils import Vector

folder, *wanted = sys.argv[sys.argv.index("--") + 1:]
MATS = {}


def mat(c, rough=0.8):
    if c not in MATS:
        m = bpy.data.materials.new("m")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
        b.inputs["Roughness"].default_value = rough
        MATS[c] = m
    return MATS[c]


def done(c, rot=(0, 0, 0), smooth=False, bevel=0.0):
    o = bpy.context.object
    o.rotation_euler = rot
    o.data.materials.append(mat(c))
    if bevel:
        m = o.modifiers.new("b", "BEVEL")
        m.width, m.segments = bevel, 3
    if smooth:
        bpy.ops.object.shade_smooth()
    return o


def box(at, size, c, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    bpy.context.object.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return done(c, rot, bevel=bevel)


def tube(at, r, h, c, rot=(0, 0, 0), top=None):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if top is None else top, depth=h, location=at, vertices=24)
    return done(c, rot, True)


def ball(at, size, c, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=at, segments=32, ring_count=20)
    bpy.context.object.scale = size
    return done(c, rot, True)


def ground(c, bumps=0.25):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=220, y_subdivisions=220, size=260, location=(0, 60, 0))
    o = done(c)
    t = bpy.data.textures.new("t", "CLOUDS")
    t.noise_scale = 3
    m = o.modifiers.new("d", "DISPLACE")
    m.texture, m.strength = t, bumps


def tree(rnd, x, y, h):
    tube((x, y, h * .25), h * .03, h * .5, .05)
    for _ in range(16):
        a, r = rnd.random() * 6.3, rnd.random() * h * .22
        s = h * rnd.uniform(.08, .17)
        ball((x + math.cos(a) * r, y + math.sin(a) * r, h * rnd.uniform(.40, .95)), (s, s, s * .8), (.05, .075, .03))


def person(x, y, c, turn=0.0, h=1.78):
    k = h / 1.78
    for s in (-1, 1):
        dx, dy = s * .10 * math.cos(turn), s * .10 * math.sin(turn)
        tube((x + dx, y + dy, .43 * k), .075, .86 * k, .05, top=.095)
        tube((x + dx * 2.5, y + dy * 2.5, 1.14 * k), .045, .62 * k, c, (0, s * .10, turn), top=.060)
    ball((x, y, 1.17 * k), (.21, .14, .36 * k), c, (0, 0, turn))
    tube((x, y, 1.50 * k), .055, .12, (.35, .24, .18))
    ball((x, y, 1.65 * k), (.085, .10, .125), (.35, .24, .18), (0, 0, turn))
    ball((x, y, 1.70 * k), (.095, .11, .10), .04, (0, 0, turn))


def wheels(x, ys, w, r, turn=0):
    for y in ys:
        for s in (-1, 1):
            tube((x + s * w, y, r), r, .28, .03, (0, math.pi / 2, 0))
            tube((x + s * (w + .02), y, r), r * .5, .28, .25, (0, math.pi / 2, 0))


def truck(x, y, c):
    """Points to -y."""
    box((x, y, .85), (2.0, 6.6, .22), .04)
    box((x, y - 2.35, 1.75), (2.25, 1.7, 1.65), c, bevel=.12)
    box((x, y - 3.45, 1.35), (1.9, .75, .85), c, bevel=.10)
    box((x, y - 3.18, 2.12), (1.85, .1, .62), .02)
    for s in (-1, 1):
        box((x + s * 1.12, y - 2.4, 2.12), (.05, .85, .58), .02)
        tube((x + s * .72, y - 3.84, 1.35), .14, .06, .8, (math.pi / 2, 0, 0))
    box((x, y - 3.92, .82), (2.3, .16, .24), .08)
    box((x, y + 1.05, 1.25), (2.4, 4.6, .6), c)
    tube((x, y + 1.05, 1.62), 1.2, 4.5, (.13, .13, .09), (math.pi / 2, 0, 0)).scale = (1, 1.05, 1)
    wheels(x, (y - 2.7, y + 1.1, y + 2.35), 1.0, .52)


def car(x, y, c, turn):
    parts = [box((0, 0, .62), (1.7, 4.3, .55), c, bevel=.12), box((0, .25, 1.10), (1.45, 2.3, .50), .03, bevel=.12),
             box((0, .25, 1.37), (1.42, 1.95, .10), c, bevel=.045)]
    parts += [box((s * .70, wy, 1.12), (.09, .10, .52), c) for s in (-1, 1) for wy in (-.75, .25, 1.25)]
    for wy in (-1.35, 1.35):
        for s in (-1, 1):
            parts.append(tube((s * .78, wy, .32), .32, .2, .03, (0, math.pi / 2, 0)))
    bpy.ops.object.empty_add(location=(0, 0, 0))
    e = bpy.context.object
    for p in parts:
        p.parent = e
    e.location, e.rotation_euler = (x, y, 0), (0, 0, turn)


def camera(at, to, lens, stop=None, focus=None):
    bpy.ops.object.camera_add(location=at)
    cam = bpy.context.object
    cam.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    if stop:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = focus or (Vector(to) - Vector(at)).length
        cam.data.dof.aperture_fstop = stop
    bpy.context.scene.camera = cam


def light(sun, sky, turn, high=.9):
    bpy.ops.object.light_add(type="SUN", rotation=(high, 0, turn))
    bpy.context.object.data.energy, bpy.context.object.data.angle = sun, .03
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .80, .88, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = sky
    bpy.context.scene.world = w


def vehicle():
    rnd = random.Random(1)
    ground((.20, .18, .11))
    box((0, 40, .10), (5.0, 200, .12), (.32, .29, .23))
    truck(.3, 0, (.10, .12, .07))
    truck(.1, 17, (.10, .12, .07))
    person(-2.4, -2.2, (.12, .13, .09), .4)
    person(-3.0, -1.2, (.25, .23, .2), -.5, 1.7)
    for _ in range(34):
        s = rnd.choice((-1, 1))
        tree(rnd, s * rnd.uniform(7, 30), rnd.uniform(8, 80), rnd.uniform(5, 10))
    camera((-17, -46, 9), (-.4, 1, 1.4), 150)
    light(3.5, .7, -.7)


def building():
    rnd = random.Random(2)
    ground((.26, .23, .15))
    box((0, 12, 2.6), (22, 11, 5.2), (.42, .40, .35))
    for s in (-1, 1):                                                   # roof
        box((0, 12 + s * 2.9, 6.0), (22.8, 6.4, .2), (.16, .10, .08), (-s * .30, 0, 0))
    for k in range(5):
        box((-8.6 + k * 4.3, 6.47, 3.5), (1.5, .1, .9), .03)
    box((1.8, 6.45, 1.7), (3.6, .12, 3.4), (.12, .16, .18))
    box((-7, 6.45, 1.1), (1.1, .12, 2.2), .06)
    truck(3.0, 0.5, (.10, .12, .07))
    for x, y in ((-14, 1), ):                                           # watchtower
        for sx in (-1, 1):
            for sy in (-1, 1):
                box((x + sx * 1.1, y + sy * 1.1, 3), (.16, .16, 6), .08)
        box((x, y, 6), (3, 3, .2), .10)
        box((x, y, 6.6), (3, 3, 1.0), (.16, .13, .08))
        box((x, y, 8.7), (3.4, 3.4, .15), .08)
        for sx in (-1, 1):
            for sy in (-1, 1):
                box((x + sx * 1.35, y + sy * 1.35, 7.8), (.1, .1, 1.8), .08)
    tube((14.5, 11, 4.2), 1.9, 3.4, .30)
    for a in range(4):
        tube((14.5 + 1.4 * math.cos(a * 1.57 + .8), 11 + 1.4 * math.sin(a * 1.57 + .8), 1.3), .1, 2.8, .10)
    for k in range(27):
        box((-26 + k * 2, -7, 1.1), (.10, .10, 2.2), .10)
    for z in (.5, 1.1, 1.7, 2.15):
        tube((0, -7, z), .018, 54, .12, (0, math.pi / 2, 0))
    person(-3.5, 1.5, (.12, .13, .09), .8)
    person(8.0, -1.0, (.12, .13, .09), -.3)
    for _ in range(40):
        tree(rnd, rnd.uniform(-45, 45), rnd.uniform(24, 70), rnd.uniform(6, 11))
    camera((-20, -58, 20), (-.5, 6, 2.6), 78)
    light(3.2, .8, .8)


def meeting():
    rnd = random.Random(3)
    ground((.22, .20, .16), .1)
    box((0, 9, 2.5), (40, .5, 5), (.36, .32, .27))
    for k in range(4):
        box((-9 + k * 5.4, 8.7, 2.2), (1.3, .1, 1.6), .03)
    car(2.3, 2.2, (.16, .17, .20), 1.25)
    person(-.95, .2, (.06, .06, .07), 1.2, 1.82)
    person(-.10, .35, (.28, .24, .17), -1.3, 1.72)
    box((-.50, .22, .98), (.36, .10, .26), .05, (0, 0, .2), .02)        # briefcase
    person(4.4, 4.0, (.10, .10, .10), .3)
    for _ in range(26):                                                 # leaves close to the lens
        a = rnd.uniform(0, 6.3)
        s = rnd.uniform(.010, .028)
        ball((-6 + .28 * math.cos(a) * rnd.uniform(.8, 1.1), -22 + rnd.uniform(-.3, .3), 3.4 + .28 * math.sin(a) * rnd.uniform(.85, 1.1)), (s, s * .3, s), .03, (0, rnd.random() * 3, 0))
    camera((-6.6, -24.2, 3.6), (.75, .6, 1.05), 185, .9)
    light(2.6, .9, .5)


def portrait(coat, hair, cap, skin, beard):
    box((0, 1.2, 1.5), (6, .1, 6), .55)
    ball((0, .02, .02), (.265, .13, .26), coat)
    box((0, .03, -.25), (.50, .22, .5), coat, bevel=.09)
    tube((0, .02, .245), .062, .16, skin, top=.056)
    for s in (-1, 1):                                                   # collar
        box((s * .055, -.075, .205), (.10, .03, .055), coat, (0, s * .55, s * .35), .012)
    ball((0, 0, .405), (.078, .092, .115), skin)
    ball((0, -.018, .335), (.056, .070, .050), hair if beard else skin)
    ball((0, .020, .447), (.086, .094, .094), hair)
    for s in (-1, 1):
        ball((s * .079, .012, .395), (.012, .020, .030), skin)
        ball((s * .029, -.082, .418), (.016, .010, .007), .02)
        box((s * .030, -.086, .438), (.036, .012, .007), hair, (0, s * -.08, s * .25), .003)
    ball((0, -.094, .388), (.012, .018, .026), skin)
    ball((0, -.088, .348), (.024, .010, .005), (.16, .07, .06))
    if cap:
        tube((0, .012, .492), .092, .055, coat, top=.108)
        ball((0, .012, .515), (.112, .115, .022), coat)
        box((0, -.095, .468), (.13, .07, .008), .02, (.35, 0, 0), .003)
    camera((0, -2.4, .40), (0, 0, .345), 170)
    light(1.6, .75, .45, .75)


PORTRAITS = {"portrait_a": ((.07, .085, .05), .03, True, (.42, .29, .21), False), "portrait_b": ((.07, .07, .08), .05, False, (.40, .27, .19), True),
             "portrait_c": ((.13, .11, .07), (.13, .10, .08), False, (.44, .31, .23), False)}

for name in wanted:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    portrait(*PORTRAITS[name]) if name in PORTRAITS else globals()[name]()
    s = bpy.context.scene
    s.render.engine, s.cycles.samples, s.cycles.use_denoising = "CYCLES", 48, True
    s.render.resolution_x = s.render.resolution_y = 512
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "PNG"
    s.render.filepath = f"{folder}/scene_{name}.png"
    bpy.ops.render.render(write_still=True)
