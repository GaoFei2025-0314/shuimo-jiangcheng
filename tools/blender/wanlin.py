"""武汉大学万林艺术博物馆 · 落英湖南岸的折板与天台。

Use the Tripo gallery's glass end and west return as registration marks.
The raw solid lost the open roof, narrowed the cantilever and picked up
the tree at the south end. Recover the arrises from the two aerials,
the street views and the relative plan of the roof seating (OSM 1488871589).
Match the university's 78 m length and 28 m height, taking the latter from
the lower approach. Terrace heights and the cut of the soffits are estimates.
"""

from math import ceil, floor

from mathutils import Vector

from courtyard import repeat
from gardens import Assembly
from industrial import lettering
from mesh import Part, placement
from tower import raised_inscription, upright


REFERENCE = (84.12, -90, (5.844, 3.06, 3.92))
DIRECTION = (0.925, -1, 0.45)
SUN = (-0.461, 0.923, -0.99)
BACKDROP = (0.462, 0.492, 0.478, 1)
EXPOSURE = -0.278
DETAILS = (
    ("cantilever", "凌空展厅 · 落英湖方向", (6.02, -23.39, 12.622), (0.495, -1, 0.041), 41.34),
    ("monogram", "折铝板与馆徽", (13.25, -19.819, 17.495), (1, -0.343, 0.112), 17.18),
    ("deck", "屋顶露台 · 两段木阶", (0, -2.676, 20.575), (0.359, 1, 0.655), 49.056),
)

GRADE = 3.92
LOWER = 15.215
MID = 16.701
UPPER = 17.609
Z = Vector((0, 0, 1))

# -Y is north, +X west. A..H run clockwise from the west jamb of the
# north window. a..h follow the lower cut. W and w clip the service entry.
EDGES = {
    "A": (13.97, -29.85, 17.62), "B": (0.15, -39., 17.62),
    "C": (-20.24, 5.89, 16.2), "D": (-18.48, 25.52, 24.08),
    "E": (-6.7, 39., 23.05), "F": (21.507, 30.42, 10.9),
    "G": (20.74, 17.11, 10.74), "H": (15.873, 9., 15.955),
    "a": (12.326123, -27.1, 7.983), "b": (-2.488917, -36.9088, 7.983),
    "c": (-13.269603, -16.019267, 0), "d": (-16.614, 16.019829, 5.27),
    "e": (0.23, 25.755312, 0), "f": (19.42, 24.506, 0),
    "g": (18.739463, 12.28533, 0), "h": (12.436, 1., 0),
    "W": (-5.73, 29.06835, 5.27), "w": (-17.537199, 4.454717, 0),
}
WALLS = ("ABba", "BCcb", "Cwc", "CDdw", "DEWd", "EFfeW", "FGgf", "GHhg", "HAah", "abch", "dWew", "cwefgh")

RIM = {
    "A0": (10.408, -29.347, 17.572), "B0": (.352, -35.98, 17.572),
    "A1": (7.793, -22.188, 17.555), "B1": (-3.216, -28.274, 17.555),
    "A2": (7.046, -19.531, 16.664), "B2": (-4.668, -25.212, 16.664),
    "A3": (4.579, -12.224, 16.652), "B3": (-12.157, -8.035, 16.652),
    "A4": (5.73, -6.89, 15.196), "B4": (-11.79, -2.64, 17.734),
    "A5": (13.35, 6.29, 15.196), "B5": (-10.72, 16.67, 19.934),
    "A6": (1.98, 3.09, 15.196), "B6": (3.05, 31.59, 17.852),
    "A7": (-2.3, 12.81, 15.196), "A8": (6.27, 28.79, 15.196),
}
ROOF = (
    ("A", "B", "A0 B0", 1),
    ("B", "C", "B0 B1 B2 B3 B4", 2),
    ("C", "D", "B4 B5", 1),
    ("D", "E", "B5 B6", 1),
    ("E", "F", "B6 A8", 0),
    ("F", "G", "A8 A7 A6", 1),
    ("G", "H", "A6 A5", 0),
    ("H", "A", "A5 A4 A3 A2 A1 A0", 2),
)


