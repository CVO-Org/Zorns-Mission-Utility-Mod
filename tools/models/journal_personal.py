#!/usr/bin/env python3
"""
Builds the personal journal of intel_props: journal_personal.p3d, model.cfg, materials and textures.

    python tools/models/journal_personal.py              # everything
    python tools/models/journal_personal.py --no-paint   # only model, model.cfg and materials

One model holds both covers; "hide_a" / "hide_b" hide one of them:
    a: soft leather with a rounded, ribbed spine and a strap that buttons onto the front
    b: hard cover with a flat spine, an elastic band and a ribbon bookmark
"open" (0..1) undoes the strap or band, then turns the front cover and the first pages over to the left.

What is written on the pages lies on faces of its own just above the paper, so scripts can change it: "text_left", "text_right"
(the left part of a square texture, see TEXT_U: procedural text keeps its proportions only on square ones) and "drawing" (2:1).

The closed book lies on its back cover, origin in the middle on the ground, spine at -x, top of the pages at +z.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mlod                                                                                   # noqa: E402
from props import FIRE_GEOMETRY, GEOMETRY, MEMORY, SHADOW, VIEW_GEOMETRY, Lod, fire_rvmat, rvmat, write_text   # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(ROOT, "addons", "intel_props", "data")
PREFIX = "zrn\\mum\\addons\\intel_props\\data\\"
NAME = "journal_personal"
SOURCE = "tools/models/journal_personal.py"

# ---------- measures (metres) ----------
W, H, T = 0.150, 0.210, 0.024       # A5, 24 mm thick
C = 0.0025                          # cover
M = 0.004                           # covers stand out over the pages
SPLIT = 0.0145                      # height at which the book opens
L, R = -W / 2, W / 2
HINGE = 0.002                       # covers start this far left of the pages
JOINT = 0.005                       # axis of the cover, left of the pages: leaves room for the spine
SPINE = {"a": 0.004, "b": 0.0008}   # how far each spine is rounded
RIB = 0.001
STRAP_Z, STRAP_W, STRAP_T, STRAP_L = 0.0, 0.009, 0.0014, 0.050
BAND_X, BAND_W, BAND_T = R - 0.0125, 0.006, 0.0008
SINK = T - SPLIT - 0.0002           # the band comes to rest on the right pages
MASS = 0.5

# bones of the geometry first, see references of the skill arma3-models
BONES = ["leaf", "cover_a", "cover_b", "spine_a", "spine_b", "strap", "strap_side", "band", "fixed_b"]
VARIANT = {"a": ["cover_a", "spine_a", "strap", "strap_side"], "b": ["cover_b", "spine_b", "band", "fixed_b"]}

# ---------- texture atlases, 1024 px: x0, y0, x1, y1 ----------
SIZE = 1024
COVER = dict(front_a=(8, 8, 308, 428), front_b=(316, 8, 616, 428), back=(624, 8, 924, 428), inside=(8, 436, 308, 856),
             spine_a=(316, 436, 376, 856), spine_b=(384, 436, 444, 856), strap=(452, 436, 482, 736), button=(520, 436, 560, 476),
             band=(520, 504, 544, 924), ribbon=(552, 504, 576, 924))
PAGES = dict(left=(8, 8, 448, 630), right=(456, 8, 896, 630), edge=(8, 640, 1016, 700))


# writing on the pages: part of the page (from the left, from the top) and the part of the texture's width it shows
PAGE_W, PAGE_H = W - M, H - 2 * M
TEXT_S, TEXT_T = {"left": (0.0625, 0.915), "right": (0.085, 0.9375)}, (0.03, 0.97)
TEXT_U = (TEXT_S["left"][1] - TEXT_S["left"][0]) * PAGE_W / ((TEXT_T[1] - TEXT_T[0]) * PAGE_H)
DRAW_T = (TEXT_T[1] - (TEXT_S["right"][1] - TEXT_S["right"][0]) * PAGE_W / 2 / PAGE_H, TEXT_T[1])
WRITING = {"text_left": ("left", TEXT_T, TEXT_U), "text_right": ("right", TEXT_T, TEXT_U), "drawing": ("right", DRAW_T, 1.0)}


def region(atlas, name):
    x0, y0, x1, y1 = atlas[name]
    return lambda s, t: ((x0 + 1 + (x1 - x0 - 2) * s) / SIZE, (y0 + 1 + (y1 - y0 - 2) * t) / SIZE)


def outline(x0, x1, z0, z1, r, steps):
    """Rounded rectangle: [(x, z, outward x, outward z)]."""
    pts = []
    for cx, cz, start in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for i in range(steps + 1):
            a = math.radians(start + 90 * i / steps)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a), math.cos(a), math.sin(a)))
    return pts


def slab(lod, x0, x1, z0, z1, y0, y1, r, steps, chamfer, top, bottom, side, look, sels):
    """A flat plate with round corners. top, bottom, side: texture regions; the bottom is mirrored, so it reads right when turned over."""
    ring = outline(x0, x1, z0, z1, r, steps)
    uv = lambda f, x, z, mirror: f(*((1 - (x - x0) / (x1 - x0)) if mirror else (x - x0) / (x1 - x0), 1 - (z - z0) / (z1 - z0)))
    c = chamfer
    pts = lambda inset, y: [(x - nx * inset, y, z - nz * inset) for x, z, nx, nz in ring]
    levels = [(pts(c, y0), -1), (pts(0, y0 + c), 0), (pts(0, y1 - c), 0), (pts(c, y1), 1)] if c else [(pts(0, y0), 0), (pts(0, y1), 0)]
    lod.fan(levels[-1][0], (0, 1, 0), [uv(top, p[0], p[2], False) for p in levels[-1][0]], *look, sels)
    lod.fan(levels[0][0], (0, -1, 0), [uv(bottom, p[0], p[2], True) for p in levels[0][0]], *look, sels)
    n = len(ring)
    for (low, ylow), (high, yhigh) in zip(levels, levels[1:]):
        up = ylow + yhigh                                           # -1, 0, 1: chamfer below, side, chamfer above
        for i in range(n):
            j = (i + 1) % n
            corner = [low[i], low[j], high[j], high[i]]
            nrm = [(ring[k][2], up, ring[k][3]) for k in (i, j, j, i)]
            lod.face(corner, nrm, [uv(side, p[0], p[2], False) for p in corner], *look, sels)


def spine(lod, kind, steps, ribs, look, sels):
    """A curved shell along z, open towards the pages."""
    f, x0, bulge = region(COVER, "spine_" + kind), L - HINGE, SPINE[kind]

    def shell(z0, z1, extra, inner):
        prof = []
        for i in range(steps + 1):
            a = math.radians(-90 + 180 * i / steps)
            n = unit2(math.cos(a) / max(bulge, 1e-4), math.sin(a) / (T / 2))
            prof.append((x0 - bulge * math.cos(a) - extra, T / 2 + T / 2 * math.sin(a), -n[0], n[1], i / steps))
        t = lambda z: 0.5 - z / H
        for p, q in zip(prof, prof[1:]):
            ps = [(p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1)]
            ns = [(p[2], p[3], 0), (q[2], q[3], 0), (q[2], q[3], 0), (p[2], p[3], 0)]
            uvs = [f(p[4], t(z0)), f(q[4], t(z0)), f(q[4], t(z1)), f(p[4], t(z1))]
            lod.face(ps, ns, uvs, *look, sels)
            back = [(x + inner, y, z) for x, y, z in ps]
            lod.face(back, (1, 0, 0), uvs, *look, sels)
            for z, nz in ((z0, -1), (z1, 1)):
                e = [(p[0], p[1], z), (q[0], q[1], z), (q[0] + inner, q[1], z), (p[0] + inner, p[1], z)]
                lod.face(e, (0, 0, nz), [f(p[4], t(z)), f(q[4], t(z)), f(q[4], t(z)), f(p[4], t(z))], *look, sels)
        for p, ny in ((prof[0], -1), (prof[-1], 1)):
            e = [(p[0], p[1], z0), (p[0], p[1], z1), (p[0] + inner, p[1], z1), (p[0] + inner, p[1], z0)]
            lod.face(e, (0, ny, 0), [f(p[4], t(z0)), f(p[4], t(z1)), f(p[4], t(z1)), f(p[4], t(z0))], *look, sels)

    shell(-H / 2, H / 2, 0.0, 0.0015)
    if ribs:
        for z in (-0.065, -0.022, 0.022, 0.065):
            shell(z - 0.0025, z + 0.0025, RIB, RIB + 0.0002)


def unit2(a, b):
    n = math.hypot(a, b) or 1.0
    return a / n, b / n


def pages(lod, leaf, steps, look, sels):
    """A stack of pages whose open side dips into the gutter. leaf: the part that turns over, its open side is below."""
    y_far = T - C if leaf else C
    x1, z0, z1 = R - M, -H / 2 + M, H / 2 - M
    f, e = region(PAGES, "left" if leaf else "right"), region(PAGES, "edge")
    up = -1 if leaf else 1
    dip = lambda x: 0.0035 * math.exp(-(x - L) / 0.009)
    level = lambda x: SPLIT - up * dip(x)
    xs = [L + (x1 - L) * (i / steps) ** 2.2 for i in range(steps + 1)]
    normal = lambda x: (-up * dip(x) / 0.009 * up, up, 0)
    s = lambda x: (x - L) / (x1 - L)
    top = (lambda x, z: f(1 - s(x), 1 - (z - z0) / (z1 - z0))) if leaf else (lambda x, z: f(s(x), 1 - (z - z0) / (z1 - z0)))
    for a, b in zip(xs, xs[1:]):
        lod.face([(a, level(a), z0), (b, level(b), z0), (b, level(b), z1), (a, level(a), z1)],
                 [normal(a), normal(b), normal(b), normal(a)], [top(a, z0), top(b, z0), top(b, z1), top(a, z1)], *look, sels)
        lod.face([(a, y_far, z0), (b, y_far, z0), (b, y_far, z1), (a, y_far, z1)], (0, -up, 0), [e(0, 0)] * 4, *look, sels)
        for z, nz in ((z0, -1), (z1, 1)):
            lod.face([(a, y_far, z), (b, y_far, z), (b, level(b), z), (a, level(a), z)], (0, 0, nz),
                     [e(s(a) * .7, y_far / T), e(s(b) * .7, y_far / T), e(s(b) * .7, level(b) / T), e(s(a) * .7, level(a) / T)], *look, sels)
    for x, nx in ((L, -1), (x1, 1)):
        lod.face([(x, y_far, z0), (x, y_far, z1), (x, level(x), z1), (x, level(x), z0)], (nx, 0, 0),
                 [e(0, y_far / T), e(1, y_far / T), e(1, level(x) / T), e(0, level(x) / T)], *look, sels)


def writing(lod, name, steps, height):
    """A transparent face that follows the facets of pages()."""
    page, (t0, t1), u = WRITING[name]
    leaf, x1, zt = page == "left", R - M, H / 2 - M
    up = -1 if leaf else 1
    s0, s1 = TEXT_S[page]
    if leaf:
        s0, s1 = 1 - s1, 1 - s0                                     # measured from the gutter, like x
    xa, xb = L + s0 * (x1 - L), L + s1 * (x1 - L)
    facets = [L + (x1 - L) * (i / steps) ** 2.2 for i in range(steps + 1)]
    level = lambda x: SPLIT - up * 0.0035 * math.exp(-(x - L) / 0.009)

    def on_facet(x):
        a, b = next((a, b) for a, b in zip(facets, facets[1:]) if a <= x <= b + 1e-9)
        return level(a) + (level(b) - level(a)) * (x - a) / (b - a) + up * height
    z0, z1 = zt - t1 * PAGE_H, zt - t0 * PAGE_H
    xs = [xa] + [x for x in facets if xa + 1e-5 < x < xb - 1e-5] + [xb]
    s = lambda x: u * ((xb - x) if leaf else (x - xa)) / (xb - xa)
    look = ("%s%s_%s_ca.paa" % (PREFIX, NAME, name), "%s%s_ink.rvmat" % (PREFIX, NAME), {name} | ({"leaf"} if leaf else set()))
    for a, b in zip(xs, xs[1:]):
        lod.face([(a, on_facet(a), z0), (b, on_facet(b), z0), (b, on_facet(b), z1), (a, on_facet(a), z1)], (0, up, 0),
                 [(s(a), 1), (s(b), 1), (s(b), 0), (s(a), 0)], *look)


def strip(lod, f, lo, hi, long_axis, look, sels):
    """A box whose texture runs along one axis of the band's region."""
    def uv(ax, x, y, z):
        p = (x, y, z)
        other = next(k for k in range(3) if k not in (ax, long_axis))
        along = 0.5 if ax == long_axis else (p[long_axis] - lo[long_axis]) / (hi[long_axis] - lo[long_axis])
        return f((p[other] - lo[other]) / (hi[other] - lo[other]), along)
    lod.box(lo, hi, *look, sels, uv)


