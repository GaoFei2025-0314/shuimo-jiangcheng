"""三楚一楼 · west elevation at -Y. Spans from the aerial, heights from both elevations.

The scanned right post and a fragment of background wall were fused. Reconstruct all
four columns on one axis and match the raised central bay to the two flanking roofs.
"""

from math import pi, cos, sin
from gardens import Assembly, circular, elevation_prism, slab
from mesh import placement
from roofwork import swept, tablet, dougong

REFERENCE = (19.8, -90, (0.09, 0, 0))
DIRECTION = (0.252, -1, 0.132)
DETAILS = (("reverse", "背面 · 江山入畫", (0, 0, 7.21), (0.105, 1, -0.033), 13.63),)
INNER = 3.08
OUTER = 7.82


def guardians(site, x, web):
    """Seated carved guardian at each of the two taller posts."""
    p = site.part("抱柱 · 石狮", "stone")
    y = -0.967
    slab(p, x, y, 0.747, 0.787, 0, 0.181)
    slab(p, x, y, 0.604, 0.695, 0.181, 0.43)
    if web:
        circular(p, x, y, [(0.285, 0.417), (0.207, 0.78), (0.251, 1.141), (0.126, 1.28)], 7)
        return

    def form(dx, dy, profile, sy=1):
        circular(p, x + dx, y + dy, profile, 11, sy=sy)

    form(0, 0.054, [(0.271, 0.407), (0.296, 0.546), (0.196, 0.673), (0.203, 0.939), (0.121, 1.102)])
    form(0, -0.105, [(0.123, 0.93), (0.253, 0.994), (0.252, 1.23), (0.167, 1.315), (0.037, 1.334)])
    form(0, -0.295, [(0.098, 0.999), (0.167, 1.073), (0.093, 1.15)], 0.733)
    for s in (-1, 1):
        form(
            0.174 * s, -0.144, [(0.089, 0.439), (0.095, 0.496), (0.069, 0.787), (0.086, 0.847), (0.08, 0.894)]
        )
        form(0.164 * s, 0.131, [(0.107, 0.437), (0.151, 0.515), (0.141, 0.64), (0.09, 0.72)])
        form(0.089 * s, -0.31, [(0.02, 1.158), (0.044, 1.184), (0.039, 1.22)], 0.77)
    for j in range(10):
        a = j * pi / 9
        form(0.242 * cos(a), 0.136 * sin(a) - 0.097, [(0.06, 1.11), (0.078, 1.226), (0.042, 1.287)])


def posts(site, web):
    stone = site.part("柱础 · 方须弥座", "granite")
    sandstone = site.part("柱础 · 束腰与压顶", "stone")
    shafts = site.part("朱柱 · 四柱三间", "vermilion")
    for x in (-OUTER, -INNER, INNER, OUTER):
        top = 8.12 if abs(x) == INNER else 6.04
        slab(stone, x, 0, 1.079, 1.181, 0, 0.167)
        slab(sandstone, x, 0, 0.98, 1.08, 0.165, 0.268)
        slab(stone, x, 0, 0.847, 1.011, 0.252, 1.599)
        slab(sandstone, x, 0, 0.964, 1.087, 1.57, 1.744)
        circular(shafts, x, 0, [(0.312, 1.718), (0.287, top)], 12 if web else 28, angle=pi / 12)
        if not web:
            for s in (-1, 1):
                slab(sandstone, x, s * 0.507, 0.61, 0.03, 0.434, 1.403)
            for z in (0.35, 1.468):
                slab(sandstone, x, 0, 0.902, 1.052, z - 0.036, z + 0.032)
        if abs(x) == INNER:
            guardians(site, x, web)


def brocade(site, x, y, z, w, h, sign):
    """Painted geometric tracery and a central cut rosette, on the face of the beam."""
    relief = site.part("彩画 · 海棠纹与回纹", "bronze")

    def line(x1, z1, x2, z2, lw=0.032):
        # Lap the gilded mitres without two faces at the same depth.
        face = y + sign * (0.001 if x1 == x2 else 0)
        relief.beam((x + x1, face, z + z1), (x + x2, face, z + z2), lw)

    for s in (-1, 1):
        line(s * w / 2, -h / 2, s * w / 2, h / 2)
        line(-w / 2, s * h / 2, w / 2, s * h / 2)
        for k in (-1, 1):
            dx = s * (w / 2 - 0.055)
            dz = k * (h / 2 - 0.052)
            line(dx, dz, dx - s * w * 0.204, dz)
            line(dx - s * w * 0.204, dz, dx - s * w * 0.204, dz - k * h * 0.235)
    r = min(w, h) * 0.42
    for j in range(12):
        a, b = j * pi / 6, (j + 1) * pi / 6
        u, v = r * (1 - 0.333 * (j % 2)), r * (1 - 0.333 * ((j + 1) % 2))
        face = y + sign * (0.01 + 0.001 * (j % 2))
        relief.beam(
            (x + cos(a) * u, face, z + sin(a) * u),
            (x + cos(b) * v, face, z + sin(b) * v),
            0.027,
        )


