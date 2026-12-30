"""白云阁 · 高观山，内收白台与四向十字脊。

Huanghelou Sheji Jishi, plates 4-3-10 to 4-3-14, places the main floors
at 0, +6.24, +12 and +17.76 m and the roof frame at +25.20 m. The Tripo
reference captures the two upper roofs and part of a ground-floor wing.
Use its square lantern and balcony for registration. The remaining plan
follows the 34 m exhibition hall, including its two re-entrant hips.
"""

from math import cos, pi, sin

from mathutils import Vector

from courtyard import beam_ends, casements, crest, crest_tips, foundation, opening, pane, repeat, tile_lines
from gardens import Assembly, elevation_prism, flight, slab
from mesh import Part, placement
from roofwork import moulding, strip, swept, tablet


REFERENCE = (25.413, -84.67, (-3.049, -0.489, 7.318))
DIRECTION = (-0.498, -1, 0.316)
SUN = (0.578, 0.844, -1)
BACKDROP = (0.713, 0.695, 0.628, 1)
EXPOSURE = -0.229
DETAILS = (
    ("south", "南门 · 檐廊与匾额", (0, -8.92, 5.611), (0.238, -1, 0.104), 24.35),
    ("cross", "西面 · 视通万里与十字脊", (0, 0, 19.17), (-1, -0.438, 0.167), 35.207),
)

SIGNS = (-1, 1)
QUARTERS = (0, pi / 2, pi, -pi / 2)
GROUND = 0.648
COURT = GROUND + 5.94
BALCONY = GROUND + 12
FOURTH = GROUND + 17.76
LOWER, UPPER = GROUND + 16.511, GROUND + 20.659
RIDGE = GROUND + 25.2
HIP = 4.021
TIMBER = "oldOchre"
TILE = "ink"


def footprint(overhang):
    """Offset the design's six column lines while keeping both lateral notches square."""
    a, b = 9 + overhang, 17 + overhang
    u, v = 5 + overhang, 10 + overhang
    end = 12.5 + overhang
    return [(-a, -a), (a, -a), (a, -u), (b, -u), (b, v), (a, v), (a, end), (-a, end),
            (-a, v), (-b, v), (-b, -u), (-a, -u)]


def skirt_roof(site, web):
    """One continuous skirt turning around the north and south bays, open at the terrace."""
    tiles = site.part("展厅 · 板瓦", TILE)
    ridges = site.part("展厅 · 斜脊", "ink")
    fascia = site.part("展厅 · 连檐", "qcScreen")
    wood = site.part("展厅 · 椽底", "timber")
    roll = site.part("展厅 · 筒瓦", "shadow")
    curb = site.part("展厅 · 寄檐墙", "enamelWhite")
    outside, inside = footprint(1.6), footprint(-1.6)
    n = len(outside)
    for j in range(n):
        k, i = (j + 1) % n, (j - 1) % n
        a, b, c = Vector(outside[j]), Vector(outside[k]), Vector(outside[i])
        d, e, f = Vector(inside[j]), Vector(inside[k]), Vector(outside[(k + 1) % n])
        left, right = (a - c).cross(b - a) > 0, (b - a).cross(f - b) > 0

        def point(u, t):
            xy = a.lerp(b, u).lerp(d.lerp(e, u), t)
            turn = 0.944 * ((1 - u)**6 * left + u**6 * right)
            z = GROUND + 5.26 + 1.724 * (0.414 * t + 0.586 * t * t) + turn * (1 - t)**3
            return Vector((xy.x, xy.y, z))

        across = max(3, round((b - a).length / (1.973 if web else 0.719)))
        m = 4 if web else 8
        rows = [[point(col / across, step / m) for col in range(across + 1)]
                for step in range(m + 1)]
        low = [[q - Vector((0, 0, 0.186)) for q in row] for row in rows]
        strip(tiles, rows)
        strip(wood, low, True)
        strip(fascia, [low[0], rows[0]])
        # Catch the underside at the wall line, below the flat terrace beyond the hips.
        seat = [point(col / across, 0.536) for col in range(across + 1)]
        strip(wood, [[Vector((p.x, p.y, COURT - 0.447)) for p in seat],
                     [p - Vector((0, 0, 0.132)) for p in seat]])
        strip(fascia, [rows[-1], low[-1]])
        moulding(ridges, [row[0] for row in rows], 0.263, 0.177)
        ridge = rows[-1]
        moulding(ridges, ridge, 0.307, 0.252)
        width = (e - d).length
        wall = (d + e) / 2
        curb.box((wall.x, wall.y, 7.018),
                 (width + 0.135, 0.17, 1.17) if abs(d.y - e.y) < 0.05 else (0.17, width + 0.135, 1.17))
        if not web:
            # In a re-entrant corner some rows start on a diagonal instead of the eave.
            axis = (b - a).normalized()
            start, end = (d - a).dot(axis), (e - b).dot(axis)
            low, high = min(0, start), (b - a).length + max(0, end)
            count = round((high - low) / 0.247)
            for col in range(1, count):
                x = low + (high - low) * col / count
                lo = max(0, x / start if start < 0 else 0,
                         (x - (b - a).length) / end if end > 0 else 0)
                hi = min(1, x / start if start > 0 else 1,
                         (x - (b - a).length) / end if end < 0 else 1)
                if hi - lo <= 0.013:
                    continue
                line = []
                for step in range(m + 1):
                    t = lo + step / m * (hi - lo)
                    u = (x - start * t) / ((b - a).length + t * (end - start))
                    line.append(point(u, t))
                moulding(roll, line, 0.127, 0.067)
    for y in (-7.4, 10.9):
        crest("展厅", web, 0, y, GROUND + 7.005, 14.629, 0.812)
    for s in SIGNS:
        crest("侧展厅", web, s * 11.383, -3.4, GROUND + 7.003, 7.789, 0.711)


