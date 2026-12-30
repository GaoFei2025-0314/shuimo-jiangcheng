"""汉口江滩 · 武汉防汛纪念碑.

Front is the river face. Register the 2025 head-on elevation on the Tripo
medallion axis, rejecting the stray tower and second medallion from the scan.
Use 37 m overall, including the 4.9 m platform. Dimensions taken from the
image are approximate, especially the rear, railings and depth of the reliefs.
"""
from math import cos, hypot, pi, sin, tau

from civic import _section
from gardens import Assembly, flight, loft, slab
from hankou_facades import Front, Repeat, seams, terrain
from mesh import placement

REFERENCE = (37, 0, (1.953, -2.854, 0))
DIRECTION = (.352, -1, .217)
SUN = (.769, .728, -1)
DETAILS = (
    ("medal", "江面 · 放射状纪念章与石刻", (0, -2.31, 20.394), (.152, -1, .091), 17.68),
    ("star", "碑冠 · 旗帜、葵花与红星", (0, 0, 32.64), (.437, -1, .142), 11.85),
)
LEVEL = 4.9
SIDES = (-1, 1)
CORNERS = ((-1, -1), (1, -1), (1, 1), (-1, 1))


def profile(part, levels):
    """Transition between centred rectangular sections (z, width, depth)."""
    loft(part, [[(i * w / 2, j * d / 2, z) for i, j in CORNERS]
                for z, w, d in levels])


def circle(x, z, r, n):
    return [(x + r * cos(tau * i / n), z + r * sin(tau * i / n)) for i in range(n)]


def stairs(name, width, web):
    step = Repeat(name)
    stones = step.part("石踏步", "paleGranite")
    border = step.part("抱鼓与压顶", "stone")
    trim = step.part("深色束腰", "wtStone")
    # The embankment falls below the upper flight. Prolong the lower end
    # down to the atlas grade so all three stairways meet the ground.
    run = 9.45
    flight(stones, 0, -run, width, run, 0, LEVEL, 27)
    for i in range(27):
        h = LEVEL * (i + 1) / 27
        slab(trim, 0, -run + .35 * i, width, .036, h - .049, h - .002)
    for side in SIDES:
        x = side * (width / 2 + .198)
        _section(border, x, 0, pi / 2,
                 [(-run, .018), (.095, .018), (.095, LEVEL + .39),
                  (-run + 1.126, 1.235), (-run, 1.235)], -.217, .217)
        for dy, dz, w, d in ((1.1, 1.263, .492, .15), (1.1, 1.842, .463, .138)):
            border.beam((x, -run + dy, dz), (x, 0, LEVEL + dz - .929), w, d)
        for i in range(12):
            t = i / 12
            y = (1.1 - run) * (1 - t)
            z = 1.263 + (LEVEL - .929) * t
            slab(border, x, y, .246, .236, z, z + .58)
        for z0, z1, width_ in ((.012, 1.396, .601), (1.396, 1.484, .705),
                               (1.484, 1.854, .592), (1.854, 1.966, .673)):
            slab(border, x, -run + .91, width_, .861, z0, z1)
        if not web:
            slab(trim, x, -run + .91, .697, .889, 1.371, 1.418)
            for i in range(6):
                slab(trim, x + (i - 2.5) * .081, -run + .472, .026, .026, 1.553, 1.79)
    return step


