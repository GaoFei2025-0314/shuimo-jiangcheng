"""Qingchuan Pavilion, Hanyang. Local metres above the terrace, river at -Y."""
from math import cos, sin, pi, tau

import bpy
from mathutils import Matrix

from mesh import Part, placement
from tower import board, raised_inscription, raised_tile, upright

# Dimensions between the outer column axes. Individual bay widths and unmeasured
# levels are fitted to the front and oblique views, not construction drawings.
UNIT = .66
GROUND = 1.90
GALLERY = 8.78
LOW_X = (-10.4, -6.35, -2.25, 2.25, 6.35, 10.4)
LOW_Y = (-8, -4, 0, 4, 8)
HIGH_X = (-8, -6.15, -2.23, 2.23, 6.15, 8)
HIGH_Y = (-5.9, -4.12, 0, 4.12, 5.9)

# Section samples from the front of Tripo ca356a7e8972. Fold about the centre.
# Each pair is abs(Y) and median Z within .015 of the 99th percentile of X
# in a .04 wide band. Discard the fused rail at .38 and the central plaque.
LOW_EDGE = ((.02, -.0585), (.26, -.0584), (.30, -.0564), (.34, -.0544),
            (.42, -.0434), (.46, -.0332), (.50, -.0120))
HIGH_EDGE = ((.18, .1479), (.26, .1507), (.30, .1479), (.34, .1571),
             (.38, .1731), (.42, .1975))
CANOPY_EDGE = ((.02, .2042), (.06, .2063), (.10, .2124), (.14, .2333), (.18, .2439))


def sweep(profile, u):
    """Keep the sampled rise, fit the span and maximum lift to the photographs."""
    x = abs(u) * profile[-1][0]
    for (a, h), (b, k) in zip(profile, profile[1:]):
        if x <= b:
            v = h + (k-h) * max(0, (x-a)/(b-a))
            return (v-profile[0][1]) / (profile[-1][1]-profile[0][1])
    return 1


def ring(xs, ys):
    return [(x, y) for x in xs for y in (ys[0], ys[-1])] + [
        (x, y) for x in (xs[0], xs[-1]) for y in ys[1:-1]]


def columns(label, xs, ys, floor, top, radius, web):
    posts = Part(label + ' · 朱漆檐柱', 'qcRed', smooth_angle=65)
    posts.lathe(((radius, 0), (radius*.93, top-floor)), sides=8 if web else 16,
                cap_top=False, cap_bottom=False)
    mounts = [placement((x, y, floor)) for x, y in ring(xs, ys)]
    posts.instance(mounts)
    foot = Part(label + ' · 石鼓柱础', 'stone', smooth_angle=55)
    if web:
        foot.lathe(((radius*1.4, 0), (radius, .26)), sides=6, cap_top=False, cap_bottom=False)
    else:
        foot.lathe(((radius*1.5, 0), (radius*1.5, .09), (radius*1.18, .14),
                    (radius*1.28, .22), (radius, .28)), sides=12)
    foot.instance(mounts)


def foundation():
    base = Part('主阁 · 麻石台明', 'stone')
    base.box((0, 0, .85), (21.92, 17.12, 1.76))
    base.box((0, 0, GROUND-.105), (22.2, 17.4, .21))
    for i in range(9):
        h = GROUND*(i+1)/9
        base.box((0, -11.22+(i+.5)*.28, h/2-.005), (4.62, .28, h+.01))
    for sign in (-1, 1):
        base.beam((sign*2.42, -11.22, .16), (sign*2.42, -8.7, GROUND+.06), .30, .36)
    base.finish()
    coping = Part('主阁 · 白石栏板', 'plaster')
    for z in (GROUND+.24, GROUND+.90):
        coping.box((6.74, -8.53, z), (8.48, .23, .17))
    for i in range(6):
        coping.box((2.54+i*1.67, -8.53, GROUND+.52), (.22, .25, 1.04))
    coping.instance([placement((x, 0, 0)) for x in (0, -13.48)])


