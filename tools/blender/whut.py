"""武汉理工大学南湖校区图书馆 · 南面主入口

Read the plans, sections and both long elevations published by SCUT's
architects together with the photographs by Shao Feng. The rows follow
the as-drawn clear bays, while individual blade projections, screen cuts
and landscaping are approximations. OSM 240451933 anchors the centre.
Local -Y is the southern entrance. Dimensions are in metres.
"""
from math import pi

from gardens import Assembly, flight, rails, slab
from hankou_facades import Front, Repeat, panel, seams, terrain
from mesh import placement
from tower import raised_inscription

# The scan includes trees and paving in front. Use its upper walls and
# the broad south approach for registration, not its triangulated base.
REFERENCE = (121.13, 180, (-4.122, -11.69, -2.76))
DIRECTION = (-.581, -1, .262)
SUN = (.676, .894, -1)
DETAILS = (
    ("portico", "南台阶 · 楚式挑檐梁头", (0, -38.17, 14.12), (-.188, -1, .094), 39.8),
    ("fins", "南立面 · 高低错接的白色遮阳板", (4.93, -33.28, 41.57), (.48, -1, -.216), 51.14),
    ("seal", "西立面 · 篆字遮阳屏", (-41.282, -1.74, 37.855), (-1, -.267, .055), 43.74),
)
SIGNS = (-1, 1)
PITCH = 1.5
LEVEL = 4.8
BASE = 11.4
TOP = BASE + 10 * LEVEL
# Ten courses from the lowest to the parapet. Coordinates run from
# the observer's left. Flat segments of the screen step back in plan.
# Each record holds (depth knots, clear bays, omitted sill intervals).
SOUTH = (
    ((), (), ()),
    (((5, 0), (7, 3.64), (13, 3.64), (19, .12), (37, .12), (43, 3.64), (49, 3.64), (51, 0)),
     ((7, 13), (43, 49)), ((0, 4), (52, 56))),
    (((13, 0), (19, 1.84), (37, 1.84), (43, 0)), (), ()),
    (((0, 3.84), (10, 3.84), (19, 0), (31, 0), (37, 3.87), (46, 3.87), (52, 0)),
     ((0, 10), (37, 46)), ((52, 56),)),
    (((7, 0), (13, 2.54), (19, 3.84), (31, 3.84), (40, 0)), ((19, 31),), ()),
    (((0, 0), (5, 3.68), (13, 3.68), (19, 0), (37, 0), (46, 3.69), (56, 3.69)), ((46, 56),), ()),
    (((25, 0), (34, 3.91), (43, 3.91), (55, 0)), ((34, 43),), ((19, 25),)),
    (((7, 0), (16, 3.69), (25, 3.69), (37, 0)), ((16, 25),), ((0, 7),)),
    (((0, 3.86), (7, 3.86), (13, 0), (19, 0), (25, 3.57), (40, 3.57), (49, 0)),
     ((0, 7), (31, 40)), ((49, 56),)),
    ((), (), ((13, 19),)),
)
NORTH = (
    ((), (), ()),
    ((), (), ((7, 13), (43, 49))),
    (((7, 0), (13, 3.64), (25, 3.64), (37, 0)), ((13, 25),), ((49, 56),)),
    (((28, 0), (40, 3.87), (49, 3.87), (55, 0)), ((40, 49),), ((37, 40),)),
    (((4, 0), (7, 3.68), (16, 3.68), (25, 0)), ((7, 16),), ()),
    (((31, 0), (46, 3.84), (56, 3.84)), ((46, 56),), ((0, 4), (25, 31))),
    (((0, 3.68), (13, 3.68), (25, 0)), ((0, 13),), ()),
    (((37, 0), (43, 3.79), (56, 3.79)), ((43, 56),), ()),
    (((19, 0), (34, 3.77), (43, 3.77), (51, 0)), ((34, 43),), ()),
    ((), (), ((7, 19),)),
)
# Side returns meet the open corners. A continuous panel of coloured
# metal occupies the middle eighteen modules above the second strip.
WEST = (
    ((), (), ()),
    (((4, 0), (8, 3.6), (13, 3.6), (15, .18)), ((8, 13),), ((44, 48),)),
    ((), (), ()),
    (((6, 0), (9, 3.5), (15, 3.5), (37, 3.7), (48, 3.7)), ((9, 15), (40, 48)), ((0, 5),)),
    ((), (), ((33, 42),)),
    (((0, 3.62), (10, 3.62), (15, 0)), ((0, 10),), ()),
    ((), (), ((40, 48),)),
    (((0, 3.9), (5, 3.9), (13, 0), (37, 0), (42, 3.65), (45, 3.65), (48, 0)),
     ((0, 5), (42, 46)), ()),
    (((38, 0), (43, 3.79), (48, 3.79)), ((43, 48),), ((34, 36),)),
    ((), (), ((34, 41),)),
)
EAST = (
    WEST[0], ((), (), ((0, 4),)), WEST[2], ((), (), ((43, 48),)), WEST[4],
    WEST[5], (((35, 0), (40, 3.85), (48, 3.85)), ((40, 48),), ()),
    (((3, 0), (7, 3.69), (11, 3.69), (15, 0)), ((7, 11),), ()),
    ((), (), ((39, 45),)), WEST[9],
)


