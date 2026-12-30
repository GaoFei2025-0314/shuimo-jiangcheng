"""双峰山 · 长春观。沿中路登山，保留钟鼓楼和两侧紧邻的配殿。

The Tripo reference is the brick gate and a piece of its west fence.
Use the mapped front corners to place the skewed gate, then climb the
axis to Taiqing, Qizhen, Huixian Bridge and the upper Sanhuang hall.
The three stair runs follow the photographs and published stair counts.
Floor-to-floor heights and outer walls are estimates.
"""

from math import cos, pi, radians, sin, tau

from courtyard import arch, beam_ends, coping, opening, pane, repeat
from gardens import Assembly, arcade_body, flight, rails, slab, voussoirs
from mesh import Part, placement
from park_paifang import guardians
from roofwork import gable_roof, moulding, strip, swept, tablet, xieshan
from tower import raised_inscription, upright


REFERENCE = (20.864, -89.25, (-1.978, -42.38, -0.094))
DIRECTION = (0.817, -1, 0.666)
SUN = (-0.481, 0.922, -1)
EXPOSURE = -0.269
BACKDROP = (0.768, 0.748, 0.698, 1)
DETAILS = (
    ("gate", "灵官殿 · 牌楼山门", (0.795, -42.17, 4.993), (0.026, -1, 0.121), 20.474),
    ("bridge", "会仙桥 · 仰望三皇殿", (0, 31.48, 14.429), (0.264, -1, 0.214), 43.562),
)

DETAIL_GROUPS = {
    "gate": ("山门", "灵官殿", "抱柱", "名山", "盛世", "長春觀", "玄境", "妙門", "门侧"),
    "bridge": ("会仙桥", "三皇殿", "會仙橋", "地步天機", "中路", "上院"),
}

SIGNS = (-1, 1)
YARD = 0.846
TAIQING = 2.161
QIZHEN = 3.525
LOWER = 4.887
MID = 7.437
UPPER = 10.497
SANHUANG = 11.851
GATE_ANGLE = radians(8.361)
GATE = placement((0.74, -42.175, 0), GATE_ANGLE)
WALL = "chuLacquer"
WOOD = "qcScreen"


def patterned_beam(site, x, y, z, width, height, web):
    """Narrow bands of shield and diamond relief on the blue brick."""
    band = site.part("山门 · 砖雕", "ink")
    slab(band, x, y, width, 0.214, z - height / 2, z + height / 2)
    if web:
        return
    stone = site.part("山门 · 浮雕", "qcSlate")
    for sign in SIGNS:
        stone.box((x, y - 0.129, z + height * 0.427 * sign), (width, 0.081, 0.038))
    n = round(width / (height * 1.26))
    for i in range(n):
        u = x + width * ((i + 0.5) / n - 0.5)
        for j in range(4):
            a, b = j * pi / 2, (j + 1) * pi / 2
            stone.beam((u + height * 0.417 * cos(a), y - 0.117, z + height * 0.297 * sin(a)),
                       (u + height * 0.417 * cos(b), y - 0.117, z + height * 0.297 * sin(b)),
                       0.032)
        stone.box((u, y - 0.113, z), (0.059, 0.049, 0.058))


def gate_crowns(web):
    """A central cap, its two short returns and the lower pair of caps."""
    hood = Assembly("长春观")
    coping(hood, "山门", web, 0, 0, 0, 3.694, 1.391, 0.353, curl=0.462, tile="ink", pitch=0.135)
    lintel = hood.part("山门 · 檐下", "ink")
    for z, w, d in ((-0.431, 3.219, 0.914), (-0.323, 3.349, 1.13), (-0.149, 3.664, 1.272)):
        slab(lintel, 0, 0, w, d, z - 0.096, z + 0.068)
    p = hood.part("山门 · 卷草", "shadow")
    for sign in SIGNS:
        u = sign * 1.268
        n = 8 if web else 26
        arc = [(u + 0.149 * cos(i * tau / n), 0.536 + 0.154 * sin(i * tau / n)) for i in range(n)]
        upright(p, 0, arc, -0.069, 0.069)
        p.beam((sign * 1.821, 0, 0.539), (sign * 1.891, 0, 0.927), 0.126, 0.147)
        if not web:
            for side in SIGNS:
                for j in range(8):
                    a = j * tau / 8
                    p.beam((u + 0.108 * cos(a), side * 0.071, 0.536 + 0.112 * sin(a)),
                           (u + 0.058 * cos(a + 0.759), side * 0.071, 0.536 + 0.062 * sin(a + 0.759)),
                           0.031)
    caps = [GATE @ placement((0, 0.226, 8.76), scale=(1.174, 1.061, 1.033))]
    for sign in SIGNS:
        caps += [GATE @ placement((sign * 2.606, 0.317, 7.966), scale=(0.43, 0.833, 0.832)),
                 GATE @ placement((sign * 4.367, 0.243, 6.986))]
    repeat(hood, caps)


