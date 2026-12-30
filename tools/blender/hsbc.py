"""汉口汇丰银行大楼旧址 · The five-part river facade faces -Y.

Ten Ionic columns, six square piers and three fifteen-step entrances follow
the Wuhan Municipal Archives description. The Tripo front is registered by
its centre bay; the two splayed office ranges follow OSM way 767972188.
"""
from math import cos, pi, sin, tau

from civic import _disc, _section, _stairs
from gardens import Assembly, slab
from hankou_facades import Front, Repeat, casement, ionic, terrain
from mesh import placement

REFERENCE = (106.5, 90, (8.62, -16.19, -.19))
DIRECTION = (.47, -1, .293)
DETAILS = (
    ("portal", "主入口 · 爱奥尼柱头与玻璃拱窗", (-4.64, -19, 14.6), (.21, -1, .12), 29.1),
    ("gallery", "通廊 · 花栏与石雕", (7, -17.8, 9.96), (.48, -1, .03), 16.4),
)
X, Y = -4.64, -19.54
W = 64.16
LOW = 2.17
DECK = 8.46
CAP = 13.53


def plan(site, web):
    # Each wing adjoins the back of the banking halls, leaving daylight in
    # the central court. Qingdao Road meets Yanjiang Avenue at an acute angle.
    west = [(-39.64, -14.07), (-19.39, -.57), (-15, 15.8), (-29.07, 20.04)]
    east = [(21.18, -.57), (27.44, Y), (39.64, 15.27), (21.53, 20.37),
            (18.92, 9.33), (22.75, 8.07)]
    # The west return closes the two angled bays back to the outer pier.
    # Carry that face down to the vents instead of stopping at the rear
    # line of the recessed colonnade.
    corner = (X - W / 2, Y)
    pier = X - 31.216
    main = [corner, (pier, Y), (pier, Y + 3.98), (26.126, Y + 3.98),
            (21.18, -.57), west[1], west[0]]
    base = site.part("行舍 · 花岗岩基座", "granite")
    wall = site.part("主楼 · 银行大厅", "paleGranite")
    office = site.part("附楼 · 办公室", "stone")
    trim = site.part("行舍 · 平屋面与腰带", "jhGranite")
    gravel = site.part("行舍 · 屋面", "deck")
    for part, outline, height in ((wall, main, 19.84), (office, west, 20.59), (office, east, 20.59)):
        base.prism(outline, .018, LOW)
        part.prism(outline, LOW, height - .42)
        trim.prism(outline, height - .42, height)
        gravel.prism(outline, height, height + .076)
    # The slanted connecting wall and the four-storey side office facades.
    windows = casement("附楼 · 方窗", web, 1.72, 2.8, rows=(.49, .78), frame="tvSteel", glass="jhWindow",
                       trim=.104, stone="jhGranite")
    vent = casement("行舍 · 地下层", web, 1.34, .86, rows=(), cols=4, sill=False)
    ring = [corner, (27.44, Y), *east[2:], (21.18, -.57), *west[1:], west[0]]
    for i, (a, b) in enumerate(zip(ring[1:], ring[2:] + ring[:1])):
        f = Front(a, b)
        height = 19.84 if i in (5, 9) else 20.59
        for z, w, h in ((LOW, .58, .32), (6.75, .29, .149), (11.23, .44, .264),
                        (15.47, .71, .38), (height - .345, .8, .44), (height + .252, .4, .5)):
            f.box(trim, f.width / 2, z, f.width + .18, w, h)
        n = max(1, round(f.width / 3.58))
        for j in range(n):
            u = (j + .5) * f.width / n
            if i == 0 and j == 0:
                continue
            vent.poses.append(f.place(u, .52))
            for z in (2.86, 7.38, 11.94, 16.35):
                windows.poses.append(f.place(u, z))
        if n > 2:
            for u in (.597, f.width - .597):
                f.box(trim, u, 10.96, .98, .35, 17.52)
        if not web:
            for j in range(25):
                f.box(base, f.width / 2, 2.7 + j * .676, f.width, .042, .027)
    # Qingdao Road's first returned bay is wider, with two stone oculi.
    side = Front(ring[1], ring[2])
    iron = site.part("青岛路 · 石圈铁窗", "deepGlass")
    for u in (4.391, 6.58):
        x, y, _ = side.point(u, 0)
        _disc(trim, (x, y, side.angle), 0, 15.21, .592, -.49, 0, 16)
        _disc(iron, (x, y, side.angle), 0, 15.21, .398, -.512, -.48, 16)
    side.box(trim, 2.26, 10.91, 3.51, .387, 17.48)
    for u in (1.3, 3.66):
        side.box(trim, u, 10.92, .354, .61, 17.68)
    for z in (3.21, 8.25, 13.43, 19.67):
        side.box(trim, 2.25, z, 3.634, .754, .275)
    side.box(office, 9.11, 21.16, 4.312, 5.31, 3.29, -2.57)
    side.box(trim, 9.11, 22.858, 4.65, 5.62, .279, -2.56)
    side.box(trim, 9.11, 23.167, 2.202, 5.42, .36, -2.57)
    windows.poses.append(side.place(9.11, 20.842, .102, (.81, 1, .537)))
    windows.link()
    vent.link()

    # Low glazed roof lanterns for the two banking halls.
    glass = site.part("营业厅 · 玻璃采光顶", "tvGlass")
    steel = site.part("营业厅 · 采光顶分肋", "steel")
    for side in (-1, 1):
        x = X + side * 14.47
        slab(trim, x, -8.72, 12.36, 7.63, 19.84, 20.32)
        slab(glass, x, -8.72, 11.93, 7.17, 20.28, 20.59)
        for k in range(9):
            slab(steel, x + (k - 4) * 1.485, -8.72, .121, 7.23, 20.47, 20.66)
        slab(steel, x, -8.72, 12.03, .108, 20.51, 20.66)
        x = -26.64 if side < 0 else 29.76
        slab(office, x, 7.85, 5.93, 8.61, 20.45, 22.49)
        slab(trim, x, 7.85, 6.32, 9, 22.48, 22.76)


