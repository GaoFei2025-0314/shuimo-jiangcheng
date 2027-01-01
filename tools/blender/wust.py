"""武汉科技大学黄家湖校区 · 沁湖体育馆

The main stair faces the outdoor courts (-Y, west-northwest).
WUST gives a height of 36.15 m and a maximum truss span of 74.5 m.
The three views, especially the south elevation, constrain the sweep of
the eaves and the eight bifurcated supports. Register the scanned long
side and the west stair, then correct the scan's excess width and restore
the oblique light well and transverse roof glazing. Lay out the arcs in
the coordinates of OSM 1365850230, then apply the photographed overhang
and the published span to put the entire study in metres. Secondary
elevations and member sections are photographic estimates.
"""
import bpy
from mathutils import Matrix

from gardens import Assembly, loft, rails, slab
from hankou_facades import Front, Repeat, panel, terrain
from tower import raised_inscription

REFERENCE = (157.746, .064, (7.137, -.844, -.243))
DIRECTION = (-.748, -1, .315)
BACKDROP = (.487, .526, .533, 1)
SUN = (.714, .874, -1)
DETAILS = (
    ("west", "西门 · 玻璃门厅与大台阶", (1.58, -57.622, 13.455), (.277, -1, .182), 72.048),
    ("fork", "南侧 · 树杈钢架与外廊", (39.511, -9.566, 15.344), (1, -.393, .128), 55.114),
    ("sail", "屋顶 · 风帆曲面与交叉采光带", (0, 4.628, 19.349), (.979, -.309, 1.075), 184.18),
)
SIDES = (-1, 1)
RADIUS = 41.986
PIER = 37.25
OUTER = 38.228
PITCH = 13.947
DECK = 4.895
SHOE = 5.629
SOFFIT = 2.096
LOW, HIGH = -54.292, 49.784
LEFT, RIGHT = -28.711, 25.445
SLOT = 7.977
SPAN = 32.78
METRES = 74.5 / (2*SPAN)
DOOR = 13.718
WEST, EAST = -49.131, 47.851


def axis(y):
    return -4.117 - .0938 * y


def height(x, y):
    # Independent longitudinal arcs at the perimeter and at the folds.
    # Their apexes are east of centre. The central valley is skew in plan.
    edge = 25.107 - .001669 * (y - 22.743) ** 2
    fold = 36.15 / METRES - .0753 - .002247 * (y - 13.461) ** 2
    a = axis(y)
    d = abs(x - a)
    if d < SLOT:
        return fold - 1.998 * (1 - (d / SLOT) ** 2)
    w = RADIUS - SLOT + (a if x < a else -a)
    return fold + (edge - fold) * ((d - SLOT) / w) ** .941


def sweep(x, v):
    """Two unequal concave gables, including their corner cantilevers."""
    y = v
    if v < -31.6:
        y -= 9.539 * (x / RADIUS) ** 2 * ((v + 31.6) / (LOW + 31.6)) ** 2
    elif v > 39.36:
        y += 14.059 * (x / RADIUS) ** 2 * ((v - 39.36) / (HIGH - 39.36)) ** 2
    return x, y, height(x, y)


def rows(stations, divisions):
    return [a + (b-a) * j / n
            for a, b, n in zip(stations, stations[1:], divisions)
            for j in range(n)] + [stations[-1]]


def shell(part, grid, low, high, base=None):
    """A watertight cambered slab with independently sampled rims."""
    m, n = len(grid), len(grid[0])
    k = m*n
    points = [(x, y, z+high) for row in grid for x, y, z in row]
    points.extend((x, y, base if base is not None else z+low) for row in grid for x, y, z in row)
    faces = []
    for i in range(m-1):
        for j in range(n-1):
            a = i*n+j
            faces.append((a, a+1, a+n+1, a+n))
            faces.append((k+a, k+a+n, k+a+n+1, k+a+1))
    rim = [*range(n-1), *range(n-1,k-n,n), *range(k-1,k-n,-1), *range(k-n, 0, -n)]
    for a, b in zip(rim, rim[1:]+rim[:1]):
        faces.append((a, k+a, k+b, b))
    part.solid(points, faces)


