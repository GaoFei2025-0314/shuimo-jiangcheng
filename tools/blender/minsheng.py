"""新华路 · 武汉民生银行大厦，机器荡子湖朝向为 -Y.

The structural wind study gives the 43 m square core, 68 above-ground
floors, 249.30 m floor datum and 331.30 m architectural height. The Tripo
skyline aligns on the mast and core. Resolve the blocked street elevations,
stepped glass corners and open steel crown from the other photo directions.
"""
from math import ceil, cos, hypot, pi, sin

from civic import _section
from gardens import Assembly, slab
from hankou_facades import Front, Repeat, panel, seams, terrain
from industrial import lettering
from mesh import placement
from tower import raised_inscription

REFERENCE = (331.3, 90, (.689, 24.009, 0))
DIRECTION = (.548, -1, .257)
SUN = (.742, .676, -1)
EXPOSURE = .23
DETAILS = (
    ("lantern", "湖面 · 塔冠钢桁架与水晶退台", (0, 0, 254.826), (.773, -1, .196), 98.67),
    ("portico", "新华路 · 西门银行标识与玻璃雨篷", (0, 20.961, 9.226), (-.273, 1, .109), 28.96),
)
HEIGHT = 331.3
FLOORS = 249.3
SPIRE = 285.66
BASE = 45.34
HALF = 21.5
MODULE = 43 / 30
SIGNS = (-1, 1)
ANGLES = (0, pi / 2, pi, 3 * pi / 2)


def level(i):
    """Sill at the top of numbered floor i. Taller banking floors at grade."""
    return (0, 6.19, 11.412, 16.07, 20.46, 24.917, 29.104, 33.256,
            37.401, 41.508, BASE)[i] if i <= 10 else BASE + (i - 10) * (FLOORS - BASE) / 58


def strip(part, face, u0, z0, u1, z1, thickness, offset, web):
    """On the map retain the actual member width on the elevation plane."""
    if not web:
        part.beam(face.point(u0, z0, offset), face.point(u1, z1, offset), thickness)
        return
    dx, dz = u1 - u0, z1 - z0
    size = thickness / (2 * hypot(dx, dz))
    du, dv = dz * size, -dx * size
    part.solid([face.point(u, z, offset) for u, z in
                ((u0 + du, z0 + dv), (u1 + du, z1 + dv),
                 (u1 - du, z1 - dv), (u0 - du, z0 - dv))], [(0, 1, 2, 3)])


def bank_mark(kit, x, out, z, width):
    """Interwoven jade and blue arcs and the two central square holes."""
    # Folded sides reach into the backing even at the 127 mm crown stand-off.
    depth = .142
    for sign, material in ((1, "patina"), (-1, "cobalt")):
        metal = kit.part("行徽", material)
        outer = [(1, .324), (.922, .554), (.661, .743), (.357, .813),
                 (.034, .846), (-.303, .811), (-.584, .735), (-.841, .593),
                 (-.992, .406), (-.986, .161), (-.823, -.018), (-.617, -.106),
                 (-.091, -.243), (-.483, -.36), (.005, -.595), (.489, -.356),
                 (.087, -.177), (-.26, -.077), (-.503, .024), (-.637, .142),
                 (-.639, .314), (-.438, .533), (-.153, .62), (.18, .62),
                 (.423, .544), (.574, .432), (.66, .324)]
        contour = [(x + a * width / 2 * sign, z + b * width / 2 * sign)
                   for a, b in outer]
        _section(metal, 0, 0, 0, contour, -out, depth - out)
        diamond = [(x + u * width, z + (v - .179) * width * sign)
                   for u, v in ((-.088, 0), (0, -.043), (.088, 0), (0, .043))]
        if sign == -1:
            diamond.reverse()
        _section(kit.part("行徽 · 方孔", "deepGlass"), 0, 0, 0,
                 diamond, -out - .027, -out + .021)


