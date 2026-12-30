const { test, expect } = require('./fixtures.cjs');

test('footbridges, museum approach and hillside stairs meet their ground surfaces', async ({ page }) => {
  await page.goto('/?debug');
  await page.waitForFunction(() => window.__ready && window.__dbg);
  const result = await page.evaluate(() => {
    const { scene, landmarkGrounds, onLand } = window.__dbg;
    scene.updateMatrixWorld(true);
    const ray = new THREE.Raycaster(), down = new THREE.Vector3(0, -1, 0);
    const byKey = key => scene.children.find(node => node.userData.modelKey === key);
    function height(mesh, point, headroom) {
      ray.set(point.clone().addScaledVector(down, -headroom), down);
      const hits = ray.intersectObject(mesh, true);
      if (!hits.length) throw new Error('Missing surface on ' + mesh.name + ' at ' + point.toArray());
      return hits[0].point.y;
    }

    const island = byKey('lake');
    const bridges = landmarkGrounds.xingyin.bridges.map(({ name, endFace, land }, i) => {
      const mid = endFace[1], width = endFace[0].distanceTo(endFace[2]);
      const previous = i === 0 ? [-.49, 1.05, 31.45] : [-16.08, 1.01, -21.55];
      const towardDeck = island.localToWorld(new THREE.Vector3(...previous)).sub(mid);
      const towardLand = landmarkGrounds.xingyin.paths[i][1].clone().sub(mid);
      towardDeck.y = towardLand.y = 0;
      towardDeck.normalize(); towardLand.normalize();
      const stone = scene.getObjectByName(name + ' · 贴岸石质登陆台');
      const gaps = endFace.map(p => {
        const base = p.clone().lerp(mid, .25); // stay inside the outside handrail
        const deck = height(island, base.clone().addScaledVector(towardDeck, .018), .105);
        const landing = height(stone, base.clone().addScaledVector(towardLand, .025), .105);
        return Math.abs(deck - landing) / width;
      });
      const bank = ['听涛 · 两桥间落岸草坡', '听涛 · 近水草土缓坡'].map(label => scene.getObjectByName(label));
      // Check the middle of the apron as well as the joint at the bridge deck.
      const centerline = landmarkGrounds.xingyin.paths[i];
      const segments = stone.geometry.getAttribute('position').count / 4 - 1;
      let cover = 0;
      for (let j = 0; j < segments; j++) {
        const a = centerline[j], b = centerline[j + 1];
        const samples = Math.ceil(a.distanceTo(b) / .26);
        for (let k = 0; k < samples; k++) {
          const point = a.clone().lerp(b, (k + .5) / samples);
          ray.set(point.clone().addScaledVector(down, -.4), down);
          const apron = ray.intersectObject(stone)[0];
          if (!apron) throw new Error('Missing landing surface on ' + name);
          const ground = ray.intersectObjects(bank)[0];
          if (ground) cover = Math.max(cover, ground.point.y - apron.point.y);
        }
      }
      return { land: onLand(land.x, land.z), gap: Math.max(...gaps), cover };
    });

    const museum = byKey('museum'), plaza = scene.getObjectByName('省博北馆 · 中轴石铺前庭');
    const gate = museum.worldToLocal(landmarkGrounds.museum.paths[0].at(-1).clone()).z;
    const forecourt = [-3.6, 0, 3.6].map(x => {
      const point = z => museum.localToWorld(new THREE.Vector3(x, 0, z));
      let outer;
      for (let z = gate - .05; z > 12.83; z -= .28) outer = height(plaza, point(z), 1);
      const firstStep = height(museum, point(12.71), .80);
      return Math.abs(outer - firstStep) / museum.scale.y;
    });

    // The ends of both side paths must reach the first tread on the court side.
    const sideEntries = landmarkGrounds.museum.paths.slice(1, 3).map(path => {
      const landing = path.at(-1).clone();
      return Math.abs(height(museum, landing, .55) - landing.y) / museum.scale.y;
    });

    const stair = scene.getObjectByName('黄鹤楼 · 贴坡石阶');
    const slopes = landmarkGrounds.tower.steps.flatMap(({ sections }) => [.1, .5, .9].map(t => {
      const ys = sections.map(([left, right]) => height(stair, left.clone().lerp(right, t), .15));
      return Math.max(...ys.slice(1).map((y, i) => y - ys[i]));
    }));
    return { bridges, forecourt, sideEntries, slopes };
  });
  expect(result.bridges).toHaveLength(2);
  for (const bridge of result.bridges) {
    expect(bridge.land).toBe(true);
    expect(bridge.gap).toBeLessThan(.05);
    expect(bridge.cover).toBeLessThan(.025);
  }
  for (const gap of result.forecourt) expect(gap).toBeLessThan(.5 * 4.02 / 13);
  expect(result.sideEntries).toHaveLength(2);
  for (const gap of result.sideEntries) expect(gap).toBeLessThan(.1);
  expect(result.slopes).toHaveLength(6);
  expect(Math.max(...result.slopes)).toBeLessThan(.035);
});

