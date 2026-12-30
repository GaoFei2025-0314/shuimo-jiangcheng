"""昙华林 57 号 · 瑞典教区旧址. The street faces -Y, the hill rises to +Y.

Tripo captured the shopfront and the small wing at the lane, including a
fragment of canopy above the right roof. Fit the two wall planes and the
street eave. Reconstruct the uphill ensemble from the courtyard photographs.
The distances across the two courts are estimates, not a cadastral plan.
"""

from math import cos, pi, sin

from civic import _course, _head, _opening, _point, _section, _stairs
from gardens import Assembly, elevation_prism, loft, slab
from honglou import pitched
from industrial import copies, ground, shell
from mesh import Part, placement

REFERENCE = (31.2, -90, (1.65, -19.46, 4.06))
DIRECTION = (.465, -1, .608)
BACKDROP = (.757, .726, .668, 1)
EXPOSURE = -.115
SUN = (.64, .912, -1)
DETAILS = (
    ("street", "昙华林街屋 · 青砖封檐与木百叶", (-.42, -17.4, 4.56), (.478, -1, .202), 33.97),
    ("arcade", "附五号 · 双向石梯与十开间券廊", (2.46, 14.31, 7.96), (.281, -1, .49), 33.2),
)
STREET = -20.5
COURT = .62
TERRACE = 1.42
UPPER = 3.78
CENTER = 2.46
LOGGIA = 12.78


def _gable(site, x, y0, y1, w, eave, rise, web, *, grey=False):
    """Vertical gable screen with two projecting roof planes, fascia and ridge."""
    wall = site.part("青砖山墙" if grey else "山花", "cityBrick" if grey else "jhTrim")
    roof = site.part("小青瓦" if grey else "坡屋面", "qcSlate" if grey else "redPantile")
    wood = site.part("博风板", "qcScreen" if grey else "timber")
    r = w / 2
    _section(wall, x, y0, 0, [(-r, eave - .19), (r, eave - .19), (0, eave + rise)],
             0, y1 - y0)
    half = r + .25
    z = eave + rise + .12
    low = z - half * rise / r

    def p(u, v, h):
        return x + u, y0 + v, h

    front, back = -.29, y1 - y0 + .22
    shell(roof, [[p(u, v, h) for u, h in ((-half, low), (0, z), (half, low))]
                 for v in (front, back)], .15)
    wood.beam(p(0, front, z + .024), p(0, back, z + .024), .135)
    # Mitre the two bargeboards at the ridge without overlapping faces.
    slope = rise / r
    dz = .098 / (1 + slope**2)**.5
    dx = slope * dz
    tip = dz + slope * dx
    trim = [(x - half - dx, low - .12 + dz), (x - half + dx, low - .12 - dz),
            (x, z - .12 - tip), (x + half - dx, low - .12 - dz),
            (x + half + dx, low - .12 + dz), (x, z - .12 + tip)]
    elevation_prism(wood, trim, y0 + front - .0775, y0 + front + .0775)
    if not web:
        for s in (-1, 1):
            n = max(2, round(half / .18))
            for i in range(1, n):
                u = s * i * half / n
                h = z + (low - z) * i / n + .012
                roof.beam(p(u, front, h), p(u, back, h), .044)


