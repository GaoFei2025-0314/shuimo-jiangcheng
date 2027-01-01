const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const { compileFunction } = require('node:vm');

const root = path.resolve(__dirname, '..');
const libraries = [
  'three/build/three.min.js',
  'three/examples/js/controls/OrbitControls.js',
  'three/examples/js/utils/BufferGeometryUtils.js',
  'gsap/dist/gsap.min.js'
];
const fontLicenses = ['ma-shan-zheng-ofl.txt', 'noto-serif-sc-ofl.txt'];

test('compressed architecture data stays under 750 kB', () => {
  assert.ok(fs.statSync(path.join(root, 'src/architecture.gen.js')).size <= 750_000);
});

function fixture(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'jiangcheng-build-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  fs.cpSync(path.join(root, 'src'), path.join(dir, 'src'), { recursive: true });
  fs.cpSync(path.join(root, 'assets'), path.join(dir, 'assets'), {recursive:true});
  fs.copyFileSync(path.join(root, 'build.sh'), path.join(dir, 'build.sh'));
  fs.mkdirSync(path.join(dir, 'docs'));
  for (const file of fontLicenses) fs.copyFileSync(path.join(root, 'docs', file), path.join(dir, 'docs', file));
  fs.mkdirSync(path.join(dir, 'node_modules'));
  for (const name of ['three', 'gsap']) {
    fs.symlinkSync(path.join(root, 'node_modules', name), path.join(dir, 'node_modules', name), 'dir');
  }
  fs.mkdirSync(path.join(dir, 'bin'));
  for (const cmd of ['mkdir', 'mktemp', 'rm', 'dirname', 'cat', 'cp', 'mv', 'sed']) {
    const executable = spawnSync('/bin/sh', ['-c', `command -v ${cmd}`], { encoding: 'utf8' }).stdout.trim();
    fs.symlinkSync(executable, path.join(dir, 'bin', cmd));
  }
  fs.symlinkSync(process.execPath, path.join(dir, 'bin/node'));
  return dir;
}
function build(dir, compress = false) {
  return spawnSync('/bin/bash', ['build.sh'], {
    cwd: dir, encoding: 'utf8',
    env: { ...process.env, LANG: 'en_US.UTF-8', PATH: path.join(dir, 'bin') + (compress ? ':' + path.join(root, 'node_modules/.bin') : '') }
  });
}

test('build succeeds on system Bash when compression is unavailable', t => {
  const dir = fixture(t), result = build(dir);
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /未压缩/);
  assert.match(fs.readFileSync(path.join(dir, 'dist/index.html'), 'utf8'), /水墨江城/);
});

test('build validates and compresses the application with the installed terser', t => {
  const dir = fixture(t), result = build(dir, true);
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /已用 terser 压缩/);
});

test('the pinned libraries run inline before the application without CDN URLs', t => {
  const dir = fixture(t), result = build(dir);
  assert.equal(result.status, 0, result.stderr);
  const html = fs.readFileSync(path.join(dir, 'dist/index.html'), 'utf8');
  let end = html.indexOf('<script id="map-libraries">');
  assert.ok(end >= 0, 'the library script is present');
  for (const file of libraries) {
    const source = fs.readFileSync(path.join(root, 'node_modules', file), 'utf8');
    const start = html.indexOf(source, end);
    assert.ok(start >= end, `${file} runs in dependency order`);
    end = start + source.length;
  }
  assert.ok(html.indexOf('async function initialize()', end) > end);
  assert.ok(!/cdnjs\.cloudflare\.com|cdn\.jsdelivr\.net/.test(html), 'no CDN URLs remain');
});

