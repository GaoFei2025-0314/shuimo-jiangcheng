"""华中师范大学文华公书林 · 桂子山校区老图书馆。

The south entrance and the five tall bays follow the current building,
the wing spacing the early unobstructed archival view. OSM 113824288
records the library, 5730258272 its door and 13686639744 the flagpole.
Heights are inferred from the stair, four photographs and the two Tripo
passes. The narrow rear stack and passage are approximations. The taller
building visible above the library in photographs is the separate Tian
Jiabing building and is deliberately not part of this model.
"""

from math import atan, atan2, cos, pi, sin, tau

import bmesh
from mathutils import Matrix, Vector

from courtyard import opening, pane, repeat
from gardens import Assembly, loft, slab
from hankou_facades import inset
from mesh import Part, placement
from roofwork import moulding
from tower import raised_inscription, upright


# Register the second scan to the five bays, leaving its invented plinth
# below ground. The first pass found only the tablet and flag. Align that
# independent scan with the pole axis and tip, not its overlong flower bed.
REFERENCE = (62.62, 135.37, (4.246, -17.305, -12.693))
MONUMENT_REFERENCE = (25.831, -90, (1.715, -39.958, .038))
EXTRA_REFERENCES = (("ccnumonument", MONUMENT_REFERENCE),)
DIRECTION = (.523, -1, .427)
SUN = (.634, .753, -1)
BACKDROP = (.712, .72, .676, 1)
EXPOSURE = -.245
DETAILS = (
    ("sign", "文華公書林 · 金字与碧瓦", (2.13, -19.054, 11.473), (.686, -1, .096), 17.85),
    ("portico", "入口门廊 · 筒瓦和吻饰", (2.129, -22.475, 6.279), (1, -.32, .29), 17.976),
    ("tablet", "爱我中华 · 桂中路北的升旗台", (2.133, -36.614, 1.466), (-.495, -1, .313), 11.368),
)
AXIS = 2.129
FRONT = -18.506
PITCH = 2.509
TERRACE = 1.827
LEVEL = 2.198
FORE = -36.37
SIDES = (-1, 1)
WHITE = "enamelWhite"
STONE = "paleGranite"
TEAL = "jhDial"
TILE = "patina"
Z = Vector((0, 0, 1))


def body(site, name, x, y, width, depth, high):
    skirt = site.part(name + " · 基脚", "granite")
    walls = site.part(name + " · 白墙", WHITE)
    slab(skirt, x, y, width+.215, depth+.215, .01, LEVEL+.682)
    slab(walls, x, y, width, depth, LEVEL+.651, high-.245)
    slab(site.part(name+" · 檐底", STONE), x, y, width+.661, depth+.661, high-.544, high-.173)
    slab(site.part(name+" · 滴水边", WHITE), x, y, width+1.591, depth+1.591, high-.383, high+.061)
    slab(site.part(name+" · 平屋面", "deck"), x, y, width-.581, depth-.581, high-.231, high+.664)


