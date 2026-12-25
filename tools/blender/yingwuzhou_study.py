"""Build the standalone Yingwuzhou study .blend, verify GLB round-trip, and render checks.

  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \\
      --python-exit-code 1 --python tools/blender/yingwuzhou_study.py

Runs 100% offline even without local Tripo *-multiview.glb files. When present,
the multi-view reference meshes are decimated to ~50K faces and placed in hidden
collections so the study .blend stays compact and original GLBs remain untouched.
"""

from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "output" / "architecture"
BLEND = OUT / "yingwuzhou-study.blend"
GLB = OUT / "yingwuzhou-refined.glb"

sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import mesh
import suspension

PIGMENTS = {
    "stone": ("c2b6a0", .82, 0.0),
    "suspensionOrange": ("c86542", .48, .18),
    "shadow": ("4b4840", .60, .15),
    "plaster": ("edddbd", .68, 0.0),
    "vermilion": ("a4513e", .50, .20),
    "deck": ("6f726b", .90, 0.0),
    "enamelWhite": ("f1e9da", .55, 0.0),
}

# Approximate registration of the three Tripo unit-cube GLBs beside the bridge for visual lookup.
REFERENCES = (
    ("tower", 40.0, 0.0, (0.0, 0.0, -3.2)),
    ("cable", 48.0, 0.0, (suspension.CABLE_X, -35.75, 6.2)),
    ("span", 200.0, 90.0, (0.0, 0.0, 0.0)),
)


def linear(hex_color):
    return tuple(
        (v / 3294.6 if v < 11 else ((v / 255 + .055) / 1.055) ** 2.4)
        for v in bytes.fromhex(hex_color)
    ) + (1.0,)


def layer(scene, name):
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[name]
    return group


def apply_materials():
    for key, (color, roughness, metal) in PIGMENTS.items():
        mat = mesh.material(key)
        mat.diffuse_color = linear(color)
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = mat.diffuse_color
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metal


def import_reference(scene, key, scale, deg_z, offset, target_faces=50000):
    path = OUT / f"yingwuzhou-{key}-multiview.glb"
    if not path.is_file():
        return
    group = layer(scene, f"参考 · Tripo · {key}")
    before = set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    imported = [o for o in scene.objects if o not in before]
    meshes = [o for o in imported if o.type == "MESH"]
    if not meshes:
        raise ValueError(f"No reference mesh in {path.name}")
    for obj in meshes:
        poly_count = len(obj.data.polygons)
        if poly_count > target_faces:
            dec = obj.modifiers.new("RefDecimate", "DECIMATE")
            dec.ratio = target_faces / poly_count
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier=dec.name)
    rot = Matrix.Rotation(deg_z * 3.141592653589793 / 180.0, 4, "Z")
    low = min((rot @ obj.matrix_world @ Vector(c)).z for obj in meshes for c in obj.bound_box)
    xform = Matrix.Translation(Vector(offset) - Vector((0, 0, low * scale))) @ rot @ Matrix.Scale(scale, 4)
    for obj in imported:
        for owner in list(obj.users_collection):
            owner.objects.unlink(obj)
        group.objects.link(obj)
        obj["reference_source"] = path.name
        if obj.parent is None:
            obj.matrix_world = xform @ obj.matrix_world
        obj.select_set(False)
    group.hide_render = True
    bpy.context.view_layer.layer_collection.children[group.name].hide_viewport = True
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection


def stats(objects):
    bpy.context.view_layer.update()
    corners = [o.matrix_world @ Vector(c) for o in objects for c in o.bound_box]
    return (
        len(objects),
        sum(len(o.data.loop_triangles) for o in objects),
        Vector(tuple(map(min, zip(*corners)))),
        Vector(tuple(map(max, zip(*corners)))),
    )


def verify_solids(objects):
    """Verify authored studio meshes are closed manifolds with valid winding and positive area."""
    open_edges = 0
    bad_windings = 0
    zero_faces = 0
    checked = 0
    for data in {o.data for o in objects}:
        bm = bmesh.new()
        try:
            bm.from_mesh(data)
            checked += 1
            for e in bm.edges:
                if not e.is_manifold:
                    open_edges += 1
                elif not e.is_contiguous:
                    bad_windings += 1
            for f in bm.faces:
                if f.calc_area() < 1e-10:
                    zero_faces += 1
        finally:
            bm.free()
    print(f"Mesh integrity ({checked} unique meshes): open_edges={open_edges}, bad_windings={bad_windings}, zero_faces={zero_faces}", flush=True)
    if open_edges or bad_windings or zero_faces:
        raise ValueError(
            f"Non-manifold/degenerate mesh: open={open_edges}, bad_winding={bad_windings}, zero_area={zero_faces}"
        )


