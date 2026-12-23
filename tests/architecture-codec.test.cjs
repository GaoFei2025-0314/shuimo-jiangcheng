const { test } = require('node:test');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { compileFunction } = require('node:vm');

const root = join(__dirname, '..');
function encode(models) {
  return JSON.parse(execFileSync('python3', ['-B', '-c', [
    'import json, sys',
    'from tools.blender.architecture_codec import encode_architecture',
    'json.dump(encode_architecture(json.load(sys.stdin)), sys.stdout)'
  ].join('\n')], { cwd: root, input: JSON.stringify(models), encoding: 'utf8' }));
}
const unpack = compileFunction(`${readFileSync(join(root, 'src/architecture-codec.js'), 'utf8')}\nreturn unpackArchitecture;`)();
const typed = (material, [vertices, indices, light, smooth]) => ({
  material, vertices: new Int16Array(vertices), indices: new Uint16Array(indices), light: new Uint8Array(light),
  ...(smooth ? { smooth: new Uint32Array(smooth) } : {})
});

test('the browser decoder restores Python-encoded architecture arrays', async () => {
  const stone = [
    [32767, -32768, 1, -32768, 32767, 0, -32767, 32766, 256],
    [0, 2, 1, 1, 0, 2],
    [0, 128, 255],
    [0, 6]
  ];
  const plaster = [[-12, 34, 56, 78, 90, 12, 0, 33, -1], [0, 1, 2], [255, 255, 127]];
  const decoded = await unpack(encode({ gate: { stone, plaster }, tower: { plaster } }));
  assert.deepEqual(decoded, {
    gate: [typed('stone', stone), typed('plaster', plaster)],
    tower: [typed('plaster', plaster)]
  });
});

test('instanced prototypes keep their copies, detail level, frame and octahedral normals', async () => {
  // An odd vertex count leaves the float transforms unaligned after the sky visibility bytes.
  const nail = [[0, 0, 0, 128, 0, 0, 0, 128, 0], [0, 1, 2], [9, 99, 199]];
  const lip = [[0, 0, 0, 64, 0, 0, 0, 0, 64], [0, 2, 1], [1, 2, 3], [0, 3]];
  const turned = [0, 0, -1, 0, 1, 0, 1, 0, 0, 12.5, -3.25, 0.125];
  const scaled = [2, 0, 0, 0, 2, 0, 0, 0, 2, -40, 7, 1e-3];
  const frame = [1.5, -2.25, 4.0, 0.00025];
  const normals = [0, 0, 127, -64, -127, 64];
  const decoded = await unpack(encode({ bridge: [
    { material: 'bronze', arrays: nail, transforms: [...turned, ...scaled], lod: 'near', frame, normals },
    { material: 'bronze', arrays: lip, transforms: turned },
    { material: 'plaster', arrays: nail, lod: 'far' },
    { material: 'stone', arrays: nail }
  ] }));
  assert.deepEqual(decoded, {
    bridge: [
      {
        ...typed('bronze', nail),
        transforms: new Float32Array([...turned, ...scaled]),
        frame: new Float32Array(frame),
        normals: new Int8Array(normals),
        level: 'near'
      },
      { ...typed('bronze', lip), transforms: new Float32Array(turned) },
      { ...typed('plaster', nail), level: 'far' },
      typed('stone', nail)
    ]
  });
});

test('Python splits and rejoins the generated model blocks unchanged', () => {
  const out = execFileSync('python3', ['-B', '-c', [
    'from pathlib import Path',
    'from tools.blender import architecture_codec as codec',
    'packed = codec.read_source(Path("src/architecture.gen.js").read_text())',
    'models = codec.split_blocks(packed)',
    'again = codec.join_blocks(models)',
    'import zlib, base64',
    'raw = lambda p: zlib.decompress(base64.b64decode(p["data"]))',
    'assert again["layout"] == packed["layout"] and raw(again) == raw(packed)',
    'print(len(models))'
  ].join('\n')], { cwd: root, encoding: 'utf8' });
  // Landmarks, street house types and the Yellow Crane Tower park assets.
  assert.ok(Number(out) > 15);
});

test('Guishan keeps its circular podium and exposed mast at the correct scale', async () => {
  const source = readFileSync(join(root, 'src/architecture.gen.js'), 'utf8');
  const { tv } = await unpack(compileFunction(source + '\nreturn PACKED_ARCHITECTURE;')());
  const points = [];
  for (const { frame: [x, y, z, step] = [0, 0, 0, 1/128], vertices, transforms } of tv) {
    if (transforms) continue; // Repeated fixtures are not part of the structural profile.
    for (let i = 0; i < vertices.length; i += 3) {
      const r = Math.hypot(x + vertices[i] * step, z + vertices[i+2] * step);
      points.push({ r, h: y + vertices[i+1] * step });
    }
  }
  const tip = Math.max(...points.map(p => p.h));
  assert.ok(Math.abs(tip - 221.2) < .02, 'summit to antenna tip, metres: ' + tip);
  const ring = (h, r) => {
    const edge = points.filter(p => Math.abs(p.h - h) < .02 && Math.abs(p.r - r) < .025);
    assert.ok(edge.length >= 20, 'missing circular edge at ' + h);
    return Math.max(...edge.map(p => p.h));
  };
  assert.ok(Math.abs(tip - ring(183, 2.15) - 38.2) < .05);
  ring(21.9, 13.08);
  ring(111.5, 8.86);
  const radius = (a, b) => {
    const section = points.filter(p => p.h >= a && p.h <= b);
    assert.ok(section.length > 0, 'empty section at ' + a);
    return Math.max(...section.map(p => p.r));
  };
  assert.ok(radius(110, 121) > 8.5 && radius(110, 121) < 10);
  assert.ok(radius(12, 22) > 12 && radius(12, 22) < radius(4, 10));
  assert.ok(radius(25, 60) > radius(70, 100));
});
