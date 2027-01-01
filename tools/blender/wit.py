"""武汉工程大学流芳校区教育教学综合楼 · 南广场和西花园。

Use the nine storeys and 40.7 m height reported by WIT. Register the
upper bars to OSM 1231421164. Include the shade trellis in the total height.
THAD's plans give the lower three floors, the raked entrance and the
auditorium omitted from that footprint. Read the roof grille and light
cuts from the vertical aerial photograph.
The depths of the fins, stair landings and the glass cores are estimates.
"""
from math import pi

from mathutils import Matrix

from gardens import Assembly, slab
from hankou_facades import Front, Repeat, seams
from mesh import Part, placement
from tower import upright


# Disregard the plaza and cut-off gateway when fitting the two office wings.
REFERENCE = (Matrix.Translation((0, 0, 40.7)) @ Matrix.Diagonal((140.2, 136.8, 118.88, 1))
             @ Matrix.Rotation(.042, 4, "X") @ Matrix.Rotation(-.041, 4, "Y")
             @ Matrix.Rotation(-.048, 4, "Z") @ Matrix.Translation((-.008, -.136, -.185))
             @ Matrix.Rotation(-pi/2, 4, "Z"))
DIRECTION = (-.369, -1, .345)
SUN = (.471, .957, -1)
EXPOSURE = -.168
DETAILS = (
    ("garden", "西花园 · 玻璃门厅和大台阶", (-31.265, -9.471, 7.327), (-.843, -1, .328), 42.14),
    ("fins", "南立面 · 遮阳板与凹廊", (20.128, -12.938, 29.836), (-.267, -1, .096), 39.665),
    ("sky", "屋顶廊架与中庭天窗", (-2.042, -.157, 36.973), (-.113, .483, 1), 86.417),
)
SIDES = (-1, 1)
WHITE = "tvWhite"
FRAME = "paleGranite"
CEMENT = "granite"
JOIN = "bridgeSteel"
GLASS = "tvGlass"
BLUE = "wtGlass"
DARK = "deepGlass"
LOW = .052
FIRST = 4.495
TERRACE = 8.943
SOFFIT = 13.078
RISE = 3.83
ROOF = 36.962
TOP = 40.7
END = 37.893
DEPTH = 14.477
SLOT = 3.658
# 51 pitches across the long sun screen. Omit five above the terrace cut.
MODULE = 1.462
WEST = -MODULE*25.5
LEFT = WEST+37*MODULE
RIGHT = WEST+42*MODULE
SILL = SOFFIT+2*RISE+.592


def grid(part, corners, columns, rows=1, width=.028, offset=.006):
    """The narrower cross joints sit just behind the vertical joints."""
    seams(part, corners, columns, 1, width=width, offset=offset)
    seams(part, corners, 1, rows, width=width, offset=offset-width*.361)


def joints(part, face, low, high, rows=1, spacing=.643):
    corners = [face.point(u, z) for u, z in ((0, low), (face.width, low),
                                             (face.width, high), (0, high))]
    grid(part, corners, max(2, round(face.width/spacing)), rows)


def glazed(site, web, face, bottom, top, levels, label, *, panes=None, colour=GLASS):
    """Floor-to-ceiling glazing with a deeper transom below each head."""
    pane = site.part(label+" · 玻璃", colour)
    mullion = site.part(label+" · 压条", DARK)
    sill = site.part(label+" · 楼层线", JOIN)
    w, h = face.width, top-bottom
    face.box(pane, w/2, (bottom+top)/2, w+.014, .192, h, .047)
    count = panes or max(1, round(w/1.158))
    if web:
        count = max(1, round(count*.5))
    for i in range(count+1):
        face.box(mullion, i*w/count, (bottom+top)/2, .108 if web else .079, .176, h+.044, .123)
    for j in range(levels+1):
        z = bottom+j*h/levels
        face.box(mullion, w/2, z, w+.057, .226, .124, .141)
        if j and not web:
            face.box(mullion, w/2, z-h*.209/levels, w+.021, .169, .079, .128)
            face.box(sill, w/2, z-h*.126/levels, w+.036, .136, .392, .121)


