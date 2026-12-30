"""武汉琴台音乐厅 · the eight undulating shells across the plaza.

The paired inclined piers and side elevations follow the provincial photos.
The lake facade is dark, the Han River side pale. The building plan and OSM
238806974 set the bends in those walls. The Tripo model captures the main
wave but merges the eight strips and omits the clerestory below the crown.
"""
from math import ceil, pi
from mathutils import Vector

from civic import _section
from gardens import Assembly, loft, rails, slab
from hankou_facades import Front, Repeat, seams, terrain
from mesh import placement

REFERENCE = (140.63, 90, (-4.87, -10.46, -.46))
DIRECTION = (.824, -1, .497)
BACKDROP = (.489, .522, .513, 1)
SUN = (-.821, .857, -.889)
EXPOSURE = -.122
DETAILS = (
    ("porch", "西广场 · 八组编磬", (-.43, -52.51, 20.7), (.063, -1, .161), 93.18),
    ("lake", "月湖 · 天窗与曲面幕墙", (12.24, -.39, 18.7), (1, -.129, .219), 164.96),
)

X = -.398
PITCH = 5.421
RIB = 3.814
HALF = 3.5 * PITCH + RIB/2
PODIUM = 6.36
# Long section through the centre of the concert hall, then the eaves of
# the two wings. Stations are in metres along the local east-west axis.
CROWN = [(-64.34, 34.08), (-50.7, 31.52), (-37, 29.44), (-27, 28.89),
         (-17.5, 29.86), (-6.3, 33.08), (4.7, 36.42), (11.4, 37.2),
         (20.8, 36.17), (32.3, 31.43), (43.1, 26.88), (53.1, 24.38), (60.42, 23.97)]
EAVE = [(-51.4, 26.48), (-33, 24.43), (-18, 23.62), (-6.21, 23.91),
        (5.83, 24.76), (19.08, 26.72), (27.69, 27.15), (38.17, 25.95),
        (51.32, 22.81), (64.32, 18.56)]
NORTH = [(-51.63, -35.64), (-36.8, -35.34), (-22.05, -36.14), (-1.24, -39.29),
         (14.12, -41.04), (26.64, -39.81), (46.48, -36.31), (50.84, -35.7), (63.84, -35.64)]
SOUTH = [(-50.38, 36.32), (-13.87, 40.35), (-4.2, 41.04), (11.34, 40.5),
         (22.15, 39.49), (35.34, 38.12), (48.89, 37.39), (64.34, 37.05)]
# Paired top and bottom intercepts of the glass wedges in the side walls.
WEDGES = [(-50.62, -50.62), (-37.62, -33.56), (-33.63, -31.33), (-30.64, -30.79),
          (-29.63, -27.12), (-27.29, -24.66), (-25.96, -24.28), (-19.04, -16.36),
          (-14.97, -13.39), (-12.74, -12.05), (-10.63, -9.81), (-7.61, -6.92),
          (-4.11, -5.75), (.76, 4.18), (5.11, 7.39), (6.41, 8.29), (7.89, 9.67),
          (9.61, 10.56), (10.97, 11.23), (27.97, 30.01), (29.21, 32.67), (33.49, 37.14),
          (36.51, 38.74), (38.66, 40.34), (40.41, 42.36), (46.46, 47.41),
          (49.91, 51.73), (52.97, 53.71), (54.32, 55.82), (64.16, 64.16)]


def sample(profile, u):
    """Cubic Hermite interpolation with horizontal tangents at each crest."""
    def slope(j):
        if j == 0 or j == len(profile)-1:
            return 0.
        a, b, c = profile[j-1:j+2]
        if (a[1]-b[1])*(c[1]-b[1]) >= 0:
            return 0.
        return (c[1]-a[1]) / (c[0]-a[0])

    if u <= profile[0][0]:
        return profile[0][1]
    for i, ((p, z), (q, h)) in enumerate(zip(profile, profile[1:])):
        if u <= q:
            t = (u-p)/(q-p)
            return (z + (h-z)*t*t*(3-2*t)
                    + t*(1-t)*(q-p)*((1-t)*slope(i)-t*slope(i+1)))
    return profile[-1][1]


def stations(profile, pitch):
    points = [profile[0][0]]
    for (a, _), (b, _) in zip(profile, profile[1:]):
        n = ceil((b-a)/pitch)
        points.extend(a+(b-a)*i/n for i in range(1, n+1))
    return points


