"""张之洞与武汉博物馆 · suspended steel gallery and its two circulation cores.

The floor plan, roof plan and south elevation share a scale. Their common
corners fix the ends of each seam. The registered Tripo bow and Hufton+Crow
obliques resolve which side of each curve faces the street.
"""

from math import cos, pi, sin, tau

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from gardens import Assembly, slab
from industrial import ground
from mesh import Part, placement

REFERENCE = (77.8, -79, (1.95, -3.15, 0))
DIRECTION = (.567, -1, .245)
DETAILS = (
    ("prow", "钢板折面与三角格窗", (26.8, -2.6, 23.74), (1, -.29, .096), 52.9),
    ("court", "入口玻璃塔与悬空展厅", (3.22, -4.11, 14.56), (-.279, -1, .183), 62.6),
)
BACKDROP = (.737, .695, .614, 1)
SUN = (.399, .873, -.728)
EXPOSURE = -.223

# Intersections of the four upper and four lower seams in metres. The
# narrow, high end of the gallery is to the viewer's right on the street.
TIP = Vector((45.14, -5.59, 27.14))
PEAK = Vector((27.31, -2.58, 39.28))
FORE = Vector((-32.39, -14.95, 28.14))
KEEL = Vector((-27.69, -18.84, 14.67))
TOP = Vector((-45.16, 1.83, 25.04))
BASE = Vector((-45.03, 3.34, 15.52))
BOW = Vector((12.58, 18.81, 6.96))
AFT = Vector((6.88, 14.84, 24.07))


def arc(a, b, sag=0, dy=0):
    bend = Vector((0, dy, -sag))
    return lambda t: a.lerp(b, t) + bend * (4 * t * (1 - t))


def surface(low, high, start, end):
    """Interpolate all four surveyed edges, so adjacent curved steel faces meet."""
    def at(u, v):
        a = start(v) - low(0).lerp(high(0), v)
        b = end(v) - low(1).lerp(high(1), v)
        return low(u).lerp(high(u), v) + a.lerp(b, u)
    return at


def clad(site, label, fn, holes, nu, nv, web, *, roof=False):
    """Tessellate a ruled surface with cut-outs, reveal returns and recessed glass."""
    sheet = site.part(label + " · 钢板", "tvWhite" if not roof else "paleGranite")
    sheet.smooth_angle = 32
    panes = site.part(label + " · 内玻璃", "deepGlass")
    seams = site.part(label + " · 三角分缝", "bridgeSteel")
    # Force the edges of the openings into a regular grid before lifting it
    # to the curved surface. The slot width and mullions then survive in silhouette.
    pts = [Vector((i * 1., j * 1.)) for j in range(nv + 1) for i in range(nu + 1)]
    loops = [[0, nu, len(pts) - 1, len(pts) - 1 - nu]]
    for loop in holes:
        loops.append(list(range(len(pts), len(pts) + len(loop))))
        pts.extend(Vector((x * nu, y * nv)) for x, y in loop)
    uv, _, faces, _, _, source = delaunay_2d_cdt(pts, [], loops, 1, .00001)
    vertices = [fn(t.x / nu, t.y / nv) for t in uv]
    center = fn(.5, .5)
    normal = (fn(.51, .5) - center).cross(fn(.5, .51) - center)
    direction = 1 if normal.dot(center - Vector((0, 0, 17))) > 0 else -1
    solid, cut = [], []
    edge_set = set()
    for face, origins in zip(faces, source):
        tri = tuple(face[::direction])
        if any(i > 0 for i in origins):
            cut.append(tri)
            for a, b in zip(tri, tri[1:] + tri[:1]):
                if (b, a) in edge_set:
                    edge_set.remove((b, a))
                else:
                    edge_set.add((a, b))
            continue
        solid.append(tri)
        if not web:
            a, b, c = [vertices[k] for k in tri]
            n = (b - a).cross(c - a).normalized()
            for i, j in zip(tri, tri[1:] + tri[:1]):
                if i > j:
                    continue
                s, e = vertices[i] + n * .008, vertices[j] + n * .008
                offset = n.cross(e - s).normalized() * .0113
                seams.solid([s - offset, e - offset, e + offset, s + offset], [(0, 1, 2, 3)])
    active = {i: j for j, i in enumerate(sorted({v for face in solid for v in face}))}
    sheet.solid([vertices[i] for i in active], [tuple(active[k] for k in tri) for tri in solid])
    if not cut:
        return
    mesh = {i: j for j, i in enumerate(sorted({v for face in cut for v in face}))}
    inset = {}
    for k in mesh:
        u, v = uv[k].x / nu, uv[k].y / nv
        n = (fn(u + .001, v) - vertices[k]).cross(fn(u, v + .001) - vertices[k]).normalized()
        inset[k] = vertices[k] - direction * n * .49
    panes.solid(list(inset.values()), [tuple(mesh[k] for k in tri) for tri in cut])
    for i, j in sorted(edge_set):
        sheet.solid([vertices[i], vertices[j], inset[j], inset[i]], [(0, 1, 2, 3)])


