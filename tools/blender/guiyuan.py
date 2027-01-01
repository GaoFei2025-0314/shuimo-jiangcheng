"""归元禅寺老区 · 三院、两池与藏经阁。

The model faces -Y. Looking west into the gate, north is on the right.
Treat the documented scale of the older sutra pavilion as an estimate for
today's reconstruction. Rooms behind the street walls are compressed.
"""

from math import cos, sin, pi

from civic import _stairs
from gardens import (
    Assembly,
    arcade_body,
    elevation_prism,
    arhat_court,
    arhat_roof,
    arhat_walls,
    perimeter,
    slab,
    voussoirs,
)
from mesh import placement
from roofwork import dougong, gable_roof, swept, tablet, xieshan

# Register the extant vertical board and the sill. The left half of the Tripo
# front and the return on the right are incomplete, not a reliable footprint.
REFERENCE = (29.42, -90, (35.46, 13.92, 0.07))
DIRECTION = (0.46, -1, 0.89)
DETAILS = (
    ("library", "北院 · 藏经阁与翠微古池", (32.5, 7.43, 9.065), (0.229, -1, 0.199), 39.386),
    ("court", "中院 · 放生池与韦驮殿", (0, -19.82, 4.83), (0.073, -1, 0.246), 45.84),
    ("gate", "三券山门 · 石门圈与歸元禪寺竖匾", (0, -57.41, 5.56), (0.239, -1, 0.103), 25.37),
)
DETAIL_GROUPS = {
    "library": ("藏经阁", "藏經閣", "翠微古池"),
    "court": ("放生池", "韦驮殿", "歸元古剎", "钟鼓楼", "钟楼", "鼓楼", "白墙厢房"),
    "gate": ("山门", "歸元禪寺", "應如是觀", "界墙 · 入口"),
}
BACKDROP = (0.798, 0.726, 0.609, 1)
SUN = (0.764, 0.721, -1)
EXPOSURE = -0.208


def place(site, web, *locations, scale=1):
    """Shared joinery and courtyard parts remain linked in Blender."""
    atlas = 0.5 if web else 1
    transforms = [
        placement((x * atlas, y * atlas, z * atlas), scale=(scale * atlas,) * 3) for x, y, z in locations
    ]
    for part in site.parts.values():
        part.instance(transforms)


def lattice(site, label, x, y, bottom, top, width, web, *, tiles=4, border="timber", pane="plaqueInk"):
    frame = site.part(label + " · 隔扇", border)
    shade = site.part(label + " · 窗心", pane)
    slab(shade, x, y, width, 0.164, bottom, top)
    slab(frame, x, y - 0.107, width + 0.058, 0.093, top - 0.113, top + 0.05)
    slab(frame, x, y - 0.105, width + 0.054, 0.092, bottom - 0.052, bottom + 0.058)
    if web:
        return
    for k in range(tiles + 1):
        slab(frame, x + width * (k / tiles - 0.5), y - 0.131, 0.089, 0.117, bottom, top)
    for j in range(1, tiles * 4):
        slab(frame, x + width * (j / (tiles * 4) - 0.5), y - 0.094, 0.036, 0.048, bottom, top)
    rows = round((top - bottom) * 4)
    for k in range(1, rows):
        z = bottom + k * (top - bottom) / rows
        frame.box((x, y - 0.112, z), (width, 0.041, 0.038))


def eave(site, label, web, x, y, width, height, depth, base, count):
    # The bearing beam ties all the brackets back to the wall.
    beam = site.part(label + " · 额枋", "vermilion")
    slab(beam, x, y + depth * 0.39, width, depth, base, base + 0.232)
    slab(
        site.part(label + " · 彩枋", "cobalt"),
        x,
        y + depth * 0.366,
        width,
        depth * 1.083,
        base + 0.208,
        base + 0.407,
    )
    bearing = site.part(label + " · 斗栱", "patina")
    if web:
        slab(bearing, x, y, width + 0.16, depth + 0.591, base + 0.392, base + height)
        return
    dark = site.part(label + " · 昂头", "cobalt")
    k = height - 0.38
    for j in range(count):
        u = x + width * ((j + 0.5) / count - 0.5)
        dougong(bearing, u, y, base + 0.384, k, False)
        for s in (-1, 1):
            dark.beam(
                (u, y - 0.05, base + 0.72 * k), (u + s * 0.33 * k, y - 0.733 * k, base + 1.284 * k), 0.122
            )
    slab(beam, x, y + 0.052, width + 0.342, depth + 0.83, base + height - 0.235, base + height - 0.163)


def column(site, web, label, x, y, base, height, radius):
    """Circular timber post seated on a pale carved plinth."""
    pier = site.part(label + " · 柱础", "paleGranite")
    post = site.part(label + " · 丹柱", "vermilion")
    if web:
        slab(pier, x, y, radius * 2.68, radius * 2.68, base, base + 0.391)
    else:
        pier.lathe(
            [
                (1.57 * radius, base),
                (1.57 * radius, base + 0.184),
                (1.27 * radius, base + 0.22),
                (1.32 * radius, base + 0.328),
                (1.11 * radius, base + 0.469),
            ],
            (x, y, 0),
            16,
        )
        post.cylinder(x, y, base + 0.399, base + 0.549, radius * 1.08, 16)
    post.cylinder(x, y, base + 0.339, base + height, radius, 8 if web else 18)