test('the single file embeds three font faces with their licenses and has no external resource tags', t => {
  const dir = fixture(t), result = build(dir);
  assert.equal(result.status, 0, result.stderr);
  const html = fs.readFileSync(path.join(dir, 'dist/index.html'), 'utf8');
  const faces = [...html.matchAll(/@font-face\s*\{[^}]*font-family: "([^"]+)";[^}]*font-weight: (\d+);[^}]*base64,([A-Za-z0-9+/=]+)/g)];
  assert.deepEqual(faces.map(face => face.slice(1, 3)), [['Ma Shan Zheng', '400'], ['Noto Serif SC', '400'], ['Noto Serif SC', '600']]);
  for (const [index, name] of ['ma-shan-zheng', 'noto-serif-sc-400', 'noto-serif-sc-600'].entries()) {
    const embedded = Buffer.from(faces[index][3], 'base64');
    assert.ok(embedded.equals(fs.readFileSync(path.join(root, 'assets/fonts', `${name}.woff2`))), name);
  }
  for (const file of fontLicenses) {
    assert.ok(html.includes(fs.readFileSync(path.join(root, 'docs', file), 'utf8').trimEnd()), file);
  }
  assert.ok(!/<(?:link|script|img)\b[^>]*\b(?:href|src)=["']https?:\/\//i.test(html));
  assert.ok(!/fonts\.(?:googleapis|gstatic)\.com/.test(html));
});

test('missing local libraries cannot overwrite the previous artifact', t => {
  const dir = fixture(t);
  fs.unlinkSync(path.join(dir, 'node_modules/gsap'));
  fs.mkdirSync(path.join(dir, 'dist'));
  fs.writeFileSync(path.join(dir, 'dist/index.html'), 'previous valid artifact');
  const result = build(dir);
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /npm ci/);
  assert.equal(fs.readFileSync(path.join(dir, 'dist/index.html'), 'utf8'), 'previous valid artifact');
});

test('a syntax error does not replace the previous artifact', t => {
  const dir = fixture(t);
  fs.mkdirSync(path.join(dir, 'dist'));
  fs.writeFileSync(path.join(dir, 'dist/index.html'), 'previous valid artifact');
  fs.appendFileSync(path.join(dir, 'src/05-runtime.js'), '\nconst broken = ;');
  assert.notEqual(build(dir).status, 0);
  assert.equal(fs.readFileSync(path.join(dir, 'dist/index.html'), 'utf8'), 'previous valid artifact');
});

test('shell inline scripts are preserved without being mixed into the application bundle', t => {
  const dir = fixture(t);
  fs.appendFileSync(path.join(dir, 'src/00-shell.html'), '\n<script>\nwindow.shellCheck = true;\n</script>\n');
  const result = build(dir);
  assert.equal(result.status, 0, result.stderr);
  const html = fs.readFileSync(path.join(dir, 'dist/index.html'), 'utf8');
  assert.equal((html.match(/window.shellCheck = true/g) || []).length, 1);
});

test('missing Node cannot overwrite the previous artifact with unchecked code', t => {
  const dir = fixture(t);
  fs.unlinkSync(path.join(dir, 'bin/node'));
  fs.mkdirSync(path.join(dir, 'dist'));
  fs.writeFileSync(path.join(dir, 'dist/index.html'), 'previous valid artifact');
  const result = build(dir);
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /Node/);
  assert.equal(fs.readFileSync(path.join(dir, 'dist/index.html'), 'utf8'), 'previous valid artifact');
});

test('a failing minifier falls back to checked uncompressed output', t => {
  const dir = fixture(t);
  fs.writeFileSync(path.join(dir, 'bin/terser'), '#!/bin/sh\nexit 1\n', { mode: 0o755 });
  const result = build(dir);
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /未压缩/);
  assert.match(fs.readFileSync(path.join(dir, 'dist/index.html'), 'utf8'), /水墨江城/);
});

