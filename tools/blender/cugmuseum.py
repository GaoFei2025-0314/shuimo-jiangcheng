"""中国地质大学逸夫博物馆 · 南望山校区鲁磨路一侧

The two scans serve distinct parts of the building: the silver hall and
the tilted glass gallery. Fit the distorted globe to the plan arc of OSM
way 283739796, restore the slit between the rock walls and connect the
walkway to the stairs seen in CUG's oblique photographs. The rear walls
and roof are inferred. All coordinates are metres with the entrance at -Y.
"""
from math import asin, cos, pi, sin, tau

from mathutils import Matrix

from civic import _section
from gardens import Assembly, flight, loft, slab
from hankou_facades import Front, Repeat, casement, seams, terrain
from mesh import placement
from tower import raised_inscription

GLOBE = (-31.109, -10.233, 5.676)
RADIUS = 11.625
# The scan is oblate and twice as wide as deep. Register each measured
# extent independently to the site, keeping the original GLB untouched.
REFERENCE = Matrix.Translation((*GLOBE[:2], 8.993)) @ Matrix.Diagonal((23.25, 42.88, 44.81, 1))
MAIN_REFERENCE = (57.68, -132.8, (16.428, -12.897, -4.211))
EXTRA_REFERENCES = (("cugmain", MAIN_REFERENCE),)
DIRECTION = (-.658, -1, .264)
SUN = (.749, .972, -1)
DETAILS = (
    ("sphere", "银色球厅 · 分片金属外壳", (-29.78, -10.781, 9.22), (.251, -1, .254), 31.33),
    ("strata", "地层裂隙 · 清水混凝土与斜缝", (-34.241, 8.638, 23.426), (-.47, -1, .08), 40.32),
    ("glass", "鲁磨路 · 前倾幕墙与馆名", (22.335, -18.717, 16.143), (-.252, -1, .172), 48.98),
)
FRONT = -18.173
LANDING = 1.514
SIGNS = (-1, 1)


def block(part, x0, x1, y0, y1, low, high):
    slab(part, (x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0), abs(y1 - y0), low, high)


def grounds(site, web):
    plan = [(-45.297, 7.911), (-28.372, 7.911), (-28.372, 2.849),
            (-44.221, 2.849), (-44.221, -23.297), (-19.109, -23.297),
            (-19.109, -27.048), (-11.101, -27.048), (-11.101, -14.971),
            (-1.893, -14.971), (-1.893, -23.48), (9.893, -23.48),
            (9.893, -27.375), (44.97, -27.375), (44.97, -18.442),
            (45.677, -18.442), (45.677, 20.311), (-6.12, 22.224),
            (-6.12, 17.852), (-30.182, 22.296), (-31.924, 17.517), (-39.854, 21.524)]
    terrain("逸夫博物馆 · 场地", plan)
    stone = site.part("广场 · 浅石平台", "paleGranite")
    base = site.part("广场 · 勒脚", "granite")
    block(stone, -44.127, -18.867, -23.115, 2.793, .044, .19)
    block(base, 1.927, 45.111, -23.274, 19.874, .049, LANDING - .217)
    block(stone, 1.863, 45.229, -23.379, 19.908, LANDING - .225, LANDING)
    flight(stone, 27.381, -27.301, 34.791, 3.953, .046, LANDING, 10)
    for j in range(10):
        z = .046 + (LANDING - .046) * (j + 1) / 10
        if not web:
            slab(base, 27.381, -27.282 + j * .3953, 34.793, .101, z - .054, z + .005)
        slab(stone, 1.827 - (9.5 - j) * .359, -19.048, .365, 7.939, .04, z)
    if not web:
        for i in range(-10, 11):
            slab(base, -31.3 + 1.201 * i, -10.144, .024, 25.795, .156, .194)
            slab(base, -31.3, -10.144 + 1.201 * i, 25.148, .024, .157, .196)


