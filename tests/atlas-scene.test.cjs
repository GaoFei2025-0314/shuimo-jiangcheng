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
    part('01-core', 'function attachHillFlow(', 'const groundContacts ='),
    read('architecture-sites'), read('architecture-atlas.gen'), read('architecture-codec'),
    read('architecture-geometry'),
    read('01-core').slice(read('01-core').indexOf('const dummy = new THREE.Object3D()')),
    'const M = new Proxy({}, { get: () => material }), architectureMaterials = M, inkMat = () => new THREE.ShaderMaterial(), vergeWash = () => material;',
    read('architecture-ink'),
    'const bridgeFinishes = {}, landmarkFinishes = {}, glassTowerFinishes = {}, specialFinishes = {};',
    'const scene = new THREE.Scene(), laneFoliage = new THREE.Texture(), app = { cleanups: [], fail(e) { throw Error(e); } };',
    'let sceneDirty = false;',
    read('03-terrain').split('  const FLOW_H')[0],
    part('03-terrain', '  const VEX =', '  // Restore Snake Hill'),
    part('03-terrain', '  const ridgeCampuses =', '  function cityEdgeTexture('),
    part('02-landmarks', 'function architectureParts(', '  /* ── 舟船'),
    part('04-scene', 'const pickables = []', '// 大桥轴线'),
    "const hongshan = place(new THREE.Group(), AT.hongshan, .74, 0, '洪山宝塔', 'hongshan');",
    part('04-planting', 'function seeded(', 'async function buildVegetation('),
    part('05-runtime', 'function orbit(', 'const wudaAt'),
    ...['gude', 'station', 'campus', 'chu', 'transit', 'hankou', 'expo', 'eastlake'].map(name => read('04-' + name + '-grounds')),
    read('04-atlas'),
    'return { ...buildAtlasSites(), distantRidgeMeshes, onLand, ATLAS_MODELS, ATLAS_SITES, atlasLayout, hongshan, app, scene };'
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
    } else if (key === 'zhiyinhao') {
      for (const u of [-60, -30, 0, 30, 60]) for (const v of [-11.23, 11.23]) {
        const p = base.localToWorld(new THREE.Vector3(u, 0, v));
        assert.ok(!onLand(p.x, p.z), 'the full length of the liner must clear the shore');
      }
      assert.ok(new THREE.Box3().setFromObject(base).min.y < 0, 'the hull crosses the waterline');
      const end = base.localToWorld(new THREE.Vector3(-54.1, 0, 32.6));
      assert.ok(onLand(end.x, end.z), 'the aft gangway has a dry landing');
    } else if (key === 'zhonghua') {
      for (const u of [-45, 0, 45]) for (const v of [-8, 8]) {
        const p = base.localToWorld(new THREE.Vector3(u, 0, v));
        assert.ok(!onLand(p.x, p.z), 'the pontoon must float free of the bank');
      }
      const end = base.localToWorld(new THREE.Vector3(-18, 0, 62));
      assert.ok(onLand(end.x, end.z), 'the covered pier needs a dry landing');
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
  // Look down at the track in the administration building's frame.
  const admin = sites.get('whuadmin').base, science = sites.get('whuscience').base;
  const north = admin.worldToLocal(science.localToWorld(new THREE.Vector3(0, 0, 42.08)));
  assert.ok(north.z > 103 && Math.abs(north.x) < 3, 'the science steps clear the far bend');
  scene.updateMatrixWorld(true);
  const campus = scene.children.filter(o => o.userData.atlasGround === 'whu');
  for (const [z, material] of [[42, 'firedBrick'], [72, 'BankGrass'], [101, 'firedBrick']]) {
    const from = admin.localToWorld(new THREE.Vector3(0, 32, z));
    const ray = new THREE.Raycaster(from, new THREE.Vector3(0, -1, 0));
    const hit = ray.intersectObjects(campus, true)[0];
    assert.equal(hit.object.userData.materialKey, material);
    assert.ok(onLand(hit.point.x, hit.point.z));
  }
  const halls = sites.get('whiec').base, conference = sites.get('whicc').base;
  const centre = halls.localToWorld(new THREE.Vector3(0, 0, -290));
  assert.ok(centre.distanceTo(conference.position) < 1e-5, 'the conference centre seats in the open end of the hall ring');
  assert.ok(halls.scale.equals(conference.scale));
  assert.ok(Math.abs(halls.quaternion.dot(conference.quaternion)) < 1e-6);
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

test('campus paths stay on land, stream with the building and export even outside the view', async () => {
  const { sites, focus, campusGrounds, onLand, scene, ATLAS_SITES } = mapSites();
  const plots = [...sites.values()].filter(s => s.createGrounds);
  assert.equal(plots.length, 24);
  assert.ok(plots.every(s => ATLAS_SITES[s.key].campus && !s.detail));
  // The water must reach the shore under the glazed link, between the two footings.
  const library = sites.get('wpu').base;
  const stone = library.children.filter(mesh => mesh.userData.materialKey === 'BankStone');
  const bearing = (x, z) => {
    const start = library.localToWorld(new THREE.Vector3(x, 1, z));
    const down = new THREE.Raycaster(start, new THREE.Vector3(0, -1, 0));
    return down.intersectObjects(stone).length > 0;
  };
  assert.ok(bearing(-4, 22) && bearing(35, 30), 'the reading room and east pier reach the ground');
  assert.ok(!bearing(35, 17) && !bearing(16, 27), 'no stone slab in the water courtyard');
  const active = plots.find(s => s.key === 'wids');
  await focus(active.key);
  const live = active.detail.children.find(o => o.userData.atlasGround === 'campus');
  assert.ok(live);
  const exported = campusGrounds();
  assert.equal(exported.length, plots.length);
  assert.equal(new Set(exported.map(o => o.name)).size, plots.length);
  assert.equal(scene.children.some(o => o.userData.atlasGround === 'campus'), false);
  const copy = exported.find(o => o.name === live.name);
  assert.notEqual(copy, live);
  assert.ok(copy.matrixWorld.elements.every((v, i) => Math.abs(v - live.matrixWorld.elements[i]) < 1e-6));

  for (const plot of exported) {
    assert.equal(plot.parent, null);
    assert.equal(plot.userData.atlasGround, 'campus');
    const materials = new Set();
    for (const mesh of plot.children) {
      const { geometry, userData } = mesh;
      const { position, vergeCover } = geometry.attributes;
      assert.ok(userData.materialKey && position.count && position.array.every(Number.isFinite), plot.name);
      materials.add(userData.materialKey);
      if (vergeCover) {
        assert.equal(vergeCover.count, position.count);
        assert.ok(vergeCover.array.every(v => v >= 0 && v <= 1));
        assert.ok(geometry.index.count && geometry.index.array.every(i => i < position.count));
      }
      const p = new THREE.Vector3();
      for (let i = 0; i < position.count; i++) {
        p.fromBufferAttribute(position, i).applyMatrix4(mesh.matrixWorld);
        assert.ok(onLand(p.x, p.z), plot.name);
      }
    }
    for (const material of ['PaperFoliage', 'BankGrass', 'Path']) assert.ok(materials.has(material), plot.name);
  }
  const disposed = new Set();
  for (const mesh of live.children) mesh.geometry.addEventListener('dispose', () => disposed.add(mesh));
  await focus('gude');
  assert.equal(disposed.size, live.children.length);
  assert.equal(active.detail, null);
  assert.equal(active.overview.parent, active.base);
});

test('the decorative ridges leave the whole orbit of each campus unobstructed', () => {
  const { sites, distantRidgeMeshes } = mapSites();
  assert.ok(distantRidgeMeshes.length);
  distantRidgeMeshes.forEach(ridge => ridge.updateMatrixWorld(true));
  const ray = new THREE.Raycaster();
  for (const site of sites.values()) {
    if (!site.createGrounds) continue;
    const { target } = site.view;
    for (let i = 0; i < 24; i++) {
      const angle = i * Math.PI / 12;
      const direction = new THREE.Vector3(Math.cos(angle), .28, Math.sin(angle)).normalize();
      const eye = target.clone().addScaledVector(direction, 124);
      ray.set(eye, direction.negate());
      ray.far = 124;
      assert.equal(ray.intersectObjects(distantRidgeMeshes).length, 0, site.key + ' at ' + i*15);
    }
  }
});
