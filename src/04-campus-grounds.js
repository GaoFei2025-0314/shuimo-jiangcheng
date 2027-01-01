  // 金银湖馆的水院伸到连廊下。沿 wpu.py 的弧形书库落地，玻璃阁用独立墩基。
  function buildWpuFooting(support, rise) {
    const shore = [[-44.3, 23.5], [-44.3, -4], [-30.9, -4], [-29.3, -1.75]];
    for (let i = 0; i <= 24; i++) {
      const a = THREE.MathUtils.degToRad(-84.19 + 149.027 * i / 24);
      shore.push([-3.829 + 24.59 * Math.sin(a), .724 - 24.59 * Math.cos(a)]);
    }
    shore.push([44, -10.08], [44, 21.4], [49, 21.4], [49, 50.6], [32.7, 50.6],
      [32.7, 81.4], [11.6, 81.4], [11.6, 79.1], [-11.8, 79.1], [-27, 69.74],
      [-39.1, 56.96], [-42.3, 46.8], [-42.3, 23.5]);
    support.geo(hullGeo(shore, rise), 0, -rise, 0);
    support.box(9.6, rise, 9.8, 35.25, -rise / 2, 30.16);
  }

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

    const grove = inkMat(.22, false, ['#44594b', '#95a483']);
    const canopy = foliage.clone();
    canopy.opacity = .91;
    canopy.color.set(0xc3d2cd);
    const plain = new THREE.Color(0xc3d2cd), spring = new THREE.Color(1.12, 1.22, .92);
    const autumn = new THREE.Color(1.45, .96, .63), winter = new THREE.Color(1.61, 1.62, 1.71);

    function court(base, name, draw, local = false) {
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
      const broadleaf = local && paperBroadleaf(layer('timber'), leaves, uv, faces);
      function tree(x, y, z, h, cedar = false) {
        if (broadleaf && !cedar) return broadleaf(x, y, z, h);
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
      draw(layer, ground, tree, grounds);
      for (const [key, part] of layers) {
        const ink = local && key === 'pineNeedles' ? grove : architectureMaterials[key];
        const mesh = part.mesh(key === 'BankGrass' ? M.bankGrass : ink, false);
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
      const sprigs = new THREE.Mesh(geometry, local ? canopy : foliage);
      if (local) sprigs.onBeforeRender = () => canopy.color.copy(plain).lerp(spring, seasonU.uSpring.value)
        .lerp(autumn, seasonU.uAutumn.value).lerp(winter, seasonU.uSnow.value);
      sprigs.userData.materialKey = 'PaperFoliage';
      grounds.add(sprigs);
      grounds.name = name;
      grounds.userData.atlasGround = local ? 'campus' : 'whu';
      if (local) return grounds;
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

    // 其余高校分布在三镇和湖区。全城只画轮廓，接近时才铺上各自的广场和树荫。
    // 地面与楼使用同一组米制坐标，+Z 指向主视面，各校树位取自总平面的大致分布。
    const washes = {
      lawn: ['BankGrass', vergeWash(.23, ['#636f50', '#b7c199']), .065],
      road: ['Path', vergeWash(.36, ['#837e71', '#d7cdb2']), .097],
      water: ['Water', vergeWash(.16, ['#446c6b', '#b2cecc']), .12],
      shore: ['WetBank', vergeWash(.19, ['#59685a', '#9da181']), .14],
      glint: ['Ripples', vergeWash(.67, ['#b1bfb2', '#eee8d6']), .15],
      stone: ['BankStone', vergeWash(.28, ['#7b7262', '#c9bca3']), .14],
      hedge: ['BankGrass', vergeWash(.13, ['#405539', '#879970']), .168]
    };

    function garden(key, name, draw) {
      const site = sites.get(key), { base } = site;
      const [west, , north, east, , south] = ATLAS_MODELS[key].bounds;
      site.createGrounds = () => court(base, name, (layer, ground, tree, group) => {
        const sheets = new Map();
        const distance = (x, z) => Math.max(west - x, x - east, north - z, z - south);
        const world = (x, z) => V(x, 0, z).applyMatrix4(base.matrixWorld);
        const dry = (x, z) => {
          const p = world(x, z);
          return onLand(p.x, p.z);
        };
        function level(x, z) {
          // 从建筑的水平基面下接场外山坡。岸边剔除越过水线的地块。
          const h = ground(x, z);
          return Math.max(h, h * THREE.MathUtils.smoothstep(distance(x, z), .25, 18));
        }
        function surface(type, nu, nv, sample) {
          if (!sheets.has(type)) sheets.set(type, { points: [], cover: [], faces: [] });
          const { points, cover, faces } = sheets.get(type), lift = washes[type][2];
          const ids = [];
          const triangle = (a, b, c) => {
            if (a < 0 || b < 0 || c < 0 || !(cover[a] || cover[b] || cover[c])) return;
            const x = points[3*a], z = points[3*a+2];
            const u = points[3*b], v = points[3*b+2], w = points[3*c], h = points[3*c+2];
            const d = (u-x)*(h-z) - (v-z)*(w-x);
            if (Math.abs(d) < .0001 || !dry((x+u+w)/3, (z+v+h)/3)) return;
            if (d > 0) faces.push(a, c, b);
            else faces.push(a, b, c);
          };
          for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
            const [x, z, alpha] = sample(i/nu, j/nv);
            const a = ids.length;
            if (dry(x, z)) {
              ids.push(cover.length);
              points.push(x, level(x, z) + lift, z);
              cover.push(alpha);
            } else ids.push(-1);
            if (j && i) {
              triangle(ids[a-nu-2], ids[a-nu-1], ids[a-1]);
              triangle(ids[a-1], ids[a-nu-1], ids[a]);
            }
          }
        }
        // 路幅可在起、终点独立淡出，保留场内的台阶接缝。
        function way(x, z, u, v, width, fade = 0, type = 'road') {
          const len = Math.hypot(u-x, v-z), cols = Math.max(4, Math.ceil(width/5));
          surface(type, cols, Math.max(4, Math.ceil(len/5)), (s, t) => {
            const k = (s-.5) * width / len;
            const ends = Math.min(1, fade & 1 ? t*5 : 1, fade & 2 ? (1-t)*5 : 1);
            return [mix(x,u,t) + (z-v)*k, mix(z,v,t) + (u-x)*k,
              ends * (s === 0 || s === 1 ? .42 : .94)];
          });
        }
        function oval(type, x, z, rx, rz, inner = 0, start = 0, end = 2*Math.PI) {
          const small = Math.max(rx,rz) < 9;
          const n = small ? 2 : Math.max(2, Math.ceil((1-inner)*Math.max(rx,rz)/5));
          surface(type, small ? 12 : 48, n, (u, v) => {
            const a = mix(start,end,u), r = mix(inner,1,v);
            return [x + Math.cos(a)*rx*r, z + Math.sin(a)*rz*r, v === 1 && small ? 0 : .93];
          });
        }
        function lawn(x, z, rx, rz) {
          surface('lawn', 48, 18, (u, v) => {
            const a = u*2*Math.PI, r = v*(1 + .034*Math.sin(7*a) + .054*Math.cos(5*a));
            const dx = x + Math.cos(a)*rx*r, dz = z + Math.sin(a)*rz*r;
            const alpha = (.55 + .09*Math.sin(dx*.179+dz*.285)) *
              (1-THREE.MathUtils.smoothstep(v,.57,1)) * THREE.MathUtils.smoothstep(distance(dx,dz),0,7);
            return [dx, dz, alpha];
          });
        }
        // Each section gives the two banks at one local x. The last few
        // metres of open water disappear into the paper beyond the study.
        function inlet(sections, open = false) {
          for (let i = 1; i < sections.length; i++) {
            const [x0, n0, s0] = sections[i-1], [x1, n1, s1] = sections[i];
            const depth = Math.max(s0-n0, s1-n1);
            const nx = Math.max(2, Math.ceil((x1-x0)/5));
            const edge = (x, t, upper) => mix(upper ? n0 : s0, upper ? n1 : s1, t)
              + .67*Math.sin(x*.47) + .31*Math.cos(x*.73);
            const tint = x => {
              const end = sections.at(-1)[0];
              if (open === 'lake') return THREE.MathUtils.smoothstep(x, sections[0][0], sections[0][0]+59) *
                (1-THREE.MathUtils.smoothstep(x, end-38, end));
              return open ? 1-THREE.MathUtils.smoothstep(x, end-52, end) : 1;
            };
            surface('water', nx, Math.ceil(depth/4), (u, v) => {
              const x = mix(x0,x1,u), z = mix(edge(x,u,true), edge(x,u,false), v);
              const a = .93 - .21*Math.sin(v*Math.PI) + .035*Math.sin(z*1.34);
              return [x, z, a*tint(x)];
            });
            for (const upper of [true, false]) {
              surface('shore', nx, 3, (u, v) => {
                const x = mix(x0,x1,u), offset = (v-.47)*(upper ? 6 : -6);
                return [x, edge(x,u,upper) + offset, Math.sin(v*Math.PI)*.58*tint(x)];
              });
            }
            for (let j = 0; j < nx; j++) {
              const t = (j+.5)/nx, x = mix(x0,x1,t);
              const n = edge(x,t,true), s = edge(x,t,false);
              if (s-n < 16) continue;
              const z = mix(n,s,.51+.32*Math.sin(x*2.67+i));
              surface('glint', 4, 1, (u, v) => [
                x + (u-.5)*(6+4*Math.cos(x)), z + .51*v - .46*u, Math.sin(Math.PI*u)*.46*tint(x)
              ]);
            }
          }
        }
        function islet(x, z) {
          const p = [], faces = [], size = 24;
          for (const [r, h] of [[1,-.55], [.99,.42], [.89,.77], [.65,1.1]]) {
            for (let i = 0; i < size; i++) {
              const a = i*2*Math.PI/size;
              const d = r*(1+.14*Math.cos(a*3)+.05*Math.sin(7*a));
              const n = p.length/3, j = i === size-1 ? n-size+1 : n+1;
              p.push(x + Math.cos(a)*d*12.5, h, z + Math.sin(a)*d*18);
              if (n >= size) faces.push(n-size,n,j-size, j-size,n,j);
            }
          }
          p.push(x, 1.18, z);
          for (let i = 0; i < size; i++) faces.push(4*size, 3*size+(i+1)%size, 3*size+i);
          const g = new THREE.BufferGeometry();
          g.setAttribute('position', new THREE.Float32BufferAttribute(p,3));
          g.setIndex(faces);
          g.computeVertexNormals();
          layer('BankGrass').geo(g,0,0,0);
          for (const [dx,dz,h] of [[-3,-6,9],[3,-4,7],[-1,1,11],[5,1,6],[-3,7,7]])
            tree(x+dx, .61, z+dz, h);
        }
        function plant(x, z, h, cedar = false) {
          if (distance(x,z) < .31*h || !dry(x,z)) return;
          for (const s of sides) if (!dry(x+s*h*.67,z) || !dry(x,z+s*h*.67)) return;
          const y = ground(x, z);
          tree(x, y - .1, z, h + level(x,z)-y, cedar);
          surface('hedge', 10, 2, (u, v) => {
            const angle = u*2*Math.PI;
            const r = h*v*(.49+.09*Math.sin(angle*3+x));
            return [x + h*.07 + Math.cos(angle)*r, z + Math.sin(angle)*r*.79, .8*(1-v)];
          });
        }
        function row(x, z, u, v, count, h, cedar = false) {
          for (let i = 0; i < count; i++) {
            const t = i/(count-1), a = i*2.635 + x - z;
            plant(mix(x,u,t) + .47*Math.cos(a), mix(z,v,t) + .41*Math.sin(a),
              h*(1+.15*Math.sin(i*2.27+x+z)), cedar);
          }
        }
        draw({ lawn, way, oval, inlet, islet, plant, row });
        for (const [type, { points, cover, faces }] of sheets) {
          if (!faces.length) continue;
          const geometry = new THREE.BufferGeometry();
          geometry.setAttribute('position', new THREE.Float32BufferAttribute(points, 3));
          geometry.setAttribute('vergeCover', new THREE.Float32BufferAttribute(cover, 1));
          geometry.setIndex(faces);
          geometry.computeVertexNormals();
          const [material, ink] = washes[type];
          const mesh = new THREE.Mesh(geometry, ink);
          mesh.renderOrder = Object.keys(washes).indexOf(type) - 9;
          mesh.userData.materialKey = material;
          group.add(mesh);
        }
      }, true);
    }

    garden('cugmuseum', '地大 · 博物馆前林荫路', ({ lawn, way, row, plant }) => {
      lawn(-6, 0, 107, 99);
      way(-94, 32, 92, 61, 13, 3);
      way(-66, 27, 63, 27, 7, 3);
      way(15, 26, 14, 49, 21);
      way(48, 47, 48, -79, 7, 2);
      row(-52, 20, -52, -49, 8, 12);
      row(-78, 46, 66, 69, 16, 10);
      row(56, -40, 56, 38, 9, 12, true);
      row(-27, -29, 37, -29, 7, 9);
      plant(-39, 33, 7);
      plant(35, 38, 6);
    });
    garden('whut', '武汉理工 · 南湖图书馆环路', ({ lawn, way, row }) => {
      lawn(0, 1, 149, 146);
      for (const s of sides) {
        way(76*s, -92, 76*s, 97, 10, 3);
        way(-78, 74*s, 78, 74*s, 9);
        row(s*87, -66, s*87, 73, 13, 11, true);
        row(s*22, 67, s*65, 67, 7, 6);
        row(s*17, 83, s*66, 83, 6, 10);
        row(s*19, 95, s*60, 95, 5, 12);
      }
      way(0, 58, 0, 124, 21, 2);
      row(-60, -63, 61, -63, 15, 11);
    });
    garden('zuel', '中南财经政法 · 波澜广场', ({ lawn, way, oval, row }) => {
      lawn(-3, 9, 133, 154);
      way(12, 60, 12, 94, 26);
      way(-69, 61, 84, 87, 9, 3);
      way(69, -103, 69, 103, 11, 3);
      oval('road', -3, 117, 39, 31, .7, Math.PI, 2*Math.PI);
      oval('hedge', -3, 117, 25, 19, 0, Math.PI, 2*Math.PI);
      row(-65, -57, -67, 69, 13, 13);
      row(-52, 72, -26, 82, 4, 8);
      row(33, 68, 54, 71, 4, 7);
      row(82, -83, 82, 61, 14, 12);
      row(-31, -68, 54, -68, 10, 10, true);
    });
    garden('hzau', '华中农业 · 狮子山主楼前道', ({ lawn, way, row }) => {
      lawn(0, 0, 214, 167);
      way(-184, 65, 185, 65, 10, 3);
      way(-177, -63, 186, -63, 7, 3);
      way(0, 55, 0, 171, 27, 2);
      for (const s of sides) {
        way(s*116, -91, s*116, 96, 7, 3);
        row(s*26, 77, s*153, 77, 13, 11);
        row(s*28, 86, s*110, 86, 8, 10);
        row(s*23, 94, s*23, 140, 6, 10, true);
        row(s*108, -40, s*108, 46, 9, 14);
        row(s*136, -94, s*136, 52, 12, 16);
      }
      row(-110, -76, 113, -76, 18, 15);
      row(-87, -89, 97, -89, 16, 12, true);
    });
    garden('hust', '华中科技 · 南一楼前林荫大道', ({ lawn, way, row, plant }) => {
      lawn(-2, 3, 249, 206);
      way(-6, 39, -6, 204, 36, 2);
      way(-189, -55, 180, -55, 11, 3);
      way(-139, 48, 145, 48, 6, 3);
      way(-166, 37, -166, 168, 7, 3);
      for (const s of sides) {
        row(s*34 - 6, 61, s*34 - 6, 164, 11, 12);
        row(s*51 - 6, 59, s*50 - 6, 135, 8, 16);
        row(s*65, 59, s*142, 59, 9, 13);
        row(s*83, 77, s*142, 77, 7, 15, true);
        row(s*127, -37, s*127, 34, 7, 14);
        row(s*14, -69, s*148, -69, 12, 16);
        row(s*21, -104, s*105, -104, 9, 14);
        plant(s*15-6, 74, 6);
      }
    });
    garden('hifa', '湖北美院 · 昙华林馆前小院', ({ lawn, way, row, plant }) => {
      lawn(0, 6, 72, 53);
      way(-51, 28, 47, 28, 7, 3);
      way(-18, 26, -19, 64, 9, 2);
      row(18, 34, 34, 32, 3, 8);
      row(-43, -8, -44, 18, 4, 10);
      row(42, -17, 42, 12, 5, 8);
      plant(-30, 37, 7);
      plant(-3, 46, 5);
    });
    garden('jhun', '江汉大学 · 东阶与圆形广场', ({ lawn, way, oval, row }) => {
      lawn(0, 7, 125, 140);
      way(-91, 69, 92, 69, 37, 3);
      way(0, 49, 0, 127, 47, 2);
      oval('stone', 0, 78, 17, 17, .77);
      oval('stone', 0, 78, 4, 4);
      way(-19, -60, 0, -60, 22);
      way(-1, -44, -1, -103, 28, 2);
      for (const s of sides) {
        way(52*s, -75, 52*s, 70, 12, 1);
        row(68*s, -43, 68*s, 40, 9, 11);
        row(81*s, -36, 81*s, 35, 7, 13, true);
        row(33*s, 95, 51*s, 95, 4, 6);
        row(21*s, -50, 56*s, -50, 5, 9);
      }
    });
    garden('whcm', '武汉音乐 · 展演楼前草坪', ({ lawn, way, row, plant }) => {
      lawn(-15, 32, 81, 104);
      way(-19, 24, -19, 41, 39);
      way(-38, 29, -38, 107, 4, 2);
      way(2, 28, 2, 107, 5, 2);
      way(-19, 43, -19, 107, 28, 2, 'lawn');
      row(-32, 45, -32, 90, 7, 8);
      row(45, -24, 46, 18, 5, 11);
      row(9, 40, 9, 78, 6, 8, true);
      plant(-23, 55, 6);
      plant(-27, 60, 7);
    });
    garden('hubu', '湖北大学 · 沙湖馆前步道', ({ lawn, way, oval, row }) => {
      lawn(7, 13, 123, 143);
      way(-53, -37, 91, -37, 9, 3);
      way(-52, -63, -52, 96, 7, 3);
      way(-11, 65, -11, 119, 28, 2);
      way(-50, 79, 97, 79, 9, 2);
      oval('road', 31, 100, 25, 19, .7);
      oval('hedge', 31, 100, 15, 10);
      row(-62, -24, -62, 72, 11, 12);
      row(-31, -49, 63, -49, 11, 12);
      row(78, -24, 78, 58, 9, 11);
      row(-37, 87, -37, 117, 5, 8, true);
    });
    garden('ccnu', '华中师大 · 桂中路林荫道', ({ lawn, way, oval, row }) => {
      lawn(-6, 5, 129, 154);
      way(-94, 51, 94, 51, 10, 3);
      way(0, 39, 0, 79, 15);
      oval('road', 0, 90, 21, 21);
      oval('stone', 0, 90, 13, 13, .76);
      oval('water', 0, 90, 9.5, 9.5);
      for (const s of sides) {
        way(0, 90, 63*s, 90, 9, 2);
        row(s*17, 61, s*62, 61, 7, 9);
        row(s*27, 74, s*62, 74, 5, 11);
        row(s*58, -32, s*58, 36, 8, 13);
        row(s*73, -49, s*73, 47, 9, 14);
        row(s*13, -41, s*47, -41, 4, 12);
      }
    });
    garden('hbut', '湖北工业 · 图书馆东广场', ({ lawn, way, row }) => {
      lawn(0, 0, 144, 125);
      way(51, 0, 127, 0, 43, 2);
      way(-62, -75, -62, 78, 8, 3);
      for (const s of sides) {
        way(-78, s*64, 96, s*64, 9, 3);
        way(80, s*17, 80, s*67, 11);
        row(-48, s*73, 52, s*73, 11, 10);
        row(72, s*31, 72, s*56, 4, 8, true);
      }
      row(-72, -46, -72, 54, 10, 12);
    });
    garden('scuec', '中南民族 · 双子塔前半圆广场', ({ lawn, way, oval, row }) => {
      lawn(0, 15, 158, 145);
      way(-114, -69, 113, -69, 8, 3);
      way(-83, 72, 85, 72, 12, 3);
      oval('road', 0, 64, 47, 46, 0, 0, Math.PI);
      oval('stone', 0, 64, 50, 49, .94, 0, Math.PI);
      way(0, 65, 0, 135, 13, 2);
      for (const s of sides) {
        way(s*99, -75, s*99, 100, 10, 3);
        row(s*112, -45, s*112, 68, 11, 12);
        row(s*65, 82, s*65, 112, 5, 8);
        row(s*57, 81, s*57, 100, 3, 7, true);
        oval('hedge', 0, 64, 35, 33, .66, s > 0 ? .19 : 1.98, s > 0 ? 1.16 : Math.PI-.19);
      }
    });

    garden('wpu', '武汉轻工 · 金银湖馆前水院', ({ lawn, way, inlet, row }) => {
      lawn(0, 0, 147, 143);
      // 北门通向校园，弧形书库朝南，东侧玻璃阁单独立在水面上。
      inlet([[-94,37,37], [-92,18,55], [-85,11,69], [-72,9,77], [-50,8,80],
        [-34,8,80], [3,7,81], [38,8,82], [58,11,78], [70,16,68], [76,26,51], [78,34,34]]);
      way(-110, -3, 107, -4, 9, 3);
      way(-95, 87, 78, 87, 7, 3);
      way(-52, -5, -52, -65, 14);
      way(-51, -63, -18, -93, 15, 2);
      row(-86, -23, -63, -57, 5, 11);
      row(64, -58, 64, -13, 6, 10);
      row(85, 5, 86, 65, 8, 10);
      row(-101, 13, -99, 60, 6, 12);
      row(-57, 94, 62, 94, 10, 8);
    });
    garden('hbtcm', '湖北中医药 · 知书广场', ({ lawn, way, row }) => {
      lawn(0, 7, 136, 149);
      way(-70, -59, 70, -59, 7);
      way(-90, 95, 90, 95, 9, 3);
      way(0, 50, 0, 104, 72);
      way(0, 90, 0, 140, 19, 2);
      for (let i = -5; i <= 5; i++) way(6*i, 51, 6*i, 103, .55, 0, 'stone');
      for (let j = 1; j <= 6; j++) way(-36, 51+8*j, 36, 51+8*j, .54, 0, 'stone');
      for (const s of sides) {
        way(70*s, -61, 70*s, 81, 7, 2);
        row(81*s, -42, 81*s, 59, 11, 12);
        row(44*s, 59, 45*s, 85, 4, 9, true);
        row(16*s, 112, 61*s, 112, 6, 8);
      }
      row(-55, -71, 57, -71, 12, 12);
    });
    garden('wsi', '武汉体育 · 远志路和田径场南弯', ({ lawn, way, oval, row }) => {
      lawn(0, -7, 157, 146);
      way(-114, 58, 114, 58, 13, 3);
      way(0, 42, 0, 56, 83);
      way(-86, -69, 88, -69, 31, 3, 'stone');
      for (const s of sides) {
        row(83*s, -35, 83*s, 32, 9, 10);
        row(23*s, 70, 85*s, 70, 8, 10);
      }
      oval('road', -98, 58, 13, 13);
      oval('hedge', -98, 58, 8, 8);
      row(-59, -50, 54, -50, 13, 8);
    });
    garden('wtu', '武汉纺织 · 南湖图书馆林带', ({ lawn, way, row, plant }) => {
      lawn(-7, 4, 109, 108);
      way(-50, -91, -50, 83, 9, 3);
      way(49, -76, 49, 86, 8, 3);
      way(-65, 58, 69, 58, 9, 3);
      way(0, 39, 0, 83, 10, 2);
      for (const s of sides) {
        row(11*s, 47, 35*s, 47, 4, 7);
        row(59*s, -29, 59*s, 40, 8, 12);
        row(9*s, -41, 37*s, -41, 4, 8);
      }
      row(-37, 67, -10, 67, 5, 9);
      plant(24, 68, 11);
    });
    garden('wust', '武汉科技 · 沁湖体育馆绕场步道', ({ lawn, way, row }) => {
      lawn(3, 4, 122, 187);
      for (const s of sides) {
        way(s*60, -84, s*60, 95, 10, 3);
        row(s*72, -75, s*72, 75, 15, 10);
        row(s*30, -78, s*48, -78, 3, 6);
        row(s*26, 92, s*45, 92, 4, 6);
      }
      way(0, -71, 0, -103, 49, 2);
      way(0, 82, 0, 124, 37, 2);
      way(-72, -91, 82, -91, 10, 3);
      way(-78, 104, 68, 104, 9, 3);
      row(84, -54, 84, 70, 12, 9, true);
    });
    garden('hue', '湖北二师 · 南广场和北庭', ({ lawn, way, row }) => {
      lawn(2, 1, 149, 145);
      way(4, 63, 4, 87, 133);
      way(3, 84, 3, 137, 17, 2);
      way(4, -43, 4, -80, 49, 2);
      for (const s of sides) {
        row(4+s*77, -61, 4+s*77, 70, 13, 10);
        row(4+s*91, -53, 4+s*91, 73, 12, 9);
        row(4+s*18, 94, 4+s*51, 94, 5, 9);
        row(4+s*15, 106, 4+s*55, 106, 6, 6, true);
        row(4+s*34, -54, 4+s*64, -54, 5, 7);
      }
      way(-97, -78, 105, -78, 8, 3);
    });
    garden('hbue', '湖北经济 · 香帅楼前斜向步道', ({ lawn, way, row }) => {
      lawn(1, -3, 103, 104);
      way(-86, 28, 9, -67, 13, 3);
      way(-16, 74, 69, -13, 11, 3);
      way(-38, 23, 28, 23, 17, 1);
      way(20, -77, 78, -20, 9, 3);
      row(-72, 0, -4, -68, 9, 12);
      row(-38, 4, -7, -27, 5, 8, true);
      row(21, -64, 68, -17, 6, 10);
      row(51, 19, 14, 56, 6, 8);
    });
    garden('wbu', '武汉商学院 · 游泳馆湖畔露台', ({ lawn, way, inlet, islet, row }) => {
      lawn(0, 0, 151, 128);
      inlet([[53,0,0],[56,-31,24],[67,-48,36],[87,-58,35],
        [126,-66,32],[155,-57,38],[187,-64,37],[221,-60,36]], true);
      islet(99, -25);
      way(-68, -71, -68, 80, 9, 3);
      way(-85, -56, 76, -56, 9, 3);
      way(-65, 52, 61, 52, 9);
      way(61, 52, 148, 52, 12, 2);
      way(-74, -3, -55, -3, 36);
      row(-84, -55, -84, 57, 12, 10);
      row(-54, -69, 48, -69, 11, 12);
      row(-55, 63, 45, 63, 10, 10);
      row(68, 42, 120, 42, 7, 9);
    });
    garden('whxy', '武汉学院 · 图书馆前方庭', ({ lawn, way, inlet, row }) => {
      lawn(0, 6, 126, 151);
      inlet([[-107,-97,-97],[-102,-125,-86],[-80,-126,-77],[-42,-123,-75],[-22,-136,-65],
        [16,-131,-62],[38,-117,-61],[66,-98,-47],[86,-103,-12],[95,-88,15],
        [104,-70,18],[106,-56,-9],[121,-57,-42],[127,-50,-50]], 'lake');
      way(0, 46, 0, 99, 91);
      way(-94, 82, 91, 82, 9, 3);
      way(0, 99, 0, 130, 47, 2);
      for (let k = 1; k <= 4; k++) way(-43, 47+k*12, 43, 47+k*12, .82, 0, 'stone');
      for (const s of sides) {
        way(s*18, 47, s*18, 98, .79, 0, 'stone');
        way(s*50, -27, s*50, 83, 7);
        row(s*63, -45, s*63, 68, 12, 12);
        row(s*74, -23, s*74, 40, 7, 9);
        row(s*33, 55, s*41, 55, 3, 4.3, true);
        row(s*21, -55, s*48, -55, 4, 9);
      }
    });
    garden('wdu', '武汉东湖 · 体育馆西侧林带', ({ lawn, way, row }) => {
      lawn(-17, 0, 121, 138);
      way(-48, -67, -48, 81, 8, 3);
      way(49, -66, 49, 80, 9, 3);
      way(-102, 80, 87, 80, 14, 3);
      way(0, 63, 0, 76, 49);
      for (let i = 0; i <= 3; i++) row(-58-i*10, -13, -57-i*10, 52, 8, i%2 ? 9 : 11);
      row(59, -52, 59, 60, 12, 11);
      row(-28, -56, 29, -56, 6, 10);
    });
    garden('wids', '武汉设计工程 · 图书馆前圆形花砖', ({ lawn, way, oval, row }) => {
      lawn(-5, 8, 114, 160);
      way(-78, -61, 81, -61, 13, 3);
      way(-36, -77, -36, 103, 8, 3);
      way(40, -55, 40, 18, 8);
      way(-43, 111, 53, 46, 8, 3);
      for (const [x, z, radius] of [[29, 50, 20], [19, 68, 22], [0, 82, 21]]) {
        oval('road', x, z, radius, radius);
        for (const k of [.34, .66, .92]) oval('stone', x, z, k*radius, k*radius, 1-.97/(k*radius));
      }
      way(-19, 52, -19, 79, 16);
      row(-48, -29, -48, 72, 10, 11, true);
      row(60, -26, 63, 34, 7, 9);
      row(-26, -49, 29, -49, 6, 7);
      row(-24, 104, -61, 79, 5, 9);
    });
    garden('wit', '武汉工程 · 流芳校区交错园路', ({ lawn, way, row }) => {
      lawn(-15, 6, 138, 108);
      way(-79, -39, 53, -39, 8);
      way(-77, -57, -77, 68, 7, 3);
      way(51, -56, 51, 84, 8, 3);
      way(-80, 19, 54, 19, 7);
      way(-77, 57, 55, 57, 6);
      for (const [x, u] of [[-75, -52],[-69, -5],[-29,-44],[-15, -30],[4,-9],[20,26],[42,43]]) {
        way(x, 57, u, 20, 4.2);
      }
      for (const x of [-63,-38,-14,14,37]) way(x, 20, x, 57, 3);
      row(-63, 66, 33, 66, 11, 7);
      row(-88, -34, -88, 52, 11, 11);
      row(62, -54, 62, 59, 12, 11);
      row(-59, -48, 42, -48, 10, 10);
    });
  }
