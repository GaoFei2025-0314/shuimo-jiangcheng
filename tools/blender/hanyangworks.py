"""汉阳造 · 十七号厂房、西山墙与夹道前场。

The Tripo segmentation follows the L-shaped cantilever and horse head.
Its sections locate the cheek, brow and muzzle. Plan dimensions are taken
from the architect's published 700 m² drawing and the 600 mm entrance.
"""

from math import cos, pi, sin, sqrt, tau

from civic import _section
from gardens import Assembly, loft, rails, slab
from industrial import copies, ground, lettering, shell
from mesh import Part, placement

FRONT = -9.42
BACK = 28.635
REFERENCE = (5.65, 0, (-.043, FRONT - .18, 2.425))
DIRECTION = (-.284, -1, .417)
DETAILS = (
    ("gable", "十七号厂房西山墙", (0, FRONT - .6, 3.51), (-.083, -1, .105), 10.42),
    ("horse", "悬臂梁头的砖雕", (.157, FRONT - 2.452, 3.777), (.183, -1, .153), 1.479),
)
BACKDROP = (.763, .716, .649, 1)
SUN = (.217, .914, -.61)
EXPOSURE = -.088


def horse_head(site, web):
    """Loft measured sections of the brick and cement sculpture along X."""
    cast = site.part("马首 · 水泥塑面", "cityBrick")
    cast.smooth_angle = 49
    dark = site.part("马首 · 眼鼻阴刻", "ink")
    dark.smooth_angle = 51
    edge = site.part("马首 · 砖胎", "oldOchre")
    count = 8 if web else 24
    angles = [i * tau / count for i in range(count)]

    def sections(part, profiles):
        rings = []
        for x, y, z, width, height in profiles:
            rings.append([(x, FRONT + y + width * cos(a), z + height * sin(a)) for a in angles])
        loft(part, rings)

    outline = [
        (-.206, -2.344, 3.708, .142, .17), (-.128, -2.353, 3.806, .186, .282),
        (-.049, -2.356, 3.831, .202, .298), (.052, -2.361, 3.891, .214, .294),
        (.137, -2.378, 3.917, .222, .269), (.184, -2.394, 3.924, .206, .254),
        (.233, -2.409, 3.929, .192, .235), (.282, -2.419, 3.908, .175, .204),
        (.32, -2.43, 3.878, .161, .176), (.38, -2.461, 3.836, .128, .158),
        (.462, -2.483, 3.783, .121, .13), (.53, -2.511, 3.74, .139, .107),
        (.584, -2.535, 3.711, .12, .081), (.614, -2.546, 3.703, .076, .055), (.627, -2.547, 3.709, .038, .028),
    ]
    sections(cast, outline)
    sections(cast, [
        (-.087, -2.364, 3.682, .093, .091), (-.023, -2.367, 3.679, .138, .132), (.039, -2.373, 3.695, .147, .155), (.185, -2.399, 3.742, .148, .159),
        (.317, -2.437, 3.687, .113, .105), (.472, -2.488, 3.619, .088, .073),
        (.523, -2.498, 3.579, .09, .067), (.561, -2.51, 3.573, .057, .043), (.582, -2.519, 3.584, .024, .023),
    ])
    sections(dark, [(.367, -2.463, 3.681, .097, .013), (.494, -2.501, 3.649, .109, .016),
                    (.571, -2.521, 3.624, .071, .015)])
    for side in (-1, 1):
        # Ears, brow ridges and eyes sit on either side of the long facial plane.
        loft(cast, [[(x + r * cos(t), FRONT + y + .636 * r * sin(t), z) for t in angles]
                    for x, y, z, r in ((.038, -2.396 + side * .115, 3.901, .052),
                                       (.047, -2.393 + side * .137, 4.04, .086),
                                       (.025, -2.383 + side * .159, 4.149, .064),
                                       (-.009, -2.383 + side * .176, 4.237, .036),
                                       (-.022, -2.381 + side * .184, 4.268, .014))])
        y = -2.394 + side * .158
        sections(cast, [(-.022, y - side * .038, 4.002, .018, .022), (.058, y, 4.031, .048, .049), (.146, y, 4.054, .066, .052),
                        (.212, y - .014, 4.019, .054, .046), (.298, y - .033 - side * .031, 3.958, .024, .029)])
        sections(dark, [(.096, y + side * .043, 4.013, .006, .011), (.129, y + side * .05, 4.011, .024, .029),
                        (.161, y + side * .041, 4.007, .039, .039),
                        (.195, y + side * .037, 4.005, .022, .022), (.219, y + side * .022, 3.995, .014, .011)])
        y = -2.502 + side * .118
        sections(dark, [(.436, y, 3.799, .007, .009), (.467, y, 3.784, .024, .026), (.503, y, 3.786, .023, .037),
                        (.565, y - .022, 3.729, .019, .022), (.584, y - .032 - side * .007, 3.712, .008, .009)])
        if web:
            continue
        # Inlaid cut bricks follow the actual cheek surface instead of
        # projecting through the cement surround as separate blocks.
        def cheek(x, z, offset):
            for a, b in zip(outline, outline[1:]):
                if a[0] <= x <= b[0]:
                    t = (x - a[0]) / (b[0] - a[0])
                    _, y, h, r, v = [u + (w - u) * t for u, w in zip(a, b)]
                    radius = r * sqrt(1 - ((z - h) / v) ** 2)
                    return x, FRONT + y + side * (radius + offset), z
            raise ValueError((x, z))

        for row in range(4):
            for j in range(4 if row < 3 else 3):
                x, z = -.127 + j * .087 + .04 * (row % 2), 3.732 + row * .056 + .01 * j
                rings = []
                for i in range(6):
                    u = x + .0153 * i
                    rings.append([cheek(u, z, .0025), cheek(u, z + .043, .0025),
                                  cheek(u, z + .043, -.012), cheek(u, z, -.012)][::side])
                loft(edge, rings)


