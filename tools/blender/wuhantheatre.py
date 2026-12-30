"""武汉剧院 · 解放大道南侧，面向西北

Register the front order against the Tripo portico. Replace the duplicated
entrances and adjacent buildings with CITIC's plan and bracing diagram.
The published stage is 27.6 by 20 m with 22 m clear height. Preserve the
five open bays, stone flag crest and timber lattice of the 2021 restoration.
Roof build-ups and service elevations are estimated from oblique photographs.
"""
from math import cos, pi, sin, tau

from civic import _section
from gardens import Assembly, flight, loft, slab
from hankou_facades import Front, Repeat, casement, inset, panel, terrain
from mesh import placement

REFERENCE = (52.31, 0, (5.777, -20.36, .554))
DIRECTION = (-.439, -1, .311)
SUN = (.832, .671, -1)
DETAILS = (
    ("portico", "五间门廊 · 雕花柱头与玻璃门", (0, -39.306, 8.011), (-.098, -1, .104), 30.047),
    ("crest", "顶饰 · 旗列与五星浮雕", (0, -35.734, 15.786), (.273, -1, .173), 12.326),
    ("sash", "侧厅 · 阶梯窗棂与花饰", (-22.293, -11.266, 6.357), (-1, -.345, .184), 12.26),
)

SIGNS = (-1, 1)
COLUMN_Y = -39.807
COLUMN_PITCH = 4.63
DOOR = -35.561
FRONT = -40.537
FLOOR = 1.86


def bounds(half):
    """Mirror the west outline, ordered from the rear towards the portico."""
    return [*half, *((-x, y) for x, y in reversed(half))]


def block(part, x0, x1, y0, y1, z0, z1):
    slab(part, (x0 + x1) / 2, (y0 + y1) / 2, abs(x0 - x1), abs(y0 - y1), z0, z1)


def roof(site, web, label, half, front, rear, level, lift):
    skin = site.part(label + " · 双坡屋盖", "paleGranite")
    seam = site.part(label + " · 板肋", "granite")
    coping = site.part(label + " · 压顶", "jhTrim")
    profile = [(-half, level - .198), (half, level - .198), (half, level),
               (0, level + lift), (-half, level)]
    _section(skin, 0, 0, 0, profile, front, rear)
    for s in SIGNS:
        block(coping, s * (half - .222), s * (half + .143), front - .106, rear + .115,
              level - .281, level + .254)
        if not web:
            n = round((rear - front) / .988)
            for i in range(1, n):
                y = front + (rear - front) * i / n
                seam.beam((0, y, level + lift + .007), (s * half, y, level + .007), .045, .052)
    block(coping, -.128, .128, front, rear, level + lift - .065, level + lift + .111)
    for y in (front, rear):
        block(coping, -half - .133, half + .133, y - .161, y + .161,
              level - .136, level + lift + .184)


