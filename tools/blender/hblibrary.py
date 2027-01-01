"""湖北省图书馆 · 公正路沙湖新馆, metres, entrance towards local -Y.

The library's third-floor plan sets out 19 by 10 bays of 9 m. The two
side courts are five bays from the middle. Anchor the Tripo roof to the
tilted central light and northern steps. Restore the tangled west end from
the plan and the designer's paired photographs of the external sunshades.
"""

from math import atan2, ceil, cos, hypot, pi, sin, tau

from civic import _section
from gardens import Assembly, loft, slab
from industrial import ground, lettering, ribbon
from mesh import Part, placement
from tower import raised_inscription

REFERENCE = (188.8, -90, (-20.61, -24.1, -4.06))
DIRECTION = (-.654, -1, .446)
DETAILS = (
    ("entry", "公正路 · 内凹门厅与馆名石", (0, -42.3, 12.4), (.126, -1, .114), 60.5),
    ("eaves", "西南角 · 悬挑书翼与横向遮阳板", (-71, -35, 20.4), (-.922, -1, .171), 82),
    ("courts", "临湖退台 · 三庭与斜天窗", (0, 8.2, 25), (.383, 1, .863), 152),
)
BACKDROP = (.743, .734, .694, 1)
SUN = (.564, .916, -1)
EXPOSURE = -.246
SIGNS = (-1, 1)
LANDING = 5.2
GATE = -30.21


def curve(a, b, c, d, n):
    edge = []
    for i in range(n + 1):
        t, v = i / n, 1 - i / n
        edge.append(tuple(v**3*j + 3*t*v*v*k + 3*t*t*v*l + t**3*m
                          for j, k, l, m in zip(a, b, c, d)))
    return edge


def outlines(level, web):
    """South recess, projecting top, then three successively shorter returns."""
    n = 4 if web else 14
    if level >= 3:
        # The bridge is convex over the recessed door below.
        edge = curve((0, -51.77), (23, -51.77), (40, -46.96), (56, -46.96), n)
        edge += curve(edge[-1], (70, -46.96), (82, -49.27), (91.62, -51.3), n)[1:]
        south = [[(-x, y) for x, y in edge[:0:-1]] + edge]
    else:
        # Both rolling wings return into the full-height glass vestibule.
        edge = curve((9.41, GATE), (10.19, -40.53), (27.68, -47.3), (38.84, -46.92), n + 2)
        if level:
            edge += curve(edge[-1], (59, -45.6), (74, -48.09), (90.4, -50.76), n)[1:]
        else:
            edge += curve(edge[-1], (49, -46.35), (62, -46.24), (66.76, -44), n)[1:]
            edge += curve(edge[-1], (70.5, -42.23), (69.8, -39.1), (75.1, -39.1), n)[1:]
            edge += curve(edge[-1], (81.8, -39.1), (85.72, -39.81), (85.72, -34.85), n)[1:]
        south = [[(-x, y) for x, y in reversed(edge)], edge]
    x, y = edge[-1]
    if level == 4:
        # Seventh and eighth floors turn back around the central skylight.
        p = curve((86.62, -8.8), (68, -7.21), (58, -11), (46, -10.58), n)
        p += curve(p[-1], (24, -9.1), (15, -4.81), (6.3, -18.06), n + 2)[1:]
        p += curve(p[-1], (4.6, -20.7), (2.3, -22.11), (0, -22.11), n)[1:]
        rear = p + [(-u, v) for u, v in p[-2::-1]]
    elif level >= 2:
        p = curve((86.43, 15.3), (72, 14.1), (60, 9.72), (46, 10.03), n)
        p += curve(p[-1], (32, 10.21), (13, 13.91), (0, 12.12), n)[1:]
        rear = p + [(-u, v) for u, v in p[-2::-1]]
    else:
        # The lake edge is asymmetric. The projecting NE corner belongs to
        # the lower pair of floors and extends beyond the level-four garden.
        corner = (93.95, 51.57) if level == 0 else (87.25, 41.58)
        rear = curve(corner, (80, 44.37), (61, 36.68), (42, 39.21), n + 2)
        rear += curve(rear[-1], (19, 42.3), (13, 42.9), (0, 42.9), n)[1:]
        rear += curve(rear[-1], (-18, 42.9), (-23, 44.93), (-36, 43.91), n)[1:]
        rear += curve(rear[-1], (-56, 42.35), (-69, 38.12),
                      (-94, 40.41) if not level else (-87, 39.67), n)[1:]

    def side(sign, end):
        if not level:
            p = curve((x*sign, y), (x*sign, -19), (69*sign, -17.47), (70.81*sign, -7.12), n)
            return p + curve(p[-1], (72.43*sign, 2.08), (85*sign, 8.43), end, n + 1)[1:]
        if level == 4:
            return curve((x*sign, y), (87.86*sign, -39), (85.75*sign, -24), end, n)
        p = curve((x*sign, y), (86.9*sign, -31), (85.71*sign, -25), (86.64*sign, -10.4), n)
        return p + curve(p[-1], (87.11*sign, 0), (84.5*sign, 7.9), end, n)[1:]

    east = side(1, rear[0])
    west = list(reversed(side(-1, rear[-1])))
    perimeter = sum(south, []) + east[1:] + rear[1:] + west[1:-1]
    return perimeter, south, [east, west], [rear]


