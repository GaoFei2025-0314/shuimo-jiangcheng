"""Build the layered, 1 BU = 1 m First Bridge master, verify GLB, and photograph it.

Run only in a fresh background process. Tripo inputs are optional local references.
"""

from math import pi, sin
from random import Random
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bridge_metric as bridge
import bridge_profile as p
from mesh import Part, material

OUT = Path(__file__).resolve().parents[2] / "output" / "architecture"
BLEND = OUT / "bridge-study.blend"
GLB = OUT / "bridge-refined.glb"

# Aim the six study cameras at the subjects of the corresponding Commons photographs.
VIEWS = {
    "01": ((-944, -993, 164), (0, -335, 28), 34),
    "02": ((-43, -888, 89), (4.1, -512, 47.8), 88),
    "03": ((118, 515, 5.8), (0, 188, 21.7), 43),
    "04": ((39, 647, 33.6), (2, 555, 26.8), 37),
    "05": ((10.54, 605, 40.69), (2.98, 581, 42.75), 24.7),
    "06": ((10.05, 543, 33.1), (0, 523.7, 28.75), 25),
    "hero": ((-156, -787, 77), (0, -428, 21), 44),
    "tablet": ((9.18, 589.86, 39.82), (10.928, 590, 39.66), 23)
}

PIGMENTS = {
    "stone": ("c6b798", .78, 0), "granite": ("a68b71", .83, 0),
    "bridgeSteel": ("536166", .53, .22), "steel": ("7a7770", .49, .26),
    "ink": ("31383c", .43, .33), "shadow": ("363e43", .57, .17),
    "deck": ("666866", .91, 0), "plaster": ("e7dbc4", .65, 0),
    "bronze": ("af8649", .46, .42), "enamelWhite": ("e1d5b8", .80, 0)
}


def linear(color):
    return tuple((v/3294.6 if v < 11 else ((v/255+.055)/1.055)**2.4)
                 for v in bytes.fromhex(color)) + (1,)


def layer(scene, name):
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[name]
    return group


def reference(scene, key, scale, registration):
    path = OUT / f"bridge-{key}-multiview.glb"
    if not path.exists():
        return
    group = layer(scene, "底稿 · Tripo · " + key)
    before = set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    objects = [o for o in scene.objects if o not in before]
    if not any(o.type == "MESH" for o in objects):
        raise ValueError(f"No reference geometry in {path.name}")
    matrix = Matrix.Translation(registration) @ Matrix.Scale(scale, 4)
    for obj in objects:
        for owner in list(obj.users_collection):
            owner.objects.unlink(obj)
        group.objects.link(obj)
        obj["reference_source"] = path.name
        if obj.parent is None:
            obj.matrix_world = matrix @ obj.matrix_world
        obj.select_set(False)
    group.hide_render = True
    bpy.context.view_layer.layer_collection.children[group.name].hide_viewport = True
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection


def stats(objects):
    bpy.context.view_layer.update()
    corners = [o.matrix_world @ Vector(c) for o in objects for c in o.bound_box]
    return (len(objects), sum(len(o.data.loop_triangles) for o in objects),
            Vector(tuple(map(min, zip(*corners)))), Vector(tuple(map(max, zip(*corners)))))


def verify_shells(objects):
    """Only check authored solids. Exporters may split coincident vertices at hard edges."""
    for data in {obj.data for obj in objects}:
        bm = bmesh.new()
        try:
            bm.from_mesh(data)
            if any(not e.is_manifold or not e.is_contiguous for e in bm.edges):
                raise ValueError(f"Open or inconsistently wound mesh in {data.name}")
            if any(f.calc_area() < 1e-10 for f in bm.faces):
                raise ValueError(f"Zero area face in {data.name}")
        finally:
            bm.free()


def export(objects):
    verify_shells(objects)
    for key, (color, roughness, metal) in PIGMENTS.items():
        mat = material(key)
        mat.diffuse_color = linear(color)
        inputs = mat.node_tree.nodes["Principled BSDF"].inputs
        inputs["Base Color"].default_value = mat.diffuse_color
        inputs["Roughness"].default_value = roughness
        inputs["Metallic"].default_value = metal
    result = stats(objects)
    if abs(result[3].y - result[2].y - 1670.4) > .01:
        raise ValueError(f"Unexpected overall length {result}")
    for obj in objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(GLB), export_format="GLB", use_selection=True,
                              export_yup=True, export_cameras=False, export_lights=False)
    bpy.ops.object.select_all(action="DESELECT")
    return result


