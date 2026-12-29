"""汉口横滨正金银行大楼旧址 · Yanjiang Avenue is the -Y elevation.

Restore the missing side facing Nanjing Road and open the deep colonnades
in the Tripo mass. The clipped corner has its own entrance and stone stair.
"""
from math import cos, pi, sin, tau

from civic import _disc, _section
from gardens import Assembly, slab
from hankou_facades import Front, Repeat, casement, inset, ionic, terrain
from mesh import placement

REFERENCE = (49.7, -90, (-1.62, -6.12, -.4))
DIRECTION = (-.91, -1, .34)
SUN = (.49, .95, -1)
DETAILS = (
    ("corner", "南京路 · 转角石阶与花格门", (-16.91, -16.93, 8.81), (-.84, -.61, .038), 22.65),
    ("order", "沿江大道 · 双柱和檐托", (-2.61, -20.52, 14.98), (.46, -1, .18), 20.3),
)
PLAN = [(-14.7, -20.57), (9.45, -20.85), (19.11, 11.61), (-8.84, 20.85), (-19.11, -13.42)]
WALLS = [Front(a, b) for a, b in zip(PLAN, PLAN[1:] + PLAN[:1])]
RECESS = 2.47
LANDING = 2.32
BASE = 3.57
TOP = 14.47


def carcass(site, web):
    granite = site.part("行舍 · 石台", "granite")
    wall = site.part("行舍 · 麻石主体", "paleGranite")
    cap = site.part("行舍 · 檐盘、压顶", "jhGranite")
    deck = site.part("行舍 · 屋面", "deck")
    shadow = site.part("行舍 · 檐下阴线", "wtStone")
    granite.prism(PLAN, .05, LANDING - .16)
    wall.prism(inset(PLAN, RECESS), LANDING, 20.36)
    cap.prism(inset(PLAN, -.18), LANDING - .183, LANDING)
    for z0, z1, out, part in ((TOP, 15.474, .106, wall), (15.46, 15.715, .245, cap),
                               (15.708, 16.324, .131, wall), (16.31, 16.479, .998, shadow),
                               (16.47, 16.666, 1.09, cap), (16.666, 16.867, 1.22, wall),
                               (16.858, 17.172, .173, cap), (19.32, 20.29, .172, wall),
                               (20.277, 20.47, .392, cap), (20.46, 20.697, .322, shadow)):
        part.prism(inset(PLAN, -out), z0, z1)
    deck.prism(PLAN, 20.695, 20.719)

    # The east and rear elevations are solid with regular office openings.
    plain = casement("侧后 · 办公室窗", web, 1.66, 2.25, frame="jhWindow", rows=(.657,),
                      trim=.103, stone="jhGranite")
    for i in (1, 2):
        inner = inset(PLAN, RECESS)
        wall.prism([PLAN[i], PLAN[i + 1], inner[i + 1], inner[i]], LANDING, 20.32)
        f = WALLS[i]
        count = round(f.width / 3.66)
        for j in range(count):
            for z in (3.1, 7.73, 11.68, 17.183):
                plain.poses.append(f.place((j + .5) * f.width / count, z, scale=(1, 1, .92 if z > 17 else 1)))
        for z in (3.1, 7.22, 11.34):
            f.box(cap, f.width / 2, z, f.width, .345, .18)
    plain.link()
    outer, inner = inset(PLAN, -.04), inset(PLAN, .62)
    lip, back = inset(PLAN, -.113), inset(PLAN, .71)
    for i, f in enumerate(WALLS):
        span = f.width
        j = (i + 1) % len(PLAN)
        cap.prism([outer[i], outer[j], inner[j], inner[i]], 20.704, 21.367)
        wall.prism([lip[i], lip[j], back[j], back[i]], 21.358, 21.51)
        if i in (0, 3, 4):
            breadth = min(12.8, span * .741)
            for b, z in ((breadth, 21.729), (breadth * .661, 22.13), (breadth * .416, 22.541)):
                f.box(wall, span / 2, z, b, .612, .479, -.25)
                f.box(cap, span / 2, z + .218, b + .088, .756, .111, -.245)
            n = round(span / .929)
            for j in range(n):
                f.box(granite, (j + .5) * span / n, 16.061, .486, 1.083, .55, .474)
        if not web:
            for z in (.57, 1.14, 1.71, 14.94, 15.354, 19.883, 21.143):
                f.box(shadow, span / 2, z, span, .296 if z > TOP else .042, .032,
                      .045 if z > TOP else 0)

    # The renovation views show two transverse glazed ceiling panels.
    light = site.part("营业厅 · 采光玻璃", "tvGlass")
    iron = site.part("营业厅 · 天窗框", "tvSteel")
    for y in (-6.65, 3.34):
        x = y * .277
        slab(wall, x, y, 12.71, 7.88, 20.68, 20.989)
        slab(light, x, y, 12.38, 7.55, 20.981, 21.17)
        for j in range(9):
            slab(iron, x + (j - 4) * 1.53, y, .082, 7.55, 21.145, 21.248)
        for j in (-1, 0, 1):
            slab(iron, x, y + j * 2.41, 12.43, .068, 21.143, 21.223)


