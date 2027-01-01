"""武汉大学行政楼 · 原工学院，九一二操场南端。

The north entrance, paired cupolas and the roof lantern provide three
registration levels on the Tripo hall. Its shallow shell is extended to
the courtyard plan and the four departmental buildings shown on the
aerial. The remote figures and the lower sports ground do not belong to
the building. Local zero is the centre of the main hall at street grade.
"""

from math import cos, pi, sin, tau

from mathutils import Vector

from courtyard import casements, foundation, opening, pane, repeat
from gardens import Assembly, elevation_prism, flight, loft, rails, slab
from mesh import placement
from roofwork import gable_roof, moulding, strip, xieshan
from tower import raised_inscription, upright


REFERENCE = (118.24, -90, (-2.656, 0.862, -10.138))
DIRECTION = (-0.561, -1, 0.432)
BACKDROP = (0.732, 0.724, 0.652, 1)
SUN = (0.514, 0.826, -1)
EXPOSURE = -0.166
DETAILS = (
    ("north", "工学院 · 双穹小楼和北立面", (0, -12, 14.53), (0.08, -1, 0.046), 57.6),
    ("lantern", "玻璃明顶 · 四角水斗", (0, 0, 21.582), (-0.583, -1, 0.591), 47.4),
)

SIGNS = (-1, 1)
QUARTERS = (0, pi / 2, pi, -pi / 2)
DECK = 3.387
FRONT = -14.8
MAIN = 14.577
ANNEX = 34.49


def octagon(part, profiles):
    """Square courses with clipped corners. Their chamfers grow towards the parapet."""
    rings = []
    for w, d, cut, z in profiles:
        rings.append([(x, y, z) for x, y in (
            (-w + cut, -d), (w - cut, -d), (w, -d + cut), (w, d - cut),
            (w - cut, d), (-w + cut, d), (-w, d - cut), (-w, -d + cut))])
    loft(part, rings)


def entrance_terrace(site, web):
    foundation(site.name, 86.16, 59.841, y=4.574, stone="granite")
    stone = site.part("台基 · 毛石", "cityBrick")
    lid = site.part("台基 · 铺石", "paleGranite")
    steps = site.part("双跑 · 踏步", "granite")
    posts = site.part("双跑 · 栏杆", "enamelWhite")
    door = site.part("门洞 · 内门", "qcScreen")
    for s in SIGNS:
        slab(stone, s * 25.211, 4.298, 33.31, 55.974, 0.017, DECK - 0.134)
        slab(lid, s * 25.215, 4.321, 33.383, 55.992, DECK - 0.157, DECK)
        slab(stone, s * ANNEX, -24.351, 14.829, 1.468, 0.029, DECK - 0.136)
        slab(lid, s * ANNEX, -24.321, 14.942, 1.619, DECK - 0.153, DECK)
        rails(posts, [(s * 27.078, -23.56, DECK), (s * 27.078, -24.918, DECK),
                      (s * 41.699, -24.918, DECK), (s * 41.699, -23.647, DECK)],
              height=0.972, pitch=2.191, levels=(0.221, 0.79))
        rails(posts, [(s * 14.81, -23.516, DECK), (s * 27.047, -23.516, DECK)],
              height=0.962, pitch=2.118, levels=(0.34, 0.8))
        x = s * 6.592
        flight(steps, x, -23.64, 3.605, 5.548, 0.037, DECK, 17)
        for dx in (-1.837, 1.837):
            u = x + dx
            upright(lid, 1, [(-23.704, 0.058), (-23.704, 0.373), (-18.01, DECK + 0.186),
                             (-18.01, 0.048)], -u - 0.147, -u + 0.147)
            rails(posts, [(u, -23.538, 0.334), (u, -18.094, DECK + 0.164)],
                  height=0.833, pitch=2.848, levels=(0.747,))
    slab(stone, 0, 8.668, 17.169, 47.845, 0.023, DECK - 0.142)
    slab(lid, 0, 8.71, 17.069, 48.053, DECK - 0.164, DECK)
    # A low segmental arch opens to the basement, centred between the two flights.
    curve = [(2.659 * i / 8, 2.583 - 0.532 * (i / 8) ** 2) for i in range(-8, 9)]
    head = [(-4.723, 2.051), *curve, (4.723, 2.051), (4.723, DECK), (-4.723, DECK)]
    elevation_prism(site.part("门洞 · 拱券", "enamelWhite"), head, -18.124, -14.955)
    for s in SIGNS:
        slab(lid, s * 3.691, -16.582, 2.064, 3.085, 0.035, 2.052)
        slab(lid, s * 6.614, -16.593, 3.833, 3.026, 0.038, DECK)
        slab(door, s * 3.661, -18.131, 0.91, 0.066, 0.049, 1.941)
    slab(door, 0, -15.376, 5.368, 0.457, 0.051, 2.604)
    rails(posts, [(-4.627, -18.012, DECK), (4.627, -18.012, DECK)],
          height=1.147, pitch=1.915, levels=(0.269, 0.737))
    if not web:
        for a, b in zip(curve, curve[1:]):
            lid.beam((a[0], -18.18, a[1]), (b[0], -18.18, b[1]), 0.15, 0.197)
        for i in range(-3, 4):
            slab(door, i * 0.679, -15.632, 0.075, 0.086, 0.18, 2.31)