test('exported bridges and west garden models retain valid triangles on the web coordinate grid', async () => {
  const read = file => fs.readFileSync(path.join(root, 'src', file), 'utf8');
  const models = await compileFunction([
    read('architecture-codec.js'), read('architecture.gen.js'), 'return unpackArchitecture(PACKED_ARCHITECTURE);'
  ].join('\n'))();
  assert.ok(models.yingwuzhou.some(part => part.material === 'suspensionOrange' && (part.smooth || part.normals)), 'round main cables retain their authored shading');
  for (const landmark of ['tower', 'bridge', 'bridge_metric']) {
    const parts = models[landmark];
    assert.ok(parts.every(part => part.frame), landmark + ' exports local quantization frames');
    assert.ok(parts.some(part => part.normals), landmark + ' exports authored normals');
  }
  // Check the shipped metre-scale model, including the instanced longitudinal stations.
  const metric = models.bridge_metric;
  const stations = (material, copies) => {
    const { transforms } = metric.find(p => p.material === material && p.transforms?.length === copies * 12);
    return Array.from({ length: copies }, (_, i) => -transforms[i*12+11]).sort((a,b) => a-b);
  };
  assert.deepEqual(stations('granite', 8), [-448.5, -320.5, -192.25, -64, 64, 192.25, 320.5, 448.5]);
  const panels = stations('bridgeSteel', 72);
  for (let i=0; i<72; i++) {
    assert.equal(panels[i], -568.5 + 16*i + .5*Math.floor(i/24));
  }
  const { vertices, frame } = metric.find(p => p.material === 'deck' && !p.transforms);
  const along = vertices.filter((_, i) => i%3 === 2);
  assert.ok(Math.abs((Math.max(...along)-Math.min(...along))*frame[3] - 1670.4) < .03);
  const materialCounts = { tiemen: 9, guiyuan: 12, bridge: 5, bridge_metric: 5, yingwuzhou: 5, park_paifang: 8, park_stupa: 3, park_cranes: 5, park_pavilion: 6, park_pavilion_north: 6 };
  for (const [name, minimum] of Object.entries(materialCounts)) {
    const batches = models[name];
    assert.ok(new Set(batches.map(part => part.material)).size >= minimum, name);
    for (const { material, vertices: points, indices: index, light: visibility, smooth, transforms, level, frame, normals } of batches) {
      const count = points.length / 3, seen = new Set();
      assert.ok([undefined, 'near', 'far'].includes(level));
      if (transforms) {
        assert.ok(transforms.length >= 12 && transforms.length % 12 === 0);
        assert.ok(transforms.every(Number.isFinite), name + '/' + material + ' transforms');
      }
      if (frame) {
        assert.equal(frame.length, 4);
        assert.ok(frame.every(Number.isFinite) && frame[3] > 0, name + '/' + material + ' frame');
      }
      if (normals) {
        assert.equal(normals.length, count * 2, name + '/' + material + ' normals');
      }
      assert.equal(visibility.length, count);
      assert.equal(index.length % 3, 0);
      if (smooth) {
        assert.equal(smooth.length % 2, 0);
        let previousEnd = 0;
        for (let i=0; i<smooth.length; i+=2) {
          const start = smooth[i], end = smooth[i+1];
          assert.ok(start >= previousEnd && start < end && end <= index.length);
          assert.equal(start % 3, 0);
          assert.equal(end % 3, 0);
          previousEnd = end;
        }
      }
      for (let k = 0; k < index.length; k += 3) {
        const ids = [index[k], index[k+1], index[k+2]];
        assert.ok(ids.every(i => i < count), name + '/' + material);
        const [a, b, c] = ids.map(i => [points[i*3], points[i*3+1], points[i*3+2]]);
        const u = b.map((n, i) => n - a[i]), v = c.map((n, i) => n - a[i]);
        assert.ok(u.some((n, i) => n * v[(i + 1) % 3] !== u[(i + 1) % 3] * v[i]), 'zero-area face');
        const key = ids.sort((x, y) => x - y).join(',');
        assert.ok(!seen.has(key), 'coincident triangle');
        seen.add(key);
      }
    }
  }
});

