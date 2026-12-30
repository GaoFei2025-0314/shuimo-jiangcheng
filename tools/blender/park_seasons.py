"""Four Seasons stone arches, east of Baiyun Pavilion on the Sheshan ridge.

The park gives about 7 × 8 m, six stone drums, 34 bracket sets and twelve
corners per arch. Lengths are metres. Local -Y is the west inscription. The
spring pair registers the common structure, not the motifs on the other gates.
"""

from math import cos, hypot, pi, sin

from gardens import Assembly, loft, slab
from mesh import Part, placement
from tower import raised_inscription, upright

REFERENCE_KEY = "park_seasons"
# After turning the 8 m scan, its posts are centred at (-.695, +.73).
# Do not use the full bounding box: the scan includes part of a path lamp.
REFERENCE = (8.0, -90, (.695, -.73, 0))
DIRECTION = (.26, -1, .112)
SUN = (1.04, .96, -1.03)
DETAILS = (
    ("reverse", "东面 · 诗额与石鼓", (0, 0, 4.0), (-.19, 1, .075), 10.2),
    ("carving", "画壁 · 鹤纹与镂花枋", (0, 0, 5.36), (-.113, -1, -.032), 4.95),
)

# Summer reads 風 in the plate and in Zhang Shengyi's 武汉文史资料 essay.
VERSES = (
    ("煙繞鶴樓", "綠滿高觀"),
    ("荷風送香", "竹露滴清"),
    ("白花浪濺", "紅葉林籠"),
    ("玉樹參差", "銀洲浩蕩"),
)
MOTIFS = ("鹤舞", "鹤翔", "鹤鸣", "鹤栖")
# Approximate centres of OSM ways 1490035665–68 in the spring gate frame.
CENTRES = ((0, 0), (.95, 39.59), (1.17, 80.59), (.025, 108.11))
POST = 2.095


def oval(part, side, x, z, rx, rz, depth, relief, count=16):
    outline = [(x + rx * cos(i * 2 * pi / count), z + rz * sin(i * 2 * pi / count))
               for i in range(count)]
    upright(part, side, outline, -depth - relief, -depth)


def flowing(path):
    """Round changes of direction on the stone feathers and cloud scrolls."""
    for _ in range(2):
        points = [path[0]]
        for (x, z), (u, v) in zip(path, path[1:]):
            points.extend(((.75 * x + .25 * u, .75 * z + .25 * v),
                           (.25 * x + .75 * u, .25 * z + .75 * v)))
        path = points + [path[-1]]
    return path


def stroke(part, side, path, width, depth, relief=.009, *, taper=1):
    """A raised ribbon on a vertical stone tablet, with a narrowing tip."""
    left, right = [], []
    for i, (x, z) in enumerate(path):
        a, b = path[max(0, i - 1)]
        c, d = path[min(len(path) - 1, i + 1)]
        r = width * .5 * (1 + (taper - 1) * i / (len(path) - 1)) / hypot(d - b, c - a)
        dx, dz = (d - b) * r, (a - c) * r
        left.append((x + dx, z + dz))
        right.append((x - dx, z - dz))
    upright(part, side, left + right[::-1], -depth - relief, -depth)


def scroll(part, side, x, z, radius, depth, width, sign=1):
    steps = 34
    pts = []
    for k in range(steps + 1):
        t = k / steps
        r = radius * (1 - .93 * t)
        a = t * 3.5 * pi
        pts.append((x + sign * r * cos(a), z + r * sin(a)))
    stroke(part, side, pts, width, depth, taper=.44)


