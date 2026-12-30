"""磨山樱花园 · 五重塔。

The highest jewel fixes the 31 m datum. Register the Tripo spindle and
five eave lines, then recover square plans using the path view and three
oblique photographs. The scan stretches the rings in depth and fuses
the treads to the platform. The measurements below are visual estimates.
"""

from math import pi

from mathutils import Vector

from courtyard import foundation, pane, repeat
from gardens import Assembly, flight, slab
from mesh import Part, placement
from roofwork import moulding, strip


REFERENCE = (30.959, -90, (0.043, -0.193, 0.041))
DIRECTION = (-0.422, -1, 0.183)
SUN = (0.713, 0.878, -1)
BACKDROP = (0.644, 0.677, 0.668, 1)
EXPOSURE = -0.175
DETAILS = (
    ("gallery", "首层 · 重栱、风铃与石栏", (0.374, -3.651, 3.532), (0.524, -1, 0.157), 12.119),
    ("finial", "相轮 · 九轮与水烟", (0, 0, 24.089), (-0.35, -1, 0.122), 25.873),
)

NAME = "东湖樱花园五重塔"
DARK = "qcScreen"
RED = "chuLacquer"
GREEN = "qcPaint"
SHEET = "patina"
YELLOW = "qcGilt"
BRASS = "bronze"
STONE = "paleGranite"
WHITE = "enamelWhite"
OXIDE = "ink"
SIGNS = (-1, 1)
TURNS = [placement((0, 0, 0), j * pi / 2) for j in range(4)]
UP = Vector((0, 0, 1))

# Floor and eave heights. The wall, gallery and eave are half spans.
TIERS = (
    (1.314, 4.671, 2.892, 4.217, 5.588, 0.462),
    (5.763, 8.158, 2.473, 3.365, 5.375, 0.453),
    (9.267, 11.584, 2.186, 2.977, 5.089, 0.418),
    (12.778, 15.094, 1.828, 2.631, 4.717, 0.449),
    (16.339, 18.921, 1.501, 2.267, 4.479, 0.514),
)
CROWN = 21.703
FENCE = 8.129
TREAD = 0.295


def court(site, face, web):
    foundation(NAME, 16.577, 16.577, stone="wtStone")
    base = site.part("石坪 · 勒脚", STONE)
    vents = face.part("石坪 · 通风百叶", "tvGlass")
    trim = face.part("石坪 · 横枋与踏步", STONE)
    rails = face.part("石坪 · 白石栏杆", "tvWhite")
    fence = face.part("白栅 · 立柱", WHITE)
    post = face.part("白栅 · 地栿", STONE)
    z, _, _, r, _, _ = TIERS[0]
    slab(base, 0, 0, 2 * r - 0.266, 2 * r - 0.266, 0.028, z - 0.117)
    slab(base, 0, 0, 2 * r, 2 * r, z - 0.183, z)
    end = r + 8 * TREAD
    slab(trim, 0, -(FENCE + end) / 2, 2.375, FENCE - end + 0.081, 0.034, 0.069)
    flight(trim, 0, -end, 1.925, 8 * TREAD + 0.096, 0.058, z - 0.015, 8)
    for s in SIGNS:
        pane(vents, web, 2.581 * s, 0.654, 2.664, 0.897, r - 0.12, 0.063)
        for t in (0.498, 0.781):
            slab(trim, 2.581 * s, 0.101 - r, 2.685, 0.075, t, t + 0.096)
        slab(trim, 2.602 * s, 0.069 - r, 0.167, 0.142, 0.12, z - 0.106)
        for dz in (0.307, 0.702):
            rails.beam((s, 0.131 - end, dz + 0.179), (s, 0.061 - r, z + dz), 0.072)
            rails.box((2.526 * s, 0.115 - r, z + dz), (3.132, 0.083, 0.074))
        for depth, bottom in ((end - 0.136, 0.053), (r - 0.115, 1.028)):
            slab(rails, s, -depth, 0.14, 0.148, bottom, bottom + 1.084)
        slab(rails, 2.513 * s, 0.115 - r, 0.103, 0.109, z, z + 0.784)
    slab(rails, 0.115 - r, 0.115 - r, 0.158, 0.158, z, z + 0.982)
    slab(post, 0, -FENCE, 2 * FENCE, 0.141, 0.033, 0.119)
    for level in (0.271, 0.935):
        slab(fence, 0, -FENCE, FENCE * 2, 0.086, level, level + 0.094)
    for j in range(-5, 5):
        slab(fence, j * FENCE / 5, -FENCE, 0.139, 0.142, 0.041, 1.283)
    if not web:
        for i in range(-45, 45):
            if i % 9:
                slab(fence, i * FENCE / 45, -FENCE - 0.064, 0.093, 0.051, 0.093, 1.137)
                fence.lathe(((0.048, 1.126), (0, 1.196)), center=(i * FENCE / 45, -FENCE - 0.064, 0), sides=4)


