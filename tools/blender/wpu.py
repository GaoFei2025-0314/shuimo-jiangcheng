"""武汉轻工大学金银湖校区图书馆 · 临湖面朝南

The school photographs and OSM 1245493313–15, 1561673287–88 jointly
constrain the drum, the water pavilion and the low north wing. The scan
puts the drum on the end wall. Align its high stack and glazed entrance
first, then restore the south arc independently. Heights and secondary
elevations are photographic estimates. Units are metres.
"""
from math import cos, hypot, pi, radians, sin

from gardens import Assembly, annulus, flight, loft, rails, slab
from hankou_facades import Front, Repeat, casement, seams, terrain
from mesh import placement
from tower import raised_inscription

REFERENCE = (119.82, -16.581, (2.124, 32.781, -2.748))
DIRECTION = (-.423, -1, .269)
SUN = (.539, .949, -1)
DETAILS = (
    ("round", "临湖书库 · 弧面竖向遮阳板", (-9.656, -17.274, 24.347), (-.336, -1, .216), 62.104),
    ("pier", "东翼 · 水上玻璃连廊", (36.847, -19.54, 12.359), (.961, -.589, .198), 43.841),
    ("entry", "北入口 · 曲折架空廊与通高门厅", (-3.663, 27.576, 16.34), (-.317, 1, .229), 65.892),
)
AXIS = (-3.829, .724)
RADIUS = 24.237
FLOOR = 4.623
HEIGHT = 45.495
SOUTH = -1.204
NORTH = 20.818
ROOF = 33.251
FRONT = -9.601


def arc(a, radius=RADIUS):
    return AXIS[0] + radius * sin(a), AXIS[1] - radius * cos(a)


def half_round(radius, n):
    return [arc(radians(-85 + j * 170 / n), radius) for j in range(n+1)]


def block(part, a, b, c, d, z0, z1):
    slab(part, (a+b)/2, (c+d)/2, b-a, d-c, z0, z1)


def ground(site, web):
    ring = [(-44.109, 23.275), (-44.109, 17.961), (-42.551, 17.961), (-42.551, 12.944),
            (-36.403, 12.944), (-36.403, .16), (-40.819, .16), (-40.819, -3.833),
            (-30.948, -3.833), (-29.318, -1.562)]
    ring.extend(arc(radians(-84.19 + j * 149.027 / 36), RADIUS + .238) for j in range(37))
    ring.extend([(43.877, -9.914), (43.877, 21.242), (40.098, 50.355), (32.526, 50.355),
                 (32.364, 81.208), (11.86, 81.208), (11.86, 55.934), (2.219, 52.06),
                 (-.33, 49.04), (-.39, 38.482), (-3.679, 35.181), (-16.792, 34.132),
                 (-21.827, 30.643), (-25.284, 23.275)])
    terrain("金银湖图书馆 · 沿岸地基", ring)
    terrain("临水楼梯间 · 独立墩基", [(30.529, -34.977), (39.972, -34.977),
                                      (39.972, -25.352), (30.529, -25.352)])
    stone = site.part("北门 · 铺地", "paleGranite")
    dark = site.part("北门 · 嵌缝", "granite")
    landing = [(-41.979, 20.681), (14.713, 20.681), (14.713, 78.914),
               (-11.554, 78.914), (-26.855, 69.54), (-38.893, 56.732), (-41.979, 46.581)]
    stone.prism(landing, -.046, .195)
    if not web:
        for j in range(11):
            y = 26.38 + j * 3.861
            a = -40.81 if j < 6 else -25.463
            slab(dark, (a + 11.581) / 2, y, 11.581-a, .043, .152, .2)
        for j in range(8):
            x = -22.517 + j * 4.72
            slab(dark, x, 49.552, .047, 52.371, .171, .207)
        for r, u in ((8.637, .327), (7.935, .072), (5.514, .342)):
            annulus(dark, r-u, r, .191, .213, 64, center=(-10.168, 53.141))


