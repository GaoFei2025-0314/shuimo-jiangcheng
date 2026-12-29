"""街道口 · 国立武汉大学牌坊，四柱三间冲天式校门。

The 2013 reconstruction is documented at 1.12 times the old gate.
Scale its 14.7 × 3.5 × 8.4 m envelope and 725 mm post flats back to
the earlier work. The columns, cloud-shaped feet, two sets of letters
and colours follow the street photographs of the original.
"""

from math import cos, pi, sin, tau

from mathutils import Vector

from courtyard import foundation, repeat
from gardens import Assembly, circular, loft, slab
from mesh import Part, placement
from roofwork import moulding, strip
from tower import raised_inscription, upright


REFERENCE = (13.125, -90, (0, 0.347, -0.184))
DIRECTION = (0.475, -1, 0.198)
SUN = (-0.624, 0.912, -1)
EXPOSURE = -0.144
DETAILS = (
    ("name", "国立牌坊 · 珞珈山路", (0, 0, 5.494), (-0.08, -1, 0.035), 9.44),
    ("colleges", "六院 · 牌坊背面", (0, 0, 5.28), (0.206, 1, 0.076), 9.98),
)

INNER, OUTER = 3.292, 6.239
LINTEL = 4.034
DROP = 0.465
PILLARS = ((-OUTER, DROP), (-INNER, 0), (INNER, 0), (OUTER, DROP))


def foot(web):
    """The street-facing struts have two lobes with an inset panel on either face."""
    stone = Part("老校门 / 抱鼓 · 云头", "granite")
    profile = [(0.192, 1.471)]
    for index, (cy, cz, ry, rz) in enumerate(((0.285, 1.017, 0.539, 0.451),
                                              (0.824, 0.622, 0.472, 0.395))):
        n = 4 if web else 12
        for i in range(index, n + 1):
            t = i / n * pi / 2
            profile.append((cy + ry * sin(t), cz + rz * cos(t)))
    profile.extend(((1.361, 0.303), (1.509, 0.296), (1.561, 0.108)))
    upright(stone, 1, [(0.19, 0.07), *profile, (1.56, 0.073)], -0.135, 0.135)
    for side in (-1, 1):
        outside = [(side * 0.173, y, z) for y, z in profile]
        inside = [(side * 0.173, 0.183 + 0.862 * (y - 0.183), z * 0.861) for y, z in profile]
        strip(stone, [outside, inside], reverse=side > 0)
        for row, direction in ((outside, 1), (inside, -1)):
            strip(stone, [row, [(side * 0.132, y, z) for _, y, z in row]],
                  reverse=side * direction < 0)
    stone.instance([placement((x, 0, 0), angle) for x, _ in PILLARS for angle in (0, pi)])


def cloud_bands(web):
    """Two reversed-S scroll bands, staggered around each cylindrical capital."""
    core = Part("老校门 / 柱头 · 束腰", "granite")
    core.lathe([(0.336, 0), (0.323, 0.041), (0.311, 0.175), (0.318, 0.467),
                (0.324, 0.496), (0.336, 0.508)], sides=16 if web else 48)
    curl = Part("老校门 / 柱头 · 如意云纹", "granite")

    def point(t, z, radius):
        return (radius * sin(t), -radius * cos(t), z)

    areas = ((0, -0.099, 0.19), (0.09, -0.057, 0.206), (0.276, 0.136, 0.163),
             (0.394, 0.015, 0.215), (0.506, 0.003, 0.189))
    cols = (-1, 0, 1) if web else (-1, -0.643, -0.32, 0, 0.46, 0.84, 1)
    strip(curl, [[point(mid + u * span, z, 0.307 + 0.058 * (1 - u * u))
                  for u in cols] for z, mid, span in areas])
    if not web:
        for dz, sign in ((0.418, 1), (0.072, -1)):
            scroll = []
            for j in range(23):
                t = j / 22
                a = t * tau * 1.3
                r = 0.074 - 0.057 * t
                scroll.append(point(0.209 * cos(a) * (1 - 0.831 * t) - (1 - sign) * 0.039,
                                    dz + sign * r * sin(a), 0.361))
            # Sink the return into the capital, including past the edge of its leaf.
            rings = []
            for j, p in enumerate(map(Vector, scroll)):
                radial = Vector((p.x, p.y, 0)).normalized()
                along = Vector(scroll[min(22, j + 1)]) - Vector(scroll[max(0, j - 1)])
                side = along.cross(radial).normalized() * 0.009
                rings.append([p + radial * depth + side * k for depth, k in (
                    (-0.06, -1), (0.012, -1), (0.012, 1), (-0.06, 1))])
            loft(curl, rings)
    ring, leaves = [], []
    for x, drop in PILLARS:
        for h in (6.483, 6.99):
            origin = (x, 0, h - drop)
            ring.append(placement(origin))
            leaves.extend(placement(origin, j * tau / 14) for j in range(14))
    core.instance(ring)
    curl.instance(leaves)


