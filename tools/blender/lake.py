"""听涛行吟阁 · square, three successive tiers with the entrance at -Y.

The raw multi-view reconstruction has widths near 72% of the total height,
and only a fragment of the upper roof. Complete all four hips from the snow
photograph. Heights are measured from the approach, not the bed of East Lake.
"""

from math import cos, pi, sin

from gardens import Assembly, circular, flight, loft, plaque, rails, slab, walk_deck
from mesh import placement
from roofwork import swept, tablet

REFERENCE = (22.5, -180, (0, 0, 0.98))
DIRECTION = (0.48, -1, 0.395)
DETAILS = (
    ("crown", "行吟阁 · 攒尖与竖匾", (0, -1, 17.46), (0.08, -1, -0.095), 20.9),
    ("statue", "屈原像与穿堂", (0, -10.4, 5.19), (-0.35, -1, 0.147), 18.1),
)


def facade(level, bottom, top, width, web):
    """One three-bay screen. The lower centre leaves room for the open doorway."""
    unit = Assembly(f"行吟阁 / {level + 1}层")
    face = -width / 2
    post = unit.part("石柱与额枋", "plaster")
    carving = unit.part("雀替与梁头", "bronze")
    glazing = unit.part("玻璃", "deepGlass")
    frame = unit.part("花格窗", "glaze")
    lintel = top - (1.54 if not level else 1.25)
    sill = bottom + (0 if not level else 0.48)
    a = width * (0.338 if level == 0 else 0.457)
    b = a * (0.39 if not level else 0.404)
    slab(carving, 0, face + 0.05, 2 * a + 0.27, 0.41, lintel, top - 0.45)
    slab(post, 0, face + 0.04, width - 0.16, 0.44, top - 0.51, top - 0.14)
    for x in (-a, -b, b, a):
        slab(post, x, face + 0.02, 0.45 if not level else 0.364, 0.47, bottom, top - 0.4)
        slab(post, x, face, 0.58, 0.66, top - 0.82, top - 0.36)
        if not web:
            slab(carving, x, face - 0.20, 0.36, 0.9, top - 0.53, top - 0.29)
            slab(post, x, face, 0.53, 0.54, bottom, bottom + 0.22)
            slab(post, x, face, 0.49, 0.52, top - 1.1, top - 0.96)
    for i, (start, end) in enumerate(((-a, -b), (-b, b), (b, a))):
        c = (start + end) / 2
        w = end - start - 0.16
        if i != 1 or level:
            slab(glazing, c, face + 0.104, w, 0.12, sill, lintel + 0.06)
            if level:
                slab(post, c, face + 0.07, w, 0.25, bottom - 0.16, sill)
            else:
                slab(frame, c, face - 0.02, w, 0.12, sill, sill + 0.43)
            count = 2 if web else 7
            for j in range(1, count + 1):
                slab(
                    frame,
                    c + w * (j / (count + 1) - 0.5),
                    face + 0.005,
                    0.084 if web else 0.044,
                    0.12,
                    sill,
                    lintel,
                )
            for t in (0.76,) if web else (0.18, 0.62, 0.77, 0.92):
                h = sill + (lintel - sill) * t
                slab(frame, c, face - 0.01, w, 0.075, h - 0.032, h + 0.032)
        if not web:
            for sign in (-1, 1):
                px = c + sign * (w / 2 - 0.12)
                carving.beam(
                    (px, face - 0.105, lintel - 0.39), (px - sign * 0.68, face - 0.105, lintel), 0.124, 0.22
                )
                for edge in (-1, 1):
                    k = px - sign * 0.37
                    h = lintel + 0.5
                    carving.beam((k, face - 0.19, h + 0.29 * edge), (k + sign * 0.3, face - 0.19, h), 0.052)
            slab(post, c, face - 0.17, w, 0.108, lintel + 0.74, lintel + 0.84)
    if not level:
        # Solid sandstone corners between the two open elevations.
        slab(
            post,
            (a + width / 2) / 2,
            face + (width / 2 - a) / 2,
            width / 2 - a,
            width / 2 - a,
            bottom,
            top - 0.28,
        )
        if not web:
            for j in range(1, 10):
                h = bottom + j * (top - bottom) / 10
                slab(
                    unit.part("麻石横缝", "stone"),
                    (a + width / 2) / 2,
                    face - 0.009,
                    width / 2 - a,
                    0.03,
                    h - 0.015,
                    h + 0.015,
                )
            slab(carving, 0, face - 0.01, b * 2, 0.22, lintel - 0.54, lintel - 0.48)
            for j in range(-4, 5):
                slab(frame, j * 0.38, face, 0.046, 0.11, lintel - 0.5, lintel)
            for sign in (-1, 1):
                slab(frame, sign * (b - 0.435), face, 0.53, 0.14, bottom, lintel - 0.46)
    else:
        slab(post, width / 2 - 0.09, face + 0.09, width - 2 * a, 0.32, bottom, top - 0.4)
        slab(post, 0, face - 0.106, width, 0.42, bottom + 0.04, bottom + 0.216)
        if not web:
            for j in range(-12, 13):
                dx = j * width / 26
                for sign in (-1, 1):
                    frame.beam(
                        (dx, face - 0.20, bottom + 0.287),
                        (dx + sign * width / 52, face - 0.20, bottom + 0.042),
                        0.046,
                    )
    copies = [placement((0, 0, 0), side * pi / 2) for side in range(4)]
    for part in unit.parts.values():
        part.instance(copies)


