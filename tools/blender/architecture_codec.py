"""Encode the web map's quantized building meshes using only the standard library."""

import base64
import json
import math
import struct
import zlib

# Detail levels: drawn at every distance, only close to the camera, or only from afar.
LODS = {None: 0, "near": 1, "far": 2}
FLAG_FRAME = 1
FLAG_NORMALS = 2


def encode_octahedral_normal(nx, ny, nz):
    """Encode a unit normal into signed 8-bit octahedral coordinates [-127, 127]."""
    inv_l1 = 1.0 / (abs(nx) + abs(ny) + abs(nz) + 1e-12)
    ox, oy = nx * inv_l1, ny * inv_l1
    if nz < 0.0:
        sx = 1.0 if ox >= 0.0 else -1.0
        sy = 1.0 if oy >= 0.0 else -1.0
        ox, oy = (1.0 - abs(oy)) * sx, (1.0 - abs(ox)) * sy
    return (
        max(-127, min(127, round(ox * 127.0))),
        max(-127, min(127, round(oy * 127.0))),
    )


def optimize_mesh(vertices, indices, light, normals=None):
    """Reorder triangles (Tom Forsyth vertex cache) and remap vertices in fetch order."""
    num_tris = len(indices) // 3
    num_verts = len(light)
    if num_tris <= 1 or num_verts == 0:
        return vertices, indices, light, normals

    cache_size = 32
    cache_decay_power = 1.5
    last_tri_score = 0.75
    valence_boost_scale = 2.0
    valence_boost_power = 0.5

    cache_score = [0.0] * cache_size
    for pos in range(cache_size):
        if pos < 3:
            cache_score[pos] = last_tri_score
        else:
            scaler = 1.0 / (cache_size - 3)
            cache_score[pos] = (1.0 - (pos - 3) * scaler) ** cache_decay_power

    adj_tris = [[] for _ in range(num_verts)]
    tris = [None] * num_tris
    for t in range(num_tris):
        tri = (indices[t * 3], indices[t * 3 + 1], indices[t * 3 + 2])
        tris[t] = tri
        for v in tri:
            adj_tris[v].append(t)

    remaining = [len(adj) for adj in adj_tris]
    cache_pos = [-1] * num_verts
    max_valence = max(remaining, default=0)
    valence_table = [0.0] + [valence_boost_scale * (k ** -valence_boost_power) for k in range(1, max_valence + 1)]
    vert_score = [valence_table[remaining[v]] if remaining[v] > 0 else -1.0 for v in range(num_verts)]

    emitted = [False] * num_tris
    tri_score = [vert_score[a] + vert_score[b] + vert_score[c] for a, b, c in tris]

    cache = []
    out_indices = []
    cursor = 0

    def update_vertex_score(v):
        rem = remaining[v]
        if rem == 0:
            vert_score[v] = -1.0
            return
        score = valence_table[rem]
        pos = cache_pos[v]
        if pos >= 0:
            score += cache_score[pos]
        vert_score[v] = score

    def find_next_tri():
        nonlocal cursor
        best_t = -1
        best_s = -1.0
        for v in cache:
            for t in adj_tris[v]:
                if not emitted[t] and tri_score[t] > best_s:
                    best_s = tri_score[t]
                    best_t = t
        if best_t >= 0:
            return best_t
        while cursor < num_tris and emitted[cursor]:
            cursor += 1
        return cursor if cursor < num_tris else -1

    while len(out_indices) < num_tris * 3:
        best_t = find_next_tri()
        if best_t < 0:
            break
        emitted[best_t] = True
        a, b, c = tris[best_t]
        out_indices.extend((a, b, c))

        for v in (a, b, c):
            remaining[v] -= 1
            if v in cache:
                cache.remove(v)
            cache.insert(0, v)

        if len(cache) > cache_size:
            evicted = cache[cache_size:]
            del cache[cache_size:]
            for v in evicted:
                cache_pos[v] = -1
                update_vertex_score(v)

        affected_tris = set()
        for pos, v in enumerate(cache):
            cache_pos[v] = pos
            old_score = vert_score[v]
            update_vertex_score(v)
            if vert_score[v] != old_score:
                for t in adj_tris[v]:
                    if not emitted[t]:
                        affected_tris.add(t)

        for v in (a, b, c):
            if cache_pos[v] < 0:
                update_vertex_score(v)
                for t in adj_tris[v]:
                    if not emitted[t]:
                        affected_tris.add(t)

        for t in affected_tris:
            ta, tb, tc = tris[t]
            tri_score[t] = vert_score[ta] + vert_score[tb] + vert_score[tc]

    # Vertex-fetch optimization: assign new indices in first-appearance order.
    remap = [-1] * num_verts
    order = []
    remapped_indices = [0] * len(out_indices)
    for k, old_v in enumerate(out_indices):
        new_v = remap[old_v]
        if new_v < 0:
            new_v = len(order)
            remap[old_v] = new_v
            order.append(old_v)
        remapped_indices[k] = new_v
    if len(order) < num_verts:
        for old_v in range(num_verts):
            if remap[old_v] < 0:
                remap[old_v] = len(order)
                order.append(old_v)

    new_vertices = []
    for old_v in order:
        base = old_v * 3
        new_vertices.extend((vertices[base], vertices[base + 1], vertices[base + 2]))
    new_light = [light[old_v] for old_v in order]
    if normals is not None:
        new_normals = []
        for old_v in order:
            base = old_v * 2
            new_normals.extend((normals[base], normals[base + 1]))
    else:
        new_normals = None
    return new_vertices, remapped_indices, new_light, new_normals


