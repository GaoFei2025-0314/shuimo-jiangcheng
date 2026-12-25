"""武汉大学老斋舍 · three gatehouses and four stepped double courts.

Use the multi-view reconstruction only for the central passage. Extend
the facades across the fifty bays recorded by the provincial account.
Metres are estimates based on a length of nearly 200 m. The map uses a
single 1:4 reduction, keeping the existing three approach axes.
"""

from math import pi, sin, cos

from civic import _stairs, _section
from gardens import Assembly, slab, arcade_body
from mesh import placement
from roofwork import moulding, strip, xieshan
from mathutils import Vector

AXES = (-50.6, 0, 50.6)
PITCH = 3.76
DECK = 4 * PITCH
REFERENCE = (34.89, -90, (0, -15.33, 0))
DIRECTION = (1.52, -1, 0.889)
BACKDROP = (0.69, 0.648, 0.561, 1)
SUN = (0.69, 0.652, -1)
EXPOSURE = -0.222
DETAILS = (
    ("arch", "樱园 · 罗马券门与琉璃阁", (0, -15.7, 11.49), (0.116, -1, 0.062), 44.89),
    ("courts", "樱顶 · 两重天井", (24.7, 2.32, 10.915), (0.381, -0.724, 1.13), 94.74),
)


def emit(site, poses, web):
    scale = placement((0, 0, 0), scale=(0.25,) * 3)
    for part in site.parts.values():
        part.instance([scale @ pose for pose in poses] if web else poses)


