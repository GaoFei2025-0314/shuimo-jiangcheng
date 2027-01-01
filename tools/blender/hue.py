"""湖北第二师范学院图书馆 · 南广场与北侧展厅。

The eight levels and second-floor lobby follow the library's 2025 guide.
Align the scan's end blades and central lintel to the south side of OSM
1230587546. The scan repeats that front in place of the north reading
wing. The guide's reverse view supplies its inset stair and splayed door.
Approximate heights, light wells and the outer terraces from photographs.
"""
from math import pi

from gardens import Assembly, flight, loft, rails, slab
from hankou_facades import Front, Repeat, panel, seams
from mesh import Part, placement
from tower import raised_inscription, upright


REFERENCE = (115.2, -90, (2.44, -32.09, -.193))
DIRECTION = (.429, -1, .258)
SUN = (-.582, .869, -1)
EXPOSURE = -.183
DETAILS = (
    ("court", "南广场 · 题名石与玻璃雨篷", (2.44, -47.8, 6.523), (-.242, -1, .097), 38.18),
    ("screen", "阅览室 · 悬挑幕墙与格栅", (15.21, -35.39, 28.191), (.463, -1, .173), 39.11),
    ("north", "北入口 · 折面门廊与开敞楼梯", (8.419, 36.65, 17.871), (.375, 1, .129), 61.78),
)
SIDES = (-1, 1)
X = 2.44
PITCH = 3.376
HALL = 4.761
DECK = 9.232
CILL = 14.342
HEAD = 32.871
TOP = 35.691
GLASS = "wtGlass"
SHADE = "deepGlass"
WHITE = "tvWhite"
TRIM = "paleGranite"
MULLION = "bridgeSteel"


def cladding(part, corners, cols, rows, width=.026, offset=.007):
    """Two depths keep the transverse joints from sharing exposed faces."""
    seams(part, corners, cols, 1, width=width, offset=offset)
    seams(part, corners, 1, rows, width=width, offset=offset-.008)


def reading_stack(web):
    """Five continuous lights, one attic window and a projecting masonry pier."""
    kit = Repeat("阅览室")
    wall = kit.part("干挂石材", WHITE)
    glass = kit.part("通窗", GLASS)
    rail = kit.part("遮阳板", SHADE)
    bar = kit.part("铝框", MULLION)
    joints = kit.part("板缝", "granite")
    a = PITCH/2
    slab(wall, -a+.536, -.469, 1.072, 1.092, DECK-.291, TOP-.035)
    slab(wall, .536, -.479, PITCH-1.072, 1.069, 29.912, 30.721)
    slab(wall, .536, -.485, PITCH-1.072, 1.057, 33.041, TOP-.035)
    for low, high in ((DECK-.271, 29.983), (30.697, 33.122)):
        panel(glass, .536, (low+high)*.5, PITCH-1.027, high-low, .368, .297, web)
    for i in range(5):
        z = 9.336 + 4.125*i
        if i:
            panel(rail, .536, z, 2.353, .709, .683, .928, web)
        if not web:
            for dx in (-.559, .559):
                slab(bar, .536+dx, -.308, .064, .157, z+.262, z+4.011)
            for dz in (.446, 3.555):
                slab(bar, .536, -.331, 2.348, .182, z+dz, z+dz+.073)
            if i:
                for j in range(4):
                    slab(joints, .536, -.946, 2.32, .092, z-.235+.146*j, z-.201+.146*j)
    slab(wall, .536, -.667, 2.327, .786, 31.974, 32.134)
    if not web:
        for dx in (-.882, -.313, .313, .882):
            slab(bar, .536+dx, -.36, .079, .273, 30.664, 33.136)
        for i in range(19):
            z = 9.882+i*1.353
            slab(joints, -a+.534, -1.013, 1.065, .033, z, z+.022)
        for z in (30.323, 34.327):
            slab(joints, .534, -1.011, 2.305, .031, z, z+.019)
    return kit


