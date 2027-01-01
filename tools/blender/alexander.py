"""圣亚历山大东正教堂 · Post-restoration church, entrance on the northwest.

The Tripo scene includes a neighbouring building. Align the paired windows
and the front cross, then extend the narthex to the measured octagon of OSM
way 1031631415. The drum and both crosses follow 2015 and 2019 photographs.
"""
from math import cos, pi, sin, sqrt, tan, tau

from civic import _disc, _section
from gardens import Assembly, flight, loft, slab
from hankou_facades import Repeat, panel, terrain
from mesh import placement

REFERENCE = (21.15, -90, (3.26, -2.87, -.13))
DIRECTION = (-.426, -1, .228)
SUN = (.78, .57, -1)
DETAILS = (
    ("porch", "西北门 · 双拱窗和圆形气窗", (0, -9.42, 5.74), (-.34, -1, .11), 12.6),
    ("dome", "采光鼓座 · 八面拱窗与金色洋葱顶", (0, 2.86, 14.46), (.46, -1, .29), 13.9),
)

CENTER = 2.86
APOTHEM = 6.847
HALF = APOTHEM * tan(pi / 8)
FRONT = -9.91
LOCAL = (0, 0, 0)
SIGNS = (-1, 1)


def octagon(r):
    t = r * tan(pi / 8)
    return [(-t, CENTER - r), (t, CENTER - r), (r, CENTER - t), (r, CENTER + t),
            (t, CENTER + r), (-t, CENTER + r), (-r, CENTER + t), (-r, CENTER - t)]


def arc(x, spring, r, rise, count, point=0):
    """Round head with the short cusp of the outer keel moulding."""
    return [(x + r * cos(i * pi / count),
             spring + rise * sin(i * pi / count) + point * (1 - abs(cos(i * pi / count))) ** 3)
            for i in range(count + 1)]


def band(part, web, x, spring, radius, rise, width, face, depth=.19, peak=0):
    count = 10 if web else 36
    outside = arc(x, spring, radius + width, rise + width, count, peak)
    inside = arc(x, spring, radius, rise, count)
    _section(part, *LOCAL, [*outside, *reversed(inside)], face, face + depth)


def arch(part, web, x, z, w, height, head, face, back):
    line = arc(x, z + height - head, w / 2, head, 8 if web else 24)
    _section(part, *LOCAL, [(x - w / 2, z), (x + w / 2, z), *line], face, back)


def opening(unit, web, x, sill, w, h, rise, *, door=None, grating=False):
    light = unit.part("白灰线脚", "enamelWhite")
    frame = unit.part("木门窗", "qcScreen")
    pane = unit.part("窗玻璃", "deepGlass")
    spring = sill + h - rise
    fill = unit.part("门扇", door) if door else pane
    arch(fill, web, x, sill, w, h, rise, -.036, .04)
    band(light, web, x, spring, w / 2, rise, .118, -.202, .225, .162 if grating else .016)
    for side in SIGNS:
        slab(light, x + side * (w + .117) / 2, -.091, .118, .222, sill, spring)
    if door:
        panel(frame, x, sill + h * .493, .036, h * .983, .04, .061, web)
        for t in (.49, .82):
            panel(frame, x, sill + t * (h - rise), w, .046, .044, .056, web)
        if not web:
            handle = unit.part("门把", "bronze")
            for s in SIGNS:
                for f in (.11, .394):
                    panel(frame, x + w * s * f, sill + .402 * h, .034, .74 * h, .031, .061, False)
                u = x + s * .112
                panel(handle, u, sill + 1.12, .041, .29, .031, .094, False)
                for end in SIGNS:
                    panel(handle, u, sill + 1.12 + end * .115, .034, .041, .059, .079, False)
        return
    panel(light, x, sill - .065, w + .194, .13, .22, .184, web)
    for i in range(-2 if grating else -1, 3 if grating else 2):
        dx = i * w * (.16 if grating else .292)
        high = spring + rise * sqrt(1 - 4 * (dx / w) ** 2)
        panel(frame, x + dx, (high + sill) / 2, .033, high - sill, .031, .072, web)
    for t in (.32, .69, 1):
        panel(frame, x, sill + (spring - sill) * t, w, .035, .035, .076, web)
    if not web:
        for t in (.125, .25, .375, .625, .75, .875):
            frame.beam((x, -.062, spring), (x + .5 * w * cos(t * pi), -.061, spring + rise * sin(t * pi)), .019)


