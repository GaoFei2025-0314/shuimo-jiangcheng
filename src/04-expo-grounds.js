  // 国博用展馆中心作原点，+Z 从汉厅指向国博大道。会议中心和酒店反向布置，
  // 相距 290 米。共用一条折线切分基座，避免两块矩形地基压住对方的下沉入口。
  function expoOutline(key) {
    const rim = [];
    for (let i = -28; i <= 28; i++) {
      const a = i * Math.PI / 36;
      rim.push([377.23 * Math.sin(a), Math.min(356.23, 377.23 * Math.cos(a))]);
    }
    const seam = [[38,-137.06],[67,-161.03],[96,-209.03],[111,-282.03],[209,-287.13]];
    const wing = [[220.63,-302],[224.23,-432],[214.21,-463.2],[160,-478.23],[47,-483.23]];
    const mirror = row => row.slice().reverse().map(([x, z]) => [-x, z]);
    if (key === 'whiec') return [...rim, ...seam.slice().reverse(), ...seam.map(([x,z]) => [-x,z])];
    if (key === 'whicc') {
      const side = [...seam, ...wing];
      return [...side, ...mirror(side)].map(([x, z]) => [-x, -290-z]);
    }
    return [...rim, seam[4], ...wing, ...mirror(wing), [-209,-287.13]];
  }

  function buildExpoFooting(key, support, rise) {
    const plan = expoOutline(key).map(([x, z]) => [x, -z]);
    support.geo(hullGeo(plan, rise), 0, -rise, 0);
  }

  function buildExpoGrounds(sites) {
    const base = sites.get('whiec').base, grounds = new THREE.Group(), layers = new Map();
    const sides = [-1, 1], plane = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
    const circle = new THREE.CircleGeometry(1, 36).rotateX(-Math.PI / 2);
    const crown = new THREE.IcosahedronGeometry(1), stem = new THREE.CylinderGeometry(.32, .46, 1, 3, 1, true);
    const layer = key => {
      if (!layers.has(key)) layers.set(key, new Acc());
      return layers.get(key);
    };
    function patch(material, points, y, depth = 0) {
      const plan = points.map(([x, z]) => [x, -z]);
      const shape = new THREE.Shape(plan.map(([x, t]) => new THREE.Vector2(x, t)));
      const geo = depth ? hullGeo(plan, depth) : new THREE.ShapeGeometry(shape).rotateX(-Math.PI / 2);
      layer(material).geo(geo, 0, y-depth, 0);
    }
    function strip(key, path, width, height, offset = 0, depth = 0) {
      const n = path.length - 1;
      const geo = depth ? new THREE.BoxGeometry(1, depth, 1, 1, 1, n) :
        new THREE.PlaneGeometry(1, 1, 1, n).rotateX(-Math.PI/2);
      const points = geo.attributes.position;
      for (let j = 0; j < points.count; j++) {
        const i = Math.round((points.getZ(j)+.5)*n), [x, z, y = 0, factor = 1] = path[i];
        const [a, b] = path[Math.max(0,i-1)], [c, d] = path[Math.min(i+1,path.length-1)];
        const t = (points.getX(j)*width + offset) * factor / Math.hypot(c-a, d-b);
        points.setXYZ(j, x+t*(d-b), points.getY(j)-depth/2+y+height, z-t*(c-a));
      }
      geo.computeVertexNormals();
      layer(key).geo(geo, 0, 0, 0);
    }
    function trees(x, z, dx, dz, count) {
      for (let i = 0; i < count; i++) {
        const a = x+dx*i+.79*Math.sin(.5*z+i*1.7), b = z+dz*i+1.22*Math.cos(x+i);
        const h = 9.7+1.44*Math.sin(2.81*i+x);
        layer('timber').place(stem, a, h*.28, b, 1, h*.57, 1);
        layer('pineNeedles').place(crown, a, h*.73, b, h*.46, h*.41, h*.49, b);
      }
    }

    // 中心空洞与两个基座的外边界逐点重合。外沿在窄草坡内降到实际沙盘地面。
    const side = [[67,557],[145,538],[201,513],[227,471],[183,405],[178,371],[221,347],
      [266,314],[321,262],[360,207],[393,138],[408,70],[412,0],[406,-86],[377,-164],
      [339,-225],[299,-274],[278,-311],[263,-341],[256,-422],[237,-461],[214,-487],[146,-497]];
    const edge = [[0,560], ...side, [45,-505], [-40,-506], [-150,-506], [-217,-501], [-253,-456],
      [-278,-383], [-285,-330], ...side.slice(0,18).reverse().map(([x, z]) => [-x, z])];
    const contour = points => points.map(([x,z]) => new THREE.Vector2(x, -z));
    const grass = new THREE.Shape(contour(edge));
    grass.holes.push(new THREE.Path(contour(expoOutline())));
    layer('BankGrass').geo(new THREE.ShapeGeometry(grass).rotateX(-Math.PI / 2), 0, .038, 0);
    const slope = new THREE.PlaneGeometry(1, 1, 1, edge.length);
    const alpha = new Float32Array(slope.attributes.position.count);
    for (let i = 0; i <= edge.length; i++) {
      const [x, z] = edge[i % edge.length];
      const [a,b] = edge[(i+edge.length-1) % edge.length], [c,d] = edge[(i+1) % edge.length];
      const width = 12.6 + 1.27*Math.sin((i % edge.length)*2.37) + 8.6*Math.max(0,1-((z-343)/191)**2);
      const k = width / Math.hypot(c-a,d-b), u = x-k*(d-b), v = z+k*(c-a);
      const p = V(u, 0, v).applyMatrix4(base.matrixWorld);
      const h = ((plantingSurface(p.x, p.z) ?? LAND_Y)-base.position.y)/base.scale.y;
      slope.attributes.position.setXYZ(i*2, u, h-.032, v);
      slope.attributes.position.setXYZ(i*2+1, x, .038, z);
      alpha[i*2+1] = 1;
    }
    slope.computeVertexNormals();
    // 复用岸坡已经使用的水墨退晕材质。无堤岸的局部场景保留普通草坡。
    const bank = scene.children.find(node => node.geometry?.attributes.leveeAlpha);
    slope.setAttribute('leveeAlpha', new THREE.BufferAttribute(alpha, 1));
    const verge = new THREE.Mesh(slope, bank?.material || M.bankGrass);
    verge.userData.materialKey = 'BankGrass';
    grounds.add(verge);

    // 汉厅正前方，连接两列登录厅的高架步道横跨下沉车道，两股外匝道缓降至广场。
    const stone = layer('BankStone'), paving = layer('Path');
    const forecourt = [[-113,347],[113,347],[151,430],[193,472],[174,499],[82,515],
      [-82,515],[-174,499],[-193,472],[-151,430]];
    patch('Path', forecourt, .168);
    patch('paleGranite', [[-53.37,311],[53.37,311],[61.76,332.2],[62.93,339.09],[115.61,345.02],
      [118,353],[95,367],[-95,367],[-118,353],[-115.61,345.02],[-62.93,339.09],[-61.76,332.2]], 6.99, 1.27);
    for (const s of sides) {
      for (const [x,z] of [[38,316],[38,351],[72,351],[101,351]]) {
        stone.box(2.9, 5.72, 3.46, s*x, 2.91, z);
      }
      for (const dx of [71, 92]) trees(dx*s, 447, 0, 14, 4);
      trees(115*s, 446, 0, 14, 4);
      trees(137*s, 456, 0, 14, 3);
      patch('BankGrass', [[68,390],[125,378],[144,426],[72,426]].map(([x,z]) => [x*s,z]), .248);
      strip('BankGrass', [[s*71,439],[s*144,439],[s*148,490],[s*71,493],[s*71,439]], 8.2, .223);
      trees(s*80, 403, 11*s, 4, 5);
      trees(s*181, 433, s*8.2, 7.2, 4);
      trees(s*160, 468, s*5.8, 8.9, 5);
      trees(s*78, 529, s*10.6, -2.2, 3);
      const ramp = [[s*109,329,7.14],[s*113,355,7.075],[s*131,390,4.15],
        [s*147,418,2.1],[s*166,441,.54],[s*191,461,.33],[s*202,478,.26,.85],[s*205,494,.111,.4]];
      strip('BankStone', ramp.slice(1), 23.78, -.127, 0, 1.06);
      strip('tvSteel', ramp, 20.7, .017);
      strip('tvWhite', ramp, .52, .119);
      for (const q of sides) strip('paleGranite', ramp, .86, .23, q*10.72);
      for (const [x, z, y] of ramp.slice(1,4)) {
        stone.box(18.2, 1.21, 3.2, x, y-.83, z);
        for (const q of sides) stone.box(2.45, y-1, 2.04, x+q*6.2, (y-1)/2, z);
      }
      // 下层环形服务道接到两翼装卸区，保留绿地缓冲。
      const loop = [];
      for (let i = 0; i <= 25; i++) {
        const a = (.109+i*.026) * Math.PI;
        loop.push([s*388*Math.sin(a), 388*Math.cos(a)]);
      }
      strip('deck', loop, 12.4, .189);
      strip('Path', loop, .48, .292);
      for (const start of [.152, .34, .562]) {
        for (let i = 0; i < 9; i++) {
          const a = (start+i*.012) * Math.PI;
          trees(s*401*Math.sin(a), 401*Math.cos(a), 0, 0, 1);
        }
      }
    }
    const upper = [[-123,336.8],[-109,330],[-89,323.3],[89,323.3],[109,330],[123,336.8]];
    strip('tvSteel', upper, 16.75, 7.118);
    strip('tvWhite', upper, .46, 7.214);
    for (let i = 0; i < 39; i++) {
      const height = .174+(39-i)*.173;
      stone.box(188-i*2.08, height, .8, 0, height/2, 367.4+i*.8);
    }
    for (let i = 0; i < 8; i++) {
      stone.place(plane, 0, .225, 400+i*8.93, 93.21, 1, 1.21);
    }

    // 广场西侧的音乐喷泉按 86.6 米直径收口，保留同心环和四向地面通道。
    for (const [part, r, h] of [[stone,47.45,.207],[paving,45.1,.294],[layer('glaze'),43.3,.351],
      [paving,32,.412],[layer('glaze'),29.2,.464],[paving,16.7,.511],[layer('glaze'),13.9,.56]]) {
      part.place(circle, 0, h, 509, r, 1, r);
    }
    for (const s of sides) {
      paving.place(plane, 29.6*s, .618, 509, 31.42, 1, 3.1);
      paving.place(plane, 0, .618, 509+29.6*s, 3.1, 1, 31.42);
    }

    // 晴川大道一侧的接驳道沿江弯折，末端随堤线内收，不向江面延伸。
    const river = [[-268,-280],[-259,-301],[-272,-333],[-262,-376],[-234,-433],[-220,-466],[-192,-487],
      [-136,-493],[-46,-495],[41,-492],[141,-488],[210,-477],[235,-443],[245,-380],
      [251,-337],[258,-309],[268,-280]];
    strip('deck', river, 11.4, .173);
    strip('Path', river, .52, .296);
    for (const s of sides) {
      const toHotel = [[s*202,-416,7.19],[s*223.81,-416,7.19],[s*229,-416,7.19],
        [s*234,-412,7.15],[s*237,-395,5.27],
        [s*235,-359,1.65],[s*241,-338,.32],[s*259,-310,.26]];
      strip('BankStone', toHotel.slice(1), 12.9, -.158, 0, .94);
      strip('deck', toHotel, 11.41, .084);
      for (const [x, z, h] of [toHotel[2],toHotel[4],toHotel[5]]) {
        stone.box(3.31,h,3.24,x,(h-.19)/2,z);
      }
      trees(s*245,-306, 9*s, 7.41, 4);
    }

    const materials = { BankGrass:M.bankGrass, BankStone:M.bankStone, Path:M.bankPath };
    for (const [key, part] of layers) {
      const mesh = part.mesh(materials[key] || architectureMaterials[key], false);
      const p = mesh.geometry.attributes.position;
      const light = new Uint8Array(p.count);
      for (let i = 0; i < p.count; i++) light[i] = Math.min(255, 228+2*Math.max(0,p.getY(i)));
      mesh.geometry.setAttribute('skyVisibility', new THREE.BufferAttribute(light, 1, true));
      mesh.userData.materialKey = key;
      grounds.add(mesh);
    }
    grounds.name = '国博 · 馆前广场与临江接驳';
    grounds.userData.atlasGround = 'expo';
    grounds.position.copy(base.position);
    grounds.quaternion.copy(base.quaternion);
    grounds.scale.copy(base.scale);
    scene.add(grounds);
  }
