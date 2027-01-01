"""武汉绿地中心主塔楼 · built 475 m design with three rounded lobes.

Use the typical 78 x 70 m structural plan, slight expansion to level 36,
then the taper from the isolated upper floors of the Tripo scan. The
apartment blocks picked up at either edge of the source are excluded.
"""

from math import atan2, cos, pi, sin, sqrt, tau

from mathutils import Vector

from civic import _section
from gardens import Assembly, slab
from industrial import copies, ground, ribbon
from mesh import Part, placement

REFERENCE = (475.6, -14, (7, 3, 0))
DIRECTION = (.503, -1, .353)
DETAILS = (
    ("vents", "三叶幕墙 · 高层风槽", (0, -15.4, 310.2), (.694, -1, .31), 97.15),
    ("crown", "塔冠与直升机坪", (0, 1, 462.58), (.342, -1, 1.603), 95.77),
)
BACKDROP = (.744, .731, .687, 1)
SUN = (.792, .617, -1)
EXPOSURE = -.094
HEIGHT = 475
LOBBY = 22.5
VENTS = (36, 65, 94)
SEAM = .807
THROAT = .546
AXES = (0, tau / 3, 2 * tau / 3)


def floor(level):
    return LOBBY + (level - 4) * 4.652


def scale(z):
    """Small outward bow beneath the first open mechanical floors."""
    if z < floor(36):
        return 1.023 - .071 * (1 - z / floor(36)) ** 2
    return 1.023 - .213 * ((z - floor(36)) / (HEIGHT - floor(36))) ** 1.78


def plan(t):
    """One of three 120 degree sectors, running counter-clockwise past a concave bay."""
    u = abs(t)
    if u <= .593:
        x = 24.07 * u / .593
        y = -22.38 - 6.445 * (.5 - .5 * cos(pi * u / .593))
    else:
        angle = -pi / 2 + pi / 3 * ((u - .593) / .407)
        x = 24.07 + 14.93 * cos(angle)
        y = -24.07 / sqrt(3) + 14.93 * sin(angle)
    return (-x if t < 0 else x), y


def point(t, z, offset=0):
    x, y = plan(t)
    q = scale(z) + offset / sqrt(x * x + y * y)
    # The glass crown falls between the three rounded silver tips.
    drop = 5.812 * max(0, (z - 457.2) / 17.8) ** 2 * (.5 + .5 * cos(pi * t))
    return x * q, y * q, z - drop


def skin(part, ts, levels, outer=0, inner=-1.2):
    """Double skin with jambs at the open wind slots and metal corner panels."""
    n, m = len(ts), len(levels)
    points = [point(t, z, offset) for offset in (outer, inner) for z in levels for t in ts]
    faces = []
    size = n * m
    for j in range(m - 1):
        for i in range(n - 1):
            k = j * n + i
            quad = (k, k + 1, k + n + 1, k + n)
            faces.extend((quad, tuple(size + a for a in reversed(quad))))
    for k in range(n - 1):
        a, b = k, k + size - n
        faces.append((a, size + a, size + a + 1, a + 1))
        faces.append((b, b + 1, size + b + 1, size + b))
    for j in range(m - 1):
        a, b = j * n, j * n + n - 1
        faces.append((a, a + n, size + a + n, size + a))
        faces.append((b, b + size, size + b + n, b + n))
    part.solid(points, faces)


def rounded_return(part, t, side, z, rise):
    """Rounded returns where the silver bands turn into a wind opening."""
    x, y, _ = point(t, z, .163)
    x1, y1 = plan(t - .002)
    x2, y2 = plan(t + .002)
    angle = atan2(y2 - y1, x2 - x1)
    profile = [(0, z), (side * 1.64, z)]
    for j in range(1, 7):
        a = pi * j / 12
        profile.append((side * 1.64 * (1 - sin(a)), z + rise * 1.76 * (1 - cos(a))))
    _section(part, x, y, angle, profile[::side * rise], -.229, .956)


