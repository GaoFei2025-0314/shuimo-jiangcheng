const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { compileFunction } = require('node:vm');
const THREE = require('three');

test('lane shadow preparation preserves the authored casters and leaves the scene untouched until activation', () => {
  const source = readFileSync(join(__dirname, '../src/04-planting.js'), 'utf8');
  const scene = new THREE.Scene(), app = { cleanups: [] };
  const paint = new THREE.ShaderMaterial({ defines: { INK: 1 }, fragmentShader: '#ifdef LANE_SHADOW\n#endif' });
  const walls = new THREE.BoxGeometry(1, 2, 1);
  const near = new THREE.Matrix4().makeTranslation(-219, 2, 36);
  const shadowOnly = new THREE.Matrix4().makeTranslation(-170, 2, 36);
  const outside = new THREE.Matrix4();
  const city = new THREE.InstancedMesh(walls, paint, 3);
  city.name = 'City / test walls';
  city.userData.authoredMatrices = new Float32Array([...near.elements, ...shadowOnly.elements, ...outside.elements]);
  city.count = 0; // The main view's compacted draw buffer cannot supply the shadow instances.
  scene.add(city);

  const courtyard = new THREE.Group();
  const timber = new THREE.Mesh(walls, paint);
  timber.userData.landscapeSurface = { group: '汉阳滨水街巷生活' };
  courtyard.position.set(-216, 0, 36);
  timber.position.y = 3;
  courtyard.add(timber);
  scene.add(courtyard);

  const uniforms = { uLaneShadow: { value: null } };
  const depth = new THREE.MeshDepthMaterial();
  const laneShadowShaders = () => ({
    lens: new THREE.OrthographicCamera(), size: 32, depth, foliageDepth: depth, inkLine: paint, uniforms
  });
  const originalTarget = {};
  let boundTarget = originalTarget, renders = 0;
  const renderer = {
    getRenderTarget: () => boundTarget,
    getActiveCubeFace: () => 0,
    getActiveMipmapLevel: () => 0,
    setRenderTarget: target => { boundTarget = target; },
    render(casters) {
      renders++;
      const [batch, post] = casters.children;
      assert.equal(casters.children.length, 2);
      assert.equal(batch.count, 2);
      assert.deepEqual([...batch.instanceMatrix.array], [...near.elements, ...shadowOnly.elements]);
      assert.equal(post.matrix.elements[12], -216);
      assert.equal(post.matrix.elements[13], 3);
    }
  };
  const { prepareLaneShadowBake, bakeLaneShadows, activateLaneShadows } = compileFunction(
    source.slice(source.indexOf('  function receivesLaneShadow(')) +
    '\nreturn { prepareLaneShadowBake, bakeLaneShadows, activateLaneShadows };',
    ['THREE', 'renderer', 'scene', 'app', 'LAND_Y', 'laneShadowShaders']
  )(THREE, renderer, scene, app, 0, laneShadowShaders);

  function finish(work) {
    for (let step; ; ) {
      step = work.next();
      if (step.done) return step.value;
    }
  }
  const preparation = prepareLaneShadowBake();
  assert.equal(preparation.next().done, false);
  city.setMatrixAt(0, shadowOnly); // Visibility can change while CPU work is suspended.
  const resumed = finish(preparation);
  const synchronous = finish(prepareLaneShadowBake());
  const positions = result => result.contours.geometry.attributes.position.array;
  assert.deepEqual(positions(resumed), positions(synchronous));
  const boxEdges = new THREE.EdgesGeometry(walls, 46).attributes.position;
  const vertex = new THREE.Vector3();
  const expectedLines = [];
  for (const matrix of [near, new THREE.Matrix4().makeTranslation(-216, 3, 36)]) {
    for (let i = 0; i < boxEdges.count; i++) expectedLines.push(...vertex.fromBufferAttribute(boxEdges, i).applyMatrix4(matrix).toArray());
  }
  assert.deepEqual(positions(resumed), new Float32Array(expectedLines));
  assert.equal(renders, 0);

  const baked = bakeLaneShadows(resumed);
  assert.equal(renders, 1);
  assert.equal(boundTarget, originalTarget);
  assert.deepEqual(scene.children, [city, courtyard]);
  assert.deepEqual(paint.defines, { INK: 1 });
  assert.equal(uniforms.uLaneShadow.value, null);

  const contours = activateLaneShadows(baked);
  assert.equal(contours.parent, scene);
  assert.equal(contours.userData.detailDepth, 68);
  assert.equal(paint.defines.LANE_SHADOW, 1);
  assert.equal(paint.uniforms.uLaneShadow.value, baked.shadow.texture);
  assert.equal(renders, 1);
});