def north(site, web):
    label = "藏经阁"
    base = site.part(label + " · 月台", "granite")
    slab(base, 0, 0, 29.461, 15.542, 0.063, 1.054)
    _stairs(base, 0, -7.765, 11.67, 1.005, 2.5, 6, 0.061)
    body = site.part(label + " · 赭红山墙", "oldOchre")
    wood = site.part(label + " · 柱间", "vermilion")
    ceiling = site.part(label + " · 檐下", "shadow")
    gold = site.part(label + " · 鎏金", "bronze")
    slab(body, 0, 1.48, 28.76, 11.97, 1.044, 9.836)
    slab(ceiling, 0, -4.551, 21.284, 0.304, 1.053, 6.76)
    # Five bays. The tall central plaque stands proud of the window transoms.
    for i in range(-2, 3):
        x = 4.06 * i
        if i:
            lattice(site, label, x, -4.798, 1.085, 6.341, 3.861, web, tiles=6)
        lattice(site, label, x, -6.363, 7.624, 9.855, 3.903, web, tiles=5)
        if not web and i:
            slab(wood, x, -4.967, 3.833, 0.176, 1.096, 2.24)
            # A lock rail carries all six gilt fittings across the openwork.
            slab(wood, x, -4.955, 3.824, 0.184, 2.408, 2.603)
            for j in range(6):
                slab(ceiling, x + (j - 2.5) * 0.628, -5.084, 0.459, 0.132, 1.219, 2.086)
                slab(gold, x + (j - 2.5) * 0.628, -5.078, 0.089, 0.112, 2.44, 2.58)
    slab(body, 0, 0.356, 20.76, 13.234, 6.397, 10.231)
    for i in range(6):
        x = (i - 2.5) * 4.06
        column(site, web, label, x, -6.563, 1.054, 6.791, 0.224)
        slab(wood, x, -6.55, 0.32, 0.441, 7.46, 9.915)
    for s in (-1, 1):
        # The brick end bays carry two small windows under much shorter hoods.
        x = s * 12.47
        slab(body, x, -5.424, 3.861, 2.287, 1.048, 10.131)
        for z in (2.718, 7.167):
            lattice(site, label, x, -6.589, z, z + 2.117, 1.49, web, tiles=3, border="bronze")
            slab(wood, x, -6.791, 2.249, 0.72, z + 2.178, z + 2.343)
            slab(gold, x, -6.871, 2.396, 0.94, z + 2.331, z + 2.493)
        if not web:
            for j in range(3):
                for z in (2.815, 7.276):
                    slab(ceiling, 14.397 * s, -2.991 + j * 3.894, 0.154, 1.827, z, z + 1.891)
                    slab(gold, 14.43 * s, -2.991 + j * 3.894, 0.362, 2.187, z + 1.843, z + 1.994)
        for x in (s * 6.247, s * 10.34):
            slab(wood, x, -5.692, 0.374, 0.511, 9.673, 12.379)

    eave(site, label, web, 0, -6.679, 20.42, 1.214, 1.507, 5.961, 23)
    # A shallow pent canopy across the entrance, below the first lattice band.
    swept(
        site,
        label + " · 披檐",
        web,
        0,
        -6.545,
        7.239,
        (22.462, 3.652),
        (19.137, 0.472),
        0.936,
        1.144,
        tile="roofGold",
        ridge="bronze",
        fascia="vermilion",
        soffit="timber",
        compact=True,
        pitch=0.218,
        thickness=0.159,
    )
    # Three widths step in towards the peak. Behind the facade the ridge runs
    # across the pavilion, as seen through gaps between the eaves in the side view.
    for level, (width, depth, wall, front, h, up, kick) in enumerate(
        (
            (30.345, 14.524, 28.775, -5.129, 10.315, 2.587, 1.848),
            (22.723, 13.343, 18.959, -5.082, 13.278, 2.446, 1.71),
            (10.351, 10.711, 5.361, -6.82, 17.115, 2.462, 2.316),
        )
    ):
        center = front + 0.5 * depth - 1.532
        top = site.part(label + " · 叠檐墙身", "oldOchre")
        slab(top, 0, center, wall, depth - 3.115, 9.778 if level < 2 else 9.83, h + 0.169)
        slab(ceiling, 0, center, wall + 0.083, depth - 3.088, h - 0.147, h + 0.181)
        if level == 2:
            # Upright shafts and panel stand clear of both outer eaves.
            slab(body, 0, -6.716, 4.531, 0.67, 9.663, 15.772)
            for s in (-1, 1):
                wood.cylinder(2.377 * s, -6.995, 9.74, 15.967, 0.228, 8 if web else 16)
            tablet(site, web, "藏經閣", (0, -7.189, 12.748), 1.947, 4.41, vertical=True, face="cobalt")
            if not web:
                for s in (-1, 1):
                    for i in range(10):
                        z = 10.865 + i * 0.427
                        gold.beam((s * 0.918, -7.238, z - 0.168), (s * 1.173, -7.257, z), 0.084)
                        gold.beam((s * 0.918, -7.238, z + 0.168), (s * 1.173, -7.257, z), 0.087)
        eave(site, label, web, 0, front - 0.229, wall + 0.19, 1.417, 1.22, h - 1.446, round(wall / 0.83))
        xieshan(
            site,
            label + " · 琉璃" + str(level + 1),
            web,
            0,
            center,
            h,
            (width, depth),
            (width - 4.761, depth * 0.426),
            up,
            kick,
            tile="roofGold",
            ridge="bronze",
            fascia="vermilion",
            soffit="timber",
            compact=True,
            thickness=0.221,
            pitch=0.231,
        )
    for s in (-1, 1):
        x = 10.01 * s
        slab(base, x, -7.469, 7.243, 0.412, 0.992, 1.674)
        slab(site.part(label + " · 石栏", "paleGranite"), x, -7.469, 7.341, 0.483, 1.777, 1.956)
        for i in range(5):
            slab(base, x + (i - 2) * 1.745, -7.469, 0.323, 0.519, 1.052, 2.183)


