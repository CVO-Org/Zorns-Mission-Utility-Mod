#!/usr/bin/env python3
"""
Builds the ledger of intel_props: ledger.p3d, its part of model.cfg and textures. See book.py.

    python tools/models/ledger.py [--no-paint]

    a: thick account book (A4) with leather spine and corners
    b: wide cash book, cloth bound
"""

import sys

import numpy as np

import book
from props import DATA, PREFIX, Lod, to_paa, write_model_cfg

BOOKS = {"a": dict(w=0.210, h=0.290, t=0.032, c=0.0030, m=0.004, r=0.003), "b": dict(w=0.262, h=0.208, t=0.020, c=0.0025, m=0.004, r=0.003)}
TEXT = (0.022, 0.012, 0.172, 0.176)
COVER = dict(front_a=(8, 8, 408, 560), front_b=(416, 8, 1016, 484), spine_a=(8, 568, 68, 1016), spine_b=(76, 568, 116, 1016), inside=(124, 568, 508, 1016),
             back=(516, 492, 1016, 1016))
PAGES = dict(left_a=(8, 8, 356, 488), right_a=(364, 8, 712, 488), left_b=(8, 496, 508, 884), right_b=(516, 496, 1016, 884), edge=(8, 892, 1016, 1016))
LOOKS = {   # cloth, leather parts, rubbed
    "green": ((0.026, 0.048, 0.030), (0.075, 0.030, 0.014), (0.15, 0.14, 0.10), .8), "red": ((0.095, 0.014, 0.012), (0.020, 0.017, 0.015), (0.17, 0.09, 0.07), .8),
    "worn": ((0.058, 0.055, 0.048), (0.060, 0.034, 0.020), (0.18, 0.15, 0.11), 1.5)}


def visual(detail):
    lod = Lod()
    look, pages = (PREFIX + "ledger_green_co.paa", PREFIX + "cover.rvmat"), (PREFIX + "ledger_pages_co.paa", PREFIX + "paper.rvmat")
    for v, b in BOOKS.items():
        book.add(lod, v, b, detail, COVER, PAGES, look, pages, PREFIX + "ledger_text_%d_ca.paa", TEXT)
    return lod


def paint(work):
    import random
    from paint import DRIED, SIZE, area, drawing, fractal, handwriting, mix, place, scribble, smooth, splatter, srgb, surface
    rng = np.random.default_rng(810)
    patches, fibre, dirt, cells = fractal(rng, 6, 5), fractal(rng, 320, 2), fractal(rng, 9, 5), fractal(rng, 150, 3)
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    weave = 0.5 + 0.25 * np.sin(x * 1.6) + 0.25 * np.sin(y * 1.6)

    def leather(d):
        (a, b), (c, e) = place(COVER, "front_a", 0, 0), place(COVER, "front_a", 1, 1)
        d.rectangle((a - 16, b - 16, a + 230, e + 16), fill=255)
        for t, s in ((b - 16, 1), (e + 16, -1)):
            d.polygon([(c + 16, t), (c - 330, t), (c + 16, t + s * 346)], fill=255)
        for v in "ab":
            (a, b), (c, e) = place(COVER, "spine_" + v, 0, 0), place(COVER, "spine_" + v, 1, 1)
            d.rectangle((a - 16, b - 16, c + 16, e + 16), fill=255)

    def label(d):
        for v, s0, t0, s1, t1 in (("front_a", .30, .16, .82, .34), ("front_b", .30, .20, .72, .42)):
            (a, b), (c, e) = place(COVER, v, s0, t0), place(COVER, v, s1, t1)
            d.rectangle((a, b, c, e), fill=255)

    def frame(d):
        rnd = random.Random(5)
        for v, s0, t0, s1, t1 in (("front_a", .30, .16, .82, .34), ("front_b", .30, .20, .72, .42)):
            (a, b), (c, e) = place(COVER, v, s0, t0), place(COVER, v, s1, t1)
            d.rectangle((a + 24, b + 24, c - 24, e - 24), outline=230, width=8)
            for k in (.46, .74):
                d.line([(a + 80, b + k * (e - b)), (c - 80, b + k * (e - b))], fill=150, width=5)
                scribble(d, rnd, a + 100, b + k * (e - b) - 10, c - 90, 40)
    skin, plate, ink = drawing(leather), drawing(label), drawing(frame)
    seam = np.clip(skin * (1 - skin) * 4, 0, 1)
    for look, (cloth, hide, bare, wear) in LOOKS.items():
        a = surface(rng, cloth, patches, fibre) * (0.75 + 0.5 * weave)[..., None]
        a = a * (1 - skin[..., None]) + surface(rng, hide, patches, cells, 0.5) * skin[..., None]
        a *= (1 - 0.5 * seam)[..., None]
        mask, _ = area(COVER, "inside")
        a = np.where(mask[..., None], surface(rng, (0.17, 0.14, 0.09), patches, fibre, .15), a)
        for name in ("front_a", "front_b", "back", "spine_a", "spine_b"):
            mask, edge = area(COVER, name)
            a = mix(a, bare, np.where(mask, smooth(1 - edge / 13 + (patches - .5) * .9 + (fibre - .5) * .5, .5, 1.1) * min(1, wear * .75), 0))
        a = mix(a, np.asarray((0.33, 0.28, 0.19)) * 0.95, plate * (.85 + .1 * patches))
        a = mix(a, (0.012, 0.016, 0.045), ink * .85)
        if look == "worn":
            a = mix(a, (0.10, 0.07, 0.04), smooth(dirt, .50, .85) * .5)
            a = mix(a, DRIED, np.clip(splatter(np.random.default_rng(812), [(300, 430, 80), (900, 380, 110)]) * .9, 0, 1))
        to_paa(srgb(a), f"{work}/ledger_{look}_co.png", f"{DATA}/ledger_{look}_co.paa")
    book.paint_pages(work, "ledger", PAGES, BOOKS, TEXT, (0.33, 0.30, 0.215), (0.13, 0.045, 0.040), 3, 22, 820, [(640, 420, 90), (980, 830, 120), (60, 560, 60)])
    handwriting(work, "ledger_text_1", TEXT[2] / TEXT[3], 1, 22, 51, size=1024)
    handwriting(work, "ledger_text_2", TEXT[2] / TEXT[3], 1, 22, 52, last=0.7, size=1024)


def main(name="ledger", mass=1.2):
    from letter import materials
    from props import rvmat, write_text
    p = book.prop(name, BOOKS, visual, mass)
    p.save()
    materials()
    write_text(DATA + "/cover.rvmat", rvmat("tools/models", None, None, 0.10, 30))
    write_model_cfg(p.name, p.cfg())
    if "--no-paint" not in sys.argv:
        from paint import work_folder
        paint(work_folder())


if __name__ == "__main__":
    main()