def stacks(site, web, stack, face, n):
    """Frame an open roof trellis, tying its outriggers back into the roof."""
    base = site.part("书库 · 石材墙裙", TRIM)
    plaster = site.part("书库 · 边框", WHITE)
    steel = site.part("书库 · 梁端", MULLION)
    dark = site.part("书库 · 窗带", GLASS)
    cap = site.part("书库 · 压檐", "granite")
    bar = site.part("书库 · 窗格", SHADE)
    w = face.width
    for j in range(n):
        stack.poses.append(face.place((j+.5)*PITCH, 0))
    face.box(plaster, w-.531, (TOP+8.925)/2, 1.067, 1.119, TOP-8.975, .462)
    face.box(dark, w*.5, 4.523, w+.073, .364, 8.367, .159)
    for z, h in ((.553, .547), (3.91, 1.382), (8.293, 1.746)):
        face.box(base, w*.5, z, w+.117, 1.589, h, .709)
    count = round(n/3)
    for j in range(count+1):
        face.box(base, w*j/count, 4.788, 1.196, 1.771, 8.962, .811)
    face.box(cap, w*.5, 9.186, w+.364, 1.944, .279, .922)
    face.box(steel, w*.5, 36.907, w+.44, .433, .507, 1.188)
    grill = Part("书库 / 透空挑架", MULLION)
    slab(grill, 0, .994, .293, 4.526, 36.724, 37.034)
    m = n*(2 if web else 3)
    grill.instance([face.place(w*(i+.5)/m, 0) for i in range(m)])
    face.box(cap, w*.5, 35.616, w+.045, .584, 2.694, -2.781)
    if web:
        return
    for j in range(1, 3*n):
        for z, h in ((2.029, 2.518), (6.016, 2.876)):
            face.box(steel, j*w/(3*n), z, .082, .174, h, .378)
    for z in (2.602, 5.371, 6.769):
        face.box(bar, w*.5, z, w+.099, .159, .075, .385)
    rails(steel, [face.point(t, 9.261, 1.683) for t in (0, w)],
          height=1.072, pitch=1.459, width=.079, levels=(.224, .494, .789, 1))


def windows(site, web, face, count, levels=8):
    """Secondary elevations on the returns and in the light wells."""
    pane = site.part("内廊 · 带窗", "tvGlass")
    stone = site.part("内廊 · 竖框", TRIM)
    bars = site.part("内廊 · 横梃", MULLION)
    w = face.width
    for j in range(levels):
        sill = 1.228+j*4.249
        face.box(pane, w*.5, sill+1.374, w-.346, .278, 2.748, .093)
        if not web:
            face.box(bars, w*.5, sill+1.995, w-.256, .126, .086, .276)
    for i in range(count+1):
        face.box(stone, .307+(w-.614)*i/count, levels*2.122+.6, .529, .628, levels*4.232, .211)
    if not web:
        for i in range(count):
            for j in range(1, 4):
                face.box(bars, w*(i+j/4)/count, levels*2.124+.551, .073, .111, levels*4.241, .234)


