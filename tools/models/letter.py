#!/usr/bin/env python3
"""
Builds the letter of intel_props: letter.p3d, its part of model.cfg, materials and textures.

    python tools/models/letter.py [--no-paint]

Two envelopes, "hide_a" / "hide_b" hide one of them; both hold the same sheet (A5, folded once):
    a: C6 with a pointed flap
    b: long envelope with a straight flap
"open" (0..1) turns the flap over, pulls the sheet out and unfolds it.
Lies with the flap up, origin in the middle on the ground, the flap opens to +z.
"""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import DATA, PREFIX, Lod, Prop, fire_rvmat, overlay, region, rvmat, sheet, slab, to_paa, write_model_cfg, write_text  # noqa: E402

SOURCE = "tools/models/letter.py"
SW, SH, PAPER_T = 0.148, 0.105, 0.0003                          # half of the sheet
MARGIN = 0.010
TEXT_W, TEXT_H = SW - 2 * MARGIN, SH - 0.012
TEXT_V = TEXT_H / TEXT_W
ENVELOPES = {"a": (0.162, 0.114, [(-1, 0), (-0.93, 0.08), (-0.10, 0.98), (0.10, 0.98), (0.93, 0.08), (1, 0)], 0.066),
             "b": (0.220, 0.110, [(-1, 0), (-0.95, 0.85), (-0.91, 1), (0.91, 1), (0.95, 0.85), (1, 0)], 0.038)}     # w, h, flap, depth
ENV = dict(front_a=(8, 8, 656, 464), front_b=(8, 472, 888, 912), flap_a=(664, 8, 1016, 152), flap_b=(664, 160, 1016, 222), inside=(664, 230, 1016, 464))
SHEET = dict(upper_in=(8, 8, 504, 360), lower_in=(520, 8, 1016, 360), upper_out=(8, 376, 504, 728), lower_out=(520, 376, 1016, 728))


def folded_sheet(lod, y, z0, bones, look, ink, texts, drawing=None):
    """A sheet folded in the middle, open edge towards -z. bones: of the lower and the upper half. Returns the axis height."""
    f = lambda n: region(SHEET, n)
    z1, xs, lift = z0 + SH, [-SW / 2, SW / 2], 0.0004
    low, up = lambda x, z: y, lambda x, z: y + PAPER_T + lift
    sheet(lod, xs, [z0, z1], low, PAPER_T, f("lower_in"), f("lower_out"), look, {"pages", bones[0]})
    sheet(lod, xs, [z0, z1], up, PAPER_T, f("upper_out"), f("upper_in"), look, {"pages", bones[1]})
    if ink:
        tx = [-TEXT_W / 2, TEXT_W / 2]
        overlay(lod, tx, [z0 + MARGIN, z0 + MARGIN + TEXT_H], lambda x, z: up(x, z) - 0.0001, 1, TEXT_V, (ink % 1, INK_MAT), {texts[0], bones[1]}, True)
        overlay(lod, tx, [z1 - 0.002 - TEXT_H, z1 - 0.002], lambda x, z: y + PAPER_T + 0.0001, 1, TEXT_V, (ink % 2, INK_MAT), {texts[1], bones[0]})
        if drawing:
            overlay(lod, [-0.05, 0.05], [z0 + MARGIN, z0 + MARGIN + 0.05], lambda x, z: y + PAPER_T + 0.0002, 1, 1, (drawing, INK_MAT), {"drawing", bones[0]})
    return y + PAPER_T + lift / 2


INK_MAT, PAPER_MAT = PREFIX + "ink.rvmat", PREFIX + "paper.rvmat"
BODY_T, WALL = 0.0032, 0.0004
SHEET_Y = 0.0010


