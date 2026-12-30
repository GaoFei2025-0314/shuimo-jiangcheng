"""上海路天主堂 · St Joseph's, southwest elevation and remaining west belfry.

Use the published 26 × 40 m church, 14 m nave and 22 m cross. The plan
follows the church portion of OSM way 1031085743, excluding the neighbouring
diocesan offices. Align Tripo's central door and recover the rounded roofs,
rear apse and single surviving tower from the 2024 elevated view and plan.
"""
from math import atan2, cos, pi, sin, sqrt, tau

from civic import _disc, _section
from gardens import Assembly, flight, loft, slab
from hankou_facades import Repeat, casement, panel, terrain
from mesh import placement
from tower import raised_inscription

REFERENCE = (42.41, -90, (-2.373, -6.181, -.48))
DIRECTION = (-.381, -1, .288)
SUN = (.75, .77, -1)
DETAILS = (
    ("niches", "上海路 · 花窗与双龛", (0, -20.22, 13.281), (.118, -1, .08), 16.666),
    ("transept", "后堂 · 圆钟塔和半圆耳堂", (-4.89, 8.13, 10.63), (-1, .637, .475), 39.3),
)
F = -20.03
LEVEL = 1.257
SIGNS = (-1, 1)
LOCAL = (0, 0, 0)


def semicircle(x, z, r, n):
    return [(x + r * cos(i * pi / n), z + r * sin(i * pi / n)) for i in range(n + 1)]


def pediment(unit, name, x, y, z, half, rise, w, *, return_depth=0):
    stone = unit.part(name + " · 三角楣", "qcSlate")
    light = unit.part(name + " · 灰泥", "granite" if name == "山花" else "plaster")
    _section(light, x, y, 0, [(-half, z), (half, z), (0, z + rise)], -.012, w + return_depth)
    seat = y + return_depth / 2
    for s in SIGNS:
        stone.beam((x + half * s, y, z), (x, y, z + rise), w)
        stone.beam((x + half * s, y + .017, z - .47 * w), (x, y + .017, z + rise - .47 * w), .82 * w)
        if w < .3:
            sx = x + s * (half - .32)
            slab(stone, sx, seat + .026, .149, .18 + return_depth, z - .471, z)
            slab(stone, sx, seat + .026, .21, .19 + return_depth, z - .167, z)
    slab(stone, x, seat, half * 2 + w * .43, w * 1.34 + return_depth, z - w * .824, z + w * .215)


def aperture(unit, x, y, z, w, height, web, curved=False, mat="chuLacquer"):
    """Recessed timber panel with upper fanlight on the arched bays."""
    arch = w / 2 if curved else 0
    trim = unit.part("门套", "granite")
    wood = unit.part("板扇", mat)
    edge = unit.part("压条", "qcScreen")
    spring = z + height - arch
    for s in SIGNS:
        slab(trim, x + s * (w / 2 + .077), y - .118, .154, .26, z, spring)
    if curved:
        count = 10 if web else 24
        inner = semicircle(x, spring, arch, count)
        outer = semicircle(x, spring, arch + .157, count)
        _section(trim, 0, y, 0, [*outer, *reversed(inner)], -.235, .035)
        _section(unit.part("琥珀气窗", "bronze"), 0, y, 0, inner, -.076, .028)
        for i in range(1, 6):
            a = i * pi / 6
            edge.beam((x, y - .102, spring), (x + arch * cos(a), y - .102, spring + arch * sin(a)), .042)
    else:
        slab(trim, x, y - .118, w + .306, .26, spring, spring + .16)
    slab(wood, x, y - .026, w, .123, z, spring)
    slab(edge, x, y - .09, .048, .051, z, spring)
    for t in (0, .532, 1):
        level = z + t * (spring - z)
        slab(edge, x, y - .086, w, .051, level - .031, level + .031)
    if not web:
        for j in range(4):
            low = z + j * (spring - z) / 4 + .147
            high = z + (j + 1) * (spring - z) / 4 - .147
            for s in SIGNS:
                center = x + w * s / 4
                radius = w / 4 - .113
                for p in SIGNS:
                    slab(wood, center + radius * p, y - .097, .047, .064, low, high)
                for v in (low, high):
                    slab(wood, center, y - .096, 2 * radius, .063, v - .024, v + .024)