def surface(mat, *, stone=False, water=False):
    """A small-scale break in the pigment, with courses in world units on masonry."""
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    shader = nodes["Principled BSDF"]
    pos = nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    if stone:
        axes = nodes.new("ShaderNodeSeparateXYZ")
        link(pos, axes.inputs[0])
        run = nodes.new("ShaderNodeMath")
        run.operation = "ADD"
        link(axes.outputs[0], run.inputs[0])
        link(axes.outputs[1], run.inputs[1])
        uv = nodes.new("ShaderNodeCombineXYZ")
        link(run.outputs[0], uv.inputs[0])
        link(axes.outputs[2], uv.inputs[1])
        blocks = nodes.new("ShaderNodeTexBrick")
        link(uv.outputs[0], blocks.inputs["Vector"])
        for k, v in {"Scale": 1., "Mortar Size": .010, "Brick Width": 1.28,
                     "Row Height": .57, "Color1": linear("b4997d"),
                     "Color2": linear("a58e77"), "Mortar": linear("766856")}.items():
            blocks.inputs[k].default_value = v
        blocks.offset_frequency = 2
        blocks.offset = .5
        # Dark wet courses blend into warmer ochre above the waterline.
        damp = nodes.new("ShaderNodeMapRange")
        for k, v in {"From Min": .27, "From Max": 4., "To Min": .81, "To Max": .0}.items():
            damp.inputs[k].default_value = v
        link(axes.outputs[2], damp.inputs[0])
        pigment = nodes.new("ShaderNodeMixRGB")
        pigment.blend_type = "MULTIPLY"
        pigment.inputs[2].default_value = (.52, .37, .28, 1)
        link(damp.outputs[0], pigment.inputs[0])
        link(blocks.outputs[0], pigment.inputs[1])
        link(pigment.outputs[0], shader.inputs["Base Color"])
    if water:
        stretch = nodes.new("ShaderNodeVectorMath")
        stretch.operation = "MULTIPLY"
        stretch.inputs[1].default_value = (.235, 1.10, 1)
        link(pos, stretch.inputs[0])
        pos = stretch.outputs[0]
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.1 if water else 10.
    noise.inputs["Detail"].default_value = 3
    link(pos, noise.inputs[0])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .32
    bump.inputs["Distance"].default_value = .54 if water else .007
    link(noise.outputs[0], bump.inputs["Height"])
    link(bump.outputs["Normal"], shader.inputs["Normal"])
    # Only the camera sees this light haze. It shouldn't tint cast shadows.
    path = nodes.new("ShaderNodeLightPath")
    veil = nodes.new("ShaderNodeMapRange")
    for k, v in {"From Min": 135., "From Max": 3800., "To Max": .36}.items():
        veil.inputs[k].default_value = v
    link(path.outputs["Ray Length"], veil.inputs[0])
    amount = nodes.new("ShaderNodeMath")
    amount.operation = "MULTIPLY"
    link(path.outputs["Is Camera Ray"], amount.inputs[0])
    link(veil.outputs[0], amount.inputs[1])
    mist = nodes.new("ShaderNodeEmission")
    mist.inputs[0].default_value = (1.08, 1.08, .97, 1)
    mix = nodes.new("ShaderNodeMixShader")
    link(amount.outputs[0], mix.inputs[0])
    link(shader.outputs[0], mix.inputs[1])
    link(mist.outputs[0], mix.inputs[2])
    link(mix.outputs[0], nodes["Material Output"].inputs[0])


