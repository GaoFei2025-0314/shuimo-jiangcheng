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
    // Old grid streets ({a, b, width} with no group or name) may not cross the masked part of a
    // core box, unless they also reach into a walk guard: those stay exactly as in the base build.
    const maskedStreets = cityGround.streets.filter(street => {
      const {group, a, b} = street;
      if (group || 'name' in street) return false;
      const length = Math.hypot(b.x - a.x, b.z - a.z), steps = Math.ceil(length / .5);
      let masked = false, guarded = false;
      for (let i = 0; i <= steps; i++) {
        const x = a.x + (b.x - a.x) * i / steps, z = a.z + (b.z - a.z) * i / steps;
        if (inGuard(cityGround.coreGuards, x, z)) guarded = true;
        else if (coreAreaAt(x, z)) masked = true;
      }
      return masked && !guarded;
    });
    return { stray: stray.length, masked: cityGround.coreMasked, lots: cityGround.districtLots.length,
      maskedStreets: maskedStreets.map(({a, b}) => [a.x, a.z, b.x, b.z]) };
  });
  expect(result.stray).toBe(0);
  expect(result.maskedStreets).toEqual([]);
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

// Recorded from the base build 6477df9: every City / instance and every unnamed street segment
// within 18 of a walk guard centre. Masking the core boxes must leave these untouched.
const BASE_GUARD_LOTS = [
  ["apartment_2", -246.47, -0.14],
  ["apartment_3", -215.01, -5.43],
  ["apartment_3", -67.02, 99.73],
  ["apartment", -228.64, -3.27],
  ["apartment", -230.45, -14.72],
  ["apartment", -240.52, 24.59],
  ["apartment", -242.97, 11.21],
  ["apartment", -40.09, 71.99],
  ["arcade_3", -20, 48],
  ["arcade_3", -53.24, 50.4],
  ["lane_2", -210.48, 6.88],
  ["lane_2", -24.77, 62.8],
  ["lane_2", -246.27, 51.02],
  ["lane_2", -56.55, 120.04],
  ["lane_3", -208.67, 18.34],
  ["lane_3", -29, 46],
  ["lane", -222.3, 20.5],
  ["lane", -224.11, 9.04],
  ["lane", -234.64, 48.7],
  ["lane", -34, 39.4],
  ["lane", -37.73, 58.08],
  ["lane", -59.58, 75.26],
  ["lane", -72.17, 112.68],
  ["lane", -72.55, 70.54],
  ["lane", -76.14, 123.58],
  ["wharf_2", -208.43, 42.13]
];
const BASE_GUARD_STREETS = [
  [-228.24, 15.56, -204.54, 11.81],
  [-234.58, -8.2, -210.88, -11.95],
  [-236.19, 42.38, -230.35, 41.03],
  [-238.85, 55.63, -227.16, 58.33],
  [-241.82, 18.02, -235.97, 16.67],
  [-247.44, -6.34, -241.59, -7.69],
  [-266.79, 49.44, -236.19, 42.38],
  [-272.41, 25.08, -241.82, 18.02],
  [-57.74, 42.59, -29.27, 54.99],
  [-82.8, 87.82, -60.24, 96.03],
  [-91.92, 111.67, -52.05, 127.85]
];

test('walk guards keep the base houses and streets exactly', async ({ page }) => {
  await debugReady(page);
  const head = await page.evaluate(() => {
    const { scene, cityGround } = window.__dbg, guards = cityGround.coreGuards, seen = new Set(), lots = [];
    const near = (x, z) => guards.some(g => Math.hypot(x - g.x, z - g.z) < g.r);
    const segment = (px, pz, a, b) => {
      const dx = b.x - a.x, dz = b.z - a.z;
      const t = Math.max(0, Math.min(1, ((px - a.x) * dx + (pz - a.z) * dz) / (dx * dx + dz * dz || 1)));
      return Math.hypot(px - a.x - dx * t, pz - a.z - dz * t);
    };
    for (const node of scene.children) {
      if (!node.isInstancedMesh || !node.name.startsWith('City / ')) continue;
      const variant = node.userData.cityVariant;
      if (seen.has(variant)) continue;
      seen.add(variant);
      const m = node.userData.authoredMatrices ?? node.instanceMatrix.array;
      for (let i = 0; i < node.count; i++) if (near(m[i*16+12], m[i*16+14])) lots.push([variant, m[i*16+12], m[i*16+14]]);
    }
    const streets = cityGround.streets.filter(s => !s.group && guards.some(g => segment(g.x, g.z, s.a, s.b) < g.r))
      .map(s => [s.a.x, s.a.z, s.b.x, s.b.z]);
    return { lots, streets };
  });
  const close = (a, b) => a.every((v, i) => Math.abs(v - b[i]) < .006);
  expect(head.lots.length).toBe(BASE_GUARD_LOTS.length);
  for (const [variant, ...at] of BASE_GUARD_LOTS)
    expect(head.lots.filter(([v, ...p]) => v === variant && close(at, p)).length, variant + ' ' + at).toBe(1);
  expect(head.streets.length).toBe(BASE_GUARD_STREETS.length);
  for (const street of BASE_GUARD_STREETS)
    expect(head.streets.filter(s => close(street, s)).length, String(street)).toBe(1);
});

test('open route ends inside the core boxes wait for the OSM streets', async ({ page }) => {
  await debugReady(page);
  const ends = await page.evaluate(() => window.__dbg.cityGround.coreRouteEnds);
  const slope = ends.filter(e => e.name === '蛇山脚坡街与首义街口');
  expect(slope).toHaveLength(1);
  expect(Math.hypot(slope[0].point.x - 71, slope[0].point.z - 50)).toBeLessThan(.05);
  expect(slope[0]).toMatchObject({ group: '武昌古城', material: 'Path' });
  expect(slope[0].width).toBeGreaterThan(0);
});
