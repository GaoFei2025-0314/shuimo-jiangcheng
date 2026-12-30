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

function hillFixture() {
  // Build the actual hill meshes and their ground sampler without the renderer or river materials.
  const terrain = read('03-terrain.js');
  const source = [
    read('geodata.gen.js'),
    read('01-core.js').split('  const stage =')[0],
    read('architecture-codec.js').split('  async function')[0],
    'const V = (...p) => new THREE.Vector3(...p), M = {}, scene = new THREE.Scene();',
    terrain.split('  const FLOW_H')[0],
    read('architecture-sites.js'), read('architecture-atlas.gen.js'),
    terrain.slice(terrain.indexOf('  const VEX ='), terrain.indexOf('  // Restore Snake Hill')),
    'return { AT, HILL, LAND_Y, terrainTop, plantingSurface, hillRise, sampleField, atlasLayout, ridgeSites, ridgeRoute };'
  ].join('\n');
  return compileFunction(source, ['THREE'])(require('three'));
}

test('the Snake Hill ridge supports six footings and leaves Luomeixuan on the south slope', () => {
  const { terrainTop, atlasLayout, ridgeSites, ridgeRoute } = hillFixture();
  const hall = atlasLayout.find(s => s.key === 'luomei'), pavilion = atlasLayout.find(s => s.key === 'baiyun');
  assert.ok(hall.at.z > pavilion.at.z && hall.level < pavilion.level);
  assert.deepEqual(ridgeSites.map(s => s.key), ['park_bell', 'park_spring', 'park_summer',
    'park_autumn', 'park_winter', 'park_yuefei']);
  for (const seat of [...ridgeSites, hall, pavilion]) {
    const { at, x, z, yaw, scale, level } = seat;
    for (const u of [x[0], 0, x[1]]) for (const v of [z[0], 0, z[1]]) {
      const wx = at.x + scale * (u * Math.cos(yaw) + v * Math.sin(yaw));
      const wz = at.z + scale * (v * Math.cos(yaw) - u * Math.sin(yaw));
      const h = terrainTop(wx, wz);
      assert.ok(Math.abs(h - level) < .06, seat.key + ' ' + u + ',' + v + ' at ' + h);
    }
  }
  for (let i=1; i<ridgeRoute.length; i++) {
    const a = ridgeRoute[i-1], b = ridgeRoute[i];
    const distance = Math.hypot(b.x-a.x, b.z-a.z);
    assert.ok(b.x > a.x && Math.abs(b.y-a.y) < distance * .65, 'stair grade at ' + b.x);
  }
});

