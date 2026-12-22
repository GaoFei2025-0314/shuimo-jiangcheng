"""Chu Tiantai on Moshan. The stairs face -Y and the main axis runs through x=0."""
import json
from math import cos, pi, sin
from pathlib import Path

from mathutils import Matrix

from gardens import Assembly, circular, elevation_prism, loft, rails, slab
from mesh import Part, placement
from tower import raised_inscription, turn


PLATFORM = 3.68


def approach(site, detail):
    terrace = site.part("章华台式 · stepped retaining terraces", "stone")
    slab(terrace, 0, .8, 28.6, 26.6, -5.65, 1.02)
    slab(terrace, 0, 1, 26.6, 24.72, 1.02, 2.4)
    slab(terrace, 0, 1, 24.1, 21.52, 2.4, PLATFORM)
    steps = site.part("磨山中轴 · ascending stairs", "stone")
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
    stairs = detail.part("磨山中轴 · stair balustrades", "stone")
    for s in (-1, 1):
        rails(stairs, [(s * 3.48, -24.52, .42), (s * 3.48, -17.22, 1.1),
                      (s * 3.48, -16.13, 1.1), (s * 3.48, -9.65, 3.7)],
              height=.85, pitch=1.8, width=.2)
        slab(terrace, s * 4.52, -25.37, 2.45, 2.16, .01, .72)

    # The layered terrace ends expose dressed coping above the rough retaining courses.
    coping = detail.part("章华台式 · terrace coping and stair shoulder", "plaster")
    for y, span, z in ((-12.37, 28.27, 1.02), (-11.22, 26.33, 2.4), (-9.59, 23.94, PLATFORM)):
        for sign in (-1, 1):
            slab(coping, sign * (span / 2 + 3.5) / 2, y, span / 2 - 3.5, .29, z - .18, z + .045)
            slab(coping, sign * 3.55, y, .48, .46, z - .10, z + .18)

    return tread.instance(placements)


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


def phoenixes(site, ridge):
    """One patinated casting, with left/right placements turned inward about the feet."""
    data = json.loads(Path(__file__).with_name("chutian_phoenix.json").read_text())
    casting = Part("楚天台 · 铜凤", "glaze", smooth_angle=76)
    casting.solid(data["vertices"], data["faces"])
    stand = site.part("凤标 · 铜座", "ink")
    bases = []
    for sign in (-1, 1):
        x = sign * 4.52
        slab(stand, x, -25.37, 1.65, 1.53, .72, .86)
        circular(stand, x, -25.37, [(.73, .86), (.56, 1.08), (.61, 1.19)], sides=10)
        bases.append(placement((x, -25.37, 1.16), pi if sign < 0 else 0))
    mounts = [base @ Matrix.Diagonal((8.75, 5.2, 6.82, 1)) for base in bases]

    # Capped square lantern above the crossed gables.
    slab(stand, 0, 1, .62, .62, ridge, ridge + 1.16)
    slab(stand, 0, 1, .86, .86, ridge + .43, ridge + .58)
    circular(site.part("正脊 · 宝盖", "roofGold"), 0, 1,
             [(1.10, ridge + 1.08), (1.07, ridge + 1.23), (.62, ridge + 1.46),
              (.74, ridge + 1.5), (.39, ridge + 1.71)], 4, pi / 4)
    # Preserve the published finial-to-building ratio above the entrance platform.
    seat = ridge + 1.69
    height = (seat - PLATFORM) * 1.2 / (35.26 - 1.2)
    mounts.append(placement((0, 1, seat), pi, (height, height, height)))
    return casting.instance(mounts) + tail_scrolls(bases)