def windows(web, poses):
    """Brown carved panels with two registers of figured lattice and a glass transom."""
    panel = Assembly("白云阁")
    dark = panel.part("槅扇 · 玻璃", "deepGlass")
    frame = panel.part("槅扇 · 木棂", TIMBER)
    stain = panel.part("槅扇 · 边梃", "qcScreen")
    pane(dark, web, 0, 0, 1, 1, 0.094, 0.128)
    for s in SIGNS:
        # The stiles return into the reveal, including the recessed side bays.
        pane(frame, web, 0.478 * s, 0, 0.088, 1.034, 0.153, 0.207)
        pane(frame, web, 0, 0.482 * s, 0.971, 0.061, 0.156, 0.082)
    pane(frame, web, 0, 0.242, 0.98, 0.09, 0.161, 0.092)
    pane(stain, web, 0, -0.109, 0.971, 0.042, 0.144, 0.046)
    if not web:
        for s in SIGNS:
            pane(frame, False, s * 0.343, -0.126, 0.048, 0.727, 0.136, 0.08)
        for z, stile in ((-0.303, 0.343), (0.055, 0.343), (0.362, 0.478)):
            # Short tenons join the wide lozenge to the stiles. The transom
            # has no inner stiles, so its two tenons span the wider opening.
            for s in SIGNS:
                pane(frame, False, s * (stile + 0.242) / 2, z, stile - 0.242, 0.016, 0.166, 0.064)
            for dx, dz in ((0.205, 0.078), (0.26, 0.049)):
                pts = [(0, -0.162, z - dz), (dx, -0.162, z),
                       (0, -0.162, z + dz), (-dx, -0.162, z)]
                for a, b in zip(pts, pts[1:] + pts[:1]):
                    frame.beam(a, b, 0.031, 0.019)
    repeat(panel, poses)


