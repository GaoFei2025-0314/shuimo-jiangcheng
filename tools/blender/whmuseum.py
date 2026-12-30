"""武汉博物馆 · Municipal museum on Qingnian Road, facing northeast.

Use the 2025 aerial view and OSM building 369445342 / path 1323584375
to correct the offset Tripo site, its duplicated stairs and missing podium.
The structural brief gives 36.33 m overall and a 26.5 m atrium span.
The roof finial is modelled separately. Rear service elevations are inferred.
"""
from math import cos, pi, sin, tau

from mathutils import Vector

from civic import _section
from gardens import Assembly, flight, loft, slab
from hankou_facades import Front, Repeat, casement, panel, seams, terrain
from industrial import lettering
from mesh import placement
from tower import raised_inscription

REFERENCE = (143.5, -90, (-16.65, 1.91, -1.72))
DIRECTION = (.186, -1, .36)
SUN = (.737, .772, -1)
DETAILS = (
    ("foyer", "青年路 · 断开式门楣与玻璃雨篷", (0, -36.48, 11.111), (.21, -1, .126), 34.16),
    ("lightwell", "中庭 · 玻璃金字塔与格架", (0, -3.21, 28.476), (.501, -.899, .491), 49.124),
)
LEVEL = 5.075
ENTRY = -30.714
WING = -47.367
CENTER = -3.214
SIGNS = (-1, 1)
CORNERS = ((-1, -1), (1, -1), (1, 1), (-1, 1))


def block(part, x0, x1, y0, y1, z0, z1):
    slab(part, (x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0), abs(y1 - y0), z0, z1)


def face_grid(unit, a, b, z0, z1, web):
    """Dry-hung granite facing. Use wider courses on the distant map."""
    joints = unit.part("幕墙 · 花岗岩分缝", "granite")
    side = Front(a, b)
    n = max(1, round(side.width / (3.53 if web else 1.171)))
    m = max(1, round((z1 - z0) / (2.266 if web else 1.134)))
    seams(joints, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], n, m,
          web, width=.056 if web else .019, offset=.019 if web else .011)


def rim(unit, name, half, front, rear, low, high, *, width=.479, x=0):
    edge = unit.part(name, "paleGranite")
    metal = unit.part(name + " · 压边", "tvWhite")
    for y in (front, rear - width):
        block(edge, x - half, x + half, y, y + width, low, high)
        block(metal, x - half - .037, x + half + .037, y - .027, y + width + .027, high, high + .074)
    for a in (x - half, x + half - width):
        block(edge, a, a + width, front + width, rear - width, low, high)
        block(metal, a - .031, a + width + .031, front + width, rear - width, high, high + .076)


def strips(unit, web):
    """Two pairs on the lower hall and seven groups on the upper storey."""
    bay = Repeat("展厅 · 横向高窗")
    frame = bay.part("素石窗台", "tvWhite")
    trim = bay.part("窗框", "bridgeSteel")
    blue = bay.part("窄玻璃带", "jhWindow")
    # The lower pairs project 132 mm over the entrance. Carry the reveals
    # through that setback while retaining the sight lines of the frames.
    for s in SIGNS:
        panel(frame, 0, s * .393, 3.851, .143, .414, .264, web)
        panel(frame, s * 1.826, 0, .177, .861, .381, .231, web)
    panel(blue, 0, 0, 3.584, .713, .254, .104, web)
    for j in range(-2, 3):
        panel(trim, j * .589, 0, .078, .725, .091, .166, web)
    for s in SIGNS:
        for x in (12.318, 16.807):
            bay.poses.append(placement((s * x, ENTRY - .132, 14.737)))
        for x in (7.912, 12.358, 16.648):
            bay.poses.append(placement((s * x, -22.898, 21.071)))
    for j in range(-1, 2):
        bay.poses.append(placement((j * 3.458, -22.898, 21.071)))
    for s in SIGNS:
        for i in range(7):
            bay.poses.append(placement((s * 27.713, -2.011 + 4.981 * i, 14.713), s * pi / 2))
        for i in range(5):
            bay.poses.append(placement((s * 20.484, -15.991 + 6.177 * i, 21.075), s * pi / 2))
    bay.link()
    ledge = unit.part("外墙 · 水平带", "paleGranite")
    slab(ledge, 0, ENTRY - .113, 48.532, .382, 10.278, 10.572)
    slab(ledge, 0, ENTRY - .103, 48.617, .431, 16.307, 16.553)
    slab(ledge, 0, -22.899, 34.073, .582, 23.007, 23.36)


