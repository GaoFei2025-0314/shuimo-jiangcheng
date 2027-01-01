"""武汉美术馆汉口馆 · former Kincheng Banking Corporation, Baohua Street.

The Tripo capture preserves the seven bays and the steps on the south side.
Use the triangular city block of OSM 132782684 for the two perimeter ranges,
the central roof light and the stepped gallery to the north.
"""
from math import cos, pi, sin, tau

from civic import _disc, _section, _stairs
from gardens import Assembly, slab
from hankou_facades import Front, Repeat, casement, inset, terrain
from industrial import lettering
from mesh import placement
from tower import raised_inscription

REFERENCE = (56.12, -90, (-12.398, -43.47, -.68))
DIRECTION = (-.307, -1, .465)
SUN = (.853, .733, -.914)
DETAILS = (
    ("front", "保华街 · 金城银行七间八柱", (-12.396, -42.96, 10.981), (.066, -1, .108), 47.23),
    ("crest", "山花 · 双语旧行名与柱头", (-12.396, -42.75, 17.94), (-.117, -1, .034), 21.487),
)
X = -12.396
Y = -42.96
BACK = -39.147
PITCH = 4.289
STEP = 1.371
FOOT = 3.237
TOP = 13.744
HALL = [(-41.42, BACK), (17.22, BACK), (23.652, -18.628), (-36.32, -18.628), (-41.96, -34.23)]
WEST = [(-36.32, -18.628), (-22.03, -18.628), (.036, 8.473), (-16.961, 8.473), (-30.86, -3.52)]
EAST = [(7.08, -18.628), (23.652, -18.628), (32.129, 8.473), (17.269, 8.473)]
COURT = [(-22.03, -18.628), (7.08, -18.628), (17.269, 8.473), (.036, 8.473)]
GALLERY = [(-16.961, 8.473), (32.129, 8.473), (41.96, 39.9),
           (26.55, 26.72), (19.86, 28.89), (23.57, 43.46)]


