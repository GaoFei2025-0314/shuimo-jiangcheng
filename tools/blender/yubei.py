"""禹碑亭 · 双面石碑、四柱石座和灰筒瓦攒尖顶。

The 3.6 m post spacing and sixteen bracket sets fix the scale. The two
views of the benches resolve the buried floor and the missing return on
the Tripo mesh. The roof outline follows the four corners in both photos.
"""

from math import cos, pi, sin

from courtyard import foundation, repeat
from gardens import Assembly, elevation_prism, flight, slab
from mesh import Part, placement
from roofwork import dougong, swept, tablet


REFERENCE = (6.427, -90, (-0.012, 0.074, 0.454))
DIRECTION = (-0.428, -1, 0.116)
BACKDROP = (0.704, 0.681, 0.612, 1)
SUN = (0.582, 0.894, -1)
EXPOSURE = -0.178
DETAILS = (
    ("stone", "双面禹碑 · 东面题刻", (0, 0, 2.343), (0.037, -1, 0.015), 6.623),
    ("eaves", "亭檐 · 金线彩画", (0, 0, 4.526), (0.943, -1, 0.005), 9.623),
)
POST = 1.8
DECK = 0.538
EAVE = 4.425
SIGNS = (-1, 1)


# Short stroke paths measured from the two-dimensional layout of the 77 historical seal marks.
# Reference: https://wapbaike.baidu.com/tashuo/browse/content?id=d49633ff308cae96d1354ec0
# Each pair of hex digits locates one (x, y) in a 16-by-16 cell, y downwards.
# A dot lifts the stylus. These reduced outlines are not a reading of the inscription.
MARKS = (
    (
        "21325181c3b4.6187777a5a.32362a5d.e5e7.b7c99d",
        "c0e0.134341303141.4191928281.8293b3.648477a9ac8d.5585.96b6c7.1736493b4d.dcdeee",
        "a1413252.e1e6.0207.42563634.b3b79694a4.a7a9.383d.7989.aaad",
        "3239.b3a1818474.824244.b5a5b7bc8b87765658797857.797c.7a8a",
        "5333319184.92d2e4.b2b4.33131433.2456.352d.7585.9689ad",
        "0002.e0e3.a192a38498.3133.7454.14352738.96b7.e7ea.193b.a9ad.cbed",
        "313414.8193a3.6264.262747.9688ad.7688.3839494c.887d.391b1e.ecddee",
    ),
    (
        "12a1c5.524332.34365654.747c9cab.a496.e6e8.c6b8.3b4c7c.0b0e.ebee",
        "e0e8.a282.828170233554.a384.949686.45385a.38283c.ebee.7cacc9a7878898.0d0e2e",
        "b2a1515425.71738381.8386.795867474c2c.8aa9a7b7cb9d.cbec",
        "e0e2.0104.4267473e.8687b7b47472a29182.6787.777b9b.b7d7.b7c9.e8e9.7999.bacd",
        "a081a39475777a9badcd.5174.8162.3263.0407.464d.a7a878.473739",
        "918353615152.445626.5787b8bb8d.c8c9b9.383c5d.190c",
        "82525373.727191a3.e3e6.0406.8b7b89797b.7a4948a8adce.6a5e.64a5866664",
        "51543432.9195.b2a4.e2e6.3446.c7a9ad.373958.493d.e9ed",
        "e0e2.e4ed.7657.a79c5c5d3d27.5878.7a5b.52a2a574343352",
        "c4835377a7c9d9.5416.77575cabde.581b",
        "a1abbd.c3c68684.2c385755151231516355.576d",
        "5272.733332819193.1736a6b7.86887866.363767.2e59abae",
        "e1e2.9190708274a7ad.122414.83c4.233331505232.e4e7.56272d.8b4b4958786968.696b",
        "3191a44441.6383.4446.7476a6b8.181b.a9ae.7a8a8c7c.3c3e",
    ),
    (
        "4052.8072.a0a38483.e0e4.0103.0408.5696.7686.98b8abbe.090e.5958385b4d.ecee",
        "403111.7181.716266768e5e.e2e6.140d1d.c4a5.e7ee.383a5b.9bcb",
        "0004.e0e2.8384a4a2815264.52333c.a2d3c9ed.76585d.a7a868.8889.9b9d",
        "3263b3.8378a8b9cd.c4a4b7.345457.78593d.888c",
        "a3b3b1a15134a3.8488.0537385856.a6abbd.161727.d6c8a8.48594d",
        "8182c2.5243.827cae.1406.846417.85a4d6.8677.585d.abcc.0d0e",
        "0106.c1a2c4c7d7c6.426263455e.c7c9e9.a9c9.c9ce.0a0e.8a8cac",
        "81a1946351.35c5.a757.777d.a8b8bd.4d39594b",
        "4382e5.8284a6bb.8687a7.87784846262737.787a.8c5e",
        "425484927274.b636.565778.979959.9b8b7d4d.6b8b.ac8d",
        "3280c1c3.0309.e3e6.a4a7.765667.4b49b9cd.4c3e",
        "c1e2.c25244a4a2.7284.7374.b6ce.5a5c.8c865657787e.56383e",
        "515837676c.91a193.7253.a2c5.84a4.a6a8b8.372d.88a8.a8ac",
        "313d.8193c3c69693.837477a8bd.a3a6.2747.070b",
    ),
    (
        "1112.819183.526437.92b2b3.a3a4c5.86a8.070d.97785b5d6d.788d.89a9.5b3b5c.abbe",
        "100e.c28134.8487.665658.c8ccad.4a5d",
        "1218.b8b9e9e8.686b89.c9cd6e6b.53c3c5554453",
        "5354765e.73e3.8382a3.77c7c59587.9798c8c7.cacd.8e99898b",
        "71c2c3936478.a1a3.76c5d8c98976.5759.c787.898bcbdd.795d",
        "2040.80a2a4.4453735c.e8c9.59797b.999d.190c.ebd9e6c6d7",
        "5070.8162.63e3e4.041b2a19.7484.a4c4.e78658.898b6c.c9bcdc",
        "0021.3051.131434.2416.65b5b28285.b4e5.685b7d9e.b9b7e8ddbe",
        "a2d2c3a4a9.93855553.757b.78888b.78585c.c8ec.abad",
        "8191a4977879c9c8b7.c3c6e6.637546.0809.797b5c.c9cc",
        "a3a1c1b5d5e3c3.a2628393.8375.84b5.d5c8e8ed.66677778696d.272e",
        "828474.c2b3d3.3418.e6b6ee.5687797e.292e",
        "2032.c1b29280515272545c.361719.8a99a4d4daec.a48496.1c3c",
        "b19399.5264576c5d.d2c6e6e8c9cced",
    ),
    (
        "e0e6.a1937371.4143.7375d6.0406.7577878676.5616.77687877.87a8abce.68393d.0c0e",
        "31525444.b18184.a3b696baad.332426463d.d9eb.8c8e.ecee",
        "e3e4.e8ea.3e4d4988a9be.8887b7b4363787.518183534351",
        "e0e2.728386b6b3.130304.3436573d.868899ad",
        "a2a48454434262.5456a7888badccca.766b.88483d1e.7a8a",
        "1018.6155465c.a1a5c6bc.3233.537477.8487.9496.1b1e",
        "a1a4c4c3.a4869b8d.97b7cc.7952424353.66473c.6a6d",
        "65484e.563452b2ce.86b6.78888b7c78.7989",
        "e7a5a29293a3.93535537.cbab99795e.6b2c.abae.6cac",
        "1113.a481515393.a7c9ae.68373c6d.9aba",
        "32c2.c9abbc.3aab.7b6d5d.54a4a899584654",
        "a2c2c6a8c9ce.8b8a5977734233345456383d",
        "7090928363.5171.34565d.c4888babc9.2859",
        "a2c2.a4c5.373bacaa.b7a788.3373744533",
    ),
    (
        "013133.a1a495b6ad.110e.6173.5637584c.677779",
        "0106.7181.b1b283a4.32757c.e3e6.c63617.58383e.a8b9adce",
        "155282c6c8ab3d.a799.7838.1d1e2e",
        "5192a3c2.72743637.b3e5.7494c9.64767bac.1c1e",
        "8293.c2c9bc9d.c59699.78484e.5853737636343353.7a7d.ebed",
        "718283.a1a3.c1c3.34423233.42776c8c.27484b.3839191b.3819.8887a5e6dbad.7c7e",
        "717253.727454.92e2d4a4.6478585d.a6d6.8788e9cbec.c7a7.8babac.abcb",
        "6254c8de.556e.e6b4c2a2a4b4.574749.a7a9898baba9",
        "d2b4c6bbdd.535d.8d827283",
        "7182b1b2a1.727b5d.535a.8389.d6dd.1b1e.ada4c4c3a3a4.a8999aaa",
        "c2c3d4d6b6b5.539297.757757.e949.796e.b9bdce",
        "d5c4c3a3a4c4.374763737464.5e597886a6ab7b78.77a7.a8c8d9ee.79a9",
        "71c1c3a4.82a2.83637657.c5d7.a697c8dbbe8e.97584c.798aa9ab8a.797a8a",
        "42c2.544b.b7c6c37478.695e.8a98d9dc9d",
    ),
)