def masses(site, web):
    stone = site.part("展区 · 灰白石材", "paleGranite")
    toe = site.part("展区 · 基座", "granite")
    roof = site.part("展区 · 屋面", "qcSlate")
    edge = site.part("后院 · 石板", "stone")
    metal = site.part("后院 · 屋顶金属板", "bridgeSteel")
    # Retain the deeper west gallery, narrower centre and expanded service wing.
    footprint = [
        (-35.923, WING), (-23.319, WING), (-23.319, -66.096),
        (-23.819, -66.096), (-23.819, -67.249), (23.819, -67.249),
        (23.819, -66.096), (23.319, -66.096), (23.319, WING),
        (35.923, WING), (35.923, -6.136), (27.766, -6.136),
        (27.766, 32.193), (31.941, 32.193), (31.941, 47.664),
        (-31.941, 47.664), (-31.941, 34.262), (-27.766, 34.262),
        (-27.766, -8.093), (-35.923, -8.093),
    ]
    terrain("武汉博物馆 · 馆基", footprint)
    toe.prism(footprint, .038, .119)
    block(stone, -24.133, 24.133, ENTRY, 31.985, .096, 17.764)
    block(stone, -27.696, 27.696, -10.314, 34.338, .114, 17.76)
    block(roof, -24.139, 24.139, ENTRY + .061, 31.964, 17.751, 17.842)
    block(roof, -27.681, 27.681, -10.354, 34.293, 17.749, 17.826)
    face_grid(site, (-24.133, ENTRY), (24.133, ENTRY), LEVEL, 17.764, web)
    rim(site, "二层 · 挡水墙", 24.286, ENTRY - .174, 30.419, 17.699, 18.416)
    for s in SIGNS:
        a, b = (27.694 * s, -7.43), (27.694 * s, 33.721)
        face_grid(site, *(a, b)[::s], .723, 17.705, web)
        block(toe, 27.71 * s, 27.499 * s, -7.221, 32.271, .118, 1.631)
        block(edge, 27.781 * s, 27.439 * s, -7.241, 34.258, 17.724, 18.103)
        block(stone, s * 24.131, s * 27.718, -10.371, 1.236, 16.735, 17.763)
    block(stone, -20.451, 20.451, -22.88, 16.751, 17.789, 23.593)
    block(roof, -20.448, 20.448, -22.851, 16.708, 23.583, 23.717)
    rim(site, "上层 · 挡水墙", 20.555, -22.962, 16.864, 23.467, 24.361)
    face_grid(site, (-20.451, -22.88), (20.451, -22.88), 17.812, 23.574, web)
    for s in SIGNS:
        ends = ((s * 20.451, -22.881), (s * 20.451, 16.711))
        face_grid(site, *ends[::s], 17.803, 23.557, web)

    # Raised blue service awning just behind the gold lettering.
    cap = site.part("上檐 · 蓝灰色轻屋面", "wtGlass")
    battens = site.part("上檐 · 板缝", "tvGlass")
    slab(cap, 0, -25.617, 35.117, 5.667, 18.588, 18.845)
    seams(battens, [(-17.558, -28.451, 18.845), (17.558, -28.451, 18.845),
                    (17.558, -22.784, 18.845), (-17.558, -22.784, 18.845)],
          41 if web else 167, 1, web, width=.037)
    for j in range(-3, 4):
        slab(battens, j * 5.376, -25.637, 1.781, 5.514, 17.738, 18.648)
    block(stone, -31.903, 31.903, 32.228, 47.583, .10, 12.013)
    block(roof, -31.897, 31.898, 32.217, 47.58, 12.003, 12.172)
    rim(site, "后院 · 挡水墙", 31.949, 32.145, 47.651, 11.948, 12.839)
    face_grid(site, (31.903, 47.583), (-31.903, 47.583), .71, 11.996, web)
    rear = casement("后院 · 窗列", web, 2.846, 1.439, glass="jhWindow", cols=3,
                    rows=(), frame="bridgeSteel", trim=.118, sill=False)
    for j in range(-6, 7):
        for z in (3.076, 8.122):
            rear.poses.append(placement((j * 4.583, 47.616, z), pi))
    rear.link()
    for s in SIGNS:
        block(metal, 6.116 * s, 29.534 * s, 34.438, 45.491, 12.158, 12.56)
        block(metal, 5.567 * s, 23.472 * s, 18.193, 28.937, 17.833, 18.286)
        for j in range(8):
            slab(edge, s * (7.5 + j * 2.791), 39.972, .108, 11.021, 12.509, 12.627)
    strips(site, web)