def entrance(site, web):
    gate = site.part("山门 · 黄墙", "ochre")
    inside = site.part("山门 · 院内粉壁", "enamelWhite")
    stone = site.part("山门 · 门圈", "paleGranite")
    plinth = site.part("山门 · 石基", "granite")
    wood = site.part("山门 · 朱漆门扇", "vermilion")
    # From the forecourt the doors are open, revealing the white reverse face.
    for x in (-6.56, 0, 6.56):
        side = bool(x)
        width, opening, spring, top = (4.804, 2.619, 2.059, 4.488) if side else (8.32, 3.657, 2.953, 6.964)
        face, back = (-58.774, -55.913) if side else (-59.496, -55.212)
        mid = (face + back) * 0.5
        arcade_body(gate, x, width, face, back - 0.372, 0.295, spring, opening, top)
        arcade_body(inside, x, width, back - 0.383, back, 0.295, spring, opening, top)
        slab(plinth, x, mid - 0.28, width + 0.055, back - face + 0.856, 0.045, 0.341)
        for s in (-1, 1):
            u = x + s * (opening + width) / 4
            slab(plinth, u, mid, (width - opening) * 0.5 + 0.063, back - face + 0.063, 0.29, 1.323)
            for f in (face - 0.046, back + 0.051):
                slab(stone, x + s * (opening * 0.5 + 0.146), f, 0.352, 0.196, 0.317, spring + 0.003)
            slab(wood, x + s * (opening * 0.5 - 0.098), mid, 0.125, 1.672, 0.362, spring + 0.295)
            if not web:
                for j in range(4):
                    slab(
                        stone,
                        x + s * (opening * 0.5 + 0.146),
                        face - 0.132,
                        0.359,
                        0.053,
                        0.352 + j * (spring - 0.37) / 4,
                        0.35 + (j + 0.94) * (spring - 0.37) / 4,
                    )
        voussoirs(stone, x, face + 0.036, spring, opening * 0.5 - 0.027, 0.162, 0.358)
        if not web:
            voussoirs(stone, x, back + 0.147, spring, opening * 0.5 - 0.027, 0.168, 0.358)
        if side:
            _stairs(stone, x, face - 0.352, 3.012, 0.283, 1.029, 3, 0.057)
            swept(
                site,
                "山门 · 次间",
                web,
                x,
                mid + 0.186,
                top + 1.079,
                (5.619, 4.459),
                (3.476, 0.474),
                1.497,
                1.428,
                wing=-1 if x < 0 else 1,
                tile="ink",
                ridge="cityRoof",
                fascia="shadow",
                soffit="timber",
                compact=True,
                thickness=0.156,
            )
            slab(inside, x, mid + 0.186, 3.589, 0.469, top + 1.286, top + 2.564)
        else:
            xieshan(
                site,
                "山门 · 明间",
                web,
                x,
                mid,
                top + 1.285,
                (11.87, 7.251),
                (6.385, 3.074),
                2.185,
                1.954,
                tile="ink",
                ridge="cityRoof",
                fascia="shadow",
                soffit="timber",
                compact=True,
                thickness=0.216,
            )
        for f in (face, back):
            eave(
                site,
                "山门",
                web,
                x,
                f,
                width,
                0.843 if side else 1.113,
                0.547,
                top - 0.086,
                6 if side else 12,
            )
        # The underside rises behind the drip edge. Seat the central hip
        # on the front and rear edges of the wall plate.
        slab(
            site.part("山门 · 梁枋", "shadow"),
            x,
            mid,
            width - 0.047,
            back - face - 0.035,
            top - 0.159,
            top + (1.248 if side else 1.689),
        )
    tablet(site, web, "歸元禪寺", (0, -60.299, 6.409), 1.234, 2.639, vertical=True)
    slab(wood, 0, -59.833, 0.826, 0.712, 6.418, 7.28)
    if not web:
        tablet(site, web, "應如是觀", (0, 55.066, 5.886), 3.317, 1.106, side=2)
    for s in (-1, 1):
        x = 3.721 * s
        y = -60.363
        slab(plinth, x, y, 1.222, 1.273, 0.041, 0.461)
        slab(stone, x, y, 1.291, 1.338, 0.437, 0.63)
        stone.lathe(
            [(0.561, 0.614), (0.589, 0.848), (0.407, 1.245), (0.455, 1.605), (0.306, 1.968)], (x, y, 0), 9
        )
        stone.lathe([(0.273, 1.586), (0.51, 1.871), (0.404, 2.235), (0.207, 2.298)], (x, y - 0.303, 0), 10)
        if not web:
            stone.box((x, y - 0.701, 1.925), (0.484, 0.417, 0.258))
            for m in (-1, 1):
                stone.beam((x + m * 0.234, y - 0.317, 1.52), (x + m * 0.306, y - 0.441, 0.688), 0.236)
                slab(stone, x + m * 0.33, y - 0.482, 0.392, 0.437, 0.611, 0.823)
                stone.cylinder(x + m * 0.305, y - 0.248, 2.055, 2.352, 0.156, 9)
                plinth.cylinder(x + 0.201 * m, y - 0.696, 2.059, 2.118, 0.061, 8)
            for k in range(11):
                a = pi * k / 10
                stone.lathe(
                    [(0.081, 1.886), (0.125, 2.061), (0.097, 2.238)],
                    (x + 0.45 * cos(a), y - 0.239 + 0.413 * sin(a), 0),
                    8,
                )


