"""Middle Han crossings. Metres along local Y, with a display datum at Z=0.

Register the multi-view meshes on the measured main spans. Recover the soffit
under the traffic and the open spaces in the arch from the side elevations.
The river level, lamp spacing, box sections and arch rise are photo estimates.
"""
from math import cos, pi, sin

from mathutils import Matrix

from crossings import SIDES, girder, register, repeat, road, segment, taper, tube
from gardens import Assembly, loft, slab
from mesh import Part, placement
from tower import raised_inscription


def register_deck(top, span, low, high, x, plane):
    return (Matrix.Translation((0, 0, top)) @ Matrix.Scale(span/(high-low), 4)
            @ Matrix.Translation((-x, -(low+high)/2, -plane)))


def hooked_lamps(label, xs, stations, top, web):
    lamp = Assembly(label + " · 弧臂路灯")
    mast = lamp.part("灯柱", "tvWhite")
    for x in xs:
        sign = 1 if x > 0 else -1
        path = [(x, 0, .1), (x, 0, 8.46)]
        count = 3 if web else 9
        for i in range(1, count+1):
            a = pi*.5*i/count
            path.append((x-sign*1.81*(1-cos(a)), 0, 8.46+1.81*sin(a)))
        path.append((x-sign*2.52, 0, 10.27))
        # For a curved tube use a YZ section, then rotate the assembly a quarter turn.
        tube(mast, [(0, -u, z) for u, _, z in path], .106 if web else .078, 5 if web else 9)
        slab(lamp.part("灯头", "plaqueGold"), 0, -x+sign*2.75, .29, .884, 10.15, 10.34)
        if not web:
            mast.cylinder(0, -x, .1, .64, .191, 8)
            mast.cylinder(0, -x, .62, 2.86, .131, 8)
    repeat(lamp, [placement((0, y, top), pi/2) for y in stations])


def tee_frame(top, web):
    pier = Assembly("知音桥 · 预应力刚构")
    foot = pier.part("空心主墩", "granite")
    taper(foot, [(0, 0, 17.8, 5.61, .76), (1.54, 0, 17.8, 5.61, .76),
                 (1.7, 0, 17.14, 4.82, .59), (top-7.36, 0, 17.14, 4.82, .59),
                 (top-6.69, 0, 18.02, 5.26, .63)])
    for side in SIDES:
        slab(pier.part("合缝", "bridgeSteel"), 0, side*2.421, .309, .081, 1.66, top-7.13)
    # The two 51.5 m arms are integral with the pier. A 32 m drop-in
    # section hangs between the two tips, clear of the navigation opening.
    n = 8 if web else 33
    sections = []
    for i in range(-n, n+1):
        y = i*51.5/n
        h = 1.81+5.41*(1-abs(i/n))**2
        sections.append([(x, y, top-z) for x, z in (
            (-9.57, .715), (9.57, .715), (9.57, 1.22), (8.65, h),
            (-8.65, h), (-9.57, 1.22))])
    loft(pier.part("变截面悬臂", "tvWhite"), sections)
    if not web:
        webbing = pier.part("节段分缝", "paleGranite")
        for i in range(-10, 11):
            y = 4.87*i
            h = 1.81+5.41*(1-abs(y)/51.5)**2
            for s in SIDES:
                webbing.beam((s*9.58, y, top-1.19), (s*8.65, y, top-h), .079, .072)
        ladder = pier.part("墩旁检修梯", "tvSteel")
        for s in SIDES:
            for side in SIDES:
                slab(ladder, s*10.041, side*.362, .062, .059, 1.7, top-.711)
            for i in range(51):
                slab(ladder, s*10.041, 0, .046, .746, 1.71+i*.345, 1.76+i*.345)
                if i % 9 == 0 and i < 32:
                    slab(ladder, s*9.29, 0, 1.59, .08, 1.71+i*.345, 1.794+i*.345)
    repeat(pier, [placement((0, side*67.5, 0)) for side in SIDES])