def wings(site, web):
    stone = site.part("两翼 · 干挂外墙", "paleGranite")
    base = site.part("两翼 · 基石", "granite")
    shadow = site.part("两翼 · 檐口", "tvWhite")
    cap = site.part("两翼 · 灰蓝屋面", "tvSteel")
    sides = site.part("两翼 · 屋面立边", "tvGlass")
    deck = site.part("两翼 · 平台", "qcSlate")
    rib = site.part("两翼 · 金属屋面接缝", "wtSash")
    light = site.part("两翼 · 采光带", "wtGlass")
    door = casement("两翼 · 侧门", web, 2.724, 3.139, glass="deepGlass", frame="tvSteel",
                    cols=2, trim=.216, sill=False)
    for s, rear in ((-1, -8.157), (1, -6.204)):
        block(stone, 15.968 * s, 35.846 * s, WING, rear, .092, 11.609)
        block(base, 15.926 * s, 35.893 * s, WING - .069, rear, .098, 1.462)
        block(base, 15.939 * s, 35.874 * s, WING - .03, rear, 11.464, 11.727)
        block(deck, 15.988 * s, 35.821 * s, WING + .128, rear, 11.712, 11.835)
        rim(site, "两翼 · 挡水墙", 9.991, WING - .02, rear, 11.689, 12.447, x=s * 25.894)
        block(shadow, 17.313 * s, 34.482 * s, WING - .192, WING + .259, 11.024, 12.37)
        for a, b in (
            ((15.968 * s, WING), (35.846 * s, WING)),
            ((35.846 * s, WING), (35.846 * s, rear)),
            ((15.968 * s, ENTRY), (15.968 * s, WING)),
        ):
            face_grid(site, *(a, b)[::s], 1.492, 11.453, web)
        door.poses.append(placement((s * 15.944, -35.739, LEVEL + .027), -s * pi / 2))
        # Each low wing has an L-shaped roof returning towards the entrance.
        eave = [(16.388, -46.795), (35.337, -46.795), (35.337, -38.53),
                (22.691, -38.53), (22.691, -30.541), (16.388, -30.541)]
        crest = [(20.139, -40.446), (31.491, -40.446), (31.491, -38.53),
                 (22.691, -38.53), (22.691, -30.541), (20.139, -30.541)]
        lower = [(s * x, y, 12.064) for x, y in eave[::s]]
        upper = [(s * x, y, 14.832) for x, y in crest[::s]]
        loft(cap, [lower, upper])
        loft(sides, [upper, [(x, y, 15.167) for x, y, _ in upper]])
        for i in range(6):
            a, b, c, d = lower[i], lower[(i + 1) % 6], upper[(i + 1) % 6], upper[i]
            rib.beam(a, d, .097)
            if i not in ((2, 3) if s > 0 else (1, 2)):
                count = max(2, round((Vector(b) - Vector(a)).length / (.994 if web else .276)))
                seams(rib, (a, b, c, d), count, 1, web, width=.044 if web else .026)
        block(sides, 22.629 * s, 22.786 * s, -38.651, -30.555, 11.782, 15.157)
        block(sides, 22.659 * s, 31.499 * s, -38.591, -38.384, 11.783, 15.152)
        block(sides, 16.362 * s, 35.332 * s, -46.808, -46.641, 11.806, 12.095)
        if s < 0:
            block(light, -28.298, -24.662, -37.527, -12.507, 12.322, 12.609)
            for j in range(5):
                slab(sides, -26.482, -14.085 - j * 5.355, 3.357, .623, 11.821, 12.347)
        for j in range(4):
            slab(base, s * 35.678, rear - 2.631 - j * 6.014, .529, .819, 1.419, 11.716)
    door.link()


