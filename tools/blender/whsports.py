"""沌口 · 武汉体育中心主体育场。按六万人田径场和军运会后的火炬塔建模。

Fit all four shafts and four roof crowns of the Tripo scan in a common
frame. The unrelated floating skyline is excluded. The 56 peaked sails
span four independent stands. The southwest and southeast photos and the
aerial plan show the interrupted bowl and the open gap at each shaft.
"""

from math import asin, cos, pi, sin, tau

from mathutils import Matrix, Vector

from courtyard import repeat
from gardens import Assembly, circular, flight, rails, slab
from industrial import lettering
from mesh import Part, placement


REFERENCE = (Matrix.Translation((-7.638, 8.757, 51.765))
             @ Matrix.Rotation(-0.001747, 4, "X") @ Matrix.Rotation(0.028506, 4, "Y")
             @ Matrix.Rotation(-pi / 2 - 0.048531, 4, "Z") @ Matrix.Scale(420.326, 4))
DIRECTION = (-0.303, -1, 0.53)
SUN = (0.571, 0.816, -1)
BACKDROP = (0.362, 0.391, 0.412, 1)
EXPOSURE = -0.289
DETAILS = (
    ("torch", "东北角 · 火炬塔与索膜", (97.7, -74.46, 26.679), (0.719, -1, 0.302), 89.662),
    ("pitch", "八道跑道 · 双层看台", (0, 0, 12.718), (-0.038, -0.253, 1), 266.831),
)

NAME = "武汉体育中心"
WHITE = "tvWhite"
FRAME = "paleGranite"
CONCRETE = "granite"
TRUSS = "bridgeSteel"
RED = "jhRed"
DARK = "tvScreen"
AX = 280.414 / 2
AY = 248.01 / 2
HEIGHT = 54.681
TX, TY = 97.751, 74.386
PLAZA = 6.72
Z = Vector((0, 0, 1))
SIGNS = (-1, 1)


def sheet(part, rows, reverse=False):
    """First index goes from inside to outside, second across a bay."""
    m = len(rows[0])
    faces = []
    for k in range(len(rows) - 1):
        for j in range(m - 1):
            a = k * m + j
            quad = (a, a + m, a + m + 1, a + 1)
            faces.append(quad[::-1] if reverse else quad)
    part.solid([p for row in rows for p in row], faces)


def line(part, points, width, depth=None):
    for a, b in zip(points, points[1:]):
        part.beam(a, b, width, depth)


def inner(side, t):
    """Independent catenaries of the two long and two short inner edges."""
    u = t * t
    if side:
        return Vector((72.45 * sin(1.053 * t) / sin(1.053),
                       -71.462 + u * (19.907 + 3.201 * u), 46.71 - 20.43 * u))
    return Vector((46.1 * sin(1.028 * t) / sin(1.028), -102 + 23.504 * u, 30.5 - 4.22 * u))


def outside(side, t, inset=0):
    """Set out circular arcs from the measured tower bays, independent of the inner edge."""
    centre, radius, angle = (0, AY, 0.853) if side else (AX - 84.2, 84.2, 0.938)
    v = Vector((sin(angle * t), -cos(angle * t), 0))
    return v * (radius - inset) + Vector((0, -centre, 0))


def heel(side, t):
    return outside(side, t) + Z * (36.631 - 12.313 * t * t if side else 26.27 - 2.363 * t * t)


def apex(side, t):
    elevation = HEIGHT - 21.517 * t * t if side else 38.993 - 6.294 * t * t
    return outside(side, t, 1.447 if side else 4.176) + Z * (elevation - 0.239)


def truss(unit, side, web, a, b):
    """Radial cantilever between the bottom chord and the tension ring."""
    metal = unit.part("索桁 · 悬挑", TRUSS)
    lower = unit.part("索桁 · 下弦", FRAME)
    if web:
        metal.beam(a - Z * 0.736, b - Z * 0.877, 0.464, 0.762)
        return
    top, bottom = [], []
    steps = 16 if side else 12
    for i in range(steps + 1):
        d = i / steps
        p = a.lerp(b, d)
        height = 0.928 + 1.023 * sin(pi * d)
        top.append(p - Z * 0.281)
        bottom.append(p - Z * height)
    line(metal, top, 0.192)
    line(lower, bottom, 0.159)
    for i in range(steps):
        p, q = top[i], bottom[i]
        metal.beam(p, q, 0.075)
        metal.beam(p if i % 2 else q, bottom[i + 1] if i % 2 else top[i + 1], 0.098)