def strip(part, sections):
    """Sweep a closed profile along Y. Each section gives x0, x1, y, z0, z1."""
    points = []
    faces = [(0, 1, 2, 3)]
    for x0, x1, y, z0, z1 in sections:
        k = len(points)
        points.extend([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)])
        if k:
            faces.extend((k+j-4, k+j, k+(j+1)%4, k+(j+1)%4-4) for j in range(4))
    faces.append((k+3, k+2, k+1, k))
    part.solid(points, faces)


def roof(web):
    slabset = Repeat("琴弦 · 八道曲板")
    arch = slabset.part("曲板", "tvWhite")
    arch.smooth_angle = 29
    edge = slabset.part("封边", "granite")
    windows = Repeat("流光 · 七道天窗")
    sky = windows.part("镀膜玻璃", "tvGlass")
    sky.smooth_angle = 29
    mullion = windows.part("明框", "deepGlass")
    knife = Repeat("编磬 · 倾斜的双片柱")
    stone = knife.part("混凝土", "tvWhite")
    trims = knife.part("横缝", "granite")
    gap = (PITCH-RIB)/2
    levels = [(y, sample(CROWN, y)) for y in stations(CROWN, 5.75 if web else 1.39)]
    depth = 2.28
    strip(arch, [(-RIB/2, RIB/2, y, z-depth, z) for y, z in levels])
    strip(sky, [(-gap, gap, y, z-.82, z-.146) for y, z in levels])
    if not web:
        for channel in (1, -1):
            x = channel*(RIB/2-.087)
            strip(edge, [(x-.096, x+.096, y, z-.123, min(z+.018, 37.2)) for y, z in levels])
    for i, ((p, h), (q, z)) in enumerate(zip(levels, levels[1:])):
        if not web:
            seams(edge, [(-RIB/2, p, h-.019), (RIB/2, p, h-.019), (RIB/2, q, z-.019),
                         (-RIB/2, q, z-.019)], 3, 1, width=.016, offset=.01)
            for x in (-.821, .821):
                if i % 5 == 0:
                    slab(edge, x, p, 1.657, .031, h-.096, min(h+.014, 37.2))
        if not web or i % 2 == 0:
            slab(mullion, 0, p, 2*gap+.03, .099 if web else .072, h-.216, h-.071)
    # The two blades continue over the lip of each projecting panel.
    profile = [(-57.42, PODIUM-.081), (-55.64, PODIUM-.081), (-61.89, 31.83), (-48.15, 29.03),
               (-48.15, 31.53), (-64.34, 34.73)]
    _section(stone, 0, 0, pi/2, profile, -.34, .34)
    if not web:
        for i in range(1, 11):
            f = i/11
            y, z = -57.42-6.92*f, PODIUM+(34.73-PODIUM)*f
            slab(trims, 0, y, .693, .054, z-.013, z+.017)
        # The paired light fittings sit against the sloping soffit of each rib.
        bezel = slabset.part("灯口", "deepGlass")
        lens = slabset.part("灯芯", "paleGranite")
        for x in (-.533, .533):
            for centre in (-62.631, -59.465):
                for part, w, d, bottom, top in ((edge, .1725, .2165, -.317, .065),
                                               (bezel, .138, .179, -.349, -.301),
                                               (lens, .101, .141, -.355, -.339)):
                    housing = []
                    for y in (centre-d, centre+d):
                        underside = sample(CROWN, y) - depth
                        housing.append((x-w, x+w, y, underside+bottom, underside+top))
                    strip(part, housing)
    for i in range(8):
        x = X+(i-3.5)*PITCH
        slabset.poses.append(placement((x, 0, 0)))
        if i < 7:
            windows.poses.append(placement((x+PITCH/2, 0, 0)))
        for side in (-1, 1):
            knife.poses.append(placement((x+side*1.533, 0, 0)))
    slabset.link()
    windows.link()
    knife.link()

def joint(part, a, b, normal, width, web):
    if web:
        p, q = Vector(a) + normal*.067, Vector(b) + normal*.067
        axis = (q-p).cross(normal).normalized() * (width/2)
        part.solid([p-axis, p+axis, q+axis, q-axis], [(0, 1, 2, 3)])
    else:
        part.beam(a, b, width)