def fin(part, path, height, reach, web):
    """Section of one horizontal blade along the right side of the path."""
    rings = []
    for i, (x, y) in enumerate(path):
        a, b = path[max(0, i-1)], path[min(len(path)-1, i+1)]
        dx, dy = b[0]-a[0], b[1]-a[1]
        length = hypot(dx, dy)
        corners = [(x + dy*d/length, y - dx*d/length, z)
                   for d, z in ((.104, height/2), (reach, height/2),
                                (reach, -height/2), (.104, -height/2))]
        rings.append(corners)
    if web:
        # A single front at map scale avoids moiré from unresolved fin edges.
        part.solid([p for r in rings for p in (r[2], r[1])],
                   [(j, j+2, j+3, j+1) for j in range(0, len(rings)*2-2, 2)])
    else:
        loft(part, rings)


def wall(site, name, paths, bottom, top, count, face, web):
    """One linked run of blades per lift, held by silver vertical keepers."""
    n = max(2, (count+1)//2) if web else count
    height = ((.56, .61, .69) if web else (.212, .222, .236))[face]
    reach = (.64, .779, .812)[face]
    blade = Part(name + " · 水平遮阳板", "tvWhite")
    keel = site.part("遮阳支架", "bridgeSteel")
    seam = site.part("隐框玻璃竖缝", "deepGlass")
    for path in paths:
        fin(blade, path, height, reach if not web else .234, web)
        z = (bottom+top)/2
        for k, ((x, y), (u, v)) in enumerate(zip(path, path[1:])):
            if web and k%3 != 1:
                continue
            dx, dy = u-x, v-y
            steps = 1 if web else max(1, round(hypot(dx, dy)/2.64))
            angle = atan2(dy, dx)
            for i in range(steps):
                t = (i+.5)/steps
                a, b = x + t*dx, y + t*dy
                keel.box((a + .116*sin(angle), b - .116*cos(angle), z),
                         (.127 if web else .078, .336, top-bottom-.042), angle)
                if web:
                    continue
                for s in (-1, 1):
                    d = .225*s/steps
                    seam.box((a+d*dx, b+d*dy, z), (.039, .068, top-bottom), angle)
    # The centre gap between the louvre fields is a continuous glass strip.
    pitch = (top-bottom-height)/(n-1)
    blade.instance([placement((0, 0, bottom + height/2 + j*pitch)) for j in range(n)])


def envelope(web):
    site = Assembly("省图 · 内方外曲")
    elevations = (.071, 10.01, 20.08, 25.25, 29.91, 41.231)
    for level, (z0, z1) in enumerate(zip(elevations, elevations[1:])):
        shape, main, sides, lake = outlines(level, web)
        label = ("低层", "书库", "第五层", "悬挑", "顶层")[level]
        glass = site.part(label + " · 幕墙", "wtGlass" if level in (1, 3, 4) else "tvGlass")
        glass.prism(shape, z0-.05, z1-.13)
        if level == 3:
            site.part("挑檐 · 暗底", "tvSteel").prism(shape, z0-.096, z0+.113)
        if level in (0, 1, 3, 4):
            site.part(label + " · 屋面", "bridgeSteel").prism(shape, z1-.182, z1)
        else:
            site.part("连桥 · 承板", "tvSteel").prism(shape, z1-.177, z1)
        if not web:
            for z in (z0+.23, z1-.345, z0+4.83):
                if z < z1-.2:
                    site.part("层间封边", "jhWindow").prism(
                        [(x*1.0007, y*1.0007) for x, y in shape], z-.133, z+.064)
        south_top = 23.21 if level == 2 else z1-.028
        wall(site, label+" · 南面", main, z0+.144, south_top,
             (16, 17, 6, 8, 20)[level], 0, web)
        wall(site, label+" · 两翼", sides, z0+.163, z1-.03,
             (10, 11, 5, 5, 13)[level], 1, web)
        wall(site, label+" · 临湖", lake, z0+.168, z1-.044,
             (5, 5, 3, 3, 6)[level], 2, web)
        if level in (1, 3, 4):
            stone = site.part("屋面 · 女儿墙", "paleGranite")
            ribbon(stone, [(x, y, z1+.061) for x, y in lake[0]], .284, .214)
    # The loading and side entrance recesses are set inboard of the two
    # outside column lines. The canopy above continues past these supports.
    piers = site.part("东西门 · 门廊", "paleGranite")
    entry = site.part("东西门 · 落客台", "deck")
    for sign in SIGNS:
        for y in (-17.46, -8.46, .54):
            piers.cylinder(sign*79.68, y, .046, 10.18, .484, 8 if web else 18)
            piers.cylinder(sign*79.68, y, 9.4, 10.13, .812, 8 if web else 18)
        slab(entry, sign*78.24, -9.495, 13.54, 26.24, .034, .293)
        slab(piers, sign*78.58, -9.495, 12.21, 26.3, .091, .378)
        if not web:
            for j in range(7):
                piers.box((sign*79.47, -19.17+j*3.27, 9.918), (15.02, .634, .46))
            for j in range(5):
                slab(entry, sign*(85.19+.123*j), -9.495, .17, 26.24, .01, .312-.047*j)
    site.finish()


def ellipse(cx, cy, rx, ry, n):
    return [(cx+rx*cos(tau*j/n), cy+ry*sin(tau*j/n)) for j in range(n)]


def raised_light(site, x, y, rx, ry, z, web):
    curb = site.part("侧庭采光口 · 铝板", "tvWhite")
    cover = site.part("侧庭采光口 · 玻璃", "steel")
    n = 18 if web else 52
    curb.prism(ellipse(x, y, rx, ry, n), z-.13, z+.328)
    cover.prism(ellipse(x, y, rx-.35, ry-.35, n), z+.29, z+.392)
    if not web:
        frame = site.part("采光口 · 格栅", "bridgeSteel")
        for i in range(1-int(rx), int(rx)):
            extent = ry*(1-(i/rx)**2)**.5
            frame.box((x+i, y, z+.41), (.058, 2*extent, .074))
        frame.box((x, y, z+.431), (2*rx, .151, .099))


def roof_lights(site, web):
    # The central tensioned shell slopes down to the lake. The two smaller
    # oval lights stop at the sixth-floor terrace, flanking the main court.
    def crown(y):
        return 34.046-.322*y

    n = 30 if web else 92
    side = curve((5.1, -22.31), (15, -13), (21.8, -7), (21.8, 4.04), n//6)
    side += curve(side[-1], (21.8, 23.16), (7.9, 18.3), (8.93, 38.11), n//5)[1:]
    outline = side + [(-x, y) for x, y in reversed(side)]
    loft(site.part("中庭 · 斜网壳", "tvWhite"),
         [[(x, y, z(y)) for x, y in outline]
          for z in (lambda y: 19.82, crown)])

    def ring(rx, ry, lift):
        return [(x, y, crown(y)+lift) for x, y in ellipse(0, 3.15, rx, ry, n)]

    curb = site.part("中庭 · 通风环", "tvSteel")
    glass = site.part("中庭 · 椭圆天窗", "wtGlass")
    panel = site.part("中庭 · 漫射芯", "tvWhite")
    loft(curb, [ring(17.33, 20.53, -.143), ring(17.33, 20.53, .318)])
    loft(glass, [ring(16.98, 20.24, .27), ring(16.98, 20.24, .357)])
    loft(panel, [ring(10.93, 13.32, .29), ring(10.33, 12.84, .68)])
    rib = site.part("中庭 · 放射肋", "paleGranite")
    for i, (start, finish) in enumerate(zip(ring(10.72, 13.1, .397), ring(17.11, 20.4, .368))):
        if not web or i%2 == 0:
            rib.beam(start, finish, .142 if web else .082, .135)
    for s in SIGNS:
        raised_light(site, s*45, -.65, 16.77, 8.36, 29.91, web)
        raised_light(site, s*22.82, 18.87, 4.388, 5.84, 20.08, web)
        curb.box((s*52.1, -31.37, 41.094), (32.17, 7.5, .347))
        glass.box((s*52.1, -31.37, 41.278), (31.71, 6.98, .091))
        if not web:
            for i in range(-10, 11):
                rib.box((s*52.1+1.48*i, -31.37, 41.327), (.075, 7.01, .115))
            rib.box((s*52.1, -31.37, 41.331), (31.89, .209, .13))
    if not web:
        def ordinate(path, x):
            for (u, y), (v, w) in zip(path, path[1:]):
                if u <= x <= v:
                    return y + (w-y)*(x-u)/(v-u)
            raise ValueError("Roof seam outside the interpolated eave")

        _, main, _, terrace = outlines(4, web)
        for i in range(-28, 29):
            x = i*2.98
            start = ordinate(main[0], x)+.44
            end = ordinate(terrace[0][::-1], x)-.62
            rib.box((x, (start+end)/2, 41.226), (.056, end-start, .036))
        for i in range(-2, 3):
            rib.box((0, -33.5+5.76*i, 41.234), (169.27, .084, .035))


def terraces(web):
    site = Assembly("省图 · 临湖退台")
    roof_lights(site, web)
    garden = site.part("屋顶 · 绿化带", "pineNeedles")
    coping = site.part("屋顶 · 浅色石材", "paleGranite")
    for s in SIGNS:
        n = 5 if web else 18
        p = curve((19, 31), (27, 23), (41, 26), (43, 16.19), n)
        p += curve(p[-1], (55, 12.32), (79, 17.73), (80.6, 28.31), n)[1:]
        p += curve(p[-1], (81, 38.68), (39, 30), (19, 34.16), n)[1:]
        garden.prism([(x*s, y) for x, y in p], 19.967, 20.168)
        table = ellipse(58*s, 26.26, 17.38, 6.37, 14 if web else 42)
        coping.prism(table, 20.012, 20.259)
        if not web:
            for i in range(-3, 4):
                x = 58*s + 4.22*i
                y = 26.26+1.65*sin(i*pi/2)
                coping.cylinder(x, y, 20.23, 20.93, .106, 8)
                coping.cylinder(x, y, 20.91, 21, .666, 18)
        # The roof walk links the reading terraces on either side of the court.
        walk = curve((8.58*s, 38.52), (22*s, 38.94), (34*s, 21.31),
                     (45*s, 26.69), n)
        ribbon(coping, [(x, y, 20.167) for x, y in walk], 1.875, .187)
        edge = curve((20.3*s, -58.55), (38.71*s, -57.7),
                     (43.8*s, -54.59), (74*s, -55.7), n)
        ribbon(coping, [(x, y, .158) for x, y in edge], 5.144, .199)
        ribbon(garden, [(x, y, .264) for x, y in edge], 4.801, .104)
        if not web:
            for j in range(11):
                x, y = edge[3+j]
                garden.prism(ellipse(x, y+.435*sin(j), 2, 1.039, 12), .236, .61+.144*cos(j))
    site.finish()


def vestibule(site, web):
    frame = site.part("铝合金门框", "paleGranite")
    door = site.part("内凹入口 · 玻璃", "deepGlass")
    slab(door, 0, GATE-.05, 18.81, .221, LANDING-.12, 25.27)
    for j in range(-7, 8):
        slab(frame, j*1.302, GATE-.197, .117 if web else .073, .195, LANDING-.102, 25.43)
    for i in range(6):
        frame.box((0, GATE-.201, LANDING+2.57+3.042*i), (18.91, .128, .119))
    for j in range(-5, 6):
        slab(frame, j*1.237, GATE-.285, .098, .222, LANDING-.05, LANDING+2.617)
        if not web and j:
            x = j*1.237-.141*(1 if j>0 else -1)
            slab(frame, x, GATE-.396, .039, .131, LANDING+.72, LANDING+1.52)
            for d in (.769, 1.478):
                frame.box((x, GATE-.26, LANDING+d), (.042, .262, .04))
    frame.box((0, GATE-.366, LANDING+2.59), (12.62, .279, .164))
    # Circular recess in the patterned soffit.
    ring = site.part("挑檐 · 圆形灯井", "deepGlass")
    ring.cylinder(0, -40.23, 25.119, 25.224, 1.586, 20 if web else 52)
    if not web:
        frame.cylinder(0, -40.23, 25.109, 25.152, 1.228, 44)
        for row in range(9):
            y = -32.81-row*2.037
            for j in range(-6, 7):
                if (y+40.23)**2+(j*2.09)**2 < 5:
                    continue
                frame.box((j*2.09, y, 25.157), (1.113, .153, .061))
                frame.box((j*2.09+.482, y+.251, 25.156), (.151, .568, .067))


def flights(site, web):
    stone = site.part("石阶与平台", "paleGranite")
    parapet = site.part("踏步 · 侧墙", "tvWhite")
    handrail = site.part("入口不锈钢扶手", "tvSteel")
    slab(stone, 0, -33.55, 26.2, 7.44, .035, LANDING)
    steps = 15 if web else 30
    for i in range(steps):
        t = i/steps
        dy = 22.77/steps
        y = -59.89+22.77*t
        slab(stone, 0, y+dy*.5, 34.74-8.69*t, dy+.009, .056,
             .099+(LANDING-.099)*(i+1)/steps)
    for sign in SIGNS:
        x0, x1 = 17.2*sign, 12.93*sign
        loft(parapet, [[(x+u, y, z+v) for u, v in
                         ((-.39, .62), (.39, .62), (.39, -.47), (-.39, -.47))]
                       for x, y, z in ((x0, -59.94, .421), (x1, -37.17, LANDING))])
        _section(stone, sign*12.36, 0, pi/2,
                 [(-59.82, .044), (-32.11, .044), (-32.11, LANDING-.27), (-38, LANDING-.27)],
                 -1.35, 1.35)
        if not web:
            handrail.beam((x0, -59.94, 1.522), (x1, -37.17, LANDING+1.101), .076)
            for i in range(13):
                t = i/12
                x, y, z = x0+t*(x1-x0), -59.94+22.77*t, .421+t*(LANDING-.421)
                handrail.cylinder(x, y, z+.48, z+1.109, .056, 8)
            for j in range(6):
                x, y = sign*(20.25+j*2.48), -63.2
                stone.lathe([(.284, 0), (.358, .257), (.327, .474), (.232, .581), (0, .655)],
                            center=(x, y, .048), sides=14)


def monument(site, web):
    grass = site.part("标志石 · 草坪", "pineNeedles")
    grass.prism(ellipse(0, -67.44, 12.29, 3.37, 16 if web else 40), .018, .202)
    stone = site.part("标志石 · 凿面", "jhGranite")
    _section(stone, 0, 0, 0, [(-7.64, .141), (7.71, .158), (7.65, 1.664),
                              (6.903, 2.092), (1.758, 2.153), (-2.48, 2.226),
                              (-6.21, 2.13), (-7.38, 2.021)], -69.16, -67.51)
    chars = site.part("标志石 · 馆名", "plaqueInk")
    chars.local_frame = "micro"
    raised_inscription(chars, "湖北省图书馆"[::-1], 0, -69.17, 1.431, 2.325, .00111,
                       .005 if web else .022, face_only=web)
    if not web:
        lettering(chars, "HUBEI PROVINCIAL LIBRARY", 0, -69.169, .576, 11.749, .312, .036)
    pole = site.part("广场 · 旗杆", "tvSteel")
    for j in (-1, 0, 1):
        h = 16.64 if j else 18.42
        x, y = j*3.39, -65.95
        pole.cylinder(x, y, .09, h, .082, 8 if web else 16)
        pole.cylinder(x, y, .141, .491, .244, 10)
        pole.cylinder(x, y, h-.04, h+.136, .11, 10)
        if web:
            continue
        banner = site.part("馆旗" if j else "国旗", ("tvWhite", "jhRed", "archBlue")[j+1])

        def silk(u, v, w):
            t = u/30
            return (x+.038+2.622*t, y+.116*sin(9*t)*t+w,
                    h-.135-.48*t+.102*sin(7*t)*t-.0874*v)

        loft(banner, [[silk(i, v, w) for v, w in ((0, -.015), (20, -.015),
                                                   (20, .015), (0, .015))] for i in range(31)])
        if j:
            continue
        embroidery = site.part("五星", "plaqueGold")
        for u, v in ((5, 5), (10, 2), (12, 4), (12, 7), (10, 9)):
            r = 3 if u == 5 else 1
            a = -pi/2 if u == 5 else atan2(5-v, 5-u)
            star = [(u+d*cos(a+i*pi/5), v+d*sin(a+i*pi/5)) for i in range(10)
                    for d in (r*(.382 if i%2 else 1),)]
            loft(embroidery, [[silk(xx, zz, depth) for xx, zz in star]
                              for depth in (-.026, .026)])


def build(web=False):
    ground("省图 · 门前铺地", 194.2, 126.55, y=-9.52, level=.092, material="granite")
    envelope(web)
    terraces(web)
    gate = Assembly("省图 · 公正路")
    vestibule(gate, web)
    flights(gate, web)
    monument(gate, web)
    gate.finish()
