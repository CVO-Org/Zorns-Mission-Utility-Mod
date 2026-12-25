#!/usr/bin/env python3
"""
A hard or soft bound book that opens to the left, used by ledger.py and logbook.py. Every model holds two books of different size.

    BOOKS = {"a": dict(w, h, t: closed size, c: cover, m: how far the cover stands out, r: corners), "b": ...}
    TEXT = (gap to the gutter, gap to the lower edge, width, height) of the writing, the same on both books

The closed book lies on its back cover, origin in the middle on the ground, spine at -x, top of the pages at +z.
Regions of the atlases: cover front_a, spine_a, inside, back (and _b); pages left_a, right_a (and _b), edge.
"""

import math

from props import PREFIX, Prop, block, overlay, region, slab

HINGE, JOINT = 0.0015, 0.0045


def grid(b, detail):
    x0, x1 = -b["w"] / 2, b["w"] / 2 - b["m"]
    n = {1: 9, 2: 4, 3: 1}[detail]
    return [x0 + (x1 - x0) * (i / n) ** 2.1 for i in range(n + 1)]


def dip(b, x):
    """The pages bend down into the gutter."""
    return b["t"] * 0.14 * math.exp(-(x + b["w"] / 2) / (b["t"] * 0.40))


def facet(xs, f, x):
    a, c = next((a, c) for a, c in zip(xs, xs[1:]) if x <= c + 1e-9)
    return f(a) + (f(c) - f(a)) * (x - a) / (c - a)


def stack(lod, b, leaf, xs, pages, look, sels, name):
    """Half of the pages. leaf: the upper half, it turns over."""
    f, e = region(pages, name), region(pages, "edge")
    z0, z1, up, t = -b["h"] / 2 + b["m"], b["h"] / 2 - b["m"], -1 if leaf else 1, b["t"]
    far = t - b["c"] if leaf else b["c"]
    level = lambda x: t / 2 - up * dip(b, x)
    slope = lambda x: (-dip(b, x) / (t * 0.40), up, 0)
    s = lambda x: (x - xs[0]) / (xs[-1] - xs[0])
    side = lambda x: 1 - s(x) if leaf else s(x)
    for a, c in zip(xs, xs[1:]):
        lod.face([(a, level(a), z0), (c, level(c), z0), (c, level(c), z1), (a, level(a), z1)], [slope(a), slope(c), slope(c), slope(a)],
                 [f(side(a), 1), f(side(c), 1), f(side(c), 0), f(side(a), 0)], *look, sels)
        for z, nz in ((z0, -1), (z1, 1)):
            lod.face([(a, far, z), (c, far, z), (c, level(c), z), (a, level(a), z)], (0, 0, nz),
                     [e(s(a) * .8, far / t), e(s(c) * .8, far / t), e(s(c) * .8, level(c) / t), e(s(a) * .8, level(a) / t)], *look, sels)
    for x, nx in ((xs[0], -1), (xs[-1], 1)):
        lod.face([(x, far, z0), (x, far, z1), (x, level(x), z1), (x, level(x), z0)], (nx, 0, 0),
                 [e(0, far / t), e(1, far / t), e(1, level(x) / t), e(0, level(x) / t)], *look, sels)
    lod.face([(xs[0], far, z0), (xs[-1], far, z0), (xs[-1], far, z1), (xs[0], far, z1)], (0, -up, 0), [e(0, 0)] * 4, *look, sels)


def add(lod, v, b, detail, cover, pages, cover_look, pages_look, ink, text):
    w, h, t, c = b["w"], b["h"], b["t"], b["c"]
    f = lambda n: region(cover, n)
    x0, x1, z, corner = -w / 2 - HINGE, w / 2, h / 2, {1: 4, 2: 2, 3: 1}[detail]
    base, front, spine, leaf = ({"camo", n + v} for n in ("base_", "cover_", "spine_", "leaf_"))
    slab(lod, x0, x1, -z, z, 0, c, b["r"], corner, 0, f("inside"), f("back"), f("back"), cover_look, base)
    slab(lod, x0, x1, -z, z, t - c, t, b["r"], corner, 0, f("front_" + v), f("inside"), f("front_" + v), cover_look, front)
    thick, g = 0.0010, f("spine_" + v)
    lod.box((x0 - thick, 0.0002, -z + 0.0004), (x0, t - 0.0002, z - 0.0004), *cover_look, spine,
            lambda ax, px, py, pz: g(py / t, 0.5 - pz / h))
    xs, leaf = grid(b, detail), {"pages", "leaf_" + v}
    stack(lod, b, False, xs, pages, pages_look, {"pages", "base_" + v}, "right_" + v)
    stack(lod, b, True, xs, pages, pages_look, leaf, "left_" + v)
    if detail < 3:
        gutter, low, tw, th = text
        a, zs = -w / 2 + gutter, [-z + b["m"] + low, -z + b["m"] + low + th]
        tx = [a] + [x for x in xs if a + 1e-4 < x < a + tw - 1e-4] + [a + tw]
        level = lambda up, lift: (lambda x, _: t / 2 - up * facet(xs, lambda q: dip(b, q), x) + up * lift)
        overlay(lod, tx, zs, level(-1, 0.00015), tw / th, 1, (ink % 1, PREFIX + "ink.rvmat"), {"text_1", "leaf_" + v}, "x")
        overlay(lod, tx, zs, level(1, 0.00015), tw / th, 1, (ink % 2, PREFIX + "ink.rvmat"), {"text_2", "base_" + v})


