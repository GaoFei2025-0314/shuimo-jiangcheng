"""武汉纺织大学南湖校区图书馆 · 南侧主入口，单位米。

Use the drum and south bow to register the unedited Tripo study. The scan
fuses the west court and carries trees into the south stair. Reopen both
flanks according to the plan. The library's east photos show five glazed drum
courses between two four-storey wings, with a crown of narrower lights.
The obscured north windows follow the pitch in the court.
"""

from math import asin, cos, pi, sin, tau

from civic import _opening, _section, _stairs, _wall
from gardens import Assembly, slab
from industrial import copies, ground
from mesh import placement
from tower import raised_inscription

REFERENCE = (92.4, -90, (11.088, -19.518, -1.137))
DIRECTION = (.59, -1, .267)
DETAILS = (
    ("bow", "南门 · 弧形窗带与雨篷", (0, -28.292, 10.766), (.176, -1, .092), 42.733),
    ("drum", "东庭 · 竖题与圆形阅览厅", (18.434, -1.972, 13.551), (1, .312, .095), 53.227),
    ("crown", "采光窗 · 圆厅与两翼屋面", (-5.94, .451, 17.991), (-.641, -.33, .931), 84.13),
)
SUN = (-.667, .713, -.924)
EXPOSURE = -.196
BACKDROP = (.724, .725, .69, 1)

SIDES = (-1, 1)
APRON = .684
FLOORS = (.675, 5.351, 9.616, 13.881, 18.146)
HEIGHT = 18.871
SIDE = 27.611
COURT = 11.652
FRONT = -27.631
BACK = 26.592
SOUTH_SETBACK = -21.842
BAY = 4.292
TOWER = 27.481
HALF = 4.174
DRUM = 15.493
PITCH = 4.188
CROWN = APRON+5*PITCH
BOW = 34.436
TIP = -33.342


def corners(web):
    """One corner stair with two external slots, linked at all four corners."""
    kit = Assembly("角楼 · 楼梯间")
    stone = kit.part("墙面石材", "tvWhite")
    seam = kit.part("浅褐色腰线", "jhGranite")
    glass = kit.part("竖向采光窗", "jhWindow")
    footing = kit.part("花岗岩勒脚", "deck")
    rails = kit.part("栏杆与金属窗框", "paleGranite")
    joint = kit.part("石材分缝", "granite")
    top = 19.921
    slab(stone, -.147, .147, 2*HALF-.294, 2*HALF-.294, .052, top-.352)
    slab(footing, 0, 0, 2*HALF+.088, 2*HALF+.088, .036, 1.143)
    slab(stone, 0, 0, 2*HALF-.007, 2*HALF-.007, top-.774, top)
    slab(footing, 0, 0, 2*HALF-.651, 2*HALF-.651, top-.037, top+.034)
    for side in (0, 1):
        def face(part, u, v, width, depth, z0, z1):
            y = v-HALF
            x = u if not side else -u
            pt = (-y, x) if side else (x, y)
            part.box((*pt, (z0+z1)/2), (width, depth, z1-z0), side*pi/2)
        face(stone, .921, .177, 2*HALF-1.842, .355, 1.041, top-.71)
        # Return the trim just short of the stone corner.
        face(seam, -3.856, .204, .572, .406, 1.07, top-.559)
        face(glass, -3.001, .231, 1.423, .172, 1.092, top-.761)
        for i, z in enumerate(FLOORS[1:]):
            face(seam, 0, .121, 2*HALF+.063, .32, z-.284, z+.126)
            face(seam, -2.982, .152, 1.393, .265, z-.629, z+.27)
            if not web:
                base = FLOORS[i]+.401
                face(joint, .919, -.011, 2*HALF-1.825, .046, z-2.164, z-2.135)
                for u in (-3.57, -2.957, -2.362):
                    face(rails, u, .134, .055, .105, base, z-.543)
                face(rails, -2.965, .111, 1.322, .109, z-1.377, z-1.319)
                for j in range(11):
                    face(rails, -3.539+j*.112, .052, .019, .052, base-.373, base+.606)
                face(rails, -2.968, .042, 1.341, .065, base+.558, base+.641)
        if not web:
            face(seam, -2.953, .143, 1.537, .312, 18.271, 19.252)
            face(joint, .914, -.007, 6.519, .049, 18.814, 18.841)
    copies(kit, [placement((x*TOWER, y*TOWER, 0), k*pi/2)
                 for k, (x, y) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1)))])