def sails(unit, web, side, count):
    """The outside sails bow into a second, scalloped membrane under each peak."""
    fabric = unit.part("索膜 · 伞面", WHITE)
    skirts = unit.part("索膜 · 三角侧片", "enamelWhite")
    fabric.smooth_angle = 31
    skirts.smooth_angle = 24
    crest = unit.part("索膜 · 脊索", WHITE)
    beam = unit.part("索膜 · 环梁", FRAME)
    tie = unit.part("索膜 · 谷索", TRUSS)
    pole = unit.part("索膜 · 立柱", FRAME)
    crown = []
    n, m = (4, 4) if web else (12, 12)
    for i in range(count):
        t0, t1 = i * 2 / count - 1, (i + 1) * 2 / count - 1
        mid = (t0 + t1) / 2
        high = apex(side, mid)
        crown.append(high)
        left, right = heel(side, t0), heel(side, t1)
        peak = high - Z * (1.416 if side else 1.187)
        valleys = [t0 + (t1 - t0) * j / n for j in range(n + 1)]
        # Loft up to the ridge, without filling in the sky between peaks.
        roof = []
        for k in range(m + 1):
            d = k / m
            row = []
            for j, t in enumerate(valleys):
                s = 1 - abs(2 * j / n - 1)
                p = inner(side, t).lerp(heel(side, t), d)
                q = peak - heel(side, mid)
                sag = sin(d * pi) * s * (1.953 if side else 0.943)
                row.append(p + q * (s * d ** 3.2) - Z * sag)
            roof.append(row)
        sheet(fabric, roof)
        hem = [left.lerp(right, j / n) + Z * (1.462 * sin(pi * j / n)) for j in range(n + 1)]
        outer = []
        for k in range(m):
            u = k / m
            line_in = []
            for j, bottom in enumerate(hem):
                inward = sin(pi * j / n) * sin(pi * u) * 0.837
                line_in.append(bottom.lerp(peak, u) - outside(side, mid).normalized() * inward)
            outer.append(line_in)
        sheet(skirts, outer, reverse=True)
        skirts.solid([*outer[-1], peak], [(j, j + 1, n + 1) for j in range(n)])
        for v in (left, right):
            crest.beam(v, high, 0.476 if web else 0.416)
        beam.beam(left, right, 0.481)
        if not web:
            line(tie, hem, 0.098)
            crest.beam(peak - Z * 0.326, high, 0.491)
            line(tie, [row[0] for row in roof], 0.119)
            line(crest, [row[n // 2] for row in roof], 0.135)
            line(beam, roof[0], 0.247)
            line(tie, [p - Z * 0.967 for p in roof[0]], 0.165)
            for a, b in zip(roof[0], roof[0][1:]):
                tie.beam(a, b - Z * 0.967, 0.07)
        else:
            beam.beam(roof[0][0], roof[0][-1], 0.31, 0.633)
        # Each of the 56 king posts is set below a peak and braced into two valleys.
        head = (left + right) / 2
        stem = outside(side, mid, 13.891 if side else 3.227)
        foot = stem + Z * PLAZA
        joint = stem + Z * (head.z - (5.168 if side else 9.749))
        pole.beam(foot, joint, 1.323 if side else 0.881, 1.19)
        for v in (left, right):
            crest.beam(joint, v, 0.417 if side else 0.354)
        if side:
            # Keep the concrete corbel behind the curved fascia. A narrower
            # steel clevis continues out to the exposed membrane chord.
            corbel = head + (joint - head).normalized() * 2.83
            pole.beam(joint, corbel, 1.026, 1.637)
            if not web:
                crest.beam(corbel - (corbel - joint).normalized() * 0.21, head, 0.265, 0.337)
        else:
            pole.beam(joint, head, 0.867, 0.908)
        if side and not web:
            # Tie the two lower anchor points into the edge of the concrete frame.
            socket = outside(True, mid, 1.703) + Z * (head.z - 3.992)
            for v in (left, right):
                crest.beam(socket, v, 0.326)
            pole.beam(socket, joint, 0.686, 0.791)
        if side:
            # Keep the rake beams under their own stand, clear of the lower seats.
            p = seat(True, True, mid, 0.111) - 1.937 * Z
            q = seat(True, True, mid, 0.955) - 2.029 * Z
            pole.beam(p, q, 1.173, 1.529)
            pole.beam(q, joint, 1.466, 1.189)
    for i in range(count + 1):
        t = i * 2 / count - 1
        truss(unit, side, web, inner(side, t), heel(side, t))
    # The main catenary goes over the saddle on the centreline between the two central peaks.
    crown.insert(count // 2, apex(side, 0))
    ends = [outside(side, s, 1.643) + 32.127 * Z for s in SIGNS]
    line(crest, [ends[0], *crown, ends[1]], 0.538, 0.478)
    if not web:
        line(tie, [p - Z * 0.692 for p in crown], 0.129)
        for a, b in zip(crown, crown[1:]):
            for j in range(13):
                p = a.lerp(b, j / 13)
                tie.beam(p, p - Z * 0.658, 0.065)


def seat(side, upper, t, d):
    """Each stand has room for its own open evacuation passages beside the towers."""
    u = t * t
    if side:
        if upper:
            a = (69.761 * t, -76.887 + 21.433 * u, 14.21)
            b = (86.667 * t, -115.83 + 32.113 * u, 35.53 - 12.217 * u)
        else:
            a = (67.128 * t, -59.162 + 14.847 * u, 1.609)
            b = (75.334 * t, -79.51 + 21.604 * u, 11.806)
    else:
        a = (39.538 * t, -95.644 + 19.536 * u, 1.609)
        b = (55.218 * t, -125.232 + 30.459 * u, 17.24)
    return Vector(a).lerp(Vector(b), d)


def stands(unit, web, side, count):
    concrete = unit.part("看台 · 梁板", FRAME)
    shell = unit.part("看台 · 基座", CONCRETE)
    stair = unit.part("看台 · 走道", "wtStone")
    red = unit.part("看台 · 排椅", RED)
    riser = unit.part("看台 · 层差", "qcRed")
    hall = unit.part("看台 · 通道", DARK)
    glass = unit.part("看台 · 厢房", "tvGlass")
    rim = unit.part("看台 · 白边", WHITE)
    panels = count * (1 if web else 3)
    ts = [j * 2 / panels - 1 for j in range(panels + 1)]

    for upper in ((False, True) if side else (False,)):
        first = [seat(side, upper, t, 0) for t in ts]
        last = [seat(side, upper, t, 1) for t in ts]
        sheet(concrete, [[p - 1.34 * Z for p in first], first])
        sheet(concrete, [[p - 1.842 * Z for p in last], last], reverse=True)
        if upper:
            sheet(concrete, [[p - Z for p in first], [p - 1.726 * Z for p in last]], reverse=True)
            sheet(glass, [[p - Z * 2.66 for p in first], [p - 1.31 * Z for p in first]])
            if not web:
                for p in first:
                    concrete.beam(p, p - 2.713 * Z, 0.234)
        else:
            sheet(shell, [[Vector((p.x, p.y, 0.042)) for p in last], last], reverse=True)
            # The two side walls stop at the openings for ambulances and teams.
            for s in (0, -1):
                a, b = first[s], last[s]
                shell.solid([a, b, (b.x, b.y, 0.065), (a.x, a.y, 0.065)], [(0, 1, 2, 3)])
        if web:
            sheet(red, [first, last])
        else:
            steps = 44 if upper else 24 if side else 35
            for j in range(steps):
                row = [seat(side, upper, t, j / steps) for t in ts]
                far = [seat(side, upper, t, (j + 1) / steps) for t in ts]
                edge = [Vector((a.x, a.y, b.z)) for a, b in zip(row, far)]
                sheet(riser, [row, edge])
                sheet(red, [edge, far])
        # Open stair aisles and the dark mouths of the access tunnels.
        for j in range(1, count * (1 if web else 2)):
            t = 2 * j / (count * (1 if web else 2)) - 1
            pos = seat(side, upper, t, 0)
            q = seat(side, upper, t, 1)
            stair.beam(pos + 0.231 * Z, q + 0.231 * Z, 0.906 if web else 0.73, 0.556)
            if (j if web else j // 2) % 2 != 1 or not web and j % 2:
                continue
            offset = 0.214 if upper else 0.617
            q0 = pos.lerp(q, offset - 0.067)
            q1 = pos.lerp(q, offset + 0.109)
            hall.beam(q0 + 0.287 * Z, q1 + 0.287 * Z, 3.039, 0.469)
            if not web:
                axis = Vector((q.y - pos.y, pos.x - q.x, 0)).normalized()
                for s in SIGNS:
                    h = axis * (s * 1.562)
                    concrete.beam(q0 + h + 0.381 * Z, q1 + h + 0.381 * Z, 0.189, 0.911)
                rim.beam(q1 + 0.619 * Z + 1.651 * axis, q1 + 0.619 * Z - 1.651 * axis, 0.189, 0.491)
        if not web:
            line(rim, [v + Z * 0.409 for v in first], 0.109)
            line(concrete, [v + Z * 0.253 for v in last], 0.217, 0.591)
    if not side:
        # A single scoreboard hangs below the inner chord over each end stand.
        for x in (-4.377, 4.377):
            concrete.beam((x, -104.42, 22.111), (x, -104.42, 30.12), 0.278)
        slab(concrete, 0, -104.44, 11.566, 0.873, 21.253, 27.371)
        slab(hall, 0, -104.005, 10.642, 0.163, 21.518, 27.119)


def ribbons(unit, side, web, count):
    """Three thin rising bands were added to the open framework before the 2019 Games."""
    pale = unit.part("外圈 · 飘带", WHITE)
    backing = unit.part("外圈 · 压缝", TRUSS)
    upper = unit.part("外圈 · 看台外缘", FRAME)
    n = count * (2 if web else 6)
    ts = [j * 2 / n - 1 for j in range(n + 1)]
    for i in range(3):
        bands = [[], []]
        for t in ts:
            lift = cos(t * pi * 0.5) ** 1.86 if side else 0.059 * (1 - t * t)
            strip = 2.038 - 1.063 * lift
            h = PLAZA + 3.422 + lift * 15.671 + (strip + 0.398) * i
            p = outside(side, t, -0.516 - 4.837 * t * t) + Z * h
            for k in range(2):
                bands[k].append(p + k * strip * Z)
        sheet(pale, bands, reverse=True)
        if not web:
            line(backing, bands[0], 0.071)
            line(backing, bands[1], 0.086)
        if i == 1:
            for j in range(count):
                t = (2 * j + 1) / count - 1
                tip = bands[0][round((1 + t) * n / 2)]
                p = outside(side, t, 13.891 if side else 3.227)
                backing.beam(tip, p + Z * tip.z, 0.356)

    if side:
        strip = [outside(True, t, 2.317) + Z * (36.291 - 12.312 * t * t) for t in ts]
        bottom = [v - Z * (4.926 - 1.114 * t * t) for t, v in zip(ts, strip)]
        sheet(upper, [bottom, strip], reverse=True)
        if not web:
            line(backing, bottom, 0.162)
        # Short radial ribs and cantilevered beams behind the stucco fascia.
        for j in range(count + 1):
            t = j * 2 / count - 1
            v = outside(True, t, 2.54) + Z * (heel(True, t).z - 2.17)
            w = seat(True, True, t, 1)
            upper.beam(v, w - 1.956 * Z, 0.876, 1.188)
    else:
        lower = [heel(False, t) - Z * 2.84 for t in ts]
        line(upper, lower, 0.423)
        for j in range(count + 1):
            v = heel(False, 2 * j / count - 1)
            upper.beam(v - Z * 0.877, v - Z * 2.84, 0.18)


def corner(unit, side, web, sign):
    """Two intermediate radial trusses at each shaft complete the 68-truss roof."""
    membrane = unit.part("转角 · 补片", WHITE)
    rails_at = unit.part("转角 · 环索", TRUSS)
    a = inner(side, sign)
    b = heel(side, sign)
    mid = Vector((75.474, -47.197, 26.28) if side else (47.197, -75.474, 26.28))
    head = Vector((TX, -TY, 28.335) if side else (TY, -TX, 28.335))
    mid.x *= sign
    head.x *= sign
    saddle = a.lerp(mid, 0.651)
    shoulder = b.lerp(head, 0.551)
    truss(unit, side, web, saddle, shoulder)
    sheet(membrane, [[a, saddle, mid], [b, shoulder, head]], reverse=sign < 0)
    rails_at.beam(a, mid, 0.268)
    rails_at.beam(b, head, 0.529)
    rails_at.beam(outside(side, sign, 1.643) + 32.127 * Z, head + 3.792 * Z, 0.478)


def roof_and_bowl(web):
    for side, count, angle in ((True, 16, 0), (False, 12, pi / 2)):
        unit = Assembly(NAME)
        sails(unit, web, side, count)
        for sign in SIGNS:
            corner(unit, side, web, sign)
        stands(unit, web, side, count)
        ribbons(unit, side, web, count)
        repeat(unit, [placement((0, 0, 0), angle + i * pi) for i in range(2)])


def towers(site, web):
    """Three concrete shafts retain their flared open rims. The fourth carries the cauldron."""
    unit = Assembly(NAME)
    drum = unit.part("井筒 · 预制块", FRAME)
    opening = unit.part("井筒 · 内口", DARK)
    rim = unit.part("井筒 · 圈梁", TRUSS)
    cap = unit.part("井筒 · 塔冠", WHITE)
    sides = 18 if web else 48
    drum.lathe([(4.981, 0.079), (4.981, 35.211), (5.741, 39.218), (5.788, 40.552),
                (5.069, 40.552), (5.051, 37.641)], sides=sides)
    opening.cylinder(0, 0, 37.628, 37.846, 5.132, sides)
    rim.cylinder(0, 0, 37.581, 37.801, 5.572, sides)
    cap.lathe([(5.818, 40.302), (5.853, 40.573), (5.067, 40.573),
               (5.081, 40.298)], sides=sides, cap_bottom=False, cap_top=False)
    for j in range(8):
        h = 8.423 + 3.918 * j
        slab(opening, 0, -4.984, 1.798, 0.143, h, h + 1.82)
        if not web:
            for x in (-0.299, 0.299):
                slab(cap, x, -5.052, 0.078, 0.084, h, h + 1.824)
            cap.box((0, -5.061, h + 0.911), (1.807, 0.081, 0.079))
            rim.cylinder(0, 0, h - 0.53, h - 0.493, 4.995, sides)
    repeat(unit, [placement((TX, TY, 0), pi), placement((-TX, TY, 0), -pi / 2),
                  placement((-TX, -TY, 0))])

    x, y = TX, -TY
    core = site.part("火炬塔 · 内筒", TRUSS)
    circular(core, x, y, [(4.279, 0.071), (4.279, 30.317), (4.76, 39.672)], sides)
    core.cylinder(x, y, PLAZA, PLAZA + 0.465, 10.265, sides)
    if not web:
        for i in range(36):
            z = 7.171 + i * 0.909
            core.cylinder(x, y, z, z + 0.113, 4.868, 32)
        for j in range(2):
            site.part("火炬塔 · 顶圈", DARK).cylinder(x, y, 39.638 + j * 1.341, 39.87 + j * 1.341,
                                                      5.286, 32)
        for i in range(12):
            a = i * pi / 6
            core.cylinder(x + 4.61 * cos(a), y + 4.61 * sin(a), 39.79, 41.07, 0.095, 8)
    # Curving open steel petals wrap around the former north tower. No live flame.
    unit = Assembly(NAME)
    silver = unit.part("火炬塔 · 花瓣", "enamelWhite")
    ties = unit.part("火炬塔 · 斜撑", CONCRETE)
    veil = unit.part("火炬塔 · 折面", "tvSteel")

    def bend(t, s):
        angle = t * 0.931 + s * 0.57
        neck = 4.873 + 16.3 * (t - 0.476) ** 2
        h = PLAZA + 0.371 + (46.097 - PLAZA - 0.371) * t - 4.308 * s * s * t ** 4
        return Vector((neck * sin(angle), -neck * cos(angle), h))

    n, m = (8, 4) if web else (32, 12)
    grid = [[bend(k / n, j * 2 / m - 1) for j in range(m + 1)] for k in range(n + 1)]
    for j in (0, m):
        line(silver, [row[j] for row in grid], 0.392)
    line(silver, grid[-1], 0.406)
    for k, row in enumerate(grid[:-1]):
        if k % (2 if web else 1) == 0:
            ties.beam(row[0], row[-1], 0.168)
        if not web:
            line(silver, row, 0.082)
            ties.beam(row[0], grid[k + 1][-1], 0.089)
    if not web:
        for j in (1, m - 1):
            line(silver, [row[j] for row in grid], 0.131)
        sheet(veil, [row[3:-3] for row in grid[:18]], reverse=True)
    repeat(unit, [placement((x, y, 0), i * tau / 6) for i in range(6)])


def track_and_pitch(site, web):
    track = site.part("场地 · 塑胶", "wtTrim")
    lawn = site.part("场地 · 草坪", "pineNeedles")
    stripe = site.part("场地 · 草纹", "glaze")
    mark = site.part("场地 · 界线", WHITE)
    n = 16 if web else 56

    def lane(r, h):
        return [(s * (42.195 + r * sin(i * pi / n)), -s * r * cos(i * pi / n), h)
                for s in (1, -1) for i in range(n + 1)]

    ring = [(x, y) for x, y, _ in lane(56.71, 0)]
    track.prism(ring, 0.043, 0.147 if web else 0.159)
    for j in range(9):
        r = 36.5 + j * 1.22
        w = 0.169 if web else 0.112
        loops = [lane(r + offset, 0.183) for offset in (0, w)]
        sheet(mark, [[*row, row[0]] for row in loops])
        if not web:
            for end in SIGNS:
                mark.box((50.736 * end, 36.5 + j * 1.22, 0.187), (17.11, w, 0.024))
            a = (tau * 1.22 * j) / r
            for angle in (a, a / 2):
                mark.beam((42.195 + r * sin(angle), -r * cos(angle), 0.191),
                          (42.195 + (r + 1.22) * sin(angle), -(r + 1.22) * cos(angle), 0.191), 0.078)
    for x in (-57.73, -42.195, 42.195):
        mark.box((x, 41.82, 0.189), (0.12, 11.064, 0.035))
    slab(lawn, 0, 0, 109.33, 71.591, 0.148 if web else 0.142, 0.204)
    for j in range(9):
        slab(stripe, -49.584 + j * 11.667, 0, 5.833, 67.94, 0.203, 0.219)

    def pitch_line(x0, y0, x1, y1):
        mark.beam((x0, y0, 0.236), (x1, y1, 0.236), 0.213 if web else 0.14, 0.037)

    def arc(x, y, radius, a=0, b=tau):
        count = int(2 * n * abs(b - a) / tau) + 1
        row = []
        for r in (radius - 0.081, radius + 0.081):
            row.append([(x + r * cos(a + (b - a) * j / count), y + r * sin(a + (b - a) * j / count),
                         0.227) for j in range(count + 1)])
        sheet(mark, row)

    pitch_line(0, -34, 0, 34)
    arc(0, 0, 9.15)
    mark.cylinder(0, 0, 0.228, 0.253, 0.217, 8)
    for s in SIGNS:
        x = 52.5 * s
        pitch_line(-52.5, 34 * s, 52.5, 34 * s)
        pitch_line(x, -34, x, 34)
        for d, w in ((16.5, 20.16), (5.5, 9.16)):
            a = x - s * d
            for u in SIGNS:
                pitch_line(x, u * w, a, u * w)
            pitch_line(a, -w, a, w)
        q = pi / 2 - asin(5.5 / 9.15)
        mid = pi if s > 0 else 0
        arc(x - s * 11, 0, 9.15, mid - q, mid + q)
        mark.cylinder(x - s * 11, 0, 0.226 if web else 0.2, 0.254, 0.197, 8)
        mark.beam((x, -3.66, 2.676), (x, 3.66, 2.676), 0.148)
        a = x + s * 1.929
        for j in SIGNS:
            y = j * 3.66
            mark.beam((x, y, 0.22), (x, y, 2.676), 0.146)
            if not web:
                mark.beam((x, y, 2.676), (a, y, 2.284), 0.087)
                mark.beam((a, y, 0.213), (a, y, 2.284), 0.084)
        if not web:
            for k in range(20):
                y = -3.66 + k * 7.32 / 19
                mark.beam((a, y, 0.218), (a, y, 2.284), 0.018)
            for k in range(7):
                h = 0.218 + k * 2.066 / 6
                mark.beam((a, -3.66, h), (a, 3.66, h), 0.016)


def concourse(site, web):
    """Raised oval circulation deck. Keep the undercroft open around the four stairs."""
    platform = site.part("架空廊 · 平台", CONCRETE)
    edge = site.part("架空廊 · 外缘", FRAME)
    wall = site.part("架空廊 · 侧板", "cityShade")
    steel = site.part("架空廊 · 栏杆", TRUSS)
    n = 64 if web else 152

    def loop(x, y, h):
        return [(x * cos(i * tau / n), y * sin(i * tau / n), h) for i in range(n)]

    base = Part(NAME + " / 场地 · 地台", CONCRETE)
    base.prism([(x, y) for x, y, _ in loop(151.146, 136.281, 0)], -6, 0.067)
    base.finish()["terrain_skirt"] = True
    inner_ring = loop(118.889, 86.377, PLAZA)
    outer_ring = loop(150.643, 135.761, PLAZA)
    sheet(platform, [[*row, row[0]] for row in (inner_ring, outer_ring)])
    low = loop(150.643, 135.761, PLAZA - 1.596)
    sheet(edge, [[*row, row[0]] for row in (low, outer_ring)], reverse=True)
    low_inner = loop(118.889, 86.377, PLAZA - 1.596)
    sheet(wall, [[*row, row[0]] for row in (low_inner, inner_ring)])
    sheet(wall, [[*row, row[0]] for row in (low_inner, low)], reverse=True)
    if not web:
        # Breaks in the guardrail align with the elevated bridge landings.
        for a, b in zip(outer_ring, outer_ring[1:] + outer_ring[:1]):
            x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            if abs(x) < (44 if y < 0 else 27) or abs(y) < (64 if x > 0 else 23):
                continue
            rails(steel, [a, b], height=1.063, pitch=1.793, width=0.087)

    if not web:
        # Leave the pedestrian lanes clear. Expansion joints stop short of the deck lip.
        groove = site.part("架空廊 · 伸缩缝", TRUSS)
        for j, (a, b) in enumerate(zip(outer_ring, inner_ring)):
            if j % 2:
                continue
            p = Vector(a).lerp(Vector(b), 0.011) + Z * 0.007
            q = Vector(a).lerp(Vector(b), 0.571) + Z * 0.007
            groove.beam(p, q, 0.064, 0.021)
        standard = Assembly(NAME)
        mast = standard.part("架空廊 · 路灯", TRUSS)
        mast.cylinder(0, 0, PLAZA - 0.075, PLAZA + 3.663, 0.079, 8)
        standard.part("架空廊 · 灯珠", "enamelWhite").lathe(
            [(0.149, PLAZA + 3.636), (0.237, PLAZA + 4.016), (0.246, PLAZA + 4.076)], sides=8)
        lamps = []
        for i in range(48):
            t = i * tau / 48
            x, y = 148.958 * cos(t), 134.238 * sin(t)
            if abs(x) > (44 if y < 0 else 27) and abs(y) > (64 if x > 0 else 23):
                lamps.append(placement((x, y, 0)))
        repeat(standard, lamps)

    support = Part(NAME + " / 架空廊 · 柱列", FRAME)
    slab(support, 0, 0, 1.29, 1.611, 0.016, PLAZA - 1.426)
    support.box((0, 0, PLAZA - 1.888), (2.238, 11.151, 0.795))
    support.instance([placement((140.562 * cos(i * tau / 64), 126.608 * sin(i * tau / 64), 0),
                                pi / 2 + i * tau / 64) for i in range(64)])

    for angle, half_span, inside, landing in ((0, 44.01, 126.372, 151.826), (pi / 2, 64.101, 132.335, 155.011),
                                               (pi, 26.632, 131.76, 144.38), (-pi / 2, 23.12, 146.541, 154.929)):
        unit = Assembly(NAME)
        deck = unit.part("广场 · 登临平台", CONCRETE)
        steps = unit.part("广场 · 大踏步", FRAME)
        slab(deck, 0, -(inside + landing) / 2, 2 * half_span, landing - inside, PLAZA - 1.477, PLAZA + 0.029)
        if angle == pi / 2:
            # Two narrow flights leave a sheltered service bay on the north side.
            runs = [(0, 12.366)] if web else [(-4.461, 4.111), (4.461, 4.111)]
        else:
            runs = [(0, 2 * half_span)]
        for centre, width in runs:
            flight(steps, centre, -landing - 15.287, width, 15.287, 0.019, PLAZA + 0.031, 12 if web else 40)
            if not web:
                divisions = max(1, int(width / 7.01))
                for k in range(divisions + 1):
                    x = centre - width / 2 + k * width / divisions
                    rails(unit.part("广场 · 扶手", TRUSS),
                          [(x, -landing - 15.287, 0.103), (x, -landing, PLAZA + 0.069)],
                          height=1.057, pitch=2.33, width=0.079)
        for j in range(9):
            x = half_span * (j - 4) * 0.229
            slab(deck, x, -landing + 2.843, 1.328, 1.878, 0.001, PLAZA - 1.377)
        repeat(unit, [placement((0, 0, 0), angle)])


def wrap_bands(site, web):
    """Return the three horizontal bands around each shaft to the next stand."""
    pale = site.part("外圈 · 过渡带", WHITE)
    left = outside(True, 1, -5.353)
    end = outside(False, -1, -5.353)
    right = Vector((-end.y, end.x, 0))
    steps = 3 if web else 8
    for x_sign in SIGNS:
        for y_sign in SIGNS:
            path = []
            for j in range(steps + 1):
                t = j / steps
                vector = (-5.16, 4.114, 0) if x_sign == y_sign == 1 else (0.306, -0.391, 0)
                p = left.lerp(right, t) + Vector(vector) * sin(t * pi)
                path.append(Vector((x_sign * p.x, y_sign * p.y, 0)))
            for k in range(3):
                z = PLAZA + 3.422 + k * 2.436
                sheet(pale, [[v + Z * (z + h) for v in path] for h in (0, 2.038)],
                      reverse=x_sign == y_sign)


def gates(site, web):
    """East numbered entrances and the fine red sunbreaks on the west side."""
    passage = site.part("门厅 · 暗口", DARK)
    beam = site.part("门厅 · 过梁", FRAME)
    blue = site.part("门厅 · 分区", "cobalt")
    white = site.part("门厅 · 标牌", WHITE)
    unit = Assembly(NAME)
    pier = unit.part("门厅 · 门柱", FRAME)
    slab(pier, 0, 0, 1.429, 5.963, PLAZA - 0.322, 21.766)
    pier.box((0, 0, 12.298), (13.012, 2.16, 1.12))
    poses = []
    for j in range(-8, 8):
        t = (j + 0.5) / 8
        p = outside(True, t, 11.848)
        poses.append(placement(p, t * 0.853))
    repeat(unit, poses)
    unit = Assembly(NAME)
    stair = unit.part("门厅 · 踏步", FRAME)
    flight(stair, 0, -3.376, 5.301, 9.911, PLAZA - 0.037, 11.717, 11 if web else 29)
    repeat(unit, [placement(outside(True, i / 8, 10.513), 0.853 * i / 8) for i in (-5, -3, -1, 1, 3, 5)])
    slab(passage, 0, -102.854, 52.731, 0.777, PLAZA, 18.724)
    slab(beam, 0, -108.984, 37.611, 6.277, 16.418, 17.506)
    for s, name in ((-1, "C4"), (1, "C5")):
        x = s * 12.178
        slab(blue, x, -113.261, 10.767, 0.547, 14.328, 16.241)
        if not web:
            lettering(white, name, x, -113.572, 15.307, 2.876, 1.217, 0.159)
            for i in SIGNS:
                slab(beam, x + 4.666 * i, -112.751, 0.18, 1.522, 12.677, 16.401)
            slab(blue, x, -112.761, 9.974, 0.224, 12.819, 13.637)
    blade = Part(NAME + " / 门厅 · 红色遮阳", "qcRed")
    slab(blade, 0, 0, 0.323, 1.097, PLAZA - 0.084, 14.511)
    n = 47 if web else 95
    blade.instance([placement(-outside(True, t, 5.808), pi + 0.853 * t)
                    for i in range(n) if abs(t := (i / (n - 1) - 0.5) * 1.72) > 0.104])


def portals(site, web):
    """Continuous gallery behind the C gates and western red fins."""
    shell = site.part("门厅 · 通廊", CONCRETE)
    glass = site.part("门厅 · 西侧幕墙", "tvGlass")
    trim = site.part("门厅 · 护栏", FRAME)
    n = 26 if web else 72
    for sign in SIGNS:
        ts = [1.826 * (i / n - 0.5) for i in range(n + 1)]
        lip = 11.78 if sign == 1 else 5.11
        edge = [outside(True, t, lip) * sign for t in ts]
        back = [outside(True, t, 23.117) * sign for t in ts]
        z = 12.496 if sign == 1 else 15.038
        sheet(shell, [[p + Z * z for p in row] for row in (back, edge)])
        sheet(trim, [[p + Z * h for p in edge] for h in (z - 0.854, z + 0.376)], reverse=True)
        if sign < 0:
            sheet(glass, [[p + Z * h for p in back] for h in (PLAZA, z - 0.071)], reverse=True)
        if not web:
            line(trim, [p + Z * (z + 1.161) for p in edge], 0.105)
            for p in edge:
                trim.beam(p + Z * (z + 0.224), p + Z * (z + 1.162), 0.087)


def build(web=False):
    site = Assembly(NAME)
    concourse(site, web)
    track_and_pitch(site, web)
    roof_and_bowl(web)
    towers(site, web)
    wrap_bands(site, web)
    gates(site, web)
    portals(site, web)
    return site.finish()
