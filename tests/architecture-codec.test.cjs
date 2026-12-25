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

test('Qingchuan Pavilion keeps the measured first-floor column grid on the sloping river site', async () => {
  const source = readFileSync(join(root, 'src/architecture.gen.js'), 'utf8');
  const { qc } = await unpack(compileFunction(source + '\nreturn PACKED_ARCHITECTURE;')());
  // The quay is compressed along its depth axis. Check the actual proportions after placement.
  const metres = .66 * .85;
  const posts = qc.find(p => p.material === 'qcRed' && p.transforms?.length === 18 * 12
    && p.transforms[10] < 3);
  assert.ok(posts, 'five by four bays share eighteen perimeter columns');
  const axes = offset => new Set(Array.from({ length: 18 }, (_, i) =>
    Math.round(posts.transforms[i * 12 + offset] * (offset === 9 ? .85 : .60) / metres * 10)));
  for (const [axis, bays, span] of [[axes(9), 5, 20.8], [axes(11), 4, 16]]) {
    assert.equal(axis.size, bays + 1);
    assert.equal((Math.max(...axis) - Math.min(...axis)) / 10, span);
  }
  let highest = 0;
  for (const { frame: [, y, , step], vertices, transforms } of qc) {
    if (transforms) continue;
    for (let i = 1; i < vertices.length; i += 3) highest = Math.max(highest, y + step * vertices[i]);
  }
  const height = (highest - .76) * .92 / metres;
  assert.ok(Math.abs(height - 17.5) < .04, 'height above the stone terrace in metres: ' + height);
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
