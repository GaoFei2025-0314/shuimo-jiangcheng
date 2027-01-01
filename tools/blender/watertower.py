"""Hankou Water Tower in metres. The southwest stair faces local -Y.

The 8.2 m regular octagon and 4 m stair are independent of map scale.
The offsets and storey lines use the three street photographs, checked
against horizontal sections of the Tripo mesh (see docs/landmark-atlas.md).
"""

from math import cos, sin, pi, tau

import bpy
import numpy as np

from civic import _course, _disc, _opening, _point, _round, _section, _sides, _wall
from mesh import Part, placement

SIDE = 8.2
RADIUS = SIDE / (2 * sin(pi / 8))
APOTHEM = RADIUS * cos(pi / 8)
WINDOW_W, WINDOW_H = 1.18, 2.44
STAIR_Y = -APOTHEM - 1.82
TOP = 41.32
PLINTH = 5.34
BRICK, TRIM, STONE, GLASS, SASH = "wtBrick", "wtTrim", "wtStone", "wtGlass", "wtSash"
SIGNS = (-1, 1)


def _masonry():
    """Pack a continuous running bond with a slight firing variation into the project."""
    mat = bpy.data.materials.get("Wuhan / " + BRICK)
    tree = mat.node_tree
    if not tree.nodes.get("Facing brick"):
        # Ten stretchers across, twenty courses high. The colour map is portable to GLB.
        size = 512
        rng = np.random.default_rng(1909)
        y, x = (np.indices((size, size)) + 0.5) / size
        v = y * 20
        u = x * 10 + 0.5 * (np.floor(v) % 2)
        bed = np.minimum(v % 1, 1 - v % 1)
        joint = np.minimum(u % 1, 1 - u % 1) * 3
        gap = np.minimum(bed, joint)
        value = rng.normal(1, 0.06, (20, 10))[v.astype(int), u.astype(int) % 10]
        grain = rng.normal(0, 0.028, v.shape)
        stone = np.array([0.693, 0.56, 0.44])
        clay = np.array([0.721, 0.369, 0.228])
        mask = np.clip((gap + grain * 0.28 - 0.032) * 27, 0, 1)
        rgb = clay * (mask * value)[..., None] + stone * (1 - mask[..., None])
        rgb += (grain - 0.084 * ((gap < 0.107) & (gap > 0.06)))[..., None]
        tex = bpy.data.images.new("清水红砖 · 错缝", width=size, height=size, alpha=False)
        rgba = np.ones((size, size, 4), dtype=np.float32)
        rgba[:, :, :3] = rgb.clip(0, 1)
        tex.pixels.foreach_set(rgba.ravel())
        tex.pack()
        source = tree.nodes.new("ShaderNodeTexImage")
        source.name = "Facing brick"
        source.image = tex
        source.location = (-650, 150)
        bsdf = tree.nodes.get("Principled BSDF")
        tree.links.new(source.outputs[0], bsdf.inputs["Base Color"])
    for data in {ob.data for ob in bpy.context.scene.objects if ob.get("ink_material") == BRICK}:
        uv = data.uv_layers.new(name="Brick")
        for face in data.polygons:
            nx, ny, nz = face.normal
            for i in face.loop_indices:
                x, y, z = data.vertices[data.loops[i].vertex_index].co
                u, v = (x, y) if abs(nz) > 0.7 else (y * nx - x * ny, z)
                uv.data[i].uv = (u / 2.5, v / 1.64)


def _strip(part, x, y, z, w, h):
    part.solid(
        [(x + s * w / 2, y, z + t * h / 2) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)]
    )


def _place(parts, poses):
    for p in parts:
        p.instance(poses)


