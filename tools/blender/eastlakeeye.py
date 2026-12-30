"""磨山 · 东湖之眼。下悬座舱与两侧倾斜的倒 Y 形支座。

Fit the Tripo rim and paired struts in an XZ section. Separate the
hangers from the outer chords, retaining the 28 equally spaced pivots
but leaving every gondola plumb. The unrelated lamp post is omitted.
The ticket hall is visible below the legs in the lake-side photograph.
"""

from math import cos, pi, sin, sqrt, tau

from mathutils import Matrix, Vector

from courtyard import foundation, repeat
from gardens import Assembly, flight, loft, rails, slab
from mesh import Part, placement
from tower import raised_inscription, upright


REFERENCE = (55.23, -90.0, (0, 0.651, 0.382))
DIRECTION = (0.366, -1, 0.251)
BACKDROP = (0.153, 0.214, 0.259, 1)
SUN = (0.681, 0.968, -1)
EXPOSURE = -0.249
DETAILS = (
    ("cabin", "樱粉座舱 · 吊轴和弧面舷窗", (24.45, 0, 28.611), (0.574, -1, 0.235), 8.693),
    ("hall", "登乘厅 · 倒 Y 形支臂", (0, -4.04, 8.478), (-0.266, -1, 0.427), 34.586),
)

COUNT = 28
RADIUS = 49.9 / 2
HEIGHT = 55 - RADIUS - 0.119
ARC = tau / COUNT
HALF = 1.322
BASE = 3.718
DECK = 2.033
WHITE = "tvWhite"
PINK = "sakuraPink"
SIGNS = (-1, 1)


def rod(part, start, end, width, sides):
    """Round cables and pins in the detailed model. A square section suffices on the map."""
    if sides == 4:
        part.beam(start, end, width)
        return
    a, b = Vector(start), Vector(end)
    axis = (b - a).normalized()
    left = axis.orthogonal().normalized()
    up = axis.cross(left)
    ring = [(left * cos(tau * i / sides) + up * sin(tau * i / sides)) * width / 2
            for i in range(sides)]
    loft(part, [[centre + p for p in ring] for centre in (a, b)])


def pivot(angle, radius=RADIUS, y=0):
    return Vector((radius * sin(angle), y, radius * cos(angle)))


def wheel(web):
    """One braced sector in a vertical plane, placed about the live axle."""
    piece = Assembly("东湖之眼")
    edge = piece.part("轮缘 · 弦杆", WHITE)
    brace = piece.part("轮缘 · 斜撑", "paleGranite")
    steel = piece.part("轮缘 · 跑合轨", "tvSteel")
    stay = piece.part("轮辐 · 拉索", WHITE)
    axle = piece.part("吊装 · 圆轴", "tvSteel")
    cap = piece.part("吊装 · 端盖", PINK)
    sides = 4 if web else 8
    for sign in SIGNS:
        y = sign * HALF
        a = pivot(0, y=y)
        b = pivot(ARC, y=y)
        rod(edge, a, b, 0.137 if web else 0.103, sides)
        rod(edge, pivot(0, 1.876, y), a, 0.153 if web else 0.131, sides)
        rod(brace, a, pivot(ARC, 21.53, y), 0.044 if web else 0.027, sides)
        if not web:
            rod(brace, b, pivot(0, 21.53, y), 0.031, sides)
            rod(edge, pivot(0, 21.53, y), pivot(ARC, 21.53, -y), 0.064, 8)
        # Large twin running rails. Their curvature continues through each junction.
        for radius in (20.976, 21.559):
            count = 2 if web else 6
            for j in range(count):
                p = pivot(j * ARC / count, radius, y)
                q = pivot((j + 1) * ARC / count, radius, y)
                rod(steel if radius > 21 else edge, p, q, 0.148 if web else 0.124, sides)
                if not web and radius > 21:
                    h = pivot(j * ARC / count, 20.976, y)
                    rod(edge, h, p, 0.049, 6)
                    rod(brace, h, q, 0.031, 6)
        # The inner rings carry slender radial light strips, left unlit for daytime.
        for r in (2.816, 6.842, 10.994, 15.275):
            rod(stay, pivot(0, r, y), pivot(ARC, r, y), 0.102 if web else 0.079, sides)
        rod(stay, pivot(0, 1.717, sign * 1.712), pivot(ARC, 20.976, y), 0.075, sides)
        if not web:
            rod(stay, pivot(ARC, 1.718, sign * 1.701), pivot(0, 20.976, y), 0.052, 7)
            for i in range(1, 9):
                t = i * ARC / 9
                rod(stay, pivot(t, 1.98, y), pivot(t, 20.957, y), 0.016, 5)
        rod(cap, a - Vector((0, 0.133, 0)), a + Vector((0, 0.133, 0)), 0.239, 8 if web else 16)
    rod(axle, (0, -HALF, RADIUS), (0, HALF, RADIUS), 0.161, 6 if web else 16)
    if not web:
        for radius in (2.816, 6.842, 10.994, 15.275, 20.976, 21.569):
            rod(edge, pivot(0, radius, -HALF), pivot(0, radius, HALF), 0.069, 8)
    origin = Matrix.Translation((0, 0, HEIGHT))
    repeat(piece, [origin @ Matrix.Rotation(i * ARC, 4, "Y") for i in range(COUNT)])


