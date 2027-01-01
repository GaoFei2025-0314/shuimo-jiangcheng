"""True-scale Wuhan Yangtze River Bridge, shared by the gallery and the Blender study."""

from math import atan, cos, pi, sin

from mathutils import Matrix

import bridge
import bridge_profile as p
from mesh import Part, placement


def copies(part, centres):
    part.instance([Matrix.Translation(c) for c in centres])


def main_structure(detail):
    pier = Part("Eight granite cutwaters", "granite", smooth_angle=51)
    cap = Part("Ashlar cap courses", "stone", smooth_angle=52)
    shoe = Part("Bearing saddles", "shadow")
    plan = bridge.round_ended(9.38, 3.49, steps=16 if detail else 7)
    for part, levels in (
        (pier, ((-.38, 1.030), (1.17, 1.02), (18.12, .94))),
        (cap, ((18.06, .97), (18.31, 1), (19.29, 1), (19.51, .985))),
        (cap, ((19.50, 1.035), (19.74, 1.035)))):
        bridge.loft(part, [[(x * r, y * r, z) for x, y in plan] for z, r in levels])
    if detail:
        # Narrow horizontal seams, leaving the long granite faces in the light.
        for i in range(1, 23):
            z = .8 * i
            r = 1.021 - .08 * (z - 1.17) / (18.12 - 1.17)
            bridge.loft(shoe, [[(x*r, y*r, h) for x, y in plan] for h in (z, z+.023)])
    for part in (pier, cap, shoe):
        copies(part, [(0, y, 0) for y in p.PIERS])

    shoes = Part("Rollers and bearing plates", "shadow")
    for z, w, d, h in ((19.87, 2.8, 2.6, .28), (20.13, 2.35, 2.28, .28),
                       (20.51, 1.93, 1.54, .53), (20.86, 2.12, 1.98, .20)):
        shoes.box((0, 0, z), (w, d, h))
    if detail:
        for i in range(-3, 4):
            shoes.beam((-.90, i*.29, 20.26), (.90, i*.29, 20.26), .21)
    copies(shoes, [(x, y, 0) for y in (-576.5, *p.PIERS, 576.5) for x in (-p.TRUSS_X, p.TRUSS_X)])

    # Three continuous units. The railway stays open behind the web members.
    chord = Part("Continuous H-section chords", "bridgeSteel")
    flange = Part("Stringers and chord flanges", "shadow")
    for x in (-p.TRUSS_X, p.TRUSS_X):
        for z in (p.LOWER, p.UPPER):
            chord.box((x, 0, z), (.17 if detail else .72, p.UNIT, 1.22))
            for h in (-.609, .609):
                flange.box((x, 0, z+h), (.84, p.UNIT, .115))
        for y in (-192, -64, 64, 192):
            chord.box((x, y, (p.LOWER+p.UPPER)/2), (.85, .85, 16))
    for x in (-9.51, -2.87, 2.87, 9.51):
        flange.box((x, 0, p.UPPER+.66), (.5, p.UNIT, .94))
    for part in (chord, flange):
        copies(part, [(0, (a+b)/2, 0) for a, b in p.UNITS])
    for part in bridge.steel_panel(p.TRUSS_X, 10.86, detailed=detail):
        copies(part, [(0, y, p.LOWER) for y in p.panel_centres()])


