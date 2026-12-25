#!/usr/bin/env python3
"""
Shared parts of the intel prop builders: a small mesh builder on top of mlod.py, materials, model.cfg and texture conversion.

Model space (Object Builder): x = right, y = up, z = forward, metres. Seen from above with z pointing up the page, x points right.
"""

import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlod  # noqa: E402

PAA_TOOL = os.environ.get("IMAGE_TO_PAA", r"D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe")
SHADOW, GEOMETRY, MEMORY, VIEW_GEOMETRY, FIRE_GEOMETRY = 1e4, 1e13, 1e15, 6e15, 7e15


def unit(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return [c / n for c in v]


class Lod:
    """Collects faces. Points at the same place with the same selections are shared, so every closed shape is closed."""

    def __init__(self):
        self.points, self.psel, self.normals, self.faces = [], [], [], []
        self._points, self._normals = {}, {}

    def point(self, p, sels=()):
        key = (tuple(round(c, 6) for c in p), frozenset(sels))
        if key not in self._points:
            self._points[key] = len(self.points)
            self.points.append([float(c) for c in p])
            self.psel.append(set(sels))
        return self._points[key]

    def _normal(self, n):
        n = [-c for c in unit(n)]               # stored normals point into the body
        key = tuple(round(c, 5) for c in n)
        if key not in self._normals:
            self._normals[key] = len(self.normals)
            self.normals.append(n)
        return self._normals[key]

    def face(self, pts, normals, uvs, tex="", mat="", sels=()):
        """pts: 3 or 4 positions. normals: the outward normal, one for the face or one per corner."""
        if not isinstance(normals[0], (list, tuple)):
            normals = [normals] * len(pts)
        keep = [i for i in range(len(pts)) if any(abs(pts[i][k] - pts[i - 1][k]) > 1e-6 for k in range(3))]
        if len(keep) < 3:
            return
        pts, normals, uvs = ([seq[i] for i in keep] for seq in (pts, normals, uvs))
        u, v = [pts[1][k] - pts[0][k] for k in range(3)], [pts[2][k] - pts[0][k] for k in range(3)]
        cross = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        out = [sum(n[k] for n in normals) for k in range(3)]
        if sum(a * b for a, b in zip(cross, out)) > 0:
            pts, normals, uvs = pts[::-1], normals[::-1], uvs[::-1]
        verts = [[self.point(p, sels), self._normal(n), float(s), float(t)] for p, n, (s, t) in zip(pts, normals, uvs)]
        self.faces.append(dict(verts=verts, spare=[[0, 0, 0.0, 0.0]] * (4 - len(verts)), flags=0, tex=tex, mat=mat,
                               sel={s: 1 for s in sels}, uv2=None))

    def fan(self, pts, normal, uvs, *args):
        """A flat convex polygon."""
        for i in range(1, len(pts) - 1):
            self.face([pts[0], pts[i], pts[i + 1]], normal, [uvs[0], uvs[i], uvs[i + 1]], *args)

    def box(self, lo, hi, tex="", mat="", sels=(), uv=None):
        """uv: function (axis, x, y, z) -> (u, v)."""
        uv = uv or (lambda ax, x, y, z: (0.0, 0.0))
        for ax in range(3):
            a1, a2 = [k for k in range(3) if k != ax]
            for side in (0, 1):
                pts = []
                for c1, c2 in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    p = [0.0] * 3
                    p[ax], p[a1], p[a2] = (lo, hi)[side][ax], (lo, hi)[c1][a1], (lo, hi)[c2][a2]
                    pts.append(p)
                n = [0.0] * 3
                n[ax] = 2.0 * side - 1
                self.face(pts, n, [uv(ax, *p) for p in pts], tex, mat, sels)

    def out(self, res, props=(), mass=None, sharp=False, uv=True):
        if res == SHADOW:       # the game leaves out every other polygon: "Shadow polygon doesn't have 3 vertices"
            self.faces = [dict(f, verts=[f["verts"][0], f["verts"][i], f["verts"][i + 1]], spare=[[0, 0, 0.0, 0.0]])
                          for f in self.faces for i in range(1, len(f["verts"]) - 1)]
        names = sorted({n for s in self.psel for n in s})
        pts = [dict(pos=p, flag=0, sel={n: 1 for n in s}, mass=mass / len(self.points) if mass else None)
               for p, s in zip(self.points, self.psel)]
        tags = []
        if sharp:
            edges = {tuple(sorted((f["verts"][k - 1][0], f["verts"][k][0]))) for f in self.faces for k in range(len(f["verts"]))}
            tags.append((1, "#SharpEdges#", "edges", b"".join(mlod.struct.pack("<2i", *e) for e in sorted(edges))))
        tags += [(1, n, "sel", b"") for n in names]
        tags += [(1, "#Property#", "raw", k.encode().ljust(64, b"\0") + v.encode().ljust(64, b"\0")) for k, v in props]
        if mass:
            tags.append((1, "#Mass#", "mass", b""))
        if uv:
            tags.append((1, "#UVSet#", "uvset", b"\0\0\0\0"))
        tags.append((1, "#EndOfFile#", "eof", b""))
        return dict(res=float(res), version=(28, 256), flags=0, points=pts, normals=self.normals or [[0.0, 1.0, 0.0]],
                    faces=self.faces, tags=tags)


# ---------- shapes ----------

def block(w, h, y0, y1, bone, inset=.003):
    """A shadow box around the middle, inset from the edges of a part w x h."""
    return (-w / 2 + inset, y0, -h / 2 + inset), (w / 2 - inset, y1, h / 2 - inset), bone


SIZE = 1024         # of every texture atlas, pixels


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


def slab(lod, x0, x1, z0, z1, y0, y1, r, steps, chamfer, top, bottom, side, look, sels, around=False):
    """A flat plate with round corners. top, bottom, side: texture regions; the bottom is mirrored, so it reads right when turned over.
    around: the side region runs once around the edge, else the edge shows the region as seen from above."""
    ring = outline(x0, x1, z0, z1, r, steps)
    uv = lambda f, x, z, mirror: f(*((1 - (x - x0) / (x1 - x0)) if mirror else (x - x0) / (x1 - x0), 1 - (z - z0) / (z1 - z0)))
    c = chamfer
    pts = lambda inset, y: [(x - nx * inset, y, z - nz * inset) for x, z, nx, nz in ring]
    levels = [(pts(c, y0), -1), (pts(0, y0 + c), 0), (pts(0, y1 - c), 0), (pts(c, y1), 1)] if c else [(pts(0, y0), 0), (pts(0, y1), 0)]
    lod.fan(levels[-1][0], (0, 1, 0), [uv(top, p[0], p[2], False) for p in levels[-1][0]], *look, sels)
    lod.fan(levels[0][0], (0, -1, 0), [uv(bottom, p[0], p[2], True) for p in levels[0][0]], *look, sels)
    n, way = len(ring), [0.0]
    for i in range(n):
        way.append(way[-1] + math.dist(ring[i][:2], ring[(i + 1) % n][:2]))
    for (low, ylow), (high, yhigh) in zip(levels, levels[1:]):
        up = ylow + yhigh                                           # -1, 0, 1: chamfer below, side, chamfer above
        for i in range(n):
            j = (i + 1) % n
            corner = [low[i], low[j], high[j], high[i]]
            nrm = [(ring[k][2], up, ring[k][3]) for k in (i, j, j, i)]
            uvs = [side(way[k] / way[-1], 1 - (p[1] - y0) / (y1 - y0)) if around else uv(side, p[0], p[2], False) for k, p in zip((i, i + 1, i + 1, i), corner)]
            lod.face(corner, nrm, uvs, *look, sels)


def sheet(lod, xs, zs, height, thick, top, bottom, look, sels, mirror="z"):
    """A sheet of paper over a grid. height(x, z): its lower side. The lower side is mirrored for turning it over: "x" to the left, "z" to the top."""
    x0, x1, z0, z1 = xs[0], xs[-1], zs[0], zs[-1]
    s, t = lambda x: (x - x0) / (x1 - x0), lambda z: 1 - (z - z0) / (z1 - z0)
    under = (lambda x, z: bottom(s(x), 1 - t(z))) if mirror == "z" else (lambda x, z: bottom(1 - s(x), t(z)))

    def normal(x, z, side):
        d = 1e-4
        return (-side * (height(x + d, z) - height(x - d, z)) / (2 * d), side, -side * (height(x, z + d) - height(x, z - d)) / (2 * d))
    for a, b in zip(xs, xs[1:]):
        for c, e in zip(zs, zs[1:]):
            q = [(a, c), (b, c), (b, e), (a, e)]
            for tri in ((0, 1, 2), (0, 2, 3)):
                k = [q[i] for i in tri]
                lod.face([(x, height(x, z) + thick, z) for x, z in k], [normal(x, z, 1) for x, z in k], [top(s(x), t(z)) for x, z in k], *look, sels)
                lod.face([(x, height(x, z), z) for x, z in k], [normal(x, z, -1) for x, z in k], [under(x, z) for x, z in k], *look, sels)
    edge = [((a, zs[0]), (b, zs[0]), (0, 0, -1)) for a, b in zip(xs, xs[1:])] + [((a, zs[-1]), (b, zs[-1]), (0, 0, 1)) for a, b in zip(xs, xs[1:])]
    edge += [((xs[0], a), (xs[0], b), (-1, 0, 0)) for a, b in zip(zs, zs[1:])] + [((xs[-1], a), (xs[-1], b), (1, 0, 0)) for a, b in zip(zs, zs[1:])]
    for (xa, za), (xb, zb), n in edge:
        uv = [top(s(xa), t(za)), top(s(xb), t(zb))]
        lod.face([(xa, height(xa, za), za), (xb, height(xb, zb), zb), (xb, height(xb, zb) + thick, zb), (xa, height(xa, za) + thick, za)],
                 n, uv + uv[::-1], *look, sels)


def overlay(lod, xs, zs, height, u, v, look, sels, down=False):
    """A transparent face for writing. It shows the left u and the upper v of its texture. down: on the lower side of a part that turns over to the top, "x": to the left."""
    s = lambda x: u * ((xs[-1] - x) if down == "x" else (x - xs[0])) / (xs[-1] - xs[0])
    t = lambda z: v * ((z - zs[0]) if down is True else (zs[-1] - z)) / (zs[-1] - zs[0])
    for a, b in zip(xs, xs[1:]):
        for c, e in zip(zs, zs[1:]):
            for q in ([(a, c), (b, c), (b, e)], [(a, c), (b, e), (a, e)]):
                lod.face([(x, height(x, z), z) for x, z in q], (0, -1 if down else 1, 0), [(s(x), t(z)) for x, z in q], *look, sels)


def picture(lod, x0, x1, z0, z1, y, crop, look, sels, down=False):
    """A flat face that shows a part of its texture (left, upper, right, lower). down: see overlay()."""
    a, b, c, e = crop
    s = lambda x: a + (c - a) * ((x1 - x) if down == "x" else (x - x0)) / (x1 - x0)
    t = lambda z: b + (e - b) * ((z - z0) if down is True else (z1 - z)) / (z1 - z0)
    q = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    lod.face([(x, y, z) for x, z in q], (0, -1 if down else 1, 0), [(s(x), t(z)) for x, z in q], *look, sels)


def card(lod, x0, x1, z0, z1, y0, y1, top, bottom, look, sels, hole=None):
    """A stiff card that turns over to the top. hole: (x0, x1, z0, z1) of the upper side that is left out, for a picture()."""
    s, t = lambda x: (x - x0) / (x1 - x0), lambda z: (z1 - z) / (z1 - z0)
    a, b, c, e = hole or (x0, x0, z0, z1)
    for xa, xb, za, zb in ((x0, a, z0, z1), (b, x1, z0, z1), (a, b, z0, c), (a, b, e, z1)):
        if xb - xa > 1e-6 and zb - za > 1e-6:
            q = [(xa, za), (xb, za), (xb, zb), (xa, zb)]
            lod.face([(x, y1, z) for x, z in q], (0, 1, 0), [top(s(x), t(z)) for x, z in q], *look, sels)
    q = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    lod.face([(x, y0, z) for x, z in q], (0, -1, 0), [bottom(s(x), 1 - t(z)) for x, z in q], *look, sels)
    for (xa, za), (xb, zb), n in zip(q, q[1:] + q[:1], ((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0))):
        uv = [top(s(xa), t(za)), top(s(xb), t(zb))]
        lod.face([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], n, uv + uv[::-1], *look, sels)


def pivot(lod, v, y, look):
    """A speck inside the card for the bone lift_<v>: every LOD has to hold all bones up to the last one it uses."""
    d = 0.0001
    lod.face([(-d, y, -d), (d, y, -d), (0, y, d)], (0, 1, 0), [(0, 0)] * 3, *look, {"camo", "lift_" + v})


def turn_over(axes, moves, v, thick, lift):
    """Bones lift_<v> (parent) and card_<v>: the card goes up, turns over its upper edge and comes down again."""
    axes["lift_axis"] = ((0, 0, 0), (0, 0.01, 0))
    axes[f"card_{v}_axis"] = ((-0.05, thick / 2, 0), (0.05, thick / 2, 0))
    moves["lift_" + v] = [("lift_axis", "translation", 0, .35, lift / 0.01), ("lift_axis", "translation", .65, 1, -lift / 0.01)]
    moves["card_" + v] = [(f"card_{v}_axis", "rotation", .15, .85, math.pi)]


# ---------- a whole prop ----------

DATA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "addons", "intel_props", "data"))
PREFIX = "zrn\\mum\\addons\\intel_props\\data\\"
ADDON = "intel_props"


