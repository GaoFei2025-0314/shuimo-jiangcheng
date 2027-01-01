"""武汉科学技术馆新馆，原武汉客运港。沿江大道在 -Y，长江在 +Y。

The Tripo reference includes buses, roads, river and a distant skyline.
Register its arched hall and signal tower, then recover the ends of the
terminal from the city photographs and the river-facing elevation.
"""

from math import cos, pi, sin

from civic import _section
from gardens import Assembly, slab
from industrial import copies, ground, ribbon, shell
from mesh import placement
from tower import raised_inscription

REFERENCE = (353.4, -90, (6.3, 25.8, -21.1))
DIRECTION = (.605, -1, .311)
DETAILS = (
    ("arch", "沿江大道 · 拱形门厅", (-13.36, -11.75, 17.24), (.425, -1, .171), 112.6),
    ("beacon", "武汉港 · 塔楼与甲板", (-110.48, .36, 25.99), (-.619, -1, .23), 117.65),
)
BACKDROP = (.758, .734, .675, 1)
SUN = (-.618, .959, -1)
EXPOSURE = -.342

DECK = 4.87
FRONT = -15.38
BACK = 24.17
SIDES = (-1, 1)


def rounded(x0, x1, y0, y1, radius, web, projection=None, offset=0.):
    count = 3 if web else 10
    # The lounge at the north end projects beyond the long gallery.
    # Its two bands sweep back to the signal tower at different stations.
    front = y0 - projection[1] if projection else y0
    corners = [(x1 - radius, y0 + radius), (x1 - radius, y1 - radius),
               (x0 + radius, y1 - radius), (x0 + radius, front + radius)]
    if projection:
        corners.append((projection[0] - radius, front + radius))
    r = radius - offset
    outline = []
    for k, (x, y) in enumerate(corners):
        for i in range(count + 1):
            a = (k - 1 + i / count) * pi / 2
            outline.append((x + r * cos(a), y + r * sin(a)))
    if projection:
        outline.append((projection[0] - offset, y0 + offset))
    return outline


