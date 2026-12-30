"""听涛 · 长天楼。七间主楼、直廊和两端的方亭。

The two current facades resolve the floor heights, entry stairs and
cantilevered gallery. The older lawn view reveals the upper corner lights
and side pavilion. Register the Tripo study at the central doors, omitting
the solid mass it adds below the forecourt. The plan is oriented by the
ridge and front path in the aerial view. Service rooms are approximate.
"""

from math import cos, hypot, pi, sin, tau

from mathutils import Vector

from courtyard import opening, pane, repeat
from gardens import Assembly, elevation_prism, flight, slab
from mesh import Part, placement
from roofwork import moulding, strip, swept, tablet
from tower import upright


REFERENCE = (30.418, -90, (0.024, -5.734, -5.021))
DIRECTION = (-0.39, -1, 0.273)
SUN = (0.625, 0.854, -1)
BACKDROP = (0.755, 0.708, 0.623, 1)
EXPOSURE = -0.216
DETAILS = (
    ("terrace", "临湖正面 · 长天楼与花栏", (-0.164, -6.407, 6.818), (-0.141, -1, 0.096), 39.124),
    ("wing", "方亭 · 筒瓦与八角窗", (33.222, -0.491, 4.782), (0.683, -1, 0.197), 24.842),
)

NAME = "长天楼"
STONE = "cityWall"
PALE = "paleGranite"
DARK = "qcScreen"
WOOD = "ink"
TILE = "glaze"
RIDGE = "steel"
GLASS = "jhWindow"
STAIN = "patina"
SIGNS = (-1, 1)
UP = Vector((0, 0, 1))
TERRACE = 0.818
HALL = 1.347
BALCONY = 6.483
LOWER = 7.082
UPPER = 4.121
HALF = 15.289
PITCH = 3.802
UP_PITCH = 3.545
EAVE = 9.986
END = 17.136
SIDE = 7.744
RAKE = 14.094
CENTRE = 35.659
PAVILION_Y = 1.082


def forecourt(site, web):
    """Five outer steps and the shorter stair below the hall doors."""
    apron = Part(NAME + " / 平台 · 石坪", "granite")
    apron.prism([(-18.982, -22.467), (18.982, -22.467), (18.982, -6.16), (42.076, -6.16),
                 (42.076, 8.271), (18.982, 8.271), (18.982, 19.711), (-18.982, 19.711),
                 (-18.982, 8.271), (-42.076, 8.271), (-42.076, -6.16), (-18.982, -6.16)], -6, 0.047)
    apron.finish()["terrain_skirt"] = True
    masonry = site.part("前庭 · 台墙", "wtStone")
    step = site.part("前庭 · 台阶", PALE)
    coping = site.part("前庭 · 压顶", "stone")
    edge = site.part("前庭 · 护栏", PALE)
    paving = site.part("前庭 · 地砖", "granite")
    hedge = site.part("前庭 · 绿篱", "pineNeedles")
    lawn = site.part("前庭 · 草地", TILE)
    slab(masonry, 0, -0.305, 37.238, 38.195, 0.037, TERRACE - 0.118)
    slab(coping, 0, -0.305, 37.394, 38.256, TERRACE - 0.134, TERRACE)
    slab(paving, 0, -13.344, 9.144, 12.168, TERRACE - 0.028, TERRACE + 0.031)
    flight(step, 0, -21.182, 9.127, 1.783, 0.042, TERRACE - 0.017, 5)
    flight(step, 0, -8.696, 4.037, 1.512, TERRACE + 0.009, HALL - 0.019, 4)
    for s in SIGNS:
        x = 4.781 * s
        upright(edge, 1, [(-21.234, 0.061), (-21.234, 0.241), (-19.453, TERRACE + 0.112),
                          (-19.28, TERRACE + 0.112), (-19.28, 0.059)], -x - 0.211, -x + 0.211)
        slab(lawn, s * 11.821, -13.361, 13.231, 11.605, TERRACE - 0.031, TERRACE + 0.059)
        slab(hedge, s * 8.974, -9.177, 12.669, 1.056, TERRACE, TERRACE + 1.204)
        slab(hedge, s * 11.68, -18.583, 13.294, 0.902, TERRACE, TERRACE + 0.518)
        slab(coping, s * 11.815, -19.326, 13.728, 0.286, TERRACE - 0.045, TERRACE + 0.108)
        if not web:
            for j in range(10):
                slab(paving, s * 4.701, -9.667 - j * 0.963, 0.193, 0.873, TERRACE, TERRACE + 0.075)
            for j in range(8):
                slab(masonry, s * (5.918 + j * 1.664), -19.42, 1.607, 0.079, 0.121, TERRACE - 0.163)
    if not web:
        for j in range(5):
            slab(step, 0, -21.174 + j * 0.357, 9.096, 0.072, 0.149 + j * 0.152, 0.2 + j * 0.152)
            slab(coping, 0, -10.471 - j * 1.701, 2.439, 1.622, TERRACE, TERRACE + 0.046)