test('East Lake grass, shore and walk fade into the surroundings beyond both bridges', async ({ page }) => {
  await page.goto('/?debug#walk=lake-dyke&season=autumn');
  await page.waitForFunction(() => window.__ready && window.__dbg);
  const profiles = await page.evaluate(() => {
    const renderer = window.__testRenderer, previous = renderer.getRenderTarget();
    const target = new THREE.WebGLRenderTarget(128, 128);
    const pixels = new Uint8Array(128 * 128 * 4);
    // Sample the actual ink coverage, independent of the colours of the water and paper below.
    function profile(name) {
      const mesh = window.__dbg.scene.getObjectByName('听涛 · ' + name);
      const bounds = new THREE.Box3().setFromObject(mesh);
      const center = bounds.getCenter(new THREE.Vector3());
      const half = bounds.getSize(new THREE.Vector3()).multiplyScalar(.5);
      const camera = new THREE.OrthographicCamera(-half.x, half.x, half.z, -half.z, .1, 30);
      camera.up.set(0, 0, -1);
      camera.position.set(center.x, center.y + 10, center.z);
      camera.lookAt(center);
      const layer = new THREE.Scene();
      layer.add(new THREE.Mesh(mesh.geometry, mesh.material));
      renderer.render(layer, camera);
      renderer.readRenderTargetPixels(target, 0, 0, 128, 128, pixels);
      const peak = row => {
        let alpha = 0;
        for (let x = 0; x < 128; x++) alpha = Math.max(alpha, pixels[(row * 128 + x) * 4 + 3]);
        return alpha;
      };
      return { name, ends: [peak(0), peak(127)], transition: [peak(10), peak(117)], center: peak(64) };
    }
    try {
      renderer.setRenderTarget(target);
      return ['两桥间落岸草坡', '近水草土缓坡', '岸脚浅石', '连续岸侧步道'].map(profile);
    } finally {
      renderer.setRenderTarget(previous);
      target.dispose();
    }
  });
  for (const { name, ends, transition, center } of profiles) {
    expect(Math.max(...ends), name).toBeLessThan(10);
    expect(Math.min(...transition), name).toBeGreaterThan(30);
    expect(Math.max(...transition), name).toBeLessThan(220);
    expect(center, name).toBeGreaterThan(245);
  }
});

