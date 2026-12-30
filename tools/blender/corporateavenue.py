"""武汉企业天地 1 号 · PC&P, Wuhan Tiandi A1, river face toward -Y.

Use the Tripo core and high corner to register the north elevation. The
section and plans supersede the generated perimeter walls, extra finial
and the obsolete (construction-stage) height of OSM part 840364553.
All floor levels are from the architectural section. The two curved edges
were fit to the published north elevation at each floor. The mall is cut
off beyond the tower's own entrance and its adjoining glazed corner.
"""
from math import cos, sin, sqrt, tau

from mathutils import Vector

from civic import _section
from gardens import Assembly, loft, slab
from hankou_facades import seams, terrain

REFERENCE = (486.79, 180, (85.862, -32.697, 0))
DIRECTION = (-.604, -1, .31)
SUN = (.653, .942, -1)
EXPOSURE = .11
DETAILS = (
    ("prow", "塔冠 · 斜切女儿墙与两层高竖纹", (1.92, -1.428, 336.768),
     (-.601, -1, .366), 126.64),
    ("plaza", "江侧广场 · 入口石柱与商业转角", (-.297, -20.32, 20.01),
     (-.422, -1, .192), 89.975),
)
LEVELS = (
    0, 5.6, 12, 17.5, 23.8, 29.4, 33.9, 39.9, 44.3, 48.7, 53.1,
    57.5, 61.9, 66.3, 71, 76.6, 81, 85.4, 89.8, 94.2, 98.6, 103,
    107.7, 113.5, 117.9, 122.3, 126.7, 131.1, 135.5, 139.9, 144.6,
    150.2, 154.6, 159, 163.4, 167.8, 172.2, 176.6, 181.3, 187.8,
    193.5, 199.2, 203.6, 208, 212.4, 216.8, 221.5, 227.1, 231.5,
    235.9, 240.3, 244.7, 249.1, 253.5, 257.9, 262.6, 268.4, 272.8,
    277.2, 281.6, 286, 290.4, 294.8, 299.5, 305.1, 309.5, 313.9,
    318.3, 322.7, 327.1, 331.5, 335.9, 340.3, 344.8, 349.3, 354.5,
    358.9, 363.8, 368.2, 372.4, 376,
)
# Extra curtain-wall transoms break the taller service and screen zones.
PLANT = (33.9, 71, 107.7, 144.6, 181.3, 221.5, 262.6, 299.5, 349.3)
LEFT, RIGHT = -25.921, 27.069
RIVER, ROAD = -21.261, 19.931
STEP = 4.537
UPPER = (RIVER + STEP, ROAD)
LOWER = (RIVER, ROAD - STEP)
SLOPE_A = 356.89
SLOPE_B = 238.19
HIGH, LOW = 376, 248.913


def curved_left(z):
    return -41.911 + .000127859 * (z - 18.979) ** 2


def curved_right(z):
    return 41.499 - .000325328 * (z - 93.143) ** 2


def span(high, z):
    """Limits at an absolute elevation, including the opposing sloping caps."""
    if high:
        roll = max(0, (z - SLOPE_A) / (HIGH - SLOPE_A))
        return curved_left(z), RIGHT + roll * (curved_left(HIGH) - RIGHT)
    roll = max(0, (z - SLOPE_B) / (LOW - SLOPE_B))
    return LEFT + roll * (curved_right(LOW) - LEFT), curved_right(z)


def heights(high, x):
    """Intersect a straight glazing bar with a curved side and a roof cut."""
    if high:
        d = sqrt(max(0, x + 41.911) / .000127859)
        cut = SLOPE_A + (RIGHT - x) * (HIGH - SLOPE_A) / (RIGHT - curved_left(HIGH))
        return max(12, 18.979 - d), min(cut, 18.979 + d, HIGH)
    d = sqrt(max(0, 41.499 - x) / .000325328)
    cut = SLOPE_B + (x - LEFT) * (LOW - SLOPE_B) / (curved_right(LOW) - LEFT)
    return max(33.9, 93.143 - d), min(cut, 93.143 + d, LOW)


