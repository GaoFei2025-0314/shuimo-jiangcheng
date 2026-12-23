"""洪山宝塔 · seven octagonal stages above the Baotong precinct.

Set the axis by the finial and the bottom ring, ignoring the tilted ground
fragment in the multi-view study. The reported 37.3 m fits the perimeter of
the lowest storey. Heights above the first sill follow the paired ledges in
the three oblique views. Only the tower uses metre scale.
"""

from math import cos, pi, sin, tan

from gardens import Assembly, arcade_body, circular, flight, loft, slab, timber_frame
from mesh import Part, placement
from roofwork import swept, tablet

BASE = 2.21
REFERENCE = (44.1, -90, (0, 0, BASE))
DIRECTION = (0.48, -1, 0.31)
DETAILS = (
    ("spire", "洪山宝塔 · 铜刹与石檐", (0, 0, 37.46), (0.21, -1, 0.058), 32.7),
    ("door", "宝通禅寺 · 山门与石阶", (0, -21.15, 4.676), (-0.147, -1, 0.113), 19.48),
)
EXPOSURE = 0.25
HALF = pi / 8
BOTTOM = 37.3 / (16 * tan(HALF))


def octagon(part, profile):
    """Profile dimensions from the centreline to the middle of each face."""
    circular(part, 0, 0, [(a / cos(HALF), z) for a, z in profile], angle=HALF)


def along(face, a, offset, z):
    angle = face * pi / 4
    return (a * sin(angle) + offset * cos(angle), -a * cos(angle) + offset * sin(angle), z)


def brackets(web, seats):
    """Each row reuses a carved stone arm. The lower set has less projection."""
    arm = Part("石斗拱 · 承托", "granite")
    # The bearing has a narrow foot and two shoulders under the beam.
    sections = (
        [(0, 0.58, 0.26), (0.78, 0.66, 0.73), (1, 1, 1)]
        if web
        else [
            (0, 0.72, 0.25),
            (0.12, 0.8, 0.31),
            (0.135, 0.66, 0.24),
            (0.29, 0.62, 0.31),
            (0.39, 0.64, 0.46),
            (0.45, 0.68, 0.5),
            (0.47, 0.66, 0.36),
            (0.61, 0.66, 0.43),
            (0.67, 0.74, 0.73),
            (0.76, 0.9, 0.83),
            (0.81, 0.91, 0.76),
            (0.95, 1, 0.99),
            (1, 1, 1),
        ]
    )
    loft(
        arm,
        [
            [(x * w, y * d, t) for x, y in [(-0.5, -1), (0.5, -1), (0.5, 0.08), (-0.5, 0.08)]]
            for t, w, d in sections
        ],
    )
    arm.instance(seats)
    if not web:
        head = Part("石斗拱 · 斗口与挑头", "stone")
        head.box((0, -0.64, 0.93), (1.43, 0.37, 0.147))
        head.box((0, -0.97, 0.88), (0.68, 0.24, 0.21))
        head.instance(seats)