def pavilion(site, web):
    # A 1.94 m floor datum, .98 m approach. Two apron roofs terminate at the next tier.
    tiers = (
        (1.94, 7.56, 12.0, 16.4, 9.56, 1.49, 0.81),
        (9.00, 12.79, 9.78, 14.3, 7.12, 1.43, 1.02),
        (14.19, 17.98, 7.28, 11.9, 0.21, 3.76, 1.14),
    )
    for i, (floor, eave, size, span, neck, rise, sweep) in enumerate(tiers):
        if i:
            slab(
                site.part(f"{i + 1}层 · 挑台", "stone"),
                0,
                0,
                size + 0.48,
                size + 0.48,
                floor - 0.27,
                floor + 0.03,
            )
        facade(i, floor, eave, size, web)
        cap = site.part(f"{i + 1}层 · 承檐枋与天花", "bronze")
        slab(cap, 0, 0, size + 0.22, size + 0.22, eave - 0.24, eave - 0.09)
        swept(
            site,
            f"{i + 1}层绿瓦",
            web,
            0,
            0,
            eave,
            (span, span),
            (neck, neck),
            rise,
            sweep,
            thickness=0.21,
            ridge="patina",
            pitch=0.247,
            wall_plate=(cap, (span - size) / (span - neck), eave - 0.14),
        )
    # Two dark wooden couplet boards frame the entrance.
    for sign, inscription in [(1, "集芙蓉以為裳又樹蕙之百畝"), (-1, "帥雲霓而來御將往觀乎四荒")]:
        if web:
            slab(site.part("门联 · 黑漆", "ink"), sign * 1.58, -6.28, 0.4, 0.13, 2.41, 6.43)
        else:
            tablet(site, web, inscription, (sign * 1.58, -6.36, 4.42), 0.41, 4.02, vertical=True, trim="ink")
    # Hang the vertical plaque from the solid top-storey lintel, clear of
    # the glazed bay below it. Both cleats lap into the rear of the frame.
    cleats = site.part("行吟閣 · 挂枋", "bronze")
    for z in (16.893, 17.321):
        slab(cleats, 0, -3.871, 0.912, 0.244, z - 0.083, z + 0.083)
    tablet(
        site,
        web,
        "行吟閣",
        (0, -4.11, 16.53),
        1.08,
        1.96,
        vertical=True,
        face="vermilion",
        trim="patina",
        letters="plaqueGold",
    )
    if not web:
        border = site.part("行吟閣 · 回纹镶边", "enamelWhite")
        for sgn in (-1, 1):
            for k in range(9):
                a = sgn * (0.43 + 0.044 * (k % 2))
                b = sgn * (0.43 + 0.044 * ((k + 1) % 2))
                border.beam((a, -4.176, 15.66 + k * 0.195), (b, -4.176, 15.855 + k * 0.195), 0.032)
            slab(border, 0, -4.176, 0.89, 0.025, 16.53 + 0.89 * sgn - 0.019, 16.53 + 0.89 * sgn + 0.019)
            slab(border, 0.375 * sgn, -4.176, 0.041, 0.025, 15.65, 17.4)
        for x in (-2.6, 2.6):
            for y in (-2.6, 2.6):
                site.part("穿堂 · 内柱", "vermilion").cylinder(x, y, 1.94, 8.89, 0.256, 12)
    knob = site.part("宝顶 · 铜瓶", "patina")
    circular(
        knob,
        0,
        0,
        [
            (0.36, 21.61),
            (0.38, 21.8),
            (0.196, 21.92),
            (0.19, 22.04),
            (0.37, 22.21),
            (0.42, 22.46),
            (0.34, 22.72),
            (0.09, 22.9),
        ],
        12,
        angle=pi / 12,
    )
    knob.cylinder(0, 0, 22.82, 23.48, 0.038, 6)
    if not web:
        circular(knob, 0, 0, [(0.04, 23.15), (0.089, 23.21), (0.025, 23.27)], 10)


