#!/usr/bin/env python3
"""
Builds the photo of intel_props: photo.p3d, its part of model.cfg and textures. The pictures are own scenes, rendered with Blender by
photo_scenes.py (path in the environment variable BLENDER).

    python tools/models/photo.py [--no-paint]

    a: paper print, 13 x 9 cm, with a white border
    b: instant picture
"open" (0..1) turns it over: the writing is on the back. Origin in the middle on the ground.
The picture is the first hidden selection, so "Intel Item - Photo" finds it. It is square, the print shows the middle 70 % of its height.
"""

import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import DATA, PREFIX, Lod, Prop, card, overlay, picture, pivot, region, to_paa, turn_over, write_model_cfg     # noqa: E402

BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
T, INK = 0.0006, PREFIX + "ink.rvmat"
# half width, half height; picture x0, x1, z0, z1; part of the texture; writing on the back: width, height
PHOTO = {"a": ((.0635, .0445), (-.0575, .0575, -.0400, .0405), (0, .15, 1, .85), (.108, .0756)),
         "b": ((.0440, .0535), (-.0395, .0395, -.0305, .0485), (0, 0, 1, 1), (.076, .0532))}
TEXT_V = 0.70
ATLAS = dict(front_a=(8, 8, 508, 358), back_a=(516, 8, 1016, 358), front_b=(8, 366, 424, 872), back_b=(432, 366, 848, 872))
LOOKS = ("vehicle", "building", "meeting")


def visual(detail):
    lod = Lod()
    f = lambda n: region(ATLAS, n)
    look, photo = (PREFIX + "photo_paper_co.paa", PREFIX + "paper.rvmat"), (PREFIX + "photo_vehicle_co.paa", PREFIX + "gloss.rvmat")
    for v, ((w, h), hole, crop, (tw, th)) in PHOTO.items():
        bone = "card_" + v
        card(lod, -w, w, -h, h, 0.0002, 0.0002 + T, f("front_" + v), f("back_" + v), look, {"camo", bone}, hole)
        picture(lod, *hole, 0.0002 + T, crop, photo, {"picture", bone})
        pivot(lod, v, 0.0002 + T / 2, look)
        if detail < 3:
            overlay(lod, [-tw / 2, tw / 2], [-th / 2, th / 2], lambda x, z: 0.0001, 1, TEXT_V, (PREFIX + "photo_text_1_ca.paa", INK), {"text_1", bone}, True)
    return lod


def prop():
    axes, moves = {}, {}
    for v, lift in (("a", .050), ("b", .060)):
        turn_over(axes, moves, v, 0.0004 + T, lift)
    (w, h), *_ = PHOTO["a"]
    bones = {"lift_a": "", "card_a": "lift_a", "lift_b": "", "card_b": "lift_b"}
    return Prop("photo", visual, [((-w, 0, -h), (w, 0.004, h), None)], bones, axes, moves, {"a": ["card_a"], "b": ["card_b"]},
                ("picture", "camo", "text_1"), 0.05, (0, 0.01, 0), shadow=[])


def scenes(work, names):
    """Renders those that aren't in the work folder yet."""
    missing = [n for n in names if not os.path.exists(f"{work}/scene_{n}.png")]
    if missing:
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "photo_scenes.py")
        subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python", script, "--", os.path.abspath(work), *missing],
                       check=True, capture_output=True)


def develop(work, scene, seed, colour, contrast, soft, grain):
    """A picture as old film would show it. colour: 0 = black and white. Returns linear values."""
    from PIL import Image
    from paint import blur, fractal, smooth
    rng = np.random.default_rng(seed)
    a = np.asarray(Image.open(f"{work}/scene_{scene}.png").convert("RGB"), dtype=float) / 255
    n = len(a)
    a = np.dstack([blur(a[..., k], soft) for k in range(3)])
    grey = a @ (.30, .59, .11)
    lo, hi = np.percentile(grey, (1, 99))
    a, grey = (a - lo) / (hi - lo), (grey - lo) / (hi - lo)
    a = grey[..., None] * (1 - colour) + a * colour
    a = np.clip(.5 + (a - .5) * contrast, 0, 1)
    a += (blur(rng.normal(0, 1, (n, n)), .7) * grain)[..., None]
    y, x = np.mgrid[0:n, 0:n] / n - .5
    a *= (1 - .75 * (x * x + y * y))[..., None]
    fade = np.asarray((.075, .062, .050)) if colour else np.asarray((.055, .052, .046))
    a = fade + np.clip(a, 0, 1) ** 1.9 * (np.asarray((.36, .33, .25)) if colour else np.asarray((.36, .35, .32)))
    dust = smooth(fractal(rng, 200, 2)[:n, :n], .80, .90) * .15
    return a + (np.asarray((.35, .34, .30)) - a) * dust[..., None]


def paint(work):
    import random
    from paint import area, drawing, fractal, handwriting, mix, place, smooth, srgb, surface, words
    scenes(work, LOOKS)
    for look, args in {"vehicle": (1010, 0, 1.25, 1.0, .06), "building": (1020, .75, 1.05, .8, .05), "meeting": (1030, 0, 1.35, 1.3, .08)}.items():
        to_paa(srgb(develop(work, look, *args)), f"{work}/photo_{look}_co.png", f"{DATA}/photo_{look}_co.paa")
    rng = np.random.default_rng(1040)
    patches, fibre, dirt = fractal(rng, 5, 5), fractal(rng, 300, 2), fractal(rng, 9, 5)

    def printed(d):                                                     # pale marks of the photo paper
        rnd = random.Random(4)
        for k in range(3):
            for s in (.06, .55):
                a, y = place(ATLAS, "back_a", s, .16 + k * .34)
                words(d, rnd, a, a + 620, y, 20, 90)
        a, y = place(ATLAS, "back_b", .10, .93)
        words(d, rnd, a, a + 900, y, 18, 150)
    a = surface(rng, (.37, .36, .325), patches, fibre, .05)
    mask, _ = area(ATLAS, "back_b")
    a = np.where(mask[..., None], a * .93, a)
    a = mix(a, (.16, .17, .19), drawing(printed) * .7)
    for name in ATLAS:
        mask, edge = area(ATLAS, name)
        a = mix(a, (.22, .17, .11), np.where(mask, smooth(1 - edge / 14 + (patches - .5) * .9, .3, 1.3) * .55, 0))
    a = mix(a, (.20, .15, .09), smooth(dirt, .55, .9) * .35)
    to_paa(srgb(a), f"{work}/photo_paper_co.png", f"{DATA}/photo_paper_co.paa")
    handwriting(work, "photo_text_1", 1, TEXT_V, 9, 71, last=.75)


def materials():
    from letter import materials as paper
    from props import rvmat, write_text
    paper()
    write_text(os.path.join(DATA, "gloss.rvmat"), rvmat("tools/models", None, None, 0.35, 90))


def main():
    p = prop()
    p.save()
    materials()
    write_model_cfg(p.name, p.cfg())
    if "--no-paint" not in sys.argv:
        from paint import work_folder
        paint(work_folder())


if __name__ == "__main__":
    main()
