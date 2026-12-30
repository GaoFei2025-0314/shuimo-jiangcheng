"""铁门关 · 洗马长街三券城门与重檐歇山关楼。

The documented 26 m height sets the scale. The two elevations determine
the openings and the 15 m split at the walk. Widths/depths are estimated.
The Tripo mesh has street debris on its right edge; register on the central
arch, not on the extremities of the scan.
"""

from math import pi, cos, sin, sqrt

from gardens import Assembly, slab
from mesh import placement
from roofwork import dougong, tablet, swept, xieshan

REFERENCE = (49.58, -90, (-1.905, 0.112, 0))
DIRECTION = (0.423, -1, 0.234)
DETAILS = (
    ("arches", "洗马长街 · 三券与石额", (0, 0, 12.833), (-0.078, -1, 0.022), 48.953),
    ("hall", "铁门关 · 重檐与开敞翼廊", (0, -1.673, 19.792), (0.163, -1, 0.106), 31.64),
)
BACKDROP = (0.862, 0.782, 0.651, 1)
SUN = (0.63, 0.866, -1)
EXPOSURE = -0.109
CROWN = 15.0
INNER = 10.967
EDGE = 21.806
OFFSET = 15.56


def depth(center, h):
    """The outer two portals sit behind the central opening on both sides."""
    return (8.586 - 0.0762 * h) if center else (7.154 - 0.0516 * h)


def relief(part, outline, center, near, far, side):
    """Extrude the x/z outline along Y following the inward batter."""
    n = len(outline)
    pts = [(x, side * (depth(center, z) + offset), z) for offset in (far, near) for x, z in outline]
    faces = [tuple(range(n)), tuple(reversed(range(n, n * 2)))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, i + n, j + n, j))
    if side > 0:
        faces = [face[::-1] for face in faces]
    part.solid(pts, faces)


def band(part, x1, x2, z1, z2, center, side, raise_by=0.076):
    relief(part, [(x1, z1), (x2, z1), (x2, z2), (x1, z2)], center, -0.012, raise_by, side)


def ring(part, x, z, r, w, center, side, web, raise_by=0.143):
    count = (16 if center else 10) if web else (33 if center else 19)
    for j in range(count):
        gap = 0.0 if web else 0.017
        a = pi * (j + gap) / count
        b = pi * (j + 1 - gap) / count
        outline = [
            (x + size * cos(t), z + size * sin(t)) for size, t in [(r, a), (r + w, a), (r + w, b), (r, b)]
        ]
        relief(part, outline, center, -0.011, raise_by, side)


def limits(x, z):
    middle = INNER - 0.092 * z
    edge = EDGE - 0.051 * z
    if x == 0:
        return -middle, middle
    if x < 0:
        return -edge, -middle + 0.029
    return middle - 0.029, edge


def courses(site, x, spring, r, w, side):
    """Running bond in shallow relief, trimmed against the outer arch stones."""
    face = site.part("城台 · 砂岩错缝", "brownAshlar")
    worn = site.part("城台 · 深砂岩", "weatheredAshlar")
    center = x == 0
    for k in range(42):
        bottom = k * 0.343 + 0.039
        top = bottom + 0.329
        a, b = limits(x, top)
        if not center:
            if x < 0:
                b = limits(x, bottom)[1] - 0.046
            else:
                a = limits(x, bottom)[0] + 0.046
        radius = sqrt(max(0, (r + w - 0.038) ** 2 - max(0, bottom - spring) ** 2))
        spans = [(a, x - radius), (x + radius, b)] if radius > 0.01 else [(a, b)]
        pitch = 0.894 + 0.126 * sin(2.88 * k)
        if center:
            # Turn the bond around the outer ends of the two side walls.
            sign = side
            pos = -depth(False, top)
            while pos < depth(False, top) - 0.061:
                stop = min(pos + pitch, depth(False, top))
                part = worn if sin(2.84 * pos + 1.324 * k) > 0.64 else face
                h = (top + bottom) / 2
                part.box(
                    ((EDGE - 0.051 * h) * sign, (pos + stop) / 2, h),
                    (0.064, stop - pos - 0.019, top - bottom),
                )
                pos = stop
        for start, end in spans:
            pos = start
            while pos < end - 0.049:
                right = min(end, pos + (pitch * 0.576 if k % 2 and pos == start else pitch))
                band(
                    worn if sin(pos * 3.454 + 1.348 * k) > 0.68 else face,
                    pos + 0.009,
                    right - 0.008,
                    bottom,
                    top,
                    center,
                    side,
                    0.021 + 0.016 * cos(pos * 7.92 + k),
                )
                pos = right


