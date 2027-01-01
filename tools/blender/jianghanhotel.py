"""江汉饭店 · The older Hôtel Terminus and the later corner wing, in metres.

The scanned fragment is just the raised central bay of the original facade.
Carry the colonnade, mansards and both rear returns to the surveyed footprints
1092815749 and 1323390743. The street and the old entrance face -Y.
"""
from math import cos, pi, sin, tau

from civic import _disc, _section, _stairs
from gardens import Assembly, loft, slab
from hankou_facades import Front, Repeat, casement, inset, ionic, panel, terrain
from mesh import placement
from tower import raised_inscription

REFERENCE = (30.8, 0, (-24.55, -20.983, 0))
DIRECTION = (.416, -1, .326)
SUN = (.923, .486, -.915)
DETAILS = (
    ("porch", "德明饭店 · 涡卷柱与券门", (1.537, -23.6, 9.092), (-.248, -1, .142), 24.76),
    ("mansard", "三联拱窗与铁皮覆斗顶", (-25.39, -21.933, 12.041), (.176, -1, .158), 31.3),
)
Y = -20.937
C = -25.018
GATE = 1.537
BASE = 6.193
CROWN = 16.754
OLD = [(-44.092, Y), (13.6, Y), (14.05, 7.84), (-6, 8.25), (-6.07, 4.37),
       (-12.66, 4.52), (-12.78, -3.09), (-18.44, -2.97), (-18.19, 10.66),
       (-31.11, 10.94), (-29.4, 4.4), (-43.7, 4.7)]
CX, CY, R = 36.27, -13.19, 7.765


def turn(radius):
    return [(CX + radius * sin(pi * i / 36), CY - radius * cos(pi * i / 36)) for i in range(19)]


NEW = [(13.6, Y), *turn(R), (43.05, 21.56), (28.83, 21.34), (29.18, -3.6), (13.862, -3.6)]


def mansard(site, x, y, width, depth, z, rise, inset_x, inset_y, web):
    skin = site.part("德明饭店 · 铁皮覆斗顶", "blueTile")
    rolls = site.part("德明饭店 · 卷边与饰带", "tvSteel")
    bottom = [(-width / 2, -depth / 2), (width / 2, -depth / 2),
              (width / 2, depth / 2), (-width / 2, depth / 2)]
    u, v = width / 2 - inset_x, depth / 2 - inset_y
    top = [(-u, -v), (u, -v), (u, v), (-u, v)]

    def ring(t):
        return [(x + a + (b - a) * t, y + c + (d - c) * t, z + t * rise)
                for (a, c), (b, d) in zip(bottom, top)]

    low, high = ring(0), ring(1)
    loft(skin, [low, high])
    for j in range(4):
        rolls.beam(low[j], high[j], .162)
        rolls.beam(high[j - 1], high[j], .155)
        if not web:
            n = round(Front(low[j - 1], low[j]).width / .61)
            for k in range(1, n):
                p, q = [tuple(a + (b - a) * k / n for a, b in zip(r[j - 1], r[j])) for r in (low, high)]
                rolls.beam(p, q, .03)


def hotel(site, web):
    stone = site.part("德明饭店 · 勒脚", "granite")
    base = site.part("德明饭店 · 横向石缝", "stone")
    stucco = site.part("德明饭店 · 浅赭抹灰", "jhGranite")
    trim = site.part("德明饭店 · 檐口", "jhTrim")
    stone.prism(OLD, .047, .784)
    base.prism(OLD, .784, BASE)
    stucco.prism(OLD, BASE, CROWN)
    trim.prism(inset(OLD, -.185), CROWN, CROWN + .341)
    # Broad hipped roof and lower returns. The roof over the two-bay forepart
    # is raised, with a separate slate cap and a cast-metal crest.
    mansard(site, -15.103, -11.507, 58.762, 19.949, 17.069, 3.802, 2.417, 2.619, web)
    for x, y, w, d in ((-36.727, 1.031, 14.731, 8.413), (-24.627, 4.436, 13.327, 13.758),
                        (3.901, 2.959, 20.28, 11.289), (-9.136, 1.683, 7.256, 6.792)):
        mansard(site, x, y, w, d, 17.075, 2.917, 1.915, 1.685, web)
    windows = casement("德明饭店 · 侧窗", web, 1.907, 3.133, cols=2, frame="jhWindow",
                        trim=.134, stone="jhTrim")
    for i, (a, b) in enumerate(zip(OLD, OLD[1:] + OLD[:1])):
        if i == 0:
            continue
        f = Front(a, b)
        n = max(1, round(f.width / 3.871))
        for z in (BASE, 16.72):
            f.box(trim, f.width / 2, z, f.width + .155, .72, .316)
        if i == 1:
            continue
        for j in range(n):
            for z in (1.238, 7.481, 12.1):
                windows.poses.append(f.place((j + .5) * f.width / n, z))
    for j in range(18 if not web else 6):
        x = -43.254 + j * (3.296 if not web else 11.168)
        slab(trim, x, Y - .223, .197, .467, 16.39, 16.697)
    windows.link()