def placed(xyz):
    return Vector(xyz) + GRADE * Z


def joints(part, ring, axis, spacing, width):
    """Run fine panel joints only between the actual edges of a facet."""
    lo = floor(min(p[axis] for p in ring) / spacing)
    hi = ceil(max(p[axis] for p in ring) / spacing)
    for i in range(lo, hi):
        cuts = []
        x = (i + .31) * spacing
        for a, b in zip(ring, ring[1:] + ring[:1]):
            if (a[axis] <= x) != (b[axis] <= x):
                cuts.append(a.lerp(b, (x - a[axis]) / (b[axis] - a[axis])))
        cuts.sort(key=lambda p: p[1 - axis])
        for p, q in zip(cuts[::2], cuts[1::2]):
            if (p - q).length > .062:
                inset = .006 * (q - p).normalized()
                part.beam(p + inset, q - inset, width)


def case(site, web):
    # A continuous folded shell. The wood and glass sit in this actual
    # recess, leaving the long diagonal roof ridge intact at the south end.
    points = {key: placed(p) for key, p in {**EDGES, **RIM}.items()}
    walk = [f"B{i}" for i in range(7)] + [f"A{i}" for i in reversed(range(9))]
    faces = [list(k) for k in WALLS]
    for start, end, strip, pivot in ROOF:
        rim = strip.split()
        faces.append([start, rim[pivot], end])
        for i, (left, right) in enumerate(zip(rim, rim[1:])):
            faces.append([start if i < pivot else end, left, right])
    if not web:
        metal = site.part("屋面 · 板缝", "granite")
        for face in faces[len(WALLS):]:
            panel = [points[key] for key in face]
            joints(metal, panel, 0, 1.642, .013)
            joints(metal, panel, 1, 1.032, .015)
    for key, next_key in zip(walk, walk[1:] + walk[:1]):
        points["_" + key] = placed((*RIM[key][:2], 14.75))
        faces.append([key, "_" + key, "_" + next_key, next_key])
    faces.append(["_" + key for key in reversed(walk)])
    index = {key: i for i, key in enumerate(points)}
    site.part("八面切割 · 折板屋面", "tvWhite").solid(
        points.values(), [tuple(index[k] for k in face) for face in faces])
    return points


def extrusion(part, points, axis, back, face):
    count = len(points)
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    for i in range(count):
        j = (i + 1) % count
        faces.append((i, j, j + count, i + count))
    part.solid([p + axis * h for h in (back, face) for p in points], faces)


def crop(polygon, axis, bound, keep):
    """Clip a rhomboid panel course at a fold, avoiding slivers on the mitres."""
    out = []
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        first, second = (a[axis] - bound) * keep, (b[axis] - bound) * keep
        if first >= 0:
            out.append(a)
        if (first < 0 < second) or (second < 0 < first):
            out.append(a.lerp(b, first / (first - second)))
    return out


def cladding(site, web, pts):
    plates = [site.part("锤纹铝板 · 西北立面", mat) for mat in ("tvWhite", "paleGranite", "enamelWhite")]
    for facet in WALLS[1:-1]:
        ring = [pts[k] for k in facet]
        origin = ring[0]
        normal = (ring[1] - origin).cross(ring[2] - origin).normalized()
        underside = facet in ("abch", "dWew")
        if underside:
            skin = site.part("悬挑底板", "granite")
        else:
            skin = site.part("立面 · 阴缝", "granite")
        extrusion(skin, ring, normal, -.014, .018)
        if web:
            if not underside:
                extrusion(plates[0], ring, normal, .008, .044)
            continue
        across = ((ring[1] - origin).normalized() if underside else Z.cross(normal).normalized())
        up = normal.cross(across)
        skew = .0 if underside else .526
        coords = []
        for v in ring:
            y = (v - origin).dot(up)
            coords.append(Vector(((v - origin).dot(across) - y * skew, y)))
        height = .895
        pitch = .977
        low, high = min(q.y for q in coords), max(q.y for q in coords)
        for j in range(floor(low / height), ceil(high / height)):
            row = crop(crop(coords, 1, j * height + .008, 1), 1, (j + 1) * height - .008, -1)
            if len(row) < 3:
                continue
            for i in range(floor(min(q.x for q in row) / pitch), ceil(max(q.x for q in row) / pitch)):
                panel = crop(crop(row, 0, i * pitch + .006, 1), 0, (i + 1) * pitch - .006, -1)
                if len(panel) < 3:
                    continue
                panel = [a for a, b in zip(panel, panel[1:] + panel[:1]) if (b - a).length > .002]
                if len(panel) < 3 or abs(sum(a.cross(b) for a, b in zip(panel, panel[1:] + panel[:1]))) < .002:
                    continue
                cut = [origin + across * (q.x + q.y * skew) + up * q.y for q in panel]
                mix = (i * i * 39 + j * 67 + 9 * i * j + i * 7) % 43
                if underside:
                    sheet = site.part("悬挑底板 · 铝板", "paleGranite" if mix > 1 else "stone")
                else:
                    sheet = plates[1 if mix == 0 else 2 if mix >= 38 else 0]
                extrusion(sheet, cut, normal, .012, .047 + (mix % 5) * .0014)


