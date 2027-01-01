"""湖北谘议局旧址 · south entrance at -Y. Dimensions in metres.

The front-to-back Tripo section ended in the first court. Build the missing
returns from the aerial, keeping the 73 by 42 m footprint (not the drive).
"""

from math import cos, hypot, pi, sin

from civic import _arch_trim, _course, _disc, _head, _infill, _opening, _point, _section, _stairs, _wall
from gardens import Assembly, slab
from mesh import Part, placement
from tower import raised_inscription

REFERENCE = (73, -90, (0, -7.38, 0))
DIRECTION = (0.395, -1, 0.41)
DETAILS = (
    ("portico", "山花与鄂军都督府匾额", (0, -18.9, 11.132), (-0.121, -1, 0.089), 26.1),
    ("courts", "议事厅与东西天井", (0, -1.3, 4.5), (-0.06, -0.3, 1), 103),
)
BAY = 3.04
PIER = 7.25
LOGGIA = -16.4
FLOOR = 1.1
DECK = 5.62
EAVE = 10.94


def pitched(site, label, x, y, w, d, z, rise, ridge, web, *, across=True):
    """Straight hipped roofs. Ridge lengths follow the aerial rather than a uniform pitch."""
    roof = site.part(label + " · 红瓦", "redPantile")
    cap = site.part(label + " · 瓦脊", "timber")
    rw, rd = (ridge, 0.14) if across else (0.14, ridge)
    _course(roof, [(z - 0.17, w, d), (z, w, d), (z + rise, rw, rd)], x, y)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cap.beam((x + sx * w / 2, y + sy * d / 2, z), (x + sx * rw / 2, y + sy * rd / 2, z + rise), 0.118)
    cap.beam(
        (x - rw / 2, y - rd / 2, z + rise + 0.025), (x + rw / 2, y + rd / 2, z + rise + 0.025), 0.19, 0.168
    )
    if web:
        return
    # Roll each tile joint up its slope, stopping at the hip.
    for w0, w1, b0, b1, along in [(w, rw, d, rd, True), (d, rd, w, rw, False)]:
        n = round(w0 / 0.22)
        for i in range(1, n):
            u = w0 * (i / n - 0.5)
            fraction = min(1, (w0 - 2 * abs(u)) / (w0 - w1))
            for sign in (-1, 1):

                def point(t):
                    v = sign * (b0 + t * (b1 - b0)) * 0.5
                    return (x + u if along else x + v, y + v if along else y + u, z + t * rise + 0.008)

                roof.beam(point(0), point(fraction), 0.04, 0.041)


