"""武汉大学老理学院 · 九一二操场北侧的科学会堂。

Match the drum and left stair in the partial Tripo capture. The other
stair and four associated buildings are absent from the capture. The
Greek cross, covered walks, two levels of court and both pairs of wings
follow the mapped building outlines (1444076090–95). The university
gives the dome diameter as 20 m. The vertical offsets, gallery openings
and the rear laboratory parapets are estimates from the campus photographs.
"""

from math import atan2, ceil, cos, pi, sin, tau

from mathutils import Vector

from courtyard import opening, pane, repeat
from gardens import Assembly, loft, slab
from mesh import Part, placement
from roofwork import moulding
from tower import raised_inscription, upright


REFERENCE = (39.62, -114.76, (-5.807, -14.920, 5.49))
DIRECTION = (0.504, -1, 0.47)
SUN = (0.653, 0.785, -1)
BACKDROP = (0.723, 0.715, 0.644, 1)
EXPOSURE = -0.203
DETAILS = (
    ("drum", "科学会堂 · 穹顶与题额", (0, -18.4, 14.413), (-.183, -1, .157), 39.54),
    ("stairs", "半圆楼梯间 · 琉璃瓦连廊", (17.708, -12.107, 10.623), (.328, -1, .206), 25.463),
    ("frieze", "实验室 · 眉檐与檐下花饰", (-41.38, 22.2, 11.52), (.621, 1, .155), 22.716),
)

Z = Vector((0, 0, 1))
SIDES = (-1, 1)
QUARTERS = (0., pi / 2, pi, -pi / 2)
HALL = -10.
WALK = 2.716
DECK = 6.423
PARAPET = DECK + 8.596
STONE = "paleGranite"
TRIM = "granite"
WASH = "stone"
TILES = "patina"


def windows(name, web, poses, *, nx=3, nz=4, red=False, tall=False):
    """One sash and reveal, scaled to each individual masonry opening."""
    unit = Assembly(name)
    glass = unit.part("窗玻璃", "wtGlass" if red else "tvGlass")
    bar = unit.part("钢窗与木棂", "qcWood" if red else "ink")
    trim = unit.part("窗楣", "jhTrim")
    pane(glass, web, 0, 0, 1, 1, .086, .102)
    if not web:
        for s in SIDES:
            pane(trim, False, s * .535, 0, .092, 1.095, .163, .204)
            pane(trim, False, 0, s * .523, 1.166, .061, .172, .201)
            pane(bar, False, s * .482, 0, .047, 1.006, .129, .077)
            pane(bar, False, 0, s * .48, .995, .046, .133, .077)
    if not web or red:
        count = 2 if web else nx
        for i in range(1, count):
            pane(bar, web, i / count - .5, 0, .054 if web else .026, .997, .118, .071)
    if not web or tall:
        count = 2 if web else nz
        for i in range(1, count):
            width = .047 if web or (tall and 2 * i == count) else .015
            pane(bar, web, 0, i / count - .5, .997, width, .122, .07)
    repeat(unit, poses)


def relief_crest(part, side, x, y, z, scale):
    """Stepped end finial with the small central cloud form in silhouette."""
    shape = [(-.826, -.04), (-.826, .281), (-.641, .32), (-.602, .461),
             (-.338, .494), (-.31, .59), (0, .688), (.31, .59), (.338, .494),
             (.602, .461), (.641, .32), (.826, .281), (.826, -.04)]
    upright(part, side, [(x + a * scale, z + b * scale) for a, b in shape], y - .173, y + .173)


def slope(site, label, web, x, y, angle, eave, reach, outer, inner, slope_height, curl, *, pitch=.23, hips=None):
    # A sealed patch runs from eave to ridge. Tile rolls stay parallel
    # and stop when they meet a hip, even on a trapezoidal corner canopy.
    tile = site.part(label + " · 琉璃瓦", TILES)
    lip = site.part(label + " · 瓦口", "wtStone")
    across = Vector((cos(angle), sin(angle), 0))
    along = Vector((-sin(angle), cos(angle), 0))
    start = Vector((x, y, eave))
    cols, steps = (4, 2) if web else (16, 6 if reach > 3 else 3)

    def point(u, t):
        half = (outer + t * (inner - outer)) * .5
        h = slope_height * (.418 * t + .582 * t * t) + curl * u ** 4 * (1 - t) ** 3
        return start + across * (u * half) + along * (reach * t) + Z * h

    top = [[point(2 * j / cols - 1, i / steps) for j in range(cols + 1)] for i in range(steps + 1)]
    points = [p for row in top for p in row]
    n = len(points)
    stride = cols + 1
    faces = []
    for i in range(steps):
        for j in range(cols):
            k = i * stride + j
            for tri in ((k, k + 1, k + stride), (k + stride, k + 1, k + stride + 1)):
                faces.extend((tri, tuple(n + q for q in reversed(tri))))
    path = [*range(cols), *range(cols, n - 1, stride),
            *range(n - 1, n - 1 - cols, -1), *range(n - 1 - cols, 0, -stride)]
    for a, b in zip(path, path[1:] + path[:1]):
        if hips is None or abs(b - a) == 1:
            faces.append((a, a + n, b + n, b))
    vertices = points + [p - Z * .171 for p in points]
    if hips is None:
        tile.solid(vertices, faces)
    else:
        hips.append((stride, vertices, faces))
    moulding(lip, [p - Z * .16 for p in top[0]], .183, .082)
    if web:
        return
    rolls = site.part(label + " · 筒瓦", "glaze")
    ends = site.part(label + " · 椽头", "jhTrim")
    count = round(outer / pitch)
    for i in range(count):
        distance = outer * ((i + .5) / count - .5)
        last = 1. if 2 * abs(distance) <= inner else (outer - 2 * abs(distance)) / (outer - inner)
        line = []
        for step in range(max(1, ceil(last * steps)) + 1):
            t = min(step / steps, last)
            u = 2 * distance / (outer + t * (inner - outer))
            line.append(point(u, t) - .009 * Z)
        moulding(rolls, line, pitch * .552, .079)
        ends.beam(line[0] + .061 * along - .193 * Z, line[0] + .314 * along - .135 * Z,
                  pitch * .555, .123)


