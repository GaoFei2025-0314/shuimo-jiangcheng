"""中山公园 · 受降堂

The eastern wall of the 34 × 12 m hall has seven openings, with three
doors. Register the door wall of the scan, ignoring the isolated canopy
behind it. Eaves, piers and sign are scaled against the front photograph.
The rear windows are inferred from the same bay spacing.
"""
from gardens import Assembly, flight, slab
from tower import raised_inscription, upright


REFERENCE = (40.6, 143, (-1.7, 2.5, .37))
DIRECTION = (-.44, -1, .33)
SUN = (.59, .74, -1)
DETAILS = (
    ("table", "门楣 · 木匾与菱格", (0, -6.13, 3.79), (-.235, -1, .055), 5.45),
    ("endwall", "山墙 · 灰瓦与封檐", (12.91, -4.28, 4.176), (.66, -1, .51), 12.8),
)
BAY = 4.54


def joinery(site, web, x, side, door):
    """Recess the casements behind the outer render."""
    y = 5.878 * side
    frame = site.part("门窗 · 木框", "qcScreen")
    panel = site.part("门窗 · 玻璃", "deepGlass")
    sill = site.part("门窗 · 石槛", "cityBrick")
    w = 1.53 if door else 1.46
    lo, hi = (.42 if door else 1.18), 3.31
    slab(frame, x, y, w, .16, lo, hi)
    slab(panel, x, y + .074 * side, w - .146, .042, lo + (.56 if door else .087), hi - .09)
    if not door:
        slab(sill, x, side * 5.98, w + .16, .35, lo - .096, lo + .003)
    for z in ([2.81] if web else [2.14, 2.81] + ([.995] if door else [])):
        slab(frame, x, y + .10 * side, w, .045, z - .029, z + .029)
    slab(frame, x, y + .098 * side, .074, .062, lo + .019, hi)
    if web:
        return
    for dx in (-.36, .36):
        slab(frame, x + dx, y + .098 * side, .032, .038, lo + (.58 if door else .08), hi)
        if door:
            slab(frame, x + dx, y + .098 * side, .52, .05, lo + .08, lo + .45)
            slab(site.part("门扇 · 铜把手", "oldOchre"), x + dx*.32,
                 y + .129 * side, .039, .07, 1.33, 1.68)
    if not door:
        # Fine outer grille. Keep the pattern subordinate to the deep reveal.
        bars = site.part("窗格 · 细棂", "shadow")
        for i in range(-4, 5):
            slab(bars, x+i*.144, y + .133*side, .017, .025, lo + .04, hi - .045)
        for z in (1.56, 2.16, 2.76):
            slab(bars, x, y + .136*side, w - .045, .028, z - .01, z + .01)


def board(site, web):
    teak = site.part("题匾 · 木底", "qcWood")
    rim = site.part("题匾 · 边框", "qcScreen")
    red = site.part("题匾 · 菱形底板", "redPantile")
    slab(teak, 0, -6.105, 2.84, .23, 3.942, 4.90)
    for z in (3.94, 4.89):
        slab(rim, 0, -6.224, 2.89, .045, z - .022, z + .022)
    for s in (-1, 1):
        slab(rim, s*1.406, -6.22, .041, .048, 3.94, 4.902)
    for x in (-.892, 0, .892):
        upright(red, 0, [(x-.461, 4.418), (x, 3.985), (x+.461, 4.418),
                          (x, 4.851)], -6.252, -6.211)
    if not web:
        # This is a modern, left-to-right inscription on three diamonds.
        raised_inscription(site.part("题匾 · 受降堂", "plaqueInk"), "受降堂"[::-1],
                           0, -6.255, 4.416, .892, .000476, .013)


