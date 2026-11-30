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
      // Read every authored instance: node.count is only what the current view leaves visible.
      const count = node.userData.authoredMatrices ? m.length / 16 : node.count;
      for (let i = 0; i < count; i++) places.push([m[i*16+12], m[i*16+14]]);
    }
    return fitted.map(([x, z]) => places.filter(([px, pz]) => Math.hypot(px-x, pz-z) < .28).length);
  }, FITTED);
  // Every fitted roof keeps exactly one house. ([-218,29] is the riverfront home laid there; an
  // earlier version of this test read only the visible instance count and so missed it.)
  expect(counts).toEqual(FITTED.map(() => 1));
});

// A grid lot is "claimed" when its rectangle overlaps a STREETS lot grown by 1.0 (old houses win over
// core roads, which the web cut breaks around them); a grid street sample is claimed within
// w/2 + route w/2 + .3 of a STREETS route or 1.0 of a STREETS lot.
const CLAIM_SETUP = `
  const { cityGround, coreAreaAt, inGuard, STREETS } = window.__dbg;
  const WIDTH = { main: 3.3, street: 2.4, lane: 1.5, walk: 1.8 };
  const claimLots = [], claimRoutes = [];
  for (const layout of Object.values(STREETS)) {
    if (!layout) continue;
    for (const [, x, z, yaw, scale] of layout.lots)
      claimLots.push({ x, z, c: Math.cos(yaw), s: Math.sin(yaw), hw: 5.25 * scale, hd: 3.95 * scale });
    for (const { cls, points } of layout.routes)
      for (let i = 0; i < points.length - 1; i++)
        claimRoutes.push({ a: { x: points[i][0], z: points[i][1] }, b: { x: points[i + 1][0], z: points[i + 1][1] }, width: WIDTH[cls] });
  }
  const toSegment = (px, pz, a, b) => {
    const dx = b.x - a.x, dz = b.z - a.z;
    const t = Math.max(0, Math.min(1, ((px - a.x) * dx + (pz - a.z) * dz) / (dx * dx + dz * dz || 1)));
    return Math.hypot(px - a.x - dx * t, pz - a.z - dz * t);
  };
  const toRect = (px, pz, r) => {
    const dx = px - r.x, dz = pz - r.z;
    return Math.hypot(Math.max(0, Math.abs(r.c * dx - r.s * dz) - r.hw), Math.max(0, Math.abs(r.s * dx + r.c * dz) - r.hd));
  };
  const lotClaimed = rect => claimLots.some(o => Math.hypot(o.x - rect.x, o.z - rect.z) < 30 &&
      cityGround.rectsOverlap(rect, { ...o, hw: o.hw + 1, hd: o.hd + 1 }));
  const pointClaimed = (x, z, width) => claimLots.some(o => toRect(x, z, o) <= 1) ||
    claimRoutes.some(r => toSegment(x, z, r.a, r.b) < width / 2 + r.width / 2 + .3);
`;

test('claimed core ground is cleared of grid districts outside the walk guards', async ({ page }) => {
  await debugReady(page);
  const result = await page.evaluate(`(() => {${CLAIM_SETUP}
      const inside = cityGround.districtLots.filter(({x, z}) => coreAreaAt(x, z) && !inGuard(cityGround.coreGuards, x, z));
      const stray = inside.filter(({x, z, c, s, scale}) => lotClaimed({ x, z, c, s, hw: 5.25 * scale, hd: 3.95 * scale }));
      // Old grid streets ({a, b, width} with no group or name) may not pave claimed core ground,
      // unless they also reach into a walk guard: those stay exactly as in the base build.
      const claimedStreets = cityGround.streets.filter(street => {
        const {group, a, b, width} = street;
        if (group || 'name' in street) return false;
        const length = Math.hypot(b.x - a.x, b.z - a.z), steps = Math.ceil(length / .5);
        let claimed = false, guarded = false;
        for (let i = 0; i <= steps; i++) {
          const x = a.x + (b.x - a.x) * i / steps, z = a.z + (b.z - a.z) * i / steps;
          if (inGuard(cityGround.coreGuards, x, z)) guarded = true;
          else if (coreAreaAt(x, z) && pointClaimed(x, z, width)) claimed = true;
        }
        return claimed && !guarded;
      });
      return { stray: stray.map(({x, z}) => [x, z]), kept: inside.length, masked: cityGround.coreMasked,
        lots: cityGround.districtLots.length, claimedStreets: claimedStreets.map(({a, b}) => [a.x, a.z, b.x, b.z]) };
  })()`);
  expect(result.stray).toEqual([]);
  expect(result.claimedStreets).toEqual([]);
  expect(result.masked).toBeGreaterThan(0);
  // Old houses stay where the new layout leaves the ground empty.
  expect(result.kept).toBeGreaterThan(0);
  expect(result.lots).toBeGreaterThan(100);
});

