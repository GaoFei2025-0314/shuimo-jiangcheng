"""中南民族大学图书馆 · 南湖双塔。

The library's 17 storeys and 85 m finials set the vertical scale. Align
the two finial centres of the Tripo scan with the 37.56 m interval on
the roof view. Its blank base covers unrelated surroundings. Reconstruct
the low wings from their separate roof outlines, opening the two courts.
The local entrance faces -Y (east). Secondary elevations, window pitch,
hip profiles and the height of the west podium are estimates.
"""
from math import cos, pi, sin

from mathutils import Matrix

from gardens import Assembly, circular, flight, loft, rails, slab
from hankou_facades import Front, Repeat
from industrial import ground
from mesh import placement

REFERENCE = (Matrix.Translation((0, 42.361, 85)) @ Matrix.Rotation(pi, 4, "Z")
             @ Matrix.Diagonal((308.38, 202.5, 182.05, 1))
             @ Matrix.Translation((-.17491, .17033, -.28091)))
DIRECTION = (-.393, -1, .425)
SUN = (.792, .877, -.953)
EXPOSURE = -.186
DETAILS = (
    ("caps", "双塔 · 叠檐与四角攒尖顶", (0, 42.361, 71.81), (-.142, -1, .216), 74.168),
    ("lantern", "角亭 · 釉瓦与石栏", (9.523, 32.794, 68.174), (-.674, -1, .362), 22.732),
    ("entrance", "东门 · 弧形柱廊", (0, -49.768, 10.145), (.271, -1, .242), 85.225),
    ("lake", "南湖 · 西侧立面与连桥", (0, 42, 41.873), (.758, 1, .282), 129.58),
)
SIGNS = (-1, 1)
X, Y = 18.78, 42.361
SHAFT = 24.894
PITCH = 4.454
CORNICE = 63.073


def canopy(kit, x, y, side, level, rise, turn, web, little=False):
    """Closed tile shell with a swept underside and a ridge over each hip."""
    tile = kit.part("绿瓦", "patina")
    ridge = kit.part("翘脊", "jhDial")
    lip = kit.part("檐口", "qcSlate")
    ribs = kit.part("垂脊与筒瓦", "qcPaint")
    n = 4 if web else 8 if little else 16
    half = side/2
    def point(i, a, dz, kick):
        edge, index = divmod(i, n)
        t = 2*index/n - 1
        u, v = ((t, -1), (1, t), (-t, 1), (-1, -t))[edge % 4]
        return x+a*half*u, y+a*half*v, level+rise*dz+turn*kick*abs(t)**4
    def ring(a, dz, kick):
        return [point(i, a, dz, kick) for i in range(4*n)]
    profile = [(1, 0, 1), (.78, .101, .368), (.53, .297, .111),
               (.294, .586, .032), (.136, .825, .014), (.016, 1, 0)]
    top = [ring(*args) for args in profile]
    loft(tile, [ring(.731, -.147, 0), ring(.994, -.052, 1), *top])
    size = .056 if little else .111
    for i in range(0, n*4, n):
        if not web:
            for j in range(n):
                p1 = point(i+j, .996, -.048, 1)
                p2 = point(i+j+1, .996, -.048, 1)
                lip.beam(p1, p2, size*1.31)
        for k in range(len(top)-1):
            ridge.beam(top[k][i], top[k+1][i], size*1.991)
        a, b, c = top[0][i]
        ridge.beam((a, b, c-.03), (a+(a-x)*.041, b+(b-y)*.041, c+turn*.368), size*2)
    if web:
        return
    for i in range(1, 4*n):
        if not i % n:
            continue
        # Set the first tile rib back slightly from the face of the eave.
        start = tuple(a+.018*(b-a) for a, b in zip(top[0][i], top[1][i]))
        for k in range(4):
            ribs.beam(start if k == 0 else top[k][i], top[k+1][i], size*.734)


