const { test, expect, ready, STARTUP } = require('./fixtures.cjs');

function neighbouringPairs(placements, distance) {
  let total = 0, repeated = 0;
  for (let i = 0; i < placements.length; i++) {
    const a = placements[i];
    for (let j = 0; j < i; j++) {
      const b = placements[j];
      if (Math.hypot(a.x - b.x, a.z - b.z) >= distance) continue;
      total++;
      if (a.variant === b.variant) repeated++;
    }
  }
  return { total, repeated };
}

test('neighbouring houses use different variants', async ({ page }) => {
  // The debug build exposes cityGround, whose core lots (real street blocks) are compared only with
  // their adjacent neighbours; every other house keeps the 16-unit neighbourhood rule.
  await page.goto('/?debug');
  await expect.poll(() => page.evaluate(() => window.__ready === true && !!window.__dbg), STARTUP).toBe(true);
  const houses = await page.evaluate(() => {
    const batches = new Set(), kinds = {}, core = window.__dbg.cityGround.coreLots;
    for (const mesh of window.__testScene.children) {
      const { authoredMatrices, cityVariant } = mesh.userData;
      if (!mesh.name.startsWith('City / ') || !authoredMatrices || batches.has(authoredMatrices)) continue;
      batches.add(authoredMatrices);
      const kind = mesh.name.slice('City / '.length);
      const placements = kinds[kind] ||= [];
      for (let i = 0; i < authoredMatrices.length; i += 16) {
        const x = authoredMatrices[i + 12], z = authoredMatrices[i + 14];
        const lot = core.find(l => Math.hypot(l.x - x, l.z - z) < .05);
        placements.push({ x, z, variant: cityVariant ?? kind, core: !!lot, scale: lot?.scale ?? 0 });
      }
    }
    return kinds;
  });
  expect(Object.fromEntries(Object.entries(houses).map(([kind, placements]) =>
    [kind, new Set(placements.map(p => p.variant)).size]))).toEqual({
    lane: 3, arcade: 3, apartment: 3, wharf: 2, highrise: 2, terrace_tower: 2, slab_tower: 2
  });
  let total = 0, repeated = 0;
  for (const placements of Object.values(houses)) {
    const pairs = neighbouringPairs(placements.filter(p => !p.core), 16);
    total += pairs.total;
    repeated += pairs.repeated;
  }
  expect(total).toBeGreaterThan(500);
  expect(repeated / total).toBeLessThan(.03);
  // Core lots: every same-kind core lot within 1.2 of a lot's own width shows a different variant.
  const adjacentPairs = [];
  for (const placements of Object.values(houses)) {
    const core = placements.filter(p => p.core);
    for (const a of core) for (const b of core)
      if (a !== b && Math.hypot(a.x - b.x, a.z - b.z) < 1.2 * 2 * 5.25 * a.scale) adjacentPairs.push([a, b]);
  }
  const repeats = adjacentPairs.filter(([a, b]) => a.variant === b.variant)
    .map(([a, b]) => [a.variant, +a.x.toFixed(2), +a.z.toFixed(2), +b.x.toFixed(2), +b.z.toFixed(2)]);
  expect(adjacentPairs.length).toBeGreaterThanOrEqual(100);
  expect(repeats).toEqual([]);
  for (const [name, x, z, radius] of [['Hankou', -50, -330, 62], ['Tanhualin', 3, -51, 48]]) {
    let pairs = 0, duplicates = 0;
    for (const placements of Object.values(houses)) {
      const local = placements.filter(p => !p.core && Math.hypot(p.x - x, p.z - z) < radius);
      const result = neighbouringPairs(local, 16);
      pairs += result.total;
      duplicates += result.repeated;
    }
    // The Tanhualin circle now lies mostly in the Wuchang core box: its core lots count as adjacent pairs.
    const inside = ([a]) => Math.hypot(a.x - x, a.z - z) < radius;
    expect(pairs + adjacentPairs.filter(inside).length, name).toBeGreaterThanOrEqual(10);
    expect(duplicates, name).toBe(0);
  }
});