def _shop_windows(poses, web, door=False, awning=False):
    kit = Assembly("临街 · 落地槅扇" if door else "小院 · 木花窗")
    frame = kit.part("红褐木框", "qcWood")
    hole = kit.part("内侧", "deepGlass")
    stone = kit.part("窗楣与踏步", "granite")
    w, h = (1.61, 2.48) if door else (1.12, 1.59)
    sill = .24 if door else 1.025
    z = sill + h / 2
    frame.box((0, -.032, z), (w, .123, h))
    hole.box((0, -.098, z), (w - .15, .065, h - .156))
    stone.box((0, -.096, sill - .07), (w + .31, .35, .157))
    frame.box((0, -.127, z), (.07, .057, h))
    if door:
        frame.box((0, -.124, sill + .25), (w, .078, .52))
        stone.box((0, -.255, sill - .191), (w + .41, .59, .125))
    if awning:
        shade = kit.part("遮阳篷", "chuLacquer")
        _section(shade, 0, 0, pi / 2, [(-.77, 2.8), (.015, 2.8), (.015, 3.248), (-.77, 2.942)],
                 -.5 * w - .14, .5 * w + .14)
    if not web:
        frame.box((0, -.141, sill + h - .45), (w - .07, .058, .054))
        for s in (-1, 1):
            frame.box((s * w * .235, -.13, z), (.026, .041, h - .043))
            for j in range(7 if not door else 4):
                frame.box((s * .25 * w, -.143, sill + (.7 if door else .24) + j * .14),
                          (w * .47, .053, .032))
    copies(kit, poses)


