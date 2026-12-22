"""Chu Tiantai on Moshan. The stairs face -Y and the main axis runs through x=0."""
import json
from math import cos, pi, sin
from pathlib import Path

import bpy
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
    stairs = Part("磨山中轴 · 石栏", "stone")
    rails(stairs, [(0, -24.52, .42), (0, -17.22, 1.1), (0, -16.13, 1.1), (0, -9.65, 3.7)],
          height=.85, pitch=1.8, width=.2)

    # The layered terrace ends expose dressed coping above the rough retaining courses.
    coping = detail.part("章华台式 · terrace coping and stair shoulder", "plaster")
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
        for i in range(12):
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


def foothill():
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


def finial(site, ridge):
    stand = site.part("正脊 · 铜座", "ink")
    # Capped square lantern above the crossed gables.
    slab(stand, 0, 1, .62, .62, ridge, ridge + 1.16)
    slab(stand, 0, 1, .86, .86, ridge + .43, ridge + .58)
    circular(site.part("正脊 · 宝盖", "roofGold"), 0, 1,
             [(1.10, ridge + 1.08), (1.07, ridge + 1.23), (.62, ridge + 1.46),
              (.74, ridge + 1.5), (.39, ridge + 1.71)], 4, pi / 4)
    # Preserve the published finial-to-building ratio above the entrance platform.
    seat = ridge + 1.69
    height = (seat - PLATFORM) * 1.2 / (35.26 - 1.2)
    bird = phoenix_casting().finish()
    bird.matrix_world = placement((0, 1, seat), pi, (height, height, height))
    # The roof ornament is only a fraction of the scale of the two full-sized gate birds.
    modifier = bird.modifiers.new("屋脊铜凤减面", "DECIMATE")
    modifier.ratio = .16
    with bpy.context.temp_override(object=bird, active_object=bird):
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    return bird


def gallery(site, label, floor, width, depth, height, bays, balcony, projection, copies):
    """Recess the doors behind a free-standing colonnade on all four sides."""
    timber = site.part(label + " · 梁枋", "timber")
    if floor > PLATFORM:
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
            if floor == PLATFORM and side == 0 and i in (2, 3):
                continue  # The recessed entrance has its own door and post grid.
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