def hip(site, label, web, x, y, width, depth, z, rise, *, half=False):
    # The laboratories take a shallow hipped belt, with the wall continuing
    # through its centre. The two front wings carry full hip roofs.
    run = 1.506 if half else (depth - .254) * .5
    crest = site.part(label + " · 石脊", "wtStone")
    hips = []
    for i, a in enumerate(QUARTERS):
        w, d = (width, depth) if i % 2 == 0 else (depth, width)
        outer = Vector((sin(a), -cos(a), 0))
        corner = Vector((cos(a), sin(a), 0))
        middle = Vector((x, y, z)) + outer * (.5 * d)
        lift = .296 if half else .523
        slope(site, label, web, middle.x, middle.y, a, z, run, w, w - 2 * run, rise, lift, hips=hips)
        line = []
        count = 2 if web else (6 if run > 3 else 3)
        for j in range(count + 1):
            t = j / count
            h = rise * (.418 * t + .582 * t * t) + lift * (1 - t) ** 3
            line.append(middle + corner * (.5 * w - run * t) - outer * (run * t) + Z * h)
        moulding(crest, line, .214, .171)
        if not web:
            crest.beam(line[0] - .061 * Z, line[0] + .196 * Z + .12 * (outer + corner), .196)
    # Share the two arrises of neighbouring slopes instead of leaving
    # two coincident end faces inside each hip.
    points, faces, index = [], [], {}
    for i, (stride, patch, strips) in enumerate(hips):
        ids = []
        for j, p in enumerate(patch):
            row, col = divmod(j, stride)
            key = ((i + 1) % 4, row, 0) if col == stride - 1 else (i, row, col)
            if key not in index:
                index[key] = len(points)
                points.append(p)
            ids.append(index[key])
        faces.extend(tuple(ids[v] for v in face) for face in strips)
    site.part(label + " · 琉璃瓦", TILES).solid(points, faces)
    if not half:
        extent = width - 2 * run
        slab(crest, x, y, extent + .407, .431, z + rise - .284, z + rise + .368)
        for s in SIDES:
            end = x + s * .5 * extent
            crest.beam((end - s * .27, y, z + rise + .196),
                       (end + s * .264, y, z + rise + .663), .348, .28)