def inscriptions(web):
    marks = Part("双碑 / 双碑 · 蝌蚪文刻痕", "paleGranite")
    for col, symbols in enumerate(MARKS):
        for row, symbol in enumerate(symbols):
            for path in symbol.split("."):
                pts = [(-0.361 + col * 0.123 + int(u, 16) * 0.0057, 2.636 - row * 0.13 - int(v, 16) * 0.007)
                       for u, v in zip(path[::2], path[1::2])]
                for (ax, az), (bx, bz) in zip(pts, pts[1:]):
                    if web:
                        scale = 0.0047 / ((bx - ax)**2 + (bz - az)**2)**0.5
                        u, v = (az - bz) * scale, (bx - ax) * scale
                        marks.solid([(ax - u, -0.277, az - v), (bx - u, -0.277, bz - v),
                                     (bx + u, -0.277, bz + v), (ax + u, -0.277, az + v)], [(0, 1, 2, 3)])
                    else:
                        marks.beam((ax, -0.271, az), (bx, -0.271, bz), 0.0078)
    marks.instance([placement((0, 0, 0), a) for a in (0, pi)])


def stone(site, web):
    foundation("禹碑亭", 5.15, 6.259, stone="paleGranite")
    base = site.part("石台 · 台基", "granite")
    floor = site.part("石台 · 望板", "paleGranite")
    slab(base, 0, 0, 4.63, 4.457, 0.018, 0.442)
    slab(floor, 0, 0, 4.754, 4.576, 0.441, DECK)
    stair = Part("石台 / 东西踏步", "granite")
    flight(stair, 0, -3.081, 1.652, 0.802, 0.021, DECK, 3)
    stair.instance([placement((0, 0, 0), i * pi) for i in (0, 1)])
    leg = Part("围凳 / 石墩", "granite")
    for z0, z1, w in ((0, 0.076, 0.24), (0.07, 0.314, 0.156), (0.311, 0.4, 0.231)):
        slab(leg, 0, 0, w, 0.266, z0, z1)
    feet = []
    for s in SIGNS:
        slab(floor, s * 2.087, 0, 0.429, 4.427, 0.935, 1.071)
        feet.extend(placement((s * 2.087, i * 0.936, DECK), pi / 2) for i in range(-2, 3))
        for t in SIGNS:
            slab(floor, s * 1.389, t * 2.001, 0.989, 0.422, 0.935, 1.071)
            feet.append(placement((s * 1.07, t * 2.001, DECK)))
    leg.instance(feet)
    frame = site.part("双碑 · 石框", "wtStone")
    face = site.part("双碑 · 碑身", "deepGlass")
    slab(base, 0, 0, 1.823, 0.807, DECK, 0.698)
    slab(frame, 0, 0, 1.391, 0.468, 0.677, 3.597)
    for s in SIGNS:
        slab(base, 0.604 * s, 0, 0.219, 0.524, 0.686, 3.548)
        slab(face, 0, 0.237 * s, 0.998, 0.061, 0.704, 2.724)
        slab(floor, 0, 0.244 * s, 0.982, 0.078, 2.734, 2.826)
    slab(frame, 0, 0, 1.158, 0.568, 3.513, 3.826)
    inscriptions(web)
    if not web:
        joints = site.part("双碑 · 石缝", "qcSlate")
        for z in (1.714, 2.753):
            for s in SIGNS:
                slab(joints, 0.604 * s, 0, 0.222, 0.53, z, z + 0.013)
        for x in (-1.521, -0.785, 0.785, 1.521):
            slab(base, x, 0, 0.011, 3.806, 0.534, 0.542)


