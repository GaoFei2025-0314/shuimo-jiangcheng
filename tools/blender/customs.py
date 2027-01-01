"""Hankow Customs House in metres, principal elevation facing -Y.

The Tripo sections at 45–65% height span about 0.15 of total height.
The entrance, shaft setback and bay spacing follow the three ground views.
Both editions share the axes, courses, openings and clock centres.
"""

from math import atan2, cos, pi, sin, tau

from civic import _arch_trim, _course, _disc, _point, _round, _section, _sides, _stairs
from mesh import Part, placement
from tower import raised_inscription

CY = -6.6
SHAFT = 6.8
FRONT = -13.0
STONE, TRIM, GLASS, IRON = "jhGranite", "jhTrim", "jhWindow", "plaqueInk"
BAYS = (6.22, 9.94, 13.66)
COLUMNS = (2.78, 4.36, 8.08, 11.8)
SIGNS = (-1, 1)


def _panel(part, u, y, z, w, h, face=(0, 0, 0)):
    """A thin inlay on a surface, normal pointing out of the facade."""
    part.solid(
        [_point(*face, u + a * w / 2, y, z + b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
        [(0, 1, 2, 3)],
    )


def _arc(part, u, y, z, inner, outer, steps, end=tau, start=0, depth=0):
    for i in range(steps):
        a, b = (start + (end - start) * j / steps for j in (i, i + 1))
        band = [(u + r * cos(t), z + r * sin(t)) for r, t in ((inner, a), (outer, a), (outer, b), (inner, b))]
        if depth:
            _section(part, 0, y, 0, band, 0, depth)
        else:
            part.solid([(x, y, h) for x, h in band], [(0, 1, 2, 3)])


def _repeat(parts, poses):
    for part in parts:
        part.instance(poses)


def _colonnade(web):
    shaft = Part("柱廊 · 巨柱与柱础", STONE, smooth_angle=34)
    caps = Part("柱廊 · 科林斯柱头", TRIM)
    _course(caps, [(2.54, 1.54, 1.54), (3.42, 1.54, 1.54), (3.58, 1.64, 1.64), (3.75, 1.64, 1.64)])
    rings = [(3.75, 0.76), (3.88, 0.76), (4, 0.65), (14, 0.5), (14.17, 0.57), (14.32, 0.57), (15.02, 0.78)]
    if not web:
        rings[2:3] = [
            (3.93, 0.72),
            (3.95, 0.65),
            (4, 0.65),
            (4.03, 0.7),
            (4.1, 0.7),
            (4.13, 0.63),
            (7.3, 0.62),
            (10, 0.574),
            (13.86, 0.505),
            (13.9, 0.54),
            (13.98, 0.54),
        ]
        # Two staggered tiers of leaves, with rolled corners under the abacus.
        for level in range(2):
            for i in range(12):
                a = (i + level * 0.5) * tau / 12
                z = 14.08 + 0.32 * level
                leaf = [
                    (-0.07, z),
                    (0.07, z),
                    (0.133, z + 0.26),
                    (0.09, z + 0.38),
                    (0, z + 0.45),
                    (-0.09, z + 0.38),
                    (-0.133, z + 0.26),
                ]
                _section(caps, 0, 0, a, leaf, -0.62 - 0.095 * level, -0.51)
                caps.beam(
                    _point(0, 0, a, 0, -0.62 - 0.095 * level, z + 0.12),
                    _point(0, 0, a, 0, -0.68 - 0.095 * level, z + 0.36),
                    0.055,
                )
        for i in range(4):
            a = i * pi / 2
            for s in SIGNS:
                _disc(caps, (0, 0, a), s * 0.556, 14.87, 0.15, -0.752, -0.45, 14)
                _disc(shaft, (0, 0, a), s * 0.556, 14.87, 0.082, -0.785, -0.74, 12)
        caps.box((0, 0, 15.06), (1.55, 1.55, 0.14))
    _round(shaft, rings, 12 if web else 36)
    _course(caps, [(15.02, 1.44, 1.44), (15.25, 1.62, 1.62), (15.38, 1.62, 1.62)])
    poses = [placement((s * x, FRONT + 0.55, 0)) for s in SIGNS for x in COLUMNS]
    poses += [placement((s * 16.56, y, 0)) for s in SIGNS for y in (-6.6, -2.85, 0.9)]
    _repeat((shaft, caps), poses)


def _windows(web, poses, front):
    # One stack per bay. The balconies and pediments project into the loggia.
    glazing = Part("窗间 · 窗玻璃", GLASS)
    iron = Part("窗间 · 分格与铁栏", IRON)
    trim = Part("窗间 · 窗楣与挑台", TRIM)
    shade = Part("窗间 · 窗洞", "shadow")
    for i, (lo, hi) in enumerate(((0.32, 2.04), (4.03, 6.65), (8.1, 10.71), (12.03, 14.75))):
        z, h = (lo + hi) / 2, hi - lo
        if web:
            _panel(shade, 0, -0.022, z, 1.78, h + 0.24)
            _panel(glazing, 0, -0.053, z, 1.39, h)
            _panel(iron, 0, -0.078, z, 0.066, h)
            _panel(iron, 0, -0.093, hi - 0.78, 1.42, 0.084)
        else:
            # The stepped reveal holds the glass and its applied iron glazing bars.
            shade.box((0, -0.006, z), (1.78, 0.032, h + 0.24))
            glazing.box((0, -0.035, z), (1.39, 0.036, h))
            iron.box((0, -0.061, z), (0.066, 0.034, h))
            iron.box((0, -0.069, hi - 0.78), (1.42, 0.048, 0.084))
        if i == 0:
            continue
        trim.box((0, -0.17, lo - 0.104), (2.14, 0.5, 0.18))
        if not web:
            for s in SIGNS:
                trim.box((s * 0.876, -0.084, z), (0.176, 0.37, h + 0.12))
                trim.box((s * 0.998, -0.092, z), (0.057, 0.26, h + 0.14))
                shade.box((s * 0.755, -0.086, z), (0.08, 0.16, h + 0.08))
            trim.box((0, -0.104, hi + 0.15), (2.04, 0.42, 0.23))
            trim.box((0, -0.12, hi + 0.28), (2.23, 0.54, 0.09))
    pediment = [(-1.16, 6.94), (1.16, 6.94), (1.16, 7.05), (0, 7.64), (-1.16, 7.05)]
    _section(trim, 0, 0, 0, pediment, -0.38, 0.028)
    if not web:
        _section(shade, 0, 0, 0, [(-0.89, 7.08), (0.89, 7.08), (0, 7.51)], -0.403, -0.33)
        _section(trim, 0, 0, 0, [(-0.72, 7.09), (0.72, 7.09), (0, 7.43)], -0.425, -0.38)
        for s in SIGNS:
            trim.beam((0, -0.36, 7.62), (s * 1.19, -0.36, 7.035), 0.11, 0.18)
            trim.box((s * 0.99, -0.236, 11.49), (0.19, 0.46, 0.58))
    if not web and front:
        for i in range(8):
            trim.lathe(
                [(0.073, 0), (0.073, 0.12), (0.049, 0.21), (0.084, 0.29), (0.061, 0.38), (0.07, 0.45)],
                (-0.85 + i * 0.243, -1.648, 2.803),
                sides=8,
            )

    trim.box((0, -0.37, 11.74), (2.34, 0.89, 0.29))
    iron.box((0, -0.765, 12.73), (1.98, 0.074, 0.086))
    for i in range(5 if web else 13):
        x = -0.936 + i * 1.872 / (4 if web else 12)
        if web:
            _panel(iron, x, -0.762, 12.31, 0.063, 0.79)
        else:
            iron.box((x, -0.765, 12.31), (0.035, 0.042, 0.804))
    for s in SIGNS:
        iron.box((s * 0.936, -0.397, 12.727), (0.054, 0.766, 0.074))
    if not web:
        for z in (11.99, 12.62):
            iron.box((0, -0.765, z), (1.91, 0.044, 0.044))
            for s in SIGNS:
                iron.box((s * 0.936, -0.397, z), (0.045, 0.766, 0.044))
    if web:
        for s in SIGNS:
            for z in (5.34, 9.405, 13.39):
                _panel(trim, s * 0.855, -0.12, z, 0.15, 2.88)
    _repeat((glazing, iron, trim, shade), poses)


def _body(web):
    body = Part("主楼 · 石墙与基座", STONE)
    trim = Part("主楼 · 檐口和女儿墙", TRIM)
    shade = Part("主楼 · 女儿墙内侧与檐下", "stone")
    body.box((0, 0, 8.76), (30.9, 22.6, 13.24))
    # Corners stand proud of the deep front and side galleries.
    for s in SIGNS:
        for t in SIGNS:
            body.box((s * 16.29, t * 11.62, 8.92), (2.12, 2.76, 12.96))
            body.box((s * 16.29, t * 12.05, 1.35), (2.13, 2.08, 2.05))
            trim.box((s * 16.29, t * 11.62, 15.05), (2.32, 2.96, 0.61))
            if not web:
                for i in range(22):
                    body.box((s * 16.29, t * 11.62, 3.6 + 0.51 * i), (2.16, 2.8, 0.488))
        body.box((s * 16.26, 7.7, 8.87), (1.77, 7.83, 13.02))
        body.box((s * 16.26, -9.81, 8.84), (1.77, 1.92, 13.04))
    # Base windows sit between channelled blocks, with the front stair in the centre.
    body.box((0, 0, 1.26), (30.9, 22.6, 2.52))
    _course(body, [(0, 34.88, 26.31), (0.29, 34.88, 26.31), (0.4, 34.55, 26.08)])
    _course(trim, [(2.18, 34.55, 26), (2.57, 35, 26.39), (2.82, 35, 26.39)])
    openings, front = [], []
    for j, (face, length) in enumerate(_sides(0, 0, 30.9, 22.6)):
        if j % 2 == 0:
            bays = [s * x for s in SIGNS for x in BAYS]
            if j == 2:
                bays += [-2.49, 0, 2.49]
            for u in bays:
                (front if j == 0 else openings).append(placement(_point(*face, u, 0, 0), face[2]))
        else:
            # Columns run between windows. Only the two solid end bays sit flush.
            bays = []
            for y in (-9.8, -7.86, -4.725, -0.975, 2.56, 5.38, 8.7):
                u = y if j == 1 else -y
                bays.append(u)
                v = -1.705 if y == -9.8 or y > 4 else 0
                openings.append(placement(_point(*face, u, v, 0), face[2]))
        for a, b in zip([-length / 2] + sorted(bays), sorted(bays) + [length / 2]):
            if j == 0 and a < 0 < b:
                continue
            w = b - a - (1.53 if abs(a) < length / 2 and abs(b) < length / 2 else 0.81)
            for i in range(1 if web else 4):
                dz = 1.87 if web else 0.47
                body.box(
                    _point(*face, (a + b) / 2, -0.8, 0.39 + dz * (i + 0.5)), (w, 1.79, dz - 0.024), face[2]
                )
        trim.box(_point(*face, 0, -1.46, 18.29), (length + 3.24, 0.68, 1.84), face[2])
        if web:
            for z in (17.98, 18.58):
                _panel(shade, 0, -1.823, z, length + 3.31, 0.048, face)
        else:
            n = round((length + 3) / 0.72)
            for i in range(n):
                u = (i - (n - 1) / 2) * 0.72
                trim.box(_point(*face, u, -2.02, 16.79), (0.31, 0.61, 0.29), face[2])
                for step in (0, 0.24, 0.48):
                    trim.box(_point(*face, u + step, -1.94, 16.34), (0.142, 0.18, 0.153), face[2])
            for z in (17.92, 18.4, 18.88):
                shade.box(_point(*face, 0, -1.815, z), (length + 3.42, 0.042, 0.029), face[2])
    if web:
        _windows(web, openings + front, False)
    else:
        _windows(web, openings, False)
        _windows(web, front, True)
    for s in SIGNS:
        for x in COLUMNS:
            body.box((s * x, FRONT + 0.55, 1.31), (1.79, 1.29, 2.04))
            if not web:
                for i in range(4):
                    trim.box((s * x, FRONT - 0.097, 0.615 + i * 0.47), (1.84, 0.226, 0.417))
        for x in BAYS:
            trim.box((s * x, FRONT + 0.06, 3.324), (2.58, 0.28, 0.139))
    if web:
        for s in SIGNS:
            for x in BAYS:
                for i in range(7):
                    _panel(trim, s * x + (i - 3) * 0.285, -12.87, 3.032, 0.116, 0.47)
    _course(body, [(15.31, 34.67, 26.15), (15.6, 34.94, 26.46), (16.54, 34.94, 26.46)])
    _course(
        trim,
        [
            (16.47, 35.04, 26.51),
            (16.91, 35.59, 27.03),
            (17.07, 36.32, 27.82),
            (17.31, 36.32, 27.82),
            (17.39, 35.33, 26.73),
        ],
    )
    shade.box((0, 0, 17.43), (34.18, 25.08, 0.11))
    for face, length in _sides(0, 0, 33.84, 25.5):
        trim.box(_point(*face, 0, 0, 19.28), (length + 0.81, 0.84, 0.20), face[2])
    if not web:
        for z, w, d, h in [
            (15.66, 35.17, 26.64, 0.108),
            (16.21, 35.17, 26.64, 0.09),
            (16.86, 35.75, 27.26, 0.1),
            (17.39, 36.61, 28.02, 0.109),
        ]:
            trim.box((0, 0, z), (w, d, h))
    for s in SIGNS:
        for t in SIGNS:
            body.box((s * 16.29, t * 12.37, 18.45), (2.13, 1.56, 2.08))
            trim.box((s * 16.29, t * 12.37, 19.51), (2.25, 1.72, 0.18))
    body.finish()
    trim.finish()
    shade.finish()
    _colonnade(web)


def _entrance(web):
    stone = Part("正门 · 券石与门廊", STONE)
    trim = Part("正门 · 拱券与额枋", TRIM)
    frame = Part("正门 · 门扇阴线与铸铁灯柱", "ink")
    glass = Part("正门 · 上窗与扇形气窗", GLASS)
    wood = Part("正门 · 双扇木门", "timber", bevel=None if web else (0.018, 2))
    bronze = Part("正门 · 门把与灯芯", "bronze")
    _stairs(stone, 0, -13.44, 5.92, 2.58, 4.18, 15)
    if not web:
        for i in range(15):
            trim.box((0, -17.62 + i * 4.18 / 15, (i + 1) * 2.58 / 15 - 0.025), (5.89, 0.117, 0.059))
    stone.box((0, -12.18, 2.46), (6.4, 2.68, 0.44))
    face = (0, -11.38, 0)
    _arch_trim(stone, face, (0, 2.8, 2.55, 5.55, 1.4), 0.85, 11, -0.81, 0.12)
    _disc(glass, face, 0, 5.55, 1.39, -0.08, 0.03, 32)
    wood.box((0, -11.54, 4.12), (2.75, 0.22, 3.04))
    _arc(frame, 0, -11.66, 5.55, 1.25, 1.4, 22, pi)
    _arc(frame, 0, -11.68, 5.55, 0.42, 0.61, 16, pi)
    frame.box((0, -11.68, 5.585), (2.73, 0.18, 0.14))
    for i in range(1, 6):
        a = pi * i / 6
        frame.beam(
            (0.51 * cos(a), -11.63, 5.55 + 0.51 * sin(a)),
            (1.34 * cos(a), -11.63, 5.55 + 1.34 * sin(a)),
            0.072,
        )
    for s in SIGNS:
        stone.box((s * 3.73, -14.42, 1.29), (1.56, 4.24, 2.58))
        trim.box((s * 3.73, -14.45, 2.64), (1.75, 4.33, 0.23))
        stone.box((s * 4.36, -12.17, 1.38), (3.15, 2.45, 1.99))
        frame.box((s * 0.049, -11.69, 4.08), (0.093, 0.104, 2.95))
        bronze.box((s * 0.208, -11.8, 4.05), (0.086, 0.18, 0.49))
        if not web:
            for z in (3.881, 4.219):
                bronze.box((s * 0.245, -11.717, z), (0.128, 0.087, 0.066))
        if web:
            for z, h in ((3.31, 0.78), (4.65, 1.45)):
                wood.box((s * 0.723, -11.72, z), (0.92, 0.152, h))
        else:
            for z, h in ((3.31, 0.78), (4.65, 1.45)):
                for w, dh, y in ((0.93, 0, -11.69), (0.82, -0.115, -11.73), (0.68, -0.26, -11.79)):
                    wood.box((s * 0.723, y, z), (w, 0.115, h + dh))
            for i in range(6):
                trim.box((s * 1.836, -12.185, 2.84 + 0.49 * i), (0.89, 0.17, 0.461))
        x, y = s * 3.74, -15.86
        frame.cylinder(x, y, 2.74, 4.82, 0.076, 8)
        frame.box((x, y, 4.55), (0.49, 0.49, 0.147))
        bronze.box((x, y, 4.928), (0.344, 0.344, 0.53))
        _course(frame, [(5.15, 0.59, 0.59), (5.39, 0.11, 0.11)], x, y)
        if not web:
            for a in range(4):
                t = a * pi / 2 + pi / 4
                frame.beam(
                    (x + 0.36 * cos(t), y + 0.36 * sin(t), 2.75),
                    (x + 0.175 * cos(t), y + 0.175 * sin(t), 4.55),
                    0.065,
                )
                frame.box((x + 0.242 * cos(t), y + 0.242 * sin(t), 4.91), (0.048, 0.048, 0.654))
    for z, h in ((9.52, 2.32), (13.36, 2.57)):
        for i in (-1, 0, 1):
            u = i * 1.3
            w = 1.23 if i == 0 else 0.73
            _panel(glass, u, -11.48, z, w, h)
            if web:
                _panel(frame, u, -11.51, z + h * 0.19, w, 0.09)
                _panel(frame, u, -11.53, z, 0.064, h)
            else:
                # A sill receiver and a mullion carry the transom in front of the glazing.
                frame.box((u, -11.486, z - h / 2 - .027), (w, .12, .102))
                frame.box((u, -11.488, z + h * .19), (w, .072, .09))
                frame.box((u, -11.496, z - .026), (.064, .09, h + .052))
        trim.box((0, -11.53, z - h / 2 - 0.18), (4.12, 0.76, 0.25))
        for s in SIGNS:
            _round(
                trim,
                [
                    (z - h / 2 - 0.11, 0.196),
                    (z - h / 2 + 0.21, 0.122),
                    (z + h / 2 - 0.18, 0.11),
                    (z + h / 2 + 0.056, 0.211),
                ],
                10,
                s * 0.813,
                -11.62,
            )
            if not web:
                trim.box((s * 1.902, -11.47, z), (0.27, 0.37, h))
                trim.box((s * 0.81, -11.54, z + h / 2 + 0.11), (0.45, 0.52, 0.19))
    _section(trim, 0, 0, 0, [(-0.19, 6.94), (0.19, 6.94), (0.48, 8.07), (-0.48, 8.07)], -12.43, -11.43)
    for z in (7.99, 10.91, 14.72):
        trim.box((0, -11.54, z), (4.19, 0.62, 0.146))
    trim.box((0, -11.65, 11.124), (2.28, 0.78, 0.164))
    if not web:
        stone.box((0, -11.586, 11.26), (1.87, 0.517, 0.221))
        for u in (-1.33, 0, 1.33):
            frame.box((u, -11.859, 12.87), (1.08, 0.094, 0.096))
            for i in range(-3, 4):
                # The lower tips seat in the stone sill at 12.02 m.
                frame.box((u + i * 0.157, -11.83, 12.4265), (0.044, 0.055, 0.863))
        for s in SIGNS:
            trim.box((s * 1.01, -11.718, 8.09), (0.32, 0.94, 0.21))
            _round(trim, [(7.68, 0.105), (7.92, 0.179), (8.04, 0.179)], 10, s * 1.01, -11.91)
    _arc(trim, 0, -12.12, 10.38, 1.29, 1.46, 16, pi * 0.813, pi * 0.187, 0.59)
    for part in (stone, trim, frame, glass, wood, bronze):
        part.finish()


def _inscription(web):
    stone = Part("题额 · 檐上基座与石瓮", STONE)
    trim = Part("题额 · 叠线", TRIM)
    ink = Part("题额 · 江漢關", IRON, local_frame="micro")
    stone.box((0, -12.68, 19.04), (9.26, 1.47, 1.82))
    trim.box((0, -13.42, 19.12), (4.17, 0.26, 1.49))
    trim.box((0, -12.96, 20.096), (5.23, 1.63, 0.298))
    raised_inscription(ink, "江漢關", 0, -13.566, 19.13, 1.21, 0.00109, 0.022)
    for s in SIGNS:
        trim.box((s * 2.104, -13.503, 19.13), (0.128, 0.23, 1.62))
        trim.box((0, -13.518, 19.13 + s * 0.76), (4.26, 0.168, 0.089))
        x = s * 3.61
        trim.box((x, -12.78, 19.93), (1.94, 1.65, 0.21))
        _round(
            stone,
            [
                (20.02, 0.535),
                (20.32, 0.303),
                (20.55, 0.731),
                (21.22, 0.912),
                (21.36, 0.98),
                (21.46, 0.58),
                (21.57, 0.29),
                (21.97, 0.027),
            ],
            10 if web else 28,
            x,
            -12.77,
        )
        if not web:
            for i in range(24):
                a = i * tau / 24
                trim.beam(
                    (x + 0.74 * cos(a), -12.77 + 0.74 * sin(a), 20.57),
                    (x + 0.91 * cos(a), -12.77 + 0.91 * sin(a), 21.16),
                    0.058,
                )
    for part in (stone, trim, ink):
        part.finish()


def _dial(web, poses):
    # Coordinates local to the clock centre, so the four faces share one movement.
    dial = Part("时钟 · 青色玻璃", "jhDial")
    rim = Part("时钟 · 白色刻圈", "enamelWhite")
    hands = Part("时钟 · 指针与时标", IRON)
    arch = Part("时钟 · 拱形外框", TRIM)
    casting = Part("时钟 · 石花与窗楣", STONE)
    n = 32 if web else 88
    _disc(dial, (0, 0, 0), 0, 0, 2, -0.16 if web else -0.184, 0.05, n)
    thickness = 0 if web else .016
    _arc(rim, 0, -0.192, 0, 1.94, 2.03, n, depth=thickness)
    _arc(rim, 0, -0.194, 0, 1.062, 1.12, n, depth=thickness)
    _arc(rim, 0, -0.193, 0, 1.755, 1.8, n, depth=thickness)
    _arc(arch, 0, -0.31, 0, 2.028, 2.184, n, depth=0.33)
    _arc(arch, 0, -0.53, 0, 2.22, 2.59, n // 2, pi, depth=0.54)
    for s in SIGNS:
        arch.box((s * 2.403, -0.204, -0.076), (0.662, 0.87, 0.255))
        arch.box((s * 2.278, -0.151, -0.866), (0.369, 0.608, 1.43))
        arch.box((s * 2.278, -0.248, -1.564), (0.512, 0.66, 0.22))
    if not web:
        _arc(casting, 0, -0.586, 0, 2.37, 2.48, n // 2, pi, depth=0.22)
        _arc(casting, 0, -0.421, 0, 2.12, 2.243, n, depth=0.432)
        for s in SIGNS:
            for i in range(8):
                t = 0.114 * i
                x, z = s * 1.68 * sin(t), -2.78 + 0.48 * (1 - cos(t)) * 2.6
                _disc(casting, (0, 0, 0), x, z, 0.14, -0.28, 0.018, 9)
                arch.beam((x, -0.277, z), (x + s * 0.201, -0.321, z + 0.168), 0.096)
        # The diagonal relief above the clock is cut into a stone frieze.
        arch.box((0, -.054, 2.85), (2.461, .154, .278))
        for i in range(-7, 8):
            if i:
                arch.beam((i * 0.149, -0.145, 2.76), (i * 0.149 + 0.138, -0.154, 2.94), 0.067)
        _disc(arch, (0, 0, 0), 0, 2.85, 0.146, -0.24, 0.016, 18)
    # Radial strokes for the Roman hour numbers, plus the outer minute track.
    for i, label in enumerate(("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
        a = i * tau / 12

        def stroke(p, q, width):
            y = -0.225 if web else -0.201

            def xy(x, r):
                return (x * cos(a) + r * sin(a), y, r * cos(a) - x * sin(a))

            if web:
                hands.solid(
                    [
                        xy(x + du, r)
                        for (x, r), du in ((p, -width / 2), (p, width / 2), (q, width / 2), (q, -width / 2))
                    ],
                    [(0, 1, 2, 3)],
                )
            else:
                hands.beam(xy(*p), xy(*q), width, 0.044)

        if web:
            stroke((0, 1.23), (0, 1.716), 0.132)
            for k in range(-2, 3):
                stroke((k * 0.194, 1.81), (k * 0.203, 1.93), 0.057)
        else:
            for j, c in enumerate(label):
                t = (j - (len(label) - 1) / 2) * 0.136
                if c == "I":
                    stroke((t, 1.15), (t, 1.73), 0.062)
                else:
                    for sign in SIGNS:
                        stroke((t - sign * (0.079 if c == "X" else 0), 1.15), (t + sign * 0.079, 1.73), 0.044)
            for k in range(-2, 3):
                stroke((k * 0.194, 1.81), (k * 0.203, 1.93), 0.042)
            if i % 3 == 1:
                stroke((0, 0), (0, 1.058), 0.044)
    for angle, length, breadth, offset in ((10.72, 1.21, 0.143, 0.304), (8.64, 1.798, 0.098, 0.395)):
        a = angle * tau / 12
        outline = [
            (-breadth, -0.51),
            (breadth, -0.51),
            (breadth * 0.83, length - 0.28),
            (0, length),
            (-breadth * 0.83, length - 0.28),
        ]
        _section(
            hands,
            0,
            0,
            0,
            [(x * cos(a) + r * sin(a), r * cos(a) - x * sin(a)) for x, r in outline],
            -offset,
            -offset + 0.069,
        )
    _disc(hands, (0, 0, 0), 0, 0, 0.159, -0.473, -0.192 if web else -0.154, 12)
    _repeat((dial, rim, hands, arch, casting), poses)


def _tower(web):
    shaft = Part("钟楼 · 方塔", STONE)
    trim = Part("钟楼 · 檐口与转角", TRIM)
    window = Part("钟楼 · 通风百叶", GLASS)
    frame = Part("钟楼 · 铁花", "ink")
    shaft.box((0, CY, 24.37), (SHAFT, SHAFT, 13.89))
    _course(trim, [(17.46, 7.6, 7.6), (19.49, 7.6, 7.6), (19.81, 7, 7)], 0, CY)
    _course(
        trim,
        [
            (30.94, 6.86, 6.86),
            (31.28, 7.18, 7.18),
            (31.52, 7.18, 7.18),
            (31.94, 7.82, 7.82),
            (32.09, 7.82, 7.82),
            (32.12, 7.14, 7.14),
            (32.29, 7.14, 7.14),
            (32.65, 6.65, 6.65),
        ],
        0,
        CY,
    )
    faces = [f for f, w in _sides(0, CY, SHAFT, SHAFT)]
    _dial(web, [placement((x, y, 27.9), a) for x, y, a in faces])
    for face in faces:
        x, y, a = face
        for s in SIGNS:
            trim.box(_point(*face, s * 1.978, -0.022, 23.32), (0.219, 0.235, 7.23), a)
            if web:
                for i in range(30):
                    _panel(frame, s * 2.795, -0.167, 20.068 + 0.365 * i, 1.418, 0.033, face)
            count = 1 if web else 31
            step = 11.32 / count
            for i in range(count):
                shaft.box(
                    _point(*face, s * 2.795, -0.055, 19.71 + step * (i + 0.5)), (1.43, 0.204, step - 0.043), a
                )
        window.box(_point(*face, 0, -0.026, 22.97), (0.55, 0.096, 1.53), a)
        for z in (22.13, 23.81):
            trim.box(_point(*face, 0, -0.086, z), (0.953, 0.462, 0.164), a)
        if not web:
            for i in range(4):
                for s in SIGNS:
                    frame.beam(
                        _point(*face, -s * 0.236, -0.092, 22.23 + i * 0.367),
                        _point(*face, s * 0.236, -0.092, 22.6 + i * 0.367),
                        0.042,
                    )
            for i in range(39):
                trim.box(_point(*face, (i - 19) * 0.18, -0.255, 31.57), (0.107, 0.304, 0.183), a)
    for part in (shaft, trim, window, frame):
        part.finish()


def _lantern(web):
    base = Part("钟亭 · 八角挑檐", STONE)
    columns = Part("钟亭 · 八柱与檐托", TRIM, smooth_angle=32)
    dark = Part("钟亭 · 铜窗与横枋", GLASS)
    rail = Part("钟亭 · 格栅与顶栏", "ink")

    def octagon(part, rings):
        _round(part, rings, 8, 0, CY, pi / 8)

    octagon(base, [(32.61, 3.28), (33.4, 3.28), (33.49, 3.04)])
    octagon(dark, [(33.47, 2.14), (37.5, 2.14)])
    octagon(
        base,
        [
            (37.44, 2.89),
            (37.6, 3.17),
            (37.93, 3.17),
            (38.32, 3.23),
            (38.62, 3.65),
            (38.83, 3.65),
            (38.92, 3.24),
            (39.67, 1.33),
            (39.82, 1.33),
        ],
    )
    for i in range(8):
        a = i * pi / 4
        x, y = 2.655 * sin(a + pi / 8), CY - 2.655 * cos(a + pi / 8)
        _round(
            columns,
            [(33.45, 0.396), (33.73, 0.396), (33.81, 0.312), (37.07, 0.278), (37.33, 0.397), (37.5, 0.397)],
            10 if web else 24,
            x,
            y,
        )
        columns.box((x, y, 37.389), (0.803, 0.803, 0.192), a + pi / 8)
        face = (0, CY, a)
        for s in SIGNS:
            for z in (33.79, 35.41):
                rail.beam(
                    _point(*face, s * 0.718, -2.244, z), _point(*face, -s * 0.718, -2.244, z + 1.5), 0.069
                )
        if not web:
            for z in (32.97, 33.68):
                rail.box(_point(*face, 0, -3.03, z), (2.56, 0.072, 0.083), a)
            for k in range(10):
                rail.box(_point(*face, (k - 4.5) * 0.247, -3.04, 33.35), (0.042, 0.05, 0.71), a)
        for z in (33.67, 35.22, 37.11):
            rail.box(_point(*face, 0, -2.229, z), (1.89, 0.119, 0.134), a)
        rail.box(_point(*face, 0, -1.179, 40.54), (1.039, 0.081, 0.12), a)
        for j in range(2 if web else 6):
            rail.box(
                _point(*face, -0.464 + 0.94 * j / (2 if web else 6), -1.179, 40.153), (0.043, 0.044, 0.726), a
            )
        if not web:
            for s in SIGNS:
                columns.box(_point(*face, s * 0.69, -3.053, 38.391), (0.25, 0.521, 0.237), a)
                rail.box(_point(*face, s * 0.784, -2.23, 35.44), (0.069, 0.141, 3.47), a)
            for j in range(12):
                rail.box(_point(*face, (j - 5.5) * 0.126, -2.202, 35.46), (0.035, 0.044, 3.54), a)
            columns.box(_point(*face, 0, -3.109, 33.21), (2.1, 0.201, 0.628), a)
    for part in (base, columns, dark, rail):
        part.finish()


def _flag(web):
    pole = Part("旗杆 · 金属杆", "steel")
    cloth = Part("旗杆 · 旗面", "jhRed")
    gold = Part("旗杆 · 五星与杆顶", "plaqueGold")
    pole.cylinder(0, CY, 39.74, 45.693, 0.064, 10)
    _round(gold, [(45.65, 0.067), (45.74, 0.111), (45.85, 0.044)], 10, 0, CY)

    def position(u, v, offset=0):
        return (
            0.053 + 0.094 * u,
            CY + 0.02 * u + 0.16 * sin(0.34 * u + 0.083 * v) * u / 30 + offset,
            45.36 - 0.096 * v - 0.013 * u + 0.14 * sin(0.33 * u - 0.053 * v) * u / 30,
        )

    nx, ny = (12, 4) if web else (36, 16)
    for i in range(nx):
        for j in range(ny):
            cloth.solid(
                [position((i + u) * 30 / nx, (j + v) * 20 / ny) for u, v in ((0, 1), (1, 1), (1, 0), (0, 0))],
                [(0, 1, 2, 3)],
            )
    for x, y in ((5, 5), (10, 2), (12, 4), (12, 7), (10, 9)):
        r = 3 if x == 5 else 1
        angle = -pi / 2 if x == 5 else atan2(5 - y, 5 - x)
        for side in SIGNS:
            height = .021 if web else .007
            pts = [position(x, y, side * height)]
            for i in range(10):
                a = angle + i * side * pi / 5
                size = r if i % 2 == 0 else r * 0.382
                pts.append(position(x + size * cos(a), y + size * sin(a), side * height))
            if web:
                gold.solid(pts, [(0, i + 1, (i + 1) % 10 + 1) for i in range(10)])
            elif side < 0:
                back = pts
            else:
                # Continuous edges join the two embroidered faces through the cloth.
                vertices = pts + [back[0], back[1], *reversed(back[2:])]
                faces = []
                for i in range(1, 11):
                    j = i % 10 + 1
                    faces.extend(((0, i, j), (11, j + 11, i + 11), (i, i + 11, j + 11, j)))
                gold.solid(vertices, faces)
    for part in (pole, cloth, gold):
        part.finish()


def build(web=False):
    _body(web)
    _entrance(web)
    _inscription(web)
    _tower(web)
    _lantern(web)
    _flag(web)