def dome(site, web):
    center = (0, HALL, 0)
    base = PARAPET + 3.792
    bands = site.part("主厅 · 鼓座", STONE)
    bands.lathe([(10.17, PARAPET - .629), (10.17, PARAPET + .159),
                 (9.931, PARAPET + .294), (9.931, base - .343),
                 (10.108, base - .281), (10.108, base), (9.913, base + .082)],
                center, 48 if web else 96)
    windows("科学会堂 · 高侧窗", web, [
        opening(9.908 * sin(a), HALL - 9.908 * cos(a), PARAPET + 1.728, 1.799, 1.486, a)
        for a in (i * tau / 24 for i in range(24))
    ], nx=4, nz=2, red=True)
    bay = Assembly("主厅 · 鼓座壁柱")
    pier = bay.part("石柱", TRIM)
    slab(pier, 0, 0, .464, .386, .044, 3.534)
    if not web:
        slab(pier, 0, -.109, .597, .327, .178, .59)
        slab(pier, 0, -.076, .565, .373, 3.122, 3.389)
        slab(bay.part("柱芯", STONE), 0, -.187, .221, .057, .553, 3.146)
    repeat(bay, [placement((9.962 * sin(a), HALL - 9.962 * cos(a), PARAPET), a)
                 for a in ((i + .5) * tau / 24 for i in range(24))])

    # Spherical cap on a 20 m springing circle. The radial joint mouldings
    # follow exactly the same meridian as the stone, stopping before the pole.
    radius, rise = 10., 4.695
    arc = (radius * radius + rise * rise) / (2 * rise)
    opening_angle = atan2(radius, arc - rise)
    count = 7 if web else 22
    section = []
    for i in range(count + 1):
        t = opening_angle * (1 - i / count)
        section.append((arc * sin(t), base + rise - arc * (1 - cos(t))))
    shell = site.part("科学会堂 · 钢筋混凝土穹顶", "wtStone")
    shell.smooth_angle = 24
    shell.lathe(section, center, 32 if web else 96)
    seam = site.part("科学会堂 · 穹顶分缝", "qcSlate")
    if web:
        seam.cylinder(0, HALL, base + rise - .113, base + rise + .084, .445, 12)
        return
    for i in range(24):
        t = i * tau / 24
        line = [Vector((r * sin(t), HALL - r * cos(t), z)) for r, z in section[:-1]]
        moulding(seam, line, .024, .016)
    for r, z in section[3:-1:3]:
        for k in range(96):
            a, b = k * tau / 96, (k + 1) * tau / 96
            seam.beam((r * sin(a), HALL - r * cos(a), z), (r * sin(b), HALL - r * cos(b), z), .019)
    seam.lathe([(.607, base + rise - .048), (.607, base + rise + .016), (.354, base + rise + .084)],
               center, 24)


def portal(site, web):
    front = HALL - 15.914
    stone = site.part("正门 · 石作", WASH)
    trim = site.part("正门 · 线脚", "jhTrim")
    wood = site.part("正门 · 菱花门扇", "qcWood")
    crest = site.part("正门 · 角花", TRIM)
    dark = site.part("正门 · 门洞", "qcScreen")
    slab(stone, 0, front - .02, 6.227, .217, DECK + .326, DECK + 6.804)
    for i in range(3):
        run = .987 - .321 * i
        stone.box((0, front + .036 - run / 2, DECK + .068 + .16 * i), (2.647 - .061 * i, run, .181))
    slab(dark, 0, front - .123, 2.148, .17, DECK + .407, DECK + 4.76)
    for s in SIDES:
        slab(wood, .493 * s, front - .211, .97, .082, DECK + .446, DECK + 3.052)
        if not web:
            for k in range(3):
                z = DECK + .897 + k * .85
                points = [Vector((.491 * s + .391 * sin(a), front - .253, z - .355 * cos(a)))
                          for a in QUARTERS]
                for p, q in zip(points, points[1:] + points[:1]):
                    dark.beam(p, q, .068)
                upright(wood, 0, [(.491 * s + .253 * sin(a), z - .212 * cos(a)) for a in QUARTERS],
                        front - .295, front - .228)
            slab(site.part("正门 · 铜执手", "bronze"), .128 * s, front - .297, .061, .106,
                 DECK + 1.397, DECK + 1.732)
        slab(trim, 1.136 * s, front - .157, .205, .229, DECK + .422, DECK + 6.799)
        slab(trim, s * 2.987, front - .118, .19, .171, DECK + 1.567, DECK + 6.692)
        slab(stone, s * 4.487, front - .054, 2.989, .246, DECK + 1.588, DECK + 1.727)
        relief_crest(crest, 0, s * 4.793, front + .137, PARAPET - .062, 1.132)
        if not web:
            relief_crest(trim, 0, s * 4.793, front + .089, PARAPET + .031, .812)
            trim.box((s * 4.793, front + .05, PARAPET + .235), (1.639, .321, .197))
    slab(trim, 0, front - .093, 6.07, .25, DECK + 4.811, DECK + 5.119)
    slab(trim, 0, front - .175, 2.214, .211, DECK + 3.087, DECK + 3.25)
    if not web:
        mesh = site.part("正门 · 气窗", "wtSash")
        for sign in SIDES:
            for j in range(-7, 8):
                x = j * .247
                u, v = max(-.718, -1.006 - x), min(.718, 1.006 - x)
                mesh.beam((x + u, front - .215, DECK + 3.997 + sign * u),
                          (x + v, front - .215, DECK + 3.997 + sign * v), .032)
        raised_inscription(dark, "理學院"[::-1], 0, front - .072, DECK + 7.411, 1.309, .000674, .092)
    windows("门额 · 气窗", web, [opening(s * 2.019, front - .153, DECK + 5.884, 1.402, 1.196)
                              for s in SIDES] + [opening(0, front - .169, DECK + 5.884, 2.086, 1.196)],
            nx=4, nz=2, red=True)
    windows("门堂 · 窗", web, [opening(s * 2.019, front - .158, DECK + 3.267, 1.396, 2.931)
                              for s in SIDES], nx=3, nz=4, red=True, tall=True)


