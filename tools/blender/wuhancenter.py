"""武汉中心大厦 · 王家墩。东北侧高端凹槽朝 -Y，西南侧低端朝 +Y。

Register the Tripo shaft at the northeast cleft. The photographs put the
two sail tips at different heights. ECADI's plans and section determine
the changing floorplates, refuge zones and north annex.
"""

from math import atan2, cos, pi, radians, sin, sqrt, tau

from gardens import Assembly, slab
from industrial import copies, ribbon
from mesh import Part, placement

REFERENCE = (438, -90, (-73.35, 102.72, 0))
DIRECTION = (.567, 1, .437)
DETAILS = (
    ("crown", "塔冠 · 双帆与采光顶", (0, 0, 423.48), (.248, 1, .865), 111.8),
    ("cleft", "幕墙 · 错列单元与竖向凹槽", (0, -26.83, 147.91), (.441, -1, .169), 63.5),
)
BACKDROP = (.723, .71, .67, 1)
SUN = (-.936, -.54, -1)
EXPOSURE = -.162

BASE = 23.24
HEAD = 408.8
# Principal floor heights read against the 438 m architectural section.
# The four wider intervals carry the plant and refuge bands.
STOREYS = ((BASE, 83.2, 13), (89.4, 142.7, 12), (149.1, 213.1, 15),
           (219.4, 283.4, 15), (289.8, 304.1, 2), (304.1, 381.4, 18),
           (381.4, HEAD, 5))
KEYS = (BASE, 83.2, 142.7, 178, 213.1, 248, 283.4, 310, 336, 359, 381.4, HEAD)


def run(n):
    return [i / n for i in range(n + 1)]


def contour(t, z, offset=0):
    """Right-hand side from the high cleft to the low one, through a rounded corner."""
    u = 2 * min(t, 1 - t)
    v = 1 - u
    taper = max(0, (min(z, HEAD) - 126) / (HEAD - 126)) ** 2.46
    x = (3.91 + 1.67 * taper) * v**3 + 3 * (13.25 + 2.77 * taper) * v**2 * u
    x += (33.33 - 8.86 * taper) * (1 + 2 * v) * u**2
    y = (33.35 - 4.55 * taper) * v**3 + 3 * (32.03 - 10.54 * taper) * v**2 * u
    y += 3 * (11.35 + 1.23 * taper) * v * u**2
    q = 1 - .019 * max(0, (103 - z) / 103)**2 + offset / sqrt(x*x + y*y)
    return x * q, (-y if t <= .5 else y) * q, z


def grid(part, rows, flip=False):
    n = len(rows[0])
    points = [p for row in rows for p in (reversed(row) if flip else row)]
    part.solid(points, [(k, k + 1, k + 1 + n, k + n) for k in range(len(points) - n)
                        if (k + 1) % n])


def pane(part, t0, t1, z0, z1, near, far):
    # Four glass returns create alternating shadows on the staggered units.
    points = [contour(t, z, d) for d in (near, far) for z in (z0, z1) for t in (t0, t1)]
    part.solid(points, [(0, 1, 3, 2), (0, 2, 6, 4), (1, 5, 7, 3), (3, 7, 6, 2), (0, 4, 5, 1)])


def profile(z):
    x, y, _ = contour(0, z, -.94 if z < BASE else .193)
    depth = 3.417 + (x - 3.7) * 2.42
    inset = x * .656
    return [(-x, y, z), (-inset, y + depth, z), (inset, y + depth, z), (x, y, z)]


def cleft(kit, web):
    shade = kit.part("内退竖槽", "tvScreen")
    back = kit.part("内侧横梁", "tvSteel")
    facets = kit.part("斜面包边", "bridgeSteel")
    edge = kit.part("竖向银线", "tvWhite")

    rows = [profile(z) for z in (0, BASE - .2, *KEYS)]
    grid(shade, [r[1:3] for r in rows])
    for start in (0, 2):
        grid(facets, [r[start:start + 2] for r in rows])
    for k in (0, 3):
        for a, b in zip(rows, rows[1:]):
            edge.beam(a[k], b[k], .295 if web else .177)
    for lo, hi, count in STOREYS:
        for i in range(0, count, 3 if web else 1):
            s = profile(lo + i * (hi - lo) / count)
            back.beam(s[1], s[2], .27 if web else .173)
            if not web:
                for k in (0, 2):
                    back.beam(s[k], s[k + 1], .107)