def arcade(web):
    """A tall segmental arch above a semicircular one. Both loggias are hollow."""
    brick = Part("双层券廊 · 清水砖券", "firedBrick")
    trim = Part("双层券廊 · 柱头、拱心石与腰线", "enamelWhite")
    glass = Part("双层券廊 · 内墙与门窗", "deepGlass")
    frames = Part("双层券廊 · 门扇", "plaqueInk")
    iron = Part("双层券廊 · 铸铁花栏", "ink")
    for level, (z0, z1, spring, arch) in enumerate(((FLOOR, DECK, 3.78, 0.985), (DECK, 10.17, 8.92, 0.39))):
        w = 2.12 if not level else 2.26
        opening = _opening(0, w, z0 + 0.055, spring, arch)
        ring = _head(opening, 4 if web else 16)
        _section(brick, 0, 0, 0, [*ring, (w * 0.5, z1), (-w * 0.5, z1)], 0, 0.65)
        trim.box((0, -0.045, spring + arch + 0.165), (0.188, 0.16, 0.43))
        door = _opening(0, 1.41, z0 + 0.08, z0 + 3.10, 0.54 if not level else 0.15)
        _wall(brick, (0, 2.72, 0), BAY, z0, z1, 0.38, [door])
        _infill(glass, frames, (0, 2.72, 0), door, 0.22, False, False)
        frames.box((0, 2.91, z0 + 1.53), (0.079, 0.103, 3.0))
        frames.box((0, 2.90, z0 + 2.59), (1.46, 0.12, 0.103))
        for height, width in ((0.12, 0.078), (0.91, 0.09)):
            iron.box((0, 0.16, z0 + height), (w + 0.05, 0.1, width))
        for k in range(-3 if web else -5, 4 if web else 6):
            x = k * (w / (8 if web else 12))
            iron.box((x, 0.16, z0 + 0.515), (0.039, 0.045, 0.773))
            if not web and k % 2 == 0:
                for side in (-1, 1):
                    iron.beam((x, 0.16, z0 + 0.19), (x + side * 0.156, 0.16, z0 + 0.5), 0.026)
                    iron.beam((x, 0.16, z0 + 0.81), (x + side * 0.156, 0.16, z0 + 0.5), 0.026)
        if not web:
            _arch_trim(brick, (0, 0, 0), opening, 0.185, 19, -0.048, 0.012)
            for k in (-0.49, -0.24, 0.24, 0.49):
                frames.box((k, 2.9, z0 + 1.5), (0.036, 0.031, 2.84))
            for a in (0.66, 1.24, 1.91, 2.33):
                frames.box((0, 2.89, z0 + a), (1.42, 0.042, 0.042))
    trim.box((0, -0.018, 5.32), (2.38, 0.23, 0.504))
    trim.box((0, -0.092, 5.6), (2.46, 0.308, 0.091))
    copies = [placement((s * (PIER + (i + 0.5) * BAY), LOGGIA, 0)) for s in (-1, 1) for i in range(7)]
    for part in (brick, trim, glass, frames, iron):
        part.instance(copies)
    post = Part("券廊 · 砖壁柱", "firedBrick")
    capital = Part("券廊 · 白石柱头与柱间线脚", "enamelWhite")
    for z0, z1, w in ((FLOOR, DECK, 0.92), (DECK, 9.21, 0.78)):
        slab(post, 0, 0.32, w, 0.91, z0, z1)
    slab(post, 0, 0.315, 0.638, 0.986, 1.21, 8.97)
    for z in (1.24, 2.13, 3.749, 6.67, 8.95):
        slab(capital, 0, 0.306, 0.97 if z < 4 else 0.86, 1.035, z - 0.051, z + 0.049)
    _course(capital, [(8.98, 0.77, 0.916), (9.35, 1.085, 1.16), (9.49, 1.16, 1.26)], 0, 0.316)
    if not web:
        for j in range(8):
            slab(post, 0, -0.162, 0.646, 0.142, 1.33 + j * 0.294, 1.59 + j * 0.294)
        # Return the rosette into the sloping capital. The narrow pendant sits
        # on the pier below the string course, whose front is at -0.178.
        _disc(capital, (0, -0.253, 0), 0, 9.12, 0.126, -0.068, 0.092, 16)
        slab(capital, 0, -0.198, 0.032, 0.068, 8.733, 9.022)
        for j in range(4):
            slab(capital, 0, -0.232, 0.063, 0.13, 8.72 + j * 0.09, 8.79 + j * 0.09)
    positions = [placement((s * (PIER + j * BAY), LOGGIA, 0)) for s in (-1, 1) for j in range(8)]
    post.instance(positions)
    capital.instance(positions)


def windows(rows, web):
    """Rows share recessed stone surrounds while the backing walls remain closed."""
    case = Part("后院与侧墙 · 窗套和窗台", "enamelWhite")
    glass = Part("后院与侧墙 · 深窗", "deepGlass")
    sash = Part("后院与侧墙 · 木窗格", "timber")
    case.box((0, -0.09, 0.03), (1.53, 0.21, 0.148))
    for side in (-1, 1):
        case.box((0.604 * side, -0.08, 1.013), (0.151, 0.21, 1.87))
    case.box((0, -0.07, 1.99), (1.49, 0.19, 0.164))
    glass.box((0, -0.038, 1.013), (1.117, 0.106, 1.866))
    if not web:
        for h in (0.619, 1.289, 1.52):
            sash.box((0, -0.097, h), (1.088, 0.04, 0.043))
        sash.box((0, -0.103, 1.04), (0.043, 0.048, 1.865))
        case.box((0, -0.157, 2.062), (0.19, 0.094, 0.3))
    for part in (case, glass, sash):
        part.instance(rows)


