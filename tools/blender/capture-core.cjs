// Capture the avoidance context of the three core street areas for tools/blender/streetgeo.py.
// Reads the built dist/index.html like capture-city.cjs and writes output/osm/core-context.json.
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { webkit } = require('@playwright/test');
const { scripts } = require('../../tests/browser/fixtures.cjs');
const root = path.resolve(__dirname, '../..');
const out = path.join(root, 'output/osm');

function capture() {
  const { scene, cityGround, onLand, roadAt, approachHalfWidth, terrainTop, LAND_Y, CORE_BOXES } = window.__dbg;
  const round = v => Math.round(v * 1000) / 1000;
  const boxes = cityGround.landmarkBoxes;
  const landmarkAt = (x, z) => boxes.some(b => x > b.min.x && x < b.max.x && z > b.min.z && z < b.max.z);
  const pack = bytes => {
    let binary = '';
    for (let i = 0; i < bytes.length; i += 8192) binary += String.fromCharCode(...bytes.subarray(i, i + 8192));
    return btoa(binary);
  };
  const areas = {}, grid = {};
  for (const [key, box] of Object.entries(CORE_BOXES)) {
    areas[key] = { x0: round(box.x0), z0: round(box.z0), x1: round(box.x1), z1: round(box.z1) };
    const x0 = Math.floor(box.x0), z0 = Math.floor(box.z0);
    const w = Math.ceil(box.x1) - x0, h = Math.ceil(box.z1) - z0;
    const flags = new Uint8Array(w * h);
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const x = x0 + i + .5, z = z0 + j + .5;
      const approach = roadAt(x, z);
      flags[j * w + i] = (onLand(x, z) ? 1 : 0) | (landmarkAt(x, z) ? 2 : 0) |
        (approach && approach.distance < approachHalfWidth + .85 ? 4 : 0) |
        (terrainTop(x, z) > LAND_Y + .48 ? 8 : 0);
    }
    grid[key] = { x0, z0, w, h, cell: 1, flags: pack(flags) };
  }
  // Hand-drawn main streets bound the OSM blocks; every other grouped or riverfront path is only avoided.
  const HAND_GROUPS = new Set(['汉阳两桥街道', '武昌两桥街道', '武昌内陆街廊', '汉口商埠', '武昌古城']);
  const seg = ({ a, b, width }) => ({ a: [round(a.x), round(a.z)], b: [round(b.x), round(b.z)], width: round(width) });
  // The core streets laid from STREETS (and the connectors to them) are the layout's own output: leave them out.
  const onConnector = ({ a, b, name }) => (cityGround.coreConnectors ?? []).some(c => c.name === name &&
    [a, b].every(p => {
      const dx = c.to.x - c.from.x, dz = c.to.z - c.from.z, l2 = dx * dx + dz * dz || 1;
      const t = Math.max(0, Math.min(1, ((p.x - c.from.x) * dx + (p.z - c.from.z) * dz) / l2));
      return Math.hypot(p.x - c.from.x - dx * t, p.z - c.from.z - dz * t) < .05;
    }));
  const streets = cityGround.streets.filter(s => !s.group?.endsWith('真实街区') && !onConnector(s));
  const hand = streets.filter(s => HAND_GROUPS.has(s.group) && !s.riverfront);
  const handStreets = hand.map(s => ({ ...seg(s), group: s.group }));
  const handSet = new Set(hand);
  const avoidPaths = [...new Set([...streets, ...cityGround.riverfrontPaths])]
    .filter(s => !handSet.has(s) && (s.group || s.riverfront)).map(seg);
  const handGroups = {};
  for (const s of hand) handGroups[s.group] = (handGroups[s.group] || 0) + 1;
  // Towers keep a wide pad offline; every other web house outside the core layout is an obstacle
  // with only the tight 0.05 gap. Core lots are left out by position, so the capture works on a
  // build that already lays them. Every web house is a City / instance (buildLot is the only
  // writer of the occupancy cells), so no hand-fitted house is missed.
  const spot = (x, z) => Math.round(x * 100) + ',' + Math.round(z * 100);   // instance matrices are float32
  const core = new Set(cityGround.coreLots.map(({ x, z }) => spot(x, z)));
  const towers = [], obstacles = [], seen = new Set();
  let coreFound = 0;
  for (const node of scene.children) {
    if (!node.isInstancedMesh || !node.name.startsWith('City / ')) continue;
    const variant = node.userData.cityVariant ?? node.name.slice(7);
    if (seen.has(variant)) continue; // every material of a prototype shares the lot transforms
    seen.add(variant);
    const tower = /^City \/ (highrise|terrace_tower|slab_tower)/.test(node.name);
    // authoredMatrices holds every placed instance; node.count is only what the view leaves visible.
    const m = node.userData.authoredMatrices ?? node.instanceMatrix.array;
    const count = node.userData.authoredMatrices ? m.length / 16 : node.count;
    for (let i = 0; i < count; i++) {
      const e = m.subarray ? m.subarray(i * 16, i * 16 + 16) : m.slice(i * 16, i * 16 + 16);
      if (core.has(spot(e[12], e[14]))) { coreFound++; continue; }
      const scale = Math.hypot(e[0], e[2]), yaw = Math.atan2(-e[2], e[0]);
      const rect = { x: round(e[12]), z: round(e[14]), c: round(Math.cos(yaw)), s: round(Math.sin(yaw)),
        hw: round(5.25 * scale), hd: round(3.95 * scale) };
      (tower ? towers : obstacles).push(rect);
    }
  }
  const guards = cityGround.coreGuards.map(({ x, z, r }) => ({ x, z, r }));
  return { areas, grid, handStreets, avoidPaths, towers, obstacles, guards, coreMasked: cityGround.coreMasked, handGroups,
    coreSkipped: coreFound, coreLots: cityGround.coreLots.length };
}