def front_band(frame, part, a, b, knots, low, high):
    """Fold a single spandrel in plan, right through to the glazed wall."""
    xa = PITCH * a - .302
    xb = PITCH * b + .302
    edges = [(xa, setback(knots, a))]
    edges.extend((PITCH * u, d) for u, d in knots if a < u < b)
    # Mitre the copings at the corners instead of doubling the top faces.
    left_rake = 4.609 - setback(knots, a) if not a else 0
    right_rake = 4.609 - setback(knots, b) if b * PITCH == frame.width else 0
    edges.extend(((xb, setback(knots, b)), (xb - right_rake, 4.61), (xa + left_rake, 4.61)))
    part.prism([frame.point(x, 0, -d)[:2] for x, d in edges], low, high)


def setback(knots, u):
    if not knots:
        return 0
    if u <= knots[0][0]:
        return knots[0][1]
    for (a, v), (b, w) in zip(knots, knots[1:]):
        if u <= b:
            return v + (u - a) / (b - a) * (w - v)
    return knots[-1][1]


def cornice_line(below, above, count):
    """The rail projects over both adjoining rows of fins."""
    raw = sorted({0, count, *(u for u, d in below + above)})
    line = []
    for u in raw:
        d = min(setback(below, u), setback(above, u))
        if len(line) >= 2 and line[-2][1] == line[-1][1] == d:
            line.pop()
        line.append((u, d))
    return line


def shades(site, web):
    blade = Repeat("遮阳 · 竖向翼板")
    fin = blade.part("白色铝板", "tvWhite")
    if web:
        # Top and bottom are seated in the spandrels.
        fin.solid([(x, y, z) for z in (0, 1) for x, y in ((-.304, 0), (.304, 0), (.304, 1), (-.304, 1))],
                  [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)])
    else:
        slab(fin, 0, .5, .608, 1, 0, 1)
    facades = (
        ("南", Front((-42, -36.2), (42, -36.2)), SOUTH),
        ("北", Front((42, 36.2), (-42, 36.2)), NORTH),
        ("西", Front((-42.3, 36), (-42.3, -36)), WEST),
        ("东", Front((42.3, -36), (42.3, 36)), EAST),
    )
    for side, frame, rows in facades:
        sill = site.part(f"{side}面 · 折线窗槛", "tvWhite")
        count = round(frame.width / PITCH)
        # The tall windows straddle two floors. Carry one blade line
        # through both storeys where the horizontal rail is interrupted.
        previous = {}
        for j, (knots, clear, joins) in enumerate(rows):
            void = ()
            if side == "南" and j < 3:
                void = ((19, 37),)
            elif side == "北" and j < 2:
                void = ((13, 43),)
            elif count == 48 and j >= 2:
                void = ((15, 33),)
            z = BASE + j * LEVEL
            bottom = z if j == 0 else z - .702
            top = z + .854
            profile = cornice_line(rows[j-1][0], knots, count)
            left = 0
            for a, b in sorted(joins + void) + [(count, count)]:
                if a > left:
                    front_band(frame, sill, left, a, profile, bottom, top)
                left = b
            for u in range(count + 1):
                if any(a < u < b for a, b in void + clear):
                    continue
                if u in (0, count) and any(u in span for span in clear):
                    continue
                continuous = any(a <= u <= b for a, b in joins)
                below = bottom - .017 if continuous else top - .017
                depth = previous.get(u, 0) if continuous else setback(knots, u)
                previous[u] = depth
                height = z + LEVEL - (.918 if j == 9 else .688) - below
                blade.poses.append(frame.place(PITCH * u, below, -depth, (1, .706, height)))
        ranges = ((0, 15), (33, 48)) if count == 48 else ((0, count),)
        for a, b in ranges:
            front_band(frame, sill, a, b, (), TOP - .936, TOP)
    blade.link()


