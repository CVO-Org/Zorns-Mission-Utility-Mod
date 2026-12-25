#!/usr/bin/env python3
"""
Builds the mobile phone of intel_props: phone.p3d, its part of model.cfg and textures. See device.py.

    python tools/models/phone.py [--no-paint]

    a: heavy phone with a rubber antenna
    b: smaller phone, its antenna is pulled out
"open" (0..1) presses a key and lights the display up. Lies on its back, origin in the middle of the housing on the ground.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from device import light_up, materials, paint_device, paint_numbers, screen         # noqa: E402
from props import PREFIX, Lod, Prop, block, region, slab, write_model_cfg                  # noqa: E402
from recorder import flat                                                           # noqa: E402

TEXT_V = 0.42
PHONE = {"a": dict(w=.058, h=.168, t=.034, r=.009, lcd=(-.0190, .0190, .0290, .0450), keys=(.0150, .0098, .0170), low=-.0720),
         "b": dict(w=.050, h=.142, t=.024, r=.011, lcd=(-.0175, .0175, .0215, .0362), keys=(.0125, .0082, .0148), low=-.0600)}
KEYS = ("star", "0", "hash", "7", "8", "9", "4", "5", "6", "1", "2", "3")
ATLAS = dict(face_a=(8, 8, 308, 877), face_b=(316, 8, 576, 746), back=(584, 8, 844, 746), side=(316, 760, 844, 830), lit=(316, 838, 640, 974),
             inside=(656, 838, 716, 898), rod=(724, 838, 784, 898), call=(852, 700, 932, 752), end=(936, 700, 1016, 752))
ATLAS.update({"k_" + k: (852 + i % 2 * 84, 8 + i // 2 * 56, 932 + i % 2 * 84, 60 + i // 2 * 56) for i, k in enumerate(KEYS)})


def rod(lod, x, y, z0, z1, r, n, look, sels):
    """A round bar along z."""
    f = region(ATLAS, "rod")
    ring = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i in range(n):
        (a, b), (c, d) = ring[i], ring[(i + 1) % n]
        lod.face([(x + a * r, y + b * r, z0), (x + c * r, y + d * r, z0), (x + c * r, y + d * r, z1), (x + a * r, y + b * r, z1)],
                 [(a, b, 0), (c, d, 0), (c, d, 0), (a, b, 0)], [f(i / n, 1), f((i + 1) / n, 1), f((i + 1) / n, 0), f(i / n, 0)], *look, sels)
    lod.fan([(x + a * r, y + b * r, z1) for a, b in ring], (0, 0, 1), [f(.5, .5)] * n, *look, sels)


def visual(detail):
    lod = Lod()
    look, f, n = (PREFIX + "phone_black_co.paa", PREFIX + "plastic.rvmat"), lambda k: region(ATLAS, k), {1: 12, 2: 8, 3: 4}[detail]
    for v, d in PHONE.items():
        w, h, t, body = d["w"] / 2, d["h"] / 2, d["t"], {"camo", "body_" + v}
        slab(lod, -w, w, -h, h, .0001, t, d["r"], {1: 5, 2: 3, 3: 1}[detail], .0040, f("face_" + v), f("back"), f("side"), look, body, True)
        screen(lod, "phone", v, ATLAS, d["lcd"], t, TEXT_V, detail)
        if v == "a":
            rod(lod, .0185, .019, h - .002, h + .016, .0062, n, look, body)
            rod(lod, .0185, .019, h + .015, h + .072, .0046, n, look, body)
        else:
            rod(lod, .0165, .014, h - .002, h + .008, .0044, n, look, body)
            rod(lod, .0165, .014, h - .070, h + .011, .0014, n, look, {"camo", "antenna_b"})
            rod(lod, .0165, .014, h + .0105, h + .016, .0028, n, look, {"camo", "antenna_b"})
        if detail == 3:
            continue
        (kw, kh, step), low = d["keys"], d["low"]
        for i, k in enumerate(KEYS):
            x, z = (i % 3 - 1) * step, low + i // 3 * (kh + .0040)
            flat(lod, "k_" + k, (x - kw / 2, t - .001, z), (x + kw / 2, t + .0013, z + kh), look, body, atlas=ATLAS)
        z = low + 4 * (kh + .0040) + .0015
        for side, k in ((-1, "call"), (1, "end")):
            flat(lod, k, (side * step - kw / 2, t - .001, z), (side * step + kw / 2, t + .0015, z + kh * .9), look,
                 {"camo", "key_" + v} if k == "call" else body, atlas=ATLAS)
    return lod


def prop():
    axes, moves = {"press_axis": ((0, .01, 0), (0, 0, 0)), "pull_axis": ((0, .014, 0), (0, .014, .01))}, {}
    for v in "ab":
        light_up(axes, moves, v)
        moves["key_" + v] = [("press_axis", "translation", 0, .2, .1), ("press_axis", "translation", .3, .45, -.1)]
    moves["antenna_b"] = [("pull_axis", "translation", .4, 1, 6.2)]
    a = PHONE["a"]
    parts = {"a": ["body_a", "lit_a", "key_a"], "b": ["body_b", "lit_b", "key_b", "antenna_b"]}
    order = ["body_a", "body_b", "lit_a", "lit_b", "antenna_b", "key_a", "key_b"]
    return Prop("phone", visual, [((-a["w"] / 2, 0, -a["h"] / 2), (a["w"] / 2, a["t"], a["h"] / 2), None)], {b: "" for b in order}, axes, moves, parts,
                ("camo", "text_1"), .4, (0, .035, 0), shadow=[block(d["w"], d["h"], .0045, d["t"] - .0045, "body_" + v, .005) for v, d in PHONE.items()])


def paint(work):
    from paint import digits, place

    def lcd(v):
        d = PHONE[v]
        x0, x1, z0, z1 = d["lcd"]
        return (x0 / d["w"] + .5, .5 - z1 / d["h"], x1 / d["w"] + .5, .5 - z0 / d["h"])

    def holes(d):
        for name, t in (("face_a", .085), ("face_b", .085)):            # earpiece
            for k in range(3):
                a, b = place(ATLAS, name, .5, t + k * .017)
                d.rounded_rectangle((a - 170 + abs(k - 1) * 50, b - 10, a + 170 - abs(k - 1) * 50, b + 10), 10, fill=255)
        for name in ("face_a", "face_b"):                               # microphone
            a, b = place(ATLAS, name, .5, .968)
            for k in (-1, 0, 1):
                d.ellipse((a + k * 50 - 11, b - 11, a + k * 50 + 11, b + 11), fill=255)

    def marks(d):
        for k in KEYS:
            c = {"star": "*", "hash": "#"}.get(k, k)
            a, b = place(ATLAS, "k_" + k, .5, .5)
            digits(d, c, a - 30, b - 70, 20)
        for k, up in (("call", -1), ("end", 1)):                        # receivers, picked up and hung up
            a, b = place(ATLAS, k, .5, .5)
            d.arc((a - 80, b - 40, a + 80, b + 90), 190, 350, fill=255, width=26)
            for s in (-1, 1):
                d.rectangle((a + s * 66 - 24, b + 6, a + s * 66 + 24, b + 44), fill=255)
            if up < 0:
                d.polygon([(a - 30, b - 48), (a + 30, b - 48), (a, b - 88)], fill=255)
    paint_device(work, "phone", ATLAS, 1410, ("face_a", "face_b", "back", "call", "end", *("k_" + k for k in KEYS)), ("inside", "rod", *("k_" + k for k in KEYS)),
                 {"face_a": lcd("a"), "face_b": lcd("b")}, holes, marks, (("call", (.020, .11, .025)), ("end", (.16, .014, .012))))
    paint_numbers(work, "phone", ("07:42", "118 4711", "0042 217 0"), 9, 72)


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
