"""湖北中医药大学黄家湖校区图书馆 · 西向知书广场，单位米。

Align the Tripo study at the circular skylight and upper portal. Perspective
shortened its depth and tapered its piers. The actual side elevations have
straight corners and fourteen central window bays. Restore the two low wings
and their open returns to the stepped outline in the orthophoto.
"""

from math import cos, pi, sin, tau

from civic import _stairs
from gardens import Assembly, annulus, loft, slab
from industrial import copies, ground, shell
from mesh import placement
from tower import raised_inscription

REFERENCE = (142.8, -90, (1.16, -13.38, -.36))
DIRECTION = (.356, -1, .249)
DETAILS = (
    ("stair", "知书广场 · 三段台阶与玻璃门厅", (0, -31.56, 10.15), (.142, -1, .057), 41.37),
    ("oculus", "天圆地方 · 屋顶圆孔与两翼", (0, 0, 32.19), (.455, -.54, 1), 97.21),
    ("sign", "校名 · 双线压带和玻璃折面", (-.61, -33.87, 37.73), (-.119, -1, -.069), 46.01),
)
SUN = (-.589, .888, -.986)
EXPOSURE = -.147
BACKDROP = (.731, .741, .702, 1)
SIDES = (-1, 1)
HALF = 31.223
DEPTH = 35.632
PORTAL = 18.832
COURT = 11.79
LEVEL = 4.459
APRON = 2.382
ENTRANCE = 6.729
TOP = 43.524
SOFFIT = TOP-7.823
ROOF = TOP-1.463
BANDS = [TOP-1.109]+[TOP-6.816-i*LEVEL for i in range(8)]


def roof(site, web):
    deck = site.part("贯通门洞 · 天花与屋面板", "tvWhite")
    rim = site.part("圆洞 · 压边", "paleGranite")
    rails = site.part("圆洞 · 栏杆", "bridgeSteel")
    coffers = site.part("门洞 · 肋梁", "granite")
    air = site.part("屋顶 · 设备间", "paleGranite")
    vents = site.part("屋顶 · 百叶", "deck")
    n = 32 if web else 96
    annulus(deck, 9.638, 11.92, SOFFIT+.392, ROOF, n, square=True)
    annulus(rim, 9.539, 10.074, SOFFIT+.289, SOFFIT+.693, n)
    annulus(rim, 9.581, 10.011, ROOF-.241, ROOF+.226, n)
    if not web:
        for j in range(48):
            x, y = 9.776*cos(j*tau/48), 9.776*sin(j*tau/48)
            rails.cylinder(x, y, ROOF+.186, ROOF+1.247, .037, 8)
        for z in (.613, 1.232):
            annulus(rails, 9.732, 9.825, ROOF+z-.035, ROOF+z+.035, n)
    for s in SIDES:
        slab(deck, 0, s*20.505, 23.782, 17.257, SOFFIT+.382, ROOF-.019)
        slab(deck, 0, s*32.322, 2*PORTAL+.061, 6.681, SOFFIT, TOP+.026)
        slab(deck, 0, s*28.302, 2*PORTAL-.051, 1.818, SOFFIT+.015, ROOF-.064)
        for i in range(5):
            slab(coffers, (i-2)*4.597, s*32.582, .287, 5.933, SOFFIT-.173, SOFFIT+.124)
        if not web:
            for i in range(4):
                slab(coffers, 0, s*(12.859+i*4.779), 23.706, .452, SOFFIT+.105, SOFFIT+.548)
            for i in range(-3, 4):
                slab(coffers, i*2.929, s*20.528, .069, 17.128, SOFFIT+.324, SOFFIT+.505)
        slab(air, s*15.552, -.361, 6.792, 26.794, ROOF-.239, TOP+.686)
        slab(vents, s*15.552, -.361, 6.937, 26.954, TOP+.626, TOP+.841)
        if not web:
            for i in range(-7, 8):
                slab(vents, s*12.119, -.361+i*1.691, .101, 1.408, ROOF+.347, TOP+.172)
        slab(air, s*14.267, 18.944, 4.507, 9.563, ROOF-.254, TOP+.241)


