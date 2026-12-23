// Measure the shipping models with the same decoder, axes and linked copies as the gallery.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { compileFunction } = require('node:vm');
const THREE = require('three');

const source = name => readFileSync(join(__dirname, '..', 'src', name + '.js'), 'utf8');
const unpack = compileFunction(source('architecture-codec') + '\nreturn unpackArchitecture')();
const models = unpack(compileFunction(source('architecture.gen') + '\nreturn PACKED_ARCHITECTURE')());
const { architectureGeometry, instancedPart, eachLandmarkCopy } = compileFunction(
  source('architecture-geometry') + '\nreturn { architectureGeometry, instancedPart, eachLandmarkCopy }', ['THREE']
)(THREE);

async function study(key) {
  const group = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide });
  for (const part of (await models)[key]) {
    if (part.level === 'far') continue;
    const geo = architectureGeometry(key, part);
    const obj = part.transforms ? instancedPart(geo, mat, part.transforms) : new THREE.Mesh(geo, mat);
    obj.name = part.material;
    group.add(obj);
  }
  group.updateMatrixWorld(true);
  const points = [];
  eachLandmarkCopy(group, (obj, matrix) => {
    const positions = obj.geometry.getAttribute('position');
    for (let i = 0; i < positions.count; i++) {
      const p = new THREE.Vector3().fromBufferAttribute(positions, i).applyMatrix4(matrix);
      points.push({ p, key: obj.name });
    }
  });
  function extent(filter = () => true) {
    const box = new THREE.Box3();
    for (const { p, key } of points) if (filter(p, key)) box.expandByPoint(p);
    assert.ok(!box.isEmpty(), 'empty section in ' + key);
    return box;
  }
  function first(origin, direction) {
    const ray = new THREE.Raycaster(new THREE.Vector3(...origin), new THREE.Vector3(...direction));
    return ray.intersectObject(group, true)[0]?.point;
  }
  return {
    extent, first,
    roof: (x, z) => first([x, 160, z], [0, -1, 0])?.y,
    front: (x, y) => first([x, y, 160], [0, 0, -1])?.z
  };
}

function near(actual, expected, tolerance) {
  assert.ok(Math.abs(actual - expected) <= tolerance, `expected ${expected} ± ${tolerance}, got ${actual}`);
}

test('Red Chamber keeps its two open courts, seven bays on each side and projecting portico', async () => {
  const { extent, roof, front } = await study('honglou');
  const walls = extent(p => p.y > 1.5 && p.y < 10).getSize(new THREE.Vector3());
  near(walls.x, 73, 1);
  near(walls.z, 42, 1);
  for (const sign of [-1, 1]) {
    assert.ok(roof(sign * 20, -9) < 1.4, 'open court');
    assert.ok(roof(sign * 30, -14) > 6, 'rear wing');
    for (const level of [3, 7.8]) {
      for (let bay = 0; bay < 7; bay++) {
        const u = 7.25 + bay * 3.04;
        assert.ok(front(sign * u, level) - front(sign * (u + 1.52), level) > 1.6, 'recessed arcade');
      }
    }
  }
  assert.ok(roof(0, -13) > 7 && front(1.68, 3) > 20.6);
  near(extent().max.y, 21.6, 1.4);
});