def skylight(site, web):
    """Square pyramidal glazing on a shallow hipped steel curb."""
    dark = site.part("中庭 · 通风层", "tvGlass")
    base = site.part("中庭 · 斜屋面", "bridgeSteel")
    metal = site.part("中庭 · 立边", "wtSash")
    glass = site.part("中庭 · 蓝色采光顶", "wtGlass")
    rail = site.part("中庭 · 网架", "steel")
    highlight = site.part("中庭 · 角梁", "wtSash")
    pin = site.part("中庭 · 避雷针", "tvSteel")
    eave = [(x * 18.379, CENTER + y * 18.986, 23.706) for x, y in CORNERS]
    top = [(x * 13.164, CENTER + y * 13.165, 26.846) for x, y in CORNERS]
    loft(base, [eave, top])
    slab(dark, 0, CENTER, 26.011, 26.011, 26.798, 27.794)
    slab(rail, 0, CENTER, 26.721, 26.721, 27.591, 27.979)
    for i in range(4):
        a, b, c, d = eave[i], eave[(i + 1) % 4], top[(i + 1) % 4], top[i]
        seams(metal, (a, b, c, d), 27 if web else 117, 1, web, width=.044 if web else .025)
        metal.beam(a, d, .093)
    apex = Vector((0, CENTER, 36.33))
    ring = [Vector((x * 13.25, CENTER + y * 13.25, 27.968)) for x, y in CORNERS]
    glass.solid(ring + [apex], [(i, (i + 1) % 4, 4) for i in range(4)] + [(3, 2, 1, 0)])
    for i, a in enumerate(ring):
        b = ring[(i + 1) % 4]
        highlight.beam(a, apex, .086)
        normal = (b - a).cross(apex - a).normalized()
        half = 10 if web else 16

        def seam(p, q):
            if web:
                offset = normal * .043
                edge = (q - p).cross(normal).normalized() * .034
                rail.solid([p + offset - edge, p + offset + edge,
                            q + offset + edge, q + offset - edge], [(0, 1, 2, 3)])
            else:
                rail.beam(p, q, .059)

        for j in range(1, half):
            t = j / half
            seam(a.lerp(apex, t), b.lerp(apex, t))
            # Lines running up the pitch stay parallel, as in the interior photograph.
            for p in (a, b):
                seam(p.lerp((a + b) / 2, t), p.lerp(apex, t))
        seam((a + b) / 2, apex)
    pin.cylinder(0, CENTER, 36.214, 39.537, .046, 6)

    vents = Repeat("中庭 · 双机组")
    frame = vents.part("设备座", "tvSteel")
    casing = vents.part("机盖", "paleGranite")
    slats = vents.part("百叶", "granite")
    slab(frame, 0, 0, 2.826, 3.18, 23.727, 25.489)
    for s in SIGNS:
        for t in SIGNS:
            slab(casing, s * .653, t * .694, 1.136, 1.168, 25.468, 25.779)
            if not web:
                for j in range(-4, 5):
                    slab(slats, s * .653, t * .694 + .111 * j, .912, .036, 25.766, 25.808)
    for s in SIGNS:
        for x in (-8.781, 0, 8.781):
            vents.poses.append(placement((x, CENTER + s * 17.991, 0)))
    vents.link()
    slab(rail, -2.319, -20.21, 1.173, 3.691, 25.119, 25.626)
    rail.beam((-2.319, -18.439, 25.341), (-1.061, -16.103, 27.238), .667, .461)

