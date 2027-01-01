"""古琴台 · 高山流水厅、抱厦与伯牙台。

The photo mesh resolves the porch and both hips but loses the thin posts
and the rear. Restore a complete hall at a width inferred from the figures
in the doorway. The garden is condensed to the existing Moon Lake plot.
"""

from math import cos, sin, pi
from mesh import Part, placement
from gardens import Assembly, elevation_prism, slab, flight, perimeter, loft
from roofwork import gable_roof, xieshan, tablet, dougong

REFERENCE = (22.92, -90, (0, 9.43, 0.19))
DIRECTION = (0.377, -1, 0.583)
DETAIL_GROUPS = {"hall": ("高山流水", "抱厦", "明月清風"), "gate": ("山门", "古琴臺")}
DETAILS = (
    ("hall", "高山流水厅 · 抱厦与歇山", (0, 8.45, 4.476), (0.042, -1, 0.121), 25.392),
    ("gate", "古琴台 · 山门与石狮", (0, -17.02, 3.174), (-0.162, -1, 0.114), 13.58),
)
BACKDROP = (0.65, 0.603, 0.49, 1)
EXPOSURE = -0.09
FLOOR = 0.795


def round_light(wood, glass, x):
    # The recessed glazing and the timber reveal both run into the plaster
    # at y=7.523. Cut the five rails to the chords of the circular frame.
    n = 40
    circle = [(cos(i * 2 * pi / n), sin(i * 2 * pi / n)) for i in range(n)]
    elevation_prism(glass, [(x + 0.495 * u, 5.066 + 0.495 * v) for u, v in circle], 7.464, 7.541)
    profile = [(0.529, 7.408), (0.461, 7.408), (0.461, 7.542), (0.529, 7.542)]
    faces = []
    for k in range(4):
        a, b = k * n, (k + 1) % 4 * n
        for i in range(n):
            j = (i + 1) % n
            faces.append((a + i, a + j, b + j, b + i))
    wood.solid([(x + r * u, y, 5.066 + r * v) for r, y in profile for u, v in circle], faces)
    for j in range(-2, 3):
        dz = j * 0.181
        chord = 2 * (0.485 ** 2 - dz ** 2) ** 0.5
        wood.box((x, 7.453, 5.066 + dz), (chord, 0.038, 0.038))
    for j in (-1, 0, 1):
        dx = j * 0.213
        half = (0.485 ** 2 - dx ** 2) ** 0.5
        slab(wood, x + dx, 7.446, 0.037, 0.04, 5.066 - half, 5.066 + half)