def beam(part, start, finish, normal, width, web):
    """Solid metal sections for the study and visible ribbons for the map."""
    a, b = Vector(start), Vector(finish)
    edge = (b - a).cross(Vector(normal)).normalized() * (.5 * width)
    if web:
        part.solid([a - edge, a + edge, b + edge, b - edge], [(0, 1, 2, 3)])
    else:
        part.beam(a, b, width)


def rounded(part, start, end, normal, diameter, web):
    """Round stainless steel floor rail, including the two roof diagonals."""
    if web:
        beam(part, start, end, normal, diameter, True)
        return
    a, b, n = map(Vector, (start, end, normal))
    e = (b - a).cross(n).normalized()
    count = 6
    rib = [(n * cos(tau * i / count) + e * sin(tau * i / count)) * (.5 * diameter)
           for i in range(count)]
    points = [p + offset for p in (a, b) for offset in rib]
    faces = [(i, (i + 1) % count, (i + 1) % count + count, i + count)
             for i in range(count)]
    part.solid(points, faces + [tuple(reversed(range(count))), tuple(range(count, 2 * count))])


def panel(part, x, y, z, w, d, h, front, web):
    if web:
        direction = 1 if front else -1
        part.solid([(x + u * w * direction / 2, y, z + v * h / 2)
                    for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)])
    else:
        part.box((x, y + (.5 if front else -.5) * d, z), (w, d, h))


def broad_glass(unit, high, front, levels, web):
    """Face mullions are plumb even though one end of every floor bends."""
    s = -1 if front else 1
    outer = (UPPER if high else LOWER)[0 if front else 1]
    side = (0, s, 0)
    transom = unit.part("不锈钢层间圆角", "bridgeSteel")
    fins = unit.part("幕墙竖梃", "steel")
    sill = unit.part("玻璃窗间墙", "deepGlass")
    trim = unit.part("玻璃横梃", "tvSteel")
    plant = unit.part("避难层 · 百叶", "steel")
    vent = unit.part("避难层 · 阴影", "deepGlass")
    # Straight aluminium bars terminate individually on the sloped silhouette.
    for i in range(-28, 29, 2 if web else 1):
        x = i * 1.49 + .118
        if high and x >= RIGHT or not high and x <= LEFT:
            continue
        lo, hi = heights(high, x)
        if hi > lo + .36:
            beam(fins, (x, outer + .071 * s, lo), (x, outer + .071 * s, hi),
                 side, .092 if web else .069, web)
    for z, top in zip(levels, levels[1:]):
        left, right = span(high, z)
        centre, width = (left + right) / 2, right - left
        if width < .69:
            continue
        if z in PLANT:
            x0 = max(left + 3.647, -21.627 if high else -18.417)
            x1 = min(right - 3.647, 21.704 if high else 26.003)
            h = (top - z) * .713
            mid = z + .47 * (top - z)
            panel(vent, (x0 + x1) / 2, outer + .103 * s, mid,
                  x1 - x0, .173, h, front, web)
            rows = 3 if web else 9
            for j in range(rows):
                panel(plant, (x0 + x1) / 2, outer + .213 * s,
                      mid + h * ((j + .5) / rows - .5), x1 - x0,
                      .19, .216 if web else .172, front, web)
        recessed = z >= (SLOPE_A if high else SLOPE_B)
        if not recessed:
            panel(sill, centre, outer + .049 * s, z + .511,
                  width, .092, .89, front, web)
        if not web:
            x0, x1 = span(high, z + (top - z) * .628)
            panel(trim, (x0 + x1) / 2, outer + .095 * s, z + (top - z) * .628,
                  x1 - x0, .126, .057, front, False)
        if recessed:
            left, right = span(high, z + .282)
        # Seat the round steel band on the outer face of the vertical fins.
        y = outer + (.237 if web else .202) * s
        rounded(transom, (left, y, z + .111), (right, y, z + .111),
                side, .32 if web else .236, web)
    x0, z0 = (curved_left(HIGH), HIGH) if high else (LEFT, SLOPE_B)
    x1, z1 = (RIGHT, SLOPE_A) if high else (curved_right(LOW), LOW)
    rounded(transom, (x0, outer + .169 * s, z0 - .228),
            (x1, outer + .169 * s, z1 - .228), side, .321, web)