def visual(detail):
    lod = Lod()
    env, pages = (PREFIX + "letter_white_co.paa", PAPER_MAT), (PREFIX + "letter_pages_co.paa", PAPER_MAT)
    f = lambda n: region(ENV, n)
    for v, (w, h, flap, depth) in ENVELOPES.items():
        sels, x, z = {"camo", "envelope_" + v}, w / 2, h / 2
        for y0, y1, top in ((0, WALL, "inside"), (BODY_T - WALL, BODY_T, "front_" + v)):
            slab(lod, -x, x, -z, z, y0, y1, 0.0015, 2 if detail == 1 else 1, 0, f(top), f("inside"), f("inside"), env, sels)
        for (xa, za), (xb, zb), n in (((-x, -z), (x, -z), (0, 0, -1)), ((-x, -z), (-x, z), (-1, 0, 0)), ((x, -z), (x, z), (1, 0, 0))):
            i = 0.0012
            q = [(xa * (1 - i / x) if xa else 0, za * (1 - i / z)), (xb * (1 - i / x), zb * (1 - i / z))]
            lod.face([(q[0][0], WALL, q[0][1]), (q[1][0], WALL, q[1][1]), (q[1][0], BODY_T - WALL, q[1][1]), (q[0][0], BODY_T - WALL, q[0][1])],
                     n, [f("inside")(s, t) for s, t in ((0, 1), (1, 1), (1, .97), (0, .97))], *env, sels)
        sels = {"camo", "flap_" + v}
        for y, ny, name in ((BODY_T + 0.0004, 1, "flap_" + v), (BODY_T + 0.0001, -1, "inside")):
            pts = [(px * x, y, z - pz * depth) for px, pz in flap]
            lod.fan(pts, (0, ny, 0), [f(name)((px + 1) / 2, pz) for px, pz in flap], *env, sels)
    folded_sheet(lod, SHEET_Y, -SH / 2, ("sheet", "sheet_top"), pages, PREFIX + "letter_text_%d_ca.paa" if detail < 3 else None, ("text_1", "text_2"))
    return lod


def prop():
    pi, hinge = math.pi, (BODY_T + 0.0004 + 0.0002) / 2
    axes = {"flap_a_axis": ((-0.08, hinge, 0.057), (0.08, hinge, 0.057)), "flap_b_axis": ((-0.08, hinge, 0.055), (0.08, hinge, 0.055)),
            "slide_axis": ((0, 0, 0), (0, 0, 0.1)),
            "fold_axis": ((-0.07, SHEET_Y + PAPER_T + 0.0002, SH / 2), (0.07, SHEET_Y + PAPER_T + 0.0002, SH / 2))}
    moves = {"flap_a": [("flap_a_axis", "rotation", 0, .35, pi)], "flap_b": [("flap_b_axis", "rotation", 0, .35, pi)],
             "sheet": [("slide_axis", "translation", .30, .65, 0.96)], "sheet_top": [("fold_axis", "rotation", .62, 1, 3.09)]}
    bones = {"sheet": "", "sheet_top": "sheet", "flap_a": "", "flap_b": "", "envelope_a": "", "envelope_b": ""}
    return Prop("letter", visual, [((-0.081, 0, -0.057), (0.081, 0.006, 0.057), None)], bones, axes, moves,
                {"a": ["envelope_a", "flap_a"], "b": ["envelope_b", "flap_b"]}, ("camo", "pages", "text_1", "text_2"), 0.1, (0, 0.01, 0), shadow=[])


# ---------- textures ----------

def paper(seed, colour, grid=None, stains=None, dirt=0.35, tea=False):
    """A folded sheet in the atlas SHEET: creases at the fold, darker edges. grid: colour of squares."""
    from paint import DRIED, SIZE, fractal, mix, smooth, splatter
    rng = np.random.default_rng(seed)
    patches, fibre = fractal(rng, 5, 5), fractal(rng, 300, 2)
    a = np.ones((SIZE, SIZE, 3)) * np.asarray(colour) * (0.88 + 0.18 * patches + 0.08 * (fibre - 0.5))[..., None]
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    for name, (x0, y0, x1, y1) in SHEET.items():
        box = (x >= x0 - 4) & (x < x1 + 4) & (y >= y0 - 4) & (y < y1 + 4)
        fold = np.abs(y - {"upper_in": y1, "lower_in": y0, "upper_out": y0, "lower_out": y0}[name])
        outer = np.minimum(np.minimum(x - x0, x1 - x), (y - y0) if name == "upper_in" else (y1 - y))
        shade = np.where(box, smooth(1 - outer / 26 + (patches - .5), .3, 1.4) * dirt, 0)
        a = mix(a, np.asarray(colour) * (.6, .48, .34), shade)
        if grid:
            step = 16.76                                                # 5 mm
            near = lambda c: np.abs((c + step / 2) % step - step / 2)    # distance to the next line, so all are equally strong
            a = mix(a, grid, np.clip(1.3 - np.minimum(near(x - x0), near(y - y0)), 0, 1) * box * 0.30)
        a = np.where(box[..., None], a * (1 - 0.35 * np.exp(-fold / 2.0) - 0.10 * np.exp(-fold / 9.0))[..., None], a)
    if tea:
        r = np.hypot(x - 860, y - 120)
        a = mix(a, (0.12, 0.065, 0.025), np.exp(-((r - 78) / 3.0) ** 2) * (0.35 + 0.65 * smooth(patches, 0.3, 0.7)) * 0.45)
    if stains:
        a = mix(a, DRIED, np.clip(splatter(np.random.default_rng(seed + 1), stains) * 0.86, 0, 1))
    return a


