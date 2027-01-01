"""中华路趸1 · 武昌中华路码头的江上候船室及登船廊桥.

The 90 × 16 m pontoon has a lower waiting hall, an upper service floor
and an open observation deck. Align the Tripo hull and the shore end of
its pier separately from the outliers in the water. +Y faces the river.
Roof lights, freeboard and the 38 m gangway are scaled from the photos.
"""
from math import cos, pi, sin, sqrt, tau

from mathutils import Matrix

from crossings import repeat, segment
from gardens import Assembly, loft, slab
from mesh import Part, placement
from tower import raised_inscription


REFERENCE = (Matrix.Translation((0, 0, .87)) @ Matrix.Rotation(-pi/2, 4, 'Z')
             @ Matrix.Scale(90, 4) @ Matrix.Translation((.17, 0, .0415)))
DIRECTION = (.53, -1, .43)
SUN = (.48, .57, -1)
EXPOSURE = .087
BACKDROP = (.152, .265, .301, 1)
DETAILS = (
    ("river", "临江 · 观景层与靠泊位", (4.7, 3, 5.64), (.365, 1, .145), 32.1),
    ("pier", "岸侧 · 廊桥与屋顶天窗", (-15.75, -8.33, 4.9), (-.69, -1, .99), 35.6),
)
SIDES = (-1, 1)
GANGWAY = -18.


def rounded(w, d, radius, web):
    n = 2 if web else 6
    return [(x + radius*cos(a+pi*i/(2*n)), y + radius*sin(a+pi*i/(2*n)))
            for a, x, y in [(0, w/2-radius, d/2-radius), (pi/2, -w/2+radius, d/2-radius),
                            (pi, -w/2+radius, -d/2+radius), (3*pi/2, w/2-radius, -d/2+radius)]
            for i in range(n+1)]


def hull(site, web):
    for name, key, bottom, top, w, d in [
            ("钢趸船", "tvScreen", -.449, .741, 89.81, 15.92),
            ("白色舷缘", "tvWhite", .706, .853, 90., 16.),
            ("防滑甲板", "patina", .849, .87, 89.96, 15.96)]:
        site.part(name, key).prism(rounded(w, d, 1.024, web), bottom, top)
    capstan = Assembly("中华路 · 卧式绞关")
    frame = capstan.part("轴座", "steel")
    slab(frame, 0, 0, 2.95, 1.68, 0, .126)
    for side in SIDES:
        slab(frame, side*.97, 0, .305, 1.07, .12, .966)
    drum = Part("中华路 · 绞盘", "tvSteel")
    drum.lathe([(.594, 0), (.594, .13), (.39, .132), (.39, 1.421),
                (.594, 1.429), (.594, 1.563)], sides=8 if web else 16)
    if not web:
        drum.cylinder(0, 0, -.149, 1.712, .146, 12)
    ends = [(s*40.85, v*4.55, .87) for s in SIDES for v in SIDES]
    repeat(capstan, [placement(p) for p in ends])
    drum.instance([segment((x-.782, y, z+.73), (x+.782, y, z+.73), 1.563) for x, y, z in ends])
    bollard = Part("中华路 · 系缆柱", "tvScreen")
    for x in (-.26, .26):
        bollard.lathe([(.118, 0), (.118, .369), (.169, .371), (.169, .46)], (x, 0, 0), sides=7)
    bollard.instance([placement((x, side*7.47, .87)) for x in range(-42, 43, 6)
                      for side in SIDES if x != GANGWAY or side == 1])
    fender = Part("中华路 · 防撞垫", "shadow")
    slab(fender, 0, 0, .62, .21, -.62, .36)
    fender.instance([placement((x, 7.968, .409)) for x in range(-42, 43, 3)])
    posts = []
    guard = site.part("甲板端栏杆", "tvWhite")
    for s in SIDES:
        for z in (1.354, 1.951):
            slab(guard, s*44.76, 0, .058, 14.16, z, z+.056)
            for v in SIDES:
                slab(guard, s*41.345, v*7.06, 6.87, .058, z, z+.056)
        for i in range(-6, 7):
            posts.append(placement((s*44.76, i*1.171, .866)))
        for v in SIDES:
            for i in range(5):
                posts.append(placement((s*(37.925+i*1.36), v*7.06, .866)))
    post = Part("中华路 · 栏柱", "tvWhite")
    slab(post, 0, 0, .078, .078, 0, 1.13)
    post.instance(posts)