def cladding(unit, high, front, web):
    """Two-storey vertical plates on the upper sail, offset horizontal
    strips on the river face of the lower sail."""
    plates = unit.part("仿石铝板", "tvWhite")
    joint = unit.part("仿石铝板 · 分缝", "bridgeSteel")
    s = -1 if front else 1
    y = (UPPER if high else LOWER)[0 if front else 1]
    if high:
        for row, i in enumerate(range(2, 75, 2)):
            lo = LEVELS[i] + .175
            hi = LEVELS[i + 2] - .141
            for j in range(-5, 4):
                x = j * 9.001 + (4.502 if row % 2 else 0)
                width = 1.465
                if LEFT < x < RIGHT and front and hi < SLOPE_B - 1:
                    continue
                if x < -41.124 or x > RIGHT - .741:
                    continue
                bottom0, top0 = heights(True, x - width / 2)
                bottom1, top1 = heights(True, x + width / 2)
                z0, z1 = max(bottom0 + .117, bottom1 + .117, lo), min(hi, top0 - .292, top1 - .292)
                if z1 - z0 > 1.219:
                    panel(plates, x, y + s * .242, (z1 + z0) / 2, width,
                          .27, z1 - z0, front, web)
    else:
        for row, i in enumerate(range(6, 52, 2)):
            z = LEVELS[i] + 1.207
            a, b = span(False, z + .797)
            for j in range(-2, 3):
                x = j * 18.007 + (9.004 if row % 2 else 0)
                x0 = max(x - 5.165, a + .191)
                x1 = min(x + 5.165, b - .191)
                if x1 - x0 > 1.321:
                    panel(plates, (x0 + x1) / 2, y + s * .256, z,
                          x1 - x0, .287, 1.366, front, web)
                    if not web:
                        panel(joint, (x0 + x1) / 2, y + s * .281, z,
                              x1 - x0, .062, .043, front, False)
                        n = max(1, round((x1 - x0) / 1.502))
                        for k in range(1, n):
                            x_split = x0 + k * (x1 - x0) / n
                            panel(joint, x_split, y + s * .279, z,
                                  .032, .048, 1.366, front, False)


def end_wall(unit, high, levels, web):
    """These faces follow a shallow arc in elevation. Ends stay vertical
    in plan at each floor, including the short recess behind each sail."""
    y0, y1 = UPPER if high else LOWER
    member = unit.part("端面横向不锈钢带", "bridgeSteel")
    mullion = unit.part("端面幕墙竖梃", "steel")
    spandrel = unit.part("端面窗槛", "deepGlass")
    screen = unit.part("端面设备百叶", "tvSteel")
    for s in (-1, 1):
        normal = (s, 0, 0)
        for z0, z1 in zip(levels, levels[1:]):
            # The roof is a single planar cut rather than a final vertical wall.
            if (s == 1 and high and z0 >= SLOPE_A) or (s == -1 and not high and z0 >= SLOPE_B):
                continue
            k = 0 if s < 0 else 1
            x0, x1 = span(high, z0)[k], span(high, z1)[k]
            yb = y1 - STEP if s == 1 and high and z0 < LOW else y0
            ye = y0 + STEP if s == -1 and not high else y1
            x = x0 + (.218 if web else .183) * s
            rounded(member, (x, yb, z0 + .111), (x, ye, z0 + .111),
                    normal, .32 if web else .236, web)
            if z0 in PLANT:
                n = 3 if web else 9
                for i in range(n):
                    t = .105 + .766 * (i + .5) / n
                    x = (1 - t) * x0 + t * x1 + .19 * s
                    z = z0 + (z1 - z0) * t
                    beam(screen, (x, yb + .5, z), (x, ye - .5, z),
                         normal, .299 if web else .177, web)
            width = ye - yb
            n = max(1, round(width / (4.55 if web else 1.49)))
            for i in range(n + 1):
                y = yb + width * i / n
                beam(mullion, (x0 + .073 * s, y, z0), (x1 + .073 * s, y, z1),
                     normal, .092 if web else .063, web)
            t = .429 / (z1 - z0)
            x = x0 + t * (x1 - x0) + .042 * s
            if web:
                beam(spandrel, (x, yb, z0 + .544), (x, ye, z0 + .544), normal, .842, True)
            else:
                slab(spandrel, x, (yb + ye) / 2, .121, ye - yb, z0 + .111, z0 + .969)