def eaves(site, web, name, x, y, width, depth, base, rise, *, full=False):
    """Closed hipped tile belt around a flat roof, or a full porch canopy.

    Corner shafts, hip caps and the tile rolls share the same swept section.
    The porch has a steep back against the wall and an upturned front edge.
    """
    reach = (depth-.326)/2 if full else 1.481
    columns = (8 if full else 6) if web else (30 if full else 18)
    steps = 2 if web else (8 if full else 4)
    curl = .863 if full else .265
    tile = site.part(name+" · 釉瓦", TILE)
    edge = site.part(name+" · 瓦口", "blueTile")
    hips = site.part(name+" · 斜脊", "glaze")
    rows = [[] for _ in range(steps+1)]
    rolls = site.part(name+" · 筒瓦", "glaze")
    drip = site.part(name+" · 瓦当", TILE)

    for side in range(4):
        span, length = (width, depth) if side%2 == 0 else (depth, width)
        a = side*pi/2
        tangent = Vector((cos(a), sin(a), 0))
        inward = Vector((-sin(a), cos(a), 0))
        start = Vector((x, y, base)) - inward*(length/2)

        def surface(u, t):
            lift = rise * (.298*t+.702*t*t) + curl*abs(u)**5*(1-t)**3
            return start + tangent*(u*(span/2-reach*t)) + inward*(reach*t) + Z*lift

        for j, row in enumerate(rows):
            row.extend(surface(i*2/columns-1, j/steps) for i in range(columns))
        ridge = [surface(-1, i/steps) for i in range(steps+1)]
        moulding(hips, ridge, .163 if full else .118, .144)
        lip = [surface(i*2/columns-1, 0)-.14*Z for i in range(columns+1)]
        # Let the cap stop under each hip and the roll ends drain beyond the tile lip.
        lip[0] += tangent*.043
        lip[-1] -= tangent*.043
        moulding(edge, lip, .137, .102)
        if web:
            continue
        n = round(span/(.224 if full else .237))
        for i in range(n):
            s = span*((i+.5)/n-.5)
            end = min(1, (.5*span-abs(s))/reach)
            line = []
            for j in range(steps+1):
                t = min(j/steps, end)
                u = s/(span/2-reach*t)
                line.append(surface(u, t)-Z*.017)
                if t == end:
                    break
            line[0] -= inward*.041
            if end == 1:
                line[-1] = line[-1].lerp(line[-2], .079)
            moulding(rolls, line, .134, .087)
            if full:
                drip.beam(line[0]-.091*Z-inward*.069, line[0]-.077*Z+inward*.185, .142, .137)

    # Share the corners between slopes. A closed lower ring forms the soffit.
    n = 4*columns
    vertex = [p for row in rows for p in row]
    count = len(vertex)
    triangles = []
    for j in range(steps):
        for i in range(n):
            a = j*n+i
            b = j*n+(i+1)%n
            for tri in ((a, b, b+n), (a, b+n, a+n)):
                triangles.extend([tri, tuple(count+t for t in reversed(tri))])
    for i in range(n):
        a, b = i, (i+1)%n
        triangles.append((a, a+count, b+count, b))
        a += n*steps
        b += n*steps
        triangles.append((b, b+count, a+count, a))
    tile.solid(vertex+[v-.187*Z for v in vertex], triangles)
    if full:
        crest = site.part(name+" · 正脊", "blueTile")
        slab(crest, x, y, width-2*reach+.363, .491, base+rise-.225, base+rise+.193)
        for s in SIDES:
            stop = x+s*(width/2-reach)
            profile = [(-.312, 0), (-.263, .311), (-.412, .65), (-.334, .777),
                       (-.191, .73), (-.074, .55), (.127, .635), (.253, .431),
                       (.139, .245), (.224, -.119)]
            upright(hips, 0, [(stop+s*u, base+rise+w) for u, w in profile], y-.186, y+.186)


def paired_windows(web, windows, screens):
    """Green glass in pale tile surrounds, with guard grilles on the upper floor."""
    for i, group in enumerate((windows, screens)):
        unit = Assembly("文华公书林 · 窗扇")
        pane(unit.part("玻璃", TEAL), web, 0, 0, 1, 1, .057, .093)
        bars = unit.part("钢窗", "deepGlass")
        pane(bars, web, 0, 0, .035, 1.009, .107, .088)
        if not web:
            rim = unit.part("白釉砖边", WHITE)
            for s in SIDES:
                pane(rim, False, .529*s, 0, .084, 1.086, .217, .236)
                pane(rim, False, 0, .519*s, 1.16, .053, .208, .225)
                pane(bars, False, .486*s, 0, .037, 1.009, .114, .083)
                pane(bars, False, 0, .489*s, 1.008, .028, .112, .077)
            for v in (-.128, .218) if i else (.16,):
                pane(bars, False, 0, v, .99, .021, .119, .092)
            if i:
                grille = unit.part("防护细栏", "bridgeSteel")
                for j in range(-7, 8):
                    pane(grille, False, j*.065, -.27, .008, .461, .179, .035)
                for v in (-.482, -.055):
                    pane(grille, False, 0, v, 1.047, .012, .193, .055)
        repeat(unit, group)