def reading_windows(web, poses):
    """The recessed side sash has a deeper sill and taller first light."""
    for ground_floor, positions in enumerate(poses):
        kit = Assembly("阅览室 · " + ("首层窗" if ground_floor else "标准层窗"))
        glass = kit.part("玻璃", "tvGlass")
        frame = kit.part("铝合金窗格", "bridgeSteel")
        wall = kit.part("石板墙", "tvWhite")
        sill = kit.part("石材窗台", "paleGranite")
        joint = kit.part("板缝", "granite")
        stop = FLOORS[1]-FLOORS[0] if ground_floor else FLOORS[2]-FLOORS[1]
        low = .492 if ground_floor else 1.012
        high = stop-.794
        width = 2.161
        if web:
            slab(glass, 0, -.039, width, .149, low, high)
        else:
            _wall(wall, (0, 0, 0), BAY, 0, stop, .434, [_opening(0, width, low, high)])
            slab(glass, 0, .216, width+.087, .126, low-.041, high+.039)
            slab(sill, 0, .034, width+.294, .439, low-.167, low+.028)
            slab(frame, 0, .161, width+.046, .099, high-.17, high+.023)
            for x in (-width/2, 0, width/2):
                slab(frame, x, .104, .07, .123, low-.016, high+.061)
            frame.box((0, .107, high-.675), (width+.032, .183, .074))
            if ground_floor:
                frame.box((0, .092, low+.261), (width+.05, .12, .061))
            joint.box((0, .003, stop-.084), (BAY-.019, .047, .029))
            joint.box((BAY/2-.017, -.003, stop/2), (.026, .029, stop-.015))
        copies(kit, positions)