def ranges(site, web):
    """Two short corridors return to the rear wings, flanking the assembly hall."""
    brick = site.part("主楼与回廊 · 红砖墙体", "firedBrick")
    plinth = site.part("勒脚与通风口 · 花岗岩", "granite")
    white = site.part("主楼 · 白石檐口与压顶", "enamelWhite")
    walls = site.part("主楼 · 砖砌女儿墙", "firedBrick")
    vent = site.part("勒脚 · 通风孔", "deepGlass")
    rows = []

    def strip(facade, offsets, levels=(2.09, 6.79)):
        for u in offsets:
            for z in levels:
                rows.append(placement(_point(*facade, u, 0, z), facade[2]))

    def block(x, y, w, d, h):
        slab(plinth, x, y, w + 0.19, d + 0.19, 0.01, FLOOR)
        slab(brick, x, y, w, d, FLOOR, h - 0.12)
        slab(white, x, y, w + 0.385, d + 0.385, h - 0.29, h)
        if h > 10:
            slab(white, x, y, w + 0.165, d + 0.165, 5.32, 5.55)

    block(0, -6.74, 57.11, 12.36, EAVE)
    for s in (-1, 1):
        x = s * 17.86
        for z in (FLOOR, DECK):
            slab(plinth, x, -14.79, 21.67, 3.61, z - 0.282, z)
        slab(plinth, x, -14.71, 21.73, 3.78, 0.01, FLOOR - 0.18)
        slab(white, x, -14.9, 21.6, 3.68, 9.48, 10.14)
        slab(walls, x, -14.68, 21.6, 3.79, 10.09, 10.97)
        for z, w in ((9.61, 3.92), (10.21, 4.02), (10.97, 3.96)):
            slab(white, x, -14.86, 21.65, w, z - 0.091, z + 0.082)
        for i in range(7):
            u = s * (PIER + (i + 0.5) * BAY)
            vent.box((u, -16.627, 0.493), (0.49, 0.095, 0.424))
            _disc(white, (u, -16.53, 0), 0, 10.891, 0.287, -0.287, 0.079, 8 if web else 20)
            if not web:
                for j in range(6):
                    white.box((u + (j - 2.5) * 0.506, -16.81, 10.037), (0.165, 0.189, 0.14))
        # End pavilions step forward from the arcade and stay distinct above the fascia.
        block(s * 32.525, -8.75, 7.95, 16.87, 11.82)
        pitched(site, "两端角楼", s * 32.525, -8.75, 8.42, 17.44, 11.8, 1.18, 10.97, web, across=False)
        strip((s * 32.525, -17.185, 0), [0])
        strip((s * 36.5, -8.75, s * pi / 2), [-5.81, -2, 2, 5.81])
        strip((s * 20.77, -0.56, pi), [-5.32, -2.16, 1.03, 4.22])
        slab(white, s * 32.525, -8.75, 8.46, 17.41, 10.16, 10.57)
        slab(white, s * 32.525, -17.229, 5.55, 0.226, 6.63, 6.76)
        for pos in (-1, 1):
            px = s * 32.525 + pos * 2.964
            slab(walls, px, -17.245, 1.17, 0.24, FLOOR, 9.66)
            for z in (1.26, 3.72, 5.33, 7.76, 9.38) if web else [1.24 + 0.344 * i for i in range(24)]:
                slab(brick, px, -17.33, 1.22, 0.23, z, z + (0.16 if web else 0.293))
            _disc(white, (px, -17.3, 0), 0, 9.4, 0.303, -0.21, 0.08, 10 if web else 24)
        # Low links leave sky visible in both courts.
        block(s * 32.89, 5.66, 4.51, 12, 5.02)
        pitched(site, "连接廊", s * 32.89, 5.66, 5.15, 12.64, 4.99, 1.03, 9.7, web, across=False)
        for sign in (-1, 1):
            strip((s * 32.89 + 2.255 * sign, 5.66, sign * pi / 2), (-3.5, 0, 3.5), (1.87,))
        block(s * 29.24, 15.89, 12.96, 10.22, 7.65)
        pitched(site, "后翼", s * 29.24, 15.89, 13.58, 10.86, 7.6, 2.35, 8.74, web)
        for sign in (-1, 1):
            strip((s * 29.24 + sign * 6.48, 15.89, sign * pi / 2), (-3.08, 0, 3.08), (2.6,))
        strip((s * 29.24, 21, pi), (-4.44, -1.48, 1.48, 4.44), (2.6,))
        strip((s * 26.26, 10.78, 0), (-1.52, 1.52), (2.6,))
        block(s * 17.44, 18.67, 11, 3.3, 4.86)
        pitched(site, "后廊", s * 17.44, 18.67, 11.36, 3.8, 4.78, 0.81, 9.63, web)
        for y, rot in ((17.02, 0), (20.32, pi)):
            strip((s * 17.44, y, rot), (-3.03, 0, 3.03), (1.79,))
    block(0, 10.19, 24.31, 21.62, 8.57)
    pitched(site, "议事厅", 0, 10.19, 25.2, 22.25, 8.51, 3.16, 15.97, web)
    strip((0, 21, pi), (-9, -6, -3, 0, 3, 6, 9), (2.57,))
    for s in (-1, 1):
        strip((s * 12.155, 8.38, s * pi / 2), (-5.99, -3, 0, 3, 5.99), (2.46,))
    windows(rows, web)
    pitched(site, "主楼", 0, -8.59, 57.94, 16.77, 10.9, 2.16, 55.73, web)
    for x in (-25.72, -14.94, 14.94, 25.72):
        _course(
            brick,
            [(12.09, 0.97, 0.94), (14.28, 0.97, 0.94), (14.35, 1.16, 1.14), (14.59, 1.16, 1.14)],
            x,
            -7.56,
        )
        slab(white, x, -7.56, 1.24, 1.21, 14.57, 14.68)
        slab(vent, x, -7.56, 0.76, 0.59, 14.67, 14.704)


