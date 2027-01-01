"""京汉铁路汉口大智门站旧址，东南向站前立面在 -Y。

The registered Tripo belfries locate the front and rear tower rows 16.8 m
apart. Use the measured elevations for the four pinnacles at 20 m and for
the two end walls that are missing their windows in the generated mesh.
"""

from math import cos, pi, sin

from civic import _course, _disc, _head, _opening, _point, _section, _stairs
from gardens import Assembly, loft, slab
from honglou import pitched
from industrial import copies, ground, sash, sides
from mesh import placement
from tower import raised_inscription

REFERENCE = (54.2, 180, (0, -.805, 0))
DIRECTION = (-.385, -1, .475)
DETAILS = (
    ("clock", "京漢火車站 · 鹰饰与站钟", (0, -9.6, 7.78), (.085, -1, .096), 16.94),
    ("copper", "站房四角绿顶与老虎窗", (5.1, 0, 11.4), (.43, -1, .59), 42.31),
)
BACKDROP = (.787, .735, .654, 1)
EXPOSURE = -.155
SUN = (.574, .925, -1)

TOWER_X = 6.74
TOWER_Y = 8.36
CENTRE = 9.57
WING = 18.69
END = 27.1


def balustrade(label, length, z, poses, web):
    """The low pierced parapet has green metal spindles between stone posts."""
    kit = Assembly(label)
    rails = kit.part("石栏", "jhTrim")
    shadow = kit.part("压顶", "ink")
    spindles = kit.part("瓶式栏杆", "glaze")
    slab(shadow, 0, 0, length, .308, z - .073, z + .071)
    slab(rails, 0, 0, length, .24, z + .51, z + .606)
    n = max(1, round(length / 2.25))
    for i in range(n + 1):
        x = length * (i / n - .5)
        slab(rails, x, 0, .287, .31, z, z + .69)
        if not web:
            slab(rails, x, 0, .355, .354, z + .65, z + .78)
            rails.lathe([(.084, .76), (.052, .83), (.112, .92), (.076, 1.018), (0, 1.04)], (x, 0, z), 9)
    count = 4 if web else 8
    for i in range(n):
        for j in range(1, count):
            x = length * ((i + j / count) / n - .5)
            if web:
                slab(spindles, x, 0, .136, .136, z, z + .54)
            else:
                spindles.lathe([(.094, .067), (.046, .135), (.075, .201), (.096, .333),
                                (.074, .387), (.045, .455), (.087, .53)], (x, 0, z), 7)
    copies(kit, poses)


def masonry(kit, x, width, depth, top, web):
    wall = kit.part("浅石立面", "jhGranite")
    sill = kit.part("基石", "granite")
    stones = kit.part("腰线与檐口", "jhTrim")
    slab(sill, x, 0, width + .09, depth + .12, .012, .93)
    slab(wall, x, 0, width, depth, .91, top)
    slab(stones, x, 0, width + .157, depth + .164, .89, 1.037)
    for level in ((4.78, top) if top > 5 else (top,)):
        _course(stones, [(level - .21, width + .027, depth + .027),
                         (level - .047, width + .4, depth + .4),
                         (level + .062, width + .4, depth + .4)], x)
    if web:
        return
    for i in range(1, int((top - 1.05) / .53)):
        z = 1.05 + i * .53
        slab(wall, x, 0, width + .026, depth + .026, z, z + .035)
    for sign in (-1, 1):
        slab(stones, x + sign * (width - .321) / 2, 0, .349, depth + .12, 1.03, top - .13)