def balcony(web, narrow=False):
    unit = Repeat("德明饭店 · 石花栏")
    ledge = unit.part("托板与压顶", "jhTrim")
    posts = unit.part("环形栏板" if narrow else "葫芦瓶", "enamelWhite")
    for z in (.052, .789):
        slab(ledge, 0, -.264, 3.21, .606, z - .066, z + .067)
    for i in range(8):
        x = (i - 3.5) * .387
        if web:
            slab(posts, x, -.429, .111, .132, .106, .738)
        elif narrow:
            line = [(x + .179 * cos(tau * k / 14), -.517, .418 + .297 * sin(tau * k / 14))
                    for k in range(14)]
            for a, b in zip(line, line[1:] + line[:1]):
                posts.beam(a, b, .071)
        else:
            posts.lathe([(.105, .107), (.105, .19), (.076, .23), (.093, .347),
                         (.061, .56), (.112, .628), (.113, .741)], (x, -.431, 0), 8)
    return unit


def facade(site, web):
    plinth = site.part("主楼 · 石砌凸窗", "stone")
    body = site.part("主楼 · 抹灰凸窗", "jhGranite")
    crown = site.part("主楼 · 线脚", "jhTrim")
    seam = site.part("主楼 · 石缝", "wtStone")
    lime = site.part("主楼 · 花饰", "enamelWhite")
    base_window = casement("主楼 · 一层高拱窗", web, 2.87, 4.496, rise=1.387, cols=3,
                           frame="plaqueInk", trim=.13, stone="stone")
    mid_window = casement("主楼 · 二层法式窗", web, 2.711, 3.73, cols=3, rows=(.79,),
                          frame="ink", glass="jhWindow", trim=.1, stone="jhTrim", sill=False)
    arch = casement("主楼 · 三层弧窗", web, 2.741, 3.478, rise=.83, cols=3, rows=(.712,),
                    frame="ink", glass="jhWindow", trim=.112, stone="jhTrim", sill=False)
    porch_cols = ionic("主楼 · 白色巨柱", web, 10.353, .469, stone="enamelWhite")
    boxes = balcony(web)
    ring = balcony(web, True)
    for x, width, advance, bays in ((-38.165, 11.833, .56, 3), (C, 14.39, 1.711, 3),
                                     (-10.532, 14.582, .16, 3), (GATE, 9.547, 1.377, 1),
                                     (9.947, 7.309, .56, 2)):
        fy = Y - advance
        slab(plinth, x, Y - advance / 2, width, advance + .036, .05, BASE)
        slab(body, x, Y - .31 * advance, width - .034, advance * .71, BASE, CROWN)
        for z, h in ((BASE - .249, .163), (BASE, .247), (16.621, .267), (16.922, .179)):
            slab(crown, x, Y - advance / 2, width + .236, advance + .651, z, z + h)
        if not web:
            for i in range(11):
                slab(seam, x, fy - .034, width, .048, .632 + i * .476, .665 + i * .476)
            for i in range(round(width / .543)):
                slab(crown, x - width / 2 + .198 + i * .543, fy - .066, .203, .367, 16.412, 16.733)
        if x in (GATE, C):
            for side in (-1, 1):
                porch_cols.poses.append(placement((x + side * (3.077 if x == GATE else 2.417),
                                                  fy - .136, BASE + .106)))
        for j in range(bays):
            u = x + (j + .5 - bays / 2) * width / bays
            if x != GATE:
                base_window.poses.append(placement((u, fy - .02, .79)))
            y = Y - .665 * advance
            mid_window.poses.append(placement((u, y - .02, 6.987)))
            arch.poses.append(placement((u, y - .02, 11.987)))
            boxes.poses.append(placement((u, y, BASE + .12)))
            ring.poses.append(placement((u, y, 11.573)))
            if not web:
                for sign in (-1, 1):
                    slab(lime, u + sign * 1.473, y - .082, .192, .174, 10.476, 10.771)
        if x not in (GATE, C):
            for sign in (-1, 1):
                slab(crown, x + sign * (width / 2 - .221), Y - .642 * advance, .426, .319, BASE, CROWN)
    for item in (arch, base_window, mid_window, porch_cols, boxes, ring):
        item.link()
    raised_inscription(lime, "江汉饭店"[::-1], 0, Y - 1.798, 5.628, 1.027, .000655, .087,
                       face_only=web, center_x=C)


