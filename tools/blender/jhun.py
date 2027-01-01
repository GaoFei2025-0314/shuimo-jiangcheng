"""江汉大学图书馆 · 三角湖校区，主入口朝东。

The four square caps and the recessed stair are the registration points.
Keep the scan intact in its comparison layer. OSM way 314429187 and the
roof view give the 82 m square, double light courts, and setbacks. The
campus photographs set the window grid. Floor heights and the west
service doors are photo estimates, not a survey. Local -Y faces east.
"""
from math import pi

from mathutils import Matrix

from gardens import Assembly, flight, rails, slab
from hankou_facades import Front, Repeat
from industrial import ground
from mesh import placement

REFERENCE = (Matrix.Translation((0, 0, 46.04)) @ Matrix.Rotation(pi / 2, 4, "Z")
             @ Matrix.Scale(159.41, 4) @ Matrix.Translation((-.127, -.034, -.1496)))
DIRECTION = (-.583, -1, .354)
SUN = (.582, .903, -.953)
EXPOSURE = -.133
DETAILS = (
    ("portico", "东门 · 宽阶与挑棚", (-.34, -38.3, 10.75), (-.315, -1, .174), 42.22),
    ("lantern", "塔楼 · 方形挑檐和撑杆", (-14.1, -14.13, 40.67), (-.592, -1, .423), 24.9),
    ("reading", "阅览室 · 通高窗与肋柱", (26.83, -39.78, 10.414), (.481, -1, .313), 36.2),
)
SIGNS = (-1, 1)
PLINTH = 3.728
PODIUM = 17.962
TERRACE = 26.317
TOP = 41.468
AXIS = 14.284


def bay(label, width, levels, web):
    """Full-height aluminium separators stand proud of the paired sashes."""
    kit = Repeat(label)
    glass = kit.part("蓝灰窗", "wtGlass")
    trim = kit.part("分格", "tvWhite")
    lintel = kit.part("窗眉", "paleGranite")
    for i, (low, high) in enumerate(levels):
        slab(glass, 0, -.051, width, .137, low, high)
        slab(trim, 0, -.137, .135, .133, low-.048, high+.055)
        if web:
            continue
        for sign in SIGNS:
            for x in (.247, .487):
                slab(trim, sign*x*width, -.128, .081, .097, low-.022, high+.011)
            slab(lintel, sign*(width*.5+.116), -.121, .28, .372, low-.278, high+.209)
        for z in (low, high-.062, high-.739):
            slab(trim, 0, -.13, width+.154, .118, z-.031, z+.046)
        if not i:
            slab(lintel, 0, -.082, width+.648, .433, low-.27, low+.027)
        slab(lintel, 0, -.147, width+.568, .47, high+.023, high+.214)
    return kit


def podium(site, web):
    foot = site.part("半地下层 · 花岗石", "granite")
    wall = site.part("低区 · 米白面砖", "jhTrim")
    cornice = site.part("低区 · 檐板", "paleGranite")
    coping = site.part("低区 · 女儿墙", "tvWhite")
    fins = site.part("竖向肋柱", "tvWhite")
    glass = site.part("半地下层 · 高窗", "jhWindow")
    levels = ((3.029, 4.924), (5.672, 9.678), (10.624, 15.426))
    narrow = bay("阅览室 · 通窗", 3.21, levels, web)
    wide = bay("中心门厅 · 方窗", 5.328, levels[1:], web)
    # Four bays on each side of the 21 m entrance. The centre doors are
    # set back from the leading edge of the podium and its canopy.
    outline = [(-40.77, -40.77), (-10.46, -40.77), (-10.46, -32.37),
               (10.46, -32.37), (10.46, -40.77), (40.77, -40.77),
               (40.77, 40.77), (-40.77, 40.77)]
    # The granite plinth and the upper drip edge project past the tile face.
    foot.prism([(x*1.0008, y*1.0008) for x, y in outline], .025, PLINTH)
    wall.prism(outline, PLINTH-.076, PODIUM-.881)
    cornice.prism([(x*1.0021, y*1.0021) for x, y in outline], PODIUM-1.016, PODIUM-.285)
    for edge, count in ((Front(outline[0], outline[1]), 4),
                        (Front(outline[4], outline[5]), 4),
                        (Front(outline[5], outline[6]), 11),
                        (Front(outline[6], outline[7]), 11),
                        (Front(outline[7], outline[0]), 11)):
        pitch = edge.width/count
        edge.box(coping, edge.width*.5, PODIUM-.26, edge.width+.32, .52, .52, .037)
        edge.box(cornice, edge.width*.5, PLINTH, edge.width+.19, .34, .284)
        for i in range(count):
            u = (i+.5)*pitch
            narrow.poses.append(edge.place(u, 0))
            edge.box(glass, u, 2.05, 2.938, .136, 1.202, .053)
            if not web:
                for dx in (-1.42, -.481, .481, 1.42):
                    edge.box(coping, u+dx, 2.08, .089, .184, 1.264, .095)
        for i in range(count+1):
            u = max(.641, min(edge.width-.641, pitch*i))
            edge.box(fins, u, 10.916, 1.242, 1.352, 14.084, .437)
            if not web:
                edge.box(cornice, u, 4.073, 1.426, 1.58, .487, .474)
                edge.box(cornice, u, 17.826, 1.523, 1.599, .341, .474)
        if count == 11 and not web:
            edge.box(site.part("分缝", "wtStone"), .5*edge.width, 1.073, edge.width-.041, .147, .119, .014)
    for i in (-1, 0, 1):
        wide.poses.append(placement((i*6.552, -32.37, 0)))
    narrow.link()
    wide.link()
    for s in SIGNS:
        slab(wall, 10.46*s, -36.43, .27, 8.48, PLINTH-.052, PODIUM-.415)
        slab(fins, 11.947*s, -40.969, 2.983, 1.196, 3.591, 17.71)