def track(part, path, width, z, depth):
    for a, b in zip(path, path[1:]):
        part.beam((*a[:2], a[2]+z), (*b[:2], b[2]+z), width, depth)


def roof(site, web):
    sail = site.part("双曲翼面 · 金属屋面", "tvWhite")
    sail.smooth_angle = 19
    panes = site.part("斜交天窗 · 玻璃", "tvGlass")
    panes.smooth_angle = 14
    edge = site.part("双曲翼面 · 滴水边", "granite")
    white = site.part("斜交天窗 · 白色骨架", "tvWhite")
    cross = site.part("斜交天窗 · 细框", "bridgeSteel")
    # Common stations prevent the glazing from bridging over a change of slope.
    columns = (1, 2, 3, 1, 2, 2, 1, 4, 2, 1) if web else (2, 5, 9, 1, 5, 5, 1, 11, 6, 2)
    levels = (1, 1, 3, 3, 3, 1, 6, 1, 1, 1) if web else (2, 2, 7, 9, 9, 3, 12, 2, 2, 2)
    stations = (LOW, -50.452, -47.715, -31.603, -6.238, 12.004, 17.321, 39.353, 43.496, 46.962, HIGH)
    across = [sum(columns[:i]) for i in range(len(columns)+1)]
    along = [sum(levels[:i]) for i in range(len(levels)+1)]
    grid = []
    for v in rows(stations, levels):
        c = axis(v)
        turn = (-RADIUS, -39.347, LEFT, c-SLOT, c-SLOT+.542, c, c+SLOT-.542,
                c+SLOT, RIGHT, 39.347, RADIUS)
        grid.append([sweep(x, v) for x in rows(turn, columns)])
    shell(sail, grid, -SOFFIT, 0)
    for a, b, l, r in ((2, 6, 4, 6), (6, 7, 2, 8), (7, 8, 4, 6)):
        band = [row[across[l]:across[r]+1] for row in grid[along[a]:along[b]+1]]
        shell(panes, band, -.139, .048)
        if not web:
            # The white ribs carry every transverse rail of the wide middle
            # band and both longitudinal edges of the narrow skylight.
            if l == 4:
                for row in (band[:-1] if b == 6 else band[1:]):
                    track(cross, row, .137, .063, .081)
            for i, col in enumerate(zip(*band), across[l]):
                if i not in (across[4], across[6]):
                    track(cross, col, .123, .062, .076)
    for j in (across[4], across[6]):
        track(white, [r[j] for r in grid[along[2]:along[8]+1]], .284, .029, .141)
    for i in range(along[6], along[7]+1):
        track(white, grid[i][across[2]:across[8]+1], .399, .042, .136)
    if web:
        for i in range(along[2], along[6], 2):
            track(cross, grid[i][across[4]:across[6]+1], .195, .034, .128)
    for j in (across[1], across[9]):
        track(edge, [r[j] for r in grid[along[1]:along[-2]+1]], .381, .055, .183)
    for i in (along[1], along[-2]):
        track(edge, grid[i][across[1]:across[9]+1], .396, .066, .197)
    if not web:
        for i in range(1, len(grid)-1):
            if i % 2 == 0:
                continue
            for a, b in ((across[1], across[2]), (across[8], across[9])):
                track(edge, grid[i][a:b+1], .046, .006, .039)
        for j in range(across[1]+1, across[9], 2):
            if across[3] <= j <= across[7]:
                continue
            path = [r[j] for r in grid[along[1]:along[6]+1]]
            track(edge, path, .057, .011, .039)


