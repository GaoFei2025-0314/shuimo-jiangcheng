"""West forecourt assets. Origins are at grade; Blender -Y is the front.

Architectural references: 《黄鹤楼设计纪事》 figures 4-1-8, 10–12, 14–15 and
17–18, in the Yellow Crane Tower Management Office's digital archive.
The small pavilion interprets the side buildings visible beside the paifang.
"""
from math import cos, pi, sin, tau

from mathutils import Vector

import park_stupa
import park_paifang

from gardens import Assembly, circular, elevation_prism, loft, slab


def _sweep(part, centers, radii, sides=8, lateral=(1, 0, 0)):
    """Close a tapered section around a spatial centerline."""
    points = list(map(Vector, centers))
    preferred = Vector(lateral)
    rings = []
    for i, (p, (width, depth)) in enumerate(zip(points, radii, strict=True)):
        tangent = (points[min(i + 1, len(points) - 1)] - points[max(0, i - 1)]).normalized()
        up = tangent.cross(preferred)
        if up.length_squared < .002:
            up = tangent.cross(Vector((0, 0, 1)))
        up.normalize()
        side = up.cross(tangent)
        rings.append([p + side * (width * cos(j * tau / sides))
                      + up * (depth * sin(j * tau / sides)) for j in range(sides)])
    loft(part, rings)


def _roof(site, label, x, width, depth, eave, rise, ridge, kick):
    """Gold glazed hip roof with curved eaves, a closed soffit and raised rolls."""
    corners = [(-width / 2, -depth / 2), (width / 2, -depth / 2),
               (width / 2, depth / 2), (-width / 2, depth / 2)]
    crown = [(-ridge / 2, -.067), (ridge / 2, -.067), (ridge / 2, .067), (-ridge / 2, .067)]

    def section(edge, t):
        j = (edge + 1) % 4
        ox, oy = (a * (1 - t) + b * t for a, b in zip(corners[edge], corners[j]))
        ix, iy = (a * (1 - t) + b * t for a, b in zip(crown[edge], crown[j]))
        return [(x + ox + u * (ix - ox), oy + u * (iy - oy),
                 eave + h * rise + turn * kick * abs(2 * t - 1) ** 4)
                for u, h, turn in ((0, 0, 1), (.24, .077, .53), (.58, .34, .19),
                                   (.81, .64, .07), (1, 1, 0))]

    rows = [section(edge, j / 12) for edge in range(4) for j in range(12)]
    rings = list(zip(*rows))
    soffit = [(x + (px - x) * .92, py * .87, eave - .21 + .25 * (pz - eave))
              for px, py, pz in rings[0]]
    fascia = [(px, py, pz - .122) for px, py, pz in rings[0]]
    tile = site.part(label + ' · 瓦面', 'roofGold')
    loft(tile, [soffit, fascia, *rings])
    ridges = site.part(label + ' · 筒瓦与正脊', 'bronze')
    for edge in range(4):
        count = round((width if edge % 2 == 0 else depth) / .36)
        lateral = (1, 0, 0) if edge % 2 == 0 else (0, 1, 0)
        for j in range(1, count):
            row = section(edge, j / count)
            _sweep(ridges, [(a, b, c + .021) for a, b, c in row], [(.035, .033)] * len(row),
                   4, lateral=lateral)
        _sweep(ridges, [(a, b, c + .048) for a, b, c in section(edge, 0)],
               [(.10, .075), (.095, .072), (.083, .061), (.072, .053), (.068, .045)], 7,
               lateral=lateral)
    top = eave + rise
    ridges.beam((x - ridge / 2 - .12, 0, top + .060),
                (x + ridge / 2 + .12, 0, top + .060), .158, .148)
    beasts = site.part(label + ' · 正吻', 'roofGold')
    for side in (-1, 1):
        end = x + side * ridge / 2
        profile = [(-.20, 0), (.17, 0), (.27, .17), (.33, .39), (.23, .54),
                   (.06, .51), (.01, .38), (.14, .35), (.11, .22), (-.20, .09)]
        shape = [(end + side * u, top + z) for u, z in profile]
        elevation_prism(beasts, shape if side > 0 else shape[::-1], -.093, .093)


