"""武汉音乐学院滨江校区展演楼 · 湖北音乐博物馆

The auditorium is north of the lawn, not the older campus concert hall.
Match the ring and the first two slatted bays in the partial scan to the
campus plan and street photographs. The third bay, skylight and stage
block follow the oblique and overhead views. Heights, secondary windows,
fluting and hidden roof edges are estimated. The lawn is on the -Y side.
"""
from math import atan2, cos, pi, radians, sin, tau

from gardens import Assembly, loft, slab
from hankou_facades import Front, Repeat, casement, seams, terrain
from mesh import placement

REFERENCE = (48.564, -63.055, (-9.281, -12.652, .035))
DIRECTION = (-.421, -1, .323)
SUN = (.772, .904, -1)
DETAILS = (
    ("ellipse", "展演楼 · 椭圆环廊与凹槽石柱", (-19.342, -11.943, 12.052), (-.478, -1, .086), 32.371),
    ("rays", "弧窗塔 · 放射状遮阳檐", (5.058, -17.339, 17.617), (-.715, -1, .465), 26.112),
    ("curve", "入口 · 凹弧玻璃与扇形台阶", (-14.87, -7.89, 5.891), (-.694, -1, .107), 12.579),
)
CENTER = (-19.80, -12.82)
AXES = (10.69, 8.78)
TURN = radians(-39)
CROWN = 22.821
FRONT = -16.685
BAYS = (-1.384, 10.835, 23.054)
LEVEL = 4.715
LANDING = 1.017


def ellipse(angle, scale=1):
    a = radians(angle)
    u, v = AXES[0] * sin(a) * scale, -AXES[1] * cos(a) * scale
    return CENTER[0] + u * cos(TURN) - v * sin(TURN), CENTER[1] + u * sin(TURN) + v * cos(TURN)


def oval_band(part, profile, n):
    """An open oval with a continuous moulding, including the inner returns."""
    vertices = [(*ellipse(360 * i / n, radius), h) for radius, h in profile for i in range(n)]
    faces = []
    for k in range(len(profile)):
        bottom, top = k*n, ((k+1) % len(profile))*n
        for i in range(n):
            j = (i + 1) % n
            faces.append((bottom + i, bottom + j, top + j, top + i))
    part.solid(vertices, faces)


def facade(web):
    count = 10 if web else 20
    return [ellipse(213 - 93 * i / count, 1.084) for i in range(count+1)]


def hall(site, web):
    front = facade(web)
    outline = [(-38.467, -2.112), (-31.414, -2.112), (-31.414, -2.741),
               *front, (-9.193, FRONT), (38.013, FRONT), (38.013, 21.516),
               (-5.467, 21.516), (-5.467, 23.829), (-15.396, 23.829),
               (-15.396, 21.818), (-38.467, 21.818)]
    blocks = site.part("展演楼 · 浅色石材", "jhGranite")
    trim = site.part("檐线 · 浅石压顶", "jhTrim")
    plinth = site.part("基座 · 毛面花岗石", "granite")
    blocks.prism(outline, .348, 19.828)
    plinth.prism(outline, .046, .348)
    # The stage box rises above the lower wing. The side row of five
    # window openings lights its galleries, not five complete storeys.
    slab(blocks, -21.974, 10.098, 32.968, 23.451, 19.816, 21.16)
    slab(blocks, -34.964, 1.717, 6.976, 7.686, .311, 21.439)
    slab(blocks, -10.426, 21.577, 9.935, 4.492, 18.739, 22.54)
    slab(trim, -34.986, 1.719, 7.042, 7.786, 21.404, 21.573)
    slab(trim, 14.501, FRONT + .315, 47.136, .831, 19.438, 20.136)
    slab(trim, 14.573, 21.153, 47.146, .815, 19.418, 20.146)
    slab(trim, 37.644, 2.433, .846, 38.213, 19.436, 20.14)
    if not web:
        joints = site.part("立面 · 石材横缝", "stone")
        for x, y, w, h in [(-34.942, -2.129, 7.021, 21.393), (14.49, FRONT, 46.876, 19.407)]:
            for j in range(1, 14):
                slab(joints, x, y - .005, w, .031, h*j/14, h*j/14 + .029)
        for x in (-31.45, -9.063, 36.553):
            y = -2.095 if x < -20 else FRONT
            slab(trim, x, y - .028, .166, .111, .33, 19.782)