def slit(site, x, side, web):
    jamb = site.part("箭窗 · 窗券", "brownAshlar")
    shade = site.part("箭窗 · 窗洞", "plaqueInk")
    grid = site.part("箭窗 · 栏栅", "timber")
    z0, spring, r = 10.259, 11.725, 0.535
    outline = [(x - r, z0), (x + r, z0)] + [
        (x + r * cos(j * pi / 10), spring + r * sin(j * pi / 10)) for j in range(11)
    ]
    relief(shade, outline, False, 0.027, 0.073, side)
    band(jamb, x - r - 0.199, x + r + 0.199, z0 - 0.144, z0, False, side, 0.174)
    for s in (-1, 1):
        u = x + s * (r + 0.082)
        band(jamb, u - 0.097, u + 0.096, z0, spring, False, side, 0.159)
    ring(jamb, x, spring, r - 0.019, 0.204, False, side, web, 0.189)
    if not web:
        for j in range(-3, 4):
            u = x + j * 0.14
            band(grid, u - 0.024, u + 0.024, z0, spring + sqrt(r * r - (j * 0.14) ** 2), False, side, 0.124)
        for h in (10.629, 11.766):
            band(grid, x - r, x + r, h, h + 0.063, False, side, 0.143)


def portal(site, web, x):
    center = x == 0
    r, spring, w = (7.532, 2.928, 0.841) if center else (2.938, 4.082, 0.593)
    masonry = site.part("城台 · 券洞通廊", "brownAshlar" if web else "weatheredAshlar")
    ringstone = site.part("城台 · 券石", "stone")
    skirting = site.part("城台 · 门脚", "granite")
    count = (24 if center else 14) if web else (66 if center else 38)
    a, b = limits(x, 0)
    c, d = limits(x, 14.726)
    vault = [(x - r * cos(j * pi / count), spring + r * sin(j * pi / count)) for j in range(count + 1)]
    outline = [(a, 0), (x - r, 0), *vault, (x + r, 0), (b, 0), (d, 14.726), (c, 14.726)]
    n = len(outline)
    pts = [(u, side * depth(center, z), z) for side in (-1, 1) for u, z in outline]
    faces = [tuple(range(n)), tuple(reversed(range(n, n * 2)))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, i + n, j + n, j))
    masonry.solid(pts, faces)
    for side in (-1, 1):
        if not web:
            courses(site, x, spring, r, w, side)
        ring(ringstone, x, spring, r, w, center, side, web)
        for sign in (-1, 1):
            u = x + sign * (r + w / 2)
            band(ringstone, u - w / 2, u + w / 2, 0, spring, center, side, 0.14)
            left, right = limits(x, 1.867)
            if sign < 0:
                right = x - r
            else:
                left = x + r
            band(skirting, left, right, 0.014, 1.683, center, side, 0.163)
            band(ringstone, left, right, 1.683, 1.929, center, side, 0.192)
            if not web:
                for j in range(1, 3):
                    band(ringstone, left, right, j * 0.542, j * 0.542 + 0.027, center, side, 0.174)
        if not center:
            for u in (-1.532, 1.532):
                slit(site, x + u, side, web)
        else:
            title = site.part("铁门关 · 门额基座", "brownAshlar")
            band(title, -1.861, 1.861, 11.746, 13.388, True, side, 0.207)
            tablet(
                site,
                web,
                "鐵門關",
                (0, -depth(True, 12.54) - 0.253, 12.54),
                3.448,
                1.43,
                side=0 if side < 0 else 2,
                face="stone",
                letters="ink",
                trim="deck",
            )
        # Dress the soffit right through to the far opening.
        if not web:
            for j in range(1, 9):
                u = depth(center, 0) * side * (j / 9)
                for p1, p2 in zip(vault, vault[1:]):
                    f = site.part("城台 · 券腹砌缝", "deck")
                    f.beam((p1[0], u, p1[1]), (p2[0], u, p2[1]), 0.039, 0.036)
    length = d - c
    mid = (c + d) / 2
    reach = depth(center, 14.726)
    slab(ringstone, mid, 0, length + 0.254, reach * 2 + 0.311, 14.563, 14.844)
    slab(masonry, mid, 0, length + 0.021, reach * 2 + 0.041, 14.813, CROWN)
    return c, d, reach


