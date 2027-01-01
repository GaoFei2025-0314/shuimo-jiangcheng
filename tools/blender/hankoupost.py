"""汉口邮政大楼 · 上海路邮政支局

The 1953 replacement on the Shanghai Road / Dongting Street corner.
Align the Tripo entrance to the chamfer of OSM way 1313911146. Restore
the open court and correct the unequal wings from HUST's 2023 site plan.
Fenestration, heights and the service court are photograph-based estimates.
"""
from math import cos, radians, sin

from civic import _section
from gardens import Assembly, flight, slab
from hankou_facades import Front, Repeat, casement, inset, panel, terrain
from industrial import lettering
from mesh import placement
from tower import raised_inscription

REFERENCE = (55.78, -90, (2.414, -2.063, .045))
DIRECTION = (.186, -1, .427)
SUN = (.474, 1.022, -1)
DETAILS = (
    ("counter", "街角 · 切角门厅与邮政标识", (0, -26.438, 7.94), (.103, -1, .138), 21.673),
    ("return", "洞庭街 · 通高壁柱和石材窗套", (13.817, -14.485, 7.671), (.711, -.931, .286), 24.817),
)
FRONT = -26
HALF = 5.342
DEPTH = 15.43
SIGNS = (-1, 1)
LEVEL = 1.278


def footprint():
    # The two measured street directions differ by 71.3 degrees. The court
    # itself has a short return across the elbow, as in the published plan.
    sides = []
    for sign, degrees, length in ((-1, 54.77, 56.304), (1, 53.914, 46.721)):
        c, s = cos(radians(degrees)), sin(radians(degrees))
        start = (sign * HALF, FRONT)
        end = (sign * (HALF + c * length), FRONT + s * length)
        back = (end[0] - sign * DEPTH * s, end[1] + DEPTH * c)
        elbow = (sign * 1.834, back[1] - (abs(back[0]) - 1.834) * s / c)
        sides.append((start, end, back, elbow))
    left, right = sides
    return [left[0], *right, *reversed(left[1:])]


def cornice(part, ring, depth, width, bottom, top):
    """Mitre a coping all the way around the open courtyard."""
    outer, inner = inset(ring, depth), inset(ring, depth + width)
    for i in range(len(ring)):
        part.prism((outer[i - 1], outer[i], inner[i], inner[i - 1]), bottom, top)


def mass(site, ring, web):
    base = site.part("台基 · 毛面花岗石", "granite")
    wall = site.part("两翼 · 灰白石材", "paleGranite")
    edge = site.part("两翼 · 线脚", "tvWhite")
    shade = site.part("两翼 · 挑檐底", "wtStone")
    top = site.part("屋面 · 细石保护层", "deck")
    terrain("上海路邮局 · 临街地基", inset(ring, -.285))
    base.prism(inset(ring, -.105), .042, .36)
    wall.prism(ring, .344, 14.804)
    base.prism(inset(ring, -.072), .354, 1.443)
    shade.prism(inset(ring, -.165), 1.439, 1.559)
    wall.prism(inset(ring, -.203), 1.55, 1.752)
    # The belt at the top of the giant order separates the short upper row.
    shade.prism(inset(ring, -.269), 10.344, 10.473)
    wall.prism(inset(ring, -.327), 10.461, 11.211)
    edge.prism(inset(ring, -.369), 11.204, 11.319)
    shade.prism(inset(ring, -.14), 14.213, 14.445)
    wall.prism(inset(ring, -.303), 14.438, 14.644)
    top.prism(inset(ring, .135), 14.791, 14.869)
    cornice(wall, ring, -.028, .318, 14.642, 15.186)
    cornice(edge, ring, -.135, .517, 15.169, 15.298)
    if not web:
        for i in (1, 7):
            a, b = ring[i], ring[(i + 1) % len(ring)]
            side = Front(a, b)
            for j in range(1, round(side.width / 3.9)):
                u = j * side.width / round(side.width / 3.9)
                side.box(shade, u, 14.878, .048, DEPTH - .67, .057, -DEPTH / 2)


def street_bay(web, pitch):
    """Two recessed sashes between full-height piers and a short attic light."""
    bay = Repeat("临街窗格")
    face = bay.part("石材 · 宽壁柱", "paleGranite")
    bead = bay.part("浅线脚", "tvWhite")
    joint = bay.part("嵌缝", "granite")
    frame = bay.part("钢窗", "steel")
    dark = bay.part("玻璃", "jhWindow")
    light = bay.part("气窗", "tvGlass")
    for side in SIGNS:
        u = side * (pitch - 1.87) / 2
        face.box((u, -.103, 6.054), (.815, .329, 8.615))
        if not web:
            for offset in (-.125, .125):
                bead.box((u + offset, -.268, 6.048), (.056, .055, 8.598))
            for j in range(1, 10):
                joint.box((u, -.263, 1.752 + j * .859), (.809, .023, .016))
    for z0, z1, width in ((1.759, 4.328, pitch - 2.575),
                          (7.311, 9.939, pitch - 2.575), (11.869, 13.972, 1.884)):
        h = z1 - z0
        m = (z1 + z0) / 2
        panel(dark, 0, m, width, h, .09, .05, web)
        panel(light, 0, z0 + .856 * h, width, h * .286, .068, .061, web)
        panel(frame, 0, z0 + .715 * h, width + .046, .078, .076, .113, web)
        panel(frame, 0, z0 - .057, width + .12, .114, .167, .157, web)
        if width > 1.4 or not web:
            panel(frame, 0, m, .056, h, .077, .106, web)
        if web:
            continue
        for s in SIGNS:
            panel(frame, s * width / 2, m, .061, h + .061, .098, .112, False)
        panel(frame, 0, z1 - .018, width + .02, .061, .073, .106, False)
    if not web:
        panel(face, 0, 5.783, pitch - 2.618, 2.941, .157, .105, False)
        for z in (4.39, 7.251):
            panel(bead, 0, z, pitch - 2.551, .106, .236, .176, False)
    return bay