def grille(web):
    grid = Repeat("交叉花格")
    glass = grid.part("反光玻璃", "tvGlass")
    frame = grid.part("交叉铁窗", "ink")
    slab(glass, 0, -.021, 3, .112, 0, 1.38)
    for i in range(5):
        slab(frame, (i - 2) * .75, -.108, .066, .077, 0, 1.38)
    for z in (.022, .69, 1.358):
        slab(frame, 0, -.106, 3.12, .068, z - .037, z + .037)
    if not web:
        for col in range(4):
            x = .75 * col - 1.5
            for z in (.02, .69):
                for j in (0, 1):
                    frame.beam((x, -.114, z + .676 * j), (x + .75, -.114, z + .676 * (1 - j)), .048)
    return grid


def stairs(f, width, count, run, web):
    entrance = Repeat("入口 · 石阶与石栏")
    stair = entrance.part("花岗石踏步", "granite")
    wall = entrance.part("石栏", "paleGranite")
    trim = entrance.part("扶手", "jhGranite")
    for i in range(count):
        w = width + (count - i) * .047
        slab(stair, 0, (i + .5) * run / count - run, w, run / count, .053,
             LANDING * (i + 1) / count)
    for sign in (-1, 1):
        x = sign * (width / 2 + .26)
        _section(wall, x, 0, pi / 2, [(-run, .05), (.198, .05), (.198, LANDING + .693),
                                     (-.522, LANDING + .693), (-run, .972)], -.301, .301)
        trim.beam((x, -run, .973), (x, -.522, LANDING + .693), .681, .151)
        slab(wall, x, -run, .726, .731, .05, 1.05)
        slab(trim, x, -run, .788, .769, 1.05, 1.2)
        if not web:
            slab(trim, x, -.188, .69, .75, LANDING + .612, LANDING + .784)
    entrance.poses.append(f.place(f.width / 2, 0))
    entrance.link()


def doors(site, f, web):
    u = f.width / 2
    wood = site.part("转角与正门 · 木门", "qcScreen")
    stone = site.part("转角与正门 · 券框", "jhGranite")
    brass = site.part("转角与正门 · 黄铜门饰", "bronze")
    depth = -RECESS
    f.box(wood, u, LANDING + 1.362, 2.34, .187, 2.74, depth + .077)
    for sign in (-1, 1):
        x = u + sign * 1.338
        f.box(stone, x, LANDING + 1.741, .345, .483, 3.48, depth + .197)
        x = u + sign * .57
        if not web:
            for j in (-1, 1):
                f.box(wood, x + j * .486, LANDING + 1.36, .091, .14, 2.56, depth + .18)
                f.box(wood, x, LANDING + 1.36 + j * 1.204, .92, .14, .107, depth + .18)
            for i in range(24):
                a, b = tau * i / 24, tau * (i + 1) / 24
                z = LANDING + 1.603
                wood.beam(f.point(x + .362 * cos(a), z + .362 * sin(a), depth + .209),
                          f.point(x + .362 * cos(b), z + .362 * sin(b), depth + .209), .098)
        f.box(brass, u + sign * .127, LANDING + 1.112, .066, .097, .376, depth + .246)
    f.box(stone, u, LANDING + 3.556, 3.274, .638, .285, depth + .23)
    f.box(stone, u, LANDING + 3.791, 3.571, .824, .184, depth + .291)

