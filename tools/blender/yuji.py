"""禹稷行宫 · 四柱三门、卷棚廊庑与大殿。

Align the Tripo gate by its central arch. The courtyard, galleries and
four-bay depth of the main hall follow the site outline (OSM relation
18020883), the municipal museum and the two photographs from inside.
"""

from math import cos, pi, sin, tau

from mathutils import Vector

from courtyard import arch, brackets, casements, coping, foundation, opening, repeat, stone_lions
from gardens import Assembly, arcade_body, flight, slab, voussoirs
from mesh import Part, placement
from roofwork import gable_roof, moulding, strip, tablet


REFERENCE = (21.97, -90, (0.922, -13.913, -0.638))
DIRECTION = (0.377, -1, 0.387)
SUN = (0.581, 0.796, -1)
EXPOSURE = -0.302
DETAILS = (
    ("facade", "宫门 · 石券题额", (0, -14.35, 5.414), (-0.033, -1, 0.076), 19.913),
    ("court", "天井 · 萬世蒙澤", (0, -0.85, 4.116), (0.061, -1, 0.012), 13.182),
)
SIDES = (-1, 1)
GATE = -14.553
PAVING = 0.871
DAIS = 1.717
POST = 2.476


def plaque_field(site, web, x, width, bottom, height, title, central):
    """The stepped double black border runs around each recessed whitewashed panel."""
    paint = site.part("宫门 · 朱漆", "chuLacquer")
    dark = site.part("宫门 · 墨线", "ink")
    frame = site.part("宫门 · 粉线", "enamelWhite")
    w = width * 0.5 - 0.154
    z = (bottom + height) / 2
    h = (height - bottom) * 0.5 - 0.31
    for side in SIDES:
        slab(paint, x, GATE - 0.061, width, 0.173, z + side * (h + 0.303) - 0.223,
             z + side * (h + 0.303) + 0.223)
        if central or side * x > 0:
            slab(paint, x + side * (width / 2 - 0.033), GATE - 0.071, 0.219, 0.201, PAVING, height + 0.42)
        cap = site.part("宫门 · 石托", "stone")
        slab(cap, x + side * (width / 2 - 0.361), GATE - 0.093, 0.39, 0.316, bottom - 0.681, bottom - 0.226)
        frame.box((x + side * w, GATE - 0.053, z), (0.101, 0.096, h * 2 + 0.057))
        line = [(-w, h), (-w * 0.596, h), (-w * 0.529, h - 0.081),
                (w * 0.529, h - 0.081), (w * 0.596, h), (w, h)]
        for (xa, za), (xb, zb) in zip(line, line[1:]):
            frame.beam((x + xa, GATE - 0.051, z + side * za),
                       (x + xb, GATE - 0.051, z + side * zb), 0.134)
            dark.beam((x + xa, GATE - 0.119, z + side * za),
                      (x + xb, GATE - 0.119, z + side * zb), 0.036)
        slab(dark, x + side * w, GATE - 0.106, 0.033, 0.038, z - h, z + h)
        gold = site.part("宫门 · 沥粉描金", "bronze")
        for other in SIDES:
            cx, cz = x + other * (w - 0.421), z + side * (h + 0.303)
            line = [(-0.368, -0.127), (0.368, -0.127), (0.368, 0.127),
                    (-0.317, 0.127), (-0.317, 0), (0.15, 0)]
            for u, v in zip(line, line[1:]):
                gold.beam((cx + other * u[0], GATE - 0.152, cz + u[1]),
                          (cx + other * v[0], GATE - 0.152, cz + v[1]), 0.026)
    tablet(site, web, title, (x, GATE - 0.159, z), 2.561 if central else 1.536,
           1.075 if central else 0.846, face="enamelWhite", trim="ink", letters="plaqueInk")