def reading_rooms(site, web):
    glass = site.part("阅览室 · 玻璃墙", "jhWindow")
    cap = site.part("阅览室 · 屋面", "granite")
    steel = site.part("阅览室 · 单元窗边框", "tvScreen")
    # Uppers frame the 45 x 27 m light well shown in the sixth floor plan.
    slab(glass, 0, 0, 76.11, 64.05, 5.966, 30.563)
    for sign in SIGNS:
        slab(glass, 0, sign * 22.76, 76.11, 18.53, 30.54, 54.493)
        slab(glass, sign * 30.269, 0, 15.572, 26.99, 30.55, 54.493)
        slab(cap, 0, sign * 22.749, 76.19, 18.61, 54.48, 54.643)
        slab(cap, sign * 30.28, 0, 15.651, 26.888, 54.472, 54.648)
    corners = ((-38.055, -32.025), (38.055, -32.025), (38.055, 32.025), (-38.055, 32.025))
    for i, a in enumerate(corners):
        b = corners[(i + 1) % 4]
        front = Front(a, b)
        for x in range(-4, 5):
            u = front.width / 2 + 9 * x
            if 0 < u < front.width and (abs(x) >= 2 or i % 2):
                front.box(cap, u, 8.719, .954, 1.042, 5.525, .49)
        if not web:
            seams(steel, ((*a, 6.011), (*b, 6.011), (*b, 54.497), (*a, 54.497)),
                  52 if i % 2 == 0 else 44, 0, width=.078, offset=.027)
            for j in range(9):
                for d in (.531, 2.07, 4.12):
                    front.box(steel, front.width / 2, BASE + LEVEL * j + d,
                              front.width, .076, .079, .021)
            for z in (7.978, 9.632, 11.191):
                front.box(steel, front.width / 2, z, front.width, .073, .071, .023)
    for sign in SIGNS:
        # Recessed glazed entrances between the two main supports.
        slab(steel, 0, sign * 32.159, 11.862, .367, 5.971, 9.66)
        for x in (-4.39, -1.47, 1.47, 4.39):
            slab(glass, x, sign * 32.32, 2.719, .203, 6.036, 9.469)
            if not web:
                slab(cap, x, sign * 32.43, .096, .106, 6.071, 9.502)
                for k in SIGNS:
                    slab(cap, x + k * .187, sign * 32.462, .055, .116, 6.718, 7.568)
        slab(cap, 0, sign * 32.51, 12.125, 1.054, 9.54, 9.862)


