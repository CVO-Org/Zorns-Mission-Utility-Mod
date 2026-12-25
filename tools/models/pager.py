#!/usr/bin/env python3
"""
Builds the pager of intel_props: pager.p3d, its part of model.cfg and textures. See device.py.

    python tools/models/pager.py [--no-paint]

    a: wide pager for text messages
    b: small pager for numbers, with a belt clip
"open" (0..1) presses the key and lights the display up. Origin in the middle on the ground.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from device import light_up, materials, paint_device, paint_numbers, screen         # noqa: E402
from props import PREFIX, Lod, Prop, block, region, slab, write_model_cfg                  # noqa: E402
from recorder import flat                                                           # noqa: E402

TEXT_V = 0.36
PAGER = {"a": dict(w=.078, h=.050, t=.018, r=.007, lcd=(-.029, .029, -.0015, .0194)), "b": dict(w=.054, h=.046, t=.016, r=.005, lcd=(-.020, .020, .0020, .0164))}
ATLAS = dict(face_a=(8, 8, 632, 408), face_b=(8, 416, 440, 784), back=(448, 416, 880, 784), side=(8, 792, 632, 852), key=(640, 8, 768, 72), ok=(776, 8, 904, 72),
             lit=(640, 80, 1016, 215), inside=(640, 223, 760, 343))


def visual(detail):
    lod = Lod()
    look, f = (PREFIX + "pager_black_co.paa", PREFIX + "plastic.rvmat"), lambda n: region(ATLAS, n)
    for v, d in PAGER.items():
        w, h, t, body = d["w"] / 2, d["h"] / 2, d["t"], {"camo", "body_" + v}
        slab(lod, -w, w, -h, h, .0001, t, d["r"], {1: 5, 2: 3, 3: 1}[detail], .0022, f("face_" + v), f("back"), f("side"), look, body, True)
        screen(lod, "pager", v, ATLAS, d["lcd"], t, TEXT_V, detail)
        if detail == 3:
            continue
        n, wide = (4, .012) if v == "a" else (3, .011)
        for k in range(n):
            x, last = (k - (n - 1) / 2) * (wide + .0035), k == n - 1
            z = -.0165 if v == "a" else -.0140
            flat(lod, "ok" if last else "key", (x - wide / 2, t - .001, z), (x + wide / 2, t + .0014, z + .0065), look, {"camo", ("key_" if last else "body_") + v},
                 atlas=ATLAS)
        if v == "b":                                                    # clip, stands out at the upper edge
            flat(lod, "key", (-.011, .0015, h - .001), (.011, .0045, h + .006), look, body, atlas=ATLAS)
    return lod


def prop():
    axes, moves = {"press_axis": ((0, .01, 0), (0, 0, 0))}, {}
    for v in "ab":
        light_up(axes, moves, v)
        moves["key_" + v] = [("press_axis", "translation", 0, .2, .1), ("press_axis", "translation", .3, .45, -.1)]
    a = PAGER["a"]
    return Prop("pager", visual, [((-a["w"] / 2, 0, -a["h"] / 2), (a["w"] / 2, a["t"], a["h"] / 2), None)],
                {k + v: "" for k in ("body_", "lit_", "key_") for v in "ab"}, axes, moves, {v: [k + v for k in ("body_", "lit_", "key_")] for v in "ab"},
                ("camo", "text_1"), .1, (0, .02, 0), shadow=[block(d["w"], d["h"], .0025, d["t"] - .0040, "body_" + v, .004) for v, d in PAGER.items()])


def paint(work):
    from paint import place

    def lcd(v):
        d = PAGER[v]
        x0, x1, z0, z1 = d["lcd"]
        return (x0 / d["w"] + .5, .5 - z1 / d["h"], x1 / d["w"] + .5, .5 - z0 / d["h"])

    def holes(d):
        for s, t in ((.90, .80), (.90, .86), (.90, .92)):
            (a, b) = place(ATLAS, "face_a", s, t)
            d.rectangle((a - 60, b - 9, a + 60, b + 9), fill=255)

    def marks(d):
        for name in ("key", "ok"):
            a, b = place(ATLAS, name, .5, .5)
            if name == "ok":
                d.ellipse((a - 46, b - 46, a + 46, b + 46), fill=255)
            else:
                d.polygon([(a - 40, b - 50), (a - 40, b + 50), (a + 52, b)], fill=255)
        d.line([place(ATLAS, "face_a", .12, .655), place(ATLAS, "face_a", .88, .655)], fill=200, width=7)
    paint_device(work, "pager", ATLAS, 1310, ("face_a", "face_b", "back", "key", "ok"), ("key", "ok", "inside"), {"face_a": lcd("a"), "face_b": lcd("b")}, holes, marks)
    paint_numbers(work, "pager", ("07:42   2217", "4711-03", "118 118 5"), 7, 60)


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