def globe(site, web):
    silver = site.part("球厅 · 铝板壳体", "tvWhite")
    silver.smooth_angle = 26
    lines = site.part("球厅 · 分片接缝", "granite")
    curb = site.part("球厅 · 环形基座", "paleGranite")
    skylight = site.part("球厅 · 上部通风帽", "bridgeSteel")
    x, y, center = GLOBE
    curb.cylinder(x, y, .147, .791, 10.563, 36 if web else 72)
    low = asin((.727 - center) / RADIUS)
    count, slices = (28, 13) if web else (84, 39)
    angles = [low + (pi / 2 - low) * j / slices for j in range(slices + 1)]
    profile = [(RADIUS * cos(a), RADIUS * sin(a)) for a in angles]
    silver.lathe(profile, GLOBE, sides=count)
    if not web:
        # Circumferential joints and radial panel divisions share the skin's
        # exact rings. No separate, floating wire sphere.
        for j in range(2, slices - 1, 2):
            r, h = profile[j]
            rings = []
            for i in range(count + 1):
                a = tau * i / count
                rings.append([(x + (r + d) * cos(a), y + (r + d) * sin(a), center + h + v)
                              for d, v in ((-.067, -.022), (-.067, .022), (.022, .022), (.022, -.022))])
            loft(lines, rings, cap=False)
        meridian = Repeat("球厅 · 经缝")
        rib = meridian.part("嵌条", "granite")
        for (r, h), (b, v) in zip(profile[:-2], profile[1:-1]):
            rib.beam((r + .003, 0, h), (b + .003, 0, v), .032)
        meridian.poses = [placement(GLOBE, tau * i / 42) for i in range(42)]
        meridian.link()
    for i in range(5):
        a = tau * i / 5
        px, py = x + cos(a) * 2.213, y + sin(a) * 2.213
        skylight.lathe([(.399, 16.851), (.402, 17.251), (.375, 17.314), (.235, 17.366)],
                       center=(px, py, 0), sides=8 if web else 16)
    # Recessed, glazed seam against the end of the bridge. The seam follows
    # the hull, including the return near the raised service platform.
    glazing = site.part("球厅 · 弧形采光缝", "tvGlass")
    bezel = site.part("球厅 · 折边", "paleGranite")
    azimuth = -.677
    def point(a, shift, radius):
        r = radius * cos(a)
        return (x + r * cos(azimuth) - shift * sin(azimuth),
                y + r * sin(azimuth) + shift * cos(azimuth), center + radius * sin(a))
    for a, b in zip(angles[:int(slices * .83)], angles[1:]):
        for shift in (-.483, .483):
            bezel.beam(point(a, shift, RADIUS + .157), point(b, shift, RADIUS + .157), .185)
        r = RADIUS - .129
        loft(glazing, [[point(t, u, d) for d, u in
                        ((r, -.48), (RADIUS + .136, -.48), (RADIUS + .136, .48), (r, .48))]
                       for t in (a, b)])
        if not web:
            bezel.beam(point(a, -.492, RADIUS + .138), point(a, .492, RADIUS + .138), .065)


def front_grid(site, edge, levels, n, web, name):
    post = site.part(name + " · 包柱", "tvWhite")
    rail = site.part(name + " · 横梃", "paleGranite")
    frame = site.part(name + " · 竖梃", "bridgeSteel")
    for i in range(n + 1):
        u = edge.width * i / n
        for a, b in zip(levels, levels[1:]):
            edge.box(post, u, (a + b) / 2, .704, .438, b - a, .061)
    for j in range(1, n * 4):
        if j % 4:
            edge.box(frame, edge.width * j / (n * 4), (levels[0] + levels[-1]) / 2,
                     .094, .148, levels[-1] - levels[0], .032)
    for z in levels[1:]:
        edge.box(post, edge.width / 2, z - .187, edge.width + .411, .417, .619, .04)
        for shift in (-1.47, -.99, -.68):
            edge.box(rail, edge.width / 2, z + shift, edge.width, .197, .083, .089)


