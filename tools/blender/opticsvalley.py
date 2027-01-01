"""鲁巷 · 光谷广场「星河」。按日景还原扭曲的钢带和通透网壳。

Align the principal crest of the Tripo scan with the shafts and roof lights
in the nadir view. Two oblique views separate the low southern arch from
the western summit, which the scan incorrectly repeats on the south side.
The profiles are photo estimates, not fabrication geometry.
"""

from bisect import bisect_right
from math import cos, pi, radians, sin

from mathutils import Vector

from courtyard import repeat
from gardens import Assembly, rails, slab
from mesh import Part, placement


REFERENCE = (104.56, -8.37, (1.379, 3.271, -0.135))
DIRECTION = (1, -0.416, 0.405)
SUN = (-0.831, 0.348, -1)
BACKDROP = (0.235, 0.282, 0.313, 1)
EXPOSURE = -0.162
DETAILS = (
    ("crest", "主峰 · 扭转的龙骨和网壳", (-37.127, -14.293, 25.471), (0.984, 0.772, 0.132), 57.316),
    ("plaza", "广场 · 地铁采光窗与落点", (28.873, -31.245, 6.862), (0.81, -0.863, 0.501), 61.826),
)

NAME = "光谷广场"
SILVER = "tvWhite"
WARM = "enamelWhite"
STEEL = "bridgeSteel"
TRUSS = "tvSteel"
CONCRETE = "granite"
DARK = "tvScreen"
PAVING = "paleGranite"
Z = Vector((0, 0, 1))
SIGNS = (-1, 1)
GRADE = 0.418
RETURNS = (49, 125, 161, 239, 301, 341)
SHAFTS = (57.14, 123.29, 237.17, 300.77)

# Angles counterclockwise from east. Radius, half-width, lower and upper
# envelopes in metres, then crossfall and the lateral offset of the high band.
SECTIONS = (
    (0,   44.8, 6.1, 5.3, 13.3,  0.73, -0.37),
    (21,  44.5, 6.3, 7.8, 16.7,  0.96, -0.73),
    (34,  44.4, 5.8, 5.5, 14.7,  0.11, -0.31),
    (49,  44.7, 5.2, 1.4,  7.1, -0.93,  0.31),
    (62,  44.1, 5.0, 4.1, 10.8, -0.76,  0.69),
    (80,  43.3, 5.1, 8.7, 18.3, -0.51,  0.68),
    (97,  42.9, 5.1, 9.1, 21.1,  0.94, -0.65),
    (107, 43.4, 5.4, 7.9, 18.4,  0.71, -0.54),
    (125, 43.8, 5.1, 1.4,  6.5, -0.36,  0.35),
    (143, 43.5, 5.7, 3.8, 10.2, -0.89,  0.53),
    (161, 44.2, 5.7, 1.4,  7.2,  0.48,  0.01),
    (172, 44.8, 5.3, 4.9, 12.3,  0.82, -0.52),
    (188, 45.6, 4.8, 15.3, 29.3, 0.43, -0.19),
    (196, 45.6, 4.5, 18.2, 38.7, 0.77,  0.35),
    (200, 45.6, 4.3, 18.7, 40.0, 0.91,  0.38),
    (206, 45.4, 4.3, 17.4, 36.8, 0.68,  0.31),
    (218, 44.8, 4.9, 10.3, 22.1, -0.48, -0.36),
    (239, 44.3, 5.2, 1.4,  7.4, -0.53, -0.45),
    (250, 44.8, 5.6, 3.9, 10.8,  0.72,  0.32),
    (265, 45.1, 6.2, 6.2, 13.7,  0.82,  0.63),
    (284, 44.8, 6.5, 3.1,  9.4, -0.65, -0.22),
    (301, 44.8, 6.7, 1.4,  6.1, -0.91, -0.54),
    (312, 44.9, 7.1, 3.7, 11.9,  0.45,  0.48),
    (321, 45.3, 7.2, 6.6, 16.2,  0.85,  0.61),
    (331, 45.7, 6.9, 3.9, 11.3,  0.62,  0.32),
    (341, 45.3, 6.6, 1.4,  6.2, -0.79, -0.41),
)
ANGLES = tuple(row[0] for row in SECTIONS)