def signature(site, web, pts):
    a = pts["A"]
    normal = (pts["a"] - a).cross(pts["H"] - a).normalized()
    across = Z.cross(normal).normalized()
    up = normal.cross(across)
    origin = a + across * 8.763 - up * 2.497
    monogram = Part("折线馆徽", "shadow")
    outline = [(-2.5, .808), (-1.7, .808), (-1.26, -.04), (-.82, .808), (-.02, .808),
               (.42, -.04), (.86, .808), (1.66, .808)]
    upright(monogram, 0, outline + [(-x, -z) for x, z in outline], -.192, -.022)
    names = [(monogram, "折线馆徽")]
    if not web:
        letters = Part("中英文馆名", "shadow")
        lettering(letters, "Wanlin Art Museum", 0, -.1, -1.625, 7.392, .605, .147)
        raised_inscription(letters, "万林艺术博物馆"[::-1], 0, -.095, -2.448, .804, .00056, .082)
        names.append((letters, "中英文馆名"))
    for unit, name in names:
        points = [origin + x * across - y * normal + z * up for x, y, z in unit.vertices]
        site.part("馆名 · " + name, "qcScreen").solid(points, unit.faces)


def glazing(site, corners, bays, web, *, band=.5, door=False):
    """Corners start at the top left and run anticlockwise in elevation."""
    left, foot, base, right = corners
    normal = (foot - left).cross(right - left).normalized()
    frame = site.part("竖梃 · 银框", "tvWhite")
    ink = site.part("门窗 · 深框", "tvScreen")

    def point(u, v):
        return foot.lerp(base, u).lerp(left.lerp(right, u), v)

    def pane(part, u0, u1, v0, v1, h):
        ring = [point(u0, v0), point(u1, v0), point(u1, v1), point(u0, v1)]
        extrusion(part, ring, normal, -.017, h)

    pane(ink, 0, 1, 0, 1, .079)
    glass = site.part("幕墙 · 湖色", "steel")
    bottom = site.part("幕墙 · 反光", "tvGlass")
    pane(bottom, .005, .995, .008, band, .102)
    pane(glass, .005, .995, band + .004, .992, .102)
    for i in range(bays + 1):
        u = i / bays
        w = .058 if i in (0, bays) else .023
        frame.beam(point(u, 0) + normal * .102, point(u, 1) + normal * .102, w * 2)
    for v in (0, band, 1):
        frame.beam(point(0, v) + normal * .103, point(1, v) + normal * .103, .061, .064)
    if not door:
        return
    # The entrance is in front of the raking glass rather than on a plinth.
    pane(ink, .286, .714, -.001, .694, .257)
    for u in (.287, .3935, .5, .6065, .713):
        frame.beam(point(u, 0) + normal * .249, point(u, .697) + normal * .249, .083)
    frame.beam(point(.278, .697) + normal * .245, point(.722, .697) + normal * .245, .123)
    if not web:
        for u in (.391, .482, .518, .609):
            frame.beam(point(u, .181) + normal * .264, point(u, .43) + normal * .264, .042)