def roof(label, edge, a, b, neck, inset, eave, top, lift, web, *, centre=0, gable=False):
    """Four continuous slopes up to the gallery or gable springing line."""
    small = edge is CANOPY_EDGE
    knee = eave + (top-eave)*.35 if gable else top
    curl = lift * .65
    half = 6 if small else 10
    if not web:
        half *= 2
    points = [sin(pi*i/(2*half)) for i in range(-half, half+1)]
    steps = (0, .48, 1) if web else (0, .22, .48, .74, 1)
    thickness = .11 if small else .18

    # Main roof slopes are shared in opposite pairs. The back of the small
    # canopy instead runs into the main pitch, with only two exposed corners.
    for quarter in range(4 if small else 2):
        side = quarter % 2
        name = label + (' · 山面' if side else ' · 正背面')
        tile = Part(name + '瓦坡', 'qcSlate')
        fascia = Part(name + '封檐板', 'qcRed')
        soffit = Part(name + '檐底', 'glaze')
        batten = Part(name + '筒瓦', 'shadow' if web else 'ink')
        hip = Part(name + '垂脊', 'ink')
        # Both adjoining sheets interpolate the same lifted corner and valley.
        rows = []
        for t in steps:
            w, d = a+(neck-a)*t, b+(inset-b)*t
            if side:
                w, d = d, w
            z = eave+(knee-eave)*t**1.48
            row = []
            for u in points:
                bow = (.52*sweep(edge, u) + .48*abs(u)**5)*(1-t)**2.35
                back = max(0, u if quarter == 1 else -u) if side else quarter//2
                valley = back*(1-t) if small else 0
                bow *= 1-valley
                row.append((u*(w+curl*bow), -d-curl*bow, z+lift*bow-.96*valley))
            rows.append(row)
        if gable and not side:
            # The gable wall starts here. Above it the end verges are parallel,
            # and the long ridge has a shallow dip between the two fish dragons.
            for t in steps[1:]:
                rows.append([(u*neck, -inset*(1-t), knee+(top-knee)*t**1.34
                              + .28*t*abs(u)**3) for u in points])
        n = len(points)
        verts = [p for row in rows for p in row]
        faces = [(i, i+1, i+1+n, i+n) for i in range(len(verts)-n) if (i+1)%n]
        tile.solid(verts, faces)
        rim = rows[0]
        lip = [(x, y, z-thickness) for x, y, z in rim]
        fascia.solid(rim+lip, [(j, j+n, j+n+1, j+1) for j in range(n-1)])
        # Return the upturned lip to the bearing line, including the outer
        # brackets at the four corners. The small rear lip dies into the roof.
        if small:
            span, depth, height = 2.41, 1.58, 13.88
        elif gable:
            span, depth, height = 10, 7.90, 12.52
        else:
            span, depth, height = 12.4, 10, 6.40
        if side:
            span, depth = depth, span
        seat = [(u*span, -depth, min(height, p[2]-.025) if small else height)
                for u, p in zip(points, lip)]
        soffit.solid(lip+seat, [(j+1, j, j+n, j+1+n) for j in range(n-1)])
        if not side:
            for idx in (0, -1):
                path = [row[idx] for row in rows]
                raised_tile(hip, path, thickness*.76, thickness*1.08)
                for p, q in zip(path, path[1:]):
                    fascia.beam(p, q, thickness*1.42, thickness*1.25)

        # The map suggests the pantiles with dark strokes following the same
        # curves as the individual raised caps on the studio model.
        for j in range(n-1):
            count = max(1, round((rim[j+1][0]-rim[j][0])/(.55 if web else .23)))
            for k in range(count):
                t = (k+.5)/count
                path = [tuple(p+(q-p)*t for p, q in zip(row[j], row[j+1])) for row in rows]
                if web:
                    batten.solid([(x+dx, y, z+.026) for x, y, z in path for dx in (-.034, .034)],
                                 [(i, i+1, i+3, i+2) for i in range(0, 2*len(path)-2, 2)])
                else:
                    raised_tile(batten, path, .05, .062)
                    x, y, z = path[0]
                    batten.beam((x, y+.04, z-.016), (x, y-.071, z-.038), .116, .088)
                    end = tuple(a+(b-a)*t for a, b in zip(seat[j], seat[j+1]))
                    soffit.beam((x, y, z-thickness), end, .066, .07)
        mounts = [placement((0, centre, 0), (quarter+2*i)*pi/2)
                  for i in range(1 if small else 2)]
        for part in (tile, fascia, soffit, batten, hip):
            part.instance(mounts)

    if not gable:
        return
    wall = Part(label + ' · 白灰山花', 'plaster')
    profile = [(s*inset*(1-t), knee+(top-knee)*t**1.34+.28*t)
               for s in (-1, 1) for t in (steps if s<0 else steps[-2::-1])]
    upright(wall, 1, profile, -neck+.11, -neck+.23)
    wall.instance([placement((0, centre, 0), angle) for angle in (0, pi)])
    crest = Part(label + ' · 凹曲正脊', 'ink')
    path = [(neck*u, centre, top+.28*abs(u)**3) for u in (-1, -.7, -.4, 0, .4, .7, 1)]
    for p, q in zip(path, path[1:]):
        crest.beam(p, q, .20 if small else .34, .22 if small else .46)
    crest.finish()
    if small:
        return
    # Blue-painted gable verge and the narrow red band beneath the ridge.
    verge = Part(label + ' · 山花彩绘', 'qcPaint')
    band = Part(label + ' · 脊下红带', 'qcRed')
    for p, q in zip(path, path[1:]):
        band.beam((p[0], p[1], p[2]-.17), (q[0], q[1], q[2]-.17), .50, .17)
    for p, q in zip(profile, profile[1:]):
        verge.beam((neck-.09, p[0], p[1]-.17), (neck-.09, q[0], q[1]-.17), .07, .19)
    band.finish()
    recess = Part(label + ' · 山花气窗', 'qcScreen')
    recess.box((neck-.10, 0, knee+.34), (.075, .68, .66))
    for sign in (-1, 1):
        recess.box((neck-.10, sign*1.56, knee+.18), (.075, .33, .34))
        for i in range(3):
            y = sign*(.32+.36*i)
            z = top-.29-.22*i
            verge.beam((neck-.08, y-.22, z), (neck-.08, y, z-.18), .09)
            verge.beam((neck-.08, y, z-.18), (neck-.08, y+.22, z), .09)
    for part in (verge, recess):
        part.instance([placement((0, centre, 0), angle) for angle in (0, pi)])