def joinery(site, face, web, i):
    floor, eave, r, b, _, _ = TIERS[i]
    lintel = eave - (0.938 if i == 0 else 0.801)
    wall = site.part("塔身 · 灰白墙板", WHITE)
    beam = face.part("塔身 · 柱枋", RED)
    doors = face.part("塔身 · 门扇", RED)
    sash = face.part("塔身 · 青棂", GREEN)
    cornice = site.part("塔身 · 过梁", DARK)
    slab(wall, 0, 0, 2 * r, 2 * r, floor - 0.026, lintel)
    ceiling = eave + 1.638 if i == 4 else TIERS[i + 1][0] - 0.141
    slab(cornice, 0, 0, 2 * r + 0.196, 2 * r + 0.196, lintel - 0.012, ceiling)
    bay = 2 * r / 3
    for j in (-1.5, -0.5, 0.5):
        slab(beam, j * bay, -r, 0.172, 0.191, floor, lintel + 0.14)
    pane(doors, web, 0, (floor + lintel) / 2, bay - 0.181, lintel - floor, r + 0.058, 0.104)
    pane(beam, web, 0, lintel, 2 * r + 0.253, 0.195, r + 0.151, 0.272)
    sill = floor + (lintel - floor) * 0.533
    for sign in SIGNS:
        x = sign * bay
        pane(sash, web, x, (sill + lintel) / 2, bay - 0.156, lintel - sill, r + 0.027, 0.075)
        pane(beam, web, x, sill, bay, 0.118, r + 0.119, 0.19)
        if not web:
            for j in range(1, 8):
                xj = x + (bay - 0.191) * (j / 8 - 0.5)
                pane(beam, False, xj, (sill + lintel) / 2, 0.018, lintel - sill, r + 0.066, 0.053)
    if i == 0:
        for j in range(5):
            for sign in SIGNS:
                pane(sash, web, sign * 0.413, floor + 0.254 + j * 0.452, 0.631, 0.295, r + 0.077, 0.042)
        for j in (-0.5, 0, 0.5):
            slab(beam, j * 1.574, -r - 0.095, 0.057, 0.059, floor, lintel)
    if not web:
        jamb = face.part("塔身 · 门缝", DARK)
        for x in (-bay * 0.418, 0, bay * 0.418):
            slab(jamb, x, -r - 0.061, 0.021, 0.019, floor, lintel)
    if i > 0:
        deck = site.part("回廊 · 出挑", WHITE)
        rails = face.part("回廊 · 朱栏", RED)
        slab(deck, 0, 0, b * 2, b * 2, floor - 0.176, floor)
        for height in (0, 0.221, 0.442):
            slab(rails, 0, 0.076 - b, 2 * b, 0.081, floor + height - 0.017, floor + height + 0.062)
        for j in range(-2, 2):
            slab(rails, j * (b - 0.076) / 2, 0.076 - b, 0.103, 0.109, floor - 0.063, floor + 0.571)