def stone_feet(site, season, web):
    """Three radial supports at each shaft. The winter ones have a straight shoulder."""
    foot = site.part("柱础 · 条石", "bridgeSteel")
    shaft = site.part("双柱 · 青灰石", "granite")
    drum = Part(site.name + " / 柱脚 · 六面石鼓", "granite")
    curls = Part(site.name + " / 石鼓 · 回云", "paleGranite")
    p = [(.0, .335), (.735, .335), (.735, .50)]
    if season == 3:
        p += [(.66, 1.64), (.42, 1.71), (.30, 2.42)]
    elif web:
        p += [(.754, .997), (.51, 1.295), (.582, 1.574),
              (.313, 1.858), (.353, 2.149), (.19, 2.42)]
    else:
        # Stacked diminishing lobes meet the pilaster at about 2.4 m.
        p += [(.72, .61), (.657, .676), (.732, .80), (.764, .925),
              (.745, 1.06), (.68, 1.171), (.555, 1.281), (.47, 1.306),
              (.548, 1.416), (.57, 1.555), (.522, 1.682), (.43, 1.765),
              (.353, 1.785), (.42, 1.867), (.404, 1.94), (.318, 1.967),
              (.302, 2.013), (.34, 2.081), (.344, 2.167), (.278, 2.265), (.18, 2.42)]
        slab(drum, .36, 0, .744, .23, .337, .46)
        for side, sign in ((0, 1), (2, -1)):
            for x, z, r in ((.353, .943, .32), (.272, 1.54, .225), (.171, 2.12, .129)):
                oval(drum, side, x * sign, z, r, r, .09, .021, 22)
                scroll(curls, side, sign * x, z, .89 * r, .11, r * .082, sign)
            for z in (.497, .552):
                stroke(curls, side, [(sign * .066, z), (sign * .677, z)], .019, .093)
    p.append((0, 2.42))
    upright(drum, 0, p, -.095, .095)
    if not web:
        foot.bevel = (.011, 2)
        shaft.bevel = (.009, 2)
        drum.bevel = (.006, 2)
    placements = []
    for s in (-1, 1):
        x = s * POST
        slab(foot, s * 2.456, 0, 1.412, 2.05, -.062, .35)
        slab(shaft, x, 0, .5, .56, .343, 5.015)
        for t in (-1, 1):
            placements.append(placement((x, t * .255, 0), t * pi / 2))
        placements.append(placement((x + s * .228, 0, 0), 0 if s > 0 else pi))
        if not web:
            slab(shaft, s * 2.456, 0, 1.425, 2.065, .31, .351)
    return drum.instance(placements) + curls.instance(placements)


def lintel_relief(site):
    """Low relief on the scroll-shaped lower beam and its cloud spandrels."""
    bands = site.part("下额枋 · 如意回纹", "granite")
    crests = site.part("下额枋 · 双龙戏珠", "paleGranite")
    for side in (0, 2):
        oval(bands, side, 0, 3.838, .104, .106, .264, .032)
        oval(crests, side, 0, 3.838, .081, .083, .292, .014)
        for s in (-1, 1):
            for x, z, r in ((1.48, 3.422, .093), (1.713, 3.376, .123)):
                scroll(bands, side, s * x, z, r, .188, .021, s)
            for i in range(3):
                x = 1.157 + i * .247
                knot = [(0, -.173), (.109, 0), (0, .173), (-.109, 0), (0, -.173)]
                for k in (1, .627):
                    stroke(bands, side, [(s * (x + k * a), 3.836 + k * b) for a, b in knot],
                           .021, .267, .018)
                oval(crests, side, x * s, 3.836, .034, .032, .265, .025, 8)
            # Low, serpentine figures in the centre register with the rounded stone face.
            path = [(.29 + i * .022, 3.84 + .083 * sin(i * .271)) for i in range(34)]
            stroke(bands, side, [(s * x, z) for x, z in path], .116, .265, .029, taper=.18)
            stroke(crests, side, [(s * x, z + .024) for x, z in path], .02, .292, taper=.23)
            for j in range(4, 25, 3):
                x, z = path[j]
                oval(crests, side, s * x, z - .007, .012, .011, .285, .014, 8)
            head = [(.118, 3.867), (.223, 3.92), (.266, 3.985), (.291, 3.959),
                    (.404, 4.0), (.337, 3.92), (.368, 3.868), (.247, 3.818),
                    (.15, 3.824), (.24, 3.842)]
            upright(crests, side, [(s * x, z) for x, z in head], -.305, -.265)
            oval(bands, side, s * .239, 3.898, .016, .016, .301, .009, 9)
            for j, x in enumerate((.38, .575, .762)):
                sign = -1 if j % 2 == 0 else 1
                stroke(crests, side, [(s * x, 3.831), (s * (x + .052), 3.84 + sign * .114),
                                      (s * (x + .132), 3.84 + sign * .165)],
                       .035, .266, .026, taper=.39)


