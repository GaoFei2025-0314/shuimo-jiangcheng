"""Southern and eastern Yangtze crossings and the Gutian and Yuehu bridges.

Metres in the studio, Y along the river crossing. Z=0 is a local footing
datum. Water height, approach grading, small fittings and colours are visual
approximations. Station the bridge models from the two observed tower crowns.
"""
from math import cos, pi, sin, tau

from mathutils import Matrix, Vector

from crossings import (SIDES, girder, letter_board, pier_set, register, repeat,
                       road, segment, stay_fan, taper, tube)
from gardens import Assembly, slab
from mesh import Part, placement
from tower import raised_inscription


def tower_pair(a, b, span, z):
    """Use the crown centres in the unedited Z-up Tripo mesh, not its cut ends."""
    p, q = Vector(a), Vector(b)
    along = (q-p).normalized()
    across = along.cross(Vector((0, 0, 1))).normalized()
    frame = Matrix((across, along, across.cross(along))).to_4x4()
    return (Matrix.Translation((0, 0, z)) @ frame @ Matrix.Scale(span / (q-p).length, 4)
            @ Matrix.Translation(-(p+q)/2))


def footing(group, half, depth, h):
    base = group.part("承台", "granite")
    taper(base, [(0, 0, half*2, depth, depth*.29),
                 (h-.25, 0, half*2, depth, depth*.29),
                 (h, 0, half*2-.5, depth-.5, depth*.27)])


@register("baishazhou", "白沙洲长江大桥 · 双塔双索面混合梁斜拉桥",
          tower_pair((-.3109, -.0001, .059), (.3018, 0, .1223), 618, 174.75),
          (.83, -1, .293),
          (("tower", "南塔 · 红色题名和内收塔脚", (0, -309, 88.5), (.41, -1, .155), 334),
           ("crossbeam", "桥上 · 上横梁与索锚", (0, -309, 100.3), (0, -1, 0), 32.5)),
          distances={"crossbeam": 4.38})
def baishazhou(web=False):
    # 50 + 180 + 618 + 180 + 50. The steel box changes to concrete
    # over the last 37 m on each side. Two stay planes of 24 pairs per tower.
    line = Assembly("白沙洲长江大桥")
    top, half = 38.9, 13.25
    road(line, -539, 539, half*2, top, 3, web, edge="suspensionOrange", lamps=30.5, foot=1.206)
    beam = line.part("流线形钢箱梁", "bridgeSteel")
    concrete = line.part("边孔 · 混凝土箱梁", "paleGranite")
    for y, length, body in ((0, 1004, beam), (-520.5, 37, concrete), (520.5, 37, concrete)):
        taper(body, [(top-3.10, 0, 17.13, length, .14),
                     (top-1.019, 0, 26.5, length, .14),
                     (top-.432, 0, 26.5, length, .14)], y)
    pier_set("白沙洲 · 边墩", [-536.1, -489, 489, 536.1], 17.8, top-3.086, 10.8)
    legs = Assembly("白沙洲 · 主塔")
    footing(legs, 16.82, 12.85, 3.75)
    concrete = legs.part("塔柱", "tvWhite")
    band = legs.part("横梁与索鞍", "paleGranite")
    edge = legs.part("检修栏杆", "tvSteel")
    shoe = legs.part("承台警示带", "firedBrick")
    taper(shoe, [(.86, 0, 33.72, 12.94, 3.72), (3.55, 0, 33.72, 12.94, 3.72)])
    slab(concrete, 0, 0, 33.92, 7.8, top-8.63, top-3.45)
    slab(band, 0, 0, 18.2, 6.36, top-3.49, top-3.06)
    slab(concrete, 0, 0, 17.93, 5.12, 97.95, 102.53)
    slab(concrete, 0, 0, 6.52, 6.42, 164.19, 174.75)
    for sign in SIDES:
        taper(concrete, [(3.69, sign*9.99, 6.5, 8.62, .41),
                         (top-8.48, sign*15.23, 5.41, 7.872, .30),
                         (top-2.91, sign*15.53, 4.53, 7.70, .28),
                         (top+1.96, sign*15.48, 4., 7.48, .253),
                         (100, sign*9.98, 4., 6.8, .21),
                         (164.2, sign*3.81, 4., 6.58, .18),
                         (174.75, sign*2.89, 4., 6.42, .16)])
        if not web:
            slab(edge, 0, sign*2.47, 16.5, .066, 103.49, 103.56)
            for i in range(-8, 9):
                slab(edge, i, sign*2.47, .058, .058, 102.51, 103.57)
            # Descending inspection stair outside the foot of the pylon.
            p, q = (sign*14, 1.32, 4.25), (sign*18.73, 1.32, 33.16)
            for y in (-.71, .71):
                edge.beam((p[0], y+p[1], p[2]), (q[0], y+q[1], q[2]), .128)
                edge.beam((p[0]+sign*.59, y+p[1], p[2]),
                          (q[0]+sign*.59, y+q[1], q[2]), .064)
            for i in range(56):
                slab(edge, sign*(14+i*.086), 1.32, .28, 1.47, 4.25+i*.525, 4.33+i*.525)
            slab(band, sign*17.44, 0, 3.7, 9.62, 32.99, 33.31)
    if not web:
        edge.cylinder(0, 0, 174.72, 177.88, .122, 8)
    stations = (-309, 309)
    repeat(legs, [placement((0, y, 0)) for y in stations])
    letter_board("白沙洲", "武汉白沙洲大桥", stations, 100.21, 5.12, 2.117, .00188, web)
    wires = []
    for y in stations:
        for direction in SIDES:
            outside = y * direction > 0
            for i in range(24):
                u = i/23
                z = 125.43 + u*44.01
                x = 9.98 - .0955*(z-100)
                gap = (16.6 + 205.4*u) if outside else (27.2 + 276*u)
                for side in SIDES:
                    wires.append(((side*13.04, y+direction*gap, top+.09),
                                  (side*x, y+direction*3.06, z)))
    stay_fan("白沙洲", wires, web)
    return line.finish()


