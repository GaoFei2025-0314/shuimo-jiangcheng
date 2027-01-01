const { test } = require('node:test');
const assert = require('node:assert/strict');
const { mkdtempSync, readFileSync, rmSync } = require('node:fs');
const { tmpdir } = require('node:os');
const { join } = require('node:path');
const { compileFunction } = require('node:vm');
const { gunzipSync } = require('node:zlib');
const THREE = require('three');
const { capture, walkViews, validate, writeCapture } = require('../tools/blender/capture-city.cjs');

const sites = compileFunction(readFileSync(join(__dirname, '../src/architecture-sites.js'), 'utf8') + '\nreturn ATLAS_SITES;')();
const legacy = ['tower', 'bridge', 'qc', 'tv', 'customs', 'chutian', 'watertower', 'yingwuzhou',
  'honglou', 'lake', 'hongshan', 'qintai', 'wuda', 'museum', 'guiyuan'];
const geometry = new THREE.BoxGeometry(1, 1, 1);
function mesh(materialKey) {
  const item = new THREE.Mesh(geometry);
  item.userData.materialKey = materialKey;
  return item;
}

function map(expanded) {
  const scene = new THREE.Scene();
  const water = new THREE.ShaderMaterial({ uniforms: { uBoats: { value: [] } } });
  scene.add(new THREE.Mesh(geometry, water));
  for (const key of legacy) {
    const root = new THREE.Group();
    root.userData = { modelKey: key, name: key };
    scene.add(root);
  }
  if (!expanded) return scene;
  for (const [key, site] of Object.entries(sites)) {
    const base = new THREE.Group();
    base.userData = { modelKey: key, name: site.title, atlasSite: true };
    base.scale.setScalar(site.scale);
    base.position.set(2, 3, 4);
    base.add(mesh('BankStone'));
    if (site.region === '桥梁') base.add(mesh('BankStone'));
    base.add(new THREE.Group().add(mesh('proxy'))); // The nested skyline model must stay out of the capture.
    scene.add(base);
  }
  const precincts = { gude: 1, wuhanstation: 1, chu: 1, whu: 3, transit: 2, hankou: 9, expo: 1, eastlake: 2, campus: 24 };
  for (const key of Object.keys(precincts).flatMap(key => Array(precincts[key]).fill(key))) {
    const ground = new THREE.Group();
    ground.name = key + ' ' + scene.children.length;
    ground.userData.atlasGround = key;
    ground.add(mesh(key === 'gude' ? 'PaperFoliage' : 'Path'));
    if (key === 'campus') {
      const plots = scene.userData.campuses ||= [];
      ground.name = key + ' ' + plots.length;
      plots.push(ground);
    } else scene.add(ground);
  }
  return scene;
}

// Run both callbacks exactly as a debug tab would receive them, without a browser.
function snapshot(scene) {
  const river = { s: [] };
  const dbg = { scene, campusGrounds: () => scene.userData.campuses, YZ: river, HAN: river, LAKES: [[[0, 0], [1, 0], [1, 1]]], vessels: [] };
  const city = compileFunction('return (' + capture + ')()', ['THREE', 'window'])(THREE, { __dbg: dbg });
  // Unrelated context required by the original capture format.
  for (const name of ['lane', 'arcade', 'wharf', 'apartment', 'highrise', 'slab_tower', 'terrace_tower']) city.lots[name] = [];
  for (const species of ['pine', 'redwood', 'broadleaf', 'willow', 'cherry'])
    city.vegetation[species] = { species, parts: { wood: {}, foliage: {} } };
  for (let i = 0; i < 3; i++) city.meshes.push({ material: 'Land', name: 'Riverbank' });
  city.meshes.push({ material: 'DistantRidge' });
  const park = ['park_cranes', 'park_paifang', 'park_pavilion', 'park_pavilion_north', 'park_stupa'];
  if (city.atlasGrounds) park.push('park_bell', 'park_spring', 'park_summer', 'park_autumn', 'park_winter', 'park_yuefei');
  city.parkAssets = park.map(key => ({ key, name: key, matrix: new THREE.Matrix4().toArray() }));
  city.greenway = [[0, 0], [1, 0]];
  city.atmosphere.push({});
  return city;
}

async function views() {
  const location = { hash: '' };
  const camera = new THREE.PerspectiveCamera(), controls = { target: new THREE.Vector3() };
  const select = { dispatchEvent() { location.hash = '#walk=' + this.value; camera.position.x++; } };
  return compileFunction('return (' + walkViews + ')()', ['window', 'document', 'location', 'requestAnimationFrame'])(
    { __dbg: { camera, controls } }, { getElementById: () => select }, location, fn => fn());
}

test('a legacy capture accepts the 15 independent landmarks only', () => {
  const city = snapshot(map(false));
  assert.equal(Object.keys(city.landmarks).length, 15);
  validate(city);
  city.landmarks.tiemen = city.landmarks.qc;
  delete city.landmarks.qc;
  assert.throws(() => validate(city), /missing \[qc\].*unexpected \[tiemen\]/);
});

