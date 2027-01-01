"""黄鹤归来 · west forecourt Guihe Pool bronze sculpture (faces -Y west).

Sculptors: 刘政德、李正文 (designed 1982, cast 1985; pure brass 5.1 m tall, 3.8 t).
References: 《黄鹤楼设计纪事》 figs. 4-1-17 & 4-1-18, Wikimedia Commons P1040890 /
VM 4743, and local Tripo H3.5 multiview scan (park_cranes-multiview.glb).

Compass alignment (web placement yaw = -pi/2 turns Blender -Y west toward 三楚一楼):
- Tortoise faces -Y (west); tall crane stands on +X (south), short crane on -X (north).
- Origin (0, 0, 0) sits at the bottom center of the lake-rock islet (Guihe Pool bed).
- Rectangular bronze plinth spans local Z = 0.28..0.58; the 5.10 m statue rises from
  Z = 0.36 to Z = 5.46 (crown of the tall crane), matching the real sculpture height.
- Tall crane's bent right leg crosses forward to tread directly on the serpent's raised
  head; the serpent coils in an S-shaped crossing loop across the rear carapace.
"""

from math import cos, pi, sin, tau

from mathutils import Vector

from gardens import Assembly, loft

REFERENCE = (5.10, 0, (0.0, 0.0, 0.36))
DIRECTION = (-0.48, -1.0, 0.20)
BACKDROP = (0.76, 0.72, 0.62, 1)
SUN = (0.58, 0.45, -1.0)
EXPOSURE = -0.10
DETAILS = (
    ("base", "玄龟盘蛇与足踏蛇首", (0.0, -0.05, 1.38), (0.68, -1.0, 0.36), 3.15),
    ("back", "龟背盘蛇与双鹤翼羽", (0.0, 0.15, 2.38), (0.28, 1.0, 0.34), 4.95),
)

# Statue base sits on a stepped rectangular bronze plinth embedded in the rock islet.
Z_BASE = 0.36
PLINTH_TOP = 0.22  # local height above Z_BASE (world Z = 0.58)

# Tortoise carapace geometry (shared so crane feet & serpent coil seat with zero gap).
SHELL_CY = 0.08
SHELL_RX = 0.64
SHELL_RY = 0.82
SHELL_RIM_Z = 0.64
SHELL_TOP_Z = 1.135


def carapace_z(x, y):
    """Return local Z on the upper domed carapace for any point (x, y)."""
    u = x / SHELL_RX
    v = (y - SHELL_CY) / SHELL_RY
    r2 = u * u + v * v
    if r2 >= 1.0:
        return SHELL_RIM_Z
    return SHELL_RIM_Z + (SHELL_TOP_Z - SHELL_RIM_Z) * (1.0 - r2) ** 0.56


def _catmull_rom(controls, subdiv=2):
    """Smoothly subdivide a sequence of (pos, rx, ry) tuples via Catmull-Rom spline."""
    if subdiv <= 1 or len(controls) < 2:
        return [(Vector(p), rx, ry) for p, rx, ry in controls]
    pts = [Vector(p) for p, _, _ in controls]
    rxs = [rx for _, rx, _ in controls]
    rys = [ry for _, _, ry in controls]
    n = len(pts)

    def sample(arr, i, t):
        p0 = arr[max(0, i - 1)]
        p1 = arr[i]
        p2 = arr[min(n - 1, i + 1)]
        p3 = arr[min(n - 1, i + 2)]
        t2, t3 = t * t, t * t * t
        return 0.5 * (
            (2.0 * p1)
            + (-p0 + p2) * t
            + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
            + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
        )

    out = []
    for i in range(n - 1):
        for s in range(subdiv):
            t = s / subdiv
            out.append((sample(pts, i, t), max(0.006, sample(rxs, i, t)), max(0.006, sample(rys, i, t))))
    out.append((pts[-1], rxs[-1], rys[-1]))
    return out


def _ease_bends(samples, tangents):
    """Spread tight turns across the nape and haunch so inner rings stay apart."""
    # A ring of radius r travels up to r * angle along the inside of the bend.
    limits = [(q - p).length / max(rx, ry, sx, sy)
              for (p, rx, ry), (q, sx, sy) in zip(samples, samples[1:])]
    if all(a.angle(b) <= limit for a, b, limit in zip(tangents, tangents[1:], limits)):
        return
    # Reserve 30% of each chord for clearance and share the turn between both rings.
    for _ in range(4):
        for order in (range(len(limits)), reversed(range(len(limits)))):
            for i in order:
                a, b = tangents[i:i + 2]
                turn = a.angle(b)
                limit = .70 * limits[i]
                if turn > limit:
                    fraction = 0.5 * (1 - limit / turn)
                    tangents[i] = a.slerp(b, fraction)
                    tangents[i + 1] = b.slerp(a, fraction)