def sash(web, poses):
    """The photos show four narrow lights across, with softened corners on each pane."""
    unit = Assembly(NAME)
    glass = unit.part("窗扇 · 玻璃", GLASS)
    light = unit.part("窗扇 · 天光", "bridgeSteel")
    wood = unit.part("窗扇 · 棂格", DARK)
    edge = unit.part("窗扇 · 窗框", WOOD)
    if web:
        pane(glass, True, 0, 0, 1, 1, 0.045, 0)
        for x in (-0.486, -0.25, 0, 0.25, 0.486):
            pane(wood, True, x, 0, 0.026, 1, 0.109, 0)
        for z in (-0.478, -0.217, 0.081, 0.297, 0.478):
            pane(edge, True, 0, z, 1, 0.036, 0.127, 0)
    else:
        pane(wood, False, 0, 0, 1, 1, 0.093, 0.174)
        rows = (-0.481, -0.262, 0.044, 0.238, 0.397, 0.482)
        for j, (low, high) in enumerate(zip(rows, rows[1:])):
            w = 0.104 if j < 4 else 0.099
            z = (low + high) / 2
            h = (high - low) / 2 - 0.012
            d = min(w, h, 0.023) * 0.813
            for i in range(4):
                x = i / 4 - 0.375
                perimeter = [(-w + d, -h), (w - d, -h), (w, d - h), (w, h - d),
                             (w - d, h), (d - w, h), (-w, h - d), (-w, d - h)]
                reflection = light if j in (2, 3) else glass
                elevation_prism(reflection, [(x + dx, z + dz) for dx, dz in perimeter], -0.101, -0.072)
        for x in (-0.494, -0.25, 0, 0.25, 0.494):
            pane(edge, False, x, 0, 0.019, 1, 0.164, 0.078)
        for z in (-0.491, 0.047, 0.488):
            pane(edge, False, 0, z, 1.018, 0.028, 0.157, 0.119)
    repeat(unit, poses)


def doorway(site, web):
    doors = site.part("正门 · 对开门", DARK)
    glass = site.part("正门 · 玻璃", "tvGlass")
    bars = site.part("正门 · 木线", WOOD)
    gold = site.part("正门 · 把手", "bronze")
    arch = site.part("正门 · 门石", PALE)
    y = LOWER - 0.253
    slab(doors, 0, -y, 3.124, 0.194, HALL, 5.179)
    for i in range(4):
        x = (i - 1.5) * 0.744
        for lower, upper in ((1.867, 2.434), (2.523, 3.937), (4.051, 4.529), (4.612, 5.057)):
            pane(glass, web, x, (lower + upper) / 2, 0.648, upper - lower, y + 0.108, 0.037)
        slab(bars, x - 0.37, -y - 0.118, 0.076, 0.119, HALL, 5.102)
    for s in SIGNS:
        slab(gold, s * 0.139, -y - 0.164, 0.036, 0.119, 2.294, 2.793)
        slab(arch, s * 1.506, -y - 0.222, 0.108, 0.326, HALL, 5.161)
        if not web:
            slab(doors, s * 0.378, -y - 0.094, 0.531, 0.051, 1.442, 1.809)
            slab(arch, s * 1.907, -LOWER - 0.175, 0.422, 0.078, 2.793, 3.349)


