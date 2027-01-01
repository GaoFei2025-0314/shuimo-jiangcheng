
  /* ═════════ 山林与行道树 ═════════ */
  async function unpackTree({ counts, geometry, paperSprigs }, wind) {
    const blob = new Blob([decodeWords(geometry, Uint8Array)]);
    const data = await new Response(blob.stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();
    let offset = 0;
    function attribute(mesh, name, vertices, components = 3) {
      const values = new Float32Array(data, offset, vertices * components);
      offset += values.byteLength;
      mesh.setAttribute(name, new THREE.BufferAttribute(values, components));
    }
    const lods = {};
    for (const [tier, parts] of Object.entries(counts)) {
      const meshes = lods[tier] = {};
      for (const [part, [vertices, count]] of Object.entries(parts)) {
        const mesh = new THREE.BufferGeometry();
        attribute(mesh, 'position', vertices);
        attribute(mesh, 'color', vertices);
        if (part === 'foliage' && tier !== 'farAssets') {
          attribute(mesh, 'crownCenter', vertices);
          attribute(mesh, 'leafCenter', vertices);
          attribute(mesh, 'uv', vertices, 2);
          attribute(mesh, 'strokeType', vertices, 1);
        }
        const indices = new Uint16Array(data, offset, count);
        for (let i = 1; i < indices.length; i++) indices[i] += indices[i - 1];
        offset += indices.byteLength + (count % 2) * 2;
        mesh.setIndex(new THREE.BufferAttribute(indices, 1));
        mesh.computeVertexNormals();
        mesh.setAttribute('windResponse', new THREE.BufferAttribute(new Float32Array(vertices).fill(wind), 1));
        meshes[part] = mesh;
      }
    }
    return {
      ...lods,
      paperSprigs: paperSprigs.map(([root, direction, tint]) => ({
        root: new THREE.Vector3(...root), direction: new THREE.Vector3(...direction), tint
      }))
    };
  }

  const leafLineRange = new THREE.Vector2(14,42);
  const brushVaryings = `
    varying vec4 vBrush;
    varying vec3 vBrushWorld;
  `;
  const brushVertex = brushVaryings + `
    attribute float strokeType;
    attribute vec3 leafCenter;
    void placeBrush(vec3 world, vec2 root) {
      float seed = fract(dot(leafCenter,vec3(2.61,3.97,1.87))+dot(root,vec2(.1013,.1381)));
      vBrush = vec4(uv,strokeType,seed);
      vBrushWorld = world;
    }
  `;
  const brushFragment = NOISE + brushVaryings + `
    float taperedStroke(float across, float along, float reach, float width) {
      float tip = clamp(along/reach,0.,1.);
      float nib = width*(.45+.55*smoothstep(0.,.15,tip))*(1.-.89*tip);
      return min(nib-abs(across),min(along,reach-along));
    }

    // Positive distance holds ink. The same contour also cuts the baked street shade.
    vec2 brushMask(float facing, float pixel, float worldPixel) {
      float kind = vBrush.z, seed = vBrush.w;
      if (kind<1.5) {
        float detail = 1.-smoothstep(.026,.095,worldPixel);
        if (detail<.001) return vec2(1.,.5);
        vec2 p = vBrushWorld.xz+vBrushWorld.y*vec2(.67,-.53);
        float grain = vnoise(p*10.5);
        float fibres = vnoise(p*vec2(32.,14.)+vec2(1.,7.));
        float bite = .95*smoothstep(.25,.78,mix(grain,fibres,.43));
        // The back of the lobe must give way too, or it fills the torn edge again.
        float edge = gl_FrontFacing ? facing+.08-bite : -.23;
        return vec2(mix(1.,edge,detail),mix(.5,mix(grain,fibres,.62),detail));
      }
      float x = vBrush.x-.5, y = vBrush.y;
      float hand = seed<.5 ? -1. : 1.;
      float edge;
      if (kind<2.5) {
        // Pool ink where the brush first presses. The second mark sweeps away from the dab.
        float sweep = hand*(.36*(y-.31)*(y-.31)-.05);
        vec2 nib = vec2((x-sweep)/((.38-.15*y)*(.88+.22*seed)),(y-.49)/.43);
        float dab = .24*(1.-dot(nib,nib));
        float lift = taperedStroke(x+hand*(.13+.47*(y-.21)),y-.21,.66,.116);
        float rag = (vnoise(vBrush.xy*vec2(11.,8.)+seed*19.)-.52)
          * (1.-smoothstep(.045,.145,pixel));
        edge = max(dab,seed>.31 ? lift : -.2)+.23*rag;
      } else if (kind<3.5) {
        // Three needles share a root, then separate at different lengths and angles.
        float rise = y-.12, bend = (seed-.5)*.36*rise*rise;
        float center = x-bend;
        float width = .089+.026*seed+(.014+.003*seed)*(1.-smoothstep(.018,.07,worldPixel));
        float needle = taperedStroke(center,rise,.78,width);
        float left = taperedStroke(center+(.38+.17*seed)*rise,rise,.57+.10*seed,width*.85);
        float right = taperedStroke(center-(.44+.14*seed)*rise,rise,.68-.07*seed,width*.81);
        edge = max(needle,max(left,right));
      } else {
        // Gravity supplies the main direction. The shorter stroke trails the first.
        float fall = .95-y, bend = hand*(.47+.24*seed)*fall*fall;
        float width = .139+.039*seed;
        float ribbon = taperedStroke(x+hand*.21-bend,fall,.87+.06*seed,width);
        float trail = taperedStroke(x-hand*.07-bend*.67,fall-.12,.61+.13*seed,width*.68);
        edge = max(ribbon,seed>.18 ? trail : -.2);
      }
      // Once a mark spans only a few pixels, merge its fine gaps into a single dab.
      float smallDab = .32-length(vec2(x*1.27,(y-.5)*.96));
      return vec2(mix(edge,smallDab,smoothstep(.14,.40,pixel)),.5);
    }
  `;

  // Separate seeds keep both street layouts and unrelated planting schemes stable.
  function seeded(seed) {
    return () => {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      return seed / 4294967296;
    };
  }

  async function buildVegetation() {
    const treeTypes = {
      pine: { material: 'plantPine', radius: 2.75, wind: .51 },
      redwood: { material: 'plantRedwood', radius: 1.54, wind: .34 },
      broadleaf: { material: 'plantBroadleaf', radius: 2.60, wind: .66 },
      willow: { material: 'plantWillow', radius: 2.65, wind: 1.18 },
      cherry: { material: 'plantCherry', radius: 2.80, wind: .92 }
    };
    await Promise.all(Object.entries(treeTypes).map(async ([species, model]) => {
      model.variants = await Promise.all(VEGETATION[species].map(data => unpackTree(data, model.wind)));
      model.instances = [];
    }));

    const dormFootprint = new THREE.Box3();
    const landscapeFootings = scene.children.filter(node => node.userData.keepTreesClear);
    const landmarkGrids = pickables.filter(g => !['bridge', 'yingwuzhou', 'lake'].includes(g.userData.focus) && !riverSections[g.userData.focus])
      .concat(landscapeFootings)
      .flatMap(g => {
        g.updateMatrixWorld(true);
        const bounds = (g === wuda ? dormFootprint : new THREE.Box3()).setFromObject(g);
        if (g !== chutian) return [bounds];
        // The stair is narrower than the podium. Leave room for the woods on its shoulders.
        const stair = bounds.clone();
        stair.min.z = bounds.max.z = g.position.z + 12.5 * g.scale.z;
        stair.min.x = g.position.x - 4.2 * g.scale.x;
        stair.max.x = g.position.x + 4.2 * g.scale.x;
        return [bounds, stair];
      });
    const cellSize = 12;
    const cell = (x, z) => [Math.floor(x / cellSize), Math.floor(z / cellSize)];
    const keyAt = (x, z) => x + ',' + z;
    const trunks = new Map(), roadCells = new Map();
    const parkBounds = [...towerPark.assetBounds, ...towerRidge.assetBounds];
    const parkCourts = towerPark.courts.map(court=>court.polygon.map(p=>[p.x,p.z]));
    function indexRoad(road) {
      const { a, b, width } = road, margin = width / 2 + 6;
      const [x0, z0] = cell(Math.min(a.x, b.x) - margin, Math.min(a.z, b.z) - margin);
      const [x1, z1] = cell(Math.max(a.x, b.x) + margin, Math.max(a.z, b.z) + margin);
      for (let i = x0; i <= x1; i++) for (let j = z0; j <= z1; j++) {
        const key = keyAt(i, j);
        if (!roadCells.has(key)) roadCells.set(key, []);
        roadCells.get(key).push(road);
      }
    }
    for (const road of cityGround.streets) if (!road.riverfront) indexRoad(road);
    let occupied = cityGround.occupiedBeforeRiverfront;
    function distanceTo(x, z, a, b) {
      const dx = b.x - a.x, dz = b.z - a.z;
      const t = THREE.MathUtils.clamp(((x - a.x) * dx + (z - a.z) * dz) / (dx * dx + dz * dz || 1), 0, 1);
      return Math.hypot(x - a.x - t * dx, z - a.z - t * dz);
    }

    const roots = [[-1, 0], [1, 0], [0, -1], [0, 1]];
    const transform = new THREE.Object3D();
    const plantedVariants = new WeakMap();
    function plant(species, x, z, spread, height, rng, bed = null) {
      const model = treeTypes[species], radius = model.radius * spread;
      // 手工定位的树穴让枝叶伸过步道，树干仍须避开屋基与路缘。
      const gap = bed ? .85 : radius + 2.4;
      const [cx, cz] = cell(x, z);
      if (BRIDGES.some(([a, b]) => distanceTo(x, z, a, b) < 12 + radius) ||
          distanceTo(x, z, { x: 8, z: 40.56 }, { x: -30, z: 7.2 }) < radius + 1.2 ||
          (roadAt(x,z)?.distance ?? Infinity) < approachHalfWidth + radius + .45 ||
          landmarkGrids.some(b => x + gap > b.min.x && x - gap < b.max.x &&
            z + gap > b.min.z && z - gap < b.max.z &&
            // 斜向的老斋舍包围盒覆盖部分樱道。手植树穴按南墙的实际朝向复核退距。
            (!bed || b !== dormFootprint || wuda.worldToLocal(V(x, 0, z)).z < 7.8 + gap / wuda.scale.z)) ||
          parkBounds.some(b => x+radius+.6>b.min.x && x-radius-.6<b.max.x
                                      && z+radius+.6>b.min.z && z-radius-.6<b.max.z) ||
          parkCourts.some(court=>inPoly(court,x,z) || roots.some(([dx,dz])=>inPoly(court,x+dx*radius*.62,z+dz*radius*.62))) ||
          occupied(x, z, radius * .81 + .42) ||
          roadCells.get(keyAt(cx, cz))?.some(road => distanceTo(x, z, road.a, road.b) < road.width / 2 + (bed ? gap : road.scenicWalk ? .38 : radius * .65 + .48)))
        return false;
      const costs = model.variants.map(() => 0);
      for (let i = cx - 1; i <= cx + 1; i++) for (let j = cz - 1; j <= cz + 1; j++) {
        for (const tree of trunks.get(keyAt(i, j)) ?? []) {
          const distance = Math.hypot(x - tree.x, z - tree.z);
          if (distance < (radius + tree.radius) * (bed ? .45 : .64)) return false;
          if (tree.species === species && distance < 9) costs[tree.variant] += 1 + 1 / (1 + distance * distance);
        }
      }
      const elevation = plantingSurface(x, z);
      if (elevation === null || !Number.isFinite(elevation)) return false;
      // Check the root-bearing patch as well as its center near channels and retaining edges.
      const pad = .54 * spread;
      for (const [nx, nz] of roots) {
        const sample = plantingSurface(x + nx * pad, z + nz * pad);
        if (!Number.isFinite(sample) || Math.abs(sample - elevation) > .36 + .62 * height) return false;
      }
      transform.position.set(x, elevation - .06, z);
      transform.rotation.set(0, bed ? bed.yaw : rng() * Math.PI * 2, 0);
      transform.scale.set(spread, height, bed ? spread : spread * (.90 + rng() * .19));
      transform.updateMatrix();
      const matrix = transform.matrix.clone();
      const variant = chooseVariant(costs, x, z);
      model.instances.push(matrix);
      plantedVariants.set(matrix, variant);
      groundContacts.push({x,z, rx:.55+radius*.44, rz:.45+radius*.25,c:.78,s:.626,tree:true});
      const key = keyAt(cx, cz);
      if (!trunks.has(key)) trunks.set(key, []);
      trunks.get(key).push({ x, z, radius, species, variant });
      return true;
    }

    // 混交林中相邻同种树达到可选树形总数时，优先让另一种树冠穿插进来。
    // 保持原有冠幅、树高和随机序列，手植樱园与滨水行道树仍由各自的放样决定。
    function plantWood(species, x, z, spread, height, rng, bed) {
      const other = species === 'pine' ? 'broadleaf' : 'pine';
      if (species !== 'cherry') {
        const [cx,cz] = cell(x,z);
        let same = 0, mixed = 0;
        for (let i=cx-1; i<=cx+1; i++) for (let j=cz-1; j<=cz+1; j++) {
          for (const p of trunks.get(keyAt(i,j)) ?? []) {
            if (Math.hypot(x-p.x,z-p.z) >= 9) continue;
            if (p.species === species) same++;
            if (p.species === other) mixed++;
          }
        }
        if (same >= treeTypes[species].variants.length && mixed < same) {
          spread *= treeTypes[species].radius/treeTypes[other].radius;
          species = other;
        }
      }
      return plant(species,x,z,spread,height,rng,bed);
    }

    // A few low groups on the front and sides of the retaining slopes frame the stairs.
    function slopeGrove(at, seed, groups, species = 'broadleaf') {
      const rng = seeded(seed);
      for (const [dx, dz, count, extent] of groups) {
        const angle = rng() * Math.PI * 2;
        for (let i = 0; i < count; i++) {
          const a = angle + i * 2.4;
          const offset = i ? extent * Math.sqrt(i / count) : 0;
          const x = at.x + dx + Math.cos(a) * offset, z = at.z + dz + Math.sin(a) * offset;
          const support = plantingSurface(x, z);
          if (support === null || support < LAND_Y + .22) continue;
          const small = i % 5 !== 0;
          const sp = species === 'mixed' ? (rng() < .42 ? 'pine' : 'broadleaf') : species;
          plantWood(sp, x, z, small ? .42 + rng() * .34 : .86 + rng() * .24,
            small ? .28 + rng() * .30 : .70 + rng() * .26, rng);
        }
      }
    }
    const westParkTrees = seeded(0x7ef245df);
    for (const {species,x,z,spread,height} of towerPark.plantBeds) plant(species,x,z,spread,height,westParkTrees);
    const forecourtTrees = seeded(0x753cb64), tingtaoTrees = seeded(0x73ad6);
    for (const [key, ground] of Object.entries(landmarkGrounds)) {
      for (const p of ground.shade) {
        if (key === 'xingyin') {
          plant('redwood', p.x, p.z, .84 + .26*tingtaoTrees(), .92 + .40*tingtaoTrees(), tingtaoTrees);
          continue;
        }
        const lakeside = key === 'qintai', forecourt = key === 'guiyuan';
        if (plant(lakeside ? 'willow' : 'broadleaf', p.x, p.z,
          lakeside || forecourt ? .73 : .87, lakeside ? .82 : forecourt ? .96 : .82, forecourtTrees) || key !== 'museum') continue;
        // Preserve the side courts when an exact point lies too close to a walk.
        const local = museum.worldToLocal(p.clone());
        for (const [side, along] of [[2.1,-3.7],[2.6,2.6],[-1.2,-4.3],[3.5,-5.4]]) {
          const q = museum.localToWorld(V(local.x+Math.sign(local.x)*side,0,local.z+along));
          if (plant('broadleaf', q.x, q.z, .71, .76, forecourtTrees)) break;
        }
      }
    }
    const spitTrees = seeded(0x674fc2a);
    for (const [x,z,scale] of [
      [-162,-126,.59],[-158,-126,.73],[-153,-125.8,.79],[-148,-124.8,.84],[-144,-125.5,.68],
      [-142,-130.3,.68],[-138,-129.1,.69],[-134,-128.8,.63],
      [-125,-130,.57],[-119,-133,.50],[-115,-135,.44],[-112,-137,.35],
      [-115,-145,.34],[-109.8,-145.6,.27],
      [-129,-119,.55],[-129,-115,.62]
    ]) plant(scale < .60 ? 'willow' : 'broadleaf', x, z, scale, .84*scale, spitTrees);
    slopeGrove(AT.tower, 0x15cd84a3, [
      [-22, 2, 11, 5.2], [-17.5, 10, 8, 5.1], [3.2, 23.8, 9, 4.9],
      [-31, -12, 8, 8.5], [-42, 2, 8, 10], [-29, 15, 10, 8.4],
      [-21, 22, 9, 6.4], [-34, 24, 6, 5.5], [18, -19, 6, 6.1], [29, 13, 8, 7.3],
      [-39, -3, 7, 6.2], [-25, -16, 6, 5.4]
    ], 'mixed');
    // 低松沿石阶两侧退开，高树留在台后，正面能看见入口和完整檐口。
    const moshan = seeded(0x87231d);
    for (const [x, z, size] of [
      [-19, -6, 2.06], [-17.1, 3, 1.86], [17.5, 1, 2.12], [20, -5, 1.64],
      [-15.8, 12, 1.87], [-10.1, 16.4, 1.68], [-13.6, 21, .83], [15.6, 13.3, 1.92],
      [10.2, 16.6, 1.86], [10.8, 22.2, 1.15], [-10.2, 26, 1.14], [-7.8, 30, 1.11]
    ]) {
      const p = chutian.localToWorld(V(x, 0, z));
      plant(z > 10 ? 'pine' : 'broadleaf', p.x, p.z, size, size, moshan, { yaw: moshan() * Math.PI * 2 });
    }
    // Lower the east row where the stair passes the pagoda, preserving the seed sequence.
    const pagoda = cityAtlas.sites.get('sakurapagoda').base.position;
    for (const sign of [-1, 1]) {
      for (let i = 0; i < 33; i++) {
        const z = 30 + i * 2.47 + moshan() * 1.6;
        const offset = i % 2 === 0 ? 11.8 : 6.25;
        const p = chutian.localToWorld(V(sign * (offset + moshan() * 2.4), 0, z));
        const gap = Math.hypot(p.x - pagoda.x, p.z - pagoda.z);
        const canopy = sign < 0 ? 1 : .39 + .61 * THREE.MathUtils.smoothstep(gap, 6, 18);
        const size = (.95 + moshan() * .54) * canopy;
        plantWood(moshan() < .38 ? 'pine' : 'broadleaf', p.x, p.z, size, size * .95, moshan,
          { yaw: moshan() * Math.PI * 2 });
      }
    }
    slopeGrove(AT.chutian, 0x88731bf, [
      [-16, 13, 7, 7.5], [20, 13, 9, 9.3], [-12, 30, 7, 6.9], [11, 30, 7, 5.1]
    ], 'pine');
    // Keep the eastern entrance to the hill wooded without screening its twin towers.
    const grove = seeded(0x37aa13);
    function smallGrove(site, positions) {
      for (const [x, z, size] of positions) {
        const s = size ?? .24 + grove() * .17;
        plant(grove() > .52 ? 'pine' : 'broadleaf', site.x + x, site.z + z,
          s, s * .94, grove, { yaw: grove() * Math.PI * 2 });
      }
    }
    smallGrove(cityAtlas.sites.get('chugate').base.position, [
      [-4,-2], [-4.4,1.1], [-4,3], [-4,6], [-3,9], [-6.3,4], [-6,8], [-6.2,12,.55],
      [-4.9,13], [-2.5,12], [2.7,11], [4,8], [4.9,10], [6,8], [7,9], [10,10],
      [13,11], [15,10], [18,12], [18,14], [20,11], [22,13], [24,11], [27,10]
    ]);
    smallGrove(cityAtlas.sites.get('changchun').base.position, [
      [-8.4,5], [-8.7,2], [-10.6,2.6], [-9.3,-2], [-7,-7], [-8.6,-8.4],
      [-3,-9], [0,-9,.51], [4,-9.5], [8,-7], [10.1,-5,.44], [9.4,-2], [9.8,1]
    ]);
    smallGrove(hongshan.position, [
      [-11,-4,.84], [-11,2,.65], [-10.8,6,.59], [-11.6,9,.44], [-11.1,13,.58],
      [-11,16,.62], [11,4,.73], [11,7,.48], [12.6,9,.82], [11,11,.53], [11.4,16,.75]
    ]);
    slopeGrove(AT.tv, 0x855733e, [
      [-19, -11, 8, 7.5], [-19, 13, 6, 7.0], [-36, 14, 8, 8.4], [-8, -15, 5, 5.8]
    ], 'pine');

    // 武大樱花大道：双列交错、小组连续，道路口与斋舍前留白。
    {
      const rng = seeded(0x6fbd3a61);
      const axis = [geo(114.3585, 30.5392), geo(114.3622, 30.5397), geo(114.3672, 30.5408)];
      for (let arm = 1; arm < axis.length; arm++) {
        const a = axis[arm - 1], b = axis[arm], dx = b.x - a.x, dz = b.z - a.z;
        const length = Math.hypot(dx, dz);
        for (const side of [-1, 1]) for (let along = side > 0 ? 2.5 : 4.8, i = 0; along < length - 1; along += 4.4, i++) {
          if (i % 6 === 4 || (i % 6 === 5 && side > 0)) continue;
          const offset = side * (3.6 + rng() * .7), t = along / length;
          const spread = .71 + rng() * .37;
          plant('cherry', a.x + dx * t - dz / length * offset, a.z + dz * t + dx / length * offset,
            spread, .83 + rng() * .31, rng);
        }
      }
    }
    slopeGrove(AT.wuda, 0x6fc371, [
      [-24, -7, 6, 6.4], [-21, 11, 6, 7.2], [23, -5, 8, 9.7], [21, 13, 6, 6.2]
    ], 'cherry');

    const vergeTrees = seeded(0x6e43f8);
    for (const [i, p] of cityGround.verges.entries()) {
      if (i % 9 === 5) continue;
      const spread = .47+vergeTrees()*.26;
      plant(i % 6 === 2 ? 'willow' : 'broadleaf', p.x, p.z, spread, .52+vergeTrees()*.28, vergeTrees);
    }

    // 连片林冠沿坡脊聚合，林缘以小树断续过渡。
    const priorityHills = ['蛇山', '龟山', '磨山', '珞珈山', '洪山'];
    const lockHills = ['蛇山', '龟山'];
    function dressHill(h, seed, spacing, density, pineRatio, crown = 1) {
      if (!h) return;
      const rng = seeded(seed);
      const lock = lockHills.includes(h.name);
      const xStart = h.name === '蛇山' ? h.x0 - 14 : h.x0;
      for (let x0 = xStart + spacing / 2; x0 < h.x1; x0 += spacing) {
        for (let z0 = h.z0 + spacing / 2; z0 < h.z1; z0 += spacing) {
          const x = x0 + (rng() - .5) * spacing * .95, z = z0 + (rng() - .5) * spacing * .95;
          let high = sampleField(h.f, x, z);
          if (lock) {
            const surf = plantingSurface(x, z);
            if (surf !== null) high = Math.max(high, surf - LAND_Y);
          }
          // Fine 30 m surveys keep narrower slopes; let their woods reach further down the foot.
          const foot = lock ? 1.15 : (Math.abs(h.f.dx) > 4 ? 2.4 : 1.2);
          if (high < foot) continue;
          const clusters = .54 + .23 * Math.sin(x * .064 + z * .037)
            + .21 * Math.cos(z * .147 - x * .031) + .13 * Math.sin(x * .175 + z * .118);
          const edge = THREE.MathUtils.smoothstep(high, foot, 9.2);
          if (rng() > clusters * density * (.37 + edge * .77)) continue;
          const spread = (.58 + rng() * .59 + (rng() > .88 ? .28 : 0)) * (.71 + edge * .36) * crown;
          const height = spread * (.87 + rng() * .52);
          const inBlossomGarden = h.name === '磨山' && x > h.peak.x + 14 && z > h.peak.z + 10;
          const species = inBlossomGarden && rng() < .65 ? 'cherry' : (rng() < pineRatio ? 'pine' : 'broadleaf');
          plantWood(species, x, z, spread, height, rng);
        }
      }
    }
    // 龟蛇二山锁江：林冠更密、松更多、冠更大，从两江远景看是两片连绵的深色山林。
    for (const [index, name] of priorityHills.entries()) {
      const lock = lockHills.includes(name);
      dressHill(HILL[name], 0x34862303 + index * 13201, lock ? 2.60 : name === '珞珈山' ? 5.6 : 5.25, lock ? 1.95 : 1,
        lock ? .66 : name === '磨山' || name === '珞珈山' ? .32 : .54, lock ? 1.48 : 1);
    }
    HILLS.filter(h => !priorityHills.includes(h.name)).forEach((h, i) =>
      dressHill(h, 0x5de1108 + 1729 * i, Math.abs(h.f.dx) > 4 ? 8.3 : 7, .69, .44));

    // 河岸按真实中泓线和半宽推算。岸线移入后再次检查实际支承面。
    function riverside(river, from, to, axis, side, seed, setback) {
      const rng = seeded(seed);
      let dist = 0, order = 0, segment = 0;
      let next = 3;
      for (let i = 1; i < river.s.length; i++) {
        const a = river.s[i - 1], b = river.s[i];
        if (Math.max(a.p[axis], b.p[axis]) < from || Math.min(a.p[axis], b.p[axis]) > to) continue;
        const dx = b.p.x - a.p.x, dz = b.p.z - a.p.z, length = Math.hypot(dx, dz);
        if (length < .001) continue;
        while (next < dist + length) {
          const t = Math.max(0, (next - dist) / length), w = a.w + t * (b.w - a.w);
          const midX = a.p.x + dx * t, midZ = a.p.z + dz * t;
          const coordinate = axis === 'x' ? midX : midZ;
          if (coordinate >= from && coordinate <= to) {
            const spread = .65 + rng() * .38, height = .71 + rng() * .49;
            const species = (order + segment) % 4 === 0 ? 'broadleaf' : 'willow';
            const drift = rng() * 1.35;
            for (const margin of [setback + drift, setback - 1.55, setback + 3.9]) {
              const off = side * (w + margin);
              if (plant(species, midX + dz / length * off, midZ - dx / length * off, spread, height, rng)) {
                if (order % 3 === 1 && segment % 2 === 0) {
                  const inner = side * (w + margin + 3.7);
                  plant('broadleaf', midX + dz / length * inner, midZ - dx / length * inner,
                    .43 + rng() * .16, .31 + rng() * .19, rng);
                }
                break;
              }
            }
          }
          order++;
          const endOfRow = order >= 5 + (segment % 3);
          next += endOfRow ? 12 + rng() * 14 : 4.4 + rng() * 2.2;
          if (endOfRow) { order = 0; segment++; }
        }
        dist += length;
      }
    }
    const west = geo(114.246, 30.54694).x, east = geo(114.280, 30.54694).x;
    const south = geo(114.3, 30.524).z, bend = geo(114.3, 30.554).z;
    const north = geo(114.3, 30.593).z, wharf = geo(114.3, 30.572).z;
    riverside(YZ, bend, south, 'z', +1, 0x38ef722, 7.1);
    riverside(YZ, north, south, 'z', -1, 0x7f163d3, 6.0);
    riverside(YZ, north, wharf, 'z', +1, 0x15b443d, 8.6);
    riverside(HAN, west, east, 'x', +1, 0x47afe13, 6.4);
    riverside(HAN, west, east, 'x', -1, 0x975fa3f, 5.9);

    // 东湖只在听涛陆岸与磨山入口留短组柳树，岛及游步道仍清楚可见。
    {
      const rng = seeded(0x5aed131), ring = LAKE;
      const island = xingyin.position, hill = HILL['磨山'];
      let previous = null;
      for (let i = 1; i < ring.length - 1; i++) {
        const [x, z] = ring[i];
        const toIsland = Math.hypot(x - island.x, z - island.z);
        const nearHill = hill && Math.hypot(x - hill.peak.x, z - hill.peak.z) < 71;
        if ((toIsland < 21 || toIsland > 65) && !nearHill) continue;
        if (previous && Math.hypot(x - previous.x, z - previous.z) < 8.0) continue;
        previous = { x, z };
        if (rng() < .36) continue;
        const dx = ring[i + 1][0] - ring[i - 1][0], dz = ring[i + 1][1] - ring[i - 1][1];
        const length = Math.hypot(dx, dz);
        if (length < .001) continue;
        for (const side of [-1, 1]) {
          const offset = side * (4.7 + rng() * 1.6);
          if (plant('willow', x + dz / length * offset, z - dx / length * offset,
            .79 + rng() * .22, .87 + rng() * .30, rng)) break;
        }
      }
    }

    // 街坊入口的短树列留出门窗、转角和交叉路口。
    {
      const rng = seeded(0x47f1e6b);
      for (const { a, b, width, planted } of cityGround.streets) {
        if (planted) continue; // These footpaths have individually placed shade trees.
        if (rng() > .51) continue;
        const dx = b.x - a.x, dz = b.z - a.z, length = Math.hypot(dx, dz);
        if (length < 9) continue;
        const side = rng() < .5 ? -1 : 1;
        const offset = side * (width / 2 + 2.22);
        const max = Math.min(length - 2.9, 20 + rng() * 12);
        for (let along = 3.4 + rng() * 2; along < max; along += 5.8 + rng() * 1.7) {
          const t = along / length;
          const px = a.x + dx * t, pz = a.z + dz * t;
          const ox = dz / length * offset, oz = dx / length * offset;
          const spread = .57 + rng() * .18, height = .55 + rng() * .28;
          if (!plant('broadleaf', px - ox, pz + oz, spread, height, rng))
            plant('broadleaf', px + ox, pz - oz, spread, height, rng);
        }
      }
    }

    // 龟山、蛇山脚的短树列到路口前收住，保留从江面看桥头堡的视线。
    const bridgeTrees = seeded(0x3be621);
    for (const {side,stations} of wuhanApproachFeatures) {
      // Move the last Snake Hill canopy to the outer bend so the inner curb overlooks the pavilion eaves.
      const verge = side === 0 ? [[.34,-1],[.44,-1],[.65,1],[.77,-1]]
                               : [[.32,1],[.42,1],[.62,-1],[.72,-1],[.80,-1]];
      for (const [fraction,bank] of verge) {
        const row = stations[Math.round(fraction*(stations.length-1))];
        const spread = .65+bridgeTrees()*.15;
        for (const setback of [3.7,5.2]) {
          const offset = bank*(row.half+setback);
          if (plant('broadleaf',row.center.x+row.normal.x*offset,row.center.z+row.normal.z*offset,
            spread,spread*.91,bridgeTrees)) break;
        }
      }
    }

    // Local additions use their own planting sequence so streets elsewhere retain their composition.
    const frontageTrees = seeded(0x7f302e);
    for (const {x,z} of cityGround.bridgeGardens) {
      const spread = .52+.20*frontageTrees();
      plant('broadleaf',x,z,spread,spread*.94,frontageTrees);
    }

    // Apply the new walks and their clearings after generating the original planting batches.
    occupied = cityGround.occupied;
    cityGround.occupiedBeforeRiverfront = null;
    cityGround.riverfrontPaths.forEach(indexRoad);
    const removed = new Set();
    for (const model of Object.values(treeTypes)) {
      model.instances = model.instances.filter(({elements:e}) => {
        const x=e[12], z=e[14], radius=model.radius*Math.hypot(e[0],e[2]);
        const nearWalk = roadCells.get(keyAt(...cell(x,z)))?.some(road =>
          road.riverfront && distanceTo(x,z,road.a,road.b) < road.width/2+radius*.65+.48);
        if (!nearWalk && !riverfrontOpening(x,z,1.5) && !occupied(x,z,radius*.81+.42)) return true;
        removed.add(keyAt(x,z));
        return false;
      });
    }
    for (let i=groundContacts.length-1;i>=0;i--) {
      const contact = groundContacts[i];
      if (contact.tree && removed.has(keyAt(contact.x,contact.z))) groundContacts.splice(i,1);
    }
    for (const [key, trees] of trunks) {
      trunks.set(key,trees.filter(({x,z}) => !removed.has(keyAt(x,z))));
    }

    // 樱花大道跟随老斋舍的朝向。两列树穴分置在园路（局部 z=13）两侧，
    // 避开三条石阶。花冠停在三四层窗前，露出屋顶的绿琉璃瓦。
    const avenue = seeded(0x1831ba);
    function cherryRow(z, beds) {
      for (const x of beds) {
        const p = wuda.localToWorld(V(x, 0, z + .24 * (avenue() - .5)));
        const spread = .54 + .13 * avenue(), height = .39 + .105 * avenue();
        plant('cherry', p.x, p.z, spread, height, avenue, { yaw: avenue() * 2 * Math.PI });
      }
    }
    cherryRow(10.1, [-24.1, -21, -17.94, -9.23, -7.02, 3.34, 9.71, 15.7, 19.36, 23.1]);
    cherryRow(17.65, [-23.97, -21.25, -15.39, -12.6]);
    cherryRow(16.19, [-5.69, -2.63, 3.76, 7.85, 12.8, 16.6, 21.9]);

    const bankShade = seeded(0x2c7bbe);
    for (const { groves } of riverfrontBlocks) {
      for (const { species, positions } of groves) {
        for (const [i,[x,z]] of positions.entries()) {
          if (riverfrontOpening(x,z,2)) continue;
          const canopy = i===0 || i===3;
          plant(canopy ? species : 'broadleaf',x,z,canopy ? .75 : .53,canopy ? .78 : .57,bankShade);
        }
      }
    }

    // Shift the few canopies that cross the lowest views from the riverwalk.
    const pocketTrees = seeded(0xa9b602);
    for (const {species,from,targets} of [
      {species:'willow',from:[-86.54,75.07],targets:[[-77.5,75],[-78.5,75],[-79.5,75]]},
      {species:'broadleaf',from:[-87.27,80.13],targets:[[-78.8,80.9],[-76.5,80.4],[-75,79.7]]},
      {species:'willow',from:[-92.15,105.14],targets:[[-83.1,105.6],[-81.5,102.3],[-79,104.1]]},
    ]) {
      const model=treeTypes[species];
      const index=model.instances.findIndex(({elements:e})=>Math.hypot(e[12]-from[0],e[14]-from[1])<.10);
      if (index<0) continue;
      const e=model.instances[index].elements, x=e[12], z=e[14];
      if (targets.some(([u,v])=>!riverfrontOpening(u,v,1.5) &&
        plant(species,u,v,.66,Math.min(e[5],.78),pocketTrees))) {
        model.instances.splice(index,1);
        const last=groundContacts.findIndex(p=>p.tree && p.x===x && p.z===z);
        if (last>=0) groundContacts.splice(last,1);
        const key=keyAt(...cell(x,z));
        trunks.set(key,trunks.get(key).filter(p=>p.x!==x||p.z!==z));
      } else {
        e[5]*=.52;
      }
    }

    // Smaller crowns belong to the inland gardens rather than the open river edge.
    const laneGrove = seeded(0x5a71bea);
    for (const [x,z,spread,height] of [
      [-215.40,40.67,.44,.34],[-216.88,42.40,.37,.27],[-231.70,43.62,.39,.29],
      [-50.70,79.20,.46,.35],[-51.95,77.66,.36,.29],[-43.10,62.20,.44,.31],
      [-40.72,54.21,.35,.27],
    ]) plant('broadleaf',x,z,spread,height,laneGrove);

    // Four tended plots add shade and crops to the existing blocks without reseeding street planting.
    function plantCultivatedCourts() {
      const gardens=[
        {name:'汉阳树荫小院', at:[-217,2.4], extent:[3.65,1.70], yaw:.15, tree:[-1.16,.05,.72,.68], layout:'shade'},
        {name:'汉阳竹篱菜畦', at:[-212,25.2], extent:[3.50,1.90], yaw:.20, tree:[-1.94,.32,.68,.58], layout:'beds'},
        {name:'武昌木架菜圃', at:[-50,113.4], extent:[3.65,1.76], yaw:.24, tree:[1.76,-.24,.68,.62], layout:'trellis'},
        {name:'武昌石沿树庭', at:[-68,89.1], extent:[3.46,1.66], yaw:.15, tree:[.80,.20,.71,.67], layout:'stone'},
      ];
      const soil=vergeWash(.32,['#8e795e','#b7a681']);
      const trenches=inkMat(.30,false,['#76674c','#a99874']);
      const cropInk=[
        inkMat(.27,true,['#4b654b','#87936c']),
        inkMat(.31,true,['#617857','#abb181']),
      ];
      const caneInk=inkMat(.53,false,['#776850','#a69167']);
      const rockInk=inkMat(.49,false,['#73736a','#b4ac90']);
      const lowStone=new THREE.IcosahedronGeometry(.7,0);
      const paths=[...cityGround.streets,...cityGround.courtyardPaths];
      const closePaths=([x,z])=>paths.filter(({a,b})=>x>Math.min(a.x,b.x)-6&&x<Math.max(a.x,b.x)+6&&
        z>Math.min(a.z,b.z)-6&&z<Math.max(a.z,b.z)+6);
      for (const [index,{name,at:[x,z],extent:[a,b],yaw,tree,layout}] of gardens.entries()) {
        const ground=[], alpha=[], furrows=[], foliage=[[],[]], cane=new Acc(), stones=new Acc();
        const rng=seeded(0xf1bd9d+index*167);
        const nearby=closePaths([x,z]);
        const c=Math.cos(yaw),s=Math.sin(yaw);
        function at(u,v,pad=.12) {
          const X=x+c*u+s*v, Z=z-s*u+c*v;
          if (occupied(X,Z,pad) || !offBridge(X,Z) || nearby.some(path=>
            distanceTo(X,Z,path.a,path.b)<path.width*.5+pad)) return null;
          const y=plantingSurface(X,Z);
          return y===null || y>LAND_Y+.35 ? null : V(X,y,Z);
        }
        const shade=at(tree[0],tree[1],.45);
        if (shade) plant('broadleaf',shade.x,shade.z,tree[2],tree[3],rng);
        function quad(target,p,q,r,t,lift) {
          if (!p||!q||!r||!t) return false;
          for (const v of [p,r,q,q,r,t]) target.push(v.x,v.y+lift,v.z);
          return true;
        }
        const corners=[[-.86,-.82],[-.28,-.97],[.54,-.90],[.93,-.64],[.99,.48],[.59,.94],
          [-.32,.83],[-.92,.66],[-1,.06]];
        for (let i=0;i<corners.length;i++) {
          const [u0,v0]=corners[i], [u1,v1]=corners[(i+1)%corners.length];
          const p=at(u0*a*.72,v0*b*.72), q=at(u1*a*.72,v1*b*.72);
          const r=at(u0*a,v0*b), t=at(u1*a,v1*b);
          const center=at(0,0);
          if (p&&q&&center) {
            for (const v of [center,q,p]) ground.push(v.x,v.y+.042,v.z);
            alpha.push(.81,.66,.66);
          }
          if (quad(ground,p,q,r,t,.042)) alpha.push(.66,0,.66,.66,0,0);
        }
        function rosette(u,v,h,patch) {
          const p=at(u,v,.20);
          if (!p || (shade && p.distanceTo(shade)<.28)) return;
          const leaves=foliage[patch];
          for(let i=0,n=4+Math.floor(rng()*3);i<n;i++){
            const angle=i*2.399+rng()*.75, dx=Math.cos(angle),dz=Math.sin(angle);
            const length=h*(.62+.46*rng()), width=length*(.29+.26*rng());
            const a=p.clone().add(V(dx*.30*length-dz*width,h*.56,dz*.30*length+dx*width));
            const b=p.clone().add(V(dx*.27*length+dz*width,h*.62,dz*.27*length-dx*width));
            const tip=p.clone().add(V(dx*length,h*(.75+.37*rng()),dz*length));
            leaves.push(...p.toArray(),...a.toArray(),...tip.toArray(),...p.toArray(),...tip.toArray(),...b.toArray());
          }
        }
        if (layout==='beds' || layout==='trellis') {
          const count=layout==='beds'?3:4, along=layout==='beds'?.37:.48;
          const lo=layout==='beds'?-1.04:-3.13, hi=layout==='beds'?2.81:.42;
          for (let row=0;row<count;row++) {
            const v=(row-(count-1)*.5)*along*1.49;
            const offset=.10*Math.sin(row*1.75);
            for (let k=0,n=Math.ceil((hi-lo)/.31);k<n;k++) {
              const u=lo+(hi-lo)*k/n+offset, end=lo+(hi-lo)*(k+1)/n+offset;
              quad(furrows,at(u,v-.16),at(end,v-.16),at(u,v+.16),at(end,v+.16),.066);
              const h=layout==='beds'?.21:.25;
              rosette((u+end)*.5,v+(rng()-.5)*.13,h+rng()*.17,(row+k%3)%2);
            }
          }
        } else {
          const patches=layout==='shade' ? [[1.1,-.56,7,.76],[1.98,.36,5,.52]] : [[-1.88,-.48,10,.70],[1.81,.82,5,.45]];
          for(const [u,v,count,radius] of patches) for(let i=0;i<count;i++){
            const a=i*2.4, r=radius*Math.sqrt(i/count);
            rosette(u+r*Math.cos(a),v+r*Math.sin(a),.27+rng()*.20,i%2);
          }
        }
        function frame(u0,u1,v,height,trellis) {
          const bases=[];
          const count=trellis?4:7;
          for (let i=0;i<count;i++) {
            const t=i/(count-1), base=at(THREE.MathUtils.lerp(u0,u1,t),v+.07*Math.sin(i*1.37));
            if (!base) return;
            bases.push(base);
          }
          for (const [i,base] of bases.entries()) {
            const top=base.clone().add(V(.025*Math.sin(i),height+.04*Math.cos(i*2.41),.03*Math.cos(i)));
            cane.beam(base,top,trellis?.078:.048);
            if (!i) continue;
            const prev=bases[i-1];
            for(const level of trellis?[height*.9,height*.60]:[height*.7,height*.31])
              cane.beam(prev.clone().add(V(0,level,0)),base.clone().add(V(0,level,0)),trellis?.063:.040);
            if (trellis) {
              const t=i/(bases.length-1);
              rosette(THREE.MathUtils.lerp(u0,u1,t)-.20,v+.21,.62+rng()*.23,i%2);
            }
          }
        }
        if (layout==='beds') frame(-.94,2.20,1.46,.55,false);
        if (layout==='trellis') frame(-2.52,.02,1.24,1.16,true);
        if (layout==='shade' || layout==='stone') {
          const v=layout==='shade'?-1.10:1.22;
          for (let i=0,n=layout==='shade'?5:11;i<n;i++) {
            const u=layout==='shade'?-2.72+i*.42:-2.52+i*.43;
            const p=at(u,v+.10*Math.sin(i*.86));
            if (!p || i%5===4) continue;
            stones.place(lowStone,p.x,p.y+.07,p.z,.31+rng()*.16,.12+rng()*.07,.20+rng()*.14,yaw+rng()*.32);
          }
        }
        function tag(mesh,label,material) {
          mesh.name=name+' · '+label;
          mesh.userData.landscapeSurface={group:'两岸街坊栽培小院',name:mesh.name,material};
          mesh.userData.detailSize=1.12;
          mesh.userData.vergePlanting=true;
          scene.add(mesh);
        }
        function show(positions,ink,label,material,cover) {
          if (!positions.length) return;
          const geometry=new THREE.BufferGeometry();
          geometry.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
          if (cover) geometry.setAttribute('vergeCover',new THREE.Float32BufferAttribute(cover,1));
          geometry.computeVertexNormals();
          tag(new THREE.Mesh(geometry,ink),label,material);
        }
        show(ground,soil,'院土','BankGrass',alpha);
        show(furrows,trenches,'菜畦垄沟','Path');
        foliage.forEach((positions,i)=>show(positions,cropInk[i],i?'浅青菜叶':'深青菜叶','Reeds'));
        if (cane.l.length) tag(cane.mesh(caneInk,false),'竹木围架','BoatLoad');
        if (stones.l.length) tag(stones.mesh(rockInk,false),'低矮散石','ShoreStone');
      }
    }
    plantCultivatedCourts();

    // 外围湖山洲滩与省博园林植栽：用独立随机种子补齐东湖全岸、磨山北半岛、沙湖/月湖与省博周边林带，
    // 不改动既有街道与核心区任何一棵树的排布。
    function plantOuterGroves() {
      const rng = seeded(0x20261206);
      const clearCore = (x, z) => Math.hypot(x, z) > 375 && !inGuard(cityGround.coreGuards, x, z, 14);
      // 1. 省博与听涛园林：绕开前庭正门视线，在两侧与湖岸成丛植松、樟与垂柳。
      if (AT.museum) {
        for (let i = 0; i < 120; i++) {
          const angle = rng() * Math.PI * 2, radius = 34 + rng() * 98;
          const x = AT.museum.x + Math.cos(angle) * radius, z = AT.museum.z + Math.sin(angle) * radius;
          // 留出东南正门前庭与行吟阁步道视线
          if (x > AT.museum.x - 12 && x < AT.museum.x + 48 && z > AT.museum.z - 18 && z < AT.museum.z + 36) continue;
          if (!clearCore(x, z)) continue;
          const cluster = .5 + .5 * Math.sin(x * .07 + z * .05);
          if (rng() > .35 + .55 * cluster) continue;
          const species = rng() < .32 ? 'willow' : (rng() < .58 ? 'pine' : 'broadleaf');
          const s = .58 + rng() * .42;
          plant(species, x, z, s, s * (.85 + rng() * .35), rng);
        }
      }
      // 2. 群湖断续柳岸（东湖外圈、沙湖、月湖等）：成组聚散，留出大片观水留白。
      for (const [li, ring] of LAKES.entries()) {
        let prev = null;
        for (let i = 1; i < ring.length - 1; i += 3) {
          const [x, z] = ring[i];
          if (prev && Math.hypot(x - prev.x, z - prev.z) < 15) continue;
          // 聚散节律：每隔一段留出开阔水岸
          const rhythm = Math.sin(x * .031 + z * .027 + li * 1.7) + .5 * Math.cos(z * .063 - x * .019);
          if (rhythm < .15 || rng() < .38) continue;
          prev = { x, z };
          const dx = ring[i + 1][0] - ring[i - 1][0], dz = ring[i + 1][1] - ring[i - 1][1];
          const len = Math.hypot(dx, dz);
          if (len < .01) continue;
          for (const side of [-1, 1]) {
            const off = side * (5.2 + rng() * 3.4);
            const px = x + dz / len * off, pz = z - dx / len * off;
            if (!clearCore(px, pz)) continue;
            const species = rng() < .68 ? 'willow' : 'broadleaf';
            const s = .64 + rng() * .34;
            if (plant(species, px, pz, s, s * (.88 + rng() * .32), rng)) {
              if (rng() < .45) {
                const s2 = .48 + rng() * .26;
                plant('broadleaf', px + dz / len * side * 3.8 + (rng() - .5) * 3, pz - dx / len * side * 3.8 + (rng() - .5) * 3, s2, s2 * .85, rng);
              }
              break;
            }
          }
        }
      }
      // 3. 东湖落雁/吹笛半岛、省博至武大湖滨林廊与沙湖林斑：攒三聚五的疏林松樟群。
      const woodlandZones = [
        [488, -52, 52, 68, .36], [645, -365, 135, 105, .44], [855, -265, 145, 115, .48],
        [935, -95, 135, 115, .48], [885, 65, 120, 95, .46], [565, 175, 95, 80, .34],
        [240, -95, 75, 45, .28], [-395, -55, 80, 65, .28]
      ];
      for (const [cx, cz, rx, rz, pineShare] of woodlandZones) {
        const count = Math.round(rx * rz * .0085);
        for (let i = 0; i < count; i++) {
          const u = (rng() * 2 - 1) * rx, v = (rng() * 2 - 1) * rz;
          if ((u / rx) ** 2 + (v / rz) ** 2 > 1) continue;
          const x = cx + u, z = cz + v;
          if (!clearCore(x, z)) continue;
          const grove = Math.sin(x * .052 + z * .041) + .6 * Math.cos(z * .089 - x * .033);
          if (grove < .22 || rng() < .32) continue;
          const species = rng() < pineShare ? 'pine' : (rng() < .12 ? 'cherry' : 'broadleaf');
          const s = .68 + rng() * .48;
          plant(species, x, z, s, s * (.86 + rng() * .38), rng);
        }
      }
    }
    plantOuterGroves();

    // Frame the walk with low, irregular groups. Keep the sight line below
    // the lintels and leave gaps on the south slope above Luomei Pavilion.
    const hillside = seeded(0x563e9ff);
    for (const [x, z, species, size] of [
      [20.3, 5.4, 'pine', .60], [26.2, 4.7, 'broadleaf', .47], [29, 6.1, 'pine', .50],
      [38, 6.8, 'pine', .52], [40.2, 7.3, 'broadleaf', .41], [48.5, 10.3, 'pine', .52],
      [60.9, -1.2, 'pine', .46], [62.4, -.8, 'broadleaf', .39],
      [68.2, 5.4, 'pine', .42], [73.5, 5.8, 'broadleaf', .38],
      [76.2, 6, 'pine', .49], [80.6, 7.1, 'broadleaf', .32], [82.3, 16.9, 'pine', .40],
      [70.1, 30.4, 'broadleaf', .47], [73, 29.1, 'pine', .61], [62, 27.5, 'pine', .46]
    ]) plant(species, x, z, size, size * .8, hillside);
    // 林带落在水岸、测绘绿地和缓坡上。每丛的树根单独贴地，留出屋基、路口和登山步道。
    function plantSurveyGroves() {
      const rand = seeded(0x572013);
      const points = [], traits = [];
      function soil(x,z) {
        if (streetIndex.at(x,z).some(r => distanceToPath(x,z,r) < r.width*.5+.72)) return;
        const [i,j] = cell(x,z);
        if (roadCells.get(keyAt(i,j))?.some(r => distanceTo(x,z,r.a,r.b) < r.width/2+1)) return;
        if (cityGround.occupied(x,z,1.4) || (roadAt(x,z)?.distance ?? Infinity) < 9 ||
            BRIDGES.some(([a,b]) => distanceTo(x,z,a,b) < 11) ||
            landmarkGrids.some(b => x>b.min.x-2 && x<b.max.x+2 && z>b.min.z-2 && z<b.max.z+2)) return;
        if (Math.abs(x-AT.chutian.x) < 7 && z>AT.chutian.z && z<AT.chutian.z+94) return;
        return plantingSurface(x,z);
      }
      function crown(x,z,size) {
        const y = soil(x,z);
        if (y == null || y < .47) return;
        points.push(x,y,z);
        traits.push(size,rand());
      }
      const {width,height,step} = URBAN;
      const data = townMap.image.data;
      for (let j=1; j<height-1; j++) for (let i=1; i<width-1; i++) {
        const k = 4*(j*width+i), wet = data[k+3]/255;
        const density = data[k+1]/255 + Math.min(.42,wet) * .82;
        if (wet>.8 || density<.13 || rand() > .58*density*density) continue;
        const x = URBAN.x+(i+rand())*step, z = URBAN.z+(j+rand())*step;
        if (Math.hypot((x-135)*.78,z+100)>886 || inGuard(cityGround.coreGuards,x,z,8)) continue;
        const extent = 3+rand()*3.6, size = 2.25+rand()*3.3;
        for (let n=0; n<1+3*density; n++) {
          const a = n*2.4+rand(), d = n ? rand()*extent : 0;
          crown(x+d*Math.cos(a), z+d*Math.sin(a), size*(.64+.56*rand()));
        }
      }
      // 顺湖岸内侧布短柳带。实际岸线决定哪一侧是陆地，保留绿道和观水豁口。
      for (const ring of LAKES) for (let i=1; i<ring.length; i++) {
        const [x,z] = ring[i], [u,v] = ring[i-1];
        if (rand() > .68 || inGuard(cityGround.coreGuards,x,z,12)) continue;
        const length = Math.hypot(x-u,z-v);
        if (length<.01 || Math.sin(x*.045+z*.072)+Math.sin(z*.05-x*.019)<-.44) continue;
        for (const side of [-1,1]) {
          const dx = side*(z-v)/length, dz = side*(u-x)/length;
          if (!onLand(x+dx*3,z+dz*3)) continue;
          for (let n=0; n<4; n++) {
            const d = 5+rand()*6.5, s = (n-1.5)*2.6;
            crown(x+dx*d+dz*s,z+dz*d-dx*s,2.4+rand()*3.1);
          }
        }
      }
      addTownGroves(points,traits);
      // 按坡脚的林地覆盖率布置小灌丛，给院内、坡道与石阶两侧留净空。
      // 只留露出地面的半冠，稍错开肩线，沿用圆弧法线，近看也没有硬折面。
      const leaf = new THREE.SphereGeometry(1,9,2,0,2*Math.PI,0,.60*Math.PI), beds = new Acc();
      const p = leaf.attributes.position;
      for (let i=0; i<p.count; i++) {
        const x = p.getX(i), z = p.getZ(i);
        p.setY(i,p.getY(i)+.16*Math.sin(4*x+z)*Math.sin(5*z-x));
      }
      const sites = [AT.tower,AT.tv,AT.wuda,AT.chutian,AT.hongshan];
      for (const site of sites) {
        let count = 0;
        for (let i=0; i<480 && count<152; i++) {
          const a = rand()*2*Math.PI, d = 12+rand()*41;
          const x = site.x+Math.cos(a)*d, z = site.z+Math.sin(a)*d*.68;
          const cover = townCover(x,z);
          if (!cover || cover.trees < .18 || cover.built > .75 || (soil(x,z) ?? 0) < LAND_Y+.1) continue;
          const span = .51 + rand()*.97;
          for (let j=0; j<5; j++) {
            const u = x+(rand()-.5)*3*span, v = z+(rand()-.5)*1.82*span;
            const g = soil(u,v);
            if (g == null || g < LAND_Y+.14 ||
                parkCourts.some(court=>inPoly(court,u,v)) ||
                towerPark.assetBounds.some(b=>u>b.min.x-1 && u<b.max.x+1 && v>b.min.z-1 && v<b.max.z+1)) continue;
            const w = (.62+.69*rand())*span, h = w*(.35+.37*rand());
            beds.place(leaf,u,g-h*.11,v,w,h,w*(.61+.39*rand()),a+j*1.9);
            groundContacts.push({x:u,z:v,rx:w,rz:w*.76,c:1,s:0,tree:true});
            count++;
          }
        }
      }
      leaf.dispose();
      if (!beds.l.length) return;
      const material = lowFoliage(.32);
      const bushes = beds.mesh(material,false);
      bushes.name = '山麓 · 贴地林下灌丛';
      bushes.userData.landscapeSurface = {group:'山林',name:bushes.name,material:'BankGrass'};
      bushes.raycast = () => {};
      scene.add(bushes);
      app.cleanups.push(()=>{bushes.geometry.dispose(); material.dispose();});
    }
    plantSurveyGroves();

    // 多轮邻域着色松弛：压低 9 单位内同树种相邻重复对。
    for (const model of Object.values(treeTypes)) {
      const n = model.instances.length, k = model.variants.length;
      if (n < 2 || k < 2) continue;
      const adj = Array.from({ length: n }, () => []), grid = new Map();
      for (let i = 0; i < n; i++) {
        const ei = model.instances[i].elements, xi = ei[12], zi = ei[14];
        const [cx, cz] = cell(xi, zi);
        for (let ux = cx - 1; ux <= cx + 1; ux++) for (let uz = cz - 1; uz <= cz + 1; uz++) {
          for (const j of grid.get(keyAt(ux, uz)) ?? []) {
            const ej = model.instances[j].elements, d = Math.hypot(xi - ej[12], zi - ej[14]);
            if (d < 9) { adj[i].push([j, d]); adj[j].push([i, d]); }
          }
        }
        const key = keyAt(cx, cz);
        if (!grid.has(key)) grid.set(key, []);
        grid.get(key).push(i);
      }
      for (let pass = 0; pass < 3; pass++) {
        for (let i = 0; i < n; i++) {
          const m = model.instances[i];
          if (!adj[i].length) continue;
          const costs = Array.from({ length: k }, () => 0);
          for (const [j, d] of adj[i]) {
            costs[plantedVariants.get(model.instances[j])] += 1 + 1 / (1 + d * d);
          }
          plantedVariants.set(m, chooseVariant(costs, m.elements[12], m.elements[14]));
        }
      }
    }

    const paperTargets=[[-226,40],[-216.88,42.4],[-50.7,79.2],[-78.8,80.9],[-212,31]];
    const activePaperTrees=paperTargets.map(([x,z])=>V(x,z,0));

    // Paper branches sit on the same twig tips and move in the same wind as their trunk.
    function addPaperFoliage() {
      if (typeof laneFoliage==='undefined' || !laneFoliage) return;
      const model=treeTypes.broadleaf;
      const sprays=[];
      const material=new THREE.ShaderMaterial({
        side:THREE.DoubleSide,transparent:true,depthWrite:false,vertexColors:true,
        uniforms:{...fogU,...weatherU,...seasonU,atlas:{value:laneFoliage},paperStrength:{value:1}},
        vertexShader:vegetationWind+`
          attribute vec2 stemWind;
          attribute vec3 veil;
          varying vec2 vUV;
          varying vec3 vVeil;
          varying vec3 vInk;
          varying float vDistance;
          void main() {
            vec4 w=modelMatrix*vec4(position,1.);
            vec2 wind=windAt(modelMatrix[3].xz)*stemWind.x;
            w.xz+=wind*stemWind.y;
            vec4 view=viewMatrix*w;
            vDistance=-view.z;
            vUV=uv; vVeil=veil; vInk=color;
            gl_Position=projectionMatrix*view;
          }`,
        fragmentShader:`
          uniform sampler2D atlas;
          uniform vec3 uFog;
          uniform float uNear,uFar,paperStrength,uAutumn,uSnow;
          varying vec2 vUV;
          varying vec3 vVeil,vInk;
          varying float vDistance;
          void main(){
            vec4 wash=texture2D(atlas,vUV);
            float edge=min(min(vVeil.x,1.-vVeil.x),min(vVeil.y,1.-vVeil.y));
            float margin=mix(1.,smoothstep(0.,.11,edge),vVeil.z);
            float pigmentAlpha=smoothstep(.065,.73,wash.a)*margin*paperStrength;
            if (pigmentAlpha<.012) discard;
            float inkLight=dot(wash.rgb,vec3(.25,.60,.15));
            float leaf=smoothstep(.19,.53,inkLight);
            vec3 painted=mix(wash.rgb,vec3(inkLight)*vec3(.90,1.04,.98),.23);
            vec3 pigment=painted*mix(vec3(.87,.93,.91),vInk*1.47,leaf*.39);
            if (uAutumn + uSnow > .001) {
              if (uAutumn > .001) pigment = mix(pigment, vec3(.72, .54, .33) * (.68 + .42 * inkLight), uAutumn * .72);
              if (uSnow > .001) pigment = mix(pigment, uFog * .98, uSnow * smoothstep(.45, .85, vVeil.y) * .72);
            }
            gl_FragColor=vec4(mix(pigment,uFog,smoothstep(uNear,uFar,vDistance)),pigmentAlpha);
          }`,
      });
      for (const [tree,[x,z]] of paperTargets.entries()) {
        const matrix=model.instances.find(({elements:e})=>Math.hypot(x-e[12],z-e[14])<.12);
        if (!matrix) continue;
        const { paperSprigs } = model.variants[plantedVariants.get(matrix)];
        const base=V().setFromMatrixPosition(matrix), positions=[],uv=[],veil=[],pigments=[],wind=[],indices=[];
        const scale=V().setFromMatrixScale(matrix);
        for (let i=0;i<10;i++) {
          const {root,direction,tint}=paperSprigs[(i*5+tree)%paperSprigs.length];
          const theta=Math.atan2(direction.z,direction.x)+Math.sin(i*2.17+tree*.91)*1.14;
          const cut=i%3===2;
          const span=(cut?.72:1.21)+.21*Math.sin(i*2.41+tree);
          const height=(cut?.62:1.08)+.24*Math.cos(i*1.43+tree*.7);
          const u=V(Math.cos(theta)*span,.26*Math.cos(i*2.7),Math.sin(theta)*span);
          const v=V(direction.x*.25,height,direction.z*.25);
          const color=new THREE.Color(tint).lerp(new THREE.Color(i%3===1?'#89957e':'#708278'),.31);
          const start=positions.length/3;
          for (let row=0;row<3;row++) for (let col=0;col<3;col++) {
            const s=col/2,t=row/2;
            const bend=.31*Math.sin(Math.PI*s)*(t-.085);
            const local=root.clone().addScaledVector(u,s-.018).addScaledVector(v,t-.085)
              .add(V(-Math.sin(theta)*bend,0,Math.cos(theta)*bend));
            const shear=Math.max(local.y-.28,0)*.255;
            wind.push(model.wind,shear*shear*scale.y);
            positions.push(...local.applyMatrix4(matrix).sub(base).toArray());
            uv.push(cut?.53+s*.45:s,cut?.54+t*.44:t);
            veil.push(s,t,cut?1:0);
            pigments.push(color.r,color.g,color.b);
          }
          for (let row=0;row<2;row++) for (let col=0;col<2;col++) {
            const a=start+row*3+col;
            indices.push(a,a+1,a+3,a+1,a+4,a+3);
          }
        }
        const geo=new THREE.BufferGeometry();
        geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
        geo.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
        geo.setAttribute('color',new THREE.Float32BufferAttribute(pigments,3));
        geo.setAttribute('stemWind',new THREE.Float32BufferAttribute(wind,2));
        geo.setAttribute('veil',new THREE.Float32BufferAttribute(veil,3));
        geo.setIndex(indices);
        geo.computeBoundingSphere();
        const mesh=new THREE.Mesh(geo,material);
        mesh.name='两岸近树纸本枝叶 · '+(tree+1);
        mesh.position.copy(base);
        mesh.visible=false;
        const center=activePaperTrees[tree];
        mesh.onBeforeRender=()=>{
          material.uniforms.paperStrength.value=center.z;
          material.uniformsNeedUpdate=true;
        };
        scene.add(mesh);
        sprays.push({mesh,center});
      }
      // A nonzero projected canopy must justify the alpha coverage work. Perspective stays entirely in the geometry.
      const point=new THREE.Vector3();
      scene.onBeforeRender=(renderer,world,view)=>{
        if (view!==camera) return;
        const pixelScale=renderer.domElement.clientHeight*view.projectionMatrix.elements[5];
        for (const {mesh,center} of sprays) {
          const sphere=mesh.geometry.boundingSphere;
          const depth=-point.copy(sphere.center).add(mesh.position).applyMatrix4(view.matrixWorldInverse).z;
          const diameter=sphere.radius*pixelScale/Math.max(depth,.01);
          mesh.visible=depth>0 && diameter>52;
          center.z=mesh.visible ? THREE.MathUtils.smoothstep(diameter,52,78) : 0;
        }
      };
      app.cleanups.push(()=>{
        material.dispose();
        for (const {mesh} of sprays) mesh.geometry.dispose();
      });
    }
    addPaperFoliage();

    const brushSamples = { value: 0 };
    const brushPixelScale = { value: 0 };
    const preparePaper = scene.onBeforeRender;
    scene.onBeforeRender = (renderer, world, view, target) => {
      preparePaper.call(scene, renderer, world, view, target);
      brushSamples.value = target?.isWebGLMultisampleRenderTarget && target.samples > 1 ? 1 : 0;
      brushPixelScale.value = 2 / ((target?.height ?? renderer.domElement.height) * view.projectionMatrix.elements[5]);
    };

    // Color stores sRGB floats for the standalone map and the Blender capture.
    const plantMaterial = new THREE.ShaderMaterial({
      defines: { LEAF_BRUSH: 1 },
      vertexColors: true, side:THREE.DoubleSide, alphaToCoverage: true,
      // Covered samples replace RGB and keep the opaque washes already behind the ink.
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.ZeroFactor,
      blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
      extensions: { derivatives: true },
      uniforms: { ...fogU, ...weatherU, ...seasonU, uLight: sharedInk.uLight,
        uPaperTrees:{value:activePaperTrees}, uBrushSamples:brushSamples, uBrushPixelScale:brushPixelScale,
        uLeafLineRange:{value:leafLineRange} },
      vertexShader: vegetationWind + brushVertex + `
        attribute float windResponse;
        attribute vec3 crownCenter;
        uniform float uSpring;
        uniform vec3 uPaperTrees[${paperTargets.length}];
        varying vec3 vTint, vNormal, vWorld, vSprig;
        varying vec2 vTreeMeta;
        varying float vDistance;
        void main() {
          vec2 root = (modelMatrix * instanceMatrix[3]).xz;
          vTreeMeta = vec2(windResponse, fract(dot(root, vec2(.1731, .2917))));
          vec3 sprig=position;
          #ifdef LEAF_BRUSH
            // 春樱沿枝梢成簇，保留枝条和树冠骨架的位置。
            if (windResponse > .79 && windResponse < 1.05 && uSpring > .001) {
              vec3 tip = crownCenter.y > 0. ? crownCenter : leafCenter;
              sprig += (sprig - tip) * uSpring * (crownCenter.y > 0. ? .48 : .72);
            }
            bool onSprigBank=(root.x>-227. && root.x<-210. && root.y>30. && root.y<44.) ||
              (root.x>-80. && root.x<-50. && root.y>78. && root.y<82.);
            if(onSprigBank && (crownCenter.y>0. || leafCenter.y>0.)){
              for(int i=0;i<${paperTargets.length};i++){
                vec3 tree=uPaperTrees[i];
                vec2 offset=root-tree.xy;
                if(tree.z>.0 && dot(offset,offset)<.025){
                  bool cluster=crownCenter.y>0.;
                  vec3 bud=cluster ? crownCenter : leafCenter;
                  sprig=mix(sprig,bud,tree.z*(cluster ? .75 : .56));
                }
              }
            }
          #endif
          vec4 w = modelMatrix * instanceMatrix * vec4(sprig, 1.0);
          #ifdef LEAF_BRUSH
            placeBrush(w.xyz,root);
          #endif
          mat3 basis = mat3(instanceMatrix);
          vec3 scaled = normal / vec3(dot(basis[0], basis[0]), dot(basis[1], basis[1]), dot(basis[2], basis[2]));
          #ifndef TREE_BARK
            if (crownCenter.y > 0.) {
              // Normal Transfer：用树冠代理球法线软化碎叶受光，同时保留松针叶丛深墨层次
              vec3 proxyN = normalize(sprig - crownCenter + vec3(0., .32, 0.));
              scaled = normalize(mix(scaled, proxyN, .42));
            }
          #endif
          // Bark and foliage share a shear so branch tips stay inside their lobes.
          vec2 wind = windAt(root) * windResponse;
          float bendHeight = max(sprig.y - .28, 0.) * .255;
          w.xz += wind * bendHeight * bendHeight * length(mat3(modelMatrix) * basis[1]);
          vec3 worldNormal = mat3(modelMatrix) * basis * scaled;
          worldNormal.y -= dot(worldNormal.xz, wind) * bendHeight * .51;
          vNormal = normalize(worldNormal);
          vTint = color;
          vWorld = w.xyz;
          vSprig = position;
          vec4 view = viewMatrix * w;
          vDistance = -view.z;
          gl_Position = projectionMatrix * view;
        }`,
      fragmentShader: brushFragment + PIGMENT_KM + HEIGHT_MIST + `
        uniform vec3 uLight, uFog;
        uniform vec2 uLeafLineRange;
        uniform float uNear, uFar, uBrushSamples, uBrushPixelScale;
        uniform float uSpring, uAutumn, uSnow, uRain;
        varying vec3 vTint, vNormal, vWorld, vSprig;
        varying vec2 vTreeMeta;
        varying float vDistance;
        void main() {
          vec3 normal = normalize(gl_FrontFacing ? vNormal : -vNormal);
          float coverage = 1.;
          #ifdef LEAF_BRUSH
            vec2 footprint = fwidth(vBrush.xy);
            float pixel = max(footprint.x,footprint.y);
            float facing = vBrush.z<1.5 ? abs(dot(normal,normalize(cameraPosition-vWorld))) : 1.;
            // Projected pixel size stays finite even at a grazing edge.
            vec2 stamp = brushMask(facing,pixel,vDistance*uBrushPixelScale);
            float aa = vBrush.z<1.5 ? .055 : clamp(.62*pixel,.004,.13);
            coverage = smoothstep(-aa,aa,stamp.x);
            if (coverage<(uBrushSamples>.5 ? .06 : .5)) discard;
          #endif
          float light = dot(normal,normalize(uLight))*.5+.5;
          float depth = smoothstep(.23,.73,light);
          vec3 pigment = vTint*(.67+.38*depth);
          #ifndef TREE_BARK
            float nearCrown = 1.-smoothstep(140.,480.,vDistance);
            float bloom = smoothstep(.035,.22,vTint.r-vTint.g);
            vec3 shadowInk = mix(vec3(.095,.22,.165),vec3(.31,.19,.18),bloom);
            vec3 shadow = kmGlaze(vTint*.66,shadowInk,.80);
            vec3 middle = vTint*.85;
            vec3 sunlit = vTint*.96+mix(vec3(.088,.070,.036),vec3(.078,.052,.032),bloom);
            float broad = vnoise(vWorld.xz*.33+vSprig.y*.59);
            float band = light+(broad-.5)*.20*nearCrown;
            pigment = mix(shadow,middle,smoothstep(.26,.57,band));
            pigment = mix(pigment,sunlit,smoothstep(.59,.87,band));
            if(nearCrown>.001){
              float tips = vnoise(vSprig.xz*2.3+vWorld.xz*.92+vSprig.y);
              pigment += vec3(.092,.080,.044)*nearCrown*smoothstep(.55,.86,band)*smoothstep(.47,.79,tips);
            }
            #ifdef LEAF_BRUSH
              float closeInk = 1.-smoothstep(uLeafLineRange.x,uLeafLineRange.y,vDistance);
              if (vBrush.z<1.5) {
                float dry = smoothstep(.64,.86,stamp.y)*(1.-smoothstep(.04,.26,stamp.x));
                pigment *= (.94+.24*(stamp.y-.5))*mix(1.,.88,closeInk);
                pigment = mix(pigment,uFog,.22*dry);
              } else {
                float detail = 1.-smoothstep(.045,.18,pixel);
                float wet = (1.-smoothstep(.018,.13,stamp.x))*detail;
                float wash = smoothstep(.19,.82,vBrush.y);
                float load = vBrush.z>3.5 ? mix(1.,.85,detail) : mix(1.,vBrush.z<2.5 ? .80 : .73,closeInk);
                pigment *= (.86+.15*wash-.17*wet)*load;
                if (vBrush.z<2.5 && detail>.01) {
                  vec2 paper = vec2(vBrush.x+.11*vBrush.y,vBrush.y);
                  float fibre = vnoise(paper*vec2(24.,6.5)+vec2(vBrush.w*78.,11.));
                  float dry = smoothstep(.61,.89,fibre)*smoothstep(.045,.16,stamp.x)*detail;
                  pigment = mix(pigment,uFog,.39*dry);
                }
              }
            #endif
            if (uSpring + uAutumn + uSnow > .001) {
              float isRedwood = step(vTreeMeta.x, .41);
              float isPine = step(vTreeMeta.x, .58) - isRedwood;
              float isBroad = step(.58, vTreeMeta.x) * step(vTreeMeta.x, .79);
              float isCherry = step(.79, vTreeMeta.x) * step(vTreeMeta.x, 1.05);
              float isWillow = step(1.05, vTreeMeta.x);
              float crownShade = .76 + .28 * smoothstep(.24, .82, light);
              if (uSpring > .001) {
                pigment = mix(pigment, vec3(.99, .80, .78) * crownShade, uSpring * isCherry * .94);
                pigment = mix(pigment, vec3(.62, .69, .54) * crownShade, uSpring * isWillow * .52);
                pigment = mix(pigment, vec3(.45, .62, .46) * crownShade, uSpring * isRedwood * .50);
              }
              if (uAutumn > .001) {
                vec3 autumnBroad = mix(vec3(.73, .56, .33), vec3(.68, .36, .27), step(.68, vTreeMeta.y));
                pigment = mix(pigment, autumnBroad * crownShade, uAutumn * isBroad * .76);
                pigment = mix(pigment, vec3(.70, .61, .39) * crownShade, uAutumn * isWillow * .68);
                vec3 russet = mix(vec3(.62, .29, .17), vec3(.82, .49, .25), vTreeMeta.y);
                pigment = mix(pigment, russet * crownShade, uAutumn * isRedwood * .74);
              }
              if (uSnow > .001) {
                float leafSnow = uSnow * smoothstep(.42, .76, normal.y + (vnoise(vWorld.xz * .28 + vSprig.xz * .9) - .5) * .18)
                  * mix(1., .42, isPine);
                pigment = mix(pigment, uFog * .98, leafSnow * .84);
              }
            }
          #endif
          float treeMist = heightMist(vWorld, vDistance, uNear, uFar, uSnow, uRain);
          gl_FragColor = vec4(mix(pigment,uFog,treeMist),mix(1.,coverage,uBrushSamples));
        }`
    });
    plantMaterial.userData.windVegetation = true;
    // Distant crowns and bark have no brush coordinates. Compile out stamp sampling for them.
    const distantCanopyMaterial = plantMaterial.clone();
    distantCanopyMaterial.defines = {};
    distantCanopyMaterial.uniforms = plantMaterial.uniforms;
    distantCanopyMaterial.alphaToCoverage = false;
    distantCanopyMaterial.blending = THREE.NoBlending;
    const barkMaterial = distantCanopyMaterial.clone();
    barkMaterial.defines = { TREE_BARK: 1 };
    barkMaterial.side = THREE.FrontSide;
    barkMaterial.uniforms = plantMaterial.uniforms;
    plantMaterial.stencilRef = 1;
    app.cleanups.push(()=>{plantMaterial.dispose(); distantCanopyMaterial.dispose(); barkMaterial.dispose();});
    for (const [species, model] of Object.entries(treeTypes)) {
      const batches = model.variants.map(() => []);
      for (const matrix of model.instances) batches[plantedVariants.get(matrix)].push(matrix);
      model.variants.forEach(({ assets, midAssets, farAssets }, i) => {
        const matrices = batches[i];
        if (!matrices.length) return;
        const variant = i ? species + '_' + (i + 1) : species;
        for (const [part, geometry] of Object.entries(assets)) {
          const mesh = new THREE.InstancedMesh(geometry, part === 'wood' ? barkMaterial : plantMaterial, matrices.length);
          mesh.name = `Vegetation / ${species} / ${part}` + (i ? ' / ' + (i + 1) : '');
          mesh.userData.vegetation = { species, variant, part, material: part === 'wood' ? 'plantBark' : model.material };
          mesh.userData.farGeometry = farAssets[part];
          mesh.userData.midGeometry = midAssets[part];
          if (part === 'foliage') mesh.userData.farMaterial = distantCanopyMaterial;
          matrices.forEach((matrix, j) => mesh.setMatrixAt(j, matrix));
          mesh.instanceMatrix.needsUpdate = true;
          scene.add(mesh);
        }
      });
    }
  }
  await buildVegetation();

  // Small plants follow wall bases and fallow shoulders. Paths retain a clear strip.
  function plantLaneVerge() {
    const leafInk=inkMat(.34,true,['#606d51','#a4a473']);
    const stalkInk=inkMat(.37,true,['#736d4f','#b7a476']);
    const ink=vergeWash(.34,['#7b7d5e','#a9a585']);
    const rootSoil=vergeWash(.46,['#726d55','#a39c7e']);
    const rootInk=inkMat(.37,false,['#5e5846','#8f8065']);
    const paths=[...cityGround.streets,...cityGround.courtyardPaths];
    const beds=[
      ['汉阳滨水街巷地面',[
        [-215.2,38.0,4.8,1.22,-.10],[-221.9,45.3,3.3,1.72,.24],
        [-228.0,21.6,4.2,1.04,-.55],[-231.5,32.2,2.5,.84,-.78],
        [-230.1,43.3,3.3,1.24,.50],[-231.6,47.0,2.6,1.39,-.47],
        [-202.0,31.6,3.1,.93,.34],[-201.5,34.2,2.8,.83,.28],
      ]],
      ['武昌滨水街巷地面',[
        [-65.1,81.2,3.8,1.16,-.15],[-61.0,86.1,4.2,1.46,.06],
        [-55.2,84.2,2.8,1.18,.48],[-48.9,74.8,3.5,.88,.67],
        [-40.4,75.5,3.2,1.25,-.83],[-35.1,53.1,2.3,.89,-.43],
        [-30.4,55.7,2.37,1.11,-.17],[-67.7,87.2,4.6,1.24,.28],
        [-40.4,77.62,1.58,.56,-.31],[-38.48,53.03,1.07,.44,.77],
      ]],
    ];
    let seed=0x74e69c;
    const sample=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
    const show=(group,label,material,shader,positions,alpha)=>{
      if (!positions.length) return;
      const geometry=new THREE.BufferGeometry();
      geometry.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
      if (alpha) geometry.setAttribute('vergeCover',new THREE.Float32BufferAttribute(alpha,1));
      geometry.computeVertexNormals();
      const mesh=new THREE.Mesh(geometry,shader);
      mesh.name=group+' · '+label;
      mesh.userData.landscapeSurface={group,name:mesh.name,material};
      mesh.userData.detailSize=.44;
      mesh.userData.vergePlanting=true;
      scene.add(mesh);
    };
    // A single soft wash connects the trunks on the flat, pale bank. Keep openings at both bridges.
    const bankSoil = [], bankCover = [];
    for (const tree of scene.children) {
      const kind = tree.userData.vegetation;
      if (kind?.species !== 'redwood' || kind.part !== 'wood') continue;
      const matrix = new THREE.Matrix4();
      for (let i = 0; i < tree.count; i++) {
        tree.getMatrixAt(i, matrix);
        const {x,z} = V().setFromMatrixPosition(matrix);
        const base = V(x, plantingSurface(x,z) + .035, z);
        let last;
        for (let j = 0; j <= 14; j++) {
          const angle = j*Math.PI/7, width = 1.5 + .3*Math.sin(angle*3 + x);
          const p = V(x + width*Math.cos(angle), 0, z + width*1.42*Math.sin(angle));
          p.y = (plantingSurface(p.x,p.z) ?? LAND_Y) + .021;
          if (last) {
            bankSoil.push(...base.toArray(), ...p.toArray(), ...last.toArray());
            bankCover.push(.78,0,0);
          }
          last = p;
        }
      }
    }
    show('东湖听涛','水杉根部淡墨','BankGrass',rootSoil,bankSoil,bankCover);
    for (const [group,x,z,spread] of [
      ['汉阳滨水街巷地面',-226,40,1.08],
      ['武昌滨水街巷地面',-50.70,79.20,.82],
      ['武昌滨水街巷地面',-83.10,105.60,1.26],
    ]) {
      const soil=[],alpha=[],roots=new Acc(), root=V(x,plantingSurface(x,z)??LAND_Y,z);
      const edge=(dx,dz,lift)=>{
        const px=x+dx,pz=z+dz, y=plantingSurface(px,pz);
        if (y===null || cityGround.occupied(px,pz,.05) || paths.some(path=>
          distanceToPath(px,pz,path)<path.width*.5+.18)) return null;
        return V(px,y+lift,pz);
      };
      const rings=[.38,.70,1].map(r=>Array.from({length:18},(_,i)=>{
        const angle=i*Math.PI/9, radius=r*spread*(.86+.12*Math.sin(angle*3+x)+.09*Math.cos(angle*5+z));
        return edge(radius*Math.cos(angle),radius*Math.sin(angle)*.82,.048-.023*r);
      }));
      const push=(a,b,c,x,y,z)=>{
        if (!a||!b||!c) return;
        soil.push(...a.toArray(),...b.toArray(),...c.toArray());
        alpha.push(x,y,z);
      };
      for (let i=0;i<18;i++) {
        const j=(i+1)%18;
        push(root.clone().add(V(0,.052,0)),rings[0][j],rings[0][i],.92,.79,.79);
        for (const [k,inner,outer] of [[0,.79,.44],[1,.44,0]]) {
          const [a,b]=[rings[k][i],rings[k][j]], [c,d]=[rings[k+1][i],rings[k+1][j]];
          push(a,b,c,inner,inner,outer); push(b,d,c,inner,outer,outer);
        }
      }
      for (let i=0;i<4;i++) {
        const a=i*2.39+z*.41, len=spread*(.42+.15*Math.sin(a*2)**2);
        const nodes=[0,.28,.63,1].map(t=>edge((.08+len*t)*Math.cos(a+t*.29),
          (.08+len*t)*Math.sin(a+t*.29),.115*(1-t)**1.7+.014));
        if (nodes.every(Boolean)) roots.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(nodes),
          9,.039*spread,5,false));
      }
      show(group,'旧树浅根盘 · '+x,'BankGrass',rootSoil,soil,alpha);
      if (roots.l.length) {
        const mesh=roots.mesh(rootInk,false);
        mesh.name=group+' · 外露根须 · '+x;
        mesh.userData.landscapeSurface={group,name:mesh.name,material:'BoatLoad'};
        mesh.userData.detailSize=.65;
        mesh.userData.vergePlanting=true;
        scene.add(mesh);
      }
    }
    const mossInk=new THREE.MeshBasicMaterial({map:laneMoss,color:0xd6dbce,transparent:true,
      opacity:.82,depthWrite:false,side:THREE.DoubleSide});
    for (const [group,locations] of beds) {
      const soil=[],alpha=[],blades=[],stalks=[],moss=[],mossUV=[];
      let patch=0;
      for (const [cx,cz,rx,rz,yaw] of locations) {
        const near=paths.filter(({a,b})=>cx>=Math.min(a.x,b.x)-6 && cx<=Math.max(a.x,b.x)+6 &&
          cz>=Math.min(a.z,b.z)-6 && cz<=Math.max(a.z,b.z)+6);
        const c=Math.cos(yaw),s=Math.sin(yaw);
        function point(a,b) {
          const x=cx+a*c+b*s,z=cz-a*s+b*c;
          const y=plantingSurface(x,z);
          if (y===null || cityGround.occupied(x,z,.05)) return null;
          for (const {a,b,width} of near) {
            const dx=b.x-a.x,dz=b.z-a.z;
            const t=THREE.MathUtils.clamp(((x-a.x)*dx+(z-a.z)*dz)/(dx*dx+dz*dz||1),0,1);
            if (Math.hypot(x-a.x-dx*t,z-a.z-dz*t)<width*.5+.18) return null;
          }
          return V(x,y+.041,z);
        }
        const layers=[[],[],[]], rings=[.24,.63,1], sides=15;
        for (let i=0;i<sides;i++) {
          const angle=i*Math.PI*2/sides, scale=.79+sample()*.31;
          rings.forEach((r,j)=>layers[j].push(point(rx*scale*r*Math.cos(angle),rz*scale*r*Math.sin(angle))));
        }
        function triangle(a,b,c,x,y,z) {
          if (!a||!b||!c) return;
          soil.push(...a.toArray(),...b.toArray(),...c.toArray());
          alpha.push(x,y,z);
        }
        const points=[point(0,0),...layers.flat()];
        const opacity=points.map((_,i)=>i===0?.78:i<=sides?.66:i<=2*sides?.34:0);
        const faces=[],edges=new Map();
        const edgeId=(a,b)=>Math.min(a,b)*points.length+Math.max(a,b);
        function face(a,b,c) {
          if (!points[a]||!points[b]||!points[c]) return;
          faces.push([a,b,c]);
          for(const [start,end] of [[a,b],[b,c],[c,a]]) {
            const edge=edgeId(start,end);
            edges.set(edge,(edges.get(edge)??0)+1);
          }
        }
        for (let i=0;i<sides;i++) {
          const j=(i+1)%sides;
          face(0,1+j,1+i);
          for (let k=0;k<2;k++) {
            const a=1+k*sides+i,b=1+k*sides+j,c=a+sides,d=b+sides;
            face(a,b,c);
            face(b,d,c);
          }
        }
        // Any edge exposed by a wall or path cut also fades into the ground.
        for(const [edge,count] of edges) {
          if(count!==1) continue;
          opacity[Math.floor(edge/points.length)]=0;
          opacity[edge%points.length]=0;
        }
        for(const [a,b,c] of faces) {
          triangle(points[a],points[b],points[c],opacity[a],opacity[b],opacity[c]);
        }
        // Pigment and leaves gather in the same damp pockets. Open paper separates the pockets.
        const roots=[];
        const pockets=Math.max(2,Math.min(4,Math.round(rx)));
        for (let i=0;i<pockets;i++) {
          const u=((i+.15+.68*sample())/pockets*2-1)*rx*.83;
          const v=rz*(sample()-.5)*1.18;
          const center=point(u,v);
          if (!center) continue;
          const width=.30+Math.min(rx*.30,.74)*sample(), depth=.20+.24*sample();
          const rim=[], inner=[];
          // Follow the actual soil and clip back from paving. Four different paintings share one draw.
          const tile=patch++%4, grid=[], paintAngle=.62*Math.sin(1.31*patch+cx);
          const dc=Math.cos(paintAngle), ds=Math.sin(paintAngle);
          for(let y=0;y<=4;y++) for(let x=0;x<=4;x++){
            const du=(x/2-1)*width*1.75, dv=(y/2-1)*depth*2.2;
            const p=point(u+du*dc-dv*ds,v+du*ds+dv*dc);
            if(p) p.y+=.019;
            grid.push(p);
          }
          for(let y=0;y<4;y++) for(let x=0;x<4;x++){
            const k=y*5+x;
            for(const tri of [[k,k+5,k+1],[k+1,k+5,k+6]]){
              if(tri.some(n=>!grid[n])) continue;
              for(const n of tri){
                moss.push(...grid[n].toArray());
                mossUV.push((tile%2+.012+.976*(n%5)/4)*.5,
                  (Math.floor(tile/2)+.012+.976*Math.floor(n/5)/4)*.5);
              }
            }
          }
          for (let k=0;k<12;k++) {
            const a=k*Math.PI/6, spread=.81+.30*sample();
            const dx=width*spread*Math.cos(a), dz=depth*spread*Math.sin(a);
            rim.push(point(u+dx,v+dz));inner.push(point(u+.62*dx,v+.62*dz));
          }
          for (let k=0;k<12;k++) {
            const j=(k+1)%12;
            triangle(center,inner[j],inner[k],.92,.71,.71);
            triangle(inner[k],inner[j],rim[k],.71,.71,0);
            triangle(inner[j],rim[j],rim[k],.71,0,0);
          }
          for (let j=0,n=4+Math.floor(5*sample());j<n;j++) {
            const a=sample()*2*Math.PI,r=.91*Math.sqrt(sample());
            const p=point(u+r*width*Math.cos(a),v+r*depth*Math.sin(a));
            if (p) roots.push(p);
          }
        }
        for (const [i,p] of roots.entries()) {
          const a=sample()*Math.PI*2;
          for (let j=0,n=2+Math.floor(sample()*3);j<n;j++) {
            const turn=a+j*2.399+sample(), stalk=j===0 && i%11===0;
            const h=(stalk?.16:.056)+sample()*(stalk?.21:.12);
            const wide=stalk?.009:.022+sample()*.029;
            const side=V(-Math.sin(turn)*wide,0,Math.cos(turn)*wide);
            const direction=V(Math.cos(turn),0,Math.sin(turn));
            const root=p.clone().addScaledVector(direction,.045*sample());
            const bend=stalk?h*.67:h*1.42;
            const section=(t,w)=>{
              const center=root.clone().addScaledVector(direction,bend*t*t)
                .add(V(0,h*Math.sin(t*(stalk?1.30:2.36)),0));
              return [center.clone().addScaledVector(side,-w),center.clone().addScaledVector(side,w)];
            };
            const stroke=stalk?stalks:blades;
            let [left,right]=section(0,.19);
            for (const [t,w] of [[.28,.66],[.52,1],[.77,.68]]) {
              const [a,b]=section(t,w);
              stroke.push(...left.toArray(),...right.toArray(),...a.toArray(),...a.toArray(),...right.toArray(),...b.toArray());
              left=a; right=b;
            }
            stroke.push(...left.toArray(),...right.toArray(),...section(1,0)[0].toArray());
          }
        }
      }
      if (moss.length) {
        const geometry=new THREE.BufferGeometry();
        geometry.setAttribute('position',new THREE.Float32BufferAttribute(moss,3));
        geometry.setAttribute('uv',new THREE.Float32BufferAttribute(mossUV,2));
        geometry.computeVertexNormals();
        const mesh=new THREE.Mesh(geometry,mossInk);
        mesh.name=group+' · 湿苔与贴地野叶';
        mesh.userData.landscapeSurface={group,name:mesh.name,material:'GroundMoss'};
        mesh.userData.detailSize=.63;
        mesh.userData.vergePlanting=true;
        mesh.renderOrder=2;
        scene.add(mesh);
      }
      show(group,'野草土斑','BankGrass',ink,soil,alpha);
      show(group,'墙脚野叶','Reeds',leafInk,blades);
      show(group,'篱根草穗','Reeds',stalkInk,stalks);
    }
  }
  plantLaneVerge();


  // Keep the established verge roots; bend each narrow blade into an inclined arc.
  function archLaneGrasses() {
    for (const mesh of scene.children.filter(node=>node.name.endsWith(' · 巷脚细草'))) {
      const old=mesh.geometry, blades=old.attributes.position, positions=[];
      for (let i=0;i<blades.count;i+=3) {
        const left=V().fromBufferAttribute(blades,i), right=V().fromBufferAttribute(blades,i+1);
        const root=left.clone().lerp(right,.5), tip=V().fromBufferAttribute(blades,i+2);
        const side=right.clone().sub(left).multiplyScalar(.31), height=tip.y-root.y;
        const drift=tip.clone().sub(root).setY(0).multiplyScalar(1.40);
        const middle=root.clone().addScaledVector(drift,.36).add(V(0,height*.62,0));
        const neck=root.clone().addScaledVector(drift,.77).add(V(0,height*.88,0));
        const edge=(p,scale)=>[p.clone().addScaledVector(side,-scale),p.clone().addScaledVector(side,scale)];
        const sections=[edge(root,.55),edge(middle,.76),edge(neck,.32),[root.clone().add(drift).add(V(0,height*.91,0))]];
        for (let j=0;j<sections.length-1;j++) {
          const [a,b]=sections[j], [c,d]=sections[j+1];
          positions.push(...a.toArray(),...b.toArray(),...c.toArray());
          if (d) positions.push(...b.toArray(),...d.toArray(),...c.toArray());
        }
      }
      const geometry=new THREE.BufferGeometry();
      geometry.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
      geometry.computeVertexNormals();
      mesh.geometry=geometry;
      old.dispose();
    }
  }
  archLaneGrasses();


  // Bake each building footprint and tree root into the paper and slope materials once.
  function bakeGroundContact() {
    const size = 1024, extent = new THREE.Box2();
    const point = new THREE.Vector2();
    for (const mark of groundContacts) {
      const radius = Math.hypot(mark.rx, mark.rz) + 5;
      extent.expandByPoint(point.set(mark.x-radius, mark.z-radius));
      extent.expandByPoint(point.set(mark.x+radius, mark.z+radius));
    }
    const pixel = extent.getSize(new THREE.Vector2()).divideScalar(size);
    const xmin = extent.min.x, zmin = extent.min.y;
    const bytes = new Uint8Array(size*size);
    for (const {x, z, rx, rz, c, s, tree} of groundContacts) {
      const feather = tree ? 1.72 : 2.85;
      const radius = Math.hypot(rx, rz) + feather + 2;
      const left = Math.max(0, Math.floor((x-radius-xmin)/pixel.x));
      const right = Math.min(size-1, Math.ceil((x+radius-xmin)/pixel.x));
      const top = Math.max(0, Math.floor((z-radius-zmin)/pixel.y));
      const bottom = Math.min(size-1, Math.ceil((z+radius-zmin)/pixel.y));
      for (let row = top; row <= bottom; row++) for (let col = left; col <= right; col++) {
        const dx = xmin+(col+.5)*pixel.x-x-.7, dz = zmin+(row+.5)*pixel.y-z+.53;
        const u = c*dx-s*dz, v = s*dx+c*dz;
        const falloff = tree ? Math.hypot(u/(rx+feather), v/(rz+feather*.7))
          : Math.hypot(Math.max(0, Math.abs(u)-rx), Math.max(0, Math.abs(v)-rz))/feather;
        const wash = 1 - THREE.MathUtils.smoothstep(falloff, tree ? .14 : 0, 1);
        const index = row*size+col;
        bytes[index] = Math.max(bytes[index], Math.round(wash*(tree ? 71 : 89)));
      }
    }
    const format = renderer.capabilities.isWebGL2 ? THREE.RedFormat : THREE.LuminanceFormat;
    // A coarse density of house footprints over the same rectangle lets the overview wash
    // each built-up town as one mass; trees and single outliers stay on bare paper.
    const T = 128, density = new Float32Array(T*T);
    for (const { x, z, rx, rz, tree } of groundContacts) {
      if (tree) continue;
      const col = Math.floor((x-xmin)/(pixel.x*size)*T), row = Math.floor((z-zmin)/(pixel.y*size)*T);
      if (col >= 0 && col < T && row >= 0 && row < T) density[row*T+col] += rx*rz;
    }
    let blurred = density;
    for (let pass = 0; pass < 3; pass++) {
      const next = new Float32Array(T*T);
      for (let row = 0; row < T; row++) for (let col = 0; col < T; col++) {
        let sum = 0, weight = 0;
        for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) {
          const r = row+j, c = col+i;
          if (r < 0 || r >= T || c < 0 || c >= T) continue;
          sum += blurred[r*T+c]; weight++;
        }
        next[row*T+col] = sum/weight;
      }
      blurred = next;
    }
    const sorted = [...blurred].filter(v => v > 0).sort((a, b) => a-b);
    const reference = sorted[Math.floor(sorted.length*.9)] || 1;
    const townBytes = new Uint8Array(T*T);
    for (let i = 0; i < T*T; i++) townBytes[i] = Math.round(255*Math.min(1, blurred[i]/reference));
    // Keep a clear border so linear filtering fades to paper at the rectangle's edge.
    for (let k = 0; k < T; k++) townBytes[k] = townBytes[(T-1)*T+k] = townBytes[k*T] = townBytes[k*T+T-1] = 0;
    const town = new THREE.DataTexture(townBytes, T, T, format);
    town.magFilter = town.minFilter = THREE.LinearFilter;
    town.needsUpdate = true;
    contactU.uTown.value = town;
    app.cleanups.push(() => town.dispose());
    const field = new THREE.DataTexture(bytes, size, size, format);
    field.magFilter = THREE.LinearFilter;
    field.minFilter = THREE.LinearMipmapLinearFilter;
    field.generateMipmaps = true;
    field.needsUpdate = true;
    contactU.uContact.value = field;
    contactU.uContactRect.value.set(xmin, zmin, pixel.x*size, pixel.y*size);
    groundContacts.length = 0;
    app.cleanups.push(() => field.dispose());
  }
  bakeGroundContact();

  let laneShadowPass;
  function laneShadowShaders() {
    if (laneShadowPass) return laneShadowPass;
    const sun=sharedInk.uLight.value;
    const center=V(-139,6,59);
    const lens=new THREE.OrthographicCamera(-140,140,88,-88,30,360);
    lens.position.copy(center).addScaledVector(sun,193);
    lens.lookAt(center);
    lens.updateMatrixWorld();
    const depth=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});
    const foliageDepth=depth.clone();
    const size=Math.min(2048,renderer.capabilities.maxTextureSize);
    foliageDepth.extensions={derivatives:true};
    foliageDepth.onBeforeCompile=shader=>{
      shader.uniforms.uBrushPixelScale={value:2/(size*lens.projectionMatrix.elements[5])};
      shader.vertexShader=brushVertex+'varying vec3 vBrushViewNormal;\n'+shader.vertexShader
        .replace('#include <project_vertex>',`
          #include <project_vertex>
          vec4 world = modelMatrix * instanceMatrix * vec4(position,1.);
          placeBrush(world.xyz,(modelMatrix * instanceMatrix[3]).xz);
          mat3 basis = mat3(instanceMatrix);
          vec3 scaled = normal / vec3(dot(basis[0],basis[0]),dot(basis[1],basis[1]),dot(basis[2],basis[2]));
          vBrushViewNormal = normalMatrix * basis * scaled;
        `);
      shader.fragmentShader=brushFragment+'uniform float uBrushPixelScale; varying vec3 vBrushViewNormal;\n'+shader.fragmentShader
        .replace('#include <alphatest_fragment>',`
          vec2 footprint = fwidth(vBrush.xy);
          float facing = abs(normalize(vBrushViewNormal).z);
          if (brushMask(facing,max(footprint.x,footprint.y),uBrushPixelScale).x<0.) discard;
        `);
    };
    const inkLine=new THREE.ShaderMaterial({
      transparent:true,depthWrite:false,uniforms:{...camU,fade:cityCloseFade},
      vertexShader:`varying vec3 point; varying float depth;
        void main(){point=position;vec4 mv=viewMatrix*vec4(position,1.);depth=-mv.z;
          gl_Position=projectionMatrix*mv;gl_Position.z-=.000012*gl_Position.w;}`,
      fragmentShader:NOISE+`varying vec3 point;varying float depth;uniform vec3 uCam;uniform vec2 fade;
        void main(){float d=length(point-uCam);
          float focus=smoothstep(fade.x,fade.y,d)*(1.-smoothstep(21.,68.,depth));
          float broken=vnoise(point.xz*1.7+point.y*.72);
          gl_FragColor=vec4(.185,.186,.159,focus*(.13+.48*smoothstep(.20,.82,broken)));}`
    });
    // These bindings can enter the program's uniform list during prewarming.
    // The actual bake fills in the shared texture binding before enabling LANE_SHADOW.
    const uniforms={
      uLaneShadow:{value:null},
      uLaneLight:{value:new THREE.Matrix4().multiplyMatrices(lens.projectionMatrix,lens.matrixWorldInverse)},
      uShadowTexel:{value:new THREE.Vector2(1/size,1/size)},
    };
    laneShadowPass={lens,size,depth,foliageDepth,inkLine,uniforms};
    app.cleanups.unshift(()=>{depth.dispose();foliageDepth.dispose();inkLine.dispose();});
    return laneShadowPass;
  }

  function receivesLaneShadow(mesh) {
    return mesh.isMesh && mesh.material?.fragmentShader?.includes('#ifdef LANE_SHADOW');
  }

  // The streets are static. Prepare the same casters and outlines for idle and synchronous baking.
  function* prepareLaneShadowBake() {
    const {depth,foliageDepth,inkLine}=laneShadowShaders();
    const casters=new THREE.Scene();
    const receivers=new Set();
    const nearLane=(x,z)=>Math.min(Math.hypot(x+218,z-36),Math.hypot(x+62,z-80))<72;
    const matrix=new THREE.Matrix4(), selected=[], nearbyCrowns=[];
    const besideWalk=(x,z)=>Math.min(Math.hypot(x+206,z-35),Math.hypot(x+67,z-84))<15;
    const meshes=[], instanceChunk=256, vertexChunk=2048;
    scene.traverse(mesh=>{ if (mesh.isMesh) meshes.push(mesh); });
    for (const mesh of meshes) {
      yield;
      if (receivesLaneShadow(mesh)) receivers.add(mesh.material);
      const house=mesh.name.startsWith('City /');
      if (mesh.isInstancedMesh && (house || mesh.userData.vegetation)) {
        selected.length=0;
        nearbyCrowns.length=0;
        const foliage=mesh.userData.vegetation?.part==='foliage';
        // Visibility compaction rewrites the draw buffer. The shadow needs the original street.
        const authored=mesh.userData.authoredMatrices ?? mesh.instanceMatrix.array;
        for (let i=0;i<authored.length/16;i++) {
          if (i%instanceChunk===0) yield;
          const x=authored[i*16+12], z=authored[i*16+14];
          if (!nearLane(x,z)) continue;
          // Keep the nearest patches of dapple broken into leaves. The far proxy supplies the other crowns.
          const batch=foliage && besideWalk(x,z) ? nearbyCrowns : selected;
          batch.push(i);
        }
        for (const [ids,geometry,material] of [
          [selected,mesh.userData.farGeometry ?? mesh.geometry,depth],
          [nearbyCrowns,mesh.userData.midGeometry,foliageDepth]
        ]) {
          if (!ids.length) continue;
          const copies=new THREE.InstancedMesh(geometry,material,ids.length);
          for (let i=0;i<ids.length;i++) {
            if (i%instanceChunk===0) yield;
            copies.setMatrixAt(i,matrix.fromArray(authored,ids[i]*16));
          }
          copies.frustumCulled=false;
          copies.userData.trace=house;
          casters.add(copies);
        }
      } else if (!mesh.userData.vergePlanting && (/滨水街巷|茶棚后街坊/.test(mesh.userData.landscapeSurface?.group ?? '') ||
          /^(汉阳岸上收缆人|武昌石凳上看江人) · /.test(mesh.name))) {
        mesh.geometry.computeBoundingBox();
        if (mesh.geometry.boundingBox.max.y<LAND_Y+.29) continue;
        mesh.updateWorldMatrix(true,false);
        const copy=new THREE.Mesh(mesh.geometry,depth);
        copy.applyMatrix4(mesh.matrixWorld);
        copy.userData.trace=true;
        casters.add(copy);
      }
    }
    // A single batched line drawing picks up the corners of the houses and joinery near the visitor.
    const drawn=[], vertex=new THREE.Vector3();
    for (const part of casters.children) {
      if (!part.userData.trace) continue;
      let points;
      for (let i=0;i<(part.isInstancedMesh ? part.count : 1);i++) {
        if (i%instanceChunk===0) yield;
        if (part.isInstancedMesh) {
          part.getMatrixAt(i,matrix);
          const x=matrix.elements[12], z=matrix.elements[14];
          if (Math.min(Math.hypot(x+222,z-36),Math.hypot(x+54,z-75))>36) continue;
        } else matrix.copy(part.matrix);
        if (!points) {
          yield;
          const edges=new THREE.EdgesGeometry(part.geometry,46);
          points=edges.getAttribute('position');
          edges.dispose();
        }
        for (let k=0;k<points.count;k++) {
          if (k%vertexChunk===0) yield;
          vertex.fromBufferAttribute(points,k).applyMatrix4(matrix);
          drawn.push(vertex.x,vertex.y,vertex.z);
        }
      }
    }
    yield;
    const position=new THREE.Float32BufferAttribute(drawn,3);
    yield;
    const lines=new THREE.BufferGeometry();
    lines.setAttribute('position',position);
    lines.computeBoundingSphere();
    const contours=new THREE.LineSegments(lines,inkLine);
    contours.name='两岸街屋转角墨线';
    contours.raycast=()=>{};
    contours.userData.detailDepth=68;
    return {casters,receivers,contours};
  }

  function bakeLaneShadows({casters,receivers,contours}) {
    const {lens,size}=laneShadowShaders();
    const shadow=new THREE.WebGLRenderTarget(size,size,{minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});
    const previous=renderer.getRenderTarget();
    const face=renderer.getActiveCubeFace(), level=renderer.getActiveMipmapLevel();
    casters.background=new THREE.Color(0xffffff);
    try {
      renderer.setRenderTarget(shadow);
      renderer.render(casters,lens);
    } catch (error) {
      shadow.dispose();
      contours.geometry.dispose();
      throw error;
    } finally {
      renderer.setRenderTarget(previous,face,level);
      casters.children.forEach(mesh=>{if(mesh.isInstancedMesh) mesh.dispose();});
    }
    app.cleanups.unshift(()=>{shadow.dispose();contours.geometry.dispose();});
    return {shadow,receivers,contours};
  }

  function activateLaneShadows({shadow,receivers,contours}) {
    const {uniforms}=laneShadowShaders();
    uniforms.uLaneShadow.value=shadow.texture;
    for (const material of receivers) {
      material.defines={...material.defines,LANE_SHADOW:1};
      Object.assign(material.uniforms,uniforms);
      material.needsUpdate=true;
    }
    scene.add(contours);
    return contours;
  }