// Houses (any City / instance) by centre, every authored instance once.
const HOUSE_CENTRES = `
  const houses = [], seenVariants = new Set();
  for (const node of window.__dbg.scene.children) {
    if (!node.isInstancedMesh || !node.name.startsWith('City / ')) continue;
    const variant = node.userData.cityVariant;
    if (seenVariants.has(variant)) continue;
    seenVariants.add(variant);
    const m = node.userData.authoredMatrices ?? node.instanceMatrix.array;
    const count = node.userData.authoredMatrices ? m.length / 16 : node.count;
    for (let i = 0; i < count; i++) houses.push({ x: m[i*16+12], z: m[i*16+14] });
  }
`;

test('the Wuchang riverside under the tower keeps its houses', async ({ page }) => {
  await debugReady(page);
  // The repeat-tower-lanes foreground: camera (25, 86) looking at (-13, 45). The window follows that
  // pose (x -30..25, z 30..90); the brief's x -60..10, z 40..110 lies mostly behind the walk guards
  // on the left of the frame and only ever held 5 houses outside them (all kept now).
  const count = await page.evaluate(`(() => {${HOUSE_CENTRES}
    const { cityGround, inGuard } = window.__dbg;
    return houses.filter(({x, z}) => x >= -30 && x <= 25 && z >= 30 && z <= 90 && !inGuard(cityGround.coreGuards, x, z)).length;
  })()`);
  expect(count).toBeGreaterThanOrEqual(6);
});