def guardian(site, web):
    label = "韦驮殿"
    y = -14.12
    stone = site.part(label + " · 须弥座", "granite")
    wall = site.part(label + " · 粉墙", "enamelWhite")
    wood = site.part(label + " · 菱花门", "vermilion")
    window = site.part(label + " · 圆窗", "plaqueInk")
    slab(stone, 0, y, 22.63, 12.437, 0.064, 0.923)
    _stairs(stone, 0, y - 6.207, 12.388, 0.843, 1.732, 5, 0.08)
    rear_steps = site.part(label + " · 后阶", "granite")
    for j in range(4):
        slab(rear_steps, 0, y + 6.131 + j * 0.49, 8.68, 0.647, 0.062, 0.943 - j * 0.219)
    # Six exposed front posts; a circular moon window either side of the doors.
    for k in range(6):
        column(site, web, label, (k - 2.5) * 4.079, y - 4.337, 0.91, 6.927, 0.181)
    for x in (-4.079, 0, 4.079):
        lattice(
            site, label, x, y - 2.781, 0.912, 5.647, 3.94, web, tiles=5, border="shadow", pane="plaqueInk"
        )
        slab(wood, x, y - 2.933, 3.98, 0.191, 0.92, 1.959)
        slab(wood, x + 1.976, y - 2.844, 0.173, 0.399, 0.961, 6.341)
    slab(wall, 0, y + 1.029, 20.964, 7.38, 0.913, 7.92)
    for s in (-1, 1):
        x = s * 8.267
        slab(wall, x, y - 3.237, 4.119, 1.278, 0.918, 6.961)
        # A recessed circular grille, shaded by the porch.
        disk = [(x + 0.912 * cos(j * pi / 12), 3.361 + 0.912 * sin(j * pi / 12)) for j in range(24)]
        elevation_prism(window, disk, y - 4.013, y - 3.81)
        if not web:
            for j in range(-4, 5):
                m = 0.177 * j
                h = (0.91**2 - m * m) ** 0.5
                wood.box((x + m, y - 4.05, 3.361), (0.039, 0.091, 2 * h))
                wood.box((x, y - 4.07, 3.361 + m), (2 * h, 0.079, 0.043))
        slab(wall, s * 10.524, y, 0.572, 10.221, 0.914, 7.882)
    slab(wood, 0, y - 4.727, 20.736, 1.202, 5.209, 6.362)
    slab(site.part(label + " · 贴金", "bronze"), 0, y - 5.324, 20.242, 0.113, 5.461, 5.79)
    slab(wood, 0, y - 3.489, 20.861, 3.664, 6.051, 7.942)
    for s in (-1, 1):
        slab(wood, s * 1.493, y - 5.365, 0.231, 0.209, 5.772, 6.528)
    tablet(site, web, "歸元古剎", (0, y - 5.584, 6.189), 4.291, 1.257)
    xieshan(
        site,
        label,
        web,
        0,
        y,
        7.737,
        (23.54, 12.967),
        (17.44, 6.867),
        3.237,
        1.311,
        tile="ink",
        ridge="cityRoof",
        fascia="shadow",
        soffit="timber",
        compact=True,
        thickness=0.206,
    )


