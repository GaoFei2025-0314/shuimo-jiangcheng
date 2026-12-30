"""Chu Tiantai on Moshan. The stairs face -Y and the main axis runs through x=0."""
import json
from math import cos, pi, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

from gardens import Assembly, circular, elevation_prism, loft, rails, slab
from mesh import Part, compute_weighted_loop_normals, placement
from tower import raised_inscription, turn


# Metres above the entrance platform. The local Y axis runs uphill.
PLATFORM = 3.68
AXIS = 4.15
WINGS = 25.2
BOARD_Y = AXIS - 3.70
BOARD_Z = 33.535
DETAILS = (
    ("phoenix", "屋脊与铜凤", (0, AXIS, 37.23), (.53, -1., .098), 6.72),
    ("plaque", "五层题匾与檐铃", (0, BOARD_Y, BOARD_Z), (-.045, -1, -.095), 10.9),
)

# Retopology of the Tripo multiview mesh (GLB ab74d590fd18). The +X face
# is the entrance. Section coordinates are lateral distance from Y=.022 and
# elevation in the imported Z-up unit mesh. Keep the intact half and mirror it.
STONE_EDGE = (
    (.125, -.1535), (.1474, -.1539), (.1697, -.1548), (.1921, -.1559),
    (.2145, -.1599), (.2368, -.1626), (.2592, -.1694), (.2815, -.1779),
    (.3039, -.1890), (.3263, -.2041), (.3486, -.2188), (.371, -.2377),
)
# Paired samples along the barrel crown, taken ahead of the terrace.
VAULT_EDGE = ((0, -.1814), (.0145, -.1815), (.0436, -.1916), (.0727, -.2190))


def approach(site, detail):
    terrace = site.part("章华台 · 叠砌台基", "stone")
    slab(terrace, 0, .8, 28.6, 26.6, -5.65, 1.02)
    slab(terrace, 0, 1, 26.6, 24.72, 1.02, 2.4)
    slab(terrace, 0, 1, 24.1, 21.52, 2.4, PLATFORM)
    for sign in (-1, 1):
        slab(terrace, sign * 13.06, 4.6, 2.12, 12.82, 1.02, PLATFORM)
    steps = site.part("磨山中轴 · 登台石阶", "stone")
    slab(steps, 0, -16.68, 8.3, 1.12, .04, 1.1)
    # Each tread bears on the ground even in the standalone gallery render.
    tread = Part("磨山中轴 · 踏步", "stone")
    slab(tread, 0, .5, 7.28, 1, 0, 1)
    placements = []
    for y, run, bottom, top, count in ((-24.52, 7.3, .42, 1.1, 9), (-16.13, 6.48, 1.1, 3.7, 13)):
        depth = run / count
        for i in range(count):
            height = bottom + (top - bottom) * (i + 1) / count
            placements.append(placement((0, y + depth * i, 0), 0, (1, depth, height)))
    stairs = Part("磨山中轴 · 石栏", "stone")
    rails(stairs, [(0, -24.52, .42), (0, -17.22, 1.1), (0, -16.13, 1.1), (0, -9.65, 3.7)],
          height=.85, pitch=1.8, width=.2)

    # The layered terrace ends expose dressed coping above the rough retaining courses.
    coping = detail.part("章华台 · 台沿压顶", "plaster")
    for y, span, z in ((-12.37, 28.27, 1.02), (-11.22, 26.33, 2.4), (-9.59, 23.94, PLATFORM)):
        for sign in (-1, 1):
            slab(coping, sign * (span / 2 + 3.5) / 2, y, span / 2 - 3.5, .29, z - .18, z + .045)
            slab(coping, sign * 3.55, y, .48, .46, z - .10, z + .18)

    # Low stone balustrades follow the terrace drop and stop short of the central stair.
    parapet = Part("章华台 · 石栏", "stone")
    slab(parapet, 0, 0, .23, .24, 0, .87)
    slab(parapet, 0, 0, .28, .28, .87, .95)
    for z in (.23, .71):
        parapet.box((.5, 0, z), (1, .15, .115))
    spans = []
    for a, b, y in ((-11.76, -3.48, -9.47), (3.48, 11.76, -9.47)):
        for i in range(5):
            spans.append(placement((a + (b - a) * i / 5, y, PLATFORM), 0, ((b - a) / 5, 1, 1)))
    for x in (-11.76, 11.76):
        for i in range(5):
            spans.append(placement((x, -9.47 + 1.73 * i, PLATFORM), pi / 2, (1.73, 1, 1)))
    for i in range(14):
        spans.append(placement((11.76 - 1.68 * i, 11.29, PLATFORM), pi, (1.68, 1, 1)))
    sides = [placement((x, 0, 0)) for x in (-3.48, 3.48)]
    return tread.instance(placements) + stairs.instance(sides, "near") + parapet.instance(spans, "near")