def blocks(site, web):
    """Two full reading bars. A spine and two side links leave twin wells open."""
    wall = site.part("馆舍 · 阅览翼", WHITE)
    side = site.part("馆舍 · 连廊", TRIM)
    roof = site.part("馆舍 · 屋面", "deck")
    cap = site.part("馆舍 · 女儿墙", "granite")
    stack = reading_stack(web)
    n = 9
    gap = 16.67
    run = n*PITCH+1.066
    end = gap+run
    # Pull the lobby back behind the two banks of windows.
    outline = [(X+dx, y) for dx, y in ((-51.491, -33.817), (-gap, -33.817),
                                      (-gap, -30.781), (gap, -30.781),
                                      (gap, -33.817), (51.491, -33.817),
                                      (51.491, -9.663), (-51.491, -9.663))]
    wall.prism(outline, .329, TOP)
    slab(wall, 1.048, 20.582, 96.529, 21.563, .314, TOP-.026)
    slab(roof, X, -20.598, 101.756, 21.216, TOP-.11, TOP+.037)
    slab(roof, 1.04, 20.575, 95.867, 20.824, TOP-.124, TOP+.027)
    slab(side, 2.716, .102, 16.682, 19.867, .315, 34.518)
    slab(roof, 2.72, .087, 16.111, 19.704, 34.334, 34.577)
    for s in SIDES:
        u = X+s*(gap+end)/2
        stacks(site, web, stack, Front((u-run/2, -33.817), (u+run/2, -33.817)), n)
        u = 1.048+s*34.209
        rear = 7*PITCH+1.066
        stacks(site, web, stack, Front((u+rear/2, 31.3635), (u-rear/2, 31.3635)), 7)
        outer, inner = 2.771+s*34.318, 2.771+s*24.769
        slab(side, (outer+inner)/2, .091, 9.549, 19.968, .307, 30.394)
        slab(roof, (outer+inner)/2, .093, 9.034, 19.841, 30.329, 30.455)
        for x, normal, levels in ((outer, s, 7), (inner, -s, 7), (2.716+s*8.341, s, 8)):
            windows(site, web, Front((x, -9.66*normal), (x, 9.823*normal)), 4, levels)
        windows(site, web, Front((1.048+s*48.2645, 20.583-10.183*s),
                                  (1.048+s*48.2645, 20.583+10.183*s)), 5)
        slab(cap, 1.05+s*48.225, 20.524, .294, 21.667, 35.593, 36.404)
        for y, normal in ((-9.663, -1), (9.8005, 1)):
            for u, d, count in ((2.74+s*16.608, 16.452, 4), (2.806+s*39.561, 10.451, 2)):
                windows(site, web, Front((u-d*.5*normal, y), (u+d*.5*normal, y)), count)
    for y in (-9.663, 9.8005):
        slab(cap, 1.169, y, 94.315, .256, 35.566, 36.506)
    if not web:
        flash = site.part("馆舍 · 屋面压缝", "wtSash")
        for u, v, w, d, z in ((X, -20.598, 101.756, 21.216, TOP+.037),
                               (1.04, 20.575, 95.867, 20.824, TOP+.027)):
            for i in range(-7, 8):
                slab(flash, u+i*w/16, v, .069, d-.366, z-.032, z+.033)
            for i in (-1, 0, 1):
                slab(flash, u, v+i*d/4, w-.416, .082, z-.047, z+.041)
    stack.link()


def end_walls(site, web):
    """The thin outer blades rise towards the two corners of the south wall."""
    wall = site.part("端部 · 侧墙", TRIM)
    cap = site.part("端部 · 顶板", "granite")
    glass = site.part("端部 · 转角玻璃", GLASS)
    dark = site.part("端部 · 洞口", SHADE)
    rib = site.part("端部 · 铝合金百叶", MULLION)
    corner = site.part("端部 · 折角窗台", "granite")
    lights = Repeat("端部 · 通风口")
    for j in range(3):
        panel(lights.part("窄窗", SHADE), 0, (j-1)*.807, .454, .513, .221, .095, web)
        if not web:
            slab(lights.part("窗眉", "granite"), 0, -.121, .502, .337,
                 (j-1)*.807+.232, (j-1)*.807+.304)
    for s in SIDES:
        outside, inside = X+s*57.603, X+s*50.73
        x = X+s*54.142
        slab(wall, x, -21.79, 6.867, 24.722, .347, 35.728)
        outline = [(inside, .332), (outside, .332), (outside, 38.241), (inside, 36.472)]
        upright(wall, 0, outline, -35.061, -34.019)
        upright(wall, 0, [(u-s*.017, max(z, 35.589)) for u, z in outline], -34.109, -9.437)
        windows(site, web, Front((outside, -21.651-10.014*s), (outside, -21.651+10.014*s)), 4)
        for level in range(7):
            for dx in SIDES+(0,):
                lights.poses.append(placement((x+dx*1.461, -35.061, 5.483+4.219*level)))
        u, bay = X+s*49.41, 3.349
        slab(glass, u, -34.353, bay, 1.345, 8.71, 34.172)
        slab(wall, u, -34.281, 3.327, 1.368, 34.013, TOP-.022)
        slab(cap, u, -34.313, 3.347, 1.512, 36.672, 37.169)
        for j in range(6):
            z = 9.614+j*4.122
            slab(wall, u, -34.485, bay+.044, 1.254, z-.156, z+.144)
            count = 3 if web else 13
            for k in range(count):
                slab(rib, u, -35.068, bay-.04, .228, z+.46+k*3.37/count, z+.562+k*3.37/count)
        # The low, splayed end bay turns the plinth into the side wall.
        shape = [(X+s*dx, y) for dx, y in ((46.673, -33.157), (46.673, -35.767),
                                            (50.533, -35.767), (53.691, -34.771), (53.691, -33.157))]
        corner.prism([(a-s*.029, b-.029) for a, b in shape], .318, 7.652)
        glass.prism(shape, 7.604, 9.137)
        slab(cap, X+s*50.149, -34.556, 7.091, 2.736, 9.067, 9.343)
        if not web:
            cladding(rib, [(inside, -35.061, .424), (outside, -35.061, .424),
                        (outside, -35.061, 38.241), (inside, -35.061, 36.472)][::s], 6, 28)
            for a, b in zip(shape, shape[1:]):
                face = Front(a, b)
                count = round(face.width/1.037)
                for i in range(count):
                    face.box(rib, face.width*i/count, 8.413, .083, .122, 1.556)
            for dx in SIDES:
                slab(dark, u+dx*1.454, -35.027, .084, .139, 9.162, 34.106)
    lights.link()