def condenser():
    """Projecting cases on the upper street sills, on angle brackets."""
    unit = Repeat("三层 · 临街机位")
    frame = unit.part("托臂", "bridgeSteel")
    panel = unit.part("面板", "granite")
    grille = unit.part("百叶", "wtSash")
    unit.part("机壳", "tvWhite").box((0, -.336, .463), (.911, .389, .669))
    panel.box((-.071, -.534, .46), (.621, .037, .522))
    for i in range(7):
        grille.box((-.073, -.553, .242 + i * .073), (.592, .027, .034))
    for x in (-.312, .312):
        frame.box((x, -.248, .112), (.067, .577, .078))
        frame.beam((x, .009, -.25), (x, -.437, .106), .057)
    return unit


def elevations(site, ring, web):
    wall = site.part("临街转折 · 加厚壁带", "paleGranite")
    shade = site.part("壁带 · 收边", "granite")
    units = condenser() if not web else None
    for i, count in ((1, 11), (7, 13)):
        side = Front(ring[i], ring[(i + 1) % 8])
        lead, stop = (3.635, .825) if i == 1 else (1.103, 3.635)
        pitch = (side.width - lead - stop) / count
        bay = street_bay(web, pitch)
        for j in range(count):
            bay.poses.append(side.place(lead + (j + .5) * pitch, 0))
            if units and j in ((0, 2, 4, 6, 7, 9) if i == 1 else (3, 5, 8, 10)):
                units.poses.append(side.place(lead + (j + .5) * pitch - .531, 11.615))
        bay.link()
        # Projecting bands mark the ends of the first run of pilasters.
        for k in (0, count, 7 if i == 1 else 6):
            u = lead + k * pitch
            side.box(wall, u, 6.05, .521, .393, 8.63, .155)
            side.box(shade, u, 10.326, .598, .421, .131, .177)
        if not web:
            for z, out in ((.855, .073), (11.75, .005), (12.561, .003), (13.342, .004)):
                side.box(shade, side.width / 2, z, side.width, .024, .023, out)
    if units:
        units.link()
    rear = casement("内院 · 办公窗", web, 1.748, 2.176, glass="tvGlass",
                    frame="steel", trim=.094, sill=True)
    gate = casement("后勤门", web, 2.268, 3.102, glass="deepGlass",
                    frame="wtSash", trim=.216, sill=False)
    for i, count in ((2, 4), (3, 8), (4, 1), (5, 10), (6, 4)):
        side = Front(ring[i], ring[i + 1])
        for j in range(count):
            u = side.width * (j + .5) / count
            for z in (2.194, 7.352, 11.905):
                if i in (3, 5) and j == count // 2 and z < 3:
                    gate.poses.append(side.place(u, 1.734))
                    for k in range(10):
                        height = .05 + .169 * (k + 1)
                        side.box(wall, u, height / 2, 2.851, .328, height, 3.118 - .328 * k)
                else:
                    rear.poses.append(side.place(u, z))
    gate.link()
    rear.link()


def postal_sign(site, web):
    # The characters read left-to-right; raised_inscription defaults to R-to-L.
    band = site.part("标志 · 花岗石门楣", "tvWhite")
    shadow = site.part("标志 · 收口", "granite")
    ink = site.part("标志 · 金属字", "ink")
    green = site.part("标志 · 邮绿", "glaze")
    slab(band, 0, -26.947, 11.993, 2.116, 6.915, 7.857)
    slab(shadow, 0, -26.979, 12.172, 2.225, 7.843, 7.943)
    slab(band, 0, -26.968, 12.211, 2.329, 7.939, 8.052)
    raised_inscription(ink, "政邮国中", 0, -28.027, 7.393, .876, .000757,
                       .036, center_x=-.867, face_only=web)
    # Flying-yan postal device. The parallel strokes lie on the stone face.
    for shift in (-.247, -.083, .081, .245):
        u = -3.246 + shift * .73
        a = 7.386 + shift
        _section(green, u, -28.004, 0,
                 [(-.49, a - .06), (.322, a - .06), (.445, a + .055), (-.368, a + .055)], -.071, .024)
    _section(green, -3.313, -28.004, 0,
             [(-.314, 7.034), (-.088, 7.034), (.385, 7.732), (.164, 7.732)], -.084, .012)
    if not web:
        lettering(ink, "CHINA POST", 2.449, -28.029, 7.341, 2.873, .418, .065)


