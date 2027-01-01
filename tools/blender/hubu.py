"""湖北大学图书馆 · 沙湖校区西南入口。

The twelve-storey stack is the triangle on plan 173044458. Align the
Tripo study to the diagonal band of windows, then recover the cut-out
and the lower triangular roof facing the square. The roof openings,
floor pitch, blind walls, and the depth of the recess are reconstructed
from aerial and entrance photographs. Dimensions in metres.
"""
from math import cos, hypot, pi, sin

from mathutils import Matrix

from gardens import Assembly, flight, rails, slab
from hankou_facades import Front
from industrial import ground

REFERENCE = (Matrix.Translation((-6.64, -6.24, 49.77)) @ Matrix.Rotation(-.112, 4, "Z")
             @ Matrix.Diagonal((279.4, 259.3, 208, 1)) @ Matrix.Translation((-.231, .165, -.115)))
DIRECTION = (-.243, -1, .407)
SUN = (.634, .941, -.814)
EXPOSURE = -.115
DETAILS = (
    ("stairs", "正门 · 六柱廊与石阶", (-4.5, -52.64, 11.05), (.234, -1, .242), 52.6),
    ("wing", "副楼 · 弧形玻璃幕墙", (40.048, -52.315, 12.596), (.298, -1, .234), 58.65),
    ("skylight", "高区 · 天桥与屋顶钢架", (5, -14.73, 38.97), (.612, -1, .641), 69.35),
)
SIGNS = (-1, 1)
A, B, C = (-31.79, -56.631), (44.464, 19.327), (-32.067, 20.645)
FACE = Front(A, B)
CUT, END, RECESS = 34.56, 73.29, 16.127
TOP = 46.645
LIP = 49.81
PITCH = 4.082


def line(a, b, weight):
    return tuple(x + (y-x)*weight for x, y in zip(a, b))


def frieze(part, polygon, centre, ratio, low, high):
    """Plate the three edges, leaving a real hole inside the steel rim."""
    inside = [line(centre, p, ratio) for p in polygon]
    for i, p in enumerate(polygon):
        part.prism((polygon[i-1], p, inside[i], inside[i-1]), low, high)
    return inside


def reveal(u, depth=0):
    return FACE.point(u, 0, -depth)[:2]


