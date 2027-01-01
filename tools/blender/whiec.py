"""武汉国际博览中心 · 十二座编钟展馆与汉厅

The entrance from Guobo Avenue faces -Y. The adjoining conference centre
and InterContinental hotel belong to whicc, rotated 180° at Y=290 metres.
The calibrated Tripo scan includes those buildings and a vertical backdrop.
Use its ring and roof pitches, with the two rows of six halls checked against
the aerial and OSM 404526056 / 404543602. Dimensions from CITIC Design
https://design.citic/portal/article/project_detail/id/756/cid/22.html
https://design.citic/portal/article/project_detail/id/3419/cid/22.html
"""
from math import cos, pi, radians, sin, tau

from gardens import Assembly, loft, slab
from industrial import copies, lettering, ribbon, shell
from mesh import Part, placement
from tower import raised_inscription


# The raw exhibition roof extremities are 0.829 units apart. The drum centre
# is at (-.025, 0) in the imported XY plane, before the quarter turn.
REFERENCE = (850, -90, (0, -21.25, -18.7))
DIRECTION = (.219, -1, .984)
DETAILS = (
    ("hall", "会展广场 · 汉厅与下沉花园", (0, 0, 23.8), (.365, -1, .391), 208),
    ("roofs", "编钟展厅 · 扇形光伏屋面", (228, -74, 22.6), (-.627, -.765, .914), 284),
)
BACKDROP = (.74, .738, .686, 1)
SUN = (-.612, .515, -1)
EXPOSURE = -.246
SIDES = (-1, 1)
PLATFORM = 7.0
RADIAL = (30, 50, 70, 90, 110, 130)


def polar(a, r):
    return r*sin(a), -r*cos(a)


def sector(part, degrees, inner, outer, z0, z1, count):
    angles = [radians(degrees*(2*i/count-1)) for i in range(count+1)]
    part.prism([*(polar(a, outer) for a in angles), *(polar(a, inner) for a in reversed(angles))],
               z0, z1)


def hall_roof(x, r):
    return 33.18 - 4.62*(x/37.6)**2 - 2.15*((r-267)/90)**2


def roof_point(u, t, dz=0):
    # Elliptic ends of each overhang, with a shallower outer edge.
    shape = (1-u*u)**.72
    x = u*(37.8-3.18*t)
    r = (341.2+14.8*shape)*(1-t) + (202.4-24.6*shape)*t
    return x, -r, hall_roof(x, r)+dz


def monitor_width(r):
    return 6.8 + (r - 217) * .195


def rail_foot(x, r, centre, web):
    if centre:
        # Each half of the skylight is planar across the pitch, while the
        # modules above it follow the barrel curve. Seat the rail on that facet.
        w = monitor_width(r)
        crown = hall_roof(0, r)
        return crown + 1.89 + (hall_roof(w, r) - crown) * abs(x) / w - .097
    # The map's coarser barrel has a longer chord between grid rows.
    return hall_roof(x, r) - (.426 if web else .071)


def mounting_rails(part, left, n, pitch, lo, hi, height, centre):
    """A pair of narrow cross rails under the modules in each trapezoidal bay."""
    for t in (.23, .77):
        r = lo + t * (hi - lo)
        rings = []
        for i in range(n + 1):
            x = left + i * pitch + (.213 if i == 0 else -.213 if i == n else 0)
            foot = rail_foot(x, r, centre, False)
            top = hall_roof(x, r) + height - .082
            rings.append([(x, -r - .064, foot), (x, -r + .064, foot),
                          (x, -r + .064, top), (x, -r - .064, top)])
        loft(part, rings)


def array_panel(part, u0, u1, a, b, height, web, centre=False):
    """Slope each panel with its own facet. A shallow pyramid flanks the raised central monitor."""
    surface = [[(x, -r, hall_roof(x, r)+height) for x in (u0, u1)] for r in (b, a)]
    if web:
        # Fold the visible edge down to the bearing instead of drawing both rails.
        foot = [(x, -a, rail_foot(x, a, centre, True)) for x in (u0, u1)]
        part.solid(surface[0] + surface[1] + foot, [(0, 1, 3, 2), (2, 3, 5, 4)])
    else:
        shell(part, surface, .111)