def daylight(scene):
    layer(scene, "布景 · 天光与江水")
    scene.view_settings.look = "AgX - Medium High Contrast"
    world = scene.world = bpy.data.worlds.new("江城薄霭")
    world.use_nodes = True
    nodes, link = world.node_tree.nodes, world.node_tree.links.new
    axes = nodes.new("ShaderNodeSeparateXYZ")
    link(nodes.new("ShaderNodeTexCoord").outputs["Generated"], axes.inputs[0])
    sky = nodes.new("ShaderNodeValToRGB")
    near, high = sky.color_ramp.elements
    near.color = (1.57, 1.36, 1.07, 1)
    high.position, high.color = .26, (.30, .54, .81, 1)
    link(axes.outputs[2], sky.inputs[0])
    link(sky.outputs[0], nodes["Background"].inputs["Color"])
    nodes["Background"].inputs[1].default_value = .87
    for direction, power, tint, radius in (((.65, .7, -.66), 6.1, (1, .80, .58), .09),
                                           ((-.69, -.39, -.72), 2.14, (.79, .89, 1), .48)):
        sun = bpy.data.lights.new("江上斜阳", "SUN")
        sun.energy, sun.color, sun.angle = power, tint, radius
        obj = bpy.data.objects.new(sun.name, sun)
        bpy.context.collection.objects.link(obj)
        obj.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    river = Part("长江 · 展示水位", "steel")
    river.box((0, 0, -1), (16000, 16000, 2))
    obj = river.finish()
    water = obj.data.materials[0] = material("steel").copy()
    water.name = "长江 · 碧色"
    inputs = water.node_tree.nodes["Principled BSDF"].inputs
    inputs["Base Color"].default_value = linear("5e6e68")
    inputs["Roughness"].default_value = .225
    inputs["Metallic"].default_value = .32
    surface(water, water=True)
    banks(scene)
    for key in PIGMENTS:
        surface(material(key), stone=(key == "granite"))


def banks(scene):
    """Scenery for the photographs only. Keep the bridge and bank meshes separable."""
    import trees
    rng = Random(1957)
    layer(scene, "布景 · 两岸")
    soil = Part("岸坡 · 展示地形", "stone")
    stone = Part("滨江步道", "granite")
    walkway = p.level(p.TOWER_Y) + p.BASE

    def height(bank, x, y):
        run = abs(p.end(bank)) - p.MAIN
        u = min(1, max(0, (y-p.MAIN-25)/(run-25)))
        hill = min(1, max(0, (abs(x)-15)/37))
        return (walkway + u*(p.level(p.end(bank)) - walkway -.53)
                + hill*(4*sin(x*.043+y*.024) + sin(y*.07)*1.3 + u*(11+7*sin(x*.018))))

    for bank in (-1, 1):
        d = abs(p.end(bank))
        for i in range(7):
            front = p.MAIN-5.55+.72*i
            height_top = walkway*(i+1)/7
            stone.box((0, bank*(front+18), height_top/2-.16), (9200, 36, height_top+.32))
        # Ramp the earth to meet the road at either end while exposing the arches.
        xs = [-4600, *range(-1152, 1153, 12), 4600]
        ys = [p.MAIN+15, *range(610, int(d), 7), d, d+54, d+370, d+4150]
        surface_points = [(x, bank*y, height(bank,x,y)) for y in ys for x in xs]
        n = len(xs)
        soil.solid(surface_points, [(j, j+1, j+n+1, j+n)[::bank] for i in range(len(ys)-1)
                                    for j in range(i*n, i*n+n-1)])
    stone.finish()
    grass = soil.finish()
    grass.data.materials[0] = material("stone").copy()
    grass.data.materials[0].node_tree.nodes["Principled BSDF"].inputs[0].default_value = linear("697158")
    surface(grass.data.materials[0])

    models = []
    for i, species in enumerate(("broadleaf", "pine", "willow")):
        lods, _ = trees.build_tree(species, trees.VARIANTS[species][0], i)
        canopy = trees.InkTreeMesh(7, trees.SPRAY_RINGS, spray=True)
        for x, y, z, w, h, d, rgb, a in trees.VARIANTS[species][0]["crowns"]:
            for k in range(5):
                tint = tuple(c**2.98 for c in trees.pigment(rgb))
                canopy.crown((x+rng.uniform(-.40,.40)*w, y+rng.uniform(-.31,.34)*h,
                              z+rng.uniform(-.46,.39)*d, w*.87, h*.73, d*.81, tint, a+k))
        leaves = canopy.finish(species + " shoreline")
        trunk = lods["midAssets"]["wood"].data
        for color in trunk.color_attributes["pigment"].data:
            color.color = (*[c**2.2 for c in color.color[:3]], 1)
        models.append((trunk, leaves.data))
        bpy.data.objects.remove(leaves, do_unlink=True)
        for level in lods.values():
            for o in level.values():
                bpy.data.objects.remove(o, do_unlink=True)
    surface(trees.tree_material())
    for bank in (-1, 1):
        for side in (-1, 1):
            for i in range(669):
                x = side*(19 + 840*rng.random()**1.6)
                y = p.MAIN + rng.uniform(18, 296 if i < 387 else 103)
                if (bank > 0 and 17 < x < 50 and y < 665) or (bank < 0 and -64 < x < -18 and y < 649):
                    continue
                z = height(bank, x, y)-.52
                size = rng.uniform(1.52, 2.98) if abs(x)<115 else rng.uniform(2.67, 4.66)
                if bank < 0 and x < 0 and y < 690:
                    size *= .58
                yaw = rng.uniform(-pi, pi)
                for data in rng.choice(models):
                    obj = bpy.data.objects.new(data.name, data)
                    bpy.context.collection.objects.link(obj)
                    obj.location = (x, y*bank, z)
                    obj.scale = (size, size, size)
                    obj.rotation_euler.z = yaw

    skyline(scene)