def slits(face, axis, rows):
    """Set sill and head heights in elevation, then project them onto a sloping face."""
    def locate(x, z):
        left, right = 0., 1.
        for _ in range(19):
            u = (left + right) / 2
            lo, hi = face(u, 0), face(u, 1)
            v = (z - lo.z) / (hi.z - lo.z)
            if (lo.lerp(hi, v)[axis] < x) == (axis == 1):
                left = u
            else:
                right = u
        if not (0 < u < 1 and 0 < v < 1 and abs(face(u, v)[axis] - x) < .04):
            raise ValueError((x, z, u, v))
        return u, v

    result = []
    for start, end, count, sill, head_a, head_b, slope in rows:
        d = (end - start) / count
        for i in range(count):
            a = start + (i + .121) * d
            b = a + .683 * d
            high = head_a + (head_b - head_a) * (i + .5) / count
            dx = slope * (high - sill)
            loop = [locate(a, sill), locate(b, sill), locate(b + dx, high), locate(a + dx, high)]
            result.append(loop if axis == 1 else loop[::-1])
    return result


def vessel(site, web):
    front_low = arc(TIP, KEEL, 9.607, -2.393)
    front_high = arc(PEAK, FORE, 6.768, -1.895)
    rear_low = arc(BOW, BASE, 1.684, .418)
    rear_high = arc(AFT, TOP, 2.341, .698)
    far_low = arc(KEEL, BASE, 1.389)
    far_high = arc(FORE, TOP, .84)
    near_low = arc(TIP, BOW, 3.64, 1.05)
    near_high = arc(PEAK, AFT, 1.761, .313)
    nose, tail = arc(TIP, PEAK), arc(KEEL, FORE)
    heel, shoulder = arc(BOW, AFT), arc(BASE, TOP)
    n, m, r = (23, 7, 10) if web else (52, 15, 21)
    facade = surface(front_low, front_high, nose, tail)
    # Pitched opening split by the intermediate floor, plus two strip windows.
    front = slits(facade, 0, [
        (23.14, 36.41, 11, 26.277, 28.912, 28.912, -.049),
        (23.14, 36.41, 11, 29.568, 36.139, 30.031, -.049),
        (13.73, 21.391, 7, 27.637, 29.641, 30.792, -.069),
        (-17.251, -2.023, 14, 16.447, 19.106, 19.106, -.019),
        (-26.213, -19.519, 7, 21.427, 23.85, 23.85, -.042),
    ])
    clad(site, "临街立面", facade, front, n, m, web)
    bow = surface(near_low, near_high, nose, heel)
    end = slits(bow, 1, [
        (-2.097, 6.862, 11, 25.859, 28.263, 28.263, .087),
        (-2.097, 6.862, 11, 28.907, 36.127, 29.173, .087),
        (10.456, 15.301, 8, 13.723, 16.291, 16.291, -.049),
    ])
    clad(site, "船首", bow, end, r, m, web)
    watch = [[(.268, .288), (.741, .358), (.674, .549), (.244, .499)]]
    clad(site, "临厂观景窗", surface(rear_low, rear_high, heel, shoulder), watch, n, m, web)
    clad(site, "船尾", surface(far_low, far_high, tail, shoulder), [], r, m, web)
    clad(site, "甲板", surface(front_high, rear_high, near_high, far_high), [], n, r, web, roof=True)
    clad(site, "龙骨", surface(front_low, rear_low, near_low, far_low), [], n, r, web, roof=True)


def curtain(site, label, corners, low, high, web, *, cap=True):
    pane = site.part(label + " · 玻璃", "tvGlass")
    frame = site.part(label + " · 幕墙框", "tvSteel")
    steel = site.part(label + " · 横梁", "paleGranite")
    pane.prism(corners, low, high)
    for a, b in zip(corners, corners[1:] + corners[:1]):
        start, end = Vector(a), Vector(b)
        n = round((end - start).length / (3.13 if web else 1.379))
        steel.box((*start, (low + high) / 2), (.598, .598, high - low))
        if cap:
            steel.beam((*start, high), (*end, high), .623, .76)
        if not web:
            levels = round((high - low) / 1.573)
            for j in range(1, levels):
                z = low + j * (high - low) / levels
                frame.beam((*start, z), (*end, z), .097)
        for i in range(1, n):
            x, y = start.lerp(end, i / n)
            slab(frame, x, y, .138, .138, low, high)


