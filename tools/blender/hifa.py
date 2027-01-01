"""湖北美术学院美术馆 · 昙华林艺术区，米制，入口朝 -Y。

The north wing of the court and the attached west tower are one composition.
A 65.1 by 18.5 m bar on five levels agrees with the museum's 6,030 m².
The third arcade bay from the passage is the entrance. The eastern end behind
the plane tree, north windows and roof plant follow the footprint and visible
bay pitch. Temporary exhibition hoardings and the black festival portal stay off.
"""

from math import cos, pi, sin, sqrt, tau

from civic import _course, _section, _stairs
from gardens import Assembly, slab
from industrial import copies, ground, lettering
from mesh import placement
from tower import raised_inscription

# Register the long edge of the tower cap and the two ridge posts. The scan's
# south wing is beyond this study and its courtyard has substantial skew.
REFERENCE = (79.18, -74.12, (-21.674, -40.967, -2.741))
DIRECTION = (.452, -1, .251)
DETAILS = (
    ("gallery", "馆名 · 弧形门券与展廊", (-6.17, -9.25, 4.31), (.092, -1, .034), 16.03),
    ("tower", "西塔 · 透空顶层与连环铁饰", (-28.1, -20, 26.38), (.69, -1, .216), 20.53),
    ("passage", "连桥 · 过街拱洞与分层窗", (-20.3, -12.1, 11.16), (1, -.68, .18), 39.43),
)
BACKDROP = (.702, .721, .718, 1)
SUN = (-.72, .53, -.83)
EXPOSURE = -.224

BAY = 7.04
HALF = 32.55
FRONT = -9.25
LINK = HALF-8*BAY
WEST = (LINK-HALF)/2
TOWER_Y = -20.18
BAYS = tuple(LINK+(i+.5)*BAY for i in range(8))
ENTRANCE = BAYS[2]
APRON = .675
CORNICE = 21.41
SIDES = (-1, 1)


def segment(x, half, bottom, rise, count):
    """A shallow circular segment, measured at the springing and the key."""
    r = (half*half+rise*rise)/(2*rise)
    return [(x+u, bottom+rise+sqrt(r*r-u*u)-r)
            for u in (half*(2*j/count-1) for j in range(count+1))]


def arcade(part, origin, width, low, high, openings, depth):
    line = [(-width/2, low)]
    for arch in openings:
        line.extend([(arch[0][0], low), *arch, (arch[-1][0], low)])
    line.extend([(width/2, low), (width/2, high), (-width/2, high)])
    _section(part, *origin, line, 0, depth)


def course(part, x, y, w, d, top):
    _course(part, [(top-.64, w, d), (top-.53, w+.105, d+.105),
                   (top-.43, w+.105, d+.105), (top-.39, w+.25, d+.25),
                   (top, w+.25, d+.25)], x, y)