def volume(site, web):
    bare = site.part("门厅与休息厅 · 水刷石", "jhGranite")
    skin = site.part("主立面 · 暖色水刷石", "jhTrim")
    apron = site.part("勒脚 · 灰石", "granite")
    trim = site.part("檐带 · 石灰线脚", "plaster")
    cornice = site.part("檐带 · 浅雕底", "paleGranite")
    top = site.part("廊屋 · 泛水", "deck")
    # The outside passage narrows behind the auditorium. Its side stairs
    # lie between the two projecting landings in the original plan.
    west = [(-22.306, 2.225), (-22.306, -4.018), (-21.199, -4.018),
            (-21.199, -19.451), (-22.306, -19.451), (-22.306, -25.464),
            (-21.231, -25.464), (-21.231, DOOR), (-19.83, DOOR), (-19.83, FRONT)]
    lower = bounds([*west, (-12.183, FRONT), (-12.183, DOOR)])
    upper = bounds(west)
    stage = bounds([(-23.89, 40.382), (-23.89, 20.258), (-28.895, 20.258),
                    (-28.895, 8.244), (-22.148, 8.244), (-22.148, 2.097)])
    footprint = bounds([(-24.225, 40.611), (-24.225, 20.622), (-29.112, 20.622),
                        (-29.112, 8.013), (-22.639, 8.013), (-22.639, -25.509),
                        (-21.41, -25.509), (-21.41, -35.777), (-20.01, -35.777),
                        (-20.01, -40.557), (-17.748, -40.557), (-17.748, -43.67),
                        (-16.851, -43.67), (-16.851, -46.836)])
    terrain("武汉剧院 · 台基", footprint)
    apron.prism(inset(lower, -.098), .048, FLOOR + .087)
    skin.prism(lower, FLOOR + .07, 8.893)
    bare.prism(upper, 8.875, 10.832)
    for part, z, height, out in (
        (cornice, 8.836, .19, .211), (skin, 9.018, .182, .287),
        (trim, 10.04, .121, .152), (cornice, 10.156, .207, .248),
        (skin, 10.356, .195, .392), (trim, 10.543, .164, .488),
    ):
        part.prism(inset(upper, -out), z, z + height)
    skin.prism(lower, 10.782, 13.738)
    trim.prism(inset(lower, -.104), 13.636, 13.889)
    top.prism(inset(lower, .224), 13.883, 13.961)
    # Rear block is lower. Its fly tower has a clear span and its own roof.
    apron.prism(inset(stage, -.174), .047, .927)
    bare.prism(stage, .898, 10.684)
    cornice.prism(inset(stage, -.142), 10.626, 10.941)
    trim.prism(inset(stage, -.329), 10.92, 11.233)
    top.prism(inset(stage, .196), 11.217, 11.30)
    block(skin, -14.203, 14.203, DOOR + .04, 8.501, 10.664, 15.075)
    block(skin, -14.572, 14.572, 8.237, 29.127, 10.541, 24.573)
    block(cornice, -14.718, 14.718, 8.012, 29.306, 23.846, 24.123)
    block(trim, -14.893, 14.893, 7.831, 29.582, 24.103, 24.414)
    roof(site, web, "观众厅", 14.186, DOOR + .16, 8.42, 14.968, .782)
    roof(site, web, "舞台塔", 14.56, 8.169, 29.235, 24.461, 1.011)
    for s in SIGNS:
        block(skin, s * 12.174, s * 14.073, DOOR, -25.002, 13.645, 14.921)
        block(bare, s * 12.27, s * 14.537, 7.911, 8.257, 13.311, 24.1)
        for y in (8.975, 28.371):
            slab(bare, s * 14.563, y, .257, 1.306, 11.247, 24.109)
    if not web:
        for part, z, d in ((cornice, 14.351, .479), (trim, 14.694, .626)):
            block(part, -14.505, 14.505, DOOR - d, DOOR + .047, z, z + .24)
        for i in range(-9, 10):
            slab(trim, i * 1.455, DOOR - .214, .197, .644, 14.007, 14.399)


def steps(site, web):
    granite = site.part("前阶 · 花岗石", "paleGranite")
    coping = site.part("阶沿 · 压顶", "jhTrim")
    dark = site.part("踏步 · 鼻口", "granite")
    block(granite, -17.735, 17.735, -41.629, -35.467, .037, FLOOR)
    for s in SIGNS:
        block(granite, 14.13 * s, 17.641 * s, -43.61, -40.477, .044, FLOOR - .09)
        block(coping, 14.077 * s, 17.689 * s, -43.677, -40.479, FLOOR - .11, FLOOR + .08)
    for y, w, run, lo, hi in ((-46.803, 33.647, 2.558, .038, .956),
                               (-43.978, 28.187, 2.367, .955, FLOOR)):
        flight(granite, 0, y, w, run, lo, hi, 6)
        if not web:
            for i in range(6):
                z = lo + (hi - lo) * (i + 1) / 6
                slab(dark, 0, y + i * run / 6 + .025, w + .008, .089, z - .045, z + .006)
    block(granite, -16.811, 16.811, -44.253, -43.537, .04, .956)
    # Shallow stone pots sit on the landing, one at the foot of each column.
    vessel = Repeat("柱前 · 石盆")
    bowl = vessel.part("足座与钵", "jhTrim")
    bowl.lathe([(.355, 0), (.357, .146), (.235, .28), (.184, .632),
                (.488, .743), (.543, .909), (.548, 1.015)], sides=8 if web else 20)
    if not web:
        bowl.lathe([(.553, .891), (.58, .939), (.548, .969)], sides=20)
        earth = vessel.part("盆心", "weatheredAshlar")
        earth.cylinder(0, 0, 1.005, 1.054, .489, 20)
    for i in range(6):
        vessel.poses.append(placement(((i - 2.5) * 4.982, -41.024, FLOOR - .018)))
    vessel.link()


