"""Rebuild editable models, studio renders and the single-file map's baked meshes."""
from array import array
import base64
import importlib
import json
import os
import tempfile
import sys
import zlib
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = Path(os.environ.get("WUHAN_STUDIO_OUTPUT", ROOT / "output" / "architecture"))
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import mesh
import landmarks
import neighborhood
import tower_park
import trees
import architecture_codec

# Rebuilding in the same Blender MCP session should pick up edited model sources.
for module in (mesh, landmarks, neighborhood, tower_park, trees, architecture_codec):
    importlib.reload(module)


# Blender is Z-up; the web map is Y-up. Points map (x, y, z) -> (x, z, -y).
Y_UP = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))


def _triangles(geo, verts):
    """Indexed non-degenerate triangles of one mesh, given its quantized Y-up vertices."""
    geo.calc_loop_triangles()
    for tri in geo.loop_triangles:
        points = [verts[i] for i in tri.vertices]
        a, b, c = points
        ab = tuple(y - x for x, y in zip(a, b))
        ac = tuple(y - x for x, y in zip(a, c))
        if all(ab[i] * ac[(i+1)%3] == ab[(i+1)%3] * ac[i] for i in range(3)):
            continue
        yield points


def encode_scene(scene):
    """Indexed signed 1/128-unit coordinates, with Blender Z-up rotated into Three.js Y-up.

    Objects that share one mesh (linked duplicates) become an instanced prototype with a
    transform per copy. An object's "ink_lod" ("near" or "far") puts it in one detail level.
    """
    batches = {}
    unique = {}
    smooth_ranges = {}
    shared = {}
    for obj in scene.objects:
        if obj.type == "MESH" and "ink_material" in obj:
            shared.setdefault(obj.data.name, []).append(obj)
    prototypes = []
    for obj in scene.objects:
        if obj.type != "MESH" or "ink_material" not in obj:
            continue
        key = (obj["ink_material"], obj.get("ink_lod"))
        copies = shared[obj.data.name]
        if len(copies) > 1:
            if copies[0] is obj:
                prototypes.append((key, copies))
            continue
        positions, indices = batches.setdefault(key, ({}, []))
        start = len(indices)
        geo = obj.data
        verts = [tuple(round(v * 128) for v in (x, z, -y))
                 for x, y, z in (obj.matrix_world @ vert.co for vert in geo.vertices)]
        seen = unique.setdefault(key, set())
        for points in _triangles(geo, verts):
            face = tuple(sorted(points))
            if face not in seen:
                indices.extend(positions.setdefault(p, len(positions)) for p in points)
                seen.add(face)
        if len(indices) > start and all(face.use_smooth for face in geo.polygons):
            smooth_ranges.setdefault(key, []).extend((start, len(indices)))

    # Each prototype keeps its own Y-up mesh coordinates; copies carry the Blender placement.
    instanced = []
    for key, copies in prototypes:
        geo = copies[0].data
        verts = [tuple(round(v * 128) for v in (x, z, -y)) for x, y, z in (v.co for v in geo.vertices)]
        positions, indices, seen = {}, [], set()
        for points in _triangles(geo, verts):
            face = tuple(sorted(points))
            if face not in seen:
                indices.extend(positions.setdefault(p, len(positions)) for p in points)
                seen.add(face)
        matrices = [Y_UP @ obj.matrix_world @ Y_UP.inverted() for obj in copies]
        instanced.append((key, copies[0].name, positions, indices, matrices,
                          all(face.use_smooth for face in geo.polygons)))

    # Bake sky visibility once. It preserves deep eaves, open trusses and arcades in the ink shader.
    world_points, triangles = [], []
    def add_triangles(points, indices, matrix=None):
        base = len(world_points)
        for x, y, z in points:
            point = Vector((x / 128, y / 128, z / 128))
            world_points.append(matrix @ point if matrix else point)
        triangles.extend(tuple(base + i for i in indices[k:k + 3]) for k in range(0, len(indices), 3))
    for points, indices in batches.values():
        add_triangles(points, indices)
    for _, _, points, indices, matrices, _ in instanced:
        for matrix in matrices:
            add_triangles(points, indices, matrix)
    tree = BVHTree.FromPolygons(world_points, triangles, all_triangles=True)
    rays = [Vector(v).normalized() for v in ((-.45, .85, .5), (-.32, .90, .60), (0, 1, 0),
            (-1, .56, 0), (1, .56, 0), (0, .56, -1), (0, .56, 1), (.68, .7, -.60))]
    def exposure(v):
        return sum(tree.ray_cast(v + d * .045, d, 27)[0] is None for d in rays) / len(rays)
    def open_sky(point):
        return round(255 * exposure(Vector(point) / 128))

    lod_order = {None: 0, "near": 1, "far": 2}
    result = []
    for key, (points, indices) in sorted(batches.items(), key=lambda item: (item[0][0], lod_order[item[0][1]])):
        if len(points) > 65535:
            raise ValueError(f"{key} exceeds 16-bit index budget")
        result.append({"material": key[0], "lod": key[1], "arrays": (
            [v for p in points for v in p], indices, [open_sky(p) for p in points], smooth_ranges.get(key, ()))})
    for key, name, points, indices, matrices, smooth in sorted(
            instanced, key=lambda item: (item[0][0], lod_order[item[0][1]], item[1])):
        if len(points) > 65535:
            raise ValueError(f"{name} exceeds 16-bit index budget")
        # One prototype serves every copy, so it carries their average sky visibility.
        light = [round(255 * sum(exposure(m @ (Vector(p) / 128)) for m in matrices) / len(matrices))
                 for p in points]
        result.append({"material": key[0], "lod": key[1], "arrays": (
            [v for p in points for v in p], indices, light, (0, len(indices)) if smooth and indices else ()),
            "transforms": [m[r][c] for m in matrices for c in range(4) for r in range(3)]})
    return result