def windows(web, rows, narrow):
    """Linked two- and four-light units for the wing and the reading rooms."""
    pane = Assembly("阅览室窗")
    frame = pane.part("内凹窗套", "paleGranite")
    glass = pane.part("玻璃", "tvGlass")
    bars = pane.part("铝梃", "bridgeSteel")
    slab(glass, 0, -.039, 2.873, .152, 0, 2.537)
    if not web:
        slab(pane.part("幕墙衬板", "granite"), 0, -.006, 3.427, .065, -.284, 3.103)
        slab(frame, 0, -.061, 3.088, .208, -.143, .013)
        slab(frame, 0, -.066, 3.139, .203, 2.514, 2.726)
        for s in SIDES:
            slab(frame, s*1.503, -.051, .163, .238, -.018, 2.562)
        for j in range(-1, 2):
            slab(bars, j*.728, -.121, .072, .107, -.012, 2.569)
        bars.box((0, -.151, 1.884), (2.933, .095, .074))
        bars.box((0, -.139, 2.414), (2.976, .104, .064))
        for k in range(3):
            bars.box((0, -.075, 2.753+.086*k), (2.662, .097, .037))
    copies(pane, rows)
    singles = Assembly("窄窗")
    slab(singles.part("深色玻璃", "jhWindow"), 0, -.038, .794, .167, .012, 2.423)
    if not web:
        sill = singles.part("石窗套", "tvWhite")
        sill.box((0, -.053, -.041), (.853, .278, .165))
        sill.box((0, -.125, 1.667), (.843, .097, .063))
    copies(singles, narrow)


def sides(site, web, rows, narrow):
    body = site.part("九层南北塔身", "tvWhite")
    courses = site.part("侧立面 · 横腰线", "bridgeSteel")
    panels = site.part("顶层 · 弧形玻璃退台", "tvGlass")
    sash = site.part("顶层 · 竖梃", "paleGranite")
    inner = site.part("天井内墙", "paleGranite")
    for s in SIDES:
        # The centre of the outer parapet follows the bow of the inner gallery.
        slab(body, s*(26.313+COURT)/2, 0, 26.313-COURT, 56.588, .033, ROOF+.002)
        slab(body, s*(HALF+PORTAL)/2, 0, HALF-PORTAL, 2*DEPTH, .057, TOP-6.266)
        slab(inner, s*15.203, 0, 6.947, 56.526, ROOF-.379, ROOF+.227)
        for q in SIDES:
            slab(body, s*(HALF+PORTAL-.026)/2, q*22.558, HALF-PORTAL-.071,
                 26.207, TOP-6.329, TOP)
            for i in range(5):
                y = q*(11.372+3.795*i)
                for j in SIDES:
                    narrow.append(placement((s*HALF, y+j*.603, TOP-5.602), s*pi/2))
            for i in range(7):
                for j in SIDES:
                    narrow.append(placement((s*HALF, q*27.019+j*.593, TOP-10.076-i*LEVEL), s*pi/2))
            for z in BANDS[1:]:
                courses.box((s*HALF, q*31.422, z), (.081, 8.405, .113))
        for i in range(-7, 7):
            y = (i+.5)*3.672
            for j in range(6):
                rows.append(placement((s*HALF, y, TOP-9.986-j*LEVEL), s*pi/2))
            if not web:
                for j in range(5):
                    if j==4 and abs(y)<22.41:
                        continue
                    rows.append(placement((s*COURT, y, TOP-13.968-j*LEVEL), -s*pi/2))
        arc = [(s*(HALF-.947-1.491*(i/12)**2), .79*i) for i in range(-12, 13)]
        bow = [(s*25.218, -9.481), *arc, (s*25.218, 9.481)]
        panels.prism(bow, TOP-6.376, TOP-.769)
        sash.prism([(x+s*.066, y*1.007) for x, y in bow], TOP-.819, TOP-.523)
        if not web:
            for x, y in arc[1::2]:
                slab(sash, x, y, .191, .092, TOP-6.337, TOP-.713)


