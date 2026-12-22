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

test('Yellow Crane Tower keeps five measured galleries, twelve tips per roof and a single crown', async () => {
  const source = readFileSync(join(root, 'src/architecture.gen.js'), 'utf8');
  const { tower } = await unpack(compileFunction(source + '\nreturn PACKED_ARCHITECTURE;')());
  // Compare both levels together with the preceding web model, counting linked copies.
  const triangles = tower.reduce((sum, p) =>
    sum + p.indices.length / 3 * (p.transforms ? p.transforms.length / 12 : 1), 0);
  assert.ok(triangles <= 79_048, 'tower instance budget exceeded: ' + triangles);
  const datum = 2.56, unit = .646;
  const points = [];
  for (const { frame: [x, y, z, step], vertices, material, transforms } of tower) {
    if (transforms) continue;
    for (let i = 0; i < vertices.length; i += 3) {
      const radius = Math.max(Math.abs(x + vertices[i] * step), Math.abs(z + vertices[i + 2] * step));
      points.push({ material, radius, height: (y + vertices[i + 1] * step - datum) / unit });
    }
  }
  const highest = points.reduce((h, p) => Math.max(h, p.height), 0);
  assert.ok(Math.abs(highest - 51.4) < .05, 'height to the top of the finial: ' + highest);
  // Floor widths exclude the overhanging roofs and the underlying site plinth.
  for (const [h, width] of [[0, 30], [12.3, 22], [19.4, 22], [26, 22], [32.6, 18]]) {
    const deck = points.filter(p => p.material === (h ? 'timber' : 'stone') && Math.abs(p.height - h) < .02);
    const span = 2 * Math.max(...deck.map(p => p.radius)) / unit;
    assert.ok(Math.abs(span - width) < .06, 'floor at ' + h + ' m measures ' + span);
  }
  const fish = tower.find(p => p.material === 'roofGold' && p.transforms?.length === 60 * 12);
  assert.ok(fish, 'each of the 60 eaves carries its own glazed end ornament');
  const levels = [0, 0, 0, 0, 0];
  for (let i = 10; i < fish.transforms.length; i += 12) {
    const height = (fish.transforms[i] - datum) / unit;
    levels[[12.3, 19.4, 26, 32.6, 46.4].findIndex(top => height < top)]++;
  }
  assert.deepEqual(levels, [12, 12, 12, 12, 12]);
});
