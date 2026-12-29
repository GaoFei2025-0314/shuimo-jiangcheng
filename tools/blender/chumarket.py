"""磨山楚市 · 石阙、沿街商铺与临湖挑廊。

The reference reconstruction captures a piece of one shopfront. Register
the tiles to the west row. The 29 units and 200 m street recover the larger
scale from local descriptions. Offsets and unseen back rooms are inferred.
"""
from math import cos, pi, sin, tau

from gardens import Assembly, balcony, slab
from mesh import Part, placement
from roofwork import gable_roof, swept, tablet


REFERENCE = (12.94, 0., (-5.44, -65.41, -.83))
DIRECTION = (.96, -1., .728)
EXPOSURE = -.165
BACKDROP = (.807, .769, .675, 1)
SUN = (-.561, .691, -.955)
DETAILS = (
    ("portal", "石阙 · 双层挑檐与楚市题额", (0, -91.4, 4.66), (.138, -1., .135), 19.91),
    ("lane", "檐下 · 商铺木窗与灯市", (-1.01, -56.9, 3.647), (.268, -1., .632), 20.3),
    ("terrace", "临湖挑廊与内街", (-1.55, 29., 5.4), (-1., -.513, .79), 55.),
)
SIDES = (-1, 1)


def copies(site, places):
    for part in site.parts.values():
        part.instance(places)


def cylinders(site, places, web):
    amber = site.part("竹灯 · 罩", "ochre")
    silk = site.part("竹灯 · 穗", "qcRed")
    lock = site.part("竹灯 · 竹骨", "roofGold")
    thread = site.part("挂丝", "qcScreen")
    for x, y, z in places:
        amber.lathe([(.162, -.697), (.205, -.642), (.205, -.056), (.172, 0)],
                    (x, y, z), sides=6 if web else 16)
        silk.cylinder(x, y, z-.783, z-.689, .125, 6 if web else 12)
        if not web:
            thread.cylinder(x, y, z-.073, z+.352, .015, 5)
            for j in range(5):
                lock.cylinder(x, y, z-.649+j*.146, z-.632+j*.146, .212, 16)
            for k in range(8):
                angle = tau*k/8
                lock.cylinder(x+.202*cos(angle), y+.202*sin(angle), z-.683, z-.011, .009, 6)