def gate(web):
    site = Assembly("长春观")
    steps = site.part("山门 · 石阶", "granite")
    stone = site.part("山门 · 券脚", "paleGranite")
    wall = site.part("灵官殿 · 红墙", WALL)
    dark = site.part("山门 · 砖柱", "ink")
    slab(steps, 0, -1.53, 31.984, 4.482, -0.108, 0.049)
    slab(steps, 0, 4.412, 16.18, 11.096, -0.019, YARD)
    flight(steps, 0, -2.988, 15.742, 1.894, 0.018, YARD, 5)
    for sign in SIGNS:
        x = sign * 7.796
        upright(stone, 1, [(-3.035, 0.027), (-3.035, 0.243), (-1.094, 0.967),
                           (0.182, 0.967), (0.182, 0.033)], -x - 0.127, -x + 0.127)
    for sign, title in ((0, "長春觀"), (-1, "妙門"), (1, "玄境")):
        x = 4.35 * sign
        w, spring, radius = (3.056, 3.014, 0.749) if sign else (5.644, 3.492, 0.978)
        head, label = (6.681, 5.592) if sign else (7.649, 6.418)
        arch(site, "山门", web, x, 0, w, YARD, spring, radius, head,
             wall=WALL, stone="stone", depth=0.663, trim=0.317, closed=bool(sign), door="wtTrim")
        slab(stone, x, 0.175, radius * 2 + 0.052, 0.442, YARD, YARD + 0.189)
        for s in SIGNS:
            xx = x + s * (radius + 0.154)
            slab(stone, xx, -0.093, 0.402, 0.429, YARD, 1.297)
            if not web:
                for j in range(11):
                    a = (j + 1) * pi / 12
                    dx = x + (radius + 0.164) * cos(a)
                    dz = spring + (radius + 0.164) * sin(a)
                    stone.beam((dx, -0.14, dz), (dx + s * 0.104, -0.14, dz + 0.093), 0.029)
        slab(dark, x, 0.115, w, 0.499, label - 0.946, head + 0.024)
        beam_ends(dark, x, -0.017, label - 0.703, w, 0.514, 0.286)
        for s in SIGNS:
            patterned_beam(site, x, -0.141, label + s * 0.719, w - 0.256, 0.334, web)
        tablet(site, web, title, (x, -0.271, label),
               2.304 if sign else 4.563, 0.95 if sign else 1.088,
               face="enamelWhite", trim="ink", letters="plaqueInk")

    # Curved ridge screens over the central sign, solid walls at the two ends.
    slab(dark, 0, 0.323, 3.847, 0.798, 7.43, 8.53)
    patterned_beam(site, 0, -0.08, 7.889, 3.36, 0.569, web)
    for s in SIGNS:
        for x, stop in ((2.813, 7.592), (5.915, 6.723)):
            slab(dark, s * x, -0.064, 0.382, 0.591, YARD, stop)
            slab(stone, s * x, -0.086, 0.493, 0.796, YARD, 1.315)
            if not web:
                n = round((stop - 1.32) / 0.124)
                course = site.part("山门 · 砖缝", "qcSlate")
                for j in range(n):
                    course.box((s * x, -0.361, 1.328 + 0.124 * j), (0.386, 0.018, 0.011))
        x = s * 6.864
        slab(wall, x, 0.388, 2.029, 0.695, YARD, 5.828)
        slab(dark, x, -0.048, 1.395, 0.214, 1.922, 4.903)
        patterned_beam(site, x, -0.036, 5.698, 1.984, 0.446, web)
        if not web:
            relief = site.part("山门 · 影壁", "qcSlate")
            for sign in SIGNS:
                slab(dark, x + sign * 0.625, -0.148, 0.079, 0.115, 1.998, 4.846)
                slab(dark, x, -0.155, 1.267, 0.107, 3.421 + sign * 1.378 - 0.044,
                     3.421 + sign * 1.378 + 0.044)
                for j in (-1, 0, 1):
                    h = 3.417 + 0.809 * j
                    scroll = []
                    for i in range(32):
                        a = tau * i / 23
                        r = 0.346 - 0.281 * i / 31
                        scroll.append((x + sign * (0.224 + r * cos(a)), -0.162,
                                       h + sign * (0.082 + r * sin(a))))
                    for a, b in zip(scroll, scroll[1:]):
                        relief.beam(a, b, 0.04)
                    for i in range(4):
                        u = x + sign * (0.474 - 0.103 * i)
                        relief.beam((u, -0.157, h - 0.353), (u - 0.075 * sign, -0.158, h - 0.189), 0.051)
        tablet(site, web, "名山藏古觀" if s > 0 else "盛世樂長春",
               (s * 2.813, -0.506, 3.16), 0.521, 3.447, vertical=True, trim="plaqueInk")

    # The gable and the actual shrine continue behind the thin paifang facade.
    slab(wall, 0, 5.114, 15.589, 8.975, 5.517, 5.88)
    for s in SIGNS:
        x = s * 7.858
        edge = [(-0.481, 5.694), (-0.216, 5.826), (-0.396, 6.927), (-0.11, 7.021),
                (-0.232, 7.761), (0.125, 7.692), (1.713, 7.044), (2.38, 7.272),
                (5.16, 8.294), (9.68, 6.389), (10.028, 6.417)]
        upright(wall, 1, [(-0.492, YARD), *edge, (10.019, YARD)], -x - 0.132, -x + 0.132)
        coping_line = site.part("灵官殿 · 马头墙", "enamelWhite")
        for a, b in zip(edge, edge[1:]):
            coping_line.beam((x, *a), (x, *b), 0.318, 0.092)
        slab(coping_line, x, -0.505, 0.292, 0.091, YARD, 5.742)
        for a, b in zip(edge[4:], edge[5:]):
            dark.beam((x, a[0], a[1] + 0.119), (x, b[0], b[1] + 0.119), 0.372, 0.13)
        slab(wall, s * 4.47, 9.484, 6.572, 0.443, YARD, 5.849)
        slab(wall, s * 4.868, 2.364, 5.558, 3.569, YARD, 5.839)
    altar = site.part("灵官殿 · 龛", "qcScreen")
    slab(altar, 0, 5.196, 5.37, 1.344, YARD, 5.813)
    slab(altar, 0, 4.357, 3.329, 0.696, YARD, 1.775)
    slab(site.part("灵官殿 · 帐幔", "bronze"), 0, 4.492, 4.239, 0.105, 4.417, 4.912)
    if not web:
        for i in range(-9, 10):
            z = 3.113 + (i % 2) * 0.655
            slab(altar, i * 0.221, 4.425, 0.068, 0.08, z, 4.791)
    gable_roof(site, "灵官殿", web, 0, 5.152, 5.941, 15.644, 9.753, 1.917, tile="ink",
               ridge="qcSlate", gable=WALL, thickness=0.202, turn=0.124)
    # Low returns flank the sculpted facade, just outside the gable walls.
    for sign in SIGNS:
        x = sign * 11.846
        slab(wall, x, 0.916, 7.744, 0.421, 0.054, 3.864)
        slab(steps, x, 0.916, 7.798, 0.476, 0.031, 0.59)
        slab(dark, x, 0.685, 5.697, 0.09, 1.483, 2.81)
        if not web:
            for i in range(-8, 9):
                a = (i + 8) * pi / 4
                h = 2.139 + 0.232 * sin(a)
                dark.beam((x + i * 0.277, 0.628, h),
                          (x + (i + 1) * 0.277, 0.628, 2.139 + 0.232 * sin(a + pi / 4)), 0.103)
                for z in (-1, 1):
                    dark.beam((x + i * 0.277, 0.614, h),
                              (x + (i + 1.27) * 0.277, 0.611, h + z * 0.206), 0.06)
    finial(dark, web, 0, 0.203, 9.074, 0.778)
    repeat(site, [GATE])
    return_cap = Assembly("长春观")
    coping(return_cap, "门侧", web, 0, 0, 3.847, 7.919, 0.969, 0.288)
    repeat(return_cap, [GATE @ placement((sign * 11.846, 0.916, 0)) for sign in SIGNS])
    lions = Assembly("长春观")
    guardians(lions, 0, web)
    repeat(lions, [GATE @ placement((sign * 6.669, 0.51, YARD), scale=(1.246,) * 3)
                   for sign in SIGNS])
    gate_crowns(web)


