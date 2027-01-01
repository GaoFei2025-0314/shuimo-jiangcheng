"""武汉大学老图书馆 · 三间门廊、工字形书库与八角歇山顶。

The 1933 south elevation sets the ridge heights relative to the 39.6 m
entrance range. The north range projects past both ends in the plan
(OSM 103753737). Tripo captured the entrance wings and the two hips at
each clipped corner but mirrored the porch onto the north elevation.
"""

from math import atan2, cos, pi, sin

from mathutils import Vector

from courtyard import brackets, casements, opening, repeat
from gardens import Assembly, elevation_prism, flight, rails, slab
from mesh import Part, placement
from roofwork import gable_roof, moulding, strip, swept, xieshan


REFERENCE = (46.7, -90, (0.51, -0.14, -2.32))
DIRECTION = (-0.511, -1, 0.382)
BACKDROP = (0.692, 0.656, 0.588, 1)
SUN = (0.72, 0.84, -1)
EXPOSURE = -0.256
DETAILS = (
    ("porch", "南立面 · 并柱与回纹窗", (-5.31, -17.9, 7.6), (-0.284, -1, 0.107), 33.7),
    ("lantern", "八角天窗 · 绿瓦歇山", (0, 0, 22.69), (-0.98, -1, 0.318), 35.5),
)
SIGNS = (-1, 1)
WINGS = 15.38
EAVE = 9.95
STONE_ROOF = dict(tile="patina", ridge="wtStone", fascia="wtStone", soffit="stone")


def ridge(site, name, web, z, length, *, x=0, y=0):
    """Stone crest with square end stops and a recessed central strip."""
    crest = site.part(name + " · 正脊", "wtStone")
    slab(crest, x, y, length, 0.35, z, z + 0.55)
    slab(site.part(name + " · 压顶", "granite"), x, y, length + 0.09, 0.43, z + 0.5, z + 0.625)
    for sign in SIGNS:
        tip = x + sign * length / 2
        slab(crest, tip, y, 0.42, 0.535, z - 0.235, z + 0.815)
        if not web:
            slab(crest, tip - sign * 0.49, y, 0.47, 0.41, z + 0.46, z + 0.728)
            for side in SIGNS:
                slab(site.part(name + " · 如意纹", "stone"), tip, y + side * 0.278,
                     0.236, 0.04, z + 0.012, z + 0.603)


def gable_lights(name, web, x, y, z, width, height, poses=None):
    tympanum = Assembly(name)
    dark = tympanum.part("山面 · 三角通风窗", "deepGlass")
    bars = tympanum.part("山面 · 方格", "stone")
    a = width / 2
    elevation_prism(dark, [(-a, 0), (a, 0), (0, height)], -0.05, 0.02)
    count = 4 if web else 7
    for i in range(1 - count, count):
        slab(bars, a * i / count, -0.083, 0.091, 0.091, 0, height * (1 - abs(i) / count))
    for j in range(count):
        bars.box((0, -0.075, height * j / count), (width * (1 - j / count), 0.095, 0.09))
    for sign in SIGNS:
        bars.beam((a * sign, -0.08, 0), (0, -0.08, height), 0.141)
    ends = [placement((s * x, y, z), s * pi / 2) for s in SIGNS]
    repeat(tympanum, [p @ q for p in poses for q in ends] if poses else ends)


def library_roof(site, name, web, eave, span, throat, rise, kick, seat, bearing):
    """Match the masonry head to the underside of the curved eaves, including the corner lift."""
    base = eave + rise * 0.431
    swept(site, name, web, 0, 0, eave, span, throat, base - eave, kick,
          thickness=0.239, **STONE_ROOF, wall_plate=(seat, bearing, eave - 0.181))
    gable_roof(site, name, web, 0, 0, base, *throat, eave + rise - base, thickness=0.235,
               ridge="wtStone", gable="paleGranite", turn=kick * 0.121)