def tile_roof(site, web):
    """Two straight tiled pitches framed by the higher end walls."""
    roof = site.part("屋顶 · 黛瓦", "qcSlate")
    ridge = site.part("屋顶 · 脊瓦", "cityRoof")
    beam = site.part("屋顶 · 木檐", "qcWood")
    end = site.part("山墙 · 白灰", "enamelWhite")
    coping = site.part("山墙 · 压顶", "cityBrick")
    # A continuous ridge at the centre of the hall, with a deeper tiled outer edge.
    z0, z1, half = 5.154, 7.55, 6.765
    end_section = [(-6.62, 4.88), (6.62, 4.88), (6.62, 5.42), (0, 7.78), (-6.62, 5.42)]
    upright(roof, 1, [(-half, z0), (0, z1), (half, z0),
                      (half, z0-.183), (0, z1-.183), (-half, z0-.183)],
            -16.63, 16.63)
    for s in (-1, 1):
        upright(end, 1, end_section, 16.80*s - .218, 16.80*s + .218)
        for t in (-1, 1):
            coping.beam((s*16.8, t*6.68, 5.43), (s*16.8, 0, 7.811), .51, .104)
        slab(beam, 0, s*6.385, 33.41, .26, 4.867, 5.161)
        if not web:
            for i in range(-29, 30):
                beam.beam((i*.563, s*5.96, 5.155), (i*.563, s*6.627, 4.93), .09, .125)
            tiles = site.part("屋顶 · 瓦垄", "cityRoof")
            for i in range(-73, 74):
                x = i*.225
                tiles.beam((x, s*(half+.045), z0-.007), (x, 0, z1), .078, .057)
            for i in range(1, 24):
                a = i / 24
                z = z0 + a*(z1-z0)
                slab(roof, 0, s*half*(1-a), 33.194, .048, z-.012, z+.025)
    slab(ridge, 0, 0, 33.49, .32, 7.37, 7.667)
    if not web:
        for i in range(-40, 41):
            ridge.beam((i*.408-.209, 0, 7.646), (i*.408+.209, 0, 7.646), .294, .16)


def build(web=False):
    site = Assembly("受降堂")
    footing = site.part("台明 · 青石", "cityBrick")
    step = site.part("台阶 · 长条石", "granite")
    plaster = site.part("墙身 · 白灰", "enamelWhite")
    base = site.part("勒脚 · 灰石", "bridgeSteel")
    slab(footing, 0, -.32, 34.32, 13.66, -.18, .427)
    flight(step, 0, -8.41, 20.75, 1.28, -.012, .424, 3)
    slab(plaster, 0, 0, 33.83, 11.662, .426, 5.146)
    for side in (-1, 1):
        for i in range(-3, 4):
            x = i * BAY
            door = side < 0 and i in (-2, 0, 2)
            w = 1.528 if door else 1.454
            for s in (-1, 1):
                dx = x + s * (BAY + w) / 4
                slab(plaster, dx, side*5.90, (BAY-w)/2, .2, .428, 5.058)
                slab(base, dx, side*5.93, (BAY-w)/2, .196, .414, .69)
            if not door:
                slab(plaster, x, side*5.90, w, .2, .421, 1.193)
                slab(base, x, side*5.93, w, .196, .418, .69)
            slab(plaster, x, side*5.90, w, .2, 3.299, 5.058)
            joinery(site, web, x, side, door)
        for i in range(8):
            x = (i-3.5)*BAY
            slab(plaster, x, side*6.10, .88, .392, .412, 5.102)
            slab(base, x, side*6.116, .901, .399, .415, .694)
        slab(plaster, side*16.442, 0, 1.116, 12, .419, 5.076)
        slab(base, side*16.50, 0, 1.07, 12.052, .416, .695)
        if not web:
            for s in (-1, 1):
                slab(plaster, side*17.012, s*5.29, .14, .46, .466, 5.024)
                slab(base, side*17.009, s*5.29, .2, .49, .385, .709)
    if not web:
        for i in range(4):
            slab(step, (i-1.5)*BAY, -6.721, BAY-.016, .848, .412, .442)
    board(site, web)
    tile_roof(site, web)
    return site.finish()
