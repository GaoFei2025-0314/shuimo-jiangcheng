const { test, expect, STARTUP } = require('./fixtures.cjs');

async function debugReady(page) {
  await page.goto('/?debug');
  await expect.poll(() => page.evaluate(() => window.__ready === true && !!window.__dbg), STARTUP).toBe(true);
}

// Same coordinates as fittedRoofs in src/04-scene.js.
const FITTED = [[-218,29], [-222.30,20.50], [-234.64,48.70], [-224.11,9.04],
  [-59.58,75.26], [-37.73,58.08], [-72.17,112.68], [-76.14,123.58],
  [-240.52,24.59], [-242.97,11.21], [-40.09,71.99], [-228.64,-3.27]];
// Camera positions of the eight walk views in src/05-runtime.js.
const WALK_EYES = [[-211,34], [-226.45,28.45], [-238.1,39.15], [-205.3,35.1],
  [-68.2,85], [-46.45,79.75], [-29,53], [-66,84.4]];

test('fitted walk houses keep their places', async ({ page }) => {
  await debugReady(page);
  const counts = await page.evaluate(fitted => {
    const { scene } = window.__dbg, seen = new Set(), places = [];
    for (const node of scene.children) {
      if (!node.isInstancedMesh || !/^City \/ (lane|apartment)/.test(node.name)) continue;
      const variant = node.userData.cityVariant;
      if (seen.has(variant)) continue;
      seen.add(variant);
      const m = node.userData.authoredMatrices ?? node.instanceMatrix.array;
      for (let i = 0; i < node.count; i++) places.push([m[i*16+12], m[i*16+14]]);
    }
    return fitted.map(([x, z]) => places.filter(([px, pz]) => Math.hypot(px-x, pz-z) < .28).length);
  }, FITTED);
  // [-218,29] is already refused on main: the 汉阳鹦鹉洲桥头接岸步道 riverfront walk reserves its spot.
  // The mask must not change that baseline, so every other fitted roof keeps exactly one house.
  expect(counts).toEqual(FITTED.map((_, i) => i === 0 ? 0 : 1));
});

test('core boxes are cleared of grid districts outside the walk guards', async ({ page }) => {
  await debugReady(page);
  const result = await page.evaluate(() => {
    const { cityGround, coreAreaAt, inGuard } = window.__dbg;
    const stray = cityGround.districtLots.filter(({x, z}) => coreAreaAt(x, z) && !inGuard(cityGround.coreGuards, x, z));
    return { stray: stray.length, masked: cityGround.coreMasked, lots: cityGround.districtLots.length };
  });
  expect(result.stray).toBe(0);
  expect(result.masked).toBeGreaterThan(50);
  expect(result.lots).toBeGreaterThan(100);
});

test('guards cover every walk view', async ({ page }) => {
  await debugReady(page);
  const covered = await page.evaluate(eyes => {
    const { cityGround, inGuard } = window.__dbg;
    return eyes.map(([x, z]) => inGuard(cityGround.coreGuards, x, z));
  }, WALK_EYES);
  expect(covered).toEqual(WALK_EYES.map(() => true));
});

test('tight placement packs rectangles that the round check would refuse', async ({ page }) => {
  await debugReady(page);
  const result = await page.evaluate(() => {
    const { cityGround } = window.__dbg, { rectsOverlap, rectToSegment, tightClear, occupied } = cityGround;
    const rect = (x, z, yaw, hw = 2, hd = 1) => ({ x, z, c: Math.cos(yaw), s: Math.sin(yaw), hw, hd });
    const sat = {
      touching: rectsOverlap(rect(0, 0, 0), rect(4.04, 0, 0), .05),
      gapped: rectsOverlap(rect(0, 0, 0), rect(4.06, 0, 0), .05),
      rotated: rectsOverlap(rect(0, 0, 0), rect(3.2, 0, Math.PI / 4), .05),
      rotatedApart: rectsOverlap(rect(0, 0, 0), rect(4.2, 2.6, Math.PI / 4), .05)
    };
    const seg = {
      through: rectToSegment(rect(0, 0, 0), {x: -5, z: 0}, {x: 5, z: 0}),
      above: rectToSegment(rect(0, 0, 0), {x: -5, z: 3}, {x: 5, z: 3}),
      corner: rectToSegment(rect(0, 0, 0), {x: 5, z: 4}, {x: 5, z: 9})
    };
    // Probe next to existing district lots: tight accepts some spots the round check refuses.
    let looser = 0, onTop = 0;
    for (const {x, z, c, s, scale} of cityGround.districtLots) {
      const yaw = Math.atan2(s, c), step = 2 * 5.25 * scale + .1;
      if (occupied(x, z, 0) && tightClear(x, z, yaw, scale)) onTop++;
      for (const side of [-1, 1]) {
        const px = x + side * c * step, pz = z - side * s * step;
        if (tightClear(px, pz, yaw, scale) && occupied(px, pz, Math.hypot(5.25, 3.95) * scale + .24)) looser++;
      }
    }
    return { sat, seg, looser, onTop };
  });
  expect(result.sat).toEqual({ touching: true, gapped: false, rotated: true, rotatedApart: false });
  expect(result.seg.through).toBe(0);
  expect(result.seg.above).toBeCloseTo(2, 5);
  expect(result.seg.corner).toBeCloseTo(Math.hypot(3, 3), 5);
  expect(result.onTop).toBe(0);
  expect(result.looser).toBeGreaterThan(0);
});
