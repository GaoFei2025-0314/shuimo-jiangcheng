const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { compileFunction } = require('node:vm');
const THREE = require('three');

const srcDir = join(__dirname, '../src');
const readSrc = name => readFileSync(join(srcDir, name), 'utf8');

function extractSeasonU() {
  const core = readSrc('01-core.js');
  const match = core.match(/const seasonU = \{[\s\S]*?\n  \};/);
  assert.ok(match, 'seasonU declaration exists in src/01-core.js');
  return compileFunction(`${match[0]}\nreturn seasonU;`)();
}

function loadSeasonsModule(overrides = {}) {
  const seasonU = overrides.seasonU ?? extractSeasonU();
  const app = overrides.app ?? { cleanups: [] };
  const farHills = overrides.farHills ?? { setSeason() {} };
  const gsap = overrides.gsap;
  const source = [
    readSrc('05-seasons.js'),
    'return { SEASON_KEYS, SEASONS, parseMapHash, formatMapHash, createSeasonController };'
  ].join('\n');
  const mod = compileFunction(source, ['seasonU', 'app', 'farHills', 'gsap'])(seasonU, app, farHills, gsap);
  return { ...mod, seasonU, app, farHills };
}

test('SEASONS exposes all five frozen scroll presets and plain strictly matches seasonU defaults', () => {
  const { SEASON_KEYS, SEASONS, seasonU } = loadSeasonsModule();
  assert.deepEqual(SEASON_KEYS, ['plain', 'spring', 'rain', 'autumn', 'snow']);
  assert.ok(Object.isFrozen(SEASON_KEYS));
  assert.ok(Object.isFrozen(SEASONS));

  const expectedMeta = {
    plain: { short: '平居', mark: '平', name: '平居浅绛' },
    spring: { short: '春樱', mark: '樱', name: '春樱淡绛' },
    rain: { short: '烟雨', mark: '雨', name: '烟雨空濛' },
    autumn: { short: '秋林', mark: '林', name: '秋林霜叶' },
    snow: { short: '暮雪', mark: '雪', name: '暮雪留白' }
  };
  const numericFields = ['snow', 'snowLine', 'rain', 'flakes', 'waterInk', 'spring', 'autumn', 'fogGain', 'sunOpacity'];
  const farHillFields = ['washScale', 'ochre', 'ridgeBlank', 'cloudGain'];

  for (const key of SEASON_KEYS) {
    const preset = SEASONS[key];
    assert.ok(preset && Object.isFrozen(preset), `${key} preset is frozen`);
    assert.ok(Object.isFrozen(preset.farHills), `${key}.farHills is frozen`);
    assert.equal(preset.key, key);
    assert.equal(preset.short, expectedMeta[key].short);
    assert.equal(preset.mark, expectedMeta[key].mark);
    assert.equal(preset.name, expectedMeta[key].name);
    for (const field of numericFields) assert.equal(typeof preset[field], 'number', `${key}.${field}`);
    for (const field of farHillFields) assert.equal(typeof preset.farHills[field], 'number', `${key}.farHills.${field}`);
  }

  assert.equal(SEASONS.plain.snow, seasonU.uSnow.value);
  assert.equal(SEASONS.plain.snowLine, seasonU.uSnowLine.value);
  assert.equal(SEASONS.plain.rain, seasonU.uRain.value);
  assert.equal(SEASONS.plain.flakes, seasonU.uFlakes.value);
  assert.equal(SEASONS.plain.waterInk, seasonU.uWaterInk.value);
  assert.equal(SEASONS.plain.spring, seasonU.uSpring.value);
  assert.equal(SEASONS.plain.autumn, seasonU.uAutumn.value);
  assert.equal(SEASONS.plain.fogGain, seasonU.uFogGain.value);
  assert.equal(SEASONS.plain.sunOpacity, seasonU.uSunOpacity.value);
  assert.deepEqual(SEASONS.plain.farHills, { washScale: 1, ochre: 0, ridgeBlank: 0, cloudGain: 1 });
});