def colonnades(site, web):
    wall = site.part("外廊 · 转角实墙", "paleGranite")
    base = site.part("外廊 · 柱础石台", "granite")
    pale = site.part("外廊 · 楣带与石刻", "jhGranite")
    iron = site.part("外廊 · 花栏", "ink")
    order = ionic("沿街 · 巨柱", web, TOP - BASE, .587, drums=True)
    grilles = grille(web)
    upper = casement("沿街 · 办公厅窗", web, 2.211, 2.841, frame="ink", cols=4, glass="tvGlass",
                      rows=(.686,), trim=.195, stone="stone")
    doorway = casement("沿街 · 落地窗", web, 2.2, 3.147, frame="ink", cols=3, glass="tvGlass",
                        trim=.14, stone="stone")
    basement = casement("沿街 · 地下窗", web, 1.343, .949, cols=5, rows=(), frame="ink", trim=.192,
                         stone="wtStone", sill=False)
    inner = inset(PLAN, RECESS)
    for i, bays, border in ((0, 3, 3.962), (3, 5, 4.507), (4, 1, 1.451)):
        f = WALLS[i]
        w = f.width
        corner = i == 4
        for sign in (-1, 1):
            x = border if sign < 0 else w - border
            outer = PLAN[i] if sign < 0 else PLAN[(i + 1) % 5]
            aft = inner[i] if sign < 0 else inner[(i + 1) % 5]
            wall.prism([outer, f.point(x, 0)[:2], f.point(x, 0, -RECESS)[:2], aft], LANDING, 19.41)
            u = x + sign * border / 2
            for z in (BASE, TOP - .22, TOP + .34):
                f.box(pale, u, z, border + .097, .356, .275)
            if not corner:
                for side in (-1, 1):
                    f.box(base, u + side * border * .339, 8.991, .073, .151, 8.68)
                    f.box(base, u, 8.991 + side * 4.34, border * .69, .148, .076)
                f.box(pale, u, 18.149, border * .727, .221, 1.433)
                if not web:
                    for j in range(14):
                        f.box(base, u, 4.076 + j * .706, border, .015, .021)
        # On both long sides, pairs between neighbouring bays sit on a
        # continuous low platform. The two entrances break that platform.
        margin = border + .683
        pitch = (w - margin * 2) / bays
        for j in range(bays + 1):
            positions = (0,) if j in (0, bays) else (-.741, .741)
            for dx in positions:
                x = margin + j * pitch + dx
                order.poses.append(f.place(x, BASE, -.416))
                f.box(base, x, (BASE + LANDING) / 2, 1.533, 1.562, BASE - LANDING, -.387)
                f.box(pale, x, BASE - .11, 1.651, 1.729, .23, -.387)
                f.box(wall, x, 18.233, .754, 1.846, 2.276, -.722)
                f.box(pale, x, 18.978, .89, .86, .804, -.039)
                f.box(base, x, 18.799, .441, .39, .513, .321)
                if not web:
                    for s in (-1, 1):
                        f.box(pale, x + .40 * s, 18.033, .13, .466, 1.64, .131)
                    x1, y1, _ = f.point(x, 0, .48)
                    _disc(pale, (x1, y1, f.angle), 0, 18.731, .185, -.108, .018, 16)
        for j in range(bays):
            x = margin + (j + .5) * pitch
            gate = i != 3 and j == bays // 2
            upper.poses.append(f.place(x, 10.677, -RECESS))
            grilles.poses.append(f.place(x, 17.429, -.92, (1, 1, 1.138)))
            f.box(pale, x, 17.294, 3.356, 1.972, .339, -1.539)
            f.box(pale, x, 19.172, 3.356, 1.981, .425, -1.539)
            grilles.poses.append(f.place(x, 6.492, -RECESS, (.733, 1, .92)))
            f.box(pale, x, 9.109, 2.289, .183, 1.709, .077 - RECESS)
            if not web:
                for j1 in (-1, 1):
                    f.box(wall, x + j1 * .936, 9.109, .082, .154, 1.297, .154 - RECESS)
                    f.box(wall, x, 9.109 + j1 * .648, 1.945, .154, .082, .154 - RECESS)
            for sign in (-1, 1):
                f.box(wall, x + sign * 1.483, 9.822, .434, .408, 8.893, .171 - RECESS)
            if gate:
                doors(site, f, web)
                grilles.poses.append(f.place(x, 5.05, -RECESS, (.743, 1, .616)))
                stairs(f, 4.754 if corner else 3.59, 12, 4.13 if corner else 3.633, web)
            else:
                doorway.poses.append(f.place(x, 3.091, -RECESS))
                basement.poses.append(f.place(x, .649))
                f.box(wall, x, 2.911, pitch + .062, .583, 1.177, -.12)
                f.box(pale, x, BASE - .145, pitch + .173, .657, .18, -.067)
                f.box(iron, x, BASE + .688, 2.46, .088, .081, -.14)
                for j1 in range(-2 if web else -6, 3 if web else 7):
                    f.box(iron, x + j1 * (.59 if web else .195), BASE + .285, .054, .072, .806, -.14)
        if not web:
            for j in range(round(w / .541)):
                u = .28 + j * .541
                f.box(pale, u, 14.916, .341, .274, .351, .065)
    for item in (order, upper, doorway, grilles, basement):
        item.link()


