"""湖北经济学院香帅楼 · 创意产业教研与实训大楼，南向，单位米。

The university records 23 floors and 108 m. Register the Tripo study
by its canopy and ridge, excluding the spurious podium below the canopy.
The photographs show 15 upright ribs on the south face and six beyond
each corner. The stepped shoulders follow their tops, leaving an open
roof well as in the aerial view. The less visible north facade repeats the
south mullion pitch, with the second sign inferred from the campus plan.
"""

from math import cos, pi, sin, sqrt, tau

from gardens import Assembly, loft, slab
from industrial import copies, lettering
from mesh import Part, placement
from tower import raised_inscription, upright

REFERENCE = (115.66, -76, (.103, .428, -7.66))
DIRECTION = (.794, -1, .198)
DETAILS = (
    ("crest", "南立面 · 校名与凤凰校徽", (-.23, -14.57, 95.76), (.236, -1, -.074), 30.18),
    ("portal", "南门 · 拉杆雨篷与玻璃门厅", (0, -16.4, 4.942), (-.461, -1, .205), 25.856),
    ("crown", "东南角 · 逐级下折的银色竖肋", (1.38, .164, 99.256), (.86, -1, .87), 57.954),
)
SUN = (-.261, .873, -.861)
EXPOSURE = -.19
BACKDROP = (.728, .742, .729, 1)

SIDES = (-1, 1)
TOP = 108
PITCH = 2.154
FACE = 7*PITCH
CUT = 8.326
HALF = FACE+CUT
DEPTH = 15.03
END = DEPTH-CUT
SETBACK = .61
# Offset each of the eight glass planes by the same normal distance.
X = HALF-SETBACK
Y = DEPTH-SETBACK
A = FACE-(sqrt(2)-1)*SETBACK
B = END-(sqrt(2)-1)*SETBACK
APRON = .369
FIRST = 5.717
STEP = 4.166
LEVELS = [FIRST+j*STEP for j in range(23)]
DECK = 102.343
DROP = 12.672
CLIP = 91.633


def octagon(x, y, a, b):
    return [(-a, -y), (a, -y), (x, -b), (x, b), (a, y), (-a, y), (-x, b), (-x, -b)]


