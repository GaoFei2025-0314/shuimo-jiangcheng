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

test('Moshan keeps the paired phoenixes at the foot and only a small finial on the roof', async () => {
  const source = readFileSync(join(root, 'src/architecture.gen.js'), 'utf8');
  const { chutian, moshan_gate: gate } = await unpack(compileFunction(source + '\nreturn PACKED_ARCHITECTURE;')());
  const birds = gate.find(p => p.material === 'glaze' && !p.level);
  assert.ok(birds?.normals, 'the two castings keep their sculpted normals');
  assert.equal(birds.transforms.length, 2 * 12);
  const pair = [0, 12].map(offset => birds.transforms.slice(offset, offset + 12)).sort((a, b) => a[9] - b[9]);
  // Local -X points along the beak. The pedestals flank a 7.28-unit stair.
  for (const [i, m] of pair.entries()) {
    const sign = i ? 1 : -1;
    assert.ok(m[9] * sign > 3.64 && m[0] * sign > 0);
    assert.ok(m[10] > 0 && m[10] < 2);
  }
  const castings = chutian.filter(p => p.material === 'glaze');
  assert.equal(castings.length, 1);
  const [{ frame, vertices, transforms }] = castings;
  assert.equal(transforms, undefined, 'no extra pair at the summit');
  const ys = Array.from(vertices).filter((_, i) => i % 3 === 1).map(y => frame[1] + frame[3] * y);
  const top = Math.max(...ys), seat = Math.min(...ys);
  assert.ok(Math.abs(top - 3.68 - 35.26) < .07, 'height from entrance platform to finial');
  assert.ok(seat > 30 && Math.abs((top - seat) / (top - 3.68) - 1.2 / 35.26) < .001);

  const all = [...chutian, ...gate];
  const uploaded = all.reduce((sum, part) => sum + part.indices.length / 3, 0);
  const distant = all.filter(part => part.level !== 'near').reduce((sum, part) =>
    sum + (part.transforms ? part.transforms.length / 12 : 1) * part.indices.length / 3, 0);
  // The pre-remodel budget covers both parts of the site together.
  assert.ok(uploaded <= 9250, `uploaded ${uploaded}`);
  assert.ok(distant <= 9250, `distant ${distant}`);
});

test('Chu Tiantai frames a separate entrance below wide lateral galleries and paired eaves', async () => {
  const source = readFileSync(join(root, 'src/architecture.gen.js'), 'utf8');
  const { chutian } = await unpack(compileFunction(source + '\nreturn PACKED_ARCHITECTURE;')());
  const roof = chutian.find(p => p.material === 'chuTile' && !p.transforms && !p.level);
  const [x, y, , step] = roof.frame;
  // Elevation widths read from the long-lens front reference (510 px across the wings).
  // The porch is narrower than the second storey. The close pair of roofs sit above it.
  const bands = [[7, 15], [18, 23], [25, 28.4], [28.4, 32.2], [32.2, 37]];
  const points = [];
  for (let i = 0; i < roof.vertices.length; i += 3) {
    points.push([Math.abs(x + roof.vertices[i] * step), y + roof.vertices[i+1] * step,
      roof.frame[2] + roof.vertices[i+2] * step]);
  }
  const levels = bands.map(([a, b]) => points.filter(([, h]) => h >= a && h < b));
  const widths = levels.map(section => 2 * Math.max(...section.map(([u]) => u)));
  for (const [i, px] of [350, 510, 293, 284, 180].entries()) {
    assert.ok(Math.abs(widths[i] / widths[1] - px / 510) < .04, `roof widths: ${widths}`);
  }
  const front = section => Math.max(...section.map(p => p[2]));
  assert.ok(front(levels[0]) > front(levels[1]) + 3, 'porch projects beyond the upper hall');
  const wings = levels[1].filter(([u]) => u > widths[1] * .34);
  assert.ok(front(levels[1]) > front(wings) + 2, 'centre bay stands forward of the wings');
  const eave = section => Math.min(...section.map(p => p[1]));
  assert.ok(eave(levels[3]) - eave(levels[2]) < 2.8, 'middle roofs form a close pair');
  const treads = chutian.find(p => p.material === 'stone' && p.transforms && !p.level);
  assert.equal(treads.transforms.length / 12, 22, 'upper treads complete the 323-step hillside flight');
});