def _brackets(part, x, y, z, size):
    """Three tiers of bracket arms above an ornamental dou block."""
    part.box((x, y, z + .08 * size), (.34 * size, .42 * size, .20 * size))
    for i in range(3):
        height = z + (.26 + .17 * i) * size
        arm = (.67 + .21 * i) * size
        part.box((x, y, height), (arm, .22 * size, .19 * size))
        part.box((x, y, height + .045 * size), (.21 * size, arm * .85, .136 * size))
        for side in (-1, 1):
            part.box((x + side * arm * .42, y, height + .062 * size),
                     (.19 * size, .31 * size, .165 * size))


def _crane(site, label, x, y, yaw, scale, lifted):
    body = site.part(label + ' · 躯身、挽颈', 'glaze')
    wing = site.part(label + ' · 层叠翼羽', 'steel')
    toes = site.part(label + ' · 跗跖、趾与喙', 'glaze')
    eyes = site.part(label + ' · 眼线', 'shadow')

    def pose(u, v, h):
        return (x + scale * (u*cos(yaw) - v*sin(yaw)),
                y + scale * (u*sin(yaw) + v*cos(yaw)), 1.17 + scale*h)

    def form(part, sections, sides=10, lateral=(1,0,0)):
        _sweep(part, [pose(*p) for p, _, _ in sections],
               [(w*scale, d*scale) for _, w, d in sections], sides, lateral=lateral)

    form(body, [((0,-.55,2.34),.138,.145), ((0,-.36,2.22),.277,.313),
                ((0,-.04,2.09),.357,.371), ((0,.24,1.93),.335,.333),
                ((0,.49,1.72),.224,.242), ((0,.76,1.53),.107,.137),
                ((0,.94,1.43),.062,.066)], 16)
    if lifted:
        neck = [((0,-.37,2.32),.194,.209), ((0,-.51,2.56),.154,.169),
                ((0,-.63,2.87),.112,.123), ((0,-.70,3.14),.083,.102),
                ((0,-.63,3.44),.075,.087), ((0,-.64,3.68),.076,.087),
                ((0,-.76,3.87),.095,.105), ((0,-.96,3.98),.121,.116),
                ((0,-1.17,3.91),.079,.078)]
        bill = [((0,-1.12,3.92),.067,.058), ((0,-1.34,3.86),.042,.036),
                ((0,-1.63,3.74),.010,.011)]
        eye_y, eye_z = -1.04, 3.972
    else:
        neck = [((0,-.38,2.31),.180,.182), ((0,-.55,2.52),.140,.147),
                ((0,-.69,2.83),.105,.106), ((0,-.79,3.13),.080,.086),
                ((0,-.84,3.39),.076,.078), ((0,-.95,3.58),.084,.091),
                ((0,-1.14,3.61),.111,.101), ((0,-1.33,3.60),.070,.066)]
        bill = [((0,-1.28,3.61),.060,.045), ((0,-1.55,3.61),.038,.028),
                ((0,-1.82,3.58),.009,.010)]
        eye_y, eye_z = -1.21, 3.638
    rounded_neck = []
    for i, (p, w, d) in enumerate(neck[:-1]):
        q, qw, qd = neck[i+1]
        before, after = neck[max(0, i-1)][0], neck[min(i+2, len(neck)-1)][0]
        mid = (9*(Vector(p) + Vector(q)) - Vector(before) - Vector(after)) / 16
        rounded_neck.extend([(p,w,d),(mid,(w+qw)/2,(d+qd)/2)])
    form(body, [*rounded_neck, neck[-1]], 12)
    form(toes, bill, 9)
    for side in (-1, 1):
        eye = pose(side*.098, eye_y, eye_z)
        eyes.box(eye, (.045*scale,.060*scale,.031*scale), yaw)

        # Carved shafts and quills follow a lifted scapular wing on one bird,
        # and a tighter body-hugging wing on the other.
        fan = .295 if lifted and side == -1 else .055
        form(wing, [((side*.17,-.35,2.29),.066,.123),
                    ((side*(.29+fan*.40),-.10,2.18),.134,.235),
                    ((side*(.33+fan),.28,1.93),.112,.209),
                    ((side*(.28+fan),.61,1.66),.070,.133),
                    ((side*(.17+fan*.80),.87,1.43),.032,.059)], 10)
        for i in range(6):
            offset = i*.057
            form(wing, [((side*(.25+fan*.54+offset*.28),.12+offset,2.16-offset*.76),.033,.069),
                        ((side*(.28+fan+offset*.31),.51+offset*.6,1.79-offset*.4),.037,.067),
                        ((side*(.19+fan*.91+offset*.27),.90+offset*.48,1.44-offset*.31),.015,.022)], 6)

        leg_x = side * .133
        bent = lifted and side == -1
        knee_y = .235 if bent else .075
        angle_y = -.095 if bent else -.11
        form(toes, [((leg_x,.18,1.92),.083,.103), ((leg_x,.18,1.58),.058,.061),
                    ((leg_x,knee_y,.98),.044,.051), ((leg_x,angle_y,.20),.039,.041),
                    ((leg_x,angle_y-.037,.043),.033,.043)], 9)
        for toe in (-1,0,1):
            form(toes, [((leg_x,angle_y-.034,.049),.034,.032),
                        ((leg_x+toe*.061,angle_y-.170,.032),.024,.023),
                        ((leg_x+toe*.098,angle_y-.301+abs(toe)*.025,.015),.012,.014)], 7)