def wreath(relief, web):
    """A hollow continuous oval with the back seated in the pediment."""
    count = 16 if web else 40
    section = [(0.098, -21.352), (-0.098, -21.352), (-0.098, -21.152), (0.098, -21.152)]
    verts, faces = [], []
    for i in range(count):
        a = 2 * pi * i / count
        for j, (offset, y) in enumerate(section):
            verts.append(((0.596 + offset) * cos(a), y, 13.46 + (0.69 + offset) * sin(a)))
            k = (j + 1) % 4
            p, q = i * 4, ((i + 1) % count) * 4
            faces.append((p + j, q + j, q + k, p + k))
    relief.solid(verts, faces)
    relief.box((0, -21.243, 13.51), (1.028, 0.211, 0.105))


def portico(site, web):
    brick = site.part("前廊 · 巨柱与壁柱", "firedBrick")
    dark = site.part("前廊 · 柱础与影线", "timber")
    cornice = site.part("前廊 · 柱头与山花叠涩", "enamelWhite")
    shadow = site.part("门厅 · 扇形玻璃", "deepGlass")
    sash = site.part("门厅 · 铁花与窗棂", "plaqueInk")
    stone = site.part("前廊 · 台阶与平台", "granite")
    slab(stone, 0, -17.31, 14.03, 7.66, 0.006, FLOOR)
    slab(stone, 0, -22.27, 8.18, 2.73, 0.012, FLOOR)
    _stairs(stone, 0, -23.60, 6.93, FLOOR - 0.054, 2.37, 7, 0.054)
    for sign in (-1, 1):
        slab(stone, sign * 3.802, -23.62, 0.647, 0.688, 0.057, 1.213)
        stone.lathe(
            [(0.304, 1.204), (0.276, 1.327), (0.189, 1.407), (0.032, 1.48)], (sign * 3.802, -23.61, 0), 10
        )
    facade = (0, -14.41, 0)
    slab(brick, 0, -13.669, 14.32, 0.51, 5.55, 11.39)
    for z0, z1 in ((FLOOR, DECK), (DECK, 10.88)):
        lower = z0 == FLOOR
        row = [
            _opening(
                u,
                1.93 if lower else 0.815,
                z0 + 0.04,
                z0 + (2.80 if lower else 3.01),
                0.88 if lower else 0.06,
            )
            for u in ((-3.2, 0, 3.2) if lower else (-4.18, -2.91, -0.66, 0.66, 2.91, 4.18))
        ]
        if not lower:
            # The second-storey doors sit behind a low solid parapet.
            slab(brick, 0, -16.39, 12.98, 0.32, DECK, 6.47)
            slab(cornice, 0, -16.39, 13.18, 0.45, 6.42, 6.55)
        _wall(brick, facade, 14.31, z0, z1, 0.49, row)
        for op in row:
            _infill(shadow, sash, facade, op, 0.247, False)
            if not web and not lower:
                for a in (1.21, 1.61, 2.34, 2.74):
                    sash.box((op[0], -14.207, z0 + a), (0.811, 0.087, 0.038))
            if lower:
                _arch_trim(dark, facade, op, 0.158, 7 if web else 16, -0.137, 0.008)
                cornice.box((op[0], -14.59, 4.939), (0.22, 0.235, 0.413))
                if not web:
                    for i in range(1, 8):
                        a = i * pi / 8
                        sash.beam(
                            (op[0], -14.279, 3.896),
                            (op[0] + 0.968 * cos(a), -14.279, 3.90 + 0.885 * sin(a)),
                            0.036,
                        )
                    sash.box((op[0], -14.267, 3.884), (1.955, 0.10, 0.102))
    slab(cornice, 0, -15.019, 14.41, 3.51, 5.27, 5.61)
    for s in (-1, 1):
        for x, y, width in (
            (1.68, -20.46, 0.877),
            (4.97, -20.46, 0.896),
            (5.98, -20.46, 0.94),
            (6.42, -19.54, 0.861),
            (6.42, -16.69, 0.872),
        ):
            u = s * x
            slab(brick, u, y, width, 0.955, FLOOR, 10.405)
            slab(dark, u, y, width + 0.201, 1.156, FLOOR, 1.291)
            for z in (1.41, 4.17):
                slab(cornice, u, y, width + 0.134, 1.11, z - 0.084, z + 0.082)
            _course(
                cornice,
                [
                    (9.74, width + 0.048, 1.05),
                    (10.177, width + 0.368, 1.37),
                    (10.243, width + 0.521, 1.491),
                    (10.34, width + 0.522, 1.494),
                ],
                u,
                y,
            )
            if not web:
                for j in range(7):
                    slab(brick, u, y, width + 0.091, 1.056, 1.519 + 0.375 * j, 1.834 + 0.375 * j)
                _disc(cornice, (u, y - 0.567, 0), 0, 9.946, 0.123, -0.086, 0.097, 16)
                for a in (-1, 1):
                    cornice.beam((u + a * 0.097, y - 0.645, 9.892), (u + a * 0.019, y - 0.66, 9.56), 0.058)
        # The high shoulder extends the side of the triangular porch into the main roof.
        slab(brick, s * 6.42, -17.612, 0.886, 5.366, 10.15, 11.55)
        slab(brick, s * 6.433, -16.497, 1.40, 1.492, FLOOR, 11.92)
        for z in (5.432, 9.568, 10.651, 11.92):
            slab(cornice, s * 6.434, -16.496, 1.65, 1.72, z, z + 0.155)
        if not web:
            for j in range(21):
                slab(brick, s * 6.431, -16.494, 1.504, 1.594, 1.19 + j * 0.389, 1.52 + j * 0.389)
    _course(
        cornice,
        [
            (10.32, 13.71, 6.72),
            (10.58, 14.023, 6.855),
            (11.39, 14.023, 6.855),
            (11.531, 14.562, 7.086),
            (11.67, 14.58, 7.091),
        ],
        0,
        -17.782,
    )
    # South gable. Layered cornices, a wreath and symmetrical tendrils over the inscription.
    _section(brick, 0, 0, 0, [(-7.11, 11.58), (7.11, 11.58), (0, 15.374)], -21.171, -14.17)
    relief = site.part("山花 · 花环与卷草", "enamelWhite")
    # Mitre the two raking cornices at the ridge to close the wedge between their square cuts.
    run, rise = 7.28, 15.418 - 11.52
    scale = 0.088 / hypot(run, rise)
    dx, dz = rise * scale, run * scale
    for offset, width, y in ((0.12, 0.225, -21.266), (-0.367, 0.142, -21.27), (0.319, 0.116, -21.255)):
        toe, crest = 11.52 + offset, 15.418 + offset
        half = dz + dx * rise / run
        profile = [(-run + dx, toe - dz), (0, crest - half), (run - dx, toe - dz),
                   (run + dx, toe + dz), (0, crest + half), (-run - dx, toe + dz)]
        _section(cornice, 0, 0, 0, profile, y - width / 2, -21.15)
    for sign in (-1, 1):
        site.part("前廊 · 双坡瓦面", "redPantile").beam(
            (sign * 7.296, -17.232, 11.788), (0, -17.232, 15.656), 7.981, 0.205
        )
        _disc(cornice, (sign * 5.19, -21.197, 0), 0, 10.951, 0.308, -0.101, 0.183, 12)
        if not web:
            for j in range(17):
                u = 0.317 + j * 0.397
                cornice.box((sign * u, -21.35, 11.52), (0.171, 0.21, 0.14))
                cornice.box((sign * u, -21.288, 15.427 - 0.531 * u), (0.132, 0.211, 0.118))
            for j in range(30):
                y = -21.081 + j * 0.264
                dark.beam((sign * 7.296, y, 11.906), (0, y, 15.759), 0.06)
        # Urns sit over the supporting masonry, back from the pediment.
        dark.lathe(
            [
                (0.42, 11.98),
                (0.47, 12.211),
                (0.21, 12.51),
                (0.31, 12.65),
                (0.36, 12.88),
                (0.24, 13.01),
                (0.164, 13.18),
                (0.042, 13.33),
            ],
            (6.434 * sign, -16.462, 0),
            10 if web else 22,
        )
        # Low relief with separate depths for the leaf blades, midrib and tendrils.
        count = 10 if web else 32

        lower, upper = [], []
        for i in range(count + 1):
            t = i / count
            x = sign * (0.36 + 2.91 * t)
            z = 12.82 + 0.186 * sin(t * 3 * pi) - 0.168 * t
            lower.append((x, z - 0.068))
            upper.append((x, z + 0.068))
        _section(relief, 0, 0, 0, (lower + upper[::-1])[::sign], -21.301, -21.153)
        if not web:
            for x, z, r in ((1.10, 13.161, 0.211), (1.617, 12.866, 0.222), (2.222, 12.999, 0.266)):
                # Each tapered curl is a single relief bedded into the gable.
                outer, inner = [], []
                for j in range(33):
                    t = j / 32
                    a = t * 7.36
                    radius = r * (0.27 + 0.86 * t)
                    half = 0.027 + 0.014 * t
                    for edge, d in ((outer, radius + half), (inner, radius - half)):
                        edge.append((sign * (x + d * cos(a)), z + d * sin(a)))
                profile = outer + inner[::-1]
                _section(relief, 0, 0, 0, profile[::sign], -21.3435, -21.159)
            # Closed tapering leaves grow away from the central knot.
            for j in range(10):
                x = 0.046 + 0.147 * j
                h = 12.289 + 0.187 * sin(0.159 * j)
                for edge in (-1, 1):
                    tip_x = sign * (x + 0.26)
                    tip_z = h + edge * (0.213 - 0.009 * j)
                    center = (sign * (x + 0.128), -21.451 - j * 0.004, (h + tip_z) / 2)
                    relief.solid(
                        [
                            (sign * x, -21.261, h),
                            (sign * (x + 0.07), -21.288, tip_z),
                            (tip_x, -21.344, tip_z),
                            (sign * (x + 0.218), -21.268, h),
                            center,
                            (center[0], -21.155, center[2]),
                        ],
                        [(i, (i + 1) % 4, 4) if sign * edge < 0 else ((i + 1) % 4, i, 4) for i in range(4)]
                        + [((i + 1) % 4, i, 5) if sign * edge < 0 else (i, (i + 1) % 4, 5) for i in range(4)],
                    )
            for j in range(3):
                _section(
                    relief,
                    0,
                    0,
                    0,
                    [
                        (sign * (2.503 + j * 0.212) - 0.098, 12.696),
                        (sign * (2.68 + j * 0.212), 12.245 + 0.091 * j),
                        (sign * (2.503 + j * 0.212) + 0.107, 12.762),
                    ],
                    -21.316 - j * 0.008,
                    -21.113,
                )
    wreath(relief, web)
    letters = Part("鄂軍都督府 · 题字", "plaqueInk", local_frame="micro")
    raised_inscription(letters, "鄂軍都督府", 0, -21.255, 10.932, 1.532, 0.000742, 0.065, face_only=web)
    letters.finish()