def towers(site, web):
    entry = [(23.76, -17.63), (23.76, 1.58), (3.61, 10.27), (3.61, -8.955)]
    terrace = [(23.76, -17.63), (23.76, -7.474), (7.038, -10.431)]
    block = [(-29.863, -8.709), (-19.90, -8.709), (-19.90, 16.344), (-29.863, 16.344)]
    curtain(site, "入口大堂", entry, .117, 15.421, web, cap=False)
    curtain(site, "瞭望台", terrace, 15.421, 25.715, web)
    belt = site.part("裙梁", "paleGranite")
    belt.beam((*entry[0], 15.421), (*entry[3], 15.421), .269, .252)
    belt.beam((*entry[0], 15.421), (*terrace[1], 15.421), .269, .252)
    curtain(site, "后厅", block, .122, 26.91, web)
    steel = site.part("跨层斜撑", "paleGranite")
    glass = site.part("入口门厅", "deepGlass")
    slab(glass, 3.496, .232, 1.463, 6.861, .095, 5.031)
    for j in (-1, 0, 1):
        slab(steel, 2.776, j * 2.21, .297, .196, .074, 5.099)
    for a, b in ((entry[0], entry[1]), (entry[1], entry[2]),
                 (block[0], block[3]), (block[1], block[2])):
        start, end = Vector(a), Vector(b)
        steel.beam((*start, .186), (*end, 9.638), .756, .896)
        steel.beam((*start, 8.548), (*end, .186), .626, .671)
    steel.beam((23.71, -17.657, .138), (8.1, -10.869, 25.714), .664)
    steel.beam((23.76, -17.69, 13.627), (16.6, -14.596, 25.745), .721)
    steel.beam((23.76, -17.624, 25.723), (23.76, -9.243, 15.707), .671)
    steel.beam((-29.895, -8.616, .169), (-29.895, 9.519, 26.81), .82)
    steel.beam((-29.895, 15.917, 10.61), (-29.895, 3.243, 26.81), .837)
    steel.beam((-29.895, -8.709, 19.334), (-29.895, 16.344, 17.821), .712)
    # Screened roof terrace and the photovoltaic strip on the rectangular core.
    deck = site.part("屋顶花园", "granite")
    deck.prism(terrace, 25.651, 25.848)
    deck.prism(block, 26.83, 27.114)
    slab(deck, -27.106, 3.783, 4.135, 20.572, 27.019, 28.143)
    cloth = site.part("光伏板", "deepGlass")
    slab(cloth, -27.117, 3.732, 2.923, 10.356, 28.113, 28.252)
    if not web:
        for i in range(15):
            slab(steel, -27.113, 3.792 + i * .65 - 4.54, 2.932, .068, 28.227, 28.281)
        for i in (-1, 1):
            slab(deck, -21.723, 3.718 + 6.491 * i, 1.883, 8.564, 27.1, 27.47)


def plaza(site, web):
    # Old steelworks to the west. The compass pavement lies beside the café entrance.
    pavement = site.part("石坪", "paleGranite")
    brass = site.part("方位线", "bronze")
    step = site.part("阶梯剧场", "granite")
    x, y = -17.118, 19.036
    slab(pavement, 0, 3.427, 95.3, 57.92, .049, .132)
    pavement.cylinder(x, y, .116, .217, 13.924, 24 if web else 64)
    brass.cylinder(x, y, .213, .246, 1.047, 12 if web else 32)
    for i in range(8 if web else 16):
        a = i * tau / (8 if web else 16) + .14
        brass.beam((x + cos(a), y + sin(a), .233), (x + 13.75 * cos(a), y + 13.75 * sin(a), .233), .079)
    count = 13 if web else 36
    for j in range(3):
        for i in range(count):
            a, b = i * pi / count, (i + 1) * pi / count
            r = 10.61 + j * 1.047
            step.prism([(x + rr * cos(t), y + rr * sin(t))
                        for rr, t in ((r, a), (r + 1.041, a), (r + 1.041, b), (r, b))],
                       .197, .376 + j * .187)
    if not web:
        joints = site.part("广场扇形铺装", "granite")
        for i in range(11):
            a = i * .125 - .612
            joints.beam((4.03, .52, .135), (46.56, .52 + 35 * sin(a), .135), .057, .018)
        for i in range(1, 13):
            d = 6.224 + 3.018 * i
            joints.beam((d, -d * .492, .135), (d, d * .492, .135), .043, .019)
        bollard = Part("前场地灯", "tvSteel")
        bollard.cylinder(0, 0, .061, .572, .093, 10)
        bollard.instance([placement((x * 3.45, -21.81, 0)) for x in range(-11, 12)])


def build(web=False):
    ground("临街台地", 99.41, 62.12, y=3.704, material="granite")
    site = Assembly("张之洞与武汉博物馆")
    plaza(site, web)
    towers(site, web)
    vessel(site, web)
    return site.finish()