def tower(high, web):
    """The two blades overlap by one floor plate, 4.54 m out of register."""
    block = Assembly("主塔 · 西南高区" if high else "主塔 · 东北低区")
    glass = block.part("玻璃幕墙", "tvGlass" if high else "wtGlass")
    y0, y1 = UPPER if high else LOWER
    lower, upper = (12, HIGH) if high else (33.9, LOW)
    slope = SLOPE_A if high else SLOPE_B
    levels = sorted({z for z in LEVELS if lower <= z <= upper} | {slope, upper})
    boundaries = [(span(high, z), z) for z in levels]
    path = [(ab[1], z) for ab, z in boundaries if not high or z <= slope]
    path += [(ab[0], z) for ab, z in reversed(boundaries) if high or z <= slope]
    _section(glass, 0, 0, 0, path, y0, y1)
    for front in (True, False):
        broad_glass(block, high, front, levels, web)
        cladding(block, high, front, web)
    end_wall(block, high, levels, web)
    roof = block.part("斜面金属压边", "tvSteel")
    start, end = ((curved_left(HIGH), HIGH), (RIGHT, SLOPE_A)) if high else (
        (LEFT, SLOPE_B), (curved_right(LOW), LOW))
    x0, h0 = start
    x1, h1 = end
    for t in (0, 1):
        x = x0 + (x1 - x0) * t
        z = h0 + (h1 - h0) * t
        slab(roof, x, (y0 + y1) / 2, .244, y1 - y0 + .246, z - .49, z)
    if not web:
        for i in range(1, 12):
            t = i / 12
            x = x0 + (x1 - x0) * t
            z = h0 + (h1 - h0) * t
            slab(roof, x, (y0 + y1) / 2, .079, y1 - y0, z - .071, z + .057)
    block.finish()


