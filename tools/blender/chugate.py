"""磨山楚城 · 水陆两门、临湖曲墙与双阙。

The two high points on the multi-view model are .303 apart along its Y
axis. The surviving wall below them tapers into the trees. Use that tower
spacing, the 23.4 m overall height, the rear photo and the OSM waterfront
curve to recover the wall in plan. The landward return is an approximation.
"""
import bpy
from math import atan2, ceil, cos, hypot, pi, sin
from mathutils import Vector

from gardens import Assembly, arcade_body, balcony, elevation_prism, loft, slab, voussoirs
from mesh import Part, brick_courses, material, placement
from roofwork import dougong, swept, tablet, xieshan

REFERENCE = (40.92, -90, (-8.54, 12.12, -4.34))
DIRECTION = (-.454, -1, .293)
BACKDROP = (.779, .758, .678, 1)
EXPOSURE = -.217
SUN = (.712, .956, -.936)
DETAILS = (
    ("gate", "陆门 · 三券门与双阙", (0, .35, 11.75), (.212, -1, .069), 44.53),
    ("water", "水门 · 临湖歇山亭", (-44.397, 4.443, 7.471), (.992, .415, .291), 32.65),
    ("crest", "楚式双阙 · 鹿角脊饰", (0, -.69, 17.56), (-.36, -1., .376), 25.4),
)
SIDES = (-1, 1)
DECK = 9.456
LAKE = (-46.6, 5.94)


def copies(group, places):
    for part in group.parts.values():
        part.instance(places)