def fretwork(name, poses):
    fret = Part(name + " / 回纹 · 曲尺", "wtStone")
    line = [(-0.243, 0.069), (0.18, 0.069), (0.18, -0.084), (-0.16, -0.084),
            (-0.16, -0.017), (0.081, -0.017)]
    for (x1, z1), (x2, z2) in zip(line, line[1:]):
        fret.beam((x1, -0.207, z1), (x2, -0.207, z2), 0.035)
    fret.instance(poses)


def tracery(poses):
    """Diamond grilles end against the narrow margin lights of the lower sash."""
    lattice = Part("端厅 / 金属花窗 · 菱格", "wtSash")
    # Seat each diagonal inside the margin bars of the unit sash. Their inside
    # edges are at ±0.376 and ±0.4165, and the grille stands clear of the glass.
    half_width, half_height = 0.38, 0.42
    for index in range(-7, 8):
        z = index * 0.083
        xa = max(-half_width, (-half_height - z) * 1.5)
        xb = min(half_width, (half_height - z) * 1.5)
        if xa >= xb:
            continue
        for sign in SIGNS:
            lattice.beam((xa * sign, -0.082, z + xa / 1.5), (xb * sign, -0.082, z + xb / 1.5), 0.008)
    lattice.instance(poses)


def octagon(radius, cut):
    a = radius - cut
    return [(-a, -radius), (a, -radius), (radius, -a), (radius, a),
            (a, radius), (-a, radius), (-radius, a), (-radius, -a)]


def lantern_roof(site, web):
    """The four long hips taper to the two gable ends. The short ones turn up at both tips."""
    outer = octagon(12.3, 5.12)
    inner = octagon(3.897, 0.098)
    tile = site.part("八角顶 · 碧瓦", "patina")
    soffit = site.part("八角顶 · 檐口", "stone")
    cap = site.part("八角顶 · 垂脊", "wtStone")
    steps = (0, 0.38, 0.72, 1) if web else tuple(i / 11 for i in range(12))
    cols = (-1, -0.66, 0, 0.66, 1) if web else tuple(i / 12 for i in range(-12, 13))
    for i in range(8):
        a, b = (Vector((*outer[j], 22.26)) for j in (i, (i + 1) % 8))
        c, d = (Vector((*inner[j], 26.24)) for j in (i, (i + 1) % 8))
        run = (b - a).length
        taper = 1 - (d - c).length / run

        def point(u, t):
            pos = a.lerp(b, (u + 1) / 2).lerp(c.lerp(d, (u + 1) / 2), t)
            pos.z += 0.84 * u**4 * (1 - t)**3 - 2.48 * t * (1 - t)
            return pos

        top = [[point(u, t) for u in cols] for t in steps]
        low = [[p - Vector((0, 0, 0.219)) for p in row] for row in top]
        strip(tile, top)
        strip(soffit, low, True)
        strip(soffit, [low[0], top[0]])
        rim = low[1 if web else 4]
        strip(soffit, [[Vector((p.x, p.y, 22.167)) for p in rim], rim])
        hip = [row[0] for row in top]
        moulding(cap, hip, 0.294, 0.295)
        cap.beam(hip[0], hip[0] + Vector((a.x * 0.012, a.y * 0.012, 0.45)), 0.215)
        if not web:
            n = round(run / 0.483)
            rolls = site.part("八角顶 · 筒瓦", "patina")
            for j in range(1 - n, n):
                u = j / n
                end = min(1, (1 - abs(u)) / taper)
                path = [point(u / (1 - t * taper), t) for t in (step * end for step in steps)]
                moulding(rolls, path, 0.12, 0.082)
                soffit.beam(path[0] - Vector((0, 0, 0.239)), path[3] - Vector((0, 0, 0.239)), 0.136)
    gable_roof(site, "八角顶", web, 0, 0, 26.23, 7.99, 7.85, 3.54,
               thickness=0.198, ridge="wtStone", gable="stone", turn=0.124)
    gable_lights("八角顶", web, 3.93, 0, 26.276, 6.57, 3.021)
    ridge(site, "八角顶", web, 29.745, 8.067)
    finial = site.part("八角顶 · 叠环脊饰", "qcSlate")
    profile = [(0.267, 30.23), (0.213, 30.63)]
    for j in range(7):
        z = 30.66 + j * 0.163
        profile.extend([(0.321, z), (0.323, z + 0.069), (0.257, z + 0.124)])
    finial.lathe(profile + [(0.302, 31.874), (0.22, 32.016)], sides=10 if web else 20)