test('short core roads always have a house nearby', async ({ page }) => {
  await debugReady(page);
  const result = await page.evaluate(`(() => {${HOUSE_CENTRES}
    const { cityGround } = window.__dbg;
    const toSegment = (px, pz, a, b) => {
      const dx = b.x - a.x, dz = b.z - a.z;
      const t = Math.max(0, Math.min(1, ((px - a.x) * dx + (pz - a.z) * dz) / (dx * dx + dz * dz || 1)));
      return Math.hypot(px - a.x - dx * t, pz - a.z - dz * t);
    };
    // Each drawn core road piece: its coreRoutes segments share a piece id. Connectors are exempt:
    // they close a hand route's open end, so they stay even with no house beside them.
    const pieces = new Map(), unnumbered = cityGround.coreRoutes.filter(r => !Number.isInteger(r.piece)).length;
    for (const r of cityGround.coreRoutes) {
      if (!pieces.has(r.piece)) pieces.set(r.piece, { width: r.width, segments: [] });
      pieces.get(r.piece).segments.push(r);
    }
    const bare = [];
    for (const [id, { width, segments }] of pieces) {
      const length = segments.reduce((sum, { a, b }) => sum + Math.hypot(b.x - a.x, b.z - a.z), 0);
      if (length >= 15) continue;
      const reach = width / 2 + 7;
      if (!houses.some(h => segments.some(({ a, b }) => toSegment(h.x, h.z, a, b) < reach)))
        bare.push([String(id), +segments[0].a.x.toFixed(1), +segments[0].a.z.toFixed(1), +length.toFixed(1)]);
    }
    return { unnumbered, pieces: pieces.size, bare };
  })()`);
  expect(result.unnumbered).toBe(0);
  expect(result.pieces).toBeGreaterThan(20);
  expect(result.bare).toEqual([]);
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
// The three riverfront homes at the end were missed by the first recording, which read only the
// visible instance count; they stand in the base build at 6b58afd as well.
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
  ["wharf_2", -208.43, 42.13],
  ["lane", -218, 29],
  ["lane_3", -61, 107],
  ["lane_2", -222, 45]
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
      const count = node.userData.authoredMatrices ? m.length / 16 : node.count;
      for (let i = 0; i < count; i++) if (near(m[i*16+12], m[i*16+14])) lots.push([variant, m[i*16+12], m[i*16+14]]);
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

const CORE_KEYS = ['hankou', 'wuchang', 'hanyang'];

test('core houses face a street', async ({ page }) => {
  await debugReady(page);
  const share = await page.evaluate(keys => {
    const { cityGround } = window.__dbg, routes = cityGround.coreRoutes;
    const toSegment = (px, pz, a, b) => {
      const dx = b.x - a.x, dz = b.z - a.z;
      const t = Math.max(0, Math.min(1, ((px - a.x) * dx + (pz - a.z) * dz) / (dx * dx + dz * dz || 1)));
      return Math.hypot(px - a.x - dx * t, pz - a.z - dz * t);
    };
    return Object.fromEntries(keys.map(key => {
      const lots = cityGround.coreLots.filter(lot => lot.area === key);
      const facing = lots.filter(({ x, z, c, s, scale }) => {
        const fx = x + s * 3.95 * scale, fz = z + c * 3.95 * scale;
        let best = null, distance = Infinity;
        for (const route of routes) {
          const d = toSegment(fx, fz, route.a, route.b);
          if (d < distance) { distance = d; best = route; }
        }
        if (!best) return false;
        const dx = best.b.x - best.a.x, dz = best.b.z - best.a.z, length = Math.hypot(dx, dz) || 1;
        return distance <= best.width / 2 + 1.2 && Math.abs((s * dx + c * dz) / length) <= .259;
      });
      return [key, lots.length ? facing.length / lots.length : 0];
    }));
  }, CORE_KEYS);
  for (const key of CORE_KEYS) expect(share[key], key).toBeGreaterThanOrEqual(.85);
});

test('core houses stay off every road', async ({ page }) => {
  await debugReady(page);
  const hits = await page.evaluate(() => {
    const { cityGround } = window.__dbg, hits = [];
    for (const { x, z, c, s, scale } of cityGround.coreLots) {
      const rect = { x, z, c, s, hw: 5.25 * scale, hd: 3.95 * scale };
      for (const street of cityGround.streets) {
        if (Math.hypot(street.a.x - x, street.a.z - z) > 60 && Math.hypot(street.b.x - x, street.b.z - z) > 60) continue;
        const d = cityGround.rectToSegment(rect, street.a, street.b);
        if (d < street.width / 2) hits.push([x, z, street.name ?? '', +d.toFixed(2)]);
      }
    }
    return hits;
  });
  expect(hits).toEqual([]);
});

test('core lots stand on flat land', async ({ page }) => {
  await debugReady(page);
  const bad = await page.evaluate(() => {
    const { cityGround, onLand, terrainTop, LAND_Y } = window.__dbg, bad = [];
    for (const { x, z, c, s, scale } of cityGround.coreLots) {
      for (const [u, v] of [[-1, -1], [-1, 1], [1, -1], [1, 1]]) {
        const pu = u * 5.25 * scale, pv = v * 3.95 * scale;
        const px = x + c * pu + s * pv, pz = z - s * pu + c * pv;
        if (!onLand(px, pz) || terrainTop(px, pz) > LAND_Y + .48) { bad.push([x, z]); break; }
      }
    }
    return bad;
  });
  expect(bad).toEqual([]);
});

test('core density stays in range', async ({ page }) => {
  await debugReady(page);
  const counts = await page.evaluate(keys => {
    const lots = window.__dbg.cityGround.coreLots;
    return Object.fromEntries(keys.map(key => [key, lots.filter(lot => lot.area === key).length]));
  }, CORE_KEYS);
  const minimum = { hankou: 60, wuchang: 60, hanyang: 30 };
  for (const key of CORE_KEYS) {
    expect(counts[key], key).toBeGreaterThanOrEqual(minimum[key]);
    expect(counts[key], key).toBeLessThanOrEqual(320);
  }
  expect(counts.hankou + counts.wuchang + counts.hanyang).toBeLessThanOrEqual(750);
});

test('core roads avoid guards and approaches', async ({ page }) => {
  await debugReady(page);
  const result = await page.evaluate(() => {
    const { cityGround, inGuard, roadAt, approachHalfWidth } = window.__dbg, bad = [];
    for (const { a, b } of cityGround.coreRoutes) {
      for (const p of [a, b, { x: (a.x + b.x) / 2, z: (a.z + b.z) / 2 }]) {
        if (inGuard(cityGround.coreGuards, p.x, p.z) || (roadAt(p.x, p.z)?.distance ?? Infinity) < approachHalfWidth + .85)
          bad.push([p.x, p.z]);
      }
    }
    return { routes: cityGround.coreRoutes.length, bad };
  });
  expect(result.routes).toBeGreaterThan(100);
  expect(result.bad).toEqual([]);
});

test('the open 蛇山 route end joins the core streets', async ({ page }) => {
  await debugReady(page);
  const joined = await page.evaluate(() => {
    const { cityGround } = window.__dbg, name = '蛇山脚坡街与首义街口';
    // The original route ends at (71, 50); a connector starts there.
    return cityGround.streets.filter(s => s.name === name && Math.hypot(s.a.x - 71, s.a.z - 50) < .05).length;
  });
  expect(joined).toBeGreaterThan(0);
});

test('open route ends join a surviving core street', async ({ page }) => {
  await debugReady(page);
  const result = await page.evaluate(() => {
    const { cityGround } = window.__dbg;
    const nearest = p => {
      let best = { distance: Infinity, width: 0 };
      for (const { a, b, width } of cityGround.coreRoutes) {
        const dx = b.x - a.x, dz = b.z - a.z;
        const t = Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.z - a.z) * dz) / (dx * dx + dz * dz || 1)));
        const distance = Math.hypot(p.x - a.x - dx * t, p.z - a.z - dz * t);
        if (distance < best.distance) best = { distance, width };
      }
      return best;
    };
    const widthOf = name => cityGround.coreRouteEnds.find(e => e.name === name)?.width ?? 0;
    // Every connector's far end lies on some core street (within both half widths).
    const dangling = cityGround.coreConnectors.map(c => {
      const { distance, width } = nearest(c.to);
      return { name: c.name, distance: +distance.toFixed(2), limit: +(widthOf(c.name) / 2 + width / 2).toFixed(2) };
    }).filter(({ distance, limit }) => distance > limit);
    // Every waiting route end with a core street within 30 got a connector (ends already on one need none).
    const open = cityGround.coreRouteEnds.filter(({ point, name }) => {
      const { distance } = nearest(point);
      return distance < 30 && distance >= .15 && !cityGround.coreConnectors.some(c =>
        c.name === name && Math.hypot(c.from.x - point.x, c.from.z - point.z) < .05);
    }).map(({ name, point }) => [name, +point.x.toFixed(1), +point.z.toFixed(1)]);
    return { connectors: cityGround.coreConnectors.length, dangling, open };
  });
  expect(result.connectors).toBeGreaterThan(0);
  expect(result.dangling).toEqual([]);
  expect(result.open).toEqual([]);
});

