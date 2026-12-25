"""Civic landmarks, in local map units. The principal facade faces Blender -Y."""
from math import cos, pi, sin, tau

from mesh import Part


def _point(x, y, angle, u, v, z):
    return (x + cos(angle) * u - sin(angle) * v,
            y + sin(angle) * u + cos(angle) * v, z)


def _edges(items):
    return zip(items, items[1:] + items[:1])


def _loft(part, rings):
    """Join counterclockwise cross-sections with a bottom and a top."""
    n = len(rings[0])
    last = n * (len(rings) - 1)
    faces = [tuple(reversed(range(n))), tuple(range(last, last + n))]
    for start in range(0, last, n):
        for i in range(n):
            a, b = start + i, start + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    part.solid([point for ring in rings for point in ring], faces)


def _round(part, profile, sides=24, x=0, y=0, angle=0):
    _loft(part, [[(x + r * cos(angle + i * tau / sides),
                   y + r * sin(angle + i * tau / sides), z)
                  for i in range(sides)] for z, r in profile])


def _course(part, profile, x=0, y=0):
    _loft(part, [[(x + sx * w / 2, y + sy * d / 2, z)
                  for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                 for z, w, d in profile])


def _section(part, x, y, angle, profile, front, back):
    """Extrude a counterclockwise profile in the local X/Z facade plane."""
    n = len(profile)
    vertices = [_point(x, y, angle, u, v, z) for v in (front, back) for u, z in profile]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    faces.extend((j, i, i + n, j + n) for i, j in _edges(list(range(n))))
    part.solid(vertices, faces)


def _finish(*parts):
    for part in parts:
        part.finish()


def _stairs(part, x, y, width, rise, run, steps, base=0):
    # The section starts at the lowest outer tread and travels up into the landing.
    profile = [(-run, base), (.20, base), (.20, base + rise)]
    for step in reversed(range(steps)):
        u = -run + run * step / steps
        profile.append((u, base + rise * (step + 1) / steps))
        if step:
            profile.append((u, base + rise * step / steps))
    _section(part, x, y, pi / 2, profile, -width / 2, width / 2)


def _opening(center, width, sill, spring, arch=0):
    return (center, width, sill, spring, arch)


def _head(opening, slices=4):
    center, width, _, spring, arch = opening
    if not arch:
        return [(center - width / 2, spring), (center + width / 2, spring)]
    return [(center - width / 2 * cos(i * pi / slices), spring + arch * sin(i * pi / slices))
            for i in range(slices + 1)]


def _wall(part, facade, width, z0, z1, depth, openings):
    """Skin both sides, then join the perimeter and the complete opening reveals."""
    panels = []
    cursor, levels = -width / 2, []
    for opening in sorted(openings):
        _, _, sill, _, _ = opening
        head = _head(opening)
        left, high_left = head[0]
        panels.append([(cursor, z0), (left, z0), (left, sill), (left, high_left),
                       (left, z1), (cursor, z1), *((cursor, z) for z in reversed(levels))])
        right, high_right = head[-1]
        panels.append([(left, z0), (right, z0), (right, sill), (left, sill)])
        panels.append([*head, (right, z1), (left, z1)])
        cursor = right
        levels = [sill, high_right]
    panels.append([(cursor, z0), (width / 2, z0), (width / 2, z1), (cursor, z1),
                   *((cursor, z) for z in reversed(levels))])
    vertices = {}
    faces = []
    boundary = set()

    def index(uv, offset):
        return vertices.setdefault((*uv, offset), len(vertices))

    for panel in panels:
        front = tuple(index(uv, 0) for uv in panel)
        back = tuple(index(uv, depth) for uv in panel)
        faces.extend((front, tuple(reversed(back))))
        for a, b in _edges(panel):
            if (b, a) in boundary:
                boundary.remove((b, a))
            else:
                boundary.add((a, b))
    for a, b in sorted(boundary):
        faces.append((index(b, 0), index(a, 0), index(a, depth), index(b, depth)))
    part.solid([_point(*facade, u, v, z) for u, z, v in vertices], faces)


def _infill(panes, frames, facade, opening, setback=.24, sill_trim=True, mullion=True):
    center, width, sill, spring, arch = opening
    angle = facade[2]
    # Place glass into the reveal, beyond the wall face and behind the sash.
    height = spring + arch - sill
    panes.box(_point(*facade, center, setback + .0325, sill + height / 2),
              (width + .045, .065, height + .045), angle)
    if sill_trim:
        frames.box(_point(*facade, center, .035, sill - .085),
                   (width + .30, .35, .16), angle)
    if mullion:
        frames.box(_point(*facade, center, setback - .065, (sill + spring + arch) / 2),
                   (.075, .10, spring + arch - sill), angle)
        if spring - sill > .7:
            frames.box(_point(*facade, center, setback - .045, sill + (spring - sill) * .60),
                       (width + .03, .095, .075), angle)


def _arch_trim(part, facade, opening, thick, segments=7, front=-.15, back=.04):
    center, width, sill, spring, rise = opening
    r = width / 2
    for i in range(segments):
        a, b = pi * i / segments + .018, pi * (i + 1) / segments - .018
        profile = [(center + rx * cos(t), spring + rz * sin(t))
                   for rx, rz, t in ((r, rise, b), (r, rise, a),
                                     (r + thick, rise + thick, a), (r + thick, rise + thick, b))]
        _section(part, *facade, profile, front, back)
    for sign in (-1, 1):
        part.box(_point(*facade, center + sign * (r + thick / 2), (front + back) / 2,
                        (sill + spring) / 2), (thick, back - front, spring - sill), facade[2])


def _sides(x, y, width, depth, corner=.025):
    return (((x, y - depth / 2, 0), width),
            ((x + width / 2, y, pi / 2), depth - corner),
            ((x, y + depth / 2, pi), width),
            ((x - width / 2, y, -pi / 2), depth - corner))


def _disc(part, facade, u, z, radius, front, back, sides=24):
    profile = [(u + radius * cos(i * tau / sides), z + radius * sin(i * tau / sides))
               for i in range(sides)]
    _section(part, *facade, profile, front, back)