def lobby(web):
    """Open southwest undercroft and the five tall river-side entrance piers."""
    podium = Assembly("企业天地 1 号 · 首层")
    curb = podium.part("台阶", "paleGranite")
    edge = podium.part("石材地面", "granite")
    trim = podium.part("不锈钢包边", "bridgeSteel")
    piers = podium.part("入口石柱", "tvWhite")
    sill = podium.part("窗扇", "tvSteel")
    glazing = podium.part("挑空玻璃", "deepGlass")
    white = podium.part("幕墙分格", "bridgeSteel")
    dark = podium.part("入口门斗", "tvScreen")
    outline = [(-46.78, -23.87), (-36.722, -33.522), (3.87, -33.522),
               (3.87, -54.84), (50.76, -54.84), (50.76, 37.061),
               (3.38, 37.061), (3.38, 25.872), (-46.78, 25.872)]
    terrain("企业天地 · 地形衔接", outline)
    edge.prism(outline, .023, .169)
    slab(curb, -.879, 1.431, 86.155, 43.439, .169, .489)
    for i in range(3):
        slab(curb, -6.68, -21.088 - .369 * i, 41.345, .414, .143, .485 - .112 * i)
    if not web:
        for i in range(14):
            slab(sill, -34.17 + i * 2.874, -27.764, .028, 11.373, .154, .175)
        for i in range(5):
            slab(sill, -14.481, -22.416 - i * 2.436, 36.69, .021, .154, .176)
    # Southwest corner. Four free-standing columns support the cantilever.
    for i in range(4):
        slab(piers, -38.241, -12.478 + 9.036 * i, 2.371, 2.29, .487, 11.136)
    slab(white, -7.905, 1.591, 68.49, 36.942, 10.835, 12)
    slab(piers, -7.905, 1.591, 69.878, 38.614, 10.556, 11.109)
    slab(dark, 1.978, 1.39, 47.319, 32.424, .481, 10.839)
    for s in (-1, 1):
        y = -15.671 if s < 0 else 18.244
        slab(glazing, -3.61, y, 38.479, 1.574, .483, 10.841)
        seams(sill, [(-22.84, y + s * .816, .48), (15.622, y + s * .816, .48),
                     (15.622, y + s * .816, 10.842), (-22.84, y + s * .816, 10.842)],
              25, 4, web, .092 if web else .062, -s * .067)
        for j in range(6):
            slab(piers, -24.62 + j * 9.038, y + s * 1.209, 1.822, 2.25, .488, 10.839)
    # Three storeys of the high lobby continue below the inset lower sail.
    slab(glazing, -4.522, -18.876, 42.614, 4.599, .368, 33.917)
    seams(white, [(-25.829, -21.209, .467), (16.785, -21.209, .467),
                  (16.785, -21.209, 33.896), (-25.829, -21.209, 33.896)],
          26, 16, web, .106 if web else .065, .086)
    for i in range(5):
        x = -24.538 + i * 9.037
        slab(piers, x, -21.341, 1.969, 1.111, .471, 33.938)
        if not web:
            for j in range(1, 14):
                slab(trim, x, -21.901, 1.968, .055, j * 2.44, j * 2.44 + .026)
    slab(piers, -4.608, -21.07, 42.824, 1.802, 33.269, 33.986)
    for i in range(4):
        x = -20.019 + i * 9.037
        slab(dark, x, -21.462, 7.058, .443, .485, 4.508)
        for j in range(5):
            slab(trim, x + (j - 2) * 1.276, -21.733, .17, .279, .485, 4.489)
        slab(trim, x, -21.81, 7.049, .143, 3.171, 3.33)
    slab(sill, -6.519, -23.067, 38.394, 4.856, 4.645, 4.968)
    slab(white, -6.519, -25.48, 38.505, .226, 4.767, 5.11)
    slab(white, -8.411, 20.702, 29.508, 3.658, 4.538, 4.786)
    for i in range(9):
        x = -24.535 + i * 4.501
        white.beam((x, -21.488, 6.492), (x, -25.392, 4.948), .086 if web else .057)
    slab(glazing, 33.073, -3.124, 14.747, 31.401, .357, 33.899)
    slab(glazing, 20.908, -12.437, 11.373, 13.938, .354, 33.899)
    slab(glazing, 2.345, 19.014, 44.132, 1.918, .415, 10.561)
    seams(trim, [(40.482, -18.824, .34), (40.482, 12.577, .34),
                 (40.482, 12.577, 33.913), (40.482, -18.824, 33.913)], 17, 9,
          web, .13, .071)
    podium.finish()