def use_addon(name):
    """Builds into another addon than intel_props. Call it right after the import, before DATA and PREFIX are used."""
    global DATA, PREFIX, ADDON
    DATA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "addons", name, "data"))
    PREFIX, ADDON = f"zrn\\mum\\addons\\{name}\\data\\", name


class Prop:
    """
    visual: function detail (1..3) -> Lod
    boxes:  [(lo, hi, bone or None)] for collision, shadow and bullets
    bones:  {bone: parent or ""}, those of the boxes first
    axes:   {name: (from, to)}
    moves:  {bone: [(axis, "rotation" or "translation", from, to (parts of "open"), value)]}
    fire:   the material of the fire geometry
    shadow: [(lo, hi, bone)] if the variants need their own, [] for something as flat as paper. Must stay inside the visible model,
            also below recesses. Without it: the boxes, a little smaller
    variants: {letter: [bones]}, hidden by the animation source hide_<letter>
    """

    def __init__(self, name, visual, boxes, bones, axes, moves, variants, sections, mass, action, fire="fire_paper", shadow=None):
        self.name, self.visual, self.boxes, self.bones, self.axes, self.moves = name, visual, boxes, bones, axes, moves
        self.variants, self.sections, self.mass, self.action, self.fire = variants, sections, mass, action, fire
        self.shadow = shadow

    def solid(self, material="", component=True, shrink=0.0, boxes=None):
        lod = Lod()
        for k, (lo, hi, bone) in enumerate(boxes or self.boxes, 1):
            m = [min(shrink, (b - a) / 4) for a, b in zip(lo, hi)]
            lod.box([a + d for a, d in zip(lo, m)], [b - d for b, d in zip(hi, m)], "", material,
                    ({f"Component{k:02d}"} if component else set()) | ({bone} if bone else set()))
        return lod

    def memory(self):
        lod = Lod()
        for name, (p, q) in self.axes.items():
            lod.point(p, {name})
            lod.point(q, {name + "_end"})
        lod.point(self.action, {"action"})
        for bone in self.bones:
            lod.point((0, 0.001, 0), {bone})
        return lod

    def save(self):
        auto = (("autocenter", "0"),)
        dark = (("lodnoshadow", "1"),) if self.shadow == [] else ()
        lods = [self.visual(1).out(1, auto + dark), self.visual(2).out(2, dark), self.visual(3).out(3, dark)]
        if self.shadow is None:
            lods.append(self.solid(component=False, shrink=0.0015).out(SHADOW, sharp=True))
        elif self.shadow:
            lods.append(self.solid(component=False, boxes=self.shadow).out(SHADOW, sharp=True))
        lods.append(self.solid().out(GEOMETRY, auto + (("class", "house"), ("map", "hide")), self.mass, True))
        lods.append(self.memory().out(MEMORY, uv=False))
        lods.append(self.solid().out(VIEW_GEOMETRY, sharp=True))
        lods.append(self.solid(PREFIX + self.fire + ".rvmat").out(FIRE_GEOMETRY, sharp=True))
        os.makedirs(DATA, exist_ok=True)
        mlod.save(dict(version=257, lods=lods), os.path.join(DATA, self.name + ".p3d"))

    def cfg(self):
        """The parts of model.cfg: skeleton and model."""
        anims = []
        for bone, moves in self.moves.items():
            for i, (axis, kind, lo, hi, value) in enumerate(moves):
                key = "angle" if kind == "rotation" else "offset"
                anims.append(animation(f"{bone}_{i}", dict(type=f'"{kind}"', source='"open"', selection=f'"{bone}"', begin=f'"{axis}"', end=f'"{axis}_end"',
                                                          memory=1, minValue=f"{lo:g}", maxValue=f"{hi:g}", **{key + "0": 0, key + "1": f"{value:.6g}"})))
        for letter, bones in self.variants.items():
            for bone in bones:
                anims.append(animation(f"{bone}_hide", dict(type='"hide"', source=f'"hide_{letter}"', selection=f'"{bone}"',
                                                            minValue=0, maxValue=1, hideValue=0.5)))
        return cfg_part(self.name, ", ".join(f'"{b}", "{p}"' for b, p in self.bones.items()), self.sections, "\n".join(anims))