test('parseMapHash and formatMapHash normalize URLs, omit defaults, and block prototype keys', () => {
  const { parseMapHash, formatMapHash } = loadSeasonsModule();
  const validViews = { core: true, tower: true, wuda: true, qintai: true };
  const validWalks = { 'hy-in': true, 'wuda-arch': true, 'qintai-lake': true };

  assert.equal(formatMapHash({ view: 'core', season: 'plain' }), '');
  assert.equal(formatMapHash({ view: 'tower', season: 'plain' }), '#view=tower');
  assert.equal(formatMapHash({ walk: 'hy-in', season: 'plain' }), '#walk=hy-in');
  assert.equal(formatMapHash({ view: 'wuda', season: 'spring' }), '#view=wuda&season=spring');
  assert.equal(formatMapHash({ walk: 'wuda-arch', view: 'tower', season: 'snow' }), '#walk=wuda-arch&season=snow');
  assert.equal(formatMapHash({ view: 'core', season: '__proto__' }), '');
  assert.equal(formatMapHash({ view: 'core', season: 'plain', base: 'pedestal' }), '#base=pedestal');
  assert.equal(formatMapHash({ view: 'home', season: 'autumn', base: 'pedestal' }), '#view=home&season=autumn&base=pedestal');
  assert.equal(formatMapHash({ base: 'scroll' }), '');
  assert.equal(formatMapHash({ base: '__proto__' }), '');

  assert.deepEqual(parseMapHash('', validViews, validWalks), {
    view: null, walk: null, season: 'plain', base: 'scroll', canonical: '', dirty: false
  });
  assert.deepEqual(parseMapHash('#', validViews, validWalks), {
    view: null, walk: null, season: 'plain', base: 'scroll', canonical: '', dirty: false
  });
  assert.deepEqual(parseMapHash('#view=tower', validViews, validWalks), {
    view: 'tower', walk: null, season: 'plain', base: 'scroll', canonical: '#view=tower', dirty: false
  });
  assert.deepEqual(parseMapHash('#walk=hy-in', validViews, validWalks), {
    view: null, walk: 'hy-in', season: 'plain', base: 'scroll', canonical: '#walk=hy-in', dirty: false
  });
  assert.deepEqual(parseMapHash('#view=wuda&season=spring', validViews, validWalks), {
    view: 'wuda', walk: null, season: 'spring', base: 'scroll', canonical: '#view=wuda&season=spring', dirty: false
  });
  const aliases = { whugate: 'wuda', park_spring: 'baiyun' };
  assert.deepEqual(parseMapHash('#view=whugate&season=spring', validViews, validWalks, aliases), {
    view: 'wuda', walk: null, season: 'spring', base: 'scroll', canonical: '#view=wuda&season=spring', dirty: true
  });
  assert.equal(parseMapHash('#view=park_spring', validViews, validWalks, aliases).view, null);
  assert.deepEqual(parseMapHash('#season=Spring', validViews, validWalks), {
    view: null, walk: null, season: 'spring', base: 'scroll', canonical: '#season=spring', dirty: true
  });
  assert.deepEqual(parseMapHash('#season=plain', validViews, validWalks), {
    view: null, walk: null, season: 'plain', base: 'scroll', canonical: '', dirty: true
  });
  assert.deepEqual(parseMapHash('#season=__proto__', validViews, validWalks), {
    view: null, walk: null, season: 'plain', base: 'scroll', canonical: '', dirty: true
  });
  assert.deepEqual(parseMapHash('#view=constructor&season=snow', validViews, validWalks), {
    view: null, walk: null, season: 'snow', base: 'scroll', canonical: '#season=snow', dirty: true
  });
  assert.deepEqual(parseMapHash('#walk=toString&view=valueOf&season=hasOwnProperty', validViews, validWalks), {
    view: null, walk: null, season: 'plain', base: 'scroll', canonical: '', dirty: true
  });
  assert.deepEqual(parseMapHash('#base=pedestal', validViews, validWalks), {
    view: null, walk: null, season: 'plain', base: 'pedestal', canonical: '#base=pedestal', dirty: false
  });
  assert.deepEqual(parseMapHash('#base=Pedestal', validViews, validWalks), {
    view: null, walk: null, season: 'plain', base: 'pedestal', canonical: '#base=pedestal', dirty: true
  });
  assert.deepEqual(parseMapHash('#base=scroll', validViews, validWalks), {
    view: null, walk: null, season: 'plain', base: 'scroll', canonical: '', dirty: true
  });
  assert.deepEqual(parseMapHash('#base=__proto__', validViews, validWalks), {
    view: null, walk: null, season: 'plain', base: 'scroll', canonical: '', dirty: true
  });
});