def hall(site, web):
    label = "高山流水厅"
    foot = site.part(label + " · 台明", "stone")
    slab(foot, 0, 10.545, 19.83, 10.41, 0.04, FLOOR - 0.135)
    slab(foot, 0, 10.545, 20.09, 10.59, FLOOR - 0.135, FLOOR)
    slab(foot, 0, 4.57, 4.51, 1.48, 0.04, FLOOR)
    flight(foot, 0, 2.231, 4.37, 1.601, 0.088, FLOOR, 4)
    for sign in (-1, 1):
        foot.beam((sign * 2.223, 2.25, 0.203), (sign * 2.223, 3.838, 0.819), 0.241, 0.234)
    plaster = site.part(label + " · 粉墙", "enamelWhite")
    wood = site.part(label + " · 楠木", "ink")
    glass = site.part(label + " · 槛窗", "deepGlass")
    lattice = site.part(label + " · 花格", "timber")
    paint = site.part(label + " · 苏式彩画", "patina")
    gold = site.part(label + " · 描金", "bronze")
    # A recessed vestibule behind the four central leaves.
    slab(plaster, 0, 12.194, 16.8, 4.574, FLOOR, 6.754)
    slab(wood, 0, 9.884, 3.485, 0.173, FLOOR, 5.763)
    for s in (-1, 1):
        slab(plaster, s * 5.057, 8.763, 6.693, 2.48, FLOOR, 6.744)
        slab(wood, s * 3.115, 7.47, 2.862, 0.167, FLOOR, 5.947)
        for x, w in [(3.15, 2.428), (6.878, 1.033)]:
            xx = s * x
            slab(glass, xx, 7.359, w, 0.182, FLOOR + 0.579, 4.353)
            slab(lattice, xx, 7.227, w + 0.111, 0.164, FLOOR, FLOOR + 0.634)
            if not web:
                for i in range(7):
                    px = xx + (i / 6 - 0.5) * w
                    slab(lattice, px, 7.258, 0.052, 0.073, FLOOR + 0.541, 4.421)
                    if i < 6:
                        for j in range(4):
                            pz = FLOOR + 0.949 + j * 0.731
                            for step in (-1, 1):
                                lattice.beam((px, 7.24, pz), (px + w / 12, 7.24, pz + 0.31 * step), 0.032)
                                lattice.beam(
                                    (px + w / 12, 7.24, pz + 0.31 * step), (px + w / 6, 7.24, pz), 0.032
                                )
                for i in range(5):
                    lattice.box((xx, 7.25, FLOOR + 0.594 + i * 0.749), (w + 0.053, 0.098, 0.054))
        for j in range(3):
            slab(glass, 8.39 * s, 8.698 + 2.245 * j, 0.126, 1.484, 1.73, 4.514)
            slab(lattice, 8.41 * s, 8.698 + 2.245 * j, 0.147, 0.069, 1.73, 4.514)
        # Outer doors and lintel posts, including the pair in front of the sign.
        for px, py in (
            (9.155, 5.968),
            (5.46, 5.968),
            (1.813, 5.968),
            (1.813, 4.248),
            (9.155, 10.544),
            (9.155, 15.087),
            (5.46, 15.087),
            (1.813, 15.087),
        ):
            x = s * px
            r = 0.194 if py < 5 else 0.162
            foot.cylinder(x, py, FLOOR, FLOOR + 0.222, r * 1.445, 8)
            top = 7.833 if py < 5 else 6.196
            wood.cylinder(x, py, FLOOR + 0.18, top, r, 8 if web else 18)
            if not web:
                foot.lathe([(0.22, 0), (0.246, 0.055), (0.226, 0.104), (0.18, 0.149)], (x, py, FLOOR + 0.196))
                dougong(wood, x, py, top - 0.416, 0.735, False)
                for dz in (0.03, 0.126):
                    gold.cylinder(x, py, top - 0.583 + dz, top - 0.556 + dz, r * 1.037, 16)
    slab(wood, 0, 10.544, 18.625, 9.41, 6.166, 6.592)
    slab(wood, 0, 7.46, 9.46, 0.314, 4.32, 6.192)
    for x in (-3.1, 0, 3.1):
        slab(glass, x, 7.276, 2.852, 0.073, 4.61, 5.803)
        if not web:
            for i in range(-4, 5):
                slab(lattice, x + i * 0.314, 7.227, 0.044, 0.068, 4.604, 5.842)
            lattice.box((x, 7.216, 5.29), (2.875, 0.049, 0.051))
    for py in (5.938, 15.14):
        slab(paint, 0, py, 18.674, 0.321, 5.506, 6.02)
        slab(wood, 0, py, 18.713, 0.352, 5.432, 5.545)
        if not web:
            for i in range(-2, 3):
                dx = i * 3.652
                # Carry the gilt border all the way around the pointed ends.
                panel = [(dx + x, 5.759 + z) for x, z in (
                    (-1.533, 0), (-1.346, -0.185), (1.346, -0.185),
                    (1.533, 0), (1.346, 0.185), (-1.346, 0.185),
                )]
                elevation_prism(site.part(label + " · 梁心", "cobalt"), panel, py - 0.204, py - 0.14)
                for j in (-1, 1):
                    gold.box((dx, py - 0.217, 5.759 + 0.19 * j), (2.722, 0.056, 0.037))
                    for t in (-1, 1):
                        face = py - 0.217 + j * 0.001
                        gold.beam(
                            (dx + 1.351 * t, face, 5.76 + 0.19 * j),
                            (dx + 1.544 * t, face, 5.762),
                            0.043,
                        )
    xieshan(
        site,
        label,
        web,
        0,
        10.55,
        6.478,
        (22.92, 11.47),
        (14.987, 4.84),
        2.097,
        0.814,
        tile="patina",
        ridge="bronze",
        fascia="ink",
        soffit="stone",
    )
    if not web:
        # Light screens and a lantern in the recessed vestibule.
        slab(plaster, 0, 9.762, 2.967, 0.092, FLOOR + 0.367, 4.245)
        for x in (-1.09, -0.853, 0.853, 1.09):
            slab(wood, x, 9.677, 0.058, 0.082, FLOOR + 0.341, 4.259)
        wood.cylinder(0, 6.817, 4.22, 6.29, 0.03, 7)
        gold.lathe(
            [(0.139, 0), (0.226, 0.077), (0.226, 0.156), (0.263, 0.443), (0.192, 0.552), (0.09, 0.608)],
            (0, 6.817, 3.78),
            sides=8,
        )
        for z in (3.875, 4.223):
            wood.cylinder(0, 6.817, z, z + 0.05, 0.291, 8)
        for s in (-1, 1):
            round_light(wood, glass, s * 6.887)
    # The porch has its own higher eave and a transverse ridge.
    port = "抱厦"
    for s in (-1, 1):
        slab(wood, 1.81 * s, 5.594, 0.233, 2.874, 5.372, 7.77)
        slab(paint, 1.809 * s, 5.594, 0.291, 2.9, 6.117, 7.007)
    slab(paint, 0, 4.259, 4.15, 0.326, 5.443, 7.835)
    slab(wood, 0, 5.43, 4.324, 3.421, 7.564, 7.958)
    for z in (5.453, 5.91, 7.266, 7.534):
        gold.box((0, 4.055, z), (4.185, 0.136, 0.054))
    tablet(site, web, "高山流水", (0, 3.958, 6.59), 3.395, 1.197, face="vermilion", letters="plaqueGold")
    for s, verse in [(-1, "明月清風酒一船"), (1, "高山流水詩千首")]:
        if web:
            wood.box((s * 1.812, 4.066, 2.906), (0.344, 0.151, 2.481))
        else:
            tablet(site, False, verse, (s * 1.813, 3.994, 2.947), 0.39, 2.68, trim="ink", vertical=True)
            for i in range(4):
                px = s * (0.325 + i * 0.582)
                dougong(paint, px, 3.913, 7.386, 0.509, False)
                gold.box((px, 3.605, 7.607), (0.242, 0.276, 0.057))
    xieshan(
        site,
        port,
        web,
        0,
        5.2,
        7.879,
        (7.083, 4.249),
        (3.61, 1.382),
        1.082,
        0.852,
        tile="patina",
        ridge="bronze",
        fascia="ink",
        soffit="timber",
        thickness=0.137,
        pitch=0.212,
    )
    # Waist-high timber balustrades, broken at the central stair.
    for s in (-1, 1):
        for z in (1.04, 1.593):
            wood.box((s * 5.973, 5.42, z), (7.414, 0.09, 0.079))
            wood.box((s * 9.681, 10.513, z), (0.079, 10.254, 0.078))
        for i in range(7):
            wood.box((s * 9.681, 5.42 + i * 1.702, 1.206), (0.09, 0.09, 0.797))
        for i in range(6):
            wood.box((s * (2.266 + i * 1.482), 5.42, 1.206), (0.11, 0.11, 0.84))
        if not web:
            for i in range(15):
                x = s * (2.513 + i * 0.49)
                wood.box((x, 5.42, 1.321), (0.038, 0.061, 0.563))
                for j in (-1, 1):
                    wood.box((x + 0.144 * j, 5.42, 1.321 + 0.094 * j), (0.302, 0.055, 0.045))
                    wood.box((x + 0.291 * j, 5.42, 1.32 + 0.052 * j), (0.041, 0.055, 0.187))