def lettering_panel(site):
    # The existing art space uses a vertical Latin wordmark on a narrow sign.
    face = site.part("入口 · 灯箱", "enamelWhite")
    marks = site.part("入口 · 字标", "ink")
    number = site.part("入口 · 厂房编号", "jhRed")
    slab(face, 0, FRONT + .078, .597, .116, 4.137, 5.046)
    slab(number, -2.681, FRONT - .051, .402, .107, 4.413, 4.82)
    lettering(face, "17", -2.68, FRONT - .111, 4.619, .302, .237, .036)
    for text, x, z, width, height in (("Part", .102, 4.635, .721, .252),
                                       ("group", -.102, 4.421, .452, .102)):
        glyph = Part(text, "ink")
        lettering(glyph, text, 0, .012, 0, width, height, .043)
        marks.solid([(x + w, FRONT + depth, z - u) for u, depth, w in glyph.vertices], glyph.faces)


def gable(site, web):
    mason = site.part("西山墙 · 门楣与扶壁", "firedBrick")
    steel = site.part("西山墙 · 锈钢板", "weatheredAshlar")
    trim = site.part("西山墙 · 门边角铁", "shadow")
    cast = site.part("入口 · L 形悬臂梁", "bridgeSteel")
    pane = site.part("入口 · 竖缝玻璃", "tvGlass")
    y = FRONT
    _section(mason, 0, 0, 0, [(-3.975, 3.054), (-.30, 3.054), (-.30, 5.044),
                              (.30, 5.044), (.30, 3.054), (3.975, 3.054), (3.975, 5.413),
                              (0, 6.929), (-3.975, 5.413)], y - .026, y + .36)
    slab(pane, 0, y + .545, .704, .093, .201, 5.083)
    for s in (-1, 1):
        x = s * 1.81
        slab(mason, x, y + .083, .605, 1.102, .127, 5.029)
        slab(mason, s * 3.762, y + .189, .452, .401, .128, 3.233)
        for center, w in ((.922, 1.242), (2.827, 1.468)):
            xx = s * center
            slab(steel, xx, y + .093, w, .118, .162, 3.098)
            trim.beam((xx - s * .462 * w, y + .006, .224), (xx + s * .458 * w, y + .006, 3.04), .046)
            for dx in (-w / 2, w / 2):
                slab(trim, xx + dx, y, .041, .217, .152, 3.112)
        if not web:
            for a in (.74, 2.653):
                slab(trim, s * 1.468, y - .078, .222, .046, a, a + .048)
            for i in range(64):
                slab(steel, x, y - .472, .596, .012, .297 + i * .071, .303 + i * .071)
        # Paired light housings and cantilevered benches.
        slab(steel, x, y - .279, .648, .681, 1.485, 1.668)
        slab(trim, x, y - .375, .678, .636, 1.512, 1.615)
        slab(steel, x, y - 1.238, .605, 1.546, .451, .603)
        slab(trim, x, y - .962, .511, .978, .163, .486)
    slab(trim, 0, y - .017, 7.329, .136, 3.045, 3.116)
    slab(cast, 0, y + .547, .579, 7.094, 3.394, 3.547)
    slab(cast, -.222, y + .547, .134, 7.094, 3.546, 3.948)
    slab(cast, 0, y + .127, .602, .39, 3.097, 3.396)
    if not web:
        lettering_panel(site)
    else:
        slab(site.part("入口 · 灯箱", "enamelWhite"), 0, y + .078, .595, .112, 4.149, 5.041)
        slab(site.part("门牌", "jhRed"), -2.681, FRONT - .051, .402, .107, 4.413, 4.82)
    horse_head(site, web)


