"""Wuhan First Bridge. Stations in metres, increasing from Hanyang to Wuchang.

Historical dimensions and the assumptions for the visible shore and water level
are listed in docs/landmark-atlas.md. No dependency on the map's world scale.
"""

MAIN = 1155.5 / 2
LEFT_END, RIGHT_END = -MAIN - 303.45, MAIN + 211.45
SPAN, PANEL = 128, 16
UNIT = 3 * SPAN
# The 3.5 m difference between the main length and the nine calculation spans
# is allowed for at the two ends and the two shared pier caps.
JOINT = .50
UNITS = tuple((c - UNIT / 2, c + UNIT / 2) for c in (-UNIT - JOINT, 0, UNIT + JOINT))
PIERS = tuple(sorted([a + k * SPAN for a, _ in UNITS for k in (1, 2)]
                     + [(u[1] + v[0]) / 2 for u, v in zip(UNITS, UNITS[1:])]))

CARRIAGE, WALK = 18.0, 2.25
WIDTH = CARRIAGE + 2 * WALK
TRACKS, GAUGE = (-2.05, 2.05), 1.435
RAIL_HEAD, MAP_RAIL_HEAD = .083, .14
TRUSS_X = 5.9
# The water plane is a display datum. Changing the water stage changes the
# exposed cutwaters, not the depth of the truss or the height of a bridgehead.
LOWER = 21.6
UPPER = LOWER + 16
ROAD = UPPER + 1.60
TOWER_X, TOWER_Y = 12.22, MAIN + 3.65
SHAFT_RADIUS, OPENING = 3.04, 4.46
BASE, TOP = -27.2, 7.8  # Relative to the upper pavement.

# Sampled silhouette of the Tripo pavilion, across the centre of the upper
# roof, clear of the finial. Keep the relative rise, rectify the perspective
# and set the actual roof width against the frontal photograph.
ROOF_SECTION = ((.065, .424), (.055, .427), (.045, .431),
                (.035, .436), (.025, .444), (.020, .453))


def rail_offsets(head_width):
    """Rail centres either side of a track axis, gauged between the inner faces."""
    offset = (GAUGE + head_width) / 2
    return -offset, offset


def roof_profile():
    (outer, low), (inner, high) = ROOF_SECTION[0], ROOF_SECTION[-1]
    return tuple(((r - inner) / (outer - inner), (z - low) / (high - low))
                 for r, z in ROOF_SECTION)


def panel_centres():
    return tuple(a + (i + .5) * PANEL for a, _ in UNITS for i in range(UNIT // PANEL))


def end(bank):
    return LEFT_END if bank < 0 else RIGHT_END


def arch_stations(bank):
    """Arcade supports, from the landward face of each bridgehead outwards."""
    widths = [17.2] * 17 if bank < 0 else [17.2] * 9 + [16.0] * 3
    stations = [MAIN + 7.2]
    for width in widths:
        stations.append(stations[-1] + width)
    return tuple(bank * s for s in stations)


def rail_end(bank):
    return arch_stations(bank)[5 if bank < 0 else 3]


def level(y):
    return ROAD - .023 * max(abs(y) - MAIN, 0)
