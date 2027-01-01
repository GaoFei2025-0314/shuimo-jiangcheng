"""蛇山 · 落梅轩。前廊、门庭与悬挑吊楼。

Keep the documented ~50 × 15.5 m enclosure and 17 m height. The two
reference photographs frame only the entrance and the west gallery.
Match the Tripo study at the entrance, extend the sides to the mapped
footprint and leave the door out of its invented right-hand bay.
"""

from math import cos, pi, sin, tau

from mathutils import Vector

from courtyard import beam_ends, casements, crest_tips, foundation, opening, pane, repeat, tile_lines
from gardens import Assembly, flight, slab
from mesh import Part, placement
from roofwork import moulding, strip, swept, tablet
from tower import upright


AXIS = 2.437
HALF = 4.113
FRONT = -6.274
WEST = AXIS - HALF
EAST = AXIS + HALF
REFERENCE = (29.462, -90, (1.444, -2.012, -0.043))
DIRECTION = (-0.465, -1, 0.337)
SUN = (0.744, 0.847, -1)
EXPOSURE = -0.215
DETAILS = (
    ("porch", "轩楼 · 景门与吊脚", (AXIS, -6.26, 8.462), (-0.166, -1, 0.081), 30.674),
    ("gallery", "轩廊 · 槅扇与挂落", (-9.114, -4.987, 4.818), (-1.173, -1, 0.091), 17.519),
)


def threshold(site, web):
    stone = site.part("轩门 · 踏道", "stone")
    floor = site.part("轩门 · 方砖", "wtTrim")
    slab(stone, AXIS, -6.575, 5.358, 1.134, 0.04, 0.636)
    slab(floor, AXIS, -6.555, 4.814, 1.214, 0.63, 0.684)
    slab(floor, AXIS, -6.03, 4.828, 1.021, 0.628, 0.677)
    flight(stone, AXIS, -8.429, 4.875, 1.294, 0.03, 0.636, 4)
    for i in range(4):
        top = 0.03 + 0.606 * (i + 1) / 4
        slab(site.part("轩门 · 踏沿", "granite"), AXIS, -8.429 + i * 1.294 / 4, 4.93,
             0.066, top - 0.054, top + 0.004)
    for side in (-1, 1):
        x = AXIS + side * 2.596
        upright(stone, 1, [(-8.589, 0.021), (-8.589, 0.188), (-7.142, 0.729),
                            (-6.086, 0.729), (-6.086, 0.021)], -x - 0.178, -x + 0.178)

    # The two stone drums are upright reliefs on thin cheeks, not columns.
    drum = Part("落梅轩 / 抱鼓 · 石刻", "jhGranite")
    slab(drum, 0, -6.676, 0.354, 0.857, 0.669, 1.047)
    upright(drum, 1, [(-7.02, 0.934), (-7.056, 1.267), (-6.874, 1.644),
                      (-6.492, 2.612), (-6.314, 2.725), (-6.231, 2.507),
                      (-6.229, 0.936)], -0.126, 0.126)
    n = 10 if web else 38
    for y, z, r in ((-6.727, 1.654, 0.505), (-6.473, 2.294, 0.203), (-6.403, 2.532, 0.14)):
        outline = [(y + r * cos(i * tau / n), z + r * sin(i * tau / n)) for i in range(n)]
        thickness = 0.137 + r * 0.032
        upright(drum, 1, outline, -thickness, thickness)
    for side in (-1, 1):
        def ring(r, h):
            return [(side * h, -6.727 + r * cos(i * tau / n), 1.654 + r * sin(i * tau / n))
                    for i in range(n + 1)]
        strip(drum, [ring(r, h) for r, h in ((0.469, 0.147), (0.441, 0.178),
                                              (0.409, 0.177), (0.395, 0.151))], side < 0)
        if not web:
            for scale in (0.093, 0.246):
                strip(drum, [[(x, y + scale * sin(6 * j * tau / n) * cos(j * tau / n) * 0.448,
                                z + scale * sin(6 * j * tau / n) * sin(j * tau / n) * 0.448)
                               for j, (x, y, z) in enumerate(ring(scale + delta, h))]
                              for delta, h in ((0.015, 0.151), (0, 0.181), (-0.015, 0.151))], side < 0)
    drum.instance([placement((AXIS + side * 2.533, 0, 0)) for side in (-1, 1)])


