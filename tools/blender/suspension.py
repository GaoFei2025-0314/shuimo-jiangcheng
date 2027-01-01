"""Yingwuzhou Yangtze River Bridge, modeled along Blender's Y axis."""
from math import atan2, cos, hypot, pi, sin, tau
from pathlib import Path
import runpy

import bmesh
import bpy
from mathutils import Matrix, Vector

from bridge import deck_ribbon, loft
from mesh import Part


# Four-span design by China Railway Major Bridge Engineering Group.
# https://www.crecg.com/web/xwzx61/zfgsdt39/2025021110090542360/index.html
# Portal, lettering and railing details use the Hanyang tourism photo gallery
# and Wikimedia Commons references verified in refs-manifest.json.
# The centre tower is a steel-concrete composite tower with longitudinal A-legs
# springing from an enlarged concrete pier cap right beneath the deck, while
# the two side towers are slightly shorter tapered concrete portal frames.
# https://www.crecg.com/web/xwzx61/zfgsdt39/2025021110084953628/index.html
# Deck: open Π-shaped steel-concrete composite girder with outer beveled wind noses.
# https://hbj.wuhan.gov.cn/hjsj/ztzl/mryt/2026mryt/202601/t20260112_2709617.html
HALF_LENGTH = 100
SIDE_TOWER = 71.5
ANCHOR = 91
DECK = 7.70
CABLE_X = 7.34
GIRDER_X = 6.50
GIRDER_BOTTOM = -1.66
SADDLES = ((-ANCHOR, 6.45), (-SIDE_TOWER, 32.20), (0, 36.10),
           (SIDE_TOWER, 32.20), (ANCHOR, 6.45))
PORTAL_HALF_DEPTH = 1.48

_GENERATED = runpy.run_path(str(Path(__file__).with_name("glyphs.gen.py")))
TITLE = _GENERATED["INSCRIPTIONS"]["yingwuzhou"][0]  # 鸚鵡洲長江大橋
GLYPHS = _GENERATED["GLYPHS"]


def road_height(y):
    return DECK - max(0, abs(y) - SIDE_TOWER) * .095


def road_slope(y):
    if abs(y) <= SIDE_TOWER:
        return 0.0
    return -.095 if y > 0 else .095


def cable_height(span, y):
    (start, low), (stop, high) = SADDLES[span:span + 2]
    run = stop - start
    sag = 22.75 if span in (1, 2) else .79
    t = (y - start) / run
    # Ease the cable through the open crown before it drops clear of the shoulders.
    # The remapping matches the span's height and tangent again at the far end of the ease.
    ease = 3.40
    if span > 0 and y - start < ease:
        distance = y - start
        t = distance * (1 - (1 - distance / ease) ** 2) / run
    elif span < 3 and stop - y < ease:
        distance = stop - y
        t = 1 - distance * (1 - (1 - distance / ease) ** 2) / run
    return low + (high - low) * t - 4 * sag * t * (1 - t)


def chamfered_ring(x, y, z, width, depth, cut):
    a, b = width / 2, depth / 2
    outline = [(-a + cut, -b), (a - cut, -b), (a, -b + cut), (a, b - cut),
               (a - cut, b), (-a + cut, b), (-a, b - cut), (-a, -b + cut)]
    return [(x + dx, y + dy, z) for dx, dy in outline]


def stadium_ring(x, y, z, width, depth, steps=5):
    """Rounded anti-collision fender plan elongated along Y (river flow / longitudinal)."""
    rx, ry = width / 2, depth / 2
    if ry >= rx:
        straight = ry - rx
        pts = [(x + rx * cos(pi * i / steps), y + straight + rx * sin(pi * i / steps), z)
               for i in range(steps + 1)]
        pts.extend((x - rx * cos(pi * i / steps), y - straight - rx * sin(pi * i / steps), z)
                   for i in range(steps + 1))
    else:
        straight = rx - ry
        pts = [(x + straight + ry * cos(-pi / 2 + pi * i / steps),
                y + ry * sin(-pi / 2 + pi * i / steps), z)
               for i in range(steps + 1)]
        pts.extend((x - straight - ry * cos(-pi / 2 + pi * i / steps),
                    y - ry * sin(-pi / 2 + pi * i / steps), z)
                   for i in range(steps + 1))
    return pts


def pitch_matrix(location, pitch, scale=(1, 1, 1)):
    """Place a symmetric prototype pitched around X (matching deck grade or cable slope)."""
    return (Matrix.Translation(location)
            @ Matrix.Rotation(pitch, 4, "X")
            @ Matrix.Diagonal((*scale, 1)))