def tablet(web):
    ornament = Repeat("雕饰 · 花卉垂带")
    stone = ornament.part("立面浮雕", "jhGranite")
    # Keep the carved face fixed. Bed the tablet into the recessed wall and
    # leave a joint even on the central bay's closely spaced vertical strips.
    slab(stone, 0, .009, .867, .31, -.49, .49)
    if not web:
        for x in (-.407, .407):
            slab(stone, x, -.161, .08, .117, -.49, .49)
        for j in range(8):
            a = j * tau / 8
            p, q = cos(a), sin(a)
            stone.beam((p * .06, -.27, q * .06), (p * .327, -.172, q * .327), .132, .174)
        _disc(stone, (0, 0, 0), 0, 0, .124, -.35, -.217, 12)
        for j in (-1, 1):
            stone.beam((0, -.18, -.324), (.324 * j, -.18, -.44), .104)
    return ornament


def gallery(site, web, ornament):
    stone = site.part("柱廊 · 檐架与混凝土楼板", "paleGranite")
    trim = site.part("柱廊 · 压顶与檐托", "jhGranite")
    plinth = site.part("柱廊 · 台阶", "granite")
    rail = site.part("柱廊 · 石栏", "stone")
    balustrade = Repeat("柱廊 · 透空花栏")
    lattice = balustrade.part("菱形石花", "jhGranite")
    slab(plinth, X, Y + 1.42, W + .25, 5.36, 0, LOW)
    slab(trim, X, Y - 1.241, W + .28, .232, 2.061, LOW)
    vents = site.part("沿江面 · 半地下窗", "jhWindow")
    for sign in (-1, 1):
        for j in range(5):
            slab(vents, X + sign * (5.78 + j * 4.08), Y - 1.238, 1.62, .108, .722, 1.497)
    slab(stone, X, Y + 2.69, W, 2.96, DECK - .375, DECK)
    slab(trim, X, Y + 1.22, W + .04, .484, DECK - .238, DECK + .036)
    for z, d, h in ((CAP + .29, 5.5, .59), (14.61, 5.83, 1.1), (15.27, 6.24, .25),
                    (15.55, 6.57, .28)):
        slab(stone, X, Y + 1.754, W + .36, d, z - h / 2, z + h / 2)
    for z in (DECK + .101, DECK + 1):
        slab(rail, X, Y + 1.34, W, .287, z - .097, z + .097)
    for i in range(63):
        balustrade.poses.append(placement((X + (i - 31) * 1.01, Y + 1.34, DECK + .53)))
    diamond = [(-.423, 0), (0, -.36), (.423, 0), (0, .36)]
    for a, b in zip(diamond, diamond[1:] + diamond[:1]):
        lattice.beam((a[0], 0, a[1]), (b[0], 0, b[1]), .15, .115)
    balustrade.link()
    for i in range(19):
        slab(trim, X + (i - 9) * 3.512, Y + 1.34, .36, .39, DECK, DECK + 1.11)
    if not web:
        for i in range(89):
            slab(trim, X + (i - 44) * .722, Y - 1.072, .321, .743, 14.91, 15.24)
    gates = casement("营业厅 · 三道大门", web, 3.087, 4.39, rows=(.77,), frame="timber", cols=3,
                      stone="jhGranite", trim=.29, sill=False)
    back = casement("营业厅 · 高窗", web, 2.83, 4.12, cols=3, rows=(.41, .77), frame="jhWindow",
                    trim=.13)
    upper = casement("营业厅 · 廊窗", web, 2.96, 3.39, cols=3, rows=(.68,), frame="granite")
    cols = ionic("沿江大道 · 十根爱奥尼圆柱", web, CAP - LOW, .633)
    for x in (X, X - 26.52, X + 26.52):
        _stairs(plinth, x, Y - 1.22, 4.02, LOW, 4.37, 15)
        for sign in (-1, 1):
            u = x + sign * 2.4
            _section(stone, u, Y, pi / 2, [(-5.59, .061), (-1.16, .061), (-1.16, 2.48),
                                           (-1.66, 2.48), (-5.59, .476)], -.31, .31)
        gates.poses.append(placement((x, Y + 3.98, LOW)))
        ornament.poses.append(placement((x, Y + 1.18, DECK + .737), scale=(1.62, 1, 1.57)))
        upper.poses.append(placement((x, Y + 3.98, DECK + .687)))
    for side in (-1, 1):
        for pos in (2.62, 11.04, 16.19, 24.1, 28.94):
            x = X + side * pos
            cols.poses.append(placement((x, Y, LOW)))
            slab(plinth, x, Y, 1.875, 1.885, 1.876, LOW)
        for pos in (5.052, 21.55, 31.216):
            x = X + side * pos
            slab(stone, x, Y, 1.796, 1.726, LOW, CAP)
            for z, w, h in ((2.26, 2.052, .32), (2.81, 1.95, .76), (3.27, 2.116, .19),
                            (12.69, 1.986, .207), (13.16, 2.176, .74)):
                slab(trim, x, Y, w, w, z - h / 2, z + h / 2)
            for k in range(3):
                ornament.poses.append(placement((x, Y - .856, 12 - 1.048 * k)))
            if not web:
                for j in (-1, 1):
                    slab(trim, x + .644 * j, Y - .89, .089, .14, 3.37, 12.6)
                for k in range(8):
                    slab(plinth, x, Y - .872, 1.787, .035, 3.61 + k * .704, 3.632 + k * .704)
        for u in (5.34, 9.44, 13.54, 17.64, 21.74, 29.54):
            x = X + side * u
            scale = (.733 if u > 29 else 1, 1, 1)
            back.poses.append(placement((x, Y + 3.98, LOW + .868), scale=scale))
            upper.poses.append(placement((x, Y + 3.98, DECK + .687), scale=scale))
    for item in (cols, back, gates, upper):
        item.link()