test('the Yellow Crane Tower view includes the west courts, pond and selectable garden buildings', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?debug');
  await page.waitForFunction(() => window.__ready && window.__dbg);
  await page.locator('#b-tower').click();
  await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
  const report = await page.evaluate(() => {
    const { towerPark: park, camera, controls, scene } = window.__dbg;
    scene.updateMatrixWorld(true);
    camera.updateMatrixWorld(true);
    const down = new THREE.Vector3(0, -1, 0), ray = new THREE.Raycaster();
    const court = key => key === 'park_stupa' ? park.courts[0].name :
      key === 'park_paifang' ? park.courts[1].name : key === 'park_cranes' ? '归鹤池 · 池水' : park.courts[2].name;
    const top = document.querySelector('#title').getBoundingClientRect().bottom;
    const bottom = document.querySelector('#dock').getBoundingClientRect().top;
    const supports = [], outside = [];
    let stupaPoint;
    for (const asset of park.assets) {
      const key = asset.userData.parkAsset, bounds = new THREE.Box3().setFromObject(asset);
      ray.set(asset.position.clone().addScaledVector(down, -1), down);
      const pavement = ray.intersectObject(scene.getObjectByName(court(key)))[0];
      if (!pavement) throw Error('Missing floor at ' + asset.name);
      supports.push(Math.abs(pavement.point.y - asset.position.y));
      for (const x of [bounds.min.x, bounds.max.x]) for (const y of [bounds.min.y, bounds.max.y])
        for (const z of [bounds.min.z, bounds.max.z]) {
          const v = new THREE.Vector3(x,y,z).project(camera);
          const px = (1 + v.x) * innerWidth / 2, py = (1 - v.y) * innerHeight / 2;
          if (px < 14 || px > innerWidth - 14 || py < top || py > bottom) outside.push(asset.name);
        }
      if (key === 'park_stupa') {
        const body = bounds.getCenter(new THREE.Vector3()).project(camera);
        stupaPoint = [(1 + body.x) * innerWidth / 2, (1 - body.y) * innerHeight / 2];
      }
    }
    // Sample both sides of the shared landing, including the outer walking lines.
    const seams = [];
    function checkMouth(path, atStart, stepName, landingName) {
      const seam = atStart ? path[0] : path.at(-1);
      const along = (atStart ? path[1] : path.at(-2)).clone().sub(seam);
      along.y = 0;
      along.normalize();
      const across = new THREE.Vector3(-along.z, 0, along.x);
      const height = (p, mesh) => {
        ray.set(p.clone().addScaledVector(down, -1), down);
        const hit = ray.intersectObject(scene.getObjectByName(mesh))[0];
        if (!hit) throw Error('Open threshold at ' + mesh);
        return hit.point.y;
      };
      for (const width of [-.20, 0, .20]) {
        const p = seam.clone().addScaledVector(across, width);
        seams.push(Math.abs(height(p.clone().addScaledVector(along, .075), stepName) -
          height(p.clone().addScaledVector(along, -.075), landingName)));
      }
    }
    checkMouth(park.paths[1], true, '西区 · 西门石阶', '西区 · 山脚街口');
    checkMouth(park.paths[4], false, '西区 · 由牌坊至归鹤池', park.courts[2].name);
    const pair = park.assets.filter(asset => asset.userData.parkAsset.startsWith('park_pavilion'));
    const facing = pair.map((post, i) => post.getWorldDirection(new THREE.Vector3()).dot(
      pair[1-i].position.clone().sub(post.position).normalize()));
    return { facing, keys: park.assets.map(a => a.userData.parkAsset).sort(), supports, seams, outside, stupaPoint,
      position: camera.position.toArray(), target: controls.target.toArray() };
  });
  expect(report.keys).toEqual(['park_cranes','park_paifang','park_pavilion','park_pavilion_north','park_stupa']);
  expect(Math.min(...report.facing)).toBeGreaterThan(.999);
  expect(Math.max(...report.supports)).toBeLessThan(.06);
  expect(Math.max(...report.seams)).toBeLessThan(.23);
  expect(report.outside).toEqual([]);
  // Reach the same spot by manual browsing while the two-rivers view is selected.
  await page.locator('#b-core').click();
  await page.evaluate(({position, target}) => {
    const { camera, controls } = window.__dbg;
    controls.dispatchEvent({type: 'start'});
    camera.position.fromArray(position);
    controls.target.fromArray(target);
    controls.update();
    camera.updateMatrixWorld(true);
  }, report);
  await expect(page.locator('#b-tower')).toHaveAttribute('aria-pressed', 'false');
  await page.mouse.move(...report.stupaPoint);
  await expect(page.locator('#tip')).toHaveText('胜像宝塔');
  await page.mouse.click(...report.stupaPoint);
  await expect(page.locator('#b-tower')).toHaveAttribute('aria-pressed', 'true');
});

test('the ridge links the north stair and both halls, with all six exhibits seated on paving', async ({ page }) => {
  await page.goto('/?debug#view=park_bell');
  await page.waitForFunction(() => window.__ready && window.__dbg);
  const result = await page.evaluate(() => {
    const { towerRidge, towerPark, scene, cityGround } = window.__dbg;
    const ground = scene.getObjectByName('山脊游线 · 平台和石阶');
    const down = new THREE.Vector3(0, -1, 0);
    const mesh = new THREE.Mesh(ground.geometry, new THREE.MeshBasicMaterial({side: THREE.DoubleSide}));
    const gaps = towerRidge.assets.map(asset => {
      const p = asset.getWorldPosition(new THREE.Vector3());
      const ray = new THREE.Raycaster(p.clone().addScaledVector(down, -.2), down);
      return ray.intersectObject(mesh)[0]?.point.y - p.y;
    });
    mesh.material.dispose();
    const seats = towerRidge.assets.map(asset => asset.userData.parkAsset);
    const branches = [...new Set(cityGround.streets.filter(r => r.group === '黄鹤楼公园山脊').map(r => r.name))];
    return { gaps, seats, branches, west: towerPark.assets.length };
  });
  expect(result.west).toBe(5);
  expect(result.seats).toEqual(['park_bell', 'park_spring', 'park_summer', 'park_autumn', 'park_winter', 'park_yuefei']);
  for (const gap of result.gaps) expect(Math.abs(gap)).toBeLessThan(.003);
  expect(result.branches.sort()).toEqual([
    '蛇山 · 钟亭至岳飞广场', '蛇山 · 北阶绕台至钟亭', '蛇山 · 白云阁前庭', '蛇山 · 落梅轩西侧坡阶'
  ].sort());
});

