"""华中科技大学南一楼 · 喻家山主校区的轴线起点。

The two photographs recover the centre and its portico in Tripo. The
projecting wings and four end blocks are traced from OSM 98869006, then
adjusted against the university's 1988, 1993 and 2019 aerial photographs.
The 2019 drone view and a 2023 entrance view constrain the elevations.
Upper rooms, west and east courts and the blind north face are estimates.
The separate computing centre and the statue in the plaza are out of scope.
"""

from math import cos, pi, sin, tau

import bmesh

from courtyard import opening, pane, repeat
from gardens import Assembly, loft, slab
from mesh import Part, placement
from tower import raised_inscription, upright


# Match the portico and the parapet. Tripo exaggerates the storey heights
# and includes a patch of ground and trees well behind the main block.
REFERENCE = (79.62, -90, (3.006, 18.141, -.271))
DIRECTION = (.358, -1, .479)
SUN = (.653, .715, -1)
BACKDROP = (.723, .713, .643, 1)
EXPOSURE = -.196
DETAILS = (
    ("portal", "南一楼 · 门廊与透棂", (0, -13.49, 5.747), (-.262, -1, .117), 30.36),
    ("crown", "中楼 · 压檐与花带", (-21.107, -9.993, 30.05), (-.701, -1, .159), 20.54),
    ("court", "东翼 · 工字形内院", (88.79, -3.69, 11.02), (.808, -.47, .805), 82.02),
)
SIGNS = ("华中科技大学人工智能与自动化学院", "华中科技大学计算机科学与技术学院")
SOUTH = -10.87
NORTH = 6.41
PITCH = 5.4
LEVELS = (3.212, 7.32, 11.433, 15.389, 19.253, 23.188, 27.08, 30.994)
SIDES = (-1, 1)
LIME = "paleGranite"
SAND = "stone"
CREAM = "jhTrim"
ASH = "granite"


def forecourt():
    # Keep the back of the main block clear of the neighbouring 南六楼.
    left = [(-117, -40.8), (-94.29, -40.8), (-94.29, -36.87), (-65.131, -36.87),
            (-65.131, -9.23), (-49.16, -9.23), (-49.16, -13.82), (-19.25, -13.82),
            (-19.25, -20.004), (-12.85, -24.43)]
    right = [(117, 40.8), (94.29, 40.8), (94.29, 36.87), (65.131, 36.87),
             (65.131, 9.95), (18.79, 9.95), (18.79, 12.06)]
    stone = Part("南一楼 / 院坪 · 地台", ASH)
    stone.prism(left + [(-x, y) for x, y in reversed(left)]
                + right + [(-x, y) for x, y in reversed(right)], -6, .04)
    stone.finish()["terrain_skirt"] = True


def rectangle(x0, x1, y0, y1):
    return lambda d: [(x0-d, y0-d), (x1+d, y0-d), (x1+d, y1+d), (x0-d, y1+d)]


def masonry(site, web, name, outline, high, *, central=False):
    """Carry one continuous cap and drip around each stepped building outline."""
    def layer(label, material, offset, low, top):
        site.part(name + " · " + label, material).prism(outline(offset), low, top)
    layer("勒脚", "wtStone", .12, .01, 1.443)
    layer("外墙", LIME if central else SAND, 0, 1.42, high - .654)
    layer("压檐", CREAM, .838, high - .683, high - .243)
    if web:
        layer("平顶", "qcSlate", .904, high - .252, high)
    else:
        # Edge flashing wraps the flat roof, including the two re-entrant corners.
        rim = site.part(name + " · 女儿墙翻边", "qcSlate")
        area = sum(x * b - y * a for (x, y), (a, b) in zip(outline(0), outline(0)[1:]+outline(0)[:1]))
        profile = ((.904, -.252), (.904, -.041), (.182, -.032),
                   (.182, .324), (-.137, .324), (-.137, -.059))
        loft(rim, [[(x, y, high+rise) for x, y in outline(scale)[::1 if area > 0 else -1]]
                   for scale, rise in profile])
        layer("散水", "deck", .391, .029, .167)
        layer("裙线", ASH, .174, 1.369, 1.548)
        layer("裙边", LIME, .123, 1.529, 1.601)
        layer("过梁", LIME, .183, 4.624, 5.684)
        layer("过梁收口", ASH, .215, 4.549, 4.653)
        layer("过梁收口", CREAM, .226, 5.616, 5.735)
        layer("檐托", SAND, .327, high - 1.046, high - .641)
        layer("檐下阴影", "deck", .741, high - .786, high - .665)
        layer("滴水", LIME, .907, high - .354, high - .221)
        layer("防水卷材", "deck", -.185, high - .064, high + .023)