def louvre_bank(site, web, left, right, start, stop):
    # Three unequally spaced blades per floor. Continue the lowest six
    # through the south recess. The upper rows end at the loggia.
    stone = site.part("南翼 · 遮阳板", FRAME)
    steel = site.part("南翼 · 铝合金包边", WHITE)
    seam = site.part("南翼 · 遮阳板分缝", JOIN)
    x = (left+right)*.5
    w = right-left+.086
    for j in range(start, stop):
        for i, rise in enumerate((1.589, 3.172, 4.247)):
            z = SOFFIT+RISE*j+rise
            thick = .287 if i==0 else .201
            slab(stone, x, -13.669, w, 1.577, z-thick/2, z+thick/2)
            if not web:
                slab(steel, x, -14.452, w+.039, .084, z-thick*.531, z+thick*.501)
                n = round(w/MODULE)
                for k in range(1, n):
                    slab(seam, x+w*(k/n-.5), -13.734, .019, 1.551,
                         z-thick*.538, z+thick*.429)


def office_bay(web, south, floors):
    """One linked office stack, finished independently on each elevation."""
    kit = Repeat("南翼 · 办公单元" if south else "北翼 · 办公单元")
    post = kit.part("竖肋", WHITE)
    w = MODULE
    slab(post, -w/2+.173, -.174, .346, .447, .056, floors*RISE+.056)
    if web:
        return kit
    shadow = kit.part("窗扇", DARK)
    glass = kit.part("窗面", BLUE)
    frame = kit.part("窗框", JOIN)
    for i in range(floors):
        z = i*RISE
        slab(glass, .173, -.093, w-.338, .257, z+.649, z+RISE-.576)
        slab(shadow, .173, -.153, w-.286, .217, z+2.714, z+2.802)
        slab(frame, .173, -.166, .052, .211, z+.651, z+RISE-.555)
        slab(frame, .173, -.173, w-.32, .229, z+.551, z+.721)
        slab(frame, .173, -.154, w-.332, .203, z+RISE-.641, z+RISE-.493)
    return kit