def tower(site, web):
    glass = site.part("塔身 · 蓝灰玻璃幕墙", "wtGlass")
    base = site.part("塔身 · 首层玻璃", "deepGlass")
    head = site.part("塔身 · 天光带", "tvGlass")
    plan = octagon(X, Y, A, B)
    base.prism(plan, APRON-.069, FIRST+.039)
    # Only the east and west planes retreat at the shoulders. The long
    # glass faces stay vertical behind the rounded ends of the ribs.
    rings = []
    for z, x in ((FIRST, X), (CLIP, X), (DECK, FACE+.435)):
        rings.append([(u, v, z) for u, v in octagon(x, Y, A, X+B-x)])
    loft(glass, rings)
    for s in SIDES:
        slab(head, 0, s*(Y-.357), 2*A+.029, .702, DECK-.269, TOP-1.314)
    # Floor-edge panels and their curtain-wall transoms are instanced
    # together. The very top courses stop short of the sloped ends.
    kit = Assembly("标准层")
    bands = kit.part("窗下衬板", "tvGlass")
    frame = kit.part("通长横梃", "deepGlass")
    end = kit.part("端窗 · 楼板带", "jhWindow")
    at = ((0, .099),) if web else ((-.693, .082), (0, .096), (1.162, .061), (2.301, .059))
    for s in SIDES:
        slab(bands, 0, s*(Y-.023), 2*A+.072, .117, -.688, .049)
        slab(end, s*(X-.024), 0, .118, 2*B+.032, -.681, .031)
        for z, h in at:
            slab(frame, 0, s*(Y+.036), 2*A+.113, .109, z-h/2, z+h/2)
            slab(frame, s*(X+.037), 0, .119, 2*B+.075, z-h*.519, z+h*.519)
        for t in SIDES:
            x, y = s*(A+X)/2, t*(B+Y)/2
            length = sqrt(2)*(X-A)
            bands.box((x-s*.011, y-t*.011, -.313), (length+.036, .109, .741), -s*t*pi/4)
            for z, h in at:
                frame.box((x+s*.031, y+t*.031, z+.007),
                          (length+.071, .111, h*.978), -s*t*pi/4)
    copies(kit, [placement((0, 0, z)) for z in LEVELS if z+2.36 < CLIP])
    trim = site.part("塔身 · 肩部横梃", "deepGlass")
    rail = site.part("塔身 · 高区衬板", "tvGlass")
    mullions = site.part("塔身 · 竖向窗框", "jhWindow")
    for s in SIDES:
        for i in range(-14, 15):
            if web and i%2 == 0:
                continue
            slab(mullions, i*PITCH/2, s*(Y+.045), .073 if web else .066, .158,
                 APRON-.047, DECK-.029)
        for z in LEVELS[-2:]:
            slab(rail, 0, s*(Y-.024), 2*A, .126, z-.686, z+.019)
            for u, h in at:
                slab(trim, 0, s*(Y+.033), 2*A+.085, .123, z+u-h/2, z+u+h/2)
        # One stripe across the short glazed elevation at the ninth storey.
        slab(trim, s*(X+.085), 0, .223, 2*B+.197, LEVELS[7]-.583, LEVELS[7]+.929)
        for i in range(-6, 7):
            slab(mullions, s*(X+.053), i*B/6, .159, .084, APRON-.059, CLIP+.063)
        if web:
            continue
        for t in SIDES:
            for i in range(1, 12, 2):
                u = i/12
                x, y = A+(X-A)*u, Y-(Y-B)*u
                h = DECK-1.004-u*(DECK-CLIP)
                mullions.box((s*(x+.039), t*(y+.039), (h+APRON)/2),
                             (.073, .153, h-APRON+.04), -s*t*pi/4)
        for z in (FIRST-2.328, FIRST-1.267, 100.427, 101.687, 103.232):
            slab(trim, 0, s*(Y+.028), 2*A+.069, .124, z-.054, z+.039)
        for z in (1.168, 2.294, 3.457, 4.732, 91.455, 92.334, 93.386):
            inset = max(0, z-CLIP)
            slab(trim, s*(X+.029+.065*min(1, 2*inset)), 0, .126,
                 2*B+.04-1.722*inset, z-.045, z+.038)
        for i in range(1, 11):
            z = CLIP+i*1.021
            length = X-A-(X-FACE-.435)*(z-CLIP)/(DECK-CLIP)
            for t in SIDES:
                trim.box((s*(A+length/2+.038), t*(Y-length/2+.038), z),
                         (sqrt(2)*length+.044, .138, .069), -s*t*pi/4)
    if not web:
        vent_windows()


def vent_windows():
    """A few individual upper-hung vents interrupt the repetitive grid."""
    kit = Assembly("外开窗")
    sash = kit.part("金属边框", "bridgeSteel")
    pane = kit.part("内凹反光玻璃", "deepGlass")
    for x in (-.414, .414):
        sash.beam((x, -.264, .016), (x, -.073, 1.088), .052, .096)
    for y, z in ((-.264, .03), (-.026, 1.069)):
        sash.box((0, y, z), (.856, .124, .05))
    pane.beam((0, -.267, .036), (0, -.082, 1.08), .805, .052)
    poses = []
    for s in SIDES:
        for i, j in ((-3, 4), (-2, 12), (2, 14), (0, 17), (3, 19), (-4, 19)):
            poses.append(placement((s*X, s*(i+.5)*B/6, LEVELS[j]+1.161), s*pi/2))
        for i, j in ((-7, 3), (2, 5), (1, 11), (-6, 14), (9, 17), (-4, 18), (6, 19)):
            poses.append(placement(((i+.5)*PITCH/2, s*Y, LEVELS[j]+1.164), pi if s>0 else 0))
    copies(kit, poses)