def entrance(site, web):
    stair = site.part("东阶 · 踏步", "granite")
    landing = site.part("东阶 · 平台", "paleGranite")
    rail = site.part("东阶 · 金属扶栏", "bridgeSteel")
    glass = site.part("东门 · 玻璃", "deepGlass")
    metal = site.part("东门 · 框料", "wtSash")
    fascia = site.part("门厅 · 挑檐", "jhGranite")
    soffit = site.part("门厅 · 肋梁", "paleGranite")
    slab(landing, 0, -35.73, 20.763, 7.133, .031, PLINTH+.018)
    flight(stair, 0, -46.813, 19.874, 7.652, .027, PLINTH+.027, 10 if web else 22)
    for s in SIGNS:
        for u in (3.37, 9.743):
            rails(rail, [(s*u, -46.583, .154), (s*u, -39.248, PLINTH-.062),
                         (s*u, -37.158, PLINTH-.062)], 1.102, 2.4 if web else 1.26,
                  .109, (1,) if web else (.554, 1.))
    slab(glass, 0, -32.49, 19.564, .283, PLINTH-.045, 6.889)
    for i in range(-6, 7):
        slab(metal, i*1.554, -32.629, .14, .154, PLINTH-.023, 6.991)
        if not web:
            slab(metal, i*1.554+.319, -32.702, .044, .159, PLINTH+.816, PLINTH+1.52)
    slab(metal, 0, -32.619, 19.59, .198, 6.299, 6.456)
    slab(fascia, 0, -39.056, 22.746, 13.682, 16.146, 16.691)
    slab(soffit, 0, -45.799, 22.898, .452, 15.947, 16.728)
    for i in range(-5, 6):
        slab(soffit, i*2.051, -39.041, .25, 13.603, 15.836, 16.22)
        if not web:
            for z, x in ((16.064, 0), (16.357, .32)):
                slab(metal, i*2.051+x, -39.12, .048, 13.276, z-.031, z+.041)
    for i in range(9):
        slab(soffit, 0, -33.729-i*1.451, 22.486, .174, 15.869, 16.324)

def terraces(site, web):
    wall = site.part("退台 · 阅览大开间", "jhTrim")
    top = site.part("露台 · 顶板", "paleGranite")
    coping = site.part("露台 · 矮墙", "tvWhite")
    walkway = site.part("采光井 · 玻璃侧墙", "jhWindow")
    inner = site.part("设备小间", "wtStone")
    middle = bay("中区 · 双层窗", 2.871, ((18.517, 21.85), (22.391, 25.636)), web)
    # The returns frame two open roof courts. A lower glazed reading
    # hall closes each long elevation, below the four corner pavilions.
    for s in SIGNS:
        slab(wall, 0, s*21.873, 62.568, 14.923, 17.585, 25.866)
        slab(top, 0, s*21.865, 62.93, 15.441, 25.758, TERRACE-.218)
        slab(coping, 0, s*29.364, 63.16, .538, TERRACE-.275, TERRACE+.217)
        slab(walkway, s*23.354, 0, 6.71, 29.36, 17.589, 20.1)
        slab(top, s*23.364, 0, 7.173, 29.67, 20.026, 20.37)
        slab(inner, s*21.823, -22.645, 7.227, 7.423, TERRACE-.295, 28.293)
        slab(top, s*21.823, -22.645, 7.633, 7.918, 28.205, 28.686)
        for j in SIGNS:
            slab(coping, 31.264*s, j*21.873, .493, 15.63, TERRACE-.267, TERRACE+.176)
            if not web:
                for i in range(5):
                    slab(coping, s*26.667, j*(1.62+3.09*i), .202, .201, 17.629, 20.18)
        for i in range(-8, 9):
            u = 3.581*i
            middle.poses.append(placement((u, s*29.334, 0), pi if s>0 else 0))
            slab(coping, u+1.714, s*29.434, .342, .442, 17.581, 26.194)
        for j in SIGNS:
            for i in range(4):
                middle.poses.append(placement((s*31.281, j*21.873+3.6*(i-1.5), 0), s*pi/2))
    middle.link()


