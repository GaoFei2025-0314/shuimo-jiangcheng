// Exercise the map's actual core placement loop without a browser or a renderer.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { compileFunction } = require('node:vm');

const source = readFileSync(join(__dirname, '../src/04-streets.js'), 'utf8');
const prepare = compileFunction(source + '\nreturn buildCoreStreets;', ['STREETS', 'geo', 'cityGround']);
const lotAt = (x, z = -3.72) => ['lane', x, z, 0, .5, .8];
function place(refused, reserveLots) {
  const routes = [{ cls: 'street', points: [[0, 0], [100, 0]] }];
  const lots = [lotAt(5), lotAt(15), lotAt(25)];
  const streets = [], placed = [], calls = [];
  const ground = {
    coreLots: [], riverfrontPaths: [], coreRouteEnds: [],
    landmarkBoxes: [{ min: { x: 34, z: -4 }, max: { x: 36, z: -3 } }]
  };
  const run = prepare({ hankou: { routes, lots, reserveLots } }, (x, z) => ({ x, z }), ground);
  run({
    streets, guards: [{ x: 45, z: -4, r: 2 }],
    route({ points, width }) {
      for (let i = 1; i < points.length; i++) streets.push({ a: points[i - 1], b: points[i], width });
    },
    occupied: () => false, roadAt: () => null, lastPaving: () => null,
    houseCentres: () => placed, explain: x => refused.get(x),
    lot(kind, point, yaw, scale, height, options) {
      assert.equal(options.tight, true);
      calls.push(point.x);
      if (refused.has(point.x)) return false;
      placed.push(point);
      return true;
    }
  });
  assert.deepEqual(ground.coreLots.map(({ x, z }) => ({ x, z })), placed);
  assert.equal(ground.coreRejects.hankou.placed, placed.length);
  assert.equal(ground.coreRejects.hankou.offline, lots.length);
  return { calls, positions: placed.map(p => p.x), rejects: ground.coreRejects.hankou };
}

test('only landmark refusals can use spare frontages, after original lots', () => {
  const refused = new Map([[5, 'landmark'], [15, 'path'], [75, 'house']]);
  const spare = [lotAt(35), lotAt(45), lotAt(55, -3.44), lotAt(65, -9), lotAt(75), lotAt(85), lotAt(95)];
  const { calls, positions, rejects } = place(refused, spare);
  assert.deepEqual(calls, [5, 15, 25, 75, 85]);
  assert.deepEqual(positions, [25, 85]);
  assert.equal(rejects.path, 1);
  assert.equal(rejects.landmark ?? 0, 0);
  assert.deepEqual(place(new Map(), spare).calls, [5, 15, 25]);
});

test('one spare cannot replace two rejected houses', () => {
  const refused = new Map([[5, 'landmark'], [15, 'landmark']]);
  const { positions, rejects } = place(refused, [lotAt(85)]);
  assert.deepEqual(positions, [25, 85]);
  assert.equal(rejects.landmark, 1);
  assert.deepEqual(place(refused).positions, [25]);
});

test('published Hankou reserves are separate parcels with half a unit of pavement', () => {
  const data = readFileSync(join(__dirname, '../src/streets.gen.js'), 'utf8');
  const { hankou, widths, rectsOverlap, rectToSegment } = compileFunction(
    data + source + '\nreturn { hankou: STREETS.hankou, widths: CORE_ROUTE_WIDTH, rectsOverlap, rectToSegment };',
    ['geo']
  )((x, z) => ({ x, z }));
  const rect = ([, x, z, yaw, scale]) => ({
    x, z, c: Math.cos(yaw), s: Math.sin(yaw), hw: 5.25 * scale, hd: 3.95 * scale
  });
  const taken = hankou.lots.map(rect);
  assert.ok(hankou.reserveLots.length > 0);
  for (const spare of hankou.reserveLots) {
    const footprint = rect(spare);
    assert.ok(taken.every(other => !rectsOverlap(footprint, other, .05)), spare.join(','));
    taken.push(footprint);
    let closest = Infinity;
    for (const { points, cls } of hankou.routes) {
      for (let i = 1; i < points.length; i++) {
        const [x, z] = points[i - 1], [u, v] = points[i];
        const gap = rectToSegment(footprint, { x, z }, { x: u, z: v }) - widths[cls] / 2;
        closest = Math.min(closest, gap);
      }
    }
    assert.ok(closest >= .5 && closest <= 1.2, spare.join(','));
  }
});
