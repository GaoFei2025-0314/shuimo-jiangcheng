import base64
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


def context(**extra):
    ctx = {'grid': None, 'handStreets': [], 'towers': [], 'guards': []}
    ctx.update(extra)
    return ctx


def way(highway, points, name=None):
    """Build an Overpass way from map-unit (x, z) points."""
    tags = {'highway': highway}
    if name:
        tags['name'] = name
    geometry = []
    for x, z in points:
        lon = x * sg.MPU / sg.M_LON + sg.O[0]
        lat = sg.O[1] - z * sg.MPU / sg.M_LAT
        geometry.append({'lat': lat, 'lon': lon})
    return {'type': 'way', 'id': len(points), 'tags': tags, 'geometry': geometry}


def grid_ways(highway, coords, lo, hi):
    ways = []
    for c in coords:
        ways.append(way(highway, [(lo, c), (hi, c)]))
        ways.append(way(highway, [(c, lo), (c, hi)]))
    return ways


def centroid(ring):
    return (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))


class NetworkTest(unittest.TestCase):
    def test_project_matches_web(self):
        x, z = sg.project(114.29694, 30.54694)
        self.assertAlmostEqual(x, 0, places=9)
        self.assertAlmostEqual(z, 0, places=9)
        # 0.01 deg of longitude; src/01-core.js geo() gives 73.744 here
        # (the brief's 73.17 does not follow from its own constants).
        x, z = sg.project(114.30694, 30.54694)
        self.assertLess(abs(x - 73.744), 0.01)
        self.assertAlmostEqual(z, 0, places=9)

    def test_classify(self):
        self.assertEqual(sg.classify({'highway': 'primary'}), 'main')
        self.assertEqual(sg.classify({'highway': 'secondary'}), 'main')
        self.assertEqual(sg.classify({'highway': 'tertiary'}), 'street')
        self.assertEqual(sg.classify({'highway': 'living_street'}), 'lane')
        self.assertEqual(sg.classify({'highway': 'pedestrian'}), 'walk')
        self.assertIsNone(sg.classify({'highway': 'service'}))
        self.assertIsNone(sg.classify({'highway': 'footway'}))

    def test_dual_carriageway_merges(self):
        elements = [
            way('primary', [(0, 0), (60, 0)], name='Zhongshan Avenue'),
            way('primary', [(60, 2), (0, 2)], name='Zhongshan Avenue'),
        ]
        routes = sg.network(elements, context())
        self.assertEqual(len(routes), 1)
        self.assertEqual(routes[0]['cls'], 'main')
        for x, z in routes[0]['points']:
            self.assertLess(abs(z - 1.0), 0.1)

    def test_junction_snap(self):
        elements = [
            way('tertiary', [(0, 0), (20, 0)]),
            way('tertiary', [(21, 0), (21, 20)]),
        ]
        routes = sg.network(elements, context())
        self.assertEqual(len(routes), 2)
        ends_a = {routes[0]['points'][0], routes[0]['points'][-1]}
        ends_b = {routes[1]['points'][0], routes[1]['points'][-1]}
        self.assertEqual(len(ends_a & ends_b), 1)

    def test_dangling_lane_dropped(self):
        elements = [
            way('tertiary', [(0, 0), (0, 40)]),
            way('tertiary', [(30, 0), (30, 40)]),
            way('living_street', [(0, 10), (30, 10)]),
            way('living_street', [(0, 25), (15, 25)]),
        ]
        routes = sg.network(elements, context())
        lanes = [r for r in routes if r['cls'] == 'lane']
        self.assertEqual(len(lanes), 1)
        for x, z in lanes[0]['points']:
            self.assertAlmostEqual(z, 10, places=6)

    def test_hand_street_wins(self):
        hand = [{'a': [-50, 0], 'b': [50, 0], 'width': 3.0, 'group': 'hand'}]
        d = (math.cos(math.radians(10)), math.sin(math.radians(10)))
        near = [(-10 * d[0], 3 - 10 * d[1]), (10 * d[0], 3 + 10 * d[1])]
        elements = [
            way('tertiary', near),
            way('tertiary', [(-20, 40), (20, 40)]),
        ]
        routes = sg.network(elements, context(handStreets=hand))
        self.assertEqual(len(routes), 1)
        for x, z in routes[0]['points']:
            self.assertAlmostEqual(z, 40, places=6)