def stack(site, web):
    wall = site.part("书库 · 粉砂岩", "jhGranite")
    belt = site.part("书库 · 楼层缝", "wtStone")
    shadow = site.part("书库 · 勒脚", "granite")
    blue = site.part("书库 · 深色玻璃", "deepGlass")
    mullion = site.part("书库 · 铝合金边框", "bridgeSteel")
    grille = site.part("书库 · 百叶", "wtSash")
    section = [A, reveal(CUT), reveal(CUT, RECESS), reveal(END, RECESS), reveal(END), B, C]
    # Set the plinth back and project the roof fascia past the sandstone.
    centroid = tuple((a+b+c)/3 for a, b, c in zip(A, B, C))
    shadow.prism([line(centroid, p, .997) for p in (A, B, C)], .028, 1.713)
    wall.prism((A, B, C), 1.566, 16.207)
    wall.prism(section, 16.079, TOP)
    for side in (Front(B, C), Front(C, A)):
        for i in range(7):
            u = (i+1)*side.width/8
            side.box(blue, u, 9.056, 4.71, .232, 9.864, .086)
            if web:
                continue
            for j in range(-2, 3):
                side.box(grille, u+j*1.121, 9.07, .07, .14, 9.876, .212)
            for z in (4.361, 8.918, 13.728):
                side.box(mullion, u, z, 4.791, .15, .143, .237)
        for u in (2.64, side.width-2.64):
            side.box(blue, u, 21.186, 3.53, .216, 39.021, .054)
        for j in range(11):
            u = 7.92+j*6.058
            side.box(blue, u, 2.515, 3.191, .203, 1.281, .067)
        if not web:
            for j in range(1, 11):
                side.box(belt, side.width*.5, j*PITCH+.523, side.width-.731, .087, .048, .012)
            for j in range(20):
                side.box(belt, 5.715+j*3.316, 30.084, .033, .098, 31.863, .019)
        side.box(blue, side.width*.5, 44.265, 47.64, .28, 2.127, .051)
    for sign in SIGNS:
        def u(x):
            return x if sign < 0 else FACE.width-x

        for j in range(4):
            centre = u(3.885+j*5.21)
            FACE.box(blue, centre, 8.834, 3.303, .228, 10.211, .07)
            FACE.box(blue, centre, 29.406, 1.739, .226, 26.764, .069)
            FACE.box(blue, centre, 44.102, 1.736, .23, 1.394, .07)
            if not web:
                for h in range(4, 11):
                    FACE.box(mullion, centre, PITCH*h+.445, 1.782, .137, .088, .188)
                FACE.box(grille, centre, 29.387, .063, .178, 26.799, .169)
                for dx in (-1.704, 1.704):
                    FACE.box(grille, centre+dx, 8.85, .122, .201, 10.174, .147)
        for j in range(7):
            z = 17.696+j*PITCH
            FACE.box(blue, u(28.293), z, 11.974, .237, 2.383, .091)
            if not web:
                for i in range(8):
                    FACE.box(mullion, u(23.095+i*1.481), z, .074, .142, 2.497, .223)
                FACE.box(belt, u(28.294), z-1.292, 12.15, .314, .159, .118)
        if not web:
            for i in range(16):
                FACE.box(belt, u(2.01+i*2.012), 29.912, .027, .063, 32.772, .013)
    # Three recessed faces remain visible through the central opening.
    return_walls = (Front(reveal(CUT), reveal(CUT, RECESS)),
                    Front(reveal(CUT, RECESS), reveal(END, RECESS)),
                    Front(reveal(END, RECESS), reveal(END)))
    for edge in return_walls:
        for i in range(7):
            z = 17.745+PITCH*i
            edge.box(blue, edge.width/2, z, edge.width-.204, .243, 2.531, .061)
            if not web:
                n = round(edge.width/1.638)
                for j in range(n):
                    edge.box(grille, edge.width*(j+.5)/n, z, .076, .105, 2.563, .206)
    cover = [reveal(CUT-.764), reveal(END+.753), reveal(END+.753, 5.38), reveal(CUT-.764, 5.38)]
    wall.prism(cover, 41.802, TOP-.064)
    FACE.box(blue, .5*(CUT+END), 44.121, END-CUT+.271, .245, 2.311, .109)
    if not web:
        for j in range(26):
            FACE.box(mullion, CUT+j*(END-CUT)/25, 44.133, .082, .128, 2.405, .262)
    plate = site.part("钢架 · 三角屋面", "granite")
    edge = site.part("钢架 · 白色压檐", "paleGranite")
    roof = [(-35.173, -63.652), (51.04, 21.922), (-35.451, 23.649)]
    frieze(edge, roof, (-7.3, -5.83), .853, LIP-.552, LIP)
    # On the top slab the notch opens out into a narrow light slot.
    plate.prism([line(centroid, p, 1.004) for p in section], TOP-.376, TOP+.14)
    for a, b in zip((A, B, C), (B, C, A)):
        side = Front(a, b)
        for j in range(19):
            u = side.width*(j+.5)/19
            if a == A and CUT < u < END:
                continue
            side.box(mullion, u, TOP+1.385, .284, .659, 2.942, -.569)
    for i in range(10):
        u = CUT+i*(END-CUT)/9
        FACE.box(grille, u, 49.521, .174, 19.782, .251, -7.911)
        FACE.box(mullion, u, 45.301, .151, .181, 6.812, -.078)
    for v in (4.1, 10.6, 16.876):
        FACE.box(grille, (CUT+END)/2, 49.557, END-CUT+1.52, .171, .216, -v)

def entrance(site, web):
    granite = site.part("广场 · 主阶", "granite")
    stone = site.part("门廊 · 方柱", "jhGranite")
    cap = site.part("雨篷 · 铝板", "paleGranite")
    pane = site.part("门厅 · 蓝灰玻璃", "wtGlass")
    dark = site.part("入口 · 地弹门", "deepGlass")
    bar = site.part("入口 · 玻璃压条", "bridgeSteel")
    white = site.part("雨篷 · 钢桁架", "wtSash")
    hall = [(-25.16, -44.96), (22.94, -44.96), (32.431, -31.5), (23.94, 5.22),
            (-22.301, -10.12)]
    granite.prism([(x*1.0027, y*1.0027) for x, y in hall], .042, 4.015)
    pane.prism(hall, 3.89, 15.33)
    slab(granite, -.622, -49.317, 46.828, 9.918, .029, 4.071)
    slab(stone, -.622, -49.537, 46.948, 9.735, 4.013, 4.193)
    flight(granite, -2.588, -63.549, 22.967, 9.379, .021, 4.174, 11 if web else 25)
    for s in SIGNS:
        x = -2.588+s*11.15
        path = [(x, -63.481, .118), (x, -54.227, 4.093), (x, -51.019, 4.093)]
        rails(white, path, 1.101, 2.46 if web else 1.217, .094, (1,) if web else (.432, .712, 1))
    for i in range(6):
        x = -21.711+i*8.059
        slab(stone, x, -51.636, 1.236, 1.671, 4.043, 15.048)
        slab(cap, x, -51.636, 1.448, 1.866, 4.112, 4.656)
        if not web:
            for j in range(7):
                slab(granite, x, -51.636, 1.246, 1.685, 4.865+j*1.422, 4.919+j*1.422)
        if i < 5:
            slab(dark, x+4.015, -45.076, 6.224, .415, 4.014, 7.649)
    for z in (7.53, 11.607, 15.203):
        slab(cap, -1.414, -45.014, 45.884, .708, z-.291, z+.291)
    for j in range(6 if web else 30):
        x = -21.706+40.27*j/(5 if web else 29)
        slab(bar, x, -45.315, .125, .171, 4.177, 15.32)
    eave = [(-30.757, -55.812), (-17.06, -57.066), (12.749, -57.066),
            (27.571, -49.026), (33.334, -30.512), (21.14, 3.683), (-27.572, -32.644)]
    cap.prism(eave, 14.844, 15.472)
    for j in range(10):
        x = -21.68+j*4.464
        slab(white, x, -48.591, .171, 16.579, 14.551, 15.104)
    if not web:
        for j in range(31):
            x = -25.638+j*1.324
            slab(white, x, -45.894, .119, 20.303, 15.392, 15.537)
        for j in range(14):
            slab(white, -4.461, -55.496+j*1.461, 42.272, .119, 15.401, 15.556)