def portal(web):
    """The recessed central five bays appear on both the lake and road sides."""
    doors = Repeat("东西门厅")
    glass = doors.part("挑空立面", "deepGlass")
    sill = doors.part("竖梃", "tvSteel")
    lintel = doors.part("圆柱", "bridgeSteel")
    roof = doors.part("玻璃雨篷", "tvGlass")
    seams(sill, [(-12.884, -19.976, .321), (12.884, -19.976, .321),
                 (12.884, -19.976, 26.887), (-12.884, -19.976, 26.887)],
          18, 9, web, width=.112 if web else .064, offset=.071)
    for i in SIGNS:
        slab(glass, i * 9.225, -20.263, 7.338, .592, .345, 6.101)
        for j in range(5):
            slab(sill, i * (5.7 + 1.78 * j), -20.589, .117, .153, .341, 6.127)
        slab(lintel, i * 9.282, -20.588, 7.263, .177, 4.104, 4.242)
        lintel.cylinder(i * 5.631, -20.708, .315, 10.696, .478, 10 if web else 24)
    slab(sill, 0, -21.978, 25.785, 4.095, 10.415, 10.678)
    slab(roof, 0, -22.108, 25.427, 3.661, 10.678, 10.826)
    slab(sill, 0, -24.017, 25.827, .186, 10.435, 10.856)
    for i in range(-3, 4):
        x = 3.58 * i
        sill.beam((x, -20.019, 14.273), (x, -23.807, 10.791), .091)
        if not web:
            sill.beam((x, -20.019, 14.273), (x, -21.506, 10.791), .062)
            for dx in (-1.191, 0, 1.191):
                slab(lintel, x + dx, -21.94, .075, 3.89, 10.81, 10.886)
    doors.poses.extend([placement((0, 0, 0), a) for a in (0, pi)])
    doors.link()

    west = Repeat("新华路 · 西门")
    board = west.part("深色墙面", "shadow")
    # Bring the fascia out to the backs of the bilingual lettering.
    slab(board, 0, -20.395, 10.644, .877, .333, 10.416)
    bank_mark(west, 0, 20.861, 7.78, 2.875)
    text = west.part("行名", "cobalt")
    text.local_frame = "micro"
    raised_inscription(text, "中国民生银行"[::-1], 0, -20.878, 5.691,
                       1.429, .001356, .074, face_only=web)
    if not web:
        rim = west.part("金属包边", "tvWhite")
        raised_inscription(rim, "中国民生银行"[::-1], 0, -20.849, 5.691,
                           1.429, .001434, .057)
        lettering(text, "CHINA MINSHENG BANK", 0, -20.874, 4.608, 8.538, .553, .126)
        small = west.part("武汉分行", "tvWhite")
        raised_inscription(small, "武汉分行"[::-1], 0, -20.876, 3.637,
                           .607, .000545, .061, center_x=3.104)
        lettering(small, "WUHAN BRANCH", 3.104, -20.869, 3.193, 2.417, .203, .092)
    west.poses.append(placement((0, 0, 0), pi))
    west.link()
    lake = Assembly("临湖门厅")
    windows = lake.part("前厅", "deepGlass")
    framing = lake.part("格扇", "tvSteel")
    slab(windows, 0, -20.361, 10.644, .811, .333, 6.131)
    for j in range(-3, 4):
        slab(framing, j * 1.433, -20.808, .124, .155, .333, 6.131)
    slab(framing, 0, -20.828, 10.651, .16, 4.117, 4.238)
    lake.finish()