def monument(site, web):
    """3.20 m pedestal and 3.60 m robed figure. Incised waves on the circular relief."""
    x, y, z = 0, -13.95, 4.18
    plinth = site.part("屈原像 · 方座", "stone")
    slab(plinth, x, y, 2.28, 1.90, 0.98, 3.94)
    slab(plinth, x, y, 1.92, 1.59, 3.94, 4.032)
    slab(plinth, x, y, 1.50, 1.29, 4.032, z)
    carving = site.part("屈原像 · 玉璧", "plaster")
    n = 16 if web else 44
    angle = [i * 2 * pi / n for i in range(n)]
    loft(carving, [[(0.5 * cos(t), y + dy, 3.08 + 0.5 * sin(t)) for t in angle] for dy in (-0.946, -1.018)])
    if not web:
        for j in range(-4, 5):
            for k in range(-5, 5):
                if (abs(k + 0.5) + 0.5) ** 2 + j**2 > 22:
                    continue
                carving.beam(
                    (k * 0.092, y - 1.019, 3.08 + 0.092 * j + 0.03 * (k % 2)),
                    ((k + 1) * 0.092, y - 1.019, 3.08 + 0.092 * j + 0.03 * ((k + 1) % 2)),
                    0.023,
                )
        carving.beam((0.009, y - 1, 2.6), (-0.042, y - 1, 2.14), 0.051)
    robe = site.part("屈原像 · 衣褶", "stone")
    steps = 12 if web else 48

    def cloth(layers):
        rings = []
        for cx, cy, h, rx, ry, fold in layers:
            ring = []
            for i in range(steps):
                t = i * 2 * pi / steps
                r = 1 + fold * cos(8 * t - h * 1.32)
                ring.append(
                    (cx + rx * cos(t) * r, y + cy + ry * sin(t) * r, z + h + 0.12 * fold * sin(t * 5))
                )
            rings.append(ring)
        loft(robe, rings)

    cloth(
        [
            (-0.02, 0, 0, 0.53, 0.37, 0),
            (-0.06, 0, 0.34, 0.58, 0.39, 0.085),
            (0.01, 0, 0.84, 0.68, 0.45, 0.09),
            (0.03, 0, 1.81, 0.54, 0.34, 0.04),
            (0.056, 0.01, 2.1, 0.41, 0.31, 0.035),
            (0.045, 0, 2.78, 0.484, 0.308, 0.031),
            (0.064, 0, 2.98, 0.448, 0.26, 0.02),
            (0.071, 0, 3.04, 0.18, 0.135, 0),
        ]
    )
    for sign in (-1, 1):
        cloth(
            [
                (0.494 * sign, -0.08, 1.47, 0.115, 0.277, 0.04),
                (0.457 * sign, -0.23, 1.77, 0.24, 0.385, 0.08),
                (0.405 * sign, -0.321, 2.19, 0.24, 0.39, 0.04),
                (0.484 * sign, -0.032, 2.36, 0.14, 0.249, 0.03),
                (0.407 * sign, 0, 2.87, 0.11, 0.196, 0.01),
                (0.376 * sign, 0, 2.94, 0.063, 0.14, 0.01),
            ]
        )
        robe.beam((0.4 * sign, -0.44 + y, z + 2.25), (0.05 * sign, y - 0.54, z + 2.13), 0.232, 0.176)
        if not web:
            for j in range(4):
                robe.beam(
                    (0.18 * sign + 0.05, y - 0.295, z + 2.003),
                    ((0.67 - 0.102 * j) * sign, y - 0.149 - 0.125 * j, z + 1.19 - 0.18 * j),
                    0.048,
                    0.08,
                )
            robe.beam(
                (0.208 * sign + 0.058, y - 0.184, z + 3.005), (-0.168 * sign, y - 0.363, z + 2.438), 0.056
            )
    cloth(
        [
            (0.069, 0.006, 2.98, 0.124, 0.109, 0),
            (0.059, -0.032, 3.14, 0.141, 0.15, 0),
            (0.071, -0.041, 3.24, 0.177, 0.189, 0),
            (0.09, -0.024, 3.42, 0.197, 0.204, 0),
            (0.085, 0.006, 3.54, 0.146, 0.154, 0),
            (0.08, 0.008, 3.60, 0.051, 0.067, 0),
        ]
    )
    robe.beam((0.038, y - 0.221, z + 3.391), (-0.004, y - 0.271, z + 3.298), 0.055, 0.067)
    robe.beam((0.04, y - 0.178, z + 3.177), (-0.067, y - 0.264, z + 2.93), 0.099, 0.131)
    if not web:
        for sign in (-1, 1):
            robe.beam(
                (0.046, y - 0.229, z + 3.375), (0.04 + 0.108 * sign, y - 0.202, z + 3.393), 0.026, 0.021
            )
            robe.beam((0.017, y - 0.265, z + 3.28), (0.021 + 0.082 * sign, y - 0.204, z + 3.217), 0.028)
        for j in range(3):
            robe.beam(
                (-0.138, y - 0.63, z + 2.154 - 0.032 * j), (0.063, y - 0.625, z + 2.173 - 0.032 * j), 0.047
            )


