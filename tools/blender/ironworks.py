"""汉阳铁厂旧址改造先导区 · 氧气装站、空中展廊、制氧车间、留存烟囱。

The two parallel halls have quite different preservation histories. The
northern hall has a folded zinc roof and a perforated screen. The 1968 oxygen
works behind it keeps its original frame. The missing depth in the Tripo
image pair is recovered from LACIME's floor plans and sections.
"""

from math import pi

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from civic import _section
from gardens import Assembly, slab
from industrial import copies, ground, shell
from mesh import Part, placement

REFERENCE = (80.1, 188, (-10.65, -31.53, -2.66))
DIRECTION = (-.217, -1, .332)
DETAILS = (
    ("screen", "陶砖十字花与折板屋面", (-1.9, -31.4, 7.95), (-.084, -1, .21), 52.4),
    ("yard", "制氧老车间与连廊", (-4.6, 10.3, 9.48), (.86, -.626, .209), 59.6),
)
BACKDROP = (.805, .748, .677, 1)
SUN = (.282, .872, -.69)
EXPOSURE = -.276


def perforated(site, label, origin, angle, profile, fields, web):
    """Folded screens with the converter shop's cross motif.

    Each field lists a baseline and the column count at each step. The
    study has open reveals. The web model links a reduced shadow casting.
    """
    part = site.part(label, "firedBrick")
    thickness = .173
    if web:
        _section(part, *origin, angle, profile, 0, thickness)
    points = list(profile)
    loops = [list(range(len(points)))]
    pitch, step = (.984, .799) if web else (.689, .508)
    dx, dz = (.199, .169) if web else (.144, .115)
    outline = [(dx * u, dz * v) for u, v in
               ((-1, -.421), (-.41, -.421), (-.41, -1), (.41, -1),
                (.41, -.421), (1, -.421), (1, .421), (.41, .421),
                (.41, 1), (-.41, 1), (-.41, .421), (-1, .421))]
    anchors = []
    for start, stop, low, high in fields:
        x = start
        while x < stop:
            z = low + dz
            while z < high(x) - dz:
                anchors.append((x, z))
                z += step
            x += pitch
    pose = placement((*origin, 0), angle)
    if web:
        cut = Part(label + " · 十字砖花", "shadow")
        cut.solid([(x, -.018, z) for x, z in outline], [tuple(range(len(outline)))])
        cut.instance([pose @ placement((x, 0, z)) for x, z in anchors])
        return
    for x, z in anchors:
        loops.append(list(range(len(points), len(points) + len(outline))))
        points.extend((x + dx, z + dz) for dx, dz in outline)
    uv, _, faces, _, _, source = delaunay_2d_cdt([Vector(v) for v in points], [], loops, 1, .00001)
    vertices = [pose @ Vector((x, depth, z)) for depth in (0, thickness) for x, z in uv]
    n = len(uv)
    plates, boundary = [], set()
    for face, origins in zip(faces, source):
        if len(origins) != 1 or origins[0] != 0:
            continue
        plates.extend([face, tuple(v + n for v in reversed(face))])
        for a, b in zip(face, face[1:] + face[:1]):
            if (b, a) in boundary:
                boundary.remove((b, a))
            else:
                boundary.add((a, b))
    plates.extend((b, a, a + n, b + n) for a, b in sorted(boundary))
    if not plates:
        raise ValueError(f"无可用陶板面 {label}")
    part.solid(vertices, plates)


