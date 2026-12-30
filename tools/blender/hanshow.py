"""汉秀剧场 · 水果湖畔。西侧主入口朝 -Y，正东方向临湖。

Register the theatre inside Tripo's larger hotel and lakeside block. The
STUFISH elevations and section fix the drum, foyer and crown. The lantern
is suspended from eight tilted steel ellipses.
"""

from math import acos, cos, pi, sin, sqrt, tau

from gardens import Assembly, loft
from industrial import copies, ribbon, shell
from mesh import Part, placement

REFERENCE = (266, -90, (-1.84, 55.3, -2.1))
DIRECTION = (.198, -1, .175)
DETAILS = (
    ("entry", "西门 · 迎宾雨棚与列柱", (0, -49.83, 11.25), (.113, -1, .168), 49.82),
    ("discs", "灯笼 · 椭圆钢环与碟片", (17.32, -49.24, 41.47), (.764, -1, .312), 18.46),
)
BACKDROP = (.742, .728, .685, 1)
SUN = (-.705, .96, -1)
EXPOSURE = -.162

# The 121 x 110 m ellipses project to circles in plan. Divide each 45°
# sector at the successive crossings of the rising and falling branches.
R = 55
RISE = sqrt(60.5**2 - R**2)
MID = 42.24
HALF = pi / 8
SAG = 2.27


def polar(a, r, height):
    return r * sin(a), -r * cos(a), height


def soffit(a):
    return MID - RISE * cos(a - HALF) - .36


def hoop(kit, web):
    steel = kit.part("斜交椭圆钢环", "enamelWhite" if web else "tvWhite")
    if web:
        ribbon(steel, [polar(a + HALF, R, MID + RISE * cos(a))
                       for a in (i * tau / 64 for i in range(65))], .5, .62)
        return
    # The elliptical section lies in a single tilted plane. Rotate a round
    # 400 mm pipe around the radial vector and the in-plane tangent.
    sections = []
    for i in range(241):
        t = i * tau / 240
        a, z = t + HALF, MID + RISE * cos(t)
        tilt = -RISE * sin(t)
        length = sqrt(tilt * tilt + R * R)
        section = []
        for k in range(8):
            b = k * tau / 8
            x, y, h = polar(a, R + .2 * cos(b), z - .2 * sin(b) * R / length)
            offset = .2 * sin(b) * tilt / length
            section.append((x + offset * cos(a), y + offset * sin(a), h))
        sections.append(section)
    loft(steel, sections, cap=False)


def saddle(d, u, v, *, wire=False):
    """One of seven curved diamonds between crossings, in cable coordinates."""
    angle = (1 + d + u + v) * HALF
    z = MID + RISE * cos((d + v - u) * HALF)
    radius = R - .66 - SAG * sin(pi * u) * sin(pi * v)
    if wire:
        # The saddle turns sharply near the crown. Set the diagonals
        # further back there so they clear the edge of each reflector.
        radius -= .11 + .58 * ((z - MID) / RISE) ** 8
    return polar(angle, radius, z)


def cable_net(kit, web):
    if web:
        mesh = kit.part("索网 · 鞍形投影", "jhRed")
        n = 4
        faces = [(k, k + n + 1, k + n + 2, k + 1)
                 for j in range(n) for k in range(j * (n + 1), j * (n + 1) + n)]
        for d in range(1, 8):
            mesh.solid([saddle(d, i / n, j / n) for j in range(n + 1) for i in range(n + 1)], faces)
    else:
        mesh = kit.part("双向承重索", "tvSteel")
        for d in range(1, 8):
            for j in range(1, 9):
                ribbon(mesh, [saddle(d, i / 9, j / 9, wire=True) for i in range(10)], .039)
                ribbon(mesh, [saddle(d, j / 9, i / 9, wire=True) for i in range(10)], .039)