def lintel(site, season, web):
    beam = site.part("额枋 · 石梁", "bridgeSteel")
    cornice = site.part("额枋 · 线脚", "granite")
    tablet = site.part("额枋 · 诗板", "granite")
    lettering = site.part("诗额 · " + " · ".join(VERSES[season]), "pineNeedles")
    lettering.local_frame = "micro"
    if web:
        slab(beam, 0, 0, 3.72, .52, 3.56, 4.112)
        for side in (0, 2):
            oval(cornice, side, 0, 3.838, .109, .109, .258, .027, 7)
            for s in (-1, 1):
                crest = [(.146, 3.863), (.285, 3.958), (.542, 3.783),
                         (.837, 3.913), (.52, 3.701), (.273, 3.835)]
                upright(cornice, side, [(s * x, z) for x, z in crest], -.28, -.253)
    else:
        cornice.bevel = (.006, 2)
        # In section the carved fascia rolls under, the tablet above it is flat.
        outline = [(-.18, 3.56), (.18, 3.56), (.233, 3.604), (.273, 3.676),
                   (.273, 3.984), (.24, 4.067), (.197, 4.11), (-.197, 4.11),
                   (-.24, 4.067), (-.273, 3.984), (-.273, 3.676), (-.233, 3.604)]
        upright(beam, 1, outline, -1.856, 1.856)
        slab(beam, 0, 0, 4.80, .558, 4.736, 4.79)
        slab(cornice, 0, 0, 5.19, .65, 4.79, 4.946)
        slab(beam, 0, 0, 5.235, .678, 4.932, 4.966)
        slab(beam, 0, 0, 3.72, .449, 4.065, 4.118)
        for s in (-1, 1):
            slab(beam, s * 1.821, 0, .056, .453, 4.11, 4.762)
        lintel_relief(site)
    slab(tablet, 0, 0, 3.71, .402, 4.10, 4.76)
    for side, text in zip((0, 2), VERSES[season]):
        raised_inscription(lettering, text, side, -.201, 4.426, .697, .000473, .014,
                           face_only=web)
    slab(cornice, 0, 0, 5.31, .725, 4.768 if web else 4.958, 5.10)
    for s in (-1, 1):
        knee = [(1.29, 3.57), (1.85, 3.57), (1.85, 3.216), (1.698, 3.216),
                (1.43, 3.323), (1.29, 3.474)]
        upright(beam, 0, [(s * x, z) for x, z in knee], -.191, .191)
        if not web:
            outside = [(2.33, 4.246), (2.445, 4.339), (2.499, 4.513), (2.481, 4.617),
                       (2.547, 4.712), (2.56, 4.842), (2.33, 4.842)]
            upright(beam, 0, [(s * x, z) for x, z in outside], -.216, .216)
            trim = site.part("额枋 · 云肩", "granite")
            for side in (0, 2):
                scroll(trim, side, 2.405 * s, 4.597, .068, .214, .017, s)


