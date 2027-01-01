"""Five Wuhan crossings measured in metres, with longitudinal stations along Y.

Use the original multi-view mesh as a registration study. Resolve the paper-thin
or doubled traffic decks and solid fans in those reconstructions with continuous
decks, individual stays and linked structural members. Z=0 is the study datum,
not a survey water level. Cable diameters are emphasised in the small map.
"""
from math import atan, cos, pi, sin, tau
from types import SimpleNamespace

from mathutils import Matrix, Vector

from gardens import Assembly, loft, slab
from mesh import Part, placement
from tower import raised_inscription


SIDES = (-1, 1)
STUDIES = {}


def register(key, title, reference, view, details, *, distances=None):
    def decorator(build):
        STUDIES[key] = SimpleNamespace(
            __doc__=title, build=build, REFERENCE=reference, DIRECTION=view,
            SUN=(-.77, .682, -.891), BACKDROP=(.193, .292, .335, 1),
            EXPOSURE=-.112, DETAILS=details, DETAIL_DISTANCE=distances or {})
        return build
    return decorator


def repeat(group, places):
    for part in group.parts.values():
        part.instance(places)


def taper(part, levels, y=0):
    """Horizontal sections (z, x-centre, transverse width, depth, corner cut)."""
    rings = []
    for z, x, width, depth, clip in levels:
        w, d = width/2, depth/2
        rings.append([(u + x, v + y, z) for u, v in
                      ((-w+clip, -d), (w-clip, -d), (w, -d+clip), (w, d-clip),
                       (w-clip, d), (-w+clip, d), (-w, d-clip), (-w, -d+clip))])
    loft(part, rings)


def segment(a, b, unit=1.):
    """Place a prototype that extends from z=0 to 'unit' along a member."""
    delta = Vector(b) - Vector(a)
    return (Matrix.Translation(a) @ delta.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            @ Matrix.Diagonal((1, 1, delta.length / unit, 1)))


def tube(part, path, radius, sides=10):
    """Join successive rings in the YZ plane with no gaps at cable nodes."""
    rings = []
    for i, p in enumerate(path):
        delta = Vector(path[min(len(path)-1, i+1)]) - Vector(path[max(0, i-1)])
        tangent = delta.normalized()
        sideways = Vector((1, 0, 0))
        normal = tangent.cross(sideways).normalized()
        rings.append([Vector(p) + radius*(cos(tau*j/sides)*sideways + sin(tau*j/sides)*normal)
                      for j in range(sides)])
    loft(part, rings)


def road(group, start, end, width, z, lanes, web, *, median=.74, lane=3.48,
         edge="bridgeSteel", lamps=32., lamp_x=None, foot=1.35, colour="deck"):
    """A carriageway with an outer walkway and raised divider. z is its riding surface."""
    half = width/2
    length, middle = end-start, (end+start)/2
    pavement = group.part("行车道", colour)
    rail = group.part("护栏与缘石", edge)
    slab(pavement, 0, middle, width, length, z-.452, z)
    slab(rail, 0, middle, median, length, z-.02, z+.73)
    for sign in SIDES:
        side = sign * (half-.145)
        slab(rail, sign*(half-foot*.5), middle, foot, length, z-.04, z+.166)
        slab(rail, side, middle, .291, length, z+.148, z+(.54 if not web else 1.15))
        slab(rail, sign*(half-foot+.08), middle, .204, length, z+.105, z+.761)
        if not web:
            for h in (.785, 1.19):
                slab(rail, side, middle, .094, length, z+h, z+h+.113)
    marks = group.part("车道 · 边线", "enamelWhite")
    # Leave enough depth separation for distant WebGL views. The metre-scale
    # paint beds into the carriageway instead of leaving air below each dash.
    base, top = (.012, .036) if web else (-.004, .012)
    shoulder = median/2 + .29 + lanes * lane
    for side in SIDES:
        slab(marks, side*shoulder, middle, .146, length, z+base, z+top)
    # Linked cross-sections carry both directions, keeping draw calls independent of span.
    marking = Part(group.name + " · 分道线", "enamelWhite")
    for side in SIDES:
        for i in range(1, lanes):
            slab(marking, side*(median/2+.29+i*lane), 0, .127 if not web else .196,
                 3.5, base, top)
    marking.instance([placement((0, start+i*9+4.5, z)) for i in range(int(length/9))])
    if not web:
        posts = Part(group.name + " · 栏柱", edge)
        for sign in SIDES:
            for y in (1., 3., 5., 7.):
                slab(posts, sign*(half-.15), y, .126, .118, .444, 1.287)
        posts.instance([placement((0, start+i*8, z)) for i in range(int(length/8))])
    if not lamps:
        return
    lamp = Part(group.name + " · 路灯", "tvSteel")
    lx = lamp_x if lamp_x is not None else half-foot+.225
    for sign in SIDES:
        x = lx*sign
        lamp.cylinder(x, 0, .149, 8.528, .108 if web else .083, 5 if web else 9)
        lamp.beam((x, 0, 8.43), (x-2.71*sign, 0, 9.79), .129)
        lamp.box((x-2.961*sign, 0, 9.79), (.851, .368, .176))
        if not web:
            lamp.cylinder(x, 0, .079, .615, .209, 8)
            lamp.cylinder(x, 0, .602, 3.12, .126, 8)
    count = int(length/lamps)
    lamp.instance([placement((0, middle+(i-(count-1)/2)*lamps, z)) for i in range(count)])