def main_hall(site, web):
    label = "大雄宝殿"
    y = 14.3
    podium = site.part(label + " · 月台", "granite")
    slab(podium, 0, y - 1.727, 28.71, 23.65, 0.057, 1.531)
    slab(site.part(label + " · 阶沿", "paleGranite"), 0, y - 1.732, 28.784, 23.898, 1.373, 1.661)
    _stairs(podium, 0, y - 13.67, 12.174, 1.572, 3.681, 8, 0.089)
    walls = site.part(label + " · 粉墙", "enamelWhite")
    red = site.part(label + " · 丹漆隔扇", "vermilion")
    slab(walls, 0, y + 0.588, 23.47, 15.74, 1.552, 11.917)
    slab(red, 0, y - 7.286, 22.976, 0.363, 1.628, 10.689)
    for k in range(6):
        x = 4.668 * (k - 2.5)
        column(site, web, label, x, y - 9.446, 1.601, 9.67, 0.321)
        if not web:
            column(site, web, label, x, y + 9.072, 1.617, 9.615, 0.308)
        if k == 5:
            continue
        cx = x + 2.334
        lattice(site, label, cx, y - 7.478, 1.643, 7.291, 4.293, web, tiles=6, border="vermilion")
        lattice(
            site, label, cx, y - 7.52, 7.443, 8.904, 4.308, web, tiles=8, border="vermilion", pane="oldOchre"
        )
        slab(red, cx, y - 7.631, 4.35, 0.128, 1.641, 3.479)
        if not web:
            for j in range(6):
                slab(
                    site.part(label + " · 门雕", "oldOchre"),
                    cx + (j - 2.5) * 0.71,
                    y - 7.694,
                    0.617,
                    0.165,
                    1.853,
                    3.361,
                )
    for s in (-1, 1):
        slab(red, s * 11.611, y, 0.463, 19.029, 9.128, 11.94)
        for i in range(-2, 3):
            slab(site.part(label + " · 侧窗", "ink"), s * 11.747, y + i * 3.156, 0.176, 2.518, 3.624, 7.491)
            if not web:
                for j in range(-5, 6):
                    slab(red, s * 11.86, y + i * 3.156 + j * 0.225, 0.089, 0.063, 3.619, 7.536)
        for j in range(6):
            slab(podium, s * (6.423 + 1.469 * j), y - 13.411, 0.368, 0.381, 1.578, 2.895)
        slab(podium, s * 10.036, y - 13.424, 7.758, 0.239, 1.648, 2.328)
        slab(podium, s * 10.037, y - 13.437, 7.753, 0.32, 2.555, 2.721)
        # The pair of ritual bronze vessels stands on the terrace outside the porch.
        censer = site.part(label + " · 铜香炉", "patina")
        px, py = 7.76 * s, y - 11.654
        slab(podium, px, py, 1.615, 1.427, 1.628, 1.948)
        censer.lathe(
            [(0.52, 1.923), (0.371, 2.251), (0.764, 2.538), (0.733, 2.917), (0.517, 3.12), (0.609, 3.224)],
            (px, py, 0),
            10,
        )
        for k in (-1, 1):
            censer.beam((px + k * 0.644, py, 2.713), (px + k * 0.926, py, 3.41), 0.143)
    eave(site, label, web, 0, y - 9.41, 23.859, 1.91, 1.76, 9.165, 19)
    slab(red, 0, y - 8, 23.864, 3.563, 8.992, 11.566)
    slab(site.part(label + " · 穿枋", "patina"), 0, y - 9.817, 24.053, 0.461, 8.963, 9.962)
    # Block out from the through beam; the plaque clears the bracket tips.
    for s in (-1, 1):
        slab(red, s * 1.982, y - 10.2, 0.296, 0.471, 8.848, 9.972)
    tablet(site, web, "大雄寶殿", (0, y - 10.541, 9.188), 6.242, 1.886)
    xieshan(
        site,
        label,
        web,
        0,
        y,
        11.198,
        (28.697, 22.576),
        (20.853, 10.65),
        7.565,
        2.107,
        tile="ink",
        ridge="cityRoof",
        fascia="roofGold",
        soffit="timber",
        compact=True,
        thickness=0.291,
        pitch=0.294,
    )


