// Browser callbacks are self-contained so the same capture can run in an existing debug tab.
const fs = require('node:fs');
const path = require('node:path');
const { gzipSync } = require('node:zlib');
const { pathToFileURL } = require('node:url');
const { runInNewContext } = require('node:vm');
const root = path.resolve(__dirname, '../..');
const out = path.join(root, 'output/architecture');

function capture() {
  const { scene, YZ, HAN, LAKES, vessels } = window.__dbg;
  scene.updateMatrixWorld(true);
  const parkAssets = [], atlasGrounds = {};
  const lots = {}, massing = {}, landmarks = {}, vegetation = {}, meshes = [], atmosphere = [], greenway = [];
  const water = scene.children.find(o => o.material?.uniforms?.uBoats).material.uniforms;
  const wakes = (water.uBoatWake?.value ?? []).flatMap((wake,i) => {
    const center=water.uBoats.value[i];
    return wake.w>0 && center && Math.hypot(wake.x,wake.y)>.1
      ? [{center:[center.x,-center.y],forward:[wake.x,-wake.y],stern:wake.z,length:wake.w}] : [];
  });
  const pack = array => {
    const bytes = new Uint8Array(array.buffer, array.byteOffset, array.byteLength);
    let binary = '';
    for (let i = 0; i < bytes.length; i += 8192)
      binary += String.fromCharCode(...bytes.subarray(i, i + 8192));
    return btoa(binary);
  };
  function geometryOf(node) {
    const geo = node.geometry;
    return {positions:pack(geo.getAttribute('position').array),index:geo.index ? pack(Uint32Array.from(geo.index.array)) : null};
  }
  function copy(node, group, name, material, matrix = node.matrixWorld.toArray()) {
    const item = { group, name, material, ...geometryOf(node), matrix };
    for (const key of ['deckPigment', 'vergeCover', 'walkEdge']) {
      const attribute = node.geometry.getAttribute(key);
      if (attribute) item[key] = pack(attribute.array);
    }
    if (material === 'PaperFoliage' || material === 'GroundMoss')
      item.uv = pack(node.geometry.getAttribute('uv').array);
    if (material === 'PaperFoliage') {
      const colors = node.geometry.getAttribute('color');
      if (colors) item.colors = pack(colors.array);
      else {
        // The Gu De Temple sprigs tint the same leaf atlas with one colour per mesh.
        const tint = new Float32Array(3 * node.geometry.getAttribute('position').count);
        for (let i = 0; i < tint.length; i += 3) node.material.color.toArray(tint, i);
        item.colors = pack(tint);
      }
      if (node.geometry.hasAttribute('veil')) item.veil = pack(node.geometry.getAttribute('veil').array);
    }
    meshes.push(item);
    return item;
  }
  function placements(node) {
    const m = new THREE.Matrix4(), transforms = [];
    const authored = node.userData.authoredMatrices;
    for (let i = 0; i < authored.length; i += 16) {
      m.fromArray(authored, i);
      transforms.push(m.premultiply(node.matrixWorld).toArray());
    }
    return transforms;
  }
  function copyContext(node, group, tag, key) {
    const material = node.userData.materialKey;
    if (!material) throw new Error('Missing context material: ' + group);
    const name = node.name || group + ' · ' + material;
    if (!node.isInstancedMesh) {
      copy(node, group, name, material)[tag] = key;
      return;
    }
    const local = new THREE.Matrix4();
    for (let i = 0; i < node.count; i++) {
      node.getMatrixAt(i, local);
      copy(node, group, name, material, local.premultiply(node.matrixWorld).toArray())[tag] = key;
    }
  }
  const campuses = window.__dbg.campusGrounds?.() || [];
  for (const node of [...scene.children, ...campuses]) {
    if (node.isInstancedMesh && node.name.startsWith('City / ')) {
      const variant = node.userData.cityVariant ?? node.name.slice(7);
      if (lots[variant]) continue; // All materials in a prototype use the same lot transforms.
      lots[variant] = placements(node);
    } else if (node.isInstancedMesh && node.userData.massingVariant) {
      // Walls and roofs share all authored transforms, even if the current view hides a street.
      const variant = node.userData.massingVariant, part = node.name.slice('Massing / '.length);
      const matrices = placements(node);
      const batch = massing[variant] ||= { matrices, parts: {} };
      if (batch.parts[part] || batch.matrices.length !== matrices.length ||
          matrices.some((m, i) => m.some((v, j) => v !== batch.matrices[i][j])))
        throw new Error('Inconsistent massing placements: ' + variant);
      batch.parts[part] = geometryOf(node);
    } else if (node.isInstancedMesh && node.userData.vegetation) {
      const { species, variant = species, part, material } = node.userData.vegetation;
      const trees = vegetation[variant] ||= { species, matrices: placements(node), parts: {} };
      if (trees.matrices.length * 16 !== node.userData.authoredMatrices.length || trees.parts[part]) throw new Error('Inconsistent planting batch: '+variant);
      trees.parts[part] = { ...geometryOf(node), material, colors: pack(node.geometry.getAttribute('color').array) };
      if (species === 'broadleaf' && part === 'foliage') {
        for (const key of ['crownCenter', 'leafCenter'])
          if (node.geometry.hasAttribute(key)) trees.parts[part][key] = pack(node.geometry.getAttribute(key).array);
      }
    } else if (node.name.startsWith('两岸近树纸本枝叶 · ')) {
      copy(node, '两岸近树纸本枝叶', node.name, 'PaperFoliage');
    } else if (node.userData.lakeGreenway) {
      const positions = node.geometry.getAttribute('position'), point = new THREE.Vector3();
      for (let i = 0; i < positions.count; i++) {
        point.fromBufferAttribute(positions, i).applyMatrix4(node.matrixWorld);
        greenway.push([point.x, -point.z, point.y]);
      }
    } else if (node.userData.mistStrength !== undefined) {
      atmosphere.push({ matrix: node.matrixWorld.toArray(), width: node.geometry.parameters.width,
        depth: node.geometry.parameters.height, strength: node.userData.mistStrength });
    } else if (node.userData.atlasGround) {
      const key = node.userData.atlasGround;
      const start = meshes.length;
      node.traverse(child => {
        if (child.isMesh) copyContext(child, node.name, 'atlasGround', key);
      });
      if (meshes.length === start) throw new Error('Empty site grounds: ' + node.name);
      // Each courtyard of the university has a separate transform and collection.
      atlasGrounds[key] = (atlasGrounds[key] || 0) + meshes.length - start;
    } else if (node.userData.landscapeSurface) {
      // An unraised shoulder still has a vertex grid but no triangles to render.
      if (node.geometry.index?.count === 0) continue;
      const { group, name, material, districtPaving } = node.userData.landscapeSurface;
      const item = copy(node, group, name, material);
      if (districtPaving) item.districtPaving = true;
    } else if (node.userData.parkAsset) {
      parkAssets.push({ key: node.userData.parkAsset, name: node.userData.name, matrix: node.matrixWorld.toArray() });
    } else if (node.userData.modelKey) {
      const key = node.userData.modelKey, name = node.userData.name;
      if (key in landmarks) throw new Error('Duplicate landmark: ' + key);
      landmarks[key] = { name, matrix: node.matrixWorld.toArray() };
      // The nested group can be either the skyline proxy or the streamed building.
      // Blender builds the building itself. Only its direct site meshes are unique to the map.
      if (node.userData.atlasSite) {
        for (const child of node.children) {
          if (child.isMesh) copyContext(child, name, 'atlasSite', key);
        }
      }
    } else if (node.name === 'City streets') {
      copy(node, '武汉街道', 'Street network', 'Streets');
    } else if (node.geometry?.type === 'ExtrudeGeometry') {
      copy(node, '三镇河岸', 'Riverbank', 'Land');
    }
  }
  const vesselModels=vessels ? vessels.map(vessel=>vessel.model) : scene.children.filter(node=>node.userData.vessel);
  const ships=vesselModels.flatMap((model,i)=>{
    if (!model.visible) return [];
    const {type,stern,bow,draft}=model.userData.vessel;
    const group=type==='lakeLaunch' ? '东湖轻舟' : '江上舟船';
    const waterlineMidpoint=[(stern+bow)/2,0,0];
    const worldToPivot=model.matrixWorld.clone()
      .multiply(new THREE.Matrix4().makeTranslation(...waterlineMidpoint)).invert();
    const parts=[];
    model.traverse(child => {
      if (!child.isMesh || !child.visible) return;
      const material=child.userData.vesselMaterial;
      if (!material) return;
      const item={name:child.name,group,material:Array.isArray(material)?material[0]:material,
        ...geometryOf(child),matrix:worldToPivot.clone().multiply(child.matrixWorld).toArray()};
      if (Array.isArray(material)) {
        item.materialSlots=material;
        item.faceGroups=child.geometry.groups.map(({start,count,materialIndex})=>[start/3,count/3,materialIndex]);
      }
      parts.push(item);
    });
    return [{id:'vessel-'+String(i+1).padStart(2,'0'),name:model.name,type,group,draft,
      matrix:model.matrixWorld.toArray(),waterlineMidpoint,parts}];
  });
  const rivers = [YZ, HAN].map(river => river.s
    .map(s => [s.p.x, -s.p.z, s.d.z, s.d.x, s.w]));
  const lakes = LAKES.map(ring=>ring.map(([x,z])=>[x,-z]));
  const snapshot = { lots, massing, landmarks, parkAssets, vegetation, meshes, vessels:ships, rivers, greenway, eastLake:lakes[0], lakes, atmosphere, wakes };
  if (window.__dbg.VIEWS?.gude || Object.keys(atlasGrounds).length) snapshot.atlasGrounds = atlasGrounds;
  return snapshot;
}

