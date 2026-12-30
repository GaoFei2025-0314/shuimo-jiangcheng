import importlib.util
import math
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[2] / 'tools' / 'blender' / 'streetgeo.py'


def load_module():
    spec = importlib.util.spec_from_file_location('streetgeo', MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sg = load_module()

HW, HD = 5.25, 3.95
EPS = 1e-6


def context(**extra):
    ctx = {'grid': None, 'handStreets': [], 'towers': [], 'guards': []}
    ctx.update(extra)
    return ctx


def geo(points):
    out = []
    for x, z in points:
        lon = x * sg.MPU / sg.M_LON + sg.O[0]
        lat = sg.O[1] - z * sg.MPU / sg.M_LAT
        out.append({'lat': lat, 'lon': lon})
    return out


def way(highway, points):
    return {'type': 'way', 'id': len(points), 'tags': {'highway': highway}, 'geometry': geo(points)}


def area(tags, points):
    """Closed polygon way from map-unit points."""
    ring = list(points) + [points[0]]
    return {'type': 'way', 'id': 1, 'tags': dict(tags), 'geometry': geo(ring)}


def square(cx, cz, r):
    return [(cx - r, cz - r), (cx + r, cz - r), (cx + r, cz + r), (cx - r, cz + r)]


def grid_ways(highway, coords, lo, hi):
    ways = []
    for c in coords:
        ways.append(way(highway, [(lo, c), (hi, c)]))
        ways.append(way(highway, [(c, lo), (c, hi)]))
    return ways


def grid_blocks(ctx=None):
    ctx = ctx or context()
    routes = sg.network(grid_ways('tertiary', [0, 30, 60], 0, 60), ctx)
    return routes, sg.blocks(routes, ctx)


def hand_block(points, classes):
    n = len(points)
    edges = []
    for k in range(n):
        cls = classes[k]
        width = 0.0 if cls == 'shore' else sg.CLASS_WIDTH.get(cls, 3.0)
        edges.append({'a': points[k], 'b': points[(k + 1) % n], 'cls': cls, 'width': width})
    return {'ring': list(points), 'edges': edges, 'area': 500.0}


def front(lot):
    _, x, z, yaw, s, _ = lot
    f = (math.sin(yaw), math.cos(yaw))
    return f, (x + f[0] * HD * s, z + f[1] * HD * s)


def corners(lot):
    _, x, z, yaw, s, _ = lot
    f = (math.sin(yaw), math.cos(yaw))
    r = (math.cos(yaw), -math.sin(yaw))
    return [(x + r[0] * HW * s * a + f[0] * HD * s * b, z + r[1] * HW * s * a + f[1] * HD * s * b)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def overlap(p, q):
    """Separating-axis test on two lot rectangles (touching is not overlap)."""
    cp, cq = corners(p), corners(q)
    for poly in (cp, cq):
        for k in range(4):
            a, b = poly[k], poly[(k + 1) % 4]
            ax = (b[1] - a[1], -(b[0] - a[0]))
            pa = [c[0] * ax[0] + c[1] * ax[1] for c in cp]
            pb = [c[0] * ax[0] + c[1] * ax[1] for c in cq]
            if max(pa) <= min(pb) + EPS or max(pb) <= min(pa) + EPS:
                return False
    return True


def seg_dist(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz)
    t = max(0.0, min(1.0, t))
    return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t)


def fronting_edge(lot, block):
    _, m = front(lot)
    return min(range(len(block['edges'])),
               key=lambda k: seg_dist(m, block['edges'][k]['a'], block['edges'][k]['b']))


def outward(edge):
    a, b = edge['a'], edge['b']
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uz = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    return (uz, -ux), (ux, uz)


class LotsTest(unittest.TestCase):
    def test_lots_face_their_street(self):
        _, blocks = grid_blocks()
        total = 0
        for block in blocks:
            lots = sg.frontage_lots(block, context())
            self.assertTrue(lots)
            total += len(lots)
            for lot in lots:
                self.assertIsNone(lot[0])
                edge = block['edges'][fronting_edge(lot, block)]
                n, _ = outward(edge)
                f, m = front(lot)
                self.assertGreaterEqual(f[0] * n[0] + f[1] * n[1], math.cos(math.radians(15)))
                self.assertLessEqual(seg_dist(m, edge['a'], edge['b']), edge['width'] / 2 + 0.4 + 0.05)
        self.assertGreater(total, 8)

    def test_lots_tile_without_overlap(self):
        _, blocks = grid_blocks()
        for block in blocks:
            lots = sg.frontage_lots(block, context())
            for i in range(len(lots)):
                for j in range(i + 1, len(lots)):
                    self.assertFalse(overlap(lots[i], lots[j]), (lots[i], lots[j]))
            by_edge = {}
            for lot in lots:
                by_edge.setdefault(fronting_edge(lot, block), []).append(lot)
            for k, row in by_edge.items():
                _, u = outward(block['edges'][k])
                row.sort(key=lambda l: l[1] * u[0] + l[2] * u[1])
                for p, q in zip(row, row[1:]):
                    gap = ((q[1] - p[1]) * u[0] + (q[2] - p[2]) * u[1]) - HW * (p[4] + q[4])
                    self.assertGreaterEqual(gap, -EPS)
                    self.assertLessEqual(gap, 0.3 + EPS)

    def test_scale_range(self):
        _, blocks = grid_blocks()
        for block in blocks:
            for lot in sg.frontage_lots(block, context()):
                self.assertGreaterEqual(lot[4], 0.50 - EPS)
                self.assertLessEqual(lot[4], 0.62 + EPS)

    def test_back_to_back_lane(self):
        setback = sg.CLASS_WIDTH['street'] / 2 + 0.4
        depth = 13.6
        self.assertGreaterEqual(depth, 2 * (2 * HD * 0.56) + 1.3 + 2 * setback)
        block = hand_block([(0, 0), (60, 0), (60, depth), (0, depth)],
                           ['street', 'street', 'street', 'street'])
        lots = sg.frontage_lots(block, context())
        south = [l for l in lots if math.cos(l[3]) < -0.99]   # faces -z, street z = 0
        north = [l for l in lots if math.cos(l[3]) > 0.99]    # faces +z, street z = depth
        self.assertTrue(south)
        self.assertTrue(north)
        back_south = max(l[2] + HD * l[4] for l in south)
        back_north = min(l[2] - HD * l[4] for l in north)
        gap = back_north - back_south
        self.assertGreaterEqual(gap, 1.1 - EPS)
        self.assertLessEqual(gap, 1.5 + EPS)

    def test_no_lot_faces_shore(self):
        block = hand_block([(0, 0), (60, 0), (60, 20), (0, 20)],
                           ['street', 'street', 'shore', 'street'])
        lots = sg.frontage_lots(block, context())
        self.assertTrue(lots)
        for lot in lots:
            self.assertNotEqual(block['edges'][fronting_edge(lot, block)]['cls'], 'shore')
            for c in corners(lot):
                self.assertLessEqual(c[1], 20 + EPS)


class KindsTest(unittest.TestCase):
    def setUp(self):
        _, blocks = grid_blocks()
        self.block = blocks[0]
        self.lot = sg.frontage_lots(self.block, context())[0]

    def kind(self, elements, lot=None, block=None, area_key='wuchang'):
        out = sg.assign_kinds([lot or self.lot], block or self.block, elements, area_key)
        return out[0] if out else None

    def at_lot(self, tags, lot=None):
        lot = lot or self.lot
        return area(tags, square(lot[1], lot[2], 2))

    def test_kinds_from_tags(self):
        self.assertEqual(self.kind([self.at_lot({'building': 'warehouse'})])[0], 'wharf')
        self.assertEqual(self.kind([self.at_lot({'building': 'yes', 'building:levels': '7'})])[0],
                         'apartment')
        main_block = hand_block([(0, 0), (60, 0), (60, 30), (0, 30)],
                                ['main', 'street', 'street', 'street'])
        main_lots = [l for l in sg.frontage_lots(main_block, context())
                     if main_block['edges'][fronting_edge(l, main_block)]['cls'] == 'main']
        self.assertTrue(main_lots)
        lot = main_lots[0]
        self.assertEqual(self.kind([self.at_lot({'building': 'commercial'}, lot)], lot, main_block)[0],
                         'arcade')
        # Commercial off the main street stays a lane house.
        self.assertEqual(self.kind([self.at_lot({'building': 'commercial'})])[0], 'lane')
        cover = square(15, 15, 40)
        self.assertEqual(self.kind([area({'landuse': 'residential'}, cover)])[0], 'lane')
        self.assertEqual(self.kind([area({'landuse': 'commercial'}, cover)])[0], 'arcade')
        self.assertEqual(self.kind([area({'landuse': 'industrial'}, cover)])[0], 'wharf')
        self.assertEqual(self.kind([area({'amenity': 'school'}, cover)])[0], 'lane')
        self.assertIsNone(self.kind([]))
        # A building farther than 6 from the lot does not count.
        far = area({'building': 'warehouse'}, square(self.lot[1] + 9, self.lot[2], 1))
        self.assertIsNone(self.kind([far]))

    def test_height_clamped(self):
        low = self.kind([self.at_lot({'building': 'yes', 'building:levels': '1'})])
        self.assertGreaterEqual(low[5], 0.45)
        high = self.kind([self.at_lot({'building': 'yes', 'building:levels': '30'})])
        self.assertEqual(high[0], 'apartment')
        self.assertLessEqual(high[5], 1.1)
        plain = self.kind([self.at_lot({'building': 'yes'})], area_key='hanyang')
        self.assertAlmostEqual(plain[5], 0.65)

    def test_park_no_lots(self):
        _, blocks = grid_blocks()
        cover = square(15, 15, 40)
        park = [area({'leisure': 'park'}, cover), area({'landuse': 'residential'}, cover),
                self.at_lot({'building': 'yes'})]
        for block in blocks:
            self.assertEqual(sg.assign_kinds(sg.frontage_lots(block, context()), block, park, 'wuchang'), [])
        routes, blocks = grid_blocks()
        fac = sg.facilities(routes, blocks, park, context())
        self.assertEqual(fac['plazas'], [])
        square_el = [area({'place': 'square'}, square(15, 15, 6))]
        fac = sg.facilities(routes, blocks, square_el, context())
        self.assertEqual(len(fac['plazas']), 1)


class FacilitiesTest(unittest.TestCase):
    def test_guard_circle_empty(self):
        routes, blocks = grid_blocks()
        guard = {'x': 15, 'z': 15, 'r': 18}
        ctx = context(guards=[guard])
        elements = [area({'amenity': 'school'}, [(5, 5), (25, 5), (25, 25), (5, 25)]),
                    area({'amenity': 'school'}, [(35, 35), (55, 35), (55, 55), (35, 55)])]

        def outside(p):
            return math.hypot(p[0] - guard['x'], p[1] - guard['z']) >= guard['r'] - EPS

        lots = [l for b in blocks for l in sg.frontage_lots(b, ctx)]
        self.assertTrue(lots)
        for lot in lots:
            for c in corners(lot) + [(lot[1], lot[2])]:
                self.assertTrue(outside(c), lot)
        fac = sg.facilities(routes, blocks, elements, ctx)
        self.assertTrue(fac['lamps'])
        self.assertTrue(fac['walls'])
        self.assertTrue(fac['gates'])
        for x, z, _ in fac['lamps'] + fac['gates']:
            self.assertTrue(outside((x, z)))
        for wall in fac['walls']:
            for p in wall:
                self.assertTrue(outside(p))

    def test_lamps_spacing_off_road(self):
        ctx = context()
        routes = sg.network([way('primary', [(-60, 0), (60, 0)]),
                             way('tertiary', [(0, -40), (0, 40)])], ctx)
        fac = sg.facilities(routes, [], [], ctx)
        lamps = fac['lamps']
        self.assertTrue(lamps)
        junctions = [(0, 0)] + [r['points'][e] for r in routes for e in (0, -1)]
        groups = {}
        for x, z, _ in lamps:
            dists = []
            for ri, r in enumerate(routes):
                d = min(seg_dist((x, z), a, b) for a, b in zip(r['points'], r['points'][1:]))
                dists.append((d, ri))
            d, ri = min(dists)
            half = sg.CLASS_WIDTH[routes[ri]['cls']] / 2
            self.assertGreaterEqual(d, half + 0.3 - EPS)
            self.assertLessEqual(d, half + 1.0 + EPS)
            for j in junctions:
                self.assertGreaterEqual(math.hypot(x - j[0], z - j[1]), 4 - EPS)
            if routes[ri]['cls'] == 'main':
                side, along = z > 0, x
            else:
                side, along = x > 0, z
            groups.setdefault((ri, side), []).append(along)
        self.assertEqual(len(groups), 4)
        for alongs in groups.values():
            alongs.sort()
            self.assertGreaterEqual(len(alongs), 4)
            for a, b in zip(alongs, alongs[1:]):
                if a < 0 < b:
                    continue    # the crossing lies between them
                self.assertGreaterEqual(b - a, 7 - EPS)
                self.assertLessEqual(b - a, 9 + EPS)
        # Verge trees only along the main street, clear of the crossing.
        self.assertTrue(fac['verges'])
        for x, z in fac['verges']:
            self.assertGreater(abs(z), sg.CLASS_WIDTH['main'] / 2)
            self.assertLess(abs(z), sg.CLASS_WIDTH['main'] / 2 + 1.5)
            self.assertGreaterEqual(abs(x), 4 - EPS)
        for run in ([x for x, _ in fac['verges'] if x < 0], [x for x, _ in fac['verges'] if x > 0]):
            run.sort()
            self.assertGreaterEqual(len(run), 3)
            for a, b in zip(run, run[1:]):
                self.assertGreaterEqual(b - a, 9 - EPS)
                self.assertLessEqual(b - a, 11 + EPS)


class LayoutTest(unittest.TestCase):
    def test_layout_shape(self):
        elements = grid_ways('tertiary', [0, 30, 60], 0, 60)
        elements.append(area({'landuse': 'residential'}, square(30, 30, 40)))
        stats = {}
        out = sg.layout('wuchang', elements, context(), stats)
        self.assertEqual(stats['lotsDroppedByRoads'], 0)
        self.assertEqual(set(out), {'routes', 'lots', 'walls', 'gates', 'lamps', 'plazas', 'verges'})
        self.assertTrue(out['lots'])
        for lot in out['lots']:
            self.assertEqual(lot[0], 'lane')
            self.assertEqual(len(lot), 6)
            for v in lot[1:3]:
                self.assertEqual(v, round(v, 2))
        for r in out['routes']:
            self.assertIn(r['cls'], sg.CLASS_WIDTH)

    def test_layout_draws_split_lane_and_keeps_lots_off_roads(self):
        # A 40 x 40 loop is split by a lane that blocks() adds; layout must draw it.
        elements = [way('tertiary', [(0, 0), (40, 0)]), way('tertiary', [(40, 0), (40, 40)]),
                    way('tertiary', [(40, 40), (0, 40)]), way('tertiary', [(0, 40), (0, 0)]),
                    # A street through the middle that only dead-ends into the block.
                    way('tertiary', [(20, -10), (20, 0)]),
                    area({'landuse': 'residential'}, square(20, 20, 30))]
        out = sg.layout('wuchang', elements, context())
        self.assertIn('lane', [r['cls'] for r in out['routes']])
        self.assertTrue(out['lots'])
        for lot in out['lots']:
            poly = corners(tuple(lot))
            for r in out['routes']:
                half = sg.CLASS_WIDTH[r['cls']] / 2
                for a, b in zip(r['points'], r['points'][1:]):
                    self.assertGreaterEqual(sg._poly_seg_dist(poly, tuple(a), tuple(b)), half + 0.15 - 0.01)
        for x, z, _ in out['lamps']:
            for lot in out['lots']:
                self.assertFalse(sg._inside((x, z), corners(tuple(lot))))

    def test_layout_keeps_lots_and_furniture_off_avoid_paths(self):
        # Riverfront walks and park paths are not roads: they bound no block,
        # but nothing may stand within width / 2 + 0.15 of them.
        elements = [way('primary', [(-40, 0), (100, 0)])]
        elements += [way('tertiary', [(0, z), (60, z)]) for z in (30, 60)]
        elements += [way('tertiary', [(x, -30), (x, 60)]) for x in (0, 30, 60)]
        elements.append(area({'landuse': 'residential'}, square(30, 15, 50)))
        elements.append(area({'amenity': 'school'}, [(36, 36), (54, 36), (54, 54), (36, 54)]))
        base = sg.layout('wuchang', elements, context())
        avoid = [{'a': [0, 4], 'b': [60, 4], 'width': 1.2},       # through the row on z = 0
                 {'a': [-40, -1.6], 'b': [100, -1.6], 'width': 0.8},  # along the lamps and verges
                 {'a': [45, 30], 'b': [45, 60], 'width': 1.0},     # across the school
                 {'a': [30, 45], 'b': [60, 45], 'width': 1.0}]     # ... both ways, through its gate
        out = sg.layout('wuchang', elements, context(avoidPaths=avoid))
        # Avoid paths are not roads: the network is unchanged.
        self.assertEqual(out['routes'], base['routes'])
        self.assertTrue(out['lots'])

        def dense(line, step=0.25):
            for (x0, z0), (x1, z1) in zip(line, line[1:]):
                n = max(1, math.ceil(math.hypot(x1 - x0, z1 - z0) / step))
                for k in range(n + 1):
                    yield (x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n)

        def too_close(layout):
            bad = {'lots': 0, 'lamps': 0, 'verges': 0, 'walls': 0, 'gates': 0}
            for path in avoid:
                a, b = tuple(path['a']), tuple(path['b'])
                r = path['width'] / 2 + 0.15 - 0.01
                bad['lots'] += sum(sg._poly_seg_dist(corners(tuple(lot)), a, b) < r
                                   for lot in layout['lots'])
                for key in ('lamps', 'gates', 'verges'):
                    bad[key] += sum(seg_dist((p[0], p[1]), a, b) < r for p in layout[key])
                bad['walls'] += sum(seg_dist(p, a, b) < r
                                    for w in layout['walls'] for p in dense(w))
            return bad

        before = too_close(base)
        for key in ('lots', 'lamps', 'verges', 'walls'):
            self.assertGreater(before[key], 0, key)    # the paths do cut through each kind
        self.assertEqual(too_close(out), {'lots': 0, 'lamps': 0, 'verges': 0, 'walls': 0, 'gates': 0})
        # Gates: houses hide this school's gate in the layout, so check the
        # furniture step alone, without lots.
        school = [e for e in elements if e['tags'].get('amenity') == 'school']
        empty = {'lots': [], 'lamps': [], 'verges': [], 'walls': [], 'gates': []}
        bare = sg.facilities(sg.network(elements, context()), [], school, context())
        self.assertGreater(too_close(dict(empty, gates=bare['gates']))['gates'], 0)
        bare = sg.facilities(sg.network(elements, context()), [], school, context(avoidPaths=avoid))
        self.assertEqual(too_close(dict(empty, gates=bare['gates'], walls=bare['walls'])),
                         {'lots': 0, 'lamps': 0, 'verges': 0, 'walls': 0, 'gates': 0})
    def test_obstacle_house_keeps_lots_off(self):
        # A web house beside the street (not in the core layout) is an obstacle:
        # no lot may overlap it, but unlike a tower it is not grown by 2.
        street = [way('tertiary', [(0, 0), (80, 0)])]
        elements = street + [area({'landuse': 'residential'}, square(40, 0, 50))]
        base = sg.layout('wuchang', elements, context())['lots']
        lot = tuple(base[len(base) // 2])
        _, x, z, yaw, scale, _ = lot
        obstacle = {'x': x + 1.0, 'z': z, 'c': math.cos(yaw), 's': math.sin(yaw),
                    'hw': HW * scale, 'hd': HD * scale}
        shadow = ('lane', obstacle['x'], z, yaw, scale, None)
        self.assertTrue(any(overlap(tuple(q), shadow) for q in base))
        out = sg.layout('wuchang', elements, context(obstacles=[obstacle]))['lots']
        self.assertTrue(out)
        self.assertFalse(any(overlap(tuple(q), shadow) for q in out))
        # No tower pad: the lots two places away along the same row stay.
        far = [q for q in base if abs(q[1] - obstacle['x']) > 2 * HW * scale + 2.5 and q[2] * z > 0]
        self.assertTrue(far)
        for q in far:
            self.assertIn(q, out)
    def test_open_frontage_on_a_lone_street(self):
        # No closing roads, so no blocks: the street still gets a row each side.
        street = [way('tertiary', [(0, 0), (80, 0)])]
        out = sg.layout('wuchang', street + [area({'landuse': 'residential'}, square(40, 0, 50))],
                        context())
        lots = out['lots']
        sides = {lot[2] > 0 for lot in lots}
        self.assertEqual(sides, {True, False})
        half = sg.CLASS_WIDTH['street'] / 2
        for lot in lots:
            f, m = front(tuple(lot))
            self.assertLess(f[1] * lot[2], 0)                     # faces the street
            self.assertAlmostEqual(abs(m[1]), half + 0.4, places=2)  # on the building line
            self.assertGreaterEqual(lot[4], 0.5 - EPS)
            self.assertLessEqual(lot[4], 0.62 + EPS)
            for x, z in corners(tuple(lot)):                      # clear of the street ends
                self.assertGreaterEqual(x, 4 - 0.01)
                self.assertLessEqual(x, 76 + 0.01)
        for i, p in enumerate(lots):
            for q in lots[i + 1:]:
                self.assertFalse(overlap(tuple(p), tuple(q)))
        self.assertEqual(sg.layout('wuchang', street, context())['lots'], [])

    def test_reserve_frontage_uses_existing_buildable_faces_only(self):
        routes = [{'cls': 'street', 'points': [[0, 0], [36, 0], [70, 0]]}]
        original = [['lane', 13, -3.8, 0, .55, .8]]
        district = area({'landuse': 'industrial'}, square(35, 0, 45))
        park = area({'leisure': 'park'}, square(29, 0, 6))
        ctx = context(guards=[{'x': 45, 'z': 0, 'r': 6}],
                      avoidPaths=[{'a': [57, -11], 'b': [57, 11], 'width': 2}])
        self.assertEqual(sg.reserve_frontage(routes, original, [], 'hankou', ctx), [])
        reserve = sg.reserve_frontage(routes, original, [district, park], 'hankou', ctx)
        self.assertEqual(reserve, sg.reserve_frontage(routes, original, [district, park], 'hankou', ctx))
        self.assertGreater(len(reserve), 4)
        for i, lot in enumerate(reserve):
            self.assertEqual(lot[0], 'wharf')
            face, mid = front(lot)
            self.assertLess(face[1] * lot[2], 0)
            self.assertGreaterEqual(abs(mid[1]), sg.CLASS_WIDTH['street'] / 2 + .5)
            self.assertLessEqual(abs(mid[1]), sg.CLASS_WIDTH['street'] / 2 + 1.2)
            self.assertTrue(all(abs(x - 29) > 6 and abs(x - 57) >= 1.15 for x, _ in corners(lot)))
            self.assertTrue(all(math.hypot(x - 45, z) >= 6 for x, z in corners(lot)))
            for other in original + reserve[:i]:
                self.assertFalse(overlap(lot, other))


if __name__ == '__main__':
    unittest.main()