def towers(web=False):
    stone = Part("Yingwuzhou / capped concrete piers and cable anchorages", "stone")
    orange = Part("Yingwuzhou / three orange suspension towers", "suspensionOrange")
    saddles = Part("Yingwuzhou / main-cable saddles and bearing plates", "shadow")
    pale = Part("Yingwuzhou / saddle access platforms and rails", "plaster")
    metalwork = Part("Yingwuzhou / portal fascias and inspection platforms", "vermilion")
    fender_steps = 4 if web else 8

    for tower, (y, top) in enumerate(SADDLES[1:-1], start=1):
        center_tower = y == 0
        depth = 16.5 if center_tower else 8.9
        # Shared submerged foundation cap plus distinct twin stadium anti-collision fenders
        # matching the river-level concrete bumper collars seen in the real tower photos.
        loft(stone, [chamfered_ring(0, y, z, w, d, cut) for z, w, d, cut in
                     ((-3.2, 23.5, depth + 1, 1.4), (-.35, 23.5, depth + 1, 1.4),
                      (-.05, 22.8, depth + .2, 1.3))])
        girder_bottom = road_height(y) + GIRDER_BOTTOM
        landing = girder_bottom - .29
        crown_floor = top - .93
        fender_d = 15.8 if center_tower else 8.0
        fender_w = 7.4 if center_tower else 7.2
        for side in (-1, 1):
            x = side * CABLE_X
            fx = side * 8.85
            loft(stone, [stadium_ring(fx, y, z, w, d, steps=fender_steps)
                         for z, w, d in ((-.20, fender_w + .7, fender_d + .7),
                                         (.02, fender_w + .7, fender_d + .7),
                                         (.52, fender_w + .35, fender_d + .35),
                                         (.74, fender_w - .25, fender_d - .25))])
            if center_tower:
                for direction in (-1, 1):
                    # Both longitudinal A-legs rise from the concrete pier cap and meet the saddle.
                    loft(orange, [chamfered_ring(side * xx, y + direction * spread, z, w, d, cut)
                                  for z, xx, spread, w, d, cut in
                                  ((.61, 8.94, 5.78, 4.70, 4.92, .82),
                                   (5.55, 8.84, 5.56, 4.24, 4.44, .70))])
                    # Flared concrete-steel transition collar seated below the road deck.
                    loft(orange, [chamfered_ring(side * xx, y + direction * spread, z, w, d, cut)
                                  for z, xx, spread, w, d, cut in
                                  ((5.52, 8.84, 5.56, 4.56, 4.76, .76),
                                   (6.53, 8.82, 5.51, 4.50, 4.70, .74))])
                    loft(orange, [chamfered_ring(side * xx, y + direction * spread, z, w, d, cut)
                                  for z, xx, spread, w, d, cut in
                                  ((6.51, 8.82, 5.51, 3.94, 4.13, .63),
                                   (11.10, 8.71, 4.62, 3.77, 3.90, .60),
                                   (top - 5.4, 7.56, 1.40, 2.84, 2.94, .44),
                                   (top - 3.20, CABLE_X, .64, 2.67, 2.55, .38))])
                loft(orange, [chamfered_ring(x, y, z, w, d, cut) for z, w, d, cut in
                              ((top - 3.80, 2.73, 4.36, .40), (top - 3.18, 2.67, 3.96, .38))])
            else:
                loft(orange, [chamfered_ring(side * xx, y, z, w, d, cut) for z, xx, w, d, cut in
                              ((.61, 8.94, 4.82, 5.14, .81),
                               (DECK, 8.79, 4.11, 4.32, .66),
                               (top - 5.4, 7.57, 2.84, 3.42, .47),
                               (top - 3.18, CABLE_X, 2.60, 3.34, .37))])
            crown_depth = 4.12 if center_tower else 3.66
            # Two shoulders and a short bearing pedestal leave a channel under the saddle cover.
            for sign in (-1, 1):
                loft(orange, [chamfered_ring(x + sign * dx, y, z, w, d, cut)
                              for z, dx, w, d, cut in
                              ((top - 3.20, .77, 1.20, crown_depth - .21, .23),
                               (crown_floor + .02, .86, .81, crown_depth - .48, .19))])
                loft(metalwork, [chamfered_ring(x + sign * 1.02, y, z, w, d, cut)
                                 for z, w, d, cut in
                                 ((crown_floor - .12, .92, crown_depth - .34, .17),
                                  (crown_floor + .20, 1.17, crown_depth, .21),
                                  (crown_floor + .46, 1.17, crown_depth, .21))])
            orange.box((x, y, top - 1.826), (1.04, .64, 2.71))
            saddle_rings = []
            for offset in (-.66, -.33, 0, .33, .66):
                station = y + offset
                seat = cable_height(tower - (offset < 0), station) - .22
                saddle_rings.append([(x + dx, station, seat - dz) for dx, dz in
                                     ((-.52, 0), (.52, 0), (.52, .28), (-.52, .28))])
            loft(saddles, saddle_rings)
            for dx in (-1.13, 1.13):
                loft(orange, [chamfered_ring(x + dx, y, z, w, d, cut) for z, w, d, cut in
                              ((top - .50, .82, crown_depth - .18, .15),
                               (top + .46, .73, crown_depth - .51, .15))])
            loft(orange, [chamfered_ring(x, y, z, w, d, cut) for z, w, d, cut in
                          ((top + .43, 3.32, crown_depth - .35, .28),
                           (top + .58, 3.32, crown_depth - .35, .28),
                           (top + .71, 2.92, crown_depth - .76, .25))])
            if not web:
                # Crown inspection rail and slender lightning rod visible in axial tower photos.
                for sign in (-1, 1):
                    pale.box((x + sign * 1.48, y, top + .82), (.05, crown_depth - .50, .05))
                    for dy in (-(crown_depth - .60) / 2, 0, (crown_depth - .60) / 2):
                        pale.box((x + sign * 1.48, y + dy, top + .66), (.05, .05, .34))
                pale.cylinder(x, y, top + .70, top + 1.95, .035, 6)
            if not center_tower:
                foot, platform = side * 8.83, DECK - 1.33
                metalwork.box((foot, y, platform), (5.06, 5.24, .29))
                for dx in (-2.46, 2.46):
                    orange.box((foot + dx, y, platform + .53), (.10, 5.20, .10))
                    for dy in (-2.56, 2.56):
                        orange.box((foot + dx, y + dy, platform + .25), (.10, .10, .56))
                for dy in (-2.56, 2.56):
                    orange.box((foot, y + dy, platform + .53), (5.02, .10, .10))
        # The lower crossbeam spans both longitudinal legs, with steel bearings under the main beams.
        beam_depth = 12.1 if center_tower else 4.12
        loft(orange, [chamfered_ring(0, y, z, w, d, cut) for z, w, d, cut in
                      ((landing - 2.09, 16.30, beam_depth - .84, .48),
                       (landing - 1.62, 17.66, beam_depth, .48),
                       (landing, 17.66, beam_depth, .48))])
        for side in (-1, 1):
            saddles.box((side * GIRDER_X, y, (landing + girder_bottom) / 2), (1.14, 1.72, .33))
        # Shallow arch-haunched upper portal crossbeam matching the real axial silhouette.
        outline = [(-8.24, top - 5.50), (-6.35, top - 4.78), (-3.45, top - 4.28), (0, top - 4.15),
                   (3.45, top - 4.28), (6.35, top - 4.78), (8.24, top - 5.50),
                   (8.24, top - 1.86), (-8.24, top - 1.86)]
        vertices = [(u, y + side * PORTAL_HALF_DEPTH, z) for side in (-1, 1) for u, z in outline]
        n = len(outline)
        faces = [tuple(range(n)), tuple(reversed(range(n, n * 2)))]
        faces.extend((i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n))
        orange.solid(vertices, faces)
        for direction in (-1, 1):
            face = y + direction * PORTAL_HALF_DEPTH
            edge = face + direction * .32
            pale.box((0, edge, top - 1.36), (11.75, .07, .07))
            metalwork.box((0, face + direction * .12, top - 1.90), (12.03, .44, .25))
            if not web:
                for x in (-5.84, -2.93, 0, 2.93, 5.84):
                    pale.box((x, edge, top - 1.60), (.07, .07, .48))
            else:
                for x in (-5.84, 0, 5.84):
                    pale.box((x, edge, top - 1.60), (.07, .07, .48))
    # Approach piers and cable anchorages instanced symmetrically with positive Z rotation.
    pier_inner = Part("Yingwuzhou / approach piers (inner)", "stone", local_frame=True)
    pier_outer = Part("Yingwuzhou / approach piers (outer)", "stone", local_frame=True)
    anchor_block = Part("Yingwuzhou / cable anchorage blocks", "stone", local_frame=True)
    for part, span, width in ((pier_inner, 83, 12.8), (pier_outer, 97.2, 13.1)):
        h = road_height(span)
        loft(part, [chamfered_ring(0, 0, z, w, d, c) for z, w, d, c in
                    ((-2.9, width - 1, 3.45, .36), (h + GIRDER_BOTTOM - .54, width - 2.1, 2.16, .30),
                     (h + GIRDER_BOTTOM + .02, width, 2.68, .39))])
    for x in (-CABLE_X, CABLE_X):
        loft(anchor_block, [chamfered_ring(x, 0, z, w, d, c) for z, w, d, c in
                            ((-1.9, 4.82, 7.6, .48), (2.6, 4.36, 7.2, .42),
                             (5.22, 3.88, 6.8, .38), (7.12, 3.67, 6.0, .37))])
    pier_inner.instance([Matrix.Translation((0, -83, 0)), Matrix.Translation((0, 83, 0))])
    pier_outer.instance([Matrix.Translation((0, -97.2, 0)), Matrix.Translation((0, 97.2, 0))])
    anchor_block.instance([Matrix.Translation((0, -ANCHOR, 0)), Matrix.Translation((0, ANCHOR, 0))])

    for part in (stone, orange, saddles, pale, metalwork):
        part.finish()


