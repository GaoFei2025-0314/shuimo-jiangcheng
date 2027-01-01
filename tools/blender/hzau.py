"""华中农业大学主楼楼群 · 狮子山南麓，南立面朝 -Y。

Use the axis of the portico and the twin south returns of the Tripo study.
The generated mountain and its false sloping backdrop are excluded. The
footprint, courtyard and widths of the narrow connecting bridges are set
by the campus plan and the university's oblique photograph of the group.
"""

from math import atan2, cos, pi, radians, sin, tau

from mathutils import Matrix

from civic import _disc, _section, _stairs
from gardens import Assembly, loft, slab
from industrial import copies, ground
from mesh import placement
from tower import raised_inscription
from trees import BASE_SHAPES

REFERENCE = (Matrix.Translation((-4.33, 11.2, 19.95))
             @ Matrix.Rotation(radians(-.5), 4, "Y")
             @ Matrix.Rotation(radians(-12), 4, "X")
             @ Matrix.Rotation(radians(-153), 4, "Z") @ Matrix.Scale(299, 4))
DIRECTION = (-.445, -1, .623)
SUN = (.826, .895, -.92)
BACKDROP = (.734, .731, .684, 1)
EXPOSURE = -.243
DETAILS = (
    ("entrance", "华中农学院 · 旧题与窗花", (.66, 19.731, 16.45), (-.056, -1, .065), 41.863),
    ("courtyard", "狮子山南麓 · 水池和主楼", (.66, 8.831, 13.427), (.313, -1, .462), 68.691),
    ("link", "西侧廊桥 · 副楼与叠阶", (-40.497, -12.6, 11.051), (.846, -1, .839), 125.14),
)
AXIS = .66
LEVEL = 6.21
EAVES = 18.028
FRONT = 21.118
RED = "oldOchre"
WALL = "jhTrim"
SIDES = (-1, 1)


