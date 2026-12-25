#!/usr/bin/env python3
"""
Builds the clipboard of intel_props (A4): clipboard.p3d, its part of model.cfg and textures.

    python tools/models/clipboard.py [--no-paint]

Two boards, "hide_a" / "hide_b" hide one of them:
    a: thin board
    b: metal form box
"open" (0..1) turns the printed form on top over the clip, the page below is for the text.
Origin in the middle on the ground, clip at +z.
"""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import DATA, PREFIX, SIZE, Lod, Prop, block, overlay, region, rvmat, sheet, slab, to_paa, write_model_cfg, write_text    # noqa: E402

SOURCE = "tools/models/clipboard.py"
BOARDS = {"a": (0.230, 0.322, 0.0032, 0.010), "b": (0.236, 0.328, 0.026, 0.005)}        # w, h, thickness, corner
PW, PZ0, PZ1, STACK, PAPER_T = 0.210, -0.153, 0.144, 0.0022, 0.0003
AXIS_Z = 0.118
TEXT = (-0.090, 0.090, -0.142, 0.108)
TEXT_U = (TEXT[1] - TEXT[0]) / (TEXT[3] - TEXT[2])
BOARD = dict(a=(8, 8, 508, 708), b=(516, 8, 1016, 708), side=(8, 716, 508, 766), clip=(516, 716, 816, 906), under=(8, 774, 508, 1016))
PAGES = dict(page=(8, 8, 512, 721), form=(520, 8, 1016, 710), edge=(8, 730, 512, 760), back=(520, 730, 1016, 1016))
INK_MAT, PAPER_MAT, METAL_MAT, BOARD_MAT = (PREFIX + n + ".rvmat" for n in ("ink", "paper", "metal", "plastic"))


def visual(detail):
    lod = Lod()
    board, metal = (PREFIX + "clipboard_brown_co.paa", BOARD_MAT), (PREFIX + "clipboard_brown_co.paa", METAL_MAT)
    pages = (PREFIX + "clipboard_pages_co.paa", PAPER_MAT)
    f, p = lambda n: region(BOARD, n), lambda n: region(PAGES, n)
    corner = {1: 4, 2: 2, 3: 1}[detail]
    for v, (w, h, y, r) in BOARDS.items():
        x, z, sels = w / 2, h / 2, {"camo", "board_" + v}
        slab(lod, -x, x, -z, z, 0, y, r, corner, 0.0006 if detail == 1 else 0, f(v), f("under"), f("side"), board, sels)
        # the stack, slightly out of line, and the form on top, which ends under the clip
        slab(lod, -PW / 2, PW / 2, PZ0, PZ1, y, y + STACK, 0.0005, 1, 0, p("page"), p("page"), p("edge"), pages, {"pages", "board_" + v})
        n = {1: 6, 2: 3, 3: 1}[detail]
        zs = [PZ0 + 0.0015 + (AXIS_Z - PZ0 - 0.0015) * i / n for i in range(n + 1)]
        lift = lambda a, b, y=y: y + STACK + 0.0004 + 0.0045 * max(0, (0.02 - b) / 0.17) ** 2 * (0.6 + a / PW)
        sheet(lod, [-PW / 2 - 0.001, 0, PW / 2 - 0.001], zs, lift, PAPER_T, p("form"), p("back"), pages, {"pages", "form_" + v})
        c = lambda ax, a, b, d: f("clip")((a + 0.06) / 0.12, (0.162 - d) / 0.044)
        sels = {"camo", "clip_" + v}
        lod.box((-0.058, y + 0.0002, 0.120), (0.058, y + STACK + 0.0016, 0.159), *metal, sels, c)
        lod.box((-0.050, y + STACK + 0.0016, 0.126), (0.050, y + STACK + 0.0042, 0.144), *metal, sels, c)
        if detail == 1:
            lod.box((-0.022, y + STACK + 0.0042, 0.130), (0.022, y + STACK + 0.0062, 0.139), *metal, sels, c)
            for side in (-1, 1):
                lod.box((side * 0.042 - 0.004, y + STACK + 0.0016, 0.148), (side * 0.042 + 0.004, y + STACK + 0.0030, 0.156), *metal, sels, c)
        if detail < 3:
            ink, top = PREFIX + "clipboard_%s_ca.paa", y + STACK
            overlay(lod, TEXT[:2], TEXT[2:], lambda a, b: top + 0.0001, TEXT_U, 1, (ink % "text_1", INK_MAT), {"text_1", "board_" + v})
            overlay(lod, TEXT[:2], (TEXT[2], TEXT[2] + 0.09), lambda a, b: top + 0.0002, 1, 1, (ink % "drawing", INK_MAT), {"drawing", "board_" + v})
    return lod


