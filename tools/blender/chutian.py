"""Chu Tiantai on Moshan. The stairs face -Y and the main axis runs through x=0."""
import json
from math import cos, pi, sin
from pathlib import Path

from gardens import Assembly, circular, elevation_prism, flight, loft, rails, slab
from mesh import Part, placement
from tower import raised_inscription, turn


PLATFORM = 3.68


def approach(site, detail):
    terrace = site.part("章华台式 · stepped retaining terraces", "stone")
    slab(terrace, 0, .8, 28.6, 26.6, -5.65, 1.02)
    slab(terrace, 0, 1, 26.6, 24.72, 1.02, 2.4)
    slab(terrace, 0, 1, 24.1, 21.52, 2.4, PLATFORM)
    steps = site.part("磨山中轴 · ascending stairs", "stone")
    flight(steps, 0, -24.52, 7.28, 7.3, .08, 1.1, 9)
    slab(steps, 0, -16.68, 8.3, 1.12, .04, 1.1)
    # Carry the upper flight from the landing to the second terrace, including the rail feet.
    slab(steps, 0, -13.74, 7.28, 4.78, .04, 1.05)
    flight(steps, 0, -16.13, 7.28, 6.48, 1.05, 3.7, 13)
    stairs = detail.part("磨山中轴 · stair balustrades", "stone")
    for s in (-1, 1):
        rails(stairs, [(s * 3.48, -24.52, .1), (s * 3.48, -17.22, 1.1),
                      (s * 3.48, -16.13, 1.1), (s * 3.48, -9.65, 3.7)],
              height=.85, pitch=1.8, width=.2)
        slab(terrace, s * 4.52, -25.37, 2.45, 2.16, .01, .72)

    # The layered terrace ends expose dressed coping above the rough retaining courses.
    coping = detail.part("章华台式 · terrace coping and stair shoulder", "plaster")
    for y, span, z in ((-12.37, 28.27, 1.02), (-11.22, 26.33, 2.4), (-9.59, 23.94, PLATFORM)):
        for sign in (-1, 1):
            slab(coping, sign * (span / 2 + 3.5) / 2, y, span / 2 - 3.5, .29, z - .18, z + .045)
            slab(coping, sign * 3.55, y, .48, .46, z - .10, z + .18)

    # A rack of chime bells stands in the open exhibit bay.
    rack = detail.part("展厅 · chime-bell timber rack", "timber")
    bells = detail.part("展厅 · bronze chime bells", "bronze")
    for x in (-2.35, 2.35):
        slab(rack, x, -7.58, .24, .26, 3.7, 6.08)
    for row, z in enumerate((4.78, 6.02)):
        rack.box((0, -7.58, z), (4.94, .27, .18))
        for i in range(6):
            r = .139 + i * .009
            circular(bells, (i - 2.5) * .68, -7.58,
                     [(r, z - .61 + .12 * row), (r * .72, z - .23), (.055, z - .08)], 6, sy=.65)


def phoenixes(site, ridge):
    """One patinated casting, with left/right placements turned inward about the feet."""
    data = json.loads(Path(__file__).with_name("chutian_phoenix.json").read_text())
    casting = Part("楚天台 · 铜凤", "glaze", smooth_angle=76)
    casting.solid(data["vertices"], data["faces"])
    stand = site.part("凤标 · 铜座", "ink")
    mounts = []
    for sign in (-1, 1):
        x = sign * 4.52
        slab(stand, x, -25.37, 1.65, 1.53, .72, .86)
        circular(stand, x, -25.37, [(.73, .86), (.56, 1.08), (.61, 1.19)], sides=10)
        mounts.append(placement((x, -25.37, 1.16), pi if sign < 0 else 0, (5.1, 3.7, 4.28)))

    # Capped square lantern above the crossed gables.
    slab(stand, 0, 1, .62, .62, ridge, ridge + 1.16)
    slab(stand, 0, 1, .86, .86, ridge + .43, ridge + .58)
    circular(site.part("正脊 · 宝盖", "roofGold"), 0, 1,
             [(1.10, ridge + 1.08), (1.07, ridge + 1.23), (.62, ridge + 1.46),
              (.74, ridge + 1.5), (.39, ridge + 1.71)], 4, pi / 4)
    mounts.append(placement((0, 1, ridge + 1.69), pi, (1.59, 1.3, 1.4)))
    return casting.instance(mounts)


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
    for z, h in ((.14, .25), (.74, .045), (.96, .07)):
        window.box((0, 0, z), (.96, .115, h))
    lattice = Part("楚天台 · 直棂与横披", "bronze")
    for x in (-.32, -.16, .16, .32):
        lattice.box((x, -.014, .51), (.02, .058, .5))
    transom = Part("楚天台 · 廊下粉壁", "plaster")
    transom.box((0, .009, .848), (.88, .068, .155))
    for x in (-.25, .25):
        lattice.box((x, -.017, .845), (.028, .06, .175))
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
    """The two projecting balconies have their own eaves set below the main slopes."""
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
    curl.box((0, -.041, .708), (.085, .08, .149))
    return (field.instance(frames) + cap.instance(frames) + edge.instance(frames)
            + courses.instance(frames, "near") + curl.instance(frames, "near"))