def pitched(site, label, center, half, y1, y2, eave, rise, web, *, material="qcSlate", spacing=1.3):
    roof = site.part(label + " · 瓦面", material)
    fascia = site.part(label + " · 脊檩", "shadow")
    y1, y2 = y1 - .29, y2 + .273
    profile = [(center - half - .256, eave), (center, eave + rise), (center + half + .256, eave)]
    shell(roof, [[(x, y, z) for x, z in profile] for y in (y1, y2)], .148)
    for x, z in profile:
        fascia.beam((x, y1 - .062, z), (x, y2 + .071, z), .141, .156)
    for y in (y1, y2):
        for (x, z), (xx, zz) in zip(profile, profile[1:]):
            fascia.beam((x, y, z - .134), (xx, y, zz - .134), .104, .152)
    kit = Part(label + " · 瓦垄", "cityRoof")
    for (x, z), (xx, zz) in zip(profile, profile[1:]):
        kit.beam((x, 0, z), (xx, 0, zz), .098 if web else .059, .078)
    n = round((y2 - y1) / (spacing if web else .294))
    kit.instance([placement((0, y1 + (y2 - y1) * i / n, 0)) for i in range(1, n)])
    if not web:
        for s in (-1, 1):
            for i in range(1, 6):
                x, z = center + s * i * half / 6, eave + rise * (1 - i / 6)
                fascia.beam((x, y1 - .127, z - .188), (x, y1 + .536, z - .188), .127)


def clerestory(label, poses, web, width, height):
    kit = Assembly(label)
    bar = kit.part("铁窗棂", "shadow")
    pane = kit.part("窗玻璃", "tvGlass")
    slab(pane, 0, -.032, width, .119, 0, height)
    for z in (-.056, height):
        slab(bar, 0, -.061, width + .152, .121, z, z + .072)
    for i in range(5):
        slab(bar, width * (i / 4 - .5), -.093, .047, .089, 0, height)
    if not web:
        for i in range(1, 4):
            slab(bar, 0, -.103, width, .085, i * height / 4, i * height / 4 + .046)
    copies(kit, poses)