def halls(site, web):
    ochre = site.part("候船厅", "ochre")
    for z, end, width in ((.86, 3.988, 70.4), (4.037, 6.858, 72.11)):
        slab(ochre, 0, 0, width, 9.32, z, end)
    for s in SIDES:
        loft(ochre, [[(x*s, y*s, z) for x, y in ((32., -5.33), (end, -5.33),
                                                   (end, 5.33), (32., 5.33))]
                      for z, end in ((.86, 36.31), (6.88, 38.19))])
    window = Assembly("中华路 · 临水玻璃")
    slab(window.part("压条", "tvWhite"), 0, 0, 1.877, .103, 0, 1.604)
    slab(window.part("窗洞", "deepGlass"), 0, -.036, 1.818, .091, .048, 1.554)
    if not web:
        slab(window.part("下悬窗", "tvGlass"), 0, -.079, 1.764, .034, .091, .537)
        slab(window.part("横梃", "bridgeSteel"), 0, -.097, 1.805, .039, .544, .596)
    panes = []
    doors = []
    for angle in (0, pi):
        s = 1 if angle == 0 else -1
        for z, low in ((1.693, True), (4.71, False)):
            for i in range(-16, 17):
                x = 1.912*i
                if (low and i in (-10, -4, 4, 11)) or (not low and i in (-3, 3)):
                    doors.append(placement((x*s, -4.684*s, .862 if low else 4.098), angle))
                elif not (low and i in (-11, -5, 5, 12)):
                    panes.append(placement((x*s, -4.687*s, z), angle))
            for k in SIDES:
                for x in (33.28, 35.2):
                    panes.append(placement((s*k*x, -5.345*s, z), angle))
    repeat(window, panes)
    door = Assembly("中华路 · 登船门")
    slab(door.part("门框", "tvWhite"), 0, 0, 1.686, .162, 0, 2.412)
    for side in SIDES:
        slab(door.part("玻璃", "tvGlass"), side*.405, -.071, .743, .084, .105, 2.33)
        if not web:
            slab(door.part("推杆", "paleGranite"), side*.405, -.131, .74, .05, .95, 1.06)
    repeat(door, doors)
    for base, w, d in ((3.691, 60.21, 12.79), (6.518, 77.11, 12.314)):
        site.part("红色腰线", "jhRed").prism(rounded(w, d, 1.35, web), base, base+.172)
        site.part("挑檐", "enamelWhite").prism(rounded(w-.11, d-.12, 1.31, web), base+.164, base+.393)
        site.part("露台", "oldOchre").prism(rounded(w-.161, d-.15, 1.321, web), base+.387, base+.418)
    for side in SIDES:
        slab(site.part("观景平台", "timber"), 0, side*5.53, 69.84, 1.117, 6.936, 6.96)
        for z in (7.142, 7.661, 8.009):
            slab(site.part("观景栏杆", "tvSteel"), 0, side*5.83, 74.32, .072, z, z+.053)
    bars = Part("中华路 · 观景层栏柱", "steel")
    for s in SIDES:
        slab(bars, 0, s*5.83, .055, .066, 6.913, 8.046)
    bars.instance([placement((1.492*i, 0, 0)) for i in range(-25, 26)])

