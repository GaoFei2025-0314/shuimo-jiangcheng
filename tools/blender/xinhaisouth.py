"""辛亥革命博物院南区 · 武昌首义广场的 V 形展厅。

CITIC's ground plan sets the two wings. In section, the long south
cantilever shelters a through route. The Tripo reconstruction registers to
the two north corners and the roof notch, excluding freestanding streetlights.
"""

from math import ceil, cos, sin

from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

from gardens import Assembly, slab
from industrial import ground, lettering
from mesh import Part
from tower import raised_inscription

REFERENCE = (202.1, -90, (-3.17, 15.61, -11.14))
DIRECTION = (.319, -1, .299)
DETAILS = (
    ("axis", "首义广场 · 双翼与贯通平台", (0, -18.3, 11.648), (-.054, -1, .204), 141.2),
    ("prow", "南广场 · 人字形悬挑", (.78, 42.567, 11.176), (-.152, 1, .168), 63.8),
)
BACKDROP = (.815, .771, .678, 1)
SUN = (.358, .826, -.59)
EXPOSURE = -.197
LANDING = 5.886


def triangle(part, a, b, c, normal, pitch=0):
    """Keep edge seams straight while raising a fractured GRC surface inside."""
    a, b, c = [Vector(p) for p in (a, b, c)]
    n = (b - a).cross(c - a).normalized()
    if n.dot(Vector(normal)) < 0:
        b, c, n = c, b, -n
    if not pitch:
        part.solid([a, b, c], [(0, 1, 2)])
        return
    # Retain a near-uniform pitch in metres even on the long thin facets.
    # Barycentric subdivisions would smear the relief into diagonal bands.
    a, b, c = max([(a, b, c), (b, c, a), (c, a, b)], key=lambda v: (v[1] - v[0]).length)
    length = (b - a).length
    h = (b - a).normalized()
    v = n.cross(h)
    u, t = (c - a).dot(h), (c - a).dot(v)
    uv = [Vector((0, 0)), Vector((length, 0)), Vector((u, t))]
    # Constrain every seam sample as a boundary vertex. Passing only the
    # three corners makes CDT insert slivers along the nearly collinear rim.
    rim = [a, b, c]
    boundary = []
    for i in range(3):
        k = (i + 1) % 3
        count = max(1, ceil((rim[k] - rim[i]).length / pitch))
        boundary.append(i)
        for j in range(1, count):
            boundary.append(len(uv))
            uv.append(uv[i].lerp(uv[k], j / count))
            # Adjacent panels must share the same 3D samples in either order.
            rim.append((rim[i] * (count - j) + rim[k] * j) / count)
    for i in range(1, ceil(t / pitch)):
        y = pitch * i
        if y > t - pitch * .35:
            continue
        x0, x1 = u * y / t, length + (u - length) * y / t
        segments = round((x1 - x0) / pitch)
        for j in range(1, segments):
            x = x0 + (x1 - x0) * j / segments
            uv.append(Vector((x + .148 * sin(i * 13.537 + j * 4.297), y + .164 * cos(i * 3.134 + j * 1.08))))
    points, _, faces, ids, _, _ = delaunay_2d_cdt(uv, [], [boundary], 1, .00001)
    vertices = []
    for q, src in zip(points, ids):
        if src and src[0] < len(rim):
            vertices.append(rim[src[0]])
            continue
        p = a + h * q.x + v * q.y
        if src:
            x, y, z = p
            # Maximum measured relief of the GRC panels is 25 cm peak to peak.
            value = sin(1.197 * x + 1.73 * z + .947 * y)
            p += n * (.063 * value + .043 * cos(2.3 * y + x + 3.794 * z + 2 * value) +
                      .018 * sin(14.628 * x + 3.14 * y - 3.558 * z))
        vertices.append(p)
    part.solid(vertices, faces)


def panel(part, corners, normal, pitch=0):
    for i in range(1, len(corners) - 1):
        triangle(part, corners[0], corners[i], corners[i + 1], normal, pitch)