def blossom(part, x, y, z, radius, count=8):
    """Low floral relief. Each stone petal returns to the frieze backing."""
    for k in range(count):
        a = tau * k / count
        outline = []
        for u, v in ((.13, 0), (.69, -.229), (1, 0), (.69, .229)):
            outline.append((x + radius * (u * cos(a) - v * sin(a)),
                            z + radius * (u * sin(a) + v * cos(a))))
        _section(part, 0, y, 0, outline, -.096, .052)
    disk = [(x + radius * .244 * cos(i * tau / 12),
             z + radius * .244 * sin(i * tau / 12)) for i in range(12)]
    _section(part, 0, y, 0, disk, -.124, .025)


def pilasters(site, web):
    col = Repeat("前廊 · 六柱")
    stone = col.part("八棱柱身", "jhTrim")
    pale = col.part("柱础与柱头", "plaster")
    neck = col.part("线脚", "jhGranite")
    slab(pale, 0, 0, 1.148, 1.167, FLOOR - .021, 2.065)
    slab(neck, 0, 0, 1.028, 1.051, 2.058, 2.212)
    profile = [(.466, 2.196), (.437, 2.375), (.404, 8.134), (.478, 8.273)]
    loft(stone, [[(x * r, y * r, z) for x, y in ((-.629, -1), (.629, -1), (1, -.629),
                   (1, .629), (.629, 1), (-.629, 1), (-1, .629), (-1, -.629))]
                 for r, z in profile])
    slab(neck, 0, 0, 1.009, 1.011, 8.143, 8.548)
    slab(pale, 0, 0, 1.252, 1.271, 8.523, 8.735)
    slab(stone, 0, 0, 1.415, 1.469, 8.714, 8.966)
    if not web:
        for s in SIGNS:
            for y in (-.44, .41):
                side = [(s * u, z) for u, z in ((.328, 8.166), (.542, 8.206),
                        (.708, 8.523), (.883, 8.613), (.88, 8.776), (.36, 8.769))]
                _section(stone, 0, y, 0, side[::s], -.18, .18)
            blossom(pale, s * .648, -.603, 8.514, .223, 7)
        for i in range(-2, 3):
            slab(stone, i * .177, -.506, .068, .093, 8.114, 8.511)
    for i in range(6):
        x = COLUMN_PITCH * (i - 2.5)
        col.poses.append(placement((x, COLUMN_Y, 0)))
    col.link()
    trim = site.part("檐枋 · 叠涩", "jhTrim")
    shade = site.part("檐枋 · 花饰底", "jhGranite")
    for i in range(6):
        x = COLUMN_PITCH * (i - 2.5)
        block(shade, x - .574, x + .574, -40.817, -40.303, 9.116, 10.093)
        block(trim, x - .743, x + .743, -40.963, -40.452, 10.037, 10.227)
        block(trim, x - .809, x + .809, -41.181, -40.733, 10.323, 10.688)
        if not web:
            blossom(trim, x, -40.782, 9.62, .287, 6)
    if not web:
        for i in range(-2, 3):
            for s in SIGNS:
                x = i * COLUMN_PITCH + s * 1.318
                blossom(trim, x, FRONT, 9.615, .384)
                for j in range(3):
                    blossom(trim, x - s * (.362 + .157 * j), FRONT, 9.475 + j * .142, .128, 6)


