"""平和打包厂 · Qingdao Road is the -Y elevation.

The Tripo strip captures the long warehouse. The remaining wings and the
folded roofs of the passages follow the UAO block plan and top-down photo.
The open plaza behind the curved corner stays outside the industrial site.
"""
from math import cos, pi, sin

from civic import _arch_trim, _section
from gardens import Assembly, slab
from hankou_facades import Front, Repeat, casement, inset, panel, terrain
from mesh import placement

REFERENCE = (117, 0, (-11.8, -39.3, 0))
DIRECTION = (-.4, -1, .66)
SUN = (.47, .96, -1)
DETAILS = (
    ("factory", "青岛路 · 红砖券窗与二号入口", (3.8, -43.21, 10.56), (.684, -1, .11), 34.2),
    ("lights", "车间 · 采光天井与三角钢架", (43.8, -1.22, 14.48), (.38, -.39, 1), 84),
)
STREET = -43.48
EAVE = 20.76

# The steel-and-glass links are built independently. The unroofed sections
# between blocks are real voids, including the lower workshop in the rear court.
TURN = [(-63.42 - 7.84 * cos(i * pi / 12), -35.64 - 7.84 * sin(i * pi / 12)) for i in range(7)]
LONG = [*TURN, (8.1, STREET), (.35, -9.04), (-78.9, -9.04)]
MIDDLE = [(14.25, STREET), (41.61, STREET), (33.18, -14.129), (6.12, -14.129)]
OFFICE = [(56.21, STREET), (87.28, STREET), (93.49, -37.34), (93.88, -31.73),
          (84.21, .106), (47.21, -10.86)]
REAR_A = [(-1.15, -5.46), (20.14, -5.46), (28.78, 31.1), (-1.9, 31.18)]
REAR_B = [(43.704, 3.29), (81.73, 3.29), (73.35, 31.75), (34.81, 31.75)]
SOUTH = [(23.79, 3.041), (42.84, -2.31), (37.403, 20.1), (27.904, 22.88)]
LINK = [(6.12, -14.129), (33.18, -14.129), (28.28, -5.48), (3.73, -5.48)]


def shell(site, plan, name, key, h):
    body = site.part(name + " · 厂房", key)
    curb = site.part(name + " · 压顶", "wtStone")
    felt = site.part(name + " · 屋面", "deck")
    body.prism(plan, .03, h - .55)
    felt.prism(plan, h - .55, h - .379)
    inner = inset(plan, .328)
    for i, a in enumerate(plan):
        curb.prism([plan[i - 1], a, inner[i], inner[i - 1]], h - .39, h)


def warehouse_bay(web, bow):
    name = "仓库 · 券窗" if bow else "仓库 · 平窗"
    bay = Repeat(name)
    brick = bay.part("红砖壁柱", "firedBrick")
    stucco = bay.part("水泥拉毛", "wtStone")
    stone = bay.part("底层拉缝", "paleGranite")
    glass = bay.part("铁窗", "deepGlass")
    frame = bay.part("钢框", "ink")
    slab(stone, 0, -.043, 4.04, .143, .08, 6.345)
    slab(stone, 0, -.112, 4.037, .334, 6.261, 6.528)
    panel(stucco, 0, 13.1, 3.379, 13.43, .113, .074, web)
    for side in (-1, 1):
        x = side * 1.749
        slab(brick, x, -.147, .525, .524, 6.394, 19.871)
        slab(stone, x, -.156, .542, .597, 19.81, 20.789)
        if not web:
            for z, w, d in ((19.252, .589, .627), (19.866, .657, .699), (20.65, .709, .741)):
                slab(stone, x, -.211, w, d, z, z + .178)
            slab(stone, x, -.224, .182, .528, 19.32, 20.961)
    panel(glass, 0, 1.702, 2.06, 3.106, .139, .236, web)
    panel(glass, 0, 4.791, 2.6, 1.752, .16, .238, web)
    if not web:
        for i in range(9):
            panel(stucco, 0, .44 + i * .681, 4.021, .036, .047, .148, False)
        for sign in (-1, 1):
            panel(stone, sign * 1.192, 1.75, .285, 3.32, .43, .407, False)
    for i, z in enumerate((8.92, 13.29, 17.67)):
        high = 1.713
        if i == 2 and bow:
            opening = (0, 2.779, z, z + .976, 1.007)
            pts = [(-1.3895, z), (1.3895, z), *[(1.3895 * cos(pi * j / 12), z + .976 + 1.007 * sin(pi * j / 12))
                                                  for j in range(13)]]
            _section(glass, 0, 0, 0, pts, -.174, -.048)
            if not web:
                _arch_trim(stone, (0, 0, 0), opening, .215, 17, -.301, -.012)
            panel(frame, 0, z + .966, 2.789, .077, .083, .245, web)
        else:
            panel(glass, 0, z + high / 2, 2.783, high, .118, .174, web)
            panel(stone, 0, z + high + .197, 2.897, .359, .256, .25, web)
        panel(stone, 0, z - .053, 2.88, .116, .314, .289 if not web else .125, web)
        if not web and i < 2:
            slab(frame, 0, -.132, .582, .141, z + 2.186, z + 2.358)
            slab(stone, 0, -.285, .756, .461, z + 2.306, z + 2.474)
    for z, w, h in ((.139, 2.031, 3.172), (3.922, 2.598, 1.742),
                    (8.92, 2.78, 1.713), (13.29, 2.78, 1.713), (17.67, 2.78, 1.713)):
        n = 2 if web else 4
        for j in range(1, n):
            panel(frame, w * (j / n - .5), z + h / 2, .059, h, .075, .279, web)
        if not web:
            for j in (1, 2):
                panel(frame, 0, z + j * h / 3, w, .055, .088, .298, web)
    slab(stone, 0, -.104, 4.045, .413, 19.921, 20.67)
    if not web:
        slab(stucco, 0, -.17, 4.02, .45, 20.303, 20.367)
    return bay


