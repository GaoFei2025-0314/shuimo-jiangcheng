"""汉口站 · South station building, as rebuilt in 2010.

Align the Tripo frontage to the paired clock towers and the lower arcade.
Use the published 47.6 m towers and 31 m arch. Recover the depth of the
south hall from mapped outlines (OSM 1568227877–89) in place of Tripo's
solid pedestal. Exclude the separate hotels, through concourse and platforms.
"""
from math import asin, cos, hypot, pi, sin, sqrt, tau

from mathutils import Vector

from civic import _course, _disc, _section
from gardens import Assembly, loft, slab
from hankou_facades import Front, Repeat, casement, panel, terrain
from mesh import placement

REFERENCE = (188.4, -90, (0, -28.65, -14.3))
DIRECTION = (-.291, -1, .267)
SUN = (.57, .89, -1)
DETAILS = (
    ("clock", "南广场 · 菱纹塔顶与花心钟盘", (-25.34, -52.4, 35.35), (-.466, -1, .231), 25.2),
    ("hall", "中央广厅 · 三座门券与弧形窗", (0, -53.9, 16.83), (.263, -1, .089), 47.2),
)
FRONT = -55.14
TOWER = 25.34
HALL = 20.83
SIGNS = (-1, 1)
LOCAL = (0, 0, 0)
CORNERS = ((-1, -1), (1, -1), (1, 1), (-1, 1))


def arc(radius, spring, rise, n):
    return [(-radius * cos(pi * i / n), spring + rise * sin(pi * i / n)) for i in range(n + 1)]


def relief(part, points, out, web, depth=.085):
    if web:
        part.solid([(x, -out, z) for x, z in points], [tuple(range(len(points)))])
    else:
        _section(part, 0, 0, 0, points, -out, depth - out)


