"""Shared drawing operations for the railway and industrial sites, in metres."""

from math import pi

from civic import _head, _opening, _section
from gardens import Assembly, slab
from mesh import Part, placement


def ground(label, width, depth, *, x=0, y=0, level=.055, material="stone"):
    base = Part(label, material)
    slab(base, x, y, width, depth, -10, level)
    obj = base.finish()
    obj["terrain_skirt"] = True
    return obj


def copies(kit, poses):
    """Keep related castings editable and linked across all elevations."""
    for part in kit.parts.values():
        part.instance(poses)


def sides(x, y, width, depth):
    return (placement((x, y - depth / 2, 0)),
            placement((x + width / 2, y, 0), pi / 2),
            placement((x, y + depth / 2, 0), pi),
            placement((x - width / 2, y, 0), -pi / 2))


def sash(label, poses, width, sill, spring, rise, web, *, trim="jhTrim", frame="jhWindow",
         glass="deepGlass", thickness=.105, door=False):
    """Segmental or round-headed sash. Positions refer to the masonry face."""
    kit = Assembly(label)
    panes = kit.part("玻璃", glass)
    case = kit.part("石套", trim)
    bars = kit.part("窗格", frame)
    r = width / 2
    opening = _opening(0, width, sill, spring, rise)
    arc = _head(opening, 5 if web else 16)
    _section(panes, 0, 0, 0, [(-r, sill), (r, sill), *reversed(arc)], -.033, .04)
    if not door:
        case.box((0, -.058, sill - .052), (width + .27, .25, .115))
    bars.box((0, -.052, (sill + spring) / 2), (.063, .072, spring - sill))
    bars.box((0, -.061, spring - .035), (width, .091, .086))
    if not web:
        for sign in (-1, 1):
            case.box((sign * (r + thickness / 2), -.033, (sill + spring) / 2),
                     (thickness, .179, spring - sill + .018))
        head = _head(_opening(0, width + thickness * 2, sill, spring, rise + thickness), 16)
        if rise:
            _section(case, 0, 0, 0, [*arc, *reversed(head)], -.125, .026)
            for i in range(4, 13, 4):
                x, z = arc[i]
                bars.beam((0, -.061, spring), (x, -.061, z), .038)
            case.box((0, -.056, spring + rise + .088), (.157, .205, .217))
        else:
            case.box((0, -.056, spring + .062), (width + 2 * thickness, .18, .133))
        for i in range(1, 5):
            bars.box((0, -.044, sill + (spring - sill) * i / 5), (width, .039, .033))
        if width > 1.08:
            for sign in (-1, 1):
                bars.box((sign * r / 2, -.047, (sill + spring) / 2), (.032, .044, spring - sill))
    if door:
        for sign in (-1, 1):
            bars.box((sign * width / 4, -.042, sill + .29), (width * .463, .069, .58))
    copies(kit, poses)


def ribbon(part, path, width, depth=None):
    """Extrude a rectangular section along a nonvertical three-dimensional rail."""
    from mathutils import Vector

    from gardens import loft

    points = [Vector(p) for p in path]
    rings = []
    for i, point in enumerate(points):
        direction = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        side = direction.cross(Vector((0, 0, 1))).normalized()
        normal = direction.cross(side)
        rings.append([point + side * (u * width / 2) + normal * (v * (depth or width) / 2)
                      for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    loft(part, rings)


def shell(part, grid, depth):
    """Solid sheet between sampled XY rows. Positive depth lies below the design surface."""
    m, n = len(grid), len(grid[0])
    size = m * n
    top = [tuple(point) for row in grid for point in row]
    bottom = [(x, y, z - depth) for x, y, z in top]
    faces = []
    for j in range(m - 1):
        for i in range(n - 1):
            k = j * n + i
            quad = (k, k + 1, k + n + 1, k + n)
            faces.extend((quad, tuple(p + size for p in reversed(quad))))
    border = [*range(n - 1), *range(n - 1, size - 1, n), *range(size - 1, size - n, -1),
              *range(size - n, 0, -n)]
    for i, j in zip(border, [*border[1:], border[0]]):
        faces.append((i, i + size, j + size, j))
    part.solid(top + bottom, faces)


def lettering(part, text, x, y, z, width, height, depth):
    """Fit a short Latin legend in the elevation plane, using Blender's built-in font."""
    import bpy

    font = bpy.data.curves.new("Station lettering", 'FONT')
    font.body = text
    font.space_character = 1.132
    font.resolution_u = 3
    font.extrude = .037
    obj = bpy.data.objects.new("Station lettering", font)
    bpy.context.collection.objects.link(obj)
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    try:
        axes = list(zip(*(tuple(v.co) for v in mesh.vertices)))
        centers = [(min(row) + max(row)) / 2 for row in axes]
        scale = [target / (max(row) - min(row)) for row, target in zip(axes, (width, height, depth))]
        points = []
        for vert in mesh.vertices:
            u, v, h = [(value - c) * s for value, c, s in zip(vert.co, centers, scale)]
            points.append((x + u, y - h, z + v))
        part.solid(points, [p.vertices for p in mesh.polygons])
    finally:
        evaluated.to_mesh_clear()
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.curves.remove(font)