def lantern(web):
    turret = Repeat("角亭")
    stone = turret.part("墙身", "jhGranite")
    cap = turret.part("叠涩", "jhTrim")
    steel = turret.part("窗格", "wtSash")
    dark = turret.part("窗洞", "wtGlass")
    sill = turret.part("石栏", "paleGranite")
    slab(stone, 0, 0, 5.113, 5.113, 62.826, 67.594)
    slab(cap, 0, 0, 5.719, 5.719, 64.091, 64.393)
    slab(cap, 0, 0, 5.583, 5.583, 67.351, 67.62)
    slab(dark, 0, 0, 4.362, 4.362, 67.479, 69.019)
    for i in range(4):
        angle = pi*.5*i
        c, s = cos(angle), sin(angle)
        def at(u, r, h):
            return s*r+c*u, -c*r+s*u, h
        dark.box(at(0, 2.558, 65.819), (3.635, .134, 1.811), angle)
        if not web:
            for j in range(5):
                steel.box(at((j-2)*.803, 2.628, 65.805), (.087, .096, 1.853), angle)
                cap.box(at((j-2)*.961, 2.117, 68.298), (.152, .204, 1.446), angle)
            rails(sill, [at(-2.719, 2.715, 64.357), at(2.719, 2.715, 64.357)],
                  .861, .751, .128, (.35, .98))
    canopy(turret, 0, 0, 6.412, 67.692, 1.138, .261, web, True)
    canopy(turret, 0, 0, 6.062, 69.041, 1.374, .286, web, True)
    turret.part("宝顶", "roofGold").cylinder(0, 0, 70.32, 70.855, .089, 8)
    turret.poses = [placement((s*X+i*9.718, Y+j*9.707, 0))
                    for s in SIGNS for i in SIGNS for j in SIGNS]
    turret.link()


def crown(tower, web):
    light = tower.part("檐带", "jhTrim")
    stone = tower.part("顶层窗间墙", "jhGranite")
    pane = tower.part("眺望厅", "deepGlass")
    green = tower.part("上层腰檐", "patina")
    gold = tower.part("鎏金顶饰", "roofGold")
    wood = tower.part("深色窗格", "wtSash")
    slab(light, 0, 0, 25.547, 25.528, 62.834, 63.376)
    slab(green, 0, 0, 24.762, 24.761, 63.319, 65.231)
    slab(pane, 0, 0, 18.348, 18.348, 65.176, 70.288)
    for z, size, edge in ((70.16, 19.09, .583), (71.583, 18.632, .412),
                          (75.172, 15.57, .38), (78.476, 13.393, .254)):
        slab(light, 0, 0, size, size, z-edge, z+.114)
    slab(stone, 0, 0, 18.647, 18.647, 69.837, 72.428)
    slab(stone, 0, 0, 14.719, 14.719, 72.304, 75.739)
    slab(stone, 0, 0, 12.522, 12.522, 75.631, 79.084)
    for i in range(4):
        theta = i*pi/2
        s, c = sin(theta), cos(theta)
        def locate(u, r, z):
            return u*c+r*s, u*s-r*c, z
        for u in range(-3, 4):
            light.box(locate(u*2.719, 9.211, 67.514), (.617, .393, 4.716), theta)
        for j in range(5):
            for a, b, z in ((2.745, 7.361, 73.843), (2.241, 6.27, 77.281)):
                pane.box(locate((j-2)*a, b, z), (a*.768, .117, 1.924), theta)
                if not web:
                    wood.box(locate((j-2)*a, b+.057, z), (.105, .097, 1.961), theta)
        if not web:
            for j in range(29):
                green.box(locate((j-14)*.835, 12.382, 64.224), (.102, .147, 1.937), theta)
            for z in (66.217, 68.212):
                wood.box(locate(0, 9.14, z), (18.228, .173, .132), theta)
    canopy(tower, 0, 0, 18.481, 75.696, 2.353, .523, web)
    canopy(tower, 0, 0, 16.208, 79.259, 4.064, .667, web)
    circular(gold, 0, 0, [(.288, 83.139), (.234, 83.656), (.123, 83.857),
                              (.164, 84.14), (.072, 84.393), (.031, 85)], 8)