def main_roofs(web):
    roof('首层', LOW_EDGE, 13.15, 10.55, 8.32, 6.20, 6.53, GALLERY-.07, 1.60, web)
    roof('上层', HIGH_EDGE, 10.50, 8.35, 5.02, 4.55, 12.67, 16.04, 1.71, web, gable=True)
    roof('匾楼', CANOPY_EDGE, 4.01, 1.76, 2.20, .84, 14.05, 15.22, .99, web,
         centre=-7.30, gable=True)


def ridge_ends():
    """Paired fish-dragon ornaments, open curls above the inverted ridge."""
    dragons = Part('正脊 · 鱼龙吻', 'ink')
    # Spiral tail. Top of the curl is at 17.5 m from the stone terrace.
    scroll = [(-.37, 0), (.16, -.25), (.36, -.10), (.30, .08), (.12, .22),
              (-.17, .28), (-.28, .50), (-.22, .79), (-.04, .94), (.16, .95),
              (.35, .78), (.34, .56), (.20, .47), (.04, .49), (.06, .62), (.16, .68),
              (.14, .72), (-.01, .72), (-.08, .59), (-.06, .40), (.12, .29),
              (.36, .35), (.53, .56), (.51, .88), (.29, 1.10), (.08, 1.18),
              (-.19, 1.13), (-.45, .94), (-.54, .61), (-.44, .32)]
    for x, y, z, s in ((5.02, 0, 16.32, 1), (2.20, -7.3, 15.5, .58)):
        for sign in (-1, 1):
            upright(dragons, 0, [(sign*(x+u*s), z+v*s) for u, v in scroll], y-.15*s, y+.15*s)
    dragons.finish()


def strip(part, x, y, z, w, h, *, back=None):
    """Keep the projected face for the map, return the full strip into its support."""
    if back is not None:
        part.box((x, (y+back)/2, z), (w, back-y, h))
        return
    part.solid([(x+u*w, y, z+v*h) for u, v in
                ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], [(0, 1, 2, 3)])