def terrace(web):
    """Approaches and raised walk align to ways 1056629965–66 and 1056629969."""
    site = Assembly("江堤展厅")
    wall = site.part("墙身", "wtStone")
    edge = site.part("石檐", "granite")
    rail = site.part("压顶与栏板", "stone")
    light = site.part("面层", "paleGranite")
    shadow = site.part("分缝", "wtSash")
    stairs_front = stairs("江滩 · 正面阶梯", 10.94, web)
    stairs_front.poses.append(placement((0, -12.214, 0)))
    stairs_front.link()
    stairs_side = stairs("沿江大道 · 两侧阶梯", 5.765, web)
    stairs_side.poses += [placement((i * 12.34, 14.261, 0), i * pi / 2) for i in SIDES]
    stairs_side.link()
    terrain("碑前后平台及阶脚 · 地形衔接",
            [(-12.34, -12.214), (-6, -12.214), (-6, -21.664), (6, -21.664),
             (6, -12.214), (12.34, -12.214), (12.34, 10.99), (21.79, 10.99),
             (21.79, 17.533), (12.34, 17.533), (12.34, 18.228),
             (-12.34, 18.228), (-12.34, 17.533), (-21.79, 17.533),
             (-21.79, 10.99), (-12.34, 10.99)])
    for p, z0, z1, x, y in ((edge, .017, .327, 24.721, 30.487),
                            (wall, .327, 4.587, 24.38, 30.138),
                            (edge, 4.414, 4.588, 24.721, 30.493),
                            (light, 4.588, LEVEL, 24.68, 30.442)):
        slab(p, 0, 3.007, x, y, z0, z1)
    for i in SIDES:
        x = i * 12.19
        seams(shadow, [(x, 3.007 - 15.069 * i, .33), (x, 3.007 + 15.069 * i, .33),
                       (x, 3.007 + 15.069 * i, 4.412), (x, 3.007 - 15.069 * i, 4.412)],
              18, 4, web, width=.038 if web else .021, offset=.008)
    # Model the street-side entrance as glazed openings under a continuous lintel.
    door = site.part("展厅 · 门扇", "deepGlass")
    metal = site.part("展厅 · 门框", "bridgeSteel")
    for i in range(9):
        slab(door, (i - 4) * 1.37, 18.087, 1.326, .097, .322, 3.091)
        slab(metal, (i - 4.5) * 1.37, 18.145, .078, .084, .322, 3.091)
    slab(metal, 6.165, 18.145, .078, .084, .322, 3.091)
    slab(metal, 0, 18.145, 12.413, .104, 2.47, 2.557)
    slab(edge, 0, 18.495, 13.617, 1.006, 3.051, 3.252)
    walls = [((-12.118, 18.006), (12.118, 18.006))]
    for i in SIDES:
        x = i * 12.118
        walls += [((x, -11.99), (i * 5.627, -11.99)),
                  ((x, -11.99), (x, 11.097)), ((x, 17.343), (x, 18.006))]
    for a, b in walls:
        f = Front(a, b)
        for z0, z1, d in ((0, .417, .376), (.412, .483, .429), (.915, 1.04, .425)):
            f.box(rail, f.width / 2, LEVEL + (z0 + z1) / 2,
                  f.width + .143, d, z1 - z0)
        n = max(1, round(f.width / .81))
        for j in range(n + 1):
            f.box(rail, f.width * j / n, LEVEL + .699, .257, .313, .44)
    lamps = Repeat("四隅 · 庭灯")
    plinth = lamps.part("立柱与方墩", "stone")
    poles = lamps.part("灯臂", "bridgeSteel")
    bulbs = lamps.part("乳白色灯罩", "tvWhite")
    for z, top, w in ((0, 1.181, .683), (1.181, 1.292, .825), (1.292, 1.614, .709),
                      (1.614, 1.741, .78)):
        slab(plinth, 0, 0, w, w, z, top)
    poles.lathe([(.149, 1.741), (.149, 1.934), (.068, 2.055), (.066, 3.922),
                 (.101, 3.922), (.1, 4.263)], sides=8)
    for x, y in [(0, 0)] + [(.284 * i, .284 * j) for i, j in CORNERS]:
        z = 3.932 if x else 4.332
        if x:
            poles.beam((0, 0, 3.5), (x, y, z - .128), .049)
        bulbs.lathe([(0, -.183), (.158, -.087), (.183, 0), (.158, .087), (0, .183)],
                    (x, y, z), 6 if web else 12)
    lamps.poses += [placement((i * 12.118, y, LEVEL))
                    for i in SIDES for y in (-11.99, 18.006)]
    lamps.link()
    site.finish()