def assembly_hall(site, web):
    wall = site.part("主跨 · 砖墙", "firedBrick")
    shed = site.part("东侧跨 · 砖墙", "oldOchre")
    floor = site.part("桁架展厅 · 地面", "granite")
    metal = site.part("桁架展厅 · 梁柱", "tvSteel")
    glass = site.part("东侧跨 · 长窗", "deepGlass")
    length = BACK - FRONT
    y = (FRONT + BACK) / 2
    for x in (-3.778, 3.778):
        slab(wall, x, y, .391, length - .081, .132, 5.443)
    _section(wall, 0, 0, 0, [(-3.975, .127), (3.975, .127), (3.975, 5.455),
                              (0, 6.972), (-3.975, 5.455)], BACK - .326, BACK)
    slab(floor, 0, y, 7.624, length, .116, .2)
    pitched(site, "主跨", 0, 3.975, FRONT, BACK, 5.438, 1.612, web)
    # Alongside the high gallery, the ancillary rooms form a shorter eaves line.
    start, end = 3.967, 14.293
    span = end - start
    slab(shed, (start + end) / 2, y, span, length, .123, 4.066)
    _section(shed, 0, 0, 0, [(start, 4.048), (end, 4.048), ((start + end) / 2, 5.166)], FRONT, BACK)
    pitched(site, "东侧跨", (start + end) / 2, span / 2, FRONT, BACK, 4.129, 1.253, web)
    poses = [placement((end, FRONT + 2.094 + 3.417 * i, 1.199), pi / 2) for i in range(11)]
    clerestory("东侧跨 / 铁格窗", poses, web, 2.241, 1.973)
    for i in range(10):
        yy = FRONT + 3.82 * (i + .5)
        slab(glass, -3.963, yy, .116, 2.867, 4.199, 5.081)
    if not web:
        span_frame = Part("主跨 / 旧钢屋架", "tvSteel")
        span_frame.beam((-3.761, 0, 4.871), (3.761, 0, 4.871), .089)
        for s in (-1, 1):
            span_frame.beam((3.791 * s, 0, 5.249), (0, 0, 6.803), .121)
            for i in range(5):
                x = i * .754
                span_frame.beam((x * s, 0, 4.873), ((x + .754) * s, 0, 6.803 - (i + 1) * .309), .045)
                span_frame.beam(((x + .754) * s, 0, 4.873), ((x + .754) * s, 0, 6.803 - (i + 1) * .309), .045)
            span_frame.beam((3.531 * s, 0, .155), (3.531 * s, 0, 5.343), .212)
        span_frame.instance([placement((0, FRONT + i * 3.71, 0)) for i in range(1, 11)])
        slab(metal, 0, FRONT + 6.123, 1.03, 5.181, .176, 1.168)
        for s in (-1, 1):
            metal.beam((0, FRONT + 3.868, 3.414), (0, FRONT + 4.638 + s * 1.621, 1.158), .047)


def forecourt(site, web):
    ground("厂区石台", 27.672, 62.698, x=1.914, material="granite")
    lane = site.part("前场 · 石巷", "cityBrick")
    step = site.part("前场 · 轴线", "shadow")
    seats = site.part("前场 · 镂空长凳", "bridgeSteel")
    slab(lane, 1.842, 0, 26.355, 60.037, .042, .162)
    slab(step, 0, FRONT - 10, .60, 20, .157, .224)
    # A hollow, round-ended concrete bench flanks the path.
    cy = FRONT - 16
    rings = []
    for x, z, r in ((.724, .415, .168), (.724, .415, .072)):
        count = 6 if web else 16
        rings.append([(.337 if r > .1 else .431, z - r)] + [
            (x + r * cos(pi * i / count - pi / 2), z + r * sin(pi * i / count - pi / 2))
            for i in range(count + 1)] + [(.337 if r > .1 else .431, z + r)])
    for a, b, c, d in zip(rings[0], rings[0][1:] + rings[0][:1], rings[1], rings[1][1:] + rings[1][:1]):
        _section(seats, 0, cy, 0, [a, b, d, c], -3.686, 3.746)
    for s in (-1, 1):
        slab(step, .614, cy + s * 2.29, .425, .172, .145, .272)
    if not web:
        for i in range(59):
            slab(step, 0, FRONT - i * .348, 6.608, .012, .161, .167)
        for i in range(15):
            slab(step, (i - 7) * .464, FRONT - 10.243, .013, 20.478, .161, .168)