def _sweep(part, controls, sides=10, subdiv=1, up_hint=(0, 1, 0), cap=True):
    """Sweep a closed tapered section along a 3D centerline using a Bishop frame."""
    samples = _catmull_rom(controls, subdiv)
    points = [p + Vector((0.0, 0.0, Z_BASE)) for p, _, _ in samples]
    n = len(points)
    tangents = []
    for i in range(n):
        t = points[min(i + 1, n - 1)] - points[max(0, i - 1)]
        if t.length_squared < 1e-10:
            t = Vector((0.0, 0.0, 1.0))
        tangents.append(t.normalized())
    _ease_bends(samples, tangents)

    hint = Vector(up_hint).normalized()
    if abs(tangents[0].dot(hint)) > 0.92:
        hint = Vector((1.0, 0.0, 0.0)) if abs(tangents[0].x) < 0.85 else Vector((0.0, 0.0, 1.0))
    side = tangents[0].cross(hint).normalized()

    rings = []
    for i, ((_, rx, ry), p, t) in enumerate(zip(samples, points, tangents)):
        if i > 0:
            rot = tangents[i - 1].rotation_difference(t)
            side = (rot @ side).normalized()
        # loft expects side × up to follow the path, including on descending legs.
        up = t.cross(side).normalized()
        rings.append([p + side * (rx * cos(j * tau / sides)) + up * (ry * sin(j * tau / sides))
                      for j in range(sides)])
    loft(part, rings, cap=cap)


def _world(pt):
    return (pt[0], pt[1], pt[2] + Z_BASE)


def _build_rock_islet(site, web):
    """Organic terraced lake rock mound grounded at world Z = 0 inside Guihe Pool."""
    rock = site.part("裸岩石跗", "stone")
    sides = 10 if web else 20
    layers = (
        [
            (0.00, 1.62, 1.98, 0.000),
            (0.18, 1.68, 2.04, 0.045),
            (0.37, 1.32, 1.72, 0.036),
            (0.45, 0.88, 1.24, 0.014),
        ]
        if web
        else [
            (0.00, 1.62, 1.98, 0.000),
            (0.14, 1.70, 2.06, 0.048),
            (0.28, 1.56, 1.92, 0.056),
            (0.39, 1.24, 1.62, 0.034),
            (0.45, 0.88, 1.24, 0.012),
        ]
    )
    rings = []
    for k, (z, rx, ry, amp) in enumerate(layers):
        row = []
        for i in range(sides):
            a = i * tau / sides
            lobe = 1.0 + 0.082 * sin(3 * a + 0.5) + 0.058 * cos(5 * a - 0.6) + 0.030 * sin(2 * a)
            if k >= len(layers) - 2:
                lobe = 0.55 + 0.45 * lobe
            dz = amp * (sin(3 * a + 0.9) + 0.65 * cos(4 * a - 0.4)) if z > 0.0 else 0.0
            row.append((rx * lobe * cos(a), ry * lobe * sin(a), z + dz))
        rings.append(row)
    loft(rock, rings)

    # Asymmetric angular lake-stone outcrops nestled around the rectangular plinth.
    boulders = [
        (-1.08, -1.04, 0.44, 0.54, 0.50, 0.35),
        (1.06, -0.84, 0.40, 0.48, 0.46, -0.50),
        (-1.12, 0.88, 0.48, 0.58, 0.54, 0.85),
        (1.08, 1.02, 0.44, 0.52, 0.51, -0.30),
    ]
    if not web:
        boulders.extend([
            (0.14, -1.52, 0.54, 0.38, 0.40, 0.15),
            (-0.18, 1.54, 0.56, 0.42, 0.43, -0.25),
            (1.28, 0.12, 0.42, 0.50, 0.38, 0.22),
            (-1.30, -0.06, 0.44, 0.52, 0.42, -0.18),
        ])
    bsides = 5 if web else 9
    bsteps = ((0.0, 1.0), (0.48, 1.04), (1.0, 0.44)) if web else ((0.0, 0.98), (0.34, 1.09), (0.72, 0.82), (1.0, 0.42))
    for bx, by, rx, ry, h, yaw in boulders:
        ca, sa = cos(yaw), sin(yaw)
        b_rings = []
        for frac, sc in bsteps:
            ring = []
            for j in range(bsides):
                ang = j * tau / bsides
                r = 1.0 + 0.16 * sin(2 * ang + bx * 2.1) + 0.10 * cos(3 * ang + by * 1.7)
                lx = rx * sc * r * cos(ang)
                ly = ry * sc * r * sin(ang)
                ring.append((bx + lx * ca - ly * sa, by + lx * sa + ly * ca, frac * h))
            b_rings.append(ring)
        loft(rock, b_rings)