def gallery(site, label, floor, width, depth, height, bays, balcony, projection, copies):
    """Recess the doors behind a free-standing colonnade on all four sides."""
    timber = site.part(label + " · 梁枋", "timber")
    slab(timber, 0, 1, width + .64, depth + .64, floor - .36, floor)
    slab(site.part(label + " · 槅扇内壁", "shadow"), 0, 1, width - 1.76, depth - 1.76,
         floor, floor + height - .28)
    for side in range(4):
        length, span, count = (width, depth, bays) if side % 2 == 0 else (depth, width, 3)
        angle = side * pi / 2

        def at(x, y, z):
            a, b = turn(x, y - span / 2, side)
            return a, 1 + b, floor + z

        timber.box(at(0, 0, height - .29), (length + .5, .38, .36), angle)
        pitch = length / count
        front = projection if side == 0 else 0
        if front:
            # The central three bays jut out between the two lateral galleries.
            half = 1.5 * pitch
            slab(timber, 0, 1 - span / 2 - .32 - front / 2, 2 * half + .64, front,
                 floor - .36, floor)
            timber.box(at(0, -front, height - .29), (2 * half + .46, .38, .36))
            for x in (-half, -.5 * pitch, .5 * pitch, half):
                timber.beam(at(x, .04, -1.56), at(x, -front + .12, -.34), .28, .34)
                timber.box(at(x, -.5 * front, -.42), (.33, front + .36, .21))
            for x in (-half, half):
                copies["pillar"].append(placement(at(x, -front, 0), 0, (1, 1, height)))
                copies["bracket"].append(placement(at(x, -front, height - .09)))
                copies["rail"].append(placement(at(x, -front - .18, 0), pi / 2, (front, 1, 1)))
                timber.box(at(x, -front / 2, height - .3), (.25, front, .33))
        for i in range(count):
            x = -.5 * length + i * pitch
            offset = -front if i in (2, 3) else 0
            copies["pillar"].append(placement(at(x, offset, 0), angle, (1, 1, height)))
            copies["bracket"].append(placement(at(x, offset, height - .09), angle))
            # A narrower rhythm within the colonnade keeps the outer corner bays enclosed.
            step = (length - 1.76) / count
            pos = at((i + .5 - count / 2) * step, .865, .06)
            copies["window"].append(placement(pos, angle, (step, 1, height - .47)))
            if balcony:
                edge = -front if i in (1, 2, 3) else 0
                copies["rail"].append(placement(at(x, edge - .18, 0), angle, (pitch, 1, 1)))


def joinery(copies):
    """Reserve fine lattice bars and bracket sets for close views."""
    pillar = Part("楚天台 · 廊柱", "vermilion")
    pillar.lathe([(.176, 0), (.176, .96)], sides=6, cap_bottom=False, cap_top=False)
    foot = Part("楚天台 · 柱础", "vermilion")
    foot.box((0, 0, .046), (.42, .42, .092))
    bracket = Part("楚天台 · 柱头铺作", "ink")
    bracket.box((0, 0, -.43), (.48, .58, .27))
    bracket.box((0, -.26, -.17), (.86, 1.07, .2))
    for s in (-1, 1):
        bracket.beam((0, -.23, -.52), (s * .65, -.63, -.12), .16, .19)
    window = Part("楚天台 · 槅扇棂格", "vermilion")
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
    rail = Part("楚天台 · 平座栏杆", "vermilion")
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
    tile = site.part(label + " · 金瓦", "roofGold")
    rim = site.part(label + " · 檐板", "timber")
    trim = detail.part(label + " · 垂脊", "bronze")
    soffit = site.part(label + " · 檐底", "ink")
    rings = [[] for _ in SWEEP]
    for side in range(4):
        a, b, u, v = (w, d, iw, inner_d) if side % 2 == 0 else (d, w, inner_d, iw)

        def point(t, k, h, kick):
            x, y = turn(t * (a + k * (u - a)) / 2, -(b + k * (v - b)) / 2, side)
            return x, 1 + y, z + h * rise + kick * max(0, (abs(t) - .68) / .32) ** 2 * .78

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
        count = int(u * .68 / .88)
        if count:
            for index in range(-count, count + 1):
                x, y = turn(index * .44, -b / 2, side)
                ribs.append(placement((x, 1 + y, z), side * pi / 2, (1, run, rise)))

    loft(tile, rings, cap=False)
    band = [(x, y, h - .22) for x, y, h in rings[0]]
    loft(rim, [band, rings[0]], cap=False)
    inside = [(x * .87, 1 + (y - 1) * .87, z - .18) for x, y, _ in band]
    loft(soffit, [inside, band], cap=False)
    soffit.solid(inside, [tuple(reversed(range(len(inside))))])