(async () => {
  const browser = await webkit.launch();
  try {
    const page = await browser.newPage({ reducedMotion: 'reduce', viewport: { width: 960, height: 650 } });
    await page.route(/https:\/\/(cdnjs\.cloudflare\.com|cdn\.jsdelivr\.net)\//, route => {
      const file = scripts[new URL(route.request().url()).pathname.split('/').pop()];
      return file ? route.fulfill({ body: fs.readFileSync(path.join(root, 'node_modules', file)),
        contentType: 'text/javascript' }) : route.abort();
    });
    await page.route(/https:\/\/fonts\./, route => route.fulfill({ body: '', contentType: 'text/css' }));
    await page.goto(pathToFileURL(path.join(root, 'dist/index.html')).href + '?debug');
    await page.waitForFunction(() => window.__ready && window.__dbg, null, { timeout: 60000 });
    if (!await page.evaluate(() => !!window.__dbg.CORE_BOXES && !!window.__dbg.cityGround.landmarkBoxes))
      throw new Error('Core-area hooks missing. Rebuild dist/index.html before capture.');
    const { coreMasked, handGroups, coreSkipped, coreLots, ...context } = await page.evaluate(capture);
    if (coreSkipped !== coreLots) throw new Error(`Matched ${coreSkipped} of ${coreLots} core lots among the City instances.`);
    if (context.handStreets.length < 10 || Object.keys(handGroups).length !== 5 || !context.avoidPaths.length || context.towers.length < 15 || !context.guards.length)
      throw new Error('Too few hand streets, towers or guards in the captured map.');
    for (const [key, g] of Object.entries(context.grid)) {
      const bytes = Buffer.from(g.flags, 'base64');
      const land = bytes.reduce((n, f) => n + (f & 1), 0);
      console.log(`${key}: grid ${g.w}x${g.h} at (${g.x0}, ${g.z0}), ${(100 * land / bytes.length).toFixed(1)}% land`);
    }
    console.log('handStreets by group', JSON.stringify(handGroups));
    console.log(`handStreets ${context.handStreets.length}, avoidPaths ${context.avoidPaths.length}, towers ${context.towers.length}, obstacles ${context.obstacles.length} (core lots left out ${coreSkipped}), ` +
      `guards ${context.guards.length}, masked district lots ${coreMasked}`);
    fs.mkdirSync(out, { recursive: true });
    fs.writeFileSync(path.join(out, 'core-context.json'), JSON.stringify(context));
    console.log('Wrote ' + path.relative(root, path.join(out, 'core-context.json')));
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