def portal(site, web):
    """Raked corner returns around the recess. Each leaf has two openwork lights."""
    stone = site.part("景门 · 深色石套", "plaqueInk")
    lip = site.part("景门 · 线脚", "qcSlate")
    lacquer = site.part("景门 · 门框", "chuLacquer")
    shade = site.part("景门 · 门洞", "plaqueInk")
    n = 4 if web else 14
    for sign in (-1, 1):
        def curve(r, end, height, ea, eb):
            return [(AXIS + sign * (end + r * cos(ea + (eb - ea) * i / n)),
                     height + r * sin(ea + (eb - ea) * i / n)) for i in range(n + 1)]

        def corner(inset):
            return [
                (AXIS, 5.539 - inset),
                *curve(0.188 + inset, 1.657, 5.426, 2.517, 5.973),
                (AXIS + sign * (1.846 - inset), 0.632),
            ]

        def throat(inset):
            return [(AXIS, 5.204 + inset), *curve(0.334 - inset, 1.513, 5.209, pi, 1.5 * pi),
                    (AXIS + sign * (1.513 + inset), 0.628)]

        upright(stone, 0, corner(0) + throat(0)[::-1], FRONT - 0.196, FRONT + 0.011)
        for edge in (corner, throat):
            strip(lip, [[(x, FRONT - d, z) for x, z in edge(t)]
                        for t, d in ((0.006, 0.193), (0.029, 0.234), (0.053, 0.194))],
                  reverse=(edge is corner) == (sign > 0))
        strip(lacquer, [[(x, FRONT - d, z) for x, z in throat(t)]
                        for t, d in ((0.005, 0.163), (-0.084, 0.152), (-0.084, 0.034))],
              reverse=sign > 0)

    slab(shade, AXIS, FRONT + 0.033, 3.147, 0.221, 4.398, 5.218)
    slab(shade, AXIS, FRONT + 1.412, 3.149, 0.083, 0.672, 4.415)
    slab(shade, AXIS, FRONT + 0.634, 3.143, 1.541, 4.375, 4.446)
    slab(shade, AXIS, FRONT + 0.678, 3.133, 1.457, 0.676, 0.692)
    for sign in (-1, 1):
        slab(shade, AXIS + sign * 1.44, FRONT + 0.646, 0.262, 1.556, 0.667, 4.418)
        slab(site.part("景门 · 内壁", "qcScreen"), AXIS + sign * 0.766, FRONT + 0.572,
             0.135, 1.27, 0.685, 4.411)
    slab(lacquer, AXIS, FRONT - 0.132, 3.039, 0.089, 4.399, 4.527)
    slab(lacquer, AXIS, FRONT - 0.125, 2.959, 0.127, 0.672, 0.877)
    for dx in (-0.708, 0, 0.708):
        slab(lacquer, AXIS + dx, FRONT - 0.116, 0.092, 0.099, 4.507, 5.173)
    for dx in (-1.066, 1.066):
        x = AXIS + dx
        slab(lacquer, x, FRONT - 0.131, 0.742, 0.106, 0.77, 4.411)
        for z in (2.893, 3.843):
            slab(shade, x, FRONT - 0.17, 0.575, 0.057, z - 0.421, z + 0.421)
            for u in (-1, 1):
                slab(lacquer, x + u * 0.171, FRONT - 0.195, 0.038, 0.083, z - 0.424, z + 0.424)
                slab(lacquer, x, FRONT - 0.195, 0.574, 0.083, z + u * 0.293 - 0.02, z + u * 0.293 + 0.02)
                if web:
                    continue
                for axis, count in ((0, 5), (1, 7)):
                    span = 0.571 if not axis else 0.849
                    points = []
                    for i in range(count + 1):
                        a = (i / count - 0.5) * span
                        b = u * ((0.403 if not axis else 0.274) - 0.102 * (i % 2))
                        h, v = (b, a) if axis else (a, b)
                        points.append((x + h, FRONT - 0.211, z + v))
                    for start, end in zip(points, points[1:]):
                        lacquer.beam(start, end, 0.027)
        for z, height in ((1.061, 0.159), (1.597, 0.616), (2.167, 0.178)):
            slab(site.part("景门 · 裙板", "vermilion"), x, FRONT - 0.182, 0.513, 0.061,
                 z - height / 2, z + height / 2)
    tablet(site, web, "落梅軒", (AXIS, FRONT - 0.157, 7.491), 3.255, 1.592, trim="ink")
    for sign in (-1, 1):
        slab(site.part("落梅軒 · 承托", "bronze"), AXIS + sign * 1.051, FRONT - 0.121,
             0.273, 0.285, 6.555, 6.788)