def curtain(site, web):
    glass = site.part("主展厅 · 深色玻璃", "tvGlass")
    metal = site.part("主展厅 · 银灰色外板", "granite")
    ribs = site.part("主展厅 · 分格压条", "bridgeSteel")
    cap = site.part("主展厅 · 铝板盖檐", "paleGranite")
    fins = site.part("主展厅 · 横向遮阳", "tvWhite")
    wall = site.part("主展厅 · 实墙", "tvWhite")
    block(glass, 2.634, 44.756, FRONT, -7.719, LANDING - .036, 10.589)
    edge = Front((2.634, FRONT), (44.756, FRONT))
    front_grid(site, edge, (1.521, 6.054, 10.639), 4, web, "主展厅")
    side = Front((2.634, -7.729), (2.634, FRONT))
    front_grid(site, side, (1.519, 6.054, 10.639), 2, web, "南立面")
    if not web:
        door = casement("主入口 · 玻璃门", web, 3.528, 3.228, cols=4, rows=(.832,),
                        frame="paleGranite", glass="deepGlass", trim=.194, sill=False)
        for x in (18.408, 28.942):
            door.poses.append(edge.place(x - 2.634, LANDING, .037))
        door.link()
    # Two-storey lower frame, then an outward rake of 2.60 m. A solid
    # return and glazing occupy the same sloped plane.
    lo, hi = 10.504, 22.482
    y0, y1 = -18.321, -20.925
    x0, x1, end = 2.088, 12.919, 45.259
    def band(part, left, right):
        loft(part, [[(left, y, z), (right, y, z), (right, -7.791, z), (left, -7.791, z)]
                    for y, z in ((y0, lo), (y1, hi))])
    band(metal, x0, x1)
    band(glass, x1, end)
    block(wall, end - .067, end + .105, y0, -7.827, lo + .023, hi + .048)
    for j in range(13):
        t = j / 12
        y, z = y0 + (y1 - y0) * t, lo + (hi - lo) * t
        slab(fins, (end + x1) / 2, y - .12, end - x1 + .117, .386, z - .042, z + .085)
        if not web:
            slab(ribs, (end + x1) / 2, y - .156, end - x1 + .103, .378, z - .084, z - .025)
    for k in range(23):
        x = x1 + (end - x1) * k / 22
        ribs.beam((x, y0 - .015, lo), (x, y1 - .015, hi), .093)
    if not web:
        seams(ribs, ((x0+.022, y0, lo), (x1, y0, lo), (x1, y1, hi), (x0+.022, y1, hi)),
              7, 10, width=.034)
        seams(ribs, ((x0, -7.801, lo), (x0, y0, lo), (x0, y1, hi), (x0, -7.801, hi)), 7, 10, width=.035)
    block(glass, 2.61, 44.726, -19.812, -7.962, hi - .026, 23.762)
    block(cap, 1.588, 45.989, -21.097, -7.832, 23.656, 24.023)
    block(metal, 1.439, 46.137, -21.285, -7.816, 23.991, 24.314)
    for j in range(8):
        slab(cap, 3.147 + j * 5.864, -19.78, .456, .473, hi - .024, 23.734)


def nameplate(site, web):
    lettering = site.part("主展厅 · 中国地质大学逸夫博物馆", "tvRed")
    bracket = site.part("馆名 · 钢架", "tvSteel")
    label = "中国地质大学逸夫博物馆"
    y, x = -17.891, 25.138
    raised_inscription(lettering, label[::-1], 0, y, 25.797, 2.471, .002332, .094,
                       center_x=x, face_only=web)
    # A continuous rail takes the weight of the detached strokes.
    for j in range(2 if web else 7):
        z = 24.817 + (1.574 if web else .331) * j
        slab(bracket, x, y + .118, 27.319, .087, z, z + .052)
    for j in range(-5, 6):
        u = x + j * 2.471
        slab(bracket, u, y + .167, .114, .12, 24.281, 26.849)
        bracket.beam((u, y + .167, 26.269), (u, y + 1.533, 24.284), .101)