def _window(kind, poses, web):
    # Origin at the centre of a reveal. Window heads are stepped brick, not arches.
    w, h, cols, rows = {
        "pair": (WINDOW_W, WINDOW_H, 2, 6),
        "slit": (0.40, 1.38, 1, 4),
        "watch": (0.93, 1.53, 2, 3),
        "stone": (0.48, 1.96, 1, 4),
    }[kind]
    narrow = kind in ("slit", "stone")
    pane = Part("木窗 · 玻璃 " + kind, GLASS)
    sash = Part("木窗 · 窗格 " + kind, SASH)
    sill = Part("木窗 · 石窗台 " + kind, STONE)
    head = Part("木窗 · 折线窗楣 " + kind, STONE if kind == "stone" else TRIM)
    lining = Part("木窗 · 内框 " + kind, "ink")
    # Glass remains inset even at map scale. Mullions share a prototype across floors.
    pane.box((0, 0.246, 0), (w + 0.019, 0.066, h + 0.012))
    for s in SIGNS:
        if not web:
            lining.box((s * (w / 2 - 0.03), 0.127, 0), (0.065, 0.14, h))
            lining.box((0, 0.127, s * (h / 2 - 0.03)), (w, 0.14, 0.065))
    for i in range(1, cols):
        x = (i / cols - 0.5) * w
        if web:
            _strip(sash, x, 0.166, 0, 0.051, h)
        else:
            sash.box((x, 0.137, 0), (0.048, 0.073, h))
    for i in range(1, rows):
        z = (i / rows - 0.5) * h
        thickness = 0.07 if i == rows - 2 and not narrow else 0.041
        if web:
            _strip(sash, 0, 0.147, z, w, thickness + 0.013)
        else:
            sash.box((0, 0.142, z), (w, 0.077, thickness))
    sill.box((0, -0.011, -h / 2 - 0.079), (w + 0.283, 0.39, 0.157))
    vz = h / 2 + 0.317
    span = w + (0.81 if narrow else 0.51)
    head.box((0, -0.111, vz), (span, 0.334, 0.146))
    for s in SIGNS:
        x = s * (span / 2 - 0.084)
        head.box((x, -0.092, vz - 0.146), (0.178, 0.255, 0.243))
        if not web or narrow:
            head.box((x + s * 0.137, -0.115, vz - 0.287), (0.375, 0.345, 0.129))
    if not web:
        head.box((0, -0.125, vz + 0.099), (span + 0.11, 0.382, 0.071))
        sill.box((0, -0.08, -h / 2 - 0.135), (w + 0.18, 0.316, 0.13))
    _place((pane, sash, sill, head, lining), poses)


def _front_faces():
    # The stair abuts a flat, unfenestrated bay. Doors are in the adjacent 45° bays.
    for i in range(8):
        a = i * pi / 4
        face = (APOTHEM * sin(a), -APOTHEM * cos(a), a)
        centres = () if i == 0 else (-1.28, 1.28)
        yield i, face, centres