def tail_scrolls(bases):
    """Repeated cast scrolls follow the outer feathers of the two lakeside markers."""
    feather = Part("凤标 · 卷羽", "glaze", smooth_angle=46)
    line = Part("凤标 · 卷羽阴纹", "ink", local_frame="micro")
    outline = [(-.28, -.03), (-.13, -.20), (.17, -.16), (.29, .07), (.21, .36),
               (-.13, .72), (-.12, .43), (-.31, .20)]
    elevation_prism(feather, outline, -.15, .15)
    spiral = [(.16, .34), (-.11, .29), (-.2, .11), (-.14, -.03),
              (.04, -.07), (.15, .04), (.10, .15), (0, .14)]
    for y in (-.15, .15):
        for (x, z), (u, h) in zip(spiral, spiral[1:]):
            line.beam((x, y, z), (u, y, h), .054)
    curls = []
    for base in bases:
        for x, y, z, tilt in ((-1.94, 0, 6.67, -.34), (-.52, -.16, 6.6, -.08),
                              (.86, -.35, 6.38, .21), (2.07, -.44, 5.79, .48),
                              (2.97, -.48, 5.05, .76), (3.30, -.51, 4.07, 1.06)):
            curls.append(base @ placement((x, y, z)) @ Matrix.Rotation(tilt, 4, "Y"))
    return feather.instance(curls, "near") + line.instance(curls, "near")


def phoenix_casting():
    data = json.loads(Path(__file__).with_name("chutian_phoenix.json").read_text())
    casting = Part("楚天台 · 铜凤", "glaze", smooth_angle=76)
    casting.solid(data["vertices"], data["faces"])
    return casting


class PhoenixGate:
    """磨山 · 双凤标"""

    # The same casting is repeated on opposing plinths. Register a single
    # unscaled-aspect scan against the right bird, at the top of its bronze foot.
    REFERENCE = (6.82 * .75, 90, (5.1, 0, 1.26))
    DIRECTION = (.19, -1, .23)
    DETAILS = (("scroll", "铜凤与卷羽", (4.15, 0, 3.84), (.28, -1, .15), 7.27),)


def foothill(web=False):
    """A separate gate at the lower end of the trail, placed at terrain height by the map."""
    site = Assembly("磨山凤标")
    stone = site.part("凤标 · 石座", "stone")
    stand = site.part("凤标 · 铜座", "ink")
    bases = []
    for sign in (-1, 1):
        x = sign * 4.25
        slab(stone, x, 0, 1.64, 1.64, -.12, .22)
        slab(stone, x, 0, 1.36, 1.36, .22, .87)
        slab(stone, x, 0, 1.51, 1.51, .87, 1.03)
        circular(stand, x, 0, [(.63, 1.03), (.46, 1.15), (.51, 1.28)], sides=10)
        bases.append(placement((x, 0, 1.26), pi if sign < 0 else 0, (.75, .75, .75)))
    mounts = [base @ Matrix.Diagonal((8.75, 5.2, 6.82, 1)) for base in bases]
    return site.finish() + phoenix_casting().instance(mounts) + tail_scrolls(bases)