def studio(scene, name):
    """Soft daylight and a paper-coloured ground, kept editable with the subject."""
    wide = name in ("bridge", "yingwuzhou")
    scene.render.resolution_x, scene.render.resolution_y = (1680, 700) if wide else (1120, 960)
    directions = {"tower": (-1.55, -.60, .45), "bridge": (2.8, -1.35, .91),
                  "yingwuzhou": (2.9, -1.03, .89), "guiyuan": (.54, -1, .78),
                  "lake": (.65, -1, .50), "wuda": (.42, -1, .47)}
    direction = Vector(directions.get(name, (.54, -1.28, .53))).normalized()
    rotation = (-direction).to_track_quat("-Z", "Y")
    side, up = rotation @ Vector((1,0,0)), rotation @ Vector((0,1,0))
    points = [obj.matrix_world @ vert.co for obj in scene.objects if obj.type == "MESH"
              for vert in obj.data.vertices if (obj.matrix_world @ vert.co).z >= -.06]
    ranges = [(min(p.dot(axis) for p in points), max(p.dot(axis) for p in points))
              for axis in (side, up, direction)]
    target = sum((axis * ((a+b)/2) for axis, (a,b) in zip((side, up, direction), ranges)), Vector())
    aspect = scene.render.resolution_x / scene.render.resolution_y
    width = max(ranges[0][1]-ranges[0][0], (ranges[1][1]-ranges[1][0])*aspect) * 1.13
    cam = viewpoint(scene, "建筑全貌", target, direction, width)
    scene.camera = cam
    world = bpy.data.worlds.new("Warm sky")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (.82, .85, .88, 1)
    bg.inputs["Strength"].default_value = .8
    light = bpy.data.lights.new("Afternoon sun", "SUN")
    light.energy = 3.0
    light.angle = .20
    sun = bpy.data.objects.new(light.name, light)
    scene.collection.objects.link(sun)
    sun.rotation_euler = Vector((.72, .56, -1)).to_track_quat("-Z", "Y").to_euler()
    floor = mesh.Part("Ground for studio photography", "stone")
    floor.box((0, 0, -.56), (3600, 3600, 1))
    obj = floor.finish()
    paper = bpy.data.materials.new("Studio / warm paper")
    paper.diffuse_color = (.76, .72, .62, 1)
    obj.data.materials[0] = paper
    del obj["ink_material"]
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(OUTPUT / (name + ".png"))


def viewpoint(scene, name, target, direction, width):
    lens = bpy.data.cameras.new(name)
    lens.type, lens.ortho_scale, lens.clip_end = "ORTHO", width, 3600
    camera = bpy.data.objects.new(name, lens)
    scene.collection.objects.link(camera)
    direction = Vector(direction).normalized()
    camera.location = Vector(target) + direction * max(75, width * 1.8)
    camera.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    return camera