def _build_bronze_plinth(site, web):
    """Stepped rectangular bronze plinth seated solidly into the rock mound."""
    plinth = site.part("矩形铜座", "bronze")
    # Buried lower skirt ensures zero floating gap on irregular lake stone.
    plinth.box(_world((0.0, 0.0, 0.01)), (1.42, 2.18, 0.18))
    # Upper stepped plinth collar (world Z = 0.46..0.58).
    loft(
        plinth,
        [
            [
                _world((-0.69, -1.06, 0.10)),
                _world((0.69, -1.06, 0.10)),
                _world((0.69, 1.06, 0.10)),
                _world((-0.69, 1.06, 0.10)),
            ],
            [
                _world((-0.66, -1.03, 0.16)),
                _world((0.66, -1.03, 0.16)),
                _world((0.66, 1.03, 0.16)),
                _world((-0.66, 1.03, 0.16)),
            ],
            [
                _world((-0.65, -1.02, PLINTH_TOP)),
                _world((0.65, -1.02, PLINTH_TOP)),
                _world((0.65, 1.02, PLINTH_TOP)),
                _world((-0.65, 1.02, PLINTH_TOP)),
            ],
        ],
    )
    if not web:
        plinth.box(_world((0.0, 0.0, 0.155)), (1.35, 2.09, 0.018))


def _super_ring(cx, cy, rx, ry, z, sides, power=0.88):
    ring = []
    for i in range(sides):
        a = i * tau / sides
        c, s = cos(a), sin(a)
        ux = (1.0 if c >= 0 else -1.0) * (abs(c) ** power)
        uy = (1.0 if s >= 0 else -1.0) * (abs(s) ** power)
        ring.append(_world((cx + rx * ux, cy + ry * uy, z)))
    return ring