class BlocksTest(unittest.TestCase):
    def test_grid_square_makes_four_blocks(self):
        ctx = context()
        routes = sg.network(grid_ways('tertiary', [0, 30, 60], 0, 60), ctx)
        blocks = sg.blocks(routes, ctx)
        self.assertEqual(len(blocks), 4)
        half = sg.CLASS_WIDTH['street'] / 2
        expected = (30 - 2 * half) ** 2
        for block in blocks:
            self.assertLess(abs(block['area'] - expected) / expected, 0.05)
            self.assertEqual(len(block['edges']), 4)
            self.assertEqual(len(block['ring']), 4)
            for edge in block['edges']:
                self.assertEqual(edge['cls'], 'street')

    def test_tiny_loop_merges_into_neighbour(self):
        ctx = context()
        elements = grid_ways('tertiary', [0, 30, 60], 0, 60)
        # An isolated 6 x 6 loop inside the first block.
        elements.append(way('tertiary', [(10, 10), (16, 10), (16, 16), (10, 16), (10, 10)]))
        # A 6 x 6 corner cut off another block by two short streets.
        elements.append(way('tertiary', [(36, 30), (36, 36), (30, 36)]))
        routes = sg.network(elements, ctx)
        blocks = sg.blocks(routes, ctx)
        self.assertEqual(len(blocks), 4)
        for block in blocks:
            self.assertGreaterEqual(block['area'], 60)
        # The loop and the merged-away corner no longer stand as routes.
        for r in routes:
            for x, z in r['points']:
                self.assertFalse(9 < x < 17 and 9 < z < 17)
            for a, b in zip(r['points'], r['points'][1:]):
                m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                for block in blocks:
                    if sg._inside(m, block['ring']):
                        self.assertLess(sg._ring_dist(m, block['ring']), 1e-3)

    def test_osm_meets_hand_street(self):
        hand = [{'a': [0, 0], 'b': [30, 0], 'width': 3.0, 'group': 'hand'}]
        ctx = context(handStreets=hand)
        elements = [way('primary', [(-30, 0.6), (0, 0.6), (30, 0.6), (60, 0.6)]),
                    way('tertiary', [(-30, 30), (60, 30)])]
        for x in (-30, 0, 30, 60):
            elements.append(way('tertiary', [(x, 0.6), (x, 30)]))
        blocks = sg.blocks(sg.network(elements, ctx), ctx)
        self.assertEqual(len(blocks), 3)
        middle = [b for b in blocks if 0 < centroid(b['ring'])[0] < 30]
        self.assertEqual(len(middle), 1)
        self.assertIn('hand', [e['cls'] for e in middle[0]['edges']])

    def test_large_block_split(self):
        ctx = context()
        elements = [
            way('tertiary', [(0, 0), (40, 0)]),
            way('tertiary', [(40, 0), (40, 40)]),
            way('tertiary', [(40, 40), (0, 40)]),
            way('tertiary', [(0, 40), (0, 0)]),
        ]
        blocks = sg.blocks(sg.network(elements, ctx), ctx)
        self.assertEqual(len(blocks), 2)
        for block in blocks:
            self.assertLessEqual(block['area'], 900)
            self.assertIn('lane', [e['cls'] for e in block['edges']])

    def test_split_lane_joins_routes(self):
        ctx = context()
        elements = [
            way('tertiary', [(0, 0), (40, 0)]),
            way('tertiary', [(40, 0), (40, 40)]),
            way('tertiary', [(40, 40), (0, 40)]),
            way('tertiary', [(0, 40), (0, 0)]),
        ]
        routes = sg.network(elements, ctx)
        blocks = sg.blocks(routes, ctx)
        chords = {frozenset((sg._key(e['a']), sg._key(e['b'])))
                  for b in blocks for e in b['edges'] if e['cls'] == 'lane'}
        self.assertEqual(len(chords), 1)
        lanes = [r for r in routes if r['cls'] == 'lane']
        self.assertEqual(len(lanes), 1)
        ends = frozenset((sg._key(lanes[0]['points'][0]), sg._key(lanes[0]['points'][-1])))
        self.assertEqual(ends, next(iter(chords)))

    def test_curved_road_edges_follow_the_road(self):
        # A main road bending 1 degree at each vertex: every turn is below
        # COLLINEAR_DEG, but a chord over several vertices drifts off the road.
        r = 8 / math.radians(1.0)
        arc = []
        for k in range(10):
            phi = math.radians((k - 4.5) * 1.0)
            arc.append((36 + r * math.sin(phi), -r * (1 - math.cos(phi))))
        a, b = arc[0], arc[-1]
        routes = [{'cls': 'main', 'points': arc},
                  {'cls': 'street', 'points': [b, (b[0], 10)]},
                  {'cls': 'street', 'points': [(b[0], 10), (a[0], 10)]},
                  {'cls': 'street', 'points': [(a[0], 10), a]}]
        found = sg.blocks(routes, context())
        self.assertEqual(len(found), 1)
        for e in found[0]['edges']:
            m = ((e['a'][0] + e['b'][0]) / 2, (e['a'][1] + e['b'][1]) / 2)
            d = min(sg._seg_dist(m, p, q) for rt in routes for p, q in zip(rt['points'], rt['points'][1:]))
            self.assertLessEqual(d, 0.2)

    def test_merged_edge_leaves_no_route_inside(self):
        # A street 3 off a grid line cuts slivers that merge back into blocks.
        ctx = context()
        elements = grid_ways('tertiary', [0, 30, 60], 0, 60)
        elements.append(way('tertiary', [(-10, 33), (70, 33)]))
        routes = sg.network(elements, ctx)
        blocks = sg.blocks(routes, ctx)
        self.assertTrue(blocks)
        for r in routes:
            for p, q in zip(r['points'], r['points'][1:]):
                n = max(1, int(sg._dist(p, q) / 0.5))
                for k in range(n + 1):
                    m = sg._lerp(p, q, k / n)
                    for block in blocks:
                        if sg._inside(m, block['ring']):
                            self.assertLess(sg._ring_dist(m, block['ring']), 1e-3, (r['cls'], p, q, m))

    def test_stray_route_across_split_lane_dropped(self):
        # A dead-end street floats inside a big block and crosses the split lane.
        routes = [{'cls': 'street', 'points': [(0, 0), (40, 0), (40, 40), (0, 40), (0, 0)]},
                  {'cls': 'street', 'points': [(10, 10), (30, 30)]}]
        blocks = sg.blocks(routes, context())
        self.assertEqual(len(blocks), 2)
        for r in routes:
            for p, q in zip(r['points'], r['points'][1:]):
                for k in range(21):
                    m = sg._lerp(p, q, k / 20)
                    for block in blocks:
                        if sg._inside(m, block['ring']):
                            self.assertLess(sg._ring_dist(m, block['ring']), 1e-3, (p, q, m))

    def test_shore_closes_open_block(self):
        # Land is x < 30 on a 40 x 40 grid; roads run on into the water.
        w = h = 40
        flags = bytearray(w * h)
        for iz in range(h):
            for ix in range(30):
                flags[iz * w + ix] = 1
        grid = {'x0': 0, 'z0': 0, 'w': w, 'h': h, 'cell': 1,
                'flags': base64.b64encode(bytes(flags)).decode('ascii')}
        self.assertEqual(sg.grid_flags(grid, 10.5, 3.5), 1)
        self.assertEqual(sg.grid_flags(grid, 35.5, 3.5), 0)
        self.assertEqual(sg.grid_flags(grid, -1, 3.5), 0)
        self.assertEqual(sg.grid_flags(None, 1e6, -1e6), 1)

        ctx = context(grid=grid)
        elements = [
            way('tertiary', [(5, 0), (5, 40)]),
            way('tertiary', [(0, 5), (38, 5)]),
            way('tertiary', [(0, 35), (38, 35)]),
        ]
        routes = sg.network(elements, ctx)
        for r in routes:
            for x, z in r['points']:
                self.assertLessEqual(x, 30.01)
        blocks = sg.blocks(routes, ctx)
        middle = [b for b in blocks if 15 < centroid(b['ring'])[0] < 20
                  and 15 < centroid(b['ring'])[1] < 25]
        self.assertEqual(len(middle), 1)
        shore = [e for e in middle[0]['edges'] if e['cls'] == 'shore']
        self.assertTrue(shore)
        for e in shore:
            self.assertLess(abs(e['a'][0] - 30), 0.5)
            self.assertLess(abs(e['b'][0] - 30), 0.5)
        for b in blocks:
            self.assertLess(centroid(b['ring'])[0], 30)


    def test_grid_border_is_not_shore(self):
        w = h = 100
        grid = {'x0': 0, 'z0': 0, 'w': w, 'h': h, 'cell': 1,
                'flags': base64.b64encode(bytes([1]) * (w * h)).decode('ascii')}
        ctx = context(grid=grid)
        elements = [
            way('tertiary', [(35, 35), (65, 35)]),
            way('tertiary', [(65, 35), (65, 65)]),
            way('tertiary', [(65, 65), (35, 65)]),
            way('tertiary', [(35, 65), (35, 35)]),
        ]
        blocks = sg.blocks(sg.network(elements, ctx), ctx)
        self.assertEqual(len(blocks), 1)
        self.assertNotIn('shore', [e['cls'] for e in blocks[0]['edges']])


if __name__ == '__main__':
    unittest.main()
