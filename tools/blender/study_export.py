"""Package a baked study for editing and interchange in a clean Blender process.

  blender -b --factory-startup --python-exit-code 1 --python tools/blender/study_export.py -- honglou

The source .blend and the optional -multiview.glb are never overwritten. A raw
comparison stays local. The GLB contains only the selected authored meshes.
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import OUTPUT, STUDIES  # noqa: E402


def collect(scene, name, objects):
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    for obj in objects:
        collection.objects.link(obj)
        for other in list(obj.users_collection):
            if other != collection:
                other.objects.unlink(obj)
    return collection


def reference(scene, key, registration):
    """Uniformly scale the Tripo unit cube, then align the base and entry axis."""
    source = OUTPUT / (key + "-multiview.glb")
    if not source.is_file():
        return
    scale, degrees, base = registration
    before = set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(source), import_pack_images=True)
    imported = [o for o in scene.objects if o not in before]
    if not any(o.type == "MESH" for o in imported):
        raise ValueError(f"No comparison mesh in {source}")
    group = collect(scene, "参考 · Tripo 多视图原模", imported)
    rotation = Matrix.Rotation(math.radians(degrees), 4, "Z")
    low = min(
        (rotation @ obj.matrix_world @ Vector(corner)).z
        for obj in imported
        if obj.type == "MESH"
        for corner in obj.bound_box
    )
    transform = (
        Matrix.Translation(Vector(base) - Vector((0, 0, low * scale))) @ rotation @ Matrix.Scale(scale, 4)
    )
    for obj in imported:
        if obj.type == "MESH" and len(obj.data.polygons) > 200_000:
            mod = obj.modifiers.new("RefDecimate", "DECIMATE")
            mod.ratio = min(1.0, 120_000 / len(obj.data.polygons))
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier=mod.name)
        obj.select_set(False)
        obj["reference_source"] = source.name
        if obj.parent is None:
            obj.matrix_world = transform @ obj.matrix_world
    group.hide_render = True
    bpy.context.view_layer.layer_collection.children[group.name].hide_viewport = True
    bpy.context.view_layer.objects.active = None
    bpy.context.view_layer.update()


def masonry(material):
    """Give the GLB its own repeating tile in place of the Cycles brick shader."""
    tile = bpy.data.images.new("清水砖 · 错缝", width=512, height=512, alpha=False)
    y, x = np.indices((512, 512), dtype=np.float32)
    row = y // 32
    # 512 pixels = 8 bricks of 64 pixels each. Keep mortar continuous at the border.
    u = (x + row * 32) % 64
    rng = np.random.default_rng(1911)
    variation = rng.uniform(0.915, 1.07, (16, 8))[row.astype(int), (((x + row * 32) // 64) % 8).astype(int)]
    mortar = (u < 2) | (y % 32 < 2)
    rgb = np.array(material.diffuse_color[:3]) ** (1 / 2.2)
    values = np.ones((512, 512, 4), dtype=np.float32)
    light = np.where(mortar, 1.18, variation) + rng.normal(0, 0.025, x.shape)
    values[:, :, :3] = np.clip(rgb * light[:, :, None], 0, 1)
    tile.pixels.foreach_set(values.ravel())
    tile.pack()
    return tile


def export_materials(objects):
    """Convert procedural pigments on the unsaved export copy only."""
    mats = {obj.data.materials[0]: obj["ink_material"] for obj in objects}
    for material, key in mats.items():
        tree = material.node_tree
        if not tree:
            continue
        bsdf = tree.nodes.get("Principled BSDF")
        # Direct image textures are already portable.
        if any(link.from_node.type == "TEX_IMAGE" for link in bsdf.inputs["Base Color"].links):
            continue
        for socket in ("Base Color", "Normal"):
            for link in list(bsdf.inputs[socket].links):
                tree.links.remove(link)
        bsdf.inputs["Base Color"].default_value = material.diffuse_color
        if key in ("firedBrick", "cityBrick"):
            tex = tree.nodes.new("ShaderNodeTexImage")
            tex.image = masonry(material)
            tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    seen = set()
    for ob in objects:
        data = ob.data
        if data in seen:
            continue
        seen.add(data)
        if ob["ink_material"] in ("firedBrick", "cityBrick"):
            uv = data.uv_layers.active or data.uv_layers.new(name="Brick")
            for i, loop in enumerate(data.loops):
                x, y, z = data.vertices[loop.vertex_index].co
                uv.uv[i].vector = ((x + y) / (0.26 * 8), z / (0.086 * 16))
        # A terrain skirt is useful on the hillside, but must not raise the GLB above a viewer's floor.
        if ob.get("terrain_skirt"):
            for v in data.vertices:
                if v.co.z < -1:
                    v.co.z = -0.18
            data.update()


def stats(objects):
    lo = Vector((math.inf,) * 3)
    hi = -lo
    for ob in objects:
        for corner in ob.bound_box:
            pt = ob.matrix_world @ Vector(corner)
            for i, c in enumerate(pt):
                if not math.isfinite(c):
                    raise ValueError("Non-finite bounds")
                lo[i] = min(lo[i], c)
                hi[i] = max(hi[i], c)
    return len(objects), sum(len(o.data.loop_triangles) for o in objects), lo, hi


def package(key):
    study = STUDIES[key]
    bpy.ops.wm.open_mainfile(filepath=str(OUTPUT / (key + ".blend")))
    scene = bpy.context.scene
    parts = [o for o in scene.objects if "ink_material" in o]
    if not parts:
        raise ValueError("No model in " + key)
    groups = {}
    for o in parts:
        name = o.name.split(" / ")[-1].split(" · ")[0].rstrip("0123456789. ")
        groups.setdefault(name or key, []).append(o)
    for label, objects in sorted(groups.items()):
        collect(scene, label, objects)
    scene["study"] = study.__doc__.splitlines()[0]
    scene["source"] = "docs/landmark-atlas.md"
    reference(scene, getattr(study, "REFERENCE_KEY", key), study.REFERENCE)
    layered = OUTPUT / (key + "-study.blend")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(layered), compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(layered))
    scene = bpy.context.scene
    parts = [o for o in scene.objects if "ink_material" in o]
    for o in scene.objects:
        if "reference_source" in o and (o.visible_get() or not o.users_collection[0].hide_render):
            raise ValueError("Visible reference")
        if "ink_material" in o:
            o.select_set(True)
        elif o.visible_get():
            o.select_set(False)
    export_materials(parts)
    bpy.context.view_layer.update()
    expected = stats(parts)
    target = OUTPUT / (key + "-refined.glb")
    bpy.ops.export_scene.gltf(
        filepath=str(target),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
    )
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(target))
    bpy.context.view_layer.update()
    exported = list(bpy.context.scene.objects)
    if any(o.type != "MESH" or "Ground for studio" in o.name for o in exported):
        raise ValueError("Unexpected non-architectural object in " + key)
    actual = stats(exported)
    if expected[:2] != actual[:2] or any((a - b).length > 0.01 for a, b in zip(expected[2:], actual[2:])):
        raise ValueError(f"Round trip of {key}: {expected} -> {actual}")
    print("Verified", key, actual, "GLB bytes", target.stat().st_size, flush=True)


if __name__ == "__main__":
    for name in sys.argv[sys.argv.index("--") + 1 :]:
        package(name)