def frames(site, web):
    steel = site.part("树杈钢架 · 外侧大斜撑", "tvWhite")
    lower = site.part("树杈钢架 · 内收拱肩", "tvWhite")
    ribs = site.part("树杈钢架 · 斜连杆", "paleGranite")
    cap = site.part("树杈钢架 · 箱式支座", "tvWhite")
    shell_x = 41.109
    recess = 34.138
    half = PITCH/2
    for side in SIDES:
        x = side * PIER
        # Eight pairs. The lower arches fold into the gallery while the
        # larger branches lean outwards to receive the overhanging roof.
        for index in range(8):
            y = (index - 3.5) * PITCH
            top = height(side*shell_x, y) - SOFFIT + .374
            mid = SHOE + .402 * (top - SHOE)
            knee = top - (top - SHOE) * .302

            def arch(part, dx, crest, inner, outer_run, inner_run, head, width, bottom):
                profile = [(-outer_run, bottom), (-inner_run, bottom), (0, inner),
                           (inner_run, bottom), (outer_run, bottom),
                           (head, crest), (-head, crest)]
                rings = []
                for u in (-width/2, width/2):
                    rings.append([(side * (PIER + dx * (z-bottom)/(crest-bottom)) + u, y+t, z)
                                  for t, z in profile])
                loft(part, rings)

            arch(steel, shell_x - PIER, top, knee, half-.135, half-1.631, .685, 1.106, SHOE-.098)
            arch(lower, recess - PIER, mid, mid-1.115, half-1.189, half-2.339, .236, .982, SHOE-.145)
            for direction in SIDES:
                for j in range(1, 4 if web else 7):
                    t = j / (3.33 if web else 6.32)
                    z0 = SHOE + (mid - SHOE) * t
                    z1 = SHOE + (knee - SHOE) * t
                    u0 = side * (PIER + (recess-PIER) * t)
                    u1 = side * (PIER + (shell_x-PIER) * (z1-SHOE)/(top-SHOE))
                    y0 = y + direction * ((half-1.295) * (1-t) + .216*t)
                    y1 = y + direction * (half-1.512) * (1-t)
                    ribs.beam((u0, y0, z0-.225), (u1, y1, z1+.233), .198 if web else .153)
        for j in range(9):
            y = (j-4)*PITCH
            slab(cap, x, y, 1.903, 4.357, DECK-.094, SHOE+.112)
        for end in SIDES:
            y = end * 61.172
            steel.beam((x, end * PITCH*4, SHOE-.144),
                       (side*40.924, y, height(side*40.924, y) - SOFFIT+.301), 1.179, 1.478)


def rim(x, end):
    # Recess the west and east bleachers into the slab. The front of the
    # terrace still projects beyond the glass doors and bends by the stair.
    return end * ((50.125 if end<0 else 47.481) + (8.717 if end<0 else 10.697) * (x/OUTER)**2)


def panel_face(part, face, a, b, z, za, zb, out):
    part.solid([face.point(u,h,out) for u,h in ((a,z), (b,z), (b,zb), (a,za))],
               [(0,1,2,3)])