def upper(site, web):
    """Give each office wing its own screen depth at the same floor levels."""
    walls = site.part("双翼 · 混凝土板", WHITE)
    glass = site.part("双翼 · 窗带", DARK)
    fascia = site.part("双翼 · 层间梁", FRAME)
    soffit = site.part("双翼 · 架空层顶板", "tvSteel")
    joints_part = site.part("双翼 · 挂板缝", JOIN)
    strip = site.part("北翼 · 压檐", WHITE)
    floor = site.part("双翼 · 屋顶平台", CEMENT)
    slats = Part("屋面 / 廊架 · 遮阳格栅", WHITE)
    slab(slats, 0, 0, 1.016, DEPTH-SLOT-.366, -.294, .128)
    positions = []
    for s in SIDES:
        south = s<0
        face_y = -12.978 if south else 13.915
        inner = s*SLOT
        groups = ((0, 37, 6), (37, 42, 2), (42, 51, 6)) if south else ((0, 51, 6),)
        stacks = {n: office_bay(web, south, n) for n in sorted({n for _, _, n in groups})}
        for i, k, n in groups:
            for j in range(i, k):
                stacks[n].poses.append(placement((WEST+(j+.5)*MODULE, face_y, SOFFIT), 0 if south else pi))
        for kit in stacks.values():
            kit.link()
        if not south:
            for j in range(6):
                z = SOFFIT+RISE*j
                slab(strip, 0, 14.043, END*2-.928, .417, z-.017, z+.562)
                slab(strip, 0, 14.101, END*2-.822, .661, z+.082, z+.399)
                slab(fascia, 0, 14.169, END*2-.845, .504, z+2.93, z+3.115)
        # A continuous lower band turns into two separate piers at the loggia.
        spans = ((WEST, LEFT, 0, 37), (RIGHT, -WEST, 42, 51)) if south else ((WEST, -WEST, 0, 51),)
        if south:
            slab(glass, 0, (face_y+inner)/2, -2*WEST+.096, abs(face_y-inner), SOFFIT+.256, SILL-.139)
            slab(floor, 0, -8.918, -2*WEST+.191, 10.755, SILL-.236, SILL+.009)
            louvre_bank(site, web, WEST, -WEST, 0, 2)
            louvre_bank(site, web, WEST, LEFT, 2, 7)
            louvre_bank(site, web, RIGHT, -WEST, 2, 7)
        else:
            slab(strip, 0, 14.064, -2*WEST+.184, .614, 36.015, 36.66)
        slab(soffit, 0, s*(SLOT+DEPTH)/2, 2*END-.227, DEPTH-SLOT-.172, SOFFIT, SOFFIT+.713)
        slab(walls, 0, s*(DEPTH-.27), END*2-.456, .543, SOFFIT+.019, SOFFIT+.705)
        for a, b, i, k in spans:
            x, w = (a+b)/2, b-a
            low = SILL-.209 if south else SOFFIT+.36
            slab(glass, x, (face_y+inner)/2, w+.034, abs(face_y-inner), low, ROOF-.272)
            slab(floor, x, (face_y+inner)/2, w+.103, abs(face_y-inner)+.215, ROOF-.397, ROOF+.017)
            slab(walls, x, s*(DEPTH-.283), w+.213, .571, TOP-.708, TOP-.013)
            slab(walls, x, s*(SLOT+.211), w+.191, .459, TOP-.667, TOP-.014)
            slab(fascia, x, s*(SLOT+.281), w+.092, .521, ROOF-.242, ROOF+.643)
            slab(fascia, x, s*(abs(face_y)-.111), w+.133, .471, ROOF-.273, ROOF+.568)
            for j in range(i, k):
                positions.append(placement((WEST+(j+.5)*MODULE, s*(SLOT+DEPTH)/2, TOP-.287)))
            if not web:
                for j in range(i+3, k, 6):
                    u = WEST+(j+.5)*MODULE
                    for y in (s*(SLOT+.342), s*(abs(face_y)-.391)):
                        slab(fascia, u, y, .268, .328, ROOF-.013, TOP-.234)
                joints(joints_part, Front((x+w*s/2, s*(DEPTH+.0025)), (x-w*s/2, s*(DEPTH+.0025))),
                       TOP-.663, TOP-.029, spacing=MODULE)
        for sign in SIDES:
            x = sign*END
            slab(walls, x-sign*.292, s*(SLOT+DEPTH)/2, .584, DEPTH-SLOT, SOFFIT-.013, TOP)
            if not web:
                face = Front((x, s*(SLOT+DEPTH)/2-sign*(DEPTH-SLOT-.098)/2),
                             (x, s*(SLOT+DEPTH)/2+sign*(DEPTH-SLOT-.098)/2))
                joints(joints_part, face, SOFFIT+.019, TOP-.034, 7)
    for u, sign in ((LEFT, 1), (RIGHT, -1)):
        slab(walls, u+.019*sign, -(DEPTH+SLOT)/2, .528, DEPTH-SLOT+.064, SILL-.019, TOP)
        if not web:
            x = u+.283*sign
            joints(joints_part, Front((x, -(DEPTH+SLOT)/2-sign*(DEPTH-SLOT)/2),
                                      (x, -(DEPTH+SLOT)/2+sign*(DEPTH-SLOT)/2)), SILL+.023, TOP-.052, 5)
    slats.instance(positions)