def relief(unit, side, web):
    """Low reliefs on the flanks. Keep the two compositions distinct."""
    back = unit.part("抗洪群像 · 石壁", "paleGranite")
    pale = unit.part("抗洪群像 · 衣纹、水花", "tvWhite")
    faces = unit.part("抗洪群像 · 轮廓", "enamelWhite")
    f = Front((5.854 * side, 0), (5.854 * side, side))
    f.box(back, 0, 7.283, 6.389, .067, 2.571, .022)
    f.box(back, 0, 5.977, 6.53, .187, .079, .046)
    f.box(back, 0, 8.581, 6.53, .187, .079, .046)

    def cut(part, path, depth):
        if sum(x * v - u * y for (x, y), (u, v) in zip(path, path[1:] + path[:1])) < 0:
            path.reverse()
        if web:
            part.solid([f.point(u, 6.002 + h, depth) for u, h in path],
                       [tuple(range(len(path)))])
        else:
            _section(part, *f.left, f.angle, [(u, 6.002 + h) for u, h in path],
                     -depth, -.033)

    for k in (-1, 1):
        x = k * 1.49 + (.22 if side == 1 else -.11)
        sign = k if side == 1 else 1
        cut(pale, [(x + sign * u, z) for u, z in
                   ((-.21, .6), (.184, 2.427), (1.022, 2.235), (1.25, 1.937),
                    (.89, 1.953), (.606, 1.82), (.131, 1.964), (-.149, .55))], .091)
    for i in range(9):
        x = (i - 4) * .666
        scale = (1, .776, .924, .817, .97)[i % 5]
        d = (1 if i < 4 else -1) if side == 1 else -1
        h = (.348 if side == 1 else .111) + (.26 if i % 2 == 1 else 0)
        depth = .146 if i % 2 else .191

        def figure(part, path, offset=0):
            cut(part, [(x + d * u * scale, h + v * scale) for u, v in path],
                depth + offset)

        figure(faces, [(-.119, .869), (.026, .713), (.294, .633), (.339, .546),
                       (.042, .055), (.222, .024), (.331, .109), (.233, .13),
                       (.537, .528), (.476, .733), (.141, .945)], -.023)
        figure(faces, [(-.173, .813), (-.243, .622), (-.274, .377), (-.542, .076),
                       (-.406, .025), (-.117, .249), (.102, .716)], -.016)
        figure(pale, [(-.302, .782), (.077, .684), (.242, 1.074), (.34, 1.34),
                      (.231, 1.513), (.016, 1.395), (-.093, 1.122)])
        figure(faces, circle(.292, 1.581, .142, 7 if web else 12), .032)
        high = 1.754 if not i % 3 else 1.159
        figure(faces, [(.193, 1.421), (.401, 1.349), (.598, high), (.608, high - .203),
                       (.452, 1.145), (.119, 1.249)], .047)
    if side == 1:
        for i in range(6):
            cut(pale, [(i - 3.122 + x, y) for x, y in
                       ((0, .043), (1.245, .06), (.98, .19), (.846, .483),
                        (.494, .524), (.677, .402), (.637, .283), (.281, .267))],
                .232 + i * .006)
    else:
        for u in (-1.56, .34, 2.17):
            cut(faces, [(u + x, h) for x, h in
                        ((-.402, .393), (-.548, .7), (-.457, .933), (-.159, 1.01),
                         (.405, .774), (.448, .527), (.339, .398))], .253)


def pedestal(web):
    base = Assembly("碑座")
    gray = base.part("勒脚与壁柱", "granite")
    ledge = base.part("叠涩", "paleGranite")
    cut = base.part("凹槽", "wtStone")
    top = base.part("斜坡收口", "tvWhite")
    for p, w, d, z0, z1 in (
        (ledge, 11.89, 8.436, LEVEL, 5.158), (gray, 11.681, 8.295, 5.158, 5.88),
        (ledge, 11.792, 8.431, 5.88, 5.982), (gray, 11.708, 8.341, 5.982, 8.548),
        (cut, 11.728, 8.368, 8.548, 8.64), (ledge, 11.871, 8.601, 8.64, 8.785),
        (gray, 11.46, 8.26, 8.785, 9.207), (ledge, 11.581, 8.451, 9.207, 9.438),
    ):
        slab(p, 0, 0, w, d, z0, z1)
    profile(top, ((9.438, 11.581, 8.451), (9.824, 7.68, 5.817)))
    for x in SIDES:
        for y in SIDES:
            slab(gray, x * 4.889, y * 3.633, .873, 1.317, 5.295, 9.193)
        relief(base, x, web)
    marble = base.part("诗碑 · 镶边", "jhGranite")
    tablet = base.part("诗碑 · 石芯", "enamelWhite")
    for s in SIDES:
        slab(marble, 0, s * 4.211, 8.865, .112, 5.966, 8.55)
        slab(tablet, 0, s * 4.317, 5.487, .148, 6.392, 8.17)
        if not web:
            seams(cut, [(-5.768, 4.149 * s, 5.16), (5.768, 4.149 * s, 5.16),
                        (5.768, 4.149 * s, 5.879), (-5.768, 4.149 * s, 5.879)],
                  11, 2, False, .016, -s * .003)
    # The small side-by-side typeset text and cursive poem are indicated
    # by their baselines and column spacing, with no invented transcription.
    gilt = base.part("诗碑 · 篇章位置", "bronze")
    for i in range(6):
        slab(gilt, -1.694, -4.411, 1.333 - .23 * (i == 5), .042,
             7.524 - .118 * i, 7.559 - .118 * i)
    for k in range(3):
        x0 = -.682 + k * .287
        for j in range(8):
            h = 6.529 + j * .139
            a = x0 + .147 * sin(j * 1.191 + k * 2.881)
            b = x0 + .147 * sin((j + 1) * 1.191 + k * 2.881)
            gilt.beam((a, -4.418, h), (b, -4.418, h + .139), .038)
    for i in range(16):
        x = .267 + .141 * i
        marks = 4 if web else 9
        for k in range(marks):
            z = 6.655 + k * (1.24 / marks)
            if i in (4, 13) and k < marks / 3:
                continue
            t = .046 * sin(i * 2.34 + k * 7.859)
            gilt.beam((x + t, -4.405, z), (x - t, -4.405, z + .983 / marks),
                      .032 if not web else .046)
    base.finish()