def hall(site, web, windows, screens):
    # The old portico interrupts the lowest of the four rows.
    body(site, "主楼", AXIS, -9.028, 21.068, 18.956, 22.872)
    eaves(site, web, "主楼", AXIS, -9.028, 22.941, 20.829, 22.958, .945)
    trim = site.part("主楼 · 檐线", STONE)
    plaster = site.part("主楼 · 竖向砖带", WHITE)
    slab(trim, AXIS, FRONT-.026, 21.297, .543, 15.872, 16.119)
    slab(plaster, AXIS, FRONT-.051, 21.425, .552, 16.061, 16.202)
    slab(trim, AXIS, FRONT-.052, 21.214, .368, 6.442, 6.596)
    for i in range(-2, 3):
        x = AXIS + PITCH*i
        windows.extend([opening(x, FRONT, 9.841, 1.682, 2.674),
                        opening(x, FRONT, 14.479, 1.682, 2.655)])
        screens.extend([opening(x, FRONT, 19.397, 1.691, 3.597),
                        opening(x, .45, 19.397, 1.691, 3.597, pi)])
    for i in range(-3, 3):
        x = AXIS+(i+.5)*PITCH
        slab(plaster, x, FRONT-.052, .741, .185, 6.551, 15.891)
        slab(plaster, x, FRONT-.046, .756, .165, 16.187, 22.421)
        slab(trim, x, FRONT-.117, .23, .298, 15.79, 16.027)
    for s in SIDES:
        x = AXIS+s*8.333
        for z in (5.794, 8.817, 11.375, 13.831, 19.539):
            windows.append(opening(x, FRONT, z, 1.368, 1.441))
        # Shallow stairwell recesses, one tall opening on each end of the top floor.
        for i in range(3):
            windows.append(opening(AXIS+s*10.534, -14.286+i*5.173, 19.489,
                                   1.628, 2.399, s*pi/2))
        for i in range(2):
            windows.append(opening(AXIS+s*(7.507+i*1.824), .45, 19.367, 1.232, 2.365, pi))
    if not web:
        joints = site.part("主楼 · 白釉砖缝", STONE)
        for i in range(-3, 3):
            x = AXIS+(i+.5)*PITCH
            for j in range(1, 81):
                z = 6.554+j*.196
                if 15.838<z<16.258:
                    continue
                front = FRONT - (.143 if z<15.91 else .128)
                joints.box((x, front, z), (.722, .016, .009))
    # The lettering stands directly off the tiled spandrel.
    title = Part("文华公书林 / 主楼 · 文華公書林", "roofGold")
    raised_inscription(title, "文華公書林"[::-1], 0, FRONT-.061, 12.124,
                       PITCH, .001298, .074, center_x=AXIS, face_only=web)
    imprint = title.finish().data
    if not web:
        # The outline of 華 encloses tiny counters; orient all their inner walls.
        glyphs = bmesh.new()
        try:
            glyphs.from_mesh(imprint)
            bmesh.ops.recalc_face_normals(glyphs, faces=list(glyphs.faces))
            glyphs.to_mesh(imprint)
        finally:
            glyphs.free()
        imprint.update()