def passage(site, web):
    roof = site.part("连廊 · 白色拱罩", "tvWhite")
    metal = site.part("连廊 · 压条", "bridgeSteel")
    glass = site.part("连廊 · 横窗", "tvGlass")
    pier = site.part("连廊 · 钢柱", "paleGranite")
    y, start, end = -9.386, -21.983, 2.916
    block(pier, start, end, y - 2.429, y + 2.438, 5.95, 6.429)
    block(glass, start, end, y - 2.223, y + 2.225, 6.419, 9.638)
    n = 8 if web else 18
    curve = [(2.523 * cos(pi * i / n), 9.52 + 1.245 * sin(pi * i / n)) for i in range(n + 1)]
    _section(roof, 0, y, pi / 2, curve, -end, -start)
    for j in range(15):
        x = start + .687 + j * 1.643
        for s in SIGNS:
            slab(pier, x, y + s * 2.267, .134, .136, 6.382, 9.581)
        if not web and j % 2 == 1:
            for (u, z), (v, h) in zip(curve, curve[1:]):
                metal.beam((x, y + u, z), (x, y + v, h), .049)
    for s in SIGNS:
        for z in (6.512, 8.226, 8.543, 8.829, 9.198):
            block(pier, start, end, y + s * 2.138, y + s * 2.394, z, z + .094)
    for x in (-18.816, -10.949, -4.151):
        for s in SIGNS:
            slab(pier, x, y + s * 1.724, .394, .397, .025, 6.261)
    # The outside stair climbs over an open undercroft against a stone cheek wall.
    stair = site.part("室外梯 · 折板", "paleGranite")
    board = site.part("室外梯 · 石屏", "brownAshlar")
    stone = site.part("室外梯 · 分缝", "weatheredAshlar")
    rail = site.part("室外梯 · 双横杆", "tvWhite")
    block(board, -12.511, -11.768, -24.862, -8.87, .044, 7.737)
    if not web:
        for i in range(15):
            z = .411 + i * .497
            block(stone, -12.544, -12.497, -24.864, -8.886, z, z + .034)
            for j in range(13):
                a = -24.646 + (i % 2 * .5 + j) * 1.125
                slab(stone, -12.523, a, .043, .026, z, z + .504)
    y0 = -26.97
    for i in range(3):
        a = y0 + 5.062 * i
        h = .126 + 2.092 * i
        for j in range(12):
            z = h + 2.092 * (j + 1) / 12
            slab(stair, -14.51, a + .328 * (j + .5), 4.156, .329, max(.043, z - .53), z)
        block(stair, -16.581, -12.426, a + 3.901, a + 5.112, h + 1.692, h + 2.092)
        slab(pier, -14.508, a + 4.472, .553, .476, .033, h + 1.972)
        for x in (-16.483, -12.598):
            for height in ((1.021,) if web else (.357, .682, 1.021)):
                rail.beam((x, a, h + height), (x, a + 3.938, h + 2.092 + height), .069)
                rail.beam((x, a + 3.938, h + 2.092 + height), (x, a + 5.084, h + 2.092 + height), .069)
            for j in range(4):
                z = h + 2.092 * j / 3
                slab(rail, x, a + j * 1.312 + .049, .064, .067, z - .104, z + 1.048)


def studs(site, face, high, bases, name):
    tips = site.part(name, "paleGranite")
    for u in bases:
        for row in (0, 1, 2):
            z = high(u) - 2.438 - 3.651 * row
            if z < 7.4:
                continue
            # Small triangular castings project out of both exposed walls.
            profile = [(u - .281, z + .264), (u, z - .377), (u + .281, z + .264)]
            _section(tips, *face.left, face.angle, profile, -.412, .461)


