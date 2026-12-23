"""Yellow Crane Tower. Dimensions are in the map's exaggerated landmark units."""
from math import atan2, cos, hypot, sin, tau
from pathlib import Path
import runpy

import bmesh
import bpy

from mesh import Part, placement


# Repeated ornaments, balusters, columns and brackets are modelled once and instanced.
REPEATS = {}


def repeat(kind, location, angle=0.0, scale=(1, 1, 1)):
    REPEATS.setdefault(kind, []).append(placement(location, angle, scale))


def turn(x, y, side):
    return ((x, y), (-y, x), (-x, -y), (y, -x))[side]


# One quarter of the roof, beginning on the broad projecting central gallery.
# Two gallery corners and one diagonal wing per quarter give twelve tips per storey.
QUARTER = ((-.45, -1, 1), (.45, -1, 1), (.46, -.76, 0),
           (.83, -.83, .85), (.76, -.46, 0))
PERIMETER = [(*turn(x, y, side), lift)
             for side in range(4) for x, y, lift in QUARTER]


def perimeter(radius):
    return [(x * radius, y * radius) for x, y, _ in PERIMETER]


def clipped_square(radius, bevel):
    return [turn(x, -radius, side) for side in range(4)
            for x in (-radius + bevel, radius - bevel)]


def edges(points):
    return zip(points, points[1:] + points[:1])


def terrace():
    plinth = Part('Terrace - stone courses and stair flights', 'stone', smooth_angle=60, bevel=(0.03, 1))
    coping = Part('Terrace - pale coping and pierced balustrade', 'plaster')
    for r, z0, z1 in ((11.9, -7, .15), (12.2, .15, .45), (11.6, .45, 1.55),
                      (11.8, 1.55, 1.85), (11.35, 1.85, 2.28)):
        plinth.prism(clipped_square(r, 1.4), z0, z1)
    coping.prism(clipped_square(11.55, 1.5), 2.28, 2.48)
    for side in range(4):
        # Two opposite staircases cut real openings in the balustrade.
        intervals = [(-9.9, -3.4), (3.4, 9.9)] if side % 2 == 0 else [(-9.9, 9.9)]
        if side % 2 == 0:
            for i in range(8):
                z = (i + 1) * .31
                p = turn(0, -15.20 + .51 * i, side)
                plinth.box((*p, z / 2), (6.4, .53, z))
            for x in (-3.33, 3.33):
                # Each stair cheek has an outward cap, carved newels and a sloped handrail.
                coping.beam((*turn(x, -15.4, side), .43),
                            (*turn(x, -11.4, side), 2.86), .32, .26)
                for y, z in ((-15.34, .27), (-13.40, 1.45), (-11.46, 2.43)):
                    px, py = turn(x, y, side)
                    repeat('stair_newel', (px, py, z), side * tau / 4)
                    repeat('post_finial', (px, py, z + .645), side * tau / 4, (.84, .84, .84))
        for lo, hi in intervals:
            bays = max(2, round((hi - lo) / 2.65))
            for i in range(bays + 1):
                u = lo + (hi - lo) * i / bays
                x, y = turn(u, -11.18, side)
                repeat('terrace_post', (x, y, 2.48), side * tau / 4)
                repeat('post_finial', (x, y, 3.675), side * tau / 4)
                if i == bays:
                    continue
                v = lo + (hi - lo) * (i + 1) / bays
                for h, width in ((2.77, .22), (3.35, .19)):
                    coping.beam((x, y, h), (*turn(v, -11.18, side), h), width)
                coping.beam((*turn(u + (v-u)*.5, -11.18, side), 2.74),
                            (*turn(u + (v-u)*.5, -11.18, side), 3.35), .16)
        coping.beam((*turn(9.9, -11.18, side), 3.35),
                    (*turn(11.18, -9.9, side), 3.35), .19)
    plinth.finish()
    coping.finish()