def tower(site, web):
    stone = site.part("洪山宝塔 · 塔座", "granite")
    octagon(
        stone,
        [
            (BOTTOM + 0.75, BASE),
            (BOTTOM + 0.75, BASE + 0.19),
            (BOTTOM + 0.45, BASE + 0.23),
            (BOTTOM + 0.45, BASE + 0.44),
            (BOTTOM + 0.17, BASE + 0.48),
            (BOTTOM + 0.17, BASE + 0.65),
        ],
    )
    # The deep reveals are separate from the dark inner octagon.
    portal = Part("洪山宝塔 · 砖券", "oldOchre")
    arcade_body(portal, 0, 4, 0, 0.66, 0, 1.51, 1.04, 2.37)
    niche = Part("洪山宝塔 · 佛龛", "oldOchre")
    slab(niche, 0, 0.31, 4, 0.62, 0, 2.37)
    if not web:
        for sign in (-1, 1):
            for p in [portal, niche]:
                p.box((sign * 1.9, -0.044, 1.18), (0.2, 0.132, 2.36))
                p.box((sign * 0.74, -0.046, 0.143), (0.24, 0.21, 0.286))
        sides = Part("洪山宝塔 · 龛眉", "timber")
        arcade_body(sides, 0, 1.26, -0.09, 0.02, 0.54, 1.43, 0.88, 1.99)
        slab(sides, 0, -0.067, 1.3, 0.18, 0.4, 0.56)
    iron = Part("石平座 · 铁栏", "ink")
    iron.box((0, 0, 0.856), (4, 0.058, 0.062))
    for x in (-1.999, 0) if web else tuple(i * 0.4 for i in range(-5, 5)):
        iron.box((x, 0, 0.43), (0.066, 0.062, 0.86))
    if not web:
        for z in (0.19, 0.55):
            iron.box((0, 0, z), (4, 0.038, 0.042))
        for i in range(-5, 5):
            a = i * 0.4
            iron.beam((a, 0, 0.19), (a + 0.4, 0, 0.55), 0.026)
            iron.beam((a, 0, 0.55), (a + 0.4, 0, 0.19), 0.026)

    portals, blind, seats, fences = [], [], [], []
    z = BASE + 0.65
    for level, (a, h) in enumerate(
        zip((BOTTOM, 5.285, 4.99, 4.68, 4.415, 4.17, 3.89), (6.75, 5.83, 5.59, 5.38, 5.11, 4.88, 4.53))
    ):
        name = f"第{level + 1}层"
        top, span = z + h, 2 * a * tan(HALF)
        sill = z + h * 0.454
        belt = top - h * 0.265
        octagon(site.part(name + " · 塔心", "shadow"), [(a - 0.53, z), (a - 0.53, sill)])
        octagon(
            site.part(name + " · 赭色灰饰", "oldOchre"),
            [(a, sill - 0.015), (a, belt), (a - 0.105, belt + 0.08), (a - 0.105, top - 0.2)],
        )
        octagon(site.part(name + " · 额枋", "timber"), [(a + 0.12, sill - 0.14), (a + 0.12, sill + 0.055)])
        eaves = site.part(name + " · 石檐", "granite")
        octagon(
            eaves,
            [(a + 0.48, belt - 0.205), (a + 0.48, belt - 0.06), (a + 0.57, belt), (a + 0.57, belt + 0.095)],
        )
        octagon(eaves, [(a + 0.805, top - 0.328), (a + 0.94, top - 0.22), (a + 0.94, top - 0.103)])
        octagon(
            site.part(name + " · 压瓦", "shadow"),
            [(a + 0.985, top - 0.138), (a + 0.985, top - 0.025), (a + 0.745, top + 0.018)],
        )
        if not web:
            octagon(eaves, [(a + 0.11, sill - 0.21), (a + 0.15, sill - 0.185), (a + 0.15, sill - 0.132)])
            octagon(eaves, [(a + 0.861, top - 0.355), (a + 0.96, top - 0.323), (a + 0.96, top - 0.284)])
        for i in range(8):
            angle = i * pi / 4
            is_open = i % 2 == level % 2 if level else i == 0
            (portals if is_open else blind).append(
                placement(along(i, a, 0, z), angle, (span / 4, 1, (sill - z) / 2.37))
            )
            if level < 6:
                edge = a + 0.795
                fences.append(placement(along(i, edge, 0, top), angle, (edge * tan(HALF) / 2, 1, 1)))
            for low, high, projection in [
                (sill + 0.015, belt - 0.161, 0.52),
                (belt + 0.07, top - 0.313, 0.99),
            ]:
                core = a if high < belt else a - 0.106
                for pos in (-1, -0.30, 0.30) if not web else (-1, 0):
                    rotate = angle - HALF if pos == -1 else angle
                    width = 0.347 if pos == -1 else 0.27
                    seats.append(
                        placement(
                            along(i, core, pos * core * tan(HALF), low),
                            rotate,
                            (width, projection, high - low),
                        )
                    )
            if not web:
                tile = site.part(name + " · 瓦当", "deck")
                count = round((a + 0.92) * 2 * tan(HALF) / 0.215)
                for j in range(count):
                    u = 2 * (j + 0.5) / count - 1
                    tile.beam(
                        along(i, a + 0.742, u * (a + 0.742) * tan(HALF), top + 0.022),
                        along(i, a + 1.02, u * (a + 1.02) * tan(HALF), top - 0.036),
                        0.102,
                        0.095,
                    )
        z = top
    portal.instance(portals)
    niche.instance(blind)
    if not web:
        sides.instance(blind)
    iron.instance(fences)
    brackets(web, seats)
    crown(site, web, z)