def nameplate(site, web):
    """Raised traditional lettering and the little square museum symbol to its left."""
    gold = site.part("主入口 · 武漢博物館", "ochre")
    brackets = site.part("主入口 · 字架", "tvSteel")
    y, z = ENTRY + .142, 19.937
    raised_inscription(gold, "武漢博物館"[::-1], 0, y, z, 2.681, .001846, .097, face_only=web)
    for j in range(-3, 3):
        for s in SIGNS:
            slab(brackets, j * 2.681 + .483 * s, y + .116, .071, .072, 18.456, 20.562)
    slab(brackets, -1.359, y + .081, 15.626, .116, 18.459, 18.613)
    x = -8.075
    for s in SIGNS:
        slab(gold, x + s * .916, y, .111, .219, z - .859, z + .859)
        slab(gold, x, y, 1.752, .219, z + s * .916 - .056, z + s * .916 + .056)
        slab(gold, x + s * .423, y + .01, .362, .163, z - .181, z + .152)
        gold.beam((x + s * .809, y, z + .921), (x + s * .915, y, z + .812), .11)
        gold.beam((x + s * .809, y, z - .921), (x + s * .915, y, z - .812), .11)
    _section(gold, x, y, 0, [(-.481, z + .186), (.481, z + .186), (0, z + .547)], -.112, .119)
    if not web:
        # A narrow rail carries the six small letters between the two uprights.
        slab(brackets, x, y + .083, 1.81, .081, z - .527, z - .459)
        lettering(gold, "MUSEUM", x, y, z - .491, 1.376, .238, .106)


def canopy(site, web):
    """Glass gable suspended below the broken central lintel."""
    stone = site.part("主入口 · 石门框", "granite")
    trim = site.part("主入口 · 门套", "paleGranite")
    silver = site.part("主入口 · 雨棚边梁", "bridgeSteel")
    metal = site.part("主入口 · 点支承钢架", "tvSteel")
    light = site.part("主入口 · 玻璃折光", "steel")
    sky = site.part("主入口 · 雨棚玻璃", "tvSteel")
    door = site.part("主入口 · 玻璃门", "deepGlass")
    rail = site.part("主入口 · 门边", "wtSash")
    y = -41.168
    for s in SIGNS:
        slab(stone, s * 6.087, y, 1.378, 1.428, LEVEL, 12.858)
        block(stone, s * .356, s * 6.783, y - .744, y + .738, 11.558, 12.861)
        block(trim, s * 6.731, s * 7.432, y - .655, y + .674, 7.097, 10.891)
        block(trim, s * 4.829, s * 5.45, y - .657, y + .637, 8.201, 10.727)
        slab(rail, s * 3.779, y, .613, .254, 12.817, 13.003)
    leading = -47.496
    eave, ridge, half = 9.678, 11.039, 5.269
    _section(light, 0, leading, 0, [(-half, eave), (half, eave), (0, ridge)], -.12, .058)
    slab(metal, 0, leading, 10.643, .331, eave - .247, eave + .021)
    slab(silver, 0, (leading + ENTRY) / 2, .217, ENTRY - leading, ridge - .284, ridge)
    for s in SIGNS:
        x = s * half
        slab(metal, x, (leading + ENTRY) / 2, .238, ENTRY - leading, eave - .313, eave + .019)
        # Retain open intervals so the lower steel frame reads through this light roof.
        for i in range(9):
            a = leading + i * (ENTRY - leading) / 9
            b = leading + (i + 1) * (ENTRY - leading) / 9
            lip = .083 if web else .054
            shape = [(0, ridge), (x, eave), (x, eave + .046), (0, ridge + .046)]
            _section(sky, 0, 0, 0, shape[::s], a + lip, b - lip)
            if not web:
                for j in range(1, 4):
                    xx, z = x * j / 4, ridge - j * (ridge - eave) / 4
                    silver.beam((xx, a, z + .049), (xx, b, z + .049), .064)
                    silver.cylinder(xx, a + .157, z + .014, z + .086, .073, 8)
        for i in range(10):
            t = leading + i * (ENTRY - leading) / 9
            metal.beam((0, t, ridge - .145), (x, t, eave - .145), .152, .19)
            silver.beam((0, t, ridge + .02), (x, t, eave + .02), .076)
        for j in range(1, 4):
            xx, z = x * j / 4, ridge - j * (ridge - eave) / 4
            slab(silver, xx, leading - .138, .047, .082, eave, z + .034)

    # Narrow entrance doors sit well inside the tall portal.
    slab(trim, 0, ENTRY - .153, 6.909, .442, LEVEL, 8.861)
    slab(door, 0, ENTRY - .376, 6.375, .198, LEVEL + .009, 8.583)
    for i in range(-3, 4):
        slab(rail, 1.051 * i, ENTRY - .507, .074, .158, LEVEL, 8.592)
    for z in (6.003, 7.714, 8.421):
        slab(rail, 0, ENTRY - .522, 6.283, .169, z - .037, z + .037)
    slab(rail, 0, ENTRY - .629, 6.638, .821, LEVEL, LEVEL + .052)
    nameplate(site, web)