def basin(site, web, label, x, y, w, d):
    water = site.part(label + " · 池水", "glaze")
    slab(water, x, y, w, d, 0.061, 0.264)
    stone = site.part(label + " · 池沿", "granite")
    fence = site.part(label + " · 栏板", "paleGranite")
    for turn in range(2):
        span, depth = (w, d) if not turn else (d, w)

        def segment(part, a, b, length, width, bottom, top):
            if turn:
                slab(part, x + b, y + a, width, length, bottom, top)
            else:
                slab(part, x + a, y + b, length, width, bottom, top)

        for s in (-1, 1):
            b = s * depth / 2
            segment(stone, 0, b, span + 0.531, 0.542, 0.064, 0.59)
            segment(fence, 0, b, span, 0.191, 0.512, 1.022)
            segment(fence, 0, b, span, 0.233, 1.211, 1.387)
            count = round(span / (2.313 if web else 1.813))
            for i in range(count):
                a = span * (i / count - 0.5)
                if not turn or i:
                    segment(fence, a, b, 0.314, 0.338, 0.553, 1.523)
                    if not web:
                        segment(stone, a, b, 0.323, 0.37, 1.505, 1.572)
                        segment(fence, a, b, 0.232, 0.27, 1.547, 1.693)
                if not web:
                    for f in (0.31, 0.69):
                        segment(fence, a + span * f / count, b, 0.139, 0.164, 0.941, 1.29)
            if not turn:
                segment(fence, span * 0.5, b, 0.314, 0.338, 0.553, 1.523)
    if web:
        return
    # Lotus-shaped platforms on the release pool, below the level of the balusters.
    if label == "放生池":
        for dx in (-6.42, 6.42):
            stone.lathe([(1.17, 0.167), (1.344, 0.451), (1.107, 0.475), (0.971, 0.372)], (x + dx, y, 0), 22)
            for k in range(12):
                a = k * pi / 6
                stone.box(
                    (x + dx + 1.296 * cos(a), y + 1.296 * sin(a), 0.427), (0.616, 0.551, 0.097), a + pi / 4
                )
            slab(site.part(label + " · 瓦钵", "oldOchre"), x + dx, y, 0.756, 0.754, 0.352, 0.732)
            shrub = site.part(label + " · 绿植", "pineNeedles")
            shrub.lathe([(0.208, 0.69), (0.676, 1.15), (0.317, 1.654)], (x + dx, y, 0), 8)


def arhat(web):
    # Keep all four real light wells. Work in the half-size module of the original roof grid.
    site = Assembly("归元禅寺")
    foundation = site.part("罗汉堂 · 台基", "granite")
    slab(foundation, 0, 0, 17.653, 17.653, 0.028, 0.46)
    arhat_walls(site, 0, 0, 0.459)
    columns = Assembly("归元禅寺")
    arhat_court(columns, 0, 0, 0.459)
    openings = [(-32.52 + dx, 12.4 + dy, 0) for dx in (-7.08, 7.08) for dy in (-7.08, 7.08)]
    place(columns, web, *openings, scale=2)
    arhat_roof(site, 0, 0)
    # A projecting porch and clerestory mark the entrance on the central aisle.
    slab(foundation, 0, -9.08, 5.34, 1.74, 0.033, 0.457)
    _stairs(foundation, 0, -9.941, 3.118, 0.421, 0.931, 4, 0.037)
    frame = site.part("罗汉堂 · 抱厦", "vermilion")
    for x in (-2.451, 2.451):
        frame.cylinder(x, -9.563, 0.428, 3.137, 0.109, 7 if web else 16)
    slab(frame, 0, -9.548, 5.277, 0.3, 2.239, 3.183)
    tablet(site, web, "羅漢堂", (0, -9.834, 2.574), 1.862, 0.559)
    gable_roof(
        site,
        "罗汉堂 · 门廊",
        web,
        0,
        -9.077,
        2.963,
        5.582,
        2.669,
        1.038,
        tile="ink",
        ridge="shadow",
        pitch=0.122,
        thickness=0.114,
    )
    window = site.part("罗汉堂 · 通风天窗", "cityRoof")
    for s in (-1, 1):
        slab(window, 0, 7.08 * s, 7.188, 0.866, 4.471, 5.603)
        slab(site.part("罗汉堂 · 百叶", "plaqueInk"), 0, 7.08 * s, 6.817, 0.924, 5.091, 5.52)
        gable_roof(
            site,
            "罗汉堂 · 天窗瓦盖",
            web,
            0,
            s * 7.08,
            5.531,
            7.553,
            1.299,
            0.371,
            tile="ink",
            ridge="shadow",
            pitch=0.123,
            thickness=0.09,
            turn=0.038,
        )
        if not web:
            for k in range(-10, 11):
                slab(window, 0.306 * k, 7.08 * s, 0.047, 0.967, 5.04, 5.531)
    place(site, web, (-32.52, 12.4, 0), scale=2)