def tower_blocks(web):
    stack = Repeat("双塔")
    wall = stack.part("暖灰石墙", "jhGranite")
    cap = stack.part("腰线", "jhTrim")
    light = stack.part("石缝", "granite")
    bronze = stack.part("窗框", "wtSash")
    shadow = stack.part("侧窗", "deepGlass")
    clear = stack.part("窗玻璃", "wtGlass")
    half = SHAFT/2
    slab(wall, 0, 0, SHAFT, SHAFT, .024, CORNICE)
    slab(light, 0, 0, SHAFT+.279, SHAFT+.278, .012, 1.337)
    slab(cap, 0, 0, SHAFT+.664, SHAFT+.66, 8.506, 8.882)
    for s in SIGNS:
        for level in range(12):
            z = CORNICE-2.32-level*PITCH
            slab(clear, 0, s*(half+.051), 15.815, .227, z-1.24, z+1.24)
            slab(shadow, s*(half+.075), 0, .281, 15.491, z-1.242, z+1.244)
            slab(cap, s*(half+.183), 0, 1.499, 16.211, z-1.399, z-1.113)
            if web:
                continue
            for i in range(4):
                x = (i-1.5)*4.036
                for j in (-1, 1):
                    slab(bronze, x+j*.593, s*(half+.177), .103, .106, z-1.366, z+1.371)
                    slab(bronze, s*(half+.222), x+j*.589, .109, .092, z-1.34, z+1.343)
            for v in (.705, -.173):
                slab(bronze, 0, s*(half+.191), 15.876, .097, z+v-.041, z+v+.047)
                slab(bronze, s*(half+.207), 0, .121, 15.851, z+v-.046, z+v+.041)
            slab(cap, 0, s*(half+.121), 16.133, .311, z-1.451, z-1.244)
            slab(bronze, s*(half+.729), 0, .115, 15.949, z-.519, z-.417)
            for j in range(9):
                slab(bronze, s*(half+.728), (j-4)*1.949, .08, .077, z-1.212, z-.455)
            for v in (-1, 1):
                slab(shadow, s*(half+.023), v*9.539, .143, 1.021, z-.937, z+1.008)
        for j in range(-1, 2):
            slab(cap, j*4.036, s*(half+.147), .526, .328, 8.681, 63.143)
            slab(wall, s*(half+.191), j*4.036, .277, .516, 8.863, 63.031)
        slab(shadow, 0, s*(half+.037), 15.546, .217, 1.316, 7.98)
        slab(shadow, s*(half+.039), 0, .233, 15.627, 1.426, 8.133)
        for i in range(5):
            x = (i-2)*3.929
            slab(wall, x, s*(half+.133), .553, .463, 1.141, 8.589)
            slab(wall, s*(half+.138), x, .433, .534, 1.135, 8.612)
        if not web:
            for i in range(1, 15):
                z = CORNICE-i*PITCH-.056
                slab(light, 0, s*half, SHAFT-.032, .049, z-.024, z+.024)
                slab(light, s*half, 0, .043, SHAFT-.053, z-.024, z+.024)
    crown(stack, web)
    stack.poses = [placement((s*X, Y, 0)) for s in SIGNS]
    stack.link()
    lantern(web)