def rampart(site, web):
    blocks = site.part("城台 · 垛墙", "brownAshlar")
    cap = site.part("城台 · 压顶", "deck")
    for x in (-OFFSET, 0, OFFSET):
        a, b, reach = portal(site, web, x)
        count = 8 if x == 0 else 5
        pitch = (b - a) / count
        for side in (-1, 1):
            y = side * (reach - 0.22)
            slab(blocks, (a + b) / 2, y, b - a, 0.567, 14.947, 15.386)
            for i in range(count):
                u = a + (i + 0.5) * pitch
                slab(blocks, u, y, pitch * 0.746, 0.551, 15.377, 16.044)
                if not web:
                    slab(cap, u, y, pitch * 0.763, 0.578, 16.014, 16.093)
            if x == 0 and not web:
                for i in range(5):
                    band(blocks, a, b, 14.953 + i * 0.076, 14.998 + i * 0.076, True, side, 0.061)
    for s in (-1, 1):
        x = s * 20.759
        slab(blocks, x, 0, 0.541, 12.227, 14.96, 15.383)
        for j in range(6):
            slab(blocks, x, (j - 2.5) * 2.023, 0.53, 1.534, 15.359, 16.037)
        for t in (-1, 1):
            slab(blocks, s * 9.535, t * 6.937, 0.54, 1.137, 14.949, 15.744)


def louvres(site, web, w, y, low, high, xs):
    post = site.part("关楼 · 槅扇", "timber")
    window = site.part("关楼 · 窗心", "plaqueInk")
    for a, b in zip(xs, xs[1:]):
        cx = (a + b) / 2
        span = b - a - 0.233
        slab(window, cx, y, span, 0.187, low, high)
        for z in (low + 0.069, high - 0.069):
            post.box((cx, y - 0.082, z), (span + 0.087, 0.112, 0.16))
        panels = max(2, round(span / w))
        if panels % 2:
            panels += 1
        for i in range(panels + 1):
            u = cx + span * (i / panels - 0.5)
            slab(post, u, y - 0.133, 0.077, 0.109, low, high)
            if web or not i:
                continue
            for j in range(1, 4):
                slab(post, u - j * span / (panels * 4), y - 0.104, 0.031, 0.052, low + 0.079, high - 0.078)
            for j in range(1, 7):
                z = low + (high - low) * j / 7
                post.box((u - span / (2 * panels), y - 0.144, z), (span / panels, 0.057, 0.047))
        if not web:
            for i in range(panels):
                u = cx + span * ((i + 0.5) / panels - 0.5)
                for j in range(2):
                    mid = low + (j + 0.5) * (high - low) / 2
                    post.box((u, y - 0.16, mid), (span / panels, 0.077, 0.074))