def lattice(name, width, height, web, key):
    """A continuous stepped rail, taken from the restored side windows."""
    win = Repeat(name)
    frame = win.part("木窗框", key)
    glass = win.part("玻璃", "deepGlass")
    outline = win.part("石窗套", "jhTrim")
    panel(glass, 0, height / 2, width, height, .083, .041, web)
    for s in SIGNS:
        panel(frame, s * (width / 2 - .037), height / 2, .093, height, .098, .117, web)
        panel(outline, 0, (height + .129) * (s + 1) / 2 - .062, width + .293, .148, .225, .168, web)
    if web:
        for i in (-1, 1):
            panel(frame, i * width * .272, height / 2, .078, height, .089, .098, True)
        for j in range(1, 6):
            panel(frame, 0, j * height / 6, width, .074, .072, .116, True)
        return win
    for s in SIGNS:
        panel(outline, s * (width / 2 + .058), height / 2, .113, height, .189, .146, False)
        panel(frame, 0, height / 2 + s * (height / 2 - .04), width, .093, .093, .112, False)
    for i, span in enumerate((.415, .528, .694)):
        for s in SIGNS:
            w = width * span
            panel(frame, 0, height * (.5 + s * (.389 - .111 * i)), w + .053, .058, .101, .113, False)
            panel(frame, s * w / 2, height / 2, .061, height * (1 - i * .22), .096, .106, False)
    for s in SIGNS:
        for j in (1, 3, 5, 7):
            outer = .2075 if j in (1, 7) else .347
            panel(frame, s * width * (.5 + outer) / 2, height * (j + .5) / 9,
                  width * (.5 - outer), .061, .078, .105, False)
    for j in (.39, .61):
        panel(frame, 0, height * j, width, .058, .087, .116, False)
    return win


def pendants():
    unit = Repeat("门廊 · 铜吊灯")
    rod = unit.part("吊链与分枝", "shadow")
    lamp = unit.part("乳白灯罩", "enamelWhite")
    rod.cylinder(0, 0, 7.524, 8.907, .039, 8)
    rod.lathe([(.037, 7.315), (.113, 7.406), (.137, 7.564), (.074, 7.624)], sides=12)
    for i in range(5):
        a = tau * i / 5
        x, y = .352 * cos(a), .352 * sin(a)
        rod.beam((0, 0, 7.546), (x, y, 7.4), .042)
        rod.cylinder(x, y, 7.379, 7.563, .047, 8)
        lamp.lathe([(.082, 7.532), (.122, 7.637), (.168, 7.696), (.154, 7.813)],
                   center=(x, y, 0), sides=10)
    unit.poses = [placement((i * COLUMN_PITCH, -38.577, 0)) for i in range(-2, 3)]
    unit.link()
    wall = Repeat("门厅 · 壁灯")
    arm = wall.part("铜托", "shadow")
    glass = wall.part("灯罩", "enamelWhite")
    slab(arm, 0, -.074, .152, .189, 3.602, 4.472)
    for x in (-.254, 0, .254):
        z = 4.268 if x else 4.457
        arm.beam((0, -.103, 3.833), (x, -.472, z), .062)
        glass.lathe([(.101, z - .03), (.146, z + .082), (.099, z + .218), (0, z + .243)],
                    center=(x, -.472, 0), sides=10)
    wall.poses = [placement(((i - 1.5) * COLUMN_PITCH, DOOR, 0)) for i in range(4)]
    wall.link()


def openings(site, web):
    transom = lattice("门厅 · 高窗", 1.957, 3.5, web, "qcScreen")
    door = casement("门厅 · 五组双开门", web, 1.926, 2.412, rows=(.943,),
                    frame="qcScreen", glass="plaqueInk", trim=.173, stone="jhGranite", sill=False)
    attic = casement("前廊 · 檐下窗", web, 1.761, 1.33, cols=2, rows=(.738,),
                     frame="qcScreen", glass="jhWindow", trim=.148, stone="jhGranite")
    handles = site.part("入口 · 拉手", "bronze")
    for i in range(-2, 3):
        x = i * COLUMN_PITCH
        transom.poses.append(placement((x, DOOR, 4.736)))
        door.poses.append(placement((x, DOOR, FLOOR)))
        attic.poses.append(placement((x, DOOR, 11.516)))
        if not web:
            for s in SIGNS:
                slab(handles, x + s * .167, DOOR - .164, .052, .051, 2.752, 3.361)
                for z in (2.781, 3.279):
                    slab(handles, x + s * .167, DOOR - .098, .039, .188, z, z + .041)
    attic.link()
    transom.link()
    door.link()
    if not web:
        pendants()
    corner = casement("门厅 · 两侧三联窗", web, 2.721, 1.468, cols=3, rows=(.81,),
                      frame="qcScreen", glass="tvGlass", trim=.159, stone="jhGranite")
    frame = site.part("侧墙 · 海报栏框", "jhGranite")
    line = site.part("侧墙 · 石材分缝", "paleGranite")
    ornament = site.part("侧墙 · 连枝", "plaster")
    board = site.part("侧墙 · 菱花栏", "paleGranite")
    for s in SIGNS:
        x = s * 16.018
        corner.poses.append(placement((x, FRONT, 11.514)))
        for edge in SIGNS:
            slab(frame, x + edge * 1.696, FRONT - .026, .148, .202, 2.339, 7.846)
            z = 5.1 + edge * 2.702
            slab(frame, x, FRONT - .036, 3.515, .239, z - .067, z + .067)
        if not web:
            for dx in (-2.928, 2.928):
                blossom(frame, x + dx, FRONT, 9.571, .304)
            blossom(ornament, x, FRONT, 9.627, .366, 10)
            for d in SIGNS:
                for k in range(3):
                    blossom(ornament, x + d * (.413 + .192 * k), FRONT,
                            9.498 + k * .096, .19 - .031 * k)
            # Shallow diagonals in the two poster recesses, before installation of banners.
            for slope in SIGNS:
                for k in range(-4, 5):
                    z0 = 5.106 + k * 1.063
                    a, b = max(-1.666, 2.377 - z0), min(1.666, 7.798 - z0)
                    if b - a > .09:
                        board.beam((x + slope * a, FRONT - .009, z0 + a),
                                   (x + slope * b, FRONT - .009, z0 + b), .029)
            for j in range(9):
                z = 2.201 + .729 * j
                slab(line, x, FRONT - .007, 7.583, .032, z, z + .018)
    corner.link()


