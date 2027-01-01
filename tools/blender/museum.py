"""湖北省博物馆北馆 · 综合陈列馆与品字形两翼。

The middle pavilion and its attached shoulders follow the frontal views.
The aerial photograph and master plan resolve the two pairs of detached
roofs. Only the 39.87 m height is documented. Preserve a single uniform
scale on the map and match the existing Donghu Road landing.
"""

from math import cos, sin, pi
from mathutils import Vector

from civic import _course, _stairs, _section
from gardens import Assembly, slab
from mesh import placement
from roofwork import moulding, strip

REFERENCE = (129.21, -90, (0, 11, 0))
DIRECTION = (0.585, -1, 0.648)
DETAILS = (
    ("axis", "综合陈列馆 · 石阶与柱廊", (0, -9.83, 18.79), (0.069, -1, 0.117), 122.91),
    ("hip", "琉璃瓦 · 斜撑与高窗", (18.97, -10.268, 22.93), (0.52, -1, 0.337), 58.614),
)
DETAIL_GROUPS = {"axis": ("主馆", "侧楼"), "hip": ("主馆", "侧楼")}
BACKDROP = (0.768, 0.697, 0.593, 1)
SUN = (0.683, 0.902, -1)
EXPOSURE = -0.173


def emit(site, web, poses):
    # Top of the stone approach is 0.22 above the buried map origin.
    atlas = placement((0, 0, 0.22), scale=(1 / 3,) * 3)
    for part in site.parts.values():
        part.instance([atlas @ p for p in poses] if web else poses)


def pitched(site, web, label, z, span, neck, rise, *, crown=False):
    """Straight ruled slopes. Keep tile joints parallel and end them at the hip."""
    surface = site.part(label + " · 蓝灰琉璃", "blueTile")
    edge = site.part(label + " · 泛水与脊饰", "granite")
    trim = site.part(label + " · 深檐", "shadow")
    soffit = site.part(label + " · 檐底", "paleGranite")
    w, d = span
    a, b = neck
    slab(trim, 0, 0, w - 0.34, d - 0.34, z - 0.537, z - 0.026)
    slab(soffit, 0, 0, w - 0.937, d - 0.943, z - 0.671, z - 0.511)
    slab(edge, 0, 0, w - 0.041, d - 0.041, z - 0.149, z + 0.028)
    for i in range(4):
        angle = i * pi / 2
        across = Vector((cos(angle), sin(angle), 0))
        out = Vector((sin(angle), -cos(angle), 0))
        width, run, high, inner = (w, d, a, b) if i % 2 == 0 else (d, w, b, a)

        def at(u, t):
            return out * ((run + (inner - run) * t) / 2) + across * u + Vector((0, 0, z + rise * t))

        def end(t):
            return (width + (high - width) * t) / 2

        top = [[at(s * end(t), t) for s in (-1, 1)] for t in (0, 1)]
        strip(surface, top)
        strip(surface, [[p - Vector((0, 0, 0.146)) for p in r] for r in top], True)
        strip(surface, [[p - Vector((0, 0, 0.146)) for p in top[0]], top[0]])
        strip(surface, [top[1], [p - Vector((0, 0, 0.146)) for p in top[1]]])
        edge.beam(top[0][0], top[1][0], 0.251, 0.264)
        if not web:
            n = round(width / 0.296)
            for j in range(1, n):
                u = width * (j / n - 0.5)
                t = min(1, (width - 2 * abs(u)) / (width - high))
                moulding(surface, [at(u, 0), at(u, t)], 0.144, 0.092)
            for j in range(1, round(width / 1.391)):
                u = width * (j / round(width / 1.391) - 0.5)
                trim.beam(at(u, 0) + Vector((0, 0, -0.51)), at(u, 0.072) + Vector((0, 0, -0.61)), 0.157)
    if crown:
        k = 1 if w > 55 else 0.73
        z0 = z + rise
        slab(edge, 0, 0, a + 0.18, b + 0.072, z0 - 0.191, z0 + 0.868 * k)
        slab(soffit, 0, 0, a + 0.381, b + 0.175, z0 + 0.819 * k, z0 + 0.994 * k)
        for s in (-1, 1):
            x = a * s / 2
            _course(
                edge,
                [
                    (z0 - 0.08, 1.006 * k, 1.017 * k),
                    (z0 + 0.947 * k, 1.125 * k, 1.31 * k),
                    (z0 + 1.32 * k, 1.447 * k, 1.345 * k),
                    (z0 + 1.58 * k, 1.707 * k, 1.375 * k),
                ],
                x,
                0,
            )
        if not web:
            gold = site.part(label + " · 正脊透花", "bronze")
            for j in range(round(a / 1.34) - 1):
                x = (j + 1) * a / round(a / 1.34) - a / 2
                for s in (-1, 1):
                    gold.box((x, s * (b / 2 + 0.036), z0 + 0.543 * k), (0.436, 0.062, 0.281 * k))
    else:
        slab(edge, 0, 0, a + 0.23, b + 0.23, z + rise - 0.166, z + rise + 0.126)