def railway_truss(web, sill, chord):
    # A continuous 78-panel N truss. Reverse the diagonal about the two
    # towers and the centre of each span. The rails occupy two bays.
    node = Part("天兴洲 · 横联与竖杆", "tvSteel")
    angle = Part("天兴洲 · N 形腹杆", "paleGranite")
    tie = Part("天兴洲 · 桥枕", "bridgeSteel")
    under = Part("天兴洲 · 铁路横梁和下平联", "steel")
    for x in (-15, 0, 15):
        slab(node, x, 0, .526, .742, sill-.16, chord+.29)
        angle.beam((x, 0, sill), (x, 14, chord), .696, .747)
        if not web:
            for z in (sill, chord):
                slab(node, x, 0, .827, 1.923, z-.84, z+.817)
            for s in SIDES:
                side = x + .34*s
                angle.beam((side, .14, sill+.15), (side, 13.86, chord-.15), .078, .929)
                slab(node, x+.26*s, 0, .055, .932, sill+1, chord-1)
    for z in (sill, chord):
        slab(node, 0, 0, 30.1, .522, z-.46, z+.62)
        if not web:
            slab(node, 0, 0, 30.5, .95, z-.586, z-.419)
            slab(node, 0, 0, 30.5, .95, z+.474, z+.655)
    node.instance([placement((0, y, 0)) for y in range(-546, 547, 14)])
    diagonals = []
    for y in range(-546, 546, 14):
        # Mirroring the same bay by a half turn preserves the outside faces.
        positive = (-546 <= y < -448 or -252 <= y < 0 or 252 <= y < 448)
        diagonals.append(placement((0, y if positive else y+14, 0), 0 if positive else pi))
    angle.instance(diagonals)
    if not web:
        for s in SIDES:
            under.beam((0, 0, sill-.35), (15*s, 14, sill-.35), .316, .35)
            under.beam((15*s, 0, sill-.37), (0, 14, sill-.37), .316, .35)
            # Inspection walks sit just outside the lower chords.
            slab(under, s*15.83, 7, 1.21, 14, sill, sill+.126)
            for i in range(7):
                slab(under, s*16.37, i*2, .091, .091, sill, sill+1.03)
            slab(under, s*16.37, 7, .083, 14, sill+.964, sill+1.047)
        for y in (3.5, 7, 10.5):
            slab(under, 0, y, 30, .282, sill-.526, sill+.36)
        under.instance([placement((0, y, 0)) for y in range(-546, 546, 14)])
    rail = Part("天兴洲 · 四线钢轨", "steel")
    bed = Part("天兴洲 · 道床", "granite")
    for x in (-10.52, -4.52, 4.52, 10.52):
        slab(bed, x, 0, 3.74, 1092, sill+.224, sill+(.771 if web else .646))
        for s in SIDES:
            slab(rail, x+s*.7175, 0, .119 if not web else .18, 1092, sill+.718, sill+.932)
        if not web:
            slab(tie, x, 0, 2.67, .236, sill+.636, sill+.775)
    if not web:
        tie.instance([placement((0, -546+(i+.5)*.7, 0)) for i in range(1560)])
        suspension = Part("天兴洲 · 轨道接触网悬臂", "tvSteel")
        for x in (-10.52, -4.52, 4.52, 10.52):
            slab(rail, x, 0, .051, 1092, sill+6.86, sill+6.921)
            slab(rail, x, 0, .037, 1092, sill+7.684, sill+7.726)
            port = x+1.86*(1 if x>0 else -1)
            slab(suspension, port, 0, .17, .18, sill+7.49, chord-.33)
            suspension.beam((x, 0, sill+7.68), (port, 0, sill+8.93), .119)
            suspension.beam((x, 0, sill+7.68), (port, 0, sill+7.68), .116)
            for i in range(4):
                slab(suspension, x, i*7, .031, .031, sill+6.87, sill+7.72)
        suspension.instance([placement((0, y, 0)) for y in range(-546, 546, 28)])
    rail.finish()
    bed.finish()