def canopy(site, web):
    white = site.part("白色顶棚", "tvWhite")
    white.prism(rounded(80.51, 14.56, 1.85, web), 9.642, 9.822)
    for s in SIDES:
        slab(white, 0, s*7.22, 34.1, 1.492, 9.646, 9.812)
    # Seen from the air there are three large skylights on the centreline,
    # plus two smaller circles flanking each outer one.
    lights = [(0, 0, 2.372)] + [(18.82*s, 0, 2.71) for s in SIDES]
    lights += [(13.74*s, v*3.41, 1.508) for s in SIDES for v in SIDES]
    for x, y, r in lights:
        n = 12 if web else 28
        white.cylinder(x, y, 9.818, 9.857, r+.114, n)
        site.part("天窗", "tvGlass").cylinder(x, y, 9.852, 9.876, r, n)
        if not web:
            for i in (-.52, 0, .52):
                slab(white, x+i*r, y, .057, 2*r*sqrt(1-i*i), 9.874, 9.9)
                slab(white, x, y+i*r, 2*r*sqrt(1-i*i), .057, 9.874, 9.9)
    # Repeating V frames span the open viewing deck. Inboard rows use
    # a darker finish, matching the shadows behind the first truss.
    bay = Assembly("中华路 · 三层")
    for side in SIDES:
        for layer in range(1 if web else 2):
            frame = bay.part("三角支撑", "tvWhite" if not layer else "tvSteel")
            y = side*(5.937-2.29*layer)
            for sign in SIDES:
                frame.beam((0, y, 6.828), (sign*1.875, y+side*.438, 9.684), .156)
            if not web:
                frame.beam((0, y, 6.839), (0, y+side*.431, 9.706), .068)
    repeat(bay, [placement((1.875+3.75*i, 0, 0)) for i in range(-10, 10)])
    for s in SIDES:
        for side in SIDES:
            white.beam((s*36.18, side*5.357, .876), (s*39.128, side*5.84, 9.651), .211)
            white.beam((s*36.62, side*5.41, 6.655), (s*33.348, side*6.29, 9.68), .176)
    sign = Part("中华路 · 船名", "jhRed", local_frame="micro")
    raised_inscription(sign, "1趸路华中", 0, -6.313, 7.688, 1.756, .001367, .069, face_only=web)
    sign.instance([placement((0, 0, 0), pi)])
    if not web:
        # Keep the open V frames visible between the red letters.
        for z in (7.37, 8.01):
            white.box((0, 6.158, z), (8.39, 0.208, 0.057))
        buoy = Part("中华路 · 救生圈", "tvRed", smooth_angle=48)
        loops = []
        for j in range(17):
            a = tau*j/16
            loops.append([((.281+.059*cos(k*tau/7))*cos(a), .059*sin(k*tau/7),
                           (.281+.059*cos(k*tau/7))*sin(a)) for k in range(7)])
        loft(buoy, loops, cap=False)
        clips = site.part("救生圈托夹", "tvSteel")
        positions = []
        for s in SIDES:
            for v in SIDES:
                for x in (7.52, 22.49, 32.08):
                    positions.append(placement((s*x, v*5.926, 7.62)))
                    for k in SIDES:
                        clips.box((s*x+k*.271, v*5.876, 7.685), (.054, .116, .076))
        buoy.instance(positions)


def gangway(site, web):
    deck = site.part("登船廊桥", "bridgeSteel")
    white = site.part("廊桥端框", "tvWhite")
    slab(deck, GANGWAY, -26.64, 6.79, 38.72, .56, .886)
    slab(site.part("廊桥顶棚", "granite"), GANGWAY, -26.64, 7.41, 38.72, 4.106, 4.28)
    panel = Assembly("中华路 · 登船连廊")
    girder = panel.part("廊架", "tvWhite")
    for side in SIDES:
        x = side*3.229
        for z in (1.049, 4.031):
            slab(white, x+GANGWAY, -26.64, .225, 38.72, z-.128, z+.111)
        for z in (1.443, 1.916):
            slab(deck, x+GANGWAY, -26.64, .064, 38.72, z, z+.08)
        for s in SIDES:
            girder.beam((x, 0, .959), (x, s*1.93, 4.118), .147)
        slab(girder, x, 0, .167, .148, .878, 4.178)
        for y in (-45.876, -7.456):
            slab(white, x+GANGWAY, y, .174, .177, .809, 4.184)
        if not web:
            for i in range(-2, 2):
                slab(girder, x, .968*i, .058, .065, .874, 1.99)
    slab(girder, 0, 0, 6.54, .107, 3.971, 4.132)
    repeat(panel, [placement((GANGWAY, -46+(i+.5)*3.872, 0)) for i in range(10)])


def build(web=False):
    site = Assembly("中华路趸1")
    hull(site, web)
    halls(site, web)
    canopy(site, web)
    gangway(site, web)
    return site.finish()