def cabins(web):
    """Curved side windows, twin pink cheeks and the short roof-mounted swivel."""
    unit = Assembly("东湖之眼")
    rose = unit.part("座舱 · 樱粉围板", PINK)
    light = unit.part("座舱 · 腰线", WHITE)
    panes = unit.part("座舱 · 舷窗", "tvGlass")
    link = unit.part("座舱 · 吊架", "tvSteel")

    def ring(half, depth, z):
        if web:
            return [(half * x, depth * y, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        section = [(1, 0.809), (0.928, 0.968), (0.785, 1), (-0.785, 1), (-0.928, 0.968), (-1, 0.809)]
        return [(s * half * x, s * depth * y, z) for s in SIGNS for x, y in section]

    def profile(t):
        curve = sin(t * pi)
        return 0.846 - 0.018 * t + 0.173 * curve, 0.766 + 0.008 * t + 0.104 * curve, -2.211 + 1.607 * t

    n = 2 if web else 10
    shapes = [profile(i / n) for i in range(n + 1)]
    loft(rose, [ring(0.757, 0.731, -2.667), ring(0.883, 0.792, -2.267), ring(0.891, 0.792, -2.18)])
    loft(panes, [ring(*row) for row in shapes])
    loft(rose, [ring(0.877, 0.785, -0.641), ring(0.728, 0.741, -0.453), ring(0.551, 0.608, -0.33)])
    if not web:
        slab(link, 0, 0, 1.378, 1.233, -2.754, -2.642)
        for i in range(11):
            rose.box(((i - 5) * 0.111, 0, -2.761), (0.033, 1.177, 0.031))
        for shape, thick in ((shapes[0], 0.034), (shapes[-1], 0.051), ((0.819, 0.772, -2.49), 0.031)):
            a, b, h = shape
            loft(light, [ring(a + 0.049, b + 0.033, h + dz) for dz in (-thick, thick)])
        for s in SIGNS:
            for k in SIGNS:
                for (a, b, z0), (c, d, z1) in zip(shapes, shapes[1:]):
                    rose.beam((s * a * 0.927, k * b * 0.943, z0), (s * c * 0.927, k * d * 0.943, z1),
                              0.113)
                    light.beam((s * a * 0.075, k * b, z0), (s * c * 0.075, k * d, z1), 0.038)
            for (a, b, z0), (c, d, z1) in zip(shapes, shapes[1:]):
                light.beam((s * a, 0, z0), (s * c, 0, z1), 0.043)
            for height in (0.395, 0.463):
                a, b, z = profile(height)
                light.beam((-a * 0.836, s * (b + 0.012), z), (a * 0.836, s * (b + 0.012), z), 0.032)
                light.beam((s * (a + 0.014), -b * 0.84, z), (s * (a + 0.014), b * 0.84, z), 0.032)
            light.beam((-0.118, s * 0.88, -1.724), (0.118, s * 0.88, -1.724), 0.037)
            for i in range(5):
                a = i * tau / 5
                p = (0.077 * cos(a), s * 0.756, -2.353 + 0.077 * sin(a))
                rod(light, p, Vector(p) + Vector((0, s * 0.056, 0)), 0.088, 6)
            dark = unit.part("座舱 · 通风槽", "qcScreen")
            for j in range(6):
                dark.box(((j - 2.5) * 0.134, s * 0.67, -0.42), (0.076, 0.073, 0.037))
            rod(link, (0, s * 0.434, 0), (0, s * 0.531, -0.39), 0.116, 10)
    else:
        for s in SIGNS:
            for k in SIGNS:
                rose.beam((s * 0.853, k * 0.78, -2.191), (s * 0.839, k * 0.78, -0.579), 0.087)
        link.box((0, 0, -0.184), (0.176, 0.798, 0.378))
    centres = [pivot(i * ARC) + Vector((0, 0, HEIGHT)) for i in range(COUNT)]
    repeat(unit, [placement(p) for p in centres])


def supports(site, web):
    """Incline the two Y frames toward the axle and round the inside of each fork."""
    unit = Assembly("东湖之眼")
    body = unit.part("支臂 · 倒 Y", WHITE)
    shoe = unit.part("支臂 · 钢靴", "bridgeSteel")
    corners = [(10.243, BASE + 0.061), (1.515, 14.109), (1.109, 14.903),
               (0.928, 15.742), (0.789, 18.025), (0.632, HEIGHT - 0.319)]
    sides = 4 if web else 14
    arch = [(-1.779 * cos(i * pi / sides), 11.675 + 0.893 * sin(i * pi / sides))
            for i in range(sides + 1)]
    shape = corners + [(-x, z) for x, z in reversed(corners)]
    shape.extend([(-7.884, BASE + 0.061), *arch, (7.884, BASE + 0.061)])
    upright(body, 0, shape, -0.814, 0.814)
    for index, (x, y, z) in enumerate(body.vertices):
        t = (z - BASE) / (HEIGHT - BASE)
        body.vertices[index] = (x, y * (1 - 0.216 * t) - 6.238 + 2.914 * t, z)
    for s in SIGNS:
        slab(shoe, s * 9.092, -6.231, 2.699, 1.936, BASE - 0.147, BASE + 0.134)
        if not web:
            for dx in (-1.129, -0.531, 0.531, 1.129):
                for dy in (-0.856, 0.856):
                    shoe.cylinder(s * 9.092 + dx, -6.231 + dy, BASE, BASE + 0.233, 0.066, 8)
    repeat(unit, [placement((0, 0, 0), i * pi) for i in range(2)])

    axle = site.part("轮轴 · 中轴", "tvSteel")
    paint = site.part("轮轴 · 轴承", WHITE)
    rod(axle, (0, -4.27, HEIGHT), (0, 4.27, HEIGHT), 1.471, 16 if web else 36)
    for s in SIGNS:
        rod(paint, (0, s * 2.405, HEIGHT), (0, s * 4.217, HEIGHT), 1.982, 14 if web else 32)
        rod(axle, (0, s * 1.152, HEIGHT), (0, s * 1.561, HEIGHT), 4.128, 20 if web else 48)
        rod(paint, (0, s * 1.437, HEIGHT), (0, s * 1.73, HEIGHT), 3.879, 20 if web else 48)
        if not web:
            for i in range(COUNT):
                a = i * ARC
                p = pivot(a, 1.754, s * 1.729) + Vector((0, 0, HEIGHT))
                rod(axle, p, p + Vector((0, s * 0.104, 0)), 0.166, 8)
    # The name reads across two rows on the lake side. Traditional plaques in
    # this project read in the opposite direction to this modern sign.
    letters = site.part("轮轴 · 东湖之眼", "qcRed")
    rod(paint, (0, -4.493, HEIGHT), (0, -4.167, HEIGHT), 5.642, 28 if web else 64)
    for s, line in ((1, "东湖"), (-1, "之眼")):
        raised_inscription(letters, line[::-1], 0, -4.536, HEIGHT + s * 0.868,
                           1.747, 0.001634, 0.048, face_only=web)
    slab(axle, 0, 3.855, 4.416, 1.927, HEIGHT - 1.383, HEIGHT - 1.254)
    if not web:
        z = HEIGHT - 1.254
        rails(paint, [(-2.135, 3.004, z), (-2.135, 4.787, z),
                      (2.135, 4.787, z), (2.135, 3.004, z)], height=1.115, pitch=0.903, width=0.055)
        for s in SIGNS:
            axle.beam((s * 2.161, 4.418, z), (s * 0.271, 4.104, z - 1.579), 0.131)


def arch_panel(part, x, y, level, w, spring, rise, thick, sides, trim=0):
    def cap(dx, h):
        return [(x - dx * cos(pi * i / sides), spring + h * sin(pi * i / sides))
                for i in range(sides + 1)]

    shape = [(x - w / 2, level), *cap(w / 2, rise), (x + w / 2, level)]
    if trim:
        inside = w / 2 - trim
        shape.extend([(x + inside, level), *reversed(cap(inside, rise - trim)), (x - inside, level)])
    upright(part, 0, shape, y - thick / 2, y + thick / 2)


def drive(site, web):
    """Bridge below the rail, with outboard ladders clear of the moving cabins."""
    frame = site.part("传动 · 检修桥", WHITE)
    motor = site.part("传动 · 齿座", "bridgeSteel")
    rubber = site.part("传动 · 靠轮", "tvGlass")
    h = 7.018
    for s in SIGNS:
        slab(frame, 0, s * 2.918, 12.328, 0.999, h - 0.18, h)
        rails(frame, [(-6.132, s * 3.341, h), (6.132, s * 3.341, h)],
              width=0.073 if web else 0.047, pitch=2.957 if web else 1.434, height=0.867)
        slab(frame, s * 5.697, 0, 0.776, 11.91, h - 0.228, h + 0.012)
        for sign in SIGNS:
            frame.beam((s * 5.728, sign * 1.741, h - 0.094), (s * 7.826, sign * 6.109, BASE + 0.759),
                       0.164)
            x, y = s * 5.114, sign * HALF
            z = HEIGHT - (21.921**2 - x**2)**0.5
            slab(motor, x + 0.268 * s, y + 0.406 * sign, 0.774, 0.526, h, z + 0.159)
            rod(rubber, (x, y - 0.166, z), (x, y + 0.166, z), 0.704, 8 if web else 16)
            if not web:
                rod(motor, (x, y - 0.298, z), (x, y + 0.298, z), 0.324, 12)
                slab(frame, x + 0.126 * s, y, 1.265, 1.046, h - 0.121, h + 0.023)
                frame.beam((x, y + sign * 0.615, z), (x - s * 0.951, y + sign * 0.615, h), 0.145)
                slab(frame, s * 5.681, sign * 3.709, 0.071, 0.073, h, h + 0.914)
        if not web:
            for dx in (-0.328, 0.328):
                slab(frame, s * 5.701 + dx, 3.697, 0.061, 0.063, DECK, h + 1.005)
            for i in range(1, 16):
                frame.box((s * 5.701, 3.697, DECK + i * 0.312), (0.682, 0.061, 0.063))


def posters(web):
    """Small cherry blossoms on the two blue display panels beside the entrance."""
    if web:
        return
    board = Assembly("东湖之眼")
    paint = board.part("门厅 · 花瓣", PINK)
    ink = board.part("门厅 · 枝叶", "steel")
    dot = board.part("门厅 · 花蕊", WHITE)
    line = [(-1.185, 0.576), (-0.63, 0.882), (-0.323, 1.543), (0.327, 1.958),
            (0.516, 2.326), (1.199, 2.651)]
    for a, b in zip(line, line[1:]):
        ink.beam((a[0], -7.627, a[1]), (b[0], -7.627, b[1]), 0.039)
    for x, z, radius in ((-0.143, 1.668, 0.533), (0.541, 2.431, 0.286), (-0.836, 0.79, 0.331)):
        for i in range(5):
            points = []
            angle = i * tau / 5
            for u, v in ((0, 0), (0.349, 0.692), (0.257, 0.952), (0.02, 0.781),
                         (-0.154, 1.0), (-0.36, 0.731)):
                points.append((x + radius * (u * cos(angle) + v * sin(angle)),
                               z + radius * (v * cos(angle) - u * sin(angle))))
            upright(paint, 0, points, -7.673, -7.634)
        rod(dot, (x, -7.689, z), (x, -7.666, z), radius * 0.284, 8)
    repeat(board, [placement((s * 11.399, 0, 0)) for s in SIGNS])


def station(site, web):
    stone = site.part("门厅 · 台基", "paleGranite")
    gate = site.part("门厅 · 樱粉墙", PINK)
    dark = site.part("门厅 · 内廊", "tvScreen")
    trim = site.part("门厅 · 窗套", WHITE)
    blue = site.part("门厅 · 玻璃", "riverAzure")
    lattice = site.part("门厅 · 细栅", "tvSteel")
    turf = site.part("门厅 · 绿台", "pineNeedles")
    n = 8 if web else 20
    foundation("东湖之眼", 28.242, 16.921, y=-0.173)
    slab(stone, 0, 0, 26.898, 14.823, 0.019, 0.159)
    slab(gate, 0, 5.628, 26.827, 3.576, 0.133, BASE - 0.189)
    slab(stone, 0, 5.691, 26.973, 3.648, BASE - 0.207, BASE - 0.061)
    # The main arch opens on a recessed stair, leaving room for the two flanking booths.
    for s in SIGNS:
        slab(gate, s * 7.847, -6.072, 11.127, 2.956, 0.121, BASE - 0.114)
    soffit = [(-2.31 * cos(pi * i / n), 1.425 + 1.522 * sin(pi * i / n)) for i in range(n + 1)]
    upright(gate, 0, [*soffit, (2.31, BASE - 0.114), (-2.31, BASE - 0.114)], -7.548, -7.01)
    flight(stone, 0, -6.546, 4.543, 4.076, 0.159, DECK, 13)
    for s in SIGNS:
        rails(trim, [(s * 1.952, -6.683, 0.205), (s * 1.952, -2.527, DECK)],
              pitch=1.181, height=0.883, width=0.081)
        for i in range(1 if web else 3):
            x = s * (0.401 + i * 0.646)
            slab(lattice, x, -6.719, 0.126, 0.327, 0.148, 1.133)
            slab(blue, x, -6.771, 0.143, 0.233, 1.13, 1.213)
        for i in range(-1, 2):
            y = i * 2.337
            slab(lattice, s * 13.501, y, 0.074, 1.693, 0.794, 2.668)
            slab(gate, s * 13.548, y, 0.081, 1.82, 0.712, 0.934)
            slab(trim, s * 13.552, y, 0.095, 1.816, 2.639, 2.752)
            if not web:
                for u in (-0.781, 0, 0.781):
                    slab(trim, s * 13.563, y + u, 0.061, 0.049, 0.877, 2.707)
    slab(stone, 0, -6.117, 26.938, 3.014, BASE - 0.156, BASE - 0.054)
    for s in SIGNS:
        slab(turf, 0, s * 5.911, 26.667, 2.954, BASE - 0.063, BASE)
        slab(stone, s * 12.43, -0.138, 2.154, 9.286, 0.138, BASE - 0.055)
        slab(turf, s * 12.403, 0, 2.002, 8.868, BASE - 0.103, BASE)
        x = s * 7.135
        span, spring, rise, border = 3.664, 2.491, 0.741, 0.218
        arch_panel(dark, x, -7.561, 0.303, 3.429, spring, 0.56, 0.071, n)
        arch_panel(trim, x, -7.632, 0.291, span, spring, rise, 0.135, n, border)
        radius = span / 2 - border
        for j in range(-2 if web else -5, 3 if web else 6):
            u = j * (0.531 if web else 0.281)
            head = spring + (rise - border) * sqrt(1 - (u / radius) ** 2)
            slab(lattice, x + u, -7.641, 0.051, 0.046, 0.389, head + 0.028)
        slab(trim, x, -7.699, 3.713, 0.177, 0.2, 0.409)
        slab(blue, s * 11.399, -7.566, 2.403, 0.1, 0.441, 3.296)
        if not web:
            for sign in SIGNS:
                slab(trim, s * 11.399 + sign * 1.228, -7.612, 0.106, 0.121, 0.393, 3.37)
                slab(trim, s * 11.399, -7.648, 2.433, 0.118, 1.874 + sign * 1.477,
                     1.993 + sign * 1.477)
            slab(blue, s * 6.996, 7.437, 7.54, 0.092, 0.919, 2.839)
            for j in range(-4, 5):
                slab(trim, s * 6.996 + j * 0.932, 7.493, 0.073, 0.051, 0.886, 2.873)
    arch_panel(blue, 0, -7.819, 0.141, 5.047, 1.457, 1.637, 0.173, n, 0.268)
    arch_panel(trim, 0, -7.487, BASE - 0.167, 4.253, BASE - 0.052, 2.541, 0.509, n, 0.803)
    slab(trim, 0, -7.472, 4.336, 0.603, BASE - 0.271, BASE + 0.521)
    for s in SIGNS:
        slab(lattice, s * 4.422, -7.689, 0.142, 0.262, 0.124, BASE + 0.417)
    for z in (2.721, BASE + 0.356):
        slab(lattice, 0, -7.731, 8.805, 0.176, z - 0.042, z + 0.042)
    if not web:
        for i in range(-34, 35):
            x = i * 0.129
            z = 0.151
            if abs(x) < 2.418:
                z = 1.488 + 1.594 * (1 - (x / 2.418)**2)**0.5
            slab(lattice, x, -7.826, 0.03, 0.051, z, BASE + 0.376)
        for z in (1.334, 2.292):
            for s in SIGNS:
                slab(lattice, s * 3.455, -7.834, 1.963, 0.067, z - 0.023, z + 0.023)

    # Recess the boarding deck so the lowest cabin clears it and both support frames.
    for h in (0.29, 0.83):
        trim.box((0, 7.356, BASE + 0.797 * h), (0.192, 0.052, 0.052))
    slab(stone, 0, 0, 22.944, 5.062, 0.114, DECK)
    for s in SIGNS:
        slab(stone, s * 4.666, -3.616, 4.763, 2.362, 0.124, DECK - 0.008)
    slab(stone, 0, 3.243, 13.957, 1.641, 0.124, DECK - 0.008)
    for s in SIGNS:
        flight(stone, s * 8.804, -4.533, 2.637, 2.009, 0.171, DECK, 9)
        for end in SIGNS:
            rails(trim, [(s * 11.384, end * 2.493, DECK), (s * 7.164, end * 2.493, DECK)],
                  pitch=1.519, height=1.035, width=0.083 if web else 0.055)
        rails(trim, [(s * 13.323, -7.294, BASE), (s * 13.323, 7.356, BASE),
                     (s * 0.089, 7.356, BASE)], pitch=2.814 if web else 1.654,
              height=0.797, width=0.072 if web else 0.051)
        rails(trim, [(s * 13.29, -7.397, BASE), (s * 2.078, -7.397, BASE)],
              pitch=2.708 if web else 1.451, height=0.795, width=0.073 if web else 0.052)
        if not web:
            for j in range(76):
                x = s * (2.13 + j * 0.147)
                slab(trim, x, -7.384, 0.037, 0.043, BASE, BASE + 0.79)
            for end in SIGNS:
                for j in range(39):
                    u = j * 0.167
                    slab(trim, s * (u + 0.711), end * 2.493, 0.031, 0.041, DECK, DECK + 0.889)
                rails(trim, [(s * 7.11, end * 2.493, DECK), (s * 0.633, end * 2.493, DECK)],
                      pitch=1.481, height=0.922, width=0.065)


def build(web=False):
    site = Assembly("东湖之眼")
    station(site, web)
    posters(web)
    drive(site, web)
    supports(site, web)
    wheel(web)
    cabins(web)
    return site.finish()