def prop(name, books, visual, mass):
    axes, moves = {}, {}
    for v, b in books.items():
        left, t, z = -b["w"] / 2, b["t"], b["h"] / 2
        total, diff = left - JOINT + t / 2, -(left - HINGE - 0.0010) + 0.0002       # the spine ends flat on the ground below the joint
        for part, (x, y) in {"cover": (left - JOINT, t / 2), "leaf": (left, t / 2), "spine": ((total - diff) / 2, (total + diff) / 2)}.items():
            axes[f"{part}_{v}_axis"] = ((x, y, -z), (x, y, z))
        moves["cover_" + v] = [(f"cover_{v}_axis", "rotation", 0, .70, math.pi)]
        moves["spine_" + v] = [(f"spine_{v}_axis", "rotation", 0, .85, math.pi / 2)]
        moves["leaf_" + v] = [(f"leaf_{v}_axis", "rotation", .20, 1, math.pi)]
    a = books["a"]
    # both halves without the covers, clear of the pages that bend down into the gutter
    shadow = []
    for v, b in books.items():
        w, h, t, dent = b["w"] - 2 * b["m"], b["h"] - 2 * b["m"], b["t"], b["t"] * .15 + .0005
        shadow += [block(w, h, .0005, t / 2 - dent, "base_" + v), block(w, h, t / 2 + dent, t - b["c"], "leaf_" + v)]
    return Prop(name, visual, [((-a["w"] / 2, 0, -a["h"] / 2), (a["w"] / 2, a["t"], a["h"] / 2), None)],
                {n + v: "" for n in ("base_", "leaf_", "cover_", "spine_") for v in "ab"}, axes, moves,
                {v: [n + v for n in ("base_", "cover_", "spine_", "leaf_")] for v in "ab"}, ("camo", "pages", "text_1", "text_2"), mass, (0, a["t"], 0), shadow=shadow)


# ---------- textures ----------

def page_print(d, pages, books, text, columns, rows, seed):
    """Printed ledger pages: a header with boxes, lines for the writing, narrow columns in the space left at the outer edge."""
    import random
    from paint import place, words
    rnd = random.Random(seed)
    gutter, low, tw, th = text
    for v, b in books.items():
        pw, ph = b["w"] - b["m"], b["h"] - 2 * b["m"]
        for name in ("left_" + v, "right_" + v):
            def at(x, z):                                               # x from the gutter, z from the lower edge, metres
                return place(pages, name, 1 - x / pw if name.startswith("left") else x / pw, 1 - z / ph)
            line = lambda p, q, fill=200, width=4: d.line([at(*p), at(*q)], fill=fill, width=width)
            outer, top = pw - 0.007, ph - 0.008
            for k in range(rows + 1):
                line((gutter - 0.003, low + th * k / rows), (outer, low + th * k / rows), 150, 4)
            free = outer - gutter - tw
            for k in range(columns if free > 0.02 else 1):
                x = gutter + tw + 0.002 + (free - 0.002) * k / max(1, columns)
                line((x, low), (x, low + th), 210, 6)
            line((gutter - 0.003, low + th), (outer, low + th), 235, 9)
            line((gutter - 0.003, low), (outer, low), 235, 9)
            if top - low - th > 0.030:                                  # boxes above
                z0, z1 = low + th + 0.010, top
                for k in range(4):
                    line((gutter - 0.003, z0 + (z1 - z0) * k / 3), (outer, z0 + (z1 - z0) * k / 3), 220, 6)
                for x in (gutter - 0.003, gutter + tw * .5, outer):
                    line((x, z0), (x, z1), 220, 6)
                for k in range(3):
                    for x in (gutter, gutter + tw * .5 + .003):
                        (xa, y), (xb, _) = at(x, z0 + (z1 - z0) * (k + .85) / 3), at(x + tw * .28, z0)
                        words(d, rnd, min(xa, xb), max(xa, xb), y, 16)


def paint_pages(work, name, pages, books, text, paper, line, columns, rows, seed, stains):
    """Saves <name>_pages_co and <name>_pages_worn_co."""
    import numpy as np
    from paint import DRIED, SIZE, area, drawing, fractal, mix, smooth, splatter, srgb, surface
    from props import DATA, to_paa
    rng = np.random.default_rng(seed)
    patches, fibre, dirt = fractal(rng, 5, 5), fractal(rng, 300, 2), fractal(rng, 9, 5)
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    a = surface(rng, paper, patches, fibre, 0.08)
    for v in books:
        for side in ("left_", "right_"):
            mask, edge = area(pages, side + v)
            a = mix(a, np.asarray(paper) * (.62, .5, .36), np.where(mask, smooth(1 - edge / 26 + (patches - .5) * .9, .3, 1.35) * .5, 0))
            gutter = np.abs(x - pages[side + v][2 if side == "left_" else 0])
            a = np.where(mask[..., None], a * (1 - 0.5 * np.exp(-gutter / 14))[..., None], a)
    a = mix(a, line, drawing(lambda d: page_print(d, pages, books, text, columns, rows, seed)) * 0.65)
    mask, _ = area(pages, "edge")
    a = np.where(mask[..., None], np.asarray(paper) * (0.42 + 0.55 * rng.random(SIZE))[:, None, None], a)
    to_paa(srgb(a), f"{work}/{name}_pages_co.png", f"{DATA}/{name}_pages_co.paa")
    a = mix(a, (0.14, 0.095, 0.05), smooth(dirt, .50, .85) * 0.6)
    a = mix(a, DRIED, np.clip(splatter(np.random.default_rng(seed + 1), stains) * 0.86, 0, 1))
    to_paa(srgb(a), f"{work}/{name}_pages_worn_co.png", f"{DATA}/{name}_pages_worn_co.paa")