def visual(detail):
    lod = Lod()
    cover_look = ("%s%s_brown_co.paa" % (PREFIX, NAME), "%s%s_cover.rvmat" % (PREFIX, NAME))
    pages_look = ("%s%s_pages_co.paa" % (PREFIX, NAME), "%s%s_pages.rvmat" % (PREFIX, NAME))
    corner, chamfer = {1: (4, 0.0007), 2: (2, 0), 3: (1, 0)}[detail]
    f = lambda name: region(COVER, name)
    x0 = L - HINGE

    slab(lod, x0, R, -H / 2, H / 2, 0, C, 0.005, corner, chamfer, f("inside"), f("back"), f("back"), cover_look, {"camo"})
    slab(lod, x0, R, -H / 2, H / 2, T - C, T, 0.007, corner, chamfer, f("front_a"), f("inside"), f("front_a"), cover_look, {"camo", "cover_a"})
    slab(lod, x0, R, -H / 2, H / 2, T - C, T, 0.004, corner, chamfer, f("front_b"), f("inside"), f("front_b"), cover_look, {"camo", "cover_b"})
    spine(lod, "a", {1: 8, 2: 4, 3: 2}[detail], detail == 1, cover_look, {"camo", "spine_a"})
    spine(lod, "b", {1: 4, 2: 2, 3: 1}[detail], False, cover_look, {"camo", "spine_b"})
    for leaf in (False, True):
        pages(lod, leaf, {1: 10, 2: 4, 3: 1}[detail], pages_look, {"pages"} | ({"leaf"} if leaf else set()))
    if detail == 3:
        return lod

    # a: strap from the back cover around the edge onto a button
    g, zl, zh = f("strap"), STRAP_Z - STRAP_W / 2, STRAP_Z + STRAP_W / 2
    strip(lod, g, (R + 0.0002, 0.0, zl), (R + 0.0002 + STRAP_T, T + STRAP_T, zh), 1, cover_look, {"camo", "strap_side"})
    strip(lod, g, (R - STRAP_L, T + 0.0001, zl), (R + 0.0002, T + STRAP_T, zh), 0, cover_look, {"camo", "strap"})
    n, b, bx, by = {1: 12, 2: 6}[detail], f("button"), R - STRAP_L + 0.010, T + 0.003
    ring = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    at = lambda i, r, y: (bx + ring[i % n][0] * r, y, STRAP_Z + ring[i % n][1] * r)
    buv = lambda i, r: b(0.5 + ring[i % n][0] * r / 0.0084, 0.5 - ring[i % n][1] * r / 0.0084)
    sels = {"camo", "cover_a"}
    lod.fan([at(i, 0.0030, by) for i in range(n)], (0, 1, 0), [buv(i, 0.0030) for i in range(n)], *cover_look, sels)
    lod.fan([at(i, 0.0040, T - 0.0002) for i in range(n)], (0, -1, 0), [buv(i, 0.0040) for i in range(n)], *cover_look, sels)
    for i in range(n):
        side = lambda k, up: (ring[k % n][0], up, ring[k % n][1])
        lod.face([at(i, .004, T - .0002), at(i + 1, .004, T - .0002), at(i + 1, .004, by - .0008), at(i, .004, by - .0008)],
                 [side(i, 0), side(i + 1, 0), side(i + 1, .3), side(i, .3)], [buv(i, .004), buv(i + 1, .004)] * 2, *cover_look, sels)
        lod.face([at(i, .004, by - .0008), at(i + 1, .004, by - .0008), at(i + 1, .003, by), at(i, .003, by)],
                 [side(i, .3), side(i + 1, .3), side(i + 1, 2), side(i, 2)],
                 [buv(i, .004), buv(i + 1, .004), buv(i + 1, .003), buv(i, .003)], *cover_look, sels)

    # b: elastic band around the cover; it sinks onto the right pages while the book is still closed
    g, xl, xh, ze = f("band"), BAND_X, BAND_X + BAND_W, H / 2 + 0.0002
    strip(lod, g, (xl, T + 0.0001, -ze - BAND_T), (xh, T + BAND_T, ze + BAND_T), 2, cover_look, {"camo", "band"})
    for z0, z1 in ((-ze - BAND_T, -ze), (ze, ze + BAND_T)):
        strip(lod, g, (xl, SINK + 0.0004, z0), (xh, T + 0.0001, z1), 1, cover_look, {"camo", "band"})
        strip(lod, g, (xl + 0.0001, 0.0, z0 + 0.0001), (xh - 0.0001, SINK + 0.001, z1 - 0.0001), 1, cover_look, {"camo", "fixed_b"})

    # b: ribbon between the pages, falls over the lower edge onto the ground
    g, xl, xh = f("ribbon"), L + 0.0065, L + 0.0115        # in the gutter, clear of the writing
    path = [(H / 2 - 0.005, SPLIT - 0.0007), (-H / 2 + M, SPLIT - 0.0007), (-H / 2 + 0.001, SPLIT - 0.0015), (-H / 2 - 0.004, SPLIT - 0.005),
            (-H / 2 - 0.007, 0.004), (-H / 2 - 0.012, 0.0010), (-H / 2 - 0.034, 0.0005)]
    shift = [0, 0, 0, 0.0008, 0.002, 0.004, 0.012]
    for i, ((za, ya), (zb, yb)) in enumerate(zip(path, path[1:])):
        ta, tb = i / 6, (i + 1) / 6
        ps = [(xl + shift[i], ya, za), (xh + shift[i], ya, za), (xh + shift[i + 1], yb, zb), (xl + shift[i + 1], yb, zb)]
        nrm = (0, abs(zb - za) + 1e-6, yb - ya)
        for sign in (1, -1):
            # two triangles, the ribbon twists a little
            for tri in ((0, 1, 2), (0, 2, 3)):
                q = [g(0, ta), g(1, ta), g(1, tb), g(0, tb)]
                lod.face([(ps[k][0], ps[k][1] - (0.00015 if sign < 0 else 0), ps[k][2]) for k in tri], [c * sign for c in nrm], [q[k] for k in tri], *cover_look, {"camo", "fixed_b"})

    # last: transparent faces are drawn over what comes before them
    for name, height in (("text_left", 0.00015), ("text_right", 0.00015), ("drawing", 0.00025)):
        writing(lod, name, {1: 10, 2: 4}[detail], height)
    return lod