def skyline(scene):
    """Two muted, removable bands of distant buildings. They are not geographic data."""
    layer(scene, "布景 · 远城意象")
    rng = Random(128)
    for i, tint in enumerate(("778488", "96a3ab")):
        mass = Part("远景 · " + str(i+1), "stone")
        for bank in (-1, 1):
            for j in range(-42, 43):
                x = j*47 + rng.uniform(-10, 10)
                if abs(x) < 60:
                    continue
                y = bank * rng.uniform(983+350*i, 1200+440*i)
                w, d = rng.uniform(29, 59), rng.uniform(22, 43)
                rise = 28 + 24*i + 42*rng.random() + 65*rng.random()**5
                mass.box((x, y, rise/2), (w, d, rise))
                mass.box((x, y, rise+.4), (.74*w, d*.87, 4))
                mass.box((x-.28*w, y-bank*d*.48, rise*.46), (.32*w, .29*d, rise*.94))
                for dx in (.08, .39):
                    mass.box((x+dx*w, y-bank*d/2, rise*.52), (.046*w, 1.64, rise*.96))
        obj = mass.finish()
        mat = obj.data.materials[0] = material("stone").copy()
        mat.name = "远岸 · " + str(i+1)
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = linear(tint)
        surface(mat)


def cameras(scene):
    layer(scene, "机位 · 实拍对照")
    for key, (eye, target, lens) in VIEWS.items():
        data = bpy.data.cameras.new("机位 " + key)
        data.lens, data.clip_end, data.clip_start = lens, 12500, .05
        cam = bpy.data.objects.new("机位 " + key, data)
        bpy.context.collection.objects.link(cam)
        cam.location = eye
        cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = scene.objects["机位 hero"]
    scene.render.engine = "CYCLES"
    scene.cycles.use_denoising = True
    scene.cycles.samples = 24
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1120
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active
            view.clip_end = 12500
            view.region_3d.view_perspective = "CAMERA"
            view.overlay.show_overlays = False
            view.shading.color_type = "MATERIAL"
    scene.render.filepath = str(OUT / "bridge-study-hero.png")


def photograph(keys):
    scene = bpy.context.scene
    for key in keys:
        if key not in VIEWS:
            raise KeyError(key)
        scene.camera = scene.objects["机位 " + key]
        scene.render.filepath = str(OUT / f"bridge-study-{key}.png")
        bpy.ops.render.render(write_still=True)


def build_master():
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.name = "武汉长江大桥 · 1 m"
    scene["reference"] = "docs/landmark-atlas.md"
    for label, make in (("01 · 八墩九孔", bridge.main_structure), ("02 · 双线铁路", bridge.railway),
                        ("03 · 桥面与栏花", bridge.roadway), ("04 · 两岸引桥", bridge.approaches),
                        ("05 · 桥头堡", bridge.bridgeheads)):
        layer(scene, label)
        make(True)
    result = export(list(scene.objects))
    print("Bridge mesh", result, GLB.stat().st_size, flush=True)
    # Place the raw reconstruction passes in separate, switchable reference layers.
    reference(scene, "span", 1155.5, (0, 0, p.ROAD-.017*1155.5))
    reference(scene, "truss", 90, (0, 64, p.ROAD-16.2))
    reference(scene, "tower", 35, (p.TOWER_X-1.22, p.TOWER_Y+.99, p.ROAD-9.7))
    daylight(scene)
    cameras(scene)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)
    return result


def verify(result):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(GLB))
    actual = list(bpy.context.scene.objects)
    if any(obj.type != "MESH" for obj in actual):
        raise ValueError("Unexpected reference or studio object")
    tested = stats(actual)
    if result[:2] != tested[:2] or any((a-b).length > .01 for a, b in zip(result[2:], tested[2:])):
        raise ValueError(f"GLB geometry changed {result} → {tested}")
    print("Bridge round trip OK", tested, flush=True)


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Run in a separate Blender background process")
    OUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    verify(build_master())
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    photograph(args or VIEWS)