def section(angle):
    """Periodic cubic Hermite interpolation with level tangents at each measured peak."""
    angle %= 360
    i = bisect_right(ANGLES, angle) - 1
    a, b, c, d = [SECTIONS[k % len(SECTIONS)] for k in range(i - 1, i + 3)]
    da, db, dc = (b[0] - a[0]) % 360, (c[0] - b[0]) % 360, (d[0] - c[0]) % 360
    u = (angle - b[0]) / db
    w = (3 - 2 * u) * u * u

    def slope(p, q):
        return 0 if p * q <= 0 else 2 * p * q / (p + q)

    values = []
    for p, q, r, s in zip(a[1:], b[1:], c[1:], d[1:]):
        left, middle, right = (q - p) / da, (r - q) / db, (s - r) / dc
        values.append(q + (r - q) * w + db * u * (1 - u) *
                      ((1 - u) * slope(left, middle) - u * slope(middle, right)))
    return values


def radial(angle):
    t = radians(angle)
    return Vector((cos(t), sin(t), 0))


def shell_node(angle, across):
    r, half, low, high, tilt, _ = section(angle)
    depth = high - low
    z = high - depth * (0.103 + 0.231 * across ** 2 - 0.124 * tilt * across)
    return radial(angle) * (r + across * half) + Z * z


def station_angles(count):
    """Space the joints along the rise and keep one exactly at the western crest."""
    samples = [0]
    last = shell_node(0, 0)
    for i in range(1, 1441):
        p = shell_node(i / 4, 0)
        samples.append(samples[-1] + (last - p).length)
        last = p
    angles = []
    for i in range(count):
        distance = samples[-1] * i / count
        j = bisect_right(samples, distance)
        u = (distance - samples[j - 1]) / (samples[j] - samples[j - 1])
        angles.append((j - 1 + u) / 4)
    angles[min(range(count), key=lambda i: abs(angles[i] - 200))] = 200
    return angles


def keel_section(angle, index):
    r, half, low, high, tilt, drift = section(angle)
    depth = high - low
    axis = radial(angle)
    twist = radians(10 + 31 * tilt)
    if index < 3:
        # The lowest chord pulls away from the two broad inner ribbons on the long rise.
        offset = (-0.49 + drift * 0.29, 0.161 - drift * 0.76, 0.157 + drift * 0.77)[index]
        level = (0, 0.317 + tilt * 0.061, 0.529 - tilt * 0.051)[index]
        width = (0.953, 2.241, 2.011)[index]
        height = (0.535, 0.943, 0.778)[index]
        center = axis * (r + offset * half) + Z * (low + level * depth)
        twist *= (1.11, -0.926, 1.33)[index]
    elif index == 6:
        twist *= -0.671
        width, height = 1.134, 0.491
        cap = (abs(sin(twist)) * width + abs(cos(twist)) * height) / 2
        center = axis * (r + drift * half * 0.841) + Z * (high - cap)
    else:
        # Edge and spine members share their stations with the outer triangulation.
        u = index - 4
        center = shell_node(angle, u)
        width, height = (0.348, 0.299) if u else (0.531, 0.336)
        twist = (0.124 * tilt - 0.462 * u) * depth / half
    horizontal = (axis * cos(twist) + Z * sin(twist)) * width / 2
    vertical = (Z * cos(twist) - axis * sin(twist)) * height / 2
    return center, horizontal, vertical


def ribbon(part, angles, index, web):
    profile = ((-1, -1), (-1, 1), (1, 1), (1, -1)) if web else (
        (-0.912, -1), (-1, -0.797), (-1, 0.797), (-0.912, 1),
        (0.912, 1), (1, 0.797), (1, -0.797), (0.912, -1))
    points = []
    for t in angles:
        center, across, up = keel_section(t, index)
        points.extend(center + across * u + up * v for u, v in profile)
    # Close the strip at the first station with shared vertex indices.
    width = len(profile)
    faces = []
    for i in range(len(angles)):
        a = i * width
        b = ((i + 1) % len(angles)) * width
        for j in range(width):
            k = (j + 1) % width
            faces.append((a + j, a + k, b + k, b + j))
    part.solid(points, faces)
    part.smooth_angle = 42


def tube(part, a, b, radius, web):
    along = (b - a).normalized()
    right = along.orthogonal().normalized() * radius
    up = along.cross(right)
    if web:
        # Crossed strips retain thin white diagonals when seen edge-on in the city.
        part.solid([p + v for p in (a, b) for v in (-right, right, -up, up)],
                   [(0, 1, 5, 4), (2, 3, 7, 6)])
    else:
        ring = [right * cos(i * pi / 3) + up * sin(i * pi / 3) for i in range(6)]
        part.solid([p + offset for p in (a, b) for offset in ring],
                   [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)])