def vault(site, web):
    # The eight radial barrel vaults meet on mitres, with no flat lid behind
    # their scalloped stone gables. The upper ring is recessed into the drum.
    copper = site.part("八角堂 · 放射拱顶", "patina")
    rim = site.part("八角堂 · 铜瓦咬口", "glaze")
    count = 14 if web else 36
    for j in range(8):
        angle = j * pi / 4
        c, s = cos(angle), sin(angle)

        def point(i, apothem, dz=0):
            x = -apothem * tan(pi / 8) * cos(i * pi / count)
            z = 6.745 + sqrt(max(0, HALF ** 2 - x ** 2))
            return x * c + apothem * s, CENTER + x * s - apothem * c, z + dz

        rings = [[point(i, d) for i in range(count + 1)] for d in (APOTHEM, 5.21, 2.598)]
        pts = [p for ring in rings for p in ring]
        faces = []
        n = count + 1
        for k in range(len(rings) - 1):
            for i in range(count):
                a = k * n + i
                faces.append((a, a + 1, a + n + 1, a + n))
        copper.solid(pts, faces)
        if not web:
            for i in range(0, count, 3):
                for a, b in ((APOTHEM, 5.21), (5.21, 2.79)):
                    rim.beam(point(i, a, .018), point(i, b, .018), .037)


def nave(site, web):
    for key, mat, r, low, high in (
        ("勒脚", "granite", APOTHEM + .08, .029, 1.53),
        ("白墙", "plaster", APOTHEM, 1.53, 6.75),
        ("腰线", "paleGranite", APOTHEM + .135, 2.79, 2.933),
    ):
        site.part("八角堂 · " + key, mat).prism(octagon(r), low, high)
    side = Repeat("八角堂 · 侧窗")
    cream = side.part("弧墙", "plaster")
    stone = side.part("券面", "paleGranite")
    trim = side.part("线脚", "enamelWhite")
    curve = arc(0, 6.74, HALF, HALF, 14 if web else 36)
    _section(cream, *LOCAL, [(-HALF, 6.69), (HALF, 6.69), *curve], -.034, .275)
    band(stone, web, 0, 6.745, HALF - .28, HALF - .28, .31, -.236, .31, .27)
    band(trim, web, 0, 6.745, HALF - .68, HALF - .68, .13, -.157, .186)
    opening(side, web, 0, 4.85, 1.235, 2.97, .74, grating=True)
    for s in SIGNS:
        x = s * (HALF - .317)
        slab(cream, x, -.061, .58, .251, 1.48, 6.706)
        for z, h in ((2.76, .18), (6.58, .19), (6.773, .09)):
            slab(stone, x, -.105, .716, .3, z, z + h)
        panel(trim, .811 * s, 3.853, .074, 1.42, .089, .063, web)
    for z in (3.17, 4.542):
        panel(trim, 0, z, 1.68, .068, .08, .068, web)
    side.poses = [placement((APOTHEM * sin(i * pi / 4), CENTER - APOTHEM * cos(i * pi / 4), 0), i * pi / 4)
                  for i in range(1, 8)]
    side.link()
    vault(site, web)