def wings(site, web):
    body = site.part("南北两翼 · 墙体", "tvWhite")
    belt = site.part("南北两翼 · 板缝", "granite")
    roof = site.part("南北两翼 · 屋面", "deck")
    base = site.part("灰色石材墙脚", "tvSteel")
    trim = site.part("窗间墙 · 楼板端头", "paleGranite")
    poses = [[], []]
    inset = 0 if web else .348

    def column(x, y, a, count=4, width=1):
        for i in range(count):
            poses[int(i==0)].append(placement((x, y, FLOORS[i]), a, (width, 1, 1)))

    for q in SIDES:
        # The inner jamb of the last window meets the circular hall. The
        # other end is solid and carries the vertical title on the southeast.
        inner = q*COURT
        outer = SOUTH_SETBACK if q<0 else BACK
        back = outer-(inset if q>0 else 0)
        depth = abs(back)-COURT-inset
        slab(body, 0, inner+q*(depth/2+inset), 2*SIDE, depth, .052, HEIGHT)
        slab(base, 0, (inner+outer)/2, 2*SIDE+.127, abs(outer-inner)+.153, .039, .919)
        slab(roof, 0, (inner+outer)/2, 2*SIDE-.769, abs(outer-inner)-.773, HEIGHT-.088, HEIGHT+.038)
        if not web:
            slab(body, 0, inner+q*.28, 2*SIDE-.035, .544, FLOORS[-1]-.019, HEIGHT-.013)
            slab(body, 0, inner+q*.206, 2*(SIDE-4*BAY)+.04, .451, .812, HEIGHT-.317)
        for s in SIDES:
            for i in range(4):
                column(s*(SIDE-.032-(i+.5)*BAY), inner, pi if q<0 else 0)
            if not web:
                for h in range(8):
                    z = 2.909+h*2.117
                    belt.box((s*SIDE, (outer+inner)/2, z), (.064, abs(outer-inner)-.096, .032))
                for i in range(4):
                    trim.box((s*(SIDE-.019), inner+q*.35, FLOORS[i+1]-.129), (.088, .663, .059))
                for i in range(6):
                    roof.box((s*(11.42+i*2.314), (inner+outer)/2, HEIGHT+.057),
                             (.081, abs(outer-inner)-.922, .056))
    # The north bar is set back between the two corner stairs.
    pitch = (TOWER-HALF+.04)/6
    for i in range(-6, 6):
        column((i+.5)*pitch, BACK, pi, width=pitch/BAY)
    if not web:
        slab(body, 0, BACK-.208, 2*SIDE-.068, .438, FLOORS[-1]-.022, HEIGHT-.017)
    # Two lower terraces on the front let light through the fourth-floor
    # loggias. Only their narrow upper lintels span the open return.
    for s in SIDES:
        x = s*(TOWER-HALF-1.5*BAY+.064)
        slab(body, x, (FRONT+SOUTH_SETBACK+inset+.175)/2, 3*BAY, SOUTH_SETBACK+.175-FRONT-inset,
             .048, 14.556)
        slab(base, x, (FRONT+SOUTH_SETBACK)/2, 3*BAY+.106, SOUTH_SETBACK-FRONT+.185, .041, .989)
        slab(roof, x, (FRONT+SOUTH_SETBACK)/2, 3*BAY-.517, SOUTH_SETBACK-FRONT-.512, 14.462, 14.591)
        slab(body, x, FRONT+.29, 3*BAY-.036, .642, 13.852, 14.806)
        slab(body, x, FRONT+.328, 3*BAY+.204, .813, 16.834, 17.743)
        for i in range(-1, 2):
            column(x+i*BAY, FRONT, 0, 3)
            if not web:
                slab(trim, x+i*BAY, SOUTH_SETBACK-.069, 2.523, .236, 14.659, 17.882)
                slab(roof, x+i*BAY, SOUTH_SETBACK-.163, 2.271, .136, 14.809, 17.748)
        for u in (-1, 1):
            slab(body, x+u*(1.5*BAY-.151), (SOUTH_SETBACK+FRONT)/2, .467,
                 SOUTH_SETBACK-FRONT+.235, 14.422, 17.741)
    reading_windows(web, poses)
    corners(web)


