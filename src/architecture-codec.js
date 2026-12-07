  function decodeBase64(data) {
    if (typeof Uint8Array.fromBase64 === 'function') return Uint8Array.fromBase64(data);
    const binary = atob(data), bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
    return bytes;
  }

  async function unpackArchitecture({ layout, data }) {
    const blob = new Blob([decodeBase64(data)]);
    const buffer = await new Response(blob.stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();
    const bytes = new Uint8Array(buffer), view = new DataView(buffer);
    let offset = 0;
    function shuffledWords(Type, count) {
      const words = new Type(count), high = offset + count;
      for (let i = 0; i < count; i++) words[i] = bytes[offset + i] | (bytes[high + i] << 8);
      offset += count * 2;
      return words;
    }
    const levels = [undefined, 'near', 'far'];
    function unpackPart([material, vertexCount, indexCount, smoothCount, copies = 0, level = 0, flags = 0]) {
      // The typed arrays wrap the accumulated deltas at 16 bits.
      const vertices = shuffledWords(Int16Array, vertexCount * 3);
      for (let i = 3; i < vertices.length; i++) vertices[i] += vertices[i - 3];
      const indices = shuffledWords(Uint16Array, indexCount);
      let highest = 0;
      for (let i = 0; i < indices.length; i++) {
        indices[i] += highest;
        highest = Math.max(highest, indices[i]);
      }
      const light = bytes.slice(offset, offset + vertexCount);
      offset += vertexCount;
      const part = { material, vertices, indices, light };
      // Byte-sized fields leave smooth ranges, transforms and frame floats unaligned.
      if (smoothCount) {
        const smooth = part.smooth = new Uint32Array(smoothCount);
        for (let i = 0; i < smoothCount; i++) smooth[i] = view.getUint32(offset + i * 4, true);
        offset += smooth.byteLength;
      }
      if (copies) {
        const transforms = part.transforms = new Float32Array(copies * 12);
        for (let i = 0; i < transforms.length; i++) transforms[i] = view.getFloat32(offset + i * 4, true);
        offset += transforms.byteLength;
      }
      if (flags & 1) {
        const frame = part.frame = new Float32Array(4);
        for (let i = 0; i < 4; i++) frame[i] = view.getFloat32(offset + i * 4, true);
        offset += 16;
      }
      if (flags & 2) {
        const normals = part.normals = new Int8Array(vertexCount * 2);
        const uOffset = offset, vOffset = offset + vertexCount;
        for (let i = 0; i < vertexCount; i++) {
          normals[i * 2] = view.getInt8(uOffset + i);
          normals[i * 2 + 1] = view.getInt8(vOffset + i);
        }
        offset += vertexCount * 2;
      }
      if (level) part.level = levels[level];
      return part;
    }
    const models = Object.fromEntries(layout.map(([model, parts]) => [model, parts.map(unpackPart)]));
    if (offset !== bytes.length) throw new Error('Invalid architecture data length');
    return models;
  }