def atrium(site, web):
    """The outer curtain stops two storeys above the lobby's broad glass awning."""
    tint = site.part("中庭 · 青绿幕墙", "steel")
    clear = site.part("中庭 · 分格玻璃", "tvGlass")
    beam = site.part("中庭 · 白石框架", WHITE)
    cap = site.part("中庭 · 石材额枋", TRIM)
    bar = site.part("中庭 · 玻璃压条", MULLION)
    strip = site.part("中庭 · 层间梁", "glaze")
    inset = site.part("中庭 · 气窗", SHADE)
    slab(tint, X, -34.174, 27.981, 7.030, CILL, HEAD+.50)
    slab(beam, X, -34.229, 28.048, 7.359, CILL-.397, CILL+.05)
    slab(cap, X, -31.825, 28.071, 11.964, HEAD, 40.421)
    slab(bar, X, -31.787, 28.166, 12.117, 40.283, 40.477)
    for s in SIDES:
        x = X+s*15.235
        slab(clear, x, -32.419, 3.107, 3.673, .336, 35.708)
        for k in range(7):
            z = 5.052+k*4.47
            slab(beam, x, -33.41, 3.177, 2.491, z-.172, z+.223)
            if not web:
                for i in range(4):
                    slab(inset, x, -34.297, 3.129, .169, z+.357+.154*i, z+.409+.154*i)
        for i in range(3):
            slab(bar, x+(i-1)*.963, -34.288, .083, .158, 4.71, 35.785)
    bars = (-14, -10.217, -3.407, 3.407, 10.217, 14)
    for x in bars[1:-1]:
        slab(cap, X+x, -35.201, .849, .993, HALL-.205, CILL+.243)
        slab(beam, X+x, -37.662, .484, .429, CILL-.053, HEAD+.017)
    for j in range(4):
        z = CILL+j*(HEAD-CILL)/4
        slab(strip, X, -37.696, 27.993, .212, z-.177, z+.384)
        for i, (a, b) in enumerate(zip(bars, bars[1:])):
            x, w = X+(a+b)/2, b-a
            slab(clear, x, -37.699, w*.932, .153, z+1.351, z+3.374)
            slab(inset, x, -37.777, w*.471, .133, z+1.609, z+2.971)
            if not web:
                for pos in range(1, 3 if i in (0, 4) else 6):
                    p = X+a+w*pos/(3 if i in (0, 4) else 6)
                    slab(bar, p, -37.809, .058, .177, z+.294, z+4.613)
                for v in (1.338, 3.385):
                    slab(bar, x, -37.799, w+.028, .134, z+v, z+v+.067)
                slab(bar, x, -37.831, w*.467, .146, z+2.649, z+2.738)
    if web:
        return
    joint_base = HEAD+.026
    cladding(bar, [(X+u, -37.807, h) for u, h in ((-14, joint_base), (14, joint_base),
                                                  (14, 40.347), (-14, 40.347))],
          20, 6, width=.032)
    for s in SIDES:
        x = X+s*14.0355
        cladding(bar, [(x, v, h) for v, h in ((-37.785, joint_base), (-25.887, joint_base),
                                              (-25.887, 40.364), (-37.785, 40.364))][::s], 8, 6)
        x = X+s*13.9905
        cladding(bar, [(x, v, h) for v, h in ((-37.679, CILL), (-34.168, CILL),
                                              (-34.168, HEAD), (-37.679, HEAD))][::s], 3, 12,
              width=.079, offset=.021)