def _shuffle_words(values):
    words = struct.pack(f"<{len(values)}H", *values)
    return words[::2] + words[1::2]


def _encode_part(vertices, triangles, light, smooth=()):
    vertex_count = len(light)
    if len(vertices) != vertex_count * 3 or len(triangles) % 3 or len(smooth) % 2:
        raise ValueError("Invalid architecture array lengths")

    positions = []
    previous = [0, 0, 0]
    for i, value in enumerate(vertices):
        if not -32768 <= value <= 32767:
            raise ValueError(f"Coordinate {value} exceeds int16 range")
        axis = i % 3
        positions.append((value - previous[axis]) & 0xffff)
        previous[axis] = value

    indices = []
    highest = 0
    index_limit = min(vertex_count, 65536)
    for index in triangles:
        if not 0 <= index < index_limit:
            raise ValueError(f"Invalid uint16 triangle index {index}")
        indices.append((index - highest) & 0xffff)
        highest = max(highest, index)

    return [vertex_count, len(triangles), len(smooth)], (
        _shuffle_words(positions) + _shuffle_words(indices) + bytes(light)
        + struct.pack(f"<{len(smooth)}I", *smooth)
    )


def _parts(materials):
    """Accept {material: arrays} or a list of {material, arrays, lod?, transforms?, frame?, normals?}."""
    if hasattr(materials, "items"):
        return [{"material": key, "arrays": arrays} for key, arrays in materials.items()]
    return materials


def encode_architecture(models):
    """Encode an ordered mapping of models to their parts and quantized arrays."""
    layout, blocks = [], []
    for model, materials in models.items():
        records = []
        for part in _parts(materials):
            arrays = part["arrays"]
            vertex_count = len(arrays[2])
            counts, block = _encode_part(*arrays)
            transforms = part.get("transforms")
            lod = LODS[part.get("lod")]
            frame = part.get("frame")
            normals = part.get("normals")
            flags = 0

            if transforms is not None:
                if not transforms or len(transforms) % 12:
                    raise ValueError("Instance transforms need twelve floats per copy")
                block += struct.pack(f"<{len(transforms)}f", *transforms)

            if frame is not None:
                if len(frame) != 4 or not all(math.isfinite(v) for v in frame) or frame[3] <= 0:
                    raise ValueError("Quantization frame requires four finite floats (ox, oy, oz, scale > 0)")
                block += struct.pack("<4f", *frame)
                flags |= FLAG_FRAME

            if normals is not None:
                if len(normals) != vertex_count * 2:
                    raise ValueError("Octahedral normals require two int8 values per vertex")
                if normals:
                    packed_normals = struct.pack(f"{len(normals)}b", *normals)
                    block += packed_normals[::2] + packed_normals[1::2]
                flags |= FLAG_NORMALS

            copies = len(transforms) // 12 if transforms is not None else 0
            record = [part["material"], *counts, copies, lod, flags]
            while len(record) > 4 and record[-1] == 0:
                record.pop()
            records.append(record)
            blocks.append(block)
        layout.append([model, records])
    data = base64.b64encode(zlib.compress(b"".join(blocks), 9)).decode("ascii")
    return {"layout": layout, "data": data}