def glazed_wall(pane, frame, start, end, base1, base2, normal, web, pitch=2.5):
    top_a, top_b = Vector(start), Vector(end)
    ground_a, ground_b = Vector(base1), Vector(base2)
    panel(pane, [ground_a, ground_b, top_b, top_a], normal)
    frame.beam(top_a, top_b, .196)
    frame.beam(ground_a, ground_b, .217)
    count = max(2, round((top_a - top_b).length / (pitch * (1.44 if web else .684))))
    for i in range(count + 1):
        t = i / count
        foot, head = ground_a.lerp(ground_b, t), top_a.lerp(top_b, t)
        frame.beam(foot, head, .13 if i % 4 else .189)
        if i % 4 == 0 and i < count:
            other = min(1, (i + 4) / count)
            frame.beam(foot, top_a.lerp(top_b, other), .327)
    if not web:
        for t in (.25, .5, .75):
            frame.beam(ground_a.lerp(top_a, t), ground_b.lerp(top_b, t), .068)


def wing(site, s, web):
    """Seven longitudinal seams. The outer wall turns up into the south apex."""
    label = "东翼" if s < 0 else "西翼"
    face = site.part(label + " · 红色 GRC", "wtBrick")
    grain = 2.338 if web else .623
    lower = site.part(label + " · 下折板", "redPantile")
    roof = site.part(label + " · 屋盖", "towerRed")
    glass = site.part(label + " · 玻璃", "tvGlass")
    steel = site.part(label + " · 斜交钢架", "deepGlass")
    skylight = site.part(label + " · 狭天窗", "paleGranite")

    def pt(x, y, z):
        return s * x, y, z

    # Outside perimeter and its lower arris; elevations are in plaza coordinates.
    a = pt(64.307, -40.748, 21.716)
    shoulder = pt(40.348, -.661, 20.562)
    apex = pt(0, 72.494, 22.737)
    e = pt(59.304, -38.51, 9.662)
    toe = pt(54.503, -35.428, 8.742)
    hinge = pt(17.579, 38.077, 6.721)
    bend = pt(7.675, 59.899, 15.794)
    inside = pt(9.118, 47.622, 6.536)
    apex_in = pt(0, 60.539, 18.095)
    # The six paired inner folds make the chevron visible from the square.
    upper = [pt(25.997, -40.748, 20.561), pt(9.482, -12.479, 20.452),
             pt(6.749, -.661, 20.361), pt(4.307, 12.338, 20.216), pt(0, 12.987, 20.359)]
    middle = [pt(22.667, -39.387, 12.892), pt(7.892, -11.932, 13.363),
              pt(5.712, -.706, 14.726), pt(3.918, 12.616, 13.175), pt(0, 13.312, 13.237)]
    bottom = [pt(26.636, -38.819, 7.507), pt(8.263, -11.328, 11.416),
              pt(5.782, -.687, 12.124), pt(4.192, 13.045, 11.853), pt(0, 13.836, 11.837)]
    d = pt(26.254, -35.448, 6.786)
    panel(face, [a, upper[0], middle[0], bottom[0], e], (0, -1, 0), grain)
    panel(lower, [bottom[0], d, toe, e], (0, 0, -1))
    panel(face, [shoulder, a, e, hinge], pt(.84, .54, 0), grain)
    panel(face, [shoulder, hinge, bend, apex], pt(.84, .54, 0), grain)
    panel(lower, [e, toe, hinge], pt(.54, .31, -.83))
    panel(face, [apex, apex_in, bend], pt(.336, 1, -.345), grain)
    panel(face, [bend, apex_in, inside, hinge], pt(.416, 1, -.209), grain)
    # The roof changes pitch above the skylit link.
    panel(roof, [shoulder, a, upper[0], upper[1], upper[2]], (0, 0, 1))
    panel(roof, [shoulder, upper[2], upper[3], upper[4], apex], (0, 0, 1))
    for i in range(4):
        outward = pt(-.81, -.589, 0) if i < 3 else (0, -1, 0)
        panel(face, [upper[i], middle[i], middle[i + 1], upper[i + 1]], outward, grain)
        panel(lower, [middle[i], bottom[i], bottom[i + 1], middle[i + 1]], outward, grain)
    # Folded glazing opens toward the public passage, narrowing at mid-span.
    sill = [pt(26.396, -35.647, LANDING), pt(7.693, -10.474, LANDING),
            pt(6.884, -.792, LANDING), pt(6.773, 13.343, LANDING)]
    panel(lower, [d, bottom[0], bottom[1]], pt(-.61, -.419, -.927))
    for i in range(3):
        glazed_wall(glass, steel, bottom[i] if i else d, bottom[i + 1], sill[i], sill[i + 1],
                    pt(-.71, -.592, 0), web)
    glazed_wall(glass, steel, d, toe, sill[0], pt(54.312, -35.675, LANDING), (0, -1, 0), web)
    foot = pt(18.041, 37.936, LANDING)
    glazed_wall(glass, steel, toe, hinge, pt(54.312, -35.675, LANDING), foot, pt(.89, .531, 0), web)
    glazed_wall(glass, steel, hinge, inside, foot, pt(8.466, 46.458, LANDING), (0, 1, 0), web)
    # Underside and rear window sit behind the open A-shaped edge.
    back = pt(8.197, 47.741, 11.802)
    centre = pt(0, 47.741, 11.802)
    point = pt(0, 51.472, 16.433)
    panel(roof, [bottom[3], bottom[4], centre, back], (0, 0, -1))
    panel(lower, [bottom[3], back, inside], pt(-1, 0, -.31))
    panel(lower, [bottom[3], inside, sill[3]], pt(-1, 0, 0))
    panel(lower, [inside, sill[3], pt(8.466, 46.458, LANDING)], pt(-1, 0, 0))
    panel(lower, [inside, back, point, apex_in], pt(-.61, .767, -.21))
    panel(glass, [back, centre, point], (0, 1, 0))
    steel.beam(back, point, .262)
    panel(lower, [hinge, toe, d], (0, 0, -1))
    panel(lower, [hinge, d, bottom[1], bottom[2], bottom[3], inside], (0, 0, -1))
    skylight.beam(pt(28.98, -33.623, 20.632), pt(15.33, -10.384, 20.554), 1.954, .638)
    if not web:
        for i in range(17):
            a = i / 16
            x, y = 28.98 - a * 13.65, -33.623 + a * 23.239
            steel.beam(pt(x - .87, y - .5, 20.973 - a * .078),
                       pt(x + .87, y + .5, 20.973 - a * .078), .092)


