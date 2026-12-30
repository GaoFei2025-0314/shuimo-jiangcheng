"""东湖路 · 湖北美术馆。高石幕墙、弧形柱廊和屋面圆筒。

Align the upper edge and rotunda of the Tripo mesh. Recover the plan
from the stepped building part and the arc of the west entrance. The
foreground stone sign in the early photograph is much too large in
the scan. Use the later wall lettering and open forecourt.
"""

from math import atan2, cos, pi, sin, tau

from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

from courtyard import pane, repeat
from gardens import Assembly, circular, loft, rails, slab
from industrial import lettering, ribbon
from mesh import Part, placement
from tower import raised_inscription, upright


REFERENCE = (137.84, -90, (2.17, -5.337, -10.47))
DIRECTION = (0.674, -1, 0.302)
SUN = (-0.463, 0.871, -1)
BACKDROP = (0.669, 0.654, 0.608, 1)
EXPOSURE = -0.332
DETAILS = (
    ("foyer", "公共大厅 · 玻璃门廊与前庭", (26.873, -35.64, 5.465), (0.733, -1, 0.096), 33.84),
    ("seal", "石幕墙 · 馆名和篆刻", (44.553, -11.738, 22.263), (0.441, -1, 0.176), 34.008),
)

STREET = -11.302
TOP = 30.064
EAVE = 11.625
LEVEL = 0.849
CX = 2.208
LEFT, RIGHT = -41.621, 59.012
REAR = 28.746
BAYS = 40
WALL = "paleGranite"
POST = "enamelWhite"
GLASS = "tvGlass"
INK = "tvScreen"
SIGNS = (-1, 1)


def ellipse(t, rx, ry, z):
    return Vector((CX + rx * sin(t), STREET - ry * cos(t), z))


def sweep(part, rx, ry, z, width, height, n=80, a=-pi / 2, b=pi / 2):
    ring = []
    for i in range(n + 1):
        t = a + (b - a) * i / n
        ring.append([ellipse(t, rx + dx, ry + dx, z + h)
                     for dx, h in ((-width / 2, -height / 2), (-width / 2, height / 2),
                                   (width / 2, height / 2), (width / 2, -height / 2))])
    loft(part, ring)


def forecourt(site, web):
    # Follow the curved limit of the forecourt and the skew parking aisle.
    shape = [(-65.752, 30.054), (-65.752, 0.473), (-46.235, 0.473), (-46.237, -18.154),
             (-37.776, -32.447), (-22.279, -44.648), (-13.153, -50.634), (32.143, -61.704),
             (41.782, -62.003), (49.226, -59.444), (59.981, -53.631), (61.806, -10.773),
             (61.806, 0.332), (55.216, 0.332), (55.215, 30.054)]
    base = Part("湖北美术馆 / 前庭 · 地台", "granite")
    base.prism(shape, -6.0, 0.051)
    base.finish()["terrain_skirt"] = True
    curb = site.part("前庭 · 石阶", WALL)
    court = site.part("前庭 · 铺装", "granite")
    outline = [(LEFT, STREET), (RIGHT, STREET), (RIGHT, -0.93),
               (53.214, -0.93), (53.214, REAR), (-63.844, REAR), (-63.844, 1.736), (LEFT, 1.736)]
    curb.prism(outline, 0.016, LEVEL - 0.037)
    count = BAYS * (1 if web else 3)
    for i in range(5):
        steps = 0.301 * (4 - i)
        arc = [ellipse(pi * j / count - pi / 2, 43.921 + steps, 34.711 + steps, 0) for j in range(count + 1)]
        curb.prism([(v.x, v.y) for v in arc], 0.033, 0.051 + (i + 1) * (LEVEL - 0.051) / 5)
    if not web:
        for i in range(4):
            steps = 0.301 * (4 - i)
            z = 0.051 + (i + 1) * (LEVEL - 0.051) / 5
            sweep(court, 43.912 + steps, 34.701 + steps, z - 0.025, 0.046, 0.058, count)
    # The paved landing fans out in front of the entrance, independent of the lane.
    for i in range(5):
        x, y = 30.465, -38.193
        h = LEVEL - (4 - i) * 0.151
        r = 12.535 - i * 0.332
        court.cylinder(x, y, 0.039, h + 0.023, r, 20 if web else 64)
    if not web:
        edge = site.part("前庭 · 缝线", "wtStone")
        for i in range(9):
            y = -51.143 - i
            x0 = max(-10.69, -10.69 - (y + 51.161) * 4.13)
            edge.box(((x0 + 47.915) / 2, y, 0.054), (47.915 - x0, 0.02, 0.014))
        for k in range(-5, 6):
            t = 0.118 * k + 0.763
            p = (30.465 + 11.216 * sin(t), -38.193 - 11.216 * cos(t), LEVEL + 0.033)
            q = (30.465 + 0.331 * sin(t), -38.193 - 0.331 * cos(t), LEVEL + 0.033)
            edge.beam(p, q, 0.027)


