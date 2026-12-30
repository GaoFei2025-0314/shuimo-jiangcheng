"""Rebuild editable models, studio renders and the single-file map's baked meshes."""
from array import array
import base64
import importlib
import json
from math import cos, pi, sin, sqrt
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
import bridge_profile
import landmarks
import bridge_metric
import neighborhood
import tower_park
import trees
import architecture_codec
import atlas

# Rebuilding in the same Blender MCP session should pick up edited model sources.
for module in (mesh, bridge_profile, landmarks, bridge_metric, neighborhood, tower_park, trees, architecture_codec, atlas):
    importlib.reload(module)

STUDIES = {**landmarks.STUDIES, **tower_park.STUDIES, "moshan_gate": landmarks.chutian.PhoenixGate}

# Blender is Z-up; the web map is Y-up. Points map (x, y, z) -> (x, z, -y).
Y_UP = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
# 64-sample Fibonacci sky-dome rays spanning low lateral gallery elevations (y in [0.12, 0.97]).
_GOLDEN = pi * (3.0 - sqrt(5.0))
def _dome_ray(i):
    y = 0.12 + 0.85 * ((i + 0.5) / 64.0)
    r = sqrt(max(0.0, 1.0 - y * y))
    return Vector((r * cos(_GOLDEN * i), y, r * sin(_GOLDEN * i))).normalized()


HEMI_RAYS = [_dome_ray(i) for i in range(64)]


def decode_oct_normal(u, v):
    x, y = u / 127.0, v / 127.0
    z = 1.0 - abs(x) - abs(y)
    if z < 0.0:
        ox, oy = x, y
        x = (1.0 - abs(oy)) * (1.0 if ox >= 0.0 else -1.0)
        y = (1.0 - abs(ox)) * (1.0 if oy >= 0.0 else -1.0)
    return Vector((x, y, z)).normalized()


def _encode_block_meshes(sources, target_step=1.0 / 256.0):
    """Quantize one logical block into a local Int16 frame with selective normals & Forsyth order.
    `sources` is a list of (obj, apply_world_matrix) pairs.
    """
    raw_tris = []
    min_pt = [float("inf"), float("inf"), float("inf")]
    max_pt = [float("-inf"), float("-inf"), float("-inf")]
    use_normals = any(
        obj.get("ink_smooth_angle") is not None or any(f.use_smooth for f in obj.data.polygons)
        for obj, _ in sources
    )

    for obj, use_world in sources:
        geo = obj.data
        geo.calc_loop_triangles()
        world_pos = obj.matrix_world if use_world else Matrix.Identity(4)
        norm_mat = (obj.matrix_world.to_3x3().inverted_safe().transposed()
                    if use_world else Matrix.Identity(3))
        pos_yup = []
        for vert in geo.vertices:
            vx, vy, vz = world_pos @ vert.co
            p = (vx, vz, -vy)
            pos_yup.append(p)
            for axis in range(3):
                if p[axis] < min_pt[axis]:
                    min_pt[axis] = p[axis]
                if p[axis] > max_pt[axis]:
                    max_pt[axis] = p[axis]

        corner_normals = geo.corner_normals if use_normals else None
        for tri in geo.loop_triangles:
            tri_pts = [pos_yup[i] for i in tri.vertices]
            if use_normals:
                tri_octs = []
                for li in tri.loops:
                    n = (norm_mat @ corner_normals[li].vector).normalized()
                    tri_octs.append(architecture_codec.encode_octahedral_normal(n.x, n.z, -n.y))
            else:
                tri_octs = None
            raw_tris.append((tri_pts, tri_octs))

    if not raw_tris:
        return (0.0, 0.0, 0.0, target_step), [], [], ([] if use_normals else None)

    origin = tuple((lo + hi) * 0.5 for lo, hi in zip(min_pt, max_pt))
    half_extent = max((hi - lo) * 0.5 for lo, hi in zip(min_pt, max_pt))
    scale = max(half_extent / 32767.0, target_step)
    if scale == 1.0 / 128.0 and max(max(abs(v) for v in min_pt), max(abs(v) for v in max_pt)) <= 255.9:
        origin = (0.0, 0.0, 0.0)
    frame = (origin[0], origin[1], origin[2], scale)
    inv_scale = 1.0 / scale

    def quantize(p):
        return (
            max(-32767, min(32767, round((p[0] - origin[0]) * inv_scale))),
            max(-32767, min(32767, round((p[1] - origin[1]) * inv_scale))),
            max(-32767, min(32767, round((p[2] - origin[2]) * inv_scale))),
        )

    positions = {}
    vertices_flat = []
    normals_flat = [] if use_normals else None
    indices = []
    seen_faces = set()

    for tri_pts, tri_octs in raw_tris:
        q_pts = [quantize(p) for p in tri_pts]
        a, b, c = q_pts
        ab = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        ac = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        if all(ab[i] * ac[(i + 1) % 3] == ab[(i + 1) % 3] * ac[i] for i in range(3)):
            continue
        face_key = tuple(sorted(q_pts))
        if face_key in seen_faces:
            continue
        seen_faces.add(face_key)
        if use_normals:
            for q, oct_uv in zip(q_pts, tri_octs):
                key = (q[0], q[1], q[2], oct_uv[0], oct_uv[1])
                idx = positions.get(key)
                if idx is None:
                    idx = len(positions)
                    positions[key] = idx
                    vertices_flat.extend(q)
                    normals_flat.extend(oct_uv)
                indices.append(idx)
        else:
            for q in q_pts:
                idx = positions.get(q)
                if idx is None:
                    idx = len(positions)
                    positions[q] = idx
                    vertices_flat.extend(q)
                indices.append(idx)

    return frame, vertices_flat, indices, normals_flat