def front_hall(site, web):
    low = site.part("氧气装站 · 落地窗", "tvGlass")
    metal = site.part("氧气装站 · 框架", "tvSteel")
    brick = site.part("氧气装站 · 内墙", "oldOchre")
    roof = site.part("氧气装站 · 钛锌折板", "qcSlate")
    fins = site.part("氧气装站 · 咬口", "bridgeSteel")
    # The plate kicks up at the right-hand corner to light the glass wall.
    north = -33.59
    back = -12.23
    profile = [(-6, .914), (4.27, .914), (16.99, 3.496), (34.86, 3.496),
               (34.86, 6.616), (23.26, 10.953), (-5.91, 6.558)]
    perforated(site, "氧气装站 · 临街陶砖", (0, north), 0, profile, [
        (-5.373, 2.474, 1.384, lambda x: 7.015 + .151 * x),
        (19.662, 34.617, 3.947, lambda x: min(10.372, 10.572 - .382 * (x - 23.26))),
    ], web)
    perforated(site, "氧气装站 · 山墙", (34.861, 0), pi / 2,
               [(north, 3.496), (-24.47, 3.496), (-21.14, .209), (back, .209),
                (back, 6.67), (-23.18, 10.81), (north, 6.616)], [
                   (-32.984, -24.559, 3.913, lambda y: 6.022 + .401 * (y - north)),
               ], web)
    slab(low, 14.202, -22.753, 39.93, 20.426, .158, 5.944)
    slab(brick, -1.771, -23.345, 7.48, 15.89, .195, 6.17)
    for i in range(23):
        x = -5.65 + i * 1.788
        slab(metal, x, -32.982, .136 if i % 4 else .478, .43, .127, 4.239)
    for i in range(6):
        slab(metal, 34.212, -31.735 + i * 2.102, .283, .181, .146, 3.78)
    for i in range(13):
        slab(metal, -5.723 + i * 3.308, -12.501, .158, .217, .113, 5.482)
    slab(brick, 11.167, -12.487, 47.273, .569, 4.77, 6.537)
    # Read the two oblique breaks independently of the gable below them.
    rows = [
        [(-15.97, -30.517, 12.486), (-7.923, -31.912, 11.788),
         (-5.91, north, 6.742), (23.26, north, 11.112), (34.86, north, 6.779)],
        [(-15.97, -23.59, 12.561), (-8.874, -23.65, 11.677),
         (-8.23, -23.18, 10.979), (23.26, -23.18, 10.979), (34.86, -23.18, 10.979)],
        [(-15.97, back, 11.39), (-9.04, back, 10.602),
         (-8.27, back, 6.793), (23.26, back, 6.793), (34.86, back, 6.793)],
    ]
    shell(roof, rows, .278)
    for a, b in zip(rows[0], rows[0][1:]):
        metal.beam(a, b, .193)
    metal.beam(rows[0][3], rows[1][2], .12)
    if not web:
        for lower, upper in zip(rows, rows[1:]):
            for a, b, c, d in zip(lower, lower[1:], upper, upper[1:]):
                n = max(1, round(abs(b[0] - a[0]) / .448))
                for i in range(n):
                    fins.beam(Vector(a).lerp(Vector(b), i / n),
                              Vector(c).lerp(Vector(d), i / n), .035, .078)
    # Narrow folded entrance between the hall and the wall of the stair.
    slab(low, -13.04, -23.754, 14.689, 8.924, .194, 6.223)
    slab(roof, -11.711, -30.297, 11.458, 5.979, 4.973, 5.806)
    slab(brick, -11.893, -33.19, 11.795, .397, 5.115, 5.964)
    perforated(site, "夹层陶屏", (0, -30.464), 0,
               [(-17.181, 6.067), (-6.281, 6.067), (-8.103, 11.489), (-17.181, 12.358)], [
                   (-15.723, -8.566, 6.678, lambda x: 11.096 - .095 * (x + 8)),
               ], web)
    slab(metal, -11.731, -30.107, 11.367, .971, 5.754, 6.202)
    lintel = site.part("入口 · 窗套", "paleGranite")
    for x in (-16.42, -14.61, -12.63, -10.665, -9.04, -6.251):
        slab(lintel, x, -28.262, .119, .175, .208, 5.364)
    slab(lintel, -11.46, -28.314, 10.547, .243, 3.502, 3.652)
    for x in (-16.42, -6.395):
        slab(metal, x, -32.372, .326, .309, .208, 5.235)
    if not web:
        for i in (-1, 1):
            x = -12.629 + i * .134
            slab(metal, x, -28.444, .035, .138, 1.254, 1.965)
            for z in (1.309, 1.91):
                metal.box((x, -28.296, z), (.027, .206, .031))
        for y in (-32.734, -30.759, -28.773):
            slab(lintel, -11.537, y, 10.022, .083, 4.917, 5.04)
    slab(low, -24.332, -22.281, 11.63, 21.668, .156, 9.023)
    slab(brick, -24.539, -22.419, 10.034, 16.457, .157, 8.111)
    for i in range(6):
        slab(metal, -29.746 + i * 2.137, -33.136, .114, .153, 5.98, 9.132)
    slab(brick, -35.417, -20.459, .28, 25.723, .114, 6.01)
    perforated(site, "楼梯间陶屏", (0, -33.588), 0,
               [(-35.565, .15), (-18.726, .15), (-18.726, 6.06), (-35.565, 6.06)], [
                   (-31.481, -22.114, .529, lambda _: 5.783),
               ], web)
    slab(roof, -27.361, -20.411, 16.886, 26.651, 5.944, 6.188)
    slab(metal, -20.434, -33.678, 3.458, .237, 1.232, 2.127)


