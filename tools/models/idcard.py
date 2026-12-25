#!/usr/bin/env python3
"""
Builds the identity papers of intel_props: idcard.p3d, its part of model.cfg and textures. The portraits are rendered by photo_scenes.py.

    python tools/models/idcard.py [--no-paint]

    a: booklet, opens to the left: portrait on the left page, writing on the right one
    b: laminated card, lies on its face and turns over
Origin in the middle on the ground. The portrait is the first hidden selection and square, its middle is shown.
"""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import DATA, PREFIX, Lod, Prop, card, overlay, picture, pivot, region, slab, to_paa, turn_over, write_model_cfg      # noqa: E402

W, H, C, GAP = 0.076, 0.106, 0.0014, 0.0002             # booklet: closed size, thickness of a cover
CW, CH, CT = 0.052, 0.037, 0.0008                       # card: half width and height
FACE = (.0315, .0405)                                   # portrait
CROP = (.111, 0, .889, 1)
TEXT, TEXT_V = (.060, .036), 0.60
ATLAS = dict(front=(8, 8, 368, 510), back=(376, 8, 736, 510), left=(8, 518, 368, 1016), right=(376, 518, 736, 1016),
             card_back=(744, 8, 1016, 201), card_front=(744, 209, 1016, 402))
LEFT_FACE = (.008, .098)                                # upper left corner of the portrait on the left page, from its left and lower edge
RIGHT_TEXT = (.008, .012)                               # lower left corner of the writing
CARD_FACE, CARD_TEXT = (-.0480, .0225), (-.0110, -.0265)
LOOKS = {"green": ("portrait_a", (.022, .042, .026)), "red": ("portrait_b", (.090, .012, .012)), "worn": ("portrait_c", (.060, .050, .036))}


def visual(detail):
    lod = Lod()
    f = lambda n: region(ATLAS, n)
    look, photo = (PREFIX + "idcard_green_co.paa", PREFIX + "cover.rvmat"), (PREFIX + "idcard_portrait_a_co.paa", PREFIX + "gloss.rvmat")
    ink = (PREFIX + "idcard_text_1_ca.paa", PREFIX + "ink.rvmat")
    x0, z0, steps, top = -W / 2, -H / 2, {1: 4, 2: 2, 3: 1}[detail], 2 * C + GAP
    base, cover = {"camo", "base_a"}, {"camo", "cover_a"}
    slab(lod, x0, -x0, z0, -z0, 0.0001, C, .005, steps, 0, f("right"), f("back"), f("back"), look, base)
    slab(lod, x0, -x0, z0, -z0, C + GAP, top, .005, steps, 0, f("front"), f("left"), f("front"), look, cover)
    # the left page is the lower side of the closed cover: mirrored at the spine
    a = -x0 - LEFT_FACE[0]
    b = z0 + LEFT_FACE[1]
    picture(lod, a - FACE[0], a, b - FACE[1], b, C + GAP - 0.0001, CROP, photo, {"picture", "cover_a"}, "x")
    bone = {"card_b"}
    card(lod, -CW, CW, -CH, CH, 0.0003, 0.0003 + CT, f("card_back"), f("card_front"), look, {"camo"} | bone)
    flip = lambda x, z, w, h: (x, x + w, -z - h, -z)                    # a place of the front, seen from the lower side
    picture(lod, *flip(CARD_FACE[0], CARD_FACE[1] - FACE[1], *FACE), 0.00015, CROP, photo, {"picture"} | bone, True)
    pivot(lod, "b", 0.0003 + CT / 2, look)
    if detail < 3:
        a, b = x0 + RIGHT_TEXT[0], z0 + RIGHT_TEXT[1]
        overlay(lod, [a, a + TEXT[0]], [b, b + TEXT[1]], lambda x, z: C + 0.0001, 1, TEXT_V, ink, {"text_1", "base_a"})
        xa, xb, za, zb = flip(*CARD_TEXT, *(c * .95 for c in TEXT))
        overlay(lod, [xa, xb], [za, zb], lambda x, z: 0.00015, 1, TEXT_V, ink, {"text_1"} | bone, True)
    return lod


