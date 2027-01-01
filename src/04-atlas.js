  // 城市远景只保留屋脊、外轮廓、桥跨和索塔。尺寸与近景一样，均用局部米制坐标。
  function atlasMassing(site) {
    const { key, height: h, x: [x0, x1], z: [z0, z1] } = site;
    const x = (x0 + x1) * .5, z = (z0 + z1) * .5, w = x1 - x0, d = z1 - z0;
    const group = new THREE.Group(), layers = new Map();
    const part = name => {
      if (!layers.has(name)) layers.set(name, new Acc());
      return layers.get(name);
    };
    const box = (mat, a, b, width, depth, low, high, yaw) =>
      part(mat).box(width, high - low, depth, a, (low + high) * .5, b, yaw);
    const sides = [-1, 1];
    function roof(mat, a, b, width, depth, low, high, ratio = .27) {
      const hip = new THREE.CylinderGeometry(Math.SQRT1_2 * ratio, Math.SQRT1_2, 1, 4, 1, false, Math.PI / 4);
      part(mat).place(hip, a, (low + high) * .5, b, width, high - low, depth);
    }
    function hall(a, b, width, depth, high, tile = 'qcSlate', walls = 'vermilion') {
      box(walls, a, b, width * .82, depth * .8, -.4, high * .74);
      roof(tile, a, b, width, depth, high * .73, high);
    }
    function block(a, b, width, depth, high, mat = 'paleGranite', top = 'granite') {
      box(mat, a, b, width * .98, depth * .98, -.5, high * .93);
      box(top, a, b, width, depth, high * .93, high);
    }
    function plan(mat, outline, low, high) {
      const shape = new THREE.Shape(outline.map(([u, v]) => new THREE.Vector2(u, v)));
      const solid = new THREE.ExtrudeGeometry(shape, { depth: high - low, bevelEnabled: false });
      part(mat).geo(solid.rotateX(-Math.PI / 2), 0, low, 0);
    }
    if (ATLAS_MODELS[key].shots) {
      atlasSpan(key, part, box, h);
    } else if (key === 'floodmonument') {
      block(0, 1, 41, 36, 4.9);
      box('paleGranite', 0, 0, 14.2, 6, 4.85, h - 3.6);
      box('cityWall', 0, 0, 15.4, 7.2, h - 5.1, h - 2.4);
      part('jhRed').place(new THREE.CylinderGeometry(1, 1, 1, 12).rotateX(Math.PI / 2),
        0, 20.4, 3.09, 3.8, 3.8, .42);
      box('jhRed', 0, 0, 3.6, 2.4, h - 2.4, h);
    } else if (key === 'minsheng') {
      block(x, z, w, d, 23, 'tvGlass');
      box('tvGlass', 0, 0, 43, 43, 0, 249.3);
      for (const s of sides) for (const t of sides) box('tvSteel', s * 20.5, t * 20.5, 2, 2, 1, 249.3);
      for (let i = 0; i < 6; i++) {
        const a = 43 - i * 6.1;
        box('tvSteel', 0, 0, a, a, 249.3 + i * 9, 258.3 + i * 9);
      }
      box('bridgeSteel', 0, 0, 1.53, 1.53, 303, h);
    } else if (key === 'corporateavenue') {
      block(x, z, w, d, 13.2, 'tvGlass');
      for (const side of sides) {
        const top = side < 0 ? h : 248.91, cut = side < 0 ? 356.89 : 238.19;
        const shell = new THREE.BoxGeometry(1, 1, 1, 1, 6, 1);
        const p = shell.attributes.position;
        for (let i = 0; i < p.count; i++) {
          const edge = side * p.getX(i) > 0;
          const y = (p.getY(i) + .5) * (edge ? top : cut);
          const taper = side < 0 ? .000128 * (y - 19) ** 2 : .000325 * (y - 93) ** 2;
          p.setXYZ(i, side * (edge ? 41.7 - taper : -26), y, 36.65 * p.getZ(i) + (side < 0 ? -1.61 : 2.94));
        }
        shell.computeVertexNormals();
        part(side < 0 ? 'tvGlass' : 'tvSteel').geo(shell, 0, 0, 0);
      }
    } else if (key === 'whiec') {
      for (const s of sides) for (let i = 0; i < 6; i++) {
        const a = s * THREE.MathUtils.degToRad(30 + i * 20), sx = Math.sin(a), sz = Math.cos(a);
        box('tvWhite', sx * 279, sz * 279, 93, 171, 0, 31.8, a);
        box('tvGlass', sx * 285, sz * 285, 77, 129, 31.8, 33.8, a);
      }
      part('tvGlass').cyl(68, h - 4, 0, (h - 4) / 2, 0);
      part('tvWhite').cyl(74, 4, 0, h - 2, 0);
    } else if (key === 'whicc') {
      block(0, 39, 432, 255, 7.1);
      for (const s of sides) for (let i = 0; i < 6; i++) {
        const rise = 98 - 69 * (i / 5) ** 1.3;
        const dx = 37 + i * 31, dz = 116 - 71 * (dx / 207) ** 1.7;
        box('tvGlass', s * dx, dz, 33, 47, 7, rise, s * .38);
        box('tvWhite', s * dx, dz, 33, 51, rise - 2, rise + 1, s * .38);
      }
      part('tvSteel').cyl(24, 16, 0, 77, 117);
      for (const s of sides) part('tvWhite').place(new THREE.CylinderGeometry(.58, 1, 1, 12),
        s * 36, 25, -41, 44, 40, 102);
    } else if (key === 'sakurapagoda') {
      block(0, 0, 16.54, 16.54, 1.33);
      for (let i = 0; i < 5; i++) {
        const bottom = 1.3 + 4.51 * i, width = 11.18 - .83 * i;
        box('vermilion', 0, 0, width * .57, width * .57, bottom, bottom + 3.884);
        roof(i === 4 ? 'plaqueGold' : 'glaze', 0, 0, width, width, bottom + 3.67, bottom + 4.96, .49);
      }
      part('plaqueGold').cone(.86, h - 24, 0, (h + 24) / 2, 0, UP);
    } else if (key === 'changtian') {
      hall(0, 0, 34.27, 15.49, h, 'glaze', 'cityWall');
      for (const s of sides) {
        hall(s * w * .32, 0, w * .29, 5.9, 4.82, 'glaze', 'cityWall');
        hall(s * 35.66, 0, 10.11, 10.11, 7.6, 'glaze', 'cityWall');
      }
    } else if (key === 'zhonghua') {
      box('tvSteel', 0, 0, 90, 16, -.45, .86);
      box('ochre', 0, 0, 73, 10.6, .85, 6.91);
      for (const s of sides) for (const y of [2, 5.1]) box('tvGlass', 0, s * 5.29, 64, .18, y, y + 1.36);
      box('tvWhite', 0, 0, 80.51, 14.56, 9.27, 9.82);
      for (let i = -8; i <= 8; i++) for (const s of sides) box('tvWhite', 4 * i, s * 5.7, .32, .35, 6.6, 9.42);
      box('bridgeSteel', -18, 26.5, 6.8, 39, .54, .88);
      box('paleGranite', -18, 26.5, 7.42, 39, 4, 4.26);
      for (const s of sides) for (let i = 0; i <= 7; i++) box('tvWhite', -18 + 3.2 * s, 7.6 + i * 5.42, .24, .24, .78, 4.05);
    } else if (key === 'gude') {
      block(0, 0, 35, 35, 12.1, 'stone', 'paleGranite');
      block(0, 18.4, 8, 6.4, 9.7, 'stone');
      for (const r of [14, 6.2, 0]) {
        for (const i of r ? sides : [0]) for (const j of r ? sides : [0]) {
          const high = r ? 21.7 : h;
          part('stone').cyl(1.99, 4, i * r, 14, j * r);
          part('paleGranite').cone(2.34, high - 16, i * r, 8 + high / 2, j * r, UP);
        }
      }
    } else if (key === 'bagong') {
      for (const i of sides) {
        box('firedBrick', i * 11, 18, 10, 74, -.3, 16.7, -.27 * i);
        box('firedBrick', i * 18, -32, 12, 39, -.3, 16.7, -.24 * i);
      }
      block(0, -49, 44, 11, 17.6, 'firedBrick');
      block(0, -16, 41, 9, 17, 'firedBrick');
      part('firedBrick').cyl(5, 18, 0, 9, 51);
      part('qcSlate').cone(5, h - 18, 0, 9 + h / 2, 51, UP);
    } else if (key === 'dazhimen') {
      hall(0, 0, w, 15, 10.4, 'qcSlate', 'paleGranite');
      for (const i of sides) for (const j of sides) {
        hall(i * 6.74, j * 8.36, 6, 5.8, h, 'blueTile', 'paleGranite');
      }
    } else if (['hsbc', 'yokohama', 'hankouart', 'jianghanhotel'].includes(key)) {
      const hotel = key === 'jianghanhotel';
      const face = d * (key === 'hankouart' ? .79 : .93);
      block(x, z - (d - face) / 2, .98 * w, face, .92 * h, hotel ? 'plaster' : 'paleGranite');
      const n = key === 'hsbc' ? 10 : 8;
      for (let i = 0; i < n; i++) {
        box('jhTrim', x + w * .079 * (i - (n - 1) * .5), z0 + face, .027 * w, .11 * d, 0, .86 * h);
      }
      if (hotel) for (const i of sides) roof('qcSlate', i * w * .34, z, w * .23, d * .73, h * .91, h, .5);
      else box('jhTrim', x, z0 + face, .8 * w, .13 * d, .86 * h, h);
    } else if (key === 'pinghe') {
      for (let i = 0; i < 4; i++) {
        hall(x0 + w * (i + .5) / 4, z, w * .249, d * .95, i === 1 ? h : h * .78, 'tvSteel', 'firedBrick');
      }
    } else if (key === 'whulib' || key === 'whuadmin') {
      const admin = key === 'whuadmin';
      for (const i of sides) {
        for (const j of sides) hall(x + i * w * .32, z + j * d * .26, .35 * w, d * .45, h * .5, 'patina', 'stone');
      }
      hall(0, 0, admin ? 31 : 24, admin ? 31 : 37, h * .79, 'patina', 'stone');
      part('patina').cyl(6.2, h * .23, 0, h * .875, 0);
    } else if (key === 'cugmuseum') {
      // The aluminium sphere stops at its circular curb.
      const globe = new THREE.SphereGeometry(11.625, 16, 8, 0, Math.PI * 2, 0, 2.01);
      part('tvWhite').geo(globe, -31.11, 5.676, 10.23);
      part('granite').cyl(10.56, .85, -31.11, .38, 10.23);
      box('tvGlass', 22, 0, 45.2, 37, -.1, 22.86);
      box('stone', 22, -10.9, 45.6, 17.3, 20.4, 27, -.066);
      box('paleGranite', 7.4, 13.7, 10.83, 12.3, 8, 22.5);
      box('tvGlass', 29.1, 14.4, 32.4, 12.5, 10.5, 22.5);
      box('stone', -11, 2.44, 23, 9.1, -.3, 10.7);
      part('steel').cyl(.19, h - 26, 43, (26 + h) / 2, -12);
    } else if (key === 'whut') {
      for (let i = 0; i < 5; i++) box('stone', 0, 0, 134 - 7 * i, 115 - 7 * i, 2.2 * i, 2.2 * i + 2.52);
      for (const s of sides) {
        box('tvGlass', 0, s * 23, 83, 26.4, 11, h);
        box('tvGlass', s * 33, 0, 17, 20, 11, h);
        for (let i = 0; i < 10; i++) {
          const y = h - i * 4.8;
          box('tvWhite', 0, s * 35.85, 84.6, 2.11, y - 1.51, y);
        }
      }
    } else if (key === 'zuel') {
      for (const [u, v, width, depth] of [[1.5, -44, 95, 15], [3, -3, 92, 28],
        [-18, 37, 32, 20], [36, 37, 25, 20], [15, -27, 21, 20], [9.7, 19, 23, 17]]) {
        block(u, v, width, depth, 21.7, 'tvWhite', 'cityShade');
      }
      block(-29.94, 26.46, 11.63, 11.63, 43, 'stone');
      box('tvWhite', -29.94, 26.46, 13.4, 13.4, 42.5, 48);
      roof('qcSlate', -29.94, 26.46, 14.1, 14.1, 48, h, .11);
    } else if (key === 'hzau') {
      box('stone', 0, -18, 191, 57, -.4, 6.21);
      block(0, -29, 134, 16, 18.03, 'jhTrim', 'cityRoof');
      block(81, -29, 29, 35, 17.5, 'jhTrim', 'cityRoof');
      block(.66, -28, 12, 21, 21.7, 'jhTrim', 'cityRoof');
      for (const s of sides) {
        block(s * 62.8, 39, 65, 15, 15.7, 'jhTrim', 'cityRoof');
        box('jhTrim', s * 60, 6, 13.6, 55, 9, 15.9);
        box('cityRoof', s * 60, 6, 13.9, 55, 15.8, 16.38);
      }
      part('steel').cyl(.16, h - 21, .66, (21 + h) / 2, -18.3);
    } else if (key === 'hust') {
      block(0, 2.23, 60.2, 17.31, 35.06, 'paleGranite');
      block(0, 12.42, 18, 5.31, 10.3, 'jhTrim');
      for (const s of sides) {
        box('stone', 23.7 * s, 1, 8.25, 9, 34, h);
        block(38.6 * s, 1.65, 17.3, 15.8, 26.3, 'stone');
        block(57.2 * s, 0, 20.8, 9.2, 22.1, 'stone');
        block(73 * s, 0, 11.3, 68.9, 18.4, 'stone');
        for (const t of sides) {
          block(87.4 * s, 29.1 * t, 19, 10.7, 18.46, 'stone');
          block(105.7 * s, 28.5 * t, 18.8, 20.5, 22.42, 'stone');
        }
      }
    } else if (key === 'hifa') {
      block(0, 0, 65, 18.5, 21.4, 'stone');
      box('stone', -28.2, 14.3, 8.61, 11.6, 9.2, 21.4);
      block(-28.2, 20.2, 7.5, 7.55, 25.13, 'stone');
      roof('qcSlate', -28.2, 20.2, 8.24, 8.26, 25, 27.6);
      part('steel').cyl(.13, h - 27, -28.2, (27 + h) / 2, 20.2);
    } else if (key === 'jhun') {
      block(0, 0, 81.54, 81.54, 17.96, 'jhTrim', 'paleGranite');
      box('wtGlass', 0, 0, 53, 58.67, 17, 20.4);
      box('jhTrim', 0, 0, 33.03, 33.03, 17.6, 41.46);
      for (const s of sides) {
        box('jhTrim', 0, 21.87 * s, 62.63, 14.92, 17, 26.37);
        for (const t of sides) {
          box('jhTrim', 14.28 * t, 14.28 * s, 9.07, 9.07, 25.8, 42.8);
          box('wtSash', 14.28 * t, 14.28 * s, 6.2, 6.2, 42, 45.76);
          box('tvWhite', 14.28 * t, 14.28 * s, 12.18, 12.18, 45.6, h);
        }
      }
    } else if (key === 'whcm') {
      block(14.5, -2.44, 46.8, 38, 20.1);
      block(-22, -10.1, 32.97, 23.4, 21.3);
      part('paleGranite').cyl(9.82, 23, -19.8, 11.3, 12.82);
      for (const a of [-1.38, 10.83, 23.05]) {
        part('tvGlass').cyl(5.2, h - .9, a, (h - .9) / 2, 15);
        part('paleGranite').cyl(5.88, 1, a, h - .5, 15);
      }
    } else if (key === 'hubu') {
      plan('jhGranite', [[-32, -56.6], [44.5, 19.3], [-32, 20.6]], -.4, h - 1);
      plan('paleGranite', [[-35, -63.6], [51, 21.9], [-35, 23.6]], h - 1, h);
      block(-2, 33, 47, 38, 15.4, 'wtGlass');
      part('tvGlass').cyl(25.4, 17.1, 39.3, 8.4, 32.9);
      plan('paleGranite', [[15, -29.3], [50.4, -68], [53.7, 3.8]], 16.8, 21.9);
    } else if (key === 'ccnu') {
      block(0, 8.5, 97, 19, 16.9, 'paleGranite', 'patina');
      block(2.13, 9, 22.9, 20.8, 24, 'paleGranite', 'patina');
      block(2.13, -6.9, 12.5, 13.4, 15.7);
      block(1, -19.5, 46.5, 13.9, 18.3, 'paleGranite', 'patina');
      hall(2.13, 22.2, 14.6, 8, 8.84, 'patina', 'paleGranite');
      part('steel').cyl(.13, h, 1.72, h / 2, 39.96);
    } else if (key === 'hbut') {
      block(0, 1, 23, 62, 33.6, 'tvGlass');
      for (const a of sides) {
        block(a * 38, 0, 11, 22, 32.6, 'wtGlass');
        for (const b of sides) {
          block(a * 30.6, b * 23.7, 39.8, 28.5, 36, 'tvGlass', 'paleGranite');
          for (const y of [9.8, 15, 20, 25.2, 30.4]) box('paleGranite', a * 30.6, b * 23.7, 40.5, 29, y, y + .97);
        }
      }
      block(0, 44, 76, 19, 5.3);
    } else if (key === 'scuec') {
      block(0, -42.36, 14, 10.6, 62.8, 'tvGlass');
      for (const a of sides) {
        block(a * 18.78, -42.36, 25, 25, 65, 'jhGranite', 'patina');
        block(a * 18.78, -42.36, 18.7, 18.7, 75.9, 'jhGranite');
        roof('patina', a * 18.78, -42.36, 19.4, 19.4, 75.6, 78.6);
        box('jhGranite', a * 18.78, -42.36, 13.1, 13.1, 77, 79.6);
        roof('patina', a * 18.78, -42.36, 16.3, 16.3, 79.3, h, .05);
        block(a * 71.5, -22, 25, 25, 27, 'jhGranite', 'patina');
        block(a * 68.5, 4, 18, 29, 23, 'jhGranite', 'patina');
        block(a * 62, 24, 22, 23, 27, 'jhGranite', 'patina');
        block(a * 47, 37, 23, 10, 14, 'wtGlass', 'patina');
      }
      block(0, -4, 18, 69, 12);
      block(0, 41, 78, 30, 18, 'jhGranite', 'patina');
    } else if (key === 'wpu') {
      block(3.8, -9.8, 80.2, 22.2, 45.6);
      block(-35, -6, 10, 17, 49.7);
      part('wtGlass').cyl(24.2, 33.8, -3.83, 16.72, -.72);
      part('paleGranite').cyl(24.4, 1.6, -3.83, 34.28, -.72);
      block(36, 3, 14, 13, 44.9);
      block(35.3, 30.1, 9.2, 9.6, 21.6, 'tvGlass');
      box('wtGlass', 35.3, 17.6, 9.1, 17, 15.2, 21.5);
      block(26.4, -35.6, 29.1, 30.2, 20.9);
      block(22.2, -65.4, 20.1, 31, 15.2);
    } else if (key === 'hbtcm') {
      block(0, -8.3, 62.4, 54.4, 43.5, 'wtGlass');
      for (const a of sides) {
        block(a * 24.9, 27, 12.7, 17.3, 43.5);
        block(a * 42, 0, 23.7, 44.4, 17.4);
      }
      box('paleGranite', 0, 29, 38, 13.2, 35.7, 43.5);
      block(0, 34.6, 84, 8.2, 2.4);
    } else if (key === 'wsi') {
      // 沿方形场地采样球面，切去四角后檐口落在分叉支座上。
      const shell = new THREE.BoxGeometry(77.53, 1, 77.53, 8, 1, 8);
      const vertices = shell.attributes.position;
      for (let i = 0; i < vertices.count; i++) {
        const a = vertices.getX(i), b = vertices.getZ(i);
        const s = 70.538 / Math.max(70.538, Math.abs(a) + Math.abs(b));
        const high = 27.72 - 77.877 + Math.sqrt(77.877 ** 2 - (a * a + b * b) * s * s);
        vertices.setXYZ(i, a * s, vertices.getY(i) > 0 ? high : high - 1.1, b * s);
      }
      shell.computeVertexNormals();
      part('tvWhite').geo(shell, 0, 0, 0);
      block(0, 0, 69, 69, 12.5, 'wtGlass', 'wtGlass');
      for (const a of sides) {
        block(a * 54, 7, 23, 44, 9.3, 'jhGranite', 'blueTile');
        for (const b of sides) box('paleGranite', a * 35, b * 35, 5, 5, 0, 9);
      }
    } else if (key === 'wtu') {
      for (const a of sides) {
        block(0, a * 19.2, 55.2, 15.6, 18.87, 'jhGranite');
        for (const b of sides) block(a * 27.48, b * 27.48, 8.36, 8.36, 19.7);
      }
      part('wtGlass').cyl(15.49, 25.2, 0, 12.4, 0);
      part('jhGranite').cyl(15.61, 1, 0, 25, 0);
      block(0, 28.8, 20.9, 8, 18.2, 'wtGlass');
    } else if (key === 'wust') {
      block(0, 0, 72, 111, 17.4, 'wtGlass', 'tvSteel');
      // 屋脊偏向东侧，两端沿山墙向内收。按主跨 74.5 米还原到展厅的尺度。
      const shell = new THREE.BoxGeometry(2, 1, 2, 8, 1, 8);
      const vertices = shell.attributes.position, unit = 74.5 / 65.56;
      for (let i = 0; i < vertices.count; i++) {
        const u = vertices.getX(i), v = vertices.getZ(i);
        const y = -52 * v - 2.25 + (v > 0 ? -9.54 : 14.06) * u ** 2 * Math.abs(v) ** 6;
        const axis = -4.117 - .0938 * y;
        const a = axis + u * (42 - Math.sign(u) * axis);
        const edge = 25.1 - .00167 * (y - 22.74) ** 2;
        const crest = 36.15 / unit - .00225 * (y - 13.46) ** 2;
        const peak = u === 0 ? crest - 2 : THREE.MathUtils.lerp(crest, edge, (Math.abs(u) - .25) / .75);
        vertices.setXYZ(i, a * unit, peak * unit + (vertices.getY(i) - .5) * 2.4, -y * unit);
      }
      shell.computeVertexNormals();
      part('tvWhite').geo(shell, 0, 0, 0);
      for (const s of sides) for (let i = 0; i < 8; i++) {
        const b = (i - 3.5) * 15.85;
        box('tvSteel', s * 42, b, 1.48, 2, .5, 28.5 - .00147 * (b + 25.85) ** 2);
      }
    } else if (key === 'hue') {
      block(2.44, -24, 104, 23.6, h, 'tvWhite');
      block(2.44, 24, 68.4, 19.2, 34.2, 'tvGlass');
      for (const s of sides) {
        block(2.44 + 36.87 * s, 25, 39.2, 24.1, 35.7, 'tvWhite');
        box('wtGlass', 2.44 + 36.87 * s, 36.4, 30.2, 2.2, 9, 33);
      }
      block(2.44, 0, 38.3, 29, 32.9, 'paleGranite');
      block(2.44, 42, 26, 14, 5);
    } else if (key === 'hbue') {
      plan('tvGlass', [[-23.2, -6.7], [-15.2, -14.8], [15.2, -14.8], [23.2, -6.7],
        [23.2, 6.7], [15.2, 14.8], [-15.2, 14.8], [-23.2, 6.7]], -.2, h - 5.6);
      for (const s of sides) {
        for (let i = -4; i <= 4; i++) box('tvWhite', i * 3.8, s * 14.7, .84, 1.16, 0, h);
        box('tvWhite', s * 19.1, 0, 7.6, 14.6, h - 8, h - 2);
      }
      box('tvSteel', 0, 0, 31.3, 30.2, h - 7.4, h);
    } else if (key === 'wbu') {
      block(0, 0, 101, 63, 10.1, 'tvGlass');
      // Keep the east terrace open even at the scale of the whole city.
      for (const [a, b, c, e] of [[-55, 16, -1, 1], [16, 48, -1, -.71],
        [16, 48, .71, 1], [48, 55, -1, 1]]) {
        const shell = new THREE.BoxGeometry(1, 1, 1, a < 0 ? 7 : 3, 1, 1);
        const p = shell.attributes.position;
        for (let i = 0; i < p.count; i++) {
          const u = THREE.MathUtils.lerp(a, b, p.getX(i) + .5);
          const v = THREE.MathUtils.lerp(c, e, p.getZ(i) + .5);
          const high = 19.412 - .001749 * (u + 18.225) ** 2;
          p.setXYZ(i, u, p.getY(i) > 0 ? high : 8.4, v * (41.95 - .003313 * u * u));
        }
        shell.computeVertexNormals();
        part('tvWhite').geo(shell, 0, 0, 0);
      }
    } else if (key === 'whxy') {
      for (const s of sides) {
        block(s * 30.8, 2.5, 25.4, 88.2, 12.9, 'tvWhite');
        box('tvWhite', s * 25.8, -3.21, 15.7, 67.3, 0, 34.4);
      }
      box('tvGlass', 0, -13, 37, 39, 0, 32.4);
      box('tvWhite', 0, 26.6, 39, 7.8, 27.4, 34.4);
      box('tvSteel', 0, -3.21, 58, 58, 32, 38.1);
      roof('blueTile', 0, -3.21, 77.6, 77.6, 37.9, 44.5, .6);
      box('wtGlass', 0, -3.21, 24.6, 24.6, 44.4, h);
    } else if (key === 'wdu') {
      // Clip the metal shell at the glazed west elevation.
      const shell = new THREE.SphereGeometry(1, 18, 7, 0, Math.PI * 2, 0, Math.PI * .52);
      const p = shell.attributes.position;
      for (let i = 0; i < p.count; i++) p.setZ(i, Math.min(.6165, p.getZ(i)));
      shell.computeVertexNormals();
      part('paleGranite').place(shell, 0, 10.57, 10.87, 37.65, 18.28, 57.44);
      const belt = new THREE.CylinderGeometry(1, .93, 1, 18);
      const rim = belt.attributes.position;
      for (let i = 0; i < rim.count; i++) rim.setZ(i, Math.min(.6165, rim.getZ(i)));
      part('tvGlass').place(belt, 0, 5.15, 10.87, 37.65, 10.87, 57.44);
      block(0, 48.5, 41.3, 16.5, 7.1);
    } else if (key === 'wids') {
      for (const [width, depth, offset, yaw] of [[31.6, 77, 0, 0], [29.6, 59, -3.72, Math.PI / 2]]) {
        box('firedBrick', 0, offset, width, depth, -.16, 22.62, yaw);
        const gable = new THREE.BoxGeometry(1, 1, 1, 2, 1, 1);
        const p = gable.attributes.position;
        for (let i = 0; i < p.count; i++) if (p.getY(i) > 0) p.setY(i, .5 - 1.84 * Math.abs(p.getX(i)));
        gable.computeVertexNormals();
        part('wtStone').geo(gable.scale(width + .8, 10.86, depth + .47).rotateY(yaw), 0, 27.42, offset);
      }
      box('firedBrick', 0, -3.72, 8, 8, 31, 37.5);
      box('firedBrick', -23.48, -22.28, 8.2, 8.2, 0, 47);
      roof('brownAshlar', -23.48, -22.28, 8.7, 8.7, 46.8, h, .041);
    } else if (key === 'wit') {
      block(-13.2, -3.1, 102.6, 34.7, 9.1, 'tvWhite');
      box('tvGlass', 0, 0, 75, 26.2, 5, h - 3.8);
      for (const s of sides) {
        box('tvWhite', 0, 9 * s, 75.8, 10.9, h - 4.4, h);
        for (const side of sides) box('tvWhite', 36.4 * side, 9 * s, 2.94, 10.9, 8.9, h);
        for (let i = 0; i < 5; i++) box('paleGranite', 0, s * 14.1, 73.8, 1, 16 + 3.83 * i, 17 + 3.83 * i);
      }
      box('tvGlass', -48.3, 9.7, 16.4, 6.1, 0, 10.2);
    } else if (key === 'whuscience') {
      box('stone', 0, 11, 126.4, 19.3, -.25, 6.42);
      for (const side of sides) {
        hall(side * 45, 11, 35, 19, 16.3, 'patina', 'paleGranite');
        hall(side * 44, -19, 38, 15, 13, 'patina', 'stone');
        part('stone').cyl(4, 14.6, side * 13.2, 7.3, 18);
      }
      hall(0, 11, 33, 36, 17, 'patina', 'stone');
      part('stone').cyl(10, 5.2, 0, 16.7, 10);
      const dome = new THREE.SphereGeometry(1, 14, 5, 0, Math.PI * 2, 0, Math.PI / 2);
      part('patina').place(dome, 0, 19, 10, 10, h - 19, 10);
    } else if (key === 'wanlin') {
      // Two angular bands around the open roof terrace. The tip overhangs the entrance.
      box('stone', 0, -1, 45, 84, -.4, 3.92);
      plan('tvGlass', [[-11,-16],[-2,-29],[13,-19],[18,23],[0,25],[-16,16]], 3.87, 17);
      plan('tvWhite', [[-20,6],[.15,-39],[14,-30],[16,9],[21,30],[-6,39],[-18,26]], 12, 20.3);
      plan('paleGranite', [[-20,6],[-7,11],[2,34],[-7,39],[-18,26]], 20, h);
    } else if (key === 'hblibrary') {
      box('tvGlass', 0, 0, 167, 90, -.5, 14);
      for (const s of sides) {
        box('paleGranite', s * 46, -3, 91, 97, 14, 30);
        box('tvGlass', s * 46, 39, 86, 14, 21, 35);
        box('tvWhite', s * 46, 0, 96, 105, 32, h);
        box('granite', s * 46, -11, 89, 74, 29, 33);
        box('tvGlass', s * 46, 1, 17.6, 39, h - 1.6, h + .1);
      }
    } else if (key === 'hankoupost') {
      plan('paleGranite', [[-5.34,-26],[5.34,-26],[32.8,11.8],[20.36,20.85],
        [0,-7.1],[-25.21,28.5],[-37.82,19.97]], -.35, 14.55);
      box('tvGlass', 0, 25.46, 6.2, 2, 0, 5.82);
      box('paleGranite', 0, 20, 10.8, 12, 13, h);
    } else if (key === 'wuhantheatre') {
      block(0, 2, 52, 69, 17.2);
      block(0, -26, 34, 29, h);
      for (let i = -2.5; i <= 2.5; i++) part('stone').cyl(.86, 12.8, i * 4.63, 6.4, 39.8);
      box('paleGranite', 0, 35.8, 29, 10, 12.7, 15.13);
    } else if (key === 'hongshanhall') {
      for (const s of sides) block(s * 33, 0, 28.7, 95, 16.9, 'jhTrim');
      block(0, -8, 42, 79, 23.1, 'stone');
      const vault = new THREE.CylinderGeometry(1, 1, 1, 10, 1, false, -Math.PI / 2, Math.PI).rotateX(-Math.PI / 2);
      part('paleGranite').place(vault, 0, 22, -8, 20, 8, 72);
      box('tvGlass', 0, 48.1, 39, 7, 0, 22.5);
      box('jhTrim', 0, 47.9, 42, 10, 21, 27.3);
      box('bridgeSteel', 0, 48, .36, .36, 26.4, h);
    } else if (key === 'qingchuanhotel') {
      plan('stone', [[-51,-13],[-22,-13],[-22,-24],[51,-24],[51,12],[37,43],[-6,25],[-51,25]], -.2, 9.2);
      box('tvGlass', -26.6, -3, 39.1, 21.9, 9, 73.5);
      for (let j = 0; j < 19; j++) {
        const y = 12.7 + 3.1 * j;
        box('jhTrim', -26.6, -3, 41.5, 24, y - .86, y + .42);
      }
      box('tvWhite', -26.6, -3, 34, 22.7, 71.6, 75.3);
      box('tvGlass', -26.6, -3, 23.7, 17.9, 75, 81.1);
      box('tvWhite', -26.6, -3, 21.5, 16.6, 81, h);
    } else if (key === 'zhiyinhao') {
      plan('tvScreen', [[-60,-6],[-54,-11],[30,-11],[48,-8],[60,0],[48,8],[30,11],[-54,11],[-60,6]], -.51, 4.17);
      for (let i = 0; i < 3; i++) {
        const z = 4.15 + i * 3.56;
        box('tvWhite', -8, 0, 95, 16, z, z + 3);
        box('tvGlass', -8, 0, 95.3, 16.25, z + 1, z + 2.3);
        box('jhTrim', -8, 0, 97, 20, z + 2.9, z + 3.62);
      }
      for (const x of [-36.3, -19.6]) {
        part('ochre').cyl(2.18, 5.62, x, 17.61, 0);
        part('tvScreen').cyl(2.21, 2.4, x, 21.53, 0);
      }
      box('tvWhite', -44, 0, .4, .4, 14.6, h);
    } else if (key === 'yangtzeculture') {
      block(0, -36, 239, 22, 13.4, 'stone', 'pineNeedles');
      for (let i = 0; i < 3; i++) {
        block(0, 47.5 - i * 30, 160 + i * 40, 26, 15.2 + i * 1.5, 'granite', 'pineNeedles');
        box('tvWhite', 0, 66.6 - i * 30, 155 + i * 40, 6, 14 + i * 1.5, 17 + i * 1.5);
      }
      block(0, 14, 40, 105, 18.1, 'tvGlass', 'tvSteel');
      plan('tvGlass', [[-43,-65],[-21,-98],[21,-98],[43,-65]], -.14, 13.82);
    } else if (key === 'shoujiang') {
      block(0, 0, 34, 12, 5.06, 'enamelWhite');
      roof('qcSlate', 0, 0, 34.4, 13.6, 4.92, h, .54);
      for (let i = -3; i <= 3; i++) box('jhWindow', 4.54 * i, 6, 1.55, .13, i % 2 ? 1.18 : .42, 3.32);
    } else if (key === 'whugate') {
      for (const i of [-1, -.43, .43, 1]) box('paleGranite', i * 5.82, 0, .95, 1.1, -.2, Math.abs(i) === 1 ? 6 : h);
      box('patina', 0, 0, 13.1, 1.6, 4.2, 5.3);
      box('stone', 0, 0, 6, 1.3, 5.3, 6.4);
    } else if (key === 'alexander') {
      hall(0, 0, 13.78, 15.7, 11.64, 'glaze', 'plaster');
      hall(0, 9.1, 6.82, 5.7, 8.77, 'glaze', 'plaster');
      part('paleGranite').cyl(4.34, 7.5, 0, 9.1, 0);
      part('glaze').cone(4.59, 3.76, 0, 14.28, 0, UP);
      part('plaqueGold').geo(new THREE.IcosahedronGeometry(1.18), 0, 16.76, 0);
      box('plaster', 0, 0, .21, .21, 16.2, h);
      box('plaster', 0, 0, 1.2, .21, h - .8, h - .6);
    } else if (key === 'shanghaichurch') {
      hall(0, -1, 28, 39, 11, 'redPantile', 'plaster');
      hall(0, -1, 14, 39, h - 2.3, 'redPantile', 'plaster');
      part('plaster').cyl(2.65, 18.7, -11, 9.35, -16.1);
      part('redPantile').cone(2.85, 1.6, -11, 19.5, -16.1, UP);
      box('plaster', 0, 15.71, .31, .32, 17.3, h);
      box('plaster', 0, 15.71, 2, .32, h - 1.4, h - 1.1);
    } else if (key === 'hankoustation') {
      hall(0, -9, 182, 61, 21.4, 'qcSlate', 'plaster');
      block(0, 4, 47, 53, 31, 'tvGlass', 'qcSlate');
      for (const s of sides) {
        block(30*s, 22, 14, 17, h - 7, 'plaster', 'paleGranite');
        roof('qcSlate', 30*s, 22, 15.9, 18, h - 7, h, .13);
      }
    } else if (key === 'whmuseum') {
      block(0, -1.6, 56, 65, 17.86, 'stone', 'qcSlate');
      block(0, -39.8, 64, 15.5, 12.18, 'stone', 'qcSlate');
      block(0, 3, 41, 39.5, 23.72, 'stone', 'qcSlate');
      roof('tvGlass', 0, 3.21, 26.5, 26.5, 23.68, 36.33, .03);
      box('tvSteel', 0, 3.21, .32, .32, 36.3, h);
      for (const s of sides) block(s * 26.2, 23.5, 19.3, 47.4, 16.3, 'stone', 'qcSlate');
      box('granite', 0, 46.6, 39, 40.9, 0, 5.075);
    } else if (key === 'wuchangstation') {
      box('tvGlass', 0, -2, 225, 63, 0, 27.4);
      box('paleGranite', 0, 32, 236, 20, 6.8, 9);
      for (const i of sides) {
        roof('redPantile', 77*i, -4, 83, 63, 26.7, 34, .85);
        for (const j of [17, 36]) box('plaster', i*j, 34, 9, 14, 0, 21);
      }
      box('tvGlass', 0, 0, 73, 64, 0, h - 9);
      roof('redPantile', 0, 0, 86, 77, h - 10, h, .75);
    } else if (key === 'whscience') {
      block(x, 0, 321, 38, 12, 'tvWhite', 'granite');
      part('tvWhite').place(new THREE.CylinderGeometry(1, 1, 1, 16).rotateX(Math.PI / 2),
        -13.3, 12, 1.5, 38, 23, 57);
      box('tvWhite', -108, 0, 12, 22, 11, 51);
      box('tvSteel', -108, 0, .88, .88, 51, h);
      for (const a of [57, 81]) box('tvGlass', a, 6, 5, 13, 11, 21);
    } else if (key === 'wuhancenter') {
      block(37.36, 69.2, 132.8, 51.8, 24, 'tvGlass', 'paleGranite');
      // The two halves taper towards the skylight, with a higher lip at the northeast end.
      for (const s of sides) {
        for (const [a, b, u, v] of [[0, 142.7, 1, 1], [142.7, 283.4, 1, .95], [283.4, h - 7, .95, .78]]) {
          const sail = new THREE.CylinderGeometry(1, 1, b - a, 16);
          const p = sail.attributes.position;
          for (let i = 0; i < p.count; i++) {
            const t = p.getY(i) > 0 ? v : u, q = p.getZ(i);
            const up = b === h - 7 && p.getY(i) > 0 ? q * 7 : 0;
            p.setXYZ(i, (s * 14.1 + p.getX(i) * 19.2) * t, p.getY(i) + up, q * (14.1 * t + 19.2));
          }
          sail.computeVertexNormals();
          part('tvGlass').geo(sail, 0, (a + b) * .5, 0);
        }
      }
      for (const level of [83.2, 142.7, 213.1, 283.4]) {
        part('tvSteel').cyl(level < 200 ? 33.45 : 32.4, 6, 0, level + 3, 0);
      }
    } else if (key === 'eastlakeeye') {
      const hub = 29.931;
      box('paleGranite', 0, 0, 28, 16.5, 0, 3.72);
      part('tvGlass').geo(new THREE.CylinderGeometry(3.6, 3.6, 8, 12).rotateX(Math.PI / 2), 0, hub, 0);
      for (const s of sides) for (const t of sides) {
        part('tvWhite').beam(V(0, hub, 3.4 * s), V(8.4 * t, 3.72, s * 6.6), .98);
      }
      for (let j = 0; j < 28; j++) {
        const point = i => V(24.95 * Math.sin(i * Math.PI / 14), hub + 24.95 * Math.cos(i * Math.PI / 14), 0);
        const u = point(j);
        part('tvWhite').beam(u, point(j + 1), .55);
        part('tvWhite').beam(V(0, hub, 0), u, .22);
        box('sakuraPink', u.x, 0, 2, 2.5, u.y - 1.99, u.y);
      }
    } else if (key === 'opticsvalley') {
      // Principal section heights, counterclockwise from east in plan.
      const sections = [[0,5,13],[21,8,17],[49,1,7],[97,9,21],[125,1,6],[143,4,10],[161,1,7],
        [188,15,29],[200,19,40],[218,10,22],[239,1,7],[265,6,14],[301,1,6],[321,7,16],[341,1,6]];
      part('paleGranite').geo(new THREE.CylinderGeometry(76.8, 76.8, .7, 36), 0, .14, 0);
      part('pineNeedles').geo(new THREE.RingGeometry(39, 59, 36).rotateX(-Math.PI / 2), 0, .56, 0);
      for (const t of [0, .5, 1]) {
        const points = sections.map(([angle, low, high]) => {
          const a = THREE.MathUtils.degToRad(angle), r = 45 + (t - .5) * Math.cos(6 * a) * 8;
          return V(r * Math.cos(a), THREE.MathUtils.lerp(low, high, t), -r * Math.sin(a));
        });
        const line = new THREE.CatmullRomCurve3(points, true);
        part(t === .5 ? 'tvSteel' : 'tvWhite').geo(new THREE.TubeGeometry(line, 48, 1.52, 4, true), 0, 0, 0);
      }
    } else if (key === 'whsports') {
      // Four open stands. The long roofs rise to 54.68 m, the goal ends to 39 m.
      const disc = new THREE.CylinderGeometry(1, 1, 1, 28);
      part('paleGranite').place(disc, 0, .35, 0, 157, .84, 139);
      part('wtTrim').place(disc, 0, .86, 0, 90, .48, 49);
      box('pineNeedles', 0, 0, 105, 68, 1, 1.25);
      for (const s of sides) for (const t of sides) {
        const height = s === 1 && t === 1 ? 46.3 : 40.55;
        part('tvSteel').cyl(5.4, height, 97.75 * s, height / 2, 74.39 * t);
      }
      for (const side of [true, false]) {
        const bays = side ? 16 : 12, rim = [], edge = [], heel = [], lower = [], toe = [];
        for (let j = 0; j <= bays * 2; j++) {
          const t = j / bays - 1, u = t * t, a = t * (side ? .853 : .938), r = side ? 124 : 84.2;
          const x = r * Math.sin(a), z = r * Math.cos(a) + (side ? 0 : 56);
          const y = side ? 36.63 - 12.31 * u : 26.27 - 2.36 * u;
          heel.push(V(x, y, z));
          edge.push(V(x, j % 2 ? side ? h - 21.52 * u : 39 - 6.29 * u : y, z));
          lower.push(V(x * .94, 0, z * .94));
          rim.push(side ? V(t * 72.45, 46.71 - 20.43 * u, 71.46 - 19.91 * u - 3.2 * u * u)
            : V(t * 46.1, 30.5 - 4.22 * u, 102 - 23.5 * u));
          toe.push(side ? V(t * 67, 1.3, 59 - 15 * u) : V(t * 42, 1.3, 92 - 18 * u));
        }
        for (const [mat, a, b] of [['tvWhite', edge, rim], ['paleGranite', lower, heel], ['tvRed', heel, toe]]) {
          const mesh = new THREE.PlaneGeometry(1, 1, 2 * bays, 1);
          mesh.setFromPoints(b.concat(a)).computeVertexNormals();
          for (const q of [0, Math.PI]) part(mat).place(mesh, 0, 0, 0, 1, 1, 1, q + (side ? 0 : Math.PI / 2));
        }
      }
    } else if (key === 'hubeiart') {
      block(-5.3, -15.37, 116.77, 26.76, 24.5);
      block(8.7, 3.2, 100.6, 16.2, h, 'paleGranite', 'paleGranite');
      const arc = (mat, rx, rz, low, high) => {
        const shell = new THREE.CylinderGeometry(1, 1, 1, 20, 1, false, -Math.PI / 2, Math.PI);
        part(mat).place(shell, 2.21, (high + low) / 2, 11.302, rx, high - low, rz);
      };
      arc('tvGlass', 36.75, 27.52, 0, 11.21);
      arc('paleGranite', 43.9, 34.59, 11.09, 11.72);
      for (let i = -10; i <= 10; i++) {
        const a = Math.PI * i / 20;
        box('tvWhite', 2.21 + Math.sin(a) * 42.4, 11.3 + Math.cos(a) * 33.3, .8, .97, 0, 11.4, a);
      }
      part('jhGranite').cyl(11, 6.73, -21.38, 15.05, 23.17);
    } else if (key === 'hanshow') {
      part('tvRed').cyl(54.3, 49.4, 0, 42.24, 0);
      part('tvWhite').cyl(54.4, 17.6, 0, 8.8, 0);
      part('tvScreen').cyl(29.2, 10, 0, 70, 0);
      // The eight steel ellipses share a vertical cylinder, rotating 45° at each crossing.
      for (let i = 0; i < 8; i++) {
        const ring = new THREE.CylinderGeometry(55, 55, .8, 24, 1, true);
        const a = (i + .5) * Math.PI / 4, p = ring.attributes.position;
        for (let j = 0; j < p.count; j++) {
          p.setY(j, p.getY(j) + .4582576 * (p.getX(j) * Math.sin(a) + p.getZ(j) * Math.cos(a)));
        }
        ring.computeVertexNormals();
        part('paleGranite').geo(ring, 0, 42.24, 0);
      }
    } else if (key === 'greenland') {
      for (const [a, b, r0, r1] of [[0, 155, 1, 1.04], [155, 315, 1.04, .98], [315, h, .98, .82]]) {
        const shell = new THREE.CylinderGeometry(34 * r1, 34 * r0, b - a, 12);
        const p = shell.attributes.position;
        for (let i = 0; i < p.count; i++) {
          const t = 1 - .22 * Math.cos(3 * Math.atan2(p.getX(i), p.getZ(i)));
          p.setXYZ(i, p.getX(i) * t, p.getY(i), p.getZ(i) * t);
        }
        shell.computeVertexNormals();
        part('tvGlass').geo(shell, 0, (a + b) / 2, 0);
      }
      for (let i = 0; i < 3; i++) {
        const a = (2 * i + 1) * Math.PI / 3;
        part('tvSteel').beam(V(40 * Math.sin(a), 0, 40 * Math.cos(a)), V(34 * Math.sin(a), h, 34 * Math.cos(a)), 4);
      }
    } else if (key === 'wuhanstation') {
      box('tvGlass', 0, 0, 441, 252, 0, 28);
      for (const sign of sides) for (let i = 0; i < 4; i++) {
        roof('tvWhite', sign * (101 + i * 37), 0, 44, 290 - i * 5, 26, 35, .61);
      }
      roof('paleGranite', 0, 0, 177, 312, 28, h, .25);
      for (let i = -5; i <= 5; i++) box('granite', i * 45, 0, 13, d, 14, 20);
    } else if (key === 'qinart') {
      for (let i = -3; i <= 3; i++) {
        const height = 10 + 13.55 * (.5 + Math.cos(i * 1.57) * .5);
        box('tvWhite', i * 23, 0, 24, 127, -.1, height);
      }
      for (const i of sides) for (const j of sides) box('tvGlass', i * 46, j * 29, 19, 20, 9.8, 10.4);
    } else if (key === 'zhangmuseum' || key === 'xinhaisouth') {
      const mat = key === 'zhangmuseum' ? 'bridgeSteel' : 'firedBrick';
      box('deepGlass', x, z, .63 * w, .68 * d, -.36, .67 * h);
      roof(mat, x, z, w, d, .55 * h, h, .87);
    } else if (key === 'ironworks') {
      hall(-6, -27, w * .85, d * .32, .55 * h, 'granite', 'firedBrick');
      hall(4, 25, w * .77, d * .39, .36 * h, 'tvSteel', 'firedBrick');
      part('firedBrick').cyl(2.2, h, -27, h / 2, -27);
    } else if (key === 'hanyangworks' || key === 'tanhualin') {
      hall(x, z, w * .83, d * .92, h, key === 'hanyangworks' ? 'granite' : 'redPantile', 'firedBrick');
    } else if (key === 'yubei') {
      box('stone', x, z, w, d, -.23, .44);
      for (const i of sides) for (const j of sides) {
        box('timber', x + i * w * .27, z + j * d * .27, .34, .34, .4, h * .74);
      }
      box('granite', x, z, 1.3, .51, .41, h * .47);
      roof('qcSlate', x, z, w, d, h * .62, h, .1);
    } else if (key === 'luomei') {
      hall(-13.8, 0, 22.94, 14.72, 9.59, 'qcSlate', 'vermilion');
      hall(11.92, 0, 26.7, 14.91, 9.89, 'qcSlate', 'plaster');
      hall(-1.7, .87, 9.04, 15.45, h, 'qcSlate', 'plaster');
    } else if (key === 'baotong') {
      box('paleGranite', 0, 4, 32, 36, -.16, 2.31);
      box('stone', 0, 0, 30.6, 23.9, 2.3, 4.91);
      hall(0, 0, 30.18, 23.48, h, 'towerTile', 'chuLacquer');
      roof('towerTile', 0, 0, 33.84, 26.74, 11.34, 14.82);
    } else if (key === 'yuji' || key === 'changchun') {
      const n = key === 'yuji' ? 2 : 3;
      for (let i = 0; i < n; i++) hall(x, z0 + (i + .5) * d / n, w * .76, d * .66 / n, h * (1 - .43 * i / n));
      for (const i of sides) hall(x + i * w * .407, z, w * .184, d * .8, h * .4);
    } else if (key === 'chugate' || key === 'qiyimen') {
      if (key === 'chugate') {
        // The low water gate is west of the twin towers, at the bend of the wall.
        const path = [[-46,-5.3,8.8],[-26,1.3,6],[-12,0,9.2],[12,0,9.2],[39,-3,7.1],[53,-7,5.8],[62,-13.6,4]];
        for (let i = 1; i < path.length; i++) {
          const [a,b,low] = path[i-1], [p,q,high] = path[i];
          box('brownAshlar', (a+p)/2, (b+q)/2, Math.hypot(p-a, q-b)+.84, 9, -.18, (low+high)/2, Math.atan2(b-q,p-a));
        }
        for (const i of sides) {
          hall(i * 6.21, -.43, 7.2, 7.8, h, 'chuTile', 'chuLacquer');
          roof('chuTile', i * 6.21, -.43, 9.94, 9.7, 14, 16);
        }
        hall(-46, -5.3, 8.5, 8.3, h * .73, 'chuTile', 'chuLacquer');
      } else {
        block(x, 0, w, d * .51, h * .39, 'brownAshlar');
        hall(x, z, w * .61, d * .48, h);
      }
    } else if (key === 'chumarket') {
      for (const i of sides) for (let j = 0; j < 7; j++) {
        hall(i * 9, -84 + j * 28, 10, 27, j % 3 ? 6 : h, 'qcSlate', 'timber');
      }
    } else if (key === 'qinopera' || key === 'qinmusic' || key === 'hubeisouth') {
      const tile = key === 'hubeisouth' ? 'qcSlate' : 'paleGranite';
      block(x, z, w * .88, d * .86, h * .55, 'tvGlass');
      roof(tile, x, z, w, d, h * .55, h * .77, .69);
      block(x, z - d * .1, w * .33, d * .44, h, 'stone', tile);
    } else {
      hall(x, z, w * .97, d * .88, h);
      if (key === 'baiyun') roof('qcSlate', x, z, w, d, h * .42, h * .62);
    }
    for (const [name, layer] of layers) {
      const mesh = layer.mesh(architectureMaterials[name], false);
      const p = mesh.geometry.attributes.position;
      const light = new Uint8Array(p.count);
      for (let i = 0; i < light.length; i++) light[i] = Math.min(255, Math.max(64, 135 + p.getY(i) / h * 120));
      mesh.geometry.setAttribute('skyVisibility', new THREE.BufferAttribute(light, 1, true));
      group.add(mesh);
    }
    return group;
  }

  const riverSections = {
    second: [-1138, 718, 26.5, 41.12],
    erqi: [-866, 866, 33.6, 42.8],
    yangsigang: [-1315, 1315, 35.25, 56.09],
    qingchuanbridge: [-151.465, 151.465, 19.54, 20.75],
    jianghanbridge: [-161.185, 161.185, 34, 21.03],
    baishazhou: [-539, 539, 26.5, 38.9],
    tianxingzhou: [-546, 546, 27, 54.85],
    gutian: [-341, 341, 41, 20.85],
    yuehu: [-254, 246, 52.94, 24.25],
    zhiyinspan: [-283.1, 283.1, 26, 20.4],
    changfeng: [-186, 186, 31.9, 21.5]
  };
  function atlasSpan(key, part, box, h) {
    const [a, b, width, y] = riverSections[key];
    const sides = [-1, 1], half = width * .5;
    const members = (mat, x, ...path) => {
      for (let i = 1; i < path.length; i++) {
        const [u, v] = path[i - 1], [z, height, t] = path[i];
        part(mat).beam(V(x, v, u), V(x, height, z), t);
      }
    };
    const piers = list => {
      for (const station of list) box('granite', 0, station, width * .75, 5, 0, y - 2);
    };
    if (key !== 'yuehu') box('deck', 0, (a + b) / 2, width, b - a, y - 3, y);
    if (key === 'baishazhou' || key === 'tianxingzhou') {
      const rail = key === 'tianxingzhou', gap = rail ? 252 : 309;
      piers(rail ? [-544, -448, 448, 544] : [-536, -489, 489, 536]);
      if (rail) {
        box('tvSteel', 0, 0, 30, b - a, 38, 40);
        for (const s of sides) for (let i = -13; i < 13; i++) {
          members('bridgeSteel', s * 15, [i * 42, 38], [(i+1)*42, y, 2.1]);
        }
      }
      for (const side of sides) {
        const at = side * gap;
        for (const s of sides) {
          const foot = s * (rail ? 21 : 15.5), shaft = s * (rail ? 4 : 3);
          const fulcrum = rail ? 37 : y;
          part('tvWhite').beam(V(s * 10, 0, at), V(foot, fulcrum, at), rail ? 8 : 6);
          part('tvWhite').beam(V(foot, fulcrum, at), V(shaft, rail ? 114 : h, at), rail ? 7 : 4.6);
          for (const k of sides) for (let i = 0; i < 6; i++) {
            const outer = side === k, z = at + k * (rail ? 238 : outer ? 222 : 302) * (1 - .152 * i);
            const x = rail ? shaft : s * (3.5 + i * .87);
            part('tvWhite').beam(V(x, h - 5 - i * 10, at), V(s * half, y, z), 1.04);
          }
        }
        if (rail) box('tvWhite', 0, at, 14, 8, 111, h);
        else box('tvWhite', 0, at, 20, 5, 98, 102.5);
        box('granite', 0, at, rail ? 45 : 34, 9, rail ? 30 : 32, rail ? 37 : 36);
      }
    } else if (key === 'gutian') {
      piers([-338, -293, -236, -126, 126, 236, 293, 338]);
      for (const s of sides) {
        const x = 21 * s, curve = [[-236, y + .6]];
        for (let i = -8; i <= 8; i++) {
          const z = i * 15.75, top = y + 4.3 + 42 * (i / 8) ** 2;
          curve.push([z, top, 1.02]);
          if (Math.abs(i) < 8) members('riverAzure', x, [z, y], [z, top, .54]);
        }
        members('riverAzure', x, ...curve, [236, y + .6, 1.04]);
        for (const k of sides) {
          box('riverAzure', x, k * 126, 6.2, 7, y - 2, h - 7);
          part('riverAzure').cone(5.3, 7, x, h - 3.5, k * 126, UP);
        }
        box('riverAzure', 0, s * 126, 43, 6, y + 37, y + 41);
      }
    } else if (key === 'yuehu') {
      for (const k of sides) {
        const x = 14.72 * k, at = -116 * k, high = k === 1 ? 114.5 : 110.5;
        box('deck', x, 0, 23.5, b - a, y - 2.24, y);
        for (const z of [-251, -225, -191, -116, 116, 186, 226, 244]) box('granite', x, z, 16, 4.5, 0, y - 2);
        for (const s of sides) {
          const foot = x + s * 13.15;
          part('tvWhite').beam(V(x + s * 9, 0, at), V(foot, y, at), 4.7);
          part('tvWhite').beam(V(foot, y, at), V(x + s * 1.6, high, at), 3.36);
          for (const t of sides) for (let i = 0; i < 6; i++) {
            const z = at + t * (k === t ? 225 : 126) * (1 - .15 * i);
            part('tvWhite').beam(V(x + s * (1.8 + i), high - 5 - i * 7, at), V(x + 11.2 * s, y, z), .78);
          }
        }
      }
    } else if (key === 'second' || key === 'erqi') {
      const tall = key === 'erqi';
      piers(tall ? [-863, -776, 776, 863] : [-1135,-1018,-898,-778,-635,-505,-380,380,505,635,716]);
      for (const at of tall ? [-616, 0, 616] : [-200, 200]) {
        for (const s of sides) {
          const foot = s * (tall ? 19 : 14.4);
          if (tall) {
            part('tvWhite').beam(V(12 * s, 0, at), V(foot, y, at), 8);
            part('tvWhite').beam(V(foot, y, at), V(3.3 * s, 137, at), 7);
            box('tvWhite', 3.3 * s, at, 6.3, 8, 136, h);
          } else box('tvWhite', foot, at, 5.6, 8, 0, h);
          for (const k of sides) for (let i = 0; i < 5; i++) {
            const anchor = (at < 0 && k < 0 || at > 0 && k > 0) ? (tall ? 157 : 176) : (tall ? 305 : 197);
            const z = at + k * anchor * (1 - .18 * i), top = h * (.96 - i * .055);
            part('tvWhite').beam(V(tall ? 2.7 * s : foot, top, at), V(s * half * .92, y, z), 1.23);
          }
        }
        box('paleGranite', 0, at, width + 4, 9, y - 6, y);
        if (!tall) box('tvWhite', 0, at, width + 2, 6, 76, 82);
      }
    } else if (key === 'yangsigang') {
      box('ochre', 0, 0, width, b - a, y - 13, y - 9);
      for (const s of sides) {
        const x = s * 17;
        for (const k of sides) {
          box('ochre', x, k * 850, 9, 13, 0, h);
          members('ochre', x, [k * 850, h - 4], [k * 1315, 36, 3.5]);
          box('granite', 0, k * 1315, 44, 36, 0, 44);
        }
        const cable = t => h - 4 - 160 * (1 - t * t);
        const curve = [];
        for (let i = -8; i <= 8; i++) {
          const t = i / 8;
          curve.push([850 * t, cable(t), 3.5]);
          if (i > -8 && i < 8) members('ochre', x, [850 * t, cable(t)], [850 * t, y, 1.82]);
        }
        members('ochre', x, ...curve);
        for (const u of [134, 209]) box('ochre', 0, s * 850, 35, 10, u - 4, u + 4);
        piers([s * 965, s * 1098, s * 1222]);
      }
    } else if (key === 'zhiyinspan') {
      for (const side of sides) {
        piers([67.5, 151.45, 184.35, 217.25, 250.15, 281.62].map(u => u * side));
        for (const s of sides) {
          const haunch = new THREE.BoxGeometry(17.34, 4.68, 51.5);
          const p = haunch.attributes.position;
          for (let i = 0; i < p.count; i++) {
            if (s * p.getZ(i) > 0 && p.getY(i) < 0) p.setY(i, 2.28);
          }
          haunch.computeVertexNormals();
          part('tvWhite').geo(haunch, 0, y - 4.76, side * 67.5 + s * 25.75);
        }
      }
    } else if (key === 'changfeng') {
      for (const side of sides) {
        box('granite', 0, 125.5 * side, 34.8, 12, 0, 6);
        piers([183.7 * side]);
        const arch = [];
        for (let i = -10; i <= 10; i++) {
          const station = i * 12.55, height = 51 - 45 * (i / 10) ** 2;
          arch.push([station, height, 4.5]);
          if (Math.abs(i) <= 7) members('paleGranite', side * 14.49, [station, y], [station, height, .6]);
          if (side > 0 && Math.abs(i) <= 6 && !(i % 2)) box('archBlue', 0, station, 29, 1.7, height - .9, height + .9);
        }
        members('archBlue', side * 14.49, ...arch);
        for (const s of sides) members('archBlue', side * 14.49, [125.5 * s, 6], [151 * s, 15, 2.33], [186 * s, y - 2, 2.33]);
      }
    } else if (key === 'qingchuanbridge') {
      piers([-140, 140]);
      for (const s of sides) {
        const arch = [];
        for (let i = -8; i <= 8; i++) {
          const at = i * 17.5, top = y + 56 * (1 - (i / 8) ** 2);
          arch.push([at, top, 4.6]);
          if (i > -8 && i < 8) members('tvRed', s * 11, [at, y], [at, top, .73]);
          if (s > 0 && Math.abs(i) <= 4) box('tvRed', 0, at, 22, 1.6, top, top + 1.6);
        }
        members('tvRed', s * 11, ...arch);
      }
    } else {
      piers([-158, -128, -98, -43.685, 43.685, 98, 128, 158]);
      for (const s of sides) box('bridgeSteel', 0, s * 43.685, 25, 19, y - 6, y - 2);
    }
  }

  function buildAtlasSites() {
    const sites = new Map(), spans = [];
    const isExpo = key => key === 'whiec' || key === 'whicc';
    // Sample both platforms before placing the first one. A common level
    // keeps the adjoining aprons flush, including over the small hill inland.
    const terrain = new Map();
    let expoLevel = 0;
    for (const { key, x, z, at, yaw, scale } of atlasLayout) {
      if (riverSections[key] || ATLAS_MODELS[key].court || key === 'zhonghua' || key === 'zhiyinhao') continue;
      let low = Infinity, high = 0;
      const sample = (u, v) => {
        const east = at.x + (Math.cos(yaw) * u + Math.sin(yaw) * v) * scale;
        const south = at.z + (Math.cos(yaw) * v - Math.sin(yaw) * u) * scale;
        const y = plantingSurface(east, south) ?? 0;
        high = Math.max(high, y);
        low = Math.min(low, y);
      };
      for (let i = 0; i <= 8; i++) for (let j = 0; j <= 8; j++) {
        sample(THREE.MathUtils.lerp(...x, i / 8), THREE.MathUtils.lerp(...z, j / 8));
      }
      if (isExpo(key)) {
        for (const [u, v] of expoOutline(key)) sample(u, v);
        expoLevel = Math.max(expoLevel, high);
      }
      terrain.set(key, { low, high });
    }
    for (const site of atlasLayout) {
      const { key, x, z, height } = site;
      let { at, yaw, scale } = site;
      const court = ATLAS_MODELS[key].court;
      if (court) {
        // Replace the old miniature hall on its terrace. Use the same uniform
        // transform as the pagoda study, without decking over the entrance.
        at = hongshan.localToWorld(V(...court.slice(0, 3)));
        yaw = hongshan.rotation.y;
        scale = hongshan.scale.x * court[3];
      }
      const bridge = riverSections[key], base = new THREE.Group();
      const world = (u, v) => ({
        x: at.x + (Math.cos(yaw) * u + Math.sin(yaw) * v) * scale,
        z: at.z + (Math.cos(yaw) * v - Math.sin(yaw) * u) * scale
      });
      // Place even the back corners above the terrain, and continue the footing down
      // to the lowest sampled corner. The studio mesh itself stays in metres.
      let floor = 0;
      if (court) {
        floor = at.y;
        const support = new Acc();
        support.box(33.3, .24, 36.5, 0, -.11, 4.15);
        base.add(support.mesh(M.bankStone, false));
      } else if (key === 'zhiyinhao') {
        // The gangway meets the opening aft of the promenade rail. Keep it
        // separate from the portable study so the vessel can stand alone.
        floor = .021;
        const quay = new Acc(), x = -54.1, bank = world(x, 32.6);
        const end = (terrainTop(bank.x, bank.z) + .044 - floor) / scale;
        const start = 4.36, rise = end - start;
        const plank = new THREE.BoxGeometry(2.67, .31, Math.hypot(22.5, rise));
        plank.rotateX(-Math.atan2(rise, 22.5));
        quay.geo(plank, x, (end + start - .31) / 2, 21.35);
        quay.box(5.19, end + .3, 4.16, x, (end - .3) / 2 - .03, 33.61);
        for (const side of [-1, 1]) {
          const u = x + side * 1.23;
          quay.beam(V(u, start + 1.04, 10.1), V(u, end + 1.04, 32.6), .11);
          for (let i = 0; i <= 9; i++) {
            quay.box(.116, 1.14, .116, u, start + rise * i / 9 + .51, 10.1 + i * 2.5);
          }
        }
        base.add(quay.mesh(M.bankStone, false));
      } else if (key === 'zhonghua') {
        // Keep the vessel on the river. Only the short link beyond the gangway
        // climbs from its 0.886 m deck to the embankment.
        floor = .021;
        const landing = new Acc(), pier = world(-18, 62);
        const bank = (terrainTop(pier.x, pier.z) + .048 - floor) / scale;
        const ramp = new THREE.BoxGeometry(7.31, .51, Math.hypot(12.21, bank - .886));
        ramp.rotateX(Math.atan2(.886 - bank, 12.21));
        landing.geo(ramp, -18, (bank + .886) / 2 - .247, 51.96);
        landing.box(9.65, bank + .62, 8.41, -18, (bank - .62) / 2, 62);
        for (const s of [-1, 1]) landing.box(.54, 1.48, .54, -18 + s * 3.04, .032, 45.66);
        base.add(landing.mesh(M.bankStone, false));
      } else if (!bridge) {
        const { low, high } = terrain.get(key);
        floor = (isExpo(key) ? expoLevel : high) + .055;
        const support = new Acc();
        const rise = (floor - low + .16) / scale;
        const cx = (x[0] + x[1]) / 2, cz = (z[0] + z[1]) / 2;
        const width = x[1] - x[0] + .46, depth = z[1] - z[0] + .46;
        if (isExpo(key)) buildExpoFooting(key, support, rise);
        else if (key === 'chugate') buildChuFooting(support, rise);
        else if (key === 'wpu') buildWpuFooting(support, rise);
        else if (key === 'opticsvalley' || key === 'whsports') {
          support.place(new THREE.CylinderGeometry(.5, .5, 1, 64), cx, -rise / 2, cz, width, rise, depth);
        } else support.box(width, rise, depth, cx, -rise / 2, cz);
        base.add(support.mesh(M.bankStone, false));
      } else {
        // The model ends at the last span. Continue a short sloping approach to land on each bank.
        const [a, b, width, top] = bridge;
        const approaches = new Acc(), supports = new Acc(), ends = [];
        const carriageways = key === 'yuehu' ? [[-14.72, 23.5], [14.72, 23.5]] : [[0, width]];
        for (const edge of [a, b]) {
          const run = Math.max(64, top * 4.6), v = edge + Math.sign(edge) * run;
          for (const [offset, deckWidth] of carriageways) {
            const end = world(offset, v);
            const bottom = (terrainTop(end.x, end.z) + .035) / scale;
            const slab = new THREE.BoxGeometry(deckWidth, 1.65, Math.hypot(run, top - bottom));
            slab.rotateX(Math.atan2((top - bottom) * Math.sign(edge), run));
            approaches.geo(slab, offset, (top + bottom) / 2 - .81, (v + edge) / 2);
            for (const f of [.01, .34, .67]) {
              const y = THREE.MathUtils.lerp(top, bottom, f) - 1;
              supports.box(deckWidth * .62, y, 4, offset, y / 2, THREE.MathUtils.lerp(edge, v, f));
            }
          }
          ends.push(world(0, v));
        }
        spans.push(ends);
        base.add(approaches.mesh(M.bankStone, false), supports.mesh(M.bankStone, false));
      }
      base.userData.modelKey = key;
      base.userData.atlasSite = true;
      for (const mesh of base.children) mesh.userData.materialKey = 'BankStone';
      const overview = atlasMassing(site);
      base.add(overview);
      place(base, at, scale, yaw, ATLAS_SITES[key].title, key, floor + .3);
      base.updateMatrixWorld(true);
      const bounds = new THREE.Box3(), slices = [];
      // A single axis-aligned box over a diagonal bridge would include large areas of both banks.
      const count = bridge ? 24 : 4;
      for (let i = 0; i < count; i++) {
        const box = new THREE.Box3(V(x[0], 0, THREE.MathUtils.lerp(...z, i / count)),
          V(x[1], height, THREE.MathUtils.lerp(...z, (i + 1) / count))).applyMatrix4(base.matrixWorld);
        slices.push(box);
        bounds.union(box);
      }
      const [east, north, up] = ATLAS_MODELS[key].direction;
      const eye = V(east, Math.max(bridge ? .24 : .40, up), -north).applyQuaternion(base.quaternion);
      // Include the lower landing and switchback stairs on the north side of the campus.
      if (key === 'whuadmin') {
        const stairs = new THREE.Box3(V(-24, -3, z[1]), V(24, 1, z[1] + 16)).applyMatrix4(base.matrixWorld);
        slices.push(stairs);
        bounds.union(stairs);
      }
      const target = bounds.getCenter(V());
      const angle = ATLAS_SITES[key].camera;
      const pos = angle ? V().copy(orbit(target, target.y, 60, ...angle).pos)
        : target.clone().addScaledVector(eye.normalize(), 60);
      const radius = bounds.getSize(V()).length() * .5;
      sites.set(key, { key, base, overview, view: { target, pos }, radius, bounds, slices, detail: null, pending: null });
    }

    buildGudeGrounds(sites.get('gude'));
    buildStationGrounds(sites.get('wuhanstation'));
    buildCampusGrounds(sites);
    buildChuGrounds(sites);
    buildTransitGrounds(sites);
    buildHankouGrounds(sites);
    buildExpoGrounds(sites);
    buildEastlakeGrounds(sites);

    // Keep at most the selected model and the nearest visible neighbour in memory.
    // Release mesh buffers when leaving a district. Materials belong to the map.
    let wanted = new Set();
    function release(site) {
      if (!site.detail) return;
      site.base.remove(site.detail);
      site.detail.traverse(child => {
        if (child.isMesh) child.geometry.dispose();
        if (child.isInstancedMesh) child.dispose();
      });
      site.detail = null;
      site.base.add(site.overview);
    }
    function load(site) {
      if (site.detail) return;
      if (!site.pending) site.pending = unpackArchitecture(ATLAS_MODELS[site.key]).then(models => {
        if (!wanted.has(site)) return;
        const parts = models[site.key];
        // Downsample the 95 horizontal sunshades per face only in the ink map.
        // In the full-height composition their outlines otherwise fuse to solid black.
        if (site.key === 'greenland') {
          for (const part of parts) {
            if (part.material === 'bridgeSteel' && part.transforms?.length > 12 * 100) {
              part.transforms = part.transforms.filter((_, i) => Math.floor(i / 12) % 4 === 0);
            }
          }
        }
        site.detail = builtLandmark(site.key, parts);
        if (site.createGrounds) site.detail.add(site.createGrounds());
        site.base.remove(site.overview);
        site.base.add(site.detail);
        site.base.updateMatrixWorld(true);
        sceneDirty = true;
      }).catch(error => {
        console.error('Atlas model failed', site.key, error);
        app.fail('建筑模型未能载入，请重新加载。');
      }).finally(() => { site.pending = null; });
      return site.pending;
    }
    function focus(key, neighbour) {
      const next = new Set();
      if (sites.has(key)) next.add(sites.get(key));
      // The two halves share an apron, and each appears in the other's foreground.
      if (isExpo(key)) next.add(sites.get(key === 'whiec' ? 'whicc' : 'whiec'));
      else if (neighbour) next.add(neighbour);
      for (const entry of wanted) if (!next.has(entry)) release(entry);
      wanted = next;
      for (const entry of next) load(entry);
      return sites.get(key)?.pending;
    }
    function approach(key, target, distance) {
      let nearest, score = 1;
      for (const site of sites.values()) {
        if (site.key === key) continue;
        // Measure from the facade, not the centre of a long street or bridge.
        const range = site.bounds.distanceToPoint(target);
        const proximity = (Math.min(site.radius, 18) + 7) / Math.max(.12 * distance, range);
        if (proximity > score) { nearest = site; score = proximity; }
      }
      focus(key, nearest);
    }
    app.cleanups.push(() => focus(null));
    // 离线全城工程收齐所有校园，和导出时镜头正在看哪一处无关。
    function campusGrounds() {
      const grounds = [];
      for (const { base, createGrounds } of sites.values()) {
        if (!createGrounds) continue;
        const group = createGrounds();
        group.applyMatrix4(base.matrixWorld);
        group.updateMatrixWorld(true);
        grounds.push(group);
      }
      return grounds;
    }
    return { sites, spans, focus, approach, campusGrounds };
  }