def folds(site, web):
    skin = site.part("五折玻璃转角", "tvGlass")
    footing = site.part("折窗 · 柱脚", "paleGranite")
    lines = site.part("门洞 · 横向双缝", "bridgeSteel")
    groove = site.part("门洞 · 竖向分板", "granite")
    strip = (PORTAL-COURT)/5
    frames = Assembly("通高折窗")
    rib = frames.part("幕墙主肋", "jhWindow")
    return_bar = frames.part("横向扣条", "bridgeSteel")
    slab(rib, 0, .013, .162, .237, ENTRANCE-.854, SOFFIT+.141)
    for z in BANDS[2:]:
        if not web:
            return_bar.box((0, .671, z), (.141, 1.531, .123))
        rib.box((0, -.008, z), (strip+.154, .149, .157))
        if not web:
            for h in (.756, 2.871):
                return_bar.box((0, -.035, z+h), (strip+.106, .114, .071))
    poses = []
    for q in SIDES:
        for s in SIDES:
            for i in range(5):
                x = s*(PORTAL-strip*(i+.5))
                d = DEPTH-.214-1.586*i
                back = 27.392+.018*i
                slab(skin, x, q*(d+back)/2, strip+(.076 if i==4 else 0), d-back, .043, SOFFIT+.173)
                slab(footing, x, q*(d-.071), strip+.04, .747, APRON-.134, 4.383+.328*i)
                poses.append(placement((x, q*d, 0), pi if q>0 else 0))
            for z in BANDS:
                for offset in ((-.327, .327) if not web else (0,)):
                    lines.box((s*(HALF+PORTAL)/2, q*DEPTH, z+offset),
                              (HALF-PORTAL+.084, .178, .174 if not web else .255))
                    if not web:
                        lines.box((s*PORTAL, q*(DEPTH-.159), z+offset), (.147, .469, .142))
        for z in BANDS[:2]:
            for offset in ((-.327, .327) if not web else (0,)):
                lines.box((0, q*(DEPTH+.023), z+offset), (2*PORTAL+.021, .207, .179 if not web else .26))
        if not web:
            for i in range(-24, 25):
                x = i*(HALF-.053)/25
                at = SOFFIT+.037 if abs(x)<PORTAL else APRON-.02
                slab(groove, x, q*(DEPTH+.011), .024, .157, at, TOP-.039)
    copies(frames, poses)


def wings(site, web, rows, narrow):
    wall = site.part("低翼 · 石饰面", "tvWhite")
    edge = site.part("低翼 · 挑檐", "paleGranite")
    roof = site.part("低翼 · 屋面", "granite")
    shade = site.part("低翼 · 侧门大厅", "jhWindow")
    for s in SIDES:
        # The middle of each return stops well short of the outer edge.
        slab(wall, s*34.682, 0, 7.132, 22.79, .058, 13.588)
        slab(roof, s*34.677, 0, 6.921, 21.874, 13.372, 13.643)
        slab(shade, s*38.219, 0, .29, 15.07, .186, 8.53)
        slab(edge, s*38.997, 0, 1.779, 16.92, 8.463, 8.928)
        for i in range(-4, 5):
            slab(wall, s*38.38, i*1.827, .278, .162, .046, 8.686)
        for q in SIDES:
            y = q*22.789
            slab(wall, s*42.44, y, 22.653, 24.073, 3.914, 13.434)
            slab(edge, s*42.378, y, 22.891, 24.345, 13.276, 13.829)
            slab(roof, s*42.44, y, 21.918, 23.318, 13.783, 13.899)
            slab(shade, s*42.034, y, 21.446, 23.691, .061, 4.113)
            for i in range(5):
                slab(wall, s*53.186, y+(i-2)*5.654, 1.172, 1.205, .039, 4.146)
            for x in (34.051, 42.676, 51.421):
                slab(wall, s*x, q*34.253, 1.258, 1.084, .057, 4.075)
            for x in (34.826, 50.933):
                for side in SIDES:
                    for z in (6.897, 9.739):
                        narrow.append(placement((s*x+side*.49, q*34.8255, z),
                                                pi if q>0 else 0, (1.128, 1, .887)))
            for i in range(5):
                rows.append(placement((s*53.7665, y+(i-2)*4.575, 6.11), s*pi/2, (1.16, 1, 2.021)))
            if not web:
                for i in range(8):
                    slab(edge, s*53.838, y+(i-3.5)*2.984, .314, .263, 5.436, 11.753)
                for i in range(8):
                    slab(wall, s*53.582, y+(i-3.5)*3.088, .226, 1.121, 9.614, 10.446)
                for z in (4.75, 8.77, 12.02):
                    roof.box((s*42.44, q*34.848, z), (22.65, .085, .029))


