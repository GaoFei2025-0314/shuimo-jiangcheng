"""起义门 · 中和门城台，门洞向北，南面下接瓮城遗址。

The north and south photographs locate the two very different entrances.
Keep the tower and the surviving masonry from the Tripo study, restoring
the open light well and the lowered south court from the aerial views.
The later arterial-road viaduct and the other spans of the wall are outside
this individual gate study.
"""

from math import cos, pi, sin, sqrt

from courtyard import crest, crest_tips, foundation, pane, repeat, tile_lines
from gardens import Assembly, arcade_body, flight, loft, rails, slab, voussoirs
from mesh import Part, placement
from roofwork import swept, tablet, xieshan
from tower import upright


REFERENCE = (91.68, -90, (0.568, 4.669, -1.167))
DIRECTION = (0.391, -1, 0.259)
SUN = (-0.632, 0.883, -1)
EXPOSURE = -0.123
DETAILS = (
    ("north", "中和门 · 北券与门楼", (0, -7.228, 10.237), (-0.075, -1, 0.014), 35.276),
    ("south", "南垛口 · 天井与瓮城遗址", (0, 3.718, 6.705), (-0.419, 1, 0.502), 60.005),
)

SIGNS = (-1, 1)
GRADE = 0.881
DECK = GRADE + 7.161
FLOOR = GRADE + 7.81
FRONT = 10.947
HALL = -2.726
LOWER = FLOOR + 4.075
UPPER = FLOOR + 7.831


def wall_limits(z):
    """Receding outer wall and its two splayed returns at the central gateway."""
    t = (z - GRADE) / (DECK - GRADE)
    return 3.226 + 0.644 * t, 16.584 - 0.708 * t, 12.277 - 0.496 * t


def masonry(site, web):
    stone = site.part("城垣 · 青砖", "qcSlate")
    for side in SIGNS:
        rings = []
        for z in (GRADE - 0.168, DECK):
            inner, outer, depth = wall_limits(z)
            a, b = sorted((side * inner, side * outer))
            rings.append([(a, -depth, z), (b, -depth, z), (b, depth, z), (a, depth, z)])
        loft(stone, rings)
    # Three vaults with a light well under the rectangular opening behind the tower.
    for y0, y1, spring, opening in ((-FRONT, -8.668, 3.181, 5), (-8.668, 4.262, 2.763, 4.492),
                                     (7.414, FRONT, 2.937, 3.846)):
        arcade_body(stone, 0, 8.001, y0, y1, GRADE - 0.017, GRADE + spring, opening, DECK)
    cheeks = site.part("天井 · 井壁", "shadow")
    sill = site.part("天井 · 压石", "cityBrick")
    for s in SIGNS:
        slab(cheeks, s * 3.119, 5.836, 1.862, 3.163, GRADE - 0.064, GRADE + 2.732)
        slab(sill, s * 3.943, 5.836, 0.479, 3.832, DECK - 0.112, DECK + 0.588)
        slab(sill, 0, 5.838 + 1.766 * s, 7.559, 0.394, DECK - 0.093, DECK + 0.583)
    for x in (-10.03, 10.03):
        for side in SIGNS:
            slab(site.part("城垣 · 线脚", "cityShade"), x, side * 11.795, 12.426, 0.215,
                 DECK - 0.227, DECK - 0.058)
    rail = site.part("城垣 · 压顶", "deck")
    for s in SIGNS:
        for side in SIGNS:
            slab(rail, s * 9.919, side * 11.531, 12.252, 0.836, DECK - 0.05, DECK + 0.142)
        slab(rail, s * 15.598, 0, 0.812, 23.025, DECK - 0.034, DECK + 0.142)
    slab(stone, 15.621, -1.226, 0.46, 4.227, DECK, DECK + 0.637)
    brickwork(site, web)


