#!/usr/bin/env python3
"""
Builds the duty log of intel_props: logbook.p3d, its part of model.cfg and textures. See book.py.

    python tools/models/logbook.py [--no-paint]

    a: radio log, upright, hard cover with a cloth spine
    b: vehicle log, wide and thin, soft cover
"""

import sys

import numpy as np

import book
from props import DATA, PREFIX, Lod, rvmat, to_paa, write_model_cfg, write_text

BOOKS = {"a": dict(w=0.150, h=0.212, t=0.017, c=0.0022, m=0.003, r=0.003), "b": dict(w=0.182, h=0.146, t=0.008, c=0.0010, m=0.0015, r=0.006)}
TEXT = (0.014, 0.010, 0.122, 0.122)
COVER = dict(front_a=(8, 8, 448, 630), front_b=(456, 8, 1016, 457), spine_a=(8, 638, 58, 1016), spine_b=(66, 638, 96, 1016), inside=(104, 638, 448, 1016),
             back=(456, 465, 1016, 1016))
PAGES = dict(left_a=(8, 8, 356, 496), right_a=(364, 8, 712, 496), left_b=(8, 504, 508, 900), right_b=(516, 504, 1016, 900), edge=(8, 908, 1016, 1016))
LOOKS = {"olive": ((0.052, 0.060, 0.030), (0.016, 0.018, 0.013), (0.17, 0.16, 0.12), .7), "grey": ((0.115, 0.118, 0.115), (0.020, 0.028, 0.050), (0.22, 0.21, 0.19), .7),
         "worn": ((0.125, 0.095, 0.055), (0.030, 0.024, 0.018), (0.21, 0.17, 0.12), 1.5)}


def visual(detail):
    lod = Lod()
    look, pages = (PREFIX + "logbook_olive_co.paa", PREFIX + "cover.rvmat"), (PREFIX + "logbook_pages_co.paa", PREFIX + "paper.rvmat")
    for v, b in BOOKS.items():
        book.add(lod, v, b, detail, COVER, PAGES, look, pages, PREFIX + "logbook_text_%d_ca.paa", TEXT)
    return lod


def pictures(d):
    """What the books are for: an aerial with waves, a truck from the side."""
    from paint import place
    a, b = place(COVER, "front_a", .55, .30)
    d.line([(a, b + 190), (a, b - 90)], fill=255, width=16)
    d.line([(a - 90, b + 190), (a, b - 40), (a + 90, b + 190)], fill=255, width=16)
    d.line([(a - 55, b + 100), (a + 55, b + 100)], fill=255, width=12)
    for r in (80, 140, 200):
        d.arc((a - r, b - 90 - r, a + r, b - 90 + r), -45, 45, fill=255, width=16)
        d.arc((a - r, b - 90 - r, a + r, b - 90 + r), 135, 225, fill=255, width=16)
    a, b = place(COVER, "front_b", .52, .34)
    d.polygon([(a - 330, b + 60), (a - 330, b - 150), (a + 90, b - 150), (a + 90, b + 60)], fill=255)
    d.polygon([(a + 115, b + 60), (a + 115, b - 110), (a + 215, b - 110), (a + 265, b - 20), (a + 330, b), (a + 330, b + 60)], fill=255)
    d.polygon([(a + 140, b - 85), (a + 200, b - 85), (a + 232, b - 22), (a + 140, b - 22)], fill=0)
    for c in (-220, -110, 235):
        d.ellipse((a + c - 62, b + 10, a + c + 62, b + 134), fill=0)
        d.ellipse((a + c - 48, b + 24, a + c + 48, b + 120), fill=255)
        d.ellipse((a + c - 18, b + 54, a + c + 18, b + 90), fill=0)


def paint(work):
    import random
    from paint import SIZE, area, drawing, fractal, handwriting, mix, place, scribble, smooth, srgb, surface, words
    rng = np.random.default_rng(910)
    patches, fibre, dirt = fractal(rng, 6, 5), fractal(rng, 300, 3), fractal(rng, 9, 5)
    y, x = np.mgrid[0:SIZE, 0:SIZE]

    def printed(d):
        pictures(d)
        rnd = random.Random(8)
        for v, t0, rows in (("front_a", .47, 4), ("front_b", .56, 3)):
            (a, b), (c, _) = place(COVER, v, .24, t0), place(COVER, v, .86, t0)
            d.rectangle((a, b, c, b + 70), fill=255)
            for k in range(rows):
                yy = b + 230 + k * 150
                words(d, rnd, a, a + 330, yy - 28, 24, 230)
                d.line([(a + 380, yy), (c, yy)], fill=220, width=6)

    def filled(d):
        rnd = random.Random(9)
        for v, t0, rows in (("front_a", .47, 4), ("front_b", .56, 3)):
            (a, b), (c, _) = place(COVER, v, .24, t0), place(COVER, v, .86, t0)
            for k in range(rows - 1):
                scribble(d, rnd, a + 400, b + 222 + k * 150, c - 40, 34)

    def cloth(d):
        (a, b), (_, e) = place(COVER, "front_a", 0, 0), place(COVER, "front_a", 0, 1)
        d.rectangle((a - 16, b - 16, a + 190, e + 16), fill=255)
        for v in "ab":
            (a, b), (c, e) = place(COVER, "spine_" + v, 0, 0), place(COVER, "spine_" + v, 1, 1)
            d.rectangle((a - 16, b - 16, c + 16, e + 16), fill=255)
    print_, ink, tape = drawing(printed), drawing(filled), drawing(cloth)
    weave = 0.5 + 0.25 * np.sin(x * 1.6) + 0.25 * np.sin(y * 1.6)
    for look, (card, strip, bare, wear) in LOOKS.items():
        a = surface(rng, card, patches, fibre)
        a = a * (1 - tape[..., None]) + (np.asarray(strip) * (0.6 + 0.8 * weave)[..., None]) * tape[..., None]
        mask, _ = area(COVER, "inside")
        a = np.where(mask[..., None], surface(rng, (0.20, 0.175, 0.12), patches, fibre, .15), a)
        a = mix(a, (0.010, 0.010, 0.010), print_ * .85 * smooth(fibre, .05, .35))
        a = mix(a, (0.012, 0.016, 0.045), ink * .9)
        for name in ("front_a", "front_b", "back", "spine_a", "spine_b"):
            mask, edge = area(COVER, name)
            a = mix(a, bare, np.where(mask, smooth(1 - edge / 12 + (patches - .5) * .9 + (fibre - .5) * .6, .5, 1.1) * min(1, wear * .75), 0))
        if look == "worn":
            a = mix(a, (0.065, 0.045, 0.026), smooth(dirt, .50, .82) * .6)
        to_paa(srgb(a), f"{work}/logbook_{look}_co.png", f"{DATA}/logbook_{look}_co.paa")
    book.paint_pages(work, "logbook", PAGES, BOOKS, TEXT, (0.35, 0.335, 0.27), (0.045, 0.065, 0.055), 3, 15, 920, [(300, 700, 80), (700, 60, 60)])
    handwriting(work, "logbook_text_1", 1, 1, 15, 61, size=1024)
    handwriting(work, "logbook_text_2", 1, 1, 15, 62, last=0.6, size=1024)


def main():
    from letter import materials
    p = book.prop("logbook", BOOKS, visual, 0.5)
    p.save()
    materials()
    write_text(DATA + "/cover.rvmat", rvmat("tools/models", None, None, 0.10, 30))
    write_model_cfg(p.name, p.cfg())
    if "--no-paint" not in sys.argv:
        from paint import work_folder
        paint(work_folder())


if __name__ == "__main__":
    main()