def reading_rooms(site, web, windows):
    """Three levels across both side wings. The original photograph shows
    the unpaired inner bay and closely grouped pairs towards the ends.
    """
    body(site, "阅览翼", .042, -8.521, 95.214, 17.186, 16.013)
    eaves(site, web, "阅览翼", .042, -8.521, 97.03, 19.002, 16.088, .826)
    line = site.part("阅览翼 · 白色腰带", STONE)
    ribs = site.part("阅览翼 · 瓷砖通柱", WHITE)
    slab(line, .042, -8.521, 95.465, 17.462, 6.497, 6.726)
    for s in SIDES:
        # The entrance axis lies just east of the centre of the footprint.
        spacing = 5.085 if s<0 else 5.198
        offsets = [13.84]
        for j in range(6):
            base = (18.012 if s<0 else 16.551)+j*spacing
            offsets.extend((base-.972, base+.972))
        if s < 0:
            offsets.append(47.56)
        for y, angle in ((-17.114, 0), (.072, pi)):
            for u in offsets:
                for z, height in ((4.458, 2.936), (9.468, 2.864), (13.988, 2.867)):
                    windows.append(opening(AXIS+s*u, y, z, 1.356, height, angle))
            for i in range(1, 6):
                u = (18.012 if s<0 else 16.551)+spacing*(i-.5)
                slab(ribs, AXIS+s*u, y, .721, .339, 6.681, 15.73)
        for y in (-14.864, -11.656, -8.45, -5.244, -2.036):
            for z in (4.453, 9.468, 13.988):
                windows.append(opening(.042+s*47.607, y, z, 1.388, 2.806, s*pi/2))


def stacks(site, web, windows):
    # The 1961 library has its own short bridge and a crosswise book stack.
    # The much taller slab farther north belongs to a different building.
    body(site, "连楼", AXIS, 6.904, 12.348, 13.106, 14.935)
    slab(site.part("连楼 · 平檐", TILE), AXIS, 6.904, 13.566, 13.389, 15.53, 15.708)
    body(site, "书库", 1.039, 19.496, 44.812, 12.214, 17.452)
    eaves(site, web, "书库", 1.039, 19.496, 46.476, 13.878, 17.501, .782)
    stone = site.part("书库 · 细腰线", STONE)
    for y in (13.389, 25.603):
        for z in (5.598, 8.432, 11.306, 14.191):
            stone.box((1.039, y, z), (44.921, .283, .106))
    for s in SIDES:
        for k in range(4):
            for z in (4.455, 8.64, 12.693):
                windows.append(opening(AXIS+s*6.174, 2.554+2.875*k, z, 1.591, 2.463, s*pi/2))
        for k in range(4):
            for z in (4.171, 7.018, 9.877, 12.736, 15.61):
                windows.append(opening(1.039+s*22.406, 15.567+2.599*k, z, 1.043, 1.671, s*pi/2))
    for i in range(-7, 8):
        x = 1.039+i*2.887
        for j, z in enumerate((4.171, 7.018, 9.877, 12.736, 15.61)):
            if j or abs(i)>1:
                windows.append(opening(x, 25.603, z, 1.273, 1.718, pi))
            if abs(x-AXIS)>7.647:
                windows.append(opening(x, 13.389, z, 1.258, 1.698))
    slab(stone, 1.039, 26.242, 9.782, 1.633, .021, 2.229)
    for i in range(12):
        slab(stone, 1.039, 27.082+.301*i, 7.118, .316, .027, 2.212-i*.178)
    slab(site.part("书库 · 后门", "steel"), 1.039, 25.725, 7.97, .329, LEVEL, 5.527)
    for i in range(-2, 3):
        slab(site.part("书库 · 玻璃门", "deepGlass"), 1.039+i*1.436, 25.902,
             1.227, .082, 2.426, 5.131)
    slab(site.part("书库 · 挑篷", WHITE), 1.039, 26.577, 10.321, 2.419, 5.518, 5.957)