@register("tianxingzhou", "天兴洲长江大桥 · 南汊公铁两用三索面钢桁梁",
          tower_pair((-.049, .0107, .0918), (.3477, .0094, .0918), 504, 188.5),
          (1., -1.24, .333),
          (("pier", "倒 Y 主塔 · 斜腿与桥下横梁", (0, -252, 92), (.52, -1, .117), 355),
           ("tracks", "下层 · 三片主桁与四线铁路", (3.6, -276, 44.8), (.635, -1, .157), 61.4),
           ("rail", "梁端 · 钢轨与接触网", (0, -546, 46.4), (.144, -1, .118), 44.8)))
def tianxingzhou(web=False):
    top, lower = 54.85, 38.52
    upper = lower + 15.2
    group = Assembly("天兴洲长江大桥")
    road(group, -546, 546, 27, top, 3, web, median=2.18, lane=3.50, foot=1., lamps=28., lamp_x=12.43)
    stringer = group.part("三片钢桁 · 上下弦", "tvSteel")
    floor = group.part("公路桥面板", "paleGranite")
    slab(floor, 0, 0, 30.27, 1092, upper+.38, top-.419)
    for x in (-15, 0, 15):
        for z in (lower, upper):
            slab(stringer, x, 0, .754, 1092, z-.655, z+.654)
            if not web:
                for k in SIDES:
                    slab(stringer, x, 0, .912, 1092, z+k*.675-.057, z+k*.675+.057)
    railway_truss(web, lower, upper)
    pier_set("天兴洲 · 辅助墩与边墩", [-543.7, -448, 448, 543.7], 32.2, lower-.627, 12.58, 6.3)
    tower = Assembly("天兴洲 · 主塔")
    footing(tower, 22.2, 15.24, 2.04)
    leg = tower.part("塔柱", "tvWhite")
    cap = tower.part("塔梁", "paleGranite")
    grove = tower.part("锚固区凹槽", "tvSteel")
    deck = tower.part("检修步廊", "bridgeSteel")
    slab(cap, 0, 0, 44.86, 10.41, 29.87, 37.384)
    slab(grove, 0, 0, 5.36, 7.88, 112.9, 185.33)
    for s in SIDES:
        taper(leg, [(1.84, 14.56*s, 8.27, 12.94, .72),
                    (31.8, 21.41*s, 7.876, 11.72, .68),
                    (38.03, 21.41*s, 7.64, 11.37, .63),
                    (89.3, 10.01*s, 7.035, 9.27, .554),
                    (103.8, 6.531*s, 6.57, 8.838, .48),
                    (112, 4.916*s, 6.32, 8.74, .426),
                    (125.8, 4.011*s, 5.656, 8.6, .34),
                    (186.45, 4.011*s, 5.656, 8.6, .34)])
        # The tips turn up on the outside of each cheek, with a shallow notch between.
        taper(leg, [(186.37, 4.011*s, 5.656, 8.60, .34),
                    (188.5, 6.184*s, 1.306, 8.60, .2)])
        cap.beam((s*4.276, 0, 112), (0, 0, 117.6), 8.41, 5.32)
        cap.beam((s*18.63, 0, 27.86), (s*10.49, 0, 31.47), 10.2, 3.523)
        slab(deck, 21.41*s, 0, 9.91, 13.61, 36.86, 37.19)
        if not web:
            for j in SIDES:
                # One ladder descends along each face to the flood mark.
                for off in (-.52, .52):
                    deck.beam((s*19.24, j*2.44+off, 2), (s*26.56, j*2.44+off, 36.97), .116)
                for i in range(60):
                    slab(deck, s*(19.24+i*.122), j*2.44, .165, 1.13, 2+i*.58, 2.115+i*.58)
                slab(deck, s*21.41, j*6.715, 9.89, .086, 38.24, 38.32)
                for i in range(-4, 5):
                    slab(deck, s*21.41+i*1.206, j*6.715, .081, .081, 37.15, 38.29)
            for j in SIDES:
                slab(grove, s*4.565, 4.277*j, .47, .108, 119, 185.9)
    for x in (-15., 0., 15.):
        slab(grove, x, 0, 1.836, 3.706, 37.32, lower-.574)
    stations = (-252, 252)
    repeat(tower, [placement((0, y, 0)) for y in stations])
    # One stay anchorage on every upper-chord node in all three planes.
    wires = [((x, y+k*(28+i*14), top+.15), (x*.297, y+k*(4.11 if x else 3.76), 121.1+4.148*i))
             for y in stations for k in SIDES for x in (-15., 0., 15.) for i in range(16)]
    stay_fan("天兴洲", wires, web)
    return group.finish()



