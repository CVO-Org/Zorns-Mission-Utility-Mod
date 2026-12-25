#!/usr/bin/env python3
"""
Builds the tape recorder of intel_props: recorder.p3d, its part of model.cfg and textures.

    python tools/models/recorder.py [--no-paint]

Two devices, "hide_a" / "hide_b" hide one of them:
    a: dictaphone for micro cassettes, held in one hand
    b: portable cassette recorder with piano keys and a handle
"open" (0..1) presses the eject key and opens the cassette door, a cassette lies in it.
Lies on its back, origin in the middle on the ground, upper end at +z.
"""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import DATA, PREFIX, SIZE, Lod, Prop, block, outline, region, rvmat, to_paa, write_model_cfg, write_text      # noqa: E402

SOURCE = "tools/models/recorder.py"
# w, h, t, corner; door x0, x1, z0, z1; depth of the recess, thickness of the door; cassette w, h
DEVICE = {"a": dict(w=0.060, h=0.118, t=0.022, r=0.006, door=(-0.0255, 0.0255, -0.050, -0.006), deep=0.0125, lid=0.0030, tape=(0.0460, 0.0310)),
          "b": dict(w=0.140, h=0.240, t=0.042, r=0.009, door=(-0.0560, 0.0560, -0.052, 0.024), deep=0.0170, lid=0.0040, tape=(0.1004, 0.0638))}
ATLAS = dict(face_a=(8, 8, 248, 480), face_b=(256, 8, 636, 659), door_a=(644, 8, 844, 181), door_b=(644, 220, 964, 437),
             tape_a=(644, 488, 844, 623), tape_b=(644, 632, 964, 835), recess=(8, 488, 248, 688), side=(8, 700, 636, 780),
             key=(8, 790, 108, 890), red=(116, 790, 216, 890), inside=(224, 790, 424, 990), back=(432, 844, 636, 1016))
KEYS = ("rewind", "play", "forward", "stop", "eject")
ATLAS.update({"key_" + k: (8 + i * 42, 902, 46 + i * 42, 965) for i, k in enumerate(KEYS)})


def shell(lod, d, face, detail, look, sels, atlas=ATLAS):
    """The housing: a rounded box with a rectangular recess in its upper side."""
    f = lambda n: region(atlas, n)
    w, h, t, c = d["w"] / 2, d["h"] / 2, d["t"], 0.0014 if detail == 1 else 0.0007
    steps = {1: 4, 2: 2, 3: 1}[detail]
    ring = outline(-w, w, -h, h, d["r"], steps)
    top = lambda x, z: f(face)((x + w) / (2 * w), 1 - (z + h) / (2 * h))
    levels = [(c, 0, -1), (0, c, 0), (0, t - c, 0), (c, t, 1)]
    at = lambda i, inset, y: (ring[i][0] - ring[i][2] * inset, y, ring[i][1] - ring[i][3] * inset)
    n = len(ring)
    lod.fan([at(i, c, 0) for i in range(n)], (0, -1, 0), [f("back")((ring[i][0] + w) / (2 * w), (ring[i][1] + h) / (2 * h)) for i in range(n)], *look, sels)
    around = [0.0]
    for i in range(n):
        around.append(around[-1] + math.dist(ring[i][:2], ring[(i + 1) % n][:2]))
    for (ia, ya, na), (ib, yb, nb) in zip(levels, levels[1:]):
        for i in range(n):
            j = (i + 1) % n
            uv = [f("side")(around[k] / around[-1], 1 - y / t) for k, y in ((i, ya), (i + 1, ya), (i + 1, yb), (i, yb))]
            lod.face([at(i, ia, ya), at(j, ia, ya), at(j, ib, yb), at(i, ib, yb)],
                     [(ring[i][2], na, ring[i][3]), (ring[j][2], na, ring[j][3]), (ring[j][2], nb, ring[j][3]), (ring[i][2], nb, ring[i][3])], uv, *look, sels)
    # the upper side: each corner of the outline is joined to the same corner of the recess
    x0, x1, z0, z1 = d["door"]
    hole, floor = [(x1, z1), (x0, z1), (x0, z0), (x1, z0)], t - d["deep"]
    rim = [at(i, c, t) for i in range(n)]
    up = lambda pts: lod.face(pts, (0, 1, 0), [top(p[0], p[2]) for p in pts], *look, sels)
    for k, (hx, hz) in enumerate(hole):
        own = [rim[k * (steps + 1) + i] for i in range(steps + 1)]
        for a, b in zip(own, own[1:]):
            up([(hx, t, hz), a, b])
        nx, nz = hole[(k + 1) % 4]
        up([(hx, t, hz), own[-1], rim[((k + 1) * (steps + 1)) % n], (nx, t, nz)])
        g = f("recess")
        lod.face([(hx, floor, hz), (nx, floor, nz), (nx, t, nz), (hx, t, hz)], ((nz - hz) and (-1 if k == 3 else 1) * (1 if k == 1 else 1), 0, (nx - hx) and (-1 if k == 0 else 1)),
                 [g(0, .15), g(1, .15), g(1, 0), g(0, 0)], *look, sels)
    lod.face([(x0, floor, z0), (x1, floor, z0), (x1, floor, z1), (x0, floor, z1)], (0, 1, 0), [f("recess")(s, v) for s, v in ((0, 1), (1, 1), (1, .15), (0, .15))], *look, sels)