def girder(group, y0, y1, half, top, height, web, *, pitch=4.5, colour="bridgeSteel"):
    """Twin edge webs and transverse I-beams support the slab."""
    beam = group.part("边主梁", colour)
    for s in SIDES:
        for width, low, h in ((1.23, top-.56, .18), (.336, top-height, height-.39),
                              (1.61, top-height, .204)):
            slab(beam, s*half, (y0+y1)/2, width, y1-y0, low, low+h)
    if web:
        slab(beam, 0, (y0+y1)/2, 2*half, y1-y0, top-1.31, top-.416)
        return
    cross = Part(group.name + " · 横梁", colour)
    slab(cross, 0, 0, 2*half, .168, -height+.315, -.41)
    slab(cross, 0, 0, 2*half, .627, -height+.176, -height+.334)
    for sign in SIDES:
        slab(cross, sign*(half+.305), 0, .664, .146, -height+.14, -.46)
    count = round((y1-y0)/pitch)
    cross.instance([placement((0, y0+i*(y1-y0)/count, top)) for i in range(1, count)])


def stay_fan(label, wires, web):
    """Both planes have true gaps. One model-space prototype for the straight stays."""
    cable = Part(label + " · 斜拉索", "tvWhite", smooth_angle=52)
    cable.cylinder(0, 0, 0, 1., .252 if web else .157, 5 if web else 10)
    cable.instance([segment(a, b) for a, b in wires])
    if web:
        return
    socket = Part(label + " · 索头与套筒", "tvSteel", smooth_angle=40)
    socket.lathe([(.337, 0), (.337, .248), (.237, .276), (.226, 1.94),
                  (.203, 2.095), (.145, 2.16)], sides=12)
    heads = []
    for a, b in wires:
        for p, q in ((a, b), (b, a)):
            heads.append(Matrix.Translation(p) @ (Vector(q)-Vector(p)).to_track_quat('Z', 'Y').to_matrix().to_4x4())
    socket.instance(heads)


def pier_set(name, ys, width, z, base, depth=4.6, colour="granite"):
    pier = Part(name, colour)
    taper(pier, [(0, 0, base+.82, depth+.81, .76), (1.98, 0, base+.82, depth+.81, .76),
                 (2, 0, base, depth, .66), (z*.46, 0, base, depth, .66),
                 (z-3.3, 0, width-1.84, depth, .69), (z, 0, width, depth+.6, .70)])
    pier.instance([placement((0, y, 0)) for y in ys])


def letter_board(name, text, y, z, depth, pitch, scale, web):
    gold = Part(name + " · 桥名", "jhRed", local_frame="micro")
    raised_inscription(gold, text[::-1], 0, -depth/2-.048, z, pitch, scale, .051, face_only=web)
    gold.instance([placement((0, station, 0), a) for station in y for a in (0, pi)])


@register("second", "武汉长江二桥 · 双塔双索面预应力混凝土斜拉桥",
          (800., 0, (-6.8, -3.2, 1.0)), (.65, -1, .265),
          (("portal", "汉口侧 · H 形主塔与题名", (0, 200, 61), (.45, -1, .14), 227),
           ("stays", "桥面 · 横梁与平行钢丝索", (0, -200, 78.5), (.012, -1, .066), 42)))