def porch(site, web):
    wall = site.part("正门 · 侧壁", TRIM)
    stone = site.part("正门 · 花岗岩柱", "wtStone")
    glass = site.part("正门 · 玻璃门", SHADE)
    stile = site.part("正门 · 门框", MULLION)
    spar = site.part("雨篷 · 钢梁", "tvSteel")
    pane = site.part("雨篷 · 玻璃", "steel")
    edge = site.part("雨篷 · 白钢", WHITE)
    landing = site.part("正门 · 二层平台", TRIM)
    stairs = site.part("正门 · 石阶", "stone")
    rail = site.part("正门 · 扶手", MULLION)
    slab(glass, X, -30.828, 28.311, .923, .333, CILL+.059)
    upper_start, landing_edge, lobby = -43.241, -39.713, -30.61
    slab(landing, X, (landing_edge+lobby)/2, 29.337, lobby-landing_edge, .322, HALL)
    flight(stairs, X, -49.54, 24.933, 4.827, .357, (HALL+.394)/2, 7 if web else 14)
    slab(landing, X, -43.986, 24.981, 1.542, .363, (HALL+.394)/2-.009)
    flight(stairs, X, upper_start, 24.933, landing_edge-upper_start,
           (HALL+.394)/2-.036, HALL, 6 if web else 13)
    slab(landing, X, -41.32, 24.894, 4.211, .313, (HALL+.394)/2-.021)
    for s in SIDES:
        x = X+s*13.417
        slab(wall, x, -38.428, 2.123, 6.915, .342, HALL+.396)
        slab(wall, x, -43.218, 2.056, 2.765, .343, 3.595)
        slab(wall, x, -46.452, 2.013, 3.741, .321, 1.778)
        slab(glass, X+s*13.885, -32.987, .712, 3.827, 4.214, 13.983)
        if not web:
            for x in (X+s*12.271, X+s*5.281):
                rails(rail, [(x, -49.35, .429), (x, -44.703, 2.569), (x, -43.224, 2.569),
                             (x, landing_edge, HALL-.036), (x, -38.476, HALL-.072)],
                      height=1.106, pitch=1.26, width=.091, levels=(.156, .42, .69, 1))
    slab(pane, X, -38.617, 28.658, 6.415, 9.514, 9.696)
    slab(spar, X, -41.793, 28.904, .362, 9.321, 9.681)
    slab(edge, X, -41.987, 28.957, .152, 9.355, 9.775)
    for i in range(6):
        x = X+(i-2.5)*5.653
        slab(spar, x, -38.686, .224, 6.711, 9.168, 9.574)
        if i in (0, 5):
            slab(stone, x, -37.875, .821, .894, HALL-.138, 9.467)
        else:
            p = X+(i-2.5)*6.809
            slab(stone, p, -35.271, 1.047, 1.168, HALL-.077, 9.482)
            spar.beam((p, -35.582, 12.896), (x, -40.994, 9.619), .146)
    for i in range(3):
        x = X+(i-1)*6.808
        slab(stile, x, -31.29, 5.751, .488, HALL-.089, 8.713)
        slab(glass, x, -31.483, 5.586, .245, HALL-.111, 8.426)
        if not web:
            for k in range(5):
                slab(edge, x+1.086*(k-2), -31.627, .083, .149, HALL-.051, 8.142)
            slab(stile, x, -31.629, 5.635, .167, 7.461, 7.626)
    if not web:
        for i in range(13):
            v = -41.59+.506*i
            slab(stile, X, v, 28.65, .082, 9.413, 9.727)
        for i in range(-11, 12):
            slab(edge, X+i*1.215, -38.637, .046, 6.41, 9.605, 9.733)
            slab(stile, X+i*1.214, -31.342, .086, .189, 8.583, CILL)
        for j in range(5):
            z = 9.065+j*1.016
            slab(stile, X, -31.3, 28.272, .203, z, z+.086)