def shaft(web):
    unit = Assembly("碑身")
    body = unit.part("黄花岗石 · 收分", "jhGranite")
    edges = unit.part("压顶", "jhTrim")
    wings = unit.part("两侧护壁", "stone")
    trim = unit.part("叠涩", "paleGranite")
    joint = unit.part("石材分缝", "wtStone")
    # Each lateral rib terminates below the portrait while the centre
    # continues to the neck. The front and back inscription stones sit proud.
    for p, w, d, z0, z1 in (
        (body, 7.68, 5.817, 9.824, 10.222), (body, 7.413, 5.628, 10.222, 11.218),
        (trim, 7.542, 5.699, 11.218, 11.343), (edges, 7.738, 5.817, 11.343, 11.652),
        (body, 5.237, 4.145, 28.076, 28.788), (trim, 5.232, 4.147, 28.788, 28.887),
        (edges, 5.112, 4.076, 28.887, 29.016), (body, 4.885, 3.949, 29.016, 29.424),
    ):
        slab(p, 0, 0, w, d, z0, z1)
    profile(body, ((11.652, 5.94, 4.723), (28.076, 5.678, 4.537)))
    profile(wings, ((11.652, 7.213, 3.467), (23.123, 6.991, 3.297)))
    slab(wings, 0, 0, 6.814, 3.174, 23.123, 24.267)
    for k, (w, d, z0, z1, n) in enumerate(((5.238, 4.146, 28.076, 28.792, 25),
                                             (6.814, 3.174, 23.123, 24.262, 31))):
        for a, b in zip(CORNERS, CORNERS[1:] + CORNERS[:1]):
            if k and a[0] != b[0]:
                continue
            r = Front((a[0] * w / 2, a[1] * d / 2), (b[0] * w / 2, b[1] * d / 2))
            count = n if a[1] == b[1] else round(d / .211)
            for j in range(count):
                r.box(unit.part("颈部凹棱", "stone"), (j + .5) * r.width / count,
                      (z0 + z1) / 2, .117, .085, z1 - z0)
    # In the axial view each broad course pairs with a narrower stone strip.
    for i in range(13):
        for dz in ((0,) if web else (0, .334)):
            z = 12.329 + i * 1.211 + dz
            t = (z - 11.652) / (28.076 - 11.652)
            for s in SIDES:
                slab(joint, 0, s * (2.3615 - t * .093), 5.94 - t * .262,
                     .026, z, z + (.036 if web else .016))
                if z < 23.123:
                    q = (z - 11.652) / (23.123 - 11.652)
                    slab(joint, 0, s * (1.7335 - q * .085), 7.213 - .222 * q,
                         .026, z, z + (.036 if web else .016))
                    slab(joint, s * (3.6065 - .111 * q), 0, .026,
                         3.467 - q * .17, z, z + (.036 if web else .016))
                elif z > 24.267:
                    slab(joint, s * (2.97 - .131 * t), 0, .026, 4.723 - .186 * t,
                         z, z + (.036 if web else .016))
    for s in SIDES:
        slab(edges, 0, s * 2.378, 4.89, .188, 14.006, 21.849)
        slab(unit.part("题词石芯", "enamelWhite"), 0, s * 2.466, 4.772, .159,
             14.047, 21.808)
        if not web:
            seams(trim, [(-2.386, s * 2.546, 14.047), (2.386, s * 2.546, 14.047),
                         (2.386, s * 2.546, 21.808), (-2.386, s * 2.546, 21.808)],
                  5, 6, False, .015, -s * .003)
    unit.finish()


