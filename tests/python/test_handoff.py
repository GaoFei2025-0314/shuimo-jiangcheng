import base64
import json
import struct
import unittest
import zlib

from tools.blender.handoff import embed_glb


# A one-pixel PNG with valid IHDR, IDAT and IEND chunks.
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


def glb(**fields):
    data = json.dumps({"meshes": [{}], "nodes": [{"mesh": 0}], **fields}).encode()
    data += b" " * (-len(data) % 4)
    return struct.pack("<4sIII4s", b"glTF", 2, 20 + len(data), len(data), b"JSON") + data


class HandoffTests(unittest.TestCase):
    def test_exact_round_trip(self):
        raw = glb(images=[{"bufferView": 1}])
        markup = embed_glb("gude", raw)
        self.assertIn('id="glb-gude"', markup)
        body = markup.split(">")[1].split("<")[0]
        self.assertEqual(raw, zlib.decompress(base64.b64decode(body, validate=True)))

    def test_reject_incomplete_and_network_models(self):
        for data in (b"", glb()[:-1], glb(meshes=[]), glb(images=[{"uri": "outside.jpg"}]),
                     glb(buffers=[{"uri": "https://example.test/mesh.bin"}])):
            with self.subTest(data=data), self.assertRaises(ValueError):
                embed_glb("gude", data)

    def test_catalogue_includes_every_standalone_model_once(self):
        from tools.blender.atlas import ORIGINAL, KEYS
        from tools.blender.handoff import catalogue

        sites = catalogue()
        companions = ("tiemen", "park_stupa", "park_pavilion", "park_pavilion_north",
                      "park_bell", "park_yuefei")
        main = [key for key in KEYS if key != "whugate"]
        self.assertEqual(tuple(sites), (*main, *ORIGINAL, *companions))
        self.assertEqual(len(sites), 82)
        self.assertIn("whugate", KEYS)
        for key in companions:
            self.assertIn(sites[key]["view"], sites)
            self.assertEqual(sites[key]["region"], sites[sites[key]["view"]]["region"])
        self.assertEqual(len(set(s["title"] for s in sites.values())), len(sites))
        self.assertEqual(sum(s["region"] == "桥梁" for s in sites.values()), 13)
        self.assertEqual(sites["qc"]["title"], "晴川阁 · 铁门关")
        self.assertEqual(sites["lake"]["title"], "东湖 · 行吟阁")

    def test_only_the_published_views_are_listed_in_study_order(self):
        from tools.blender.handoff import catalogue, plate_catalogue

        sites = catalogue()
        groups = plate_catalogue(sites)
        self.assertEqual(tuple(groups), tuple(sites))
        self.assertEqual([views[0] for views in groups.values()], list(sites))
        keys = [key for views in groups.values() for key in views]
        self.assertEqual(len(set(keys)), 248)
        self.assertEqual(len(keys), 248)
        self.assertIn("tower-plaque-north", groups["tower"])
        self.assertIn("park_stupa-lotus", groups["park_stupa"])
        self.assertNotIn("tower-park", keys)
        self.assertNotIn("chutian-phoenix", keys)
        self.assertEqual(groups["chumarket"], ["chumarket", "chumarket-shops", "chumarket-lattice",
                                               "chumarket-terrace"])
        self.assertEqual(groups["chutian"], ["chutian", "chutian-plaque"])
        self.assertFalse(any(k.startswith(("park_cranes", "park_paifang", "moshan_gate", "whugate",
                                          "park_spring", "park_summer", "park_autumn", "park_winter"))
                             for k in keys))
        self.assertNotIn("gude-reference-front", keys)

    def test_plate_archive_rejects_truncated_render(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from tools.blender import handoff

        sites = {"tower": {"title": "黄鹤楼"}}
        with TemporaryDirectory() as folder, patch.object(handoff, "OUT", Path(folder)), \
                patch.object(handoff, "plate_catalogue", return_value={"tower": ["tower"]}):
            (Path(folder) / "tower.png").write_bytes(b"\x89PNG\r\n\x1a\n")
            with self.assertRaisesRegex(ValueError, "Incomplete PNG for tower"):
                handoff.plate_archive(Path(folder) / "views.zip", sites)

    def test_city_only_bundle_excludes_other_images_and_studies(self):
        import hashlib
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from zipfile import ZipFile
        from tools.blender import handoff

        with TemporaryDirectory() as tmp, patch.object(handoff, "OUT", Path(tmp)), \
                patch("sys.argv", ["handoff.py", "--city-only"]):
            files = {"city.blend": b"BLENDER city", "tower-park.blend": b"BLENDER park"}
            for names in handoff.CITY_VIEWS.values():
                for key in names:
                    files[key + ".png"] = PNG
            self.assertEqual(len(files), 30)
            for name, data in files.items():
                (Path(tmp) / name).write_bytes(data)
            (Path(tmp) / "tower-reference.png").write_bytes(b"private")
            handoff.main()
            with ZipFile(Path(tmp) / "wuhan-city.zip") as bundle:
                sums = bundle.read("SHA256SUMS").decode().splitlines()
                self.assertEqual(len(sums), len(files))
                self.assertEqual(len(bundle.namelist()), len(files) + 2)
                self.assertIn("README.md", bundle.namelist())
                for entry in sums:
                    digest, name = entry.split("  ", 1)
                    data = bundle.read(name)
                    self.assertEqual(data, files.pop(Path(name).name))
                    self.assertEqual(digest, hashlib.sha256(data).hexdigest())
                self.assertFalse(files)

    def test_failed_city_export_preserves_previous_bundle(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from tools.blender import handoff

        with TemporaryDirectory() as tmp, patch.object(handoff, "OUT", Path(tmp)), \
                patch("sys.argv", ["handoff.py", "--city-only"]):
            target = Path(tmp) / "wuhan-city.zip"
            target.write_bytes(b"previous")
            for file in ("city.blend", "tower-park.blend"):
                (Path(tmp) / file).write_bytes(b"BLENDER test")
            damaged = bytearray(PNG)
            damaged[42] ^= 1
            for data, reason in ((PNG[:8], "Incomplete"), (damaged, "Corrupt")):
                (Path(tmp) / "city.png").write_bytes(data)
                with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason + " PNG for city"):
                    handoff.main()
                self.assertEqual(target.read_bytes(), b"previous")
