"""古德寺 · 圆通宝殿。以 35 m 殿基、25 m 外高与修缮立面约束拱廊和九塔。

The multiview reconstruction included the apartments on each side. Register
its portal and front cornice, excluding the detached context and foreground
plants. The side photograph is strongly foreshortened: use the square survey
footprint for depth and the high view for the inner cluster, not a stretched
copy of the two visible towers on the raw central ridge.
"""
from math import cos, pi, sin, tau

from gardens import Assembly, flight, loft, slab
from mesh import Part, placement
from tower import raised_inscription

REFERENCE = (51.0, -84.0, (0.15, -1.63, -2.28))
DIRECTION = (-.49, -1, .325)
SUN = (.91, .67, -.945)
BACKDROP = (.856, .799, .69, 1)
EXPOSURE = -.245
DETAILS = (
    ("porch", "圆通宝殿 · 双层门楣与尖拱窗", (0, -16.4, 7.9), (-.18, -1, .05), 26.7),
    ("crown", "屋顶 · 四隅与中央五塔", (0, 0, 14.1), (.14, -1, 1.94), 49),
    ("rose", "北面 · 花窗与外廊", (-16.6, 4.17, 8.3), (-1, -.31, .028), 12.8),
    ("vane", "中塔 · 风向标与四瓣铁花", (0, 0, 23.87), (.134, -1, .03), 4.22),
)
HALF = 16.42
BAY = 3.585
PAVING = .74
EAVE = 10.97


