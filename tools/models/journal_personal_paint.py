#!/usr/bin/env python3
"""
Paints the textures of the personal journal with numpy and Pillow. Called by journal_personal.py; own work, no outside images.

Covers: brown, black, bloodstained (worn, light leather). Pages: clean and bloodstained, without writing. All looks share normal and gloss map.
The handwriting is made of random strokes: it can't be read and belongs to no language.
Colours are given as linear values, about half as bright as they should look (see the skill arma3-models).
"""

import math
import os
import random
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from journal_personal import COVER, DATA, DRAW_T, NAME, PAGES, SIZE, TEXT_S, WRITING
from props import to_paa

SEED = 1995
LOOKS = {   # leather, edges rubbed bare, elastic and ribbon
    "brown": dict(leather=(0.070, 0.030, 0.013), bare=(0.17, 0.090, 0.045), cloth=(0.030, 0.012, 0.008), wear=0.7, blood=False),
    "black": dict(leather=(0.012, 0.0115, 0.011), bare=(0.060, 0.052, 0.045), cloth=(0.080, 0.006, 0.006), wear=0.45, blood=False),
    "blood": dict(leather=(0.130, 0.072, 0.034), bare=(0.23, 0.150, 0.085), cloth=(0.030, 0.026, 0.020), wear=1.3, blood=True),
}
PAPER, LINING, INK, DRIED = (0.34, 0.285, 0.19), (0.16, 0.125, 0.075), (0.012, 0.016, 0.045), (0.050, 0.006, 0.004)


def noise(rng, cells, size=SIZE):
    """Smooth noise 0..1 with about this many cells across."""
    small = Image.fromarray((rng.random((cells + 3, cells + 3)) * 255).astype("uint8"))
    return np.asarray(small.resize((size, size), Image.BICUBIC), dtype=float) / 255


def fractal(rng, cells, octaves=4):
    out = sum(noise(rng, min(cells * 2 ** i, SIZE)) * 0.5 ** i for i in range(octaves))
    return (out - out.min()) / (out.max() - out.min())


def blur(a, r):
    lo, hi = float(a.min()), float(a.max())
    if hi - lo < 1e-9:
        return a
    img = Image.fromarray(((a - lo) / (hi - lo) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r))
    return np.asarray(img, dtype=float) / 255 * (hi - lo) + lo


def smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def mix(img, colour, mask):
    return img + (np.asarray(colour, dtype=float) - img) * mask[..., None]


def srgb(a):
    a = np.clip(a, 0, 1)
    return Image.fromarray((np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055) * 255 + 0.5).astype("uint8"))


def rect(name, atlas=COVER, grow=4):
    x0, y0, x1, y1 = atlas[name]
    return slice(y0 - grow, y1 + grow), slice(x0 - grow, x1 + grow)


def edge_distance(name, atlas=COVER):
    """Pixels to the edge of a region, everywhere else large."""
    x0, y0, x1, y1 = atlas[name]
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    d = np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y)).astype(float)
    return np.where(d > -5, np.maximum(d, 0), 1e3)


def normal_map(height, strength):
    gy, gx = np.gradient(height)
    n = np.dstack([-gx * strength, gy * strength, np.ones_like(height)])     # rows run down: green points down
    n[..., 1] *= -1
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return Image.fromarray(((n * 0.5 + 0.5) * 255 + 0.5).astype("uint8"))


def drawing(paint):
    """Draws at four times the size and returns a mask 0..1."""
    img = Image.new("L", (SIZE * 4, SIZE * 4), 0)
    paint(ImageDraw.Draw(img))
    return np.asarray(img.resize((SIZE, SIZE), Image.LANCZOS), dtype=float) / 255


# ---------- covers ----------

def stitching(d):
    x0, y0, x1, y1 = [c * 4 for c in COVER["front_a"]]
    i = 40
    for a, b, fixed, across in ((x0 + i, x1 - i, y0 + i, True), (x0 + i, x1 - i, y1 - i, True), (y0 + i, y1 - i, x1 - i, False)):
        p = a
        while p < b - 20:
            d.line([(p, fixed), (p + 20, fixed)] if across else [(fixed, p), (fixed, p + 20)], fill=255, width=8)
            p += 34