def panes(web, placements, simple):
    """A single casement, repeated in the outside walls and courts."""
    sash = Assembly("樱园")
    red = sash.part("暗红窗框", "vermilion")
    glass = sash.part("窗芯", "deepGlass")
    sill = sash.part("窗台", "stone")

    def pane(p, x, z, w, h, d):
        p.solid(
            [(x + u * w / 2, -d, z + v * h / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
            [(0, 1, 2, 3)],
        )

    if web:
        pane(red, 0, 0, 1.813, 2.246, 0.044)
        pane(glass, 0, 0, 1.566, 2.017, 0.099)
        if not simple:
            pane(red, 0, 0, 0.115, 2.037, 0.147)
            pane(red, 0, 0.338, 1.588, 0.098, 0.139)
            pane(sill, 0, -1.177, 2.023, 0.168, 0.072)
    else:
        glass.box((0, -0.029, 0), (1.689, 0.071, 2.224))
        for x in (-0.86, 0, 0.86):
            red.box((x, -0.093, 0), (0.089, 0.136, 2.232))
        for x in (-0.437, 0.437):
            red.box((x, -0.083, 0), (0.034, 0.063, 2.19))
        for z in (-1.074, -0.524, 0.037, 0.526, 1.074):
            red.box((0, -0.118, z), (1.789, 0.088, 0.058 if abs(z) < 1 else 0.099))
        sill.box((0, -0.094, -1.198), (2.184, 0.394, 0.187))
        sill.box((0, -0.048, 1.174), (2.094, 0.149, 0.129))
    emit(sash, placements, web)


def canopy(site, label, web, y, z, length, depth, rise):
    """Glazed tile fringe at the lip of the otherwise flat roof."""
    field = site.part(label + " · 绿瓦", "patina")
    top = site.part(label + " · 挡水", "granite")

    def at(u, t):
        return Vector((u * length / 2, y + depth * t, z + rise * (0.69 * t + 0.31 * t * t)))

    n = 2 if web else 7
    rows = [[at(u, k / n) for u in (-1, 1)] for k in range(n + 1)]
    strip(field, rows)
    lower = [[p - Vector((0, 0, 0.13)) for p in row] for row in rows]
    strip(field, lower, True)
    strip(field, [lower[0], rows[0]])
    strip(field, [rows[-1], lower[-1]])
    for i in (0, 1):
        strip(field, [[r[i] for r in rows], [r[i] for r in lower]], reverse=bool(i))
    top.box((0, y + depth, z + rise - 0.071), (length + 0.042, 0.257, 0.254))
    if not web:
        count = round(length / 0.247)
        for i in range(count):
            moulding(field, [at(2 * (i + 0.5) / count - 1, j / 6) for j in range(7)], 0.109, 0.074)


LANDINGS = ((-18.397, 2.037), (-9.49, PITCH), (-0.791, 2 * PITCH), (15.932, 3 * PITCH))


def above_steps(x, y, z):
    if abs(x) > 98:
        return True
    if any(abs(y - door) < 1.711 and z < level + 2.995 and z > level - 1.1 for door, level in LANDINGS):
        return False
    return z - 1.149 > (y + 29.08) * 0.274 - 0.546


def ranges(site, web, outer, inside):
    concrete = site.part("樱顶 · 平台", "stone")
    wall = site.part("斋舍 · 灰砖", "cityBrick")
    bands = site.part("斋舍 · 压顶与腰线", "granite")
    courtyard = site.part("斋舍 · 天井地坪", "deck")
    # South, centre, north. The floors step up one storey each time.
    rows = ((-19.36, -10.209, 0), (-1.89, 6.275, 1), (15.506, 24.437, 2))
    modules = [(-99.175, -53.58, 13), (-47.62, -2.98, 12), (2.98, 47.62, 12), (53.58, 99.175, 13)]
    for lo, hi, bays in modules:
        w = hi - lo
        x = (hi + lo) / 2
        for y0, y1, start in rows:
            cy = (y0 + y1) * 0.5
            slab(wall, x, cy, w, y1 - y0, 0, DECK - 0.209)
            slab(concrete, x, cy, w + 0.053, y1 - y0 + 0.117, DECK - 0.23, DECK)
            for level in range(start, 4):
                sill = (level + 0.5) * PITCH
                # The ashlar towers occupy the two end bays adjacent to each portal.
                for j in range(bays):
                    px = lo + w * (j + 0.5) / bays
                    if start or all(abs(px - axis) > 6.034 for axis in AXES):
                        target = inside if start else outer
                        target.append(placement((px, y0, sill)))
                    inside.append(placement((px, y1, sill), pi))
                if not start:
                    bands.box((x, y0 - 0.059, level * PITCH + 0.224), (w, 0.193, 0.15))
            for sign in (-1, 1):
                px = lo if sign < 0 else hi
                for k in range(3):
                    for j in range(start, 4):
                        if not above_steps(px, y0 + (k + 0.5) * (y1 - y0) / 3, (j + 0.5) * PITCH):
                            continue
                        outer.append(
                            placement(
                                (px, y0 + (k + 0.5) * (y1 - y0) / 3, (j + 0.5) * PITCH),
                                sign * pi / 2,
                                (0.829, 1, 1),
                            )
                        )
        # Each court is open to the sky, with dormitories along the side staircases.
        for level, (ya, yb) in enumerate([(-10.209, -1.89), (6.275, 15.506)], 1):
            depth = yb - ya
            y = (ya + yb) * 0.5
            slab(courtyard, x, y, w - 8.75, depth, 0.019, PITCH * level)
            for yy in (ya, yb):
                slab(bands, x, yy, w - 9.166, 0.241, DECK, DECK + 0.707)
            for sign in (-1, 1):
                edge = x + sign * w / 2
                slab(wall, edge - sign * 2.28, y, 4.56, depth, 0, DECK - 0.187)
                slab(concrete, edge - sign * 2.28, y, 4.56, depth, DECK - 0.187, DECK)
                slab(bands, edge - sign * 4.51, y, 0.213, depth + 0.14, DECK, DECK + 0.707)
                for i in range(3):
                    py = ya + depth * (i + 0.5) / 3
                    for j in range(level, 4):
                        if above_steps(edge, py, (j + 0.5) * PITCH):
                            outer.append(
                                placement((edge, py, (j + 0.5) * PITCH), sign * pi / 2, (0.823, 1, 1))
                            )
                        if not web:
                            inside.append(
                                placement((edge - sign * 4.56, py, (j + 0.5) * PITCH), -sign * pi / 2)
                            )
            if not web:
                for j in range(1, 22):
                    slab(
                        courtyard,
                        x + (j / 22 - 0.5) * (w - 9.12),
                        y,
                        0.038,
                        depth,
                        PITCH * level,
                        PITCH * level + 0.022,
                    )
        # Blue-green tiled strip along the downhill side of each block.
        a = lo if lo < -90 else lo + 3.155
        b = hi if hi > 90 else hi - 3.155
        skirt = Assembly("斋舍")
        canopy(skirt, "檐口", web, -19.847, DECK - 0.496, b - a, 2.91, 1.222)
        emit(skirt, [placement(((a + b) / 2, 0, 0))], web)
        slab(bands, (a + b) / 2, -18.363, b - a, 1.989, DECK - 0.351, DECK + 0.047)
        # Roof walk continues behind the openings.
        slab(concrete, x, 27.382, w, 5.89, 0, DECK)
        for s in (-1, 1):
            slab(bands, x + s * (w / 2 - 0.127), 1.58, 0.254, 40.56, DECK, DECK + 0.523)
        if not web:
            for j in range(1, bays):
                xx = lo + w * j / bays
                for ya, yb in [(-16.89, -10.461), (-1.71, 6.12), (15.711, 30.229)]:
                    slab(bands, xx, (ya + yb) / 2, 0.024, yb - ya, DECK, DECK + 0.009)
            for i in range(4):
                for j in range(bays - 1):
                    bx = lo + w * (j + 1) / bays
                    if all(abs(bx - axis) > 6.67 for axis in AXES):
                        slab(bands, bx, -19.392, 0.132, 0.123, i * PITCH + 0.379, (i + 1) * PITCH + 0.043)


def archway(site, web, windows):
    wall = site.part("券门 · 花岗岩", "granite")
    stone = site.part("券门 · 石拱", "stone")
    rim = site.part("券门 · 浮雕", "plaster")
    roof = site.part("亭楼 · 支承", "granite")
    top = site.part("亭楼 · 屋身", "stone")
    # Two spring lines and a high, open passage. The later flight is visible beyond.
    for y0, y1 in [(-19.856, -19.096), (-11.1, -10.285)]:
        arcade_body(wall, 0, 6.28, y0, y1, 0.0, 9.029, 5.714, DECK)
    slab(stone, 0, -15.076, 6.017, 8.184, 11.958, DECK)
    for side in (-1, 1):
        x = side * 4.609
        slab(stone, x, -19.478, 3.186, 1.739, 0, DECK)
        slab(wall, x, -19.841, 3.342, 1.114, DECK - 0.617, DECK + 0.32)
        if not web:
            for i in range(1, 17):
                slab(wall, x, -20.35, 3.21, 0.027, 0.85 * i, 0.85 * i + 0.018)
            for j in range(6):
                xx = x + side * (j - 2.5) * 0.517
                for dx in (-1, 1):
                    rim.box((xx + dx * 0.203, -20.436, 14.657), (0.062, 0.103, 0.437))
                rim.box((xx, -20.436, 14.459), (0.44, 0.103, 0.055))
                rim.box((xx, -20.436, 14.854), (0.44, 0.103, 0.055))
        for y in (-19.868, -10.275):
            windows.append(placement((side * 1.478, y, 13.635), pi if y > -12 else 0, (0.485, 1, 0.723)))

    # Shallow carved ribbon follows the curve continuously on the entrance face.
    def polar(t, r):
        return (r * cos(t), 9.029 + r * sin(t))

    n = 14 if web else 48
    for j in range(n):
        a, b = j * pi / n, (j + 1) * pi / n
        _section(
            stone,
            0,
            -19.844,
            0,
            [polar(a, 2.857), polar(a, 3.404), polar(b, 3.404), polar(b, 2.857)],
            -0.256,
            0.032,
        )
        if not web:
            for r in (2.906, 3.334):
                u, v = polar(a, r), polar(b, r)
                rim.beam((u[0], -20.109, u[1]), (v[0], -20.109, v[1]), 0.048)
            for sign in (-1, 1):
                u = polar(a, 3.118 + 0.119 * sin(18 * a) * sign)
                v = polar(b, 3.118 + 0.119 * sin(18 * b) * sign)
                rim.beam((u[0], -20.112, u[1]), (v[0], -20.112, v[1]), 0.05)
    if not web:
        for q in (-1, 1):
            stone.box((q * 2.906, -19.958, 8.929), (0.32, 0.254, 0.524))
            for j in range(5):
                slab(stone, q * 2.971, -14.677, 0.144, 8.778, 11.97 + 0.539 * j, 12.11 + 0.539 * j)
        for y in (-16.672, -12.002):
            steel = site.part("券门 · 吊灯", "shadow")
            steel.cylinder(0, y, 10.894, 11.982, 0.043, 8)
            steel.lathe([(0.229, 0), (0.263, 0.109), (0.061, 0.311)], (0, y, 10.741))
    # Five nearly continuous red casement groups under green tile, with round gable vents.
    slab(roof, 0, -15.283, 12.723, 9.048, DECK - 0.44, DECK + 0.22)
    slab(top, 0, -15.19, 12.168, 8.211, DECK + 0.214, 18.954)
    for s in (-1, 1):
        for j in range(-2, 3):
            windows.append(
                placement((2.297 * j, -15.19 + s * 4.122, 16.953), pi if s > 0 else 0, (1.074, 1, 0.929))
            )
        for k in range(3):
            windows.append(placement((s * 6.092, -15.19 + (k - 1) * 2.567, 16.975), s * pi / 2))
        for j in range(-3, 4):
            x = j * 1.942
            roof.box((x, -15.19 + s * 4.145, 18.53), (0.309, 0.701, 0.64))
            roof.box((x, -15.19 + s * 4.308, 18.756), (0.613, 1.387, 0.32))
        if not web:
            for j in range(-2, 3):
                for t in (-1, 1):
                    slab(roof, 2.299 * j + t * 1.125, -15.19 + s * 4.153, 0.191, 0.293, 15.344, 18.919)
    slab(roof, 0, -15.19, 12.89, 8.75, 18.348, 19.327)
    if not web:
        for axis in (-5.14, 5.14):
            ux = 1 if axis > 0 else -1
            stone.beam((axis, -15.19, 22.411), (axis + ux * 0.295, -15.19, 22.987), 0.418)
            stone.box((axis, -15.19, 22.529), (0.48, 0.649, 0.596))
        for side in (-1, 1):
            for i in range(12):
                a, b = i * pi / 6, (i + 1) * pi / 6
                rim.beam(
                    (side * (2.924 + 0.198 * cos(a)), -20.108, 9.132 + 0.198 * sin(a)),
                    (side * (2.924 + 0.198 * cos(b)), -20.108, 9.132 + 0.198 * sin(b)),
                    0.083,
                )
    xieshan(
        site,
        "亭楼",
        web,
        0,
        -15.19,
        18.711,
        (16.284, 11.396),
        (10.327, 5.394),
        3.657,
        1.217,
        tile="patina",
        ridge="stone",
        fascia="granite",
        soffit="stone",
        thickness=0.21,
        pitch=0.256,
    )
    for side in (-1, 1):
        for d in (-1, 1):
            dark = site.part("亭楼 · 山花通气孔", "ink")
            profile = [
                (d * 0.64 + 0.202 * cos(j * pi / 8), 20.91 + 0.202 * sin(j * pi / 8)) for j in range(16)
            ]
            _section(dark, side * 5.063, -15.19, side * pi / 2, profile, -0.076, 0.094)
            rim.box((side * 5.129, -15.19 + 2.695 * d, 20.4), (0.226, 0.33, 0.617))
    return windows


def stair(site, web):
    tread = site.part("百步梯 · 踏步", "stone")
    coping = site.part("百步梯 · 跑带", "granite")
    # Chamfered stone jambs and recessed dark doors at the corridor landings.
    door = site.part("百步梯 · 斋门", "shadow")
    for sign in (-1, 1):
        angle = -sign * pi / 2
        for y, level in LANDINGS:

            def cut(w, h):
                return [
                    (u, level + dz)
                    for u, dz in [
                        (-w, 0),
                        (w, 0),
                        (w, h - 0.294),
                        (w - 0.292, h),
                        (-w + 0.292, h),
                        (-w, h - 0.294),
                    ]
                ]

            origin = (sign * 2.98, y, angle)
            _section(tread, *origin, cut(1.01, 2.97), -0.162, 0.044)
            _section(door, *origin, cut(0.817, 2.697), -0.196, -0.091)
            if not web:
                _section(
                    coping,
                    *origin,
                    [
                        (-0.425, level + 2.713),
                        (0.425, level + 2.713),
                        (0.425, level + 2.91),
                        (-0.425, level + 2.91),
                    ],
                    -0.202,
                    -0.126,
                )
                slab(coping, sign * 2.751, y, 0.142, 0.047, level, level + 2.564)
        # Short glazed skirts facing into the stair court.
        for a, b in [(-10.116, -2.363), (-1.684, 6.046), (6.597, 14.98)]:
            field = site.part("百步梯 · 沿阶琉璃瓦", "patina")
            field.beam(
                (sign * 2.978, (a + b) / 2, DECK + 0.42),
                (sign * 2.359, (a + b) / 2, DECK + 0.136),
                b - a,
                0.102,
            )
    # Landings at the three cross passages. Keep the arch throat clear.
    rises = [
        (-29.08, -19.832, 2.037, 12),
        (-17.475, -10.285, PITCH, 10),
        (-8.722, -1.8, 2 * PITCH, 21),
        (0.12, 6.23, 2.5 * PITCH, 11),
        (7.91, 14.867, 3 * PITCH, 11),
        (17.118, 24.43, DECK, 21),
    ]
    last, z = rises[0][0], 0
    for a, b, top, n in rises:
        if last < a:
            slab(tread, 0, (a + last) / 2, 5.951, a - last, 0.0, z)
        _stairs(tread, 0, b, 5.712, top - z, b - a, round(n / 2) if web else n, base=z)
        if z:
            slab(coping, 0, (a + b) / 2, 5.745, b - a, 0, z)
        for s in (-1, 1):
            x = s * 2.858
            coping.beam((x, a, z + 0.184), (x, b, top + 0.167), 0.211, 0.211)
            if not z:
                x = s * 3.163
                _section(coping, x, 0, pi / 2, [(a, 0), (b, 0), (b, top + 0.931), (a, 0.91)], -0.283, 0.283)
                tread.beam((x, a, 0.941), (x, b, top + 0.976), 0.634, 0.18)
        last, z = b, top
    slab(tread, 0, (last + 30.327) / 2, 5.956, 30.327 - last, 0, DECK)


def build(web=False):
    dorms = Assembly("樱园")
    outer, inside = [], []
    ranges(dorms, web, outer, inside)
    slab(dorms.part("樱园 · 地基", "deck"), 0, 1.12, 198.4, 60.4, -40 if web else -0.24, 0)
    emit(dorms, [placement((0, 0, 0))], web)
    gate = Assembly("樱园")
    gate_windows = archway(gate, web, [])
    stair(gate, web)
    doors = [placement((x, 0, 0)) for x in AXES]
    emit(gate, doors, web)
    outer.extend(offset @ pose for offset in doors for pose in gate_windows)
    panes(web, outer, False)
    panes(web, inside, True)