def platform(site, web):
    wall = site.part("看台层 · 白色挑台", "tvWhite")
    paving = site.part("看台层 · 外廊地砖", "paleGranite")
    pack = site.part("看台层 · 柱帽", "granite")
    rail = site.part("看台层 · 栏杆", "tvSteel")
    center = site.part("首层 · 门厅", "tvGlass")
    frame = site.part("首层 · 落地窗", "bridgeSteel")
    front = [(OUTER*i/12, rim(OUTER*i/12, -1)) for i in range(-12,13)]
    rear = [(OUTER*i/12, rim(OUTER*i/12, 1)) for i in range(12,-13,-1)]
    wall.prism(front + rear, 3.436, DECK-.116)
    paving.prism(front + rear, DECK-.116, DECK)
    for side in SIDES:
        for i in range(-8, 9):
            y = PITCH*i/2
            x = side*PIER
            wall.cylinder(x, y, .022, 3.49, .636 if i % 2 else .743, 8 if web else 24)
            if not web:
                slab(pack, x, y, 1.714, 1.734, 3.285, 3.454)
                slab(wall, side*33.417, y, 8.537, .603, 3.162, 3.55)
        for y in (-53.822, 52.044):
            wall.cylinder(side*25.137, y, .018, 3.482, .651, 8 if web else 20)
        for a, b in ((-58.161, 18.628), (24.186, 57.14)):
            x = side*37.949
            if web:
                slab(rail, x, (a+b)/2, .098, b-a, DECK-.033, SHOE-.047)
            else:
                rails(rail, [(x, a, DECK-.023), (x, b, DECK-.023)],
                      pitch=1.348, height=.928, width=.074, levels=(.322, .974))
    for path in (front[:9], front[16:], rear):
        if web:
            for a, b in zip(path[::2], path[2::2]):
                rail.beam((*a, DECK+.389), (*b, DECK+.389), .105, .866)
        else:
            rails(rail, [(x, y, DECK-.024) for x,y in path], height=.898,
                  pitch=1.309, width=.074, levels=(.301, .97))
    footprint = [(-30.287, -47.382), (30.287, -47.382), (30.287, 44.562), (-30.287, 44.562)]
    center.prism(footprint, .034, 3.461)
    terrain("沁湖体育馆 · 室内地坪", [(x*1.002, y*1.002) for x, y in footprint])
    for a, b in zip(footprint, footprint[1:]+footprint[:1]):
        edge = Front(a, b)
        divisions = round(edge.width / (4.146 if web else 1.724))
        for j in range(divisions + 1):
            u = edge.width * j / divisions
            if web:
                panel_face(frame, edge, u-.066, u+.066, .094, 3.464, 3.464, .132)
            else:
                edge.box(frame, u, 1.779, .096, .201, 3.417, .067)
                if j % 4 == 0:
                    edge.box(wall, u, 1.761, .568, .631, 3.421, .238)
        edge.box(frame, edge.width/2, 2.671, edge.width-.081, .185, .104, .06)
        if not web:
            edge.box(pack, edge.width/2, .137, edge.width-.079, .194, .228, .063)


def frame_unit(web, louver=False):
    unit = Repeat("看台侧窗" if louver else "环廊门窗")
    back = unit.part("玻璃", "jhWindow" if louver else "tvGlass")
    metal = unit.part("窗框", "bridgeSteel")
    red = unit.part("遮阳百叶", "wtBrick")
    panel(back, 0, 1.632, 5.416, 3.286, .17, .096, web)
    for u in (-1.351, 0, 1.351):
        panel(metal, u, 1.645, .093, 3.266, .099, .184, web)
    panel(metal, 0, 2.375, 5.468, .111, .11, .178, web)
    if not web:
        for u in (-2.677, 2.677):
            panel(metal, u, 1.616, .111, 3.274, .141, .186, False)
        for z in (.1, 1.742, 3.186):
            panel(metal, 0, z, 5.461, .077, .118, .176, False)
    if louver:
        count = 3 if web else 5
        for i in range(count):
            z = .465 + 2.35*i/(count-1)
            panel(red, 0, z, 5.688, .149, .417, .485, web)
    return unit


def fascia(part, face, a, b, z, za, zb, depth, out, web):
    """Profile of a rising metal panel between a flat lintel and the roof."""
    if min(za, zb) <= z:
        return
    if web:
        panel_face(part, face, a, b, z, za, zb, out)
        return
    loft(part, [[face.point(x, h, u) for x,h in ((a,z), (b,z), (b,zb), (a,za))]
                for u in (out-depth, out)])


