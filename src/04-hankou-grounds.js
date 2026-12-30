  // 汉口场地沿各自建筑本地坐标布置，+Z 指向正门。按照片和地块轮廓估算树位、
  // 栅栏与铺地，路口收边适应沙盘中已经缩放过的街巷，不影响展厅模型。
  function buildHankouGrounds(sites) {
    const sides = [-1, 1];
    const path = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
    const bar = new THREE.CylinderGeometry(1, 1, 1, 3, 1, true);
    const crown = new THREE.IcosahedronGeometry(1);
    const branch = new THREE.OctahedronGeometry(1).rotateZ(.307).rotateX(.412);
    crown.setAttribute('normal', crown.attributes.position.clone());
    const foliage = new THREE.MeshBasicMaterial({
      map: laneFoliage, transparent: true, depthWrite: false, alphaTest: .065,
      color: 0xaebcb2, fog: true, side: THREE.DoubleSide
    });

    function precinct(key, name, draw) {
      const base = sites.get(key).base, group = new THREE.Group(), layers = new Map();
      const leaves = [], uv = [], faces = [];
      group.name = name;
      group.userData.atlasGround = 'hankou';
      const layer = material => {
        if (!layers.has(material)) layers.set(material, new Acc());
        return layers.get(material);
      };
      // 供斜铺地和折角使用。只在基台外补侧壁，同一顶面只铺一次。
      function pave(material, outline, y, bottom, voids = []) {
        const top = typeof y === 'function' ? y : () => y;
        const rings = [outline, ...voids].map((path, index) => {
          const ring = path.map(([x, z]) => new THREE.Vector2(x, z));
          return THREE.ShapeUtils.isClockWise(ring) === (index > 0) ? ring : ring.reverse();
        });
        const triangles = THREE.ShapeUtils.triangulateShape(rings[0], rings.slice(1));
        const indices = triangles.flatMap(([i, j, k]) => [i, k, j]);
        const points = rings.flat().map(p => V(p.x, top(p.x, p.y), p.y));
        if (bottom !== undefined) {
          const n = points.length;
          for (const ring of rings) {
            const start = points.length - n;
            for (let k = 0; k < ring.length; k++) {
              const i = start + k, j = start + (k + 1) % ring.length;
              points.push(V(ring[k].x, bottom, ring[k].y));
              indices.push(i + n, i, j, i + n, j, j + n);
            }
          }
        }
        const geo = new THREE.BufferGeometry().setFromPoints(points).setIndex(indices).toNonIndexed();
        geo.computeVertexNormals();
        layer(material).geo(geo, 0, 0, 0);
      }
      function line(material, a, b, width, y) {
        const [x, z] = a, dx = b[0] - x, dz = b[1] - z;
        layer(material).place(path, x + dx / 2, y, z + dz / 2,
          Math.hypot(dx, dz), 1, width, Math.atan2(-dz, dx));
      }
      function pier(x, y, z, height, width, material = 'paleGranite') {
        const stone = layer(material);
        stone.box(width, height, width, x, y + height / 2, z);
        stone.box(width * 1.27, .18, width * 1.27, x, y + height, z);
        stone.box(width * 1.13, .37, width * 1.13, x, y + .155, z);
      }
      function fence([x, z], [u, v], floor, h, spacing, low = .47) {
        const iron = layer('ink'), length = Math.hypot(x - u, z - v);
        const n = Math.round(length / spacing);
        for (const y of [low + .14, h - .19]) {
          iron.beam(V(x, y + floor, z), V(u, y + floor, v), .084);
        }
        for (let j = 0; j <= n; j++) {
          const k = j / n, r = j % 4 === 0 ? .076 : .046;
          iron.place(bar, x + (u - x) * k, floor + (h + low) / 2, z + (v - z) * k,
            r, h - low, r);
        }
      }
      function tree(x, y, z, h) {
        const wood = layer('timber'), dark = layer('pineNeedles');
        const trunk = h * .56;
        wood.box(h * .041, trunk, h * .043, x, y + trunk / 2, z);
        for (const s of sides) {
          const t = x + z, r = s * h * .139;
          const tip = V(x + r * Math.cos(t), y + (.603 + s * .057) * h, z + r * Math.sin(t));
          wood.beam(V(x, y + h * .375, z), tip, h * .025);
          dark.place(crown, tip.x, tip.y + h * .064, tip.z, h * .171, h * .16, h * .159, t);
        }
        addLeaves(x, y, z, h, 15);
      }
      function addLeaves(x, y, z, h, count) {
        for (let j = 0; j < count; j++) {
          const t = j / count, a = j * 2.4 + x + z, dx = Math.cos(a), dz = Math.sin(a);
          const reach = h * (.41 - .11 * t) * (.91 + .17 * Math.cos(j));
          const low = y + (.497 + t * .263) * h, spread = .379 * Math.sin(j * 1.3) * reach;
          const start = leaves.length / 3;
          for (const [u, v] of [[0, 0], [1, 0], [1, 1], [0, 1]]) {
            leaves.push(x + dx * reach * u - dz * spread * v, low + h * .342 * v - u * reach * .22,
              z + dz * reach * u + dx * spread * v);
            uv.push(u, v);
          }
          faces.push(start, start + 1, start + 2, start, start + 2, start + 3);
        }
      }
      // 行列树用两簇错层的枝叶，保留树冠透光的间隙。
      function sapling(x, y, z, h) {
        layer('timber').place(bar, x, y + h * .312, z, h * .024, h * .624, h * .024);
        const t = x * 1.13 + z * .861;
        for (const s of sides) {
          const reach = s * h * .101;
          layer(s < 0 ? 'pineNeedles' : 'glaze').place(branch, x + reach * Math.cos(t),
            y + h * (.648 + s * .047), z + reach * Math.sin(t),
            h * (.236 + s * .033), h * (.204 + s * .026), h * .233, t + .71 * s);
        }
        addLeaves(x, y, z, h, 4);
      }
      function lawn(outline, y = .153) {
        const [a, b] = outline.reduce(([u, v], [x, z]) => [u + x, v + z], [0, 0]);
        const cx = a / outline.length, cz = b / outline.length;
        pave('paleGranite', outline, y - .08, -.446);
        pave('BankGrass', outline.map(([x, z]) => [x + (cx - x) * .053, z + (cz - z) * .053]), y);
      }
      function ground(x, z) {
        const p = V(x, 0, z).applyMatrix4(base.matrixWorld);
        return ((plantingSurface(p.x, p.z) ?? LAND_Y) - base.position.y) / base.scale.y;
      }
      // 长树带只用一簇叶面和有透光间隙的枝叶，避免远景变成不透光的墙。
      function rowTree(x, z, h) {
        const y = ground(x, z) + .017, t = x * .711 - z * .29;
        layer('timber').place(bar, x, y + h * .326, z, h * .024, h * .657, h * .024);
        layer('pineNeedles').place(branch, x, y + h * .697, z,
          h * .303, h * .249, h * .327, t);
        addLeaves(x, y, z, h, 4);
      }
      // 顺着现场道路、湖岸折线贴地，沙盘缩放使街沿和实地轮廓会略有差别。
      function verge(material, sections, lift = .094) {
        for (let i = 1; i < sections.length; i++) {
          const [a, b] = sections[i - 1], [c, d] = sections[i];
          pave(material, [a, b, d, c], (x, z) => ground(x, z) + lift);
        }
      }
      draw({ layer, pave, line, pier, fence, tree, ground, lawn, sapling, rowTree, verge });
      for (const [material, geometry] of layers) {
        const mesh = geometry.mesh(material === 'BankGrass' ? M.bankGrass : architectureMaterials[material], false);
        const p = mesh.geometry.attributes.position, sky = new Uint8Array(p.count);
        for (let i = 0; i < p.count; i++) sky[i] = Math.min(255, 207 + 9 * Math.max(0, p.getY(i)));
        mesh.geometry.setAttribute('skyVisibility', new THREE.BufferAttribute(sky, 1, true));
        mesh.userData.materialKey = material;
        group.add(mesh);
      }
      const canopy = new THREE.BufferGeometry();
      canopy.setAttribute('position', new THREE.Float32BufferAttribute(leaves, 3));
      canopy.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      canopy.setIndex(faces);
      canopy.computeVertexNormals();
      const sprigs = new THREE.Mesh(canopy, foliage);
      sprigs.userData.materialKey = 'PaperFoliage';
      group.add(sprigs);
      group.position.copy(base.position);
      group.quaternion.copy(base.quaternion);
      group.scale.copy(base.scale);
      scene.add(group);
    }

    function orthodox({ layer, pave, line, pier, fence, tree }) {
      // 鄱阳街 48 号。OSM 1031631412 标示的入口铺地宽约 14 米，院门退至台阶前约 15.5 米。
      const floor = .094, wall = layer('paleGranite'), hedge = layer('glaze');
      pave('paleGranite', [[-6.13, 13.72], [7.59, 13.72], [7.59, 29.29], [-6.13, 29.29]], floor, -.51);
      pave('granite', [[-7.31, -10.18], [7.32, -10.18], [7.32, 13.74], [7.59, 13.74],
        [7.59, 29.29], [14.86, 25.96], [14.27, -14.56], [-9.73, -14.56],
        [-10.016, 16.06], [-6.13, 29.29], [-6.13, 13.74], [-7.31, 13.74]], .047, -.55);
      // 鄱阳街的巷道相对门墙转了约 17 度，斜铺外缘紧贴既有路肩。
      pave('paleGranite', [[-6.13, 29.29], [7.59, 29.29], [7.59, 29.393], [-6.13, 33.55]],
        (_, z) => floor + Math.min((z - 29.29) * .058, .099), -.281);
      pave('granite', [[-10.016, 16.06], [-6.13, 29.29], [-6.13, 33.55],
        [-9.89, 33.348], [-12.789, 30.299], [-13.57, 29.259], [-14.901, 16.253]],
        (_, z) => .095 + (z - 16) * .0048, -.417);
      pave('BankGrass', [[-12.816, 17.731], [-10.944, 17.55], [-7.734, 28.641],
        [-9.182, 30.944], [-11.766, 28.723]], .216);
      for (let j = 0; j < 8; j++) line('granite', [-6.1, 14.59 + 1.87 * j], [7.55, 14.59 + 1.87 * j], .071, .113);
      for (const s of sides) {
        line('granite', [s * 3.13, 13.74], [s * 3.13, 29.235], .136, .119);
        pier(s * 2.659, floor, 28.979, 2.947, .719);
        layer('bronze').box(.394, .251, .071, s * 2.659, 2.4, 29.367);
        // 门扇向院内收，保留从街口到入口的视线。
        fence([s * 2.298, 29.002], [s * 2.268, 26.883], floor, 2.438, .213, .037);
        const end = s < 0 ? -6.086 : 7.539, start = s * 2.91;
        wall.box(Math.abs(end - start), .664, .394, (end + start) / 2, .409, 28.988);
        fence([start, 28.988], [end, 28.988], floor, 2.24, .344, .622);
        const x = s * 5.28;
        pave('BankGrass', [[x - .974, 14.702], [x + .973, 14.702],
          [x + .792, 24.662], [x - .821, 24.662]], .158);
        hedge.box(1.17, .482, 7.084, x, .367, 20.51);
        for (const z of [15.93, 20.19, 23.06]) hedge.place(crown, x, .503, z, .83, .441, 1.746, .168);
      }
      pave('BankGrass', [[7.73, -9.461], [12.536, -10.536], [12.87, 10.771],
        [9.217, 5.631], [7.736, 4.778]], .126);
      pave('BankGrass', [[7.82, 14.39], [13.554, 14.39], [13.67, 24.288], [7.82, 26.835]], .128);
      tree(-10.491, .195, 25.282, 4.528);
      tree(-5.288, .147, 15.422, 5.273);
      tree(10.278, .122, 19.73, 6.452);
      tree(10.608, .109, -3.834, 6.962);
    }

    function catholic({ layer, pave, pier, fence, tree }) {
      // 上海路的支路斜入堂前，近街一侧依 OSM 1031085746 的折角收窄。
      const level = z => .064 - (z - 25.191) * .0237;
      pave('paleGranite', [[-13.137, 25.19], [15.73, 25.19], [15.747, 38.926],
        [-5.2, 38.926], [-9.867, 35.753]], (_, z) => level(z), -.722);
      for (let j = 0; j < 5; j++) {
        const z = 26.403 + j * 2.496;
        layer('granite').box(j < 4 ? 20.231 : 14.529, .042, .121, 2.018, level(z) + .013, z);
      }
      const gate = 38.441, y = level(gate);
      for (const x of [-5.141, -2.144, 5.825, 10.452, 15.203]) {
        const h = x === -2.144 || x === 5.825 ? 2.853 : 2.419;
        pier(x, y, gate, h, .613, 'granite');
        layer('paleGranite').place(crown, x, y + h + .343, gate, .244, .291, .244);
      }
      for (const [a, b] of [[-5.101, -2.17], [5.89, 15.175]]) {
        layer('granite').box(b - a, .539, .293, (b + a) / 2, y + .255, gate);
        fence([a, gate], [b, gate], y, 2.13, .443);
      }
      for (const x of [-1.807, 5.486]) fence([x, gate], [x, gate - 3.727], y + .077, 2.418, .327, .035);
      layer('ink').box(.117, 1.091, .131, -1.814, y + 2.84, gate - 3.496)
        .box(.758, .116, .133, -1.814, y + 2.991, gate - 3.496);
      const turf = (_, z) => level(z) + .084;
      pave('BankGrass', [[-11.53, 26.253], [-6.898, 26.253], [-6.097, 27.578],
        [-6.118, 35.663], [-7.579, 36.434], [-9.307, 34.589]], turf);
      pave('BankGrass', [[7.162, 37.399], [7.162, 35.086], [9.074, 33.663],
        [13.204, 33.811], [14.847, 31.916], [14.847, 37.399]], turf);
      for (const [x, z, r] of [[-7.861, 32.302, .487], [-7.308, 29.023, .617],
        [8.683, 35.912, .473], [11.845, 35.584, .678], [14.064, 34.299, .536]]) {
        layer('glaze').place(crown, x, level(z) + .333, z, r * 1.834, r, 1.049, x);
      }
      tree(-7.997, -.031, 30.741, 6.939);
      tree(9.728, -.146, 35.494, 6.212);
      tree(13.487, -.135, 35.308, 5.191);
    }

    function corner({ layer, pave, line, tree }) {
      // 保持大、小巴公之间的斜巷通透。按两侧外墙实测斜率收向弧形转角，
      // 路带嵌在沙盘矩形托板内，路缘在九级门阶末端前绕开。
      for (const s of sides) {
        const pitch = s < 0 ? .2777 : .2538;
        const rear = s < 0 ? -42 : -42.77, alley = s < 0 ? -10.64 : -21.76;
        const wall = z => z >= alley ? s * (3.27 + (51.2 - z) * pitch)
          : s * (27.81 - (z - rear) * (s < 0 ? .23884 : .28605));
        const curb = z => wall(z) + 3.637 * s;
        const bend = [[curb(rear), rear], [curb(alley), alley], [curb(51.2), 51.2], [s * 5.611, 57.891],
          [s * 4.38, 60.492], [s * 2.214, 61.619], [0, 61.753]];
        const inside = [[wall(rear), rear], [wall(alley), alley], [wall(51.2), 51.2], [s * 1.811, 54.577],
          [s * 1.811, 58.729], [0, 58.729]];
        pave('paleGranite', [...inside, ...bend.slice().reverse()], .119, -1.351);
        // 两边街巷横坡不同，走出托板后才向已有路面找坡。
        const join = s < 0 ? 29.822 : 29.595, reach = s < 0 ? 38.757 : 35.443;
        const entrance = x => s < 0 ? 40.97 + .3195 * x : 41.486 + .0053 * x;
        const exit = x => entrance(x) + (s < 0 ? 11.664 : 11.11);
        const edge = [[s * 38.282, rear], [s * 29.13, -3.288],
          s < 0 ? [-14.99, 45.759] : [16.198, 41.572],
          [s * join, entrance(join)], [s * join, exit(join)],
          s < 0 ? [-12.261, 56.551] : [13.021, 52.665],
          [s * 11.57, 60.081], [s * 7.271, 66.206], [0, 66.391]];
        pave('granite', [...bend, ...edge.slice().reverse()], .052, -1.39);
        pave('granite', [[s * join, entrance(join)], [s * reach, entrance(reach)],
          [s * reach, exit(reach)], [s * join, exit(join)]],
          x => .052 - (Math.abs(x) - join) * (s < 0 ? .0848 : .0218), -1.35);
        for (let i = 1; i < bend.length; i++) line('stone', bend[i - 1], bend[i], .41, .152);
        for (let i = 0; i < 27; i++) {
          const z = rear + (i + 1) * 3.292;
          line('granite', [wall(z), z], [curb(z) - .312 * s, z + .802], .088, .146);
        }
        for (const [x, z] of [[2.794, 60.347], [4.557, 57.982], [5.176, 54.61]]) {
          layer('ink').place(bar, s * x, .569, z, .164, .912, .164);
          layer('stone').box(.231, .132, .231, s * x, .992, z);
        }
        for (const z of (s < 0 ? [-12.361, 16.728, 45.017] : [-8.817, 29.352])) {
          const x = wall(z) + s * 2.596;
          pave('BankGrass', [[x - .717, z], [x + s * pitch - .344, z - 1.163],
            [x + s * pitch + .42, z - .965], [x + .73, z],
            [x - s * pitch + .441, z + 1.112], [x - s * pitch - .424, z + .997]], .208);
          tree(x, .174, z, z > 38 ? 7.797 : 9.011);
        }
      }
    }

    function oldStation({ layer, pave, line, pier, fence, tree, ground, sapling }) {
      // 站台檐柱止于 z=13.23。保留门外铁栅、站前黄网格和两侧泊位白线，
      // 高架线不在本组范围内，背后的两株行道树只提示原站场方向。
      const gate = 18.163, y = .105;
      pave('paleGranite', [[-28.372, 13.44], [28.372, 13.44], [28.372, 18.73], [-28.372, 18.73]],
        y, -.738);
      pave('granite', [[-28.374, 18.73], [28.373, 18.73], [28.373, 24.907],
        [26.731, 26.621], [-26.733, 26.621], [-28.37, 24.917]], .094, -.467);
      pave('granite', [[-14.268, -11.509], [14.268, -11.509], [17.619, -18.051], [-17.619, -18.051]],
        (x, z) => z > -12 ? .052 : ground(Math.sign(x) * 24.19, z) + .166, -1.589);
      for (const s of sides) {
        for (const x of [4.833, 10.437, 18.91, 27.807]) {
          pier(s * x, y, gate, x < 5 ? 2.434 : 1.754, x < 5 ? .681 : .432);
        }
        layer('paleGranite').box(23.027, .324, .333, s * 16.33, y + .151, gate);
        fence([s * 4.842, gate], [s * 27.807, gate], y, 1.857, .688, .302);
        fence([s * 4.498, gate], [s * 4.378, gate - 3.691], y, 2.014, .471, .092);
        line('paleGranite', [s * 6.788, 19.531], [s * 26.774, 19.531], .113, .128);
        for (let j = 0; j <= 7; j++) {
          const x = s * (6.788 + j * 2.856);
          line('paleGranite', [x, 19.53], [x, 24.657], .103, .128);
        }
        const x = s * 24.19, z = -15.868;
        const grade = (.052 - ground(x, -18.051) - .166) / 6.542;
        const rear = (_, b) => .052 + (b + 11.509) * grade;
        pave('granite', [[s * 14.268, -11.509], [s * 28.357, -11.509],
          [s * 29.061, -15.856], [s * 27.568, -18.037], [s * 17.619, -18.051]],
          rear, -1.589);
        pave('BankGrass', [[s * 20.521, -14.821], [s * 26.372, -14.989],
          [s * 27.049, -16.328], [s * 26.271, -17.253], [s * 19.23, -17.242]],
          (a, b) => rear(a, b) + .078);
        tree(x, rear(x, z) + .043, z, 9.744);
        sapling(s * 20.561, rear(x, -16.371) + .047, -16.371, 6.727);
      }
      const low = 19.114, high = 26.162, w = 6.239;
      for (const s of sides) {
        line('ochre', [-w, s < 0 ? low : high], [w, s < 0 ? low : high], .148, .146);
        line('ochre', [s * w, low], [s * w, high], .148, .146);
        for (let j = -4; j <= 4; j++) {
          const k = j * 2.059, a = Math.max(-w, k - (high - low) / 2), b = Math.min(w, k + (high - low) / 2);
          line('ochre', [a * s, (low + high) / 2 + a - k], [b * s, (low + high) / 2 + b - k], .116, .151);
        }
      }
      pave('granite', [[28.371, 18.735], [30.924, 16.726], [33.377, 17.747],
        [33.641, 23.811], [31.857, 25.737], [28.371, 24.9]], .093, -.542);
      pave('BankGrass', [[29.751, 19.103], [31.557, 18.038], [32.779, 19.731],
        [32.777, 23.376], [31.198, 24.552], [29.693, 23.379]], .176);
      tree(30.924, .155, 20.857, 9.226);
    }

    function museum({ layer, pave, line, lawn, tree, sapling }) {
      // 按 OSM 1323584373–4375 的环道与前场折角落位，车道贴模型的末级踏步收边。
      const roadEdge = x => 111.978 + .2236 * x;
      pave('paleGranite', [[-50.4, -53.83], [-48.17, -79.916], [-43.678, -88.351],
        [-38.46, -91.12], [34.8, -90.52], [47.58, -80.369], [49.412, -61.59],
        [60.873, -57.366], [64.47, roadEdge(64.47)], [-44.493, roadEdge(-44.493)],
        [-51.23, 78.73], [-56.204, 33.917], [-51.479, -31.97]], -.068, -.425,
        [[[-36.1, -47.992], [36.1, -47.992], [36.1, 67.457], [-36.1, 67.457]]]);
      const gardenEdge = [[-36.75, 67.456], [34.7, 67.456], [37.86, 65.83], [39.733, 58.084],
        [39.645, 49.11], [38.71, -31.58], [41.887, -54.91], [41.716, -79.12],
        [38.32, -83.46], [33.293, -85.134], [-38.95, -85.722], [-41.127, -83.58],
        [-43.51, -77.084], [-43.887, -54.478], [-37.58, -33.61]];
      pave('granite', [[-36.75, roadEdge(-36.75)], [-42.812, roadEdge(-42.812)], [-43.58, -32.33],
        [-50.106, -53.772], [-49.637, -78.232], [-46.331, -88.09], [-39.36, -91.83],
        [34.91, -91.259], [42.941, -87.339], [47.781, -80.55], [47.881, -54.7],
        [44.03, -30.612], [45.71, 48.97], [45.56, 58.73], [43.711, 66.187],
        [40.261, 70.966], [35.844, 73.269], [-36.75, 73.269]], .056, -.451, [gardenEdge]);
      pave('granite', [[44.946, 12.11], [52.694, 12.11], [52.771, 17.956], [45.064, 17.956]], .061, -.433);
      pave('paleGranite', [[-13.57, 73.269], [17.221, 73.269], [17.44, 105.41],
        [19.279, roadEdge(19.279)], [-15.833, roadEdge(-15.833)], [-13.2, 105.72]], .098, -.464);
      for (let j = 0; j < 8; j++) {
        const z = 75.62 + j * 4.15;
        line('granite', [-13.18, z], [17.23, z], .108, .132);
      }
      for (const s of sides) {
        lawn([[24.328, 47.961], [35.877, 47.961], [35.881, 62.697], [34.87, 65.69],
          [32.823, 66.657], [24.328, 66.657]].map(([x, z]) => [s * x, z]));
        tree(s * 30.43, .129, 55.387, 8.44);
        sapling(s * 33.38, .127, 60.939, 6.912);
        for (let j = 0; j < 3; j++) {
          const z = 79.578 + j * 9.992, x = 1.988 + s * 9.691;
          layer('paleGranite').box(4.846, .431, 4.687, x, .309, z);
          layer('glaze').box(4.566, .432, 4.429, x, .688, z);
          const pole = layer('paleGranite');
          pole.place(bar, x, 2.766, z, .103, 4.91, .103);
          for (const sign of sides) pole.beam(V(x, 5.186, z), V(x + sign * 1.427, 5.644, z), .23);
        }
        for (let j = 0; j < 5; j++) {
          const z = -24.371 + j * 14.873, x = s < 0 ? -47.661 : 49.932;
          sapling(x + .89 * Math.sin(z), .123, z, 9.62 + 1.42 * Math.sin(2 * j + s));
        }
      }
      lawn([[-51.73, -32.16], [-44.193, -31.63], [-43.302, 77.88], [-46.971, 91.614],
        [-51.45, 78.01], [-56.419, 33.91], [-53.387, 9.998]]);
      lawn([[45.62, -31.38], [51.09, -30.95], [52.354, 11.689], [45.52, 11.689]]);
      lawn([[45.633, 18.378], [52.373, 18.378], [53.031, 67.331], [45.627, 66.131],
        [46.369, 56.771]]);
      lawn([[-36.061, 73.712], [-13.882, 73.712], [-13.928, 104.153],
        [-16.445, 107.58], [-36.121, 103.126]]);
      lawn([[17.75, 81.008], [53.53, 81.008], [53.818, 118.987], [51.226, 122.718],
        [20.67, 115.908], [17.867, 105.287]]);
      lawn([[-38.601, -82.463], [37.113, -82.463], [40.258, -76.117], [37.557, -50.908],
        [30.278, -49.179], [-35.653, -49.548], [-42.047, -57.258]]);
      for (const [x, z] of [[-27, 86], [-22, 97], [-31, 94], [27, 88], [39, 91], [31, 99],
        [45, 105], [26, 109], [-29, -66], [-17, -59], [3, -69], [23, -68], [31, -59]]) {
        sapling(x, .13, z, 10.82 + 2.04 * Math.sin(x * .86));
      }
      // 青年路与后襄河北路轴线。通往汉口站南广场的短步道按沙盘两场地间距缩短。
      pave('deck', [[-65.4, roadEdge(-65.4)], [65.87, roadEdge(65.87)], [66.48, 140.683],
        [-68.71, 110.454]], .04, -.463);
      pave('deck', [[51.76, -58.283], [60.92, -58.283], [64.814, roadEdge(64.814)],
        [54.191, roadEdge(54.191)]], .049, -.462);
      for (let j = -7; j < 7; j++) {
        const x = j * 8.881;
        line('paleGranite', [x, roadEdge(x) + 6.956], [x + 3.933, roadEdge(x + 3.933) + 6.956], .208, .092);
      }
      pave('paleGranite', [[17.221, 73.269], [53.511, 73.269], [53.608, 80.447],
        [17.27, 80.447]], .098, -.444);
      const station = sites.get('hankoustation').base, site = sites.get('whmuseum').base;
      const landing = s => {
        const p = site.worldToLocal(station.localToWorld(V(s * 5.13, .037, 220)));
        return [p.x, p.z];
      };
      pave('paleGranite', [[63.62, 73.269], landing(-1), landing(1), [63.834, 80.447]], .09, -.439);
      for (let j = 0; j < 8; j++) {
        const z = 73.913 + .854 * j;
        line('paleGranite', [53.81, z], [63.56, z], .431, .107);
      }
    }

    function center({ pave, line, lawn, sapling, tree }) {
      // 华东院总平面以塔心、北裙房两端为配准点。道路宽度、树列与圆形铺装按航拍估算。
      const parcel = [[-42.1, 10.8], [-26.4, 113.67], [114.6, 85.91], [103.17, 24.7],
        [35.45, -36.73], [16.61, -46.76], [-13.7, -46.58], [-39.53, -21.07]];
      const walk = [[-27.51, 117.686], [-33.489, 114.191], [-37.262, 105.57],
        [-53.476, 17.316], [-59.224, -15.292], [-58.556, -24.914], [-54.45, -34.26],
        [-22.099, -69.939], [-14.625, -77.429], [-8.301, -79.73], [-1.211, -78.291],
        [9.876, -70.418], [55.337, -28.585], [90.279, 3.92], [123.941, 34.4],
        [135.678, 47.692], [140.612, 58.443], [141.226, 68.644], [137.119, 77.721],
        [130.612, 82.952], [122.541, 87.428]];
      const roadway = [[-25.722, 129.763], [-39.78, 127.25], [-48.215, 111.392],
        [-65.43, 19.544], [-71.864, -14.659], [-70.728, -30.779], [-63.391, -43.921],
        [-31.863, -77.996], [-19.347, -88.536], [-8.191, -92.034], [4.525, -89.311],
        [17.862, -79.459], [63.912, -37.165], [98.388, -4.78], [132.201, 25.717],
        [145.352, 40.827], [152.268, 55.222], [153.104, 71.194], [147.33, 84.294],
        [136.614, 93.575], [124.56, 99.372]];
      pave('deck', roadway, .082, -.469, [walk]);
      pave('paleGranite', walk, .174, -.419, [parcel]);
      for (let i = 0; i < walk.length; i++) {
        const middle = j => walk[j].map((v, k) => (v + roadway[j][k]) * .5);
        line('paleGranite', middle(i), middle((i + 1) % walk.length), .217, .123);
      }
      // OSM 773008380、773008395 的商务西路分向行驶。丽江路口以外的路段略去。
      const lanes = [roadway[11], roadway[12], roadway[13], [118.2, 13.09]];
      const shift = d => lanes.map(([x, z]) => [x + d, z - d]);
      pave('paleGranite', [...lanes, ...shift(3.73).reverse()], .128, -.417);
      pave('deck', [...shift(3.73), ...shift(11.36).reverse()], .083, -.452);
      const median = shift(1.865), outer = shift(7.545);
      for (let j = 1; j < lanes.length; j++) {
        if (j === 2) {
          // 人行横道处为分车带留出断口。
          line('BankGrass', median[1], [82.34, -23.46], 4.57, .19);
          line('BankGrass', [89.67, -16.59], median[2], 4.57, .19);
        } else line('BankGrass', median[j - 1], median[j], 4.57, .19);
        line('paleGranite', outer[j - 1], outer[j], .219, .137);
      }
      lawn([[75.272, -48.525], [91.986, -57.985], [105.933, -58.16], [119.496, -48.529],
        [125.218, -37.11], [122.832, -4.34], [109.748, -16.14]], .209);
      lawn([[47.79, 114.91], [124.56, 99.372], [125.763, 106.761], [115.032, 117.513],
        [85.607, 120.096], [52.67, 119.547]], .212);
      for (let j = 0; j < 7; j++) {
        const x = 81.472 + j * .91;
        line('paleGranite', [x - 8.385, -12.084 + j * .846], [x + 11.36, -32.034 + j * .846], .632, .227);
      }
      for (const [x, z] of [[88.725, -44.749], [99.521, -38.72], [111.662, -39.383],
        [114.837, -24.689], [64.536, 115.368], [78.438, 112.819], [94.167, 109.328],
        [106.67, 108.242], [116.402, 106.286]]) sapling(x, .189, z, 11.182 + 1.913 * Math.cos(z));
      // 临街的两处圆坪、裙房尽端的回车场，塔楼西南入口是长圆形落客岛。
      function island(x, z, radius, material, half = 0) {
        function rim(r) {
          const points = [];
          for (const s of sides) for (let j = 0; j < (half ? 11 : 10); j++) {
            const angle = (j / 10 - .25) * Math.PI;
            points.push([x + s * (half + r * Math.cos(angle)), z + s * (half + r * Math.sin(angle))]);
          }
          return points;
        }
        pave('granite', rim(radius), .243, .108);
        pave('paleGranite', rim(radius * .648), .317);
        pave(material, rim(radius * .432), .389);
      }
      island(-8.387, -57.472, 13.163, 'BankGrass');
      island(-38.126, -34.979, 6.583, 'wtGlass');
      island(123.13, 66.928, 14.517, 'BankGrass');
      island(33.166, -36.557, 7.68, 'BankGrass', 8.056);
      pave('granite', [[72.791, -12.323], [52.721, 6.841], [51.406, 12.44], [54.67, 18.428],
        [68.973, 31.123], [75.653, 33.326], [101.913, 27.818], [111.075, 39.087],
        [116.315, 54.525], [124.561, 52.446], [117.971, 34.328], [104.377, 20.221],
        [75.816, 26.143], [59.611, 12.584], [78.571, -6.969]], .231, .111);
      lawn([[-50.778, 18.112], [-43.132, 15.412], [-40.54, 35.181],
        [-46.103, 42.922]], .296);
      lawn([[-41.31, 63.83], [-34.338, 57.467], [-28.706, 95.615],
        [-35.274, 104.63]], .298);
      lawn([[-20.233, 110.385], [100.827, 86.387], [105.21, 89.612],
        [99.472, 91.331], [-18.586, 114.739]], .294);
      lawn([[62.491, 12.499], [80.451, -4.09], [101.227, 17.791], [76.074, 23.553]], .297);
      lawn([[-55.39, -19.51], [-45.312, -26.871], [-42.193, -16.461],
        [-43.691, 3.318], [-51.337, 5.961]], .296);
      for (let i = 0; i < 12; i++) {
        const x = i * 10.246 - 14.379;
        sapling(x, .27, 108.391 - .197 * x, 9.18 + 1.447 * Math.sin(i * 2.621));
      }
      for (const [x, z] of [[-47.23, -16], [-49.01, -7.8], [-47.31, .71], [-45.924, 22.336],
        [-44.376, 32.537], [-37.992, 66.491], [-36.143, 75.816], [-34.86, 85.322],
        [-33.171, 94.66], [75.428, 9.624], [85.144, 8.481], [91.38, 16.383], [77.198, 18.11]]) {
        sapling(x, .259, z, 10.522 + 2.834 * Math.sin(x));
      }
      tree(-8.678, .308, -57.587, 10.592);
      tree(123.371, .367, 67.627, 11.266);
      for (const s of sides) sapling(33.166 + s * 6.73, .326, -36.557 + s * 6.73, 6.462);
    }
    // 取入口外侧地面标高。首级越过沙盘通用底座的 0.23 米外挑，
    // 两端随场地高差略微倾斜，避免最末一级悬在路面上。
    function approach({ pave, ground }, x, z, width, run, y) {
      const lo = x - width / 2, hi = x + width / 2;
      const a = ground(lo, z + run) + .034, b = ground(hi, z + run) + .034;
      const n = Math.max(3, Math.min(Math.round(Math.abs(run) / .311),
        Math.round((y - Math.min(a, b)) / .168) + 1));
      for (let i = 0; i < n; i++) {
        const from = z + i / n * run, to = z + (i + 1) / n * run;
        pave('paleGranite', [[lo, from], [hi, from], [hi, to], [lo, to]],
          u => y + (a + (u - lo) / width * (b - a) - y) * i / (n - 1),
          Math.min(a, b) - .26);
      }
    }

    function memorial(draw) {
      // 台基和三面梯段属于单体。江滩入口只补树篱、路桩与平台之外的三处收口。
      const { layer, pave, lawn, sapling, tree } = draw;
      const hedge = layer('glaze'), stone = layer('granite');
      // 右边接既有江汉关沿江码头。铺道高于沙盘地面约 0.15 米，沿斜边收口。
      pave('paleGranite', [[-6.232, 21.697], [4.867, 21.697], [4.682, 24.19],
        [-6.232, 24.19]], (_, z) => .123 - .086 * (z - 21.697), -.338);
      pave('paleGranite', [[4.867, 21.697], [6.212, 21.697], [6.212, 21.829],
        [11.247, 21.829], [10.94, 24.194], [4.682, 24.19]], .189, -.339);
      approach(draw, 0, -19.035, 13.179, -2.366, .249);
      pave('paleGranite', [[-6.612, -19.036], [6.612, -19.036],
        [6.612, -18.246], [-6.612, -18.246]], .27, -.242);
      for (const s of sides) {
        pave('paleGranite', [[s * 21.835, -17.826], [s * 24.441, -17.826],
          [s * 24.441, -10.576], [s * 21.835, -10.576]],
          x => .099 - (Math.abs(x) - 21.835) * .077, -.32);
        lawn([[s * 6.317, 12.409], [s * 13.623, 12.409], [s * 20.02, 16.514],
          [s * 19.016, 21.736], [s * 6.317, 21.736]], .269);
        lawn([[s * 12.551, -10.431], [s * 18.676, -10.431], [s * 19.157, 10.232],
          [s * 15.006, 12.873], [s * 12.551, 11.633]], .257);
        // 侧阶与临江树篱之间留出步道，压住旧街网越过基座的两段路面。
        pave('granite', [[s * 18.786, -10.522], [s * 21.949, -10.522],
          [s * 21.949, 21.713], [s * 19.122, 21.713], [s * 20.112, 16.42],
          [s * 15.111, 13.014], [s * 19.264, 10.331]], .122, -.289);
        hedge.box(11.932, .691, 1.324, 12.579 * s, .566, 20.453);
        for (let i = 0; i < 5; i++) {
          const x = (7.834 + i * 2.523) * s;
          hedge.place(crown, x, 1.014, 19.249, 1.664, 1.315 + .248 * Math.sin(x),
            1.535, i * .922);
          if (i % 2 === 0) sapling(x, .228, 16.495 + .235 * i, 3.827 + .749 * Math.cos(x));
        }
        for (let i = 0; i < 5; i++) {
          sapling(s * (15.392 + .815 * Math.sin(i)), .232, -8.363 + i * 4.08,
            6.655 + 1.108 * Math.cos(i * 3.031 + s));
        }
        tree(s * 16.913, .23, 15.908 + .495 * s, 7.697 + s * .561);
      }
      // 正面照片里的石墩间留出居中的通行口。
      for (const x of [-5.708, -3.452, -1.627, 1.627, 3.452, 5.708]) {
        stone.box(.455, .56, .499, x, x > 4 ? .452 : .186, 23.953);
      }
    }

    function lakeBank(draw) {
      // 东侧台阶临喷泉公园，栏杆沿影像可见的滨湖步道折向北翼。
      // 以实际水岸裁短最北端，西侧两行树在行名和雨篷前让出入口。
      const { pave, line, layer, sapling, lawn, tree, rowTree, verge } = draw;
      const rails = layer('steel'), hedge = layer('glaze');
      for (const s of sides) {
        approach(draw, 0, 24.43 * s, 29.558, 2.469 * s, .109);
        pave('paleGranite', [[-14.791, 24.444 * s], [14.791, 24.444 * s],
          [14.791, 24.163 * s], [-14.791, 24.163 * s]], .124, -.422);
        const end = s === 1 ? 50.905 : 58.892;
        for (const u of sides) {
          const x = u === 1 ? end : -40.553;
          const edge = u * 14.804;
          pave('paleGranite', [[edge, s * 22.077], [x, s * 22.077],
            [x, s * 26.906], [edge, s * 26.906]], .121, -.421);
          line('granite', [edge, s * 26.396], [x, s * 26.396], .169, .154);
        }
      }
      pave('paleGranite', [[51.474, 16.166], [59.428, 16.166], [61.885, 18.812],
        [58.162, 24.825], [50.974, 26.886], [50.974, 22.078], [51.474, 22.078]], .117, -.417);
      // 两段护栏在门前断开，右段折点共用立柱。
      const runs = [
        [[-40.235, 26.563], [-15.332, 26.563]],
        [[15.218, 26.563], [50.456, 26.563], [57.918, 24.599], [61.337, 19.155]]
      ];
      for (const run of runs) {
        for (let j = 1; j < run.length; j++) {
          const [a, z] = run[j - 1], [b, v] = run[j];
          const count = Math.ceil(Math.hypot(b - a, v - z) / 2.8);
          for (let i = j === 1 ? 0 : 1; i <= count; i++) {
            const t = i / count;
            rails.place(bar, a + t * (b - a), .704, z + t * (v - z), .089, 1.182, .089);
          }
          for (const y of [.591, 1.264]) rails.beam(V(a, y, z), V(b, y, v), .129);
        }
      }
      for (const [a, b] of [[-39.957, -20.378], [21.773, 47.531]]) {
        lawn([[a, 22.295], [b, 22.295], [b, 24.691], [a, 24.691]], .316);
        hedge.box(b - a - .659, .564, 1.281, (a + b) / 2, .536, 23.486);
        for (let x = a + 2.108; x < b - 1.17; x += 5.545) {
          sapling(x, .288, 23.571, 5.569 + Math.sin(x));
        }
      }
      for (const x of [-35.128, -22.103, 21.687, 32.614, 43.847, 54.796]) {
        lawn([[x - 2.206, -25.574], [x + 2.206, -25.574],
          [x + 2.206, -22.312], [x - 2.206, -22.312]], .325);
        if (Math.abs(x) < 24) tree(x, .287, -23.979, 10.972);
        else sapling(x, .29, -23.979, 8.128 + 1.867 * Math.cos(x));
      }
      pave('granite', [[59.351, -11.336], [62.104, -11.336],
        [62.104, 10.276], [59.351, 10.276]], x => .211 - (x - 59.351) * .146, -.399);
      lawn([[52.603, 16.629], [58.268, 16.629], [57.692, 22.081], [52.603, 23.619]], .331);
      sapling(55.239, .293, 19.124, 8.951);

      // 喷泉公园岸线在沙盘中较实地向外，树带沿现有湖岸退让。
      const walk = [
        [[-53.7, 73.6], [-49.7, 80.8]], [[-41.8, 65.5], [-38.1, 72.7]],
        [[-29.6, 61.1], [-27.7, 68.1]], [[-14.8, 57.8], [-14.2, 64.4]],
        [[1.3, 55.9], [2.7, 63.1]], [[13.2, 53.4], [15.8, 60.4]],
        [[24.5, 45.7], [28.2, 51.1]], [[35.7, 36.2], [39.8, 41.3]],
        [[46.2, 29.8], [48.8, 35.8]], [[56.8, 26.8], [58.9, 31.9]]
      ];
      verge('granite', walk);
      for (const section of [walk.slice(0, 4), walk.slice(5, 8)]) {
        verge('BankGrass', section.map(([[x, z]]) => [[x - 4.9, z - 7.2], [x, z]]), .138);
        for (const [[x, z]] of section) {
          rowTree(x - 2.817, z - 3.733, 10.296 + 1.477 * Math.sin(x));
        }
      }
      pave('paleGranite', [[-14.672, 26.921], [14.657, 26.921], [4.517, 47.474],
        [6.183, 54.686], [-9.81, 57.084], [-6.606, 48.236]], -.164);
      for (const s of sides) {
        const bank = s < 0
          ? [[-37.851, 27.181], [-16.129, 27.181], [-9.965, 46.566], [-31.421, 52.318]]
          : [[17.79, 27.363], [39.592, 27.363], [10.637, 43.694], [7.625, 43.477]];
        pave('BankGrass', bank, -.126);
      }
      for (const [x, z] of [[-31.579, 43.268], [-22.671, 44.527], [-17.441, 37.488],
        [15.981, 36.459], [24.715, 33.629]]) rowTree(x, z, 9.42 + Math.cos(x));
      for (const [x, z] of [[-14.744, 55.711], [12.62, 51.569], [31.855, 36.662]]) {
        layer('granite').box(3.636, .496, .801, x, .087, z, .389);
      }
      // 西门沿新华路一侧，留出门前接送区。
      pave('deck', [[-56.436, -47.217], [66.216, -45.154],
        [63.577, -32.195], [-53.927, -34.328]], -.177);
      pave('paleGranite', [[-42.218, -34.091], [59.83, -32.321],
        [58.866, -26.917], [-40.557, -26.917]], -.112);
      for (let i = 0; i < 3; i++) rowTree(-40.21 + i * 11.791, -30.141, 9.663 + i * .421);
    }

    function riverPlaza(draw) {
      // A1 的南侧主入口与壹方南馆共用广场。红色通透装置、树池和座椅均为照片近似位置。
      const { pave, layer, line, sapling, lawn, rowTree, verge } = draw;
      const red = layer('jhRed'), dark = layer('towerRed'), stone = layer('paleGranite');
      pave('paleGranite', [[-46.779, 23.942], [-36.693, 33.608], [3.821, 33.608],
        [3.821, 54.837], [-39.824, 54.837], [-46.779, 49.018]], .146, -.451);
      for (const x of [-34.07, -27.019, -19.968, -12.917, -5.866, 1.185]) {
        line('granite', [x, 33.718], [x, 54.694], .099, .191);
      }
      for (const z of [36.71, 43.762, 50.813]) {
        line('granite', [-42.311, z], [3.744, z], .083, .19);
      }
      pave('granite', [[-6.012, 29.601], [.616, 29.601], [1.318, 32.024],
        [.696, 35.706], [-6.154, 35.706]], .236, .137);
      // 扁钢与空隙交错，保留广场装置纤细、上窄下宽的轮廓。
      for (let i = 0; i < 8; i++) {
        const a = i * Math.PI / 4, c = Math.cos(a), s = Math.sin(a);
        const lo = V(-2.563 + c * 2.026, .235, 32.622 + s * 1.67);
        const hi = V(-2.047 + c * .689, 9.648 + .68 * Math.sin(a * 3), 32.622 + s * .714);
        const arm = i % 3 ? red : dark;
        arm.beam(lo, hi, .417);
        for (const t of [.291, .651, .916]) {
          const p = lo.clone().lerp(hi, t);
          arm.box(.814, 1.161, .917, p.x, p.y, p.z, a);
        }
      }
      for (let i = 0; i < 7; i++) {
        const h = .648 + i % 3 * .379;
        red.box(.944, h, .97, -6.641 + i * 1.432, .114 + h / 2, 36.772);
      }
      for (const [a, b, z] of [[-42.01, -26.72, 44.127], [-23.84, -10.078, 49.102],
        [6.595, 22.981, 52.772]]) {
        lawn([[a, z - 1.751], [b, z - 1.751], [b - .817, z + 1.696],
          [a + 1.034, z + 1.696]], .449);
        stone.box(b - a - .419, .544, .644, (a + b) / 2, .384, z - 2.164);
        for (const t of [.201, .527, .839]) {
          const x = a + (b - a) * t;
          sapling(x, .418, z, 7.871 + Math.sin(x) * 1.249);
        }
      }
      for (const z of [-18.286, -3.851, 11.675, 25.482]) {
        lawn([[-46.487, z - 2.164], [-44.011, z - 2.164],
          [-44.011, z + 2.164], [-46.487, z + 2.164]], .369);
        sapling(-45.108, .338, z, 9.297 + Math.cos(z));
      }
      lawn([[-43.723, -35.928], [-6.094, -35.928], [-5.591, -27.11],
        [-41.964, -27.11]], .347);
      for (let i = 0; i < 6; i++) sapling(-39.228 + i * 5.971, .317, -31.61, 9.076 + Math.cos(i));
      approach(draw, -4.249, 55.092, 15.192, 2.738, .104);
      approach(draw, 35.604, 55.092, 19.048, 2.777, .134);
      approach(draw, 17.618, -37.326, 21.947, -2.935, .117);

      // 芦沟桥路向解放大道转弯，按路口曲线与实景中的连续树带收住广场。
      const street = [
        [[-91.7, -55.4], [-82.5, -53.5]], [[-88.2, -37.7], [-79.1, -35.2]],
        [[-84.7, -19.4], [-75.8, -17.6]], [[-81.3, -.2], [-72.6, .7]],
        [[-77.4, 19.6], [-68.1, 18.1]], [[-72.5, 39.4], [-63.6, 36.2]],
        [[-64.9, 56.6], [-57.1, 50.5]], [[-52.4, 70.6], [-47.2, 61.6]],
        [[-34.2, 80.1], [-30.4, 70.1]], [[-13.5, 85.3], [-12.1, 74.2]],
        [[12.3, 86.8], [11.7, 75.4]], [[36.1, 85.4], [35.8, 73.9]],
        [[56.2, 84.2], [56.4, 73.1]], [[75.2, 82.7], [75.9, 72.6]],
        [[96.4, 81.7], [96.7, 71.5]], [[116.3, 80.4], [116.6, 70.7]]
      ];
      verge('deck', street, .157);
      const planting = street.map(([[a, b], [x, z]]) => [[x, z], [x + .6 * (x - a), z + .6 * (z - b)]]);
      verge('BankGrass', planting.slice(0, 9), .198);
      verge('BankGrass', planting.slice(11), .198);
      for (const [i, [[x, z], [u, v]]] of planting.entries()) {
        if (i !== 9 && i !== 10) rowTree((x + u) / 2, (z + v) / 2, 11.247 + Math.cos(i * 2.1) * 1.741);
      }
      verge('paleGranite', [[[-11.861, 57.911], [3.549, 57.911]],
        [[-12.031, 66.903], [7.043, 66.985]], [[-12.091, 74.167], [11.651, 75.344]]], .15);
      verge('granite', [[[25.981, 57.939], [45.168, 57.939]], [[25.773, 65.031], [47.136, 65.339]],
        [[26.831, 66.648], [48.617, 66.407]]], .149);
      // 西南侧柱廊到车站旁的人行道，不代造未纳入单体的其余商场与轨道站房。
      const side = [[-58.052, -50.327], [-56.878, -31.124], [-54.517, -12.559],
        [-54.398, 6.211], [-53.08, 23.575], [-52.341, 40.705], [-51.29, 52.986]];
      verge('granite', side.map(([x, z]) => [[x, z], [x + 3.91, z - 1.361]]), .134);
      for (const [x, z] of side.slice(1, -1)) rowTree(x - 3.866, z + 1.319, 10.724 + Math.sin(z));
      // 商业街侧步行道在路口止步，绕开广场正面的两组梯段。
      verge('paleGranite', [[[55.543, -39.882], [63.106, -40.996]], [[55.393, -21.38], [62.445, -21.919]],
        [[55.144, -.697], [62.641, -1.073]], [[54.897, 18.945], [61.828, 18.949]],
        [[55.056, 36.233], [61.664, 36.629]], [[54.854, 54.197], [61.784, 54.833]],
        [[50.866, 65.921], [57.094, 65.789]]], .142);
      for (let j = 0; j < 6; j++) rowTree(64.117 + .71 * Math.sin(j), -34.267 + j * 16.86,
        10.66 + Math.cos(j) * 1.141);
      verge('deck', [[[-58.023, -50.472], [-54.981, -42.061]], [[-39.156, -50.831], [-38.461, -41.886]],
        [[-15.116, -51.207], [-15.528, -40.665]], [[7.185, -51.733], [6.509, -40.463]],
        [[26.065, -52.398], [29.104, -40.489]], [[58.733, -53.394], [58.608, -41.516]]], .141);
    }

    precinct('alexander', '鄱阳街 · 东正教堂铁门与石坪', orthodox);
    precinct('shanghaichurch', '上海路 · 天主堂前庭', catholic);
    precinct('bagong', '巴公房子 · 三角街口', corner);
    precinct('dazhimen', '大智门 · 站前广场', oldStation);
    precinct('whmuseum', '武汉博物馆 · 馆前步道与青年路', museum);
    precinct('wuhancenter', '王家墩 · 武汉中心环路与入口广场', center);
    precinct('floodmonument', '汉口江滩 · 纪念碑树篱与江侧踏步', memorial);
    precinct('minsheng', '民生银行 · 滨湖步道与新华路前庭', lakeBank);
    precinct('corporateavenue', '企业天地 1 号 · 商业转角与入口广场', riverPlaza);
  }