def cranes():
    site = Assembly('黄鹤归来')
    rock = site.part('裸岩石跗', 'stone')
    lobes = [1.0,.97,.89,1.055,1.034,.90,1.0,.94,.87,1.03,.94,.91]
    rock_layers = [(0,2.25,1.65),(.18,2.39,1.78),(.40,2.24,1.63),(.59,1.96,1.46),(.72,1.52,1.23)]
    loft(rock, [[(rx*r*cos(a),ry*r*sin(a),z+.059*sin(a*3) if z else 0)
                 for i,r in enumerate(lobes) for a in [i*tau/len(lobes)]]
                for z,rx,ry in rock_layers])
    turtle = site.part('玄龟 · 甲壳、头与四足', 'glaze')
    mesh = site.part('玄龟 · 甲纹与眼', 'shadow')
    belly = site.part('玄龟 · 腹甲逸缘', 'bronze')
    circular(turtle, 0, .12, [(.77,.53),(1.02,.63),(1.10,.77),(1.02,.92),
                             (.86,1.065),(.61,1.145),(.26,1.185)], sides=26, sy=1.09)
    circular(belly, 0, .12, [(1.015,.63),(1.07,.68),(1.086,.755),(1.06,.78)], sides=26, sy=1.09)
    _sweep(turtle, [(0,-.66,.69),(-.06,-.98,.72),(-.13,-1.23,.77),
                    (-.17,-1.42,.75),(-.17,-1.53,.71)],
           [(.30,.177),(.19,.132),(.199,.155),(.14,.113),(.077,.066)], 12)
    for side in (-1,1):
        mesh.box((-.20+side*.149,-1.391,.812), (.036,.051,.039))
        for y in (-.50,.60):
            _sweep(turtle, [(side*.67,y,.774),(side*.93,y-.15,.694),
                            (side*1.18,y-.18,.587),(side*1.20,y-.288,.538)],
                   [(.238,.157),(.192,.124),(.158,.097),(.087,.060)], 8, lateral=(0,1,0))
    _sweep(turtle, [(0,.94,.69),(-.03,1.15,.67),(-.14,1.28,.65),(-.30,1.39,.59)],
           [(.16,.109),(.12,.077),(.080,.056),(.026,.026)], 7)
    for i in range(8):
        a = i*tau/8
        points = [(r*cos(a),.12+1.09*r*sin(a),z) for r,z in
                  [(1.077,.779),(.972,.974),(.79,1.090),(.612,1.154),(.33,1.176)]]
        _sweep(mesh, points, [(.016,.016)] * len(points), 5, lateral=(-sin(a),cos(a),0))

    snake = site.part('伏蛇 · 缠绕龟足、扬首', 'glaze')
    coil, section = [], []
    for i in range(45):
        t = i/44
        a = -1.54 + tau*1.40*t
        r = 1.24 - .36*t
        coil.append((r*cos(a),.05 + r*1.04*sin(a),.432 + .490*t))
        section.append((.025+.111*sin(t*pi/2),.025+.071*sin(t*pi/2)))
    coil.extend([(.67,1.10,1.005),(.60,1.22,1.12),(.60,1.28,1.27),(.55,1.26,1.37),
                 (.46,1.17,1.39),(.38,1.10,1.37)])
    section.extend([(.121,.097),(.106,.094),(.111,.094),(.136,.083),(.107,.066),(.043,.028)])
    _sweep(snake, coil, section, 10, lateral=(0,0,1))
    _crane(site, '高鹤', -.40, .30, -.59, 1.04, True)
    _crane(site, '低鹤', .42, -.20, -.55, .94, False)
    for obj in site.finish():
        if obj.name.startswith(('黄鹤归来 / 高鹤','黄鹤归来 / 低鹤','黄鹤归来 / 伏蛇')):
            for polygon in obj.data.polygons:
                polygon.use_smooth = len(polygon.vertices) == 4