@register("zhiyinspan", "知音桥 · 江汉二桥双悬臂刚构",
          register_deck(20.4, 135, -.176, .212, -.004, .0172), (.89, -.61, .254),
          (("pier", "水面 · 主墩与悬臂", (0, -67.5, 15.5), (1, -.46, .037), 99),
           ("walk", "桥上 · 步道与弧臂路灯", (2.6, 6, 23.6), (.31, -1, .27), 44)))
def zhiyinspan(web=False):
    top, half = 20.4, 283.1
    group = Assembly("知音桥")
    road(group, -half, half, 26., top, 3, web, lane=3.2, median=.54, lamps=0, foot=2.5)
    hooked_lamps("知音桥", (-10.61, 10.61), [15.5+i*31 for i in range(-9, 9)], top, web)
    edge = group.part("外挑板", "tvWhite")
    slab(edge, 0, 0, 25.8, 2*half, top-.806, top-.441)
    for s in SIDES:
        slab(group.part("檐下管线", "tvSteel"), s*12.541, 0, .52, 2*half, top-.968, top-.793)
    tee_frame(top, web)
    spans = [(-16, 16)]
    for s in SIDES:
        stations = [119, 151.45, 184.35, 217.25, 250.15, half]
        spans.extend((s*a, s*b) for a, b in zip(stations, stations[1:]))
        slab(group.part("桥台", "granite"), 0, s*(half-1.47), 19.61, 2.93, 0, top-1.81)
    beams = group.part("挂梁与引桥", "paleGranite")
    slab_joint = group.part("伸缩缝", "tvSteel")
    for a, b in spans:
        length = abs(b-a)
        slab(beams, 0, (a+b)/2, 18.73, length-.036, top-1.825, top-.8)
        if not web:
            for x in range(-9, 10, 2):
                slab(beams, x, (a+b)/2, .64, length-.046, top-2.03, top-1.81)
        for y in (a, b) if a == -16 else (a,):
            slab(slab_joint, 0, y, 20.91, .169, top-.04, top+.011)
    supports = Assembly("知音桥 · 引桥")
    legs = supports.part("双柱墩", "granite")
    for s in SIDES:
        taper(legs, [(0, 5.27*s, 3.5, 3.7, .8), (top-4.91, 5.27*s, 3.5, 3.7, .8),
                     (top-3.7, 5.27*s, 6.44, 3.74, .66)])
    slab(legs, 0, 0, 19.45, 3.95, top-3.82, top-2.02)
    slab(supports.part("支座", "tvSteel"), 0, 0, 17.2, 2.43, top-2.05, top-1.801)
    repeat(supports, [placement((0, s*(151.45+i*32.9), 0)) for i in range(4) for s in SIDES])
    return group.finish()

# The 251 m opening is flanked by two 60.5 m reverse arches. The crest
# and the deck in the published elevation are about 45 and 15.5 m above
# the springing. Keep the paired 1 m chords 3.5 m apart vertically.
HALF_SPAN, RIB, SPRING, RISE = 125.5, 14.49, 6., 45.


def arch_height(y):
    return SPRING + RISE*(1-(y/HALF_SPAN)**2)


def truss_rods(name, rods, radius, web):
    bars = Part("长丰桥 · " + name, "archBlue", smooth_angle=53)
    if web:
        slab(bars, 0, 0, radius*2.15, radius*2.15, 0, 1.)
    else:
        bars.cylinder(0, 0, 0, 1., radius, 9)
    bars.instance([segment(a, b) for a, b in rods])