test('trees load from the baked vegetation', async ({ page }) => {
  await ready(page);
  const baked = await page.evaluate(() => {
    const { children } = window.__testScene, variants = {};
    const sprigs = children.filter(mesh => mesh.name.startsWith('两岸近树纸本枝叶 · '));
    for (const mesh of children) {
      const tree = mesh.userData.vegetation;
      if (!mesh.isInstancedMesh || !tree) continue;
      const { species, part, variant } = tree;
      const parts = variants[variant ?? species] ||= { species, variant: variant ?? null, parts: {} };
      const levels = [mesh.geometry, mesh.userData.midGeometry, mesh.userData.farGeometry];
      parts.parts[part] = {
        instances: mesh.userData.authoredMatrices.length / 16,
        vertices: levels.map(geo => geo?.getAttribute('position').count ?? 0),
        pigmentAndWind: levels.every(geo => {
          const count = geo?.getAttribute('position').count;
          return count > 0 && ['color', 'windResponse'].every(name => geo.getAttribute(name)?.count === count);
        }),
        sprayCenters: levels.slice(0, 2).every(geo => {
          const count = geo?.getAttribute('position').count;
          return count > 0 && ['crownCenter', 'leafCenter'].every(name =>
            geo.getAttribute(name)?.count === count && geo.getAttribute(name).itemSize === 3);
        })
      };
    }
    return { variants, sprigs: sprigs.map(mesh => mesh.geometry.getAttribute('position').count) };
  });
  expect([...new Set(Object.values(baked.variants).map(tree => tree.species))].sort())
    .toEqual(['broadleaf', 'cherry', 'pine', 'redwood', 'willow']);
  for (const [key, tree] of Object.entries(baked.variants)) {
    expect(tree.variant, key).toBe(key);
    expect(Object.keys(tree.parts).sort(), key).toEqual(['foliage', 'wood']);
    expect(tree.parts.wood.instances, key).toBe(tree.parts.foliage.instances);
    for (const part of Object.values(tree.parts)) {
      expect(part.instances, key).toBeGreaterThan(0);
      expect(part.pigmentAndWind, key).toBe(true);
      const [near, mid, far] = part.vertices;
      expect(near, key).toBeGreaterThan(mid);
      expect(mid, key).toBeGreaterThan(far);
      expect(far, key).toBeGreaterThan(0);
    }
    expect(tree.parts.foliage.sprayCenters, key).toBe(true);
  }
  expect(baked.sprigs.length).toBeGreaterThan(0);
  expect(baked.sprigs.every(count => count > 0)).toBe(true);
});

test('near foliage carries brush stroke coordinates', async ({ page }) => {
  await ready(page);
  const foliage = await page.evaluate(() => window.__testScene.children
    .filter(mesh => mesh.userData.vegetation?.part === 'foliage')
    .map(mesh => {
      const { vegetation: { species, variant }, midGeometry, farGeometry } = mesh.userData;
      const detail = [mesh.geometry, midGeometry].map(geometry => {
        const vertices = geometry.getAttribute('position').count;
        const uv = geometry.getAttribute('uv');
        const stroke = geometry.getAttribute('strokeType');
        return {
          hasUV: uv?.itemSize === 2 && uv.count === vertices &&
            uv.array.every(value => value >= 0 && value <= 1),
          hasTypes: stroke?.itemSize === 1 && stroke.count === vertices,
          types: [...new Set(stroke?.array)].sort()
        };
      });
      return { species, variant, detail, farVertices: farGeometry.getAttribute('position').count };
    }));
  const strokeType = { broadleaf: 2, cherry: 2, pine: 3, redwood: 3, willow: 4 };
  expect(foliage).toHaveLength(15);
  for (const { species, variant, detail, farVertices } of foliage) {
    expect(farVertices, variant).toBe(36);
    for (const [tier, geometry] of detail.entries()) {
      expect(geometry, `${variant} / ${tier === 0 ? 'near' : 'mid'}`).toEqual({
        hasUV: true,
        hasTypes: true,
        types: [1, strokeType[species]]
      });
    }
  }
});