def entrance_plants(web):
    """Pair of cycads in the square tubs beside the ancestral gate."""
    tub = Assembly("宫门")
    wood = tub.part("宫门 · 木花槽", "qcWood")
    green = tub.part("宫门 · 苏铁", "pineNeedles")
    soil = tub.part("宫门 · 泥土", "shadow")
    slab(wood, 0, 0, 1.237, 0.913, 0.048, 0.565)
    slab(wood, 0, 0, 1.282, 0.967, 0.507, 0.631)
    slab(soil, 0, 0, 1.124, 0.842, 0.627, 0.646)
    wood.cylinder(0, 0, 0.645, 0.991, 0.119, 9)
    for level in range(2 if web else 3):
        count = 7 if web else 11
        for i in range(count):
            angle = tau * (i + 0.362 * level) / count
            direction = Vector((cos(angle), sin(angle), 0))
            axis = Vector((-sin(angle), cos(angle), 0))
            length = 0.902 - 0.179 * level
            points = []
            for t in (0, 0.329, 0.619, 0.874, 1):
                z = 0.897 + (1.237 + 0.218 * level) * t - 0.939 * t * t
                mid = Vector((0, 0, z)) + length * t * direction
                reach = axis * (0.025 + 0.068 * sin(t * pi))
                points.append([mid + reach, mid + Vector((0, 0, 0.052)), mid - reach])
            strip(green, points)
    repeat(tub, [placement((s * 3.116, GATE - 1.331, 0)) for s in SIDES])


def facade(site, web):
    stairs = site.part("宫门 · 踏跺", "granite")
    fascia = site.part("宫门 · 叠枋", "qcScreen")
    for side, title in ((0, "禹稷行宮"), (-1, "陳常"), (1, "錫範")):
        x = 4.693 * side
        width = 4.988 if not side else 4.398
        spring, radius = (3.771, 0.911) if not side else (3.232, 0.761)
        low, high = (5.449, 8.948) if not side else (4.703, 7.202)
        arch(site, "宫门", web, x, GATE, width, PAVING, spring, radius, high + 0.596,
             stone="paleGranite", trim=0.279, closed=bool(side), door="chuLacquer")
        plaque_field(site, web, x, width, low, high, title, not side)
        slab(fascia, x, GATE + 0.291, width + 0.107, 0.892, high + 0.27, high + 0.671)
        slab(fascia, x, GATE + 0.291, width + 0.2, 1.14, high + 0.577, high + 0.744)
        coping(site, "宫门", web, x, GATE + 0.294, high + 0.787, width + 0.385, 1.555,
               0.318, curl=0.03 if side else 0.189)
        if not web:
            gold = site.part("宫门 · 金线", "bronze")
            for z in (high + 0.324, high + 0.55):
                gold.box((x, GATE - 0.156, z), (width, 0.04, 0.026))
            for i in range(-7, 8):
                fascia.box((x + width * i / 16, GATE - 0.19, high + 0.491), (0.175, 0.131, 0.171))
        w = radius * 2 + 0.127
        flight(stairs, x, GATE - 1.771, w, 1.776, 0.027, PAVING, 5)
        for s in SIDES:
            ax = x + s * (w / 2 + 0.137)
            stairs.beam((ax, GATE - 1.654, 0.202), (ax, GATE, PAVING + 0.069), 0.292, 0.251)
            slab(stairs, ax, GATE - 1.68, 0.324, 0.36, 0.027, 0.279)
    stone_lions("宫门", web, 2.095, GATE - 0.627, 0.054, 1.049)
    entrance_plants(web)
    for s in SIDES:
        x = s * 2.556
        fascia.beam((x, GATE + 0.286, 10.171), (x + 0.193 * s, GATE + 0.286, 10.863), 0.125)
        fascia.beam((x + 0.193 * s, GATE + 0.286, 10.782), (x - 0.013 * s, GATE + 0.286, 10.896), 0.126)


def screen_walls(site, web):
    """Stepped party walls screen the roof valleys, as seen from the Qingchuan upper gallery."""
    walls = site.part("封火墙 · 粉墙", "enamelWhite")
    trim = site.part("封火墙 · 杈枋", "ink")
    red = site.part("封火墙 · 红带", "chuLacquer")
    for s in SIDES:
        for y, span, height in ((-12.247, 4.628, 8.592), (-5.524, 8.913, 6.226), (0.211, 2.615, 8.843)):
            x = (6.992 if y > 0 else 6.789) * s
            slab(walls, x, y, 0.391, span, PAVING, height)
            slab(trim, x, y, 0.503, span + 0.044, height - 0.509, height - 0.286)
            slab(red, x, y, 0.512, span + 0.096, height - 0.269, height - 0.186)
            slab(trim, x, y, 0.556, span + 0.177, height - 0.161, height + 0.041)
            if not web:
                n = round(span / 0.177)
                for k in range(n):
                    y0 = y + span * ((k + 0.5) / n - 0.5)
                    trim.beam((x - 0.294, y0, height), (x + 0.294, y0, height), 0.11)
        x = 6.789 * s
        slab(trim, x, -5.558, 0.622, 9.231, 6.253, 6.334)
        stone = site.part("封火墙 · 墀头", "paleGranite")
        slab(stone, x, GATE - 0.179, 0.438, 0.439, 5.698, 8.513)
        for z, length in ((5.632, 0.572), (6.226, 0.599), (8.331, 0.669)):
            slab(stone, x, GATE - 0.213, 0.547, length, z, z + 0.154)
        coping(site, "封火墙", web, x, GATE - 0.212, 8.536, 0.691, 0.858, 0.191, curl=0)
        for y in (GATE, -10.107, -1.113):
            trim.lathe([(0.143, 0), (0.122, 0.177), (0.167, 0.231), (0.053, 0.457)],
                       (x if y < -5 else 6.992 * s, y, 8.815 if y != -10.107 else 8.492), sides=8)


