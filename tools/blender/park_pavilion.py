"""黄鹤楼西区 · 瞰川亭和揽虹亭. Shared octagonal joinery, independent title boards."""

from math import cos, pi, tan
from gardens import Assembly, circular, elevation_prism, slab
from mesh import placement
from roofwork import dougong, swept, tablet

REFERENCE_KEY = "park_pavilion"
REFERENCE = (10.92, -90, (0, 0, 0))
DIRECTION = (0.212, -1, 0.218)
SUN = (0.34, 0.47, -1)
DETAILS = ()
POST = 2.98
OCT = pi / 8


def octagon(part, profile):
    """Builder's radii are distances to the faces. Each column sits at a corner."""
    circular(part, 0, 0, [(a / cos(OCT), h) for a, h in profile], 8, angle=OCT)


def elevation(web):
    unit = Assembly("双亭 / 一架")
    stone = unit.part("鼓形柱础", "stone")
    post = unit.part("朱柱与檐枋", "timber")
    interior = unit.part("雀替与花罩", "ink")
    carved = unit.part("青绿额枋", "glaze")
    x = POST * tan(OCT)
    width = 2 * x
    circular(stone, x, -POST, [(0.259, 0.496), (0.269, 0.582), (0.211, 0.827)], 8 if web else 22)
    circular(post, x, -POST, [(0.202, 0.794), (0.178, 4.45)], 9 if web else 24)
    slab(post, 0, -POST, width, 0.271, 4.02, 4.486)
    slab(carved, 0, -POST - 0.129, width - 0.21, 0.046, 4.137, 4.345)
    slab(interior, 0, -POST, width - 0.286, 0.105, 3.849, 3.923)
    slab(post, 0, -POST - 0.22, width + 0.199, 0.343, 4.792, 4.96)
    if not web:
        for sign in (-1, 1):
            post.beam((sign * (x - 0.11), -POST, 3.606), (sign * (x - 0.464), -POST, 4.08), 0.168, 0.104)
            for j in range(3):
                u = sign * (0.193 + j * 0.354)
                slab(interior, u, -POST, 0.033, 0.097, 3.86, 4.085)
                slab(interior, u - 0.093, -POST, 0.186, 0.082, 3.951, 3.983)
                slab(interior, u - 0.093, -POST, 0.027, 0.082, 3.92, 4.02)
        dougong(interior, x, -POST, 4.46, 0.493, web)
        dougong(interior, 0, -POST, 4.46, 0.411, web)
    else:
        slab(interior, x, -POST, 0.441, 0.509, 4.396, 4.829)
    # The upper storey has open timber lattice; light can pass through the opposite bay.
    d = 2.112
    upper = 2 * d * tan(OCT)
    slab(post, d * tan(OCT), -d, 0.165, 0.191, 6.104, 7.729)
    for h in (6.34, 7.148):
        slab(post, 0, -d, upper, 0.221, h - 0.123, h + 0.127)
    slab(interior, 0, -d, upper - 0.18, 0.046, 6.763, 6.808)
    for j in range(-2, 3):
        u = j * upper / 6
        slab(interior, u, -d, 0.052, 0.069, 6.44, 7.072)
        if not web:
            for sign in (-1, 1):
                slab(
                    interior,
                    u - 0.061,
                    -d,
                    0.14,
                    0.052,
                    6.787 + 0.15 * sign - 0.021,
                    6.787 + 0.15 * sign + 0.022,
                )
                slab(interior, u - 0.127, -d, 0.038, 0.052, 6.62, 6.953)
    if not web:
        dougong(interior, 0, -d, 7.24, 0.419, web)
    poses = [placement((0, 0, 0), j * pi / 4) for j in range(8)]
    for part in unit.parts.values():
        part.instance(poses)