test('createSeasonController handles idempotency, immediate/reduced-motion sync, and GSAP transitions', () => {
  let activeSpec = null;
  let killed = 0;
  const mockGsap = {
    to(target, spec) {
      activeSpec = { target, spec };
      return {
        kill() {
          killed++;
          activeSpec = null;
        }
      };
    }
  };
  let hillsCalls = [];
  let dirtyCount = 0;
  let reduced = false;
  const { SEASONS, createSeasonController, seasonU, app } = loadSeasonsModule({
    gsap: mockGsap,
    farHills: { setSeason(cfg) { hillsCalls.push(cfg); } }
  });

  const controller = createSeasonController({
    onDirty: () => { dirtyCount++; },
    isReducedMotion: () => reduced
  });

  assert.equal(controller.current, 'plain');
  assert.equal(controller.info, SEASONS.plain);
  assert.equal(controller.apply('plain'), false, 'idempotent when already on plain');
  assert.equal(dirtyCount, 0);

  // Animated transition
  assert.equal(controller.apply('snow'), true);
  assert.equal(controller.current, 'snow');
  assert.equal(controller.transitioning, true);
  assert.equal(controller.progress, 0);
  assert.ok(activeSpec);
  assert.equal(hillsCalls.at(-1), SEASONS.snow.farHills);

  activeSpec.target.t = 0.5;
  activeSpec.spec.onUpdate();
  assert.equal(controller.progress, 0.5);
  assert.ok(Math.abs(seasonU.uSnow.value - SEASONS.snow.snow * 0.5) < 1e-9);
  assert.ok(dirtyCount >= 1);

  // Reduced motion mid-flight finishes immediately
  reduced = true;
  assert.equal(controller.finishIfReduced(), true);
  assert.equal(controller.transitioning, false);
  assert.equal(controller.progress, 1);
  assert.equal(seasonU.uSnow.value, SEASONS.snow.snow);
  assert.equal(killed, 1);

  // Invalid key falls back to plain immediately under reduced motion
  assert.equal(controller.apply('__proto__'), true);
  assert.equal(controller.current, 'plain');
  assert.equal(seasonU.uSnow.value, 0);
  assert.equal(app.cleanups.length, 1);
});