def medallion(web):
    unit = Assembly("纪念章")
    ring = unit.part("镶边", "enamelWhite")
    back = unit.part("辐射底纹", "jhRed")
    ray = unit.part("辐射明纹", "lantern")
    relief = unit.part("轮廓", "bronze")
    glint = unit.part("面部与衣领", "plaqueGold")
    shade = unit.part("髻纹", "roofGold")
    count = 36
    z0 = 25.062
    _section(ring, 0, 0, 0, circle(0, z0, 1.868, count * 2), -2.439, -2.275)
    _section(back, 0, 0, 0, circle(0, z0, 1.793, count * 2), -2.471, -2.436)
    for i in range(count):
        t = i * tau / count
        vertices = [(r * cos(t + a), -d, z0 + r * sin(t + a))
                    for a, d in ((0, 2.474), (.45 * tau / count, 2.521),
                                 (.96 * tau / count, 2.474)) for r in (.446, 1.791)]
        ray.solid(vertices, [(0, 1, 3, 2)])
        back.solid(vertices, [(2, 3, 5, 4)])

    def facet(p, outline, depth, base=2.508):
        coords = [((u - 541) * .02331, z0 + (534 - v) * .02331) for u, v in outline]
        if sum(u * z - x * v for (u, v), (x, z) in zip(coords, coords[1:] + coords[:1])) < 0:
            coords.reverse()
        _section(p, 0, 0, 0, coords, -depth, -base)

    # Portrait in low relief. The nose and lower lip project past the chin,
    # and the folded collar breaks the silhouette on the left.
    facet(relief, [(507, 590), (506, 585), (516, 571), (515, 563), (508, 557),
                   (504, 551), (504, 543), (502, 539), (506, 535), (503, 533),
                   (506, 527), (501, 524), (502, 521), (513, 508), (512, 503),
                   (516, 500), (521, 492), (530, 484), (540, 481), (546, 474),
                   (555, 474), (570, 478), (580, 485), (586, 494), (588, 505),
                   (585, 518), (578, 528), (574, 536), (578, 546), (576, 550),
                   (579, 562), (562, 567), (526, 583)], 2.618)
    facet(glint, [(538, 485), (536, 496), (541, 507), (548, 514), (555, 512),
                  (560, 519), (557, 527), (549, 534), (545, 534), (537, 548),
                  (527, 552), (516, 551), (505, 547), (507, 541), (514, 540),
                  (507, 536), (511, 534), (504, 531), (510, 526), (502, 523),
                  (516, 508), (516, 503), (522, 494), (531, 487)], 2.655)
    facet(glint, [(507, 586), (521, 569), (547, 554), (562, 549), (575, 550),
                  (577, 560), (559, 565), (526, 580)], 2.673)
    facet(glint, [(540, 499), (541, 488), (551, 476), (564, 477), (574, 481),
                  (584, 495), (586, 509), (583, 519), (576, 510), (562, 501),
                  (549, 499)], 2.661)
    facet(shade, [(514, 504), (518, 502), (525, 504), (531, 513),
                  (525, 510), (519, 506)], 2.692)
    facet(shade, [(517, 512), (526, 513), (521, 515), (519, 516)], 2.694)
    facet(shade, [(543, 520), (550, 515), (556, 516), (557, 521),
                  (550, 529), (552, 521), (549, 519)], 2.679)
    facet(shade, [(511, 524), (524, 520), (540, 521), (533, 524)], 2.684)
    if not web:
        for i in range(8):
            x = 542 + i * 4.93
            z = 498 + max(0, i - 3) ** 2 * .957
            facet(relief, [(x, z + 4), (x + 2, z - 6), (x + 9, z - 12),
                           (x + 4, z - 5), (x + 1, z + 7)], 2.666 + i * .001, 2.611)
        facet(shade, [(517, 569), (551, 550), (545, 556), (519, 574)], 2.683)
    unit.finish()


