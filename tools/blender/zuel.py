"""文波楼与文波钟楼 · 南湖校区，正面朝波澜广场，米制。

The four-faced clock, projecting porch and stair tower locate the Tripo study.
A uniform registration keeps the extra terrain below the forecourt. The real
north teaching bars, two open courts, light well and glazed spines are restored
from the campus outline and roof plan instead of copying the solid rear mass.
"""

from math import cos, pi, sin, tau

from civic import _disc, _opening, _section, _stairs, _wall
from gardens import Assembly, balcony, loft, slab
from industrial import copies, ground, sash, sides
from mesh import placement
from tower import raised_inscription

REFERENCE = (153.8, -90, (9.83, -29.95, -16.14))
DIRECTION = (-.746, -1, .43)
DETAILS = (
    ("clock", "文波钟楼 · 四面钟盘与玻璃攒尖顶", (-29.94, -26.46, 43.51),
     (-.482, -1, .098), 44.7),
    ("porch", "文波楼 · 弧窗与门厅", (10.14, -47.98, 13.13), (-.169, -1, .068), 48.7),
    ("roof", "教学楼 · 采光廊和内院", (0, 1.266, 17.441), (.227, 1, .966), 192.8),
)
BACKDROP = (.727, .723, .677, 1)
SUN = (.611, .905, -.993)
EXPOSURE = -.226
X, Y = -29.94, -26.46
FRONT = -46.851
ROOF = 21.68
FLOORS = (1.94, 6.99, 11.773, 16.682)


