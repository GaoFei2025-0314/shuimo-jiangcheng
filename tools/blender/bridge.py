"""Wuhan Yangtze River Bridge, drawn in the map's vertically exaggerated units."""

from math import atan2, cos, hypot, pi, sin, sqrt, tau
from pathlib import Path
import runpy

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

import bridge_profile as profile
from mesh import Part, placement


# Repeated piers, trusses, castings, balusters and lamps are modelled once and instanced.
REPEATS = {}


MAIN_END = 72
# Site photos show the truss standing about its own depth above high water; the deck, both
# chords, the railway and the pier tops share this lift, and the approaches steepen so that
# they still land where the city streets meet them.
DECK_LIFT = 2.2
ROAD = 11.9 + DECK_LIFT
LOWER_CHORD = 5.15 + DECK_LIFT
UPPER_CHORD = 11.15 + DECK_LIFT
LANDING = 11.9 - 82 * .127     # Road height at the approach ends (station 154) before the lift.
GRADE = (ROAD - LANDING) / (154 - 72)
ROAD_STATIONS = (-154, -MAIN_END, MAIN_END, 154)
HANYANG_BEND_START = 83
HANYANG_BEND_RUN = 12
HANYANG_BEND_SLOPE = 1.24
MAP_LENGTH_RATIO = .81


def road_height(y):
    return ROAD - max(0, abs(y) - MAIN_END) * GRADE


def repeat_or_draw(kind, location, draw):
    """Place a copy outside the Hanyang bend; inside it the component is bent with the deck."""
    if location[1] > -HANYANG_BEND_START + 1:
        REPEATS.setdefault(kind, []).append(Matrix.Translation(location))
    else:
        draw()


def bend_point_and_yaw(x, y):
    d = -y - HANYANG_BEND_START
    if d <= 0:
        return x, y, 0.0
    t = min(1.0, d / HANYANG_BEND_RUN)
    offset = HANYANG_BEND_SLOPE * (HANYANG_BEND_RUN * t**3 * (1 - .5 * t)
                                   + max(0.0, d - HANYANG_BEND_RUN))
    slope = HANYANG_BEND_SLOPE * t * t * (3 - 2 * t)
    # Ease the lateral shift against the final tangent. Using the instantaneous
    # normal folds the inside of the 12-unit deck back on itself near station 87.
    shift = slope / hypot(MAP_LENGTH_RATIO, HANYANG_BEND_SLOPE)
    bx = offset + x * sqrt(1 - shift**2)
    by = y + x * shift / MAP_LENGTH_RATIO
    return bx, by, atan2(slope, MAP_LENGTH_RATIO * MAP_LENGTH_RATIO)


def bend_hanyang(parts):
    """Ease the landward alignment around Guishan, outside the bridgehead pavilions."""
    for obj in parts:
        for v in obj.data.vertices:
            x, y, z = v.co
            if y < -HANYANG_BEND_START:
                bx, by, _ = bend_point_and_yaw(x, y)
                v.co = (bx, by, z)
        obj.data.update()


