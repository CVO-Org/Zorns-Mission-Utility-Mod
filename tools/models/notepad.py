#!/usr/bin/env python3
"""
Builds the field pad of intel_props (A6, opens over the top): notepad.p3d, its part of model.cfg and textures.

    python tools/models/notepad.py [--no-paint]

Two bindings, "hide_a" / "hide_b" hide one of them:
    a: wire spiral
    b: glued, with a cloth tape over the top
"open" (0..1) turns the cover over the top. Lies on its back, origin in the middle on the ground, spiral at +z.
"""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import DATA, PREFIX, SIZE, Lod, Prop, overlay, region, rvmat, slab, to_paa, write_model_cfg, write_text    # noqa: E402

SOURCE = "tools/models/notepad.py"
W, H, CARD, STACK = 0.105, 0.148, 0.0010, 0.0050
T = STACK + 2 * CARD + 0.0002
RING_Z, RING_Y, RING_R = 0.0715, 0.0050, 0.0046
TAPE_Z = 0.0600
TEXT = (-0.043, 0.043, -0.067, 0.058)                           # x, z
TEXT_U = (TEXT[1] - TEXT[0]) / (TEXT[3] - TEXT[2])
COVER = dict(front=(8, 8, 444, 622), inside=(452, 8, 888, 622), tape=(8, 630, 444, 700), wire=(452, 630, 520, 698))
PAGE = dict(page=(8, 8, 444, 622), edge=(452, 8, 512, 622))
INK_MAT, PAPER_MAT, METAL_MAT = PREFIX + "ink.rvmat", PREFIX + "paper.rvmat", PREFIX + "metal.rvmat"


def ring(lod, x, segments, sides, look, sels):
    """A wire ring around the top edge, in the plane of y and z."""
    wire, f = 0.00045, region(COVER, "wire")
    at = lambda i, k: (math.cos(2 * math.pi * i / segments), math.sin(2 * math.pi * i / segments), math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides))

    def corner(i, k):
        c, s, a, b = at(i, k)
        r = RING_R - wire + wire * a
        return (x + wire * b + 0.0010 * i / segments, RING_Y + r * s, RING_Z + r * c), (b, a * s, a * c)
    for i in range(segments):
        for k in range(sides):
            q = [corner(i, k), corner(i + 1, k), corner(i + 1, k + 1), corner(i, k + 1)]
            lod.face([p for p, _ in q], [n for _, n in q], [f(.2, .2), f(.8, .2), f(.8, .8), f(.2, .8)], *look, sels)


def visual(detail):
    lod = Lod()
    card, pages, metal = (PREFIX + "notepad_olive_co.paa", PAPER_MAT), (PREFIX + "notepad_pages_co.paa", PAPER_MAT), (PREFIX + "notepad_olive_co.paa", METAL_MAT)
    f, p = lambda n: region(COVER, n), lambda n: region(PAGE, n)
    corner, x, z = {1: 3, 2: 1, 3: 1}[detail], W / 2, H / 2
    slab(lod, -x, x, -z, z, 0, CARD, 0.004, corner, 0, f("inside"), f("front"), f("inside"), card, {"camo"})
    slab(lod, -x + .0005, x - .0005, -z + .0005, z - .0005, CARD, CARD + STACK, 0.004, corner, 0, p("page"), p("page"), p("edge"), pages, {"pages"})
    y = CARD + STACK + 0.0002
    # the inside must read right when the cover lies behind the pad: that is no text, so the mirrored lower side will do
    slab(lod, -x, x, -z, z, y, y + CARD, 0.004, corner, 0, f("front"), f("inside"), f("front"), card, {"camo", "cover_a"})
    slab(lod, -x, x, -z, TAPE_Z, y, y + CARD, 0.004, corner, 0, f("front"), f("inside"), f("front"), card, {"camo", "cover_b"})
    sels = {"camo", "tape"}
    lod.box((-x - .0002, 0.0001, TAPE_Z - 0.003), (x + .0002, T + 0.0005, z + 0.0005), *card, sels,
            lambda ax, px, py, pz: f("tape")((px + x) / W, min(1, max(0, (z - pz + (T - py) * (ax == 2)) / 0.02))))
    if detail < 3:
        for i in range(13):
            ring(lod, -x + 0.008 + i * (W - 0.016) / 12 - 0.0005, *{1: (12, 5), 2: (5, 3)}[detail], metal, {"camo", "spiral"})
        ink, top = PREFIX + "notepad_%s_ca.paa", CARD + STACK
        overlay(lod, TEXT[:2], TEXT[2:], lambda a, b: top + 0.00008, TEXT_U, 1, (ink % "text_1", INK_MAT), {"text_1"})
        overlay(lod, TEXT[:2], (TEXT[2], TEXT[2] + 0.043), lambda a, b: top + 0.00014, 1, 1, (ink % "drawing", INK_MAT), {"drawing"})
    return lod