def inward_roof(site, web, name, poses, width, run, top, eave, turn):
    """Tiled slope facing the open court, with a concave sweep under a raised wall."""
    unit = Assembly(name)
    roll = unit.part(name + " · 板瓦", "qcSlate")
    fascia = unit.part(name + " · 封檐", "ink")
    rafters = unit.part(name + " · 红椽", "chuLacquer")
    steps = (0, 0.429, 0.733, 1) if web else tuple(i / 9 for i in range(10))
    n = 3 if web else 12

    def at(u, t):
        return Vector((u * width / 2, run * t,
                       eave + (top - eave) * (0.575 * t + 0.425 * t**2) + turn * u**6 * (1 - t)))

    top_grid = [[at(i / n, t) for i in range(-n, n + 1)] for t in steps]
    lower = [[p - Vector((0, 0, 0.167)) for p in line] for line in top_grid]
    strip(roll, top_grid)
    strip(rafters, lower, True)
    strip(fascia, [lower[0], top_grid[0]])
    strip(fascia, [top_grid[-1], lower[-1]])
    for i in (0, -1):
        edge = [row[i] for row in top_grid]
        strip(fascia, [edge, [row[i] for row in lower]], reverse=(i == 0))
        moulding(fascia, edge, 0.121, 0.156)
    count = round(width / (0.417 if web else 0.177))
    for i in range(1, count):
        line = [at(2 * i / count - 1, t) for t in steps]
        moulding(roll, line, 0.096, 0.056)
        if not web:
            rafters.beam(line[0] - Vector((0, 0, 0.201)), line[3] - Vector((0, 0, 0.201)), 0.103)
    repeat(unit, poses)


def front_hall(site, web):
    posts = site.part("前殿 · 木柱", "chuLacquer")
    lintel = site.part("前殿 · 穿枋", "qcScreen")
    for x in (-6.432, -2.223, 2.223, 6.432):
        for y in (-13.811, -10.844):
            posts.cylinder(x, y, PAVING, 5.643, 0.174, 8 if web else 16)
    slab(lintel, 0, -10.838, 13.06, 0.349, 4.967, 5.327)
    slab(lintel, 0, -12.367, 13.311, 3.569, 5.321, 5.456)
    for s in SIDES:
        arcade_body(posts, s * 4.4, 3.972, -10.836, -10.69, PAVING, 3.181, 1.707, 5.251)
        inward_roof(site, web, "前殿", [placement((s * 4.593, -9.859, 0), pi)],
                    4.259, 4.013, 7.515, 5.473, 0.067)
    inward_roof(site, web, "前殿", [placement((0, -9.675, 0), pi)],
                5.293, 4.331, 8.621, 5.647, 0.894)
    arcade_body(posts, 0, 4.865, -10.863, -10.703, PAVING, 2.074, 3.591, 5.476)
    voussoirs(lintel, 0, -10.861, 2.074, 1.796, width=0.211)
    for s in SIDES:
        slab(posts, s * 1.901, -10.967, 0.218, 0.363, PAVING, 2.079)