def gallery(web):
    # The four diagonal window bays are recessed between the arms of the cross.
    unit = Assembly("会堂 · 斜窗与回檐")
    beam = unit.part("挑梁", WASH)
    trim = unit.part("线脚", TRIM)
    glass = unit.part("窗玻璃", "wtGlass")
    frame = unit.part("木框", "qcWood")
    for x in (-1.793, 0., 1.793):
        for z, h in ((3.477, 3.751), (6.304, 1.255)):
            pane(glass, web, x, z, 1.476, h, .081, .109)
            if not web:
                for dx in (-.739, -.245, .245, .739):
                    pane(frame, False, x + dx, z, .057, h, .096, .085)
                for dz in (-.49, -.25, .25, .49):
                    pane(frame, False, x, z + h * dz, 1.52, .047, .097, .081)
            pane(frame, web, x, z, 1.52, .089, .119, .101)
    for i in range(4):
        x = (i - 1.5) * 1.793
        slab(beam, x, -.083, .272, .299, 1.29, 7.39)
        beam.beam((x, 0, 7.117), (x, -1.571, 6.975), .197, .245)
        if not web:
            beam.beam((x, -.142, 6.74), (x, -.84, 7.031), .124, .147)
    slab(trim, 0, -.053, 6.359, .279, 1.353, 1.637)
    slope(unit, "斜窗", web, 0, -1.767, 0, 7.134, 1.894, 9.85, 6.321, .975, .193)
    repeat(unit, [placement((x * 8.192, HALL + y * 8.192, DECK), atan2(x, -y))
                  for x in SIDES for y in SIDES])


def stair_turrets(site, web):
    # Paired half-round stairs turn into the raised east and west walks.
    side = Assembly("半圆楼梯间")
    wall = side.part("弧墙", TRIM)
    cap = side.part("弧形檐带", "wtStone")
    wall.lathe([(3.065, -.029), (3.065, 1.611), (3.017, 1.713), (3.017, 6.361)],
               sides=20 if web else 60)
    cap.lathe([(3.171, 6.174), (3.239, 6.36), (3.239, 6.983), (3.117, 7.061)],
              sides=20 if web else 60)
    side.part("小穹窿", STONE).lathe([(3.151, 6.93), (2.814, 7.344), (2.139, 7.655),
                                    (1.12, 7.906), (0., 7.98)], sides=24 if web else 60)
    repeat(side, [placement((x * 15.914, HALL, DECK)) for x in SIDES])
    light = []
    pier = Part("楼梯间 / 石扶壁", STONE)
    loft(pier, [[(x * width, y + depth, h) for x, y in ((-1., -.185), (1., -.185), (1., .106), (-1., .106))]
                for width, depth, h in ((.297, -.144, -.035), (.204, -.044, 6.463))])
    piers = []
    for s in SIDES:
        for n in range(-4, 5):
            t = s * pi / 2 + n * pi / 10
            x = s * 15.914 + sin(t) * 2.988
            y = HALL - cos(t) * 2.988
            if n % 2 == 0:
                piers.append(placement((x, y, DECK), t))
            else:
                light.append(opening(x, y, DECK + 3.929, .638, 4.546, t))
    pier.instance(piers)
    windows("半圆梯窗", web, light, nx=2, nz=8, red=True, tall=True)
    corridor = Assembly("连廊")
    column = corridor.part("水泥柱", STONE)
    lintel = corridor.part("过梁", WASH)
    for j in SIDES:
        slope(corridor, "连廊", web, 0, j * 1.746, pi if j == 1 else 0, 3.567,
              1.79, 8.424, 8.354, .706, .091)
        slab(lintel, 0, j * 1.077, 8.243, .294, 3.014, 3.764)
        for x in (-3.362, 0, 3.362):
            column.cylinder(x, j * 1.077, -.043, 3.392, .161, 8 if web else 16)
            if not web:
                column.cylinder(x, j * 1.077, -.013, .157, .223, 12)
                for s in SIDES:
                    lintel.beam((x, j * 1.077, 2.742), (x + s * .512, j * 1.077, 3.129), .137)
    slab(lintel, 0, 0, 8.435, .231, 4.095, 4.389)
    repeat(corridor, [placement((s * 22.85, HALL - .144, DECK)) for s in SIDES])