def auditorium(site, web):
    pane = site.part("二层 · 玻璃幕墙", "tvGlass")
    trim = site.part("二层 · 幕墙竖梃", "tvSteel")
    wall = site.part("二层 · 铁矿石色金属板", "wtBrick")
    edge = site.part("二层 · 折边", "wtTrim")
    post = site.part("二层 · 立柱压线", "paleGranite")
    xs = rows((-SPAN, -DOOR, DOOR, SPAN), (2, 4, 2) if web else (3, 6, 3))
    ys = rows((WEST, EAST), (7 if web else 14,))
    shell(pane, [[(x, y, height(x, y)) for x in xs] for y in ys],
          0, -SOFFIT+.459, base=DECK-.051)
    door = frame_unit(web)
    screen = frame_unit(web, True)
    # Continuous glazed entrance in the middle of both gable walls.
    # The mineral-red bays wrap around the corners onto the long sides.
    for side in SIDES:
        front = WEST if side < 0 else EAST
        f = Front((side*DOOR, front), (-side*DOOR, front))
        for i in range(21):
            u = f.width * i/20
            h = height(f.point(u, 0)[0], front) - SOFFIT + .089
            if web:
                panel_face(trim, f, u-.066, u+.066, DECK, h, h, .151)
            else:
                f.box(trim, u, (DECK+h)/2, .089, .198, h-DECK, .052)
        for z in (8.857, 12.794, 16.879) if side < 0 else (8.857, 12.794, 16.879, 20.759, 24.473):
            f.box(trim, DOOR, z, DOOR*2-.086, .182, .144, .061)
            if not web:
                for h in (-1.958, -.924):
                    f.box(trim, DOOR, z+h, DOOR*2-.089, .118, .062, .041)
        doors(site, web, f, side)
        for start, end, count in (((side*SPAN, front), (side*DOOR, front), 3),
                                  ((-side*DOOR, front), (-side*SPAN, front), 3),
                                  ((side*SPAN, EAST if side<0 else WEST),
                                   (side*SPAN, WEST if side<0 else EAST), 14)):
            bay = Front(start, end)
            w = bay.width/count
            def head(u):
                return height(*bay.point(u, 0, .23)[:2]) - SOFFIT + .161
            for j in range(count+1):
                u = j*w
                z = head(u)
                bay.box(wall, u, (DECK+z)/2, .994, .998, z-DECK+.056, .427)
                if not web:
                    bay.box(edge, u, (DECK+z)/2, .794, .233, z-DECK-.123, .928)
                    bay.box(post, u, z-1.146, .119, .154, 1.723, 1.038)
            for j in range(count):
                a, b, mid = j*w, (j+1)*w, (j+.5)*w
                top = min(head(a), head(b))
                z = DECK + .036
                row = 0
                while z + 3.773 < top and row < 4:
                    unit = door if row == 0 else screen
                    unit.poses.append(bay.place(mid, z, .0, (w/6.72, 1, 1)))
                    if web:
                        panel_face(wall, bay, a+.345, b-.345, z+3.241, z+3.981, z+3.981, .581)
                    else:
                        bay.box(wall, mid, z+3.611, w-.689, .647, .741, .262)
                        bay.box(edge, mid, z+3.72, w-.842, .086, .219, .587)
                    z += 3.963
                    row += 1
                fascia(wall, bay, a+.314, b-.314, z-.088,
                       head(a+.314), head(b-.314), .491, .319, web)
                if not web and min(head(a),head(b)) - z > .603:
                    for k in range(1, 13):
                        u = a + .489 + (w-.978)*k/13
                        h = head(u) - .091
                        bay.box(edge, u, (z+h)/2, .101, .239, h-z, .387)
    door.link()
    screen.link()


def doors(site, web, front, side):
    name = site.part("门厅 · 沁湖体育馆", "tvRed")
    frames = site.part("门厅 · 洞口", "deepGlass")
    paneling = site.part("门厅 · 门扇", "tvSteel")
    trim = site.part("门厅 · 细框", "paleGranite")
    for j in (-1, 0, 1):
        u = DOOR + 8.106*j
        front.box(frames, u, DECK+1.685, 5.724, .354, 3.397, .164)
        front.box(trim, u, DECK+3.414, 5.941, 1.134 if not j else .641, .133, .396)
        for i in (-1.5, -.5, .5, 1.5):
            a = u + 1.357*i
            front.box(paneling, a, DECK+1.413, 1.248, .16, 2.837, .389)
            if not web:
                front.box(trim, a, DECK+2.556, 1.269, .107, .075, .488)
                front.box(trim, a+.438, DECK+1.085, .083, .133, .854, .501)
    raised_inscription(name, "沁湖体育馆"[::-1], 0 if side < 0 else 2,
                       (WEST if side < 0 else -EAST) - .107, 15.011 if side < 0 else 20.344,
                       2.722, .002326, .149, face_only=web)