def stack(site, web):
    white = site.part("主楼 · 浅灰石材", "tvWhite")
    glass = site.part("主楼 · 蓝灰色玻璃", "tvGlass")
    line = site.part("主楼 · 石材分缝", "paleGranite")
    back = site.part("主楼 · 背衬", "granite")
    top = site.part("主楼 · 屋面", "tvSteel")
    # The upper storeys are continuous. Below them the north entrance
    # cuts into the main volume between the high west and east wings.
    block(white, -35.968, 43.492, SOUTH, 11.528, .041, HEIGHT)
    block(white, -35.976, -18.255, 11.5, NORTH, .043, HEIGHT)
    block(white, 23.015, 43.48, 11.495, NORTH, .04, HEIGHT)
    block(white, -18.275, 23.04, 11.492, NORTH, 36.397, HEIGHT)
    block(white, -43.839, -24.44, 18.062, 22.932, .041, HEIGHT + .082)
    block(white, -42.339, -35.921, 13.182, 18.201, .048, HEIGHT - 1.21)
    block(white, -40.424, -30.637, -3.51, -.179, .043, 49.61)
    block(white, -35.982, -30.64, -.288, 6.85, .043, 49.625)
    block(white, 29.253, 43.494, FRONT, SOUTH + .069, .044, 44.837)
    block(top, -35.63, 43.143, -.922, 20.496, HEIGHT - .013, HEIGHT + .104)
    block(top, -40.128, -31.05, -3.218, -.371, 49.561, 49.734)
    block(top, 29.53, 43.173, FRONT + .263, SOUTH + .031, 44.805, 44.947)
    block(back, -26.842, 42.791, 1.214, 19.998, HEIGHT + .063, HEIGHT + .276)
    block(glass, -30.622, 28.992, SOUTH - .111, SOUTH + .084, .54, 33.86)
    if not web:
        # End the stone joints inside the exposed wall returns and parapet.
        for a, b, z0, z1, cols, rows in (
                ((-40.400, -3.51), (-30.661, -3.51), .339, 49.449, 8, 42),
                ((29.277, FRONT), (43.470, FRONT), .321, 44.804, 11, 38),
                ((-30.627, SOUTH), (29.246, SOUTH), 33.876, HEIGHT - .024, 48, 10),
                ((43.456, NORTH), (23.039, NORTH), .426, 45.441, 15, 40),
                ((-24.475, 22.932), (-43.799, 22.932), .429, 45.445, 16, 40)):
            seams(line, ((*a, z0), (*b, z0), (*b, z1), (*a, z1)), cols, rows,
                  width=.029, offset=.011)
        slab(line, -35.651, 9.847, .766, 20.932, .189, .771)
    for j in range(8):
        z = .556 + FLOOR * j
        block(white, -30.758, 29.347, -4.431, SOUTH + .026, z - .186, z + .423)
        if not web:
            for x, width in ((-29.161, 3.183), (26.306, 6.046)):
                rails(line, [(x - width/2, -4.113, z+.409), (x + width/2, -4.113, z+.409)],
                      height=1.124, pitch=.637, width=.075)
    for j in range(7):
        y = -7.74 + j * 4.419
        slab(white, 43.859, y, .881, .664, 18.588, 44.828)
    for x in (-39.454, -37.183, -34.93, -32.674):
        slab(line, x, -.728, .19, 2.651, 49.591, 50.01)
    # Side casements are mounted on the ends of the solids, including
    # the slit windows of the tall service stair.
    ribbons = casement("主楼 · 横向分格带窗", web, 8.882, 2.49, cols=1 if web else 7, rows=(.799,),
                        glass="jhWindow", frame="bridgeSteel", sill=False, bar_inset=.012)
    for j in range(9):
        z = .872 + j * FLOOR
        for x, y, angle in ((36.344, FRONT - .017, 0), (-32.16, 22.953, pi), (33.18, NORTH + .024, pi)):
            if angle or j not in (3, 4):
                ribbons.poses.append(placement((x, y, z), angle))
    ribbons.link()
    tall = casement("主楼 · 顶层长窗", web, 1.887, 4.47, cols=1, rows=(.384,),
                     glass="deepGlass", frame="bridgeSteel", sill=False, bar_inset=.012)
    for i in range(13):
        x = -20.821 + 3.671 * i
        tall.poses.append(placement((x, SOUTH - .015, 36.384)))
    for i in range(15):
        tall.poses.append(placement((-16.681 + 2.708*i, NORTH + .014, 37.857),
                                    pi, (.493, 1, .691)))
    tall.link()
    slit = casement("主楼 · 侧向采光", web, 1.427, 1.953, cols=1, rows=(),
                     glass="jhWindow", frame="bridgeSteel", sill=False, bar_inset=.012)
    for j in range(9):
        z = 1.438 + j * FLOOR
        slit.poses.extend((placement((-43.859, 20.653, z), -pi/2),
                           placement((-35.989, 9.268, z), -pi/2)))
    slit.link()
    window = casement("西塔 · 顶窗", web, 3.185, 5.027, cols=3, rows=(.362, .649),
                       glass="jhWindow", frame="tvSteel", sill=False, bar_inset=.012)
    window.poses = [placement((-35.484, -3.53, 39.601))]
    window.link()