def upper_bay(web, faces, levels, label):
    """Second-storey stone surrounds, four separate lights, paired and arched heads."""
    bay = Assembly("昙华林 · "+label)
    wall = bay.part("石板墙与窗间墙", "paleGranite")
    case = bay.part("窗套与披水", "tvWhite")
    glass = bay.part("玻璃", "tvGlass")
    frame = bay.part("铝合金窗扇", "paleGranite")
    for floor in levels:
        z0, sill, top, z1 = {
            2: (5.55, 6.114, 8.137, 9.25),
            3: (9.25, 10.025, 12.033, 13.17),
            4: (13.17, 13.957, 15.965, 17.06),
            5: (17.06, 17.865, 19.128, CORNICE-.36),
        }[floor]
        if floor==2:
            windows = [(-1.458, 2.123, 2), (1.458, 2.123, 2)]
        elif floor==3:
            windows = [((i-1.5)*1.435, 1.079, 2) for i in range(4)]
        else:
            windows = [(0, 5.454, 8)]
        arch = floor==5
        heads = []
        for x, w, panes in windows:
            r = w/2
            head = segment(x, r, top, .716, 6 if web else 24) if arch else [(x-r, top), (x+r, top)]
            heads.append(head)
            # The glass passes behind the masonry reveal, including the curved lintel.
            slab(glass, x, .247, w+.101, .137, sill-.062, top+(.79 if arch else .069))
            if floor>=4:
                slab(wall, x, .124, .397, .297, sill-.103, top+(.842 if arch else .115))
            if web:
                if floor>=4:
                    for s in SIDES:
                        slab(frame, s*1.463, .17, .07, .085, sill-.021, top+(.624 if arch else .047))
                continue
            slab(case, x, .039, w+.26, .303, sill-.079, sill+.011)
            if floor==2:
                for s in SIDES:
                    slab(wall, x+s*(r+.129), -.022, .26, .081, sill-.152, top+.54)
                slab(wall, x, -.019, w+.021, .084, top-.021, top+.539)
                slab(wall, x, -.025, w+.024, .074, sill-.149, sill+.014)
            for j in range(panes+1):
                if j==4 and floor>=4:
                    continue
                u = w*(j/panes-.5)
                height = top+.042
                if arch:
                    height = head[3*j][1]+.039
                slab(frame, x+u, .165, .062, .126, sill-.02, height)
            for z in (sill+.021, top-.53 if not arch else top-.081):
                frame.box((x, .161, z), (w+.076, .104, .048))
            for (u, z), (v, h) in zip(head, head[1:]):
                frame.beam((u, .163, z-.018), (v, .163, h-.018), .081, .052)
        arcade(wall, (0, 0, 0), BAY, sill, z1, heads, .418)
        slab(wall, 0, .197, BAY, .393, z0, sill)
    copies(bay, faces)


def elevations(site, web):
    skin = site.part("五层展厅 · 主体", "paleGranite")
    roof = site.part("女儿墙内屋面", "granite")
    edge = site.part("檐口压带", "tvWhite")
    base = site.part("墙脚石", "granite")
    slab(skin, 0, .406, 2*HALF-.598, 17.116, .048, CORNICE-.551)
    slab(skin, 0, FRONT+.426, 2*HALF-.613, .262, 5.541, CORNICE-.441)
    # Close the unused margins of the short returns without covering any sash.
    for s in SIDES:
        for q in SIDES:
            slab(skin, s*(HALF-.461), q*8.122, .864, 2.164, .042, CORNICE-.426)
        slab(skin, s*(HALF-.183), 0, .366, 2*BAY, .048, 5.56)
        slab(base, s*(HALF-.164), 0, .427, 18.51, .035, 1.05)
    slab(skin, 0, 9.047, 63.36, .406, .045, 5.569)
    slab(base, 0, 9.144, 65.169, .328, .057, 1.056)
    course(edge, 0, 0, 65.138, 18.53, CORNICE)
    slab(roof, 0, 0, 64.359, 17.758, CORNICE-.108, CORNICE+.041)
    bays = [placement((x, FRONT, 0)) for x in BAYS]
    bays.extend(placement((i*BAY, -FRONT, 0), pi) for i in range(-4, 5))
    bays.extend(placement((s*HALF, q*BAY/2, 0), s*pi/2) for s in SIDES for q in SIDES)
    upper_bay(web, bays, (2, 3, 4, 5), "五层展厅")
    # The rear and end basement sashes are extrapolated from the court windows.
    rear = Assembly("美术馆 · 背立面")
    glass = rear.part("底层窗", "jhWindow")
    strips = rear.part("金属竖梃", "bridgeSteel")
    for s in SIDES:
        slab(glass, s*1.459, -.024, 2.337, .121, 1.443, 4.218)
        if not web:
            for k in (-1, 0, 1):
                slab(strips, s*1.459+.598*k, -.1, .062, .075, 1.421, 4.241)
            strips.box((s*1.459, -.107, 3.589), (2.42, .083, .089))
    copies(rear, bays[len(BAYS):])
    equipment(site, web)