def front(site, web):
    arched = warehouse_bay(web, True)
    square = warehouse_bay(web, False)
    block = site.part("圆角 · 虎皮石基", "paleGranite")
    cap = site.part("圆角 · 檐口石线", "jhGranite")
    frame = casement("圆角 · 长排气窗", web, 1.999, 1.771, cols=3, rows=(.336, .666),
                     trim=.146, stone="paleGranite", glass="jhWindow")
    f = Front(*LONG[6:8])
    pitch = f.width / 18
    for j in range(18):
        bay = arched if j in (2, 3, 8, 9, 16, 17) else square
        bay.poses.append(f.place((j + .5) * pitch, 0, scale=(pitch / 4.04, 1, 1)))
    for j, (a, b) in enumerate(zip(TURN, TURN[1:])):
        strip = Front(a, b)
        for z, dz, out in ((3.233, 6.39, .153), (6.41, .38, .364), (19.971, 1.456, .29)):
            strip.box(block, strip.width / 2, z, strip.width + .061, out * 2, dz)
        for z in (5.931, 10.855, 15.21, 19.237, 20.339):
            strip.box(cap, strip.width / 2, z, strip.width + .09, .615, .177)
        if 1 <= j <= 4:
            for z in (3.913, 8.913, 13.277, 17.646):
                frame.poses.append(strip.place(strip.width / 2, z, .159 if z < 6 else .02, (.912, 1, .866)))
        if j in (0, 5):
            strip.box(block, strip.width / 2, 13.085, .624, .919, 13.85)
    f = Front(LONG[-1], LONG[0])
    for j in range(7):
        square.poses.append(f.place((j + .5) * f.width / 7, 0, scale=(f.width / 28.28, 1, 1)))
    arched.link()
    square.link()
    frame.link()


def sign(site, x, y):
    """The small freestanding metal letters of the existing DWPARK entrance."""
    letters = site.part("二号入口 · 金属字", "tvWhite")
    lines = {
        "D": [(0, 0), (0, 1), (.51, 1), (.784, .72), (.784, .27), (.51, 0), (0, 0)],
        "W": [(0, 1), (.195, 0), (.467, .67), (.726, 0), (.925, 1)],
        "P": [(0, 0), (0, 1), (.559, 1), (.735, .805), (.735, .67), (.559, .487), (0, .487)],
        "A": [(0, 0), (.393, 1), (.801, 0), (.668, .301), (.131, .301)],
        "R": [(0, 0), (0, 1), (.59, 1), (.747, .802), (.747, .624), (.515, .456),
              (0, .456), (.331, .456), (.813, 0)],
        "K": [(0, 0), (0, 1), (0, .366), (.714, 1), (.306, .632), (.772, 0)],
        "2": [(.021, .774), (.227, 1), (.648, 1), (.803, .72), (.686, .502), (.025, 0), (.831, 0)],
    }
    for i, char in enumerate("DWPARK2"):
        u, v, z, s = (x + (i - 2.5) * .846 - .254, y - 1.514, 6.697, .555)
        if char == "2":
            u, v, z, s = x - .183, y - .131, 3.666, .457
        for a, b in zip(lines[char], lines[char][1:]):
            letters.beam((u + a[0] * s, v, z + a[1] * s), (u + b[0] * s, v, z + b[1] * s), .087)