def second(web=False):
    # In the scan the two tower tops are exactly 0.500 units apart. The raw
    # bridge ends at the stay anchorages. Continue the measured spans to land.
    group = Assembly("武汉长江二桥")
    start, end = -718., 1138.
    top = 41.12
    road(group, start, end, 26.5, top, 3, web, edge="granite", lamps=35, foot=1.75)
    beam = group.part("预应力混凝土箱梁", "paleGranite")
    slab(beam, 0, (start+end)/2, 22.5, end-start, top-3.201, top-.399)
    slab(beam, 0, (start+end)/2, 26.46, end-start, top-.973, top-.388)
    pier_set("北岸 · 七孔连续梁桥墩", list(range(718, 1138, 60)), 22, top-3.19, 10.41)
    pier_set("跨江刚构 · 桥墩", [s*y for s in SIDES for y in (380, 505, 635)],
             22.64, top-3.19, 12.2, 6.)
    slab(group.part("南岸 · 伸缩缝桥台", "granite"), 0, start+2.13, 22., 4.26, 0, top-3.19)
    slab(group.part("北岸 · 伸缩缝桥台", "granite"), 0, end-2.13, 22., 4.26, 0, top-3.19)
    # Deeper haunches at the cantilevered concrete piers.
    for s in SIDES:
        for y in (380., 505., 635.):
            for k in SIDES:
                beam.beam((0, s*y, top-4.69), (0, s*y+k*31., top-1.54), 18.03, 3.22)
    legs = Assembly("长江二桥 · 主塔")
    stem = legs.part("塔柱", "tvWhite")
    shoe = legs.part("塔座", "granite")
    groove = legs.part("轮廓凹槽", "bridgeSteel")
    taper(shoe, [(0, 0, 23, 7, 1), (8, 0, 28.44, 7, 1)])
    slab(stem, 0, 0, 35.173, 7.2, 33.92, 38.015)
    # Upper beam recessed between the planes, with an inscription on both faces.
    slab(stem, 0, 0, 28.93, 5.04, 75.8, 82.35)
    for sign in SIDES:
        taper(stem, [(7.94, 10.59*sign, 6.82, 6.95, .43),
                     (34.03, 14.873*sign, 5.403, 7., .43),
                     (41.19, 14.95*sign, 3.29, 6.23, .326),
                     (81., 13.14*sign, 2.86, 5.98, .24),
                     (124.02, 13.14*sign, 2.84, 5.912, .24)])
        for side in SIDES:
            slab(groove, sign*13.14, side*2.978, .572, .124, 83, 123.27)
        if not web:
            groove.cylinder(sign*13.14, 0, 124, 126.366, .088, 8)
            slab(shoe, 12.703*sign, 0, 1.277, 5.65, 37.91, 38.26)
            for y in SIDES:
                groove.beam((sign*14.93, y*3.132, 41), (sign*13.14, y*3.004, 75.87), .155)
                slab(groove, sign*13.14, y*3.01, .122, .104, 81.87, 123)
    stations = (-200., 200.)
    repeat(legs, [placement((0, y, 0)) for y in stations])
    letter_board("二桥", "武汉长江二桥", stations, 79.21, 5.04, 3.905, .00329, web)
    wires = []
    for y in stations:
        for sign in SIDES:
            for side in SIDES:
                gap = 176 if y*side > 0 else 196
                for i in range(24):
                    u = i / 23
                    anchor = y + side*(21.5+(gap-21.5)*u)
                    wires.append(((sign*13.071, anchor, top+.15),
                                  (sign*13.137, y+side*3.02, 84.08+33.92*u)))
    stay_fan("长江二桥", wires, web)
    if not web:
        webbing = Part("长江二桥 · 翼缘托架", "stone")
        for s in SIDES:
            webbing.beam((s*10.905, 0, -2.535), (s*13.109, 0, -.927), .365, .371)
        webbing.instance([placement((0, start+i*5.7, top)) for i in range(1, 326)])
    return group.finish()


@register("erqi", "二七长江大桥 · 三座花瓶形索塔与双主跨",
          (1282., -49.5, (26., 23., -9.8)), (.662, -1, .238),
          (("pylon", "主塔 · 内收塔腿与索锚区", (0, 0, 104), (.46, -1, .23), 382),
           ("deck", "双向八车道 · 钢混结合梁", (0, -616, 42.5), (1, .81, .351), 92)))