def hall(site, web):
    stone = site.part("银行 · 外墙麻石", "paleGranite")
    cap = site.part("银行 · 石线", "jhGranite")
    deck = site.part("银行 · 屋面", "deck")
    skirt = site.part("银行 · 石台", "granite")
    glazing = site.part("中庭 · 自然采光顶", "tvGlass")
    iron = site.part("中庭 · 钢梁", "tvSteel")
    window = casement("原住宅 · 铁窗", web, 1.47, 2.316, cols=2, rows=(.702,),
                      frame="jhWindow", trim=.127, stone="jhGranite")
    for plan, height, visible in ((HALL, 15.119, (1, 3, 4)), (WEST, 14.866, (3, 4)), (EAST, 14.866, (1,))):
        stone.prism(plan, .029, height - .253)
        cap.prism(plan, height - .253, height)
        deck.prism(inset(plan, .368), height, height + .035)
        inner = inset(plan, .348)
        for i in range(len(plan)):
            cap.prism([plan[i - 1], plan[i], inner[i], inner[i - 1]], height - .02, height + .428)
        for i in visible:
            f = Front(plan[i], plan[(i + 1) % len(plan)])
            n = max(1, round(f.width / 3.657))
            for j in range(n):
                u = f.width / n * (j + .5)
                for z in (1.69, 6.996, 11.536):
                    window.poses.append(f.place(u, z))
                if j % 3 == 0:
                    f.box(cap, f.width * j / n + .254, height / 2, .529, .452, height)
            for z, h in ((.762, .297), (5.721, .189), (10.426, .138), (height - .399, .347)):
                f.box(cap, f.width / 2, z, f.width + .224, .638, h)
            if not web:
                for k in range(24):
                    f.box(skirt, f.width / 2, .836 + k * .581, f.width, .019, .023)
    window.link()

    for s in (-1, 1):
        x = X + s * 20.757
        slab(stone, x, -29.714, 5.349, 6.411, 15.104, 16.62)
        slab(cap, x, -29.714, 5.763, 6.824, 16.617, 16.818)
        for j in (-1, 0, 1):
            slab(iron, x + j * 1.756, -32.941, 1.284, .132, 15.584, 16.051)
    stone.prism(COURT, .035, 13.704)
    glazing.prism(COURT, 13.704, 14.107)
    for i in range(11):
        r = i / 10
        a, b, c, d = COURT
        for p, q, u, v in ((a, b, d, c), (a, d, b, c)):
            low = (*(x + (y - x) * r for x, y in zip(p, q)), 14.155)
            high = (*(x + (y - x) * r for x, y in zip(u, v)), 14.155)
            iron.beam(low, high, .174)
    # Broad front stairs and the dark air grilles below the original hall.
    slab(skirt, X, Y + 1.29, 34.847, 5.162, .052, STEP)
    _stairs(cap, X, Y - 1.257, 39.828, STEP, 3.138, 8)
    for k in (-3, -2, -1, 1, 2, 3):
        slab(iron, X + PITCH * k, BACK - .021, 2.281, .154, 1.924, 2.846)
        if not web:
            for j in range(5):
                slab(deck, X + PITCH * k, BACK - .094, 2.318, .131, 1.936 + .182 * j, 2.004 + .182 * j)
    for s in (-1, 1):
        wing = X + s * 22.653
        slab(stone, wing, BACK + .151, 12.48, 2.924, .024, 14.931)
        slab(cap, wing, BACK + .071, 12.57, 3.35, 14.651, 14.946)
        slab(cap, wing, BACK + .071, 12.633, 3.456, 14.11, 14.369)
        if not web:
            for k in range(24):
                slab(skirt, wing, BACK - 1.321, 12.48, .046, .882 + k * .571, .899 + k * .571)
        sash = casement("翼楼 · 黑钢窗", web, 1.314, 2.468, cols=3, rows=(.74,),
                        frame="plaqueInk", glass="jhWindow")
        for j in (-1, 0, 1):
            for z in (1.007, 6.223, 10.583):
                sash.poses.append(placement((wing + s * (j * 3.307 - 1.038), BACK - 1.326, z),
                                            scale=(1, 1, 1.379 if z < 2 else 1)))
        sash.link()
        x = X + s * 27.779
        slab(stone, x, BACK - .914, 2.318, 2.463, .029, 15.386)
        slab(cap, x, BACK - 1.125, 2.714, 2.668, 14.261, 14.55)
        slab(cap, x, BACK - 1.146, 2.657, 2.705, 15.379, 15.728)
        rosette(cap, x, BACK - 2.184, 12.654, .803, web)
        for k in (-1, 1):
            slab(cap, x + k * .945, BACK - 2.174, .173, .156, .224, 14.273)


def rosette(stone, x, y, z, radius, web):
    _disc(stone, (x, y, 0), 0, z, radius, -.067, .119, 12 if web else 32)
    if not web:
        _disc(stone, (x, y, 0), 0, z, radius * .22, -.216, -.054, 12)
        for i in range(16):
            a = tau * i / 16
            c, s = cos(a) * radius, sin(a) * radius
            stone.beam((x + .192 * c, y - .179, z + .192 * s), (x + .772 * c, y - .089, z + .772 * s),
                       radius * .134, radius * .173)


