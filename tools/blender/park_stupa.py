"""胜像宝塔 · west approach. 9.36 m to the jewel, excluding the surrounding stone fence."""

from math import atan2, cos, sin, tau, pi

import bpy
import numpy as np
from gardens import Assembly, circular, loft, slab
from mesh import placement

REFERENCE = (9.36, -90, (-0.66, -0.735, 0))
DIRECTION = (0.365, -1, 0.205)
# Separate the pale stone from the paper when converting to the album's light wash.
BACKDROP = (0.034, 0.041, 0.052, 1)
SUN = (0.34, 0.56, -1)
EXPOSURE = -0.46
DETAILS = (("lotus", "十字折角与覆莲", (0, 0, 2.396), (0.45, -1, 0.095), 9.02),)


def corners(part, profile):
    # Three returning corners in each quadrant, with straight sections between the returns.
    rings = []
    for r, z, flare in profile:
        row = []
        for i in range(4):
            for j, (u, v) in enumerate(
                ((0.294, -1), (0.294, -0.733), (0.733, -0.733), (0.733, -0.294), (1, -0.294))
            ):
                # Fourfold symmetry. The step on one side ends where the next begins.
                a = i * pi / 2
                row.append(
                    (
                        r * (u * cos(a) - v * sin(a)),
                        r * (v * cos(a) + u * sin(a)),
                        z + (flare if j % 2 == 0 else 0),
                    )
                )
        rings.append(row)
    loft(part, rings)


def pedestal(site, web):
    stone = site.part("塔座 · 圆台", "enamelWhite")
    circular(stone, 0, 0, [(2.84, 0), (2.84, 0.14), (2.71, 0.23), (2.7, 0.28)], 32 if web else 64)
    for i, (radius, z) in enumerate(((2.348, 0.25), (1.975, 1.27), (1.676, 2.29))):
        rim = site.part(f"须弥座 · 第{i + 1}级", "enamelWhite")
        body = site.part(f"束腰 · 第{i + 1}级", "plaster")
        corners(rim, [(radius, z, 0), (radius, z + 0.178, 0), (radius - 0.162, z + 0.32, 0)])
        corners(body, [(radius - 0.166, z + 0.312, 0), (radius - 0.179, z + 0.711, 0)])
        corners(
            rim,
            [
                (radius - 0.18, z + 0.702, 0),
                (radius - 0.047, z + 0.786, 0),
                (radius - 0.009, z + 0.93, 0.123),
                (radius - 0.174, z + 1.037, 0),
            ],
        )
        if not web:
            belt = site.part(f"线脚 · 第{i + 1}级", "stone")
            for h in (0.343, 0.658):
                corners(
                    belt,
                    [
                        (radius - 0.174, z + h, 0),
                        (radius - 0.143, z + h + 0.031, 0),
                        (radius - 0.179, z + h + 0.076, 0),
                    ],
                )
            # Low relief, without inventing a legible historical inscription.
            for a in (j * pi / 2 for j in range(4)):
                for j in range(-3, 4):
                    x, y = j * 0.139, -radius + 0.161
                    ring = [(0.032, 0.361), (0.081, 0.486), (0.054, 0.562), (0.02, 0.623)]
                    circular(
                        rim,
                        x * cos(a) - y * sin(a),
                        x * sin(a) + y * cos(a),
                        [(w, z + h) for w, h in ring],
                        8,
                    )
    lotus = site.part("覆莲 · 瓣托", "enamelWhite")
    circular(lotus, 0, 0, [(1.61, 3.288), (1.593, 3.445), (1.439, 3.573), (1.261, 3.64)], 28 if web else 64)
    if not web:
        petal = site.part("覆莲 · 重瓣", "plaster")
        for j in range(32):
            a = j * tau / 32
            rows = []
            for r, z, w, thick in [
                (1.613, 3.328, 0.025, 0.021),
                (1.604, 3.412, 0.132, 0.067),
                (1.501, 3.55, 0.128, 0.059),
                (1.293, 3.636, 0.044, 0.02),
            ]:
                rows.append(
                    [
                        (
                            (r + thick * cos(t)) * cos(a) - w * sin(t) * sin(a),
                            (r + thick * cos(t)) * sin(a) + w * sin(t) * cos(a),
                            z,
                        )
                        for t in (i * tau / 10 for i in range(10))
                    ]
                )
            loft(petal, rows)