def plate(scene, name):
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(OUTPUT / (name + ".png"))
    bpy.ops.render.render(write_still=True, scene=scene.name)
    # Reuse the same linear render for the single-file viewer; apply its view transform once.
    with tempfile.TemporaryDirectory() as folder:
        jpeg = Path(folder) / "plate.jpg"
        scene.render.image_settings.file_format = "JPEG"
        scene.render.image_settings.quality = 82
        bpy.data.images["Render Result"].save_render(str(jpeg), scene=scene)
        return base64.b64encode(jpeg.read_bytes()).decode("ascii")


def bake_model(name, create, render=True):
    window = bpy.context.window
    previous_scene = window.scene
    scene = bpy.data.scenes.new("Wuhan / " + name)
    window.scene = scene
    try:
        create()
        bpy.context.view_layer.update()
        web = encode_scene(scene)
        plates = {}
        if name in landmarks.BUILDERS:
            studio(scene, name)
            details = []
            if name == "tower":
                # Fifth-floor boards on all four faces; the west board keeps its original key.
                for key, label, (x, y) in (("tower-plaque", "西", (-1, 0)),
                                           ("tower-plaque-east", "东", (1, 0)),
                                           ("tower-plaque-south", "南", (0, -1)),
                                           ("tower-plaque-north", "北", (0, 1))):
                    skew = (-y * .07, x * .07)
                    details.append((key, viewpoint(scene, label + "面五层匾额",
                                    (x * 5.15, y * 5.15, 26.56),
                                    (x + skew[0], y + skew[1], .015), 7.3)))
            elif name == "bridge":
                details.append(("bridge-detail", viewpoint(scene, "桥头堡与钢梁",
                                (0, -57, 11), (1.65, -1.2, .56), 75)))
                details.append(("bridge-craft", viewpoint(scene, "铸铁栏花 · 鱼戏莲荷",
                                (5.90, -49.80435, 14.77), (1, -.14, .11), 3.6)))
                details.append(("bridge-name", viewpoint(scene, "武昌桥头「長江大橋」石刻",
                                (8.6, 84.7, 9.85), (.12, 1, .06), 4.6)))
            elif name == "yingwuzhou":
                details.append(("yingwuzhou-craft", viewpoint(scene, "主缆、吊杆与边梁",
                                (7.40, -34, 10.6), (.66, .70, .28), 11.8)))
                details.append(("yingwuzhou-detail", viewpoint(scene, "中央主塔横梁桥名",
                                (0, -1.09, 33.45), (.12, -1, .07), 24)))
            mesh.save_project(scene, OUTPUT / (name + ".blend"))
            if not render:
                return web, plates
            plates[name] = plate(scene, name)
            for key, camera in details:
                scene.camera = camera
                scene.render.resolution_x, scene.render.resolution_y = 1120, 680
                plates[key] = plate(scene, key)
        return web, plates
    finally:
        window.scene = previous_scene
        for obj in list(scene.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.scenes.remove(scene)


def little_endian(values):
    if sys.byteorder != "little":
        values.byteswap()
    return values.tobytes()


def encode_tree_mesh(obj):
    """Keep the fine ink strokes in Float32 and delta-code the Uint16 triangle indices."""
    data = obj.data
    vertices = len(data.vertices)
    if vertices > 65535:
        raise ValueError(f"{obj.name} exceeds 16-bit index budget")

    def vectors(collection, prop):
        data = array("f", [0]) * (3 * vertices)
        collection.foreach_get(prop, data)
        xyz = zip(data[::3], data[1::3], data[2::3])
        return array("f", (value for x, y, z in xyz for value in (x, z, -y)))

    rgba = array("f", [0]) * (4 * vertices)
    data.color_attributes["pigment"].data.foreach_get("color", rgba)
    rgb = zip(rgba[::4], rgba[1::4], rgba[2::4])
    colors = array("f", (value for pixel in rgb for value in pixel))
    attributes = [vectors(data.vertices, "co"), colors]
    for key in ("crownCenter", "leafCenter"):
        if key in data.attributes:
            attributes.append(vectors(data.attributes[key].data, "vector"))
    for key, components, prop in (("uv", 2, "vector"), ("strokeType", 1, "value")):
        if key in data.attributes:
            values = array("f", [0]) * (components * vertices)
            data.attributes[key].data.foreach_get(prop, values)
            attributes.append(values)

    data.calc_loop_triangles()
    deltas = array("H")
    previous = 0
    for face in data.loop_triangles:
        for index in face.vertices:
            deltas.append((index - previous) & 0xffff)
            previous = index
    index_count = len(deltas)
    if index_count % 2:
        deltas.append(0)  # Align the next mesh's Float32 data.
    return [vertices, index_count], b"".join(little_endian(values) for values in (*attributes, deltas))


def bake_vegetation():
    window = bpy.context.window
    previous = window.scene
    scene = bpy.data.scenes.new("Wuhan / Tree prototypes")
    window.scene = scene
    lines = ["// Generated by tools/blender/build.py (deflate, float32 attributes, uint16 index deltas).",
             "const VEGETATION = {"]
    try:
        for species_index, (species, shapes) in enumerate(trees.VARIANTS.items()):
            lines.append(f'  "{species}": [')
            for shape in shapes:
                lods, sprigs = trees.build_tree(species, shape, species_index)
                counts, blocks = {}, []
                for tier, meshes in lods.items():
                    counts[tier] = {}
                    for part, obj in meshes.items():
                        counts[tier][part], payload = encode_tree_mesh(obj)
                        blocks.append(payload)
                        data = obj.data
                        bpy.data.objects.remove(obj, do_unlink=True)
                        bpy.data.meshes.remove(data)
                blob = base64.b64encode(zlib.compress(b"".join(blocks), 9)).decode("ascii")
                record = {"counts": counts, "geometry": blob, "paperSprigs": sprigs}
                lines.append("    " + json.dumps(record, separators=(",", ":")) + ",")
            lines.append("  ],")
        target = ROOT / "src" / "vegetation.gen.js"
        target.write_text("\n".join(lines) + "\n};\n", encoding="utf-8")
        print(f"Exported tree meshes to {target}, {target.stat().st_size:,} bytes")
    finally:
        window.scene = previous
        for obj in list(scene.objects):
            data = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.meshes.remove(data)
        bpy.data.scenes.remove(scene)


def build(only=None, render=True):
    """Rebuild every model, or only the named ones and keep the others' encoded blocks.

    With render=False the studio plates are kept as they are, for changes that leave the
    model's appearance alone (such as turning repeated parts into instances).
    """
    OUTPUT.mkdir(parents=True, exist_ok=True)
    models = dict(landmarks.BUILDERS)
    models.update(neighborhood.BUILDERS)
    models.update(tower_park.BUILDERS)
    target = ROOT / "src" / "architecture.gen.js"
    plate_file = ROOT / "src" / "architecture-plates.gen.js"
    plate_prefix = "// Cycles studio views, encoded as JPEG for the offline atlas.\nconst LANDMARK_PLATES = "
    if only:
        unknown = set(only) - set(models)
        if unknown:
            raise ValueError(f"Unknown models: {sorted(unknown)}")
        kept = architecture_codec.split_blocks(architecture_codec.read_source(target.read_text(encoding="utf-8")))
        text = plate_file.read_text(encoding="utf-8")
        plates = json.loads(text[len(plate_prefix):].rstrip().rstrip(";"))
    else:
        kept, plates = {}, {}
    web = {}
    for name, create in models.items():
        if only and name not in only:
            continue
        web[name], model_plates = bake_model(name, create, render)
        plates.update(model_plates)
    fresh = architecture_codec.split_blocks(architecture_codec.encode_architecture(web))
    packed = architecture_codec.join_blocks({name: fresh.get(name) or kept[name] for name in models})
    plate_file.write_text(plate_prefix + json.dumps(plates, indent=2) + ";\n", encoding="utf-8")
    target.write_text(architecture_codec.architecture_source(packed=packed), encoding="utf-8")
    print(f"Exported {len(web)} of {len(models)} models to {target}, {target.stat().st_size:,} bytes")
    if not only:
        bake_vegetation()


if __name__ == "__main__":
    # blender --background --python tools/blender/build.py -- [--only tower,bridge] [--keep-plates]
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = args[args.index("--only") + 1].split(",") if "--only" in args else None
    build(only, render="--keep-plates" not in args)
