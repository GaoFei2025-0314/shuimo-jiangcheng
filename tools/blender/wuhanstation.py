"""武汉站 · 站桥合一的九重波浪屋面，西广场在 -Y。

The Tripo scan resolves the west gable as a shallow slice. Extend its central
section using the AREP site plan and longitudinal section. The two rows of
four canopies curve outwards at mid-span over eleven platforms.
"""

from math import pi

from civic import _section
from gardens import Assembly, slab
from industrial import copies, ground, lettering, ribbon, shell
from mesh import Part, placement
from tower import raised_inscription

REFERENCE = (118.3, -90, (0, -143.6, 0))
DIRECTION = (.247, -1, .331)
DETAILS = (
    ("west", "西广场 · 主拱与双层进站", (0, -137.7, 34.01), (.031, -1, .169), 183.2),
    ("canopies", "翼端翘檐 · 桁架与列车站台", (133.7, -122.8, 19.83), (.536, -1, .259), 174.5),
)
BACKDROP = (.681, .672, .613, 1)
EXPOSURE = -.172
SUN = (.783, .984, -1)

# The five 116 m arches span the passenger hall. Track level is on the bridge.
FLOOR = 19.54
TRACK = 9.216
SPAN = 116
FRONT = 127.25
HALF = 74.1
LEAF = 36.975


def main_point(t, v):
    """Roof shell surface. At the tips, flared lips leave the glazing in deep shade."""
    k = abs(t)
    x = t * (HALF + 16.13 * (1 - v * v))
    front = -155.57 - 10.45 * max(0, 1 - (k / .436) ** 2) ** 2
    back = 142.83 - 1.66 * k * k
    y = front + (back - front) * (v + 1) / 2
    crest = max(0, 1 - (k / .623) ** 2) ** 3
    tip = max(0, (k - .724) / .276)
    z = 38.617 + 19.972 * crest - 4.091 * tip * tip - (.72 + 1.91 * crest) * (1 - v * v)
    return x, y, z


def leaf_point(index, t, v):
    """A seam steps forward 5 m each time it passes under the neighbouring lip."""
    x = HALF + (t + index) * LEAF + 16.13 * (1 - v * v)
    front = -149.92 + index * 5.423
    back = 142.98 - 1.462 * (index + t)
    y = front + (back - front) * (v + 1) / 2
    z = 34.91 - 16.23 * (t - .639) ** 2 - .338 * index - .98 * (1 - v * v)
    return x, y, z


def panel(kit, label, fn, web, central):
    tile = kit.part(label + " · 铝镁板", "paleGranite")
    tile.smooth_angle = 43
    rim = kit.part(label + " · 弧形封边", "tvWhite")
    ribs = kit.part(label + " · 咬合缝", "tvSteel")
    muntin = kit.part(label + " · 支承曲梁", "tvWhite")
    u0 = -1 if central else 0
    count = (28 if web else 68) if central else (6 if web else 16)
    along = 8 if web else 18
    ts = [u0 + (1 - u0) * k / count for k in range(count + 1)]
    vs = [j * 2 / along - 1 for j in range(along + 1)]
    rows = [[fn(t, v) for t in ts] for v in vs]
    if central:
        sky = kit.part("站房 · 中脊采光带", "granite")
        sky.smooth_angle = 43
        k = round(count * .291)
        for material, strip in ((tile, slice(0, k + 1)), (sky, slice(k, -k)), (tile, slice(-k - 1, None))):
            shell(material, [row[strip] for row in rows], .92)
    else:
        shell(tile, rows, .92)
    for v in (-1, 1):
        ribbon(rim, [fn(t, v) for t in ts], 1.01, 1.426)
    for t in (u0, 1):
        ribbon(rim, [fn(t, v) for v in vs], .91, 1.327)
    if web:
        for t in ((-.417, 0, .417) if central else (.42,)):
            ribbon(ribs, [fn(t, v) for v in vs], .615, .133)
        return
    # Translucent-looking strips follow the main ribs instead of crossing over the panel joints.
    n = 75 if central else 15
    for k in range(1, n):
        t = u0 + (1 - u0) * k / n
        ribbon(ribs, [fn(t, v) for v in vs], .086 if k % 5 else .162, .164)
    for i in range(1, 32):
        v = i / 16 - 1
        ribbon(ribs, [fn(t, v) for t in ts], .087 if i % 7 else .254, .093)
        if i < 5 or i > 27 or i % 3 == 0:
            ribbon(muntin, [(x, y, z - 1.06) for x, y, z in (fn(t, v) for t in ts)], .205, .366)
    for t in ts[1:-1:2]:
        ribbon(muntin, [(x, y, z - 1.065) for x, y, z in (fn(t, v) for v in vs)], .174, .294)