def balcony(site, web):
    court = site.part("吊楼 · 梁板", "enamelWhite")
    cedar = site.part("吊楼 · 朱柱", "chuLacquer")
    spandrel = site.part("吊楼 · 挂落", "qcScreen")
    rail = site.part("吊楼 · 棂栏", "qcWood")
    slab(court, AXIS, -6.793, 5.341, 1.317, 9.776, 10.081)
    slab(cedar, AXIS, -7.45, 5.556, 0.175, 9.714, 10.113)
    for z in (10.162, 10.843):
        rail.box((AXIS, -7.494, z), (5.38, 0.148, 0.112))
        if not web:
            rail.box((AXIS, -7.497, z - 0.051), (5.412, 0.184, 0.045))
    fret = Part("落梅轩 / 吊楼 · 方胜棂", "qcWood")
    for u in (-0.225, 0, 0.225):
        fret.box((u, 0, 0), (0.045, 0.086, 0.688))
    for sign in (-1, 1):
        fret.box((sign * 0.104, 0, sign * 0.132), (0.211, 0.077, 0.047))
        fret.box((sign * 0.114, 0, -sign * 0.094), (0.203, 0.077, 0.046))
        fret.box((sign * 0.114, 0, sign * 0.214), (0.044, 0.076, 0.177))
    fret.instance([placement((AXIS + i * 0.459, -7.493, 10.501)) for i in range(-5, 6)] +
                  [placement((AXIS + s * 2.633, v, 10.501), pi / 2)
                   for s in (-1, 1) for v in (-7.195, -6.737, -6.279)])

    for sign in (-1, 1):
        x = AXIS + sign * 2.633
        for z in (10.162, 10.843):
            rail.box((x, -6.836, z), (0.145, 1.248, 0.105))
        cedar.box((x, -6.676, 9.867), (0.186, 1.839, 0.546))
        cedar.box((x, -6.772, 13.341), (0.245, 1.81, 0.284))
        cedar.lathe([(0.043, 9.128), (0.158, 9.209), (0.208, 9.346), (0.167, 9.479),
                     (0.224, 9.514), (0.221, 9.57), (0.193, 9.599), (0.177, 13.429)],
                    (x, -7.443, 0), 9 if web else 20)
        if not web:
            for z in (9.418, 9.562, 9.622):
                spandrel.cylinder(x, -7.443, z, z + 0.039, 0.223, sides=24)
    slab(cedar, AXIS, -7.429, 5.623, 0.286, 13.231, 13.423)
    beam_ends(spandrel, AXIS, -7.421, 13.26, 5.198, 0.631, 0.179)
    slab(site.part("吊楼 · 槅扇", "qcScreen"), AXIS, FRONT - 0.073, 4.651, 0.153, 10.07, 12.738)
    casements("落梅轩 / 吊楼", web, [opening(AXIS + (i - 2.5) * 0.741, FRONT - 0.15,
                                      11.633, 0.632, 1.834) for i in range(6)],
              frame="timber", glass="plaqueInk", margin=True, sill=None)
    slab(court, AXIS, -6.766, 5.165, 1.396, 13.135, 13.374)
    for j in range(-8, 9):
        spandrel.box((AXIS + 0.296 * j, -6.782, 13.105), (0.063, 1.43, 0.076))
    if not web:
        for j in range(-7, 8):
            x = AXIS + 0.312 * j
            for sign in (-1, 1):
                spandrel.beam((x, -7.499, 12.888), (x + sign * 0.15, -7.499, 13.124), 0.061)