def geology(site, web):
    shell = site.part("断层 · 清水混凝土", "stone")
    pale = site.part("裂隙 · 斜口", "tvWhite")
    bronze = site.part("断层 · 方孔与分缝", "wtStone")
    dark = site.part("裂隙 · 青灰玻璃", "tvGlass")
    support = site.part("断层 · 架空柱", "paleGranite")
    # A tall triangular blade stands apart from the lower wall. A widening
    # glass slot and a shorter triangular reveal separate the two masses.
    x, y = -45.041, 8.401
    dark.prism([(-44.713, 8.853), (-35.425, 8.853), (-35.425, 16.443),
                (-40.943, 16.443)], 5.814, 20.879)
    block(shell, -36.187, -6.751, 9.057, 16.555, 6.344, 16.948)
    _section(shell, x, y, 0, [(.0, 6.718), (9.553, 8.721), (9.629, 23.933),
                            (.0, 37.368)], -.478, .736)
    _section(dark, x, y, 0, [(.056, 5.861), (9.688, 5.861), (9.688, 8.726),
                            (.056, 6.748)], -.217, .479)
    for i in range(6):
        u = .171 + 1.839 * i
        slab(pale, x + u, y - .22, .089, .119, 5.902, 6.691 + u * .21)
    slab(pale, x + 4.823, y - .224, 9.636, .125, 6.376, 6.464)
    pale.beam((x + .047, y - .473, 6.719), (x + 9.628, y - .472, 8.726), .112)
    _section(pale, x, y, 0, [(-.235, 5.747), (1.518, 5.752), (1.521, 35.621),
                            (-.24, 37.93)], -.652, .912)
    for j in range(5):
        z = 8.815 + j * 5.017
        slab(bronze, x + .641, y - .651, 1.68, .135, z, z + .124)
    side = Front((-39.612, 20.834), (x, y))
    _section(pale, *side.left, side.angle,
             [(0, 5.752), (side.width, 5.752), (side.width, 37.362), (0, 21.609)], -.371, .537)
    for k in range(6):
        z = 7.431 + k * 3.938
        width = min(side.width, (37.3 - z) * side.width / 15.753)
        side.box(bronze, side.width - width / 2, z, width-.048, .465, .155, .34)
    for u in (2.513, 5.137, 8.153):
        slab(bronze, x + u, y - .48, .05, .061, 6.371, 37.25 - 1.389 * u)
    for z in (9.133, 14.424, 19.707, 25.018):
        slab(bronze, x + 6.727, y - .477, .354, .066, z, z + .199)
    left, right = (-35.132, 8.373), (-2.18, -1.052)
    edge = Front(left, right)
    profile = [(1.983, 6.251), (edge.width, 6.251), (edge.width, 18.737), (0, 23.816)]
    _section(shell, *left, edge.angle, profile, -.213, .619)
    _section(dark, *left, edge.angle, [(-1.331, 5.928), (2.486, 5.928),
             (.231, 23.802), (-1.358, 23.802)], .293, .717)
    for j in range(8):
        z = 6.661 + j * 2.113
        edge.box(pale, .377, z, 3.354 - j * .168, .199, .11, -.253)
    studs(site, edge, lambda u: 23.81 - 5.09 * u / edge.width,
          (3.115, 9.47, 16.28, 22.984, 29.366), "断层 · 三角凸饰")
    if not web:
        for j in range(1, 23):
            u = edge.width * j / 23
            edge.box(bronze, u, 14.852, .015, .022, 3.382, .209)
    # Canopy and the occupied bar behind the southern screen.
    canopy = [(-45.093, 7.349), (-34.442, 7.351), (-2.234, -2.295),
              (1.75, 4.425), (-1.513, 16.219), (-39.763, 21.095)]
    pale.prism(canopy, 5.641, 5.986)
    for xx, yy in ((-43.971, 9.666), (-37.478, 9.529), (-30.325, 10.679), (-23.6, 8.024),
                   (-17.76, 4.336), (-12.229, 2.793), (-5.322, 1.374), (-39.387, 17.129)):
        slab(support, xx, yy, .637, .69, .021, 5.784)
    block(dark, -27.832, -1.43, 1.045, 14.732, .023, 5.837)
    block(shell, -30.078, -1.782, 14.741, 17.061, .024, 16.635)
    block(shell, -17.919, -1.201, 4.417, 15.045, 5.829, 16.639)
    slab(bronze, x + .079, y - .147, .126, .132, 36.217, 39.208)


