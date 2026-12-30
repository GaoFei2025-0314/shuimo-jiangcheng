"""Swept hip roofs. Project the tile rows up each slope, clipping them at the hips."""

from math import cos, pi, sin, tan
from mathutils import Vector
from tower import raised_inscription


def strip(part, rows, reverse=False):
    """Skin an ordered grid. Adjacent strips share the same boundary samples."""
    n = len(rows[0])
    faces = []
    for j in range(len(rows) - 1):
        for i in range(j * n, (j + 1) * n - 1):
            face = (i, i + 1, i + 1 + n, i + n)
            faces.append(face[::-1] if reverse else face)
    part.solid([p for row in rows for p in row], faces)


def moulding(part, line, width, height):
    """Continuous convex cap across a curved ridge, with a foot sunk into the tiles."""
    across = line[-1] - line[0]
    side = Vector((across.y, -across.x, 0)).normalized() * (width / 2)
    section = ((-1, -0.35), (-1, 0.48), (0, 1), (1, 0.48), (1, -0.35))
    rows = [[p + side * dx + Vector((0, 0, dz * height)) for dx, dz in section] for p in line]
    n = len(section)
    faces = [tuple(range(n)), tuple(reversed(range(n * (len(line) - 1), n * len(line))))]
    for j in range(len(line) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            faces.append((a, a + n, b + n, b))
    part.solid([p for row in rows for p in row], [face[::-1] for face in faces])


def swept(
    site,
    label,
    web,
    x,
    y,
    eave,
    span,
    inner,
    rise,
    kick,
    *,
    tile="patina",
    ridge="glaze",
    fascia="plaster",
    soffit="stone",
    sides=4,
    thickness=0.2,
    pitch=0.245,
    wing=0,
    compact=False,
    wall_plate=None,
):
    """Outer and inner dimensions are across flats. The inner throat receives the next storey."""
    skin = site.part(label + " · 筒瓦", tile)
    edge = site.part(label + " · 连檐", fascia)
    ceiling = site.part(label + " · 檐底", soffit)
    ribs = site.part(label + " · 垂脊", ridge)
    cols = (-1, -0.8, -0.5, 0, 0.5, 0.8, 1) if web else tuple(i / 14 for i in range(-14, 15))
    steps = (0, 0.37, 0.70, 1) if web else tuple(i / 10 for i in range(11))
    if web and compact:
        # Small roofs in a compound. Retain the lifted tips and the concave slope.
        cols, steps = (-1, -0.687, 0, 0.687, 1), (0, 0.555, 1)
    for i in range(sides):
        angle = i * 2 * pi / sides
        across = Vector((cos(angle), sin(angle), 0))
        out = Vector((sin(angle), -cos(angle), 0))
        a, b = span[i % 2] / 2, span[1 - i % 2] / 2
        c, d = inner[i % 2] / 2, inner[1 - i % 2] / 2
        if sides != 4:
            a *= tan(pi / sides)
            c *= tan(pi / sides)

        def point(u, t, dz=0):
            # A wing roof returns into the taller central structure at its inner end.
            along = across.x * u + out.x
            curl = kick * min(1, max(0, 1 + wing * along))
            z = eave + rise * (0.34 * t + 0.66 * t * t) + curl * abs(u) ** 4 * (1 - t) ** 3
            return Vector((x, y, z + dz)) + across * ((a + (c - a) * t) * u) + out * (b + (d - b) * t)

        high = [[point(u, t) for u in cols] for t in steps]
        low = [[q - Vector((0, 0, thickness)) for q in row] for row in high]
        strip(skin, high)
        strip(ceiling, low, True)
        strip(edge, [low[0], high[0]])
        strip(ceiling, [high[-1], low[-1]])
        if wall_plate:
            # Tie the head beam to the *sampled* underside, even at a turned-up hip.
            # Adjacent skirts meet on the hips, at the same fraction of the run.
            part, fraction, bottom = wall_plate
            j = next(i for i, end in enumerate(steps[1:]) if fraction <= end)
            mix = (fraction - steps[j]) / (steps[j + 1] - steps[j])
            rim = [p.lerp(q, mix) + Vector((0, 0, thickness * 0.4)) for p, q in zip(low[j], low[j + 1])]
            strip(part, [[Vector((p.x, p.y, bottom)) for p in rim], rim])
        tip = [row[0] for row in high]
        moulding(ribs, tip, 0.94 * thickness, 0.97 * thickness)
        if kick > 0.36 and wing * (out.x - across.x) >= 0:
            # A short returned tip, turned up beyond the tiles.
            foot = tip[0] + Vector((0, 0, 0.07))
            toe = foot + out * 0.10 - across * 0.10 + Vector((0, 0, thickness * 1.4))
            ribs.beam(foot, toe, thickness * 0.76)
        if web:
            continue
        n = max(2, round(a / pitch))
        rolls = site.part(label + " · 瓦垄与滴水", tile)
        rafters = site.part(label + " · 椽头", fascia)
        for j in range(1 - n, n):
            pos = a * j / n
            end = min(1, (a - abs(pos)) / max(0.001, a - c))
            line = [point(pos / (a + (c - a) * t), t, 0.009) for t in (k * end / 9 for k in range(10))]
            line[0] += out * 0.055
            moulding(rolls, line, pitch * 0.48, pitch * 0.23)
            # Exposed rafter tails use the same compounding corner lift as the surface.
            t = min(0.31, end * 0.95)
            start = point(pos / a, 0, -thickness - 0.042) + out * 0.018
            stop = point(pos / (a + (c - a) * t), t, -thickness - 0.042)
            rafters.beam(start, stop, pitch * 0.53, pitch * 0.49)


def tablet(
    site,
    web,
    title,
    center,
    w,
    h,
    *,
    side=0,
    face="plaqueInk",
    trim="bronze",
    letters="plaqueGold",
    vertical=False,
):
    """A projecting sign; coordinates are relative to the front before rotation about the site."""
    x, y, z = center
    angle = side * pi / 2

    def box(part, dx, dy, dz, width, depth, height):
        a, b = x + dx, y + dy
        part.box(
            (a * cos(angle) - b * sin(angle), a * sin(angle) + b * cos(angle), z + dz),
            (width, depth, height),
            angle,
        )

    frame = site.part(title + " · 匾框", trim)
    box(frame, 0, 0.07, 0, w, 0.18, h)
    rim = min(w, h) * 0.072
    box(site.part(title + " · 匾心", face), 0, -0.023, 0, w - 2 * rim, 0.045, h - 2 * rim)
    if not web:
        # Stop the horizontal trim at the inside faces of the upright strips.
        inset, strip_width = rim * 1.28, rim * 0.25
        for sign in (-1, 1):
            box(frame, (w * 0.5 - inset) * sign, -0.05, 0, strip_width, 0.024, h - 2 * rim)
            box(frame, 0, -0.05, (h * 0.5 - inset) * sign,
                w - 2 * inset - strip_width, 0.024, strip_width)
    pitch = ((h if vertical else w) - 4 * rim) / len(title)
    em = min(pitch, (w if vertical else h) - 3 * rim)
    # Keep the glyph face 74 mm proud of the origin. Its back now keys
    # 1.5 mm into the panel at 45.5 mm, including vertically set characters.
    raised_inscription(
        site.part(title + " · 题字", letters),
        title,
        side,
        y - 0.059,
        z,
        pitch,
        em * 0.00096,
        0.015,
        center_x=x,
        vertical=vertical,
        face_only=web,
    )


def dougong(part, x, y, z, height, web):
    """Alternating transverse arms and projecting blocks above a column or beam."""

    def block(dx, dy, dz, w, d, h):
        part.box((x + height * dx, y + height * dy, z + height * dz), (height * w, height * d, height * h))

    block(0, 0, 0.109, 0.35, 0.4, 0.233)
    block(0, 0, 0.34, 0.81, 0.234, 0.257)
    block(0, 0, 0.55, 0.235, 1.51, 0.225)
    block(0, 0, 0.79, 1.08, 0.35, 0.278)
    block(0, 0, 0.927, 0.293, 1.94, 0.146)
    if web:
        return
    for sign in (-1, 1):
        block(0.307 * sign, 0, 0.501, 0.192, 0.365, 0.233)
        block(0.446 * sign, 0, 0.93, 0.178, 0.283, 0.212)
        block(0, 0.671 * sign, 0.719, 0.4, 0.175, 0.194)
        block(0, 0.59 * sign, 0.81, 0.915, 0.207, 0.155)
        for other in (-1, 1):
            block(0.375 * other, 0.589 * sign, 0.941, 0.197, 0.305, 0.148)


def gable_roof(
    site,
    label,
    web,
    x,
    y,
    base,
    width,
    depth,
    rise,
    *,
    tile="patina",
    ridge="bronze",
    gable="enamelWhite",
    thickness=0.16,
    pitch=0.248,
    turn=0.16,
):
    """A pitched roof with solid triangular end walls and a lifted ridge."""
    skin = site.part(label + " · 坡瓦", tile)
    caps = site.part(label + " · 正脊", ridge)
    end = site.part(label + " · 山花", gable)

    # Position the end walls just inside the verge board.
    def point(u, v):
        t = 1 - abs(v)
        z = base + rise * (t * 0.72 + t * t * 0.28) + turn * abs(u) ** 5 * t
        return Vector((x + u * width / 2, y + v * depth / 2, z))

    us = [-1, -0.74, 0, 0.74, 1] if web else [i / 14 for i in range(-14, 15)]
    steps = (0, 0.5, 1) if web else tuple(i / 8 for i in range(9))
    for sign in (-1, 1):
        rows = [[point(u, sign * (1 - t)) for u in us] for t in steps]
        underside = [[v - Vector((0, 0, thickness)) for v in row] for row in rows]
        strip(skin, rows, reverse=sign > 0)
        strip(end, underside, reverse=sign < 0)
        strip(skin, [underside[0], rows[0]], reverse=sign > 0)
        for idx in (0, -1):
            edge = [row[idx] for row in rows]
            strip(skin, [edge, [row[idx] for row in underside]], reverse=(idx == 0) == (sign < 0))
            moulding(caps, edge, thickness * 1.04, thickness * 0.91)
        if not web:
            n = max(2, round(width / pitch))
            for j in range(1, n):
                line = [point(j * 2 / n - 1, sign * (1 - t)) + Vector((0, 0, 0.012)) for t in steps]
                moulding(skin, line, pitch * 0.48, pitch * 0.22)
        # Fill the gable to the tile underside. Work in YZ and extrude along X.
        edge = [point(sign * 0.965, v) for v in (-1, -0.5, 0, 0.5, 1)]
        shape = [(p.y, p.z - thickness * 0.72) for p in edge[::-1]]
        shape.extend([(y - depth / 2, base - thickness), (y + depth / 2, base - thickness)])
        n = len(shape)
        end.solid(
            [(x + sign * width * 0.4825 + dx, py, z) for dx in (-0.067, 0.067) for py, z in shape],
            [
                tuple(reversed(range(n))),
                tuple(range(n, n * 2)),
                *((i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)),
            ],
        )
        lip = point(sign, 0)
        if turn:
            caps.beam(lip, lip + Vector((sign * 0.106, 0, turn * 1.5)), thickness * 1.26)
    moulding(caps, [point(u, 0) for u in us], thickness * 1.68, thickness * 1.4)


def xieshan(
    site,
    label,
    web,
    x,
    y,
    eave,
    span,
    throat,
    rise,
    kick,
    *,
    tile="patina",
    ridge="bronze",
    fascia="ink",
    soffit="plaster",
    thickness=0.17,
    pitch=0.251,
    compact=False,
):
    """Single hip-and-gable roof. Both slopes share the same shoulder, including the soffit."""
    hip = rise * 0.431
    swept(
        site,
        label,
        web,
        x,
        y,
        eave,
        span,
        throat,
        hip,
        kick,
        compact=compact,
        tile=tile,
        ridge=ridge,
        fascia=fascia,
        soffit=soffit,
        thickness=thickness,
        pitch=pitch,
    )
    gable_roof(
        site,
        label,
        web,
        x,
        y,
        eave + hip,
        *throat,
        rise - hip,
        tile=tile,
        ridge=ridge,
        thickness=thickness,
        pitch=pitch,
        turn=0.125 * kick,
    )
