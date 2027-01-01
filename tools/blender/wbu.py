"""武汉商学院游泳馆 · 后官湖畔的涟漪

The competition pool is west, the training pool and terrace face the
campus lake (+X). The spectators enter on the north (+Y). Jiang Junjie's
plans and section (doi:10.61369/ERA.2025060039, figs. 2–5) fix the
101.25 × 75.60 m column grid, 10 m training hall and 19.80 m high point.
Register the Tripo shell at both rolled ends, the terrace and the crown.
Its overlong north–south axis and sloping deck need separate corrections.
The eave returns, shade curves and secondary dimensions are fitted to
the southeast aerial and the two university photographs, in metres.
"""
from math import atan, cos, hypot, pi, sin

from mathutils import Matrix

from gardens import Assembly, loft, rails, slab
from hankou_facades import Front, Repeat, terrain
from mesh import placement

REFERENCE = Matrix(((125.21, 0, 0, -.371), (0, 84.049, 0, .21),
                    (1.217, 0, 96.936, 9.482), (0, 0, 0, 1)))
DIRECTION = (1.176, -1, .578)
SUN = (-.545, 1.461, -1)
BACKDROP = (.374, .466, .492, 1)
DETAILS = (
    ("ripple", "南立面 · 涟漪遮阳板与金属百叶", (24.06, -36.2, 9.93), (.403, -1, .222), 66.4),
    ("terrace", "东侧临湖面 · 训练池上方的露台", (22.1, .0, 11.7), (1, -.362, .731), 104.21),
    ("entry", "北立面 · 观众门厅与双侧台阶", (-11.7, 36.2, 9.86), (-.449, 1, .185), 64.12),
)
SIDES = (-1, 1)
END = 101.25 / 2 + .626
DECK = 10.106
OPEN_W, OPEN_E = 15.773, 47.59
THICK = .937


def divide(a, b, count):
    return [a + (b-a)*i/count for i in range(count+1)]


def wall(x):
    return 75.6 / 2 + .668 - .003313*x*x


def crown(x):
    return 19.412 - .001749*(x + 18.225)**2


def strip(part, sections):
    """Sweep a vertical section in increasing X along a bowed facade."""
    loft(part, [[(x, a, lo), (x, b, lo), (x, b, hi), (x, a, hi)]
                for x, a, b, lo, hi in sections])


def ribbon(part, side, xs, bottom, height, inside, outside):
    sections = []
    for x in xs:
        a, b = sorted((side*(wall(x)+inside), side*(wall(x)+outside)))
        z = bottom(x)
        sections.append((x, a, b, z, z+height))
    strip(part, sections)


def turn(points, divisions):
    for t in divide(0, 1, divisions):
        s = 1-t
        yield tuple(sum(v*w for v, w in zip(axis, (s**3, 3*t*s*s, 3*t*t*s, t**3)))
                    for axis in zip(*points))


def span(x):
    return wall(x) + 3.481


def roof_stations(web):
    """Exterior XZ and aperture half-width, including the unequal corner radii."""
    steps = 4 if web else 12
    west = list(turn([(-50.866, 6.228), (-55.18, 7.944),
                      (-57.339, 11.428), (-56.503, 14.324)], steps))
    west += list(turn([west[-1], (-56.081, 15.787), (-54.354, 17.125),
                       (-END, crown(-END))], steps))[1:]
    east = list(turn([(END, crown(END)), (53.563, 10.377),
                      (55.341, 9.849), (55.341, 8.027)], steps))
    east += list(turn([east[-1], (55.341, 6.363), (53.919, 5.981),
                       (50.796, 5.337)], steps))[1:]
    # The inner rim tapers towards the water. Start and end on vertical
    # tangents so the aperture has rounded corners in plan, even on the map.
    left, right = OPEN_W+6.41, OPEN_E-2.967
    gap = [(left-6.41*cos(t), 22.635+6.18*sin(t))
           for t in divide(0, pi/2, steps)]
    gap.extend((x, 28.815-2.6*(x-left)/(right-left))
               for x in divide(left, right, 5 if web else 16)[1:])
    gap.extend((right+2.967*sin(t), 23.185+3.03*cos(t))
               for t in divide(0, pi/2, steps)[1:])
    west += [(x, crown(x)) for x in divide(-END, OPEN_W, 14 if web else 46)[1:-1]]
    east = [(x, crown(x)) for x in divide(OPEN_E, END, 2 if web else 4)[1:-1]] + east
    return ([(x, z, gap[0][1]) for x, z in west] +
            [(x, crown(x), y) for x, y in gap] +
            [(x, z, gap[-1][1]) for x, z in east]), len(west), len(west)+len(gap)-1