def clerestory(site, web, side):
    sky = site.part("高侧窗 · 中庭", "tvGlass")
    fins = site.part("高侧窗 · 竖向百叶", "bridgeSteel")
    rail = site.part("高侧窗 · 横梁", "tvWhite")
    x = X+side*(HALF-.27)
    pts = [-51.1, *(p for p in stations(CROWN, 3.45 if web else .79) if p > -51.1)]
    for a, b in zip(pts, pts[1:]):
        low_a, low_b = sample(EAVE, a)-.7, sample(EAVE, b)-.7
        high_a, high_b = sample(CROWN, a)-2.01, sample(CROWN, b)-2.01
        low = [(x, a, low_a), (x, b, low_b)]
        top = [(x, a, high_a), (x, b, high_b)]
        sky.solid([*low, *reversed(top)], [(0, 1, 2, 3) if side == 1 else (3, 2, 1, 0)])
        rail.beam(*top, .189)
        slab(fins, x, a, .573, .207 if web else .118, low_a, high_a)
        if not web:
            rail.beam(*low, .213)
            for fraction in (.25, .5, .75):
                fins.beam((x, a, low_a + fraction*(high_a - low_a)),
                          (x, b, low_b + fraction*(high_b - low_b)), .073)


def wing(site, web, side):
    """Develop the inclined outer skin between different base and head joints."""
    profile = SOUTH if side > 0 else NORTH
    name = "临湖 · 铜幕" if side > 0 else "沿江 · 石材幕墙"
    wall = site.part(name, "deepGlass" if side > 0 else "paleGranite")
    opaque = site.part(name + " · 屋面", "paleGranite")
    glass = site.part("两翼 · 玻璃幕墙", "wtGlass")
    fins = site.part("两翼 · 玻璃斜带", "steel")
    panes = site.part("两翼 · 透光板", "tvGlass")
    cable = site.part("两翼 · 窗格", "deepGlass")
    ribs = site.part("两翼 · 玻璃翼片", "tvWhite")
    joints = site.part("两翼 · 分格缝", "tvSteel" if side < 0 else "qcScreen")
    eaves = site.part("两翼 · 金属封边", "granite")
    x0 = X+side*HALF
    levels = 2 if web else 16
    ends = [(profile[0][0], profile[0][0]), *WEDGES[1:-1], (profile[-1][0], profile[-1][0])]
    bright = set(range(1, 28, 2))
    normal = Vector((side, 0, 0))

    def point(cut, t):
        y = cut[1] + (cut[0]-cut[1])*t
        x = sample(profile, y)
        return (x*(.958+.042*t), y*(.893+.107*t), PODIUM+(sample(EAVE, y)-PODIUM)*t)

    for j, (a, b) in enumerate(zip(ends, ends[1:])):
        pane = j in bright
        n = max(1, round((b[0]-a[0]) / (3.17 if web else 1.41)))
        cols = [(a[0] + (b[0]-a[0])*k/n, a[1] + (b[1]-a[1])*k/n) for k in range(n+1)]
        for u, v in zip(cols, cols[1:]):
            low, high = point(u, 0), point(u, 1)
            for k in range(levels):
                t = k / levels
                left, right = point(u, t), point(v, t)
                upper, end = point(u, (k+1)/levels), point(v, (k+1)/levels)
                hall = 4 <= j <= 24 and t < .5
                surface = fins if pane else (glass if hall else wall)
                face = [left, right, end, upper]
                surface.solid(face, [(0, 1, 2, 3) if side > 0 else (3, 2, 1, 0)])
                if not web or pane or hall:
                    joint(cable if hall or pane else joints, left, right, normal,
                          (.087 if web else .041) if hall or pane else .022, web)
                if not web:
                    joint(cable if hall or pane else joints, left, upper, normal,
                          .058 if hall or pane else .021, web)
            if web:
                joint(cable if pane else joints, low, high, normal, .107, True)
                for j2 in range(1, 12 if pane else 7 if 4 <= j <= 24 else 1):
                    if j2 != 6 or not pane:
                        joint(cable, point(u, j2/12), point(v, j2/12), normal, .103, True)
            if pane and u == a:
                joint(ribs, low, high, normal, .233 if web else .143, web)
            # The narrow glazed ribbons turn over the top of each wing.
            p, q = point(u, 1), point(v, 1)
            roofline = [(x0, p[1], p[2]), p, q, (x0, q[1], q[2])]
            surface = panes if pane else opaque
            surface.solid(roofline, [(0, 1, 2, 3) if side > 0 else (3, 2, 1, 0)])
            if not web:
                seams(joints, roofline if side > 0 else list(reversed(roofline)), 6, 1,
                      width=.029, offset=.013)
            for edge in ((p, q), (roofline[0], p)):
                joint(eaves, *edge, Vector((0, 0, 1)), .109 if web else .064, web)
    # The setback between the two side walls and the main hall returns
    # around the corner at the rear.
    for location in (0, -1):
        end = ends[location]
        p, q = point(end, 0), point(end, 1)
        left, right = (x0, p[1], p[2]), (x0, q[1], q[2])
        face = [left, p, q, right]
        if (side < 0) != (location == -1):
            face.reverse()
        wall.solid(face, [(0, 1, 2, 3)])
        seams(joints, face, 6 if web else 15, 7 if web else 13, web,
              width=.069 if web else .028, offset=.018)
        toe, head = (-51.97, -51.97) if location == 0 else (53.84, 58.61)
        lip = [(x0, toe, PODIUM), left, right, (x0, head, q[2])]
        if (side < 0) != (location == -1):
            lip.reverse()
        panes.solid(lip, [(0, 1, 2, 3)])
        seams(cable, lip, 4, 7, web, width=.098, offset=.042)
    clerestory(site, web, side)