def entrance(site, web):
    stone = site.part("展厅 · 台明", "stone")
    light = site.part("展厅 · 白墙", "enamelWhite")
    red = site.part("廊柱 · 朱漆", TIMBER)
    shadow = site.part("门厅 · 暗线", "qcScreen")
    foundation(site.name, 35.329, 23.054, y=1.795)
    for y in (-9.968, 13.396):
        foundation(site.name, 9.916, 1.791, y=y)
    stone.prism(footprint(0.375), 0.038, GROUND)
    top = COURT - 0.263
    slab(light, 0, 2.5, 34.34, 15.264, GROUND, top)
    slab(light, 0, 11.25, 18.325, 2.68, GROUND, top)
    slab(light, 0, -7.04, 18.35, 4.192, COURT - 0.657, top)
    site.part("展厅 · 平台", "paleGranite").prism(footprint(-0.992), top - 0.116, COURT)
    flight(stone, 0, -10.815, 9.706, 1.525, 0.035, GROUND, 4)
    rear = Part("展厅 / 北门 · 石阶", "stone")
    flight(rear, 0, 0, 9.707, 1.437, 0.032, GROUND, 4)
    rear.instance([placement((0, 14.244, 0), pi)])
    panels = []
    for s in SIGNS:
        x = s * 7.011
        slab(light, x, -7.012, 3.973, 4.236, GROUND - 0.037, top)
        for y, width, cx, turn in ((-9.162, 3.794, x, 0), (-5.167, 3.639, s * 11, 0),
                                   (10.169, 3.686, s * 11, pi), (12.61, 3.738, s * 7, pi)):
            for j in range(6):
                panels.append(opening(cx + (j - 2.5) * width / 6, y, GROUND + 2.867,
                                      width / 6, 3.514, turn))
        slab(stone, x, -9.132, 3.937, 0.36, GROUND - 0.01, GROUND + 1.007)
        slab(red, x, -9.262, 4.127, 0.261, GROUND + 0.849, GROUND + 1.129)
        for j in range(6):
            panels.append(opening(s * 9.023, -7 + (j - 2.5) * 0.638, GROUND + 2.839,
                                  0.638, 3.492, s * pi / 2))
        for u in (2.5, 5, 9):
            r = 0.212 if u != 5 else 0.251
            red.cylinder(s * u, -9.079, GROUND + 0.107, GROUND + 5.461, r, 8 if web else 16)
            stone.cylinder(s * u, -9.079, GROUND, GROUND + 0.262, r * 1.329, 8 if web else 16)
            shadow.beam((s * u, -8.976, GROUND + 4.634), (s * u, -10.358, GROUND + 5.136), 0.245)
        for x in (5.019, 9.031, 12.995):
            slab(red, s * x, -5.195, 0.222, 0.185, GROUND + 0.593, top)
        beam_ends(red, s * 3.752, -9.134, GROUND + 4.259, 2.483, 0.56, 0.277)
    beam_ends(red, 0, -9.156, GROUND + 4.258, 4.991, 0.617, 0.267)
    slab(shadow, 0, -9.21, 18.368, 0.395, GROUND + 4.907, GROUND + 5.542)
    slab(shadow, 0, -5.198, 9.857, 0.451, GROUND, GROUND + 5.363)
    # The six north casements sit forward of the white wall, above a stone
    # flight. Return the frame into the wall rather than filling the lights.
    slab(stone, 0, 12.625, 9.328, 0.227, GROUND - 0.017, GROUND + 0.108)
    slab(red, 0, 12.625, 9.328, 0.227, GROUND + 4.156, GROUND + 4.326)
    if not web:
        for i in range(-3, 4):
            slab(red, i * 1.526, 12.623, 0.102, 0.174, GROUND + 0.049, GROUND + 4.225)
    windows(web, panels)
    casements("门厅", web,
              [opening((i - 2.5) * 1.526, y, GROUND + 2.142, 1.47, 4.125, a)
               for i in range(6) for y, a in ((-5.396, 0), (12.659, pi))],
              frame=TIMBER, columns=3, rows=3, margin=True, sill=None)
    # Both photographed boards rest on paired gilt shoes. The south pair
    # project from timber cleats tenoned into the arched lintel and eave beam.
    shoes = site.part("白雲閣 · 托脚", "bronze")
    bottom = GROUND + 3.477
    for s in SIGNS:
        slab(shadow, 1.382 * s, -9.329, 0.214, 0.342, bottom - 0.079, GROUND + 5.063)
        slab(shoes, 1.382 * s, -9.536, 0.302, 0.331, bottom - 0.153, bottom + 0.049)
    tablet(site, web, "白雲閣", (0, -9.609, bottom + 1.501 / 2), 3.886, 1.501)