def portico(site, label, width, front, z, rise, ribs):
    """Project a separate skirt of tiles over a balcony."""
    tiles = site.part(label + " · 抱厦", "roofGold")
    fascia = site.part(label + " · 抱厦檐板", "timber")
    hip = site.part(label + " · 抱厦戗脊", "bronze")
    run = 3.32
    rings = []
    for k, h, lift in SWEEP:
        half = width / 2 + 1.37 - k * 1.79
        rings.append([(half * t, front + run * k, z + h * rise + .56 * lift * abs(t) ** 5)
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
    slab(fascia, 0, front + run / 2, width + 1.78, run, z - .25, z - .13)
    count = int((width / 2 - .42) * .60 / .44)
    for i in range(-count, count + 1):
        ribs.append(placement((i * .44, front, z), 0, (1, run, rise)))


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


def entrance(site, detail):
    """Spring the three vaults from one lintel and recess the central doors behind the porch."""
    cap = site.part("迎宾殿 · 连拱披檐", "roofGold")
    wall = site.part("迎宾殿 · 粉墙", "plaster")
    posts = site.part("迎宾殿 · 抱柱", "vermilion")
    frame = site.part("迎宾殿 · 门枋", "timber")
    scroll = detail.part("迎宾殿 · 卷云纹", "ink")
    for x in (-6, -2.25, 2.25, 6):
        slab(posts, x, -8.28, .32, .32, PLATFORM, 6.52)
        slab(frame, x, -7.14, .31, 2.62, 6.27, 6.54)
    slab(frame, 0, -8.29, 12.46, .44, 6.24, 6.59)
    slab(frame, 0, -6.12, 12.22, .54, PLATFORM, 6.48)
    slab(wall, 0, -7.11, 4.15, 1.31, PLATFORM, PLATFORM + .13)
    relief = detail.part("迎宾殿 · 丹凤朝阳石刻", "bronze")
    for s in (-1, 1):
        # The two marble panels carry a low sun and long sweeping feathers.
        sun = [(s * 3.53 + .33 * cos(i * pi / 7), 5.48 + .33 * sin(i * pi / 7)) for i in range(14)]
        elevation_prism(relief, sun, -7.81, -7.76)
        for i in range(3):
            plume = [(2.64, 4.75), (3.40, 4.39), (4.32, 4.37), (5.62, 4.94),
                     (4.36, 4.22), (3.41, 4.24)]
            elevation_prism(relief, [(s * x, h + i * .28) for x, h in plume[::-s]], -7.82, -7.76)
        slab(wall, s * 4.125, -7.64, 3.44, .26, PLATFORM, 6.28)
        slab(frame, s * 2.19, -7.21, .23, 1.76, PLATFORM, 6.25)
        slab(frame, s * 5.92, -7.21, .23, 1.76, PLATFORM, 6.25)
    # Four leaves set behind the threshold. The middle pair is open.
    recess = site.part("迎宾殿 · 门洞", "shadow")
    slab(recess, 0, -6.48, 4.17, .24, PLATFORM, 6.28)
    doors = detail.part("迎宾殿 · 朱漆槅扇", "vermilion")
    for s in (-1, 1):
        slab(doors, s * 1.55, -6.85, 1.02, .18, PLATFORM, 6.26)
        for j in range(-2, 3):
            slab(scroll, s * 1.55 + .17 * j, -6.95, .07, .045, 4.77, 5.98)

    for x in (-4.125, 0, 4.125):
        half, rise = (1.875, 1.24) if x else (2.25, 1.87)
        z = 6.74
        face = -8.43 if x else -8.58
        curve = [(x + half * cos(i * pi / 10), z + rise * sin(i * pi / 10))
                 for i in range(11)]
        elevation_prism(wall, [(x - half, 6.5), (x + half, 6.5)] + curve, face, -5.33)
        for sign in (-1, 1):
            path = [(0, .08), (.16, .32), (.38, .43), (.56, .34), (.58, .18), (.43, .16), (.42, .27)]
            for (a, b), (c, d) in zip(path, path[1:]):
                scroll.beam((x + sign * a * half, face - .054, z + b * rise),
                            (x + sign * c * half, face - .054, z + d * rise), .115)
        outer = [(x + (u - x) * 1.04, h + .19) for u, h in curve]
        elevation_prism(cap, outer + curve[::-1], face - .16, -5.27)
    slab(cap, 0, -8.63, 12.55, .77, 6.43, 6.62)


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
    entrance(site, detail)
    # The lower balcony bears directly over the entrance posts.
    supports = site.part("迎宾殿 · 廊檐承柱", "timber")
    for x in (-5.16, -1.72, 1.72, 5.16):
        slab(supports, x, -7.19, .32, .34, 6.44, 9.05)
    # Floor level, colonnade width/depth, eave height, overhang, bays, balcony projection.
    tiers = (
        (PLATFORM, 20.3, 14.55, 7.03, 1.62, 5, 0),
        (9.27, 17.2, 12.7, 12.97, 2.07, 5, 2.01),
        (15.06, 13.5, 11.45, 18.77, 1.72, 5, 1.9),
        (20.05, 11.85, 9.55, 22.53, 1.47, 5, 0),
        (24.77, 6.85, 6.45, 27.62, 1.56, 3, 0),
    )
    ridge = 29.97
    for i, (z, w, d, eave, overhang, bays, projection) in enumerate(tiers):
        label = f"第{i+1}层"
        gallery(site, label, z, w, d, eave - z, bays, i in (1, 2, 3), projection, copies)
        top = i == len(tiers) - 1
        next_z, iw, inner_d = (ridge + .22, .12, .12) if top else tiers[i + 1][:3]
        canopy(site, detail, label, eave, w + overhang * 2, d + overhang * 2, iw, inner_d,
               next_z - eave - .22, ribs, bells)
        if projection:
            portico(site, label, w * .60, -d / 2 - projection, eave - .19,
                    min(1.65, next_z - eave), ribs)
        if top:
            for side in range(4):
                dx, dy = turn(0, -3.86, side)
                gables.append(placement((dx, 1 + dy, eave + .27), side * pi / 2, (2.56, 3.87, 2.14)))
        elif i == 3:
            for side in range(4):
                for sign in (-1, 1):
                    x = (w if side % 2 == 0 else d) / 2 - 1.84
                    y = (d if side % 2 == 0 else w) / 2 + .82
                    dx, dy = turn(sign * x, -y, side)
                    gables.append(placement((dx, 1 + dy, eave + .21), side * pi / 2,
                                            (1.89, 2.87, 1.54)))

    rib = Part("楚天台 · 筒瓦", "roofGold")
    for (t, h, _), (u, k, _) in zip(SWEEP, SWEEP[1:]):
        for s in (-1, 1):
            rib.solid([(0, t, h + .032), (.045 * s, t, h - .006),
                       (.045 * s, u, k - .006), (0, u, k + .032)], [(0, 1, 2, 3)[::s]])
    bell = Part("楚天台 · 檐铃", "ink")
    bell.cylinder(0, 0, -.49, .03, .026, 5)
    bell.lathe([(.132, -.56), (.074, -.38), (.037, -.34)], sides=6)
    bell.box((0, 0, -.633), (.066, .066, .18))
    objects.append(finial(site, ridge - .04))
    objects.extend(bell.instance(bells, "near"))
    objects.append(nameboard(site, -2.50, 26.44))
    objects.extend(rib.instance(ribs, "near"))
    objects.extend(joinery(copies))
    objects.extend(pediments(gables))
    return site.finish() + detail.finish(lod="near") + objects