def brickwork(site, web):
    """Bond the outer faces in relief; clip individual courses to the batter and openings."""
    stone = site.part("砖皮 · 长砖", "qcSlate")
    worn = site.part("砖皮 · 旧砖", "cityShade")
    joints = site.part("砖皮 · 补砌", "cityRoof")
    for j in range(41):
        z0, z1 = GRADE + 0.173 * j, GRADE + 0.173 * j + 0.162
        inside, edge, depth = wall_limits((z0 + z1) / 2)
        for s in SIGNS:
            spring = GRADE + (3.181 if s < 0 else 2.937)
            radius = 2.921 if s < 0 else 2.528
            gap = sqrt(max(0, radius**2 - max(0, z0 - spring) ** 2))
            bands = [(inside, edge, depth), (-edge, -inside, depth)]
            if gap:
                bands += [(gap, inside + 0.024, FRONT), (-inside - 0.024, -gap, FRONT)]
            else:
                bands.append((-inside - 0.023, inside + 0.025, FRONT))
            for a, b, d in bands:
                x = a
                while x + 0.052 < b:
                    stop = min(x + (0.275 if x == a and j % 2 else 0.598 + 0.027 * cos(3.22 * j)), b)
                    patina = sin(1.823 * x + 3.61 * j) * cos(8.458 * x + j * 0.175)
                    part = worn if patina > 0.812 else joints if patina < -0.286 else stone
                    if web:
                        if abs(patina) > 0.737:
                            face = [(u, s * (d + 0.023), z) for u, z in (
                                (x, z0), (stop - 0.016, z0), (stop - 0.016, z1), (x, z1))]
                            part.solid(face, [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)])
                    else:
                        slab(part, (x + stop) / 2, s * (d + 0.009 + 0.011 * patina),
                             stop - x - 0.012, 0.052, z0, z1)
                    x = stop
            if web:
                for k in range(5):
                    pos = 9.173 * cos(j * 0.922 + k * 2.482)
                    face = [(s * (edge + 0.022), pos + dy, z)
                            for dy, z in ((-0.281, z0), (0.281, z0), (0.281, z1), (-0.281, z1))]
                    joints.solid(face, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)])
                continue
            x = -depth
            while x + 0.05 < depth:
                stop = min(depth, x + (0.328 if j % 2 and x == -depth else 0.635))
                part = stone if cos(x * 7.71 + j * 3.051) > -0.59 else joints
                slab(part, s * edge, (x + stop) / 2, 0.063, stop - x - 0.014, z0, z1)
                x = stop


def lintels(site, web):
    for s, r, rise in ((-1, 2.5, 3.181), (1, 1.923, 2.937)):
        arch = Assembly("城门")
        pier = arch.part("石券 · 门枕", "cityRoof")
        course = arch.part("石券 · 砖楣", "cityShade")
        for side in SIGNS:
            slab(pier, side * (r + 0.175), 0, 0.346, 0.213, GRADE, GRADE + rise)
            slab(course, side * (r + 0.178), 0, 0.492, 0.282, GRADE + rise - 0.118, GRADE + rise)
        voussoirs(course, 0, 0, GRADE + rise, r, width=0.331, depth=0.107)
        voussoirs(pier, 0, 0, GRADE + rise, r + 0.33, width=0.186, depth=0.096)
        repeat(arch, [placement((0, s * FRONT, 0), pi if s > 0 else 0)])
        slab(site.part("城垣 · 额石", "cityShade"), 0, s * FRONT,
             7.851, 0.249, DECK - 0.175, DECK + 0.063)
        tablet(site, web, "起義門", (0, -FRONT - 0.213, GRADE + 6.84), 2.274, 0.935,
               side=2 if s > 0 else 0, face="deck", trim="enamelWhite", letters="qcGilt")