def loft(part, rings):
    """Cap and join counterclockwise horizontal rings, from bottom to top."""
    n = len(rings[0])
    faces = [tuple(reversed(range(n)))]
    for j in range(len(rings) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    part.solid([point for ring in rings for point in ring], faces)


def round_ended(half_length, half_width, steps=6):
    """Plan of a round-ended pier: two half circles joined by straight sides."""
    centre = half_length - half_width
    plan = [(centre + half_width*cos(-pi/2 + i*pi/steps), half_width*sin(-pi/2 + i*pi/steps))
            for i in range(steps + 1)]
    return plan + [(-x, -y) for x, y in plan]


def pier_geometry(piers, caps, x0, y0):
    plan = round_ended(6.3, 1.66, steps=16)
    loft(piers, [[(x0 + x * scale, y0 + dy * scale, z) for x, dy in plan]
                 for z, scale in [(-3, 1.04), (.7, 1.02), (4.14 + DECK_LIFT, .95)]])
    loft(caps, [[(x0 + x * scale, y0 + dy * scale, z) for x, dy in plan]
                for z, scale in ((4.10 + DECK_LIFT, .98), (4.24 + DECK_LIFT, 1.03),
                                 (4.56 + DECK_LIFT, 1.03), (4.62 + DECK_LIFT, .99))])
    loft(caps, [[(x0 + x * scale, y0 + dy * scale, z) for x, dy in plan]
                for z, scale in ((.62, 1.035), (.84, 1.035))])


def bearing_geometry(footings, seats, saddles, x, y):
    # A sectional reading of the support: stone pad, lower sole plate, recessed saddle and cap.
    loft(footings, [[(x + dx * w, y + dy * d, z) for dx, dy in
                     ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    for z, w, d in ((4.57 + DECK_LIFT, .99, .83), (4.64 + DECK_LIFT, .99, .83),
                                    (4.70 + DECK_LIFT, .83, .69))])
    seats.box((x, y, 4.713 + DECK_LIFT), (1.52, 1.25, .075))
    side_plate(saddles, x, [(y - .49, 4.742 + DECK_LIFT), (y + .49, 4.742 + DECK_LIFT),
                            (y + .32, 4.875 + DECK_LIFT), (y + .21, 4.903 + DECK_LIFT),
                            (y - .21, 4.903 + DECK_LIFT), (y - .32, 4.875 + DECK_LIFT)], 1.03)
    for shoulder in (-1, 1):
        side_plate(seats, x + shoulder * .45,
                   [(y - .44, 4.74 + DECK_LIFT), (y + .44, 4.74 + DECK_LIFT),
                    (y + .29, 4.85 + DECK_LIFT), (y - .29, 4.85 + DECK_LIFT)], .19)
    seats.box((x, y, 4.904 + DECK_LIFT), (1.21, 1.05, .10))


def build_piers():
    abutments = Part("Bridge abutments", "granite", smooth_angle=50, bevel=(0.03, 1))
    pier_shaft = Part("Eight round-ended granite piers", "granite", smooth_angle=55, local_frame=True)
    pier_caps = Part("Pier caps and waterline courses", "stone", smooth_angle=55, local_frame=True)
    footings = Part("Dressed stone margins under truss bearings", "stone", smooth_angle=50, local_frame=True)
    seats = Part("Truss bearing sole plates and raised caps", "steel", smooth_angle=50, local_frame=True)
    saddles = Part("Bearing saddles and recessed side shoulders", "shadow", smooth_angle=50, local_frame=True)

    pier_geometry(pier_shaft, pier_caps, 0, 0)
    pier_matrices = [Matrix.Translation((0, y, 0)) for y in range(-56, 57, 16)]
    pier_shaft.instance(pier_matrices)
    pier_caps.instance(pier_matrices)

    for y in (-MAIN_END, MAIN_END):
        abutments.box((0, y, .76 + DECK_LIFT / 2), (11.3, 3.25, 7.65 + DECK_LIFT))
    abutments.finish()

    bearing_geometry(footings, seats, saddles, 0, 0)
    bearing_matrices = [Matrix.Translation((side * 4.18, y, 0))
                        for y in range(-MAIN_END, MAIN_END + 1, 16) for side in (-1, 1)]
    for part in (footings, seats, saddles):
        part.instance(bearing_matrices)


def side_plate(part, x, outline, depth):
    """Extrude a counterclockwise outline in the bridge's longitudinal elevation."""
    n = len(outline)
    vertices = [(xx, y, z) for xx in (x - depth / 2, x + depth / 2) for y, z in outline]
    faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
    faces.extend((i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n))
    part.solid(vertices, faces)


def steel_panel(dx, edge, *, detailed, distant=False):
    """One 16 m bay, centred on the riveted X. Both elevations share its floor beams."""
    truss = Part("Diamond lattice and cross girders", "bridgeSteel", local_frame=True)
    plates = Part("Riveted gussets and cantilever brackets", "shadow", local_frame=True)
    bolts = Part("Field rivets and lacing bars", "steel", local_frame=True)
    for x in (-dx, dx):
        for direction in (-1, 1):
            # H sections with two flanges. A thin solid stands in at map scale.
            a, b = (x, -8 * direction, 0), (x, 8 * direction, 16)
            if detailed:
                truss.beam(a, b, .13, .56)
                for k in (-1, 1):
                    delta = Vector((0, .201 * k, -.201 * k * direction))
                    truss.beam(Vector(a) + delta, Vector(b) + delta, .72, .079)
            else:
                truss.beam(a, b, .62, .57)

        if detailed:
            for offset in (-.28, .28):
                truss.box((x + offset, 0, 8), (.126, .41, 16))
            for j in range(16):
                a = (-1)**j * .28
                bolts.beam((x + a, 0, j), (x - a, 0, j + 1), .069)
        else:
            truss.box((x, 0, 8), (.52, .36, 16))

        if distant:
            continue  # Cross-girders and rivet plates merge into the silhouette at this distance.
        outline = ((-1.28, 7.34), (-.61, 6.72), (.61, 6.72), (1.28, 7.34),
                   (1.28, 8.66), (.61, 9.28), (-.61, 9.28), (-1.28, 8.66))
        side_plate(plates, x, outline, .81)
        sign = 1 if x > 0 else -1
        truss.beam((x, 0, 14.43), (sign * (edge - .63), 0, 16.88), .38, .32)
        if detailed:
            for y in (-7.99, 0):
                for z in (0, 16):
                    plates.box((x, y, z), (.86, 2.18 if y else 1.05, 1.73))
            for z in (7.2, 7.5, 8.5, 8.8):
                for y in (-.79, -.5, -.21, .21, .5, .79):
                    bolts.beam((x + sign*.39, y, z), (x + sign*.45, y, z), .072)

    if distant:
        return (truss,)
    truss.box((0, 0, 16.39), (2 * edge, .38, 1.05))
    truss.box((0, 0, .09), (2 * dx + 1.2, .44, 1.04))
    for z in (-.42, 16.20):
        truss.beam((-dx, -8, z), (dx, 8, z), .25)
        if detailed:
            truss.beam((dx, -8, z), (-dx, 8, z), .25)
    return truss, plates, bolts


def build_trusses_and_rail():
    truss_unit = Part("Three continuous grey steel truss units", "bridgeSteel", local_frame=True)
    unit_plates = Part("Chord flanges", "shadow", local_frame=True)
    railbed = Part("Lower railway bed and timber cross ties", "deck")
    rails = Part("Twin railway tracks and longitudinal stringers", "ink")
    deck_ribbon(railbed, 0, 7.78, (-107, 107), 0, .33, height=lambda _: 5.32 + DECK_LIFT)
    for side in (-1, 1):
        deck_ribbon(rails, side * 3.8, .29, (-107, 107), 0, .39, height=lambda _: 5.32 + DECK_LIFT)
    for track in profile.TRACKS:
        for offset in profile.rail_offsets(profile.MAP_RAIL_HEAD):
            for width, top, thickness in ((.065, 5.59 + DECK_LIFT, .17), (profile.MAP_RAIL_HEAD, 5.635 + DECK_LIFT, .058)):
                deck_ribbon(rails, track + offset, width, (-107, 107), 0, thickness,
                            height=lambda _, z=top: z)
        for y in range(-106, 107, 2):
            repeat_or_draw('rail_tie', (track, y, 5.38 + DECK_LIFT),
                           lambda tx=track, ty=y: railbed.box((tx, ty, 5.38 + DECK_LIFT), (2.43, .37, .15)))

    # Compress the full-scale cross-section to meet the piers and road in the city.
    for x in (-4.18, 4.18):
        for z in (LOWER_CHORD, UPPER_CHORD):
            truss_unit.box((x, 0, z), (.42, 47.95, .40))
            unit_plates.box((x, 0, z - .19), (.55, 47.93, .077))
            unit_plates.box((x, 0, z + .18), (.52, 47.93, .071))
        for y in (-23.92, -8, 8, 23.92):
            truss_unit.box((x, y, (LOWER_CHORD+UPPER_CHORD)/2), (.44, .28, UPPER_CHORD-LOWER_CHORD))
    truss_matrices = [Matrix.Translation((0, cy, 0)) for cy in (-48, 0, 48)]
    truss_unit.instance(truss_matrices)
    unit_plates.instance(truss_matrices)
    scale_x = 4.18 / profile.TRUSS_X
    # At city scale two neighbouring Xs can fall into one ink stroke. Keep the full
    # eight per span for close views and the editable Blender scene.
    for lod, pitch in (("near", 2), ("far", 4)):
        scale = (scale_x, pitch / profile.PANEL, (UPPER_CHORD-LOWER_CHORD)/16)
        panels = [placement((0, y, LOWER_CHORD), scale=scale)
                  for y in range(-MAIN_END + pitch//2, MAIN_END, pitch)]
        for part in steel_panel(profile.TRUSS_X, 5.95/scale_x, detailed=False, distant=lod == "far"):
            for obj in part.instance(panels, lod):
                if lod == "far":
                    obj.hide_render = obj.hide_viewport = True
    railbed.finish()
    rails.finish()


def deck_ribbon(part, x, width, stations, offset, thickness, height=road_height):
    """A closed strip with one cross-section at each change of slope."""
    lo, hi = min(stations), max(stations)
    # The long slabs need cross-sections in the curved interval before their vertices turn.
    bend = [-s for s in range(HANYANG_BEND_START, HANYANG_BEND_START + HANYANG_BEND_RUN + 1)
            if lo < -s < hi]
    stations = sorted({*stations, *bend})
    vertices = [(x + u*width/2, y, height(y) + offset + h)
                for y in stations for u, h in ((-1, -thickness), (1, -thickness), (1, 0), (-1, 0))]
    end = len(vertices) - 4
    faces = [(0, 1, 2, 3), (end+3, end+2, end+1, end)]
    for i in range(0, end, 4):
        for j in range(4):
            a, b = i+j, i+(j+1)%4
            faces.append((a, a+4, b+4, b))
    part.solid(vertices, faces)


def cast_profile(part, x, path, depth, half_width=.034):
    """Join a rectangular casting through the bends in a railing motif."""
    rings = []
    for i, (y, z) in enumerate(path):
        earlier, later = path[max(0, i-1)], path[min(i+1, len(path)-1)]
        dy, dz = (b-a for a, b in zip(earlier, later))
        section = half_width / hypot(dy, dz)
        rings.append([(x+u*depth/2, y+v*dz*section, z-v*dy*section)
                      for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    loft(part, rings)



def cast_flower_panel(part, x, y, motif, frame=None):
    """Simplify documented cast-iron designs as connected paper-cut silhouettes."""
    z = road_height(y)
    frame = part if frame is None else frame
    for edge in (-.71, .71):
        frame.box((x, y+edge, z+.675), (.092, .072, .80))
    frame.box((x, y, z+.325), (.083, 1.42, .069))
    frame.box((x, y, z+1.047), (.084, 1.42, .055))

    def stem(path, width=.024, *, depth):
        # Keep the cast branches connected without coplanar faces at junctions.
        cast_profile(part, x, [(y+u, z+h) for u, h in path], depth, width)

    def silhouette(outline):
        area = sum(a[0]*b[1]-a[1]*b[0] for a, b in zip(outline, outline[1:]+outline[:1]))
        points = outline if area > 0 else reversed(outline)
        side_plate(part, x, [(y+u, z+h) for u, h in points], .074)

    if motif == 0:  # Magpie on a flowering branch.
        stem([(-.69,.39),(-.39,.46),(-.16,.61),(.12,.65),(.35,.76),(.69,.89)], .030, depth=.060)
        stem([(-.42,.46),(-.31,.59),(-.28,.81),(-.32,1.025)], depth=.044)
        stem([(.30,.75),(.47,.61),(.69,.57)], depth=.026)
        silhouette([(-.22,.56),(-.03,.70),(.015,.77),(.105,.85),(.19,.84),(.24,.805),
                    (.30,.80),(.225,.766),(.195,.699),(.102,.647),(-.016,.642)])
        silhouette([(-.378,.782),(-.340,.785),(-.365,.834),(-.321,.862),(-.280,.815),
                    (-.254,.842),(-.215,.817),(-.231,.773),(-.293,.749)])
        silhouette([(.388,.620),(.461,.627),(.511,.602),(.505,.556),(.460,.553),(.420,.575)])
    elif motif == 1:  # Carp and lotus.
        stem([(-.60,.325),(-.53,.47),(-.47,.64),(-.39,.81),(-.37,1.023)], depth=.060)
        stem([(-.20,.325),(-.22,.52),(-.18,.69),(-.39,.81)], depth=.044)
        stem([(-.69,.411),(-.60,.385),(-.39,.342),(-.23,.325),(-.04,.333),
              (.16,.368),(.30,.394),(.46,.402),(.58,.428),(.69,.47)], depth=.031)
        stem([(.44,.398),(.48,.53),(.51,.64)], depth=.060)
        def casting(outline, center, depth, hole=None):
            # Narrow shoulders curve into the face of the casting. The eye is a separate
            # inner wall of the same shell, so head and body have one continuous surface.
            outline = list(outline)
            area = sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(outline,outline[1:]+outline[:1]))
            if area < 0:
                outline.reverse()
            count = len(outline)
            rim = [(u*.89+center[0]*.11,h*.89+center[1]*.11) for u,h in outline]
            rows = [(-depth,rim),(-depth*.52,outline),(depth*.52,outline),(depth,rim)]
            vertices = [(x+d,y+u,z+h) for d,row in rows for u,h in row]
            faces = []
            for j in range(3):
                for i in range(count):
                    a,b = j*count+i,j*count+(i+1)%count
                    faces.append((a,b,b+count,a+count))
            if hole is None:
                faces.extend((tuple(reversed(range(count))),tuple(range(3*count,4*count))))
            else:
                # Triangulate both annular caps with opposite windings and join the bore.
                hole_count = len(hole)
                vertices.extend((x+d,y+u,z+h) for d in (-depth,depth) for u,h in hole)
                loops = [[Vector(v) for v in row] for row in (rim,hole)]
                for triangle in tessellate_polygon(loops):
                    cap = list(triangle)
                    a,b,c = [(rim+hole)[i] for i in cap]
                    if (b[0]-a[0])*(c[1]-a[1]) < (b[1]-a[1])*(c[0]-a[0]):
                        cap.reverse()
                    bottom = lambda i: i if i<count else 4*count+i-count
                    top = lambda i: 3*count+i if i<count else 4*count+hole_count+i-count
                    faces.extend((tuple(bottom(i) for i in reversed(cap)),tuple(top(i) for i in cap)))
                for i in range(hole_count):
                    a,b = 4*count+i,4*count+(i+1)%hole_count
                    faces.append((a,b,b+hole_count,a+hole_count))
            part.solid(vertices, faces)

        def relief(path, depth, width):
            # A low rounded rib emerges from each cast face, with thinner ends.
            sides = 6
            for side in (-1, 1):
                rings = []
                for i, (u, h) in enumerate(path):
                    a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
                    du, dh = b[0] - a[0], b[1] - a[1]
                    length = hypot(du, dh)
                    scale = max(.0135, width * (.82 if i in (0, len(path) - 1) else 1))
                    rings.append([(x + side * (depth - .008) + .022 * cos(k * tau / sides),
                                   y + u + dh / length * scale * sin(k * tau / sides),
                                   z + h - du / length * scale * sin(k * tau / sides)) for k in range(sides)])
                vertices = [v for ring in rings for v in ring]
                faces = []
                for j in range(len(rings) - 1):
                    for i in range(sides):
                        a, b = sides * j + i, sides * j + (i + 1) % sides
                        faces.append((a, b, b + sides, a + sides))
                for start, (u, h) in [(0, path[0]), (sides * (len(rings) - 1), path[-1])]:
                    center = len(vertices)
                    vertices.append((x + side * (depth - .008), y + u, z + h))
                    for i in range(sides):
                        a, b = start + i, start + (i + 1) % sides
                        faces.append((center, b, a) if start == 0 else (center, a, b))
                part.solid(vertices, faces)

        casting([(-.540,.854),(-.509,.850),(-.479,.824),(-.482,.874),(-.467,.901),
                 (-.435,.880),(-.411,.832),(-.401,.886),(-.377,.934),(-.352,.953),
                 (-.332,.929),(-.328,.871),(-.310,.824),(-.293,.880),(-.264,.908),
                 (-.243,.887),(-.246,.848),(-.267,.807),(-.301,.778),(-.350,.765),
                 (-.407,.772),(-.457,.789),(-.511,.818)], (-.387,.826), .039)
        casting([(-.445,.623),(-.400,.666),(-.352,.707),(-.283,.733),(-.219,.740),
                 (-.151,.727),(-.090,.702),(-.054,.671),(-.111,.649),(-.181,.622),
                 (-.257,.602),(-.330,.599),(-.397,.609)], (-.252,.662), .042)
        relief([(-.407,.624),(-.352,.642),(-.292,.662),(-.221,.688),(-.157,.704)], .042, .010)

        fish = [(.047,.610),(.040,.642),(.065,.675),(.106,.702),(.161,.721),
                (.219,.739),(.292,.759),(.364,.758),(.436,.739),(.489,.712),
                (.528,.688),(.579,.728),(.642,.770),(.662,.765),(.656,.734),
                (.630,.675),(.644,.626),(.674,.578),(.656,.562),(.604,.582),
                (.531,.622),(.479,.593),(.418,.561),(.343,.540),(.278,.535),
                (.233,.526),(.177,.541),(.117,.552),(.076,.573)]
        eye = [(.124+.028*cos(i*tau/12),.649-.030*sin(i*tau/12)) for i in range(12)]
        casting(fish, (.339,.644), .047, eye)
        relief([(.217,.706),(.232,.677),(.235,.642),(.222,.605),(.200,.580)], .047, .014)
        relief([(.263,.614),(.291,.598),(.314,.579),(.328,.558)], .047, .013)
    else:  # A deer framed by plum branches.
        stem([(-.69,.414),(-.52,.550),(-.49,.756),(-.35,.895),(-.12,1.024)], .027, depth=.060)
        stem([(-.49,.758),(-.621,.869),(-.69,.967)], depth=.044)
        silhouette([(-.40,.827),(-.402,.879),(-.347,.887),(-.333,.947),(-.285,.936),
                    (-.274,.886),(-.226,.890),(-.231,.838),(-.305,.792)])
        silhouette([(-.38,.622),(-.318,.719),(-.213,.682),(.094,.676),(.189,.736),
                    (.266,.857),(.236,.903),(.290,.897),(.331,.933),(.347,.886),
                    (.443,.858),(.422,.815),(.334,.794),(.285,.650),(.194,.591),
                    (.174,.326),(.115,.326),(.087,.557),(-.147,.547),(-.224,.408),
                    (-.179,.326),(-.245,.326),(-.297,.433),(-.267,.590)])
        stem([(.344,.886),(.400,.944),(.393,1.028)], depth=.060)
        stem([(.389,.935),(.472,.964),(.493,1.021)], depth=.044)


def baluster_at(part, x, y, h, gourd):
    if gourd:
        part.lathe(((.040, .27), (.092, .49), (.044, .63), (.038, 1.06)),
                   center=(x, y, h), sides=5)
    else:
        part.box((x, y, h + .665), (.07, .068, .79))


def baluster(part, x, y):
    """A cast-iron picket; over the river it swells into the bridge's gourd baluster."""
    h, gourd = road_height(y), abs(y) < MAIN_END
    repeat_or_draw('gourd' if gourd else 'picket', (x, y, h), lambda: baluster_at(part, x, y, h, gourd))


def railing_post(part, x, y, h):
    part.box((x, y, h + .64), (.22, .21, .94))
    part.box((x, y, h + 1.09), (.28, .28, .13))


def outreach_lamp(pole, light):
    """The contemporary single arm faces in over the carriageway."""
    pole.cylinder(0, 0, 0, .68, .15, 8)
    pole.cylinder(0, 0, .68, 8.22, .079, 8)
    arm = [(0, 0, 7.40), (-.19, 0, 7.78), (-.54, 0, 8.02), (-1.27, 0, 8.16), (-2.57, 0, 8.18)]
    for a, b in zip(arm, arm[1:]):
        pole.beam(a, b, .088)
    light.box((-2.47, 0, 8.10), (.76, .31, .15))


def head_lamp(footing, standards, lamps, x, y, h):
    """Bridgehead lamp carrying a crown of five smooth porcelain globes."""
    footing.lathe(((.34, .15), (.33, .33), (.25, .40)), center=(x, y, h), sides=10)
    standards.lathe(((.19, .36), (.15, .94), (.105, 3.95)),
                    center=(x, y, h), sides=10)
    for k in range(4):
        a = k * tau / 4
        gx, gy = x + .42 * cos(a), y + .42 * sin(a)
        standards.beam((x, y, h + 3.55), (gx, gy, h + 3.78), .07)
        lamps.lathe(((.06, 3.76), (.17, 3.93), (.16, 4.08), (.05, 4.19)),
                    center=(gx, gy, h), sides=10)
    lamps.lathe(((.07, 3.95), (.19, 4.16), (.18, 4.33), (.05, 4.46)),
                center=(x, y, h), sides=10)


def repeated_parts():
    """Prototypes for the copies recorded while drawing the deck, placed after the bend."""
    steel = 'bridgeSteel'
    gourd = Part("Gourd balusters over the river", steel, smooth_angle=70, local_frame=True)
    picket = Part("Cast-iron pickets on the approaches", steel, local_frame=True)
    post = Part("Parapet posts and caps", steel, local_frame=True)
    baluster_at(gourd, 0, 0, 0, True)
    baluster_at(picket, 0, 0, 0, False)
    railing_post(post, 0, 0, 0)

    frame = Part("Openwork panel frames", steel, local_frame=True)
    motifs = [Part(f"Openwork cast iron: {name}", steel, smooth_angle=65, local_frame="micro")
              for name in ("magpie on a flowering branch", "carp and lotus", "deer and plum")]
    for motif, part in enumerate(motifs):
        cast_flower_panel(part, 0, 0, motif, frame if motif == 0 else Part("unused", steel))

    plaster = Part("Roadway luminaires", "plaster", smooth_angle=70, local_frame=True)
    standard = Part("Single outreach lamps", "shadow", smooth_angle=70, local_frame=True)
    outreach_lamp(standard, plaster)

    head_plaster = Part("Bridgehead lamp footings and globes", "plaster", smooth_angle=65, local_frame=True)
    head_standard = Part("Bridgehead five-globe lamp standards", "shadow", smooth_angle=65, local_frame=True)
    head_lamp(head_plaster, head_standard, head_plaster, 0, 0, 0)

    rail_tie = Part("Railway timber cross ties", "deck", local_frame=True)
    rail_tie.box((0, 0, 0), (2.43, .37, .15))

    for kind, part, lod in (
        ('gourd', gourd, None), ('picket', picket, None), ('post', post, None),
        ('flower', frame, None), ('flower0', motifs[0], 'near'),
        ('flower1', motifs[1], 'near'), ('flower2', motifs[2], 'near'),
        ('lamp', plaster, None), ('lamp', standard, None),
        ('head_lamp', head_plaster, None), ('head_lamp', head_standard, None),
        ('rail_tie', rail_tie, 'near'),
    ):
        part.instance(REPEATS.get(kind, []), lod)
    REPEATS.clear()


def build_road():
    paving = Part("Roadway and approach surfaces", "deck")
    walks = Part("Cantilevered walks, kerbs and markings", "plaster")
    railings = Part("Grey cast-iron parapets and gourd balusters", "bridgeSteel")
    deck_ribbon(paving, 0, 12.05, ROAD_STATIONS, 0, .51)
    deck_ribbon(walks, 0, .085, ROAD_STATIONS, .019, .025)
    for side in (-1, 1):
        deck_ribbon(walks, side * 5.47, 1.14, ROAD_STATIONS, .18, .29)
        x = side * 5.90
        for lo, hi in ((-154, -85), (-79, 79), (85, 154)):
            stations = [lo, *(y for y in ROAD_STATIONS if lo < y < hi), hi]
            for h, size in ((.29, .093), (1.09, .12)):
                deck_ribbon(railings, x, size, stations, h, size)
            bays = round((hi - lo) / 3.4)
            for i in range(bays + 1):
                y = lo + (hi - lo) * i / bays
                h = road_height(y)
                repeat_or_draw('post', (x, y, h), lambda px=x, py=y, ph=h: railing_post(railings, px, py, ph))
                if i == bays:
                    continue
                dy = (hi - lo) / bays
                for t in (.14, .27, .73, .86):
                    baluster(railings, x, y + dy * t)
                yc = y + dy * .5
                if abs(yc) < MAIN_END and i % 2 == 0:
                    motif = (i // 2) % 3
                    REPEATS.setdefault('flower', []).append(Matrix.Translation((x, yc, 0)))
                    REPEATS.setdefault(f'flower{motif}', []).append(Matrix.Translation((x, yc, 0)))
                else:
                    for t in (-.12, 0, .12):
                        baluster(railings, x, yc + dy * t)
        for y in range(-152, 153, 4):
            stations = sorted({y - .71, y + .71, *(p for p in ROAD_STATIONS if abs(p - y) < .71)})
            deck_ribbon(walks, side * 2.4, .080, stations, .021, .025)
        for y in range(-144, 145, 16):
            if abs(y) == 80:  # Keep the bridgehead passages clear.
                continue
            x = side * 5.65
            h = road_height(y)
            bx, by, yaw = bend_point_and_yaw(x, y)
            REPEATS.setdefault('lamp', []).append(placement(
                (bx, by, h+.18), yaw if side > 0 else yaw+pi, scale=(.59, .64, .49)))
        for y in (-88, 88):
            # Bridgehead lamps carry a crown of five globes.
            x, h = side * 5.65, road_height(y)
            bx, by, yaw = bend_point_and_yaw(x, y)
            REPEATS.setdefault('head_lamp', []).append(placement((bx, by, h), yaw))
    for part in (paving, walks, railings):
        part.finish()


def build_approaches():
    walls = Part("Granite arcade spandrels", "granite")
    moulding = Part("Arch rings and impost courses", "stone")
    # Ring mouldings project from the spandrels; the rail viaduct passes through the arcade.
    for sign in (-1, 1):
        for start in range(72, 144, 12):
            for side in (-1, 1):
                xs = sorted([side * 3.60, side * 4.68])
                ring_xs = sorted([side * 4.62, side * 4.82])
                shell, ring = [[], []], [[], []]
                for i in range(13):
                    t = i / 12
                    y = sign * (start + 6 - 5.25 * cos(pi * t))
                    top = road_height(y) - .48
                    # The shallower arches near grade still have positive legs.
                    spring = min(2.05, top * .23)
                    soffit = spring + (top - spring - .66) * sin(pi * t)
                    for j, x in enumerate(xs):
                        shell[j].extend([(x, y, soffit), (x, y, top)])
                        ring[j].extend([(ring_xs[j], y, soffit - .065), (ring_xs[j], y, soffit + .27)])
                for part, strips in ((walls, shell), (moulding, ring)):
                    vertices = strips[0] + strips[1]
                    step = len(strips[0])
                    faces = []
                    for k in range(0, step - 2, 2):
                        faces.extend([(k, k + 2, k + 3, k + 1),
                                      (step + k + 1, step + k + 3, step + k + 2, step + k),
                                      (k, step + k, step + k + 2, k + 2),
                                      (k + 3, step + k + 3, step + k + 1, k + 1)])
                    faces += [(0, 1, step + 1, step),
                              (step - 1, step - 2, 2 * step - 2, 2 * step - 1)]
                    # The approach on the opposite bank runs down in -Y.
                    part.solid(vertices, [tuple(reversed(f)) for f in faces] if sign > 0 else faces)
        for ay in [72, 84, 96, 108, 120, 132, 144]:
            y = sign * ay
            h = road_height(y) - .48
            for x in (-4.13, 4.13):
                walls.box((x, y, (h - 1.8) / 2), (1.48, 1.55, h + 1.8))
                moulding.box((x, y, h * .62), (1.64, 1.75, .25))
        # The lower railway continues over stone on each shore before it reaches grade.
        deck_ribbon(walls, 0, 9.55, sorted((sign*72, sign*107)), 0, 1.04, height=lambda _: 4.90 + DECK_LIFT)
        walls.box((0, sign*106.6, 2.19 + DECK_LIFT/2), (11.4, 1.58, 5.35 + DECK_LIFT))
        for x in (-4.8, 4.8):
            deck_ribbon(moulding, x, .39, sorted((sign*72, sign*144)), -.45, .42)
        deck_ribbon(walls, 0, 11.36, sorted((sign*144, sign*154)), -.48, 3.1)
    walls.finish()
    moulding.finish()


def octagonal_ring(cx, cy, radius, cut, z):
    outline = [(radius, radius - cut), (radius - cut, radius),
               (-radius + cut, radius), (-radius, radius - cut),
               (-radius, -radius + cut), (-radius + cut, -radius),
               (radius - cut, -radius), (radius, -radius + cut)]
    return [(cx + x, cy + y, z) for x, y in outline]


def eave_ring(cx, cy, radius, cut, z, curl):
    corners = octagonal_ring(cx, cy, radius, cut, z)
    points = []
    for i, (x, y, _) in enumerate(corners):
        points.append((x, y, z+curl))
        if i % 2:
            xx, yy, _ = corners[(i+1) % len(corners)]
            points.append(((x+xx)/2, (y+yy)/2, z))
    return points


def pavilion_top(detailed):
    """Reusable bridgehead above pavement level. The centre is an open passage."""
    stone = Part("Bridgehead pavilion corner shafts", "granite")
    sill = Part("Carved cornices and hip ridges", "stone")
    shadow = Part("Cornice soffits and masonry joints", "shadow")
    tile = Part("Two sweeping stone eaves", "granite")
    metal = Part("Lantern finial", "bronze", smooth_angle=45)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx*(profile.OPENING/2 + .36), sy*2.59
            stone.box((x, y, 1.77), (.72, .72, 3.22))
            sill.box((x, y, .34), (.83, .83, .33))
            sill.box((x, y, 3.23), (.91, .91, .34))
            if detailed:
                for h, w in ((.53, .79), (3.04, .81), (3.40, 1.02)):
                    sill.box((x, y, h), (w, w, .09))
                shadow.box((x, y+sy*.367, 1.74), (.43, .024, 1.98))
                stone.box((x, y+sy*.379, 1.74), (.36, .034, 1.91))
    stone.box((0, 0, 3.49), (5.98, 5.98, .40))
    shadow.box((0, 0, 3.80), (6.01, 6.01, .24))
    stone.box((0, 0, 4.85), (4.55, 4.55, .90))
    if detailed:
        for i in range(4):
            a = i*pi/2
            for n in range(-4, 5):
                u = n*.665
                sill.box((2.98*cos(a)-u*sin(a), 2.98*sin(a)+u*cos(a), 3.80),
                         (.48, .16, .34), a)
            for n in range(-3, 4):
                u = n*.674
                shadow.box((2.278*cos(a)-u*sin(a), 2.278*sin(a)+u*cos(a), 4.88),
                           (.017, .017, .58), a)
            for sign in (-1, 1):
                u = sign*.68
                sill.box((2.33*cos(a)-u*sin(a), 2.33*sin(a)+u*cos(a), 4.88),
                         (.154, .112, .60), a)
            sill.lathe(((.14, 4.44), (.113, 4.82), (.159, 4.92), (.09, 5.01), (0, 5.04)),
                       center=(2.32*(cos(a)-sin(a)), 2.32*(sin(a)+cos(a)), 0), sides=10)

    # Refit the Tripo section against the two tiers and four hip lines in photos 04–05.
    for z, r, neck, rise, curl in ((4.06, 3.50, 2.20, .54, .22), (5.34, 2.91, .38, 1.50, .32)):
        rings = [eave_ring(0, 0, r, .18, z-.17, curl)]
        for u, v in profile.roof_profile():
            rings.append(eave_ring(0, 0, neck+(r-neck)*u, .08+.10*u,
                                   z+rise*v, curl*u**2))
        loft(tile, rings)
        loft(sill, [eave_ring(0, 0, r+.032, .18, h, curl) for h in (z-.22, z-.14)])
        loft(shadow, [eave_ring(0, 0, w, .18, h, curl) for w, h in ((r-.30, z-.31), (r, z-.22))])
        if detailed:
            for i in range(0, 12, 3):
                spine = [Vector(ring[i])+Vector((0, 0, .025)) for ring in rings[1:]]
                for a, b in zip(spine, spine[1:]):
                    sill.beam(a, b, .095, .12)
                x, y, h = spine[0]
                metal.lathe(((.084, h-.06), (.073, h+.08), (.11, h+.13), (.01, h+.29)),
                            center=(x, y, 0), sides=8)
    metal.lathe(((.41, 6.81), (.36, 6.98), (.275, 7.04), (.332, 7.09), (.25, 7.14),
                 (.275, 7.35), (.32, 7.41), (.30, 7.48), (.15, 7.62), (.06, 7.64),
                 (0, profile.TOP)), sides=16)
    return stone, sill, shadow, tile, metal


def build_towers():
    body = Part("Bridgehead granite shafts", "granite")
    trim = Part("Lookout stone cornices and window surrounds", "stone")
    corbel = Part("Lotus corbels", "stone", smooth_angle=55)
    glass = Part("Arched ironwork gallery windows", "shadow")
    tracery = Part("Copper casements and diamond tracery", "bridgeSteel")
    plinth = Part("Granite tower bases and gallery apron", "granite")
    pavilions = []
    for cy in (-82, 82):
        road_z = road_height(cy)
        for cx in (-8.6, 8.6):
            # The pavement enters the pavilion at the top of its masonry lift shaft.
            loft(body, [octagonal_ring(cx, cy, r, cut, h) for h, r, cut in
                        [(-1.2, 2.78, .16), (.52, 2.78, .16), (.82, 2.53, .12),
                         (road_z-.89, 2.53, .12), (road_z-.53, 2.86, .16), (road_z+.07, 2.89, .20)]])
            loft(plinth, [octagonal_ring(cx, cy, r, .45, h) for h, r in
                          [(.13, 2.87), (.49, 2.87), (.71, 2.67), (.84, 2.55)]])
            loft(trim, [octagonal_ring(cx, cy, r, .45, h) for h, r in
                        [(road_z-.13, 2.86), (road_z+.08, 3.20), (road_z+.22, 3.20)]])
            side = 1 if cx > 0 else -1
            for u in (-1.81, 0, 1.81):
                trim.beam((cx+side*2.52, cy+u, road_z-.94),
                          (cx+side*3.10, cy+u, road_z-.04), .23, .28)
            # The sidewalk fans out to the gate on both sides of each shaft.
            for direction in (-1, 1):
                a, b = cy + direction*2.88, cy + direction*3.58
                rim = [(5.32, a, road_z+.22), (11.13, a, road_z+.22),
                       (6.12, b, road_height(b)+.18), (5.32, b, road_height(b)+.18)]
                loft(trim, [[(side*x, y, h+dh) for x, y, h in rim[::side*direction]]
                            for dh in (-.42, 0)])
            pavilions.append(placement((cx, cy, road_z), scale=(.84, .84, .69)))
            for face in range(4):
                a = face * pi / 2
                def point(u, v, z):
                    return (cx + u * cos(a) - v * sin(a), cy + u * sin(a) + v * cos(a), z)

                outward = face == (3 if cx > 0 else 1)
                if not outward:
                    for z in (2.49, 4.56, 6.63, 8.70):
                        glass.box(point(0, 2.55, z), (.84, .078, .94), a)
                        for u in (-.45, .45):
                            trim.box(point(u, 2.59, z), (.095, .121, 1.05), a)
                        tracery.box(point(0, 2.59, z), (.080, .101, .94), a)
                        trim.box(point(0, 2.59, z+.49), (.99, .13, .08), a)
                        trim.box(point(0, 2.61, z-.49), (1.02, .17, .10), a)
                    continue

                # The river-facing niche has a tall copper window and a lotus-shaped corbel.
                width, bottom, spring = 1.26, 3.76, road_z-1.74
                contour = [(-width / 2, bottom), (width / 2, bottom)]
                contour += [(width * .5 * cos(i * pi / 16), spring + width * .5 * sin(i * pi / 16))
                            for i in range(17)]
                n = len(contour)
                pane = [point(u, v, z) for v in (2.51, 2.56) for u, z in contour]
                panel_faces = [tuple(range(n)), tuple(reversed(range(n, n*2)))]
                panel_faces.extend((i, i+n, (i+1)%n+n, (i+1)%n) for i in range(n))
                glass.solid(pane, panel_faces)
                for i, (u, z) in enumerate(contour):
                    uu, zz = contour[(i+1)%n]
                    trim.beam(point(u, 2.58, z), point(uu, 2.58, zz), .10, .11)
                for row in range(10):
                    z = bottom + row*(spring-bottom)/10
                    for u in (-.39, 0, .39):
                        tracery.beam(point(u-.18, 2.58, z+.25), point(u, 2.58, z+.49), .051)
                        tracery.beam(point(u, 2.58, z+.49), point(u+.18, 2.58, z+.25), .051)
                        tracery.beam(point(u+.18, 2.58, z+.25), point(u, 2.58, z+.01), .051)
                        tracery.beam(point(u, 2.58, z+.01), point(u-.18, 2.58, z+.25), .051)
                # The long window ends in a half-round lotus balcony cut into the shaft.
                for z, radius, depth, thickness in ((-.63, .39, .24, .13), (-.46, .64, .44, .23),
                                                      (-.22, .95, .71, .25), (-.02, 1.06, .79, .16)):
                    outline = [point(radius*cos(i*pi/16), 2.52+depth*sin(i*pi/16), bottom+z)[:2]
                               for i in range(17)]
                    corbel.prism(outline, bottom+z-thickness/2, bottom+z+thickness/2)
                for i in range(17):
                    angle = i*pi/16
                    c, s = cos(angle), sin(angle)
                    u, v = 1.02*c, 2.52+.77*s
                    if i % 2 == 0 or i in (0, 16):
                        corbel.box(point(u, v, bottom+.20), (.09, .09, .29), a)
                        corbel.beam(point(.62*c, 2.52+.43*s, bottom-.49),
                                    point(.94*c, 2.52+.71*s, bottom-.21), .095)
                    if i < 16:
                        next_angle = (i+1)*pi/16
                        corbel.beam(point(u, v, bottom+.36),
                                    point(1.02*cos(next_angle), 2.52+.77*sin(next_angle), bottom+.36), .101)
                for u in (-2.39, -1.6, -.8, 0, .8, 1.6, 2.39):
                    trim.box(point(u, 3.10, road_z+.52), (.094, .105, .65), a)
                for z in (road_z+.30, road_z+.84):
                    trim.box(point(0, 3.10, z), (4.88, .15, .08), a)

    for part in pavilion_top(False):
        part.instance(pavilions)
    for part in (body, trim, corbel, glass, tracery, plinth):
        part.finish()


GLYPHS = runpy.run_path(str(Path(__file__).with_name('glyphs.gen.py')))['GLYPHS']


def carve(part, text, origin, normal, top, pitch, scale, depth, across=0):
    """Vertical text read top to bottom on a wall facing `normal` (a horizontal unit vector)."""
    nx, ny = normal
    rx, ry = -ny, nx    # The viewer faces -normal; right = (-normal) x up.
    relief = bpy.data.curves.new("Tablet inscription", 'CURVE')
    relief.dimensions = '2D'
    relief.fill_mode = 'BOTH'
    relief.extrude = depth
    for i, char in enumerate(text):
        for contour in GLYPHS[char]:
            points = [tuple(map(int, coord.split(','))) for coord in contour.split()]
            loop = relief.splines.new('POLY')
            loop.points.add(len(points) - 1)
            for point, (u, v) in zip(loop.points, points):
                point.co = (across + (u-500)*scale, top - i*pitch + (v-398)*scale, 0, 1)
            loop.use_cyclic_u = True
    cutter = bpy.data.objects.new(relief.name, relief)
    bpy.context.collection.objects.link(cutter)
    evaluated = cutter.evaluated_get(bpy.context.evaluated_depsgraph_get())
    lettering = evaluated.to_mesh()
    welded = bmesh.new()
    try:
        welded.from_mesh(lettering)
        bmesh.ops.remove_doubles(welded, verts=list(welded.verts), dist=1e-6)
        welded.to_mesh(lettering)
        ox, oy = origin
        # Keep the visible face while bedding the back of each stroke in the stone.
        lift = depth - .003
        part.solid([(ox + nx*(lift + v.co.z) + rx*v.co.x, oy + ny*(lift + v.co.z) + ry*v.co.x, v.co.y)
                    for v in lettering.vertices],
                   [poly.vertices for poly in lettering.polygons])
    finally:
        welded.free()
        evaluated.to_mesh_clear()
        bpy.data.objects.remove(cutter, do_unlink=True)
        bpy.data.curves.remove(relief)


def parapet_tablet(x, y, road, lettering=True):
    """Dated tablet in the Wuchang parapet, facing the footway."""
    frame = Part("Wuchang parapet end post", "stone", local_frame="micro")
    face = Part("Dressed stone tablet", "enamelWhite", local_frame="micro")
    z = road + .743
    frame.box((x, y, z-.014), (.39, .85, 1.23))
    frame.box((x, y, z+.601), (.452, .904, .09))
    frame.box((x, y, z-.572), (.47, .89, .144))
    face.box((x-.204, y, z), (.042, .596, 1.042))
    for s in (-1, 1):
        frame.box((x-.223, y+s*.316, z), (.047, .037, 1.086))
        frame.box((x-.223, y, z+s*.534), (.047, .65, .034))
    if lettering:
        letters = Part("長江大橋 · 一九五七年十月", "shadow", local_frame="micro")
        origin = (x-.226, y)
        carve(letters, "長江大橋", origin, (-1, 0), z+.339, .229, .000209, .008)
        carve(letters, "一九五七年十月", origin, (-1, 0), z+.21, .075, .000068, .006, across=-.191)
        letters.finish()
    frame.finish()
    face.finish()


def build():
    REPEATS.clear()
    original = set(bpy.context.scene.objects)
    build_piers()
    build_trusses_and_rail()
    build_road()
    build_approaches()
    bend_hanyang(set(bpy.context.scene.objects) - original)
    repeated_parts()
    build_towers()
    parapet_tablet(5.9, 86.24, road_height(86.24))