def wings(web):
    """Three-bay mansard pavilions beyond the two lower, four-bay waiting rooms."""
    kit = Assembly("东西翼站房")
    pair = [placement((0, 0, 0), angle) for angle in (0, pi)]
    mid = (WING + CENTRE) / 2
    reach = WING - CENTRE
    x = (WING + END) / 2
    w = END - WING
    masonry(kit, mid, reach, 14.46, 4.78, web)
    masonry(kit, x, w, 15.34, 9.16, web)
    pitched(kit, "候车室", mid, 0, reach - .31, 13.97, 4.87, 3.066, 5.38, web, across=False)
    patina = kit.part("绿色铁皮折坡", "patina")
    ridge = kit.part("金属脊", "glaze")
    _course(patina, [(9.19, 6.55, 13.83), (9.63, 6.41, 13.78),
                     (12.29, 4.81, 13.55), (12.347, 5, 13.8), (12.397, 5, 13.8),
                     (13.057, .135, 9.32)], x)
    for sign in (-1, 1):
        ridge.box((x + sign * 2.42, 0, 12.296), (.17, 13.845, .193))
        if not web:
            for j in range(35):
                y = (j - 17) * .386
                ridge.beam((x + sign * 3.22, y, 9.63), (x + sign * 2.422, y, 12.3), .039)
    dormer = kit.part("老虎窗山花", "jhTrim")
    glass = kit.part("老虎窗玻璃", "deepGlass")
    for sign in (-1, 1):
        y = 7.224 * sign
        slab(dormer, x, y, 1.83, 1.16, 9.23, 10.48)
        slab(glass, x, y + sign * .566, 1.19, .097, 9.288, 10.267)
        _section(dormer, x, y, 0, [(-1.047, 10.42), (1.047, 10.42), (0, 10.966)], -.69, .61)
        if not web:
            for side in (-1, 1):
                ridge.beam((x, y, 10.93), (x + side * 1.046, y, 10.415), 1.369, .059)
            dormer.lathe([(.12, 10.9), (.067, 11.02), (.123, 11.15), (0, 11.34)], (x, y, 0), 10)
            glass.box((x, y + sign * .635, 9.79), (.057, .085, .94))
    copies(kit, pair)
    long_faces = [m @ sides(x, 0, w, 15.34)[i] for m in pair for i in (0, 2)]
    links = [m @ sides(mid, 0, reach, 14.46)[i] for m in pair for i in (0, 2)]
    end_faces = [m @ placement((END, 0, 0), pi / 2) for m in pair]
    balustrade("候车室檐上", reach - .2, 4.9, links, web)
    balustrade("端楼檐上", 15.2, 9.28, end_faces, web)
    pieces = [p @ placement((s * 2.57, 0, 0)) for s in (-1, 1) for p in long_faces]
    balustrade("端楼山花两侧", 3.034, 9.28, pieces, web)
    ground_row = [p @ placement((k * 2.15, 0, 0)) for p in links for k in (-1.5, -.5, .5, 1.5)]
    upper_row, doors = [], []
    for row, n, stride in ((long_faces, 3, 2.358), (end_faces, 6, 2.115)):
        for p in row:
            for i in range(n):
                window = p @ placement(((i - (n - 1) / 2) * stride, 0, 0))
                upper_row.append(window)
                (doors if i == n // 2 else ground_row).append(window)
    for i in (0, 2):
        inner = sides(0, 0, 19.14, 17.58)[i + 1]
        outer = sides(x, 0, w, 15.34)[3]
        for j in range(-2, 3):
            upper_row.append(inner @ placement((j * 2.4, 0, 0)))
        for j in (-2, 0, 2):
            upper_row.append(pair[i // 2] @ outer @ placement((j * 2.4, 0, 0)))
    sash("站房券窗", ground_row, 1.307, 1.264, 3.516, .657, web)
    doors = [p @ placement((0, -.094, 0)) for p in doors]
    sash("端楼门扇", doors, 1.496, .408, 3.509, .698, web, frame="timber", door=True)
    sash("站务室高窗", upper_row, 1.215, 5.73, 8.238, 0, web)
    steps = Assembly("端楼")
    _stairs(steps.part("踏步", "paleGranite"), 0, 0, 1.82, .366, .803, 2, .055)
    copies(steps, doors)


def towers(web):
    kit = Assembly("角塔")
    wall = kit.part("方塔", "jhGranite")
    trim = kit.part("层叠石檐", "jhTrim")
    dark = kit.part("圆窗", "deepGlass")
    cap_sheet = kit.part("四面攒尖绿顶", "patina")
    edge = kit.part("金属脊", "glaze")
    poses = [placement((sx * TOWER_X, sy * TOWER_Y, 0), pi if sy > 0 else 0)
             for sy in (-1, 1) for sx in (-1, 1)]
    slab(wall, 0, 0, 3.136, 3.13, .025, 13.034)
    for z, w, h in ((.89, 3.23, .14), (4.824, 3.44, .264), (10.246, 3.255, .102)):
        slab(trim, 0, 0, w, w, z - h / 2, z + h / 2)
    _course(trim, [(12.228, 3.19, 3.19), (12.823, 3.59, 3.59), (13.023, 3.73, 3.73),
                   (13.226, 3.73, 3.73)], 0)
    slab(wall, 0, 0, 2.147, 2.147, 13.209, 16.37)
    _course(trim, [(16.084, 2.21, 2.21), (16.416, 2.596, 2.596),
                   (16.538, 2.596, 2.596)], 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            slab(trim, sx * .912, sy * .912, .431, .431, 13.186, 16.141)
            if not web:
                trim.lathe([(.154, 13.198), (.055, 13.46), (.106, 13.531), (0, 13.694)],
                           (sx * 1.518, sy * 1.518, 0), 12)
    for angle in (0, pi / 2, pi, -pi / 2):
        face = (0, 0, angle)
        _disc(dark, face, 0, 18.096, .184, -1.052, -.782, 8 if web else 20)
        if not web:
            _disc(edge, face, 0, 18.096, .242, -1.028, -.718)
            for x in (-.84, -.42, 0, .42, .84):
                _disc(edge, face, x, 16.746, .192, -1.18, -1.024, 12)
                trim.box(_point(*face, x * 1.53, -1.609, 12.576), (.176, .36, .535), angle)
            for signed in (-1, 1):
                for j in range(16):
                    z = 5.291 + j * .456
                    trim.box(_point(*face, signed * 1.363, -1.575, z), (.371, .108, .426), angle)
    profile = [(16.528, 1.005), (16.851, 1.149), (17.644, 1.048),
               (18.205, .884), (18.674, .547), (19.073, .158)]
    if not web:
        profile = [profile[0], profile[1], (17.251, 1.12), profile[2], (17.956, .972),
                   profile[3], (18.454, .74), *profile[4:]]
    rim = ((-.82, -1), (.82, -1), (1, -.82), (1, .82), (.82, 1), (-.82, 1), (-1, .82), (-1, -.82))
    loft(cap_sheet, [[(a * r, b * r, z) for a, b in rim] for z, r in profile])
    if not web:
        for a, b in rim:
            path = [(a * r, b * r, z) for z, r in profile]
            for s, e in zip(path, path[1:]):
                edge.beam(s, e, .053)
    edge.lathe([(.262, 19.029), (.269, 19.141), (.113, 19.248), (.102, 19.745),
                (.168, 19.821), (.11, 19.949), (0, 20)], sides=6 if web else 14)
    _disc(trim, (0, -1.56, 0), 0, 10.241, .512, -.156, .023, 12 if web else 32)
    _disc(dark, (0, -1.56, 0), 0, 10.241, .341, -.194, -.102, 12 if web else 32)
    slab(trim, 0, -1.591, 1.853, .316, 8.742, 8.939)
    if not web:
        for dx in (-.781, .781):
            slab(trim, dx, -1.61, .171, .221, 8.421, 8.938)
        slab(trim, 0, -1.655, 1.206, .139, 7.55, 7.702)
    copies(kit, poses)
    facade = [p @ placement((0, -1.565, 0)) for p in poses]
    sash("塔底券窗", facade, 1.226, 1.28, 3.485, .616, web)
    sash("角塔上窗", facade, 1.196, 5.649, 8.571, 0, web)
    sash("钟亭拱窗", [p @ f for p in poses for f in sides(0, 0, 2.147, 2.147)],
         .685, 13.465, 15.238, .382, web, trim="jhTrim", frame="timber", thickness=.077)


def clock(site, web):
    case = site.part("站钟 · 石龛", "jhTrim")
    rim = site.part("站钟 · 金属外圈", "patina")
    dial = site.part("站钟 · 盘面", "enamelWhite")
    ink = site.part("站钟 · 时标", "plaqueInk")
    hands = site.part("站钟 · 指针", "bronze")
    face = (0, -9.292, 0)
    z = 6.14
    _section(case, *face, [(-1.82, 4.898), (1.82, 4.898), (1.53, 5.393),
                           (.82, 5.753), (.82, 7.063), (.382, 7.063), (0, 7.25),
                           (-.38, 7.063), (-.82, 7.063), (-.82, 5.753), (-1.53, 5.393)], -.22, .364)
    n = 18 if web else 48
    _disc(rim, face, 0, z, .67, -.263, -.097, n)
    _disc(dial, face, 0, z, .588, -.297, -.22, n)
    _disc(ink, face, 0, z, .337, -.329, -.261, n)
    if not web:
        for i in range(60):
            angle = i * pi / 30
            r = .409 if i % 5 == 0 else .497
            ink.beam((r * cos(angle), -9.604, z + r * sin(angle)),
                     (.544 * cos(angle), -9.604, z + .544 * sin(angle)), .03, .038 if i % 5 == 0 else .013)
    for dx, dz in ((-.156, .249), (.126, -.184)):
        hands.beam((0, -9.647, z), (dx, -9.647, z + dz), .041, .063)
    # Seat the spindle in the central dial boss, leaving both hands clear.
    _disc(hands, face, 0, z, .067, -.415, -.311, 8)


def crest(site, web):
    stone = site.part("站名匾 · 拱形山花", "jhTrim")
    crest = site.part("展翅鹰徽", "ink")
    lettering = site.part("站名匾 · 右起京漢火車站", "plaqueInk")
    _section(stone, 0, -9.05, 0, [(-1.075, 10.625), (1.075, 10.625), (1.075, 12.037),
                                 (.68, 12.037), (.357, 12.33), (0, 12.438), (-.357, 12.33),
                                 (-.68, 12.037), (-1.075, 12.037)], -.198, .317)
    for side in (-1, 1):
        x = side * .987
        slab(stone, x, -9.031, .206, .548, 10.692, 12.151)
        stone.lathe([(.143, 12.111), (.098, 12.219), (.123, 12.306), (0, 12.517)], (x, -9.041, 0), 8)
        wing = [(.025, 12.518), (.443, 12.724), (.803, 13.057), (.942, 13.456),
                (.462, 13.197), (.183, 12.905), (.015, 12.751)]
        _section(crest, 0, -9.065, 0, [(x * side, z) for x, z in wing[::side]], -.085, .085)
        if not web:
            for i in range(5):
                crest.beam((side * (.16 + i * .051), -9.155, 12.719 + i * .035),
                           (side * (.49 + i * .13), -9.147, 13.347 - i * .012), .069, .067)
    crest.lathe([(.126, 12.385), (.193, 12.512), (.128, 12.572),
                 (.105, 12.765), (.115, 12.933), (0, 13.015)], (0, -9.064, 0), 9)
    crest.beam((0, -9.094, 12.887), (-.194, -9.137, 12.832), .074)
    raised_inscription(lettering, "京漢火車站", 0, -9.268, 11.492, .333, .000304, .022, face_only=web)


def station_portal(site, web):
    """A five-light fan window sits above the three entrance leaves on each elevation."""
    kit = Assembly("前后厅")
    ashlar = kit.part("石券", "jhTrim")
    cap = kit.part("拱顶压边", "ink")
    panes = kit.part("半圆高窗", "deepGlass")
    muntin = kit.part("铁窗棂", "jhWindow")
    slab(panes, 0, -8.837, 7.01, .11, .417, 4.873)
    for x in (-3.466, -1.426, 1.426, 3.466):
        slab(ashlar, x, -8.937, .258, .356, .367, 4.872)
    for z in (.627, 3.167, 4.348):
        slab(muntin, 0, -8.925, 6.987, .103, z, z + .106)
    for i in range(-6, 7, 1 if not web else 2):
        slab(muntin, i * .504, -8.918, .059, .073, .464, 4.824)
    face = (0, -8.87, 0)
    spring = 4.962
    segments = 12 if web else 36
    arc = _head(_opening(0, 6.976, 0, spring, 3.535), segments)
    rim = _head(_opening(0, 7.45, 0, spring, 3.779), segments)
    _section(panes, *face, list(reversed(arc)), -.092, .084)
    _section(ashlar, *face, [*arc, *reversed(rim)], -.176, .117)
    slab(ashlar, 0, -9.033, 7.469, .525, 4.812, spring + .048)
    for i in range(-6, 7, 3) if web else range(-7, 8):
        x = i * .464
        top = spring + 3.536 * (1 - (x / 3.5) ** 2) ** .5
        slab(muntin, x, -8.976, .045, .077, spring, top)
    for x in (-2.114, -.701, .701, 2.114):
        top = spring + 3.57 * (1 - (x / 3.5) ** 2) ** .5
        slab(ashlar, x, -9.041, .191, .209, spring, top)
    if not web:
        for i in (1, 2, 3, 4):
            z = i * .779
            slab(muntin, 0, -8.971, 6.945 * (1 - (z / 3.534) ** 2) ** .5, .062, spring + z, spring + z + .041)
    cornice = _head(_opening(0, 7.372, 0, 9.368, 1.279), segments)
    crown = _head(_opening(0, 7.584, 0, 9.433, 1.413), segments)
    _section(ashlar, *face, [(-3.686, 9.076), (3.686, 9.076), *reversed(cornice)], -.096, .321)
    _section(cap, *face, [*cornice, *reversed(crown)], -.18, .386)
    _stairs(ashlar, 0, -9.07, 7.123, .42, .703, 3, .055)
    copies(kit, [placement((0, 0, 0), angle) for angle in (0, pi)])
    clock(site, web)
    crest(site, web)
    iron = site.part("雨棚 · 铸铁牛腿与撑柱", "plaqueInk")
    awning = site.part("雨棚 · 咬口金属板", "glaze")
    awning.beam((0, -8.917, 4.715), (0, -11.925, 4.211), 10.772, .123)
    iron.box((0, -11.899, 4.155), (10.963, .138, .132))
    for x in (-4.545, -1.586, 1.586, 4.545):
        iron.cylinder(x, -11.683, .046, 4.211, .069, 6 if web else 12)
        iron.beam((x, -11.758, 4.119), (x, -8.844, 4.606), .119, .141)
        iron.beam((x, -11.683, 3.116), (x, -10.433, 4.377), .078)
        for s in (-1, 1):
            iron.beam((x, -11.691, 3.278), (x + s * .763, -11.691, 4.145), .069)
        if not web:
            iron.lathe([(.121, .055), (.129, .158), (.116, .247), (.081, .378)], (x, -11.683, 0), 10)
    if not web:
        for i in range(-10, 11):
            awning.beam((i * .514, -8.89, 4.779), (i * .514, -11.975, 4.262), .031, .051)


def hall(web):
    """The red hipped waiting-hall roof terminates at a raised glazed monitor."""
    site = Assembly("中央候车厅")
    masonry(site, 0, CENTRE * 2, 17.58, 9.291, web)
    wall = site.part("中央券顶", "jhGranite")
    trim = site.part("两端叠柱", "jhTrim")
    roof = site.part("红瓦坡屋顶", "redPantile")
    metal = site.part("气窗压边", "glaze")
    skylight = site.part("屋顶气窗", "jhWindow")
    slab(wall, 0, 0, 18.307, 16.712, 9.18, 9.716)
    for sx in (-1, 1):
        for sy in (-1, 1):
            slab(trim, sx * 9.138, sy * 8.467, .571, .914, .457, 9.414)
            slab(trim, sx * 9.138, sy * 8.467, .7, 1.027, 9.392, 10.125)
    front = [placement((sx * 4.378, sy * 8.766, 0)) for sx in (-1, 1) for sy in (-1, 1)]
    balustrade("中央券顶两侧", 1.353, 9.485, front, web)
    balustrade("候车厅侧墙", 16.733, 9.398, sides(0, 0, 18.96, 17.35)[1::2], web)
    _course(roof, [(9.442, 18.264, 16.893), (9.683, 18.264, 16.893), (13.842, 9.01, 4.55)], 0)
    slab(skylight, 0, 0, 9.01, 4.55, 13.815, 14.31)
    slab(metal, 0, 0, 9.451, 4.869, 14.243, 14.393)
    _course(metal, [(14.372, 9.417, 4.854), (14.874, 9.147, .091)], 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            roof.beam((9.08 * sx, 8.422 * sy, 9.703), (4.505 * sx, 2.274 * sy, 13.873), .131)
    if not web:
        for i in range(1, 29):
            t = i / 29
            hw, hd, z = 9.132 - 4.627 * t, 8.4465 - 6.1715 * t, 9.683 + 4.159 * t
            for sign in (-1, 1):
                roof.box((0, sign * hd, z), (2 * hw, .042, .049))
                roof.box((sign * hw, 0, z), (.042, 2 * hd, .049))
        for i in range(-7, 8):
            metal.box((i * .636, 0, 14.024), (.05, 4.621, .501))
    station_portal(site, web)
    return site.finish()


def build(web=False):
    ground("站前石坪与站台", 56.363, 24.515, y=-.976)
    wings(web)
    towers(web)
    return hall(web)