def drum(site, web):
    """Five courses of curtain glazing. The top storey has triple the pitch
    count, separated from the curtain wall by a continuous white spandrel.
    """
    wall = site.part("圆厅 · 石材梁", "tvWhite")
    panes = site.part("圆厅 · 玻璃幕墙", "wtGlass")
    base = site.part("圆厅 · 底槛", "paleGranite")
    cap = site.part("圆厅 · 屋面", "deck")
    n = 18
    half = pi/n
    chord = DRUM*cos(half)
    span = 2*DRUM*sin(half)
    vertices = [(DRUM*cos((2*i-1)*half), DRUM*sin((2*i-1)*half)) for i in range(n)]
    panes.prism(vertices, APRON-.155, CROWN+.143)
    base.cylinder(0, 0, .049, APRON+.088, DRUM+.062, 36)
    beam = Assembly("圆厅 · 弦梁")
    slab(beam.part("层间白石", "tvWhite"), 0, .018, span+.156, .624, -.29, .329)
    if not web:
        beam.part("腰线", "granite").box((0, -.306, -.067), (span+.105, .062, .049))
        beam.part("下眉", "paleGranite").box((0, -.232, -.277), (span+.163, .173, .099))
    bay = Assembly("圆厅 · 分格")
    panel = bay.part("铝合金压条", "bridgeSteel")
    if not web:
        for i in range(-2, 3):
            slab(panel, i*span/5, -.014, .048, .134, .064, PITCH-.143)
        for z in (1.26, 2.683, 3.492):
            panel.box((0, -.048, z), (span+.024, .122, .059))
    lights, beams = [], []
    for side in (0, pi):
        for j in range(-2, 3):
            a = side+2*j*half
            x, y = chord*cos(a), chord*sin(a)
            for k in range(5):
                beams.append(placement((x, y, APRON+(k+1)*PITCH), a+pi/2))
                if k or j or side:
                    lights.append(placement((x, y, APRON+k*PITCH), a+pi/2))
        for j in range(3, 7):
            a = side+2*j*half
            pose = placement((chord*cos(a), chord*sin(a), CROWN-PITCH), a+pi/2)
            lights.append(pose)
            beams.append(placement((chord*cos(a), chord*sin(a), CROWN), a+pi/2))
            if j>3:
                b = a-half
                wall.box((DRUM*cos(b), DRUM*sin(b), CROWN-1.722), (.683, .636, 4.113), b)
    copies(beam, beams)
    if not web:
        copies(bay, lights)
    pier = Assembly("圆厅 · 石柱")
    slab(pier.part("方柱", "tvWhite"), 0, .063, .673, .696, .129, CROWN+.684)
    slab(pier.part("深色柱础", "granite"), 0, .018, .962, .94, .081, APRON+.434)
    if not web:
        plinth = pier.part("石压顶", "paleGranite")
        slab(plinth, 0, .072, .824, .828, APRON+.319, APRON+.912)
        for i in range(1, 5):
            slab(plinth, 0, .071, .816, .827, APRON+i*PITCH-.32, APRON+i*PITCH-.124)
    copies(pier, [placement((DRUM*cos(a), DRUM*sin(a), 0), a+pi/2) for side in (0, pi)
                  for j in range(-3, 3) for a in (side+(2*j+1)*half,)])
    # The staircase housing visible from above projects into the west court.
    slab(wall, -12.514, -.167, 9.254, 7.118, .073, CROWN+.571)
    slab(cap, -12.551, -.167, 9.051, 6.641, CROWN+.477, CROWN+.593)
    if not web:
        glass = site.part("西梯 · 窄窗", "deepGlass")
        for i in range(5):
            slab(glass, -17.15, -.167, .236, 3.695, 1.704+i*PITCH, 4.326+i*PITCH)
            for j in range(-2, 3):
                slab(base, -17.253, -.167+j*.901, .177, .083, 1.646+i*PITCH, 4.468+i*PITCH)
    crown(site, web, wall, cap)
    eastern_door(site, web, chord)


def crown(site, web, wall, cap):
    soffit = CROWN+.853
    head = CROWN+3.713
    count = 54
    radius = DRUM+.192
    # Leave the reveals deep enough for the exposed sky lights to read in
    # silhouette. The continuous inner glazing also carries the slender bars.
    glass = site.part("圆厅 · 高侧窗", "tvGlass")
    glass.cylinder(0, 0, soffit-.172, head+.131, radius-.161, count)
    wall.cylinder(0, 0, CROWN-.213, soffit, radius, count)
    wall.cylinder(0, 0, head, head+.524, radius+.043, count)
    cap.cylinder(0, 0, head+.434, head+.566, radius-.311, count)
    trim = site.part("圆厅 · 滴水与窗台", "paleGranite")
    if not web:
        trim.cylinder(0, 0, CROWN+.358, CROWN+.534, radius+.041, count*2)
        trim.cylinder(0, 0, head+.412, head+.562, radius+.131, count*2)
    ribbon = Assembly("采光带 · 白肋")
    slab(ribbon.part("窗间柱", "tvWhite"), 0, .082, .821, .251, soffit-.065, head+.119)
    if not web:
        frame = ribbon.part("细格", "bridgeSteel")
        for x in (-.451, .451):
            slab(frame, x, .152, .061, .128, soffit-.029, head+.027)
        frame.box((0, .142, head-.628), (1.764, .141, .07))
        for dz in (.204, .421, .625):
            frame.box((0, .084, soffit+dz), (1.843, .074, .04))
    copies(ribbon, [placement((radius*cos(a), radius*sin(a), 0), a+pi/2)
                    for i in range(count) for a in ((i+.5)*tau/count,)])
    # The west roof enclosure has a small step at its northeast corner.
    outline = [(-14.048, -3.132), (-3.515, -3.132), (-3.515, 8.262), (-8.573, 8.262),
               (-8.573, 2.647), (-14.048, 2.647)]
    top = head+.566
    wall.prism(outline, top-.176, top+.908)
    cap.prism([(x*.976-.191, y*.96+.154) for x, y in outline], top+.811, top+.926)
    if not web:
        drain = site.part("屋面 · 排水接缝", "granite")
        for i in range(12):
            a = i*tau/12+.058
            drain.beam((1.077*cos(a), 1.077*sin(a), top+.013),
                       (15.211*cos(a), 15.211*sin(a), top+.014), .038, .039)