def posts(site, web):
    column = Assembly("禹碑亭")
    stonework = column.part("石柱 · 光柱", "paleGranite")
    sides = 12 if web else 28
    stonework.lathe([(0.191, DECK), (0.189, 0.697), (0.162, 0.747),
                     (0.161, 0.787), (0.137, 3.389)], sides=sides)
    red = column.part("石柱 · 柱头朱漆", "chuLacquer")
    red.cylinder(0, 0, 3.293, 3.792, 0.153, sides)
    collar = column.part("石柱 · 箍头", "bronze")
    for z in (3.301, 3.416, 3.721):
        collar.cylinder(0, 0, z, z + 0.024, 0.159, sides)
    column.part("石柱 · 靛青", "cobalt").cylinder(0, 0, 3.33, 3.405, 0.158, sides)
    repeat(column, [placement((x * POST, y * POST, 0)) for x in SIGNS for y in SIGNS])
    for s, title in ((1, "龍畫旁分結構古"), (-1, "螺書匾刻戈鋒銛")):
        tablet(site, web, title, (POST * s, -1.978, 2.153), 0.267, 2.161,
               vertical=True, trim="plaqueInk")
    tablet(site, web, "禹碑亭", (0, -2.153, 3.701), 1.934, 0.698, trim="plaqueInk")


