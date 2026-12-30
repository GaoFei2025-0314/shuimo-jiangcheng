// Run the same site placements, terrain, geometry and on-demand loading as the map, without WebGL.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { compileFunction } = require('node:vm');
const THREE = require('three');

const read = name => readFileSync(join(__dirname, '../src', name + '.js'), 'utf8');
function part(name, start, end) {
  const file = read(name);
  const i = file.indexOf(start), j = file.indexOf(end, i);
  assert.ok(i !== -1 && j > i, name + ' / ' + start);
  return file.slice(i, j);
}

function mapSites() {
  const library = readFileSync(require.resolve('three/examples/js/utils/BufferGeometryUtils.js'), 'utf8');
  const BGU = compileFunction(library + '\nreturn THREE.BufferGeometryUtils', ['THREE'])({ ...THREE });
  const material = new THREE.MeshBasicMaterial();
  const source = [
    read('geodata.gen'), read('01-core').split('  const stage =')[0],
    read('architecture-sites'), read('architecture-atlas.gen'), read('architecture-codec'),
    read('architecture-geometry'),
    part('01-core', 'const dummy = new THREE.Object3D()', 'let seed = 7;'),
    'const M = new Proxy({}, { get: () => material }), architectureMaterials = M, inkMat = () => material;',
    'const bridgeFinishes = {}, landmarkFinishes = {}, glassTowerFinishes = {};',
    'const scene = new THREE.Scene(), laneFoliage = new THREE.Texture(), app = { cleanups: [], fail(e) { throw Error(e); } };',
    'let sceneDirty = false;',
    read('03-terrain').split('  const FLOW_H')[0],
    part('03-terrain', '  const VEX =', '  // Restore Snake Hill'),
    part('02-landmarks', 'function architectureParts(', '  /* ── 舟船'),
    part('04-scene', 'const pickables = []', '// 大桥轴线'),
    "const hongshan = place(new THREE.Group(), AT.hongshan, .74, 0, '洪山宝塔', 'hongshan');",
    part('04-planting', 'function seeded(', 'async function buildVegetation('),
    part('05-runtime', 'function orbit(', 'const wudaAt'),
    ...['gude', 'station', 'campus', 'chu', 'transit', 'hankou'].map(name => read('04-' + name + '-grounds')),
    read('04-atlas'),
    'return { ...buildAtlasSites(), onLand, ATLAS_MODELS, ATLAS_SITES, atlasLayout, hongshan, app, scene };'
  ].join('\n');
  return compileFunction(source, ['THREE', 'material'])({ ...THREE, BufferGeometryUtils: BGU }, material);
}

test('the city gives every exhibit a grounded, navigable location and releases superseded detail', async () => {
  const { sites, spans, focus, onLand, ATLAS_MODELS, ATLAS_SITES, atlasLayout, hongshan, app, scene } = mapSites();
  assert.equal(sites.size, Object.keys(ATLAS_SITES).length);
  assert.equal(spans.length, Object.values(ATLAS_MODELS).filter(model => model.shots).length);
  let span = 0;
  for (const { key, x, z } of atlasLayout) {
    const { base, view, slices, radius } = sites.get(key);
    assert.ok(view.pos.toArray().concat(view.target.toArray(), radius).every(Number.isFinite), key);
    assert.ok(radius > 0 && slices.every(box => !box.isEmpty()), key);
    assert.equal(base.userData.modelKey, key);
    const { shots, court } = ATLAS_MODELS[key];
    if (shots) {
      const ends = spans[span++];
      assert.equal(ends.length, 2);
      for (const p of ends) assert.ok(onLand(p.x, p.z), key + ' approach stops in the water');
    } else if (court) {
      const seat = hongshan.localToWorld(new THREE.Vector3().fromArray(court));
      assert.ok(seat.distanceTo(base.position) < 1e-6 && base.scale.x === hongshan.scale.x * court[3]);
    } else {
      for (let i = 0; i <= 8; i++) for (let j = 0; j <= 8; j++) {
        const p = base.localToWorld(new THREE.Vector3(THREE.MathUtils.lerp(...x, i / 8), 0, THREE.MathUtils.lerp(...z, j / 8)));
        assert.ok(onLand(p.x, p.z), key + ' intersects water at ' + [p.x, p.z]);
      }
    }
  }
  for (const root of scene.children.filter(o => o.userData.atlasSite || o.userData.atlasGround)) {
    root.traverse(node => {
      if (node.isMesh) assert.ok(node.geometry.attributes.position.array.every(Number.isFinite), root.name);
    });
  }
  const temple = sites.get('gude'), bridge = sites.get('erqi');
  const first = focus(temple.key);
  await Promise.all([first, focus(bridge.key)]);
  assert.equal(temple.detail, null);
  assert.equal(temple.overview.parent, temple.base);
  assert.equal(bridge.detail.parent, bridge.base);
  let disposed = false;
  bridge.detail.children[0].geometry.addEventListener('dispose', () => { disposed = true; });
  await focus(temple.key);
  assert.ok(disposed);
  assert.equal(bridge.detail, null);
  assert.equal(bridge.overview.parent, bridge.base);
  assert.equal(temple.detail.parent, temple.base);
  for (const fn of app.cleanups) fn();
  assert.equal(temple.detail, null);
});