def shaft(kit, web):
    glass = kit.part("错列玻璃幕墙", "wtGlass")
    frame = kit.part("横向分缝", "bridgeSteel" if web else "deepGlass")
    inset = kit.part("内收玻璃单元", "tvGlass")
    ribs = kit.part("竖框", "bridgeSteel")
    shadow = kit.part("设备层暗槽", "tvSteel" if web else "deepGlass")
    coping = kit.part("设备层压条", "paleGranite")
    n = 20 if web else 64
    samples = run(n)
    background = glass if web else frame
    grid(background, [[contour(t, z) for t in samples] for z in KEYS])
    if web:
        for i in range(1, n * 2):
            grid(ribs, [[contour(t, z, .249) for t in ((i - .046) / (n * 2), (i + .046) / (n * 2))]
                        for z in KEYS])
    index = 0
    for k, (lo, hi, count) in enumerate(STOREYS):
        for floor in range(count):
            bottom = lo + floor * (hi - lo) / count
            top = lo + (floor + 1) * (hi - lo) / count
            if web:
                grid(frame, [[contour(t, z, .24) for t in samples]
                             for z in (bottom, bottom + .251)])
            else:
                for j in range(n):
                    t0, t1 = (j + .027) / n, (j + .973) / n
                    raised = (j + index) % 2
                    # Extend the returns past the straight backing panels,
                    # which chord across the convex parts of the profile.
                    pane(glass if raised else inset, t0, t1, bottom + .085, top - .04,
                         .365 if raised else .109, -.096)
                    if raised:
                        # A folded drip edge slips under each projecting pane.
                        grid(ribs, [[contour(t, bottom + h, d) for t in (t0, t1)]
                                    for h, d in ((.085, .383), (.193, .362))])
            index += 1
        if k < 4:
            upper = STOREYS[k + 1][0]
            grid(shadow, [[contour(t, z, .226) for t in samples] for z in (hi, upper)])
            for z in (hi, upper - .49):
                grid(coping, [[contour(t, h, .418) for t in samples] for h in (z, z + .493)])
            if not web:
                # Fold the head and sill back into the shaft. The screen and
                # vertical fins bear on both folds, with inclined louvres between.
                for z, offsets in ((hi, (-.096, .418)), (upper, (.418, -.096))):
                    grid(coping, [[contour(t, z, d) for t in samples] for d in offsets])
                for i in range(1, 12):
                    h = hi + i * (upper - hi) / 12
                    grid(ribs, [[contour(t, z, d) for t in samples]
                                for z, d in ((h, .338), (h + .201, .218))])
                for j in range(n):
                    grid(coping, [[contour(t, z, .382) for t in (j / n, (j + .086) / n)]
                                  for z in (hi, upper)])


def lobby(kit, web):
    wall = kit.part("门厅玻璃", "deepGlass")
    stone = kit.part("首层石柱", "jhGranite")
    trim = kit.part("大堂收边", "bronze")
    samples = run(32 if web else 96)
    grid(wall, [[contour(t, z, -1.65) for t in samples] for z in (0, BASE)])
    grid(stone, [[contour(t, BASE, d) for t in samples] for d in (0, -1.66)])
    for i in range(32):
        t0, t1 = (i + .065) / 32, (i + .497) / 32
        portal = i in (6, 7, 23, 24)
        pane(stone, t0, t1, 6.4 if portal else .085, BASE, -.845, -1.76)
        if not web:
            grid(trim, [[contour(t, z, -.818) for t in (t0, t0 + .0016)]
                        for z in (6.4 if portal else .085, BASE)])
    if not web:
        for z in (6.4, 12.6, 18.19):
            grid(trim, [[contour(t, h, -1.447) for t in samples] for h in (z, z + .15)])
    for t in (.229, .758):
        x, y, _ = contour(t, 6.33, .95)
        nx, ny, _ = contour(t + .001, 6.33)
        px, py, _ = contour(t - .001, 6.33)
        angle = atan2(ny - py, nx - px)
        trim.box((x, y, 6.33), (11.48, 6.02, .485), angle)
        if not web:
            for j in range(-2, 3):
                trim.beam(contour(t + j * .014, .08, -1.56),
                          contour(t + j * .014, 6.18, -1.56), .151)
            for h in (.42, 3.65):
                ribbon(trim, [contour(t + j * .014, h, -1.55) for j in range(-2, 3)], .138)