def roof_garden(site, web):
    rail = site.part("屋顶 · 栏杆", "bridgeSteel")
    light = site.part("中庭 · 采光顶", "tvSteel")
    bars = site.part("中庭 · 格栅", "tvWhite")
    end = site.part("中庭 · 楼梯间", "brownAshlar")
    turf = site.part("屋顶 · 绿化平台", "pineNeedles")
    slab(light, 0, 0, 45.152, 27.165, 30.555, 30.728)
    seams(rail, ((-22.495, -13.5, 30.728), (22.495, -13.5, 30.728),
                 (22.495, 13.5, 30.728), (-22.495, 13.5, 30.728)),
          15 if web else 30, 9 if web else 18, web, .134, .046)
    for sign in SIGNS:
        for other in SIGNS:
            slab(end, sign * 27.0, other * 18.0, 9.02, 9.03, 30.51, 59.324)
            slab(bars, sign * 27.0, other * 18.0, 9.297, 9.31, 59.284, 59.399)
        slab(turf, 0, sign * 18.27, 44.921, 6.18, 54.595, 54.826)
        slab(turf, sign * 33.774, 0, 6.143, 26.901, 54.628, 54.828)
        slab(bars, 0, sign * 13.551, 45.254, .541, 54.525, 55.149)
        slab(bars, sign * 22.438, 0, .377, 27.029, 53.954, 54.684)
        if not web:
            rails(rail, [(-22.504, sign * 13.501, 55.127), (22.504, sign * 13.501, 55.127)],
                  pitch=.661, width=.08)
            for j in range(5):
                z = 30.638 + j * LEVEL
                slab(bars, 0, sign * 13.394, 45.006, .681, z - .225, z + .651)
                slab(bars, sign * 22.424, 0, .596, 26.762, z - .211, z + .699)
            for j in range(-14, 15):
                slab(bars, j * PITCH, sign * 13.28, .53, .63, 30.714, 54.598)
            for j in range(-8, 9):
                slab(bars, sign * 22.44, j * PITCH, .598, .197, 30.643, 54.582)
            # Pergola slats bridging the outer crown above the roof walk.
            for j in range(-27, 28):
                slab(bars, j * PITCH, sign * 32.829, .322, 6.287, 58.872, 59.24)
            for j in (*range(-23, -8), *range(9, 24)):
                slab(bars, sign * 38.178, j * PITCH, 7.908, .285, 58.852, 59.212)
            slab(bars, 0, sign * 29.722, 84.131, .425, 58.773, 59.329)


# The architects derive the copper perforation from seal-script strokes
# over a lattice. Keep the four curved-key shapes legible at phone scale.
SEAL = (
    ((.13, .92), (.13, .58), (.62, .58), (.62, .13), (.18, .13)),
    ((.39, .92), (.39, .8), (.85, .8), (.85, .12)),
    ((.16, .365), (.38, .365)),
    ((1.11, .81), (1.89, .81)),
    ((1.17, .62), (1.17, .12), (1.84, .12), (1.84, .62), (1.17, .62)),
    ((1.32, .93), (1.32, .71)),
    ((1.68, .93), (1.68, .71)),
    ((1.38, .36), (1.66, .36)),
    ((.14, 1.15), (.85, 1.15), (.85, 1.46), (.15, 1.46), (.15, 1.81), (.85, 1.81)),
    ((.5, 1.06), (.5, 1.61)),
    ((.33, 1.64), (.69, 1.64)),
    ((1.12, 1.12), (1.12, 1.41), (1.42, 1.41), (1.42, 1.9)),
    ((1.88, 1.12), (1.88, 1.41), (1.62, 1.41), (1.62, 1.9)),
    ((1.5, 1.09), (1.5, 1.32)),
)


def strokes(scale):
    for path in SEAL:
        for (a, b), (c, d) in zip(path, path[1:]):
            yield ((min(a, c) - 1.031) * scale, (max(a, c) - .969) * scale,
                   (.969 - max(b, d)) * scale, (1.031 - min(b, d)) * scale)


def seal_strokes(part, scale, depth, web):
    for x0, x1, z0, z1 in strokes(scale):
        panel(part, (x0+x1) / 2, (z0+z1) / 2, x1-x0, z1-z0, depth, depth * .72, web)


def copper_cutwork(part):
    """Sweep the rectilinear slots into real openings in a metal panel."""
    cuts = list(strokes(4.047))
    levels = sorted({-4.892, 4.892, *(z for _, _, a, b in cuts for z in (a, b))})
    strips = {}
    for low, high in zip(levels, levels[1:]):
        start = -4.114
        holes = sorted((x, y) for x, y, a, b in cuts if a <= low and b >= high)
        for x, y in holes + [(4.114, 4.114)]:
            if x > start:
                spans = strips.setdefault((start, x), [])
                if spans and spans[-1][1] == low:
                    spans[-1][1] = high
                else:
                    spans.append([low, high])
            start = max(start, y)
    for (a, b), spans in strips.items():
        for low, high in spans:
            slab(part, (a+b) / 2, .156, b-a, .332, low, high)


