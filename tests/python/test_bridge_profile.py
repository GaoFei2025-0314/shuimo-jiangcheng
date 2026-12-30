import unittest

from tools.blender import bridge_profile as bridge


class WuhanBridgeTests(unittest.TestCase):
    def test_continuous_units_and_common_seats(self):
        self.assertEqual(len(bridge.UNITS), 3)
        self.assertEqual(len(bridge.PIERS), 8)
        self.assertAlmostEqual(2 * bridge.MAIN, 1155.5)
        for i, (start, stop) in enumerate(bridge.UNITS):
            self.assertAlmostEqual(stop - start, 384)
            for j in range(3):
                panels = bridge.panel_centres()[24*i + 8*j:24*i + 8*j + 8]
                self.assertEqual(panels, tuple(start + 128*j + 8 + 16*k for k in range(8)))
        for i, y in enumerate(bridge.PIERS):
            self.assertAlmostEqual(y, -bridge.PIERS[-i-1])
            self.assertLess(abs(y - (-576 + (i+1)*128)), .6)
        self.assertEqual(bridge.UPPER - bridge.LOWER, 16)

    def test_approaches_include_their_end_seats(self):
        self.assertAlmostEqual(bridge.RIGHT_END - bridge.LEFT_END, 1670.4)
        for bank, length, openings, shared in [(-1, 303.45, 17, 5), (1, 211.45, 12, 3)]:
            stations = bridge.arch_stations(bank)
            self.assertAlmostEqual(abs(bridge.end(bank)) - bridge.MAIN, length)
            self.assertEqual(len(stations), openings + 1)
            self.assertAlmostEqual(stations[shared], bridge.rail_end(bank))
            self.assertGreater(abs(stations[0]), bridge.MAIN)
            self.assertLess(abs(stations[-1]), abs(bridge.end(bank)))
            self.assertTrue(all(round((b-a)*bank, 1) in (16, 17.2)
                                for a, b in zip(stations, stations[1:])))
            self.assertEqual(bridge.level(bridge.MAIN*bank), bridge.ROAD)
            self.assertLess(bridge.level(bridge.end(bank)), bridge.ROAD)

    def test_track_gauge_measures_inside_faces_in_map_and_study(self):
        for width in (bridge.RAIL_HEAD, bridge.MAP_RAIL_HEAD):
            for axis in bridge.TRACKS:
                left, right = (axis + dx for dx in bridge.rail_offsets(width))
                self.assertAlmostEqual(right - width / 2 - (left + width / 2), 1.435)
                self.assertAlmostEqual((left + right) / 2, axis)

    def test_cross_section_and_pavilion_clearance(self):
        self.assertEqual(bridge.CARRIAGE, 18)
        self.assertEqual(bridge.WIDTH, 22.5)
        self.assertEqual(bridge.TRACKS[1] - bridge.TRACKS[0], 4.1)
        self.assertAlmostEqual(bridge.GAUGE, 1.435)
        self.assertGreater(bridge.TRUSS_X, bridge.TRACKS[1] + bridge.GAUGE)
        self.assertGreater(bridge.TOWER_X - bridge.SHAFT_RADIUS, bridge.CARRIAGE / 2)
        self.assertLess(bridge.TOWER_X - bridge.OPENING / 2, bridge.WIDTH / 2)
        self.assertAlmostEqual(bridge.TOP - bridge.BASE, 35)
        for bank in (-1, 1):
            self.assertGreater(abs(bridge.arch_stations(bank)[0]) - bridge.TOWER_Y, bridge.SHAFT_RADIUS)