def roof(site, web):
    shell = site.part("波浪屋盖 · 连续卷边与露台开洞", "tvWhite")
    shell.smooth_angle = 32
    rows, first, last = roof_stations(web)
    points, faces, border = [], [], set()
    for i, (x, z, inner) in enumerate(rows):
        left, right = rows[max(0, i-1)], rows[min(len(rows)-1, i+1)]
        dx, dz = right[0]-left[0], right[1]-left[1]
        depth = THICK/hypot(dx, dz)
        for y in (-span(x), -inner, inner, span(x)):
            points.extend(((x, y, z), (x+dz*depth, y, z-dx*depth)))
    # Pair each top panel with its soffit. Unpaired edges are precisely
    # the two boundaries of the folded shell, including the terrace reveal.
    for i in range(len(rows)-1):
        for j in range(3):
            if j == 1 and first <= i < last:
                continue
            k = 8*i + 2*j
            face = (k, k+8, k+10, k+2)
            faces.extend((face, tuple(v+1 for v in reversed(face))))
            for a, b in zip(face, face[1:]+face[:1]):
                if (b, a) in border:
                    border.remove((b, a))
                else:
                    border.add((a, b))
    faces.extend((a, a+1, b+1, b) for a, b in sorted(border))
    shell.solid(points, faces)
    trim = site.part("波浪屋盖 · 露台折边", "granite")
    for side in SIDES:
        lip = [(x, side*y, z+.019) for x, z, y in rows[first:last+1]]
        for a, b in zip(lip, lip[1:]):
            trim.beam(a, b, .136, .103)
    for idx in (first, last):
        x, z, inner = rows[idx]
        trim.beam((x, -inner, z), (x, inner, z), .141, .123)
    if web:
        return
    joint = site.part("波浪屋盖 · 立缝与分板", "granite")
    for i, (x, z, inner) in enumerate(rows):
        if i % 2:
            continue
        start = inner+.053 if first <= i <= last else 0
        for side in SIDES:
            joint.beam((x, side*start, z), (x, side*(span(x)-.256), z), .038, .036)
    for y in divide(-30.82, 30.82, 32):
        for i, ((x, z, _), (u, h, _)) in enumerate(zip(rows, rows[1:])):
            if -END <= x and u <= END:
                continue
            joint.beam((x, y, z), (u, y, h), .031, .039)
    for side in SIDES:
        for extra in (.582, 2.934):
            ribbon(joint, side, divide(-END, END, 76), lambda x: crown(x)-.042,
                   .055, extra, extra+.054)


def skylights(web):
    # Figure 2 and the aerial show 18 round fittings. The designer identifies
    # 16 skylights. Give the two western covers opaque caps.
    rim = Repeat("比赛大厅 · 圆形天窗")
    flange = rim.part("金属底座", "tvSteel")
    cap = rim.part("压环", "tvWhite")
    pane = Repeat("比赛大厅 · 采光罩")
    cover = Repeat("比赛大厅 · 西端圆盖")
    n = 8 if web else 28
    flange.cylinder(0, 0, -.165, .237, .717, n)
    cap.cylinder(0, 0, .21, .318, .787, n)
    for unit, key in ((pane, "wtGlass"), (cover, "granite")):
        light = unit.part("罩面", key)
        light.lathe([(.656, .307), (.656, .342), (.41, .388)], sides=n)
    for i, offsets in enumerate(((5.4,), (0, 12), (5.4, 14.5),
                                 (0, 8.5, 15.9), (5.4, 14.5))):
        x = -18.225+(i-2)*8.1
        for y in sorted({side*d for side in SIDES for d in offsets}):
            pose = placement((x, y, crown(x)))
            rim.poses.append(pose)
            (pane if i else cover).poses.append(pose)
    for unit in (rim, pane, cover):
        unit.link()


def curve(x, keys):
    """Interpolate measured elevations and slopes without kinks at a crest."""
    for (a, za, sa), (b, zb, sb) in zip(keys, keys[1:]):
        if x <= b:
            t = (x-a)/(b-a)
            return (za + (zb-za)*t*t*(3-2*t)
                    + (b-a)*t*(1-t)*(sa*(1-t)-sb*t))
    return keys[-1][1]


