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

  assert.deepEqual(parseMapHash('', validViews, validWalks), {
    view: null, walk: null, season: 'plain', canonical: '', dirty: false
  });
  assert.deepEqual(parseMapHash('#', validViews, validWalks), {
    view: null, walk: null, season: 'plain', canonical: '', dirty: false
  });
  assert.deepEqual(parseMapHash('#view=tower', validViews, validWalks), {
    view: 'tower', walk: null, season: 'plain', canonical: '#view=tower', dirty: false
  });
  assert.deepEqual(parseMapHash('#walk=hy-in', validViews, validWalks), {
    view: null, walk: 'hy-in', season: 'plain', canonical: '#walk=hy-in', dirty: false
  });
  assert.deepEqual(parseMapHash('#view=wuda&season=spring', validViews, validWalks), {
    view: 'wuda', walk: null, season: 'spring', canonical: '#view=wuda&season=spring', dirty: false
  });
  assert.deepEqual(parseMapHash('#season=Spring', validViews, validWalks), {
    view: null, walk: null, season: 'spring', canonical: '#season=spring', dirty: true
  });
  assert.deepEqual(parseMapHash('#season=plain', validViews, validWalks), {
    view: null, walk: null, season: 'plain', canonical: '', dirty: true
  });
  assert.deepEqual(parseMapHash('#season=__proto__', validViews, validWalks), {
    view: null, walk: null, season: 'plain', canonical: '', dirty: true
  });
  assert.deepEqual(parseMapHash('#view=constructor&season=snow', validViews, validWalks), {
    view: null, walk: null, season: 'snow', canonical: '#season=snow', dirty: true
  });
  assert.deepEqual(parseMapHash('#walk=toString&view=valueOf&season=hasOwnProperty', validViews, validWalks), {
    view: null, walk: null, season: 'plain', canonical: '', dirty: true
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
    readSrc('03-terrain.js'),
    'function makeSite(at, scale, ry) { const o = new THREE.Object3D(); o.scale.setScalar(scale); o.position.set(at.x, terrainTop(at.x, at.z) - .3, at.z); if (ry) o.rotation.y = ry; return o; }',
    'const wuda = makeSite(AT.wuda, .74, Math.PI - .08), chutian = makeSite(AT.chutian, .82, 0), hongshan = makeSite(AT.hongshan, .74, 0), qintai = makeSite(AT.qintai, .53, .13);',
    'const hillsideStone = inkMat(), cityGround = { streets: [] }, builtMeshes = [];',
    'const landHeightAt = p => plantingSurface(p.x, p.z) ?? LAND_Y;',
    'const plan = (site, x, z) => site.localToWorld(V(x, 0, z));',
    'function section(a, b, center, width) { const dx = b.x - a.x, dz = b.z - a.z, h = width / (2 * Math.hypot(dx, dz)); return [V(center.x - dz * h, center.y, center.z + dx * h), V(center.x + dz * h, center.y, center.z - dx * h)]; }',
    'function surface(name, group, material, key, geometry) { const m = new THREE.Mesh(geometry, material); m.name = name; builtMeshes.push(m); return m; }',
    scenicMatch[0],
    'return { builtMeshes, streets: cityGround.streets, onLand };'
  ].join('\n');

  const { builtMeshes, streets, onLand } = compileFunction(source, ['THREE', 'decodeBase64'])(THREE, decodeBase64);
  assert.equal(builtMeshes.length, 4, 'all 4 outer scenic walks are built');
  let totalTriangles = 0;
  for (const mesh of builtMeshes) {
    const pos = mesh.geometry.getAttribute('position');
    const edge = mesh.geometry.getAttribute('walkEdge');
    const idx = mesh.geometry.getIndex();
    assert.ok(edge && edge.count === pos.count, `${mesh.name} defines walkEdge attribute`);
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
});