def bend(part, side, reach, height, bottom, width, depth, tip, n):
    """Unbroken aluminium return from a vertical web into the roof."""
    radius = 2.174
    path = [(-reach, bottom)]
    for i in range(n+1):
        t = i*pi/(2*n)
        path.append((-reach+radius-radius*cos(t), height-radius+radius*sin(t)))
    path.extend([(-tip, height), (-tip, height-depth)])
    for i in reversed(range(n+1)):
        t = i*pi/(2*n)
        path.append((-reach+radius-(radius-depth)*cos(t),
                     height-radius+(radius-depth)*sin(t)))
    path.append((-reach+depth, bottom))
    upright(part, 1, [(side*y, z) for y, z in path], -width/2, width/2)


def ribs(web):
    # Central bays stop at the main canopy. The ribs clear the roof well
    # instead of filling it with a large slab.
    for kind, positions in enumerate((range(-4, 5), (-7, -6, -5, 5, 6, 7))):
        kit = Assembly("明框 · 南北立面")
        fin = kit.part("银色弯肋", "tvWhite")
        fin.smooth_angle = 36
        joint = kit.part("拼接缝", "bridgeSteel")
        for s in SIDES:
            bend(fin, s, DEPTH, TOP, .048 if kind or s<0 else 4.639,
                 .358, .814, 11.939, 4 if web else 14)
            if not web:
                for z in LEVELS[1::2]:
                    joint.box((0, -s*(DEPTH-.011), z+.124), (.364, .056, .031))
        copies(kit, [placement((i*PITCH, 0, 0)) for i in positions])
    # Six pairs of fins progressively descend the four broad chamfers.
    for i in range(1, 7):
        kit = Assembly(f"斜肩 · 第{i}列")
        fin = kit.part("铝板折肋", "tvWhite")
        fin.smooth_angle = 36
        joint = kit.part("拼接缝", "bridgeSteel")
        u = i/6
        reach = DEPTH-CUT*u
        height = TOP-DROP*u
        for s in SIDES:
            bend(fin, s, reach, height, .046, .349 if i<6 else .546,
                 1.031, reach-3.227, 4 if web else 14)
            if not web:
                for z in LEVELS[1::2]:
                    if z < height-2.8:
                        joint.box((0, -s*(reach-.019), z+.124), (.355, .069, .031))
        copies(kit, [placement((s*(FACE+CUT*u), 0, 0)) for s in SIDES])


def shoulder(site, web):
    ends = site.part("折肩 · 八角端框", "tvWhite")
    panel = site.part("折肩 · 护板", "paleGranite")
    seams = site.part("折肩 · 咬边", "bridgeSteel")
    lintel = site.part("折肩 · 端部玻璃", "tvGlass")
    # A clipped upper edge is visible inside the last fin. Keep the small
    # triangular return separate from the sloping panels above.
    for s in SIDES:
        side = 1 if s > 0 else 3
        upright(lintel, side, [(-B, CLIP-.42), (-B, CLIP+.064), (-3.612, 94.234),
                         (3.612, 94.234), (B, CLIP+.064), (B, CLIP-.42)],
                -X-.119, -X+.554)
        arch = [(-END-.141, 90.52), (-B+.237, 90.52), (-3.497, 94.06),
                (3.497, 94.06), (B-.237, 90.52), (END+.141, 90.52),
                (END+.141, 95.319), (-END-.141, 95.319)]
        upright(ends, side, arch, -HALF-.271, -X+.474)
        for v in SIDES:
            slab(ends, s*(HALF-.381), v*(B+.175), 1.122, .487, .043, 91.421)
        # The thin seams over the opposing pitched faces guide the eye
        # across each bend. Leave the slots behind the ribs open to light.
        rings = []
        for i in reversed(range(7)):
            t = i/6
            x = FACE+CUT*t
            z = TOP-DROP*t
            half = DEPTH-CUT*t-1.775
            rings.append([(s*(x+w), s*y, z-.184) for w, y in
                          ((-1.889, -half), (.058, -half), (.058, half), (-1.889, half))])
        loft(panel, rings)
        if not web:
            for i in range(6):
                u, v = i/6, (i+1)/6
                x = s*(FACE+CUT*v+.038)
                y = DEPTH-CUT*v-2.184
                z = TOP-DROP*v-.164
                slab(seams, x, 0, .123, 2*y, z-.118, z+.051)
                for k in range(-3, 4):
                    a = (s*(FACE+CUT*u+.058), k*1.091, TOP-DROP*u-.169)
                    b = (s*(FACE+CUT*v+.069), k*1.091, TOP-DROP*v-.179)
                    seams.beam(a, b, .047, .042)