def wave(x):
    return curve(x, ((-END, 6.273, -.355), (-43.8, 5.316, 0),
                     (-16.49, 10.772, 0), (4.633, 8.272, -.282),
                     (32.153, 2.247, 0), (END, 5.35, .318)))


def shades(site, web):
    edge = site.part("南北幕墙 · 波浪下缘", "tvWhite")
    fins = site.part("南北幕墙 · 涟漪遮阳", "tvWhite")
    silver = site.part("南北幕墙 · 横向百叶", "granite")
    seam = site.part("南北幕墙 · 下缘滴水", "tvSteel")
    edge.smooth_angle = fins.smooth_angle = 23
    for side in SIDES:
        xs = divide(-END-.096, END+.096, 36 if web else 107)
        ribbon(edge, side, xs, wave, 1.114, -.119, 3.517)
        if not web:
            ribbon(seam, side, xs[1:-1], lambda x: wave(x)+.107, .052, 3.474, 3.548)
        # Five descending fins over the competition hall. The three
        # longer ones over the training hall turn back up into the roof.
        for a, b in ((-49.45, -36.53), (-43.55, -29.64), (-37.124, -22.116),
                     (-29.28, -12.044), (-16.62, 3.469)):
            keys = ((a, crown(a)-.559, -.212), (b, wave(b)+.678, -.418))
            ribbon(fins, side, divide(a, b, 5 if web else 18),
                   lambda x: curve(x, keys)-.301, .612, -.141, 2.166)
        for a, m, h, b in ((-.681, 31.34, 5.567, 48.844),
                           (8.013, 30.567, 8.572, 43.626),
                           (15.575, 29.497, 11.013, 38.759)):
            keys = ((a, crown(a)-.614, -.391), (m, h, 0), (b, crown(b)-.608, .539))
            ribbon(fins, side, divide(a, b, 16 if web else 45),
                   lambda x: curve(x, keys)-.355, .702, -.182, 2.134)
        # Follow a constant level around the bowed glazing. Split where
        # that level would meet the solid wave or emerge above the eaves.
        grid = divide(-END+.059, END-.059, 26 if web else 92)
        for z in divide(4.112, 17.886, 9 if web else 17):
            run = []
            for x in grid + [None]:
                if x is not None and wave(x)+.782 <= z <= crown(x)-.832:
                    run.append(x)
                    continue
                if len(run) > 1:
                    ribbon(silver, side, run, lambda _: z, .124 if web else .074,
                           -.158, .734)
                run = []


def enclosure(site, web):
    glass = site.part("游泳馆 · 弧形玻璃幕墙", "tvGlass")
    panels = site.part("游泳馆 · 蓝灰玻璃", "wtGlass")
    metal = site.part("游泳馆 · 竖向龙骨", "deepGlass")
    sill = site.part("游泳馆 · 横向压线", "tvSteel")
    stone = site.part("游泳馆 · 勒脚", "granite")
    xs = divide(-END, END, 28 if web else 76)
    footprint = ([(x, -wall(x)) for x in xs] + [(x, wall(x)) for x in reversed(xs)])
    terrain("武汉商学院游泳馆 · 地基", [(x*.999, y*.999) for x, y in footprint], .025)
    glass.prism(footprint, .009, DECK-.187)
    # Set back the upper east wall under the high side windows. Above
    # the training pool only the north and south bands continue upwards.
    strip(glass, [(x, -wall(x), wall(x), DECK-.218, crown(x)-.467)
                  for x in divide(-END, 16.586, 17 if web else 46)])
    for side in SIDES:
        sections = []
        for x in divide(16.544, END, 10 if web else 27):
            a, b = sorted((side*29.262, side*wall(x)))
            sections.append((x, a, b, DECK-.229, crown(x)-.53))
        strip(glass, sections)
        ribbon(stone, side, divide(-END+.041, END-.041, len(xs)-1),
               lambda _: .016, .178, -.096, .133)
        if not web:
            glazing = divide(-END+.069, END-.069, len(xs)-1)
            for z in (2.817, 5.161, 7.962, 10.161):
                ribbon(sill, side, glazing, lambda _: z, .084, -.083, .139)
        for i, x in enumerate(divide(-END+.044, END-.044, 32 if web else 78)):
            z = crown(x)-.708
            y = side*wall(x)
            twist = -side*atan(.006626*x)
            metal.box((x, y+side*.051, (z+.133)/2),
                      (.157 if web else .081, .239, z-.133), twist)
            if not web and i % 5 in (1, 4):
                ribbon(panels, side, [x+.015, x+1.298], lambda _: .167,
                       z-.375, -.069, .021)
        # The training pool runs along the lake elevation. The two
        # exits are at its ends, not in front of the lanes.
        face = Front((side*END, -side*wall(END)), (side*END, side*wall(END)))
        height = 5.937 if side < 0 else 5.234
        count = 22 if web else 44
        width = face.width/count
        for i in range(count+1):
            u = i*width
            face.box(metal, u, height/2+.054, .125, .29, height, .091)
            if i < count and i % 3:
                face.box(panels, u+width*.5, height/2+.064, width-.081,
                         .098, height-.117, .024)
            if not web and i % 4 == 0:
                face.box(sill, u, height/2+.024, .271, .459, height, .141)
        for y in divide(-29.4, 29.4, 7):
            face.box(sill, face.width/2+y, height/2+.016, .432, .524, height, .202)
        face.box(stone, face.width/2, .14, face.width, .39, .24, .046)
        face.box(sill, face.width/2, 2.953, face.width-.045, .353, .116, .074)
        for y in ((26.983, -26.891) if side > 0 else (-25.916, 10.025)):
            doors(site, web, face, face.width/2+side*y, .182, 2.647)
            face.box(stone, face.width/2+side*y, .103, 3.769, 2.317, .19, .937)


