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
        companions = ("tiemen", "moshan_gate", "park_stupa", "park_paifang",
                      "park_pavilion", "park_pavilion_north", "park_cranes", "park_bell",
                      "park_spring", "park_summer", "park_autumn", "park_winter", "park_yuefei")
        self.assertEqual(tuple(sites), (*KEYS, *ORIGINAL, *companions))
        self.assertEqual(len(sites), 124)
        for key in companions:
            self.assertIn(sites[key]["view"], sites)
            self.assertEqual(sites[key]["region"], sites[sites[key]["view"]]["region"])
        self.assertEqual(len(set(s["title"] for s in sites.values())), len(sites))
        self.assertEqual(sum(s["region"] == "桥梁" for s in sites.values()), 13)
        self.assertEqual(sum(key == "wuda" or bool(site.get("campus")) for key, site in sites.items()), 30)
        self.assertEqual(sites["qc"]["title"], "晴川阁 · 铁门关")
        self.assertEqual(sites["lake"]["title"], "东湖 · 行吟阁")

    def test_only_the_published_views_are_listed_in_study_order(self):
        from tools.blender.handoff import catalogue, plate_catalogue

        sites = catalogue()
        groups = plate_catalogue(sites)
        self.assertEqual(tuple(groups), tuple(sites))
        self.assertEqual([views[0] for views in groups.values()], list(sites))
        keys = [key for views in groups.values() for key in views]
        self.assertEqual(len(set(keys)), 408)
        self.assertEqual(len(keys), 408)
        self.assertEqual(groups["chumarket"], ["chumarket", "chumarket-portal", "chumarket-lane",
                                               "chumarket-terrace", "chumarket-shops", "chumarket-lattice"])
        self.assertIn("chutian-phoenix", groups["chutian"])
        self.assertIn("whugate-name", groups["whugate"])
        self.assertIn("tower-plaque-north", groups["tower"])
        self.assertIn("park_stupa-lotus", groups["park_stupa"])
        self.assertEqual(groups["wbu"], ["wbu", "wbu-ripple", "wbu-terrace", "wbu-entry"])
        self.assertIn("whxy-light", groups["whxy"])
        self.assertNotIn("tower-park", keys)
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

    def test_campus_archive_keeps_global_numbers_and_only_published_campus_models(self):
        import hashlib
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from zipfile import ZipFile
        from tools.blender import handoff

        sites = handoff.catalogue()
        keys = ["wuda", *(key for key, site in sites.items() if site.get("campus"))]
        with TemporaryDirectory() as tmp, patch.object(handoff, "OUT", Path(tmp)), \
                patch("sys.argv", ["handoff.py", "--campus-only", "https://example.test/map/"]):
            out = Path(tmp)
            for key in keys:
                (out / f"{key}-refined.glb").write_bytes(glb(name=key))
            (out / "wuhan-campus.png").write_bytes(PNG)
            (out / "wuda-multiview.glb").write_bytes(b"reference")
            (out / "tower-refined.glb").write_bytes(b"not a campus model")
            (out / "wuda-photo.png").write_bytes(PNG)
            handoff.main()
            with ZipFile(out / "wuhan-campus.zip") as bundle:
                names = [n for n in bundle.namelist() if n.endswith(".glb")]
                self.assertEqual(names, [
                    f"GLB/{list(sites).index(k) + 1:03} {sites[k]['title']} - {k}.glb" for k in keys])
                self.assertEqual(len(names), 30)
                self.assertEqual(set(bundle.namelist()), set(names) | {
                    "wuhan-campus.png", "README.md", "SHA256SUMS",
                    "docs/landmark-atlas.md", "docs/wenkai-license.txt"})
                note = bundle.read("README.md").decode()
                self.assertIn("https://example.test/map/?gallery&campus#scuec", note)
                self.assertLess(note.index("#wuda)"), note.index("#whulib)"))
                for key, name in zip(keys, names):
                    self.assertEqual(bundle.read(name), glb(name=key))
                checks = bundle.read("SHA256SUMS").decode().splitlines()
                self.assertEqual(len(checks), len(names) + 1)
                self.assertEqual({row.split("  ", 1)[1] for row in checks}, set(names) | {"wuhan-campus.png"})
                for row in checks:
                    digest, name = row.split("  ", 1)
                    self.assertEqual(digest, hashlib.sha256(bundle.read(name)).hexdigest())

    def test_campus_models_need_no_poster_and_failed_exports_do_not_replace_the_package(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from zipfile import ZipFile
        from tools.blender import handoff

        with TemporaryDirectory() as tmp, patch.object(handoff, "OUT", Path(tmp)), \
                patch("sys.argv", ["handoff.py", "--campus-only"]):
            out = Path(tmp)
            target = out / "wuhan-campus.zip"
            for key, site in handoff.catalogue().items():
                if key == "wuda" or site.get("campus"):
                    (out / f"{key}-refined.glb").write_bytes(glb())
            handoff.main()
            previous = target.read_bytes()
            with ZipFile(target) as bundle:
                self.assertNotIn(b"wuhan-campus.png", bundle.read("README.md"))
                self.assertNotIn(b"?gallery", bundle.read("README.md"))
            for bad in (glb()[:-1], glb(buffers=[{"uri": "outside.bin"}])):
                (out / "wuda-refined.glb").write_bytes(bad)
                with self.assertRaisesRegex(ValueError, "wuda"):
                    handoff.main()
                self.assertEqual(previous, target.read_bytes())
            (out / "wuda-refined.glb").write_bytes(glb())
            (out / "wuhan-campus.png").write_bytes(PNG[:-1])
            with self.assertRaisesRegex(ValueError, "wuhan-campus"):
                handoff.main()
            self.assertEqual(previous, target.read_bytes())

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
