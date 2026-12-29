"""汉口巴公房子 · The rounded entrance on the Lihuangpi Road axis faces -Y.

The scan stops halfway along the two streets. Register its four storeys and
the nose, then carry the wings back to the alley and both open courts using
the published renovation plan and the two OSM footprints (metres).
"""
from math import cos, pi, sin, tau

from civic import _section
from gardens import Assembly, flight, loft, slab
from hankou_facades import Front, Repeat, casement, terrain
from mesh import Part, placement

REFERENCE = (51.4, 90, (-.75, -41.4, -.89))
DIRECTION = (-.397, -1, .461)
SUN = (.82, .71, -1)
DETAILS = (
    ("cupola", "黎黄陂路 · 弧形转角与穹顶", (0, -51.3, 11.43), (-.31, -1, .107), 30.4),
    ("court", "兰陵路 · 大巴公与内院", (-2.1, 30, 9), (-.38, .55, 1), 78.5),
)

# Left and right as seen from the street corner. The two buildings are
# separated by an oblique through passage, not a single solid triangular block.
TIP = -51.2
LEFT = (-3.26, TIP)
RIGHT = (3.26, TIP)
A, B = (-19.77, 8.25), (21.17, 19.36)
BIG = [(-20.32, 10.64), (21.8, 21.76), (27.81, 42.77),
       (19.57, 52.93), (-18.39, 54.55), (-27.81, 42)]
COURT = [(-12.36, 23.45), (13.02, 30.19), (16.99, 39.27),
         (13.05, 42.44), (-13.66, 43.52), (-16.97, 39.47)]
WELL = [(1.9, -25.6), (12.08, 6.6), (-6.95, 1.74)]


def room(site, plan, label, large=False):
    for key, mat, z0, z1 in (
        ("基座", "granite", .02, 1.1),
        ("底层", "firedBrick" if large else "paleGranite", 1.1, 5.32),
        ("清水红砖", "firedBrick", 5.32, 13.25 if large else 16.55),
        ("顶层", "ochre", 13.25, 16.55),
        ("檐口", "qcSlate" if large else "paleGranite", 16.55, 16.76),
    ):
        if key != "顶层" or large:
            site.part(label + " · " + key, mat).prism(plan, z0, z1)


def roofs(site, web):
    # Each hip follows the true angle of the adjacent wall, meeting at one
    # six-sided ridge. The void in the centre is the open hotel courtyard.
    tile = site.part("大巴公 · 四坡红瓦", "redPantile")
    edge = site.part("大巴公 · 斜脊与边脊", "timber")
    ridge = [((x + a) / 2, (y + b) / 2, 19.5) for (x, y), (a, b) in zip(BIG, COURT)]
    for ring in (BIG, COURT):
        eave = [(x + (x - u) * .078, y + (y - v) * .078, 16.91)
                for (x, y), (u, v, _) in zip(ring, ridge)]
        for i, b in enumerate(eave):
            a, c, d = eave[i - 1], ridge[i], ridge[i - 1]
            quad = [a, b, c, d] if ring is BIG else [b, a, d, c]
            loft(tile, [[(x, y, z - t) for x, y, z in quad] for t in (.18, 0)])
            edge.beam(b, c, .153)
            if ring is BIG:
                edge.beam(c, d, .195)
            if not web:
                count = int(Front(a, b).width / .25)
                for j in range(1, count):
                    t = j / count
                    low = tuple(l * (1 - t) + r * t for l, r in zip(a, b))
                    high = tuple(l * (1 - t) + r * t for l, r in zip(d, c))
                    tile.beam(low, high, .038)

    # Flat roof of the younger house with a long skylight and a setback stair head.
    wall = site.part("小巴公 · 楼梯间", "wtBrick")
    cap = site.part("小巴公 · 压顶", "jhTrim")
    glass = site.part("小巴公 · 采光天窗", "wtGlass")
    iron = site.part("小巴公 · 铁肋", "tvSteel")
    for ring in ([LEFT, RIGHT, B, A], WELL):
        for a, b in zip(ring, ring[1:] + ring[:1]):
            f = Front(a, b)
            f.box(cap, f.width / 2, 16.98, f.width, .27, .521)
            if not web:
                f.box(iron, f.width / 2, 17.25, f.width + .08, .365, .046)
    street = Front(A, LEFT)
    street.box(wall, 8.86, 18.16, 6.9, 3.7, 2.88, -7.2)
    street.box(cap, 8.86, 19.66, 7.16, 3.95, .15, -7.2)
    for x in (6.85, 8.88, 10.91):
        street.box(glass, x, 18.08, 1.16, .08, 1.94, -5.34)
    for u in (18.4, 21.7, 25, 28.3):
        street.box(iron, u, 17.13, 2.94, 1.1, .827, -10.7)
        street.box(cap, u, 17.56, 3.01, 1.16, .129, -10.7)
    street.box(wall, 24.3, 18.52, 12.8, 7.45, 3.65, -5.65)
    street.box(cap, 24.3, 20.41, 13.25, 7.9, .21, -5.65)
    for x in (-.3, -.1, .1, .3):
        street.box(glass, 24.3 + x * 12.8, 18.56, 1.1, .085, 2.02, -1.925)
    for i in range(2):
        u = 36.48 + i * 9.36
        street.box(glass, u, 17.02, 9.1, 5.5, .62, -5.75)
        for j in range(8):
            street.box(iron, u - 4.52 + j * 1.29, 17.34, .099, 5.68, .12, -5.75)
        for d in (-8.51, -5.75, -2.99):
            street.box(iron, u, 17.34, 9.21, .097, .12, d)