def wall(part, outline, y, depth):
    """Closed, outward-facing relief on a wall in the X/Z plane."""
    n = len(outline)
    if sum(a * d - b * c for (a, b), (c, d) in zip(outline, outline[1:] + outline[:1])) < 0:
        outline = outline[::-1]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    faces += [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    part.solid([(x, dy, z) for dy in (y, y + depth) for x, z in outline], faces)


def ring(part, x, y, z, r, w, n, depth=None):
    """Concentric moulding with an open centre. Front face at y."""
    depth = depth or w * .82
    v = [(x + rad * cos(i * tau / n), dy, z + rad * sin(i * tau / n))
         for dy, rad in ((y, r), (y, r + w), (y + depth, r + w), (y + depth, r))
         for i in range(n)]
    faces = []
    for j in range(4):
        for i in range(n):
            a, b, k = j * n, (j + 1) % 4 * n, (i + 1) % n
            faces.append((a + i, b + i, b + k, a + k))
    part.solid(v, faces)


def disc(part, x, y, z, r, n=20):
    wall(part, [(x + r * cos(i * tau / n), z + r * sin(i * tau / n)) for i in range(n)], y, .082)


def rose(frame, fret, dark, x, y, z, r, web, lobes=8):
    n = 16 if web else 40
    disc(dark, x, y - .026, z, r * 1.016, n)
    ring(frame, x, y - .15, z, r, r * .135, n, .16)
    ring(fret, x, y - .067, z, r * .289, r * .055, n, .056)
    if not web:
        ring(frame, x, y - .091, z, r * 1.144, r * .051, n, .15)
        ring(fret, x, y - .061, z, r * .918, r * .05, n, .051)
    for i in range(lobes):
        t = tau * i / lobes
        dx, dz = r * cos(t), r * sin(t)
        if web:
            fret.beam((x + dx * .315, y - .038, z + dz * .315),
                      (x + dx, y - .038, z + dz), r * .068)
        else:
            ring(fret, x + dx * .636, y - .067, z + dz * .636, .215 * r, r * .047, 14,
                 max(.018, r * .047 * .82))
            for a, b in ((.30, .425), (.885, 1.02)):
                fret.beam((x + a * dx, y - .052, z + a * dz),
                          (x + b * dx, y - .052, z + b * dz), r * .043)


def arc(x, z, radius, rise, steps):
    # A pair of ogival segments meeting at an unsmoothed apex.
    left = [(x - radius * (1 - (i / steps) ** 1.9), z + rise * (i / steps))
            for i in range(steps + 1)]
    return left + [(2 * x - u, v) for u, v in left[-2::-1]]


def rim(part, line, y, h, d):
    # Keep one quad per bend. An n-gon across the whole moulding can place
    # a diagonal on a third vertex at the shoulders of the porch.
    if line[0][0] > line[-1][0]:
        line = line[::-1]
    loft(part, [[(x, y, z), (x, y + d, z), (x, y + d, z + h), (x, y, z + h)]
                for x, z in line])


def repeat(site, places):
    for p in site.parts.values():
        p.instance(places)


def face(side, x, y=-HALF):
    a = side * pi * .5
    return placement((cos(a) * x - sin(a) * y, sin(a) * x + cos(a) * y, 0), a)


def bays(web):
    shop = Assembly("外廊")
    body = shop.part("券墙与檐", "stone")
    trim = shop.part("拱线与窗套", "jhTrim")
    sill = shop.part("柱与花饰", "jhGranite")
    shade = shop.part("雕花窗心", "wtStone")
    dark = shop.part("花窗深处", "ink")
    # A large pointed opening accompanied by two much narrower openings,
    # with freestanding posts. Their dark reveals must remain open at corners.
    spans = ((-1.162, .327, 1.01), (0, .687, 1.536), (1.162, .327, 1.01))
    for i, (x, r, rise) in enumerate(spans):
        zs = 4.78
        lo, hi = ((-BAY / 2, -.74), (-.74, .74), (.74, BAY / 2))[i]
        arch = arc(x, zs, r, rise, 3 if web else 8)
        wall(body, [(lo, zs)] + arch + [(hi, zs), (hi, 10.56), (lo, 10.56)], 0, .615)
        rim(trim, arch, -.085, .12, .123)
        if not web:
            rim(sill, arch, -.043, .227, .072)
    for x in (-.764, .764):
        sill.cylinder(x, .181, 1.09, 4.66, .101, 8 if web else 14)
        slab(sill, x, .181, .272, .30, PAVING, 1.17)
        slab(trim, x, .181, .284, .36, 4.59, 4.81)
        if not web:
            for z in (1.17, 4.43, 4.52):
                sill.cylinder(x, .181, z, z + .072, .148, 12)
    for sign in (-1, 1):
        x = sign * (BAY / 2 - .15)
        slab(body, x, .30, .30, .62, PAVING, 4.83)
        slab(sill, sign * (BAY / 2 - .078), .095, .155, .40, PAVING, 10.3)
        slab(trim, sign * (BAY / 2 - .11), .08, .22, .565, 10.16, 10.5)
        if not web:
            slab(shade, x, -.058, .066, .04, 1.13, 9.98)
            for k in range(3):
                slab(trim, x, .17, .295, .562 - k * .046, 1.03 - .13 * k, 1.135 - .13 * k)
            ring(sill, x, -.18, 9.921, .069, .048, 10, .17)
    rose(trim, shade, dark, 0, 0, 8.79, .84, web)
    for x in (-.736, .736):
        if not web:
            rose(sill, trim, shade, x, 0, 6.992, .475, False, 6)
        else:
            disc(shade, x, -.04, 6.992, .49, 10)
            ring(trim, x, -.11, 6.992, .457, .096, 10)
    if not web:
        for j in range(9):
            slab(trim, (j - 4) * (BAY / 9), -.058, .245, .20, 10.155, 10.417)
    stations = [face(side, i * BAY) for side in range(4) for i in range(-4, 5)
                if abs(i) > 1 or (side % 2 and i)]
    repeat(shop, stations)


def window_pair(s, x, web):
    frame = s.part("尖券长窗 · 线脚", "jhTrim")
    glass = s.part("尖券长窗 · 深棂", "deepGlass")
    bars = s.part("尖券长窗 · 窗格", "wtSash")
    for dx in (-.48, .48):
        px = x + dx
        curve = arc(px, 8.44, .401, .888, 4 if web else 8)
        wall(glass, [(px - .401, 3.66)] + curve + [(px + .401, 3.66)], -.045, .1)
        rim(frame, curve, -.136, .13, .15)
        for sign in (-1, 1):
            slab(frame, px + sign * .455, -.065, .105, .138, 3.65, 8.45)
        if not web:
            for i in range(1, 8):
                slab(bars, px, -.072, .806, .071, 3.65 + i * .59, 3.689 + i * .59)
            slab(bars, px, -.069, .046, .065, 3.65, 9.19)
    rose(frame, bars, glass, x, -.037, 9.74, .397, web, 6)
    rim(frame, arc(x, 8.95, 1.155, 1.82, 5), -.14, .17, .16)


def centre_bays(web):
    # The side doors pass through the ambulatory. The west front has the
    # deeper double ogee porch. Leave the east opening shallow.
    for side in (1, 3):
        s = Assembly("侧门")
        body = s.part("拱券", "stone")
        edge = s.part("边饰", "jhTrim")
        path = arc(0, 4.4, 1.51, 1.668, 7)
        wall(body, [(-BAY/2, 4.4)] + path + [(BAY/2, 4.4), (BAY/2, 10.54), (-BAY/2, 10.54)], 0, .63)
        rim(edge, path, -.163, .203, .211)
        for x in (-1.655, 1.655):
            slab(body, x, .30, .27, .69, PAVING, 4.45)
        rose(edge, s.part("细棂", "wtStone"), s.part("窗", "ink"), 0, 0, 8.59, 1.20, web)
        if not web:
            medallion = s.part("佛字纹章", "bronze")
            raised_inscription(medallion, "佛", 0, -.632, 11.33, .76, .00062, .022)
            disc(s.part("圆龛底", "shadow"), 0, -.615, 11.33, .53)
            ring(edge, 0, -.621, 11.33, .503, .109, 24, .571)
            ring(body, 0, -.547, 11.33, .601, .094, 24, .53)
        repeat(s, [face(side, 0)])
    s = Assembly("中轴山墙")
    masonry = s.part("山花", "stone")
    trim = s.part("折线", "jhTrim")
    shadow = s.part("檐下压线", "wtStone")
    dark = s.part("门洞", "ink")
    for sign in (-1, 1):
        slab(masonry, sign * 3.58, .525, BAY + .016, 1.018, PAVING, 10.97)
        window_pair(s, sign * 4.133, web)
        slab(trim, sign * 2.744, .09, .414, .57, PAVING, 12.04)
        slab(trim, sign * 5.32, .082, .302, .492, PAVING, 11.58)
    arch = arc(0, 4.383, 1.83, 1.852, 6)
    wall(masonry, arch + [(1.83, 11.13), (-1.83, 11.13)], -.044, 1.17)
    wall(masonry, [(-3.13, 10.74), (3.13, 10.74), (3.13, 12.13),
                   (0, 15.06), (-3.13, 12.13)], -.106, 1.235)
    roofline = [(-3.19, 12.12), (0, 15.075), (3.19, 12.12)]
    rim(trim, roofline, -.24, .22, 1.45)
    rim(shadow, roofline, -.268, .074, 1.53)
    rose(trim, shadow, dark, 0, -.151, 11.96, 1.017, web, 10)
    if not web:
        for j in range(-4, 5):
            top = 14.58 - .917 * abs(j) * .59
            slab(trim, .59*j, -.164, .20, .15, top-.71, top)
        for sign in (-1, 1):
            for j in (-1, 1):
                ring(shadow, sign * 2.64 + .119 * j, -.282, 11.8, .095, .036, 12, .12)
            for z in (6.1, 10.63, 11.46):
                slab(trim, sign*2.744, .03, .62, .654, z, z+.154)
        # Two mirrored winged shields flanking the rose.
        for sign in (-1, 1):
            x = sign * 3.46
            wall(trim, [(x-.51, 11.1), (x, 10.58), (x+.51, 11.1), (x+.36, 11.66), (x-.36, 11.66)], -.26, .36)
            for k in range(4):
                for direction in (-1, 1):
                    shadow.beam((x+.35*direction, -.21, 10.89+.15*k),
                                (x+(.78+.125*k)*direction, -.22, 11.17+.197*k), .12, .21)
    repeat(s, [face(0, 0), face(2, 0)])

def porch(site, web):
    body = site.part("门廊 · 叠券", "stone")
    trim = site.part("门廊 · 弧形边框", "jhTrim")
    capitals = site.part("门廊 · 柱头", "jhGranite")
    inner = site.part("门廊 · 阴刻", "wtStone")
    # Both hood mouldings follow the original three-lobed pediment.
    half = [(0, 9.98), (.51, 9.91), (.93, 9.64), (1.30, 9.21),
            (1.52, 8.79), (1.61, 8.51), (1.98, 8.40), (2.35, 8.11),
            (2.66, 7.61), (2.83, 7.32), (3.26, 7.17)]
    for i, y in enumerate((-17.72, -20.01)):
        z0 = 5.70 - 1.07 * i
        w = 2.56 - .365 * i
        arch = arc(0, z0, w - .37, 1.59, 7)
        profile = [(x * (1 - i * .15), z - 1.375 * i) for x, z in half]
        line = [(-x, z) for x, z in profile[:0:-1]] + profile
        wall(body, arch + [(w + .45, z0-.075)] + line[::-1] + [(-w-.45, z0-.075)], y, 2.44 if i else 1.55)
        rim(trim, line, y-.164, .186, .371)
        rim(inner, [(x, z-.125) for x, z in line], y-.092, .103, .15)
        rim(trim, arch, y-.156, .248, .188)
        for sign in (-1, 1):
            x = sign * w
            for a, b, width in ((PAVING, 1.24, .969), (1.24, 1.379, 1.069),
                                (1.379, 1.54, .862), (z0 - .433, z0 - .184, .828),
                                (z0-.184, z0+.048, 1.019)):
                slab(capitals, x, y+.324, width, width*.96, a, b)
            body.cylinder(x, y+.324, 1.5, z0-.416, .379, 8)
            if not web:
                for j in (-1, 1):
                    ring(trim, x+j*.264, y-.185, z0-.26, .097, .052, 12, .16)
                for q in range(5):
                    capitals.cylinder(x, y+.324, 1.55+.06*q, 1.595+.06*q, .437-.012*q, 8)
        if not web:
            for x, z in zip(arch, arch[1:]):
                inner.beam((x[0], y-.181, x[1]+.192), (z[0], y-.181, z[1]+.192), .05)
            rim(capitals, [(x*.91, z-.46) for x, z in line], y-.076, .09, .149)
    for sign in (-1, 1):
        # Side doors in the lower shoulders of the projecting vestibule.
        x = sign * 4.368
        top = [(sign*u, z) for u,z in ((3,7.24),(3.64,6.59),(4.79,5.98),(5.81,5.80))]
        wall(body, [(sign*3, PAVING), (sign*5.81, PAVING)] + top[::-1], -17.616, 1.277)
        rim(trim, top, -17.786, .234, 1.429)
        small = [(x+dx, z) for dx, z in (
            (-.674, 3.335), (-.63, 3.551), (-.477, 3.724), (-.378, 3.77), (-.368, 3.94),
            (-.276, 4.095), (0, 4.186), (.276, 4.095), (.368, 3.94), (.378, 3.77),
            (.477, 3.724), (.63, 3.551), (.674, 3.335))]
        if not web:
            slab(capitals, x, -17.64, 2.504, .36, 4.569, 4.819)
            for a in (-1, 1):
                for q in range(3):
                    z = 5.003 + .214*q
                    rim(trim, [(x+a*(.1+.06*q), z), (x+a*.783, z+.261),
                               (x+a*1.01, z+.64)], -17.72, .106, .15)
        wall(site.part("门廊 · 边门", "plaqueInk"), [(x-.674, PAVING)] + small + [(x+.674, PAVING)], -17.655, .082)
        rim(capitals, small, -17.77, .176, .212)
        for col in (-.794, .794):
            slab(trim, x+col, -17.694, .178, .25, PAVING, 3.404)
        if not web:
            # A low twin-peacock relief under the outer hood.
            x = .555 * sign
            for k in range(6):
                a = (k - 2.5) * .19
                trim.beam((x, -20.105, 7.736), (x + sign * (.25+.93*sin(a)),
                          -20.106, 7.79-.79*cos(a)), .114, .12)
            disc(trim, x*.88, -20.118, 7.756, .181)
            trim.beam((x, -20.079, 7.77), (x*.516, -20.078, 8.09), .135)
            disc(trim, x*.453, -20.11, 8.09, .109)
    # The outer leaves of the vestibule project past the square plinth.
    # Support both door jambs and the return walls on the side landings.
    for sign in (-1, 1):
        for j in range(4):
            slab(capitals, sign * 4.564, -17.237+j*.096, 3.45-j*.16,
                 2.292-j*.279, .015+j*.18, .201+j*.18)
    slab(body, 0, -18.56, 6.5, 4.01, .015, PAVING)
    flight(trim, 0, -22.310, 5.85, 1.775, .018, PAVING, 5)


def parapet(site, web):
    edge = site.part("檐口 · 压顶", "jhGranite")
    for w, z, h in ((33.28, 10.48, .207), (33.65, 10.687, .142), (33.36, 10.829, .211)):
        slab(edge, 0, 0, w, w, z, z+h)
    slab(site.part("平屋面", "qcSlate"), 0, 0, 32.74, 32.74, 11.041, 11.112)
    fascia = site.part("檐口 · 阴角线", "wtStone")
    slab(fascia, 0, 0, 33.74, 33.74, 10.72, 10.785)
    if not web:
        seam = Part("殿顶 · 脊缝", "wtSash")
        slab(seam, 0, 0, .044, 31.93, 11.096, 11.153)
        seam.instance([placement((i * 1.28, 0, 0)) for i in range(-12, 13)])
        for y in (-9.69, -3.23, 3.23, 9.69):
            slab(fascia, 0, y, 31.95, .054, 11.096, 11.138)
    curb = Part("环廊 · 矮墙", "stone")
    slab(curb, 0, 0, 32.74, .391, 11.04, 11.463)
    slab(curb, 0, 0, 32.75, .486, 11.463, 11.537)
    curb.instance([face(i, 0, -16.181) for i in range(4)])
    post = Part("檐头 · 莲花方墩", "jhGranite")
    slab(post, 0, 0, .488, .505, 11.406, 12.106)
    slab(post, 0, 0, .594, .594, 12.106, 12.219)
    if not web:
        slab(post, 0, 0, .55, .55, 11.895, 11.981)
        for dx in (-.16, -.08, 0, .08, .16):
            slab(post, dx, -.274, .047, .053, 11.57, 11.865)
        post.lathe([(.19, 12.215), (.22, 12.249), (.182, 12.286)], sides=8)
    # Each side has 24 square pedestals with a break at the entrance.
    posts = [face(side, sign*(3.38 + 1.112*i), -16.181)
             for side in range(4) for sign in (-1, 1) for i in range(12)]
    post.instance(posts)
    figure = Part("护法 · 诸天 · 像", "wtStone")
    figure.lathe([(.213, 0), (.145,.40), (.163,.727), (.202,.835), (.082,.958),
                  (.123,1.058), (.081,1.186), (.016,1.299)], sides=6 if web else 10)
    for sign in (-1,1):
        figure.beam((sign*.123, 0, .816), (sign*.327, -.051, .545), .102)
        figure.beam((sign*.327, -.051, .545), (sign*.49, -.149, .861), .082)
    if not web:
        figure.lathe([(.16,1.094),(.107,1.158),(.04,1.29)], sides=8)
        figure.beam((.442,-.171,.336),(.53,-.14,1.43),.046)
    lifts = [face(s, a*(3.38+1.112*i), -16.181) @ placement((0,0,12.193))
             for a in (-1,1) for s in range(4) for i in (0,8,11)]
    figure.instance(lifts)


def drum(site, web):
    """The central drum is recessed between the four satellite towers."""
    base = site.part("中塔 · 阶座", "stone")
    ledge = site.part("中塔 · 腰线", "jhGranite")
    base.lathe([(3.84, 10.91), (3.84, 11.48), (3.17, 11.97), (3.05, 12.41),
                (2.87, 12.91), (2.87, 15.29), (2.2, 16.08)], sides=8)
    for r, z, h in ((3.91, 11.41, .15), (3.21, 12.28, .18),
                    (2.94, 12.87, .13), (2.95, 15.12, .235), (2.351, 15.94, .19)):
        ledge.cylinder(0, 0, z, z+h, r, 8)
    fret = Assembly("中塔 · 鼓座")
    shadow = fret.part("龛", "wtStone")
    trim = fret.part("券", "jhTrim")
    for offset in (-.483, .483):
        head = arc(offset, 14.239, .339, .571, 4)
        wall(shadow, [(offset-.339, 13.264), *head, (offset+.339, 13.264)], -.051, .103)
        rim(trim, head, -.123, .09, .147)
        if not web:
            for s in (-1, 1):
                slab(trim, offset+s*.373, -.058, .085, .122, 13.16, 14.263)
            slab(trim, offset, -.065, .921, .169, 13.153, 13.28)
            rose(trim, trim, shadow, offset, -.049, 14.072, .213, False, 6)
    repeat(fret, [placement((2.654*sin(a), -2.654*cos(a), 0), a)
                  for a in ((j+.5)*tau/8 for j in range(8))])


def weather_vane(iron, stone, tip, web):
    """The main finial has a pierced quatrefoil, bearing cage and wind arrow."""
    z = tip - 1.203
    stone.lathe([(.26, tip-2.26), (.27, tip-2.203), (.14, tip-2.078),
                 (.174, tip-2.013), (.096, tip-1.794), (.123, tip-1.768),
                 (.111, tip-1.623), (.057, tip-1.562), (.021, tip-1.545)], sides=12)
    iron.cylinder(0, 0, tip-1.592, tip, .018 if web else .012, 8)
    ring(iron, 0, -.012, z, .263, .017, 16 if web else 40, .024)
    iron.box((0, 0, z), (.816, .028, .021))
    if not web:
        for i in range(4):
            a = pi * i / 2
            points = [(.136 * cos(a) + .136 * cos(a + j*pi/14), .0,
                       z + .136 * sin(a) + .136 * sin(a + j*pi/14)) for j in range(-10, 11)]
            for p, q in zip(points, points[1:]):
                iron.beam(p, q, .015)
            for k in (-1, 1):
                ring(iron, .314*cos(a)-k*.032*sin(a), -.009,
                     z+.314*sin(a)+k*.032*cos(a), .019, .01, 9, .018)
    iron.box((0, 0, z+.533), (.561, .03, .016))
    ring(iron, 0, -.013, z+.533, .094, .016, 16, .026)
    iron.beam((-.38, 0, z+.756), (.336, 0, z+.756), .022)
    wall(iron, [(-.39, z+.81), (-.14, z+.776), (-.14, z+.734),
                (-.39, z+.702), (-.331, z+.756)], -.016, .032)
    wall(iron, [(.28, z+.771), (.358, z+.756), (.28, z+.736)], -.014, .028)
    for sign in (-1, 1):
        iron.beam((0, 0, z+.784), (.187*sign, 0, z+.997), .019)
        if not web:
            ring(iron, .153*sign, -.012, z+.95, .024, .011, 10, .024)
    if not web:
        iron.beam((0, -.109, z+.533), (0, .109, z+.533), .016)
        ring(iron, 0, -.01, z+1.103, .045, .011, 8, .021)
        # The south and north indicators survive in the axial photograph.
        dial = Part("中塔 · 风向标方位", "ink", local_frame="micro")
        raised_inscription(dial, "南", 0, -.021, z+.544, .16, .000149, .009, center_x=.239)
        raised_inscription(dial, "北", 0, -.021, z+.522, .16, .000149, .009, center_x=-.239)
        dial.finish()


def pagodas(web):
    # The four central satellites stand much closer to the central tower
    # than to the opposing corners, visible in the aerial photograph.
    for label, centres, footing, start, tip, radius in (
        ("角塔", [(a*14.27,b*14.27) for a in (-1,1) for b in (-1,1)], 11.106, 13.11, 20.93, 1.203),
        ("内塔", [(a*4.47,b*4.47) for a in (-1,1) for b in (-1,1)], 11.106, 13.173, 20.72, 1.101),
        ("中塔", [(0,0)], 16.043, 17.088, 25, 1.344),
    ):
        tapers = Part(label + " · 外轮廓", "wtStone", smooth_angle=32)
        columns = Part(label + " · 八面空亭", "jhGranite")
        edges = Part(label + " · 塔檐", "stone")
        spire = Part(label + " · 刹杆", "ink")
        cavities = Part(label + " · 佛龛", "shadow")
        n = 12 if web else 28
        e = start + 2.13
        r = radius
        slab(columns, 0, 0, 2.25*r, 2.25*r, footing, start)
        for w, h, z in ((2.52,.223,start-.216), (2.60,.151,footing), (2.31,.104,start-.459)):
            slab(edges, 0, 0, r*w, r*w, z, z+h)
        if not web:
            for j in range(4):
                for i in (-1, 0, 1):
                    a = j * pi / 2
                    u, v = i*r*.691, -1.124*r
                    x, y = u*cos(a) - v*sin(a), u*sin(a) + v*cos(a)
                    edges.box((x, y, (footing+start-.24)/2), (.174*r, .186, start-footing-.34), a)
        for j in range(8):
            a = tau * (j+.5) / 8
            x, y = .831 * r * cos(a), .831 * r * sin(a)
            columns.cylinder(x, y, start, e, .126*r, 6 if web else 10)
            if not web:
                for z in (start, e-.22):
                    columns.cylinder(x, y, z, z+.211, .175*r, 8)
        edges.lathe([(r*.98,e-.09), (r*1.202,e+.08), (r*1.238,e+.238),
                     (r*1.03,e+.36)], sides=8)
        if not web:
            for j in range(8):
                a = j * tau / 8
                x, y = .77*r*sin(a), -.77*r*cos(a)
                for k in (-1, 1):
                    edges.beam((x+k*.316*r*cos(a), y+k*.316*r*sin(a), e-.472),
                               (x, y, e-.084), .205, .168)
            for k in range(32):
                a = k*tau / 32
                edges.cylinder(r*1.047*sin(a), -r*1.047*cos(a), e+.241, e+.544, .053*r, 6)
        b = e + .317
        h = tip - (2.241 if label == "中塔" else 1.058) - b
        tapers.lathe([(r*rr, b+h*z) for rr,z in (
            (1.012,0), (1.068,.052), (1.019,.097), (.988,.322), (.862,.558),
            (.676,.764), (.46,.894), (.282,.965), (.137,1))], sides=n)
        for f, rr in ((.057,1.05), (.873,.53), (.942,.37)):
            z = b+h*f
            edges.cylinder(0,0,z,z+.087,rr*r+.058,n)
        if not web:
            for j in range(8):
                a = tau*j/8
                for f, radius_at in ((.221,.996),(.443,.911),(.661,.752)):
                    k = radius_at*r
                    x, y = k*sin(a), -k*cos(a)
                    z = b+h*f
                    # The shallow niches step back with the profile.
                    cavities.box((x,y,z),(.317,.073,.459),a)
                    edges.cylinder(x*1.027, y*1.027, z-.19, z+.041,.096,8)
                    edges.cylinder(x*1.027, y*1.027, z+.041,z+.145,.055,8)
                    for s in (-1,1):
                        edges.beam((x+s*.246*cos(a),y+s*.246*sin(a),z+.143),
                                   (x,y,z+.391),.062)
        if label == "中塔":
            weather_vane(spire, edges, tip, web)
        else:
            spire.cylinder(0,0,tip-1.199,tip,.031 if web else .02,8)
            edges.lathe([(.075,tip-1.088),(.18,tip-.909),(.118,tip-.803),(.023,tip-.704)],sides=10)
            spire.box((0,0,tip-.307),(.798,.031,.027))
            if not web:
                for x in (-.367, 0, .367):
                    spire.lathe([(.022,-.046),(.051,0),(.022,.046)],(x,0,tip-.307),sides=8)
        for part in (tapers, columns, edges, spire, cavities):
            part.instance([placement((x,y,0)) for x,y in centres])


def build(web=False):
    base = Part("台基 · 方座", "wtStone")
    slab(base, 0, 0, 35, 35, -5.2, .166)
    base.finish()["terrain_skirt"] = True
    site = Assembly("圆通宝殿")
    floor = site.part("台明与四周踏步", "jhGranite")
    for i in range(4):
        slab(floor, 0, 0, 34.78-i*.443, 34.78-i*.443, .165+i*.1435, .309+i*.1435)
    # Inset cella leaves a continuous, walkable shadow line behind the colonnade.
    core = site.part("内殿 · 墙体", "wtStone")
    slab(core, 0, 0, 27.35, 27.35, .71, 10.59)
    drum(site, web)
    door = Part("回廊 · 内门", "qcScreen")
    slab(door, 0, 0, 3.44, .151, PAVING, 5.81)
    door.instance([face(j,0,-13.682) for j in range(4)])
    if not web:
        trim = Part("内殿 · 门棂铜钉", "bronze")
        for i in (-1,1):
            for j in range(4):
                x = i*(.183+j*.428)
                for k in range(8):
                    trim.box((x,-.108,1.277+.508*k),(.082,.075,.082))
        trim.instance([face(j,0,-13.682) for j in range(4)])
    corner = Part("外廊 · 转角", "stone")
    slab(corner,0,0,.675,.675,PAVING,10.56)
    corner.instance([placement((s*16.09,t*16.09,0)) for s in (-1,1) for t in (-1,1)])
    bays(web)
    centre_bays(web)
    porch(site,web)
    parapet(site,web)
    pagodas(web)
    return site.finish()