def grooves(d):
    x0, y0, x1, y1 = [c * 4 for c in COVER["front_a"]]
    d.rectangle((x0 + 84, y0 + 84, x1 - 84, y1 - 84), outline=255, width=7)
    d.rectangle((x0 + 100, y0 + 100, x1 - 100, y1 - 100), outline=160, width=4)
    for name in ("front_b", "back"):                                    # the hinge fold; the back is mirrored
        x0, y0, x1, y1 = [c * 4 for c in COVER[name]]
        x = x0 + 72 if name == "front_b" else x1 - 72
        d.line([(x, y0 - 16), (x, y1 + 16)], fill=220, width=16)
    cx, cy = [(COVER["button"][k] + COVER["button"][k + 2]) * 2 for k in (0, 1)]
    d.ellipse((cx - 44, cy - 44, cx + 44, cy + 44), outline=255, width=8)


def splatter(rng, spots):
    """Dried stains around the given (x, y, radius)."""
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    ragged, fine = fractal(rng, 14, 5), fractal(rng, 60, 3)
    m = np.zeros((SIZE, SIZE))
    for cx, cy, r in spots:
        d = np.hypot(x - cx, y - cy) / r
        m = np.maximum(m, smooth(1.35 - d - ragged * 0.8, 0.0, 0.10))
        for _ in range(26):
            a, far, size = rng.random() * 2 * math.pi, r * (0.6 + rng.random() * 0.9), 1.5 + rng.random() ** 3 * 9
            m = np.maximum(m, smooth(size - np.hypot(x - cx - math.cos(a) * far, y - cy - math.sin(a) * far), 0, 1.5))
    rim = np.clip(m - blur(m, 5), 0, 1)
    return m * (0.72 + 0.2 * fine) + rim * 0.35