def portico(site, label, width, front, z, rise, ribs, *, center=0, run=3.32):
    """Project a separate skirt of tiles over a balcony or entrance bay."""
    tiles = site.part(label + " · 抱厦", "roofGold")
    fascia = site.part(label + " · 抱厦檐板", "timber")
    hip = site.part(label + " · 抱厦戗脊", "bronze")
    rings = []
    for k, h, lift in SWEEP:
        half = width / 2 + 1.37 - k * 1.79
        rings.append([(center + half * t, front + run * k, z + h * rise + .56 * lift * abs(t) ** 5)
                      for t in (-1, -.76, -.60, .60, .76, 1)])
    for a, b in zip(rings, rings[1:]):
        tiles.solid(a + b, [(i, i + 1, i + 7, i + 6) for i in range(5)])
        for j in (0, -1):
            hip.beam(a[j], b[j], .18)
    band = [(x, y, h - .23) for x, y, h in rings[0]]
    fascia.solid(band + rings[0], [(i, i + 1, i + 7, i + 6) for i in range(5)])
    for j in (0, -1):
        x, y, _ = band[j]
        inner = (rings[-1][j][0], y + run, z - .13)
        contour = [inner, (x, y, z - .13)] + [row[j] for row in rings]
        tiles.solid(contour, [tuple(range(6)) if j == 0 else tuple(reversed(range(6)))])
    slab(fascia, center, front + run / 2, width + 1.78, run, z - .25, z - .13)
    count = int((width / 2 - .42) * .60 / .44)
    for i in range(-count, count + 1):
        ribs.append(placement((center + i * .44, front, z), 0, (1, run, rise)))


def pediments(frames):
    """White triangular bargeboards with paired scrolls and a capped ridge."""
    field = Part("楚天台 · 白粉山花", "plaster")
    elevation_prism(field, [(-1, -.06), (1, -.06), (0, 1)], 0, .24)
    cap = Part("楚天台 · 山花披瓦", "roofGold")
    courses = Part("楚天台 · 山花筒瓦", "roofGold")
    edge = Part("楚天台 · 搏风板", "timber")
    curl = Part("楚天台 · 夔纹", "ink")
    cap.box((0, .42, 1.116), (.081, 1.1, .076))
    cap.beam((0, -.086, 1.1), (0, -.146, 1.23), .074)
    edge.box((0, -.05, 0), (2.08, .14, .095))
    for s in (-1, 1):
        edge.beam((s * 1.05, -.06, -.02), (0, -.06, 1.06), .11, .077)
        elevation_prism(cap, [(0, 1), (s, -.04), (1.08 * s, .02), (0, 1.12)][::s], -.10, 1)
        for i in range(1, 9):
            y = i / 10 - .091
            courses.beam((0, y, 1.125), (1.074 * s, y, .03), .026)
        path = [(.54, .13), (.39, .26), (.24, .29), (.16, .22), (.20, .15), (.29, .16)]
        for points in (path, [(0, .14), (.06, .36), (.21, .46), (.14, .56), (.06, .49)]):
            for (x1, z1), (x2, z2) in zip(points, points[1:]):
                curl.beam((s * x1, -.036, z1), (s * x2, -.036, z2), .052, .058)
        curl.beam((0, -.041, .57), (s * .096, -.041, .68), .054)
        curl.beam((s * .096, -.041, .68), (0, -.041, .77), .054)
    return (field.instance(frames) + cap.instance(frames) + edge.instance(frames, "near")
            + courses.instance(frames, "near") + curl.instance(frames, "near"))