def brackets(web):
    """Short stacked arms, painted cross beams and gilt ends below all twenty corners."""
    unit = Assembly(NAME)
    arms = unit.part("檐下 · 叠栱", DARK)
    paint = unit.part("檐下 · 青承枋", GREEN)
    leaf = unit.part("檐下 · 金端", BRASS)
    if web:
        slab(arms, 0, -0.426, 0.273, 1.084, 0.114, 0.451)
        slab(paint, 0, -0.781, 0.629, 0.328, 0.427, 0.648)
    else:
        for j in range(3):
            y = -0.354 * (j + 1)
            z = j * 0.208
            slab(arms, 0, y + 0.231, 0.152, 0.784, z, z + 0.139)
            slab(paint, 0, y, 0.68 + 0.058 * j, 0.147, z + 0.127, z + 0.227)
            slab(leaf, 0, y - 0.167, 0.134, 0.034, z + 0.021, z + 0.12)
            for s in SIGNS:
                slab(arms, s * 0.249, y, 0.126, 0.218, z + 0.201, z + 0.313)
    poses = []
    for i, (_, eave, r, _, _, _) in enumerate(TIERS):
        span = 1.257 if i else 1.476
        for q in TURNS:
            for x in (-r, -r / 3, r / 3, r):
                poses.append(q @ placement((x, -r + 0.047, eave - span * 0.522), 0, (0.748, span, span * 0.682)))
            poses.append(q @ placement((r, -r, eave - span * 0.501), pi / 4, (0.776, span * 1.57, span * 0.719)))
    repeat(unit, poses)


def canopy(face, web, i):
    """One quarter of a roof. Vertical gold rolls surround the horizontal teal sheets."""
    _, eave, wall, _, span, kick = TIERS[i]
    gold = face.part("塔檐 · 鎏金筒瓦", BRASS)
    ribs = face.part("塔檐 · 金脊", YELLOW)
    skin = face.part("塔檐 · 屋面", SHEET)
    fascia = face.part("塔檐 · 檐口", DARK)
    soffit = face.part("塔檐 · 檐底", "timber")
    timber = face.part("塔檐 · 连檐", RED)
    top = i == 4
    if top:
        throat, end = 0.374, CROWN
    else:
        throat, end = TIERS[i + 1][3] - 0.12, TIERS[i + 1][0] - 0.068
    transition = 1 if top else 0.724 / (span - throat)
    nx = 8 if web else 28
    samples = [j * 2 / nx - 1 for j in range(nx + 1)]
    steps = (0, transition * 0.5, transition) if not top else (0, 0.23, 0.51, 0.76, 1)
    if not web:
        steps = tuple(j * transition / (13 if top else 4) for j in range(14 if top else 5))
    if not top:
        n = 3 if web else 8
        steps += tuple(transition + (1 - transition) * j / n for j in range(1, n + 1))

    def radius(t):
        return span - t * (span - throat)

    def point(u, t):
        r = radius(t)
        curl = kick * abs(u) ** 3.364 * (1 - t) ** 2.14
        amount = (0.651 if top else 0.458)
        z = eave + (end - eave) * (amount + (1 - amount) * t) * t + curl
        return Vector((u * r, -r, z))

    outer = [[point(u, t) for u in samples] for t in steps]
    under = [[p - UP * 0.176 for p in row] for row in outer]
    if top:
        strip(gold, outer)
    else:
        rim = steps.index(transition)
        strip(gold, outer[:rim + 1])
        strip(skin, outer[rim:])
    strip(soffit, under, True)
    strip(fascia, [under[0], outer[0]])
    strip(fascia, [outer[-1], under[-1]])
    moulding(ribs, [row[0] for row in outer], 0.157, 0.118)
    moulding(ribs, outer[0], 0.103, 0.076)
    moulding(timber, [p - UP * 0.149 for p in outer[0]], 0.115, 0.12)
    corner = under[0][0]
    fascia.beam(corner + Vector((0, 0, -0.057)), Vector((-wall, -wall, eave - 0.198)), 0.171, 0.198)
    # The purlin meets the bracket steps and the actual tile underside.
    radius_at_arm = wall + (1.136 if i else 1.341)
    t = (span - radius_at_arm) / (span - throat)
    slab(fascia, 0, -radius_at_arm, radius_at_arm * 2 - 0.209, 0.192,
         eave - 0.159, point(0, t).z - 0.102)
    if web:
        return
    rafters = face.part("塔檐 · 椽子", DARK)
    tips = face.part("塔檐 · 椽头", WHITE)
    n = round(span / 0.221)
    for col in range(1 - n, n):
        x = col * span / n
        end_t = min(transition, (span - abs(x)) / (span - throat))
        count = 7 if top else 3
        roll = [point(x / radius(t), t) + UP * 0.007 for t in (j * end_t / count for j in range(count + 1))]
        moulding(ribs, roll, 0.088, 0.045)
    if not top:
        for j in range(7):
            t = transition + (1 - transition) * j / 7
            seam = [point(u, t) + UP * 0.013 for u in samples]
            moulding(skin, seam, 0.052, 0.036)
    for j in range(1 - 2 * n, 2 * n):
        x = span * j / (2 * n)
        u = j / (2 * n)
        t = min(1, (span - max(abs(x), wall)) / (span - throat)) * 0.94
        a = point(u, 0) - Vector((0, -0.058, 0.201))
        b = point(x / radius(t), t) - UP * 0.195
        rafters.beam(a, b, 0.069, 0.093)
        tips.box(a, (0.066, 0.046, 0.083))