def crystal(site, web, pts):
    # Silver reveal around the two-storey north window, sixteen lights.
    corners = [pts[k] for k in "BbaA"]
    middle = sum(corners, Vector()) / 4
    reveal = [p.lerp(middle, .117 if i in (1, 2) else .096) for i, p in enumerate(corners)]
    glazing(site, reveal, 16, web)
    # Intersect the canted vestibule with the actual underside. Continue the
    # two glass flanks until the gallery reaches the pavement.
    def entrance(label, apex, crown, face, count):
        apex = placed(apex)
        m, n, p = (pts[k] for k in face)
        axis = (n - m).cross(p - m)
        high = []
        for xy in crown:
            at = placed((*xy, 0))
            high.append(at + Z * (.119 + axis.dot(m - at) / axis.z))
        low = [apex.lerp(q, (GRADE - .062 - apex.z) / (q.z - apex.z)) for q in high]
        body = site.part(label, "deepGlass")
        body.solid(low + high, [(3, 2, 1, 0), (4, 5, 6, 7)] +
                   [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)])
        for i in (0, 1, 3):
            j = (i + 1) % 4
            glazing(site, (high[i], low[i], low[j], high[j]),
                    count if i == 0 else 9, web, band=.703, door=i == 0)

    entrance("湖侧门厅", (.622, -16.167, -14.997),
             [(-4.493, -24.37), (5.957, -17.557), (7.96, -2.488), (-10.81, -14.904)], "abh", 14)
    entrance("珞珈山路 · 工作入口", (-6.341, 17.102, -13.791),
             [(-4.97, 25.57), (-12.32, 16.89), (-11.45, 12.03), (-2.69, 22.55)], "dWe", 10)


def accents(site, pts, web):
    # The slim service opening belongs in the inclined wall, just above
    # its meeting with the paving, not directly in the end of the glass box.
    a = pts["e"].lerp(pts["f"], .18)
    across = (pts["e"] - pts["f"]).normalized()
    normal = (pts["F"] - pts["E"]).cross(pts["f"] - pts["E"]).normalized()
    up = normal.cross(across)
    door = site.part("后勤门 · 凹槽", "qcSlate")
    frame = site.part("后勤门 · 门套", "deck")
    ring = [a + x * across + h * up for x, h in ((-.61, .04), (.61, .04), (.61, 2.63), (-.61, 2.63))]
    extrusion(door, ring, normal, -.021, .069)
    for i in range(3):
        frame.beam(ring[i] + .058 * normal, ring[i + 1] + .058 * normal, .082)

    # Recessed bank of small metal lockers beside the public entrance.
    end = site.part("门厅 · 寄存格", "bridgeSteel")
    trim = site.part("门厅 · 金属格栅", "tvWhite")
    end.box((5.588, -14.93, GRADE + .963), (.983, 3.34, 1.934), -.153)
    if not web:
        center = Vector((6.068, -15.004, GRADE))
        side = Vector((.1524, .98832, 0))
        for j in range(9):
            edge = center + (j - 4) * .406 * side
            trim.beam(edge, edge + 1.937 * Z, .049)
        for j in range(6):
            edge = center + (.03 + j * .374) * Z
            trim.beam(edge - 1.64 * side, edge + 1.64 * side, .053)


def planters(site):
    planter = site.part("露台 · 花箱", "brownAshlar")
    foliage = site.part("露台 · 花木", "pineNeedles")
    shade = site.part("露台 · 收伞", "glaze")
    post = site.part("露台 · 伞架", "bridgeSteel")
    base = LOWER + GRADE
    for x, y in ((-8.554, -.408), (3.973, -5.946), (-4.85, -3.657)):
        planter.box((x, y, base + .261), (1.97, .529, .556), -.227)
        for i in range(-3, 4):
            foliage.lathe([(.106, .483), (.307, .69), (.153, .917 + .056 * (i % 3))],
                          (x + .246 * i, y - .056 * i, base), 7)
    for x, y in ((-6.641, -.237), (-.632, 23.052)):
        post.cylinder(x, y, base - .019, base + 2.663, .043, 9)
        post.cylinder(x, y, base - .013, base + .067, .345, 12)
        shade.lathe([(.188, .623), (.333, .736), (.134, 1.54), (.253, 1.94),
                     (.187, 2.437), (.044, 2.608)], (x, y, base), 10)