def screens(site, web):
    post = site.part("东、西面 · 遮阳屏支柱", "brownAshlar")
    frame = site.part("东、西面 · 横向挂梁", "qcScreen")
    for sign in SIGNS:
        for u in SIGNS:
            slab(post, sign * 39.891, u * 4.5, 1.126, .977, 20.08, 54.039)
        for j in range(8):
            slab(frame, sign * 39.749, 0, 3.799, 26.126, 24.914 + j * 4.2, 25.372 + j * 4.2)
        slab(frame, sign * 41.0, 0, .467, 25.139, 25.096, 54.869)
    # The web version uses dark marks in place of punched slots.
    sheet = Repeat("书篆 · 铜色遮阳板")
    copper = sheet.part("格片", "wtTrim")
    shadow = sheet.part("阴刻", "qcScreen")
    rib = sheet.part("细框", "weatheredAshlar")
    if web:
        slab(copper, 0, .156, 8.228, .332, -4.892, 4.892)
        seal_strokes(shadow, 4.047, .092, True)
    else:
        copper_cutwork(copper)
    for z in (-4.878, 0, 4.878):
        panel(rib, 0, z, 8.336, .09, .169, .162, web)
    for x in (-4.127, 0, 4.127):
        panel(rib, x, 0, .107, 9.806, .178, .176, web)
    if not web:
        for j in (-2, -1, 1, 2):
            panel(rib, j * 1.553, 0, .061, 9.766, .176, .111, False)
        for z in (-4.244, -2.38, 2.38, 4.244):
            panel(rib, 0, z, 8.288, .062, .181, .121, False)
    sheet.poses = [placement((sign * 41.511, y, z), sign * pi / 2)
                   for sign in SIGNS for y in (-8.269, 0, 8.269) for z in (30.119, 39.939, 49.759)]
    sheet.link()


def portal(site, web):
    beam = Repeat("南门 · 双排钢构挑檐")
    spar = beam.part("垂板", "timber")
    head = beam.part("外挑梁头", "wtTrim")
    stamp = beam.part("梁头印纹", "qcScreen")
    slab(spar, 0, 1.678, .659, 3.396, -.68, 4.358)
    slab(head, 0, 1.491, .791, 4.156, .111, .973)
    if not web:
        # Use the same motif as on the side wall, in relief on the beam end.
        for sign in SIGNS:
            slab(head, sign * .353, -.583, .062, .114, .145, .944)
            slab(head, 0, -.586, .717, .116, .54 + .368 * sign - .036, .54 + .368 * sign + .036)
        start = len(stamp.vertices)
        seal_strokes(stamp, .323, .048, False)
        for i in range(start, len(stamp.vertices)):
            x, y, z = stamp.vertices[i]
            stamp.vertices[i] = (x, y - .585, z + .539)
    for level in (16.23, 21.03):
        for j in range(18):
            beam.poses.append(placement(((j - 8.5) * PITCH, -34.963, level)))
    for j in range(16):
        beam.poses.append(placement(((j - 7.5) * PITCH, 34.907, 15.88), pi))
    beam.link()
    columns = site.part("门廊 · 成对钢柱", "timber")
    for side in SIGNS:
        for x in (5.692, 6.951, 12.544, 13.401):
            slab(columns, side * x, -33.183, .618, 2.634, 5.943, 16.882)
            slab(columns, side * x, 33.062, .645, 2.294, 5.937, 16.918)
        slab(columns, 0, side * 33.915, 26.637, 1.689, 15.739, 16.258)
        if not web:
            # Rows of individual strips below the projecting caps.
            for i in range(17):
                x = (i - 8) * PITCH
                slab(columns, x, side * 33.014, .205, 2.293, 15.429, 15.822)


