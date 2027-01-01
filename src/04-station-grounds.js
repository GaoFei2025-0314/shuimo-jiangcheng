  // 武汉站西广场在 +Z，铁路沿 X 轴。配景留在沙盘里，展厅和镜头仍按站房本身取景。
  function buildStationGrounds(site) {
    const grounds = new THREE.Group();
    grounds.userData.atlasGround = site.key;
    grounds.name = '武汉站 · 站场与东西广场';
    const grass = new Acc(), paving = new Acc(), roads = new Acc(), stone = new Acc();
    const water = new Acc(), trees = new Acc(), dark = new Acc(), light = new Acc();
    const trackBed = new Acc(), shrubs = new Acc();
    const sides = [-1, 1];
    const plane = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
    function patch(layer, y, outline) {
      const shape = new THREE.Shape(outline.map(([x, z]) => new THREE.Vector2(x, -z)));
      layer.geo(new THREE.ShapeGeometry(shape).rotateX(-Math.PI / 2), 0, y, 0);
    }

    // 道路、轨道共用的连续带面。相邻两段共用端线，避免在弯道拼接处叠面。
    function strip(layer, path, width, level, offset = 0) {
      const band = new THREE.PlaneGeometry(1, 1, 1, path.length - 1);
      path.forEach(([x, z, rise = 0], i) => {
        const [a, b] = path[Math.max(0, i - 1)], [c, d] = path[Math.min(path.length - 1, i + 1)];
        const length = Math.hypot(c - a, d - b);
        for (let j = 0; j < 2; j++) {
          const t = (offset + (j - .5) * width) / length;
          band.attributes.position.setXYZ(2 * i + j, x + (d - b) * t, level + rise, z - (c - a) * t);
        }
      });
      band.computeVertexNormals();
      layer.geo(band, 0, 0, 0);
    }

    // 东广场向远端随地面缓升。沿站房硬地边线分面，避免抬高站内的轨道和匝道接口。
    patch(grass, -.08, [[-360, -164], [-334, -227], [-303, -264], [-202, -302],
      [171, -300], [287, -269], [337, -215], [364, -164]]);
    patch(grass, -.08, [[-360, -164], [364, -164], [386, -100], [386, 103], [371, 165],
      [351, 225], [283, 275],
      [192, 317], [109, 343], [-32, 355], [-117, 345], [-218, 306], [-306, 248],
      [-354, 176], [-364, 73], [-363, -122]]);
    for (const sign of sides) {
      // 对准站内轨道板的端面。十组双线越过桥下联络路，向两端逐渐收束。
      const edge = 259.915, end = sign < 0 ? 357 : 382;
      const length = end - edge;
      const slab = new THREE.BoxGeometry(length, 1.49, 228);
      const vertices = slab.attributes.position;
      for (let i = 0; i < vertices.count; i++) {
        if (vertices.getX(i) * sign > 0) vertices.setZ(i, vertices.getZ(i) * .88);
      }
      slab.computeVertexNormals();
      trackBed.geo(slab, sign * (edge + end) * .5, 8.471, -1.36);
      for (const x of [edge + 22, end - 13]) {
        for (const z of [-72, 0, 72]) stone.box(5.7, 8.1, 28, sign * x, 3.78, z);
      }
      for (let j = -5; j < 5; j++) for (const s of sides) {
        const z = (j + .5) * 21.42 + 2.295 * s;
        const line = [[edge * sign, z - 1.37], [end * sign, z * .88 - 1.37]];
        strip(roads, line, 3.3, 9.264);
        for (const rail of sides) strip(dark, line, .24, 9.476, rail * .718);
      }

      // 东、西两端的落客匝道从原模型 x=±253、z=±129.019 处接出，降至地面。
      for (const face of sides) {
        const path = [[252.9, 129.04, 1.42], [277, 124, .73], [309, 125], [328, 132],
          [342, 148], [344, 177], [331, 209], [305, 236], [280, 253], [261, 254]]
          .map(([x, z, rise]) => [x * sign, z * face, rise]);
        strip(stone, path, 16.7, .19);
        strip(roads, path, 14.12, .36);
        strip(paving, path, .44, .49);
        // 锥坡承托匝道最后一段，低端逐渐没入铺地。
        const ramp = new THREE.BoxGeometry(56.1, 1, 15.3);
        const p = ramp.attributes.position;
        for (let i = 0; i < p.count; i++) {
          const t = (p.getX(i) * sign + 28.05) / 56.1;
          p.setY(i, p.getY(i) < 0 ? -.2 : 1.58 - 1.43 * t);
          p.setZ(i, p.getZ(i) + face * (129 - 4 * t));
        }
        ramp.computeVertexNormals();
        stone.geo(ramp, 281 * sign, 0, 0);
      }
      strip(roads, [[sign * 292, -130], [sign * 292, 130]], 11, .4);
    }

    // 西侧为逐渐收窄的人行轴，水池沿两翼园路展开。东侧换乘场保留长条候车棚。
    patch(paving, .144, [[-61, 159], [56, 159], [31, 207], [14, 349], [-19, 349], [-42, 209]]);
    for (let z = 205; z < 350; z += 22) {
      stone.place(plane, -3, .247, z, 33 + (349 - z) * .32, 1, 1.17);
    }
    strip(roads, [[-281, 250], [-252, 244], [-223, 221], [-199, 193], [-158, 180],
      [-88, 175], [63, 175], [135, 183], [207, 210], [249, 246], [279, 254]], 11, .33);
    strip(roads, [[-279, -250], [-233, -250], [-203, -236], [-179, -193], [-147, -180],
      [141, -180], [178, -199], [209, -239], [238, -254], [276, -254]], 11, .33);
    patch(water, .21, [[-217, 233], [-197, 238], [-158, 263], [-126, 282], [-97, 291], [-72, 300],
      [-61, 310], [-60, 319], [-79, 326], [-101, 324], [-122, 316], [-160, 287], [-195, 253]]);
    patch(water, .21, [[58, 318], [72, 296], [129, 276], [172, 277], [249, 263],
      [168, 290], [136, 291], [106, 318], [78, 325]]);
    strip(paving, [[-252, 213], [-211, 219], [-159, 248], [-107, 276], [-67, 290], [-41, 319]], 6, .174);
    strip(paving, [[49, 302], [66, 284], [121, 265], [174, 265], [230, 253]], 6, .174);
    paving.place(plane, 0, .155, -222, 344, 1, 120);
    for (const s of sides) {
      strip(roads, [[s * 46, 180], [s * 37, 262], [s * 23, 347]], 8, .331);
      strip(paving, [[s * 72, 183], [s * 65, 212], [s * 42, 296], [s * 32, 340]], 5, .192);
      strip(roads, [[s * 47, -179], [s * 47, -244], [s * 54, -250]], 11, .303);
      strip(roads, [[s * 163, -251], [s * 177, -241], [s * 176, -199]], 10, .305);
      for (const z of [-214, -251]) {
        roads.place(plane, s * 106, .307, z, 123, 1, 15);
        light.box(89, .88, 8.4, s * 109, 4.777, z + 12);
        for (const x of [76, 138]) stone.box(.86, 4.679, 1.03, x * s, 2.32, z + 12);
      }
    }

    // 矮树留出正中站名和高架落客层，树群在池岸两侧加密。无需消耗全城的随机序列。
    const crown = new THREE.IcosahedronGeometry(1);
    const stem = new THREE.CylinderGeometry(.26, .4, 1, 4, 1, true);
    const planting = new THREE.CircleGeometry(1, 8).rotateX(-Math.PI / 2);
    for (const [x, z, dx, dz, count] of [
      [-103, 200, -19, 4, 5], [-165, 288, -19, -12, 4], [-79, 218, -9, 18, 3],
      [109, 206, 16, 9, 5], [153, 305, 20, -6, 3], [211, 177, 19, 2, 5],
      [-292, 166, 14, 12, 3], [199, -170, 20, -3, 4], [-265, -173, 18, -2, 4]
    ]) {
      const mid = (count - 1) / 2;
      shrubs.place(planting, x + dx * mid, .17, z + dz * mid, Math.hypot(dx, dz) * mid + 10, 1, 9.2,
        -Math.atan2(dz, dx));
      for (let i = 0; i < count; i++) {
        const u = x + dx * i + 2.9 * Math.sin(z + 2.4 * i), v = z + dz * i + 3.2 * Math.cos(x + 2.4 * i);
        const h = 10.5 + 2.7 * Math.cos(i * 2.63 + x);
        dark.place(stem, u, h * .26, v, 1, h * .55, 1);
        trees.place(crown, u, h * .729, v, h * .55, h * .425, h * .47, u);
      }
    }
    for (const [layer, material, key] of [
      [grass, M.bankGrass, 'BankGrass'], [paving, M.bankPath, 'Path'], [stone, M.bankStone, 'BankStone'],
      [shrubs, inkMat(.16, false, ['#67785c', '#b6bd9d']), 'glaze'],
      [trackBed, inkMat(.04, false, ['#656f70', '#aab6b1']), 'tvSteel'],
      [roads, inkMat(.08, false, ['#5c625b', '#a5a495']), 'deck'],
      [water, inkMat(.21, false, ['#657e75', '#a9bfaf']), 'Water'],
      [trees, inkMat(-.07, false, ['#345245', '#819477']), 'pineNeedles'],
      [dark, M.roof, 'ink'], [light, M.pale, 'tvWhite']
    ]) {
      const mesh = layer.mesh(material);
      mesh.userData.materialKey = key;
      grounds.add(mesh);
    }
    let grade = 0;
    for (let x = -300; x <= 300; x += 50) for (let z = -204; z >= -284; z -= 40) {
      const p = site.base.localToWorld(V(x, 0, z));
      const ground = plantingSurface(p.x, p.z);
      if (ground !== null) grade = Math.max(grade, (ground + .095 - p.y) / site.base.scale.y / (-z - 164));
    }
    for (const mesh of grounds.children) {
      const p = mesh.geometry.attributes.position;
      for (let i = 0; i < p.count; i++) {
        if (p.getZ(i) < -164) p.setY(i, p.getY(i) - (p.getZ(i) + 164) * grade);
      }
      mesh.geometry.computeVertexNormals();
    }
    grounds.position.copy(site.base.position);
    grounds.quaternion.copy(site.base.quaternion);
    grounds.scale.copy(site.base.scale);
    scene.add(grounds);
  }