def crowns(site, web):
    cream = site.part("主楼 · 山花与老虎窗", "jhTrim")
    front = site.part("主楼 · 楣饰", "jhGranite")
    white = site.part("主楼 · 浮雕", "enamelWhite")
    glass = site.part("主楼 · 圆窗", "deepGlass")
    mansard(site, C, -17.615, 14.951, 10.528, 17.069, 5.247, 2.072, 2.278, web)
    mansard(site, GATE, -17.692, 9.746, 10.427, 17.071, 4.615, 1.741, 1.959, web)
    y = Y - 1.738
    for sign in (-1, 1):
        x = C + sign * 3.636
        slab(front, x, y + .825, 2.063, 1.537, 18.391, 20.525)
        _section(cream, x, y, 0, [(-1.271, 20.434), (1.271, 20.434), (0, 21.216)], -.119, 1.757)
        _disc(cream, (x, y, 0), 0, 19.542, 1.134, -.063, 1.589, 24)
        _disc(glass, (x, y, 0), 0, 19.542, .825, -.154, -.033, 20)
        slab(white, x, y - .175, 1.622, .095, 19.51, 19.58)
        for z, w in ((18.406, 2.208), (20.718, 1.778)):
            slab(cream, x, y - .088, w, .347, z - .093, z + .093)
        for j in (-1, 1):
            cream.beam((x, y - .076, 21.03), (x + j * 1.162, y - .076, 20.67), .24, .153)
        slab(white, x, y - .191, .092, .086, 18.69, 20.398)
    profile = [(C - 6.289 + 12.578 * i / 20, 17.084) for i in (0, 20)]
    profile += [(C - 6.289 + 12.578 * i / 20, 17.288 + 1.056 * sin(i * pi / 20)) for i in range(20, -1, -1)]
    _section(front, 0, y, 0, profile, -.23, .42)
    for a, b in zip(profile[2:], profile[3:]):
        cream.beam((a[0], y - .266, a[1]), (b[0], y - .266, b[1]), .24, .174)
    y = Y - 1.441
    slab(front, GATE, y + 1.385, 5.874, 2.864, 17.071, 20.749)
    for j in (-1, 1):
        slab(glass, GATE + j * 1.079, y - .061, 1.557, .091, 17.294, 19.734)
    _section(cream, GATE, y, 0, [(-3.319, 20.548), (3.319, 20.548), (0, 22.084)], -.478, 2.317)
    _section(front, GATE, y, 0, [(-2.403, 20.78), (2.403, 20.78), (0, 21.768)], -.563, -.388)
    for j in (-1, 1):
        white.beam((GATE + j * 3.359, y - .475, 20.641), (GATE, y - .475, 22.17), .262, .18)
    cream.lathe([(.179, 22.025), (.495, 22.624), (.402, 22.933), (.08, 23.121)], (GATE, y, 0), 12)