def cupolas(web):
    pair = Assembly("天文台")
    walls = pair.part("穹顶门房 · 石墙", "stone")
    granite = pair.part("穹顶门房 · 基座", "cityShade")
    light = pair.part("穹顶门房 · 压顶", "paleGranite")
    glass = pair.part("穹顶门房 · 窗", "deepGlass")
    bronze = pair.part("穹顶门房 · 铜筋", "deck")
    octagon(granite, [(3.047, 2.674, 0.37, 0.066), (3.038, 2.666, 0.369, DECK + 0.244)])
    octagon(walls, [(2.909, 2.654, 0.296, DECK + 0.219), (2.952, 2.661, 0.292, 8.638)])
    for height, delta in ((DECK + 0.183, 0), (8.546, 0.097), (8.869, 0.154)):
        octagon(light, [(2.971 + delta, 2.692 + delta, 0.482, height),
                        (3.028 + delta, 2.754 + delta, 0.48, height + 0.147)])
    slab(walls, 0, 0, 5.874, 5.192, 8.637, 8.912)
    slab(light, 0, -2.913, 2.513, 1.068, DECK - 0.103, DECK + 0.225)
    slab(granite, 0, -2.688, 1.848, 0.178, DECK + 0.216, 7.121)
    slab(glass, 0, -2.803, 1.524, 0.12, DECK + 0.193, 6.857)
    slab(bronze, 0, -2.872, 0.076, 0.09, DECK + 0.192, 6.858)
    slab(bronze, 0, -2.872, 1.529, 0.09, 6.026, 6.131)
    rails(light, [(-1.07, -2.614, 3.507), (-1.07, -3.344, 3.507), (1.07, -3.344, 3.507),
                  (1.07, -2.614, 3.507)], pitch=2.34, height=0.98, levels=(0.253, 0.854))
    for s in SIGNS:
        slab(glass, s * 0.381, -2.684, 0.334, 0.082, 1.182, 2.778)
        slab(glass, s * 2.941, 0, 0.094, 0.627, 4.707, 5.939)
        if not web:
            slab(light, s * 0.797, -2.954, 0.232, 0.772, 2.981, DECK + 0.023)
            slab(light, s * 0.993, -2.706, 0.196, 0.338, 3.772, 7.242)
    if not web:
        slab(bronze, 0, -3.351, 0.088, 0.091, 3.788, 4.326)
    shell = pair.part("半球 · 铜皮", "steel")

    def dome(t):
        return 2.565 * cos(t), 9.016 + 2.702 * sin(t)

    n = 6 if web else 16
    shell.lathe([dome(pi / 2 * i / n) for i in range(n + 1)], sides=16 if web else 48)
    bronze.lathe([(2.676, 8.958), (2.698, 9.089), (2.552, 9.203)], sides=16 if web else 48)
    if not web:
        for j in range(16):
            a = j * tau / 16
            section = [(r * cos(a), r * sin(a), z) for r, z in (
                dome(t * pi / (2 * n)) for t in range(n + 1))]
            for start, stop in zip(section, section[1:]):
                bronze.beam(start, stop, 0.048)
    repeat(pair, [placement((s * 11.621, -21.051, 0)) for s in SIGNS])