def threshold(site, web):
    stone = site.part("高台 · 黑石", "plaqueInk")
    ramp = site.part("高台 · 斜坡", "qcScreen")
    landing = site.part("高台 · 贯通步道", "cityRoof")
    glass = site.part("入口 · 玻璃", "tvGlass")
    bars = site.part("入口 · 钢框", "tvScreen")
    # The basement galleries sit below map grade. Keep the exposed north
    # portal, glass rake, paired sloping forecourts and the upper public axis.
    pad = [(-54.387, -35.645), (54.387, -35.645), (11.018, 48.185), (-11.018, 48.185)]
    ramp.prism(pad, .094, LANDING - .193)
    landing.prism(pad, LANDING - .194, LANDING)
    lower = [(-14.628, -39.609, .148), (14.628, -39.609, .148)]
    upper = [(-18.313, -35.767, LANDING), (18.313, -35.767, LANDING)]
    panel(glass, [*lower, *reversed(upper)], (0, -1, .5))
    for i in range(22):
        t = i / 21
        bars.beam(Vector(lower[0]).lerp(Vector(lower[1]), t),
                  Vector(upper[0]).lerp(Vector(upper[1]), t), .133)
    for i in range(5):
        t = i / 4
        bars.beam(Vector(lower[0]).lerp(Vector(upper[0]), t),
                  Vector(lower[1]).lerp(Vector(upper[1]), t), .129)
    signs = []
    for s in (-1, 1):
        e = (54.386 * s, -35.645, LANDING)
        f = (73.98 * s, -35.645, .167)
        h = (11.018 * s, 48.185, LANDING)
        j = (15.481 * s, 71.634, .164)
        panel(ramp, [e, f, j, h], (0, 0, 1))
        outer = (57.792 * s, -53.112, .192)
        u = upper[1 if s == 1 else 0]
        a = lower[1 if s == 1 else 0]
        b = (25.244 * s, -53.192, .206)
        c = tuple(Vector(b) + (Vector(u) - Vector(a)) * .756)
        panel(stone, [a, b, c, u], (-s, -1, 0))
        panel(ramp, [outer, b, c, e, f], (0, -1, 1))
        panel(ramp, [e, c, u], (0, -1, 1))
        along = (Vector(b) - Vector(a)).normalized() * s
        normal = along.cross(Vector(u) - Vector(a)).normalized()
        up = normal.cross(along)
        # Seat both scripts in the stone plane of a, b and u. The 83–86 mm
        # letter blocks have a short fixing depth behind their visible relief.
        pos = Vector(a).lerp(Vector(b), .426) + (Vector(u) - Vector(a)) * .429 + normal * .028
        signs.append(Matrix.Translation(pos) @ Matrix((along, -normal, up)).transposed().to_4x4())
        panel(stone, [a, u, (14.628 * s, -35.646, .178)], (0, -1, 0))
        if not web:
            for k in range(1, 13):
                t = k / 13
                p = Vector(e).lerp(Vector(c), t)
                q = Vector(outer).lerp(Vector(b), t)
                bars.beam(p, q, .055)
        bars.beam(u, c, .256)
        bars.beam(c, e, .286)
        bars.beam(f, j, .373)
        bars.beam(a, b, .242)
        if not web:
            for i in range(1, 12):
                p = Vector(f).lerp(Vector(j), i / 12)
                q = Vector(e).lerp(Vector(h), i / 12)
                bars.beam(p, q, .058)
    # Name on the original 2011 portal. The institution was renamed in 2022.
    if not web:
        name = Part("首义广场 / 馆名", "tvWhite")
        raised_inscription(name, "辛亥革命博物馆"[::-1], 0, 0, 0, 1.091, .000981, .043)
        lettering(name, "REVOLUTION OF 1911 MUSEUM", 0, 0, -.869, 7.684, .243, .083)
        name.instance(signs)
    for i in range(-3, 4):
        slab(bars, 2.22 * i, -39.431, .218, .442, .158, 3.313)
    slab(bars, 0, -39.277, 13.451, .891, 3.182, 3.444)
    slab(glass, 0, -39.216, 13.361, .42, .183, 3.246)
    # Southern public stairs and two banks of polished stone.
    count = 20 if web else 39
    for i in range(count):
        depth = 23.512 / count
        top = LANDING - i / count * (LANDING - .168)
        slab(landing, 0, 48.12 + depth * (i + .5), 11.326, depth + .013, .137, top)
    for s in (-1, 1):
        panel(landing, [(s * 5.53, 48.167, LANDING), (s * 11.016, 48.167, LANDING),
                        (s * 15.487, 71.64, .153), (s * 5.53, 71.64, .153)], (0, 0, 1))
        for x in (5.76, 9.87):
            bars.beam((s * x, 48.17, LANDING), (s * (x + 2.315), 71.54, .219), .24, .477)
        for x in (4.926, 8.856):
            a = Vector((s * x, 48.188, LANDING))
            b = Vector((s * x, 71.466, .194))
            h = Vector((0, 0, .956))
            bars.beam(a + h, b + h, .111)
            for j in range(15):
                q = a.lerp(b, j / 14)
                bars.beam(q, q + h, .079)
        planter = site.part("南广场 · 台阶绿带", "pineNeedles")
        panel(planter, [(s * 7.13, 49.117, 5.772), (s * 7.192, 69.65, .812),
                        (s * 11.905, 69.65, .812)], (0, 0, 1))
        bars.beam((s * 7.19, 49.11, 5.776), (s * 11.943, 69.69, .821), .31)
        bars.beam((s * 7.19, 69.69, .819), (s * 11.943, 69.69, .821), .31)
    skylight = site.part("主天窗", "paleGranite")
    skylight.beam((0, 18.642, 20.536), (0, 48.218, 21.736), 2.236, .742)
    if not web:
        for i in range(16):
            y, z = 18.67 + i * 1.964, 20.922 + .08 * i
            bars.beam((-1.11, y, z), (1.11, y, z), .081)


def plaza(site, web):
    ground("首义广场 · 基础", 157.442, 151.823)
    stone = site.part("首义广场 · 铺装", "granite")
    front = site.part("入口石阶", "paleGranite")
    seam = site.part("铺地分缝", "cityBrick")
    slab(stone, 0, -.154, 154.871, 148.631, .051, .152)
    for s in (-1, 1):
        for i in range(3):
            slab(front, s * (19.392 + .769 * i), -70.622 + 3.872 * i,
                 35.491 - 2.577 * i, 3.911, .138, .206 + .057 * i)
        seam.beam((s * 20.775, -69.113, .213), (s * 26.732, -54.153, .213), .175, .152)
    if not web:
        for i in range(-18, 19):
            slab(seam, i * 4.17, -.496, .035, 146.693, .148, .161)
        for i in range(-18, 19):
            slab(seam, 0, i * 4.002, 151.626, .035, .148, .161)


def build(web=False):
    site = Assembly("辛亥革命博物院南区")
    plaza(site, web)
    threshold(site, web)
    for side in (-1, 1):
        wing(site, side, web)
    return site.finish()