def doors(site, web):
    facing = site.part("正门 · 墙墩", "paleGranite")
    recess = site.part("正门 · 灰脚", "granite")
    floor = site.part("门阶 · 石坪", "stone")
    slab(floor, 0, F - 1.182, 25.62, 2.561, .032, LEVEL)
    flight(floor, 0, F - 4.714, 25.52, 2.259, .031, LEVEL, 7)
    for j in range(7):
        y = F - 4.708 + j * .322
        high = .031 + (LEVEL - .031) * (j + 1) / 7
        slab(recess, 0, y, 25.54, .079, high - .042, high)
    if not web:
        for j in range(-12, 13):
            slab(recess, j, F - 1.496, .016, 1.924, LEVEL, LEVEL + .004)
        for d in (1.108, 1.745):
            slab(recess, 0, F - d, 25.598, .016, LEVEL, LEVEL + .004)
    for x in (-9.88, 9.88, 0):
        slab(recess, x, F - .526, 3.163 if x == 0 else 2.271, 1.004, LEVEL, LEVEL + .125)
    pediment(site, "中门", 0, F - .693, 6.29, 2.181, .914, .154)
    aperture(site, 0, F - .214, LEVEL + .122, 2.703, 4.539, web)
    amber = site.part("正门 · 灯罩", "plaqueGold")
    frame = site.part("正门 · 灯架", "ink")
    for s in SIGNS:
        x = 1.671 * s
        slab(facing, x, F - .406, .431, .449, LEVEL, 6.28)
        slab(recess, x, F - .454, .539, .489, LEVEL, 1.721)
        slab(recess, x, F - .447, .532, .486, 5.879, 6.123)
        x = 2.221 * s
        frame.box((x, F - .399, 4.111), (.121, .416, .093))
        amber.cylinder(x, F - .581, 3.783, 4.03, .103, 6)
        frame.lathe([(.146, 4.023), (.035, 4.139)], (x, F - .581, 0), sides=6)
        aperture(site, 4.679 * s, F - .204, 2.873, 1.611, 4.139, web, True)
        slab(recess, s * 4.679, F - .351, 2.022, .291, 2.765, 2.883)
        aperture(site, s * 9.88, F, LEVEL + .123, 1.887, 3.392, web)
        unit_fan(site, s * 9.88, web)
        for xx in (3.021, 6.395, 7.438, 12.49):
            depth = .561 if xx < 7 else .355
            for z, high, width, out, part in (
                (.087, 1.593, .984, .113, recess), (1.593, 1.808, 1.023, .15, recess),
                (1.808, 8.011, .823, .071, facing), (8.011, 8.132, .89, .109, recess),
                (8.132, 8.316, 1.112, .158, facing),
            ):
                slab(part, s * xx, F - depth / 2 + .009, width, depth + out, z, high)


def planters(web):
    pot = Repeat("堂前石阶 · 陶盆")
    ware = pot.part("盆座", "oldOchre")
    shrub = pot.part("枝叶", "pineNeedles")
    stem = pot.part("叶尖", "glaze")
    ware.lathe([(.176, 0), (.251, .259), (.269, .298), (.243, .338)], sides=8 if web else 16)
    shrub.lathe([(.079, .312), (.281, .431), (.298, .569), (.191, .792), (.032, .851)],
                sides=7 if web else 16)
    for j in range(6 if web else 24):
        a = j * 2.427
        d = .25 + .092 * cos(j * 1.6)
        stem.beam((.13 * cos(a), .13 * sin(a), .491),
                  (d * cos(a), d * sin(a), .68 + .162 * sin(j * 3.63)), .072 if web else .048)
    for s in SIGNS:
        for x, d, h in ((8.247, 1.393, .84), (6.711, 1.047, 1.33), (4.329, 1.212, 1.081),
                        (2.491, .981, .872), (2.798, 1.911, .851)):
            pot.poses.append(placement((s * x, F - d, LEVEL), x * s, (1, 1, h)))
    pot.link()


def unit_fan(site, x, web):
    trim = site.part("边门 · 气窗石套", "granite")
    frame = site.part("边门 · 叶片", "qcScreen")
    count = 10 if web else 24
    inside = semicircle(x, 6.026, .893, count)
    outside = semicircle(x, 6.026, 1.036, count)
    _section(trim, 0, F, 0, [*outside, *reversed(inside)], -.229, .017)
    _section(site.part("边门 · 琥珀色花窗", "bronze"), 0, F, 0,
             [(x - .89, 5.787), (x + .89, 5.787), *inside], -.075, .011)
    for i in range(1, 6):
        a = pi * i / 6
        frame.beam((x, F - .09, 6.026), (x + .89 * cos(a), F - .09, 6.026 + .89 * sin(a)), .035)
    frame.box((x, F - .078, 6.028), (1.812, .063, .084))
    slab(trim, x, F - .082, 2.1, .312, 5.703, 5.827)


