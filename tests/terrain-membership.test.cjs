const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { compileFunction } = require('node:vm');

const read = name => readFileSync(join(__dirname, '../src', name), 'utf8');

function originalInPoly(poly, x, z) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const xi = poly[i][0], zi = poly[i][1], xj = poly[j][0], zj = poly[j][1];
    if (((zi > z) !== (zj > z)) && (x < (xj - xi) * (z - zi) / (zj - zi) + xi)) inside = !inside;
  }
  return inside;
}

test('land and lake membership matches the original on a 512 × 512 map grid and shorelines', () => {
  // Run the actual geographic projection and rings without initializing WebGL.
  const source = [
    read('geodata.gen.js'),
    read('01-core.js').split('  const stage =')[0],
    read('03-terrain.js').split('  // Bridge-local stationing')[0],
    'return { X0, X1, ZTOP, ZBOT, WUCHANG, HANKOU, HANYANG, LAKES, onLand, inLake };'
  ].join('\n');
  const { X0, X1, ZTOP, ZBOT, WUCHANG, HANKOU, HANYANG, LAKES, onLand, inLake } =
    compileFunction(source, ['THREE'])(require('three'));
  const lakeBounds = LAKES.map(lake => {
    const xs = lake.map(p => p[0]), zs = lake.map(p => p[1]);
    return [Math.min(...xs), Math.max(...xs), Math.min(...zs), Math.max(...zs)];
  });
  function checkPoint(x, z) {
    const expectedLake = LAKES.some((lake, i) => {
      const [minX, maxX, minZ, maxZ] = lakeBounds[i];
      return x > minX && x < maxX && z > minZ && z < maxZ && originalInPoly(lake, x, z);
    });
    const expectedLand = (originalInPoly(WUCHANG, x, z) || originalInPoly(HANKOU, x, z)
      || originalInPoly(HANYANG, x, z)) && !expectedLake;
    const lake = inLake(x, z), land = onLand(x, z);
    if (lake !== expectedLake) assert.equal(lake, expectedLake, `inLake(${x}, ${z})`);
    if (land !== expectedLand) assert.equal(land, expectedLand, `onLand(${x}, ${z})`);
  }

  const steps = 511;
  for (let j = 0; j <= steps; j++) for (let i = 0; i <= steps; i++) {
    checkPoint(X0 + (X1 - X0) * i / steps, ZTOP + (ZBOT - ZTOP) * j / steps);
  }
  for (const ring of [WUCHANG, HANKOU, HANYANG, ...LAKES]) {
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const [x, z] = ring[i], [prevX, prevZ] = ring[j];
      const midX = (x + prevX) / 2, midZ = (z + prevZ) / 2;
      checkPoint(x, z);
      checkPoint(midX, midZ);
      checkPoint(midX - 1e-8, midZ);
      checkPoint(midX + 1e-8, midZ);
      checkPoint(x, z - 1e-8);
      checkPoint(x, z + 1e-8);
    }
  }
});

test('Luojia and Moshan slopes keep their landmark floors and meet the plain at tile edges', () => {
  // Build the actual hill meshes and their ground sampler without the renderer or river materials.
  const terrain = read('03-terrain.js');
  const source = [
    read('geodata.gen.js'),
    read('01-core.js').split('  const stage =')[0],
    read('architecture-codec.js').split('  async function')[0],
    'const V = (...p) => new THREE.Vector3(...p), M = {}, scene = new THREE.Scene();',
    terrain.split('  const FLOW_H')[0],
    terrain.slice(terrain.indexOf('  const VEX ='), terrain.indexOf('  // Restore Snake Hill')),
    'return { AT, HILL, LAND_Y, terrainTop, plantingSurface, hillRise, sampleField };'
  ].join('\n');
  const { AT, HILL, LAND_Y, terrainTop, plantingSurface, hillRise, sampleField } =
    compileFunction(source, ['THREE'])(require('three'));
  const luojia = HILL['珞珈山'], moshan = HILL['磨山'];
  for (const [hill, site, drop] of [[luojia, AT.wuda, 0], [moshan, AT.chutian, .64]]) {
    const pad = hillRise(sampleField(hill.f, site.x, site.z)) - drop;
    assert.ok(Math.abs(terrainTop(site.x, site.z) - pad) < .001, hill.name);
    const p = hill.mesh.geometry.attributes.position;
    const cols = hill.f.nx;
    for (let i = 0; i < p.count; i++) {
      if (i < cols || i >= p.count - cols || i % cols === 0 || i % cols === cols - 1) {
        assert.ok(p.getY(i) <= LAND_Y, hill.name + ' exposed edge');
      }
    }
  }
  // The crest stays visible behind the dormitory without towering over its roofs.
  const { x, z } = luojia.peak;
  const relief = plantingSurface(x, z) - terrainTop(AT.wuda.x, AT.wuda.z);
  assert.ok(relief > 5 && relief < 7, 'Luojia relief ' + relief);

  // Follow the southern stair shoulder down to the plain with no sudden drop.
  const south = d => terrainTop(AT.chutian.x, AT.chutian.z + d);
  for (let d = 22; d < 40; d++) {
    const drop = south(d) - south(d + 1);
    assert.ok(drop >= 0 && drop < 3.5, 'Moshan drop ' + drop + ' at ' + d);
  }
  assert.ok(south(40) < LAND_Y + .1);
});