def steel_bays(web):
    """Steel and glass bays project beyond the battered wall, with glazed returns."""
    unit = Assembly("工学院")
    core = unit.part("通窗 · 玻璃", "tvGlass")
    frame = unit.part("通窗 · 钢框", "steel")
    trims = unit.part("通窗 · 压顶", "bridgeSteel")
    skirt = unit.part("通窗 · 窗台墙", "paleGranite")
    slab(skirt, 0, -0.399, 6.284, 1.037, DECK, 5.343)
    slab(core, 0, -0.384, 6.185, 1.026, 5.266, 14.316)
    for k in range(4):
        x = (k - 1.5) * 2.08
        slab(frame, x, -0.928, 0.117, 0.179, 5.25, 14.361)
    for z in (5.307, 7.91, 11.67, 14.299):
        slab(trims, 0, -0.414, 6.383, 1.174, z - 0.074, z + 0.074)
    for i in range(3):
        for j in ((0.5,) if web else (0.25, 0.5, 0.75)):
            x = (i + j - 1.5) * 2.08
            pane(frame, web, x, 9.821, 0.05, 8.995, 0.939, 0.061)
    levels = (6.706, 9.799, 12.964) if web else (
        5.942, 6.741, 7.297, 8.677, 9.36, 10.216, 10.988, 12.299, 12.994, 13.687)
    for z in levels:
        pane(frame, web, 0, z, 6.222, 0.065, 0.953, 0.063)
        if not web:
            for s in SIGNS:
                slab(frame, s * 3.094, -0.41, 0.093, 0.958, z - 0.032, z + 0.032)
    for s in SIGNS:
        slab(frame, s * 3.103, -0.495, 0.079, 0.07, 5.281, 14.34)
    poses = []
    for a in QUARTERS:
        for s in SIGNS:
            u, v = s * 6.519, (FRONT if sin(a) ** 2 < 0.3 else -MAIN)
            poses.append(placement((u * cos(a) - v * sin(a), u * sin(a) + v * cos(a), 0), a))
    repeat(unit, poses)


def door(site, web):
    stone = site.part("北门 · 白麻石", "paleGranite")
    ivory = site.part("北门 · 门框", "enamelWhite")
    glass = site.part("北门 · 高窗", "tvGlass")
    rails_iron = site.part("北门 · 细棂", "steel")
    red = site.part("北门 · 木扇", "oldOchre")
    slab(stone, 0, -15.126, 6.529, 0.932, DECK, 13.661)
    if not web:
        carvings = site.part("北门 · 回纹浮雕", "granite")
        for z in (10.561, 13.348):
            for k in range(-7, 8):
                x = k * 0.405
                path = [(x - 0.194, z + 0.118), (x + 0.132, z + 0.118),
                        (x + 0.132, z - 0.111), (x - 0.115, z - 0.111), (x - 0.115, z + 0.022)]
                for a, b in zip(path, path[1:]):
                    carvings.beam((a[0], -15.6, a[1]), (b[0], -15.6, b[1]), 0.053)
    slab(ivory, 0, -15.568, 5.329, 0.198, 10.846, 13.039)
    raised_inscription(site.part("北门 · 武汉大学", "jhRed"), "学大汉武", 0,
                       -15.67, 12.013, 1.164, 0.001082, 0.029, face_only=web)
    slab(rails_iron, 0, -15.642, 3.65, 0.203, DECK + 0.159, 10.272)
    slab(glass, 0, -15.728, 3.448, 0.102, DECK + 0.159, 10.131)
    slab(red, 0, -15.788, 3.495, 0.099, 3.612, 5.779)
    for s in SIGNS:
        x = s * 2.145
        slab(ivory, x, -15.629, 0.48, 0.522, DECK + 0.109, 10.393)
        slab(stone, x, -15.68, 0.67, 0.597, DECK + 0.174, 3.979)
        slab(rails_iron, s * 0.602, -15.8, 0.09, 0.094, 5.693, 10.228)
        slab(glass, s * 0.856, -15.849, 1.28, 0.06, 4.304, 5.449)
        if not web:
            for dx in (0.634, 1.073):
                slab(red, s * dx, -15.873, 0.056, 0.078, 4.25, 5.496)
    slab(ivory, 0, -15.873, 3.768, 0.167, 5.57, 5.753)
    slab(rails_iron, 0, -15.808, 3.59, 0.119, 7.433, 7.851)
    if not web:
        for k in range(-5, 6):
            a = k * 0.694
            for s in SIGNS:
                x0 = max(-1.689, -2.094 + a)
                x1 = min(1.689, 2.094 + a)
                rails_iron.beam((s * x0, -15.843, 7.89 + x0 - a),
                                 (s * x1, -15.843, 7.89 + x1 - a), 0.046)
    flight(stone, 0, -16.63, 5.018, 0.892, DECK - 0.041, 3.639, 2)


