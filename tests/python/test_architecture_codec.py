import base64
import struct
import unittest
import zlib

from tools.blender.architecture_codec import block_size, encode_architecture, split_blocks


class ArchitectureCodecTests(unittest.TestCase):
    def test_delta_shuffle_and_optional_smooth_layout(self):
        packed = encode_architecture({
            "gate": {
                "stone": (
                    [32767, -32768, 1, -32768, 32767, 0, -32767, 32766, 256],
                    [0, 2, 1, 1, 0, 2], [0, 128, 255], [0, 6],
                ),
                "plaster": ([30, 20, 10], [], [64]),
            },
        })
        self.assertEqual(packed["layout"], [["gate", [["stone", 3, 6, 2], ["plaster", 1, 0, 0]]]])
        self.assertEqual(
            zlib.decompress(base64.b64decode(packed["data"])),
            bytes.fromhex(
                "ff 00 01 01 ff ff 01 ff 00  7f 80 00 00 ff ff 00 ff 01 "  # XYZ deltas
                "00 02 ff ff fe 00  00 00 ff ff ff 00 "  # high-watermark index deltas
                "00 80 ff "  # sky visibility
            ) + struct.pack("<II", 0, 6) + bytes.fromhex("1e 14 0a 00 00 00 40"),
        )

    def test_coordinate_outside_int16_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "int16"):
            encode_architecture({"gate": {"stone": ([32768, 0, 0], [], [0])}})

    def test_instances_and_levels_extend_the_layout_record(self):
        nail = ([0, 0, 0, 128, 0, 0, 0, 128, 0], [0, 1, 2], [9, 99, 199])
        packed = encode_architecture({"tower": [
            {"material": "bronze", "arrays": nail, "transforms": [1, 0, 0, 0, 1, 0, 0, 0, 1, 5, 6, 7] * 2},
            {"material": "bronze", "arrays": nail, "lod": "near"},
            {"material": "stone", "arrays": nail, "lod": "far", "transforms": [0.5] * 12},
        ]})
        records = packed["layout"][0][1]
        self.assertEqual(records, [["bronze", 3, 3, 0, 2], ["bronze", 3, 3, 0, 0, 1], ["stone", 3, 3, 0, 1, 2]])
        raw = zlib.decompress(base64.b64decode(packed["data"]))
        self.assertEqual(sum(map(block_size, records)), len(raw))
        self.assertEqual(raw[27:27 + 48], struct.pack("<12f", 1, 0, 0, 0, 1, 0, 0, 0, 1, 5, 6, 7))
        self.assertEqual(split_blocks(packed)["tower"], (records, raw))

    def test_instances_need_whole_transforms(self):
        nail = ([0, 0, 0], [], [0])
        for transforms in ([], [1] * 11):
            with self.assertRaisesRegex(ValueError, "twelve"):
                encode_architecture({"gate": [{"material": "stone", "arrays": nail, "transforms": transforms}]})