def altar(site, web):
    # About twenty square metres. Three inset panels per face and a freestanding stele.
    marble = site.part("琴台 · 汉白玉方台", "plaster")
    y = -3.05
    slab(marble, 0, y, 4.5, 4.5, 0.04, 0.262)
    stone = site.part("琴台 · 石栏", "granite")
    slab(stone, 0, y, 4.39, 4.39, 0.262, 0.411)
    for j in range(4):
        a = j * pi / 2

        def pos(x, r, z):
            return (x * cos(a) + r * sin(a), y + x * sin(a) - r * cos(a), z)

        for i in range(3):
            x = -2.018 + i * 4.036 / 3
            stone.box(pos(x, 2.018, 0.994), (0.32, 0.32, 1.215), a)
            marble.box(pos(x, 2.018, 1.637), (0.376, 0.376, 0.172), a)
            mid = x + 4.036 / 6
            stone.box(pos(mid, 2.018, 0.872), (1.105, 0.164, 0.739), a)
            marble.box(pos(mid, 2.018, 1.279), (1.122, 0.251, 0.114), a)
            if not web:
                relief = site.part("琴台 · 浮雕边框", "stone")
                for sign in (-1, 1):
                    relief.box(pos(mid + 0.458 * sign, 2.1, 0.872), (0.052, 0.083, 0.669), a)
                    relief.box(pos(mid, 2.1, 0.872 + 0.296 * sign), (0.914, 0.083, 0.061), a)
                for k in range(3):
                    for sign in (-1, 1):
                        stone.beam(
                            pos(mid + (k - 1.5) * 0.254, 2.12, 0.803),
                            pos(mid + (k - 1) * 0.254, 2.12, 0.803 + sign * 0.133),
                            0.052,
                        )
                        stone.beam(
                            pos(mid + (k - 1) * 0.254, 2.12, 0.803 + sign * 0.133),
                            pos(mid + (k - 0.5) * 0.254, 2.12, 0.803),
                            0.052,
                        )
    slab(stone, 0, y, 1.417, 1.03, 0.411, 0.623)
    slab(stone, 0, y, 1.029, 0.783, 0.622, 2.998)
    slab(marble, 0, y, 1.203, 0.921, 2.972, 3.17)
    tablet(site, web, "琴臺", (0, y - 0.397, 1.829), 0.763, 2.126, vertical=True, trim="granite")