def portico(site, web):
    posts = site.part("门廊 · 方柱", STONE)
    sill = site.part("门廊 · 柱脚", "qcSlate")
    beams = site.part("门廊 · 梁枋", WHITE)
    lintel = site.part("门廊 · 吊顶", "deck")
    ledge = site.part("门廊 · 踏面", STONE)
    glass = site.part("门廊 · 玻璃", "deepGlass")
    slab(ledge, AXIS, -22.307, 13.256, 7.959, TERRACE-.097, LEVEL)
    slab(ledge, AXIS, -26.38, 12.587, .32, TERRACE-.166, 2.016)
    slab(lintel, AXIS, -21.989, 9.379, 7.446, 5.86, 6.572)
    slab(beams, AXIS, -21.963, 11.689, 7.563, 6.179, 6.419)
    # A shallow spreading soffit follows the sweep of the upturned corners.
    eaves(site, web, "门廊", AXIS, -22.16, 14.631, 7.967, 6.533, 2.307, full=True)
    for s in SIDES:
        x = AXIS + s*3.841
        for y in (-24.841, -19.293):
            slab(sill, x, y, .824, .811, LEVEL-.026, 2.704)
            slab(posts, x, y, .653, .66, 2.653, 6.261)
        slab(site.part("门廊 · 朱联", "vermilion"), x, -25.183, .401, .067, 2.799, 5.786)
        slab(posts, x, -21.952, .854, 6.504, 5.643, 5.928)
        # The entrance has flush sidelights beyond the three recessed doors.
        slab(glass, AXIS+s*5.164, FRONT-.029, 1.431, .106, 3.262, 5.93)
        slab(beams, AXIS+s*5.164, FRONT-.137, 1.479, .183, 4.634, 4.751)
        slab(site.part("门廊 · 铭板", "tvWhite"), AXIS+s*6.752, FRONT-.088, .936, .206, 3.265, 5.42)
    slab(glass, AXIS, -18.604, 7.83, .302, LEVEL-.062, 6.362)
    for j in range(-1, 2):
        x = AXIS+j*2.56
        for z in (4.619, 5.831):
            slab(beams, x, -18.778, 2.578, .204, z-.061, z+.061)
        for s in SIDES:
            slab(posts, x+s*1.266, -18.828, .264, .292, LEVEL-.036, 6.081)
        if not web:
            slab(lintel, x, -18.829, .064, .219, LEVEL-.059, 4.613)
            for s in SIDES:
                slab(posts, x+s*.201, -18.948, .036, .039, 2.989, 3.693)
                for z in (3.055, 3.628):
                    slab(posts, x+s*.201, -18.831, .037, .236, z-.021, z+.021)
                slab(lintel, x+s*.626, -18.794, 1.212, .123, 2.322, 2.519)
    if not web:
        for j in range(24):
            lintel.box((AXIS, -18.574-.303*j, 5.851), (9.284, .029, .048))


def grounds(site, web):
    # Keep the forecourt at street level and the library terrace behind the flight.
    west = [(-49.285, 2.012), (-49.285, -20.355), (-36.45, -20.355), (-36.45, -23.11),
            (-16.1, -23.11), (-16.1, -33.339), (-13.937, -33.339), (-13.937, -38.091),
            (-6.099, -38.091), (-4.429, -40.98)]
    east = [(2*AXIS-x, y) for x, y in reversed(west[1:]) if x>-20]
    north = [(40.12, -23.11), (40.12, -20.355), (49.37, -20.355), (49.37, 2.012),
             (13.41, 2.012), (13.41, 11.556), (25.21, 11.556), (25.21, 27.693),
             (7.422, 27.693), (7.422, 31.036), (-5.762, 31.036), (-5.762, 27.693),
             (-23.21, 27.693), (-23.21, 11.556), (-9.2, 11.556), (-9.2, 2.012)]
    ground = Part("文华公书林 / 台地 · 地台", "granite")
    ground.prism(west + east + north, -6, .04)
    ground.finish()["terrain_skirt"] = True
    walls = site.part("台地 · 石基", "granite")
    paving = site.part("台地 · 踏面", STONE)
    slab(walls, .038, -18.27, 97.212, 3.498, .018, TERRACE)
    apron = [(-35.975, -19.865), (-35.975, -21.034), (-34.354, -22.655),
             (38.299, -22.655), (39.92, -21.034), (39.92, -19.865)]
    walls.prism(apron, .026, TERRACE-.124)
    paving.prism(inset(apron, -.026), TERRACE-.139, TERRACE-.009)
    slab(paving, AXIS, -26.624, 27.416, 12.601, .033, TERRACE+.004)
    for s in SIDES:
        x = AXIS + s*12.47
        upright(walls, 1, [(-36.212, .012), (-36.212, .35), (-32.587, 2.051), (-32.587, .012)],
                -x-.235, -x+.235)
        upright(paving, 1, [(-36.232, .318), (-36.232, .459), (-32.591, 2.168), (-32.591, 2.027)],
                -x-.291, -x+.291)
    for j in range(9):
        y = -35.741+j*.337
        slab(paving, AXIS, y, 24.641, .356, .015, .24+j*.196)
    for s in SIDES:
        x = AXIS+s*12.097
        slab(walls, x, -32.192, 1.011, 1.123, 1.69, 2.168)
    lanterns(web)