async function walkViews() {
  const select = document.getElementById('walk-view');
  const { camera, controls } = window.__dbg;
  const views = {};
  for (const key of ['hy-door', 'hy-court', 'wc-door', 'wc-court', 'hy-above', 'wc-above']) {
    select.value = key;
    select.dispatchEvent(new Event('change'));
    if (location.hash !== '#walk=' + key) throw new Error('Missing public walking view: ' + key);
    await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
    views[key] = { eye: camera.position.toArray(), target: controls.target.toArray(), fov: camera.fov };
  }
  return views;
}

const originalSites = ['tower', 'bridge', 'qc', 'tv', 'customs', 'chutian', 'watertower', 'yingwuzhou',
  'honglou', 'lake', 'hongshan', 'qintai', 'wuda', 'museum', 'guiyuan'];

function checkKeys(label, actual, expected) {
  const missing = expected.filter(key => !actual.includes(key));
  const extra = actual.filter(key => !expected.includes(key));
  if (missing.length || extra.length || actual.length !== expected.length)
    throw new Error(`${label}: ${actual.length}/${expected.length}, missing [${missing}], unexpected [${extra}]`);
}

function validVector(values, n) {
  return Array.isArray(values) && values.length === n && values.every(Number.isFinite);
}

function validSiteGeometry(item) {
  return !!(item.material && item.name && item.group && validVector(item.matrix, 16) && validTriangles(item));
}