def _shops(site, web):
    brick = site.part("五十七号 · 青砖店屋", "cityBrick")
    roof = site.part("五十七号 · 青灰瓦", "qcSlate")
    ridge = site.part("封火墙压顶", "paleGranite")
    frame = site.part("木格气楼与檐枋", "timber")
    glass = site.part("气楼 · 阴影", "shadow")
    # The long lower eave runs uninterrupted in front of three higher roofs.
    # The west end bay is a through passage from the lane to the court.
    for lo, hi, z in ((-8.4, -8.11, 0), (-8.11, -6.52, 2.733), (-6.52, 12.8, 0)):
        slab(brick, (lo + hi) / 2, -14.61, hi - lo, 11.78, z, 3.56)
    _stairs(ridge, -7.315, -11.92, 1.62, .564, 1.05, 4, .055)
    slab(ridge, -7.315, -9.621, 1.608, 4.6, .055, COURT - .004)
    _stairs(ridge, -12.98, -17.54, 2.61, .366, .776, 3, .055)
    slab(ridge, -12.98, -17.32, 2.63, .629, .055, .411)
    slab(brick, 2.2, -13.26, 21.16, 9.04, 3.54, 4.235)
    slab(frame, 2.2, -20.675, 21.34, .41, 3.369, 3.54)
    shell(roof, [[(x, y, z) for x in (-8.46, 12.86)]
                 for y, z in ((-21.06, 3.586), (-17.525, 4.313))], .145)
    _course(roof, [(4.183, 21.4, 9.61), (4.35, 21.4, 9.61), (5.93, 21.38, .11)], 2.2, -13.29)
    _course(roof, [(4.341, 7.95, 10.1), (4.54, 7.95, 10.1), (6.465, .16, 2.19)], 2.4, -13.29)
    for sx in (-1, 1):
        for sy in (-1, 1):
            roof.beam((2.4 + sx * 3.963, -13.29 + sy * 5.04, 4.54),
                      (2.4 + sx * .08, -13.29 + sy * 1.095, 6.493), .157)
        x = 2.2 + sx * 10.534
        profile = [(-7.8, 3.7), (-7.8, 4.03), (-6.54, 3.83), (-4.58, 4.41),
                   (0, 6.08), (4.68, 4.35), (4.68, 3.7)]
        _section(brick, x, -13.29, pi / 2, list(reversed(profile)), -.116, .116)
        for (a, b), (c, d) in zip(profile[1:-2], profile[2:-1]):
            ridge.beam((x, a - 13.29, b), (x, c - 13.29, d), .244, .126)
    # Cross gables flank a taller, shuttered timber monitor.
    for x, width in ((-4.91, 5.46), (9.33, 5.91)):
        _gable(site, x, -17.74, -13.16, width, 4.31, 1.21, web, grey=True)
    slab(frame, 2.15, -16.1, 3.65, 3.2, 4.59, 5.81)
    _gable(site, 2.15, -17.7, -14.45, 3.65, 5.79, .72, web, grey=True)
    glass.box((2.15, -17.735, 5.239), (3.526, .1, 1.008))
    for i in range(6):
        frame.box((.42 + i * .692, -17.82, 5.23), (.085, .11, 1.12))
    if not web:
        for i in range(9):
            frame.box((2.15, -17.817, 4.85 + .096 * i), (3.52, .062, .042))
        for i in range(128):
            x = -8.33 + .166 * i
            roof.beam((x, -21.076, 3.594), (x, -17.565, 4.32), .044)
        # Broken stretcher courses between the timber frames.
        bricks = site.part("青砖 · 丁顺错缝", "cityShade")
        for row in range(23):
            for j in range(62):
                x = -8.124 + j * .331 + .157 * (row % 2)
                z = .233 + .136 * row
                if -8.27 < x < -6.312 and z < 2.94:
                    continue
                if sin(j * 2.479 + row * 4.216) > -.224:
                    continue
                offset = (x + 7.34) / 2.12
                i = round(offset)
                is_door = i in (4, 6, 8)
                if abs(offset - i) < (.465 if is_door else .364) and (.13 if is_door else .886) < z < 2.787:
                    continue
                bricks.box((x, STREET, z), (.312, .021, .114))
    doors, windows, covered = [], [], []
    for i in range(1, 10):
        pose = placement((-7.34 + 2.12 * i, STREET, 0))
        (doors if i in (4, 6, 8) else windows).append(pose)
    for s in (-1, 1):
        for j in (-3.79, 0, 3.74):
            pose = placement((2.2 + s * 10.6, -14.64 + j, .24 if j else 0), s * pi / 2)
            (covered if j else doors).append(pose)
    covered.extend(placement((x, -8.72, .44), pi) for x in (-5.1, -2.49, .17, 2.83, 9.96))

    # Small courtyard return and two-storey shop beside the narrow west lane.
    slab(brick, 6.52, -8.35, 4.12, 3.62, .1, 3.99)
    _gable(site, 6.52, -10.47, -6.5, 4.12, 3.94, 1.1, web, grey=True)
    doors.append(placement((6.52, -6.54, .43), pi))
    slab(brick, -12.98, -12.76, 6.24, 8.54, .04, 6.41)
    _gable(site, -12.98, -17.03, -8.49, 6.24, 6.33, 1.66, web, grey=True)
    for y, a in ((-17.03, 0), (-8.49, pi)):
        for level in (.18, 3.16):
            doors.append(placement((-12.98, y, level), a))
            covered.extend(placement((x, y, level), a) for x in (-15.012, -10.95))
        slab(ridge, -12.98, y - .476 * cos(a), 2.67, 1.024, 3.27, 3.475)
        for x in (-14.17, -13.57, -12.98, -12.39, -11.79):
            slab(frame, x, y - .94 * cos(a), .072, .072, 3.44, 4.35)
        slab(frame, -12.98, y - .94 * cos(a), 2.63, .1, 4.277, 4.39)
    windows.extend(placement((-16.1, y, z), -pi / 2) for y in (-15.06, -12.76, -10.46) for z in (.2, 3.1))
    _shop_windows(doors, web, True, True)
    _shop_windows(covered, web, awning=True)
    _shop_windows(windows, web)