def lanterns(web):
    """Twin spiral clusters of tubular lamps flanking the steps on Guizhong Road."""
    kit = Assembly("桂中路 · 庭灯")
    metal = kit.part("灯杆", "steel")
    bronze = kit.part("管阵", "bronze")
    tube = kit.part("灯罩", "enamelWhite")
    metal.cylinder(0, 0, .023, .246, .482, 8)
    metal.cylinder(0, 0, .167, 4.885, .134, 8)
    for i in range(10 if web else 22):
        t = i/(10 if web else 22)
        a = t*tau
        x, y = .492*cos(a), .492*sin(a)
        low = 2.973-.743*cos(a-.24)
        top = 6.516+.855*sin(a-.18)
        bronze.cylinder(x, y, low, top, .064, 5 if web else 10)
        tube.cylinder(x, y, top-.074, top+.299, .065, 5 if web else 10)
        if not web:
            metal.beam((0, 0, 4.043), (x, y, 4.126), .053)
            metal.beam((0, 0, 4.772), (x, y, 4.916), .053)
    if web:
        metal.cylinder(0, 0, 4.011, 4.132, .509, 10)
    repeat(kit, [placement((AXIS+s*13.443, -35.528, 0)) for s in SIDES])


def flower_beds(site, web):
    """A compact planting below the tablet, and small terracotta pots on its ledge."""
    box = site.part("升旗台 · 台缘", "wtStone")
    green = site.part("升旗台 · 绿篱", "pineNeedles")
    slab(box, AXIS, -38.944, 7.125, .957, .019, .164)
    slab(green, AXIS, -38.957, 7.052, .879, .107, .307)
    slab(green, AXIS, FORE-.481, 5.781, .589, 1.639, 1.886)
    if web:
        return
    cluster = Assembly("升旗台 · 盆栽")
    pot = cluster.part("陶盆", "firedBrick")
    pot.lathe([(.1, 0), (.153, .217), (.176, .229), (.178, .282)], sides=10)
    leaves = cluster.part("枝叶", "pineNeedles")
    leaves.lathe([(.084, .225), (.183, .344), (.08, .422)], sides=8)
    petals = cluster.part("花序", "vermilion")
    for j in range(3):
        a = j*tau/3
        petals.lathe([(.016, .338), (.054, .407), (.031, .469)], (.088*cos(a), .088*sin(a), 0), 6)
    repeat(cluster, [placement((AXIS+i*.367, FORE-.833, 1.672), i*.763) for i in range(-7, 8)])
    annual = Assembly("升旗台 · 花床")
    bloom = annual.part("小花", "qcRed")
    leaf = annual.part("叶丛", "pineNeedles")
    leaf.lathe([(.119, .23), (.183, .326), (.07, .472)], sides=6)
    bloom.lathe([(.027, .389), (.076, .461), (.031, .517)], (.032, .024, 0), 6)
    repeat(annual, [placement((AXIS+(i+.153*s)*.291, -38.926+s*.204+.051*cos(i),
                                .045*sin(2.85*i+.764*s)), .925*i+s)
                   for s in SIDES for i in range(-11, 12)])