def lantern(web):
    cap = Repeat("角楼 · 大挑檐")
    core = cap.part("角楼筒体", "jhTrim")
    glass = cap.part("小窗", "deepGlass")
    trim = cap.part("角线", "tvWhite")
    bars = cap.part("斜撑", "wtStone")
    lid = cap.part("檐口", "paleGranite")
    shadow = cap.part("机房", "jhWindow")
    slab(core, 0, 0, 9.064, 9.064, 25.837, 42.648)
    slab(shadow, 0, 0, 5.29, 5.29, 42.455, 45.689)
    slab(lid, 0, 0, 9.425, 9.425, 42.514, 42.886)
    slab(lid, 0, 0, 11.897, 11.897, 45.584, 45.949)
    slab(trim, 0, 0, 12.179, 12.179, 45.922, 46.045)
    for a in range(4):
        u, v = ((1, 0), (0, 1), (-1, 0), (0, -1))[a]
        def point(x, y, z):
            return (u*x-v*y, v*x+u*y, z)

        for i in range(-3, 4):
            bars.beam(point(i*1.235, -3.764, 42.707), point(i*1.732, -5.42, 45.726), .281, .246)
        for z in (27.937, 31.957, 36.06, 40.093):
            for s in SIGNS:
                glass.box(point(s*1.343, -4.577, z), (1.002, .128, .937), a*pi/2)
                if not web:
                    trim.box(point(s*1.343, -4.632, z), (.071, .108, .933), a*pi/2)
                    trim.box(point(s*1.343, -4.65, z-.487), (1.081, .279, .117), a*pi/2)
        if web:
            continue
        for z in range(27, 43):
            trim.box(point(0, -4.534, z-.207), (9.054, .045, .04), a*pi/2)
        for j in range(11):
            lid.box(point(1.11*(j-5), -5.909, 45.628), (.144, .213, .351), a*pi/2)
    cap.poses = [placement((s*AXIS, t*AXIS, 0)) for s in SIGNS for t in SIGNS]
    cap.link()


def crown(site, web):
    wall = site.part("高区 · 书库", "jhTrim")
    rim = site.part("高区 · 窗披", "tvWhite")
    cap = site.part("高区 · 卷材与泛水", "wtSash")
    reveal = site.part("天窗 · 金属屋架", "bridgeSteel")
    glass = site.part("天窗 · 透光板", "wtGlass")
    clerestory = bay("高区 · 书库窗", 2.745,
                     tuple((26.517+i*3.66, 29.007+i*3.66) for i in range(4)), web)
    slab(wall, 0, 0, 33.015, 33.015, 17.442, TOP-.917)
    slab(rim, 0, 0, 33.578, 33.578, TOP-.964, TOP)
    for i, (u, v) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        for j in range(-2, 3):
            t = j*3.697
            clerestory.poses.append(placement((u*t+16.497*v, v*t-16.497*u, 0), i*pi/2))
        for j in range(4):
            rim.box((16.765*v, -16.765*u, 29.337+j*3.661), (20.031, .738, .495), i*pi/2)
        cap.box((16.384*v, -16.384*u, TOP+.093), (27.929, .287, .413), i*pi/2)
    clerestory.link()
    lantern(web)
    slab(glass, 0, 0, 13.445, 21.648, TOP-.045, TOP+.174)
    for i in range(-4, 5):
        slab(reveal, i*1.658, 0, .128, 21.91, TOP+.087, TOP+.292)
    for i in range(-6, 7):
        slab(reveal, 0, i*1.808, 13.56, .091, TOP+.148, TOP+.241)
    if not web:
        for i in range(-3, 4):
            x = 2.168*i
            cap.cylinder(x, 13.371, TOP-.061, TOP+1.053, .944, 20)
            reveal.cylinder(x, 13.371, TOP+.958, TOP+1.139, .781, 24)


def build(web=False):
    ground("江汉大学 · 石材铺地", 86.814, 94.171, y=-4.067)
    site = Assembly("江汉大学图书馆")
    podium(site, web)
    entrance(site, web)
    terraces(site, web)
    crown(site, web)
    site.finish()