def crown(site, web):
    white = site.part("塔身 · 石砌覆钵", "enamelWhite")
    white.smooth_angle = 32
    circular(
        white,
        0,
        0,
        [
            (1.16, 3.618),
            (1.185, 3.771),
            (1.319, 4.367),
            (1.411, 4.882),
            (1.419, 5.075),
            (1.363, 5.237),
            (1.267, 5.373),
            (1.106, 5.479),
            (0.865, 5.538),
            (0.759, 5.56),
        ],
        28 if web else 96,
    )
    shoulder = site.part("塔肩 · 小须弥座", "enamelWhite")
    corners(
        shoulder,
        [
            (0.782, 5.514, 0),
            (0.78, 5.653, 0.058),
            (0.658, 5.694, 0),
            (0.648, 5.886, 0),
            (0.741, 5.938, 0),
            (0.743, 6.04, 0.107),
            (0.616, 6.093, 0),
        ],
    )
    circular(shoulder, 0, 0, [(0.611, 6.033), (0.644, 6.197), (0.661, 6.368), (0.786, 6.404)], 24)
    discs = site.part("塔刹 · 十三相轮", "enamelWhite")
    profile = [(0.758, 6.389)]
    for i in range(13):
        r = 0.851 - i * 0.0423
        z = 6.4 + i * 0.095
        profile.extend(((r, z + 0.019), (r - 0.039, z + 0.083), (r - 0.061, z + 0.094)))
    circular(discs, 0, 0, profile, 18 if web else 72)
    canopy = site.part("伞盖 · 莲台", "plaster")
    circular(
        canopy,
        0,
        0,
        [
            (0.302, 7.613),
            (0.296, 7.693),
            (0.342, 7.776),
            (0.661, 7.824),
            (0.676, 7.924),
            (0.566, 7.97),
            (0.338, 7.995),
            (0.182, 8.067),
        ],
        24 if web else 64,
    )
    band = site.part("刹顶 · 青铜", "steel")
    circular(band, 0, 0, [(0.67, 7.922), (0.633, 7.97), (0.58, 8.021), (0.321, 8.055), (0.167, 8.11)], 24)
    if not web:
        for j in range(8):
            a = pi * j / 4
            circular(band, 0.544 * cos(a), 0.544 * sin(a), [(0.066, 7.973), (0.058, 8.03), (0.013, 8.112)], 6)
    tip = site.part("塔顶 · 宝瓶与宝珠", "bridgeSteel")
    circular(
        tip,
        0,
        0,
        [
            (0.192, 8.044),
            (0.167, 8.138),
            (0.095, 8.225),
            (0.172, 8.327),
            (0.221, 8.501),
            (0.182, 8.621),
            (0.075, 8.719),
            (0.052, 8.787),
            (0.132, 8.882),
            (0.098, 8.98),
            (0.049, 9.026),
            (0.077, 9.149),
            (0.028, 9.224),
            (0.019, 9.36),
        ],
        12 if web else 42,
    )


def fence(web):
    # A second skin of stone balusters surrounds the twelve returns without touching them.
    unit = Assembly("胜像宝塔 / 石栏")
    post = unit.part("望柱", "granite")
    rail = unit.part("勾栏", "stone")
    d = 3.41
    half = d * 0.267949
    slab(post, -half, -d, 0.223, 0.23, 0, 1.022)
    circular(
        post, -half, -d, [(0.112, 1.01), (0.146, 1.08), (0.097, 1.17), (0.143, 1.239), (0.069, 1.305)], 8
    )
    slab(rail, 0, -d, 2 * half, 0.165, 0, 0.444)
    slab(rail, 0, -d, 2 * half, 0.136, 0.743, 0.839)
    slab(rail, 0, -d, 0.095, 0.123, 0.435, 0.781)
    if not web:
        slab(rail, 0, -d, half * 2, 0.199, 0.408, 0.479)
        for x in (-half / 2, half / 2):
            slab(post, x, -d - 0.087, half - 0.201, 0.031, 0.091, 0.352)
        circular(
            post, 0, -d, [(0.088, 0.476), (0.039, 0.551), (0.114, 0.637), (0.137, 0.705), (0.074, 0.747)], 10
        )
    for part in unit.parts.values():
        part.instance([placement((0, 0, 0), i * pi / 6) for i in range(12)])


def stone_surface(objects):
    """Weather streaks follow the circumference. Bake the pigment once for Cycles and glTF."""
    w, h = 1024, 640
    rng = np.random.default_rng(1343)
    y, x = np.indices((h, w), dtype=np.float32)

    def noise(cols, rows):
        s, t = x * (cols / w), y * (rows / h)
        i, j = s.astype(int), t.astype(int)
        value = rng.normal(0, 1, (rows + 1, cols))

        def row(k):
            return value[k, i] * (1 - (s - i)) + value[k, (i + 1) % cols] * (s - i)

        return row(j) * (1 - (t - j)) + row(j + 1) * (t - j)

    z = y / h * 6.0
    grain = noise(714, 399) * 0.022 + noise(132, 86) * 0.028 + rng.normal(0, 0.018, (h, w))
    streaks = np.maximum(0, noise(170, 6) + noise(350, 44) * 0.46)
    exposure = 0.66 + 0.94 * np.exp(-(((z - 5.34) / 0.21) ** 2))
    patina = 0.895 + grain + 0.023 * noise(48, 25) - exposure * (0.051 * streaks + 0.031 * noise(26, 8))
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(patina[:, :, None] * [1, 0.97, 0.915], 0, 1)
    tile = bpy.data.images.new("胜像宝塔 · 石灰岩", width=w, height=h, alpha=False)
    tile.pixels.foreach_set(rgba.ravel())
    tile.pack()
    white = None
    for ob in objects:
        if ob["ink_material"] != "enamelWhite":
            continue
        if white is None:
            white = ob.data.materials[0].copy()
            white.name = "胜像宝塔 · 风化白石"
            tree = white.node_tree
            tex = tree.nodes.new("ShaderNodeTexImage")
            tex.image = tile
            tree.links.new(tex.outputs["Color"], tree.nodes["Principled BSDF"].inputs["Base Color"])
        ob.data.materials[0] = white
        data = ob.data
        uv = data.uv_layers.new(name="Stone")
        for poly in data.polygons:
            points = [data.vertices[k].co for k in poly.vertices]
            us = [atan2(p.y, p.x) / tau + 0.5 for p in points]
            seam = max(us) - min(us) > 0.5
            for j, p, u in zip(poly.loop_indices, points, us):
                uv.data[j].uv = (u + int(seam and u < 0.5), p.z / 6)


def build(web=False):
    site = Assembly("胜像宝塔")
    pedestal(site, web)
    crown(site, web)
    fence(web)
    parts = site.finish()
    if not web:
        stone_surface(parts)
    return parts