def facing_stones(top):
    """Stagger courses on the two exposed cheeks, stopping below the curved parapet."""
    block = Part("迎宾殿 · 石台面石", "granite")
    slab(block, .5, 0, .984, .08, 0, .64)
    blocks = []
    for row in range(int((top - PLATFORM) / .67)):
        z = PLATFORM + row * .67
        dy = max(0, z + .65 - (top - 4.6)) / 4.6
        limit = 7.5 + 4.5 * (1 - dy * dy) ** .5
        x = 5.84
        while x < limit - .15:
            width = min(limit - x, .96 if row % 2 and x == 5.84 else 1.92)
            for left in (x, -x - width):
                blocks.append(placement((left, -5.505, z), 0, (width, 1, 1)))
            x += width
    return block.instance(blocks, "near")


def entrance(site, detail, floor, ribs):
    """A three-vault porch against the bowed stone shoulders of the upper terrace."""
    stone = site.part("迎宾殿 · 弧形石台", "stone")
    coping = detail.part("迎宾殿 · 台栏", "plaster")
    # The upper balcony projects in front of the stone breastwall.
    top = floor - .32
    shoulder = [(7.5 + 4.5 * sin(i * pi / 12), top - 4.6 * (1 - cos(i * pi / 12)))
                for i in range(7)]
    outline = [(-12, PLATFORM), (12, PLATFORM)] + shoulder[::-1] + [(-x, z) for x, z in shoulder]
    elevation_prism(stone, outline, -5.5, 9.2)
    for s in (-1, 1):
        slab(coping, s * 12, -5.54, .2, .28, top - 4.82, top - 4.02)
        for (x, z), (u, h) in zip(shoulder, shoulder[1:]):
            coping.beam((s * x, -5.54, z + .53), (s * u, -5.54, h + .53), .23)
            slab(coping, s * x, -5.54, .21, .28, z - .24, z + .58)

    posts = site.part("迎宾殿 · 前廊", "vermilion")
    frame = site.part("迎宾殿 · 门枋", "timber")
    cap = site.part("迎宾殿 · 连拱披檐", "roofGold")
    wall = site.part("迎宾殿 · 粉墙", "plaster")
    scroll = detail.part("迎宾殿 · 卷云纹", "ink")
    for x in (-5.64, -1.88, 1.88, 5.64):
        slab(posts, x, -7.31, .27, .27, PLATFORM, floor - .26)
        slab(posts, x, -8.56, .26, .26, PLATFORM, 6.35)
    slab(frame, 0, -7.31, 11.8, .4, floor - .71, floor - .35)
    slab(frame, 0, -5.64, 11.7, .32, PLATFORM, 8.62)
    slab(frame, 0, -8.56, 11.74, .26, 6.04, 6.29)
    slab(frame, 0, -6.36, 11.63, 2.2, 6.25, 8.12)
    slab(frame, 0, -7.81, 4.4, .92, 6.25, 8.48)
    doors = detail.part("迎宾殿 · 朱漆槅扇", "vermilion")
    for i in range(-3, 3):
        x = (i + .5) * .63
        slab(doors, x, -5.92, .59, .28, PLATFORM, 6.4)
        for j in (-1, 0, 1):
            slab(scroll, x + .16 * j, -6.07, .08, .06, 4.88, 6.01)
    for s in (-1, 1):
        slab(wall, s * 3.73, -5.91, 3.43, .25, PLATFORM + .42, 6.24)

    for x in (-4.02, 0, 4.02):
        half, rise = (1.8, 1.35) if x else (2.22, 2.08)
        z = 8.1 if x else 8.45
        face = -7.54 if x else -8.32
        curve = [(x + half * cos(i * pi / 10), z + rise * sin(i * pi / 10))
                 for i in range(11)]
        elevation_prism(wall, [(x - half, z - .47), (x + half, z - .47)] + curve, face, -5.31)
        for sign in (-1, 1):
            path = [(0, .08), (.16, .32), (.38, .43), (.56, .34), (.58, .18), (.43, .16), (.42, .27)]
            for (a, b), (c, d) in zip(path, path[1:]):
                scroll.beam((x + sign * a * half, face - .054, z + b * rise),
                            (x + sign * c * half, face - .054, z + d * rise), .115)
        outer = [(x + (u - x) * 1.04, h + .19) for u, h in curve]
        elevation_prism(cap, outer + curve[::-1], face - .16, -5.27)
        portico(site, "迎宾殿", 2 * half + (-.94 if x else 2.5), face - 1.67,
                6.39 if x else 6.34, 1.74 if x else 2.19, ribs, center=x, run=1.86)
    return facing_stones(top)