def eastern_door(site, web, chord):
    panels = site.part("东门 · 双扇玻璃门", "deepGlass")
    frame = site.part("东门 · 门框", "bridgeSteel")
    slab(panels, chord+.074, 0, .248, 5.238, APRON-.051, APRON+2.785)
    slab(frame, chord+.242, 0, .578, 5.521, APRON+2.766, APRON+2.911)
    if not web:
        for i in range(-3, 4):
            slab(frame, chord+.184, i*.825, .143, .062, APRON-.058, APRON+3.906)
        for z in (.308, 2.164):
            frame.box((chord+.211, 0, APRON+z), (.119, 4.918, .076))
        for s in SIDES:
            slab(frame, chord+.276, s*.117, .157, .054, APRON+.751, APRON+1.44)


def arc(radius, tip, span, count):
    alpha = asin(span/radius)
    return [(radius*sin(a), tip+radius*(1-cos(a))) for i in range(count+1)
            for a in ((2*i/count-1)*alpha,)]


def fan(site, web):
    """A shallow bow window over the porch and a tighter, recessed curve
    behind the rectangular frame on the two upper floors.
    """
    shell = site.part("南入口 · 弧形雨篷", "tvWhite")
    pane = site.part("南入口 · 蓝玻璃", "deepGlass")
    stone = site.part("南入口 · 淡石线脚", "paleGranite")
    rail = site.part("弧窗 · 水平板缝", "granite")
    half_span = 17.739
    upper = arc(13.513, -27.323, 7.633, 12 if web else 40)

    def bow(part, path, y, low, high):
        part.prism([(path[0][0], y), *path, (path[-1][0], y)], low, high)

    # Project each concentric band to the same angle so its end returns
    # follow the setback of the glass and the overhang of the stone.
    def lower(part, y, low, high, inset=0):
        r = BOW - inset
        bow(part, arc(r, TIP+inset, half_span*r/BOW, 16 if web else 56), y, low, high)

    glazing = .173
    lower(shell, -26.371, 4.426, 6.114)
    lower(pane, -26.463, 6.058, 8.581, glazing)
    lower(shell, -26.293, 8.557, 10.869, -.016)
    lower(stone, -26.255, 10.833, 10.971, -.063)
    lower(rail, -26.243, 10.943, 10.992, .253)
    if not web:
        lower(rail, -26.633, 5.33, 5.357, -.024)
        lower(rail, -26.572, 9.766, 9.801, -.048)
        lower(stone, -26.541, 4.427, 4.557, -.048)
    # The open upper jambs extend back to the slab over the recessed doors.
    for s in SIDES:
        slab(shell, s*10.661, (FRONT+SOUTH_SETBACK)/2, 2.318, SOUTH_SETBACK-FRONT+.201,
             10.726, HEIGHT+.369)
        slab(stone, s*8.539, -24.592, 2.786, 5.845, 13.248, 13.492)
        slab(shell, s*12.413, -26.776, 1.076, 1.877, .045, 4.628)
    slab(shell, 0, FRONT+.395, 19.193, 1.057, 15.773, HEIGHT+.341)
    slab(pane, 0, FRONT-.111, 18.697, .241, 16.16, 17.364)
    slab(shell, 0, -24.373, 21.01, 5.967, 17.97, HEIGHT+.362)
    slab(rail, 0, -24.607, 22.538, 5.255, HEIGHT+.326, HEIGHT+.401)
    slab(shell, 0, -24.167, 21.511, 5.218, 10.457, 11.028)
    bow(pane, upper, -21.584, 10.793, 18.046)
    if not web:
        for z in (16.081, 17.521):
            rail.box((0, FRONT-.132, z), (19.013, .089, .052))
        for i in range(-7, 8):
            slab(rail, i*1.232, FRONT-.224, .052, .064, 16.141, 17.394)
        for s in SIDES:
            for i in range(4):
                stone.box((s*(9.927+i*.443), FRONT-.083, 15.764), (.047, .092, 2.871))
        for x in (-10.755, -8.518, 8.518, 10.755):
            slab(stone, x, -24.199, .233, 4.417, 10.971, 11.263)
        r = BOW - glazing
        outward_casements(site, r, TIP+glazing, half_span*r/BOW, 30, 6.096, 8.559, top=False)
        outward_casements(site, 13.513, -27.323, 7.633, 14, 10.933, 15.867, top=True)