def gutian_columns(group, top, web):
    """Four 1.6 m square chords with 2.5 m clear space in each direction."""
    foot = group.part("塔墩", "paleGranite")
    chord = group.part("塔柱", "riverAzure")
    band = group.part("挑檐", "tvSteel")
    cap = group.part("塔冠", "riverAzure")
    recess = group.part("拱龛", "tvGlass")
    for k in SIDES:
        x = 21*k
        taper(foot, [(0, x, 11.18, 11.2, 1.35), (2.4, x, 11.18, 11.2, 1.35),
                     (2.6, x, 7.22, 7.94, .41), (top-4.2, x, 7.22, 7.94, .41),
                     (top-3.22, x, 9.13, 9.13, .57), (top-2.98, x, 9.13, 9.13, .57)])
        slab(chord, x, 0, 8.42, 8.77, top-3.01, top+.52)
        for a in SIDES:
            for b in SIDES:
                slab(chord, x+a*2.05, b*2.05, 1.6, 1.6, top+.46, top+38.15)
        for h in (1., 28., 36.63):
            taper(cap, [(top+h-.75, x, 5.86, 5.86, .11),
                        (top+h-.06, x, 7.66, 7.66, .14),
                        (top+h+.28, x, 7.66, 7.66, .14)])
            slab(band, x, 0, 7.69, 7.69, top+h-.09, top+h+.046)
            if not web:
                slab(cap, x, 0, 6.41, 6.41, top+h+.17, top+h+.69)
        # Hipped metal sheathing below and above the arched saddle housing.
        for base, high, small in ((36.88, 40.9, 5.36), (48.17, 53.43, 2.48)):
            taper(cap, [(top+base, x, 7.08, 7.08, .084),
                        (top+high, x, small, small, .084)])
            if not web:
                for i in range(1, 10):
                    w = 7.08+(small-7.08)*i/10+.1
                    z = top+base+(high-base)*i/10
                    slab(band, x, 0, w, w, z-.03, z+.032)
        slab(cap, x, 0, 5.43, 5.43, top+40.81, top+48.2)
        slab(band, x, 0, 6.08, 6.08, top+47.18, top+47.36)
        taper(cap, [(top+47.3, x, 6., 6., .15), (top+47.86, x, 7.65, 7.65, .15),
                    (top+48.2, x, 7.65, 7.65, .15)])
        slab(cap, x, 0, 2.71, 2.71, top+53.41, top+53.77)
        cap.cylinder(x, 0, top+53.73, top+55.78, .081 if not web else .125, 8)
        for sign in SIDES:
            for cy in SIDES:
                slab(cap, x+2.31*sign, cy*2.31, 1.125, 1.125, top+40.78, top+47.28)
                if not web:
                    for z in (41.1, 42.67, 45.81, 47.04):
                        slab(cap, x+2.31*sign, cy*2.31, 1.45, 1.45, top+z, top+z+.168)
            y = sign*2.738
            # An inset blind arch frames each main cable saddle.
            slab(recess, x, y, 2.43, .089, top+40.77, top+43.67)
            pts = [(x+1.22*cos(pi*i/12), y, top+43.64+1.22*sin(pi*i/12)) for i in range(13)]
            for a, b in zip(pts, pts[1:]):
                cap.beam(a, b, .25, .14)
                slab(recess, (a[0]+b[0])*.5, y, a[0]-b[0]+.001, .085, top+43.637,
                     (a[2]+b[2])*.5)
            if not web:
                for offset in (-1.22, 1.22):
                    slab(cap, x+offset, y, .14, .25, top+40.68, top+43.66)
    slab(foot, 0, 0, 38.11, 7.2, top-6.31, top-3.24)
    slab(band, 0, 0, 40.43, 4.62, top-3.3, top-2.91)

    brace = Part("古田 · 格构塔缀条", "riverAzure")
    for k in SIDES:
        for a in SIDES:
            x = k*21.
            for b in SIDES:
                brace.beam((x+b*1.385, a*1.95, 0), (x-b*1.385, a*1.95, 2.77), .26, .22)
                brace.beam((x+a*1.95, b*1.385, 0), (x+a*1.95, -b*1.385, 2.77), .26, .22)
    brace.instance([placement((0, y, top+1.1+i*2.72)) for y in (-126, 126) for i in range(13)])