def roof(site, web):
    coping = site.part("屋顶 · 女儿墙", "paleGranite")
    rail = site.part("屋顶 · 压顶与护栏", "bridgeSteel")
    well = site.part("屋顶 · 防水层", "deck")
    shaft = site.part("屋顶 · 设备层", "tvWhite")
    fan = site.part("屋顶 · 散热器", "tvSteel")
    blade = site.part("屋顶 · 百叶", "deepGlass")
    pipe = site.part("屋顶 · 管线", "oldOchre")
    slab(well, 0, 0, 29.166, 28.272, DECK-.111, DECK+.066)
    for s in SIDES:
        slab(coping, 0, s*13.324, 29.74, .497, DECK-.255, TOP-.767)
        slab(coping, s*14.432, 0, .589, 26.423, DECK-.271, TOP-.782)
        slab(rail, 0, s*13.326, 29.628, .563, TOP-.796, TOP-.607)
        slab(rail, s*14.435, 0, .651, 26.295, TOP-.803, TOP-.619)
        if not web:
            for i in range(-5, 6):
                slab(rail, i*2.297, s*10.766, .073, .079, DECK+.053, DECK+1.192)
            for z in (.546, 1.149):
                slab(rail, 0, s*10.766, 23.037, .071, DECK+z-.043, DECK+z+.019)
    slab(shaft, -2.342, 5.791, 22.386, 6.314, DECK+.017, 105.512)
    slab(coping, -2.342, 5.791, 22.614, 6.556, 105.458, 105.741)
    for i in range(4):
        x = -10.774+i*5.623
        slab(blade, x, 2.591, 3.411, .225, DECK+.774, 104.982)
        if not web:
            for j in range(7):
                slab(rail, x, 2.482, 3.432, .163, 103.24+j*.249, 103.305+j*.249)
    for s in SIDES:
        x = 11.598*s
        for i in range(4):
            y = -8.392+i*2.57
            slab(fan, x, y, 2.206, 2.284, DECK+.021, DECK+1.58)
            blade.cylinder(x, y, DECK+1.427, DECK+1.623, .91, 8 if web else 24)
            if not web:
                for j in range(4):
                    rail.box((x, y, DECK+1.634+j*.005), (1.891, .066, .049), j*pi/4)
        for i in range(2):
            x = s*2.85+i*.794
            pts = [(x, 2.811, 104.186), (x, .23, 104.186), (x+s*1.25, -1.168, 103.344),
                   (x+s*1.25, -7.863, 103.344), (x+s*1.25, -8.584, DECK+.034)]
            for a, b in zip(pts, pts[1:]):
                pipe.beam(a, b, .372, .348)
            if not web:
                for y in (-2.199, -5.794, -7.489):
                    slab(rail, x+s*1.25, y, .661, .218, DECK+.019, 103.196)