def crane(site, side, motif, x, z, sign, pose):
    """Separate silhouettes for outstretched, bowed, calling and folded birds."""
    body = site.part(motif + " · 鹤身", "granite")
    feather = site.part(motif + " · 羽翅", "paleGranite")
    cut = site.part(motif + " · 刀口", "qcSlate")

    def local(path):
        return [(x + sign * u, z + v) for u, v in path]

    if pose == "flight":
        neck = [(.083, .015), (.149, .06), (.255, .078), (.354, .105)]
        for d in (-1, 1):
            stroke(body, side, local([(-.05, -.005), (-.23, d * .035), (-.481, d * .061)]),
                   .02, .212, .031, taper=.55)
    else:
        neck = {
            "bow": [(.073, .023), (.154, .135), (.214, .155), (.254, .12), (.262, .065)],
            "stand": [(.069, .015), (.127, .094), (.107, .175), (.124, .273), (.16, .304)],
            "call": [(.08, .012), (.161, .11), (.182, .228), (.146, .346)],
            "rest": [(.051, .046), (.109, .089), (.13, .161), (.097, .224), (.03, .243), (-.027, .217)],
        }[pose]
        for d in (-1, 1):
            step = d * .046
            leg = [(step, -.03), (step * .81, -.14), (step * 1.49, -.241), (step * 1.5 + .056, -.247)]
            if pose == "bow" and d < 0:
                leg = [(-.023, -.036), (-.127, -.085), (-.165, -.163), (-.118, -.165)]
            stroke(body, side, local(leg), .022, .213, .03, taper=.51)
    outline = [(-.209, .025), (-.107, .042), (-.023, .073), (.073, .068), (.13, .034),
               (.113, -.027), (.05, -.069), (-.044, -.076), (-.125, -.036), (-.159, -.048)]
    upright(body, side, local(outline), -.251, -.212)
    stroke(body, side, flowing(local(neck)), .063, .212, .043, taper=.53)
    a, b = neck[-1]
    oval(feather, side, x + sign * a, z + b, .044, .032, .214, .046)
    dx, dz = {"bow": (.074, -.125), "call": (.036, .121),
              "rest": (-.118, -.071)}.get(pose, (.127, -.015))
    if pose == "call":
        # The upturned bill starts beside the eye. Its base wraps under the tip.
        bill = [(.013, -.005), (.034, .003), (dx, dz), (.011, .015)]
    else:
        bill = [(-.012, 0), (.008, .014), (dx, dz), (0, -.01)]
    upright(body, side, local([(a + u, b + v) for u, v in bill]), -.268, -.22)
    oval(cut, side, x + sign * a, z + b + .012, .006, .006, .254, .017, 8)
    # A fan of overlapping tapered vanes leaves an engraved shadow between layers.
    for i in range(6):
        t = i / 5
        if pose == "flight":
            wing = [(.075, .013), (-.138, .091 + t * .057), (-.242, .11 + t * .124),
                    (-.411 + t * .141, .044 + t * .197)]
        elif pose == "rest":
            wing = [(.062, .045), (-.053, .021 - t * .033), (-.128, .047 - t * .065),
                    (-.222 + t * .052, .085 - t * .14)]
        else:
            wing = [(.03, .021), (-.047, .092 - t * .072), (-.167, .19 - t * .135),
                    (-.31 + t * .022, .226 - t * .214)]
        stroke(feather, side, flowing(local(wing)), .046, .213, .043 + i * .004, taper=.26)
    if pose == "flight":
        for i in range(5):
            wing = [(.04, -.012), (-.072, -.08), (-.112 - i * .04, -.114 - i * .011),
                    (-.238 - i * .047, -.182 + i * .017)]
            stroke(body, side, flowing(local(wing)), .041, .213, .03 + i * .003, taper=.22)