def forecourt(site, web):
    pad = site.part("弧阶 · 浅色石材", "paleGranite")
    edge = site.part("弧阶 · 磨边", "granite")
    # Keep the skirt close to the semicircular stair and the arched wing.
    outline = [(-38.753, -2.529), (-31.151, -2.529),
               *[ellipse(a, 1.366) for a in range(-92, 84, 9)],
               (-4.438, -21.179), (27.376, -21.179), (27.376, -17.425),
               (38.327, -17.425), (38.327, 21.93), (-5.099, 21.93),
               (-5.099, 24.161), (-15.757, 24.161), (-15.757, 22.221), (-38.753, 22.221)]
    terrain("武音 · 展演楼地基", outline)
    slab(pad, 9.232, -17.761, 36.04, 6.247, .047, .172)
    sides, count = (28, 4) if web else (84, 6)
    for j in range(count):
        z = .047 + (LANDING - .047) * (j+1) / count
        scale = 1.346 - j * .213 / count
        pad.prism([ellipse(360*i/sides, scale) for i in range(sides)], .042, z)
        if not web:
            oval_band(edge, [(scale + .001, z - .051), (scale + .001, z + .008),
                             (scale - .007, z + .008), (scale - .007, z - .051)], sides)
    apron = Front(ellipse(198.3, 1.071), ellipse(151.8, 1.071))
    depth, width = 4.833, 9.592
    apron.box(pad, apron.width / 2, 1.699, width, 2.498, 1.514, .542)
    for j in range(9):
        h = LANDING + (2.451 - LANDING) * (j+1) / 9
        u = (8.5 - j) * (depth - 1.764) / 9 + 1.729
        apron.box(pad, apron.width / 2, (1.009 + h) / 2, width, .359, h - 1.009, u)
        if not web:
            apron.box(edge, apron.width / 2, h - .019, width + .006, .081, .054, u + .151)


def colonnade(site, web):
    stone = site.part("环廊 · 上下挑眉", "jhTrim")
    lip = site.part("环廊 · 凹线", "jhGranite")
    n = 40 if web else 100
    bottom = CROWN - 1.86
    oval_band(stone, [(1.056, bottom), (1.056, CROWN), (.936, CROWN), (.936, bottom)], n)
    if not web:
        for z, h in ((bottom + .135, .146), (bottom + .36, .109),
                     (CROWN - .357, .127), (CROWN - .179, .211)):
            oval_band(lip, [(1.068, z), (1.068, z+h), (.927, z+h), (.927, z)], n)
    column = Repeat("环廊 · 石柱")
    neck = column.part("凹槽柱身", "enamelWhite")
    base = column.part("方柱础", "jhGranite")
    cap = column.part("细线脚", "jhTrim")
    tile = column.part("拼缝", "wtStone")
    slab(base, 0, 0, 1.823, 1.817, -.016, 1.513)
    slab(cap, 0, 0, 1.902, 1.909, 1.501, 1.624)
    high = bottom - LANDING
    if web:
        neck.cylinder(0, 0, 1.573, high + .065, .582, 10)
    else:
        for z in (.307, .787):
            slab(tile, 0, 0, 1.833, 1.824, z, z + .023)
        for a in (0, pi/2):
            tile.box((0, 0, .785), (.026, 1.844, 1.419), a)
        rings = []
        for r, z in ((.61, 1.609), (.604, 2.627), (.521, high - .267), (.534, high + .033)):
            rings.append([(r * f * cos(tau * (j+u) / 22), r * f * sin(tau * (j+u) / 22), z)
                          for j in range(22) for u, f in ((0, 1), (.27, .951), (.59, .951), (.83, 1))])
        loft(neck, rings)
        cap.lathe([(.687, 1.602), (.687, 1.656), (.624, 1.694)], sides=36)
        cap.lathe([(.549, high - .261), (.589, high - .184), (.636, high + .018)], sides=36)
    for j in range(6):
        a = 15.176 + (j - 2.5) * 42.507
        x, y = ellipse(a)
        axis = atan2(AXES[1] * sin(radians(a)), AXES[0] * cos(radians(a))) + TURN
        column.poses.append(placement((x, y, LANDING), axis))
    column.link()