def entrance(site, web):
    front = Y - 6.417
    wall = site.part("门斗 · 弧形檐面", "jhGranite")
    trim = site.part("门斗 · 拱边与檐饰", "jhTrim")
    stone = site.part("门斗 · 花岗岩踏步", "granite")
    white = site.part("门斗 · 凹槽线脚", "enamelWhite")
    glass = site.part("门斗 · 木门", "qcScreen")
    iron = site.part("门斗 · 铁件", "ink")
    slab(stone, GATE, front + 2.34, 9.182, 5.481, .065, .644)
    _stairs(stone, GATE, front - .395, 5.345, .647, 1.497, 4)
    slab(glass, GATE, Y - 1.444, 3.853, .177, .599, 4.212)
    slab(iron, GATE, Y - 1.57, .114, .081, .638, 4.248)
    posts = ionic("门斗 · 双柱爱奥尼卷涡", web, 4.111, .46, stone="enamelWhite")
    for s in (-1, 1):
        for a in (2.586, 4.044):
            x = GATE + s * a
            posts.poses.append(placement((x, front + .691, .645)))
            if not web:
                for i in range(22):
                    t = tau * i / 22
                    white.beam((x + .449 * cos(t), front + .691 + .449 * sin(t), 1.098),
                               (x + .412 * cos(t), front + .691 + .412 * sin(t), 4.149), .061)
        slab(wall, GATE + 3.534 * s, front + 2.585, 2.407, 5.239, 4.719, 5.469)
        slab(trim, GATE + 3.534 * s, front + 2.558, 2.672, 5.497, 5.369, 5.565)
    posts.link()
    segments = 10 if web else 28

    def arc(rx, rz, z):
        return [(rx * cos(pi * i / segments), z + rz * sin(pi * i / segments)) for i in range(segments + 1)]

    inside, outside = arc(1.921, 1.722, 4.718), arc(2.922, 2.244, 5.414)
    _section(wall, GATE, front, 0, [*reversed(inside), (2.942, 4.718), *outside, (-2.942, 4.718)], 0, 5.229)
    for path in (inside, outside):
        for a, b in zip(path, path[1:]):
            trim.beam((GATE + a[0], front - .033, a[1]), (GATE + b[0], front - .033, b[1]), .319, .195)
    slab(trim, GATE, front - .079, .467, .366, 6.491, 7.658)
    trim.lathe([(.22, 7.648), (.172, 7.86), (.393, 8.112), (.172, 8.464), (.047, 8.633)],
               (GATE, front + .241, 0), 16)
    if not web:
        for j in (-1, 1):
            for k in range(3):
                x = GATE + j * (.369 + k * .583)
                z = 6.958 - (x - GATE) ** 2 * .169
                for i in range(6):
                    a = tau * i / 6
                    white.beam((x, front - .214, z), (x + .186 * cos(a), front - .032, z + .189 * sin(a)), .104)
        for n in (-1, 1):
            x = GATE + n * .979
            slab(iron, x, Y - 1.561, 1.619, .145, 1.149, 3.958)
            slab(glass, x, Y - 1.647, .057, .078, 1.124, 3.958)
            for z in (1.931, 2.936, 3.366):
                slab(glass, x, Y - 1.647, 1.63, .078, z, z + .089)
            bronze = site.part("门斗 · 黄铜把手", "bronze")
            slab(bronze, GATE + n * .268, Y - 1.715, .067, .128, 1.631, 2.011)