def finial(part, web, x, y, z, height):
    """Small stacked gourds rising from the centre of the ridge."""
    shape = [(0.174, -0.025), (0.151, 0.171), (0.082, 0.274), (0.137, 0.424),
             (0.059, 0.569), (0.096, 0.667), (0.026, 0.796), (0.047, 0.882), (0.013, 1)]
    part.lathe([(r * height, u * height) for r, u in shape], (x, y, z), 6 if web else 14)


def bridge(site, web):
    """Stepped approach rising outwards, turning north then back to the centre."""
    stone = site.part("会仙桥 · 石砌台", "granite")
    coping_stone = site.part("会仙桥 · 栏板", "paleGranite")
    block = site.part("会仙桥 · 山墙", "cityShade")
    slab(block, 0, 22.237, 17.823, 4.957, QIZHEN - 0.276, LOWER - 0.176)
    slab(stone, 0, 22.128, 17.761, 4.289, LOWER - 0.237, LOWER)
    flight(stone, 0, 17.952, 4.37, 2.329, QIZHEN, LOWER, 8)
    for s in SIGNS:
        slab(block, s * 5.434, 19.361, 6.674, 3.064, QIZHEN - 0.253, LOWER + 0.469)
        slab(stone, s * 5.411, 19.372, 6.716, 3.143, LOWER + 0.411, LOWER + 0.589)
        slab(block, s * 7.579, 22.067, 2.48, 2.932, LOWER - 0.087, MID)
        slab(block, s * 7.582, 24.031, 2.337, 1.24, LOWER - 0.089, MID - 0.007)
        flight(stone, s * 7.582, 23.446, 2.356, 1.089, MID, MID + 0.517, 3)
    slab(stone, 0, 23.576, 17.274, 0.684, LOWER - 0.029, MID)
    slab(stone, 0, 24.126, 17.251, 1.046, LOWER - 0.096, MID + 0.017)
    slab(coping_stone, 0, 23.516, 12.742, 0.937, MID - 0.058, MID + 0.116)
    # The black opening is a recess above the first stone stele.
    arcade_body(stone, 0, 4.22, 23.228, 24.587, MID, MID + 0.196, 3.199, UPPER)
    slab(site.part("会仙桥 · 券洞", "plaqueInk"), 0, 24.446, 3.593, 0.159, MID, MID + 2.124)
    voussoirs(coping_stone, 0, 23.239, MID + 0.196, 1.6, depth=0.145, width=0.188)
    if not web:
        # Short imposts between the projecting sill and the first two arch stones.
        for s in SIGNS:
            slab(coping_stone, s * 1.694, 23.169, 0.184, 0.14, MID + 0.096, MID + 0.222)
    slab(stone, 0, 26.061, 4.221, 3.113, LOWER - 0.148, UPPER)
    slab(block, 0, 25.871, 17.613, 3.415, LOWER - 0.248, MID + 0.517)
    slab(block, 0, 29.241, 18.279, 3.837, QIZHEN - 0.158, UPPER)
    slab(coping_stone, 0, 23.728, 4.546, 1.379, UPPER - 0.156, UPPER + 0.017)
    rails(coping_stone, [(-2.146, 23.274, UPPER), (2.146, 23.274, UPPER)],
          height=0.927, pitch=1.54, width=0.151)
    slab(coping_stone, 0, 23.245, 4.139, 0.135, UPPER + 0.173, UPPER + 0.59)
    slab(coping_stone, 0, 23.158, 0.892, 0.222, LOWER, MID - 0.125)
    slab(coping_stone, 0, 23.158, 1.284, 0.196, UPPER - 0.932, UPPER - 0.222)
    relief = site.part("地步天機 · 石刻", "ink")
    raised_inscription(relief, "地步天機", 0, 23.023, 6.067, 0.49, 0.000468, 0.027,
                       vertical=True, face_only=web)
    raised_inscription(site.part("會仙橋 · 石额", "ink"), "會仙橋", 0, 23.03, UPPER - 0.551,
                       0.364, 0.000363, 0.034, face_only=web)
    if not web:
        for i in range(1, 7):
            block.box((0, 23.224, LOWER + i * 0.359), (4.372, 0.041, 0.021))

    # One linked stair and its balustrade used for both ascents on either side.
    step = Assembly("长春观")
    stairs = step.part("会仙桥 · 蹬道", "granite")
    fence = step.part("会仙桥 · 斜栏", "paleGranite")
    flight(stairs, 0, 0, 2.693, 4.318, 0, 2.55, 15)
    for s in SIGNS:
        x = s * 1.231
        fence.beam((x, 0, 0.281), (x, 4.318, 2.814), 0.196, 0.199)
        fence.beam((x, 0, 0.893), (x, 4.318, 3.43), 0.156)
        for i in range(4):
            y, z = 4.318 * i / 3, 2.55 * i / 3
            slab(fence, x, y, 0.217, 0.226, z + 0.062, z + 1.024)
            if not web:
                fence.lathe([(0.126, 1.018), (0.121, 1.116), (0.043, 1.18)], (x, y, z), 12)
                if i < 3:
                    upright(fence, 1,
                            [(y + 0.071, z + 0.299), (y + 1.386, z + 1.088),
                             (y + 1.386, z + 1.434), (y + 0.071, z + 0.683)], -x - 0.045, -x + 0.045)
    repeat(step, [placement((sign * x, y, z), sign * angle) for sign in SIGNS
                  for x, y, z, angle in ((2.061, 21.988, LOWER, -pi / 2),
                                        (6.398, 25.916, MID + 0.51, pi / 2))])