def gallery(site, web):
    posts = Part("碑廊 · 檐柱", "ink")
    posts.cylinder(0, 0, 0, 2.401, 0.118, 6)
    legs = []
    stone = site.part("碑廊 · 碑座", "stone")
    monuments = site.part("碑廊 · 碑石", "shadow")
    for s in [-1, 1]:
        x = s * 12.782
        slab(stone, x, -1.14, 2.43, 14.08, 0.04, 0.238)
        for j in range(7):
            y = -7.91 + j * 2.24
            for side in (-1, 1):
                legs.append(placement((x + side * 0.932, y, 0.231)))
            if j < 6:
                slab(monuments, x + s * 0.71, y + 1.12, 0.16, 1.362, 0.371, 2.173)
                slab(stone, x + s * 0.71, y + 1.12, 0.461, 1.522, 0.237, 0.495)
        for sign in (-1, 1):
            slab(site.part("碑廊 · 横梁", "timber"), x + sign * 0.93, -1.19, 0.205, 13.816, 2.352, 2.705)
        # Ridge and tiles run across the path. Rotate the whole prototype about the centre.
        wing = Assembly("碑廊")
        gable_roof(
            wing,
            "游廊",
            web,
            0,
            0,
            2.48,
            14.403,
            3.413,
            0.913,
            tile="glaze",
            ridge="shadow",
            thickness=0.163,
            turn=0,
        )
        for part in wing.parts.values():
            part.instance([placement((x, -1.19, 0), pi / 2)])
    posts.instance(legs)