def _build_tortoise(site, web):
    """Heroic Xuanwu tortoise: recessed dark torso, thin bronze carapace rim, raised head."""
    body = site.part("玄龟 · 甲壳、头与四足", "glaze")
    rim = site.part("玄龟 · 腹甲逸缘", "bronze")
    detail = site.part("玄龟 · 甲纹与眼", "shadow")

    sides = 14 if web else 36
    # Recessed dark bronze underbelly/plastron resting squarely on the plinth top.
    loft(
        body,
        [
            _super_ring(0.0, SHELL_CY, 0.50, 0.64, PLINTH_TOP - 0.01, sides, 0.80),
            _super_ring(0.0, SHELL_CY, 0.54, 0.68, 0.40, sides, 0.82),
            _super_ring(0.0, SHELL_CY, 0.60, 0.77, 0.55, sides, 0.84),
        ],
    )

    # Crisp thin bronze abdominal margin collar framing the lower edge of the carapace.
    loft(
        rim,
        [
            _super_ring(0.0, SHELL_CY, 0.605, 0.78, 0.535, sides, 0.84),
            _super_ring(0.0, SHELL_CY, 0.685, 0.865, 0.585, sides, 0.85),
            _super_ring(0.0, SHELL_CY, 0.692, 0.872, 0.625, sides, 0.85),
            _super_ring(0.0, SHELL_CY, 0.648, 0.828, 0.665, sides, 0.86),
        ],
    )

    # Domed carapace built directly from carapace_z(x, y).
    profile = (
        [
            (0.955, 0.595),
            (1.000, SHELL_RIM_Z),
            (0.880, carapace_z(SHELL_RX * 0.880, SHELL_CY)),
            (0.680, carapace_z(SHELL_RX * 0.680, SHELL_CY)),
            (0.420, carapace_z(SHELL_RX * 0.420, SHELL_CY)),
            (0.180, carapace_z(SHELL_RX * 0.180, SHELL_CY)),
        ]
        if web
        else [
            (0.955, 0.595),
            (1.000, SHELL_RIM_Z),
            (0.955, carapace_z(SHELL_RX * 0.955, SHELL_CY)),
            (0.860, carapace_z(SHELL_RX * 0.860, SHELL_CY)),
            (0.710, carapace_z(SHELL_RX * 0.710, SHELL_CY)),
            (0.510, carapace_z(SHELL_RX * 0.510, SHELL_CY)),
            (0.280, carapace_z(SHELL_RX * 0.280, SHELL_CY)),
            (0.120, carapace_z(SHELL_RX * 0.120, SHELL_CY)),
        ]
    )
    loft(
        body,
        [_super_ring(0.0, SHELL_CY, SHELL_RX * f, SHELL_RY * f, z, sides, 0.88) for f, z in profile],
    )

    # Subtle recessed collar band along the outer carapace bevel.
    rc = 12 if web else 28
    collar = [
        (
            SHELL_RX * 0.958 * (1.0 if cos(a) >= 0 else -1.0) * abs(cos(a)) ** 0.88,
            SHELL_CY + SHELL_RY * 0.958 * (1.0 if sin(a) >= 0 else -1.0) * abs(sin(a)) ** 0.88,
            carapace_z(
                SHELL_RX * 0.958 * (1.0 if cos(a) >= 0 else -1.0) * abs(cos(a)) ** 0.88,
                SHELL_CY + SHELL_RY * 0.958 * (1.0 if sin(a) >= 0 else -1.0) * abs(sin(a)) ** 0.88,
            ) + 0.008,
        )
        for i in range(rc)
        for a in [i * tau / rc]
    ]
    collar.append(collar[0])
    _sweep(detail, [(p, 0.014, 0.013) for p in collar], sides=4, up_hint=(0, 0, 1))

    # Evenly arched scute ribs hugging carapace_z closely (zero poking!).
    rib_count = 6 if web else 8
    for i in range(rib_count):
        a = (i + 0.5) * tau / rib_count
        c, s = cos(a), sin(a)
        ux = (1.0 if c >= 0 else -1.0) * abs(c) ** 0.88
        uy = (1.0 if s >= 0 else -1.0) * abs(s) ** 0.88
        pts = [
            (
                (
                    SHELL_RX * f * ux,
                    SHELL_CY + SHELL_RY * f * uy,
                    carapace_z(SHELL_RX * f * ux, SHELL_CY + SHELL_RY * f * uy) + 0.005,
                ),
                0.011,
                0.009,
            )
            for f in (0.94, 0.78, 0.62, 0.46)
        ]
        _sweep(detail, pts, sides=4, up_hint=(0, 0, 1))

    if not web:
        # Key-fret border bosses around the lower shell rim (as in 《黄鹤归来》 cast relief).
        for i in range(20):
            a = i * tau / 20
            c, s = cos(a), sin(a)
            ux = (1.0 if c >= 0 else -1.0) * abs(c) ** 0.86
            uy = (1.0 if s >= 0 else -1.0) * abs(s) ** 0.86
            detail.box(
                _world((SHELL_RX * 0.992 * ux, SHELL_CY + SHELL_RY * 0.992 * uy, SHELL_RIM_Z + 0.016)),
                (0.056, 0.020, 0.036),
                a + pi / 2,
            )

    # Proud sculpted Xuanwu head facing -Y (west), with brow ridge, cheek ruff & lower jaw.
    neck_sides = 8 if web else 14
    _sweep(
        body,
        [
            ((0.0, -0.50, 0.46), 0.25, 0.16),
            ((-0.005, -0.70, 0.50), 0.20, 0.14),
            ((-0.008, -0.84, 0.63), 0.18, 0.15),
            ((-0.008, -0.92, 0.74), 0.20, 0.145),
            ((-0.008, -1.02, 0.79), 0.155, 0.112),
            ((-0.008, -1.09, 0.78), 0.088, 0.068),
        ],
        sides=neck_sides,
        subdiv=1 if web else 2,
        up_hint=(0, 0, 1),
    )
    if not web:
        # Sculpted upper snout crown & dragon cheek ruff collar.
        _sweep(
            body,
            [
                ((-0.008, -0.90, 0.81), 0.13, 0.075),
                ((-0.008, -1.01, 0.835), 0.105, 0.052),
                ((-0.008, -1.08, 0.805), 0.065, 0.036),
            ],
            sides=10,
            subdiv=2,
            up_hint=(0, 0, 1),
        )
        _sweep(
            body,
            [
                ((-0.185, -0.78, 0.62), 0.055, 0.048),
                ((-0.008, -0.88, 0.56), 0.072, 0.050),
                ((0.170, -0.78, 0.62), 0.055, 0.048),
            ],
            sides=9,
            subdiv=2,
            up_hint=(0, 0, 1),
        )
    # Expressive side eyes and subtle mouth crease.
    for sx in (-1, 1):
        detail.box(_world((-0.008 + sx * 0.145, -0.965, 0.815)), (0.042, 0.052, 0.034))
    detail.box(_world((-0.008, -1.045, 0.750)), (0.165, 0.065, 0.013))

    # Four stout sculpted pillar legs tucked cleanly into the recessed torso, flat on plinth.
    leg_sides = 6 if web else 12
    for sx in (-1, 1):
        _sweep(
            body,
            [
                ((sx * 0.34, -0.38, 0.50), 0.195, 0.155),
                ((sx * 0.48, -0.56, 0.43), 0.170, 0.140),
                ((sx * 0.47, -0.68, 0.30), 0.152, 0.132),
                ((sx * 0.46, -0.77, PLINTH_TOP + 0.008), 0.148, 0.128),
            ],
            sides=leg_sides,
            subdiv=1 if web else 2,
            up_hint=(0, 1, 0),
        )
        _sweep(
            body,
            [
                ((sx * 0.34, 0.48, 0.52), 0.195, 0.155),
                ((sx * 0.48, 0.66, 0.43), 0.168, 0.140),
                ((sx * 0.47, 0.74, 0.30), 0.150, 0.130),
                ((sx * 0.46, 0.79, PLINTH_TOP + 0.008), 0.144, 0.124),
            ],
            sides=leg_sides,
            subdiv=1 if web else 2,
            up_hint=(0, 1, 0),
        )
        if web:
            # Crisp broad clawed paw pad on plinth top (compact & clean silhouette).
            body.box(_world((sx * 0.46, -0.84, PLINTH_TOP + 0.042)), (0.28, 0.19, 0.084))
            body.box(_world((sx * 0.46, 0.86, PLINTH_TOP + 0.040)), (0.27, 0.17, 0.080))
        else:
            for ci in (-1.2, -0.4, 0.4, 1.2):
                cx0 = sx * 0.46 + ci * 0.056
                _sweep(
                    body,
                    [
                        ((cx0, -0.77, PLINTH_TOP + 0.055), 0.032, 0.034),
                        ((cx0 + sx * 0.01, -0.94, PLINTH_TOP + 0.022), 0.018, 0.020),
                    ],
                    sides=7,
                    up_hint=(0, 0, 1),
                )
                rx0 = sx * 0.46 + ci * 0.048
                _sweep(
                    body,
                    [
                        ((rx0, 0.79, PLINTH_TOP + 0.052), 0.030, 0.032),
                        ((rx0 + sx * 0.015, 0.92, PLINTH_TOP + 0.022), 0.017, 0.019),
                    ],
                    sides=7,
                    up_hint=(0, 0, 1),
                )

    # Curled tortoise tail tucked between the rear feet above the plinth.
    _sweep(
        body,
        [
            ((0.0, 0.76, 0.46), 0.132, 0.102),
            ((0.0, 0.95, 0.39), 0.088, 0.070),
            ((-0.07, 0.99, 0.30), 0.050, 0.042),
            ((-0.13, 0.92, 0.25), 0.022, 0.020),
        ],
        sides=6 if web else 10,
        subdiv=1 if web else 2,
        up_hint=(0, 0, 1),
    )


