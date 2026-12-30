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


# Metres above the entrance paving, converted uniformly into the map's landmark units.
UNIT = .646
PAVING = 2.56
FLOORS = (0, 12.3, 19.4, 26, 32.6)
WIDTHS = (30, 22, 22, 22, 18)
PLAQUE_HEIGHT = PAVING + 37.98 * UNIT
PLAQUE_RADIUS = WIDTHS[-1] * UNIT / 2 + .13

# Blender sections of the untextured Tripo model (GLB fe59e8da20ae, +X front).
# Each row is the reach, half-span and lower edge of one projecting portico.
# Nine folded Y bins from centre to corner, 15th percentile Z at X > .96 * reach.
# Discard the torn diagonal returns. The aerial constrains those corners separately.
EAVES = (
    (.379, .210, (-.3521, -.3531, -.3530, -.3516, -.3529, -.3511, -.3460, -.3370, -.3236)),
    (.297, .165, (-.1499, -.1504, -.1533, -.1501, -.1524, -.1505, -.1470, -.1405, -.1245)),
    (.293, .154, (-.0591, -.0604, -.0582, -.0602, -.0596, -.0571, -.0522, -.0424, -.0312)),
    (.287, .150, ( .0834,  .0827,  .0835,  .0836,  .0846,  .0870,  .0917,  .1016,  .1148)),
    (.269, .120, ( .2813,  .2791,  .2800,  .2811,  .2805,  .2825,  .2867,  .2945,  .3048)),
)


def elevation(metres):
    return PAVING + UNIT * metres


def perimeter(radius):
    """Project the middle bays forward of the square gallery on each face."""
    return [turn(x * radius, y * radius, side) for side in range(4)
            for x, y in ((-.455, -1), (.455, -1), (.455, -.84), (.84, -.84), (.84, -.455))]


def clipped_square(radius, bevel):
    return [turn(x, -radius, side) for side in range(4)
            for x in (-radius + bevel, radius - bevel)]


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
                # Leave the last nosing just below the overlapping stone coping.
                z = min((i + 1) * .31, 2.468)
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