def crenels(site, web):
    wall = site.part("女墙 · 城砖", "qcSlate")
    caps = site.part("女墙 · 城垛", "cityRoof")
    for side in SIGNS:
        slab(wall, side * 9.866, -11.559, 11.985, 0.472, DECK, DECK + 0.608)
        slab(wall, side * 9.866, 11.558, 11.989, 0.504, DECK, DECK + 0.369)
        for i in range(3):
            x = side * (5.755 + 4.044 * i)
            slab(caps, x, 11.582, 3.696, 0.481, DECK + 0.346, DECK + 1.013)
        for s in SIGNS:
            slab(wall, side * 3.998, s * 11.178, 0.35, 1.123, DECK, DECK + 0.588)
        slab(wall, side * 15.621, -7.466, 0.46, 8.292, DECK, DECK + 0.627)
        slab(wall, side * 15.621, 6.178, 0.46, 10.612, DECK, DECK + 0.637)
    slab(wall, 0, -10.772, 7.786, 0.344, DECK - 0.111, DECK + 0.534)
    slab(wall, 0, 10.743, 7.787, 0.407, DECK - 0.105, DECK + 0.328)
    for i in (-1, 0, 1):
        slab(caps, i * 3.504, 10.784, 3.126 if i == 0 else 0.499, 0.398,
             DECK + 0.309, DECK + 0.943)
    if not web:
        for i in range(-54, 55):
            x = i * 0.285
            for s in SIGNS:
                v = 11.945 if abs(x) >= 3.817 else FRONT + 0.115
                slab(wall, x, s * v, 0.171, 0.219, DECK - 0.209, DECK - 0.111)

def court(site, web):
    pavement = site.part("甬道 · 旧石板", "granite")
    ashlar = site.part("瓮城 · 墙址", "cityShade")
    tread = site.part("登城 · 石阶", "deck")
    foundation(site.name, 33.269, 25.892, y=-0.349, stone="cityBrick")
    foundation(site.name, 27.262, 16.701, y=20.741, stone="cityBrick")
    slab(pavement, 0, 0, 33.274, 24.621, 0.021, GRADE)
    upright(pavement, 1, [(-15.576, 0.007), (-12.242, 0.021), (-12.242, GRADE),
                          (-15.573, 0.074)], -3.715, 3.715)
    # The excavated enclosure stands below the south doorway.
    for s in SIGNS:
        x = s * 8.217
        slab(ashlar, x, 13.121, 10.736, 1.756, 0.038, GRADE + 0.052)
        slab(ashlar, x, 28.235, 10.751, 1.307, 0.037, 0.681)
        slab(ashlar, s * 13.041, 21.019, 1.084, 15.558, 0.027, 0.852)
        slab(ashlar, s * 2.86, 20.97, 0.24, 14.74, 0.03, 0.328)
        slab(pavement, x, 21.023, 10.415, 14.41, 0.039, 0.111)
        slab(ashlar, x, 16.462, 10.494, 0.577, 0.055, 0.311)
    slab(pavement, 0, 21.735, 5.459, 14.712, 0.017, 0.07)
    south = Part("瓮城 / 出城 · 踏步", "stone")
    flight(south, 0, 0, 5.682, 2.559, 0.032, GRADE, 7)
    south.instance([placement((0, 14.821, 0), pi)])
    if not web:
        for j in range(18):
            slab(tread, 0, 14.921 + j * 0.768, 5.441, 0.743, 0.064, 0.105)
            slab(ashlar, 0, -11.618 + j * 1.311, 3.753, 1.291, GRADE - 0.032, GRADE + 0.011)
        for s in SIGNS:
            rails(ashlar, [(s * 12.563, 16.691, 0.231), (s * 12.563, 27.666, 0.231)],
                  width=0.083, pitch=1.178, levels=(0.119, 0.916))
    # Entrance from the eastern forecourt to the parapet walk.
    foundation(site.name, 3.446, 16.261, x=-18.132, y=-5.932, stone="cityBrick")
    flight(tread, -18.122, -14.009, 3.422, 12.431, 0.037, DECK, 42)
    slab(ashlar, -17.579, 0.285, 4.014, 3.755, 0.026, DECK)
    upright(ashlar, 1, [(-14.025, 0.124), (-14.025, 1.099), (-1.517, DECK + 0.426),
                         (-1.544, DECK - 0.744)], 19.433, 19.846)
    slab(ashlar, -19.582, 0.264, 0.419, 3.72, DECK - 0.116, DECK + 0.481)
    if not web:
        for j in range(15):
            z = 0.257 + j * (DECK - 0.301) / 14
            slab(ashlar, -19.579, -13.781 + j * 0.863, 0.468, 0.271, z - 0.136, z + 0.968)


