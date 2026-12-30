"""鹦鹉洲长江大桥 · 三塔四跨结合梁悬索桥（米制主桥）

Local Z starts below the pier caps. Y runs from Hanyang to Wuchang.
The 2,100 m girder terminates on its supports, 25 m short of each cable
splay. Keep this study independent of the compressed suspension.py map.

Tower design, Bridge Construction 2014, 44(5), pp.94–98
https://eurekamag.com/research/097/973/097973505.php
Erection dimensions, Prestress Technology 2014(5), p.7
https://ptmc.tongji.edu.cn/yyljsen/article/pdf/201405002
Elevation, Journal of Harbin Institute of Technology 2012(8), fig.1c
https://hit.ijournals.cn/hitxb_en/article/pdf/20120816#page=2
"""
from math import atan, cos, hypot, pi, radians, sin, tan

from mathutils import Matrix

from crossings import SIDES, repeat, taper, tube
from gardens import Assembly, loft, rails, slab
from mesh import Part, placement
from river_bridges import tower_pair
from suspension import TITLE, chamfered_ring, pitch_matrix, stadium_ring
from tower import raised_inscription, upright


SPAN = 850
END = SPAN + 200
SPLAY = SPAN + 225
DROP = 11.58
HALF_CABLE = 18
HALF_GIRDER = 15.6
CENTRE = 4 + 152
SIDE = CENTRE - 18
STEEL_FOOT = CENTRE - 105.7
TOWERS = ((-SPAN, SIDE), (0, CENTRE), (SPAN, SIDE))
ORANGE = "suspensionOrange"
DIRECTION = (.74, -1, .212)
BACKDROP = (.193, .292, .335, 1)
SUN = (-.77, .682, -.891)
EXPOSURE = -.112
DETAILS = (
    ("tower", "江中 · 人字钢塔与结合部", (0, 0, 80.2), (.74, -1, .332), 444),
    ("craft", "索夹 · 双吊杆与斜风嘴", (17.8, 365, 55), (.632, 1, .244), 34),
    ("detail", "中央主塔 · 横梁桥名", (0, -2.65, 147.61), (.143, -1, .106), 54),
)


def road(y):
    """Fit the photographed crest and the deck fall in the elevation drawing."""
    return 54.15 - DROP * (y / SPAN) ** 2


def road_frame(y):
    return pitch_matrix((0, y, road(y)), atan(-2 * DROP * y / SPAN**2))


def cable(y):
    # 1/9 is the vertical sag below the chord between *unequal* saddle heights.
    # The side tangent at the tower is 30.5 degrees, not the main-span slope.
    y = abs(y)
    if y <= SPAN:
        u = y / SPAN
        height = CENTRE - 18*u - 4*SPAN/9*u*(1-u)
    else:
        u = (y-SPAN) / (SPLAY-SPAN)
        bend = (SPLAY-SPAN) * tan(radians(30.5)) - 105.5
        height = SIDE - 105.5*u - bend*u*(1-u)
    # Round off the theoretical intersection over the saddle, within its hood.
    d = min(y, abs(y-SPAN))
    return height + 3.65 - .92 * max(0, 1 - d/4.1)**2


def local_scan(raw, target, scale, pitch):
    return pitch_matrix(target, pitch) @ Matrix.Scale(scale, 4) @ Matrix.Translation(tuple(-v for v in raw))


# The span reconstruction has only two portals. Fit their deck intersections
# to one full main span. The isolated portal uses the column spacing, and the
# tilted cable fragment uses the transverse wire centres at its clearest clamp.
REFERENCES = (
    ("yingwuzhou-span",
     pitch_matrix((0, -SPAN/2, (road(0)+road(SPAN))/2), atan(DROP/SPAN))
     @ tower_pair((-.320, 0, .038), (.342, 0, .0412), hypot(SPAN, DROP), 0)),
    ("yingwuzhou-tower",
     local_scan((.001, -.087, .175), (0, -SPAN, road(SPAN)), 36/.238, .008)),
    ("yingwuzhou-cable",
     local_scan((-.02835, .095, .12067), (0, 295, cable(295)), 36/.07214, -.214)),
)