def linked(unit, named_poses):
    """Keep a readable hall name on each object sharing the same prototype."""
    poses = [matrix for _, matrix in named_poses]
    for part in unit.parts.values():
        label = part.name.split(" / ")[-1]
        for obj, (name, _) in zip(part.instance(poses), named_poses):
            obj.name = "长春观 / " + name + " · " + label


def woodwork(web, poses, frame_color):
    """A complete five-panel bay of glazed screens with a gilded lower skirt."""
    unit = Assembly("长春观")
    frame = unit.part("隔扇", frame_color)
    glass = unit.part("棂心", "tvScreen")
    gold = unit.part("描金", "bronze")
    pane(frame, web, 0, 0, 1, 1, 0.151, 0.179)
    for i in range(5):
        u = (i - 2) * 0.196
        pane(glass, web, u, 0.09, 0.153, 0.576, 0.164, 0.062)
        if not web:
            for sign in SIGNS:
                pane(frame, False, u + sign * 0.056, 0.09, 0.012, 0.561, 0.183, 0.024)
                pane(frame, False, u, 0.09 + sign * 0.206, 0.14, 0.024, 0.185, 0.03)
                for h in range(3):
                    a = h * 0.173 - 0.132
                    frame.beam((u + sign * 0.065, -0.176, a),
                               (u - sign * 0.016, -0.176, a + 0.112), 0.009)
            pane(gold, False, u, -0.338, 0.126, 0.147, 0.171, 0.039)
            pane(frame, False, u, -0.338, 0.094, 0.11, 0.18, 0.031)
            pane(gold, False, u, 0.431, 0.114, 0.035, 0.177, 0.027)
    for edge in (-0.235, 0.401):
        pane(gold, web, 0, edge, 0.982, 0.017, 0.177, 0.048)
    linked(unit, poses)