def photovoltaic(kit, web):
    panels = kit.part("光伏片", "blueTile")
    trim = kit.part("光伏压条", "tvSteel")
    rails = kit.part("光伏支架", "tvSteel")
    glazed = kit.part("高侧采光窗", "tvGlass")
    cowl = kit.part("三角形天窗", "paleGranite")
    # Rows widen in opposite directions on the central strip and lateral bays.
    rows = (217, 235, 253, 271, 289, 307, 325, 339)
    centre = (3, 5, 7, 9, 11, 13, 15)
    side = (6, 5, 4, 3, 2, 1, 0)
    top = []
    for r in rows:
        w = monitor_width(r)
        top.append([(w*u, -r, hall_roof(w*u, r)+1.89) for u in (-1, 0, 1)])
    shell(cowl, top[::-1], .45)
    for s in SIDES:
        path = [(s * (monitor_width(r) - .2), -r, hall_roof(monitor_width(r) - .2, r) + .61)
                for r in rows]
        ribbon(glazed, path, .52, 2.012)
    for j, (lo, hi) in enumerate(zip(rows, rows[1:])):
        for s in (-1, 0, 1):
            n = side[j] if s else centre[j]
            if not n:
                continue
            pitch = 3.30
            left = s*(34.61-pitch*n/2)-pitch*n/2
            count = (2 if not s else 1) if web else n
            h = .413 if s else 2.133
            if not web:
                mounting_rails(rails, left, n, pitch, lo, hi, h, not s)
            for i in range(count):
                u = left+i*pitch*n/count
                v = u+pitch*n/count
                array_panel(panels, u+.135, v-.135, lo+.383, hi-.383, h, web, centre=not s)
                if not web:
                    for k in range(1, 5):
                        r = lo + k*(hi-lo)/5
                        array_panel(trim, u+.12, v-.12, r-.046, r+.046, h+.044, False)


def exhibition_hall(web):
    """Build one 140 × 72 m clear-span box. Reuse it on both arms of the ring."""
    kit = Assembly("环形展馆")
    body = kit.part("展厅与幕墙", "tvGlass")
    skin = kit.part("弧形屋盖", "tvWhite")
    trim = kit.part("银灰包边", "paleGranite")
    crown = kit.part("檐沟", "tvSteel")
    entry = kit.part("展厅门楣", "jhRed")
    slab(body, 0, -272.5, 72.5, 140.5, PLATFORM, 24.69)
    slab(trim, 0, -272.5, 72.9, 141.2, 24.5, 25.29)
    xs = [36.23*i/4 for i in range(-4, 5)]
    shell(body, [[(x, -r, hall_roof(x, r)-.71) for x in xs]
                 for r in (342.5, 272.5, 202.5)], 9.26)
    for s in SIDES:
        slab(trim, s*35.99, -272.5, 1, 141.2, PLATFORM, 24.55)
    n, m = (8, 3) if web else (32, 14)
    grid = [[roof_point(2*i/n-1, j/m) for i in range(n+1)] for j in range(m+1)]
    shell(skin, grid, 1.72)
    for edge in (grid[0], grid[-1]):
        ribbon(crown, edge, .58, .64)
    slab(entry, 0, -201.81, 12.9, 1.04, 16.26, 21.67)
    for z in ((11.14, 15.71, 22.37) if web else (9.3, 11.14, 13.42, 15.71, 18, 20.3, 22.37)):
        slab(trim, 0, -202.11, 71.93, .41, z, z+.17)
    if not web:
        for i in range(-14, 15):
            slab(trim, 2.5*i, -202.07, .112, .49, PLATFORM, 24.54)
        for x in range(-30, 31, 10):
            slab(crown, x, -197.76, .58, .62, PLATFORM, hall_roof(x, 197.76)-1.58)
        for i in range(-3, 4):
            slab(crown, i*9, -342.79, 7.58, .71, PLATFORM, 15.71)
            slab(trim, i*9, -343.38, 8.61, 2.17, 15.63, 16.17)
        for u in range(-31, 32):
            ribbon(trim, [roof_point(u/32, j/m, .048) for j in range(m+1)], .095, .103)
    photovoltaic(kit, web)
    poses = []
    for s in SIDES:
        for i, degrees in enumerate(RADIAL):
            pose = placement((0, 0, 0), s*radians(degrees))
            poses.append(pose)
            if not web:
                code = ("A" if s>0 else "B")+str(i+1)
                sign = Part("环形展馆 / 编号 · "+code, "enamelWhite")
                lettering(sign, code, 0, -201.26, 19.09, 5.48, 3.54, .144)
                # The numbered entrance faces the internal ring, not the truck road.
                sign.instance([pose @ placement((0, -402.52, 0), pi)])
    copies(kit, poses)


