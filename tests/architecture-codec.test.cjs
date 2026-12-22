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

test('Chu Tiantai shares the stair and ridge phoenixes without increasing the original distant mesh budget', async () => {
  const source = readFileSync(join(root, 'src/architecture.gen.js'), 'utf8');
  const { chutian } = await unpack(compileFunction(source + '\nreturn PACKED_ARCHITECTURE;')());
  const birds = chutian.find(part => part.material === 'glaze' && part.transforms && !part.level);
  assert.ok(birds?.normals, 'the casting keeps its sculpted normals');
  assert.equal(birds.transforms.length, 3 * 12);
  const mounts = [0, 12, 24].map(offset => birds.transforms.slice(offset, offset + 12));
  const stairs = mounts.filter(m => m[10] < 2).sort((a, b) => a[9] - b[9]);
  assert.equal(stairs.length, 2);
  // Local -X points along the beak. Both birds face the stair axis.
  assert.ok(stairs[0][9] < 0 && stairs[0][0] < 0);
  assert.ok(stairs[1][9] > 0 && stairs[1][0] > 0);
  const finial = mounts.find(m => m[9] === 0 && m[10] > 30);
  assert.ok(finial, 'one finial on the ridge');
  // The unit-height bird sits above the entrance platform (local y = 3.68).
  const height = finial[4], building = finial[10] + height - 3.68;
  assert.ok(Math.abs(height / building - 1.2 / 35.26) < .001, 'finial scale follows the published heights');

  const uploaded = chutian.reduce((sum, part) => sum + part.indices.length / 3, 0);
  const distant = chutian.filter(part => part.level !== 'near').reduce((sum, part) =>
    sum + (part.transforms ? part.transforms.length / 12 : 1) * part.indices.length / 3, 0);
  // Before the remodel the entire 9,250-triangle landmark was visible at every distance.
  assert.ok(uploaded <= 9250, `uploaded ${uploaded}`);
  assert.ok(distant <= 9250, `distant ${distant}`);
});

test('Chu Tiantai has a recessed entrance, broad second-storey wings and a narrow crown', async () => {
  const source = readFileSync(join(root, 'src/architecture.gen.js'), 'utf8');
  const { chutian } = await unpack(compileFunction(source + '\nreturn PACKED_ARCHITECTURE;')());
  const roof = chutian.find(p => p.material === 'roofGold' && !p.transforms && !p.level);
  const [x, y, , step] = roof.frame;
  const spans = [0, 0, 0, 0];
  for (let i = 0; i < roof.vertices.length; i += 3) {
    const h = y + roof.vertices[i + 1] * step;
    const band = h < 13 ? 0 : h < 20 ? 1 : h < 29 ? 2 : 3;
    spans[band] = Math.max(spans[band], Math.abs(x + roof.vertices[i] * step));
  }
  // Broad ranges from frontal photographs allow for perspective and stylisation.
  const [porch, , middle, crown] = spans.map(n => n / spans[1]);
  assert.ok(porch > .45 && porch < .78 && middle > .48 && middle < .70, spans.join(', '));
  assert.ok(crown > .31 && crown < .42, spans.join(', '));
});