def animation(name, values):
    return f"            class {name} {{\n" + "".join(f"                {k} = {v};\n" for k, v in values.items()) + "            };"


def cfg_part(name, bones, sections, anims):
    skeleton = f"""    class mum_{ADDON}_{name}_skeleton: Default {{
        skeletonBones[] = {{{bones}}};
    }};
"""
    model = f"""    class {name}: Default {{
        skeletonName = "mum_{ADDON}_{name}_skeleton";
        sections[] = {{{", ".join(f'"{s}"' for s in sections)}}};
        class Animations {{
{anims}
        }};
    }};
"""
    return skeleton, model


def write_model_cfg(name, part):
    """All models of a folder share one model.cfg: every builder leaves its part in tools/models/cfg and writes the whole file again."""
    parts = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cfg", *([] if ADDON == "intel_props" else [ADDON]))
    os.makedirs(parts, exist_ok=True)
    for kind, text in zip(("skeleton", "model"), part):
        write_text(os.path.join(parts, f"{name}.{kind}.hpp"), text)
    read = lambda kind: "".join(open(os.path.join(parts, f), encoding="utf-8").read() for f in sorted(os.listdir(parts)) if f.endswith(f".{kind}.hpp"))
    write_text(os.path.join(DATA, "model.cfg"), f"""// generated by tools/models, see the script with the name of the model
class CfgSkeletons {{
    class Default {{
        isDiscrete = 1;
        skeletonInherit = "";
        skeletonBones[] = {{}};
    }};
{read("skeleton")}}};

class CfgModels {{
    class Default {{
        sectionsInherit = "";
        sections[] = {{}};
        skeletonName = "";
    }};
{read("model")}}};
""")


