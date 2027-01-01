"""武汉美术馆琴台馆 · four roof courts and the public walk above Moon Lake.

The Tripo view resolves the recessed curtain wall and the freestanding sign.
Use the lake outline of OSM relation 20264455, the published 23.55 m height
and the sections and roof plan of Atelier Deshaus for the stepped landscape.
Local X points to the lake, -Y towards the entrance plaza.
"""
from math import atan2, ceil, cos, hypot, sin, tau

import numpy as np
from mathutils.geometry import delaunay_2d_cdt

from civic import _section
from gardens import Assembly, loft, rails, slab
from hankou_facades import Front, Repeat, terrain
from industrial import lettering
from tower import raised_inscription

REFERENCE = (70.91, -90, (-55.082, -25.146, -.78))
DIRECTION = (-1, -.737, .962)
SUN = (-.87, .784, -.884)
EXPOSURE = -.17
DETAILS = (
    ("plaza", "西广场 · 清水墙与入口雨篷", (-32, -44, 7.14), (-.283, -1, .273), 106.7),
    ("court", "山径 · 露台与天光", (-35, -10, 12.35), (-.873, -.537, .71), 78.57),
)

EDGE = [(-81.09, -46.78), (-80.02, -47.64), (-26.62, -47.67), (-3.69, -50.19),
        (11.07, -51.94), (30.61, -55.45), (40.46, -57.09), (55.26, -61.73),
        (65.41, -65.9), (73.41, -43.42), (77.61, -28.16), (79.93, -18.16),
        (81, -11.36), (81.57, 3.72), (80.78, 19.49), (78.23, 33.17), (75.76, 42.5),
        (72.05, 50.06), (66.66, 57.51), (63.69, 54.81), (56.3, 60.43),
        (46.93, 64.34), (39.26, 65.79), (31.51, 65.77), (8.04, 63.63),
        (-1.98, 63.27), (-81.57, 62.97)]
COURTS = [
    [(-56.3, -17.1), (-55.1, -5.43), (-44.3, 2.4), (-35.74, -.51),
     (-34.83, -6.48), (-40.86, -14.06), (-50.65, -17.84)],
    [(18.55, 20), (21.3, 27.5), (29, 32.3), (41, 33.1), (49.02, 28.6),
     (54.5, 19.6), (50.5, 10.2), (45.6, 8.8), (38.2, 13.2), (26, 13.5)],
    [(14.12, -33), (17.8, -30.36), (24.39, -29.46), (31.08, -34),
     (29.12, -40.35), (24, -43.54), (17.86, -41.54)],
    [(-56.53 + 3.79 * cos(-t * tau / 10), 40.9 + 5.16 * sin(-t * tau / 10)) for t in range(10)],
]
MEADOWS = [
    [(-79, -43), (-78, -24), (-76, -3), (-67, 12), (-64, 0), (-64.5, -12),
     (-64, -23), (-62, -36), (-69, -43)],
    [(54, -61), (42, -54), (43, -48), (53, -29), (46, -24), (51, 6), (56, 18),
     (50, 33), (39, 41), (24, 43), (11, 40), (-6, 35), (-18, 40),
     (-28, 51), (-27, 60), (5, 61), (35, 64), (53, 60), (64, 53), (72, 45),
     (78, 28), (80, 7), (78, -21), (73, -41), (64, -63)],
]
# Approximate sections along the four eaves, then the internal ridges and valleys.
LEVELS = [
    (-81, -47, 9.8), (-72, -47, 9.8), (-50, -47, 9.8), (-32, -47, 9.8),
    (-24, -48, 10.4), (-13, -49, 11.97), (-6, -50, 12.46), (1, -50, 11.53),
    (13, -52, 7.9), (27, -55, 4.49), (39, -57, 1.89), (51, -60, .64),
    (58, -63, 1.95), (65, -66, .52), (73, -44, .68), (80, -20, .63),
    (81, 4, .57), (78, 33, .57), (67, 56, .53), (49, 64, 1.48),
    (35, 66, 3.43), (17, 64, 6.82), (0, 63, 8.75), (-22, 63, 9.8),
    (-51, 63, 9.8), (-81, 63, 9.8), (-81, 41, 9.8), (-81, 24, 9.8),
    (-81, 16, 9.32), (-81, 6, 6.63), (-81, -6, 3.76), (-81, -17, 5.97),
    (-81, -32, 9.04), (-81, -40, 9.71),
    (-72, -36, 9.83), (-70, -21, 8.24), (-71, -6, 8.46), (-70, 14, 9.89),
    (-67, 37, 9.81), (-45, 52, 9.85), (-53, 34, 9.8), (-58, 19, 10.74),
    (-60, 0, 12.62), (-58, -16, 10.31), (-52, -29, 9.99), (-40, -36, 10.64),
    (-45, 7, 18.7), (-43, -4, 16.62), (-42, -21, 14.42), (-39, 23, 13.27),
    (-35, 41, 10.48), (-29, -8, 17.4), (-28, -29, 13.7), (-25, 9, 16.76),
    (-21, 23, 14.36), (-21, 40, 12.08), (-6, 46, 12.69), (-7, 29, 15.99),
    (-10, 9, 19.71), (-8, -31, 17.63), (-15, -11, 21.62), (-7, -12, 23.55),
    (0, -13, 22.61), (4, -4, 21.39), (7, -27, 17.37), (11, -40, 13.69),
    (15, -17, 19.42), (16, 1, 17.68), (18, 14, 14.52), (20, 28, 11.98),
    (6, 39, 11.01), (24, 49, 8.38), (34, 33, 10.86), (48, 26, 10.08),
    (54, 18, 9.41), (48, 9, 11.56), (34, 11, 14.25), (32, -5, 16.42),
    (32, -21, 15.27), (30, -35, 11.81), (22, -44, 8.43), (36, -45, 7.11),
    (53, -47, 5.35), (48, -32, 8.51), (53, -16, 9.32), (50, 0, 11.12),
    (65, -32, 5.97), (61, -9, 7.55), (66, 10, 5.23), (56, 39, 5.04),
    (45, 47, 5.74), (69, 33, 2.31),
]