def block(part, x0, x1, y0, y1, z0, z1):
    slab(part, (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0, z0, z1)


def straight_run(x, y0, y1, levels, count, poses, *, along_x=False, turn=0, width=1):
    """A chain of bays. The fixed facade coordinate comes first."""
    for j in range(count):
        u = y0+(j+.5)*(y1-y0)/count
        px, py = (u, x) if along_x else (x, u)
        for z in levels:
            poses.append(placement((px, py, z), turn, (width, 1, 1)))


def casements(poses, web):
    unit = Assembly("华中农学院 · 双扇气窗")
    glass = unit.part("蓝灰玻璃", "wtGlass")
    metal = unit.part("白色窗框", "tvWhite")
    shade = unit.part("进深与窗台", "paleGranite")
    if web:
        slab(glass, 0, -.049, 1.956, .177, .031, 2.016)
    else:
        slab(shade, 0, -.031, 2.191, .168, -.072, 2.165)
        slab(glass, 0, -.119, 1.99, .107, .023, 2.041)
        for x in (-.976, 0, .976):
            slab(metal, x, -.162, .085, .11, .018, 2.038)
        for z in (.019, 1.546, 2.052):
            metal.box((0, -.17, z), (2.032, .128, .079))
        shade.box((0, -.137, -.067), (2.273, .467, .152))
        metal.box((0, -.095, 2.126), (2.162, .279, .087))
    copies(unit, poses)


def volume(site, web, name, extents, base, eave, *, skirting=1.081, parapet=.291):
    """Rendered masonry above a darker water table and under a projecting eave."""
    stone = site.part(name + " · 墙身", WALL)
    apron = site.part(name + " · 勒脚", RED)
    rim = site.part(name + " · 檐部", "tvWhite")
    roof = site.part(name + " · 屋面", "cityRoof")
    x0, x1, y0, y1 = extents
    block(stone, x0, x1, y0, y1, base, eave-.226)
    block(apron, x0-.075, x1+.075, y0-.075, y1+.075, base-.027, base+skirting)
    block(rim, x0-.242, x1+.242, y0-.242, y1+.242, eave-.411, eave)
    block(roof, x0-.011, x1+.011, y0-.011, y1+.011, eave-.076, eave+.047)
    for a, b, c, d in ((x0, y0, x1, y0), (x1, y0, x1, y1),
                        (x1, y1, x0, y1), (x0, y1, x0, y0)):
        rim.beam((a, b, eave+.055), (c, d, eave+.055), .208, parapet)
    if not web:
        sill = site.part(name + " · 檐下线脚", "paleGranite")
        for z, out in ((eave-.491, .285), (eave-.632, .184), (base+skirting-.014, .262)):
            slab(sill, (x0+x1)/2, y0, x1-x0+.179, out, z-.041, z+.064)
            slab(sill, (x0+x1)/2, y1, x1-x0+.179, out, z-.041, z+.064)


def west_and_east(site, web, windows):
    # The two south wings share a four-row window pattern. They have
    # different depths, roof offsets and separate recessed stairheads.
    head = site.part("南副楼 · 出屋面楼梯", WALL)
    cap = site.part("南副楼 · 女儿墙", "tvWhite")
    vent = site.part("南副楼 · 风帽与排气道", "paleGranite")
    felt = site.part("南副楼 · 屋面防水层", "cityRoof")
    moulding = site.part("南副楼 · 线脚", "paleGranite")
    rail = site.part("南副楼 · 雨水管", "bridgeSteel")
    for side, x0, x1, y0, y1, roof in (
            (-1, -95.58, -29.97, -46.90, -30.13, 15.77),
            (1, 31.01, 95.58, -46.21, -32.59, 15.68)):
        name = "西副楼" if side<0 else "东副楼"
        volume(site, web, name, (x0, x1, y0, y1), .071, roof, skirting=2.422)
        levels = (.982, 4.583, 8.544, 12.418)
        straight_run(y0, x0+.348, x1-.453, levels, 16, windows, along_x=True, width=1.102)
        spans = (((x0+.382, -67.613), (-51.929, x1-.385)) if side<0 else
                 ((x0+.372, 54.447), (70.991, x1-.277)))
        for x in spans:
            straight_run(y1, *x, levels[1:], 6, windows, along_x=True, turn=pi)
        inward = x1 if side<0 else x0
        outer = x0 if side<0 else x1
        straight_run(outer, y0+1.238, y1-1.337, levels, 3, windows, turn=side*pi/2)
        # A thin vertical slot lights the staircase in the courtyard return.
        straight_run(inward, y0+.689, y0+5.026, levels, 1, windows,
                     turn=-side*pi/2, width=.736)
        slab(cap, inward, y0+1.648, .211, .182, .711, roof-.202)
        slab(cap, inward, y0+4.008, .211, .182, .722, roof-.217)
        for z in (3.645, 11.486):
            moulding.box(((x0+x1)/2, y0-.079, z), (x1-x0+.213, .308, .148))
            moulding.box(((x0+x1)/2, y1+.031, z), (x1-x0+.118, .209, .131))
        sx, sy = inward+side*4.12, y0+6.677
        slab(head, sx, sy, 6.744, 8.531, roof-.146, roof+2.998)
        slab(cap, sx, sy, 7.237, 8.983, roof+2.918, roof+3.278)
        slab(felt, sx, sy, 6.901, 8.686, roof+3.217, roof+3.325)
        windows.append(placement((sx, sy-4.264, roof+.623), 0, (1.37, 1, .823)))
        if not web:
            for j in range(4):
                x = x0+(2.013+4*j)*(x1-x0)/16
                slab(rail, x, y0-.157, .132, .195, .531, roof-.24)
                for i in range(7):
                    rail.box((x, y0-.064, 1.952+2.002*i), (.223, .289, .067))
            for j in (0, 1, 2, 5, 6):
                x = (x0+4.9+j*6.371) if side<0 else (x1-4.5-j*6.315)
                for offset in (4.19, 9.415):
                    slab(vent, x, y0+offset, .824, 1.123, roof-.072, roof+.665)
                    cap.box((x, y0+offset, roof+.691), (1.011, 1.323, .145))
                vent.box((x, y0+6.811, roof+.613), (.559, 5.166, .466))
            for j in range(2):
                rail.cylinder(outer-side*(4.713+1.186*j), y1-1.671, roof-.133,
                              roof+2.44+j*1.34, .062, 8)

    # North-west and north-east returns. The narrow upper connections
    # leave both passages underneath open to the grounds.
    volume(site, web, "西连接楼", (-67.428, -52.044, -30.31, -3.851), 1.466, 16.041)
    volume(site, web, "东连接楼", (54.819, 70.736, -32.814, -4.483), 1.445, 15.993)
    for x, side, y0, y1 in ((-67.428, -1, -30.013, -3.854), (-52.044, 1, -30.132, -3.854),
                             (54.819, -1, -32.582, -4.518), (70.736, 1, -32.559, -4.523)):
        straight_run(x, y0, y1, (8.694, 12.569), 7, windows, turn=side*pi/2)
        straight_run(x, y0+.277, y0+12.716, (4.943,), 3, windows, turn=side*pi/2)
    for x, y0, y1, roof in ((-59.572, -4.117, 11.194, 16.12), (62.413, -4.712, 9.691, 16.081)):
        bridge = site.part("廊桥 · 梁与栏板", WALL)
        trim = site.part("廊桥 · 钢筋混凝土框架", "tvWhite")
        y = (y0+y1)/2
        length = y1-y0
        slab(bridge, x, y, 4.885, length, 10.972, 11.487)
        slab(trim, x, y, 5.329, length+.09, roof-.403, roof)
        slab(felt, x, y, 5.011, length+.045, roof-.055, roof+.058)
        for side in SIDES:
            slab(bridge, x+side*2.277, y, .339, length-.104, 11.437, 12.513)
            slab(trim, x+side*2.27, y, .435, length-.147, 12.463, 12.611)
            for j in range(4):
                slab(trim, x+side*2.216, y0+.475+(length-.95)*j/3, .403, .509,
                     LEVEL-.124, roof-.315)


def main_wings(site, web, windows):
    # The high central bay stands one storey above the flanking ranges.
    # Their dark plinths expose the lower row where the terrace falls away.
    volume(site, web, "西主楼", (-49.678, -10.354, FRONT, 37.173), LEVEL-.166, EAVES)
    volume(site, web, "东主楼", (11.564, 54.95, FRONT, 37.198), LEVEL-.178, EAVES+.064)
    volume(site, web, "西转角", (-67.447, -49.498, 10.947, 37.151), LEVEL-.181, EAVES+.123)
    volume(site, web, "东转角", (54.70, 70.951, 9.444, 37.188), LEVEL-.171, EAVES+.141)
    # The stepped return on the eastern slope is visible in aerial views.
    volume(site, web, "东端", (69.758, 84.11, 10.314, 46.91), LEVEL-.179, 17.614)
    volume(site, web, "东端", (84.021, 89.626, 15.202, 46.857), LEVEL-.141, 17.448)
    volume(site, web, "东端", (89.582, 95.59, 20.344, 46.794), LEVEL-.124, 17.272)
    line = site.part("主楼两翼 · 雨落管", "paleGranite")
    cornice = site.part("主楼两翼 · 窗台线", "tvWhite")
    levels = (LEVEL+1.134, LEVEL+4.807, LEVEL+8.496)
    for x0, x1, count, back in ((-49.311, -10.593, 12, 37.173),
                                 (11.85, 54.311, 13, 37.198)):
        straight_run(FRONT, x0, x1, levels, count, windows, along_x=True, width=.938)
        straight_run(back, x0, x1, levels, count, windows, along_x=True, turn=pi, width=.91)
        cornice.box(((x0+x1)/2, FRONT-.044, LEVEL+3.424), (x1-x0+.84, .229, .151))
        if not web:
            for j in range(2, count, 4):
                x = x0+j*(x1-x0)/count
                slab(line, x, FRONT-.107, .153, .256, LEVEL-.153, EAVES-.352)
                for k in range(5):
                    line.box((x, FRONT-.114, LEVEL+1.24+2.045*k), (.231, .314, .079))
    for x, y0, y1, count, side in ((-67.447, 10.99, 37.1, 7, -1), (-49.498, 11.23, 20.88, 3, 1),
                                    (54.7, 9.811, 20.754, 3, -1), (69.758, 37.521, 46.744, 2, -1),
                                    (84.11, 10.727, 14.471, 1, 1), (89.626, 15.528, 20.317, 1, 1),
                                    (95.59, 20.614, 46.479, 6, 1)):
        straight_run(x, y0, y1, levels, count, windows, turn=side*pi/2, width=.891)
    for y, x0, x1, count, angle in (
            (37.151, -67.203, -49.548, 5, pi), (37.188, 54.96, 69.498, 4, pi),
            (46.91, 69.842, 84.11, 4, pi), (46.857, 84.14, 89.57, 1, pi),
            (46.794, 89.601, 95.568, 2, pi), (10.314, 71.111, 84.056, 4, 0),
            (15.202, 84.332, 89.623, 1, 0), (20.344, 89.877, 95.394, 1, 0)):
        straight_run(y, x0, x1, levels, count, windows, along_x=True, turn=angle, width=.878)
    for x0, x1, y, x in ((-67.328, -49.598, 10.947, -59.572),
                          (54.97, 70.712, 9.444, 62.413)):
        for side in SIDES:
            left, right = (x0, x-2.537) if side<0 else (x+2.537, x1)
            straight_run(y, left, right, levels, 2, windows, along_x=True, width=.752)
    small = site.part("主楼 · 上屋面采光带", "wtGlass")
    for x, y, width, depth, z in ((60.154, 33.376, 11.389, 3.185, 18.211),
                                  (79.609, 24.296, 6.219, 1.791, 17.744)):
        slab(line, x, y, width+.164, depth+.151, z-.236, z+.932)
        slab(small, x, y-depth/2-.09, width-.123, .142, z+.134, z+.775)
        slab(cornice, x, y, width+.513, depth+.483, z+.814, z+1.058)
        if not web:
            for j in range(6):
                slab(cornice, x-width/2+.311+(width-.622)*j/5, y-depth/2-.082,
                     .067, .212, z+.111, z+.874)


def flowers(site, web):
    """Three recessed square flower panels between the heads of the pilasters."""
    stone = site.part("花窗 · 刻面", "paleGranite")
    light = site.part("花窗 · 浮雕", "tvWhite")
    y, z = 20.917, LEVEL+14.264
    for i in range(-1, 2):
        x = AXIS+i*2.203
        slab(stone, x, y, 1.433, .445, z-.72, z+.72)
        if web:
            continue
        for s in SIDES:
            slab(light, x+s*.651, y-.214, .077, .098, z-.643, z+.647)
            light.box((x, y-.211, z+s*.656), (1.384, .108, .077))
        for j in range(8):
            a = j*tau/8
            u, v = .28*cos(a), .28*sin(a)
            _disc(light, (x, y, 0), u, z+v, .143, -.292, -.183, sides=10)
            light.beam((x+u, y-.242, z+v), (x+1.871*u, y-.244, z+1.871*v), .095)
        _disc(stone, (x, y, 0), 0, z, .167, -.305, -.194, sides=14)


def banner(site, web):
    # The flag is mounted on the middle of the main roof, not on a plaza pole.
    x0, y0, z0 = AXIS, 23.012, LEVEL+20.242
    metal = site.part("主楼旗杆", "bridgeSteel")
    flag = site.part("国旗", "jhRed")
    gold = site.part("五星", "plaqueGold")
    metal.cylinder(x0, y0, LEVEL+14.961, z0+.171, .059, 10)
    metal.cylinder(x0, y0, LEVEL+15.133, LEVEL+15.726, .172, 10)
    rings = []
    n = 8 if web else 22
    w = 1.974
    for j in range(n+1):
        f = j/n
        v = max(0, 2*f-1)
        x = x0+.018+w*f
        y = y0+v*.163*sin(7.146*v)
        z = z0-v*(.164-.113*cos(3.9*v))
        rings.append([(x, y+a, z-b) for a, b in
                      ((-.017, 0), (-.017, 2*w/3), (.017, 2*w/3), (.017, 0))])
    loft(flag, rings)
    for i, j in ((5, 5), (10, 2), (12, 4), (12, 7), (10, 9)):
        a = pi/2 if i==5 else atan2(j-5, 5-i)
        r = w*(.1 if i==5 else 1/30)
        path = [(x0+.018+w*i/30+d*cos(a+k*pi/5), z0-w*j/30+d*sin(a+k*pi/5))
                for k in range(10) for d in (r*(.382 if k%2 else 1),)]
        _section(gold, 0, 0, 0, path, y0-.034, y0+.034)


def portico(site, web, windows):
    # Set back the central wall behind the two stair bays. In the old photographs
    # each corner has two adjoining windows looking into the sheltered entrance.
    central = site.part("主门 · 墙体", WALL)
    pillar = site.part("主门 · 门柱与壁柱", "tvWhite")
    course = site.part("主门 · 柱基与檐线", "paleGranite")
    foot = site.part("主门 · 斩假石", "granite")
    door = site.part("主门 · 门厅玻璃", "tvGlass")
    frame = site.part("主门 · 黄铜门框", "bronze")
    reveal = site.part("主门 · 深色石门套", "wtStone")
    skirt = site.part("主门 · 基座", "deepGlass")
    lower = LEVEL+1.37
    top = LEVEL+15.432
    volume(site, web, "主楼中段", (AXIS-5.846, AXIS+5.846, FRONT, 37.571),
           LEVEL-.137, top, skirting=2.354)
    for s in SIDES:
        x = AXIS+s*8.434
        volume(site, web, "南转角", (x-2.832, x+2.832, 18.823, 37.624),
               LEVEL-.134, top+.264, skirting=2.356)
        slab(skirt, x, 18.784, 5.711, .268, LEVEL-.082, lower+.366)
        for z in (LEVEL+7.861, LEVEL+11.806):
            windows.append(placement((x-s*.716, 18.823, z), 0, (.85, 1, .99)))
            windows.append(placement((x-s*2.832, 20.159, z), -s*pi/2, (.642, 1, .99)))
        for i in (0, 1):
            windows.append(placement((x+s*(.524-i*2.263), 18.823, lower+.447), 0,
                                     (.675, 1, 1.93)))
        for z in (LEVEL+7.474, LEVEL+11.439):
            course.box((x, 18.786, z), (5.771, .278, .132))
            course.box((x-s*2.844, 20.028, z), (.296, 2.597, .129))
        for j in range(2):
            windows.append(placement((x+(j-.5)*2.614, 37.624, LEVEL+8.131),
                                     pi, (.863, 1, 1.113)))
            windows.append(placement((x+(j-.5)*2.614, 37.624, LEVEL+11.861),
                                     pi, (.863, 1, 1.119)))

    for i in range(-2, 3):
        x = AXIS+i*2.203
        for z in (LEVEL+7.963, LEVEL+11.59):
            windows.append(placement((x, FRONT, z), 0, (.774, 1, .932)))
        for z in (LEVEL+3.675, LEVEL+7.963, LEVEL+11.59):
            windows.append(placement((x, 37.571, z), pi, (.828, 1, 1.041)))
    for i in range(-2, 2):
        x = AXIS+(i+.5)*2.203
        slab(pillar, x, 20.948, .528, .644, LEVEL+7.348, top-.381)
        slab(course, x, 20.641, .346, .101, LEVEL+13.947, top-.356)
        if not web:
            for j in range(7):
                course.box((x, 20.565, top-.461-.151*j), (.406, .124, .061))
    flowers(site, web)
    # The long inscribed beam is carried by two independent square columns.
    slab(central, AXIS, 18.902, 12.514, 4.715, LEVEL+5.833, LEVEL+7.465)
    slab(course, AXIS, 18.862, 12.778, 4.997, LEVEL+7.389, LEVEL+7.568)
    slab(course, AXIS, 18.873, 12.706, 4.816, LEVEL+5.712, LEVEL+5.913)
    slab(pillar, AXIS, 16.576, 12.463, .322, LEVEL+5.923, LEVEL+7.412)
    text = site.part("旧题 · 华中农学院", RED)
    text.local_frame = "micro"
    raised_inscription(text, "华中农学院"[::-1], 0, 16.401, LEVEL+6.702, 2.046,
                       .001092, .011 if web else .086, center_x=AXIS, face_only=web)
    for s in SIDES:
        x = AXIS+s*3.328
        slab(pillar, x, 17.773, .888, .891, lower-.137, LEVEL+5.901)
        slab(skirt, x, 17.773, 1.069, 1.069, lower-.08, lower+.548)
        for z, width, height in ((1.977, 1.03, .185), (4.922, 1.071, .177),
                                 (5.29, .994, .446), (5.628, 1.208, .249)):
            course.box((x, 17.773, LEVEL+z), (width, width, height))
    slab(foot, AXIS, 18.316, 12.919, 6.082, LEVEL-.051, lower)
    _stairs(foot, AXIS, 15.363, 12.927, 1.412, 3.916, 9, LEVEL-.054)
    slab(reveal, AXIS, 21.013, 5.341, .353, lower-.183, LEVEL+5.661)
    slab(door, AXIS, 20.831, 4.969, .203, lower-.105, LEVEL+5.525)
    for x in (-2.517, -1.526, -.822, 0, .822, 1.526, 2.517):
        slab(frame, AXIS+x, 20.696, .095 if x else .14, .164, lower-.034, LEVEL+5.613)
    for h in (2.181, 2.664, 3.848):
        frame.box((AXIS, 20.701, lower+h), (5.124, .157, .112))
    if not web:
        for s in SIDES:
            slab(frame, AXIS+s*.157, 20.606, .059, .294, lower+.832, lower+1.521)
            for j in range(5):
                x = AXIS+s*(.489+j*.881)
                reveal.box((x, 21.018, LEVEL+5.646), (.521, .594, .178))
    # A small raised tile cap is visible behind the flag from overhead.
    tile = site.part("主楼 · 后部小瓦顶", "redPantile")
    slab(central, AXIS, 34.216, 7.125, 5.583, top-.143, top+.483)
    def ring(a, b, z):
        return [(AXIS+s*a, 34.216+t*b, z) for s, t in ((-1,-1), (1,-1), (1,1), (-1,1))]
    loft(tile, [ring(3.893, 3.021, top+.312), ring(.891, .116, top+1.619)])
    banner(site, web)


def rock_pool(site, web):
    rim = site.part("山石水池 · 花岗岩压顶", "paleGranite")
    wall = site.part("山石水池 · 乱石基座", "wtStone")
    water = site.part("山石水池 · 水面", "jhDial")
    rock = site.part("山石水池 · 叠石", "ink")
    highlight = site.part("山石水池 · 石脊", "qcSlate")
    moss = site.part("山石水池 · 苔痕", "cityRoof")
    # Two overlapping curved ends make the shallow quatrefoil seen from above.
    n = 20 if web else 56
    def outline(k, z):
        return [(AXIS+k*(4.851+.325*cos(4*a))*cos(a), 4.225+k*(3.461+.484*cos(4*a))*sin(a), z)
                for i in range(n) for a in (i*tau/n,)]
    loft(wall, [outline(1, LEVEL-.047), outline(1, LEVEL+.573)])
    bands = [outline(1.021, LEVEL+.515), outline(1.021, LEVEL+.691),
             outline(.94, LEVEL+.691), outline(.94, LEVEL+.469)]
    rim.solid([p for band in bands for p in band],
              [(i+j*n, (i+1)%n+j*n, (i+1)%n+(j+1)%4*n, i+(j+1)%4*n)
               for j in range(4) for i in range(n)])
    loft(water, [outline(.95, LEVEL+.441), outline(.95, LEVEL+.619)])
    if not web:
        path = outline(1.004, 0)
        for j in range(2):
            for i in range(0, n, 2):
                p, q = path[(i+j)%n], path[(i+j+2)%n]
                z = LEVEL+.141+.245*j
                rim.beam((*p[:2], z), (*q[:2], z), .109, .027)
                rim.beam((*p[:2], z-.113), (*p[:2], z+.112), .062)
    # Fixed vertices keep the folding facets identical in the full and web models.
    for j, (x, y, radius, height) in enumerate(((0, .127, 1.114, 4.118),
                                                (-1.914, .587, .886, 2.365),
                                                (1.176, -.207, .931, 2.871),
                                                (-.519, -.813, .734, 2.17),
                                                (2.167, .485, .641, 1.559))):
        rings = []
        count = 6 if web else 9
        for k, (v, r) in enumerate(((0, 1), (.39, .751), (.573, .831), (.91, .493), (1, .121))):
            rings.append([(AXIS+x+radius*(r*cos(a)*b+.22*sin(k*5+j)),
                           4.225+y+radius*(r*sin(a)*b+.142*cos(k*2+j)),
                           LEVEL+.539+height*v)
                          for i in range(count)
                          for a, b in ((i*tau/count, 1+.212*cos(i*3+k+j)),)])
        loft(rock if j%2==0 else highlight, rings)
        if not web:
            for i in range(5):
                a = i*tau/5
                x1 = AXIS+x+radius*.817*cos(a)
                y1 = 4.225+y+radius*.854*sin(a)
                moss.lathe([(.305, .481), (.382, .742), (.16, .963), (0, 1.017)],
                           center=(x1, y1, LEVEL), sides=6)


def grove(web, poses):
    """Reuse the city's broadleaf silhouette at the courtyard and lower stair."""
    kit = Assembly("狮子山 · 院内乔木")
    wood = kit.part("分枝", "timber")
    dark = kit.part("下叶", "pineNeedles")
    light = kit.part("冠顶", "cityRoof")
    form = BASE_SHAPES["broadleaf"]

    def point(p):
        return p[0], -p[2], p[1]

    if web:
        wood.cylinder(0, 0, -.43, 4.39, .154, 4)
    else:
        for branch in (form["trunk"], *form["limbs"]):
            for i, (a, b) in enumerate(zip(branch, branch[1:])):
                wood.beam(point(a), point(b), (.264 if branch is form["trunk"] else .173)-.041*i)
    crowns = form["distant" if web else "crowns"]
    bands = ((-.743, .538), (.058, .997), (.837, .422)) if web else (
        (-.817, .413), (-.502, .825), (-.114, .978), (.334, .947), (.718, .643), (.956, .202))
    n = 4 if web else 10
    for j, (x, z, y, w, h, d, _, yaw) in enumerate(crowns):
        rings = []
        for k, (t, r) in enumerate(bands):
            rings.append([(x+w*b*cos(a), -y+d*b*sin(a), z+h*t)
                          for i in range(n) for a in (i*tau/n+yaw,)
                          for b in (r*(1+.119*sin(5*k+4*i+j)),)])
        loft(light if j in (1, 4, 5) else dark, rings)
    copies(kit, poses)


def grounds(site, web):
    paving = site.part("狮子山 · 院坪", "granite")
    bank = site.part("狮子山 · 护坡", "wtStone")
    grass = site.part("庭院 · 树池", "cityRoof")
    hedge = site.part("庭院 · 绿篱", "pineNeedles")
    curb = site.part("庭院 · 路缘", "paleGranite")
    steps = site.part("狮子山 · 正阶", "paleGranite")
    trees = []

    def plant(x, y, z):
        q = .992+.214*cos(y*.688)+.117*sin(x*4.818)
        trees.append(placement((x, y, z), x*.813+y*.412, (q*1.353, q*1.376, q*1.225)))

    slab(bank, 0, 20.669, 197.166, 58.156, .031, LEVEL-.151)
    slab(paving, 0, 20.711, 197.392, 58.447, LEVEL-.194, LEVEL)
    # The courtyard stands above the road. The centre stair is a single
    # closed stepped profile, flanked by two planted banks at the same grade.
    low, high, z0 = -55.158, -8.342, .047
    width = 11.576
    starts = (-54.855, -43.769, -32.046, -19.78)
    run = .497
    rise = (LEVEL-.013-z0)/40
    profile = [(low, .02), (high, .02), (high, LEVEL-.013)]
    for i in reversed(range(40)):
        y = starts[i//10]+i%10*run
        z = z0+(i+1)*rise
        profile.extend(((y, z), (y, z-rise)))
        if not web:
            bank.box((AXIS, y+.027, z-.076), (width-.027, .086, .122))
    profile.append((low, z0))
    _section(steps, AXIS, 0, pi/2, profile, -width/2, width/2)
    foot = [(-55.103, .02), (-8.341, .02), (-8.341, LEVEL-.093),
            (-16.428, LEVEL-.093), (-51.178, .134), (-55.103, .134)]
    side_slope = [(-32.659, .028), (-8.334, .028), (-8.334, LEVEL-.083),
                  (-16.796, LEVEL-.083), (-32.659, 3.716)]
    verge = [(-31.087, .041), (-8.331, .041), (-8.331, LEVEL-.132),
             (-14.776, LEVEL-.132), (-31.087, 2.954)]

    def turf(profile, lift):
        # Reveal the cut-stone ends of the terraces below the planted strip.
        front, rear = profile[0][0]+.087, profile[1][0]-.081
        return [(max(front, min(rear, y)), z+lift) for y, z in profile]

    border = turf(foot, 0)
    for s in SIDES:
        def bounds(inner, outer):
            return (inner, outer) if s<0 else (-outer, -inner)
        _section(bank, AXIS, 0, pi/2, foot, *bounds(5.744, 29.116))
        _section(grass, AXIS, 0, pi/2, turf(foot, .055), *bounds(6.452, 28.844))
        _section(bank, AXIS, 0, pi/2, side_slope, *bounds(28.972, 71.573))
        _section(grass, AXIS, 0, pi/2, turf(side_slope, .067), *bounds(29.456, 48.226))
        _section(bank, AXIS, 0, pi/2, verge, *bounds(71.271, 96.218))
        _section(grass, AXIS, 0, pi/2, turf(verge, .071), *bounds(73.324, 94.724))
        for j in range(6):
            y = -45.241+6.902*j
            z = min(LEVEL-.041, .189+(y+51.178)*(LEVEL-.227)/34.75)
            plant(AXIS+s*(12.515+9.331*(j%2)), y+s*.607, z)
        for j in range(3):
            plant(AXIS+s*(78.629+5.416*j), -16.774+3.277*j, LEVEL-.194)
        for a, b in zip(border[2:5], border[3:]):
            curb.beam((AXIS+s*6.134, a[0], a[1]), (AXIS+s*6.134, b[0], b[1]), .488, .244)
        for j in range(2):
            x, y = AXIS+s*(17.78+j*20.226), 6.202
            slab(curb, x, y, 14.718, 21.803, LEVEL-.026, LEVEL+.225)
            slab(grass, x, y, 14.337, 21.459, LEVEL+.193, LEVEL+.264)
            for i in (-1, 1):
                slab(hedge, x+i*6.832, y, .603, 20.484, LEVEL+.212, LEVEL+.774)
            for i in range(3):
                plant(x+s*3.281*cos(3*i+j), y+6.381*(i-1), LEVEL+.22)
        if not web:
            for i in range(9):
                x = AXIS+s*(10.433+i*4.111)
                curb.box((x, 5.092, LEVEL-.003), (.061, 28.027, .041))
    for x, y in ((-77.607, 1.138), (-85.7, 8.61), (-92.124, 6.082),
                 (-90.197, 26.57), (-80.023, 20.74), (-76.751, 39.115)):
        plant(x, y, LEVEL)
    grove(web, trees)
    rock_pool(site, web)


def build(web=False):
    ground("华中农业大学主楼楼群 · 地台", 201.1, 110.04, y=-2.941,
           level=.093, material="granite")
    site = Assembly("华中农业大学主楼楼群")
    windows = []
    grounds(site, web)
    west_and_east(site, web, windows)
    main_wings(site, web, windows)
    portico(site, web, windows)
    casements(windows, web)
    site.finish()