def balcony(web):
    bal = Repeat("小巴公 · 悬挑铁艺阳台")
    deck = bal.part("石板及牛腿", "paleGranite")
    rails = bal.part("锻铁栏杆", "ink")
    slab(deck, 0, -.395, 2.04, 1.25, -.23, 0)
    for side in (-1, 1):
        rails.box((.93 * side, -.5, .955), (.062, .94, .07))
        for y in (-.92, -.08):
            rails.box((.93 * side, y, .5), (.066, .071, 1))
        if not web:
            for i in range(1, 6):
                rails.box((.93 * side, -.12 - i * .126, .477), (.033, .039, .95))
            x = .776 * side
            _section(deck, x, 0, pi / 2, [(-.815, -.345), (-.48, -.495), (-.266, -.86),
                                         (.085, -.86), (.085, -.22), (-.815, -.22)], -.12, .12)
    rails.box((0, -.92, .955), (1.96, .081, .071))
    rails.box((0, -.92, .138), (1.9, .057, .047))
    n = 4 if web else 12
    for i in range(1, n):
        x = 1.86 * (i / n - .5)
        rails.box((x, -.918, .518), (.058 if web else .031, .037, .82))
    if not web:
        for i in range(6):
            x = 1.86 * ((i + .5) / 6 - .5)
            for k in range(9):
                def point(j):
                    a = tau * j / 9
                    return (x + .14 * cos(a), -.94, .52 + .294 * sin(a))

                rails.beam(point(k), point(k + 1), .019)
    return bal