def cafe_tables(web):
    unit = Assembly("露台咖啡座")
    top = unit.part("圆桌", "weatheredAshlar")
    metal = unit.part("支脚", "shadow")
    top.cylinder(0, 0, .719, .792, .49, 8 if web else 20)
    metal.cylinder(0, 0, -.034, .73, .077, 6 if web else 12)
    if not web:
        top.cylinder(0, 0, -.017, .036, .32, 16)
    for x in (-.777, .777):
        top.box((x, 0, .468), (.461, .436, .064))
        top.box((x * 1.258, 0, .644), (.047, .431, .497))
        if web:
            metal.box((x, 0, .217), (.135, .16, .459))
        else:
            for i in (-.171, .171):
                for j in (-.189, .189):
                    metal.beam((x + i * 1.17, j, -.018), (x + i, j, .456), .046)
    repeat(unit, [placement((x, y, GRADE + LOWER), psi) for x, y, psi in
                  ((-7.66, 1.26, 1.42), (-7.39, 5.61, 1.58), (-7.21, 13.36, 1.461),
                   (-5.815, 17.84, .87), (-1.16, 21.28, .94), (3.967, 1.658, -.327))])


def roof_deck(site, web, pts):
    wood = site.part("露台 · 木地板", "weatheredAshlar")
    nosing = site.part("露台 · 木阶防滑条", "bronze")
    coping = site.part("露台 · 收边", "bridgeSteel")
    screen = site.part("露台 · 玻璃栏板", "steel")

    def at(k, h):
        return placed((*RIM[k][:2], h))

    def pave(keys, h):
        wood.prism([RIM[k][:2] for k in keys.split()], GRADE + 14.689, GRADE + h)
        if not web:
            boards = site.part("露台 · 木地板拼缝", "qcScreen")
            joints(boards, [at(k, h) for k in keys.split()], 0, .238, .009)

    pave("A0 B0 B1 A1", UPPER)
    pave("A2 B2 B3 A3", MID)
    pave("A4 B4 B5 B6 A8 A7 A6 A5", LOWER)
    for j, count, z0, z1 in ((1, 6, UPPER, MID), (3, 10, MID, LOWER)):
        def line(t):
            return [at(key + str(j), z0).lerp(at(key + str(j + 1), z1), t) for key in ("A", "B")]
        for n in range(count):
            a, b = line(n / count)
            c, d = line((n + 1) / count)
            wood.prism([v.xy for v in (a, b, d, c)], GRADE + 14.651 + .006 * n, a.z - .006)
            nosing.beam((c.x, c.y, a.z), (d.x, d.y, a.z), .083, .046)
    for i, bays in ((4, 14), (5, 15)):
        a, b = "B" + str(i), "B" + str(i + 1)
        glazing(site, (pts[a] - .26 * Z, at(a, LOWER), at(b, LOWER), pts[b] - .26 * Z),
                bays, web, band=.725)
    rim = "B3 B2 B1 B0 A0 A1 A2 A3 A4 A5 A6 A7 A8".split()
    for i, j in zip(rim, rim[1:]):
        a, b = pts[i], pts[j]
        n = ceil((b - a).length / 1.664)
        coping.beam(a + 1.124 * Z, b + 1.124 * Z, .067)
        screen.beam(a + .094 * Z, b + .094 * Z, .069, .118)
        if not web:
            for h in (.425, .811):
                screen.beam(a + h * Z, b + h * Z, .035)
        for k in range(n + 1):
            if k == n and j != rim[-1]:
                continue
            p = a.lerp(b, k / n)
            coping.beam(p - .162 * Z, p + 1.13 * Z, .052)
    cafe_tables(web)
    if web:
        return
    planters(site)
    slots = site.part("天窗 · 百叶", "tvSteel")
    for a, b, c, u, v in (("G", "A7", "A6", .56, .09), ("C", "B5", "D", .36, .19),
                           ("C", "B5", "D", .32, .423)):
        corner, x, y = pts[a], pts[b], pts[c]
        along = (x - y).normalized()
        normal = (x - corner).cross(y - corner).normalized()
        across = normal.cross(along)
        center = corner.lerp(x, u) + v * (y - corner)
        for j in range(-4, 5):
            m = center + .197 * j * across
            slots.beam(m - 1.731 * along, m + 1.731 * along, .124, .071)