def solid(material="", component=True, shrink=0.0):
    """Two boxes: what stays, and what turns over."""
    lod = Lod()
    boxes = [((L - HINGE, 0, -H / 2), (R, SPLIT, H / 2), None), ((L, SPLIT, -H / 2), (R, T, H / 2), "leaf")]
    for k, (lo, hi, bone) in enumerate(boxes, 1):
        lod.box([c + shrink for c in lo], [c - shrink for c in hi], "", material,
                ({f"Component{k:02d}"} if component else set()) | ({bone} if bone else set()))
    return lod


def spine_axis(kind):
    """Turned by 90 degrees the spine lies flat on the ground in the middle of the joint."""
    total = L - JOINT + T / 2                                                   # px + py
    diff = -(L - HINGE - SPINE[kind] - (RIB if kind == "a" else 0)) + 0.0002    # py - px
    return (total - diff) / 2, (total + diff) / 2


def memory():
    points = {}
    for name, (x, y) in {"cover_axis": (L - JOINT, T / 2), "leaf_axis": (L, T / 2), "spine_a_axis": spine_axis("a"),
                         "spine_b_axis": spine_axis("b"), "strap_axis": (R + 0.0126, (T + STRAP_T) / 2),
                         "strap_side_axis": (R + STRAP_T + 0.0002, 0.0014)}.items():
        points[name], points[name + "_end"] = (x, y, -H / 2), (x, y, H / 2)
    points["band_axis"], points["band_axis_end"] = (0, SINK, 0), (0, 0, 0)
    points["action"] = (0, T, 0)
    lod = Lod()
    for name, p in points.items():
        lod.point(p, {name})
    for bone in BONES:                                      # every bone of the other LODs, see references/model-cfg.md
        lod.point((0, T / 2, 0), {bone})
    return lod


