"""Rebuild independent, full-resolution portfolio files for the original city.

Run in an isolated background process. Existing gallery meshes, the world
and model-specific source .blend files are never touched. Original Tripo
scans, when present, remain on hidden comparison layers in each project.
"""

import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import (OUTPUT, STUDIES, atlas, bridge_metric, bridge_profile,  # noqa: E402
                   landmarks, studio, viewpoint)
from study_export import package_scene  # noqa: E402


def transform(objects, matrix):
    bpy.context.view_layer.update()
    for obj in objects:
        obj.matrix_world = matrix @ obj.matrix_world
    bpy.context.view_layer.update()


def split_site(scene, key):
    """Restore the author's local metres before assembling the shared plates."""
    if key == "tower":
        t = landmarks.tower
        t.build()
        transform(list(scene.objects), Matrix.Scale(1 / t.UNIT, 4))
        return [(key, (51.4, -90, (0, 0, t.PAVING / t.UNIT)))]
    if key == "qc":
        # The old shoreline compresses the vertical, river and quay axes differently.
        # Build the unconstrained pavilion and restore the gate's full scale.
        objects = landmarks.gardens.qc(on_site=False)
        unit = landmarks.qingchuan.UNIT
        transform(objects, Matrix.Scale(1 / unit, 4))
        shift = Vector((30.2, -1.41, 0)) / (unit * .85)
        transform(landmarks.tiemen.build(), Matrix.Translation(shift))
        scale, degrees, base = landmarks.tiemen.REFERENCE
        return [(key, (25., -90, (0, -1.38, .76 / unit))),
                ("tiemen", (scale, degrees, shift + Vector(base)))]
    if key == "bridge":
        bridge_metric.build(detail=True)
        p = bridge_profile
        # Same span, panel and inscription registration as bridge_study.py.
        return [("bridge-" + label, Matrix.Translation(translation) @ Matrix.Scale(scale, 4))
                for label, scale, translation in (
                    ("span", 1155.5, (0, 0, p.ROAD - .017 * 1155.5)),
                    ("truss", 90, (0, 64, p.ROAD - 16.2)),
                    ("tower", 35, (p.TOWER_X - 1.22, p.TOWER_Y + .99, p.ROAD - 9.7)))]
    if key == "yingwuzhou":
        import yingwuzhou_metric
        STUDIES[key] = yingwuzhou_metric
        yingwuzhou_metric.build()
        return yingwuzhou_metric.REFERENCES

    landmarks.BUILDERS[key]()
    if key in STUDIES:
        registration = STUDIES[key].REFERENCE
        references = [(key, registration)]
        if key == "hongshan":
            import baotong
            x, y, z, factor = landmarks.hongshan.MAIN_HALL
            scale, a, base = baotong.REFERENCE
            pose = Vector((x, y, z)) + Vector(base) * factor
            references.append(("baotong", (scale * factor, a, pose)))
        return references
    # Fit the clock tower and stair to the corresponding upper sections,
    # avoiding the asymmetry introduced by the bases in the source scans.
    return [(key, {
        "tv": (221.2, -90, (0, 0, 0)),
        "customs": (45.85, 90, (0, -3.15, 0)),
        "watertower": (41.32, 0, (0, -1.94, 0)),
        "chutian": (38.91, -90, (-.856, 9.62, 0)),
    }[key])]


def detail_cameras(scene, key):
    if key in STUDIES or key == "chutian":
        study = landmarks.chutian if key == "chutian" else STUDIES[key]
        for _, label, center, angle, width in study.DETAILS:
            viewpoint(scene, label, center, angle, width)
        return
    if key == "tower":
        t = landmarks.tower
        for side, x, y in (("西", -1, 0), ("南", 0, -1), ("东", 1, 0), ("北", 0, 1)):
            target = Vector((x * t.PLAQUE_RADIUS, y * t.PLAQUE_RADIUS, t.PLAQUE_HEIGHT)) / t.UNIT
            viewpoint(scene, side + "面五层匾额", target, (x - y * .07, y + x * .07, .015), 5.45 / t.UNIT)
        return
    for title, at, direction, width in {
        "tv": (("塔楼环窗", (0, 0, 114.4), (.44, -1, .17), 48),
               ("塔座环屏", (0, 0, 10.8), (.35, -1, .36), 57)),
        "qc": (("主阁", (0, 0, 9.1), (.51, -1, .32), 39),
               ("关楼", (53.82, -2.51, 13), (-.43, -1, .3), 62)),
        "bridge": (("主桥钢桁梁", (0, 0, 23), (1, -.094, .094), 165),
                   ("桥头堡", (6, 581, 24.5), (1, .56, .23), 107)),
        "customs": (("钟楼与表盘", (0, -6.6, 30.5), (.43, -1, .14), 37),
                    ("正门与柱廊", (0, -12, 11), (.12, -1, .05), 38)),
        "watertower": (("瞭望室与砖檐", (0, -5.5, 32.75), (-.59, -1, .16), 33),
                       ("石基与双门", (-2.55, -8, 5.92), (-.39, -1, .055), 21.5)),
    }[key]:
        viewpoint(scene, title, at, direction, width)


def original(key):
    title, _ = atlas.ORIGINAL[key]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = title
    scene.unit_settings.system = "METRIC"
    references = split_site(scene, key)
    bpy.context.view_layer.update()
    for obj in list(scene.objects):
        if obj.get("ink_lod") == "far":
            bpy.data.objects.remove(obj, do_unlink=True)
        elif obj.type == "MESH" and not obj.get("terrain_skirt"):
            # Only trim the ground skirts; local origins of instanced parts move with them.
            if min((obj.matrix_world @ Vector(v)).z for v in obj.bound_box) < -1 and obj.data.users == 1:
                obj["terrain_skirt"] = True
    studio(scene, key)
    if key in ("bridge", "yingwuzhou"):
        scene.camera.data.clip_end = 14000
        floor = next(o for o in scene.objects if o.name.startswith("Ground for studio"))
        floor.scale.x = floor.scale.y = 5.
        scene.cycles.samples = 24
        scene.cycles.use_denoising = False
    detail_cameras(scene, key)
    for area in bpy.context.window.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active
            view.region_3d.view_perspective = "CAMERA"
            view.clip_end = 15000.
            view.shading.color_type = "MATERIAL"
            view.overlay.show_overlays = False
    bpy.context.view_layer.update()
    package_scene(key, title, references)


if __name__ == "__main__":
    OUTPUT.mkdir(exist_ok=True, parents=True)
    keys = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    for key in keys or atlas.ORIGINAL:
        original(key)