def pavilion():
    site = Assembly('西区配亭')
    base = site.part('条石台明、踏步与柱础', 'stone')
    slab(base, 0, 0, 7.14, 5.10, 0, .23)
    slab(base, 0, 0, 7.21, 5.18, .207, .316)
    for side in (-1,1):
        slab(base, 0, side*2.81, 2.39, .53, 0, .148)
        slab(base, 0, side*2.61, 2.26, .35, .11, .249)
    columns = site.part('游廊柱、额枋与承椽', 'timber')
    joinery = site.part('透雕挂落、斗栱与雀替', 'glaze')
    seats = site.part('可坐槛凳与板靠', 'vermilion')
    for x in (-3.04,0,3.04):
        for y in (-1.95,1.95):
            circular(base, x, y, [(.29,.30),(.29,.39),(.24,.50),(.21,.53)], sides=12)
            circular(columns, x, y, [(.191,.50),(.167,3.54)], sides=12)
            _brackets(joinery, x, y, 3.40, .63)
    for y in (-1.95,1.95):
        columns.box((0,y,3.47), (6.46,.260,.293))
        columns.box((0,y,3.62), (6.72,.31,.152))
        for direction in (-1,1):
            x=direction*1.52
            joinery.box((x,y,3.12), (2.78,.14,.106))
            for i in range(11):
                u=x+(i-5)*.23
                joinery.box((u,y,3.244), (.067,.103,.285))
                joinery.beam((u-.085,y,3.215),(u+.087,y,3.315),.045)
    for x in (-3.04,3.04):
        columns.box((x,0,3.48), (.24,4.02,.26))
        seats.box((x,0,.716), (.453,3.34,.131))
        seats.box((x,0,1.087), (.173,3.26,.128))
        for y in (-1.13,0,1.13):
            seats.box((x,y,.72), (.167,.156,.79))
        for y in (-1.33,-.86,-.45,.45,.86,1.33):
            seats.box((x,y,.934), (.094,.074,.278))
    for y in (-1.62,-1.27,-.90,-.54,-.18,.18,.54,.90,1.27,1.62):
        columns.box((0,y,3.63), (6.38,.083,.136))
    _roof(site, '低檐歇山', 0, 8.50, 6.40, 3.91, 1.17, 4.82, .47)
    site.finish()


STUDIES = {'park_stupa': park_stupa, 'park_paifang': park_paifang}

BUILDERS = {
    'park_paifang': park_paifang.build,
    'park_stupa': park_stupa.build,
    'park_cranes': cranes,
    'park_pavilion': pavilion,
}