def _build_serpent(site, web):
    """Sinuous serpent: raised head in front, flank sweep on -X, S-crossing coil behind."""
    snake = site.part("伏蛇 · 龟背盘环、扬首", "glaze")
    detail = site.part("伏蛇 · 眼线", "shadow")

    def on_shell(x, y, r, dz=0.0):
        return (x, y, carapace_z(x, y) + r * 0.76 + dz)

    head_center = (-0.01, -0.42, 1.405)
    head_rx, head_ry = 0.106, 0.068
    foot_contact = (head_center[0], head_center[1] - 0.01, head_center[2] + head_ry * 0.84)

    coil = [
        ((-0.01, -0.60, 1.375), 0.028, 0.020),
        ((-0.01, -0.52, 1.398), 0.084, 0.052),
        (head_center, head_rx, head_ry),
        ((-0.01, -0.32, 1.355), 0.074, 0.056),
        ((-0.02, -0.25, 1.240), 0.062, 0.056),
        ((-0.11, -0.17, 1.135), 0.066, 0.060),
        (on_shell(-0.30, -0.02, 0.066, -0.01), 0.070, 0.062),
        (on_shell(-0.46, 0.22, 0.068), 0.076, 0.064),
        (on_shell(-0.48, 0.50, 0.068), 0.078, 0.064),
        (on_shell(-0.34, 0.72, 0.066), 0.076, 0.062),
        (on_shell(-0.02, 0.80, 0.066), 0.078, 0.064),
        (on_shell(0.32, 0.72, 0.064), 0.074, 0.062),
        (on_shell(0.49, 0.50, 0.062), 0.070, 0.058),
        (on_shell(0.44, 0.30, 0.060), 0.066, 0.056),
        (on_shell(0.24, 0.30, 0.058), 0.064, 0.054),
        (on_shell(0.05, 0.45, 0.058), 0.062, 0.052),
        (on_shell(-0.15, 0.59, 0.056, 0.018), 0.058, 0.048),
        (on_shell(-0.33, 0.52, 0.050, 0.052), 0.052, 0.044),
        (on_shell(-0.26, 0.42, 0.046, 0.072), 0.046, 0.038),
        (on_shell(-0.02, 0.50, 0.040, 0.078), 0.038, 0.032),
        (on_shell(0.21, 0.56, 0.030, 0.068), 0.028, 0.024),
        (on_shell(0.34, 0.50, 0.020, 0.030), 0.016, 0.014),
    ]
    _sweep(snake, coil, sides=6 if web else 14, subdiv=1 if web else 3, up_hint=(0, 0, 1))

    for sx in (-1, 1):
        detail.box(_world((head_center[0] + sx * 0.078, -0.495, 1.425)), (0.028, 0.040, 0.024))

    return foot_contact