def lobby(site, web):
    glazing = site.part("门厅 · 弧面玻璃", "tvGlass")
    mullions = site.part("门厅 · 细框", "paleGranite")
    returns = site.part("门厅 · 连续窗槛", "jhTrim")
    wall = site.part("门厅 · 深色石材", "tvScreen")
    reveal = site.part("门厅 · 洞口", "deepGlass")
    door = site.part("门厅 · 入口", "tvSteel")
    curve = facade(web)
    low, high = 2.426, 19.277
    for a, b in zip(curve, curve[1:]):
        bay = Front(a, b)
        mid = bay.width / 2
        bay.box(glazing, mid, (low+high)/2, bay.width + .032, .156, high-low, .067)
        bay.box(returns, mid, high + .348, bay.width + .152, .575, .844, .217)
        bay.box(returns, mid, 1.387, bay.width + .123, .435, 2.143, .165)
        if not web:
            for z in (6.828, 11.098, 15.353):
                bay.box(mullions, mid, z, bay.width + .063, .194, .445, .083)
                bay.box(door, mid, z - .25, bay.width + .077, .204, .067, .097)
            bay.box(returns, mid, high - .035, bay.width + .114, .455, .176, .316)
            bay.box(mullions, mid, 19.671, bay.width + .101, .071, .062, .526)
        else:
            for z in (6.828, 11.098, 15.353):
                bay.box(mullions, mid, z, bay.width + .054, .207, .303, .087)
    for i, (x, y) in enumerate(curve):
        if not web and i % 2:
            slab(door, x - .089, y - .063, .082, .086, low, high)
        else:
            slab(mullions, x - .116, y - .109, .145, .159, low - .053, high + .022)
    start = curve[0][0]
    slab(wall, (-28.359 + start)/2, -2.824, start + 28.359, .282, .288, 19.097)
    slab(returns, -28.256, -2.875, .37, .389, .283, 19.866)
    if not web:
        for j in range(5):
            slab(door, start - .45 - j * 1.482, -2.963, .018, .047, .304, 19.024)
        for j in range(1, 11):
            slab(door, (start - 28.265)/2, -2.964, start + 28.257, .04, .057 + j * 1.714, .075 + j * 1.714)
    frame = Front(ellipse(190.1, 1.082), ellipse(162.2, 1.082))
    mid = frame.width / 2
    frame.box(reveal, mid, 3.927, 4.564, .454, 3.018, .184)
    frame.box(returns, mid, 5.413, 4.659, .866, .363, .408)
    frame.box(mullions, mid, 2.479, 4.662, .746, .114, .308)
    for sign in (-1, 1):
        frame.box(returns, mid + sign * 2.152, 3.893, .259, .533, 2.964, .282)
        frame.box(door, mid + sign * .974, 3.845, 1.845, .157, 2.665, .447)
        if not web:
            frame.box(mullions, mid + sign * .231, 3.579, .055, .152, .816, .551)
            frame.box(mullions, mid + sign * .974, 4.757, 1.917, .117, .066, .496)
            frame.box(returns, mid + sign * 1.942, 3.837, .099, .146, 2.694, .497)
            frame.box(mullions, mid + sign * .973, 2.66, 1.953, .134, .286, .477)
            frame.box(reveal, mid + sign * .979, 4.99, 1.839, .117, .265, .466)
    if not web:
        # The narrow continuation of the front wall has three slit windows.
        for i in range(3):
            slab(wall, -7.174, FRONT - .039, .749, .115, 5.689 + LEVEL*i, 6.375 + LEVEL*i)