def outward_casements(site, radius, tip, span, count, low, high, top):
    """Alternate awning sashes kept cracked open in the reference views."""
    frame = site.part("弧窗 · 穿梃与分格", "jhWindow")
    sash = site.part("弧窗 · 外翻窗扇", "tvGlass")
    edge = site.part("弧窗 · 金属边框", "tvSteel")
    curve = arc(radius, tip, span, count)
    for x, y in curve:
        slab(frame, x, y, .077, .164, low-.032, high+.028)
    for i, ((x, y), (u, v)) in enumerate(zip(curve, curve[1:])):
        for z in ((low+1.169, low+2.626, high-.748) if top else (low+.743, low+1.867)):
            frame.beam((x, y-.032, z), (u, v-.032, z), .096, .06)
        if i%2 != 1 or min(i, count-1-i) < 2:
            continue
        h = high if top else low+.771
        a = asin((x+u)/(2*radius))
        bx, by = (x+u)/2, (y+v)/2
        length = ((u-x)**2+(v-y)**2)**.5-.086
        for part, w, advance, depth in ((edge, length, .023, .111), (sash, length-.117, .071, .073)):
            p = (bx+advance*sin(a), by-advance*cos(a), h-.032)
            q = (p[0]+.341*sin(a), p[1]-.341*cos(a), h-.647)
            part.beam(p, q, w, depth)


def entrance(site, web):
    wall = site.part("门厅 · 回廊", "tvWhite")
    granite = site.part("门厅 · 干挂石材", "paleGranite")
    door = site.part("南门 · 玻璃", "wtGlass")
    jamb = site.part("南门 · 深色门框", "deepGlass")
    metal = site.part("南门 · 扶手与压条", "bridgeSteel")
    slab(wall, 0, -23.951, 23.279, 5.139, .059, 10.659)
    slab(door, 0, -26.534, 22.817, .359, APRON-.053, 4.65)
    slab(wall, 0, -26.839, 24.374, 1.942, 4.315, 10.635)
    for s in SIDES:
        slab(wall, s*10.662, -28.585, 2.726, 4.316, .046, 4.61)
        slab(granite, s*10.662, -28.584, 2.846, 4.496, .042, 1.362)
        slab(granite, s*5.751, -28.408, .764, .728, .037, 4.642)
    slab(jamb, 0, -26.788, 11.543, .313, APRON-.127, APRON+2.757)
    slab(metal, 0, -26.833, 11.657, .486, APRON+2.695, APRON+2.858)
    if not web:
        for i in range(-11, 12):
            slab(metal, .937*i, -26.742, .077, .19, APRON-.059, 4.492)
            if abs(i)<7:
                slab(metal, .937*i, -26.965, .067, .123, APRON-.045, APRON+2.837)
        for z in (.227, 2.168):
            metal.box((0, -26.948, APRON+z), (11.449, .103, .075))
        for i in (-4, -2, 0, 2, 4):
            for s in SIDES:
                x = .937*i+s*.097
                slab(metal, x, -27.098, .047, .049, APRON+.824, APRON+1.409)
                for z in (.877, 1.356):
                    metal.box((x, -26.99, APRON+z), (.037, .208, .034))
        for x in (-7.764, -4.129, 0, 4.129, 7.764):
            slab(jamb, x, -28.946, .091, 4.782, 4.332, 4.528)
    fan(site, web)