def finial(site, ridge, web):
    stand = site.part("正脊 · 铜座", "ink")
    # Capped square lantern above the crossed gables.
    slab(stand, 0, AXIS, .62, .62, ridge, ridge + 1.16)
    slab(stand, 0, AXIS, .86, .86, ridge + .43, ridge + .58)
    circular(site.part("正脊 · 宝盖", "chuTile"), 0, AXIS,
             [(1.10, ridge + 1.08), (1.07, ridge + 1.23), (.62, ridge + 1.46),
              (.74, ridge + 1.5), (.39, ridge + 1.71)], 4, pi / 4)
    # Preserve the published finial-to-building ratio above the entrance platform.
    seat = ridge + 1.69
    height = (seat - PLATFORM) * 1.2 / (35.26 - 1.2)
    bird = phoenix_casting().finish()
    bird.matrix_world = placement((0, AXIS, seat), pi, (height, height, height))
    if not web:
        return bird
    # The roof ornament is only a fraction of the scale of the two full-sized gate birds.
    modifier = bird.modifiers.new("屋脊铜凤减面", "DECIMATE")
    modifier.ratio = .16
    with bpy.context.temp_override(object=bird, active_object=bird):
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    # The reduced tail no longer follows the split normals of the original casting.
    # Keep its narrow feather tips in a finer frame when the map is encoded.
    normals = compute_weighted_loop_normals(bird.data, bird["ink_smooth_angle"])
    bird.data.normals_split_custom_set(normals)
    bird.data.update()
    bird["ink_local_frame"] = True
    return bird


