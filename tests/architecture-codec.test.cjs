const { test } = require('node:test');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { compileFunction } = require('node:vm');
const THREE = require('three');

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

test('Jianghan Customs keeps its four-metre clocks above the entrance and its full flagpole height', async () => {
  const source = readFileSync(join(root, 'src/architecture.gen.js'), 'utf8');
  const { customs } = await unpack(compileFunction(source + '\nreturn PACKED_ARCHITECTURE;')());
  const geometry = readFileSync(join(root, 'src/architecture-geometry.js'), 'utf8');
  const { architectureGeometry, instancedPart, eachLandmarkCopy } = compileFunction(
    geometry + '\nreturn { architectureGeometry, instancedPart, eachLandmarkCopy };', ['THREE']
  )(THREE);
  const model = new THREE.Group();
  for (const part of customs) {
    const geo = architectureGeometry('customs', part);
    const mesh = part.transforms ? instancedPart(geo, undefined, part.transforms) : new THREE.Mesh(geo);
    mesh.name = part.material;
    model.add(mesh);
  }

  // Web coordinates are Y-up, with the entrance facing +Z. Include repeated dial geometry.
  const dials = Array.from({ length: 4 }, () => new THREE.Box3());
  const point = new THREE.Vector3();
  let tip = -Infinity, parapet = -Infinity;
  eachLandmarkCopy(model, (mesh, matrix) => {
    const positions = mesh.geometry.getAttribute('position');
    for (let i = 0; i < positions.count; i++) {
      const { x, y, z } = point.fromBufferAttribute(positions, i).applyMatrix4(matrix);
      tip = Math.max(tip, y);
      if (Math.abs(x) > 14) parapet = Math.max(parapet, y);
      if (mesh.name !== 'jhDial') continue;
      const side = Math.abs(x) > Math.abs(z - 6.6);
      dials[side ? (x > 0 ? 2 : 3) : (z > 6.6 ? 0 : 1)].expandByPoint(point);
    }
  });
  assert.ok(Math.abs(tip - 45.85) < .02, 'height including flagpole: ' + tip);
  assert.ok(Math.abs(parapet - 19.45) < .8, 'outer parapet height: ' + parapet);
  for (const [index, dial] of dials.entries()) {
    const size = dial.getSize(new THREE.Vector3()), centre = dial.getCenter(new THREE.Vector3());
    const side = index >= 2;
    assert.ok(Math.abs(size.y - 4) < .1 && Math.abs((side ? size.z : size.x) - 4) < .1, 'dial diameter ' + index);
    assert.ok(Math.abs(centre.y - 27.9) < .15, 'dial elevation ' + index);
    assert.ok(Math.abs(side ? centre.z - 6.6 : centre.x) < .3, 'dial alignment ' + index);
  }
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