def galleries(site, web):
    floor = site.part("廊庑 · 石沿", "paleGranite")
    timber = site.part("廊庑 · 挑梁", "qcWood")
    fret = site.part("廊庑 · 挂落", "plaster")
    inner = site.part("廊庑 · 栏杆", "qcScreen")
    inward_roof(site, web, "廊庑", [placement((s * 2.49, -5.501, 0), -s * pi / 2) for s in SIDES],
                10.037, 4.322, 5.914, 4.638, 0.053)
    for side in SIDES:
        slab(floor, side * 5.02, -5.881, 3.991, 9.832, PAVING, 1.038)
        slab(timber, side * 3.105, -5.877, 0.296, 9.773, 4.006, 4.407)
        slab(timber, side * 4.784, -5.77, 3.921, 9.899, 4.138, 4.568)
        for y in (-10.432, -7.51, -4.588, -1.666):
            timber.cylinder(side * 3.16, y, 1.034, 4.304, 0.113, 8 if web else 16)
            floor.cylinder(side * 3.16, y, PAVING, 1.228, 0.143, 8)
            timber.box((side * 4.831, y, 4.314), (4.137, 0.166, 0.354))
        for z in (1.209, 1.695):
            inner.box((3.133 * side, -5.925, z), (0.11, 9.221, 0.107))
        for i in range(18):
            y = -10.317 + i * 0.52
            inner.box((side * 3.133, y, 1.48), (0.072, 0.057, 0.492))
            if not web:
                for dz in (0, 0.161):
                    fret.box((side * 3.088, y, 3.782 + dz), (0.035, 0.382, 0.031))
                fret.box((side * 3.088, y + 0.179, 3.895), (0.035, 0.035, 0.252))