def flat(lod, name, lo, hi, look, sels, side="side", under="inside", atlas=ATLAS):
    """A box with the region on top, stretched over its whole upper side."""
    f, g, u = region(atlas, name), region(atlas, side), region(atlas, under)

    def uv(ax, x, y, z):
        s, t = (x - lo[0]) / (hi[0] - lo[0]), 1 - (z - lo[2]) / (hi[2] - lo[2])
        if ax == 1:
            return f(s, t) if y > (lo[1] + hi[1]) / 2 else u(s, 1 - t)
        return g(0.05 + 0.1 * (s if ax == 2 else t), 0.3 + 0.4 * (hi[1] - y) / (hi[1] - lo[1]))
    lod.box(lo, hi, *look, sels, uv)


def visual(detail):
    lod = Lod()
    look = (PREFIX + "recorder_black_co.paa", PREFIX + "plastic.rvmat")
    for v, d in DEVICE.items():
        body, t = {"camo", "body_" + v}, d["t"]
        shell(lod, d, "face_" + v, detail, look, body)
        x0, x1, z0, z1 = d["door"]
        g, floor, (tw, th) = 0.0004, t - d["deep"], d["tape"]
        flat(lod, "door_" + v, (x0 + g, t - d["lid"], z0 + g), (x1 - g, t + 0.0006, z1 - g), look, {"camo", "door_" + v})
        mid, thick = (z0 + z1) / 2, d["deep"] - d["lid"] - 0.0012
        flat(lod, "tape_" + v, (-tw / 2, floor + 0.0004, mid - th / 2), (tw / 2, floor + 0.0004 + thick, mid + th / 2), look, body, "recess", "recess")
        if detail == 3:
            continue
        if v == "a":                                                    # keys on the right side, eject on the front end
            for k, z in enumerate((0.034, 0.019, 0.004)):
                flat(lod, "red" if k == 0 else "key", (d["w"] / 2 - 0.001, 0.007, z), (d["w"] / 2 + 0.0016, 0.015, z + 0.0115), look, body)
            flat(lod, "key", (0.010, t - 0.001, -0.0565), (0.022, t + 0.0014, -0.0525), look, {"camo", "eject_a"})
            flat(lod, "key", (-0.022, t - 0.001, 0.0555 - 0.0035), (-0.012, t + 0.0010, 0.0555), look, body)
        else:
            for k in range(6):                                          # piano keys
                x = -0.0570 + k * 0.0192
                flat(lod, "red" if k == 0 else "key_" + KEYS[k - 1], (x, t - 0.004, -0.108), (x + 0.0180, t + 0.0060, -0.078), look, {"camo", "eject_b"} if k == 5 else body)
            for side in (-1, 1):                                        # handle
                flat(lod, "key", (side * 0.058 - 0.005, 0.012, 0.116), (side * 0.058 + 0.005, 0.026, 0.146), look, body)
            flat(lod, "key", (-0.063, 0.011, 0.144), (0.063, 0.027, 0.156), look, body)
            for k in range(2):                                          # volume and tone
                flat(lod, "key", (d["w"] / 2 - 0.001, 0.014, 0.050 + k * 0.028), (d["w"] / 2 + 0.0030, 0.028, 0.070 + k * 0.028), look, body)
    return lod


def prop():
    axes, moves = {}, {}
    for v, press in (("a", 0.0016), ("b", 0.0060)):
        d = DEVICE[v]
        y, z = d["t"] - 0.0006, d["door"][2] + 0.0010
        axes[f"door_{v}_axis"] = ((-0.02, y, z), (0.02, y, z))
        moves["door_" + v] = [(f"door_{v}_axis", "rotation", .15, 1, -1.85)]
        moves["eject_" + v] = [("press_axis", "translation", 0, .12, press / 0.01), ("press_axis", "translation", .30, .45, -press / 0.01)]
    axes["press_axis"] = ((0, 0.01, 0), (0, 0, 0))
    a = DEVICE["a"]
    return Prop("recorder", visual, [((-a["w"] / 2, 0, -a["h"] / 2), (a["w"] / 2, a["t"], a["h"] / 2), None)],
                {k + v: "" for k in ("body_", "door_", "eject_") for v in "ab"}, axes, moves,
                {v: ["body_" + v, "door_" + v, "eject_" + v] for v in "ab"}, ("camo",), 0.6, (0, 0.03, 0),
                shadow=[block(d["w"], d["h"], .0015, d["t"] - d["deep"] - .0015, "body_" + v) for v, d in DEVICE.items()])