def gutian_gate(group, top, web):
    """Open spandrels, a curved bottom chord and the framed gold name board."""
    arch = group.part("拱形横梁", "riverAzure")
    rail = group.part("塔顶连廊", "riverAzure")
    trim = group.part("额枋与塔顶栏杆", "tvSteel")
    board = group.part("桥名匾", "riverAzure")

    def lower(x):
        return top+35.92-5.98*(x/18.34)**2

    def railing(x):
        return top+43.12+2.05*(x/18.34)**2

    for sign in SIDES:
        y = sign*1.57
        p = [(-18.51+i*37.02/36, y) for i in range(37)]
        for (u, _), (v, _) in zip(p, p[1:]):
            arch.beam((u, y, lower(u)), (v, y, lower(v)), .772, .724)
        slab(arch, 0, y, 37.67, .82, top+39.42, top+40.09)
        for k in SIDES:
            for i in range(1, 6):
                x = k*i*3.67
                slab(arch, x, y, .51, .501, lower(x), top+39.78)
                if i > 1:
                    u = x-3.67*k
                    arch.beam((x if i >= 4 else u, y, top+39.68),
                              (u if i >= 4 else x, y, lower(u if i >= 4 else x)), .51, .38)
        slab(rail, 0, y, 37.38, .159, top+40.48, top+40.62)
        for i in range(-5, 6):
            u, v = i*3.29, (i+1)*3.29
            slab(rail, u, y, .197, .198, top+40., railing(u)+.26)
            if i < 5:
                rail.beam((u, y, railing(u)), (v, y, railing(v)), .173)
                if not web:
                    rail.beam((u, y, top+40.44), (v, y, railing(v)-.15), .096)
                    rail.beam((v, y, top+40.44), (u, y, railing(u)-.15), .096)
        if not web:
            for k in SIDES:
                for i in range(2, 6):
                    x = k*i*3.67
                    slab(arch, x, 0, .321, 3.82, lower(x)-.08, lower(x)+.59)
            for h in (40.37, 40.91):
                slab(trim, 0, y, 38.1, .11, top+h, top+h+.08)
            for j in range(-8, 9):
                slab(board, j*.455, sign*2.008, .184, .24, top+36.11, top+39.67)
            # The quatrefoil above the lettering has a small shield at its centre.
            for j in range(4):
                x, z = .555*cos(j*pi/2), top+41.73+.555*sin(j*pi/2)
                arch.box((x, sign*(1.86+j*.012), z), (1.027, .338, 1.027), pi/18)
            arch.beam((0, sign*1.95, top+41.73), (0, sign*2.21, top+41.73), 1.11, 1.11)
            for k in SIDES:
                rail.beam((k*16.45, y, railing(16.45)), (k*18.64, y, railing(18.64)), .173)
        slab(board, 0, sign*2.10, 6.33, .28, top+36.58, top+39.21)
    slab(arch, 0, 0, 37.67, 3.56, top+39.58, top+40.02)
    slab(board, 0, 0, 7.48, 3.93, top+35.95, top+39.72)
    face = Part("古田桥 · 鎏金桥名", "plaqueGold", local_frame="micro")
    raised_inscription(face, "桥田古", 0, -2.315, top+37.94, 1.88, .00206, .088, face_only=web)
    face.instance([placement((0, y, 0), angle) for y in (-126, 126) for angle in (0, pi)])