def beamwork(site, web, label, xs, y, base, eave, r, heads=True):
    red = site.part(label + " · 朱漆", "vermilion")
    pier = site.part(label + " · 柱础", "stone")
    frame = site.part(label + " · 彩枋", "cobalt")
    block = site.part(label + " · 斗栱", "patina")
    for x in xs:
        red.cylinder(x, y, base, eave - 0.221, r, 8 if web else 18)
        if not web:
            pier.lathe(
                [(r * 1.462, base - 0.039), (r * 1.462, base + 0.147), (r * 1.11, base + 0.244)],
                (x, y, 0),
                16,
            )
    span = xs[-1] - xs[0]
    cx = (xs[-1] + xs[0]) / 2
    slab(red, cx, y, span + 0.233, 0.371, eave - 1.586, eave - 0.919)
    slab(frame, cx, y, span + 0.342, 0.413, eave - 1.44, eave - 1.043)
    if web:
        slab(block, cx, y, span + 0.564, 0.846, eave - 0.943, eave + 0.023)
        return
    accent = site.part(label + " · 贴金", "bronze")
    light = site.part(label + " · 藻饰", "blueTile")
    for a, b in zip(xs, xs[1:]):
        mid = (a + b) / 2
        for s in (-1, 1):
            yy = y + s * 0.213
            slab(accent, mid, yy, b - a - 0.106, 0.052, eave - 1.426, eave - 1.381)
            slab(light, mid, yy, b - a - 0.515, 0.074, eave - 1.333, eave - 1.126)
            for q in (-1, 1):
                u = mid + q * ((b - a) / 2 - 0.435)
                for t in (-1, 1):
                    accent.beam(
                        (u, yy + s * 0.056, eave - 1.222),
                        (u - q * 0.453, yy + s * 0.057, eave - 1.222 + t * 0.108),
                        0.041,
                    )
            if heads:
                for distance in (-0.277, 0.277):
                    block.beam((mid, y, eave - 0.686), (mid + distance, yy + s * 0.524, eave - 0.169), 0.103)
        if heads:
            dougong(block, mid, y, eave - 0.994, 1.014, False)
    for u in xs:
        dougong(block, u, y, eave - 0.968, 1.082, False)
    slab(red, cx, y, span + 0.893, 1.175, eave - 0.241, eave - 0.014)


def roundels(site, web):
    # Octagonal white reveals visible through the lower gallery.
    shade = site.part("关楼 · 八角窗", "plaqueInk")
    plaster = site.part("关楼 · 石窗套", "stone")
    for s in (-1, 1):
        x = s * 5.277
        for t in (-1, 1):
            pts = [
                (x + 0.638 * cos((j + 0.5) * pi / 4), t * 3.918, 16.916 + 0.638 * sin((j + 0.5) * pi / 4))
                for j in range(8)
            ]
            shade.solid(pts, [tuple(range(8)) if t < 0 else tuple(reversed(range(8)))])
            for a, b in zip(pts, pts[1:] + pts[:1]):
                plaster.beam(a, b, 0.09, 0.11)
            if not web:
                for j in range(-2, 3):
                    x0 = x + j * 0.166
                    slab(site.part("关楼 · 窗棂", "timber"), x0, t * 3.922, 0.052, 0.045, 16.43, 17.407)


def parapet_flags(site):
    cloth = site.part("城台 · 令旗", "roofGold")
    hem = site.part("城台 · 旗边", "vermilion")
    rod = site.part("城台 · 旗杆", "shadow")
    # The cloth is folded. Match the diagonals of both skins so that its
    # thickness stays constant and the outward normals meet the edge strip.
    folds = [(0, 1, 4), (1, 3, 4), (1, 2, 3)]
    faces = [(a, c, b) for a, b, c in folds]
    faces += [(a + 5, b + 5, c + 5) for a, b, c in folds]
    faces += [(j, (j + 1) % 5, (j + 1) % 5 + 5, j + 5) for j in range(5)]
    for side in (-1, 1):
        for i in range(-6, 7):
            x = i * 2.309 + 0.625
            y = side * (7.097 if abs(x) < 9.85 else 6.037)
            h = 17.744 + 0.087 * sin(3.269 * i)
            rod.cylinder(x, y, 14.979, h + 0.132, 0.027, 7)
            pts = [
                (x, y, h),
                (x + 0.159, y + 0.079, h - 0.063),
                (x + 0.51, y + 0.026, h - 0.332),
                (x + 0.185, y + 0.049, h - 0.624),
                (x, y, h - 0.791),
            ]
            cloth.solid(
                pts + [(a, b + 0.018, c) for a, b, c in pts],
                faces,
            )
            for a, b in zip(pts, pts[1:]):
                hem.beam(a, b, 0.032)


