"""武汉体育学院体育馆 · 东湖校区远志路，主馆与南北附馆。

OSM 1491133108, 1491690120 and 1491690121 locate the three halls.
The published 66 m span and 23 m indoor height describe the sports floor,
not the extent of the roof. The exterior sphere, abutments and entrance
profile are estimates from the four photographs and the Tripo study.
Doors on the track side and the connections below the glass are inferred.
"""

from math import asin, cos, pi, sin, sqrt, tau

from mathutils import Vector

from courtyard import casements, opening, repeat
from gardens import Assembly, loft, slab
from industrial import lettering, ribbon, shell
from mesh import Part, placement
from park_paifang import guardians
from tower import raised_inscription, upright


# The scan omits both side halls. Fit its four splayed feet and the crown.
REFERENCE = (87.732, 179.87, (1.617, -.073, -.909))
DIRECTION = (-.629, -1, .473)
SUN = (.634, .753, -1)
BACKDROP = (.642, .656, .623, 1)
EXPOSURE = -.227
DETAILS = (
    ("entry", "三联拱门与斜撑玻璃", (0, -34.77, 7.464), (-.108, -1, .111), 38.2),
    ("bearing", "三角支座与网壳", (-34.147, -34.138, 5.243), (-1, -.84, .15), 28.904),
    ("court", "北附馆 · 排球馆", (-54.706, -28.086, 4.98), (-.361, -1, .148), 25.801),
)
SIDES = (-1, 1)
APEX = 27.717
RADIUS = 77.877
EDGE = 38.765
CLIP = EDGE + 31.773
FOOT = 40.652
FRONT = -35.119
ANNEXES = ((-54.706, -29.212), (53.209, -28.922))
WHITE = "enamelWhite"
GLASS = "tvGlass"
TRIM = "qcSlate"
SAND = "jhGranite"
RED = "chuLacquer"


def height(x, y):
    return APEX-RADIUS+sqrt(RADIUS**2-x*x-y*y)


def trim(points):
    """Clip a triangular roof panel to the four eaves and four diagonal bearings."""
    for nx, ny, limit in ((1, 0, EDGE), (0, 1, EDGE), (-1, 0, EDGE), (0, -1, EDGE),
                          (1, 1, CLIP), (-1, 1, CLIP), (1, -1, CLIP), (-1, -1, CLIP)):
        if not points:
            break
        result = []
        for (x, y), (u, v) in zip(points, points[1:]+points[:1]):
            start, end = nx*x+ny*y-limit, nx*u+ny*v-limit
            if start<=0:
                result.append((x, y))
            if start*end<0:
                t = start/(start-end)
                result.append((x+t*(u-x), y+t*(v-y)))
        points = result
    return points


def shell_panels(count):
    """Eight radial fans with a shared node at every intersection and a closed perimeter."""
    vertices, indices, faces = [], {}, []
    limit = asin(50.695/RADIUS)
    def node(x, y):
        key = round(x, 6), round(y, 6)
        if key not in indices:
            indices[key] = len(vertices)
            vertices.append((x, y, height(x, y)))
        return indices[key]
    def panel(points):
        face = tuple(node(x, y) for x, y in trim(points))
        if len(face)>=3:
            faces.append(face)
    for sector in range(8):
        inner = [(0, 0)]
        for i in range(1, count+1):
            radius = RADIUS*sin(limit*i/count)
            angles = ((sector+j/i)*pi/4 for j in range(i+1))
            outer = [(radius*cos(a), radius*sin(a)) for a in angles]
            for j in range(i):
                panel([inner[j], outer[j], outer[j+1]])
                if j<i-1:
                    panel([inner[j], outer[j+1], inner[j+1]])
            inner = outer
    edges = {}
    for face in faces:
        for a, b in zip(face, face[1:]+face[:1]):
            reverse = (b, a)
            if reverse in edges:
                edges[reverse] = False
            else:
                edges[a, b] = True
    return vertices, faces, edges


