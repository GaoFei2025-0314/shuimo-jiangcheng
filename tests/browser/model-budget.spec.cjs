const { test, expect, ready } = require('./fixtures.cjs');

test('scene stays within the triangle budget', async ({ page }) => {
  await ready(page);
  const { drawn, uploaded, landmarks, indexed } = await page.evaluate(() => {
    // Drawn counts every instance; uploaded counts each geometry buffer once.
    const triangles = mesh => (mesh.geometry.index?.count ?? mesh.geometry.attributes.position.count) / 3;
    const count = root => {
      const buffers = new Set();
      let drawn = 0, uploaded = 0;
      root.traverse(mesh => {
        if (!mesh.isMesh) return;
        drawn += triangles(mesh) * (mesh.isInstancedMesh ? mesh.count : 1);
        if (!buffers.has(mesh.geometry)) uploaded += triangles(mesh);
        buffers.add(mesh.geometry);
      });
      return { drawn, uploaded };
    };
    const landmarks = Object.fromEntries(['tower', 'bridge'].map(key =>
      [key, count(window.__testScene.children.find(node => node.userData.focus === key))]));
    const indexed = Object.fromEntries(['tower', 'bridge'].map(key => {
      const site = window.__testScene.children.find(node => node.userData.focus === key);
      let meshes = 0, withIndex = 0;
      site.traverse(mesh => {
        if (!mesh.isMesh) return;
        meshes++;
        if (mesh.geometry.index !== null) withIndex++;
      });
      return [key, { meshes, withIndex }];
    }));
    return { ...count(window.__testScene), landmarks, indexed };
  });
  expect(uploaded).toBeGreaterThan(0);
  expect(drawn).toBeLessThanOrEqual(1_500_000);
  // Repeated castings, trusses, piers, balusters, lamps and roof ornaments share uploaded geometry.
  expect(uploaded).toBeLessThanOrEqual(920_000);
  expect(landmarks.tower.uploaded).toBeLessThan(landmarks.tower.drawn * .85);
  expect(landmarks.bridge.uploaded).toBeLessThan(landmarks.bridge.drawn * .6);
  expect(indexed.tower.withIndex).toBeGreaterThanOrEqual(8);
  expect(indexed.bridge.withIndex).toBeGreaterThanOrEqual(10);
});

test('landmarks draw their fine level only close to the camera', async ({ page }) => {
  await ready(page);
  const levels = await page.evaluate(() => {
    const result = {};
    for (const key of ['tower', 'bridge']) {
      const site = window.__testScene.children.find(node => node.userData.focus === key);
      const detail = site.getObjectByProperty('isLOD', true);
      const near = detail.getObjectByName('近景细模'), far = detail.getObjectByName('远景简模');
      const eye = window.__testCamera.clone(), center = site.getWorldPosition(new THREE.Vector3());
      result[key] = [60, 900, 60].map(distance => {
        eye.position.copy(center).add(new THREE.Vector3(0, distance * .4, distance));
        eye.updateMatrixWorld();
        detail.update(eye);
        return [near.visible, far.visible, near.children.length > 0];
      });
    }
    return result;
  });
  for (const steps of Object.values(levels)) {
    expect(steps).toEqual([[true, false, true], [false, true, true], [true, false, true]]);
  }
});

test('each city house type stays within three times its baseline', async ({ page }) => {
  // Each house variant is split into instanced meshes by material. Count one of each batch.
  const baseline = {
    lane: 226,
    apartment: 220,
    arcade: 272,
    highrise: 168,
    slab_tower: 476,
    terrace_tower: 638,
    wharf: 120
  };
  await ready(page);
  const houses = await page.evaluate(() => {
    const totals = {};
    window.__testScene.traverse(mesh => {
      if (!mesh.isInstancedMesh || !mesh.name.startsWith('City / ')) return;
      const type = mesh.name.slice('City / '.length);
      const variant = mesh.userData.cityVariant ?? type;
      const groups = totals[type] ||= {};
      const vertices = mesh.geometry.index?.count ?? mesh.geometry.attributes.position.count;
      groups[variant] = (groups[variant] ?? 0) + vertices / 3;
    });
    return totals;
  });
  expect(Object.keys(houses).sort()).toEqual(Object.keys(baseline).sort());
  for (const [type, variants] of Object.entries(houses)) {
    for (const [variant, triangles] of Object.entries(variants)) {
      expect(triangles, variant).toBeGreaterThan(0);
      expect(triangles, variant).toBeLessThanOrEqual(3 * baseline[type]);
    }
  }
});