def picture(site, season, web):
    motif = MOTIFS[season]
    field = site.part("画壁 · " + motif, "bridgeSteel")
    frame = site.part("画壁 · 边柱与压顶", "granite")
    slab(field, 0, 0, 1.525, .431, 5.094, 6.237)
    slab(frame, 0, 0, 1.970, .668, 6.18, 6.382)
    for s in (-1, 1):
        slab(frame, s * .813, 0, .155, .561, 5.096, 6.315)
    slab(frame, 0, 0, 1.869, .579, 5.084, 5.248)
    if not web:
        frame.bevel = (.006, 2)
        slab(field, 0, 0, 1.913, .606, 6.137, 6.206)
        slab(frame, 0, 0, 2.013, .694, 6.299, 6.394)
    for side in (0, 2):
        if web:
            if season == 1:
                shape = [(-.61, 5.84), (-.32, 5.79), (0, 5.611), (.184, 5.836),
                         (.59, 5.93), (.24, 5.74), (.045, 5.526), (-.147, 5.531)]
                upright(frame, side, shape, -.244, -.21)
            else:
                for sign in (-1, 1):
                    head = (5.724 if sign < 0 else 5.976, 0, 5.994, 5.721)[season]
                    shape = [(.038, head - .016), (.182, head), (.266, 5.68), (.573, 5.82),
                             (.447, 5.607), (.199, 5.575), (.142, head - .051)]
                    upright(frame, side, [(sign * x, z) for x, z in shape], -.244, -.21)
            continue
        relief = site.part(motif + " · 云气", "granite")
        wave = site.part(motif + " · 水纹", "bridgeSteel")
        for j in range(8):
            x = (j - 3.5) * .18
            path = [(x + .092 * cos(i * pi / 10), 5.164 + .032 * sin(i * pi / 10) * (-1) ** j)
                    for i in range(11)]
            stroke(wave, side, path, .018, .287, .011)
        for s in (-1, 1):
            for m, h, r in ((.569, 6.018, .077), (.392, 6.033, .062), (.267, 6.065, .049)):
                scroll(relief, side, s * m, h, r, .212, .015, s)
            bank = [(.035, 6.096), (.164, 6.128), (.213, 6.002), (.341, 6.018),
                    (.389, 5.942), (.492, 5.989), (.55, 5.882), (.69, 5.958)]
            stroke(relief, side, flowing([(s * u, v) for u, v in bank]), .031, .212, .024, taper=.72)
            edge = [(.711, 5.307), (.711, 5.92), (.65, 6.096), (.62, 6.113), (.259, 6.125)]
            stroke(relief, side, [(s * u, v) for u, v in edge], .027, .212, .018)
        if season == 0:
            for j in range(2):
                for i in range(5 - j):
                    x = (i - 2 + j * .5) * .277
                    for r in (.079, .11, .141):
                        path = [(x + r * cos(k * pi / 12), 5.268 + j * .072 + r * .76 * sin(k * pi / 12))
                                for k in range(13)]
                        stroke(relief, side, path, .014, .213, .017 + (1 - j) * .009)
            crane(site, side, motif, -.299, 5.651, 1, "bow")
            crane(site, side, motif, .301, 5.631, -1, "stand")
        else:
            for j in range(3):
                path = [(i * .031 - .651, 5.328 + j * .046 + .034 * sin(i * .54 + j * .43)) for i in range(43)]
                stroke(relief, side, path, .021, .212, .024, taper=.52)
            if season == 1:
                crane(site, side, motif, .038, 5.699, 1 if side else -1, "flight")
            elif season == 2:
                crane(site, side, motif, -.277, 5.607, 1, "call")
                crane(site, side, motif, .273, 5.595, -1, "call")
            else:
                crane(site, side, motif, -.287, 5.649, 1, "rest")
                crane(site, side, motif, .282, 5.627, -1, "bow")