def lantern(site, web):
    brick = site.part("望楼 · 砖座", "firedBrick")
    white = site.part("望楼 · 窗套", "enamelWhite")
    panes = site.part("望楼 · 玻璃", "deepGlass")
    roof = site.part("望楼 · 铜顶", "patina")
    bars = site.part("望楼 · 分缝与旗杆", "ink")
    y = -9.67
    slab(brick, 0, y, 6.92, 6.68, 11.07, 13.84)
    for i in range(4):
        a = i * pi / 2
        face = (*_point(0, y, a, 0, -3.342, 0)[:2], a)
        windows = [
            _opening(u, w, 13.35, 14.595, h)
            for u, w, h in [(-1.853, 1.143, 0.54), (0, 1.785, 0.915), (1.853, 1.143, 0.54)]
        ]
        _wall(brick, face, 6.712, 13.192, 15.767, 0.379, windows)
        for opening in windows:
            _infill(panes, bars, face, opening, 0.201, False, False)
            _arch_trim(white, face, opening, 0.131, 5 if web else 11, -0.141, 0.044)
            if not web:
                u, w, _, z, h = opening
                for j in (-1, 0, 1):
                    bars.box(_point(*face, u + j * w * 0.23, 0.16, 14.235), (0.041, 0.066, 1.628), a)
                bars.box(_point(*face, u, 0.156, z), (w, 0.073, 0.065), a)
                for j in range(1, 6):
                    t = j * pi / 6
                    bars.beam(
                        _point(*face, u, 0.14, z),
                        _point(*face, u + w / 2 * cos(t), 0.14, z + h * sin(t)),
                        0.044,
                    )
        if not web:
            for j in range(-6, 7):
                bars.beam(
                    _point(0, y, a, 0.522 * j, -3.547, 15.78),
                    _point(0, y, a, 0.365 * j, -2.425, 17.21),
                    0.044,
                )
    slab(white, 0, y, 7.021, 7.015, 15.57, 15.723)
    _course(
        roof,
        [(15.682, 7.004, 7.01), (15.805, 7.059, 7.064), (17.186, 4.788, 4.801), (17.502, 0.326, 0.326)],
        0,
        y,
    )
    bars.lathe(
        [(0.241, 17.428), (0.247, 17.684), (0.123, 17.78), (0.105, 18.01), (0.062, 18.04), (0.047, 21.64)],
        (0, y, 0),
        10 if web else 20,
    )