def link(site, web):
    stone = site.part("连桥 · 石材", "jhGranite")
    cap = site.part("连桥 · 压檐", "jhTrim")
    steel = site.part("连桥 · 竖梃", "bridgeSteel")
    pane = site.part("连桥 · 玻璃", "wtGlass")
    slab(stone, 0, Y+1.536, 12.956, 10.215, .043, 8.934)
    slab(pane, 0, Y, 13.236, 10.277, 8.681, 62.735)
    slab(cap, 0, Y+.033, 13.243, 11.552, 62.165, 62.841)
    for i in range(13):
        z = 8.846+PITCH*i
        slab(steel, 0, Y-.054, 13.073, 10.626, z-.241, z+.153)
    for j in range(7):
        slab(steel, (j-3)*1.95, Y-5.182, .133, .226, 8.568, 62.703)
    for s in SIGNS:
        slab(cap, s*2.054, Y-5.341, .698, .485, 51.562, 62.378)
        if not web:
            slab(steel, s*2.897, Y+5.117, .241, .363, 8.731, 57.804)
    if not web:
        for i in range(11):
            z = 9.116+i*PITCH
            slab(cap, 0, Y+5.251, 12.846, .548, z-.183, z+.096)
    slab(stone, 0, 13.286, 17.012, 52.171, .018, 11.218)
    slab(cap, 0, 13.312, 17.984, 52.289, 11.177, 11.704)
    slab(stone, 0, -17.411, 32.419, 10.329, .028, 20.79)
    slab(cap, 0, -17.455, 33.121, 10.546, 20.743, 21.16)
    slab(pane, 0, -17.59, 26.777, 10.87, 3.678, 19.334)
    slab(stone, 0, -24.306, 13.862, 7.946, .012, 20.238)
    for s in SIGNS:
        slab(pane, s*8.583, 12.671, .156, 43.451, 2.814, 9.734)
        for j in range(9):
            slab(cap, s*8.61, -9.345+5.12*j, .268, .694, 2.207, 10.411)

def wings(web):
    wing = Assembly("南翼楼")
    wall = wing.part("墙面", "jhGranite")
    frame = wing.part("窗间墙", "jhTrim")
    green = wing.part("绿瓦", "patina")
    roof = wing.part("平顶", "granite")
    glass = wing.part("采光窗", "wtGlass")
    dark = wing.part("檐下阴影", "deepGlass")
    def block(x, y, width, depth, levels):
        high = 4.15*levels+.973
        slab(wall, x, y, width, depth, .032, high-.371)
        slab(dark, x, y, width+.732, depth+.711, high-1.065, high-.423)
        slab(frame, x, y, width+1.588, depth+1.599, high-.598, high-.321)
        a, b = width/2, depth/2
        outline = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        loft(green, [[(x+s*(a+shift), y+t*(b+shift), z+high) for s, t in outline]
                     for shift, z in ((1.076, -.456), (1.123, -.239), (-2.222, 1.123))])
        slab(roof, x, y, width-4.492, depth-4.483, high+1.054, high+1.233)
        corners = [(x+s*a, y+t*b) for s, t in outline]
        for i in range(4):
            edge = Front(corners[i-1], corners[i])
            count = round((edge.width-1.293)/3.986)
            for j in range(levels):
                z = 2.374+4.15*j
                edge.box(glass, edge.width/2, z, edge.width-2.565, .231, 2.041, .074)
                if not web:
                    edge.box(roof, edge.width/2, z-1.201, edge.width-2.179, .394, .226, .136)
            for j in range(count-1):
                u = 1.237+(edge.width-2.474)*(j+1)/count
                edge.box(frame, u, high*.5, 1.286, .345, high-.941, .116)
    block(.148, 22.377, 24.053, 24.389, 6)
    block(-2.812, -2.747, 17.817, 26.156, 5)
    block(-9.222, -24.165, 20.916, 22.127, 6)
    slab(wall, -11.431, -34.761, 18.94, 10.88, .021, 13.135)
    slab(green, -11.443, -34.72, 19.608, 11.213, 13.114, 13.792)
    # Mirror in local space, keeping a positive transform and the winding.
    other = Assembly("北翼楼")
    for (label, material), part in wing.parts.items():
        part.instance([placement((71.49, 0, 0))])
        twin = other.part(label, material)
        twin.solid([(-x, y, z) for x, y, z in part.vertices],
                   [tuple(reversed(face)) for face in part.faces])
        twin.instance([placement((-71.49, 0, 0))])