def hall(site, web):
    stone = site.part("正楼 · 斜削石墙", "paleGranite")
    bands = site.part("正楼 · 檐口", "granite")
    octagon(stone, [(MAIN, 14.8, 0.365, DECK - 0.043), (MAIN, 14.8, 1.489, 15.818),
                    (13.714, 13.781, 0.908, 16.714), (13.529, 13.539, 0.73, 17.809)])
    for top, radius in ((4.468, 14.613), (17.338, 13.665), (17.817, 13.695)):
        half, cut = (14.839, 0.488) if top < 10 else (radius + 0.044, 0.831)
        octagon(bands, [(radius, half, cut, top - 0.138), (radius, half, cut, top)])
    steel_bays(web)
    door(site, web)
    gallery = Assembly("工学院")
    wall = gallery.part("顶层 · 廊窗", "tvGlass")
    pier = gallery.part("顶层 · 窗间墙", "stone")
    rail = gallery.part("顶层 · 石栏", "paleGranite")
    for z, y, h, w, n, dx in ((17.795, 11.398, 4.469, 22.706, 7, 0.999),
                              (22.386, 7.854, 2.62, 15.631, 5, 0.665)):
        slab(pier, 0, -y + 0.25, w + 0.098, 0.606, z, z + h)
        for i in range(n):
            x = (i - (n - 1) / 2) * w / n
            b, t = (18.14, 20.873) if n == 7 else (23.302, 24.278)
            pane(wall, web, x, (b + t) / 2, w / n - dx, t - b, y + 0.124, 0.095)
            if not web:
                for j in range(-2, 3):
                    pane(rail, False, x + j * (w / n - dx) / 6,
                         (b + t) / 2, 0.034, t - b, y + 0.148, 0.057)
                pane(rail, False, x, (b + t) / 2, w / n - dx, 0.04, y + 0.149, 0.059)
    slab(stone, 0, 0, 22.56, 22.56, 17.779, 22.157)
    slab(stone, 0, 0, 15.41, 15.41, 22.069, 24.953)
    rails(rail, [(-12.925, -13.11, 17.74), (12.925, -13.11, 17.74)],
          height=1.262, pitch=3.362, width=0.274, levels=(0.234, 0.709))
    if not web:
        for j in range(8):
            x = (j - 3.5) * 3.232
            slab(rail, x, -13.11, 0.153, 0.167, 17.966, 18.576)
            slab(rail, x, -13.11, 0.476, 0.227, 18.419, 18.546)
    repeat(gallery, [placement((0, 0, 0), a) for a in QUARTERS])