def gallery_purlins(timber, radius, eave, bay, wing):
    """Bear the saddle and both side slopes on the existing gallery trusses."""
    half = radius * .425
    front = -radius + .24
    inset = radius * .84 - .24
    _, y, z = bay[len(bay)//2]
    # The purlins project into the 0.17-thick tile bed, below its outer skin.
    timber.box((0, y, z-.218), (2*half+.247, .194, .188))
    for x in (-half, -half/3, half/3, half):
        timber.beam((x, front, eave-.145), (x, y, z-.248), .185, .186)
    start, y, z = wing[0]
    end = wing[-1][0]
    for sign in (-1, 1):
        timber.box((sign*(start+end)/2, y, z-.218), (end-start-.129, .194, .188))
        for x, t in ((half, .19), (inset, .81)):
            u = start + t*(end-start)
            timber.beam((sign*x, -inset, eave-.606), (sign*u, y, z-.248), .185, .186)


def roof(level, neck, eave, web, parts):
    """Join four projecting roofs to a square hip, keeping the twelve corners distinct."""
    reach, span, heights = EAVES[level]
    # Restore equal depth on the three middle galleries. Widths are measured at the
    # floors, while these larger spans include the projecting tips and gutter.
    radius = (20.25, 15.48, 15.48, 15.48, 13.9)[level] * UNIT
    half = radius * span / reach
    middle = sum(heights[:5]) / 5
    sweep = [0] * 5 + [(z - middle) / (heights[-1] - middle) for z in heights[5:]]
    clearance = 1.16 if level == 0 else .1
    end = elevation(FLOORS[level + 1] - clearance if level < 4 else 46.4)
    # Accumulate all five levels into shared quadrant parts instanced once across the four azimuths.
    tiles, fascia, ridge, ribs = parts

    def sheet(rows):
        n = len(rows[0])
        vertices = [pt for row in rows for pt in row]
        faces = [(j, j+1, j+1+n, j+n) for j in range(len(vertices) - n) if (j+1) % n]
        tiles.solid(vertices, faces)
        lower = [(x, y, z-.17) for x, y, z in vertices]
        fascia.solid(lower, [face[::-1] for face in faces])
        fascia.solid(vertices[:n] + lower[:n], [(i, i+n, i+n+1, i+1) for i in range(n-1)])
        raised_tile(ridge, rows[0], .085, .07)
        for x, y, z in rows[0][1:-1:2]:
            for side in range(4):
                repeat('drip', (*turn(x, y, side), z - .16), side*tau/4)
        # The web gets one narrow highlight per strip. The full scale ribs
        # on the studio model are pitched and follow every individual tile.
        if web:
            for i in range(1, n-1):
                path = [(row[i][0], row[i][1], row[i][2]+.018) for row in rows]
                strip = [(x+dx, y, z) for x, y, z in path for dx in (-.024, .024)]
                ribs.solid(strip, [(j, j+1, j+3, j+2) for j in range(0, len(strip)-2, 2)])
            return
        for i in range(n-1):
            left = [row[i] for row in rows]
            right = [row[i+1] for row in rows]
            count = max(1, round((right[0][0]-left[0][0]) / .22))
            for j in range(count):
                t = (j+.5)/count
                path = [tuple(a + t*(b-a) for a, b in zip(p, q)) for p, q in zip(left, right)]
                raised_tile(ribs, path, .038, .055)

    def corner(rows, idx, angle):
        path = [row[idx] for row in rows]
        raised_tile(ridge, path, .117, .16)
        scale = .79 if level in (0, 4) else .66
        for side in range(4):
            def on_hip(t, dz):
                x, y, z = (a + (b-a)*t for a, b in zip(path[0], path[1]))
                return (*turn(x, y, side), z + dz)
            yaw = angle + side*tau/4
            repeat('lip', on_hip(0, .02), yaw, (.72, .72, .72))
            repeat('fish', on_hip(.09, .15), yaw, (scale, .18, scale))
            repeat('bell', on_hip(.12, -.13), yaw)
            for t in (.55, .81):
                repeat('stud', on_hip(t, .14), yaw)

    # The sides of the projecting hipped roofs join the main slope along
    # valleys. Keep the centre open above the inscription, including its soffit.
    hip_radius = radius * .877
    shoulder = eave - (1.36 if level == 4 else .34)
    run = radius - (neck/.84 if level < 4 else radius*.61)
    inner = half * (.5 if level == 4 else .54)
    high = end - .04 if level < 4 else elevation(42.95)
    steps = (0, .15, .34, .56, .78, 1)
    rows, wings = [], []
    for t in steps:
        w = half + (inner-half)*t
        h = eave + (high-eave)*t**1.55
        rows.append([(w*i/8, -radius+t*run, h + sweep[abs(i)] * 1.15 * (1-t)**2.7)
                     for i in range(-8, 9)])
        # The diagonal hip and both flanks meet the same upper square.
        r = hip_radius + ((radius*.45 if level == 4 else neck) - hip_radius)*t
        valley = half*.93 + (inner - half*.93)*t
        h = shoulder + ((elevation(41.7) if level == 4 else end) - shoulder)*t**1.46
        wings.append([(valley + (r-valley)*i/7, -r,
                       h + 1.03 * (i/7)**4.8 * (1-t)**2.5) for i in range(8)])
    sheet(rows)
    if not web and 0 < level < 4:
        gallery_purlins(fascia, WIDTHS[level]*UNIT/2, eave, rows[-2], wings[-2])
    for sign, idx in ((-1, 0), (1, -1)):
        flank = wings if sign > 0 else [[(-x, y, z) for x, y, z in reversed(row)] for row in wings]
        sheet(flank)
        if sign > 0:
            corner(flank, -1, -tau/8)
        corner(rows, idx, -tau/4 + sign*tau/8)
        # Share actual vertices across the return, from the lifted tip down
        # to the valley. Curl is steepest on the outermost strip of tiles.
        returns = []
        for row, wing, t in zip(rows, flank, steps):
            a, b = row[idx], wing[-1-idx]
            strip = [(a[0]+(b[0]-a[0])*s, a[1]+(b[1]-a[1])*s,
                      b[2]+(a[2]-b[2])*(1-s)**(2-t)) for s in (0, .24, .52, .8, 1)]
            returns.append(strip[::sign])
        sheet(returns)
        raised_tile(ridge, returns[-1], .075, .10)
    ridge.box((0, -radius+run, high+.055), (2*inner+.22, .23, .2))
    for side in range(4):
        for sign in (-1, 1):
            repeat('ridge_end', (*turn(sign*inner, -radius+run, side), high+.15),
                   side*tau/4 + (tau/2 if sign < 0 else 0), (.7, .13, .7))

    # Close the back slope under the upper gallery or against the central pyramid.
    back = wings[-1][0]
    edge = [(-back[0], *back[1:]), back]
    tiles.solid([rows[-1][0], rows[-1][-1], *edge], [(0, 1, 3, 2)])
    if level == 4:
        # The central field rises continuously from the four dormers to the gourd.
        x, y, z = wings[-1][-1]
        center = [[(u * r, -r, h) for u in (-1, 1)] for r, h in ((x, z), (neck, end))]
        tiles.solid(center[0]+center[1], [(0, 1, 3, 2)])
        raised_tile(ridge, [center[0][1], center[1][1]], .115, .15)
        for i in range(-14, 15):
            u = i/15
            raised_tile(ribs, [(u*x, y, z), (u*x*.18, y*.18, z+(end-z)*.87)], .04, .05)
        for i in range(-7, 8):
            raised_tile(ribs, [(inner*i/8, -radius+run, high), (inner*i/8, y, z)], .045, .05)


def gallery(level, radius, floor, eave, parts):
    """Square wings behind the projecting bays. The screens enclose a recessed hall."""
    ground = level == 0
    deck = Part(f'{level+1} · 楼板与挑台', 'stone' if ground else 'timber')
    deck.prism(perimeter(radius), floor - (.15 if ground else .42), floor)
    if level == 1:
        # The broad second gallery sits above a recessed band behind the lower ridge.
        deck.prism(perimeter(radius*.97), floor-1.28, floor-.4)
    deck.finish()
    core = Part(f'{level+1} · 内厅', 'shadow')
    wall = radius * (.62 if ground else .61)
    # Continue the inner hall behind the roof to the underside of the next
    # 0.42-deep gallery deck. The first storey has a deeper recessed band.
    head = elevation(FLOORS[level+1])-.39 if 0 < level < 4 else eave+.12
    core.prism(clipped_square(wall, wall*.17), floor, head)
    if ground:
        core.prism(clipped_square(wall, .55), eave, elevation(FLOORS[1])-.65)
    core.finish()
    frame, paint, joinery, trim = parts
    # A lower ceiling over the side returns keeps the upturned corners open.
    reach = radius - .24
    half = radius * .425
    wing = radius * .84 - .24
    front = -reach
    side_z = eave - (1.4 if level == 4 else .36)
    ceiling = Part(f'{level+1} · 廊顶', 'timber')
    ceiling.prism(clipped_square(wing+.2, .25), side_z-.28, side_z+.02)
    ceiling.finish()
    frame.box((0, (front-wing)/2, eave-.24), (half*2+.19, reach-wing+.2, .25))
    frame.box((0, front, eave-.44), (half*2+.4, .38, .46))
    # A narrow gilded line and green beam frieze stay legible in the shade.
    trim.box((0, front-.24, eave-.58), (half*2+.18, .032, .048))
    for x in (-half*2/3, 0, half*2/3):
        trim.box((x, front-.24, eave-.44), (.36, .038, .09))
    paint.box((0, front-.192, eave-.46), (half*2+.24, .08, .22))
    frame.box((0, -wing, side_z-.42), (wing*2+.36, .36, .41))
    paint.box((0, -wing-.177, side_z-.41), (wing*2+.24, .08, .19))
    for sign in (-1, 1):
        frame.box((sign*half, (front-wing)/2, eave-.48), (.32, reach-wing+.3, .52))
    # The recessed gallery disappears into a timber header under each slope.
    if level < 4:
        frame.box((0, -reach+.54, eave+.04), (2*half+.26, .62, .56))
    for side in range(4):
        angle = side*tau/4

        def at(x, y, z):
            return (*turn(x, y, side), z)

        # Four posts along the main portico. Its side returns meet the square
        # at two recessed posts, then turn the corner on shared diagonal posts.
        posts = [(k*half, front, eave) for k in (-1, -1/3, 1/3, 1)]
        posts.extend([(half, -wing, side_z), (-half, -wing, side_z), (wing, -wing, side_z)])
        for x, y, z in posts:
            scale = 1.25 if ground else 1.08
            repeat('column', at(x, y, floor), angle, (scale, scale, z-.43-floor))
            repeat('col_base', at(x, y, floor), angle, (scale, scale, 1))
            repeat('bracket', at(x, y, z-.22), angle)
        for i in range(-2, 3):
            step = wall*.32
            for kind in ('screen', 'transom'):
                repeat(kind, at(step*i, -wall-.035, floor), angle, (step, 1, eave-floor-.45))
        if ground:
            # The red pendants sit behind the front columns and below the lintel.
            for i in (-1, 1):
                for k in (.22, .61):
                    repeat('lantern', at(i*k*half, front+1.10, eave-1.04), angle, (1.6, 1.6, 1.3))
                repeat('lantern', at(i*wing*.82, -wing+1.04, side_z-1.22), angle, (1.4, 1.4, 1.2))
            continue
        # Railings run around the recesses as well as across the broad front.
        path = [(-.455, -1), (.455, -1), (.455, -.84), (.84, -.84), (.84, -.455), (1, -.455)]
        for (x, y), (u, v) in zip(path, path[1:]):
            length = radius * hypot(u-x, v-y)
            count = max(1, round(length/1.23))
            for i in range(count):
                t = i/count
                pt = at(radius*(x+(u-x)*t), radius*(y+(v-y)*t), floor)
                repeat('rail', pt, angle+atan2(v-y, u-x), (length/count, 1, 1))
                repeat('fret', pt, angle+atan2(v-y, u-x), (length/count, 1, 1))

    for i in range(-2, 3):
        x = i * wall*.32
        joinery.box((x, -wall-.08, floor+(eave-floor)*.45), (.086, .15, (eave-floor)*.90))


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


def top_plaque(side, parts, seal, carving, web=False):
    lacquer, gold, mount = parts
    y, z, width, height = -PLAQUE_RADIUS, PLAQUE_HEIGHT, 5.5*UNIT, 2.7*UNIT

    def box(part, x, normal, h, w, d, t):
        part.box((*turn(x, normal, side), h), (w, d, t), side*tau/4)

    box(mount, 0, y+.41, z-.75, 3.48, .60, .27)
    front = board((lacquer, gold), side, y, z, width, height, .27)
    for x in (-1.05, 1.05):
        box(mount, x, y+.09, z-.91, .35, .55, .26)
        box(gold, x, y-.197, z-.88, .32, .09, .23)
    text = TOP_TEXT[side]
    pitch, scale = (.91, .00091) if len(text) == 3 else (.69, .00065)
    raised_inscription(gold, text, side, front-.015, z-.02, pitch, scale, .021, face_only=web)
    # Date column at the upper right, signature and a red seal at the lower left.
    for k in range(6):
        box(gold, 1.49, front-.012, z+.56-k*.083, .07, .024, .07)
    for k in range(4):
        box(gold, -1.49, front-.012, z-.10-k*.075, .07, .024, .07)
    box(seal, -1.49, front-.012, z-.50, .13, .024, .13)
    # Carved brackets hang from the eave on both sides of the board.
    scroll = ((0, 1.50), (.62, 1.38), (.61, .96), (.57, .71), (.44, .63), (.31, .51),
              (.20, .40), (.24, .12), (.10, -.32), (0, -.78))
    for sign in (-1, 1):
        def relief(u, v):
            return (*turn(sign * (width/2 + u*2.96), y-.082, side), z+v*.87)
        for line in (((.09, .28), (.21, .52), (.42, .68), (.58, .72)),
                     ((.22, .52), (.24, .68), (.17, .73), (.11, .65), (.16, .59)),
                     ((.36, .64), (.43, .56), (.53, .60), (.50, .66))):
            for p, q in zip(line, line[1:]):
                mount.beam(relief(*p), relief(*q), .036)
        outline = [(sign*(width/2 + .02 + u*3.38), z+min(h*.61, .74)) for u, h in scroll]
        upright(carving, side, outline, y-.07, y+.07)


def ground_plaque(side, radius, parts, mount, web=False):
    lacquer, gold = parts
    y, z, width, height = -radius-.04, elevation(7.18), 3.30, .82
    front = board((lacquer, gold), side, y, z, width, height, .12, ((.03, .036), (.085, .024)))
    for x in (-1.05, 1.05):
        mount.box((*turn(x, y+.12, side), z+.47), (.16, .30, .14), side*tau/4)
    raised_inscription(gold, GROUND_TEXT[side], side, front-.012, z-.02, .70, .00050, .016, face_only=web)


def couplets(side, radius, parts):
    """Paired column boards beside the ground-floor entrance, lettered as gilt blocks."""
    lacquer, gold = parts
    for x in (-radius*.425/3, radius*.425/3):
        y = -radius+.03
        lacquer.box((*turn(x, y, side), 4.51), (.32, .07, 3.25), side*tau/4)
        for k in range(7):
            gold.box((*turn(x, y-.045, side), 5.80-k*.42), (.17, .03, .17), side*tau/4)


def plaques(radii, web=False):
    top = (Part('Fifth gallery - black lacquer name boards', 'plaqueInk', local_frame=True),
           Part('Fifth gallery - gilded inscriptions and fillets', 'plaqueGold', local_frame=True),
           Part('Fifth gallery - plaque bearers', 'timber', local_frame=True))
    seal = Part('Fifth gallery - red seals', 'vermilion', local_frame=True)
    carving = Part('Fifth gallery - carved hanging brackets', 'vermilion', smooth_angle=50)
    ground = (Part('Ground gallery - black lacquer boards and couplets', 'plaqueInk', local_frame=True),
              Part('Ground gallery - gilded inscriptions and couplet letters', 'plaqueGold', local_frame=True))
    hooks = Part('Ground gallery - plaque hooks', 'timber', local_frame=True)
    for side in range(4):
        top_plaque(side, top, seal, carving, web)
        ground_plaque(side, radii[0], ground, hooks, web)
        couplets(side, radii[0], ground)
    for part in (*top, seal, carving, *ground, hooks):
        part.finish()


def spire(base):
    """Five-metre gourd, with its red marker at the published 51.4 m height."""
    cap = Part('攒尖顶 · 宝顶', 'bronze', smooth_angle=55, local_frame=True)
    profile = ((1.1, -.23), (1.15, .07), (.82, .33), (.54, .52), (.98, .88), (1, 1.37),
               (.88, 1.68), (.50, 1.94), (.69, 2.21), (.72, 2.52), (.59, 2.80),
               (.32, 3.13), (.29, 3.43), (.45, 3.64), (.17, 3.93), (.14, 4.26))
    cap.lathe([(r*UNIT, h*UNIT) for r, h in profile], center=(0, 0, base), sides=24)
    cap.finish()
    marker = Part('宝顶 · 航标灯', 'lantern', smooth_angle=60)
    marker.lathe([(.11, -.24), (.23, -.13), (.26, 0), (.23, .14), (.12, .23), (0, .4*UNIT)],
                 center=(0, 0, base+4.6*UNIT), sides=12)
    marker.finish()


def ornaments(web):
    """One prototype per repeated ornament, column, baluster and bracket set."""
    def fillet(part, center, size):
        # Thin upright lattice pieces read as double-sided strips on the map.
        if not web:
            part.box(center, size)
            return
        x, y, z = center
        w, d, h = size
        part.solid([(x+u*w, y-d/2, z+v*h) for u, v in
                    ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], [(0, 1, 2, 3)])

    tail = [FISH[j] for j in (0, 2, 5, 6, 7, 8, 9, 12)] if web else FISH
    fish = Part('Roofs - glazed fish-tail ridge ornaments', 'roofGold', smooth_angle=45)
    fin(fish, (0, 0, 0), (1, 0), tail, 1, 1)

    lip = Part('Roofs - rolled hip lips', 'bronze', smooth_angle=65)
    slices = ((-.20, .02, .16), (.04, .17, .15), (.16, .30, .07))
    n = 5 if web else 8
    verts = [(d + cos(k*tau/n)*r, sin(k*tau/n)*r, h) for d, h, r in slices for k in range(n)]
    quads = [(j*n+k, j*n+(k+1)%n, (j+1)*n+(k+1)%n, (j+1)*n+k)
             for j in range(len(slices)-1) for k in range(n)]
    lip.solid(verts, quads + [tuple(range(len(verts)-n, len(verts)))])

    stud = Part('Roofs - gilt hip nails', 'bronze')
    if web:
        stud.lathe(((.075, 0), (0, .08)), sides=4, cap_bottom=False)
    else:
        stud.box((0, 0, 0), (.11, .11, .11))

    drip = Part('Roofs - pointed drip tiles', 'roofGold')
    w = .065
    drip.solid([(-w, -w, w), (w, -w, w), (w, w, w), (-w, w, w), (0.0, 0.0, -.09)],
               [(0, 1, 2, 3), (0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)])

    # Compact 3-piece stepped dougong bracket set (cap block, cross arm and cantilevered ang).
    bracket = Part('Galleries - interlocking bracket sets', 'timber')
    if not web:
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

    column = Part('回廊 · 赭红圆柱', 'towerRed', smooth_angle=60)
    column.lathe(((.162, 0), (.162, 1)), sides=8 if web else 12, cap_bottom=False, cap_top=False)
    col_base = Part('回廊 · 柱础', 'stone', smooth_angle=60)
    if web:
        col_base.lathe(((.23, 0), (.162, .22)), sides=8, cap_bottom=False, cap_top=False)
    else:
        col_base.lathe(((.23, 0), (.21, .13), (.162, .22)), sides=8, cap_bottom=False)
    rail = Part('回廊 · 栏杆', 'towerRed')
    for z in (.10, .66):
        fillet(rail, (.5, 0, z), (1, .092, .09))
    fillet(rail, (0, 0, .39), (.078, .12, .78))
    fret = Part('回廊 · 回纹栏心', 'towerRed')
    for x in (.25, .75):
        fillet(fret, (x, 0, .38), (.26, .053, .06))
        for sign in (-1, 1):
            fillet(fret, (x+sign*.12, 0, .38+sign*.125), (.05, .061, .25))
            fillet(fret, (x+sign*.19, 0, .38+sign*.15), (.17, .053, .05))
    screen = Part('内厅 · 朱漆槅扇', 'timber')
    for x in (-.49, -.25, .25, .49):
        fillet(screen, (x, 0, .5), (.045, .08, 1))
    for z in (.23, .7, .87):
        fillet(screen, (0, 0, z), (.98, .092, .045))
    transom = Part('内厅 · 槅扇横披', 'plaster')
    for x in (-.365, 0, .365):
        fillet(transom, (x, .008, .785), (.17 if x else .42, .058, .115))
    lantern = Part('门厅 · 宫灯', 'lantern', smooth_angle=50)
    if web:
        lantern.lathe(((0, -.91), (.32, -.69), (.40, -.47), (.09, -.24), (.036, .82)),
                      sides=6, cap_top=False)
    else:
        lantern.lathe(((.10, -.93), (.10, -.79), (.20, -.78), (.35, -.65), (.40, -.47),
                       (.34, -.34), (.11, -.25), (.036, -.23), (.036, .82)), sides=10)
    bell = Part('檐下 · 风铃', 'bronze')
    if web:
        bell.lathe(((.083, -.30), (.016, .03)), sides=5, cap_top=False)
    else:
        bell.lathe(((.083, -.30), (.059, -.18), (.016, -.13), (.016, .03)), sides=6)
    ridge_end = Part('正脊 · 吻兽', 'bronze')
    fin(ridge_end, (0, 0, 0), (1, 0), tail, 1, 1)
    for kind, part, lod in (
        ('fish', fish, None), ('lip', lip, None), ('stud', stud, 'near'), ('drip', drip, 'near'),
        ('bracket', bracket, None), ('terrace_post', terrace_post, None), ('stair_newel', stair_newel, None),
        ('post_finial', post_finial, None), ('column', column, None), ('col_base', col_base, None),
        ('screen', screen, 'near'), ('transom', transom, None), ('lantern', lantern, None), ('rail', rail, None), ('fret', fret, 'near'),
        ('bell', bell, 'near'), ('ridge_end', ridge_end, None),
    ):
        part.instance(REPEATS.pop(kind), lod)


def build(*, web=False):
    REPEATS.clear()
    terrace()
    radii = [width * UNIT / 2 for width in WIDTHS]
    mounts = [placement((0, 0, 0), side*tau/4) for side in range(4)]
    roof_parts = (
        Part('屋面 · 琉璃瓦', 'towerTile'),
        Part('屋面 · 檐板与椽底', 'timber'),
        Part('屋面 · 正脊与垂脊', 'bronze'),
        Part('屋面 · 筒瓦', 'roofGold'),
    )
    gallery_parts = (
        Part('回廊 · 额枋', 'timber'),
        Part('回廊 · 青绿彩画', 'glaze'),
        Part('回廊 · 朱廊', 'vermilion'),
        Part('回廊 · 金线与雀替', 'bronze'),
    )
    for level, radius in enumerate(radii):
        eave = elevation((8.32, 17.04, 23.63, 30.23, 39.96)[level])
        gallery(level, radius, elevation(FLOORS[level]), eave, gallery_parts)
        neck = radii[level+1] * .84 if level < 4 else .26
        roof(level, neck, eave, web, roof_parts)
    for part in (*roof_parts[:3], *gallery_parts[:3]):
        part.instance(mounts)
    for part in (roof_parts[3], gallery_parts[3]):
        part.instance(mounts, 'near')
    plaques(radii, web)
    spire(elevation(46.4))
    ornaments(web)
