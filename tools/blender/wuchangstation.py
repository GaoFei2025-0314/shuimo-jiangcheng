"""武昌站西站房。西广场的集散平台在 -Y，铁路在 +Y。

Register the Tripo model on the two long wing eaves and the red station
name. The generated rear blocks belong to the tracks and distant skyline.
Use the station outline for the side walls and the photographs for the
seven window bays per wing, the four flared piers and the stepped forecourt.
"""

from math import atan, cos, pi, sin

from mathutils import Matrix

from civic import _head, _opening, _section
from gardens import Assembly, loft, rails, slab
from industrial import copies, ground, ribbon
from mesh import placement
from tower import raised_inscription

REFERENCE = (286, -90, (-1.21, 26.1, -21.3))
DIRECTION = (-.686, -1, .285)
DETAILS = (
    ("porch", "武昌 · 汉阙式雨棚", (0, -30.65, 21.84), (.091, -1, .122), 95.8),
    ("wing", "叠台侧翼 · 斜墙与券廊", (-79.3, -18.11, 20.04), (-.608, -1, .315), 104.5),
)
BACKDROP = (.755, .72, .671, 1)
EXPOSURE = -.149
SUN = (.649, .951, -1)

DECK = 4.29
FACE = -28.34
PARAPET = 25.82
LEAN = .172
BAY = 9.15
SIDES = (-1, 1)
END_LIGHTS = sorted(s * (2.86 + 3.35 * j) for s in SIDES for j in range(5))