def centre_shaft(group, sign, web):
    """The longitudinal fork closes in a round haunch near the foot of the steel shaft."""
    steel = group.part("中塔 · 纵向人字钢塔柱", ORANGE)
    # At each height list the half opening and outside face in the Y direction.
    fork = ((0, 5.2, 10.91), (1.4, 4.86, 10.51), (8.3, 2.96, 8.92),
            (14.78, 1.34, 7.34), (15.27, 1.16, 7.23), (15.71, .78, 7.13),
            (15.94, .42, 7.08), (16.02, 0, 7.06))
    shaft = ((16.02, 7.06), (24., 5.59), (30., 4.79), (39., 4.06),
             (51., 3.67), (75., 3.47), (105.7, 3.34))

    def centre(h):
        return sign * (20 - h * 2/105.7)

    def ring(h, inside, outside, direction, skin=0):
        return chamfered_ring(centre(h), direction*(outside+inside)/2, STEEL_FOOT+h,
                              5.74 - .69*h/105.7 + 2*skin, outside-inside + 2*skin, .192)

    for direction in SIDES:
        loft(steel, [ring(h, a, b, direction) for h, a, b in fork])
    loft(steel, [ring(h, -d, d, 1) for h, d in shaft])
    if web:
        return
    seams = group.part("中塔 · 节段拼接板", "qcRed")
    for i in range(15):
        h = 1.04 + 7.04*i
        split = h < fork[-1][0]
        profile = fork if split else [(z, -d, d) for z, d in shaft]
        for direction in (SIDES if split else (1,)):
            ends = []
            for z in (h-.39, h+.39):
                for (z0, a, b), (z1, c, d) in zip(profile, profile[1:]):
                    if z0 <= z <= z1:
                        u = (z-z0)/(z1-z0)
                        ends.append(ring(z, a+(c-a)*u, b+(d-b)*u, direction, .044))
                        break
            loft(seams, ends)
    # Longitudinal cover strips on the visible narrow faces.
    for direction in SIDES:
        for (h, d), (k, e) in zip(shaft, shaft[1:]):
            seams.beam((centre(h), direction*d, STEEL_FOOT+h),
                       (centre(k), direction*e, STEEL_FOOT+k), .153, .076)


def support(group, middle, web):
    concrete = group.part("承台与防撞圈", "granite")
    paint = group.part("下塔柱与塔座", ORANGE)
    joint = group.part("下横梁 · 支座", "shadow")
    edge = group.part("检修挑台", "qcRed")
    top = CENTRE if middle else SIDE
    base = top - (152 if middle else 126.2)
    seat = road(0 if middle else SPAN) - 3.85
    depth = 32 if middle else 28
    taper(concrete, [(0, 0, 67, depth, 5.4), (base-.54, 0, 67, depth, 5.4),
                     (base, 0, 66.1, depth-.92, 5.2)])
    for sign in SIDES:
        x = sign * (20 if middle else 19.5)
        if middle or not web:
            w, d = (16.8, 23.5) if middle else (10.1, 13.23)
            fender = group.part("水位带 · 防撞护舷", "roofGold")
            loft(fender, [stadium_ring(x, 0, base+h, w+b, d+b, 6 if web else 12)
                          for h, b in ((0, 1.9), (1.23, 1.8), (2.15, .51), (2.39, 0))])
        if middle:
            taper(paint, [(base, x, 10.62, 17.48, 1.27),
                          (seat-10.77, x, 10.62, 17.48, 1.27),
                          (seat-8.15, x, 13.26, 21.76, 1.41),
                          (seat-6.91, x, 13.26, 21.76, 1.41)])
            taper(paint, [(seat-7, x, 14.8, 31, 2.32),
                          (STEEL_FOOT, x, 14.8, 31, 2.32)])
            centre_shaft(group, sign, web)
        else:
            # Concrete side portals narrow in the crossing direction and
            # converge transversely from 39 m to the 36 m cable centres.
            taper(paint, [(base, x, 5, 9, .36), (top, sign*18, 5, 7, .275)])
            if not web:
                for side in SIDES:
                    # The small service enclosures sit outside the traffic lanes.
                    slab(edge, x, side*5.7, 2.54, 2.86, seat+2.58, seat+6.85)
                    slab(joint, x, side*5.7, 2.14, 2.5, seat+6.83, seat+6.91)
                    for j in range(4):
                        slab(joint, x, side*7.147, 1.872, .081, seat+5.61+j*.17, seat+5.717+j*.17)
                for h, w, d in ((seat, 10.17, 15.54), (seat+2.59, 8.61, 15.04)):
                    slab(edge, x, 0, w, d, h-.32, h)
                    for side in SIDES:
                        path = [(x + side*w/2, t*d/2, h) for t in SIDES]
                        rails(edge, path, pitch=1.85, width=.065)
                        rails(edge, [(x+t*w/2, side*d/2, h) for t in SIDES], pitch=1.85, width=.065)
        for y in (-10, 10) if middle else (-2.7, 2.7):
            slab(joint, sign*HALF_GIRDER, y, 1.42, 1.76, seat-.025, seat+.925)
    beam_depth = 24.25 if middle else 9.56
    taper(paint, [(seat-6.91, 0, 39.95, beam_depth-1.2, .75),
                  (seat-5.17, 0, 40.76, beam_depth, .74),
                  (seat, 0, 40.76, beam_depth, .74)])