def discs(kit, web):
    """18,400 shallow bowls in the study. Merge clusters on the city map."""
    lamps = kit.part("红色面碟", "lantern" if web else "jhRed")
    if not web:
        lamps.smooth_angle = 38
        bulbs = kit.part("中心灯头", "enamelWhite")
        bulbs.smooth_angle = 52
        drops = kit.part("面碟 · 垂索", "tvSteel")
    columns, rows = (14, 14) if web else (50, 46)
    for i in range(columns):
        a = (i + .5) / columns * 2 * HALF
        height = RISE * cos(a - HALF) - (.86 if web else .32)
        if not web:
            rail = []
        for j in range(rows):
            z = MID + (2 * (j + (.75 if i % 2 else .25)) / rows - 1) * height
            # Invert the saddle parameterisation at each lamp centre so the
            # rows wrap around the steel without straightening the recesses.
            h, t = a / HALF - 1, acos((z - MID) / RISE) / HALF
            u, v = ((h - t) / 2) % 1, ((h + t) / 2) % 1
            sag = SAG * (.844 if web else 1)
            r = R - .29 - sag * sin(pi * u) * sin(pi * v)

            def circle(radius, count, offset=0):
                x, y, _ = polar(a, r + offset, z)
                return [(x + radius * cos(b) * cos(a), y + radius * cos(b) * sin(a),
                         z + radius * sin(b)) for b in (k * tau / count for k in range(count))]

            if web:
                lamps.solid(circle(1.06, 6), [tuple(range(6))])
            else:
                lamps.solid([*circle(.44, 10), polar(a, r - .092, z)],
                            [(k, (k + 1) % 10, 10) for k in range(10)])
                # Each cap has a physical socket crossing the reflector and
                # fastening to a vertical strand behind the staggered bowls.
                rail.append(polar(a, r - .48, z))
                loft(bulbs, [circle(.039, 8, -.499), circle(.10, 8, -.047),
                             circle(.091, 8, .035)])
        if not web:
            # Leave the last disc before turning toward the steel hoop.
            for sign, index in ((-1, 0), (1, -1)):
                x, y, z = rail[index]
                end = (x, y, z + sign * .48)
                drops.beam(end, polar(a, R, MID + sign * (height + .32)), .039)
                rail.insert(0 if sign < 0 else len(rail), end)
            loft(drops, [[(x + dx, y + dy, z) for dx, dy in
                          ((-.012, -.012), (.012, -.012), (.012, .012), (-.012, .012))]
                         for x, y, z in rail])


def lantern(web):
    kit = Assembly("汉秀 · 灯笼")
    hoop(kit, web)
    cable_net(kit, web)
    discs(kit, web)
    cornice = kit.part("弧形檐口", "enamelWhite")
    samples = 8 if web else 36
    ribbon(cornice, [polar(a, 53.42, soffit(a) - .33)
                     for a in (i * 2 * HALF / samples for i in range(samples + 1))], 3.05, .74)
    fins = kit.part("首层白色竖翼", "tvWhite")
    for i in range(15):
        a = i * 2 * HALF / 15
        top = soffit(a) - .39
        fins.box(polar(a, 53.41, top / 2), (.376, 2.93, top), a)
        if not web:
            fins.beam(polar(a, 51.98, top - .144), polar(a, 44.36, top - .144), .283, .364)
            for j in range(2):
                b = a + j * HALF / 15
                fins.box(polar(b, 45.26, 8.93), (.076, .16, 17.86), b)
    # Radial ties leave the crown and the open top of the lantern visible.
    ties = kit.part("屋面放射拉索", "bridgeSteel")
    count = 4 if web else 20
    for i in range(count):
        a = i * 2 * HALF / count
        ties.beam(polar(a, 28.92, 70.92), polar(a, 54.9, MID + RISE * cos(a - HALF)),
                  .12 if web else .074)
    # Build a quadrant before instancing. Rotating a full hoop's bounding
    # box by 45° would reserve a site 35 m wider than the actual frontage.
    c = sqrt(.5)
    for part in kit.parts.values():
        part.solid([((x - y) * c, (x + y) * c, z) for x, y, z in part.vertices], list(part.faces))
    copies(kit, [placement((0, 0, 0), k * pi / 2) for k in range(4)])