test('web core lots stay close to the offline layout', async ({ page }) => {
  await debugReady(page);
  const ratios = await page.evaluate(keys => {
    const { cityGround, STREETS } = window.__dbg;
    return Object.fromEntries(keys.map(key => [key,
      cityGround.coreLots.filter(lot => lot.area === key).length / STREETS[key].lots.length]));
  }, CORE_KEYS);
  for (const key of CORE_KEYS) expect(ratios[key], key).toBeGreaterThanOrEqual(.85);
});

test('core routes never run alongside a protected street or riverfront walk', async ({ page }) => {
  await debugReady(page);
  const runs = await page.evaluate(() => {
    const { cityGround } = window.__dbg, cos30 = Math.cos(Math.PI / 6);
    const connector = ({ a, b, name }) => cityGround.coreConnectors.some(c => c.name === name && [a, b].every(p => {
      const dx = c.to.x - c.from.x, dz = c.to.z - c.from.z;
      const t = Math.max(0, Math.min(1, ((p.x - c.from.x) * dx + (p.z - c.from.z) * dz) / (dx * dx + dz * dz || 1)));
      return Math.hypot(p.x - c.from.x - dx * t, p.z - c.from.z - dz * t) < .05;
    }));
    const others = [...new Set([...cityGround.streets, ...cityGround.riverfrontPaths])]
      .filter(s => !s.group?.endsWith('真实街区') && !connector(s));
    const along = ({ a, b, width }) => {
      const p = { x: (a.x + b.x) / 2, z: (a.z + b.z) / 2 }, ux = b.x - a.x, uz = b.z - a.z, lu = Math.hypot(ux, uz) || 1;
      return others.some(o => {
        if (Math.hypot(o.a.x - p.x, o.a.z - p.z) > 40 && Math.hypot(o.b.x - p.x, o.b.z - p.z) > 40) return false;
        const dx = o.b.x - o.a.x, dz = o.b.z - o.a.z, length = Math.hypot(dx, dz);
        if (length < 1e-6 || Math.abs(ux * dx + uz * dz) / (lu * length) < cos30) return false;
        const t = Math.max(0, Math.min(1, ((p.x - o.a.x) * dx + (p.z - o.a.z) * dz) / (length * length)));
        return Math.hypot(p.x - o.a.x - dx * t, p.z - o.a.z - dz * t) < width / 2 + o.width / 2;
      });
    };
    // coreRoutes come in laid order, so a continuous run is consecutive segments that share an end.
    const long = [];
    let run = 0, start = null, previous = null;
    for (const route of cityGround.coreRoutes) {
      const joined = previous && Math.hypot(previous.b.x - route.a.x, previous.b.z - route.a.z) < 1e-6;
      if (!joined) run = 0;
      if (along(route)) {
        if (!run) start = route.a;
        run += Math.hypot(route.b.x - route.a.x, route.b.z - route.a.z);
        if (run > 2) long.push([+start.x.toFixed(1), +start.z.toFixed(1), route.cls, +run.toFixed(2)]);
      } else run = 0;
      previous = route;
    }
    return long;
  });
  expect(runs).toEqual([]);
});