def portals(web):
    for middle, name in ((True, "鹦鹉洲中塔"), (False, "鹦鹉洲边塔")):
        group = Assembly(name)
        support(group, middle, web)
        repeat(group, [placement((0, y, 0)) for y, _ in TOWERS if (y == 0) == middle])

    # Crown, saddle covers and the high crossbeam share the same datum on all three towers.
    head = Assembly("鹦鹉洲塔顶")
    beam = head.part("上横梁 · 折肩", ORANGE)
    hood = head.part("主索鞍 · 防护罩", ORANGE)
    metal = head.part("索鞍 · 压板与检修栏", "qcRed")
    light = head.part("塔顶 · 避雷针", "tvSteel")
    upright(beam, 0, [(-16.4, -14.36), (0, -11.45), (16.4, -14.36),
                      (16.4, -4.45), (-16.4, -4.45)], -2.61, 2.61)
    for side in SIDES:
        y, x = side*2.82, side*HALF_CABLE
        slab(metal, 0, y, 31.42, .81, -5.22, -4.81)
        slab(hood, x, 0, 5.94, 8.55, -.20, .56)
        taper(hood, [(.51, x, 5.38, 7.62, .34), (3.25, x, 5.38, 7.62, .34),
                     (3.67, x, 4.98, 7.35, .39)])
        if not web:
            rails(metal, [(-15.71, y, -4.67), (15.71, y, -4.67)], pitch=1.74, width=.052)
            mouth = head.part("索鞍 · 出索口", "shadow")
            for d in SIDES:
                slab(metal, x, d*3.83, 1.59, .176, .54, 2.59)
                arch = [(x-.532, .55), (x+.532, .55)]
                arch.extend((x+.532*cos(i*pi/10), 1.993+.532*sin(i*pi/10)) for i in range(11))
                upright(mouth, 0, arch, d*3.928-.024, d*3.928+.024)
                rails(metal, [(x+t*2.48, d*3.42, 3.657) for t in SIDES], height=.943, pitch=1.4, width=.059)
                rails(metal, [(x+d*2.48, t*3.42, 3.657) for t in SIDES], height=.943, pitch=1.4, width=.059)
            light.cylinder(x+1.82*side, 0, 3.62, 7.08, .065, 7)
            light.cylinder(x+1.82*side, 0, 7.08, 8.18, .032, 6)
    repeat(head, [placement((0, y, z)) for y, z in TOWERS])

    letters = Part("鹦鹉洲塔顶 / 暖白浮雕 · " + TITLE, "enamelWhite")
    # The observed traditional characters read from left to right on each face.
    raised_inscription(letters, TITLE[::-1], 0, -2.694, -8.391, 3.98, .00378, .087, face_only=web)
    letters.instance([placement((0, y, z), angle) for y, z in TOWERS for angle in (0, pi)])