def posts(site, web):
    stone = site.part("水刷石 · 八棱柱", "granite")
    for x, drop in PILLARS:
        circular(stone, x, 0, [(0.354, 0.048), (0.352, 1.451), (0.35, 6.498 - drop)],
                 sides=8, angle=pi / 8)
    foot(web)
    cloud_bands(web)


def eaves(web):
    """Inset concrete beams, with separate, shallow green-tile awnings on both sides."""
    unit = Assembly("老校门")
    rafter = unit.part("檐下 · 椽头", "cityShade")
    rafter.beam((0, -0.615, 0.889), (0, -0.102, 1.048), 0.105, 0.087)
    crest = unit.part("瓦面 · 琉璃筒瓦", "patina")
    start = Vector((0, -0.759, 1.199))
    end = Vector((0, -0.123, 1.485))
    moulding(crest, [start, end], 0.133, 0.078)
    n = 6 if web else 14
    ring = [(0.066 * cos(i * tau / n), 1.206 + 0.066 * sin(i * tau / n)) for i in range(n)]
    upright(crest, 0, ring, -0.778, -0.69)
    if not web:
        # Individual cuffs and a smaller ring on each exposed tile end.
        for i in range(4):
            p = start.lerp(end, i / 4 + 0.046)
            moulding(crest, [p, p + Vector((0, 0.015, 0.007))], 0.148, 0.091)
        small = [(u * 0.62, 1.206 + (z - 1.206) * 0.62) for u, z in ring]
        upright(unit.part("瓦面 · 瓦当", "glaze"), 0, small, -0.787, -0.772)

    poses = []
    for x, width, z, count in ((0, 6.556, LINTEL + 0.217, 25),
                              ((INNER + OUTER) / 2, 2.88, LINTEL - DROP + 0.217, 11)):
        pitch = width / count
        awning = Assembly("老校门")
        stone = awning.part("挑檐 · 石板", "granite")
        tile = awning.part("瓦面 · 板瓦", "glaze")
        upright(stone, 1, [(-0.678, 0.946), (-0.627, 0.927), (-0.148, 1.043),
                           (-0.148, 1.257), (-0.683, 1.087)], -width / 2, width / 2)
        upright(tile, 1, [(-0.71, 1.087), (-0.145, 1.231), (-0.115, 1.49), (-0.71, 1.165)],
                -width / 2, width / 2)
        if not web:
            drip = awning.part("瓦面 · 滴水", "glaze")
            for i in range(1, count):
                x0 = (i - count / 2) * pitch
                upright(drip, 0, [(x0 + dx, z0) for dx, z0 in (
                    (-0.121, 1.157), (0.121, 1.157), (0.08, 1.069),
                    (0, 1.006), (-0.08, 1.069))], -0.741, -0.681)
        for i in range(count):
            origin = (i - (count - 1) / 2) * pitch
            poses.extend(placement((a + origin, 0, z), angle)
                         for a in ((-x, x) if x else (0,)) for angle in (0, pi))
        repeat(awning, [placement((a, 0, z), angle)
                        for a in ((-x, x) if x else (0,)) for angle in (0, pi)])
    repeat(unit, poses)