def main_roofs(web, roof_poses, green):
    unit = Assembly("长春观")
    tile, ridge = ("glaze", "patina") if green else ("qcSlate", "ink")
    swept(unit, "下檐", web, 0, 0, 5.286, (18.353, 16.035), (12.128, 9.481), 1.399, 0.995,
          tile=tile, ridge=ridge, fascia=WOOD, soffit="timber", thickness=0.237,
          pitch=0.245, wall_plate=(unit.part("额枋", WOOD), 0.464, 5.073))
    xieshan(unit, "上檐", web, 0, 0, 8.714, (15.559, 12.485), (10.291, 7.067), 3.432,
            1.017, tile=tile, ridge=ridge, fascia=WOOD, soffit="timber", thickness=0.237, pitch=0.235)
    finial(unit.part("宝瓶", "bronze"), web, 0, 0, 12.357, 1.282)
    tiles = unit.part("脊饰", ridge)
    for sign in SIGNS:
        x = sign * 5.161
        tiles.beam((x, 0, 12.314), (x - sign * 0.159, 0, 12.921), 0.183)
        tiles.beam((x - sign * 0.159, 0, 12.921), (x + sign * 0.115, 0, 12.857), 0.131)
        for sy in SIGNS:
            a, b = sign, sy
            tiles.beam((7.766 * a, 6.244 * b, 9.839), (7.827 * a, 6.341 * b, 10.251), 0.128)
            tiles.beam((9.173 * a, 8.021 * b, 6.461), (9.264 * a, 8.089 * b, 6.878), 0.13)
    if web:
        # Cap strips visible from above, shared by both long faces of the upper gable.
        field = unit.part("瓦垄", "patina" if green else "shadow")
        for sy in SIGNS:
            for i in range(-9, 10):
                x = 0.522 * i
                rows = []
                for t in (0, 0.5, 1):
                    z = 8.714 + 3.432 * (0.431 + 0.569 * t * (0.72 + 0.28 * t))
                    z += 0.124 * t * (x / 5.145)**4
                    rows.append([(x + u, sy * 3.533 * (1 - t), z + dz) for u, dz in (
                        (-0.084, -0.038), (0, 0.064), (0.084, -0.038))])
                strip(field, rows, reverse=sy > 0)
    linked(unit, roof_poses)


def main_halls(site, web):
    halls = (
        ("太清殿", -0.527, -9.679, TAIQING, 1.001, 1.126, 0.941, 5.345, -21.197, 7),
        ("七眞殿", -0.498, 10.362, QIZHEN, 0.99, 0.971, 0.929, 6.541, 0.224, 8),
        ("三皇殿", -0.029, 37.207, SANHUANG, 1, 0.903, 1, 4.979, 28.481, 8),
    )
    dark, green, doors, warm, cornices, capitals, panes = [], [], [], [], [], [], []
    for name, x, y, z, sx, sy, sz, forward, start, count in halls:
        rear = y + 6.513 * sy
        front = y - forward * sy
        col = y - 6.805 * sy
        podium = site.part(name + " · 石台", "granite")
        walls = site.part(name + " · 殿身", WALL)
        cross = site.part(name + " · 横枋", WOOD)
        gilt = site.part(name + " · 彩枋", "bronze")
        base = {"太清殿": YARD, "七眞殿": TAIQING, "三皇殿": UPPER}[name]
        step_run = count * 0.303
        slab(podium, x, (start + step_run + rear + 0.474) / 2, 17.728, rear + 0.474 - start - step_run,
             base - 0.224, z)
        flight(podium, x, start, 4.78, step_run + 0.043, base - 0.021, z, count)
        for s in SIGNS:
            podium.beam((x + s * 2.491, start, base + 0.151),
                        (x + s * 2.491, start + step_run, z + 0.072), 0.221)
            slab(walls, x + s * 7.436, (col + rear) / 2, 0.45, rear - col, z, z + 5.603 * sz)
        slab(walls, x, (front + rear) / 2, 14.922, rear - front, z - 0.021, z + 5.427 * sz)
        slab(cross, x, col, 15.683, 0.487, z + 4.556 * sz, z + 5.219 * sz)
        for i in (0, 1):
            slab(site.part(name + " · 斗栱", "qcPaint" if i else "bronze"), x, col - 0.205,
                 15.537, 0.117, z + (4.548 + i * 0.32) * sz, z + (4.657 + i * 0.32) * sz)
        slab(walls, x, y, 12.407, sy * 9.683, z + 5.261 * sz, z + 8.918 * sz)
        slab(cross, x, y, 12.814, 10.148 * sy, z + 8.317 * sz, z + 8.917 * sz)
        slab(cross, x, y, 12.629, sy * 9.87, z + 6.63 * sz, z + 6.731 * sz)
        slab(gilt, x, y, 12.548, sy * 9.765, z + 6.81 * sz, z + 6.886 * sz)
        roof = (name, placement((x, y, z), scale=(sx, sy, sz)))
        (green if name == "三皇殿" else dark).append(roof)
        for i in range(6):
            u = x + (i - 2.5) * 2.969
            capitals.append((name, placement((u, col, z), scale=(1, 1, sz))))
            if i < 5:
                xx = x + (i - 2) * 2.969
                color = warm if name == "七眞殿" else doors
                color.append((name, opening(xx, front + 0.046, z + 2.31 * sz, 2.882, 4.556 * sz)))
                cornices.append((name, placement((xx, col, z + 4.57 * sz))))
                for sign in SIGNS:
                    v = y + sign * sy * 4.841
                    panes.append((name, opening(x + (i - 2) * 2.336, v, z + 7.574 * sz, 2.215,
                                                1.362 * sz, pi if sign > 0 else 0)))
                panes.append((name, opening(xx, rear - 0.018, z + 2.893 * sz,
                                            2.331, 1.736 * sz, pi)))
        for sign in SIGNS:
            for i in (-1, 0, 1):
                v = y + i * sy * 2.84
                panes.append((name, opening(x + sign * 6.198, v, z + 7.573 * sz, 2.525, 1.361 * sz,
                                            sign * pi / 2)))
        tablet(site, web, name, (x, col - 0.393, z + 4.144 * sz),
               3.941 if name == "三皇殿" else 3.452, 1.315, trim="bronze", face="qcScreen")
    main_roofs(web, dark, False)
    main_roofs(web, green, True)
    woodwork(web, doors, WOOD)
    woodwork(web, warm, "vermilion")

    post = Assembly("长春观")
    post.part("廊柱", WOOD).cylinder(0, 0, 0.103, 4.86, 0.189, sides=8 if web else 18)
    post.part("柱础", "paleGranite").lathe([(0.259, 0), (0.249, 0.192), (0.192, 0.303)],
                                          sides=8 if web else 16)
    if not web:
        for j in range(5):
            post.part("斗栱", "timber").box((0, -0.119 * j, 4.952 + j * 0.034),
                                            (0.577 - j * 0.069, 0.322 + j * 0.114, 0.175))
    linked(post, capitals)

    band = Assembly("长春观")
    beam_ends(band.part("雀替", "qcScreen"), 0, 0, 0, 2.992, 0.438, 0.205)
    if not web:
        for i in range(-5, 6):
            for sign in SIGNS:
                band.part("彩梁", "qcGilt").beam((i * 0.237, -0.266, 0.236),
                                                 (i * 0.237 + sign * 0.119, -0.266, 0.11), 0.069, 0.029)
    linked(band, cornices)
    window = Assembly("长春观")
    pane(window.part("漏窗", "tvScreen"), web, 0, 0, 1, 1, 0.075, 0.092)
    mullions = window.part("棂条", "qcWood")
    for i in range(-2, 3):
        pane(mullions, web, i * 0.243, 0, 0.045, 1.025, 0.133, 0.128)
    if not web:
        for z in (-0.491, -0.343, 0, 0.337, 0.491):
            pane(mullions, False, 0, z, 1.009, 0.057, 0.146, 0.139)
    linked(window, panes)