def equipment(site, web):
    house = site.part("屋面 · 东北楼梯间", "paleGranite")
    cap = site.part("屋面 · 盖板", "deck")
    plant = site.part("屋面 · 机组", "tvWhite")
    grille = site.part("屋面 · 风口", "tvSteel")
    slab(house, 26.03, 3.83, 11.8, 10.73, CORNICE-.106, CORNICE+2.342)
    slab(cap, 26.03, 3.83, 12.072, 10.967, CORNICE+2.282, CORNICE+2.579)
    for j in range(3):
        y = 2.07+2.408*j
        slab(plant, 16, y, 6.018, 1.803, CORNICE-.063, CORNICE+1.547)
        if not web:
            for i in range(4):
                x = 13.79+1.484*i
                grille.cylinder(x, y, CORNICE+1.517, CORNICE+1.61, .555, 20)
                for k in range(-3, 4):
                    plant.box((x+.121*k, y, CORNICE+1.61), (.028, .722, .043))
    if not web:
        for j in range(-8, 9):
            cap.box((j*3.644, 0, CORNICE+.043), (.05, 17.735, .049))
        for i in range(8):
            slab(grille, 22.071+i*1.053, -1.548, .842, .142, CORNICE+.54, CORNICE+1.823)


def portico(site, web):
    arches = Assembly("展廊 · 每间步级与券面")
    wall = arches.part("门券", "paleGranite")
    trim = arches.part("券眉", "tvWhite")
    granite = arches.part("石材勒脚", "granite")
    joints = arches.part("横缝", "deck")
    landing = arches.part("石台阶", "stone")
    width = 5.57
    span = width/2
    count = 8 if web else 24
    head = segment(0, span, 3.71, .742, count)
    arcade(wall, (0, 0, 0), BAY, .052, 5.552, [head], 1.26)
    if not web:
        # Return the moulding slightly below the soffit of the stone arch.
        inside = segment(0, span, 3.692, .742, count)
        outside = segment(0, span, 3.949, .776, count)
        _section(trim, 0, 0, 0, [*inside, *reversed(outside)], -.062, .018)
    for s in SIDES:
        x = s*3.128
        slab(granite, x, .247, .764, .615, APRON-.119, 3.212)
        slab(wall, x, .263, .778, .753, 3.194, 3.348)
        if not web:
            for j in range(1, 9):
                joints.box((x, -.054, APRON+.281*j), (.762, .048, .019))
    slab(landing, 0, .054, BAY-.027, 2.354, .041, APRON)
    _stairs(landing, 0, -1.091, width, APRON-.079, 1.487, 4, .068)
    for s in SIDES:
        slab(landing, s*3.142, -1.729, .754, 1.65, .042, APRON-.049)
        slab(granite, s*3.143, -1.703, .747, 1.814, APRON-.103, APRON+.055)
    copies(arches, [placement((x, FRONT, 0)) for x in BAYS])
    grille = Assembly("展廊 · 外窗竖格")
    glass = grille.part("通高窗", "deepGlass")
    metal = grille.part("竖向格栅", "bridgeSteel")
    frame = grille.part("暗框", "jhWindow")
    slab(glass, 0, .355, width+.036, .17, APRON-.08, 4.556)
    bars = 10 if web else 52
    for i in range(1, bars):
        x = width*(i/bars-.5)
        slab(metal, x, .205, .063 if web else .034, .172, APRON-.024, 4.51)
    if not web:
        for x in (-1.766, 0, 1.766):
            slab(frame, x, .124, .066, .149, APRON-.067, 4.502)
        for z in (.742, 2.45, 3.64):
            frame.box((0, .135, z), (width+.046, .165, .063))
    copies(grille, [placement((x, FRONT, 0)) for x in BAYS if x!=ENTRANCE])
    belt = site.part("门楣通长腰线", "tvWhite")
    for z, depth, height in ((5.54, .259, .084), (5.663, .376, .167)):
        belt.box(((LINK+HALF)/2, FRONT-.028, z), (8*BAY+.103, depth, height))
    entrance(site, web)


