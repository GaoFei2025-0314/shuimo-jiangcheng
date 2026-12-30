  // 入口宽度、栏杆和踏步按各楼米制坐标。沙盘放大了建筑和高差，
  // 九一二操场按两院之间的距离等比缩小，园路、树位和台地边界按现有山坡和樱园入口近似。
  function buildCampusGrounds(sites) {
    const sides = [-1, 1], mix = THREE.MathUtils.lerp;
    const admin = sites.get('whuadmin').base, library = sites.get('whulib').base;
    const gate = sites.get('whugate').base;
    const crown = new THREE.IcosahedronGeometry(1);
    crown.setAttribute('normal', crown.attributes.position.clone());
    const foliage = new THREE.MeshBasicMaterial({
      map: laneFoliage, transparent: true, depthWrite: false, alphaTest: .065,
      color: 0xafbcb0, fog: true, side: THREE.DoubleSide
    });

    function court(base, name, draw) {
      const layers = new Map(), grounds = new THREE.Group();
      const layer = key => {
        if (!layers.has(key)) layers.set(key, new Acc());
        return layers.get(key);
      };
      function ground(x, z) {
        const p = V(x, 0, z).applyMatrix4(base.matrixWorld);
        return ((plantingSurface(p.x, p.z) ?? LAND_Y) - base.position.y) / base.scale.y;
      }

      // 核心枝干与小冠保留体积。纸本枝叶沿不同角度散开，雪松的枝盘逐层收分。
      const leaves = [], uv = [], faces = [];
      function tree(x, y, z, h, cedar = false) {
        const wood = layer('timber'), shade = layer('pineNeedles');
        const trunk = h * (cedar ? .84 : .61);
        wood.box(h * .033, trunk, h * .033, x, y + trunk / 2, z);
        if (cedar) {
          shade.place(crown, x, y + .46 * h, z, .159 * h, .26 * h, .17 * h, z);
          shade.place(crown, x, y + .71 * h, z, .104 * h, .23 * h, .113 * h, x);
        } else for (const s of sides) {
          const reach = s * .14 * h, a = x + z;
          const tip = V(x + reach * Math.cos(a), y + (.635 + .057 * s) * h, z + reach * Math.sin(a));
          wood.beam(V(x, y + .37 * h, z), tip, .023 * h);
          shade.place(crown, tip.x, tip.y + .04 * h, tip.z, .165 * h, .153 * h, .156 * h, z);
        }
        const count = cedar ? 22 : 16;
        for (let i = 0; i < count; i++) {
          const t = i / count, a = i * 2.4 + x + z, dx = Math.cos(a), dz = Math.sin(a);
          const span = h * (cedar ? .35 - t * .26 : .445 - t * .13) * (.92 + .18 * Math.cos(i));
          const baseY = y + h * (cedar ? .18 + t * .62 : .48 + .25 * t);
          const rise = h * (cedar ? .33 - t * .092 : .37 - .07 * t);
          const lean = span * Math.sin(i * 1.3) * .43, k = leaves.length / 3;
          for (const [u, v] of [[0, 0], [1, 0], [1, 1], [0, 1]]) {
            leaves.push(x + dx * u * span - dz * v * lean, baseY + rise * v - u * span * .19,
              z + dz * u * span + dx * v * lean);
            uv.push(u, v);
          }
          faces.push(k, k + 1, k + 2, k, k + 2, k + 3);
        }
      }
      draw(layer, ground, tree);
      for (const [key, part] of layers) {
        const mesh = part.mesh(key === 'BankGrass' ? M.bankGrass : architectureMaterials[key], false);
        const p = mesh.geometry.attributes.position;
        const light = new Uint8Array(p.count);
        for (let j = 0; j < p.count; j++) light[j] = Math.min(255, 224 + 2 * p.getY(j));
        mesh.geometry.setAttribute('skyVisibility', new THREE.BufferAttribute(light, 1, true));
        mesh.userData.materialKey = key;
        grounds.add(mesh);
      }
      const geometry = new THREE.BufferGeometry();
      geometry.setAttribute('position', new THREE.Float32BufferAttribute(leaves, 3));
      geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      geometry.setIndex(faces);
      geometry.computeVertexNormals();
      const sprigs = new THREE.Mesh(geometry, foliage);
      sprigs.userData.materialKey = 'PaperFoliage';
      grounds.add(sprigs);
      grounds.name = name;
      grounds.userData.atlasGround = 'whu';
      grounds.position.copy(base.position);
      grounds.quaternion.copy(base.quaternion);
      grounds.scale.copy(base.scale);
      scene.add(grounds);
    }

    // 连续采样，同一排节点兼作下一段的起点。
    function grid(part, across, along, point, flip = false) {
      const p = [], indices = [];
      for (let j = 0; j <= along; j++) for (let i = 0; i <= across; i++) {
        const a = p.length / 3, b = a + across + 1;
        p.push(...point(i / across, j / along));
        if (i < across && j < along) indices.push(a, b, a + 1, a + 1, b, b + 1);
      }
      const surface = new THREE.BufferGeometry();
      surface.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
      surface.setIndex(flip ? indices.reverse() : indices);
      surface.computeVertexNormals();
      part.geo(surface, 0, 0, 0);
    }

    court(admin, '武汉大学 · 工学院台阶与九一二操场', (layer, ground, tree) => {
      const wall = layer('brownAshlar'), cap = layer('jhGranite'), trim = layer('enamelWhite');
      const steps = layer('granite'), turf = layer('BankGrass'), dark = layer('qcScreen');
      const toe = Math.max(...sides.map(s => ground(19 * s, 36.6))) + .23;
      const landing = toe * .51, turn = toe * .72, base = toe - 2;
      // 填平模型外侧的直崖，边坡末排压入既有地表。背面接老斋舍樱道的山肩。
      const soil = (x, z, t) => {
        const ease = mix(t, THREE.MathUtils.smoothstep(t, 0, 1), .52);
        return [x, mix(-.084, ground(x, z) - .43, ease), z];
      };
      for (const s of sides) {
        grid(turf, 5, 16, (t, v) => {
          const d = 15 + Math.sin(v * Math.PI) * Math.sin(10 * v + s) * 2.36;
          return soil(s * (43.35 + t * d), mix(-34.63 - 9.8 * t, 29.42 + 3.7 * t, v), t);
        }, s < 0);
        grid(turf, 5, 5, (u, t) => soil(s * (24 + u * (19.35 + t * 15)), 29.42 + t * (6.9 - 3.2 * u * u), t), s < 0);
      }
      grid(turf, 20, 5, (u, t) => soil((2 * u - 1) * (43.35 + t * 15), -34.63 - t * 9.8, t), true);
      cap.box(86.76, .23, 4.14, 0, -.091, 27.41);
      wall.box(48, -base, 4.17, 0, base / 2, 27.41);
      wall.box(48, landing - base, 3.44, 0, (landing + base) * .5, 31.18);
      wall.box(9.84, landing - base, 3.59, 0, (landing + base) * .5, 34.54);
      cap.box(10.47, .17, 7.1, 0, landing - .048, 32.97);

      // 上层两跑从两边向中部下降。下层从拱门两侧折回，中间各有一次停顿。
      function rail(a, b, z, y0, y1, join = false) {
        const posts = Math.ceil(Math.abs(b - a) / 2.59);
        for (let i = join ? 1 : 0; i <= posts; i++) {
          trim.box(.224, 1.27, .263, mix(a, b, i / posts), mix(y0, y1, i / posts) + .49, z);
        }
        for (const h of [.19, .91]) trim.beam(V(a, y0 + h, z), V(b, y1 + h, z), .157);
      }
      function flight(x0, x1, y0, y1, back, bottom) {
        const count = Math.max(1, Math.round(Math.abs(y1 - y0) / .19));
        const front = back + 3.42, points = [], indices = [];
        // 后侧贴着砌体，逐级仅建踏步、踢面和外侧墙。
        function panel(a, b, c, d) {
          const k = points.length / 3;
          points.push(...a, ...b, ...c, ...d);
          indices.push(k, k + 1, k + 2, k, k + 2, k + 3);
        }
        for (let i = 0; i < count; i++) {
          const a = mix(x0, x1, i / count), b = mix(x0, x1, (i + 1) / count);
          const y = mix(y0, y1, i / count), next = mix(y0, y1, (i + 1) / count);
          panel([a, y, front], [b, y, front], [b, y, back], [a, y, back]);
          panel([a, bottom, front], [b, bottom, front], [b, y, front], [a, y, front]);
          if (next < y) panel([b, y, front], [b, next, front], [b, next, back], [b, y, back]);
        }
        const run = new THREE.BufferGeometry();
        run.setAttribute('position', new THREE.Float32BufferAttribute(points, 3));
        run.setIndex(x0 < x1 ? indices : indices.reverse());
        run.computeVertexNormals();
        wall.geo(run, 0, 0, 0);
        rail(x0, x1, back + 3.34, y0, y1, back > 32);
      }
      rail(-16.56, 16.56, 29.39, 0, 0);
      rail(-4.92, 4.92, 36.24, landing, landing);
      for (const s of sides) {
        wall.box(7.44, -landing, 3.42, s * 20.28, landing / 2, 31.2);
        flight(s * 16.56, s * 5.22, 0, landing, 29.49, landing - .12);
        flight(s * 4.92, s * 8.89, landing, turn, 32.9, base);
        flight(s * 8.89, s * 13.13, turn, turn, 32.9, base);
        flight(s * 13.13, s * 19.21, turn, toe, 32.9, base);
        rail(s * 16.56, s * 23.92, 32.83, 0, 0, true);
        for (let i = 0; i < 4; i++) {
          const level = toe + (4 - i) * 1.26;
          wall.box(17.48, level - base, 1.255, s * 27.95, (level + base) * .5, 33.52 + i * 1.25);
          steps.box(17.53, .163, 1.29, s * 27.95, level, 33.52 + i * 1.25);
        }
        tree(s * 27.5, 0, 26.86, 12.76, true);
        tree(s * 36.7, 0, 27.38, 14.36, true);
        tree(s * 41.5, 0, 26.81, 10.63, true);
        tree(s * 32.52, -3.5, 31.25, 9.89, true);
      }
      const door = new THREE.Shape();
      door.moveTo(-2.8, toe - .1);
      door.lineTo(2.8, toe - .1);
      door.absarc(0, toe + .36, 2.8, 0, Math.PI);
      door.closePath();
      dark.geo(new THREE.ShapeGeometry(door, 8), 0, 0, 36.36);
      grid(cap, 16, 1, (t, r) => {
        const a = t * Math.PI, radius = 2.74 + .38 * r;
        return [radius * Math.cos(a), toe + .36 + radius * Math.sin(a), 36.414];
      });
      for (const s of sides) trim.box(.11, 3.03, .077, s * 1.38, toe + 1.405, 36.413);
      grid(steps, 16, 3, (u, v) => {
        const x = 66 * u - 33, z = 36.27 + v * 4.45;
        return [x, Math.max(toe - v * .2, ground(x, z) + .151), z];
      });

      // 按南北向航拍复原场地长宽比，两端各一段半圆，直道夹着矩形草坪。
      const track = layer('firedBrick'), y = ground(0, 72) + .174;
      const path = new THREE.Shape();
      path.moveTo(17, -14);
      path.lineTo(17, 14);
      path.absarc(0, 14, 17, 0, Math.PI, false);
      path.lineTo(-17, -14);
      path.absarc(0, -14, 17, Math.PI, 2 * Math.PI, false);
      const oval = new THREE.ExtrudeGeometry(path, { depth: .32, bevelEnabled: false, curveSegments: 12 });
      track.geo(oval.rotateX(-Math.PI / 2), 0, y - .32, 72);
      turf.box(24.6, .14, 37.9, 0, y - .023, 72);
      for (const s of sides) {
        steps.box(2.56, .37, 57, s * 21.3, y - .13, 69);
        for (let i = 0; i < 7; i++) {
          const x = s * (24.87 + Math.cos(i)), z = 45 + 8.54 * i;
          tree(x, ground(x, z) - .15, z, 8.9 + Math.cos(i * 1.63 + s) * 1.45, i % 3 === 2);
        }
        for (const r of [13.87, 14.86, 15.85, 16.84]) {
          trim.box(.065, .055, 28, s * r, y + .005, 72);
          grid(trim, 24, 1, (t, u) => {
            const a = t * Math.PI, d = r + (u - .5) * .065;
            return [s * d * Math.cos(a), y + .0325, 72 + s * (14 + d * Math.sin(a))];
          }, true);
        }
      }
    });

    court(library, '武汉大学 · 樱顶与老图书馆前庭', (layer, ground, tree) => {
      const paving = layer('paleGranite'), edge = layer('wtStone'), garden = layer('glaze');
      // 图书馆本身已有十二级石阶。两侧树池留出北翼的侧门、东侧留出樱园路口。
      paving.box(64.4, .47, 9.45, 0, -.173, 28.05);
      for (const s of sides) {
        paving.box(4, .47, 44.38, s * 30.2, -.193, 1.15);
        edge.box(12.9, .39, 3.34, s * 18.52, .169, 21.55);
        garden.box(12.36, .086, 2.78, s * 18.52, .377, 21.55);
        tree(s * 14.36, .39, 21.46, 5.03);
        tree(s * 22.18, .39, 21.63, 5.87);
        for (const [z, h] of [[-17, 8.71], [-7, 7.43], [8, 9.16]]) {
          const x = s * 34.46;
          tree(x, ground(x, z) - .09, z, h);
        }
        for (const x of [7.93, 28.43]) edge.box(.239, .044, 9.44, s * x, .073, 28.05);
      }

      // 东侧步道按两组建筑的变换投影到同一坐标系，绕过工学院边坡接操场。
      const relative = new THREE.Matrix4().copy(library.matrixWorld).invert().multiply(admin.matrixWorld);
      const bends = [[65, 13.4], [62.3, 26.8], [57.8, 34.95], [51, 35.82],
        [43.2, 36.62], [37.8, 39.21], [32.64, 39.56]];
      const path = new THREE.CatmullRomCurve3([V(31.92, 0, 17.1),
        ...bends.map(([x, z]) => V(x, 0, z).applyMatrix4(relative).setY(0))]);
      grid(edge, 3, 35, (u, t) => {
        const p = path.getPointAt(t), d = path.getTangentAt(t);
        const rim = u === 0 || u === 1, offset = (u < .5 ? -1 : 1) * (rim ? 1.31 : 1.11);
        const x = p.x + d.z * offset, z = p.z - d.x * offset;
        if (rim) return [x, ground(x, z) - .18, z];
        // 横坡陡处以较高一侧定标高，路肩落回原地形。末段与操场铺地接平。
        const high = Math.max(...sides.map(s => ground(p.x + d.z * s * 1.11, p.z - d.x * s * 1.11)));
        return [x, mix(high, ground(x, z), THREE.MathUtils.smoothstep(t, .87, 1)) + .15, z];
      });
    });

    court(gate, '街道口 · 老牌坊与珞珈山路', (layer, ground, tree) => {
      const pavement = layer('granite'), asphalt = layer('deck'), line = layer('enamelWhite');
      const bollards = layer('wtSash'), bands = layer('roofGold');
      const post = new THREE.CylinderGeometry(.12, .14, 1, 6);
      const band = new THREE.CylinderGeometry(.134, .134, .055, 6, 1, true);
      // 牌坊原址横跨车道。保留路面白线、抱鼓石旁的反光桩和路口花箱。
      const center = z => 1.92 * THREE.MathUtils.smoothstep(-z, 2, 13);
      const road = (x, z) => {
        const end = Math.abs(z + 2) + .44 * Math.abs(x - center(z)) + .84 * Math.sin(x * .66);
        const level = mix(.049, ground(x, z) + .066, THREE.MathUtils.smoothstep(Math.abs(z), 2, 6));
        return level - .19 * THREE.MathUtils.smoothstep(end, 15.4, 20.4);
      };
      grid(asphalt, 3, 32, (u, v) => {
        const z = mix(-23, 19, v), x = center(z) + 5.74 * (u - .5);
        return [x, road(x, z), z];
      });
      for (const s of sides) {
        grid(line, 1, 32, (u, v) => {
          const z = mix(-23, 19, v), x = center(z) + s * (2.63 + .105 * u);
          return [x, road(x, z) + .019, z];
        }, s < 0);
        for (const side of sides) {
          grid(pavement, 3, 12, (u, v) => {
            const z = side * mix(1.741, side > 0 ? 19 : 23, v);
            const x = center(z) + s * (2.86 + u * 4.31);
            return [x, road(x, z) + .063, z];
          }, side !== s);
        }
        for (const z of [-3.63, -2.5, -1.42, 1.52, 2.55, 3.67]) {
          const x = center(z) + s * 3.097, y = road(x, z) + .061;
          bollards.place(post, x, y + .333, z, 1, .67, 1);
          for (const h of [.411, .55]) bands.place(band, x, y + h, z, 1, 1, 1);
        }
      }
      for (const z of [-6.9, -4.83, -2.75, 2.65]) {
        const x = center(z) + (z > 0 ? 6.3 : 4.15), y = road(x, z);
        line.box(.64, .45, 1.16, x, y + .264, z);
        layer('glaze').place(crown, x, y + .58, z, .251, .3, .529);
      }
      for (const z of [-6.21, -11.88, -16.8]) {
        const x = center(z) - 5.21;
        tree(x, road(x, z) + .025, z, 6.62 + .49 * Math.sin(z));
      }
    });
  }