def gallery(site, label, floor, width, depth, eave, bays, projection, copies):
    """The projecting central three bays have their own floor, pillars and doors."""
    timber = site.part(label + " · 梁枋", "timber")
    core = site.part(label + " · 槅扇内壁", "shadow")
    height = eave - floor
    slab(timber, 0, AXIS, width + .64, depth + .64, floor - .36, floor)
    slab(core, 0, AXIS, width - 1.76, depth - 1.76, floor, eave - .28)
    for side in range(4):
        length, span, count = (width, depth, bays) if side % 2 == 0 else (depth, width, 3)
        angle = side * pi / 2

        def at(x, y, z):
            a, b = turn(x, y - span / 2, side)
            return a, AXIS + b, floor + z

        timber.box(at(0, 0, height - .26), (length + .5, .38, .36), angle)
        pitch = length / count
        front = projection if side == 0 else 0
        if front:
            half = 1.5 * pitch
            face = AXIS - span / 2
            slab(timber, 0, face - .32 - front / 2, 2 * half + .64, front, floor - .36, floor)
            slab(core, 0, face + .88 - front / 2, 2 * half - .5, front, floor, eave - .28)
            timber.box(at(0, -front, height - .3), (2 * half + .46, .38, .36))
            for x in (-half, half):
                copies["pillar"].append(placement(at(x, -front, 0), 0, (1, 1, height)))
                copies["bracket"].append(placement(at(x, -front, height - .09)))
                copies["rail"].append(placement(at(x, -front - .18, 0), pi / 2, (front, 1, 1)))
                timber.box(at(x, -front / 2, height - .3), (.25, front, .33))
        for i in range(count):
            x = (i - count / 2) * pitch
            centre = abs(i - count // 2) <= 1
            offset = -front if abs(x) < pitch else 0
            copies["pillar"].append(placement(at(x, offset, 0), angle, (1, 1, height)))
            copies["bracket"].append(placement(at(x, offset, height - .09), angle))
            step = (length - 1.76) / count
            pos = at((i + .5 - count / 2) * step, .865 - (front if centre else 0), .06)
            copies["window"].append(placement(pos, angle, (step, 1, height - .47)))
            if projection:
                edge = -front if centre else 0
                copies["rail"].append(placement(at(x, edge - .18, 0), angle, (pitch, 1, 1)))


def joinery(copies):
    """Reserve fine lattice bars and bracket sets for close views."""
    pillar = Part("楚天台 · 廊柱", "chuLacquer")
    pillar.lathe([(.176, 0), (.176, .96)], sides=6, cap_bottom=False, cap_top=False)
    foot = Part("楚天台 · 柱础", "chuLacquer")
    foot.box((0, 0, .046), (.42, .42, .092))
    bracket = Part("楚天台 · 柱头铺作", "ink")
    bracket.box((0, 0, -.43), (.48, .58, .27))
    bracket.box((0, -.26, -.17), (.86, 1.07, .2))
    for s in (-1, 1):
        bracket.beam((0, -.23, -.52), (s * .65, -.63, -.12), .16, .19)
    window = Part("楚天台 · 槅扇棂格", "chuLacquer")
    for x in (-.47, 0, .47):
        window.box((x, 0, .5), (.052, .15, 1))
    for z, h in ((.14, .25), (.68, .045), (.96, .07)):
        window.box((0, 0, z), (.96, .115, h))
    lattice = Part("楚天台 · 直棂与横披", "bronze")
    for x in (-.32, -.16, .16, .32):
        lattice.box((x, -.014, .47), (.02, .058, .43))
    transom = Part("楚天台 · 廊下粉壁", "plaster")
    transom.box((0, .009, .797), (.88, .068, .192))
    for x in (-.25, .25):
        lattice.box((x, -.017, .797), (.028, .06, .20))
    rail = Part("楚天台 · 平座栏杆", "chuLacquer")
    for x in (0, .5):
        rail.box((x, 0, .48), (.059, .17, .96))
    for z in (.2, .67):
        rail.box((.5, 0, z), (1, .137, .12))
    return (pillar.instance(copies["pillar"]) + foot.instance(copies["pillar"], "near")
            + bracket.instance(copies["bracket"], "near")
            + window.instance(copies["window"], "near") + lattice.instance(copies["window"], "near")
            + transom.instance(copies["window"], "near")
            + rail.instance(copies["rail"], "near"))


# Each sample gives inward progress, rise, and how much of the corner kick remains.
SWEEP = ((0, 0, 1), (.30, .13, .35), (.66, .48, .08), (1, 1, 0))


def canopy(site, detail, label, z, w, d, iw, inner_d, rise, ribs, bells):
    """Sweep a hipped roof between two rectangles. Leave a level bed for the next floor."""
    tile = site.part(label + " · 赭瓦", "chuTile")
    rim = site.part(label + " · 檐板", "timber")
    trim = detail.part(label + " · 垂脊", "bronze")
    soffit = site.part(label + " · 檐底", "ink")
    rings = [[] for _ in SWEEP]
    for side in range(4):
        a, b, u, v = (w, d, iw, inner_d) if side % 2 == 0 else (d, w, inner_d, iw)

        def point(t, k, h, kick):
            x, y = turn(t * (a + k * (u - a)) / 2, -(b + k * (v - b)) / 2, side)
            return x, AXIS + y, z + h * rise + kick * max(0, (abs(t) - .68) / .32) ** 2 * .44

        for ring, profile in zip(rings, SWEEP):
            ring.extend(point(t, *profile) for t in (-1, -.86, -.68, .68, .86))
        hip = [point(-1, *p) for p in SWEEP]
        for start, end in zip(hip, hip[1:]):
            trim.beam(start, end, .185, .22)
        x, y, h = hip[0]
        dx, dy = turn(-.18, -.18, side)
        trim.beam((x, y, h), (x + dx, y + dy, h + .28), .17)
        bells.append(placement((x - dx * .46, y - dy * .46, h - .15)))
        # Parallel tile courses follow the central, unturned part of each roof slope.
        run = (b - v) / 2
        count = int(u * .82 / .66)
        if count:
            for index in range(-count, count + 1):
                x, y = turn(index * .33, -b / 2, side)
                ribs.append(placement((x, AXIS + y, z), side * pi / 2, (1, run, rise)))

    loft(tile, rings, cap=False)
    band = [(x, y, h - .22) for x, y, h in rings[0]]
    loft(rim, [band, rings[0]], cap=False)
    inside = [(x * .87, AXIS + (y - AXIS) * .87, z - .18) for x, y, _ in band]
    loft(soffit, [inside, band], cap=False)
    soffit.solid(inside, [tuple(reversed(range(len(inside))))])


def portico(site, label, width, front, z, rise, ribs, *, center=0, run=3.32):
    """Project a separate skirt of tiles over a balcony."""
    tiles = site.part(label + " · 抱厦", "chuTile")
    fascia = site.part(label + " · 抱厦檐板", "timber")
    hip = site.part(label + " · 抱厦戗脊", "bronze")
    rings = []
    for k, h, lift in SWEEP:
        half = width / 2 + 1.37 - k * 1.79
        rings.append([(center + half * t, front + run * k, z + h * rise + .36 * lift * (abs(t) ** 5 if center*t >= 0 else 0))
                      for t in (-1, -.76, -.60, .60, .76, 1)])
    for a, b in zip(rings, rings[1:]):
        tiles.solid(a + b, [(i, i + 1, i + 7, i + 6) for i in range(5)])
        for j in (0, -1):
            if center and (j == 0) == (center > 0):
                continue  # The valley next to the centre bay has no exposed hip.
            hip.beam(a[j], b[j], .16)
    band = [(x, y, h - .23) for x, y, h in rings[0]]
    fascia.solid(band + rings[0], [(i, i + 1, i + 7, i + 6) for i in range(5)])
    for j in (0, -1):
        x, y, _ = band[j]
        inner = (rings[-1][j][0], y + run, z - .13)
        contour = [inner, (x, y, z - .13)] + [row[j] for row in rings]
        tiles.solid(contour, [tuple(range(6)) if j == 0 else tuple(reversed(range(6)))])
    slab(fascia, center, front + run / 2, width + 1.78, run, z - .25, z - .13)
    count = int((width / 2 - .42) * .93 / .32)
    for i in range(-count, count + 1):
        ribs.append(placement((center + i * .32, front, z), 0, (1, run, rise)))


def ornament(part, path, width, front, back, web):
    """Continuous applied ornament with mitred bends and a bed in the plaster."""
    points = [Vector(p) for p in path]
    if not web:
        # Round the turns of the scroll without shortening its ends.
        arc = [p.lerp(q, t) for p, q in zip(points, points[1:]) for t in (.21, .79)]
        points = [points[0], *arc, points[-1]]
    tangents = [(q - p).normalized() for p, q in zip(points, points[1:])]
    offsets = []
    for i in range(len(points)):
        a, b = tangents[max(0, i - 1)], tangents[min(i, len(tangents) - 1)]
        mid = (a + b) / (1 + a.dot(b))
        offsets.append(Vector((mid.y, -mid.x)) * (width / 2))
    pairs = list(zip(points, offsets))
    outline = [p + v for p, v in pairs] + [p - v for p, v in reversed(pairs)]
    elevation_prism(part, outline, front, back)


def pediments(frames, web):
    """White triangular bargeboards with paired scrolls and a capped ridge."""
    field = Part("楚天台 · 白粉山花", "plaster")
    elevation_prism(field, [(-1, -.06), (1, -.06), (0, 1)], 0, .24)
    cap = Part("楚天台 · 山花披瓦", "chuTile")
    courses = Part("楚天台 · 山花筒瓦", "chuTile")
    edge = Part("楚天台 · 搏风板", "timber")
    curl = Part("楚天台 · 夔纹", "ink")
    cap.box((0, .42, 1.116), (.081, 1.1, .076))
    cap.beam((0, -.086, 1.1), (0, -.146, 1.23), .074)
    edge.box((0, -.05, 0), (2.08, .14, .095))
    elevation_prism(edge, [(-1.078, .007), (-1.022, -.047), (0, 1.005), (1.022, -.047),
                           (1.078, .007), (0, 1.115)], -.115, -.005)
    for s in (-1, 1):
        elevation_prism(cap, [(0, 1), (s, -.04), (1.08 * s, .02), (0, 1.12)][::s], -.10, 1)
        for i in range(1, 9):
            y = i / 10 - .091
            courses.beam((0, y, 1.125), (1.074 * s, y, .03), .026)
        path = [(.54, .241), (.39, .332), (.24, .345), (.171, .276), (.211, .209), (.305, .221)]
        ornament(curl, [(s * x, z) for x, z in path], .058, -.023, .006, web)
        half = [(0, .554), (.128, .68), (0, .804), (0, .735), (.054, .68), (0, .625)]
        elevation_prism(curl, [(s * x, z) for x, z in half][::s], -.024, .007)
    stem = [(.108, .36), (.21, .46), (.14, .56), (.06, .49)]
    ornament(curl, [(-x, z) for x, z in reversed(stem)] + [(0, .161)] + stem, .058, -.022, .006, web)
    return (field.instance(frames) + cap.instance(frames) + edge.instance(frames, "near")
            + courses.instance(frames, "near") + curl.instance(frames, "near"))


def terrace(site, detail, floor):
    """Restore the missing right shoulder and carry the lateral galleries on masonry."""
    top = floor - .4
    edge = [(x * 37.8, top + (z - STONE_EDGE[0][1]) * 51) for x, z in STONE_EDGE]
    stone = site.part("章华台 · 弧形台肩", "stone")
    outline = [(-edge[-1][0], PLATFORM), (edge[-1][0], PLATFORM)]
    elevation_prism(stone, outline + edge[::-1] + [(-x, z) for x, z in edge], -1.66, 10.55)
    # Return the sloping shoulders into the flat foundation below the colonnade.
    slab(stone, 0, 4.35, 21.56, 11.48, PLATFORM, top + .06)
    coping = detail.part("章华台 · 压顶石", "plaster")
    posts = Part("章华台 · 望柱", "plaster")
    slab(posts, 0, 0, .19, .28, -.1, .61)
    uprights = []
    for sign in (-1, 1):
        for (x, z), (u, h) in zip(edge, edge[1:]):
            coping.beam((sign*x, -1.67, z), (sign*u, -1.67, h), .22, .34)
            coping.beam((sign*x, -1.67, z+.5), (sign*u, -1.67, h+.5), .17, .26)
            uprights.append(placement((sign*u, -1.67, h)))
    block = Part("章华台 · 面石", "granite")
    slab(block, .5, 0, .984, .07, 0, .52)
    courses = []
    for row in range(22):
        z = PLATFORM + row * .55
        if z + .53 > top:
            break
        limit = max(x for x, h in edge if h >= z + .53)
        x = 6.46
        while x < limit - .12:
            width = min(limit - x, .82 if row % 2 and x == 6.46 else 1.66)
            for left in (x, -x - width):
                courses.append(placement((left, -1.68, z), 0, (width, 1, 1)))
            x += width
    return block.instance(courses, "near") + posts.instance(uprights, "near")


def entrance(site, detail, floor, copies, ribs, web):
    """Three tiled vaults run back from the porch to the foot of the upper balcony."""
    cap = site.part("迎宾殿 · 筒拱", "chuTile")
    wall = site.part("迎宾殿 · 白粉山墙", "plaster")
    frame = site.part("迎宾殿 · 门枋", "timber")
    scroll = Part("迎宾殿 · 卷云纹", "ink")
    scrolls = []
    path = [(.14, .29), (.30, .46), (.46, .5), (.59, .43), (.62, .29),
            (.55, .19), (.42, .16), (.36, .27), (.45, .34)]
    ornament(scroll, [(-x, z) for x, z in reversed(path)] + [(0, .02)] + path, .073, -.031, .04, web)
    for sign in (-1, 1):
        spur = [(.32 * sign, .06), (.23 * sign, .21), (.25 * sign, .33)]
        ornament(scroll, spur, .073, -.027, .041, web)
        half = [(0, .444), (.155, .62), (0, .776), (0, .687), (.059, .62), (0, .544)]
        elevation_prism(scroll, [(sign * x, z) for x, z in half][::sign], -.031, .04)
    sleeper = site.part("迎宾殿 · 廊檐承柱", "chuLacquer")
    for x in (-4.2, -2.08, 2.08, 4.2):
        slab(sleeper, x, -3.15, .31, .35, PLATFORM, floor - .34)
    slab(frame, 0, -3.15, 11.0, .45, floor - .7, floor - .33)
    slab(frame, 0, -4.04, 12.9, 4.95, PLATFORM, 10.42)
    slab(frame, 0, -7.63, 9.75, 2.38, 8.21, 8.53)
    slab(frame, 0, -9.02, 9.65, .36, 7.95, 8.52)
    slab(frame, 0, -7.4, 15, 1.8, 8.32, 8.53)
    for sign in (-1, 1):
        slab(frame, sign * 6.05, -7.88, 3.07, .34, 8.05, 8.81)
    for x in (-7.35, -4.65, -2.34, 2.34, 4.65, 7.35):
        y = -9.02 if abs(x) < 5 else -7.99
        copies["pillar"].append(placement((x, y, PLATFORM), 0, (1, 1, 4.69)))
        copies["bracket"].append(placement((x, y, 8.26)))
    # The side cheeks sit behind the porch and carry the underside of the vaults.
    for sign in (-1, 1):
        slab(frame, sign * 6.78, -3.77, .78, 4.54, 8.49, 10.53)
    # Colonnade in front of the recessed door. Continue the railing only at the sides.
    for s in (-1, 1):
        slab(wall, s * 4.35, -6.56, 3.92, .17, PLATFORM + .32, 8.07)
        copies["window"].append(placement((s * 4.35, -6.68, PLATFORM+.29), 0, (3.92, 1, 3.98)))
        copies["rail"].append(placement((4.65 if s > 0 else -7.35, -8, PLATFORM), 0, (2.7, 1, 1)))
        slab(frame, s * 4.68, -7.53, .29, 2.06, PLATFORM, 8.26)
    slab(site.part("迎宾殿 · 门洞", "shadow"), 0, -6.56, 4.85, .2, PLATFORM, 8.23)
    bars = detail.part("迎宾殿 · 直棂", "ink")
    doors = detail.part("迎宾殿 · 朱漆槅扇", "chuLacquer")
    for s in (-1, 1):
        slab(doors, s * 1.86, -6.85, 1.08, .18, PLATFORM, 8.21)
        for j in range(-2, 3):
            slab(bars, s * 1.86 + .17 * j, -6.955, .063, .038, 5.3, 7.58)

    crown = [(u / VAULT_EDGE[-1][0], (h - VAULT_EDGE[-1][1]) / (VAULT_EDGE[0][1] - VAULT_EDGE[-1][1]))
             for u, h in VAULT_EDGE]
    arch = crown[:0:-1] + [(-u, h) for u, h in crown]
    # A narrow painted archivolt follows each sampled crown just below the tiles.
    stripe = [(u * .89, h * .89) for u, h in arch] + [(u * .84, h * .84) for u, h in reversed(arch)]
    elevation_prism(scroll, stripe, -.012, .041)
    # Refine the sampled tile curve without losing the broad central crown.
    arch = [(a + (b - a) * t, h + (k - h) * t)
            for (a, h), (b, k) in zip(arch, arch[1:]) for t in (.18, .82)]
    arch = [(1, 0), *arch, (-1, 0)]
    for x in (-5.03, 0, 5.03):
        half, rise, z = (2.10, 1.69, 10.95) if x else (2.93, 2.64, 11.18)
        face = -6.07 if x else -7.04
        curve = [(x + half*u, z + rise*h) for u, h in arch]
        elevation_prism(wall, [(x - half, z - .66), (x + half, z - .66)] + curve, face, -1.53)
        outer = [(x + (u-x)*1.04, h+.2) for u, h in curve]
        elevation_prism(cap, outer + curve[::-1], face - .13, -1.5)
        scrolls.append(placement((x, face - .029, z), 0, (half, 1, rise)))
        portico(site, "迎宾殿", 4.58 if x else 8.69, face - (3.36 if x else 3.79),
                8.99 if x else 8.71, 1.94 if x else 2.43, ribs, center=x, run=3.49 if x else 3.92)
    return scroll.instance(scrolls, "near")


def nameboard(site, y, z, web):
    """The inscription spans roughly a quarter of the top eaves in the front photo."""
    panel = site.part("楚天台 · 漆匾", "plaqueInk")
    panel.box((0, y, z), (2.28, .14, .89))
    # The two hangers return into the projecting arms above the centre bay.
    # The panel itself stays in front of the diagonal braces.
    for x in (-5.56 / 6, 5.56 / 6):
        panel.box((x, y + .145, z + .26), (.13, .21, .44))
    front = y - .07
    gold = Part("楚天台 · 题字与金线", "plaqueGold", local_frame="micro")
    for s in (-1, 1):
        gold.box((s * 1.088, front - .007, z), (.028, .018, .756))
        gold.box((0, front - .007, z + s * .392), (2.204, .018, .028))
    raised_inscription(gold, "楚天臺", 0, front - .008, z, .672, .00061, .014, face_only=web)
    return gold.finish(lod="near")


def build(web=False):
    site = Assembly("楚天台")
    detail = Assembly("楚天台细部")
    objects = approach(site, detail)
    copies = {key: [] for key in ("pillar", "window", "bracket", "rail")}
    ribs, gables, bells = [], [], []
    lower = 15.45
    objects.extend(terrace(site, detail, lower))
    objects.extend(entrance(site, detail, lower, copies, ribs, web))
    # Calibrate the imported eave sections to the long-lens facade. The second
    # gallery is the widest. Its central hall projects under a lower pitched roof.
    gallery(site, "二层", lower, 20.32, 10.88, 20.55, 5, 3.38, copies)
    canopy(site, detail, "二层翼廊", 20.95, WINGS, 14.6, 12.4, 11.02, 2.05, ribs, bells)
    portico(site, "二层中厅", 11.85, -6.04, 20.41, 2.66, ribs, run=4.88)
    gallery(site, "三层", 23.18, 12.4, 11.02, 26.99, 5, 2.52, copies)
    # Closely spaced eaves with a continuous central slope and two side gables.
    canopy(site, detail, "三层", 27.02, 14.62, 14.15, 11.9, 11.64, 1.41, ribs, bells)
    portico(site, "三层中厅", 7.36, -4.95, 26.91, 2.63, ribs, run=2.22)
    slab(site.part("重檐 · 夹层", "timber"), 0, AXIS, 11.96, 11.76, 28.25, 29.47)
    canopy(site, detail, "四层", 29.22, 14.06, 14.08, 5.56, 5.58, 2.87, ribs, bells)
    # The side gables both sit towards the rear, leaving the forward pitch clear.
    for side, signs in enumerate(((-1, 1), (1,), (-1, 1), (-1,))):
        for sign in signs:
            dx, dy = turn(sign * 3.76, -5.54, side)
            gables.append(placement((dx, AXIS+dy, 29.51), side*pi/2, (1.73, 2.75, 1.46)))

    gallery(site, "五层", 32.24, 5.56, 5.58, 34.25, 3, 0, copies)
    ridge = PLATFORM + 35.26 - 1.2 - 1.69
    canopy(site, detail, "五层", 34.21, 8.87, 8.91, .15, .15, ridge-34.21, ribs, bells)
    for side in range(4):
        dx, dy = turn(0, -3.02, side)
        gables.append(placement((dx, AXIS + dy, 34.65), side*pi/2, (2.23, 3.02, 1.98)))

    rib = Part("楚天台 · 筒瓦", "chuTile")
    for (t, h, _), (u, k, _) in zip(SWEEP, SWEEP[1:]):
        for s in (-1, 1):
            rib.solid([(0, t, h + .032), (.045 * s, t, h - .006),
                       (.045 * s, u, k - .006), (0, u, k + .032)], [(0, 1, 2, 3)[::s]])
    bell = Part("楚天台 · 檐铃", "ink")
    bell.cylinder(0, 0, -.49, .03, .026, 5)
    bell.lathe([(.132, -.56), (.074, -.38), (.037, -.34)], sides=6)
    bell.box((0, 0, -.633), (.066, .066, .18))
    objects.append(finial(site, ridge, web))
    objects.extend(bell.instance(bells, "near"))
    objects.append(nameboard(site, BOARD_Y, BOARD_Z, web))
    objects.extend(rib.instance(ribs, "near"))
    objects.extend(joinery(copies))
    objects.extend(pediments(gables, web))
    return site.finish() + detail.finish(lod="near") + objects