def curve(nodes, steps, closed=True):
    points = np.asarray(nodes, dtype=float)
    if closed:
        points = np.concatenate((points[-1:], points, points[:2]))
    else:
        points = np.concatenate((points[:1], points, points[-1:]))
    path = []
    for a, b, c, d in zip(points, points[1:], points[2:], points[3:]):
        for t in np.arange(steps) / steps:
            path.append(tuple(b + .5 * t * (c - a + t * (2*a - 5*b + 4*c - d + t * (3*(b-c) + d-a)))))
    return path if closed else path + [nodes[-1]]


def kernel(points, control):
    delta = np.asarray(points)[:, None, :] - control[None, :, :]
    r2 = np.einsum("ijk,ijk->ij", delta, delta)
    return r2 * np.log(r2 + 1e-9)


def surface():
    """Thin-plate spline through the roof sections, with a planar tail."""
    control = np.array(LEVELS)
    xy = control[:, :2]
    tail = np.column_stack((xy, np.ones(len(xy))))
    matrix = np.block([[kernel(xy, xy), tail], [tail.T, np.zeros((3, 3))]])
    coeff = np.linalg.solve(matrix, np.r_[control[:, 2], 0., 0., 0.])

    def height(points):
        xy2 = np.asarray(points)
        z = kernel(xy2, xy) @ coeff[:-3] + xy2 @ coeff[-3:-1] + coeff[-1]
        return np.clip(z, .48, 23.55)

    return height


def simplify(line, error):
    """Retain roof ridges and the turn back around each opening."""
    if len(line) < 3:
        return line
    x, y = line[0]
    dx, dy = line[-1][0] - x, line[-1][1] - y
    if dx == dy == 0:
        cut = len(line) // 2
    else:
        diff, cut = max((abs(dx * (v - y) - dy * (u - x)), i) for i, (u, v) in enumerate(line))
        if diff < error * hypot(dx, dy):
            return [line[0], line[-1]]
    return simplify(line[:cut+1], error)[:-1] + simplify(line[cut:], error)