def _cable_stations(web=False):
    """Return full (y, z) path for +CABLE_X, hanger station indices, and handline indices."""
    path, hung, walks = [], [], []
    for i, ((start, _), (stop, _)) in enumerate(zip(SADDLES, SADDLES[1:])):
        main = i in (1, 2)
        if web:
            # Keep every hanger station (k even of 48 => 24 equal steps) while pruning mid-steps.
            samples = 24 if main else 8
            for k in range(samples):
                t = k / samples
                y = start + (stop - start) * t
                idx = len(path)
                path.append((y, cable_height(i, y)))
                if main and 0 < k < samples:
                    hung.append(idx)
                # Add one ease sample near each saddle curve so towers crest smoothly.
                if (i == 0 and k == samples - 1) or (i == 3 and k == 0):
                    ye = start + (stop - start) * (k + 0.5) / samples
                    path.append((ye, cable_height(i, ye)))
            if main:
                walks.append([idx for idx in range(len(path)) if start < path[idx][0] < stop])
        else:
            samples = 48 if main else 12
            supports = []
            for k in range(samples):
                near_saddle = (i == 0 and k >= samples - 3) or (i == 3 and k < 3)
                subdivisions = 3 if main or near_saddle else 1
                for sub in range(subdivisions):
                    t = (k + sub / subdivisions) / samples
                    y = start + (stop - start) * t
                    idx = len(path)
                    path.append((y, cable_height(i, y)))
                    if main and sub == 0 and 0 < k < samples:
                        supports.append(idx)
                        if 1 < k < samples - 1 and k % 2 == 0:
                            hung.append(idx)
            if main:
                walks.append(supports)
    path.append(SADDLES[-1])
    return path, hung, walks


