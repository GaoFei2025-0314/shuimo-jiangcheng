"""Shared construction details for the riverside buildings of Hankou.

Measure each elevation left to right as seen from the street. The standard
joinery faces -Y and is linked in plan, including on chamfered corners.
"""
from math import atan2, cos, hypot, pi, sin

from civic import _arch_trim, _head, _section
from gardens import Assembly
from mesh import Part, placement


class Front:
    def __init__(self, left, right):
        self.left = left
        dx, dy = right[0] - left[0], right[1] - left[1]
        self.width = hypot(dx, dy)
        self.angle = atan2(dy, dx)
        self.c, self.s = dx / self.width, dy / self.width

    def point(self, u, z, out=0):
        x, y = self.left
        return (x + self.c * u + self.s * out, y + self.s * u - self.c * out, z)

    def box(self, part, u, z, width, depth, height, out=0):
        part.box(self.point(u, z, out), (width, depth, height), self.angle)

    def place(self, u, z, out=0, scale=(1, 1, 1)):
        return placement(self.point(u, z, out), self.angle, scale)


class Repeat(Assembly):
    """Link the component meshes for all placements of one architectural bay."""

    def __init__(self, name):
        super().__init__(name)
        self.poses = []

    def link(self):
        for part in self.parts.values():
            part.instance(self.poses)


def terrain(name, footprint, z=.055):
    ground = Part(name, "stone")
    ground.prism(footprint, -10, z)
    ground.finish()["terrain_skirt"] = True


def panel(part, x, z, width, height, depth, out, web):
    """Flush map pane or fully extruded profile in the close-up model."""
    if web:
        part.solid([(x + i * width / 2, -out, z + j * height / 2)
                    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)])
    else:
        part.box((x, depth / 2 - out, z), (width, depth, height))


def casement(name, web, width, height, *, rise=0, cols=2, rows=(.68,),
             glass="deepGlass", frame="ink", stone="paleGranite", trim=.0, sill=True, bar_inset=0):
    """A sash with its origin at the sill. The masonry may follow an arch."""
    bay = Repeat(name)
    panes = bay.part("玻璃", glass)
    bars = bay.part("分格", frame)
    dress = bay.part("券口与窗台", stone)
    w, h = width, height - rise
    if rise:
        hole = (0, w, 0, h, rise)
        profile = [(-w / 2, 0), (w / 2, 0), *reversed(_head(hole, 6 if web else 20))]
        if web:
            panes.solid([(u, -.04, z) for u, z in profile], [tuple(range(len(profile)))])
        else:
            _section(panes, 0, 0, 0, profile, -.05, .03)
        if trim and not web:
            _arch_trim(dress, (0, 0, 0), hole, trim, 15, -.17, .02)
        panel(bars, 0, h, w, .086, .07, .114, web)
        if not web:
            for i in range(1, 6):
                a = i * pi / 6
                bars.beam((0, -.084, h), (w * .5 * cos(a), -.084, h + rise * sin(a)), .041)
    else:
        panel(panes, 0, h / 2, w, h, .09, .05, web)
        if trim:
            panel(dress, 0, h + trim / 2, w + 2 * trim, trim, .17, .16, web)
    # On sill-less windows the exposed bar ends can sit inside the glass
    # height. Keep the flat map panes and their mullions at full height.
    inset = 0 if web else bar_inset
    bar_height = h - 2 * inset
    if not web:
        for side in (-1, 1):
            panel(bars, side * (w - .07) / 2, h / 2, .083, bar_height, .084, .123, False)
            if trim and not rise:
                panel(dress, side * (w + trim) / 2, h / 2, trim, h, .16, .14, False)
            rail_z = (h - .067) * (side + 1) / 2 + .033 - side * inset
            panel(bars, 0, rail_z, w, .066, .07, .11, False)
    for i in range(1, cols):
        panel(bars, w * (i / cols - .5), h / 2, .071 if not web else .095, bar_height, .081, .118, web)
    for row in rows:
        panel(bars, 0, row * h, w, .076 if not web else .10, .073, .111, web)
    if sill:
        panel(dress, 0, -.061, w + max(.24, 2 * trim + .09), .122, .26, .091 if web else .245, web)
    return bay
def ionic(name, web, height, radius, *, stone="paleGranite", drums=False):
    """Exterior granite order with a tapered shaft and paired volutes."""
    col = Repeat(name)
    shaft = col.part("柱身", stone)
    head = col.part("柱头与柱础", stone)
    w = radius
    sides = 12 if web else 32
    base = .94 * w
    neck = height - 1.24 * w
    head.box((0, 0, .154 * w), (2.52 * w, 2.52 * w, .308 * w))
    head.lathe([(w * r, w * z) for r, z in (
        (1.25, .301), (1.25, .54), (1.06, .62), (1.16, .76), (1.16, .87), (1, .97))], sides=sides)
    if drums and not web:
        for i in range(10):
            low, high = (neck - base) * i / 10 + base, (neck - base) * (i + 1) / 10 + base
            radius = w * (1 - .011 * i)
            shaft.lathe([(radius - .011, low), (radius, low + .018), (radius - w * .011, high - .018),
                         (radius - .017, high)], sides=sides)
    else:
        shaft.lathe([(w, base), (.978 * w, .36 * height), (.89 * w, neck + .02)], sides=sides)
    head.lathe([(w * r, height - w * z) for r, z in (
        (.948, 1.275), (.975, 1.17), (1.12, .904), (1.27, .73), (1.27, .42))], sides=sides)
    head.box((0, 0, height - .173 * w), (2.82 * w, 2.5 * w, .35 * w))
    for side in (-1, 1):
        if web:
            head.box((side * w, 0, height - .59 * w), (.72 * w, 2.55 * w, .72 * w))
            continue
        x, z = side * 1.095 * w, height - .667 * w
        disk = [(x + .412 * w * cos(i * pi / 12), z + .412 * w * sin(i * pi / 12)) for i in range(24)]
        _section(head, 0, 0, 0, disk, -1.256 * w, 1.256 * w)
        for j in (-1, 1):
            line = []
            for i in range(37):
                a = (.5 + i / 9) * pi
                r = (.357 - .008 * i) * w
                line.append((x + side * r * cos(a), j * 1.28 * w, z + r * sin(a)))
            for p, q in zip(line, line[1:]):
                head.beam(p, q, .061 * w)
    return col

def inset(ring, amount):
    """Intersect offset edges of a counterclockwise plan, preserving its corners."""
    walls = [Front(a, b) for a, b in zip(ring, ring[1:] + ring[:1])]
    points = []
    for i, (x, y) in enumerate(ring):
        a, b = walls[i - 1], walls[i]
        k = amount / (1 + a.c * b.c + a.s * b.s)
        points.append((x - (a.s + b.s) * k, y + (a.c + b.c) * k))
    return points


def seams(part, corners, columns, rows, web=False, width=.026, offset=.007):
    """Set battens on a counter-clockwise, planar four-sided face."""
    from mathutils import Vector

    a, b, c, d = map(Vector, corners)
    normal = (b-a).cross(d-a).normalized()
    for left, right, low, high, count in ((a, b, d, c, columns), (b, c, a, d, rows)):
        for i in range(1, count):
            p = left.lerp(right, i/count) + normal * offset
            q = low.lerp(high, i/count) + normal * offset
            if web:
                edge = (q-p).cross(normal).normalized() * (width/2)
                part.solid([p-edge, p+edge, q+edge, q-edge], [(0, 1, 2, 3)])
            else:
                part.beam(p, q, width)
