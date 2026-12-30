"""Contours must stay disjoint when Blender turns the lettering into relief."""
from pathlib import Path
import runpy
import unittest

SOURCE = Path(__file__).resolve().parents[2] / "tools/blender/glyphs.gen.py"


def turn(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def overlaps(a, b, c, d):
    # Exclude disjoint intervals first, including collinear but separated tips.
    for i in (0, 1):
        if max(a[i], b[i]) < min(c[i], d[i]) or max(c[i], d[i]) < min(a[i], b[i]):
            return False
    return turn(a, b, c) * turn(a, b, d) <= 0 and turn(c, d, a) * turn(c, d, b) <= 0


class InscriptionTests(unittest.TestCase):
    def test_strokes_do_not_cut_through_themselves_or_touch_another_loop(self):
        table = runpy.run_path(str(SOURCE))
        self.assertEqual(set(table["GLYPHS"]), set("".join(
            text for rows in table["INSCRIPTIONS"].values() for text in rows)))
        for char, contours in table["GLYPHS"].items():
            with self.subTest(char=char):
                self.assertTrue(contours)
                seen, edges = set(), []
                for contour in contours:
                    points = [tuple(map(int, p.split(","))) for p in contour.split()]
                    self.assertGreaterEqual(len(points), 3)
                    for i, a in enumerate(points):
                        self.assertNotIn(a, seen)
                        seen.add(a)
                        b = points[(i + 1) % len(points)]
                        for c, d in edges:
                            if a != d and b != c:
                                self.assertFalse(overlaps(a, b, c, d), (a, b, c, d))
                        edges.append((a, b))