# Principal brush directions on the seven columns. Geometry follows the
# photographed spacing and irregular breaks. Fine ink filaments are omitted.
STROKES = (
    ((810, 336), (805, 356), (817, 342)),
    ((778, 397), (819, 367), (801, 405), (751, 504)),
    ((806, 420), (825, 397), (807, 432), (842, 397), (816, 431)),
    ((790, 466), (832, 432), (813, 462), (805, 477), (826, 461)),
    ((795, 516), (811, 492), (843, 478), (824, 518), (814, 521),
     (809, 514), (816, 503), (841, 508), (810, 539)),
    ((776, 623), (806, 553), (798, 577), (817, 555), (811, 583), (805, 602), (798, 602)),
    ((807, 585), (826, 581), (843, 569), (809, 616), (832, 602)),
    ((812, 625), (819, 641), (827, 630), (831, 638)),
    ((795, 677), (810, 677), (811, 665), (820, 700), (837, 741), (850, 701), (845, 682)),
    ((784, 720), (809, 703), (814, 715), (789, 743), (796, 727), (815, 723),
     (784, 771), (786, 857), (795, 807), (844, 771)),
    ((817, 776), (847, 755), (823, 780)),
    ((820, 842), (832, 801), (834, 852), (846, 855), (836, 862), (835, 900),
     (789, 944), (844, 919), (809, 945)),
    ((802, 968), (829, 953), (810, 978), (831, 964), (832, 1001),
     (821, 987), (829, 1026), (852, 1067), (856, 1051), (856, 998)),
    ((813, 976), (801, 1042), (810, 1053), (824, 1032)),
    ((731, 342), (740, 336), (699, 382), (687, 410), (717, 387), (712, 400), (695, 410)),
    ((698, 405), (706, 442), (688, 438), (732, 391), (737, 376), (735, 401),
     (752, 447), (739, 421), (749, 392), (760, 397), (747, 425), (726, 457),
     (677, 516), (679, 534), (691, 554), (696, 590), (681, 589), (700, 546),
     (719, 510), (726, 487), (735, 492), (724, 531)),
    ((697, 553), (732, 511), (748, 510), (731, 539), (712, 548), (717, 586),
     (731, 545), (715, 612), (744, 573), (737, 610), (760, 590), (731, 581)),
    ((709, 664), (731, 647), (732, 696), (722, 705)),
    ((700, 738), (736, 723), (710, 740)),
    ((718, 745), (709, 773), (692, 807), (712, 768), (733, 762), (729, 791), (751, 781)),
    ((721, 818), (742, 814), (708, 870), (741, 844), (711, 851)),
    ((732, 860), (731, 872), (737, 898), (711, 924), (697, 921), (705, 902),
     (743, 881), (761, 884), (761, 914), (747, 936), (716, 959), (725, 1004)),
    ((710, 1000), (740, 991), (718, 1030), (731, 1039), (712, 1080), (736, 1079)),
    ((722, 1047), (730, 1124)),
    ((630, 372), (652, 344), (649, 357)),
    ((616, 390), (618, 425), (637, 388), (654, 377), (659, 384), (655, 417),
     (640, 405), (650, 408)),
    ((586, 460), (595, 482), (591, 530), (610, 497), (659, 457), (653, 440),
     (630, 456), (637, 489), (618, 519), (658, 503), (660, 513), (637, 536),
     (618, 563), (614, 616), (625, 640), (611, 601), (592, 614)),
    ((603, 640), (610, 622), (654, 582), (641, 618), (652, 638)),
    ((593, 764), (587, 798), (619, 761), (647, 739), (651, 744), (632, 768),
     (609, 779), (626, 777), (616, 793), (631, 790), (617, 809), (632, 806),
     (619, 830), (619, 857), (640, 847), (634, 828), (649, 830)),
    ((639, 849), (597, 836), (598, 861), (609, 879), (654, 857)),
    ((620, 894), (638, 890)),
    ((608, 937), (638, 911), (626, 929), (613, 917), (629, 941), (617, 960),
     (605, 986), (659, 945), (643, 967), (622, 974), (617, 960)),
    ((653, 964), (614, 996), (605, 1011), (609, 1052), (624, 1009),
     (643, 996), (638, 1047), (661, 1010)),
    ((665, 995), (654, 1019), (665, 1030), (642, 1061), (608, 1094), (637, 1079),
     (678, 1052), (685, 1033), (672, 1032), (664, 1063), (663, 1137)),
    ((540, 346), (493, 402), (496, 478), (520, 415), (546, 377), (566, 339),
     (558, 359), (543, 384), (537, 367)),
    ((523, 467), (539, 403), (561, 383), (544, 430), (553, 428), (544, 456),
     (561, 451), (567, 401), (566, 471)),
    ((505, 535), (547, 497), (502, 564)),
    ((517, 549), (532, 541), (518, 565), (523, 592), (507, 598), (513, 581),
     (556, 544), (545, 522), (545, 552), (556, 594)),
    ((559, 567), (568, 558), (563, 580), (502, 653), (496, 721),
     (486, 725), (502, 691), (510, 730), (493, 729)),
    ((523, 661), (545, 627), (538, 647), (550, 650), (565, 632), (565, 618),
     (544, 635), (551, 681), (541, 697), (555, 691), (542, 711), (562, 714),
     (558, 736), (545, 718), (585, 713)),
    ((543, 763), (515, 814), (551, 794), (533, 818), (544, 820), (531, 844),
     (552, 841), (532, 875), (521, 886), (509, 1075), (520, 1078),
     (530, 964), (561, 896), (543, 983), (560, 987), (559, 1034),
     (566, 1052), (553, 1078), (536, 1074), (540, 1059), (562, 1061), (582, 1080)),
    ((418, 359), (434, 366), (467, 379)),
    ((415, 417), (443, 390), (444, 403), (416, 416), (436, 397), (460, 389),
     (461, 399), (411, 470), (432, 447), (414, 514), (438, 467)),
    ((438, 493), (467, 438), (473, 454), (443, 491), (453, 482), (456, 497),
     (467, 501), (436, 514), (415, 549), (422, 593), (459, 550), (437, 558),
     (447, 580), (406, 614), (437, 579)),
    ((447, 580), (415, 655), (457, 596), (442, 622), (455, 630), (437, 645),
     (466, 644), (424, 711), (450, 680), (445, 734), (420, 755), (418, 792),
     (443, 770), (438, 790), (453, 764), (467, 763), (469, 797), (457, 784)),
    ((413, 874), (415, 853), (460, 819), (469, 824), (470, 871), (441, 851),
     (449, 876), (409, 933), (430, 915), (424, 930), (406, 990), (418, 982), (423, 1002)),
    ((436, 913), (476, 890), (445, 935), (465, 914), (453, 965), (468, 955), (449, 992)),
    ((437, 998), (454, 990), (441, 1016), (474, 981), (466, 1001), (481, 1006)),
    ((420, 1057), (440, 1038), (450, 1040), (476, 1025), (439, 1075), (460, 1054),
     (431, 1131), (461, 1082), (475, 1071), (452, 1119), (470, 1097), (469, 1125)),
    ((492, 1069), (484, 1098), (500, 1114), (496, 1125), (477, 1127), (476, 1118),
     (486, 1114), (517, 1143)),
    ((366, 324), (301, 390), (309, 397), (369, 353), (352, 351), (325, 405),
     (356, 381), (342, 386), (344, 430), (354, 421), (344, 455), (363, 456)),
    ((322, 486), (308, 553), (332, 521), (340, 533), (329, 550),
     (332, 524), (361, 501), (375, 512), (380, 542), (355, 529), (362, 543), (343, 564)),
    ((305, 593), (299, 672), (322, 639), (376, 590), (351, 618), (372, 568), (369, 587)),
    ((344, 599), (338, 623), (365, 622), (327, 669), (375, 645), (382, 655),
     (336, 707), (325, 777), (336, 801), (374, 752), (350, 812), (376, 834)),
    ((296, 794), (321, 780), (324, 809), (314, 826), (323, 795), (338, 833)),
    ((233, 561), (249, 566), (191, 646), (233, 610), (220, 630), (244, 606),
     (256, 618), (208, 669), (192, 671), (225, 646), (226, 678), (242, 686)),
    ((278, 655), (232, 697), (207, 741), (195, 779), (274, 706), (286, 713),
     (268, 755), (255, 748), (262, 774), (261, 873), (290, 880), (297, 893),
     (217, 1012), (235, 1013), (269, 968)),
    ((240, 795), (269, 804), (261, 873), (273, 966), (256, 978), (231, 1036),
     (260, 1016), (265, 1073), (257, 1086), (220, 1074), (257, 1052),
     (281, 1050), (297, 1066), (286, 1064)),
)