def roof(site, web):
    panel(site, "站房", main_point, web, True)
    # Opposite flanks share a curved profile, but their front and back edges differ.
    for i in range(4):
        for sign in (-1, 1):
            def leaf(t, v):
                x, y, z = leaf_point(i, t if sign == 1 else 1 - t, v)
                return sign * x, y, z
            panel(site, f"第{i + 1}翼", leaf, web, False)


def trusses(web):
    fork = Assembly("雨棚立柱")
    tree = fork.part("树形钢撑", "tvWhite")
    collar = fork.part("柱脚", "tvSteel")
    collar.cylinder(0, 0, TRACK, TRACK + .789, 1.388, 8)
    for x, z in ((-5.182, 27.88), (10.112, 32.47), (19.57, 32.81)):
        tree.beam((0, 0, TRACK + .616), (x, 0, z), .881)
    if not web:
        for dx in (-1, 1):
            for dy in (-1, 1):
                tree.beam((0, 0, TRACK + 1), (dx * 5.168, dy * 5.836, 31.48 if dx > 0 else 27.83), .406)
    poses = []
    for y in (-105.817, -62.935, -20.058, 22.83, 65.73, 108.61):
        for sign in (-1, 1):
            for i in range(4):
                v = (y + 149.92 - i * 5.423) / (142.98 - 1.462 * (i + .185) + 149.92 - i * 5.423) * 2 - 1
                x, _, _ = leaf_point(i, .185, v)
                dz = .98 * v * v - .338 * i
                poses.append(placement((x * sign, y, -TRACK * dz / 23.5),
                                       0 if sign > 0 else pi, scale=(1, 1, 1 + dz / 23.5)))
    copies(fork, poses)

    main = Assembly("五榀主拱")
    white = main.part("拱肋", "tvWhite")
    webbing = main.part("钢腹杆", "tvSteel")
    n = 22 if web else 54
    xs = [SPAN * (i / n - .5) for i in range(n + 1)]
    def foot(x):
        head = min(main_point(x / (HALF + 16.13 * (1 - v * v)), v)[2] for v in (-.765, 0, .765))
        return head - 2.33 - 23.18 * max(0, (abs(x) - 31) / 27) ** 1.47
    ribbon(white, [(x, 0, foot(x)) for x in xs], 1.389, 1.58)
    for x in (-58, 58):
        white.beam((x, 0, TRACK), (x, 0, 13.473), 2.448)
        white.beam((x, 0, TRACK + 1.523), (x * 1.342, 0, 34.671), 1.339)
        white.beam((x, 0, TRACK + 1.523), (x * .974, 0, 37.11), .776)
    if not web:
        for i, x in enumerate(xs):
            z = min(main_point(x / (HALF + 16.13 * (1 - v * v)), v)[2] for v in (-.765, 0, .765))
            webbing.beam((x, 0, foot(x)), (x, 0, z - .931), .339)
            if i:
                webbing.beam((xs[i - 1], 0, foot(xs[i - 1])), (x, 0, z - .921), .299)
    copies(main, [placement((0, y, 0)) for y in (-105.817, -62.935, 1.39, 65.73, 108.61)])