def entry(site, web):
    dark = site.part("二号入口 · 耐候钢", "qcScreen")
    glass = site.part("二号入口 · 玻璃井", "wtGlass")
    steel = site.part("二号入口 · 明框", "bridgeSteel")
    x, y = 11.174, STREET
    slab(dark, x, y + .756, 6.15, 1.683, .058, 6.45)
    slab(dark, x, y - .6, 6.471, 2.137, 6.348, 6.71)
    slab(glass, x, y + .592, 6.164, 1.2, 6.68, 20.329)
    _section(glass, x, y, 0, [(-3.078, 20.289), (3.076, 20.289), (3.076, 22.68),
                              (-3.078, 20.565)], .001, .218)
    steel.beam((8.101, y - .05, 20.586), (14.25, y - .05, 22.693), .175)
    for j in range(6):
        slab(steel, x + (j - 2.5) * 1.22, y - .063, .084, .162, 6.346, 20.456)
    for j in range(8):
        slab(steel, x, y - .063, 6.123, .159, 6.487 + j * 1.973, 6.591 + j * 1.973)
    doors = casement("二号入口 · 门", web, 2.911, 3.116, cols=4, rows=(.37, .72), sill=False)
    doors.poses.append(placement((x, y - .098, .081)))
    doors.link()
    sign(site, x, y)

def office(site, web):
    # The eastern office has a pale stone facade and a chamfered shop entrance.
    belt = site.part("洋行 · 石水平线", "jhGranite")
    pier = site.part("洋行 · 角柱", "paleGranite")
    steel = site.part("洋行 · 外廊铁栏", "ink")
    sash = casement("洋行 · 钢窗", web, 1.941, 2.66, cols=3, rows=(.381, .721),
                    trim=.111, stone="jhGranite", glass="jhWindow")
    door = casement("洋行 · 底商", web, 2.466, 3.678, cols=3, rows=(.72,), trim=.147, sill=False)
    for i, count in enumerate((7, 1, 1, 8)):
        f = Front(OFFICE[i], OFFICE[i + 1])
        pitch = f.width / count
        for z, h, d in ((5.861, .32, .66), (10.946, .141, .387), (16.037, .126, .357),
                        (20.721, .326, .879), (21.47, .171, .689)):
            f.box(belt, f.width / 2, z, f.width + .278, d, h)
        for j in range(count):
            u = pitch * (j + .5)
            scales = (1.42 if i == 1 else 1, 1, 1)
            door.poses.append(f.place(u, .247, scale=scales))
            for z in (7.08, 12.176, 17.261):
                sash.poses.append(f.place(u, z, scale=scales))
                f.box(belt, u, z - .61, 1.614, .217, .57)
                f.box(belt, u, z + 2.914, 2.803, .437, .191)
                if not web:
                    for side in (-1, 1):
                        belt.beam(f.point(u + side * 1.376, z + 3.068, .119),
                                  f.point(u, z + 3.242, .119), .21, .167)
                if i == 3 and j == 3:
                    f.box(pier, u, z - .55, 3.683, 1.282, .194, .483)
                    f.box(steel, u, z + .327, 3.581, .061, .052, 1.116)
                    for k in range(9 if not web else 4):
                        v = u - 1.76 + k * (3.52 / (8 if not web else 3))
                        f.box(steel, v, z - .131, .052, .061, .927, 1.116)
                    for sign in (-1, 1):
                        f.box(steel, u + sign * 1.762, z + .327, .067, 1.134, .076, .566)
        for j in range(count + 1):
            u = min(f.width - .387, max(.387, j * pitch))
            f.box(pier, u, 10.917, .752, .668, 21.51)
            if not web:
                for z in (5.543, 10.79, 15.944, 20.663):
                    f.box(belt, u, z, .917, .805, .285)
    sash.link()
    door.link()


