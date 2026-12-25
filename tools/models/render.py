"""
Renders a finished .p3d with its model.cfg in Blender, so a prop can be judged without the game. Reads what the game reads: the
MLOD file, the animations of model.cfg and the painted PNGs of the work folder.

    blender -b --factory-startup --python-exit-code 1 --python tools/models/render.py -- jobs.json

jobs.json: {"p3d": path, "size": [w, h], "samples": n, "shots": [{"out": png, "sources": {"open": 1, ...}, "textures":
{"camo": png, "pages": png}, "normals": {"camo": png}, "from": [x, y, z], "at": [x, y, z], "lens": mm}]}
Positions of camera and target are in model space: x right, y up, z forward.
"""

import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlod                                     # noqa: E402
from check_p3d import parse                     # noqa: E402

job = json.load(open(sys.argv[sys.argv.index("--") + 1]))
to_blender = lambda p: Vector((-p[0], -p[2], p[1]))     # mirrors the space, see the skill arma3-models, references/p3d.md
to_view = lambda p: Vector((p[0], p[2], p[1]))          # what the player sees: x right, z away, y up

lods = mlod.load(job["p3d"])["lods"]
visual, memory = lods[0], next(lod for lod in lods if abs(lod["res"] / 1e15 - 1) < .01)
name = os.path.splitext(os.path.basename(job["p3d"]))[0]
cfg = parse(open(os.path.join(os.path.dirname(job["p3d"]), "model.cfg")).read())
anims = [{k: v[0] if isinstance(v, list) and v else v for k, v in a.items()}
         for a in cfg["cfgmodels"][name.lower()]["animations"].values() if isinstance(a, dict)]
skeleton = cfg["cfgskeletons"][cfg["cfgmodels"][name.lower()]["skeletonname"][0].lower() if isinstance(cfg["cfgmodels"][name.lower()]["skeletonname"], list)
                               else cfg["cfgmodels"][name.lower()]["skeletonname"].lower()]["skeletonbones"]
parents = dict(zip(skeleton[::2], skeleton[1::2]))
points = {n: p["pos"] for p in memory["points"] for n, weight in p["sel"].items() if weight}


KINDS = {n for f in visual["faces"] for n, weight in f["sel"].items() if weight} - {a["selection"] for a in anims}   # hidden selections


def pose(sources):
    """bone -> function that moves a point of model space, or None if hidden."""
    moves, hidden = {}, set()
    for a in anims:
        phase = sources.get(a["source"], 0)
        lo, hi = float(a["minvalue"]), float(a["maxvalue"])
        t = min(1, max(0, (phase - lo) / (hi - lo)))
        if a["type"] == "hide":
            if t >= float(a["hidevalue"]):
                hidden.add(a["selection"])
            continue
        p, q = to_blender(points[a["begin"]]), to_blender(points[a["end"]])
        if a["type"] == "rotation":
            m = Matrix.Translation(p) @ Matrix.Rotation(-float(a["angle1"]) * t, 4, (q - p).normalized()) @ Matrix.Translation(-p)
        else:
            m = Matrix.Translation((q - p) * float(a["offset1"]) * t)
        moves[a["selection"]] = moves.get(a["selection"], Matrix()) @ m
    total = {}
    for bone in parents:
        m, b = Matrix(), bone
        while b:
            m, b = moves.get(b, Matrix()) @ m, parents.get(b)
        total[bone] = m
    return total, hidden


def material(kind, textures, normals):
    m = bpy.data.materials.new(kind)
    m.use_nodes = True
    n, link = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.5 if kind == "camo" else 0.9
    b.inputs["Specular IOR Level"].default_value = 0.4 if kind == "camo" else 0.1
    t = n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(textures[kind])
    gain = n.new("ShaderNodeVectorMath")
    gain.operation = "SCALE"
    gain.inputs["Scale"].default_value = 1.8        # the game shows colours about this much brighter
    link.new(t.outputs["Color"], gain.inputs[0])
    link.new(gain.outputs[0], b.inputs["Base Color"])
    if kind not in ("camo", "pages"):               # transparent writing
        link.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if kind in normals:
        tn = n.new("ShaderNodeTexImage")
        tn.image = bpy.data.images.load(normals[kind])
        tn.image.colorspace_settings.name = "Non-Color"
        sep, comb, inv, nm = (n.new(x) for x in ("ShaderNodeSeparateColor", "ShaderNodeCombineColor", "ShaderNodeMath", "ShaderNodeNormalMap"))
        inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1.0
        link.new(tn.outputs["Color"], sep.inputs[0])
        link.new(sep.outputs[0], comb.inputs[0])
        link.new(sep.outputs[1], inv.inputs[1])
        link.new(inv.outputs[0], comb.inputs[1])
        link.new(sep.outputs[2], comb.inputs[2])
        link.new(comb.outputs[0], nm.inputs["Color"])
        link.new(nm.outputs[0], b.inputs["Normal"])
    return m


for shot in job["shots"]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    moves, hidden = pose(shot["sources"])
    verts, faces, uvs, kinds, lowest = [], [], [], [], 1.0
    for f in visual["faces"]:
        sels = {n for n, weight in f["sel"].items() if weight}
        kind = next(k for k in KINDS if k in sels)
        if sels & hidden or kind not in shot["textures"]:
            continue
        m = next((moves[s] for s in sorted(sels) if s in moves), Matrix())
        ids = []
        for i, _, u, v in f["verts"]:
            p = m @ to_blender(visual["points"][i]["pos"])
            p = Vector((-p.x, -p.y, p.z))                   # -> x right, z away, y up
            lowest = min(lowest, p.z)
            verts.append(p)
            uvs.append((u, 1 - v))
            ids.append(len(verts) - 1)
        faces.append(ids)
        kinds.append(list(shot["textures"]).index(kind))
    print("SHOT", os.path.basename(shot["out"]), "lowest point %.4f" % lowest)
    mesh = bpy.data.meshes.new("prop")
    mesh.from_pydata(verts, [], faces)
    layer = mesh.uv_layers.new()
    for poly in mesh.polygons:
        poly.material_index = kinds[poly.index]
        poly.use_smooth = False
        for li in poly.loop_indices:
            layer.data[li].uv = uvs[mesh.loops[li].vertex_index]
    for kind in shot["textures"]:
        mesh.materials.append(material(kind, shot["textures"], shot.get("normals", {})))
    obj = bpy.data.objects.new("prop", mesh)
    scene.collection.objects.link(obj)

    ground = bpy.data.meshes.new("ground")
    ground.from_pydata([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new("ground")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = shot.get("ground", [0.18, 0.16, 0.13, 1])
    ground.materials.append(gm)
    scene.collection.objects.link(bpy.data.objects.new("ground", ground))

    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.angle = 3.0, 0.03
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = (math.radians(42), math.radians(18), math.radians(35))
    scene.collection.objects.link(so)
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.65, 0.8, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    scene.world = world

    cam = bpy.data.cameras.new("cam")
    cam.lens = shot.get("lens", 50)
    cam.clip_start = 0.01
    co = bpy.data.objects.new("cam", cam)
    co.location = to_view(shot["from"])
    co.rotation_euler = (to_view(shot["at"]) - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(co)
    scene.camera = co
    scene.render.engine = "CYCLES"
    scene.cycles.samples = job.get("samples", 48)
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x, scene.render.resolution_y = job["size"]
    scene.render.image_settings.file_format = "JPEG" if shot["out"].endswith(".jpg") else "PNG"
    scene.render.filepath = shot["out"]
    bpy.ops.render.render(write_still=True)