def wing(site, web):
    """Lower service wing behind the high screen. Upper ribbon windows return at each end."""
    stone = site.part("展厅 · 石体", WALL)
    cladding = site.part("展厅 · 后墙", "granite")
    ink = site.part("展厅 · 角缝", INK)
    bars = site.part("展厅 · 窗套", "bridgeSteel")
    cap = site.part("展厅 · 压顶", POST)
    roof = site.part("展厅 · 屋面", "cityRoof")
    x0, x1 = -63.687, 53.083
    y0 = 1.992
    x, y = (x0 + x1) / 2, (y0 + REAR) / 2
    w, d = x1 - x0, REAR - y0
    slab(stone, x, y, w, d, LEVEL - 0.091, 24.392)
    slab(cladding, x, REAR - 0.281, w, 0.779, LEVEL, 4.249)
    slab(stone, 5.765, -2.884, 94.66, 10.103, LEVEL - 0.044, 25.806)
    slab(roof, x, y, w - 0.792, d - 0.862, 24.357, 24.531)
    for sign in SIGNS:
        slab(cap, x + sign * (w - 0.39) / 2, y, 0.407, d + 0.016, 24.331, 24.86)
        slab(cap, x, y + sign * (d - 0.406) / 2, w, 0.412, 24.282, 24.845)
    # The high right corner turns to a narrow glazed joint.
    slab(ink, 56.098, -6.319, 5.339, 9.158, LEVEL, TOP - 0.677)
    slab(stone, 55.638, -1.655, 6.374, 1.037, LEVEL, TOP - 0.317)
    for i in range(8):
        slab(bars, 58.824, -10.641 + i * 1.269, 0.167, 0.114, LEVEL, TOP - 0.259)
    if not web:
        for i in range(2, 10):
            slab(bars, 58.741, -6.274, 0.14, 8.978, 2.911 * i, 2.911 * i + 0.063)

    # Each group is a window set behind a deep concrete reveal.
    unit = Assembly("湖北美术馆")
    frame = unit.part("展厅 · 竖梃", "bridgeSteel")
    pane(unit.part("展厅 · 背窗", GLASS), web, 0, 0, 1, 1, 0.044, 0.083)
    for j in range(1, 6):
        pane(frame, web, j / 6 - 0.5, 0, 0.018, 1.017, 0.112, 0.161)
    for s in SIGNS:
        pane(frame, web, 0, s * 0.493, 1.019, 0.038, 0.129, 0.196)
        if not web:
            pane(frame, False, s * 0.499, 0, 0.024, 1.001, 0.147, 0.233)
    poses = []
    for xx, angle in ((x0, -pi / 2), (x1, pi / 2)):
        for j in range(3):
            poses.append(placement((xx, y0 + 4.718 + 8.58 * j, 20.124), angle, (7.333, 1, 3.966)))
    for i in range(12):
        xx = x0 + 5.753 + i * 9.577
        poses.append(placement((xx, REAR, 20.126), pi, (7.779, 1, 3.958)))
        if i in (1, 2, 3, 9, 10):
            poses.append(placement((xx, REAR + 0.1, 2.461), pi, (5.118, 1, 3.014)))
    repeat(unit, poses)
    # Recessed roof boxes, kept below the street-facing parapet.
    for i in (-1, 1):
        x = -4.078 + i * 30.637
        slab(cladding, x, 16.01, 17.987, 8.933, 24.471, 25.719)
        slab(cap, x, 16.01, 18.393, 9.291, 25.618, 25.911)
        if not web:
            for j in range(9):
                slab(bars, x, 11.523, 16.487, 0.094, 24.599 + 0.112 * j, 24.649 + 0.112 * j)
    slab(ink, -51.219, y0, 18.196, 0.141, LEVEL, 5.823)
    if not web:
        for i in range(17):
            slab(bars, -59.272 + 1.02 * i, y0 - 0.098, 0.064, 0.156, LEVEL, 5.836)