def model():
    auto = (("autocenter", "0"),)
    lods = [visual(1).out(1, auto), visual(2).out(2), visual(3).out(3)]
    lods.append(solid(component=False, shrink=0.0015).out(SHADOW, sharp=True))
    lods.append(solid().out(GEOMETRY, auto + (("class", "house"), ("map", "hide")), MASS, True))
    lods.append(memory().out(MEMORY, uv=False))
    lods.append(solid().out(VIEW_GEOMETRY, sharp=True))
    lods.append(solid(PREFIX + "fire_paper.rvmat").out(FIRE_GEOMETRY, sharp=True))
    return dict(version=257, lods=lods)


# ---------- model.cfg ----------

# name: bone, axis, type, from, to (part of "open"), value
MOVES = {
    "strap":      ("strap",      "strap_axis",      "rotation",    0.00, 0.30, -math.pi),
    "strap_side": ("strap_side", "strap_side_axis", "rotation",    0.05, 0.30, -math.pi / 2),
    "band":       ("band",       "band_axis",       "translation", 0.00, 0.15, 1),
    "cover_a":    ("cover_a",    "cover_axis",      "rotation",    0.20, 0.80, math.pi),
    "cover_b":    ("cover_b",    "cover_axis",      "rotation",    0.20, 0.80, math.pi),
    "spine_a":    ("spine_a",    "spine_a_axis",    "rotation",    0.20, 0.90, math.pi / 2),
    "spine_b":    ("spine_b",    "spine_b_axis",    "rotation",    0.20, 0.90, math.pi / 2),
    "leaf":       ("leaf",       "leaf_axis",       "rotation",    0.35, 1.00, math.pi),
}