def crown(site, web, z):
    # A shallow cap under three bronze bulbs, with eight diagonal stays.
    roof = site.part("塔顶 · 八面攒尖", "ink")
    octagon(roof, [(4.64, z - 0.12), (3.83, z + 0.206), (2.23, z + 0.59), (0.91, z + 0.88)])
    ribs = site.part("塔顶 · 脊兽与牵索", "shadow")
    for i in range(8):
        corner = i + 0.5
        heel = along(corner, 5.018, 0, z + 0.05)
        ribs.beam(heel, along(corner, 0.98, 0, z + 0.911), 0.136)
        ribs.beam(heel, along(corner, 5.21, 0, z + 0.39), 0.195)
        ribs.beam(heel, along(corner, 0.47, 0, z + 3.65), 0.034 if not web else 0.055)
    brass = site.part("塔顶 · 铸铜塔刹", "bronze")
    patina = site.part("塔顶 · 刹身", "shadow")
    brass.lathe(
        [
            (1.01, z + 0.86),
            (1.01, z + 1.057),
            (0.68, z + 1.18),
            (0.25, z + 3.86),
            (0.144, z + 4.459),
            (0.21, z + 4.75),
            (0.061, z + 5.38),
        ],
        sides=10 if web else 28,
    )
    for centre, r, h in [(1.68, 0.869, 0.65), (2.73, 0.686, 0.55), (3.625, 0.522, 0.453)]:
        patina.lathe(
            [
                (r * cos(t), z + centre + h * sin(t))
                for t in (
                    (-1.25, -0.63, 0, 0.63, 1.25) if web else tuple(j * pi / 24 for j in range(-10, 11))
                )
            ],
            sides=10 if web else 32,
        )
        if not web:
            brass.lathe(
                [
                    (r * 0.988, z + centre - 0.058),
                    (r * 1.028, z + centre - 0.02),
                    (r * 1.028, z + centre + 0.027),
                    (r * 0.988, z + centre + 0.058),
                ],
                sides=32,
            )
    if not web:
        patina.box((0, 0, z + 5.1), (0.68, 0.081, 0.067))
        for x in (-0.31, 0.31):
            patina.cylinder(x, 0, z + 5.07, z + 5.27, 0.083, 12)