def end_walls(site, web):
    face = site.part("大堂 · 玻璃", "wtGlass")
    dark = site.part("大堂 · 烟色玻璃", "deepGlass")
    green = site.part("大堂 · 挑台", "tvGlass")
    frames = site.part("大堂 · 幕墙分格", "qcScreen")
    side = site.part("大堂 · 淡色管柱", "tvWhite")
    y = -51.97
    h = sample(CROWN, y)-1.97
    glass = [(X-HALF, y, PODIUM), (X+HALF, y, PODIUM), (X+HALF, y, h), (X-HALF, y, h)]
    face.solid(glass, [(0, 1, 2, 3)])
    seams(frames, glass, 32, 10 if web else 15, web, width=.109 if web else .063, offset=.086)
    for z in (PODIUM+3.46, 15.86, 20.62, 25.57):
        slab(green, X, y-.053, 2*HALF-.047, .061, z, z+.841)
        if not web:
            slab(frames, X, y-.114, 2*HALF, .097, z+.731, z+.803)
    for j in range(9):
        x = X+PITCH*(j-4)
        if j in (0, 8):
            x = X+(-1 if j == 0 else 1)*(HALF-.142)
        side.cylinder(x, y-.21, PODIUM-.081, h+.08, .191, 10 if web else 24)
    slab(dark, X, y-.106, 28.381, .283, PODIUM-.021, PODIUM+3.41)
    doors = Repeat("入口 · 双开门")
    pane = doors.part("钢化玻璃", "tvGlass")
    edge = doors.part("铝合金", "bridgeSteel")
    slab(pane, 0, -.095, 1.195, .076, 0, 3.185)
    slab(edge, .62, -.146, .061, .094, 0, 3.24)
    if not web:
        slab(edge, 0, -.139, 1.226, .117, 2.61, 2.68)
        slab(edge, -.415, -.252, .052, .058, .843, 1.999)
        for z in (.959, 1.883):
            slab(edge, -.415, -.186, .043, .134, z - .022, z + .022)
    for i in range(5):
        for j in range(4):
            doors.poses.append(placement((X+(i-2)*PITCH+(j-1.5)*1.243, y-.221, PODIUM)))
    doors.link()
    # Eight panels continue down the back wall with the same rake and
    # spacing as their corresponding roof strips.
    back = Repeat("东立面 · 倒斜背墙")
    panel = back.part("铝板", "paleGranite")
    jointing = back.part("条缝", "granite")
    z = sample(CROWN, 60.42)
    wall = [(RIB/2, 53.84, PODIUM), (-RIB/2, 53.84, PODIUM),
            (-RIB/2, 60.42, z-.065), (RIB/2, 60.42, z-.065)]
    panel.solid(wall, [(0, 1, 2, 3)])
    if not web:
        seams(jointing, wall, 3, 10)
    for j in range(8):
        x = X+(j-3.5)*PITCH
        back.poses.append(placement((x, 0, 0)))
        if j == 7:
            continue
        slot = [(x+PITCH-RIB/2, 53.84, PODIUM), (x+RIB/2, 53.84, PODIUM),
                (x+RIB/2, 60.42, z-.186), (x+PITCH-RIB/2, 60.42, z-.186)]
        dark.solid(slot, [(0, 1, 2, 3)])
        seams(frames, slot, 1, 8, web, width=.164, offset=.066)
    back.link()