def lantern(site, web):
    body = site.part("采光层 · 切角鼓座", "stone")
    band = site.part("采光层 · 石线", "paleGranite")
    body.prism(octagon(9.79, 3.69), 9.79, 18.45)
    body.prism(octagon(9.466, 3.51), 18.42, 22.288)
    for z, r, h in ((15.47, 9.94, 0.135), (18.14, 10, 0.19), (18.39, 9.84, 0.236), (19.29, 9.68, 0.168),
                    (20.54, 9.74, 0.15), (21.148, 9.78, 0.136), (21.98, 10.21, 0.32)):
        band.prism(octagon(r, 3.59), z, z + h)
    glass, brackets_at, vents = [], [], []
    facets = octagon(9.466, 3.51)
    for i, start in enumerate(facets):
        a, b = Vector(start), Vector(facets[(i + 1) % 8])
        angle = atan2(b.y - a.y, b.x - a.x)
        span = (b - a).length
        n = 2 if i % 2 else 5
        for j in range(n):
            x, y = a.lerp(b, (j + 0.5) / n)
            glass.append(opening(x, y, 20.005, span / n - 0.579, 1.091, angle))
            brackets_at.append(placement((x, y, 21.206), angle))
            if i % 2 == 0 and 0 < j < n - 1:
                vents.append(opening(x + 0.33 * sin(angle), y - 0.33 * cos(angle), 16.997,
                                     span / n - 0.431, 0.405, angle))
            x, y = a.lerp(b, j / n)
            band.box((x, y, 20.313), (0.414, 0.465, 1.82), angle)
            brackets_at.append(placement((x, y, 21.206), angle))
        x, y = a.lerp(b, 0.5)
        body.box((x, y, 20.915), (span, 0.401, 0.51), angle)
    casements("采光层", web, glass, columns=3, rows=2, sill=None)
    casements("鼓座风口", web, vents, columns=7, rows=1, sill=None)
    casements("北向天窗", web, [opening(i * 2.119, 9.791, 13.156, 1.818, 0.749, pi)
                               for i in range(-2, 3)], columns=4, rows=2, sill=None)
    brackets("采光层", web, brackets_at, 1.126, "wtStone")
    lantern_roof(site, web)