def exhibition(site, web):
    """North extension with two open stair strips and an asymmetrical splayed reveal."""
    x = 1.766
    stone = site.part("北厅 · 石材墙板", WHITE)
    side = site.part("北厅 · 翼墙", TRIM)
    rib = site.part("北厅 · 楼梯百叶", MULLION)
    glass = site.part("北厅 · 窗面", GLASS)
    dark = site.part("北厅 · 门扇", SHADE)
    lining = site.part("北厅 · 折面门套", "jhGranite")
    threshold = site.part("北厅 · 入口踏步", "granite")
    slab(stone, x, 35.113, 38.481, 7.685, .328, 34.112)
    slab(side, x, 37.481, 52.034, 3.136, 34.037, 34.682)
    for s in SIDES:
        p = x+s*25.629
        slab(side, p, 34.891, .771, 8.34, .348, 34.116)
        u = x+s*22.369
        slab(glass, u, 31.524, 6.361, .579, .331, 31.489)
        for j in range(7):
            z = 4.695+4.112*j
            slab(side, u, 38.131, 6.252, 1.812, z-.448, z+.153)
            for k in range(2 if web else 6):
                h = z+.148+k*(.583 if web else .196)
                slab(rib, u, 38.796, 6.228, .18, h, h+.106)
            if not web:
                rails(rib, [(u+t*2.968, 38.713, z+.105) for t in SIDES],
                      height=1.245, pitch=1.36, width=.112, levels=(1,))
                bottom = z-3.959 if j else .37
                rise = (z+.153-bottom)/2
                slab(side, u, 32.671, 6.204, 1.855, bottom+rise-.303, bottom+rise-.008)
                for t in SIDES:
                    # Two contiguous flights with an inclined soffit under the treads.
                    start = bottom if t<0 else bottom+rise
                    q = u+t*1.478
                    side.beam((q, 35.41-1.884*t, start-.16),
                              (q, 35.41+1.884*t, start+rise-.16), 2.526, .228)
                    for k in range(12):
                        h = start+(k+1)*rise/12
                        slab(side, q, 35.41+(k-5.5)*.314*t, 2.548, .314, h-.238, h)
        for i in range(4):
            slab(rib, u+(i-1.5)*1.549, 34.648, .259, 3.563, 33.683, 34.512)
        slab(rib, u, 32.401, 6.278, .328, 33.718, 34.47)
        slab(side, u, 32.333, 6.252, 1.962, 33.312, 33.88)
        for j in range(2):
            slab(glass, x+s*16.106, 38.958, 5.833, .306, 1.002+4.129*j, 4.272+4.129*j)
    for i in range(10):
        px = x+(i-4.5)*3.693
        for j in range(5):
            z = 10.496+j*4.496
            slab(glass, px, 38.955, 1.614, .214, z, z+2.847)
            if not web:
                slab(rib, px, 39.071, .094, .197, z-.016, z+2.891)
                slab(rib, px, 39.061, 1.719, .167, z+1.844, z+1.943)
                slab(side, px, 39.136, 1.898, .471, z+2.737, z+2.911)
    # The outer portal is asymmetric. Its return flares farther to the east.
    slab(dark, x-3.237, 39.045, 5.858, .377, .494, 5.146)
    for i in range(5):
        slab(rib, x-3.237+(i-2)*1.149, 39.234, .089, .153, .571, 5.106)
    for s in SIDES:
        xi = x-3.237+s*2.869
        xo = x+s*12.422
        lining.prism([(xi, 38.812), (xi, 39.266), (xo, 41.497), (xo, 38.812)], .38, 8.686)
        slab(stone, xo+s*.386, 40.219, .896, 2.999, .369, 9.235)
        if not web:
            for j in range(2):
                z = 1.268+j*4.104
                for i in range(5):
                    slab(rib, x+s*16.106+(i-2)*1.131, 39.134, .073, .121, z-.326, z+3.024)
                slab(rib, x+s*16.106, 39.127, 5.837, .138, z+2.102, z+2.218)
            edge = Front((xi, 39.266), (xo, 41.497))
            for k in range(1, 8):
                edge.box(side, edge.width*k/8, 2.699+.213*k, .049, .062, 4.605+.427*k)
    loft(lining, [[(x-12.422, 38.863, z), (x+12.422, 38.863, z),
                  (x+12.422, v, z), (x-12.422, v, z)] for z, v in ((4.988, 39.241), (8.704, 41.511))])
    slab(stone, x, 40.186, 25.799, 3.134, 8.631, 9.364)
    for i in range(3):
        slab(threshold, x-3.239, 41.322-.477*i, 6.792-i*.129, 4.375-.923*i, .332, .549+i*.157)
    if not web:
        cladding(rib, [(x+u, 38.9555, z) for u, z in ((19.18, 9.526), (-19.18, 9.526),
                                                    (-19.18, 34.047), (19.18, 34.047))], 23, 17)