def frontage(site, web):
    pier = site.part("门厅 · 方柱", "paleGranite")
    pale = site.part("门厅 · 贴面", "tvWhite")
    joints = site.part("转角 · 石缝", "granite")
    base = site.part("台阶 · 整石", "stone")
    rail = site.part("平台 · 金属栏杆", "bridgeSteel")
    # Two full-height strips bridge the upper sashes. Recess the entry below.
    slab(pier, 0, -25.091, 10.921, 3.301, 7.329, 15.808)
    slab(joints, 0, -25.072, 11.027, 3.614, 15.682, 15.903)
    slab(pier, 0, -25.017, 11.37, 3.926, 15.886, 16.141)
    slab(pale, 0, -25.046, 11.791, 4.283, 16.126, 16.283)
    upper = casement("街角 · 三联窗", web, 1.732, 1.997, rows=(.712,),
                     glass="steel", frame="ink", trim=.082, sill=False)
    for row, sill in enumerate((8.045, 12.116)):
        for u in (-2.37, 0, 2.37):
            upper.poses.append(placement((u, -26.741, sill), 0, (1, 1, 1.096 if row == 0 else 1)))
    upper.link()
    for sign in SIGNS:
        x = sign * 4.403
        slab(pier, x, -26.798, 2.064, 2.171, 1.251, 6.954)
        slab(pale, sign * 3.451, -26.845, .299, 2.269, 1.252, 6.969)
        slab(pier, sign * 5.212, -26.875, .403, 2.199, 1.248, 6.979)
        if not web:
            for u in (1.035, 1.184, 1.333, 3.452):
                slab(pale, sign * u, -26.782, .065, .126, 7.993, 14.178)
            for j in range(1, 8):
                slab(joints, x, -27.877, 1.529, .026, 1.253 + j * .71, 1.271 + j * .71)
    if not web:
        for j in range(1, 9):
            slab(joints, 0, -26.735, 10.824, .026, 8.029 + .853 * j, 8.045 + .853 * j)
        for u in (-4.354, -3.337, 3.337, 4.354):
            slab(joints, u, -26.734, .016, .027, 8.041, 15.674)
        for x, kind in ((-4.438, "bronze"), (4.435, "ink")):
            plate = site.part("门厅 · 牌匾", kind)
            slab(plate, x, -27.911, .62, .077, 3.771, 4.119)
    # Six glazed leaves with a transom, under the recessed green head.
    glass = site.part("门厅 · 玻璃门", "deepGlass")
    metal = site.part("门厅 · 金属门框", "bronze")
    slit = site.part("门厅 · 防撞带", "jhRed")
    fascia = site.part("门厅 · 绿底招牌", "glaze")
    slab(glass, 0, -26.124, 6.848, .319, 1.227, 5.861)
    slab(fascia, 0, -26.891, 6.771, 1.939, 6.183, 6.959)
    slab(metal, 0, -26.315, 6.83, .167, 5.749, 6.231)
    for i in range(-3, 4):
        slab(metal, i * 1.074, -26.304, .107, .126, LEVEL - .013, 5.939)
    for z in (1.323, 4.542):
        slab(metal, 0, -26.337, 6.527, .138, z - .083, z + .083)
    if not web:
        for i in range(-3, 3):
            slab(slit, (i + .5) * 1.074, -26.291, .991, .026, 2.704, 2.815)
        for i in (-2, 0, 2):
            for dx in (-.146, .146):
                x = 1.074 * i + dx
                for z in (2.264, 3.107):
                    slab(rail, x, -26.38, .046, .212, z, z + .052)
                slab(rail, x, -26.478, .052, .047, 2.233, 3.189)
    slab(base, 0, -27.116, 10.938, 2.454, .036, LEVEL)
    flight(base, 0, -30.962, 7.838, 2.641, .021, LEVEL, 8)
    if not web:
        for i in range(8):
            high = .021 + (LEVEL - .021) * (i + 1) / 8
            slab(joints, 0, -30.933 + 2.641 * i / 8, 7.843, .102, high - .049, high + .006)
        for i in range(-3, 4):
            h = 1.119 * i
            for j in range(8):
                high = .021 + (LEVEL - .021) * (j + 1) / 8
                slab(joints, h, -30.79 + j * 2.641 / 8, .014, .311, high - .023, high + .005)
    for sign in SIGNS:
        slab(pier, sign * 4.689, -28.524, 1.537, .709, 0, LEVEL + .028)
        if not web:
            for j in range(4):
                x = sign * (3.989 + .457 * j)
                slab(rail, x, -28.804, .061, .062, 1.253, 2.388)
            for z in (1.536, 1.806, 2.071, 2.381):
                slab(rail, sign * 4.673, -28.801, 1.479, .069, z - .028, z + .028)
    postal_sign(site, web)


def build(web=False):
    site = Assembly("上海路邮政支局")
    ring = footprint()
    mass(site, ring, web)
    elevations(site, ring, web)
    frontage(site, web)
    site.finish()