def painted_frame(web):
    frame = Assembly("禹碑亭")
    red = frame.part("彩画 · 额枋", "chuLacquer")
    gold = frame.part("彩画 · 贴金", "plaqueGold")
    dark = frame.part("彩画 · 斗栱", "qcScreen")
    blue = frame.part("彩画 · 方心", "cobalt")
    green = frame.part("彩画 · 青绿", "qcPaint")
    slab(red, 0, -POST, 3.596, 0.24, 3.301, 3.677)
    for z in (3.277, 3.681, 3.963):
        slab(dark, 0, -POST, 3.973, 0.35, z, z + 0.062)
        if not web:
            slab(gold, 0, -1.979, 3.961, 0.019, z + 0.031, z + 0.047)
    slab(red, 0, -POST, 3.939, 0.33, 3.884, 4.179)
    for s in SIGNS:
        x = 1.287 * s
        slab(blue, x, -1.947, 0.357, 0.057, 3.344, 3.668)
        slab(green, x, -1.982, 0.229, 0.018, 3.344, 3.668)
        for dx in SIGNS:
            slab(gold, x + dx * 0.143, -1.99, 0.023, 0.03, 3.352, 3.669)
            gold.beam((x + dx * 0.084, -2, 3.368), (x - dx * 0.084, -2, 3.659), 0.027, 0.021)
        outline = [(1.743 * s, 3.073), (1.748 * s, 3.298), (1.131 * s, 3.298), (1.529 * s, 3.198)]
        elevation_prism(red, outline if s > 0 else outline[::-1], -1.896, -1.724)
        gold.beam((1.716 * s, -1.897, 3.117), (1.354 * s, -1.897, 3.274), 0.024)
        if not web:
            # The 22 mm return is one continuous gilt fret on the red beam.
            key = [(0.381, 3.377), (1.052, 3.377), (1.052, 3.641), (0.835, 3.641),
                   (0.835, 3.459), (0.972, 3.459), (0.972, 3.526), (0.950, 3.526),
                   (0.950, 3.481), (0.857, 3.481), (0.857, 3.619), (1.03, 3.619),
                   (1.03, 3.399), (0.381, 3.399)]
            elevation_prism(gold, [(u * s, z) for u, z in key[::s]], -1.944, -1.916)
    repeat(frame, [placement((0, 0, 0), i * pi / 2) for i in range(4)])
    bracket = Assembly("禹碑亭")
    dougong(bracket.part("十六攒 · 拱身", "qcWood"), 0, 0, 0, 0.539, web)
    bracket.part("十六攒 · 平板枋", "qcPaint").box((0, 0, 0.539), (0.542, 1.026, 0.095))
    if not web:
        edge = bracket.part("十六攒 · 金线", "bronze")
        for z, depth, width in ((0.201, 0.103, 0.404), (0.436, 0.104, 0.571), (0.544, 0.522, 0.492)):
            edge.box((0, -depth, z), (width, 0.042, 0.027))
    poses = []
    for i in range(4):
        a = i * pi / 2
        for dx in (-0.9, 0, 0.9, 1.8):
            x, y = dx * cos(a) + POST * sin(a), dx * sin(a) - POST * cos(a)
            poses.append(placement((x, y, 3.693), a + (pi / 4 if dx == POST else 0)))
    repeat(bracket, poses)