def pedestal(site, web):
    """Deep windows in a white drum. The stepped cornice carries the third-floor walk."""
    base = site.part("白云台 · 白墙", "enamelWhite")
    trim = site.part("白云台 · 叠涩", "paleGranite")
    slab(base, 0, 0, 10, 10, COURT - 0.102, BALCONY - 0.701)
    for sx in SIGNS:
        for sy in SIGNS:
            slab(base, sx * 4.25, sy * 4.25, 3.498, 3.498, COURT - 0.087, GROUND + 10.261)
    pile = Assembly("白云台")
    lintel = pile.part("花罩 · 雀替", "timber")
    beam_ends(lintel, 0, -5.908, GROUND + 9.94, 5.081, 0.785, 0.172)
    if not web:
        carving = pile.part("花罩 · 卷草", "qcScreen")
        for s in SIGNS:
            for i in range(4):
                x, z = s * (2.414 - 0.19 * i), GROUND + 9.005 + 0.133 * i
                slab(carving, x, -5.968, 0.115, 0.156, z, GROUND + 9.67)
        for j in range(-13, 14):
            slab(pile.part("花罩 · 齿纹", "paleGranite"), j * 0.411, -6.009, 0.051, 0.057, GROUND + 9.796, GROUND + 10.192)
    repeat(pile, [placement((0, 0, 0), a) for a in QUARTERS])
    casements("白云台", web,
              [opening(5 * sin(a), -5 * cos(a), GROUND + 8.007, 4.807, 3.499, a) for a in QUARTERS],
              frame="qcScreen", columns=6, rows=3, margin=True)
    for j, span in enumerate((12.138, 12.402, 12.817, 13.344, 13.815, 14.221)):
        z = GROUND + 9.821 + j * 0.294
        slab(base, 0, 0, span, span, z, z + 0.299)
        slab(trim, 0, 0, span + 0.083, span + 0.083, z + 0.219, z + 0.312)
    slab(base, 0, 0, 14.177, 14.177, BALCONY - 0.437, BALCONY + 0.036)


def gallery(web):
    unit = Assembly("白云阁")
    red = unit.part("廻廊 · 朱漆", TIMBER)
    frame = unit.part("廻廊 · 大木", "qcScreen")
    panel = unit.part("廻廊 · 挂落", "timber")
    base = unit.part("廻廊 · 柱础", "stone")
    # A corner column belongs only to the bay on its right.
    for x in (-6.695, -2.5, 2.5):
        red.cylinder(x, -6.695, BALCONY + 0.126, LOWER + 0.359, 0.204, 8 if web else 16)
        base.cylinder(x, -6.695, BALCONY + 0.009, BALCONY + 0.219, 0.253, 8 if web else 16)
        frame.beam((x, -6.675, LOWER - 1.483), (x, -8.506, LOWER - 0.102 + 1.046 * (x / 8.506)**4), 0.191)
        red.beam((x, -6.723, LOWER - 0.5), (x, -8.41, LOWER - 0.407), 0.224)
    for mid, span in ((-4.601, 4.171), (0, 5.033), (4.601, 4.171)):
        beam_ends(panel, mid, -6.695, LOWER - 0.445, span, 0.706, 0.246)
    for sign in SIGNS:
        red.beam((sign * 6.649, -6.633, LOWER - 0.628),
                 (sign * 8.373, -8.373, LOWER + 0.759), 0.256)
    slab(frame, 0, -6.736, 13.761, 0.353, LOWER - 0.547, LOWER - 0.219)
    slab(red, 0, -6.734, 13.83, 0.316, LOWER - 0.262, LOWER + 0.127)
    slab(red, 0, -7.021, 14.172, 0.204, BALCONY - 0.026, BALCONY + 0.123)
    for height, thickness in ((0.18, 0.126), (0.664, 0.208), (0.994, 0.109)):
        red.box((0, -6.649, BALCONY + height), (13.369, 0.171, thickness))
    for j in range(-7, 8):
        if abs(j) == 3:
            continue
        slab(panel, j * 0.827, -6.65, 0.157, 0.166, BALCONY + 0.129, BALCONY + 1.043)
        if not web:
            for sign in SIGNS:
                slab(panel, j * 0.827 + sign * 0.19, -6.65, 0.074, 0.129,
                     BALCONY + 0.164, BALCONY + 0.575)
    repeat(unit, [placement((0, 0, 0), a) for a in QUARTERS])