def anchorages(web):
    """End support and splay saddles, showing only the tops of the 66 m foundations."""
    group = Assembly("鹦鹉洲两岸锚碇")
    base = group.part("重力锚碇", "granite")
    wall = group.part("锚室与散索鞍", "paleGranite")
    shoes = group.part("锚室 · 支承", "shadow")
    edge = group.part("锚室 · 护栏", ORANGE)
    h = road(END) - 3
    base.lathe([(33, 0), (33, 7.5), (32.6, 8.22)], sides=24 if web else 48)
    taper(base, [(8.16, 0, 50.9, 40.7, 4.82), (17.31, 0, 50.9, 40.7, 4.82),
                 (21.6, 0, 47.3, 35.15, 3.94)], 2.09)
    taper(base, [(0, 0, 38.25, 9.23, 1.38), (h-3.7, 0, 35.73, 7.4, .76),
                 (h-.65, 0, 38.42, 8.76, .72)], -25)
    for d in SIDES:
        x = d*HALF_CABLE
        slab(shoes, d*HALF_GIRDER, -25.84, 1.15, 2.2, h-.68, h+.11)
        # The splay is behind the end pier, with the main cable entering the sloped chamber.
        taper(wall, [(21.52, x, 10.26, 28.6, .93), (28.15, x, 10.26, 24.59, .93),
                     (36.73, x, 8.54, 9.93, .82)])
        slab(shoes, x, 0, 9.14, 10.34, 36.7, 37.15)
        if not web:
            for s in SIDES:
                rails(edge, [(x+s*4.31, t*4.97, 37.15) for t in SIDES], width=.075)
                rails(edge, [(x+t*4.31, s*4.97, 37.15) for t in SIDES], width=.075)
    repeat(group, [placement((0, SPLAY, 0)), placement((0, -SPLAY, 0), pi)])


def deck_profile(part, path, profile):
    """Sweep an XZ section along the rising and falling road centreline."""
    area = sum(x*b-a*z for (x, z), (a, b) in zip(profile, profile[1:]+profile[:1]))
    if area > 0:
        profile = profile[::-1]
    loft(part, [[(x, y, road(y)+z) for x, z in profile] for y in path])


def ribbon(part, path, x, width, a, b):
    left, right = x-width/2, x+width/2
    deck_profile(part, path, [(left, a), (right, a), (right, b), (left, b)])