def terraces(site, web):
    # The top retaining walls follow way 1528337491. The lower garden
    # terraces descend outwards from that footprint on the published plan.
    stone = site.part("五级平台 · 侧壁", "paleGranite")
    tread = site.part("五级平台 · 广场铺地", "granite")
    garden = site.part("五级平台 · 绿化带", "pineNeedles")
    edge = site.part("五级平台 · 压顶", "tvWhite")
    dark = site.part("北门 · 下沉层", "tvGlass")
    outline = [(-67.451, -54.121), (-62.34, -54.121), (-62.34, -59.881), (62.34, -59.881),
               (62.34, -54.121), (67.451, -54.121), (67.451, 55.342), (-67.451, 55.342)]
    terrain("武理南湖图书馆 · 场地", outline)
    bottom = .047
    for j in range(5):
        x, front = 67.24 - j * 3, -59.697 + j * 2.71
        back = 55.297 - j * 1.827
        z = (1.211, 2.397, 3.608, 4.797, 5.989)[j]
        # Leave the central flights and rear service access clear.
        cuts = [(x, -25.897), (54.417, -25.897), (54.417, -19.103), (x, -19.103),
                (x, 19.103), (54.417, 19.103), (54.417, 25.897), (x, 25.897)]
        profile = [(-x, front + 5.142), (4.969 - x, front + 5.142), (4.969 - x, front),
                   (-18.008, front), (-18.008, -45.091), (18.008, -45.091),
                   (18.008, front), (x - 4.969, front), (x - 4.969, front + 5.142),
                   (x, front + 5.142), *cuts, (x, back), (-x, back), *((-u, v) for u, v in reversed(cuts))]
        stone.prism(profile, bottom, z if web else z - .085)
        if not web:
            tread.prism(profile, z - .085, z)
        bottom = z
        for sign in SIGNS:
            left, right = 18.143 + (4-j) * 1.607, x - 5.271
            slab(garden, (left + right) * sign / 2, front + 1.244, right-left, 2.05, z - .047, z + .103)
            for a, b in ((front + 5.85, -26.031), (-18.953, 18.953), (26.027, back - .354)):
                slab(garden, (x - 1.467) * sign, (a + b) / 2, 2.32, b - a - .172, z - .048, z + .105)
                if not web:
                    slab(edge, (x - .191) * sign, (a + b) / 2, .327, b - a, z - .049, z + .219)
            slab(edge, (left + right) * sign / 2, front + .254, right-left + .285,
                 .395, z - .095, z + .221)
            if not web:
                slab(edge, sign * left, front + 1.344, .364, 2.389, z - .073, z + .236)
                for k in range(23):
                    h = .167 + .202 * ((k * 7 + j * 3) % 11) / 10
                    slab(garden, sign * (left + (right - left) * (k + .5) / 23), front + 1.341,
                         (right-left) / 22.6, 1.221, z + .079, z + h)
    steps = 20 if web else 38
    # The top tread butts directly against the granite upper landing.
    run = 59.817 - 45.091
    flight(stone, 0, -59.817, 30.224, run, .046, 5.989, steps)
    nosing = site.part("南广场 · 防滑带", "wtStone")
    for j in range(steps):
        y = -59.817 + j * run / steps
        z = .046 + (j+1) * 5.943 / steps
        if web:
            nosing.solid([(x, y - .016, z+d) for x, d in
                          ((-15.1, -.111), (15.1, -.111), (15.1, .006), (-15.1, .006))], [(0, 1, 2, 3)])
        else:
            slab(nosing, 0, y + .056, 30.181, .146, z - .045, z + .006)
    for side in SIGNS:
        for y in (-22.5, 22.5):
            slab(tread, side * 60.873, y, 12.949, 6.79, .021, .139)
            slab(dark, side * 54.423, y, .26, 6.817, .111, 4.724)
            slab(edge, side * 55.158, y, 1.888, 6.88, 4.681, 4.957)
            if not web:
                for i in range(-2, 3):
                    slab(tread, side * 54.559, y + i * 1.114, .136, .089, .11, 4.758)
                slab(edge, side * 54.594, y, .121, 6.834, 3.112, 3.237)
        for i in range(4):
            y = -58.308 + i * 3.477
            z = 1.447 + i * 1.399
            slab(stone, side * 16.591, y, 3.019, 3.497, .047, z)
            slab(garden, side * 16.571, y, 2.666, 3.124, z - .027, z + .143)
        # The rows of square light posts on either side of the entrance.
        for i in range(6):
            x = side * 13.823
            y = -58.641 + i * 3.775
            z = min(5.989, .06 + (y + 59.82) * .402)
            slab(site.part("入口 · 庭灯", "timber"), x, y, .413, .414, z - .19, z + 6.247)
            if not web:
                slab(edge, x, y - .211, .142, .097, z + 5.411, z + 6.122)
        slab(dark, side * 26.591, 55.267, 7.999, .44, .069, 3.501)
        slab(stone, side * 26.591, 50.565, 8.089, 9.751, .053, 3.486)
    slab(stone, 0, 50.894, 45.147, 9.02, .048, 6.331)
    slab(edge, 0, 55.384, 45.234, .359, 6.214, 6.427)
    if not web:
        raised_inscription(edge, "武汉理工大学图书馆"[::-1], 2, -55.429, 4.021, 1.882, .001421, .078)