def _arcade(centers, posts, pitch, height, rise, web, *, timber=False, entrances=()):
    """Open, two-storey arcade. Place the posts once, including shared corners."""
    pale = "paleGranite" if timber else "jhTrim"
    kit = Assembly("附三号 · 木栏券廊" if timber else "附五号 · 石栏券廊")
    plaster = kit.part("拱墙", pale)
    trim = kit.part("凸起线脚", "enamelWhite")
    rail = Part("券廊 · 栏杆", "timber" if timber else "jhTrim")
    jamb = .59 if timber else .518
    opening = pitch - jamb
    spring = height - rise - .61
    arc = _head(_opening(0, opening, 0, spring, rise), 6 if web else 16)
    _section(plaster, 0, 0, 0, [*arc, (opening / 2, height), (-opening / 2, height)], -.234, .234)
    if not web:
        outside = _head(_opening(0, opening + .262, 0, spring, rise + .135), 16)
        _section(trim, 0, 0, 0, [*arc, *reversed(outside)], -.323, -.212)
        trim.box((0, -.321, spring + rise + .03), (.202, .158, .316))
    rail.box((0, .019, .93), (opening + .03, .116, .108))
    count = 5 if web else (12 if timber else 7)
    for i in range(count):
        x = (i - (count - 1) * .5) * opening / (count + 1)
        width = .062 if timber else .119
        if web:
            slab(rail, x, .019, width, .097, .025, .91)
        else:
            _course(rail, [(z, width * k, width * k) for z, k in (
                (0, 1.08), (.13, 1.26), (.22, .78), (.63, 1.32), (.73, .63), (.87, .84), (.92, 1.19)
            )], x, .019)
    copies(kit, centers)
    rail.instance([pose for i, pose in enumerate(centers) if i not in entrances])
    piers = Assembly("券廊方柱")
    pier = piers.part("墩身", pale)
    cap = piers.part("柱头", "enamelWhite")
    slab(pier, 0, 0, jamb, jamb, 0, height + .01)
    slab(cap, 0, 0, jamb + .165, jamb + .165, spring - .16, spring + .042)
    if not web:
        slab(cap, 0, 0, jamb + .212, jamb + .212, spring - .053, spring + .043)
        slab(cap, 0, 0, jamb + .113, jamb + .113, .017, .306)
    copies(piers, posts)


def _windows(poses, web):
    kit = Assembly("院内 · 百叶窗")
    wood = kit.part("木窗", "qcScreen")
    glass = kit.part("暗部", "deepGlass")
    wood.box((0, -.013, 1.205), (1.266, .148, 2.203))
    glass.box((0, -.088, 1.205), (1.078, .084, 2.006))
    wood.box((0, -.136, 1.205), (.072, .061, 2.085))
    if not web:
        wood.box((0, -.14, 1.985), (1.173, .069, .103))
        for i in range(8):
            wood.box((0, -.132, .44 + .172 * i), (1.075, .059, .054))
    copies(kit, poses)


def _stair(site, web):
    """A short common flight splits into two stone flights rising outwards."""
    base = site.part("双跑外梯 · 石墙", "jhGranite")
    rail = site.part("双跑外梯 · 瓶柱", "jhTrim")
    tread = site.part("双跑外梯 · 压顶", "paleGranite")
    mid = 2.022
    _stairs(tread, CENTER, 8.939, 2.93, mid - TERRACE - .011, 1.18, 4, TERRACE)
    slab(base, CENTER, 9.85, 2.93, 1.713, TERRACE, mid)
    for s in (-1, 1):
        start, end = 1.43, 4.346
        step = (UPPER - mid) / 11
        for i in range(11):
            x = CENTER + s * (start + (end - start) * (i + .5) / 11)
            z = mid + step * (i + 1)
            slab(base, x, 9.85, (end - start) / 11 + .009, 1.72, TERRACE, z)
            if not web:
                slab(tread, x, 9.85, .358, 1.74, z - .06, z + .024)
        x = CENTER + s * 5.489
        slab(base, x, 10.92, 2.318, 3.903, TERRACE, UPPER - .011)
        rail.box((x, 9.02, UPPER + .915), (2.331, .153, .112))
        for i in range(7):
            slab(rail, x + (i - 3) * .351, 9.02, .138, .139, UPPER, UPPER + .894)
        for h in (.097, .986):
            rail.beam((CENTER + s * start, 9.025, mid + h),
                      (CENTER + s * end, 9.025, UPPER + h), .149)
        for i in range(12):
            t = i / 11
            x = CENTER + s * (start + (end - start) * t)
            z = mid + t * (UPPER - mid)
            slab(rail, x, 9.025, .126, .146, z + .071, z + .991)
        rail.box((CENTER + s * 6.551, 10.814, UPPER + .915), (.138, 3.78, .122))
        for i in range(10):
            slab(rail, CENTER + s * 6.551, 9.02 + i * .401, .13, .137, UPPER, UPPER + .916)