def joinery(web):
    panes = Part('内厅 · 黛色门窗', 'qcScreen')
    frame = Part('内厅 · 木格扇', 'qcWood')
    panes.box((0, 0, .5), (1, .10, 1))
    for j in range(7):
        x = j/6-.5
        if web:
            strip(frame, x, -.065, .50, .021, 1)
        else:
            frame.box((x, -.07, .50), (.021, .07, 1))
            if j < 6:
                for k in (1, 2, 3):
                    strip(frame, x+k/24, -.058, .75, .006, .36, back=-.046)
    for z in (.02, .26, .57, .93, .985):
        strip(frame, 0, -.081, z, 1.03, .033, back=None if web else -.042)
    if not web:
        for j in range(5):
            strip(frame, 0, -.06, .62+j*.068, 1, .009, back=-.045)
    mounts = []
    for side in range(4):
        for z, dx, dy, count in ((GROUND, 8.46, 5.975, 3), (GALLERY, 6.16, 4.15, 2)):
            end = side%2
            d = dx if end else dy
            step = 2*dy/count if end else 4.13
            for i in range(count if end else 3):
                door = i == 1 and not end
                x = step*(i - ((count-1)/2 if end else 1))
                sill = 0 if door else (.68 if z == GROUND else .41)
                height = (3.77 if z == GROUND else 3.0)-sill
                angle = side*pi/2
                mounts.append(placement((x*cos(angle)+(d+.019)*sin(angle),
                                         x*sin(angle)-(d+.019)*cos(angle), z+sill),
                                        angle, (step-.15, 1, height)))
    panes.instance(mounts)
    frame.instance(mounts, 'near')

    # Recessed octagonal windows on the two red cheeks of the entry facade.
    stone = Part('八角窗 · 石框', 'plaster')
    dark = Part('八角窗 · 窗心', 'ink')
    rim = [(cos((i+.5)*tau/8), sin((i+.5)*tau/8)) for i in range(8)]
    upright(stone, 0, [(x*.71, z*.71) for x, z in rim], -.10, .01)
    upright(dark, 0, [(x*.62, z*.62) for x, z in rim], -.114, -.09)
    # Scribe both ends to the octagonal reveal with 9 mm of bearing.
    flat, bevel = .62*cos(pi/8), .62*sin(pi/8)
    for i in range(-2, 3):
        h = 1.05-.038*i*i if web else 2*(min(flat, flat+bevel-abs(.17*i))+.009)
        strip(stone, .17*i, -.13, 0, .026, h, back=None if web else -.095)
        strip(stone, 0, -.135, .17*i, h, .026, back=None if web else -.097)
    for part in (stone, dark):
        part.instance([placement((x, -5.98, 4.34)) for x in (-7.23, 7.23)])

    rails = Part('环廊 · 美人靠', 'qcRed')
    for z, d in ((.16, .12), (.68, .15)):
        rails.box((.5, 0, z), (1, d, .09))
    rails.box((0, 0, .38), (.03, .13, .76))
    for i in range(1, 16):
        if web:
            strip(rails, i/16, 0, .42, .014, .48)
        else:
            rails.beam((i/16, .07, .18), (i/16, -.03, .67), .014, .055)
    rail_bays = []
    for side in range(4):
        half, offset = (6.09, 8.20) if side%2 else (8.20, 6.09)
        for i in range(4):
            angle = side*pi/2
            x = half*(i/2-1)
            rail_bays.append(placement((x*cos(angle)+offset*sin(angle),
                                        x*sin(angle)-offset*cos(angle), GALLERY),
                                       angle, (half*.5, 1, 1)))
    rails.instance(rail_bays)


def framing(web):
    """Beam bays and projecting arms transfer the eave to each column head."""
    ceiling = Part('檐下 · 天花', 'timber')
    beam = Part('檐下 · 额枋', 'timber')
    paint = Part('檐下 · 青绿彩画', 'qcPaint')
    ivory = Part('檐下 · 枋心', 'plaster')
    arm = Part('檐下 · 柱头与挑枋', 'qcRed')
    cap = Part('檐下 · 承檐枋', 'qcPaint')
    beam.box((0, 0, 0), (1, .36, .44))
    strip(paint, 0, -.195, 0, .98, .34, back=None if web else -.178)
    cartouche = [(-.23, -.14), (.23, -.14), (.26, 0), (.23, .14), (-.23, .14), (-.26, 0)]
    if web:
        ivory.solid([(x, -.21, z) for x, z in cartouche], [tuple(range(6))])
    else:
        upright(ivory, 0, cartouche, -.21, -.192)
    for sign in (-1, 1):
        strip(ivory, sign*.37, -.21, 0, .12, .04, back=None if web else -.192)
    if not web:
        for i in range(9):
            x = (i-4)*.052
            strip(paint, x, -.22, 0, .024, .10 if i%2 else .047, back=-.207)
        for i in range(8):
            beam.beam((i/8-.44, .07, .51), (i/8-.44, -2.37, .46), .031, .14)
    upright(arm, 0, [(-.80, -.21), (-.26, -.46), (.26, -.46), (.80, -.21)], -.17, .17)
    arm.box((0, -.76, .28), (.30, 2.26, .24))
    cap.box((0, -1.75, .43), (1.10, .30, .20))
    if not web:
        cap.box((0, -.16, .06), (.47, .22, .46))
        arm.box((0, -.47, .42), (1.02, .24, .26))
        arm.beam((0, 0, -.27), (0, -1.56, .28), .18, .20)
    bays, supports = [], []
    for xs, ys, z in ((LOW_X, LOW_Y, 5.94), (HIGH_X, HIGH_Y, 12.06)):
        ceiling.box((0, 0, z+.33), (2*xs[-1]+4.04, 2*ys[-1]+4.04, .31))
        for side in range(4):
            axis, d = (ys, xs[-1]) if side%2 else (xs, ys[-1])
            angle = side*pi/2
            for a, b in zip(axis, axis[1:]):
                x = (a+b)/2
                bays.append(placement((x*cos(angle)+d*sin(angle), x*sin(angle)-d*cos(angle), z),
                                      angle, (b-a, 1, 1)))
            for x in axis:
                supports.append(placement((x*cos(angle)+d*sin(angle), x*sin(angle)-d*cos(angle), z),
                                          angle))
    ceiling.finish()
    for part in (beam, paint, ivory):
        part.instance(bays)
    for part in (arm, cap):
        part.instance(supports)