def guns(web):
    """Stationary replicas on the west walk, with a stone rest under each wheel."""
    exhibit = Assembly("城台")
    iron = exhibit.part("陈列 · 轮廓", "ink")
    carriage = exhibit.part("陈列 · 台座", "glaze")
    stone = exhibit.part("陈列 · 石墩", "granite")
    # The west-walk photograph shows daylight between the spokes. A single
    # crosspiece links the two hubs and carries the sloping exhibit frame.
    hub = .696
    if web:
        slab(iron, 0, 0, 1.31, .184, hub - .092, hub + .092)
    else:
        axis = [(.092 * cos(pi * i / 5), hub + .092 * sin(pi * i / 5)) for i in range(10)]
        upright(iron, 1, axis, -.741, .741)
    for s in SIGNS:
        x = s * .638
        slab(stone, x, 0, .361, 1.137, -.008, .156)
        if web:
            outline = [(.548 * cos(pi * i / 6), hub + .548 * sin(pi * i / 6)) for i in range(12)]
            upright(iron, 1, outline, x - .049, x + .049)
        else:
            n = 28
            profile = ((-.045, .497), (.045, .497), (.045, .548), (-.045, .548))
            points = [(x + dx, r * cos(2 * pi * j / n), hub + r * sin(2 * pi * j / n))
                      for dx, r in profile for j in range(n)]
            faces = []
            for i in range(4):
                a, b = i * n, (i + 1) % 4 * n
                for j in range(n):
                    k = (j + 1) % n
                    faces.append((a + j, b + j, b + k, a + k))
            iron.solid(points, faces)
            for j in range(14):
                a = pi * j / 7
                iron.beam((x, .077 * cos(a), hub + .077 * sin(a)),
                          (x, .507 * cos(a), hub + .507 * sin(a)), .037, .052)
        carriage.beam((s * .233, -.307, .847), (s * .089, 2.118, .208), .147, .187)
    slab(stone, 0, 2.038, .538, .424, -.008, .152)
    slab(iron, 0, -.057, .716, .557, .731, .903)
    slab(iron, 0, -.264, 1.006, .062, .749, 1.255)
    # A closed, faceted silhouette reads clearly even in the map overview.
    sides = 6 if web else 12
    loft(iron, [[(r * cos(2 * pi * i / sides), y, z + r * sin(2 * pi * i / sides)) for i in range(sides)]
                for y, z, r in ((.691, .837, .144), (-.299, .948, .155), (-1.69, 1.102, .102))])
    repeat(exhibit, [placement((12.61, y, DECK), pi / 2) for y in (-4.803, -2.781)])