def parapet(site, web):
    """Stone rails with a repeating teal lozenge at the foot of each opening."""
    posts = site.part("平台 · 栏板", PALE)
    y = -7.275
    for z in (0.053, 0.526, 0.869):
        slab(posts, 0, y, 30.707, 0.216, BALCONY + z, BALCONY + z + 0.134)
    count, pitch = 18, 30.41 / 18
    for i in range(count + 1):
        x = (i - count / 2) * pitch
        slab(posts, x, y, 0.204, 0.271, BALCONY - 0.053, BALCONY + 1.135)
    stone = Part(NAME + " / 平台 · 漏花", STAIN)
    for i in SIGNS:
        x = i * pitch * 0.211
        for s in SIGNS:
            a = (x, y, BALCONY + 0.364 + 0.196 * s)
            for t in SIGNS:
                stone.beam((x + t * 0.345, y, BALCONY + 0.36), a, 0.075, 0.104)
        if not web:
            for s in SIGNS:
                slab(stone, x + s * 0.274, y, 0.054, 0.109, BALCONY + 0.168, BALCONY + 0.543)
    stone.instance([placement(((j + 0.5 - count / 2) * pitch, 0, 0)) for j in range(count)])
    for s in SIGNS:
        for z in (0.053, 0.526, 0.869):
            slab(posts, s * 15.21, -5.635, 0.194, 3.427, BALCONY + z, BALCONY + z + 0.128)
        slab(posts, s * 15.21, -5.636, 0.211, 0.259, BALCONY, BALCONY + 1.132)


def main_facades(site, web, windows):
    wall = site.part("主楼 · 石墙", STONE)
    columns = site.part("主楼 · 方柱", "stone")
    lintel = site.part("主楼 · 梁枋", WOOD)
    slab(columns, 0, -0.441, HALF * 2 + 0.37, 13.556, TERRACE - 0.078, HALL)
    front, back = LOWER - 0.317, 6.389
    slab(wall, 0, (back - front) / 2, 2 * HALF, front + back, HALL - 0.032, BALCONY - 0.371)
    for i in range(8):
        x = (i - 3.5) * PITCH
        slab(columns, x, -LOWER + 0.154, 0.608, 0.595, HALL, 5.938)
        slab(columns, x, back - 0.054, 0.509, 0.451, 5.44, BALCONY)
        if i not in (3, 7):
            windows.append(opening(x + PITCH / 2, -front, 3.416, 3.137, 3.211))
    for s in SIGNS:
        windows.append(opening(s * 14.464, -front, 3.456, 1.283, 3.118))
        windows.append(opening(s * HALF, -4.294, 3.414, 2.613, 3.211, s * pi / 2))
    slab(columns, 0, -0.411, 30.994, 14.012, 5.842, BALCONY)
    slab(lintel, 0, -7.302, 31.053, 0.299, 6.326, 6.401)
    if not web:
        scallop = Part(NAME + " / 主楼 · 叠涩", "stone")
        upright(scallop, 0, [(-0.291, 0), (-0.226, -0.112), (0.224, -0.112),
                             (0.291, 0), (0.291, 0.246), (-0.291, 0.246)], -7.473, -7.204)
        scallop.instance([placement(((i - 25) * 0.601, 0, 5.89)) for i in range(51)])
    # Seven central upper lights and one short return light at each corner.
    rear = 6.481
    slab(wall, 0, (rear - UPPER) / 2, 2 * HALF, UPPER + rear, BALCONY - 0.019, EAVE - 0.118)
    offsets = [0, *(s * j * UP_PITCH for s in SIGNS for j in range(1, 4))]
    for x in offsets:
        windows.append(opening(x, -UPPER, 8.023, UP_PITCH - 0.422, 2.676))
        windows.append(opening(x, rear, 8.121, UP_PITCH - 0.481, 2.314, pi))
    for j in range(8):
        x = (j - 3.5) * UP_PITCH
        for y in (-UPPER, rear):
            slab(columns, x, y, 0.394, 0.418, BALCONY - 0.019, EAVE - 0.124)
    for s in SIGNS:
        x = s * (HALF - 1.464)
        windows.append(opening(x, -UPPER, 8.022, 2.358, 2.731))
        windows.append(opening(x, rear, 8.119, 2.359, 2.317, pi))
        slab(columns, s * (HALF - 0.107), -UPPER + 0.063, 0.445, 0.522, BALCONY, EAVE - 0.127)
        for y in (-2.203, 1.166, 4.523):
            windows.append(opening(s * HALF, y, 8.022, 2.803, 2.641, s * pi / 2))
    for y in (-UPPER, rear):
        slab(lintel, 0, y, 30.551, 0.542, 9.512, 9.866)
    slab(lintel, 0, -UPPER - 0.462, 3.097, 0.932, 9.089, 9.685)
    tablet(site, web, "長天樓", (0, -UPPER - 0.945, 9.227), 3.107, 0.809,
           trim=DARK, letters="plaqueGold")
    doorway(site, web)
    parapet(site, web)