def gilded_script(web):
    unit = Assembly("题词 · 行草疏密")
    brush = unit.part("镀金笔势", "roofGold" if web else "bronze")
    # A tapered ridge catches the sunlight in the closer mesh.
    for k, stroke in enumerate(STROKES):
        trail = [((u - 533) * .005817, 17.928 + (727 - v) * .006013)
                 for u, v in stroke]
        base = 2.566 + k * .00038
        for i, ((x, z), (u, v)) in enumerate(zip(trail, trail[1:])):
            dx, dz = u - x, v - z
            length = hypot(dx, dz)
            half = (.026 if web else .017) * (1.018 + .212 * sin(i + k)) * (1.32 if k > 51 else 1)
            a, b = dz * half / length, dx * half / length
            s = .67 if i == 0 else 1
            t = .36 if i == len(trail) - 2 else 1
            vertices = [(x + a * s, -base, z - b * s), (u + a * t, -base, v - b * t),
                        (u - a * t, -base, v + b * t), (x - a * s, -base, z + b * s)]
            if web:
                brush.solid(vertices, [(0, 1, 2, 3)])
            else:
                brush.solid(vertices + [(x, -base - .022 * s, z), (u, -base - .022 * t, v),
                                         (x, -2.541, z), (u, -2.541, v)],
                            [(0, 1, 5, 4), (4, 5, 2, 3), (6, 7, 1, 0), (3, 2, 7, 6),
                             (6, 0, 4, 3), (7, 2, 5, 1)])
    unit.finish()


def wreath(web):
    flower = Repeat("碑冠 · 葵花")
    seed = flower.part("花盘", "jhGranite")
    petals = flower.part("花瓣与叶", "jhTrim")
    outline = []
    for j in range(24):
        a = tau * j / 24
        r = .242 if j % 2 == 0 else .19
        outline.append((r * cos(a), r * sin(a)))
    _section(petals, 0, 0, 0, outline, -.075, -.006)
    _section(seed, 0, 0, 0, circle(0, 0, .147, 12 if web else 20), -.105, -.068)
    for i in SIDES:
        path = [(i * x, z) for x, z in ((.008, -.227), (.188, -.179),
                                        (.26, -.171), (.206, -.226), (.13, -.263))]
        if i == 1:
            path.reverse()
        _section(petals, 0, 0, 0, path, -.059, -.004)
    for a, b in zip(CORNERS, CORNERS[1:] + CORNERS[:1]):
        face = Front((a[0] * 2.294, a[1] * 1.912), (b[0] * 2.294, b[1] * 1.912))
        n = 7 if a[1] == b[1] else 6
        flower.poses += [face.place((i + .5) * face.width / n, 29.752, -.014)
                         for i in range(n)]
    flower.link()