def lattice(web):
    """Six central leaves, two lights in each side opening of the upper storey."""
    screen = Assembly("门楼")
    glass = screen.part("格扇 · 窗纸", "tvGlass")
    red = screen.part("格扇 · 木框", "qcScreen")
    pane(glass, web, 0, 0, 1, 1, 0.079, 0.084)
    for v in (-0.491, 0.491):
        pane(red, web, v, 0, 0.078, 1.01, 0.155, 0.103)
        pane(red, web, 0, v, 1.06, 0.056, 0.152, 0.111)
    for z in (-0.233, 0.24):
        pane(red, web, 0, z, 1.015, 0.066, 0.134, 0.081)
    if not web:
        for j in range(-3, 4):
            pane(red, False, j * 0.124, 0, 0.027, 0.94, 0.127, 0.082)
    poses = []
    for s in SIGNS:
        a = pi if s > 0 else 0
        for j in range(6):
            x = (j - 2.5) * 0.875
            poses.append(placement((x, HALL + s * 3.609, FLOOR + 1.869), a, (0.874, 1, 2.416)))
            poses.append(placement((x, HALL + s * 3.539, UPPER - 1.956), a, (0.876, 1, 1.186)))
        for side in SIGNS:
            for dx in (-0.239, 0.239):
                poses.append(placement((side * 4.191 + dx, HALL + s * 3.539, UPPER - 1.956),
                                       a, (0.476, 1, 1.185)))
    repeat(screen, poses)


def frame(site, web):
    red = site.part("城楼 · 朱墙", "vermilion")
    posts = site.part("城楼 · 抱柱", "chuLacquer")
    beam = site.part("城楼 · 横枋", "qcScreen")
    slab(site.part("城楼 · 柱台", "cityBrick"), 0, HALL, 15.604, 11.736, DECK - 0.025, FLOOR)
    slab(red, 0, HALL, 10.606, 7.218, FLOOR, LOWER + 1.363)
    slab(red, 0, HALL, 10.656, 7.078, LOWER + 1.291, UPPER + 0.251)
    unit = Assembly("穿斗")
    column = unit.part("周廊 · 红柱", "chuLacquer")
    foot = unit.part("周廊 · 磉石", "paleGranite")
    column.cylinder(0, 0, 0.18, 3.591, 0.142, 8 if web else 16)
    foot.lathe([(0.242, 0), (0.235, 0.171), (0.182, 0.209)], sides=8 if web else 16)
    poses = []
    xline = (-7.274, -5.364, -2.846, 2.846, 5.364, 7.274)
    for s in SIGNS:
        for x in xline:
            poses.append(placement((x, HALL + s * 5.291, FLOOR)))
        for v in (-2.872, 0, 2.872):
            poses.append(placement((s * 7.274, HALL + v, FLOOR)))
        for x in (-5.343, -2.838, 2.838, 5.343):
            slab(posts, x, HALL + s * 3.586, 0.169, 0.247, FLOOR, UPPER - 0.45)
        for v in (-2.99, 2.99):
            slab(posts, s * 5.327, HALL + v, 0.171, 0.174, FLOOR, UPPER - 0.536)
        slab(posts, s * 5.338, HALL, 0.149, 0.146, LOWER, UPPER + 0.41)
        for height, w, d in ((FLOOR + 3.132, 14.755, 10.583), (UPPER - 0.871, 10.884, 7.215)):
            slab(beam, 0, HALL + s * d / 2, w + 0.156, 0.249, height, height + 0.363)
            slab(beam, s * w / 2, HALL, 0.235, d, height - 0.059, height + 0.329)
        for h in (FLOOR + 0.456, LOWER + 1.019, UPPER - 2.649, UPPER - 1.217):
            slab(posts, 0, HALL + s * 3.596, 10.802, 0.178, h, h + 0.1)
            slab(posts, s * 5.331, HALL, 0.166, 7.139, h, h + 0.105)
    repeat(unit, poses)
    lattice(web)