def square(site, web):
    # Crop the forecourt at its first terrace, leaving the distant campus slope off the model.
    path = [(-58.495, -48.761), (-34.748, -48.761), (-27.361, -54.046), (-27.361, -65.828),
            (27.361, -65.828), (27.361, -54.046), (34.748, -48.761), (58.495, -48.761),
            (58.495, -7.812), (40.071, -7.812), (40.071, 8.328),
            (48.948, 8.328), (48.948, 34.011), (26.814, 34.011),
            (26.814, 44.239), (-28.168, 44.239), (-28.168, 34.011),
            (-50.657, 34.011), (-50.657, 8.328), (-36.021, 8.328),
            (-36.021, -7.812), (-58.495, -7.812)]
    base = Part("二师图书馆 / 台基", "granite")
    base.prism([(X+a*.999, b*.999) for a, b in path], -5, .044)
    base.finish()["terrain_skirt"] = True
    paving = site.part("南广场 · 铺石", TRIM)
    paving.prism([(X+a, max(-64.385, b)) for a, b in path], .022, .393)
    flight(site.part("南广场 · 踏步", "stone"), X, -65.806, 54.624, 1.481, .021, .386, 3)
    boulder = site.part("南广场 · 题名石", "jhGranite")
    red = site.part("南广场 · 题字", "jhRed")
    front = -59.457
    # Keep the dressed face planar through the three inscriptions and let
    # the flanks and crown taper independently.
    rings = []
    for low, high, z, a, d, nose in ((-7.276, 7.122, .352, 4.691, 2.691, .046),
                                      (-6.756, 6.902, 1.006, 4.136, 2.996, 0),
                                      (-4.735, 5.268, 2.883, 3.713, 2.671, 0),
                                      (-3.189, 3.967, 3.426, 1.729, 2.239, .416),
                                      (-2.027, 1.874, 3.867, .942, 1.672, .914)):
        points = [(-a, nose), (a, nose), (high-.282, nose+.238), (high, d*.548),
                  (high-.368, d*.834), (a, d), (-a, d*.961), (low+.352, d*.826),
                  (low, d*.566), (low+.368, nose+.264)]
        rings.append([(X+u, front+v, z) for u, v in points])
    loft(boulder, rings)
    boulder.faces = [tri for f in boulder.faces
                     for tri in (((f[0], f[1], f[2]), (f[0], f[2], f[3])) if len(f)==4 else (f,))]
    raised_inscription(red, "图书馆"[::-1], 0, front-.016, 1.854, 2.395, .001583, .053,
                       center_x=X, face_only=web)
    if not web:
        joints = site.part("南广场 · 分缝", "granite")
        for i in range(-6, 7):
            joints.box((X+i*4.199, -50.811, .38), (.058, 26.888, .044))
        for i in range(6):
            joints.box((X, -63.041+i*4.271, .376), (54.192, .064, .062))


def build(web=False):
    site = Assembly("二师图书馆")
    square(site, web)
    blocks(site, web)
    end_walls(site, web)
    atrium(site, web)
    porch(site, web)
    exhibition(site, web)
    return site.finish()