def prop():
    axes, moves = {}, {}
    for v, more in (("a", 0.040), ("b", 0.075)):
        y = BOARDS[v][2] + STACK + 0.0055
        axes[f"form_{v}_axis"] = ((-0.1, y, AXIS_Z), (0.1, y, AXIS_Z))
        moves["form_" + v] = [(f"form_{v}_axis", "rotation", 0, 1, math.pi + more)]
    w, h, _, _ = BOARDS["a"]
    return Prop("clipboard", visual, [((-w / 2, 0, -h / 2), (w / 2, 0.008, h / 2), None)],
                {k + v: "" for k in ("board_", "clip_", "form_") for v in "ab"}, axes, moves,
                {v: ["board_" + v, "clip_" + v, "form_" + v] for v in "ab"}, ("camo", "pages", "text_1", "drawing"), 0.4, (0, 0.03, 0),
                shadow=[block(w, h, .0008, y - .0008, "board_" + v) for v, (w, h, y, _) in BOARDS.items()])


def paint(work):
    import random
    from PIL import Image, ImageDraw
    from paint import DRIED, INK, drawing, fractal, handwriting, mix, scribble, smooth, splatter, srgb
    rng = np.random.default_rng(610)
    patches, fibre, dirt = fractal(rng, 6, 5), fractal(rng, 300, 3), fractal(rng, 9, 5)
    scratch = drawing(lambda d: [d.line([(a, b), (a + c, b + e)], fill=int(f), width=4) for a, b, c, e, f in zip(
        rng.integers(0, 4096, 90), rng.integers(0, 2900, 90), rng.integers(-220, 220, 90), rng.integers(-220, 220, 90), rng.integers(60, 220, 90))])
    y, x = np.mgrid[0:SIZE, 0:SIZE]

    def box(atlas, name):
        x0, y0, x1, y1 = atlas[name]
        return ((x >= x0 - 4) & (x < x1 + 4) & (y >= y0 - 4) & (y < y1 + 4)), np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y))
    for look, (colour, bare, speckle) in {"brown": ((0.105, 0.052, 0.022), (0.21, 0.125, 0.065), 0.9), "olive": ((0.040, 0.048, 0.024), (0.15, 0.15, 0.13), 0.25),
                                          "black": ((0.013, 0.013, 0.014), (0.10, 0.10, 0.10), 0.25)}.items():
        a = np.ones((SIZE, SIZE, 3)) * np.asarray(colour) * (0.80 + 0.25 * patches + speckle * (fibre - 0.5))[..., None]
        for name in ("a", "b"):
            b, edge = box(BOARD, name)
            a = mix(a, bare, np.where(b, smooth(1 - edge / 9 + (patches - .5) * .8 + (fibre - .5) * .7, .5, 1.1) * .8, 0))
        a = mix(a, bare, scratch * 0.45)
        a = mix(a, (0.09, 0.065, 0.040), smooth(dirt, .55, .9) * 0.35)
        b, edge = box(BOARD, "clip")
        steel = np.asarray((0.16, 0.16, 0.155)) * (0.75 + 0.35 * patches + 0.18 * np.sin(y * 2.4) * (fibre - .3))[..., None]
        steel = mix(steel, (0.085, 0.036, 0.015), smooth(dirt, .58, .82) * 0.6)
        a = np.where(b[..., None], steel, a)
        to_paa(srgb(a), f"{work}/clipboard_{look}_co.png", f"{DATA}/clipboard_{look}_co.paa")

    def form(d):                                                        # a printed form; short bars instead of words
        rnd = random.Random(12)
        x0, y0, x1, y1 = [c * 4 for c in PAGES["form"]]
        l, r = x0 + 150, x1 - 150

        def words(a, b, py, h):
            while a < b - 40:
                n = rnd.randint(30, 130)
                d.rectangle((a, py, min(a + n, b), py + h), fill=200)
                a += n + 22
        words(l + 380, r - 380, y0 + 330, 40)
        words(l + 560, r - 560, y0 + 400, 22)
        for k in range(3):                                              # boxes on top
            for m in range(2):
                bx, by = l + m * (r - l) / 2, y0 + 500 + k * 130
                d.rectangle((bx, by, bx + (r - l) / 2, by + 130), outline=235, width=7)
                words(bx + 20, bx + 220, by + 16, 18)
        top, rows, cols = y0 + 1000, 14, [0, .10, .52, .68, .84, 1]
        d.rectangle((l, top, r, top + 80), fill=90, outline=235, width=7)
        for k in range(rows + 1):
            d.line([(l, top + 80 + k * 88), (r, top + 80 + k * 88)], fill=220, width=5)
        for c in cols:
            d.line([(l + c * (r - l), top), (l + c * (r - l), top + 80 + rows * 88)], fill=220, width=5)
        words(l, l + 420, y1 - 330, 18)
        d.line([(l, y1 - 350), (l + 560, y1 - 350)], fill=220, width=5)

    def entries(d):                                                     # filled in by hand
        rnd = random.Random(13)
        x0, y0, x1, y1 = [c * 4 for c in PAGES["form"]]
        l, w = x0 + 150, x1 - x0 - 300
        for k in range(3):
            for m in range(2):
                scribble(d, rnd, l + m * w / 2 + 250, y0 + 600 + k * 130, l + (m + 1) * w / 2 - 30, 26)
        for k in range(9):
            for a, b in ((.115, .50), (.535, .67), (.695, .83)):
                if rnd.random() < .85:
                    scribble(d, rnd, l + a * w, y0 + 1000 + 80 + k * 88 + 66, l + b * w, 24)
        scribble(d, rnd, l + 60, y1 - 380, l + 560, 46)
    printed, written = drawing(form), drawing(entries)
    paper = (0.375, 0.36, 0.305)
    a = np.ones((SIZE, SIZE, 3)) * np.asarray(paper) * (0.90 + 0.15 * patches + 0.07 * (fibre - 0.5))[..., None]
    for name in ("page", "form"):
        b, edge = box(PAGES, name)
        a = mix(a, np.asarray(paper) * (.62, .52, .38), np.where(b, smooth(1 - edge / 20 + (patches - .5), .35, 1.4) * .4, 0))
    a = mix(a, (0.02, 0.02, 0.02), printed * 0.8)
    a = mix(a, INK, written * 0.88)
    b, _ = box(PAGES, "edge")
    a = np.where(b[..., None], np.asarray(paper) * (0.5 + 0.5 * rng.random(SIZE))[:, None, None], a)
    to_paa(srgb(a), f"{work}/clipboard_pages_co.png", f"{DATA}/clipboard_pages_co.paa")
    a = mix(a, (0.15, 0.105, 0.055), smooth(dirt, .5, .85) * 0.5)
    a = mix(a, DRIED, np.clip(splatter(np.random.default_rng(611), [(90, 620, 90), (420, 200, 60), (900, 560, 130), (600, 120, 50)]) * 0.86, 0, 1))
    to_paa(srgb(a), f"{work}/clipboard_pages_blood_co.png", f"{DATA}/clipboard_pages_blood_co.paa")

    handwriting(work, "clipboard_text_1", TEXT_U, 1, 24, 41, last=0.60, size=1024)
    img = Image.new("L", (4096, 2048), 0)
    d = ImageDraw.Draw(img)                                             # a compound: wall, buildings, towers, gate
    d.line([(1900, 1750), (700, 1750), (560, 420), (3300, 260), (3420, 1750), (2260, 1750)], fill=245, width=26, joint="curve")
    for bx, by, bw, bh in ((980, 640, 560, 380), (1900, 520, 420, 620), (2700, 900, 380, 460), (1150, 1280, 420, 260)):
        d.rectangle((bx, by, bx + bw, by + bh), outline=240, width=18)
        for k in range(1, 7):
            d.line([(bx + bw * k / 7, by), (bx, by + bh * k / 7)], fill=150, width=9)
    for px, py in ((560, 420), (3300, 260), (700, 1750), (3420, 1750)):
        d.ellipse((px - 85, py - 85, px + 85, py + 85), outline=255, width=22)
    d.line([(2080, 2020), (2080, 1500)], fill=255, width=26)
    d.line([(1980, 1620), (2080, 1490), (2180, 1620)], fill=255, width=26, joint="curve")
    out = srgb(np.ones((512, 1024, 3)) * np.asarray(INK))
    out.putalpha(img.resize((1024, 512), Image.LANCZOS).point(lambda v: int(v * 0.88)))
    to_paa(out, f"{work}/clipboard_drawing_ca.png", f"{DATA}/clipboard_drawing_ca.paa")


def main():
    p = prop()
    p.save()
    write_text(os.path.join(DATA, "metal.rvmat"), rvmat("tools/models", None, None, 0.6, 90))
    write_text(os.path.join(DATA, "plastic.rvmat"), rvmat("tools/models", None, None, 0.22, 45))
    write_model_cfg(p.name, p.cfg())
    if "--no-paint" not in sys.argv:
        from paint import work_folder
        paint(work_folder())


if __name__ == "__main__":
    main()