def railway(detail):
    start, end = p.rail_end(-1), p.rail_end(1)
    length, centre = end - start, (start + end)/2
    bed = Part("Ballast and inspection paths", "deck")
    track = Part("Jingguang double track", "ink")
    edge = Part("Side walk handrails", "bridgeSteel")
    for x in p.TRACKS:
        bed.box((x, centre, p.LOWER+.23), (3.97, length, .71))
        for dx in p.rail_offsets(p.RAIL_HEAD):
            track.box((x+dx, centre, p.LOWER+.834), (p.RAIL_HEAD, length, .203))
            if detail:
                track.box((x+dx, centre, p.LOWER+.758), (.16, length, .044))
    if not detail:
        for x in p.TRACKS:
            bed.box((x, centre, p.LOWER+.65), (2.61, length, .19))
    if detail:
        ties = Part("Timber sleepers", "shadow")
        for x in p.TRACKS:
            for i in range(24):
                ties.box((x, (i - 11.5)*2/3, p.LOWER+.669), (2.61, .225, .168))
        copies(ties, [(0, y, 0) for y in p.panel_centres()])
        for bank in (-1, 1):
            y = bank * (p.UNITS[-1][1] + .33)
            for i in range(int(abs(p.rail_end(bank) - y) * 1.5)):
                for x in p.TRACKS:
                    bed.box((x, y + bank*i*2/3, p.LOWER+.669), (2.61, .225, .168))
        wire = Part("Overhead contact and suspension wires", "ink")
        droppers = Part("Contact wire support", "bridgeSteel")
        for x in p.TRACKS:
            for z in (7.13, 8.45):
                wire.box((x, centre, p.LOWER+z), (.032, length, .032))
            droppers.beam((x, 0, 7.13), (x, 0, 14.64), .038)
            droppers.beam((x, 0, 14.5), (x*2.82, 0, 14.5), .1)
        copies(droppers, [(0, y, p.LOWER) for y in p.panel_centres()[1::2]])
        wire.finish()
    post = Part("Lower maintenance railing posts", "bridgeSteel")
    for bank in (-1, 1):
        run = abs(p.rail_end(bank)) - p.MAIN
        for side in (-1, 1):
            x = side * 7.67
            for z in (.20, 1.46):
                edge.box((x, bank*(p.MAIN+run/2), p.LOWER+z), (.094, run, .106))
            if detail:
                n = round(run/.24)
                for i in range(n):
                    edge.box((x, bank*(p.MAIN+i*run/n), p.LOWER+.82), (.046, .056, 1.26))
    for side in (-1, 1):
        x = side * 7.47
        bed.box((side*6.93, 0, p.LOWER+.31), (1.22, p.MAIN*2, .24))
        for h in (1.04, 1.58):
            edge.box((x, 0, p.LOWER+h), (.07, p.MAIN*2, .059))
        for i in range(-8, 8, 2 if detail else 4):
            post.box((x, i, .96), (.085, .085, 1.26))
            if i % 4 == 0:
                post.beam((x, i, .19), (side*5.9, i, -.39), .13)
    copies(post, [(0, y, p.LOWER) for y in p.panel_centres()])
    for part in (bed, track, edge):
        part.finish()


def slab(part, x, width, z, height, a=p.LEFT_END, b=p.RIGHT_END):
    """A continuous roadway strip including the change of grade at each abutment."""
    stations = [a, *(y for y in (-p.MAIN, p.MAIN) if a < y < b), b]
    points = [(x+u*width/2, y, p.level(y)+z+v)
              for y in stations for u, v in ((-1, -height), (1, -height), (1, 0), (-1, 0))]
    faces = [(0, 1, 2, 3), tuple(reversed(range(len(points)-4, len(points))))]
    for i in range(0, len(points) - 4, 4):
        for j in range(4):
            a, b = i+j, i+(j+1)%4
            faces.append((a, a+4, b+4, b))
    part.solid(points, faces)


def streetlights(detail):
    pole = Part("Single outreach lamps", "bridgeSteel")
    light = Part("Porcelain lanterns", "plaster")
    bridge.outreach_lamp(pole, light)
    sites = [placement((s*10.9, y, p.level(y)+.18), 0 if s > 0 else pi)
             for s in (-1, 1) for y in range(-864, 785, 32) if abs(y) != 576]
    for part in (pole, light):
        part.instance(sites)
    if detail:
        brass = Part("Five globe pedestal lights", "shadow")
        glass = Part("Bridgehead lamp globes", "plaster", smooth_angle=60)
        bridge.head_lamp(brass, brass, glass, 0, 0, 0)
        for part in (brass, glass):
            part.instance([placement((x, y, p.level(p.TOWER_Y)), scale=(.85, .85, .86))
                           for x in (-15.28, 15.28) for y in (-583.90, 583.90)])