def block_size(record):
    """Byte length of one encoded part, from its layout record."""
    vertices, indices, smooth, *extra = record[1:]
    copies = extra[0] if extra else 0
    flags = extra[2] if len(extra) > 2 else 0
    return (
        vertices * (7 + (2 if flags & FLAG_NORMALS else 0))
        + indices * 2
        + smooth * 4
        + copies * 48
        + (16 if flags & FLAG_FRAME else 0)
    )


def split_blocks(packed):
    """Return {model: (layout records, raw bytes)} so unchanged models can be re-encoded as is."""
    raw = zlib.decompress(base64.b64decode(packed["data"]))
    offset, models = 0, {}
    for model, records in packed["layout"]:
        size = sum(block_size(record) for record in records)
        models[model] = (records, raw[offset:offset + size])
        offset += size
    if offset != len(raw):
        raise ValueError("Architecture layout does not match its data")
    return models


def join_blocks(models):
    """Pack {model: (layout records, raw bytes)} back into the generated layout and data."""
    layout = [[model, records] for model, (records, _) in models.items()]
    # Byte planes of positions, indices and light have different distributions.
    # End the DEFLATE block at their boundaries, retaining the 32 KiB dictionary
    # and a single zlib stream for the existing browser decoder. Pool tiny fields.
    stream = zlib.compressobj(9)
    pending, compressed = bytearray(), bytearray()
    for records, raw in models.values():
        offset = 0
        for record in records:
            _, vertices, indices, *_ = record
            n = vertices * 3
            tail = block_size(record) - 2 * (n + indices)
            for size in (n, n, indices, indices, tail):
                pending.extend(raw[offset:offset + size])
                offset += size
                if len(pending) >= 256:
                    compressed.extend(stream.compress(pending))
                    compressed.extend(stream.flush(zlib.Z_BLOCK))
                    pending.clear()
        if offset != len(raw):
            raise ValueError("Architecture layout does not match its data")
    compressed.extend(stream.compress(pending))
    compressed.extend(stream.flush())
    return {"layout": layout, "data": base64.b64encode(compressed).decode("ascii")}


def read_source(text):
    """Parse the layout and data of a generated src/architecture.gen.js."""
    start = text.index("layout: [") + len("layout: ")
    end = text.index("\n  ],", start) + len("\n  ]")
    layout = json.loads(text[start:end].replace(",\n  ]", "\n  ]"))
    data = text[text.index('data: "') + 7:]
    return {"layout": layout, "data": data[:data.index('"')]}


def architecture_source(models=None, packed=None):
    packed = packed or encode_architecture(models)
    lines = [
        "// Generated by tools/blender/build.py using architecture_codec.py.",
        "// Layout: [model, [[material, vertex count, index count, smooth word count, copies, level, flags], ...]].",
        "// Trailing zero fields beyond smooth word count are omitted. Level 1 = near, 2 = far.",
        "// Flags: 1 = local quantization frame (4 float32), 2 = octahedral int8 normals.",
        "// Data: base64 zlib-wrapped deflate of all material blocks in layout order.",
        "// Each block has int16 XYZ (origin + q * scale, or q / 128), uint16 triangle indices, uint8 sky visibility,",
        "// optional uint32 smooth ranges, optional float32x12 instance transforms, optional frame, and u/v int8 normals.",
        "const PACKED_ARCHITECTURE = {",
        "  layout: [",
    ]
    lines.extend("    " + json.dumps(model, separators=(",", ":")) + "," for model in packed["layout"])
    lines.extend(("  ],", f'  data: "{packed["data"]}"', "};"))
    return "\n".join(lines) + "\n"