def main_arch(web):
    n = 42 if web else 126
    stations = [-HALF_SPAN+i*2*HALF_SPAN/n for i in range(n+1)]
    rib = Part("长丰桥 · 四管拱肋", "archBlue", smooth_angle=44)
    for level in (-1.75, 1.75):
        for x in (-.74, .74):
            tube(rib, [(x, y, arch_height(y)+level) for y in stations], .5, 6 if web else 12)
        if not web:
            loft(rib, [[(x, y, arch_height(y)+level+z)
                        for x, z in ((-.74, .395), (.74, .395), (.74, -.395), (-.74, -.395))]
                       for y in stations])
    rib.instance([placement((s*RIB, 0, 0)) for s in SIDES])
    # Open web on both planes, with tubular diagonals and shorter verticals.
    diagonals = []
    for s in SIDES:
        for dx in ((0,) if web else (-.74, .74)):
            x = RIB*s+dx
            for i in range(-21, 21):
                a, b = 125.5*i/21, 125.5*(i+1)/21
                lo = (x, a, arch_height(a)-1.75)
                hi = (x, a, arch_height(a)+1.75)
                diagonals.append((lo, hi))
                if web:
                    offset = 1.75 if i % 2 else -1.75
                    diagonals.append(((x, a, arch_height(a)+offset), (x, b, arch_height(b)-offset)))
                else:
                    apex = (x, (a+b)/2, arch_height((a+b)/2)-1.75)
                    diagonals.extend([(hi, apex), (apex, (x, b, arch_height(b)+1.75))])
    truss_rods("拱腹杆", diagonals, .208 if web else .158, web)


def arch_wind_frame(web):
    # Portal trusses have knee braces meeting below their middle lower node.
    # Keep the lower chord above the traffic clearance at the end portals.
    gate = Part("长丰桥 · 横向桁架", "archBlue", smooth_angle=46)
    for y in ((0,) if web else (-1.16, 1.16)):
        for h in (-1.71, 1.71):
            gate.beam((-RIB, y, h), (RIB, y, h), .47 if web else .442)
        for i in range(-6, 6):
            x = i*RIB/6
            gate.beam((x, y, -1.71), (x, y, 1.71), .186)
            h = 1.71 if i % 2 else -1.71
            gate.beam((x, y, h), (x+RIB/6, y, -h), .254)
        for side in SIDES:
            gate.beam((0, y, -1.71), (side*RIB, y, -5.23), .421)
            for k in range(1, 6):
                x = side*RIB*k/6
                gate.beam((x, y, -1.71), (x, y, -1.71-3.52*k/6), .187)
            gate.beam((side*RIB, y, -5.23), (side*RIB, y, .2), .442)
    if not web:
        for h in (-1.71, 1.71):
            for i in range(-6, 6):
                x = RIB*i/6
                gate.beam((x, -1.16, h), (x, 1.16, h), .176)
                gate.beam((x, -1.16, h), (x+RIB/6, 1.16, h), .153)
    gate.instance([placement((0, y, arch_height(y))) for y in range(-78, 79, 26)])
    # A single outward-facing name on the top chord at each portal.
    script = Part("长丰桥 · 红字桥名", "jhRed", local_frame="micro")
    raised_inscription(script, "橋豐長", 0, -1.297, 3.847, 4.46, .00352, .06, face_only=web)
    mount = Part("长丰桥 · 题名支架", "archBlue")
    for x in (-4.46, 0, 4.46):
        for s in SIDES:
            slab(mount, x+s*.81, -1.137, .091, .115, 1.61, 5.089)
            if not web:
                mount.beam((x+s*.81, -1.121, 4.858), (x+s*.81, 1.161, 1.717), .09)
        for h in (2.826, 3.694, 4.534):
            slab(mount, x, -1.171, 2.68, .144, h, h+.071)
    for part in (script, mount):
        part.instance([placement((0, s*78, arch_height(78)), 0 if s == -1 else pi) for s in SIDES])