def flank(site, web):
    lights = lattice("侧厅 · 红木窗", 1.491, 2.607, web, "timber")
    tablet = Repeat("侧厅 · 窗间饰板")
    relief = tablet.part("石花", "jhTrim")
    casing = tablet.part("方套", "jhGranite")
    casing.box((0, -.038, 0), (.898, .113, .847))
    if not web:
        blossom(relief, 0, -.094, 0, .394)
        for s in SIGNS:
            for j in SIGNS:
                blossom(relief, s * .29, -.095, j * .274, .108, 5)
    top = casement("侧厅与化妆间 · 矩窗", web, 1.637, 1.473, cols=2, rows=(.73,),
                   frame="qcScreen", glass="jhWindow", trim=.116, stone="jhGranite")
    access = casement("侧门", web, 2.647, 2.734, frame="qcScreen",
                      glass="deepGlass", trim=.225, stone="jhGranite", sill=False)
    moulding = site.part("侧面 · 叠涩窗檐", "plaster")
    plinth = site.part("侧面 · 台阶", "paleGranite")
    # Set back the centre group of windows and step out towards the exits.
    spans = ((19.83, FRONT, DOOR, 1), (21.231, DOOR, -25.464, 3),
             (22.306, -25.464, -19.451, 2), (21.199, -19.451, -4.018, 4),
             (22.306, -4.018, 2.225, 2))
    for s in SIGNS:
        for i, (x, start, end, count) in enumerate(spans):
            edge = Front(*[(s * x, start), (s * x, end)][::s])
            for j in range(count):
                u = edge.width * (j + .5) / count
                lights.poses.append(edge.place(u, 5.689))
                if i in (2, 4) and j == (1 + s) // 2:
                    access.poses.append(edge.place(u, FLOOR))
                    for k in range(11):
                        h = .043 + (FLOOR - .043) * (k + 1) / 11
                        edge.box(plinth, u, h / 2, 3.327, .343, h, 3.564 - .341 * k)
                    edge.box(moulding, u, 4.901, 3.433, .604, .21, .19)
                else:
                    lights.poses.append(edge.place(u, 2.162, scale=(1, 1, .835)))
                    tablet.poses.append(edge.place(u, 5.041))
                top.poses.append(edge.place(u, 11.611))
        for x, a, b, n in ((22.148, 2.225, 8.244, 2), (23.89, 20.258, 40.382, 6)):
            edge = Front(*[(s * x, a), (s * x, b)][::s])
            for j in range(n):
                u = edge.width * (j + .5) / n
                for z in (1.818, 5.021, 8.024):
                    top.poses.append(edge.place(u, z))
        side = Front(*[(s * 28.895, 8.244), (s * 28.895, 20.258)][::s])
        access.poses.append(side.place(side.width / 2, .073, scale=(1.38, 1, 1.439)))
        side.box(moulding, side.width / 2, 4.487, 4.744, 1.546, .269, .591)
    back = Front((23.89, 40.382), (-23.89, 40.382))
    for j in range(13):
        u = back.width * (j + .5) / 13
        for z in (1.733, 5.024, 8.016):
            if j in (1, 11) and z < 3:
                access.poses.append(back.place(u, .086))
            else:
                top.poses.append(back.place(u, z))
    tablet.link()
    lights.link()
    top.link()
    access.link()