def _cloister(site, web, windows):
    walls = site.part("附五号 · 毛面粉墙", "jhGranite")
    trim = site.part("分层腰线", "jhTrim")
    roof = site.part("通长屋脊", "redPantile")
    shade = site.part("百叶与烟道", "qcScreen")
    h = 3.87
    eave = UPPER + h * 2
    back = 22.86
    slab(walls, CENTER, 18.82, 25.88, 8.08, TERRACE, eave)
    for i in range(3):
        z = UPPER + i * h
        slab(trim, CENTER, 19.06, 26.54, 8.342, z - .153, z + .016)
    # Main mass, recessed six-bay centre and two two-bay cross gables.
    for cx, pitch, count, front in ((CENTER, 2.2, 6, LOGGIA),
                                    (CENTER - 9.8, 3.2, 2, LOGGIA - 1.08),
                                    (CENTER + 9.8, 3.2, 2, LOGGIA - 1.08)):
        w = count * pitch
        slab(walls, cx, (front + 14.87) / 2, w, 14.87 - front + .47, TERRACE, UPPER)
        centers, posts = [], []
        for k in range(3):
            z = UPPER + k * h
            depth = 15.23 - front
            slab(trim, cx, 14.889 - depth / 2, w + .428 if count == 2 else w - .428,
                 depth, z - .153, z + .016)
            if k == 2:
                break
            for i in range(count + 1):
                x = cx + pitch * (i - count / 2)
                posts.append(placement((x, front, z)))
                if i < count:
                    centers.append(placement((x + pitch / 2, front, z)))
                    windows.append(placement((x + pitch / 2, 14.78, z + .296)))
                    windows.append(placement((x + pitch / 2, back, z + .452), pi))
        _arcade(centers, posts, pitch, h, .466 if count == 6 else .412, web,
                entrances=(0, 5) if count == 6 else ())
        for s in (-1, 1):
            windows.append(placement((cx + s * pitch * .59, front - .235, TERRACE + .262),
                                     scale=(.91, 1, .76)))
        if count == 2:
            _gable(site, cx, front - .272, 18.38, w + .34, eave - .02, 3.17, web)
            shade.box((cx, front - .314, eave + 1.34), (.913, .16, .865))
            trim.box((cx, front - .404, eave + 1.34), (.061, .121, .905))
            # The little hood projects over the shutters. Its return seats
            # 22.5 mm into the gable at front - .272.
            trim.box((cx, front - .385, eave + 1.934), (1.2, .271, .149))
            if not web:
                trim.box((cx, front - .352, eave + 1.853), (1.123, .226, .056))
                shutters = site.part("山花 · 木百叶", "qcWood")
                for s in (-1, 1):
                    shutters.box((cx + s * .452, front - .387, eave + 1.34), (.062, .086, .895))
                    shutters.box((cx, front - .385, eave + 1.34 + s * .428), (.945, .103, .061))
                    for i in range(-4, 5):
                        shutters.box((cx + s * .225, front - .4, eave + 1.34 + i * .084),
                                     (.403, .053, .041))
    _course(roof, [(eave, 27.2, 11.92), (eave + .145, 27.2, 11.92),
                   (15.71, 21.01, .106)], CENTER, 17.61)
    for s in (-1, 1):
        x = CENTER + s * 3.15
        slab(walls, x, 13.98, 1.34, 2.22, eave + .74, eave + 2.12)
        _gable(site, x, 12.87, 15.24, 1.34, eave + 2.04, .796, web)
        shade.box((x, 12.801, eave + 1.48), (.908, .162, 1.148))
        trim.box((x, 12.717, eave + 1.48), (.081, .099, 1.146))
        # The balcony returns across a final arch above each end wall.
        side = s * pi / 2
        flank = CENTER + s * 13
        poses = [placement((flank, 13.227, z), side) for z in (UPPER, UPPER + h)]
        piers = [placement((flank, 14.754, z), side) for z in (UPPER, UPPER + h)]
        _arcade(poses, piers, 3.054, h, .414, web)
        for y in (16.1, 18.72, 21.3):
            for z in (TERRACE + .27, UPPER + .44, UPPER + h + .44):
                windows.append(placement((CENTER + s * 12.94, y, z), s * pi / 2, (1, 1, .78 if z < UPPER else 1)))
    for x in (CENTER - 6.48, CENTER, CENTER + 6.48):
        slab(walls, x, 18.81, .616, .794, 14.39, 16.014)
        slab(trim, x, 18.81, .786, .927, 15.953, 16.137)
        for dy in (-.2, .2):
            shade.cylinder(x, 18.81 + dy, 16.137, 16.397, .105, 6)
    if not web:
        for i in range(1, 146):
            x = (i / 146 - .5) * 27.2
            t = min(1, (13.6 - abs(x)) / 3.095)
            for s in (-1, 1):
                roof.beam((CENTER + x, 17.61 + s * 5.96, eave + .154),
                          (CENTER + x, 17.61 + s * (5.96 - t * 5.907), eave + .154 + t * 4.045), .047)
    _stair(site, web)