def relief(unit, x, y, low, web, left):
    """Small robed reliefs in the two shallow niches. Left holds a child."""
    body = unit.part("圣像 · 白石", "enamelWhite")
    folds = unit.part("圣像 · 袍褶", "paleGranite")
    n = 8 if web else 16

    def round_form(part, cx, cy, levels):
        loft(part, [[(x + cx + w * cos(i * tau / n), y + cy + d * sin(i * tau / n), low + z)
                     for i in range(n)] for w, d, z in levels])

    def head(dx, dy, z, radius):
        round_form(body, dx, dy, [(radius * r, radius * r * .83, z + radius * h)
                                  for h, r in ((-.94, .39), (0, 1), (.78, .74), (1.05, .21))])

    round_form(body, 0, 0, [(.298, .171, 0), (.242, .14, .682), (.306, .168, 1.117),
                             (.271, .149, 1.425), (.095, .112, 1.513)])
    head(-.061 if left else 0, -.052, 1.606, .151)
    if left:
        head(.163, -.193, 1.459, .123)
        round_form(body, .165, -.194, [(.077, .06, .988), (.128, .099, 1.261), (.093, .058, 1.371)])
    else:
        round_form(body, 0, .032, [(.322, .146, 1.254), (.241, .108, 1.599), (.107, .065, 1.766)])
    for s in SIGNS:
        wrist = (x + (.11 if left else .025) + .036 * s, y - .26, low + (1.078 if left else 1.207))
        elbow = (x + s * .277, y - .115, low + .961)
        body.beam((x + s * .201, y, low + 1.39), elbow, .164)
        body.beam(elbow, wrist, .144)
        if not web:
            head(wrist[0] - x, -.277, wrist[2] - low, .073)
            for i in range(3):
                # Follow the two elliptical sections of the robe.
                a = s * (.071 * i + .056)
                b = a - s * .028 + .041
                hem = y - .167 * sqrt(1 - (a / .291) ** 2)
                waist = y - .153 * sqrt(1 - (b / .272) ** 2)
                folds.beam((x + a, hem, low + .087), (x + b, waist, low + .884), .026)


def window(site, web):
    grey = site.part("花窗 · 石框", "granite")
    bronze = site.part("花窗 · 木框", "qcScreen")
    blue = site.part("花窗 · 钴蓝", "jhDial")
    yellow = site.part("花窗 · 金黄", "plaqueGold")
    opal = site.part("花窗 · 青碧", "tvGlass")
    y = F - .368
    low, high = 10.571, 13.143
    slab(opal, 0, y, 1.758, .213, low, high)
    for s in SIGNS:
        slab(grey, s * .948, y - .009, .156, .405, low, high + .136)
    for z in (low, high):
        slab(grey, 0, y - .049, 2.03, .472, z - .073, z + .073)
    # The corbels straddle the opening and return into the nave wall.
    pediment(site, "花窗", 0, y - .326, high + .334, 1.702, .712, .116, return_depth=.428)
    for x in (-.85, -.292, .292, .85):
        slab(bronze, x, y - .117, .054, .085, low, high)
    for z in (low + .032, 12.083, 12.681, high - .032):
        slab(bronze, 0, y - .118, 1.747, .084, z - .031, z + .031)
    slab(blue, 0, y - .122, .541, .032, low + .053, high - .051)
    slab(blue, 0, y - .131, 1.652, .031, 12.106, 12.657)
    for i in range(5):
        for side in SIGNS:
            p = yellow if i % 2 == 0 else opal
            p.box((side * .201, y - .149, 10.766 + i * .279), (.126, .034, .174))
    for s in SIGNS:
        yellow.box((s * .613, y - .15, 12.38), (.159, .045, .486))
    for i in range(8):
        a = i * pi / 4
        yellow.beam((.079 * cos(a), y - .176, 12.38 + .079 * sin(a)),
                    (.314 * cos(a), y - .176, 12.38 + .271 * sin(a)), .052)
    _disc(opal, (0, y, 0), 0, 12.38, .106, -.219, -.171, 10 if web else 24)

    for s in SIGNS:
        x, r, z = s * 4.617, .576, 12.436
        inside = semicircle(x, z, r, 12 if web else 32)
        outside = semicircle(x, z, r + .141, 12 if web else 32)
        _section(grey, 0, y, 0, [*outside, *reversed(inside)], -.257, .193)
        _section(site.part("壁龛 · 内壁", "stone"), 0, y, 0,
                 [(x - r, low), (x + r, low), *inside], .067, .19)
        for v in SIGNS:
            slab(grey, x + v * (r + .068), y - .032, .141, .451, low, z)
        slab(grey, x, y - .031, 1.463, .459, low - .025, low + .103)
        relief(site, x, y - .012, low + .117, web, s < 0)