def contours(height, intervals, web):
    """Trace the elevation cuts on a temporary grid before triangulating.

    Connect equal-height segments by grid edge. Simplification takes place
    along a contour so the exported treads have no underlying grid seams.
    """
    pitch = 2 if web else 1
    xy = [(x, y) for x in range(-84, 85, pitch) for y in range(-69, 70, pitch)]
    nx = len(range(-69, 70, pitch))
    samples = np.concatenate([height(xy[i:i+2048]) for i in range(0, len(xy), 2048)])
    edges = {}
    for i in range(len(xy) - nx):
        if i % nx == nx - 1:
            continue
        cell = [i, i + 1, i + nx + 1, i + nx]
        z = samples[cell]
        for level in range(ceil(min(z) / intervals - .55 / intervals + .5),
                           ceil(max(z) / intervals - .55 / intervals + .5)):
            cut = .55 + (level - .5) * intervals
            points = []
            for a, b in zip(cell, cell[1:] + cell[:1]):
                if (samples[a] < cut) == (samples[b] < cut):
                    continue
                if a > b:
                    a, b = b, a
                u = (cut - samples[a]) / (samples[b] - samples[a])
                x, y = xy[a]
                points.append((x + (xy[b][0] - x) * u, y + (xy[b][1] - y) * u))
            for a, b in zip(points[::2], points[1::2]):
                edges.setdefault(a, []).append(b)
                edges.setdefault(b, []).append(a)
    ends = [p for p, q in edges.items() if len(q) == 1]
    for p in ends + list(edges):
        if p not in edges:
            continue
        line = [p]
        while p in edges:
            q = edges.pop(p)
            p = next((v for v in q if v in edges), None)
            if p is None:
                if line[0] in q:
                    line.append(line[0])
                break
            line.append(p)
        if len(line) > 1:
            yield simplify(line, .186 if web else .042)


def inside(points, path):
    x, y = points.T
    mask = np.zeros(len(points), bool)
    for (u, v), (a, b) in zip(path, path[1:] + path[:1]):
        if v != b:
            mask ^= ((y < v) != (y < b)) & (x < u + (y - v) * (a - u) / (b - v))
    return mask


def terrace_levels(tris, centroids, xy, ridge_edges, height, pitch):
    """Keep one level on each connected tread, including thin edge triangles."""
    roots = list(range(len(tris)))

    def root(i):
        while roots[i] != i:
            roots[i] = roots[roots[i]]
            i = roots[i]
        return i

    neighbors = {}
    for index, (a, b, c) in enumerate(tris):
        for u, v in ((a, b), (b, c), (c, a)):
            edge = min(u, v), max(u, v)
            if edge not in ridge_edges:
                other = neighbors.setdefault(edge, index)
                roots[root(other)] = root(index)
    labels = [root(i) for i in range(len(tris))]
    a, b, c = xy[tris].transpose(1, 0, 2)
    area = abs((b[:,0] - a[:,0]) * (c[:,1] - a[:,1]) - (b[:,1] - a[:,1]) * (c[:,0] - a[:,0]))
    weighted = np.bincount(labels, weights=height(centroids) * area)
    mean = weighted[labels] / np.maximum(1e-10, np.bincount(labels, weights=area)[labels])
    return .55 + np.round((mean - .55) / pitch) * pitch