def doors(site, web, face, u, level, width):
    leaves = site.part("门厅 · 深色玻璃门", "deepGlass")
    trim = site.part("门厅 · 铝合金框", "bridgeSteel")
    edge = site.part("门厅 · 雨篷", "tvWhite")
    face.box(leaves, u, level+1.376, width, .429, 2.836, .195)
    face.box(edge, u, level+2.832, width+.431, 1.256, .139, .469)
    for i in (-1, 0, 1):
        face.box(trim, u+i*(width-.074)/2, level+1.37, .096, .131, 2.797, .427)
    if not web:
        face.box(trim, u, level+2.336, width-.091, .137, .094, .435)
        for side in SIDES:
            face.box(trim, u+side*.189, level+1.194, .052, .205, .76, .499)


def terrace(site, web):
    floor = site.part("临湖露台 · 训练池顶板", "paleGranite")
    grid = site.part("临湖露台 · 分格缝", "granite")
    glass = site.part("临湖露台 · 比赛厅高侧窗", "deepGlass")
    white = site.part("临湖露台 · 柱与窗沿", "tvWhite")
    mullion = site.part("临湖露台 · 细窗框", "tvSteel")
    rail = site.part("临湖露台 · 临空栏杆", "bridgeSteel")
    slab(floor, 33.312, 0, 33.621, 58.591, DECK-.338, DECK)
    for x in divide(18.66, 46.374, 6 if web else 12):
        slab(grid, x, 0, .061 if web else .037, 58.472, DECK-.032, DECK+.008)
    for y in divide(-27.033, 27.033, 10 if web else 22):
        slab(grid, 33.323, y, 33.328, .067 if web else .034, DECK-.018, DECK+.011)
    # Low shaded openings, projecting sill and tilted clerestory. Keep
    # the level deck open all the way to the low eastern return.
    slab(glass, 16.726, 0, .642, 57.771, DECK-.055, 12.481)
    slab(white, 17.143, 0, 1.362, 58.228, 12.338, 12.581)
    for i, y in enumerate(divide(-28.324, 28.324, 8)):
        slab(white, 17.016, y, .968, .785, DECK-.071, 12.393)
        if i and not web:
            for j in range(1, 5):
                slab(mullion, 17.058, y-1.416*j, .121, .082, DECK-.044, 12.419)
    a, b = 17.712, 16.449
    for y in divide(-28.387, 28.387, 16 if web else 45):
        white.beam((a, y, 12.48), (b, y, 16.767), .135 if web else .077, .177)
    glass.beam((a-.135, 0, 12.423), (b-.135, 0, 16.745), 56.871, .256)
    for t in ((.5,) if web else (.25, .5, .75)):
        x = a+(b-a)*t
        slab(mullion, x, 0, .115, 56.747, 12.431+4.316*t, 12.513+4.316*t)
    slab(white, 16.847, 0, .879, 56.822, 16.147, 16.805)
    for side in SIDES:
        y = side*29.117
        slab(glass, 30.636, y, 23.884, .548, DECK-.062, 12.143)
        for x in divide(18.929, 42.116, 8 if web else 16):
            slab(white, x, y, .176, .687, DECK-.036, crown(x)-.739)
    if web:
        slab(rail, 46.984, 0, .164, 50.442, DECK-.035, DECK+.936)
    else:
        rails(rail, [(46.984, y, DECK-.064) for y in (-25.221, 25.221)],
              height=1.129, pitch=1.33, width=.073, levels=(.224, .578, .969))
        for y in (-25.221, 25.221):
            rails(rail, [(x, y, DECK-.05) for x in (43.411, 46.986)],
                  height=1.12, pitch=1.33, width=.071, levels=(.221, .578, .967))