def porch(site, web):
    # The entry is a cross vault. Each side retains its own arch and door.
    back = CENTER - APOTHEM
    middle, half = (FRONT + back) / 2, (back - FRONT) / 2
    base = site.part("门廊 · 石台", "granite")
    white = site.part("门廊 · 白墙", "plaster")
    stone = site.part("门廊 · 花岗石", "paleGranite")
    tile = site.part("门廊 · 绿铜皮", "patina")
    for plate, z, top, d in ((base, .024, 1.53, .073), (white, 1.53, 6.84, 0)):
        slab(plate, 0, middle, HALF * 2 + d, 2 * half, z, top)
    # The diagonal ridge splits the crossing barrels into four sectors. End
    # each panel exactly on that line so no copper passes through a window.
    count = 16 if web else 36
    for j in range(4):
        angle = pi / 2 * j
        r, d = (HALF, half) if j % 2 == 0 else (half, HALF)
        curve = arc(0, 6.83, r, 2.826, count)
        _section(white, 0, middle, angle, [(-r, 6.81), (r, 6.81), *curve], -d, -.251)
        vertices, faces = [], []
        for i, (x, z) in enumerate(arc(0, 6.83, r, 2.881, count)):
            points = [(cos(angle) * x + sin(angle) * v, middle + sin(angle) * x - cos(angle) * v, z)
                      for v in (d, d * abs(x / r))]
            k = len(vertices)
            vertices.extend(points[:1] if i in (0, count) else points)
            if i == 1:
                faces.append((0, k + 1, k))
            elif i == count:
                faces.append((k - 2, k - 1, k))
            elif i:
                faces.append((k - 2, k - 1, k + 1, k))
            if not web and i % 3 == 0 and i not in (0, count):
                tile.beam(*points, .035)
        tile.solid(vertices, faces)

    def gable(unit, r, peak):
        relief = unit.part("石券", "paleGranite")
        band(relief, web, 0, 6.84, r - .233, 2.651, .277, -.31, .409, peak)
        band(unit.part("石膏线", "enamelWhite"), web, 0, 6.84, r - .658, 2.257,
             .152, -.183, .204)
        for s in SIGNS:
            x = s * (r - .477)
            slab(unit.part("墩脚", "granite"), x, -.083, .934, .266, .033, 1.545)
            slab(unit.part("墩柱", "plaster"), x, -.081, .893, .234, 1.532, 6.758)
            for z, dz, w in ((2.753, .125, 1), (2.88, .101, 1.081), (6.602, .153, 1),
                             (6.744, .128, 1.12)):
                slab(relief, x, -.169, w, .347, z, z + dz)

    side = Repeat("门廊 · 两侧")
    gable(side, half, .24)
    opening(side, web, 0, 4.977, 1.252, 2.737, .641)
    opening(side, web, 0, 1.085, 1.41, 2.567, .64, door="qcScreen")
    slab(side.part("侧门石坪", "granite"), 0, -.721, 4.856, 1.481, .024, 1.087)
    flight(side.part("侧阶", "granite"), 0, -3.51, 1.894, 2.085, .026, 1.087, 7)
    side.poses = [placement((s * HALF, middle, 0), s * pi / 2) for s in SIGNS]
    side.link()
    facade = Repeat("门廊 · 正门")
    gable(facade, HALF, 0)
    frame = facade.part("浮雕", "enamelWhite")
    grille = facade.part("圆窗", "steel")
    opening(facade, web, 0, 1.084, 1.68, 2.969, .825, door="chuLacquer")
    for s in SIGNS:
        opening(facade, web, s * .629, 5.295, 1.01, 2.198, .51)
        for z in (4.471, 4.956):
            panel(frame, s * .712, z, 1.15, .053, .097, .064, web)
        for x in (.147, 1.27):
            panel(frame, s * x, 4.709, .051, .494, .097, .064, web)
    band(facade.part("内眉", "jhTrim"), web, 0, 6.879, 1.387, 1.452, .089, -.127, .164)
    _disc(frame, LOCAL, 0, 7.961, .322, -.091, .019, 16 if web else 36)
    _disc(grille, LOCAL, 0, 7.961, .219, -.103, -.079, 14 if web else 28)
    if not web:
        for i in range(-2, 3):
            a = .066 * i
            width = 2 * sqrt(.216 ** 2 - a * a)
            panel(frame, a, 7.961, .017, width, .021, .119, False)
            panel(frame, 0, 7.961 + a, width, .017, .021, .121, False)
    facade.poses = [placement((0, FRONT, 0))]
    facade.link()

    slab(base, 0, FRONT - .582, 6.224, 1.397, .032, 1.087)
    flight(base, 0, FRONT - 3.438, 4.704, 2.166, .028, 1.087, 7)
    for s in SIGNS:
        x = s * 2.715
        slab(base, x, FRONT - 1.833, .726, 3.375, .027, 1.297)
        slab(stone, x, FRONT - 1.833, .761, 3.405, 1.297, 1.399)
        slab(base, x, FRONT - 1.839, .784, 3.417, .044, .234)
        if not web:
            for z in (.523, .874, 1.24):
                slab(stone, x, FRONT - 3.529, .73, .024, z, z + .018)
    pillar = [(-.441, 9.35), (.441, 9.35), (.441, 10.342), (0, 10.741), (-.441, 10.342)]
    _section(stone, 0, FRONT, 0, pillar, -.197, .351)
    _section(base, 0, FRONT, 0, [(x * .62, 9.56 + (z - 9.35) * .672) for x, z in pillar], -.208, -.191)
    cross(site, web, 0, FRONT + .07, 10.658, 1.81, False)