def roof(web):
    """A single continuous curve from the projecting eaves to the ridge."""
    half = Assembly(NAME)
    tile = half.part("主楼 · 翠瓦", TILE)
    ridge = half.part("主楼 · 瓦脊", RIDGE)
    soffit = half.part("主楼 · 檐椽", DARK)
    cheeks = half.part("主楼 · 山墙", STONE)
    verge = half.part("主楼 · 博风", WOOD)
    curl = 0.787
    shoulder = (END - RAKE) / SIDE

    def width(t):
        return max(RAKE, END - SIDE * t)

    def section(t):
        return EAVE + 3.663 * (0.425 + 0.575 * t) * t

    def lift(u, t):
        return curl * max(0, (abs(u) - 0.673) / 0.327) ** 3.212 * max(0, 1 - t / shoulder) ** 2.113

    def point(u, t):
        return Vector((width(t) * u, -SIDE * (1 - t), section(t) + lift(u, t)))

    steps = (0, shoulder * 0.462, shoulder, 0.682, 1) if web else (
        tuple(shoulder * i / 7 for i in range(8)) +
        tuple(shoulder + (1 - shoulder) * i / 9 for i in range(1, 10)))
    n = 7 if web else 32
    rows = [[point(i / n, t) for i in range(-n, n + 1)] for t in steps]
    base = [[p - UP * 0.214 for p in row] for row in rows]
    strip(tile, rows)
    strip(soffit, base, True)
    strip(verge, [base[0], rows[0]])
    moulding(ridge, rows[0], 0.133, 0.085)
    hip = 2 if web else 7
    moulding(ridge, [row[0] for row in rows[:hip + 1]], 0.264, 0.205)
    moulding(ridge, [row[-1] for row in rows[hip:]], 0.278, 0.212)
    moulding(ridge, [row[0] for row in rows[hip:]], 0.278, 0.212)
    for j in (0, -1):
        strip(verge, [[row[j] for row in rows[hip:]], [row[j] for row in base[hip:]]], j == 0)
    # At the eastern hip the shared diagonal is the edge of the front slope.
    end_rows = []
    for t in steps[:hip + 1]:
        d = SIDE * (1 - t)
        ring = []
        for j in range(-n, n + 1):
            u = j / n
            ring.append(Vector((width(t), u * d, section(t) + lift(u, t))))
        end_rows.append(ring)
    end_base = [[p - UP * 0.214 for p in row] for row in end_rows]
    strip(tile, end_rows)
    strip(soffit, end_base, True)
    strip(verge, [end_base[0], end_rows[0]])
    moulding(ridge, end_rows[0], 0.139, 0.084)
    moulding(ridge, [row[0] for row in end_rows], 0.264, 0.205)
    # One cheek on this end of the ridge. Its mate is rotated through half a turn.
    points = [(p.y, p.z - 0.154) for p in (row[-1] for row in rows[hip:])]
    outline = [*points, *((-y, z) for y, z in reversed(points[:-1]))]
    upright(cheeks, 1, outline + [(-points[0][0], EAVE - 0.162), (points[0][0], EAVE - 0.162)],
            -RAKE + 0.116, -RAKE + 0.347)
    for y in (-2.834, 2.834):
        slab(verge, RAKE - 0.079, y, 0.126, 0.148, EAVE - 0.131, section(1 - abs(y) / SIDE) - 0.164)
    if not web:
        rolls = half.part("主楼 · 筒瓦", TILE)
        for i in range(-72, 73):
            x = i * END / 73
            limit = 1 if abs(x) < RAKE else (END - abs(x)) / SIDE
            line = [point(x / width(t), t) + UP * 0.012 for t in (limit * j / 13 for j in range(14))]
            moulding(rolls, line, 0.144, 0.068)
            soffit.beam(line[0] - UP * 0.256, line[2] - UP * 0.239, 0.137)
        for i in range(-32, 33):
            y = SIDE * i / 33
            limit = min(shoulder, 1 - abs(y) / SIDE)
            line = []
            for j in range(7):
                t = j * limit / 6
                z = section(t) + lift(y / (SIDE * (1 - t)), t)
                line.append(Vector((width(t), y, z + 0.009)))
            moulding(rolls, line, 0.147, 0.068)
    crest = Part(NAME + " / 主楼 · 正脊", RIDGE)
    moulding(crest, [Vector((s * RAKE, 0, section(1))) for s in SIGNS], 0.293, 0.214)
    crest.finish()
    repeat(half, [placement((0, 0, 0), t) for t in (0, pi)])