def vents(web):
    """The four large triangular insets point down the slope from the crown."""
    panel = Part("武体体育馆 / 主馆 · 三角天窗", "granite")
    def inset(x, y, half, reach, n):
        def point(i, j):
            u = x+half*(2*i+j-n)/n
            v = y+reach*j/n
            return Vector((u, v, height(u, v)))
        def face(a, b, c):
            middle = (a+b+c)/3
            p = [v.lerp(middle, .022) for v in (a, b, c)]
            loft(panel, [[(u, v, z+dz) for u, v, z in p] for dz in (-.193, .053)])
        for j in range(n):
            for i in range(n-j):
                a, b, c = point(i, j), point(i+1, j), point(i, j+1)
                face(a, b, c)
                if i+j<n-1:
                    face(b, point(i+1, j+1), c)
    inset(0, 12.568, 4.527, 6.151, 2 if web else 4)
    if not web:
        inset(0, 4.371, 1.399, 2.116, 2)
    panel.instance([placement((0, 0, 0), i*pi/2) for i in range(4)])


def dome(site, web):
    nodes, panels, edges = shell_panels(9 if web else 18)
    roof = site.part("主馆 · 银色网壳", "tvWhite")
    vents(web)
    offset = len(nodes)
    skin = list(panels)
    for face in panels:
        skin.append(tuple(v+offset for v in reversed(face)))
    for (a, b), rim in edges.items():
        if rim:
            skin.append((a, a+offset, b+offset, b))
    roof.solid(nodes+[(x, y, z-.664) for x, y, z in nodes], skin)
    if web:
        return
    gasket = site.part("主馆 · 板缝", "granite")
    edge = site.part("主馆 · 檐口包边", "bridgeSteel")
    for (a, b), rim in edges.items():
        p, q = Vector(nodes[a]), Vector(nodes[b])
        if rim:
            dz = Vector((0, 0, .544))
            edge.beam(p-dz, q-dz, .073, .113)
        else:
            gasket.beam(p, q, .037, .055)
    washer = Part("主馆 · 节点压盖", "bridgeSteel")
    washer.lathe([(.117, -.124), (.117, .032), (.086, .071)], sides=10)
    washer.instance([placement(p) for p in nodes if max(abs(p[0]), abs(p[1]))<EDGE-.24
                     and abs(p[0])+abs(p[1])<CLIP-.216])


def bearings(web):
    """Folded corner buttress with a fork bearing on the diagonal eave."""
    kit = Assembly("角部支座")
    fork = kit.part("斜面", "tvWhite")
    sides = kit.part("折边", "paleGranite")
    r = FOOT*sqrt(2)
    half = (2*EDGE-CLIP)/sqrt(2)
    h = height(EDGE, CLIP-EDGE)
    slope = (r-CLIP/sqrt(2))/h

    def front(z):
        return z*slope-r

    contour = [(-.033, .016), (.033, .016), (half, h+.15), (half*.526, h+.15),
               (.638, h-1.994), (.38, h-2.131), (0, h-2.187), (-.38, h-2.131),
               (-.638, h-1.994), (-half*.526, h+.15), (-half, h+.15)]
    upright(fork, 0, contour, 0, 1.29)
    fork.vertices = [(x, y+front(z), z) for x, y, z in fork.vertices]
    knee = h-2.247
    rows = []
    for z, a, b in ((.017, 3.52, 3.66), (knee, half*.735, .337)):
        v = front(z)
        rows.append([(0, v+.197, z), (a, v+b, z), (a, v+b+1.082, z),
                     (-a, v+b+1.082, z), (-a, v+b, z)])
    loft(sides, rows)
    # The sides of the folded wedge are twisted. Give them explicit creases.
    sides.faces = [(f[0], f[j], f[j+1]) for f in sides.faces for j in range(1, len(f)-1)]
    if not web:
        reveals = kit.part("分缝", "granite")
        for i in range(1, 7):
            z = i*h/7
            w = half*z/(h+.15)
            inside = 0 if z<=knee else .638+(z-h+1.994)*(half*.526-.638)/2.144
            edges = [(-w, w)] if inside == 0 else [(-w, -inside), (inside, w)]
            for a, b in edges:
                reveals.beam((a, front(z)+.002, z), (b, front(z)+.002, z), .021)
    repeat(kit, [placement((0, 0, 0), i*pi/2+pi/4) for i in range(4)])