def bell_towers(web):
    """The two small drum and bell towers face each other across the first court."""
    unit = Assembly("长春观")
    wall = unit.part("钟鼓楼 · 朱墙", WALL)
    post = unit.part("钟鼓楼 · 枋", WOOD)
    gold = unit.part("钟鼓楼 · 枋心", "bronze")
    slab(wall, 0, 0, 5.742, 5.438, -0.114, 3.959)
    slab(post, 0, 0, 4.566, 4.369, 3.762, 7.538)
    slab(gold, 0, 0, 4.647, 4.421, 4.793, 4.879)
    slab(post, 0, -2.732, 3.974, 0.118, -0.01, 3.082)
    for i in range(-2, 3):
        slab(wall, 0.744 * i, -2.826, 0.086, 0.124, 0, 3.081)
    for s in SIGNS:
        slab(unit.part("钟鼓楼 · 开窗", "ink"), s * 2.889, 0, 0.053, 4.268, 1.668, 2.641)
    for i in range(4):
        a = pi * i / 2
        for j in range(-3, 4):
            v = 2.193 if i % 2 == 0 else 2.307
            x = 0.616 * j
            wall.box((x * cos(a) + v * sin(a), x * sin(a) - v * cos(a), 5.991),
                     (0.092, 0.077, 2.221), a)
            if not web:
                for h in range(5):
                    gold.box((x * cos(a) + v * sin(a), x * sin(a) - v * cos(a), 5.21 + h * 0.372),
                             (0.621, 0.037, 0.034), a)
    swept(unit, "钟鼓楼", web, 0, 0, 3.815, (7.224, 6.995), (4.382, 4.21), 0.826, 0.425,
          tile="qcSlate", ridge="ink", fascia="qcScreen", soffit="timber", pitch=0.168)
    xieshan(unit, "钟鼓楼", web, 0, 0, 7.019, (6.059, 6.241), (3.928, 3.416), 1.961, 0.612,
            tile="qcSlate", ridge="ink", fascia="qcScreen", soffit="timber", pitch=0.188)
    for s in SIGNS:
        upright(wall, 1, [(-1.011, 7.911), (1.011, 7.911), (0, 8.669)],
                s * 1.959 - 0.043, s * 1.959 + 0.043)
    repeat(unit, [placement((s * 11.594, -32.173, YARD), -s * pi / 2) for s in SIGNS])


