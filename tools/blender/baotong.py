"""洪山南麓 · 宝通禅寺大雄宝殿，双层黄瓦歇山与九龙陛。

Tripo recovered the stepped approach, railings and fragments of the
streamers, omitting the body occluded by trees. Register on the two
stair runs. Roof proportions come from the aerial and the mapped
34 × 27 m envelope. Keep the column grid centred on the south axis.
"""

from math import atan2, cos, pi, sin, tau

from mathutils import Matrix, Vector

from courtyard import brackets, foundation, pane, repeat, stone_lions, tile_lines
from gardens import Assembly, flight, loft, slab
from mesh import Part, placement
from roofwork import moulding, strip, swept, tablet
from tower import upright


REFERENCE = (39.685, -83.951, (-1.472, -8.234, -0.243))
DIRECTION = (-0.466, -1, 0.429)
SUN = (0.576, 0.684, -1)
EXPOSURE = -0.164
DETAILS = (
    ("steps", "正殿 · 龙陛与槅扇", (0, -12.663, 8.767), (-0.103, -1, 0.195), 25.291),
    ("lotus", "北门 · 慈航普渡与六角漏窗", (0, 10.847, 8.772), (0.289, 1, 0.153), 23.694),
)

SIGNS = (-1, 1)
BASE = 2.31
FLOOR = 4.91
LOW = FLOOR + 6.437
UP = FLOOR + 11.041
ROSE = "chuLacquer"
NAVY = "deepGlass"
TILE = "towerTile"
BAYS = (-14.124, -8.864, -3.484, 3.484, 8.864, 14.124)
DOOR = 10.479


def retaining_wall(site, web):
    granite = site.part("台基 · 块石", "granite")
    stone = site.part("台基 · 端板", "paleGranite")
    area = site.part("台基 · 石院", "cityShade")
    # Preserve both landings below the door and the short north stair.
    slab(granite, 0, 0, 30.61, 23.92, 0.029, FLOOR - 0.108)
    slab(stone, 0, 0, 30.639, 23.951, FLOOR - 0.121, FLOOR)
    slab(area, 0, -16.86, 31.758, 9.98, 0.036, BASE - 0.141)
    slab(stone, 0, -16.747, 31.892, 10.227, BASE - 0.148, BASE)
    slab(area, 0, 12.652, 30.628, 1.978, 0.033, FLOOR - 0.902)
    slab(granite, 0, 12.787, 30.711, 2.067, FLOOR - 0.944, FLOOR - 0.823)
    flight(stone, 0, -26.21, 4.89, 4.373, 0.038, BASE, 14)
    rear = Part("宝通寺 / 北门 · 石阶", "stone")
    flight(rear, 0, -13.576, 8.181, 1.609, FLOOR - 0.823, FLOOR + 0.006, 5)
    rear.instance([placement((0, 0, 0), pi)])
    for s in SIGNS:
        flight(stone, s * 3.643, -17.66, 3.541, 5.707, BASE, FLOOR, 16)
        u = s * 3.625
        for z, y, d, x in ((FLOOR, -11.961, 0.373, 10.473), (BASE, -21.839, 0.323, 9.267)):
            slab(stone, s * x, y, 10.244 if x > 10 else 12.916, d, z - 0.207, z - 0.041)
        if not web:
            for i in range(16):
                z = BASE + (FLOOR - BASE) * (i + 1) / 16
                granite.box((u, -17.664 + i * 5.707 / 16, z - 0.035), (3.562, 0.072, 0.083))
    stone_lions("宝通寺", web, 2.727, -26.113, 0.061, 0.601)
    if not web:
        # Courses of split stone, staggered across the lower flight.
        for i in range(6):
            z = 0.041 + i * 0.358
            for side in SIGNS:
                stops = [2.707] + [3.649 + 1.339 * j + (i % 2) * 0.606 for j in range(9)] + [15.851]
                for j, (lo, hi) in enumerate(zip(stops, stops[1:])):
                    depth = 0.16 + ((3 * j + 2 * i) % 7) * 0.016
                    slab(granite, side * (lo + hi) / 2, -21.814, hi - lo - 0.018,
                         depth, z, z + 0.339)
        for i in range(14):
            z = 0.038 + (BASE - 0.038) * (i + 1) / 14
            granite.box((0, -26.229 + i * 4.373 / 14, z - 0.041), (4.902, 0.086, 0.093))