def atrium(site, web):
    """Recess the glass links between the office wings. Leave the south loggia open."""
    fill = site.part("中庭 · 交通核", GLASS)
    steel = site.part("中庭 · 跨层梁", "tvSteel")
    trim = site.part("中庭 · 压顶", FRAME)
    pane = site.part("中庭 · 天窗", BLUE)
    sky = site.part("中庭 · 钢框", JOIN)
    slots = site.part("中庭 · 玻璃扶栏", GLASS)
    slab(fill, 0, .025, 67.063, 7.432, 8.41, ROOF+.176)
    for s in SIDES:
        x = s*33.511
        glazed(site, web, Front((x, -s*3.634), (x, s*3.634)), 9.159, 37.596, 7, "中庭", panes=8)
        for j in range(7):
            z = 9.147+4.003*j
            slab(steel, s*33.546, .015, .379, 7.465, z, z+.378)
        for v in SIDES:
            y = v*SLOT
            glazed(site, web, Front((s*35.481+s*v*1.955, y), (s*35.481-s*v*1.955, y)),
                   SOFFIT+.094, ROOF+.209, 6, "中庭", panes=3)
    glazed(site, web, Front((LEFT, -3.682), (RIGHT, -3.682)), SILL-.041, ROOF+.49, 4, "凹廊")
    slab(steel, (LEFT+RIGHT)/2, -3.614, RIGHT-LEFT+.138, .648, ROOF+.377, ROOF+1.067)
    for j in range(3):
        z = SILL+RISE*(j+1)
        slab(steel, (LEFT+RIGHT)/2, -3.709, RIGHT-LEFT+.089, .437, z-.123, z+.254)
    slab(slots, (LEFT+RIGHT)/2, -12.918, RIGHT-LEFT+.078, .075, SILL-.065, SILL+.926)
    slab(sky, (LEFT+RIGHT)/2, -12.911, RIGHT-LEFT+.147, .109, SILL+.874, SILL+1.003)
    if not web:
        for j in range(1, 7):
            slab(sky, LEFT+(RIGHT-LEFT)*j/7, -12.955, .075, .128, SILL-.025, SILL+.965)
    for x, w in ((-23.214, 12.311), (24.127, 17.782)):
        slab(trim, x, -.361, w, 9.871, ROOF-.192, TOP-2.137)
        slab(steel, x, -.364, w+.283, 10.201, TOP-2.151, TOP-1.971)
        slab(trim, x, -.364, w-.078, 9.862, TOP-2.017, TOP-1.886)
        if not web:
            for sign in SIDES:
                slab(steel, x+sign*(w/2-.617), -.371, .133, 8.807, TOP-1.983, TOP-1.818)
    slab(pane, 1.394, -.037, 27.243, 7.267, ROOF+.118, ROOF+.563)
    for s in SIDES:
        slab(sky, 1.376+s*13.601, -.009, .298, 7.317, ROOF+.226, ROOF+.688)
    for j in range(5):
        slab(steel, 1.403, (j-2)*1.788, 27.372, .115, ROOF+.372, ROOF+.617)
    for j in range(1, 12):
        slab(sky, 1.396+(j-6)*2.263, -.041, .077, 7.321, ROOF+.419, ROOF+.631)