def entrance(site, web):
    x = ENTRANCE
    metal = site.part("入口 · 玻璃门框", "tvWhite")
    glass = site.part("入口 · 双扇玻璃门", "tvScreen")
    fitting = site.part("入口 · 五金", "bridgeSteel")
    y = FRONT+.97
    slab(glass, x, y+.059, 5.645, .174, APRON-.045, 4.516)
    for u in (-2.51, -1.19, 0, 1.19, 2.51):
        slab(metal, x+u, y-.087, .108, .176, APRON-.048, 4.496)
    for z in (.753, 1.795, 4.028):
        metal.box((x, y-.081, z), (5.62, .155, .103))
    if not web:
        for s in SIDES:
            for z in (1.937, 2.518):
                fitting.box((x+s*.182, y-.18, z), (.046, .351, .054))
            fitting.cylinder(x+s*.182, y-.308, 1.883, 2.58, .036, 12)
        for z in (1.124, 1.58, 2.037, 2.492, 2.947, 3.406):
            for s in SIDES:
                fitting.box((x+s*2.788, FRONT+.51, z), (.036, .932, .02))
        # A suspended half-globe sits in the centre of the soffit.
        fitting.cylinder(x, FRONT+.301, 4.136, 4.503, .059)
        metal.lathe([(.025, 3.901), (.144, 3.927), (.252, 4.005),
                     (.312, 4.156), (.321, 4.198)], (x, FRONT+.301, 0))
        fitting.cylinder(x, FRONT+.301, 4.169, 4.234, .329, 16)
    inscription = site.part("中英文馆名", "qcScreen")
    inscription.local_frame = "micro"
    raised_inscription(inscription, "湖北美术学院美术馆"[::-1], 0, FRONT-.012, 5.13,
                       .355, .000328, .008 if web else .021, face_only=web, center_x=x)
    if not web:
        lettering(inscription, "HUBEI INSTITUTE OF FINE ARTS MUSEUM",
                  x, FRONT-.011, 4.842, 3.058, .104, .036)


def passage(site, web):
    """Walk-through arch under the three-storey bridge at the west end."""
    wall = site.part("西连桥 · 高券", "paleGranite")
    foot = site.part("西连桥 · 勒脚", "granite")
    cornice = site.part("西连桥 · 压檐", "tvWhite")
    depth = FRONT-TOWER_Y-2.19
    w = HALF+LINK
    y = FRONT-depth/2
    head = segment(0, 3.527, 7.117, .993, 8 if web else 28)
    arcade(wall, (LINK-.016, y, pi/2), depth+.061, .042, 9.263, [head], w-.032)
    for s in SIDES:
        slab(foot, WEST, y+s*3.937, w+.152, .881, .059, 2.751)
        slab(foot, WEST, y+s*3.947, w+.237, .984, 2.69, 2.896)
        slab(wall, WEST, y+s*3.939, w-.043, .849, 9.24, CORNICE-.428)
    slab(wall, WEST, y, w-.592, depth+.038, 9.229, CORNICE-.51)
    upper_bay(web, [placement((LINK, y, 0), pi/2), placement((-HALF, y, 0), -pi/2)],
              (3, 4, 5), "连桥")
    course(cornice, WEST, y, w+.016, depth, CORNICE-.027)
    slab(site.part("西连桥 · 顶板", "granite"), WEST, y, w-.586, depth,
         CORNICE-.101, CORNICE+.022)
    # The transverse opening is real and can be seen through from the courtyard.
    if not web:
        inside = segment(0, 3.527, 7.099, .993, 28)
        trim = segment(0, 3.527, 7.348, .993, 28)
        for x in (LINK+.062, -HALF+.022):
            _section(cornice, x, y, pi/2, [*inside, *reversed(trim)], -.082, .082)
        lights = site.part("西连桥 · 顶灯", "deck")
        lights.cylinder(WEST, y, 7.584, 8.208, .095, 12)
        lights.lathe([(.023, 7.304), (.36, 7.411), (.584, 7.668)], (WEST, y, 0))