test('farHills.setSeason is idempotent on plain, revokes old URLs, and never exceeds PAPER RGB (242, 239, 230)', () => {
  const { SEASONS } = loadSeasonsModule();
  const createdBlobs = [];
  const revokedUrls = [];
  const renderedPixels = [];
  const mockUrl = {
    createObjectURL(blob) {
      const id = 'blob:hill-' + (createdBlobs.length + 1);
      createdBlobs.push({ id, blob });
      return id;
    },
    revokeObjectURL(url) {
      revokedUrls.push(url);
    }
  };
  const mockDocument = {
    createElement(tag) {
      if (tag === 'canvas') {
        let lastPixels = null;
        return {
          width: 0,
          height: 0,
          getContext() {
            return {
              createImageData: (w, h) => ({ data: new Uint8ClampedArray(w * h * 4) }),
              putImageData(img) { lastPixels = img.data; renderedPixels.push(img.data); }
            };
          },
          toBlob(cb) { cb({ size: lastPixels ? lastPixels.length : 0 }); }
        };
      }
      return { className: '', dataset: {}, style: {} };
    }
  };
  const element = {
    style: {},
    children: [],
    replaceChildren() { this.children = []; },
    append(node) { this.children.push(node); }
  };
  const createFarHills = compileFunction(
    `${readSrc('05-far-hills.js')}\nreturn createFarHills;`,
    ['THREE', 'document', 'URL']
  )(THREE, mockDocument, mockUrl);

  const hills = createFarHills(element);
  assert.equal(renderedPixels.length, 3, 'initial 3 bands painted once');
  assert.equal(createdBlobs.length, 3);
  assert.equal(hills.setSeason(SEASONS.plain.farHills), false, 'plain is idempotent with zero extra redraws');
  assert.equal(renderedPixels.length, 3);

  for (const key of ['spring', 'rain', 'autumn', 'snow']) {
    renderedPixels.length = 0;
    assert.equal(hills.setSeason(SEASONS[key].farHills), true, `${key} triggers redraw`);
    assert.equal(renderedPixels.length, 3);
    for (const data of renderedPixels) {
      for (let i = 0; i < data.length; i += 4) {
        if (data[i + 3] === 0) continue;
        assert.ok(data[i] <= 242 && data[i + 1] <= 239 && data[i + 2] <= 230,
          `${key} pixel (${data[i]},${data[i + 1]},${data[i + 2]}) exceeds PAPER`);
      }
    }
  }
  assert.equal(revokedUrls.length, 12, 'previous blob URLs revoked on each of 4 season changes');
  hills.dispose();
  assert.equal(revokedUrls.length, 15, 'final 3 blob URLs revoked on dispose');
});

