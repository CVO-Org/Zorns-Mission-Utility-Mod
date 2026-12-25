#!/usr/bin/env python3
"""
Checks MLOD models before Arma does: what the game only reports as a line in the log, or not at all.

    python check_p3d.py addons/props/data/*.p3d
    python check_p3d.py addons/props/data/*.p3d --root zrn\\mymod=.      # also: do textures and materials of the mod exist

Per model: LODs that are missing, winding and normals, geometry that is not closed or not convex, components, mass, autocenter,
model.cfg (entry, sections, bones, the axes of the animations, the order of the bones), paths. ERROR = will not work or fills the
log; WARN = look at it. Ends with exit code 1 if there is an ERROR.
"""

import argparse
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlod  # noqa: E402

NAMES = {1e13: "geometry", 1e15: "memory", 6e15: "view geometry", 7e15: "fire geometry"}


def lod_name(res):
    for r, n in NAMES.items():
        if abs(res / r - 1) < .01:
            return n
    if 9000 < res < 20000:
        return f"shadow {res - 10000:g}"
    return f"visual {res:g}" if res < 1000 else f"lod {res:g}"


def sub(a, b):
    return [a[k] - b[k] for k in range(3)]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


# ---------- model.cfg ----------

def parse(text):
    """The classes of a config as nested dicts: {name: {"": parent, key: value or [values], class: {...}}}. No macros."""
    text = re.sub(r"/\*.*?\*/|//[^\n]*", "", text, flags=re.S)
    tok = re.findall(r'"[^"]*"|[{}\[\];:=,]|[^\s{}\[\];:=,"]+', text)
    i = 0

    def body():
        nonlocal i
        out = {}
        while i < len(tok) and tok[i] != "}":
            if tok[i] == "class":
                name, i = tok[i + 1], i + 2
                parent = ""
                if tok[i] == ":":
                    parent, i = tok[i + 1], i + 2
                if tok[i] == "{":
                    i += 1
                    out[name.lower()] = {"": parent.lower(), **body()}
                    i += 1
            elif tok[i] == ";":
                i += 1
            else:
                key = tok[i].lower()
                while tok[i] != "=":
                    i += 1
                i += 1
                val = []
                while tok[i] != ";":
                    if tok[i] not in "{},":
                        val.append(tok[i].strip('"'))
                    i += 1
                out[key] = val
        return out
    return body()


def inherited(classes, name, key, default=None):
    seen = set()
    while name and name in classes and name not in seen:
        seen.add(name)
        if key in classes[name]:
            return classes[name][key]
        name = classes[name][""]
    return default


def bone_order(pairs):
    """The game's numbers of the bones: depth first, children right after their parent, in the order of the list."""
    out = []

    def add(parent):
        for b, p in pairs:
            if p == parent and b not in out:
                out.append(b)
                add(b)
    add("")
    return out


# ---------- checks ----------