def roof(site, web, height, courts):
    pitch = 23 / (40 if web else 115)
    lawns = [curve(controls, 3 if web else 9) for controls in MEADOWS]
    points, edges = [], []
    eaves = []
    for a, b in zip(EDGE, EDGE[1:] + EDGE[:1]):
        wall = Front(a, b)
        n = ceil(wall.width / 5.25)
        eaves.extend(wall.point(wall.width * j/n, 0)[:2] for j in range(n))
    for line in [eaves, *courts, *lawns]:
        start = len(points)
        points.extend(line)
        edges.extend((start + j - 1, start + j) for j in range(1, len(line)))
        edges.append((len(points) - 1, start))
    first_ridge = len(edges)
    for line in contours(height, pitch, web):
        start = len(points)
        points.extend(line)
        edges.extend((start + j - 1, start + j) for j in range(1, len(line)))
    pts, links, faces, _, origins, _ = delaunay_2d_cdt(points, edges, [], 0, .0007)
    ridges = {tuple(sorted(link)) for link, ids in zip(links, origins) if ids and max(ids) >= first_ridge}
    xy = np.asarray(pts)
    tris = np.asarray(faces)
    centroids = xy[tris].mean(axis=1)
    select = inside(centroids, EDGE)
    for ring in courts:
        select &= ~inside(centroids, ring)
    centroids = centroids[select]
    grass = inside(centroids, lawns[0]) | inside(centroids, lawns[1])

    def sample(positions):
        return np.concatenate([height(positions[i:i+2048]) for i in range(0, len(positions), 2048)])

    z = terrace_levels(tris[select], centroids, xy, ridges, sample, pitch)
    base = np.maximum(sample(xy) - 1.12, .082)
    treads = site.part("覆山 · 白石踏面", "tvWhite")
    risers = site.part("覆山 · 不锈钢踢面", "paleGranite")
    meadow = site.part("覆山 · 地被", "pineNeedles")
    fascia = site.part("清水混凝土 · 挑檐", "tvWhite")
    soffit = site.part("清水混凝土 · 檐底", "paleGranite")
    pending = {}
    for tri, top, green in zip(tris[select], z, grass):
        a, b, c = tri
        part = meadow if green else treads
        part.solid([(*xy[i], top) for i in tri], [(0, 1, 2)])
        if not web:
            soffit.solid([(*xy[i], base[i]) for i in tri], [(2, 1, 0)])
        for i, j in ((a, b), (b, c), (c, a)):
            if (j, i) not in pending:
                pending[i, j] = top
                continue
            other = pending.pop((j, i))
            if abs(top - other) > .001:
                risers.solid([(*xy[i], other), (*xy[j], other), (*xy[j], top), (*xy[i], top)],
                             [(0, 1, 2, 3)])
    for (i, j), top in pending.items():
        fascia.solid([(*xy[i], base[i]), (*xy[j], base[j]), (*xy[j], top), (*xy[i], top)],
                     [(0, 1, 2, 3)])
    if web:
        # Reuse every perimeter vertex to close the soffit. Keep only
        # a sparse grid on the concealed underside of the roof.
        nodes = {p: k for k, p in enumerate(sorted({p for edge in pending for p in edge}))}
        rim = [(nodes[i], nodes[j]) for i, j in pending]
        grid = [(x, y) for x in range(-75, 80, 8) for y in range(-60, 62, 8)]
        corners = [tuple(xy[i]) for i in nodes] + grid
        underside, _, faces, *_ = delaunay_2d_cdt(corners, rim, [], 0, .0007, False)
        coords = np.asarray(underside)
        depths = np.maximum(height(coords) - 1.12, .082)
        centers = coords[np.asarray(faces)].mean(axis=1)
        valid = inside(centers, EDGE)
        for ring in courts:
            valid &= ~inside(centers, ring)
        for tri in np.asarray(faces)[valid]:
            soffit.solid([(*coords[i], depths[i]) for i in tri], [(2, 1, 0)])


def galleries(site, web, height):
    """Recessed gallery elevations, starting at the west corner of the plaza."""
    glass = site.part("展厅 · 落地幕墙", "wtGlass")
    shadow = site.part("展厅 · 槽口", "deepGlass")
    white = site.part("展厅 · 清水混凝土", "tvWhite")
    jamb = Repeat("展厅 · 竖梃")
    metal = jamb.part("黑钛", "qcScreen")
    if web:
        metal.solid([(-.089, 0, 0), (.089, 0, 0), (.089, 0, 1), (-.089, 0, 1)], [(0, 1, 2, 3)])
    else:
        slab(metal, 0, 0, .079, .246, 0, 1)
    # A flag at a corner identifies glazing until the next joint.
    walls = [(-77.3, -42.5, True), (-63.7, -42.5, False), (-50.6, -42.5, True),
             (-37.8, -42.5, False), (-27.9, -42.5, True), (-19.7, -43.7, True),
             (-4.2, -41.5, False), (1.6, -42.3, True), (11, -45, True),
             (28.9, -49.7, False), (47.2, -53.2, False), (62.1, -59.6, True),
             (68.2, -42, True), (74, -18, False), (76, 8, False), (72.5, 32, False),
             (60.1, 51.6, True), (38, 59.6, False), (20, 59, True), (4, 58.3, False),
             (-7.1, 58.2, True), (-34.9, 58.2, False), (-53.2, 58.2, True),
             (-77.3, 58.2, True), (-77.3, 39, False), (-77.3, 26, True),
             (-77.3, 12, False), (-77.3, 1.5, True), (-77.3, -21, False),
             (-77.3, -29, True)]
    for j, (x, y, glazed) in enumerate(walls):
        f = Front((x, y), walls[(j + 1) % len(walls)])
        count = ceil(f.width / (1.37 if glazed else 2.65))
        u = np.linspace(0, f.width, count + 1)
        h = np.maximum(.182, height([f.point(k, 0)[:2] for k in u]) - .73)
        for i in range(count):
            v, w = u[i], u[i+1]
            p, q = h[i], h[i+1]
            part = glass if glazed else white
            part.solid([f.point(v, .03), f.point(w, .03), f.point(w, q), f.point(v, p)], [(0, 1, 2, 3)])
            if glazed and max(p, q) > 1:
                jamb.poses.append(f.place(v, .039, .098, scale=(1, 1, p - .054)))
                shadow.solid([f.point(v, p - 1.06, .018), f.point(w, q - 1.06, .018),
                              f.point(w, q, .018), f.point(v, p, .018)], [(0, 1, 2, 3)])
                if not web:
                    for z in (2.8, 5.5, 8.2, 10.9):
                        if z < min(p, q):
                            f.box(shadow, (v+w)/2, z, w-v, .153, .071, .054)
            if not web and not glazed:
                f.box(shadow, v, p/2, .014, .019, p)
                for k in range(1, int(min(p, q) / 1.225)):
                    f.box(shadow, (v+w)/2, k * 1.225, w-v, .013, .015)
    jamb.link()
    for x, y, w in ((-44.2, -42.64, 5.12), (-10.61, -42.68, 6.92), (7.2, -44.22, 5.71)):
        slab(shadow, x, y, w, .625, .036, 2.914)
        for j in range(4):
            slab(glass, x + (j - 1.5) * w / 4, y - .328, w / 4 - .114, .081, .129, 2.782)
        slab(white, x, y - .347, w + .15, 1.4, 2.915, 3.05)