test('distant houses keep a single placement per wall and roof pair even when culled', () => {
  const scene = map(false);
  const wall = new THREE.InstancedMesh(geometry, undefined, 2);
  const roof = new THREE.InstancedMesh(geometry.toNonIndexed(), undefined, 2);
  for (const [key, item] of [['wall', wall], ['roof', roof]]) {
    item.name = 'Massing / ' + key;
    item.userData.massingVariant = 'massing_0';
    item.userData.authoredMatrices = [1, 4].flatMap(x => new THREE.Matrix4().makeTranslation(x, 0, 2).toArray());
    item.position.x = 10;
    item.count = 1;
    scene.add(item);
  }
  const city = snapshot(scene);
  validate(city);
  const batch = city.massing.massing_0;
  assert.deepEqual(batch.matrices.map(m => m[12]), [11, 14]);
  assert.ok(batch.parts.wall.index);
  assert.equal(batch.parts.roof.index, null);
  batch.parts.roof.positions = '';
  assert.throws(() => validate(city), /massing/i);
  roof.userData.authoredMatrices[12] += 8;
  assert.throws(() => snapshot(scene), /massing/i);
  scene.remove(roof);
  assert.throws(() => validate(snapshot(scene)), /massing/i);
});

test('a shoulder with no raised faces does not become a strip of triangles', () => {
  const scene = map(false);
  for (const name of ['uncut hill', 'empty shoulder']) {
    const bank = mesh('Hills');
    bank.geometry = geometry.toNonIndexed();
    if (name === 'empty shoulder') bank.geometry.setIndex([]);
    bank.userData.landscapeSurface = { group: 'hills', name, material: 'Hills' };
    scene.add(bank);
  }
  const hills = snapshot(scene).meshes.filter(m => m.group === 'hills');
  assert.deepEqual(hills.map(m => m.name), ['uncut hill']);
  assert.equal(hills[0].index, null);
});

test('only the street ribbons are flagged for shadow-free crossings', () => {
  const scene = map(false);
  for (const [name, flags] of [['street', { districtPaving: true }], ['steps', {}]]) {
    const path = mesh('Path');
    path.userData.landscapeSurface = { group: 'Wuchang', name, material: 'Path', ...flags };
    scene.add(path);
  }
  const city = snapshot(scene);
  assert.deepEqual(city.meshes.filter(m => m.districtPaving).map(m => m.name), ['street']);
});

test('the microtopography layer neither substitutes for nor duplicates a riverbank', () => {
  const city = snapshot(map(false));
  city.meshes.push({ name: '三镇微地形台地', material: 'Land' });
  validate(city);
  city.meshes.splice(city.meshes.findIndex(m => m.name === 'Riverbank'), 1);
  assert.throws(() => validate(city), /Missing districts/);
});

test('capture rejects duplicate roots and unmarked support meshes before writing any data', () => {
  const scene = map(true);
  const root = scene.children.find(node => node.userData.modelKey === 'gude');
  const duplicate = root.clone();
  scene.add(duplicate);
  assert.throws(() => snapshot(scene), /Duplicate landmark: gude/);
  scene.remove(duplicate);
  delete root.children[0].userData.materialKey;
  assert.throws(() => snapshot(scene), /Missing context material/);
});

test('all atlas sites, bridge approaches and courtyards survive the gzip round trip', async t => {
  const city = snapshot(map(true));
  city.walkViews = await views();
  const dir = mkdtempSync(join(tmpdir(), 'city-capture-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const path = writeCapture(city, join(dir, 'capture.json.gz'));
  const data = readFileSync(path);
  const saved = JSON.parse(gunzipSync(data));
  validate(saved);
  const bridges = Object.values(sites).filter(site => site.region === '桥梁');
  assert.deepEqual(Object.keys(saved.landmarks).sort(), [...legacy, ...Object.keys(sites)].sort());
  assert.equal(saved.meshes.filter(item => item.atlasSite).length, Object.keys(sites).length + bridges.length);
  assert.deepEqual(saved.atlasGrounds, { gude: 1, wuhanstation: 1, chu: 1, whu: 3, transit: 2, hankou: 9, expo: 1, eastlake: 2, campus: 24 });
  assert.ok(!saved.meshes.some(item => item.material === 'proxy'));
  assert.ok(saved.meshes.find(item => item.atlasGround === 'gude').colors);
  assert.deepEqual(saved.meshes.find(item => item.atlasSite === 'wuhanstation').matrix, saved.landmarks.wuhanstation.matrix);
  assert.equal(saved.walkViews['wc-above'].eye[0], 6);

  delete city.landmarks.wuhanstation;
  assert.throws(() => writeCapture(city, path), /missing \[wuhanstation\]/);
  assert.deepEqual(readFileSync(path), data);
});

test('partial bridge, campus and walking captures cannot pass as a complete map', async () => {
  const city = snapshot(map(true));
  assert.throws(() => validate(city), /Walking views/);
  city.walkViews = await views();
  assert.throws(() => validate({ ...city, parkAssets: city.parkAssets.slice(0,-1) }), /park_yuefei/);
  const without = mesh => ({ ...city, meshes: city.meshes.filter(item => item !== mesh) });
  const bridge = city.meshes.find(item => item.atlasSite === 'second');
  assert.throws(() => validate(without(bridge)), /Incomplete foundation or approach: second/);
  const campus = without(city.meshes.find(item => item.atlasGround === 'whu'));
  assert.throws(() => validate(campus), /Incomplete grounds: whu/);
  campus.atlasGrounds = { ...city.atlasGrounds, whu: 2 };
  assert.throws(() => validate(campus), /Incomplete whu grounds/);
  for (const district of ['transit', 'hankou', 'eastlake', 'campus']) {
    const [a, b] = city.meshes.filter(item => item.atlasGround === district);
    // Two meshes under one name must not conceal an omitted station or courtyard.
    const merged = city.meshes.map(item => item === b ? { ...b, group: a.group } : item);
    assert.throws(() => validate({ ...city, meshes: merged }), new RegExp('Incomplete ' + district + ' grounds'));
  }
  city.landmarks.gude.matrix[3] = NaN;
  assert.throws(() => validate(city), /Invalid landmark transform: gude/);
});
