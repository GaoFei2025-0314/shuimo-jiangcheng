"""武汉学院陈一丹伉俪图书馆 · 东门至西侧水院，单位米。

The tiled square and the two different porticoes follow the campus aerials
and way 1537388860. The Tripo scan foreshortened one axis and incorporated
part of the lake. Fit its eaves independently in plan and section, then
reopen the stepped east entrance. Storey heights are photo estimates.
"""
from math import pi

from mathutils import Matrix

from civic import _stairs
from gardens import Assembly, loft, rails, slab
from hankou_facades import Repeat, seams
from industrial import ground
from mesh import placement
from tower import raised_inscription

CENTRE = 3.21
EAST = CENTRE - 33.63
WEST = CENTRE + 33.63
HEIGHT = 34.31
PLAZA = 5.06
TOP = 44.63
SIGNS = (-1, 1)

REFERENCE = (Matrix.Translation((0, CENTRE, TOP)) @ Matrix.Rotation(-pi/2, 4, "Z")
             @ Matrix.Diagonal((140.2, 89., 75., 1)) @ Matrix.Translation((-.062, .004, -.3034)))
DIRECTION = (-.514, -1, .371)
SUN = (.476, .817, -1)
DETAILS = (
    ("entry", "东门 · 层叠门框与天井", (0, -25.74, 17.1), (.07, -1, .063), 62.36),
    ("lake", "西侧 · 临水柱廊", (-3.1, 33.12, 18.6), (.63, 1, .27), 92.39),
    ("light", "天窗 · 菱格采光顶与错缝红饰", (0, CENTRE, 37.22), (.21, -.38, 1), 96.3),
)