def secondary(site, web):
    lintel = site.part("车间 · 窗楣与砖垛", "wtStone")
    pier = site.part("车间 · 砖垛", "firedBrick")
    factory = casement("内院 · 钢窗", web, 2.437, 1.982, cols=2 if web else 5,
                       rows=() if web else (.36, .67), frame="ink", glass="jhWindow", sill=not web)
    outer = casement("车间 · 采光窗", web, 3.176, 2.051, cols=3 if web else 5, rows=(.56,),
                      glass="deepGlass", frame="tvSteel")
    returns = (
        (LONG, (7, 8), 4),
        (MIDDLE, (0, 1, 2, 3), 4),
        (OFFICE, (4, 5), 4),
        (REAR_A, (0, 1, 2, 3), 4),
        (REAR_B, (0, 1, 2, 3), 4),
        (SOUTH, (0, 1, 2, 3), 2),
        (LINK, (1, 2, 3), 2),
    )
    for plan, ids, floors in returns:
        for i in ids:
            f = Front(plan[i], plan[(i + 1) % len(plan)])
            show = plan is MIDDLE and i == 0 or plan is REAR_B and i == 1
            count = max(1, round(f.width / (5.246 if show else 4.937)))
            pitch = f.width / count
            for j in range(count):
                x = pitch * (j + .5)
                for k in range(floors):
                    z = 1.63 + k * 4.888
                    (outer if show else factory).poses.append(f.place(x, z))
                    if show:
                        f.box(lintel, x, z + 2.334, 3.337, .578, .39)
                if show or (not web and plan is not OFFICE):
                    f.box(pier, x - pitch * .451, floors * 2.438, .547, .588, floors * 4.86)
    outer.link()
    factory.link()


def atria(site, web):
    panel_glass = site.part("连廊 · 三角天光", "tvGlass")
    shade = site.part("连廊 · 透光折板", "tvWhite")
    ribs = site.part("连廊 · 三角钢架", "tvSteel")
    steel = site.part("连廊 · 钢梯与栏杆", "ink")
    deck = site.part("连廊 · 连桥", "deck")

    def roof_strip(a, b, c, d, count):
        # One high ridge per pair of alternately tilted triangular roof planes.
        def at(left, right, t, z):
            return (*(x + (y - x) * t / count for x, y in zip(left, right)), z)

        def triangle(part, p, q, r):
            pts = [p, q, r]
            if (q[0] - p[0]) * (r[1] - p[1]) < (q[1] - p[1]) * (r[0] - p[0]):
                pts.reverse()
            low = [(x, y, z - .171) for x, y, z in pts]
            part.solid(low + pts, [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])
            for p1, p2 in ((p, q), (q, r), (r, p)):
                ribs.beam(p1, p2, .199)
            if not web:
                for step in range(1, 7):
                    u = step / 7
                    for v0, v1, v2 in ((p, q, r), (r, p, q)):
                        v3 = tuple(x * (1 - u) + y * u for x, y in zip(v0, v1))
                        v4 = tuple(x * (1 - u) + y * u for x, y in zip(v0, v2))
                        ribs.beam(v3, v4, .061)

        for j in range(count):
            lo = at(a, d, j, 22.697)
            hi = at(a, d, j + 1, 22.697)
            back = at(b, c, j, 20.58)
            end = at(b, c, j + 1, 20.58)
            triangle(panel_glass, lo, hi, back)
            triangle(shade, back, end, hi)
            for u, v, z in (lo, back):
                ribs.box((u, v, z / 2), (.225, .234, z))
        for u, v, z in (hi, end):
            ribs.box((u, v, z / 2), (.225, .234, z))

    roof_strip((14.25, STREET), (8.1, STREET), (.35, -9.04), (6.12, -14.129), 3)
    roof_strip((41.61, STREET), (56.21, STREET), (47.21, -10.86), (33.18, -14.129), 3)
    roof_strip((35.92, -4.51), (38.77, -13.341), (84.21, .106), (81.73, 3.29), 3)
    for z in (5.716, 10.602, 15.491):
        slab(deck, 44.494, -24.68, 15.637, 2.52, z - .391, z)
        for sign in (-1, 1):
            y = -24.68 + sign * 1.182
            slab(steel, 44.12, y, 13.476, .073, z + .904, z + .987)
            for j in range(8):
                slab(steel, 38 + j * 1.719, y, .061, .081, z, z + .986)
        slab(deck, 38.412, -21.889, 2.712, 3.212, z - .392, z)
        slab(deck, 49.014, -21.889, 4.876, 3.212, z - .392, z)
    for x in (38.053, 47.055):
        slab(steel, x, -20.455, .227, .203, 0, 15.49)
    for start, end, reverse in ((5.716, 10.602, False), (10.602, 15.491, True)):
        a, b = (46.81, 39.511) if reverse else (39.511, 46.81)
        for j in range(27 if not web else 9):
            count = 9 if web else 27
            x = a + (b - a) * (j + .5) / count
            h = start + (end - start) * (j + 1) / count
            slab(deck, x, -21.323, abs(b - a) / count + .02, 1.626,
                 h - (end - start) / count - .067, h)
        for y in (-22.104, -20.563):
            steel.beam((a, y, start + .92), (b, y, end + .92), .083)
            steel.beam((a, y, start - .26), (b, y, end - .26), .197)
            for j in range(8):
                slab(steel, a + j * (b - a) / 7, y, .06, .064,
                     start + j * (end - start) / 7 - .15, start + j * (end - start) / 7 + .94)