def prop():
    y = C + GAP / 2
    axes = {"cover_axis": ((-W / 2 - .0002, y, -H / 2), (-W / 2 - .0002, y, H / 2))}
    moves = {"cover_a": [("cover_axis", "rotation", 0, 1, math.pi)]}
    turn_over(axes, moves, "b", 0.0006 + CT, .043)
    return Prop("idcard", visual, [((-W / 2, 0, -H / 2), (W / 2, .004, H / 2), None)], {"base_a": "", "cover_a": "", "lift_b": "", "card_b": "lift_b"},
                axes, moves, {"a": ["base_a", "cover_a"], "b": ["card_b"]}, ("picture", "camo", "text_1"), 0.08, (0, .01, 0), shadow=[])


def paint(work):
    import random
    from paint import INK, SIZE, area, drawing, fractal, handwriting, mix, place, scribble, smooth, srgb, surface, words
    from photo import develop, scenes
    scenes(work, [p for p, _ in LOOKS.values()])
    for k, (p, _) in enumerate(LOOKS.values()):
        to_paa(srgb(develop(work, p, 1110 + k, 0, 1.0, 1.1, .06)), f"{work}/idcard_{p}_co.png", f"{DATA}/idcard_{p}_co.paa")
    rng = np.random.default_rng(1120)
    patches, fibre, dirt = fractal(rng, 6, 5), fractal(rng, 300, 3), fractal(rng, 9, 5)
    y, x = np.mgrid[0:SIZE, 0:SIZE]

    def lines(d, name, w, h, x0, x1, tops, rnd, hand):
        """Form lines in metres from the upper left corner of a region."""
        for t in tops:
            (a, b), (c, _) = place(ATLAS, name, x0 / w, t / h), place(ATLAS, name, x1 / w, t / h)
            if hand:
                scribble(d, rnd, a + 14, b - 7, c - 20, 26)
            else:
                d.line([(a, b), (c, b)], fill=220, width=5)
                words(d, rnd, a, a + (c - a) * .4, b + 9, 11, 200)

    def stamp(d, name, s, t, r, seed):
        a, b = place(ATLAS, name, s, t)
        rnd = random.Random(seed)
        for q, wide in ((r, 9), (r * .68, 6)):
            d.ellipse((a - q, b - q, a + q, b + q), outline=230, width=wide)
        for k in range(26):
            if rnd.random() < .85:
                p, q = k * 2 * math.pi / 26, r * .84
                d.line([(a + math.cos(p) * (q - 9), b + math.sin(p) * (q - 9)), (a + math.cos(p) * (q + 9), b + math.sin(p) * (q + 9))], fill=230, width=9)
        for k in (-1, 0, 1):
            words(d, rnd, a - r * .42, a + r * .42, b + k * r * .26 - 7, 14, 230)

    def form(d, hand=False):
        rnd = random.Random(12)
        lines(d, "left", W, H, .008, W - .008, (.062, .074, .086), rnd, hand)
        lines(d, "right", W, H, .008, W - .008, (.020, .032, .044), rnd, hand)
        lines(d, "card_front", 2 * CW, 2 * CH, .041, 2 * CW - .005, (.0135, .0235), rnd, hand)
        if not hand:
            for name, s0, t0, s1, t1 in (("left", LEFT_FACE[0] / W, 1 - LEFT_FACE[1] / H, (LEFT_FACE[0] + FACE[0]) / W, 1 - (LEFT_FACE[1] - FACE[1]) / H),
                                         ("card_front", (CW + CARD_FACE[0]) / 2 / CW, (CH - CARD_FACE[1]) / 2 / CH, (CW + CARD_FACE[0] + FACE[0]) / 2 / CW,
                                          (CH - CARD_FACE[1] + FACE[1]) / 2 / CH)):
                (a, b), (c, e) = place(ATLAS, name, s0, t0), place(ATLAS, name, s1, t1)
                d.rectangle((a - 9, b - 9, c + 9, e + 9), outline=230, width=6)
            for name, s0, s1, t in (("left", .56, .90, .10), ("right", .11, .72, .07), ("card_front", .40, .90, .06)):
                (a, b), (c, _) = place(ATLAS, name, s0, t), place(ATLAS, name, s1, t)
                d.rectangle((a, b, c, b + 22), fill=230)
            for k in range(5):
                (a, b), (c, _) = place(ATLAS, "card_back", .10, .26 + k * .13), place(ATLAS, "card_back", .90, .26 + k * .13)
                words(d, rnd, a, c - rnd.random() * 250, b, 14, 220)

    def stamps(d):
        stamp(d, "left", .74, .30, 185, 1)
        stamp(d, "card_back", .76, .72, 120, 2)

    def cover(d):
        for t0, t1, s0, s1 in ((.20, .235, .18, .82), (.27, .29, .28, .72), (.86, .875, .30, .70)):
            (a, b), (c, e) = place(ATLAS, "front", s0, t0), place(ATLAS, "front", s1, t1)
            d.rectangle((a, b, c, e), fill=255)
        (a, b), (c, e) = place(ATLAS, "front", .07, .05), place(ATLAS, "front", .93, .95)
        d.rectangle((a, b, c, e), outline=255, width=9)
    printed, hand, stamped, gold = drawing(form), drawing(lambda d: form(d, True)), drawing(stamps), drawing(cover)
    wave = sum(np.sin((x + 26 * np.sin(y * .045 + k)) * .16 + k * 2.1 + y * .05 * (k - 1)) for k in range(3))
    guilloche = smooth(1 - np.abs(wave), .55, 1.0)
    for look, (_, colour) in LOOKS.items():
        worn = look == "worn"
        a = surface(rng, colour, patches, fibre)
        for name in ("left", "right", "card_front", "card_back"):
            mask, edge = area(ATLAS, name)
            page = mix(surface(rng, (.36, .35, .29), patches, fibre, .05), .35 * np.asarray(colour) / max(colour) + .06, guilloche * .22)
            page = mix(page, (.17, .12, .07), smooth(1 - edge / 16 + (patches - .5), .3, 1.4) * (.7 if worn else .3))
            a = np.where(mask[..., None], page, a)
        a = mix(a, .10 * np.asarray(colour) / max(colour) + .015, printed * .8)
        a = mix(a, INK, hand * .9)
        a = mix(a, (.10, .015, .05), stamped * .75 * smooth(fibre, .1, .5))
        a = mix(a, (.26, .19, .07), gold * (.35 if worn else .8) * smooth(fibre, .1, .4))
        for name in ("front", "back"):
            mask, edge = area(ATLAS, name)
            a = mix(a, (.19, .16, .12), np.where(mask, smooth(1 - edge / 11 + (patches - .5) * .9 + (fibre - .5) * .5, .5, 1.1) * (1 if worn else .5), 0))
        if worn:
            a = mix(a, (.09, .06, .035), smooth(dirt, .48, .85) * .55)
        to_paa(srgb(a), f"{work}/idcard_{look}_co.png", f"{DATA}/idcard_{look}_co.paa")
    handwriting(work, "idcard_text_1", 1, TEXT_V, 9, 81, last=.8)


def main():
    from photo import materials
    from props import rvmat, write_text
    p = prop()
    p.save()
    materials()
    write_text(DATA + "/cover.rvmat", rvmat("tools/models", None, None, 0.10, 30))
    write_model_cfg(p.name, p.cfg())
    if "--no-paint" not in sys.argv:
        from paint import work_folder
        paint(work_folder())


if __name__ == "__main__":
    main()