def terrace(site, web, height, courts):
    deck = site.part("天井 · 陶板露台", "deck")
    windows = site.part("天井 · 采光窗", "deepGlass")
    posts = site.part("天井 · 结构柱", "tvSteel")
    silver = site.part("天井 · 栏杆", "bridgeSteel")
    stone = site.part("天井 · 女儿墙", "tvWhite")
    for path, base in zip(courts, [8.94, 7.55, 6.31, .139]):
        deck.prism(path, base - .12, base)
        levels = height(path)
        guard, coping = [], []
        for i, point in enumerate(path):
            f = Front(path[i-1], point)
            p, q = levels[i-1], levels[i]
            windows.solid([f.point(0, base), f.point(f.width, base),
                           f.point(f.width, q - .17), f.point(0, p - .17)], [(0, 1, 2, 3)])
            if not web:
                n = ceil(f.width / 1.24)
                for k in range(n):
                    high = p + (q - p) * k / n - .267
                    f.box(posts, f.width * k / n, (base + high) / 2, .069, .099, high-base, .038)
                # A continuous parapet follows the court on both sides of
                # the steel post line. Use the same section at each joint.
                tangent = Front(path[i-1], path[(i+1) % len(path)])
                x, y = point
                coping.append([(x + tangent.s * d, y - tangent.c * d, q + dz) for d, dz in
                               ((.057, -.338), (-.119, -.338), (-.119, .338), (.057, .338))])
                guard.append((*point, q + .146))
            else:
                stone.solid([f.point(0, p - .613, .057), f.point(f.width, q - .613, .057),
                             f.point(f.width, q + .613, .057), f.point(0, p + .613, .057)], [(0, 1, 2, 3)])
        if not web:
            loft(stone, coping + coping[:1], cap=False)
            rails(silver, guard + guard[:1], height=1.153, pitch=1.35, width=.058, levels=(.5, .97))
    if not web:
        for x, y, z0, z1 in ((-45, -4, 8.94, 11.51), (35.6, 26.4, 7.55, 9.94)):
            for i in range(24):
                a, b = tau * i / 24, tau * (i+1) / 24
                steel = lambda v, z: (x + 1.37 * cos(v), y + 1.37 * sin(v), z)
                silver.beam(steel(a, z0), steel(a, z1), .065)
                for z in (z0+.15, z1):
                    silver.beam(steel(a, z), steel(b, z), .069)