def entrance(site, web):
    paving = site.part("观众门厅 · 石材踏步", "paleGranite")
    string = site.part("观众门厅 · 折板梁", "tvWhite")
    railing = site.part("观众门厅 · 金属扶手", "tvSteel")
    mid, level = -10.134, 4.934

    def doorway(x, z, width, side):
        a, b = x+side*width/2, x-side*width/2
        face = Front((a, side*wall(a)), (b, side*wall(b)))
        doors(site, web, face, face.width/2, z, width)

    for x in (-29.321, 18.288):
        doorway(x, .126, 3.549, -1)
        ribbon(paving, -1, [x-2.719, x+2.719], lambda _: .013, .118, -.098, 1.818)
    for i in (-1, 0, 1):
        doorway(mid+i*4.345, .154, 3.871, 1)
        doorway(mid+i*4.345, level, 3.871, 1)
    def landing(half):
        return divide(mid-half, mid+half, 5 if web else 13)

    ribbon(paving, 1, landing(7.76), lambda _: .012, .169, -.083, 5.192)
    ribbon(string, 1, landing(7.709), lambda _: level-.61, .577, -.187, 4.134)
    ribbon(paving, 1, landing(7.653), lambda _: level-.107, .107, -.227, 4.099)
    for x in (mid-6.743, mid+6.743):
        string.cylinder(x, wall(x)+3.344, .036, level-.499, .294, 8 if web else 22)
    if web:
        ribbon(railing, 1, landing(7.576), lambda _: level-.069, .984, 3.854, 3.999)
    else:
        rails(railing, [(x, wall(x)+3.97, level-.054) for x in landing(7.576)],
              height=1.061, pitch=1.276, width=.089, levels=(.261, .933))
    for side in SIDES:
        def stair_x(s):
            return mid+side*(22.929-s)

        steps = 4 if web else 10
        for flight in range(3):
            a = flight*5.621
            run = 4.106
            start = .017+flight*(level-.017)/3
            rise = (level-.017)/3
            for j in range(steps):
                x0, x1 = sorted(stair_x(a+run*k/steps) for k in (j, j+1))
                z = start+rise*(j+1)/steps
                if flight == 2 and j+1 == steps:
                    z -= .031
                ribbon(paving, 1, [x0-.019, x1+.019], lambda _: max(.012, z-.548),
                       min(z-.012, .548), .461, 4.002)
            x0, x1 = stair_x(a), stair_x(a+run)
            for out in (.524, 3.961):
                points = [(x0, wall(x0)+out, start+.233),
                          (x1, wall(x1)+out, start+rise+.193)]
                string.beam(*points, .244, .437)
                if not web:
                    rails(railing, [(x, y, z+.144) for x, y, z in points],
                          height=.786, pitch=1.17, width=.082, levels=(.922,))
            if flight < 2:
                x2 = stair_x(a+5.621)
                z = start+rise
                ribbon(paving, 1, sorted([x1, x2]), lambda _: z-.578, .578, .435, 4.026)
                x = (x1+x2)*.5
                string.cylinder(x, wall(x)+2.257, .018, z-.472, .267, 8 if web else 20)
                for out in (.535, 3.962):
                    lower, upper = sorted([x1, x2])
                    ribbon(string, 1, [lower-.03, upper+.03], lambda _: z-.181, .523,
                           out-.143, out+.143)
                    if not web:
                        rails(railing, [(t, wall(t)+out, z+.267) for t in (x1, x2)],
                              height=.857, pitch=1.4, width=.079, levels=(.933,))


def build(web=False):
    site = Assembly("武汉商学院游泳馆")
    enclosure(site, web)
    entrance(site, web)
    shades(site, web)
    terrace(site, web)
    roof(site, web)
    skylights(web)
    site.finish()