def upper_roof(site, web):
    frame = site.part("门庭 · 额枋", "qcScreen")
    for label, y, eave, span, inner, rise, kick, plate in (
            ("门庭", 0, 14.415, (11.739, 14.641), (0.492, 2.763), 2.453, 1.074, 0.19),
            ("吊楼", -6.293, 13.433, (7.632, 3.83), (3.733, 0.242), 0.922, 0.801, 0.23)):
        swept(site, label, web, AXIS, y, eave, span, inner, rise, kick,
              tile="qcSlate", ridge="ink", fascia="qcScreen", soffit="qcWood",
              thickness=0.189, pitch=0.214, wall_plate=(frame, plate, eave - 0.115))
        width, depth = inner
        top = eave + rise
        run = Vector((width, 0, 0) if width > depth else (0, depth, 0))
        line = [Vector((AXIS, y, top)) + run * u for u in (-0.519, 0.519)]
        moulding(site.part(label + " · 脊背", "qcSlate"), line,
                 min(width, depth) * 1.227, 0.182)
        crest_tips("落梅轩 / " + label, web, AXIS, y, eave + kick + 0.229,
                   *span, 0.869, tile="ink", trim="qcSlate")
        if web:
            tile_lines("落梅轩 / " + label, AXIS, y, eave, span, inner, rise, kick,
                       color="shadow", spacing=0.37)


def gallery_roof(site, web):
    """The two eave lines turn through a soft roll at the crown, ending at the gatehouse."""
    tile = site.part("轩廊 · 卷棚瓦", "qcSlate")
    timber = site.part("轩廊 · 红椽", "qcScreen")
    cap = site.part("轩廊 · 封檐", "ink")
    shell = site.part("轩廊 · 山花", "enamelWhite")
    steps = (0, 0.387, 0.708, 0.923, 1) if web else tuple(i / 16 for i in range(17))

    def point(x, v):
        t = 1 - abs(v)
        z = 9.432 + 2.809 * (0.483 * t + 0.517 * t**2) - 0.194 * t**18
        z += (x / 25)**14 * (0.208 + 0.442 * abs(v)**5)
        return Vector((x, 7.461 * v, z))

    for side in (-1, 1):
        for lo, hi in ((-25, WEST + 0.047), (EAST - 0.047, 25)):
            # Both levels share the same interpolation at the steepest outer turn.
            count = round((hi - lo) / (0.463 if web else 0.181))
            cols = [lo, hi] + [s * d for s in (-1, 1) for d in (17, 21, 23, 24.34)
                              if lo < s * d < hi]
            if not web:
                cols.extend(lo + (hi - lo) * i / 39 for i in range(1, 39))
            cols.sort()
            rows = [[point(x, side * (1 - t)) for x in cols] for t in steps]
            lower = [[p - Vector((0, 0, 0.166)) for p in row] for row in rows]
            strip(tile, rows, reverse=side > 0)
            strip(timber, lower, reverse=side < 0)
            strip(cap, [lower[0], rows[0]], reverse=side > 0)
            for index in (0, -1):
                edge = [row[index] for row in rows]
                strip(cap, [edge, [row[index] for row in lower]], reverse=(index == 0) == (side < 0))
                moulding(cap, edge, 0.18, 0.201)
            for j in range(1, count):
                x = lo + (hi - lo) * j / count
                k = next(i for i, u in enumerate(cols[1:]) if x <= u)
                mix = (x - cols[k]) / (cols[k + 1] - cols[k])
                line = [row[k].lerp(row[k + 1], mix) for row in rows]
                if web:
                    strip(site.part("轩廊 · 瓦垄", "shadow"),
                          [[p + Vector((dx, 0, dz)) for dx, dz in ((-0.066, -0.022), (0, 0.071),
                                                                   (0.066, -0.022))]
                           for p in line], reverse=side > 0)
                else:
                    moulding(tile, line, 0.103, 0.055)
                    timber.beam(line[0] - Vector((0, 0, 0.199)),
                                line[4] - Vector((0, 0, 0.212)), 0.102)
        outline = [point(24.615, t - 1) for t in steps]
        outline.extend(point(24.615, 1 - t) for t in steps[-2::-1])
        upright(shell, 1, [(-7.448, 9.21), *((p.y, p.z - 0.116) for p in outline), (7.448, 9.21)],
                side * 24.615 - 0.128, side * 24.615 + 0.128)
    crest_tips("落梅轩 / 轩廊", web, 0, 0, 10.261, 50, 14.922, 0.676, tile="ink", trim="qcSlate")