def supports(site, web):
    """Three trabeated bays. The cross-members visibly bridge the open lights."""
    cross = site.part("穿枋 · 通花", "bridgeSteel")
    blocks = site.part("栌斗与枋头", "granite")
    stems = Part(site.name + " / 斗栱 · 出跳", "bridgeSteel")
    tips = Part(site.name + " / 斗栱 · 承椽与挑头", "granite")
    if web:
        profile = [(-.055, 0), (-.365, 0), (-.558, .368), (-.765, .469),
                   (-.908, .689), (-.908, .871), (-.055, .871)]
    else:
        profile = [(-.025, 0), (-.307, 0), (-.378, .094), (-.378, .205),
                   (-.448, .212), (-.492, .294), (-.492, .369), (-.562, .369),
                   (-.634, .47), (-.634, .558), (-.708, .558), (-.752, .632),
                   (-.752, .701), (-.837, .701), (-.894, .77), (-.894, .879), (-.025, .879)]
        slab(tips, 0, -.2, .219, .334, -.003, .086)
        for j in range(4):
            y = -.32 - .132 * j
            h = .181 + .171 * j
            slab(tips, 0, y, .164, .204, h, h + .062)
            slab(tips, 0, y + .058, .233, .117, h + .048, h + .107)
        upright(tips, 0, [(-.313, .874), (.313, .874), (.313, .748), (.228, .69),
                          (.096, .69), (.051, .636), (-.051, .636), (-.096, .69),
                          (-.228, .69), (-.313, .748)], -.556, -.456)
        stems.bevel = tips.bevel = (.004, 1)
    upright(stems, 1, profile, -.068, .068)
    places = []
    for bay in (-1, 0, 1):
        top = bay == 0
        z = 6.38 if top else 5.094
        axes = (-.816, 0, .816) if top else (bay * .918, bay * POST)
        mid = sum(axes) / len(axes)
        span = max(axes) - min(axes) + .132
        slab(cross, mid, 0, span, .389, z + .609 if not web else z + .308, z + .881)
        for x in axes:
            for t in (0, pi):
                places.append(placement((x, 0, z), t))
            if not web:
                slab(blocks, x, 0, .185, .242, z, z + .804)
                slab(blocks, x, 0, .301, .628, z, z + .082)
        if top:
            # 6 façade brackets + 8 end brackets, through-lights in the upper beam.
            for sign in (-1, 1):
                for y in (-.321, -.107, .107, .321):
                    places.append(placement((sign * .805, y, z), sign * pi / 2))
            if web:
                continue
            for centre in (-.406, .406):
                for offset in (-.21, 0, .21):
                    x = centre + offset
                    for s in (-1, 1):
                        arch = [(x + .058 * cos(i * pi / 10), z + .442 + s * .053 * sin(i * pi / 10))
                                for i in range(11)]
                        arch.extend([(x - .105, z + .442), (x - .105, z + .442 + s * .18),
                                     (x + .105, z + .442 + s * .18), (x + .105, z + .442)])
                        upright(cross, 0, arch, -.146, .146)
                slab(blocks, centre, 0, .677, .322, z + .208, z + .269)
        else:
            # 4 on the façades and 3 at each return. The inner bearing meets the panel.
            for y in (-.225, 0, .225):
                places.append(placement((bay * POST, y, z), bay * pi / 2, (1, 1.165, 1)))
                places.append(placement((bay * .84, y, z), bay * pi / 2, (1, .488, 1)))
            if web:
                continue
            for dz in (.22, .537):
                slab(cross, mid, 0, 1.008, .279, z + dz, z + dz + .081)
            for j in range(-1, 2):
                for s in (-1, 1):
                    x = mid + j * .255
                    cross.beam((x - .211 * s, 0, z + .266), (x + .211 * s, 0, z + .569),
                               .251 + .014 * s, .05)
        for x in axes:
            for s in (-1, 1):
                bracket = [(x, z + .108), (x + s * .139, z + .149),
                           (x + s * .179, z + .24), (x, z + .303)]
                upright(blocks, 0, bracket, -.132, .132)
        for s in (-1, 1):
            slab(blocks, mid, s * .455, span + .279, .11, z + .704, z + .854)
            slab(cross, mid, s * .685, span + .388, .105, z + .771, z + .876)
    assert len(places) == 34
    return stems.instance(places) + tips.instance(places)


def finial(site, x, z, sign, web):
    body = site.part("正脊 · 鱼尾", "bridgeSteel")
    profile = [(-.258, -.019), (.066, -.025), (.176, .089), (.239, .33),
               (.096, .259), (-.042, .275), (.002, .152)]
    if not web:
        profile = [(-.295, -.013), (.046, -.048), (.144, .011), (.173, .09), (.173, .218),
                   (.246, .315), (.197, .33), (.105, .299), (.082, .252), (.038, .296),
                   (-.054, .287), (-.094, .254), (.016, .219), (.033, .175), (-.082, .182),
                   (-.113, .136), (-.238, .124), (-.276, .095), (-.217, .048), (-.293, .036)]
        ridges = site.part("正脊 · 鳞纹", "granite")
        for side, t in ((0, 1), (2, -1)):
            scroll(ridges, side, t * (x + sign * .07), z + .103, .081, .089, .021, sign * t)
            for dz in (.011, .051):
                stroke(ridges, side, [(t * (x + sign * a), z + dz + b)
                                      for a, b in ((-.194, .011), (-.106, .006), (-.019, .04))],
                       .014, .087)
    upright(body, 0, [(x + sign * a, z + b) for a, b in profile], -.09, .09)