def raised_tile(part, path, radius, height):
    """A continuous crested tile, open where it beds into the roof."""
    verts = []
    for i, point in enumerate(path):
        prev, nxt = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        dx, dy = nxt[0] - prev[0], nxt[1] - prev[1]
        length = hypot(dx, dy)
        if length < 1e-8:
            return
        nx, ny = -dy / length * radius, dx / length * radius
        x, y, z = point
        verts.extend(((x + nx, y + ny, z), (x, y, z + height), (x - nx, y - ny, z)))
    faces = [(j+k, j+k+1, j+k+4, j+k+3)
             for j in range(0, len(verts) - 3, 3) for k in range(2)]
    part.solid(verts, faces)


# The crown is a small square pyramid: four lifted corners and four straight eaves.
CROWN = [(*turn(x, y, side), lift) for side in range(4) for x, y, lift in ((-1, -1, 1), (0, -1, 0))]
# Fish-tail ridge ornament in (along, up) units: a body rising from the ridge and a split tail.
FISH = ((0, 0), (.13, .04), (.20, .20), (.15, .40), (.25, .56), (.30, .78), (.17, .66),
        (.09, .84), (.02, .64), (-.10, .74), (-.05, .52), (-.02, .34), (-.10, .14), (-.08, 0))


def fin(part, origin, direction, outline, scale, thickness):
    """Extrude an (along, up) outline sideways, standing on origin and facing direction."""
    dx, dy = direction
    length = hypot(dx, dy)
    dx, dy = dx / length, dy / length
    nx, ny = dy, -dx   # direction x up: the extrusion axis.
    uh = list(outline)
    area2 = sum(u * uh[(i+1) % len(uh)][1] - h * uh[(i+1) % len(uh)][0]
                for i, (u, h) in enumerate(uh))
    if area2 < 0:
        uh.reverse()
    n = len(uh)
    ox, oy, oz = origin
    verts = [(ox + dx*u*scale + nx*s*thickness/2, oy + dy*u*scale + ny*s*thickness/2, oz + h*scale)
             for s in (-1, 1) for u, h in uh]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    faces.extend((i, (i+1) % n, (i+1) % n + n, i + n) for i in range(n))
    part.solid(verts, faces)


