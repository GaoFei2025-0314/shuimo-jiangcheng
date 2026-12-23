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

test('Hankou Water Tower keeps its proportions and one raised stair tower at the front', async () => {
  const source = readFileSync(join(root, 'src/architecture.gen.js'), 'utf8');
  const { watertower } = await unpack(compileFunction(source + '\nreturn PACKED_ARCHITECTURE;')());
  const geometry = readFileSync(join(root, 'src/architecture-geometry.js'), 'utf8');
  const { architectureGeometry, instancedPart, eachLandmarkCopy } = compileFunction(
    geometry + '\nreturn { architectureGeometry, instancedPart, eachLandmarkCopy };', ['THREE']
  )(THREE);
  const model = new THREE.Group();
  for (const part of watertower) {
    if (part.level === 'far') continue;
    const geo = architectureGeometry('watertower', part);
    model.add(part.transforms ? instancedPart(geo, undefined, part.transforms) : new THREE.Mesh(geo));
  }

  // Y is up and +Z faces the entrance. Measure the rear half clear of the projecting stair.
  const stair = new THREE.Box3(), point = new THREE.Vector3();
  // Seven windowed faces with two lights on each of the five brick levels.
  const panes = watertower.find(p => p.material === 'wtGlass' && p.transforms?.length === 7 * 2 * 5 * 12);
  assert.ok(panes, 'missing paired windows');
  const paneSize = new THREE.Box3().setFromBufferAttribute(
    architectureGeometry('watertower', panes).getAttribute('position')
  ).getSize(new THREE.Vector3());
  // The pane tucks a centimetre into each jamb.
  assert.ok(Math.abs(paneSize.x - 1.18) < .03 && Math.abs(paneSize.y - 2.44) < .03, 'pane: ' + paneSize.toArray());
  let tip = -Infinity, parapet = -Infinity, radius = 0, flatFace = -Infinity;
  eachLandmarkCopy(model, (mesh, matrix) => {
    const positions = mesh.geometry.getAttribute('position');
    for (let i = 0; i < positions.count; i++) {
      const { x, y, z } = point.fromBufferAttribute(positions, i).applyMatrix4(matrix);
      tip = Math.max(tip, y);
      if (z < 0) {
        parapet = Math.max(parapet, y);
        if (y > 5) radius = Math.max(radius, Math.hypot(x, z));
      }
      // The face behind the stair is flat. An octagon rotated by half a bay shows
      // another window pair on each side when viewed head on.
      if (y > 6 && y < 33 && z < 0) flatFace = Math.max(flatFace, -z);
      if (y > 37.5) stair.expandByPoint(point);
    }
  });
  assert.ok(Math.abs(tip - 41.32) < .03, 'overall height: ' + tip);
  assert.ok(Math.abs(parapet - 36) < 1, 'parapet height: ' + parapet);
  assert.ok(Math.abs(2 * radius - 22.4) < 1, 'diameter including cornice: ' + 2 * radius);
  const apothem = 8.2 / (2 * Math.tan(Math.PI / 8));
  assert.ok(Math.abs(flatFace - apothem) < .45, 'rear wall including trim: ' + flatFace);
  const size = stair.getSize(new THREE.Vector3()), centre = stair.getCenter(new THREE.Vector3());
  assert.ok(Math.abs(size.x - 4) < 1 && Math.abs(size.z - 4) < 1, 'stair footprint: ' + size.toArray());
  assert.ok(Math.abs(centre.x) < .5 && Math.abs(centre.z - apothem - 1.82) < .3, 'stair location: ' + centre.toArray());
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