@register("gutian", "古田桥 · 江汉六桥双塔自锚式悬索桥",
          tower_pair((-.300, -.005, .1181), (.3279, -.002, .0669), 252, 74.61),
          (.9, -1, .315),
          (("tower", "格构塔 · 主缆与四肢塔柱", (0, -126, 39.), (.421, -1, .126), 143.5),
           ("gate", "门架 · 蓝色拱梁与桥名", (0, -126, 60.27), (.118, -1, -.14), 58.7)))
def gutian(web=False):
    group = Assembly("古田桥")
    top = 20.85
    road(group, -341, 341, 41., top, 4, web, edge="riverAzure", foot=4.66,
         lamps=28., lamp_x=15.97, median=1.46, lane=3.55)
    girder(group, -236, 236, 19.79, top, 3., web, pitch=3.5, colour="riverAzure")
    pier_set("古田 · 引桥墩", [-338.5, -293, 293, 338.5], 28.4, top-3.02, 14.)
    pier_set("古田 · 锚墩", [-236, 236], 35.6, top-3.02, 20.77, 6.42)
    concrete = group.part("锚跨箱梁", "paleGranite")
    steel = group.part("锚固与检修道", "riverAzure")
    for sign in SIDES:
        taper(concrete, [(top-3.05, 0, 27.24, 105, .24), (top-.92, 0, 38.68, 105, .247),
                         (top-.437, 0, 40.76, 105, .25)], sign*288.5)
        for k in SIDES:
            x, y = sign*20.16, 236*k
            slab(steel, x, y, 3.92, 12.82, top-3.15, top+.49)
            slab(steel, x, y, 2.48, 9.22, top+.422, top+1.43)
            slab(steel, x, y, 1.68, 6.24, top+1.39, top+2.48)
            if not web:
                slab(steel, sign*22.21, k*126, 8.76, 12.32, top+.44, top+.67)
                slab(steel, sign*26.54, k*126, .128, 12.32, top+.6, top+1.738)
    portal = Assembly("古田桥 · 主塔")
    gutian_columns(portal, top, web)
    gutian_gate(portal, top, web)
    repeat(portal, [placement((0, y, 0)) for y in (-126, 126)])

    def main(y):
        if abs(y) <= 126:
            return top+4.3+42*(y/126)**2
        u = (abs(y)-126)/110
        return top+46.3-45.6*u-21.2*u*(1-u)

    # 35 central stations and 13 in each side span. At each of the 61
    # stations there is a pair of hangers under each of the two cables.
    stations = [i*7 for i in range(-31, 32) if abs(i) != 18]
    main_cable = group.part("主缆 · 矢跨比 1/6", "riverAzure")
    inspection = group.part("主缆扶手", "tvSteel")
    hanger = Part("古田 · 双支吊索", "tvWhite", smooth_angle=55)
    hanger.cylinder(0, 0, 0., 1., .155 if web else .084, 5 if web else 8)
    hangers, clips = [], []
    for k in SIDES:
        ys = [*range(-236, -126, 5), *(3.5*i for i in range(-36, 37)), *range(131, 237, 5)]
        path = [(k*21., y, main(y)) for y in ys]
        tube(main_cable, path, .417 if web else .291, 7 if web else 14)
        if not web:
            for shift in (-.338, .338):
                tube(inspection, [(x+shift, y, z+1.31) for x, y, z in path], .047, 6)
        for y in stations:
            z = main(y)
            for off in (-.273, .273):
                hangers.append(segment((k*20., y+off, top-.81), (k*21., y+off, z)))
            clips.append(placement((k*21., y, z)))
    hanger.instance(hangers)
    collar = Part("古田 · 索夹", "riverAzure")
    slab(collar, 0, 0, .728, 1.026, -.667, .398)
    if not web:
        for x in (-.338, .338):
            slab(collar, x, 0, .072, .09, .16, 1.343)
    collar.instance(clips)
    return group.finish()