def phoenix(site, web, x, y, z):
    """The university's round badge with the rising EU phoenix in relief."""
    white = site.part("校徽 · 白釉底", "enamelWhite")
    red = site.part("校徽 · 红色内外圈", "jhRed")
    gilt = site.part("校徽 · 凤凰纹", "qcGilt")
    n = 28 if web else 96
    for part, r, front, back in ((red, 2.206, .042, .434), (white, 2.157, .086, .028),
                                 (red, 1.533, .126, -.069)):
        upright(part, 0, [(x+r*cos(tau*i/n), z+r*sin(tau*i/n)) for i in range(n)],
                y-front, y+back)

    def fill(start, *segments):
        # Draw the two feathers in the local coordinate system of the seal.
        points = [start]
        for segment in segments:
            if len(segment)==2:
                points.append(segment)
                continue
            p, q = points[-1], segment[:2]
            r, s = segment[2:4], segment[4:]
            count = 8 if web else 12
            for i in range(1, count+1):
                u = i/count
                v = 1-u
                points.append(tuple(v**3*p[j]+3*u*v*v*q[j]+3*u*u*v*r[j]+u**3*s[j]
                                    for j in range(2)))
        upright(gilt, 0, [(x+(u-200)*.01607, z+(178-v)*.01607) for u, v in points[:-1]],
                y-.157, y-.111)

    fill((137, 126), (169, 140, 148, 161, 152, 182), (156, 208, 191, 212, 205, 199),
         (224, 179, 212, 130, 233, 130), (247, 130), (234, 135, 247, 207, 203, 217),
         (191, 221, 176, 221, 163, 213), (181, 229, 226, 224, 237, 183),
         (245, 155, 241, 130, 258, 130), (275, 130), (267, 135, 265, 145, 262, 155),
         (248, 155), (244, 172), (260, 172), (256, 187, 254, 193, 251, 199),
         (234, 199), (229, 207, 226, 212, 220, 216), (244, 216),
         (212, 261, 143, 251, 130, 202), (119, 167, 152, 151, 137, 126))
    fill((152, 132), (175, 141, 160, 155, 184, 171), (151, 164, 168, 149, 152, 132))
    if web:
        return
    for lower in (False, True):
        text = site.part("校徽 · " + ("中文校名" if lower else "英文校名"), "jhRed")
        if lower:
            raised_inscription(text, "湖北经济学院"[::-1], 0, y-.091, 0, .648, .000328, .019)
        else:
            lettering(text, "HUBEI UNIVERSITY OF ECONOMICS", 0, y-.094, 0, 7.312, .241, .035)
        for i, (u, v, w) in enumerate(text.vertices):
            # Rotate each small Chinese character as a rigid body. Bending
            # the strokes themselves can fold a narrow horizontal serif.
            center = (round(u/.648-.5)+.5)*.648 if lower else u
            angle = center/1.809
            r = 1.809+(-w if lower else w)
            text.vertices[i] = (x+r*sin(angle)+(u-center)*cos(angle), v,
                                z+(-r if lower else r)*cos(angle)+(u-center)*sin(angle))


def nameplate(web):
    site = Assembly("南北校名")
    letters = site.part("校名 · 湖北经济学院", "jhRed")
    letters.local_frame = "micro"
    posts = site.part("校名 · 幕墙外支架", "deepGlass")
    rails = site.part("校名 · 字架", "tvSteel")
    x, y, z = 2.731, -DEPTH-.382, 95.841
    phoenix(site, web, -8.308, y, z-.218)
    raised_inscription(letters, "湖北经济学院"[::-1], 0, y, z+.311, 2.693, .002488,
                       .098 if web else .126, center_x=x)
    for i in range(-5, 6):
        slab(posts, i*PITCH, -DEPTH-.081, .115, .347, z-1.983, z+1.802)
    for delta in ((-.824, .324, 1.186) if web else (-1.842, -.865, -.251, .312, .896, 1.423)):
        slab(rails, .026, y+.176, 21.588, .178, z+delta-.046, z+delta+.046)
    if not web:
        en = site.part("校名 · 英文校名", "jhRed")
        lettering(en, "HUBEI UNIVERSITY OF ECONOMICS", x, y-.03, z-1.822, 15.836, .482, .267)
    copies(site, [placement((0, 0, 0), a) for a in (0, pi)])