# ---------- files ----------

def write_text(path, text):
    with open(path, "w", newline="\r\n", encoding="utf-8") as fh:
        fh.write(text)


def to_paa(img, png, paa):
    """Saves a Pillow image and converts it. The ending of the name (_co, _nohq, _smdi) decides about the compression."""
    img.save(png)
    if os.path.exists(paa):
        os.remove(paa)
    subprocess.run([PAA_TOOL, os.path.abspath(png), os.path.abspath(paa)], check=True, capture_output=True)
    if not os.path.exists(paa):
        raise RuntimeError(f"ImageToPAA wrote no {paa}")


_STAGE = """class Stage%d {
    texture = "%s";
    uvSource = "tex";
    class uvTransform {
        aside[] = {1,0,0};
        up[] = {0,1,0};
        dir[] = {0,0,0};
        pos[] = {0,0,0};
    };
};
"""


def rvmat(source, nohq=None, smdi=None, specular=0.3, power=60, fresnel="1.3,0.4"):
    head = (f"// generated by {source}\nambient[] = {{1,1,1,1}};\ndiffuse[] = {{1,1,1,1}};\nforcedDiffuse[] = {{0,0,0,0}};\n"
            f"emmisive[] = {{0,0,0,1}};\nspecular[] = {{{specular},{specular},{specular},1}};\nspecularPower = {power};\n"
            'PixelShaderID = "Super";\nVertexShaderID = "Super";\n')
    stages = (nohq or "#(argb,8,8,3)color(0.5,0.5,1,1,NOHQ)", "#(argb,8,8,3)color(0.5,0.5,0.5,0.5,DT)",
              "#(argb,8,8,3)color(0,0,0,0,MC)", "#(argb,8,8,3)color(1,1,1,1,AS)",
              smdi or "#(argb,8,8,3)color(1,0.05,0.3,1,SMDI)", f"#(ai,64,64,1)fresnel({fresnel})", "a3\\data_f\\env_land_co.paa")
    return head + "".join(_STAGE % (i, s) for i, s in enumerate(stages, 1))


def fire_rvmat(source, surface):
    return (f"// generated by {source}\nambient[] = {{1,1,1,1}};\ndiffuse[] = {{1,1,1,1}};\nforcedDiffuse[] = {{0,0,0,0}};\n"
            "emmisive[] = {0,0,0,1};\nspecular[] = {0,0,0,1};\nspecularPower = 0;\n"
            'PixelShaderID = "Normal";\nVertexShaderID = "Basic";\n'
            f'surfaceInfo = "a3\\data_f\\penetration\\{surface}.bisurf";\n')