def _granite(web):
    wall = Part("石基 · 花岗石", STONE)
    trim = Part("石基 · 束腰与门楣", STONE)
    joints = Part("石基 · 灰缝", "granite")
    iron = Part("石基 · 门框与格扇", "ink")
    recess = Part("石基 · 门洞", "plaqueInk")
    glass = Part("石基 · 门楣玻璃", GLASS)
    _round(wall, [(0, RADIUS + 0.22), (0.35, RADIUS + 0.22), (0.46, RADIUS + 0.13)], 8, angle=pi / 8)
    _round(
        trim,
        [
            (4.23, RADIUS + 0.048),
            (4.34, RADIUS + 0.23),
            (4.42, RADIUS + 0.23),
            (4.71, RADIUS + 0.41),
            (4.82, RADIUS + 0.41),
            (4.89, RADIUS + 0.065),
            (PLINTH, RADIUS + 0.065),
        ],
        8,
        angle=pi / 8,
    )
    for i, face, centres in _front_faces():
        a = face[2]
        # Two adjacent doorways are visible left of the stair in the 2024 front photograph.
        entries = i in (1, 7)
        w = 1.32 if i == 7 else 1.017

        # The right bay has a high-sill window next to one door.
        def is_window(u):
            return i == 1 and u == centres[0]

        openings = [_opening(u, w, 0.74 if is_window(u) else 0.42, 3.55) for u in centres] if entries else []
        _wall(wall, face, SIDE, 0.352, 4.26, 0.52, openings)
        for u in centres if entries else ():

            def block(p, dx, d, z, width, depth, height):
                p.box(_point(*face, u + dx, d, z), (width, depth, height), a)

            block(recess, 0, 0.286, 1.989, w + 0.026, 0.093, 3.17)
            block(glass, 0, 0.184, 3.158, w - 0.115, 0.082, 0.568)
            block(iron, 0, 0.113, 2.832, w, 0.151, 0.11)
            block(iron, 0, 0.107, 1.67, 0.08, 0.1, 2.42)
            if is_window(u):
                block(trim, 0, -0.08, 0.665, w + 0.221, 0.374, 0.149)
            else:
                block(trim, 0, -0.08, 0.317, w + 0.221, 0.774, 0.249)
                block(trim, 0, -0.272, 0.114, w + 0.316, 0.804, 0.228)
            block(trim, 0, -0.087, 3.743, w + 0.61, 0.287, 0.242)
            for sign in SIGNS:
                block(trim, sign * (w / 2 + 0.18), -0.074, 3.521, 0.301, 0.198, 0.348)
                if not web:
                    block(iron, sign * (w / 2 - 0.04), 0.08, 1.98, 0.106, 0.112, 3.09)
                    if not is_window(u):
                        # A pair of short stand-offs leaves finger clearance
                        # behind each pull, even on the deeper solid doors.
                        plate, grip = (0.142, -0.034) if i == 1 else (0.235, 0.121)
                        block(iron, sign * 0.102, plate, 1.57, 0.088, 0.027, 0.514)
                        block(iron, sign * 0.102, grip, 1.57, 0.046, 0.044, 0.443)
                        for z in (1.389, 1.751):
                            block(iron, sign * 0.102, (plate + grip) / 2, z, 0.039, plate - grip, 0.059)
                    for z in (0.71, 1.22, 2.57, 3.43):
                        block(iron, sign * w / 4, 0.113, z, w / 2, 0.084, 0.059)
                if i == 1:
                    block(glass, sign * w / 4, 0.189, 1.738, w * 0.39, 0.085, 2.022)
                    for z in (1.54, 2.12):
                        block(iron, sign * w / 4, 0.092, z, w / 2, 0.085, 0.058)
        if not web:
            for row in range(10):
                z = 0.438 + row * 0.38
                for j in range(8):
                    start = (j - 4.5 + row % 2 * 0.5) * 1.245
                    x0 = max(-4.096, start)
                    x1 = min(4.096, start + 1.245)
                    segments = [(x0, x1)]
                    for u in centres if entries and z < 3.55 else ():
                        segments = [
                            (a0, b0)
                            for lo, hi in segments
                            for a0, b0 in ((lo, min(hi, u - w / 2)), (max(lo, u + w / 2), hi))
                            if b0 - a0 > 0.035
                        ]
                    for lo, hi in segments:
                        if hi - lo > 0.035:
                            wall.box(
                                _point(*face, (lo + hi) / 2, -0.026, z + 0.189),
                                (hi - lo - 0.022, 0.108, 0.36),
                                a,
                            )
        if web and not entries:
            for row in range(5):
                for column in range(4):
                    u = (column - 1.5 + (row % 2 - 0.5) / 2) * 1.96
                    joints.box(_point(*face, u, -0.012, 0.677 + row * 0.793), (0.026, 0.065, 0.773), a)
        for z in (1.074, 1.87, 2.665, 3.45, 4.21) if web else (4.215, 4.49, 5.058):
            # Shallow joints stop before the door bays.
            if not entries or z > 3.55:
                joints.box(_point(*face, 0, -0.026, z), (SIDE, 0.09, 0.032), a)
    face = (0, STAIR_Y - 2, 0)
    for j, (side, w) in enumerate(_sides(0, STAIR_Y, 4, 4, 0.8)):
        _wall(wall, side, w, 0.02, 4.31, 0.4, [_opening(0, 0.48, 0.609, 2.569)] if j == 0 else [])
    _course(trim, [(0, 4.28, 4.28), (0.34, 4.28, 4.28), (0.46, 4.13, 4.13)], 0, STAIR_Y)
    _course(
        trim,
        [
            (4.285, 4.14, 4.14),
            (4.417, 4.31, 4.31),
            (4.73, 4.44, 4.44),
            (4.829, 4.44, 4.44),
            (4.905, 4.09, 4.09),
            (PLINTH, 4.09, 4.09),
        ],
        0,
        STAIR_Y,
    )
    _window("stone", [placement((0, face[1], 1.589))], web)
    if not web:
        for i in range(10):
            for s in SIGNS:
                w = 1.74 if i < 6 else 1.99
                wall.box((s * (2 - w / 2), face[1] - 0.032, 0.658 + i * 0.378), (w - 0.014, 0.11, 0.359))
    for part in (wall, trim, joints, iron, recess, glass):
        part.finish()