def entrance(site, web):
    drive = site.part("前庭 · 弧形车道", "stone")
    kerb = site.part("前庭 · 路缘", "granite")
    steps = 10 if web else 32
    # The ramp runs away from the facade, with both tails flush to the forecourt.
    for sign in (-1, 1):

        def point(t, outer):
            a = 0.5 * pi * t
            return (
                sign * (4.065 + (10.89 + outer * 1.37) * sin(a)),
                -30.82 + (8.55 + outer * 1.37) * cos(a),
                FLOOR - (FLOOR - 0.055) * t,
            )

        path = [point(j / steps, side) for j in range(steps + 1) for side in (-1, 1)]
        n = len(path)
        faces = [(0, 1, n + 1, n), (n - 1, n - 2, 2 * n - 2, 2 * n - 1)]
        for j in range(0, n - 2, 2):
            faces.extend(
                (
                    (j, j + 2, j + 3, j + 1),
                    (j + n, j + 1 + n, j + 3 + n, j + 2 + n),
                    (j + 2, j, j + n, j + 2 + n),
                    (j + 1, j + 3, j + 3 + n, j + 1 + n),
                )
            )
            for side in (0, 1):
                kerb.beam(path[j + side], path[j + 2 + side], 0.165, 0.241)
        if sign > 0:
            faces = [tuple(reversed(face)) for face in faces]
        drive.solid([(x, y, 0.013) for x, y, z in path] + path, faces)