def upper_panel(site, web):
    """Trace the strokes of the upper tablet, keeping its reading unspecified."""
    rail = site.part("关楼 · 上匾", "plaqueInk")
    slab(rail, 0, -6.328, 3.548, 0.237, 17.809, 18.987)
    if web:
        return
    gold = site.part("关楼 · 上匾描金", "plaqueGold")
    strokes = [
        [(5, 8), (9, 9)],
        [(4, 16), (7, 18)],
        [(5, 24), (9, 17)],
        [(12, 5), (11, 23), (15, 17)],
        [(11, 6), (16, 5), (15, 9), (12, 11)],
        [(18, 6), (23, 4), (23, 23), (19, 21)],
        [(18, 9), (22, 8)],
        [(13, 13), (21, 11)],
        [(16, 10), (17, 19)],
        [(13, 15), (20, 14), (19, 17), (13, 17), (14, 14)],
        [(14, 19), (19, 18), (22, 20)],
        [(30, 8), (35, 6), (33, 10), (35, 14), (31, 20), (28, 18), (30, 15), (36, 16), (43, 21), (51, 20)],
        [(38, 7), (38, 14), (40, 15)],
        [(38, 7), (48, 4), (46, 14), (40, 15), (42, 10), (44, 8), (44, 12)],
        [(55, 5), (59, 10), (56, 13), (60, 15)],
        [(61, 4), (59, 9), (63, 10), (59, 14), (64, 14)],
        [(56, 7), (55, 18), (59, 17), (62, 19), (63, 14), (60, 17)],
        [(56, 11), (65, 9)],
        [(66, 6), (71, 5)],
        [(65, 6), (65, 14), (62, 19)],
        [(65, 11), (72, 9)],
        [(68, 11), (68, 24)],
        [(78, 11), (79, 17), (81, 12), (86, 11)],
        [(82, 6), (82, 17), (80, 19), (84, 17)],
        [(85, 8), (90, 9), (95, 7)],
        [(86, 10), (84, 18), (86, 19), (89, 14), (86, 13)],
        [(90, 4), (91, 13), (97, 19), (102, 20), (98, 18)],
        [(95, 11), (92, 16), (89, 20)],
        [(95, 5), (96, 7)],
    ]
    for line in strokes:
        pts = [((x - 53) * 0.0284, -6.463, 18.825 - (z - 3) * 0.038) for x, z in line]
        for p, q in zip(pts, pts[1:]):
            gold.beam(p, q, 0.06, 0.041)
    for x in (-1.633, 1.649):
        for j in range(5):
            slab(gold, x, -6.464, 0.041, 0.038, 18.573 - j * 0.083, 18.619 - j * 0.083)