def entrance(site, detail):
    """Three vaulted bays step forward from the base over the bells and sunrise reliefs."""
    cap = site.part("迎宾殿 · 连拱披檐", "roofGold")
    wall = site.part("迎宾殿 · 粉墙", "plaster")
    posts = site.part("迎宾殿 · 抱柱", "vermilion")
    panel = site.part("丹凤朝阳 · 石刻", "stone")
    inlay = detail.part("丹凤朝阳 · 铜饰", "bronze")
    scroll = detail.part("迎宾殿 · 卷云纹", "timber")
    for x in (-7.5, -2.58, 2.58, 7.5):
        posts.cylinder(x, -8.52, PLATFORM, 6.66, .19, 8)
    for x in (-5.04, 0, 5.04):
        z = 6.6 if x else 6.87
        curve = [(x + 2.52 * cos(i * pi / 10), z + (1.19 if x else 1.66) * sin(i * pi / 10))
                 for i in range(11)]
        elevation_prism(wall, [(x - 2.52, z - .31), (x + 2.52, z - .31)] + curve, -8.80, -5.42)
        for sign in (-1, 1):
            path = [(0, .04), (.51, .49), (1.03, .52), (1.39, .22), (1.21, .055), (.96, .21)]
            for (a, b), (c, d) in zip(path, path[1:]):
                scroll.beam((x + sign * a, -8.84, z + b), (x + sign * c, -8.84, z + d), .114)
        outer = [(x + (u - x) * 1.03, h + .15) for u, h in curve]
        elevation_prism(cap, outer + curve[::-1], -9.03, -5.4)
        cap.box((x, -8.75, z - .26), (5.34, .87, .18))
        if x:
            slab(panel, x, -8.34, 4.43, .31, PLATFORM, 6.36)
            sign = 1 if x > 0 else -1
            disk = [(x - sign * .71 + .45 * cos(k * pi / 8), 5.56 + .45 * sin(k * pi / 8))
                    for k in range(16)]
            elevation_prism(inlay, disk, -8.57, -8.49)
            for j in range(3):
                plume = [(-1.86, 4.24), (-.85, 4.48), (.12, 4.43), (1.10, 4.81),
                         (1.89, 5.51), (1.24, 4.95), (.15, 4.63), (-.85, 4.61)]
                elevation_prism(inlay, [(x + sign * u, h + j * .30) for u, h in plume[::sign]],
                                -8.58, -8.49)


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
    approach(site, detail)
    entrance(site, detail)
    copies = {key: [] for key in ("pillar", "window", "bracket", "rail")}
    ribs, gables, bells = [], [], []
    # Floor level, colonnade width/depth, eave height, overhang, bays, balcony projection.
    tiers = (
        (PLATFORM, 20.8, 14.8, 7.22, 1.91, 5, 0),
        (9.22, 16.2, 12.6, 12.41, 1.27, 5, 2.13),
        (13.86, 14.7, 11.6, 17.73, 1.77, 5, 2.02),
        (19.09, 12.6, 9.6, 21.68, 1.64, 5, 0),
        (24.15, 7.5, 6.9, 27.34, 1.86, 3, 0),
    )
    ridge = 29.90
    for i, (z, w, d, eave, overhang, bays, projection) in enumerate(tiers):
        label = f"第{i+1}层"
        gallery(site, label, z, w, d, eave - z, bays, i in (1, 2, 3), projection, copies)
        top = i == len(tiers) - 1
        next_z, iw, inner_d = (ridge + .22, .12, .12) if top else tiers[i + 1][:3]
        canopy(site, detail, label, eave, w + overhang * 2, d + overhang * 2, iw, inner_d,
               next_z - eave - .22, ribs, bells)
        if projection:
            portico(site, label, w * .60, -d / 2 - projection, eave - .19, 1.18, ribs)
        if top:
            for side in range(4):
                dx, dy = turn(0, -4.32, side)
                gables.append(placement((dx, 1 + dy, eave + .26), side * pi / 2, (3.04, 4.36, 2.46)))
        elif i == 3:
            for x in (-4.81, 4.81):
                gables.append(placement((x, -4.97, eave + .18), 0, (2.33, 2.86, 1.63)))

    rib = Part("楚天台 · 筒瓦", "roofGold")
    for (t, h, _), (u, k, _) in zip(SWEEP, SWEEP[1:]):
        for s in (-1, 1):
            rib.solid([(0, t, h + .032), (.045 * s, t, h - .006),
                       (.045 * s, u, k - .006), (0, u, k + .032)], [(0, 1, 2, 3)[::s]])
    bell = Part("楚天台 · 檐铃", "ink")
    bell.cylinder(0, 0, -.49, .03, .026, 5)
    bell.lathe([(.132, -.56), (.074, -.38), (.037, -.34)], sides=6)
    bell.box((0, 0, -.633), (.066, .066, .18))
    objects = phoenixes(site, ridge - .04)
    objects.extend(bell.instance(bells, "near"))
    objects.append(nameboard(site, -2.78, 26.21))
    objects.extend(rib.instance(ribs, "near"))
    objects.extend(joinery(copies))
    objects.extend(pediments(gables))
    return site.finish() + detail.finish(lod="near") + objects