def erqi(web=False):
    # The second, displaced row in the reconstruction is not a fourth tower.
    # In the plane of the three pylons the usable ridge measures .962 units.
    group = Assembly("二七长江大桥")
    ys = (-616., 0., 616.)
    top = 42.8
    road(group, -866., 866., 33.6, top, 4, web, edge="tvSteel", foot=1.49,
         lane=3.485, lamps=32., lamp_x=15.72)
    girder(group, -776, 776, 15.25, top, 3.5, web, colour="tvSteel")
    for s in SIDES:
        slab(group.part("边跨 · 混凝土梁", "paleGranite"), 0, s*821., 31.96, 90., top-3.5, top-.415)
    pier_set("边跨 · 过渡墩", [-776., 776., -863., 863.], 29.5, top-3.43, 13.24, depth=6.)
    tower = Assembly("二七桥 · 主塔")
    stem = tower.part("塔柱", "tvWhite")
    accent = tower.part("索锚区 · 背槽", "paleGranite")
    red = tower.part("下塔柱 · 红色警示带", "oldOchre")
    for s in SIDES:
        taper(stem, [(0, s*12.172, 9.86, 12.36, .95),
                     (4.1, s*12.172, 9.65, 12.22, .93),
                     (34.3, s*18.65, 7.01, 10.28, .715),
                     (39.5, s*19.58, 6.91, 9.92, .716),
                     (43.5, s*19.58, 6.054, 9.836, .706),
                     (137.09, s*4.28, 5.516, 8.096, .544),
                     (147.21, s*3.51, 5.405, 7.98, .486),
                     (209, s*3.51, 5.07, 7.92, .454)])
        taper(red, [(8.76, s*13.173, 9.436, 12.177, .91),
                    (14.92, s*14.49, 8.925, 11.648, .816)])
        if not web:
            accent.cylinder(s*3.51, 0, 208.994, 211.12, .115, 8)
            for side in SIDES:
                accent.beam((s*19.51, 4.91*side, 44.11), (s*4.23, 4.05*side, 137.443), .35, .13)
                accent.box((s*3.51, 3.994*side, 174.96), (1.036, .113, 56.5))
    slab(stem, 0, 0, 41.94, 9.42, 33.94, top-3.416)
    taper(stem, [(135.09, 0, 4.11, 7.893, .544), (138.49, 0, 6.77, 7.92, .547),
                 (147.03, 0, 7.041, 7.95, .547), (203.91, 0, 7., 7.892, .442)])
    repeat(tower, [placement((0, y, 0)) for y in ys])
    wires = []
    for y in ys:
        for s in SIDES:
            for side in SIDES:
                outside = y*side > 0
                for i in range(21):
                    run = 32.+i*13.5
                    if outside and run > 158:
                        run = 158 + (run-158)*.608
                    wires.append(((s*15.25, y+run*side, top+.153),
                                  (s*3.55, y+4.084*side, 144.45+i*2.973)))
    stay_fan("二七桥", wires, web)
    return group.finish()


def yang_towers(web):
    tower = Assembly("杨泗港 · 主塔")
    concrete = tower.part("塔柱", "ochre")
    rib = tower.part("塔冠 · 切角", "plaqueGold")
    base = tower.part("承台与塔靴", "granite")
    for s in SIDES:
        taper(base, [(0, s*17.981, 15.74, 23.42, 2.5), (2.25, s*17.981, 15.74, 23.42, 2.5),
                     (3.941, s*17.981, 13.91, 18.64, 1.79)])
        taper(concrete, [(3.91, s*17.98, 13.221, 18.16, 1.68),
                         (9.2, s*17.98, 12.584, 17.83, 1.54),
                         (40.03, s*17.563, 9.36, 15.82, .99),
                         (63.53, s*17.563, 9.12, 15.72, .99),
                         (220.27, s*14., 7.41, 12.2, .94),
                         (228.8, s*14., 7.41, 12.2, .94)])
        taper(rib, [(225.75, s*14., 7.75, 12.42, .86), (229.84, s*14., 7.75, 12.42, .86),
                    (231.23, s*14., 7.76, 9.06, .854), (231.9, s*14., 7.12, 4.127, .817)])
        if not web:
            for side in SIDES:
                rib.beam((s*22.192, side*6.49, 44.51), (s*17.71, side*4.73, 224.841), .366, .531)
                for y in (-1.66, 1.66):
                    rib.cylinder(s*14.954+y, side*1.619, 231.67, 232.201, .184, 8)
    for width, d, z, h in ((35.15, 13.34, 34.41, 9.14), (32.1, 10.6, 128.58, 11.32),
                           (29.25, 10.8, 211.46, 11.71)):
        slab(concrete, 0, 0, width, d, z, z+h)
        if not web:
            for side in SIDES:
                for x in (-9, -6, -3, 0, 3, 6, 9):
                    slab(rib, x, d*.5*side, .141, .126, z, z+h)
    repeat(tower, [placement((0, y, 0)) for y in (-850., 850.)])
    letter_board("杨泗港", "杨泗港长江大桥", (-850., 850.), 134.16, 10.6, 2.81, .00261, web)