def portal(web):
    facade = Assembly("东西进站厅")
    glass = facade.part("蓝灰玻璃", "deepGlass")
    frame = facade.part("钢铝格栅", "tvSteel")
    white = facade.part("拱边与前支撑", "tvWhite")
    shadow = facade.part("内拱", "tvScreen")
    red = facade.part("武汉站", "lantern")
    n = 24 if web else 52
    xs = [i * 2 * HALF / n - HALF for i in range(n + 1)]
    def edge(x):
        t = abs(x) / (HALF + 5.63)
        return main_point(t, -.746)[2] - 1.046
    outline = [(-HALF, FLOOR), (HALF, FLOOR)] + [(x, edge(x)) for x in reversed(xs)]
    _section(glass, 0, -FRONT, 0, outline, 0, 1.55)
    for i in range(-16, 17, 2 if web else 1):
        x = i * 4.517
        slab(frame, x, -FRONT - .078, .222 if i % 2 == 0 else .128, .341, FLOOR, edge(x))
    for z in range(22, 57, 4 if web else 2):
        h = max((abs(x) for x in xs if edge(x) > z), default=0)
        if h:
            frame.box((0, -FRONT - .096, z), (h * 2, .275, .178))
    # A pair of white raking jambs forms the frame of the glass elevation.
    path = []
    for i in range(-n // 2, n // 2 + 1):
        t = i / (n / 2)
        x = t * 34.33
        z = FLOOR + 35.742 * (1 - t * t) ** 1.295
        path.append((x, -FRONT - .816, z))
    ribbon(shadow, [(x, y, z - .48) for x, y, z in path], 2.374, 2.794)
    ribbon(white, [(x, y - 1.01, z) for x, y, z in path], 1.232, 1.002)
    for sign in (-1, 1):
        for x, dx, z in ((34.21, 6.63, 37.04), (46.89, -3.86, 36.53), (55.68, 16.24, 35.027)):
            white.beam((sign * x, -FRONT - .726, FLOOR),
                       ((x + dx) * sign, -FRONT - 8.85, z), .925)
        frame.box((44.6 * sign, -FRONT - 1.04, FLOOR + .248), (19.45, 3.371, .522))
    # Raised metal letters are fixed directly to the curtain wall behind the grid.
    raised_inscription(red, "武汉站"[::-1], 0, -FRONT - .387, 38.34, 6.403, .005379, .406)
    if web:
        # The back caps are entirely within the glazing.
        red.faces = [f for f in red.faces if any(red.vertices[i][1] < -FRONT for i in f)]
    else:
        lettering(red, "WUHAN RAILWAY STATION", 0, -FRONT - .191, 34.583, 18.62, .763, .416)
        inset = facade.part("进站闸门", "jhWindow")
        for k in range(-4, 5):
            x = k * 5.17
            inset.box((x, -FRONT - .341, FLOOR + 2.029), (4.853, .76, 4.066))
            frame.box((x, -FRONT - .831, FLOOR + 2.053), (.15, .282, 4.109))
            frame.box((x, -FRONT - .875, FLOOR + 4.151), (5.23, .899, .509))
    copies(facade, [placement((0, 0, 0), angle) for angle in (0, pi)])


def viaduct(web):
    """A raised drop-off loop frames, but does not occlude, the ground-floor arrival hall."""
    entrance = Assembly("站前落客层")
    slab_part = entrance.part("混凝土桥面", "paleGranite")
    piers = entrance.part("桥墩", "tvWhite")
    panes = entrance.part("到达层", "tvGlass")
    deck = entrance.part("车道", "deck")
    rail = entrance.part("栏板", "tvWhite")
    curb = entrance.part("人行道边", "tvSteel")
    slab(slab_part, 0, -137.407, 170, 42.04, FLOOR - 1.873, FLOOR)
    slab(panes, 0, -120.2, 149.7, 13.81, .051, FLOOR - 1.863)
    for x in (-72, -50, -28, 28, 50, 72):
        piers.cylinder(x, -150.922, .05, FLOOR - 1.841, 1.637, 8 if web else 18)
        if not web:
            piers.lathe([(1.66, FLOOR - 3.116), (2.835, FLOOR - 1.83)], (x, -150.922, 0), 16)
    for k in range(-10, 11, 2 if web else 1):
        slab(curb, k * 6.924, -127.219, .512, .397, .041, FLOOR - 1.626)
    slab(piers, 0, -127.367, 149.94, 1.314, 8.474, 9.651)
    if not web:
        doors = entrance.part("到达厅门廊", "deepGlass")
        slab(doors, 0, -127.638, 47.57, .897, .04, 6.44)
        slab(curb, 0, -128.928, 51.97, 4.346, 6.327, 6.893)
        for i in range(-7, 8):
            slab(rail, 3.305 * i, -128.164, .172, .299, .035, 6.384)
        for z in (3.74, 5.03):
            slab(curb, 0, -128.205, 47.4, .236, z, z + .184)
        for sign in (-1, 1):
            slab(panes, sign * 63.93, -132.17, 19.131, 13.859, .024, 12.271)
            slab(slab_part, sign * 63.93, -132.17, 19.271, 14.015, 12.16, 12.611)
            for j in range(-3, 4):
                slab(rail, sign * 63.93 + j * 2.981, -139.139, .187, .176, .047, 12.327)
            for z in (4.565, 8.94):
                slab(curb, sign * 63.93, -139.172, 19.318, .27, z, z + .289)
    slab(deck, 0, -151.019, 169.999, 14.181, FLOOR - .109, FLOOR + .08)
    slab(rail, 0, -158.141, 170, .635, FLOOR - .208, FLOOR + 1.114)
    for sign in (-1, 1):
        # The approaches merge into the city at the two far edges of the model.
        line = [(sign * (85 + 168 * t), -151.019 + 22 * t * t,
                 FLOOR - .827 - (FLOOR - 1.655) * (t * t * (3 - 2 * t))) for t in (0, .23, .48, .71, .91, 1)]
        ribbon(slab_part, line, 14.337, 1.652)
        ribbon(deck, [(x, y, z + .883) for x, y, z in line], 14.112, .145)
        for side in (-1, 1):
            ribbon(rail, [(x, y + side * 6.986, z + 1.302) for x, y, z in line], .415, 1.017)
        for x, y, z in line[1:-1]:
            if z > 2:
                piers.cylinder(x, y, .037, z - .67, 1.463, 8 if web else 16)
        slab(panes, sign * 55.65, -87.4, 5.15, 59.179, TRACK, FLOOR - .927)
    copies(entrance, [placement((0, 0, 0), angle) for angle in (0, pi)])


def platforms(site, web):
    span = 519.83
    # Each pair of tracks shares one gap between adjacent platforms.
    bed = site.part("高架车场 · 轨道板", "tvSteel")
    walls = site.part("高架车场 · 两翼墙", "granite")
    slab(bed, 0, 1.36, span, 228, TRACK - 1.372, TRACK)
    slab(walls, 0, 1.36, 154, 229.3, .025, TRACK - 1.264)
    aisle = site.part("高架通道", "tvWhite")
    slab(aisle, 0, 0, 148.4, 242.1, FLOOR - 1.579, FLOOR)
    enclosure = site.part("候车厅玻璃端墙", "tvGlass")
    for sign in (-1, 1):
        slab(enclosure, sign * 73.91, 0, .793, 252.126, FLOOR, 33.2)
    for y in (-108, -64, -20, 22, 65, 109):
        for x in (-245, -203, -157, -111, 111, 157, 203, 245):
            slab(walls, x, y, 3.065, 4.48, .042, TRACK - 1.333)
    island = Assembly("站台")
    top = island.part("安全边线", "paleGranite")
    slab(top, 0, 0, span, 11.73, TRACK - .014, TRACK + 1.268)
    if not web:
        paint = island.part("站台黄线", "ochre")
        for y in (-4.922, 4.922):
            slab(paint, 0, y, span, .193, TRACK + 1.224, TRACK + 1.286)
    copies(island, [placement((0, j * 21.42 + 1.37, 0)) for j in range(-5, 6)])
    tracks = Part("二十股道 · 钢轨", "tvScreen")
    for y in (-.718, .718):
        slab(tracks, 0, y, span, .158, TRACK - .012, TRACK + .262)
    tracks.instance([placement((0, (j + .5) * 21.42 + 1.37 + dy, 0))
                     for j in range(-5, 5) for dy in (-2.295, 2.295)])


def build(web=False):
    ground("站房硬地", 523.8, 334.1, y=-3.131, material="granite")
    site = Assembly("武汉站")
    platforms(site, web)
    viaduct(web)
    portal(web)
    trusses(web)
    roof(site, web)
    return site.finish()
