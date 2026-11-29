import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[2] / 'tools' / 'geodata' / 'osm.py'


def load_module():
    spec = importlib.util.spec_from_file_location('osm', MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class OsmTest(unittest.TestCase):
    def test_areas_hold_the_three_districts(self):
        osm = load_module()
        self.assertEqual(osm.AREAS, {
            'hankou': (114.278, 30.571, 114.300, 30.590),
            'wuchang': (114.290, 30.538, 114.312, 30.562),
            'hanyang': (114.247, 30.540, 114.272, 30.562),
        })

    def test_query_names_every_layer(self):
        osm = load_module()
        query = osm.overpass_query(osm.AREAS['hankou'])
        for needle in [
            'highway~"^(primary|secondary|tertiary|residential|unclassified|living_street|pedestrian)$"',
            'building',
            'landuse~"^(residential|commercial|industrial)$"',
            'amenity~"^(school|hospital|university|place_of_worship)$"',
            'leisure=park',
            'place=square',
            'out geom tags',
        ]:
            self.assertIn(needle, query)

    def test_validate_rejects_empty_and_partial(self):
        osm = load_module()
        with self.assertRaises(ValueError):
            osm.validate({'elements': []}, 'hankou')
        with self.assertRaises(ValueError):
            osm.validate({'remark': 'runtime error: out of memory', 'elements': [
                {'type': 'way', 'id': 1, 'tags': {'highway': 'primary'}},
                {'type': 'way', 'id': 2, 'tags': {'building': 'yes'}},
            ]}, 'hankou')
        with self.assertRaises(ValueError):
            osm.validate({'elements': [
                {'type': 'way', 'id': 1, 'tags': {'highway': 'primary'}},
            ]}, 'hankou')

    def test_validate_accepts_minimal(self):
        osm = load_module()
        payload = {'elements': [
            {'type': 'way', 'id': 1, 'tags': {'highway': 'primary'}},
            {'type': 'way', 'id': 2, 'tags': {'building': 'yes'}},
        ]}
        self.assertIs(osm.validate(payload, 'hankou'), payload)


if __name__ == '__main__':
    unittest.main()