def space_frame(site, web):
    """Stagger the skin triangles. The study keeps 270 × 14 distinct shell nodes."""
    n, m = (120, 5) if web else (270, 14)
    angles = station_angles(n)
    chord_angles = []
    for i, angle in enumerate(angles):
        chord_angles.append(angle)
        # Curvature peaks between joints around the summit and each return.
        if not web and (abs(200 - angle) < 11 or min(abs(angle - k) for k in RETURNS) < 6):
            chord_angles.append((angle + angles[i + 1]) / 2)
    for j in range(7):
        part = site.part("主龙骨 · 钢带 " + str(j + 1), WARM if j in (1, 6) else SILVER)
        ribbon(part, chord_angles, j, web)
    truss = site.part("网壳 · 三角钢网", SILVER)
    stay = site.part("网壳 · 连杆", SILVER)
    radius = 0.102 if web else 0.059
    rings = []
    for i, angle in enumerate(angles):
        delta = (angles[(i + 1) % n] - angle) % 360
        rings.append([shell_node(angle + (j % 2) * delta * 0.5, j * 2 / (m - 1) - 1) for j in range(m)])
    for i, row in enumerate(rings):
        next_row = rings[(i + 1) % n]
        for j, p in enumerate(row):
            tube(truss, p, next_row[j], radius, web)
            if j + 1 < m:
                tube(truss, p, row[j + 1], radius, web)
                if j % 2:
                    tube(truss, p, next_row[j + 1], radius, web)
                else:
                    tube(truss, row[j + 1], next_row[j], radius, web)
        if i % (4 if web else 2) == 0:
            # Broad gaps remain open through the spans. Tie the lower chord into
            # the two inner ribbons only near the low points.
            low, high = section(angles[i])[2:4]
            links = ((1, 0), (2, 0), (6, 4)) if low < 3.71 and high < 10.42 else ((6, 4),)
            for j, k in links:
                a = keel_section(angles[i], j)[0]
                b = keel_section(angles[i], k)[0]
                tube(stay, a, b, 0.089 if web else 0.058, web)
        if i % (6 if web else 3) == 0:
            for j in (3, 5):
                tube(stay, keel_section(angles[i], 2)[0], keel_section(angles[i], j)[0], 0.081 if web else 0.061, web)
    # Six low points visible at the periphery leave the central lawn unobstructed.
    footing = Part(NAME + " / 根部 · 落点", PAVING)
    slab(footing, 0, 0, 1.786, 1.297, 0.253, 1.661)
    placements = []
    for angle in RETURNS:
        p = keel_section(angle, 0)[0]
        placements.append(placement((p.x, p.y, 0), radians(angle)))
    footing.instance(placements)


def band(part, start, end, radius, width, z0, z1, count):
    """Annular curb or panel with an open, buried underside."""
    points, faces = [], []
    closed = end - start == 360
    for i in range(count + (not closed)):
        axis = radial(start + (end - start) * i / count)
        points.extend(axis * r + Z * z for r, z in ((radius - width / 2, z0), (radius - width / 2, z1),
                                                    (radius + width / 2, z1), (radius + width / 2, z0)))
    for i in range(count):
        a, b = i * 4, (i + 1) * 4 % len(points)
        for j in range(3):
            faces.append((a + j, a + j + 1, b + j + 1, b + j))
    if not closed:
        faces.extend([(3, 2, 1, 0), tuple(range(len(points) - 4, len(points)))])
    part.solid(points, faces)


def roof_lights(web):
    """The four low skylights of the underground transport hall."""
    unit = Assembly(NAME)
    kerb = unit.part("采光井 · 边台", PAVING)
    glass = unit.part("采光井 · 玻璃", "wtGlass")
    frame = unit.part("采光井 · 钢框", SILVER)
    trim = unit.part("采光井 · 通风格", DARK)
    slab(kerb, 0, 0, 17.149, 14.662, 0.366, 1.393)
    slab(glass, -0.427, 0, 15.931, 14.183, 1.306, 1.486)
    slab(kerb, 6.914, 0, 2.938, 14.521, 1.342, 1.711)
    for i in range(7):
        slab(frame, -8.338 + i * 2.299, 0, 0.161, 14.211, 1.471, 1.543)
    for j in range(7):
        slab(frame, -1.615, -7.112 + j * 2.369, 13.659, 0.131, 1.469, 1.536)
    if not web:
        for s in SIGNS:
            for i in range(5):
                slab(trim, -6.533 + i * 3.265, s * 7.334, 3.035, 0.111, 0.546, 1.219)
            for i in range(7):
                slab(trim, s * 8.581, -6.154 + i * 2.056, 0.119, 1.873, 0.534, 1.212)
    repeat(unit, [placement((x * 21.037, y * 20.015, 0), pi if x < 0 else 0)
                  for x in SIGNS for y in SIGNS])