def gallery(site, web):
    """Set the two lines of carved windows back from the standing red pillars."""
    side_wall = site.part("轩廊 · 侧墙", "enamelWhite")
    posts = site.part("轩廊 · 朱柱", "chuLacquer")
    bar = site.part("轩廊 · 雕花", "qcScreen")
    base = site.part("轩廊 · 柱础", "stone")
    side = -24.414
    width = WEST - side
    x = (WEST + side) / 2
    pitch = width / 6
    slab(side_wall, x, -5.118, width + 0.119, 2.084, 4.88, 5.526)
    slab(posts, x, -5.928, width, 0.53, 5.506, 5.611)
    slab(posts, x, -5.641, width, 0.275, 4.526, 4.991)
    slab(posts, x, -5.673, width, 0.316, 8.681, 9.474)
    slab(side_wall, x, -4.956, width, 1.689, 9.132, 9.698)
    slab(base, x, -5.288, width, 1.979, 0.04, 0.524)
    slab(site.part("轩廊 · 前坪", "wtTrim"), x, -5.411, width, 1.804, 0.503, 0.572)
    flight(base, x, -7.352, width, 1.072, 0.043, 0.505, 3)
    for i in range(4):
        xx = side + 2 * i * pitch
        upright(base, 1, [(-7.418, 0.023), (-7.418, 0.135), (-6.282, 0.586),
                          (-6.011, 0.586), (-6.011, 0.023)], -xx - 0.118, -xx + 0.118)

    # A shallow tiled awning above the street-level screens.
    upright(bar, 1, [(-6.611, 4.707), (-6.612, 4.867), (-5.292, 5.292), (-5.292, 5.024)],
            -WEST, -side)
    roll = Part("落梅轩 / 轩廊 · 腰檐", "qcSlate")
    moulding(roll, [Vector((0, -6.677, 4.896)), Vector((0, -6.092, 5.094))], 0.128, 0.068)
    if not web:
        roll.beam((0, -6.611, 4.716), (0, -5.59, 4.887), 0.113)
    count = round(width / (0.376 if web else 0.163))
    roll.instance([placement((side + width * (i + 0.5) / count, 0, 0)) for i in range(count)])

    window = Assembly("落梅轩")
    rails = window.part("槅扇 · 木作", "qcWood")
    light = window.part("槅扇 · 穿花棂", "chuLacquer")
    glass = window.part("槅扇 · 暗面", "tvScreen")
    pane(glass, web, 0, 0, 0.981, 1, 0.116, 0.089)
    for edge in (-1, 1):
        pane(rails, web, edge * 0.447, 0, 0.103, 1.014, 0.185, 0.132)
        pane(rails, web, 0, edge * 0.461, 1, 0.068, 0.182, 0.123)
        pane(light, web, edge * 0.305, 0, 0.058, 0.85, 0.144, 0.058)
        pane(light, web, 0, edge * 0.352, 0.883, 0.021, 0.153, 0.059)
        if not web:
            for k in range(7):
                light.beam((edge * (0.307 + 0.084 * (k % 2)), -0.135, k * 0.101 - 0.353),
                           (edge * (0.391 - 0.084 * (k % 2)), -0.135, k * 0.101 - 0.252), 0.024)
            for k in range(5):
                light.beam((k * 0.152 - 0.379, -0.135, edge * (0.35 + 0.085 * (k % 2))),
                           (k * 0.152 - 0.227, -0.135, edge * (0.435 - 0.085 * (k % 2))), 0.022)
    poses = []
    for i in range(6):
        a = side + pitch * i
        c = a + pitch / 2
        for z in (4.599, 8.842):
            beam_ends(bar, c, -5.641, z, pitch, 0.649, 0.142)
            if not web:
                for j in range(8):
                    u = a + (j + 0.5) * pitch / 8
                    bar.beam((u, -5.707, z - 0.374), (u + 0.164, -5.707, z - 0.118), 0.046)
                    bar.beam((u, -5.707, z - 0.374), (u - 0.164, -5.707, z - 0.118), 0.046)
        if i:
            posts.cylinder(a, -5.641, 0.762, 4.657, 0.181, sides=8 if web else 18)
            base.lathe([(0.237, 0.559), (0.24, 0.706), (0.187, 0.884)],
                       (a, -5.641, 0), 8 if web else 16)
            posts.cylinder(a, -5.641, 5.574, 8.91, 0.186, sides=8 if web else 18)
        else:
            slab(side_wall, a, -5.071, 0.377, 2.12, 0.253, 9.312)
        slab(posts, c, -4.533, pitch, 0.187, 0.566, 4.87)
        slab(posts, c, -4.54, pitch, 0.197, 5.532, 9.38)
        panel = (pitch - 0.192) / 5
        for j in range(5):
            u = c + (j - 2) * panel
            poses.extend((opening(u, -4.582, 3.036, panel, 2.401),
                          opening(u, -4.597, 6.915, panel, 2.374)))
            if not web:
                for z, h in ((0.909, 0.507), (1.436, 0.314), (4.44, 0.317)):
                    slab(posts, u, -4.644, panel - 0.059, 0.129, z - h / 2, z + h / 2)
    repeat(window, poses)