def curtain(site, web):
    """Fan out each mullion from the concourse up to the curved underside."""
    glass = site.part("主馆 · 斜玻璃", GLASS)
    frames = Assembly("主馆 · 幕墙")
    steel = frames.part("放射撑", "bridgeSteel")
    body = site.part("主馆 · 墙裙", SAND)
    cornice = site.part("主馆 · 青灰压檐", TRIM)
    n = 25

    def chamfer(a, b):
        return [(-b, -a), (b, -a), (a, -b), (a, b), (b, a), (-b, a), (-a, b), (-a, -b)]

    body.prism(chamfer(32.747, 25.812), .016, 4.634)
    cornice.prism(chamfer(32.994, 26.017), 4.279, 4.728)
    cornice.prism(chamfer(32.815, 25.966), .021, .742)
    ribs = []
    for i in range(n+1):
        t = 2*i/n-1
        x = t*31.79
        start = Vector((t*24.817, -30.941 if abs(t)<.641 else -32.758, 4.507))
        end = Vector((x, -35.896, height(x, 35.896)-.199))
        ribs.append((start, end))
        steel.beam(start, end, .218, .481)

    if not web:
        sash = frames.part("玻璃拼缝", "deepGlass")
        vents = frames.part("上悬气窗", "bridgeSteel")
        for j, ((a, b), (c, d)) in enumerate(zip(ribs, ribs[1:])):
            sash.beam((a+c)/2, (b+d)/2, .057, .103)
            for k in range(1, 10):
                sash.beam(a.lerp(b, k/10), c.lerp(d, k/10), .056, .057)
            if j%2 and 4<j<n-4:
                low = a.lerp(c, .507)
                high = b.lerp(d, .507)
                sill = low.lerp(high, .701) - Vector((0, .153, 0))
                head = low.lerp(high, .803) - Vector((0, .04, 0))
                # The raised steel sash ends inside the two glass edges.
                inset = (head-sill).normalized() * .018
                vents.beam(sill+inset, head-inset, 1.187, .122)
                sash.beam(sill, head, 1.278, .092)

    points = []
    for side in range(4):
        for a, b in ribs:
            for p in (a, b):
                x, y = ((p.x, p.y), (-p.y, p.x), (-p.x, -p.y), (p.y, -p.x))[side]
                points.append((x, y, p.z))
    count = len(points)
    points.extend([(0, 0, 4.507), (0, 0, APEX-.343)])
    faces = []
    for i in range(0, count, 2):
        j = (i+2)%count
        faces.extend([(i, j, j+1), (i, j+1, i+1), (i, count, j), (i+1, j+1, count+1)])
    glass.solid(points, faces)
    repeat(frames, [placement((0, 0, 0), i*pi/2) for i in range(4)])