def cornices(web, w, d, height, kick, posts):
    fascia = Assembly("城楼")
    red = fascia.part("出挑 · 檐枋", "oldOchre")
    shadow = fascia.part("出挑 · 暗线", "qcScreen")
    gilding = fascia.part("出挑 · 金线", "bronze")
    slab(red, 0, 0.116, w * 0.887, 0.297, -0.673, -0.174)
    slab(shadow, 0, 0.019, w * 0.895, 0.164, -0.538, -0.491)
    slab(gilding, 0, -0.014, w * 0.884, 0.104, -0.637, -0.596)
    for sign in SIGNS:
        seat = sign * (7.274 if w > 16 else 5.328)
        run = 1.293 if w > 16 else 1.157
        red.beam((seat, run, -0.985), (sign * w * 0.422, 0.138, -0.465), 0.242)
        red.beam((seat, run, -0.553), (sign * w * 0.474, -0.135, 0.527 * kick), 0.256)
        red.beam((seat, run, -0.533), (sign * w * 0.445, 0.034, -0.474), 0.202)
        shadow.beam((sign * w * 0.437, 0.032, -0.485),
                    (sign * w * 0.469, -0.147, 0.443 * kick), 0.173)
    for x in posts:
        red.beam((x, 1.786, -0.974), (x, -0.181, -0.529), 0.217, 0.293)
        slab(gilding, x, -0.208, 0.216, 0.12, -0.625, -0.384)
        if not web:
            shadow.beam((x, 1.715, -1.534), (x, 0.231, -0.577), 0.144)
    if not web:
        for j in range(1, round(w / 0.249)):
            x = w * (j / round(w / 0.249) - 0.5)
            z = -0.227 + kick * (2 * x / w) ** 4
            gilding.box((x, -0.452, z), (0.081, 0.062, 0.094))
    repeat(fascia, [placement((0, HALL + s * (d / 2 - 0.427), height), pi if s > 0 else 0)
                    for s in SIGNS])


def roofs(site, web):
    lower = (18.947, 14.028)
    upper = (14.508, 10.411)
    swept(site, "下重檐", web, 0, HALL, LOWER, lower, (10.401, 6.971), 1.172, 1.292,
          tile="qcSlate", ridge="ink", fascia="qcScreen", soffit="timber", thickness=0.199)
    if web:
        tile_lines("下重檐", 0, HALL, LOWER, lower, (10.401, 6.971), 1.172, 1.292)
    cornices(web, *lower, LOWER, 1.292, (-5.364, -2.846, 2.846, 5.364))
    crest_tips("下重檐", web, 0, HALL, LOWER + 1.388, *lower, 0.719)
    xieshan(site, "上重檐", web, 0, HALL, UPPER, upper, (9.768, 5.09), 2.365, 1.127,
            tile="qcSlate", ridge="ink", fascia="qcScreen", soffit="timber", thickness=0.199)
    if web:
        tile_lines("上重檐", 0, HALL, UPPER, upper, (9.768, 5.09), 2.365 * 0.431, 1.127)
    cornices(web, *upper, UPPER, 1.127, (-2.846, 2.846))
    crest_tips("上重檐", web, 0, HALL, UPPER + 1.204, *upper, 0.616)
    crest("上重檐", web, 0, HALL, UPPER + 2.471, 9.471, 0.992)
    ends = site.part("上重檐 · 朱山花", "vermilion")
    timber = site.part("上重檐 · 博风板", "qcScreen")
    for s in SIGNS:
        x = s * 4.819
        slab(ends, s * 5.196, HALL, 0.28, 6.348, UPPER + 0.124, UPPER + 0.459)
        slab(timber, s * 5.168, HALL, 0.324, 5.866, UPPER + 0.405, UPPER + 0.554)
        upright(ends, 1, [(HALL - 2.541, UPPER + 0.891), (HALL + 2.541, UPPER + 0.891),
                           (HALL, UPPER + 2.316)], -x - 0.043, -x + 0.042)
        slab(timber, x, HALL, 0.203, 0.131, UPPER + 0.851, UPPER + 2.235)
        for other in SIGNS:
            timber.beam((x, HALL + other * 2.516, UPPER + 0.921),
                        (x, HALL, UPPER + 2.292), 0.126)


def build(web=False):
    site = Assembly("起义门")
    court(site, web)
    masonry(site, web)
    lintels(site, web)
    crenels(site, web)
    frame(site, web)
    roofs(site, web)
    guns(web)
    return site.finish()