def crest(site, web):
    stone = site.part("正脊 · 旗列", "jhTrim")
    light = site.part("正脊 · 五星", "plaster")
    relief = site.part("正脊 · 圆章", "jhGranite")
    pole = site.part("正脊 · 旗杆", "bridgeSteel")
    slab(stone, 0, DOOR + .013, 8.685, .784, 14.722, 15.223)
    slab(relief, 0, DOOR - .246, 5.601, .662, 15.087, 15.416)
    slab(relief, 0, DOOR - .291, 4.011, .511, 15.357, 15.644)
    pole.cylinder(0, DOOR + .148, 15.143, 20.47, .055, 10)
    pole.cylinder(0, DOOR + .148, 20.357, 20.541, .076, 12)
    for r, y, key in ((1.094, -.539, relief), (.957, -.622, stone)):
        n = 18 if web else 52
        profile = [(r * cos(tau * i / n), 16.156 + r * sin(tau * i / n)) for i in range(n)]
        _section(key, 0, DOOR, 0, profile, y, -.029)
    star = [(r * cos(pi / 2 + j * pi / 5), 16.256 + r * sin(pi / 2 + j * pi / 5))
            for j, r in enumerate((.774, .305) * 5)]
    _section(light, 0, DOOR, 0, star, -.775, -.594)
    for s in SIGNS:
        for i in range(6):
            x = s * (.842 + .537 * i)
            h = 17.083 - .186 * i
            points = [(x + s * u, z) for u, z in
                      ((-.263, 15.088), (.436, 15.096), (.592, h), (-.201, h - .33))]
            y = DOOR - .331 + i * .031
            _section(stone, 0, y, 0, points[::s], -.084, .317)
            light.beam((x + .181 * s, y - .113, 15.071), (x + .593 * s, y - .112, h + .088), .087)
            if not web:
                light.beam((x - .152 * s, y - .092, 15.219),
                           (x + .024 * s, y - .093, h - .255), .059)
        if not web:
            for i in range(5):
                blossom(light, s * (.288 + i * .396), DOOR - .552, 15.297 + i * .078, .187, 7)
    # Isolate the six stone posts in the restored view without an advertising banner.
    stud = Repeat("门廊 · 望柱")
    stem = stud.part("方身", "jhGranite")
    head = stud.part("盖顶", "jhTrim")
    slab(stem, 0, 0, .392, .427, 10.604, 12.372)
    slab(head, 0, 0, .577, .598, 10.677, 10.936)
    slab(head, 0, 0, .614, .642, 12.348, 12.534)
    if not web:
        head.lathe([(.221, 12.513), (.198, 12.588), (.124, 12.661), (.041, 12.719)], sides=10)
        for s in SIGNS:
            slab(head, s * .126, -.207, .044, .078, 10.867, 12.346)
    for i in range(6):
        stud.poses.append(placement(((i - 2.5) * COLUMN_PITCH, COLUMN_Y, 0)))
    stud.link()
    panel = site.part("门廊 · 镂空栏", "jhTrim")
    for z in (10.904, 11.394):
        slab(panel, 0, COLUMN_Y, 23.251, .176, z, z + .11)
    for i in range(-2, 3):
        for j in range(9):
            x = i * COLUMN_PITCH + (j - 4) * .456
            if web:
                slab(panel, x, COLUMN_Y, .075, .077, 10.981, 11.453)
            else:
                for s in SIGNS:
                    for t in SIGNS:
                        panel.beam((x, COLUMN_Y, 11.195 + t * .222),
                                   (x + s * .227, COLUMN_Y, 11.195), .063)


def build(web=False):
    site = Assembly("武汉剧院")
    volume(site, web)
    steps(site, web)
    pilasters(site, web)
    openings(site, web)
    flank(site, web)
    crest(site, web)
    site.finish()