def _shell(web):
    wall = Part("主体 · 八角红砖墙", BRICK)
    corner = Part("主体 · 砖壁柱", BRICK)
    skirt = Part("主体 · 叠涩腰线与顶檐", TRIM)
    sill = Part("主体 · 压顶与滴水", STONE)
    parapet = Part("主体 · 女儿墙", BRICK)
    rail = Part("主体 · 屋顶护栏", "ink")
    roof = Part("主体 · 平屋面", "granite")
    panes, blocks, crenels = [], [], []
    for i, face, centres in _front_faces():
        angle = face[2]
        for z0, z1, centre in (
            (PLINTH, 10.37, 7.563),
            (10.37, 15.38, 12.603),
            (15.38, 20.42, 17.63),
            (20.42, 25.45, 22.74),
            (25.45, 34.14, 28.74),
        ):
            windows = [_opening(x, WINDOW_W, centre - WINDOW_H / 2, centre + WINDOW_H / 2) for x in centres]
            _wall(wall, face, SIDE, z0, z1, 0.52, windows)
            for x in centres:
                panes.append(placement(_point(*face, x, 0, centre), angle))
        for s in SIGNS:
            # A return along each side of a corner makes a single folded pier.
            corner.box(_point(*face, s * 3.649, -0.028, 19.709), (0.956, 0.291, 28.75), angle)
            for z in (25.355, 33.935):
                skirt.box(_point(*face, s * 3.645, -0.146, z), (1.022, 0.357, 0.318), angle)
        for j in range(15):
            u = (j - 7) * 0.436
            if i == 0 and abs(u) < 2.15:
                continue
            blocks.append(placement(_point(*face, u, -0.103, 33.072), angle))
        for u in (-3.484, 0, 3.484):
            if i == 0 and u == 0:
                continue
            crenels.append(placement(_point(*face, u, 0, 35.4), angle))
        for z in (35.826, 36.221):
            rail.box(_point(*face, 0, 0.116, z), (8.19, 0.044, 0.048), angle)
        if not web:
            for j in range(7):
                rail.box(_point(*face, (j - 3) * 1.04, 0.117, 35.833), (0.036, 0.036, 0.804), angle)
            for j in (-1, 1):
                rail.box(_point(*face, j * 2.423, -0.109, 35.633), (0.283, 0.294, 0.191), angle)
    _window("pair", panes, web)
    tooth = Part("檐口 · 砖托", TRIM)
    if web:
        tooth.box((0, -0.045, 0.415), (0.186, 0.42, 0.738))
    else:
        _section(
            tooth,
            0,
            0,
            pi / 2,
            [
                (-0.173, 0),
                (0.18, 0),
                (0.18, 0.825),
                (-0.392, 0.825),
                (-0.392, 0.58),
                (-0.279, 0.58),
                (-0.279, 0.269),
                (-0.173, 0.269),
            ],
            -0.104,
            0.104,
        )
    tooth.instance(blocks)
    coping = Part("檐口 · 短垛", BRICK)
    coping.box((0, 0.04, 0.455), (1.208, 0.438, 0.944))
    coping.instance(crenels)
    lid = Part("檐口 · 金属压顶", "steel")
    lid.box((0, 0.04, 0.947), (1.258, 0.511, 0.076))
    lid.instance(crenels)

    def band(part, levels):
        _round(part, [(z, RADIUS + d) for z, d in levels], 8, angle=pi / 8)

    band(
        skirt,
        [
            (24.936, 0.036),
            (25.044, 0.202),
            (25.145, 0.202),
            (25.34, 0.416),
            (25.477, 0.416),
            (25.52, 0.258),
            (25.718, 0.258),
            (25.862, 0.393),
            (25.957, 0.393),
        ],
    )
    band(sill, [(25.955, 0.396), (26.035, 0.396)])
    band(
        skirt,
        [
            (33.808, 0.041),
            (33.924, 0.274),
            (34.105, 0.274),
            (34.241, 0.473),
            (34.374, 0.473),
            (34.412, 0.298),
            (34.721, 0.298),
            (34.909, 0.514),
            (35.03, 0.514),
        ],
    )
    band(roof, [(34.987, 0.186), (35.118, 0.186)])
    for _, face, _ in _front_faces():
        parapet.box(_point(*face, 0, 0.04, 35.324), (8.237, 0.426, 0.593), face[2])
    if not web:
        band(sill, [(35.016, 0.54), (35.077, 0.54)])
        for z in (25.21, 34.164, 34.624):
            band(skirt, [(z, 0.33), (z + 0.067, 0.33)])
    for p in (wall, corner, skirt, sill, roof, parapet, rail):
        p.finish()