def insignia(web):
    """The plaque hangs under a separate small roof at the river front."""
    wood = Part('匾楼 · 托架', 'qcRed')
    wood.box((0, -7.58, 13.47), (4.65, 2.25, 1.09))
    wood.box((0, -7.82, 13.89), (4.84, 2.18, .14))
    for sign in (-1, 1):
        x = 2.21*sign
        wood.box((x, -8.74, 13.04), (.24, .29, 1.84))
        wood.beam((x, -5.9, 12.22), (x, -8.85, 12.22), .24, .31)
        wood.beam((x, -6.05, 11.80), (x, -8.54, 12.20), .20, .21)
        wing = [(2.23, 12.36), (3.53, 12.55), (3.92, 12.94),
                (3.64, 13.28), (2.23, 13.62)]
        upright(wood, 0, [(sign*u, z) for u, z in wing], -8.76, -8.46)
    wood.finish()
    lacquer = Part('匾楼 · 墨底', 'plaqueInk')
    gold = Part('匾楼 · 晴川閣', 'qcGilt', local_frame=True)
    front = board((lacquer, gold), 0, -8.81, 13.02, 4.11, 1.42, .28,
                  ((.035, .04), (.105, .022)))
    raised_inscription(gold, '晴川閣', 0, front-.017, 13.01, 1.17, .00091, .025)
    # A simplified pair of gilt cloud scrolls on the wings.
    scroll = [(2.44, .12), (2.58, .11), (2.60, .23), (2.47, .32), (2.35, .21),
              (2.42, .01), (2.78, -.18), (2.92, -.10), (2.87, .08), (2.75, .12),
              (2.58, -.07), (2.53, -.24), (2.40, -.27), (2.35, -.16), (2.44, -.13)]
    for sign in (-1, 1):
        for offset, factor in ((0, 1), (.55, .76)):
            for a, b in zip(scroll, scroll[1:]):
                p, q = [(sign*(x+offset), -8.77, 12.96+z*factor) for x, z in (a, b)]
                if web:
                    gold.solid([p, q, (q[0], q[1], q[2]+.074), (p[0], p[1], p[2]+.074)],
                               [(0, 1, 2, 3)])
                else:
                    gold.beam(p, q, .065 if offset else .079)
    lacquer.finish()
    gold.finish()
    cornice = Part('匾楼 · 承檐', 'qcPaint')
    cornice.box((0, -8.78, 13.82), (4.81, .26, .19))
    if not web:
        for i in range(-11, 12):
            cornice.box((i*.21, -8.85, 13.91), (.10, .32, .13))
    cornice.finish()


def scale(on_site):
    # Reverse the anisotropic qcSite placement from src/03-terrain.js on the
    # main building only. Keep the previous quay and gate placement.
    return (UNIT, UNIT*.85/.60, UNIT*.85/.92) if on_site else (UNIT,)*3


def build(web, on_site):
    before = set(bpy.context.scene.objects)
    foundation()
    columns('下层', LOW_X, LOW_Y, GROUND, 6.13, .20, web)
    columns('上层', HIGH_X, HIGH_Y, GALLERY, 12.23, .16, web)
    shell = Part('主阁 · 朱墙', 'qcRed')
    shell.box((0, 0, 4.22), (16.92, 11.95, 4.64))
    shell.box((0, 0, 10.72), (12.32, 8.30, 3.94))
    shell.finish()
    deck = Part('主阁 · 廊板', 'timber')
    deck.box((0, 0, GALLERY-.14), (16.66, 12.42, .28))
    deck.box((0, 0, 7.41), (16.15, 12.08, 2.26))
    deck.finish()
    main_roofs(web)
    ridge_ends()
    joinery(web)
    framing(web)
    insignia(web)

    frame = Matrix.Translation((0, 0, .76)) @ Matrix.Diagonal((*scale(on_site), 1))
    bpy.context.view_layer.update()
    objects = [o for o in bpy.context.scene.objects if o not in before]
    for obj in objects:
        obj.matrix_world = frame @ obj.matrix_world
    return objects
