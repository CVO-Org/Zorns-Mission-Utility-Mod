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
