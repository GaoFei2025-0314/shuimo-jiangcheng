import base64
import math
import random
import struct
import unittest
import zlib

from tools.blender.architecture_codec import (
    FLAG_FRAME,
    FLAG_NORMALS,
    block_size,
    encode_architecture,
    encode_octahedral_normal,
    join_blocks,
    optimize_mesh,
    split_blocks,
)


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

    def test_instances_levels_frame_and_normals_extend_the_layout_record(self):
        nail = ([0, 0, 0, 128, 0, 0, 0, 128, 0], [0, 1, 2], [9, 99, 199])
        normals = [0, 0, 127, 0, 0, -127]
        frame = (1.5, -2.5, 3.0, 0.0005)
        packed = encode_architecture({"tower": [
            {"material": "bronze", "arrays": nail, "transforms": [1, 0, 0, 0, 1, 0, 0, 0, 1, 5, 6, 7] * 2},
            {"material": "bronze", "arrays": nail, "lod": "near", "frame": frame, "normals": normals},
            {"material": "stone", "arrays": nail, "lod": "far", "transforms": [0.5] * 12},
        ]})
        records = packed["layout"][0][1]
        self.assertEqual(records, [
            ["bronze", 3, 3, 0, 2],
            ["bronze", 3, 3, 0, 0, 1, FLAG_FRAME | FLAG_NORMALS],
            ["stone", 3, 3, 0, 1, 2],
        ])
        raw = zlib.decompress(base64.b64decode(packed["data"]))
        self.assertEqual(sum(map(block_size, records)), len(raw))
        self.assertEqual(raw[27:27 + 48], struct.pack("<12f", 1, 0, 0, 0, 1, 0, 0, 0, 1, 5, 6, 7))
        self.assertEqual(split_blocks(packed)["tower"], (records, raw))
        rejoined = join_blocks(split_blocks(packed))
        self.assertEqual(rejoined["layout"], packed["layout"])
        self.assertEqual(zlib.decompress(base64.b64decode(rejoined["data"])), raw)

    def test_join_preserves_every_byte_and_compresses_like_fields_together(self):
        # Position deltas, triangle deltas and light have very different frequency tables.
        rng = random.Random(431)
        count = 1024
        record = ["ink", count, 3 * count, 0]

        def mesh_bytes():
            fields = [bytes(rng.randrange(n) for _ in range(3 * count)) for n in (256, 4, 16, 2)]
            return b"".join(fields) + bytes(rng.randrange(16) for _ in range(count))

        models = {"hall": ([record], mesh_bytes()), "gate": ([record], mesh_bytes())}
        original = b"".join(raw for _, raw in models.values())
        packed = join_blocks(models)
        self.assertEqual(split_blocks(packed), models)
        self.assertLess(len(base64.b64decode(packed["data"])), len(zlib.compress(original, 9)))
        with self.assertRaisesRegex(ValueError, "layout"):
            join_blocks({"bad": ([record], original[:-1])})

    def test_instances_need_whole_transforms(self):
        nail = ([0, 0, 0], [], [0])
        for transforms in ([], [1] * 11):
            with self.assertRaisesRegex(ValueError, "twelve"):
                encode_architecture({"gate": [{"material": "stone", "arrays": nail, "transforms": transforms}]})

    def test_octahedral_and_forsyth_preserve_geometry(self):
        for v in ((0, 1, 0), (0, -1, 0), (1, 0, 0), (-0.577, -0.577, -0.577)):
            u, w = encode_octahedral_normal(*v)
            self.assertTrue(-127 <= u <= 127 and -127 <= w <= 127)
        # Two shared triangles (a quad) in reverse order; verify triangles survive intact.
        verts = [0, 0, 0, 10, 0, 0, 10, 10, 0, 0, 10, 0]
        inds = [0, 2, 3, 0, 1, 2]
        light = [10, 20, 30, 40]
        norms = [0, 0, 0, 0, 0, 0, 0, 0]
        nv, ni, nl, nn = optimize_mesh(verts, inds, light, norms)
        self.assertEqual(len(ni), 6)
        self.assertEqual(len(nv), 12)
        self.assertEqual(len(nl), 4)
        self.assertEqual(len(nn), 8)
        def tri_set(v_arr, i_arr):
            return {
                frozenset((v_arr[idx * 3], v_arr[idx * 3 + 1], v_arr[idx * 3 + 2]) for idx in i_arr[k:k + 3])
                for k in range(0, len(i_arr), 3)
            }
        self.assertEqual(tri_set(nv, ni), tri_set(verts, inds))
        self.assertTrue(math.isfinite(sum(nv)))

class AtlasArchiveTests(unittest.TestCase):
    """Partial Blender builds must leave all other geometry and views untouched."""

    def test_scenery_retains_mesh_without_plates_after_partial_rebuild(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from tools.blender.atlas import exhibit_plates, read_archive, write_archive

        mesh = {"layout": [["whugate", []]], "data": "mesh"}
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "models.js"
            write_archive(path, {"whugate": {**mesh, "plates": {"whugate": "a", "whugate-name": "b"},
                                             "details": {"whugate-name": "题额"}}})
            self.assertEqual(read_archive(path)["whugate"], {**mesh, "plates": {}, "details": {}})
        plates = {"park_cranes": "a", "park_summer-reverse": "b", "chutian-phoenix": "c",
                  "chutian-plaque": "d", "park_stupa": "e"}
        self.assertEqual(exhibit_plates(plates), {"chutian-plaque": "d", "park_stupa": "e"})

    def test_update_one_model(self):
        from tools.blender.atlas import read_archive, write_archive
        from tempfile import TemporaryDirectory
        from pathlib import Path
        triangles = {"stone": ([0, 0, 0, 120, 0, 0, 0, 120, 0], [0, 1, 2], [57, 58, 59])}
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "models.js"
            entry = {**encode_architecture({"gude": triangles}),
                     "plates": {"gude": "a", "gude-crown": "b"}, "details": {"gude-crown": "九塔"}}
            other = {**encode_architecture({"hsbc": triangles}), "plates": {"hsbc": "c"}, "details": {}}
            write_archive(dest, {"hsbc": other})
            write_archive(dest, {"gude": entry})
            saved = read_archive(dest)
            self.assertEqual(saved["hsbc"], other)
            self.assertEqual(saved["gude"], entry)
            self.assertEqual(list(split_blocks(saved["gude"])), ["gude"])
            self.assertEqual(list(saved), ["gude", "hsbc"])
            # --keep-plates preserves all prior views while replacing the mesh.
            write_archive(dest, {"gude": {**entry, "plates": {}, "data": "new"}})
            self.assertEqual(read_archive(dest)["gude"], {**entry, "data": "new"})
            # Removing a detail drops its photo. A missing new view fails before writing.
            updated = {**entry, "plates": {"gude": "d"}, "details": {}}
            write_archive(dest, {"gude": updated})
            with self.assertRaises(ValueError):
                write_archive(dest, {"gude": {**entry, "plates": {}}})
            self.assertEqual(read_archive(dest), {"gude": updated, "hsbc": other})