def tower_windows(site, web):
    unit = Repeat("弧窗 · 鼓形窗塔")
    shell = unit.part("浅色石材", "jhTrim")
    edge = unit.part("压边石", "jhGranite")
    crown = unit.part("遮阳挑梁", "enamelWhite")
    roof = unit.part("平屋面", "tvSteel")
    radius, depth = 3.284, FRONT + .451
    sides = 24 if web else 60
    shell.cylinder(0, 0, .144, 23.965, radius, sides)
    roof.cylinder(0, 0, 23.956, 24.02, 3.151, sides)
    if not web:
        edge.cylinder(0, 0, .149, .587, radius + .147, sides)
        for j in range(5):
            z = .767 + LEVEL * j
            edge.cylinder(0, 0, z, z + .103, radius + .079, sides)
        edge.cylinder(0, 0, 22.975, 23.114, 3.331, sides)
        for j in range(12):
            a = j * tau / 12
            edge.box((3.28 * sin(a), -3.28 * cos(a), 21.525), (.058, .135, 3.03), a)
    for j in range(20):
        a = tau * j / 20
        s, c = sin(a), cos(a)
        crown.beam((3.051*s, -3.051*c, 23.776), (4.467*s, -4.467*c, 24.089), .173, .276)
        if not web:
            edge.beam((3.171*s, -3.171*c, 23.241), (4.054*s, -4.054*c, 23.965), .121, .145)
    unit.poses = [placement((x, depth, 0)) for x in BAYS]
    unit.link()
    curved = casement("弧窗 · 石材窗套", web, 1.484, 3.139, cols=1, rows=(.802,),
                      glass="tvGlass", frame="bridgeSteel", stone="jhGranite", trim=.094, sill=True)
    for x in BAYS:
        for j in range(4):
            for deg in (-63, -21, 21, 63):
                angle = radians(deg)
                curved.poses.append(placement((x + radius * sin(angle), depth - radius * cos(angle),
                                               1.462 + j * LEVEL), angle))
    curved.link()
    straight = casement("南翼 · 方窗", web, 1.478, 3.144, cols=1, rows=(.811,),
                        glass="tvGlass", frame="tvSteel", stone="jhGranite", trim=.093)
    for x in BAYS:
        for j in range(4):
            for i in (4.775, 7.421):
                straight.poses.append(placement((x + i, FRONT - .029, 1.458 + LEVEL * j)))
    straight.link()
    if not web:
        joints = site.part("南翼 · 筒间横缝", "jhGranite")
        for j in range(5):
            slab(joints, 15.725, FRONT - .055, 40.914, .174, .807 + j * LEVEL, .966 + j * LEVEL)