def landing(site, web, face):
    tread = site.part("大阶 · 石材", "jhGranite")
    trim = site.part("大阶 · 栏板", "paleGranite")
    striping = site.part("大阶 · 止滑带", "wtStone")
    steel = site.part("大阶 · 扶手", "tvSteel")
    n = 21 if web else 39
    run = 18.62
    width = face.width
    for j in range(n):
        top = PODIUM*(j+1)/n
        out = run*(1-j/n)
        face.box(tread, width/2, top/2, width, run/n+.009, top, out-run/(2*n))
        face.box(striping, width/2, top, width, .198 if j%(n//3) == 0 else .054, .016, out-.051)
    for u in (0, width):
        head = face.point(u, PODIUM+.219)
        foot = face.point(u, .314, run)
        trim.beam(head, foot, .492, .581)
        if not web:
            rails(steel, [head, foot], width=.057, pitch=1.35, height=1.122, levels=(.46, .95))


WEST = [(-53.81, -82.31), (-26.28, -82.31), (-26.28, -72.26),
        (25.64, -72.26), (25.64, -82.31), (55.47, -82.31)]
DECK = [*WEST, (57.71, -53.21), (61.67, -28.56), (69.11, .13),
        (57.2, 34.48), (48.27, 40.88), (44.76, 48.2), (44.41, 54.56), (45.27, 66.19),
        (44.24, 70.68), (39.45, 74.19), (33.07, 75.33), (19.38, 73.11),
        (1.99, 71.04), (-10.96, 71.15), (-25.01, 72.69), (-37.21, 74.43),
        (-43.11, 74.66), (-48.62, 73.13), (-51.28, 70.11), (-52.52, 66.24),
        (-51.92, 60.04), (-49.66, 50.71), (-48.32, 42.93), (-48.54, 32.57),
        (-49.54, 21.16), (-51.92, 5), (-52.67, -3.54), (-52.9, -19.84)]


def podium(site, web):
    slabtop = site.part("琴台广场 · 石板", "paleGranite")
    wall = site.part("琴台广场 · 架空层", "granite")
    glass = site.part("琴台广场 · 通廊", "deepGlass")
    trim = site.part("琴台广场 · 泛水", "tvWhite")
    bars = site.part("琴台广场 · 栏杆", "tvSteel")
    slabtop.prism(DECK, PODIUM-1.084, PODIUM)
    base = [*WEST, (50.76, -64.41), (34.78, -55.76), (36.34, -1.8),
            (35.41, 54.47), (-34.17, 54.47), (-36.37, -56.37), (-53.81, -71.22)]
    wall.prism(base, .021, PODIUM-1.046)
    col = Repeat("外廊 · 独立圆柱")
    col.part("清水混凝土", "tvWhite").cylinder(0, 0, .032, PODIUM-.993, .67, 10 if web else 24)
    for i, p in enumerate(DECK):
        f = Front(p, DECK[(i+1) % len(DECK)])
        if i in (2, 8):
            landing(site, web, f)
            continue
        if i in (1, 3):
            continue
        u = f.width
        f.box(trim, u/2, PODIUM-1.02, u+.23, .31, .267)
        if i > 4:
            n = ceil(u/9.17)
            for j in range(n):
                col.poses.append(f.place((j+.5)*u/n, .046, -2.15))
        if i in (30, 31, 32):
            continue
        a, b = f.point(0, PODIUM), f.point(u, PODIUM)
        if not web:
            rails(bars, [a, b], height=1.047, pitch=1.67, width=.073, levels=(.23, .559, .999))
            seams(bars, [f.point(0, PODIUM-.97), f.point(u, PODIUM-.97), b, a],
                  max(1, round(u/1.82)), 1, width=.019)
        else:
            f.box(bars, u/2, PODIUM+.937, u+.079, .143, .12)
            for k in range(ceil(u/2.73)):
                x = k*2.73
                bars.solid([f.point(x, PODIUM), f.point(x+.116, PODIUM), f.point(x+.116, PODIUM+.988),
                            f.point(x, PODIUM+.988)], [(0, 1, 2, 3)])
    col.link()
    for i, (a, b) in enumerate(zip(base[5:11], base[6:12])):
        f = Front(a, b)
        u = f.width
        f.box(glass, u/2, 2.68, u, .212, 5.22, .071)
        for j in range(ceil(u/4.61)):
            f.box(bars, j*4.61, 2.721, .143, .278, 5.421, .164)
    for i in range(4):
        x = 30.88+i*6.412
        slab(glass, x, -82.397, 5.479, .258, .43, 3.94)
        for j in (-1, 0, 1):
            slab(trim, x+j*1.378, -82.528, .101, .079, .427, 3.933)
    if not web:
        for side in (0, 4):
            f = Front(WEST[side], WEST[side+1])
            face = [f.point(0, .07), f.point(f.width, .07),
                    f.point(f.width, PODIUM-1.07), f.point(0, PODIUM-1.07)]
            seams(bars, face, 15, 2)


def driveway(site, web):
    """The open drop-off on the river side joins the raised entrance deck."""
    road = site.part("北侧 · 弧形车道", "deck")
    curb = site.part("北侧 · 护轮带", "paleGranite")
    rail = site.part("北侧 · 护栏", "tvSteel")
    col = site.part("北侧 · 坡道圆柱", "granite")
    # The first two stations run along the terrace. Turn around the
    # narrow light court before descending to street level.
    path = [((-52.76, -26.8), (-52.53, 4.66), PODIUM-.018),
            ((-57.22, -12.28), (-55.58, .66), PODIUM-.079),
            ((-61.14, -1.63), (-57.83, .34), PODIUM-.166),
            ((-63.51, 4.66), (-58.61, 2.12), PODIUM-.348),
            ((-65.27, 11.44), (-58.68, 6.31), PODIUM-.613),
            ((-68.63, 28.82), (-59.14, 23.91), 3.921),
            ((-71.37, 44.28), (-60.74, 39.77), 2.36),
            ((-73.74, 61.84), (-62.72, 60.24), .133)]
    for i, ((a, b, p), (c, d, q)) in enumerate(zip(path, path[1:])):
        low, high = [], []
        for point, z in ((a,p), (b,p), (d,q), (c,q)):
            low.append((*point, max(.06, z-.813)))
            high.append((*point, z))
        loft(road, [low, high])
        if i in (1, 3, 5):
            col.cylinder((a[0]+b[0])*.5, (a[1]+b[1])*.5, .053, p-.67, .61, 10 if web else 18)
        for start, end in ((a,c), (b,d)):
            edge = [(*start, p), (*end, q)]
            curb.beam(*edge, .337, .511)
            if not web:
                rails(rail, edge, height=1.04, width=.063, pitch=1.8, levels=(.48, .96))


def luminaires(web):
    """Paired short floodlights around the edge of the upper terrace."""
    lamp = Repeat("平台 · 双头灯")
    pole = lamp.part("铝立杆", "bridgeSteel")
    cap = lamp.part("双灯罩", "tvWhite")
    slab(pole, 0, 0, .116, .116, 0, 4.078)
    slab(pole, 0, 0, 1.373, .078, 3.994, 4.088)
    for side in (-1, 1):
        slab(cap, .517*side, 0, .549, .294, 4.065, 4.324)
        if not web:
            yellow = lamp.part("暖色散光罩", "jhTrim")
            slab(yellow, .517*side, -.163, .472, .071, 4.089, 4.301)
            slab(pole, .517*side, .108, .267, .269, 4.201, 4.411)
    for i in (0, 4, 5, 6, 7, 9, 16, 17, 18, 19, 26, 27, 28, 29):
        f = Front(DECK[i], DECK[i+1])
        count = max(1, round(f.width/12.56))
        for j in range(count):
            lamp.poses.append(f.place(f.width*(j+.5)/count, PODIUM, -1.081))
    lamp.link()


def build(web=False):
    site = Assembly("琴台音乐厅")
    terrain("琴台 · 音乐厅广场", [(-54.54, -83.42), (-27.11, -83.42), (-27.11, -92.43),
                              (26.88, -92.43), (26.88, -83.42), (56.16, -83.47),
                              (61.19, -40.88), (69.93, -.68), (87.88, 5.82), (74.92, 41.81),
                              (52.97, 48.46), (48.11, 72.17), (37.66, 76.67), (-44.51, 76.67),
                              (-55.24, 70.03), (-74.68, 63.07), (-68.65, 18.08), (-54.91, -42.43)])
    podium(site, web)
    driveway(site, web)
    roof(web)
    end_walls(site, web)
    luminaires(web)
    for side in (1, -1):
        wing(site, web, side)
    return site.finish()