def later_wing(site, web):
    # Long corridors of the post-war extension wrap a quarter-round corner.
    base = site.part("胜利街增建 · 基座", "qcSlate")
    wall = site.part("胜利街增建 · 淡黄墙", "plaster")
    glass = site.part("胜利街增建 · 顶层带窗", "jhWindow")
    trim = site.part("胜利街增建 · 窗裙檐线", "jhTrim")
    roof = site.part("胜利街增建 · 金属檐", "tvSteel")
    base.prism(NEW, .051, .754)
    wall.prism(NEW, .754, 16.996)
    trim.prism(inset(NEW, -.323), 16.995, 17.291)
    glass.prism(inset(NEW, .311), 17.286, 19.073)
    roof.prism(inset(NEW, -.385), 19.073, 19.471)
    roof.prism(inset(NEW, .93), 19.461, 20.192)
    narrow = casement("增建 · 走廊窗", web, 1.066, 1.947, cols=1, rows=(.736,),
                      glass="deepGlass", frame="ink", sill=not web)
    spindle = Repeat("胜利街 · 方孔栏板")
    band = spindle.part("抹灰石栏", "jhTrim")
    aperture = spindle.part("方孔", "wtStone")
    panel(band, 0, .474, 1.237, .957, .216, .219, web)
    panel(aperture, 0, .474, .563, .588, .064, .262, web)
    if not web:
        for side in (-1, 1):
            panel(band, side * .361, .474, .126, .768, .141, .298, False)
            panel(band, 0, .474 + .341 * side, .811, .106, .131, .296, False)

    def wrap(front, part, z0, z1, outer, thickness, setback=0):
        # Return both ends to the facade in the same prism as the long face.
        left, right = setback, front.width - setback
        inner = outer - thickness
        path = [(left, -.02), (left, outer), (right, outer), (right, -.02),
                (right - thickness, -.02), (right - thickness, inner),
                (left + thickness, inner), (left + thickness, -.02)]
        part.prism([front.point(u, 0, out)[:2] for u, out in path], z0, z1)

    for i in (0, 19, 20, 21, 22):
        a, b = NEW[i], NEW[(i + 1) % len(NEW)]
        f = Front(a, b)
        street = i in (0, 19)
        n = round(f.width / (2.622 if street else 3.268))
        for j in range(n):
            u = (j + .5) * f.width / n
            for z in (1.536, 5.916, 9.875, 13.768):
                narrow.poses.append(f.place(u, z))
            f.box(roof, u, 18.163, .106, .131, 1.776, -.292)
        if street:
            for k, z in enumerate((4.911, 8.851, 12.789, 16.775)):
                f.box(trim, f.width / 2, z, f.width, 1.789, .226, .789)
                if k < 2:
                    count = round(f.width / 1.239)
                    for j in range(count):
                        spindle.poses.append(f.place(f.width * (j + .5) / count, z + .109,
                                                     1.459, (f.width / (count * 1.237), 1, 1)))
                    for u, angle in ((.238, -pi / 2), (f.width - .238, pi / 2)):
                        spindle.poses.append(placement(f.point(u, z + .109, .727), f.angle + angle,
                                                       (1.49 / 1.237, 1, 1)))
                elif k == 2:
                    # Jiang Han Hotel 1 (2012): plain stucco above two pierced balustrades.
                    wrap(f, wall, z + .099, z + .992, 1.663, .216, .021)
                if k < 3:
                    wrap(f, trim, z + .967, z + 1.103, 1.687, .261)
                if not web:
                    for j in range(n):
                        f.box(trim, (j + .5) * f.width / n, z - .213, .192, 1.569, .285, .703)
    narrow.link()
    spindle.link()
    curved = casement("转角 · 石线方窗", web, 1.908, 2.027, rows=(.723,), trim=.097, frame="ink",
                      stone="jhTrim")
    for i in range(5):
        a = pi * (i + .5) / 10
        x, y = CX + R * sin(a), CY - R * cos(a)
        for z in (6.034, 10.119, 14.231):
            curved.poses.append(placement((x, y, z), a))
            trim.box((x + .062 * sin(a), y - .062 * cos(a), z - .698), (1.824, .243, .817), a)
            trim.box((x + .062 * sin(a), y - .062 * cos(a), z + 2.242), (2.206, .372, .197), a)
        glass.box((x, y, 2.775), (2.171, .184, 3.785), a)
    curved.link()
    for i in range(6):
        a = pi * i / 10
        x, y = CX + R * sin(a), CY - R * cos(a)
        wall.cylinder(x, y, 13.309, 16.949, .212, 8)
        wall.cylinder(x, y, .776, 4.794, .244, 8)
    for radius, z0, z1, part in ((R + 1.88, 4.511, 5.377, trim), (R + 1.943, 5.366, 5.508, roof),
                                  (R + 1.88, .05, .243, trim), (R + 1.563, .243, .431, trim),
                                  (R + 1.294, .431, .619, trim), (R + 1.022, .619, .807, trim)):
        part.prism(turn(radius) + list(reversed(turn(R - .197))), z0, z1)
    if not web:
        for j in range(33):
            t = pi * j / 64
            trim.cylinder(CX + (R + 1.832) * sin(t), CY - (R + 1.832) * cos(t), 4.526, 5.33, .097, 8)


def build(web=False):
    site = Assembly("江汉饭店")
    terrain("车站路 · 石坪", [(-45.258, -23.672), (-5.362, -23.672), (-5.362, -30.227),
                           (8.418, -30.227), (8.418, -23.672), (38.645, -23.672),
                           (47.086, -16.558), (44.432, 22.693), (27.658, 22.824), (27.752, -2.316),
                           (15.158, -2.223), (15.158, 9.131), (-7.477, 9.63), (-7.477, 5.424),
                           (-13.851, 5.47), (-13.878, -1.862), (-17.219, -1.89), (-17.019, 11.773),
                           (-32.662, 12.238), (-30.927, 5.743), (-44.719, 5.866)])
    hotel(site, web)
    facade(site, web)
    entrance(site, web)
    crowns(site, web)
    later_wing(site, web)
    return site.finish()
