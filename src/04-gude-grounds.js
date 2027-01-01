  // 殿庭只随沙盘落位，不改变圆通宝殿的取景范围或展厅原模。
  function buildGudeGrounds(site) {
    const court = new THREE.Group(), layers = new Map();
    court.userData.atlasGround = site.key;
    court.name = '古德寺 · 殿庭';
    const layer = material => {
      if (!layers.has(material)) layers.set(material, new Acc());
      return layers.get(material);
    };
    const stone = layer('granite'), coping = layer('paleGranite'), tile = layer('wtSash');
    const bark = layer('timber'), pots = layer('firedBrick'), bronze = layer('shadow');
    const foliage = layer('pineNeedles'), sunlit = layer('glaze');
    const sides = [-1, 1];

    // 35 米殿基外是青石铺地。殿门五级石阶止于 z=22.31，前院向西展开。
    // 南墙转折后收窄，为藏经阁东北角（约 x=14.7, z=26.7）留出位置。
    stone.box(49, .56, 47, 0, -.23, 3).box(39, .56, 10.5, -5, -.23, 31.75);
    const strip = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
    for (const i of sides) {
      coping.place(strip, i * 3, .074, 29.65, .34, 1, 14.7);
      const end = i > 0 ? 26.5 : 37;
      coping.place(strip, i * 17.81, .074, (end - 17.8) / 2, .32, 1, end + 17.8);
      coping.place(strip, i * 10.44, .074, 17.86, 14.42, 1, .33);
    }
    for (let i = 0; i < 8; i++) {
      tile.place(strip, i < 2 ? 0 : -1.6, .072, 23.01 + i * 1.91, i < 2 ? 35.2 : 32, 1, .127);
    }

    // 后墙与折返墙保留压顶和壁柱，两侧留出通道。
    coping.box(48.5, 2.93, .42, 0, 1.47, -20);
    tile.box(48.8, .26, .75, 0, 3.04, -20);
    for (const i of sides) {
      const length = i > 0 ? 44 : 17.6, bays = i > 0 ? 6 : 3;
      const middle = -20 + length / 2;
      coping.box(.38, 2.33, length, i * 24.08, 1.17, middle);
      tile.box(.74, .22, length + .32, i * 24.08, 2.41, middle);
      for (let j = 0; j <= bays; j++) {
        coping.box(.57, 2.49, .61, i * 24.08, 1.25, -20 + length * j / bays);
      }
      for (const [z, depth] of [[-12, 15.1], i > 0 ? [21.4, 9.2] : [24, 15.1]]) {
        coping.box(3.92, .36, depth, i * 21.84, .19, z);
        foliage.place(strip, i * 21.84, .4, z, 3.54, 1, depth - .4);
      }
    }

    coping.box(2.36, .36, 2.36, 12.6, .19, 30.4);
    foliage.place(strip, 12.6, .4, 30.4, 2, 1, 2);
    // 内冠保留墨色体积。外层沿枝条转开，复用街巷树叶，可从四面观看。
    const crown = new THREE.IcosahedronGeometry(1);
    crown.setAttribute('normal', crown.attributes.position.clone());
    const branches = [], uv = [], faces = [];
    function sprigs(x, z, low, height, span, count, taper) {
      for (let j = 0; j < count; j++) {
        const t = j / count, angle = j * 2.4 + x + z;
        const dx = Math.cos(angle), dz = Math.sin(angle);
        const reach = span * (1 - taper * t) * (.92 + .14 * Math.sin(j * 3.6));
        const y = low + t * height * .64, rise = height * (.59 - t * .22);
        const lean = reach * Math.sin(j * 1.3) * .41, k = branches.length / 3;
        for (const [s, v] of [[0, 0], [1, 0], [1, 1], [0, 1]]) {
          branches.push(x + dx * s * reach - dz * v * lean, y + v * rise - s * reach * .18,
            z + dz * s * reach + dx * v * lean);
          uv.push(s, v);
        }
        faces.push(k, k + 1, k + 2, k, k + 2, k + 3);
      }
    }
    // 水杉退到南墙。北廊一侧用矮树冠衬出连续的尖拱。
    for (const [z, h] of [[-16, 12], [-8, 14.8], [1, 13.1], [11, 14.4], [19, 13.6]]) {
      const x = 22.1 + .46 * Math.cos(z);
      bark.box(.34, h * .66, .34, x, h * .33, z);
      foliage.place(crown, x, h * .46, z, 1.41, h * .26, 1.55, z);
      sunlit.place(crown, x + .17, h * .68, z, .92, h * .24, 1.14, z + 1);
      sprigs(x, z, h * .17, h * .84, 3.13, 23, .7);
    }
    for (const [x, z, h] of [[-21, -16, 6.5], [-22, -9, 5.1], [-22, 19, 5.6], [-21, 24, 4.9],
                              [-22, 29, 6.3], [21, 24, 6.4], [12.6, 30.4, 5.6]]) {
      const spread = h * .32;
      bark.beam(V(x, .1, z), V(x - .52, h * .66, z), .23);
      bark.beam(V(x - .24, h * .35, z), V(x + spread * .7, h * .68, z + .4), .15);
      foliage.place(crown, x - .61, h * .65, z - .31, spread * .62, .16 * h, spread * .69, x);
      foliage.place(crown, x + spread * .56, h * .73, z + .5, spread * .56, .16 * h, spread * .72, z);
      sunlit.place(crown, x, h * .79, z - .34, spread * .72, .17 * h, spread * .64, h);
      sprigs(x, z, h * .37, h * .72, spread * 1.57, 15, .39);
    }

    // 门廊两侧各一株棕榈，羽状叶分层下垂。木盆景框出中轴。
    for (const i of sides) {
      const x = 8.77 * i, y = i > 0 ? 8.42 : 8.78, z = 18.69;
      bark.beam(V(x + i * .47, .04, z), V(x, y, z), .25);
      const leaves = [];
      for (let j = 0; j < 15; j++) {
        const angle = 2.4 * j + i, c = Math.cos(angle), s = Math.sin(angle);
        const lift = (j % 3) * .52, reach = 1.99 - .46 * lift;
        const point = (r, h, w) => [r * c - s * w, h, r * s + c * w];
        const a = point(reach * .56, lift, -.37), b = point(reach * .56, lift, .37);
        const tip = point(reach, lift * 1.42 - 1.2, 0), mid = point(reach * .55, lift + .19, 0);
        leaves.push(0, 0, 0, ...mid, ...a, 0, 0, 0, ...b, ...mid, ...a, ...mid, ...tip, ...mid, ...b, ...tip);
      }
      const fronds = new THREE.BufferGeometry();
      fronds.setAttribute('position', new THREE.Float32BufferAttribute(leaves, 3));
      fronds.computeVertexNormals();
      foliage.geo(fronds, x, y, z);
      for (const [a, b, r] of [[4.08, 22.55, .73], [9.11, 22.45, 1.15], [18.6, -4.8, 1], [18.6, 5.1, .94]]) {
        pots.box(1.12, .67, 1.12, i * a, .38, b).box(1.22, .12, 1.22, i * a, .72, b);
        bark.box(.11, 1.28, .11, i * a, 1.27, b);
        sprigs(i * a, b, 1.32, 1.83 * r, 1.36 * r, 7, .47);
      }
    }

    // 殿前老照片中的双檐方炉。置于庭院前端，与门廊拉开距离。
    const z = 33.2;
    coping.box(3.44, .13, 2.36, 0, .11, z);
    for (const i of sides) for (const j of sides) {
      bronze.box(.19, 2.1, .19, i * .96, 1.07, z + j * .6);
      bronze.box(.15, .65, .15, i * .82, 2.78, z + j * .47);
    }
    bronze.box(2.26, .56, 1.56, 0, .8, z);
    layer('bronze').box(2.49, .13, 1.73, 0, 1.1, z).box(2.27, .1, 1.59, 0, .54, z);
    bronze.box(1.32, .12, .14, 0, 3.48, z);
    const hip = new THREE.CylinderGeometry(.36, Math.SQRT1_2, 1, 4, 1, false, Math.PI / 4);
    for (const [width, depth, low] of [[2.94, 2.08, 2.06], [2.48, 1.71, 3.02]]) {
      bronze.place(hip, 0, low + .23, z, width, .46, depth);
      for (const i of sides) for (const j of sides) {
        bronze.beam(V(i * width * .44, low + .05, z + j * depth * .44),
          V(i * width * .55, low + .33, z + j * depth * .55), .12);
      }
    }

    for (const [key, geometry] of layers) {
      const mesh = geometry.mesh(architectureMaterials[key], false);
      const p = mesh.geometry.attributes.position;
      const sky = new Uint8Array(p.count);
      for (let i = 0; i < p.count; i++) {
        sky[i] = Math.min(255, 170 + 15 * Math.max(0, p.getY(i)));
      }
      mesh.geometry.setAttribute('skyVisibility', new THREE.BufferAttribute(sky, 1, true));
      mesh.userData.materialKey = key;
      court.add(mesh);
    }
    const leaves = new THREE.BufferGeometry();
    leaves.setAttribute('position', new THREE.Float32BufferAttribute(branches, 3));
    leaves.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    leaves.setIndex(faces);
    leaves.computeVertexNormals();
    // 印刷后处理按预乘透明度读色，叶缘须混合，且不把零碎叶片写入轮廓深度。
    const sprigMesh = new THREE.Mesh(leaves, new THREE.MeshBasicMaterial({
      map: laneFoliage, transparent: true, depthWrite: false, alphaTest: .065,
      color: 0xacb7b1, fog: true, side: THREE.DoubleSide
    }));
    sprigMesh.userData.materialKey = 'PaperFoliage';
    court.add(sprigMesh);
    court.position.copy(site.base.position);
    court.quaternion.copy(site.base.quaternion);
    court.scale.copy(site.base.scale);
    scene.add(court);
  }