def walls(site, web):
    plaster = site.part("粉墙 · 轩楼", "enamelWhite")
    stone = site.part("基座 · 台明", "stone")
    screen = site.part("粉墙 · 桁枋", "qcScreen")
    slab(stone, 0, 0, 49.475, 11.895, 0.009, 0.598)
    slab(stone, AXIS, -0.214, HALF * 2 + 0.09, 12.269, 0.01, 0.657)
    upright(plaster, 0, [(WEST, 0.595), (AXIS - 1.435, 0.595), (AXIS - 1.435, 4.38),
                         (AXIS + 1.435, 4.38), (AXIS + 1.435, 0.595), (EAST, 0.595),
                         (EAST, 14.371), (WEST, 14.371)], FRONT, 5.88)
    slab(plaster, AXIS, 0.659, 2.917, 10.43, 0.595, 4.388)
    slab(plaster, (WEST - 24.617) / 2, 0.719, WEST + 24.617, 10.382, 0.533, 9.434)
    x = (EAST + 24.617) / 2
    width = 24.617 - EAST
    slab(plaster, x, 0.057, width, 11.7, 0.529, 9.45)
    for left, right in ((-24.61, WEST + 0.05), (EAST - 0.05, 24.61)):
        slab(screen, (left + right) / 2, 0.452, right - left, 10.951, 9.294, 9.819)
    slab(screen, x, -5.984, width, 0.462, 9.127, 9.682)
    slab(screen, AXIS, -0.054, 8.687, 12.671, 14.106, 14.531)

    windows = []
    for i in range(4):
        u = EAST + (i + 0.5) * width / 4
        slab(screen, u, -5.814, 2.797, 0.111, 7.716, 9.041)
        slab(site.part("东廊 · 窗台", "qcWood"), u, -5.891, 2.936, 0.208, 7.683, 7.782)
        windows.extend(opening(u + j * 0.84, -5.833, 8.312, 0.742, 0.981) for j in (-1, 0, 1))
        if i >= 2:
            windows.extend(opening(u + j * 0.706, -5.765, 2.723, 0.649, 2.233) for j in (-1, 0, 1))
        for sign in (-1, 1):
            p = u + sign * 1.894
            screen.beam((p, -5.74, 8.161), (p, -6.255, 9.292), 0.164)
    for lo, hi, bays in ((-24.46, WEST, 6), (WEST, EAST, 2), (EAST, 24.46, 4)):
        for i in range(bays):
            u = lo + (hi - lo) * (i + 0.5) / bays
            for z in (2.881, 7.264):
                windows.append(opening(u, 5.872, z, 2.342, 2.112, pi))
    for sign in (-1, 1):
        for j in (-1, 0, 1):
            windows.append(opening(sign * 24.614, j * 2.628 + 0.379, 7.592, 1.342,
                                   1.673, sign * pi / 2))
    windows.extend(opening(AXIS + dx, 5.849, 11.993, 1.328, 2.193, pi)
                   for dx in (-2.233, 0, 2.233))
    casements("落梅轩", web, windows, frame="qcWood", glass="tvScreen",
              columns=4, rows=3, margin=not web, sill="timber")


def build(web=False):
    site = Assembly("落梅轩")
    foundation("落梅轩", 50.132, 14.991, y=-1.229)
    walls(site, web)
    gallery(site, web)
    gallery_roof(site, web)
    threshold(site, web)
    portal(site, web)
    balcony(site, web)
    upper_roof(site, web)
    return site.finish()