def roof(site, wing, web):
    """Hip and ridge sections swept from an upturned stone drip to a straight spine."""
    fascia = site.part("三楼 · 檐口", "granite")
    slope = site.part("三楼 · 瓦垄", "bridgeSteel")
    ribs = site.part("三楼 · 戗脊与瓦当", "granite")
    # Wings abut the side of the carved tablet. Only the outer corners rise sharply.
    if wing:
        end = 3.5 if web else 3.456
        x0, x1 = (.805, end) if wing > 0 else (-end, -.805)
        l, r = (.828, 2.767) if wing > 0 else (-2.767, -.828)
        half, lip = .968, 6.054
    else:
        x0, x1 = -1.986, 1.986
        l, r = -1.286, 1.286
        half, lip = 1.058, 7.34
    eaves = ((x0, -half), (x1, -half), (x1, half), (x0, half))
    crown = ((l, -.122), (r, -.122), (r, .122), (l, .122))

    def point(edge, t, u, h, lift):
        a, b = edge, (edge + 1) % 4
        x, y = [(1 - t) * i + t * j for i, j in zip(eaves[a], eaves[b])]
        k, m = [(1 - t) * i + t * j for i, j in zip(crown[a], crown[b])]
        up = abs(2 * t - 1) ** 5 * .228
        if wing and abs(x) < 1.4:
            up *= .14
        return x + u * (k - x), y + u * (m - y), lip + h + up * lift

    counts = (4, 2) if web else (20, 12)

    def ring(*section):
        return [point(edge, j / counts[edge % 2], *section)
                for edge in range(4) for j in range(counts[edge % 2])]

    underside = ring(.247, -.114, 0)
    lower = ring(.012, -.086, 1)
    drip = ring(0, 0, 1)
    profile = [(0, 0, 1), (.32, .049, .38), (.69, .143, .09), (1, .271, 0)]
    loft(fascia, [underside, lower, drip], cap=False)
    fascia.solid(underside, [tuple(reversed(range(len(underside))))])
    rings = [drip, ring(*profile[-1])] if web else [ring(*section) for section in profile]
    loft(slope, rings, cap=False)
    slope.solid(rings[-1], [tuple(range(len(drip)))])
    if not web:
        for edge in range(4):
            width = x1 - x0 if edge % 2 == 0 else 2 * half
            n = round(width / .123)
            for i in range(n):
                row = [point(edge, i / n, *p) for p in profile]
                a, b, c = row[0]
                # Keep the sides sparse near the hip, where the courses converge.
                if edge % 2 == 0 or i % 2 == 0:
                    for j, (start, end) in enumerate(zip(row, row[1:])):
                        if edge % 2 and j > 1 and i:
                            break
                        ribs.beam(start, end, .085 if i == 0 else .028, .069 if i == 0 else .023)
                if edge in (0, 2):
                    side, sign = (0, 1) if edge == 0 else (2, -1)
                    oval(ribs, side, a * sign, c - .033, .047, .054, half - .022, .037, 9)
                if i == 0 and abs(a) > 1.4:
                    # The return of the upturned eave is carved as a projecting head.
                    s = 1 if a > 0 else -1
                    hook = [(a - s * u, c + v) for u, v in ((.214, -.159), (.059, -.111),
                            (0, -.064), (0, .056), (.041, .095), (.077, .009), (.143, -.056))]
                    upright(ribs, 0, hook, b - .061, b + .061)
    slab(fascia, (l + r) / 2, 0, r - l, .227, lip + .257, lip + .421)
    if not web:
        slab(slope, (l + r) / 2, 0, r - l + .03, .254, lip + .372, lip + .412)
    for x, sign in ((l, -1), (r, 1)):
        if wing == 0 or sign == wing:
            finial(site, x, lip + .33, sign, web)


def build(web=False, season=0):
    """Single gate in west-to-east order, spring = 0 through winter = 3."""
    if season not in range(4):
        raise ValueError("season must be 0, 1, 2 or 3")
    site = Assembly("四季牌坊 / " + "春夏秋冬"[season] + "坊")
    linked = stone_feet(site, season, web)
    lintel(site, season, web)
    picture(site, season, web)
    linked.extend(supports(site, web))
    for wing in (-1, 0, 1):
        roof(site, wing, web)
    return site.finish() + linked


def build_group(web=False):
    """Uncompressed ridge layout with the origin at the centre of the spring gate."""
    objects = []
    for index, (x, y) in enumerate(CENTRES):
        for obj in build(web, index):
            obj.matrix_world = placement((x, y, 0)) @ obj.matrix_world
            objects.append(obj)
    return objects