def colonnade(site, web):
    # The volutes of this building are replaced by square leaf reliefs.
    column = Repeat("保华街 · 巨柱")
    shaft = column.part("麻石拼柱", "paleGranite")
    base = column.part("柱础与束带", "jhGranite")
    white = column.part("中式纹样", "jhTrim")
    slab(shaft, 0, 0, 1.826, 1.846, STEP, FOOT)
    slab(base, 0, 0, 1.973, 1.982, STEP, STEP + .227)
    slab(base, 0, 0, 2.042, 2.061, FOOT - .201, FOOT)
    n = 14 if web else 36
    base.lathe([(.827, FOOT), (.867, FOOT + .13), (.812, FOOT + .254), (.679, FOOT + .373)], sides=n)
    shaft.lathe([(.677, FOOT + .336), (.661, 6.3), (.567, 13.044)], sides=n)
    base.lathe([(.592, 12.972), (.619, 13.064), (.749, 13.317), (.762, 13.503)], sides=n)
    slab(base, 0, 0, 1.639, 1.666, 13.474, TOP)
    for side in (-1, 1):
        rosette(white, side * .573, -.658, 13.308, .207, web)
        if not web:
            for j in range(9):
                a = j * pi / 9
                x, y = side * cos(a), side * sin(a)
                white.beam((x * .568, y * .568, 13.074), (x * .832, y * .832, 13.428), .201, .111)
    for j in range(8):
        column.poses.append(placement((X + (j - 3.5) * PITCH, Y, 0)))
    column.link()

    doors = casement("营业厅 · 两层通高券门", web, 2.96, 6.527, rise=1.439, cols=2, rows=(.41, .781),
                      frame="plaqueInk", trim=.175, sill=False)
    arch = casement("营业厅 · 半圆窗", web, 2.094, 3.916, rise=1.089, cols=3, rows=(.922,),
                    frame="plaqueInk", trim=.149)
    upper = casement("营业厅 · 高侧窗", web, 1.45, 2.43, cols=3, rows=(.743,), frame="ink")
    stone = site.part("主入口 · 窗间石带", "jhGranite")
    bronze = site.part("主入口 · 铭牌", "bronze")
    plate = site.part("主入口 · 门头", "qcScreen")
    for k in range(-3, 4):
        x = X + k * PITCH
        upper.poses.append(placement((x, BACK, 10.616)))
        if not k:
            doors.poses.append(placement((x, BACK, STEP)))
        else:
            arch.poses.append(placement((x, BACK, 4.615)))
        slab(stone, x + PITCH / 2, BACK - .045, .833, .433, 3.26, 13.55)
    slab(stone, X - PITCH * 3.5, BACK - .045, .833, .433, 3.26, 13.55)
    for sign in (-1, 1):
        slab(plate, X + sign * PITCH / 2, Y - .958, 1.257, .104, 2.121, 2.688)
    _section(stone, X, BACK, 0, [(-.211, 7.941), (.211, 7.941), (.611, 9.125), (-.611, 9.125)], -.232, 0)
    slab(plate, X, BACK - .118, 3.011, .203, 5.661, 6.228)
    if not web:
        raised_inscription(bronze, "武汉美术馆"[::-1], 0, BACK - .235, 5.945, .489, .000354, .031, center_x=X)
    for unit in (upper, doors, arch):
        unit.link()