def wings(site, web):
    gallery = casement("剧场 · 通廊窗", web, 3.157, 2.573, rows=(.31, .818), cols=3, glass="jhWindow",
                       frame="bridgeSteel", stone="jhTrim", trim=.07, sill=False, bar_inset=.012)
    for x in (-29.871, -26.14):
        for j in range(5):
            gallery.poses.append(placement((x, -2.782, .749 + j * 4.021)))
    if not web:
        for j in range(4):
            for x in (-33.932, -29.35, -24.777):
                gallery.poses.append(placement((x, 21.856, 1.541 + LEVEL * j), pi))
    gallery.link()
    sash = casement("后场 · 侧窗", web, 1.471, 2.847, rows=(.78,), cols=1,
                    glass="jhWindow", frame="bridgeSteel", stone="jhTrim", trim=.073, sill=False, bar_inset=.012)
    for j in range(4):
        z = 1.564 + j * LEVEL
        for x in (2.854, 5.357, 9.118, 12.603, 22.851, 25.388, 29.106, 32.051):
            sash.poses.append(placement((x, 21.545, z), pi))
        for y in (-11.125, -8.823, -4.936, -2.671, 6.949, 9.242, 13.223, 15.451):
            sash.poses.append(placement((38.038, y, z), pi / 2))
        for y in (2.674, 5.295, 16.227, 18.873):
            sash.poses.append(placement((-38.485, y, z), -pi / 2))
    sash.link()
    doors = site.part("后场 · 装卸门", "deepGlass")
    slab(doors, -10.421, 23.771, 4.503, .228, .119, 4.664)
    slab(doors, 36.433, FRONT - .037, 2.184, .185, .092, 4.289)
    if not web:
        lines = site.part("后场 · 石材分缝", "stone")
        for a, b in (((38.013, FRONT+.047), (38.013, 21.469)), ((37.966, 21.516), (-5.514, 21.516)),
                     ((-38.467, 21.771), (-38.467, 5.69))):
            seams(lines, ((*a, .316), (*b, .316), (*b, 19.802), (*a, 19.802)),
                  9, 13, width=.044, offset=.012)


def roofscape(site, web):
    roof = site.part("屋面 · 压顶", "granite")
    kerb = site.part("屋面 · 金属缘", "tvSteel")
    terrace = site.part("屋面 · 铺地", "weatheredAshlar")
    frame = site.part("采光顶 · 肋梁", "jhTrim")
    light = site.part("采光顶 · 玻璃", "tvGlass")
    slab(roof, 14.298, 2.444, 46.331, 37.728, 19.782, 19.962)
    slab(roof, -21.964, 10.032, 32.717, 23.214, 21.141, 21.255)
    slab(roof, -10.584, 21.635, 10.122, 4.524, 22.519, 22.656)
    slab(terrace, 5.622, 11.313, 19.146, 18.424, 19.949, 20.029)
    slab(kerb, 10.902, -4.167, 32.475, 12.135, 19.941, 20.433)
    count = 6 if web else 12
    section = [(-4.167 - 5.91 * cos(pi * j / count), 20.41 + 1.276 * sin(pi * j / count))
               for j in range(count + 1)]
    loft(light, [[(x, y, z) for y, z in reversed(section)] for x in (-5.127, 26.945)])
    if not web:
        ribs = Repeat("采光顶 · 横向钢肋")
        bars = ribs.part("弧肋", "tvSteel")
        for (y0, z0), (y1, z1) in zip(section, section[1:]):
            bars.beam((0, y0, z0 + .014), (0, y1, z1 + .014), .131)
        ribs.poses = [placement((-5.079 + j * 1.599, 0, 0)) for j in range(21)]
        ribs.link()
        for y, z in section[1:-1]:
            slab(frame, 10.908, y, 32.128, .071, z - .024, z + .034)
        for j in range(9):
            x = -30.68 + j * 2.42
            for y in (-.747, 20.779):
                slab(frame, x, y, 1.341, .796, 21.217, 21.818)
                slab(kerb, x, y, 1.093, .624, 21.807, 21.857)
        for i in range(7):
            x = 31.629 + .017 * i
            y = -6.473 + i * 1.515
            slab(kerb, x, y, 3.976, 1.354, 19.935, 20.163)
            slab(frame, x, y, 2.74, 1.239, 20.151, 20.674)
    slab(roof, -12.528, 19.714, 5.284, 5.614, 21.22, 22.735)


def build(web=False):
    site = Assembly("武汉音乐学院滨江校区展演楼")
    hall(site, web)
    forecourt(site, web)
    colonnade(site, web)
    lobby(site, web)
    tower_windows(site, web)
    wings(site, web)
    roofscape(site, web)
    site.finish()