def box(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def pierced(part, outline, holes, front, depth):
    """A closed relief with real openings, including the reveals on the inner loops."""
    points, loops = [], []
    for path in (outline, *holes):
        # Blender's CDT labels the exterior of clockwise holes as belonging to
        # those holes. Label each bounded region positively, then exclude it.
        if sum(p[0] * q[1] - p[1] * q[0] for p, q in zip(path, [*path[1:], path[0]])) < 0:
            path = path[::-1]
        loops.append(list(range(len(points), len(points) + len(path))))
        points.extend(Vector(p) for p in path)
    verts, _, tris, _, _, owners = delaunay_2d_cdt(points, [], loops, 1, 1e-5)
    n = len(verts)
    faces = []
    edges = set()
    for tri, source in zip(tris, owners):
        if len(source) != 1 or source[0] != 0:
            continue
        faces.extend((tri, [i + n for i in reversed(tri)]))
        for i, j in zip(tri, [*tri[1:], tri[0]]):
            if (j, i) in edges:
                edges.remove((j, i))
            else:
                edges.add((i, j))
    if len(edges) != len(points):
        raise ValueError("Stone screen openings no longer form disjoint loops")
    faces.extend((j, i, i + n, j + n) for i, j in sorted(edges))
    part.solid([(p.x, y, p.y) for y in (front, front + depth) for p in verts], faces)


def joints(site, holes):
    """Lay out the stone joints, clipping lines to the actual window contours."""
    stone = site.part("石屏 · 勾缝", "granite")
    for axis, start, stop, count, low, high in ((0, LEFT, RIGHT, 83, LEVEL, TOP),
                                                (1, LEVEL, TOP, 48, LEFT, RIGHT)):
        for i in range(1, count):
            p = start + (stop - start) * i / count
            cuts = []
            for path in holes:
                bounds = []
                for a, b in zip(path, [*path[1:], path[0]]):
                    u, v = a[axis], b[axis]
                    if min(u, v) <= p < max(u, v):
                        q = (p - u) / (v - u)
                        bounds.append(a[1 - axis] + q * (b[1 - axis] - a[1 - axis]))
                if bounds:
                    cuts.append((min(bounds), max(bounds)))
            last = low
            for a, b in sorted(cuts) + [(high, high)]:
                if last < a - 0.001:
                    start3 = (p, STREET - 0.004, last) if axis == 0 else (last, STREET - 0.009, p)
                    end3 = (p, STREET - 0.004, a) if axis == 0 else (a, STREET - 0.009, p)
                    stone.beam(start3, end3, 0.019 if axis == 0 else 0.026)
                last = max(last, b)


def monogram(site, web):
    """Current wall sign. The embedded folk seal is a simplified line study."""
    label = site.part("题名 · 湖北美术馆", INK)
    red = site.part("题名 · 朱印", "qcRed")
    mark = [(0.091, 0), (0.431, 0), (0.431, 0.618), (0.524, 0.618), (0.524, 0),
            (0.828, 0), (0.828, 0.907), (0.431, 0.907), (0.431, 1.002),
            (0.828, 1.002), (0.828, 1.378), (0.431, 1.378), (0.431, 1.486),
            (0.828, 1.486), (0.828, 1.851), (0.091, 1.851)]
    for s in SIGNS:
        upright(red, 0, [(42.403 + s * u, 26.914 + v) for u, v in mark],
                STREET - 0.165, STREET + 0.025)
    raised_inscription(label, "湖北美术馆"[::-1], 0, STREET - 0.095, 28.138,
                       2.184, 0.001545, 0.104, face_only=web, center_x=49.395)
    if not web:
        lettering(label, "HUBEI MUSEUM OF ART", 49.419, STREET - 0.057, 26.952, 10.379, 0.436, 0.133)
    seal = site.part("题名 · 篆刻", POST)
    # Three divisions of the relief as seen in the current entrance photograph.
    strokes = (
        ((0, 0), (30, 0), (30, 28), (0, 28), (0, 0)),
        ((2, 1), (2, 4), (0, 5), (1.5, 5), (1.5, 14)),
        ((3.5, 2), (6.5, 2), (6.5, 4), (5.3, 5), (5.3, 13)),
        ((3.5, 1), (3.5, 3.8), (5.3, 5), (3.5, 6), (3.5, 13)),
        ((8.1, 1), (8.1, 4), (10, 5), (8.4, 6), (8.4, 13)),
        ((8.4, 6), (6.9, 6), (6.9, 14)),
        ((0, 17), (2, 17), (2, 16), (2.6, 17), (4.8, 17), (4.8, 25)),
        ((0, 19), (4.8, 19)), ((0, 21), (4.8, 21)),
        ((1.7, 22.5), (3.2, 22.5), (3.2, 24), (1.7, 24), (1.7, 25.5), (3.2, 25.5)),
        ((7.2, 15), (7.2, 17), (8.5, 17), (8.5, 25.5), (6.3, 25.5),
         (6.3, 21), (8.5, 21)), ((6.3, 19.5), (6.3, 17), (7.2, 17)),
        ((10, 0), (10, 25.5)), ((20, 0), (20, 25.5)),
        ((15, 0), (15, 13.5)), ((10, 7), (20, 7)), ((10, 8.8), (20, 8.8)),
        ((10, 5.5), (13.4, 5), (13.4, 0)), ((20, 5.5), (16.6, 5), (16.6, 0)),
        ((10, 14), (11, 12), (13, 10.5), (15, 10), (17, 10.5), (19, 12), (20, 14)),
        ((10, 15.5), (12, 15.3), (14, 14.6), (15, 13.5), (16, 14.6), (18, 15.3), (20, 15.5)),
        ((21.5, 0), (21.5, 14)), ((23, 0), (23, 4), (24.8, 4)), ((26.5, 4), (26.5, 14),
                                    (24.8, 14), (24.8, 6)),
        ((24.8, 0), (24.8, 4), (28.3, 4)), ((23, 14.5), (23, 4)),
        ((28.3, 1.5), (28.3, 14)), ((28.3, 7), (30, 7)), ((23, 9), (30, 9)),
        ((20, 16), (22.7, 16), (24, 17), (24, 25.5)), ((20, 18), (22, 18), (22, 25.5)),
        ((30, 16), (27.3, 16), (26, 17), (26, 25.5)), ((30, 18), (28, 18), (28, 25.5)),
    )
    order = 0
    for stroke in strokes:
        for (u0, v0), (u1, v1) in zip(stroke, stroke[1:]):
            # Stagger crossing strokes by millimetres so their faces do not coincide.
            y = STREET - 0.017 - (order % 11) * 0.0017
            seal.beam((50.147 + (u0 - 15) * 0.172, y, 19.932 - (v0 - 14) * 0.178),
                      (50.147 + (u1 - 15) * 0.172, y, 19.932 - (v1 - 14) * 0.178), 0.093, 0.096)
            order += 1


def screen(site, web):
    main = box(32.297, 10.992, 44.006, 21.766)
    cuts = [
        main, box(-18.342, 24.296, 11.884, 25.285),
        [(-26.273, 23.437), (-24.591, 26.884), (-24.071, 26.711), (-24.52, 23.993)],
        [(-32.594, 25.532), (-31.817, 26.263), (-31.937, 25.303)],
        [(16.717, 19.987), (15.116, 20.703), (16.343, 21.667), (17.189, 20.376)],
        [(25.116, 24.88), (26.442, 26.932), (27.622, 26.74), (27.048, 24.802)],
        [(29.253, 26.103), (30.251, 25.644), (29.628, 25.088)],
        box(38.264, 26.347, 39.283, 27.095),
        box(55.461, 8.437, 56.534, 26.798),
    ]
    wall = site.part("石屏 · 干挂板", WALL)
    glass = site.part("石屏 · 采光", GLASS)
    deep = site.part("石屏 · 洞口", INK)
    trim = site.part("石屏 · 金属条", "bridgeSteel")
    pierced(wall, box(LEFT, LEVEL - 0.11, RIGHT, TOP), cuts, STREET, 1.742)
    slab(wall, (RIGHT + LEFT) / 2, STREET + 2.528, RIGHT - LEFT - 0.056, 1.644, LEVEL, 26.357)
    wingtop = site.part("石屏 · 压顶", POST)
    slab(wingtop, 8.667, STREET + 0.872,
         RIGHT - LEFT + 0.073, 1.918, TOP - 0.113, TOP + 0.041)
    slab(wingtop, 8.707, STREET + 2.536, RIGHT - LEFT - 0.149, 1.691, 26.318, 26.527)
    upright(glass, 0, box(32.208, 10.979, 44.097, 21.832), STREET + 1.593, STREET + 1.779)
    for k in range(9):
        x = 32.308 + (44.003 - 32.308) * k / 8
        slab(deep, x, STREET + 1.516, 0.108, 0.169, 10.994, 21.767)
    for k in range(5):
        z = 10.996 + 10.731 * k / 4
        deep.box((38.173, STREET + 1.496, z), (11.792, 0.153, 0.095))
    if not web:
        for k in range(9):
            trim.box((32.301 + k * 1.46, STREET + 0.828, 21.717), (0.051, 1.675, 0.056))
        for k in range(4):
            trim.box((38.14, STREET + 0.481 * k + 0.073, 21.695), (11.705, 0.036, 0.035))
    for path in cuts[1:]:
        upright(deep, 0, path, STREET + 0.156, STREET + 0.282)
    for i in range(1, 25):
        slab(trim, -18.356 + i * 1.208, STREET + 0.128, 0.067, 0.07, 24.305, 25.284)
    for i in range(1, 12):
        trim.box((56, STREET + 0.12, 8.459 + i * 1.527), (1.062, 0.087, 0.054))
    if not web:
        joints(site, cuts)
    monogram(site, web)


def rotunda(site, web):
    """Elliptic colonnade. The glazing and the roof light follow separate inset arcs."""
    eave = site.part("柱廊 · 挑檐", WALL)
    rim = site.part("柱廊 · 外圈", POST)
    steel = site.part("柱廊 · 压条", "bridgeSteel")
    glass = site.part("大厅 · 幕墙", GLASS)
    blue = site.part("大厅 · 内窗", "steel")
    frame = site.part("大厅 · 竖梃", INK)
    roof = site.part("大厅 · 平台", "granite")
    sky = site.part("大厅 · 天窗", "tvGlass")
    tangent = pi / BAYS
    count = BAYS if web else BAYS * 4

    def lid(part, rx, ry, bottom, top):
        arc = [ellipse(i * pi / count - pi / 2, rx, ry, 0) for i in range(count + 1)]
        part.prism([(p.x, p.y) for p in arc], bottom, top)

    lid(eave, 43.897, 34.591, EAVE - 0.534, EAVE)
    lid(roof, 43.514, 34.204, EAVE - 0.049, EAVE + 0.099)
    sweep(rim, 43.897, 34.59, EAVE - 0.278, 0.403, 0.458, count)
    sweep(steel, 43.929, 34.621, EAVE - 0.031, 0.301, 0.111, count)
    if not web:
        # Radial white beams are visible in the glazed soffit at the entrance.
        sweep(rim, 43.691, 34.364, EAVE + 0.118, 0.343, 0.196, count)
        for i in range(BAYS + 1):
            t = i * tangent - pi / 2
            rim.beam(ellipse(t, 35.838, 27.591, EAVE - 0.712),
                     ellipse(t, 42.518, 33.482, EAVE - 0.712), 0.293, 0.422)
        # Continuous parapet shoe under the posts follows the curved roof edge.
        sweep(rim, 43.32, 33.996, EAVE + 0.144, 0.15, 0.14, 122, -1.251, 1.391)
        rail = site.part("大厅 · 台栏", "tvSteel")
        line = [ellipse(-1.251 + i * 2.642 / 122, 43.32, 33.996, EAVE + 0.199) for i in range(123)]
        rails(rail, line, height=1.034, pitch=1.22, width=0.039, levels=(0.083, 0.973))
        for i in range(1, 460):
            t = -1.249 + i * 2.639 / 460
            rail.beam(ellipse(t, 43.316, 33.984, EAVE + 0.208),
                      ellipse(t, 43.316, 33.984, EAVE + 1.192), 0.019)

    column = Assembly("湖北美术馆")
    core = column.part("柱廊 · 圆柱", POST)
    base = column.part("柱廊 · 柱根", "granite")
    core.cylinder(0, 0, LEVEL + 0.127, EAVE - 0.494, 0.302, 10 if web else 24)
    base.cylinder(0, 0, LEVEL - 0.066, LEVEL + 0.249, 0.379, 10 if web else 24)
    if not web:
        core.lathe([(0.334, EAVE - 1.002), (0.316, EAVE - 0.957),
                    (0.323, EAVE - 0.719), (0.463, EAVE - 0.496)], sides=20)
        base.cylinder(0, 0, LEVEL + 0.266, LEVEL + 0.307, 0.318, 20)

    columns, banners = [], []
    for i in range(BAYS + 1):
        t = i * tangent - pi / 2
        centre = ellipse(t, 42.339, 33.249, 0)
        angle = atan2(33.249 * sin(t), 42.339 * cos(t))
        columns.append(placement(centre, angle))
        if i in (13, 14, 15, 16, 30, 31, 32, 33):
            middle = t + tangent / 2
            pos = ellipse(middle, 42.046, 32.971, 0)
            turn = atan2(32.97 * sin(middle), 42.046 * cos(middle))
            banners.append(placement(pos, turn))
    repeat(column, columns)
    flags = Assembly("湖北美术馆")
    flag = flags.part("柱廊 · 展旗", "qcRed")
    hem = flags.part("柱廊 · 旗杆", POST)
    pane(flag, web, 0, 6.721, 1.76, 6.738, 0.02, 0.047)
    for z in (3.363, 10.062):
        hem.box((0, -0.019, z), (1.913, 0.068, 0.091))
    if not web:
        # Leave changing exhibition text off the permanent building.
        motifs = flags.part("柱廊 · 旗纹", "jhTrim")
        for sign in SIGNS:
            hem.beam((sign * 0.754, 0, 10.049), (sign * 0.754, 0, EAVE - 0.50), 0.038)
            pane(motifs, False, sign * 0.161, 9.471, 0.217, 0.371, 0.044, 0.046)
        for j in range(3):
            pane(motifs, False, 0, 3.597 + j * 0.127, 1.173 - 0.384 * j, 0.042, 0.059, 0.048)
    repeat(flags, banners)

    for i in range(BAYS):
        t0 = tangent * i - pi / 2
        t1 = t0 + tangent
        panels = 1 if web else 3
        for j in range(panels):
            t = t0 + tangent * j / panels
            u = t0 + tangent * (j + 1) / panels
            a = ellipse(t, 36.748, 27.517, LEVEL)
            b = ellipse(u, 36.748, 27.517, LEVEL)
            corners = [a, b, Vector((b.x, b.y, EAVE - 0.529)), Vector((a.x, a.y, EAVE - 0.529))]
            material = glass if i % 9 not in (0, 4, 5) else blue
            material.solid(corners, [(0, 1, 2, 3)])
            frame.beam(a, corners[3], 0.117 if web else 0.064)
            if not web:
                for z in (LEVEL + 0.307, 3.571, 6.291, 8.763, 10.926):
                    p, q = ellipse(t, 36.765, 27.531, z), ellipse(u, 36.765, 27.531, z)
                    frame.beam(p, q, 0.058)
        if 23 <= i <= 29:
            a = ellipse(t0, 37.113, 27.838, LEVEL)
            b = ellipse(t1, 37.113, 27.838, LEVEL)
            blue.solid([a, b, (b.x, b.y, 3.621), (a.x, a.y, 3.621)], [(0, 1, 2, 3)])
            steel.beam(a, (a.x, a.y, 3.689), 0.169)
            if i == 29:
                steel.beam(b, (b.x, b.y, 3.689), 0.169)
            steel.beam((a.x, a.y, 3.621), (b.x, b.y, 3.621), 0.141)
            if not web:
                c = (a + b) / 2
                steel.beam(c, (c.x, c.y, 3.663), 0.061)
                for sign in SIGNS:
                    v = c.lerp(a if sign > 0 else b, 0.124)
                    rim.beam((v.x, v.y, 1.677), (v.x, v.y, 2.132), 0.047)
    # Narrow strip skylight with straight transverse bars over the double-height lobby.
    sweep(sky, 32.968, 24.925, EAVE + 0.153, 3.984, 0.121, count, -0.832, 1.212)
    for j in range(25 if web else 59):
        t = -0.832 + 2.044 * j / (24 if web else 58)
        rim.beam(ellipse(t, 30.863, 22.812, EAVE + 0.228),
                 ellipse(t, 35.089, 27.056, EAVE + 0.228), 0.093)
    for i in SIGNS:
        sweep(steel, 32.968 + i * 1.994, 24.925 + i * 1.994, EAVE + 0.213,
              0.168, 0.164, count, -0.832, 1.212)


def lantern(site, web):
    """Shallow taper and the broken diagonal motif on the upper circular gallery."""
    stone = site.part("圆厅 · 筒壁", "jhGranite")
    ring = site.part("圆厅 · 窗沿", "wtSash")
    cap = site.part("圆厅 · 顶盖", "tvSteel")
    x, y, base = -21.379, -23.168, EAVE + 0.075
    n = 28 if web else 72
    circular(stone, x, y, [(11.561, base), (10.338, base + 6.433)], n)
    circular(ring, x, y, [(10.430, base + 6.387), (10.434, base + 6.637)], n)
    cap.cylinder(x, y, base + 6.612, base + 6.706, 10.106, n)
    if not web:
        pattern = site.part("圆厅 · 线纹", "oldOchre")
        for k in range(18):
            a = tau * k / 18
            b = a + tau / 18
            heights = (2.55, 4.232, 2.711, 5.718, 2.328, 3.899)
            p = heights[k % 6]
            q = heights[(k + 1) % 6]
            line = []
            for j in range(5):
                h = p + (q - p) * j / 4
                r = 11.616 - h * 0.19
                t = a + (b - a) * j / 4
                line.append((x + r * sin(t), y - r * cos(t), h + base))
            ribbon(pattern, line, 0.098, 0.114)
            cap.beam((x, y, base + 6.718), (x + 10.09 * sin(a), y - 10.09 * cos(a), base + 6.718), 0.046)


def garden_stone(site, web):
    """The silvery rocks by the entrance. Contours are in a common elevation frame."""
    rock = Part("湖北美术馆 / 前庭 · 山石", "granite")
    crown = [(39, 143), (48, 115), (72, 94), (73, 73), (91, 52), (135, 43), (187, 44),
             (215, 50), (234, 64), (233, 86), (218, 83), (239, 98), (242, 121), (228, 139),
             (238, 180), (223, 214), (196, 225), (113, 205), (93, 184), (72, 160), (49, 168)]
    foot = [(-10, 208), (36, 197), (94, 211), (96, 239), (108, 261), (130, 235), (116, 198),
            (154, 194), (217, 203), (214, 284), (192, 319), (211, 366), (102, 366),
            (46, 349), (17, 328), (1, 303), (-15, 266)]
    right = [(229, 365), (247, 341), (244, 313), (266, 280), (279, 251), (234, 219),
             (254, 197), (278, 188), (276, 158), (313, 97), (351, 111), (374, 142),
             (383, 175), (375, 197), (399, 222), (411, 265), (403, 307), (374, 330),
             (334, 348), (265, 366)]
    unit = 0.0158

    def point(u, v):
        return Vector(((u - 204) * unit, (366 - v) * unit))

    for outline, depth in ((crown, -0.479), (foot, -0.533), (right, -0.592)):
        line = [point(*pt) for pt in reversed(outline)]
        sides = []
        for j, p in enumerate(line):
            axis = (line[(j + 1) % len(line)] - line[j - 1]).normalized()
            sides.append(Vector((axis.y, -axis.x)) * (0.083 + 0.044 * cos(4.237 * j)))
        profile = ((0.49, 0), (0.08, 1), (depth, 0)) if web else (
            (0.49, 0), (0.313, 0.89), (0.04, 1.319), (-0.193, 1.135), (depth, 0))
        rings = []
        for k, (y, scale) in enumerate(profile):
            ring = []
            for j, (p, offset) in enumerate(zip(line, sides)):
                x, z = p + scale * offset
                ring.append((x, y + 0.035 * cos(2.727 * j + k), max(-0.01, z)))
            rings.append(ring)
        loft(rock, rings)

    position = (32.323, -39.978, LEVEL + 0.2)
    pose = placement(position, 0.694)
    rock.instance([pose])
    base = site.part("前庭 · 石座", "bridgeSteel")
    base.box((position[0], position[1], LEVEL + 0.12), (6.987, 2.302, 0.209), 0.694)

    # Shared polished inset and its contrasting lip. The pole points toward the plaza.
    inset = Assembly("湖北美术馆")
    steps = 9 if web else 20
    inset.part("前庭 · 圆孔", INK).lathe([(1.079, -0.493), (1.104, 0.152), (0.908, 0.255)], sides=steps)
    pearl = inset.part("前庭 · 银珠", "tvWhite")
    pearl.lathe([(0.877, 0.202), (0.774, 0.419), (0.457, 0.618), (0, 0.709)], sides=steps)
    sockets = []
    for y, group in (
        (-0.49, [(100, 97, 17), (139, 62, 13), (157, 121, 13), (168, 86, 15),
                 (207, 107, 14), (125, 156, 14)]),
        (-0.551, [(20, 233, 13), (67, 245, 15), (46, 283, 17), (99, 307, 13),
                  (155, 302, 19), (169, 246, 19)]),
        (-0.602, [(337, 146, 19), (326, 193, 17), (273, 205, 12), (350, 236, 17),
                  (324, 275, 17), (370, 284, 16), (285, 309, 17)]),
    ):
        for u, v, radius in group:
            x, z = point(u, v)
            sockets.append(pose @ placement((x, y, z), scale=(radius * unit,) * 3)
                           @ Matrix.Rotation(pi / 2, 4, "X"))
    repeat(inset, sockets)


def build(web=False):
    site = Assembly("湖北美术馆")
    forecourt(site, web)
    wing(site, web)
    screen(site, web)
    rotunda(site, web)
    lantern(site, web)
    garden_stone(site, web)
    return site.finish()