def nameboard(site, y, z):
    panel = site.part("楚天台 · 漆匾", "plaqueInk")
    panel.box((0, y, z), (3.75, .19, 1.43))
    for x in (-1.21, 1.21):
        panel.box((x, y + .18, z + .42), (.15, .32, .74))
    gold = Part("楚天台 · 题字与金线", "plaqueGold", local_frame="micro")
    for s in (-1, 1):
        gold.box((s * 1.8, y - .105, z), (.046, .06, 1.3))
        gold.box((0, y - .105, z + s * .64), (3.6, .06, .045))
    raised_inscription(gold, "楚天臺", 0, y - .107, z, 1.11, .001, .02)
    return gold.finish(lod="near")


def build():
    site = Assembly("楚天台")
    detail = Assembly("楚天台细部")
    objects = approach(site, detail)
    copies = {key: [] for key in ("pillar", "window", "bracket", "rail")}
    ribs, gables, bells = [], [], []
    # The ground floor sits inside a stone terrace. Above it the widest eaves
    # span the wings of the second storey. The third and fourth form a double eave.
    # Floor level, colonnade width/depth, eave height, overhang, bays, balcony projection.
    tiers = (
        (13.46, 18.8, 14.4, 17.52, 2.08, 5, 2.12),
        (20.15, 11.3, 10.3, 23.92, 1.30, 5, 1.63),
        (24.91, 10.9, 9.8, 26.28, 1.16, 5, 0),
        (28.72, 5.6, 5.6, 30.97, 1.31, 3, 0),
    )
    objects.extend(entrance(site, detail, tiers[0][0], ribs))
    ridge = 33.08
    for level, (z, w, d, eave, overhang, bays, projection) in enumerate(tiers, 2):
        label = f"第{level}层"
        gallery(site, label, z, w, d, eave - z, bays, level in (2, 3), projection, copies)
        top = level == 5
        next_z, iw, inner_d = (ridge + .22, .12, .12) if top else tiers[level - 1][:3]
        canopy(site, detail, label, eave, w + overhang * 2, d + overhang * 2, iw, inner_d,
               next_z - eave - .22, ribs, bells)
        if projection:
            portico(site, label, w * .60, -d / 2 - projection, eave - .19,
                    min(1.96, next_z - eave), ribs)
        if top:
            for side in range(4):
                dx, dy = turn(0, -3.25, side)
                gables.append(placement((dx, 1 + dy, eave + .28), side * pi / 2, (2.10, 3.27, 1.87)))
        elif level == 4:
            for side in range(4):
                for sign in (-1, 1):
                    x = (w if side % 2 == 0 else d) / 2 - 1.92
                    y = (d if side % 2 == 0 else w) / 2 + .64
                    dx, dy = turn(sign * x, -y, side)
                    gables.append(placement((dx, 1 + dy, eave + .24), side * pi / 2,
                                            (1.61, 2.61, 1.37)))

    rib = Part("楚天台 · 筒瓦", "roofGold")
    for (t, h, _), (u, k, _) in zip(SWEEP, SWEEP[1:]):
        for s in (-1, 1):
            rib.solid([(0, t, h + .032), (.045 * s, t, h - .006),
                       (.045 * s, u, k - .006), (0, u, k + .032)], [(0, 1, 2, 3)[::s]])
    bell = Part("楚天台 · 檐铃", "ink")
    bell.cylinder(0, 0, -.49, .03, .026, 5)
    bell.lathe([(.132, -.56), (.074, -.38), (.037, -.34)], sides=6)
    bell.box((0, 0, -.633), (.066, .066, .18))
    objects.extend(phoenixes(site, ridge - .04))
    objects.extend(bell.instance(bells, "near"))
    objects.append(nameboard(site, -2.10, 30.02))
    objects.extend(rib.instance(ribs, "near"))
    objects.extend(joinery(copies))
    objects.extend(pediments(gables))
    return site.finish() + detail.finish(lod="near") + objects
