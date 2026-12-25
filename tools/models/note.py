#!/usr/bin/env python3
"""
Builds the loose note of intel_props: note.p3d, its part of model.cfg and textures.

    python tools/models/note.py [--no-paint]

Two sheets, "hide_a" / "hide_b" hide one of them:
    a: folded once, "open" (0..1) unfolds it
    b: torn from a pad, curled, lies open and can always be read
Origin in the middle on the ground, the folded sheet opens to +z.
"""

import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from letter import INK_MAT, MARGIN, PAPER_MAT, PAPER_T, SH, SHEET, SW, TEXT_H, TEXT_V, TEXT_W, folded_sheet, materials, paper    # noqa: E402
from props import DATA, PREFIX, Lod, Prop, overlay, region, sheet, to_paa, write_model_cfg                                      # noqa: E402

TEAR = random.Random(7)
RAGGED = [TEAR.uniform(-0.0075, 0.0) for _ in range(40)]


def curl(x, z):
    """The right side and the lower left corner have come up a little."""
    right = max(0.0, x / (SW / 2)) ** 3 * 0.010 * (0.55 + 0.45 * z / SH)
    corner = max(0.0, (-x / (SW / 2) - z / SH - 0.9)) ** 2 * 0.012
    return 0.0002 + right + corner + 0.0006 * (1 + math.sin(x * 70 + z * 35))


def visual(detail):
    lod = Lod()
    look, ink = (PREFIX + "note_squared_co.paa", PAPER_MAT), PREFIX + "note_text_%d_ca.paa"
    drawing = PREFIX + "note_drawing_ca.paa"
    texts = ("text_1", "text_2")
    folded_sheet(lod, 0.0002, -SH / 2, ("sheet_a", "sheet_a_top"), look, ink if detail < 3 else None, texts, drawing)
    nx, nz = {1: (26, 6), 2: (6, 3), 3: (2, 1)}[detail]
    grid = lambda a, b, n: [a + (b - a) * i / n for i in range(n + 1)]
    xs = grid(-SW / 2, SW / 2, nx)
    f = lambda n: region(SHEET, n)
    for half, z0 in (("upper", 0.0), ("lower", -SH)):
        zs = grid(z0, z0 + SH, nz)
        part = Lod()
        sheet(part, xs, zs, curl, PAPER_T, f(half + "_in"), f(half + "_out"), look, {"pages", "sheet_b"}, "x")
        if half == "upper" and detail == 1:                             # the torn edge
            for p in part.points:
                if abs(p[2] - SH) < 1e-6:
                    p[2] += RAGGED[round((p[0] + SW / 2) / SW * nx)]
        base = len(lod.points), len(lod.normals)
        lod.points += part.points
        lod.psel += part.psel
        lod.normals += part.normals
        for face in part.faces:
            face["verts"] = [[i + base[0], n + base[1], u, v] for i, n, u, v in face["verts"]]
            lod.faces.append(face)
    if detail < 3:
        clip = lambda a, b, g: [a] + [c for c in g if a + 1e-4 < c < b - 1e-4] + [b]
        above = lambda d: (lambda x, z: facet(xs, zs_all, x, z) + PAPER_T + d)
        zs_all = grid(-SH, SH, nz * 2)
        tx = clip(-TEXT_W / 2, TEXT_W / 2, xs)
        overlay(lod, tx, clip(0.002, 0.002 + TEXT_H, zs_all), above(0.00015), 1, TEXT_V, (ink % 1, INK_MAT), {"text_1", "sheet_b"})
        overlay(lod, tx, clip(-0.002 - TEXT_H, -0.002, zs_all), above(0.00015), 1, TEXT_V, (ink % 2, INK_MAT), {"text_2", "sheet_b"})
        overlay(lod, clip(-0.05, 0.05, xs), clip(-SH + MARGIN, -SH + MARGIN + 0.05, zs_all), above(0.0003), 1, 1, (drawing, INK_MAT), {"drawing", "sheet_b"})
    return lod