def levels(site, web):
    red = site.part("层楼 · 朱墙", TIMBER)
    frame = site.part("层楼 · 额枋", "qcScreen")
    slab(red, 0, 0, 10.019, 10.019, BALCONY - 0.068, UPPER + 0.474)
    for z, w in ((BALCONY + 0.81, 10.198), (LOWER - 0.164, 10.197),
                 (FOURTH + 0.841, 10.322), (UPPER - 0.404, 10.51)):
        slab(frame, 0, 0, w, w, z - 0.107, z + 0.121)
    gallery(web)
    panels = []
    for a in QUARTERS:
        for j in range(-3, 4):
            x = j * 1.222
            panels.append(opening(x * cos(a) + 5.012 * sin(a), x * sin(a) - 5.012 * cos(a),
                                  BALCONY + 2.214, 1.221, 3.33, a))
        for x in (-4.058, -3.226, -1.75, -0.876, 0, 0.876, 1.75, 3.226, 4.058):
            panels.append(opening(x * cos(a) + 5.013 * sin(a), x * sin(a) - 5.013 * cos(a),
                                  FOURTH + 1.772, 0.869, 1.759, a))
    windows(web, panels)
    upper = Assembly("白云阁")
    jamb = upper.part("四层 · 柱枋", "qcScreen")
    for x in (-4.948, -2.5, 2.5):
        jamb.cylinder(x, -5.041, FOURTH + 0.456, UPPER + 0.502, 0.157, 8 if web else 16)
        jamb.beam((x, -4.981, UPPER - 0.901), (x, -6.57, UPPER - 0.179), 0.146)
    slab(jamb, 0, -5.045, 10.393, 0.289, UPPER - 0.426, UPPER + 0.122)
    repeat(upper, [placement((0, 0, 0), a) for a in QUARTERS])
    shoes = site.part("視通萬里 · 托脚", "bronze")
    for s in SIGNS:
        slab(frame, -5.116, s * 1.436, 0.276, 0.199, FOURTH + 0.909, FOURTH + 2.404)
        slab(shoes, -5.257, s * 1.436, 0.405, 0.299, FOURTH + 0.913, FOURTH + 1.094)
    tablet(site, web, "視通萬里", (0, -5.369, FOURTH + 1.742), 3.986, 1.383, side=3)


def cross_roof(web):
    """The four ridge arms meet at the crown; each adjacent pair shares a diagonal valley."""
    unit = Assembly("白云阁")
    lid = unit.part("十字脊 · 屋面", TILE)
    roll = unit.part("十字脊 · 瓦垄", "shadow")
    ridge = unit.part("十字脊 · 正脊", "ink")
    beam = unit.part("山花 · 博风", TIMBER)
    plaster = unit.part("山花 · 粉壁", "enamelWhite")
    bottom = GROUND + 21.762

    def point(u, along):
        z = bottom + (RIDGE - bottom) * (1 - abs(u / HIP)) + 0.145 * abs(along / HIP)**4
        return Vector((u, -along, z))

    count = 5 if web else 18
    for sign in SIGNS:
        for j in range(count):
            a, b = HIP * j / count, HIP * (j + 1) / count
            pts = [point(sign * a, HIP), point(sign * b, HIP)]
            if j + 1 < count:
                pts.append(point(sign * b, b))
            pts.append(point(sign * a, a))
            order = list(range(len(pts)))[::sign]
            lid.solid(pts, [tuple(order)])
            if j:
                moulding(roll, [point(0, b), point(sign * b, b)], 0.121, 0.087)
        moulding(ridge, [point(sign * HIP * i / count, HIP) for i in range(count + 1)], 0.29, 0.204)
        beam.beam((sign * 3.818, -3.927, bottom), (0, -3.927, RIDGE - 0.189), 0.263, 0.398)
        slab(beam, sign * 1.504, -3.916, 0.201, 0.314, bottom - 0.102, bottom + 0.968)
    elevation_prism(plaster, [(-3.897, bottom - 0.109), (3.897, bottom - 0.109),
                              (0, RIDGE - 0.088)], -3.891, -3.692)
    slab(beam, 0, -3.912, 3.764, 0.315, bottom + 0.888, bottom + 1.103)
    slab(beam, 0, -3.906, 0.244, 0.336, bottom + 0.702, RIDGE - 0.236)
    moulding(ridge, [point(0, HIP * j / count) for j in range(count + 1)], 0.543, 0.304)
    repeat(unit, [placement((0, 0, 0), a) for a in QUARTERS])