def tape_masks(atlas, names):
    """What is printed on cassettes and what one sees through them, as masks."""
    import random
    from paint import drawing, place, scribble
    on = lambda name, *parts: [place(atlas, name, s, t) for s, t in parts]

    def rect(d, name, s0, t0, s1, t1):
        (a, b), (c, e) = on(name, (s0, t0), (s1, t1))
        d.rectangle((a, b, c, e), fill=255)

    def cassette(d, what):
        for name in names:
            if what == "label":
                rect(d, name, .05, .07, .95, .70)
            elif what == "window":
                rect(d, name, .30, .34, .70, .56)
            elif what == "hubs":
                for s in (.29, .71):
                    (a, b), = on(name, (s, .45))
                    r = (atlas[name][3] - atlas[name][1]) * 4 * .095
                    d.ellipse((a - r, b - r, a + r, b + r), fill=255)
            elif what == "teeth":
                for s in (.29, .71):
                    (a, b), = on(name, (s, .45))
                    r = (atlas[name][3] - atlas[name][1]) * 4 * .095
                    d.ellipse((a - r * .72, b - r * .72, a + r * .72, b + r * .72), outline=255, width=7)
                    for k in range(6):
                        c, e = math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)
                        d.line([(a + c * r * .35, b + e * r * .35), (a + c * r * .72, b + e * r * .72)], fill=255, width=10)
            elif what == "lines":
                for t in (.16, .27):
                    d.line(on(name, (.10, t), (.90, t)), fill=255, width=5)
                d.line(on(name, (.20, .78), (.80, .78)), fill=255, width=9)
                for s in (.27, .40, .60, .73):
                    (a, b), = on(name, (s, .88))
                    d.ellipse((a - 14, b - 14, a + 14, b + 14), fill=255)
            else:
                (a, b), (c, _) = on(name, (.12, .255), (.80, .255))
                scribble(d, random.Random(3), a, b - 4, c, 22 if atlas[name][3] - atlas[name][1] < 150 else 34)
    return {k: drawing(lambda d, k=k: cassette(d, k)) for k in ("label", "window", "hubs", "teeth", "lines", "hand")}


def paint_tapes(a, atlas, names, part, fibre, label=(0.36, 0.33, 0.25)):
    from paint import area, mix
    for name in names:
        a = np.where(area(atlas, name)[0][..., None], np.asarray((0.030, 0.029, 0.028)) * (0.9 + 0.2 * fibre)[..., None], a)
    a = mix(a, label, part["label"] * 0.95)
    a = mix(a, (0.012, 0.010, 0.010), part["window"])
    a = mix(a, (0.30, 0.30, 0.29), part["hubs"])
    a = mix(a, (0.02, 0.02, 0.02), part["teeth"])
    a = mix(a, (0.09, 0.05, 0.045), part["lines"] * .8)
    return mix(a, (0.012, 0.016, 0.045), part["hand"] * .9)