def studio_lights(scene):
    world = bpy.data.worlds.new("Warm sky")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (.82, .85, .88, 1.0)
    bg.inputs["Strength"].default_value = .8
    sun_data = bpy.data.lights.new("Afternoon sun", "SUN")
    sun_data.energy = 3.2
    sun_data.angle = .18
    sun = bpy.data.objects.new(sun_data.name, sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = Vector((.72, .56, -1)).to_track_quat("-Z", "Y").to_euler()
    floor = mesh.Part("Ground for studio photography", "stone")
    floor.box((0, 0, -.56), (3600, 3600, 1))
    obj = floor.finish()
    paper = bpy.data.materials.new("Studio / warm paper")
    paper.diffuse_color = (.76, .72, .62, 1.0)
    paper.use_nodes = True
    bsdf = paper.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = paper.diffuse_color
    bsdf.inputs["Roughness"].default_value = 1.0
    obj.data.materials[0] = paper
    del obj["ink_material"]
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"


def viewpoint(scene, name, target, direction, width, distance=None):
    lens = bpy.data.cameras.new(name)
    lens.type, lens.ortho_scale, lens.clip_end = "ORTHO", width, 3600
    cam = bpy.data.objects.new(name, lens)
    scene.collection.objects.link(cam)
    d = Vector(direction).normalized()
    cam.location = Vector(target) + d * (distance or max(75, width * 1.8))
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    return cam


def build_and_verify():
    OUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.name = "鹦鹉洲长江大桥 · study"
    layer(scene, "建筑 · 鹦鹉洲长江大桥")
    suspension.build(web=False)
    apply_materials()
    authored = [o for o in scene.objects if o.type == "MESH" and "ink_material" in o]
    verify_solids(authored)
    expected = stats(authored)
    print(f"Authored studio model: objs={expected[0]}, tris={expected[1]}, min={tuple(round(v, 3) for v in expected[2])}, max={tuple(round(v, 3) for v in expected[3])}", flush=True)

    bpy.ops.object.select_all(action="DESELECT")
    for o in authored:
        o.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(GLB),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
    )
    bpy.ops.object.select_all(action="DESELECT")

    # Add decimated hidden Tripo reference layers after GLB export so they never pollute GLB.
    for key, scale, deg_z, offset in REFERENCES:
        import_reference(scene, key, scale, deg_z, offset)

    studio_lights(scene)
    points = [o.matrix_world @ v.co for o in authored for v in o.data.vertices if (o.matrix_world @ v.co).z >= -.06]
    direction = Vector((2.9, -1.03, .89)).normalized()
    rot = (-direction).to_track_quat("-Z", "Y")
    side, up = rot @ Vector((1, 0, 0)), rot @ Vector((0, 1, 0))
    ranges = [(min(p.dot(ax) for p in points), max(p.dot(ax) for p in points)) for ax in (side, up, direction)]
    target = sum((ax * ((a + b) / 2) for ax, (a, b) in zip((side, up, direction), ranges)), Vector())
    full_w = max(ranges[0][1] - ranges[0][0], (ranges[1][1] - ranges[1][0]) * (1680 / 700)) * 1.13
    cam_full = viewpoint(scene, "建筑全貌", target, direction, full_w)
    cam_craft = viewpoint(scene, "主缆、吊杆与边梁", (7.40, -34, 10.6), (.66, .70, .28), 11.8)
    cam_detail = viewpoint(scene, "中央主塔横梁桥名", (0, -1.09, 33.45), (.12, -1, .07), 24)
    cam_under = viewpoint(scene, "主梁开口底面与中塔墩身", (0, -16, 6.2), (.86, -.50, -.12), 34, distance=32)
    scene.camera = cam_full

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)
    print(f"Saved {BLEND} ({BLEND.stat().st_size:,} bytes)", flush=True)

    # Render test verification plates before factory-reset round-trip check.
    for cam, res, out_path in (
        (cam_full, (1680, 700), OUT / "yingwuzhou-test-full.png"),
        (cam_craft, (1120, 680), OUT / "yingwuzhou-test-craft.png"),
        (cam_detail, (1120, 680), OUT / "yingwuzhou-test-detail.png"),
        (cam_under, (1120, 680), OUT / "yingwuzhou-test-underside.png"),
    ):
        scene.camera = cam
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)

    # Round-trip GLB read-back verification in a clean Blender process state.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(GLB))
    bpy.context.view_layer.update()
    reloaded = list(bpy.context.scene.objects)
    if any(o.type != "MESH" or "Ground for studio" in o.name for o in reloaded):
        raise ValueError("Unexpected non-bridge object in yingwuzhou-refined.glb")
    actual = stats(reloaded)
    print(f"GLB round-trip: objs={actual[0]}, tris={actual[1]}, min={tuple(round(v, 3) for v in actual[2])}, max={tuple(round(v, 3) for v in actual[3])}, bytes={GLB.stat().st_size:,}", flush=True)
    if expected[:2] != actual[:2] or any((a - b).length > .01 for a, b in zip(expected[2:], actual[2:])):
        raise ValueError(f"GLB geometry mismatch: {expected} -> {actual}")


if __name__ == "__main__":
    build_and_verify()