def reading_room(site, web):
    white = site.part("弧面 · 层间墙", "tvWhite")
    glass = site.part("弧面 · 通窗", "tvGlass")
    sill = site.part("弧面 · 窗下墙压顶", "paleGranite")
    garden = site.part("八楼 · 露台花池", "pineNeedles")
    bar = site.part("弧面 · 窗楣", "bridgeSteel")
    n = 40 if web else 80
    glass.prism(half_round(RADIUS - 1.184, n), .081, ROOF - .172)
    glass.prism([(16.64, FRONT), (24.515, FRONT), (24.515, SOUTH), (16.64, SOUTH)],
                .063, ROOF - .243)
    slab(white, 26.863, -6.546, 4.91, 4.411, .044, ROOF + .277)
    for j in range(8):
        z = .556 + j * FLOOR
        lower = z - (.508 if j == 0 else .673)
        white.prism(half_round(RADIUS - .884, n), lower, z + .718)
        block(white, 16.894, 24.654, FRONT - .174, -4.378, lower - .011, z + .731)
        block(white, 24.537, 29.584, FRONT - .226, -7.411, lower + .352, z + .404)
        if not web:
            sill.prism(half_round(RADIUS - .842, n), z + .645, z + .764)
            if j < 7:
                bar.prism(half_round(RADIUS - 1.071, n), z + 2.84, z + 2.928)
                slab(bar, 21.382, FRONT - .045, 6.283, .146, z + 2.846, z + 2.943)
    # Each blade straddles an edge between panes of the curved windows.
    blade = Repeat("临湖书库 · 竖向遮阳板")
    stone = blade.part("白色立板", "tvWhite")
    slab(stone, 0, -.666, .284, 1.377, .426, 36.397)
    if not web:
        trim = blade.part("包边", "paleGranite")
        mullion = blade.part("窗梃", "tvSteel")
        slab(mullion, .85, .017, .081, .115, .443, ROOF - .023)
        slab(trim, 0, -1.353, .282, .049, .412, 36.371)
        for j in range(1, 8):
            z = .556 + j * FLOOR
            slab(trim, 0, -.677, .303, 1.389, z - .017, z + .032)
    for i in range(41):
        a = radians(-85 + 4.25 * i)
        blade.poses.append(placement((*arc(a, RADIUS - 1.195), 0), a))
    blade.link()
    for i in range(4):
        x = 19.248 + i * 1.724
        slab(bar, x, FRONT - .054, .077, .145, .333, ROOF)
    for j in range(7):
        z = .556 + j * FLOOR
        slab(glass, 26.733, -8.789, 1.32, .162, z + .781, z + 2.891)
        if not web:
            rails(bar, [(24.493, -9.731, z+.379), (29.377, -9.731, z+.379)],
                  height=1.11, pitch=.647, width=.089)
    stone = site.part("八楼 · 露台铺地", "paleGranite")
    stone.prism(half_round(RADIUS - 1.109, n), ROOF + .289, ROOF + .521)
    garden.prism(half_round(RADIUS - 3.874, n // 2), ROOF + .418, ROOF + .774)
    if not web:
        path = [(*p, ROOF + .49) for p in half_round(RADIUS - 1.36, 40)]
        rails(bar, path, height=1.123, pitch=1.118, width=.078, levels=(.38, .995))
        for i in range(6):
            a = radians(-73 + i * 24.63)
            stone.box((*arc(a, 11.523), ROOF + .771), (1.041, 17.965, .071), a)


def names(site, web):
    title = site.part("楼顶 · 武汉轻工大学", "tvRed")
    steel = site.part("楼顶 · 型钢支架", "tvSteel")
    name = site.part("西塔 · 图书馆", "deepGlass")
    raised_inscription(name, "图书馆", 0, -3.569, 31.218, 5.128, .003218, .101,
                       center_x=-35.464, vertical=True, face_only=web)
    raised_inscription(title, "武汉轻工大学"[::-1], 0, -.437, 53.156, 8.22, .00596, .164,
                       center_x=1.427, face_only=web)
    # Through the gaps in the raised letters the diagonal braces and
    # the open steel frame remain visible against the sky.
    for j in range(6):
        x = 1.427 + (j-2.5) * 8.22
        for side in (-1, 1):
            xc = x + 1.491 * side
            slab(steel, xc, -.254, .151, .186, HEIGHT - .05, 55.834)
            steel.beam((xc, 3.811, HEIGHT), (xc, -.26, 54.754), .151)
            if not web:
                slab(steel, xc, 1.772, .311, 5.091, 45.571, 45.884)
                steel.beam((xc, -.243, 46.617), (xc, 1.612, 49.978), .094)
        for k in range(3 if web else 11):
            z = 50.749 + k * (2.278 if web else .489)
            slab(steel, x, -.272, 5.568, .139, z, z + .081)
    for z in (46.872, 49.418):
        slab(steel, 1.427, -.176, 44.231, .147, z, z + .158)


def water_pavilion(site, web):
    stone = site.part("水上连廊 · 面砖", "tvWhite")
    gal = site.part("水上连廊 · 玻璃", "tvGlass")
    bar = site.part("水上连廊 · 竖梃", "steel")
    sill = site.part("水上连廊 · 线脚", "paleGranite")
    base = site.part("水上连廊 · 台基", "granite")
    title = site.part("水上连廊 · 题字", "ink")
    front, rear, end = -34.615, -25.764, 39.634
    block(base, 30.678, 39.888, -34.891, -25.528, .037, .737)
    block(stone, 30.961, end, front, rear, .678, 2.398)
    block(stone, 38.886, end, front, rear, 2.356, 21.451)
    block(stone, 30.961, 31.532, front, rear, 2.333, 21.431)
    block(gal, 31.388, 38.925, front + .129, rear - .335, 2.374, 20.441)
    block(stone, 30.98, end + .016, front - .02, FRONT + .206, 15.201, 16.428)
    block(stone, 30.948, end + .019, front - .022, FRONT + .205, 19.528, 21.573)
    block(sill, 31.143, end - .196, front + .174, FRONT + .101, 21.531, 21.694)
    block(gal, 31.445, end - .394, rear - .41, FRONT + .32, 16.41, 19.554)
    for j in range(2):
        z = 5.944 + FLOOR * j
        block(stone, 30.946, end - .357, front - .037, rear + .023, z, z + 1.311)
    # The long link is open for three storeys beneath its glazed upper
    # floor. At the lakeside end the stair core rises from the water.
    for j in range(4):
        z = 2.413 + j * FLOOR
        for y in (front + .091, rear - .28):
            slab(bar, 35.147, y, 7.753, .161, z + 2.347, z + 2.451)
            if not web:
                slab(bar, 35.147, y, 7.713, .15, z + 1.637, z + 1.721)
    for i in range(6):
        x = 31.514 + 1.456 * i
        for y in (front + .091, rear - .28):
            slab(bar, x, y, .099, .162, 2.277, 19.693)
    for x in (31.421, end - .359):
        slab(bar, x, -17.719, .148, 16.397, 18.655, 18.791)
        for j in range(1, 11):
            slab(bar, x, -25.748 + 1.473 * j, .143, .083, 16.287, 19.58)
    side_window = casement("登楼侧窗", web, 2.143, 3.029, cols=1 if web else 3, rows=(.62,),
                           glass="tvGlass", frame="bridgeSteel", sill=False, bar_inset=.012)
    side_window.poses = [placement((end + .017, -30.084, 16.463), pi/2),
                         placement((30.944, -30.084, 16.463), -pi/2)]
    side_window.link()
    if not web:
        raised_inscription(title, "图书馆"[::-1], 1, -end - .063, 20.521, 2.27, .001851, .112,
                           center_x=-17.803)
        for x, a, b in ((end, front+.046, rear-.046), (30.961, rear-.046, front+.046)):
            seams(sill, ((x, a, .764), (x, b, .764), (x, b, 21.432), (x, a, 21.432)),
                  11, 26, width=.034, offset=.011)
        for a, b, n in ((15.205, 16.411, 2), (19.544, 21.551, 3)):
            seams(sill, ((end+.017, rear, a), (end+.017, FRONT, a),
                         (end+.017, FRONT, b), (end+.017, rear, b)), 21, n)
    # The east portico has a shallow glass canopy under the high
    # vertical fins. Its upper landing is served by a long flight.
    block(gal, 43.458, 43.642, -8.337, 17.727, 5.404, 13.107)
    block(bar, 43.371, 47.208, -9.244, 18.712, 13.044, 13.321)
    for j in range(7):
        y = -7.74 + j * 4.419
        slab(stone, 43.861, y, .897, .668, 5.359, 18.62)
        if not web:
            slab(sill, 45.514, y, 3.697, .155, 12.845, 13.094)
            bar.beam((43.974, y, 14.674), (46.674, y, 13.305), .096)
    seams(bar, ((43.642, -8.256, 5.443), (43.642, 17.657, 5.443),
                (43.642, 17.657, 13.075), (43.642, -8.256, 13.075)),
          18, 3, web, width=.084, offset=.028)
    block(stone, 43.415, 44.462, -1.818, 18.628, 4.604, 5.476)
    block(stone, 40.768, 48.675, -9.884, -1.576, 4.606, 5.472)
    for x in (44.157, 48.109):
        slab(stone, x, -2.244, .412, .386, .04, 4.671)
    for x in (44.66, 48.462):
        rails(bar, [(x, -9.68, 5.424), (x, -1.647, 5.424),
                    (x, 8.347, 3.034), (x, 11.476, 3.034), (x, 22.946, .379)],
              pitch=4.6 if web else .926, height=1.254, width=.099, levels=(.32, .96))
    for y0, y1, z0, z1 in ((-1.708, 8.347, 5.472, 3.08), (8.347, 11.476, 3.08, 3.08),
                            (11.476, 23.044, 3.08, .407)):
        loft(stone, [[(x, y, max(.024, z-h)) for x, h in ((44.389, 0), (48.674, 0), (48.674, .75), (44.389, .75))]
                     for y, z in ((y0, z0), (y1, z1))])
    for y in (8.341, 11.47):
        slab(stone, 46.558, y, 3.628, .395, .04, 2.57)
    slab(base, 46.514, 23.118, 4.344, 1.027, .026, .368)
    if not web:
        for j in range(19):
            y = -1.211 + j * 1.097
            z = min(5.449, max(3.066, 5.079 - .238 * y)) if y < 11.48 else 5.727 - .23 * y
            slab(base, 46.507, y, 3.951, .092, z - .043, z + .045)
        rails(bar, [(43.357, -9.713, 5.421), (48.47, -9.713, 5.421)], height=1.241,
              pitch=1.198, width=.102, levels=(.31, .655, .949))


def north_entrance(site, web):
    stone = site.part("北门 · 露廊和柱", "tvWhite")
    glass = site.part("北门 · 幕墙", "deepGlass")
    rail = site.part("北门 · 栏杆", "tvSteel")
    trim = site.part("北门 · 地坪", "granite")
    block(glass, -18.433, 23.259, 11.5, 11.855, .339, 36.47)
    block(glass, -18.366, -8.436, 11.8, 20.924, .476, 36.535)
    block(trim, -19.257, 23.119, 10.742, 21.185, .037, 1.104)
    flight(trim, -3.081, 24.037, 9.247, -3.149, .147, 1.103, 6)
    for x in (-2.099, 4.237, 10.464):
        stone.cylinder(x, 18.676, 1.072, 36.441, .68, 10 if web else 24)
    for i in range(3):
        z = 9.473 + i * 9.177
        slab(stone, 6.858, 15.744, 30.759, 8.754, z-.94, z+.468)
        if web:
            slab(rail, 6.752, 19.895, 30.715, .112, z+.441, z+1.411)
        else:
            rails(rail, [(-8.46, 19.967, z+.448), (22.106, 19.967, z+.448)],
                  pitch=.731, width=.074, height=1.124, levels=(.41, .952))
    for a, b, y, n in ((-8.477, 23.035, 11.855, 17), (-18.307, -8.481, 20.924, 6)):
        seams(rail, ((b, y, .837), (a, y, .837), (a, y, 36.454), (b, y, 36.454)), n, 13,
              web, width=.076, offset=.027)
    block(stone, 6.172, 10.231, 11.564, 22.228, 5.327, 6.49)
    flight(trim, 8.16, 33.754, 4.176, -11.681, .198, 6.451, 12 if web else 35)
    for x in (6.277, 10.126):
        rails(rail, [(x, 33.579, .329), (x, 22.116, 6.443), (x, 11.851, 6.443)],
              pitch=3.171 if web else .872, width=.118, height=1.071, levels=(.36, .97))
    block(glass, -39.431, -35.894, 12.716, 13.232, .269, 43.819)
    block(stone, -42.364, -39.223, 12.309, 13.208, .046, 44.254)
    for i in range(9):
        z = 1.312 + i * FLOOR
        slab(stone, -37.664, 12.63, 3.452, .88, z-.562, z+.119)
    slit = casement("门厅 · 侧向采光", web, .855, 2.524, cols=1, rows=(.82,),
                    glass="jhWindow", frame="bridgeSteel", sill=False, bar_inset=.012)
    for i in range(7):
        slit.poses.append(placement((22.998, 18.874, 3.013 + i * FLOOR), -pi/2))
    slit.link()


def north_wing(site, web):
    white = site.part("北翼 · 三层阅览室", "tvWhite")
    glass = site.part("北翼 · 高窗", "tvGlass")
    steel = site.part("北翼 · 格栅", "tvSteel")
    cap = site.part("北翼 · 屋面", "granite")
    polygon = [(12.33, 20.766), (43.475, 20.766), (39.676, 50.074),
               (32.218, 50.074), (32.218, 64.483), (12.33, 64.483)]
    white.prism(polygon, .043, 19.412)
    block(white, 12.18, 32.151, 64.477, 80.872, .04, 15.099)
    block(cap, 12.603, 31.72, 64.325, 80.451, 15.044, 15.173)
    cap.prism([(12.74, 21.175), (42.956, 21.175), (39.274, 49.654),
               (31.797, 49.654), (31.797, 64.17), (12.74, 64.17)], 19.373, 19.531)
    for a, b, c, d in ((13.481, 29.7, 40.48, 60.443), (17.215, 26.438, 30.04, 40.511)):
        block(white, a, b, c, d, 19.461, 20.734)
        block(cap, a-.145, b+.124, c-.15, d+.145, 20.719, 20.893)
    # Long glazing separated by solid piers, stepped down on the
    # last bay with a punched square window grille at the end.
    for a, b, n in (((43.475, 20.766), (39.676, 50.074), 3), ((32.218, 50.074), (32.218, 64.483), 1),
                    ((32.151, 64.477), (32.151, 80.872), 1), ((32.151, 80.872), (12.18, 80.872), 2),
                    ((12.18, 69.582), (12.18, 64.477), 1), ((12.33, 64.483), (12.33, 22.366), 3)):
        wall = Front(a, b)
        w = wall.width / n
        frame = casement("北翼 · 组合窗", web, w - 1.778, 2.932, cols=2 if web else max(3, round(w/1.379)),
                         rows=(.721,), glass="tvGlass", frame="tvSteel", sill=False, bar_inset=.012)
        for i in range(n):
            for j in range(3):
                frame.poses.append(wall.place(w * (i+.5), 1.159 + j * FLOOR, .016))
        frame.link()
    slots = Repeat("北翼 · 方格窗")
    cell = slots.part("窗洞", "deepGlass")
    slab(cell, 0, 0, .783, .124, 0, .711)
    for j in range(3):
        z = 1.188 + j * FLOOR
        slab(glass, 12.161, 70.516, .156, 1.511, z - .036, z+3.339)
        for row in range(3):
            for col in range(4):
                slots.poses.append(placement((12.151, 73.124 + 1.421*col, z+1.17*row), -pi/2))
    slots.link()
    for j in range(7):
        slab(glass, 12.276, 24.825 + j*5.892, .151, 3.943, 16.288, 17.319)
    if not web:
        for a, b, z, n, m in ((80.824, 64.521, 15.067, 18, 17), (64.442, 20.998, 19.409, 47, 21)):
            x = 12.18 if n == 18 else 12.33
            seams(cap, ((x,a,.244), (x,b,.244), (x,b,z), (x,a,z)), n, m)
        for j in range(9):
            x = 17.684 + j * 1.026
            slab(steel, x, 33.963, .395, 6.451, 20.891, 21.331)


def covered_link(site, web):
    # The northern arcade is a suspended S-shaped gallery. Its depth is
    # estimated from the survey outline and visible intervals of its columns.
    # The final section enters the north wing across the full beam width.
    path = [(-20.017, 19.182), (-19.371, 23.188), (-17.584, 26.556), (-14.436, 28.404),
            (-10.688, 29.063), (-5.222, 29.376), (-1.938, 30.25), (1.349, 32.073),
            (3.457, 34.195), (4.39, 37.091), (4.586, 42.223), (5.185, 46.07),
            (6.582, 48.353), (8.716, 49.892), (11.36, 51.108), (13.384, 51.697)]
    white = site.part("架空连廊 · 弧形梁", "tvWhite")
    strip = site.part("架空连廊 · 玻璃带", "tvGlass")
    post = site.part("架空连廊 · 板柱", "paleGranite")
    frame = site.part("架空连廊 · 细窗档", "tvSteel")
    normals = []
    for i, (x, y) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path)-1, i + 1)]
        dx, dy = b[0]-a[0], b[1]-a[1]
        normals.append((-dy/hypot(dx,dy), dx/hypot(dx,dy)))
    for part, w, z0, z1 in ((white, 3.262, 9.908, 10.907), (strip, 3.066, 10.903, 14.057),
                            (white, 3.271, 14.039, 15.612)):
        loft(part, [[(x + nx*u, y + ny*u, z) for u, z in ((-w, z0), (w, z0), (w, z1), (-w, z1))]
                    for (x,y), (nx,ny) in zip(path, normals)])
    for i in (1, 3, 5, 8, 10, 13):
        x, y = path[i]
        nx, ny = normals[i]
        post.beam((x-2.757*nx, y-2.757*ny, 5.001), (x+2.757*nx, y+2.757*ny, 5.001), 1.156, 9.946)
    for side in (-1, 1):
        panel = [(x+nx*side*3.091, y+ny*side*3.091) for (x,y), (nx,ny) in zip(path, normals)]
        for a, b in zip(panel, panel[1:]):
            wall = Front(a, b)
            for z in ((13.263,) if web else (11.652, 13.263)):
                wall.box(frame, wall.width/2, z, wall.width+.045, .128, .094)
            count = 1 if web else max(1, round(wall.width/1.081))
            for i in range(count):
                u = i * wall.width/count
                wall.box(frame, u, 12.477, .09, .141, 3.17)


def build(web=False):
    site = Assembly("武汉轻工大学金银湖校区图书馆")
    ground(site, web)
    stack(site, web)
    reading_room(site, web)
    water_pavilion(site, web)
    north_entrance(site, web)
    north_wing(site, web)
    covered_link(site, web)
    names(site, web)
    site.finish()