def roof_plane(web, upper):
    """One quarter of each square roof. Its grid is clipped to the two hips."""
    unit = Assembly("玻璃明顶")
    tag = "玻璃盖" if upper else "下重檐"
    radius, inner = (9.834, 1.566) if upper else (15.043, 7.648)
    z0, rise = (24.53, 2.757) if upper else (21.633, 1.675)
    skin = unit.part(tag + " · 屋面", "bridgeSteel" if upper else "cobalt")
    frame = unit.part(tag + " · 格架", "tvSteel" if upper else "granite")
    casing = unit.part(tag + " · 连檐", "steel")
    joist = unit.part(tag + " · 檐板", "deck")

    def point(u, t):
        v = radius - t * (radius - inner)
        kick = 0.257 * abs(u / v) ** 5 * (1 - t) ** 3
        return Vector((u, -v, z0 + rise * (0.806 * t + 0.194 * t * t) + kick))

    steps = 3 if web else 12
    divisions = 4 if web else 12
    rows = []
    for j in range(steps + 1):
        t = j / steps
        v = radius * (1 - t) + inner * t
        rows.append([point(i * v / divisions, t) for i in range(-divisions, divisions + 1)])
    ceiling = [[p - Vector((0, 0, 0.221)) for p in row] for row in rows]
    strip(skin, rows)
    strip(joist, ceiling, reverse=True)
    strip(casing, [ceiling[0], rows[0]])
    strip(casing, [rows[-1], ceiling[-1]])
    moulding(frame, [row[0] for row in rows], 0.223, 0.152)

    def cap(x, width, height):
        stop = min((radius - abs(x)) / (radius - inner), 1)
        segments = 2 if web else 7
        line = [point(x, stop * j / segments) for j in range(segments + 1)]
        moulding(frame, line, width, height)

    for j in range(-4 if not upper else -3, 5 if not upper else 4):
        if j:
            cap((abs(j) - 0.5) * 3.222 * (1 if j > 0 else -1), 0.213, 0.161)
    if upper:
        for j in range(1, 6):
            t = j / 6
            v = radius * (1 - t) + inner * t
            row = [point(i * v / divisions, t) for i in range(-divisions, divisions + 1)]
            for a, b in zip(row, row[1:]):
                frame.beam(a, b, 0.061, 0.089)
    if not web:
        thin = unit.part(tag + " · 细格", "steel" if upper else "blueTile")
        n = 21 if upper else 58
        for j in range(1 - n, n):
            x = radius * j / n
            stop = min(1, (radius - abs(x)) / (radius - inner))
            moulding(thin, [point(x, k / 9 * stop) for k in range(10)],
                     0.052 if upper else 0.127, 0.042 if upper else 0.063)
            if not upper:
                joist.beam(point(x, 0) - Vector((0, 0, 0.269)),
                           point(x, min(0.36, stop)) - Vector((0, 0, 0.247)), 0.12, 0.111)
    if not web:
        end = point(-radius, 0)
        casing.beam(end, end + Vector((0, 0, 0.425)), 0.227)
        casing.beam(end + Vector((0, 0, 0.386)), end + Vector((0.373, 0.373, 0.313)), 0.164)
        for j in range(6 if upper else 8):
            t = 0.067 + j * 0.035
            a = point(t * (radius - inner) - radius, t)
            frame.beam(a + Vector((0, 0, 0.097)), a + Vector((0, 0, 0.279)), 0.164)
    if not upper:
        # Each round rain head sits below a corner of the blue eaves.
        head = (-radius, -radius, z0 + 0.177)
        casing.lathe([(0.141, -0.572), (0.426, -0.273), (0.481, -0.211),
                      (0.478, -0.146), (0.329, -0.085)], center=head, sides=8 if web else 24)
        n = 3 if web else 9
        arc = [(-11.29 - 3.742 * i / n, -11.29 - 3.742 * i / n,
                18.213 + 3.375 * (1 - (1 - i / n) ** 2)) for i in range(n + 1)]
        for a, b in zip(arc, arc[1:]):
            casing.beam(a, b, 0.122)
    repeat(unit, [placement((0, 0, 0), a) for a in QUARTERS])


def crown(site, web):
    roof_plane(web, False)
    roof_plane(web, True)
    sill = site.part("宝顶 · 承台", "steel")
    jars = site.part("宝顶 · 四叠陶缶", "glaze")
    slab(sill, 0, 0, 3.223, 3.223, 26.894, 27.598)
    slab(site.part("宝顶 · 线脚", "paleGranite"), 0, 0, 3.363, 3.363, 27.531, 27.659)
    for j in range(4):
        z, r = 27.64 + j * 0.528, 1.294 - 0.101 * j
        jars.lathe([(0.985 * r, z - 0.028), (r, z + 0.117), (0.844 * r, z + 0.543)], sides=12 if web else 36)
        sill.lathe([(r, z + 0.057), (1.048 * r, z + 0.127), (0.94 * r, z + 0.162)],
                   sides=12 if web else 36)
    jars.lathe([(0.861, 29.737), (0.572, 30.081), (0.201, 30.221), (0, 30.387)],
               sides=12 if web else 36)