def links(web):
    # Five triangular links per row, so the central entrance is kept open.
    kit = Assembly("展厅连接体")
    wall = kit.part("玻璃廊", "tvGlass")
    cap = kit.part("三角平屋面", "paleGranite")
    plate = [(-1.21, -210.2), (-22.83, -329.7), (22.83, -329.7), (1.21, -210.2)]
    wall.prism(plate, PLATFORM, 23.09)
    cap.prism([(x*1.057, y-.376) for x, y in plate], 22.92, 24.07)
    if not web:
        for dx in (-1, 1):
            cap.beam((dx*2.1, -221, 24.1), (dx*19.82, -327, 24.1), .85, .336)
        for i in range(4):
            slab(cap, 0, -329.93, 46.6, .41, 9+3.4*i, 9.29+3.4*i)
    copies(kit, [placement((0, 0, 0), s*radians(a+10)) for a in RADIAL[:-1] for s in SIDES])


def court(web):
    garden = Assembly("汉厅")
    shell_wall = garden.part("圆厅玻璃", "tvGlass")
    posts = garden.part("幕墙竖梃", "tvSteel")
    silver = garden.part("塔冠与平台", "tvWhite")
    grey = garden.part("裙房", "paleGranite")
    belt = garden.part("二层灯带", "deepGlass")
    deck = garden.part("连廊步道", "granite")
    n = 52 if web else 128
    shell_wall.cylinder(0, 0, .06, 14.14, 61.91, n)
    shell_wall.cylinder(0, 0, 14.22, 48.45, 65.72, n)
    silver.cylinder(0, 0, 13.85, 14.45, 66.32, n)
    silver.cylinder(0, 0, 47.93, 48.89, 66.58, n)
    for z in (15.75, 47.34):
        belt.cylinder(0, 0, z, z+.295, 66.14, n)
    grey.cylinder(0, 0, 48.88, 49.04, 63.75, n)
    slab(silver, 0, 0, 78.3, 77.6, 48.91, 50.4)
    for s in SIDES:
        slab(grey, 35.55*s, 0, 6.2, 60.11, 50.38, 51 if web else 50.86)
        if not web:
            for i in range(7):
                slab(posts, s*35.81, i*7.31-21.93, 4.89, 4.79, 50.83, 51)
    for i in range(3):
        a, b = 9.22+i*8.42, 14.83+i*8.42
        spiral = [(*polar(j*1.55*pi/(9 if web else 33), a+(b-a)*j/(9 if web else 33)), 50.497)
                  for j in range(10 if web else 34)]
        ribbon(grey, spiral, 2.46, .195)
    grey.cylinder(0, 0, 5.93, 6.94, 86, n)
    deck.cylinder(0, 0, 6.94, 7.09, 85.15, n)
    grey.cylinder(0, 0, 7.08, 7.19, 72.61, n)
    slab(belt, 0, -61.76, 19, 1.02, 7.18, 13.63)
    slab(silver, 0, -63.12, 22.47, 5.57, 13.17, 13.96)
    for s in SIDES:
        slab(silver, s*10.54, -64.91, .82, .76, PLATFORM, 13.8)
    if not web:
        for i in range(192):
            a = i*tau/192
            slab(posts, *polar(a, 62.1), .24, .34, 7.18, 14.)
        for z in (20.87, 26.68, 32.48, 38.3, 44.11, 49.99):
            ribbon(posts, [(*polar(tau*i/n, 66.2), z) for i in range(n+1)], .205, .189)
    fin = Part("汉厅 / 通高竖向遮阳翼", "tvSteel")
    slab(fin, 0, -66.25, .52 if web else .23, 1.34, 14.08, 50.79)
    nfin = 84 if web else 288
    fin.instance([placement((0,0,0), i*tau/nfin) for i in range(nfin)])
    walk = Assembly("汉厅与展馆")
    rail = walk.part("八条连桥 · 桥面", "tvWhite")
    span = walk.part("八条连桥 · 支墩", "paleGranite")
    slab(rail, 0, -108.91, 10.42, 48.91, 6.13, 7)
    for side in SIDES:
        slab(span, side*4.79, -108.91, .41, 48.91, 7., 7.97)
        for r in ((108.1,) if web else (84, 101, 118)):
            slab(span, side*3.2, -r, .91, 1.11, 0, 6.27)
    copies(walk, [placement((0, 0, 0), j*pi/4) for j in range(8)])
    plants = garden.part("下沉花园", "pineNeedles")
    plants.cylinder(0, 0, 0, .241, 129.87, 36 if web else 96)
    if not web:
        # Fine annular planting and the wavy path remain under the bridges.
        ribbon(grey, [(*polar(a, 104+9*sin(8*a)), .294)
                      for a in (i*tau/192 for i in range(193))], 3.61, .16)
        for i in range(48):
            a = i*tau/48
            if i%6:
                x, y = polar(a, 107+17*sin(3*a))
                plants.lathe([(1.83, 1.7), (4.07, 4.47), (3.53, 6.45), (.64, 8.8)],
                             center=(x, y, 0), sides=8)
                posts.cylinder(x, y, .12, 3.86, .26, 6)
        for i in range(19):
            slab(posts, i*1.05-9.45, -62.3, .112, .128, 7.18, 13.18)
        for i in range(4):
            ribbon(silver, [(*polar(i*pi/2+t*pi/128, 85.62), 8.01) for t in range(3,62)], .116)
        ribbon(silver, [(*polar(tau*i/n, 66.32), 50.69) for i in range(n+1)], .21, .23)
    return garden.finish()