# Centre lines of the six seal characters, read from the rear photograph.
# Each cell is 20 by 32 units. Their proportions differ from regular script.
SEALS = (
    # 文
    "9,0 9,3 4,6 1,11 0,18 0,22 / 10,0 11,3 16,6 19,11 20,17 20,21 / "
    "4,7 7,8 11,11 13,14 14,18 14,30 / 16,7 12,9 9,12 7,16 6,20 6,30",
    # 法
    "2,0 3,3 2,8 0,10 / 5,0 6,5 5,11 5,16 6,20 / 3,7 2,13 2,19 / "
    "8,1 9,3 8,6 / 11,1 12,3 18,3 19,1 / 15,0 15,5 / 11,6 16,5 20,6 / "
    "11,15 11,9 17,9 19,7 / 14,7 14,11 13,16 10,19 / 14,13 20,13 19,17 16,21 / "
    "16,13 15,16 12,19 / 18,14 17,17 14,20 / 0,23 5,21 10,20 15,21 20,22 / "
    "11,19 9,23 4,25 0,27 / 10,23 19,25 / 7,27 7,31 12,31 12,27",
    # 理
    "1,8 6,8 / 0,16 7,16 / 0,27 8,27 / 3,8 3,27 / 9,3 18,3 19,4 19,12 17,14 "
    "11,14 9,11 9,3 / 9,8 19,8 / 14,3 14,28 / 9,21 19,21 / 8,28 20,28",
    # 工
    "1,6 5,5 16,5 19,6 / 10,6 10,26 / 0,28 5,27 13,27 20,28",
    # 農
    "2,1 2,11 16,11 18,9 18,0 / 2,4 5,4 / 2,8 5,8 / 10,0 7,4 7,10 / 10,0 13,4 13,9 / "
    "10,4 8,7 10,10 12,7 10,4 / 15,4 18,4 / 15,8 18,8 / 2,31 2,15 4,14 18,14 / "
    "5,17 18,17 / 5,20 18,20 / 10,20 10,28 / 6,23 6,28 13,28 / 10,23 14,23 15,24 15,30 17,32",
    # 醫
    "10,2 3,2 3,13 18,13 / 5,6 8,3 11,6 / 5,8 10,8 / 7,6 7,11 / 9,9 9,12 / "
    "12,6 13,1 17,1 18,3 15,3 14,6 19,6 / 12,9 18,9 17,11 12,11 / 17,10 19,15 / "
    "0,16 4,15 16,15 20,16 / 3,18 17,18 17,25 15,29 5,29 3,26 3,18 / "
    "8,15 8,21 7,23 4,25 / 12,15 12,21 16,25 / 6,29 10,23 14,29",
)


def seal_letters(ink, web):
    for i, letter in enumerate(SEALS):
        for k, path in enumerate(letter.split(" / ")):
            line = []
            for pair in path.split():
                u, v = map(int, pair.split(","))
                line.append(Vector(((i - 2.5) * 0.961 + (10 - u) * 0.0195,
                                    0.19 + k * 0.00045, LINTEL + 0.551 + (16 - v) * 0.021)))
            for a, b in zip(line, line[1:]):
                along = (b - a).normalized() * 0.0136
                normal = Vector((along.z, 0, -along.x)) * 1.18
                if web:
                    ink.solid([a - along + normal, b + along + normal,
                               b + along - normal, a - along - normal], [(3, 2, 1, 0)])
                else:
                    ink.beam(a - along, b + along, 0.032, 0.029)


def beams(site, web):
    ashlar = site.part("水刷石 · 门额", "granite")
    light = site.part("水刷石 · 粉面", "paleGranite")
    lip = site.part("檐下 · 板枋", "cityBrick")
    for x, width, z in ((0, INNER * 2, LINTEL),
                        *((s * (INNER + OUTER) / 2, OUTER - INNER, LINTEL - DROP) for s in (-1, 1))):
        slab(ashlar, x, 0, width, 0.332, z, z + 2.202)
        slab(lip, x, 0, width - 0.532, 0.371, z + 0.005, z + 0.066)
        slab(lip, x, 0, width - 0.595, 0.409, z + 1.047, z + 1.156)
        slab(lip, x, 0, width - 0.556, 0.349, z + 1.721, z + 1.76)
    slab(light, 0, 0, 6.033, 0.369, LINTEL + 0.07, LINTEL + 1.036)
    raised_inscription(site.part("横额 · 國立武漢大學", "plaqueInk"), "國立武漢大學", 0,
                       -0.184, LINTEL + 0.549, 0.98, 0.000591, 0.013, face_only=web)
    trim = site.part("横额 · 金边", "bronze")
    for sign in (-1, 1):
        trim.box((0, 0.183, LINTEL + 0.548 + 0.432 * sign), (5.993, 0.026, 0.108))
        trim.box((sign * 2.931, 0.185, LINTEL + 0.548), (0.117, 0.027, 0.796))
    seal_letters(site.part("横额 · 文法理工農醫", "ink"), web)


def build(web=False):
    site = Assembly("老校门")
    foundation(site.name, 13.851, 3.49, stone="deck")
    for s in (-1, 1):
        slab(site.part("石坪 · 侧道", "granite"), s * 4.904, 0, 4.027, 3.478, 0.019, 0.112)
    posts(site, web)
    beams(site, web)
    eaves(web)
    return site.finish()