function validTriangles(item) {
  const points = Buffer.from(item.positions || '', 'base64');
  if (!points.length || points.length % 12) return false;
  for (let i = 0; i < points.length; i += 4) {
    if (!Number.isFinite(points.readFloatLE(i))) return false;
  }
  if (item.material === 'PaperFoliage' &&
      (Buffer.from(item.uv || '', 'base64').length !== points.length / 3 * 2 ||
       Buffer.from(item.colors || '', 'base64').length !== points.length)) return false;
  if (item.index === null) return points.length % 36 === 0;
  const indices = Buffer.from(item.index || '', 'base64');
  if (!indices.length || indices.length % 12) return false;
  for (let i = 0; i < indices.length; i += 4) {
    if (indices.readUInt32LE(i) >= points.length / 12) return false;
  }
  return true;
}

function validateLandmarks(city) {
  const keys = Object.keys(city.landmarks);
  const sites = {}, grounds = {};
  for (const [key, item] of Object.entries(city.landmarks)) {
    if (!item.name || !validVector(item.matrix, 16)) throw new Error('Invalid landmark transform: ' + key);
  }
  for (const item of city.meshes) {
    const key = item.atlasSite || item.atlasGround;
    if (!key) continue;
    const counts = item.atlasSite ? sites : grounds;
    counts[key] = (counts[key] || 0) + 1;
    if (!validSiteGeometry(item))
      throw new Error('Invalid geometry in ' + key + ': ' + item.name);
  }
  if (!city.atlasGrounds && !Object.keys(sites).length && !Object.keys(grounds).length && keys.length === originalSites.length) {
    checkKeys('Legacy landmarks', keys, originalSites);
    return;
  }
  const source = fs.readFileSync(path.join(root, 'src/architecture-sites.js'), 'utf8');
  const directory = runInNewContext(source + '\nATLAS_SITES');
  const atlas = Object.keys(directory);
  const encoded = fs.readFileSync(path.join(root, 'src/architecture-atlas.gen.js'), 'utf8');
  const models = runInNewContext(encoded + '\nATLAS_MODELS');
  checkKeys('Atlas models', Object.keys(models), atlas);
  checkKeys('Landmarks', keys, [...originalSites, ...atlas]);
  checkKeys('Foundations and approaches', Object.keys(sites), atlas);
  for (const key of atlas) {
    if (sites[key] !== (directory[key].region === '桥梁' ? 2 : 1))
      throw new Error('Incomplete foundation or approach: ' + key);
  }
  const precincts = { gude: 1, wuhanstation: 1, chu: 1, whu: 3, transit: 2, hankou: 9, expo: 1, eastlake: 2, campus: 24 };
  const required = Object.keys(precincts);
  checkKeys('Grounds directory', Object.keys(city.atlasGrounds || {}), required);
  checkKeys('Grounds geometry', Object.keys(grounds), required);
  for (const key of required) {
    if (grounds[key] !== city.atlasGrounds[key]) throw new Error('Incomplete grounds: ' + key);
    const groups = new Set(city.meshes.filter(item => item.atlasGround === key).map(item => item.group));
    if (groups.size !== precincts[key]) throw new Error('Incomplete ' + key + ' grounds: ' + groups.size + '/' + precincts[key]);
  }
}

