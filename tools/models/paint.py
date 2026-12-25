#!/usr/bin/env python3
"""
Shared parts of the texture painters: noise, colours, normal maps, stains and handwriting. numpy and Pillow, no outside images.
Colours are linear values, about half as bright as they should look (see the skill arma3-models).
"""

import math
import os
import random
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from props import DATA, SIZE, to_paa

INK, DRIED = (0.012, 0.016, 0.045), (0.050, 0.006, 0.004)


def work_folder():
    work = os.environ.get("PROP_WORK") or tempfile.mkdtemp(prefix="intel_props_")
    os.makedirs(work, exist_ok=True)
    return work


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


def handwriting(work, name, u=1.0, v=1.0, rows=16, seed=1, last=1.0, size=512, colour=INK):
    """Illegible writing on a transparent, square texture: on its left u and upper v. last: how far down the lines go. Saves <name>_ca."""
    big = size * 4
    img, rnd = Image.new("L", (big, big), 0), random.Random(seed)
    d, pitch, width = ImageDraw.Draw(img), big / rows, u * big
    letter, n, paragraph = pitch * 0.31, 1, 0
    while (n + 0.35) * pitch < v * big * last:
        paragraph += 1
        if paragraph > 4 and rnd.random() < 0.3:
            paragraph = 0
        else:
            end = width * (rnd.uniform(0.45, 0.9) if paragraph > 3 else rnd.uniform(0.94, 0.99))
            scribble(d, rnd, letter + (pitch if paragraph == 1 else rnd.random() * letter * 0.4), n * pitch, end, letter)
        n += 1
    alpha = img.resize((size, size), Image.LANCZOS)
    out = srgb(np.ones((size, size, 3)) * np.asarray(colour))
    out.putalpha(alpha.point(lambda a: int(a * 0.88)))
    to_paa(out, f"{work}/{name}_ca.png", f"{DATA}/{name}_ca.paa")


def area(atlas, name, grow=4):
    """(mask of a region with its bleed, distance to its edge in pixels)"""
    x0, y0, x1, y1 = atlas[name]
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    mask = (x >= x0 - grow) & (x < x1 + grow) & (y >= y0 - grow) & (y < y1 + grow)
    return mask, np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y)).astype(float)


def place(atlas, name, s, t):
    """A point of a region (0..1) in the measures of drawing()."""
    x0, y0, x1, y1 = [c * 4 for c in atlas[name]]
    return x0 + s * (x1 - x0), y0 + t * (y1 - y0)


def words(d, rnd, a, b, y, h, fill=200):
    """Short bars instead of printed words."""
    while a < b - h:
        n = rnd.randint(int(h * 1.5), int(h * 6))
        d.rectangle((a, y, min(a + n, b), y + h), fill=fill)
        a += n + h


def surface(rng, colour, patches, fibre, contrast=0.3):
    return np.ones((SIZE, SIZE, 3)) * np.asarray(colour) * (0.82 + 0.24 * patches + contrast * (fibre - 0.5))[..., None]


DOTS = {"0": "7555557", "1": "2622227", "2": "7117447", "3": "7117117", "4": "5557111", "5": "7447117", "6": "7447557", "7": "7112222", "8": "7557557",
        "9": "7557117", "*": "0052500", "#": "0575750", ":": "0020200", "-": "0007000", " ": "0000000"}


def digits(d, text, x, y, px, fill=255, gap=0):
    """Dot matrix digits, 3 x 7 dots of px pixels each. No letters, so it belongs to no language."""
    for c in text:
        for row, bits in enumerate(DOTS[c]):
            for k in range(3):
                if int(bits) >> (2 - k) & 1:
                    d.rectangle((x + k * px, y + row * px, x + (k + 1) * px - 1 - gap, y + (row + 1) * px - 1 - gap), fill=fill)
        x += 4 * px