def office(web):
    body = Assembly("标准层")
    glass = body.part("幕墙", "tvGlass")
    inside = body.part("深窗与设备带", "deepGlass")
    corner = body.part("退台浅色玻璃", "tvSteel")
    fins = body.part("玻璃分格", "steel")
    slab(inside, 0, 0, 43, 39.953, .333, 26.89)
    for sign in SIGNS:
        slab(glass, 17.2 * sign, 0, 8.6, 43, .333, 26.89)
    slab(glass, 0, 0, 43, 43, 26.89, level(60))
    # Two-floor setbacks notch the actual corner, separating the curtain
    # wall's close mullions from wider glazed returns near the roof.
    for index in range(4):
        lo, hi = level(60 + index * 2), level(62 + index * 2)
        notch = (1.126, 2.047, 5.672, 9.328)[index]
        h = HALF - notch
        ring = []
        for a in ANGLES:
            for x, y in ((-h, -HALF), (h, -HALF), (h, -h)):
                ring.append((x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)))
        corner.prism(ring, lo, hi)
        for a, b in zip(ring, ring[1:] + ring[:1]):
            f = Front(a, b)
            seams(fins, [(*a, lo), (*b, lo), (*b, hi), (*a, hi)],
                  max(1, round(f.width / 1.589)), 3, web, .079 if web else .051, .053)
    body.finish()
    wall = Repeat("四面幕墙")
    band = wall.part("横向深灰窗槛", "deepGlass")
    light = wall.part("拉丝金属肋", "bridgeSteel")
    smoke = wall.part("设备层", "tvScreen")
    cap = wall.part("退台 · 深色玻璃", "tvGlass")
    end = wall.part("边框", "steel")
    for j in range(31):
        top = level(60 + 2 * min(4, min(j, 30 - j) // 3))
        x = (j - 15) * MODULE
        z0 = 26.89 if 6 < j < 24 else .333
        panel(light, x, (top + z0) / 2, .149 if web else .124,
              top - z0, .327, 21.873, web)
        if not web or j in (0, 30):
            slab(end, x, -21.611, .184, .337, z0, top)
    for i in range(1, 69):
        z = level(i)
        if i <= 5:
            xs = ((-17.2, 8.594), (17.2, 8.594))
        else:
            low = min(4, max(0, (i - 59) // 2))
            w = 43 - 6 * MODULE * low
            xs = ((0, w),)
            if i >= 61 and i % 2:
                panel(cap, 0, z, w, 2 * (level(i + 1) - z), .162, 21.632, web)
        for x, width in xs:
            panel(band, x, z - .453, width, .906, .111, 21.714, web)
            if i in (9, 25, 44, 67):
                panel(smoke, x, z - 1.998, width, 2.582, .122, 21.747, web)
                if not web:
                    for m in range(7):
                        panel(end, x, z - .919 - .357 * m, width, .041, .085, 21.791, False)
    wall.poses += [placement((0, 0, 0), a) for a in ANGLES]
    wall.link()


def podium(web):
    """The north wing projects further than the south one. The vertical
    notch beside the bank atrium follows OSM 220230357."""
    base = Assembly("裙房")
    plate = base.part("临湖基座", "granite")
    trim = base.part("金属横梁", "bridgeSteel")
    frames = base.part("窗格", "steel")
    glass = base.part("玻璃幕墙", "tvGlass")
    dark = base.part("内退", "deepGlass")
    hidden = base.part("设备位", "tvScreen")
    caps = base.part("压顶铝板", "tvSteel")
    foot = [(-40.59, -21.973), (-14.501, -21.973), (-14.501, -23.477),
            (14.501, -23.477), (14.501, -21.973), (51.39, -21.973),
            (51.39, -16.074), (59.33, -16.074), (59.33, 21.87),
            (14.501, 21.87), (14.501, 23.477), (-14.501, 23.477),
            (-14.501, 21.87), (-40.59, 21.87)]
    terrain("大厦 · 地形衔接", foot)
    plate.prism(foot, .017, .333)
    for s in SIGNS:
        for i in range(2):
            slab(plate, 0, s * (23.655 + .333 * i), 28.918, .363, .011,
                 .255 - i * .117)
    # A separate ribbon of trusses sits below the oversailing metal roof.
    for east, west, y0, y1, high in ((21.563, 58.199, -14.921, 20.77, BASE),
                                      (-39.546, -21.563, -20.704, 20.523, 43.912)):
        width, depth = west - east, y1 - y0
        cx, cy = (east + west) / 2, (y1 + y0) / 2
        slab(glass, cx, cy, width, depth, .333, high - 5.278)
        slab(dark, cx, cy, width - 1.387, depth - 1.387, high - 5.278, high - 1.728)
        slab(caps, cx, cy, width + .369, depth + .912, high - 5.977, high - 4.656)
        slab(caps, cx, cy, width + 2.371, depth + 2.341, high - 1.728, high)
        slab(trim, cx, cy, width + 2.526, depth + 2.495, high - .189, high + .168)
        for ratio in (.291, .497, .699):
            z = high * ratio
            slab(caps, cx, cy, width + .327, depth + .349, z - .79, z + .79)
        face = [(east, y0), (west, y0), (west, y1), (east, y1)]
        for side, (a, b) in enumerate(zip(face, face[1:] + face[:1])):
            if (side == 3 and cx > 0) or (side == 1 and cx < 0):
                continue
            f = Front(a, b)
            n = max(5, round(f.width / 1.521))
            seams(frames, [(*a, .333), (*b, .333),
                           (*b, high - 5.977), (*a, high - 5.977)],
                  n, 9, web, width=.111 if web else .059, offset=.091)
            count = int(ceil(f.width / 3.062))
            for i in range(count):
                z = high - 4.656 if i % 2 else high - 1.722
                frames.beam(f.point(f.width * i / count, z, .119),
                            f.point(f.width * (i + 1) / count, high * 2 - 6.378 - z, .119),
                            .367)
        if not web:
            seams(frames, [(east, y0, high + .168), (west, y0, high + .168),
                           (west, y1, high + .168), (east, y1, high + .168)],
                  23, 21, False, .036, .026)
            for i in range(4):
                slab(trim, cx + (i - 1.5) * 2.268, cy + 9.148, 2.21, 4.461,
                     high + .15, high + .376)
                slab(frames, cx + (i - 1.5) * 2.268, cy + 9.148, 2.08, 4.24,
                     high + .376, high + .398)
    # Lake-facing atrium and two open trusses align to the forward notch.
    y = -20.488
    x0, x1 = 21.568, 50.238
    x = (x0 + x1) / 2
    w = x1 - x0
    slab(glass, x, -17.719, w, 5.538, .333, 29.717)
    slab(dark, x, -17.908, w, 5.16, 29.717, 43.923)
    slab(trim, x, -17.738, w + .315, 6.056, 29.717, 31.227)
    slab(trim, x, -17.738, w + .315, 6.056, 38.527, 39.965)
    slab(caps, x, -17.86, w + 1.184, 8.572, 43.612, 45.362)
    slab(trim, x, -17.86, w + 1.318, 8.712, 45.362, 45.594)
    for h in (12.802, 20.518):
        slab(caps, x, -18.267, w + .119, 4.926, h, h + 1.496)
    for a, b in (((x0, y), (x1, y)), ((x1, y), (x1, -14.922))):
        f = Front(a, b)
        n = round(f.width / 1.54)
        seams(frames, [(*a, .333), (*b, .333), (*b, 38.527), (*a, 38.527)],
              n, 11, web, .127 if web else .063, .073)
        count = 4 if f.width > 10 else 1
        for i in range(count):
            for z0, z1 in ((31.225, 38.528), (39.97, 43.613)):
                strip(frames, f, f.width * i / count, z0 if i % 2 else z1,
                      f.width * (i + 1) / count, z1 if i % 2 else z0,
                      .291, .134, web)
        if f.width > 10:
            for i in range(9):
                strip(trim, f, f.width * i / 9, 43.613 if i % 2 else 39.97,
                      f.width * (i + 1) / 9, 39.97 if i % 2 else 43.613, .321, .209, web)
    for xsign in SIGNS:
        slab(trim, x + 8.634 * xsign, -20.725, .995, .671, .333, 13.417)
    slab(trim, x, -20.725, 18.251, .665, 12.203, 13.416)
    slab(dark, x, -20.579, 16.155, .37, .333, 11.241)
    for i in range(-5, 6):
        slab(frames, x + i * 1.394, -20.867, .102, .296, .333, 11.294)
    # North-facing LED panel left blank. Its programme changes over time.
    slab(hidden, 58.61, 3.718, .834, 26.614, 21.712, 36.274)
    slab(dark, 59.053, 3.718, .163, 25.996, 22.035, 35.95)
    slab(trim, 58.545, -.199, .688, 24.994, 12.328, 14.592)
    mark = Repeat("北翼 · 行徽")
    bank_mark(mark, 0, 0, 0, 2.18)
    mark.poses.append(placement((59.002, -7.966, 13.46), pi / 2))
    mark.link()
    base.finish()


def crown_path(tier):
    """Each tier is a stepped diamond. On the lowest two the front is clipped
    by the width of the shaft. The top becomes the square housing of the logo."""
    increment = 4.005
    cuts = tier if tier <= 4 else 3
    radius = 4.652 + increment * min(tier, 4)
    half = radius - cuts * increment
    path = [(-half, -radius), (half, -radius)]
    for i in range(cuts):
        x = half + i * increment
        y = -radius + (i + 1) * increment
        path.extend([(x, y), (x + increment, y)])
    return path


def lantern(web):
    """Six tiers with an inner shadow shell and a freestanding braced veil."""
    frame = Repeat("水晶塔冠")
    inner = Assembly("塔冠内部")
    screen = inner.part("透空背衬", "tvGlass")
    truss = frame.part("斜撑", "steel")
    glass = frame.part("银色压条", "bridgeSteel")
    light = frame.part("四角镜片", "tvSteel")
    step = (SPIRE - FLOORS) / 6
    for tier in range(6):
        z1 = SPIRE - tier * step
        z0 = z1 - step
        path = crown_path(tier)
        core = [(x * cos(a) - y * sin(a), x * sin(a) + y * cos(a))
                for a in ANGLES for x, y in path[:-1]]
        inset = .959 if tier == 0 else .672
        screen.prism([(x * inset, y * inset) for x, y in core], z0, z1)
        for a, b in zip(path, path[1:]):
            side = Front(a, b)
            n = max(1, round(side.width / 4.152))
            for i in range(n):
                u0, u1 = side.width * i / n, side.width * (i + 1) / n
                thickness = .282 if web else .203
                for s in SIGNS:
                    strip(truss, side, u0, z0 - .003 if s < 0 else z1,
                          u1, z1 if s < 0 else z0, thickness, -.192, web)
                if web:
                    strip(glass, side, u0, z0, u0, z1, .173, -.014, True)
                else:
                    for h in (.264, .497, .73):
                        side.box(light, (u0 + u1) / 2, z0 + h * step,
                                 u1 - u0, .136, .078)
                    for u in ((u0 + u1) / 2, u0):
                        side.box(truss, u, (z0 + z1) / 2, .121, .143, step)
                    for k in (1, 2):
                        side.box(glass, u0 + (u1 - u0) * k / 3, (z0 + z1) / 2,
                                 .079, .151, step, .078)
            for z in (z0 + .092, z1 - .108):
                strip(glass, side, 0, z, side.width, z, .196, .065, web)
            strip(light, side, 0, z0, 0, z1, .223, .101, web)
            if web:
                for h in (.333, .667):
                    strip(light, side, 0, z0 + step * h, side.width, z0 + step * h,
                          .171, .019, True)
    slab(inner.part("顶棚", "tvSteel"), 0, 0, 9.332, 9.332, SPIRE - .157, SPIRE)
    slab(frame.part("行徽背板", "bridgeSteel"), 0, -4.698, 8.614, .244, SPIRE - 5.794, SPIRE - .271)
    bank_mark(frame, 0, 4.947, SPIRE - 3.039, 6.171)
    frame.poses += [placement((0, 0, 0), a) for a in ANGLES]
    frame.link()
    inner.finish()


def antenna(web):
    steel = Repeat("四棱天线")
    girder = steel.part("外弦", "steel")
    webbing = steel.part("交叉腹杆", "tvSteel")
    insert = steel.part("通信振子", "bridgeSteel")
    intervals = 10
    h = 39.879 / intervals
    for i in range(intervals):
        z = SPIRE + h * i
        bottom, top = 1.451 - i * .067, 1.451 - (i + 1) * .067
        for s in SIGNS:
            webbing.beam((s * bottom, -bottom, z), (-s * top, -top, z + h),
                         .226 if web else .164)
        girder.beam((bottom, -bottom, z), (top, -top, z + h), .262 if web else .211)
        girder.beam((-top, -top, z + h), (top, -top, z + h), .173 if web else .113)
        if not web:
            r = (top + bottom) / 2
            webbing.beam((-r, -r, z + h / 2), (r, -r, z + h / 2), .063)
    # The outriggers land on cross rails between the tapering corner chords.
    for z in (SPIRE + 1.337, SPIRE + 10.937):
        r = 1.451 - .067 * (z - SPIRE) / h
        girder.beam((-r, -r, z), (r, -r, z), .144)
        girder.beam((0, -r, z), (0, -2.55, z), .122)
        insert.cylinder(0, -2.472, z - .183, z + 3.397, .14, 6 if web else 10)
    steel.poses += [placement((0, 0, 0), a) for a in ANGLES]
    steel.link()
    pin = Assembly("避雷针")
    for s in SIGNS:
        for t in SIGNS:
            pin.part("钢顶", "steel").beam((s * .781, t * .781, SPIRE + 39.879),
                                           (0, 0, 327.378), .168)
    pin.part("尖顶", "steel").lathe(
        [(.374, 327.172), (.374, 327.764), (.18, 327.822), (.137, HEIGHT - 1.346),
         (.087, HEIGHT)], sides=6 if web else 12)
    pin.finish()


def build(web=False):
    podium(web)
    office(web)
    portal(web)
    lantern(web)
    antenna(web)