def side_halls(site, web):
    bays = []
    for title, x, y, w, d, z, high in (
            ("元辰殿", 18.984, 11.173, 15.278, 14.122, QIZHEN, True),
            ("呂祖殿", -15.179, 25.847, 9.822, 11.473, MID, False)):
        eave = z + (7.969 if high else 4.811)
        front = y - d / 2
        red = site.part(title + " · 山墙", WALL)
        timber = site.part(title + " · 木作", "qcScreen")
        stone = site.part(title + " · 墀台", "enamelWhite")
        slab(red, x, y + 0.183, w - 0.362, d - 1.033, z + 0.028, eave - 0.029)
        slab(site.part(title + " · 石座", "granite"), x, y, w + 0.443, d + 0.131, z - 0.288, z + 0.363)
        for s in SIGNS:
            slab(stone, x + s * (w / 2 - 0.289), y, 0.332, d - 0.085, z + 0.035, eave + 0.116)
            slab(timber, x + s * (w / 2 - 0.292), front + 0.419, 0.279, 0.551, eave - 0.619, eave)
        gable_roof(site, title, web, x, y, eave, w, d + 0.192, 2.522,
                   tile="qcSlate", ridge="ink", gable="enamelWhite", turn=0.398, pitch=0.238)
        n = 5 if high else 3
        width = (w - 0.722) / n
        for j in range(n):
            u = x + (j - (n - 1) / 2) * width
            bays.append((title, opening(u, front + 0.739, z + 2.13, width - 0.046, 3.749)))
            if high:
                bays.append((title, opening(u, front + 0.739, z + 6.101, width - 0.046, 3.467)))
        slab(timber, x, front + 0.357, w - 0.587, 0.706, z + 3.863, z + 4.411)
        for hi in ((2.135, 5.932) if high else (2.135,)):
            for j in range(n):
                u = x + (j - (n - 1) / 2) * width
                bays.append((title, opening(u, y + d / 2 - 0.382, z + hi, width * 0.727, 2.209, pi)))
        tablet(site, web, title, (x, front - 0.146, z + 4.006), 2.979, 0.899,
               trim="qcScreen", face="plaqueInk")
    woodwork(web, bays, "qcWood")
    bell_towers(web)


def moon_gates(web):
    unit = Assembly("长春观")
    wall = unit.part("夹道 · 圆门", WALL)
    trim = unit.part("夹道 · 粉线", "enamelWhite")
    n, r = (16 if web else 32), 1.241
    for sign in SIGNS:
        arc = [(r * cos(j * pi / n), 1.269 + sign * r * sin(j * pi / n)) for j in range(n + 1)]
        z = 3.595 if sign > 0 else -0.051
        upper = [(-1.98, 1.269), (-1.98, z), (1.98, z), (1.98, 1.269)]
        upright(wall, 0, upper + arc, -0.159, 0.159)
    for sign in SIGNS:
        rings = [[(u * cos(i * tau / (2 * n)), sign * 0.177, 1.269 + u * sin(i * tau / (2 * n)))
                  for i in range(2 * n + 1)] for u in (r + 0.126, r - 0.007)]
        strip(trim, rings, reverse=sign > 0)
    coping(unit, "夹道", web, 0, 0, 3.598, 4.152, 1.079, 0.326)
    repeat(unit, [placement((x, y, z)) for x in (-10.124, 9.111)
                  for y, z in ((-17.631, TAIQING), (3.833, QIZHEN))])


def first_court(site, web):
    """A small three-tier incense burner, set clear of the view through the gate."""
    urn = site.part("吉祥苑 · 香炉", "qcScreen")
    cap = site.part("吉祥苑 · 鎏金", "bronze")
    y = -26.817
    urn.lathe([(0.689, 0), (0.731, 0.307), (0.55, 0.479), (0.728, 0.962), (0.538, 1.082),
               (0.262, 1.179), (0.261, 3.673)], (0, y, YARD), 8 if web else 16)
    for i in range(3):
        h, r = YARD + 1.719 + 0.886 * i, 0.861 - 0.121 * i
        cap.lathe([(r, h), (r, h + 0.062), (r * 0.571, h + 0.142), (0.17, h + 0.341)],
                  (0, y, 0), 6 if web else 12)
        if not web:
            for j in range(6):
                a = j * pi / 3
                urn.cylinder(0.59 * r * sin(a), y + 0.59 * r * cos(a), h - 0.586, h, 0.038, 7)
                cap.beam((0.707 * r * sin(a), y + 0.707 * r * cos(a), h + 0.031),
                         (1.079 * r * sin(a), y + 1.079 * r * cos(a), h + 0.247), 0.053)
    finial(cap, web, 0, y, YARD + 3.729, 0.695)
    for s in SIGNS:
        slab(urn, 1.382 * s, -24.07, 0.164, 0.789, YARD, YARD + 1.255)
        slab(urn, 1.382 * s, -24.07, 0.274, 0.983, YARD, YARD + 0.164)
    slab(urn, 0, -24.074, 3.342, 1.075, YARD + 0.611, YARD + 0.941)
    gable_roof(site, "吉祥苑", web, 0, -24.076, YARD + 1.183, 3.413, 1.179, 0.237,
               tile="qcSlate", ridge="ink", gable="qcScreen", thickness=0.073, pitch=0.127)