def lions(site, web):
    # Small dark bronze lions now flank the river stair. In the map mesh
    # retain their seated profile without the individual mane curls.
    sculpture = Repeat("江岸入口 · 铜狮")
    fur = sculpture.part("鬃毛与前爪", "ink")
    body = sculpture.part("狮身", "plaqueInk")
    base = sculpture.part("石座", "granite")
    slab(base, 0, 0, 1.228, 1.554, .055, .935)
    slab(base, 0, 0, 1.329, 1.65, .931, 1.077)
    n = 8 if web else 16
    body.lathe([(.403, 1.075), (.469, 1.246), (.349, 1.551), (.399, 1.899),
                (.285, 2.138)], (0, .093, 0), n)
    body.lathe([(.208, 1.929), (.455, 2.132), (.424, 2.54), (.25, 2.724),
                (.043, 2.742)], (0, -.084, 0), n)
    fur.lathe([(.177, 2.089), (.242, 2.225), (.215, 2.395), (.089, 2.445)], (0, -.474, 0), n)
    for sign in (-1, 1):
        x = sign * .256
        body.beam((x, -.318, 1.875), (x, -.515, 1.243), .19)
        fur.cylinder(x, -.556, 1.079, 1.253, .167, n)
        if not web:
            fur.lathe([(.096, 2.55), (.108, 2.683), (.034, 2.75)], (x, -.11, 0), 8)
            for j in range(7):
                a = (.5 + j / 6) * pi
                center = (.418 * sign, -.087 + .213 * cos(a), 2.183 + .422 * sin(a))
                fur.lathe([(.043, -.131), (.147, -.011), (.101, .117), (0, .167)], center, 8)
    for sign in (-1, 1):
        f = WALLS[0]
        sculpture.poses.append(f.place(f.width / 2 + sign * 3.164, 0, 3.3))
    sculpture.link()


def build(web=False):
    site = Assembly("横滨正金银行旧址")
    terrain("南京路 · 街角铺地", [(-22.93, -15.667), (-16.723, -25.91), (10.38, -25.945),
                            (20.744, 12.611), (-9.77, 22.509), (-20.627, -13.773)])
    carcass(site, web)
    colonnades(site, web)
    lions(site, web)
    river = WALLS[0]
    x, y, _ = river.point(river.width / 2, 0, -.83)
    site.part("江岸入口 · 旗杆", "tvSteel").cylinder(x, y, 20.71, 27.02, .068, 8)
    emblem = site.part("江岸入口 · 顶饰", "tvRed")
    star = []
    for i in range(10):
        r = .681 if i % 2 == 0 else .282
        star.append((r * cos(pi / 2 + i * pi / 5), 22.146 + r * sin(pi / 2 + i * pi / 5)))
    _section(emblem, x, y, river.angle, star, -1.084, -.851)
    return site.finish()