def stairs(site, web):
    white = site.part("西阶 · 折板", "tvWhite")
    ground = site.part("西阶 · 石材踏步", "paleGranite")
    strip = site.part("西阶 · 踏步前缘", "bridgeSteel")
    rail = site.part("西阶 · 扶手", "tvSteel")
    red = site.part("侧廊 · 疏散梯", "wtBrick")
    count = 5 if web else 12
    foot = -73.412
    for k in range(3):
        z0, z1 = .053 + k*(DECK-.053)/3, .053 + (k+1)*(DECK-.053)/3
        y = foot + k*6.873
        run = 5.693
        for j in range(count):
            z = z0 + (z1-z0)*(j+1)/count
            v = y + run*j/count
            slab(ground, 0, v + run/count/2, 21.739, run/count+.017, max(.018, z-.684), z)
            if not web:
                slab(strip, 0, v+.047, 21.708, .109, z-.034, z+.009)
        slab(white, 0, y+6.264, 21.801, 1.321, z1-.754, z1+.016)
        for sign in SIDES:
            x = sign*10.886
            if k:
                white.beam((x,y,z0+.019), (x,y+run,z1+.018), .297, .771)
            else:
                white.beam((x,y,z0+.199), (x,y+run,z1+.212), .297, .459)
            slab(white, x, y+6.279, .298, 1.276, z1-.358, z1+.401)
            if not web:
                rails(rail, [(x,y,z0+.312), (x,y+run,z1+.327), (x,y+6.918,z1+.338)],
                      height=.617, pitch=1.252, width=.081, levels=(.921,))
        for x in (-8.55, 0, 8.55):
            white.cylinder(x, y+6.134, .041, z1-.301, .311, 8 if web else 18)
        if k == 0:
            slab(white, 0, y+3.782, 21.626, 2.801, .032, .941)
    slab(ground, 0, -51.035, 21.922, 3.796, DECK-.842, DECK+.033)
    for sign in SIDES:
        for y in (-54.66, -51.379):
            white.cylinder(9.436*sign, y, .036, DECK-.491, .356, 8 if web else 18)
        # A dog-leg stair in each long elevation, under the smaller arch.
        for leg in range(2):
            steps = 5 if web else 17
            x = sign * (40.863 - 1.913*leg)
            for i in range(steps):
                y = 17.612 + (i+.5)*5.537/steps
                z = .048 + (leg+(i+1)/steps) * (DECK-.048)/2
                if leg:
                    y = 41.422-y
                slab(ground, x, y, 1.965, 5.537/steps+.009, max(.019,z-.39), z)
        slab(red, sign*39.873, 23.827, 4.201, 1.731, 1.995, 2.488)
        slab(red, sign*39.865, 24.643, 4.225, .33, .02, 5.967)
        slab(red, sign*38.886, 18.573, 2.509, 1.648, 4.572, 4.901)
        red.beam((sign*41.789, 17.583, .417), (sign*41.789, 23.412, 2.897), .191, .923)
        red.beam((sign*39.941, 18.091, 5.184), (sign*39.941, 23.587, 2.864), .197, 1.067)
        if not web:
            rails(rail, [(sign*41.829, 17.584, .784), (sign*41.829, 23.412, 3.285)],
                  height=.475, width=.076, levels=(.948,))
            rails(rail, [(sign*39.908, 18.113, 5.614), (sign*39.908, 23.628, 3.348)],
                  height=.486, width=.082, levels=(.937,))


def build(web=False):
    existing = set(bpy.context.scene.objects)
    site = Assembly("武汉科技大学黄家湖校区 · 沁湖体育馆")
    platform(site, web)
    stairs(site, web)
    auditorium(site, web)
    frames(site, web)
    roof(site, web)
    site.finish()
    bpy.context.view_layer.update()
    transform = Matrix.Scale(METRES, 4)
    for ob in bpy.context.scene.objects:
        if ob not in existing:
            ob.matrix_world = transform @ ob.matrix_world