def lettering(site, web):
    east = site.part("东侧题名 · 圖書館", "plaqueInk")
    south = site.part("南门题名 · 图书馆", "qcScreen")
    east.local_frame = south.local_frame = "micro"
    raised_inscription(east, "圖書館", 1, -SIDE-.013, 11.576, 3.278, .002578,
                       .031 if web else .078, vertical=True, face_only=web, center_x=-13.281)
    # Each letter has a separate tangent on the curved south fascia.
    for i, glyph in enumerate("图书馆"):
        a = (i-1)*3.653/BOW
        start = len(south.vertices)
        raised_inscription(south, glyph, 0, -.038, 9.674, 1.21,
                           .00113, .074, face_only=web)
        for k in range(start, len(south.vertices)):
            x, y, z = south.vertices[k]
            south.vertices[k] = (BOW*sin(a)+x*cos(a)-y*sin(a), TIP+BOW*(1-cos(a))+x*sin(a)+y*cos(a), z)


def grounds(site, web):
    landing = site.part("南湖馆 · 平台与步级", "paleGranite")
    curb = site.part("广场 · 花池", "stone")
    lawn = site.part("广场 · 草坪", "cityRoof")
    seam = site.part("平台 · 分格", "granite")
    slab(landing, 0, -29.387, 28.146, 8.472, .041, APRON)
    _stairs(landing, 0, -33.508, 27.981, APRON-.079, 2.526, 4, .067)
    for s in SIDES:
        slab(curb, s*14.101, -34.633, .519, 3.059, .038, APRON+.152)
        slab(curb, s*22.818, -34.551, 15.46, 4.898, .043, .487)
        slab(lawn, s*22.818, -34.551, 15.009, 4.481, .409, .556)
    # The short eastern flight fans around the reading-room court.
    for j in range(4):
        front = 33.457-.51*j
        path = [(10.024, -11.991), *[(front-1.39*(i/10)**2, i*1.199) for i in range(-10, 11)],
                (10.024, 11.991)]
        z1 = APRON if j==3 else .239+.147*j
        level = [(x-.017*j, y*(1-.0012*j)) for x, y in path]
        landing.prism(level, .04+j*.141, z1)
    if not web:
        for i in range(-6, 7):
            seam.box((i*2.155, -30.294, APRON-.002), (.029, 6.366, .022))
        for i in range(-4, 5):
            seam.box((22.227, i*2.43, APRON-.004), (18.521, .032, .021))
        for j in range(3):
            seam.box((18.434+4.379*j, 0, APRON-.009), (.032, 23.321, .045))
        for j in range(4):
            seam.box((0, -36.006+j*2.526/4, .067+(j+1)*(APRON-.079)/4), (27.843, .053, .019))


def build(web=False):
    ground("纺大南湖馆 · 场地", 74.627, 74.793, y=-2.999, level=.092, material="granite")
    site = Assembly("武汉纺织大学南湖校区图书馆")
    grounds(site, web)
    wings(site, web)
    drum(site, web)
    entrance(site, web)
    lettering(site, web)
    site.finish()