test('landmark paths reach their gates, streets and banks on the rendered terrain', async ({ page }) => {
  await page.goto('/?debug');
  await page.waitForFunction(() => window.__ready && window.__dbg);
  const failures = await page.evaluate(() => {
    const { scene, cityGround, landmarkGrounds, plantingSurface, LAKES, GEO } = window.__dbg;
    const byKey = key => scene.children.find(node => node.userData.focus === key);
    const path = name => cityGround.streets.filter(s => s.name === name);
    const distance = (a,b) => Math.hypot(a.x-b.x,a.z-b.z);
    const ray = new THREE.Raycaster(), down = new THREE.Vector3(0,-1,0);
    function hit(name,p) {
      ray.set(new THREE.Vector3(p.x,50,p.z),down);
      const hits=[];
      THREE.Mesh.prototype.raycast.call(scene.getObjectByName(name),ray,hits);
      return hits.sort((a,b)=>a.distance-b.distance)[0]?.point.y;
    }
    const failures=[];
    function checkPath(name, segments) {
      if (!segments.length) failures.push(name+' has no path');
      for (const [i,{a,b}] of segments.entries()) {
        if (i && distance(segments[i-1].b,a) > .015) failures.push(name+' is interrupted');
        const p={x:(a.x+b.x)/2,z:(a.z+b.z)/2};
        const base=plantingSurface(p.x,p.z), y=hit(name,p);
        if (base === null || y === undefined || y < base-.025) failures.push({name,index:i,base,paving:y});
      }
    }
    for(const name of ['古琴台山门与月湖步道','归元禅寺山门前庭','晴川阁与铁门关沿台石径','蛇山 · 台地折巷与坡阶'])
      checkPath(name,path(name));

    const qintai=path('古琴台山门与月湖步道');
    const lake=LAKES[GEO.lakes.findIndex(lake=>lake.name==='月湖')];
    const qintaiGate=byKey('qintai').localToWorld(new THREE.Vector3(0,.12,18.30));
    if(distance(qintai[0].a,qintaiGate)>.015 ||
       Math.min(...lake.map(([x,z])=>distance(qintai.at(-1).b,{x,z})))>4)
      failures.push('Guqin Terrace path misses its threshold or the lakeshore');

    const temple=path('归元禅寺山门前庭'), street=path('翠微山门接乡路');
    const gate=byKey('guiyuan').localToWorld(new THREE.Vector3(0,.17,29.91));
    if(distance(gate,temple[0].a)>.015 || distance(temple.at(-1).b,street[0].a)>.05)
      failures.push('Guiyuan apron misses its threshold or Cuiwei Lane');

    const qc=path('晴川阁与铁门关沿台石径'), spit=path('南岸嘴两江会口石径');
    const toe=byKey('qc').localToWorld(new THREE.Vector3(20,0,19.9));
    if(distance(qc[0].a,toe)>.015 || distance(qc.at(-1).b,spit[0].a)>.015)
      failures.push('Qingchuan gate path misses the stairs or confluence trail');

    const pavilion=byKey('qc'), pass=pavilion.children.find(node=>node.userData.modelKey==='tiemen');
    const scale=pass.getWorldScale(new THREE.Vector3());
    if(Math.max(scale.x,scale.y,scale.z)-Math.min(scale.x,scale.y,scale.z)>.0001)
      failures.push('The quay distorts the arches');
    for(const x of [-21,-12,-9,9,12,21]) for(const z of [-6,0,6]) {
      const pier=pass.localToWorld(new THREE.Vector3(x,0,z));
      const base=hit('晴川阁 · 禹功矶石台驳岸',pier);
      if(base===undefined || Math.abs(base-pier.y)>.01) failures.push({x,z,base,pier:pier.y});
    }
    const passage = new THREE.Raycaster();
    const through = new THREE.Vector3(0,0,-1).transformDirection(pass.matrixWorld);
    for(const x of [-15.56,0,15.56]) for(const offset of [-1.97,0,1.97]) {
      const origin=pass.localToWorld(new THREE.Vector3(x+offset,1.8,9));
      passage.set(origin,through);
      passage.far=scale.z*18;
      if(passage.intersectObject(pavilion,true).length) failures.push({x,offset,blocked:true});
    }

    const alley=path('蛇山 · 台地折巷与坡阶');
    const summit=landmarkGrounds.tower.steps.find(s=>s.side===1).walk.at(-1);
    const foot=alley.at(-1).b;
    const sidewalk=scene.getObjectByName('武昌引道 · 右侧连续步道').geometry.attributes.position;
    const road=scene.getObjectByName('武昌引道 · 接地铺装');
    const gatePosts=scene.getObjectByName('蛇山 · 巷门').geometry.attributes.position;
    const curb=new THREE.Vector3();
    let curbGap=Infinity;
    for (let i=2;i<sidewalk.count;i+=4) {
      curb.fromBufferAttribute(sidewalk,i);
      curbGap=Math.min(curbGap,Math.hypot(curb.x-foot.x,curb.z-foot.z,curb.y-foot.y));
    }
    if(distance(alley[0].a,summit)>.015 || curbGap>.10)
      failures.push('Snake Hill steps miss the terrace or the Wuhan bridge sidewalk');
    for (let i=0;i<gatePosts.count;i++) {
      ray.set(new THREE.Vector3(gatePosts.getX(i),65,gatePosts.getZ(i)),down);
      if (!ray.intersectObject(road).length) continue;
      failures.push('Snake Hill gate overlaps the Wuhan approach carriageway');
      break;
    }
    return failures;
  });
  expect(failures).toEqual([]);
});

