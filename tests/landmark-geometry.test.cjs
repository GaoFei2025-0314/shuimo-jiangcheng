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
const { architectureGeometry, instancedPart, eachLandmarkCopy, placeTiemen } = compileFunction(
  source('architecture-geometry') + '\nreturn { architectureGeometry, instancedPart, eachLandmarkCopy, placeTiemen }', ['THREE']
)(THREE);

const atlas = compileFunction(source('architecture-atlas.gen') + '\nreturn ATLAS_MODELS')();

async function study(key, record = atlas[key]) {
  const group = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide });
  for (const part of (await (record ? unpack(record) : models))[key]) {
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

test('both Jingguang tracks keep standard gauge between the inner rail faces at both detail levels', async () => {
  // Sample the exposed ends of the rails, away from the truss and station buildings.
  for (const [key, top, end] of [['bridge_metric', 22.5355, 668], ['bridge', 7.835, 104]]) {
    const { extent } = await study(key);
    for (const track of [-2.05, 2.05]) {
      const head = (p, material) => material === 'ink' && Math.abs(p.y - top) < .005 &&
        Math.abs(p.z) > end && Math.abs(p.x - track) < .9;
      const left = extent((p, m) => head(p, m) && p.x < track);
      const right = extent((p, m) => head(p, m) && p.x > track);
      // The shipped geometry quantizes positions to roughly 8 mm.
      near(right.min.x - left.max.x, 1.435, .009);
    }
  }
});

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

test('Xingyin Pavilion has a through passage, three diminishing square roofs and a 6.8 m monument', async () => {
  const { extent, roof, first } = await study('lake');
  near(roof(0, 0) - .98, 22.5, .05);
  near(roof(0, 13.95) - .98, 6.8, .05);
  assert.equal(first([0, 3.4, 9], [0, 0, -1]), undefined, 'one can see through both doors');
  // Shoot from the inside. The first hit should be the beam, before the upturned eave.
  for (const [height, radius] of [[7.56, 6], [12.79, 4.89], [17.98, 3.64]]) {
    for (const x of [-.85 * radius, 0, .85 * radius]) {
      for (const dz of [-1, 1]) {
        const p = first([x, height + .15, 0], [0, 0, dz]);
        near(p?.z * dz, radius, .45);
      }
    }
  }
  for (const [low, high, width] of [[6.6, 9.9, 16.4], [12.3, 15.5, 14.3], [17.6, 22.6, 11.9]]) {
    // Measure the pale fascia, excluding the ends of the green ridge ornaments.
    const size = extent((p, k) => k === 'plaster' && p.y > low && p.y < high).getSize(new THREE.Vector3());
    near(size.x, width, .02);
    near(size.z, size.x, .04);
  }
});

test('Shengxiang Pagoda has a circular 5.68 m footing, separate enclosing rail, bell and 13 discs', async () => {
  const { extent, front, roof } = await study('park_stupa');
  near(roof(0, 0), 9.36, .01);
  const base = extent((p, k) => p.y < .12 && k === 'enamelWhite').getSize(new THREE.Vector3());
  near(base.x, 5.68, .025);
  near(base.z, 5.68, .025);
  assert.ok(front(0, .8) > 3.15, 'surrounding stone railing');
  assert.ok(front(0, 5.09) > front(0, 3.78) + .18, 'incurved bell');
  const samples = Array.from({ length: 261 }, (_, i) => front(0, 6.38 + i * .005));
  const lips = samples.filter((r, i) => r > samples[i - 1] && r >= samples[i + 1]);
  assert.equal(lips.length, 13);
});

test('San Chu gate has three clear spans, four shafts, a raised middle roof and relief on both faces', async () => {
  const { extent, first, roof } = await study('park_paifang');
  const through = x => first([x, 3, 5], [0, 0, -1]);
  for (const sign of [-1, 1]) {
    for (const x of [0, 2.2, 4.14, 6.83]) assert.equal(through(sign * x), undefined);
    for (const x of [3.08, 7.82]) assert.ok(through(sign * x), 'shaft ' + x);
    assert.ok(roof(0, 0) > roof(sign * 6.4, 0) + 1.64);
    const gold = extent((p, m) => m === 'plaqueGold' && sign * p.z > .58);
    assert.ok(gold.max.x - gold.min.x > 2.74 && gold.min.y > 6);
  }
  const box = extent().getSize(new THREE.Vector3());
  near(box.x / box.y, 1.84, .08);
});

test('the two west pavilions have open centres, eight perimeter posts, two skirts and separate names', async () => {
  for (const name of ['park_pavilion','park_pavilion_north']) {
    const { first, extent, roof } = await study(name);
    assert.equal(first([0, 2, 6], [0, 0, -1]), undefined);
    for (let i = 0; i < 8; i++) {
      const theta = i * Math.PI / 4;
      const spoke = a => first([0, 2, 0], [Math.sin(a), 0, Math.cos(a)]);
      assert.ok(spoke(theta + Math.PI / 8), 'corner column');
      assert.equal(spoke(theta), undefined, 'empty bay');
    }
    const gold = extent((p, m) => m === 'plaqueGold' && p.z > 3);
    assert.ok(gold.min.y >= 3.75 && gold.max.y < 5.25);
    near(roof(0, 0), 10.92, .02);
    assert.ok(roof(4.2, 0) < 6.5 && roof(3.1, 0) > 7.1);
  }
});

test('rays hit offset architectural copies without changing the bounds used for framing', () => {
  const geometry = new THREE.BoxGeometry(2, 1, 1);
  const copies = instancedPart(geometry, new THREE.MeshBasicMaterial(), new Float32Array([
    0, 0, -2, 0, 1, 0, 1, 0, 0, 12, 6, 2,
    1, 0, 0, 0, 1, 0, 0, 0, 1, 16, 8, 5
  ]));
  const bounds = geometry.boundingBox.clone(), sphere = geometry.boundingSphere.clone();
  const pick = (x, y) => new THREE.Raycaster(new THREE.Vector3(x, y, 12), new THREE.Vector3(0, 0, -1))
    .intersectObject(copies)[0];
  assert.equal(pick(12, 6)?.instanceId, 0);
  assert.equal(pick(16, 8)?.instanceId, 1);
  assert.equal(pick(14, 7), undefined);
  assert.ok(geometry.boundingBox.equals(bounds) && geometry.boundingSphere.equals(sphere));
});

test('Hongshan has seven stepped octagons, alternating recessed gates and a centred finial', async () => {
  const { extent, first } = await study('hongshan');
  const crown = extent(p => p.y > 46);
  near(crown.max.y - 2.21, 44.1, .04);
  near(crown.getCenter(new THREE.Vector3()).x, 0, .04);
  let last = Infinity;
  for (const [i, h] of [2.86, 9.61, 15.44, 21.03, 26.41, 31.52, 36.4].entries()) {
    function depth(angle, offset) {
      const d = new THREE.Vector3(Math.sin(angle), 0, Math.cos(angle));
      const p = d.clone().multiplyScalar(9).add(new THREE.Vector3(offset * d.z, h + 1.08, -offset * d.x));
      return first(p.toArray(), d.clone().negate().toArray()).dot(d);
    }
    const a = i % 2 * Math.PI / 4;
    const apothem = depth(a, .89);
    if (!i) near(apothem * 2, 11.26, .06);
    assert.ok(apothem < last && apothem - depth(a, 0) > .3, 'recess at tier ' + (i + 1));
    assert.ok(depth(a + Math.PI / 4, 0) > apothem - .22, 'alternating blind bay');
    last = apothem;
  }
});

test('Qintai has a straight lintel, a compact square terrace and a taller roof over the forward portico', async () => {
  const { roof, first, extent } = await study('qintai');
  // The gate has a rectangular opening with clipped corners and a higher central bay.
  for (const x of [-.59, .59]) {
    assert.ok(first([x, 2.48, 19], [0, 0, -1])?.z < 15, 'clear upper jambs');
  }
  assert.ok(roof(0, 17.14) > roof(3.15, 17.14) + 1.1);
  const deck = extent((p, m) => m === 'plaster' && Math.abs(p.x) < 3 && p.z > .4 && p.z < 7);
  const size = deck.getSize(new THREE.Vector3());
  near(size.x, 4.5, .07);
  near(size.z, 4.5, .07);
  assert.ok(roof(0, -4.25) > roof(4.2, -5.15) + 1.35, 'raised porch');
  assert.ok(roof(7.35, -10.55) > 8 && roof(10.22, -10.55) < 7.75, 'sloped hip below the gable');
  assert.ok(roof(0, -10.55) > 8, 'closed ridge');
});

test('Wuhan University has three walk-through portals, eight sunken courts and one common roof level', async () => {
  const { roof, first, extent } = await study('wuda');
  const size = extent(p => p.y >= 0).getSize(new THREE.Vector3());
  near(size.x * 4, 198.4, 1);
  assert.ok(size.x / size.y > 8 && size.x / size.y < 10, 'low linear dormitory silhouette');
  for (const x of [-12.65, 0, 12.65]) {
    for (const dx of [-.52, .52]) {
      const within = first([x + dx, 1.73, 7.15], [0, 0, -1]);
      assert.ok(within && within.z < 1, 'unblocked lower stair flight');
    }
    const stair = [7.04, 4.61, 2.29, -.02, -2.04, -4.11, -6.931].map(z =>
      first([x, z > 2.5 ? 2.2 : 4.7, z], [0, -1, 0])?.y);
    assert.ok(stair.every((y, i) => y >= 0 && (!i || y > stair[i - 1])), stair.join(' / '));
    near(stair.at(-1), 3.76, .06);
  }
  for (const x of [-18.975, -6.325, 6.325, 18.975]) {
    for (const z of [3.3, -.65, -5.02]) near(roof(x, z), 3.76, .05);
    near(roof(x, 1.53), .94, .08);
    near(roof(x, -2.78), 1.88, .08);
  }
});

test('Museum has three stacked roof tiers, paired wing halls and a clear stone forecourt', async () => {
  const { roof, extent } = await study('museum');
  near((extent().max.y - .22) * 3, 39.87, .054);
  for (const sign of [-1, 1]) {
    const side = x => roof(x * sign, .8);
    assert.ok(side(0) > side(10) && side(10) > side(12.7) && side(12.7) > side(15.5));
    assert.ok(roof(17.35 * sign, -6.3) > 8, 'attached roof behind main gallery');
    for (const z of [7.24, 20.82]) {
      const x = sign * 22;
      assert.ok(roof(x, z) > roof(x, 14.11) + 3, 'two distinct wing roofs');
      near(roof(x, z), roof(-x, z), .04);
    }
    assert.ok((roof(sign * 9, 16) ?? 0) < .55, 'open plaza');
  }
  const stairs = [12.71, 11, 9.4, 7.59].map(z => roof(0, z));
  assert.ok(stairs.every((y, i) => y > 0 && (!i || y > stairs[i - 1])));
});

test('Guiyuan separates the release pool, sutra pavilion and four open Arhat courts', async () => {
  const { roof, front, extent, first } = await study('guiyuan');
  // Facing the gate, the northern library is on the right. Half-scale on the map.
  const pavilion = extent(p => p.x > 8.22 && p.z < -1 && p.z > -12 && p.y > 1);
  near(pavilion.max.y, 10, .37);
  near(pavilion.getSize(new THREE.Vector3()).x, 15.39, .09);
  const library = [16.25, 18.9, 21.19].map(x => roof(x, -4.9));
  assert.ok(library[0] > library[1] && library[1] > library[2], 'stepped frontispiece');
  for (const x of [-16.26-3.54, -16.26+3.54]) {
    for (const z of [-6.2-3.54, -6.2+3.54]) assert.ok(roof(x,z) < 1, 'sky well');
    assert.ok(roof(x, -6.2) > 4, 'covered crossing');
  }
  near(roof(0, 16.5), .132, .014);
  for (const x of [-8.61, 8.61]) assert.ok(roof(x, 16.5) > 5, 'bell and drum towers');
  near(first([0, 1, 29.91], [0,-1,0])?.y, .17, .022);
  for (const x of [-3.28, 0, 3.28]) {
    assert.ok(front(x, 1) < 29, 'three open gates');
    assert.ok(first([x, 1, 31], [0,0,-1])?.z < 26);
  }
});

test('Tiemen keeps the three street passages, battered front, recessed wings and two roof tiers', async () => {
  const { first, front, roof, extent } = await study('tiemen');
  near(extent().max.y, 26, .04);
  near(extent().getSize(new THREE.Vector3()).x, 43.62, .12);
  for (const [x, height] of [[0, 10.46], [-15.56, 7.02], [15.56, 7.02]]) {
    near(first([x, 1, 0], [0, 1, 0])?.y, height, .035);
    for (const side of [-1,1]) {
      for (const level of [1.7, height-.4]) {
        assert.equal(first([x, level, 21*side], [0,0,-side]), undefined, x + ' is open');
      }
    }
  }
  for (const s of [-1,1]) {
    assert.ok(front(s * 9, 2) - front(s * 9, 12.2) > .61, 'sloping central wall');
    assert.ok(front(s * 9, 2) - front(s * 11.47, 2) > .91, 'projecting central block');
    near(roof(18.64*s, 0), 15, .05);
    assert.ok(roof(9.49*s, 0) < 22 && roof(9.49*s, 0) > 18, 'side roofs');
  }
  assert.ok(roof(0,0) >= 25.18);
});

test('the gallery pairs Tiemen with Qingchuan at one scale without changing the map passages', async () => {
  const pavilion = (await study('qc')).extent(), pass = (await study('tiemen')).extent();
  const quay = new THREE.Vector3(.85, .92, .60);
  pavilion.min.multiply(quay);
  pavilion.max.multiply(quay);
  const placed = placeTiemen(new THREE.Group());
  placed.updateMatrix();
  const shown = pass.clone().applyMatrix4(placed.matrix);
  near((shown.max.y - shown.min.y) / (pavilion.max.y - .76 * quay.y), 26 / 17.5, .005);
  near(shown.min.y, 0, .01);
  assert.ok(shown.min.x > pavilion.max.x, 'leave the east pavilion unobstructed');
  near(placed.scale.x, .66 * .85, 1e-6);
  near(placed.scale.x, placed.scale.y, 1e-6);
  near(placed.scale.x, placed.scale.z, 1e-6);
  const onMap = placeTiemen(new THREE.Group(), quay);
  assert.deepEqual(onMap.position.toArray(), [20, .028, 8]);
  for (const axis of ['x', 'y', 'z']) near(onMap.scale[axis] * quay[axis], .274, 1e-6);
});

test('the portable gallery follows the GLB package order and the original map starts at the tower', () => {
  const portable = readFileSync(join(__dirname, '..', 'tools/blender/study-gallery.js'), 'utf8');
  const sourceOrder = ['gude', 'bagong', 'tower', 'qc'];
  const load = compileFunction([
    source('architecture-sites'), source('05-overlays'), source('gallery'), 'return galleryKeys;'
  ].join('\n'), ['ATLAS_MODELS', 'LANDMARK_PLATES', 'window', 'location']);
  const context = {};
  const map = () => load(atlas, { tower: '', qc: '' }, context, { search: '?map' });
  assert.deepEqual(map().slice(0, 2), ['tower', 'qc']);
  compileFunction(portable, ['window', 'document'])(context, {
    querySelectorAll: () => sourceOrder.map(key => ({ id: 'glb-' + key }))
  });
  assert.deepEqual(map(), sourceOrder);
});

const universitySites = new Set([
  'cugmuseum', 'whut', 'zuel', 'hzau', 'hust', 'hifa', 'jhun', 'whcm',
  'hubu', 'ccnu', 'hbut', 'scuec', 'wpu', 'hbtcm', 'wsi', 'wtu',
  'wust', 'hue', 'hbue', 'wbu', 'whxy', 'wdu', 'wids', 'wit'
]);

function catalogue(context = {}) {
  return compileFunction([
    source('architecture-plates.gen'), source('architecture-sites'), source('05-overlays'),
    source('gallery'),
    'return { galleryKeys, atlasKeys, atlasView, plateTitles, studyTitles, campusKeys, gallerySelection, galleryLocation, plates: Object.keys(LANDMARK_PLATES) };'
  ].join('\n'), ['ATLAS_MODELS', 'window', 'location'])(atlas, context, { search: '?map' });
}

test('the campus sequence respects deep links on the web and in the single-file gallery', () => {
  const { campusKeys, galleryKeys, gallerySelection, galleryLocation } = catalogue();
  assert.deepEqual(new Set(campusKeys), new Set([
    ...universitySites, 'whugate', 'whuadmin', 'whulib', 'whuscience', 'wanlin', 'wuda'
  ]));
  assert.equal(campusKeys.length, 30);
  const studio = catalogue({ wuhanStudio: { order: [...galleryKeys].reverse() } });
  assert.deepEqual(studio.campusKeys, campusKeys);
  assert.equal(campusKeys[0], 'wuda');
  assert.equal(campusKeys.at(-1), 'wit');
  assert.equal(gallerySelection('', true).key, campusKeys[0]);
  assert.equal(gallerySelection('#missing', true).keys, campusKeys);
  assert.equal(gallerySelection('#whxy', false).keys, galleryKeys);
  assert.deepEqual(gallerySelection('#tower', true), { key: 'tower', keys: galleryKeys });
  for (const root of ['file:///offline/wuhan-models.html', 'https://example.org/?gallery']) {
    for (const key of campusKeys) {
      const next = new URL(galleryLocation(root, key, true));
      const selected = gallerySelection(next.hash, next.searchParams.has('campus'));
      assert.deepEqual(selected, { key, keys: campusKeys });
      if (root.startsWith('file:')) assert.equal(next.search, '');
      else assert.equal(next.search, '?gallery&campus');
      const all = new URL(galleryLocation(next.href, key, false));
      assert.deepEqual(gallerySelection(all.hash, all.searchParams.has('campus')), { key, keys: galleryKeys });
      assert.equal(all.search, new URL(root).search);
    }
  }
  assert.equal(galleryLocation('file:///local.html?gallery&campus', 'tower', false),
    'file:///local.html?gallery&campus#all/tower');
  assert.equal(gallerySelection('#all/tower', true).keys, galleryKeys);
});

test('every baked view is listed once under its exhibit, including the west courtyard', () => {
  const gallery = catalogue();
  const views = gallery.galleryKeys.flatMap(key => [key, ...Object.keys(gallery.plateTitles(key))]);
  assert.equal(gallery.atlasKeys.length, 111);
  assert.equal(gallery.galleryKeys.length, 124);
  assert.equal(gallery.atlasView('park_bell'), 'baiyun');
  assert.ok(gallery.plateTitles('park_winter')['park_winter-carving']);
  assert.equal(gallery.atlasView('moshan_gate'), 'chutian');
  assert.equal(gallery.atlasView('park_pavilion_north'), 'tower');
  assert.equal(gallery.atlasView('tiemen'), 'qc');
  assert.equal(gallery.studyTitles('tower')['park_cranes-base'], '龟蛇底座');
  assert.equal(gallery.studyTitles('baiyun')['park_summer-reverse'], '夏坊东面');
  assert.equal(Object.keys(gallery.studyTitles('tower')).length, 13);
  assert.equal(views.length, 408);
  for (const key of ['whugate', 'moshan_gate', 'park_paifang', 'park_cranes',
    'park_spring', 'park_summer', 'park_autumn', 'park_winter']) assert.ok(gallery.galleryKeys.includes(key), key);
  assert.deepEqual(Object.keys(gallery.studyTitles('chumarket')), [
    'chumarket-portal', 'chumarket-lane', 'chumarket-terrace', 'chumarket-shops', 'chumarket-lattice'
  ]);
  assert.deepEqual(views.sort(), gallery.plates.sort());
});

test('every added site is independently decodable with a location and complete set of studio plates', async () => {
  const sites = compileFunction(source('architecture-sites') + '\nreturn ATLAS_SITES')();
  assert.equal(Object.keys(sites).length, 96);
  assert.deepEqual(Object.keys(atlas).sort(), Object.keys(sites).sort());
  assert.equal(new Set(Object.values(sites).map(s => s.title)).size, 96);
  const riverside = new Set([
    'floodmonument', 'minsheng', 'corporateavenue', 'whiec', 'whicc',
    'sakurapagoda', 'changtian', 'zhonghua', 'zhiyinspan', 'changfeng'
  ]);
  const civic = new Set([
    'hblibrary', 'wanlin', 'whuscience', 'hankoupost', 'wuhantheatre',
    'hongshanhall', 'qingchuanhotel', 'zhiyinhao', 'yangtzeculture', 'shoujiang'
  ]);
  let size = 0, extra = 0, additions = 0, campus = 0;
  for (const [key, record] of Object.entries(atlas)) {
    const { point: [lon, lat], bearing, text } = sites[key];
    assert.ok(lon > 114 && lon < 114.5 && lat > 30.4 && lat < 30.7 && bearing >= 0 && bearing < 360, key);
    assert.ok(text.includes('。') && record.direction.every(Number.isFinite), key);
    assert.deepEqual(Object.keys(record.plates).sort(), [key, ...Object.keys(record.details)].sort(), key);
    assert.ok(Object.keys(record.details).length >= 2, key);
    for (const [view, data] of Object.entries(record.plates)) {
      const image = Buffer.from(data, 'base64');
      assert.equal(image.readUInt16BE(), 0xffd8, view);
      assert.equal(image.readUInt16BE(image.length - 2), 0xffd9, view);
    }
    const decoded = await unpack(record);
    assert.deepEqual(Object.keys(decoded), [key]);
    assert.ok(decoded[key].length > 1, key);
    for (const part of decoded[key]) {
      const g = architectureGeometry(key, part);
      const p = g.attributes.position;
      assert.ok(p.count > 0 && p.array.every(Number.isFinite), key);
      assert.ok(!g.index || g.index.array.every(i => i < p.count), key);
      assert.ok(!part.transforms || part.transforms.every(Number.isFinite), key);
    }
    if (riverside.has(key)) extra += record.data.length;
    else if (civic.has(key)) additions += record.data.length;
    else if (universitySites.has(key)) campus += record.data.length;
    else size += record.data.length;
  }
  assert.ok(campus < 465_000, 'compressed university buildings: ' + campus);
  assert.ok(additions < 180_000, 'compressed cultural landmarks: ' + additions);
  assert.ok(extra < 300_000, 'compressed riverside architecture: ' + extra);
  assert.ok(size < 1_600_000, 'compressed geometry alone, including base64: ' + size);
});

test('campus envelopes keep their measured or photographic scale and distinct roof profiles', async () => {
  const sizes = {
    cugmuseum: [91.7, 49.67, 39.21], whut: [134.91, 115.62, 59.4], zuel: [109.73, 120.9, 56.08],
    hzau: [201.09, 110.04, 26.63], hust: [234, 81.59, 37.99], hifa: [71.19, 37.37, 31.47],
    jhun: [86.81, 94.17, 46.05], whcm: [77.08, 50.07, 24.22], hubu: [108.28, 92.76, 49.81],
    ccnu: [98.65, 72.02, 25.87], hbut: [105.19, 99.18, 36.28], scuec: [172.16, 129.24, 85],
    wpu: [92.8, 116.19, 56.06], hbtcm: [116.86, 92.22, 47.29], wsi: [141.98, 86.59, 27.72],
    wtu: [74.63, 74.8, 26.83], wust: [95.42, 156.04, 36.15], hue: [116.99, 110.05, 40.48],
    hbue: [57.6, 45.6, 108], wbu: [111.92, 85.63, 19.8], whxy: [88.47, 94.32, 44.82],
    wdu: [76.54, 113.57, 28.95], wids: [61.1, 95.05, 61.34], wit: [103.97, 42.78, 40.7]
  };
  assert.deepEqual(new Set(Object.keys(sizes)), universitySites);
  for (const [key, [width, depth, height]] of Object.entries(sizes)) {
    const { extent, roof } = await study(key);
    const bounds = extent(), size = bounds.getSize(new THREE.Vector3());
    near(size.x, width, .06);
    near(size.z, depth, .06);
    near(bounds.max.y, height, .04);
    if (key === 'wbu') {
      near(roof(-18, 0), 19.41, .06);
      near(roof(34, 0), 10.11, .06);
      assert.ok(roof(34, 34) > 14, 'the roof turns around the open terrace');
    } else if (key === 'wids') {
      near(roof(-23.48, -22.28), 61.34, .06);
      near(roof(0, -3.72), 37.61, .06);
    } else if (key === 'whxy') {
      assert.ok(roof(0, -3) + 3 < roof(26, 3), 'the glazed atrium is below the perimeter ridge');
    } else if (key === 'wdu') {
      assert.ok(roof(0, 10.8) > roof(0, 39) && roof(0, 57) < 5, 'the shell ends before the portico');
    }
  }
});

test('the civic buildings retain their measured envelopes and the main entrance faces the square', async () => {
  for (const [key, width, depth, height] of [
    ['hblibrary', 194.2, 126.55, 41.4], ['wanlin', 69.02, 100.27, 28],
    ['whuscience', 130.06, 72.06, 23.59], ['hankoupost', 71.71, 60.37, 16.28],
    ['wuhantheatre', 60.52, 87.55, 25.66], ['hongshanhall', 103.91, 117.24, 35.57],
    ['qingchuanhotel', 103.38, 70.95, 86.6], ['yangtzeculture', 242, 174.91, 20.25],
    ['shoujiang', 34.32, 15.17, 7.86]
  ]) {
    const { extent } = await study(key);
    const bounds = extent(), size = bounds.getSize(new THREE.Vector3());
    near(size.x, width, .06);
    near(size.z, depth, .06);
    near(bounds.max.y, height, .04);
  }
  const { roof } = await study('whuscience');
  near(roof(0, 10), 23.59, .05);
  assert.ok(roof(0, 38) < 5);
});

test('Zhiyinhao retains its waterline, open promenade, two raked funnels and signal masts', async () => {
  const { extent, roof } = await study('zhiyinhao');
  const ship = extent(), size = ship.getSize(new THREE.Vector3());
  near(size.x, 120.18, .04);
  near(size.z, 22.45, .04);
  assert.ok(ship.min.y < -1.5);
  for (const x of [-36.31, -19.63]) near(roof(x, 0), 22.69, .05);
  near(roof(-44.21, 0), 23.61, .04);
  near(roof(32.74, 0), 20.2, .04);
  assert.ok(roof(-28, 0) > 14.6 && roof(-28, 0) < 15.1);
});

test('Gude keeps a square platform and the Chu entrance and street retain their scale', async () => {
  const temple = await study('gude');
  const body = temple.extent(p => p.z <= 17.51);
  near(body.max.y, 25, .04);
  near(body.max.x - body.min.x, 35, .04);
  near(body.max.z - body.min.z, 35, .04);
  const vane = temple.extent((p, material) => material === 'ink' && p.y > 23.2);
  near(vane.max.y, 25, .02);
  assert.ok(vane.max.y - vane.min.y > 1.44 && vane.max.x - vane.min.x > .8);
  assert.equal(atlas.gude.details['gude-vane'], '中塔 · 风向标与四瓣铁花');
  const gate = (await study('chugate')).extent();
  near(gate.max.y, 23.4, .05);
  near(gate.max.x - gate.min.x, 117.3, .2);
  const market = (await study('chumarket')).extent();
  near(market.max.z - market.min.z, 200, .05);
});

test('new river crossings keep their metre-scale tower spacing and complete decks', async () => {
  for (const [key, deck, height, towers] of [
    ['second', 1856, 124.02, [-200, 200]], ['erqi', 1732, 209, [-616, 0, 616]],
    ['yangsigang', 2630, 231.9, [-850, 850]], ['qingchuanbridge', 302.93, 79.93, []],
    ['jianghanbridge', 322.37, 30.91, []],
    ['baishazhou', 1078, 174.75, [-309, 309]], ['tianxingzhou', 1092, 188.5, [-252, 252]],
    ['gutian', 682, 76.63, [-126, 126]], ['yuehu', 500, 114.5, [-116, 116]],
    ['zhiyinspan', 566.2, 30.75, []], ['changfeng', 372, 53.25, []]
  ]) {
    const {extent} = await study(key);
    const all = extent(), road = extent((_, material) => material === 'deck');
    near(all.max.y, height, .08);
    near(road.max.z - road.min.z, deck, 1);
    for (const z of towers) {
      const top = extent(p => Math.abs(p.z - z) < 10 && p.y > .9 * height);
      near((top.max.z + top.min.z) / 2, z, 1);
    }
  }
});

test('the separate Yuehu decks clear the river and the two A pylons stand on opposite banks', async () => {
  const { extent, roof } = await study('yuehu');
  for (const side of [-1, 1]) {
    const deck = extent((p, material) => p.x * side > 0 && material === 'deck');
    near(deck.max.x - deck.min.x, 23.5, .04);
    near(deck.max.z - deck.min.z, 500, .08);
    near((deck.max.x + deck.min.x) / 2, 14.72 * side, .03);
    near(roof(14.72 * side, 0), 24.25, .06);
    const tower = extent(p => p.x * side > 0 && p.y > 100);
    near(tower.max.y, side > 0 ? 114.5 : 110.5, .05);
    near((tower.max.z + tower.min.z) / 2, -side * 116, .1);
  }
  assert.equal(roof(0, 0), undefined);
});

test('cable arrays preserve each stay plane and each pair of suspension rods', async () => {
  for (const [key, expected, planes] of [
    ['baishazhou', 192, 2], ['tianxingzhou', 192, 3], ['gutian', 244, 2], ['yuehu', 208, 4]
  ]) {
    const parts = (await unpack(atlas[key]))[key];
    const cables = parts.find(p => p.material === 'tvWhite' && p.transforms?.length === expected * 12);
    assert.ok(cables, key);
    const positions = new Set(), across = new Set();
    const mesh = instancedPart(architectureGeometry(key, cables), new THREE.MeshBasicMaterial(), cables.transforms);
    const matrix = new THREE.Matrix4(), position = new THREE.Vector3();
    for (let i = 0; i < mesh.count; i++) {
      mesh.getMatrixAt(i, matrix);
      position.setFromMatrixPosition(matrix);
      across.add(position.x.toFixed(1));
      positions.add([position.x, position.y, position.z].map(x => x.toFixed(2)).join(','));
    }
    assert.equal(positions.size, expected, key);
    assert.equal(across.size, planes, key);
  }
});

test('station clocks, theatre, paired sails and wheel preserve their independent heights', async () => {
  for (const [key, height] of [
    ['hankoustation', 47.6], ['wuchangstation', 46.86], ['whmuseum', 39.54],
    ['hanshow', 74.96], ['wuhancenter', 438], ['eastlakeeye', 55], ['hubeiart', 30.105]
  ]) near((await study(key)).extent().max.y, height, .06);
  const wheel = (await unpack(atlas.eastlakeeye)).eastlakeeye;
  // The rim shares its pink finish with the cabins. Only cabin pivots travel around the hub.
  const cabins = wheel.find(p => p.material === 'sakuraPink' && p.transforms?.[10] > 50);
  assert.equal(cabins.transforms.length, 28 * 12);
  const cabin = instancedPart(architectureGeometry('eastlakeeye', cabins),
    new THREE.MeshBasicMaterial(), cabins.transforms);
  const first = new THREE.Matrix4(), current = new THREE.Matrix4();
  cabin.getMatrixAt(0, first);
  for (let i = 0; i < cabin.count; i++) {
    cabin.getMatrixAt(i, current);
    near(Math.hypot(current.elements[12], current.elements[13] - 29.931), 24.95, .01);
    assert.deepEqual(current.elements.slice(0, 12), first.elements.slice(0, 12), 'gondolas stay plumb');
  }
});

test('the ridge exhibits decode independently and leave the gateway and bell openings clear', async () => {
  const variants = compileFunction(source('architecture-studies.gen') + '\nreturn STUDIO_MODELS')();
  const gates = ['park_spring', 'park_summer', 'park_autumn', 'park_winter'];
  const modelsOnRidge = ['park_bell', ...gates, 'park_yuefei'];
  let bytes = 0;
  for (const key of modelsOnRidge) {
    const record = variants[key];
    assert.ok(record && !(key in await models), key + ' must have one independent stream');
    bytes += Buffer.byteLength(JSON.stringify(record));
    assert.equal(Object.keys(record.details).length, 2);
    const { extent, front } = await study(key, record);
    const box = extent(), width = box.max.x - box.min.x;
    near(box.max.y, key === 'park_bell' ? 11.7 : 8, .01);
    if (gates.includes(key)) {
      near(width, 7, .01);
      for (const x of [-1, 0, 1]) assert.equal(front(x, 1.5), undefined);
      for (const x of [-2.1, 2.1]) assert.ok(front(x, 1.5) > 0, key + ' stone post');
    } else if (key === 'park_bell') {
      near(width, 13, .01);
      near(box.max.z - box.min.z, 13, .01);
      for (const x of [-4, 4]) assert.ok(front(x, 1.5) > 4);
      assert.equal(front(3, 1.5), undefined);
    } else {
      near(width, 24.82, .05);
      assert.ok(front(0, 1.5) - front(4, 1.5) > 11, 'the relief is behind the pedestal');
    }
  }
  assert.ok(bytes <= 180_000, 'keep the six independent streams compact');
});

test('the separate Yingwuzhou gallery mesh keeps both 850 m spans and the deck grade', async () => {
  const variants = compileFunction(source('architecture-studies.gen') + '\nreturn STUDIO_MODELS')();
  assert.equal(variants.yingwuzhou.shots.length, 3);
  const { extent } = await study('yingwuzhou', variants.yingwuzhou);
  const road = extent((p, material) => material === 'tvGlass');
  near(road.max.z - road.min.z, 2100, .1);
  near(road.max.y, 54.15, .06);
  for (const z of [-850, 0, 850]) {
    const name = extent((p, material) => material === 'enamelWhite' && Math.abs(p.z - z) < 4 && p.y > 120);
    near((name.min.z + name.max.z) / 2, z, .1);
    near((name.min.y + name.max.y) / 2, z ? 129.6 : 147.6, 1.1);
  }
  const { extent: map } = await study('yingwuzhou');
  assert.ok(map().max.z < 110, 'the map still meets its original approaches');
});

test('the stadium bowl stays open and the highest optical valley arch is on the southwest', async () => {
  const stadium = await study('whsports'), square = await study('opticsvalley');
  const crest = square.extent(p => p.y >= 39);
  assert.ok(crest.max.x < -30 && crest.min.z > 5);
  near(square.extent().max.y, 40, .3);
  assert.ok(square.roof(0, 0) < 1.2);
  near(stadium.extent().max.y, 54.681, .08);
  assert.ok(stadium.roof(0, 0) < 2);
  for (const d of [-1, 1]) {
    assert.ok(stadium.roof(0, d * 85) > 36);
    assert.ok(stadium.roof(d * 118, 0) > 22);
  }
});

test('the Han piers, pontoon, exhibition halls and waterfront towers retain their measured dimensions', async () => {
  const zhiyin = await study('zhiyinspan'), arch = await study('changfeng');
  for (const side of [-1, 1]) {
    const column = zhiyin.extent(p => Math.abs(p.z - side * 67.5) < 5 && p.y < 12);
    near((column.max.z + column.min.z) / 2, side * 67.5, .05);
    const spring = arch.extent(p => Math.abs(p.z - side * 125.5) < 9 && p.y < 2);
    near((spring.max.z + spring.min.z) / 2, side * 125.5, .05);
  }
  const blue = arch.extent((p, material) => material === 'archBlue' && Math.abs(p.z) < 2 && Math.abs(p.x) > 14.95 && p.y > 45);
  near(blue.max.y - blue.min.y, 4.5, .19);
  const ferry = await study('zhonghua');
  const hull = ferry.extent((p, material) => material === 'tvWhite' && p.y < .76);
  near(hull.max.x - hull.min.x, 90, .05);
  near(hull.max.z - hull.min.z, 16, .05);
  near(ferry.extent().max.y, 9.9, .05);
  for (const [key, height] of Object.entries({
    whiec: 51, whicc: 101, sakurapagoda: 31, floodmonument: 37, minsheng: 331.3, corporateavenue: 376
  })) near((await study(key)).extent().max.y, height, .05);
});
