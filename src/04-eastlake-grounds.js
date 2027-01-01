  // 校园与东湖共用分叉树干和三簇透光的纸叶。每个场地合并绘制。
  function paperBroadleaf(wood, leaves, uv, faces) {
    const limb = new THREE.CylinderGeometry(.564, 1, 1, 3, 1, true);
    function branch(a, b, radius) {
      const dir = b.clone().sub(a);
      const stretch = V(radius, dir.length(), radius);
      const turn = new THREE.Quaternion().setFromUnitVectors(UP, dir.normalize());
      wood.push(limb, new THREE.Matrix4().compose(a.clone().lerp(b, .5), turn, stretch));
    }
    return function tree(x, y, z, h) {
      const phase = x * 1.38 + z * .73;
      const knot = V(x + h * .049 * Math.sin(phase), y + h * (.318 + .071 * Math.sin(phase)),
        z + h * .054 * Math.cos(phase));
      branch(V(x, y - .052 * h, z), knot, h * .041);
      for (let i = 0; i < 3; i++) {
        const a = phase + 2.094 * i, r = h * (.18 + .064 * Math.cos(1.37 * a));
        const tip = V(x + r * Math.cos(a), y + h * (.614 + .105 * Math.sin(a)), z + r * Math.sin(a));
        const bend = knot.clone().lerp(tip, .49).add(V(.058 * h * Math.cos(3 * a), 0, .053 * h * Math.sin(3 * a)));
        branch(knot, bend, h * .024);
        branch(bend, tip, h * .016);
        for (let j = 0; j < 9; j++) {
          const t = a + 2.4 * j, along = Math.cos(t), sideways = Math.sin(t);
          const spread = h * (.311 + .047 * Math.cos(1.73 * j));
          const lean = .63 * spread * Math.sin(t * 1.7);
          const k = leaves.length / 3;
          for (const [u, v] of [[0,0],[1,0],[1,1],[0,1]]) {
            leaves.push(tip.x + along * u * spread - sideways * v * lean,
              tip.y + h * (.353 * v - (.083 + .109 * Math.sin(t * 2)) * u - .051),
              tip.z + sideways * u * spread + along * v * lean);
            uv.push(u, v);
          }
          faces.push(k, k+1, k+2, k, k+2, k+3);
        }
      }
    };
  }

  function eastlakeTrees(group, wood, ground, cherry = false) {
    const leaves = [], uv = [], faces = [], soil = new Acc();
    const broadleaf = paperBroadleaf(wood, leaves, uv, faces);
    function rootShade(x, y, z, h) {
      const points = [V(x, y + .017 * h, z)], indices = [];
      const under = ground(x, z);
      for (let i = 0; i < 7; i++) {
        const angle = 2 * Math.PI * i / 7, r = (.45 + .113 * Math.sin(i * 2.4 + z)) * h;
        const u = x + Math.cos(angle) * r, v = z + Math.sin(angle) * r * .86;
        points.push(V(u, y + (ground(u, v) ?? under) - under + .009 * h, v));
        indices.push(0, (i + 1) % 7 + 1, i + 1);
      }
      const root = new THREE.BufferGeometry().setFromPoints(points).setIndex(indices);
      root.computeVertexNormals();
      root.setAttribute('vergeCover', new THREE.Float32BufferAttribute([.93,0,0,0,0,0,0,0], 1));
      soil.geo(root, 0, 0, 0);
    }
    function tree(x, y, z, h) {
      rootShade(x, y, z, h);
      broadleaf(x, y, z, h);
    }
    function finish() {
      const roots = soil.mesh(vergeWash(.38, ['#665e4a','#91886d']), false);
      roots.userData.materialKey = 'BankGrass';
      group.add(roots);
      const leaf = new THREE.BufferGeometry();
      leaf.setAttribute('position', new THREE.Float32BufferAttribute(leaves, 3));
      leaf.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      leaf.setIndex(faces);
      leaf.computeVertexNormals();
      const wash = new THREE.MeshBasicMaterial({
        map: laneFoliage, transparent: true, depthWrite: false, alphaTest: .065,
        color: 0xc3d2cd, side: THREE.DoubleSide, fog: true
      });
      const mesh = new THREE.Mesh(leaf, wash);
      if (cherry) {
        const plain = wash.color.clone(), blossom = new THREE.Color(1.96, 1.31, 1.86);
        const autumn = new THREE.Color(1.31, .94, .72), snow = new THREE.Color(1.53, 1.52, 1.81);
        mesh.onBeforeRender = () => wash.color.copy(plain).lerp(blossom, seasonU.uSpring.value)
          .lerp(autumn, seasonU.uAutumn.value).lerp(snow, seasonU.uSnow.value);
      }
      mesh.userData.materialKey = 'PaperFoliage';
      group.add(mesh);
    }
    return { tree, finish };
  }

  // 前景台地的边界顺着沙盘地形调整。入口、方亭和塔坪仍按建筑局部米制坐标。
  function buildEastlakeGrounds(sites) {
    const sides = [-1, 1], mix = THREE.MathUtils.lerp, smooth = THREE.MathUtils.smoothstep;
    function patch(columns, rows, point) {
      const grid = new THREE.PlaneGeometry(1, 1, columns - 1, rows - 1);
      const pos = grid.attributes.position;
      for (let i = 0; i < pos.count; i++) pos.setXYZ(i, ...point(i % columns, Math.floor(i / columns)));
      grid.computeVertexNormals();
      return grid;
    }
    function garden(key, name, draw) {
      const base = sites.get(key).base, group = new THREE.Group(), layers = new Map();
      const inks = { Path: M.bankPath, BankStone: M.bankStone, BankGrass: M.bankGrass };
      function layer(mat) {
        if (!layers.has(mat)) layers.set(mat, new Acc());
        return layers.get(mat);
      }
      const canopy = eastlakeTrees(group, layer('timber'), ground, key === 'sakurapagoda');
      function ground(x, z) {
        const p = V(x, 0, z).applyMatrix4(base.matrixWorld);
        const top = plantingSurface(p.x, p.z);
        return top === null ? null : (top - base.position.y) / base.scale.y;
      }
      draw({ base, group, ground, layer, tree: canopy.tree });
      for (const [mat, part] of layers) {
        const mesh = part.mesh(inks[mat] || architectureMaterials[mat], false);
        if (!inks[mat]) {
          const p = mesh.geometry.attributes.position;
          const light = new Uint8Array(p.count);
          for (let i = 0; i < p.count; i++) light[i] = Math.min(255, 207 + 7 * Math.max(0, p.getY(i)));
          mesh.geometry.setAttribute('skyVisibility', new THREE.BufferAttribute(light, 1, true));
        }
        mesh.userData.materialKey = mat;
        group.add(mesh);
      }
      canopy.finish();
      group.name = name;
      group.userData.atlasGround = 'eastlake';
      group.position.copy(base.position);
      group.quaternion.copy(base.quaternion);
      group.scale.copy(base.scale);
      scene.add(group);
    }

    garden('sakurapagoda', '东湖樱花园 · 花坡与五重塔石坪', ({ base, group, ground, layer, tree }) => {
      const stone = layer('BankStone'), cap = layer('Path');
      // 现场的方形铺地大于白栅围出的塔坪。四边留出相通的环道，避开栅内四组踏步。
      const rim = [[-11.29,-11.28],[11.29,-11.28],[11.29,10.61],[-7.05,10.61],[-11.29,5.04]];
      const perimeter = new THREE.Shape(rim.map(([x, z]) => new THREE.Vector2(x, -z)));
      const pad = 8.26;
      perimeter.holes.push(new THREE.Path([[-pad, -pad], [pad, -pad], [pad, pad], [-pad, pad]]
        .map(([x, z]) => new THREE.Vector2(x, z))));
      const edge = new THREE.ExtrudeGeometry(perimeter, { depth: 3.9, bevelEnabled: false });
      stone.geo(edge.rotateX(-Math.PI / 2), 0, -3.889, 0);
      cap.geo(new THREE.ShapeGeometry(perimeter).rotateX(-Math.PI / 2), 0, .022, 0);

      // 沙盘的登台石阶放大了高差。把外圈土坡消隐到原山肩，在石阶东缘前收住。
      if (typeof moshanStair !== 'undefined') {
        const { rows } = moshanStair, apron = rows[0].p.x + 3.34;
        const m = base.matrixWorld.elements;
        const xs = [-37,-31,-26,-21,-17,-14,-11.4,-9,-7,-4,0,4,7,9,11.4,13,15,17.6,21,25,29,34,39,44];
        const zs = [-45,-40,-35,-31,-27,-23,-20,-17,-14,-12,-11.4,-9,-6,-3,0,.3,.58,.74,.85,.92,.97,1];
        const slope = patch(xs.length, zs.length, (i, j) => {
          const x = xs[i], limit = (apron - m[12] - m[0] * x) / m[8];
          const z = zs[j] > 0 ? limit * zs[j] : zs[j];
          const old = ground(x, z) - .09;
          const d = Math.hypot(Math.max(0, Math.abs(x) - 11.3), Math.max(0, Math.abs(z + .33) - 10.95));
          const length = 26 + 3.1 * Math.sin(.12 * x - .06 * z);
          const edge = smooth(limit - z, 0, Math.max(1.15, limit - 10.6));
          const blend = edge * (1 - smooth(d, 0, length));
          const terrace = -.29 - .29 * d + .34 * Math.sin(d * .37) * Math.sin(x * .35);
          return [x, old + Math.max(0, terrace - old) * blend, z];
        });
        slope.applyMatrix4(base.matrixWorld);
        attachHillFlow(slope);
        registerPlantingSurface(slope);
        slope.applyMatrix4(base.matrixWorld.clone().invert());
        const bank = new THREE.Mesh(slope, M.hill);
        bank.userData.materialKey = 'Hills';
        group.add(bank);

        // 对准最接近塔坪标高的主阶平台。最上级压住石阶压边，反向补两级降至平台。
        const landings = rows.slice(1).flatMap(({ p }, i) => rows[i].p.y === p.y ?
          [p.clone().lerp(rows[i].p, .5)] : []);
        const top = landings.sort((a, b) => Math.abs(a.y - base.position.y) - Math.abs(b.y - base.position.y))[0];
        const lip = base.worldToLocal(top.clone().add(V(3.23, .25, 0)));
        const east = V(1, 0, 0).applyQuaternion(base.quaternion.clone().invert());
        const rail = V(-east.z, 0, east.x);
        const stairEnd = V(-4.74, 0, 10.04);
        const turn = lip.clone().addScaledVector(east, .58);
        const steps = Math.ceil(lip.y / .166);
        const across = V(turn.z - stairEnd.z, 0, stairEnd.x - turn.x).normalize();
        function section(p, t = 0) {
          const axis = rail.clone().lerp(across, t).normalize();
          return sides.map(s => [p.x + s * .683 * axis.x, -p.z - s * .683 * axis.z]);
        }
        let first = section(lip.clone().addScaledVector(east, -1.26));
        function tread(p, y, t = 0) {
          const last = section(p, t);
          const outline = [first[0], first[1], last[1], last[0]];
          stone.geo(hullGeo(outline, y + 1.47), 0, -1.47, 0);
          if (t) {
            const tape = patch(2, 2, (i,j) => {
              const a = last[i], b = first[i], f = j * .126;
              return [mix(a[0],b[0],f), y + .014, -mix(a[1],b[1],f)];
            });
            cap.geo(tape, 0, 0, 0);
          }
          first = last;
        }
        tread(lip.clone().addScaledVector(east, -.96), lip.y - .34);
        tread(lip.clone().addScaledVector(east, -.65), lip.y - .17);
        for (let i = 0; i < steps; i++) {
          tread(turn.clone().lerp(stairEnd, (i + 1) / steps), lip.y * (1 - i / steps), Math.min(1, (i + 1) / 3));
        }
      }
      for (const [x, z, h] of [
        [-14.3,5.2,6.4],[-17.8,-1.6,7.8],[-13.1,-6.7,5.6],[-15,-12.8,8.4],
        [-8.4,-14.1,6.5],[-3.8,-16.6,6.8],[2.9,-13.2,4.6],[9.5,-15.3,7.1],
        [15.7,-10.4,5.9],[18.9,-2.8,7.7],[13.9,2.2,6.4],[15.4,7.4,4.8]
      ]) tree(x, ground(x, z), z, h);
    });

    garden('changtian', '听涛景区 · 长天楼前草坪与湖径', ({ group, ground, layer, tree }) => {
      const grass = layer('BankGrass'), walk = layer('Path');
      for (const s of sides) {
        walk.box(4.2, .1, 16.5, s * 35.659, .004, 14.46);
        grass.box(13.86, .114, 14.38, s * 26.27, .006, 14.32);
        grass.box(3.87, .098, 14.92, s * 40.08, .019, 14.17);
        grass.box(20.39, .1, 10.77, s * 30.05, .021, -13.97);
      }
      // 草坪外缘逐列探测湖岸，退让护坡。两端收窄，外缘淡入原地面。
      const xs = [-73,-68,-60,-52,-48,-42,-37,-33,-27,-20,-13,-6,0,6,13,20,27,33,37,42,48,52,60,68,73];
      const bend = x => .005 * Math.max(0, Math.abs(x) - 42) ** 2;
      const lawn = x => 26.23 + bend(x);
      function shore(x) {
        let z = 33;
        while (z < 65 && ground(x, z + 1) !== null) z++;
        return z - 1.55;
      }
      const ends = xs.map(x => mix(shore(x), lawn(x) + 1.81, smooth(Math.abs(x), 35, 74)));
      const road = patch(xs.length, 5, (i,j) => {
        const x = xs[i], z = [22.34,22.87,23.92,25.54,26.23][j] + bend(x);
        const above = ground(x,z) + (j === 4 ? .132 : .208);
        return [x, mix(above, .063, (1 - smooth(Math.abs(x),42,54)) * (1 - j/4)), z];
      });
      const meadow = patch(xs.length, 8, (i,j) => {
        const x = xs[i], z = mix(lawn(x), ends[i], [0,.09,.24,.45,.65,.84,.94,1][j]);
        const swell = Math.sin(Math.PI * j/7) * (.122 + .051 * Math.cos(x * .18));
        return [x, ground(x,z) + .132 + swell, z];
      });
      function wash(g, mat, key, alpha) {
        const pos = g.attributes.position, cover = new Float32Array(pos.count);
        for (let i = 0; i < pos.count; i++) {
          cover[i] = alpha[Math.floor(i / xs.length)] * (1 - smooth(Math.abs(pos.getX(i)),42,72));
        }
        g.setAttribute('vergeCover', new THREE.BufferAttribute(cover, 1));
        const mesh = new THREE.Mesh(g, mat);
        mesh.userData.materialKey = key;
        group.add(mesh);
      }
      wash(meadow, vergeWash(.24, ['#767e52','#bdc2a0']), 'BankGrass', [.84,.97,.99,.96,.85,.62,.25,0]);
      wash(road, vergeWash(.36, ['#827d70','#d6cfb8']), 'Path', [.98,1,1,1,.95]);
      for (const s of sides) {
        // 绕草坪两侧的窄径转向湖湾，再逐渐隐入草坡。
        const path = [[35.66,26.21],[35.51,29.3],[34.36,33.1],[33.13,37.3],[33.88,40.8],
          [36.6,43.51],[40.62,44.75],[46.47,45.18],[52.16,44.51]];
        walk.geo(patch(2, path.length, (i,j) => {
          const [u,v] = path[j], [a,b] = path[Math.max(j-1,0)], [c,d] = path[Math.min(j+1,path.length-1)];
          const fade = smooth(j,4,path.length-1);
          const half = (i - .5) * (2.15 - fade) / Math.hypot(c-a,d-b);
          const x = s * u + (d-b)*half, z = v - s * (c-a) * half;
          return [x, ground(x,z) + .38 - fade * .45, z];
        }), 0, 0, 0);
        for (const [x, z, h] of [[24,14.2,6.4],[40.3,19.9,7.8],[29,-14,8.6],[36,-11,7.1]]) tree(s*x, .062, z, h);
        for (const [x, z, h] of [
          [48,-8,11.8],[46,4,6.4],[53,16,10.4],[48,32,7.9],[38,38.5,8.2],[20,-27,10.7],[8,-30,8.3]
        ]) {
          const u = s * x + 1.43 * Math.sin(z), v = z + s * 2.63 * Math.sin(x);
          tree(u, ground(u, v), v, h + s * Math.sin(z));
        }
      }
    });
  }
