const test = require('node:test');
const assert = require('node:assert/strict');
const { readdirSync } = require('node:fs');
const path = require('node:path');
const { selectSpecs, SPECS } = require('./affected.cjs');

test('the spec list matches the browser test files', () => {
  const files = readdirSync(path.join(__dirname, 'browser'))
    .filter(name => name.endsWith('.spec.cjs')).map(name => name.replace('.spec.cjs', '')).sort();
  assert.deepEqual(SPECS, files);
});

test('model work picks the model specs only', () => {
  const { specs, all } = selectSpecs(['tools/blender/tower.py', 'src/architecture.gen.js', 'docs/landmark-atlas.md']);
  assert.equal(all, false);
  assert.deepEqual(specs, ['art-direction', 'gallery', 'landmark-grounds', 'model-budget', 'visual-study']);
});

test('gallery tests run for the viewer, its shared geometry and its map entry points', () => {
  assert.deepEqual(selectSpecs(['src/gallery.js']).specs, ['gallery']);
  for (const file of ['src/architecture-geometry.js', 'src/00-shell.html', 'src/00-boot.js', 'src/05-overlays.js', 'src/05-runtime.js']) {
    assert.ok(selectSpecs([file]).specs.includes('gallery'), file);
  }
});

test('shared core, build tooling and unknown sources run everything', () => {
  for (const file of ['src/01-core.js', 'build.sh', 'tests/browser/fixtures.cjs', 'src/07-new.js']) {
    assert.equal(selectSpecs([file]).all, true, file);
  }
});

test('documents and offline tests skip the browser', () => {
  assert.deepEqual(selectSpecs(['README.md', 'tests/python/test_osm.py', 'tests/lane-shadows.test.cjs']).specs, []);
});

test('an edited browser spec runs itself', () => {
  assert.deepEqual(selectSpecs(['tests/browser/far-hills.spec.cjs']).specs, ['far-hills']);
});