def plaza(site, web):
    lawn = site.part("西广场 · 草坪", "pineNeedles")
    stone = site.part("西广场 · 馆名石", "paleGranite")
    iron = site.part("西广场 · 金属馆名", "ink")
    lawn.prism([(-80.8, -62.2), (-55.5, -62.2), (-49.3, -46.4), (-80.8, -46.4)], .032, .151)
    slab(stone, -64.79, -46.4, 31.62, .348, .028, .828)
    ridge = curve([(-4.47, .427), (-2.844, .725), (-.491, .638),
                   (1.254, .762), (3.109, .752), (4.47, .397)], 3 if web else 8, closed=False)
    wave = [(-4.47, .072), (4.47, .072), *reversed(ridge)]
    _section(stone, -66.911, -58.286, 0, wave, -.59, .59)
    # The Chinese characters stand flat on the crest. The Latin name
    # projects from the vertical face of the stone, below the first five.
    for text, x, pitch in (("武汉美术馆", -67.017, .551), ("琴台馆", -64.462, .631)):
        raised_inscription(iron, text[::-1], 0, 0, 0, pitch, .00046, .133, face_only=web, center_x=x)
    if web:
        # The map uses just the faces, draped over the rolling stone.
        offsets, heights = zip(*ridge)
        iron.vertices = [(x, -58.276+z, np.interp(x+66.911, offsets, heights)+.006)
                         for x, _, z in iron.vertices]
    else:
        iron.vertices = [(x, -58.276+z, .721-y+.083*z) for x, y, z in iron.vertices]
        for x in (-65.51, -64.778, -64.147):
            slab(iron, x, -58.276, .018, .52, .598, .852)
        lettering(iron, "W U H A N   A R T   M U S E U M   Q I N T A I", -68.19, -58.865, .567, 5.42, .18, .254)


def support(part, point):
    x, y, z = point
    part.solid([(x-.067, y, z), (x+.067, y, z), (x+.067, y, z+1.1), (x-.067, y, z+1.1)],
               [(0, 1, 2, 3)])


def rail_segment(rail, a, b):
    # The inside edge of a tight turn has several samples per post.
    gap = hypot(b[0] - a[0], b[1] - a[1])
    n = ceil(gap / 1.26) if gap >= .15 else 0
    for k in range(n):
        x, y, z = (u + (v-u) * k/n for u, v in zip(a, b))
        slab(rail, x, y, .053, .053, z, z + 1.153)
    for v in (.27, .776, 1.14):
        rail.beam((*a[:2], a[2]+v), (*b[:2], b[2]+v), .043)


def walks(site, web, height):
    board = site.part("山道 · 银灰栈桥", "granite")
    rail = site.part("山道 · 不锈钢扶手", "tvSteel")
    side = site.part("山道 · 侧梁", "bridgeSteel")
    ring = [(-4, -36.7), (-17, -30.1), (-38, -23.7), (-54, -18.8), (-61, -10),
            (-61, 6), (-54, 22), (-42, 28), (-30, 35), (-21, 43), (-12, 46),
            (-3, 41), (2, 33), (7, 22), (14, 15), (19, 3), (28, -4),
            (33.7, -10), (33.7, -19), (27, -24), (17, -29.54), (8, -35)]
    north = [(-80.8, -5.8), (-77.6, -14.9), (-72.3, -19), (-68.6, -11.8),
             (-66.7, -3), (-64, -.84), (-61, -1.7)]
    # Round the eastern hairpin wide enough for the inner handrail to clear
    # the next post even at the denser sampling of the detailed walkway.
    lake = [(19, 3), (16, 13), (14, 26), (21, 40), (35, 42), (47, 36), (54, 27),
            (57, 17), (56, 9), (53, 3), (57, -8), (61.44, -12), (64, -6),
            (69, 21), (74, 24), (78, 12), (81, 3)]
    south = [(56, 9), (51, -3), (54, -22), (60, -30), (53, -36), (45, -47),
             (46, -54), (57, -51), (64, -51), (67, -56), (65, -64)]
    for index, (nodes, width) in enumerate(((ring, 2.47), (north, 1.94), (lake, 1.86),
                                           (south, 1.79), ([(-4, -49), (-4, -36.7)], 5.31))):
        path = curve(nodes, 5 if web else 12, closed=index == 0)
        axes = []
        for i, p in enumerate(path):
            a = path[i-1] if not index or i > 0 else p
            b = path[(i+1) % len(path)] if not index or i < len(path) - 1 else p
            angle = atan2(b[1] - a[1], b[0] - a[0])
            axes.append((sin(angle) * width / 2, -cos(angle) * width / 2))
        left, right = np.array(path) - axes, np.array(path) + axes
        z = np.maximum(height(left), height(right)) + (.42 if web else .237)
        n = len(path)
        if index in (2, 3):
            z[-1] = .149
        if index == 0:
            rim = np.column_stack((path, z))
        else:
            end = 0 if index in (2, 3) else -1
            dx, dy = (np.array(path) - path[end]).T
            heights = bank if index == 3 else rim
            offset = np.linalg.norm(heights[:, :2] - path[end], axis=1)
            z += np.maximum(0, 1 - np.hypot(dx, dy) / 6) * (heights[offset.argmin(), 2] + .023 - z[end])
        if index == 2:
            bank = np.column_stack((path, z))
        for i in range(int(index > 0), n):
            a, b, c, d = ((*p[j], z[j]) for p, j in ((left, i-1), (right, i-1), (right, i), (left, i)))
            board.solid([a, b, c, d], [(0, 1, 2, 3)])
            for p, q in ((b, c), (d, a)):
                side.solid([(*p[:2], p[2]-.612), (*q[:2], q[2]-.612), q, p], [(0, 1, 2, 3)])
            if not web:
                rail.beam((*left[i], z[i]-.079), (*right[i], z[i]-.079), .121)
                slab(side, *path[i], .237, .236, z[i]-.841, z[i]-.042)
            for p, q in ((a, d), (b, c)):
                if index == 0 and any(hypot(q[0]-x, q[1]-y) < w for x, y, w in
                                      [(-61, -1.7, 3.56), (19, 3, 3.69), (-4, -36.7, 4.68)]):
                    continue
                if web:
                    rail.solid([(*p[:2], p[2]+.98), (*q[:2], q[2]+.98),
                                (*q[:2], q[2]+1.13), (*p[:2], p[2]+1.13)], [(0, 1, 2, 3)])
                    support(rail, p)
                else:
                    rail_segment(rail, p, q)