def precinct(site, web, gate, main, ancestor):
    # The actual gate is a high central arch flanked by lower ochre wings.
    y = -22.55
    wall = site.part("宝通禅寺 · 山门", "ochre")
    arcade_body(wall, 0, 4.61, y - 1.147, y + 1.147, gate, gate + 1.547, 1.875, gate + 5.78)
    paint = site.part("宝通禅寺 · 青碧彩画", "cobalt")
    trim = site.part("宝通禅寺 · 额枋", "patina")
    for sign in (-1, 1):
        x = 4.08 * sign
        slab(wall, sign * 7.582, y, 3.456, 0.5, gate - 0.9, gate + 2.32)
        slab(trim, sign * 7.582, y, 3.61, 0.66, gate + 2.312, gate + 2.502)
        slab(wall, x, y, 3.57, 1.97, gate, gate + 4.21)
        slab(wall, sign * 2.16, y, 0.59, 2.459, gate, gate + 5.52)
        slab(wall, sign * 5.66, y, 0.47, 2.08, gate, gate + 4.11)
        slab(paint, x, y, 3.64, 2.09, gate + 3.616, gate + 4.17)
        slab(trim, x, y, 3.68, 2.16, gate + 3.598, gate + 3.716)
        slab(site.part("宝通禅寺 · 侧额", "timber"), x, y - 1.003, 2.59, 0.096, gate + 0.62, gate + 1.752)
        swept(
            site,
            "山门配翼",
            web,
            sign * 4.443,
            y,
            gate + 4.233,
            (4.54, 2.894),
            (3.31, 0.121),
            0.69,
            0.485,
            tile="roofGold",
            ridge="glaze",
            fascia="timber",
            soffit="ink",
            thickness=0.135,
            wing=sign,
        )
    tablet(site, web, "寶通禪寺", (0, y - 1.242, gate + 3.633), 3.2, 0.89, face="cobalt")
    slab(paint, 0, y, 4.82, 2.51, gate + 4.92, gate + 5.778)
    slab(trim, 0, y, 4.86, 2.58, gate + 4.86, gate + 5.021)
    if not web:
        for x in (-4.08, 0, 4.08):
            for i in range(-3, 4):
                dx = x + i * (0.61 if x == 0 else 0.48)
                for side in (-1, 1):
                    dz = gate + (3.875 if x else 5.297)
                    py = y + side * (1.143 if x else 1.339)
                    trim.box((dx, py, dz), (0.198, 0.43, 0.36))
                    paint.box((dx, py + side * 0.136, dz + 0.093), (0.55, 0.27, 0.146))
                    trim.box((dx, py + side * 0.121, dz + 0.218), (0.12, 0.68, 0.17))
    swept(
        site,
        "山门正脊",
        web,
        0,
        y,
        gate + 5.658,
        (6.972, 4.14),
        (4.9, 0.12),
        0.844,
        0.66,
        tile="roofGold",
        ridge="glaze",
        fascia="timber",
        soffit="ink",
        thickness=0.17,
    )
    for x in (-4.443, 4.443):
        trim.box((x, y, gate + 4.936), (3.44, 0.245, 0.219))
    trim.box((0, y, gate + 6.513), (5.07, 0.275, 0.238))
    label = "大雄宝殿"
    timber_frame(site, label, 0, -16.95, 12.32, 3.67, main, 3.95, 5, wall="timber", style="vermilion")
    slab(paint, 0, -16.95, 12.48, 3.84, main + 3.076, main + 3.922)
    swept(
        site,
        label,
        web,
        0,
        -16.95,
        main + 3.92,
        (14.71, 5.78),
        (10.91, 2.91),
        0.968,
        0.623,
        tile="roofGold",
        ridge="glaze",
        fascia="glaze",
        soffit="shadow",
    )
    timber_frame(
        site,
        label + "上檐",
        0,
        -16.95,
        11.16,
        3.19,
        main + 4.947,
        2.19,
        5,
        wall="vermilion",
        style="vermilion",
    )
    slab(paint, 0, -16.95, 11.48, 3.45, main + 6.536, main + 7.232)
    swept(
        site,
        label + "上檐",
        web,
        0,
        -16.95,
        main + 7.08,
        (13.74, 5.49),
        (9.02, 0.19),
        1.731,
        0.863,
        tile="roofGold",
        ridge="glaze",
        fascia="glaze",
        soffit="shadow",
    )
    trim.box((0, -16.95, main + 8.817), (9.176, 0.328, 0.25))
    slab(paint, 0, -16.95, 11.247, 3.293, main + 4.67, main + 4.957)
    trim.box((0, -11.48, ancestor + 3.95), (4.14, 0.24, 0.22))
    tablet(site, web, "大雄寶殿", (0, -18.751, main + 6.232), 2.53, 0.78, face="plaqueInk")
    timber_frame(site, "祖师殿", 0, -11.48, 6.26, 2.18, ancestor, 2.69, 3, wall="ochre", style="vermilion")
    swept(
        site,
        "祖师殿",
        web,
        0,
        -11.48,
        ancestor + 2.566,
        (8.5, 4.36),
        (4, 0.1),
        1.34,
        0.44,
        tile="roofGold",
        ridge="glaze",
        fascia="timber",
        soffit="shadow",
    )