def rear_rooms(site, web, windows):
    """Low flat roofs visible immediately behind the two-storey range."""
    rear = site.part("后进 · 平屋", STONE)
    cap = site.part("后进 · 女儿墙", PALE)
    top = site.part("后进 · 灰面", "deck")
    slab(rear, 0, 11.859, 35.771, 11.524, TERRACE - 0.031, 5.382)
    slab(top, 0, 11.876, 36.091, 11.802, 5.315, 5.534)
    for s in SIGNS:
        slab(cap, s * 17.918, 11.869, 0.193, 11.639, 5.471, 5.943)
        slab(cap, 0, 11.869 + s * 5.816, 36.044, 0.198, 5.471, 5.976)
        for j in range(3):
            windows.append(opening(s * 17.886, 8.568 + 3.333 * j, 3.352, 2.333, 2.148, s * pi / 2))
        if not web:
            # The lighter roof panels are visible from the northern approach.
            slab(cap, s * 10.913, 13.565, 6.291, 6.848, 5.523, 5.648)
            for j in range(3):
                slab(top, s * 10.913, 11.566 + 1.988 * j, 4.741, 0.097, 5.608, 5.683)
    for j in range(9):
        windows.append(opening((j - 4) * 3.818, 17.618, 3.342, 2.668, 2.053, pi))


def gallery(site, web):
    unit = Assembly(NAME)
    deck = unit.part("长廊 · 石阶", "granite")
    floor = unit.part("长廊 · 地砖", PALE)
    pier = unit.part("长廊 · 方柱", "stone")
    brace = unit.part("长廊 · 花格", DARK)
    start, end = HALF - 0.115, CENTRE - 4.138
    mid = (start + end) / 2
    length = end - start
    slab(deck, mid, 0, length, 5.031, 0.036, 1.206)
    slab(floor, mid, 0, length, 5.283, 1.194, HALL - 0.016)
    for s in SIGNS:
        y = s * 2.142
        slab(brace, mid, y, length, 0.348, 4.442, 4.969)
        for j in range(1, 5):
            x = start + length * j / 5
            slab(pier, x, y, 0.44, 0.418, HALL - 0.052, 4.6)
            if not web:
                slab(floor, x, y, 0.61, 0.571, HALL, HALL + 0.269)
                for t in SIGNS:
                    brace.beam((x, y, 3.931), (x + t * 0.776, y, 4.542), 0.139)
        if not web:
            # The X lights are held between the upper beam and a thin lower rail.
            slab(brace, mid, y, length, 0.098, 4.025, 4.115)
            for j in range(26):
                x = start + (j + 0.5) * length / 26
                for t in SIGNS:
                    face = y + t * 0.009
                    brace.beam((x - 0.276, face, 4.268 + t * 0.176),
                               (x + 0.276, face, 4.268 - t * 0.176), 0.061)
    swept(unit, "长廊", web, mid, 0, 4.951, (length + 3.286, 6.418), (length - 0.469, 0.241),
          1.185, 0.16, tile=TILE, ridge=RIDGE, fascia=WOOD, soffit=DARK, thickness=0.176)
    slab(brace, mid, 0, length - 0.403, 0.306, 5.884, 6.16)
    slab(brace, mid, 0, length + 0.297, 4.682, 4.767, 5.102)
    repeat(unit, [placement((0, PAVILION_Y, 0), t) for t in (0, pi)])
    for s in SIGNS:
        x = s * (HALF + 1.063)
        slab(site.part("长廊 · 端墙", STONE), x, 5.146, 2.536, 3.731, TERRACE, 5.112)