def yang_anchorages(group, web):
    """Backstays terminate below deck inside two concrete gravity anchorages."""
    concrete = group.part("锚碇 · 锚体", "granite")
    collar = group.part("锚碇 · 散索鞍", "ochre")
    for s in SIDES:
        taper(concrete, [(0, 0, 61.6, 63., 6.32), (4.7, 0, 61.6, 63., 6.32),
                         (5.2, 0, 57.24, 57., 5.98), (28., 0, 54.63, 54.36, 5.19),
                         (37.4, 0, 53.45, 44.65, 4.94)], s*1303.44)
        for side in SIDES:
            taper(collar, [(37.28, side*14, 13.741, 26.5, 2), (40.24, side*14, 13.39, 24., 2),
                           (42.87, side*14, 11.17, 17.4, 1.82)], s*1302.91)
        if not web:
            for z in (8, 19, 27):
                slab(concrete, 0, s*1303.39, 57, 53.11, z, z+.74)
        for i in range(1, 8):
            y = s*(850 + i*57.45)
            for side in SIDES:
                slab(concrete, 14.566*side, y, 4.16, 4.63, 0, 56)
                if not web:
                    slab(collar, side*14.566, y, 4.692, 5.38, 43, 45)
            for z in (42.94, 53.):
                slab(concrete, 0, y, 33.161, 4.37, z, z+2.937)


def yang_cables(web):
    # Between the saddles use a curve through every paired hanger. Each side
    # span carries the cable's own weight only and has a much shallower sag.
    def crown(y):
        return 58.9 + 169.96*(y/850.)**2
    main = Part("杨泗港 · 主缆", "roofGold", smooth_angle=42)
    clamp = Part("杨泗港 · 吊索套箍", "ochre")
    guy = Part("杨泗港 · 吊索 · 双支", "roofGold", smooth_angle=46)
    for d in SIDES:
        guy.cylinder(d*.453, 0, 0, 1., .164 if web else .086, 5 if web else 10)
    seats, hangers = [], []
    for s in SIDES:
        x = 14*s
        steps = [-850., *[i*18. for i in range(-46, 47)], 850.]
        tube(main, [(x, y, crown(y)) for y in steps], .687 if web else .536, 8 if web else 16)
        for k in SIDES:
            path = []
            for i in range(17):
                t = i/16.
                path.append((x, k*(850+465*t), 228.86*(1-t)+35.04*t-26.41*t*(1-t)))
            tube(main, path, .64 if web else .514, 8 if web else 16)
        for y in steps[1:-1]:
            high = crown(y)
            hangers.append(placement((x, y, 55.22), 0, (1, 1, high-55.22)))
            seats.append(placement((x, y, high)) @ Matrix.Rotation(
                atan(2*169.96*y/850**2), 4, "X"))
    main.finish()
    guy.instance(hangers)
    clamp.beam((0, -.765, 0), (0, .765, 0), 1.39, 1.42)
    if not web:
        for side in SIDES:
            clamp.box((side*.54, 0, -.67), (.31, .712, 1.212))
            for j in range(-2, 3):
                clamp.box((side*.738, .298*j, 0), (.151, .104, .141))
    clamp.instance(seats)


def double_truss(web):
    # Two 10-m panels at either end of the 188-panel truss. Half of a Warren
    # triangle occupies one panel. The truss tracks are 28 m apart.
    chords = Part("杨泗港 · 主桁弦杆", "ochre")
    diagonals = Part("杨泗港 · 斜腹杆", "ochre")
    joints = Part("杨泗港 · 节点板", "roofGold")
    path = [-848., -838., *[9.*i for i in range(-92, 93)], 838., 848.]
    for sign in SIDES:
        x = 14.*sign
        for z in (45., 55.):
            slab(chords, x, 0, 1.581, 1696., z-.776, z+.797)
            if not web:
                slab(chords, x, 0, 1.737, 1696., z+.631, z+.77)
        for i, (a, b) in enumerate(zip(path, path[1:])):
            z1, z2 = (45., 55.) if i % 2 == 0 else (55., 45.)
            diagonals.beam((x, a, z1), (x, b, z2), 1.156, .969)
            if not web:
                joints.box((x, a, z1), (1.348, 1.783, 2.408))
                if i % 2 == 0:
                    joints.box((x, a, 55.), (1.628, 1.989, 1.781))
    for part in (chords, diagonals, joints):
        part.finish()
    cross = Part("杨泗港 · 横梁与桥外步道悬臂", "roofGold")
    for z in (45., 55.):
        slab(cross, 0, 0, 34.83, .291, z-.692, z+.83)
        if not web:
            slab(cross, 0, 0, 32.67, .649, z-.805, z-.637)
            for s in SIDES:
                cross.beam((s*13.583, 0, z-.699), (s*17.547, 0, z+.502), .467)
    cross.instance([placement((0, y, 0)) for y in path[::2 if web else 1]])
    if not web:
        stiffener = Part("杨泗港 · 纵向加劲肋", "bridgeSteel")
        for z in (45., 55.):
            for i in range(-8, 9):
                slab(stiffener, i*1.45, 0, .197, 1696., z+.317, z+.75)
        stiffener.finish()