def podium(site, web, windows):
    jamb = site.part("主馆 · 侧门", "wtSash")
    grate = site.part("主馆 · 格栅门", "deepGlass")
    shade = site.part("主馆 · 出口雨篷", "tvSteel")
    for i in (1, 2, 3):
        angle = i*pi/2
        for j in range(-6, 7):
            x = j*3.867
            def at(normal, z):
                return (x*cos(angle)-normal*sin(angle), x*sin(angle)+normal*cos(angle), z)
            if j in (-4, 0, 4):
                jamb.box(at(-32.846, 1.951), (3.771, .319, 3.864), angle)
                grate.box(at(-32.986, 1.891), (3.283, .212, 3.668), angle)
                shade.box(at(-33.425, 3.912), (4.245, 2.463, .274), angle)
                if not web:
                    for u in (-1.009, 0, 1.009):
                        px, py, pz = at(-33.101, 1.852)
                        jamb.box((px+u*cos(angle), py+u*sin(angle), pz), (.083, .123, 3.576), angle)
            else:
                windows.append(opening(*at(-32.747, 2.594), 2.687, 1.962, angle))

    for sign in SIDES:
        # Low shoulders of the portal turn back to the main curtain wall.
        x = sign*19.003
        slab(site.part("主馆 · 两厢", SAND), x, -33.527, 6.936, 3.019, .022, 4.737)
        slab(jamb, x, -33.573, 7.041, 3.167, 3.831, 4.796)
        slab(jamb, x, -33.578, 7.05, 3.191, .864, 1.193)
        windows.append(opening(x-sign*1.246, -35.0365, 2.379, 2.246, 2.134))
        windows.append(opening(x+sign*1.284, -35.0365, 2.379, 2.218, 2.134))
        windows.append(opening(sign*24.012, -32.747, 2.426, 2.394, 1.79))


def vault(web, x, span, spring, rise, outset=0):
    """The door opening and all returns share the same sampled segmental arch."""
    n = 8 if web else 28
    path = [(x-span-outset, .031)]
    for i in range(n+1):
        a = pi*i/n
        path.append((x-(span+outset)*cos(a), spring+(rise+outset)*sin(a)))
    return path+[(x+span+outset, .031)]


def lattice(site, x, y, w, spring, rise, bottom):
    grille = site.part("门扇 · 回纹", RED)
    count = round(2*w/.893)
    pitch = (2*w-.11)/count
    def cap(u):
        return spring+rise*sqrt(max(0, 1-(u/w)**2))-.041

    for i in range(count+1):
        u = (i-count/2)*pitch
        if cap(u)>bottom:
            slab(grille, x+u, y, .058, .073, bottom, cap(u))
    for j in range(6):
        z = bottom+j*.726+.143
        if z>spring+rise-.083:
            break
        extent = w*sqrt(1-(max(0, z-spring)/rise)**2)
        slab(grille, x, y, 2*extent, .087, z-.032, z+.032)
        for i in range(1, count):
            u = (i-count/2)*pitch
            if z+.237>=cap(abs(u)+.216):
                continue
            for s in SIDES:
                slab(grille, x+u+s*.206, y, .044, .062, z-.214, z+.214)
                slab(grille, x+u, y, .419, .066, z+s*.214-.021, z+s*.214+.021)


def doors(site, web, pos, y, annexe):
    x, w, spring, rise = pos
    stone = site.part("门扇 · 踏步", "paleGranite")
    post = site.part("门扇 · 圆柱", RED)
    leaf = site.part("门扇 · 框料", "qcRed")
    beam = site.part("门扇 · 梁枋", WHITE)
    dark = site.part("门扇 · 斗拱", "qcScreen")
    glazing = site.part("门扇 · 玻璃", "deepGlass")
    q = y+1.798
    base = .326 if not annexe else .256
    cap = spring-.584
    outline = vault(web, *pos, .056)
    upright(glazing, 0, outline, q, q+.721)
    slab(stone, x, q-.436, 2*w+.097, 1.547, .029, base)
    slab(stone, x, y+.292, 2*w+.121, .729, .026, base*.569)
    for i in range(7):
        u = x+2*w*(i/6-.5)
        slab(leaf, u, q-.025, .074, .149, base-.038, cap)
    slab(beam, x, q-.022, 2*w+.137, .331, cap-1.123, cap+.02)
    slab(post, x, q-.032, 2*w+.13, .186, cap-1.221, cap-1.094)
    slab(leaf, x, q-.024, 2*w+.076, .212, 2.633, 2.724)
    if annexe:
        slab(leaf, x, q-.025, 2*w+.082, .084, base-.012, 1.237)
    for s in SIDES:
        u = x+w*.494*s
        post.cylinder(u, q-.264, base-.047, cap+.077, .208, 8 if web else 18)
        if not web:
            post.lathe([(.267, base-.026), (.256, base+.126), (.224, base+.204)], (u, q-.264, 0))
            for dx in (-.114, .114):
                p = x+s*w/3+dx
                dark.box((p, q-.138, 1.379), (.053, .141, .563))
                for z in (1.123, 1.616):
                    dark.box((p, q-.056, z), (.067, .142, .061))
    if web:
        return
    lattice(site, x, q-.024, w, spring, rise, cap-.023)
    for i in range(-4, 5):
        px = x+w*i/4.597
        slab(dark, px, q-.269, .584, .306, cap-.151, cap-.047)
        for s in SIDES:
            dark.beam((px, q-.274, cap-.097), (px+s*.294, q-.274, cap-.335), .125, .135)
        slab(dark, px, q-.245, .158, .314, cap-.307, cap-.124)
    if annexe:
        for i in range(6):
            u = x+2*w*((i+.5)/6-.5)
            for j in range(3):
                px = u+(j-1)*.333
                slab(post, px, q-.043, .055, .081, 1.168, 2.697)
        for i in range(6):
            z = 1.312+i*.242
            slab(post, x, q-.047, 2*w, .076, z, z+.059)