test('Baotong halls sit on their hillside terraces', async ({ page }) => {
  await page.goto('/?debug');
  await page.waitForFunction(() => window.__ready && window.__dbg);
  const result = await page.evaluate(() => {
    const { scene, terrainTop } = window.__dbg;
    const temple = scene.children.find(node => node.userData.modelKey === 'hongshan');
    temple.updateMatrixWorld(true);
    const ray = new THREE.Raycaster(), up = new THREE.Vector3(0, 1, 0);
    ray.far = 1.22;
    function bottomGap(x, z) {
      const point = temple.localToWorld(new THREE.Vector3(x, 0, z));
      const grade = terrainTop(point.x, point.z);
      ray.set(point.setY(grade - .61), up);
      const bottom = ray.intersectObject(temple, true).find(hit => hit.face.normal.y < -.75);
      return bottom ? bottom.point.y - grade : null;
    }
    const terraces = [
      { name: '山门', z: 29.1, across: 4.1, along: 1.45 },
      { name: '大雄宝殿', z: 18.1, across: 5.2, along: 1.6 },
      { name: '祖师殿', z: 11.48, across: 2.85, along: 1.08 }
    ].map(({ name, z, across, along }) => ({
      name,
      gaps: [bottomGap(0, z), ...[-across, across].flatMap(x =>
        [-along, along].map(offset => bottomGap(x, z + offset)))]
    }));
    // Between terraces, outside the stair width, the earlier footing must end.
    const separations = [25.84, 13.54].flatMap(z => [-3.4, 3.4].map(x => bottomGap(x, z)));
    return { terraces, separations };
  });
  for (const { name, gaps } of result.terraces) {
    for (const gap of gaps) {
      expect(gap, name + ' foundation surface').not.toBeNull();
      expect(Math.abs(gap), name + ' ground contact').toBeLessThanOrEqual(.6);
    }
  }
  expect(result.separations).toEqual([null, null, null, null]);
});

test('walled temple courtyards stand clear of the terrain they are set into', async ({ page }) => {
  await page.goto('/?debug');
  await page.waitForFunction(() => window.__ready && window.__dbg);
  const result = await page.evaluate(() => {
    const { scene, terrainTop } = window.__dbg;
    scene.updateMatrixWorld(true);
    const ray = new THREE.Raycaster(), down = new THREE.Vector3(0, -1, 0);
    // Courtyard paving shares the ground's height. A distant camera cannot order two surfaces this close.
    return ['guiyuan', 'qintai'].map(key => {
      const site = scene.children.find(node => node.userData.modelKey === key);
      const box = new THREE.Box3().setFromObject(site);
      let samples = 0, clearance = Infinity;
      for (let x = box.min.x; x <= box.max.x; x += 1) for (let z = box.min.z; z <= box.max.z; z += 1) {
        ray.set(new THREE.Vector3(x, box.max.y + 1, z), down);
        const hits = ray.intersectObject(site, true).filter(({ face, object }) =>
          face.normal.clone().transformDirection(object.matrixWorld).y > .5);
        if (!hits.length) continue;
        const floor = hits.at(-1).point.y, gap = floor - terrainTop(x, z);
        if (gap > .3) continue;
        samples++;
        clearance = Math.min(clearance, gap);
      }
      return { key, samples, clearance };
    });
  });
  for (const { key, samples, clearance } of result) {
    expect(samples, key).toBeGreaterThan(250);
    expect(clearance, key).toBeGreaterThanOrEqual(.05);
  }
});