def tower(site, web):
    low, high = "关楼 · 下檐", "关楼 · 上檐"
    brick = site.part("关楼 · 筒子墙", "oldOchre")
    timber = site.part("关楼 · 楼板", "timber")
    red = site.part("关楼 · 隔扇", "vermilion")
    under = site.part("关楼 · 廊下", "shadow")
    slab(brick, 0, 0, 12.146, 7.798, 14.988, 19.957)
    slab(under, 0, 0, 15.635, 12.142, 19.176, 19.639)
    slab(timber, 0, 0, 13.447, 8.851, 19.729, 21.034)
    slab(timber, 0, 0, 12.15, 7.973, 20.87, 23.611)
    slab(under, 0, 0, 12.138, 8.146, 23.015, 23.588)
    lower = (-7.684, -4.712, -1.798, 1.798, 4.712, 7.684)
    upper = (-5.956, -4.317, -1.714, 1.714, 4.317, 5.956)
    for s in (-1, 1):
        beamwork(site, web, low, lower, s * 5.919, 14.981, 19.48, 0.182)
        beamwork(site, web, high, upper, s * 4.171, 20.768, 23.591, 0.145)
        # The lower side roofs frame short open galleries; keep them clear right through.
        xs = tuple(sorted(s * u for u in (7.785, 11.683)))
        for y in (-4.57, 4.57):
            beamwork(site, web, "翼廊", xs, y, 14.976, 18.689, 0.173)
        slab(under, s * 9.461, 0, 4.967, 9.657, 18.414, 18.712)
        for y in (-5.986, 5.986):
            slab(red, s * 7.678, y, 0.397, 0.429, 17.918, 19.312)
        for x, z, d in ((7.681, 19.39, 12.39), (11.668, 18.647, 9.862), (5.972, 23.452, 8.452)):
            slab(red, s * x, 0, 0.389, d, z - 1.18, z + 0.093)
        for y in (-1.976, 1.976):
            for x, z in ((7.682, 19.553), (11.682, 18.691)):
                red.cylinder(s * x, y, 14.975, z - 0.443, 0.151, 7 if web else 14)
            red.cylinder(5.956 * s, y, 20.758, 23.381, 0.143, 7 if web else 14)
        for j in range(-1, 2):
            slab(under, s * 6.103, j * 2.467, 0.146, 2.184, 15.423, 17.872)
            slab(under, s * 6.073, j * 2.478, 0.145, 2.064, 21.123, 22.291)
            if not web:
                for k in range(-3, 4):
                    slab(timber, s * 6.164, j * 2.478 + k * 0.29, 0.052, 0.066, 21.104, 22.265)
                    slab(timber, s * 6.183, j * 2.467 + k * 0.31, 0.059, 0.074, 15.393, 17.937)
        swept(
            site,
            "翼廊",
            web,
            s * 9.674,
            0,
            18.64,
            (8.864, 11.807),
            (4.057, 0.568),
            1.467,
            1.456,
            wing=s,
            tile="ink",
            ridge="shadow",
            fascia="timber",
            soffit="patina",
            thickness=0.151,
            compact=True,
        )
        slab(timber, s * 9.674, 0, 4.073, 0.578, 18.879, 20.092)
    roundels(site, web)
    for s in (-1, 1):
        facade = Assembly("铁门关")
        louvres(facade, web, 0.622, -3.951, 15.172, 18.297, (-4.609, -1.801, 1.801, 4.609))
        louvres(facade, web, 0.512, -4.013, 20.948, 22.376, upper)
        for (name, key), part in facade.parts.items():
            site.part(name, key).solid([(s * x, s * y, z) for x, y, z in part.vertices], part.faces)
        slab(timber, 0, -5.947 * s, 3.294, 0.557, 17.835, 18.966)
    upper_panel(site, web)
    swept(
        site,
        low,
        web,
        0,
        0,
        19.478,
        (21.726, 14.265),
        (11.831, 7.829),
        1.489,
        1.437,
        tile="ink",
        ridge="shadow",
        fascia="timber",
        soffit="patina",
        thickness=0.173,
    )
    xieshan(
        site,
        high,
        web,
        0,
        0,
        23.562,
        (16.946, 11.459),
        (8.38, 5.175),
        1.825,
        1.412,
        tile="ink",
        ridge="shadow",
        fascia="timber",
        soffit="patina",
        thickness=0.164,
    )
    tips = site.part("关楼 · 正脊吻兽", "ink")
    for s in (-1, 1):
        x = s * 4.214
        tips.lathe([(0.179, 25.411), (0.16, 25.623), (0.139, 25.871), (0.069, 26)], (x, 0, 0), 8)
        if not web:
            p = (x, 0, 25.523)
            for i in range(1, 19):
                a = pi * (-0.49 + 1.69 * i / 18)
                r = 0.214 - 0.092 * i / 18
                q = (x + s * (r * cos(a) - 0.142), 0, 25.771 + r * sin(a))
                tips.beam(p, q, 0.087, 0.083)
                p = q
    if not web:
        parapet_flags(site)


def build(web=False):
    site = Assembly("铁门关")
    rampart(site, web)
    tower(site, web)
    return site.finish()


def at_quay():
    pose = placement((20, -8, 0.028), scale=(0.321,) * 3)
    for obj in build():
        obj.matrix_world = pose @ obj.matrix_world