def terraces(site, web):
    """Do not float one continuous slab over the hill. Support each landing separately."""
    # The street frontage is skewed, unlike the stairs higher up the axis.
    border = [(-16.103, -48.411), (18.389, -43.327), (17.073, -34.491), (15.593, -34.491),
              (15.593, -28.322), (12.002, -28.322), (12.002, -4.42), (27.443, -4.42),
              (27.443, 19.694), (10.885, 19.694), (10.885, 46.762), (-10.894, 46.762),
              (-10.894, 32.767), (-20.887, 32.767), (-20.887, 14.856), (-12.396, 14.856),
              (-12.396, -28.322), (-15.557, -28.322), (-15.557, -36.143), (-17.728, -36.143)]
    skirt = Part("长春观 / 石坪 · 地台", "granite")
    skirt.prism(border, -6, 0.04)
    skirt.finish()["terrain_skirt"] = True
    floor = site.part("院落 · 青石坪", "cityWall")
    plinth = site.part("院落 · 条石", "cityShade")
    color = site.part("院落 · 道墙", WALL)
    tile = site.part("院落 · 压檐", "ink")
    floor.prism([(-15.407, -43.686), (15.463, -39.155), (15.464, -28.45), (-15.407, -28.45)],
                0.037, YARD - 0.01)
    slab(floor, -0.185, -24.223, 24.104, 9.091, 0.035, YARD)
    slab(floor, -0.185, -9.371, 24.129, 20.722, 0.038, TAIQING - 0.021)
    slab(floor, -0.159, 1.62, 24.133, 3.094, 0.041, TAIQING - 0.008)
    slab(floor, -0.156, 10.731, 24.111, 16.952, 0.027, QIZHEN - 0.018)
    landing = QIZHEN - 0.009
    slab(floor, 19.089, 10.971, 15.997, 16.688, 0.031, landing)
    slab(floor, 19.279, 0.367, 15.727, 8.852, 0.049, TAIQING - 0.014)
    flight(plinth, 19.086, 0.148, 5.343, 2.55, TAIQING - 0.043, QIZHEN, 8)
    slab(plinth, -15.37, 25.925, 10.616, 13.093, 0.029, MID - 0.069)
    slab(plinth, -15.344, 17.189, 10.738, 4.455, 0.021, QIZHEN - 0.021)
    flight(floor, -15.183, 14.986, 4.736, 4.391, QIZHEN - 0.038, MID, 19)
    upper_support = site.part("上院 · 条石", "cityShade")
    slab(upper_support, -0.501, 23.07, 18.789, 9.743, 0.023, QIZHEN - 0.009)
    slab(upper_support, -0.053, 36.287, 18.916, 17.964, 0.028, UPPER - 0.02)
    # A few projecting courses and three battered buttresses support the uphill cut.
    rampart = site.part("上院 · 护坡条石", "cityRoof")
    for h in (0.831, 3.613, 7.346, 10.289):
        slab(rampart, -0.05, 36.292, 19.261, 18.276, h - 0.144, h)
    for x in (-8.86, 0, 8.761):
        upright(upper_support, 1, [(45.122, 0.032), (46.631, 0.032), (45.599, 10.106), (45.122, 10.106)],
                -x - 0.402, -x + 0.402)
    for sign in SIGNS:
        for y in (28.572, 36.462, 43.718):
            upright(upper_support, 0, [(sign * q, v) for q, v in (
                (9.246, 0.026), (10.653, 0.026), (9.803, 9.644), (9.246, 9.644))], y - 0.369, y + 0.369)
    slab(site.part("上院 · 台顶", "paleGranite"), 0, 29.222, 18.769, 3.891,
         UPPER - 0.152, UPPER + 0.021)
    slab(upper_support, 0, 37.634, 18.328, 14.075, UPPER - 0.264, SANHUANG - 0.052)
    # Rail the outer edge of the eastern landing and return it towards the round doorway.
    rails(site.part("元辰殿 · 月台", "granite"),
          [(26.711, 3.936, landing), (26.711, 2.711, landing), (22.048, 2.711, landing)],
          height=0.964, pitch=1.493)
    rails(site.part("元辰殿 · 月台", "granite"),
          [(15.981, 2.711, landing), (11.291, 2.711, landing)], height=0.964, pitch=1.595)
    for s in SIGNS:
        for x, y, run, z in ((11.727, -24.142, 9.322, YARD),
                             (11.755, -9.306, 20.103, TAIQING),
                             (10.417, 10.245, 15.326, QIZHEN)):
            px = s * x - 0.188
            slab(color, px, y, 0.385, run, z - 0.083, z + 3.472)
            slab(tile, px, y, 0.794, run + 0.199, z + 3.403, z + 3.594)
            slab(tile, px, y, 0.386, run + 0.123, z + 3.543, z + 3.796)
        curb = site.part("上院 · 绿栏", "glaze")
        rails(curb, [(s * 2.846, 27.413, UPPER), (s * 9.049, 27.413, UPPER),
                     (s * 9.049, 30.582, UPPER)], height=0.937, pitch=1.404)
        rails(site.part("太清殿 · 月台", "paleGranite"),
              [(s * 2.504 - 0.526, -19.093, TAIQING), (s * 6.724 - 0.526, -19.093, TAIQING)],
              height=0.901, pitch=1.453)
    if not web:
        for i in range(20):
            z = (i + 1) * 0.51
            for sign in SIGNS:
                xx = -0.053 + sign * 9.466
                slab(tile, xx, 36.278, 0.048, 17.978, z - 0.023, z)
            slab(tile, -0.059, 45.266, 18.921, 0.04, z - 0.022, z)
    moon_gates(web)


def build(web=False):
    site = Assembly("长春观")
    gate(web)
    bridge(site, web)
    main_halls(site, web)
    side_halls(site, web)
    terraces(site, web)
    first_court(site, web)
    return site.finish()