def roof(kit, web):
    """A pair of inclined parapets around the sloping oval skylight."""
    glass = kit.part("帆形塔冠", "tvGlass")
    silver = kit.part("银色折边", "tvWhite")
    frame = kit.part("内侧检修道", "tvSteel")
    terrace = kit.part("银色天窗台", "paleGranite")
    skylight = kit.part("椭圆采光顶", "deepGlass")
    n = 18 if web else 72
    ts = run(n)

    def eye(a, q=1, dz=0):
        x, y = 12.82 * sin(a) * q, -21.63 * cos(a) * q
        return x, y, 422.12 - .225 * y + dz

    for side in (-1, 1):
        def point(t, offset=0, dz=0):
            x, y, _ = contour(t, HEAD, offset)
            z = 428.92 - 9.08 * y / 28.8
            return side * x, y, z + dz

        def foot(t):
            x, y, _ = contour(t, HEAD)
            return side * x * .818, y * .796, 420.76 - y * .162

        bottom = [(side * x, y, z) for x, y, z in (contour(t, HEAD) for t in ts)]
        outer = [point(t, 0, -1.22) for t in ts]
        upper = [point(t, 0, 0) for t in ts]
        lip = [point(t, -1.39, -.114) for t in ts]
        walkway = [point(t, -1.4, -1.35) for t in ts]
        bench = [point(t, -2.78, -1.39) for t in ts]
        seat = [foot(t) for t in ts]
        oval = [eye(t * side * pi, 1.019, -.098) for t in ts]
        grid(glass, [bottom, outer], side < 0)
        grid(silver, [outer, upper, lip, walkway], side < 0)
        grid(frame, [walkway, bench], side < 0)
        grid(silver, [bench, seat], side < 0)
        grid(terrace, [seat, oval], side < 0)
        grid(silver, [oval, [eye(t * side * pi) for t in ts]], side < 0)
        for k in (0, n):
            end = [ring[k] for ring in (bottom, outer, upper, lip, walkway, bench, seat)]
            rx, ry, _ = profile(HEAD)[2]
            sign = 1 if k == 0 else -1
            infill = (side * rx, sign * ry, HEAD)
            silver.solid([*end, infill], [tuple(range(len(end) + 1))])
            # Close each split down to the vent. The small curved head
            # remains visible below the skylight from the opposite pavement.
            grid(silver, [[(0, sign * ry, HEAD), infill], [oval[k], seat[k]]], side * sign < 0)
            for q in run(4 if web else 7)[1:-1]:
                frame.beam((0, sign * (ry * (1 - q) - .158) + oval[k][1] * q,
                            HEAD + q * (oval[k][2] - HEAD)),
                           (side * rx * (1 - q) + seat[k][0] * q,
                            sign * (ry * (1 - q) - .158) + seat[k][1] * q,
                            HEAD + q * (seat[k][2] - HEAD)), .12)
        if not web:
            for i in range(1, n):
                frame.beam(bottom[i], outer[i], .083)
                if i % 2 == 0:
                    frame.beam(bench[i], seat[i], .058)
            for j in range(1, 7):
                h = HEAD + 4.27 * j
                line = [(x, y, min(h, z - .042)) for x, y, z in outer]
                count = sum(p[2] == h for p in line)
                if count > 1:
                    ribbon(frame, line[:count], .219, .193)
            ribbon(silver, [point(t, -2.711, -.65) for t in ts], .094)
            for t in ts[::3]:
                silver.beam(point(t, -2.711, -1.433), point(t, -2.711, -.65), .076)

    # The glass lens and its grid sit on an oblique plane, flush to both sails.
    outline = [eye(tau * j / (2 * n)) for j in range(2 * n)]
    skylight.solid(outline, [tuple(range(len(outline)))])
    ribbon(silver, outline + [outline[0]], .367, .253)
    count = 4 if web else 10
    for i in range(-count + 1, count):
        u = i / count
        q = sqrt(1 - u * u)
        for x, y, sx, sy in ((u, q, 1, -1), (q, u, -1, 1)):
            frame.beam((x * 12.81, y * 21.61, 422.18 - y * 4.862),
                       (sx * x * 12.81, sy * y * 21.61, 422.18 - sy * y * 4.862), .136 if web else .092)