def letters(site, web):
    base = site.part("南入口 · 馆名座", "tvWhite")
    sign = site.part("南入口 · 馆名", "enamelWhite")
    bars = site.part("南入口 · 字架", "bridgeSteel")
    slab(base, 0, -50.377, 11.405, 4.421, 2.473, 5.912)
    slab(base, 0, -50.481, 11.749, 4.569, 5.807, 6.967)
    for x in (-3.913, 0, 3.913):
        slab(bars, x, -50.447, .324, .312, 6.941, 9.565)
    for z in (7.252, 7.556, 7.883, 8.56, 9.315, 9.634):
        for x in (-3.913, 0, 3.913):
            slab(bars, x, -50.639, 2.327, .182, z - .051, z + .051)
    raised_inscription(sign, "图书馆"[::-1], 0, -50.846, 8.437, 3.913, .00274, .187, face_only=web)


def planted_steps(web):
    """Small trees on the stepped beds, keeping the southern stair clear."""
    bed = Repeat("平台 · 阶地小乔木")
    stem = bed.part("树干", "weatheredAshlar")
    crown = bed.part("树冠", "pineNeedles")
    if web:
        slab(stem, 0, 0, .138, .138, -.132, 1.711)
        crown.lathe([(0, .969), (1.287, 2.283), (0, 3.913)], sides=5)
    else:
        stem.lathe([(.129, -.127), (.088, 1.218), (.043, 2.231)], sides=6)
        for x, y, z, r in ((0, 0, 2.966, 1.068), (.599, .104, 2.259, .815),
                            (-.574, -.296, 2.391, .791), (-.086, .611, 2.169, .724)):
            stem.beam((0, 0, 1.051), (x, y, z), .076)
            crown.lathe([(0, -1.29*r), (.832*r, -.662*r), (r, -.084*r), (.691*r, .744*r), (0, 1.167*r)],
                        (x, y, z), sides=7)
    plots = [(28.8 + i * 5.314, -58.47 + 2.71 * (i % 3), 1.307 + 1.194 * (i % 3)) for i in range(6)]
    plots.extend((62.83, y, 2.478) for y in (-42.614, -31.941, -11.541, 0, 11.541, 31.941, 42.614))
    if not web:
        plots.extend((57.074, y, 4.864) for y in (-38.972, -30.409, -14.241, -4.423, 7.135, 16.347, 36.525))
        plots.extend((29.277 + i * 4.731, -47.529, 6.083) for i in range(5))
        plots.extend((x, y, 54.782) for x in (5.585, 11.529, 16.49) for y in (-18.065, 18.065))
    for side in SIGNS:
        for i, (x, y, z) in enumerate(plots):
            size = .749 + (7*i + side*2) % 13 / 29
            if z > 54:
                size *= .79
            bed.poses.append(placement((x * side, y, z), i * 1.591, (size, size, size)))
    bed.link()


def build(web=False):
    site = Assembly("武汉理工大学南湖校区图书馆")
    terraces(site, web)
    planted_steps(web)
    letters(site, web)
    reading_rooms(site, web)
    roof_garden(site, web)
    shades(site, web)
    screens(site, web)
    portal(site, web)
    site.finish()