def sky_gallery(site, web):
    panes = site.part("空中展廊 · 玻璃", "tvGlass")
    metal = site.part("空中展廊 · 钢骨", "deepGlass")
    roof = site.part("空中展廊 · 屋面", "qcSlate")
    masonry = site.part("空中展廊 · 砖带", "firedBrick")
    left, ridge, right = -32.06, -19.194, -16.087
    front, back = -39.658, 20.203
    slab(metal, -24.086, -9.728, 16.029, 59.865, 8.863, 9.407)
    _section(panes, 0, 0, 0, [(left, 9.034), (right, 9.034), (right, 15.966),
                              (ridge, 18.507), (left, 14.397)], front, back)
    perforated(site, "空中展廊 · 山墙陶屏", (0, front - .19), 0,
               [(left, 8.983), (right, 8.983), (right, 10.502), (left, 12.483)], [
                   (-31.704, -27.822, 9.329, lambda x: 12.101 - .121 * (x - left)),
               ], web)
    for i in range(10):
        x = left + (right - left) * i / 9
        top = min(14.397 + (x - left) * .319, 15.966 - .817 * (x - right))
        slab(metal, x, front - .042, .13, .145, 9.127, top)
    _section(masonry, right + .112, 0, pi / 2,
             [(front, 8.984), (back, 8.984), (back, 16.014), (front, 10.538)], 0, .183)
    _section(masonry, left + .047, 0, pi / 2,
             [(front, 8.983), (back, 8.983), (back, 10.467), (front, 12.469)], 0, .217)
    for i in range(1, 37):
        y = front + i * (back - front) / 37
        slab(metal, right + .024, y, .097, .133, 10.392 + .09 * (y - front), 16.032)
        slab(metal, left - .041, y, .117, .12, 9.531, 14.268)
    rows = [[(left - .11, y, 14.594), (ridge, y, 18.694), (right + .179, y, 16.144)]
            for y in (front - .22, back + .032)]
    shell(roof, rows, .222)
    if not web:
        for i in range(1, 116):
            y = front + i * (back - front) / 116
            metal.beam((left, y, 14.597), (ridge, y, 18.704), .037, .045)
            metal.beam((ridge, y, 18.704), (right, y, 16.16), .037, .045)
    for x in (-28.624, -19.601):
        for y in (-4.893, 3.578, 11.739):
            slab(metal, x, y, .705, .693, .121, 8.988)