def _gallery(site, web, windows):
    wall = site.part("附三号 · 西侧小楼", "paleGranite")
    cap = site.part("楼板与檐部", "jhTrim")
    x, y = -10.69, .244
    w, d = 12.51, 11.4
    h, z0 = 3.99, 1.063
    slab(wall, x, y, w + .65, d + .65, COURT, z0)
    slab(wall, x - 1.068, y + 1.06, w - 1.74, d - 1.73, z0, z0 + h * 2)
    for k in range(3):
        z = z0 + h * k
        slab(cap, x, y, w + .86, d + .86, z - .176, z + .022)
    # Five arches across the front, four facing the court.
    for a, n, span, face in ((0, 5, w, (x, y - d / 2)), (pi / 2, 4, d, (x + w / 2, y))):
        centers, posts = [], []
        for k in range(2):
            z = z0 + k * h
            for i in range(n + 1):
                u = span * (i / n - .5)
                if i or not a:
                    posts.append(placement(_point(*face, a, u, 0, z)))
                if i < n:
                    mid = u + span / n / 2
                    centers.append(placement(_point(*face, a, mid, 0, z), a))
                    if (not a and i < n - 1) or (a and i):
                        windows.append(placement(_point(*face, a, mid, 1.928 if a == 0 else 1.938, z + .24), a))
            for i in (-1, 0, 1):
                p = _point(*face, a, i * 3.03, (w + .198 if a else d + .195), z + .436)
                windows.append(placement(p, pi + a))
        _arcade(centers, posts, span / n, h, .752, web, timber=True, entrances=(2,) if not a else ())
    pitched(site, "附三号", x, y, w + 1.66, d + 1.59, z0 + h * 2 + .124, 2.59, 2.46, web)
    slab(wall, x - 1.18, y + .69, 1.4, .68, 10.72, 12.6)
    slab(cap, x - 1.18, y + .69, 1.62, .84, 12.436, 12.657)
    for dx in (-.44, 0, .44):
        cap.cylinder(x - 1.18 + dx, y + .69, 12.64, 12.99, .129, 8)
    _stairs(wall, x, y - d / 2 - .29, 2.12, z0 - COURT, .83, 3, COURT)


