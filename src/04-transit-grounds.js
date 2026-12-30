  // 站场只出现在全城沙盘。站房正门朝 +Z，股道沿 X 轴，位置和站台宽度均为局部米制。
  function buildTransitGrounds(sites) {
    const sides = [-1, 1], plane = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
    const circle = new THREE.CircleGeometry(1, 10).rotateX(-Math.PI / 2);
    const crown = new THREE.IcosahedronGeometry(1);
    const trunk = new THREE.CylinderGeometry(.28, .39, 1, 3, 1, true);
    const materials = {
      Path: M.bankPath, BankStone: M.bankStone, ink: M.roof, tvWhite: M.pale,
      deck: inkMat(.09, false, ['#606761', '#aaa699']),
      tvSteel: inkMat(.06, false, ['#606968', '#a6b0ac']),
      tvGlass: inkMat(.08, false, ['#455760', '#859b9e']),
      blueTile: inkMat(.14, false, ['#415562', '#88a0a3']),
      paleGranite: inkMat(.33, false, ['#949389', '#deddd0']),
      BankGrass: M.bankGrass,
      pineNeedles: inkMat(-.04, false, ['#395044', '#8c9e78']),
      redPantile: inkMat(.16, false, ['#924936', '#cc9267'])
    };

    function station(key, name, draw) {
      const base = sites.get(key).base, group = new THREE.Group(), layers = new Map();
      group.name = name;
      group.userData.atlasGround = 'transit';
      function layer(key) {
        if (!layers.has(key)) layers.set(key, new Acc());
        return layers.get(key);
      }
      draw(layer);
      for (const [materialKey, part] of layers) {
        const mesh = part.mesh(materials[materialKey]);
        mesh.userData.materialKey = materialKey;
        group.add(mesh);
      }
      group.position.copy(base.position);
      group.quaternion.copy(base.quaternion);
      group.scale.copy(base.scale);
      scene.add(group);
    }

    function pad(part, points, y, depth = 2.1) {
      const plan = new THREE.Shape(points.map(([x, z]) => new THREE.Vector2(x, -z)));
      const slab = new THREE.ExtrudeGeometry(plan, { depth, bevelEnabled: false });
      part.geo(slab.rotateX(-Math.PI / 2), 0, y - depth, 0);
    }

    function strip(part, path, width, y, offset = 0) {
      const g = new THREE.PlaneGeometry(1, 1, 1, path.length - 1);
      for (let i = 0; i < path.length; i++) {
        const [x, z, rise = 0, span = width] = path[i];
        const [a, b] = path[Math.max(0, i - 1)], [c, d] = path[Math.min(i + 1, path.length - 1)];
        for (let j = 0; j < 2; j++) {
          const k = (offset + (j - .5) * span) / Math.hypot(c - a, d - b);
          g.attributes.position.setXYZ(i * 2 + j, x + k * (d - b), y + rise, z - k * (c - a));
        }
      }
      g.computeVertexNormals();
      part.geo(g, 0, 0, 0);
    }

    // 沿横断面铺设拱顶。薄檐两端下折，跨线大厅在北面以同一弧线收口。
    function canopy(part, start, end, profile, hall = false) {
      const xyz = [], faces = [];
      for (const [d, y] of profile) {
        const k = xyz.length / 3;
        for (const h of [y, hall ? 19.7 : y - .86]) {
          for (const x of [start, end]) xyz.push(...(hall ? [-1.209 - d, h, -x] : [x, h, -d]));
        }
        if (k) {
          for (const [a, b] of [[0, 1], [1, 3], [3, 2], [2, 0]]) {
            faces.push(k - 4 + a, k - 4 + b, k + b, k - 4 + a, k + b, k + a);
          }
        }
      }
      const k = xyz.length / 3 - 4;
      faces.push(0, 2, 3, 0, 3, 1, k, k + 1, k + 3, k, k + 3, k + 2);
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(xyz, 3));
      g.setIndex(faces);
      g.computeVertexNormals();
      part.geo(g, 0, 0, 0);
    }

    function trees(layer, x, z, dx, dz, count) {
      const t = (count - 1) / 2;
      layer('BankGrass').place(circle, x + dx * t, .194, z + dz * t,
        Math.hypot(dx, dz) * t + 6.7, 1, 5.29, -Math.atan2(dz, dx));
      for (let i = 0; i < count; i++) {
        const h = 8.87 + 1.54 * Math.sin(i * 2.86 + z);
        const u = x + dx * i + .74 * Math.sin(i * 1.59), v = z + dz * i + 1.06 * Math.cos(x + i);
        layer('ink').place(trunk, u, h * .28, v, 1, h * .57, 1);
        layer('pineNeedles').place(crown, u, h * .726, v, h * .477, h * .399, h * .426, u);
      }
    }

    function tracks(layer, left, right, near, far, rail, platforms, lines) {
      const ballast = layer('tvSteel'), island = layer('BankStone'), paving = layer('Path');
      const center = (near + far) * .5, half = center - near;
      // 站台以外，股道顺道砟边缘向站场中部收束，两端的边坡以斜角收进树带。
      pad(ballast, [[left - 87, -center], [left - 41, -near - 5], [left, -near], [right, -near],
        [right + 41, -near - 5], [right + 87, -center], [right + 41, -far + 5], [right, -far],
        [left, -far], [left - 41, -far + 5]], rail - .19, rail + 2);
      for (const s of sides) {
        const x = s < 0 ? left : right;
        for (const q of sides) {
          layer('BankGrass').place(circle, x + s * 37, .082, -center + q * half * .83,
            half * .72, 1, 20.9, s * q * Math.atan2(half, 46));
        }
      }
      for (const [z, width] of platforms) {
        island.box(right - left, 1.47, width, (left + right) / 2, rail + .529, -z);
        paving.place(plane, (left + right) / 2, rail + 1.338, -z, right - left, 1, width - 1.41);
      }
      for (const z of lines) {
        const tip = z + (center - z) * .128;
        const tail = 79 - 42 * Math.abs(center - z) / half;
        const path = [[left - tail, -tip], [left, -z], [right, -z], [right + tail, -tip]];
        strip(layer('deck'), path, 3.39, rail - .093);
        for (const s of sides) strip(layer('ink'), path, .328, rail, s * .718);
      }
    }

    station('wuchangstation', '武昌站 · 西广场与京广站场', layer => {
      const stone = layer('BankStone'), road = layer('deck'), paving = layer('Path');
      const edge = layer('paleGranite'), glass = layer('tvGlass');
      // 首站台与进站层同高，票厅背面 21 米通廊继续跨过其余四座岛式站台。
      tracks(layer, -284, 265, 30, 155.5, 2.957,
        [[43, 24.3], [69.65, 8.21], [102.28, 9.23], [121.47, 8.14], [139.96, 7.19]],
        [57.6, 63.47, 76.04, 81.07, 85.57, 90.12, 95.71, 108.91, 115.47, 127.61, 134.36, 145.74]);
      glass.box(20.54, 6.32, 108.2, 0, 16.42, -92.19);
      for (const y of [12.96, 19.7]) edge.box(21.12, .78, 108.24, 0, y, -92.19);
      for (const z of [69.65, 102.28, 121.47, 139.96]) {
        stone.box(19.2, 8.54, 4.92, 0, 8.47, -z);
      }

      // 无站台柱雨棚实长 486 米，宽 123 米。横向双波，纵向天窗。
      const wave = d => 22.73 - 1.74 * Math.cos((d - 31.3) * Math.PI * 4 / 123 + .77);
      const roof = Array.from({ length: 17 }, (_, j) => {
        const d = 31.3 + j * 123 / 16;
        return [d, wave(d)];
      });
      canopy(layer('tvSteel'), -248, 238, roof);
      for (const j of [0, 7, 15]) {
        glass.place(plane, -5, roof[j][1] + .23, -roof[j][0], 486, 1, j ? 1.65 : 1.07);
      }
      for (const x of [-239, -119, 112, 229]) {
        for (const z of [32.3, 112.14, 152]) {
          stone.box(1.36, 15.73, 1.38, x, 10.6, -z);
          for (const s of sides) edge.beam(V(x, 18.27, -z), V(x + s * 5.2, wave(z) - .382, -z), 1.09);
        }
      }
      for (let x = -235; x < 236; x += 21.94) {
        for (const j of [3, 11]) {
          const band = roof.slice(j - 1, j + 2).map(([d, y]) => [x, -d, y]);
          strip(edge, band, 18.92, .21);
        }
      }
      for (const x of [-215, -105, 92, 201]) {
        strip(stone, roof.map(([d, y]) => [x, -d, y]), 1.28, .244);
      }

      // 站房匝道出口 x=±114.73。保留两侧树带，中央留出正对站厅大阶梯的通道。
      pad(paving, [[-155, -31], [-122.84, -31], [-122.84, 86.72], [122.84, 86.72],
        [122.84, -31], [155, -31], [155, 137], [177, 141], [177, 156], [140, 167],
        [-139, 176], [-177, 181], [-177, 165], [-155, 159]], .048);
      for (const s of sides) {
        const path = [[114.73, 85.77], [114.73, 108], [115, 129], [121, s < 0 ? 146 : 142],
          [136, s < 0 ? 160 : 149], [153, s < 0 ? 168 : 151]].map(([x, z]) => [s * x, z]);
        strip(stone, path, 12.59, .115);
        strip(road, path, 10.27, .192);
        strip(edge, path, .235, .234);
        strip(road, [[s * 140, -22], [s * 139, 106], [s * 131, 130], [s * 124, 138]], 8.15, .174);
        for (const x of [28.6, 63.1, 97.6]) stone.place(plane, s * x, .111, 120, 1.92, 1, 62);
        for (const z of [95.4, 114.2, 136]) stone.place(plane, s * 57.8, .118, z, 90.6, 1, 1.37);
        for (const z of [100, 130]) trees(layer, s * 37, z, 11.65 * s, .37, 6);
        trees(layer, s * 146.3, 61, .22, 13.02, 5);
      }
      strip(road, [[-176, 173, 0, 1.06], [-156, 169, 0, 9.51], [-126, 164], [-59, 160],
        [68, 158], [122, 155], [156, 150, 0, 9.17], [176, 148, 0, 1.31]], 12.54, .222);
      for (const s of sides) {
        layer('BankGrass').place(circle, 156 * s, .095, s > 0 ? 144 : 159, 21.09, 1, 13.74, .48);
      }
      for (let i = 0; i < 8; i++) stone.place(plane, 0, .138, 89.42 + i * 8.38, 26.75, 1, .889);
    });

    station('hankoustation', '汉口站 · 南广场与跨线候车厅', layer => {
      const stone = layer('BankStone'), road = layer('deck'), paving = layer('Path');
      const edge = layer('paleGranite'), glass = layer('tvGlass');
      tracks(layer, -302, 236, 55.48, 290, .33,
        [[68.52, 26.74], [97.49, 10.01], [124.23, 11.43], [145.51, 11.75], [167.71, 11.61],
         [187.96, 9.75], [213.34, 11.86], [235.52, 11.39], [256.21, 12.15], [281.68, 15.51]],
        [84.74, 90.52, 107.06, 112.41, 116.36, 131.5, 137.06, 153.15, 159.56, 175.5,
         181.3, 194.7, 199.61, 204.97, 221.54, 227.82, 243.39, 247.15, 264.73, 271.09]);

      // 武孝场并入后，两侧各五道浅拱。中间蓝色筒顶接南站房后厅的拱脚与拱顶。
      const breaks = [55.48, 108.73, 156.4, 204.36, 246, 286.62];
      for (let i = 0; i < 5; i++) {
        const arc = Array.from({ length: 7 }, (_, j) => [THREE.MathUtils.lerp(breaks[i], breaks[i+1], j / 6),
          11.76 + 4.29 * (1 - (j / 3 - 1) ** 2)]);
        for (const [a, b] of [[-296.75, -46.8], [44.4, i < 3 ? 233.04 : 213.36]]) {
          canopy(edge, a, b, arc);
          // 排水沟顺股道延伸。深浅各一条沿拱肩，在俯视角下保留分跨。
          glass.place(plane, (a + b) * .5, arc[0][1] + .437, -arc[0][0] - .74, b - a, 1, 1.43);
          strip(layer('tvSteel'), arc.slice(1, 3).map(([d, y]) => [(a + b) * .5, -d, y]), b - a, .136);
          strip(layer('tvWhite'), arc.slice(3, 5).map(([d, y]) => [(a + b) * .5, -d, y]), b - a, .122);
          for (const t of [.23, .76]) {
            strip(stone, arc.map(([d, y]) => [THREE.MathUtils.lerp(a, b, t), -d, y]), 2.81, .246);
          }
        }
      }
      for (const x of [-285, -157, 130, 203]) {
        for (const z of [56.4, 109.51, 156.4, 202.3, 245.37, 286.42]) {
          stone.box(1.18, 11.54, 1.15, x, 6.03, -z);
        }
      }
      const hall = Array.from({ length: 13 }, (_, i) =>
        [45.682 * (i / 6 - 1), 19.989 + 8.8 * (1 - (i / 6 - 1) ** 2)]);
      canopy(layer('blueTile'), 55.23, 320.96, hall, true);
      glass.box(90.36, 10.12, 264.62, -1.209, 14.75, -187.57);
      stone.box(91.22, 1.11, 264.68, -1.209, 9.38, -187.57);
      edge.box(9.11, .427, 180, -1.209, 28.85, -178.46);
      for (const z of [123, 181, 239]) edge.box(22.6, .277, 3.11, -1.209, 28.82, -z);
      for (const z of [68, 124, 168, 213, 256, 281]) {
        for (const s of sides) stone.box(2.19, 8.8, 3.04, s * 37, 4.68, -z);
      }
      // 北端横向玻璃面与两座小钟亭只保留轮廓，南站房仍是视角中心。
      pad(stone, [[-96, -287], [92, -287], [92, -325], [-96, -325]], .056);
      edge.box(81.82, 19.74, 24.22, -1.209, 9.87, -308.6);
      const arch = new THREE.Shape();
      arch.moveTo(-10.16, 0);
      arch.lineTo(10.16, 0);
      arch.lineTo(10.16, 4.1);
      arch.absellipse(0, 4.1, 10.16, 6.23, 0, Math.PI, false);
      for (const x of [-22, 0, 22]) {
        glass.geo(new THREE.ShapeGeometry(arch, 4).rotateY(Math.PI), x - 1.209, 7.82, -320.77);
      }
      for (const s of sides) {
        edge.box(54, 16.71, 28.41, s * 64 - 1.2, 8.36, -302);
        glass.box(51.39, 5.12, .48, s * 64 - 1.2, 11.04, -316.36);
        const x = s * 39.11 - 1.2;
        edge.box(9.6, 30.6, 13.19, x, 15.34, -314.34);
        stone.box(10.84, .61, 14.08, x, 30.79, -314.34);
        for (const sign of sides) {
          layer('ink').geo(new THREE.CircleGeometry(2.82, 10).rotateY(sign < 0 ? Math.PI : 0),
            x, 26.57, -314.34 + sign * 6.65);
        }
        const cap = layer('redPantile');
        cap.geo(new THREE.CylinderGeometry(3.86, 4.89, 3.54, 8), x, 32.82, -314.34);
        cap.geo(new THREE.CylinderGeometry(.81, 3.86, 2.59, 8, 1, true), x, 35.88, -314.34);
      }

      // 南广场浅石方格，东西两侧接送环线留出中央行人轴线。
      pad(paving, [[-154, -55.7], [-94.7, -55.7], [-94.7, 55.94], [94.7, 55.94],
        [94.7, -55.7], [152, -55.7], [166, 88], [166, 211], [27, 211], [18, 220],
        [-18, 220], [-26, 211], [-167, 211], [-167, 85]], .037);
      for (let x = -90; x <= 90; x += 15) stone.place(plane, x, .112, 91.71, .73, 1, 71.45);
      for (let j = 0; j < 5; j++) stone.place(plane, 0, .131, 64.81 + 13.81 * j, 189.98, 1, .715);
      for (const s of sides) {
        const path = [[137, 202], [138, 116], [134, 94], [124, 86], [111, 86], [103, 93],
          [100, 114], [100, 175], [104, 188], [110, 200]].map(([x, z]) => [x * s, z]);
        strip(road, path, 9.26, .225);
        strip(edge, path, .283, .294);
        trees(layer, 119 * s, 108, .22, 12.52, 7);
        trees(layer, s * 86.1, 86, 0, 9.42, 4);
        trees(layer, s * 74.6, 138, 0, 12.3, 4);
        for (let i = 0; i < 5; i++) {
          layer('BankGrass').place(plane, s * (20.3 + 13.25 * i), .22, 115, 7.87, 1, 2.94);
        }
        stone.place(trunk, 43.7 * s, 11.19, 89, 1, 22.2, 1);
        edge.cyl(3.9, .726, 43.7 * s, 22.48, 89);
        road.place(plane, 36.7 * s, .217, 151.76, 51.08, 1, 42.26);
        for (let i = 0; i < 9; i++) {
          stone.place(plane, s * (16 + 5.12 * i), .291, 152, .34, 1, 26);
        }
      }
      strip(road, [[-165, 197, 0, 1.15], [-142, 202], [140, 202], [165, 195, 0, 1.15]], 13.74, .253);
      for (const s of sides) layer('BankGrass').place(circle, s * 156, .137, 191, 16.5, 1, 17.73);
      road.place(circle, 0, .303, 200, 17.14, 1, 17.14);
      layer('BankGrass').place(circle, 0, .415, 200, 9.9, 1, 9.9);
    });
  }