def rear(site, web):
    """Narrow openings below the north office wing face the running track."""
    wall = site.part("北台 · 混凝土板", WHITE)
    roof = site.part("北台 · 平台", CEMENT)
    post = site.part("北台 · 翼柱", FRAME)
    dark = site.part("北台 · 门窗", DARK)
    seam = site.part("北台 · 分缝", JOIN)
    x0, x1, y = -34.521, 37.246, 13.211
    slab(wall, (x0+x1)/2, 4.852, x1-x0, 16.718, .029, TERRACE)
    slab(roof, (x0+x1)/2, 4.876, x1-x0+.232, 16.884, TERRACE-.126, TERRACE+.038)
    slab(wall, 1.314, 8.696, 71.379, 8.663, TERRACE-.017, SOFFIT+.289)
    for i in range(48):
        x = x0+1.194+i*1.473
        slab(dark, x, y+.018, 1.185, .224, FIRST+1.054, TERRACE-.901)
        if i%5==3 or i>=38:
            slab(dark, x, 13.074, .855 if i<38 else 1.142, .288, TERRACE+1.064, SOFFIT-.713)
        if i in (3, 7, 13, 18, 24, 31, 35, 38, 41, 44, 46):
            slab(dark, x, y+.082, 1.475, .258, .034, 3.217)
        if not web:
            slab(seam, x, y+.127, .073, .118, FIRST+1.032, TERRACE-.772)
            slab(seam, x, y+.131, 1.203, .102, TERRACE-1.734, TERRACE-1.648)
    for s in SIDES:
        x = x0 if s<0 else x1
        slab(post, x-s*.369, y-.42, .912, .905, .018, SOFFIT+.167)
        slab(dark, x+s*.029, 11.517, .237, 2.379, 5.596, 8.142)
        if not web:
            f = Front((x, 4.836-8.27*s), (x, 4.836+8.27*s))
            joints(seam, f, .073, TERRACE-.277, 2)
    if not web:
        joints(seam, Front((x1, y), (x0, y)), .089, TERRACE-.233, 2)
        joints(seam, Front((37.001, 13.0275), (-34.373, 13.0275)), TERRACE+.131, SOFFIT-.113)
    for i in range(6):
        x = -33.872+i*8.514
        slab(wall, x, 4.368, .877, 1.191, TERRACE-.185, SOFFIT+.107)


def lobby(site, web):
    """Cut the angled museum entrance back under the long cantilever."""
    wall = site.part("校史馆 · 干挂板", WHITE)
    post = site.part("校史馆 · 前柱", FRAME)
    pane = site.part("校史馆 · 暗窗", DARK)
    steel = site.part("校史馆 · 铝框", JOIN)
    fascia = site.part("校史馆 · 线脚", CEMENT)
    ceiling = site.part("校史馆 · 吊顶", "brownAshlar")
    low = [(-30.751, -13.316), (-1.053, -13.316), (8.569, -6.132),
           (37.223, -6.132), (37.223, .646), (-30.751, .646)]
    wall.prism(low, .019, FIRST+.166)
    glazed(site, web, Front(low[1], low[2]), .145, FIRST, 1, "校史馆入口", panes=9, colour=DARK)
    glazed(site, web, Front(low[2], low[3]), .096, FIRST+.028, 1, "校史馆入口", colour=DARK)
    glazed(site, web, Front(low[3], low[4]), .111, FIRST, 1, "校史馆入口", colour=GLASS)
    slab(ceiling, 17.893, -9.912, 39.292, 8.222, FIRST-.135, FIRST+.039)
    slab(fascia, 18.162, -10.031, 39.421, 8.452, FIRST-.016, FIRST+.159)
    for i in range(4):
        slab(post, 8.607+i*8.566, -12.078, .917, .984, .022, FIRST+.117)
    for x in (-16.77, -13.868):
        slab(pane, x, -13.371, 2.807, .211, 1.083, FIRST-.725)
    slab(pane, -27.383, -13.362, 2.879, .195, .038, 3.093)
    slab(fascia, 8.126, -8.679, 59.384, 10.229, FIRST+.01, TERRACE+.027)
    slab(wall, 8.122, -8.733, 59.261, 10.503, FIRST+.033, FIRST+1.773)
    wall.prism([(-21.483, -13.9675), (37.793, -13.9675), (37.793, -3.5465),
                (-12.297, -3.5465), (-12.297, -9.8565), (-21.483, -9.8565)], 7.788, 10.978)
    slab(wall, -9.159, -9.321, 22.687, 9.279, FIRST+.136, TERRACE+.033)
    slab(wall, 7.181, -9.279, 1.828, 9.343, FIRST+.132, TERRACE+.073)
    # Vertical lights break the low, solid wall at the western end.
    for x in (-15.99, -13.417):
        slab(pane, x, -13.974, 2.479, .263, FIRST+1.144, TERRACE-.591)
    slab(pane, 4.281, -13.842, 3.147, .214, FIRST+1.599, 7.926)
    glazed(site, web, Front((8.107, -13.818), (37.776, -13.818)), FIRST+1.649, 7.981,
           1, "会议室", panes=19)
    glazed(site, web, Front((37.735, -13.717), (37.735, -4.981)), FIRST+1.696, 7.954,
           1, "会议室", panes=6)
    slab(steel, 8.114, -13.784, 59.347, .248, 10.918, 11.108)
    slab(pane, 11.745, -8.191, 49.987, 9.858, 10.721, SOFFIT+.297)
    glazed(site, web, Front((-13.163, -13.116), (36.684, -13.116)), 10.715, SOFFIT+.248,
           1, "三层 · 横窗", panes=35)
    glazed(site, web, Front((36.747, -13.067), (36.747, -3.391)), 10.681, SOFFIT+.179,
           1, "三层 · 横窗", panes=7)
    if web:
        return
    for j in range(6):
        x = (j-2.5)*.588
        for a in (-.055, .055):
            slab(steel, 12.057+x+a, -6.375, .049, .267, 1.006, 1.688)
    for j in range(56):
        slab(fascia, -1.147+.693*j, -9.973, .087, 8.128, FIRST-.179, FIRST-.048)
    joints(steel, Front((-21.405, -13.9845), (37.701, -13.9845)), FIRST+.046, FIRST+1.754)
    joints(steel, Front((-21.384, -13.9675), (37.703, -13.9675)), 7.866, 10.891)
    joints(steel, Front((-30.741, -13.316), (-1.056, -13.316)), .158, FIRST-.184)
    for j in range(4):
        z = 6.507+j*.46
        slab(steel, -14.709, -14.108, 5.032, .174, z, z+.067)
        slab(steel, 4.191, -13.944, 3.171, .084, z, z+.087)