def neighbours(site, web):
    """Only the adjoining wings visible in the alley, leaving the gable in view."""
    grey = site.part("北邻库房", "cityWall")
    white = site.part("南邻宿舍", "paleGranite")
    eaves = site.part("宿舍 · 屋檐", "cityRoof")
    rail = site.part("宿舍 · 外廊栏杆", "shadow")
    slab(grey, -7.623, -.843, 6.91, 55.667, .103, 3.266)
    _section(grey, 0, 0, 0, [(-11.078, 3.24), (-4.168, 3.24), (-7.623, 4.514)], -28.681, 26.991)
    pitched(site, "库房", -7.623, 3.455, -28.681, 26.991, 3.384, 1.334, web, spacing=1.747)
    poses = [placement((-4.161, -26.089 + i * 4.612, 1.171), pi / 2) for i in range(4)]
    poses += [placement((-6.473, -28.654, 1.136)), placement((-8.974, -28.654, 1.136))]
    poses += [placement((-11.078, -26.332 + 4.625 * i, 1.171), -pi / 2)
              for i in range(12) if i not in (2, 8)]
    poses += [placement((-6.473, 26.992, 1.136), pi), placement((-8.974, 26.992, 1.136), pi)]
    clerestory("北邻库房 / 铁格窗", poses, web, 1.856, 1.42)
    for i in (2, 8):
        y = -26.332 + 4.625 * i
        slab(rail, -11.083, y, .159, 3.148, .153, 2.847)
        slab(eaves, -11.349, y, .647, 3.513, 2.847, 2.967)
        slab(grey, -11.181, y, .105, .042, .153, 2.866)
        for s in (-1, 1):
            rail.beam((-11.181, y, .215), (-11.181, y + s * 1.48, 2.774), .079)
    for i in range(13):
        slab(grey, -11.116, -28.546 + i * 4.605, .216, .326, .128, 3.175)
    for xx in (-11.248, -4.046):
        rail.beam((xx, -28.771, 3.249), (xx, 27.119, 3.249), .14)
        for y in (-28.398, -9.763, 9.279, 26.754):
            rail.cylinder(xx, y, .152, 3.253, .083, 6 if web else 12)
    slab(white, 8.767, -17.871, 9.409, 16.897, .122, 6.065)
    slab(eaves, 8.757, -17.881, 9.734, 17.189, 6.034, 6.291)
    slab(eaves, 3.611, -17.818, 1.198, 17.092, 2.938, 3.127)
    rails(rail, [(3.036, -26.294, 3.051), (3.036, -9.443, 3.051)],
          .893, .737 if web else .272, .068, (.046, 1))
    poses = [placement((4.053, -24.622 + i * 3.798, z), -pi / 2)
             for i in range(4) for z in (.838, 3.659)]
    poses += [placement((5.77 + i * 3.047, -26.316, z))
              for i in range(3) for z in (.852, 3.681) if z > 3 or i != 1]
    slab(rail, 8.817, -26.359, 1.892, .219, .163, 2.571)
    for s in (-1, 1):
        slab(eaves, 8.817 + s * .451, -26.48, .764, .045, 1.089, 2.433)
        slab(white, 8.817 + s * 1.071, -26.437, .194, .383, .161, 2.647)
    slab(eaves, 8.817, -26.707, 2.702, 1.261, 2.516, 2.697)
    slab(grey, 8.817, -26.586, 2.499, .596, .152, .237)
    poses += [placement((13.478, -24.622 + i * 3.798, z), pi / 2)
              for i in range(4) for z in (.838, 3.659)]
    clerestory("南邻宿舍 / 钢格窗", poses, web, 1.829, 1.496)
    for i in range(5):
        slab(rail, 3.118, -25.598 + i * 3.924, .121, .132, .155, 3.148)
    slab(eaves, 8.712, -26.343, 9.474, .197, 2.964, 3.122)
    for xx in (4.127, 13.34):
        rail.cylinder(xx, -26.443, .162, 6.055, .076, 6 if web else 12)
    if not web:
        for x in (4.096, 13.419):
            slab(white, x, -17.861, .196, 16.826, 6.242, 6.613)
        for y in (-26.222, -9.518):
            slab(white, 8.763, y, 9.254, .163, 6.239, 6.603)


def build(web=False):
    site = Assembly("汉阳造 · 十七号厂房")
    forecourt(site, web)
    assembly_hall(site, web)
    neighbours(site, web)
    gable(site, web)
    return site.finish()