def main_hall(site, web):
    wall = site.part("大殿 · 山墙", "enamelWhite")
    plinth = site.part("大殿 · 石座", "paleGranite")
    stone = site.part("大殿 · 踏跺", "granite")
    paint = site.part("大殿 · 抱柱", "qcRed")
    inner = site.part("大殿 · 堂屋", "qcScreen")
    beam = site.part("大殿 · 额枋", "chuLacquer")
    carved = site.part("大殿 · 檐饰", "bronze")
    slab(stone, 0, 6.88, 13.956, 15.312, PAVING, DAIS - 0.128)
    slab(plinth, 0, 6.867, 14.067, 15.52, DAIS - 0.129, DAIS)
    flight(plinth, 0, -2.421, 3.714, 1.535, PAVING, DAIS, 5)
    for sign in SIDES:
        stone.beam((sign * 2.021, -2.327, 1.021), (sign * 2.021, -0.841, DAIS + 0.047), 0.369, 0.298)
        slab(wall, sign * 6.76, 6.946, 0.427, 15.36, DAIS, 7.794)
        slab(plinth, sign * 6.764, 6.966, 0.536, 15.401, 1.69, 2.009)
        slab(beam, sign * 6.474, -0.69, 0.346, 0.393, DAIS, 7.236)
    slab(wall, 0, 14.337, 13.626, 0.424, DAIS, 7.798)
    slab(inner, 0, 10.681, 13.415, 7.161, DAIS, 7.827)
    for s in SIDES:
        slab(inner, s * 4.034, 4.696, 5.371, 5.291, DAIS, 7.827)
        slab(beam, s * 1.384, 2.009, 0.197, 0.181, DAIS, 5.368)
    slab(inner, 0, 4.636, 3.071, 5.183, 5.249, 7.778)
    slab(inner, 0, 6.875, 2.513, 0.379, 2.527, 5.436)
    slab(beam, 0, 5.714, 2.674, 1.557, DAIS, 2.525)
    slab(inner, 0, 5.723, 2.824, 1.682, 2.527, 2.738)
    altar = site.part("大殿 · 供案", "qcGilt")
    slab(altar, 0, 5.512, 1.534, 1.004, 2.703, 2.846)
    # Small gilt votive figure inside the central bay. Keep its silhouette legible through the doors.
    altar.lathe([(0.476, 2.814), (0.515, 2.948), (0.353, 3.082), (0.361, 3.687),
                 (0.414, 3.838), (0.179, 3.972)], (0, 5.495, 0), sides=10)
    altar.lathe([(0.125, 3.881), (0.172, 4.028), (0.173, 4.224), (0.134, 4.306)],
                (0, 5.467, 0), sides=12)
    slab(altar, 0, 5.481, 0.413, 0.49, 4.231, 4.319)
    for s in SIDES:
        altar.beam((s * 0.302, 5.476, 3.768), (s * 0.426, 5.173, 3.361), 0.276)
        altar.beam((s * 0.427, 5.174, 3.373), (s * 0.129, 5.06, 3.419), 0.231)
        altar.beam((s * 0.281, 5.391, 3.176), (s * 0.332, 5.035, 2.969), 0.365)
        carved.box((s * 1.107, 6.584, 3.869), (0.057, 0.125, 2.417))
    slab(beam, 0, 6.661, 13.769, 15.164, 7.32, 7.779)
    for x in (-6.198, -POST, POST, 6.198):
        plinth.lathe([(0.331, DAIS), (0.302, DAIS + 0.209), (0.267, DAIS + 0.269)], (x, -0.448, 0), sides=10)
        paint.cylinder(x, -0.448, DAIS + 0.188, 7.536, 0.215, 10 if web else 20)
        for s in SIDES:
            if abs(x + s) > 6.1:
                continue
            carved.beam((x + s * 0.142, -0.466, 5.232), (x + s * 0.742, -0.466, 5.989), 0.169, 0.174)
    for z, h in ((5.997, 0.293), (6.467, 0.243), (6.721, 0.139), (7.334, 0.139)):
        beam.box((0, -0.424, z), (13.574, 0.407, h))
        carved.box((0, -0.628, z + h * 0.341), (13.517, 0.034, 0.049))
    brackets("大殿", web, [placement((i * 0.779, -0.438, 6.721)) for i in range(-8, 9)], 0.839, "qcPaint")
    tablet(site, web, "萬世蒙澤", (0, -0.934, 6.745), 3.917, 1.017, trim="plaqueInk")
    if not web:
        altar.lathe([(0.125, 3.784), (0.174, 3.978), (0.078, 4.117)], (0, 5.352, 0), sides=13)
        altar.lathe([(0.191, 4.242), (0.175, 4.398), (0.084, 4.423)], (0, 5.498, 0), sides=10)
        for s in SIDES:
            for i in range(4):
                x = s * (0.109 + i * 0.033)
                carved.beam((x, 5.301, 3.802), (s * 0.047 + x * 0.5, 5.021, 3.48), 0.026)
            altar.lathe([(0.161, 3.249), (0.178, 3.401), (0.097, 3.586)], (s * 0.38, 5.142, 0), sides=11)
            altar.lathe([(0.116, 3.322), (0.122, 3.386), (0.083, 3.531)], (s * 0.089, 5.014, 0), sides=10)
            altar.lathe([(0.136, 2.831), (0.205, 2.979), (0.151, 3.094)], (s * 0.296, 5.117, 0), sides=12)
            carved.beam((s * 0.231, 5.214, 3.855), (s * 0.043, 5.111, 3.574), 0.064)
        # Carry the pendants on a rail clear of the curved head.
        carved.box((0, 5.243, 4.249), (0.351, 0.038, 0.02))
        for x in range(-3, 4):
            carved.box((x * 0.051, 5.229, 4.155), (0.015, 0.012, 0.207))
        for x in (-2.07, 2.07):
            carved.box((x, -0.641, 6.029), (0.423, 0.065, 0.132))
    leaves, transoms = [], []
    for i in range(-6, 7):
        x = i * 0.951
        transoms.append(opening(x, 2.049, 5.659, 0.82, 0.534))
        if abs(i) <= 1:
            continue
        leaves.append(opening(x, 2.049, 4.094, 0.802, 2.293))
        beam.box((x, 1.983, 2.364), (0.854, 0.119, 0.984))
        if not web:
            for sign in SIDES:
                carved.box((x, 1.911, 2.364 + sign * 0.375), (0.653, 0.03, 0.032))
                carved.box((x + 0.327 * sign, 1.911, 2.364), (0.03, 0.03, 0.763))
    casements("大殿隔扇", web, leaves, frame="qcWood", glass="plaqueInk", columns=6, rows=9, sill="qcWood")
    casements("大殿横披", web, transoms, frame="bronze", glass="qcScreen",
              columns=3, rows=2, margin=True, sill=None)
    gable_roof(site, "大殿", web, 0, 6.575, 7.782, 14.354, 16.799, 3.568, tile="qcSlate",
               ridge="ink", gable="enamelWhite", thickness=0.221, pitch=0.214, turn=0.186)
    stone.box((0, 6.575, 11.479), (14.467, 0.314, 0.269))
    trim = site.part("大殿 · 勒脚", "qcSlate")
    for z, h in ((1.934, 0.096), (7.199, 0.164), (7.614, 0.18)):
        trim.box((0, 14.563, z), (13.999, 0.304, h))
        for s in SIDES:
            trim.box((s * 6.981, 8.417, z), (0.231, 12.619, h))
    if web:
        tile = Part("大殿 / 斜坡 · 瓦垄", "qcSlate")
        steps = ((-8.367, 7.812), (-4.181, 9.352), (0, 11.379), (4.181, 9.352), (8.367, 7.812))
        for (a, b), (c, d) in zip(steps, steps[1:]):
            tile.beam((0, a, b), (0, c, d), 0.089)
        tile.instance([placement((i * 0.437, 6.575, 0)) for i in range(-15, 16)])
    for s in SIDES:
        x = 7.111 * s
        stone.beam((x, 6.575, 11.368), (x + 0.176 * s, 6.585, 12.112), 0.269)
        stone.beam((x + 0.163 * s, 6.575, 12.047), (x - 0.132 * s, 6.575, 12.157), 0.171)