def balusters(web):
    """Lotus-capped uprights, curved openings and paired carved panels."""
    post = Assembly("宝通寺")
    pole = post.part("石栏 · 望柱", "paleGranite")
    bud = post.part("石栏 · 莲苞", "granite")
    slab(pole, 0, 0, 0.207, 0.207, -0.135, 0.904)
    if not web:
        slab(pole, 0, 0, 0.239, 0.239, -0.018, 0.173)
        slab(pole, 0, 0, 0.234, 0.234, 0.749, 0.793)
    bud.lathe([(0.141, 0.877), (0.102, 0.962), (0.127, 1.026), (0.007, 1.226)],
              sides=6 if web else 12)
    if not web:
        for i in range(7):
            a = tau * i / 7
            pole.beam((0.134 * cos(a), 0.134 * sin(a), 0.989),
                      (0.014 * cos(a), 0.014 * sin(a), 1.204), 0.022)

    panel = Assembly("宝通寺")
    shaft = panel.part("石栏 · 华板", "paleGranite")
    slab(shaft, 0, 0, 0.967, 0.115, 0.068, 0.427)
    slab(shaft, 0, 0, 1.013, 0.151, 0.713, 0.839)
    if web:
        slab(shaft, 0, 0, 0.085, 0.108, 0.391, 0.738)
    else:
        for z in (0.109, 0.399, 0.74):
            shaft.box((0, 0, z), (0.933, 0.163, 0.054))
        for u in (-0.297, 0, 0.297):
            outline = [(u + x, z) for x, z in ((-0.072, 0.412), (0.072, 0.412), (0.064, 0.491),
                                               (0.026, 0.601), (0.111, 0.752), (-0.111, 0.752),
                                               (-0.026, 0.601), (-0.064, 0.491))]
            upright(shaft, 0, outline, -0.058, 0.058)

    posts, spans = [], []
    for s in SIGNS:
        for a, b, y, z, n in ((2.623, 15.616, -21.729, BASE, 6), (5.556, 15.19, -11.896, FLOOR, 5),
                              (4.211, 15.178, 11.906, FLOOR, 5)):
            posts.extend(placement((s * (a + (b - a) * i / n), y, z)) for i in range(n + 1))
            spans.extend(placement((s * (a + (b - a) * (i + 0.5) / n), y, z),
                                   scale=((b - a) / n, 1, 1)) for i in range(n))
        for x, a, b, z, n in ((15.171, -11.899, 11.906, FLOOR, 12),
                              (15.621, -21.731, -11.907, BASE, 5)):
            posts.extend(placement((s * x, a + i * (b - a) / n, z)) for i in range(1, n))
            spans.extend(placement((s * x, a + (i + 0.5) * (b - a) / n, z),
                                   pi / 2, ((b - a) / n, 1, 1)) for i in range(n))
    repeat(panel, spans)
    rake = Part("宝通寺 / 石栏 · 斜扶手", "paleGranite")
    for x, y0, y1, z0, z1, count in ((2.617, -26.007, -21.754, 0.136, BASE, 3),
                                   (5.531, -17.602, -11.918, BASE, FLOOR, 4),
                                   (4.191, 11.899, 13.532, FLOOR, FLOOR - 0.823, 1)):
        for s in SIGNS:
            for i in range(0 if y0 < 0 else 1, count if y0 < 0 else count + 1):
                t = i / count
                posts.append(placement((s * x, y0 + t * (y1 - y0), z0 + t * (z1 - z0))))
            for h, size in ((0.211, 0.284), (0.776, 0.149)):
                rake.beam((s * x, y0, z0 + h), (s * x, y1, z1 + h), 0.182, size)
            if not web:
                for i in range(1, count * 4):
                    t = i / (count * 4)
                    z = z0 + t * (z1 - z0)
                    slab(rake, s * x, y0 + t * (y1 - y0), 0.116, 0.134, z + 0.129, z + 0.741)
    repeat(post, posts)
    rake.finish()