def rear(site, web):
    wall = site.part("后馆 · 浅色体块", "tvWhite")
    joint = site.part("后馆 · 竖缝", "bridgeSteel")
    link = site.part("中厅 · 玻璃", "tvGlass")
    fascia = site.part("后馆 · 收边", "paleGranite")
    link.prism([(-4.191, -1.027), (2.548, -7.991), (44.716, -7.991),
                (44.716, 20.124), (1.173, 19.381)], .043, 22.857)
    block(link, -11.874, 3.135, -8.348, 3.066, 1.412, 10.724)
    block(wall, -8.529, 2.862, -8.508, -6.822, .046, 1.572)
    block(wall, .044, 45.197, 13.928, 20.384, .046, 20.813)
    low = [(-.615, 6.431, 20.253), (44.217, 1.894, 20.253),
           (45.312, 19.927, 20.253), (1.171, 18.724, 20.253)]
    high = [(x, y, 28.621 + (x + 1.827) * .017 - (y - 5.52) * .294)
            for x, y in ((-1.827, 5.484), (43.698, .572), (45.417, 19.944), (1.149, 18.247))]
    loft(wall, (low, high))
    loft(fascia, ([(x, y, z - .074) for x, y, z in high], [(x, y, z + .131) for x, y, z in high]))
    if not web:
        for i in range(4):
            j = (i + 1) % 4
            seams(joint, (low[i], low[j], high[j], high[i]), 27 if i % 2 == 0 else 12, 6, width=.03)
    # Follow the taper of the wall at the elevation of each row of studs.
    pins = site.part("后馆 · 三角凸饰", "paleGranite")
    for t in (.26, .758):
        ends = [tuple(a + t * (b - a) for a, b in zip(p, q)) for p, q in zip(low[:2], high[:2])]
        edge = Front(ends[0][:2], ends[1][:2])
        for u in (3.046, 9.414, 15.997, 28.491, 35.108, 41.835):
            z = ends[0][2] + u / edge.width * (ends[1][2] - ends[0][2])
            _section(pins, *edge.left, edge.angle,
                     [(u - .291, z + .279), (u, z - .417), (u + .291, z + .279)], -.424, .515)
    # The service elevation is not fully visible from Lumo Road.
    back = casement("后馆 · 办公窗", web, 2.862, 1.78, rows=(.677,),
                    frame="bridgeSteel", glass="jhWindow", trim=.119)
    for j in range(11):
        for z in (2.525, 7.437, 12.311, 17.238):
            back.poses.append(placement((1.461 + j * 4.111, 20.381, z), pi))
    back.link()
    for a, b, count in (((1.173, 19.381), (-4.191, -1.027), 13),
                        ((-4.191, -1.027), (2.548, -7.991), 7),
                        ((44.716, -7.991), (44.716, 19.994), 19)):
        seams(joint, ((*a, 1.633), (*b, 1.633), (*b, 22.825), (*a, 22.825)),
              count, 12, web, width=.098, offset=.023)
    block(fascia, -4.232, 2.828, -1.111, 6.721, 22.744, 22.945)


def build(web=False):
    site = Assembly("中国地质大学逸夫博物馆")
    grounds(site, web)
    globe(site, web)
    passage(site, web)
    curtain(site, web)
    geology(site, web)
    rear(site, web)
    nameplate(site, web)
    site.finish()