test('hillside landmarks sit on cut terraces instead of sinking into the slope', async ({ page }) => {
  await page.goto('/?debug');
  await page.waitForFunction(() => window.__ready && window.__dbg);
  const result = await page.evaluate(() => {
    const { scene, terrainTop } = window.__dbg;
    scene.updateMatrixWorld(true);
    const out = {};
    for (const key of ['honglou', 'wuda', 'hongshan', 'tower']) {
      const site = scene.children.find(node => node.userData.focus === key);
      const inverse = site.matrixWorld.clone().invert(), local = new THREE.Vector3(), world = new THREE.Vector3();
      const cells = new Map();
      // Test the geometry at every placement. A prototype can be outside the site or in another scale.
      const localMatrix = new THREE.Matrix4(), copy = new THREE.Matrix4();
      site.traverse(mesh => {
        if (!mesh.isMesh) return;
        const position = mesh.geometry.attributes.position;
        const count = mesh.isInstancedMesh ? mesh.count : 1;
        for (let index = 0; index < count; index++) {
          if (mesh.isInstancedMesh) {
            mesh.getMatrixAt(index, copy);
            copy.premultiply(mesh.matrixWorld);
          } else copy.copy(mesh.matrixWorld);
          localMatrix.multiplyMatrices(inverse, copy);
          for (let i = 0; i < position.count; i++) {
            // Foundation skirts below the floor are meant to sit in the ground.
            if (local.fromBufferAttribute(position, i).applyMatrix4(localMatrix).y < -.4) continue;
            world.fromBufferAttribute(position, i).applyMatrix4(copy);
            const cell = Math.floor(world.x) + ',' + Math.floor(world.z);
            if (!(cells.get(cell) <= world.y)) cells.set(cell, world.y);
          }
        }
      });
      let buried = 0, deepest = 0;
      for (const [cell, lowest] of cells) {
        const [x, z] = cell.split(',').map(Number);
        // place() seats every floor .3 below grade; count only ground well above that.
        const depth = terrainTop(x + .5, z + .5) - lowest;
        if (depth > .8) buried++;
        deepest = Math.max(deepest, depth);
      }
      out[key] = { share: buried / cells.size, deepest };
    }
    return out;
  });
  for (const [key, { share, deepest }] of Object.entries(result)) {
    expect(share, key + ' buried share').toBeLessThan(.02);
    expect(deepest, key + ' deepest burial').toBeLessThan(1.5);
  }
});

test('the Yellow Crane Tower terrace stands proud of the ridge on every side', async ({ page }) => {
  await page.goto('/?debug');
  await page.waitForFunction(() => window.__ready && window.__dbg);
  const result = await page.evaluate(() => {
    const { scene, terrainTop, onLand } = window.__dbg;
    scene.updateMatrixWorld(true);
    const site = scene.children.find(node => node.userData.focus === 'tower');
    // tools/blender/tower.py: the stone terrace deck is at local 2.28 and its plinth reaches 12.2.
    const deck = site.localToWorld(new THREE.Vector3(0, 2.28, 0)).y;
    let worst = -Infinity, where = null;
    for (const ring of [6, 11, 12.6, 13.6]) for (let i = 0; i < 96; i++) {
      const t = i / 24, side = Math.floor(t), f = t - side;
      const [u, v] = [[2*f-1, -1], [1, 2*f-1], [1-2*f, 1], [-1, 1-2*f]][side].map(c => c * ring);
      const p = site.localToWorld(new THREE.Vector3(u, 0, v));
      if (!onLand(p.x, p.z)) continue;
      const rise = terrainTop(p.x, p.z) - deck;
      if (rise > worst) { worst = rise; where = [ring, +u.toFixed(1), +v.toFixed(1)]; }
    }
    return { worst, where };
  });
  // Under the deck and on the walk round the plinth the hill stays at least a stone course below.
  expect(result.worst, 'ground above the terrace deck at ' + JSON.stringify(result.where)).toBeLessThan(-.9);
});

test('summit podiums stand on ground all the way round instead of overhanging the slope', async ({ page }) => {
  await page.goto('/?debug');
  await page.waitForFunction(() => window.__ready && window.__dbg);
  const result = await page.evaluate(() => {
    const { scene, terrainTop, plantingSurface, onLand } = window.__dbg;
    scene.updateMatrixWorld(true);
    // Local footprint and the footing level the summit ground has to reach under every edge.
    const podiums = {
      // Keep the old summit clearance square in world coordinates, plus the circular rim and entrance.
      tv: { x: [-15.32, 15.32], z: [-15.32, 15.32], footing: 0 },
      chutian: { x: [-14.3, 14.3], z: [-14.1, 12.5], footing: -.38 }
    };
    const out = {};
    for (const [key, { x, z, footing }] of Object.entries(podiums)) {
      const site = scene.children.find(node => node.userData.focus === key);
      const level = site.localToWorld(new THREE.Vector3(0, footing, 0)).y;
      let gaps = 0, samples = 0, worst = 0;
      const sample = (u, v) => {
        const p = site.localToWorld(new THREE.Vector3(u, 0, v));
        const ground = Math.max(onLand(p.x, p.z) ? terrainTop(p.x, p.z) : -.12, plantingSurface(p.x, p.z) ?? -Infinity);
        const gap = level - ground;
        samples++;
        if (gap > .25) gaps++;
        worst = Math.max(worst, gap);
      };
      for (let i = 0; i <= 24; i++) {
        const u = x[0] + (x[1]-x[0])*i/24, v = z[0] + (z[1]-z[0])*i/24;
        sample(u, z[0]); sample(u, z[1]); sample(x[0], v); sample(x[1], v);
        if (key === 'tv') sample(-2.25+4.5*i/24, 17.24);
      }
      if (key === 'tv') {
        for (let i = 0; i < 192; i++) sample(16.05*Math.sin(i*Math.PI/96), 16.05*Math.cos(i*Math.PI/96));
      }
      out[key] = { share: gaps / samples, worst };
    }
    return out;
  });
  for (const [key, { share, worst }] of Object.entries(result)) {
    expect(share, key + ' overhanging edge share').toBe(0);
    expect(worst, key + ' widest gap under the podium edge').toBeLessThan(.25);
  }
});