def lantern(site, web, label, span, low, high, *, big=False):
    """Recessed continuous glazing, bounded by tilted stone piers."""
    w, d = span
    dark = site.part(label + " · 高侧窗", "deepGlass")
    stone = site.part(label + " · 斜撑", "paleGranite")
    trim = site.part(label + " · 窗梃", "steel")
    slab(dark, 0, 0, w, d, low, high)
    slab(stone, 0, 0, w + 0.582, d + 0.582, low, low + 0.246)
    for i in range(4):
        angle = i * pi / 2
        width, depth = (w, d) if i % 2 == 0 else (d, w)
        out = Vector((sin(angle), -cos(angle), 0))
        across = Vector((cos(angle), sin(angle), 0))
        for pos in (-0.488, -0.362, -0.252, 0.252, 0.362, 0.488) if big else (-0.497, -0.256, 0.256, 0.497):
            foot = out * (depth / 2 + 1.623) + across * (pos * width)
            top = out * (depth / 2 + 0.328) + across * (pos * width)
            stone.beam(foot + Vector((0, 0, low - 0.702)), top + Vector((0, 0, high - 0.04)), 0.723, 0.541)
        if not web:
            n = round(width / 1.68)
            for j in range(1, n):
                q = out * (depth / 2 + 0.048) + across * (width * (j / n - 0.5))
                trim.box((q.x, q.y, (high + low) / 2), (0.112, 0.137, high - low), angle)
            trim.box(
                (out.x * (depth / 2 + 0.03), out.y * (depth / 2 + 0.03), high - 0.553),
                (width, 0.154, 0.081),
                angle,
            )


def gallery(site, web, label, span, base, eave, bays, *, entrance=False):
    wall = site.part(label + " · 花岗岩柱廊", "paleGranite")
    caps = site.part(label + " · 柱础", "granite")
    sash = site.part(label + " · 窗框", "steel")
    glass = site.part(label + " · 落地窗", "deepGlass")
    w, d = span
    slab(glass, 0, 0, w - 3.36, d - 3.36, base, eave - 0.453)
    for i in range(4):
        angle = i * pi / 2
        width, depth = (w, d) if i % 2 == 0 else (d, w)
        out = Vector((sin(angle), -cos(angle), 0))
        across = Vector((cos(angle), sin(angle), 0))
        count = bays[i % 2]
        pitch = width / count
        for j in range(count):
            q = out * depth / 2 + across * (j * pitch - width / 2)
            size = 1.234 if entrance else 0.975
            slab(wall, q.x, q.y, size, size, base, eave - 0.493)
            if not web:
                slab(caps, q.x, q.y, size + 0.178, size + 0.178, base, base + 0.357)
                slab(caps, q.x, q.y, size + 0.28, size + 0.28, eave - 1.242, eave - 0.583)
                for offset in range(1, 5):
                    p = out * (depth / 2 - 1.613) + across * ((j + offset / 5) * pitch - width / 2)
                    if abs(p.dot(across)) < width / 2 - 1.763:
                        sash.box((p.x, p.y, (base + eave) / 2), (0.112, 0.181, eave - base - 0.146), angle)
        center = out * (depth / 2 - 1.62)
        sash.box((center.x, center.y, base + (eave - base) * 0.632), (width - 3.125, 0.219, 0.218), angle)
    if entrance:
        doors = site.part("主馆 · 铜门", "bronze")
        reveal = site.part("主馆 · 玄关", "ink")
        for x in (-w / 11, 0, w / 11):
            y = -d / 2 + 1.462
            slab(reveal, x, y, 5.266, 0.459, base, base + 4.914)
            slab(wall, x, y, 5.291, 0.61, base + 3.827, base + 4.126)
            for j in range(-2, 3):
                slab(doors, x + j * 1.23, y - 0.253, 0.129, 0.211, base, base + 3.847)
            if not web:
                doors.box((x, y - 0.29, base + 3), (4.951, 0.115, 0.116))
                for dx in (-1.404, -1.051, 1.051, 1.404):
                    slab(doors, x + dx, y - 0.481, 0.063, 0.068, base + 0.746, base + 1.761)
                    for h in (base + .82, base + 1.69):
                        doors.box((x + dx, y - .333, h), (.045, .254, .045))