def shafts(web):
    """The four exits follow the concourse grid inside their radial aprons."""
    unit = Assembly(NAME)
    curb = unit.part("出口 · 石槛", PAVING)
    well = unit.part("出口 · 下沉口", DARK)
    steel = unit.part("出口 · 扶栏", STEEL)
    paving = Part(NAME + " / 出口 · 扇形平台", PAVING)
    centers = [(angle, radial(angle) * 53.54) for angle in SHAFTS]
    for i in range(3):
        span = 8.571 - 0.297 * i
        inner = 45.87 + i * 0.292
        outer = 60.531 - 0.299 * i
        bottom, top = 0.381 + 0.139 * i, 0.56 + 0.139 * i
        if web:
            band(paving, -span, span, (inner + outer) / 2, outer - inner, bottom, top, 4)
            continue
        # The two half aprons meet on either side of the rectangular opening.
        for angle, center in centers:
            north = 1 if center.y > 0 else -1
            for side in SIGNS:
                axes = [radial(angle + side * span * j / 8) for j in range(9)]
                face = [(a.x * outer, a.y * outer) for a in axes]
                face.extend((a.x * inner, a.y * inner) for a in reversed(axes))
                x = center.x - side * north * 2.165
                y0, y1 = center.y - north * 3.565, center.y + north * 3.565
                face.extend([(center.x, y0), (x, y0), (x, y1), (center.x, y1)])
                paving.prism(face, bottom, top)
    if web:
        paving.instance([placement((0, 0, 0), radians(t)) for t in SHAFTS])
    else:
        paving.finish()

    # The central landing and its transverse grille sit between two
    # opposing flights. The model stops at the first shadowed treads.
    slab(well, 0, 0, 4.389, 7.179, 0.396, 0.856 if web else 0.503)
    slab(curb, 0, 0, 4.369, 3.432, 0.482, 0.879 if web else 0.844)
    slab(well, -1.409, 0, 1.091, 3.076, 0.816, 0.893 if web else 0.855)
    for s in SIGNS:
        for y in ((3.565,) if web else (1.694, 3.565)):
            slab(curb, 0, s * y, 4.386, 0.209, 0.504, 1.026)
        slab(curb, -2.165 * s, 2.63 * s, 0.229, 2.082, 0.498, 1.026)
        if web:
            continue
        path = [(s * x, s * y, 1.006) for x, y in
                ((2.11, 3.565), (-2.165, 3.565), (-2.165, 1.694), (2.11, 1.694))]
        rails(steel, path, height=1.056, pitch=1.449, width=0.061, levels=(0.115, 0.984))
        for i in range(6):
            slab(curb, (2.014 - i * 0.343) * s, 2.63 * s, 0.348, 1.74,
                 0.467, 0.844 - i * 0.065)
        for y in (1.949 * s, 3.303 * s):
            steel.beam((2.136 * s, y, 1.742), (-1.837 * s, y, 0.487), 0.062)
            for x in (2.034, 0.396, -1.32):
                slab(steel, s * x, y, 0.057, 0.057, 0.473, 1.067 + 0.316 * x)
    if not web:
        for i in range(12):
            slab(steel, -1.897 + i * 0.089, 0, 0.029, 3.091, 0.841, 0.868)
    repeat(unit, [placement(p, pi if p.x < 0 else 0) for _, p in centers])