def gateway(site, web, x, y, *, annexe=False):
    # The main entrance has three true arched holes in one outer wall.
    label = "附馆" if annexe else "主馆"
    facade = site.part(label+" · 黄墙", "ochre")
    plaster = site.part(label+" · 抹面", WHITE)
    border = site.part(label+" · 青砖券", TRIM)
    if annexe:
        positions = [(x, 4.198, 4.374, 3.369)]
        half, z, run, rise = 9.314, 9.866, 5.762, 1.874
        step = [(9.314, 4.193), (8.327, 4.887), (7.551, 6.155), (7.551, 7.004),
                (6.424, 7.004), (6.424, 7.587), (6.156, 7.587), (6.156, 7.886)]
    else:
        positions = [(-8.851, 3.551, 4.937, 2.697), (0, 4.303, 5.631, 3.238),
                     (8.851, 3.551, 4.937, 2.697)]
        half, z, run, rise = 16, 11.274, 12.811, 3.607
        step = [(16, 4.786), (15.498, 4.786), (15.498, 5.162), (14.623, 6.216),
                (14.623, 6.72), (13.196, 6.72), (13.196, 7.318), (12.991, 7.318)]
    n = 12 if web else 48
    crown = [(x-u, h) for u, h in step]
    for i in range(n+1):
        t = i*2/n-1
        crown.append((x+run*t, z-rise*(.851*t*t+.149*t**4)))
    crown.extend((x+u, h) for u, h in reversed(step))
    wall = [(x-half, .031)]
    for p in positions:
        wall.extend(vault(web, *p, .387))
        inner = vault(web, *p)
        outer = vault(web, *p, .441)
        upright(plaster, 0, outer+inner[::-1], y-.085, y+2.149)
        upright(border, 0, vault(web, *p, .34)+vault(web, *p, .067)[::-1], y-.141, y-.045)
        doors(site, web, p, y, annexe)
    wall.extend([(x+half, .031), *reversed(crown)])
    upright(facade, 0, wall, y, y+2.536)
    if not annexe:
        # The three outer arches meet in pointed spandrels above two shared piers.
        for s in SIDES:
            outline = [(s*u, h) for u, h in ((4.271, .02), (5.305, .02), (5.305, 5.447),
                                               (4.866, 6.035), (4.744, 5.771), (4.271, 5.378))]
            upright(border, 0, outline, y-.122, y+.343)
            slab(border, s*4.793, y+.157, 1.217, .914, .017, 1.566)
            slab(border, s*4.793, y+.223, 1.354, 1.077, 1.493, 1.663)
    if not web:
        ribbon(plaster, [(u, y+.029, h) for u, h in crown if abs(u-x)<=run+.001], .245, .171)
        for u, w, spring, arc in positions:
            spots = site.part(label+" · 筒灯", "wtStone")
            for j in range(-3, 4):
                a = j*pi/9
                spots.box((u+w*sin(a), y+.724, spring+arc*cos(a)-.019), (.192, .178, .171))
    for s in SIDES:
        u = x+s*(half-(2.417 if annexe else 2.071))
        slab(plaster, u, y-.021, 1.028, .384, 6.278, 7.796)
        slab(plaster, u, y+.019, .676, .551, 7.579, 8.282)
        if not web:
            for r, a in ((.504, .157), (.361, .214)):
                pts = [(u+r*cos(j*pi/4), 7.194+r*sin(j*pi/4)) for j in range(8)]
                upright(plaster, 0, pts, y-.123-a, y-.07)
        slab(border, x+s*(half-1.427), y+.883, 2.918, 2.151, .019, 1.197)
        slab(border, x+s*(half-1.579), y+.694, 3.189, 1.904, 1.139, 1.282)
    slab(plaster, x, y+.016, .645, .554, z-.285, z+.588)