@register("yangsigang", "杨泗港长江大桥 · 双层钢桁梁单跨悬索桥",
          (2327., 90., (0., 78., -12.4)), (.654, -1., .255),
          (("saddle", "塔柱 · 主缆与塔冠", (0, -850., 173.5), (.38, -1, .31), 208.),
           ("truss", "两层桥面 · 桁梁与双吊索", (0, -178, 51.51), (1, -.642, .248), 89.)))
def yangsigang(web=False):
    group = Assembly("杨泗港长江大桥")
    yang_towers(web)
    yang_anchorages(group, web)
    yang_cables(web)
    double_truss(web)
    for z in (46.09, 56.09):
        road(group, -1315., 1315., 35.25, z, 3, web, lane=3.59, lamps=0, edge="ochre", foot=4.982)
        if not web:
            for s in SIDES:
                slab(group.part("观光步道", "plaqueGold"), s*16.01, 0, 2.973, 2619., z+.13, z+.213)
        for s in SIDES:
            slab(group.part("边跨 · 预应力引梁", "paleGranite"), 0, s*1081.5, 32.09, 467., z-2.673, z-.409)
    return group.finish()


def rainbow_rib(web, top, axis):
    # ARCH'07, No.3 Hanjiang Bridge: span/rise 5, two 5.5 m truss ribs;
    # each has four 1000 mm concrete-filled steel tubes and nine cross-bracings.
    chord = Part("晴川桥 · 拱肋 · 四弦钢管", "suspensionOrange", smooth_angle=44)
    webs = Part("晴川桥 · 拱肋 · 腹杆", "tvRed")
    tie = Part("晴川桥 · 吊杆", "paleGranite")
    def z(y):
        return top + 56.*(1-(y/140.)**2)
    points = [i*5. for i in range(-28, 29)]
    for side in SIDES:
        x = side*1.282
        for sign in SIDES:
            line = [(x, y, z(y)+sign*2.75) for y in points]
            tube(chord, line, .5, 6 if web else 14)
        for i, (a, b) in enumerate(zip(points, points[1:])):
            if not web:
                webs.beam((x, a, z(a)-2.75), (x, a, z(a)+2.75), .334)
                for sign in SIDES:
                    webs.beam((-x, a, z(a)+sign*2.75), (x, b, z(b)+sign*2.75), .222)
            d = 2.75 if i % 2 else -2.75
            webs.beam((x, a, z(a)+d), (x, b, z(b)-d), .334 if web else .283)
    for station in points[2:-2]:
        high = z(station)-2.63
        tie.cylinder(0, station, top-1.091, high, .116 if web else .073, 5 if web else 10)
        if not web:
            tie.cylinder(0, station, top-.61, top+1.338, .186, 10)
        webs.beam((-1.283, station, high), (1.283, station, high), .521, .607)
    for part in (chord, webs, tie):
        part.instance([placement((x, 0, 0)) for x in (-axis, axis)])
    cross = Part("晴川桥 · 拱间横撑", "tvRed")
    for dx in SIDES:
        for dz in SIDES:
            cross.beam((-axis+1., dx*1.673, dz*1.35),
                       (axis-1., dx*1.673, dz*1.35), .401)
        for i in range(-3, 3):
            x = (axis-1.) / 3 * i
            d = 1.35 if i % 2 else -1.35
            cross.beam((x, dx*1.673, d), (x+(axis-1.)/3, dx*1.673, -d), .27)
            if not web:
                cross.beam((x, -1.673, dx*1.35), (x+(axis-1.)/3, 1.673, dx*1.35), .291)
    cross.instance([placement((0, y, z(y))) @ Matrix.Rotation(atan(-112.*y/(140.**2)), 4, "X")
                    for y in range(-100, 101, 25)])