def parapets(detail):
    rail = Part("Iron parapets", "bridgeSteel")
    post = Part("Cast iron stanchions", "bridgeSteel")
    positions, pickets, flowers = [], [], [[], [], []]
    for sign in (-1, 1):
        x = sign*(p.WIDTH/2-.095)
        for a, b in ((p.LEFT_END, -p.TOWER_Y-7.9), (-p.TOWER_Y+7.9, p.TOWER_Y-7.9),
                     (p.TOWER_Y+7.9, p.RIGHT_END)):
            for z in (.31, 1.19):
                slab(rail, x, .106, z, .094, a, b)
            count = round((b-a)/3.33)
            pitch = (b-a)/count
            for i in range(count):
                y = a + (i+.5)*pitch
                positions.append(placement((x, y, p.level(y)), scale=(1, pitch, 1)))
                if detail and abs(y) < p.MAIN and i % 2 == 0:
                    flowers[(i//2) % 3].append(Matrix.Translation((x, y, p.ROAD - bridge.ROAD)))
                elif detail:
                    pickets.append(positions[-1])
    post.box((0, -.474, .71), (.134, .052, 1.13))
    if not detail:
        for j in range(-4, 5):
            post.box((0, j*.11, .69), (.068, .015, .91))
    if detail:
        for j in (-.42, -.355, -.29, -.235, .235, .29, .355, .42):
            post.box((0, j, .69), (.062, .022, .927))
        bars = Part("Alternating vertical bars", "bridgeSteel")
        for i in range(-3, 4):
            bars.box((0, .061*i, .70), (.062, .019, .83))
        bars.instance(pickets)
        frame = Part("Pierced floral rail frames", "bridgeSteel")
        for i, locations in enumerate(flowers):
            motif = Part(("Magpies", "Carp and lotus", "Deer")[i], "bridgeSteel", smooth_angle=55)
            bridge.cast_flower_panel(motif, 0, 0, i, frame if i == 0 else Part("Template", "bridgeSteel"))
            motif.instance(locations)
        frame.instance([m for group in flowers for m in group])
    if detail:
        # The low white fence separates the traffic lane from the footway.
        barrier = Part("Footway separators", "plaster")
        bars = Part("Slim separator bars", "plaster")
        feet = Part("Ochre footway separator feet", "bronze")
        for side in (-1, 1):
            for z in (.22, .84):
                slab(barrier, side*8.985, .049, z, .05)
            for j in range(16):
                y = -7.5 + j
                for k in range(4):
                    bars.box((side*8.985, y+k*.25-.375, .54), (.033, .035, .73))
                if j % 4 == 0:
                    feet.box((side*8.985, y, .074), (.38, .22, .143))
        # Continuous rails and repeated bars have different placement frames.
        barrier.finish()
        sites = []
        for y in range(-872, 785, 16):
            tilt = atan((p.level(y+1) - p.level(y-1))/2)
            sites.append(Matrix.Translation((0, y, p.level(y))) @ Matrix.Rotation(tilt, 4, "X"))
        bars.instance(sites)
        feet.instance(sites)
    rail.finish()
    post.instance(positions)


def roadway(detail):
    deck = Part("Four lane road surface", "deck")
    kerb = Part("Cantilevered footways", "stone")
    white = Part("Lane markings", "plaster")
    gold = Part("Double centre line", "bronze")
    slab(deck, 0, p.WIDTH, 0, .63)
    for side in (-1, 1):
        slab(kerb, side*(p.CARRIAGE + p.WALK)/2, p.WALK, .18, .43)
        slab(kerb, side*10.82, .84, -.52, .47)
        slab(gold, side*.123, .116, .017, .023)
        slab(white, side*8.77, .112, .016, .028)
    dash = Part("Traffic lane dividers", "plaster")
    for x in (-4.5, 4.5):
        dash.box((x, 0, .006), (.131, 4.25, .019))
    dash.instance([Matrix.Translation((0, y, p.level(y))) @
                   Matrix.Rotation(atan((p.level(y+1) - p.level(y-1))/2), 4, "X")
                   for y in range(-874, 787, 10)])
    for part in (deck, kerb, white, gold):
        part.finish()
    streetlights(detail)
    parapets(detail)


def arcade(width, sites, detail):
    """One open spandrel bay between the shore piers. The rail deck passes below the spring."""
    wall = Part("Granite spandrel", "granite")
    coping = Part("Pale archivolts and key stones", "stone")
    n = 28 if detail else 12
    for side in (-1, 1):
        for part, x0, x1 in ((wall, 6.57, 8.52), (coping, 8.35, 8.72)):
            loops = []
            for i in range(n+1):
                a = pi * i / n
                y = -(width/2 - 1.05)*cos(a)
                crown = -1.15 - .023*y
                intrados = -11.35 + 8.92*sin(a)
                low, high = (intrados, crown) if part is wall else (intrados-.18, intrados+.52)
                loops.append([(side*x, y, z) for x, z in
                              ((x0, low), (x0, high), (x1, high), (x1, low))][::side])
            bridge.loft(part, loops)
        coping.box((side*8.57, 0, -1.99), (.48, .97, 1.38))
        if detail:
            for i in range(1, n, 2):
                a = pi * i / n
                y, z = -(width/2 - 1.05)*cos(a), -11.35 + 8.92*sin(a)
                wall.beam((side*8.733, y, z-.16), (side*8.733, y, z+.52), .029)
    for part in (wall, coping):
        part.instance(sites)


def approaches(detail):
    walls = Part("Arcade piers and embankment abutments", "granite")
    coping = Part("Pier plinths and cornices", "stone")
    doors = Part("Arched access recesses", "shadow")
    groups = {}
    for bank in (-1, 1):
        stations = p.arch_stations(bank)
        low, high = sorted((bank*p.MAIN, p.end(bank)))
        slab(walls, 0, 17.1, -.62, .66, low, high)
        for x in (-9.7, 9.7):
            slab(coping, x, 2.45, -.54, .54, low, high)
        for a, b in zip(stations, stations[1:]):
            y = (a+b)/2
            groups.setdefault(round(abs(b-a), 1), []).append(
                placement((0, y, p.level(y)), 0 if bank > 0 else pi))
        for y in stations:
            top = p.level(y) - 1.14
            for x in (-7.51, 7.51):
                walls.box((x, y, top/2), (2.32, 2.18, top))
                for z, w, d, h in ((1, 2.96, 2.88, 2), (2.16, 2.86, 2.81, .33),
                                   (p.LOWER-.98, 2.69, 2.64, .43), (top-10.26, 2.45, 2.5, .31)):
                    coping.box((x, y, z), (w, d, h))
                if detail:
                    coping.beam((x, y, top-2.5), (1.39*x, y, top), .57, .62)
        # A public road continues beyond the shared railway openings.
        rail = p.rail_end(bank)
        for y in stations:
            if abs(y) <= abs(rail):
                walls.box((0, y, p.LOWER-1.63), (14.96, 2.19, 1.67))
        walls.box((0, (bank*p.MAIN+rail)/2, p.LOWER-.68),
                  (14.85, abs(rail)-p.MAIN, 1.39))
        head = p.MAIN + 3.46
        walls.box((0, bank*head, 9.87), (18.37, 9.75, 19.74))
        if detail:
            for x in (-4.11, -1.37, 1.37, 4.11):
                sill = p.level(p.TOWER_Y)+p.BASE
                face = bank*(head + 4.897)
                outline = [(x-.95, sill), (x+.95, sill)]
                outline.extend((x+.95*cos(k*pi/14), sill+2.35+.95*sin(k*pi/14)) for k in range(15))
                vertices = [(u, face+v, z) for v in (-.05, .05) for u, z in outline]
                n = len(outline)
                ends = [tuple(range(n)), tuple(reversed(range(n,2*n)))]
                doors.solid(vertices, ends+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)])
                for a, b in zip(outline, outline[1:]):
                    coping.beam((a[0], face+.07*bank, a[1]), (b[0], face+.07*bank, b[1]), .126)
        for side in (-1, 1):
            walls.box((side*7.52, bank*head, 28.88), (2.47, 7.33, 18.32))
        walls.box((0, bank*head, p.LOWER-.88), (14.85, 7.29, 1.81))
        length = abs(p.end(bank)-stations[-1])
        y = p.end(bank)-bank*length/2
        h = p.level(p.end(bank))-1.09
        walls.box((0, y, h/2), (17.8, length, h))
    for w, sites in groups.items():
        arcade(w, sites, detail)
    walls.finish()
    coping.finish()
    doors.finish()