def rectangle(x, y, w, d, z):
    return [(x + a * w / 2, y + b * d / 2, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def hip(kit, x, y, z, w, d, ridge, rise, web):
    """Shallow standing-seam hips, with a narrow light strip below the dark fascia."""
    paint = kit.part("紫砂色金属坡面", "oldOchre")
    trim = kit.part("檐口与脊线", "brownAshlar")
    soffit = kit.part("浅色檐底", "enamelWhite")
    a, b = ridge
    slab(soffit, x, y, w - .26, d - .26, z - .48, z - .23)
    slab(trim, x, y, w, d, z - .34, z + .18)
    lower = rectangle(x, y, w, d, z + .18)
    upper = rectangle(x, y, a, b, z + rise)
    loft(paint, [lower, upper])
    for p, q in zip(lower, upper):
        trim.beam(p, q, .277, .266)
    if web:
        return
    seams = kit.part("直立咬口", "wtTrim")
    for width, top, depth, inset, swap in ((w, a, d, b, False), (d, b, w, a, True)):
        n = round(width / .68)
        for i in range(1, n):
            u = width * (i / n - .5)
            limit = min(1, (width - 2 * abs(u)) / (width - top))
            for sign in SIDES:
                def point(t):
                    v = sign * (depth + t * (inset - depth)) / 2
                    dx, dy = (v, u) if swap else (u, v)
                    return x + dx, y + dy, z + .187 + t * (rise - .18)
                seams.beam(point(0), point(limit), .053, .062)


def wing_block(tile, glass, sign, inset):
    """Two groups of five narrow reveals cut into the battered end wall."""
    # Ring order starts on the outer facade, proceeding from left to right.
    jambs = [u + dx for u in END_LIGHTS for dx in (-.515, .515)]
    base = DECK - .19
    verts, faces = [], []
    for z in (base, DECK + 16.57, DECK + 18.10, PARAPET):
        taper = inset * (z - base) / (PARAPET - base)
        outer, inner = sign * (119.59 - taper), sign * (39.49 + taper)
        half = 28.02 - taper
        verts.extend((outer, sign * u - .32, z) for u in (-half, *jambs, half))
        verts.extend((inner, sign * u - .32, z) for u in (half, -half))

    count = len(jambs) + 4
    # Fan each cap from the inboard corner to keep collinear jambs out of
    # the same triangle.
    for i in range(count - 2):
        faces.append((count - 1, i + 1, i))
        faces.append((4 * count - 1, 3 * count + i, 3 * count + i + 1))
    for level in range(3):
        for i in range(count):
            a = level * count + i
            b = level * count + (i + 1) % count
            edge = (a, b, b + count, a + count)
            if level != 1 or i >= len(jambs) or i % 2 == 0:
                faces.append(edge)
                continue
            pocket = [(verts[j][0] - sign * .54, *verts[j][1:]) for j in edge]
            back = list(range(len(verts), len(verts) + 4))
            verts.extend(pocket)
            faces.append(back)
            for j in range(4):
                faces.append((edge[j-1], edge[j], back[j], back[j-1]))
            # Seat the pane within the rebate, including a small bite into
            # all four returns so no glass edge is coplanar with the stone.
            loft(glass, [[(x + sign * d, y + sign * du, z + dz)
                          for (x, y, z), du, dz in zip(pocket, (-.012, .012, .012, -.012),
                                                       (-.012, -.012, .012, .012))]
                         for d in (-.041, .031)])
    tile.solid(verts, faces)


def wings(kit, web):
    tile = kit.part("西站房 · 斜收石墙", "jhTrim")
    stone = kit.part("顶部女儿墙", "paleGranite")
    glass = kit.part("上层高窗", "deepGlass")
    post = kit.part("挑檐支柱", "stone")
    bars = kit.part("天窗格扇", "tvSteel")
    # The long flanks batter on all three exposed faces. Local Z on each
    # window assembly lies along the face, keeping its louvers flush.
    inset = (PARAPET - DECK) * LEAN
    for sign in SIDES:
        x = 79.54 * sign
        if web:
            loft(tile, [rectangle(x, -.32, 80.1, 56.04, DECK - .19),
                        rectangle(x, -.32, 80.1 - 2 * inset, 56.04 - 2 * inset, PARAPET)])
        else:
            wing_block(tile, glass, sign, inset)
        slab(stone, x, -.32, 80.48 - 2 * inset, 56.35 - 2 * inset, PARAPET - .23, PARAPET + .06)
        slab(glass, 72.78 * sign, .6, 74.46, 40.05, PARAPET, 30.97)
        for i in range(9):
            xx = (37.3 + i * 9.07) * sign
            for f in SIDES:
                post.cylinder(xx, .6 + f * 20.36, 25.45, 31.34, .67, 6 if web else 16)
                if i < 8:
                    slab(bars, xx + sign * 4.55, .6 + f * 20.05, .19, .27, PARAPET, 30.74)
        for i in range(-2, 3):
            post.cylinder(sign * 110.24, .6 + 7.18 * i, 25.66, 31.02, .56, 6 if web else 16)
        hip(kit, sign * 76.23, .56, 31.26, 89.83, 56.79, (34.84, .24), 4.65, web)

    kit = Assembly("侧翼 · 斜窗")
    steel = kit.part("紫砂窗框", "brownAshlar")
    metal = kit.part("窗花分格", "ink")
    sky = kit.part("候车室玻璃", "jhWindow")
    dark = kit.part("底层站厅回廊", "shadow")
    slab(steel, 0, -.146, 6.72, .3, 3.8, 14.81)
    slab(sky, 0, -.309, 6.08, .14, 4.47, 14.31)
    for i in (-1, 0, 1):
        slab(metal, i * 1.54, -.414, .103, .124, 4.6, 14.35)
    for h in (8.11, 11.63):
        slab(metal, 0, -.407, 6.13, .117, h, h + .138)
    arch = _head(_opening(0, 6.73, 0, 3.87, 1.21), 5 if web else 16)
    _section(dark, 0, 0, 0, [(-3.365, -.035), (3.365, -.035), *reversed(arch)], -.46, -.24)
    if not web:
        cap = [(x, z + .26) for x, z in arch]
        _section(steel, 0, 0, 0, [*arch, *reversed(cap)], -.527, -.41)
        for x in (-2.26, 2.26):
            slab(metal, x, -.535, .179, .154, .07, 4.33)
    slab(sky, 0, -.475, 4.47, .066, .28, 3.01)
    slab(metal, 0, -.538, .147, .112, .27, 3.13)
    slab(steel, 0, -.107, .64, .34, 15.97, 16.75)
    tilt = Matrix.Rotation(-atan(LEAN), 4, 'X')
    copies(kit, [placement((s * (50.58 + i * BAY), FACE, DECK), 0) @ tilt for s in SIDES for i in range(7)])

    if not web:
        ticket = Assembly("左翼 · 售票处")
        # Seat all strokes on the tilted window above the arched surround.
        raised_inscription(ticket.part("票厅标志", "jhRed"), "处票售", 0, -.516, 6.89, BAY, .00253, .157)
        copies(ticket, [placement((-50.58 - 5 * BAY, FACE, DECK)) @ tilt])

    grille = Assembly("侧翼 · 竖向百叶")
    frame = grille.part("竖框", "brownAshlar")
    slots = grille.part("深色通风槽", "ink")
    slab(frame, 0, -.121, 2.13, .37, -.07, 18.96)
    slab(slots, 0, -.338, 1.76, .17, 0, 18.81)
    if not web:
        for i in range(70):
            slab(frame, 0, -.421, 1.81, .091, 4.11 + i * .21, 4.18 + i * .21)
    copies(grille, [placement((s * (46.005 + i * BAY), FACE, DECK)) @ tilt for s in SIDES for i in range(8)])

    side = Assembly("端部 · 大玻璃窗")
    mullion = side.part("边框与窗格", "tvSteel")
    slab(side.part("落地窗", "deepGlass"), 0, -.093, 27.82, .27, -.03, 13.49)
    for j in range(-6, 7):
        slab(mullion, 2.31 * j, -.275, .113, .175, 0, 13.55)
    for j in range(1, 6):
        slab(mullion, 0, -.297, 27.94, .188, j * 2.25, j * 2.25 + .157)
    for sign in SIDES:
        slab(mullion, sign * 15.37, -.139, .72, .327, 0, 13.61)
    if web:
        for x in END_LIGHTS:
            slab(mullion, x, -.019, 1.03, .086, 16.81, 18.36)
    copies(side, [placement((s * 119.59, -.32, DECK), s * pi / 2) @ tilt for s in SIDES])


def hall(kit, web):
    tile = kit.part("中门 · 叠台", "jhTrim")
    sky = kit.part("集散大厅玻璃", "deepGlass")
    frame = kit.part("大厅玻璃肋", "tvSteel")
    column = kit.part("上层挑檐柱", "stone")
    cap = kit.part("挑檐吊顶", "paleGranite")
    fascia = kit.part("铜色横楣", "brownAshlar")
    slab(tile, 0, 7.09, 89, 40.77, DECK - .05, 25.52)
    slab(tile, 0, -18.53, 87.23, 12.22, 19.97, PARAPET + .05)
    for sign in SIDES:
        slab(tile, sign * 34.415, -18.72, 17.46, 11.82, DECK, 20.04)
        slab(tile, sign * 75.76, 7.13, 77.85, 31.64, 17.71, 25.46)
        slab(tile, sign * 31.13, -23.84, 9.65, 2.46, DECK, 20.45)
    slab(sky, 0, -13.516, 51.66, .683, DECK, 20.87)
    for i in range(-9, 10):
        slab(frame, i * 2.835, -13.921, .17, .267, DECK, 20.04)
    for i in range(1, 6):
        slab(frame, 0, -13.94, 51.48, .271, DECK + i * 2.77, DECK + i * 2.77 + .172)
    slab(fascia, 0, -14.07, 27.15, .63, 7.65, 13.73)
    slab(kit.part("站务显示屏", "ink"), 0, -14.49, 26.38, .34, 8.11, 13.15)
    doors = kit.part("集散厅 · 闸门", "jhWindow")
    dress = kit.part("出入口框线", "enamelWhite")
    for k in range(-4, 5):
        slab(doors, k * 4.1, -14.44, 3.97, .62, DECK, 7.57)
        slab(dress, k * 4.1, -14.82, .135, .146, DECK, 7.57)
        if not web:
            slab(dress, k * 4.1, -14.83, 3.96, .15, 6.99, 7.14)
            slab(fascia, k * 4.1 + 2, -14.79, .19, .28, DECK, 7.58)
    slab(dress, 0, -14.69, 41.47, 1.7, 7.37, 7.79)
    if not web:
        led = kit.part("车次表行线", "jhDial")
        for j in range(8):
            for i in SIDES:
                slab(led, i * 9.21, -14.687, 6.8, .15, 8.44 + j * .59, 8.51 + j * .59)
        for sign in SIDES:
            for x in (18.57, 22.5):
                frame.cylinder(sign * x, -16.47, DECK, 14.05, .142, 7)
                kit.part("门灯", "jhRed").lathe([(.41, 13.62), (.76, 14.06), (.71, 14.65), (.37, 15.02)],
                                               (x * sign, -16.47, 0), 12)
    slab(sky, 0, -.07, 62.71, 40.35, 25.26, 33.91)
    for sign in SIDES:
        for j in (-2, -1, 0, 1, 2):
            column.cylinder(sign * 30.42, j * 10.27, 25.47, 34.17, .88, 8 if web else 18)
        for j in (-1, 1):
            column.cylinder(sign * 18.3, j * 20.64, 25.49, 34.26, .98, 10 if web else 20)
        for j in range(-10, 11):
            slab(frame, j * 2.95, sign * 20.345, .14, .39, PARAPET, 33.9)
        for j in range(1, 4):
            slab(frame, 0, sign * 20.341, 61.16, .312, PARAPET + j * 2.1, PARAPET + j * 2.1 + .122)
    for x in (-8.12, 8.12):
        column.cylinder(x, -21.22, 25.61, 33.95, .34, 8)
    # The two red characters stand on separate braced frames on the parapet,
    # a short distance in front of the columns visible through the strokes.
    rack = kit.part("站名字架", "tvSteel")
    for centre in (-8.155, 8.155):
        for side in SIDES:
            x = centre + 1.38 * side
            slab(rack, x, -21.643, .108, .203, PARAPET, 31.55)
            if not web:
                slab(rack, x, -21.643, .286, .48, PARAPET, 26.03)
                for j in range(3):
                    low = 26.015 + 1.74 * j
                    rack.beam((x, -21.617, low), (centre - 1.38 * side, -21.617, low + 1.74), .046)
        for h in (27.28, 29.28, 31.23):
            slab(rack, centre, -21.682, 3.05, .138, h - .053, h + .053)
    raised_inscription(kit.part("武昌站名", "jhRed"), "昌武", 0, -21.98, 29.63,
                       16.31, .00592, .271)
    loft(cap, [rectangle(0, -.91, 58.4, 41.58, 33.73), rectangle(0, -.91, 75.92, 68.58, 36.13)])
    hip(kit, 0, -.91, 36.49, 76.51, 69.25, (6.44, 5.64), 6.95, web)
    if not web:
        for sign in SIDES:
            for i in range(1, 10):
                r = i / 10
                slab(fascia, sign * (29.2 + 8.76 * r), -.91, .094, 41.58 + 27 * r, 33.55 + 2.4 * r, 33.79 + 2.4 * r)
    # Four flues and two narrow crossbars form the crest on the station roof.
    for x in (-2.54, 2.54):
        for y in (-3.11, 1.32):
            slab(fascia, x, y, 1.11, 1.11, 43.28, 46.72)
            slab(fascia, x, y, 1.42, 1.42, 46.32, 46.86)
    for h in (44.29, 45.52):
        slab(fascia, 0, -.906, 5.67, .43, h, h + .35)
        for x in (-2.54, 2.54):
            slab(fascia, x, -.906, .45, 5.66, h, h + .35)


def canopies(kit, web):
    stone = kit.part("四柱雨棚 · 汉阙", "jhTrim")
    dark = kit.part("柱头与色带", "brownAshlar")
    ceiling = kit.part("四方挑斗", "paleGranite")
    for i in (-1.5, -.5, .5, 1.5):
        x, y = 19.27 * i, -40.44
        loft(stone, [rectangle(x, y, 4.45, 3.55, DECK), rectangle(x, y, 3.01, 2.63, 14.17)])
        for s in SIDES:
            loft(dark, [rectangle(x, y + s * 1.794, 3.08, .164, DECK + .092),
                        rectangle(x, y + s * 1.348, 1.72, .168, 13.61)])
            loft(dark, [rectangle(x + s * 2.25, y, .174, 2.23, DECK + .092),
                        rectangle(x + s * 1.52, y, .172, 1.28, 13.6)])
        slab(dark, x, y, 4.02, 3.48, 13.96, 14.52)
        slab(stone, x, y, 2.3, 2.4, 14.37, 15.58)
        loft(ceiling, [rectangle(x, y, 2.84, 2.71, 15.28), rectangle(x, -35.3, 18.63, 25.1, 21.21)])
        hip(kit, x, -35.3, 21.67, 19.27, 25.6, (.49, 4.86), 1.38, web)
        if not web:
            for j in range(1, 7):
                t = j / 7
                h, w = 15.28 + 5.93 * t, 2.84 + 15.79 * t
                slab(dark, x, y - 1.39 - 6.04 * t, w, .073, h - .067, h + .046)


def track_side(kit, web):
    # The study stops at the first bay of the 21 m wide passage to the platforms.
    blue = kit.part("站台侧裙窗", "jhWindow")
    frame = kit.part("天桥窗格", "tvSteel")
    trim = kit.part("天桥框架", "paleGranite")
    slab(blue, 0, 31.52, 20.54, 12.86, 13.28, 19.57)
    for level in (12.57, 19.31):
        slab(trim, 0, 31.52, 21.12, 13.43, level, level + .78)
    for i in range(-4, 5):
        slab(frame, i * 2.48, 38.03, .21, .3, 13.29, 19.44)
    tilt = Matrix.Rotation(-atan(LEAN), 4, 'X')
    rear = Assembly("站台侧 · 候车廊")
    glass = rear.part("玻璃", "jhWindow")
    bars = rear.part("窗竖框", "tvSteel")
    slab(glass, 0, -.127, 7.72, .32, .43, 15.78)
    for i in (-1, 0, 1):
        slab(bars, i * 2.35, -.332, .143, .24, .42, 15.8)
    for j in (4, 8.24, 12.1):
        slab(bars, 0, -.354, 7.84, .25, j, j + .22)
    copies(rear, [placement((s * (50.58 + i * BAY), 27.7, DECK), pi) @ tilt
                  for s in SIDES for i in range(7)])
    for s in SIDES:
        slab(blue, s * 25.1, 27.78, 26, .87, DECK + .51, 17.19)
        for i in range(10):
            slab(frame, s * (12.5 + i * 2.81), 28.28, .16, .25, DECK + .44, 17.21)
        slab(trim, 10.12 * s, 35.87, .74, .95, .01, 13.17)
        if not web:
            for y in (28.3, 31.3, 34.3, 37.3):
                slab(frame, 10.38 * s, y, .28, .2, 13.11, 19.41)


def approach(kit, sign, web):
    # The turns leave a well open over the ground-level exits at both ends.
    roads = kit.part("高架落客匝道", "deck")
    kerbs = kit.part("匝道护边", "paleGranite")
    stripe = kit.part("车道标线", "enamelWhite")
    n = 9 if web else 22
    def bend(t, offset=0):
        k = min(1, 1.5 * t)
        r = 16.13 + offset
        x = 98.6 + r * sin(k * pi / 2)
        y = -69.85 + r * cos(k * pi / 2) - max(0, 3 * t - 2) * 16.02
        return sign * x, y, DECK + .12 - (DECK - .08) * t ** 1.41
    def band(part, offset, width, height, depth):
        path = [bend(i / n, offset) for i in range(n + 1)]
        ribbon(part, [(x, y, h + height) for x, y, h in path], width, depth)
    band(roads, 0, 10.27, -.304, .612)
    for edge in (-5.06, 5.06):
        band(kerbs, edge, .39, -.071, .945)
    band(stripe, 0, .191, .036, .078)
    for t in (.24, .52, .79):
        x, y, h = bend(t)
        slab(kerbs, x, y, 2.69, 2.71, .034, h - .18)


def forecourt(kit, web):
    # The vehicle deck is 4.29 m above the lower concourse. Gaps between
    # the gardens expose the lower exit instead of sealing it into the plinth.
    base = kit.part("广场 · 石台", "granite")
    paving = kit.part("高架站前步道", "stone")
    street = kit.part("落客平台", "deck")
    paint = kit.part("分道线", "enamelWhite")
    leaf = kit.part("花池", "glaze")
    stem = kit.part("广场灯柱", "ink")
    shade = kit.part("出站层阴影", "shadow")
    slab(base, 0, .02, 239.3, 56.8, .06, DECK + .01)
    slab(shade, 0, -28.45, 207.3, .43, .12, DECK - .36)
    slab(paving, 0, -38.41, 243.1, 20.1, DECK - .57, DECK + .04)
    slab(paving, 0, -54.48, 197.52, 12.14, DECK - .57, DECK + .04)
    slab(street, 0, -53.72, 197.32, 10.27, DECK + .029, DECK + .125)
    slab(paving, 0, -68.88, 53.36, 16.86, DECK - .47, DECK + .04)
    for i in range(21):
        slab(paving, 0, -85.48 + .398 * i, 29.62, .414, .041, .072 + (i + 1) * .197)
    for sign in SIDES:
        approach(kit, sign, web)
        for x in (10, 34, 58, 82, 97):
            slab(base, sign * x, -53.4, 1.33, 9.7, .01, DECK)
            slab(base, sign * x, -35.1, 1.18, 6.14, .01, DECK)
        for x in range(6, 98, 6):
            slab(paint, sign * x, -53.7, 2.69, .16, DECK + .116, DECK + .139)
        for i in range(5):
            x = sign * (34.28 + 14.98 * i)
            slab(base, x, -68.79, 13.41, 16.94, DECK - .43, DECK)
            for dx in (-5.28, 5.28):
                slab(base, x + dx, -68.81, .73, 14.54, .069, DECK - .32)
            slab(paving, x, -68.79, 13.62, 17, DECK - .157, DECK + .021)
            for z in (-64.65, -72.9):
                slab(base, x, z, 9.45, 5.34, DECK + .02, DECK + .43)
                slab(leaf, x, z, 9.21, 5.11, DECK + .41, DECK + .61)
                if web:
                    leaf.lathe([(.24, .62), (1.42, 3.51), (.042, 5.92)], (x, z, DECK), 6)
                else:
                    stem.cylinder(x, z, DECK + .39, DECK + 2.97, .118, 6)
                    leaf.lathe([(.8, 2.1), (1.51, 3.87), (1.24, 5.6), (.15, 6.16)], (x, z, DECK), 8)
        if not web:
            rails(stem, [(sign * 26.76, -60.5, DECK), (sign * 98, -60.5, DECK)], pitch=2.51)
            for n in range(7):
                x = sign * (9.8 + 12.8 * n)
                stem.cylinder(x, -59.56, DECK, DECK + 5.34, .108, 8)
                paint.lathe([(.12, 5.26), (.37, 5.46), (.34, 5.76), (.08, 5.91)], (x, -59.56, DECK), 9)


def build(web=False):
    ground("武昌站 · 场地", 245.4, 125.82, y=-23.91, material="paleGranite")
    kit = Assembly("武昌站西站房")
    forecourt(kit, web)
    wings(kit, web)
    hall(kit, web)
    canopies(kit, web)
    track_side(kit, web)
    kit.finish()