def drum(kit, web):
    n = 64 if web else 240
    floor = Part("汉秀 · 湖岸台地", "paleGranite")
    floor.cylinder(0, 0, -10, .12, 60.7, n)
    floor.finish()["terrain_skirt"] = True
    marble = kit.part("门廊地坪", "jhTrim")
    marble.cylinder(0, 0, .06, .176, 56.36, n)
    glass = kit.part("落地玻璃", "tvGlass")
    glass.cylinder(0, 0, .123, 19.87, 45.24, n)
    facade = kit.part("两侧幕墙", "stone")
    for side in (-1, 1):
        outline = [polar(side * a, r, 0)[:2] for r, seq in ((51.7, range(n // 4 + 1)),
                                                             (44.6, reversed(range(n // 4 + 1))))
                   for a in (pi / 4 + i * tau / n for i in seq)]
        facade.prism(outline, .14, 19.54)
    rail = kit.part("回廊边梁", "bronze")
    for h in (4.27, 9.43):
        rail.cylinder(0, 0, h, h + .263, 45.41, n)
    wall = kit.part("剧场深色内筒", "tvScreen")
    wall.lathe([(47.18, 16.72), (47.18, 58.68), (50.76, 58.68),
                (50.76, 59.16), (29.19, 60.29), (29.19, 74.96),
                (28.59, 74.96), (28.59, 72.27), (22.12, 72.27),
                (22.12, 69.43)], sides=n)
    roof = kit.part("屋顶圆环", "tvSteel")
    roof.cylinder(0, 0, 69.39, 69.53, 22.05, n)
    if not web:
        for r, h in ((28.95, 74.98), (22.16, 72.26), (50.74, 59.18)):
            roof.lathe([(r + .183, h - .235), (r + .183, h + .077),
                        (r - .222, h + .077), (r - .222, h - .235)], sides=n,
                       cap_bottom=False, cap_top=False)
        for i in range(120):
            a = i * tau / 120
            roof.beam(polar(a, 29.12, 60.39), polar(a, 50.62, 59.24), .129, .177)


def entry(kit, web):
    # The entrance has a shallow, double-curved white canopy. Its front edge
    # follows the porch, while the rear returns into the entrance glazing.
    edge = kit.part("弯月雨棚", "enamelWhite")
    ribs = kit.part("雨棚钢梁", "tvSteel")
    n = 12 if web else 36

    def canopy(u, v):
        return u * (12.61 - v * 2.34), -61.42 + 16.73 * v + 1.23 * u**2, 5.75 + 1.77 * u**2 + .21 * v

    shell(edge, [[canopy(2 * i / n - 1, v) for i in range(n + 1)] for v in (0, 1)], .566)
    for i in range(9):
        u = i / 4 - 1
        ribs.beam(canopy(u, .014), canopy(u, .98), .145, .353)
    jamb = kit.part("青铜门框", "bronze")
    if not web:
        doors = kit.part("入口 · 双扇玻璃门", "tvGlass")
    ribbon(jamb, [polar(.044 * i, 45.58, 4.384) for i in range(-5, 6)], .331, .327)
    for i in range(-5, 6):
        a = i * .044
        jamb.box(polar(a, 45.57, 2.27), (.148, .372, 4.41), a)
        if not web and i < 5:
            b = a + .022
            for h in (1.24, 3.64):
                jamb.box(polar(b, 45.51, h), (1.99, .212, .087), b)
            jamb.box(polar(b, 45.49, 2.24), (.068, .272, 4.4), b)
            for k in (-1, 1):
                doors.box(polar(b + k * .0108, 45.438, 2.23), (.933, .043, 4.272), b)
                angle = b + k * .0031
                jamb.box(polar(angle, 45.623, 1.52), (.046, .07, .84), b)
                for z in (1.167, 1.873):
                    jamb.box(polar(angle, 45.531, z), (.043, .19, .043), b)
    if not web:
        pots = kit.part("迎宾花钵", "granite")
        trees = kit.part("门前灌木", "pineNeedles")
        for i in (-6, -5, -4, -2, 2, 4, 5, 6):
            x, y, _ = polar(i * tau / 120, 55.68, 0)
            pots.lathe([(.46, .16), (.69, .64), (.69, .76)], (x, y, 0), 10)
            trees.lathe([(.29, .72), (.57, .91), (.395, 1.61), (.141, 2.08)], (x, y, 0), 9)


def build(web=False):
    kit = Assembly("汉秀 · 主体")
    drum(kit, web)
    entry(kit, web)
    kit.finish()
    lantern(web)