def podium(web):
    kit = Assembly("武汉中心 · 北裙房")
    granite = kit.part("银灰色横带", "paleGranite")
    panes = kit.part("弧角玻璃", "tvGlass")
    grille = kit.part("退台百叶", "tvScreen")
    steel = kit.part("钢框", "tvSteel")
    n = 3 if web else 10

    def edge(dx):
        return [(62.42 * x + (3.96 + dx) * cos(a), 22.01 * y + (3.96 + dx) * sin(a))
                for i, (x, y) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1)))
                for a in ((i - 1 + t) * pi / 2 for t in run(n))]

    panes.prism(edge(-2.48), .09, 6.29)
    panes.prism(edge(-.37), 6.06, 23.63)
    for side in (-1, 1):
        for i in range(-5, 6):
            slab(granite, i * 11.92, side * 24.63, 1.17, 1.25, .078, 6.25)
        for i in range(-1, 2):
            slab(granite, side * 64.67, i * 10.2, 1.244, 1.13, .078, 6.25)
    for h in (6.12, 11.73, 17.34, 23.16):
        granite.prism(edge(.047), h, h + .512)
    for y in (-25.74, 25.74):
        slab(granite, 20.56, y, 85.32, .317, 11.74, 23.08)
        for i in range(3):
            slab(grille, 24.98, y * 1.008, 72.62, .154, 18.64 + i * .827, 19.08 + i * .827)
        if not web:
            for i in range(81):
                x = 1.524 * (i - 40)
                slab(steel, x, y, .113, .244, 6.145, 11.73 if x > -22.1 else 23.14)
    for x in (-66.1, 66.1):
        for i in range(-13, 14, 3 if web else 1):
            slab(steel, x, i * 1.566, .27, .145, 6.15, 23.22)
    slab(grille, 17.8, 4.14, 84.13, 28.67, 23.58, 26.45)
    slab(steel, 17.8, 4.14, 84.4, 28.91, 26.42, 26.68)
    for i in range(7):
        slab(steel, -54.8 + i * 6.3, 3.22, 4.8, 13.12, 23.44, 24.43)
        if not web:
            for k in range(-5, 6):
                slab(grille, -54.8 + i * 6.3, 3.22 + k * 1.125, 4.27, .329, 24.39, 24.55)
    copies(kit, [placement((37.36, -69.2, 0), radians(11.15))])


def court(kit, web):
    terrace = Part("武汉中心 · 街角台地", "granite")
    terrace.prism([(-42.1, -10.8), (-26.4, -113.67), (114.6, -85.91), (103.17, -24.7),
                   (35.45, 36.73), (16.61, 46.76), (-13.7, 46.58), (-39.53, 21.07)], -10, .122)
    terrace.finish()["terrain_skirt"] = True
    paving = kit.part("大堂铺地", "paleGranite")
    edge = [contour(t, BASE, 5.98) for t in run(20 if web else 64)]
    paving.prism([(turn * x, turn * y) for turn in (1, -1) for x, y, _ in edge], .09, .196)
    glass = kit.part("空中连廊", "deepGlass")
    stone = kit.part("连廊压檐", "paleGranite")
    joint = [(28.48, -45.44), (69.63, -37.26), (29.58, .11), (15.23, -20.76)]
    glass.prism(joint, 6.32, 17.51)
    for h in (6.12, 11.63, 17.56):
        stone.prism(joint, h, h + .383)
    if not web:
        for start, end in ((joint[1], joint[2]), (joint[3], joint[0])):
            for t in run(22):
                x, y = [a + t * (b - a) for a, b in zip(start, end)]
                slab(stone, x, y, .209, .209, 6.15, 17.72)


def build(web=False):
    tower = Assembly("武汉中心 · 主塔")
    lobby(tower, web)
    shaft(tower, web)
    cleft(tower, web)
    copies(tower, [placement((0, 0, 0), a) for a in (0, pi)])
    kit = Assembly("武汉中心")
    court(kit, web)
    roof(kit, web)
    podium(web)
    kit.finish()