def cupola(site, web, bal):
    origin = (0, TIP, 0)
    drum = site.part("转角 · 石鼓与檐盘", "paleGranite")
    brick = site.part("转角 · 红砖圆柱", "firedBrick")
    n = 24 if web else 64
    brick.cylinder(0, TIP, 5.28, 16.51, 3.26, n)
    drum.lathe([(3.31, .055), (3.31, 1.42), (3.25, 1.57), (3.25, 5.31), (3.44, 5.43)], origin, n)
    if not web:
        seams = site.part("转角 · 花岗石缝", "granite")
        for i in range(8):
            z = 1.49 + i * .512
            seams.cylinder(0, TIP, z, z + .041, 3.291, n)
    for z in (5.52, 13.27, 16.71):
        drum.lathe([(3.23, z - .35), (3.48, z - .21), (3.62, z - .16), (3.62, z + .06)], origin, n)
    drum.lathe([(3.15, 16.77), (3.15, 18.88), (3.43, 18.97), (3.43, 19.11)], origin, n)
    roof = Part("转角 · 金属穹顶与避雷针", "tvWhite", smooth_angle=45)
    profile = [(3.33, 19.11), (2.94, 19.38), (2.58, 19.91), (2.06, 20.59),
               (1.52, 20.96), (.75, 21.18), (.36, 21.36), (.14, 21.72)]
    roof.lathe(profile, origin, n)
    roof.lathe([(.128, 21.69), (.243, 21.82), (.244, 22), (.093, 22.13), (.04, 23.26)], origin, 12)
    roof.finish()
    ribs = site.part("转角 · 穹顶分肋", "granite")
    trim = site.part("转角 · 爱奥尼克壁柱", "paleGranite")
    for i in range(32):
        a = tau * i / 32
        drum.box((3.18 * sin(a), TIP - 3.18 * cos(a), 17.84), (.134, .245, 2.07), a)
        if i % 2 == 0:
            line = [(r * sin(a), TIP - r * cos(a), z) for r, z in profile]
            for lo, hi in zip(line, line[1:]):
                if not web:
                    ribs.beam(lo, hi, .063)
        if not web:
            for k in range(2):
                u = a + k * pi / 32
                drum.box((3.37 * sin(u), TIP - 3.37 * cos(u), 16.35), (.145, .361, .216), u)

    door = casement("转角 · 法式落地窗", web, 1.34, 2.68, frame="jhWindow", rows=(.61, .8),
                    sill=False)
    attic = casement("转角 · 顶层窗", web, 1.29, 2.59, frame="jhWindow", rows=(.32, .75))
    for i in (-1, 0, 1):
        a = i * pi / 3
        for z in (5.63, 9.61):
            pose = placement((3.26 * sin(a), TIP - 3.26 * cos(a), z), a)
            bal.poses.append(pose)
            door.poses.append(pose)
            trim.box((3.34 * sin(a), TIP - 3.34 * cos(a), z + 2.86), (1.75, .456, .258), a)
            trim.box((3.47 * sin(a), TIP - 3.47 * cos(a), z + 2.93), (.32, .356, .464), a)
        attic.poses.append(placement((3.26 * sin(a), TIP - 3.26 * cos(a), 13.63), a))
    for i in (-1, 1):
        a = i * pi / 6
        for w, z, h in ((.479, 9.35, 7.44), (.72, 6.03, 1), (.77, 6.55, .11),
                        (.623, 12.45, .31), (.83, 12.71, .17)):
            trim.box((3.3 * sin(a), TIP - 3.3 * cos(a), z), (w, .328, h), a)
    door.link()
    attic.link()

    stairs = site.part("转角 · 石阶", "granite")
    y = TIP - 3.23
    slab(stairs, 0, y - .31, 2.9, 1.6, .06, 1.52)
    flight(stairs, 0, y - 4.18, 2.88, 3.08, .055, 1.52, 9)
    for side in (-1, 1):
        x = side * 1.56
        _section(stairs, x, y, pi / 2, [(-4.23, .06), (.49, .06), (.49, 1.84),
                                       (-1, 1.84), (-4.23, .41)], -.15, .15)
    entry = casement("转角 · 门厅", web, 1.7, 3.18, frame="ink", rows=(.35, .76), trim=.23, sill=False)
    entry.poses.append(placement((0, y - .01, 1.53)))
    entry.link()
    hood = site.part("转角 · 雨篷", "steel")
    slab(hood, 0, y - .48, 2.67, 1.62, 4.95, 5.072)
    for x in (-1.21, 1.21):
        hood.beam((x, y - 1.18, 5.04), (x, y + .24, 5.52), .068)