def attic(site, web, ornament):
    wall = site.part("顶层 · 五段石墙", "paleGranite")
    trim = site.part("顶层 · 束柱与花饰", "jhGranite")
    bars = site.part("顶层 · 铁格", "jhWindow")
    glass = casement("顶层 · 条窗", web, .97, 2.864, cols=2, rows=(.315, .64), frame="jhWindow")
    shade = casement("顶层 · 柱后窗", web, 1.129, 2.339, rows=(.657,), frame="ink")
    slab(wall, X, Y + 3.12, W, 3.11, 15.67, 19.74)
    slab(trim, X, Y + 1.62, W + .33, 3.91, 18.91, 19.82)
    slab(trim, X, Y + 1.53, W + .49, 4.07, 19.82, 20.07)
    slab(wall, X, Y + 1.62, W + .34, 3.88, 20.07, 20.51)
    for j in (-1, 1):
        x = X + j * 26.49
        slab(wall, x, Y + 1.75, 11.17, 5.84, 15.68, 20.7)
        slab(trim, x, Y + 1.66, 11.392, 5.92, 19.73, 19.97)
        slab(trim, x, Y + 1.66, 11.304, 6.24, 20.69, 20.981)
        slab(trim, x, Y + 1.66, 11.5, 6.42, 15.77, 16.012)
        for k in range(7):
            u = X + j * (6.374 + k * 2.32)
            slab(trim, u, Y + .729, .635, 2.05, 15.68, 18.92)
            if k < 6:
                shade.poses.append(placement((u + j * 1.16, Y + 1.565, 15.939)))
        for k in range(-2, 3):
            glass.poses.append(placement((x + 1.147 * k, Y - 1.17, 16.29)))
        for sign in (-1, 1):
            u = x + sign * 3.36
            slab(trim, u, Y - 1.246, .641, .389, 15.86, 19.92)
            slab(trim, x + sign * 5.03, Y - 1.246, .89, .389, 15.86, 19.92)
            for k in range(3):
                ornament.poses.append(placement((u, Y - 1.409, 16.84 + k * 1.074)))
            slab(trim, u, Y - 1.38, 1, .564, 19.52, 19.813)
            if not web:
                for k in range(5):
                    slab(trim, x + sign * 4.345, Y - 1.193, .702, .105, 16 + k * .7, 16.044 + k * .7)
        if j > 0:  # The west side already has the angled bays in plan().
            for k in range(2):
                glass.poses.append(placement((x + 5.59, Y + .52 + 1.49 * k, 16.24), pi / 2))
    glass.link()
    shade.link()

    # Stepped central pavilion with a deeply recessed arched window and high cartouche.
    y = Y - 1.384
    slab(wall, X, y + 3.19, 11.74, 6.38, 15.68, 20.83)
    slab(trim, X, y + 3.09, 11.93, 6.793, 15.71, 16.04)
    for w, z0, z1 in ((11.65, 20.83, 21.51), (9.85, 21.51, 22.46),
                      (7.62, 22.46, 23.69), (5.816, 23.69, 24.81), (5.139, 24.81, 25.5)):
        slab(wall, X, y + 3.16, w, 5.82, z0, z1)
        slab(trim, X, y + 3.16, w + .324, 6.23, z1, z1 + .204)
    central = casement("中央阁楼 · 拱窗", web, 4.01, 4.206, rise=1.17, cols=6, rows=(.27, .535, .82),
                       frame="jhWindow", trim=.28, glass="deepGlass", stone="jhGranite")
    central.poses.append(placement((X, y, 16.34)))
    central.link()
    for k in (-1, 1):
        for off, h, w in ((2.621, 4.67, .341), (3.45, 5.72, .714), (5.53, 5.21, .507)):
            x = X + k * off
            slab(trim, x, y - .131, w, .455, 16.04, 16.04 + h)
            slab(trim, x, y - .252, w * 1.52, .58, 15.966 + h, 16.264 + h)
        for i in range(3):
            ornament.poses.append(placement((X + 4.63 * k, y - .136, 16.966 + i * .996)))
        for off in (2.05, 3.44):
            slab(trim, X + k * off, y - .042, .697, .727, 21.19, 23.692)
            slab(trim, X + k * off, y - .066, 1, .848, 23.477, 23.803)
        u = X + k * 2.721
        trim.beam((X, y - .245, 21.297), (u, y - .245, 20.297), .42, .287)
        trim.beam((u, y - .245, 20.297), (X + k * 5.94, y - .245, 20.297), .42, .287)
    slab(trim, X, y - .276, .544, .69, 20.26, 21.619)
    _disc(wall, (X, y, 0), 0, 23.04, 1.398, -.456, .589, 24)
    _disc(trim, (X, y, 0), 0, 23.04, 1.119, -.537, -.422, 24)
    if not web:
        for i in range(24):
            a = tau * i / 24
            trim.beam((X + 1.103 * cos(a), y - .469, 23.04 + 1.103 * sin(a)),
                      (X + 1.326 * cos(a), y - .431, 23.04 + 1.326 * sin(a)), .091)
        ornament.poses.append(placement((X, y - .53, 23.04), scale=(1.416, .876, 1.26)))
    trim.cylinder(X, y + 1.34, 25.52, 26.23, .437, 12)
    bars.cylinder(X, y + 1.34, 26.02, 30.89, .057, 8)


def build(web=False):
    site = Assembly("汉口汇丰银行旧址")
    terrain("沿江大道 · 石坪", [(-37.92, -25.8), (27.97, -25.8), (40.7, 15.82), (20.85, 21.49),
                            (17.76, 8.71), (20.83, 7.46), (20.28, .22), (-18.2, .22),
                            (-13.86, 16.36), (-29.71, 21.03), (-40.74, -13.87)])
    plan(site, web)
    ornament = tablet(web)
    gallery(site, web, ornament)
    attic(site, web, ornament)
    ornament.link()
    return site.finish()
