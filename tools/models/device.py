#!/usr/bin/env python3
"""
Shared parts of the devices with a display, pager.py and phone.py.

The display is painted on the housing, switched off. The lit one and its text (selection "text_1") are own faces with the bone lit_<v>:
they wait below the surface and come up when "open" passes the half. So every bone has only one hide animation.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import DATA, PREFIX, SIZE, overlay, picture, rvmat, to_paa, write_text       # noqa: E402

RISE = 0.0022


def screen(lod, name, v, atlas, box, y, text_v, detail):
    """box: (x0, x1, z0, z1) of the lit part, y: the surface it comes out of."""
    x0, y0, x1, y1 = [c / SIZE for c in atlas["lit"]]
    lit, sels = (PREFIX + f"{name}_black_co.paa", PREFIX + "screen.rvmat"), {"lit_" + v}
    picture(lod, *box, y + .0003 - RISE, (x0, y0, x1, y1), lit, {"camo"} | sels)
    if detail < 3:
        m = .0012
        overlay(lod, [box[0] + m, box[1] - m], [box[2] + m * text_v, box[3] - m * text_v], lambda x, z: y + .0005 - RISE, 1, text_v,
                (PREFIX + f"{name}_text_1_ca.paa", PREFIX + "ink.rvmat"), {"text_1"} | sels)


def light_up(axes, moves, v):
    axes["rise_axis"] = ((0, 0, 0), (0, 0.01, 0))
    moves["lit_" + v] = [("rise_axis", "translation", .45, .5, RISE / 0.01)]


def materials():
    from letter import materials as paper
    paper()
    write_text(os.path.join(DATA, "plastic.rvmat"), rvmat("tools/models", None, None, 0.22, 45))
    write_text(os.path.join(DATA, "screen.rvmat"), rvmat("tools/models", None, None, 0.05, 30).replace("emmisive[] = {0,0,0,1}", "emmisive[] = {1,1,1,1}"))


LOOKS = {"black": ((.012, .012, .013), (.055, .055, .057), (.25, .25, .25), .45, 0), "grey": ((.085, .088, .092), (.17, .17, .17), (.30, .30, .30), .5, 0),
         "worn": ((.030, .031, .026), (.13, .12, .095), (.21, .20, .17), 1.3, 1)}


def paint_device(work, name, atlas, seed, worn_parts, keys, screens, holes, marks, dots=()):
    """keys: regions painted darker; screens: {region: (s0, t0, s1, t1)} of the display; dots: [(region, colour)] of coloured keys."""
    from paint import area, drawing, fractal, mix, place, smooth, srgb, surface
    rng = np.random.default_rng(seed)
    patches, fibre, dirt = fractal(rng, 6, 5), fractal(rng, 320, 2), fractal(rng, 9, 5)
    y, x = np.mgrid[0:SIZE, 0:SIZE]

    def rects(grow):
        def draw(d):
            for n, (s0, t0, s1, t1) in screens.items():
                (a, b), (c, e) = place(atlas, n, s0, t0), place(atlas, n, s1, t1)
                d.rectangle((a - grow, b - grow, c + grow, e + grow), fill=255)
        return drawing(draw)
    frame, glass, hole, mark = rects(44), rects(0), drawing(holes), drawing(marks)
    for look, (colour, bare, print_, wear, dirty) in LOOKS.items():
        a = surface(rng, colour, patches, fibre, .22)
        for n in keys:
            a = np.where(area(atlas, n)[0][..., None], surface(rng, (.022, .022, .024), patches, fibre, .2), a)
        for n, c in dots:
            a = np.where(area(atlas, n)[0][..., None], surface(rng, c, patches, fibre, .2), a)
        for n in worn_parts:
            mask, edge = area(atlas, n)
            a = mix(a, bare, np.where(mask, smooth(1 - edge / 7 + (patches - .5) * .8 + (fibre - .5) * .5, .55, 1.1) * wear * .7, 0))
        a = mix(a, print_, mark * .85 * smooth(fibre, .05, .3 + dirty * .35))
        a = mix(a, (.004, .004, .004), hole * .95)
        a = mix(a, (.010, .010, .011), frame)
        a = a * (1 - glass[..., None]) + (np.asarray((.105, .118, .080)) + .02 * smooth(np.sin((x + y) * .03), .5, 1)[..., None]) * glass[..., None]
        if dirty:
            a = mix(a, (.09, .065, .040), smooth(dirt, .48, .85) * .5)
        a = np.where(area(atlas, "lit")[0][..., None], np.asarray((.20, .33, .055)) * (.96 + .06 * patches)[..., None], a)
        to_paa(srgb(a), f"{work}/{name}_{look}_co.png", f"{DATA}/{name}_{look}_co.paa")


def paint_numbers(work, name, lines, px, pitch, left=8):
    """The text of the display without an intel text: dot matrix numbers. Saves <name>_text_1_ca."""
    from PIL import Image, ImageDraw
    from paint import digits, srgb
    img = Image.new("L", (512, 512), 0)
    for k, line in enumerate(lines):
        digits(ImageDraw.Draw(img), line, left, 6 + k * pitch, px, 235, 1)
    out = srgb(np.ones((512, 512, 3)) * (.010, .016, .006))
    out.putalpha(img)
    to_paa(out, f"{work}/{name}_text_1_ca.png", f"{DATA}/{name}_text_1_ca.paa")