function validate(city) {
  validateLandmarks(city);
  for (const [variant, { parts, matrices }] of Object.entries(city.massing || {})) {
    checkKeys('Massing parts for ' + variant, Object.keys(parts), ['wall', 'roof']);
    if (!matrices.length || !matrices.every(m => validVector(m, 16)) || !Object.values(parts).every(validTriangles))
      throw new Error('Invalid massing model: ' + variant);
  }
  const houseTypes = new Set(Object.keys(city.lots).map(key => key.replace(/_\d+$/, '')));
  const treeSpecies = new Set(Object.values(city.vegetation).map(tree => tree.species));
  // The microtopography layer also uses Land. Only the riverbanks represent districts.
  if (houseTypes.size !== 7 || treeSpecies.size !== 5 || !treeSpecies.has('redwood') ||
      city.meshes.filter(m => m.material === 'Land' && m.name === 'Riverbank').length !== 3)
    throw new Error('Missing districts, trees or banks. Rebuild dist/index.html before capture.');
  const park = ['park_cranes', 'park_paifang', 'park_pavilion', 'park_pavilion_north', 'park_stupa'];
  if (city.atlasGrounds) park.push('park_bell', 'park_spring', 'park_summer', 'park_autumn', 'park_winter', 'park_yuefei');
  checkKeys('Yellow Crane Tower park', city.parkAssets.map(asset => asset.key), park);
  for (const {key, name, matrix} of city.parkAssets) {
    if (!name || matrix?.length !== 16 || !matrix.every(Number.isFinite))
      throw new Error('Invalid park transform: ' + key);
  }
  if (city.greenway.length < city.eastLake.length / 2 || !city.atmosphere.length || !city.meshes.some(m => m.material === 'DistantRidge'))
    throw new Error('Missing lake greenway, mist or distant ridges in the captured map.');
  for (const [kind, trees] of Object.entries(city.vegetation)) {
    if (!trees.parts.wood || !trees.parts.foliage) throw new Error('Incomplete tree prototype: ' + kind);
  }
  if (city.atlasGrounds || city.walkViews) {
    checkKeys('Walking views', Object.keys(city.walkViews || {}),
      ['hy-door', 'hy-court', 'wc-door', 'wc-court', 'hy-above', 'wc-above']);
    for (const [key, view] of Object.entries(city.walkViews)) {
      if (!validVector(view.eye, 3) || !validVector(view.target, 3) || !Number.isFinite(view.fov))
        throw new Error('Invalid walking view: ' + key);
    }
  }
}

function writeCapture(city, file = path.join(out, 'city-capture.json.gz')) {
  validate(city);
  const bytes = gzipSync(JSON.stringify(city));
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, bytes);
  return file;
}

module.exports = { capture, walkViews, validate, writeCapture };

async function main() {
  const { webkit } = require('@playwright/test');
  const browser = await webkit.launch();
  try {
    const page = await browser.newPage({ reducedMotion: 'reduce', viewport: { width: 960, height: 650 } });
    await page.goto(pathToFileURL(path.join(root, 'dist/index.html')).href + '?debug');
    await page.waitForFunction(() => window.__ready && window.__dbg);
    const city = await page.evaluate(capture);
    city.walkViews = await page.evaluate(walkViews);
    writeCapture(city);
    console.log(Object.fromEntries(Object.entries(city.lots).map(([kind, lots]) => [kind, lots.length])));
    console.log(Object.fromEntries(Object.entries(city.vegetation).map(([kind, trees]) => [kind, trees.matrices.length])));
    console.log(Object.keys(city.landmarks), city.meshes.length + ' context meshes');
  } finally { await browser.close(); }
}

if (require.main === module) main().catch(e => { console.error(e); process.exitCode = 1; });