def check(path, roots):
    problems = []

    def say(level, text):
        problems.append((level, text))

    model = mlod.load(path)
    lods = [(lod_name(l["res"]), l) for l in model["lods"]]
    have = {n for n, _ in lods}
    for n in ("geometry", "memory"):
        if n not in have:
            say("WARN", f"no {n} LOD")
    if not any(n.startswith("shadow") for n in have):
        say("WARN", "no shadow volume")
    if "fire geometry" not in have and "geometry" in have:
        say("WARN", "no fire geometry: bullets use the geometry, without a surface")

    sels = {}       # LOD -> selections that hold something
    for n, l in lods:
        on = {s for e in l["points"] + l["faces"] for s, w in e["sel"].items() if w}
        sels[n] = on
        solid = not n.startswith("visual") and n != "memory"
        P = [p["pos"] for p in l["points"]]
        normals = 0
        for f in l["faces"]:
            a, b, c = (P[v[0]] for v in f["verts"][:3])
            g = cross(sub(b, a), sub(c, a))
            size = dot(g, g) ** .5
            if size > 1e-12 and all(dot(g, l["normals"][v[1]]) < 0 for v in f["verts"]):
                normals += 1
        if normals:
            # a few in a visual LOD are tiny faces of round shapes, whose averaged normals tip over
            few = not solid and normals < .02 * len(l["faces"])
            say("WARN" if few else "ERROR", f"{n}: {normals} of {len(l['faces'])} faces: winding and stored normal point to different sides")

        if solid and l["faces"]:
            # closed: every edge once in each direction. Inside out: the volume has the wrong sign
            edges, volume = {}, 0.0
            for f in l["faces"]:
                v = [q[0] for q in f["verts"]]
                for k in range(len(v)):
                    edges[v[k - 1], v[k]] = edges.get((v[k - 1], v[k]), 0) + 1
                for k in range(1, len(v) - 1):
                    volume += dot(P[v[0]], cross(P[v[k]], P[v[k + 1]])) / 6
            bad = [e for e, c in edges.items() if c != 1 or edges.get(e[::-1]) != 1]
            if bad:
                say("ERROR", f"{n}: not closed, {len(bad)} open or doubled edges (do the faces share their points?)")
            elif volume > 0:
                say("ERROR", f"{n}: inside out")

        if n.startswith("shadow"):
            other = sum(1 for f in l["faces"] if len(f["verts"]) != 3)
            if other:
                say("ERROR", f"{n}: {other} faces are no triangles, the game leaves them out")
        if solid and not n.startswith("shadow"):
            comps = sorted(s for s in on if re.fullmatch(r"(?i)component\d+", s))
            loose = sum(1 for p in l["points"] if not any(p["sel"].get(c) for c in comps))
            if not comps:
                say("ERROR", f"{n}: no ComponentNN selections, nothing collides")
            elif loose:
                say("ERROR", f"{n}: {loose} points in no component")
            for c in comps:
                pts = [p["pos"] for p in l["points"] if p["sel"].get(c)]
                hollow = 0
                for f in l["faces"]:
                    if f["sel"].get(c):
                        a, b, d = (P[v[0]] for v in f["verts"][:3])
                        g = cross(sub(b, a), sub(d, a))
                        s = dot(g, g) ** .5 or 1
                        hollow += any(dot(g, sub(q, a)) / s < -.001 for q in pts)      # a point outside of this face
                if hollow:
                    say("ERROR", f"{n}: {c} is not convex")

        props = {}
        for _, name, _, raw in l["tags"]:
            if name == "#Property#":
                props[raw[:64].split(b"\0")[0].decode().lower()] = raw[64:].split(b"\0")[0].decode()
        if n == "geometry":
            mass = sum(p["mass"] or 0 for p in l["points"])
            if mass <= 0:
                say("ERROR", "geometry: no mass")
            if props.get("autocenter") != "0":
                say("WARN", "geometry: no property autocenter = 0, the game moves the origin to the middle")
        if roots:
            for t in {f[k] for f in l["faces"] for k in ("tex", "mat")}:
                low = t.lower().lstrip("\\")
                for prefix, folder in roots:
                    if low.startswith(prefix):
                        file = os.path.join(folder, *low[len(prefix):].strip("\\").split("\\"))
                        if not os.path.exists(file) and not os.path.exists(os.path.splitext(file)[0] + ".png"):
                            say("ERROR", f"{n}: {t} doesn't exist")

    # model.cfg
    cfg_path, name = os.path.join(os.path.dirname(path) or ".", "model.cfg"), os.path.splitext(os.path.basename(path))[0].lower()
    if not os.path.exists(cfg_path):
        say("ERROR", "no model.cfg next to it: the game falls back to the global CfgModels >> Default")
        return lods, problems
    cfg = parse(open(cfg_path, encoding="utf-8", errors="replace").read())
    models, skeletons = cfg.get("cfgmodels", {}), cfg.get("cfgskeletons", {})
    if name not in models:
        say("ERROR", f"model.cfg has no class {name}")
        return lods, problems
    visual = {s for n, on in sels.items() if n.startswith("visual") for s in map(str.lower, on)}
    for s in inherited(models, name, "sections", []):
        if s.lower() not in visual:
            say("WARN", f"section {s} is in no visual LOD")
    skeleton = (inherited(models, name, "skeletonname", [""]) or [""])[0].lower()
    flat = [b.lower() for b in inherited(skeletons, skeleton, "skeletonbones", []) or []]
    pairs = list(zip(flat[::2], flat[1::2]))
    order = bone_order(pairs)
    for b, p in pairs:
        if b not in order:
            say("ERROR", f"bone {b}: its parent {p} doesn't exist")
    if len(order) and flat and [b for b, _ in pairs] != order:
        say("WARN", "skeletonBones: children don't follow right after their parent, the game numbers them differently than the list")
    memory = {s.lower() for s in sels.get("memory", ())}
    for a, c in (inherited(models, name, "animations", {}) or {}).items():
        if not isinstance(c, dict):
            continue
        bone = (c.get("selection") or [""])[0].lower()
        if bone not in order:
            say("ERROR", f"animation {a}: {bone or 'its selection'} is no bone")
        for k in ("axis", "begin", "end"):
            p = (c.get(k) or [""])[0].lower()
            if p and p not in memory:
                say("ERROR", f"animation {a}: {p} is not in the memory LOD")
    for n, on in sels.items():
        used = [order.index(b) for b in map(str.lower, on) if b in order]
        if used and n != "visual 1" and max(used) >= len(used):
            say("WARN", f"{n}: holds {len(used)} bones, but one is number {max(used) + 1} of the skeleton ({order[max(used)]}): "
                        "\"Subskeleton index out of range\". Bones of this LOD go first")
    return lods, problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("models", nargs="+")
    ap.add_argument("--root", action="append", default=[], metavar="PREFIX=FOLDER", help="game path and the folder it is in")
    args = ap.parse_args()
    roots = [(p.lower().strip("\\") + "\\", f) for p, f in (r.split("=", 1) for r in args.root)]
    errors = 0
    paths = [p for pat in args.models for p in sorted(glob.glob(pat))]
    if not paths:
        sys.exit("no such file: " + ", ".join(args.models))
    for path in paths:
        lods, problems = check(path, roots)
        tris = [sum(len(f["verts"]) - 2 for f in l["faces"]) for n, l in lods if n.startswith("visual")]
        print(f"== {path}: triangles per visual LOD {tris}; {', '.join(n for n, _ in lods if not n.startswith('visual'))}")
        for level, text in problems:
            print(f"   {level} {text}")
        errors += sum(level == "ERROR" for level, _ in problems)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