def cross(site, web, x, y, bottom, height, upper):
    metal = site.part("十字架 · 鎏金", "plaqueGold")
    width, arm = .058 * height, .311 * height
    slab(metal, x, y, width, width, bottom - .049, bottom + height)
    z = bottom + height * .676
    metal.box((x, y, z), (arm * 2, width * 1.02, width))
    if upper:
        metal.beam((x - .152 * height, y, bottom + .408 * height),
                   (x + .152 * height, y, bottom + .228 * height), .84 * width)
    for u, v in ((0, bottom + height), (arm, z), (-arm, z)):
        metal.lathe([(.029, -width), (width, -.31 * width), (width, .31 * width), (.029, width)],
                    center=(x + u, y, v), sides=8 if web else 16)


def lantern(site, web):
    # The octagonal drum sits above the spring of each vault. Its ogee heads
    # overlap the folded green cap, which terminates under one gilded bulb.
    r = 2.896
    t = r * tan(pi / 8)
    barrel = site.part("鼓座 · 八边形", "plaster")
    ashlar = site.part("鼓座 · 水平线脚", "paleGranite")
    barrel.prism(octagon(r), 8.718, 13.274)
    for z, w, h in ((9.894, .132, .177), (10.071, .06, .12)):
        ashlar.prism(octagon(r + w), z, z + h)
    light = Repeat("鼓座 · 采光窗")
    pier = light.part("墙垛", "plaster")
    trim = light.part("尖拱", "paleGranite")
    _section(pier, *LOCAL, [(-t, 12.466), (t, 12.466), *arc(0, 12.537, t, 1.158, 12, .249)], -.02, .442)
    band(trim, web, 0, 12.537, t - .152, 1.034, .183, -.148, .216, .225)
    opening(light, web, 0, 10.608, 1.298, 2.599, .664, grating=True)
    for s in SIGNS:
        slab(pier, s * (t - .204), -.04, .367, .182, 10.039, 12.474)
        slab(trim, s * (t - .211), -.069, .421, .205, 12.394, 12.556)
    light.poses = [placement((r * sin(i * pi / 4), CENTER - r * cos(i * pi / 4), 0), i * pi / 4)
                   for i in range(8)]
    light.link()
    cap = site.part("穹顶 · 铜皮", "patina")
    rib = site.part("穹顶 · 折边", "glaze")
    loft(cap, [[(x, y, z) for x, y in octagon(radius)] for radius, z in
               ((2.846, 13.073), (2.846, 13.241), (.491, 15.823))])
    for a, b in zip(octagon(2.846), octagon(.491)):
        rib.beam((*a, 13.271), (*b, 15.852), .069)
    gold = site.part("穹顶 · 洋葱顶", "plaqueGold")
    neck = site.part("穹顶 · 颈箍", "bronze")
    profile = [(.494, 15.751), (.494, 16.136), (.618, 16.398), (.852, 16.847), (.914, 17.165),
               (.883, 17.429), (.782, 17.647), (.632, 17.803), (.213, 18.014), (.115, 18.11)]
    gold.lathe(profile, center=(0, CENTER, 0), sides=20 if web else 48)
    for z in (15.823, 16.125, 18.075):
        neck.cylinder(0, CENTER, z, z + .088, .542 if z < 17 else .141, 12 if web else 36)
    if not web:
        for i in range(12):
            a = i * tau / 12
            line = [(r * cos(a), CENTER + r * sin(a), z) for r, z in profile]
            for p, q in zip(line, line[1:]):
                neck.beam(p, q, .024)
    cross(site, web, 0, CENTER, 18.123, 1.812, True)


def build(web=False):
    site = Assembly("汉口圣亚历山大东正教堂")
    terrace = [(3.201, FRONT - 3.628), (3.201, FRONT - 1.37), (4.439, FRONT - 1.37),
               (4.439, -8.036), (6.49, -8.036), (6.49, -5.872), (4.439, -5.872),
               (4.439, -4.416), (3.201, -4.416), (3.201, CENTER - APOTHEM)]
    terrain("鄱阳街 · 堂前石坪", [*terrace, *octagon(APOTHEM + .21)[2:],
                            *((-x, y) for x, y in reversed(terrace))])
    nave(site, web)
    porch(site, web)
    lantern(site, web)
    return site.finish()