def facet(xs, zs, x, z):
    """Height of the flat triangles that sheet() makes of curl()."""
    a, b = next((a, b) for a, b in zip(xs, xs[1:]) if x <= b + 1e-9)
    c, e = next((c, e) for c, e in zip(zs, zs[1:]) if z <= e + 1e-9)
    s, t = (x - a) / (b - a), (z - c) / (e - c)
    ac, bc, be, ae = curl(a, c), curl(b, c), curl(b, e), curl(a, e)
    return ac + s * (bc - ac) + t * (be - bc) if s >= t else ac + s * (be - ae) + t * (ae - ac)


def prop():
    y = 0.0002 + PAPER_T + 0.0002
    return Prop("note", visual, [((-SW / 2, 0, -SH / 2), (SW / 2, 0.004, SH / 2), None)],
                {"sheet_a": "", "sheet_a_top": "sheet_a", "sheet_b": ""}, {"fold_axis": ((-0.07, y, SH / 2), (0.07, y, SH / 2))},
                {"sheet_a_top": [("fold_axis", "rotation", 0, 1, 3.07)]}, {"a": ["sheet_a", "sheet_a_top"], "b": ["sheet_b"]},
                ("pages", "text_1", "text_2", "drawing"), 0.05, (0, 0.01, 0), shadow=[])


def crossroads(d):
    """The sketch: a crossing, buildings, an arrow and a circle."""
    w = 8
    for pts in ([(120, 1500), (1500, 1100), (2500, 1180), (3960, 700)], [(120, 1680), (1480, 1290), (2500, 1370), (3960, 890)],
                [(1900, 1130), (2060, 90)], [(2090, 1140), (2230, 110)], [(1960, 1340), (1840, 1980)], [(2140, 1350), (2020, 1980)]):
        d.line(pts, fill=235, width=w * 2, joint="curve")
    for x, y, a, b in ((700, 700, 300, 200), (1120, 640, 190, 260), (2620, 1560, 420, 230), (3150, 420, 180, 180)):
        d.rectangle((x, y, x + a, y + b), outline=240, width=w * 2)
        for k in range(1, 5):
            d.line([(x + a * k / 5, y), (x, y + b * k / 5)], fill=150, width=w)
    d.ellipse((2990, 280, 3490, 760), outline=255, width=w * 3)
    d.line([(1300, 1840), (1640, 1500)], fill=255, width=w * 3)
    d.line([(1500, 1500), (1640, 1500), (1640, 1640)], fill=255, width=w * 3, joint="curve")


def paint(work):
    from PIL import Image, ImageDraw
    from paint import INK, handwriting, srgb
    stains = [(130, 300, 90), (700, 250, 120), (980, 60, 60), (250, 60, 30)]
    for look, a in {"squared": paper(410, (0.38, 0.365, 0.32), (0.10, 0.17, 0.30)), "plain": paper(420, (0.33, 0.265, 0.165), None, None, 0.6, True),
                    "blood": paper(430, (0.36, 0.33, 0.27), (0.10, 0.17, 0.30), stains, 0.7)}.items():
        to_paa(srgb(a), f"{work}/note_{look}_co.png", f"{DATA}/note_{look}_co.paa")
    handwriting(work, "note_text_1", 1, TEXT_V, 14, 21)
    handwriting(work, "note_text_2", 1, TEXT_V, 14, 22, last=0.42)
    img = Image.new("L", (4096, 2048), 0)
    crossroads(ImageDraw.Draw(img))
    out = srgb(np.ones((512, 1024, 3)) * np.asarray(INK))
    out.putalpha(img.resize((1024, 512), Image.LANCZOS).point(lambda v: int(v * 0.88)))
    to_paa(out, f"{work}/note_drawing_ca.png", f"{DATA}/note_drawing_ca.paa")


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