test('scenic walks build under 3,000 triangles, stay strictly on land, and register scenicWalk streets', () => {
  const decodeBase64 = s => Uint8Array.from(Buffer.from(s, 'base64'));
  const groundsSrc = readSrc('04-landmark-grounds.js');
  const scenicMatch = groundsSrc.match(/function buildScenicWalks\(\) \{[\s\S]*?\n    \}\n    buildScenicWalks\(\);/);
  assert.ok(scenicMatch, 'buildScenicWalks exists in src/04-landmark-grounds.js');

  const source = [
    readSrc('geodata.gen.js'),
    readSrc('01-core.js').split('  const stage =')[0],
    'const shoreReach = 24, downstreamFade = "1090.,1610.", NOISE = "", plainWash = "", surveyMargin = "", shoreWash = "", fogU = {}, camU = {}, sharedInk = {}, seasonU = {};',
    'const scene = new THREE.Scene(), app = { cleanups: [] };',
    'const M = { land: new THREE.ShaderMaterial(), hill: new THREE.ShaderMaterial(), bankStone: new THREE.ShaderMaterial(), bankGrass: new THREE.ShaderMaterial(), bankPath: new THREE.ShaderMaterial() };',
    'const lineMat = new THREE.LineBasicMaterial(), lineMat2 = new THREE.LineBasicMaterial();',
    'function ink(m) { return m; } const V = (x, y, z) => new THREE.Vector3(x, y, z), rnd = () => 0.5;',
    'function inkMat() { return new THREE.ShaderMaterial(); }',
    readSrc('architecture-sites.js'), readSrc('architecture-atlas.gen.js'),
    readSrc('03-terrain.js'),
    'function makeSite(at, scale, ry) { const o = new THREE.Object3D(); o.scale.setScalar(scale); o.position.set(at.x, terrainTop(at.x, at.z) - .3, at.z); if (ry) o.rotation.y = ry; return o; }',
    'const wuda = makeSite(AT.wuda, .74, Math.PI - .08), chutian = makeSite(AT.chutian, .82, 0), hongshan = makeSite(AT.hongshan, .74, 0), qintai = makeSite(AT.qintai, .53, .13);',
    'const hillsideStone = inkMat(), cityGround = { streets: [] }, builtMeshes = [];',
    'const landHeightAt = p => plantingSurface(p.x, p.z) ?? LAND_Y;',
    'const plan = (site, x, z) => site.localToWorld(V(x, 0, z));',
    'function section(a, b, center, width) { const dx = b.x - a.x, dz = b.z - a.z, h = width / (2 * Math.hypot(dx, dz)); return [V(center.x - dz * h, center.y, center.z + dx * h), V(center.x + dz * h, center.y, center.z - dx * h)]; }',
    'function surface(name, group, material, key, geometry) { const m = new THREE.Mesh(geometry, material); m.name = name; builtMeshes.push(m); return m; }',
    readSrc('01-core.js').match(/function attachHillFlow\(geometry\) \{[\s\S]*?\n  \}/)[0],
    readSrc('04-scene.js').match(/function moshanApproach\(site\) \{[\s\S]*?const moshanStair = moshanApproach\(chutian\);/)[0],
    scenicMatch[0],
    'return { builtMeshes, streets: cityGround.streets, onLand, chutian, landHeightAt };'
  ].join('\n');

  const { builtMeshes, streets, onLand, chutian, landHeightAt } = compileFunction(source, ['THREE', 'decodeBase64'])(THREE, decodeBase64);
  assert.equal(builtMeshes.length, 4, 'all 4 outer scenic walks are built');
  let totalTriangles = 0;
  for (const mesh of builtMeshes) {
    const pos = mesh.geometry.getAttribute('position');
    const edge = mesh.geometry.getAttribute('walkEdge');
    const idx = mesh.geometry.getIndex();
    assert.ok(edge && edge.count === pos.count, `${mesh.name} defines walkEdge attribute`);
    const samples = new Set(edge.array);
    assert.ok([-1, 0, 1].every(value => samples.has(value)), `${mesh.name} has both margins and a centreline`);
    assert.equal(mesh.material.defines.WALK_WEAR, 1, `${mesh.name} enables WALK_WEAR`);
    const tris = idx.count / 3;
    assert.ok(tris > 0, `${mesh.name} has triangles`);
    totalTriangles += tris;
    for (let i = 0; i < idx.count; i += 3) {
      const a = [pos.getX(idx.getX(i)), pos.getZ(idx.getX(i))];
      const b = [pos.getX(idx.getX(i + 1)), pos.getZ(idx.getX(i + 1))];
      const c = [pos.getX(idx.getX(i + 2)), pos.getZ(idx.getX(i + 2))];
      assert.ok(onLand(a[0], a[1]) && onLand(b[0], b[1]) && onLand(c[0], c[1]), `${mesh.name} vertices on land`);
      assert.ok(onLand((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3), `${mesh.name} centroid on land`);
    }
  }
  assert.ok(totalTriangles < 3000, `total scenic walk triangles (${totalTriangles}) < 3000`);
  assert.ok(streets.length >= 60 && streets.every(s => s.scenicWalk === true && s.planted === true));

  const moshan = streets.filter(s => s.name === '楚天台 · 登台石阶');
  const end = chutian.worldToLocal(moshan.at(-1).b.clone());
  assert.ok(Math.abs(end.z - 111) < .01, 'Moshan paving reaches the flat beyond the phoenixes');
  for (const { a, b } of moshan) {
    assert.ok(Math.abs(b.x - chutian.position.x) < .001, 'Moshan ascent stays on the building axis');
    assert.ok((a.y - b.y) / (b.z - a.z) <= .72, 'the stair flights stay below 36 degrees');
    assert.ok(b.z > a.z && b.y <= a.y + .001, 'Moshan descent is continuous and never climbs back up');
  }
  const { position, normal, walkEdge } = builtMeshes.find(m => m.name === '楚天台 · 登台石阶').geometry.attributes;
  const upper = new Set(), lower = new Set();
  for (let i = 0; i < position.count; i++) {
    const p = new THREE.Vector3().fromBufferAttribute(position, i);
    const gap = p.y - landHeightAt(p);
    assert.ok(gap >= .02 && gap <= .18, `Moshan stair clearance ${gap}`);
    chutian.worldToLocal(p);
    if (Math.abs(walkEdge.getX(i)) !== 1) continue;
    if (p.z >= 24.52 && p.z <= 26.45) {
      assert.ok(Math.abs(Math.abs(p.x) - 7.28 / 2) < .001, 'paving matches the summit stair width');
      upper.add(Math.sign(p.x));
    }
    if (Math.abs(p.z - 111) < .01) {
      assert.ok(Math.abs(p.x) >= 4.25 - 1.64 / 2, 'paving spans the opening between the phoenixes');
      lower.add(Math.sign(p.x));
    }
  }
  assert.equal(upper.size, 2, 'paving meets both edges of the summit stair');
  assert.equal(lower.size, 2, 'paving meets both phoenix pedestals at the foot of the hill');
  const risers = normal.array.filter((n, i) => i % 3 === 2 && n > .99).length / 4;
  assert.equal(risers, 345 - 22, 'all lower stair risers face downhill');
});

test('printPlate on plain scroll produces pixel-identical RGBA output to the master baseline', async () => {
  const runtimeSrc = readSrc('05-runtime.js');
  const startIdx = runtimeSrc.indexOf('const printedPlates = new Map()');
  const endIdx = runtimeSrc.indexOf('function showPlate(');
  assert.ok(startIdx > 0 && endIdx > startIdx, 'located printPlate block in src/05-runtime.js');
  const block = runtimeSrc.slice(startIdx, endIdx);

  const w = 16, h = 16;
  const makeInput = () => {
    const buf = new Uint8ClampedArray(w * h * 4);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const o = (y * w + x) * 4;
      const border = (x < 5 && y < 5) || (x > w - 6 && y < 5) || (x < 5 && y > h - 6) || (x > w - 6 && y > h - 6);
      buf[o] = border ? 186 : (40 + x * 13 + y * 5) % 256;
      buf[o + 1] = border ? 185 : (70 + x * 7 + y * 11) % 256;
      buf[o + 2] = border ? 182 : (95 + x * 5 + y * 15) % 256;
      buf[o + 3] = 255;
    }
    return buf;
  };

  let headPixels = null;
  class FakeImage {
    async decode() { this.naturalWidth = w; this.naturalHeight = h; }
  }
  const fakeDoc = {
    createElement() {
      return {
        width: 0, height: 0,
        getContext() {
          return {
            drawImage() {},
            getImageData: () => ({ data: makeInput() }),
            putImageData(img) { headPixels = new Uint8ClampedArray(img.data); }
          };
        },
        toBlob(cb) { cb({}); }
      };
    }
  };
  const sharedInk = {
    uPaper: { value: { r: 242 / 255, g: 239 / 255, b: 230 / 255 } },
    uInk: { value: { r: 46 / 255, g: 38 / 255, b: 28 / 255 } }
  };
  const atlasMock = { addEventListener() {} };
  const appMock = { cleanups: [] };
  const urlMock = { createObjectURL: () => 'blob:plate', revokeObjectURL() {} };
  const printPlate = compileFunction(
    `${block}\nreturn printPlate;`,
    ['Image', 'document', 'URL', 'LANDMARK_PLATES', 'sharedInk', 'seasonCtrl', 'atlas', 'app']
  )(FakeImage, fakeDoc, urlMock, { tower: 'AA==' }, sharedInk, { current: 'plain' }, atlasMock, appMock);

  await printPlate('tower', 'plain');
  assert.ok(headPixels, 'printPlate wrote processed ImageData');

  // Exact reference formula from master (5389b8d)
  const ref = makeInput();
  const pR = 242, pG = 239, pB = 230, kR = 46, kG = 38, kB = 28;
  let bgR = 0, bgG = 0, bgB = 0;
  for (const [cx, cy] of [[4, 4], [w - 5, 4], [4, h - 5], [w - 5, h - 5]]) {
    const idx = (cy * w + cx) * 4;
    bgR += ref[idx] * .25; bgG += ref[idx + 1] * .25; bgB += ref[idx + 2] * .25;
  }
  const lum = new Float32Array(w * h);
  for (let i = 0; i < w * h; i++) lum[i] = (.26 * ref[i * 4] + .59 * ref[i * 4 + 1] + .15 * ref[i * 4 + 2]) / 255;
  const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  const fibre = (x, y) => { const s = Math.sin(x * 12.9898 + y * 78.233) * 43758.5453; return s - Math.floor(s); };
  const OCHRE0 = .785, OCHRE1 = 1.658, INDIGO0 = 3.75, INDIGO1 = 4.363, TAU = Math.PI * 2;
  const linTbl = new Float32Array(256);
  for (let c = 0; c < 256; c++) linTbl[c] = Math.pow(c / 255, 2.2);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, o = i * 4;
    const r = ref[o], g = ref[o + 1], b = ref[o + 2], l = lum[i], l255 = l * 255;
    const ground = 1 - smooth(10, 34, Math.hypot(r - bgR, g - bgG, b - bgB));
    const wash = smooth(.04, .96, Math.min(1, l * 1.08 + .05));
    let rOut = kR + (pR - kR) * wash + (r - l255) * .5;
    let gOut = kG + (pG - kG) * wash + (g - l255) * .5;
    let bOut = kB + (pB - kB) * wash + (b - l255) * .5;
    if (Math.max(rOut, gOut, bOut) - Math.min(rOut, gOut, bOut) > 2) {
      const rl = linTbl[Math.min(255, Math.max(0, rOut | 0))], gl = linTbl[Math.min(255, Math.max(0, gOut | 0))], bl = linTbl[Math.min(255, Math.max(0, bOut | 0))];
      const l_ = Math.cbrt(.4122214708 * rl + .5363325363 * gl + .0514459929 * bl);
      const m_ = Math.cbrt(.2119034982 * rl + .6806995451 * gl + .1073969566 * bl);
      const s_ = Math.cbrt(.0883024619 * rl + .2817188376 * gl + .6299787005 * bl);
      const L = .2104542553 * l_ + .7936177850 * m_ - .0040720468 * s_;
      const A = 1.9779984951 * l_ - 2.4285922050 * m_ + .4505937099 * s_;
      const B = .0259040371 * l_ + .7827717662 * m_ - .8086757660 * s_;
      let C = Math.hypot(A, B);
      if (C > 1e-4) {
        const hRad = (Math.atan2(B, A) + TAU) % TAU;
        let t = hRad;
        if (hRad > OCHRE1 && hRad < INDIGO0) t = hRad < 2.0 ? OCHRE1 : INDIGO0;
        else if (hRad > INDIGO1 || hRad < OCHRE0) {
          const toIndigo = hRad > INDIGO1 ? hRad - INDIGO1 : hRad + TAU - INDIGO1;
          const toOchre = hRad < OCHRE0 ? OCHRE0 - hRad : OCHRE0 + TAU - hRad;
          t = toIndigo < toOchre ? INDIGO1 : OCHRE0;
        }
        C = Math.min(C, t < 2.5 ? .06 : .021);
        const a2 = C * Math.cos(t), b2 = C * Math.sin(t);
        const l2 = L + .3963377774 * a2 + .2158037573 * b2;
        const m2 = L - .1055613458 * a2 - .0638541728 * b2;
        const s2 = L - .0894841775 * a2 - 1.2914855480 * b2;
        const lc = l2 * l2 * l2, mc = m2 * m2 * m2, sc = s2 * s2 * s2;
        rOut = Math.pow(Math.min(1, Math.max(0, 4.0767416621 * lc - 3.3077115913 * mc + .2309699292 * sc)), 1 / 2.2) * 255;
        gOut = Math.pow(Math.min(1, Math.max(0, -1.2684380046 * lc + 2.6097574011 * mc - .3413193965 * sc)), 1 / 2.2) * 255;
        bOut = Math.pow(Math.min(1, Math.max(0, -.0041960863 * lc - .7034186147 * mc + 1.7076147010 * sc)), 1 / 2.2) * 255;
      }
    }
    let edge = 0;
    if (x > 0 && y > 0 && x < w - 1 && y < h - 1) {
      const gx = lum[i - w + 1] + 2 * lum[i + 1] + lum[i + w + 1] - lum[i - w - 1] - 2 * lum[i - 1] - lum[i + w - 1];
      const gy = lum[i + w - 1] + 2 * lum[i + w] + lum[i + w + 1] - lum[i - w - 1] - 2 * lum[i - w] - lum[i - w + 1];
      edge = smooth(.16, .55, Math.hypot(gx, gy)) * (.65 + .35 * fibre(x >> 3, y >> 3)) * .82;
    }
    const grain = (fibre(x, y) - .5) * 7;
    rOut += (kR - rOut) * edge; gOut += (kG - gOut) * edge; bOut += (kB - bOut) * edge;
    ref[o] = rOut + (pR - rOut) * ground + grain;
    ref[o + 1] = gOut + (pG - gOut) * ground + grain;
    ref[o + 2] = bOut + (pB - bOut) * ground + grain;
  }
  assert.deepEqual(Array.from(headPixels), Array.from(ref), 'plain printPlate matches master pixel-for-pixel');
});