def court(site, web):
    ware = site.part("天井 · 铜鼎", "shadow")
    band = site.part("天井 · 鼎口", "bronze")
    y = -3.874
    ware.lathe([(0.309, 1.264), (0.597, 1.362), (0.714, 1.622), (0.692, 1.826),
                (0.658, 1.885), (0.714, 1.964), (0.603, 2.008), (0.564, 1.893), (0.511, 1.524)],
               (0, y, 0), sides=14 if web else 30)
    band.lathe([(0.726, 1.948), (0.723, 2.006), (0.611, 2.036)],
               (0, y, 0), sides=14 if web else 30, cap_top=False, cap_bottom=False)
    for i in range(3):
        a = tau * i / 3 + pi / 2
        ware.beam((0.56 * cos(a), y + 0.56 * sin(a), PAVING), (0.46 * cos(a), y + 0.46 * sin(a), 1.493), 0.182)
    for s in SIDES:
        ware.beam((0.602 * s, y, 1.862), (0.835 * s, y, 2.242), 0.104)
        ware.box((0.731 * s, y, 2.247), (0.316, 0.136, 0.091))
        stone = site.part("天井 · 石凳", "granite")
        slab(stone, 2.646 * s, -6.251, 0.42, 2.907, 1.26, 1.377)
        for dy in (-1.119, 1.119):
            slab(stone, 2.646 * s, -6.251 + dy, 0.314, 0.162, PAVING, 1.285)
    if not web:
        bed = site.part("天井 · 石板缝", "granite")
        for i in range(-2, 3):
            slab(bed, 1.089 * i, -5.641, 0.017, 9.467, PAVING - 0.031, PAVING + 0.008)
        for y in range(-10, -1):
            slab(bed, 0, y, 5.838, 0.017, PAVING - 0.014, PAVING + 0.007)
    timber = site.part("天井 · 钟架", "qcWood")
    for s in SIDES:
        x = 4.626 + s * 0.656
        if web:
            timber.box((x, 0.253, 2.578), (0.169, 0.18, 1.913))
        else:
            # The bell frame splays both ways on the dais beside the hall.
            for t in SIDES:
                timber.beam((x + s * 0.089, 0.253 + t * 0.495, DAIS - 0.031),
                            (x, 0.253 + t * 0.04, 3.643), 0.123)
            timber.box((x + s * 0.073, 0.253, 1.953), (0.134, 1.023, 0.114))
    timber.box((4.626, 0.253, 3.503), (1.791, 0.23, 0.167))
    bell = site.part("天井 · 铜钟", "bronze")
    lining = [] if web else [(0.273, 3.062), (0.372, 2.367), (0.448, 2.231), (0.429, 2.163)]
    bell.lathe([*lining, (0.493, 2.163), (0.518, 2.238), (0.427, 2.368), (0.332, 3.102),
                (0.192, 3.229), (0.07, 3.269), (0.07, 3.447)],
               (4.621, 0.253, 0), sides=14 if web else 28)


DETAIL_GROUPS = {"court": ("大殿", "萬世", "廊庑", "天井", "窗扇", "檐下", "地坪", "石坪")}


def build(web=False):
    site = Assembly("禹稷行宫")
    foundation("行宫", 14.393, 31.629, y=-0.977, stone="paleGranite")
    slab(site.part("地坪 · 天井", "stone"), 0, 0, 14.012, 29.126, 0.021, PAVING)
    facade(site, web)
    screen_walls(site, web)
    front_hall(site, web)
    galleries(site, web)
    main_hall(site, web)
    court(site, web)
    return site.finish()