def elevations(web):
    kit = Assembly("三叶立面")
    wall = kit.part("弧面玻璃", "tvGlass")
    wall.smooth_angle = 36
    metal = kit.part("银色角翼", "bridgeSteel")
    metal.smooth_angle = 48
    frames = kit.part("竖向幕墙龙骨", "deepGlass")
    acute = kit.part("风口侧壁", "tvSteel")
    inner = kit.part("通风层", "tvScreen")
    trim = kit.part("包边与分缝", "paleGranite")
    shafts = kit.part("风口斜柱", "bridgeSteel")
    levels = [LOBBY, floor(20), floor(36), floor(39), floor(53), floor(65), floor(68),
              floor(82), floor(94), floor(97), HEIGHT]
    glass_steps = 10 if web else 38
    arc_steps = 3 if web else 12
    glass = [SEAM * (2 * i / glass_steps - 1) for i in range(glass_steps + 1)]
    collar = [SEAM + (1 - SEAM) * i / arc_steps for i in range(arc_steps + 1)]
    for ts in (collar, [-u for u in reversed(collar)]):
        skin(metal, ts, [.039, *levels], .196)
        if not web:
            for t in ts[1::3]:
                for z0, z1 in zip(levels, levels[1:]):
                    frames.beam(point(t, z0, .199), point(t, z1, .199), .077)
            # The silver wings are ruled between key floors. Lay each joint
            # on that surface, including the outward bow at the podium.
            for f in range(6, 99, 2):
                z = floor(f)
                lo, hi = next((a, b) for a, b in zip(levels, levels[1:]) if a <= z <= b)
                q = (z - lo) / (hi - lo)
                line = [Vector(point(t, lo, .228)).lerp(Vector(point(t, hi, .228)), q) for t in ts]
                ribbon(acute, line, .118, .093)
    for side in (-1, 1):
        t = side * SEAM
        for z0, z1 in zip([.041, *levels], levels):
            trim.beam(point(t, z0, .15), point(t, z1, .15), .239)
    groups = [levels[0:3], levels[3:6], levels[6:9], levels[9:]]
    for section in groups:
        skin(wall, glass, section)
        if not web:
            for t in glass[1:-1]:
                for z0, z1 in zip(section, section[1:]):
                    frames.beam(point(t, z0, .032), point(t, z1, .032), .114)
    notch = [THROAT * (2 * i / glass_steps - 1) for i in range(glass_steps + 1)]
    for level in VENTS:
        z0, z1 = floor(level), floor(level + 3)
        skin(wall, notch, [z0, z1], 0, -6.05)
        for sign in (-1, 1):
            ts = sorted(sign * (THROAT + i * (SEAM - THROAT) / 5) for i in range(6))
            skin(inner, ts, [z0, z1], -5.994, -6.6)
            for t in (sign * THROAT, sign * SEAM):
                skin(acute, [t - .0036, t + .0036], [z0, z1], -.017, -6.312)
            if not web:
                # Return both slab edges to the recessed screen. The two
                # exposed columns span from the sill to the soffit.
                skin(acute, ts, [z0 - .145, z0 + .088], -.662, -6.215)
                skin(acute, ts, [z1 - .088, z1 + .145], -.662, -6.215)
                for t, side in ((sign * THROAT, sign), (sign * SEAM, -sign)):
                    rounded_return(trim, t, side, z0, 1)
                    rounded_return(trim, t, side, z1, -1)
                for k in range(2):
                    t = sign * (.608 + .127 * k)
                    shafts.beam(point(t, z0, -3.843), point(t, z1, -3.843), .772)
        if not web:
            for t in notch[1:-1]:
                frames.beam(point(t, z0, .06), point(t, z1, .06), .116)
        for z in (z0, z1):
            ribbon(trim, [point(t, z, .349) for t in glass], .567, .93)
    copies(kit, [placement((0, 0, 0), a) for a in AXES])


def fins(web):
    """Repeated solar shelves. Each placement has the radius of its own storey."""
    fin = Part("楼层连续水平遮阳", "bridgeSteel", smooth_angle=37)
    steps = 10 if web else 38
    ts = [SEAM * (2 * i / steps - 1) for i in range(steps + 1)]
    if web:
        # Only the upper ledge and the exposed edge are visible on the map.
        vertices, faces = [], []
        for i, t in enumerate(ts):
            x, y = plan(t)
            w = 1 + .527 / sqrt(x * x + y * y)
            vertices.extend(((x * w, y * w, -.217), (x * w, y * w, .217),
                             (x * .996, y * .996, .217)))
            if i:
                k = (i - 1) * 3
                faces.extend(((k, k + 3, k + 4, k + 1), (k + 1, k + 4, k + 5, k + 2)))
        fin.solid(vertices, faces)
    else:
        ribbon(fin, [(*plan(t), 0) for t in ts], 1.053, .415)
    floors = [floor(i) for i in range(4, 99) if all(i not in (k, k + 3) for k in VENTS)]
    fin.instance([placement((0, 0, z), a, (scale(z), scale(z), 1)) for a in AXES for z in floors])