def pyramid(part, x, y, z, r, height):
    loft(part, [[(x+s*w, y+t*w, h) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for w, h in ((r, z), (.032, z+height))])


def crown(site, label, x, y, z, h):
    cap = site.part(label + " · 刹顶", "chuTile")
    slab(site.part(label + " · 承座", "chuLacquer"), x, y, .513, .513, z-.16, z+.34*h)
    slab(cap, x, y, .884, .884, z+.29*h, z+.44*h)
    pyramid(cap, x, y, z+.44*h, .411, .56*h)


def hip(group, label, web, x, y, z, span, rise, throat, curl):
    swept(group, label, web, x, y, z, span, throat, rise, curl, tile="chuTile",
          ridge="bronze", soffit="qcScreen", fascia="timber", thickness=.202,
          pitch=.231, compact=web)


def passage(site, x, width, depth, opening, spring, high, web, *, sill=0):
    wall = site.part("城砖券洞", "brownAshlar")
    if sill:
        slab(wall, x, 0, width, depth, -.134, sill)
    arcade_body(wall, x, width, -depth*.5, depth*.5, sill or -.134, spring, opening, high)
    lintel = site.part("券脸 · 楔石", "stone")
    r = opening/2
    band = .184 if sill else .313
    for s in SIDES:
        # The voussoirs are extruded towards -Y on *both* façades. Keep the
        # original projection and return the backs into the brickwork.
        face = s * depth*.5
        back, stone_depth = (.017, .211) if s < 0 else (.171, .191)
        voussoirs(lintel, x, face+back, spring, r, stone_depth, band)
        if not web:
            for a in SIDES:
                for j in range(ceil((spring-sill)/.374)):
                    base = sill + j*.374
                    slab(lintel, x+a*(r+(.083 if sill else .14)), face+s*.077, band-.014, .194,
                         base, min(spring, base+.361))


def battlements(group, x, y, w, d, z):
    wall = group.part("马面 · 女墙", "brownAshlar")
    line = group.part("压顶石", "wtStone")
    slab(line, x, y, w+.276, d+.231, z-.196, z+.083)
    for side in SIDES:
        edge = y+side*(d*.5-.24)
        slab(wall, x, edge, w, .48, z+.08, z+.832)
        count = round(w/2.02)
        for i in range(count):
            dx = x + (i-(count-1)/2)*w/count
            slab(wall, dx, edge, w/count*.66, .47, z+.824, z+1.45)
            slab(line, dx, edge, w/count*.692, .513, z+1.44, z+1.507)


def timber(group, x, y, w, d, z, high, bays, web, *, entry=False):
    """Front and back rails meet exposed red uprights and dark wooden screens."""
    shade = group.part("阁身", "qcScreen")
    bar = group.part("木构", "chuLacquer")
    cross = group.part("额枋", "qcWood")
    lattice = group.part("板扉 · 棂格", "timber")
    slab(shade, x, y, w, d, z, high+.381)
    for s in SIDES:
        edge = y+s*d/2
        for j in range(bays+1):
            dx = x+(j/bays-.5)*w
            slab(bar, dx, edge, .183, .23, z, high+.106)
            if j == bays:
                continue
            mid = dx+w/(2*bays)
            if entry and j == bays//2:
                slab(group.part("开门", "plaqueInk"), mid, edge+s*.026, w/bays-.18, .085, z, high-.817)
                continue
            slab(cross, mid, edge+s*.04, w/bays-.182, .13, z+.137, z+.628)
            for k in range(1, 4 if web else 8):
                slab(lattice, dx+w/bays*k/(4 if web else 8), edge+s*.058,
                     .046, .095, z+.638, high-.659)
            if not web:
                for k in range(5):
                    slab(lattice, mid, edge+s*.054, w/bays-.121, .105,
                         z+.63+k*.288, z+.68+k*.288)
        slab(bar, x, edge, w+.342, .254, high-.724, high-.532)
        slab(cross, x, edge, w+.66, .38, high-.213, high+.072)
        for dx in (-w*.5, w*.5):
            slab(bar, x+dx, y, .216, d+.353, high-.741, high-.541)


def lookout(web):
    upper = Assembly("陆门 · 双阙")
    deck = upper.part("挑台", "chuLacquer")
    brackets = upper.part("斗栱", "qcWood")
    fascia = upper.part("雕栏", "vermilion")
    hip(upper, "下层", web, 0, 0, 14.023, (9.94, 9.7), 1.393, (3.8, 4.12), .59)
    slab(deck, 0, 0, 4.039, 4.31, 15.047, 16.358)
    slab(deck, 0, 0, 5.291, 5.53, 16.352, 16.648)
    slab(brackets, 0, 0, 5.514, 5.796, 16.64, 16.957)
    timber(upper, 0, 0, 3.104, 3.76, 16.949, 20.021, 3, web)
    balcony(fascia, 0, 0, 5.107, 5.35, 16.87, height=1.12, pitch=1.864,
            width=.163, levels=(.27, .937))
    for side in SIDES:
        for x in SIDES:
            slab(deck, x*2.052, side*2.19, .204, .204, 16.763, 20.311)
            brackets.beam((x*1.356, side*1.484, 15.449), (x*2.51, side*2.721, 16.568), .317)
            if not web:
                dougong(brackets, x*2.046, side*2.198, 19.53, .893, web)
        if not web:
            slab(brackets, 0, side*1.92, 3.285, .121, 19.406, 19.457)
            for i in range(-10, 11):
                slab(deck, .232*i, side*2.682, .057, .081, 17.185, 17.826)
                slab(deck, side*2.554, .245*i, .057, .081, 17.185, 17.826)
    hip(upper, "上层", web, 0, 0, 20.239, (7.256, 7.74), 1.829, (.65, .65), .586)
    # Seat the finial on a cap spanning the 650 mm square opening.
    slab(deck, 0, 0, .798, .798, 21.837, 22.152)
    crown(upper, "双阙", 0, 0, 22.04, 1.36)
    # A pair of open bell frames below the outer corners.
    if not web:
        bell = upper.part("风铎", "bronze")
        for i in SIDES:
            for j in SIDES:
                bell.lathe([(.137, 20.052), (.184, 20.103), (.104, 20.263),
                            (.067, 20.316), (.028, 20.565), (.022, 20.682)],
                           (i*3.584, j*3.823, 0), sides=8)
    copies(upper, [placement((s*6.21, .426, 0)) for s in SIDES])


def antlers(site, web):
    part = site.part("门楼 · 鹿角脊饰", "bronze")
    slab(site.part("门楼 · 脊座", "timber"), 0, 0, 2.357, 1.406, 16.084, 16.402)
    slab(part, 0, 0, 2.192, 1.133, 16.29, 16.57)
    # Both elevations show the bronze sun face-on. Carry the disc and all
    # four antlers down into the seat instead of balancing them on the rim.
    n = 12 if web else 32
    for radius, depth in ((.623, .172), (.486, .218)):
        disc = [(radius*cos(i*2*pi/n), 16.918+radius*sin(i*2*pi/n)) for i in range(n)]
        elevation_prism(part, disc, -depth, depth)
    horn = [(.21, 16.508), (.753, 16.503), (1.126, 16.788), (1.198, 17.186),
            (1.124, 17.627), (1.333, 17.948), (1.151, 18.066), (.898, 17.673),
            (.984, 17.184), (.936, 16.912), (.677, 16.715), (.21, 16.666)]
    for face in SIDES:
        y = face*.329
        for s in SIDES:
            elevation_prism(part, [(x*s, z) for x, z in horn[::s]], y-.096, y+.096)
            for j in range(3 if not web else 1):
                part.beam((s*1.046, y, 17.073+j*.26), (s*.751, y, 17.289+j*.26), .096)


def flags(places, web):
    pole = Part("城上旗杆", "timber")
    silk = Part("楚旌 · 赭红", "chuLacquer")
    braid = Part("楚旌 · 金边", "ochre")
    pole.cylinder(0, 0, 0, 4.512, .049, 6 if web else 9)
    pole.lathe([(.052, 4.498), (.121, 4.552), (.018, 4.777)], sides=7)
    for part, a, b in ((silk, .081, 1.391), (braid, 1.383, 1.575)):
        line = [(u*.662, .139*sin(u*5), 4.38-u*.28) for u in (0, .296, .642, 1.)]
        loft(part, [[(x, y+dy, z-off) for dy, off in ((-.017, a), (-.017, b), (.017, b), (.017, a))]
                    for x, y, z in line])
    for part in (pole, silk, braid):
        part.instance(places)


def land_gate(web):
    group = Assembly("楚城 · 陆门")
    passage(group, 0, 5.17, 11., 3.94, 4.061, DECK, web)
    for s in SIDES:
        passage(group, s*5.175, 5.18, 11., 2.715, 2.849, DECK, web)
        # Both elevations show brick below the two slits. Scale off the
        # adjacent portals and the height of the main parapet.
        passage(group, s*9.961, 4.4, 11., .639, 2.184, DECK, web, sill=1.538)
    battlements(group, 0, 0, 24.32, 11., DECK)
    tablet(group, web, "楚城", (0, -5.564, 7.792), 3.29, 1.027,
           face="stone", trim="wtStone", letters="weatheredAshlar")
    tablet(group, web, "楚城", (0, -5.564, 7.792), 3.29, 1.027,
           side=2, face="stone", trim="wtStone", letters="weatheredAshlar")
    timber(group, 0, -.027, 19.66, 6.6, DECK+.077, 14.021, 9, web, entry=True)
    columns = group.part("游廊立柱", "chuLacquer")
    dou = group.part("挑枋", "timber")
    for s in SIDES:
        for x in (-10.12, -7.78, -5.133, -3.714, -1.251, 1.251, 3.714, 5.133, 7.78, 10.12):
            slab(columns, x, s*4.019, .193, .225, DECK, 14.28)
            if not web:
                dougong(dou, x, s*4.019, 13.32, .844, False)
        slab(columns, 0, s*4.02, 21.394, .37, 13.819, 14.071)
        slab(dou, 0, s*4.019, 3.09, .19, 14.034, 14.605)
    hip(group, "中殿", web, 0, 0, 14.34, (12.841, 10.874), 1.981, (2.226, 1.274), .473)
    slab(group.part("门额", "plaqueInk"), 0, -3.508, 3.322, .139, 12.207, 13.256)
    if not web:
        for s in SIDES:
            slab(group.part("门额镶边", "bronze"), 0, -3.596, 3.262, .037, 12.677+s*.426, 12.73+s*.426)
    antlers(group, web)
    lookout(web)
    flags([placement((x, -4.789, DECK+.111)) for x in (-10.077, -7.758, -5.06, 5.06, 7.758, 10.077)], web)
    group.finish()


def water_gate(web):
    y = 0.
    site = Assembly("楚城 · 水门")
    high = 8.84
    passage(site, 0, 8.884, 8.1, 2.753, 4.051, high, web)
    wall = site.part("水线 · 收分墙脚", "weatheredAshlar")
    trim = site.part("檐下花板", "plaster")
    frame = site.part("临水亭 · 木柱", "qcScreen")
    dou = site.part("临水亭 · 挑枋", "timber")
    for s in SIDES:
        for j in SIDES:
            px, py = s*3.53, j*3.66
            loft(wall, [[(px+i*a, py+k*b, z) for i, k in ((-1,-1),(1,-1),(1,1),(-1,1))]
                        for a, b, z in ((1.319, .949, -.163), (.927, .445, high-.072))])
            frame.cylinder(s*2.17, j*2.278, high, high+3.963, .171, 10)
            if not web:
                dougong(dou, s*2.17, j*2.278, high+3.19, .821, False)
        for z in (high+2.527, high+3.497):
            slab(frame, 0, s*2.277, 4.953, .284, z, z+.226)
            slab(frame, s*2.17, 0, .271, 5.14, z, z+.226)
        # The hip slopes up towards the centre. A ring of purlins transfers
        # it to all four post heads while leaving the pavilion open below.
        slab(dou, 0, s*2.278, 4.616, .216, high+3.918, high+4.42)
        slab(dou, s*2.17, 0, .201, 4.35, high+3.914, high+4.416)
        slab(trim, 0, s*2.27, 4.4, .188, high+2.693, high+3.544)
        slab(trim, s*2.16, 0, .18, 4.36, high+2.693, high+3.544)
        for i in range(-2, 3):
            slab(frame, .792*i, s*2.26, .119, .262, high+2.606, high+3.571)
            slab(frame, s*2.162, .806*i, .26, .133, high+2.613, high+3.635)
        crown(site, "水门", s*1.307, y, 15.052, 1.36)
    battlements(site, 0, 0, 8.965, 8.231, high)
    tablet(site, web, "楚城", (0, -4.106, 6.951), 2.71, .983, face="stone",
           trim="wtStone", letters="weatheredAshlar")
    # The landing-side photograph resolves the tablet border but not its text.
    slab(site.part("临水石额", "wtStone"), 0, 4.063, 2.654, .149, 6.343, 7.582)
    if not web:
        slab(site.part("临水石额 · 额心", "stone"), 0, 4.131, 2.437, .051, 6.462, 7.491)
    xieshan(site, "水门", web, 0, 0, high+3.942, (8.473, 8.27), (2.974, 3.28),
            2.295, .576, tile="chuTile", ridge="timber", fascia="timber",
            soffit="qcScreen", thickness=.197, pitch=.232)
    copies(site, [placement((*LAKE, 0), -.508)])


def water_window(site, web, corners, length, center):
    """One small vaulted reveal on the landing side of the battered wall.

    The side and lake photographs show two heads and a masonry sill above
    water. Their heights are estimated from the large arch. The unseen backs
    of the recesses are left solid.
    """
    stone = site.part("城身", "brownAshlar")
    rim = site.part("临湖券窗 · 砖拱", "weatheredAshlar")
    v = [Vector(p) for p in corners]
    sill, spring, radius = 1.19, 3.516, .659
    back = .735

    def point(x, depth, height):
        t = x/length
        bottom = v[0].lerp(v[1], t).lerp(v[3].lerp(v[2], t), depth)
        top = v[4].lerp(v[5], t).lerp(v[7].lerp(v[6], t), depth)
        return top if height is None else bottom.lerp(top, (height-bottom.z)/(top.z-bottom.z))

    def ring(x, low, high=None, a=back, b=1):
        return [point(x, a, low), point(x, b, low), point(x, b, high), point(x, a, high)]

    left, right = center-radius, center+radius
    loft(stone, [ring(x, v[0].z, a=0, b=back) for x in (0, length)])
    loft(stone, [ring(x, v[0].z, sill) for x in (0, left, right, length)])
    for pair in ((0, left), (right, length)):
        loft(stone, [ring(x, sill) for x in pair])
    n = 8 if web else 12
    angles = [pi*i/n for i in range(n+1)]
    loft(stone, [ring(center-radius*cos(t), spring+radius*sin(t)) for t in angles])

    def wedge(t):
        return [point(center-r*cos(t), depth, spring+r*sin(t))
                for r, depth in ((radius, .989), (radius, 1.014),
                                 (radius+.249, 1.014), (radius+.249, .989))]

    if web:
        loft(rim, [wedge(t) for t in angles])
    else:
        for a, b in zip(angles, angles[1:]):
            loft(rim, [wedge(a+.006), wedge(b-.006)])


def wall_run(site, web, stations, *, windows=()):
    # Keep the masonry, walk and merlons continuous around each bend. The
    # outer and inner parapets follow the same centre line as the stair treads.
    stone = site.part("城身", "brownAshlar")
    line = site.part("走道 · 铺地", "weatheredAshlar")
    edge = site.part("垛口", "brownAshlar")
    top = site.part("垛口压顶", "wtStone")
    staff = []
    def normal(a, b):
        x, y = b[0]-a[0], b[1]-a[1]
        length = hypot(x, y)
        return -y/length, x/length
    normals = [normal(a, b) for a, b in zip(stations, stations[1:])]
    def offset(i):
        a, b = normals[max(0, i-1)], normals[min(i, len(normals)-1)]
        d = 1+a[0]*b[0]+a[1]*b[1]
        return ((a[0]+b[0])/d, (a[1]+b[1])/d)
    for idx, (a, b) in enumerate(zip(stations, stations[1:])):
        x0, y0, h0 = a
        x1, y1, h1 = b
        length, angle = hypot(x1-x0, y1-y0), atan2(y1-y0, x1-x0)
        tx, ty = cos(angle), sin(angle)
        def point(u, v, dz):
            return x0+(x1-x0)*u-ty*v, y0+(y1-y0)*u+tx*v, h0+(h1-h0)*u+dz
        def edge_point(i, width, ground):
            x, y, h = stations[i]
            dx, dy = offset(i)
            return x+dx*width, y+dy*width, -.198 if ground else h-.142
        vtx = [edge_point(i, v, ground) for ground, w in ((True, 2.642), (False, 2.119))
               for i, v in ((idx, -w), (idx+1, -w), (idx+1, w), (idx, w))]
        if idx < len(windows):
            water_window(site, web, vtx, length, windows[idx])
        else:
            loft(stone, [vtx[:4], vtx[4:]])
        count = max(1, ceil(abs(h1-h0)/(.383 if web else .168)))
        for i in range(count):
            x, y, z = point((i+.5)/count, 0, -.136)
            line.box((x, y, z), (length/count+.103, 4.241, .351), angle)
        for side in SIDES:
            v = side*1.902
            edge.beam(point(-.057, v, .315), point(1.057, v, .315), .441, .93)
            qty = max(1, round(length/2.21))
            for i in range(qty):
                x, y, z = point((i+.5)/qty, v, 1.002)
                edge.box((x, y, z), (length/qty*.64, .438, .632), angle)
                if not web:
                    top.box((x, y, z+.328), (length/qty*.672, .491, .077), angle)
        if length>4:
            staff.append(placement(point(.5, -1.49, -.104), angle+.142))
    flags(staff, web)


def build(web=False):
    land_gate(web)
    water_gate(web)
    site = Assembly("楚城 · 临湖城垣")
    wall_run(site, web, [(-43.38, 4.61, 8.84), (-39.87, 2.71, 7.41), (-34.67, .32, 5.91),
                         (-28.67, -1.254, 5.91), (-22.61, -1.60, 6.39),
                         (-17.03, -1.01, 7.81), (-11.87, -.515, DECK)], windows=(2.811, 1.116))
    wall_run(site, web, [(11.894, .083, DECK), (17.53, .24, 8.671), (23.61, .593, 8.65),
                         (30.83, 1.27, 7.156), (37.17, 2.643, 7.143), (44.83, 4.256, 6.27),
                         (52.31, 6.482, 5.753), (58.87, 10.464, 4.46), (62.48, 13.59, 3.7)])
    blocks = site.finish()
    if not web:
        ashlar = material("brownAshlar").copy()
        ashlar.name = "楚城 · 砂岩砌块"
        ashlar["ashlar_course"] = True
        brick_courses(ashlar, width=.894, height=.343, mortar=.017, relief=.017)
        for obj in bpy.context.scene.objects:
            if obj.get("ink_material") == "brownAshlar":
                obj.data.materials[0] = ashlar
    return blocks