def pediment(site, web):
    wall = site.part("山花 · 石雕", "paleGranite")
    trim = site.part("山花 · 悬檐与饰线", "jhGranite")
    shadow = site.part("山花 · 旧行名", "wtStone")
    light = site.part("山花 · 额枋铭文", "jhTrim")
    outer = Y - 1.042
    slab(wall, X, Y + 2.449, 32.617, 6.972, TOP, 17.819)
    for z, height, depth in ((13.813, .186, .28), (14.817, .257, .347), (15.116, .113, .229),
                             (17.014, .181, .416), (17.219, .145, .572), (17.435, .234, .769)):
        slab(trim, X, Y + 2.311, 32.884 + depth, 6.94 + depth, z, z + height)
    slab(wall, X, Y + 2.816, 31.542, 6.453, 17.728, 18.368)
    for j in range(8):
        x = X + PITCH * (j - 3.5)
        slab(trim, x, outer + .091, .626, .612, 15.132, 16.982)
        slab(wall, x, outer - .238, .256, .161, 15.542, 16.727)
        rosette(trim, x, outer - .266, 16.207, .244, web)
        if j < 2 or j > 5:
            rosette(trim, x, outer -.05, 14.342, .342, web)
    panes = Repeat("阁楼 · 交叉格窗")
    blue = panes.part("玻璃", "wtGlass")
    bar = panes.part("斜格", "ink")
    slab(blue, 0, -.037, 1.718, .097, 0, 1.118)
    for x in (-.832, 0, .832):
        slab(bar, x, -.095, .049, .075, 0, 1.141)
    for z in (0, .55, 1.1):
        slab(bar, 0, -.095, 1.712, .097, z, z + .054)
    if not web:
        for x in (-.832, 0):
            for z in (0, .55):
                for h in (-.273, .273):
                    bar.beam((x, -.112, z + .279 + h), (x + .832, -.112, z + .279 - h), .049)
    for i in range(7):
        x = X + (i - 3) * PITCH
        panes.poses.append(placement((x, outer, 15.513)))
    panes.link()
    if not web:
        lettering(light, "KINCHENG   BANKING   CORPORATION", X, outer - .042, 14.327, 12.321, .414, .142)
        for j in range(86):
            slab(trim, X + (j - 42.5) * .385, outer - .341, .174, .391, 16.819, 17.071)
    # Paired scrolls flanking the carved Chinese bank name.
    a = outer + .368
    slab(wall, X, a + 2.044, 8.559, 4.191, 17.693, 19.96)
    slab(trim, X, a + 2.044, 8.831, 4.635, 19.86, 20.146)
    _section(wall, X, a, 0, [(-4.381, 20.082), (4.381, 20.082), (0, 20.821)], -.321, 4.176)
    for side in (-1, 1):
        x = X + side * 4.127
        trim.beam((X, a - .315, 20.824), (X + side * 4.45, a - .315, 20.124), .176, .105)
        slab(trim, x, a - .132, .178, .278, 17.739, 19.948)
        pts = [(x + side * (2.845 * j / 14), 18.466 + .761 * (1 - sin(j * pi / 28))) for j in range(15)]
        path = sorted(pts)
        _section(wall, 0, a, 0, [(path[0][0], 17.819), (path[-1][0], 17.819), *reversed(path)], -.162, 1.396)
        for p, q in zip(pts, pts[1:]):
            trim.beam((p[0], a - .172, p[1]), (q[0], a - .172, q[1]), .184, .17)
        rosette(trim, x + side * 2.408, a - .185, 18.241, .327, web)
        if not web:
            for j in range(8):
                rosette(wall, x + side * (j * .222 + .297), a - .176,
                        18.568 - .456 * sin(j * pi / 10), .122, False)
    raised_inscription(shadow, "金城銀行", 0, a - .117, 19.053, 1.997, .001094, .084,
                       face_only=web, center_x=X)
    trim.cylinder(X, a + .491, 20.629, 20.997, .369, 14)
    shadow.cylinder(X, a + .491, 20.98, 24.487, .064, 8)


def hangings(web):
    # Removable exhibition banners, sized from the 2024 facade.
    banner = Repeat("保华街 · 展览挂旗")
    silk = banner.part("绛红垂幅", "jhRed")
    steel = banner.part("挑杆", "ink")
    motif = banner.part("朱砂纹", "vermilion")
    gold = banner.part("展标", "jhTrim")
    # The print is taut between the rods. Confine the folds to the hems so
    # even the smallest strokes sit on the fabric across its full width.
    hem = [(-1.176, .008), (-1.044, -.035), (-.97, -.024),
           (.97, -.024), (1.044, -.035), (1.176, .008)]
    silk.prism(hem + [(x, y + .04) for x, y in reversed(hem)], .018, 7.168)
    for z in (0, 7.149):
        slab(steel, 0, 0, 3.997, .127, z, z + .057)
    if not web:
        for x in (-.92, -.891, .891, .92):
            slab(motif, x, -.025, .021, .012, .127, 6.899)
        angles = [-1.16 + j * .115 for j in range(15)]
        arc = [(-.629 + r * cos(a), 2.664 + r * sin(a))
               for r, steps in ((1.514, angles), (1.426, reversed(angles))) for a in steps]
        _section(motif, 0, 0, 0, arc, -.031, -.019)
        raised_inscription(gold, "武汉美术馆"[::-1], 0, -.025, 5.846, .362, .000284, .008)
        lettering(gold, "WUHAN ART MUSEUM", 0, -.025, 5.534, 1.678, .133, .016)
        slab(gold, 0, -.025, 1.708, .016, 5.194, 5.223)
    for k in (-3, -2, -1, 1, 2, 3):
        banner.poses.append(placement((X + k * PITCH, Y + .35, 4.677)))
    banner.link()