def beds(site, web):
    rim = site.part("前庭 · 花池压沿", "granite")
    ground = site.part("前庭 · 草被", "glaze")
    leaves = Part("前庭 · 苏铁羽叶", "ink")
    # The garden follows the inner sweep of the two driveways.
    outline = [
        (4.27, -29.97),
        (11.81, -29.97),
        (11.35, -28.13),
        (10.40, -26.96),
        (9.12, -26.11),
        (7.18, -25.46),
        (4.27, -25.13),
    ]
    for s in (-1, 1):
        rim.prism([(x * s, y) for x, y in outline], 0.046, 0.24)
        ground.prism(
            [(s * (7.84 + (x - 7.84) * 0.957), -27.55 + (y + 27.55) * 0.94) for x, y in outline], 0.233, 0.344
        )
        for j in range(2 if web else 13):
            x = 4.59 + j * (5.99 if web else 0.526)
            if not web:
                for row, key in enumerate(("redPantile", "roofGold", "timber")):
                    bush = site.part("前庭 · 低篱", key)
                    bush.lathe(
                        [
                            (0.281, 0.332),
                            (0.294, 0.48),
                            (0.21, 0.612 + 0.058 * cos(j * 2 + row)),
                            (0.08, 0.65),
                        ],
                        (x, -29.56 + 0.48 * row, 0),
                        7,
                    )
    for j in range(12 if web else 32):
        angle = j * 2.4
        length = 1.37 - 0.5 * (j % 4) / 3
        peak = 0.59 + 0.35 * (j % 4) / 3

        def point(t, edge):
            r = length * t
            w = edge * (0.19 if web else 0.107) * (0.065 + sin(t * pi))
            return (
                r * cos(angle) - w * sin(angle),
                r * sin(angle) + w * cos(angle),
                0.336 + peak * (2.81 * t - 2.138 * t * t),
            )

        steps = 2 if web else 8
        path = [point(i / steps, edge) for i in range(steps + 1) for edge in (-1, 1)]
        faces = [(i, i + 2, i + 3, i + 1) for i in range(0, 2 * steps, 2)]
        leaves.solid(path, faces)
    leaves.lathe([(0.155, 0), (0.203, 0.294), (0.148, 0.398)], sides=8)
    leaves.instance(
        [placement((s * x, y, 0.321), x * s) for s in (-1, 1) for x, y in ((6.16, -26.79), (9.03, -27.82))]
    )


def build(web=False):
    site = Assembly("红楼")
    sill = Part("石坪 · 台地", "stone")
    slab(sill, 0, -4.33, 77.8, 53.22, -10, 0.055)
    sill.finish()["terrain_skirt"] = True
    arcade(web)
    ranges(site, web)
    portico(site, web)
    lantern(site, web)
    entrance(site, web)
    beds(site, web)
    return site.finish()