def shop(style, web):
    """Four plans share materials, but step independently along the two rows."""
    w, d, eave = ((9.245, 7.5, 4.416), (10.821, 7.623, 4.134),
                  (9.12, 8.27, 7.004), (10.68, 7.816, 6.96))[style]
    upper = style >= 2
    site = Assembly(f"楚市 · {style+1}号铺面")
    columns = site.part("柱网", "qcScreen")
    screen = site.part("门扇", "chuLacquer")
    sill = site.part("门槛", "wtStone")
    plaster = site.part("粉墙", "plaster" if style%2 else "jhGranite")
    frame = site.part("窗棂", "timber")
    glass = site.part("廊内", "deepGlass")
    tile = site.part("滴水", "qcSlate")
    front, along = -d/2, w/2
    step = w/4
    slab(sill, 0, -.27, w, d+.89, -.077, .317)
    slab(sill, 0, front-.826, w-.32, .392, .08, .198)
    slab(plaster, 0, .331, w-.19, d-.842, .264, eave-.263)
    slab(columns, 0, front-.008, w+.21, .256, 3.239, 3.585)
    for s in SIDES:
        slab(columns, s*(along-.068), .072, .19, d+.254, .247, eave-.149)
        slab(columns, 0, s*(d/2-.411), w+.113, .237, eave-.473, eave-.107)
    for i in range(5):
        x = -along + i*step
        columns.cylinder(x, front-.026, .182, 3.534, .119, 6 if web else 10)
        if not web:
            sill.cylinder(x, front-.026, .197, .646, .167, 8)
            columns.beam((x, front-.021, 2.748), (x, front-.815, 3.517), .152)
        if i == 4:
            continue
        mid = x+step/2
        slab(glass, mid, front+.671, step-.134, .11, .312, 3.298)
        if i == (style+1)%4:
            # Deeper opening at the recessed entrance, threshold flush to the lane.
            for s in SIDES:
                slab(screen, mid+s*step*.41, front+.438, .194, .647, .314, 3.16)
        else:
            slab(screen, mid, front+.553, step-.064, .188, .31, 1.115)
            for k in range(1, 3 if web else 9):
                slab(frame, x+step*k/(3 if web else 9), front+.581, .056, .117, 1.107, 3.256)
            if not web:
                for z in (1.217, 1.513, 2.256, 2.711, 3.028):
                    slab(frame, mid, front+.551, step-.122, .068, z, z+.056)
                for k in (-.663, 0, .663):
                    slab(columns, mid+k, front+.436, .503, .064, .437, .992)
        slab(columns, mid, -front-.018, step*.711, .126, 1.35, 2.892)
        if upper:
            for s in SIDES:
                slab(glass, mid, -s*(d/2-.629), step*.745, .422, 4.557, 6.37)
                slab(frame, mid, -s*(d/2-.405), .091, .081, 4.367, 6.511)
            if not web:
                for q in range(-3, 4):
                    slab(frame, mid+step*q/10, front+.342, .064, .13, 4.502, 6.397)
    if upper:
        swept(site, "腰檐", web, 0, -.05, 3.598, (w+.531, d+2.01), (w-.716, d-.577),
              .654, .163, tile="qcSlate", ridge="ink", fascia="qcScreen", soffit="timber",
              pitch=.211, thickness=.139, compact=True)
        slab(columns, 0, front, w, .864, 4.12, 4.47)
        for side in SIDES:
            for x in (-along, -step, 0, step, along):
                slab(columns, x, side*(-front-.158), .177, .246, 4.301, eave-.141)
        if style == 3:
            slab(columns, 0, -front+.871, w, 2.117, 3.863, 4.127)
            balcony(frame, 0, -front+.925, w-.195, 1.903, 4.132, height=1.041,
                    pitch=1.86 if web else .683, width=.118)
            for x in (-along+.283, 0, along-.283):
                slab(columns, x, -front+1.689, .275, .218, 0, 4.177)
    # A framed light gable at the ends, alternate shallow projections over the shop windows.
    rise = 1.363 + style*.149
    gable_roof(site, "悬山", web, 0, -.248, eave, w+.701, d+2.145, rise,
               tile="qcSlate", ridge="ink", gable="plaster", thickness=.227, turn=.186)
    for s in SIDES:
        x = s*(along+.055)
        slab(columns, x, -.248, .182, d+.997, eave-.391, eave-.02)
        slab(sill, s*along, 0, .138, d-.317, .27, .886)
        for z in ([1.095, 4.685] if upper else [1.095]):
            for y in (-1.855, .144, 2.143):
                slab(frame, s*along, y, .091, 1.458, z, z+1.815)
                slab(glass, s*(along+.053), y, .058, 1.203, z+.134, z+1.693)
                if not web:
                    for gy in (-.412, 0, .412):
                        slab(screen, s*(along+.085), y+gy, .108, .058, z+.131, z+1.701)
                    for dz in (.376, .92, 1.427):
                        slab(frame, s*(along+.079), y, .084, 1.234, z+dz, z+dz+.066)
        for side in SIDES:
            tile.beam((x, -.248+side*(d/2+.971), eave-.01), (x, -.248, eave+rise+.06), .168)
        if not web:
            for i in range(-3, 4):
                slab(columns, s*(along+.364), -.248+i*.983, .151, .119,
                     eave-.143, eave+rise*(1-abs(i)*.195))
    cylinders(site, [(-along+step*(i+.5), front-.343, 3.252) for i in range(4)], web)
    if not web:
        for i in range(7):
            y = -front+.09
            slab(frame, -w*.45+.15*w*i, y, .071, .114, 1.35, 2.898)
        for j in range(4):
            slab(site.part("柜台", "qcWood"), -along+.51+j*.527, front-.318,
                 .474, .614, .289, 1.059)
    return site


def market_gate(web):
    site = Assembly("楚市 · 石阙")
    ashlar = site.part("灰石", "wtStone")
    edge = site.part("檐口", "paleGranite")
    amber = site.part("凤鸟纹", "bronze")
    # Split, mirrored bird-shaped caps above the two tiers of each stone que.
    for sign in SIDES:
        x = 3.446*sign
        slab(edge, x, 0, 1.547, 1.47, 0, .4)
        slab(ashlar, x, 0, .876, .886, .289, 8.042)
        for k in range(2):
            z, w = 6.13+1.448*k, 3.325-.497*k
            slab(edge, x, 0, w, w*.757, z-.323, z-.057)
            swept(site, "石阙顶", web, x, 0, z-.074, (w, w*.757), (.947, .846), .526, .021,
                  tile="paleGranite", ridge="stone", fascia="wtStone",
                  soffit="wtStone", compact=True, thickness=.141, pitch=.248)
            for s in SIDES:
                ashlar.beam((x, .01, z-.907), (x+s*.879, .01, z-.246), .382, .33)
                ashlar.beam((x, 0, z-.832), (x, s*.786, z-.251), .333, .314)
        for j in range(9):
            a = .54+4.386*j/9
            b = .54+4.386*(j+1)/9
            def tip(t):
                return x+sign*.757*cos(t), 0, 8.678+.422*sin(t)
            edge.beam(tip(a), tip(b), .31, .231)
        edge.beam((x, 0, 8.035), (x+.29*sign, 0, 8.54), .248)
    slab(ashlar, 0, 0, 9.707, .784, 3.57, 4.631)
    slab(edge, 0, 0, 12.807, 2.112, 4.512, 4.884)
    swept(site, "门额", web, 0, 0, 4.886, (12.81, 2.18), (.954, .617), 1.197, .079,
          tile="wtStone", ridge="stone", fascia="wtStone", soffit="wtStone",
          thickness=.159, compact=True, pitch=.298)
    tablet(site, web, "楚市", (0, -.452, 4.099), 2.751, 1.076,
           face="wtStone", trim="wtStone", letters="bronze")
    for dx in (-.515, 0, .515):
        amber.cylinder(dx, 0, 5.86, 6.439, .103, 8)
        amber.cylinder(dx, 0, 6.425, 6.64, .231, 10)
    amber.box((0, 0, 6.261), (1.498, .213, .182))
    cylinders(site, [(s*5.664, 0, 4.297) for s in SIDES], web)
    copies(site, [placement((0, -94.21, .086))])