def entrance(site, web):
    stone = site.part("入口 · 浅色台基", "granite")
    frame = site.part("入口 · 铝门框", "paleGranite")
    pane = site.part("入口 · 门厅玻璃", "tvGlass")
    doors = site.part("入口 · 双扇玻璃门", "deepGlass")
    metal = site.part("入口 · 雨篷拉杆", "bridgeSteel")
    beam = site.part("入口 · 外挑钢梁", "jhWindow")
    lip = site.part("入口 · 银边", "tvWhite")
    roof = site.part("入口 · 夹层玻璃雨篷", "wtGlass")
    floor = site.part("入口 · 花岗石台阶", "paleGranite")
    stone.prism(octagon(X+.218, Y+.194, A+.088, B+.076), .032, APRON+.03)
    front = -Y-.962
    edge = -DEPTH-4.353
    slab(stone, 0, -16.179, 19.204, 5.647, .035, APRON)
    slab(floor, 0, -19.328, 19.343, .723, .022, .259)
    slab(floor, 0, -19.933, 19.484, .597, .014, .152)
    slab(pane, 0, front+.514, 16.698, 1.063, APRON-.018, 4.756)
    for i in range(-8, 9):
        slab(frame, i*1.033, front-.058, .089, .184, APRON-.032, 4.727)
    for z in (2.886, 3.637, 4.421):
        slab(frame, 0, front-.071, 16.728, .182, z-.059, z+.077)
    for k in (-1, 0, 1):
        center = k*4.132
        slab(doors, center, front-.112, 2.072, .241, APRON-.009, 2.864)
        for u in (-1, 0, 1):
            slab(frame, center+1.026*u, front-.225, .074, .151, APRON-.029, 2.902)
        for z in (.518, 2.805):
            slab(frame, center, front-.263, 2.097, .113, z-.061, z+.051)
        if not web:
            for s in SIDES:
                xx = center+s*.204
                slab(lip, xx, front-.45, .054, .059, 1.184, 1.984)
                for z in (1.23, 1.937):
                    lip.box((xx, front-.336, z), (.056, .282, .042))
    back = -Y+.091
    middle = (edge+back)/2
    span = back-edge
    slab(roof, 0, middle, 17.362, span, 4.677, 4.753)
    slab(lip, 0, edge, 17.662, .228, 4.419, 4.834)
    slab(beam, 0, edge+.194, 17.441, .196, 4.336, 4.703)
    for i in range(-4, 5):
        x = i*PITCH
        slab(beam, x, middle, .192, span-.025, 4.344, 4.821)
        if abs(i) < 4:
            for s in SIDES:
                metal.beam((x, -DEPTH+.102, 7.619), (x+s*.989, edge+.297, 4.702),
                           .079 if web else .063)
        if not web and abs(i)<4:
            slab(metal, x, -DEPTH, .241, .273, 7.451, 7.784)
    for i in range(1, 4):
        slab(metal, 0, edge+span*i/4, 17.462, .078, 4.553, 4.786)
    for s in SIDES:
        slab(lip, s*8.706, middle, .158, span-.018, 4.493, 4.854)


def plaza(site, web):
    # Let the stone pavement follow the cut corners at the road junction.
    foundation = Part("香帅楼 · 广场铺地", "granite")
    foundation.prism(octagon(28.8, 22.8, 16.742, 10.742), -10, .086)
    foundation.finish()["terrain_skirt"] = True
    if web:
        return
    joints = site.part("广场 · 分缝", "deck")
    drains = site.part("广场 · 雨水箅", "bridgeSteel")
    for s in SIDES:
        for i in range(-5, 6):
            slab(joints, i*3.033, s*18.388, .033, 8.721, .046, .094)
        for i in range(-3, 4):
            slab(joints, s*25.744, i*3.033, 5.923, .034, .058, .095)
        slab(drains, 0, s*21.567, 33.479, .194, .041, .099)
        for i in range(-32, 33):
            slab(joints, i*.511, s*21.567, .076, .2, .064, .105)


def build(web=False):
    site = Assembly("湖北经济学院香帅楼")
    plaza(site, web)
    tower(site, web)
    ribs(web)
    shoulder(site, web)
    roof(site, web)
    nameplate(web)
    entrance(site, web)
    site.finish()