def diamond_light(part, side, x, y, z, rx, rz, width):
    """Mitre the four bars at the tips of the transom diamond."""
    reach = width * hypot(rx, rz) / 2
    dx, dz = reach / rz, reach / rx
    for s in SIGNS:
        for t in SIGNS:
            profile = [(x + s * (rx + dx), z), (x, z + t * (rz + dz)),
                       (x, z + t * (rz - dz)), (x + s * (rx - dx), z)]
            upright(part, side, profile, y - width / 2, y + width / 2)


def pavilion(web):
    """The square ends with columns, recessed glazing and an octagonal window."""
    unit = Assembly(NAME)
    r = 4.181
    masonry = unit.part("方亭 · 石墙", STONE)
    cap = unit.part("方亭 · 青砖", "granite")
    beam = unit.part("方亭 · 门框", WOOD)
    glass = unit.part("方亭 · 花窗", GLASS)
    lattice = unit.part("方亭 · 窗棂", DARK)
    slab(cap, 0, 0, 9.038, 9.036, 0.029, HALL)
    slab(masonry, 0, 0, r * 2, r * 2, HALL - 0.028, 5.277)
    slab(beam, 0, 0, 8.756, 8.756, 5.018, 5.672)
    for s in SIGNS:
        for t in SIGNS:
            slab(masonry, s * r, t * r, 0.641, 0.692, HALL, 5.098)
            slab(cap, s * r, t * r, 0.751, 0.764, 4.787, 5.069)
        y = s * r
        for j in range(4):
            x = 1.812 * (j - 1.5)
            slab(beam, x, y, 1.801, 0.166, HALL, 4.914)
            slab(glass, x, y + 0.082 * s, 1.696, 0.096, 1.829, 4.857)
            slab(beam, x, y + 0.145 * s, 1.721, 0.086, 4.034, 4.226)
            door = s < 0 and j in (1, 2)
            if door:
                slab(lattice, x, y - 0.132, 1.768, 0.099, HALL, 2.061)
            if not web:
                for k in range(-2, 3):
                    slab(lattice, x + k * 0.327, y + s * 0.131, 0.086, 0.082, 1.748, 4.116)
                diamond_light(lattice, 0, x, y + 0.147 * s, 4.531, 0.617, 0.274, 0.087)
        # Side transoms and a small splayed opening on the white panel.
        for j in range(-1, 2):
            x = s * r
            y = j * 2.383
            slab(glass, x, y, 0.211, 2.079, 3.863, 4.919)
            if j:
                slab(glass, x, y, 0.191, 2.081, 1.947, 3.692)
                if not web:
                    for k in range(-2, 3):
                        slab(lattice, x + s * 0.104, y + 0.415 * k, 0.093, 0.046, 1.938, 3.703)
                    slab(lattice, x + s * 0.108, y, 0.084, 2.118, 2.816, 2.891)
            slab(beam, x, y + 1.133, 0.258, 0.185, HALL, 4.955)
            if not web:
                diamond_light(lattice, s, s * y, -r - 0.134, 4.381, 0.691, 0.418, 0.114)
        for radius, part, offset in ((0.876, beam, 0.069), (0.784, glass, 0.095)):
            octagon = [(radius * cos((i + 0.5) * tau / 8), 2.83 + radius * sin((i + 0.5) * tau / 8))
                       for i in range(8)]
            upright(part, s, octagon, -r - offset, 0.031 - r)
        if not web:
            for t in (-1, 0, 1):
                extent = 1.503 - abs(t) * 0.132
                slab(lattice, (r + 0.104) * s, t * 0.407, 0.051, 0.061, 2.813 - extent / 2, 2.813 + extent / 2)
                slab(lattice, (r + 0.11) * s, 0, 0.051, extent, 2.782 + 0.407 * t, 2.844 + 0.407 * t)
    swept(unit, "方亭", web, 0, 0, 5.619, (11.791, 11.791), (0.301, 0.301), 2.991, 0.794,
          tile=TILE, ridge=RIDGE, fascia=WOOD, soffit=DARK, thickness=0.184, pitch=0.216,
          wall_plate=(beam, 0.278, 5.428))
    beam.lathe(((0.34, 8.52), (0.24, 8.793), (0.27, 8.968), (0.174, 9.122), (0, 9.306)), sides=8)
    foot = unit.part("方亭 · 踏道", PALE)
    flight(foot, 0, -6.554, 4.228, 2.081, 0.038, HALL - 0.029, 8)
    for s in SIGNS:
        upright(cap, 1, [(-6.62, 0.039), (-6.62, 0.265), (-4.489, HALL + 0.129),
                         (-4.403, HALL + 0.129), (-4.403, 0.039)], s * 2.221 - 0.128, s * 2.221 + 0.128)
    repeat(unit, [placement((s * CENTRE, PAVILION_Y, 0)) for s in SIGNS])