def deckhouse(kit, web, x0, x1, y0, y1, z, top, radius, inset=1.88,
              *, projection=None, sill=0., band=2.49):
    """Continuous strips of curved glazing behind a white bulwark."""
    rim = kit.part("白色舷板", "tvWhite")
    lip = kit.part("檐口银边", "paleGranite")
    pane = kit.part("甲板长窗", "tvGlass")
    topcoat = kit.part("平屋顶", "granite")

    def profile(offset):
        return rounded(x0, x1, y0, y1, radius, web, projection, offset)

    outer = profile(0.)
    inboard = profile(inset)
    soffit = top - band
    pane.prism(inboard, z - .06, soffit + .30)
    rim.prism(outer, soffit + .09, top - .28)
    lip.prism(profile(-.19), soffit, soffit + .33)
    lip.prism(outer, top - .34, top)
    topcoat.prism(profile(.37), top - .06, top + .026)
    if sill:
        lip.prism(profile(inset - .235), z - .063, z + sill)
    bars = kit.part("舷窗立梃", "tvSteel")
    spacing = 6.4 if web else 2.23
    for a, b in zip(inboard, inboard[1:] + inboard[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        if abs(dx) < .01 and not web:
            w, d, end = .26, .141, soffit + .12
        elif abs(dy) < .01:
            w, d, end = .146, .274, soffit + .14
        else:
            continue
        n = max(1, round((abs(dx) + abs(dy)) / spacing))
        # One post at the inside corner, shared by the adjoining faces.
        count = n if projection and b == inboard[-1] else n + 1
        for i in range(count):
            slab(bars, a[0] + dx*i/n, a[1] + dy*i/n, w, d, z, end)
    if not web:
        for a, b in zip(outer, outer[1:] + outer[:1]):
            length = max(1, round(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5 / 3.7))
            for n in range(length):
                t = n / length
                x, y = [v + t * (w - v) for v, w in zip(a, b)]
                slab(lip, x, y, .068, .068, soffit + .18, top)


def north_decks(kit, web):
    # Scale the stepped street front off the 2026 photograph. The upper
    # strip is set back behind the lower one, with a low sill in between.
    deckhouse(kit, web, -158.47, -51.22, -9.51, 22.84, DECK, 11.46, 5.96,
              projection=(-110.31, 8.81), band=2.32)
    deckhouse(kit, web, -156.78, -99.97, -5.64, 23.11, 11.44, 15.46, 7.71,
              projection=(-115.8, 9.30), sill=.49, band=2.11)
    # The small raised metal casing is visible in the front and north
    # obliques. Only the exposed faces resolve the pressed square panels.
    legs = kit.part("北翼 · 屋面钢架", "tvSteel")
    cover = kit.part("北翼 · 金属箱体", "granite")
    x, y = -119.37, -2.08
    for s in SIDES:
        slab(legs, x, y + s*2.46, 6.08, .24, 15.86, 16.08)
        for t in SIDES:
            slab(legs, x + t*2.94, y + s*2.46, .18, .24, 15.42, 15.89)
    slab(cover, x, y, 2.751, 5.502, 16.057, 17.891)
    if not web:
        panels = kit.part("北翼 · 冲压面板", "paleGranite")
        for z in (16.516, 17.433):
            for i in range(6):
                slab(panels, x - 1.374, y + (i - 2.5)*.917, .097, .861, z - .424, z + .424)
            for i in range(3):
                slab(panels, x + (i - 1)*.917, y - 2.75, .861, .097, z - .424, z + .424)


def outer(x):
    return 34.66 - .00906 * (x + 20.33) ** 2


def opening(t):
    return -40.19 + 64.23 * t, DECK + 16.38 * (4 * t * (1 - t)) ** .741 * (1.152 - .299 * t)


def wall_inscription(part, text, side, wall, projection, z, pitch, scale, **kwargs):
    """Keep the front face fixed and seat each stroke 16 mm into its panel."""
    half = (projection + .016) / 2
    raised_inscription(part, text, side, wall - projection + half, z, pitch, scale, half, **kwargs)


def hall(kit, web):
    ceramic = kit.part("客运大厅 · 双曲线拱墙", "tvWhite")
    roof = kit.part("银色筒拱", "paleGranite")
    sky = kit.part("弧窗", "deepGlass")
    beam = kit.part("白色幕墙肋", "stone")
    frame = kit.part("幕墙格扇", "tvSteel")
    n = 22 if web else 56
    arc = [opening(i / n) for i in range(n + 1)]
    left, right = -60.64, 33.08
    curve = [(left + (right - left) * i / n, outer(left + (right - left) * i / n)) for i in range(n + 1)]
    # The shadow below the projecting left shoulder is glazed separately.
    shoulder = [(-47.57 - 12.93 * (1 - t) ** 1.41, DECK + 13.89 * (1 - t ** 1.36))
                for t in (0, .23, .45, .63, .78, .91, 1)]
    outline = [*shoulder, *arc, (right, DECK), *reversed(curve)]
    _section(ceramic, 0, 0, 0, outline, FRONT, BACK)
    _section(sky, 0, 0, 0, list(reversed(arc)), FRONT + 4.29, BACK - 3.57)
    _section(sky, 0, 0, 0, [(-63.4, DECK), *reversed(shoulder)], FRONT + .97, BACK - .94)
    shell(roof, [[(x, y, z + .22) for x, z in curve] for y in (FRONT + .43, BACK - .39)], .34)
    for face, normal in ((FRONT, -1), (BACK, 1)):
        glass_y = FRONT + 4.29 if normal < 0 else BACK - 3.57
        for i in range(1, 28):
            x, high = opening(i / 28)
            slab(frame, x, glass_y + normal * .084, .164, .21, DECK, high)
            beam.beam((x, glass_y, high - .19), (x, face, high - .1), .194)
        for h in (8.64, 11.16, 14.11, 17.22, 19.29):
            spans = [x for x, z in arc if z > h]
            slab(frame, (min(spans) + max(spans)) / 2, glass_y + normal * .136,
                 max(spans) - min(spans), .27, h, h + .116)
        if not web:
            for i in range(1, 33):
                x = left + (right - left) * i / 33
                start = DECK
                if arc[0][0] < x < arc[-1][0]:
                    start = opening((x - arc[0][0]) / 64.23)[1]
                elif x < shoulder[-1][0]:
                    start = min(shoulder, key=lambda q: abs(q[0] - x))[1]
                slab(roof, x, face + normal * .02, .061, .053, start, outer(x))
    if not web:
        for i in range(1, 51):
            x = left + (right - left) * i / 51
            slab(beam, x, (FRONT + BACK) / 2, .057, BACK - FRONT - .71, outer(x) + .183, outer(x) + .283)
        for y in (FRONT + 1.32, BACK - 1.32):
            ribbon(beam, [(x, y, z + .252) for x, z in curve], .21)
    # A shallow, transparent awning fans out from the deeply recessed main wall.
    steps = 18 if web else 32
    fan = []
    for j in range(steps + 1):
        t = .079 + .697 * j / steps
        x, high = opening(t)
        edge = (x, FRONT - 4.83, 10.56)
        root = (x, FRONT + 3.56, max(10.68, high - 3.15))
        fan.append((edge, root))
        beam.beam((x, FRONT, high - .15), (x, FRONT, max(10.55, high - 3.17)), .157)
        beam.beam((x, FRONT, max(10.56, high - 3.15)), edge, .152)
    shell(kit.part("门厅采光雨棚", "tvGlass"), [list(row) for row in zip(*fan)], .15)
    slab(ceramic, -12.74, FRONT - 4.84, 46.85, .64, 9.97, 10.81)
    for x in (-25.18, -1.66):
        ceramic.cylinder(x, FRONT - 4.76, DECK, 10.58, .43, 10 if web else 20)
    for i in range(8):
        x = -27.21 + 3.95 * i
        slab(frame, x, FRONT + 4.01, .156, .37, DECK, 8.41)
        slab(beam, x, FRONT + 3.93, 3.95, .54, 8.4, 8.7)
    letters = kit.part("武汉科学技术馆", "cobalt")
    for i, char in enumerate("武汉科学技术馆"):
        x = -14 + (i - 3) * 7.48
        h = 26.68 - .0086 * (x + 13.81) ** 2
        wall_inscription(letters, char, 0, FRONT, .389, h, 0, .00352, face_only=web, center_x=x)
        if not web:
            wall_inscription(letters, "武汉科学技术馆"[6 - i], 2, -BACK, .365, h, 0, .00331, center_x=-x)
    if not web:
        wall_inscription(letters, "题毅方", 0, FRONT, .344, 19.28, 1.77, .00154, center_x=13.21)
        slab(kit.part("落款印章", "jhRed"), 16.29, FRONT - .18, 1.21, .39, 18.69, 19.91)


def tower(kit, web):
    casing = kit.part("武汉港 · 船桥", "tvWhite")
    silver = kit.part("信号塔框线", "paleGranite")
    pane = kit.part("信号塔竖窗", "tvGlass")
    grille = kit.part("垂直幕墙", "tvSteel")
    x, y = -106.4, 6.84
    slab(pane, x, y, 12.87, 14.94, 10.1, 50.44)
    slab(casing, x, y, 13.03, 14.97, 48.44, 55.23)
    # The forward and rear cheeks flare into the long strip of portholes.
    count = 8 if web else 22
    for sign in SIDES:
        edge = y + sign * 7.91
        flare = [(-101.46 + 15.91 * (1 - cos(i * pi / 2 / count)),
                  33.52 - 16.04 * sin(i * pi / 2 / count)) for i in range(count + 1)]
        profile = [(-112.61, 10.34), (-50.3, 10.34), (-50.3, 17.48),
                   *reversed(flare), (-101.46, 55.93), (-112.61, 53.99)]
        _section(casing, 0, 0, 0, profile, edge - 1.25, edge + 1.25)
        slab(casing, -113.11, edge, 1.71, 2.73, 15.56, 54.09)
        slab(silver, -114.61, edge * .94 + sign * .13, 4.32, 5.06, 40.82, 45.21)
        slab(pane, -114.64, edge * .94 + sign * .13, 4.52, 5.24, 41.4, 44.45)
        for j in range(5):
            slab(grille, x + 6.49 * sign, y + (j - 2) * 2.62, .2, .144, 17.3, 48.38)
            slab(grille, x + sign * 6.54, y + (j - 2) * 2.23, .23, .66, 49.45, 50.61)
        for j in range(10):
            slab(grille, x + sign * 6.51, y, .17, 12.97, 17.8 + j * 3.01, 17.96 + j * 3.01)
        for j in range(9):
            u = -98.46 + 4.63 * j
            ellipse = [(u + 1.31 * cos(i * pi / 6), 13.96 + .51 * sin(i * pi / 6)) for i in range(12)]
            _section(kit.part("舷窗", "deepGlass"), 0, 0, 0, ellipse,
                     edge + sign * 1.3 - .16, edge + sign * 1.3 + .16)
    slab(pane, -76.68, y, 47.78, 13.4, 11.23, 15.32)
    slab(silver, -76.68, y, 47.91, 13.56, 15.18, 15.64)
    # Each step extends from the glass shaft to the curved flank.
    for j in range(4):
        root, edge = x + 6.4, x + 9.955 + j * 1.58
        slab(casing, (root + edge) / 2, y, edge - root, 13.68, 27.24 - j * 2.83, 28.46 - j * 2.83)
    if not web:
        letters = kit.part("船桥题字", "cobalt")
        face = 7.91 + 1.25
        wall_inscription(letters, "武汉科学技术馆", 0, y - face, .42, 38.22, 3.2, .00281,
                         vertical=True, center_x=x)
        wall_inscription(kit.part("武汉港", "bronze"), "武汉港", 2, -y - face, .43, 36.54, 8.52, .00402,
                         vertical=True, center_x=-x)
        for j in range(5):
            slab(silver, -111.45 + j * 2.36, y - 9.18, .053, .068, 17.6, 54.21)
        grille.cylinder(x, y, 55.12, 58.84, .083, 8)
        grille.beam((x, y, 58.1), (x + 1.76, y, 58.1), .076)


def ventilators(kit, web):
    """Two scoops on the south wing. Their leading faces lean into the glazed mouths."""
    sail = kit.part("南翼 · 白色风斗", "tvWhite")
    glass = kit.part("风斗斜窗", "deepGlass")
    seams = kit.part("风斗收边", "tvSteel")
    for x, y, base, size in ((53.23, 6.64, 11.36, .89), (85.26, 7.4, 14.82, 1.06)):
        n = 8 if web else 17
        arc = [(x + size * (14.79 * cos(t) - 4.65), base + size * 15.13 * sin(t))
               for t in [i / n * pi / 2 for i in range(n + 1)]]
        profile = [(x - 4.36 * size, base), *arc, (x + .71 * size, base + 6.08 * size)]
        _section(sail, 0, 0, 0, profile, y - 10.71, y + 10.71)
        mouth = [(x + size * u, base + size * z) for u, z in
                 ((-9.79, 0), (-4.35, 0), (.72, 6.08), (-4.65, 15.1), (-10.27, 5.56))]
        _section(glass, 0, 0, 0, mouth, y - 10.54, y + 10.54)
        for i in range(5):
            v = y + (i - 2) * 5.13
            seams.beam((x - 10.37 * size, v, base + 5.56 * size),
                       (x - 4.66 * size, v, base + 15.17 * size), .174)
        if not web:
            for i in range(1, len(arc) - 1):
                u, z = arc[i]
                seams.beam((u, y - 10.69, z), (u, y + 10.69, z), .054)


def promenade(kit, web):
    deck = kit.part("临街高台", "jhTrim")
    rail = kit.part("沿江大道 · 梯墙", "tvWhite")
    dark = kit.part("架空层", "tvGlass")
    stone = kit.part("水岸台阶", "granite")
    slab(dark, -12.63, .75, 287.84, 49.06, .11, DECK - .35)
    slab(deck, -12.63, -.84, 292.52, 56.61, DECK - 1.03, DECK)
    stairs = ((-129, 1), (-96, 0), (-67, 1), (-26, 0), (13, 1), (52, 0), (88, 1), (118, 0))
    start = -159.05
    for x, flip in stairs:
        landing = x + (-5.47 if flip else 5.47)
        end = landing - .87
        slab(rail, (start + end) / 2, -29.07, end - start, .51, DECK - 2.56, DECK + .26)
        slab(rail, landing, -29.09, 1.79, .63, DECK - 2.56, DECK)
        start = landing + .87
    slab(rail, (133.79 + start) / 2, -29.07, 133.79 - start, .51, DECK - 2.56, DECK + .26)
    for x in range(-151, 131, 7):
        slab(deck, x, -27.6, .81, .82, .045, DECK - 1.01)
    step = Assembly("沿江大道 · 双向阶梯")
    stair = step.part("踏步", "stone")
    wall = step.part("扶墙", "tvWhite")
    total = 8 if web else 28
    for j in range(total):
        slab(stair, -4.66 + 9.31 * (j + .5) / total, 0, 9.31 / total, 3.43,
             .04, .06 + (DECK - .06) * (j + 1) / total)
    for v in SIDES:
        _section(wall, 0, 0, 0, [(-4.72, .064), (5.6, .064), (5.6, DECK + .96),
                                  (3.98, DECK + .96), (-4.72, .97)], v * 1.77 - .148, v * 1.77 + .148)
    slab(stair, 5.47, 0, 1.83, 3.55, DECK - .27, DECK)
    copies(step, [placement((x, -31.09, 0), pi if flip else 0) for x, flip in stairs])
    for x in range(-144, 125, 12):
        stone.cylinder(x, -25.62, DECK, DECK + .63, .88, 8)
        if not web:
            kit.part("盆景", "glaze").lathe([(.49, .59), (.98, 1.63), (.22, 2.46)], (x, -25.62, DECK), 8)
    for x in (-108, -37, 39, 110):
        slab(stone, x, 26.54, 8.32, 4.93, .06, DECK - .18)
        slab(deck, x, 26.61, 8.68, 5.23, DECK - .36, DECK + .03)


def build(web=False):
    ground("武汉港 · 客运站基座", 324.48, 64.04, x=2.5, y=-1.98, material="paleGranite")
    kit = Assembly("武汉科学技术馆")
    promenade(kit, web)
    north_decks(kit, web)
    deckhouse(kit, web, 25.38, 125.36, -8.31, 23.85, DECK, 11.46, 6.3)
    deckhouse(kit, web, 67.56, 122.02, -7.36, 23.42, 11.44, 15.16, 6.22)
    deckhouse(kit, web, 128.78, 163.57, -20.34, 25.51, .19, 6.47, 7.14)
    deckhouse(kit, web, 130.56, 161.21, -16.23, 23.03, 6.44, 12.15, 7.37)
    hall(kit, web)
    tower(kit, web)
    ventilators(kit, web)
    kit.finish()