def windows(detail, placements):
    glass = Part("East and west landings", "shadow")
    cornice = Part("Stone window surrounds", "stone")
    iron = Part("Casements", "bridgeSteel")
    for i in range(6):
        z = -24.92 + i*4.11
        glass.box((0, (3.23 if i == 0 else 3.058), z), (1.49, .093, 1.93))
        cornice.box((0, (3.24 if i == 0 else 3.15), z-.99), (1.75, .26, .16))
        if detail:
            depth = 3.309 if i == 0 else 3.137
            for x in (-.73, .73):
                cornice.box((x, depth, z), (.089, .16, 2.1))
            for x in (-.36, 0, .36):
                iron.box((x, depth+.012, z), (.055, .084, 1.88))
            for delta in (-.40, .39):
                iron.box((0, depth+.012, z+delta), (1.48, .07, .062))
    for part in (glass, cornice, iron):
        part.instance(placements)


def tower_shaft(detail):
    """One of the four lift shafts. Local X faces the water-side balcony."""
    body = Part("Bridgehead lift shafts", "granite")
    cornice = Part("Granite window surrounds", "stone")
    glass = Part("Recesses and six storeys of lights", "shadow")
    iron = Part("Copper sash bars and balcony railings", "bridgeSteel")
    radius = p.SHAFT_RADIUS
    profile = [(p.BASE, 3.41), (p.BASE+1.07, 3.41), (p.BASE+1.48, 3.16),
               (p.BASE+4.17, 3.16), (p.BASE+4.39, radius), (-1.78, radius),
               (-1.22, 3.27), (-.60, 3.32), (-.36, 3.55), (.17, 3.55)]
    bridge.loft(body, [bridge.octagonal_ring(0, 0, r, .28, z) for z, r in profile])
    for z, r, h in ((p.BASE+1.11, 3.46, .19), (p.BASE+4.18, 3.23, .23), (-.38, 3.72, .25)):
        bridge.loft(cornice, [bridge.octagonal_ring(0, 0, r, .27, k) for k in (z-h, z)])
    for side in (-1, 1):
        body.box((2.75, side*2.71, -11.99), (.97, .70, 20.72))
        if detail:
            for x in (-2.5, 2.5):
                body.box((x, side*3.073, -12.04), (.39, .182, 21.37))
                cornice.box((x, side*3.038, -1.38), (.54, .53, .46))
                cornice.box((x, side*3.083, -22.53), (.56, .35, .28))
    # Outward looking arched light and stone reveals.
    spring = -4.34
    arch = [(-.94, -17.28), (.94, -17.28)]
    arch.extend((.94*cos(i*pi/14), spring+.94*sin(i*pi/14)) for i in range(15))
    bridge.side_plate(glass, 3.066, arch, .075)
    for k, (y, z) in enumerate(arch):
        yy, zz = arch[(k+1)%len(arch)]
        cornice.beam((3.13, y, z), (3.13, yy, zz), .14)
    for y in (-.65, -.32, 0, .32, .65):
        iron.box((3.16, y, -10.75), (.092, .059, 13.1))
    for i in range(17):
        iron.box((3.15, 0, -17+i*.79), (.11, 1.83, .06))
    for z, w, r in ((-17.95, .64, .64), (-17.66, 1.06, .91), (-17.38, 1.4, 1.03),
                    (-.69, 2.66, 1.18), (-.41, 2.75, 1.45), (-.12, 2.75, 1.47)):
        cornice.prism([(3.03+r*sin(k*pi/20), -w*cos(k*pi/20)) for k in range(21)], z-.18, z+.16)
    for z, w, r in ((-17.27, 1.33, .94), (.01, 2.72, 1.38)):
        pts = [(3.14+r*sin(k*pi/18), -w*cos(k*pi/18), z+.96) for k in range(19)]
        for i, (x, y, h) in enumerate(pts):
            if z > 0 and i % 2 == 0:
                cornice.box((x, y, z+.534), (.146, .146, .904))
            else:
                iron.box((x, y, z+.48), (.081, .081, .96))
            if i:
                cornice.beam(pts[i-1], pts[i], .154)
                if z > 0:
                    before = pts[i-1]
                    body.beam((before[0], before[1], .43), (x, y, .43), .23, .66)
                    cornice.beam((before[0], before[1], .75), (x, y, .75), .28, .085)
        if z > 0:
            for s in (-1, 1):
                body.beam((3.14, s*w, .55), (3.14, s*3.40, .55), .26, .86)
                cornice.beam((3.14, s*w, .99), (3.14, s*3.40, .99), .32, .12)
        for side in (-1, 1):
            cornice.beam((3, side*w*.8, z-2.57), (3+r*.81, side*w*.78, z-.47), .30)
    return body, cornice, glass, iron