def lanterns(web):
    lamps = Assembly(NAME)
    shell = lamps.part("檐下 · 灯笼", "lantern")
    brass = lamps.part("檐下 · 铜箍", "qcGilt")
    cords = lamps.part("檐下 · 灯绳", WOOD)
    shell.lathe(((0.139, -0.201), (0.266, -0.137), (0.326, 0), (0.271, 0.124), (0.145, 0.196)),
                sides=8 if web else 14)
    brass.cylinder(0, 0, -0.282, -0.178, 0.093, 6)
    brass.cylinder(0, 0, 0.178, 0.241, 0.118, 6)
    brass.lathe(((0.098, -0.501), (0.055, -0.268)), sides=6)
    # Both the porch and the lifted pavilion soffit must take the suspension.
    cords.cylinder(0, 0, 0.211, 0.824, 0.022, 4)
    poses = [placement((1.934 * s, -7.271, 5.217)) for s in SIGNS]
    poses.extend(placement((CENTRE * s + 2.614 * t, PAVILION_Y - 4.847, 4.955)) for s in SIGNS for t in SIGNS)
    repeat(lamps, poses)


def planting(web):
    """A weeping crown on each side of the entrance and low clipped shrubs at the lawn."""
    tree = Assembly(NAME)
    trunk = tree.part("前庭 · 枝干", WOOD)
    dark = tree.part("前庭 · 垂枝", "pineNeedles")
    tips = tree.part("前庭 · 新叶", TILE)
    sides = 6 if web else 12
    trunk.lathe(((0.152, -0.028), (0.115, 1.623), (0.094, 3.295)), sides=6)
    dark.lathe(((0.329, 2.731), (1.306, 3.107), (1.322, 3.618), (0.971, 4.186),
                (0.431, 4.426), (0, 4.512)), sides=sides + 2)
    for j in range(7):
        a = tau * j / 7
        x, y = cos(a), sin(a)
        r = 1.213 + 0.139 * sin(5 * j)
        z = 0.267 * cos(3 * j)
        trunk.beam((0, 0, 2.12), (x * r, y * r, 3.398), 0.117)
        part = tips if j in (1, 3, 6) else dark
        part.lathe(((0.241, 1.913 + z), (0.551, 2.349), (0.711, 3.084),
                    (0.712, 3.406), (0.409, 3.789), (0, 3.963)), (x * r, y * r, z), sides)
        if not web:
            dark.lathe(((0.149, 1.581), (0.311, 2.611), (0.214, 3.368), (0, 3.692)),
                       (x * (r + 0.465), y * (r + 0.47), 0.21 * sin(2 * j)), sides=7)
            for t in SIGNS:
                part.lathe(((0.119, 1.783 - 0.323 * cos(j)), (0.291, 2.616), (0.363, 3.168), (0, 3.527)),
                           (x * (r + 0.316) + t * y * 0.376, y * (r + 0.316) - t * x * 0.376, z), sides=6)
    repeat(tree, [placement((-5.849, -10.436, TERRACE), 0.154),
                  placement((6.049, -10.267, TERRACE), 1.899, (1.077, 1.104, 1.067))])
    bush = Part(NAME + " / 前庭 · 灌丛", "pineNeedles")
    bush.lathe(((0.491, 0.019), (0.913, 0.316), (0.868, 0.868), (0.514, 1.116), (0, 1.187)), sides=sides)
    bush.instance([placement((s * x, y, TERRACE), 0.78 * x, (r, r * 0.914, r * 1.229))
                   for s in SIGNS for x, y, r in ((5.769, -17.976, 1.023), (14.424, -11.263, 1.48),
                                                  (16.167, -12.147, 1.126))])


def build(web=False):
    site = Assembly(NAME)
    forecourt(site, web)
    openings = []
    main_facades(site, web, openings)
    rear_rooms(site, web, openings)
    sash(web, openings)
    roof(web)
    gallery(site, web)
    pavilion(web)
    lanterns(web)
    planting(web)
    return site.finish()