test('willow ribbons carry the canopy above sparse, flat ink beds', async ({ page }) => {
  await ready(page);
  const willows = await page.evaluate(() => window.__testScene.children
    .filter(mesh => mesh.userData.vegetation?.species === 'willow' && mesh.userData.vegetation.part === 'foliage')
    .flatMap(mesh => [mesh.geometry, mesh.userData.midGeometry].map(geometry => {
      const { strokeType, position, crownCenter } = geometry.attributes;
      const beds = new Map();
      let ribbonVertices = 0;
      for (let i = 0; i < strokeType.count; i++) {
        if (strokeType.getX(i) === 4) ribbonVertices++;
        if (strokeType.getX(i) !== 1) continue;
        const center = [crownCenter.getX(i), crownCenter.getY(i), crownCenter.getZ(i)].join(',');
        if (!beds.has(center)) beds.set(center, new THREE.Box3());
        beds.get(center).expandByPoint(new THREE.Vector3().fromBufferAttribute(position, i));
      }
      return {
        beds: beds.size,
        ribbonsPerBed: ribbonVertices / (4 * beds.size),
        flatBeds: [...beds.values()].filter(box => {
          const { x, y, z } = box.getSize(new THREE.Vector3());
          return y < Math.max(x, z);
        }).length / beds.size
      };
    })));
  expect(willows).toHaveLength(6);
  for (const [index, tree] of willows.entries()) {
    expect(tree.beds).toBeGreaterThan(0);
    expect(tree.beds).toBeLessThanOrEqual(21);
    expect(tree.flatBeds).toBeGreaterThan(.75);
    expect(tree.ribbonsPerBed).toBeGreaterThanOrEqual(index % 2 ? 12 : 48);
  }
});

test('close foliage softens depth contours only on visible leaf ink', async ({ page }) => {
  await page.setViewportSize({ width: 800, height: 600 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?debug');
  await page.waitForFunction(() => window.__ready && window.__dbg);
  const coverage = await page.evaluate(async () => {
    const { camera, controls } = __dbg;
    controls.minDistance = 2;
    camera.position.set(499.70, 12.50, 46.90);
    controls.target.set(506.15, 6.47, 51.0);
    controls.update();
    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    const print = window.__testInkPrint, renderer = window.__testRenderer;
    const leafMask = print.uniforms.leafMask;
    if (!leafMask?.value) return { masked: 0, lighter: 0, changedOutside: 0 };
    const texture = leafMask.value;
    const { width, height } = print.uniforms.drawing.value.image;
    const target = new THREE.WebGLRenderTarget(width, height, { depthBuffer: false });
    const lens = new THREE.Camera(), scene = new THREE.Scene();
    const maskMaterial = new THREE.MeshBasicMaterial({ map: texture });
    const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), maskMaterial);
    quad.frustumCulled = false;
    scene.add(quad);
    const read = material => {
      quad.material = material;
      const pixels = new Uint8Array(width * height * 4);
      renderer.setRenderTarget(target);
      renderer.render(scene, lens);
      renderer.readRenderTargetPixels(target, 0, 0, width, height, pixels);
      return pixels;
    };
    try {
      const mask = read(maskMaterial);
      const withMask = read(print);
      leafMask.value = null;
      const withoutMask = read(print);
      let masked = 0, lighter = 0, changedOutside = 0;
      for (let i = 0; i < mask.length; i += 4) {
        if (mask[i] > 127) {
          masked++;
          if (withMask[i] - withoutMask[i] > 4) lighter++;
        } else if (withMask[i] !== withoutMask[i] || withMask[i+1] !== withoutMask[i+1] || withMask[i+2] !== withoutMask[i+2]) {
          changedOutside++;
        }
      }
      return { masked, lighter, changedOutside };
    } finally {
      leafMask.value = texture;
      renderer.setRenderTarget(null);
      quad.geometry.dispose();
      maskMaterial.dispose();
      target.dispose();
    }
  });
  expect(coverage.masked).toBeGreaterThan(1_000);
  expect(coverage.lighter).toBeGreaterThan(300);
  expect(coverage.changedOutside).toBe(0);
});

test('each tree species grows in three variants', async ({ page }) => {
  await ready(page);
  const species = await page.evaluate(() => {
    const species = {};
    for (const mesh of window.__testScene.children) {
      const tree = mesh.userData.vegetation;
      if (!mesh.isInstancedMesh || tree?.part !== 'wood') continue;
      const { authoredMatrices } = mesh.userData;
      const placements = species[tree.species] ||= [];
      for (let i = 0; i < authoredMatrices.length; i += 16) {
        placements.push({ x: authoredMatrices[i + 12], z: authoredMatrices[i + 14], variant: tree.variant });
      }
    }
    return species;
  });
  expect(Object.fromEntries(Object.entries(species).map(([name, placements]) =>
    [name, new Set(placements.map(p => p.variant)).size]))).toEqual({
    broadleaf: 3, cherry: 3, pine: 3, redwood: 3, willow: 3
  });
  let total = 0, repeated = 0;
  for (const placements of Object.values(species)) {
    const pairs = neighbouringPairs(placements, 9);
    total += pairs.total;
    repeated += pairs.repeated;
  }
  expect(total).toBeGreaterThan(400);
  expect(repeated / total).toBeLessThan(.08);
});