test('both Yangtze bridges seat their abutments, anchorages, underpasses and rail portals into the shores within budget', async ({ page }) => {
  await page.goto('/?debug');
  await page.waitForFunction(() => window.__ready && window.__dbg);
  const report = await page.evaluate(() => {
    const { scene, plantingSurface, onLand, LAND_Y } = window.__dbg;
    const meshes = scene.children.filter(n => n.userData?.bridgeShoreArticulation);
    const names = new Set(meshes.map(m => m.name));
    const required = [
      '武汉长江大桥 · 武昌 · 条石驳岸',
      '武汉长江大桥 · 汉阳 · 条石驳岸',
      '武汉长江大桥 · 台基与翼墙',
      '武汉长江大桥 · 台阶与洞门砌体',
      '武汉长江大桥 · 铁路涵洞暗膛',
      '武汉长江大桥 · 京广线碎石道床',
      '武汉长江大桥 · 京广线双轨',
      '武汉长江大桥 · 联拱廊下与穿券铺地',
      '武汉长江大桥 · 引道坡脚收分挡墙',
      '鹦鹉洲长江大桥 · 汉阳 · 条石驳岸',
      '鹦鹉洲长江大桥 · 武昌 · 条石驳岸',
      '鹦鹉洲长江大桥 · 锚碇台院与翼墙',
      '鹦鹉洲长江大桥 · 踏步与穿桥门框',
      '鹦鹉洲长江大桥 · 穿桥通道暗膛',
      '鹦鹉洲长江大桥 · 边塔防冲抛石',
      '鹦鹉洲长江大桥 · 沿江穿桥横路',
      '两桥岸际草青远晕',
      '两桥岸际熟土赭晕',
      '两桥岸际构造接地墨'
    ];
    const missing = required.filter(r => !names.has(r));
    let totalTris = 0;
    for (const m of meshes) {
      totalTris += (m.geometry.index ? m.geometry.index.count : m.geometry.attributes.position.count) / 3;
    }
    // Verify undercroft & cross-underpass ribbons sit strictly on land and flush (+0.02..+0.12) above plantingSurface.
    const underpassChecks = {};
    for (const roadName of ['武汉长江大桥 · 联拱廊下与穿券铺地', '鹦鹉洲长江大桥 · 沿江穿桥横路']) {
      const m = scene.getObjectByName(roadName);
      const pos = m.geometry.attributes.position, edge = m.geometry.attributes.walkEdge;
      let minGap = Infinity, maxGap = -Infinity, offLand = 0;
      for (let i = 0; i < pos.count; i++) {
        const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
        if (!onLand(x, z)) { offLand++; continue; }
        const gap = y - (plantingSurface(x, z) ?? LAND_Y);
        minGap = Math.min(minGap, gap);
        maxGap = Math.max(maxGap, gap);
      }
      underpassChecks[roadName] = { hasWalkEdge: Boolean(edge && edge.count === pos.count), offLand, minGap, maxGap };
    }
    return { missing, totalTris, underpassChecks };
  });
  expect(report.missing).toEqual([]);
  expect(report.totalTris).toBeLessThanOrEqual(12000);
  for (const [name, info] of Object.entries(report.underpassChecks)) {
    expect(info.hasWalkEdge, name + ' walkEdge').toBe(true);
    expect(info.offLand, name + ' offLand').toBe(0);
    expect(info.minGap, name + ' minGap').toBeGreaterThanOrEqual(0.02);
    expect(info.maxGap, name + ' maxGap').toBeLessThanOrEqual(0.12);
  }
});