def lanterns(web):
    line = Assembly("灯市")
    cable = line.part("挑线", "qcScreen")
    coords = []
    for i in range(-4, 5):
        a = i*1.229
        z = 4.398+(i/4.)**2*.601
        coords.append((a, 0, z-.211))
        if i > -4:
            cable.beam((a-1.229, 0, 4.383+((i-1)/4.)**2*.601), (a, 0, z), .038)
    cylinders(line, coords, web)
    for s in SIDES:
        cable.cylinder(s*4.916, 0, .076, 5.172, .066, 6)
        cable.cylinder(s*4.916, 0, .096, .627, .129, 8)
    copies(line, [placement((0, y+.236*j, 0), 0)
                  for y in (-64.3, -15.5, 30.9, 70.64)
                  for j in (-8, 0, 8)])


def build(web=False):
    lane = Assembly("楚市")
    pavers = lane.part("中街 · 青石道", "granite")
    foot = lane.part("沿街散水", "wtStone")
    slab(pavers, 0, 0, 10.788, 200, -.152, .134)
    slab(foot, 0, -92.351, 19.874, 15.216, -.06, .116)
    slab(foot, 0, 1., 26.321, 179., -.114, .052)
    for side in SIDES:
        slab(foot, 4.362*side, 0, .536, 200, .118, .151)
        if not web:
            slab(lane.part("步道 · 压边", "paleGranite"), 4.09*side, 0, .188, 200, .127, .162)
    if not web:
        score = Part("中街 · 砌缝", "wtSash")
        slab(score, 0, 0, 7.981, .024, .128, .143)
        for j in range(-3, 4):
            slab(score, j*1.12, .41, .021, .822, .127, .144)
        score.instance([placement((0, -99.5+i*.826, 0)) for i in range(241)])
    # Break the long street at a small stone square. The longer stretches
    # turn slightly towards the lakeside, maintaining an open central walk.
    batches = [[] for _ in range(4)]
    for side, sequence in ((-1, (3, 0, 1, 2, 0, 3, 0, 1, 2, 3, 2, 1, 2, 1, 3)),
                           (1, (1, 2, 0, 3, 2, 0, 2, 1, 0, 0, 3, 1, 2, 3))):
        cursor = -85 if side < 0 else -83
        for i, style in enumerate(sequence):
            width = (9.245, 10.821, 9.12, 10.68)[style]
            gap = 6.52 if i in (4, 9) else .966
            cursor += gap + width/2
            offset = (.527, .172, .391, .965, .613)[i%5]
            x = side*(8.04+offset)
            batches[style].append(placement((x, cursor, .064), -side*pi/2))
            slab(foot, x, cursor, 9.444, width+.743, -.151, .105)
            cursor += width/2
    for style, places in enumerate(batches):
        copies(shop(style, web), places)
    market_gate(web)
    lanterns(web)
    for y in (-88., -49., 4., 54., 83.):
        for s in SIDES:
            x = s*3.873
            pole = lane.part("旗杆", "bronze")
            pole.cylinder(x, y, .095, 5.018, .072, 6 if web else 10)
            pole.beam((x, y, 4.754), (x+1.216*s, y, 4.754), .083)
    banner = Assembly("市招")
    tablet(banner, web, "今楚日月城", (0, 0, 3.076), .831, 3.089,
           face="jhTrim", trim="qcRed", letters="qcScreen", vertical=True)
    copies(banner, [placement((4.487*s, y, 0)) for y in (-88., -49., 4., 54., 83.) for s in SIDES])
    return lane.finish()