def portal(site, web):
    ashlar = site.part("东门 · 浅色石材", "tvWhite")
    granite = site.part("东门 · 铺地与台阶", "paleGranite")
    border = site.part("东门 · 压顶与嵌条", "tvSteel")
    glass = site.part("门厅 · 通高玻璃", "tvGlass")
    frame = site.part("门厅 · 格栅", "deepGlass")
    wooden = site.part("东门 · 短枋", "qcWood")
    plaque = site.part("东门 · 题名底板", "bridgeSteel")
    lettering = site.part("东门 · 金色馆名", "plaqueGold")
    slab(granite, 0, -23.08, 38.87, 23.51, .018, PLAZA)
    slab(granite, 0, -40.62, 36.35, 12.7, .008, .209)
    for x, w in ((-13.26, 7.81), (0, 10.25), (13.26, 7.81)):
        _stairs(ashlar, x, -34.63, w, PLAZA-.166, 10.23, 14 if web else 30, base=.18)
        if not web:
            for i in range(30):
                z = .18 + (PLAZA-.166)*(i+1)/30
                slab(granite, x, -44.856+i*.341, w-.076, .071, z-.043, z+.018)
    for s in SIGNS:
        x = 7.21*s
        slab(granite, x, -36.58, 4.27, 6.34, .146, PLAZA+.64)
        slab(border, x, -36.73, 4.49, 6.22, PLAZA+.521, PLAZA+.781)
        slab(frame, x, -39.86, 2.94, .158, 1.16, 4.62)
        slab(ashlar, x, -40.15, 3.78, 1.428, .174, 1.36)
        if not web:
            for dx in (-1, 1):
                rails(border, [(x+dx*1.978, -39.68, PLAZA+.757),
                               (x+dx*1.978, -34.6, PLAZA+.757)],
                      height=.847, pitch=.626, width=.057)

    # Four receding lintels. The last one meets the glazed lobby.
    start = EAST
    for i, (half, soffit) in enumerate(((18.18, 27.37), (15.62, 25.41),
                                        (13.24, 23.51), (10.47, 21.63))):
        y = start + i*4.27
        for s in SIGNS:
            slab(ashlar, s*(half+19.61)/2, y+2.14, 19.61-half, 4.31, PLAZA-.125, HEIGHT-.24)
        slab(ashlar, 0, y+2.147, 2*half+.41, 4.316, soffit, HEIGHT-.122-i*.021)
        slab(border, 0, y+.157, 2*half+.031, .406, soffit-.071, soffit+.472)
        if not web:
            slab(wooden, 0, y+2.192, 2*half+.01, 3.64, soffit-.053, soffit+.023)
            for j in range(-int(half/.732), int(half/.732)+1):
                slab(wooden, .732*j, y+2.125, .251, 3.884, soffit-.419, soffit+.036)
    lobby = EAST+16.798
    slab(glass, 0, lobby+.202, 23.134, .551, PLAZA-.018, 26.98)
    for z in (9.26, 13.83, 18.4):
        slab(border, 0, lobby-.18, 21.478, .519, z-.253, z+.344)
        if not web:
            slab(ashlar, 0, lobby-.423, 21.576, .159, z-.091, z+.271)
    for j in range(-7, 8):
        slab(frame, j*1.446, lobby-.061, .106, .173, PLAZA-.01, 21.77)
    pyramid = site.part("门厅 · 玻璃锥", "jhDial")
    ribs = site.part("门厅 · 锥体斜肋", "steel")
    slab(border, 0, -19.2, 7.782, 7.781, PLAZA-.046, PLAZA+.39)
    tip = (0, -19.2, 11.03)
    ring = [(3.63*s, -19.2+3.63*t, PLAZA+.31) for s, t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    pyramid.solid([*ring, tip], [(3, 2, 1, 0), *((i, (i+1)%4, 4) for i in range(4))])
    for i, a in enumerate(ring):
        b = ring[(i+1)%4]
        ribs.beam(a, tip, .157)
        if not web:
            mid = tuple((v+w)/2 for v, w in zip(a, b))
            for corner in (a, b):
                ribs.beam(mid, tuple((v+w)*.5 for v, w in zip(tip, corner)), .1)
    slab(plaque, 0, EAST-.109, 8.727, .248, 29.128, 32.752)
    for text, z, gap, scale in (("陈一丹伉俪", 31.636, 1.482, .001317),
                                ("图书馆", 30.058, 2.746, .001426)):
        raised_inscription(lettering, text[::-1], 0, EAST-.239, z, gap, scale, .051,
                           face_only=web)
    if not web:
        for sign in SIGNS:
            for offset in (10.62, 25.66):
                slab(wooden, sign*offset, EAST-.058, 1.228, .268, 30.23, 31.46)
        for j in range(-5, 6):
            slab(border, j*3.242, -29.22, .043, 10.889, PLAZA-.019, PLAZA+.022)


def stacks(site, web):
    white = site.part("书库 · 浅灰墙体", "tvWhite")
    panels = site.part("书库 · 石材分格", "paleGranite")
    glass = site.part("书库 · 蓝灰窗带", "wtGlass")
    dark = site.part("书库 · 窗框", "deepGlass")
    trim = site.part("书库 · 白色竖向遮阳", "tvWhite")
    metal = site.part("书库 · 过梁", "tvSteel")
    slab(white, 0, 9.411, 39.123, 45.782, .025, HEIGHT-.175)
    slab(white, 0, CENTRE, 67.407, 67.394, HEIGHT-.761, HEIGHT)
    slab(metal, 0, CENTRE, 67.642, 67.632, HEIGHT-.043, HEIGHT+.393)
    for s in SIGNS:
        slab(white, s*26.44, CENTRE, 14.38, 67.26, .027, HEIGHT-.279)
        slab(glass, s*33.561, CENTRE, .357, 44.924, 11.169, 34.162)
        slab(trim, s*33.936, CENTRE, 1.186, 27.974, 23.632, 24.454)
        for j in range(-7, 8):
            z = 24.144 if abs(j) <= 4 else 11.234
            slab(trim, s*33.861, CENTRE+j*2.987, 1.344, 1.55, z, 34.397)
        for i in range(-3, 4):
            slab(dark, 33.796*s, CENTRE+i*4.319, .451, .344, 11.216, 23.851)
        if not web:
            for j in range(-17, 18):
                slab(metal, 33.766*s, CENTRE+j*.784, .174, .075, 11.267, 23.756)
            for j in range(1, 9):
                slab(metal, 33.732*s, CENTRE, .102, 27.329, 11.526+j*1.348, 11.602+j*1.348)
            x = 33.63*s
            for a, b in ((EAST+.077, CENTRE-22.474), (CENTRE+22.474, WEST-.077)):
                seams(panels, ((x,a,12.129),(x,b,12.129),(x,b,34.283),(x,a,34.283)),
                      10, 33, offset=s*.009, width=.031)
            for y in (EAST, WEST):
                x1, x2 = (19.431*s, 33.592*s)
                seams(panels, ((x1,y,12.43),(x2,y,12.43),(x2,y,33.357),(x1,y,33.357)),
                      12, 31, offset=(-s if y == WEST else s)*.009, width=.028)
    # The lake elevation has a glazed recess and a low, independently
    # supported colonnade. It has no second grand staircase.
    slab(glass, 0, 32.07, 39.36, .684, .017, 26.94)
    slab(white, 0, 34.453, 39.264, 4.772, 26.32, 34.104)
    slab(metal, 0, WEST-.027, 39.645, .425, 25.94, 26.738)
    for i in range(-8, 9):
        slab(dark, i*2.349, 32.426, .112, .223, .028, 26.493)
    for i in range(1, 7):
        slab(dark, 0, 32.409, 38.972, .169, i*4.112, i*4.112+.231)
    slab(white, 0, 40.274, 35.634, 10.137, 5.229, 7.264)
    slab(metal, 0, 40.282, 35.856, 10.334, 7.21, 7.459)
    for x in (-16.11, -10.48, -5.245, 5.245, 10.48, 16.11):
        slab(white, x, 43.926, 1.611, 1.485, .023, 5.473)
    slab(panels, 0, 38.421, 42.522, 16.367, .015, .457)
    slab(metal, 0, WEST+.11, 10.38, .27, 27.925, 31.934)
    for text, z, pitch in (("陈一丹伉俪", 30.736, 1.781), ("图书馆", 29.08, 3.121)):
        raised_inscription(white, text[::-1], 2, -WEST-.245, z, pitch, .001307, .042, face_only=web)


def wings(site, web):
    white = site.part("两翼 · 低层外墙", "tvWhite")
    roof = site.part("两翼 · 屋面", "paleGranite")
    wall = site.part("两翼 · 墙根", "granite")
    dark = site.part("两翼 · 窗框", "jhWindow")
    glass = site.part("两翼 · 带窗", "wtGlass")
    metal = site.part("两翼 · 金属压顶", "tvSteel")
    red = site.part("两翼 · 红色屏风", "chuLacquer")
    lattice = site.part("两翼 · 临水花格", "jhTrim")
    for s in SIGNS:
        slab(wall, s*32.343, -3.234, 19.537, 85.417, .018, 3.176)
        slab(white, s*31.011, -2.564, 25.02, 88.227, 3.146, 12.052)
        slab(white, s*22.186, -39.531, 7.407, 14.303, .02, 3.589)
        slab(roof, s*31.017, -2.551, 24.889, 88.073, 12.037, 12.132)
        for x in (18.518, 43.423):
            slab(white, s*x, -2.564, .313, 88.144, 11.942, 12.81)
            slab(metal, s*x, -2.564, .421, 88.484, 12.754, 12.965)
        for y in (-46.514, 41.393):
            slab(white, s*31.011, y, 25.131, .368, 11.827, 12.797)
            slab(metal, s*31.011, y, 25.391, .498, 12.741, 12.957)
        for z0, z1, y in ((.372, 2.914, -45.953), (5.261, 10.832, -46.69)):
            slab(glass, s*34.133, y, 16.219, .238, z0, z1)
            for j in range(-6, 7):
                slab(dark, s*34.133+j*1.316, y-.121, .091, .14, z0-.036, z1+.036)
            for z in (z0+.27, z1-.56):
                slab(dark, s*34.133, y-.104, 16.382, .133, z, z+.117)
        slab(glass, s*43.522, -4.273, .196, 76.475, 5.273, 10.849)
        slab(red, s*43.718, 7.376, .544, 47.219, 5.402, 10.772)
        slab(glass, s*32.488, 41.591, 9.817, .213, 2.412, 11.057)
        slab(white, s*32.473, 41.241, 11.64, 2.314, .034, 2.51)
        for i in range(-6, 7):
            slab(lattice, s*32.488+i*.748, 41.772, .143, .268, 2.451, 11.154)
        for j in range(11):
            slab(lattice, s*32.488, 41.722, 9.912, .171, 2.732+j*.779, 2.834+j*.779)
        if not web:
            for i in range(77):
                slab(red, s*44.043, 7.376+(i-38)*.611, .296, .159, 5.409, 10.771)
            for i in range(20):
                slab(dark, s*43.658, -41.981+i*1.3, .141, .104, 5.378, 10.864)
            for i in range(-11, 12):
                slab(wall, s*38.675, -2.561+i*3.862, 9.116, .041, 12.114, 12.154)


def skylight(site, web):
    stone = site.part("顶层 · 内收墙面", "paleGranite")
    tile = site.part("屋盖 · 青灰色金属板", "blueTile")
    edge = site.part("屋盖 · 压边", "tvSteel")
    skylight = site.part("天窗 · 玻璃", "wtGlass")
    lattice = site.part("天窗 · 交叉斜梁", "jhGranite")
    soffit = site.part("屋盖 · 深色檐底", "qcScreen")
    slab(stone, 0, CENTRE, 56.912, 56.912, HEIGHT+.17, 38.347)

    def square(r, z):
        return [(s*r, CENTRE+t*r, z) for s, t in ((-1,-1), (1,-1), (1,1), (-1,1))]

    loft(soffit, [square(36.748, 37.743), square(38.164, 38.451)])
    loft(edge, [square(38.168, 38.332), square(38.949, 39.65)])
    # Wrap each step around all four corners without internal end caps.
    def band(part, profile):
        points = [p for r, z in profile for p in square(r, z)]
        faces = []
        for i in range(len(profile)):
            a, b = i*4, (i+1)%len(profile)*4
            for j in range(4):
                k = (j+1)%4
                faces.append((a+j, a+k, b+k, b+j))
        part.solid(points, faces)

    for i in range(4):
        r, z = 38.773-i*3.414, 39.893+i*1.16
        band(tile, ((r-.198, z-.46), (r, z), (r-3.541, z+.216), (r-3.544, z-.521)))
        band(tile, ((r-3.211, z-.294), (r-3.473, z+1.153), (r-3.877, z+1.152),
                    (r-3.864, z-.275)))
    band(tile, ((25.251, TOP-.443), (25.123, TOP), (21.184, TOP), (21.027, TOP-.47)))
    band(edge, ((21.311, TOP-.513), (21.311, TOP+.071), (12.167, 40.093), (12.167, 39.612)))
    for j in range(4):
        edge.beam(square(38.692, 39.902)[j], square(25.121, TOP)[j], .384)
        lattice.beam(square(21.164, TOP)[j], square(12.186, 40.081)[j], .217)
    # A shallow central recess below the raised frame and diamond glazing.
    slab(skylight, 0, CENTRE, 24.841, 24.841, 39.581, 40.037)
    for i in range(-7, 8):
        off = i*3.102
        a, b = max(-12.31, off-12.31), min(12.31, off+12.31)
        for s in SIGNS:
            lattice.beam((a, CENTRE+s*(off-a), 40.088+s*.039),
                         (b, CENTRE+s*(off-b), 40.088+s*.039), .168, .21)
    cornice = Repeat("屋盖 · 四面出檐")
    window = cornice.part("方窗", "deepGlass")
    trim = cornice.part("包边", "tvSteel")
    wood = cornice.part("椽头", "timber")
    block = cornice.part("朱红装饰", "redPantile")
    join = cornice.part("立缝", "tvSteel")
    for i in range(19):
        x = (i-9)*2.589
        slab(window, x, -28.472, 1.84, .139, 34.656, 36.342)
        if not web:
            slab(trim, x, -28.559, .074, .104, 34.665, 36.4)
            slab(trim, x, -28.573, 1.921, .109, 35.748, 35.839)
    for i in range(4):
        radius = 37.066-i*3.414
        z = 39.893+i*1.16
        count = 9-i
        for j in range(count):
            x = (j-(count-1)/2)*7.268
            slab(block, x, -radius, 1.337, 3.119, z-.173, z+.388)
    if not web:
        for i in range(-43, 44):
            x = i*.829
            reach = max(28.223, abs(x))
            slab(wood, x, -(36.543+reach)/2, .283, 36.543-reach, 37.381, 37.814)
        for i in range(-22, 23):
            t = i/23
            join.beam((21.174*t, -21.174, TOP+.017), (12.192*t, -12.192, 40.111), .056)
    cornice.poses = [placement((0, CENTRE, 0), i*pi/2) for i in range(4)]
    cornice.link()


def build(web=False):
    ground("武汉学院 · 图书馆基座", 88.47, 94.324, y=-.172, level=.068, material="granite")
    site = Assembly("陈一丹伉俪图书馆")
    portal(site, web)
    stacks(site, web)
    wings(site, web)
    skylight(site, web)
    site.finish()