def hall(site, web):
    ashlar = site.part("希腊十字平面 · 主厅", STONE)
    sill = site.part("墙裙", TRIM)
    crown = site.part("十字翼 · 檐带", "wtStone")
    # Four rectangular arms with the four returns mitred at 45 degrees.
    outline = []
    for a in QUARTERS:
        for x, y in ((-5.968, -10.416), (-5.968, -15.914), (5.968, -15.914), (5.968, -10.416)):
            outline.append((x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)))
    def course(part, scale, z0, z1):
        part.prism([(x * scale, HALL + y * scale) for x, y in outline], z0, z1)
    course(ashlar, 1., .019, PARAPET - .102)
    course(sill, 1.009, DECK - .091, DECK + 1.607)
    course(crown, 1.013, DECK + 1.573, DECK + 1.723)
    course(crown, 1.012, PARAPET - .327, PARAPET + .028)
    course(sill, 1.004, PARAPET + .015, PARAPET + .086)
    if not web:
        for h in (.418, 7.995, 8.465):
            course(ashlar, 1.015, DECK + h, DECK + h + .088)
        terrace = site.part("科学会堂 · 屋面收边", TRIM)
        for i, (x, y) in enumerate(outline):
            u, v = outline[(i + 1) % len(outline)]
            p = Vector((x * .977, y * .977 + HALL, PARAPET + .117))
            q = Vector((u * .977, v * .977 + HALL, PARAPET + .117))
            delta = .017 * (q - p).normalized()
            terrace.beam(p + delta, q - delta, .172, .154)
        flute = Part("科学会堂 / 檐顶齿饰", TRIM)
        flute.box((0, 0, 0), (.094, .292, .179))
        flute.instance([placement(((j - 33) * .176, HALL - 16.001, PARAPET + .094)) for j in range(67)])
    tall, lights = [], []
    for i, angle in enumerate(QUARTERS):
        for s in SIDES:
            x, y = s * 12.422, -5.976
            at = (x * cos(angle) - y * sin(angle), HALL + x * sin(angle) + y * cos(angle))
            tall.append(opening(*at, DECK + 3.441, 1.433, 3.46, angle))
            lights.append(opening(*at, DECK + 6.181, 1.433, 1.152, angle))
        if i in (1, 3):
            for s in SIDES:
                relief_crest(crown, i, (HALL if i == 1 else -HALL) + s * 4.809,
                              -15.592, PARAPET - .051, 1.049)
    windows("十字翼 · 高窗", web, tall, red=True, tall=True)
    windows("十字翼 · 横披", web, lights, nx=3, nz=2, red=True)
    portal(site, web)
    gallery(web)
    stair_turrets(site, web)
    dome(site, web)


def wings(site, web):
    # Upper teaching rooms have much smaller footprints than the lecture
    # rooms underneath. Their surrounding promenades are open to the sky.
    width, depth, cy = 33.35, 10.812, -10.881
    unit = Assembly("前排配楼")
    walls = unit.part("讲堂", WASH)
    cap = unit.part("挑檐 · 压石", TRIM)
    trim = unit.part("石窗框", STONE)
    slab(walls, 0, 0, width, depth, DECK - .046, 16.714)
    for z0, z1, pad in ((6.374, 6.68, .282), (13.218, 13.448, .291),
                       (13.983, 14.199, .229), (15.708, 16.669, .286)):
        slab(cap, 0, 0, width + pad, depth + pad, z0, z1)
    top, windows_high, windows_end = [], [], []
    for s in SIDES:
        x = 43.297 * s
        for facing in SIDES:
            y, angle = cy + facing * depth / 2, 0 if facing == -1 else pi
            for j in range(-5, 6):
                windows_high.append(opening(x + j * 2.826, y, 9.927, 1.422, 5.225, angle))
                top.append(opening(x + j * 2.826, y, 14.986, 2.515, 1.101, angle))
        for end in SIDES:
            psi = end * pi / 2
            for j in range(-1, 2):
                top.append(opening(x + end * width / 2, cy + j * 2.806, 14.986, 2.438, 1.101, psi))
            for sign in SIDES:
                windows_end.append(opening(x + end * width / 2, cy + sign * 3.765, 9.966, .721, 4.996, psi))
            if end != s:
                site.part("连廊 · 门", "qcScreen").box((x + end * width / 2, cy + .735, 7.782),
                                                    (.18, 2.114, 2.818))
    for s in SIDES:
        for j in (-5.5, 5.5):
            slab(trim, j * 2.826, s * depth / 2, .757, .326, DECK + .067, 13.551)
        if not web:
            for j in range(-5, 6):
                x = j * 2.826
                for k in SIDES:
                    slab(trim, x + k * .913, s * depth / 2, .234, .281, 6.608, 13.374)
                slab(cap, x, s * (depth / 2 + .078), 1.855, .267, 12.851, 13.038)
    for j in SIDES:
        slab(walls, j * 16.266, 0, .864, depth + .401, DECK - .025, 13.662)
        for s in SIDES:
            relief_crest(cap, 1 if j == 1 else 3, s * 4.652, -16.592, 13.644, 1.074)
    hip(unit, "庑殿顶", web, 0, 0, 36.609, 14.138, 16.295, 3.275)
    repeat(unit, [placement((s * 43.297, cy, 0)) for s in SIDES])
    windows("附楼 · 高窗", web, windows_high, nz=6, tall=True)
    windows("附楼 · 通长亮子", web, top, nx=5, nz=2, red=True)
    windows("附楼 · 端窗", web, windows_end, nx=2, nz=5, tall=True)