def court_towers(web):
    site = Assembly("归元禅寺")
    label = "钟鼓楼"
    stone = site.part(label + " · 楼台", "paleGranite")
    slab(stone, 0, 0, 6.621, 6.214, 0.058, 0.426)
    slab(stone, 0, 0, 6.187, 5.796, 0.389, 0.636)
    wall = site.part(label + " · 墙身", "enamelWhite")
    slab(wall, 0, 0.36, 4.84, 3.929, 0.591, 4.17)
    lattice(site, label, 0, -1.655, 0.63, 3.47, 3.067, web, border="vermilion")
    for s in (-1, 1):
        for t in (-1, 1):
            column(site, web, label, s * 2.43, t * 2.34, 0.589, 3.861, 0.151)
            column(site, web, label, s * 1.993, t * 1.987, 5.415, 4.135, 0.164)
    sweep = site.part(label + " · 腰檐下", "vermilion")
    slab(sweep, 0, 0, 5.243, 4.935, 3.797, 4.764)
    slab(stone, 0, 0, 4.692, 4.477, 4.608, 5.633)
    swept(
        site,
        label + " · 腰檐",
        web,
        0,
        0,
        4.197,
        (7.441, 7.327),
        (4.342, 4.21),
        1.27,
        1.093,
        tile="ink",
        ridge="cityRoof",
        fascia="vermilion",
        soffit="timber",
        compact=True,
        thickness=0.154,
    )
    for s in (-1, 1):
        slab(sweep, 0, s * 2.013, 4.287, 0.218, 5.578, 6.191)
        slab(sweep, s * 2.013, 0, 0.218, 4.287, 5.578, 6.191)
        if not web:
            for k in range(-5, 6):
                slab(sweep, s * 2.013, k * 0.35, 0.107, 0.099, 6.11, 6.595)
                slab(sweep, k * 0.35, s * 2.013, 0.107, 0.099, 6.11, 6.595)
            slab(sweep, 0, s * 2.013, 4.28, 0.218, 6.513, 6.652)
            slab(sweep, s * 2.013, 0, 0.218, 4.28, 6.513, 6.652)
    slab(sweep, 0, 0, 4.47, 4.44, 8.857, 9.927)
    xieshan(
        site,
        label + " · 上檐",
        web,
        0,
        0,
        9.367,
        (7.32, 7.169),
        (4.265, 3.486),
        2.366,
        1.258,
        tile="ink",
        ridge="cityRoof",
        fascia="vermilion",
        soffit="timber",
        compact=True,
        thickness=0.185,
    )
    place(site, web, (-17.22, -33, 0), (17.22, -33, 0))
    bell = Assembly("归元禅寺")
    bell.part("钟楼 · 铜钟", "bronze").lathe(
        [(0.94, 6.452), (0.94, 6.637), (0.837, 6.751), (0.767, 7.992), (0.307, 8.315), (0.151, 8.935)],
        sides=12,
    )
    place(bell, web, (17.22, -33, 0))
    drum = Assembly("归元禅寺")
    rim = drum.part("鼓楼 · 鼓架", "timber")
    for s in (-1, 1):
        slab(rim, s * 0.637, 0, 0.278, 1.127, 5.57, 6.588)
    # The drum hangs horizontally with its two skins facing the court.
    for p, profile in [
        (drum.part("鼓楼 · 漆鼓", "vermilion"), [(0.912, -0.749), (1.012, 0), (0.912, 0.749)]),
        (drum.part("鼓楼 · 鼓面", "stone"), [(0.855, -0.82), (0.855, 0.82)]),
    ]:
        p.lathe(profile, sides=14)
        p.vertices[:] = [(x, z, 7.167 - y) for x, y, z in p.vertices]
    place(drum, web, (-17.22, -33, 0))


def courtyards(site, web):
    slab(
        site.part("三院 · 青石地", "paleGranite"), 0, -12.17, 104.09, 95.442, -6.83 if web else -0.297, 0.081
    )
    perimeter(
        site,
        "界墙",
        [(0, 35.253, 103.8, 0.557), (-51.71, -11.73, 0.58, 94.63), (51.71, -11.73, 0.58, 94.63)],
        3.323,
        "enamelWhite",
    )
    perimeter(site, "界墙 · 入口", [(s * 30.25, -58.697, 42.83, 0.64) for s in (-1, 1)], 3.589, "ochre")
    for side in (-1, 1):
        perimeter(
            site,
            "界墙 · 月洞间",
            [
                (side * 14.604, 13.902, 0.264, 33.87),
                (side * 22.448, -31.487, 0.463, 18.677),
                (side * 22.448, -53.061, 0.463, 11.01),
                (side * 18.612, -22.325, 8.044, 0.468),
            ],
            2.551,
            "enamelWhite",
        )
    basin(site, web, "放生池", 0, -33, 25, 15.6)
    basin(site, web, "翠微古池", 32.5, -4.842, 19.274, 9.811)
    for s in (-1, 1):
        # A walkable opening at each side of the forecourt.
        screen = Assembly("归元禅寺")
        arcade_body(
            screen.part("界墙 · 院门", "enamelWhite"), 0, 6.859, -0.337, 0.337, 0.064, 2.145, 3.475, 4.343
        )
        slab(screen.part("界墙 · 瓦帽", "ink"), 0, 0, 7.272, 1.091, 4.302, 4.646)
        for (name, key), part in screen.parts.items():
            site.part(name, key).solid(
                [(22.448 * s - py, -44.208 + px, z) for px, py, z in part.vertices], part.faces
            )
    path = site.part("三院 · 石带", "granite")
    slab(path, 0, -49.351, 5.77, 11.879, 0.064, 0.16)
    slab(path, 0, -44.22, 69.03, 4.399, 0.074, 0.155)
    for s in (-1, 1):
        slab(path, s * 32.573, -28.154, 4.138, 33.591, 0.063, 0.139)
        for x in (13.287, 50.226):
            slab(path, s * x, -14.661, 0.712, 83.91, 0.069, 0.118)
    if not web:
        for i in range(24):
            slab(path, 0, -56.332 + i * 0.456, 5.69, 0.038, 0.083, 0.19)
        for j in range(2):
            for k in range(2):
                slab(path, 22.201 + 20.51 * k, -10.955 + 11.492 * j, 1.035, 1.036, 0.064, 0.381)
    for s in (-1, 1):
        # Side rooms are suggested by the white gables seen either side of the hall.
        x = s * 17.912
        wall = site.part("白墙厢房 · 墀头", "enamelWhite")
        slab(wall, x, -11.51, 8.341, 9.591, 0.071, 8.875)
        # Gable end faces the pool, parallel to the temple front.
        cover = Assembly("归元禅寺")
        gable_roof(cover, "白墙厢房", web, 0, 0, 8.833, 10.067, 8.944, 2.133, tile="ink", ridge="cityRoof")
        for (name, key), part in cover.parts.items():
            site.part(name, key).solid([(x - py, -11.51 + px, z) for px, py, z in part.vertices], part.faces)
        for j in (-1, 1):
            for z in (1.281, 5.831):
                lattice(
                    site, "白墙厢房", x + 1.885 * j, -16.363, z, z + 1.619, 1.447, web, tiles=2, border="ink"
                )
                slab(
                    site.part("白墙厢房 · 窗楣", "ink"),
                    x + 1.885 * j,
                    -16.574,
                    1.92,
                    0.842,
                    z + 1.64,
                    z + 1.833,
                )