def forecourt(site, web):
    # Two banks of broad steps meet on the diagonal path to the lake.
    plaza = [(-27.18, 7.045), (-1.989, -44.82), (21.72, -31.82),
             (29.29, -14.59), (33.51, 33.52), (-9.776, 43.145), (-25.738, 29.34)]
    bottom = [(-27.85, 6.88), (-2.31, -44.965), (3.722, -56.413), (30.03, -41.884),
              (41.168, -19.236), (32.41, -14.691), (35.698, 33.875),
              (-9.854, 43.857), (-26.055, 29.707)]
    base = Part("万林艺术博物馆 / 落英湖 · 地台", "granite")
    base.prism(bottom, -6, .044)
    base.finish()["terrain_skirt"] = True
    stone = site.part("湖侧广场 · 石阶", "paleGranite")
    court = site.part("湖侧广场 · 石铺", "granite")
    court.prism(plaza, .013, GRADE - .136)
    stone.prism(plaza, GRADE - .144, GRADE)
    a, b, c = (Vector(p) for p in plaza[1:4])
    axes = (Vector((5.754, -10.43)), Vector((7.774, -9.849)), Vector((10.926, -4.382)))
    strip = site.part("湖侧广场 · 嵌条", "wtStone")
    profile = [(1., .024)]
    for i in range(24):
        t = (24 - i + (2 if i < 12 else 0)) / 26
        z = .044 + (GRADE - .044) * (i + 1) / 24
        if i:
            profile.append((t, profile[-1][1]))
        profile.append((t, z - .004))
        if not web:
            edges = [p + d * t for p, d in zip((a, b, c), axes)]
            for left, right in zip(edges, edges[1:]):
                strip.beam((*left, z - .035), (*right, z - .035), .021, .047)
    profile.extend([(0., GRADE - .004), (0., .024)])
    n = len(profile)
    walls = []
    flight = [(*(p + d * t), h) for p, d in zip((a, b, c), axes) for t, h in profile]
    # Triangulate the two stair cheeks explicitly. All risers and treads
    # see the point just inside the bottom corner of their profile.
    for start, p, d in ((0, a, axes[0]), (2 * n, c, axes[2])):
        hub = len(flight)
        flight.append((*(p + .018 * d), .106))
        for i in range(n):
            sector = (hub, start + i, start + (i + 1) % n)
            walls.append(sector if start == 0 else sector[::-1])
    for track in (0, n):
        for i in range(n):
            j = (i + 1) % n
            walls.append((track + i, track + i + n, track + j + n, track + j))
    stone.solid(flight, walls)
    if not web:
        grout = site.part("铺地 · 变形缝", "wtStone")
        tile = [placed((*p, 0)) for p in plaza]
        joints(grout, tile, 0, 1.277, .016)
        joints(grout, tile, 1, .814, .012)
    # A continuous low kerb, with the service court open at the rear.
    kerb = site.part("入口护墙 · 花岗岩", "deck")
    for i, j in ((6, 0), (0, 1), (3, 4)):
        p, q = placed((*plaza[i], .128)), placed((*plaza[j], .128))
        kerb.beam(p, q, .323, .416)
        if web:
            continue
        for h in (.681, 1.09):
            strip.beam(p + h * Z, q + h * Z, .059)
        n = ceil((p - q).length / 2.25)
        for k in range(1 if i == 0 else 0, n + 1):
            start = p.lerp(q, k / n)
            strip.beam(start, start + 1.102 * Z, .067)


def build(web=False):
    site = Assembly("万林艺术博物馆")
    forecourt(site, web)
    points = case(site, web)
    cladding(site, web, points)
    crystal(site, web, points)
    accents(site, points, web)
    signature(site, web, points)
    roof_deck(site, web, points)
    site.finish()