def doorway(site, web):
    y = -17.149
    stone = site.part("山门 · 青石门楼", "granite")
    white = site.part("山门 · 白墙", "plaster")
    eave = site.part("山门 · 檐口", "shadow")
    wood = site.part("山门 · 漏窗", "ink")
    # Street connection uses the old sill centre at -18.30.
    slab(stone, 0, -17.726, 10.854, 1.569, 0.032, 0.17)
    slab(stone, 0, -17.122, 10.713, 1.942, 0.168, 0.315)
    slab(stone, 0, y, 3.895, 1.773, 3.173, 5.741)
    slab(stone, 0, y, 2.062, 1.932, 3.138, 3.331)
    for s in (-1, 1):
        x = 3.599 * s
        slab(stone, 1.364 * s, y, 1.169, 1.773, 0.239, 3.176)
        slab(site.part("山门 · 门套", "stone"), s * 0.871, y, 0.193, 1.937, 0.298, 3.248)
        slab(white, x, y, 3.318, 1.462, 0.223, 4.237)
        slab(stone, x, y, 3.33, 1.49, 0.301, 0.578)
        for face in (-1, 1):
            wood.box((x, y + face * 0.742, 2.306), (1.575, 0.085, 1.308))
            if not web:
                grid = site.part("山门 · 窗棂", "deck")
                for i in range(-3, 4):
                    for j in range(-2, 3):
                        for k in (-1, 1):
                            grid.beam(
                                (x + i * 0.2 - 0.073, y + face * 0.797, 2.306 + j * 0.22 - 0.092 * k),
                                (x + i * 0.2 + 0.073, y + face * 0.797, 2.306 + j * 0.22 + 0.092 * k),
                                0.029,
                            )
                for k in (-1, 1):
                    stone.box((x + 0.811 * k, y + face * 0.782, 2.305), (0.091, 0.138, 1.487))
                    stone.box((x, y + face * 0.782, 2.306 + 0.683 * k), (1.648, 0.138, 0.114))
        for x0, level in [(s * 5.241, 4.239), (s * 1.862, 5.711)]:
            for i in range(-3, 3):

                def at(t):
                    return (
                        x0,
                        y + t,
                        level + 0.879 - 0.574 * abs(t) + 0.412 * max(0, abs(t) - 0.638) ** 2 * 3.12,
                    )

                white.beam(at(i * 0.425), at((i + 1) * 0.425), 0.221, 0.31)
                eave.beam(
                    tuple(a + b for a, b in zip(at(i * 0.425), (0, 0, 0.177))),
                    tuple(a + b for a, b in zip(at((i + 1) * 0.425), (0, 0, 0.177))),
                    0.265,
                    0.093,
                )
        gable_roof(site, "山门配房", web, x, y, 4.237, 3.358, 2.419, 0.704, turn=0, tile="glaze", ridge="ink")
        # Stone lions flank the approach.
        x = s * 4.667
        py = -18.591
        slab(stone, x, py, 1.021, 1.092, 0.03, 0.404)
        slab(white, x, py, 0.872, 0.901, 0.403, 0.591)
        white.lathe([(0.362, 0.573), (0.401, 0.836), (0.28, 1.16), (0.316, 1.335)], (x, py, 0), sides=8)
        white.lathe(
            [(0.206, 1.23), (0.382, 1.422), (0.325, 1.724), (0.172, 1.831)], (x, py - 0.186, 0), sides=8
        )
        white.box((x, py - 0.478, 1.464), (0.375, 0.22, 0.208))
        for side in (-1, 1):
            white.beam((x + side * 0.201, py - 0.153, 1.234), (x + side * 0.238, py - 0.385, 0.61), 0.191)
            if not web:
                white.cylinder(x + side * 0.206, py - 0.124, 1.661, 1.837, 0.105, 8)
                stone.cylinder(x + side * 0.138, py - 0.503, 1.579, 1.635, 0.047, 8)
                white.box((x + side * 0.221, py - 0.373, 0.669), (0.229, 0.317, 0.171))
                white.beam(
                    (x + side * 0.098, py - 0.474, 1.642), (x + side * 0.242, py - 0.401, 1.696), 0.105
                )
                for j in range(3):
                    for k in range(5):
                        a = side * (k + 0.3) * pi / 5
                        white.lathe(
                            [(0.054, -0.077), (0.079, 0), (0.051, 0.078)],
                            (x + 0.336 * sin(a), py - 0.113 - 0.243 * cos(a), 1.549 + 0.109 * j),
                            sides=7,
                        )
        if not web:
            stone.box((x, py - 0.603, 1.496), (0.139, 0.08, 0.069))
            stone.box((x, py - 0.56, 1.375), (0.283, 0.105, 0.022))
    for z in (5.225, 5.571, 5.774):
        slab(eave, 0, y, 3.852, 2.046, z - 0.13, z)
    gable_roof(site, "山门", web, 0, y, 5.692, 3.854, 2.422, 0.742, tile="glaze", ridge="ink", turn=0)
    tablet(site, web, "古琴臺", (0, y - 0.986, 4.253), 2.313, 0.894)