def garden(site, web):
    """West stair. A broad planted seat occupies three treads beside the walk."""
    wall = site.part("西花园 · 梯侧板", WHITE)
    step = site.part("西花园 · 台阶", CEMENT)
    tread = site.part("西花园 · 坐阶", FRAME)
    lawn = site.part("西花园 · 种植带", "pineNeedles")
    cap = site.part("西花园 · 栏板顶", JOIN)
    glass = site.part("西花园 · 门厅", GLASS)
    mullion = site.part("西花园 · 铝框", DARK)
    x0, x1 = -41.221, -21.353
    y0, y1 = -13.883, -6.107
    slab(glass, -36.439, -1.357, 21.183, 9.492, .026, TERRACE-.094)
    parapet = TERRACE+1.093
    for a, b, count, cap_z in (((-47.022, -6.069), (-26.011, -6.069), 19, parapet),
                               ((-47.019, 3.427), (-47.019, -6.105), 9, parapet-.012),
                               ((-26.046, 3.351), (-47.019, 3.351), 18, parapet-.019)):
        face = Front(a, b)
        glazed(site, web, face, .124, cap_z, 2, "西花园", panes=count)
        face.box(cap, face.width/2, TERRACE+.122, face.width+.126, .248, .125, .134)
    slab(cap, -36.449, -1.368, 21.169, 9.483, TERRACE-.21, TERRACE+.082)
    slab(tread, -36.426, -1.364, 20.896, 9.063, TERRACE, TERRACE+.111)
    for y in (-.556, -5.861):
        slab(mullion, -47.302, y, .447, .204, .036, 6.974)
    slab(mullion, -47.258, -3.231, .62, 5.597, 6.897, 7.099)
    slab(mullion, -47.199, -3.227, .422, 5.594, 3.653, 3.865)
    slab(wall, -26.884, 2.875, 13.994, .62, TERRACE-.172, TERRACE+1.214)
    slab(cap, -26.888, 2.883, 14.081, .721, TERRACE+1.151, TERRACE+1.278)
    slab(wall, -19.562, -1.087, 12.735, 9.983, TERRACE-.166, SOFFIT+.197)
    glazed(site, web, Front((-22.925, -6.091), (-13.203, -6.091)), TERRACE+.041, SOFFIT-.027, 1,
           "三层 · 平台入口", panes=8)
    glazed(site, web, Front((-25.921, 3.823), (-25.921, -6.195)), TERRACE+.015, SOFFIT+.13, 1,
           "三层 · 退台")
    for x in (-34.389, -25.791):
        slab(wall, x, -12.198, .946, .974, .027, SOFFIT+.225)
        slab(wall, x, -5.494, .965, .961, TERRACE-.104, SOFFIT+.143)
    outline = [(x0-.055, .021), (-18.827, .021), (-18.827, 10.839), (x1, 10.839), (x0-.055, 1.432)]
    upright(wall, 0, outline, y0, y0+.541)
    # Separate continuous pedestrian path and sitting steps beneath the overhang.
    rise = TERRACE-LOW
    for rows, lo, hi, part in ((18, y0+.437, -9.214, tread), (27 if web else 54, -9.214, y1, step)):
        dx = (x1-x0)/rows
        for j in range(rows):
            x = x0+(j+.5)*dx
            z = LOW+rise*(j+1)/rows
            slab(part, x, (lo+hi)/2, dx, hi-lo, .032, z)
            if part is tread:
                slab(lawn, x, (lo+hi)/2, dx*.488, hi-lo-.051, z-.036, z+.022)
    slab(step, -42.089, -9.974, 1.811, 7.971, .015, .174)
    slab(tread, -43.357, -10.035, .821, 8.144, .027, .108)
    slab(cap, -21.209, -9.993, .634, 7.024, TERRACE-.142, TERRACE+.048)
    if web:
        return
    for i in range(30):
        t = (i+.5)/30
        h = 1.441+t*9.387
        slab(cap, x0+(x1-x0)*t, y0, .027, .04, .093, h)
    slab(glass, -30.887, -13.928, 2.667, .158, .421, 3.258)
    slab(mullion, -30.885, -14.031, .082, .119, .391, 3.279)
    for i in range(17):
        slab(cap, -47.036, -5.959+i*.552, .104, .049, .124, TERRACE-.081)