def covers(work):
    rng = np.random.default_rng(SEED)
    cells, grain, patches = fractal(rng, 150, 3), fractal(rng, 330, 2), fractal(rng, 6, 5)
    creases = np.abs(fractal(rng, 9, 4) - 0.5)
    crease = smooth(0.012 - creases, 0, 0.012) * smooth(fractal(rng, 5, 2), 0.45, 0.7)
    stitch, groove = drawing(stitching), drawing(grooves)
    scratches = drawing(lambda d: [d.line([(x, y), (x + dx, y + dy)], fill=int(f), width=3) for x, y, dx, dy, f in zip(
        rng.integers(0, 4096, 130), rng.integers(0, 4096, 130), rng.integers(-150, 150, 130), rng.integers(-150, 150, 130),
        rng.integers(60, 200, 130))])

    edge = np.full((SIZE, SIZE), 1e3)
    for name in ("front_a", "front_b", "back", "spine_a", "spine_b", "strap", "button"):
        edge = np.minimum(edge, edge_distance(name))
    rubbed = smooth(1 - edge / 16 + (patches - 0.5) * 0.9 + (grain - 0.5) * 0.5, 0.45, 1.0)

    weave_y, weave_x = np.mgrid[0:SIZE, 0:SIZE]
    weave = 0.5 + 0.25 * np.sin(weave_x * 1.6) + 0.25 * np.sin(weave_y * 1.6 + weave_x * 0.8)
    height = cells * 1.3 + grain * 0.5 - groove * 2.2 + blur(stitch, 0.7) * 1.4 - crease * 1.6 - scratches * 0.4
    for name in ("band", "ribbon"):
        height[rect(name)] = weave[rect(name)] * 0.8
    height[rect("inside")] = grain[rect("inside")] * 0.35
    to_paa(normal_map(height, 0.55), f"{work}/cover_nohq.png", f"{DATA}/{NAME}_cover_nohq.paa")

    gloss = 0.22 + 0.18 * (1 - cells) + 0.20 * rubbed - 0.12 * groove
    for name in ("band", "ribbon", "inside"):
        gloss[rect(name)] = 0.04
    gloss = np.clip(gloss, 0, 1)
    smdi = np.dstack([np.ones_like(gloss), gloss, np.clip(0.35 + gloss * 0.5, 0, 1)])
    img = Image.fromarray((smdi * 255).astype("uint8")).resize((SIZE // 2, SIZE // 2), Image.LANCZOS)
    to_paa(img, f"{work}/cover_smdi.png", f"{DATA}/{NAME}_cover_smdi.paa")

    stains = splatter(np.random.default_rng(SEED + 1), [(250, 330, 95), (590, 90, 80), (700, 300, 100), (345, 700, 60), (60, 800, 70)])
    for look, c in LOOKS.items():
        base = np.ones((SIZE, SIZE, 3)) * np.asarray(c["leather"])
        a = base * (0.62 + 0.5 * patches + 0.35 * (cells - 0.5))[..., None]
        a = mix(a, c["bare"], np.clip(rubbed * c["wear"], 0, 0.9) * (0.6 + 0.4 * cells))
        a = mix(a, c["bare"], np.clip((scratches * 0.5 + crease * 0.45) * c["wear"], 0, 1))
        a *= (1 - groove * 0.55)[..., None]
        a = mix(a, np.asarray(c["bare"]) * 1.5, stitch * 0.85)
        y, x = rect("inside")
        lining = np.asarray(LINING) * (0.8 + 0.3 * patches[y, x] + 0.12 * grain[y, x])[..., None]
        a[y, x] = lining
        for name in ("band", "ribbon"):
            y, x = rect(name)
            a[y, x] = np.asarray(c["cloth"]) * (0.6 + 0.6 * weave[y, x])[..., None]
        if c["blood"]:
            a = mix(a, DRIED, np.clip(stains * 0.92, 0, 1))
        to_paa(srgb(a), f"{work}/{look}_co.png", f"{DATA}/{NAME}_{look}_co.paa")


# ---------- pages ----------

def scribble(d, rnd, x, y, x_end, size):
    """One line of joined-up strokes that only look like writing."""
    while x < x_end - size * 2:
        letters, pts, phase = rnd.randint(2, 9), [], rnd.random() * 6
        for i in range(letters):
            tall = rnd.choice((1, 1, 1, 1.1, 2.1, -1.8))
            for k in range(8):
                a = 2 * math.pi * k / 8
                h = (1 - math.cos(a)) / 2
                pts.append((x + (i + k / 8) * size * 0.72 + math.sin(a) * size * 0.26 + h * size * 0.25,
                            y - h * size * tall + math.sin(phase + i * 0.7) * size * 0.08))
        if pts[-1][0] > x_end:
            break
        d.line(pts, fill=rnd.randint(170, 245), width=6, joint="curve")
        x = pts[-1][0] + size * rnd.uniform(0.7, 1.2)
        if rnd.random() < 0.10:
            d.ellipse((x - size, y - 5, x - size + 7, y + 3), fill=220)


def writing(name):
    """Returns the painter of one page's lines, or of the sketch. Same measures as the page in the atlas, times four."""
    page = WRITING[name][0]
    x0, y0, x1, y1 = [c * 4 for c in PAGES[page]]
    a, b = [x0 + s * (x1 - x0) for s in TEXT_S[page]]

    def lines(d):
        rnd = random.Random(SEED + (page == "right"))
        scribble(d, rnd, b - 460, y0 + 134, b, 24)                      # date
        paragraph = 0
        for n in range(2, 27 if page == "left" else 17):
            y = y0 + 124 + n * 86
            paragraph += 1
            if paragraph > 5 and rnd.random() < 0.25:
                paragraph = 0
                continue
            end = b - (rnd.randint(200, 900) if paragraph > 4 else rnd.randint(0, 90))
            scribble(d, rnd, a + 14 + (70 if paragraph == 1 else rnd.randint(-8, 14)), y, end, 27)

    def sketch(d):                                                      # hills, a track, a house, a cross
        rnd = random.Random(SEED)
        top = y0 + DRAW_T[0] * (y1 - y0) - 40
        hill = [(a + 10 + t * (b - a - 20) / 40, top + 290 - 180 * abs(math.sin(t / 5.5)) ** 1.5 - rnd.randint(0, 14)) for t in range(41)]
        d.line(hill, fill=230, width=8, joint="curve")
        track = [(a + 160 + t * 26, top + 700 - t * 9.5 + 50 * math.sin(t / 4)) for t in range(36)]
        for p, q in zip(track[::2], track[1::2]):
            d.line([p, q], fill=220, width=7)
        hx, hy = a + 170, top + 570
        d.line([(hx, hy), (hx, hy - 80), (hx + 55, hy - 130), (hx + 110, hy - 80), (hx + 110, hy), (hx, hy)], fill=235, width=8)
        cx, cy = track[-1]
        for s in (-1, 1):
            d.line([(cx - 46, cy - 46 * s), (cx + 46, cy + 46 * s)], fill=255, width=14)
        d.ellipse((cx - 90, cy - 84, cx + 94, cy + 88), outline=240, width=8)
    return sketch if name == "drawing" else lines


def ink(work):
    """The default writing: illegible lines and a sketch, each on its own transparent texture."""
    for name, (page, (t0, t1), u) in WRITING.items():
        img = Image.new("L", (SIZE * 4, SIZE * 4), 0)
        writing(name)(ImageDraw.Draw(img))
        x0, y0, x1, y1 = [c * 4 for c in PAGES[page]]
        s0, s1 = TEXT_S[page]
        box = [round(c) for c in (x0 + s0 * (x1 - x0), y0 + t0 * (y1 - y0), x0 + s1 * (x1 - x0), y0 + t1 * (y1 - y0))]
        width, height = SIZE, SIZE // 2 if name == "drawing" else SIZE
        part = img.crop(box).resize((round(width * u), height), Image.LANCZOS)
        alpha = Image.new("L", (width, height), 0)
        alpha.paste(part, (0, 0))
        out = srgb(np.ones((height, width, 3)) * np.asarray(INK))
        out.putalpha(alpha.point(lambda v: int(v * 0.88)))
        to_paa(out, f"{work}/{name}_ca.png", f"{DATA}/{NAME}_{name}_ca.paa")


def pages(work):
    rng = np.random.default_rng(SEED + 2)
    patches, fibre, wave = fractal(rng, 5, 5), fractal(rng, 300, 2), fractal(rng, 4, 2)
    a = np.ones((SIZE, SIZE, 3)) * np.asarray(PAPER)
    a *= (0.88 + 0.18 * patches + 0.08 * (fibre - 0.5))[..., None]
    shade = np.zeros((SIZE, SIZE))
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    for name in ("left", "right"):
        d = edge_distance(name, PAGES)
        shade = np.maximum(shade, np.where(d < 900, smooth(1 - d / 34 + (patches - 0.5) * 0.8, 0.3, 1.3) * 0.5, 0))
        gutter = np.abs(x - (PAGES[name][2] if name == "left" else PAGES[name][0]))
        inside = d < 900
        a = np.where(inside[..., None], a * (1 - 0.55 * np.exp(-gutter / 16))[..., None], a)
    a = mix(a, np.asarray(PAPER) * (0.62, 0.5, 0.36), shade)
    # a ring from a tea glass
    r = np.hypot(x - 330, y - 520)
    ring = np.exp(-((r - 66) / 3.0) ** 2) * (0.35 + 0.65 * smooth(patches, 0.3, 0.7)) * (x < 448)
    a = mix(a, (0.12, 0.065, 0.025), ring * 0.45)
    # the edges of the stack: fine lines along it
    ys, xs = rect("edge", PAGES)
    lines = rng.random(ys.stop - ys.start)[:, None] * 0.55 + rng.random((ys.stop - ys.start, 1)) * 0.2
    drift = blur(noise(rng, 40), 2)[ys, xs]
    a[ys, xs] = np.asarray(PAPER) * (0.42 + 0.55 * lines + 0.30 * drift)[..., None] * (1, 0.95, 0.86)

    height = wave * 9 + fibre * 0.35
    height[ys, xs] = lines * 1.2
    img = normal_map(height, 0.5).resize((SIZE // 2, SIZE // 2), Image.LANCZOS)
    to_paa(img, f"{work}/pages_nohq.png", f"{DATA}/{NAME}_pages_nohq.paa")
    to_paa(srgb(a), f"{work}/pages_co.png", f"{DATA}/{NAME}_pages_co.paa")
    stains = splatter(np.random.default_rng(SEED + 3), [(850, 560, 150), (440, 600, 90), (500, 120, 40), (760, 670, 80)])
    a = mix(a, DRIED, np.clip(stains * 0.86, 0, 1))
    to_paa(srgb(a), f"{work}/pages_blood_co.png", f"{DATA}/{NAME}_pages_blood_co.paa")


def main():
    work = os.environ.get("PROP_WORK") or tempfile.mkdtemp(prefix="intel_props_")
    os.makedirs(work, exist_ok=True)
    covers(work)
    pages(work)
    ink(work)
    print("textures painted, PNGs in", work)


if __name__ == "__main__":
    main()