def workshop(site, web):
    brick = site.part("制氧车间 · 红砖", "firedBrick")
    course = site.part("制氧车间 · 混凝土", "wtStone")
    roof = site.part("制氧车间 · 钢屋面", "cityRoof")
    glass = site.part("制氧车间 · 玻璃", "deepGlass")
    # Surviving hall outline, 45.6 x 16.9 m. The side room flattens out to
    # an open terrace at the suspended walkway's floor level.
    x, y = -1.195, 27.732
    slab(course, x, y, 45.932, 17.241, .156, 1.827)
    slab(brick, x, y, 45.6, 16.9, 1.746, 18.655)
    slab(brick, x - 3.27, 15.823, 39.103, 7.211, .156, 9.176)
    slab(course, x - 3.27, 15.823, 39.329, 7.356, 8.899, 9.378)
    for z in (4.048, 9.308, 14.108, 18.459):
        slab(course, x, y, 45.816, 17.154, z - .134, z + .172)
        if z < 10:
            slab(course, x - 3.27, 15.761, 39.297, 7.211, z - .157, z + .158)
    _section(brick, 0, y, pi / 2, [(-8.45, 18.571), (8.45, 18.571), (0, 22.447)],
             -21.603, 23.991)
    shell(roof, [[(xx, y + u, h) for xx in (-24.312, 21.851)]
                 for u, h in ((-8.694, 18.726), (0, 22.686), (8.694, 18.726))], .316)
    for xx in (-23.946, 21.605):
        for dy in (-2.982, 2.982):
            slab(course, xx, y + dy, .399, .472, .208, 20.254)
    for i in range(8):
        xx = x - 22.688 + 6.487 * i
        for sy in (-1, 1):
            slab(course, xx, y + sy * 8.44, .312, .243, .192, 18.59)
    kit = Assembly("制氧车间 / 修复钢窗")
    pane = kit.part("窗玻璃", "tvGlass")
    bar = kit.part("钢分格", "jhWindow")
    slab(pane, 0, -.033, 3.29, .168, 0, 2.549)
    for i in (-1, 0, 1):
        slab(bar, .791 * i, -.118, .074, .095, 0, 2.561)
    for z in ([1.28] if web else [.031, .65, 1.28, 1.947, 2.513]):
        slab(bar, 0, -.132, 3.367, .093, z, z + .075)
    poses = []
    for i in range(7):
        xx = x + 6.487 * (i - 3)
        for z in [1.277, 5.908, 10.316, 14.987]:
            poses.append(placement((xx, y + 8.45, z), pi))
            if z >= 10 or i == 6:
                poses.append(placement((xx, y - 8.45, z)))
            elif 0 < i < 6 and z > 4:
                poses.append(placement((xx, 12.219, z)))
    copies(kit, poses)
    for i in range(8):
        slab(glass, -20.879 + i * 3.875, 12.192, 1.989, .178, 1.319, 3.23)
    slab(glass, 11.386, 12.139, 4.957, .34, .225, 3.92)
    slab(roof, 11.386, 11.673, 5.522, 1.821, 3.82, 4.149)
    for xx in (9.094, 11.386, 13.678):
        slab(course, xx, 11.924, .112, .132, .159, 3.917)
    if not web:
        for x in (-15.927, 14.438):
            for z in (9.456, 10.453):
                slab(course, x, 15.721, .175, 6.475, z, z + .076)
        slab(course, -.734, 12.481, 30.594, .183, 10.453, 10.547)
        for i in range(13):
            slab(course, -15.953 + i * 2.533, 12.483, .112, .112, 9.36, 10.483)
    chimney = site.part("制氧车间 · 砖烟囱", "oldOchre")
    bands = site.part("制氧车间 · 烟囱箍", "shadow")
    x, y = -10.34, 50.618
    chimney.lathe([(2.364, .132), (2.364, .747), (2.139, 1.46), (1.177, 39.56),
                   (1.374, 39.84), (1.384, 40.681), (1.244, 40.764), (.957, 40.764),
                   (.934, 39.453)], (x, y, 0), 16 if web else 40, cap_top=False)
    bands.cylinder(x, y, 39.344, 39.468, .962, 16)
    for i in range(2, 40, 5 if web else 2):
        bands.cylinder(x, y, i, i + .097, 2.208 - .0251 * i, 16 if web else 40)
    if not web:
        for i in range(68):
            r = 2.139 - .0251 * (.546 * i)
            bands.beam((x - .337, y - r - .114, 1.547 + .546 * i),
                       (x + .337, y - r - .114, 1.547 + .546 * i), .046)
        for s in (-1, 1):
            bands.beam((x + s * .314, y - 2.248, 1.386), (x + s * .314, y - 1.306, 38.629), .063)
            # Tie each ladder stile back to alternate hoops on the tapered stack.
            for i in range(2, 39, 4):
                r = 2.208 - .0251 * i
                bands.box((x + s * .314, y - r, i + .049), (.059, .273, .058))


def landscape(site, web):
    ground("铁厂留存台基", 82.036, 124.684, y=-6.754, material="granite")
    court = site.part("前池 · 石坪", "paleGranite")
    border = site.part("前池 · 池壁", "cityRoof")
    pool = site.part("前池 · 水镜", "tvGlass")
    path = site.part("前池 · 步道", "stone")
    lawn = site.part("老车间前草坪", "steel")
    light = site.part("前池 · 灯座", "bronze")
    slab(court, 0, -5.481, 79.7, 120.649, .054, .215)
    slab(border, 0, -52.415, 77.948, 25.58, .214, .423)
    slab(pool, 0, -52.415, 77.213, 24.839, .415, .46)
    slab(path, -12.295, -52.461, 5.594, 26.397, .218, .575)
    slab(path, 0, -40.137, 78.295, 3.347, .224, .606)
    slab(path, 0, -64.86, 78.295, 2.875, .224, .658)
    path.box((16.722, -52.561, .355), (10.912, 23.136, .426), .14)
    slab(lawn, 9.34, -1.724, 35.415, 14.938, .213, .321)
    for yy in (-9.139, 5.74):
        slab(path, 9.34, yy, 35.867, .31, .217, .486)
    if not web:
        for xx in (-5.9, 5.483, 16.844, 24.92):
            slab(path, xx, 6.787, 3.04, .641, .615, .872)
            for dx in (-1.167, 1.167):
                slab(border, xx + dx, 6.787, .214, .531, .155, .697)
    slab(path, -6.942, -36.514, 48.423, 5.985, .214, .394)
    if not web:
        for i in range(16):
            slab(border, -36.289 + 4.419 * i, -39.842, .035, 3.587, .606, .617)
        for i in range(8):
            for j in range(8):
                light.cylinder(-33.951 + i * 2.107, -60.5 + j * 2.18, .443, .845, .087, 8)


def build(web=False):
    site = Assembly("汉阳铁厂旧址")
    landscape(site, web)
    workshop(site, web)
    front_hall(site, web)
    sky_gallery(site, web)
    return site.finish()