def front(site, web):
    white = site.part("山墙 · 石灰面", "paleGranite")
    wall = site.part("山墙 · 浅灰抹面", "stone")
    grey = site.part("山墙 · 压顶", "granite")
    dark = site.part("山墙 · 瓦口", "qcSlate")
    for width, out in ((26.21, .0), (14.019, .231)):
        for low, top, extra, depth, p in (
            (8.238, 8.473, .0, .45, white), (8.473, 8.883, .06, .414, wall),
            (8.883, 9.064, .263, .536, grey), (9.064, 9.267, .365, .675, white),
            (9.267, 9.488, .364, .674, dark), (9.488, 9.749, .109, .441, white),
        ):
            slab(p, 0, F - out - depth / 2 + .012, width + extra, depth, low, top)
    for s in SIGNS:
        for xx in (3.045, 6.437):
            slab(white, s * xx, F - .344, .745, .411, 9.749, 14.434)
            for low, top, width, p in ((9.749, 9.907, 1.037, white), (9.906, 10.067, .917, white),
                                       (14.232, 14.368, .91, grey), (14.361, 14.507, 1.01, white)):
                slab(p, s * xx, F - .353, width, .541, low, top)
        # Scroll walls return from the tall nave to the two lower aisles.
        count = 10 if web else 28
        line = [(s * (6.86 + 5.862 * (1 - cos(i * pi / (2 * count)))),
                 13.688 - 3.357 * sin(i * pi / (2 * count))) for i in range(count + 1)]
        profile = [(s * 6.86, 9.721), (s * 12.722, 9.721), *reversed(line)]
        _section(white, 0, F, 0, profile[::s], -.222, .27)
        band = [(x, z + .129) for x, z in reversed(line)] + [(x, z - .142) for x, z in line]
        _section(grey, 0, F, 0, band[::s], -.373, .312)
        x = 12.709 * s
        slab(grey, x, F, .653, .547, 9.733, 10.301)
        slab(white, x, F, .802, .648, 10.301, 10.469)
        loft(white, [[(x + a * r, F + b * r, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                     for r, z in ((.298, 10.456), (.021, 12.052))])

    for low, top, width, depth, part in (
        (14.455, 14.866, 14.183, .58, white), (14.866, 15.076, 14.443, .69, grey),
        (15.076, 15.33, 14.619, .79, white),
    ):
        slab(part, 0, F - .376, width, depth, low, top)
    pediment(site, "山花", 0, F - .631, 15.419, 7.395, 3.654, .286)
    for s in SIGNS:
        dark.beam((s * 7.361, F - .728, 15.57), (0, F - .728, 19.212), .091)
    slab(dark, 0, F - .632, .237, .307, 18.833, 19.223)
    raised_inscription(site.part("山花 · 天主堂", "enamelWhite"), "天主堂", 0, F - .676, 17.081,
                       .774, .000618, .053, vertical=True, face_only=web)
    slab(white, 0, F - .117, .767, .691, 18.861, 19.828)
    cross = site.part("山花 · 铁十字", "qcScreen")
    for s in SIGNS:
        x = s * .078
        slab(cross, x, F - .18, .066, .082, 19.818, 21.832)
        slab(cross, 0, F - .18, 1.178, .079, 21.213 + x - .033, 21.213 + x + .033)
    for x, z in ((0, 21.858), (-.608, 21.213), (.608, 21.213)):
        _disc(cross, (0, F, 0), x, z, .142, -.231, -.127, 8 if web else 16)


def roof(site, web):
    tile = site.part("正殿 · 红瓦", "redPantile")
    coping = site.part("正殿 · 屋脊", "qcSlate")
    main = site.part("正殿 · 山墙", "stone")
    rib = site.part("正殿 · 瓦垄", "wtTrim")
    gable = [(-7.02, 15.106), (7.02, 15.106), (0, 18.86)]
    _section(main, 0, 0, 0, gable, F - .207, 15.546)
    roofline = [(-7.213, 15.098), (0, 18.783), (7.213, 15.098)]
    _section(tile, 0, 0, 0, [*roofline, *((x, z + .228) for x, z in reversed(roofline))], F - .375, 15.825)
    slab(tile, 0, -2.122, .192, 35.98, 18.973, 19.078)
    for s in SIGNS:
        x = s * 7.192
        slab(coping, x, -2.266, .138, 36.44, 15.092, 15.354)
        shed = [(s * 6.827, 11.965), (s * 13.271, 9.163), (s * 13.271, 9.39), (s * 6.827, 12.204)]
        _section(main, 0, 0, 0, [(s * 6.91, 9.158), (s * 13.013, 9.158),
                                  (s * 13.013, 9.356), (s * 6.91, 12.047)][::s], F + .201, 15.178)
        _section(tile, 0, 0, 0, shed[::s], F + .119, 15.452)
        slab(coping, s * 13.219, -2.12, .171, 35.11, 9.134, 9.387)
        if not web:
            for j in range(137):
                y = F + .256 * j + .18
                rib.beam((0, y, 19.009), (s * 7.17, y, 15.346), .046)
                if y < .701 or y > 10.399:
                    rib.beam((s * 7.01, y, 12.124), (s * 13.199, y, 9.424), .042)
            for j in range(1, 29):
                t = j / 29
                slab(tile, s * 7.196 * t, -2.256, .057, 36.113, 18.982 - 3.683 * t, 19.031 - 3.683 * t)


def transept(site, web):
    # Short hip roofs over the two semicircular returns. Their ridges run
    # into the main roof below the central ridge.
    body = site.part("耳堂 · 圆壁", "paleGranite")
    upper = site.part("耳堂 · 线脚", "stone")
    stone = site.part("耳堂 · 墙柱", "granite")
    tile = site.part("耳堂 · 弧形红瓦", "redPantile")
    trim = site.part("耳堂 · 檐口", "qcSlate")
    yc, xc, r = 5.678, 9.44, 4.585
    n = 12 if web else 32
    for s in SIGNS:
        def outline(radius, start=5.781):
            return [(start * s, yc - radius), *[(s * (xc + radius * sin(i * pi / n)),
                     yc - radius * cos(i * pi / n)) for i in range(n + 1)], (start * s, yc + radius)][::s]
        for width, low, top, part in (
            (r + .106, .022, 1.35, stone), (r, 1.35, 14.714, body),
            (r + .105, 9.436, 9.73, upper), (r + .193, 9.73, 9.977, stone),
            (r + .14, 14.711, 14.911, upper), (r + .243, 14.909, 15.171, upper),
            (r + .321, 15.171, 15.362, trim),
        ):
            part.prism(outline(width), low, top)
        loft(tile, [[(x, y, z) for x, y in outline(radius, 3.216)]
                    for radius, z in ((r + .31, 15.322), (r + .31, 15.401), (.152, 17.458))])
        for j in range(5):
            a = j * pi / 4
            x, y = s * (xc + r * sin(a)), yc - r * cos(a)
            body.box((x, y, 12.331), (.431, .34, 4.699), s * a)
            upper.box((x, y, 14.636), (.571, .432, .203), s * a)
        if not web:
            for j in range(55):
                a = pi * j / 54
                tile.beam((s * (xc + .151 * sin(a)), yc - .151 * cos(a), 17.478),
                          (s * (xc + (r + .294) * sin(a)), yc - (r + .294) * cos(a), 15.434), .037)
            for j in range(1, 12):
                radius = r + .278 - j * .38
                z = 15.401 + .164 * j
                line = outline(radius, 7.057)
                for a, b in zip(line, line[1:]):
                    tile.beam((*a, z), (*b, z), .049)


def belfry(site, web):
    # The right-hand bell tower was lost in 1944. The lower wall uses
    # the radius from the plan, with an approximate cap above the louvres.
    x, y = -11.541, 15.84
    tower = site.part("西塔 · 灰墙", "paleGranite")
    rim = site.part("西塔 · 线脚", "granite")
    fine = site.part("西塔 · 压顶", "stone")
    roof = site.part("西塔 · 瓦顶", "redPantile")
    n = 16 if web else 48
    tower.cylinder(x, y, .043, 18.916, 2.422, n)
    for low, high, r, part in ((.032, 1.442, 2.54, rim), (9.333, 9.711, 2.524, rim),
                               (13.753, 13.986, 2.487, fine), (14.017, 14.39, 2.542, rim),
                               (18.768, 19.063, 2.564, fine), (19.063, 19.219, 2.662, rim)):
        part.cylinder(x, y, low, high, r, n)
    roof.lathe([(2.642, 19.204), (2.65, 19.296), (1.744, 20.081), (.819, 20.578), (.126, 20.714)],
               (x, y, 0), sides=n)
    rim.cylinder(x, y, 20.647, 20.935, .14, 8)
    screen = Repeat("西塔 · 红百叶")
    jamb = screen.part("方柱", "plaster")
    blind = screen.part("百叶", "chuLacquer")
    shadow = screen.part("窗洞", "qcScreen")
    slab(jamb, .917, .104, .293, .296, 14.39, 18.875)
    panel(shadow, 0, 16.53, .741, 2.262, .134, .069, web)
    for i in range(10 if web else 21):
        panel(blind, 0, 15.492 + i * (.227 if web else .103), .669, .158 if web else .071, .091, .096, web)
    for j in range(8):
        a = j * pi / 4
        screen.poses.append(placement((x + 2.419 * sin(a), y - 2.419 * cos(a), 0), a))
    screen.link()


def shell(site, web):
    nave = site.part("教堂 · 中殿", "stone")
    trim = site.part("教堂 · 线脚", "paleGranite")
    base = site.part("教堂 · 石基", "granite")
    tile = site.part("后堂 · 弧瓦", "redPantile")
    slab(base, 0, -2.49, 26.137, 35.072, .021, 1.673)
    slab(nave, 0, -2.428, 26.019, 35.206, 1.673, 9.222)
    slab(nave, 0, -2.344, 14.022, 35.804, .027, 15.147)
    for z, height, width in ((1.573, .179, 26.219), (8.732, .19, 26.266), (9.014, .244, 26.382)):
        slab(trim, 0, -2.343, width, 34.868, z, z + height)
    for s in SIGNS:
        slab(trim, 7.032 * s, -2.268, .19, 35.97, 14.712, 15.177)
    count = 14 if web else 32
    apse = [(7.009 * cos(i * pi / count), 15.087 + 4.886 * sin(i * pi / count)) for i in range(count + 1)]
    nave.prism(apse, .025, 14.694)
    trim.prism([(x * 1.026, 15.087 + (y - 15.087) * 1.038) for x, y in apse], 14.684, 15.193)
    loft(tile, [[(x * f, 15.087 + (y - 15.087) * f, z) for x, y in apse]
                for f, z in ((1.046, 15.183), (1.046, 15.32), (.019, 18.817))])
    windows = casement("侧廊 · 长窗", web, 1.881, 4.308, rise=.868, cols=3, rows=(.325, .68),
                       glass="jhWindow", frame="timber", stone="paleGranite", trim=.157)
    for s in SIGNS:
        for i in range(5):
            y = -19.758 + i * 4.293
            slab(trim, s * 13.052, y, .351, .621, 1.548, 8.899)
            windows.poses.append(placement((s * 13.02, y + 2.151, 3.012), s * pi / 2))
        for y in (10.487, 12.81):
            windows.poses.append(placement((s * 13.02, y, 3.012), s * pi / 2))
    for j in range(5):
        a = (j + .5) * pi / 5
        angle = pi - atan2(4.886 * cos(a), 7.009 * sin(a))
        windows.poses.append(placement((7.009 * cos(a), 15.087 + 4.886 * sin(a), 5.146), angle))
    windows.link()


def build(web=False):
    site = Assembly("上海路天主堂")
    terrain("圣堂 · 堂基", [(-13.371, F - 4.959), (13.37, F - 4.959), (13.37, 1.05),
                        (14.61, 1.05), (14.61, 10.53), (13.39, 10.53), (13.39, 16.009),
                        (7.338, 16.009), (4.735, 19.26), (0, 20.375), (-4.929, 19.26),
                        (-9.849, 17.892), (-13.487, 18.032), (-14.545, 16.771), (-14.545, 1.05)])
    shell(site, web)
    roof(site, web)
    transept(site, web)
    belfry(site, web)
    doors(site, web)
    window(site, web)
    front(site, web)
    planters(web)
    return site.finish()