test('farHills consumes real GEO.horizon seamlessly across 0/2399 and stays within PAPER RGB (242, 239, 230)', () => {
  const { GEO } = compileFunction(`${readSrc('geodata.gen.js')}\nreturn { GEO };`)();
  assert.ok(GEO.horizon && GEO.horizon.bins === 360 && GEO.horizon.rings.length === 3, 'GEO.horizon exists');
  const renderedPixels = [];
  const mockUrl = {
    createObjectURL: () => 'blob:horizon-test',
    revokeObjectURL() {}
  };
  const mockDocument = {
    createElement(tag) {
      if (tag === 'canvas') {
        return {
          width: 0,
          height: 0,
          getContext() {
            return {
              createImageData: (w, h) => ({ data: new Uint8ClampedArray(w * h * 4) }),
              putImageData(img) { renderedPixels.push({ w: img.width ?? 2400, data: img.data }); }
            };
          },
          toBlob(cb) { cb({ size: 1 }); }
        };
      }
      return { className: '', dataset: {}, style: {} };
    }
  };
  const element = {
    style: {},
    children: [],
    replaceChildren() { this.children = []; },
    append(node) { this.children.push(node); }
  };
  const createFarHills = compileFunction(
    `${readSrc('05-far-hills.js')}\nreturn createFarHills;`,
    ['THREE', 'document', 'URL', 'GEO', 'decodeBase64']
  )(THREE, mockDocument, mockUrl, GEO, s => Uint8Array.from(Buffer.from(s, 'base64')));

  const hills = createFarHills(element);
  assert.equal(renderedPixels.length, 3, 'builds 3 horizon bands');
  const width = 2400, height = 260;
  for (const { data } of renderedPixels) {
    let minY0 = height, minYEnd = height;
    for (let y = 0; y < height; y++) {
      if (minY0 === height && data[(y * width + 0) * 4 + 3] > 0) minY0 = y;
      if (minYEnd === height && data[(y * width + (width - 1)) * 4 + 3] > 0) minYEnd = y;
      for (let x = 0; x < width; x++) {
        const i = (y * width + x) * 4;
        if (data[i + 3] === 0) continue;
        assert.ok(data[i] <= 242 && data[i + 1] <= 239 && data[i + 2] <= 230,
          `horizon pixel (${data[i]},${data[i + 1]},${data[i + 2]}) exceeds PAPER`);
      }
    }
    assert.ok(Math.abs(minY0 - minYEnd) <= 4, `crest wraps smoothly at 0/2399 (${minY0} vs ${minYEnd})`);
  }
  hills.dispose();
});