def tower(site, web):
    x, y = WEST, TOWER_Y
    a, b = 4.39, 2.211
    stone = site.part("西塔 · 斜切转角", "paleGranite")
    edge = site.part("西塔 · 窗台与挑檐", "tvWhite")
    slots = site.part("西塔 · 两道玻璃采光缝", "wtGlass")
    base = site.part("西塔 · 勒脚", "granite")
    outline = [(x-a, y-b), (x+a-.747, y-b), (x+a, y-b+.747),
               (x+a, y+b-.747), (x+a-.747, y+b), (x-a, y+b)]
    stone.prism(outline, .044, 22.014)
    slab(base, x, y, 8.91, 4.587, .041, 2.708)
    slab(edge, x, y, 9.072, 4.77, 2.68, 2.853)
    for s in SIDES:
        u, v = x+a-.37, y+s*(b-.37)
        angle = -s*pi/4
        slots.box((u, v, 12.223), (1.137, .134, 18.941), angle)
        if not web:
            for j in range(11):
                edge.box((u, v, 3.463+j*1.742), (1.168, .168, .065), angle)
    if not web:
        for j in range(1, 14):
            base.box((x-.375, y-b-.004, 2.84+j*1.41), (7.99, .024, .017))
    slab(stone, x, y, 2*a+.035, 2*b+.04, 21.646, 23.086)
    # Three-open south and north faces, one-open short returns, all through.
    for s in SIDES:
        arch = [segment(i*1.55, .586, 24.984, .584, 8 if web else 20) for i in (-1, 0, 1)]
        arcade(stone, (x, y+s*b, pi if s>0 else 0), 2*a, 23.066, 26.886, arch, .545)
        arcade(stone, (x+s*(a-.017), y, s*pi/2), 2*b-1.018, 23.066, 26.886,
               [segment(0, .716, 24.855, .714, 8 if web else 20)], .562)
        for w, d, u, v in ((4.827, .45, x, y+s*b), (.45, 2.016, x+s*a, y)):
            slab(edge, u, v, w, d, 22.412, 23.111)
            slab(base, u, v, w-.048, d-.048, 22.337, 22.455)
    cap = site.part("西塔 · 金属四坡顶", "jhWindow")
    _course(edge, [(26.664, 8.802, 4.462), (26.892, 9.548, 5.215),
                   (27.346, 9.548, 5.215)], x, y)
    _course(cap, [(27.313, 9.443, 5.154), (28.982, 4.859, .32)], x, y)
    crest(site, web)


def crest(site, web):
    x, y = WEST, TOWER_Y
    rod = site.part("塔冠 · 铁艺护栏与脊杆", "jhWindow")
    for s in SIDES:
        rod.cylinder(x+s*2.071, y, 28.763, 31.469, .042, 6 if web else 12)
        if not web:
            rod.cylinder(x+s*2.071, y, 28.861, 29.182, .079, 12)
    for z in (28.99, 29.883):
        rod.box((x, y, z), (4.239, .109, .083))
    if web:
        for i in range(1, 5):
            slab(rod, x+(i-2.5)*.8284, y, .079, .098, 28.953, 29.922)
        return
    filigree = Assembly("塔冠铁艺")
    iron = filigree.part("圆环与斜撑", "ink")
    for i in range(16):
        a, b = i*tau/16, (i+1)*tau/16
        iron.beam((.405*cos(a), 0, .405*sin(a)), (.405*cos(b), 0, .405*sin(b)), .054)
    for s in SIDES:
        iron.beam((-.414, .017, .434*s), (.414, .017, -.434*s), .034)
    copies(filigree, [placement((x+i*.8284, y, 29.437)) for i in range(-2, 3)])


def build(web=False):
    ground("湖北美术学院美术馆 · 前院", 71.19, 37.37, y=-6.37, level=.082, material="granite")
    site = Assembly("湖北美术学院美术馆")
    elevations(site, web)
    portico(site, web)
    passage(site, web)
    tower(site, web)
    site.finish()