def laboratories(site, web):
    """The later north pair: continuous glazed eyebrow, triplet windows,
    two lower rows and a high screen of pointed, paired reliefs."""
    unit = Assembly("后排实验楼")
    walls = unit.part("实验室", WASH)
    trim = unit.part("腰线", STONE)
    lip = unit.part("檐帽", TRIM)
    sx, sy, cx, cy = 39.586, 20.126, 43.545, 13.954
    slab(walls, 0, 0, sx, sy, .025, 14.798)
    for width, z, h in ((.123, .247, .394), (.237, 4.769, .177), (.329, 9.482, .159),
                        (.281, 12.978, .219), (.514, 14.659, .255)):
        slab(lip, 0, 0, sx + width, sy + width, z - h / 2, z + h / 2)
    hip(unit, "琉璃眉檐", web, 0, 0, sx + 2.514, sy + 2.514, 9.859, .729, half=True)
    # Low light-well roofs at the two inner ends.
    for s in SIDES:
        for k in SIDES:
            slab(trim, (sx / 2 - .301) * s, (sy / 2 - .315) * k, .841, .862, .029, 12.912)
        if not web:
            for row in range(5):
                slab(lip, s * (sx / 2 - 2.463), 0, 4.937, sy + .358,
                     5.068 + row * .389, 5.162 + row * .389)
    if not web:
        # A low guard rail, concrete drip apron and rainwater stacks caught
        # against the sky in the photograph of the north laboratory.
        cap = unit.part("屋面 · 压顶", "wtStone")
        rain = unit.part("铸铁水落管", "bridgeSteel")
        slab(cap, 0, 0, sx - .491, sy - .491, 14.762, 14.837)
        for s in SIDES:
            for sign in SIDES:
                x0, x1 = 10.431 * sign, 9.43 * sign
                y = s * (sy / 2 + .118)
                rain.cylinder(x0, y, .031, 9.618, .114, 8)
                rain.beam((x0, y, 9.565), (x1, y, 10.261), .221)
                rain.cylinder(x1, y, 10.204, 13.021, .114, 8)
                for z in (1.293, 5.106, 9.095, 11.932):
                    rain.cylinder(x0 if z < 10 else x1, y, z, z + .097, .154, 8)
        for a in QUARTERS:
            along = Vector((cos(a), sin(a), 0))
            normal = Vector((sin(a), -cos(a), 0))
            w, d = (sx, sy) if abs(along.x) > .5 else (sy, sx)
            start = normal * (d / 2 - .253) - along * (w / 2 - .253) + 14.791 * Z
            run = along * (w - .506)
            cap.beam(start + .479 * Z, start + run + .479 * Z, .043)
            n = ceil(w / 2.707)
            for i in range(n):
                p = start + run * (i / n) - .048 * Z
                cap.beam(p, p + .543 * Z, .059)
    repeat(unit, [placement((s * cx, cy, 0)) for s in SIDES])
    tall, lights, repeats, doors = [], [], [], []
    for side in SIDES:
        x0 = side * cx
        for i, angle in enumerate(QUARTERS):
            along = Vector((cos(angle), sin(angle), 0))
            out = Vector((sin(angle), -cos(angle), 0))
            width, depth, bays = (sx, sy, 8) if i % 2 == 0 else (sy, sx, 4)
            origin = Vector((x0, cy, 0)) + out * (depth / 2)
            for j in range(bays * 3):
                step = (j - (bays * 3 - 1) / 2) * (width - 1.869) / (bays * 3)
                repeats.append(placement(origin + step * along + 13.15 * Z, angle))
                at = origin + (step - .171 * (j % 3 - 1)) * along
                tall.append(opening(at.x, at.y, 11.726, 1.159, 1.989, angle))
            for j in range(bays * 2 - 1):
                f = (j - bays + 1) * (width - 4.789) / (bays * 2 - 1)
                at = origin + f * along
                lights.append(opening(at.x, at.y, 8.274, 1.238, 1.514, angle))
                if (not i % 2 and j == bays - 1) or (i % 2 and j == 3):
                    doors.append(placement(at, angle))
                else:
                    lights.append(opening(at.x, at.y, 2.56, 1.268, 1.817, angle))
    windows("实验楼 · 三联窗", web, tall, nx=2, nz=3, tall=True)
    windows("实验楼 · 低窗", web, lights, nx=3, nz=3)
    door = Assembly("实验楼 · 门厅")
    slab(door.part("大门", "ink"), 0, -.051, 1.814, .161, .01, 3.681)
    slab(door.part("雨篷", STONE), 0, -.421, 2.518, 1.149, 3.466, 3.711)
    repeat(door, doors)
    if not web:
        finial = Assembly("实验楼 · 上檐")
        stone = finial.part("双叶纹", STONE)
        rib = finial.part("阳线", TRIM)
        path = ((0., 1.401), (.099, 1.37), (.123, 1.147), (.43, .928),
                (.583, .761), (.7, .479), (.742, .216), (.729, .067),
                (.532, .243), (.302, .238), (.103, .14), (0., .039))
        upright(stone, 0, list(path) + [(-x, z) for x, z in path[-2:0:-1]], -.117, .016)
        slab(rib, 0, -.068, .192, .214, .184, 1.506)
        repeat(finial, repeats)