def wing(site, web):
    wall = site.part("弧形阅览室 · 陶板", "jhGranite")
    stone = site.part("弧形阅览室 · 基座", "wtStone")
    glass = site.part("弧形阅览室 · 幕墙", "tvGlass")
    rail = site.part("弧形阅览室 · 跨层龙骨", "wtSash")
    trim = site.part("低区三角顶 · 压檐", "paleGranite")
    beam = site.part("低区三角顶 · 钢架", "bridgeSteel")
    fin = site.part("低区三角顶 · 天沟", "granite")
    def point(t, r=25.312):
        a = (-148 + 188*t)*pi/180
        return (39.287+cos(a)*r, -32.858+sin(a)*r)
    n = 23 if web else 64
    def curve(r):
        # Continue each course's setback around the two straight returns.
        returns = [(27.513, -8.483), (15.993, -29.368)]
        return [point(i/n, r) for i in range(n+1)] + [
            line((39.287, -32.858), p, r/25.312) for p in returns]
    stone.prism(curve(25.36), .028, 1.146)
    wall.prism(curve(25.461), 1.091, 6.318)
    glass.prism(curve(25.312), 6.181, 14.947)
    wall.prism(curve(25.41), 14.83, 16.367)
    trim.prism(curve(25.694), 16.242, 16.64)
    for z in (6.292, 10.659, 14.787):
        rail.prism(curve(25.521), z-.116, z+.139)
    for i in range(n+1):
        x, y = point(i/n, 25.373)
        rail.cylinder(x, y, 6.025, 15.122, .098 if web else .078, 6)
    if not web:
        for j in range(2, n-2, 2):
            a, b = point(j/n, 25.451), point((j+1.62)/n, 25.451)
            edge = Front(a, b)
            edge.box(site.part("一层 · 通风窗", "jhWindow"), edge.width*.5, 3.615,
                     edge.width*.909, .181, 1.549, .071)
    triangle = [(15.027, -29.341), (50.429, -67.993), (53.683, 3.835)]
    ctr = (39.361, -31.166)
    under = [line(ctr, p, .865) for p in triangle]
    frieze(wall, under, ctr, .884, 16.381, 20.147)
    for end in under:
        x, y = line(end, ctr, .082)
        slab(wall, x, y, 4.811, 4.606, .022, 20.019)
    for i in range(3):
        a, b = under[i-1], under[i]
        d = hypot(a[0]-b[0], a[1]-b[1])
        count = round(d/(5.4 if web else 2.82))
        for j in range(count):
            lower = line(a, b, j/count)
            upper = line(triangle[i-1], triangle[i], (j+.5)/count)
            beam.beam((*lower, 19.905), (*upper, 21.594), .137)
            beam.beam((*upper, 21.578), (*line(a, b, (j+1)/count), 19.85), .142)
    frieze(trim, triangle, ctr, .759, 21.439, 21.884)
    for i in range(3):
        fin.beam((*triangle[i-1], 21.689), (*triangle[i], 21.689), .538+i*.007)
    if not web:
        for i in range(6):
            slab(fin, 33.16+3.05*i, -32.015, 2.347, 3.13, 16.38, 17.74)
            slab(rail, 33.16+3.05*i, -32.015, 2.393, 3.194, 17.673, 17.916)


def build(web=False):
    ground("湖北大学 · 馆前铺地", 108.281, 92.501, x=15.35, y=-21.67)
    site = Assembly("湖北大学图书馆")
    stack(site, web)
    entrance(site, web)
    wing(site, web)
    site.finish()