def cycads(web):
    plant = Repeat("前庭 · 苏铁盆栽")
    pot = plant.part("陶盆", "oldOchre")
    stem = plant.part("茎", "timber")
    deep = plant.part("下叶", "pineNeedles")
    green = plant.part("新叶", "glaze")
    n = 8 if web else 16
    pot.lathe([(.228, 0), (.321, .372), (.357, .42), (.326, .491)], sides=n)
    stem.cylinder(0, 0, .477, .912, .117, n)
    for j in range(11 if web else 32):
        a = 2.4 * j
        part = green if j % 3 == 0 else deep
        length = .721 + .147 * cos(j)
        path = ((0, .89), (.41, 1.137), (.83, 1.014), (1, .723))
        verts = []
        for k, (u, z) in enumerate(path):
            w = (.031, .129, .081, .007)[k]
            h = z + u * sin(1.417 * j) * .309
            for side in SIGNS:
                verts.append((length * u * cos(a) - w * side * sin(a),
                              length * u * sin(a) + w * side * cos(a), h))
        part.solid(verts, [(i, i + 2, i + 3, i + 1) for i in (0, 2, 4)])
    return plant


def planters(site, web):
    cycad = cycads(web)
    stone = site.part("前庭 · 树池", "granite")
    leaf = site.part("前庭 · 绿篱", "pineNeedles")
    for s in SIGNS:
        slab(stone, s * 8.036, -32.773, 4.428, 2.013, LEVEL, LEVEL + .329)
        slab(leaf, s * 8.036, -32.773, 4.144, 1.792, LEVEL + .324, LEVEL + .948)
        for x, y, scale in (
            (14.119, -31.524, 1.201), (15.036, -38.446, .893), (15.022, -41.327, .846),
            (15.031, -44.38, 1.153), (14.943, -47.486, 1.143), (17.521, -49.927, 1.092),
            (20.871, -48.905, .867), (6.114, -45.399, 1.18), (18.827, -59.113, .955),
        ):
            cycad.poses.append(placement((x * s, y, LEVEL if y > -57 else 3.045), x, (scale,) * 3))
    cycad.link()

    box = Repeat("大阶 · 中线盆树")
    planter = box.part("方钵", "paleGranite")
    stem = box.part("树干", "timber")
    foliage = box.part("叶团", "glaze")
    tip = box.part("叶梢", "pineNeedles")
    slab(planter, 0, 0, 1.071, .654, 0, .537)
    stem.cylinder(0, 0, .426, .988, .062, 6)
    foliage.lathe([(.054, .762), (.419, .984), (.461, 1.401), (.283, 1.972),
                   (.053, 2.308)], sides=7 if web else 13)
    for j in range(7 if web else 32):
        t = j / (7 if web else 32)
        a, z, r = 2.4 * j, .843 + t * 1.061, .283 - .197 * t
        tip.lathe([(.039, z), (r, z + .19), (.049, z + .421)], (.316 * cos(a), .316 * sin(a), 0), 4)
    for i in range(3):
        for j in range(-1, 2) if i == 0 else (0,):
            box.poses.append(placement((j * 1.132, -63.174 + i * .92, 1.872 + .435 * i)))
    box.poses.append(placement((0, -59.858, 3.045)))
    box.poses.append(placement((0, -58.423, 3.045)))
    for i in range(5):
        box.poses.append(placement((0, -57.026 + i * .986, 3.335 + i * .435)))
    box.link()