def planting(web):
    """Small clipped crowns beside the path, leaving all door and pool axes open."""
    scale = 0.5 if web else 1
    garden = Assembly("归元禅寺")
    bed = garden.part("院树 · 青石花池", "granite")
    canopy = garden.part("院树 · 枝叶", "pineNeedles")
    trunk = garden.part("院树 · 枝干", "shadow")
    slab(bed, 0, 0, 4.57, 3.941, 0.04, 0.436)
    slab(garden.part("院树 · 苔地", "cityRoof"), 0, 0, 4.291, 3.659, 0.431, 0.581)
    trunk.beam((0, 0, 0.48), (0.089, 0.052, 3.314), 0.321)
    for j, (x, y, z, r) in enumerate(
        ((0.036, 0.157, 5.354, 2.271), (-1.409, -0.23, 4.016, 1.572), (1.31, 0.273, 3.761, 1.375))
    ):
        trunk.beam((0.037, 0.061, 1.947), (x, y, z), 0.187)
        if web:
            canopy.lathe(
                [
                    (0.339 * r, z - 0.755 * r),
                    (r, z - 0.083 * r),
                    (0.569 * r, z + 0.62 * r),
                    (0.183 * r, z + 0.79 * r),
                ],
                (x, y, 0),
                5,
            )
            continue
        for k in range(7):
            a = k * 2.4 + 1.399 * j
            u = x + 0.668 * r * cos(a)
            v = y + 0.584 * r * sin(a)
            radius = (0.469 + 0.114 * sin(k + 0.5)) * r
            h = z + sin(1.073 * k + j) * r * 0.625
            trunk.beam((x, y, z), (u, v, h), 0.079)
            canopy.lathe(
                [
                    (0.341 * radius, h - 0.457 * radius),
                    (radius, h - 0.16 * radius),
                    (0.914 * radius, h + 0.298 * radius),
                    (0.558 * radius, h + 0.621 * radius),
                    (0.184 * radius, h + 0.693 * radius),
                ],
                (u, v, 0),
                10,
            )
        canopy.lathe(
            [
                (0.349 * r, z - 0.594 * r),
                (0.823 * r, z - 0.14 * r),
                (0.711 * r, z + 0.315 * r),
                (0.376 * r, z + 0.707 * r),
                (0.123 * r, z + 0.843 * r),
            ],
            (x, y, 0),
            12,
        )
    poses = []
    for i, (x, y, k) in enumerate(
        (
            (11.867, -51.122, 0.877),
            (18.377, -51.19, 0.638),
            (42.791, -48.2, 1.316),
            (43.615, -34.289, 1.226),
            (26.966, -23.712, 0.839),
            (38.287, -20.837, 0.914),
        )
    ):
        for s in (-1, 1):
            m = k * scale * (1 + 0.096 * s)
            poses.append(placement((x * scale * s, (y + 0.709 * s) * scale, 0), s * i * 2.462, (m, m, m)))
    for p in garden.parts.values():
        p.instance(poses)


def build(web=False):
    library = Assembly("归元禅寺")
    north(library, web)
    place(library, web, (32.5, 12.78, 0))

    site = Assembly("归元禅寺")
    entrance(site, web)
    courtyards(site, web)
    main_hall(site, web)
    guardian(site, web)
    place(site, web, (0, 0, 0))
    arhat(web)
    court_towers(web)
    planting(web)