def terrace(site, web):
    base = site.part("双亭 · 石台明", "granite")
    octagon(
        base, [(3.519, 0), (3.519, 0.112), (3.414, 0.156), (3.414, 0.446), (3.493, 0.476), (3.493, 0.547)]
    )
    for s in (-1, 1):
        for i in range(3):
            slab(base, 0, s * (4.174 - 0.301 * i), 2.16, 0.356, 0, 0.144 * (i + 1))
    unit = Assembly("双亭 / 六面栏板")
    rail = unit.part("石栏 · 坐凳", "stone")
    slab(rail, 0, -POST, 2.174, 0.428, 1.026, 1.172)
    for sign in (-1, 1):
        slab(rail, sign * 0.793, -POST, 0.171, 0.332, 0.53, 1.13)
    if not web:
        slab(rail, 0, -POST, 2.218, 0.221, 0.596, 0.722)
        for x in (-0.381, 0, 0.381):
            rail.beam((x - 0.125, -POST, 0.717), (x + 0.087, -POST, 1.046), 0.095)
    rail.instance([placement((0, 0, 0), i * pi / 4) for i in (1, 2, 3, 5, 6, 7)])


def build(web=False, *, north=False):
    title = "攬虹" if north else "瞰川"
    site = Assembly(title + "亭")
    terrace(site, web)
    elevation(web)
    crown = site.part("双亭 · 重檐承托", "timber")
    octagon(
        crown, [(3.05, 4.441), (3.09, 4.88), (3.267, 4.967), (3.262, 5.318), (2.291, 5.873), (2.217, 6.43)]
    )
    octagon(crown, [(2.174, 7.211), (2.272, 7.387), (2.294, 7.745), (1.798, 7.866), (1.314, 8.18)])
    for label, eave, w, d, rise, lift in [
        ("下檐", 5.039, 9.152, 4.398, 1.176, 0.889),
        ("上檐", 7.606, 7.138, 0.229, 2.214, 0.983),
    ]:
        swept(
            site,
            label,
            web,
            0,
            0,
            eave,
            (w, w),
            (d, d),
            rise,
            lift,
            tile="roofGold",
            ridge="bronze",
            soffit="timber",
            fascia="ink",
            sides=8,
            thickness=0.157,
            pitch=0.169,
            # The bearing above the open lantern follows the upturned soffit.
            wall_plate=(crown, 0.408, 7.697) if label == "上檐" else None,
        )
        if not web:
            tip = Assembly("双亭 / " + label)
            fish = tip.part("琉璃脊饰", "roofGold")
            r = w / (2 * cos(OCT))
            outline = [
                (-0.073, -0.103),
                (0.182, 0.06),
                (0.24, 0.356),
                (0.131, 0.462),
                (0.026, 0.403),
                (0.106, 0.282),
                (-0.052, 0.185),
                (-0.076, 0.265),
                (-0.163, 0.14),
                (-0.142, 0.06),
                (-0.265, 0.072),
            ]
            elevation_prism(fish, [(r + x, eave + lift + z) for x, z in outline], -0.078, 0.078)
            for i in range(3):
                circular(
                    fish,
                    r - 0.309 - 0.127 * i,
                    0,
                    [
                        (0.059, eave + lift - 0.294 - 0.117 * i),
                        (0.073, eave + lift - 0.116 - 0.12 * i),
                        (0.025, eave + lift - 0.027 - 0.12 * i),
                    ],
                    8,
                )
            fish.instance([placement((0, 0, 0), i * pi / 4 + OCT) for i in range(8)])
    knob = site.part("琉璃宝顶", "roofGold")
    circular(
        knob,
        0,
        0,
        [
            (0.283, 9.727),
            (0.35, 9.855),
            (0.19, 10.003),
            (0.286, 10.079),
            (0.186, 10.194),
            (0.196, 10.386),
            (0.246, 10.568),
            (0.224, 10.792),
            (0.167, 10.868),
            (0.049, 10.92),
        ],
        10 if web else 28,
    )
    tablet(site, web, title, (0, -3.263, 4.291), 1.965, 0.709, trim="timber")
    return site.finish()