def foyer(site, web):
    stone = site.part("门厅 · 台明与顶板", "paleGranite")
    pane = site.part("门厅 · 蓝玻璃", "wtGlass")
    grille = site.part("门厅 · 框格", "bridgeSteel")
    door = site.part("门厅 · 对开玻璃门", "deepGlass")
    hand = site.part("门厅 · 平台栏杆", "jhWindow")
    slab(stone, 0, 0, 23.692, 44.407, .041, ENTRANCE-.051)
    slab(pane, 0, 0, 23.622, 44.271, ENTRANCE-.084, 15.626)
    slab(stone, 0, 0, 23.781, 33.893, 15.469, 17.395)
    for s in SIDES:
        y = s*22.136
        for i in range(-6, 7):
            slab(grille, i*1.846, y, .111, .246, ENTRANCE-.124, 15.714)
        for i in range(8):
            z = ENTRANCE-.089 if i == 0 and s < 0 else 6.67+i*1.268
            grille.box((0, y, z), (23.558, .27, .109))
        # Only the west forecourt has the broad stair. Keep the less visible
        # garden-side opening at grade instead of mirroring the upper doors.
        sill = ENTRANCE if s<0 else .211
        if s>0:
            slab(stone, 0, 23.214, 7.421, 2.528, .061, sill)
        slab(door, 0, y+s*.174, 5.638, .371, sill-.127, sill+3.062)
        slab(grille, 0, y+s*.478, 5.833, 1.112, sill+3.04, sill+3.199)
        if not web:
            for i in range(-3, 4):
                slab(grille, i*.895, y+s*.363, .083, .119, sill-.112, sill+3.148)
                slab(grille, i*3.688, y+s*.062, .194, .223, 10.924, 15.749)
            for h in (.403, 2.184):
                grille.box((0, y+s*.371, sill+h), (5.512, .116, .083))
        canopy = [[(x, s*v, z) for x in (-11.845, 11.845)] for v, z in
                  ((16.751, 17.346), (22.439, 15.785))]
        if s<0:
            canopy.reverse()
        shell(stone, canopy, .276)
        if not web:
            for i in range(-6, 7):
                grille.beam((i*1.849, s*16.773, 17.35), (i*1.849, s*22.453, 15.789), .039)
            for j in range(1, 4):
                grille.box((0, s*(16.751+j*1.422), 17.346-j*.39), (23.671, .064, .044))
            for i in range(-8, 9):
                slab(hand, i*1.384, s*16.676, .076, .072, 17.334, 18.626)
            for z in (17.978, 18.593):
                hand.box((0, s*16.667, z), (23.614, .086, .074))


def stairs(site, web):
    tile = site.part("知书广场 · 大台阶", "paleGranite")
    edge = site.part("大台阶 · 侧墙与分缝", "granite")
    skylight = site.part("高窗 · 斜面玻璃", "wtGlass")
    bars = site.part("高窗 · 金属压边", "bridgeSteel")
    greenery = site.part("台阶 · 花池", "pineNeedles")

    def flight(y, width, rise, run, count, base):
        _stairs(tile, 0, y, width, rise, run, count, base)
        if not web:
            for j in range(count):
                z = base+rise*(j+1)/count
                edge.box((0, y-run+run*j/count+.03, z-.003), (width-.033, .073, .023))

    lower = 4.694
    slab(tile, 0, -34.827, 83.602, 8.239, .039, APRON)
    flight(-38.773, 84.419, APRON-.077, 5.772, 15, .068)
    slab(tile, 0, -29.718, 36.418, 15.418, .044, APRON-.023)
    flight(-30.782, 31.035, lower-APRON+.094, 6.124, 15, APRON-.108)
    slab(tile, 0, -26.343, 26.65, 9.143, APRON-.135, lower)
    flight(-24.409, 22.518, ENTRANCE-lower+.046, 5.245, 14, lower-.058)
    slab(tile, 0, -23.132, 23.608, 2.832, lower-.095, ENTRANCE)
    plants = Assembly("知书广场 · 球形绿篱")
    hedge = plants.part("剪形灌木", "pineNeedles")
    rings = [(-.224, .553), (.381, 1.052), (.926, .972), (1.512, .649), (1.742, .16)]
    n = 5 if web else 13
    loft(hedge, [[(r*cos(a), r*sin(a), z+.06*sin(i*7+j*3))
                  for i in range(n) for a in (i*tau/n+.124*j,)
                  for r in (w*(1+.132*sin(5*i+4*j)),)] for j, (z, w) in enumerate(rings)])
    if not web:
        leaves = plants.part("枝叶明暗", "ink")
        for i in range(9):
            a = i*tau/9
            leaves.lathe([(.231, -.03), (.396, .139), (.419, .432), (.217, .669)],
                         (.657*cos(a), .671*sin(a), .237+.186*sin(3*i)), 7)
    shrubs = []
    for s in SIDES:
        for x, yf, yb, bottom, top, width in (
                (19.267, -44.769, -38.618, .066, APRON, 3.082),
                (43.483, -44.802, -38.537, .068, APRON, 3.35),
                (10.828, -37.227, -30.586, APRON, lower, 2.552)):
            origin = s*x
            shell(edge, [[(origin+w, y, z+.61) for w in (-width/2, width/2)]
                         for y, z in ((yf, bottom), (yb, top))], .722)
            shell(greenery, [[(origin+w, y, z+.832) for w in (.144-width/2, width/2-.144)]
                             for y, z in ((yf+.067, bottom), (yb-.056, top))], .31)
            for i in range(3):
                t = (i+.5)/3
                shrubs.append(placement((origin, yf+t*(yb-yf), bottom+t*(top-bottom)+.762),
                                        origin+i*.961, (1.022, 1.144, .932+.113*sin(origin+i))))
        x = s*7.917
        for part, w, dz, depth in ((edge, 1.611, .235, .692), (skylight, 1.533, .312, .166)):
            lip = .079 if part==skylight else 0
            shell(part, [[(u+x, y, z+dz) for u in (-w, w)]
                         for y, z in ((-29.629+lip, lower+.195), (-24.346-lip, ENTRANCE+.119))], depth)
        for u in (-1.526, 1.526):
            bars.beam((x+u, -29.725, lower+.473), (x+u, -24.263, ENTRANCE+.483), .139)
        if not web:
            for j in range(6):
                bars.box((x, -29.588+j*1.036, lower+.512+j*.383), (3.12, .074, .082))
    copies(plants, shrubs)
    if not web:
        floodlights()