def build(web=False):
    site = Assembly("洪山")
    tower(site, web)
    foundation = site.part("洪山 · upper hillside terrace and tower plinth", "stone")
    slab(foundation, 0, -0.365, 25.7, 18.53, -7.8, 0.2)
    slab(foundation, 0, -0.69, 18.34, 17.88, 0.2, 2.21)
    for x in (-8.35, 8.35):
        slab(foundation, x, -0.69, 1.28, 16.2, 2.21, 2.67)
    tablet = site.part("洪山摩崖 · carved stone marker", "cityShade")
    slab(tablet, -3.7, -10.22, 1.33, 0.66, 1.50, 1.78)
    tablet.box((-3.7, -10.22, 2.51), (0.98, 0.42, 1.51))
    gate_floor, main_floor, ancestor_floor = 0.85, 2.28, 3.82
    lower = site.part("宝通寺山门 · lower stone terrace", "stone")
    middle = site.part("大雄宝殿 · middle stone terrace", "stone")
    upper = site.part("祖师殿 · upper stone terrace", "stone")
    # Foundation bottoms follow the terrainTop samples converted to this model's local axes.
    # Open a stair bay in the nose of the gate terrace and retain both grounded wings.
    for x in (-4.435, 4.435):
        slab(lower, x, -24.30, 4.23, 1.05, -3.85, gate_floor)
    slab(lower, 0, -22.025, 13.1, 3.50, -3.85, gate_floor)
    slab(middle, 0, -16.95, 17.2, 5.05, -3.85, main_floor)
    base = [(-4.5, -13.19, -3.92), (4.5, -13.19, -3.727), (4.5, -9.77, -3.11), (-4.5, -9.77, -3.451)]
    upper.solid(
        base + [(x, y, ancestor_floor) for x, y, _ in base],
        [(0, 3, 1), (1, 3, 2), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
    )
    steps = site.part("宝通寺 · stone stairs between terraces", "stone")
    slab(steps, 0, -24.30, 4.64, 1.05, -3.85, -0.13)
    flight(steps, 0, -25.10, 4.64, 1.325, -0.13, gate_floor, 5)
    slab(steps, 0, -19.875, 4.64, 0.80, -3.85, gate_floor)
    flight(steps, 0, -21.02, 4.64, 1.545, gate_floor, main_floor, 5)
    slab(steps, 0, -13.8075, 4.22, 1.235, -3.85, main_floor)
    flight(steps, 0, -14.95, 4.22, 1.76, main_floor, ancestor_floor, 6)
    # Side walks lead straight from the middle terrace to the tower landing.
    for x in (-5.5, 5.5):
        slab(steps, x, -12.0275, 2.1, 4.795, -3.85, 2.21)

    precinct(site, web, gate_floor, main_floor, ancestor_floor)
    lions = site.part("宝通寺 · paired stone lions and plinths", "stone")
    for x in (-2.72, 2.72):
        y = -24.078
        z = gate_floor
        slab(lions, x, y, 1.19, 1.35, z, z + 0.38)
        slab(lions, x, y, 1.06, 1.19, z + 0.38, z + 0.57)
        circular(lions, x, y + 0.10, [(0.43, z + 0.56), (0.44, z + 0.81), (0.34, z + 1.20)], sy=1.17)
        circular(lions, x, y - 0.21, [(0.24, z + 1.10), (0.37, z + 1.33), (0.32, z + 1.57), (0.21, z + 1.66)])
        lions.box((x, y - 0.51, z + 1.34), (0.41, 0.29, 0.29))
        for sign in (-1, 1):
            lions.beam((x + 0.24 * sign, y, z + 1.14), (x + 0.26 * sign, y - 0.42, z + 0.67), 0.21)
            lions.cylinder(x + 0.23 * sign, y - 0.17, z + 1.54, z + 1.74, 0.091, 6)
    flanks = site.part("宝通寺 · yellow flank walls", "ochre")
    caps = site.part("宝通寺 · coping tiles", "ink")
    for s in (-1, 1):
        slab(flanks, s * 9.48, -17.506, 0.56, 10.35, -0.165, 3.17)
        slab(caps, s * 9.48, -17.506, 0.76, 10.44, 3.15, 3.362)

    objects = site.finish()
    for obj in objects:
        if any(v.co.z < -1 for v in obj.data.vertices):
            obj["terrain_skirt"] = True
    return objects