def rainbow_shoes(web, top, axis):
    # A pair of ochre arch shoes capped with the red scroll visible on each bank.
    base = Assembly("晴川桥 · 拱座")
    feet = base.part("承台", "granite")
    stone = base.part("桥墩", "paleGranite")
    cap = base.part("斜面挡板", "jhTrim")
    scroll = base.part("卷云", "tvRed")
    band = base.part("卷云分带", "suspensionOrange")
    slab(feet, 0, 0, 27.72, 17.16, top-8.594, top-.92)
    slab(stone, 0, 0, 27.901, 17.37, top-1.86, top-.911)
    for x in (-10, 0, 10):
        for y in (-5.36, 5.36):
            feet.cylinder(x, y, 0, top-8.21, 2.011, 14 if web else 24)
            for i in range(4):
                stone.cylinder(x, y, 1.4+i*1.546, 1.77+i*1.546, 2.331, 12 if web else 24)
    for s in SIDES:
        x = axis*s
        cap.beam((x, -6.17, top+5.534), (x, 2.72, top-.931), 4.3, 8.21)
        slab(scroll, x, 3.085, 4.293, 10.264, top+.833, top+4.124)
        for end in SIDES:
            p = x+end*2.154
            scroll.beam((x, 8.169, top+2.471), (p, 8.169, top+2.471), 3.253)
            if not web:
                for i in range(5):
                    slab(band, p, -2.035+i*.783, .323, .349, top+.814, top+4.163)
                line = []
                for i in range(41):
                    r = .141+i*.0372
                    a = i*tau/18
                    # Bed the return of the raised spiral in the drum face.
                    line.append((p+end*.076, 8.169+r*cos(a), top+2.47+r*sin(a)))
                for a, b in zip(line, line[1:]):
                    band.beam(a, b, .195, .174)
        if not web:
            for i in range(-4, 5):
                slab(stone, x, i*1.762, 5.916, .168, top-8.366, top-2.156)
    repeat(base, [placement((0, 140.*s, 0), pi*(s < 0)) for s in SIDES])


@register("qingchuanbridge", "晴川桥 · 江汉三桥红色系杆拱",
          (300., 0, (0, 11.71, -4.03)), (1, -.55, .244),
          (("lattice", "红色钢管拱肋与桁式横撑", (0, 61, 62.), (.744, -1., .43), 57.),
           ("shoe", "拱脚 · 卷云与墩柱", (0, 138., 17.4), (1., .531, .369), 68.)))
def qingchuan(web=False):
    group = Assembly("晴川桥")
    top, length, axis = 20.75, 302.93, 11.35
    road(group, -length/2, length/2, 19.54, top, 2, web,
         median=.206, lane=3.45, foot=2, lamps=0, edge="tvSteel")
    girder(group, -length/2, length/2, axis, top, 2.917, web, pitch=5., colour="tvSteel")
    for s in SIDES:
        slab(group.part("吊杆 · 端横梁", "bridgeSteel"), s*10.113, 0, 2.691, length, top-1.163, top-.434)
    lantern = Part("晴川桥 · 双臂引灯", "tvSteel")
    lantern.cylinder(0, 0, .32, 8.551, .099, 7)
    for s in SIDES:
        lantern.beam((0, 0, 8.297), (s*1.104, 0, 9.14), .133)
        lantern.box((s*1.367, 0, 9.14), (.745, .293, .175))
    lantern.instance([placement((0, y, top)) for y in range(-135, 136, 30)])
    rainbow_rib(web, top, axis)
    rainbow_shoes(web, top, axis)
    return group.finish()


def han_web(part, x, a, b, h, crown, web, braced=False):
    """Deep riveted haunches over piers, shallow web above the navigation channel."""
    count = max(12, round((b-a)/2.02))
    stations = [a+(b-a)*i/count for i in range(count+1)]
    def toe(y):
        return crown - h*(2*(y-a)/(b-a)-1)**2
    # Draw the webs as closed plates instead of a solid imitation arch.
    if not braced:
        outline = [(a, crown+1.6), *[(y, toe(y)) for y in stations], (b, crown+1.6)]
        n = len(outline)
        pts = [(dx, y, z) for dx in (x+.171, x-.171) for y, z in outline]
        faces = [tuple(range(n)), tuple(reversed(range(n, 2*n)))]
        faces.extend((i, i+n, (i+1)%n+n, (i+1)%n) for i in range(n))
        part.solid(pts, faces)
    for i, y in enumerate(stations[:-1]):
        v = stations[i+1]
        part.beam((x, y, toe(y)), (x, v, toe(v)), .582, .195)
        if not web:
            d = crown+1.592
            slab(part, x, y, .563, .134, toe(y), d)
            if braced:
                part.beam((x, y, toe(y) if i%2 else d), (x, v, d if i%2 else toe(v)), .249)