def island_garden(web):
    # Columnar conifers occupy the margins visible on both sides of the gate.
    tree = Assembly("湖心岛 / 桧柏")
    wood = tree.part("树干", "shadow")
    wood.cylinder(0, 0, -0.06, 4.28, 0.124, 6)
    n = 6 if web else 13
    for i, (dx, dy, h, r) in enumerate(
        ((0, 0, 6.72, 1.21), (0.85, 0.37, 5.02, 0.82), (-0.73, -0.14, 4.35, 0.79))
    ):
        if i:
            wood.beam((0, 0, 0.74), (dx, dy, 2.67), 0.127)
        levels = (
            [(0.0, 0.54), (0.32, 1), (0.69, 0.59), (1, 0.045)]
            if web
            else [
                (0, 0.609),
                (0.098, 0.87),
                (0.19, 0.76),
                (0.26, 1),
                (0.398, 0.72),
                (0.441, 0.84),
                (0.57, 0.619),
                (0.62, 0.706),
                (0.81, 0.412),
                (0.882, 0.302),
                (1, 0.034),
            ]
        )
        rings = []
        for level, (t, radius) in enumerate(levels):
            ring = []
            for j in range(n):
                a = 2 * pi * j / n + 0.16 * level
                rr = radius * r * (1 + 0.137 * sin(j * 13.1 + level * 31.73 + i * 6))
                ring.append(
                    (
                        dx * (0.74 + t * 0.43) + rr * cos(a),
                        dy + rr * sin(a),
                        1.08 + t * (h - 1.08) + 0.117 * sin(6.2 * level + 2 * j),
                    )
                )
            rings.append(ring)
        loft(tree.part("常绿枝叶", "pineNeedles" if i != 2 else "glaze"), rings)
    instances = [
        placement((x, y, 0.91), k * 2.19, (scale, scale, scale))
        for k, (x, y, scale) in enumerate(
            [
                (-11.7, -8.99, 1.05),
                (-14.17, -6.8, 0.72),
                (-13.21, 5.54, 1.32),
                (-4.09, 13.21, 0.81),
                (6.09, 12.39, 1.27),
                (12.11, 7.11, 1.05),
                (13.27, 4.3, 0.74),
                (9.11, -13.42, 0.68),
            ]
        )
    ]
    for part in tree.parts.values():
        part.instance(instances)