def axial(site, web):
    podium = site.part("主馆 · 叠台", "granite")
    coping = site.part("主馆 · 栏板", "paleGranite")
    _course(
        podium,
        [
            (-6 if web else -0.29, 98.956, 68.532),
            (0.35, 98.956, 68.532),
            (0.59, 97.968, 67.542),
            (6.514, 96.451, 65.093),
        ],
    )
    _course(coping, [(6.451, 96.617, 65.179), (6.96, 97.336, 65.613)])
    for sign in (-1, 1):
        x = sign * 32.964
        slab(coping, x, -32.163, 30.027, 0.648, 6.87, 7.676)
        slab(coping, x, -32.163, 30.349, 0.837, 7.67, 7.919)
        if not web:
            # Joints of the light granite dressing step back with the podium.
            line = site.part("主馆 · 花岗石分缝", "deck")
            for k in range(1, 9):
                z = k * 0.704
                reach = 33.771 - (z - 0.59) * 1.2245 / 5.924
                line.box((x, -reach - 0.006, z), (30.579, 0.025, 0.033))
            for k in range(15):
                slab(coping, sign * (18.026 + k * 2.117), -32.163, 0.569, 0.848, 6.88, 8.121)
            for k in range(16):
                xx = sign * (17.899 + k * 1.943)
                for py in (-31.21, -29.507, -27.804, -26.101):
                    coping.box((xx, py, 6.965), (0.025, 1.672, 0.013))
    gallery(site, web, "主馆", (84.128, 50.349), 6.952, 14.484, (11, 6), entrance=True)
    pitched(site, web, "主馆", 14.484, (97.674, 60.517), (77.651, 40.491), 3.513)
    lantern(site, web, "主馆", (77.327, 40.167), 17.964, 20.658, big=True)
    pitched(site, web, "主馆", 20.631, (82.172, 44.728), (60.784, 29.491), 3.214)
    lantern(site, web, "主馆", (60.511, 29.281), 23.721, 26.715, big=True)
    pitched(site, web, "主馆", 26.564, (65.246, 35.598), (24.348, 0.95), 11.726, crown=True)


def stairs(site, web):
    stone = site.part("主馆 · 中轴台阶", "paleGranite")
    wall = site.part("主馆 · 台阶侧墙", "granite")
    # The first tread projects over the existing forecourt by a few centimetres.
    foot = -38.37
    landing = -21.907
    run = landing - foot
    _stairs(stone, 0, landing, 32.806, 6.96, run, 39)
    if not web:
        seams = site.part("主馆 · 踏步压条", "deck")
        for j in range(39):
            y = foot + j * run / 39
            z = (j + 1) * 6.96 / 39
            seams.box((0, y + 0.027, z - 0.108), (32.766, 0.093, 0.105))
    if web:
        slab(wall, 0, (foot + landing) / 2, 33.75, run, -3.02, 0)
    for sign in (-1, 1):
        x = sign * 16.815
        _section(
            wall,
            x,
            0,
            pi / 2,
            [(foot, -0.276), (landing + 0.37, -0.276), (landing + 0.37, 7.132), (foot, 0.41)],
            -0.446,
            0.446,
        )
        stone.beam((x, foot, 1.15), (x, landing, 8.093), 0.744, 0.282)
        for j in range(9):
            y = foot + run * j / 8
            z = 6.96 * j / 8
            slab(stone, x, y, 0.69, 0.655, z + 0.137, z + 1.27)
            if not web:
                slab(stone, x, y, 0.773, 0.724, z + 1.11, z + 1.238)
        if not web:
            for dz in (0.537, 0.792):
                stone.beam((x, foot, dz), (x, landing, 6.96 + dz), 0.318, 0.139)
            for j in range(40):
                y = foot + run * (j + 0.5) / 40
                z = 6.96 * (j + 0.5) / 40
                slab(stone, x, y, 0.139, 0.139, z + 0.218, z + 1.176)


def shoulders(site, web):
    side = site.part("侧楼 · 高台", "granite")
    _course(side, [(-6 if web else -0.28, 35.61, 37.62), (5.061, 34.133, 36.573), (5.341, 34.829, 36.895)])
    gallery(site, web, "侧楼", (31.346, 28.445), 5.331, 12.121, (5, 4))
    pitched(site, web, "侧楼", 12.121, (37.267, 34.903), (30.013, 27.626), 2.804)
    lantern(site, web, "侧楼", (29.907, 27.493), 14.815, 17.639)
    pitched(site, web, "侧楼", 17.637, (33.546, 30.428), (10.452, 0.68), 8.694, crown=True)