def girder(line, web):
    # Outside the 31.2 m girder centres the sloping wind noses carry the hangers.
    deck = line.part("桥面 · 沥青铺装", "tvGlass")
    skin = line.part("桥面 · 混凝土板", "granite")
    webs = line.part("开口结合梁 · 边主梁", ORANGE)
    nose = line.part("开口结合梁 · 风嘴", ORANGE)
    screen = line.part("路缘 · 步道", "paleGranite")
    frame = line.part("路缘 · 中分带与护栏", ORANGE)
    marks = line.part("路面 · 实线", "enamelWhite")
    path = list(range(-END, END+1, 50 if web else 15))
    ribbon(skin, path, 0, 32.24, -.577, -.107)
    ribbon(deck, path, 0, 30.64, -.109, 0)
    ribbon(frame, path, 0, .62, -.018, .57)
    if not web:
        ribbon(frame, path, 0, .335, .68, .82)
    beam = [(-.55, -3), (.55, -3), (.55, -2.89), (.055, -2.89), (.055, -.699),
            (.55, -.699), (.55, -.577), (-.55, -.577), (-.55, -.699),
            (-.055, -.699), (-.055, -2.89), (-.55, -2.89)]
    fairing = [(15.66, -2.9), (16.19, -2.9), (19, -1.11), (19, -.77),
               (17.42, -.057), (15.66, -.28)]
    for side in SIDES:
        deck_profile(webs, path, [(side*HALF_GIRDER+x, z) for x, z in beam])
        if not web:
            for x in (5.18, 10.34):
                ribbon(webs, path, side*x, .203, -1.147, -.57)
        for x in (.581, 14.66):
            ribbon(marks, path, side*x, .16, -.005, .021)
        ribbon(frame, path, side*15.17, .252, -.016, .731)
        ribbon(frame, path, side*15.17, .159, .792, .895)
        ribbon(screen, path, side*15.82, 1.08, -.115, .184)
        # End the wide walk and wind nose at a tower instead of extruding
        # through the columns. The inner strip continues through the portal.
        for a, b in ((-END, -854), (-846, -11), (11, 846), (854, END)):
            stations = [a, *(y for y in path if a < y < b), b]
            deck_profile(nose, stations, [(side*x, z) for x, z in fairing])
            ribbon(screen, stations, side*16.887, 1.06, -.164, .181)
            for z in (.213, .956, 1.273):
                ribbon(frame, stations, side*17.298, .134, z, z+.119)

    # Transverse floor beams remain visible between the two open edge girders.
    beam = Part("鹦鹉洲主梁 / 横梁与下翼缘", ORANGE)
    beam.box((0, 0, -1.489), (31.16, .146, 1.831))
    if not web:
        beam.box((0, 0, -2.445), (31.16, .51, .098))
        beam.box((0, 0, -.616), (31.16, .51, .084))
    beam.instance([road_frame(y) for y in range(-END, END+1, 15 if web else 5)])


def furnishings(web):
    lanes = Part("鹦鹉洲主梁 / 双向八车道 · 虚线", "enamelWhite")
    median = Part("鹦鹉洲主梁 / 隔离栏支架", ORANGE)
    guard = Part("鹦鹉洲主梁 / 人行道栏杆", ORANGE)
    marker = Part("鹦鹉洲主梁 / 风嘴轮廓灯", "enamelWhite")
    lamps = Part("鹦鹉洲主梁 / 悬臂路灯", ORANGE)
    lens = Part("鹦鹉洲主梁 / 灯具", "enamelWhite")
    for side in SIDES:
        for k in (1, 2, 3):
            lanes.box((side*(.58+3.52*k), 0, .012 if web else .004), (.147, 4.5, .023))
        if not web:
            for y in (-1.25, 1.25):
                guard.box((17.298*side, y, .765), (.166, .175, 1.214))
                guard.box((17.298*side, y, 1.423), (.205, .212, .115))
                median.box((side*15.17, y, .806), (.089, .11, .18))
                for j in (-2, -1, 1, 2):
                    guard.box((17.298*side, y+j*.489, .649), (.042, .046, .695))
            marker.box((side*18.391, 0, -.482), (.32, .436, .207))
            guard.box((side*18.32, 0, -.521), (.55, .619, .16))
        post = 16.98*side
        lamps.cylinder(post, 0, .15, 9.71, .087, 6 if web else 9)
        lamps.beam((post, 0, 9.21), (side*14.44, 0, 9.78), .096, .094)
        lens.box((side*14.28, 0, 9.72), (.73, .321, .177))
        if not web:
            for dx in (-.358, .358):
                lens.box((post+dx, 0, 1.641), (.635, .189, .236))
    lanes.instance([road_frame(y) for y in range(-END+5, END, 10)])
    if not web:
        median.box((0, 0, .61), (.266, .17, .246))
        bays = [road_frame(y+2.5) for y in range(-END, END, 5)]
        median.instance(bays)
        exterior = [m for m in bays if abs(m.translation.y) > 12.5 and
                    abs(abs(m.translation.y)-SPAN) > 5]
        guard.instance(exterior)
        marker.instance(exterior)
    lamp_positions = [road_frame(y) for y in range(-END+15, END, 30)
                      if abs(y) > 17.3 and abs(abs(y)-SPAN) > 10.25]
    lamps.instance(lamp_positions)
    lens.instance(lamp_positions)