def memorial(site, web):
    """The inscription is attached to a sloping polished slab below the flagpole."""
    tablet = site.part("升旗台 · 珊瑚红石", "oldOchre")
    front = -38.637
    tilt = .442
    z0, z1 = .109, 1.706
    d = 5.688
    def section(z):
        w = 3.115 - .141*(z-z0)
        y = front+tilt*(z-z0)
        return [(AXIS-w, y, z), (AXIS+w, y, z), (AXIS+w, front+d, z), (AXIS-w, front+d, z)]
    loft(tablet, [section(z0), section(z1)])
    slab(site.part("升旗台 · 条石", "wtStone"), AXIS, -35.843, 6.527, 5.768, .016, .176)
    mark = site.part("升旗台 · 爱我中华", "plaqueGold")
    raised_inscription(mark, "爱我中华"[::-1], 0, -.024, 0, 1.45, .714e-3, .036, face_only=web)
    frame = Matrix.Translation(Vector((AXIS, front+tilt*(1.018-z0), 1.018)))
    frame = frame @ Matrix.Rotation(-atan(tilt), 4, "X")
    mark.vertices = [tuple(frame @ Vector(v)) for v in mark.vertices]
    flower_beds(site, web)
    socket = site.part("升旗台 · 旗座", WHITE)
    socket.lathe([(.453, 1.642), (.452, 1.934), (.303, 2.564), (.225, 2.631)],
                 (AXIS, FORE, 0), 8 if web else 16)
    metal = site.part("升旗台 · 旗杆", "bridgeSteel")
    metal.lathe([(.132, 2.513), (.128, 3.14), (.071, 24.61), (.071, 25.682)],
                (AXIS, FORE, 0), 8 if web else 20)
    metal.lathe([(.081, 25.622), (.116, 25.72), (.073, 25.844), (.016, 25.869)],
                (AXIS, FORE, 0), 8)
    if not web:
        for s in SIDES:
            metal.cylinder(AXIS+s*.182, FORE, 3.451, 25.392, .014, 6)
        for z in (3.499, 25.363):
            metal.box((AXIS, FORE, z), (.435, .077, .091))
    flag(site, web)


def flag(site, web):
    # Keep the hoist straight while the free portion falls away from the pole.
    red = site.part("升旗台 · 国旗", "jhRed")
    stars = site.part("升旗台 · 五星", "plaqueGold")
    length = 2.864
    n = 8 if web else 30
    x0, z0 = AXIS+.044, 25.452
    rings = []
    for j in range(n+1):
        t = j/n
        q = max(0, 2*t-1)
        y = FORE+.298*q*sin(5.998*q)
        h = z0-q*(.295-.077*cos(5.29*q))
        rings.append([(x0+t*length, y+offset, h-drop)
                      for offset, drop in ((-.017, 0), (-.017, 2*length/3), (.017, 2*length/3), (.017, 0))])
    loft(red, rings)
    for u, v in ((5, 5), (10, 2), (12, 4), (12, 7), (10, 9)):
        start = pi/2 if u==5 else atan2(v-5, 5-u)
        r = length*(.1 if u==5 else 1/30)
        pts = []
        for j in range(10):
            angle = start+j*pi/5
            dist = r*(1 if j%2==0 else .382)
            pts.append((x0+length*u/30+dist*cos(angle), z0-length*v/30+dist*sin(angle)))
        upright(stars, 0, pts, FORE-.025, FORE+.025)


def build(web=False):
    site = Assembly("文华公书林")
    windows, screens = [], []
    grounds(site, web)
    reading_rooms(site, web, windows)
    stacks(site, web, windows)
    hall(site, web, windows, screens)
    paired_windows(web, windows, screens)
    portico(site, web)
    memorial(site, web)
    return site.finish()