const FURNITURE = ['walls', 'gates', 'lamps'];

test('furniture stays within budget', async ({ page }) => {
  await debugReady(page);
  const result = await page.evaluate(kinds => {
    const { scene } = window.__dbg, meshes = {};
    for (const kind of kinds) {
      const found = scene.children.filter(node => node.name === 'City furniture / ' + kind);
      meshes[kind] = found.map(node => {
        const vertices = node.geometry.index?.count ?? node.geometry.attributes.position.count;
        return { instanced: !!node.isInstancedMesh, triangles: vertices / 3, count: node.count };
      });
    }
    const plazas = scene.children.filter(node => node.name === 'City furniture / plazas')
      .map(node => node.userData.landscapeSurface?.group);
    return { meshes, plazas };
  }, FURNITURE);
  let total = 0;
  for (const kind of FURNITURE) {
    expect(result.meshes[kind], kind).toHaveLength(1);
    const [{ instanced, triangles, count }] = result.meshes[kind];
    expect(instanced, kind).toBe(true);
    expect(count, kind).toBeGreaterThan(0);
    total += triangles * count;
  }
  expect(result.meshes.lamps[0].triangles).toBeLessThanOrEqual(24);
  expect(total).toBeLessThanOrEqual(40000);
  expect(result.plazas.length).toBeGreaterThan(0);
  for (const group of result.plazas) expect(group).toMatch(/真实街区$/);
});

test('furniture keeps off roads, approaches and guards', async ({ page }) => {
  await debugReady(page);
  const bad = await page.evaluate(() => {
    const { scene, cityGround, roadAt, approachHalfWidth, inGuard } = window.__dbg, bad = [];
    const toSegment = (px, pz, a, b) => {
      const dx = b.x - a.x, dz = b.z - a.z;
      const t = Math.max(0, Math.min(1, ((px - a.x) * dx + (pz - a.z) * dz) / (dx * dx + dz * dz || 1)));
      return Math.hypot(px - a.x - dx * t, pz - a.z - dz * t);
    };
    const check = (kind, x, z) => {
      const reasons = [];
      if (cityGround.occupied(x, z, 0)) reasons.push('house');
      if (cityGround.streets.some(s => toSegment(x, z, s.a, s.b) < s.width / 2)) reasons.push('street');
      if ((roadAt(x, z)?.distance ?? Infinity) < approachHalfWidth + .85) reasons.push('approach');
      if (inGuard(cityGround.coreGuards, x, z)) reasons.push('guard');
      if (reasons.length) bad.push([kind, +x.toFixed(2), +z.toFixed(2), ...reasons]);
    };
    const matrix = new THREE.Matrix4(), at = new THREE.Vector3();
    for (const kind of ['lamps', 'gates', 'walls']) {
      const mesh = scene.getObjectByName('City furniture / ' + kind);
      for (let i = 0; i < mesh.count; i++) {
        mesh.getMatrixAt(i, matrix);
        if (kind !== 'walls') { at.setFromMatrixPosition(matrix); check(kind, at.x, at.z); continue; }
        // A wall segment is a unit box stretched along local x: check its centre line.
        for (const u of [-.5, -.25, 0, .25, .5]) {
          at.set(u, 0, 0).applyMatrix4(matrix);
          check(kind, at.x, at.z);
        }
      }
    }
    return bad;
  });
  expect(bad).toEqual([]);
});

test('lamps line the main streets', async ({ page }) => {
  await debugReady(page);
  const counts = await page.evaluate(keys => {
    const { cityGround } = window.__dbg;
    const lamps = cityGround.coreFurniture?.lamps ?? [];
    return Object.fromEntries(keys.map(key => [key, lamps.filter(lamp => lamp.area === key).length]));
  }, CORE_KEYS);
  for (const key of CORE_KEYS) expect(counts[key], key).toBeGreaterThanOrEqual(20);
});