def auditorium(site, web):
    """The auditorium widens towards the campus. A diagonal wall shelters its door."""
    wall = site.part("报告厅 · 混凝土板", WHITE)
    roof = site.part("报告厅 · 屋面", CEMENT)
    lip = site.part("报告厅 · 女儿墙", "tvSteel")
    glass = site.part("报告厅 · 侧门", DARK)
    rib = site.part("报告厅 · 分缝", JOIN)
    l, r = -64.748, -16.985
    a, b = (l, 12.191), (-42.881, 6.333)
    perimeter = [a, b, (-36.918, 6.333), (-36.918, 3.231), (r, 3.231),
                 (r, 27.096), (l, 27.096)]
    edge = Front(a, b)
    # Recess the masonry behind the opening, keeping the upper spandrel continuous.
    notch = [edge.point(u, 0, d)[:2] for u, d in ((7.446, 0), (8.261, -2.925),
                                                  (18.803, -2.925), (18.803, 0))]
    wall.prism([a, *notch, *perimeter[1:]], .017, 6.687)
    wall.prism(perimeter, 6.687, TERRACE-.244)
    roof.prism(perimeter, TERRACE-.244, TERRACE+.022)
    for i, (u, v) in enumerate(zip(perimeter, perimeter[1:]+perimeter[:1])):
        face = Front(u, v)
        spans = ((0, 19.063), (23.259, face.width)) if i==4 else ((0, face.width),)
        for start, end in spans:
            face.box(lip, (start+end)/2, TERRACE+.309, end-start+.074, .271, .761, -.057)
            if not web:
                face.box(rib, (start+end)/2, TERRACE+.682+i*.002, end-start+.093, .343, .073, -.044)
        if i and not web:
            joints(rib, face, .097, TERRACE-.284, 2)
    slot = Front(notch[1], notch[2])
    slot.box(glass, slot.width-1.634, 2.354, 2.944, .215, 4.538, .033)
    for f in (-1, 0, 1):
        slot.box(rib, slot.width-1.634+f*1.377, 2.271, .121, .285, 4.434, .109)
    for j in range(3):
        edge.box(roof, 16.717, .125+j*.137, 4.121, 3.8-j*.888, .186+j*.207, -1.246-.444*j)
    # Fold the service stair back to the garden roof behind the hall.
    count = 13 if web else 26
    slab(roof, -7.764, 22.114, 1.766, 9.542, .022, FIRST-.013)
    for s in SIDES:
        y = 22.076+s*2.419
        run = 8.425
        lo, hi = (LOW, FIRST) if s<0 else (FIRST, TERRACE)
        for i in range(count):
            x = -12.796-s*run*((i+.5)/count-.5)
            slab(roof, x, y, run/count, 4.115, .031, lo+(hi-lo)*(i+1)/count)
        slab(wall, -12.861, y, 8.441, 4.151, .021, .087)
        if not web:
            lip.beam((-12.796+s*run/2, y+1.98*s, lo+.255),
                     (-12.796-s*run/2, y+1.98*s, hi+.142), .23, .526)
    slab(wall, -12.96, 22.058, 8.593, .434, .043, TERRACE+.357)
    slab(lip, -7.027, 22.119, .24, 9.491, FIRST-.258, FIRST+1.028)
    # Lawn strips behind the glass hall, directly below the elevated west wing.
    garden = site.part("报告厅 · 低屋顶绿化", "pineNeedles")
    for x, w in ((-41.001, 6.873), (-31.302, 10.873)):
        slab(lip, x, 24.118, w, 4.236, TERRACE-.073, TERRACE+.271)
        slab(garden, x, 24.126, w-.286, 3.907, TERRACE+.188, TERRACE+.303)
    if not web:
        for i in range(36):
            x = (i+.5)*edge.width/36
            bottom = 6.681 if 7.446<x<18.803 else .116
            edge.box(rib, x, (bottom+TERRACE-.346)/2, .027, .044, TERRACE-.346-bottom, .012)
        for i in range(7):
            slot.box(rib, (i+.5)*slot.width/10, 3.462, .037, .045, 6.396)
        for i in range(6):
            slab(rib, -52.071+i*5.371, 20.178, .038, 12.936, TERRACE-.022, TERRACE+.043)


def yard(site, web):
    path = [(-65.534, 10.769), (-48.318, 3.903), (-48.318, -6.887), (-44.685, -6.887),
            (-44.685, -14.873), (38.432, -14.873), (38.432, 15.136), (-6.657, 15.136),
            (-6.657, 27.911), (-65.534, 27.911)]
    base = Part("武工程综合楼 / 台基", "paleGranite")
    base.prism(path, -6, LOW)
    base.finish()["terrain_skirt"] = True
    if not web:
        joints_part = site.part("前场 · 分缝", CEMENT)
        for i in range(9):
            slab(joints_part, 4.637+i*3.882, -10.383, .058, 8.664, .033, .061)


def build(web=False):
    site = Assembly("武工程综合楼")
    yard(site, web)
    upper(site, web)
    atrium(site, web)
    rear(site, web)
    lobby(site, web)
    garden(site, web)
    auditorium(site, web)
    return site.finish()
