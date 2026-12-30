import base64
import json
import struct
import unittest
import zlib

from tools.blender.handoff import embed_glb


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
        self.assertEqual(len(sites), 90)
        for key in companions:
            self.assertIn(sites[key]["view"], sites)
            self.assertEqual(sites[key]["region"], sites[sites[key]["view"]]["region"])
        self.assertEqual(len(set(s["title"] for s in sites.values())), len(sites))
        self.assertEqual(sum(s["region"] == "桥梁" for s in sites.values()), 13)
        self.assertEqual(sites["qc"]["title"], "晴川阁 · 铁门关")
        self.assertEqual(sites["lake"]["title"], "东湖 · 行吟阁")