def tile_rows():
    """Small ridges climb the four slopes and terminate against the diagonal hips."""
    ridges = Part("亭顶 / 板瓦 · 瓦垄", "qcSlate")
    for i in range(-12, 13):
        x = 0.224 * i
        line = []
        for t in (0, 0.37, 0.70, 1):
            span = 3.1095 - (3.1095 - 0.068) * t
            reach = 3.1495 - (3.1495 - 0.181) * t
            if abs(x) > span:
                t = (3.1095 - abs(x)) / (3.1095 - 0.068)
                span, reach = abs(x), 3.1495 - (3.1495 - 0.181) * t
            u = abs(x) / span
            z = EAVE + 1.854 * (0.34 * t + 0.66 * t**2) + 0.95 * u**4 * (1 - t)**3
            line.append((x, -reach, z))
            if abs(x) == span:
                break
        for a, b in zip(line, line[1:]):
            ridges.beam(a, b, 0.086)
    ridges.instance([placement((0, 0, 0), i * pi / 2) for i in range(4)])


def roof(site, web):
    curb = site.part("亭檐 · 平棋", "qcScreen")
    slab(curb, 0, 0, 3.906, 3.906, 4.051, 4.179)
    swept(site, "亭檐", web, 0, 0, EAVE, (6.219, 6.299), (0.136, 0.362),
          1.854, 0.95, tile="qcSlate", ridge="ink", fascia="qcScreen", soffit="qcWood",
          thickness=0.143, pitch=0.169, wall_plate=(curb, 0.411, 4.09))
    if web:
        tile_rows()
    cap = site.part("亭檐 · 方顶", "qcSlate")
    core = site.part("亭檐 · 宝座", "granite")
    for i, (z, width, h) in enumerate(((6.147, 0.467, 0.157), (6.291, 0.319, 0.151),
                                      (6.428, 0.392, 0.056), (6.479, 0.314, 0.286),
                                      (6.759, 0.323, 0.049))):
        slab(cap if i != 3 else core, 0, 0, width, width, z, z + h)
    if not web:
        for s in SIGNS:
            for z in (6.51, 6.71):
                cap.box((0, 0.156 * s, z), (0.227, 0.026, 0.023))
                cap.box((0.156 * s, 0, z), (0.026, 0.227, 0.023))
            for t in SIGNS:
                cap.box((0.109 * s, 0.156 * t, 6.611), (0.023, 0.026, 0.197))
                cap.box((0.156 * t, 0.109 * s, 6.611), (0.026, 0.023, 0.197))
    corner = Assembly("禹碑亭")
    green = corner.part("翼角 · 角梁", "qcPaint")
    ink = corner.part("翼角 · 戗脊", "ink")
    gold = corner.part("翼角 · 勾边", "bronze")
    green.beam((2.238, 0, 4.026), (3.496, 0, 4.148), 0.207, 0.253)
    green.beam((3.479, 0, 4.145), (4.371, 0, 5.162), 0.186, 0.221)
    green.beam((3.265, 0, 4.182), (3.949, 0, 4.157), 0.231, 0.212)
    fin = [(4.008, 5.151), (4.318, 5.341), (4.408, 5.441), (4.47, 5.579),
           (4.486, 5.713), (4.472, 5.852), (4.511, 6.068), (4.419, 5.951),
           (4.365, 5.797), (4.368, 5.66), (4.316, 5.549), (4.199, 5.521),
           (4.149, 5.576), (4.182, 5.638), (4.249, 5.592), (4.255, 5.706),
           (4.197, 5.767), (4.08, 5.711), (4.033, 5.611), (4.053, 5.493),
           (3.916, 5.553), (4.023, 5.37), (3.813, 5.417)]
    elevation_prism(ink, fin, -0.061, 0.061)
    if not web:
        for s in SIGNS:
            gold.beam((2.409, s * 0.11, 3.991), (3.45, s * 0.11, 4.073), 0.026)
            gold.beam((3.45, s * 0.11, 4.073), (4.34, s * 0.096, 5.103), 0.027)
            ink.lathe([(0.092, 0), (0.118, 0.158), (0.082, 0.241), (0.039, 0.311)],
                      (3.64, s * 0.034, 5.051), sides=7)
    repeat(corner, [placement((0, 0, 0), i * pi / 2 + pi / 4) for i in range(4)])


def build(web=False):
    site = Assembly("禹碑亭")
    stone(site, web)
    posts(site, web)
    painted_frame(web)
    roof(site, web)
    return site.finish()