def prop():
    axis = lambda y, z: ((-0.05, y, z), (0.05, y, z))
    return Prop("notepad", visual, [((-W / 2, 0, -H / 2), (W / 2, T, H / 2), None)], {"cover_a": "", "cover_b": "", "tape": "", "spiral": ""},
                {"spiral_axis": axis(T / 2, H / 2 + 0.0010), "tape_axis": axis(T + 0.0006, TAPE_Z)},
                {"cover_a": [("spiral_axis", "rotation", 0, 1, math.pi)], "cover_b": [("tape_axis", "rotation", 0, 1, 3.19)]},
                {"a": ["cover_a", "spiral"], "b": ["cover_b", "tape"]}, ("camo", "pages", "text_1", "drawing"), 0.15, (0, 0.012, 0))


def paint(work):
    from PIL import Image, ImageDraw
    from paint import DRIED, INK, drawing, fractal, handwriting, mix, smooth, splatter, srgb
    rng = np.random.default_rng(510)
    patches, fibre, dirt = fractal(rng, 6, 5), fractal(rng, 280, 3), fractal(rng, 9, 5)
    y, x = np.mgrid[0:SIZE, 0:SIZE]

    def box(atlas, name):
        x0, y0, x1, y1 = atlas[name]
        return ((x >= x0 - 4) & (x < x1 + 4) & (y >= y0 - 4) & (y < y1 + 4)), np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y))

    def printed(d):                                                     # frame, bars and dotted lines instead of letters
        x0, y0, x1, y1 = [c * 4 for c in COVER["front"]]
        d.rectangle((x0 + 130, y0 + 330, x1 - 130, y1 - 130), outline=255, width=12)
        d.rectangle((x0 + 330, y0 + 480, x1 - 330, y0 + 570), fill=255)
        d.rectangle((x0 + 500, y0 + 630, x1 - 500, y0 + 670), fill=230)
        for k in range(5):
            ly = y0 + 1180 + k * 190
            d.rectangle((x0 + 230, ly - 46, x0 + 230 + (300, 220, 340, 260, 200)[k], ly - 12), fill=220)
            for lx in range(x0 + 620, x1 - 230, 26):
                d.ellipse((lx, ly - 14, lx + 9, ly - 5), fill=230)

    def names(d):                                                       # filled in by hand
        import random
        from paint import scribble
        x0, y0, x1, y1 = [c * 4 for c in COVER["front"]]
        for k in (0, 1, 3):
            scribble(d, random.Random(k + 4), x0 + 650, y0 + 1165 + k * 190, x1 - 260, 34)
    printing, filled = drawing(printed), drawing(names)
    b, edge = box(COVER, "front")
    for look, (card, inside, tape, worn) in {"olive": ((0.060, 0.072, 0.032), (0.17, 0.155, 0.105), (0.018, 0.022, 0.014), .5),
                                             "sand": ((0.235, 0.175, 0.095), (0.26, 0.225, 0.155), (0.055, 0.035, 0.020), .5),
                                             "worn": ((0.075, 0.080, 0.045), (0.17, 0.145, 0.095), (0.020, 0.020, 0.016), 1.25)}.items():
        a = np.ones((SIZE, SIZE, 3)) * np.asarray(card)
        for name, colour in (("inside", inside), ("tape", tape)):
            a[box(COVER, name)[0]] = colour
        a *= (0.80 + 0.25 * patches + 0.30 * (fibre - 0.5))[..., None]
        a = mix(a, (0.010, 0.011, 0.009), printing * 0.8 * smooth(fibre, 0.1, 0.4))
        a = mix(a, INK, filled * 0.85)
        a = mix(a, np.asarray(inside) * 1.1, np.where(b, smooth(1 - edge / 13 + (patches - .5) * .9 + (fibre - .5) * .6, .5, 1.1) * worn * .75, 0))
        weave = 0.75 + 0.25 * np.sin(x * 1.7) * np.sin(y * 1.7)
        a = np.where(box(COVER, "tape")[0][..., None], a * weave[..., None], a)
        if look == "worn":
            a = mix(a, (0.085, 0.058, 0.032), smooth(dirt, .50, .78) * 0.75)
        a[box(COVER, "wire")[0]] = (0.17, 0.17, 0.165)
        to_paa(srgb(a), f"{work}/notepad_{look}_co.png", f"{DATA}/notepad_{look}_co.paa")

    paper = (0.33, 0.325, 0.245)
    a = np.ones((SIZE, SIZE, 3)) * np.asarray(paper) * (0.88 + 0.18 * patches + 0.08 * (fibre - 0.5))[..., None]
    b, edge = box(PAGE, "page")
    near = lambda c: np.abs((c + 10.38) % 20.76 - 10.38)
    a = mix(a, (0.10, 0.17, 0.12), np.clip(1.3 - np.minimum(near(x - 8), near(y - 8)), 0, 1) * b * 0.28)
    a = mix(a, np.asarray(paper) * (.6, .5, .36), np.where(b, smooth(1 - edge / 24 + (patches - .5), .3, 1.4) * .4, 0))
    b, _ = box(PAGE, "edge")
    a = np.where(b[..., None], np.asarray(paper) * (0.55 + 0.5 * rng.random(SIZE))[:, None, None], a)
    to_paa(srgb(a), f"{work}/notepad_pages_co.png", f"{DATA}/notepad_pages_co.paa")
    a = mix(a, (0.13, 0.09, 0.045), smooth(dirt, .52, .85) * 0.6)
    a = mix(a, DRIED, np.clip(splatter(np.random.default_rng(511), [(400, 560, 100), (60, 90, 45)]) * 0.86, 0, 1))
    to_paa(srgb(a), f"{work}/notepad_pages_worn_co.png", f"{DATA}/notepad_pages_worn_co.paa")

    handwriting(work, "notepad_text_1", TEXT_U, 1, 16, 31, last=0.62, size=1024)
    img = Image.new("L", (4096, 2048), 0)
    d = ImageDraw.Draw(img)                                             # contour lines, a route and its points
    for k in range(4):
        d.polygon([(1250 + math.cos(t / 24 * math.tau) * (1050 - k * 230) * (1 + .13 * math.sin(t * .8 + k * .3)),
                    980 + math.sin(t / 24 * math.tau) * (820 - k * 190) * (1 + .10 * math.cos(t * 1.1))) for t in range(24)], outline=200, width=14)
    route = [(300, 1880), (900, 1650), (1500, 1720), (2300, 1500), (2700, 1050), (3200, 900), (3700, 420)]
    d.line(route, fill=250, width=24, joint="curve")
    for i, (px, py) in enumerate(route[1:-1:2]):
        d.ellipse((px - 70, py - 70, px + 70, py + 70), outline=255, width=24)
        for t in range(i + 1):
            d.line([(px + 110 + t * 50, py - 150), (px + 110 + t * 50, py - 50)], fill=255, width=20)
    px, py = route[-1]
    d.line([(px - 90, py - 90), (px + 90, py + 90)], fill=255, width=32)
    d.line([(px - 90, py + 90), (px + 90, py - 90)], fill=255, width=32)
    out = srgb(np.ones((512, 1024, 3)) * np.asarray(INK))
    out.putalpha(img.resize((1024, 512), Image.LANCZOS).point(lambda v: int(v * 0.88)))
    to_paa(out, f"{work}/notepad_drawing_ca.png", f"{DATA}/notepad_drawing_ca.paa")


def main():
    p = prop()
    p.save()
    write_text(os.path.join(DATA, "metal.rvmat"), rvmat("tools/models", None, None, 0.6, 90))
    write_model_cfg(p.name, p.cfg())
    if "--no-paint" not in sys.argv:
        from paint import work_folder
        paint(work_folder())


if __name__ == "__main__":
    main()