def rooftop_scrolls(web):
    """High, inward-turning cloud scrolls at the four ends of the crossed ridge."""
    unit = Assembly("白云阁")
    black = unit.part("十字脊 · 大吻", "ink")
    line = unit.part("十字脊 · 如意", "qcSlate")
    outline = [(-1.067, 0.113), (-0.352, -0.123), (0.184, -0.268), (0.155, 0.346),
               (0.036, 0.594), (0.028, 1.254), (-0.067, 1.477), (-0.29, 1.626),
               (-0.577, 1.531), (-0.735, 1.315), (-0.711, 1.137), (-0.524, 1.109),
               (-0.602, 1.253), (-0.514, 1.338), (-0.401, 1.317), (-0.329, 1.099),
               (-0.381, 0.724), (-0.517, 0.473), (-1.089, 0.352)]
    elevation_prism(black, outline, -0.186, 0.186)
    if not web:
        for side in SIGNS:
            for a, b in zip(outline[3:15], outline[4:16]):
                line.beam((a[0], side * 0.185, a[1]), (b[0], side * 0.185, b[1]), 0.055)
            for j in range(3):
                line.beam((-0.028, side * 0.193, 0.501 + 0.158 * j),
                          (-0.271, side * 0.193, 0.339 + 0.156 * j), 0.069)
    repeat(unit, [placement((3.925 * cos(a), 3.925 * sin(a), RIDGE + 0.127), a)
                  for a in QUARTERS])


def roofs(site, web):
    for label, eave, radius, throat, rise, kick, bearing in (
        ("下重檐", LOWER, 8.753, 4.936, 1.785, 1.273, 0.981),
        ("上重檐", UPPER, 7.224, HIP, 1.103, 1.083, 0.756),
    ):
        span, neck = (2 * radius,) * 2, (2 * throat,) * 2
        swept(site, label, web, 0, 0, eave, span, neck, rise, kick,
              tile=TILE, ridge="ink", fascia="qcScreen", soffit="timber", thickness=0.177,
              wall_plate=(site.part(label + " · 承檐", "qcScreen"), bearing, eave + 0.162))
        crest_tips(label, web, 0, 0, eave + kick + 0.084, *span, 0.502)
        if web:
            tile_lines(label, 0, 0, eave, span, neck, rise, kick, color="shadow")
    cross_roof(web)
    rooftop_scrolls(web)
    metal = site.part("宝顶 · 鎏铜", "ink")
    metal.lathe([(0.541, -0.057), (0.546, 0.455), (0.452, 0.658), (0.333, 1.543),
                 (0.441, 1.587), (0.26, 1.702), (0.16, 1.987), (0.336, 2.061),
                 (0.369, 2.238), (0.157, 2.501), (0, 2.638)],
                center=(0, 0, RIDGE), sides=8 if web else 24)
    for j in range(4):
        r, z = 0.556 - j * 0.035, RIDGE + 0.718 + 0.232 * j
        metal.lathe([(r, z), (r * 0.877, z + 0.088), (r * 0.837, z + 0.123)],
                    sides=8 if web else 20)
    if not web:
        for a in QUARTERS:
            metal.cylinder(3.756 * cos(a), 3.756 * sin(a), RIDGE + 0.185, RIDGE + 2.313, 0.014, 6)


def build(web=False):
    site = Assembly("白云阁")
    entrance(site, web)
    skirt_roof(site, web)
    pedestal(site, web)
    levels(site, web)
    roofs(site, web)
    return site.finish()