def dragon_panel(site, web):
    slope = atan2(FLOOR - BASE, 5.7)
    length = 5.7 / cos(slope)
    pose = placement((0, -17.662, BASE)) @ Matrix.Rotation(slope, 4, "X")
    unit = Assembly("宝通寺")
    dark = unit.part("龙陛 · 陛心", "cityShade")
    stone = unit.part("龙陛 · 望板", "paleGranite")
    slab(dark, 0, length / 2, 3.841, length + 0.036, -0.17, 0.133)
    for s in SIGNS:
        slab(stone, s * 1.827, length / 2, 0.258, length + 0.128, 0.038, 0.372)
        if not web:
            slab(stone, s * 1.668, length / 2, 0.123, length - 0.277, 0.133, 0.269)
    for h in (0.096, length - 0.106):
        slab(stone, 0, h, 3.794, 0.309, -0.063, 0.376)
    repeat(unit, [pose])
    cheek = site.part("龙陛 · 斜道", "granite")
    upright(cheek, 1, [(-17.701, BASE - 0.153), (-11.932, BASE - 0.153),
                       (-11.932, FLOOR), (-17.701, BASE + 0.036)], -1.937, 1.937)
    for s in SIGNS:
        for z, y in ((FLOOR, -12.104), (BASE, -17.738)):
            slab(site.part("龙陛 · 云板", "stone"), s * 1.057, y, 0.135, 0.153, z, z + 0.554)
    dragon = Part("宝通寺 / 龙陛 · 双龙", "granite")
    cloud = Part("宝通寺 / 龙陛 · 云气", "stone")

    def curve(part, points, radius, h):
        """Raised rounded traces following the slope of the stone, including the ends."""
        count = 5 if web else 8
        rings = []
        for i, (u, v) in enumerate(points):
            d = Vector(points[min(i + 1, len(points) - 1)]) - Vector(points[max(i - 1, 0)])
            n = Vector((-d.y, d.x)).normalized()
            r = radius * min(1, 0.171 + i, len(points) - i - 0.714)
            rings.append([(u + n.x * r * cos(a * tau / count), v + n.y * r * cos(a * tau / count),
                           h + r * sin(a * tau / count)) for a in range(count)])
        loft(part, rings)

    for side in SIGNS:
        n = 24 if web else 64
        body = [(side * (1.068 + 0.371 * sin(4.435 * i / n * pi + 0.082)), 0.586 + 4.473 * i / n)
                for i in range(n + 1)]
        body += [(side * x, y) for x, y in ((1.273, 5.391), (0.981, 5.397), (0.796, 5.364),
                                             (0.611, 5.193), (0.713, 5.161))]
        curve(dragon, body, 0.146, 0.173)
        curve(dragon, [(side * x, y) for x, y in ((0.922, 5.316), (1.034, 5.723),
                                                   (0.913, 5.799))], 0.077, 0.217)
        curve(cloud, [(side * x, y) for x, y in ((0.726, 5.119), (0.597, 4.974),
                                                 (0.512, 4.337), (0.247, 3.883))], 0.049, 0.221)
        if web:
            continue
        for i in range(2, n, 2):
            u, v = body[i]
            curve(cloud, [(u + side * 0.091, v - 0.079), (u, v + 0.012),
                          (u - side * 0.12, v + 0.051)], 0.039, 0.284)
        for i in range(13):
            x, y = 0.218 + 0.479 * (i % 3), 0.739 + 0.934 * (i // 3) + 0.204 * (i % 3)
            roll = []
            for j in range(16):
                a, r = tau * j / 12, 0.293 - 0.016 * j
                roll.append((side * (x + r * cos(a)), y + r * sin(a)))
            curve(cloud, roll, 0.036, 0.151)
    dragon.instance([pose])
    cloud.instance([pose])

    # Small bronze birth scene in the centre of the carved stone ramp.
    bronze = site.part("龙陛 · 莲座", "shadow")
    y = -14.058
    z = BASE + (y + 17.66) * (FLOOR - BASE) / 5.7 + 0.266
    bronze.lathe([(0.283, -0.321), (0.319, 0.031), (0.243, 0.142), (0.124, 0.169),
                  (0.141, 0.211), (0.111, 0.431), (0.147, 0.647), (0.119, 0.752),
                  (0.061, 0.786), (0.099, 0.842), (0.107, 0.956), (0.033, 1.019)],
                 (0, y, z), 8 if web else 16)
    for i in range(8):
        a = i * tau / 8
        bronze.beam((0.193 * sin(a), y + 0.193 * cos(a), z - 0.086),
                    (0.339 * sin(a), y + 0.339 * cos(a), z + 0.112), 0.085)
    for s in SIGNS:
        bronze.beam((s * 0.077, y, z + 0.692), (s * 0.196, y, z + 0.701 - s * 0.111), 0.072)
        bronze.beam((s * 0.196, y, z + 0.701 - s * 0.111),
                    (s * 0.214, y - 0.014, z + 0.703 - s * 0.319), 0.057)


def lattice(name, web, poses):
    """The triangular lights in the door leaves continue in the hexagonal rear windows."""
    unit = Assembly(name)
    glass = unit.part("窗纱", "plaqueInk")
    paint = unit.part("棂条", ROSE)
    gold = unit.part("金饰", "bronze")
    pane(paint, web, 0, 1.914, 0.987, 3.808, 0.094, 0.143)
    pane(glass, web, 0, 2.395, 0.841, 2.318, 0.118, 0.096)
    pane(gold, web, 0, 0.637, 0.738, 0.694, 0.108, 0.031)
    pane(paint, web, 0, 0.637, 0.657, 0.608, 0.123, 0.039)
    for z in (0.136, 1.115, 3.69):
        pane(gold, web, 0, z, 0.838, 0.034, 0.152, 0.067)
    n = 3 if web else 6
    for i in range(1, n):
        pane(paint, web, 0.844 * (i / n - 0.5), 2.395, 0.038, 2.352, 0.179, 0.106)
    if not web:
        for sign in SIGNS:
            pane(paint, False, sign * 0.465, 1.912, 0.076, 3.817, 0.176, 0.163)
            for i in range(-9, 10):
                for u in range(n):
                    a, b = 0.839 * (u / n - 0.5), 0.839 * ((u + 1) / n - 0.5)
                    z = 2.386 + i * 0.126
                    paint.beam((a, -0.136, z + sign * (u % 2) * 0.063),
                               (b, -0.136, z + sign * (1 - u % 2) * 0.063), 0.023)
            # Stylized vase and spreading tendrils in the gold lower field.
            points = [(0, 0.363), (0.239, 0.374), (0.29, 0.459), (0.201, 0.448),
                      (0.088, 0.691), (0.043, 0.787), (0.131, 0.867)]
            for a, b in zip(points, points[1:]):
                gold.beam((a[0] * sign, -0.145, a[1]), (b[0] * sign, -0.145, b[1]), 0.063, 0.039)
            for z in (0.526, 0.628):
                gold.beam((0, -0.141, z - 0.11), (sign * 0.114, -0.141, z), 0.055, 0.031)
    repeat(unit, poses)


def back_windows(web):
    unit = Assembly("宝通寺")
    fill = unit.part("北门 · 六角花窗", "deepGlass")
    shade = unit.part("北门 · 窗框", "qcWood")
    lattice = unit.part("北门 · 棂条", "vermilion")
    r = 1.39
    ring = [(r * cos(j * tau / 6), r * sin(j * tau / 6)) for j in range(6)]
    upright(fill, 0, ring, -0.093, 0.073)
    for i in range(6):
        a, b = ring[i], ring[(i + 1) % 6]
        shade.beam((a[0], -0.108, a[1]), (b[0], -0.108, b[1]), 0.122)
    # Chords normal to the three pairs of parallel sides.
    n = 4 if web else 13
    for j in range(3):
        a = j * pi / 3
        for i in range(1 - n, n):
            h = r * sin(pi / 3) * i / n
            d = r * (1 - 0.5 * abs(i / n))
            line = [(u * cos(a) - h * sin(a), -0.098, u * sin(a) + h * cos(a)) for u in (-d, d)]
            lattice.beam(*line, 0.046 if web else 0.026)
    repeat(unit, [placement((sign * 7.286, DOOR, FLOOR + 2.198), pi) for sign in SIGNS])


def facade(site, web):
    body = site.part("大殿 · 朱墙", ROSE)
    dark = site.part("大殿 · 暗室", "plaqueInk")
    stone = site.part("大殿 · 须弥座", "granite")
    blue = site.part("大殿 · 彩枋", NAVY)
    # The two elevations are quite different. Only the rear has solid walls with flower windows.
    slab(dark, 0, 0, 27.931, 17.251, FLOOR - 0.042, FLOOR + 4.431)
    for s in SIGNS:
        slab(body, s * 13.981, 0, 0.389, 20.964, FLOOR, FLOOR + 6.93)
        slab(stone, s * 13.999, 0, 0.456, 20.991, FLOOR, FLOOR + 0.439)
        slab(body, s * 8.668, DOOR - 1.064, 10.768, 2.128, FLOOR, FLOOR + 4.579)
        slab(dark, s * 8.665, -DOOR + 1.121, 10.792, 2.187, FLOOR, FLOOR + 4.384)
        slab(body, s * 3.261, 0, 0.29, 20.951, FLOOR, FLOOR + 4.39)
        slab(dark, 0, s * 9.619, 6.84, 1.886, FLOOR, FLOOR + 0.054)
        slab(body, 0, s * DOOR, 6.799, 0.241, FLOOR, FLOOR + 0.127)
        if not web:
            slab(stone, s * 3.273, s * DOOR, 0.66, 0.682, FLOOR, FLOOR + 0.187)
            for x in (-2.798, -1.557, 1.557, 2.798):
                slab(site.part("大殿 · 内檐", "timber"), x, s * 8.745, 0.115, 0.233,
                     FLOOR + 0.05, FLOOR + 4.057)
    slab(body, 0, 0, 28.091, 20.953, FLOOR + 3.811, FLOOR + 6.714)
    slab(blue, 0, 0, 28.751, 21.459, FLOOR + 3.839, FLOOR + 6.226)
    slab(body, 0, 0, 24.681, 17.676, FLOOR + 6.268, UP + 0.219)
    slab(blue, 0, 0, 24.97, 17.972, LOW + 2.937, UP + 0.035)
    for level in (FLOOR + 3.861, FLOOR + 4.301, LOW + 2.539, LOW + 3.012):
        upper = level > LOW
        w, d = (25.181, 18.113) if upper else (28.913, 21.572)
        slab(site.part("大殿 · 金线", "bronze"), 0, 0, w, d, level + 0.007, level + 0.049)
        slab(site.part("大殿 · 额枋", "qcPaint"), 0, 0, w - 0.026, d - 0.021, level - 0.103, level + 0.017)

    poses = []
    for i, (a, b) in enumerate(zip(BAYS, BAYS[1:])):
        pitch = (b - a - 0.432) / 6
        for j in range(6):
            x = (a + b) / 2 + (j - 2.5) * pitch
            if i != 2 or j not in (2, 3):
                poses.append(placement((x, -DOOR, FLOOR + 0.051), scale=(pitch, 1, 1)))
            else:
                poses.append(placement((x, DOOR, FLOOR + 0.051), pi, (pitch, 1, 1)))
    lattice("宝通寺", web, poses)
    back_windows(web)

    unit = Assembly("宝通寺")
    post = unit.part("大殿 · 木柱", ROSE)
    post.cylinder(0, 0, 0.16, 6.25, 0.224, 8 if web else 20)
    base = unit.part("大殿 · 柱础", "stone")
    base.lathe([(0.302, 0), (0.307, 0.162), (0.273, 0.211), (0.239, 0.338)], sides=8 if web else 16)
    for z in (3.744, 4.272):
        unit.part("大殿 · 套箍", "patina").cylinder(0, 0, z, z + 0.174, 0.254, 8 if web else 18)
    repeat(unit, [placement((x, s * DOOR, FLOOR)) for s in SIGNS for x in BAYS if s < 0 or abs(x) < 4])


def painted_bands(web):
    """Repeating bracket clusters and short painted panels between the purlins."""
    seats, fields = [], []
    for w, d, z in ((28.602, 21.334, FLOOR + 4.426), (24.861, 17.964, LOW + 3.128)):
        for i in range(4):
            angle = i * pi / 2
            a, b = (w, d) if not i % 2 else (d, w)
            count = 5 if not i % 2 else 4
            pose = placement((0, 0, z), angle)
            for j in range(count):
                u = a * ((j + 0.5) / count - 0.5)
                fields.append(pose @ placement((u, -b / 2, 0), scale=(a / count, 1, 1)))
            n = count if web else count * 3
            for j in range(n + 1):
                position = a * (j / n - 0.5)
                # Shorten the projecting arms where the tablets hang below the eaves.
                behind = i in (0, 2) and z < LOW and abs(position) < (8.94 if i == 0 else 3.42)
                scale = (1, 0.538 if behind else 1, 0.814 if z > LOW else 1)
                seats.append(pose @ placement((position, -b / 2 - 0.538, 0), scale=scale))
    brackets("宝通寺", web, seats, 1.774, "deepGlass")
    band = Assembly("宝通寺")
    color = band.part("彩枋 · 青绿", "qcPaint")
    gold = band.part("彩枋 · 金线", "bronze")
    pane(color, web, 0, 0.366, 0.958, 0.789, 0.181, 0.231)
    pane(band.part("彩枋 · 花心", "deepGlass"), web, 0, 0.373, 0.846, 0.657, 0.202, 0.066)
    for u in (-0.397, 0, 0.397):
        w = 0.034 if u else 0.163
        outline = [(w, 0), (w * 0.734, 0.166), (-w * 0.734, 0.166), (-w, 0),
                   (-w * 0.734, -0.166), (w * 0.734, -0.166)]
        if web:
            pane(gold, True, u, 0.37, w * 1.725, 0.137, 0.223, 0.031)
        else:
            for i in range(6):
                a, b = outline[i], outline[(i + 1) % 6]
                # The edge medallions straddle both the recessed and outer fields.
                gold.beam((u + a[0], -0.205, 0.374 + a[1]),
                          (u + b[0], -0.205, 0.374 + b[1]), 0.059, 0.021)
            for i in range(8):
                angle = i * pi / 4
                color.beam((u, -0.206, 0.382),
                           (u + w * 0.567 * cos(angle), -0.206, 0.382 + 0.132 * sin(angle)), 0.025)
    repeat(band, fields)


def palace_roof(site, web):
    fascia = site.part("黄瓦 · 枋檐", NAVY)
    for label, eave, outer, throat, rise, curl in (
        ("下檐", LOW, (33.84, 26.74), (24.361, 17.326), 2.502, 0.993),
        ("上檐", UP, (30.18, 23.48), (18.441, 11.467), 1.967, 1.143),
    ):
        swept(site, label, web, 0, 0, eave, outer, throat, rise, curl,
              tile=TILE, ridge="ochre", fascia="qcScreen", soffit="qcWood", thickness=0.237,
              pitch=0.245, wall_plate=(fascia, 0.449, eave - 0.139))
        if web:
            tile_lines("宝通寺 / " + label, 0, 0, eave, outer, throat, rise, curl,
                       color="ochre", spacing=0.411)
        if not web:
            # Project small circular tile ends and white rafter tips onto the cornice.
            drops = Part("宝通寺 / " + label + " · 瓦当", "ochre")
            disc = [(0.064 * cos(j * tau / 12), 0.061 * sin(j * tau / 12)) for j in range(12)]
            upright(drops, 0, disc, -0.106, 0.06)
            tails = Part("宝通寺 / " + label + " · 椽头", "stone")
            tails.box((0, -0.031, -0.285), (0.081, 0.062, 0.089))
            placements = []
            for i in range(4):
                rotation = placement((0, 0, eave), i * pi / 2)
                a, b = outer[i % 2] / 2, outer[1 - i % 2] / 2
                n = round(a / 0.245)
                for j in range(1 - n, n):
                    placements.append(rotation @ placement((a * j / n, -b, curl * (j / n)**4)))
            drops.instance(placements)
            tails.instance(placements)
    # The upper gable continues above the hip with a recessed painted bargeboard.
    ledge, pitch = UP + 1.967, 3.099
    width, depth = 18.441, 11.467
    tiles = site.part("黄瓦 · 正坡", TILE)
    ridge = site.part("黄瓦 · 正脊", "ochre")
    gable = site.part("黄瓦 · 山花", "qcScreen")
    n = 5 if web else 24
    across = [i / n for i in range(-n, n + 1)]
    steps = (0, 0.438, 0.749, 1) if web else tuple(i / 10 for i in range(11))

    def point(u, v):
        t = 1 - abs(v)
        return Vector((u * width / 2, v * depth / 2,
                       ledge + pitch * (0.728 * t + 0.272 * t * t) + 0.374 * u**6 * t))

    for s in SIGNS:
        rows = [[point(u, s * (1 - t)) for u in across] for t in steps]
        low = [[p - Vector((0, 0, 0.243)) for p in row] for row in rows]
        strip(tiles, rows, reverse=s > 0)
        strip(gable, low, reverse=s < 0)
        for i in (0, -1):
            line = [row[i] for row in rows]
            strip(ridge, [line, [row[i] for row in low]], reverse=(i == 0) == (s < 0))
            moulding(ridge, line, 0.291, 0.212)
        count = 22 if web else 38
        for j in range(1 - count, count):
            line = [point(j / count, s * (1 - t)) for t in steps]
            if web:
                strip(ridge, [[p + Vector((du, 0, dz)) for du, dz in ((-0.067, -0.023),
                                                                         (0, 0.071),
                                                                         (0.067, -0.023))]
                              for p in line], reverse=s > 0)
            else:
                moulding(tiles, line, 0.114, 0.064)
        x = s * (width / 2 - 0.237)
        profile = [point(0.974, u - 1) for u in steps]
        profile.extend(point(0.974, 1 - u) for u in steps[-2::-1])
        upright(gable, 1, [(-depth / 2, ledge - 0.28), *((p.y, p.z - 0.107) for p in profile),
                          (depth / 2, ledge - 0.28)], -x - 0.119, -x + 0.119)
        for shift in (-1, 1):
            ridge.beam((x - s * 0.042, shift * 0.821, ledge + 2.567),
                       (x - s * 0.042, 0, ledge + 2.942), 0.106)
        if not web:
            gold = site.part("黄瓦 · 山花金饰", "bronze")
            for row in range(3):
                h = ledge + 0.349 + row * 0.486
                for j in range(-5 + row, 6 - row):
                    y = 0.626 * j
                    for sign in SIGNS:
                        gold.beam((x + s * 0.125, y + 0.171 * sign, h),
                                  (x + s * 0.125, y, h + 0.239), 0.04)
                        gold.beam((x + s * 0.125, y - 0.172 * sign, h),
                                  (x + s * 0.125, y, h - 0.174), 0.04)
    moulding(ridge, [point(u, 0) for u in across], 0.357, 0.367)
    for x in (0, -4.711, 4.711):
        ridge.lathe([(0.157, -0.039), (0.12, 0.131), (0.163, 0.235), (0.05, 0.386),
                     (0.027, 0.618 if not x else 0.441)], (x, 0, ledge + pitch + 0.267), 7 if web else 16)
    for s in SIGNS:
        shape = [(s * u, ledge + pitch + h) for u, h in
                 ((8.707, 0.297), (8.981, 0.935), (8.806, 1.143), (8.982, 1.404),
                  (9.214, 1.317), (9.383, 0.779), (9.529, 0.461), (9.322, 0.579),
                  (9.274, 0.307))]
        upright(ridge, 0, shape, -0.219, 0.219)
        for sign in SIGNS:
            for z, x, y in ((LOW + 0.998, 16.899, 13.316), (UP + 1.139, 15.052, 11.712)):
                ridge.beam((s * x, sign * y, z + 0.119), (s * (x + 0.123), sign * (y + 0.191),
                                                        z + 0.464), 0.136)


# Trace the visible forms of the two cursive boards, including the abbreviated
# strokes. These are shape studies, not asserted readings of the inscriptions.
CENTRE = (
    ("18 27", "05 14", "01 13", "47 77", "69 65", "24 95", "65 31 61 82", "73 91"),
    ("17 13 01", "17 38 35 15", "26 36", "37 08", "58 55 87", "58 88 90 80",
     "66 86", "24 21 51 54 24", "33 53"),
    ("38 56 72 91", "56 34 11"),
    ("17 26", "05 14", "24 01 36", "59 78", "48 88 69", "75 47 24",
     "47 76 74 54 55 85 93 82", "46 68 65 34", "64 62 32 73", "52 31 81", "73 91"),
)
WESTERN = (
    ("17 15 35", "27 36", "58 79 68", "48 68 88 46 66", "56 73 63 42 62 61 50",
     "51 92", "66 77"),
    ("68 37 57 65 62 41 21", "23 53 84"),
    ("28 58 68", "36 15", "64 85", "48 55 24", "69 57 73 91", "75 54 42", "12 82 80"),
    ("49 68", "28 36 57 46 14", "35 95", "55 44 42 52", "54 74 63", "31 34 23", "11 73 72"),
)


def cursive(site, web, x, y, z, width, height, shapes):
    paint = site.part("正额 · 行草描摹", "plaqueGold")
    ink = site.part("正额 · 匾心", "plaqueInk")
    rim = site.part("正额 · 金框", "bronze")
    slab(rim, x, y + 0.051, width, 0.236, z - height / 2, z + height / 2)
    slab(ink, x, y, width - 0.396, 0.161, z - height / 2 + 0.186, z + height / 2 - 0.186)
    pitch = (width - 0.614) / 4
    for i, glyph in enumerate(shapes):
        u = x + (i - 1.5) * pitch
        depth = 0.091
        for stroke in glyph:
            path = [Vector((int(pair[0]) - 4.5, int(pair[1]) - 4.5)) for pair in stroke.split()]
            for k, (a, b) in enumerate(zip(path, path[1:])):
                normal = Vector((a.y - b.y, b.x - a.x)).normalized()
                ra = normal * (0.469 if k else 0.362)
                rb = normal * (0.538 if k < len(path) - 2 else 0.297)
                tip = (b - a).normalized() * 0.214
                plate = [(u + p.x * pitch * 0.081, z + p.y * height * 0.055)
                         for p in (a - ra - tip, b - rb + tip, b + rb + tip, a + ra - tip)]
                # Overlapping strokes must not share their front face.
                depth += 0.0019
                if web:
                    paint.solid([(px, y - depth, pz) for px, pz in plate], [(0, 1, 2, 3)])
                else:
                    upright(paint, 0, plate, y - depth, y - 0.074)
    if not web:
        for s in SIGNS:
            dx = x + s * width * 0.356
            slab(rim, dx, y + 0.028, 0.27, 0.368, z - height * 0.563, z - height * 0.469)
            for i in range(26):
                v = x + (i / 25 - 0.5) * (width - 0.231)
                h = z + s * (height * 0.5 - 0.089)
                paint.beam((v - 0.063, y - 0.077, h), (v + 0.019, y - 0.077, h + 0.049), 0.036)


def boards(site, web):
    post = site.part("题额 · 挂架", "qcScreen")
    slab(post, 0, -9.967, 1.239, 2.011, UP - 2.269, UP - 0.194)
    tablet(site, web, "大雄寶殿", (0, -11.042, UP - 1.791), 1.496, 2.815,
           face="plaqueInk", trim="bronze", vertical=True)
    tablet(site, web, "慈航普渡", (0, -12.362, FLOOR + 5.103), 5.461, 1.926, side=2)
    tablet(site, web, "名甲海內", (6.172, -12.339, FLOOR + 5.131), 4.692, 1.871)
    cursive(site, web, 0, -12.312, FLOOR + 5.131, 5.815, 2.031, CENTRE)
    cursive(site, web, -6.172, -12.319, FLOOR + 5.131, 4.692, 1.871, WESTERN)
    for s in SIGNS:
        slab(post, s * 3.477, -10.734, 0.283, 0.133, FLOOR + 0.517, FLOOR + 3.789)
        for j in range(2):
            xx = s * (1.725 + j * 4.012)
            slab(post, xx, -11.516, 0.243, 1.592, FLOOR + 5.985, FLOOR + 6.391)
        slab(post, s * 1.671, 11.509, 0.25, 1.581, FLOOR + 5.873, FLOOR + 6.356)


def build(web=False):
    site = Assembly("宝通寺大雄宝殿")
    foundation("宝通寺", 32.622, 36.131, y=-4.151)
    foundation("宝通寺前阶", 6.993, 4.5935, y=-24.51325)
    retaining_wall(site, web)
    balusters(web)
    dragon_panel(site, web)
    facade(site, web)
    painted_bands(web)
    palace_roof(site, web)
    boards(site, web)
    return site.finish()
