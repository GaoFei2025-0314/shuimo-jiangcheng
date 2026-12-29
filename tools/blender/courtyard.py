"""院落和校园 · shared fittings placed in each building's local metre frame."""

from math import atan2, cos, pi, sin, tau

from mathutils import Vector

from gardens import Assembly, arcade_body, elevation_prism, slab, voussoirs
from mesh import Part, placement
from park_paifang import guardians
from roofwork import dougong, moulding, strip


def foundation(name, width, depth, *, x=0, y=0, bottom=-6, stone="granite"):
    """Continue the paving into the map terrain. The study exporter trims its buried depth."""
    paving = Part(name + " / 石坪 · 地台", stone)
    slab(paving, x, y, width, depth, bottom, 0.04)
    paving.finish()["terrain_skirt"] = True


def repeat(unit, poses):
    """Instantiate a multi-material architectural detail from a single prototype."""
    for part in unit.parts.values():
        part.instance(poses)


def pane(part, web, x, z, width, height, front, thickness):
    """-Y face of a glazed or carved panel. 'front' is the projection from the wall."""
    if web:
        part.solid(
            [(x + dx * width / 2, -front, z + dz * height / 2)
             for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
            [(0, 1, 2, 3)],
        )
    else:
        part.box((x, thickness / 2 - front, z), (width, thickness, height))


def opening(x, y, z, width, height, angle=0):
    return placement((x, y, z), angle, (width, 1, height))


def casements(name, web, poses, *, frame="wtSash", glass="deepGlass",
              columns=3, rows=4, margin=False, sill="stone"):
    """One unit-width, unit-height sash. Reuse the frame and light divisions on all faces."""
    unit = Assembly(name)
    light = unit.part("窗扇 · 玻璃", glass)
    bars = unit.part("窗扇 · 细棂", frame)
    pane(light, web, 0, 0, 1, 1, 0.064, 0.085)
    if not web:
        for x in (-0.493, 0.493):
            pane(bars, False, x, 0, 0.04, 1.012, 0.124, 0.11)
        for z in (-0.492, 0.492):
            pane(bars, False, 0, z, 1.02, 0.026, 0.119, 0.11)
    if margin:
        for sign in (-1, 1):
            pane(bars, web, sign * 0.394, 0, 0.036, 0.96, 0.117, 0.071)
            pane(bars, web, 0, sign * 0.428, 0.965, 0.023, 0.121, 0.074)
    nx, nz = (min(columns, 2), min(rows, 2)) if web else (columns, rows)
    for i in range(1, nx):
        pane(bars, web, i / nx - 0.5, 0, 0.042 if web else 0.028, 0.99, 0.105, 0.055)
    for i in range(1, nz):
        pane(bars, web, 0, i / nz - 0.5, 0.99, 0.036 if web else 0.019, 0.108, 0.055)
    if sill:
        unit.part("窗扇 · 窗槛", sill).box((0, -0.096, -0.519), (1.13, 0.238, 0.052))
    repeat(unit, poses)


def brackets(name, web, poses, height, timber="stone"):
    bracket = Part(name + " / 檐下 · 斗栱", timber)
    if web:
        for z, x, y, depth in ((0.16, 0.49, 0.65, 0.33), (0.49, 0.303, 1.691, 0.364),
                               (0.807, 1.061, 0.424, 0.386)):
            bracket.box((0, 0, height * z), (x * height, y * height, depth * height))
    else:
        dougong(bracket, 0, 0, 0, height, web)
    bracket.instance(poses)


def arch(site, label, web, x, y, width, base, spring, radius, height, *, wall="enamelWhite",
         stone="granite", depth=0.659, trim=0.234, closed=False, door="qcRed"):
    """Roman arch through masonry. Pair the ring on the outer face with an inset pair of doors."""
    arcade_body(site.part(label + " · 券墙", wall), x, width, y, y + depth, base, spring, radius * 2, height)
    masonry = site.part(label + " · 拱券", stone)
    for direction in (-1, 1):
        slab(masonry, x + direction * (radius + trim / 2), y - 0.058, trim, 0.152, base, spring)
        if not web:
            for j in range(1, 5):
                z = base + j * (spring - base) / 5
                masonry.box((x + direction * (radius + trim / 2), y - 0.135, z),
                            (trim * 1.01, 0.019, 0.027))
    voussoirs(masonry, x, y, spring, radius, depth=0.133, width=trim)
    if not closed:
        return
    leaves = site.part(label + " · 朱门", door)
    handle = site.part(label + " · 门环", "bronze")
    plane = y + depth * 0.37
    outline = [(x - radius, base), (x + radius, base)]
    outline += [(x + radius * cos(pi * i / 12), spring + radius * sin(pi * i / 12)) for i in range(13)]
    elevation_prism(leaves, outline, plane, plane + 0.119)
    head = spring + radius
    slab(site.part(label + " · 门缝", "qcScreen"), x, plane, 0.028, 0.027, base, head)
    for sign in (-1, 1):
        px, z = x + sign * radius * 0.238, base + (head - base) * 0.504
        r = radius * 0.125
        handle.box((px, plane - 0.027, z + r), (r * 1.47, 0.105, r * 1.58))
        if web:
            continue
        for i in range(12):
            a, b = tau * i / 12, tau * (i + 1) / 12
            handle.beam((px + r * cos(a), plane - 0.084, z + r * sin(a)),
                        (px + r * cos(b), plane - 0.084, z + r * sin(b)), 0.023)
        for row in (base + 0.537, spring + 0.297):
            for k in range(3):
                handle.box((x + sign * radius * (0.169 + 0.232 * k), plane, row), (0.044, 0.063, 0.044))


def stone_lions(name, web, x, y, z, size):
    pair = Assembly(name)
    guardians(pair, 0, web)
    for part in pair.parts.values():
        part.key = "wtStone"
    foot = pair.part("石狮 · 座", "granite")
    slab(foot, 0, -0.967, 0.797, 0.82, -0.421, 0.018)
    slab(foot, 0, -0.967, 0.869, 0.876, -0.48, -0.37)
    repeat(pair, [placement((s * x, y + 0.967 * size, z + 0.47 * size),
                            scale=(size,) * 3) for s in (-1, 1)])


def coping(site, label, web, x, y, z, width, depth, rise, *, curl=0.117, tile="qcSlate", pitch=0.143):
    """Shallow pitched cap for a projecting parapet. The return rises towards each end."""
    skin = site.part(label + " · 瓦披", tile)
    cap = site.part(label + " · 脊条", "ink")
    n = 3 if web else 12
    cols = [i / n for i in range(-n, n + 1)]
    steps = (0, 0.55, 1) if web else (0, 0.293, 0.529, 0.751, 1)

    def at(u, v):
        return Vector((x + width * u / 2, y + depth * v / 2,
                       z + rise * (1 - abs(v))**1.43 + curl * u**6))

    for side in (-1, 1):
        top = [[at(u, side * (1 - t)) for u in cols] for t in steps]
        low = [[p - Vector((0, 0, 0.099)) for p in row] for row in top]
        strip(skin, top, side > 0)
        strip(skin, low, side < 0)
        strip(cap, [low[0], top[0]], side > 0)
        for i in (0, -1):
            edge = [row[i] for row in top]
            strip(cap, [edge, [row[i] for row in low]], (i == 0) == (side < 0))
            moulding(cap, edge, 0.118, 0.136)
        if not web:
            count = round(width / pitch)
            for i in range(1, count):
                path = [at(2 * i / count - 1, side * (1 - t)) for t in steps]
                moulding(skin, path, pitch * 0.509, pitch * 0.301)
    moulding(cap, [at(u, 0) for u in cols], 0.173, 0.173)


def crest(name, web, x, y, z, length, height, *, tile="ink", trim="qcSlate"):
    """Pierced ridge ends, with small upturned scrolls above a solid stone seat."""
    unit = Assembly(name)
    body = unit.part("正脊 · 鸱吻", tile)
    face = unit.part("正脊 · 回纹", trim)
    n = 8 if web else 20
    slab(body, 0, 0, 0.661, 0.445, -0.331, 0.326)

    def ring(r, offset):
        return [(r * cos(tau * i / n), offset, 0.456 + r * sin(tau * i / n)) for i in range(n + 1)]

    for sign in (-1, 1):
        d = sign * 0.224
        strip(body, [ring(0.416, d), ring(0.167, d)], reverse=sign > 0)
        if not web:
            strip(face, [ring(0.329, d * 1.067), ring(0.234, d * 1.067)], reverse=sign > 0)
            for r, direction in ((0.329, 1), (0.234, -1)):
                strip(face, [ring(r, d * 0.958), ring(r, d * 1.067)], reverse=direction * sign > 0)
    strip(body, [ring(0.416, -0.224), ring(0.416, 0.224)], reverse=True)
    strip(body, [ring(0.167, -0.224), ring(0.167, 0.224)])
    for i in (-1, 0, 1):
        body.beam((i * 0.214, 0, 0.666), (i * 0.32, 0, 0.987 - abs(i) * 0.116), 0.137, 0.168)
    repeat(unit, [placement((x + sign * length / 2, y, z), scale=(height,) * 3) for sign in (-1, 1)])


def crest_tips(name, web, x, y, z, width, depth, height, *, tile="ink", trim="bronze"):
    """Thin raised tips in the plane of the hips, at the actual four corners of the eave."""
    unit = Assembly(name)
    outline = [(-0.455, -0.397), (-0.096, -0.092), (-0.154, 0.168), (-0.372, 0.297),
               (-0.061, 0.253), (-0.018, 0.569), (0.083, 0.629), (0.186, 0.651),
               (0.254, 0.491), (0.083, 0.534), (0.119, 0.113), (0.464, 0.317),
               (0.239, 0.039), (0.124, -0.094), (-0.253, -0.468)]
    elevation_prism(unit.part("翼角 · 蹲兽", tile), outline[::-1], -0.115, 0.115)
    if not web:
        eye = unit.part("翼角 · 点睛", trim)
        for s in (-1, 1):
            eye.box((0.124, s * 0.117, 0.599), (0.049, 0.031, 0.05))
    repeat(unit, [placement((x + sx * width / 2, y + sy * depth / 2, z),
                            atan2(sy, sx),
                            (height,) * 3) for sx in (-1, 1) for sy in (-1, 1)])


def tile_lines(name, x, y, eave, span, throat, rise, kick, *, color="cityRoof", spacing=0.371):
    """Fine cap lines for a map-scale hip, clipped where each row meets a diagonal ridge."""
    for axis in range(2):
        face = Part(name + " / 瓦垄 · 出檐", color)
        a, b = span[axis] / 2, span[1 - axis] / 2
        c, d = throat[axis] / 2, throat[1 - axis] / 2
        count = round(a / spacing)
        for i in range(1 - count, count):
            u = a * i / count
            stop = min(1, (a - abs(u) - 0.036) / max(0.001, a - c))
            rows = []
            for t in (0, 0.37, 0.70, 1):
                t = min(stop, t)
                w = a + t * (c - a)
                v = -b + t * (b - d)
                h = eave + rise * (0.34 * t + 0.66 * t**2) + kick * (u / w)**4 * (1 - t)**3
                rows.append([(u - 0.079, v, h - 0.034), (u, v, h + 0.059), (u + 0.079, v, h - 0.034)])
                if t == stop:
                    break
            strip(face, rows)
        face.instance([placement((x, y, 0), (axis + i) * pi / 2) for i in (0, 2)])


def beam_ends(part, x, y, z, width, height, depth):
    """Arched spandrels at each end of a straight timber lintel."""
    half = width / 2
    inset = min(half * 0.412, height * 1.629)
    outline = [(-half, 0), (half, 0), (half, -height)]
    for sign in (1, -1):
        path = [(sign * (half - inset * u), -height * v) for u, v in (
            (0.336, 1), (0.444, 0.766), (0.553, 0.626), (0.729, 0.517), (1, 0.487))]
        outline.extend(path[::sign])
    outline.append((-half, -height))
    elevation_prism(part, [(x + u, z + v) for u, v in reversed(outline)], y - depth / 2, y + depth / 2)