def wings(site, web):
    """Four department houses, ridges north–south, linked along the southern edge."""
    wing = Assembly("四系配楼")
    walls = wing.part("附楼 · 墙", "paleGranite")
    cornice = wing.part("附楼 · 压石", "granite")
    sash = wing.part("附楼 · 窗", "wtGlass")
    stiles = wing.part("附楼 · 窗棂", "wtSash")
    door_leaf = wing.part("附楼 · 门", "oldOchre")
    slab(walls, 0, 0, 23.122, 14.605, DECK - 0.012, 10.855)
    for z in (4.01, 8.834, 10.378):
        slab(cornice, 0, 0, 23.399, 14.866, z - 0.14, z + 0.146)
    for s in SIGNS:
        for j in range(-3, 4):
            x = j * 3.178
            slab(sash, x, s * 7.291, 1.559, 0.172, 4.738, 7.911)
            slab(sash, x, s * 7.305, 1.559, 0.175, 9.107, 10.069)
            if not web:
                for dx in (-0.274, 0.274):
                    slab(stiles, x + dx, s * 7.399, 0.077, 0.133, 4.748, 7.902)
                slab(stiles, x, s * 7.399, 1.566, 0.101, 6.926, 7.031)
                slab(cornice, x, s * 7.39, 1.828, 0.346, 4.591, 4.754)
        slab(door_leaf, s * 11.567, 0, 0.214, 2.417, DECK, 7.772)
        slab(sash, s * 11.674, 0, 0.113, 2.014, 5.298, 7.347)
        slab(stiles, s * 11.633, 0, 0.177, 2.465, 7.324, 7.711)
        slab(door_leaf, s * 11.731, 0, 0.102, 0.145, DECK + 0.036, 7.424)
        slab(door_leaf, s * 11.733, 0, 0.096, 2.298, 6.234, 6.413)
        slab(cornice, s * 11.754, 0, 0.487, 2.878, DECK, DECK + 0.156)
        # The dark triangular louvre sits in the recess under each gable.
        upright(sash, 1, [(-4.201, 11.95), (4.201, 11.95), (0, 13.325)],
                -s * 9.481 - 0.057, -s * 9.481 + 0.057)
        for i in range(-3 if web else -6, 4 if web else 7):
            y = i * (1.043 if web else 0.589)
            slab(stiles, s * 9.559, y, 0.114, 0.081, 11.909, 13.37 - abs(y) * 0.331)
        slab(stiles, s * 9.564, 0, 0.103, 5.833, 12.311, 12.405)
        slab(cornice, s * 9.662, 0, 0.44, 0.457, 13.457, 14.084)
        if not web:
            for j in SIGNS:
                slab(cornice, s * 11.619, j * 1.328, 0.163, 0.193, DECK, 7.762)
                for m in (0.342, 0.683):
                    slab(door_leaf, s * 11.748, j * m, 0.086, 0.068, 5.313, 7.323)
            for side in SIGNS:
                slab(cornice, s * 9.493, side * 5.17, 0.447, 0.435, 11.836, 12.527)
        for y in (-4.281, 4.281):
            slab(sash, s * 11.615, y, 0.206, 1.578, 4.57, 7.713)
            if not web:
                slab(stiles, s * 11.726, y, 0.111, 0.069, 4.557, 7.722)
                slab(stiles, s * 11.726, y, 0.116, 1.595, 6.852, 6.927)
    xieshan(wing, "配楼", web, 0, 0, 10.619, (25.558, 16.885), (19.359, 10.413),
            3.018, 0.399, tile="patina", ridge="granite", fascia="steel", soffit="stone",
            thickness=0.241, compact=True)
    repeat(wing, [placement((s * ANNEX, y, 0), pi / 2) for s in SIGNS for y in (-11.95, 19.912)])

    slab(site.part("后廊 · 粉墙", "stone"), 0, 24.713, 54.438, 14.458, DECK - 0.024, 8.395)
    slab(site.part("后廊 · 过厅", "stone"), 0, 16.114, 25.624, 2.989, DECK - 0.017, 8.688)
    for y in (21.062, 28.368):
        gable_roof(site, "后廊", web, 0, y, 8.328, 54.784, 7.739, 1.189,
                   tile="patina", ridge="granite", gable="stone")
    slab(site.part("后廊 · 平台", "granite"), 0, 16.168, 25.932, 3.18, 8.524, 8.853)
    casements("后廊", web,
              [opening(i * 3.021, y, 6.226, 2.202, 2.731, angle)
               for y, angle in ((17.49, 0), (31.943, pi))
               for i in range(-8, 9) if angle or abs(i) >= 5], sill=None)


def build(web=False):
    site = Assembly("行政楼")
    entrance_terrace(site, web)
    cupolas(web)
    hall(site, web)
    crown(site, web)
    wings(site, web)
    return site.finish()