def dial(web):
    """All four elevations carry the same Roman numerals and twelve-petal centre."""
    unit = Repeat("钟塔 · 四面钟")
    rim = unit.part("铸铁圈与时标", "plaqueInk")
    face = unit.part("白瓷面", "enamelWhite")
    gilt = unit.part("花心", "roofGold")
    stone = unit.part("外圈", "paleGranite")
    n = 24 if web else 72
    for p, r, out in ((stone, 2.828, .125), (rim, 2.68, .19), (face, 2.426, .215)):
        relief(p, [(r * cos(i * tau / n), r * sin(i * tau / n)) for i in range(n)], out, web, .151)

    def mark(part, a, u, v, w, t, width, out):
        def point(x, y):
            return (x * cos(a) + y * sin(a), -x * sin(a) + y * cos(a))
        if web:
            dx, dz = w - u, t - v
            k = width / (2 * hypot(dx, dz))
            relief(part, [point(x + s * k * dz, z - s * k * dx)
                          for x, z, s in ((u, v, 1), (w, t, 1), (w, t, -1), (u, v, -1))], out, True)
        else:
            x, y = point(u, v)
            z, q = point(w, t)
            part.beam((x, -out, y), (z, -out, q), min(width, .069), width)

    if web:
        relief(gilt, [(r * cos(i * pi / 12), r * sin(i * pi / 12))
                      for i in range(24) for r in ((1.248 if i % 2 == 0 else .507),)], .243, True)
        for i in range(12):
            mark(rim, i * pi / 6, 0, 1.222, 0, 2.447, .198 if i % 3 else .261, .272)
    else:
        for radius in (1.39, 2.101):
            for i in range(n):
                a = i * tau / n
                b = (i + 1) * tau / n
                mark(rim, 0, radius * cos(a), radius * sin(a), radius * cos(b), radius * sin(b), .068, .24)
        for i in range(60):
            mark(rim, i * pi / 30, 0, 2.091, 0, 2.453, .047 if i % 5 else .097, .239)
        for i, hour in enumerate(("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
            a = i * pi / 6
            for j, letter in enumerate(hour):
                x = (j - .5 * (len(hour) - 1)) * .177
                if letter == "I":
                    mark(rim, a, x, 1.392, x, 2.102, .069, .248)
                else:
                    for s in SIGNS:
                        u = x - s * .073 if letter == "X" else x
                        mark(rim, a, u, 1.392, x + s * .087, 2.102, .061, .248)
            for s in SIGNS:
                curve = [(s * .189 * sin(j * pi / 8), .092 + j * .16) for j in range(9)]
                for p, q in zip(curve, curve[1:]):
                    mark(gilt, a, *p, *q, .041, .307)
    # Both clocks show the time of the 2015 south square photograph.
    for a, r, width in ((pi * 2.43 / 6, 1.47, .18), (pi * 26 / 30, 2.046, .119)):
        mark(rim, a, 0, -.308, 0, r, width, .378)
    # The central spindle carries the hands and the gilt rosette on the dial.
    _disc(rim, LOCAL, 0, 0, .156, -.454, -.198, 8 if web else 18)
    return unit


def roof_cap(unit, web, width, depth, z, rise, top, name):
    """Curved rectangular cap. The close-up model follows the diagonal tile laps."""
    tile = unit.part(name + " · 金红瓦", "chuTile")
    joint = unit.part(name + " · 菱形拼缝", "wtTrim")
    stone = unit.part(name + " · 平顶座", "granite")
    n = 6 if web else 24

    def ring(t):
        angle = t * pi / 2
        w = .5 * top + .5 * (width - top) * cos(angle)
        d = .5 * (depth - width) + w
        return [(w * i, d * j, z + rise * sin(angle)) for i, j in CORNERS]

    loft(tile, [ring(i / n) for i in range(n + 1)])
    _course(stone, [(z + rise - .061, top + .15, depth - width + top + .15),
                     (z + rise + .161, top + .15, depth - width + top + .15),
                     (z + rise + .27, top + .488, depth - width + top + .488),
                     (z + rise + .427, top + .488, depth - width + top + .488)])
    if web:
        return
    # Lay rhombi on each curved face with their ends clipped at the hips.
    for side in range(4):
        def at(u, k):
            row = ring(k / n)
            p, q = row[side], row[(side + 1) % 4]
            return tuple((a + b) * .5 + u * (b - a) / hypot(q[0] - p[0], q[1] - p[1])
                         for a, b in zip(p, q))

        for i in range(n):
            a = ring(i / n)
            b = ring((i + 1) / n)
            w0 = abs(a[side][side % 2])
            w1 = abs(b[side][side % 2])
            for j in range(-int(w0 / .291) - 1, int(w0 / .291) + 2):
                if (i - j) % 2:
                    continue
                for s in SIGNS:
                    u, v = j * .291, (j + s) * .291
                    if abs(u) <= w0 and abs(v) <= w1:
                        p, q = Vector(at(u, i)), Vector(at(v, i + 1))
                        axis = Vector((cos(side * pi / 2), sin(side * pi / 2), 0))
                        normal = axis.cross(q - p).normalized()
                        stroke = (q - p).cross(normal).normalized() * .012
                        joint.solid([p + normal * .011 - stroke, p + normal * .011 + stroke,
                                     q + normal * .011 + stroke, q + normal * .011 - stroke],
                                    [(0, 1, 2, 3)])
            joint.beam(a[side], b[side], .073)

def clock_towers(web):
    shell = Repeat("双塔 · 方形筒体")
    wall = shell.part("米色墙板", "jhGranite")
    base = shell.part("勒脚", "paleGranite")
    trim = shell.part("迭级腰线", "jhTrim")
    slate = shell.part("屋顶檐口", "qcSlate")
    pin = shell.part("避雷针", "steel")
    tower_y = FRONT + 4.214
    half = 4.536
    for low, high, size, part in (
        (.083, .729, 9.448, base), (.729, 4.132, 9.118, wall),
        (4.132, 4.443, 9.382, trim), (4.443, 28.088, half * 2, wall),
        (22.242, 22.483, 9.311, trim), (27.448, 27.664, 9.358, base),
        (27.664, 27.976, 9.714, trim), (27.976, 28.846, 9.503, wall),
        (28.846, 29.253, 9.927, trim), (29.253, 29.457, 9.779, base),
        (29.435, 35.802, 7.919, wall), (35.802, 36.06, 8.216, trim),
        (36.06, 36.349, 8.413, wall), (36.349, 36.756, 8.694, trim),
        (36.756, 36.941, 8.863, slate),
    ):
        slab(part, 0, 0, size, size, low, high)
    roof_cap(shell, web, 7.927, 7.927, 36.912, 5.196, 1.416, "钟楼")
    slab(base, 0, 0, 1.609, 1.609, 42.521, 43.195)
    slab(slate, 0, 0, 2.034, 2.034, 43.195, 43.43)
    pin.cylinder(0, 0, 43.428, 47.6, .061, 6)

    window = Repeat("双塔 · 中段圆窗和九格长窗")
    mould = window.part("挑檐与窗套", "jhTrim")
    inner = window.part("金属框", "plaqueInk")
    glass = window.part("青色玻璃", "tvGlass")
    for low, high, w, count in ((1.812, 4.923, 1.725, 3), (8.817, 16.873, 2.637, 9)):
        panel(mould, 0, (low + high) / 2, w + .386, high - low + .5, .281, .213, web)
        panel(glass, 0, (low + high) / 2, w, high - low, .261, .282, web)
        for j in range(count + 1):
            panel(inner, 0, low + j / count * (high - low), w, .09, .092, .366, web)
        for x in (-.5 * w, 0, .5 * w):
            panel(inner, x, (low + high) / 2, .094, high - low, .091, .374, web)
        if high > 5:
            slab(mould, 0, -.241, 4.162, .682, high + .686, high + .975)
            slab(mould, 0, -.218, 3.873, .553, high + .369, high + .686)
            if not web:
                for s in SIGNS:
                    slab(mould, s * 1.718, -.194, .307, .468, high - .687, high + .476)
    # The round stone surround beds into the shaft, beyond the projecting string course.
    j = 16 if web else 40
    for p, r, out in ((mould, 1.647, .261), (inner, 1.436, .294), (glass, 1.303, .323)):
        circle = [(r * cos(i * tau / j), 22.309 + r * sin(i * tau / j)) for i in range(j)]
        relief(p, circle, out, web and p is not mould, depth=out + .022 if p is mould else .085)
    panel(inner, 0, 22.309, 2.672, .078, .091, .411, web)
    panel(inner, 0, 22.309, .078, 2.672, .091, .41, web)
    clock = dial(web)
    frieze = Repeat("双塔 · 钟座檐下")
    bracket = frieze.part("悬臂托石", "jhTrim")
    if not web:
        joints = frieze.part("石材分缝", "granite")
        for i in range(30):
            z = .812 + i * .89
            for s in SIGNS:
                panel(joints, s * 3.083, z, 2.878, .021, .025, .014, False)
        for i in range(8):
            slab(joints, 0, .579, 7.936, .025, 29.842 + i * .785, 29.868 + i * .785)
        for s in SIGNS:
            slab(bracket, s * 3.567, .536, .396, .19, 29.468, 35.835)
    for i in range(7):
        x = (i - 3) * 1.369
        slab(bracket, x, -.175, .536, .381, 26.937, 27.61)
        if not web:
            slab(bracket, x, -.259, .414, .545, 27.205, 27.568)
            slab(bracket, x, -.084, .316, .192, 26.44, 27)
            _disc(bracket, LOCAL, x, 28.307, .071, -.347, -.121, 10)
    for s in SIGNS:
        x = s * TOWER
        shell.poses.append(placement((x, tower_y, 0)))
        for i in range(4):
            a = i * pi / 2
            for target, r, z in ((clock, 3.963, 32.645), (frieze, half, 0)):
                target.poses.append(placement((x + sin(a) * r, tower_y - cos(a) * r, z), a))
            if i == 0 or i == s % 4:
                window.poses.append(placement((x + sin(a) * half, tower_y - cos(a) * half, 0), a))
    for unit in (shell, clock, window, frieze):
        unit.link()


def portal(web, name, span, radius, spring, top, depth, inset):
    """A real through arch with a shaded landing and a recessed fanlight."""
    entry = Repeat(name)
    wall = entry.part("拱上墙", "jhGranite")
    trim = entry.part("券口", "jhTrim")
    shade = entry.part("券面暗槽", "brownAshlar")
    glass = entry.part("门厅", "deepGlass")
    iron = entry.part("门厅钢格", "tvSteel")
    stone = entry.part("踏步", "paleGranite")
    n = 12 if web else 32
    line = arc(radius, spring, radius, n)
    half = span / 2
    points = [(-half, .122), (-radius, .122), *line, (radius, .122),
              (half, .122), (half, top), (-half, top)]
    _section(wall, 0, 0, 0, points, 0, depth)
    for r1, r2, front, p in ((radius, radius + .282, -.105, trim),
                              (radius + .282, radius + .357, -.071, shade),
                              (radius + .357, radius + .581, -.173, trim)):
        if web and p == shade:
            continue
        line = [*arc(r1, spring, r1, n), *reversed(arc(r2, spring, r2, n))]
        _section(p, 0, 0, 0, line, front, .024)
    _section(trim, 0, 0, 0, [(-.321, spring + radius - .283), (.321, spring + radius - .283),
                               (.581, top - .031), (-.581, top - .031)], -.486, .021)
    for s in SIGNS:
        w = (half - radius) / 2
        x = s * (radius + w)
        slab(trim, x, -.151, 2 * w + .375, .42, spring - .157, spring + .131)
        slab(trim, x, -.086, 2 * w + .162, .321, spring - .422, spring - .166)
        if not web:
            for j in range(6):
                slab(stone, x, -.003, 2 * w - .019, .023, 1.049 * j + .164, 1.049 * j + .194)
            for j in range(1, 4):
                xj = radius * 1.08 * cos(j * pi / 8)
                zj = radius * 1.08 * sin(j * pi / 8)
                shade.beam((s * xj, -.18, spring + zj), (s * xj * 1.05, -.18, spring + zj * 1.05), .027)

    # A narrower fan above the glazed doors is set behind the public arcade.
    face = inset - .038
    slab(glass, 0, face + .04, span + .011, .085, .117, top)
    fan = entry.part("拱形气窗", "tvGlass")
    _section(fan, 0, face, 0, list(reversed(arc(radius, spring, radius, n))), -.016, .028)
    _section(iron, 0, face, 0, [*arc(radius - .073, spring, radius - .073, n),
                                 *reversed(arc(radius + .087, spring, radius + .087, n))], -.153, .029)
    for j in range(-3, 4):
        x = j * radius / 3
        slab(iron, x, face - .052, .145, .126, .11, spring)
    for j in range(9):
        x, z = cos(j * pi / 8) * radius, sin(j * pi / 8) * radius
        iron.beam((0, face - .046, spring), (x, face - .046, z + spring), .094)
    if not web:
        _section(iron, 0, face, 0, [*arc(radius * .512, spring, radius * .512, n),
                                     *reversed(arc(radius * .541, spring, radius * .541, n))], -.153, .029)
    for z in (.691 * spring, spring):
        slab(iron, 0, face - .036, 2 * radius, .181, z - .098, z + .098)
    slab(stone, 0, inset / 2, span, inset + .141, .049, .137)
    return entry

def station_name(site, y, web):
    """Flat strokes retain the leaned forms and heavy final dot of the actual 汉口 sign."""
    red = site.part("中央广厅 · 汉口", "jhRed")

    def brush(points, depth=0):
        profile = [(x * .042, 21.628 + z * .042) for x, z in points]
        if sum(a * d - b * c for (a, b), (c, d) in zip(profile, profile[1:] + profile[:1])) < 0:
            profile.reverse()
        relief(red, profile, -y + .551 + depth, web, .325)

    # Three water strokes, with the lower two connected in the brush hand.
    brush([(-105, 35), (-98, 40), (-89, 37), (-84, 27), (-87, 24),
           (-103, 22), (-115, 16), (-103, 30)])
    brush([(-121, 15), (-112, 9), (-108, 1), (-118, -19), (-121, -29),
           (-94, 5), (-108, -24), (-117, -46), (-123, -43),
           (-129, -33), (-127, -24), (-123, -2), (-125, 8)])
    # The right half has a compact upper lattice and a swept lower hook.
    brush([(-88, 30), (-84, 34), (-46, 45), (-33, 47), (-29, 42), (-32, 38),
           (-55, 34), (-80, 27), (-85, 26)])
    brush([(-83, 43), (-78, 46), (-68, 41), (-65, 26), (-62, 22),
           (-77, 14), (-72, 22), (-79, 39)], .011)
    brush([(-54, 48), (-54, 55), (-40, 54), (-39, 47), (-49, 29), (-67, 22),
           (-68, 26), (-58, 34)], .022)
    brush([(-84, 10), (-82, 16), (-54, 27), (-41, 29), (-36, 26), (-36, 23),
           (-48, 9), (-80, 0), (-79, 6), (-56, 13), (-51, 21), (-71, 15)], .013)
    brush([(-89, 17), (-83, 14), (-82, 5), (-76, 2), (-84, -3),
           (-90, 1), (-92, 10)], .024)
    brush([(-90, -11), (-80, -5), (-55, 4), (-48, 3), (-46, -1),
           (-69, -10), (-86, -14)], .03)
    brush([(-105, -22), (-88, -19), (-61, -10), (-44, -6), (-36, -8), (-34, -14),
           (-38, -17), (-54, -17), (-89, -26), (-102, -28)], .044)
    brush([(-68, 23), (-58, 25), (-61, 4), (-67, -15), (-80, -31),
           (-91, -43), (-105, -48), (-100, -42), (-91, -35), (-77, -15),
           (-72, 3)], .058)
    brush([(-69, -20), (-56, -20), (-49, -25), (-46, -33), (-48, -37),
           (-54, -37), (-60, -32)], .055)
    # Split the rounded 口 at its bottom seam so that the opening remains real.
    brush([(34, 31), (39, 32), (46, 26), (58, 32), (101, 42), (109, 43),
           (120, 38), (124, 31), (123, 24), (104, 1), (100, -12), (80, -13),
           (88, -5), (100, 18), (99, 24), (96, 26), (63, 20),
           (54, 21), (48, -12), (51, -24), (37, -34), (34, -27), (33, -17)])
    brush([(39, -34), (47, -10), (82, -9), (102, -6), (105, -16),
           (101, -22), (94, -23), (71, -21), (55, -24), (43, -34)], .01)


def crown_line(half, spring, height, count):
    """Circular segment, centred on the entrance axis."""
    h = height - spring
    radius = (half * half + h * h) / (2 * h)
    angle = asin(half / radius)
    return [(radius * sin(a), height + radius * (cos(a) - 1))
            for i in range(count + 1) for a in (angle * (2 * i / count - 1),)]


def barrel(site, name, half, front, end, spring, peak, web, cx=0):
    cap = site.part(name + " · 卷顶", "blueTile")
    seam = site.part(name + " · 立缝", "tvSteel")
    line = crown_line(half, spring, peak, 18 if web else 54)
    _section(cap, cx, 0, 0, [*line[::-1], (-half, spring - .308), (half, spring - .308)], front, end)
    for x, z in line[::2]:
        slab(seam, cx + x, (front + end) / 2, .117, end - front, z - .031, z + .051)
    if not web:
        for i in range(1, 12):
            y = front + (end - front) * i / 12
            for (a, z), (b, h) in zip(line, line[1:]):
                seam.beam((cx + a, y, z), (cx + b, y, h), .126)


def great_window(site, web):
    y = FRONT + .686
    wall = site.part("中央广厅 · 弧形山墙", "jhGranite")
    trim = site.part("中央广厅 · 拱圈与窗梃", "jhTrim")
    stone = site.part("中央广厅 · 檐口", "paleGranite")
    glazing = site.part("中央广厅 · 弧窗", "jhWindow")
    iron = site.part("中央广厅 · 窗格", "deepGlass")
    top = site.part("中央广厅 · 中心冠饰", "granite")
    n = 24 if web else 48
    r, spring, rise = 16.807, 13.276, 12.133

    def z_at(x):
        return spring + rise * sqrt(max(0, 1 - (x / r) ** 2))

    opening = arc(r, spring, rise, n)
    edge = crown_line(HALL, 24.524, 31, n)
    _section(wall, 0, y, 0, [(-HALL, spring), *opening, (HALL, spring), *reversed(edge)], 0, 1.651)
    _section(glazing, 0, y, 0, list(reversed(opening)), .693, 1.719)
    for start, outer, depth, p in (
        (0, .512, -.382, trim), (.512, .871, -.231, stone), (.871, 1.571, -.116, wall),
        (1.571, 1.821, -.331, trim), (1.821, 2.054, -.455, trim),
    ):
        section = [*arc(r + start, spring, rise + start, n),
                   *reversed(arc(r + outer, spring, rise + outer, n))]
        _section(p, 0, y, 0, section, depth, .067)
    for low, high, p, depth in ((-2.617, -2.284, trim, -.335), (-.91, -.522, trim, -.448),
                                 (-.525, -.176, stone, -.586), (-.176, 0, trim, -.659)):
        contour = [(x, z + low) for x, z in edge] + [(x, z + high) for x, z in reversed(edge)]
        _section(p, 0, y, 0, contour, depth, .138)
    for x, z in crown_line(19.191, 25.613, 31, 30):
        slab(trim, x, y - .229, .599, .509, z - 1.679, z - .865)
        if not web:
            slab(stone, x, y - .094, .453, .279, z - 1.981, z - 1.581)
            slab(trim, x, y - .307, .734, .639, z - 1.262, z - .882)

    # Nine vertical lights. Keep the two wider piers flanking the station name.
    for s in SIGNS:
        for xx in (1.731, 6.332, 10.189, 13.345):
            x = xx * s
            wide = xx == 6.332
            w = 2.068 if wide else .473
            z = z_at(x)
            slab(trim, x, y + .421, w, .846, spring, z + .127)
            if wide:
                slab(wall, x, y + .026, w + .121, .71, z - 2.411, z + .246)
                _disc(stone, (x, y, 0), 0, z - 2.672, .403, -.601, -.231, 10 if web else 24)
                if not web:
                    for j in range(-4, 5):
                        slab(trim, x + j * .213, y - .369, .083, .183, z - 1.473, z - .112)
                    for t in SIGNS:
                        trim.beam((x, y - .251, z - 2.947), (x + t * .911, y - .251, z - 2.413), .16)
            elif not web:
                for t in SIGNS:
                    slab(stone, x + t * .183, y + .013, .067, .113, spring, z + .118)
        for xx in (3.487, 8.623, 11.716, 14.883):
            slab(iron, s * xx, y + .615, .12, .221, spring, z_at(xx))
        for angle in (.339, .681, .984, 1.276):
            points = [(s * (r + d) * cos(angle + a), spring + (rise + d) * sin(angle + a))
                      for a, d in ((-.022, -.184), (-.022, 2.092), (.022, 2.092), (.022, -.184))]
            _section(trim, 0, y, 0, points[::s], -.508, .037)
    slab(iron, 0, y + .583, .142, .241, spring, rise + spring)
    for j in range(1, 10):
        z = spring + j * rise / 10
        width = 2 * r * sqrt(1 - (j / 10) ** 2)
        slab(iron, 0, y + .615, width, .197, z - .057, z + .057)
    for low, high, w, d in ((25.002, 25.772, .926, .723), (25.765, 27.326, 1.328, 1.163),
                             (27.326, 27.602, 1.718, 1.328)):
        slab(trim, 0, y - .303, w, d, low, high)
    for low, high, w, d, p in (
        (30.833, 31.391, 7.651, 2.707, stone), (31.391, 31.611, 6.631, 2.251, trim),
        (31.611, 33.539, 5.297, 1.962, wall), (33.539, 34.034, 5.653, 2.367, trim),
        (34.034, 34.392, 5.126, 2.172, wall), (34.392, 34.647, 5.656, 2.491, top)
    ):
        slab(p, 0, y + .768, w, d, low, high)
    for s in SIGNS:
        for j in range(5):
            a = .061 + j * .466
            x = s * (2.341 - j * .444)
            trim.beam((x, y - .267, 32.194), (x - s * .583, y - .267, 32.414 + .421 * sin(a)), .179)
        _disc(stone, (0, y, 0), s * 2.808, 32.061, .485, -.293, 1.713, 12 if web else 24)
    station_name(site, y, web)
    if not web:
        for s in SIGNS:
            for z in (20.684, 22.933):
                slab(iron, 3.123 * s, y - .003, 2.841, .891, z, z + .14)
    barrel(site, "中央广厅", 21.041, y + 1.201, -2.878, 24.239, 30.592, web)
    _section(wall, 0, 0, 0, [(-HALL, 13.221), (HALL, 13.221),
                              (HALL, 24.119), (-HALL, 24.119)], y + 1.603, -2.883)


def main_entry(site, web):
    y = FRONT + .686
    portal_unit = portal(web, "中央广厅 · 三联拱", 12.659, 3.721, 5.687, 10.814, 1.278, 12.39)
    for i in (-1, 0, 1):
        portal_unit.poses.append(placement((i * 12.659, y, 0)))
    portal_unit.link()
    wall = site.part("中央广厅 · 石身", "jhGranite")
    trim = site.part("中央广厅 · 门楣", "jhTrim")
    joint = site.part("中央广厅 · 分缝", "paleGranite")
    slab(wall, 0, -22.381, HALL * 2 + .089, 39.148, .1, 10.851)
    for low, top, out, p in ((10.813, 11.032, .582, joint), (11.031, 12.603, .209, wall),
                              (12.603, 12.83, .466, trim), (12.83, 13.053, .124, joint),
                              (13.053, 13.283, .541, trim)):
        slab(p, 0, y + 25.773 - out / 2, HALL * 2, 51.546 + out, low, top)
    for s in SIGNS:
        slab(wall, s * 19.881, y + .73, 2.217, 1.42, .123, 10.855)
        for x in (s * 6.333, s * 18.465):
            for low, top, w, depth, part in (
                (.111, .784, 2.904, .751, joint), (.784, 10.657, 2.221, .564, wall),
                (10.657, 11.134, 2.842, .782, trim), (11.134, 12.856, 2.66, .561, wall),
                (12.856, 13.389, 2.891, .897, trim),
            ):
                slab(part, x, y - depth / 2 + .048, w, depth, low, top)
            _section(trim, x, y, 0, [(-1.651, 13.393), (1.651, 13.393), (0, 14.423)], -.862, .503)
            _section(joint, x, y, 0, [(-1.081, 13.507), (1.081, 13.507), (0, 14.203)], -.901, -.831)
            if not web:
                for j in range(9):
                    slab(joint, x, y - .508, 2.23, .037, 1.104 + j, 1.137 + j)
    great_window(site, web)

def gallery_windows(web):
    bay = Repeat("裙房 · 双窗格")
    wall = bay.part("窗楣", "jhTrim")
    frame = bay.part("铁格", "plaqueInk")
    glazing = bay.part("玻璃", "jhWindow")
    stone = bay.part("小栏杆", "paleGranite")
    for s in SIGNS:
        x = s * 1.193
        for z, h in ((15.459, 1.339), (18.121, 2.103)):
            panel(glazing, x, z, 1.37, h, .196, .072, web)
            panel(frame, x, z, .074, h, .091, .147, web)
            panel(frame, x, z, 1.37, .092, .084, .144, web)
            if not web:
                panel(wall, x, z - h / 2 - .086, 1.756, .178, .427, .297, False)
        if not web:
            for k in SIGNS:
                slab(wall, x + k * .834, -.093, .142, .218, 14.612, 19.271)
        panel(wall, x, 19.36, 2.144, .336, .477, .338, web)
    for s in SIGNS:
        if web:
            panel(wall, s * 3.119, 17.341, .31, 5.588, .392, .232, True)
        else:
            for p in (-.189, .189):
                wall.cylinder(s * 3.041 + p, -.115, 14.151, 20.128, .144, 10)
    panel(stone, 0, 14.621, 5.464, .134, .543, .445, web)
    for j in range(11):
        x = (j - 5) * .495
        if web:
            panel(stone, x, 14.16, .162, .881, .242, .401, True)
        else:
            stone.lathe([(.154, 13.681), (.154, 13.847), (.1, 13.92), (.153, 14.1),
                         (.082, 14.412), (.126, 14.581)], (x, -.257, 0), 8)
    return bay


def wings(site, web):
    """The two porticoes are open twelve metres back to the recessed ticket hall."""
    y = FRONT + 1.326
    lower = site.part("裙房 · 柱廊铺地", "paleGranite")
    belt = site.part("裙房 · 楼板", "jhTrim")
    core = site.part("裙房 · 窗墙", "jhGranite")
    parapet = site.part("裙房 · 压顶", "granite")
    col = Repeat("南广场 · 列柱")
    shaft = col.part("柱身", "jhGranite")
    base = col.part("柱础柱头", "jhTrim")
    slab(base, 0, 0, 2.377, 2.377, .134, .481)
    if web:
        shaft.lathe([(1.068, .441), (.883, 11.924)], sides=10)
    else:
        base.lathe([(1.18, .47), (1.066, .681), (1.133, .784), (1.133, .943), (.963, 1.1)], sides=28)
        shaft.lathe([(.971, 1.063), (.991, 3.058), (.871, 11.711)], sides=32)
        base.lathe([(.902, 11.282), (.918, 11.464), (.892, 11.513),
                    (1.162, 11.779), (1.162, 11.938)], sides=28)
    slab(base, 0, 0, 2.436, 2.436, 11.911, 12.317)
    bay = gallery_windows(web)
    lower_window = casement("裙房 · 廊内窗", web, 2.646, 2.238, glass="tvGlass",
                            frame="ink", cols=3, rows=(.487,), trim=.153)
    door = casement("裙房 · 廊内门", web, 3.836, 3.77, glass="deepGlass", cols=4, trim=.191)
    for s in SIGNS:
        x = s * 55.669
        slab(lower, x, y + 6.741, 52.845, 13.841, .053, .153)
        for low, high, out, p in (
            (12.252, 12.557, .153, belt), (12.557, 13.397, -.12, core),
            (13.397, 13.832, .303, belt), (13.832, 20.188, -.215, core),
            (20.188, 20.441, .389, belt), (20.441, 20.811, -.026, core),
            (20.811, 21.099, .339, belt), (21.099, 21.312, .29, parapet),
        ):
            slab(p, x, y + 6.389 - out / 2, 52.47, 12.778 + out, low, high)
        for i in range(7):
            col.poses.append(placement((s * (31.152 + i * 6.548), y + 1.453, 0)))
        for i in range(8):
            u = s * (32.913 + i * 6.477)
            bay.poses.append(placement((u, y + .212, 0)))
            for z in (4.858, 8.364):
                lower_window.poses.append(placement((u, y + 12.069, z)))
            door.poses.append(placement((u, y + 12.069, .151)))
            if not web:
                slab(belt, u + 3.163, y + 11.885, 1.046, .616, .134, 12.221)
                slab(lower, u, y + 6.334, .169, 12.353, 12.069, 12.31)
    for unit in (bay, col, lower_window, door):
        unit.link()


def pavilions(web):
    unit = Repeat("南广场 · 两端门楼")
    w = 12.651
    height = 21.443
    stone = unit.part("压檐与角柱", "jhTrim")
    wall = unit.part("主体", "jhGranite")
    edge = unit.part("腰带", "paleGranite")
    glass = unit.part("阁楼窗", "jhWindow")
    y = FRONT + 8.171
    gate = portal(web, "门楼 · 单券", w, 2.851, 5.387, 10.864, 1.937, 12.113)
    for low, high, a, b, p in (
        (10.842, 11.064, 13.067, 16.712, edge), (11.064, 11.499, 13.473, 17.041, stone),
        (11.499, 19.869, w, 16.388, wall), (19.869, 20.267, 13.123, 16.954, stone),
        (20.267, 20.968, w, 16.541, wall), (20.968, 21.337, 13.443, 17.117, stone),
        (21.337, height, 13.602, 17.292, edge),
    ):
        slab(p, 0, 0, a, b, low, high)
    for s in SIGNS:
        slab(wall, s * 5.789, -.061, 1.046, 16.19, .133, 11.167)
        slab(stone, s * 4.656, -8.356, 1.036, .541, 11.426, 20.168)
        slab(stone, s * 4.656, -8.536, 1.537, .757, 16.629, 17.059)
        slab(stone, s * 4.789, -8.357, 1.589, .604, 10.19, 11.171)
        slab(edge, s * 5.016, -8.191, 1.781, .27, .174, 9.949)
    slab(wall, 0, 6.194, w - .082, 3.88, .091, 10.865)
    slab(edge, 0, -8.322, 8.473, .346, 13.473, 13.712)
    for j in range(4):
        x = (j - 1.5) * 1.901
        for z, h in ((14.94, 1.601), (17.895, 2.152)):
            panel(glass, x, z, 1.272, h, .261, 8.235, web)
            panel(stone, x, z, .083, h, .289, 8.298, web)
            if not web:
                panel(stone, x, z - h / 2, 1.491, .154, .382, 8.441, False)
    roof_cap(unit, web, 12.581, 16.483, height - .072, 5.378, 3.616, "端楼")
    # Small arched dormer breaking through the pitched front of the cap.
    n = 10 if web else 22
    _section(stone, 0, -8.18, 0, [(-1.627, 21.411), (1.627, 21.411),
                                  *reversed(arc(1.627, 23.467, 1.258, n))], -.286, 1.996)
    _section(glass, 0, -8.18, 0, [(-.853, 21.427), (.853, 21.427),
                                  *reversed(arc(.853, 23.146, .944, n))], -.373, -.163)
    slab(edge, 0, -8.486, .133, .306, 21.445, 24.074)
    head = [*arc(1.753, 23.671, 1.114, n), *reversed(arc(1.975, 23.664, 1.504, n))]
    _section(edge, 0, -8.18, 0, head, -.595, 1.606)
    for s in SIGNS:
        x = 87.789 * s
        unit.poses.append(placement((x, y, 0)))
        gate.poses.append(placement((x, y - 8.165, 0)))
    unit.link()
    gate.link()

def back_halls(site, web):
    """Mapped stepped plan of the ticket halls. Rear windows and roof seams are inferred."""
    base = site.part("候车区 · 后厅", "jhGranite")
    cornice = site.part("候车区 · 线脚", "jhTrim")
    sheet = site.part("候车区 · 金属屋面", "tvSteel")
    edge = site.part("候车区 · 压顶", "paleGranite")
    windows = casement("候车区 · 连窗", web, 3.584, 2.823, glass="jhWindow", cols=3,
                       rows=(.609,), trim=.141 if not web else 0, sill=not web)
    # Street front to platform edge, excluding the portions under the track roof.
    for left, right, front, back, high, cap in (
        (-94.013, -75.056, -38.837, 55.154, 18.873, True),
        (-75.092, -46.771, -3.176, 55.214, 17.493, True),
        (-81.784, -20.822, -41.748, -3.102, 21.289, True),
        (20.794, 81.754, -41.748, -3.138, 21.289, True),
        (74.021, 94.239, -38.841, -1.742, 18.874, True),
        (44.31, 74.102, -3.248, 13.792, 16.583, True),
        (-46.831, 44.414, -3.218, 55.213, 19.703, False),
    ):
        x, y = (left + right) / 2, (front + back) / 2
        w, d = right - left, back - front
        slab(base, x, y, w, d, .078, high)
        slab(cornice, x, y, w + .539, d + .498, high - .591, high - .193)
        if cap:
            slab(edge, x, y, w + .237, d + .259, high - .197, high + .106)
            slab(sheet, x, y, w - .397, d - .35, high + .093, high + .261)
            count = 6 if web else 19
            for j in range(1, count):
                xx = left + j * w / count
                slab(edge, xx, y, .096, d - .391, high + .207, high + .303)
    barrel(site, "后厅", 45.682, -3.209, 55.293, 19.989, 28.789, web, -1.209)
    for s in SIGNS:
        slab(edge, s * 53.027, -22.116, 52.931, 34.711, 21.502, 22.049)
        slab(base, s * 54.416, -29.911, 48.172, 15.721, 22.032, 23.768)
        slab(sheet, s * 54.416, -29.911, 48.642, 16.079, 23.751, 24)
        for j in range(7 if web else 19):
            x = 31.343 + 45.473 * j / (6 if web else 18)
            slab(edge, s * x, -29.911, .143, 15.926, 23.973, 24.057)

    for a, b, n in (
        ((-94.013, 55.154), (-94.013, -38.837), 15),
        ((94.239, -38.841), (94.239, -1.742), 6),
        ((94.239, -1.742), (74.021, -1.742), 3),
        ((74.102, 13.792), (44.31, 13.792), 5),
        ((44.414, 13.792), (44.414, 55.213), 7),
        # The rear elevation steps back at the west wing.
        ((44.414, 55.213), (-46.831, 55.213), 15),
        ((-46.771, 55.214), (-75.092, 55.214), 5),
        ((-75.056, 55.154), (-94.013, 55.154), 3),
    ):
        wall = Front(a, b)
        for i in range(n):
            for level in (2.651, 7.567, 12.463):
                windows.poses.append(wall.place((i + .5) * wall.width / n, level))
    windows.link()


def build(web=False):
    site = Assembly("汉口站")
    footprint = [(-94.191, FRONT - .182), (-30.021, FRONT - .182),
                 (-30.021, FRONT - .812), (30.021, FRONT - .812),
                 (30.021, FRONT - .182), (94.427, FRONT - .182),
                 (94.427, -1.562), (74.288, -1.562), (74.288, 13.957),
                 (44.717, 13.957), (44.717, 55.514), (-94.191, 55.514)]
    terrain("汉口站 · 南站房地坪", footprint)
    site.part("南广场 · 基脚", "paleGranite").prism(footprint, .026, .127)
    clock_towers(web)
    main_entry(site, web)
    wings(site, web)
    pavilions(web)
    back_halls(site, web)
    return site.finish()