def lobby(web):
    kit = Assembly("首层")
    glass = kit.part("通高大堂", "deepGlass")
    jamb = kit.part("玻璃肋", "tvSteel")
    entrance = kit.part("旋转门厅", "tvGlass")
    piers = kit.part("巨柱", "bridgeSteel")
    cap = kit.part("出挑雨檐", "paleGranite")
    steps = 10 if web else 38
    ts = [SEAM * (2 * i / steps - 1) for i in range(steps + 1)]
    skin(glass, ts, [.044, LOBBY], -.011)
    for t in ts[1:-1]:
        jamb.beam(point(t, .05, .115), point(t, LOBBY, .115), .176 if not web else .255)
    for t in (-.691, -.425, .425, .691):
        piers.beam(point(t, .192, -.509), point(t, LOBBY, -.509), 1.742)
    slab(entrance, 0, -22.352, 12.756, 3.517, .028, 6.531)
    cap.prism([(-9.81, -26.147), (0, -27.286), (9.81, -26.147), (11.03, -20.119),
               (-11.03, -20.119)], 6.493, 7.093)
    for x in (-5.7, -2.03, 2.03, 5.7):
        slab(jamb, x, -24.222, .281, .416, .018, 6.696)
    if not web:
        for z in (5.494, 10.82, 16.336, 21.46):
            ribbon(jamb, [point(t, z, .098) for t in ts], .213, .146)
        for x in (-7.853, 7.853):
            cap.cylinder(x, -24.765, .05, 6.681, .204)
    copies(kit, [placement((0, 0, 0), a) for a in AXES])


def crown(site, web):
    coping = site.part("设备层格栅", "paleGranite")
    roof = site.part("顶层平台", "tvSteel")
    pads = site.part("直升机坪", "deepGlass")
    ring = site.part("安全标识", "ochre")
    white = site.part("停机位", "enamelWhite")
    n = 16 if web else 62
    path = []
    for a in AXES:
        for i in range(n):
            t = 2 * i / n - 1
            x, y, z = point(t, HEIGHT - .287)
            path.append((x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), z))
    cap = Part("三叶塔冠", "paleGranite", smooth_angle=34)
    skin(cap, [2 * i / n - 1 for i in range(n + 1)], [474.264, 475.03], .437, -1.415)
    cap.instance([placement((0, 0, 0), a) for a in AXES])
    roof.prism([(x, y) for x, y, _ in path], 464.1, 467.87)
    for a in AXES:
        for side in (-1, 1):
            x = 13.389 * sin(a) + side * 4.428 * cos(a)
            y = -13.389 * cos(a) + side * 4.428 * sin(a)
            roof.box((x, y, 469.145), (5.203, 5.22, 2.64), a)
        x, y = -21.33 * sin(a), 21.33 * cos(a)
        roof.box((x, y, 470.643), (10.233, 12.551, 5.8), a)
        if not web:
            for j in range(-6, 7):
                coping.box((x + j * .701 * cos(a), y + j * .701 * sin(a), 473.58), (.272, 12.294, .16), a)
    # A 20 m round helipad projects 0.6 m above the highest point of the parapet.
    roof.cylinder(0, 0, 467.84, 475.24, 8.963, n)
    pads.cylinder(0, 0, 475.205, 475.55, 10, n)
    ribbon(ring, [(8.236 * cos(tau * i / n), 8.236 * sin(tau * i / n), 475.561)
                  for i in range(n + 1)], .553, .059)
    for side in (-1, 1):
        slab(white, side * 1.723, 0, .821, 6.403, 475.545, 475.6)
    slab(white, 0, 0, 3.091, .81, 475.544, 475.597)


def build(web=False):
    ground("塔楼地坪", 88.8, 87.36, y=5.412, material="granite")
    site = Assembly("武汉绿地中心")
    lobby(web)
    elevations(web)
    fins(web)
    crown(site, web)
    return site.finish()