def southern_wings(site, web):
    end = Assembly("南楼端厅")
    wall = end.part("端厅 · 墙身", "stone")
    plinth = end.part("端厅 · 石台", "paleGranite")
    slab(plinth, 0, 0, 9.153, 14.375, 0, 2.03)
    slab(wall, 0, 0, 8.974, 14.061, 2, 9.884)
    for z, height, w in ((0.141, 0.365, 9.384), (1.526, 0.162, 9.25), (1.862, 0.21, 9.357),
                         (8.692, 0.21, 9.192), (9.427, 0.27, 9.502)):
        slab(plinth, 0, 0, w, 14.36 + (w - 9.15), z, z + height)
    repeat(end, [placement((WINGS * s, -12, 0)) for s in SIGNS])
    roof = Assembly("南楼端厅")
    library_roof(roof, "抱厦", web, EAVE, (17.94, 12.412), (11.95, 7.54),
                 4.928, 1.012, roof.part("檐墙", "wtStone"), 0.698)
    ridge(roof, "抱厦", web, 14.796, 12.064)
    poses = [placement((WINGS * s, -12, 0), pi / 2) for s in SIGNS]
    gable_lights("抱厦", web, 5.854, 0, 12.144, 6.191, 2.338, poses)
    repeat(roof, poses)
    trim = site.part("端厅 · 横枋", "paleGranite")
    posts, brackets_at = [], []
    glass, transoms, upper, frieze = [], [], [], []
    for sign in SIGNS:
        faces = ((WINGS * sign, -19.03, 0, 3, 1.624), (19.862 * sign, -12, sign * pi / 2, 5, 1.747))
        for x, y, angle, count, pitch in faces:
            for i in range(count):
                offset = (i - (count - 1) * 0.5) * pitch
                px, py = x + cos(angle) * offset, y + sin(angle) * offset
                glass.append(opening(px, py, 4.127, pitch - 0.134, 2.718, angle))
                transoms.append(opening(px, py, 6.414, pitch - 0.136, 1.349, angle))
                upper.append(opening(px, py, 8.175, pitch - 0.119, 0.623, angle))
            for z, h in ((2.592, 0.195), (5.621, 0.213), (7.471, 0.421), (8.681, 0.246)):
                trim.box((x, y, z), (count * pitch + 0.21, 0.381, h), angle)
            n = round(count * pitch * 2.03)
            for i in range(n):
                u = (i - (n - 1) / 2) * 0.487
                frieze.append(placement((x + cos(angle) * u, y + sin(angle) * u, 5.621), angle))
            for side in SIGNS:
                for offset in (count * pitch / 2 + 0.465, count * pitch / 2 + 1.577):
                    posts.append(placement((x + cos(angle) * offset * side, y + sin(angle) * offset * side, 0), angle))
            for i in range(-count, count + 1):
                brackets_at.append(placement((x + cos(angle) * i * 1.215, y + sin(angle) * i * 1.215, 8.782), angle))
    casements("端厅长窗", web, glass, columns=1, rows=1, margin=True, frame="paleGranite", sill=None)
    casements("端厅横披", web, transoms, columns=2, rows=2, margin=True, sill=None)
    casements("端厅高窗", web, upper, columns=3, rows=1, sill=None, glass="jhWindow")
    brackets("端厅", web, brackets_at, 1.13, "wtStone")
    if not web:
        tracery(glass)
        fretwork("端厅", frieze)
    return posts


