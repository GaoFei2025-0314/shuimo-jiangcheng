import base64
import struct
import unittest
import zlib

from tools.blender.architecture_codec import encode_architecture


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