test('all inkMat shader replacement anchors exist in inkVert and inkFrag', () => {
  const core = fs.readFileSync(path.join(root, 'src/01-core.js'), 'utf8');
  const vert = core.match(/const inkVert\s*=\s*`([\s\S]*?)`;/)?.[1];
  const frag = core.match(/const inkFrag\s*=\s*[\s\S]*?`([\s\S]*?)`;/)?.[1];
  assert.ok(vert && frag, 'extract inkVert and inkFrag from src/01-core.js');

  const anchors = [
    ['src/04-bridge-roads.js', 'vert', 'vW = w.xyz;'],
    ['src/04-bridge-roads.js', 'frag', '1., uTone),'],
    ['src/04-bridge-roads.js', 'frag', 'vec3 col = kmMix(uPaper, uInk, 1. - tone);'],
    ['src/04-bridge-roads.js', 'frag', 'vec4(col, 1.);'],
    ['src/04-bridge-roads.js', 'frag', 'gl_FragColor = vec4(col, 1.);'],
    ['src/04-districts.js', 'frag', 'vec3 col = kmMix(uPaper, uInk, 1. - tone);'],
    ['src/04-landmark-grounds.js', 'vert', 'vW = w.xyz;'],
    ['src/04-landmark-grounds.js', 'vert', 'vec4 w = modelMatrix * local;'],
    ['src/04-landmark-grounds.js', 'frag', 'void main(){'],
    ['src/04-landmark-grounds.js', 'frag', 'col = mix(col, uFog, mist);'],
    ['src/04-landmark-grounds.js', 'frag', 'gl_FragColor = vec4(col, 1.);'],
    ['src/04-scene.js', 'frag', 'vec3 n = normalize(vN);'],
    ['src/04-scene.js', 'frag', 'vec3 col = kmMix(uPaper, uInk, 1. - tone);'],
    ['src/04-scene.js', 'frag', 'void main(){'],
    ['src/04-tower-park.js', 'frag', 'col = mix(col, uFog, mist);'],
    ['src/03-terrain.js', 'vert', 'vW = w.xyz;'],
    ['src/03-terrain.js', 'frag', 'gl_FragColor = vec4(col, 1.);'],
  ];

  const fileCache = new Map();
  for (const [rel, stage, needle] of anchors) {
    if (!fileCache.has(rel)) fileCache.set(rel, fs.readFileSync(path.join(root, rel), 'utf8'));
    const source = fileCache.get(rel);
    assert.ok(source.includes(needle), `${rel} contains anchor ${JSON.stringify(needle)}`);
    const shader = stage === 'vert' ? vert : frag;
    assert.ok(shader.includes(needle), `ink${stage === 'vert' ? 'Vert' : 'Frag'} matches ${rel} anchor ${JSON.stringify(needle)}`);
  }
});

test('every exported and Blender palette material has a defined map tint and gallery pigment', () => {
  const read = file => fs.readFileSync(path.join(root, file), 'utf8');
  const archSrc = read('src/architecture.gen.js');
  const packed = new Function(archSrc + '\nreturn PACKED_ARCHITECTURE;')();
  const used = new Set();
  const atlas = new Function(read('src/architecture-atlas.gen.js') + '\nreturn ATLAS_MODELS;')();
  for (const record of [packed, ...Object.values(atlas)]) {
    for (const [, parts] of record.layout) for (const part of parts) used.add(part[0]);
  }
  const lmBlock = read('src/02-landmarks.js').match(/const architectureTints = \{([\s\S]*?)\};/)?.[1];
  const galBlock = read('src/gallery.js').match(/const pigments = \{([\s\S]*?)\};/)?.[1];
  const palBlock = read('tools/blender/mesh.py').match(/PALETTE = \{([\s\S]*?)\n\}/)?.[1];
  assert.ok(lmBlock && galBlock && palBlock, 'extract material tables');
  const lmKeys = new Set([...lmBlock.matchAll(/(\w+)\s*:/g)].map(m => m[1]));
  const galKeys = new Set([...galBlock.matchAll(/(\w+)\s*:/g)].map(m => m[1]));
  const palKeys = new Set([...palBlock.matchAll(/"(\w+)"\s*:/g)].map(m => m[1]));
  for (const key of used) {
    assert.ok(lmKeys.has(key), `missing ${key} in src/02-landmarks.js architectureTints`);
    assert.ok(galKeys.has(key), `missing ${key} in src/gallery.js pigments`);
  }
  for (const key of palKeys) {
    assert.ok(galKeys.has(key), `missing Blender PALETTE key ${key} in src/gallery.js pigments`);
  }
});