def entrance(site, web, posts):
    podium = site.part("门廊 · 台阶", "granite")
    wall = site.part("门廊 · 墙身", "stone")
    beam = site.part("门廊 · 额枋", "paleGranite")
    slab(podium, 0, -12.061, 22.33, 14.128, 0, 2.044)
    slab(wall, 0, -10.323, 22.237, 10.436, 2, 10.859)
    slab(wall, 0, -17.022, 22.218, 4.079, 7.299, 10.305)
    for z, d, h in ((7.214, 0.485, 0.289), (7.79, 0.308, 0.126), (8.659, 0.459, 0.28)):
        slab(beam, 0, -19.049, 22.508, d, z, z + h)
    flight(podium, 0, -23.36, 20.4, 4.24, 0.027, 2.044, 12)
    for s in SIGNS:
        podium.beam((s * 10.386, -23.249, 0.329), (s * 10.386, -19.152, 2.241), 0.494, 0.571)
        slab(podium, s * 10.367, -23.185, 0.728, 0.699, 0.028, 0.602)
        for x in (3.366, 4.627):
            posts.append(placement((s * x, -18.93, 0)))
    pier = Assembly("南立面")
    pier.part("并柱 · 方柱", "stone").box((0, -0.043, 5.689), (0.575, 0.644, 7.411))
    plinth = pier.part("并柱 · 柱础", "paleGranite")
    for z, w, h in ((2.007, 0.793, 0.199), (2.206, 0.657, 0.288), (2.493, 0.703, 0.095),
                   (7.518, 0.669, 0.202), (8.602, 0.713, 0.266), (9.085, 0.743, 0.204)):
        slab(plinth, 0, -0.043, w, w, z, z + h)
    if not web:
        for z in (7.462, 8.76):
            plinth.box((0, -0.404, z), (0.229, 0.134, 0.207))
    repeat(pier, posts)
    for x in (-7.769, 0, 7.769):
        for s in SIGNS:
            beam.beam((x + s * 3.285, -19.002, 6.39), (x + s * 2.306, -19.002, 7.301), 0.317, 0.31)
            beam.box((x + s * 1.72, -15.652, 4.167), (0.269, 0.435, 4.31))
        beam.box((x, -15.651, 6.244), (3.816, 0.455, 0.307))
    casements("门廊门扇", web, [opening(x + dx, -15.542, 4.062, 1.469, 3.961)
                             for x in (-7.769, 0, 7.769) for dx in (-0.77, 0.77)],
              frame="wtSash", columns=2, rows=4, margin=True, sill=None)
    casements("门廊横披", web, [opening(x + dx, -19.066, 8.187, 1.547, 0.632)
                             for x in (-7.769, 0, 7.769) for dx in (-1.732, 0, 1.732)],
              columns=2, rows=1, margin=True, sill=None)
    brackets("南门廊", web, [placement((1.225 * j, -19.094, 8.811)) for j in range(-8, 9)], 1.121, "wtStone")
    gable_roof(site, "南门廊", web, 0, -12, 9.93, 30.834, 16.992, 4.826,
               turn=0.035, thickness=0.219, gable="stone", ridge="wtStone")
    ridge(site, "南门廊", web, 14.717, 30.776)
    beam.box((0, -20.417, 9.726), (20.228, 0.173, 0.152))
    if not web:
        tail = Part("南楼 / 檐口 · 椽头", "wtStone")
        tail.beam((0, -20.559, 9.649), (0, -19.053, 10.291), 0.136)
        tail.instance([placement((0.247 * i, 0, 0)) for i in range(-41, 42)])
        fretwork("南门廊", [placement((x + i * 0.488, -19.064, 7.359))
                            for x in (-7.769, 0, 7.769) for i in range(-5, 6)])


def reading_room(site, web):
    wall = site.part("阅览室 · 墙面", "stone")
    ashlar = site.part("阅览室 · 台座", "granite")
    belt = site.part("阅览室 · 线脚", "paleGranite")
    slab(ashlar, 0, 0, 27.467, 16.24, 0, 2.05)
    slab(wall, 0, 0, 27.174, 16.059, 2.016, 15.566)
    slab(belt, 0, 0, 27.486, 16.41, 15.336, 15.648)
    for s in SIGNS:
        y = s * 7.93
        slab(wall, 0, y, 27.001, 0.371, 15.588, 16.305)
        slab(belt, 0, y, 27.194, 0.42, 16.301, 16.478)
        rails(belt, [(12.876 * s, -7.59, 15.612), (12.876 * s, 7.59, 15.612)], height=1.018,
              pitch=2.926 if web else 1.45)
        for y in (-6.332, 6.332):
            x = 12.405 * s
            slab(wall, x, y, 1.092, 1.054, 15.46, 17.416)
            slab(belt, x, y, 1.424, 1.424, 16.654, 16.918)
            ashlar.lathe([(0.63, 17.148), (0.446, 17.393), (0.446, 18.101), (0.604, 18.243),
                          (0.604, 18.377), (0.487, 18.486)], (x, y, 0), sides=8)
    side_glass = []
    for s in SIGNS:
        for i in range(-2, 3):
            for row in range(5):
                side_glass.append(opening(13.586 * s, 1.536 * i, 2.998 + row * 1.769,
                                          1.387, 1.596, s * pi / 2))
        for y in (-4.011, 4.011):
            slab(belt, 13.587 * s, y, 0.464, 0.285, 2.105, 11.136)
        slab(belt, 13.587 * s, 0, 0.49, 8.331, 10.931, 11.262)
        for i in range(-1, 2):
            slab(wall, 13.581 * s, 1.981 * i, 0.279, 1.729, 13.137, 13.936)
        slab(ashlar, 14.736 * s, 0, 2.537, 7.676, 0, 2.068)
        for i in range(10):
            slab(ashlar, s * (16.126 + i * 0.36), 0, 0.366, 4.472, 0, 2.067 - i * 0.198)
        for y in (-2.287, 2.287):
            belt.beam((16.106 * s, y, 2.104), (19.493 * s, y, 0.321), 0.27, 0.315)
    casements("侧门高窗", web, side_glass, sill=None)
    casements("阅览室风口", web, [opening(13.72 * s, 1.981 * i, 13.559, 1.581, 0.421, s * pi / 2)
                              for s in SIGNS for i in range(-1, 2)], rows=1, columns=7, sill=None)