def courtyard(web):
    """Clipped foliage and limestone grouped within the two beds."""
    plant = Assembly("院落")
    stems = plant.part("主干", "shadow")
    stems.beam((0, 0, 0), (0.18, 0.08, 1.716), 0.173)
    pose = []
    for i, (x, y, z, r) in enumerate(
        [
            (0.22, 0.028, 2.927, 1.33),
            (-0.752, -0.362, 2.36, 1.005),
            (0.91, 0.294, 2.091, 0.864),
            (-0.6, 0.417, 1.68, 0.708),
        ]
    ):
        stems.beam((0.147, 0.063, 1.042), (x, y, z + 0.016), 0.091)
        leaf = plant.part("枝叶", "pineNeedles" if i % 2 == 0 else "glaze")
        n = 6 if web else 15
        levels = (
            [(-0.54, 0.43), (-0.084, 1), (0.461, 0.646), (0.727, 0.142)]
            if web
            else [
                (-0.592, 0.304),
                (-0.401, 0.805),
                (-0.252, 0.77),
                (-0.082, 0.99),
                (0.193, 0.793),
                (0.303, 0.86),
                (0.489, 0.653),
                (0.708, 0.256),
                (0.788, 0.107),
            ]
        )
        rows = []
        for j, (dz, rad) in enumerate(levels):
            row = []
            # Keep neighbouring leaf lobes aligned on the closely spaced
            # detailed rings. Taper vertical variation and close on flat caps.
            phase = j * (2.351 if web else 0.65)
            ripple = 0.086 if web else 0.07 * r * rad
            if not web and j in (0, len(levels) - 1):
                ripple = 0
            for k in range(n):
                a = k * 2 * pi / n + j * 0.159
                size = rad * r * (1 + 0.139 * sin(3.471 * k + phase + 19 * i))
                row.append(
                    (x + size * cos(a), y + size * 0.827 * sin(a), z + r * dz + ripple * cos(k * 5.62 + j))
                )
            rows.append(row)
        loft(leaf, rows)
    for k, (x, y, h) in enumerate(
        [(-7.782, -1.052, 1.229), (7.521, -3.814, 1.017), (7.469, -0.582, 0.512), (-7.342, -4.106, 0.451)]
    ):
        pose.append(placement((x, y, 0.179), k * 2.391, (h, h, h)))
    for p in plant.parts.values():
        p.instance(pose)


def build(web=False):
    site = Assembly("古琴台")
    platform = site.part("院落 · 地坪", "enamelWhite")
    slab(platform, -0.15, 1.2, 29.8, 37.5, -3.2, 0.04)
    perimeter(
        site,
        "月湖山墙",
        [
            (-14.56, 1.1, 0.51, 36.7),
            (14.56, 1.1, 0.51, 36.7),
            (0, 19.16, 29.2, 0.46),
            (-9.81, -17.25, 9.171, 0.5),
            (9.81, -17.25, 9.171, 0.5),
        ],
        1.94,
        "plaster",
    )
    paving = site.part("院落 · 汀步", "stone")
    for j in range(5):
        slab(paving, 0, -15.389 + 1.821 * j, 3.6, 1.764, 0.04, 0.105)
    for j in (-1, 1):
        slab(paving, 0, -6.699 if j < 0 else 0.827, 8.357, 1.523, 0.04, 0.109)
        slab(paving, 3.347 * j, -2.933, 1.714, 5.982, 0.04, 0.108)
        for x in (5.352, 10.064):
            slab(paving, j * x, -2.39, 0.185, 6.613, 0.04, 0.27)
        for y in (-5.65, 0.88):
            slab(paving, j * 7.708, y, 4.67, 0.165, 0.04, 0.27)
        slab(site.part("院落 · 植床", "glaze"), 7.708 * j, -2.39, 4.663, 6.377, 0.04, 0.211)
    slab(paving, 0, 1.904, 4.13, 0.829, 0.04, 0.109)
    courtyard(web)
    hall(site, web)
    altar(site, web)
    gallery(site, web)
    doorway(site, web)
    slab(site.part("印心石屋 · 照壁", "plaster"), -8.16, -12.88, 4.76, 0.54, 0.04, 2.54)
    slab(site.part("印心石屋 · 压顶", "stone"), -8.16, -12.88, 4.916, 0.626, 2.48, 2.595)
    gable_roof(
        site, "印心石屋", web, -8.16, -12.88, 2.522, 5.245, 1.172, 0.421, tile="ink", ridge="shadow", turn=0
    )
    tablet(site, web, "印心石屋", (-8.16, -13.224, 1.65), 3.64, 0.928, trim="stone", face="granite")
    objects = site.finish()
    for obj in objects:
        if "地坪" in obj.name:
            obj["terrain_skirt"] = True
    return objects