def north(site, web):
    block = site.part("北馆 · 石板外墙", "granite")
    ribbon = site.part("北馆 · 玻璃幕墙", "tvGlass")
    bars = site.part("北馆 · 钢框与伸缩缝", "tvSteel")
    trim = site.part("北馆 · 窗框", "paleGranite")
    deck = site.part("北馆 · 屋面", "deck")
    block.prism(GALLERY, .042, 12.701)
    deck.prism(inset(GALLERY, .314), 12.694, 12.765)
    for i in range(1, len(GALLERY)):
        f = Front(GALLERY[i], GALLERY[(i + 1) % len(GALLERY)])
        w = f.width
        f.box(trim, w / 2, 12.676, w + .124, .292, .247)
        if not web:
            for j in range(1, round(w / 2.1)):
                f.box(bars, j * 2.1, 6.318, .021, .041, 12.61)
            for j in range(13):
                f.box(bars, w / 2, .877 + j * .923, w, .038, .023)
        if i in (1, 3, 5):
            start = 1.618 if i != 5 else 7.893
            length = w - start - (2.029 if i != 5 else 18.091)
            z = 4.461 if i == 3 else 8.127
            f.box(ribbon, start + length / 2, z, length, .285, 4.708, .114)
            count = max(2, round(length / 2.004))
            for j in range(count + 1):
                f.box(bars, start + length * j / count, z, .104, .19, 4.764, .279)
            for v in (-2.268, -.763, .763, 2.268):
                f.box(bars, start + length / 2, z + v, length, .192, .102, .268)
        if i in (2, 4):
            f.box(ribbon, w / 2, 2.127, w, .134, 4.25, .069)
            for j in range(6):
                f.box(bars, w * j / 6, 2.127, .129, .264, 4.27, .162)
    rooflights = site.part("北馆 · 天井顶窗", "tvGlass")
    slab(rooflights, 13.742, 15.092, 16.328, 7.284, 12.751, 13.104)
    for i in range(11):
        slab(bars, 5.629 + i * 1.628, 15.092, .089, 7.417, 13.071, 13.201)
    sign = Repeat("北馆 · 馆名")
    face = Front(GALLERY[4], GALLERY[5])
    name = sign.part("黑体馆名", "plaqueInk")
    # Seat the letters in the stone wall behind the panel joints.
    raised_inscription(name, "武汉美术馆"[::-1], 0, -.107, 0, 1.361, .001025, .123, face_only=web)
    if not web:
        lettering(name, "WUHAN ART MUSEUM", 0, -.059, -.948, 6.047, .279, .149)
    sign.poses.append(face.place(face.width / 2, 9.341))
    sign.link()


def build(web=False):
    site = Assembly("武汉美术馆汉口馆")
    terrain("保华街 · 台阶与铺地", [(-43.031, -48.392), (17.297, -48.392), (43.392, 41.203),
                            (26.17, 27.64), (21.13, 29.391), (24.99, 45.987),
                            (-31.782, -2.924), (-43.187, -33.751)])
    hall(site, web)
    colonnade(site, web)
    pediment(site, web)
    hangings(web)
    north(site, web)
    return site.finish()