def model_cfg():
    out = []
    for name, (bone, axis, kind, lo, hi, value) in MOVES.items():
        key = "angle" if kind == "rotation" else "offset"
        out.append(f"""            class {name} {{
                type = "{kind}";
                source = "open";
                selection = "{bone}";
                begin = "{axis}";
                end = "{axis}_end";
                memory = 1;
                minValue = {lo:g};
                maxValue = {hi:g};
                {key}0 = 0;
                {key}1 = {value:.6g};
            }};""")
    for variant, bones in VARIANT.items():
        for bone in bones:
            out.append(f"""            class {bone}_hide {{
                type = "hide";
                source = "hide_{variant}";
                selection = "{bone}";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            }};""")
    bones = ", ".join(f'"{b}", ""' for b in BONES)
    anims = "\n".join(out)
    return f"""// generated by {SOURCE}
class CfgSkeletons {{
    class Default {{
        isDiscrete = 1;
        skeletonInherit = "";
        skeletonBones[] = {{}};
    }};
    class mum_intel_props_{NAME}_skeleton: Default {{
        skeletonBones[] = {{{bones}}};
    }};
}};

class CfgModels {{
    class Default {{
        sectionsInherit = "";
        sections[] = {{}};
        skeletonName = "";
    }};
    class {NAME}: Default {{
        skeletonName = "mum_intel_props_{NAME}_skeleton";
        sections[] = {{"camo", "pages", "text_left", "text_right", "drawing"}};
        class Animations {{
{anims}
        }};
    }};
}};
"""


def main():
    os.makedirs(DATA, exist_ok=True)
    path = os.path.join(DATA, NAME + ".p3d")
    mlod.save(model(), path)
    for lod in mlod.load(path)["lods"][:3]:
        print("LOD %g: %d faces" % (lod["res"], len(lod["faces"])))
    write_text(os.path.join(DATA, "model.cfg"), model_cfg())
    base = PREFIX + NAME
    write_text(os.path.join(DATA, NAME + "_cover.rvmat"), rvmat(SOURCE, base + "_cover_nohq.paa", base + "_cover_smdi.paa", 0.35, 50))
    write_text(os.path.join(DATA, NAME + "_pages.rvmat"), rvmat(SOURCE, base + "_pages_nohq.paa", None, 0.05, 10, "1.1,0.1"))
    write_text(os.path.join(DATA, NAME + "_ink.rvmat"), rvmat(SOURCE, None, None, 0.02, 10, "1.1,0.1"))
    write_text(os.path.join(DATA, "fire_paper.rvmat"), fire_rvmat(SOURCE, "wood"))
    if "--no-paint" not in sys.argv:
        import journal_personal_paint
        journal_personal_paint.main()


if __name__ == "__main__":
    main()