def terrace(site, web):
    stone = site.part("屋面 · 种植槽与风井", "stone")
    grass = site.part("屋面 · 绿化", "pineNeedles")
    vent = site.part("屋面 · 通风设备", "tvSteel")
    # Long accessible timber terrace along the original packing hall.
    boards = site.part("屋面 · 步道", "wtStone")
    metal = site.part("屋面 · 栏杆", "tvSteel")
    slab(boards, -36.512, -31.18, 30.21, 16.803, 20.353, 20.532)
    for side in (-1, 1):
        slab(metal, -36.512, -31.18 + 8.33 * side, 30.21, .072, 21.38, 21.447)
        for j in range(11):
            slab(metal, -51.56 + j * 3.02, -31.18 + 8.33 * side, .061, .072, 20.512, 21.411)
    if not web:
        for j in range(73):
            slab(stone, -51.412 + j * .413, -31.18, .017, 16.687, 20.527, 20.544)
    for x, y, w, d, z in ((-60.09, -27.5, 14.1, 22.018, 20.396), (-22.176, -38.182, 8.803, 7.142, 20.396),
                           (24.434, -33.802, 13.554, 14.006, 20.082), (54.043, 15.774, 18.721, 17.201, 19.635)):
        slab(stone, x, y, w, d, z - .02, z + .3)
        slab(grass, x, y, w - .74, d - .74, z + .24, z + .398)
        for sign in (-1, 1):
            slab(stone, x + sign * .224 * w, y, .52, d, z + .353, z + .434)
            slab(stone, x, y + sign * .224 * d, w, .515, z + .356, z + .447)
    for x, y, w, d, z in ((-38.61, -20.14, 23.72, 2.39, 20.392), (-12.92, -22.7, 6.66, 5.35, 20.392),
                           (70.036, 24.74, 6.989, 6.49, 19.615), (72.76, -22.765, 4.81, 8.82, 21.03),
                           (8.166, 21.046, 7.18, 5.273, 19.669)):
        slab(vent, x, y, w, d, z - .14, z + 1.255)
        slab(stone, x, y, w + .413, d + .413, z + 1.255, z + 1.481)
        if not web:
            for j in range(5):
                slab(vent, x, y, w + .102, d + .116, z + .232 * j, z + .232 * j + .071)


def build(web=False):
    site = Assembly("平和打包厂")
    terrain("青岛路 · 石坪", [(-80.71, -7.34), (-72.69, -36.92), (-70.41, -41.542), (-66.286, -45.92),
                           (87.972, -45.92), (95.26, -38.348), (95.721, -31.84), (74.746, 33.156),
                           (-3.529, 33.163), (-3.247, -7.055)])
    for plan, label, key, height in (
        (LONG, "长仓", "firedBrick", EAVE), (MIDDLE, "车间", "firedBrick", 20.46),
        (OFFICE, "洋行", "stone", 21.532), (REAR_A, "后仓", "wtBrick", 20.021),
        (REAR_B, "东仓", "firedBrick", 20.012), (SOUTH, "小厂房", "firedBrick", 10.97),
        (LINK, "中庭小楼", "firedBrick", 10.68),
    ):
        shell(site, plan, label, key, height)
    front(site, web)
    entry(site, web)
    office(site, web)
    secondary(site, web)
    atria(site, web)
    terrace(site, web)
    return site.finish()