def build(web=False):
    """Xingyin Pavilion and walks, centred at 114.37112 E, 30.56733 N."""
    site = Assembly("东湖听涛 · 行吟阁")
    base = site.part("湖心岛 · ashlar waterfront retaining edge", "stone")
    profile = [
        (-15.8, -18.2),
        (-9.8, -21.5),
        (2.9, -21.95),
        (11.15, -18.36),
        (15.1, -11.74),
        (17.22, -3.41),
        (16.8, 7.64),
        (11.87, 14.39),
        (3.11, 17.45),
        (-6.23, 16.64),
        (-14.8, 12.6),
        (-19.14, 4.33),
        (-19.2, -4.1),
        (-18.44, -13.68),
    ]
    loft(
        base,
        [
            [(x * radius, y * radius, z) for x, y in profile]
            for radius, z in ((0.89, -2.5), (1.0, 0.54), (1.03, 0.82))
        ],
    )
    top = site.part("湖心岛 · grass terrace and waterside walks", "glaze")
    top.prism([(x * 0.955, y * 0.955) for x, y in profile], 0.75, 0.91)
    path = site.part("湖心岛 · paved shrine approach", "plaster")
    for y in (-18.65, -15.5, -12.35, -9.2, -6.05):
        slab(path, 0, y, 6.32, 3.12, 0.91, 0.98)
    base = site.part("行吟阁 · 台阶和台明", "stone")
    slab(base, 0, 0.09, 15.17, 13.96, 0.91, 1.84)
    slab(base, 0, 0.09, 15.43, 14.19, 1.71, 1.94)
    flight(base, 0, -9.05, 4.75, 2.11, 0.92, 1.94, 6)
    barrier = site.part("行吟阁 · white stone terrace balusters", "plaster")
    for side in (-1, 1):
        rails(
            barrier,
            [
                (side * 2.43, -6.77, 1.94),
                (side * 7.38, -6.77, 1.94),
                (side * 7.38, 6.93, 1.94),
                (side * 2.06, 6.93, 1.94),
            ],
            height=0.79,
            pitch=1.6,
            width=0.21,
        )

    # Extend the walkway to the rear bridge and leave a clear passage around the statue.
    slab(path, 0, 9.63, 4.1, 4.96, 0.91, 0.95)
    for j in range(6):
        slab(base, 0, 7.29 + j * 0.29, 3.94, 0.29, 0.91, 1.79 - 0.156 * j)
    path.beam((0.38, 10.62, 0.922), (-7.34, 13.61, 0.922), 3.04, 0.053)
    path.beam((2.81, -10.56, 0.925), (12.24, -10.56, 0.925), 2.15, 0.051)
    bed = site.part("花坛 · 边石", "stone")
    leaves = site.part("花坛 · 冬青", "pineNeedles")
    for sign in (-1, 1):
        for x, y, w, d in ((4.3, -14.75, 2.19, 5.86), (10.29, -0.41, 1.95, 11.63), (5.87, 8.99, 4.53, 1.29)):
            slab(bed, sign * x, y, w, d, 0.88, 1.13)
            slab(leaves, sign * x, y, w - 0.16, d - 0.16, 1.115, 1.57)
        slab(bed, sign * 1.31, -13.91, 0.38, 2.81, 0.973, 1.10)
        slab(leaves, sign * 1.31, -13.91, 0.34, 2.69, 1.1, 1.37)

    island_garden(web)
    pavilion(site, web)
    monument(site, web)

    walk_deck(
        site.part("荷风桥 · promenade deck", "stone"),
        site.part("荷风桥 · masonry piers", "stone"),
        site.part("荷风桥 · stone handrails", "plaster"),
        [
            (0, -19.3, 0.98),
            (-0.13, -23.6, 1.1),
            (-0.29, -27.5, 1.15),
            (-0.49, -31.45, 1.05),
            (-0.65, -35.7, 0.91),
        ],
        3.58,
        stone=True,
    )
    walk_deck(
        site.part("落羽桥 · connecting footway", "deck"),
        site.part("落羽桥 · approach supports", "stone"),
        site.part("落羽桥 · handrails", "plaster"),
        [(-7.32, 13.56, 0.89), (-11.08, 17.12, 0.96), (-16.08, 21.55, 1.01), (-21.55, 26.48, 0.9)],
        2.93,
        stone=True,
    )
    # Island-side threshold stones remain on the built bridge axes so the shore walk can meet them.
    threshold = site.part("荷风桥与落羽桥 · bridgehead coping and newels", "plaster")
    for x, y, z, w, angle in ((0, -20.44, 0.998, 3.64, -0.03), (-8.94, 15.10, 0.925, 2.99, 0.81)):
        threshold.box((x, y, z), (w, 0.36, 0.17), angle)
        for sign in (-1, 1):
            px = x + sign * w / 2 * cos(angle)
            py = y + sign * w / 2 * sin(angle)
            threshold.box((px, py, z + 0.38), (0.36, 0.36, 0.79), angle)
            threshold.box((px, py, z + 0.81), (0.46, 0.46, 0.13), angle)
    dock = site.part("行吟阁码头 · boarding terrace", "deck")
    slab(dock, 15.6, -9.91, 8.6, 6.02, -0.15, 0.89)
    slab(dock, 21.5, -9.91, 3.2, 4.1, -0.3, 0.49)
    piles = site.part("行吟阁码头 · waterside piles and bollards", "steel")
    for x in (14.55, 18.3, 21.6, 23.6):
        for y in (-11.86, -7.92):
            piles.cylinder(x - 0.75, y, -2.5, 0.99 if x < 19 else 0.63, 0.19, 8)
    rails(
        site.part("行吟阁码头 · safety barriers", "steel"),
        [(14.55, -12.65, 0.89), (19.37, -12.65, 0.89), (19.37, -11.7, 0.89)],
        height=0.72,
        pitch=1.7,
    )
    rails(
        site.part("行吟阁码头 · safety barriers", "steel"),
        [(14.55, -7.15, 0.89), (19.37, -7.15, 0.89), (19.37, -8.07, 0.89)],
        height=0.72,
        pitch=1.7,
    )
    plaque(site, "行吟阁码头", 17.11, -12.64, 1.62, 2.16, 0.38)
    return site.finish()