def _place_toes(part, origin, angles_and_lens, z_fn, radius=0.020, sides=4):
    """Build splayed crane toes resting directly on a surface height function z_fn(x, y)."""
    ox, oy, oz = origin
    for ang, length, mid_lift in angles_and_lens:
        dx, dy = sin(ang), -cos(ang)
        mx, my = ox + dx * length * 0.52, oy + dy * length * 0.52
        tx, ty = ox + dx * length, oy + dy * length
        _sweep(
            part,
            [
                ((ox, oy, oz), radius * 1.12, radius * 0.92),
                ((mx, my, z_fn(mx, my) + mid_lift), radius * 0.80, radius * 0.68),
                ((tx, ty, z_fn(tx, ty) + radius * 0.42), radius * 0.45, radius * 0.40),
            ],
            sides=sides,
            up_hint=(0, 0, 1),
        )


def _add_wing(wing, crease, pose, side, span_z, rear_y, wing_flare, web):
    """Sculpted folded crane wing shield smoothly tucked into shoulders with layered plumage."""
    sides = 6 if web else 12
    subdiv = 1 if web else 2
    # Tapered front shoulder tucks cleanly inside the torso so no blocky edge protrudes.
    _sweep(
        wing,
        [
            (pose(side * 0.085, 0.00, span_z[0] + 0.03), 0.024, 0.068),
            (pose(side * (0.175 + wing_flare * 0.7), 0.14, span_z[1]), 0.068, 0.185),
            (pose(side * (0.195 + wing_flare), 0.31, span_z[2]), 0.072, 0.215),
            (pose(side * (0.165 + wing_flare * 0.85), rear_y * 0.80, span_z[3]), 0.056, 0.175),
            (pose(side * (0.095 + wing_flare * 0.40), rear_y * 0.96, span_z[4]), 0.028, 0.078),
        ],
        sides=sides,
        subdiv=subdiv,
        up_hint=(0, 1, 0),
    )
    # Sculpted overlapping primary & secondary feather blades swept tightly along the wing contour.
    count = 2 if web else 6
    fsides = 4 if web else 7
    for i in range(count):
        t = i / max(1, count - 1)
        fx = side * (0.160 - 0.078 * t + wing_flare * (0.82 - 0.50 * t))
        fy_top = 0.24 + 0.08 * t
        fy_bot = rear_y * (0.88 + 0.09 * (1.0 - t))
        fz_top = span_z[2] - 0.08 * t
        fz_bot = span_z[4] - 0.09 * (1.0 - abs(2 * t - 1))
        _sweep(
            wing,
            [
                (pose(fx, fy_top, fz_top), 0.018, 0.060),
                (pose(fx * 0.94, (fy_top + fy_bot) * 0.52, (fz_top + fz_bot) * 0.50), 0.019, 0.064),
                (pose(fx * 0.78, fy_bot, fz_bot), 0.010, 0.032),
            ],
            sides=fsides,
            up_hint=(0, 1, 0),
        )
    # Central swept tail-feather fan bridging the lower rear gap between left/right wings.
    if side == -1:
        _sweep(
            wing,
            [
                (pose(0.0, 0.24, span_z[2] - 0.14), 0.085, 0.055),
                (pose(0.0, 0.40, span_z[3] - 0.04), 0.076, 0.048),
                (pose(0.0, rear_y * 0.90, span_z[4] + 0.03), 0.045, 0.026),
            ],
            sides=5 if web else 8,
            up_hint=(0, 1, 0),
        )
        # Subtle recessed spine groove flush inside the back plumage (never floating).
        _sweep(
            crease,
            [
                (pose(0.0, 0.22, span_z[2] + 0.05), 0.010, 0.010),
                (pose(0.0, 0.34, span_z[3] + 0.10), 0.009, 0.009),
            ],
            sides=4,
            up_hint=(0, 1, 0),
        )