def wings(site, web, windows):
    """Low flat side rooms frame each ribbed barrel-vaulted annexe."""
    floor = site.part("附馆 · 墙裙", SAND)
    barrel = site.part("附馆 · 弧顶", "blueTile")
    parapet = site.part("附馆 · 女儿墙", TRIM)
    seams = site.part("附馆 · 筒瓦", "qcSlate")
    spines = site.part("附馆 · 正脊", "bridgeSteel")
    barrel_width = 8.704
    radius = 15.353
    n = 10 if web else 32
    for x, y in ANNEXES:
        depth = 43.153
        gateway(site, web, x, y, annexe=True)
        slab(floor, x, y+depth/2+1.138, 17.266, depth-2.276, .021, 6.585)
        arch = [(x+u, 9.318-radius+sqrt(radius**2-u**2))
                for u in (barrel_width*(2*i/n-1) for i in range(n+1))]
        end = y+depth-.279
        soffit = [(x+(u-x)*.991, z-.193) for u, z in arch]
        outline = [(soffit[0][0], 6.251), *soffit, (soffit[-1][0], 6.251)]
        upright(floor, 0, outline, y+1.946, end+.213)
        shell(barrel, [[(u, v, h) for u, h in arch] for v in (y+2.552, end)], .269)
        spines.beam((x, y+2.479, 9.332), (x, end+.089, 9.332), .217, .204)
        if not web:
            for j in range(1, 120):
                v = y+2.563+j*(end-y-2.563)/120
                ribbon(seams, [(u, v, h) for u, h in arch], .104, .113)
        for sign in SIDES:
            edge = x+sign*11.981
            slab(floor, edge, y+depth/2+.049, 6.899, depth-.098, .023, 3.928)
            slab(parapet, edge, y+depth/2, 7.104, depth+.327, 3.733, 4.211)
            slab(parapet, edge, y+depth/2, 7.04, depth+.207, .631, .964)
            slab(parapet, edge, y+depth/2, 6.97, depth+.114, 3.207, 3.576)
            for j in SIDES:
                windows.append(opening(edge+1.346*j, y+.098, 2.081, 2.309, 2.217))
                windows.append(opening(edge+1.346*j, y+depth, 2.104, 2.303, 2.219, pi))
            for i in range(10):
                windows.append(opening(x+sign*15.43, y+2.337+i*4.267, 2.074,
                                       2.672, 2.178, sign*pi/2))
            if not web:
                shadow = site.part("附馆 · 屋面", "deck")
                slab(shadow, edge, y+depth/2, 6.638, depth-.431, 4.136, 4.242)
                slab(parapet, edge+sign*3.377, y+depth/2, .251, depth+.214, 4.126, 4.468)
                slab(parapet, edge, y+.033, 6.904, .225, 4.125, 4.469)
                slab(parapet, edge, y+depth-.053, 6.896, .228, 4.127, 4.477)
        for i in range(-2, 3):
            windows.append(opening(x+3.046*i, y+depth, 4.627, 2.513, 2.627, pi))
        slab(parapet, x, y+depth+.052, 4.644, .433, .018, 3.176)
        slab(site.part("附馆 · 后门", "qcScreen"), x, y+depth+.213, 4.132, .236, .024, 2.998)
    if not web:
        x, y = ANNEXES[0]
        red = site.part("北附馆 · 排球馆", "jhRed")
        raised_inscription(red, "排球馆"[::-1], 0, y+1.628, 3.167, .551, .000391, .028,
                           center_x=x)
        lettering(red, "Volleyball Hall", x, y+1.627, 2.817, 1.827, .161, .038)


