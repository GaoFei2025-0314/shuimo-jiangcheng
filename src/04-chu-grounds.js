  // 取 chugate.py 中曲墙的墙脚外轮廓，向外留约三十厘米石散水。
  // hullGeo 接受 Blender 平面坐标，因此这里保留原来的 +Y 朝后。
  function buildChuFooting(support, rise) {
    const plan = [
      [-53.53, 4.17], [-44.46, -.88], [-43.47, 1.26], [-41.2, .04],
      [-35.68, -2.5], [-29.14, -4.21], [-22.54, -4.59], [-12.46, -3.56],
      [-12.46, -5.94], [12.46, -5.94], [12.46, -2.9], [17.66, -2.74],
      [23.84, -2.38], [31.29, -1.68], [45.56, 1.37], [53.53, 3.74],
      [60.63, 8.05], [64.62, 11.51], [60.72, 16.01], [57.11, 12.88],
      [51.09, 9.23], [44.1, 7.15], [30.37, 4.22], [23.38, 3.56],
      [17.4, 3.22], [12.46, 3.08], [12.46, 5.94], [-12.46, 5.94],
      [-12.46, 2.42], [-22.68, 1.39], [-28.2, 1.7], [-33.66, 3.14],
      [-38.54, 5.38], [-40.49, 6.47], [-39.67, 7.71], [-48.74, 12.76]
    ];
    support.geo(hullGeo(plan, rise), 0, -rise, 0);
  }

  // 楚城北侧是水门。门内的石路衔接楚市，外侧小道顺曲墙通向堤岸。
  function buildChuGrounds(sites) {
    const gate = sites.get('chugate').base, shops = sites.get('chumarket').base;
    const court = new THREE.Group(), path = new Acc(), stone = new Acc(), grass = new Acc();
    court.name = '磨山 · 楚城门前坪与楚市石巷';
    court.userData.atlasGround = 'chu';
    const at = (base, x, z) => V(x, 0, z).applyMatrix4(base.matrixWorld);
    const surface = p => plantingSurface(p.x, p.z) ?? LAND_Y;
    const basePoint = (base, x, z, width, level, alpha = 1) => ({
      p: at(base,x,z), width: width * base.scale.x, alpha,
      y: level === undefined ? null : base.position.y + level * base.scale.y
    });
    const wall = (...args) => basePoint(gate, ...args);
    const market = (...args) => basePoint(shops, ...args);

    // 除门槛和路口外，沿路幅、行进方向两次采样，避免垫高的石坪把小路带到半空。
    function walk(stations, into = path) {
      const strip = new THREE.PlaneGeometry(1, 1, 4, stations.length - 1);
      const pos = strip.attributes.position, cover = [];
      stations.forEach(({ p, width, y, alpha }, i) => {
        const a = stations[Math.max(i - 1, 0)].p, b = stations[Math.min(i + 1, stations.length - 1)].p;
        const across = V(b.z - a.z, 0, a.x - b.x).normalize();
        for (let j = 0; j <= 4; j++) {
          const q = p.clone().addScaledVector(across, (j / 4 - .5) * width);
          pos.setXYZ(i * 5 + j, q.x, y ?? surface(q) + .019, q.z);
          cover.push(alpha * (j === 0 || j === 4 ? .63 : 1));
        }
      });
      strip.setAttribute('vergeCover', new THREE.Float32BufferAttribute(cover, 1));
      strip.computeVertexNormals();
      into.geo(strip, 0, 0, 0);
    }
    walk([wall(0,5.68,21.8,.12), wall(0,7.2,22.1), wall(0,11,22.7), wall(0,14,21.5),
      wall(0,17.5,19.4), wall(0,20.1,17.2), wall(0,22.5,14.3), wall(0,24.9,12.1),
      wall(-.23,27,10.3,undefined,.68), wall(-.87,28.7,9.5,undefined,.28), wall(-1.3,30.1,8,undefined,0)]);
    walk([wall(0,-5.73,20,.119), wall(0,-7.12,19.2), wall(-.16,-10.7,17.7), wall(-.37,-14,14.4),
      wall(-.36,-17.3,11.8), wall(.23,-20.5,10.7), market(0,110.8,12), market(0,106.5,11.4),
      market(0,102.3,10.1), market(0,99.83,9.5,.185)]);
    // 楚市另一端逐渐收进坡脚，保留中街和两侧商铺尽端的小广场。
    walk([market(0,-99.83,10.1,.187), market(0,-101.2,10.6), market(.1,-104,13.6),
      market(.05,-108.6,14.1), market(-.37,-112.3,12), market(-1.44,-116.2,8.6),
      market(-3.5,-120.7,6.2), market(-5.4,-124.3,5,undefined,.59), market(-8.6,-127.9,3.4,undefined,0)]);
    walk([wall(-8,13.6,7.2), wall(-14.6,13.4,6.4), wall(-21.4,11.25,5.8), wall(-28.7,9.47,5.2),
      wall(-36,7.28,4.6), wall(-42,5.51,4.4), wall(-47.55,3.26,3.65), wall(-49.15,1.35,3.12),
      wall(-49.29,-1.14,2.56,.076), wall(-48.41,-2.69,2.37,.083)]);
    walk([wall(-44.75,-9.36,2.48,.094), wall(-43.96,-10.85,2.56,.097), wall(-43.98,-12.77,3.7),
      wall(-45.81,-13.85,4.56), wall(-49.6,-13.22,4.87), wall(-53.23,-11.92,5.35),
      wall(-55.6,-12.67,5.4)]);

    // 门外台地与近水堤路在此有约五米高差。整体踏步剖面伸入下层土堤，
    // 在上下两端和中段各留平台，两侧压边沿同一标高折线下行。
    const top = at(gate,-55.43,-12.61), bottom = at(gate,-68.86,-17.23);
    const run = bottom.clone().sub(top), length = run.length(), yaw = Math.atan2(-run.z, run.x);
    const high = surface(top) + .015, low = surface(bottom) + .015;
    const treadCount = 28, tread = .33 * gate.scale.x, width = gate.scale.x * 5.44;
    const profile = [[0, high]], side = [[0, high + .037]];
    let d = 2.14 * gate.scale.x, y = high;
    for (let j = 1; j <= treadCount; j++) {
      if (j === 15) d += 1.36 * gate.scale.x;
      if (j === 1 || j === 15) side.push([d, y + .037]);
      profile.push([d, y]);
      y = THREE.MathUtils.lerp(high, low, j / treadCount);
      profile.push([d, y]);
      d += tread;
      if (j === 14 || j === 28) side.push([d, y + .037]);
    }
    function stair(points, height, span, offset) {
      const contour = [...points, [length,height], [length,low-.12], [0,low-.12]];
      const shape = new THREE.Shape(contour.map(([x,h]) => new THREE.Vector2(x,h)));
      const g = new THREE.ExtrudeGeometry(shape, { depth: span, bevelEnabled: false });
      g.translate(0, 0, offset - span / 2);
      stone.place(g, top.x, 0, top.z, 1, 1, 1, yaw);
    }
    stair(profile, low, width, 0);
    for (const s of [-1,1]) stair(side, low+.037, .058, s * (width/2+.024));

    // 堤道上缘是急折，沿两跑石阶回填坡土。压边露出约半米，外缘埋回旧堤。
    const across = V(-run.z, 0, run.x).normalize(), along = run.clone().normalize();
    function shorePoint(step, offset) {
      return top.clone().addScaledVector(along, step * gate.scale.x).addScaledVector(across, offset * gate.scale.x);
    }
    const stations = [[-.42,0],[1.37,0],[2.21,.04],[4.26,.28],[6.56,.49],[7.91,.51],[10,.72],[12.15,.94],[13.3,1]];
    const offsets = [64,55,49,42,35,28,21,15,10,6,4,2.9,-2.9,-4,-6,-10,-16,-21,-24,-26.6];
    const slope = new THREE.PlaneGeometry(1,1,offsets.length-1,stations.length-1);
    const pos = slope.attributes.position;
    offsets.forEach((offset,j) => {
      const edge = THREE.MathUtils.smoothstep(Math.abs(offset), 3, 19);
      const crest = surface(shorePoint(0, offset));
      const rim = 1.37 + offset * .017;
      const end = THREE.MathUtils.clamp(14.1 - offset * .206, 3.8, 13.3);
      stations.forEach(([step, drop],i) => {
        const d = i ? THREE.MathUtils.lerp(rim, end, (step-1.37) / (13.3-1.37)) : step;
        const p = shorePoint(d, offset);
        const actual = THREE.MathUtils.lerp(crest,low-.052,drop);
        const rake = (-.046 + edge * Math.sin(offset * .41) * .066) * Math.sin(Math.PI * drop);
        pos.setXYZ(i * offsets.length + j, p.x, actual + rake - .025, p.z);
      });
    });
    slope.computeVertexNormals();
    attachHillFlow(slope);
    registerPlantingSurface(slope);
    const shoulder = new THREE.Mesh(slope, M.hill);
    shoulder.userData.materialKey = 'Hills';
    court.add(shoulder);

    // 店后不规则的草坡，内缘压住散水，外缘回到实测地面。
    const sides = [-1, 1];
    for (const s of sides) {
      const strip = new THREE.PlaneGeometry(1,1,3,22), pos = strip.attributes.position, cover = [];
      for (let i = 0; i <= 22; i++) {
        const z = -104 + i * 9.44, bank = s > 0 ? 14.85 : 14.5;
        const span = 7.1 + 2.4 * Math.sin(z * .13 + s) + 1.8 * Math.cos(z * .21);
        for (let j = 0; j <= 3; j++) {
          const k = s > 0 ? j : 3 - j;
          const p = at(shops, s * (bank + [-.47,.33,span * .53,span][k]), z);
          const y = [p.y + .008, p.y, surface(p)+.017, surface(p)+.009][k];
          pos.setXYZ(4*i+j,p.x,y,p.z);
          cover.push([.22,.89,.71,0][k] * THREE.MathUtils.smoothstep(Math.min(i,22-i),0,2));
        }
      }
      strip.setAttribute('vergeCover', new THREE.Float32BufferAttribute(cover, 1));
      strip.computeVertexNormals();
      grass.geo(strip, 0, 0, 0);
    }
    walk([wall(15,6,4,undefined,0), wall(22,6.4,7.7), wall(31,6.36,8.5), wall(42,3.45,10.4),
      wall(50,1.8,8.7), wall(58,-.3,12), wall(66,-2.7,6.7,undefined,0)], grass);
    walk([wall(-17,-5.1,3.8,undefined,0), wall(-25,-5.14,5.31), wall(-33,-5.92,7.1),
      wall(-37,-7.2,5.18), wall(-40,-9.85,2.76,undefined,0)], grass);

    // 树冠顺坡错开。保留石阙、中街与临水门洞前的视线。
    const wood = new Acc(), trees = eastlakeTrees(court, wood, plantingSurface);
    function grove(base, specimens) {
      for (const [u,v,h] of specimens) {
        const p = at(base,u,v);
        trees.tree(p.x, surface(p), p.z, h * base.scale.y);
      }
    }
    for (const [step, offset, height] of [[1.2,-10,6.45],[4.18,-6.2,4.8],[.4,5.9,5.7]]) {
      const p = shorePoint(step, offset);
      trees.tree(p.x, surface(p), p.z, height * gate.scale.y);
    }
    grove(gate, [[-34,-7.3,4.9],[-26,6.4,7.9],[-17.4,7.1,5.85],[25.3,6.6,7.1],
      [43.54,5.42,9.1],[49.82,2.84,6.19],[62.81,-1.84,10.15],[66.4,-8.31,7.67]]);
    grove(shops, [[-20,-92,6.42],[-17.4,-48,4.15],[-19.47,10,5.65],[-18.81,77,5.45],
      [19.41,-88,8.88],[24.7,-77,11.4],[18.8,-39,7.29],[20.4,-16,10.74],[23,12.6,8.71],
      [20.1,45,8.02],[22.88,52.3,11.15],[19.23,86.1,7.24]]);
    trees.finish();
    for (const [acc, mat, key] of [
      [path, vergeWash(.36, ['#827d70','#d6cfb8']), 'Path'],
      [stone, M.bankStone, 'BankStone'],
      [grass, vergeWash(.29, ['#79764e','#b4b69a']), 'BankGrass'],
      [wood, architectureMaterials.timber, 'timber']
    ]) {
      const mesh = acc.mesh(mat, false);
      if (key === 'timber') {
        const light = new Uint8Array(mesh.geometry.attributes.position.count).fill(217);
        mesh.geometry.setAttribute('skyVisibility', new THREE.BufferAttribute(light, 1, true));
      }
      mesh.userData.materialKey = key;
      court.add(mesh);
    }
    scene.add(court);
  }