def _build_tall_crane(site, snake_foot_anchor, web):
    """Tall southern crane (+X): right foot bent forward gripping the raised snake head."""
    body = site.part("高鹤 · 躯身、挽颈与双足", "glaze")
    wing = site.part("高鹤 · 层叠翼羽", "steel")
    detail = site.part("高鹤 · 眼线与羽隙", "shadow")

    bx, by, yaw = 0.155, 0.13, -0.10

    def pose(u, v, z):
        ca, sa = cos(yaw), sin(yaw)
        return (bx + u * ca - v * sa, by + u * sa + v * ca, z)

    # ONE continuous organic loft from lower tail/rump -> torso -> S-neck -> head!
    # Eliminates any seam or shoulder step between torso and neck.
    torso_neck = [
        (pose(0.0, 0.42, 2.48), 0.078, 0.095),
        (pose(0.0, 0.24, 2.66), 0.168, 0.205),
        (pose(0.0, 0.08, 2.94), 0.212, 0.252),
        (pose(0.0, -0.04, 3.28), 0.210, 0.242),
        (pose(0.0, -0.08, 3.58), 0.172, 0.194),
        (pose(0.0, -0.08, 3.82), 0.118, 0.128),
        ((0.140, -0.14, 4.00), 0.084, 0.092),
        ((0.128, -0.30, 4.26), 0.064, 0.070),
        ((0.128, -0.30, 4.56), 0.056, 0.062),
        ((0.124, -0.26, 4.82), 0.060, 0.064),
        ((0.112, -0.29, 4.99), 0.082, 0.084),
        ((0.065, -0.32, 5.02), 0.074, 0.072),
        ((0.015, -0.35, 4.97), 0.050, 0.048),
    ]
    _sweep(body, torso_neck, sides=9 if web else 16, subdiv=1 if web else 2, up_hint=(0, 1, 0))

    # Tapered pointed bill glancing gracefully over the short crane's crown with clear breathing gap.
    _sweep(
        body,
        [
            ((0.020, -0.345, 4.975), 0.043, 0.040),
            ((-0.145, -0.420, 4.885), 0.025, 0.023),
            ((-0.315, -0.500, 4.785), 0.009, 0.009),
        ],
        sides=5 if web else 10,
        up_hint=(0, 0, 1),
    )
    for sx in (-1, 1):
        detail.box(_world((0.078 + sx * 0.046, -0.325 + sx * 0.046, 5.005)), (0.026, 0.032, 0.022), -0.75)

    for side in (-1, 1):
        _add_wing(wing, detail, pose, side, (3.62, 3.38, 2.96, 2.58, 2.28), 0.56, 0.018, web)

    # Standing LEFT leg (outer south side +X) — thigh tucked cleanly inside plump lower belly!
    foot_l_xy = (0.20, -0.02)
    foot_l_z = carapace_z(*foot_l_xy) + 0.012
    leg_sides = 5 if web else 10
    _sweep(
        body,
        [
            ((0.205, 0.14, 2.86), 0.072, 0.088),
            ((0.205, 0.08, 2.56), 0.076, 0.090),
            ((0.202, 0.01, 2.28), 0.050, 0.056),
            ((0.200, -0.01, 1.98), 0.044, 0.048),
            ((0.200, -0.02, 1.48), 0.034, 0.036),
            ((foot_l_xy[0], foot_l_xy[1], foot_l_z + 0.018), 0.038, 0.042),
        ],
        sides=leg_sides,
        subdiv=1,
        up_hint=(0, 1, 0),
    )
    _place_toes(
        body,
        (foot_l_xy[0], foot_l_xy[1], foot_l_z + 0.024),
        [(-0.46, 0.21, 0.014), (0.0, 0.25, 0.016), (0.48, 0.21, 0.014), (pi, 0.11, 0.012)],
        carapace_z,
        radius=0.020,
        sides=4 if web else 7,
    )

    # Bent RIGHT leg crossing forward-inward to step directly onto the raised snake head.
    sx, sy, sz = snake_foot_anchor
    _sweep(
        body,
        [
            ((0.095, 0.12, 2.82), 0.068, 0.084),
            ((0.085, 0.06, 2.52), 0.072, 0.086),
            ((0.072, 0.01, 2.26), 0.048, 0.054),
            ((0.048, -0.05, 1.95), 0.043, 0.047),
            ((0.020, -0.22, 1.72), 0.033, 0.036),
            ((sx, sy + 0.04, sz + 0.075), 0.032, 0.034),
            ((sx, sy, sz + 0.012), 0.036, 0.036),
        ],
        sides=leg_sides,
        subdiv=1 if web else 2,
        up_hint=(0, 1, 0),
    )
    for dx_off, dy_off, dz_drop in ((-0.070, -0.095, 0.048), (0.0, -0.115, 0.042), (0.070, -0.095, 0.048)):
        _sweep(
            body,
            [
                ((sx, sy, sz + 0.018), 0.020, 0.018),
                ((sx + dx_off * 0.55, sy + dy_off * 0.55, sz + 0.008), 0.016, 0.015),
                ((sx + dx_off, sy + dy_off, sz - dz_drop), 0.010, 0.010),
            ],
            sides=4 if web else 7,
            up_hint=(0, 0, 1),
        )