def stacks(site, web):
    """Both projecting stack rooms have three courses of tall lights above the half-basement."""
    ashlar = site.part("北书库 · 基座", "granite")
    body = site.part("北书库 · 墙体", "stone")
    belt = site.part("北书库 · 楣带", "paleGranite")
    high, vents = [], []
    for s in SIGNS:
        x = 18.013 * s
        slab(ashlar, x, 11.633, 17.108, 14.902, 0, 2.096)
        slab(body, x, 11.633, 16.838, 14.699, 2.013, 9.937)
        for z, h in ((1.928, 0.233), (8.919, 0.284), (9.511, 0.343)):
            slab(belt, x, 11.633, 17.202, 15.105, z, z + h)
        for y in (4.274, 18.989):
            for i in range(-3, 4):
                dx = 1.473 * i
                angle = 0 if y < 10 else pi
                vents.append(opening(x + dx, y + (-0.11 if y < 10 else 0.11), 0.927, 0.941, 0.974, angle))
                for j in range(3):
                    high.append(opening(x + dx, y, 3.228 + j * 2.221, 0.829, 1.923, angle))
        for i in range(-3, 4):
            for j in range(3):
                high.append(opening(26.434 * s, 11.633 + 1.667 * i, 3.228 + j * 2.221,
                                    0.957, 1.922, s * pi / 2))
    unit = Assembly("北书库")
    library_roof(unit, "库顶", web, 9.867, (20.375, 17.965), (14.429, 8.441),
                 4.937, 0.986, unit.part("檐墙", "wtStone"), 0.509)
    ridge(unit, "库顶", web, 14.726, 14.437)
    poses = [placement((s * 18.013, 11.633, 0)) for s in SIGNS]
    repeat(unit, poses)
    gable_lights("北书库", web, 7.034, 0, 12.073, 6.687, 2.344, poses)
    slab(ashlar, 0, 11.387, 19.804, 8.052, 0, 2.006)
    slab(body, 0, 11.387, 19.667, 8.004, 2, 7.744)
    for j in range(-5, 6):
        for level in range(2):
            high.append(opening(j * 1.551, 15.393, 3.278 + 2.387 * level, 1.07, 2.076, pi))
    xieshan(site, "北连廊", web, 0, 11.782, 7.657, (21.765, 9.837), (16.843, 4.446),
            3.081, 0.581, **STONE_ROOF)
    casements("书库钢窗", web, high, rows=4, columns=2, sill=None)
    casements("书库半地下层", web, vents, rows=2, columns=2, sill=None)


def build(web=False):
    site = Assembly("武大老图书馆")
    terrace = Part("石坪 · 南阶与后场", "paleGranite")
    terrace.prism([(-11.967, -23.825), (11.967, -23.825), (11.967, -19.644),
                   (20.538, -19.644), (20.538, 3.651), (27.081, 3.651),
                   (27.081, 19.675), (-27.081, 19.675), (-27.081, 3.651),
                   (-20.538, 3.651), (-20.538, -19.644), (-11.967, -19.644)], -7, 0.036)
    terrace.finish()["terrain_skirt"] = True
    entrance(site, web, southern_wings(site, web))
    reading_room(site, web)
    stacks(site, web)
    lantern(site, web)
    return site.finish()