def rectangle(part, x0, x1, y0, y1, z0, z1):
    slab(part, (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0, z0, z1)


def lantern(site, web, name, lower, upper, panels):
    """Hipped steel and glass skylight from two corresponding rim polygons."""
    pane = site.part(name + " · 玻璃", "tvGlass")
    grille = site.part(name + " · 铝框", "tvWhite")
    loft(pane, [lower, upper])
    for a, b, c, d, n in zip(lower, lower[1:]+lower[:1], upper, upper[1:]+upper[:1], panels):
        grille.beam(a, b, .164)
        grille.beam(a, c, .154)
        if web:
            continue
        grille.beam(c, d, .126)
        for j in range(1, n):
            u = tuple(s+(t-s)*j/n for s, t in zip(a, b))
            v = tuple(s+(t-s)*j/n for s, t in zip(c, d))
            grille.beam(u, v, .067)
        for j in (1, 2):
            u = tuple(s+(t-s)*j/3 for s, t in zip(a, c))
            v = tuple(s+(t-s)*j/3 for s, t in zip(b, d))
            grille.beam(u, v, .059)
    if not web:
        # Continue each frame across the horizontal ridge glazing.
        for k, n in enumerate(panels[:2]):
            a, b, c, d = (upper[(i+k)%4] for i in range(4))
            for j in range(1, n):
                u = tuple(s+(t-s)*j/n for s, t in zip(a, b))
                v = tuple(s+(t-s)*j/n for s, t in zip(d, c))
                grille.beam(u, v, .082, .082 if k==0 else .063)


def dial_pointers(web):
    kit = Assembly("文波钟楼 · 报时")
    ink = kit.part("刻度边框", "deepGlass")
    face = kit.part("钟盘", "enamelWhite")
    hand = kit.part("指针", "plaqueInk")
    center = kit.part("轴帽与八角星", "bronze")
    base = (0, 0, 0)
    ink.box((0, 0, 0), (6.692, .18, 6.692))
    _disc(face, base, 0, 0, 2.925, -.145, -.079, sides=16 if web else 88)

    # Positions are given in clock hours clockwise from the twelve o'clock mark.
    def point(h, r, dx, y):
        a = h*pi/6
        return r*sin(a)+dx*cos(a), y, r*cos(a)-dx*sin(a)

    if web:
        for h in (0, 3, 6, 9):
            ink.beam(point(h, 2.171, 0, -.154), point(h, 2.95, 0, -.154), .129)
    else:
        for r, width in ((2.061, .101), (2.882, .093), (3.05, .053)):
            for i in range(72):
                ink.beam(point(i/6, r, 0, -.119), point((i+1)/6, r, 0, -.119),
                         .116, width)
        for sign in (-1, 1):
            for j in range(6):
                # White corner tracery tapers towards the orthogonal corners.
                u = .584+.432*j
                w = 3.21
                for t in (-1, 1):
                    face.beam((sign*u, -.098, t*w), (sign*w, -.098, t*u), .052)
        for j in range(60):
            ink.beam(point(j/5, 2.718 if j%5 == 0 else 2.79, 0, -.141),
                     point(j/5, 2.885, 0, -.141), .059, .041)
        strokes = {
            "I": ((0, -.296, 0, .296),),
            "V": ((-.117, .296, 0, -.296), (0, -.296, .117, .296)),
            "X": ((-.127, .296, .127, -.296), (-.127, -.296, .127, .296)),
        }
        for h, numerals in enumerate(("XII", "I", "II", "III", "IV", "V", "VI",
                                       "VII", "VIII", "IX", "X", "XI")):
            for i, char in enumerate(numerals):
                dx = (i-(len(numerals)-1)*.5)*.211
                for x0, r0, x1, r1 in strokes[char]:
                    ink.beam(point(h, 2.442+r0, dx+x0, -.146),
                             point(h, 2.442+r1, dx+x1, -.146), .063, .068)
        rose = [(r*cos(i*pi/8), r*sin(i*pi/8)) for i in range(16)
                for r in ((.542 if i%2 else 1.902),)]
        _section(center, 0, 0, 0, rose, -.171, -.136)
    for h, length, w, y in ((11+1/6, 1.562, .232, -.209), (2, 2.488, .158, -.326)):
        hand.beam(point(h, -.481, 0, y), point(h, length, 0, y), .146, w)
    _disc(center, base, 0, 0, .209, -.432, -.118, sides=8 if web else 28)
    return kit


def clocktower(web):
    tower = Assembly("文波钟楼")
    concrete = tower.part("角柱与钟箱", "tvWhite")
    metal = tower.part("挑檐与观景台", "paleGranite")
    glass = tower.part("观景窗", "tvGlass")
    frame = tower.part("窗间钢柱", "bridgeSteel")
    slab(concrete, X, Y, 9.364, 9.364, .038, 33.487)
    slab(metal, X, Y, 12.302, 12.302, 33.148, 33.869)
    slab(glass, X, Y, 8.631, 8.631, 33.758, 38.359)
    slab(concrete, X, Y, 16.052, 16.052, 38.198, 38.653)
    slab(metal, X, Y, 16.562, 16.562, 38.566, 38.898)
    slab(glass, X, Y, 7.308, 7.308, 38.836, 41.538)
    slab(concrete, X, Y, 8.115, 8.115, 41.489, 49.661)
    slab(metal, X, Y, 8.393, 8.393, 41.174, 41.718)
    slab(metal, X, Y, 8.341, 8.341, 49.432, 49.922)
    slab(frame, X, Y, 7.729, 7.729, 49.88, 50.37)
    for s in (-1, 1):
        for t in (-1, 1):
            slab(concrete, X+s*4.272, Y+t*4.272, .576, .576, 33.695, 38.346)
            slab(concrete, X+s*3.564, Y+t*3.564, .414, .414, 38.657, 41.586)

    # Build one shaft screen and one dial, each on four sides. The dark slots
    # continue below the line of the south block on the two exposed elevations.
    side = Assembly("文波钟楼 · 玻璃竖带")
    slot = side.part("通高侧窗", "jhWindow")
    bars = side.part("钢框", "tvSteel")
    lining = side.part("转角包边", "enamelWhite")
    slab(slot, 0, -4.707, 3.675, .153, .705, 33.358)
    for s in (-1, 1):
        slab(lining, s*1.912, -4.732, .168, .205, .413, 33.303)
    if not web:
        for z in (2.117, 5.99, 9.866, 13.742, 17.618, 21.494, 25.37, 29.246):
            bars.box((0, -4.805, z), (3.789, .14, .181))
            slab(bars, 0, -4.79, .974, .09, z+1.071, z+1.806)
            for r in (.922, 1.915, 2.823):
                bars.box((0, -4.792, z+r), (3.735, .084, .052))
        for s in (-1, 1):
            slab(bars, s*1.1, -4.774, .063, .112, 1.019, 33.291)
            slab(lining, s*4.59, -4.68, .224, .239, .213, 33.251)
            slab(lining, s*3.563, -4.05, .192, .191, 41.607, 49.531)
            for j in range(7):
                z = 4.105+j*4.027
                bars.box((s*3.279, -4.678, z), (2.624, .042, .04))
        for y, half, z0, z1 in ((-4.32, 4.268, 33.847, 38.302), (-3.672, 3.591, 38.858, 41.289)):
            for i in range(-4, 5):
                slab(bars, half*i/5, y, .071, .116, z0, z1)
            for i in range(1, 4):
                bars.box((0, y, z0+(z1-z0)*i/4), (half*2, .109, .064))
        for i in range(-5, 6):
            lining.box((i*1.38, -6.032, 38.187), (.11, 3.921, .192))
        balcony(frame, X, Y, 11.852, 11.852, 33.839, height=1.065, pitch=1.438,
                width=.098, levels=(.357, .582, .801))
    copies(side, [placement((X, Y, 0), i*pi/2) for i in range(4)])
    copies(dial_pointers(web), [m @ placement((0, 0, 45.624))
                                for m in sides(X, Y, 8.146, 8.146)])

    def square(half, z):
        return [(X+half*s, Y+half*t, z) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    lantern(tower, web, "钟楼攒尖顶", square(3.934, 50.265), square(.406, 54.041), (7,)*4)
    slab(metal, X, Y, .926, .926, 53.941, 54.315)
    frame.cylinder(X, Y, 54.129, 56.079, .053, 8)
    tower.finish()


def classroom_sash(poses, web):
    kit = Assembly("文波楼 · 教室")
    pane = kit.part("钢窗与玻璃", "tvGlass")
    recess = kit.part("深色窗框", "deepGlass")
    lintel = kit.part("窗台", "enamelWhite")
    rail = kit.part("铝合金分格", "bridgeSteel")
    if web:
        slab(pane, 0, -.032, 2.874, .146, 0, 2.762)
    else:
        slab(recess, 0, -.038, 2.944, .123, -.029, 2.802)
        slab(pane, 0, -.094, 2.759, .073, .071, 2.692)
        lintel.box((0, -.097, -.095), (3.089, .359, .176))
        for x in (-1.334, 1.334, -.479, .479):
            slab(rail, x, -.132, .062, .086, .03, 2.712)
        for z in (1.873, 2.511):
            rail.box((0, -.134, z), (2.779, .11, .072))
        for s in (-1, 1):
            rail.box((s*.924, -.129, .543), (.937, .076, .055))
            slab(recess, s*.544, -.162, .047, .119, .611, 1.533)
    copies(kit, poses)


def teaching_bars(site, web, windows):
    body = site.part("教室与实验楼 · 外墙", "tvWhite")
    cap = site.part("屋檐收边", "paleGranite")
    deck = site.part("屋面", "cityShade")
    moulding = site.part("墙面线脚", "granite")
    base = site.part("深灰勒脚", "jhWindow")

    def bar(x0, x1, y0, y1, *, top=ROOF):
        rectangle(body, x0, x1, y0, y1, .047, top-.27)
        rectangle(deck, x0-.033, x1+.033, y0-.033, y1+.033, top-.32, top-.139)
        rectangle(base, x0-.042, x1+.042, y0-.042, y1+.042, .034, .714)
        for a, b, c, d in ((x0, y0, x1, y0), (x1, y0, x1, y1),
                            (x1, y1, x0, y1), (x0, y1, x0, y0)):
            cap.beam((a, b, top-.118), (c, d, top-.118), .358, .275)
            if not web:
                for z in (5.897, 10.699, 15.523, top-1.115):
                    moulding.beam((a, b, z), (c, d, z), .124, .116)

    # The gap between the east classroom range and the spine is open to
    # the sky. Two full-height cross wings form its north and south ends.
    bar(-34.413, -2.569, FRONT, -26.924)
    bar(23.338, 48.669, FRONT, -26.784)
    bar(-1.614, 21.167, -27.387, -10.882, top=21.73)
    bar(4.117, 25.286, 17.106, 36.769, top=21.734)
    bar(-43.17, 48.593, -10.991, 17.193)
    bar(-45.91, 48.957, 36.688, 51.412)
    east_eave = 21.571
    bar(37.388, 48.838, 17.083, 36.791, top=east_eave)
    rectangle(body, 25.171, 37.655, 36.441, 53.992, .033, ROOF-.207)
    rectangle(deck, 25.124, 37.702, 36.474, 54.029, ROOF-.233, ROOF-.128)
    cap.box((31.389, 54.012, 21.569), (12.489, .381, .286))
    # Curved stair landing on the inner east face of the southern court.
    landing = [(17.92, -27.22)] + [(18.267+7.345*cos(pi*(j/14-.5)),
                                    -18.922+8.277*sin(pi*(j/14-.5))) for j in range(15)]
    body.prism(landing, .031, 21.481)
    cap.prism([(x+.128, y) for x, y in landing], 21.441, 21.872)

    def row(x0, x1, y, count, angle=0, levels=FLOORS, scale=1):
        for i in range(count):
            v = x0+(x1-x0)*(i+.5)/count
            x, yy = (v, y) if angle in (0, pi) else (y, v)
            for z in levels:
                windows.append(placement((x, yy, z), angle, scale=(scale, 1, 1)))

    # Each of the three west returns has a different rhythm. The front
    # pair of arches and the glazed gable of the middle stairs are separate.
    row(-34.231, -3.573, FRONT, 7, levels=FLOORS[-1:])
    row(23.785, 48.713, FRONT, 6, levels=FLOORS[-1:])
    arches = (-31.722, 46.137)
    for x in arches:
        for z in FLOORS[1:3]:
            windows.append(placement((x, FRONT, z), scale=(.795, 1, 1)))
    sash("文波楼 · 首层拱窗", [placement((x, FRONT, 0)) for x in arches],
         2.371, .984, 3.412, 1.19, web, trim="paleGranite", glass="tvGlass")
    if web:
        # Retain the stone jambs over the ends of the simplified transoms.
        jamb = site.part("首层拱窗 · 石套", "paleGranite")
        for x in arches:
            for sign in (-1, 1):
                slab(jamb, x+sign*1.238, FRONT-.033, .105, .179, .975, 3.421)
    row(-46.132, -31.391, -34.413, 2, -pi/2, scale=.624)
    row(-46.304, -26.801, 48.669, 4, pi/2)
    row(-24.528, -2.652, -26.924, 5, pi)
    row(26.43, 48.413, -26.784, 5, pi)
    row(-43.131, -2.169, -10.991, 9)
    row(-43.048, 3.836, 17.193, 10, pi)
    row(25.303, 37.461, 17.193, 3, pi)
    row(26.014, 48.34, -10.991, 5)
    row(-10.733, 17.098, 48.593, 6, pi/2)
    row(17.504, 36.658, 48.838, 4, pi/2)
    row(17.593, 36.353, 37.388, 4, -pi/2, scale=.846)
    row(-45.752, 23.996, 51.412, 15, pi)
    row(25.395, 37.525, 53.992, 3, pi)
    row(37.891, 48.866, 51.412, 2, pi)
    row(37.48, 51.133, 48.957, 3, pi/2)
    row(-35.959, 4.018, 36.688, 9)
    row(25.5, 37.272, 36.441, 3)
    for x in (-1.614, 4.117, 25.286):
        a = pi/2 if x>10 else -pi/2
        y0, y1 = (-26.614, -11.028) if x<0 else (17.47, 36.713)
        row(y0, y1, x, 4, a, scale=.687)
    if not web:
        for j in range(7):
            y = 18.621+2.743*j
            moulding.box((43.22, y, east_eave-.134), (10.49, .051, .045))
        for x in (-32.051, -20.87, -9.689, 1.492, 12.673, 31.478):
            slab(body, x, 43.823, 3.713, 4.782, 21.474, 22.014)
            cap.box((x, 43.823, 22.061), (3.783, 4.829, .131))


def stairwell(site, x0, x1, y0, y1, web):
    wall = site.part("西楼梯间", "tvWhite")
    glass = site.part("西楼梯间 · 格窗", "wtGlass")
    frame = site.part("西楼梯间 · 窗框", "bridgeSteel")
    rectangle(wall, x0, x1, y0, y1, .041, ROOF+.017)
    for z in FLOORS:
        rectangle(glass, x0-.144, x0+.093, y0+.529, y1-.529, z, z+2.857)
        if not web:
            n = 20
            for y in (y0, y1):
                slab(glass, x0+1.278, y, 1.468, .141, z, z+2.817)
                for s in (-1, 1):
                    slab(frame, x0+1.278+.348*s, y, .044, .189, z-.024, z+2.845)
            for j in range(n):
                slab(frame, x0-.147, y0+.564+(y1-y0-1.128)*j/(n-1), .096, .061, z-.024, z+2.891)
            for f in (.34, .66):
                frame.box((x0-.142, (y0+y1)/2, z+2.86*f), (.13, y1-y0-.979, .062))


def roofs(site, web):
    # The north-south glazed gallery widens into a fan over the front
    # stairs. It meets a transverse pitched roof over the second range.
    stairwell(site, -46.97, -39.19, -2.162, 8.569, web)
    stairwell(site, -48.96, -36.363, 32.629, 44.44, web)
    lantern(site, web, "西北楼梯间采光顶",
            [(-48.911, 32.651, 21.649), (-36.413, 32.651, 21.649),
             (-36.413, 44.379, 21.649), (-48.911, 44.379, 21.649)],
            [(-45.55, 35.724, 24.918), (-39.775, 35.724, 24.918),
             (-39.775, 41.298, 24.918), (-45.55, 41.298, 24.918)], (6, 6, 6, 6))
    lantern(site, web, "横向采光廊",
            [(-46.873, -2.107, 21.485), (14.733, -2.107, 21.485),
             (14.733, 8.497, 21.485), (-46.873, 8.497, 21.485)],
            [(-43.163, 1.647, 24.869), (12.762, 1.647, 24.869),
             (12.762, 4.761, 24.869), (-43.163, 4.761, 24.869)], (38, 6, 38, 6))
    lantern(site, web, "纵向采光廊",
            [(-1.596, -36.219, 21.461), (21.414, -36.219, 21.461),
             (22.596, 50.989, 21.461), (17.014, 50.989, 21.461)],
            [(.672, -34.561, 25.201), (19.79, -34.561, 25.201),
             (20.924, 49.116, 25.201), (18.529, 49.116, 25.201)], (14, 49, 5, 49))
    curbs = site.part("楼顶绿化 · 压边", "paleGranite")
    lawn = site.part("楼顶绿化 · 绿篱", "pineNeedles")
    for j in range(3):
        x = -29.284+9.824*j
        for k in range(2):
            y = -42.145+6.456*k
            slab(curbs, x, y, 8.39, 5.608, 21.503, 21.834)
            slab(lawn, x, y, 7.927, 5.21, 21.799, 21.915)
    if not web:
        vents = site.part("平台 · 通风百叶", "tvSteel")
        for j in range(4):
            x = 27.494+j*3.165
            slab(curbs, x, 9.407, 2.794, 7.55, 21.462, 22.183)
            for i in range(16):
                vents.box((x, 5.968+i*.453, 22.209), (2.551, .234, .123))


def front_galleries(site, web):
    panel = Assembly("文波楼 · 竖向石柱")
    face = panel.part("挂板", "tvWhite")
    edge = panel.part("分缝", "granite")
    slot = panel.part("方窗玻璃", "wtGlass")
    bars = panel.part("窗框", "jhWindow")
    _wall(face, (0, 0, 0), 2.748, .823, 13.463, 1.998, [_opening(0, 1.155, 11.239, 12.696)])
    slab(slot, 0, .257, 1.206, .114, 11.189, 12.78)
    if not web:
        for z in (5.773, 10.687):
            edge.box((0, 0, z), (2.757, .042, .042))
        slab(bars, 0, .187, .069, .112, 11.2, 12.734)
        bars.box((0, .194, 12.087), (1.189, .127, .056))

    panes = site.part("连窗 · 面玻璃", "tvGlass")
    jambs = site.part("连窗 · 钢框", "jhWindow")
    fins = site.part("连窗 · 挡板", "tvWhite")
    stone = site.part("连窗 · 底台", "paleGranite")
    plaques = []
    for x, count in ((-16.372, 5), (33.433, 4)):
        width = (count+1)*4.424
        slab(panes, x, -47.228, width, 1.049, .582, 15.466)
        slab(stone, x, -47.887, width+1.464, 2.374, .032, .906)
        slab(fins, x, -48.081, width+1.211, 2.593, 15.235, 15.815)
        for sign in (-1, 1):
            slab(fins, x+sign*(width/2-.246), -47.857, 1.683, 2.187, .048, 13.604)
        for i in range(count):
            plaques.append(placement((x+4.424*(i-(count-1)/2), -48.766, 0)))
        for level in (6.112, 10.514, 13.481):
            jambs.box((x, -47.748, level), (width, .208, .181))
        if not web:
            for i in range(count+1):
                u = x+4.424*(i-count/2)
                for sign in (-1, 1):
                    slab(jambs, u+sign*.336, -47.756, .065, .091, .823, 15.243)
                for z in (2.785, 5.11, 8.76, 12.12):
                    jambs.box((u, -47.812, z), (1.698, .135, .064))
            for i in range(count*3+4):
                u = x+width*(i/(count*3+3)-.5)
                slab(jambs, u, -47.797, .069, .137, 13.372, 15.398)
            jambs.box((x, -47.762, 14.58), (width-.074, .098, .072))
    copies(panel, plaques)


def entrance(site, web):
    shell = site.part("中厅墙体", "tvWhite")
    coping = site.part("中厅 · 檐口", "paleGranite")
    pane = site.part("门厅 · 中空玻璃", "tvGlass")
    shade = site.part("门厅 · 内门", "deepGlass")
    door = site.part("门厅 · 门窗框", "bridgeSteel")
    apron = site.part("波澜广场 · 门前台阶", "granite")
    curtain = site.part("电梯井 · 铝型材", "jhWindow")
    # The upper two storeys and fascia project over the recessed entrance.
    rectangle(shell, -2.674, 23.432, -42.136, -26.805, .033, 21.455)
    rectangle(shell, -2.688, 23.485, FRONT-.026, -41.975, 8.947, 21.624)
    rectangle(shade, 4.722, 18.961, -42.264, -42.051, 1.019, 9.487)
    rectangle(apron, -2.835, 23.536, -49.95, -41.956, .036, 1.224)
    _stairs(apron, 11.787, -49.874, 15.576, 1.162, 4.931, 8, .051)
    for i in range(7):
        x = 5.972+i*2.117
        slab(door, x, -42.289, .134, .162, 1.061, 9.071)
        if not web and i:
            slab(door, x-1.094, -42.367, .071, .219, 1.12, 4.416)
            for s in (-1, 1):
                slab(coping, x-1.094+s*.163, -42.41, .048, .362, 2.166, 3.071)
    for z in (4.361, 5.337, 7.987):
        door.box((11.955, -42.31, z), (13.114, .14, .116))
    rectangle(shell, 5.293, 19.452, -47.386, -46.745, 9.054, 11.022)
    rectangle(pane, 4.77, 18.962, -47.075, -46.768, 11.022, 14.448)
    for i in range(9):
        slab(door, 5.422+i*1.662, -47.086, .093, .183, 11.014, 14.558)
    for i in range(3):
        x = 7.512+i*4.248
        slab(pane, x, -46.906, 3.08, .167, 16.723, 19.307)
        if not web:
            for s in (-1, 1):
                slab(door, x+s*.528, -46.997, .079, .116, 16.7, 19.381)
            door.box((x, -46.992, 18.482), (3.12, .078, .081))
    for z in (14.547, 15.647, 20.358):
        coping.box((11.49, -46.901, z), (14.653, .409, .19))
    text = site.part("门厅 · 文波楼", "bronze")
    text.local_frame = "micro"
    raised_inscription(text, "文波楼"[::-1], 0, -47.401, 10.062, 2.419, .001229,
                       .014 if web else .094, center_x=12.166, face_only=web)

    rectangle(pane, 18.373, 23.451, -48.174, -41.73, 1.182, 25.238)
    for i in range(10):
        curtain.box((20.936, -48.156, 1.702+2.454*i), (5.173, .241, .158))
    for i in range(4):
        slab(curtain, 18.41+1.655*i, -48.166, .123, .185, 1.081, 25.366)
    if not web:
        for i in range(5):
            for s in (-1, 1):
                rectangle(curtain, 18.253 if s<0 else 23.322, 18.53 if s<0 else 23.556,
                          -48.251, -41.73, 1.472+i*4.816, 1.769+i*4.816)
        for i in range(7):
            y = -48.041+.994*i
            for x in (18.367, 23.449):
                slab(curtain, x, y, .087, .108, 1.164, 25.187)

    # Rounded translucent stair drum abuts the square entrance at its left.
    n = 9 if web else 28
    line = [(-2.609+8.667*j/n, -47.597-2.358*sin(pi*j/n)) for j in range(n+1)]
    path = [*line, (6.057, -41.372), (-2.608, -41.372)]
    pane.prism(path, 1.054, 20.11)
    # The stone spandrels project on the returns as well as the curved front.
    rim = [(x + .023*(x-1.724), y-.173) for x, y in path]
    for z in (1.391, 5.717, 10.367, 15.108, 19.885):
        shell.prism(rim, z-.629, z+.652)
    if not web:
        for i in range(n+1):
            if i%2:
                continue
            x, y = line[i]
            slab(door, x, y, .083, .103, 1.068, 20.074)
        for s, x in ((-1, -2.615), (1, 6.052)):
            for i in range(5):
                slab(door, x, -47.381+1.189*i, .115, .078, 1.168, 20.029)

    rectangle(pane, -1.881, 23.353, -46.581, -35.757, 21.34, 25.177)
    rectangle(coping, -2.33, 23.835, -47.514, -35.326, 24.963, 25.341)
    rectangle(shell, -2.768, 24.169, -48.867, -35.149, 25.257, 25.837)
    rectangle(coping, -2.899, 24.324, -48.953, -35.076, 25.701, 25.928)
    if not web:
        for i in range(17):
            x = -1.733+i*1.557
            slab(curtain, x, -46.584, .102, .124, 21.302, 25.248)
            curtain.box((x, -48.048, 25.251), (.147, 2.014, .195))
        for z in (22.101, 23.721, 24.604):
            curtain.box((10.769, -46.609, z), (25.193, .14, .086))


def build(web=False):
    ground("文波楼 · 广场平台", 109.73, 120.9, y=-2.26, level=.093, material="paleGranite")
    site = Assembly("文波楼")
    windows = []
    teaching_bars(site, web, windows)
    classroom_sash(windows, web)
    roofs(site, web)
    front_galleries(site, web)
    entrance(site, web)
    clocktower(web)
    site.finish()