def approaches(site, web):
    # A grass saddle carries the north boardwalk down to park level.
    meadow = site.part("北园 · 草坡", "pineNeedles")
    count = 9 if web else 22

    def strip(j):
        t = j / count
        y = -5.8 + 18.6 * (2*t - 1)
        return [(-81.04 - k/count*10, y, .102 + 4.22 * sin(t * tau/2)**2 * (1 - (k/count)**2))
                for k in range(count+1)]

    for i in range(count):
        left, right = strip(i), strip(i+1)
        for a, b, c, d in zip(left, right, right[1:], left[1:]):
            meadow.solid([a, b, c, d], [(0, 1, 2, 3)])
    ramp = site.part("西广场 · 折返坡道", "tvWhite")
    metal = site.part("西广场 · 细柱与栏杆", "tvSteel")
    line = [(3.4, -48.68, .145), (-14.1, -46.18, 1.976), (-15.5, -45.69, 2.094),
            (-16.12, -44.18, 2.196), (-15.82, -42.69, 2.341), (-14.56, -41.92, 2.536),
            (7.26, -44.16, 4.271)]
    for i, (p, q) in enumerate(zip(line, line[1:])):
        if i:
            ramp.cylinder(*p[:2], p[2]-.263, p[2], 1.027, 10)
            if i in (1, 4):
                metal.cylinder(*p[:2], .066, p[2], .116, 10)
        ramp.beam(p, q, 2.071, .268)
        if not web:
            f = Front(p[:2], q[:2])
            for offset in (-.979, .979):
                rail_segment(metal, f.point(0, p[2], offset), f.point(f.width, q[2], offset))
    for x in (-73.7, -53.8):
        metal.cylinder(x, -45.46, .029, 8.869, .227, 12)


def build(web=False):
    site = Assembly("武汉美术馆琴台馆")
    terrain("月湖 · 广场", [(-81.69, -62.68), (-55.4, -62.68), (-40, -56.8),
                        (-11, -58.2), (17, -60.8), *EDGE[7:], (-81.62, 13.46),
                        (-91.11, 12.82), (-91.11, -24.43), (-81.69, -24.61)])
    height = surface()
    courts = [curve(nodes, 3 if web else 13) for nodes in COURTS]
    roof(site, web, height, courts)
    galleries(site, web, height)
    terrace(site, web, height, courts)
    walks(site, web, height)
    plaza(site, web)
    approaches(site, web)
    return site.finish()