def rear(site, web):
    ashlar = site.part("会堂北端 · 后楼", STONE)
    trim = site.part("北廊 · 线脚", TRIM)
    slab(ashlar, 0, 9.879, 18.86, 7.846, .034, 16.046)
    slab(ashlar, 0, 5.934, 11.822, .163, .036, PARAPET + .04)
    slab(trim, 0, 9.879, 19.047, 7.945, 10.075, 10.293)
    hip(site, "会堂后檐", web, 0, 9.879, 20.676, 9.658, 15.648, 1.917)
    casements = []
    for s in SIDES:
        for h in (6.919, 11.599):
            slab(trim, s * 9.838, 9.842, 1.121, 2.16, h - .245, h)
            rail(site, web, [(s * 9.296, 8.875, h), (s * 10.307, 8.875, h),
                             (s * 10.307, 10.796, h), (s * 9.296, 10.796, h)], small=True)
            casements.append(opening(s * 9.435, 9.839, h + 1.457, 1.242, 2.927, s * pi / 2))
        for h in (8.826, 13.516):
            for j in range(1, 4):
                casements.append(opening(s * j * 2.446, 13.796, h, 1.555, 2.329, pi))
        for j in range(-1, 2):
            casements.append(opening(s * 5.969, 3.191 + j * 1.54, 10.566, 1.107, 3.641, s * pi / 2))
    windows("后楼 · 外廊", web, casements, nx=2, nz=4)
    slab(site.part("后楼 · 木门", "qcWood"), 0, 13.84, 2.418, .164, DECK - .061, DECK + 4.287)
    slab(ashlar, 0, 14.48, 3.093, 1.581, 10.644, 10.835)
    for s in SIDES:
        # Inner corner landings stand on the low terraces beside the back hall.
        for x, y, w, d in ((13.39, 2.198, 7.031, 3.504), (18.839, 3.65, 4.06, 6.473),
                           (22.21, 7.159, 3.528, 13.502)):
            slab(ashlar, s * x, y, w, d, .024, DECK - .008)
        slab(ashlar, s * 7.856, 2.198, 4.267, 3.518, .027, DECK - .007)
    slab(trim, 0, 17.866, 27.733, 8.305, .016, DECK - .024)
    for s in SIDES:
        rail(site, web, [(13.658 * s, 13.817, DECK - .024), (13.658 * s, 21.857, DECK - .024),
                         (2.136 * s, 21.857, DECK - .024)], small=True)
    count = 33
    stairs = site.part("后楼 · 北阶", "granite")
    for s in SIDES:
        rail(site, web, [(2.136 * s, 21.857, DECK - .024), (2.136 * s, 29.535, .211)],
             small=True, continuation=True)
    for i in range(count):
        y = 21.981 + (i + .45) * .231
        h = .04 + (DECK - .06) * (1 - i / count)
        slab(stairs, 0, y, 4.315, .247, .022, h)


def rail(site, web, route, *, small=False, continuation=False):
    """Recessed square piers and the short T-shaped stone balusters."""
    frame = site.part("石栏 · 望柱", TRIM)
    top = site.part("石栏 · 扶手", STONE)
    fret = site.part("石栏 · 透空栏板", WASH)
    start = .694 if small else .977
    for j, (a, b) in enumerate(zip(route, route[1:])):
        a, b = Vector(a), Vector(b)
        span = b - a
        n = max(1, round(span.xy.length / (1.984 if small else 2.27)))
        direction = span.xy.to_3d().normalized()
        turn = atan2(direction.y, direction.x)
        for i in range(1 if continuation and j == 0 else 0, n + (j == len(route) - 2)):
            p = a.lerp(b, i / n)
            frame.box(p + Z * (start * .477), (.251, .254, start * 1.35), turn)
            if not web:
                top.box(p + start * 1.106 * Z, (.291, .308, .287), turn)
                frame.box(p + start * 1.252 * Z, (.231, .239, .073), turn)
                fret.box(p + start * 1.104 * Z, (.195, .336, .184), turn)
        top.beam(a + .902 * start * Z, b + .902 * start * Z, .182, .135)
        frame.beam(a + .169 * Z, b + .169 * Z, .215, .384)
        if web:
            continue
        count = n * (2 if small else 3)
        for i in range(count):
            p = a.lerp(b, (i + .5) / count)
            h = .902 * start
            fret.box(p + .5 * h * Z, (.138, .189, h - .079), turn)
            q = p + (h - .127) * Z
            fret.box(q, (.351, .174, .161), turn)