def flags(web):
    """Each pair of broad and narrow faces shares five pleats at the corner."""
    standard = Repeat("碑冠 · 红旗与天安门")
    red = standard.part("旗面", "jhRed")
    ridge = standard.part("褶线", "tvRed")
    gate = standard.part("城楼与放射纹", "tvWhite")
    block = standard.part("石刻衬底", "paleGranite")
    for side in SIDES:
        path = [(side * u, v) for u, v in
                ((-.006, .337), (.236, .215), (.612, .344), (1.681, .452),
                 (1.681, 2.435), (1.04, 2.261), (.494, 2.425), (-.006, 2.385))]
        if side == -1:
            path.reverse()
        _section(red, 0, 0, 0, path, -.112, .247)
        for i in range(5):
            x = side * (1.477 + .147 * i)
            d = -.182 + i * .016
            blade = [(x, .22), (x + side * .153, .22),
                     (x + side * .153, d), (x, d + .138)]
            if side == 1:
                blade.reverse()
            loft(ridge if not i % 2 else red, [
                [(u, v, z + abs(u - x) * skew) for u, v in blade]
                for z, skew in ((.467 - i * .017, -.287), (2.446, .673))])
    slab(block, 0, -.102, 1.625, .371, .597, 2.695)
    slab(gate, 0, -.303, 1.48, .062, .684, 2.598)
    slab(block, 0, -.354, .891, .102, 1.487, 2.167)
    slab(gate, 0, -.431, .729, .075, 1.584, 2.107)
    for i in range(19):
        a = .037 + i * (pi - .074) / 18
        block.beam((.436 * cos(a), -.353, 1.54 + .596 * sin(a)),
                   (.668 * cos(a), -.353, 1.54 + 1.002 * sin(a)), .028)
    _section(block, 0, 0, 0, [(-.618, .939), (.618, .939),
                               (.454, 1.154), (-.454, 1.154)], -.386, -.316)
    _section(gate, 0, 0, 0, [(-.57, 1.233), (.57, 1.233), (.393, 1.365),
                              (-.393, 1.365)], -.403, -.313)
    if not web:
        for j in range(-2, 3):
            slab(gate, .171 * j, -.395, .091, .036, .938, 1.084)
    standard.poses += [placement((0, -1.584 * s, 30.059), 0 if s == 1 else pi)
                       for s in SIDES]
    standard.poses += [placement((1.928 * s, 0, 30.059), s * pi / 2, (.841, 1, 1))
                       for s in SIDES]
    standard.link()


def star(web):
    top = Assembly("碑顶")
    head = top.part("花岗岩束腰", "jhGranite")
    stone = top.part("灯座", "stone")
    mast = top.part("镀锌立杆", "tvSteel")
    red = top.part("五角红星 · 折面", "jhRed")
    gloss = top.part("五角红星 · 阳面", "lantern")
    frame = top.part("金属护框", "steel")
    slab(head, 0, 0, 4.587, 3.82, 29.424, 30.059)
    slab(stone, 0, 0, 4.438, 3.722, 30.059, 30.446)
    slab(head, 0, 0, 3.967, 3.28, 30.446, 32.655)
    for w, z0, z1 in ((1.176, 32.655, 32.847), (1.123, 32.847, 33.289),
                      (.999, 33.289, 33.461)):
        slab(head, 0, 0, w, w, z0, z1)
    mast.lathe([(.376, 33.461), (.299, 33.928), (.229, 34.118), (.177, 34.243),
                (.095, 34.326), (.095, 34.616), (.164, 34.633), (.167, 34.71),
                (.086, 34.743), (.086, 35.919)], sides=10 if web else 20)
    # Historic descriptions give the red star's diameter as 1.8 m.
    # Model both ridges and the darker, slightly wider protective surround.
    def star_points(radius):
        return [(radius * (.427 if i % 2 else 1) * cos(pi * (.5 + .2 * i)),
                 35.939 + radius * (.427 if i % 2 else 1) * sin(pi * (.5 + .2 * i)))
                for i in range(10)]

    _section(frame, 0, 0, 0, star_points(1.061), -.088, .088)
    _section(red, 0, 0, 0, star_points(.981), -.108, .108)
    for s in SIDES:
        rim = [(x, s * (.213 if i % 2 else .119), z)
               for i, (x, z) in enumerate(star_points(.9))]
        for i, a in enumerate(rim):
            b = rim[(i + 1) % 10]
            ids = (0, 1, 2) if s < 0 else (2, 1, 0)
            (red if i % 2 else gloss).solid([a, b, (0, .413 * s, 35.939)], [ids])
            red.solid([a, (a[0], s * .093, a[2]), (b[0], s * .093, b[2]), b],
                      [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)])
    top.finish()


def build(web=False):
    terrace(web)
    pedestal(web)
    shaft(web)
    medallion(web)
    gilded_script(web)
    wreath(web)
    flags(web)
    star(web)