def frame(site, web, x, span, bottom, top, main):
    wood = site.part("额枋 · 通长横梁", "timber")
    red = site.part("额枋 · 花板", "vermilion")
    fillet = site.part("描金 · 双线", "bronze")
    h = top - bottom
    slab(wood, x, 0, span, 0.696, bottom, top)
    slab(red, x, 0, span + 0.116, 0.93, bottom, bottom + 0.451)
    slab(red, x, 0, span + 0.116, 0.93, top - 0.434, top)
    if main:
        # The centre panel is rebated on both faces for the two enamel signs.
        slab(red, x, 0, 4.117, 0.878, bottom + 0.428, top - 0.411)
    slab(wood, x, 0, span + 0.65, 1.298, top - 0.043, top + 0.172)
    for s in (-1, 1):
        for z in (bottom + 0.209, top - 0.228):
            slab(fillet, x, s * 0.47, span - 0.445, 0.03, z - 0.024, z + 0.024)
            if not web:
                for pos in (-0.401, -0.216, 0.216, 0.401):
                    mid = x + span * pos
                    # Raised lacquer ground behind the separate gilt curls.
                    slab(red, mid, s * 0.471, 0.803, 0.056, z - 0.193, z + 0.193)
                    brocade(site, mid, s * 0.498, z, 0.722, 0.332, s)
        n = 7 if main else 5
        for j in range(n):
            mid = x + (j - (n - 1) / 2) * ((span - 0.47) / n)
            if main and abs(mid) < 1.96:
                continue
            slab(red, mid, 0.357 * s, (span - 0.51) / n - 0.115, 0.068, bottom + 0.494, top - 0.481)
            if not web:
                for k in range(3 if main else 1):
                    hh = (h - 1.088) / (3 if main else 1)
                    brocade(
                        site,
                        mid,
                        0.391 * s,
                        bottom + 0.54 + (k + 0.5) * hh,
                        (span - 0.51) / n - 0.172,
                        hh - 0.045,
                        s,
                    )
        a = x + (span / 2 - 0.27) * s
        wood.beam((a, 0, bottom - 0.306), (a - 0.753 * s, 0, bottom - 0.023), 0.636, 0.207)
        if not web:
            for t in (-1, 1):
                for j in range(8):
                    z = bottom + 0.1 + j * (h - 0.216) / 7
                    fillet.beam(
                        (x + t * span * 0.5 - 0.101, s * 0.293, z - 0.07),
                        (x + t * span * 0.5 + 0.1, s * 0.293, z + 0.07),
                        0.046,
                    )


def roof(site, web, label, x, eave, w, d, length, rise, kick):
    swept(
        site,
        label,
        web,
        x,
        0,
        eave,
        (w, d),
        (length, 0.195),
        rise,
        kick,
        tile="roofGold",
        ridge="bronze",
        soffit="timber",
        fascia="vermilion",
        thickness=0.183,
        wing=1 if x > 0 else -1 if x < 0 else 0,
        pitch=0.175,
    )
    spine = site.part(label + " · 正脊与鸱吻", "roofGold")
    z = eave + rise
    slab(spine, x, 0, length + 0.17, 0.271, z - 0.18, z + 0.145)
    for s in (-1, 1):
        if x * s < 0:
            continue
        c = x + s * (length * 0.5 - 0.108)
        profile = [
            (-0.308, 0.019),
            (0.139, -0.11),
            (0.182, 0.223),
            (0.25, 0.45),
            (0.136, 0.526),
            (0.013, 0.472),
            (-0.089, 0.383),
            (0.023, 0.285),
            (-0.179, 0.248),
        ]
        form = [(c + s * u, z + h) for u, h in profile]
        elevation_prism(spine, form if s > 0 else form[::-1], -0.151, 0.151)
        if not web:
            slab(spine, c - s * 0.166, 0, 0.415, 0.396, z + 0.03, z + 0.202)


def build(web=False):
    site = Assembly("三楚一楼")
    posts(site, web)
    frame(site, web, 0, 2 * INNER, 5.042, 7.922, True)
    roof(site, web, "明间", 0, 9.155, 10.32, 4.28, 5.676, 1.207, 1.21)
    for side, phrase in ((0, "三楚一樓"), (2, "江山入畫")):
        tablet(
            site,
            web,
            phrase,
            (0, -0.568, 6.488),
            3.98,
            1.761,
            side=side,
            face="enamelWhite",
            trim="vermilion",
            letters="plaqueGold",
        )
    for s in (-1, 1):
        frame(site, web, s * (INNER + OUTER) / 2, OUTER - INNER, 4.03, 6.043, False)
        roof(site, web, "次间", s * 6.395, 7.124, 6.749, 3.617, 3.804, 0.924, 0.97)

    tie = site.part("檐下 · 檩枋", "timber")
    slab(tie, 0, 0, 7.64, 2.38, 8.935, 9.362)
    for s in (-1, 1):
        slab(tie, s * 5.77, 0, 5.27, 1.905, 6.926, 7.068)
        slab(tie, s * 5.85, 0, 4.496, 1.699, 7.011, 7.309)

    for main in [True, False]:
        unit = Assembly("三楚一楼 / 斗栱")
        h = 0.932 if main else 0.798
        dougong(unit.part("出跳 · 承檐", "ink"), 0, 0, 0, h, web)
        slab(unit.part("拱眼壁 · 青绿", "glaze"), 0, 0, 0.614, 0.67, h * 0.284, h * 0.392)
        n = 8 if main else 6
        count = [0] if main else [-5.685, 5.685]
        copies = [
            placement(
                (x + (i - (n - 1) / 2) * (0.868 if main else 0.787), sy * 0.52, 8.064 if main else 6.172)
            )
            for x in count
            for i in range(n)
            for sy in (-1, 1)
        ]
        for part in unit.parts.values():
            part.instance(copies)
    parts = site.finish()
    if not web:
        # Darken the relief over white enamel. The other landmarks use gilt over black lacquer.
        for obj in parts:
            if obj["ink_material"] == "plaqueGold":
                mat = obj.data.materials[0].copy()
                obj.data.materials[0] = mat
                mat.diffuse_color = (0.687, 0.323, 0.043, 1)
                mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = mat.diffuse_color
    return parts