def glazing(web, units, top):
    """Pale sills, pivoting upper lights and the fine screen across the top row."""
    unit = Assembly("南一楼 · 钢窗")
    frame = unit.part("钢框", "ink")
    tones = ("tvGlass", "jhWindow", "wtGlass")
    buckets = [[], [], []]
    for i, pose in enumerate(units + top):
        k = (37*i*i + 213*i + i//7) % 67
        buckets[1 if k < 8 else 2 if k > 57 else 0].append(pose)
    for key, group in zip(tones, buckets):
        glass = Part("南一楼 · 钢窗 / 玻璃", key)
        pane(glass, web, 0, 0, 1, 1, .053, .079)
        glass.instance(group)
    if not web:
        ledge = unit.part("灰口石窗台", LIME)
        for s in SIDES:
            pane(frame, False, s * .489, 0, .031, 1.006, .089, .063)
            pane(frame, False, 0, s * .488, .984, .025, .095, .071)
        pane(frame, False, 0, 0, .026, .985, .082, .06)
        pane(frame, False, 0, .222, .972, .027, .084, .06)
        for u in (-.25, .25):
            pane(frame, False, u, -.129, .017, .713, .079, .061)
        for v in (-.267, -.037):
            pane(frame, False, 0, v, .98, .012, .077, .066)
        pane(ledge, False, 0, -.511, 1.105, .051, .193, .218)
        pane(ledge, False, 0, .518, 1.092, .048, .117, .146)
    repeat(unit, units + top)
    if top and not web:
        mesh = Part("中楼 / 顶层浅格网", "wtSash")
        for j in range(-6, 7):
            pane(mesh, False, j * .074, 0, .011, 1.008, .147, .025)
        for j in range(-3, 4):
            pane(mesh, False, 0, j * .159, .992, .015, .144, .113)
        mesh.instance(top)


def lower_bays(site, web, windows, piers):
    """Six-storey shoulders, five-storey links and the two double-return wings."""
    def bays(x, y, angle, count, spacing, levels, width=1.778, *, strip=.54, court=False):
        face = placement((x, y, 0), angle)
        for col in range(count):
            u = (col - .5 * (count - 1)) * spacing
            first = 1 if court and col == count // 2 else 0
            for z in LEVELS[first:levels]:
                windows.append(face @ opening(u, 0, z, width, 2.168))
            if col and strip:
                h = LEVELS[levels-1] - 3.849
                piers.append(face @ opening(u - spacing / 2, 0, 5.523 + .5 * h, strip, h))

    # One cut-out in each wing opens onto the trees between its two end towers.
    def return_arm(s):
        def outline(d):
            a, b, c = 67.43-d, 78.48+d, 96.58+d
            l, h = 23.722-d, 34.461+d
            return [(x*s, y) for x, y in (
                (a, -h), (c, -h), (c, -l), (b, -l), (b, l), (c, l), (c, h), (a, h))]
        return outline

    for s in SIDES:
        low, high = (29.982, 47.118) if s == 1 else (-47.118, -29.982)
        masonry(site, web, "六层副楼", rectangle(low, high, -9.474, 6.182), 26.286)
        for y, angle in ((-9.474, 0), (6.182, pi)):
            bays(s * 38.695, y, angle, 5, 2.609, 6, 1.707, strip=.643)
        bays(s * 47.118, -7.458, s * pi / 2, 1, 2.61, 5, 1.54)
        for y in (-3.552, -.981, 1.59, 4.161):
            windows.append(opening(s * 47.118, y, 23.472, 1.632, 1.354, s * pi / 2))

        a, b = sorted((s * 47.104, s * 67.455))
        masonry(site, web, "五层连楼", rectangle(a, b, -5.167, 5.431), 22.62)
        for y, angle in ((-5.167, 0), (5.431, pi)):
            bays(s * 57.2, y, angle, 5, 3.783, 5, 2.385, strip=.688)

        masonry(site, web, "翼院廊楼", return_arm(s), 18.459)
        bays(s * 78.48, 0, s * pi / 2, 11, 4.069, 4, 2.044, strip=.739, court=True)
        bays(s * 67.43, -19.883, -s * pi / 2, 7, 3.81, 4, 2.04, strip=.789)
        bays(s * 67.43, 19.933, -s * pi / 2, 7, 3.81, 4, 2.04, strip=.789)

        for front in SIDES:
            a, b = sorted((96.444*s, 114.89*s))
            c, d = sorted((18.517*front, 38.532*front))
            masonry(site, web, "翼端楼", rectangle(a, b, c, d), 22.419)
            face = 0 if front < 0 else pi
            bays(s * 82.329, front * 34.461, face, 7, 3.916, 4, 2.09, strip=.785)
            bays(s * 87.139, front * 23.722, pi - face, 4, 3.942, 4, 2.044)
            bays(s * 114.89, front * 28.523, s * pi / 2, 5, 3.594, 5, 1.768, strip=.55)
            bays(s * 105.669, front * 38.532, face, 4, 2.71, 5, 1.709, strip=.64)
            bays(s * 105.669, front * 18.517, pi - face, 4, 2.71, 5, 1.709, strip=.64)
            bays(s * 96.444, front * 21.16, -s * pi / 2, 1, 2.71, 5, 1.724)
            if not web:
                for j in range(-1, 2):
                    windows.append(opening(s * 96.444, front * (29.17 + j * 3.372),
                                           19.523, 1.616, 1.55, -s * pi / 2))


def steps(part, y, width, run, height):
    outline = [(y, .026)]
    for i in range(6):
        z = .04 + (height-.04)*(i+1)/6
        outline.extend([(y+run*i/6, z), (y+run*(i+1)/6, z)])
    # A fan from the heel avoids coplanar slivers between successive nosings.
    outline.append((y+run, .026))
    n = len(outline)
    faces = []
    for j in range(n-2):
        faces.extend(((n-1, j, j+1), (2*n-1, j+n+1, j+n)))
    faces.extend((i, i+n, (i+1)%n+n, (i+1)%n) for i in range(n))
    part.solid([(x, a, z) for x in (-width/2, width/2) for a, z in outline], faces)


def courtyard_entrances(web):
    unit = Assembly("翼院 · 侧门")
    slab(unit.part("门框", "qcScreen"), 0, -.147, 2.985, .372, 1.004, 4.49)
    for s in SIDES:
        slab(unit.part("门扇", "deepGlass"), s*.688, -.326, 1.231, .087, 1.304, 4.307)
        slab(unit.part("门套", LIME), s*1.603, -.228, .299, .503, .987, 4.837)
        if not web:
            slab(unit.part("横枋", "qcScreen"), s*.694, -.368, 1.274, .085, 3.426, 3.523)
            slab(unit.part("执手", "bronze"), s*.192, -.392, .056, .101, 2.051, 2.605)
    slab(unit.part("雨篷", LIME), 0, -.891, 4.543, 1.892, 4.376, 4.723)
    slab(unit.part("雨篷边", "deck"), 0, -.895, 4.598, 1.925, 4.632, 4.773)
    landing = unit.part("台阶", LIME)
    slab(landing, 0, -.725, 4.233, 1.495, .026, 1.018)
    steps(landing, -3.39, 4.207, 1.928, 1.017)
    repeat(unit, [placement((78.48*s, 0, 0), s*pi/2) for s in SIDES])


def main_block(site, web, windows, piers):
    masonry(site, web, "中楼", rectangle(-30, 30, SOUTH, NORTH), 35.063, central=True)
    top, orders, screens = [], [], []
    for face, angle in ((SOUTH, 0), (NORTH, pi)):
        frame = placement((0, face, 0), angle)
        for col in range(-4, 5):
            for row, z in enumerate(LEVELS):
                if row < 2 and (abs(col) < 2 or face == SOUTH and abs(col) == 2):
                    continue
                for s in SIDES:
                    target = top if row == 7 and face == SOUTH else windows
                    target.append(frame @ opening(col * PITCH + s * 1.048, 0, z, 1.673, 2.172))
            if col < 4:
                orders.append(frame @ placement(((col + .5) * PITCH, 0, 0)))
        for s in SIDES:
            for z in (3.215, 6.964, 10.003, 13.962, 17.995, 21.944, 25.699, 31.117):
                windows.append(frame @ opening(s * 27.186, 0, z, 1.662, 2.159))
        screens.append(frame)

    for s in SIDES:
        for j in range(5):
            for z in (28.732, 31.774):
                windows.append(opening(30*s, -8.496+3.162*j, z, 1.599, 1.889, s*pi/2))

    piers_kit = Assembly("翼楼 · 壁柱")
    pane(piers_kit.part("磨石柱带", LIME), web, 0, 0, 1, 1, .118, .134)
    repeat(piers_kit, piers)
    order = Assembly("中楼 · 通层壁柱")
    pane(order.part("扁柱", SAND), False, 0, 19.238, 1.351, 27.113, .142, .18)
    if not web:
        joints = order.part("石缝", "wtStone")
        for i in range(1, 35):
            pane(joints, False, 0, 5.691 + i * .782, 1.336, .018, .149, .028)
    repeat(order, orders)

    # Nine double bays and a stair slot at each end. The top windows are
    # divided by a narrow string course beneath the old patterned frieze.
    trim = Assembly("中楼 · 通檐带")
    lintel = trim.part("水平过梁", SAND)
    pane(lintel, False, 0, 28.513, 60.13, .614, .174, .198)
    pane(lintel, False, 0, 32.982, 60.24, .525, .216, .242)
    for s in SIDES:
        pane(trim.part("梯间石面", SAND), False, s*24.877, 19.296, 1.506, 27.175, .177, .226)
        if not web:
            for j in range(35):
                pane(trim.part("拼缝", "wtStone"), False, s*24.877, 5.743+j*.782,
                     1.459, .017, .188, .025)
        pane(lintel, False, s*25.44, 30.705, .612, 3.908, .191, .206)
    if not web:
        bead = trim.part("出线", CREAM)
        for z, width in ((28.883, .123), (32.672, .125), (33.32, .166)):
            pane(bead, False, 0, z, 60.322, width, .258, .288)
        for i in range(-87, 88):
            pane(trim.part("短竖纹", ASH), False, i*.342, 28.505, .027, .575, .189, .048)
        for j in range(-5, 6):
            pane(trim.part("木眼", "shadow"), False, j*PITCH, 33.698, .314, .189, .034, .06)
    repeat(trim, screens)
    if not web:
        crown_sprigs(screens)
        condensers()

    for s in SIDES:
        x = s * 22.524
        room = site.part("楼梯出屋面", LIME)
        slab(room, x, .075, 6.522, 5.643, 35.014, 37.742)
        slab(site.part("机房 · 小压檐", "qcSlate"), x, .075, 7.149, 6.16, 37.69, 37.992)
        if not web:
            for a in SIDES:
                for j in (-1, 0, 1):
                    windows.append(opening(x+j*1.6, .075+a*2.8215, 36.57,
                                           .971, 1.413, 0 if a < 0 else pi))
            # The rear doors open onto the roof, separate from the lift vents.
            slab(site.part("屋顶检修门", "qcScreen"), x-s*3.278, .109,
                 .095, 1.371, 35.041, 37.215)

    rod = site.part("屋脊 · 三脚天线", "steel")
    for j in range(3):
        a = j * tau / 3
        rod.beam((.317*cos(a), -9.493+.317*sin(a), 34.983), (0, -9.493, 36.68), .044)
    rod.cylinder(0, -9.493, 36.607, 36.873, .147, 6 if web else 16)
    if not web:
        for s in SIDES:
            rod.cylinder(s*28.448, -9.98, 35.012, 36.932, .038, 8)
    glazing(web, windows, top)


def crown_sprigs(screens):
    """Paired cloud scrolls around the small block directly over each pilaster."""
    tot = Assembly("南一楼 · 花带")
    pane(tot.part("方钮", "wtStone"), False, 0, 0, .18, .307, .333, .144)
    scrolls = tot.part("双向云卷", "deck")
    for s in SIDES:
        for j in range(2):
            # Curled ends remain readable beneath the projecting roof.
            arm = [(s*(.112+j*.43), -.183+j*.072), (s*(.321+j*.43), .079),
                   (s*(.577+j*.43), .079), (s*(.644+j*.43), -.022),
                   (s*(.586+j*.43), -.123), (s*(.466+j*.43), -.131)]
            for (x, z), (xx, zz) in zip(arm, arm[1:]):
                scrolls.beam((x, -.228, z), (xx, -.228, zz), .058)
    repeat(tot, [frame @ placement(((i+.5)*PITCH, 0, 32.988))
                 for frame in screens for i in range(-5, 5)])


def condensers():
    """Small wall-mounted split units, grouped by the occupied bays in the photo."""
    unit = Assembly("南一楼 · 空调外机")
    shell = unit.part("箱体", "tvWhite")
    shell.box((0, -.442, 0), (.806, .391, .589))
    for s in SIDES:
        arm = unit.part("承架", "steel")
        arm.box((s*.27, -.305, -.315), (.047, .681, .061))
        arm.beam((s*.27, -.56, -.32), (s*.27, .03, -.596), .035)
    face = unit.part("风轮", "bridgeSteel")
    upright(face, 0, [(-.074+.236*cos(i*tau/12), .236*sin(i*tau/12))
                      for i in range(12)], -.668, -.625)
    for j in range(-3, 4):
        shell.box((-.074, -.666, j*.063), (.471, .019, .018))
    # Preserve the uneven distribution seen on the old south wall.
    offsets = ((-2.1, -1.6, -.4, 1.85, 2.2), (-3.62, -2.98, -.46, 1.02, 2.27, 3.63),
               (-3.88, -3.22, -1.72, -1.23, .38, .89, 3.52),
               (-4.18, -3.16, -2.45, -1.9, -.75, .72, 1.09, 1.75, 3.35),
               (-3.49, -2.48, -1.49, -.52, 1.47, 2.511, 3.485, 3.88))
    repeat(unit, [placement((u*PITCH, SOUTH, LEVELS[j]-1.424))
                  for j, cols in enumerate(offsets, start=3) for u in cols])


def entrance(site, web, windows):
    granite = site.part("双层门廊 · 石柱", SAND)
    trim = site.part("双层门廊 · 柱帽", CREAM)
    post = site.part("双层门廊 · 铜牌", "bronze")
    plinth = site.part("双层门廊 · 踏步", LIME)
    wood = site.part("门厅 · 红木", "qcScreen")
    glass = site.part("门厅 · 高侧窗", "deepGlass")
    lintel = site.part("门廊 · 透棂底", "shadow")
    steel = site.part("门厅 · 铜活", "steel")
    slab(plinth, 0, -12.949, 22.405, 4.551, .016, 1.021)
    steps(plinth, -17.41, 15.622, 2.205, 1.019)
    slab(granite, 0, -12.508, 13.47, 3.563, 1, 8.376)
    slab(granite, 0, -12.793, 22.15, 4.036, 7.91, 9.471)
    slab(trim, 0, -12.928, 22.386, 4.389, 7.872, 8.089)
    slab(lintel, 0, -14.819, 12.87, .097, 8.235, 9.203)
    slab(site.part("门廊 · 平挑檐", LIME), 0, -13.368, 24.117, 5.428, 9.248, 9.794)
    slab(site.part("门廊 · 屋面", "qcSlate"), 0, -13.368, 24.192, 5.462, 9.76, 9.852)
    for s in SIDES:
        slab(granite, s*8.689, -12.777, 4.446, 3.954, .912, 8.106)
        slab(plinth, s*9.372, -16.088, 3.19, 2.633, .027, 1.163)
        for z in (3.132, 7.062):
            windows.append(opening(s*8.611, -14.754, z, 1.738, 1.808))
            windows.append(opening(s*12.175, SOUTH, z, 1.558, 1.89))
        for x in (2.728, 6.454, 10.594):
            slab(granite, s*x, -14.91, .496, .564, .942, 8.122)
            slab(trim, s*x, -14.921, .674, .644, 7.785, 8.165)
            slab(trim, s*x, -14.897, .674, .728, 1.003, 1.204)
            if not web:
                slab(granite, s*x, -14.892, .538, .568, 8.121, 9.44)
                slab(trim, s*x, -15.191, .033, .051, 1.19, 7.819)
                for i in range(1, 8):
                    slab(site.part("门廊 · 柱缝", ASH), s*x, -15.184, .488, .024,
                         1.201+i*.806, 1.217+i*.806)
        slab(post, s*2.728, -15.254, .438, .138, 2.112, 4.463)
        if not web:
            nameplate(s, SIGNS[0 if s < 0 else 1])

    # The outer pair of doors are set under plain panels, the middle under wood.
    for x, w, n in ((-4.579, 2.605, 2), (0, 4.52, 4), (4.579, 2.605, 2)):
        slab(glass, x, -14.313, w, .089, 1.016, 4.449)
        slab(glass, x, -14.318, w, .093, 6.072, 7.897)
        slab(wood, x, -14.36, w+.12, .132, 3.301, 3.441)
        slab(wood, x, -14.366, w+.137, .165, 1.015, 1.206)
        for i in range(n+1):
            u = x + w * (i/n-.5)
            slab(wood, u, -14.363, .117, .123, 1.017, 4.469)
        if web:
            continue
        for i in range(1, n*2):
            u = x + w * (i/(2*n)-.5)
            slab(steel, u, -14.371, .061, .062, 6.061, 7.913)
        for z in (6.671, 7.339):
            slab(steel, x, -14.373, w+.031, .052, z, z+.05)
        for i in range(n):
            u = x + w * ((i+.5)/n-.5)
            for f in SIDES:
                slab(wood, u+f*.374, -14.369, .064, .116, 1.19, 3.32)
            u += .31 if i%2==0 else -.31
            for z in (2.113, 2.513):
                post.box((u, -14.44, z), (.044, .229, .041))
            slab(post, u, -14.539, .037, .048, 2.107, 2.515)
    slab(wood, 0, -14.325, 4.587, .102, 4.42, 6.054)
    for j in range(-1, 2):
        slab(site.part("门廊 · 落堂板", "weatheredAshlar"), j*1.444, -14.382, 1.229, .079, 4.702, 5.794)
    if not web:
        door_trim(site)
    rear_entrance(site, windows)


def nameplate(sign, text):
    plate = Part("中楼 / " + text, "plaqueInk")
    raised_inscription(plate, text, 0, 0, 0, 1.226, .001, .012, vertical=True)
    pose = placement((sign*2.728, -15.328, 3.281), scale=(.186, 1, .113))
    mesh = plate.instance([pose])[0].data
    # Curve extrusion reverses the tiny inner wall of 智's upper-left counter.
    letters = bmesh.new()
    try:
        letters.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(letters, faces=list(letters.faces))
        letters.to_mesh(mesh)
    finally:
        letters.free()
    mesh.update()


def door_trim(site):
    fret = Assembly("门廊 · 透棂")
    relief = fret.part("方曲花格", SAND)
    for i in SIDES:
        points = [(i*.231, -.336), (i*.129, -.336), (i*.129, -.088), (i*.038, -.088),
                  (i*.038, .071), (i*.129, .071), (i*.129, .331), (i*.231, .331)]
        for (a, b), (x, y) in zip(points, points[1:]):
            relief.beam((a, -14.876, b), (x, -14.876, y), .062)
        relief.box((i*.23, -14.883, 0), (.054, .047, .71))
    repeat(fret, [placement((x+.462*(i-(count-1)/2), 0, 8.716))
                 for x, count in ((-4.576, 7), (0, 10), (4.576, 7)) for i in range(count)])

    lamp = Assembly("门廊 · 双头壁灯")
    iron = lamp.part("灯座", "ink")
    milk = lamp.part("白玻灯罩", "enamelWhite")
    slab(iron, 0, -15.231, .134, .196, 4.157, 4.773)
    for s in SIDES:
        iron.beam((0, -15.26, 4.418), (s*.149, -15.44, 4.789), .068)
        milk.lathe([(.041, 4.716), (.089, 4.841), (.079, 4.937), (.01, 5.059)],
                   (s*.149, -15.44, 0), sides=8)
    repeat(lamp, [placement((s*6.454, 0, 0)) for s in SIDES])

    # A low granite plinth with the open-book marker beside the first steps.
    block = site.part("南一楼 · 纪念碑座", "weatheredAshlar")
    slab(block, -8.747, -17.684, 1.97, .849, .026, .296)
    leaf = [(.247, .574), (.48, .599), (.732, .519), (.783, .451), (.761, .311), (.341, .314)]
    pages = [(0, .406), *leaf, (0, .273), *((-x, z) for x, z in reversed(leaf))]
    upright(site.part("南一楼 · 书页", "enamelWhite"), 0,
            [(-8.747+x, z) for x, z in pages], -18.006, -17.477)


def rear_entrance(site, windows):
    back = site.part("北门 · 门套", LIME)
    frame = site.part("北门 · 门扇", "qcScreen")
    glass = site.part("北门 · 天窗", "deepGlass")
    slab(back, 0, 7.184, 9.606, 1.929, .018, 1.028)
    for i in range(6):
        slab(back, 0, 8.292+i*.307, 8.3, .319, .031, 1.018 - i*.161)
    slab(back, 0, 7.443, 9.919, 2.435, 4.752, 5.22)
    slab(frame, 0, 6.612, 7.543, .457, 1.012, 4.641)
    for i in range(6):
        slab(glass, (i-2.5)*1.205, 6.837, 1.045, .064, 1.296, 4.423)
    for s in SIDES:
        slab(back, s*4.097, 7.576, .537, .546, 1.01, 4.898)
        windows.append(opening(s*5.688, NORTH, 3.149, 1.77, 2.13, pi))
    for i in range(-2, 3):
        windows.append(opening(i*2.596, NORTH, 7.337, 1.801, 2.11, pi))


def build(web=False):
    forecourt()
    site = Assembly("华中科技大学南一楼")
    windows, piers = [], []
    lower_bays(site, web, windows, piers)
    courtyard_entrances(web)
    entrance(site, web, windows)
    main_block(site, web, windows, piers)
    return site.finish()