def bridgeheads(detail):
    base = Part("Riverfront granite plinths", "granite")
    pavement = Part("Refuges and flared pavements", "stone")
    rail = Part("Stone parapet returns", "granite")
    sites, facades = [], []
    for bank in (-1, 1):
        y = bank*p.TOWER_Y
        z = p.level(y)
        for side in (-1, 1):
            x = side*p.TOWER_X
            sites.append(placement((x, y, z), 0 if side > 0 else pi))
            for sign in (-1, 1):
                facades.append(placement((x, y, z), 0 if sign > 0 else pi))
            base.box((x, y, (z+p.BASE)/2), (6.82, 6.82, z+p.BASE+.01))
            for j in range(3):
                base.box((x, y, z+p.BASE-.29-j*.50), (7.02+.25*j, 7.15+.25*j, .56))
            # Footway traffic flares around the inner gate post. Keep the opening clear.
            for direction in (-1, 1):
                a, b = y + direction*3.39, y + direction*7.90
                outline = [(9.05, a, z+.18), (15.55, a, z+.18),
                           (11.24, b, p.level(b)+.18), (9.05, b, p.level(b)+.18)]
                bridge.loft(pavement, [[(side*u, v, h+dh) for u, v, h in outline[::side*direction]]
                                       for dh in (-.57, 0)])
                # Solid cheeks and a pale coping wrap the walk out to the lift pavilion.
                for part, w, dz, h in ((rail, .29, .64, .94), (pavement, .41, 1.12, .125)):
                    part.beam((side*15.33, a, z+dz), (side*11.15, b, p.level(b)+dz), w, h)
                rail.box((side*15.35, a, z+.69), (.45, .45, 1.08))
                pavement.box((side*15.35, a, z+1.25), (.49, .49, .13))
    windows(detail, facades)
    bridge.parapet_tablet(11.155, 590, p.level(590), detail)
    for part in (*tower_shaft(detail), *bridge.pavilion_top(detail)):
        part.instance(sites)
    for part in (base, pavement, rail):
        part.finish()


def build(detail=False):
    main_structure(detail)
    railway(detail)
    roadway(detail)
    approaches(detail)
    bridgeheads(detail)