def approach(site, web):
    outline = [(-65.03, -21.519), (-21.435, -21.519), (-21.435, -35.297), (-4.534, -35.297),
               (-4.534, -42.08), (4.534, -42.08), (4.534, -35.297), (21.435, -35.297),
               (21.435, -21.519), (65.03, -21.519), (65.03, 25.251), (14.263, 25.251),
               (14.263, 26.253), (2.913, 26.253), (2.913, 29.976), (-2.913, 29.976),
               (-2.913, 26.253), (-14.263, 26.253), (-14.263, 25.251), (-65.03, 25.251)]
    ground = Part("理学院 / 山麓 · 地台", TRIM)
    ground.prism(outline, -6, .04)
    ground.finish()["terrain_skirt"] = True
    stone = site.part("南阶 · 汉白石", STONE)
    court = site.part("南阶 · 铺地", TRIM)
    trim = site.part("南阶 · 抱鼓石", WASH)
    wall = site.part("讲堂台基", STONE)
    # Lower foot of the hill, short walk, then a second flight with a centre ramp.
    for i in range(7):
        slab(stone, 0, -41.507 + i * .304, 7.728, .323, .02, .04 + (i + 1) * .159)
    slab(court, 0, -38.64, 7.782, 1.827, .02, 1.153)
    for i in range(9):
        slab(stone, 0, -37.616 + i * .331, 7.762, .354, .015, 1.153 + (i + 1) * .171)
    for x, width in ((-3.837, .453), (0, 1.779), (3.837, .453)):
        upright(trim, 1, [(-37.768, .033), (-34.761, .033), (-34.761, WALK + .04),
                          (-37.768, 1.212)], -x - width / 2, -x + width / 2)
    slab(court, 0, -31.226, 42.499, 7.59, .024, WALK)
    slab(court, 0, -24.215, 35.056, 6.711, .019, WALK - .006)
    for s in SIDES:
        rail(site, web, [(4.007 * s, -37.739, 1.228), (4.007 * s, -34.915, WALK)])
    # Upper terrace and stair landings. The long wings stand on this common lower level.
    boundary = [(-63.243, -20.958), (-17.208, -20.958), (-17.208, -27.556),
                (-10.765, -27.556), (-10.765, -31.438), (10.765, -31.438),
                (10.765, -27.556), (17.208, -27.556), (17.208, -20.958),
                (63.243, -20.958), (63.243, -1.536), (-63.243, -1.536)]
    wall.prism(boundary, .008, DECK - .179)
    court.prism([(x * 1.0012, y * 1.0015 - .019) for x, y in boundary], DECK - .229, DECK)
    rail(site, web, [(-10.677, -31.29, DECK), (10.677, -31.29, DECK)])
    basement = []
    for s in SIDES:
        rail(site, web, [(10.824 * s, -27.401, DECK), (17.096 * s, -27.401, DECK),
                         (17.096 * s, -20.822, DECK), (63.087 * s, -20.822, DECK),
                         (63.087 * s, -1.674, DECK), (2.307 * s, -1.674, DECK)])
        width = 6.449
        count = 23
        for i in range(count):
            x = s * (10.76 + (i + .49) * width / count)
            slab(stone, x, -29.495, width / count + .012, 3.761, WALK - .036,
                 DECK - i * (DECK - WALK) / count)
        rail(site, web, [(10.677 * s, -31.29, DECK), (17.211 * s, -31.29, WALK + .132)], continuation=True)
        slab(site.part("下层 · 侧门", "qcScreen"), 9.74 * s, -31.477, 1.315, .11, WALK - .032, WALK + 2.719)
        for x in (7.439, 8.352):
            basement.append(opening(s * x, -31.448, WALK + 2., .556, 1.476))
        for j in range(-6, 7):
            x = s * (41.618 + j * 3.087)
            basement.append(opening(x, -20.966, 3.616, 1.512, 2.469))
            basement.append(opening(x, -1.535, 3.616, 1.512, 2.469, pi))
        for j in range(-2, 3):
            basement.append(opening(63.242 * s, -11.247 + 3.116 * j, 3.616, 1.532, 2.469, s * pi / 2))
    windows("下层讲堂", web, basement, nx=3, nz=3, red=True)
    if web:
        return
    courses = site.part("南阶 · 横砌石", "wtStone")
    for i in range(7):
        z = WALK + .489 * i
        courses.box((0, -31.443, z), (21.503, .036, .016))
        for j in range(-6, 7):
            x = j * 1.011 + .463 * (i % 2)
            courses.box((x, -31.445, z + .236), (.017, .023, .47))


def build(web=False):
    site = Assembly("武汉大学老理学院")
    approach(site, web)
    hall(site, web)
    rear(site, web)
    wings(site, web)
    laboratories(site, web)
    return site.finish()