def perimeter(site, web):
    """Segments rather than a full glass circle. The long eastern window turns across zero."""
    curb = site.part("外环 · 石边", CONCRETE)
    pane = site.part("外环 · 弧窗", "wtGlass")
    steel = site.part("外环 · 竖框", SILVER)
    rail = site.part("外环 · 边框", TRUSS)
    spans = ((33.5, 44.1), (65.2, 78.2), (99.2, 110.3), (129.4, 150.3),
             (160, 200.3), (208, 227.2), (248.9, 261.3), (282.3, 296.6),
             (311.4, 327.1), (335.8, 387.4))
    for a, b in spans:
        divisions = round((b - a) / 2.377)
        count = max(3, divisions // 2) if web else divisions * 3
        band(curb, a, b, 69.927, 9.441, 0.216, 0.854, count)
        band(pane, a + 0.128, b - 0.128, 69.927, 8.953, 0.841, 1.011, count)
        for j in range(0, divisions + 1, 2 if web else 1):
            t = a + (b - a) * j / divisions
            p = radial(t)
            if web:
                l, r = p * 65.415 + Z * 1.021, p * 74.646 + Z * 1.021
                across = p.cross(Z) * 0.097
                steel.solid([l + across, r + across, r - across, l - across], [(0, 1, 2, 3)])
            else:
                steel.beam(p * 65.366 + Z * 1.024, p * 74.633 + Z * 1.024, 0.117)
        if not web:
            for r in (65.432, 67.712, 69.965, 72.235, 74.429):
                band(rail, a, b, r, 0.122, 0.976, 1.084, count)
        else:
            band(rail, a, b, 69.925, 0.203, 1.012, 1.033, count)


def planting(web):
    """Small groups of clipped evergreens below the six returns of the frame."""
    unit = Assembly(NAME)
    leaves = unit.part("绿化 · 灌木", "pineNeedles")
    wood = unit.part("绿化 · 树干", "weatheredAshlar")
    if web:
        leaves.lathe(((0, 0.307), (0.975, 1.12), (0.906, 1.828), (0, 2.396)), sides=6)
    else:
        leaves.lathe(((0, 0.388), (0.659, 0.526), (0.961, 0.963), (1, 1.387),
                      (0.875, 1.859), (0.547, 2.231), (0, 2.401)), sides=11)
        leaves.smooth_angle = 68
    wood.cylinder(0, 0, -0.123, 0.749, 0.113, sides=5)
    poses = []
    for angle in RETURNS:
        for j in range(-4, 5):
            for row in range(2):
                t = angle + (j + 0.47 * row) * 3.364
                p = radial(t) * (35.78 + 2.38 * row + 0.621 * cos(t))
                # Leave the glass lights, air intakes and piers clear.
                if abs(abs(p.x) - 21.037) < 10.361 and abs(abs(p.y) - 20.015) < 8.907:
                    continue
                size = 1.173 + 0.274 * sin(t * 2.752)
                pose = (size, 1.088 * size, (1.168 - row * 0.422) * size)
                poses.append(placement((p.x, p.y, GRADE), radians(t), pose))
        for j in (-5, -4, -3, -2, 1, 2, 3, 4, 5, 6):
            t = angle + j * 2.849
            if any(abs(t - a) < 10.3 for a in SHAFTS):
                continue
            p = radial(t) * (49.263 + 0.657 * cos(t))
            size = 0.893 + 0.249 * sin(t * 8.6)
            poses.append(placement((p.x, p.y, GRADE), radians(t), (size, size, 0.884 * size)))
    repeat(unit, poses)


def plaza(site, web):
    n = 64 if web else 192
    deck = Part(NAME + " / 中心岛 · 地台", CONCRETE)
    deck.cylinder(0, 0, -6, 0.113, 76.827, n)
    deck.finish()["terrain_skirt"] = True
    lawn = site.part("中心岛 · 草地", "glaze")
    outer = site.part("中心岛 · 绿篱", "pineNeedles")
    path = site.part("中心岛 · 步道", PAVING)
    hedge = site.part("中心岛 · 弧篱", "weatheredAshlar")
    lawn.cylinder(0, 0, 0.098, GRADE, 61.172, n)
    band(outer, 0, 360, 68.774, 15.668, 0.092, 0.611, n)
    band(path, 0, 360, 52.657, 1.977, GRADE - 0.022, GRADE + 0.063, n)
    band(path, 0, 360, 60.159, 1.813, GRADE - 0.032, GRADE + 0.057, n)
    for angle in (11.3, 39.5, 72.5, 102, 140.5, 169, 202, 216, 252.5, 276, 315.5, 337.5):
        band(hedge, angle - 5.63, angle + 5.63, 56.704, 0.931, 0.409, 1.194, 4 if web else 11)
    if not web:
        band(outer, 0, 360, 62.611, 0.913, 0.598, 1.465, n)
        band(outer, 0, 360, 75.219, 1.114, 0.606, 1.303, n)
        for angle in (24.1, 47, 88, 155, 190, 224.5, 264, 288.8, 323, 347):
            axis = radial(angle)
            for i in range(9):
                p = axis * (53.847 + 0.596 * i)
                path.box((p.x, p.y, 0.464), (0.532, 1.577, 0.109), radians(angle))
    perimeter(site, web)
    roof_lights(web)
    shafts(web)
    planting(web)


def build(web=False):
    site = Assembly(NAME)
    plaza(site, web)
    space_frame(site, web)
    return site.finish()