def paint(work):
    from PIL import ImageDraw
    from paint import SIZE, drawing, fractal, handwriting, mix, smooth, srgb
    rng = np.random.default_rng(311)
    patches, fibre = fractal(rng, 6, 5), fractal(rng, 260, 3)
    y, x = np.mgrid[0:SIZE, 0:SIZE]

    def seams(d):
        x0, y0, x1, y1 = [c * 4 for c in ENV["front_a"]]
        for side in (x0, x1):
            d.line([(side, y1), ((x0 + x1) / 2, y0 + 1010)], fill=255, width=7)
        x0, y0, x1, y1 = [c * 4 for c in ENV["front_b"]]
        for side in (x0 + 90, x1 - 90):
            d.line([(side, y0), (side, y1)], fill=255, width=7)
        d.line([(x0, y1 - 150), (x1, y1 - 150)], fill=255, width=7)

    def postmark(d):                                                    # rings and waves, no letters
        for name, cx, cy, sx, sy in (("flap_a", 0.5, 0.40, 1, 1), ("flap_b", 0.80, 0.5, 0.75, 0.75)):
            x0, y0, x1, y1 = [c * 4 for c in ENV[name]]
            px, py = x0 + cx * (x1 - x0), y0 + cy * (y1 - y0)
            for r in (150, 100):
                d.ellipse((px - r * sx, py - r * sy, px + r * sx, py + r * sy), outline=230, width=9)
            for k in range(-2, 3):
                d.line([(px - 330 + t * 9, py + k * 34 + 12 * math.sin(t / 3.2)) for t in range(20)], fill=200, width=8)
    seam, mark = drawing(seams), drawing(postmark)
    looks = {"white": ((0.40, 0.385, 0.34), False), "kraft": ((0.205, 0.125, 0.060), False), "airmail": ((0.36, 0.375, 0.40), True)}
    for look, (colour, stripes) in looks.items():
        a = np.ones((SIZE, SIZE, 3)) * np.asarray(colour) * (0.84 + 0.2 * patches + (0.35 if look == "kraft" else 0.12) * (fibre - 0.5))[..., None]
        for name, (x0, y0, x1, y1) in ENV.items():
            box = (x >= x0 - 4) & (x < x1 + 4) & (y >= y0 - 4) & (y < y1 + 4)
            edge = np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y))
            if name.startswith("flap"):                                 # the hinge
                a = np.where(box[..., None], a * (1 - 0.30 * np.exp(-np.abs(y - y0) / 2.5))[..., None], a)
                continue
            a = mix(a, np.asarray(colour) * (.55, .45, .35), np.where(box, smooth(1 - edge / 22 + (patches - .5), .35, 1.4) * .5, 0))
            if stripes and name.startswith("front"):
                band, phase = box & (edge < 17), ((x + y) // 24) % 4
                a = mix(a, (0.33, 0.022, 0.022), (band & (phase == 0)) * 0.85)
                a = mix(a, (0.020, 0.045, 0.22), (band & (phase == 2)) * 0.85)
        a = a * (1 - 0.28 * seam)[..., None]
        a = mix(a, (0.02, 0.018, 0.022), mark * (0.35 + 0.5 * fibre))
        to_paa(srgb(a), f"{work}/letter_{look}_co.png", f"{DATA}/letter_{look}_co.paa")
    to_paa(srgb(paper(320, (0.37, 0.345, 0.285))), f"{work}/letter_pages_co.png", f"{DATA}/letter_pages_co.paa")
    handwriting(work, "letter_text_1", 1, TEXT_V, 17, 5)
    handwriting(work, "letter_text_2", 1, TEXT_V, 17, 6, last=0.75)


def materials():
    write_text(os.path.join(DATA, "ink.rvmat"), rvmat("tools/models", None, None, 0.02, 10, "1.1,0.1"))
    write_text(os.path.join(DATA, "paper.rvmat"), rvmat("tools/models", None, None, 0.04, 10, "1.1,0.1"))
    write_text(os.path.join(DATA, "fire_paper.rvmat"), fire_rvmat("tools/models", "wood"))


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