def yuehu_road(top, web):
    """Slip-formed walkways on both sides of each of the separate viaducts."""
    deck = Assembly("月湖桥 · 双幅")
    roadbed = deck.part("行车道", "deck")
    kerb = deck.part("隔离墩", "granite")
    edge = deck.part("栏杆", "tvWhite")
    stripe = deck.part("边线", "enamelWhite")
    slab(roadbed, 0, -4., 23.50, 500, top-.42, top)
    base, cap = (.011, .032) if web else (-.004, .012)
    for s in SIDES:
        slab(kerb, s*9.92, -4., 3.66, 500, top-.04, top+.23)
        slab(edge, s*8.11, -4., .306, 500, top+.187, top+.85)
        slab(stripe, s*7.38, -4., .16, 500, top+base, top+cap)
        slab(edge, s*11.63, -4., .235, 500, top+.2, top+(1.27 if web else .51))
        if not web:
            for z in (.738, 1.29):
                slab(edge, s*11.63, -4., .134, 500, top+z, top+z+.112)
    centers = (-14.72, 14.72)
    repeat(deck, [placement((x, 0, 0)) for x in centers])
    dash = Part("月湖 · 直行导向线", "enamelWhite")
    for x in (-3.69, 0, 3.69):
        slab(dash, x, 0, .136 if not web else .21, 3.65, base, cap)
    dash.instance([placement((x, i*9.-4., top)) for x in centers for i in range(-27, 28)])
    if not web:
        post = Part("月湖 · 护栏柱", "tvSteel")
        for k in SIDES:
            for j in range(5):
                slab(post, k*11.63, 2*j+1, .095, .123, .43, 1.35)
        post.instance([placement((x, i*10.-254., top)) for x in centers for i in range(50)])
    lamp = Part("月湖 · 路灯", "bridgeSteel")
    for k in SIDES:
        lamp.cylinder(k*8.1, 0, .27, 8.94, .107 if web else .081, 6)
        lamp.beam((k*8.1, 0, 8.82), (k*5.76, 0, 9.93), .122)
        lamp.beam((k*5.79, 0, 9.92), (k*4.86, 0, 10.1), .316, .141)
        if not web:
            lamp.cylinder(k*8.1, 0, .78, 2.1, .189, 10)
            lamp.beam((k*8.1, 0, 5.03), (k*9.46, 0, 5.62), .157)
    lamp.instance([placement((x, i*28., top)) for x in centers for i in range(-8, 9) if abs(i) != 4])


def yuehu_deck(k, top, web):
    """The southern PC bridge and northern composite bridge have different side spans."""
    x = k*14.72
    label = "月湖 · 汉阳原桥" if k == -1 else "月湖 · 汉口新桥"
    deck = Assembly(label)
    concrete = deck.part("引桥箱梁", "paleGranite")
    # Opposite-bank landings continue to the same end sections on both viaducts.
    length = 370 if k < 0 else 362
    at = -254+length/2 if k < 0 else 246-length/2
    bank, run = (181., 130.) if k < 0 else (-185., 138.)
    taper(concrete, [(top-2.42, 0, 13.26, run, .52), (top-.91, 0, 18.71, run, .32),
                     (top-.405, 0, 23.48, run, .17)], bank)
    if k < 0:
        taper(concrete, [(top-2.42, 0, 16.58, length, .54), (top-.86, 0, 21.47, length, .32),
                         (top-.405, 0, 23.48, length, .17)], at)
        stations = (-251.62, -225.4, -191.4, 116., 148.5, 181., 213.5, 243.64)
    else:
        steel = deck.part("钢混结合梁", "bridgeSteel")
        slab(steel, 0, at, 22.31, length, top-.946, top-.405)
        for i in (-1, 0, 1):
            slab(steel, 8.66*i, at, .59, length, top-2.42, top-.91)
            slab(steel, 8.66*i, at, 1.97, length, top-2.42, top-2.19)
        if not web:
            rib = Part(label + " · 横隔板", "bridgeSteel")
            slab(rib, 0, 0, 19.24, .279, top-2.23, top-.9)
            rib.instance([placement((x, -116.+i*4., 0)) for i in range(91)])
        stations = (-251.62, -219.5, -185., -150.5, -116., 186., 226., 243.64)
    repeat(deck, [placement((x, 0, 0))])
    pier = Part(label + " · 边墩", "granite")
    for side in SIDES:
        taper(pier, [(0, side*4.32, 3.77, 5.61, .85), (1.91, side*4.32, 3.77, 5.61, .85),
                     (1.94, side*4.32, 3.19, 4.55, .66),
                     (top-6.41, side*4.32, 3.19, 4.55, .66),
                     (top-4.26, side*4.32, 5.83, 4.96, .58)])
    slab(pier, 0, 0, 17.89, 5.12, top-4.3, top-2.40)
    pier.instance([placement((x, y, 0)) for y in stations])