def _porthole(brick, web):
    """A pierced circular light in the stair, with radial headers and a dark deep reveal."""
    frame = Part("楼梯间 · 圆窗券砖", TRIM)
    dark = Part("楼梯间 · 圆窗内衬", "plaqueInk")
    front = STAIR_Y - 2
    z = 18.45
    steps = 24 if web else 64
    for i in range(steps):
        a, b = (i * tau / steps, (i + 1) * tau / steps)

        def radial(r, t):
            return (r * cos(t), z + r * sin(t))

        def edge(t):
            r = 2 / max(abs(cos(t)), abs(sin(t)))
            return radial(r, t)

        # Keep baked occlusion next to the projecting ring, clear of the four wall corners.
        join = 0.92 if web else 0.62
        _section(brick, 0, front, 0, [radial(join, a), edge(a), edge(b), radial(join, b)], 0, 0.41)

        def mould(r1, r2, depth, back, part, offset=0):
            _section(
                part,
                0,
                front,
                0,
                [
                    radial(r1, a + offset),
                    radial(r2, a + offset),
                    radial(r2, b - offset),
                    radial(r1, b - offset),
                ],
                depth,
                back,
            )

        if web:
            mould(0.62, join, 0, 0.41, brick)
        mould(0.42, 0.721, -0.204, 0.336, frame, 0 if web else 0.004)
        if not web:
            mould(0.673, 0.762, -0.121, 0.114, brick, 0.004)
            mould(0.388, 0.514, -0.049, 0.13, brick)
    _disc(dark, (0, front, 0), 0, z, 0.577, 0.294, 0.369, steps)
    frame.finish()
    dark.finish()


def _stair(web):
    wall = Part("楼梯间 · 西南方塔", BRICK, smooth_angle=1 if web else None)
    cornice = Part("楼梯间 · 瞭望室挑檐", TRIM)
    cap = Part("楼梯间 · 压顶", "steel")
    drains = Part("楼梯间 · 雨水管", "shadow", smooth_angle=40)
    slits, watch = [], []
    for j, (face, w) in enumerate(_sides(0, STAIR_Y, 4, 4, 0.82)):
        if j == 0:
            for lo, hi, z in (
                (PLINTH, 10.34, 6.994),
                (10.34, 16.45, 12.76),
                (20.45, 26.72, 23.75),
                (26.72, 31.46, 29.29),
                (31.46, 35.683, 33.397),
            ):
                _wall(wall, face, w, lo, hi, 0.41, [_opening(0, 0.40, z - 0.69, z + 0.69)])
                if not web:
                    wall.box(_point(*face, -1.216, -0.031, z + 1.023), (1.427, 0.12, 0.059))
                slits.append(placement(_point(*face, 0, 0, z)))
        else:
            _wall(wall, face, w, PLINTH, 35.683, 0.41, [])
        _wall(wall, face, w, 35.683, 39.952, 0.41, [_opening(0, 0.93, 36.65, 38.18)])
        watch.append(placement(_point(*face, 0, 0, 37.415), face[2]))
        for i in range(9):
            cornice.box(_point(*face, (i - 4) * 0.443, -0.078, 39.421), (0.216, 0.31, 0.522), face[2])
        wall.box(_point(*face, 0, 0.116, 40.541), (2.46, 0.253, 0.695), face[2])
        cap.box(_point(*face, 0, 0.116, 40.904), (2.46, 0.308, 0.065), face[2])
        if not web:
            for i in range(9):
                cornice.box(_point(*face, (i - 4) * 0.443, -0.115, 39.607), (0.284, 0.388, 0.274), face[2])
    if not web:
        wall.box((-0.993, STAIR_Y - 2.029, 17.771), (1.788, 0.123, 0.065))
    _porthole(wall, web)
    _window("slit", slits, web)
    _window("watch", watch, web)
    _course(
        cornice,
        [
            (39.633, 4.09, 4.09),
            (39.732, 4.313, 4.313),
            (39.947, 4.313, 4.313),
            (40.09, 4.461, 4.461),
            (40.18, 4.461, 4.461),
        ],
        0,
        STAIR_Y,
    )
    cap.box((0, STAIR_Y, 40.197), (4.46, 4.46, 0.063))
    for s in SIGNS:
        for t in SIGNS:
            wall.box((s * 1.605, STAIR_Y + t * 1.605, 40.724), (0.842, 0.842, 1.101))
            cap.box((s * 1.605, STAIR_Y + t * 1.605, TOP - 0.036), (0.904, 0.904, 0.072))
        x, y = s * 2.441, -APOTHEM - 0.132
        drains.cylinder(x, y, 0.09, 34.204, 0.09, 8)
        if not web:
            for i in range(14):
                z = 0.864 + i * 2.489
                drains.cylinder(x, y, z, z + 0.083, 0.124, 12)
                drains.box((x, y + 0.178, z + 0.048), (0.148, 0.23, 0.073))
            drains.beam((x, y - 0.35, 0.198), (x, y, 0.46), 0.19)
            drains.beam((x, y, 34.123), (x, y - 0.308, 34.552), 0.229)
    for p in (wall, cornice, cap, drains):
        p.finish()


def build(web=False):
    _granite(web)
    _shell(web)
    _stair(web)
    if not web:
        _masonry()