def emblem(site, web):
    """Raised characters follow the arch. The WT roundel is reduced to its torch motif."""
    red = site.part("主馆 · 体育馆", "jhRed")
    for i, char in enumerate("体育馆"):
        start = len(red.vertices)
        cx = (i-1)*3.565
        cz = 10.324-.303*abs(i-1)
        angle = (1-i)*.186
        raised_inscription(red, char, 0, FRONT-.069, 0, 1, .001331, .088, face_only=web)
        red.vertices[start:] = [(cx+x*cos(angle)-z*sin(angle), y, cz+z*cos(angle)+x*sin(angle))
                                for x, y, z in red.vertices[start:]]
    crest = site.part("主馆 · 校标", WHITE)
    for p, r, a, b in ((crest, .537, .368, .134), (red, .412, .412, .334)):
        n = 12 if web else 36
        upright(p, 0, [(r*cos(i*tau/n), 11.794+r*sin(i*tau/n)) for i in range(n)], FRONT-a, FRONT-b)
    if web:
        return
    points = [(.254, 11.828), (.306, 11.996), (.123, 11.829), (.109, 12.039)]
    torch = [(0, 11.513), *points, (0, 11.866), *((-x, z) for x, z in reversed(points))]
    upright(crest, 0, torch, FRONT-.443, FRONT-.391)
    for i in range(5):
        z = 11.606+i*.053
        slab(red, 0, FRONT-.441, .139+i*.073, .021, z, z+.012)


def grounds(site, web):
    outline = [(-71.567, -32.911), (-44.487, -32.911), (-44.487, -43.959),
               (44.521, -43.959), (44.521, -32.911), (70.409, -32.911),
               (70.409, 16.454), (44.521, 16.454), (44.521, 42.628),
               (-44.487, 42.628), (-44.487, 16.454), (-71.567, 16.454)]
    plinth = Part("武体体育馆 / 地台", "paleGranite")
    plinth.prism(outline, -6, .041)
    plinth.finish()["terrain_skirt"] = True
    if not web:
        joints = site.part("远志路 · 铺地分缝", "wtStone")
        for i in range(-10, 11):
            joints.box((i*4.239, -37.848, .032), (.074, 11.712, .034))
        for i in range(3):
            joints.box((0, -42.329+i*3.396, .032), (88.613, .082, .041))
        for x, y in ANNEXES:
            for i in range(-3, 4):
                joints.box((x+i*4.231, y-1.5, .031), (.051, 4.133, .036))

    pair = Assembly("三联拱门")
    guardians(pair, 0, web)
    for part in pair.parts.values():
        part.key = "paleGranite"
    stone = pair.part("台座", "granite")
    slab(stone, 0, -.967, .782, .815, -.438, .013)
    slab(stone, 0, -.967, .847, .872, -.491, -.381)
    size = 1.424
    repeat(pair, [placement((s*4.829, FRONT+.505, .478*size), scale=(size,)*3) for s in SIDES])


def build(web=False):
    site = Assembly("武体体育馆")
    windows = []
    grounds(site, web)
    dome(site, web)
    bearings(web)
    curtain(site, web)
    podium(site, web, windows)
    gateway(site, web, 0, FRONT)
    emblem(site, web)
    wings(site, web, windows)
    casements("武体体育馆", web, windows, frame=TRIM, glass="jhWindow", columns=5, rows=2)
    return site.finish()