def wings(site, web):
    side = site.part("两翼 · 高台", "granite")
    _course(side, [(-6 if web else -0.27, 41.611, 36.606), (2.817, 40.18, 35.262), (3.023, 40.663, 35.732)])
    gallery(site, web, "两翼", (36.262, 31.214), 3.015, 9.522, (5, 5))
    pitched(site, web, "两翼", 9.522, (43.664, 38.018), (34.922, 28.714), 3.371)
    lantern(site, web, "两翼", (34.413, 28.401), 12.753, 15.183)
    pitched(site, web, "两翼", 15.148, (38.192, 32.613), (13.427, 0.806), 8.486, crown=True)


def passage(site, web):
    slab(site.part("连廊 · 侧墙", "paleGranite"), 0, 0, 14.159, 5.935, 0, 8.27)
    slab(site.part("连廊 · 采光带", "deepGlass"), 0, 0, 14.27, 5.999, 3.501, 7.732)
    pitched(site, web, "连廊", 8.212, (16.414, 7.186), (11.617, 0.647), 1.431, crown=True)


def court_entry(site):
    # This module faces -Y. Turn the two doors inward, leaving the centre unbuilt.
    wall = site.part("两翼入口 · 柱下", "paleGranite")
    _stairs(wall, 0, 0, 10.223, 3.023, 7.709, 16)
    slab(wall, 0, 1.91, 10.978, 3.981, 0, 3.033)
    slab(site.part("两翼入口 · 门廊", "deepGlass"), 0, 3.68, 4.983, 0.63, 3.016, 8.313)
    for sign in (-1, 1):
        slab(site.part("两翼入口 · 门框", "bronze"), sign * 2.353, 3.31, 0.159, 0.18, 3.031, 7.329)
        slab(wall, sign * 5.289, 0.442, 0.594, 0.59, 2.969, 9.14)
        wall.beam((sign * 5.373, -7.739, 0.235), (sign * 5.373, 0, 3.168), 0.567, 0.338)
    slab(wall, 0, 3.322, 4.877, 0.221, 6.68, 6.947)
    slab(wall, 0, 3.322, 0.181, 0.221, 3.018, 6.736)
    slab(wall, 0, 2.924, 12.121, 7.71, 8.647, 9.113)


def forecourt(site):
    """An independent ground for the study. The map has terrain-following paths."""
    paving = site.part("前庭 · 中轴铺石", "paleGranite")
    band = site.part("前庭 · 铺装分缝", "granite")
    hedge = site.part("前庭 · 花池", "pineNeedles")
    slab(paving, 0, -54.7, 91.4, 67.6, -0.29, -0.011)
    for j in range(26):
        slab(band, 0, -87.09 + 2.479 * j, 87.57, 0.152, -0.034, 0.013)
    for j in range(-5, 6):
        slab(band, j * 7.47, -55.74, 0.146, 63.76, -0.037, 0.011)
    for side in (-1, 1):
        for x in (12.477, 14.805):
            slab(band, side * x, -63.432, 0.593, 49.89, -0.043, 0.044)
        for y in (-82.06, -71.85, -43.42, -31.95):
            x = side * 27.6
            slab(band, x, y, 18.5, 8.74, -0.098, 0.346)
            slab(hedge, x, y, 17.94, 8.09, 0.297, 0.685)
            for dx in (-7.5, 7.5):
                for dy in (-2.623, 2.623):
                    hedge.lathe(
                        [(0.87, 0.528), (1.056, 0.79), (0.875, 1.247), (0.377, 1.484)],
                        (x + dx, y + dy, 0),
                        12,
                    )


def build(web=False):
    main = Assembly("湖北省博物馆")
    axial(main, web)
    emit(main, web, [placement((0, 10.8, 0))])
    entry = Assembly("湖北省博物馆")
    stairs(entry, web)
    if not web:
        forecourt(entry)
    emit(entry, web, [placement((0, 0, 0))])
    bays = Assembly("湖北省博物馆")
    shoulders(bays, web)
    emit(bays, web, [placement((s * 53.1, 19.35, 0)) for s in (-1, 1)])
    halls = Assembly("湖北省博物馆")
    wings(halls, web)
    emit(halls, web, [placement((s * 66, y, 0)) for s in (-1, 1) for y in (-21.72, -62.46)])
    links = Assembly("湖北省博物馆")
    passage(links, web)
    emit(links, web, [placement((s * 58.7, y, 0)) for s in (-1, 1) for y in (-42.1, -1.399)])
    doors = Assembly("湖北省博物馆")
    court_entry(doors)
    emit(doors, web, [placement((s * 45.72, -56.215, 0), -s * pi / 2) for s in (-1, 1)])