def _build_short_crane(site, web):
    """Short northern crane (-X): stands straight facing west beside the tall crane."""
    body = site.part("低鹤 · 躯身、挽颈与双足", "glaze")
    wing = site.part("低鹤 · 层叠翼羽", "steel")
    detail = site.part("低鹤 · 眼线与羽隙", "shadow")

    bx, by, yaw = -0.285, 0.21, 0.05

    def pose(u, v, z):
        ca, sa = cos(yaw), sin(yaw)
        return (bx + u * ca - v * sa, by + u * sa + v * ca, z)

    # Continuous torso -> neck -> head loft for silky organic cast-bronze flow.
    torso_neck = [
        (pose(0.0, 0.34, 2.38), 0.072, 0.088),
        (pose(0.0, 0.16, 2.60), 0.148, 0.180),
        (pose(0.0, 0.02, 2.86), 0.184, 0.216),
        (pose(0.0, -0.06, 3.16), 0.178, 0.206),
        (pose(0.0, -0.10, 3.44), 0.136, 0.152),
        ((-0.292, 0.04, 3.60), 0.098, 0.104),
        ((-0.308, -0.10, 3.80), 0.072, 0.078),
        ((-0.328, -0.14, 4.04), 0.056, 0.060),
        ((-0.340, -0.07, 4.26), 0.052, 0.056),
        ((-0.342, -0.12, 4.44), 0.066, 0.070),
        ((-0.340, -0.18, 4.495), 0.072, 0.068),  # crown ~4.56 local (4.92 world)
        ((-0.338, -0.24, 4.455), 0.046, 0.042),
    ]
    _sweep(body, torso_neck, sides=9 if web else 16, subdiv=1 if web else 2, up_hint=(0, 1, 0))

    _sweep(
        body,
        [
            ((-0.338, -0.23, 4.455), 0.040, 0.036),
            ((-0.335, -0.43, 4.380), 0.023, 0.021),
            ((-0.330, -0.62, 4.305), 0.008, 0.009),
        ],
        sides=5 if web else 10,
        up_hint=(0, 0, 1),
    )
    for sx in (-1, 1):
        detail.box(_world((-0.340 + sx * 0.056, -0.21, 4.485)), (0.022, 0.034, 0.020))

    for side in (-1, 1):
        _add_wing(wing, detail, pose, side, (3.42, 3.16, 2.82, 2.48, 2.20), 0.46, 0.008, web)

    leg_sides = 5 if web else 10
    for lx in (-0.345, -0.205):
        ly = 0.175
        fz = carapace_z(lx, ly) + 0.012
        _sweep(
            body,
            [
                ((lx, ly + 0.08, 2.74), 0.062, 0.074),
                ((lx, ly + 0.04, 2.46), 0.066, 0.076),
                ((lx, ly + 0.01, 2.22), 0.044, 0.050),
                ((lx, ly, 1.90), 0.038, 0.042),
                ((lx, ly, 1.44), 0.030, 0.032),
                ((lx, ly, fz + 0.016), 0.034, 0.036),
            ],
            sides=leg_sides,
            subdiv=1,
            up_hint=(0, 1, 0),
        )
        _place_toes(
            body,
            (lx, ly, fz + 0.022),
            [(-0.42, 0.19, 0.012), (0.0, 0.22, 0.014), (0.42, 0.19, 0.012), (pi, 0.09, 0.010)],
            carapace_z,
            radius=0.018,
            sides=4 if web else 7,
        )


def build(web=False):
    site = Assembly("黄鹤归来")
    _build_rock_islet(site, web)
    _build_bronze_plinth(site, web)
    _build_tortoise(site, web)
    snake_foot_anchor = _build_serpent(site, web)
    _build_tall_crane(site, snake_foot_anchor, web)
    _build_short_crane(site, web)

    objects = site.finish()
    # Smooth curved cast-bronze forms; batched by material keeps web b64 compact.
    for obj in objects:
        if obj.get("ink_material") in ("glaze", "steel"):
            for poly in obj.data.polygons:
                poly.use_smooth = len(poly.vertices) == 4
    return objects
