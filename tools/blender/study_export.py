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
from build import OUTPUT, STUDIES, atlas, tower_park  # noqa: E402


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
    """Fit the original to the study's local axes and measured dimensions."""
    source = OUTPUT / (key + "-multiview.glb")
    if not source.is_file():
        return
    before = set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(source), import_pack_images=True)
    imported = [o for o in scene.objects if o not in before]
    if not any(o.type == "MESH" for o in imported):
        raise ValueError(f"No comparison mesh in {source}")
    kind = "单图" if key == "cugmain" else "多视图"
    group = collect(scene, f"参考 · Tripo {kind}原模 · {key}", imported)
    if isinstance(registration, Matrix):
        # Bridge scans may pitch relative to the water. Register the measured
        # tower pair as one rigid frame before fitting the uniform span scale.
        transform = registration
    else:
        scale, degrees, base = registration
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
    stone = material.get("ashlar_course")
    tile = bpy.data.images.new("砂岩 · 错缝" if stone else "清水砖 · 错缝", width=512, height=512, alpha=False)
    y, x = np.indices((512, 512), dtype=np.float32)
    row = y // 32
    # 512 pixels = 8 bricks of 64 pixels each. Keep mortar continuous at the border.
    u = (x + row * 32) % 64
    rng = np.random.default_rng(1911)
    variation = rng.uniform(0.915, 1.07, (16, 8))[row.astype(int), (((x + row * 32) // 64) % 8).astype(int)]
    mortar = (u < 2) | (y % 32 < 2)
    rgb = np.array(material.diffuse_color[:3]) ** (1 / 2.2)
    values = np.ones((512, 512, 4), dtype=np.float32)
    light = np.where(mortar, 1.28 if stone else 1.18, variation) + rng.normal(0, 0.025, x.shape)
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
        if key in ("firedBrick", "cityBrick") or material.get("ashlar_course"):
            tex = tree.nodes.new("ShaderNodeTexImage")
            tex.image = masonry(material)
            tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    seen = set()
    for ob in objects:
        data = ob.data
        if data in seen:
            continue
        seen.add(data)
        stone = data.materials[0].get("ashlar_course")
        if ob["ink_material"] in ("firedBrick", "cityBrick") or stone:
            width, height = (.894, .343) if stone else (.26, .086)
            uv = data.uv_layers.active or data.uv_layers.new(name="Brick")
            for i, loop in enumerate(data.loops):
                x, y, z = data.vertices[loop.vertex_index].co
                uv.uv[i].vector = ((x + y) / (width * 8), z / (height * 16))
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


def check_exported_surfaces(objects):
    """Counts and bounds alone miss collapsed triangles along panel seams."""
    for mesh in {obj.data for obj in objects}:
        areas = np.empty(len(mesh.loop_triangles), dtype=np.float32)
        mesh.loop_triangles.foreach_get("area", areas)
        bad = np.count_nonzero(~np.isfinite(areas) | (areas <= 0))
        if not areas.size or bad:
            raise ValueError(f"{mesh.name}: {bad} invalid triangles out of {areas.size}")


def bake_contact_light(objects):
    """A short-range, diffuse visibility pass for viewers without ambient occlusion.

    Cast from the displaced surface in world metres. Repeated components keep
    their shared geometry and receive the mean of evenly spaced placements.
    The layer lives only in the unsaved GLB copy, never on the Cycles original.
    """
    from mathutils.bvhtree import BVHTree

    points, triangles, groups = [], [], {}
    for obj in objects:
        geo, matrix = obj.data, obj.matrix_world
        groups.setdefault(geo, []).append(matrix)
        offset = len(points)
        points.extend(matrix @ v.co for v in geo.vertices)
        geo.calc_loop_triangles()
        triangles.extend((offset + a, offset + b, offset + c)
                         for a, b, c in (tri.vertices for tri in geo.loop_triangles))
    tree = BVHTree.FromPolygons(points, triangles, all_triangles=True)
    del points, triangles
    # Uniform sphere sampling with cosine weighting. A short radius keeps an
    # isolated span from tinting an entire pier several storeys beneath it.
    rays = []
    for i in range(44):
        angle = i * math.pi * (3.0 - math.sqrt(5))
        z = (i + .5) / 22 - 1
        radius = math.sqrt(1 - z*z)
        rays.append(Vector((math.cos(angle) * radius, math.sin(angle) * radius, z)))

    def shade(point, normal):
        origin = point + normal * .016
        total = occluded = 0.
        for ray in rays:
            weight = normal.dot(ray)
            if weight <= .025:
                continue
            weight *= 1 + .36 * ray.z
            total += weight
            distance = tree.ray_cast(origin, ray, 4.)[3]
            if distance is not None:
                occluded += weight / (1 + distance * .72)
        return 1 - .77 * occluded / max(.01, total)

    for geo, matrices in groups.items():
        copies = matrices[::math.ceil(len(matrices) / 5)]
        samples = [(m, m.to_3x3().inverted_safe().transposed()) for m in copies]
        colors = np.ones((len(geo.vertices), 4), dtype=np.float32)
        for i, v in enumerate(geo.vertices):
            ao = sum(shade(m @ v.co, (n @ v.normal).normalized()) for m, n in samples) / len(samples)
            colors[i, :3] = ao
        layer = geo.color_attributes.new(name="Contact", type='BYTE_COLOR', domain='POINT')
        layer.data.foreach_set("color", colors.ravel())
        geo.color_attributes.active_color = layer


def package(key):
    study = STUDIES.get(key) or atlas.study(key)
    bpy.ops.wm.open_mainfile(filepath=str(OUTPUT / (key + ".blend")))
    refs = [(getattr(study, "REFERENCE_KEY", key), study.REFERENCE)]
    refs.extend(getattr(study, "EXTRA_REFERENCES", ()))
    package_scene(key, study.__doc__.splitlines()[0], refs,
                  contact=key in atlas.KEYS or key in tower_park.STUDIES or key in ("tiemen", "moshan_gate"))


def package_scene(key, label, references, *, contact=True):
    """Keep the studio and scan layers editable, then isolate authored GLB meshes."""
    scene = bpy.context.scene
    parts = [o for o in scene.objects if "ink_material" in o]
    if not parts:
        raise ValueError("No model in " + key)
    groups = {}
    for o in parts:
        name = o.name.split(" / ")[-1].split(" · ")[0].rstrip("0123456789. ")
        groups.setdefault(name or key, []).append(o)
    for name, objects in sorted(groups.items()):
        collect(scene, name, objects)
    scene["study"] = label
    scene["source"] = "docs/landmark-atlas.md"
    for stem, registration in references:
        reference(scene, stem, registration)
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
    if contact:
        bake_contact_light(parts)
    expected = stats(parts)
    target = OUTPUT / (key + "-refined.glb")
    bpy.ops.export_scene.gltf(
        filepath=str(target),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
        export_vertex_color='ACTIVE' if contact else 'MATERIAL',
    )
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(target))
    bpy.context.view_layer.update()
    exported = list(bpy.context.scene.objects)
    if any(o.type != "MESH" or "Ground for studio" in o.name for o in exported):
        raise ValueError("Unexpected non-architectural object in " + key)
    check_exported_surfaces(exported)
    actual = stats(exported)
    if expected[:2] != actual[:2] or any((a - b).length > 0.01 for a, b in zip(expected[2:], actual[2:])):
        raise ValueError(f"Round trip of {key}: {expected} -> {actual}")
    print("Verified", key, actual, "GLB bytes", target.stat().st_size, flush=True)


if __name__ == "__main__":
    for name in sys.argv[sys.argv.index("--") + 1 :]:
        package(name)