test('Luojia and Moshan slopes keep their landmark floors and meet the plain at tile edges', () => {
  const { AT, HILL, LAND_Y, terrainTop, plantingSurface, hillRise, sampleField } = hillFixture();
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

function cityPedestal() {
  const terrain = read('03-terrain.js');
  const source = [
    read('geodata.gen.js'),
    read('01-core.js').split('  const stage =')[0],
    terrain.split('  // Bridge-local stationing')[0],
    'const app = { cleanups: [] }, terrainTop = () => LAND_Y;',
    'const inkMat = () => new THREE.ShaderMaterial();',
    terrain.slice(terrain.indexOf('  function cityEdgeTexture('), terrain.indexOf('  const pedestalGroup =')),
    'return { group: buildPedestal(), onLand, pedestalU, AT, LAKES };'
  ].join('\n');
  return compileFunction(source, ['THREE'])(require('three'));
}

test('the city mask follows the curved wall and keeps all landmarks and lakes inside', () => {
  const { group, pedestalU, AT, LAKES } = cityPedestal();
  const { points } = group.userData.frame;
  // A curved outline should not reintroduce the sharp bevels of the old base.
  for (let i = 0; i < points.length; i++) {
    const [x, z] = points[i], [u, v] = points[(i + 1) % points.length], [s, t] = points[(i + 2) % points.length];
    const cosine = ((u-x)*(s-u) + (v-z)*(t-v)) / (Math.hypot(u-x, v-z) * Math.hypot(s-u, t-v));
    assert.ok(cosine > Math.cos(Math.PI/12), 'wall turns less than 15 degrees at ' + i);
  }
  const rect = pedestalU.uEdgeRect.value;
  const { data, width, height } = pedestalU.uCityEdge.value.image;
  const dx = rect.z / width, dz = rect.w / height;
  const inside = (x, z) => data[Math.floor((z - rect.y) / dz) * width + Math.floor((x - rect.x) / dx)] >= 128;
  // Check actual texel centers against an independent polygon test, including concave bays.
  for (let j = 0; j < height; j += 23) for (let i = 0; i < width; i += 23) {
    const x = rect.x + (i + .5) * dx, z = rect.y + (j + .5) * dz;
    assert.equal(inside(x, z), originalInPoly(points, x, z), 'city mask at ' + [x, z]);
  }
  for (const [name, p] of Object.entries(AT)) assert.ok(inside(p.x, p.z), name);
  for (const [i, lake] of LAKES.entries()) assert.ok(lake.every(([x, z]) => inside(x, z)), 'lake ' + i);
});

test('both Yangtze cuts and the Han taper into their banks along the city perimeter', () => {
  const THREE = require('three');
  const { group, onLand } = cityPedestal();
  function drawnVertices(name) {
    const mesh = group.getObjectByName(name);
    const positions = mesh.geometry.toNonIndexed().attributes.position;
    const tri = new THREE.Triangle();
    for (let i = 0; i < positions.count; i += 3) {
      tri.a.fromBufferAttribute(positions, i);
      tri.b.fromBufferAttribute(positions, i + 1);
      tri.c.fromBufferAttribute(positions, i + 2);
      const area = tri.getArea();
      assert.ok(Number.isFinite(area) && area > 0, name + ' valid face at ' + i);
    }
    return positions;
  }
  drawnVertices('沙盘顶缘压边');
  drawnVertices('沙盘底座台脚');
  const water = drawnVertices('沙盘江河水体'), wall = drawnVertices('沙盘岩层侧壁');
  // The wall visits each column in perimeter order. A cut can turn across several edges.
  const key = (p, i) => p.getX(i) + ',' + p.getZ(i);
  const wallTop = new Map(), bed = new Map();
  for (let i = 0; i < wall.count; i++) {
    const k = key(wall, i);
    if (!wallTop.has(k) || wall.getY(i) > wallTop.get(k).y)
      wallTop.set(k, new THREE.Vector3().fromBufferAttribute(wall, i));
  }
  for (let i = 0; i < water.count; i++) {
    const k = key(water, i);
    bed.set(k, Math.min(bed.get(k) ?? Infinity, water.getY(i)));
  }
  const profiles = [];
  let profile;
  for (const [k, p] of wallTop) {
    if (!bed.has(k)) { profile = null; continue; }
    assert.ok(bed.get(k) === p.y, 'water and wall share the bed at ' + k);
    if (!profile) profiles.push(profile = []);
    profile.push(p);
    bed.delete(k);
  }
  assert.equal(bed.size, 0, 'every water column lies on the wall');
  assert.equal(profiles.length, 3);
  const span = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
  let faces = 0;
  for (const points of profiles) {
    const label = 'cut at ' + [points[0].x, points[0].z];
    assert.ok(points.length > 2, label);
    faces += 2 * (points.length - 1) - 2; // One triangle at each tapered end.
    for (const [end, next] of [[points[0], points[1]], [points.at(-1), points.at(-2)]]) {
      const step = .01 / span(end, next);
      const dx = (next.x - end.x) * step, dz = (next.z - end.z) * step;
      assert.ok(onLand(end.x - dx, end.z - dz) && !onLand(end.x + dx, end.z + dz), label + ' bank');
      assert.ok(end.y === 0, label + ' waterline');
    }
    const width = points.slice(1).reduce((sum, p, i) => sum + span(points[i], p), 0);
    const depth = -Math.min(...points.map(p => p.y));
    assert.ok(depth > 0 && depth < width * .14, label + ' shallow channel');
    for (let i = 1; i < points.length - 1; i++) {
      const a = points[i - 1], p = points[i], b = points[i + 1];
      assert.ok(p.y < 0 && !onLand(p.x, p.z), label + ' submerged bed');
      const bend = (b.y - p.y) / span(p, b) - (p.y - a.y) / span(a, p);
      assert.ok(Math.abs(bend) < .06, label + ' smooth slope');
    }
    assert.ok(points.filter(p => -p.y > .98 * depth).length < .25 * points.length, label + ' rounded bottom');
  }
  assert.equal(water.count / 3, faces, 'no missing or extra water faces');
});

async function countryside() {
  const core = read('01-core.js'), start = core.indexOf('  async function unpackCountryside(');
  const source = [
    read('geodata.gen.js'), read('countryside.gen.js'), core.split('  const stage =')[0],
    read('architecture-codec.js').split('  async function')[0], 'const app = { cleanups: [] };',
    core.slice(start, core.indexOf('\n  }', start) + 4),
    read('03-terrain.js').split('  // Bridge-local stationing')[0],
    'return { grid: COUNTRYSIDE, map: unpackCountryside(COUNTRYSIDE), AT, LAKES, banks: [yzW, yzE, hanN, hanS], outline: GEO.outline };'
  ].join('\n');
  const { map, ...features } = compileFunction(source, ['THREE'])(require('three'));
  return { ...features, ...(await map).image };
}

test('the citywide raster carries the northern hills, tributaries, lakes and farmland without covering the core', async () => {
  const { grid, data, width, height, AT, LAKES, banks, outline } = await countryside();
  const at = (x, z) => {
    const i = Math.floor((x - grid.x) / grid.step), j = Math.floor((z - grid.z) / grid.step);
    return 4 * (i + j * width);
  };
  // Average representative areas so a single mixed shoreline texel cannot decide the result.
  function mean(x, z, radius) {
    const sum = [0, 0, 0, 0];
    let n = 0;
    for (let u = x - radius; u < x + radius; u += grid.step) for (let v = z - radius; v < z + radius; v += grid.step) {
      const k = at(u, v);
      for (let b = 0; b < 4; b++) sum[b] += data[k + b];
      n++;
    }
    const [relief, water, woods, crops] = sum.map(s => s / n);
    return { relief, water, woods, crops };
  }
  assert.equal(data.length, 4 * width * height);
  const north = mean(0, -1530, 175), west = mean(-1040, 804, 145);
  assert.ok(north.relief > 2 * west.relief, 'northern uplands rise above western lowlands');
  assert.ok(north.woods > west.woods && west.crops > north.crops, 'wooded north and cultivated west');
  assert.ok(mean(390, 1390, 155).water > 60, 'large southern lake');
  let crossings = 0;
  for (let z = -660; z < -420; z += 12) {
    for (let x = 1070; x < 1170; x += grid.step) {
      if (data[at(x, z) + 1] > 50) { crossings++; break; }
    }
  }
  assert.ok(crossings > 12, 'eastern tributary crosses most transects');
  const sites = Object.values(AT).map(({ x, z }) => [x, z]);
  const riverEdges = banks.flat().filter(([x, z]) => originalInPoly(outline, x, z));
  for (const [x, z] of [...sites, ...riverEdges, ...LAKES.flat()]) {
    const k = at(x, z);
    assert.ok(data[k] === 0 && data[k + 1] === 0, 'clear of relief and extra water at ' + [x, z]);
  }
});

test('pedestal hills support the woodland and camera without leaving the city or filling lakes', async () => {
  const { grid, data } = await countryside();
  const { group, pedestalU } = cityPedestal();
  const terrain = read('03-terrain.js');
  const source = [
    'const app = { cleanups: [] }, M = { land: new THREE.MeshBasicMaterial() }, seasonU = {}, fogU = {};',
    terrain.match(/  const LAND_Y = .*;/)[0],
    terrain.slice(terrain.indexOf('  const GROUND_BIN'), terrain.indexOf('  function registerPlantingSurface(')),
    terrain.slice(terrain.indexOf('  function buildCountryside(')),
    'const bins = buildCountryside(grid, data); return (x,z) => Math.max(LAND_Y, groundSampler(bins,x,z));'
  ].join('\n');
  const surface = compileFunction(source, ['THREE','grid','data','pedestalGroup','pedestalU'])(
    require('three'), grid, data, group, pedestalU);
  const hills = group.getObjectByName('市域山岭').geometry, trees = group.getObjectByName('市域林丛').geometry;
  assert.ok(hills.index.count / 3 <= 4500 && trees.attributes.position.count > 1000);
  const frame = group.userData.frame.points;
  hills.computeBoundingBox();
  assert.ok(hills.boundingBox.max.y > 70);
  for (let k = 0; k < grid.width * grid.height; k++) {
    if (data[4*k+1] < 128) continue;
    const x = grid.x + (k % grid.width + .5)*grid.step, z = grid.z + (Math.floor(k/grid.width) + .5)*grid.step;
    assert.equal(surface(x, z), .75, 'level water at ' + [x,z]);
  }
  for (const { attributes: { position: p } } of [hills, trees]) {
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      const k = Math.floor((z-grid.z)/grid.step)*grid.width + Math.floor((x-grid.x)/grid.step);
      assert.ok(originalInPoly(frame, x, z));
      if (p === trees.attributes.position) {
        assert.ok(y > surface(x,z) && y < surface(x,z)+8 && data[k*4+1] < 30);
      } else if (y > 1) {
        assert.ok(Math.abs(y-surface(x,z)) < .001 && data[k*4+1] < 128);
      }
    }
  }
});
