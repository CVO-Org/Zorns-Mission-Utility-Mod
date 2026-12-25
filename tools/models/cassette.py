#!/usr/bin/env python3
"""
Builds the single cassette of intel_props: cassette.p3d, its part of model.cfg and textures.

    python tools/models/cassette.py [--no-paint]

    a: compact cassette in its case
    b: micro cassette of a dictaphone in its case
"open" (0..1) opens the lid with the paper inlay. Origin in the middle on the ground, hinge at -z.
"""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import DATA, PREFIX, Lod, Prop, block, rvmat, to_paa, write_model_cfg, write_text       # noqa: E402
from recorder import flat, paint_tapes, shell, tape_masks                                   # noqa: E402

CASE = {"a": dict(w=0.1090, h=0.0700, t=0.0165, r=0.0022, door=(-.0515, .0515, -.0325, .0325), deep=.0140, lid=.0022, tape=(.1004, .0638)),
        "b": dict(w=0.0560, h=0.0400, t=0.0120, r=0.0020, door=(-.0258, .0258, -.0181, .0181), deep=.0100, lid=.0018, tape=(.0500, .0336))}
ATLAS = dict(tape_a=(8, 8, 508, 326), tape_b=(516, 8, 816, 210), inlay_a=(8, 334, 508, 650), inlay_b=(516, 334, 816, 544), inner=(8, 658, 508, 974),
             recess=(516, 560, 716, 700), side=(516, 710, 1016, 770), face_a=(516, 780, 766, 940), face_b=(774, 780, 1016, 940), back=(724, 560, 1016, 700))
LOOKS = {"white": (.36, .35, .32), "red": (.24, .028, .022), "worn": (.27, .22, .14)}


def visual(detail):
    lod = Lod()
    look = (PREFIX + "cassette_white_co.paa", PREFIX + "plastic.rvmat")
    for v, d in CASE.items():
        base, (x0, x1, z0, z1), (w, h), t = {"camo", "base_" + v}, d["door"], d["tape"], d["t"]
        shell(lod, d, "face_" + v, detail, look, base, ATLAS)
        flat(lod, "inlay_" + v, (x0 - .0006, t - d["lid"], z0 - .0006), (x1 + .0006, t + .0004, z1 + .0006), look, {"camo", "lid_" + v}, "side", "inner", ATLAS)
        floor = t - d["deep"] + .0003
        flat(lod, "tape_" + v, (-w / 2, floor, -h / 2), (w / 2, floor + d["deep"] - d["lid"] - .0012, h / 2), look, base, "recess", "recess", ATLAS)
    return lod


def prop():
    axes = {f"lid_{v}_axis": ((-.02, d["t"] - .0004, d["door"][2]), (.02, d["t"] - .0004, d["door"][2])) for v, d in CASE.items()}
    # the lid turns all the way over and rests on the ground with its edge
    rest = lambda d: math.pi + math.asin((d["t"] - .0004 - .0012) / (d["door"][3] - d["door"][2]))
    moves = {"lid_" + v: [(f"lid_{v}_axis", "rotation", 0, 1, -rest(d))] for v, d in CASE.items()}
    a = CASE["a"]
    return Prop("cassette", visual, [((-a["w"] / 2, 0, -a["h"] / 2), (a["w"] / 2, a["t"], a["h"] / 2), None)],
                {k + v: "" for k in ("base_", "lid_") for v in "ab"}, axes, moves, {v: ["base_" + v, "lid_" + v] for v in "ab"}, ("camo",), .1, (0, .02, 0),
                shadow=[block(d["w"], d["h"], .0008, d["t"] - d["deep"] - .0005, "base_" + v) for v, d in CASE.items()])


def paint(work):
    import random
    from paint import INK, area, drawing, fractal, mix, place, scribble, smooth, srgb, surface
    rng = np.random.default_rng(1210)
    patches, fibre, dirt = fractal(rng, 6, 5), fractal(rng, 320, 2), fractal(rng, 9, 5)

    def print_(d):
        for name in ("inlay_a", "inlay_b"):
            for k in range(4):
                d.line([place(ATLAS, name, .10, .42 + k * .14), place(ATLAS, name, .90, .42 + k * .14)], fill=220, width=6)
        for k in range(8):
            d.line([place(ATLAS, "inner", .08, .16 + k * .1), place(ATLAS, "inner", .92, .16 + k * .1)], fill=170, width=5)

    def band(d):
        for name in ("inlay_a", "inlay_b"):
            (a, b), (c, e) = place(ATLAS, name, 0, .07), place(ATLAS, name, 1, .24)
            d.rectangle((a - 12, b, c + 12, e), fill=255)

    def hand(d):
        rnd = random.Random(33)
        for name, size in (("inlay_a", 48), ("inlay_b", 34)):
            for k, end in ((0, .86), (1, .62)):
                (a, b), (c, _) = place(ATLAS, name, .13, .405 + k * .14), place(ATLAS, name, end, 0)
                scribble(d, rnd, a, b, c, size)
        for k in range(5):
            (a, b), (c, _) = place(ATLAS, "inner", .10, .145 + k * .1), place(ATLAS, "inner", rnd.uniform(.5, .88), 0)
            scribble(d, rnd, a, b, c, 34)
    lines, stripe, ink, part = drawing(print_), drawing(band), drawing(hand), tape_masks(ATLAS, ("tape_a", "tape_b"))
    for look, paper in LOOKS.items():
        a = surface(rng, (.030, .031, .033), patches, fibre)
        for name in ("inlay_a", "inlay_b", "inner"):
            mask, edge = area(ATLAS, name)
            page = surface(rng, (.34, .32, .27) if name == "inner" or look == "red" else paper, patches, fibre, .06)
            a = np.where(mask[..., None], page, a)
            a = mix(a, (.10, .10, .11), np.where(mask, smooth(1 - edge / 8, .2, .9) * .7, 0))    # rim of the clear plastic
        a = mix(a, (.10, .12, .16), lines * .7)
        a = mix(a, paper if look == "red" else (.045, .075, .14) if look == "white" else (.10, .055, .030), stripe * .95)
        a = mix(a, INK, ink * .92)
        a = paint_tapes(a, ATLAS, ("tape_a", "tape_b"), part, fibre, (.36, .33, .25) if look != "white" else (.36, .36, .34))
        if look == "worn":
            a = mix(a, (.09, .06, .035), smooth(dirt, .48, .85) * .55)
            a = mix(a, (.20, .19, .17), smooth(fibre, .78, .9) * .25)
        to_paa(srgb(a), f"{work}/cassette_{look}_co.png", f"{DATA}/cassette_{look}_co.paa")


def main():
    p = prop()
    p.save()
    write_text(os.path.join(DATA, "plastic.rvmat"), rvmat("tools/models", None, None, 0.22, 45))
    write_model_cfg(p.name, p.cfg())
    if "--no-paint" not in sys.argv:
        from paint import work_folder
        paint(work_folder())


if __name__ == "__main__":
    main()