def encode_scene(scene):
    """Encode a Blender scene into compact local-frame meshes with instancing and LOD."""
    shared = {}
    mesh_objects = []
    for obj in scene.objects:
        if obj.type == "MESH" and "ink_material" in obj:
            mesh_objects.append(obj)
            shared.setdefault(obj.data.name, []).append(obj)

    prototypes = []
    local_singles = []
    batches = {}
    for obj in mesh_objects:
        is_smooth = obj.get("ink_smooth_angle") is not None or any(f.use_smooth for f in obj.data.polygons)
        key = (obj["ink_material"], obj.get("ink_lod"))
        copies = shared[obj.data.name]
        if len(copies) > 1:
            if copies[0] is obj:
                prototypes.append((key, obj.name, copies))
            continue
        if obj.get("ink_local_frame"):
            local_singles.append((key, obj.name, obj))
        else:
            batches.setdefault((key[0], key[1], is_smooth), []).append(obj)

    encoded_blocks = []
    lod_order = {None: 0, "near": 1, "far": 2}

    def step_for(obj):
        return 1.0 / 2048.0 if obj.get("ink_local_frame") == "micro" else 1.0 / 1024.0

    for (mat_key, lod_key, is_smooth), objs in sorted(
            batches.items(), key=lambda item: (item[0][0], lod_order[item[0][1]], item[0][2])):
        frame, verts, indices, oct_normals = _encode_block_meshes(
            [(o, True) for o in objs],
            target_step=1.0 / 256.0 if is_smooth else 1.0 / 128.0,
        )
        if indices:
            encoded_blocks.append((mat_key, lod_key, None, frame, verts, indices, oct_normals, is_smooth))

    for key, name, obj in sorted(local_singles, key=lambda item: (item[0][0], lod_order[item[0][1]], item[1])):
        frame, verts, indices, oct_normals = _encode_block_meshes([(obj, True)], target_step=step_for(obj))
        if indices:
            encoded_blocks.append((key[0], key[1], None, frame, verts, indices, oct_normals, True))

    for key, name, copies in sorted(prototypes, key=lambda item: (item[0][0], lod_order[item[0][1]], item[1])):
        frame, verts, indices, oct_normals = _encode_block_meshes([(copies[0], False)], target_step=step_for(copies[0]))
        if indices:
            matrices = [Y_UP @ obj.matrix_world @ Y_UP.inverted() for obj in copies]
            encoded_blocks.append((key[0], key[1], matrices, frame, verts, indices, oct_normals, True))

    # Build a single world-space BVHTree across all static blocks and placed instances.
    world_points, bvh_tris = [], []

    def dequantize_points(frame, verts):
        ox, oy, oz, scale = frame
        return [Vector((ox + verts[i] * scale, oy + verts[i + 1] * scale, oz + verts[i + 2] * scale))
                for i in range(0, len(verts), 3)]

    def add_bvh(points, indices, matrix=None):
        base = len(world_points)
        if matrix is None:
            world_points.extend(points)
        else:
            world_points.extend(matrix @ p for p in points)
        bvh_tris.extend((base + indices[k], base + indices[k + 1], base + indices[k + 2])
                        for k in range(0, len(indices), 3))

    block_points = []
    for material_key, lod, matrices, frame, verts, indices, oct_normals, _ in encoded_blocks:
        pts = dequantize_points(frame, verts)
        block_points.append(pts)
        if lod == "far":
            continue  # An alternate silhouette must not shade the detailed model.
        if matrices is None:
            add_bvh(pts, indices)
        else:
            for matrix in matrices:
                add_bvh(pts, indices, matrix)

    tree = BVHTree.FromPolygons(world_points, bvh_tris, all_triangles=True)

    def exposure(v, normal=None):
        if normal is None:
            return sum(tree.ray_cast(v + d * 0.045, d, 27)[0] is None for d in HEMI_RAYS) / len(HEMI_RAYS)
        rays = [d for d in HEMI_RAYS if d.dot(normal) > 0.05]
        if not rays:
            return 0.0
        origin = v + normal * 0.04
        return sum(tree.ray_cast(origin + d * 0.035, d, 27)[0] is None for d in rays) / len(rays)

    def quantize_ao(exp_val):
        return min(255, round(32 * exp_val) * 8)

    result = []
    for (material_key, lod, matrices, frame, verts, indices, oct_normals, reorder), pts in zip(encoded_blocks, block_points):
        if len(pts) > 65535:
            raise ValueError(f"{material_key} exceeds 16-bit index budget ({len(pts)} vertices)")
        normals = ([decode_oct_normal(oct_normals[i * 2], oct_normals[i * 2 + 1]) for i in range(len(pts))]
                   if oct_normals is not None else None)
        if matrices is None:
            light = [quantize_ao(exposure(p, normals[i] if normals is not None else None))
                     for i, p in enumerate(pts)]
            transforms = None
        else:
            # Sample up to 16 evenly spaced copies when estimating average sky visibility.
            step = max(1, len(matrices) // 16)
            samples = matrices[::step][:16]
            sample_norm_mats = [m.to_3x3().inverted_safe().transposed() for m in samples]
            if normals is not None:
                light = [
                    quantize_ao(sum(
                        exposure(m @ p, (nm @ normals[i]).normalized())
                        for m, nm in zip(samples, sample_norm_mats)
                    ) / len(samples))
                    for i, p in enumerate(pts)
                ]
            else:
                light = [quantize_ao(sum(exposure(m @ p) for m in samples) / len(samples)) for p in pts]
            transforms = [m[r][c] for m in matrices for c in range(4) for r in range(3)]

        if reorder:
            opt_verts, opt_indices, opt_light, opt_normals = architecture_codec.optimize_mesh(
                verts, indices, light, oct_normals
            )
        else:
            opt_verts, opt_indices, opt_light, opt_normals = verts, indices, light, oct_normals
        record = {
            "material": material_key,
            "lod": lod,
            "frame": frame,
            "arrays": (opt_verts, opt_indices, opt_light, ()),
        }
        if opt_normals is not None:
            record["normals"] = opt_normals
        if transforms is not None:
            record["transforms"] = transforms
        result.append(record)
    return result


def studio(scene, name, study=None):
    """Soft daylight and a paper-coloured ground, kept editable with the subject."""
    wide = name in ("bridge", "yingwuzhou", "chugate", "chumarket", *atlas.BRIDGES)
    scene.render.resolution_x, scene.render.resolution_y = (1680, 700) if wide else (1120, 960)
    directions = {"tv": (.35, -1, .15), "customs": (.49, -1, .21),
                  "tower": (-1.55, -.60, .45), "bridge": (2.8, -1.35, .91),
                  "yingwuzhou": (2.9, -1.03, .89), "guiyuan": (.54, -1, .78),
                  "wuda": (.42, -1, .47)}
    study = study or STUDIES.get(name)
    river = name in atlas.BRIDGES or (name == 'yingwuzhou' and bool(study))
    direction = Vector(study.DIRECTION if study else directions.get(name, (.54, -1.28, .53))).normalized()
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
    if river:
        cam.data.clip_end = max(12000, width * 7)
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
    if study:
        bg.inputs["Color"].default_value = (.75, .82, .95, 1)
        bg.inputs["Strength"].default_value = .7
        light.color = (1, .902, .769)
        light.energy = 4.1
        sun.rotation_euler = Vector(getattr(study, "SUN", (.75, .89, -1))).to_track_quat("-Z", "Y").to_euler()
    elif name == "tv":
        # Keep the pale shaft legible against the paper in the full-height plate.
        bg.inputs["Color"].default_value = (.70, .80, .93, 1)
        bg.inputs["Strength"].default_value = .55
        light.energy = 4.5
        light.color = (1, .91, .79)
        sun.rotation_euler = Vector((.94, .51, -.72)).to_track_quat("-Z", "Y").to_euler()
    elif name == "customs":
        bg.inputs["Color"].default_value = (.70, .80, .93, 1)
        bg.inputs["Strength"].default_value = .55
        light.energy = 4.5
        light.color = (1, .92, .81)
        sun.rotation_euler = Vector((.94, .62, -.72)).to_track_quat("-Z", "Y").to_euler()
    elif name == "watertower":
        bg.inputs["Color"].default_value = (.75, .81, .97, 1)
        bg.inputs["Strength"].default_value = .65
        light.energy = 4.3
        light.color = (1, .887, .74)
        sun.rotation_euler = Vector((.89, .71, -.81)).to_track_quat("-Z", "Y").to_euler()
    floor = mesh.Part("Ground for studio photography", "stone")
    floor_size = max(16000, width * 7) if river else 3600
    floor.box((0, 0, -.56), (floor_size, floor_size, 1))
    obj = floor.finish()
    paper = bpy.data.materials.new("Studio / warm paper")
    paper.diffuse_color = getattr(study, "BACKDROP", (.76, .72, .62, 1))
    if hasattr(study, "BACKDROP"):
        paper.use_nodes = True
        back = paper.node_tree.nodes.get("Principled BSDF")
        back.inputs["Base Color"].default_value = paper.diffuse_color
        back.inputs["Roughness"].default_value = 1
    scene.view_settings.exposure = getattr(study, "EXPOSURE", 0)
    obj.data.materials[0] = paper
    del obj["ink_material"]
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24 if river else 12
    # The stays project to sub-pixel strokes on a full river crossing.
    # A wide denoising kernel erases alternating cables and individual hangers.
    scene.cycles.use_denoising = not river
    if river:
        scene.cycles.filter_width = 1.04
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(OUTPUT / (name + ".png"))


def viewpoint(scene, name, target, direction, width, distance=None):
    lens = bpy.data.cameras.new(name)
    lens.type, lens.ortho_scale, lens.clip_end = "ORTHO", width, max(3600, width * 3)
    camera = bpy.data.objects.new(name, lens)
    scene.collection.objects.link(camera)
    direction = Vector(direction).normalized()
    camera.location = Vector(target) + direction * (distance or max(75, width * 1.8))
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


def detail_visibility(scene, study, suffix):
    """Separate a building from the rest of a walled compound for its elevation plate."""
    include = getattr(study, "DETAIL_GROUPS", {}).get(suffix)
    if include:
        for obj in scene.objects:
            if "ink_material" in obj and not obj.name.startswith("Ground for studio"):
                obj.hide_render = not obj.name.split(" / ")[-1].startswith(include)


def atlas_frame(name, scene, study):
    """Record web extents in metres before removing the low-detail scene.

    A city overview can reserve the full site, orient its cameras and place
    trees without decompressing a single detailed mesh. Ignore buried skirts.
    """
    def scene_axes(v):
        return [round(c, 3) for c in (v[0], v[2], -v[1])]

    corners = [scene_axes(ob.matrix_world @ Vector(p)) for ob in scene.objects
               if ob.type == 'MESH' for p in ob.bound_box]
    x, y, z = zip(*corners)
    frame = {
        "bounds": [min(x), 0, min(z), max(x), max(y), max(z)],
        "direction": list(study.DIRECTION),
        "details": {f"{name}-{suffix}": label
                    for suffix, label, *_ in study.DETAILS},
    }
    if name == "baotong":
        hall = landmarks.hongshan.MAIN_HALL
        frame["court"] = [*scene_axes(hall), hall[3]]
    if name in atlas.BRIDGES or name == "yingwuzhou":
        frame["shots"] = [{"at": scene_axes(at), "eye": scene_axes(eye), "width": w, "height": round(w * 680 / 1120, 2)}
                          for _, _, at, eye, w in study.DETAILS]
    return frame


def bake_model(name, create, render=True, framing=None, *, variant=None):
    window = bpy.context.window
    previous_scene = window.scene
    scene = bpy.data.scenes.new("Wuhan / " + name)
    window.scene = scene
    try:
        study = variant or STUDIES.get(name)
        split_web = bool(study) or name in ("tower", "qc", "tv", "customs", "watertower", "yingwuzhou", "chutian")
        if name == "hongshan":
            # Both views mount the same hall from its independent atlas record.
            create(web=True, include_hall=False)
        elif split_web:
            create(web=True)
        else:
            create()
        bpy.context.view_layer.update()
        web = encode_scene(scene)
        if framing is not None:
            framing.update(atlas_frame(name, scene, study))
        if split_web:
            # Render the same footprint and silhouette with joinery and surface relief.
            for obj in list(scene.objects):
                bpy.data.objects.remove(obj, do_unlink=True)
            if name == "qc":
                # The atlas has full tilework and no anisotropic map placement.
                create(on_site=False)
            else:
                create()
            bpy.context.view_layer.update()
        # The pass is an independent web mesh but shares the pavilion's full atlas plate.
        if name == "qc":
            landmarks.tiemen.at_quay()
            bpy.context.view_layer.update()
        plates = {}
        if name == "bridge_metric" and render:
            studio(scene, "bridge")
            scene.camera.data.clip_end = 6200
            plates["bridge"] = plate(scene, "bridge")
            scene.camera = viewpoint(scene, "武昌引桥与钢桁架", (6, 581, 24.5), (1, .56, .23), 107)
            scene.render.resolution_x, scene.render.resolution_y = 1120, 680
            plates["bridge-detail"] = plate(scene, "bridge-detail")
        if name in landmarks.BUILDERS or study:
            studio(scene, name, study)
            details = []
            if study:
                for suffix, label, center, angle, width in study.DETAILS:
                    # Stand inside the nearest stays for the narrow tower inscriptions.
                    distance = getattr(study, "DETAIL_DISTANCE", {}).get(suffix)
                    details.append((name + "-" + suffix, viewpoint(scene, label, center, angle, width, distance)))
            elif name == "chutian":
                for suffix, label, center, angle, width in landmarks.chutian.DETAILS:
                    details.append(("chutian-" + suffix, viewpoint(scene, label, center, angle, width)))
            elif name == "tower":
                # Fifth-floor boards on all four faces; the west board keeps its original key.
                for key, label, (x, y) in (("tower-plaque", "西", (-1, 0)),
                                           ("tower-plaque-east", "东", (1, 0)),
                                           ("tower-plaque-south", "南", (0, -1)),
                                           ("tower-plaque-north", "北", (0, 1))):
                    skew = (-y * .07, x * .07)
                    details.append((key, viewpoint(scene, label + "面五层匾额",
                                    (x * landmarks.tower.PLAQUE_RADIUS, y * landmarks.tower.PLAQUE_RADIUS,
                                     landmarks.tower.PLAQUE_HEIGHT),
                                    (x + skew[0], y + skew[1], .015), 5.45)))
            elif name == "tv":
                details.append(("tv-head", viewpoint(scene, "塔楼环窗",
                                (0, 0, 114.4), (.44, -1, .17), 48)))
                details.append(("tv-base", viewpoint(scene, "塔座环屏",
                                (0, 0, 10.8), (.35, -1, .36), 57)))
            elif name == "customs":
                details.append(("customs-clock", viewpoint(scene, "钟楼与表盘",
                                (0, landmarks.customs.CY, 30.5), (.43, -1, .14), 37)))
                details.append(("customs-door", viewpoint(scene, "正门与柱廊",
                                (0, -12, 11), (.12, -1, .05), 38)))
            elif name == "watertower":
                details.append(("watertower-crown", viewpoint(scene, "瞭望室与砖檐",
                                (0, -5.5, 32.75), (-.59, -1, .16), 33)))
                details.append(("watertower-base", viewpoint(scene, "石基与双门",
                                (-2.55, -8, 5.92), (-.39, -1, .055), 21.5)))
            elif name == "bridge":
                viewpoint(scene, "桥头堡与钢梁", (0, -57, 11), (1.65, -1.2, .56), 75)
                details.append(("bridge-craft", viewpoint(scene, "铸铁栏花 · 鱼戏莲荷",
                                (5.90, -49.80435, 14.77), (1, -.14, .11), 3.6)))
                details.append(("bridge-name", viewpoint(scene, "武昌桥头「長江大橋」石刻",
                                (5.67, 86.24, 12.652), (-1, -.075, .075), 2.61, distance=2.4)))
            filename = name + ("_metric" if variant else "")
            mesh.save_project(scene, OUTPUT / (filename + ".blend"))
            if not render or name in atlas.SCENERY or (name == "yingwuzhou" and not variant):
                return web, plates
            if name != "bridge":  # The metre-scale model supplies the main and detail plates.
                plates[name] = plate(scene, name)
            if name in atlas.BRIDGES or variant:
                scene.cycles.use_denoising = True
            for key, camera in details:
                scene.camera = camera
                scene.render.resolution_x, scene.render.resolution_y = 1120, 680
                detail_visibility(scene, study, key[len(name) + 1:])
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
    """Rebuild every model, or only the named ones and keep the others' encoded blocks."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    models = {}
    for key, create in landmarks.BUILDERS.items():
        models[key] = create
        if key == "bridge":
            models["bridge_metric"] = bridge_metric.build
    models.update(neighborhood.BUILDERS)
    models.update(tower_park.BUILDERS)
    # The phoenix gate is placed independently at the foot of Moshan.
    models["moshan_gate"] = landmarks.chutian.foothill
    if only:
        unknown = set(only) - set(models) - set(atlas.KEYS)
        if unknown:
            raise ValueError(f"Unknown models: {sorted(unknown)}")
    # Keep every secondary site as a separate deflate stream. This also lets a
    # selected gallery item load without decoding the primary map's architecture.
    additions = {}
    for key in atlas.KEYS:
        if only and key not in only:
            continue
        study = STUDIES[key] = atlas.study(key)
        framing = {}
        geometry, views = bake_model(key, study.build, render, framing)
        additions[key] = {
            **architecture_codec.encode_architecture({key: geometry}),
            **framing,
            "plates": views,
        }
    if additions:
        atlas.write_archive(ROOT / "src" / "architecture-atlas.gen.js", additions)
        print("Exported atlas models:", ", ".join(additions))
        if only and not set(only).intersection(models):
            return
    if only and "chutian" in only:
        only = [*only, "moshan_gate"]
    if only and "bridge" in only:
        only = [*only, "bridge_metric"]
    target = ROOT / "src" / "architecture.gen.js"
    study_file = ROOT / "src" / "architecture-studies.gen.js"
    study_prefix = "// Generated by tools/blender/build.py. Independent park and gallery meshes.\nconst STUDIO_MODELS = "
    plate_file = ROOT / "src" / "architecture-plates.gen.js"
    plate_prefix = "// Cycles studio views, encoded as JPEG for the offline atlas.\nconst LANDMARK_PLATES = "
    if only:
        kept = architecture_codec.split_blocks(architecture_codec.read_source(target.read_text(encoding="utf-8")))
        text = plate_file.read_text(encoding="utf-8")
        plates = json.loads(text[len(plate_prefix):].rstrip().rstrip(";"))
        studies = json.loads(study_file.read_text(encoding="utf-8").split("const STUDIO_MODELS = ", 1)[1].rstrip().rstrip(";"))
    else:
        kept, plates, studies = {}, {}, {}
    web = {}
    for name, create in models.items():
        if only and name not in only:
            continue
        # The park still needs all six meshes at their original scale.
        if name in tower_park.RIDGE:
            frame = {}
            geometry, model_plates = bake_model(name, create, render, frame)
            studies[name] = {**architecture_codec.encode_architecture({name: geometry}), **frame}
        else:
            web[name], model_plates = bake_model(name, create, render)
        plates.update(model_plates)
    if "yingwuzhou" in web:
        # The city compresses its deck into the river reach. Keep the two
        # 850 m spans separate so the gallery alone pays the decoding cost.
        import yingwuzhou_metric as suspension
        importlib.reload(suspension)
        frame = {}
        geometry, images = bake_model("yingwuzhou", suspension.build, render, frame, variant=suspension)
        studies["yingwuzhou"] = {**architecture_codec.encode_architecture({"yingwuzhou": geometry}), **frame}
        plates.update(images)
    order = ("yingwuzhou", *tower_park.RIDGE)
    archive = {key: studies[key] for key in order}
    for key in atlas.SCENERY.intersection(archive):
        archive[key]["details"] = {}
    study_file.write_text(study_prefix + json.dumps(archive, indent=2, ensure_ascii=False) + ";\n", encoding="utf-8")
    fresh = architecture_codec.split_blocks(architecture_codec.encode_architecture(web)) if web else {}
    packed = architecture_codec.join_blocks({name: fresh.get(name) or kept[name]
                                             for name in models if name not in tower_park.RIDGE})
    plate_file.write_text(plate_prefix + json.dumps(atlas.exhibit_plates(plates), indent=2) + ";\n", encoding="utf-8")
    target.write_text(architecture_codec.architecture_source(packed=packed), encoding="utf-8")
    print(f"Exported {len(models) - len(tower_park.RIDGE)} map models, {len(archive)} independent meshes, {target.stat().st_size:,} bytes in the primary stream")
    if not only:
        bake_vegetation()


if __name__ == "__main__":
    # blender --background --python tools/blender/build.py -- [--only tower,bridge] [--keep-plates]
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = args[args.index("--only") + 1].split(",") if "--only" in args else None
    build(only, render="--keep-plates" not in args)