def floodlights():
    kit = Assembly("西广场 · 洗墙灯")
    stand = kit.part("灯杆与支架", "bridgeSteel")
    rim = kit.part("金属灯罩", "jhWindow")
    lens = kit.part("灯芯", "tvWhite")
    stand.cylinder(0, 0, APRON-.051, APRON+3.81, .061)
    stand.box((0, 0, APRON+3.13), (1.338, .087, .115))
    for u, v in ((-.596, 3.211), (0, 3.673), (.596, 3.211)):
        rim.beam((u, -.144, APRON+v-.034), (u, .236, APRON+v+.272), .374, .334)
        lens.beam((u, -.093, APRON+v+.038), (u, -.164, APRON+v-.052), .248)
    copies(kit, [placement((s*x, -37.063, 0)) for s in SIDES for x in (23.016, 28.812, 34.627)])


def lettering(site, web):
    signs = site.part("红色校名 · 湖北中医药大学", "jhRed")
    signs.local_frame = "micro"
    pitch = 5.314
    y = -32.39
    raised_inscription(signs, "湖北中医药大学"[::-1], 0, y, TOP+2.068, pitch,
                       .003447, .044 if web else .142, face_only=web, center_x=-.413)
    rack = Assembly("楼顶校名")
    metal = rack.part("框架与后斜撑", "jhWindow")
    for s in SIDES:
        slab(metal, s*1.213, .161, .077, .136, TOP-.088, TOP+3.715)
        metal.beam((s*1.213, .216, TOP+3.074), (s*1.213, 2.991, TOP-.047), .074)
    for z in ((1.019, 2.675) if web else (.475, 1.033, 1.536, 2.114, 2.756, 3.321, 3.675)):
        metal.box((0, .133, TOP+z), (2.972, .089, .034))
    if not web:
        for x in (-.672, 0, .672):
            slab(metal, x, .166, .038, .102, TOP+.387, TOP+3.705)
    copies(rack, [placement((i*pitch-.413, y, 0)) for i in range(-3, 4)])


def build(web=False):
    ground("湖中医图书馆 · 知书广场", 116.867, 92.217, y=-4.923, level=.092, material="granite")
    site = Assembly("湖北中医药大学图书馆")
    rows, narrow = [], []
    sides(site, web, rows, narrow)
    folds(site, web)
    wings(site, web, rows, narrow)
    windows(web, rows, narrow)
    roof(site, web)
    foyer(site, web)
    stairs(site, web)
    lettering(site, web)
    site.finish()