def mall(web):
    """Retain just the adjoining commercial entrance on the southeast corner."""
    corner = Assembly("壹方南馆 · 与塔楼相接的转角")
    glass = corner.part("玻璃店面", "tvGlass")
    wall = corner.part("银白玻璃", "tvSteel")
    joins = corner.part("幕墙格网", "bridgeSteel")
    dark = corner.part("店面阴影", "deepGlass")
    steel = corner.part("斜撑", "tvWhite")
    metal = corner.part("金属压顶", "steel")
    # Truncate at the first return of the commercial street and the rear deck.
    slab(glass, 27.192, 25.066, 45.592, 23.09, .169, 27.963)
    slab(metal, 27.192, 25.066, 46.213, 23.647, 27.963, 28.578)
    slab(glass, 40.34, -.685, 18.783, 28.8, .169, 29.438)
    slab(wall, 29.323, -24.614, 40.618, 18.649, .169, 23.662)
    slab(dark, 24.519, -34.481, 31.162, 1.172, .164, 14.382)
    slab(glass, 40.662, -42.275, 17.94, 16.695, .168, 19.594)
    slab(wall, 40.492, -42.352, 18.576, 17.417, 6.47, 25.351)
    slab(joins, 40.492, -42.475, 19.478, 18.228, 25.351, 25.876)
    slab(dark, 31.781, -25.487, 36.707, 18.487, 23.662, 31.479)
    slab(metal, 31.781, -25.487, 37.71, 19.544, 31.479, 32.093)
    # Recessed glazing and metal diaphragms in the north service deck.
    for h in (5.604, 11.32, 16.93, 22.527):
        slab(dark, 26.946, 36.697, 45.411, .274, h - .492, h + .58)
    for a, b, z0, z1, n, rows in (
        ((49.99, 36.629), (4.386, 36.629), .169, 27.948, 25, 10),
        ((4.385, 36.626), (4.385, 20.002), .169, 27.948, 11, 10),
        ((31.175, -33.788), (31.175, -51.056), 6.512, 25.336, 11, 10),
        ((31.21, -51.094), (49.783, -51.094), 6.512, 25.336, 12, 10),
        ((31.647, -50.658), (49.739, -50.658), .168, 6.437, 12, 2),
        ((9.014, -33.948), (9.014, -21.505), .165, 23.536, 9, 11),
        ((8.943, -35.097), (31.677, -35.097), .169, 14.346, 13, 7),
    ):
        seams(joins, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)],
              n, rows, web, width=.109 if web else .072, offset=.077)
    if not web:
        # Side returns tie the proud screen frame back to the podium wall.
        for x in (31.236, 49.754):
            slab(joins, x, -51.108, .091, .162, 6.492, 25.349)
    # V columns clasping the cantilevered luminous display. Its neutral
    # glazed screen avoids freezing a particular advertisement in the study.
    for sign in (-1, 1):
        n = 8 if web else 18
        loft(steel, [[(9.488 + sign * u + r * cos(tau * j / n),
                       -43.939 + sign * u * .217 + r * sin(tau * j / n), z)
                      for j in range(n)]
                     for u, r, z in ((.29, .673, .171), (3.678, .774, 13.197))])
    footing = [(5.916, -49.299), (31.332, -49.299),
               (31.332, -30.174), (5.916, -30.174)]
    upper = [(4.412, -51.136), (32.547, -51.136),
             (32.547, -29.084), (4.412, -29.084)]
    loft(joins, [[(*p, z) for p in pts] for z, pts in ((12.923, footing), (23.021, upper))])
    for a, b, g, h in ((footing[0], footing[1], upper[0], upper[1]),
                       (footing[3], footing[0], upper[3], upper[0])):
        nx, ny = (0, -1) if a[1] == b[1] else (-1, 0)
        points = []
        for u, t in ((.058, .112), (.942, .112), (.942, .891), (.058, .891)):
            x, y = tuple((1 - t) * (p + u * (q - p)) + t * (r + u * (s - r))
                         for p, q, r, s in zip(a, b, g, h))
            points.append((x + nx * .093, y + ny * .093, 12.923 + t * 10.098))
        glass.solid(points, [(0, 1, 2, 3)])
        for p, q in zip(points, points[1:] + points[:1]):
            steel.beam(p, q, .148)
        if not web:
            seams(metal, points, 21, 8, False, .037, .037)
    slab(dark, 18.327, -39.65, 21.291, 17.133, 23.021, 29.324)
    slab(joins, 18.327, -39.65, 21.991, 17.883, 29.324, 29.718)
    for i in range(7):
        slab(metal, 9.147 + i * 3.13, -48.292, .102, .173, 23.021, 29.319)
    # The display cap ends at its cladding, leaving no ledge in mid-air.
    slab(metal, 18.562, -39.832, 28.491, 22.33, 22.877, 23.211)
    for i in range(5):
        slab(joins, 9.218 + i * 4.41, -34.786, .169, .236, 23.14, 31.48)
    if not web:
        for i in range(9):
            slab(joins, 8.967, -33.297 + i * 1.394, .176, .119, 6.228, 23.071)
        for i in range(4):
            slab(joins, 9.071 + i * 5.111, -35.173, .221, .317, .169, 14.375)
        for x in (19.674, 42.22):
            slab(joins, x, 25.029, 10.926, 7.419, 28.576, 29.01)
            for j in range(8):
                slab(metal, x + (j - 3.5) * 1.31, 25.029, .773, 6.623, 29.007, 29.191)
    corner.finish()


def build(web=False):
    lobby(web)
    mall(web)
    tower(True, web)
    tower(False, web)