def corner(site, front, web):
    # The main entrance on Lanling Road has an oval date tablet between the
    # raised brick piers rather than the circular turret of the other house.
    u = front.width / 2
    brick = site.part("兰陵路 · 砖壁柱", "wtBrick")
    stone = site.part("兰陵路 · 纪年匾", "jhGranite")
    iron = site.part("兰陵路 · 纪年数字", "shadow")
    for side in (-1, 1):
        at = u + 1.87 * side
        front.box(brick, at, 7.83, 1.032, .56, 13.5, .18)
        for z in (1.06, 5.16, 9.4, 13.38, 14.71):
            front.box(stone, at, z, 1.29, .737, .144, .214)
        if not web:
            for i in range(26):
                front.box(brick, at, 1.47 + i * .503, 1.084, .62, .384, .2)
    front.box(stone, u, 13.17, 3.32, .428, .178, .18)
    window = casement("兰陵路 · 楼梯竖窗", web, 1.43, 4.09, cols=2, rows=(.3, .67), trim=.106)
    window.poses.append(front.place(u, 6.27))
    window.link()
    xy = front.point(u, 0)
    shape = [(1.184 * cos(tau * i / 28), 12.03 + .739 * sin(tau * i / 28)) for i in range(28)]
    _section(stone, *xy[:2], front.angle, shape, -.258, .06)
    if not web:
        shape = [(1.05 * cos(tau * i / 32), 12.03 + .588 * sin(tau * i / 32)) for i in range(32)]
        for a, b in zip(shape, shape[1:] + shape[:1]):
            iron.beam(front.point(u + a[0], a[1], .265), front.point(u + b[0], b[1], .265), .035)
        for i, digit in enumerate("1910"):
            x = u + (i - 1.5) * .362
            for j in range(5 if digit == "9" else 4 if digit == "0" else 1):
                a, b = [((.116, -.169), (.116, .169)), ((-.116, -.169), (.116, -.169)),
                        ((.116, .169), (-.116, .169)), ((-.116, .169), (-.116, -.169 if digit == "0" else 0)),
                        ((-.116, 0), (.116, 0))][j]
                iron.beam(front.point(x + a[0], 12.04 + a[1], .27),
                          front.point(x + b[0], 12.04 + b[1], .27), .047)
    gate = casement("兰陵路 · 大巴公正门", web, 2.46, 3.79, rows=(.32, .73), cols=4, sill=False)
    gate.poses.append(front.place(u, 1.06))
    gate.link()
    for i in range(6):
        h = 1.06 - i * .158
        front.box(stone, u, h / 2, 3, .48, h, .198 + i * .35)