def _garden(site, web, windows):
    masonry = site.part("院落 · 青石铺地", "paleGranite")
    stone = site.part("院落 · 驳岸与石凳", "granite")
    trunk = site.part("庭树 · 树干", "weatheredAshlar")
    leaves = site.part("庭树 · 树冠", "pineNeedles")
    slab(masonry, 0, 8.471, 37.7, 31.66, .045, COURT)
    slab(masonry, 0, 15.22, 37.37, 17.93, COURT - .045, TERRACE)
    _stairs(stone, 12.698, -7.407, 9.34, COURT - .068, 1.061, 4, .055)
    _stairs(stone, -12.974, -7.407, 3.103, COURT - .068, 1.061, 4, .055)
    _stairs(stone, 5.74, 6.145, 18.49, TERRACE - COURT - .013, 1.413, 5, COURT)
    brick = site.part("院内小屋", "cityBrick")
    slab(brick, 3.343, -.403, 8.2, 6.7, COURT, 3.76)
    pitched(site, "内院小屋", 3.343, -.403, 9.03, 7.59, 3.874, 1.569, 2.458, web)
    for x in (.93, 3.34, 5.75):
        windows.extend((placement((x, -3.753, .776)), placement((x, 2.947, .776), pi)))
    for y in (-2.076, 1.224):
        windows.extend((placement((7.443, y, .857), pi / 2), placement((-.757, y, .857), -pi / 2)))
    for s in (-1, 1):
        slab(stone, 3.343, -.403 + s * 3.73, 8.226, .704, COURT - .053, .795)
    for x, y, z, r in ((-2.645, -4.381, COURT, 1.173), (12.447, -.647, COURT, .898),
                        (16.773, 5.065, COURT, .766), (-14.756, 10.27, TERRACE, 1.094),
                        (-15.789, 19.741, TERRACE, 1.21), (-17.08, -19.06, .055, .775)):
        stone.cylinder(x, y, z - .026, z + .265, 1.35 * r, 9)
        leaves.cylinder(x, y, z + .235, z + .408, 1.236 * r, 9)
        trunk.beam((x, y, z + .25), (x + .092, y - .136, z + 3.65 * r), .297 * r)
        for i in range(3 if web else 7):
            angle = 2.39 * i + x
            u, v = .987 * r * cos(angle), 1.151 * r * sin(angle)
            h = z + r * (5.08 + .89 * cos(i * 1.26))
            trunk.beam((x + .068, y - .088, z + 2.53 * r), (x + u, y + v, h), .146 * r)
            rings = []
            n = 6 if web else 11
            levels = ((.69, -1.25), (1.63, -.36), (1.39, .672), (.576, 1.246))
            for radius, dz in levels:
                ring = []
                for j in range(n):
                    a = (j + dz * .214) * 2 * pi / n
                    stretch = 1 + .16 * sin(7.33 * a + x + 3.42 * dz)
                    ring.append((x + u + r * radius * stretch * cos(a),
                                 y + v + r * radius * stretch * sin(a), h + r * dz + .21 * cos(a * 3.2 + i)))
                rings.append(ring)
            loft(leaves, rings)
    for x in (-6.136, -1.681, 2.752, 6.838, 11.728):
        slab(stone, x, -21.156, 1.18, .73, .055, .495)
        if web:
            slab(leaves, x, -21.156, 1.094, .599, .47, .765)
        else:
            for dx in (-.356, 0, .355):
                leaves.lathe([(.165, .471), (.259, .608), (.18, .856), (.048, .907)],
                             (x + dx, -21.156, 0), sides=7)
    # A single slatted bench, set under the right-hand shop window.
    for x in (9.82, 11.014):
        slab(trunk, x, -21.18, .096, .477, .055, .444)
        slab(trunk, x, -21, .073, .068, .428, .822)
    for i in range(3):
        slab(trunk, 10.412, -21.32 + .13 * i, 1.54, .118, .405, .467)
        slab(trunk, 10.412, -21, 1.54, .057, .493 + .117 * i, .592 + .117 * i)


def build(web=False):
    site = Assembly("昙华林 · 瑞典教区旧址")
    ground("昙华林 · 街巷与坡院", 39, 50)
    windows = []
    _shops(site, web)
    _gallery(site, web, windows)
    _cloister(site, web, windows)
    _garden(site, web, windows)
    _windows(windows, web)
    return site.finish()