def entrance(site, web):
    stone = site.part("东门 · 外墙", "jhGranite")
    dark = site.part("东门 · 阴影", "deepGlass")
    pane = site.part("东门 · 玻璃", "wtGlass")
    frame = site.part("东门 · 挂石", "jhTrim")
    grid = site.part("东门 · 钢框", "bridgeSteel")
    green = site.part("东门 · 瓦檐", "patina")
    deck = site.part("东门 · 石平台", "granite")
    def y(x):
        return -52.688-.00412*x*x
    front = [(-36.544+4.568*i, y(-36.544+4.568*i)) for i in range(17)]
    def boundary(inside, depth):
        half = 36.544 - inside*.217
        arc = [(x, dy+inside) for x, dy in front[1:-1]]
        return [(-half, y(half)+inside), *arc, (half, y(half)+inside),
                (half, depth), (-half, depth)]
    deck.prism(boundary(-2.992, -26.766), .021, .938)
    dark.prism(boundary(3.027, -27.19), .871, 6.913)
    frame.prism(boundary(-.295, -26.513), 6.682, 7.227)
    stone.prism(boundary(.023, -26.718), 7.136, 17.512)
    frame.prism(boundary(-.422, -26.556), 16.982, 17.453)
    green.prism(boundary(-.876, -26.23), 17.369, 17.819)
    deck.prism(boundary(.279, -27.44), 17.728, 18.018)
    flight(deck, 0, -58.796, 28.134, 3.113, .032, .919, 6)
    for j, (x, dy) in enumerate(front):
        if 0 < j < 16 and not (j % 2 and abs(x)<12):
            slab(stone, x, dy+.374, 1.013, 1.246, .812, 6.815)
        if j == 16:
            continue
        edge = Front((x, dy), front[j+1])
        for z in (9.485, 14.001):
            edge.box(pane, 2.29, z, 3.937, .307, 2.531, .105)
            if not web:
                edge.box(frame, 2.31, z-1.221, 4.214, .476, .211, .162)
                for u in (1.192, 2.289, 3.387):
                    edge.box(grid, u, z, .112, .111, 2.603, .245)
        if not web:
            edge.box(grid, 2.326, 3.669, .162, .194, 5.528, -3.01)
    for s in SIGNS:
        x = s*34.721
        slab(stone, x, -54.766, 8.74, 14.217, .027, 18.916)
        slab(frame, x, -54.789, 9.65, 14.914, 18.693, 19.181)
        slab(green, x, -54.79, 10.372, 15.226, 19.072, 19.726)
        slab(deck, x, -54.745, 8.033, 13.129, 19.649, 20.102)
        if not web:
            for i in range(6):
                slab(deck, x, -61.864, 8.711, .098, 1.8+2.75*i, 1.859+2.75*i)
            for j in range(5):
                slab(grid, s*(40.107+j*2.143), -42.269, .118, .148, 4.123, 11.213)
        slab(stone, s*44.226, -37.127, 16.043, 9.919, .028, 13.233)
        slab(green, s*44.478, -37.218, 16.654, 10.326, 13.11, 13.931)
        slab(pane, s*44.011, -42.108, 14.753, .291, 4.214, 11.132)
    if not web:
        for j in range(8):
            x = (j-3.5)*2.261
            slab(grid, x, -49.93, 2.264, .291, .794, 4.477)
            slab(pane, x, -50.006, 2.071, .341, .829, 4.313)
            slab(grid, x, -50.145, .146, .187, .859, 4.358)
        slab(frame, 0, -50.209, 18.821, 2.276, 4.407, 4.686)
    slab(pane, 0, -40.342, 30.938, 11.153, 17.854, 20.153)
    for i in range(15):
        slab(grid, (i-7)*2.204, -40.341, .152, 11.493, 17.869, 20.257)
    for i in range(6):
        slab(grid, .013, -40.341+(i-2.5)*2.211, 31.168, .18, 20.112, 20.316)


def build(web=False):
    ground("中南民大 · 图书馆前庭", 172.151, 129.245, y=-3.729)
    site = Assembly("中南民族大学图书馆")
    tower_blocks(web)
    link(site, web)
    wings(web)
    entrance(site, web)
    site.finish()