def paint(work):
    from paint import drawing, fractal, mix, smooth, srgb
    rng = np.random.default_rng(710)
    patches, fibre, dirt = fractal(rng, 6, 5), fractal(rng, 320, 2), fractal(rng, 10, 5)
    y, x = np.mgrid[0:SIZE, 0:SIZE]

    def box(name, grow=4):
        x0, y0, x1, y1 = ATLAS[name]
        return ((x >= x0 - grow) & (x < x1 + grow) & (y >= y0 - grow) & (y < y1 + grow)), np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y))

    def on(name, *parts):
        """Parts of a region (0..1) in the measures of drawing()."""
        x0, y0, x1, y1 = [c * 4 for c in ATLAS[name]]
        return [(x0 + s * (x1 - x0), y0 + t * (y1 - y0)) for s, t in parts]

    def rect(d, name, s0, t0, s1, t1, fill=255, **kw):
        (a, b), (c, e) = on(name, (s0, t0), (s1, t1))
        d.rectangle((a, b, c, e), fill=fill, **kw)

    def holes(d):                                                       # loudspeakers, microphones, seams
        for name, s0, s1, t0, t1, step, r in (("face_a", .16, .84, .10, .38, 46, 15), ("face_b", .10, .90, .045, .315, 52, 18)):
            (a, b), (c, e) = on(name, (s0, t0), (s1, t1))
            row = 0
            py = b
            while py <= e:
                px = a + (row % 2) * step / 2
                while px <= c:
                    d.ellipse((px - r, py - r, px + r, py + r), fill=255)
                    px += step
                py += step * .87
                row += 1
        for name, s, t in (("face_a", .5, .045), ("face_b", .90, .752)):
            (a, b), = on(name, (s, t))
            for k in range(-2, 3):
                d.rectangle((a + k * 18 - 5, b - 22, a + k * 18 + 5, b + 22), fill=255)

    def marks(d):                                                       # symbols on the keys, scales; no names
        arrow = lambda a, b, s: d.polygon([(a - 18 * s, b - 24), (a - 18 * s, b + 24), (a + 22 * s, b)], fill=255)
        for name in KEYS:
            (a, b), = on("key_" + name, (.5, .5))
            if name == "play":
                arrow(a, b, 1)
            elif name == "stop":
                d.rectangle((a - 22, b - 22, a + 22, b + 22), fill=255)
            elif name == "eject":
                d.polygon([(a - 26, b + 6), (a + 26, b + 6), (a, b - 28)], fill=255)
                d.rectangle((a - 26, b + 14, a + 26, b + 24), fill=255)
            else:
                for side in (-1, 1):
                    arrow(a + side * 20, b, 1 if name == "forward" else -1)
        (a, b), = on("red", (.5, .55))
        d.ellipse((a - 42, b - 42, a + 42, b + 42), fill=255)
        for name, t in (("face_a", .425), ("face_b", .33)):
            (a, b), (c, _) = on(name, (.12, t), (.88, t))
            d.line([(a, b), (c, b)], fill=255, width=9)
        for k in range(6):
            (a, b), = on("face_b", (.125 + k * .137, .800))
            d.ellipse((a - 9, b - 9, a + 9, b + 9), fill=255)

    def windows(d):
        rect(d, "door_a", .12, .20, .88, .72)
        rect(d, "door_b", .14, .22, .86, .70)
        rect(d, "face_b", .60, .735, .80, .772)                         # counter

    hole, mark, window = drawing(holes), drawing(marks), drawing(windows)
    part = tape_masks(ATLAS, ("tape_a", "tape_b"))
    looks = {"black": ((0.012, 0.012, 0.013), (0.055, 0.055, 0.057), (0.25, 0.25, 0.25), .45, 0),
             "silver": ((0.150, 0.152, 0.155), (0.060, 0.058, 0.052), (0.012, 0.012, 0.012), .5, 0),
             "worn": ((0.052, 0.050, 0.038), (0.165, 0.150, 0.115), (0.20, 0.19, 0.16), 1.3, 1)}
    for look, (colour, bare, print_, wear, dirty) in looks.items():
        a = np.ones((SIZE, SIZE, 3)) * np.asarray(colour) * (0.86 + 0.16 * patches + 0.22 * (fibre - 0.5))[..., None]
        dark = np.asarray((0.010, 0.010, 0.011))
        for name in ("recess", "inside"):
            a[box(name)[0]] = dark * 1.4
        a = np.where((box("key")[0] | box("side")[0])[..., None], a * 0.75, a)
        a[box("red")[0]] = (0.20, 0.012, 0.010)
        for name in ("face_a", "face_b", "door_a", "door_b", "key", "red", *("key_" + k for k in KEYS)):
            b, edge = box(name)
            a = mix(a, bare, np.where(b, smooth(1 - edge / 7 + (patches - .5) * .8 + (fibre - .5) * .5, .55, 1.1) * wear * .7, 0))
        a = mix(a, print_, mark * 0.8 * smooth(fibre, 0.05, 0.3 + dirty * .4))
        a = mix(a, dark * .4, hole * 0.95)
        glass = dark * 1.2 + 0.035 * smooth(np.sin((x + y) * .018), .55, 1.0)[..., None]
        a = a * (1 - window[..., None]) + glass * window[..., None]
        a = paint_tapes(a, ATLAS, ("tape_a", "tape_b"), part, fibre)
        if dirty:
            a = mix(a, (0.10, 0.072, 0.042), smooth(dirt, .48, .85) * 0.55)
        to_paa(srgb(a), f"{work}/recorder_{look}_co.png", f"{DATA}/recorder_{look}_co.paa")


def main():
    p = prop()
    p.save()
    write_text(os.path.join(DATA, "plastic.rvmat"), rvmat("tools/models", None, None, 0.22, 45))
    write_model_cfg(p.name, p.cfg())
    if "--no-paint" not in sys.argv:
        from paint import work_folder
        paint(work_folder())


if __name__ == "__main__":
    main()