def _cable_ring(path, x, index, radius, sides=8, along=0.0):
    prev_y, prev_z = path[max(0, index - 1)]
    next_y, next_z = path[min(len(path) - 1, index + 1)]
    dy, dz = next_y - prev_y, next_z - prev_z
    length = hypot(dy, dz)
    y, z = path[index]
    return [(x + radius * cos(j * tau / sides),
             y + (dz * radius * sin(j * tau / sides) + dy * along) / length,
             z + (-dy * radius * sin(j * tau / sides) + dz * along) / length) for j in range(sides)]


def cables(web=False):
    path, hung, walks = _cable_stations(web)
    # One continuous main cable (+CABLE_X), instanced symmetrically for -CABLE_X via 180 deg Z rotation
    # (the cable profile is strictly symmetric in Y and X, keeping zero negative scale!).
    cable_sides = 8 if web else 12
    cable_part = Part("Yingwuzhou / continuous twin main cables", "suspensionOrange", local_frame=True)
    loft(cable_part, [_cable_ring(path, CABLE_X, i, .248, sides=cable_sides) for i in range(len(path))])
    # Preserve smooth shading on round main cables.
    for obj in cable_part.instance([Matrix.Identity(4), Matrix.Rotation(pi, 4, "Z")]):
        for polygon in obj.data.polygons:
            polygon.use_smooth = True

    # Handlines & stanchions matching the triple-wire cable walkways in the close-up photo.
    handline_part = Part("Yingwuzhou / main-cable access handlines", "suspensionOrange", local_frame=True)
    stanchion_part = Part("Yingwuzhou / main-cable handline stanchions", "suspensionOrange", local_frame=True)
    lamps_cable = Part("Yingwuzhou / main-cable beacon lamps", "plaster", local_frame=True)
    stanchion_matrices = []
    lamp_matrices = []
    rail_sides = 3 if web else 5
    for supports in walks:
        span_idx = sorted(set(supports[::2]) | {supports[0], supports[-1]})
        for side in (-1, 1):
            loft(handline_part, [[(px + side * .31, py, pz + .44)
                                  for px, py, pz in _cable_ring(path, CABLE_X, idx, .032 if web else .036, rail_sides)]
                                 for idx in span_idx])
            if not web:
                loft(handline_part, [[(px + side * .31, py, pz + .24)
                                      for px, py, pz in _cable_ring(path, CABLE_X, idx, .022, 4)]
                                     for idx in span_idx])
        post_stride = 4 if web else 8
        for idx in supports[::post_stride]:
            y, z = path[idx]
            stanchion_matrices.append(Matrix.Translation((0, y, z)))
            if not web:
                lamp_matrices.append(Matrix.Translation((0, y, z + .38)))
    for obj in handline_part.instance([Matrix.Identity(4), Matrix.Rotation(pi, 4, "Z")], "near" if web else None):
        for polygon in obj.data.polygons:
            polygon.use_smooth = True
    # Paired left/right stanchion prototype.
    for xsign in (-1, 1):
        cx = xsign * CABLE_X
        for side in (-1, 1):
            stanchion_part.beam((cx + side * .18, 0, .02), (cx + side * .31, 0, .46), .048)
        if not web:
            stanchion_part.beam((cx - .31, 0, .24), (cx + .31, 0, .24), .028)
            lamps_cable.lathe(((.04, -.06), (.07, 0), (.04, .06)), center=(cx + xsign * .32, 0, 0), sides=6)
    stanchion_part.instance(stanchion_matrices, "near" if web else None)
    if lamp_matrices:
        lamps_cable.instance(lamp_matrices, "near")

    # ── Instanced X-paired cable clamp / ear-plate / double-hanger / wind-nose anchor assemblies ──
    # All 46 main-span hanger stations share exact left/right symmetry around X = 0.
    clamp_proto = Part("Yingwuzhou / main-cable bolted split bands", "vermilion", local_frame="micro")
    clevis_proto = Part("Yingwuzhou / clamp ear-plates and upper sockets", "vermilion", local_frame="micro")
    hanger_proto = Part("Yingwuzhou / paired vertical hangers", "suspensionOrange", local_frame="micro")
    anchor_plate = Part("Yingwuzhou / wind-nose anchor plates and gussets", "vermilion", local_frame="micro")
    anchor_flange = Part("Yingwuzhou / wind-nose anchor top flanges", "suspensionOrange", local_frame="micro")

    def local_y_ring(cx, radius, sides, along):
        return [(cx + radius * cos(j * tau / sides), along, radius * sin(j * tau / sides))
                for j in range(sides)]

    band_sides = 8 if web else 12
    for xsign in (-1, 1):
        cx = xsign * CABLE_X
        # Split bolted cable clamp collar aligned along local Y axis (pitched per station).
        # Cap both ends so every prototype is a closed manifold solid.
        rings = [local_y_ring(cx, r, band_sides, a)
                 for a, r in ((-.24, .254), (-.18, .304), (.18, .304), (.24, .254))]
        n = band_sides
        verts = [p for ring in rings for p in ring]
        faces = [tuple(range(n))]
        for j in range(len(rings) - 1):
            for i in range(n):
                a, b = j * n + i, j * n + (i + 1) % n
                faces.append((a, a + n, b + n, b))
        faces.append(tuple(reversed(range((len(rings) - 1) * n, len(rings) * n))))
        clamp_proto.solid(verts, faces)
        if not web:
            # Side clamping flange seams with bolt bosses matching ywz-cable_clamp_closeup.jpg.
            for side in (-1, 1):
                clamp_proto.box((cx + side * .31, 0, -.03), (.08, .36, .09))
                for by in (-.13, -.045, .045, .13):
                    clamp_proto.box((cx + side * .355, by, -.03), (.04, .038, .05))
            clamp_proto.box((cx, 0, -.30), (.30, .42, .12))

        # Plumb tapered double ear-plates + twin upper anchor sockets hanging directly below clamp.
        ear_outline = [(-.22, -.16), (.22, -.16), (.18, -.42), (-.18, -.42)]
        ne = len(ear_outline)
        if web:
            clevis_proto.box((cx, 0, -.30), (.33, .43, .24))
        else:
            for dx in (-.13, .13):
                ev = [(cx + dx + off, py, pz) for off in (-.035, .035) for py, pz in ear_outline]
                clevis_proto.solid(ev, [(0, 1, 2, 3), (7, 6, 5, 4),
                                        (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
            clevis_proto.cylinder(cx, -.13, -.56, -.32, .086, 8)
            clevis_proto.cylinder(cx, .13, -.56, -.32, .086, 8)

        # Unit-height paired hangers (z = 0..1), Z-scaled at each station.
        h_sides = 4 if web else 6
        for dy in (-.13, .13):
            hanger_proto.cylinder(cx, dy, 0.0, 1.0, .057, h_sides)

        # Lower wind-nose anchor box: single common side plate, sloping flange ribs, twin lower sockets.
        outboard = xsign * (CABLE_X + .35)
        anchor_plate.box((outboard, 0, -.20), (.24, .64, .52))
        anchor_flange.box(((cx + outboard) / 2, 0, .017), (.56, .63, .16))
        profile = [(xsign * 7.63, -.41), (xsign * 7.96, .037), (xsign * 7.53, .041)]
        if xsign < 0:
            profile.reverse()
        for dy in (-.215, .215):
            vertices = [(px, dy + offset, pz) for offset in (-.034, .034) for px, pz in profile]
            anchor_plate.solid(vertices, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1),
                                          (1, 4, 5, 2), (2, 5, 3, 0)])
        for dy in (-.13, .13):
            anchor_plate.cylinder(cx, dy, .023, .44, .102, 6 if web else 8)

    clamp_mats, clevis_mats, hanger_mats, anchor_mats = [], [], [], []
    for idx in hung:
        y, z = path[idx]
        prev_y, prev_z = path[max(0, idx - 1)]
        next_y, next_z = path[min(len(path) - 1, idx + 1)]
        pitch = atan2(next_z - prev_z, next_y - prev_y)
        bottom = road_height(y)
        clamp_mats.append(pitch_matrix((0, y, z), pitch))
        clevis_mats.append(Matrix.Translation((0, y, z)))
        h_span = (z - .39) - (bottom + .08)
        hanger_mats.append(Matrix.Translation((0, y, bottom + .08)) @ Matrix.Diagonal((1, 1, h_span, 1)))
        anchor_mats.append(Matrix.Translation((0, y, bottom)))

    clamp_proto.instance(clamp_mats)
    clevis_proto.instance(clevis_mats)
    hanger_proto.instance(hanger_mats)
    anchor_plate.instance(anchor_mats)
    anchor_flange.instance(anchor_mats)


def deck_section(part, stations, profile):
    """Sweep a counter-clockwise cross section with the bridge grade."""
    loft(part, [[(x, y, road_height(y) + lift) for x, lift in reversed(profile)] for y in stations])


def deck(web=False):
    paving = Part("Yingwuzhou / eight-lane road and orthotropic deck", "deck")
    girders = Part("Yingwuzhou / open steel main beams, cross beams and wind noses", "suspensionOrange")
    access = Part("Yingwuzhou / wind-nose inspection walks and guards", "vermilion")
    sidewalk = Part("Yingwuzhou / walks and dashed lane dividers", "plaster")
    fencing = Part("Yingwuzhou / orange pedestrian and median barriers", "suspensionOrange")

    stations = (-HALF_LENGTH, -SIDE_TOWER, SIDE_TOWER, HALF_LENGTH)
    # Keep paving non-instanced & unframed so src/04-bridge-roads.js matches exact 1/128 quantization.
    deck_ribbon(paving, 0, 15.47, stations, 0, .43, road_height)
    deck_ribbon(sidewalk, 0, .48, stations, .10, .16, road_height)

    # Open Π-shaped steel-concrete composite girder: two outer steel I-girders + beveled wind noses,
    # strictly open underneath showing closely spaced transverse floor crossbeams.
    main = [(-.42, GIRDER_BOTTOM), (.42, GIRDER_BOTTOM), (.42, -1.40), (.15, -1.40),
            (.15, -.67), (.43, -.67), (.43, -.38), (-.43, -.38), (-.43, -.67),
            (-.15, -.67), (-.15, -1.40), (-.42, -1.40)]
    nose = [(6.52, -1.62), (6.97, -1.62), (7.85, -.82), (7.85, -.28),
            (7.55, -.08), (6.52, -.36)]
    for side in (-1, 1):
        deck_section(girders, (-97.2, -SIDE_TOWER, SIDE_TOWER, 97.2),
                     [(side * GIRDER_X + dx, z) for dx, z in main])
        for start, stop in ((-HALF_LENGTH, -97.2), (97.2, HALF_LENGTH)):
            deck_ribbon(girders, side * GIRDER_X, .86, (start, stop), -.38, .79, road_height)
        profile = [(side * px, z) for px, z in nose]
        deck_section(girders, stations, profile if side > 0 else profile[::-1])
        # Subtle longitudinal stiffener stringers beneath the concrete slab (visible underside in real photos).
        if not web:
            for lx in (2.2, 4.4):
                deck_ribbon(girders, side * lx, .18, (-97.2, -SIDE_TOWER, SIDE_TOWER, 97.2),
                            -.43, .28, road_height)
        for start, stop in ((-68.5, -7.5), (7.5, 68.5)):
            deck_ribbon(access, side * 7.58, .77, (start, stop), -1.52, .23, road_height)
            deck_ribbon(access, side * 7.96, .18, (start, stop), -.75, .17, road_height)
        deck_ribbon(sidewalk, side * 7.15, .93, stations, .15, .21, road_height)
        for h in (.29, .99):
            deck_ribbon(fencing, side * 7.63, .13, stations, h, .11, road_height)
    deck_ribbon(fencing, 0, .080, stations, .76, .09, road_height)

    # ── Instanced repetitive deck assemblies (X-paired to halve transform count!) ──
    # 1. Transverse floor crossbeams (+ I-flanges in studio build, visible beneath open Π girder).
    crossbeam = Part("Yingwuzhou / transverse floor crossbeams", "suspensionOrange", local_frame=True)
    if web:
        crossbeam.box((0, 0, -.90), (13.44, .31, 1.00))
    else:
        crossbeam.box((0, 0, -.90), (13.44, .18, .92))
        crossbeam.box((0, 0, -1.38), (13.44, .38, .12))
        crossbeam.box((0, 0, -.46), (13.44, .38, .12))
        for side in (-1, 1):
            # Drainage/stiffener knee brackets under the outer wind nose.
            crossbeam.box((side * 7.15, 0, -1.16), (.72, .14, .42))
    crossbeam.instance([Matrix.Translation((0, y, road_height(y))) for y in range(-96, 97, 4)])

    # 2. Wind-nose inspection walk posts and support brackets (26 paired stations).
    acc_post = Part("Yingwuzhou / inspection walk posts", "vermilion", local_frame=True)
    acc_brk = Part("Yingwuzhou / inspection walk brackets", "suspensionOrange", local_frame=True)
    for side in (-1, 1):
        # Slightly narrower and tucked beneath the top rail to eliminate coplanar Z-fighting.
        acc_post.box((side * 7.96, 0, -1.14), (.13, .16, .68))
        acc_brk.box((side * 7.04, 0, -1.56), (1.27, .30, .25))
    acc_mats = [Matrix.Translation((0, start + (stop - start) * i / 12, road_height(start + (stop - start) * i / 12)))
                for start, stop in ((-68.5, -7.5), (7.5, 68.5)) for i in range(13)]
    acc_post.instance(acc_mats, "near" if web else None)
    acc_brk.instance(acc_mats, "near" if web else None)

    # 3. Pedestrian railing posts: 3-pair cluster on web (45 instances) keeps full 1.5 spacing!
    fence_cluster = Part("Yingwuzhou / pedestrian railing post clusters", "suspensionOrange", local_frame=True)
    if web:
        for dy in (-1.5, 0.0, 1.5):
            for side in (-1, 1):
                fence_cluster.box((side * 7.63, dy, .57), (.12, .15, .82))
        fence_mats = []
        # Flat main span [-69, 69] (step 4.5 = 31 clusters) + two sloped side spans (7 clusters each).
        for y in (-67.5 + 4.5 * k for k in range(31)):
            fence_mats.append(Matrix.Translation((0, y, road_height(y))))
        for sign in (-1, 1):
            for y in (sign * (75.0 + 4.5 * k) for k in range(6)):
                fence_mats.append(pitch_matrix((0, y, road_height(y)), atan2(road_slope(y), 1.0)))
        fence_cluster.instance(fence_mats, "near")
    else:
        for side in (-1, 1):
            fence_cluster.box((side * 7.63, 0, .57), (.12, .15, .82))
        fence_cluster.instance([Matrix.Translation((0, post * 1.5, road_height(post * 1.5)))
                                for post in range(-66, 67)])

    # 4. Median barrier posts.
    median_post = Part("Yingwuzhou / median barrier posts", "suspensionOrange", local_frame=True)
    median_post.box((0, 0, .42), (.089, .105, .66))
    median_post.instance([Matrix.Translation((0, y, road_height(y))) for y in range(-96, 97, 6)],
                         "near" if web else None)

    # 5. Dashed lane markings: one 6-lane row prototype instanced at every station (67 instances!).
    lane_row = Part("Yingwuzhou / dashed lane divider rows", "plaster", local_frame=True)
    for side in (-1, 1):
        for lane in range(1, 4):
            lx = side * 2.0 * lane
            if web:
                # Top-facing quad sitting cleanly above the asphalt (inkMat is double-sided).
                lane_row.solid([(lx - .033, -.47, .016), (lx + .033, -.47, .016),
                                (lx + .033, .47, .016), (lx - .033, .47, .016)], [(0, 1, 2, 3)])
            else:
                lane_row.box((lx, 0, .010), (.065, .94, .018))
    lane_mats = [pitch_matrix((0, y, road_height(y)), atan2(road_slope(y), 1.0))
                 for y in range(-99, 100, 3) if abs(abs(y) - SIDE_TOWER) >= .5]
    lane_row.instance(lane_mats, "near" if web else None)

    # 6. Hooked roadway lamp standards & oval luminaire lenses (19 paired instances!).
    lamp_pole = Part("Yingwuzhou / hooked roadway lamp standards", "suspensionOrange", local_frame=True)
    lamp_lens = Part("Yingwuzhou / oval luminaire lenses", "plaster", local_frame=True)
    for side in (-1, 1):
        lx = side * 7.42
        lamp_pole.cylinder(lx, 0, .13, 3.57, .079, 6 if web else 8)
        hook = [(lx - side * dx, 0, dz) for dx, dz in ((0, 3.47), (.55, 3.55),
                                                        (1.00, 3.74), (1.31, 3.78))]
        for a, b in zip(hook, hook[1:]):
            lamp_pole.beam(a, b, .103)
        lamp_lens.box((lx - side * 1.29, 0, 3.72), (.42, .19, .13))
    lamp_mats = [Matrix.Translation((0, y, road_height(y))) for y in range(-90, 91, 10)]
    lamp_pole.instance(lamp_mats)
    lamp_lens.instance(lamp_mats, "near" if web else None)

    for part in (paving, girders, access, sidewalk, fencing):
        part.finish()


def _simplify_closed(points, tolerance):
    """Ramer-Douglas-Peucker simplification for a closed 2D loop in font units."""
    if len(points) <= 6 or tolerance <= 0:
        return points
    tol2 = tolerance * tolerance

    def dist2(p, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        if dx == 0 and dy == 0:
            return (p[0] - a[0]) ** 2 + (p[1] - a[1]) ** 2
        t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
        px, py = a[0] + t * dx, a[1] + t * dy
        return (p[0] - px) ** 2 + (p[1] - py) ** 2

    def rdp(pts):
        if len(pts) <= 2:
            return pts
        best_i, best_d = 0, -1.0
        a, b = pts[0], pts[-1]
        for i in range(1, len(pts) - 1):
            d = dist2(pts[i], a, b)
            if d > best_d:
                best_i, best_d = i, d
        if best_d > tol2:
            left = rdp(pts[:best_i + 1])
            right = rdp(pts[best_i:])
            return left[:-1] + right
        return [a, b]

    # Split at the farthest vertex from points[0] so closed loops never collapse.
    far_i = max(range(1, len(points)), key=lambda i: (points[i][0] - points[0][0]) ** 2 + (points[i][1] - points[0][1]) ** 2)
    a = rdp(points[:far_i + 1])
    b = rdp(points[far_i:] + [points[0]])
    simplified = a[:-1] + b[:-1]
    return simplified if len(simplified) >= 4 else points


def bridge_name(web=False):
    lettering = Part("Yingwuzhou / 鸚鵡洲長江大橋 raised portal lettering", "enamelWhite", local_frame=True)
    relief = bpy.data.curves.new(TITLE, "CURVE")
    relief.dimensions = "2D"
    relief.fill_mode = "BOTH"
    relief.extrude = .015 if web else .032
    for index, char in enumerate(TITLE):
        for contour in GLYPHS[char]:
            points = [tuple(map(int, point.split(","))) for point in contour.split()]
            if web:
                # At 14 font units two strokes in the bird radical meet.
                points = _simplify_closed(points, 13.0 if char == "鵡" else 14.0)
            loop = relief.splines.new("POLY")
            loop.points.add(len(points) - 1)
            for point, (x, y) in zip(loop.points, points):
                # glyphs.gen.py uses 1000-unit em, y-up centered around (500, 398).
                # Keep left-to-right reading order matching real portal photographs.
                point.co = ((index - 3) * 1.48 + (x - 500) * .00136,
                            (y - 398) * .00112, 0, 1)
            loop.use_cyclic_u = True
    outlines = bpy.data.objects.new(TITLE, relief)
    bpy.context.collection.objects.link(outlines)
    evaluated = outlines.evaluated_get(bpy.context.evaluated_depsgraph_get())
    glyphs = evaluated.to_mesh()
    welded = bmesh.new()
    try:
        welded.from_mesh(glyphs)
        bmesh.ops.remove_doubles(welded, verts=list(welded.verts), dist=1e-6)
        bmesh.ops.dissolve_degenerate(welded, dist=1e-6, edges=list(welded.edges))
        bmesh.ops.recalc_face_normals(welded, faces=list(welded.faces))
        if web:
            # Keep only outward-facing front faces to stay tight in the web bundle.
            drop = [f for f in welded.faces if f.normal.z <= .99]
            bmesh.ops.delete(welded, geom=drop, context="FACES")
            unused = [v for v in welded.verts if not v.link_faces]
            if unused:
                bmesh.ops.delete(welded, geom=unused, context="VERTS")
        welded.to_mesh(glyphs)
        faces = [tuple(face.vertices) for face in glyphs.polygons]
        # Keep the center tower double-sided (y = ±1.48) and the two approach faces on web;
        # full studio/GLB build includes all 6 portal faces as seen on the real bridge.
        signs = ((-SIDE_TOWER, SADDLES[1][1], 1),
                 (0, SADDLES[2][1], 1),
                 (0, SADDLES[2][1], -1),
                 (SIDE_TOWER, SADDLES[3][1], -1))
        if not web:
            signs = (*signs, (-SIDE_TOWER, SADDLES[1][1], -1), (SIDE_TOWER, SADDLES[3][1], 1))
        standoff = .016 if web else .028
        for y, top, direction in signs:
            # Transform preserves right-handed winding (+1 determinant) for both directions.
            vertices = [(direction * v.co.x,
                         y - direction * (PORTAL_HALF_DEPTH + standoff + v.co.z),
                         top - 2.86 + v.co.y)
                        for v in glyphs.vertices]
            lettering.solid(vertices, faces)
    finally:
        welded.free()
        evaluated.to_mesh_clear()
        bpy.data.objects.remove(outlines, do_unlink=True)
        bpy.data.curves.remove(relief)
    # Keep non-instanced so tests/browser/visual-study.spec.cjs finds the portal lettering directly.
    lettering.finish()


def build(web=False):
    towers(web)
    cables(web)
    deck(web)
    bridge_name(web)