def fenestration(site, web, bal):
    fine = site.part("沿街 · 石檐带与窗间柱", "paleGranite")
    ashlar = site.part("沿街 · 券墙分缝", "granite")
    brick = site.part("大巴公 · 砖缝与角柱", "wtBrick")
    eave = site.part("大巴公 · 瓦檐", "qcSlate")
    pane = casement("小巴公 · 二三层", web, 1.24, 2.41, frame="jhWindow", trim=.077)
    arched = casement("洞庭街 · 连拱窗", web, 1.87, 2.71, rise=.75, cols=3, trim=.168)
    square = casement("沿街 · 成对木窗", web, 1.11, 2.5, frame="jhWindow", rows=(.42, .755))
    door = casement("沿街 · 阳台门", web, 1.27, 2.77, frame="jhWindow", rows=(.54, .8), sill=False)
    top = casement("沿街 · 顶层", web, 1.18, 1.94, rows=(.55,), frame="jhWindow")
    basement = casement("地下层 · 通气孔", web, 1.05, .48, sill=False, cols=3, rows=())
    passage = casement("鄱阳街 · 门洞", web, 2.79, 4.31, rise=1.34, cols=3, trim=.239, sill=False)
    inside = casement("内院 · 木窗", web, 1.12, 2.13, frame="jhWindow", sill=not web)
    # A denser rhythm with four projecting balcony groups on the left.
    streets = [(Front(A, LEFT), 22, "left"), (Front(RIGHT, B), 21, "right")]
    streets += [(Front(a, b), count, "large") for a, b, count in
                zip(BIG[1:], BIG[2:] + BIG[:1], (8, 5, 14, 5, 12))]
    for fi, (f, count, kind) in enumerate(streets):
        w = f.width
        large = kind == "large"
        if fi == 5:
            corner(site, f, web)
        strip = brick if large else fine
        f.box(eave if large else fine, w / 2, 16.594, w + .45, .865, .293)
        for z, d, h in ((1.1, .254, .126), (5.25, .553, .231), (13.21, .598, .264)):
            f.box(strip, w / 2, z, w + d / 2, d, h)
            if not web:
                f.box(fine, w / 2, z + h * .67, w + d / 2, d + .117, .072)
        if not web:
            for j in range(8 if not large else 24):
                z = 1.44 + j * .494
                f.box(brick if large else ashlar, w / 2, z, w + .09, .035, .034)
            if not large:
                for j in range(round(w / .417)):
                    f.box(fine, j * .417, 16.355, .182, .34, .17, .121)
        if fi == 5:
            for side in (-1, 1):
                x = w / 2 + side * 3.46
                for z in (1.58, 5.85):
                    square.poses.append(f.place(x, z))
                for z in (9.59, 13.37):
                    door.poses.append(f.place(x, z))
                    bal.poses.append(f.place(x, z, scale=(1.33, .8, 1)))
            top.poses.append(f.place(w / 2, 14.21, scale=(1, 1, .74)))
            continue
        pitch = (w - 1.01) / count
        for i in range(count):
            x = .505 + (i + .5) * pitch
            bow = kind == "left" and i in (1, 2, 8, 9, 10, 11, 18, 19, 20, 21)
            ledge = ((kind == "left" and i in (5, 14)) or (kind == "right" and i in (12, 16, 18))
                     or (large and i % 5 == 2))
            paired = (kind == "left" and not bow and not ledge) or (large and i % 4 == 1)
            archway = ((kind == "right" and i in (11, 17)) or (fi == 2 and i == 2))
            if archway:
                passage.poses.append(f.place(x, .07))
            else:
                basement.poses.append(f.place(x, .504))
                if bow or paired:
                    arched.poses.append(f.place(x, 1.89))
                else:
                    pane.poses.append(f.place(x, 1.96))
            for k, z in enumerate((5.64, 9.6)):
                if ledge:
                    door.poses.append(f.place(x, z))
                    bal.poses.append(f.place(x, z))
                elif paired:
                    for sign in (-1, 1):
                        square.poses.append(f.place(x + sign * .562, z + .34, scale=(.87, 1, 1)))
                elif bow and k:
                    arched.poses.append(f.place(x, z + .19))
                else:
                    pane.poses.append(f.place(x, z + .38))
            if (i > 0 and (i % (3 if large else 4) == 0 or (kind == "left" and i in (6, 13, 15, 18)))):
                f.box(strip, x - pitch / 2, 9.23, .356, .295, 7.83)
                if not web:
                    for j in (5.53, 12.82):
                        f.box(strip, x - pitch / 2, j, .485, .39, .27)
            top.poses.append(f.place(x, 13.87, scale=(1.36 if paired else 1, 1, 1)))
    for ring in (COURT, WELL):
        for a, b in zip(ring[1:] + ring[:1], ring):
            f = Front(a, b)
            n = max(1, round(f.width / 3.07))
            for i in range(n):
                for z in (1.94, 5.99, 9.99, 13.86):
                    inside.poses.append(f.place((i + .5) * f.width / n, z))
    for f in (Front(B, A), Front(*BIG[:2])):
        for i in range(12):
            for z in (2, 5.99, 9.99, 13.86):
                inside.poses.append(f.place(f.width * (i + .5) / 12, z))
    for item in (pane, arched, square, door, top, basement, passage, inside):
        item.link()


def build(web=False):
    site = Assembly("巴公房子")
    terrain("兰陵路 · 三角形地坪", [(-3.92, -59.14), (3.92, -59.14), (29.36, 43),
                               (20.02, 54.29), (-19.64, 55.79), (-29.59, 42.72)])
    room(site, [LEFT, RIGHT, B, WELL[1], WELL[0]], "小巴公 · 鄱阳街")
    room(site, [A, LEFT, WELL[0], WELL[2]], "小巴公 · 洞庭街")
    room(site, [B, A, WELL[2], WELL[1]], "小巴公 · 连廊")
    for i in range(len(BIG)):
        room(site, [BIG[i - 1], BIG[i], COURT[i], COURT[i - 1]], "大巴公", True)
    roofs(site, web)
    bal = balcony(web)
    cupola(site, web, bal)
    fenestration(site, web, bal)
    bal.link()
    return site.finish()