test('Yangtze compound levees, Guishan/Sheshan bluffs and Song-painting washes form a continuous river-to-city section', async ({ page }) => {
  await page.goto('/?debug');
  await page.waitForFunction(() => window.__ready && window.__dbg);
  const section = await page.evaluate(() => {
    const { scene, plantingSurface, onLand, LAND_Y } = window.__dbg;
    const bridge = scene.children.find(o => o.userData.modelKey === 'bridge');
    bridge.updateMatrixWorld(true);

    // Sample perpendicular across the Wuchang Yangtze riverbank at z = 92 (water -> stepped bench -> levee crest -> city plain).
    const shoreToe = plantingSurface(-94.5, 92);
    const lowerBench = plantingSurface(-93.0, 92);
    const leveeCrest = Math.max(plantingSurface(-88.0, 92), plantingSurface(-87.0, 92), plantingSurface(-86.0, 92));
    const backSlope = plantingSurface(-84.0, 92);
    const cityPlain = plantingSurface(-79.5, 92);

    // Sample Hanyang Yangtze riverbank levee crest around z = 40.
    let hanyangCrest = 0;
    for (let x = -202; x <= -190; x += .8) {
      if (onLand(x, 40.1)) hanyangCrest = Math.max(hanyangCrest, plantingSurface(x, 40.1) ?? 0);
    }

    // Verify Snake Hill's western promontory (蛇山武昌矶山肩) lifts the Wuchang bridgehead approach above 0.75 while staying below lowCourt (4.66).
    const wuchangShoulder = bridge.localToWorld(new THREE.Vector3(-11, 0, -108));
    const wuchangShoulderY = plantingSurface(wuchangShoulder.x, wuchangShoulder.z);

    // Verify feathered cross-road alpha tapers to 0 at its outer ends and reaches 1 across the middle.
    const crossRoad = scene.getObjectByName('鹦鹉洲长江大桥 · 沿江穿桥横路');
    const alphas = crossRoad?.geometry.getAttribute('walkAlpha')?.array ?? [];
    let minAlpha = Infinity, maxAlpha = -Infinity;
    for (const a of alphas) { minAlpha = Math.min(minAlpha, a); maxAlpha = Math.max(maxAlpha, a); }

    return {
      hasBluffMesh: Boolean(scene.getObjectByName('蛇山武昌矶山肩')),
      hasLeveeFeather: Boolean(scene.getObjectByName('两江堤脚水墨退晕')),
      shoreToe, lowerBench, leveeCrest, backSlope, cityPlain, LAND_Y,
      hanyangCrest, wuchangShoulderY, minAlpha, maxAlpha
    };
  });
  expect(section.hasBluffMesh).toBe(true);
  expect(section.hasLeveeFeather).toBe(true);
  expect(section.shoreToe).toBeGreaterThan(0.05);
  expect(section.lowerBench).toBeGreaterThan(section.shoreToe);
  expect(section.leveeCrest).toBeGreaterThanOrEqual(1.35);
  expect(section.leveeCrest).toBeLessThanOrEqual(1.60);
  expect(section.backSlope).toBeLessThan(section.leveeCrest - 0.15);
  expect(section.backSlope).toBeGreaterThan(section.LAND_Y + 0.05);
  expect(section.cityPlain).toBeCloseTo(section.LAND_Y, 2);
  expect(section.hanyangCrest).toBeGreaterThanOrEqual(1.35);
  expect(section.hanyangCrest).toBeLessThanOrEqual(1.60);
  expect(section.wuchangShoulderY).toBeGreaterThan(2.8);
  expect(section.wuchangShoulderY).toBeLessThan(4.2);
  expect(section.minAlpha).toBeCloseTo(0, 3);
  expect(section.maxAlpha).toBeCloseTo(1, 3);
});

test('landmark backfill blends into the hills without abrupt steps', async ({ page }) => {
  await page.goto('/?debug');
  await page.waitForFunction(() => window.__ready && window.__dbg);
  const slopes = await page.evaluate(() => {
    const grades = {};
    for (const m of window.__dbg.scene.children) {
      if (!m.name.endsWith('山肩') || !m.geometry?.index?.count) continue;
      const p = m.geometry.attributes.position, ids = m.geometry.index.array;
      let max = 0;
      for (let k = 0; k < ids.length; k++) {
        const a = ids[k], b = ids[k%3 === 2 ? k-2 : k+1];
        const length = Math.hypot(p.getX(a)-p.getX(b),p.getZ(a)-p.getZ(b));
        max = Math.max(max, Math.abs(p.getY(a)-p.getY(b))/length);
      }
      grades[m.name] = max;
    }
    return grades;
  });
  for (const name of ['黄鹤楼 · 山肩', '龟山电视塔 · 山肩', '东湖 · 楚天台 · 山肩'])
    expect(slopes[name], name).toBeGreaterThan(0);
  for (const [name, max] of Object.entries(slopes)) expect(max, name).toBeLessThan(.86);
});