def bells(web):
    unit = Assembly(NAME)
    shell = unit.part("风铃 · 铜铎", BRASS)
    loop = unit.part("风铃 · 吊环", DARK)
    if web:
        shell.lathe(((0.112, 0), (0.064, 0.172), (0, 0.311)), sides=6)
        loop.cylinder(0, 0, 0.223, 0.448, 0.031, 4)
    else:
        shell.lathe(((0.119, 0), (0.121, 0.032), (0.082, 0.073), (0.073, 0.227), (0.042, 0.261),
                     (0.036, 0.31)), sides=14, cap_bottom=False)
        loop.lathe(((0, -0.101), (0.037, -0.083), (0.041, -0.035), (0.021, 0),
                    (0.016, 0.451)), sides=8)
    poses = []
    for _, eave, _, _, span, kick in TIERS:
        p = placement((0.139 - span, 0.139 - span, eave + kick - 0.662))
        poses.extend(q @ p for q in TURNS)
    repeat(unit, poses)

def finial(site, web):
    """Square seat, inverted bowl, nine bronze rings, pierced fins and upper jewel."""
    shaft = site.part("相轮 · 刹杆", OXIDE)
    lotus = site.part("相轮 · 九轮", "tvScreen")
    gold = site.part("相轮 · 金边", BRASS)
    plate = site.part("相轮 · 水烟", STONE)
    slab(shaft, 0, 0, 1.018, 1.018, CROWN - 0.146, CROWN + 0.375)
    slab(lotus, 0, 0, 1.146, 1.146, CROWN + 0.302, CROWN + 0.404)
    n = 8 if web else 28
    shaft.lathe(((0.353, 22.05), (0.354, 22.342), (0.269, 22.473), (0.232, 22.637),
                 (0.427, 22.888), (0.312, 23.016), (0.186, 23.152), (0.084, 28.939),
                 (0.181, 29.291), (0.246, 29.436), (0.229, 29.646), (0.116, 29.738),
                 (0.078, 30.043), (0.203, 30.252), (0.169, 30.389), (0.03, 30.622), (0, 31)), sides=n)
    for j in range(9):
        z = 23.291 + (0.561 - 0.006 * j) * j
        r = 0.411 - j * 0.017
        if web:
            lotus.lathe(((0.143, z - 0.132), (r, z), (0.182, z + 0.101)), sides=n)
        else:
            lotus.lathe(((0.143, z - 0.177), (r * 0.71, z - 0.111), (r, z - 0.01),
                         (r, z + 0.026), (0.187, z + 0.065), (0.144, z + 0.197)), sides=n)
            gold.cylinder(0, 0, z - 0.006, z + 0.018, r + 0.006, n)
    for s in SIGNS:
        slab(plate, s * 0.202, 0, 0.083, 0.085, 27.352, 29.359)
        slab(plate, 0, s * 0.202, 0.085, 0.083, 27.352, 29.359)
        if not web:
            for j in range(9):
                z = 27.439 + j * 0.227
                gold.beam((s * 0.108, 0, z), (s * 0.296, 0, z + 0.091), 0.043)
                gold.beam((0, s * 0.108, z), (0, s * 0.296, z + 0.091), 0.043)
    if not web:
        for z, r in ((22.313, 0.369), (22.811, 0.394), (27.448, 0.157), (29.592, 0.251)):
            gold.cylinder(0, 0, z, z + 0.049, r, n)


def build(web=False):
    site, face = Assembly(NAME), Assembly(NAME)
    court(site, face, web)
    for i in range(5):
        joinery(site, face, web, i)
        canopy(face, web, i)
    repeat(face, TURNS)
    brackets(web)
    bells(web)
    finial(site, web)
    return site.finish()