def hangers(top, web):
    cord = Part("长丰桥 · 垂直吊杆", "paleGranite", smooth_angle=45)
    cord.cylinder(0, 0, 0, 1., .144 if web else .098, 5 if web else 10)
    socket = Part("长丰桥 · 吊杆锚头", "bridgeSteel")
    if not web:
        socket.lathe([(.322, 0), (.322, .221), (.208, .321), (.208, 1.067),
                      (.141, 1.159), (.14, 1.48)], sides=9)
    stems, ends = [], []
    for y in range(-93, 94, 6):
        for s in SIDES:
            x = s*RIB
            high = arch_height(y)-1.701
            stems.append(segment((x, y, top-1.375), (x, y, high)))
            ends.append(placement((x, y, top-.27)))
    cord.instance(stems)
    if not web:
        socket.instance(ends)
    cross = Part("长丰桥 · 吊点横梁", "archBlue")
    slab(cross, 0, 0, 31.9, .419, top-1.446, top-.902)
    if not web:
        slab(cross, 0, 0, 31.9, .739, top-1.61, top-1.431)
    cross.instance([placement((0, y, 0)) for y in range(-93, 94, 6)])


def springings(top, web):
    bank = Assembly("长丰桥 · 边拱")
    base = bank.part("拱座", "granite")
    taper(base, [(0, 0, 35, 12.1, 2.4), (3.24, 0, 35, 12.1, 2.4),
                 (3.5, 0, 33.8, 11.4, 2.35)], HALF_SPAN)
    for s in SIDES:
        x = s*RIB
        taper(base, [(3.5, x, 5.64, 7.76, .74), (5.6, x, 4.24, 7.31, .54),
                     (7.78, x, 3.96, 4.73, .279)], HALF_SPAN)
        rib = bank.part("飞燕式边拱", "archBlue")
        steps = 12 if web else 32
        path = []
        for i in range(steps+1):
            t = i/steps
            path.append((x, HALF_SPAN+60.5*t, SPRING+(top-2.24-SPRING)*(1-(1-t)**2)))
        tube(rib, path, .837, 6 if web else 12)
        if not web:
            tube(rib, [(x, y, z-1.077) for x, y, z in path], .577, 10)
        for i in range(1, 7):
            t = i/8
            y = HALF_SPAN+t*60.5
            z = SPRING+(top-2.24-SPRING)*(1-(1-t)**2)
            rib.cylinder(x, y, z, top-1.19, .418, 6 if web else 12)
        slab(rib, x, 155.75, 1.996, 60.5, top-1.464, top-.635)
    taper(base, [(0, 0, 23., 4.62, .54), (top-4.5, 0, 23., 4.62, .54),
                 (top-1.27, 0, 30.7, 4.62, .54)], 183.656)
    repeat(bank, [placement((0, 0, 0), theta) for theta in (0, pi)])


@register("changfeng", "长丰桥 · 蓝色飞燕式钢管混凝土系杆拱",
          register_deck(21.5, 251, -.369, .323, .002, -.02385), (1, -.615, .319),
          (("gate", "桥上 · 横撑与题名", (0, -78, 36.92), (.019, -1, -.078), 37.42),
           ("arch", "江面 · 主拱与边拱交会", (0, -125.5, 17.325), (1, -.492, .266), 94)),
          distances={"gate": 42.})
def changfeng(web=False):
    site = Assembly("长丰桥")
    top = 21.5
    road(site, -186, 186, 26., top, 3, web, lane=3.56, median=.68, lamps=0,
         foot=1.23, edge="paleGranite")
    girder(site, -186, 186, 12.265, top, 1.945, web, pitch=6.)
    for s in SIDES:
        slab(site.part("系梁", "archBlue"), s*RIB, 0, 2.88, 372, top-1.419, top-.271)
        slab(site.part("检修通道", "granite"), s*14.377, 0, 2.97, 372, top-.299, top-.131)
    hooked_lamps("长丰桥", (-11.96, 11.96), list(range(-165, 166, 30)), top, web)
    main_arch(web)
    arch_wind_frame(web)
    hangers(top, web)
    springings(top, web)
    return site.finish()