def approach(site, web):
    """Three shallow lead-in steps, two flights, and a broad intermediate landing."""
    stone = site.part("大阶 · 花岗石", "paleGranite")
    edge = site.part("大阶 · 踏面端部", "granite")
    rail = site.part("大阶 · 不锈钢扶手", "wtSash")
    curb = site.part("大阶 · 侧栏板", "paleGranite")
    plants = site.part("大阶 · 斜花台", "pineNeedles")
    floor = site.part("前庭 · 石坪", "tvWhite")
    joint = site.part("前庭 · 石板分缝", "paleGranite")
    block(stone, -22.729, 22.729, -52.79, WING, .103, LEVEL - .023)
    block(stone, -16.217, 16.217, WING - .029, ENTRY, .097, LEVEL - .021)
    for half, front, end in ((22.724, -52.799, WING), (16.096, WING, ENTRY)):
        block(floor, -half, half, front, end, LEVEL - .047, LEVEL)
        seams(joint, [(-half, front, LEVEL), (half, front, LEVEL), (half, end, LEVEL), (-half, end, LEVEL)],
              round(half * 1.7), round((end - front) * .891), web, width=.052 if web else .019)
    block(stone, -22.794, 22.794, -60.568, -57.472, .11, 3.045)
    for front, end, start, top, n, width in (
        (-67.253, -66.088, .087, .435, 3, 47.601),
        (-66.088, -60.568, .435, 3.045, 18, 45.641),
        (-57.472, -52.792, 3.045, LEVEL, 14, 45.531),
    ):
        flight(stone, 0, front, width, end - front, start, top, n)
        if n > 3:
            # Full depth under the two runs to meet the street without a floating tread.
            block(stone, -width / 2, width / 2, front, end, .091, start + .012)
        for j in range(n):
            z = start + (top - start) * (j + 1) / n
            y = front + (end - front) * j / n
            slab(edge, 0, y + .019, width, .057, z - .039, z + .003)
        if n == 3:
            continue
        for s in SIGNS:
            for r in (5.962, 19.294):
                x = r * s
                for i in range(4):
                    t = .058 + .296 * i
                    h = start + t * (top - start)
                    rail.cylinder(x, front + t * (end - front), h - .048, h + 1.081, .047, 6)
                for j in (0,) if web else SIGNS:
                    xx = x + j * .072
                    rail.beam((xx, front, start + 1.081), (xx, end, top + 1.081), .094 if web else .067)
                if not web:
                    for t in (.058, .946):
                        z = start + t * (top - start)
                        rail.box((x, front + t * (end - front), z + 1.054), (.213, .041, .061))

    for s in SIGNS:
        x = s * 14.137
        side = s * 23.019
        for a, b, low, high in ((-66.059, -60.576, .478, 3.045),
                                (-60.576, -57.472, 3.045, 3.045), (-57.472, -52.511, 3.045, LEVEL)):
            _section(curb, side, 0, pi / 2, [(a, .076), (b, .076), (b, high + .921), (a, low + .921)],
                     -.318, .318)
            edge.beam((side, a, low + .915), (side, b, high + .915), .714, .116)
        block(curb, side - .318, side + .318, -52.514, WING, .091, LEVEL + .926)
        # Three runs of the planter follow the change in pitch at the landing.
        ledges = ((-66.057, .439, 1.335), (-60.561, 3.046, 3.795),
                  (-57.466, 3.048, 4.087), (-52.511, LEVEL, 6.026))
        for (a, floor0, z0), (b, floor1, z1) in zip(ledges, ledges[1:]):
            _section(edge, x, 0, pi / 2,
                     [(a - .078, floor0 - .121), (b, floor1 - .121),
                      (b, z1 - .396), (a - .078, z0 - .396)], -2.033, 2.033)
            m = 5 if web else 17
            rings = []
            for i in range(m + 1):
                t = i / m
                y = a + t * (b - a)
                height = z0 + t * (z1 - z0)
                w = 1.884 + .04 * sin(7.11 * y)
                h = height + .053 * cos(7.71 * y)
                rings.append([(x + u, y, z) for u, z in
                              ((-w, height - .59), (-w, h - .127), (-w + .127, h), (0, h + .041),
                               (w - .117, h), (w, h - .113), (w, height - .59))])
            loft(plants, rings)
    planters(site, web)


def build(web=False):
    site = Assembly("武汉博物馆")
    masses(site, web)
    wings(site, web)
    skylight(site, web)
    canopy(site, web)
    approach(site, web)
    return site.finish()