def apron(web):
    """Parking level, the ring drive and two recessed arrivals at Guobo Avenue."""
    site = Assembly("国博大道")
    stone = site.part("平台", "paleGranite")
    walk = site.part("步道", "stone")
    lane = site.part("落客车道", "tvSteel")
    lip = site.part("路缘石", "tvWhite")
    panel = site.part("入口标识", "jhRed")
    # Leave the bay between A6 and B6 empty for the adjacent conference hall.
    angles = [radians(-140 + i*280/56) for i in range(57)]
    plot = [(x, max(-356, y)) for x,y in (polar(a, 377) for a in angles)]
    plot += [(111, 282), (96, 209), (67, 161), (38, 137.03), (0, 137.03),
             (-38, 137.03), (-67, 161), (-96, 209), (-111, 282)]
    base = Part("国博大道 / 下沉广场", "stone")
    base.prism(plot, -10, .086)
    base.finish()["terrain_skirt"] = True
    bay = Assembly("展厅场地")
    podium = bay.part("高架平台", "paleGranite")
    plinth = bay.part("车库入口", "tvGlass")
    street = bay.part("环路", "tvSteel")
    kerb = bay.part("外环路缘石", "tvWhite")
    n = 2 if web else 8
    sector(plinth, 10, 133.16, 363.1, 0, 6.32, n)
    sector(podium, 10, 131.85, 371, 6.11, 7, n)
    sector(street, 10, 346.5, 368.54, 6.985, 7.085, n)
    sector(street, 10, 136, 151.48, 6.989, 7.079, n)
    sector(kerb, 10, 368.85, 369.64, 6.98, 8.13, n)
    sector(kerb, 10, 131.63, 132.38, 6.92, 7.97, n)
    for i in range(-2 if web else -4, 3 if web else 5):
        a = radians(i*(4.28 if web else 2.17))
        slab(podium, *polar(a, 365.83), 1.75, 1.46, .02, 6.27)
    plants = bay.part("玻璃采光井与树池", "pineNeedles")
    if web:
        for s in SIDES:
            slab(plants, s*26.21, -165.8, 6, 21, 7., 7.39)
            slab(plinth, s*18.91, -165.8, 6.8, 13.11, 7, 9.83)
    else:
        for s in SIDES:
            slab(plants, s*26.21, -165.8, 6, 21, 7., 7.39)
            for i in range(3):
                plants.lathe([(1.42, 9), (2.11, 11.51), (.64, 13.42)],
                             center=(s*26.21, -172.5+6.33*i, 0), sides=8)
                kerb.cylinder(s*26.21, -172.5+6.33*i, 7.27, 10.44, .22, 6)
            slab(plinth, s*18.91, -165.8, 6.8, 13.11, 7, 9.83)
            slab(kerb, s*18.91, -165.8, 7.08, 13.49, 9.78, 9.99)
            slab(podium, s*16.7, -177.39, .24, .24, 7, 18.3)
            slab(kerb, s*16.7, -177.39, 3.72, .84, 18.1, 18.62)
        for r in (143.74, 357.74):
            for i in range(12):
                a = radians((i-5.5)*1.63)
                kerb.box((*polar(a, r), 7.103), (1.75, .148, .052), a)
    copies(bay, [placement((0,0,0), s*radians(a)) for a in RADIAL for s in SIDES])

    # The conference centre reaches the rear edge of the sunken garden.
    # Continue the ring on either side while preserving this indented end.
    skirt = [(0, 137.03), (38, 137.03), (67, 161), (96, 209), (111, 282), (209, 287),
             (229, 248), (144, 171), (83, 100), (44, 116), (0, 124)]
    for s in SIDES:
        stone.prism([(s*x, y) for x, y in skirt], .01, 6.98)
    lawn = [(85, 156), (97, 181), (113, 247), (125, 254), (191, 254),
            (207, 244), (146, 177), (112, 152)]
    park = site.part("与会议中心衔接的绿地", "pineNeedles")
    for s in SIDES:
        park.prism([(s*x,y) for x,y in lawn], 6.59, 7.23)
        if not web:
            for i in range(9):
                x, y = 96+8*i, 171.83+9.12*i
                park.lathe([(2.4, 8.), (4.1, 10.63), (.77, 13.3)], center=(s*x, y, 0), sides=8)
                stone.cylinder(s*x,y,6.87,9.42,.3,6)
    rear = [(-92, 109), (-62, 121), (-35, 126), (0, 126.72), (35,126), (62,121), (92,109)]
    ribbon(stone, [(x,y,6.51) for x,y in rear], 20.37, 1)
    ribbon(lane, [(x,y,7.014) for x,y in rear], 15.5, .121)
    sector(stone, 20, 131.85, 182.83, .01, PLATFORM, 10)
    sector(lane, 20, 136, 151.48, 6.99, 7.075, 10)

    login = Assembly("登录厅")
    glass = login.part("玻璃厅", "tvGlass")
    canopy = login.part("平屋檐", "paleGranite")
    slab(glass, 0, -252.17, 35.84, 89.84, 6.96, 19.72)
    slab(canopy, 0, -252.17, 38.17, 94.66, 19.66, 21.22)
    for s in SIDES:
        slab(canopy, 17.21*s, -252.17, .71, 88, 21, 21.71)
    if not web:
        for i in range(-8, 9):
            slab(canopy, 0, -252.17+5.21*i, 37.38, .28, 21.22, 21.37)
    copies(login, [placement((0, 0, 0), s*radians(15.71)) for s in SIDES])
    for s in SIDES:
        edge = [(s*x,y) for x,y in ((36,-171), (65.2,-181), (126.2,-346), (63,-339))]
        walk.prism(edge, .04, 6.977)
        for i in range(5):
            x = s*(25.6 + i*5)
            slab(stone, x, -219.1, 1.18, 1.38, 0, 6.73)
    slab(lane, 0, -259.04, 65.4, 164, .074, .151)
    for s in SIDES:
        for i in range(2):
            slab(lip, s*(6.12+12.45*i), -259.04, .39, 162.71, .14, .199)
        wall = [(s*x, y) for x, y in ((31,-182), (49,-301), (65,-337),
                                      (73,-331), (44,-182))]
        walk.prism(wall, .016, 6.61)
    for i in range(5):
        y = -203.83-23.86*i
        width = 55.71 + 5.75*i
        slab(lip, 0, y, width, 8.32, 5.38, 6.58)
        for s in SIDES:
            slab(stone, s*(width/2-3), y, 1.72, 7.86, .06, 5.49)
    slab(stone, 0, -183, 71.36, 6.72, .08, 6.985)
    slab(lip, 0, -187.19, 46.86, 1.76, 2.72, 7.53)
    slab(panel, -8.51, -188.21, 2.59, .38, 3.88, 6.49)
    if not web:
        raised_inscription(site.part("题名", "deepGlass"), "武汉国际博览中心"[::-1],
                           0, -188.21, 5.18, 1.987, .00183, .15, center_x=1.3)
    return site.finish()


def build(web=False):
    apron(web)
    exhibition_hall(web)
    links(web)
    return court(web)