@register("jianghanbridge", "江汉一桥 · 七孔钢梁桥与两侧慢车道",
          (491., 90., (0., -46., -33.61)), (1., -.793, .335),
          (("pier", "主跨 · 变高板梁与分水墩", (0, -43.685, 11.87), (.986, .317, .121), 51.),
           ("lanes", "汉口方向 · 两侧慢车道", (0, 6.57, 22), (.39, -1., .737), 74.)))
def jianghan(web=False):
    # The reconstruction contains the riverside apartment blocks. Isolate
    # the narrow traffic strip and use the centre distance between the two
    # masonry piers from the lateral photograph to restore the missing bays.
    group = Assembly("江汉一桥")
    half, nave, top = 322.37/2, 87.37/2, 21.03
    wing = nave + 54.30
    mid = (wing+half)/2
    road(group, -half, half, 21.5, top, 3, web, median=.491, lane=3.201,
         foot=.47, lamps=24, edge="tvSteel", lamp_x=10.42)
    side = group.part("慢车道 · 预应力板", "granite")
    rail = group.part("慢车道 · 栏杆", "paleGranite")
    outer = group.part("外缘 · 板梁与加劲肋", "bridgeSteel")
    rib = group.part("中央 · 拱式桁架", "steel")
    base = Part("主墩 · 分水尖", "wtStone")
    foot = Part("水线 · 下承台", "weatheredAshlar")
    for part, floor, cap, x, w, d in (
            (base, 0, top-5.18, 0, 23.21, 5.57), (foot, 0, 3.627, 0, 24.513, 6.163)):
        taper(part, [(floor, x, w, d, d*.421), (cap, x, w-.914, d-.73, d*.38)])
    for s in SIDES:
        x = s*14.5
        slab(side, x, 0, 7.5, half*2, top-1.062, top+.05)
        slab(rail, s*18.14, 0, .228, half*2, top+.036, top+(.41 if not web else 1.18))
        slab(group.part("慢车道 · 沥青面", "wtSash"), s*13.306, 0, 4.743, half*2, top+.034, top+.075)
        if not web:
            for z in (.75, 1.14):
                slab(rail, s*18.14, 0, .106, half*2, top+z, top+z+.115)
        slab(outer, x, 0, 5.972, half*2, top-2.096, top-.852)
        slab(outer, s*5.231, 0, 10.36, half*2, top-1.487, top-.421)
        slab(rail, s*15.65, 0, .222, half*2, top+.043, top+.311)
        taper(base, [(0, x, 4.23, 4.11, 1.03), (top-8., x, 3.682, 3.812, 1.02),
                     (top-5.16, x, 7.362, 5.87, 1.)])
        slab(base, s*10.128, 0, 14.947, 5.95, top-6.31, top-5.315)
        for a, b in ((-wing, -nave), (-nave, nave), (nave, wing)):
            han_web(outer, s*17.67, a, b, 3.08, top-2.31, web)
            han_web(rib, s*9.39, a, b, 5.191, top-1.85, web, True)
        if not web:
            for i in range(61):
                slab(rail, s*13.381, -150+5*i, .111, 2.5, top+.071, top+.088)
            for z in (3.655, 6.62, 9.52, 12.48):
                slab(foot, s*10.162, 0, .955, 5.37, z, z+.133)
    for part in (base, foot):
        part.instance([placement((0, y, 0)) for y in (-nave, nave)])
    pier_set("岸跨 · 门架", [s*y for s in SIDES for y in (mid, wing)],
             34.812, top-2.02, 21.26, depth=3.94)
    for s in SIDES:
        slab(side, 0, s*(half-1.642), 35.716, 3.164, 0, top-1.01)
        slab(group.part("航道 · 通航标", "jhRed"), 18.291*s, 0, .147, 2.267, top-2.18, top+.11)
    if not web:
        fence = Part("江汉桥 · 慢车道花栏", "bridgeSteel")
        for s in SIDES:
            x = 18.14*s
            for i in range(-3, 3):
                slab(fence, x, i*.346, .083, .051, top+.36, top+1.169)
            slab(fence, x, -.984, .177, .153, top+.079, top+1.274)
        fence.instance([placement((0, 2.076*i, 0)) for i in range(-77, 78)])
        cross = Part("江汉桥 · 联结系", "tvSteel")
        slab(cross, 0, 0, 34.97, .163, top-2.17, top-1.118)
        cross.instance([placement((0, y, 0)) for y in range(-156, 157, 4)])
    return group.finish()