def roof(level, radius, neck, eave_z, height, outline=PERIMETER, counts=(14, 4, 5, 5, 4),
         bay_rise=0.0):
    tiles = Part(f'{level} - gold glazed roof and field tiles', 'roofGold')
    ridges = Part(f'{level} - rolled hips and sweeping eaves', 'bronze')
    soffit = Part(f'{level} - underside and eave fascia', 'timber')
    # Sample straight eave runs more closely across the wide gallery than in a valley.
    # On the storeys, each projecting gallery carries its own roof: its straight front
    # eave stands above the diagonal wings and drops back to them at the valleys.
    stations = []
    for i, (a, b) in enumerate(edges(outline)):
        edge = i % len(counts)
        count = counts[edge]
        for j in range(count):
            t = j / count
            x, y = (a[k] + (b[k] - a[k]) * t for k in (0, 1))
            curl = a[2] * (1-t)**3.7 + b[2] * t**3.7
            bay = 0.0
            if bay_rise:
                bay = (1.0, (1-t)**1.6, 0.0, 0.0, t**1.6)[edge]
            stations.append((x, y, curl, j == 0 and a[2] > 0, j % 2 == 0, bay, edge == 0))

    def point(station, v):
        x, y, curl, _, _, bay = station[:6]
        # The upper ring returns to the wall while the outer four bays reach forward.
        r = radius + (neck - radius) * v
        wing = 1 + .043 * curl * (1-v)**2
        return (x * r * wing, y * r * wing,
                eave_z + height * v**1.65 + (1.18 if level == 1 else 1.38) * curl * (1-v)**2.8
                + bay_rise * bay * (1-v)**1.3)

    n = len(stations)
    rows = (0, .15, .34, .56, .78, 1)
    top = [point(station, v) for v in rows for station in stations]
    faces = []
    for j in range(len(rows)-1):
        for i in range(n):
            a, b = j*n+i, j*n+(i+1)%n
            faces.extend(((a, b, b+n), (a, b+n, a+n)))
    # Close the neck under the balcony or crown. The ring is star-shaped about (0, 0).
    center = len(top)
    top.append((0, 0, eave_z + height))
    neck_start = (len(rows)-1)*n
    faces.extend((neck_start+i, neck_start+(i+1)%n, center) for i in range(n))
    tiles.solid(top, faces)
    # Matching triangles give the curved roof a constant vertical thickness, including its tips.
    lower = [(x, y, z-.20) for x, y, z in top]
    soffit.solid(lower, [face[::-1] for face in faces])
    soffit.solid(top[:n] + lower[:n],
                 [(i, i+n, (i+1)%n+n, (i+1)%n) for i in range(n)])
    raised_tile(ridges, top[:n] + [top[0]], .105, .09)
    size = 1.25 if level == 'crown' else 1.55 if level == 1 else 1.3
    for station in stations:
        x, y, curl, hip, field, bay, front = station
        if hip:
            path = [point(station, v) for v in rows]
            raised_tile(ridges, path, .12, .15)
            # A short rolled lip, then a glazed fish-tail ornament and two gilt nails up the hip.
            length = hypot(x, y)
            dx, dy = x / length, y / length
            repeat('lip', path[0], atan2(dy, dx))
            seat = tuple(p + .22*(q-p) for p, q in zip(path[0], path[1]))
            repeat('fish', (seat[0], seat[1], seat[2] + .08), atan2(dy, dx), (size, .10, size))
            for f in (.42, .62):
                stud = tuple(p + f*(q-p) for p, q in zip(path[0], path[1]))
                repeat('stud', (stud[0], stud[1], stud[2] + .16))
        elif field:
            path = [point(station, v) for v in rows[:-1]]
            # Stop the tile before the neck, following the final planar mesh edge.
            end = point(station, 1)
            path.append(tuple(a + .60*(b-a) for a, b in zip(path[-1], end)))
            raised_tile(tiles, path, .055, .055)
            # A pointed drip tile hangs below the eave at the foot of each rib.
            ex, ey, ez = path[0]
            repeat('drip', (ex, ey, ez - .17), atan2(y, x) + tau/8)
    if bay_rise:
        # The gallery roof's own main ridge runs along the facade, closed by two ornaments.
        for side in range(4):
            run = [s for s in stations[side*n//4:(side+1)*n//4] if s[6]]
            run.append(stations[(side*n//4 + len(run)) % n])
            path = [point(s, .40) for s in run]
            path = [(px, py, pz + .10) for px, py, pz in path]
            raised_tile(ridges, path, .16, .30)
            for end, other in ((path[0], path[1]), (path[-1], path[-2])):
                repeat('fish', (end[0], end[1], end[2] + .18), atan2(end[1]-other[1], end[0]-other[0]),
                       (size * 1.25, .12, size * 1.25))
    for part in (tiles, ridges, soffit):
        part.finish()


def drum(base, top, radius):
    """Short square drum between the fifth roof and the crown."""
    wall = Part('Crown - vermilion drum', 'vermilion', smooth_angle=60, bevel=(0.025, 1))
    band = Part('Crown - blue-green drum frieze', 'glaze', smooth_angle=60, bevel=(0.02, 1))
    wall.prism(clipped_square(radius, radius*.18), base - .3, top - .28)
    band.prism(clipped_square(radius*1.04, radius*.19), top - .30, top)
    wall.finish()
    band.finish()


def gallery(level, radius, floor, clear):
    deck = Part(f'{level} - balcony deck and sills', 'timber')
    columns = Part(f'{level} - vermilion columns and rails', 'vermilion')
    rail_fret = Part(f'{level} - diamond balcony fretwork', 'vermilion')
    painted = Part(f'{level} - blue-green tie beams', 'glaze')
    interior = Part(f'{level} - recessed screens', 'shadow')
    panels = Part(f'{level} - ochre window transoms', 'plaster')
    deck.prism(perimeter(radius * 1.055), floor, floor + .29)
    interior.prism(clipped_square(radius * .64, radius * .16), floor + .28, floor + clear)
    top = floor + clear
    for side in range(4):
        def at(x, y, z):
            return (*turn(x, y, side), z)

        def box(part, x, y, z, w, d, h):
            part.box(at(x, y, z), (w, d, h), side*tau/4)

        # The openings sit behind a deep gallery, in contrast to its outer columns.
        for i in (-1, 0, 1):
            x = i * radius * .294
            w = radius * .25
            box(panels, x, -radius*.645, top-.74, w, .10, .36)
            box(columns, x - w*.55, -radius*.66, floor+clear*.5, .13, .14, clear-.60)
            box(columns, x, -radius*.66, top-.74, .07, .15, .4)
        box(painted, 0, -radius*.925, top-.27, radius*.92, .29, .29)
        box(deck, 0, -radius*.927, top-.05, radius*.99, .38, .15)

        # Outer square galleries and the four diagonal returns have their own columns.
        positions = [(-radius*.43, -radius*.92), (-radius*.15, -radius*.92),
                     (radius*.15, -radius*.92), (radius*.43, -radius*.92),
                     (radius*.73, -radius*.73)]
        for x, y in positions:
            cx, cy = turn(x, y, side)
            repeat('col_ground' if level == 1 else 'col_upper', (cx, cy, floor + .28))
            repeat('col_base', (cx, cy, floor + .28), 0.0, (1.22, 1.22, 1.0) if level == 1 else (1.0, 1.0, 1.0))
            box(painted, x, y, top-.26, .74, .42, .17)
            repeat('bracket', at(x, y, top), side*tau/4)

        if level == 1:
            continue
        for (x0, y0, _), (x1, y1, _) in list(edges(PERIMETER))[5*side:5*side+5]:
            x0, y0, x1, y1 = (v * radius * 1.025 for v in (x0, y0, x1, y1))
            def rail(t, h):
                return (x0 + t*(x1-x0), y0 + t*(y1-y0), floor + h)
            bays = max(1, round(hypot(x1-x0, y1-y0) / 1.25))
            for h in (.46, .98):
                columns.beam(rail(0, h), rail(1, h), .11)
            for j in range(bays):
                a, b = j/bays, (j+1)/bays
                columns.beam(rail(a, .29), rail(a, 1.04), .13)
                if y0 == y1 or x0 == x1:
                    rail_fret.beam(rail(a, .47), rail((a+b)/2, .89), .072)
                    rail_fret.beam(rail((a+b)/2, .89), rail(b, .47), .072)
    for part in (deck, columns, painted, interior, panels):
        part.finish()
    rail_fret.finish('near')


# The inscriptions read right to left. Outlines come from tools/fonts/glyphs.py
# (LXGW WenKai TC, SIL Open Font License 1.1), not from the original calligraphy.
_GENERATED = runpy.run_path(str(Path(__file__).with_name('glyphs.gen.py')))
GLYPHS = _GENERATED['GLYPHS']
# turn() sides 0-3 face south, east, north and west.
TOP_TEXT = dict(zip((3, 1, 0, 2), _GENERATED['INSCRIPTIONS']['top']))
GROUND_TEXT = dict(zip((3, 1, 0, 2), _GENERATED['INSCRIPTIONS']['ground']))


def raised_inscription(gold, text, side, face_y, z, pitch, scale, depth, *,
                       vertical=False, face_only=False, center_x=0):
    """Raised glyphs on the board face; local +x is the viewer's right on every side."""
    relief = bpy.data.curves.new("Inscription outlines", 'CURVE')
    relief.dimensions = '2D'
    relief.fill_mode = 'BOTH'
    relief.extrude = depth
    n = len(text)
    # Read right to left on horizontal plaques and top to bottom on vertical ones.
    for i, char in enumerate(text if vertical else reversed(text)):
        advance = (i - (n-1)/2)*pitch
        dx, dy = (0, -advance) if vertical else (advance, 0)
        for contour in GLYPHS[char]:
            points = [tuple(map(int, point.split(','))) for point in contour.split()]
            loop = relief.splines.new('POLY')
            loop.points.add(len(points) - 1)
            for point, (x, y) in zip(loop.points, points):
                point.co = (center_x + dx + (x-500)*scale,
                            dy + (y-398)*scale*1.13, 0, 1)
            loop.use_cyclic_u = True
    cutter = bpy.data.objects.new("Inscription outlines", relief)
    bpy.context.collection.objects.link(cutter)
    evaluated = cutter.evaluated_get(bpy.context.evaluated_depsgraph_get())
    lettering = evaluated.to_mesh()
    welded = bmesh.new()
    try:
        # The fill and the extrusion supply separate boundary vertices. Weld the
        # inscription itself so each raised glyph is an editable closed solid.
        welded.from_mesh(lettering)
        bmesh.ops.remove_doubles(welded, verts=list(welded.verts), dist=1e-6)
        welded.to_mesh(lettering)
        vertices = [(*turn(v.co.x, face_y-v.co.z, side), z+v.co.y)
                    for v in lettering.vertices]
        gold.solid(vertices, [p.vertices for p in lettering.polygons if not face_only or p.normal.z > .99])
    finally:
        welded.free()
        evaluated.to_mesh_clear()
        bpy.data.objects.remove(cutter, do_unlink=True)
        bpy.data.curves.remove(relief)


def upright(part, side, outline, y0, y1):
    """Extrude an (x, z) outline across the facade normal, from y0 to y1."""
    xz = list(outline)
    area2 = sum(x * xz[(i+1) % len(xz)][1] - z * xz[(i+1) % len(xz)][0]
                for i, (x, z) in enumerate(xz))
    if area2 < 0:
        xz.reverse()
    n = len(xz)
    faces = [tuple(range(n)), tuple(reversed(range(n, 2*n)))]
    faces.extend((i, i+n, (i+1) % n + n, (i+1) % n) for i in range(n))
    part.solid([(*turn(x, y, side), z) for y in (y0, y1) for x, z in xz], faces)


def board(parts, side, y, z, width, height, depth, insets=((.04, .046), (.18, .034))):
    """Black-lacquer board with two gilded fillets, standing proud of y toward the viewer."""
    lacquer, gold = parts

    def box(part, x, normal, h, w, d, t):
        part.box((*turn(x, normal, side), h), (w, d, t), side*tau/4)

    box(lacquer, 0, y, z, width, depth, height)
    front = y - depth/2
    for inset, t in insets:
        w, h = width - 2*inset, height - 2*inset
        for sign in (-1, 1):
            box(gold, 0, front-.019, z+sign*(h-t)/2, w, .038, t)
            box(gold, sign*(w-t)/2, front-.019, z, t, .038, h-2*t)
    return front


def top_plaque(side, radius, parts, seal, carving):
    lacquer, gold, mount = parts
    y, z, width, height = -radius-.13, 26.56, 4.99, 2.42

    def box(part, x, normal, h, w, d, t):
        part.box((*turn(x, normal, side), h), (w, d, t), side*tau/4)

    box(mount, 0, y+.41, z-.97, 4.63, .60, .27)
    front = board((lacquer, gold), side, y, z, width, height, .27)
    for x in (-1.42, 1.42):
        box(mount, x, y+.09, z-1.21, .35, .55, .26)
        box(gold, x, y-.197, z-1.18, .32, .09, .23)
    text = TOP_TEXT[side]
    pitch, scale = (1.30, .00128) if len(text) == 3 else (.99, .00092)
    raised_inscription(gold, text, side, front-.015, z-.02, pitch, scale, .021)
    # Date column at the upper right, signature and a red seal at the lower left.
    for k in range(6):
        box(gold, 2.13, front-.012, z+.78-k*.105, .07, .024, .07)
    for k in range(4):
        box(gold, -2.13, front-.012, z-.12-k*.105, .07, .024, .07)
    box(seal, -2.13, front-.012, z-.66, .13, .024, .13)
    # Carved brackets hang from the eave on both sides of the board.
    scroll = ((0, 1.50), (.62, 1.50), (.58, 1.18), (.42, .98), (.50, .74), (.36, .50),
              (.20, .40), (.24, .12), (.10, -.32), (0, -.78))
    for sign in (-1, 1):
        outline = [(sign*(width/2 + .02 + u), z+h) for u, h in scroll]
        upright(carving, side, outline, y-.07, y+.07)


def ground_plaque(side, radius, parts, mount):
    lacquer, gold = parts
    y, z, width, height = -radius*.925 - .21, 5.55, 3.30, .82
    front = board((lacquer, gold), side, y, z, width, height, .12, ((.03, .036), (.085, .024)))
    for x in (-1.05, 1.05):
        mount.box((*turn(x, y+.12, side), z+.47), (.16, .30, .14), side*tau/4)
    raised_inscription(gold, GROUND_TEXT[side], side, front-.012, z-.02, .70, .00050, .016)


def couplets(side, radius, parts):
    """Paired column boards beside the ground-floor entrance, lettered as gilt blocks."""
    lacquer, gold = parts
    for x in (-radius*.15, radius*.15):
        y = -radius*.92 - .25
        lacquer.box((*turn(x, y, side), 3.98), (.32, .07, 2.10), side*tau/4)
        for k in range(7):
            gold.box((*turn(x, y-.045, side), 4.80-k*.27), (.17, .03, .17), side*tau/4)


def plaques(radii):
    top = (Part('Fifth gallery - black lacquer name boards', 'plaqueInk', local_frame=True),
           Part('Fifth gallery - gilded inscriptions and fillets', 'plaqueGold', local_frame=True),
           Part('Fifth gallery - plaque bearers', 'timber', local_frame=True))
    seal = Part('Fifth gallery - red seals', 'vermilion', local_frame=True)
    carving = Part('Fifth gallery - carved hanging brackets', 'vermilion', smooth_angle=50)
    ground = (Part('Ground gallery - black lacquer boards and couplets', 'plaqueInk', local_frame=True),
              Part('Ground gallery - gilded inscriptions and couplet letters', 'plaqueGold', local_frame=True))
    hooks = Part('Ground gallery - plaque hooks', 'timber', local_frame=True)
    for side in range(4):
        top_plaque(side, radii[-1], top, seal, carving)
        ground_plaque(side, radii[0], ground, hooks)
        couplets(side, radii[0], ground)
    for part in (*top, seal, carving, *ground, hooks):
        part.finish()


def spire(base):
    finial = Part('Crown - turned bronze gourd and spire', 'bronze', smooth_angle=55, local_frame=True)
    profile = ((.64, -.04), (.58, 0), (.67, .14), (.53, .29), (.34, .39), (.62, .62),
               (.71, .88), (.62, 1.17), (.32, 1.39), (.29, 1.55),
               (.44, 1.68), (.49, 1.89), (.33, 2.10), (.17, 2.19),
               (.15, 2.44), (.065, 2.63), (.026, 2.90), (.0, 3.04))
    finial.lathe(profile, center=(0.0, 0.0, base), sides=24)
    finial.finish()


def ornaments():
    """One prototype per repeated ornament, column, baluster and bracket set."""
    fish = Part('Roofs - glazed fish-tail ridge ornaments', 'roofGold', smooth_angle=45)
    fin(fish, (0, 0, 0), (1, 0), FISH, 1, 1)

    lip = Part('Roofs - rolled hip lips', 'bronze', smooth_angle=65)
    slices = ((-.20, .02, .16), (.04, .17, .15), (.16, .30, .07))
    verts = [(d + cos(k*tau/8)*r, sin(k*tau/8)*r, h) for d, h, r in slices for k in range(8)]
    quads = [(j*8+k, j*8+(k+1)%8, (j+1)*8+(k+1)%8, (j+1)*8+k)
             for j in range(len(slices)-1) for k in range(8)]
    lip.solid(verts, quads + [tuple(range(len(verts)-8, len(verts)))])

    stud = Part('Roofs - gilt hip nails', 'bronze')
    stud.box((0, 0, 0), (.11, .11, .11))

    drip = Part('Roofs - pointed drip tiles', 'roofGold')
    w = .065
    drip.solid([(-w, -w, w), (w, -w, w), (w, w, w), (-w, w, w), (0.0, 0.0, -.09)],
               [(0, 1, 2, 3), (0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)])

    # Compact 3-piece stepped dougong bracket set (cap block, cross arm and cantilevered ang).
    bracket = Part('Galleries - interlocking bracket sets', 'timber')
    bracket.box((0, 0, -.52), (.46, .46, .20))
    bracket.box((0, -.08, -.31), (.76, .28, .18))
    bracket.beam((0, .12, -.62), (0, -.64, .08), .21, .23)

    terrace_post = Part('Terrace - carved balustrade posts', 'plaster')
    terrace_post.box((0, 0, .55), (.32, .32, 1.10))
    terrace_post.box((0, 0, 1.12), (.43, .43, .15))

    stair_newel = Part('Terrace - stair newel posts', 'plaster')
    stair_newel.box((0, 0, .25), (.38, .39, .60))
    stair_newel.box((0, 0, .58), (.48, .49, .13))

    post_finial = Part('Terrace - turned lotus-bud post finials', 'plaster', smooth_angle=65)
    post_finial.lathe(((.15, 0.0), (.175, .07), (.11, .14), (0.0, .24)),
                      sides=8, cap_bottom=False)

    def make_column(name, radius, height):
        col = Part(name, 'vermilion', smooth_angle=60)
        col.lathe(((radius, 0.0), (radius, height * 0.48), (radius, height)),
                  sides=10, cap_bottom=False, cap_top=False)
        return col

    col_ground = make_column('Ground gallery - turned vermilion columns', .19, 3.95 - .46)
    col_upper = make_column('Upper galleries - turned vermilion columns', .155, 3.58 - .46)

    col_base = Part('Galleries - moulded column drum bases', 'timber', smooth_angle=60)
    col_base.lathe(((.22, 0.0), (.205, .13), (.165, .21)), sides=8, cap_bottom=False)

    # Nails, drip tiles and upper balusters are sub-pixel afar; draw them only close up.
    for kind, part, lod in (
        ('fish', fish, None), ('lip', lip, None), ('stud', stud, 'near'), ('drip', drip, 'near'),
        ('bracket', bracket, None), ('terrace_post', terrace_post, None), ('stair_newel', stair_newel, None),
        ('post_finial', post_finial, None), ('col_ground', col_ground, None),
        ('col_upper', col_upper, None), ('col_base', col_base, None),
    ):
        part.instance(REPEATS.pop(kind), lod)


def build():
    REPEATS.clear()
    terrace()
    floors = (2.46, 8.80, 14.08, 19.34, 24.60)
    radii = (8.55, 6.63, 6.04, 5.54, 5.02)
    for i, (floor, radius) in enumerate(zip(floors, radii)):
        clear = 3.95 if i == 0 else 3.58
        gallery(i+1, radius, floor, clear)
        eave_z = floor + clear - .42
        neck = radii[i+1] * .91 if i+1 < len(radii) else 2.25
        rise = floors[i+1] - eave_z + .10 if i+1 < len(floors) else 2.0
        roof(i+1, radius*1.34, neck, eave_z, rise, bay_rise=.62 if i == 0 else .55)
    plaques(radii)
    # Above the fifth roof a short drum lifts a small square pyramid and its gourd.
    base = floors[-1] + 3.58 - .42 + 2.0
    drum(base, base + 1.0, 2.05)
    roof('crown', 3.15, .26, base + .72, 2.35, outline=CROWN, counts=(6, 6))
    spire(base + .72 + 2.35 - .04)
    ornaments()