def hanger_stations():
    """Distance to the first hanger is 20 m at both ends of a main span."""
    for s in SIDES:
        for y in (*range(20, SPAN-20+1, 15), *range(SPAN+20, END, 15)):
            yield s*y


def cables(web):
    cable_skin = Part("鹦鹉洲悬索 / 主缆 · 直径706.3毫米", ORANGE, smooth_angle=38)
    rail = Part("鹦鹉洲悬索 / 主缆检修扶绳", "qcRed")
    stations = set(range(-SPLAY, SPLAY+1, 25 if web else 5))
    stations.update(hanger_stations())
    for y, _ in TOWERS:
        stations.update(y+d for d in (-4, -2, 0, 2, 4))
    stations = sorted(stations)
    for side in SIDES:
        x = side*HALF_CABLE
        tube(cable_skin, [(x, y, cable(y)) for y in stations], .35315, 8 if web else 14)
        if not web:
            for d in SIDES:
                for h in (.736, 1.082):
                    path = [(x+d*.327, y, cable(y)+h) for y in stations if y % 5 == 0]
                    tube(rail, path, .022, 5)
    cable_skin.finish()
    rail.finish()

    clamp = Part("鹦鹉洲悬索 / 索夹 · 分体抱箍", ORANGE)
    cheek = Part("鹦鹉洲悬索 / 销接 · 三角耳板", ORANGE)
    rods = Part("鹦鹉洲悬索 / 高强平行钢丝 · 双吊杆", ORANGE, smooth_angle=48)
    seat = Part("鹦鹉洲悬索 / 风嘴 · 双锚座", "qcRed")
    lamp = Part("鹦鹉洲悬索 / 扶绳灯具", "enamelWhite")
    for side in SIDES:
        x = side*HALF_CABLE
        tube(clamp, [(x, -.517, 0), (x, .517, 0)], .431, 8 if web else 14)
        for j in SIDES:
            # The clamp pitches with the main cable, its ears and rods hang vertically.
            upright(cheek, 1, [(-.59, -.23), (-.225, -.893), (.225, -.893), (.59, -.23)],
                    -x+j*.21-.053, -x+j*.21+.053)
            rods.cylinder(x, j*.165, 0, 1, .057, 6 if web else 10)
            cheek.cylinder(x, j*.165, -1.34, -.759, .105, 6 if web else 10)
            seat.cylinder(x, j*.165, -.386, .528, .139, 6 if web else 10)
            if not web:
                clamp.box((x+j*.372, 0, -.202), (.292, 1.11, .085))
                for k in SIDES:
                    clamp.box((x+j*.327, k*.362, .707), (.047, .049, .915))
                for k in range(-3, 4):
                    clamp.cylinder(x+j*.456, k*.153, -.293, -.123, .033, 6)
                seat.cylinder(x, j*.165, .52, .968, .077, 8)
                cheek.cylinder(x, j*.165, -1.55, -1.31, .073, 8)
        seat.box((x, 0, -.275), (.807, 1.02, .483))
        if not web:
            clamp.box((x, 0, .389), (.909, .928, .095))
            cheek.beam((x-.312, 0, -.683), (x+.312, 0, -.683), .151)
            lamp.box((x+.329*side, .283, .973), (.147, .183, .242))
    angled, level, hangers, bases = [], [], [], []
    for y in hanger_stations():
        high, low = cable(y), road(y)
        slope = (cable(y+.1)-cable(y-.1))/.2
        angled.append(pitch_matrix((0, y, high), atan(slope)))
        level.append(placement((0, y, high)))
        hangers.append(placement((0, y, low+.426), 0, (1, 1, high-low-1.43)))
        bases.append(placement((0, y, low)))
    clamp.instance(angled)
    lamp.instance(angled)
    cheek.instance(level)
    rods.instance(hangers)
    seat.instance(bases)


def build(web=False):
    line = Assembly("鹦鹉洲主梁")
    girder(line, web)
    furnishings(web)
    portals(web)
    anchorages(web)
    cables(web)
    return line.finish()