@register("yuehu", "月湖桥 · 江汉四桥并列独塔双索面斜拉桥",
          tower_pair((-.0044, -.3937, .0749), (-.0026, .0786, .1219), 232, 112.5),
          (.594, -1, .411),
          (("tower", "汉阳岸 · 原桥 A 形塔", (-14.72, -116, 57.), (.37, -1., .181), 199.7),
           ("name", "汉口岸 · 新桥塔冠与分索", (14.72, 116, 95.), (-.066, 1, .144), 68.5)))
def yuehu(web=False):
    top = 24.25
    yuehu_road(top, web)
    wires = []
    # Positive Y faces Hankou. The new bridge sits downstream, to the east.
    for k in SIDES:
        x, y = k*14.72, k*116.
        h = 110.5 if k < 0 else 114.5
        yuehu_deck(k, top, web)
        frame = Assembly("月湖桥 · 主塔")
        footing(frame, 13.89, 13.46, 3.5)
        upright = frame.part("塔柱", "tvWhite")
        collar = frame.part("横梁与塔座", "paleGranite")
        accent = frame.part("防撞警示带", "jhRed")
        taper(accent, [(.71, 0, 27.91, 13.58, 4.), (3.36, 0, 27.91, 13.58, 4.)])
        slab(collar, 0, 0, 25.18, 7.86, top-6.68, top-2.66)
        slab(collar, 0, 0, 18.77, 4.68, top-2.69, top-2.39)
        slab(upright, 0, 0, 4.46, 5.974, h-19.2, h-.04)
        for s in SIDES:
            taper(upright, [(3.43, s*8.81, 5.37, 8.61, .43),
                            (top-5.91, s*13.23, 4.54, 7.96, .34),
                            (top+.13, s*13.37, 3.58, 7.58, .28),
                            (h-19.2, s*3.20, 3.54, 6.42, .237),
                            (h, s*1.74, 2.27, 6., .189)])
            if not web:
                slab(collar, s*7.32, 0, 1.93, 3.89, top-2.69, top-2.393)
                for v in SIDES:
                    # Narrow longitudinal returns along the faces and the underside of the A.
                    upright.beam((s*12.16, v*3.71, top+.33),
                                 (s*2.09, v*3.17, h-19.1), .241, .212)
            for i in range(26):
                t = i/25
                z = top+37.18+(h-top-42.04)*t
                ratio = min(1., (z-top)/(h-19.2-top))
                cx = 13.37-10.17*ratio-1.46*max(0., (z-h+19.2)/19.2)
                for direction in SIDES:
                    length = (13.28+(119.5 if k < 0 else 111.5)*t) if k == direction else 23.5+201.*t
                    wires.append(((x+s*11.37, y+direction*length, top+.126),
                                  (x+s*cx, y+direction*(3.72-.59*ratio), z)))
        repeat(frame, [placement((x, y, 0))])
        name = Part("月湖 · 竖题", "jhRed", local_frame="micro")
        raised_inscription(name, "月湖桥", 0, -3.067, h-11.22, 3.98, .00332, .081,
                           vertical=True, face_only=web)
        name.instance([placement((x, y, 0), a) for a in (0, pi)])
    stay_fan("月湖", wires, web)
