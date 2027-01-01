
  /* ═════════ 五、两江与三镇：按真实河道生成水面与陆地 ═════════ */
  const LAND_Y = .75, X0 = -2200, X1 = 2400, ZTOP = -2600, ZBOT = 2200;

  // 长江与汉水：中泓线与半宽按实测水体掩膜追出（tools/geodata/extract.py）[经度, 纬度, 半宽(米)]
  const YANGTZE = GEO.yangtze, HANSHUI = GEO.hanshui;

  function sampleRiver(pts, n) {
    const curve = new THREE.CatmullRomCurve3(pts.map(p => gv(p[0], p[1], 0)), false, 'catmullrom', .5);
    const out = [];
    for (let i = 0; i <= n; i++) {
      const t = i / n, p = curve.getPoint(t), d = curve.getTangent(t);
      const f = t * (pts.length - 1), i0 = Math.min(pts.length - 2, Math.floor(f)), fr = f - i0;
      out.push({ p, d, w: (pts[i0][2] * (1 - fr) + pts[i0 + 1][2] * fr) / MPU });
    }
    return { s: out, curve };
  }
  function bank(samples, side) {                       // side +1 左岸（面向下游）
    return samples.map(s => {
      const nx = s.d.z, nz = -s.d.x, L = Math.hypot(nx, nz) || 1;
      return [s.p.x + side * nx / L * s.w, s.p.z + side * nz / L * s.w];
    });
  }
  const YZ = sampleRiver(YANGTZE, 360), HAN = sampleRiver(HANSHUI, 200);   // 约 150 米一个采样
  const yzW = bank(YZ.s, +1), yzE = bank(YZ.s, -1);    // 长江北流：左岸即西岸
  const hanN = bank(HAN.s, +1), hanS = bank(HAN.s, -1);// 汉水东流：左岸即北岸

  // 汉水入江处，在长江西岸上找最近点
  const mouth = HAN.s[HAN.s.length - 1].p;
  let kk = 0, best = 1e18;
  yzW.forEach((p, i) => { const d = (p[0] - mouth.x) ** 2 + (p[1] - mouth.z) ** 2; if (d < best) { best = d; kk = i; } });
  const HCUT = 3;                                       // 河口张开的余量：约 450 米

  const hanNorthBank = hanN.slice(0, hanN.length - HCUT), hanSouthBank = hanS.slice(0, hanS.length - HCUT);
  const yangtzeUpperWest = yzW.slice(0, Math.max(1, kk - HCUT));
  const yangtzeLowerWest = yzW.slice(kk + HCUT);
  const HANKOU = hanNorthBank.concat(yangtzeLowerWest)
    .concat([[X1, yzW[yzW.length - 1][1]], [X1, ZTOP], [X0, ZTOP], [X0, hanN[0][1]]]);   // 长江自东缘出图：北岸沿江向东收到场景边，东北角是陆地
  const HANYANG = yangtzeUpperWest.slice().reverse()
    .concat([[yzW[0][0], ZBOT], [X0, ZBOT], [X0, hanS[0][1]]])
    .concat(hanSouthBank);
  const WUCHANG = yzE.slice()
    .concat([[X1, yzE[yzE.length - 1][1]], [X1, ZBOT], [yzE[0][0], ZBOT]]);

  // 湖：实测水体掩膜圆滑后的岸线。第一个是东湖——中国最大的城中湖，水域约 33 平方公里
  // 水体掩膜的岸线带着像素台阶的硬角：先切一次角（Chaikin）再过 Catmull-Rom，成自然湖岸。
  // 听涛两桥的石质登陆台按原岸线逐点贴合，附近约 800 米内的岸点保持原位不切。
  const keepShore = p => { const v = gv(p[0], p[1], 0); return Math.hypot(v.x - AT.xingyin.x, v.z - AT.xingyin.z) < 62; };
  const chaikin = pts => {
    const ring = pts.slice(0, pts.length - (pts[0][0] === pts[pts.length - 1][0] && pts[0][1] === pts[pts.length - 1][1] ? 1 : 0));
    return ring.flatMap((p, i) => {
      const q = ring[(i + 1) % ring.length], out = [];
      out.push(keepShore(p) ? p : [.75 * p[0] + .25 * q[0], .75 * p[1] + .25 * q[1]]);
      if (!keepShore(q)) out.push([.25 * p[0] + .75 * q[0], .25 * p[1] + .75 * q[1]]);
      return out;
    });
  };
  // The coarse water mask skips the Changtian peninsula. Splice the
  // surveyed edge into the sampled ring so the two Xingyin landings and
  // every other Catmull-Rom sample keep their original positions.
  // OpenStreetMap contributors, way 122750318, nodes 157–102 in reverse.
  // Preserve the peninsula in both the water mask and the ink shoreline.
  const tingtaoEdge = new Set();
  function tingtaoShore(ring) {
    const edge = [
      [114.3706109, 30.5709308], [114.371921, 30.5719789], [114.3720893, 30.5719027], [114.3726284, 30.5718057],
      [114.3729315, 30.5721498], [114.3733085, 30.5727875], [114.3736411, 30.5732863], [114.3741385, 30.5737709],
      [114.3746025, 30.5740596], [114.3748922, 30.5742513], [114.3751738, 30.5742305], [114.3757735, 30.5740253],
      [114.3760402, 30.5740203], [114.3764172, 30.5741847], [114.3767042, 30.5742124], [114.3768785, 30.5746142],
      [114.3768624, 30.5750091], [114.3766184, 30.5753254], [114.376188, 30.575811], [114.3756072, 30.576711],
      [114.3752612, 30.5770366], [114.3746845, 30.5775539], [114.3742768, 30.5774546], [114.374258, 30.5770228],
      [114.3742243, 30.5765098], [114.3739013, 30.5764223], [114.3735419, 30.5764454], [114.3732319, 30.5766275]
    ].map(([lon, lat]) => {
      const p = geo(lon, lat), point = [p.x, p.z];
      tingtaoEdge.add(point);
      return point;
    });
    const nearest = ([x, z]) => {
      let best = Infinity, index = 0;
      ring.forEach(([u, v], i) => {
        const d = (u - x) ** 2 + (v - z) ** 2;
        if (d < best) { best = d; index = i; }
      });
      return index;
    };
    const start = nearest(edge[0]), end = nearest(edge[edge.length - 1]);
    return [...ring.slice(0, start), ...edge, ...ring.slice(end + 1)];
  }
  const LAKES = GEO.lakes.map((L, li) => {
    const c = new THREE.CatmullRomCurve3(chaikin(L.pts).map(p => gv(p[0], p[1], 0)), true, 'catmullrom', .5);
    const nPts = li === 0 ? L.pts.length * 6 : Math.min(240, Math.max(48, L.pts.length * 3));
    const ring = c.getPoints(nPts).map(p => [p.x, p.z]);
    return li === 0 ? tingtaoShore(ring) : ring;
  });
  const LAKE = LAKES[0];
  const lakeC = geo(GEO.lakeBoat.c[0], GEO.lakeBoat.c[1]);           // 东湖主湖面中心
  const LRX = GEO.lakeBoat.rx / MPU, LRZ = GEO.lakeBoat.rz / MPU;     // 湖上舟行椭圆的半轴
  const LAKE_BB = LAKES.map(L => L.reduce((b, p) =>
    [Math.min(b[0], p[0]), Math.max(b[1], p[0]), Math.min(b[2], p[1]), Math.max(b[3], p[1])], [1e9, -1e9, 1e9, -1e9]));
  // 湖面笔触的取样半径：按各湖尺寸定，小湖（沙湖、月湖等）也能收到几笔，东湖仍按 120 封顶不变
  const LAKE_REACH = LAKE_BB.map(b => Math.min(120, .4 * Math.min(b[1] - b[0], b[3] - b[2])));

  function inPoly(poly, x, z) {
    let inside = false;
    for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      const xi = poly[i][0], zi = poly[i][1], xj = poly[j][0], zj = poly[j][1];
      if (((zi > z) !== (zj > z)) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) inside = !inside;
    }
    return inside;
  }

  // Bands select candidate edges. Keep the same ray test and strict comparisons at the shore.
  const POLYGON_BAND_HEIGHT = 32;
  function indexPolygon(poly) {
    const minZ = poly.reduce((min, p) => Math.min(min, p[1]), Infinity);
    const firstBand = Math.floor(minZ / POLYGON_BAND_HEIGHT);
    const bands = [];
    for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      const [xi, zi] = poly[i], [xj, zj] = poly[j];
      if (zi === zj) continue;
      const edge = { xi, zi, zj, dx: xj - xi, dz: zj - zi };
      const from = Math.floor(Math.min(zi, zj) / POLYGON_BAND_HEIGHT) - firstBand;
      const to = Math.floor(Math.max(zi, zj) / POLYGON_BAND_HEIGHT) - firstBand;
      for (let band = from; band <= to; band++) (bands[band] ??= []).push(edge);
    }
    return (x, z) => {
      const edges = bands[Math.floor(z / POLYGON_BAND_HEIGHT) - firstBand];
      if (!edges) return false;
      let inside = false;
      for (const { xi, zi, zj, dx, dz } of edges) {
        if (((zi > z) !== (zj > z)) && x < dx * (z - zi) / dz + xi) inside = !inside;
      }
      return inside;
    };
  }
  const [inHankou, inHanyang, inWuchang] = [HANKOU, HANYANG, WUCHANG].map(indexPolygon);
  const lakeContains = LAKES.map((lake, i) => {
    const contains = indexPolygon(lake);
    const [minX, maxX, minZ, maxZ] = LAKE_BB[i];
    return (x, z) => x > minX && x < maxX && z > minZ && z < maxZ && contains(x, z);
  });
  function inLake(x, z) {
    for (const contains of lakeContains) if (contains(x, z)) return true;
    return false;
  }
  const onLand = (x, z) =>
    (inWuchang(x, z) || inHankou(x, z) || inHanyang(x, z)) && !inLake(x, z);

  // Bridge-local stationing is shared by the terrain cut and the bank connectors.
  // Match tools/blender/bridge.py. Positive station is the bend around Guishan.
  const bA = geo(114.28957, 30.54783), bB = geo(114.27607, 30.55633);
  const bridgeAngle = Math.atan2(bB.x - bA.x, bB.z - bA.z);
  const bridgeScale = .74, bridgeLengthRatio = .81, bridgeLift = -.3;
  const bridgeDeckEnd = 154, approachHalfWidth = 6.025 * bridgeScale;
  const bridgeLocal = (u, y, s) => V(
    AT.bridge.x + bridgeScale*(Math.cos(bridgeAngle)*u + Math.sin(bridgeAngle)*s*bridgeLengthRatio), y,
    AT.bridge.z + bridgeScale*(-Math.sin(bridgeAngle)*u + Math.cos(bridgeAngle)*s*bridgeLengthRatio));
  // tools/blender/bridge.py: the river deck at 11.9 + DECK_LIFT 2.2, falling to its pre-lift landing
  // height at the ends of the approaches (station 154).
  const DECK_ROAD = 14.1, DECK_LANDING = 11.9-82*.127, DECK_GRADE = (DECK_ROAD-DECK_LANDING)/82;
  const deckGrade = s => bridgeLift + bridgeScale*(DECK_ROAD-Math.max(0,Math.abs(s)-72)*DECK_GRADE);
  function hanyangOffset(s) {
    const d = Math.max(0, s-83), t = Math.min(1, d/12);
    return 1.24*(12*t**3*(1-.5*t)+Math.max(0,d-12));
  }
  // Continue the bridge surface into the adjacent street grid at their landward ends.
  const bridgeStreetEntries = [
    { width: 5.12, next: { x: 8, z: 38 }, streetLead: { x: 25, z: 39 } },
    { width: 4.85, next: { x: -265, z: -22 }, streetLead: { x: -269, z: -22.15 } }
  ];
  const approachLinks = [
    [bridgeLocal(0,0,-154),bridgeLocal(0,0,-158),V(-24.45,0,14.41),V(-22.85,0,17.95),V(-21.38,0,22.60),
      V(-19.57,0,27.13),V(-17.70,0,31.14),V(-14.64,0,34.51),V(-10.20,0,36.48)],
    [...[[hanyangOffset(154),154],[87.3,159.4],[94.5,163.9],[102.1,167.3],
      [110,170],[119,172.5],[128,174.7],[136,176]].map(([u,s]) => bridgeLocal(u,0,s)),
      V(-252.45,0,-21.08),V(-256.32,0,-21.21)]
  ].map((controls,side) => {
    const {next,streetLead}=bridgeStreetEntries[side];
    const streetEnd=V(next.x,0,next.z);
    const incoming=V(next.x-streetLead.x,0,next.z-streetLead.z).normalize();
    const curve=new THREE.CatmullRomCurve3([...controls,streetEnd.clone().addScaledVector(incoming,4),streetEnd]);
    const length=curve.getLength(), count=Math.ceil(length/.66);
    const sign=side===0 ? -1 : 1, seam=deckGrade(bridgeDeckEnd), street=LAND_Y+.068;
    const from=bridgeLocal(side ? hanyangOffset(153.9) : 0,deckGrade(153.9),sign*153.9);
    const to=controls[0];
    const incomingGrade=(from.y-seam)/Math.hypot(to.x-from.x,to.z-from.z);
    // Round off the declining deck with a short cubic that starts at the deck grade
    // and reaches level again before the street rise. Sample its small transition more closely.
    const easingLength=.83, spacing=length/count;
    const distances=[0, spacing/4, spacing/2, 3*spacing/4,
      ...Array.from({length:count},(_,i)=>(i+1)*spacing)];
    return distances.map(distance=>{
      const t=Math.min(1,distance/length), easing=Math.min(1,distance/easingLength);
      const grade=THREE.MathUtils.lerp(seam,street,THREE.MathUtils.smoothstep(t,0,.55));
      const heel=incomingGrade*easingLength*easing*(1-easing)**2;
      return curve.getPointAt(t).setY(grade-heel);
    });
  });
  const approachRoads = [-1,1].map((sign,index) => [
    ...Array.from({length: 83}, (_,i) => {
      const s = sign*(72+i);
      return bridgeLocal(sign > 0 ? hanyangOffset(s) : 0,deckGrade(s),s);
    }),
    ...approachLinks[index].slice(1)
  ]);
  const approachSegments = approachRoads.flatMap(points => points.slice(1).map((b,i) => {
    const a = points[i], dx = b.x-a.x, dz = b.z-a.z;
    return { a,b,dx,dz,squared: dx*dx+dz*dz };
  }));
  const bridgeRoadBounds = new THREE.Box3().setFromPoints(approachRoads.flat()).expandByScalar(19);
  function roadAt(x,z) {
    if (x < bridgeRoadBounds.min.x || x > bridgeRoadBounds.max.x ||
        z < bridgeRoadBounds.min.z || z > bridgeRoadBounds.max.z) return null;
    let distanceSquared = 19*19, height;
    for (const {a,b,dx,dz,squared} of approachSegments) {
      const u = THREE.MathUtils.clamp(((x-a.x)*dx+(z-a.z)*dz)/squared,0,1);
      const d = (x-a.x-u*dx)**2 + (z-a.z-u*dz)**2;
      if (d >= distanceSquared) continue;
      distanceSquared = d;
      height = THREE.MathUtils.lerp(a.y,b.y,u);
    }
    return height === undefined ? null : { distance: Math.sqrt(distanceSquared), height };
  }
  function cutForApproach(x,z,y) {
    const road = roadAt(x,z);
    if (!road) return y;
    const cut = 1-THREE.MathUtils.smoothstep(road.distance, approachHalfWidth+1.35, 11.2);
    const top = Math.max(LAND_Y-.12, road.height-.36);
    return y-Math.max(0,y-top)*cut;
  }

  // Wuluo/Luoyu and the Luoshi campus road keep their grade through the foothills: the hill
  // field is cut to the plain under each carriageway and banks back up beside it.
  const INLAND_ROADS = {
    north: [[27,-53],[53,-67],[74,-100],[84,-142],[94,-176],[112,-219],[142,-252],[188,-274],[244,-290],
      [293,-317],[321,-349],[347,-375],[385,-361],[421,-335],[448,-288],[452,-233],[445,-199]],
    northEdge: [[321,-349],[331,-394],[343,-426],[380,-456],[417,-450]],
    south: [[71,50],[91,61],[126,69],[166,75],[203,80],[222,94],[227,116],[244,138],[283,149],[318,155],
      [363,166],[399,184],[437,202],[475,217],[516,220]],
    campus: [[399,184],[403,146],[418,119],[426,89],[438,62],[449,47],[456,44]]
  };
  const inlandRoadSegments = Object.values(INLAND_ROADS).flatMap(line => line.slice(1).map(([bx,bz],i) => {
    const [ax,az] = line[i], dx = bx-ax, dz = bz-az;
    return { ax, az, dx, dz, squared: dx*dx+dz*dz };
  }));
  const ROAD_CUT_FLOOR = 2.6, ROAD_CUT_BANK = 17;
  function cutForInlandRoads(x,z,y) {
    if (y <= LAND_Y) return y;
    let nearest = Infinity;
    for (const { ax, az, dx, dz, squared } of inlandRoadSegments) {
      const u = THREE.MathUtils.clamp(((x-ax)*dx+(z-az)*dz)/squared,0,1);
      nearest = Math.min(nearest, Math.hypot(x-ax-u*dx, z-az-u*dz));
    }
    if (nearest >= ROAD_CUT_FLOOR+ROAD_CUT_BANK) return y;
    const cut = 1-THREE.MathUtils.smoothstep(nearest, ROAD_CUT_FLOOR, ROAD_CUT_FLOOR+ROAD_CUT_BANK);
    return y-(y-LAND_Y)*cut;
  }

  const GROUND_BIN = 12;
  function groundTriangle(bins, a, b, c) {
    const xmin = Math.floor(Math.min(a[0], b[0], c[0])/GROUND_BIN);
    const xmax = Math.floor(Math.max(a[0], b[0], c[0])/GROUND_BIN);
    const zmin = Math.floor(Math.min(a[2], b[2], c[2])/GROUND_BIN);
    const zmax = Math.floor(Math.max(a[2], b[2], c[2])/GROUND_BIN);
    const area = (b[2]-a[2])*(c[0]-a[0]) - (b[0]-a[0])*(c[2]-a[2]);
    if (Math.abs(area) < 1e-6) return false;
    const triangle = { a, b, c, area };
    for (let z = zmin; z <= zmax; z++) for (let x = xmin; x <= xmax; x++) {
      const key = x + ',' + z;
      if (!bins.has(key)) bins.set(key, []);
      bins.get(key).push(triangle);
    }
    return area;
  }
  const coastGround = new Map(), shoulderGround = new Map();
  function groundSampler(bins, x, z) {
    const triangles = bins.get(Math.floor(x/GROUND_BIN) + ',' + Math.floor(z/GROUND_BIN));
    if (!triangles) return -Infinity;
    let height = -Infinity;
    for (const { a, b, c, area } of triangles) {
      const ax = x-a[0], az = z-a[2];
      const v = (az*(c[0]-a[0])-ax*(c[2]-a[2])) / area;
      const w = ((b[2]-a[2])*ax-(b[0]-a[0])*az) / area;
      const u = 1-v-w;
      if (u >= -1e-5 && v >= -1e-5 && w >= -1e-5) height = Math.max(height, u*a[1]+v*b[1]+w*c[1]);
    }
    return height;
  }
  // 从低处沿两轴传播限坡，只削峰、不抬高路面或水面。两个方向都扫描，消除网格朝向偏差。
  function limitRelief(heights, cols, rows, riseX, riseZ) {
    function line(start, count, stride, rise) {
      for (const sign of [1,-1]) {
        let i = start + (sign < 0 ? count-1 : 0)*stride;
        for (let n = 1; n < count; n++) {
          const j = i + sign*stride;
          heights[j] = Math.min(heights[j], heights[i] + rise);
          i = j;
        }
      }
    }
    for (let j = 0; j < rows; j++) line(j*cols, cols, 1, riseX);
    for (let i = 0; i < cols; i++) line(i, rows, cols, riseZ);
  }
  function registerPlantingSurface(geometry) {
    const p = geometry.attributes.position, index = geometry.index.array;
    const point = i => [p.getX(i), p.getY(i), p.getZ(i)];
    for (let i = 0; i < index.length; i += 3)
      groundTriangle(shoulderGround, point(index[i]), point(index[i+1]), point(index[i+2]));
  }

  /* 水纹图保存横向距离、岸带与沿江航程。两江汇合处让不同方向的笔触都变淡。 */
  // 保持原有水纹格距与采样中心，向西、向南延展到市界外，西南江口也有完整的岸线和水流。
  const FLOW_H = 688, FLOW_W = 720;
  const WR = { x: -1375, z: -1300, w: FLOW_W * (3000/640), h: FLOW_H * (2200/512) };
  function shoreDistances() {
    const distanceSq = new Float32Array(FLOW_W * FLOW_H).fill(shoreReach**2);
    const cellX = WR.w/FLOW_W, cellZ = WR.h/FLOW_H;
    // Include the two short joins at the confluence and the closed rings of each lake.
    const shores = [hanNorthBank.concat(yangtzeLowerWest),
      hanSouthBank.concat(yangtzeUpperWest.slice().reverse()), yzE, ...LAKES];
    for (const shore of shores) for (let i = 1; i < shore.length; i++) {
      const [ax, az] = shore[i-1], [bx, bz] = shore[i];
      const dx = bx-ax, dz = bz-az, lenSq = dx*dx+dz*dz;
      if (lenSq === 0) continue;
      const left = Math.max(0, Math.ceil((Math.min(ax,bx)-shoreReach-WR.x)/cellX-.5));
      const right = Math.min(FLOW_W-1, Math.floor((Math.max(ax,bx)+shoreReach-WR.x)/cellX-.5));
      const top = Math.max(0, Math.ceil((Math.min(az,bz)-shoreReach-WR.z)/cellZ-.5));
      const bottom = Math.min(FLOW_H-1, Math.floor((Math.max(az,bz)+shoreReach-WR.z)/cellZ-.5));
      for (let j = top; j <= bottom; j++) for (let k = left; k <= right; k++) {
        const x = WR.x+(k+.5)*cellX-ax, z = WR.z+(j+.5)*cellZ-az;
        const t = Math.max(0, Math.min(1, (x*dx+z*dz)/lenSq));
        const index = j*FLOW_W+k;
        distanceSq[index] = Math.min(distanceSq[index], (x-dx*t)**2+(z-dz*t)**2);
      }
    }
    return distanceSq;
  }
  const [flowTex, driftTex] = (() => {
    const fieldBytes = FLOW_W * FLOW_H * 4;
    const data = new Uint8Array(fieldBytes * 2);
    const drift = new Uint8Array(fieldBytes);
    const distanceSq = shoreDistances();
    function segments(samples, step) {
      const stations = samples.filter((_, i) => i % step === 0 || i === samples.length-1);
      let along = 0;
      return stations.slice(0,-1).map((s,i)=>{
        const next = stations[i+1], dx = next.p.x-s.p.x, dz = next.p.z-s.p.z;
        const length = Math.hypot(dx,dz);
        const record = { x:s.p.x, z:s.p.z, dx:dx/length, dz:dz/length, length,
          w:s.w, taper:(next.w-s.w)/length, along };
        along += length;
        return record;
      });
    }
    const yangtze = segments(YZ.s,5), han = segments(HAN.s,4);
    function field(x,z,river,out) {
      let nearest=Infinity, segment, projection=0;
      for (const s of river) {
        const px=x-s.x, pz=z-s.z;
        const t=Math.max(0,Math.min(s.length,px*s.dx+pz*s.dz));
        const dx=px-t*s.dx, dz=pz-t*s.dz, distance=dx*dx+dz*dz;
        if (distance>=nearest) continue;
        nearest=distance;
        segment=s;
        projection=t;
      }
      if (segment) {
        const s=segment, t=projection;
        const radius=Math.sqrt(nearest);
        const cross=(x-s.x)*s.dz-(z-s.z)*s.dx;
        out.band=1-radius/(s.w+t*s.taper);
        out.across=(cross<0 ? -1 : 1)*radius;
        out.along=s.along+t;
      }
    }
    const yzField={}, hanField={}, outlet={};
    field(mouth.x,mouth.z,yangtze,outlet);
    const smooth=THREE.MathUtils.smoothstep;
    const byte = v => Math.round(Math.max(0,Math.min(1,v))*255);
    const LK = LAKES.map(L => L.filter((p, k) => k % 3 === 0 || tingtaoEdge.has(p)));
    for (let j2 = 0; j2 < FLOW_H; j2++) {
      const z = WR.z + (j2 + .5) / FLOW_H * WR.h;
      for (let i2 = 0; i2 < FLOW_W; i2++) {
        const x = WR.x + (i2 + .5) / FLOW_W * WR.w;
        field(x,z,yangtze,yzField);
        field(x,z,han,hanField);
        const margin=hanField.band-yzField.band;
        const selected=margin>0 ? hanField : yzField;
        let signed=selected.across, band=selected.band, lake=0;
        const downstream=yzField.along-outlet.along;
        const turn=smooth(downstream,-20,42);
        const reach=smooth(downstream,-22,13)*(1-smooth(downstream,38,156));
        const tongueAxis=outlet.across*(1-.26*turn)+1.8*Math.sin(downstream*.055);
        const tongueWidth=22-8*turn;
        const tongue=reach*(1-smooth(Math.abs(yzField.across-tongueAxis),tongueWidth*.12,tongueWidth));
        const intoMain=smooth(downstream,-17,17)*smooth(yzField.band,-.23,.09);
        const intake=smooth(margin,-.15,.24)*smooth(hanField.band,-.11,.23)*(1-intoMain);
        const hanTint=Math.max(intake,.84*tongue);
        const merger=1-.74*Math.max(tongue*(1-smooth(downstream,24,80)),
          smooth(Math.min(yzField.band,hanField.band),-.05,.23)*(1-smooth(Math.abs(margin),.035,.23)));
        for (let li = 0; li < LAKES.length; li++) {
          if (!lakeContains[li](x, z)) continue;
          let de = 1e18;
          for (const p of LK[li]) {
            const dd = (p[0] - x) * (p[0] - x) + (p[1] - z) * (p[1] - z);
            if (dd < de) de = dd;
          }
          signed = z - lakeC.z;                               // 湖面平远：横笔数道，不作同心圆；所有湖都借东湖湖心定相，仅为横笔取一致的相位基准，与各湖自身位置无关
          band = Math.min(1, Math.sqrt(de) / LAKE_REACH[li]); // 按各湖尺寸定取样半径，小湖也能收到几笔，东湖（半径已封顶 120）不受影响
          lake = 1;
          break;
        }
        const o = (j2 * FLOW_W + i2) * 4;
        const cross=Math.round(THREE.MathUtils.clamp(signed/512+.5,0,1)*65535);
        data[o] = cross >> 8;
        data[o+1] = cross & 255;
        data[o+2] = byte((band+.12)/1.12);
        data[o+3] = byte(lake);
        const waterSide = lake || !(inHankou(x,z) || inHanyang(x,z) || inWuchang(x,z));
        data[fieldBytes+o] = byte(.5+(waterSide ? .5 : -.5)*Math.sqrt(distanceSq[o/4])/shoreReach);
        const station=Math.round(Math.min(selected.along/6500,1)*65535);
        drift[o] = station >> 8;
        drift[o+1] = station & 255;
        drift[o+2] = byte(hanTint);
        drift[o+3] = byte(merger);
      }
    }
    return [[data,2*FLOW_H],[drift,FLOW_H]].map(([bytes,height])=>{
      const tex=new THREE.DataTexture(bytes,FLOW_W,height,THREE.RGBAFormat);
      tex.minFilter=tex.magFilter=THREE.LinearFilter;
      tex.needsUpdate=true;
      return tex;
    });
  })();

  const coastU = {
    uFlow: { value: flowTex }, uRect: { value: new THREE.Vector4(WR.x, WR.z, WR.w, WR.h) },
    uShoreView: { value: 0 }
  };
  function shoreMaterial(mat, uniforms = mat.uniforms) {
    mat.uniforms = { ...uniforms, ...coastU };
    mat.defines = { ...mat.defines, SHORE_WASH: 1 };
    return mat;
  }
  shoreMaterial(M.land);

  const boatU = Array.from({length:6},()=>new THREE.Vector2(9e5,9e5));
  const boatWakeU = Array.from({length:6},()=>new THREE.Vector4(0,0,0,0));
  // One clock and wind direction keep the lake ripples and shoreline planting in step.
  const weatherU = {
    uTime: { value: 0 },
    uWindDirection: { value: new THREE.Vector2(4.4, 2.8).normalize() }
  };
  const waterU = Object.assign({
    ...weatherU, uPlainRadius: { value: 1 }, uBoats: { value: boatU }, uBoatWake: { value: boatWakeU },
    ...pedestalU,
    ...coastU, uDrift: { value: driftTex },
    uQuaySpurs: { value: Array.from({length: 3}, () => new THREE.Vector4()) },
    uQuayOut: { value: new THREE.Vector2() },
    uTrussInk: {value:null}, uTowerInk: {value:null},
    uBridgeAxis: {value:[new THREE.Vector4(),new THREE.Vector4()]},
    uBridgeBounds: {value:[new THREE.Vector4(),new THREE.Vector4()]},
    uCutwaterRow: { value: new THREE.Vector4() }, uCutwaterFlow: { value: new THREE.Vector4() }
  }, fogU, camU, sharedInk, seasonU);
  const water = new THREE.Mesh(
    new THREE.PlaneGeometry(2, 2),
    new THREE.ShaderMaterial({
      uniforms: waterU,
      vertexShader: `varying vec3 vW; varying float vD;
        void main(){ vec4 w = modelMatrix * vec4(position,1.); vW = w.xyz; vec4 mv = viewMatrix * w; vD = -mv.z; gl_Position = projectionMatrix * mv; }`,
      fragmentShader: NOISE + (typeof PIGMENT_KM === 'string' ? PIGMENT_KM : '') + (typeof HEIGHT_MIST === 'string' ? HEIGHT_MIST : '') + plainWash + pedestalClip + shoreWash + `
        uniform vec3 uFog, uInk, uPaper; uniform float uNear, uFar, uTime, uPlainRadius;
        uniform vec2 uWindDirection, uBoats[6]; uniform vec4 uBoatWake[6];
        uniform vec4 uCutwaterRow, uCutwaterFlow, uQuaySpurs[3];
        uniform vec2 uQuayOut;
        uniform sampler2D uDrift, uTrussInk, uTowerInk;
        uniform vec4 uBridgeAxis[2], uBridgeBounds[2];
        uniform vec3 uCam;
        uniform float uFovRatio, uRain, uWaterInk;
        varying vec3 vW; varying float vD;
        float rainCell(vec2 q, float time) {
          vec2 cell = floor(q), local = fract(q) - .5;
          float seed = hash(cell);
          if (seed < .30) return 0.;
          vec2 jitter = (vec2(hash(cell + 1.7), hash(cell + 8.3)) - .5) * .42;
          float r = length(local - jitter);
          float phase = fract(time * (.34 + .22 * seed) + hash(cell + 4.9));
          float radius = .035 + .22 * phase;
          float env = smoothstep(0., .12, phase) * (1. - smoothstep(.42, 1., phase));
          float outer = 1. - smoothstep(.005, .022, abs(r - radius));
          float inner = (1. - smoothstep(.005, .020, abs(r - radius * .58))) * step(.11, radius) * .55;
          return (outer + inner) * env;
        }
        // Short tapered crests interrupt the long washes when the camera approaches the water.
        float brokenCrest(vec2 p){
          vec2 cell = floor(p), local = fract(p)-.5;
          float seed = hash(cell);
          float x = (local.x-(hash(cell+3.7)-.5)*.24)/(.14+.20*seed);
          float taper = 1.-smoothstep(.24,1.,abs(x));
          float y = local.y-(hash(cell+7.1)-.5)*.44-.034*x*x-.12*(seed-.5)*x;
          float crest = 1.-smoothstep(.012,.077,abs(y));
          float echo = (1.-smoothstep(.015,.062,abs(y+.14)))*(1.-smoothstep(.16,.68,abs(x+.14)));
          return taper*(crest+.36*echo)*smoothstep(.18,.63,seed);
        }
        // Stagger the small groups in both axes so a portrait view never stacks them into rules.
        float lakeBrush(vec2 wind, float scale, float width){
          vec2 spacing = vec2(48.,38.)*scale;
          vec2 cell = floor(wind/spacing);
          float seed = hash(cell);
          vec2 jitter = vec2(hash(cell+2.4),hash(cell+8.1))-.5;
          vec2 offset = wind-(cell+.5+.40*jitter)*spacing;
          vec2 axis = normalize(vec2(1.,(hash(cell+9.4)-.5)*1.62));
          vec2 stroke = vec2(dot(offset,axis),dot(offset,vec2(-axis.y,axis.x)));
          float x = stroke.x/(scale*mix(5.9,13.1,hash(cell+6.2)));
          float y = stroke.y/width-(seed-.54)*1.45*x*x;
          float body = (1.-smoothstep(.12,1.,abs(x)))*(1.-smoothstep(.18,1.02,abs(y)));
          float echo = (1.-smoothstep(.12,.70,abs(x-.20)))*(1.-smoothstep(.16,.83,abs(y-2.45)));
          echo *= smoothstep(.16,.44,abs(x-.06))*smoothstep(.67,.93,seed);
          return (body+.52*echo)*smoothstep(.48,.76,seed);
        }
        vec2 cutwaterBrush(vec2 p, float time){
          vec2 delta = p-uCutwaterRow.xy;
          if(max(abs(delta.x),abs(delta.y))>57.) return vec2(0.);
          vec2 downstream = uCutwaterFlow.xy;
          vec2 lateral = vec2(-downstream.y,downstream.x);
          // Project across the current so a downstream trace stays attached to its own pier.
          float station = dot(delta,lateral)/dot(uCutwaterRow.zw,lateral);
          float pier = floor(station+4.);
          if(pier<0. || pier>7.) return vec2(0.);
          delta -= (pier-3.5)*uCutwaterRow.zw;
          vec2 fromCenter = vec2(dot(delta,downstream),dot(delta,lateral));
          vec2 nose = uCutwaterFlow.zw;
          vec2 upstream = fromCenter+nose;
          float split = abs(upstream.y);
          float bow = (1.-smoothstep(.06,.43,abs(upstream.x+.45-.40*split*split)));
          bow *= smoothstep(.15,.65,split)*(1.-smoothstep(1.18,2.65,split));
          vec2 tail = fromCenter-nose;
          float aft = tail.x;
          float lateralTail = abs(tail.y-.052*aft);
          float trace = 1.-smoothstep(.08,.50,abs(lateralTail-.48-.10*aft));
          trace *= smoothstep(.14,1.10,aft)*(1.-smoothstep(4.,9.5,aft));
          trace *= mix(.12,1.,smoothstep(-.55,.42,sin(.88*aft+1.7*pier-.68*time+tail.y)));
          // The granite batter is already below the surface. Place its ink outside the stone.
          vec2 rowAxis = normalize(uCutwaterRow.zw);
          vec2 footing = abs(vec2(dot(delta,vec2(-rowAxis.y,rowAxis.x)),dot(delta,rowAxis)));
          float flank = 1.05*(1.-smoothstep(2.95,4.98,footing.x));
          float lip = (1.-smoothstep(.10,1.16,abs(footing.y-flank-.33)))
                    * (1.-smoothstep(3.85,5.25,footing.x));
          // Occasional seam downstream of the cutwater; leave clear gaps between successive marks.
          float reach=hash(vec2(pier,8.7));
          float span=1.-smoothstep(.48,1.,abs(aft-9.-4.*reach)/(4.2+3.5*reach));
          float seam=1.-smoothstep(.12,.66,abs(tail.y-(reach-.5)*2.8-.06*aft-.25*sin(aft*.42-time*.13)));
          return vec2(bow,max(max(trace,lip*1.30),seam*span*reach*.91));
        }
        // The three orange tower plinths have chamfered plans, with a longer centre footing.
        float towerWaterline(vec2 p,vec4 axis,vec4 bounds,float time) {
          if(bounds.x<=0.) return 0.;
          vec2 normal=vec2(-axis.w,axis.z);
          vec2 delta=p-axis.xy;
          float crossDeck=dot(delta,normal);
          if(abs(crossDeck)>18.) return 0.;
          // Side-elevation bounds include the 200-unit deck plus the .20 border at either end.
          float scale=bounds.x/200.4, station=dot(delta,axis.zw);
          float tower=clamp(floor(station/(71.5*scale)+.5),-1.,1.);
          vec2 local=vec2(crossDeck,station-tower*71.5*scale);
          vec2 edge=abs(local)-vec2(11.44,(mix(16.5,8.9,abs(tower))*.5+.12)*scale);
          float rim=max(max(edge.x,edge.y),(edge.x+edge.y+1.16)*.7071);
          if(rim<-.1 || rim>5.6) return 0.;
          float grain=vnoise(local*vec2(.33,.48)+tower);
          float contact=(1.-smoothstep(.16,1.28,abs(rim-.34)))*(.63+.37*grain);
          float breakUp=smoothstep(.27,.72,vnoise(local*vec2(.22,.8)+time*.019));
          float echo=(1.-smoothstep(.18,1.12,abs(rim-2.22-.62*grain)))*breakUp;
          return .35*contact+.16*echo;
        }
        // Only the exposed, river-facing shoulders catch a stroke; leave quiet water in the inlets.
        vec2 quayBrush(vec2 p, float time){
          vec2 tangent = vec2(-uQuayOut.y,uQuayOut.x);
          vec2 brush = vec2(0.);
          for(int i=0;i<3;i++){
            vec4 rock = uQuaySpurs[i];
            vec2 delta = p-rock.xy;
            float along = dot(delta,tangent)/max(.1,rock.z);
            float outwards = dot(delta,uQuayOut);
            if(abs(along)>1.4 || outwards<0. || outwards>rock.w+2.1) continue;
            float rim = rock.w*sqrt(max(0.,1.-along*along));
            float phase = float(i)*2.1 + along*2.3;
            float gap = outwards-rim-.12*sin(phase+time*.30);
            float span = (1.-smoothstep(.65,1.16,abs(along)))*smoothstep(-.23,.48,along*sin(float(i)+1.4)+.35);
            float wash = (1.-smoothstep(.12,.95,abs(gap-.18)))*span;
            float glint = (1.-smoothstep(.055,.30,abs(gap-.85)))*span;
            glint *= smoothstep(-.45,.65,sin(phase*1.9+.20*time));
            brush = max(brush,vec2(wash,glint));
          }
          return brush;
        }
        // Reflect the actual bridge elevation across the water plane, then let gaps in the ink show through.
        float bridgeWash(vec2 waterAt, vec4 axis, vec4 bounds, sampler2D silhouette){
          vec2 ray = waterAt - uCam.xz;
          vec2 normal = vec2(-axis.w,axis.z);
          float across = dot(ray,normal);
          if(abs(across)<.01 || bounds.x<=0.) return 0.;
          float further = dot(axis.xy-waterAt,normal)/across;
          if(further<0.) return 0.;
          vec2 local = vec2(dot(waterAt + ray*further-axis.xy,axis.zw),uCam.y*further);
          vec2 uv = (local-bounds.zw)/bounds.xy;
          if(min(uv.x,uv.y)<0. || max(uv.x,uv.y)>1.) return 0.;
          // Filter along the projected elevation so narrow rails soften into the same wash.
          // A low-frequency lateral drift leaves the reflected tower body continuous.
          vec2 band=waterAt*vec2(.047,.082);
          float drift=uTime*.38;
          float wash=vnoise(band+vec2(drift*.16,0.));
          float ripple=sin(waterAt.y*.61+waterAt.x*.14+drift+2.1*wash);
          uv+=vec2(ripple*(.10+.24*uv.y),.09*ripple)/bounds.xy;
          vec2 spread=vec2(.40,.62+.80*uv.y)/bounds.xy;
          float body=.44*texture2D(silhouette,uv).r;
          body+=.18*(texture2D(silhouette,uv+vec2(0.,spread.y)).r+
                     texture2D(silhouette,uv-vec2(0.,spread.y)).r);
          body+=.10*(texture2D(silhouette,uv+spread).r+texture2D(silhouette,uv-spread).r);
          float grounded=1.-smoothstep(.02,.35,uv.y);
          return body*(.29+.15*wash+.045*ripple+.15*grounded)*(1.-.47*uv.y);
        }
        void main(){
          vec2 p = vW.xz;
          if(outsideCity(p)) discard;
          vec2 uv = (p - uRect.xy) / uRect.zw;
          vec4 f = texture2D(uFlow,flowUv(uv,0.));
          float inR = step(0., uv.x) * step(uv.x, 1.) * step(0., uv.y) * step(uv.y, 1.);
          const vec2 word = vec2(65280.,255.)/65535.;
          float aw = (dot(f.rg,word)-.5)*512.;  // 距中泓的世界距离
          float shore = f.b*1.12-.12;
          float band = max(0.,shore);         // 1 江心 → 0 近岸
          float lake = f.a;
          float wet = max(lake,smoothstep(-.12,.035,shore))*inR;

          float haze = heightMist(vW, vD, uNear, uFar, 0., uRain);
          // The mapped downstream reach runs east into paper, before the mask ends.
          float riverFade = (1.-lake)*smoothstep(${downstreamFade},p.x);
          vec3 ground = mix(uPaper,plainWash(uFog,p),surveyMargin(p));
          if(wet<.001){
            // 远端只剩纸雾，与画布后的远山山脚叠合；方形网格边缘完全透明。
            float alpha = 1.-smoothstep(.68, .98, length(p-uCam.xz)/uPlainRadius);
            ground = washShore(ground,p,uv,uPaper,uShoreView);
            gl_FragColor=vec4(mix(ground,uFog,haze)*alpha,alpha);
            return;
          }
          vec3 base = uPaper;
          float ink = 0.;
          float paperLight = 0.;
          float ambientDriftTime = uTime * .48;
          if(lake<.999){
            vec4 drift = texture2D(uDrift,clamp(uv,.0015,.9985));
            float station = dot(drift.rg,word)*6500.;
            vec2 stream = vec2(station,aw);
            // Broad brush groups travel along the mapped channel. Warped spacing and
            // broken ends let the moving strokes read at the scale of the whole city.
            vec2 current = vec2(station-ambientDriftTime*13.,aw);
            float group = vnoise(current*vec2(.021,.051));
            float phase = aw*.22+4.8*vnoise(current*vec2(.011,.036))+.47*sin(current.x*.033);
            float strokes = smoothstep(.08,.94,sin(phase))*smoothstep(.31,.77,group);
            float away = smoothstep(.04,.30,band);
            float fineDetail = 1.-smoothstep(300.,1050.,vD);
            float crests = 0., dryInk = 0.;
            if(fineDetail>0.){
              // 低机位放大近岸细笔，放慢细纹漂移，宽笔水势仍沿原流速推进。
              float fineDriftTime = ambientDriftTime * .55;
              float fineStation = station-fineDriftTime*13.;
              vec2 ripples = vec2(aw+.16*fineStation, fineStation-.24*aw)*vec2(.073,.061);
              crests = brokenCrest(ripples)*(.46+.54*group)*fineDetail;

              float knot = fbm(stream*vec2(.025,.14));
              float driftPhase = aw*.78+knot*.93;
              float track = floor(driftPhase/6.28318+.5);
              float across = abs(fract(driftPhase/6.28318+.5)-.5)*6.28318;
              float advance = (station-fineDriftTime*9.)*.071+hash(vec2(track,17.));
              float segment = floor(advance);
              float grain = hash(vec2(segment,track));
              float along = (fract(advance)-.5)/mix(.19,.47,grain);
              float shape = length(vec2(across/mix(.22,.46,grain),along));
              float main = (1.-smoothstep(.14,1.,shape))*smoothstep(.16,.69,grain);
              float dryMask = smoothstep(.47,.74,vnoise(stream*vec2(.31,.19)-vec2(fineDriftTime*.047,0.)));
              float faint = smoothstep(.92,.999,sin(driftPhase*2.07+knot))*dryMask;
              dryInk = (main*.17+faint*.065)*fineDetail;
            }
            // Broad current strokes carry further: the overview sees them, not the fine crests.
            float broad = .26+.30*smoothstep(240.,820.,vD);
            ink += (strokes*broad+crests*.25)*away*drift.a*(1.-lake);
            ink += dryInk*away*drift.a*(1.-lake);

            vec3 shoalSand = mix(uPaper * vec3(.94, .91, .83), vec3(.73, .72, .62), .52);
            float thalwegShift = .26 * sin(station * .0085 - .75) + .14 * cos(station * .019);
            float asymBand = clamp(band - thalwegShift * sign(aw) * (1. - band) * 1.15, 0., 1.);
            // 南岸嘴交汇尖咀浅滩 & 白沙洲—鹦鹉洲心滩水下浅沙
            float nananzuiBar = exp(-pow(length((p - vec2(-116., -146.)) * vec2(.026, .018)), 2.)) * smoothstep(-.02, .38, band);
            float baishaBar = exp(-pow((station - 2350.) / 520., 2.)) * exp(-pow((aw + 14.) / 26., 2.)) * smoothstep(.10, .45, band);
            float barMask = max(nananzuiBar, baishaBar);
            float shoal = clamp((1. - smoothstep(.02, .27, band)) * smoothstep(-.05, .04, shore) + .62 * nananzuiBar + .55 * baishaBar, 0., 1.) * (1. - lake);
            base = mix(base, shoalSand, .45 * shoal);
            vec3 tint = mix(vec3(.60,.66,.55),vec3(.38,.58,.57),drift.b);
            float pigment = (.30+.28*away+.075*fbm(stream*vec2(.013,.043)))*wet*(1.-lake);
            base = kmGlaze(base,tint,pigment*.95);
            base = mix(base,tint,wet*(1.-lake)*(.14+.16*away)*(1.-shoal*.74));
            // 偏心主深泓（外弯深、内弯浅），沙洲处相应减薄深水墨层。
            float channel = smoothstep(.16,.84,asymBand)*(.64+.36*vnoise(stream*vec2(.006,.03)))*(1.-.55*barMask);
            float thalwegCore = smoothstep(.42,.92,asymBand)*(1.-lake)*(1.-.55*barMask);
            base = kmGlaze(base,vec3(.28,.42,.42),(.52*channel+.13*thalwegCore)*(1.-lake));
            // 江心流光留白与马远勾水纹：中泓让出断续纸光，水势以细劲成组波线顺流勾出。
            float shimmer = smoothstep(.36,.84,band)*smoothstep(.45,.78,fbm(current*vec2(.007,.029)));
            paperLight = max(paperLight,.31*shimmer*(1.-lake));
            float maWave = smoothstep(.88,.992,sin(aw*.46+3.2*vnoise(current*vec2(.016,.048))))
                         * smoothstep(.42,.76,vnoise(current*vec2(.038,.09)));
            ink += maWave*.14*away*drift.a*(1.-lake)*(1.-smoothstep(420.,1100.,vD));
            // The fine damp line and its reflected light give way to the wider wash.
            if(uShoreView<1.){
              float detail = (1.-lake)*(1.-uShoreView);
              float margin = (1.-smoothstep(.0,.075,shore))*smoothstep(-.06,.0,shore);
              ink += .45*margin*(.7+.3*vnoise(stream*vec2(.05,.4)))*detail;
              paperLight = max(paperLight,.22*smoothstep(.075,.11,shore)*(1.-smoothstep(.11,.17,shore))*detail);
            }
            if(vD<290. && lake<.001 && shore>.012){
              float pierDetail = (1.-smoothstep(145.,290.,vD))*smoothstep(.012,.075,shore);
              vec2 brush = cutwaterBrush(p,ambientDriftTime)*pierDetail;
              paperLight = max(paperLight,.30*brush.x);
              ink += .235*brush.y;
              ink += towerWaterline(p,uBridgeAxis[1],uBridgeBounds[1],ambientDriftTime)*pierDetail;
            }
            vec2 quayDelta = abs(p-uQuaySpurs[1].xy);
            if(vD<185. && max(quayDelta.x,quayDelta.y)<38. && lake<.001){
              vec2 brush = quayBrush(p,ambientDriftTime)*(1.-smoothstep(90.,185.,vD));
              ink += .09*brush.x;
              paperLight += .19*brush.y;
            }
          }
          if(lake>.001){
            vec2 wind = p-uWindDirection*(5.2*ambientDriftTime);
            float lakeDetail = 1.-smoothstep(185.,520.,vD);
            float littoral = (1.-smoothstep(.0,.42,band))*lake*wet;
            float lakeInk = 0.;
            if(lakeDetail<1.){
              // World-space strokes with enough body to survive the compressed aerial view.
              lakeInk = lakeBrush(wind,1.48,2.25)*.235*(1.-lakeDetail)*smoothstep(.035,.31,band);
            }
            if(lakeDetail>0.){
              float wash = smoothstep(.29,.76,vnoise(wind*vec2(.018,.038)));
              lakeInk += lakeBrush(wind,1.,1.)*.135*lakeDetail*smoothstep(.035,.31,band);
              vec2 ripples = vec2(wind.x+.11*wind.y,wind.y-.08*wind.x)*vec2(.097,.14);
              lakeInk += brokenCrest(ripples)*(.30+.70*wash)*.23*lakeDetail*smoothstep(.018,.21,band);
              float warp = 4.4*vnoise(wind*vec2(.008,.029));
              float shoreRipples = smoothstep(.86,.99,sin(p.y*2.2+warp+ambientDriftTime*.85));
              lakeInk += .12*littoral*shoreRipples*smoothstep(.32,.70,fbm(p*.075))*lakeDetail;
            }
            float lakeWash = lake*wet*(.145+.032*vnoise(p*.009))+.27*littoral*(.75+.5*vnoise(p*.02));
            base = kmGlaze(base,vec3(.44,.58,.58),lakeWash*.88);
            float lakeDepth = smoothstep(.30,.86,band)*lake*wet;
            base = kmGlaze(base,vec3(.36,.51,.52),lakeDepth*.12);
            float lakeEdgeShoal = (1.-smoothstep(.0,.24,band))*lake*wet;
            base = mix(base,uPaper*vec3(.92,.89,.82),lakeEdgeShoal*.16);
            // 窄湾先染，开阔水面横向留白。岸线明度来自水深梯度，与江心的纵向流势分开。
            float windWash = fbm(wind*vec2(.009,.065));
            float reflection = fbm(p*vec2(.064,.023)+.36*windWash);
            float deep = smoothstep(.04,.78,band);
            vec3 mineral = mix(vec3(.58,.72,.64),vec3(.36,.57,.64),.29+.55*deep);
            mineral += .16*(windWash-.46)+.07*smoothstep(.54,.81,windWash);
            mineral = mix(mineral,vec3(.23,.38,.36),littoral*reflection*.64);
            base = mix(base,mineral,lake*wet*(.41+.09*reflection));
            float breeze = vnoise(wind*vec2(.053,.024));
            float dry = smoothstep(.68,.87,vnoise(wind*vec2(.046,.45)+vec2(breeze,.48*windWash)));
            paperLight += dry*.24*smoothstep(.34,.72,breeze)*smoothstep(.09,.55,band)*lake;
            paperLight = max(paperLight,.28*smoothstep(.24,.66,band)*smoothstep(.44,.76,vnoise(wind*vec2(.011,.016)))*lake);
            ink += lakeInk*lake;
          }
          vec3 col = kmMix(base,uInk,wet*ink);
          col = mix(col,uPaper,wet*paperLight);
          // 沙盘俯瞰时，城中湖与外围湖群共用花青底色，保留近景横笔和船迹。
          if (uPedestal > .5 && lake > .001) {
            float broad = smoothstep(710.,1650.,vD*uFovRatio);
            float ripple = fbm(p*vec2(.012,.085));
            vec3 water = mix(vec3(.55,.69,.70),vec3(.39,.55,.61),smoothstep(.04,.64,band));
            col = mix(col,water+.17*smoothstep(.51,.74,ripple),broad*lake*wet*.64);
          }
          if(lake<.05 && vD<420. && uCam.y<175.){
            float weight = wet*(1.-smoothstep(240.,420.,vD))*(1.-.38*smoothstep(30.,85.,uCam.y))*(1.-smoothstep(90.,175.,uCam.y));
            col=mix(col,vec3(.30,.40,.39),weight*.73*bridgeWash(p,uBridgeAxis[0],uBridgeBounds[0],uTrussInk));
            col=mix(col,vec3(.48,.32,.25),weight*.73*bridgeWash(p,uBridgeAxis[1],uBridgeBounds[1],uTowerInk));
          }
          float foam = 0.;
          for(int i=0;i<6;i++){
            vec4 wake=uBoatWake[i];
            vec2 delta=p-uBoats[i];
            float aft=-dot(delta,wake.xy)-wake.z;
            if(aft<0. || aft>=wake.w) continue;
            float lateral=abs(dot(delta,vec2(-wake.y,wake.x)));
            float t=aft/wake.w;
            float strength=smoothstep(0.,.12,t)*(1.-smoothstep(.30,1.,t));
            float width=mix(.12,.42,t);
            float ripple=sin(aft*1.7-uTime*2.5)*.10;
            float v=1.-smoothstep(width*.36,width,abs(lateral-aft*.27-ripple));
            float echo=1.-smoothstep(width*.34,width,abs(lateral-aft*.42-ripple));
            float prop=(1.-smoothstep(.04,.32,lateral))*max(0.,sin(aft*1.8-uTime*2.6))
               *(1.-smoothstep(.05,.20,t));
            foam=max(foam,(v*.60+echo*.29*(1.-smoothstep(.30,.67,t))+prop*.32)*strength);
          }
          col=mix(col,mix(uPaper,vec3(1.,.985,.93),.58),wet*foam*mix(.95,.40,lake));
          // 两江上游越过测绘纹理边界时，最后一段河墨渐收进同一层平原底色。
          float reach = waterReach(p,uv)*(1.-riverFade);
          // Leave the flowing center visible even when the two banks are close together.
          float bankWash = uShoreView*(1.-(1.-lake)*smoothstep(.18,.54,band));
          col = washShore(mix(ground,col,reach),p,uv,uPaper,bankWash);
          if (uRain > .001 || uWaterInk > .001) {
            float waterMask = wet * reach;
            if (uRain > .001 && waterMask > .001) {
              float vSpan = vD * uFovRatio;
              float rainVis = uRain * waterMask * (1. - smoothstep(90., 460., vSpan));
              if (rainVis > .001) {
                float rings = max(rainCell(p * .26, uTime), rainCell(p * .41 + vec2(11.7, 4.3), uTime * 1.07 + 1.9) * .82);
                col = mix(col, uInk, rainVis * rings * .08);
                col = mix(col, uFog * .975, rainVis * rings * .28);
              }
            }
            if (uWaterInk > .001 && waterMask > .001) {
              col = mix(col, mix(uInk, col, .68), uWaterInk * waterMask * (1. - haze) * .65);
            }
          }
          col = mix(col,uFog,haze);
          gl_FragColor = vec4(col, 1.);
        }`
    })
  );
  water.rotation.x = -Math.PI / 2;
  water.name = '江湖与雾中平原';
  scene.add(water);

  /* 岸脚接原水线，长江按复式河槽起二级江滩与防洪大堤脊线，堤后以缓背坡顺接三镇街坊；桥下江宽与平面水陆掩膜不变。 */
  function riverBanks() {
    const cap = new Map();
    // Let the lowest stone steps pick up the same tide mark as the exposed quay rocks.
    const dampStone = shoreMaterial(M.bankStone.clone(), M.bankStone.uniforms);
    dampStone.defines.TIDAL_STONE = 1;
    const leveeFeatherInk = shoreMaterial(M.bankGrass.clone(), M.bankGrass.uniforms);
    leveeFeatherInk.vertexShader = 'attribute float leveeAlpha; varying float vLeveeAlpha;\n' +
      leveeFeatherInk.vertexShader.replace('vW = w.xyz;', 'vLeveeAlpha = leveeAlpha; vW = w.xyz;');
    leveeFeatherInk.fragmentShader = 'varying float vLeveeAlpha;\n' +
      leveeFeatherInk.fragmentShader.replace('gl_FragColor = vec4(col, 1.);',
        'gl_FragColor = vec4(col, vLeveeAlpha * (.86 + .14 * vnoise(vW.xz * .52)));');
    leveeFeatherInk.transparent = true;
    leveeFeatherInk.depthWrite = false;

    const batches = [
      { name: '两江近水石驳岸', material: 'BankStone', ink: dampStone, vertices: [], indices: [] },
      { name: '两江岸坡', material: 'BankGrass', ink: shoreMaterial(M.bankGrass.clone(), M.bankGrass.uniforms), vertices: [], indices: [] },
      { name: '两江分阶近水步道', material: 'Path', ink: shoreMaterial(M.bankPath.clone(), M.bankPath.uniforms), vertices: [], indices: [] }
    ];
    const featherVerts = [], featherAlphas = [], featherIndices = [];
    const hanProfile = [[0, .035], [.15, .18], [.27, .25], [.45, .26],
      [.53, .46], [.67, .47], [.83, .63], [1, LAND_Y]];
    const yzProfile = [[0, .030], [.16, .31], [.28, .42], [.48, .45],
      [.58, .66], [.74, .72], [.88, .88], [1, 1.00]];
    const materialAt = [0, 0, 2, 0, 2, 1, 1];
    // Landside compound levee profile beyond coastCap: upper Jiangtan grass -> Levee Crest -> Landside Backslope -> LAND_Y.
    const leveeBands = [[0, 1.00], [.24, 1.37], [.38, 1.48], [.56, 1.46], [.78, 1.05], [1, LAND_Y - .016]];
    const leveeMatAt = [1, 1, 2, 1, 1];
    const segments = [[hanNorthBank, 1, 2.65, false], [hanSouthBank, -1, 2.65, false],
      [yangtzeUpperWest, 1, 4.6, true], [yangtzeLowerWest, 1, 4.6, true], [yzE, -1, 4.6, true]];
    const fade = THREE.MathUtils.smoothstep;
    for (const [edge, side, width, isYangtze] of segments) {
      const profile = isYangtze ? yzProfile : hanProfile;
      const leveeRows = [];
      const sections = edge.map(([x, z], i) => {
        const a = edge[Math.max(0, i-1)], b = edge[Math.min(edge.length-1, i+1)];
        const tx = b[0]-a[0], tz = b[1]-a[1], len = Math.hypot(tx, tz) || 1;
        const nx = side*tz/len, nz = -side*tx/len;
        const center = Math.hypot((x-AT.bridge.x)*.84, (z-AT.bridge.z)*.72);
        const entry = fade(Math.min(i, edge.length-i-1), 0, 7);
        const reachWeight = entry * (1-fade(center, 302, 720));
        const setback = width * reachWeight;
        const segLimit = Math.min(Math.hypot(x-a[0], z-a[1]), Math.hypot(b[0]-x, b[1]-z));
        let w = Math.min(setback, .62 * segLimit);
        // Very tight bends can fold parallel offsets back across the water mask.
        while (w > .10 && ![.15, .52, 1].every(t => onLand(x+nx*w*t, z+nz*w*t))) w *= .55;
        if (w <= .10) w = 0;
        const depth = fade(w, 0, .98);
        // Taper the alluvial levee rise cleanly at Qingchuan's natural rocky headland (禹功矶).
        const qcClear = isYangtze ? fade(Math.hypot(x - AT.qc.x, z - AT.qc.z), 17, 33) : 0;
        const leveeScale = isYangtze ? depth * reachWeight * qcClear : 0;
        const row = profile.map(([t, y]) => {
          const targetY = isYangtze ? THREE.MathUtils.lerp(y * (LAND_Y / 1.00), y, qcClear) : y;
          return [x+nx*w*t, LAND_Y+(targetY-LAND_Y)*depth, z+nz*w*t];
        });
        const capPt = [row.at(-1)[0], row.at(-1)[2]];
        cap.set(edge[i], capPt);

        if (isYangtze) {
          let lw = Math.min(8.4 * reachWeight * qcClear, .72 * segLimit);
          while (lw > .40 && ![.25, .55, .85, 1.08].every(u => onLand(capPt[0]+nx*lw*u, capPt[1]+nz*lw*u))) lw *= .65;
          if (w <= .10 || lw <= .85 || leveeScale <= .04) {
            leveeRows.push(null);
          } else {
            const lRow = leveeBands.map(([u, y], idx) => [
              capPt[0] + nx * lw * u,
              idx === 0 ? row.at(-1)[1] : idx === leveeBands.length - 1 ? LAND_Y - .016 : THREE.MathUtils.lerp(LAND_Y, y, leveeScale),
              capPt[1] + nz * lw * u
            ]);
            lRow.feather = [
              [capPt[0] + nx * lw * .72, THREE.MathUtils.lerp(LAND_Y, 1.12, leveeScale) + .018, capPt[1] + nz * lw * .72, .38 * leveeScale],
              [capPt[0] + nx * lw * 1.08, LAND_Y + .016, capPt[1] + nz * lw * 1.08, 0]
            ];
            leveeRows.push(lRow);
          }
        }
        return row;
      });
      for (let i = 1; i < sections.length; i++) for (let j = 0; j < materialAt.length; j++) {
        const q = [sections[i-1][j], sections[i][j], sections[i-1][j+1], sections[i][j+1]];
        const { vertices, indices } = batches[materialAt[j]], start = vertices.length / 3;
        const first = indices.length;
        for (const [a, b, c] of [[0, 1, 2], [1, 3, 2]]) {
          const area = groundTriangle(coastGround, q[a], q[b], q[c]);
          if (area) groundTriangle(shoulderGround, q[a], q[b], q[c]);
          if (area > 0) indices.push(start+a, start+b, start+c);
          if (area < 0) indices.push(start+a, start+c, start+b);
        }
        if (indices.length > first) for (const point of q) vertices.push(...point);
      }
      if (isYangtze) {
        for (let i = 1; i < leveeRows.length; i++) {
          const rA = leveeRows[i-1], rB = leveeRows[i];
          if (!rA || !rB) continue;
          for (let j = 0; j < leveeMatAt.length; j++) {
            const q = [rA[j], rB[j], rA[j+1], rB[j+1]];
            if (!q.every(p => onLand(p[0], p[2]))) continue;
            const { vertices, indices } = batches[leveeMatAt[j]], start = vertices.length / 3;
            const first = indices.length;
            for (const [a, b, c] of [[0, 1, 2], [1, 3, 2]]) {
              if (!triangleOnLand(q[a], q[b], q[c])) continue;
              const area = groundTriangle(shoulderGround, q[a], q[b], q[c]);
              if (area > 0) indices.push(start+a, start+b, start+c);
              if (area < 0) indices.push(start+a, start+c, start+b);
            }
            if (indices.length > first) for (const point of q) vertices.push(...point);
          }
          // Soft landside feather melting the levee backslope into Xuan-paper city ground.
          const fq = [rA.feather[0], rB.feather[0], rA.feather[1], rB.feather[1]];
          if (fq.every(p => onLand(p[0], p[2]))) {
            const fStart = featherVerts.length / 3;
            let fAdded = false;
            for (const [a, b, c] of [[0, 1, 2], [1, 3, 2]]) {
              const pa = fq[a], pb = fq[b], pc = fq[c];
              if (!triangleOnLand(pa, pb, pc)) continue;
              const area = (pb[2]-pa[2])*(pc[0]-pa[0]) - (pb[0]-pa[0])*(pc[2]-pa[2]);
              if (Math.abs(area) < 1e-6) continue;
              if (area > 0) featherIndices.push(fStart+a, fStart+b, fStart+c);
              else featherIndices.push(fStart+a, fStart+c, fStart+b);
              fAdded = true;
            }
            if (fAdded) for (const p of fq) { featherVerts.push(p[0], p[1], p[2]); featherAlphas.push(p[3]); }
          }
        }
      }
    }
    for (const batch of batches) {
      const geometry = new THREE.BufferGeometry();
      geometry.setAttribute('position', new THREE.Float32BufferAttribute(batch.vertices, 3));
      geometry.setIndex(batch.indices); geometry.computeVertexNormals();
      const mesh = new THREE.Mesh(geometry, batch.ink);
      mesh.name = batch.name;
      mesh.userData.landscapeSurface = { group: '三镇河岸', name: batch.name, material: batch.material };
      mesh.raycast = function () {};
      scene.add(mesh);
    }
    if (featherIndices.length) {
      const fGeo = new THREE.BufferGeometry();
      fGeo.setAttribute('position', new THREE.Float32BufferAttribute(featherVerts, 3));
      fGeo.setAttribute('leveeAlpha', new THREE.Float32BufferAttribute(featherAlphas, 1));
      fGeo.setIndex(featherIndices); fGeo.computeVertexNormals();
      const fMesh = new THREE.Mesh(fGeo, leveeFeatherInk);
      fMesh.name = '两江堤脚水墨退晕';
      fMesh.raycast = function () {};
      scene.add(fMesh);
      app.cleanups.push(() => { fGeo.dispose(); leveeFeatherInk.dispose(); });
    }
    return cap;
  }
  const coastCap = riverBanks();

  // Interpolate the exact rendered embankment sections between survey samples.
  function riverBankFrame(edge, station) {
    const i=Math.floor(station), t=station-i;
    const line=(a,b)=>V(a[0],0,a[1]).lerp(V(b[0],0,b[1]),t);
    const shore=line(edge[i],edge[i+1]);
    const cap=line(coastCap.get(edge[i]),coastCap.get(edge[i+1]));
    const inland=cap.clone().sub(shore).normalize();
    const tangent=V(edge[i+1][0]-edge[i][0],0,edge[i+1][1]-edge[i][1]).normalize();
    return {shore,cap,inland,tangent};
  }

  // Let the ink outline dissolve with the downstream wash at the edge of the map.
  const coastLineMaterials = [lineMat, lineMat2];
  const coastInk = coastLineMaterials.map(base => {
    const mat = base.clone();
    mat.onBeforeCompile = shader => {
      Object.assign(shader.uniforms, pedestalU);
      shader.vertexShader = 'varying vec2 vBankXZ;\n'+shader.vertexShader.replace(
        '#include <begin_vertex>', '#include <begin_vertex>\nvBankXZ = (modelMatrix * vec4(position, 1.)).xz;');
      shader.fragmentShader = surveyMargin + pedestalClip + 'varying vec2 vBankXZ;\n'+shader.fragmentShader.replace(
        '#include <color_fragment>', `#include <color_fragment>\nif(outsideCity(vBankXZ)) discard;\ndiffuseColor.a *= (1.-surveyMargin(vBankXZ))*(1.-smoothstep(${downstreamFade},vBankXZ.x));`);
    };
    return mat;
  });
  function updateShoreView(distance) {
    const strength = THREE.MathUtils.smoothstep(distance,150,780);
    coastU.uShoreView.value = strength;
    for (let i = 0; i < coastInk.length; i++) {
      coastInk[i].opacity = coastLineMaterials[i].opacity * (1-strength);
      coastInk[i].visible = strength < 1;
    }
  }
  /* 陆地：三镇分别成块，湖洞沿用水体掩膜。 */
  function landMesh(poly, holes) {
    const sh = new THREE.Shape(poly.map(p => coastCap.get(p) || p).map(p => new THREE.Vector2(p[0], -p[1])));
    (holes || []).forEach(h => sh.holes.push(new THREE.Path(h.map(p => new THREE.Vector2(p[0], -p[1])))));
    const g = new THREE.ExtrudeGeometry(sh, { depth: 1.3, bevelEnabled: false });
    g.rotateX(-Math.PI / 2);
    const m = new THREE.Mesh(g, M.land); m.position.y = LAND_Y - 1.3;
    // 岸线使用全城坐标，只错开笔锋，避免复线随离城心的距离放大而穿过湖面。
    ink(m, 35, ...coastInk, 1);
    m.raycast = function () {};
    return m;
  }
  // 湖整个落在哪块陆地里，就在哪块上挖空
  const holesIn = contains => LAKES.filter(L => L.every(([x, z]) => contains(x, z)));
  const LAND_HOLES = [inHankou, inHanyang, inWuchang].map(holesIn);
  scene.add(landMesh(HANKOU, LAND_HOLES[0]), landMesh(HANYANG, LAND_HOLES[1]), landMesh(WUCHANG, LAND_HOLES[2]));

  /* 诸湖 3.5–6m 缓坡湿地浅滩环带：替代 ExtrudeGeometry 90° 垂直挖洞硬边。 */
  function buildLakeShores() {
    const grassVerts = [], grassIdx = [];
    const toeVerts = [], toeIdx = [];
    const pushQuad = (verts, idx, a, b, c, d) => {
      const s = verts.length / 3;
      verts.push(...a, ...b, ...c, ...d);
      const abx = b[0] - a[0], abz = b[2] - a[2], acx = c[0] - a[0], acz = c[2] - a[2];
      if (abz * acx - abx * acz >= 0) idx.push(s, s + 1, s + 2, s + 1, s + 3, s + 2);
      else idx.push(s, s + 2, s + 1, s + 1, s + 2, s + 3);
    };
    const smooth = THREE.MathUtils.smoothstep;
    LAKES.forEach((raw, li) => {
      const ring = raw.length > 1 && raw[0][0] === raw.at(-1)[0] && raw[0][1] === raw.at(-1)[1] ? raw.slice(0, -1) : raw;
      const n = ring.length;
      if (n < 6) return;
      const lakeName = GEO.lakes[li]?.name ?? '';
      // 按有向面积确定指向湖水内侧的法向
      let area2 = 0;
      for (let i = 0; i < n; i++) {
        const [x0, z0] = ring[i], [x1, z1] = ring[(i + 1) % n];
        area2 += x0 * z1 - x1 * z0;
      }
      const sign = area2 > 0 ? 1 : -1;
      // 按约 3.8 单位弧长抽稀，控制全城 19 湖总面数 < 8,000
      let perim = 0;
      for (let i = 0; i < n; i++) {
        const [x0, z0] = ring[i], [x1, z1] = ring[(i + 1) % n];
        perim += Math.hypot(x1 - x0, z1 - z0);
      }
      const spacing = li === 0 ? 4.2 : Math.max(3.2, Math.min(4.6, perim / 56));
      const sampled = [];
      let acc = spacing;
      for (let i = 0; i < n; i++) {
        const p = ring[i], q = ring[(i + 1) % n];
        const segLen = Math.hypot(q[0] - p[0], q[1] - p[1]);
        if (acc >= spacing || tingtaoEdge.has(p)) sampled.push(p);
        if (acc >= spacing) acc = 0;
        acc += segLen;
      }
      const m = sampled.length;
      if (m < 6) return;
      const rows = sampled.map(([x, z], i) => {
        const prev = sampled[(i - 1 + m) % m], next = sampled[(i + 1) % m];
        const tx = next[0] - prev[0], tz = next[1] - prev[1], len = Math.hypot(tx, tz) || 1;
        // 湖水内侧法向（左手/右手由 area2 决定）
        let nx = -sign * tz / len, nz = sign * tx / len;
        if (onLand(x + nx * .45, z + nz * .45) && !onLand(x - nx * .45, z - nz * .45)) { nx = -nx; nz = -nz; }
        // 听涛保护豁免：东湖距 AT.xingyin < 52 单位内平滑收至 0
        const wTingtao = li === 0 ? smooth(Math.hypot(x - AT.xingyin.x, z - AT.xingyin.z), 42, 54) : 1;
        const nearQintai = lakeName === '月湖' && Math.hypot(x - AT.qintai.x, z - AT.qintai.z) < 28;
        const lipY = nearQintai ? LAND_Y + .004 : LAND_Y + .010;
        const landBack = onLand(x - nx * .38, z - nz * .38) ? .38 : .08;
        const w = wTingtao;
        if (w < .02) return null;
        return [
          [x - nx * landBack * w, lipY, z - nz * landBack * w],
          [x + nx * .08 * w, LAND_Y - .055 * w, z + nz * .08 * w],
          [x + nx * .34 * w, THREE.MathUtils.lerp(LAND_Y, .20, w), z + nz * .34 * w],
          [x + nx * .68 * w, THREE.MathUtils.lerp(LAND_Y, -.07, w), z + nz * .68 * w]
        ];
      });
      for (let i = 0; i < m; i++) {
        const a = rows[i], b = rows[(i + 1) % m];
        if (!a || !b) continue;
        pushQuad(grassVerts, grassIdx, a[0], b[0], a[1], b[1]);
        pushQuad(grassVerts, grassIdx, a[1], b[1], a[2], b[2]);
        pushQuad(toeVerts, toeIdx, a[2], b[2], a[3], b[3]);
      }
    });
    if (grassIdx.length) {
      const gGeo = new THREE.BufferGeometry();
      gGeo.setAttribute('position', new THREE.Float32BufferAttribute(grassVerts, 3));
      gGeo.setIndex(grassIdx); gGeo.computeVertexNormals();
      const gMat = shoreMaterial(M.bankGrass.clone(), M.bankGrass.uniforms);
      const gMesh = new THREE.Mesh(gGeo, gMat);
      gMesh.name = '诸湖草坡缓岸';
      gMesh.userData.landscapeSurface = { group: '三镇湖岸', name: gMesh.name, material: 'BankGrass' };
      gMesh.raycast = function () {};
      scene.add(gMesh);
      app.cleanups.push(() => { gGeo.dispose(); gMat.dispose(); });
    }
    if (toeIdx.length) {
      const tGeo = new THREE.BufferGeometry();
      tGeo.setAttribute('position', new THREE.Float32BufferAttribute(toeVerts, 3));
      tGeo.setIndex(toeIdx); tGeo.computeVertexNormals();
      const tMat = inkMat(.18, false, ['#6f7366', '#b0ad98']);
      tMat.defines.TIDAL_STONE = 1;
      const tMesh = new THREE.Mesh(tGeo, tMat);
      tMesh.name = '诸湖近水浅滩';
      tMesh.userData.landscapeSurface = { group: '三镇湖岸', name: tMesh.name, material: 'ShoreStone' };
      tMesh.raycast = function () {};
      scene.add(tMesh);
      app.cleanups.push(() => { tGeo.dispose(); tMat.dispose(); });
    }
  }
  buildLakeShores();

  /* ═════════ 六、山：DEM 决定形状和高度 ═════════
     Catmull-Rom 加密格点。山脚在低起伏处缓缓归入平原，网格与地表采样共用三角面。 */
  const VEX = 1.36 / MPU;                               // 山势轻微夸张，建筑比例保持独立
  const MICRO_VEX = .82 / MPU;                          // 平原以连贯的低坡衔接街道和河岸
  const microGround = new Map();
  function segDistToRings(x, z, rings, cutoff) {
    let bestSq = cutoff * cutoff;
    for (const ring of rings) {
      for (let i = 1; i < ring.length; i++) {
        const [ax, az] = ring[i - 1], [bx, bz] = ring[i];
        if (x < Math.min(ax, bx) - cutoff || x > Math.max(ax, bx) + cutoff ||
            z < Math.min(az, bz) - cutoff || z > Math.max(az, bz) + cutoff) continue;
        const dx = bx - ax, dz = bz - az, lenSq = dx * dx + dz * dz || 1;
        const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / lenSq));
        const dSq = (x - ax - dx * t) ** 2 + (z - az - dz * t) ** 2;
        if (dSq < bestSq) bestSq = dSq;
      }
    }
    return Math.sqrt(bestSq);
  }
  const MICRO_RIVER_RINGS = [hanNorthBank, hanSouthBank, yangtzeUpperWest, yangtzeLowerWest, yzE];
  const MICRO_SITE_GUARDS = [
    [AT.guiyuan, 36, 58], [AT.qintai, 36, 58], [AT.museum, 44, 68], [AT.xingyin, 46, 72],
    [AT.chutian, 98, 128], [AT.wuda, 46, 72], [AT.hongshan, 36, 58], [AT.honglou, 34, 56],
    [AT.tower, 48, 74], [AT.qc, 34, 56], [AT.tv, 36, 58], [AT.customs, 28, 48], [AT.watertower, 26, 46]
  ];
  // 核心街区边框与 src/04-streets.js CORE_AREAS 一致，用于把街区内部微地形压在 LAND_Y + 0.24 以内。
  const MICRO_CORE_BOXES = [
    [114.278, 30.571, 114.300, 30.590],
    [114.290, 30.538, 114.312, 30.562],
    [114.247, 30.540, 114.272, 30.562]
  ].map(([w, s, e, n]) => {
    const a = geo(w, s), b = geo(e, n);
    return [Math.min(a.x, b.x), Math.min(a.z, b.z), Math.max(a.x, b.x), Math.max(a.z, b.z)];
  });
  function microField(t) {
    if (!t) return null;
    const bytes = decodeBase64(t.q), a = new Float32Array(bytes.length), sc = (t.scale ?? .04) * MICRO_VEX;
    for (let i = 0; i < bytes.length; i++) a[i] = bytes[i] * sc;
    const o = geo(t.lon0, t.lat0), e = geo(t.lon0 + t.dlon, t.lat0 + t.dlat);
    return { a, nx: t.nx, nz: t.nz, x0: o.x, z0: o.z, dx: e.x - o.x, dz: e.z - o.z };
  }
  const landHeight = (x, z) => {
    const shore = groundSampler(coastGround, x, z);
    if (Number.isFinite(shore)) return shore;
    const micro = groundSampler(microGround, x, z);
    return Number.isFinite(micro) ? Math.max(LAND_Y, micro) : LAND_Y;
  };
  function triangleOnLand(a, b, c) {
    return [a, b, c].every(p => onLand(p[0], p[2]))
      && onLand((a[0]+b[0]+c[0])/3, (a[2]+b[2]+c[2])/3)
      && [[a,b], [b,c], [c,a]].every(([p,q]) => onLand((p[0]+q[0])/2, (p[2]+q[2])/2));
  }
  function hillField(t) {
    const bytes = decodeBase64(t.q);
    const o = geo(t.lon0, t.lat0), e = geo(t.lon0 + t.dlon, t.lat0 + t.dlat);
    // 在实测高程周围续一圈平原，给台基放坡留出余地。先低通再加密，避免放大树冠、屋顶和量化台阶。
    const dx = e.x-o.x, dz = e.z-o.z, pad = t.name ? Math.ceil(10 / dx) : 0;
    const nx = t.nx + 2*pad, nz = t.nz + 2*pad;
    const a = new Float32Array(nx*nz), tmp = new Float32Array(nx*nz);
    // 蛇山保留跨江大桥与西园三级平台之间的净高。
    const scale = .5 * (t.name === '蛇山' ? 2.7/MPU : VEX);
    for (let j = 0; j < t.nz; j++) for (let i = 0; i < t.nx; i++)
      a[(j+pad)*nx+i+pad] = bytes[j*t.nx+i] * scale;
    for (let pass = 0; pass < 6; pass++) {
      for (let j = 1; j < nz-1; j++) for (let i = 1; i < nx-1; i++) {
        const k = j*nx+i;
        tmp[k] = (a[k-1]+2*a[k]+a[k+1])*.25;
      }
      for (let k = nx; k < a.length-nx; k++)
        a[k] = (tmp[k-nx]+2*tmp[k]+tmp[k+nx])*.25;
    }
    return { a, nx, nz, x0: o.x-pad*dx, z0: o.z-pad*dz, dx, dz };
  }
  const crSpline = (p0, p1, p2, p3, t) =>
    p1 + .5 * t * (p2 - p0 + t * (2 * p0 - 5 * p1 + 4 * p2 - p3 + t * (3 * (p1 - p2) + p3 - p0)));
  function sampleField(f, x, z) {
    const u = (x - f.x0) / f.dx, v = (z - f.z0) / f.dz;
    if (u < 0 || v < 0 || u > f.nx - 1 || v > f.nz - 1) return 0;
    const i = Math.floor(u), j = Math.floor(v), fx = u - i, fz = v - j;
    const at = (ii, jj) => f.a[Math.min(f.nz - 1, Math.max(0, jj)) * f.nx + Math.min(f.nx - 1, Math.max(0, ii))];
    const row = jj => crSpline(at(i - 1, jj), at(i, jj), at(i + 1, jj), at(i + 2, jj), fx);
    return Math.max(0, crSpline(row(j - 1), row(j), row(j + 1), row(j + 2), fz));
  }
  // 三镇低地微地形网格：五重安全退让确保江岸、湖岸、引桥、地标及街具高度门槛零冲突。
  const MICRO_FIELD = microField(GEO.micro);
  if (MICRO_FIELD) {
    const smooth = THREE.MathUtils.smoothstep;
    const microRise = (x, z) => {
      let h = sampleField(MICRO_FIELD, x, z);
      if (h <= .005) return 0;
      // 1. 地标平院与山脚保护圈
      let w = 1;
      for (const [site, r0, r1] of MICRO_SITE_GUARDS) {
        const d = Math.hypot(x - site.x, z - site.z);
        if (d <= r0) return 0;
        if (d < r1) w = Math.min(w, smooth(d, r0, r1));
      }
      // 2. 漫步镜头保护圈（覆盖全部 8 个漫步机位与 FITTED 民居）
      for (const [cx, cz, r0, r1] of [[-226, 24, 46, 66], [-52, 82, 52, 72]]) {
        const d = Math.hypot(x - cx, z - cz);
        if (d <= r0) return 0;
        if (d < r1) w = Math.min(w, smooth(d, r0, r1));
      }
      // 3. 引桥退让
      const road = roadAt(x, z);
      if (road) {
        if (road.distance <= 14) return 0;
        if (road.distance < 26) w = Math.min(w, smooth(road.distance, 14, 26));
      }
      // 4. 江岸与湖岸退让
      const rd = segDistToRings(x, z, MICRO_RIVER_RINGS, 64);
      if (rd <= 30) return 0;
      if (rd < 64) w = Math.min(w, smooth(rd, 30, 64));
      const ld = segDistToRings(x, z, LAKES, 52);
      if (ld <= 24) return 0;
      if (ld < 52) w = Math.min(w, smooth(ld, 24, 52));
      // 5. 内陆主干道轻度压低
      for (const { ax, az, dx, dz, squared } of inlandRoadSegments) {
        const t = THREE.MathUtils.clamp(((x - ax) * dx + (z - az) * dz) / squared, 0, 1);
        const id = Math.hypot(x - ax - dx * t, z - az - dz * t);
        if (id < 14) w = Math.min(w, THREE.MathUtils.lerp(.30, 1, smooth(id, 4, 14)));
      }
      h *= w;
      if (MICRO_CORE_BOXES.some(([x0, z0, x1, z1]) => x >= x0 && x <= x1 && z >= z0 && z <= z1)) {
        h = Math.min(h, .18);
      }
      return h;
    };
    const SUB = 1, cols = (MICRO_FIELD.nx - 1) * SUB + 1, rows = (MICRO_FIELD.nz - 1) * SUB + 1;
    const pos = new Float32Array(cols * rows * 3), points = [], idx = [];
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
      const x = MICRO_FIELD.x0 + i / SUB * MICRO_FIELD.dx;
      const z = MICRO_FIELD.z0 + j / SUB * MICRO_FIELD.dz;
      const k = (j * cols + i) * 3;
      const land = onLand(x, z);
      const lift = land ? microRise(x, z) : 0;
      const y = lift > .006 ? LAND_Y + lift : LAND_Y - .018;
      pos[k] = x; pos[k + 1] = y; pos[k + 2] = z;
      points.push([x, y, z]);
    }
    for (let j = 0; j < rows - 1; j++) for (let i = 0; i < cols - 1; i++) {
      const a = j * cols + i, b = a + 1, c = a + cols, d = c + 1;
      for (const tri of [[a, c, b], [b, c, d]]) {
        const [p, q, r] = tri.map(k => points[k]);
        if (Math.max(p[1], q[1], r[1]) <= LAND_Y + .016 || !triangleOnLand(p, q, r)) continue;
        idx.push(...tri);
        groundTriangle(microGround, p, q, r);
      }
    }
    if (idx.length) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      g.setIndex(idx); g.computeVertexNormals();
      const microMesh = new THREE.Mesh(g, M.land);
      microMesh.name = '三镇微地形台地';
      microMesh.userData.landscapeSurface = { group: '三镇陆地', name: '三镇微地形台地', material: 'Land' };
      microMesh.raycast = function () {};
      scene.add(microMesh);
    }
  }
  // Align the long terrace face to the shore at the foot of Guishan.
  const qcSite = {
    x: AT.qc.x-9, z: AT.qc.z-5, y: LAND_Y+2.8, yaw: 1.16,
    scaleX: .85, scaleY: .92, scaleZ: .60
  };
  const qcCos = Math.cos(qcSite.yaw), qcSin = Math.sin(qcSite.yaw);
  function cutForQingchuan(x, z, y) {
    const dx = x-qcSite.x, dz = z-qcSite.z;
    const u = (qcCos*dx-qcSin*dz)/qcSite.scaleX, v = (qcSin*dx+qcCos*dz)/qcSite.scaleZ;
    const side = Math.max(-24.7-u, u-27.7, 0);
    const rear = Math.max(0, -7.7-v);
    const front = Math.max(0, v-25);
    const blend = THREE.MathUtils.smoothstep(Math.hypot(side*qcSite.scaleX, Math.max(rear,front)*qcSite.scaleZ), 0, 8);
    if (blend === 1) return y;
    // The uphill terrace meets the deck below its coping. The front lands at the bank walk.
    const frontGrade = THREE.MathUtils.smoothstep(v, 3.5, 10.5);
    const grade = THREE.MathUtils.lerp(qcSite.y-.16, LAND_Y+.07, frontGrade);
    return Math.min(y, THREE.MathUtils.lerp(grade, y, blend));
  }
  // Hillside landmarks stand on cut terraces. Each seat is the landmark's floor plan as placed in
  // 04-scene.js (centre, yaw, scale, local footprint); hill ground inside it is levelled to the
  // slope's own height at the centre, and the uphill ground falls to that terrace over a short bank.
  const BAOTONG_COURT = 2.97;
  // Keep the measured anchor separate from the hand-drawn city's position.
  const atlasLayout = Object.entries(ATLAS_SITES).map(([key, site]) => {
    const measured = AT[key] = geo(...site.point);
    const [dx, dz] = site.shift || [0, 0];
    const at = { x: measured.x + dx, z: measured.z + dz };
    const yaw = THREE.MathUtils.degToRad(180 - site.bearing);
    const [x0, , z0, x1, height, z1] = ATLAS_MODELS[key].bounds;
    return { key, at, yaw, scale: site.scale, x: [x0, x1], z: [z0, z1], height, level: site.terrace };
  });

  // These two sites share a forecourt. The plate gives both GPS fixes,
  // while the connected city uses one local axis to align the two aprons.
  const exhibition = atlasLayout.find(site => site.key === 'whiec');
  const conference = atlasLayout.find(site => site.key === 'whicc');
  if (exhibition && conference) {
    conference.at = {
      x: exhibition.at.x - 290 * Math.sin(exhibition.yaw) * exhibition.scale,
      z: exhibition.at.z - 290 * Math.cos(exhibition.yaw) * exhibition.scale
    };
  }

  // A single local scale keeps the four gateways in survey order on the enlarged ridge.
  // The bell court moves clear of the tower plinth. Levels are in the map's exaggerated relief.
  const ridgeSites = [
    ['park_bell',   114.29797695, 30.54676405, 292.2, .46,  6.75, 6.5, -6.5, 6.5],
    ['park_spring', 114.3005668,  30.5464944,  280.8, .46,  7.35, 3.5, -1.3, 1.3],
    ['park_summer', 114.3009703,  30.5464191,  280.8, .46,  7.45, 3.5, -1.3, 1.3],
    ['park_autumn', 114.3013896,  30.5463478,  280.8, .46,  7.45, 3.5, -1.3, 1.3],
    ['park_winter', 114.3016736,  30.5463114,  280.8, .46,  7.10, 3.5, -1.3, 1.3],
    ['park_yuefei', 114.30331,    30.54598,    288.0, .50,  3.25, 13, -11.2, 5]
  ].map(([key, lon, lat, bearing, scale, level, half, back, front]) => {
    const measured = geo(lon, lat), at = { x: measured.x * 2.4, z: measured.z * 2.4 };
    if (key === 'park_bell') { at.x += 5.2; at.z -= 4.9; }
    return {key, at, level, scale, yaw: THREE.MathUtils.degToRad(180-bearing),
      x: [-half, half], z: [back,front]};
  });
  const ridgeCourts = atlasLayout.filter(s => s.key === 'baiyun' || s.key === 'luomei');
  const ridgePlatforms = [...ridgeSites, ...ridgeCourts];
  const baiyunLevel = ATLAS_SITES.baiyun.terrace, luomeiLevel = ATLAS_SITES.luomei.terrace;
  const ridgeRoute = [
    { x: 11.68, z: -2.13, y: 7.75 }, { x: 13.7, z: -2.2, y: 7.75 },
    { x: 18, z: -2.4, y: ridgeSites[0].level }, { x: 29.3, z: -.2, y: ridgeSites[0].level },
    { x: 39, z: .1, y: baiyunLevel }, { x: 48.9, z: 1.7, y: baiyunLevel },
    { x: 57.8, z: 4.9, y: 6.6 }
  ];
  for (const seat of ridgeSites.slice(1)) {
    const landing = seat.key === 'park_yuefei' ? 5.5 : 1.34;
    for (const t of [landing, -landing]) ridgeRoute.push({
      x: seat.at.x + t*Math.sin(seat.yaw), z: seat.at.z + t*Math.cos(seat.yaw), y: seat.level
    });
  }
  const ridgeSpur = [
    {x:54.7,z:3.8,y:baiyunLevel}, {x:54.75,z:7.3,y:6.1}, {x:55,z:14.45,y:5.5},
    {x:55.75,z:18,y:luomeiLevel}, {x:56,z:23.5,y:luomeiLevel}
  ];
  function ridgeBed(x, z, grade) {
    // Cut one continuous shelf. Projecting an entire street over the raw DEM leaves a
    // sheer stone wall on the south face of Snake Hill rather than a walkable path.
    if (x < 11 || x > 136 || z < -27 || z > 41) return grade;
    for (let i=1; i<ridgeRoute.length; i++) {
      const a = ridgeRoute[i-1], b = ridgeRoute[i];
      if (x > b.x) continue;
      const f = (x-a.x)/(b.x-a.x);
      const d = Math.abs(z-THREE.MathUtils.lerp(a.z, b.z, f));
      const amount = THREE.MathUtils.smoothstep(x, 11, 14) * (1-THREE.MathUtils.smoothstep(d, 2.6, 7));
      grade = THREE.MathUtils.lerp(grade, THREE.MathUtils.lerp(a.y, b.y, f), amount);
      break;
    }
    if (x > 49 && x < 62 && z >= ridgeSpur[0].z && z < 28) {
      for (let i=1; i<ridgeSpur.length; i++) {
        const a = ridgeSpur[i-1], b = ridgeSpur[i];
        if (z > b.z && i < ridgeSpur.length-1) continue;
        const f = THREE.MathUtils.clamp((z-a.z)/(b.z-a.z), 0, 1);
        const d = Math.abs(x-THREE.MathUtils.lerp(a.x, b.x, f));
        const weight = (1-THREE.MathUtils.smoothstep(d, 1.85, 5.4)) *
          (1-THREE.MathUtils.smoothstep(z, 24.5, 28)) * THREE.MathUtils.smoothstep(z, 3.8, 5.1);
        grade = THREE.MathUtils.lerp(grade, THREE.MathUtils.lerp(a.y, b.y, f), weight);
        break;
      }
    }
    let foundation = 0;
    for (const seat of ridgePlatforms) {
      const dx = x - seat.at.x, dz = z - seat.at.z;
      const c = Math.cos(seat.yaw), s = Math.sin(seat.yaw);
      const along = c*dx - s*dz, across = s*dx + c*dz;
      const distance = Math.hypot(Math.max(0, Math.abs(along) - seat.x[1]*seat.scale),
        Math.max(0, seat.z[0]*seat.scale - across, across - seat.z[1]*seat.scale));
      // Hold the footprint and the vertices used for interpolation through the
      // .49 rise/run slope pass. Taper the fill into the surrounding hillside.
      foundation = Math.max(foundation, seat.level - Math.max(0, distance - 1.65) * .47);
      const width = seat.key === 'park_bell' || seat.key === 'park_yuefei' ? 5.5 : 3.1;
      grade = THREE.MathUtils.lerp(seat.level, grade, THREE.MathUtils.smoothstep(distance, 1.5, width));
    }
    return Math.max(grade, foundation);
  }

  const SEAT_APRON = 1.6, SEAT_BANK = 7;
  const landmarkSeats = [
    // Cut into the exaggerated hillside without covering an older summit or its stairs.
    ...atlasLayout.filter(site => site.level !== undefined).map(site => ({ ...site, apron: 3, bank: 5, fill: site.level > LAND_Y ? 4 : 0 })),
    // 九一二操场居两院之间，与工学院同轴。保留两侧山坡，跑道内不抬坡。
    ...atlasLayout.filter(s => s.key === 'whuadmin').map(s =>
      ({ ...s, x: [-20, 20], z: [36, 105], level: LAND_Y, apron: 1.1, bank: 3 })),
    // The Yellow Crane Tower stands on Snake Hill's ridge, which keeps climbing east of it. Level
    // its stone terrace and both stair flights (tools/blender/tower.py: plinth 12.2, flights to
    // 15.4) and cut the eastern ridge back to that floor, so the plinth shows on every side.
    { at: AT.tower, yaw: .18, scale: .88, x: [-12.4, 12.4], z: [-15.6, 15.6], fill: 19, bank: 14 },
    // The side courts extend to the back wall and the twin carriage ramps reach the forecourt.
    { at: AT.honglou, yaw: 0, scale: .44, x: [-38.9, 38.9], z: [-22.28, 30.94], level: LAND_Y + .32, apron: 2.2, bank: 11, fill: 5 },
    // Round the drop below the dormitory apron without raising the north edge of this DEM tile.
    { at: AT.wuda, yaw: Math.PI-.08, scale: .74, x: [-24.8, 24.8], z: [-7.83, 7.27], fill: 12 },
    // Baotong's halls step down from the pagoda court to the plain. The court keeps the height
    // the temple was modelled for, 2.97 above the plain, wherever the finer survey puts the crest.
    { at: AT.hongshan, yaw: 0, scale: .74, x: [-13.6, 13.6], z: [-9.6, 7.5], level: LAND_Y + BAOTONG_COURT, bank: 16, fill: 10 },
    // The ancestral hall's step sits a little above the plain; a tight apron keeps the stairs clear.
    { at: AT.hongshan, yaw: 0, scale: .74, x: [-3.2, 3.2], z: [10.2, 12.75], level: LAND_Y + .23, apron: .3, bank: 2.5 },
    // 大雄宝殿与山门的台基同高。上院的填方在殿后收住，避免覆住中、下院石阶。
    { at: AT.hongshan, yaw: 0, scale: .74, x: [-8.6, 8.6], z: [14.42, 24.83], level: LAND_Y, apron: .9, bank: 4.4 },
    // Chutian's stone podium (and the foot of its front stair) stands on the summit, not over the
    // gullies the 30 m survey finds beneath its west side: the hill itself is filled up to the
    // podium's footing and falls back to the slope over a broad shoulder.
    { at: AT.chutian, yaw: 0, scale: .82, x: [-14.3, 14.3], z: [-14.1, 12.5], drop: .64, apron: 1.2, bank: 14, fill: 22 },
    // Carry the stair shoulder down the south slope to the mountain path, clear of the lake.
    { at: AT.chutian, yaw: 0, scale: .82, x: [-6, 6], z: [12.5, 26.5], drop: .64, apron: .8, bank: 4, fill: 17 }
  ].map(seat => {
    const edge = Math.hypot(Math.max(...seat.x.map(Math.abs)), Math.max(...seat.z.map(Math.abs)));
    const reach = edge * seat.scale + (seat.apron ?? SEAT_APRON) + Math.max(seat.bank ?? SEAT_BANK, seat.fill ?? 0);
    return { ...seat, reach, cos: Math.cos(seat.yaw), sin: Math.sin(seat.yaw) };
  });
  const hillRise = h => {
    const toe = THREE.MathUtils.smoothstep(h, .04, 1.45);
    return LAND_Y + (.03+h)*toe - .075*(1-toe);
  };
  // Keep the dormitory's low saddle and allow a gradual crest beyond the roof.
  function luojiaRise(y, terrace) {
    const rise = y - terrace;
    if (rise <= 0) return y;
    const scale = THREE.MathUtils.lerp(1, .75, rise / (rise + .2));
    return terrace + rise * scale;
  }
  function cutForSeats(field, x, z, y) {
    for (const seat of landmarkSeats) {
      const dx = x-seat.at.x, dz = z-seat.at.z;
      if (Math.abs(dx) > seat.reach || Math.abs(dz) > seat.reach) continue;
      const u = (seat.cos*dx-seat.sin*dz)/seat.scale, v = (seat.sin*dx+seat.cos*dz)/seat.scale;
      const outside = Math.hypot(Math.max(0, seat.x[0]-u, u-seat.x[1]), Math.max(0, seat.z[0]-v, v-seat.z[1]))*seat.scale;
      const apron = seat.apron ?? SEAT_APRON, bank = seat.bank ?? SEAT_BANK, fill = seat.fill ?? 0;
      if (outside >= apron+Math.max(bank, fill)) continue;
      seat.pads ??= new Map();
      if (!seat.pads.has(field)) seat.pads.set(field, seat.level ?? hillRise(sampleField(field, seat.at.x, seat.at.z)) - (seat.drop ?? 0));
      const pad = seat.pads.get(field);
      // 西园与主台共用山脊标高。牌坊前的坡地与归鹤池池底各留一层铺装厚度。
      if (seat.at === AT.tower && u < -11) {
        const court = THREE.MathUtils.smoothstep(u, -25, -20);
        const d = Math.hypot(Math.max(-29-u, u+13, 0), Math.max(-20.5-v, v-10, 0));
        y = Math.min(y, THREE.MathUtils.lerp(pad-1.84+1.45*court, y, THREE.MathUtils.smoothstep(d,0,6)));
      }
      // Level the floor and its apron; beyond that only cut, so the downhill side keeps its own slope,
      // unless the seat also fills: then the ground below the pad swells up to meet it.
      if (outside <= apron) y = pad;
      else {
        y = Math.min(y, THREE.MathUtils.lerp(pad, y, THREE.MathUtils.smoothstep(outside, apron, apron+bank)));
        if (fill) y = Math.max(y, THREE.MathUtils.lerp(pad, y, THREE.MathUtils.smoothstep(outside, apron, apron+fill)));
      }
    }
    return y;
  }
  const hillGround = new Map();
  const HILLS = GEO.hills.map(t => {
    const f = hillField(t), pk = geo(t.peak[0], t.peak[1]), guishan = t.name === '龟山', sheshan = t.name === '蛇山';
    const dormTerrace = t.name === '珞珈山' ? hillRise(sampleField(f, AT.wuda.x, AT.wuda.z)) : null;
    // 龟蛇双山在桥头与院落密集处加密，坡面和碰撞取样共用网格。
    const SUB = (guishan || sheshan) ? 2 : (Math.abs(f.dx) > 4 ? 3 : 1);
    const cols = (f.nx - 1) * SUB + 1, rows = (f.nz - 1) * SUB + 1;
    const pos = new Float32Array(cols * rows * 3), idx = [], points = [];
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
      const x = f.x0 + i / SUB * f.dx, z = f.z0 + j / SUB * f.dz, h = sampleField(f, x, z), k = (j * cols + i) * 3;
      const coast = groundSampler(coastGround, x, z);
      const y = dormTerrace == null ? hillRise(h) : luojiaRise(hillRise(h), dormTerrace);
      pos[k] = x - pk.x;
      let grade = cutForSeats(f, x, z, guishan ? cutForQingchuan(x,z,y) : y);
      if (sheshan) grade = ridgeBed(x, z, grade);
      // A seat that fills its footing keeps the hill there even where the shore bank would take over;
      // likewise let Guishan's steep bridgehead bluff (away from Qingchuan's low quay) rise cleanly behind the revetment.
      const filled = grade > y+.05;
      const bluffKeep = guishan && Math.hypot(x - AT.qc.x, z - AT.qc.z) > 25 && grade > LAND_Y + 1.05;
      if (!onLand(x, z)) {
        pos[k+1] = -.12;
      } else if (Number.isFinite(coast) && !filled) {
        if (bluffKeep) {
          const shoreBlend = THREE.MathUtils.smoothstep(coast, .32, .86);
          pos[k+1] = THREE.MathUtils.lerp(coast - .05, cutForApproach(x, z, cutForInlandRoads(x, z, grade)), shoreBlend);
        } else {
          pos[k+1] = -.12;
        }
      } else {
        pos[k+1] = cutForApproach(x,z,cutForInlandRoads(x,z,grade));
      }
      pos[k+2] = z - pk.z;
      points.push([x, pos[k+1], z]);
    }
    // 道路切坡、台基回填与临水退让之后统一修坡，网格、种植和相机共用同一组顶点。
    const heights = Float32Array.from(points, p => p[1]);
    limitRelief(heights, cols, rows, Math.abs(f.dx)*.49/SUB, Math.abs(f.dz)*.49/SUB);
    for (let i = 0; i < points.length; i++) pos[3*i+1] = points[i][1] = heights[i];
    for (let j = 0; j < rows - 1; j++) for (let i = 0; i < cols - 1; i++) {
      const a = j * cols + i, b = a + 1, c = a + cols, d = c + 1;
      for (const tri of [[a, c, b], [b, c, d]]) {
        const [p, q, r] = tri.map(k => points[k]);
        if (Math.max(p[1], q[1], r[1]) <= LAND_Y-.05 || !triangleOnLand(p, q, r)) continue;
        idx.push(...tri);
        groundTriangle(hillGround, p, q, r);
      }
    }
    const hillFlow = new Float32Array(cols * rows * 3);
    const stepX = f.dx / SUB, stepZ = f.dz / SUB;
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
      const yAt = (ii, jj) => pos[(Math.min(rows - 1, Math.max(0, jj)) * cols + Math.min(cols - 1, Math.max(0, ii))) * 3 + 1];
      const yC = yAt(i, j), yL = yAt(i - 1, j), yR = yAt(i + 1, j), yD = yAt(i, j - 1), yU = yAt(i, j + 1);
      const hx = (yR - yL) / (2 * stepX), hz = (yU - yD) / (2 * stepZ);
      const fx = -hx, fz = -hz, fl = Math.hypot(fx, fz);
      const lap = (yL + yR + yD + yU) * .25 - yC;
      const k = (j * cols + i) * 3;
      hillFlow[k] = fl > 1e-4 ? fx / fl : 0;
      hillFlow[k + 1] = fl > 1e-4 ? fz / fl : 1;
      hillFlow[k + 2] = THREE.MathUtils.clamp(-lap / .32, 0, 1);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('hillFlow', new THREE.BufferAttribute(hillFlow, 3));
    g.setIndex(idx); g.computeVertexNormals();
    const mesh = new THREE.Mesh(g, M.hill); mesh.position.set(pk.x, 0, pk.z);
    mesh.name = t.name || '城郊低岭';
    mesh.userData.landscapeSurface = { group: '山林', name: mesh.name, material: 'Hills' };
    scene.add(mesh);
    return { name: t.name, f, mesh, peak: pk, x0: f.x0, x1: f.x0 + (f.nx - 1) * f.dx, z0: f.z0, z1: f.z0 + (f.nz - 1) * f.dz };
  });
  const HILL = {}; HILLS.forEach(h => { if (h.name) HILL[h.name] = h; });
  const landSurface = (x, z) => Math.max(landHeight(x, z), groundSampler(hillGround, x, z));
  const coastOrPlain = (x, z) => {
    const shore = groundSampler(coastGround, x, z);
    return Number.isFinite(shore) ? shore : LAND_Y;
  };
  const hillOnlyTop = (x, z) => onLand(x, z) ? Math.max(coastOrPlain(x, z), groundSampler(hillGround, x, z)) : 0;
  const terrainTop = (x, z) => onLand(x, z) ? landSurface(x, z) : 0;
  const reliefAt = (x, z) => Math.max(0, terrainTop(x, z)-LAND_Y);
  const plantingSurface = (x, z) => onLand(x, z) ? Math.max(landSurface(x, z), groundSampler(shoulderGround, x, z)) : null;

  // Restore Snake Hill's western promontory (蛇山武昌矶, west of the coarse 90m SRTM x0 = -60.4 edge)
  // so the Wuchang bridgehead and railway portal nestle into hillside shoulders below Yellow Crane Tower's west court.
  (function buildWuchangBridgeBluff() {
    const rows = 26, cols = 28, vertices = [], points = [], indices = [], raised = [];
    for (let r = 0; r <= rows; r++) for (let c = 0; c <= cols; c++) {
      const s = -84 - (r / rows) * 58;          // s in [-84, -142]
      const u = -25 + (c / cols) * 43;          // u in [-25 (NE toward Tower), +18 (SW flank)]
      const p = bridgeLocal(u, 0, s);
      const wx = p.x, wz = p.z, land = onLand(wx, wz);
      const base = land ? (plantingSurface(wx, wz) ?? LAND_Y) : -.12;
      let swell = 0;
      if (land) {
        const alongRise = THREE.MathUtils.smoothstep(-s, 86, 106) * (1 - THREE.MathUtils.smoothstep(-s, 124, 141));
        // North-east lobe rises smoothly to meet Yellow Crane Tower's west lower court (< 3.85 so lowCourt 4.66 stays proud).
        const neLobe = Math.exp(-(((u + 11.5) / 9.2) ** 2) - (((s + 113) / 19.5) ** 2)) * 2.95;
        // South-west shoulder cradles the approach arches and tapers to 0 before wuhanLink (z >= 16.5).
        const swClear = 1 - THREE.MathUtils.smoothstep(wz, 11.5, 16.2);
        const swLobe = Math.exp(-(((u - 9.2) / 6.8) ** 2) - (((s + 108) / 16.5) ** 2)) * 1.55 * swClear;
        const spine = Math.exp(-((u / 13.5) ** 2)) * alongRise * 1.35 * swClear;
        swell = Math.min(3.78, LAND_Y + .35 + neLobe + swLobe + spine);
      }
      const target = land ? cutForApproach(wx, wz, Math.max(base, swell)) : -.12;
      const y = land ? Math.max(base - .02, target) : -.12;
      const pt = [wx, y, wz];
      points.push(pt); vertices.push(...pt);
      raised.push(land && y - base > .035);
    }
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const a = r * (cols + 1) + c, b = a + 1, d0 = a + cols + 1, d1 = d0 + 1;
      for (const [i0, i1, i2] of [[a, d0, b], [b, d0, d1]]) {
        if (![i0, i1, i2].some(k => raised[k])) continue;
        const pa = points[i0], pb = points[i1], pc = points[i2];
        if (!triangleOnLand(pa, pb, pc)) continue;
        const area = (pb[2] - pa[2]) * (pc[0] - pa[0]) - (pb[0] - pa[0]) * (pc[2] - pa[2]);
        if (Math.abs(area) < 1e-6) continue;
        if (area < 0) indices.push(i0, i1, i2); else indices.push(i0, i2, i1);
      }
    }
    if (indices.length) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3));
      geo.setIndex(indices); geo.computeVertexNormals();
      if (typeof attachHillFlow === 'function') attachHillFlow(geo);
      const mesh = new THREE.Mesh(geo, M.hill);
      mesh.name = '蛇山武昌矶山肩';
      mesh.userData.landscapeSurface = { group: '山林', name: mesh.name, material: 'Hills' };
      mesh.raycast = function () {};
      registerPlantingSurface(geo);
      scene.add(mesh);
      app.cleanups.push(() => geo.dispose());
    }
    // 蛇山武昌矶临江岩壁：沿西鼻陡坎补青灰层理岩崖，与汉阳禹功矶隔江对峙。
    const cliffRows = 12, cliffCols = 16, cliffPts = [], cliffIdx = [];
    for (let r = 0; r <= cliffRows; r++) for (let c = 0; c <= cliffCols; c++) {
      const s = -86 - (r / cliffRows) * 34;
      const u = -21 + (c / cliffCols) * 18;
      const p = bridgeLocal(u, 0, s);
      const wx = p.x, wz = p.z;
      const land = onLand(wx, wz);
      const groundY = land ? (plantingSurface(wx, wz) ?? LAND_Y) : .05;
      const alongMask = THREE.MathUtils.smoothstep(-s, 87, 94) * (1 - THREE.MathUtils.smoothstep(-s, 112, 120));
      const sideMask = THREE.MathUtils.smoothstep(u, -21, -17) * (1 - THREE.MathUtils.smoothstep(u, -8.5, -3));
      const mask = alongMask * sideMask * (land ? 1 : 0);
      const ledge = Math.sin(s * .68 + u * .45) * .28 + Math.cos(s * 1.45 - u * .82) * .16;
      const faceY = mask > .02
        ? Math.max(groundY - .12, Math.min(3.55, LAND_Y + .15 + (1.65 + ledge) * mask))
        : groundY - .18;
      cliffPts.push([wx, faceY, wz]);
    }
    const cliffVerts = cliffPts.flat();
    for (let r = 0; r < cliffRows; r++) for (let c = 0; c < cliffCols; c++) {
      const a = r * (cliffCols + 1) + c, b = a + 1, d0 = a + cliffCols + 1, d1 = d0 + 1;
      for (const [i0, i1, i2] of [[a, d0, b], [b, d0, d1]]) {
        const pa = cliffPts[i0], pb = cliffPts[i1], pc = cliffPts[i2];
        if (Math.max(pa[1], pb[1], pc[1]) <= LAND_Y + .18 || !triangleOnLand(pa, pb, pc)) continue;
        const area = (pb[2] - pa[2]) * (pc[0] - pa[0]) - (pb[0] - pa[0]) * (pc[2] - pa[2]);
        if (Math.abs(area) < 1e-6) continue;
        if (area < 0) cliffIdx.push(i0, i1, i2); else cliffIdx.push(i0, i2, i1);
      }
    }
    if (cliffIdx.length) {
      const cGeo = new THREE.BufferGeometry();
      cGeo.setAttribute('position', new THREE.Float32BufferAttribute(cliffVerts, 3));
      cGeo.setIndex(cliffIdx); cGeo.computeVertexNormals();
      const cMat = inkMat(.16, false, ['#636b64', '#a8ab9e']);
      cMat.defines.TIDAL_STONE = 1;
      const cMesh = new THREE.Mesh(cGeo, cMat);
      cMesh.name = '蛇山武昌矶临江岩壁';
      cMesh.userData.landscapeSurface = { group: '山林', name: cMesh.name, material: 'ShoreStone' };
      cMesh.raycast = function () {};
      scene.add(cMesh);
      app.cleanups.push(() => { cGeo.dispose(); cMat.dispose(); });
    }
  })();

  // The painted ridges extend into the outer campuses. Lower the actual mesh
  // around them, including a camera setback and a full grid cell of margin.
  const ridgeCampuses = atlasLayout.filter(s => ATLAS_SITES[s.key].campus).map(s => s.at);
  function ridgeClearance(x, z) {
    let clearance = Infinity;
    for (const river of [YZ, HAN]) for (let i = 0; i < river.s.length-1; i += 3) {
      const a = river.s[i], b = river.s[Math.min(i+3,river.s.length-1)];
      const dx = b.p.x-a.p.x, dz = b.p.z-a.p.z, lengthSq = dx*dx+dz*dz;
      const t = THREE.MathUtils.clamp(((x-a.p.x)*dx+(z-a.p.z)*dz)/lengthSq,0,1);
      const across = Math.hypot(x-a.p.x-t*dx,z-a.p.z-t*dz);
      clearance = Math.min(clearance, across-THREE.MathUtils.lerp(a.w,b.w,t));
    }
    let height = THREE.MathUtils.smoothstep(clearance, 35, 280);
    for (const at of ridgeCampuses) {
      if (Math.abs(at.z-z) > 240 || Math.abs(at.x-x) > 240) continue;
      height = Math.min(height, THREE.MathUtils.smoothstep(Math.hypot(at.x-x, at.z-z), 112, 240));
    }
    return height;
  }

  // 远山：层层淡出，烘托「烟波浩渺」
  const distantRidgeMeshes = [];
  const ridgeFogFar = { value: 3400 };
  function ridgeNoise(t) {
    const i = Math.floor(t), f = t - i;
    const sample = k => THREE.MathUtils.euclideanModulo(Math.sin(k * 127.1 + 31.7) * 43758.5453, 1) * 2 - 1;
    return THREE.MathUtils.lerp(sample(i), sample(i + 1), f * f * (3 - 2 * f));
  }
  [
    { z:  -980, tone: .24, n: 10, h: 96,  w: 390 },
    { z: -1360, tone: .44, n: 9,  h: 149, w: 520 },
    { z:  1080, tone: .32, n: 9,  h: 111, w: 442 },
    { z:  1520, tone: .52, n: 8,  h: 164, w: 559 }
  ].forEach(Lr => {
    const mat = inkMat(.34 + Lr.tone * .22, false, ['#606662', '#bcbdb7'], null, { foot: 1 });
    mat.transparent = true;
    mat.depthWrite = false;
    mat.defines = { RIDGE_CLOUD: 1 };
    mat.extensions.derivatives = true;
    mat.uniforms.uFar = ridgeFogFar;
    for (let i = 0; i < Lr.n; i++) {
      const x = (i - (Lr.n - 1) / 2) * Lr.w * .95 + (rnd() - .5) * 200 + 200;
      const radius = Lr.w * (.88 + rnd() * .5), height = Lr.h * (.55 + rnd() * .7);
      const z = Lr.z + (rnd() - .5) * 160, depth = Lr.w * .46;
      const geometry = new THREE.PlaneGeometry(2, 2, 56, 8);
      geometry.rotateX(-Math.PI / 2);
      const vertices = geometry.attributes.position;
      for (let j = 0; j < vertices.count; j++) {
        const along = vertices.getX(j), across = vertices.getZ(j);
        const worldX = x + along * radius;
        // 中间一行是蜿蜒的分水岭；山腹向两侧跌落，边沿在纸面下接平。
        const spine = .19 * ridgeNoise((worldX + z) / 210);
        const offsetZ = depth * (across + spine * (1 - Math.abs(across)));
        const worldZ = z + offsetZ, station = worldX + worldZ * .23;
        const folds = Math.cos(station / 62 + 1.2 * ridgeNoise(station / 300));
        const peaks = .94 + .17 * ridgeNoise(station / 180) + .14 * folds;
        const shoulder = 1 - THREE.MathUtils.smoothstep(Math.abs(along), .30, 1);
        const flank = shoulder * (1 - across * across) ** 2;
        vertices.setXYZ(j, along * radius, flank * peaks * ridgeClearance(worldX, worldZ), offsetZ);
      }
      geometry.computeVertexNormals();
      const ridge = new THREE.Mesh(geometry, mat);
      ridge.position.set(x, -6, z);
      ridge.scale.y = height;
      ridge.userData.landscapeSurface = { group: '远山', name: '远岭 ' + Lr.z + ' · ' + (i+1), material: 'DistantRidge' };
      distantRidgeMeshes.push(ridge);
      scene.add(ridge);
    }
  });

  // 市界沙盘。裁剪和案几阴影共用带符号距离图，凹湾处不会像外扩多边形那样相互穿插。
  function cityEdgeTexture(points) {
    const size = 1024, band = 16;
    const xs = points.map(p => p[0]), zs = points.map(p => p[1]);
    const x0 = Math.min(...xs), z0 = Math.min(...zs);
    const pixel = Math.max(Math.max(...xs) - x0, Math.max(...zs) - z0) / (size - 2*band - 4);
    const rect = pedestalU.uEdgeRect.value;
    rect.set(x0 - pixel*(band+2), z0 - pixel*(band+2), size*pixel, size*pixel);
    const loop = points.map(([x,z]) => [(x-rect.x)/pixel-.5, (z-rect.y)/pixel-.5]);
    const rows = Array.from({length:size}, () => []);
    const data = new Uint8Array(size*size);
    // 只在边界附近算线段距离；扫描线过奇数次时在市界内。
    for (let i = 0; i < loop.length; i++) {
      const [x,z] = loop[i], [u,v] = loop[(i+1)%loop.length];
      const dx = u-x, dz = v-z, len2 = dx*dx+dz*dz;
      for (let j = Math.ceil(Math.min(z,v)); j < Math.max(z,v); j++) rows[j].push(x + dx*(j-z)/dz);
      for (let j = Math.ceil(Math.min(z,v)-band); j <= Math.max(z,v)+band; j++) {
        for (let k = Math.ceil(Math.min(x,u)-band); k <= Math.max(x,u)+band; k++) {
          const t = Math.max(0, Math.min(1, ((k-x)*dx + (j-z)*dz)/len2));
          const a = k-x-dx*t, b = j-z-dz*t;
          const ink = Math.round(127 * (1 - Math.sqrt(a*a + b*b)/band));
          if (ink > data[j*size+k]) data[j*size+k] = ink;
        }
      }
    }
    rows.forEach((row,j) => {
      row.sort((a,b) => a-b);
      for (let i = 0; i < row.length; i+=2) {
        for (let k = Math.ceil(row[i]); k < row[i+1]; k++) data[j*size+k] = 255 - data[j*size+k];
      }
    });
    const format = typeof renderer !== 'undefined' && renderer.capabilities.isWebGL2 ? THREE.RedFormat : THREE.LuminanceFormat;
    const tex = new THREE.DataTexture(data, size, size, format);
    tex.magFilter = tex.minFilter = THREE.LinearFilter;
    tex.needsUpdate = true;
    return tex;
  }

  function buildPedestal() {
    const group = new THREE.Group();
    group.name = '立体沙盘底座';
    group.visible = false;
    const disposables = [];
    const trackGeo = g => { disposables.push(g); return g; };
    const trackMat = m => {
      m.uniforms = m.uniforms || {};
      m.uniforms.uPedestal = { value: 0 };
      disposables.push(m);
      return m;
    };
    const trackPlain = m => { disposables.push(m); return m; };
    const muteRaycast = obj => { obj.raycast = function () {}; return obj; };

    const BASE_Y = -55, PLINTH_MID_Y = -58, PLINTH_BOT_Y = -63, SHADOW_Y = -63.4;
    // 主外环已按市域尺度去掉碎边，再做两轮切角，收圆地表、岩层与台脚的转折。
    let corners = GEO.outline;
    for (let pass = 0; pass < 2; pass++) {
      corners = corners.flatMap(([x,z], i) => {
        const [u,v] = corners[(i+1)%corners.length];
        return [[.75*x+.25*u,.75*z+.25*v], [.25*x+.75*u,.25*z+.75*v]];
      });
    }
    const count = corners.length;
    const mask = cityEdgeTexture(corners);
    pedestalU.uCityEdge.value = mask;
    disposables.push(mask);
    group.userData.frame = { points: corners, bottom: PLINTH_BOT_Y, top: 26 };
    const edgeNormals = corners.map((a, i) => {
      const b = corners[(i + 1) % count];
      const dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz) || 1;
      return [dz / len, -dx / len];
    });
    const cornerMiters = corners.map((_, i) => {
      const n0 = edgeNormals[(i + count - 1) % count], n1 = edgeNormals[i];
      const denom = 1 + n0[0] * n1[0] + n0[1] * n1[1];
      return [(n0[0] + n1[0]) / denom, (n0[1] + n1[1]) / denom];
    });
    const offsetCorners = d => corners.map((p, i) => [p[0] + cornerMiters[i][0] * d, p[1] + cornerMiters[i][1] * d]);

    // 沿整条外环找岸线。一个江口可以跨越多个转弯，河床曲线只在两岸归零。
    const samples = [], banks = [];
    let length = 0;
    for (const [i, a] of corners.entries()) {
      const b = corners[(i+1)%count], [nx,nz] = edgeNormals[i];
      const len = Math.hypot(b[0]-a[0], b[1]-a[1]);
      const landAt = d => onLand(a[0]-nz*d, a[1]+nx*d);
      const steps = Math.ceil(len / 10);
      let land = landAt(0);
      for (let k = 0; k < steps; k++) {
        let lo = len*k/steps, hi = len*(k+1)/steps;
        // 陆地直段只需保留转角，水下仍逐段细分，岸线二分探测不变。
        if (k === 0 || !land) samples.push({ arc: length+lo, edge: i, offset: lo });
        if (landAt(hi) === land) continue;
        while (hi-lo > .001) {
          const mid = (lo+hi)/2;
          if (landAt(mid) === land) lo = mid;
          else hi = mid;
        }
        const offset = (lo+hi)/2;
        banks.push(length+offset);
        samples.push({ arc: length+offset, edge: i, offset });
        land = !land;
      }
      length += len;
    }
    // 城界起点在陆地上，交点依次成对。窄汉江也保留完整的 72 段缓弧。
    const ring = [];
    let nextBank = 0;
    for (const [i, point] of samples.entries()) {
      const {arc, edge, offset} = point;
      if (arc === banks[nextBank]) nextBank++;
      const water = nextBank % 2 === 1;
      const start = banks[nextBank-1] ?? -Infinity, end = banks[nextBank] ?? Infinity;
      const width = end-start, span = (samples[i+1]?.arc ?? length) - arc;
      const [x0,z0] = corners[edge], [nx,nz] = edgeNormals[edge];
      const steps = water ? Math.ceil(72*span/width) : 1;
      const stops = Array.from({length:steps}, (_,k) => k*span/steps);
      if (!water && span > 4) {
        if (arc === start) stops.splice(1, 0, .35, 1.8);
        if (samples[i+1]?.arc === end) stops.push(span-1.8, span-.35);
      }
      for (const d of stops) {
        const x = x0-nz*(offset+d), z = z0+nx*(offset+d);
        const [mx,mz] = offset+d === 0 ? cornerMiters[edge] : edgeNormals[edge];
        const rim = water ? 0 : Math.min(1.8, arc+d-start, end-arc-d);
        const t = water ? (arc+d-start)/width : 0;
        const u = t + .28*t*(1-t);
        const depth = water ? Math.min(7.25, width*.10) * Math.sin(Math.PI*u)**2 : 0;
        const top = rim ? terrainTop(x,z)+.08 : -depth;
        ring.push({ x, z, mx, mz, water, depth, top, rim });
      }
    }
    const N = ring.length;

    // 1. 沙盘顶缘压边
    const rimVerts = [], rimIdx = [];
    for (let i = 0; i < N; i++) {
      const j = (i + 1) % N;
      if (ring[i].water) continue;
      const a = ring[i], b = ring[j];
      const axIn = a.x - a.mx * a.rim, azIn = a.z - a.mz * a.rim;
      const bxIn = b.x - b.mx * b.rim, bzIn = b.z - b.mz * b.rim;
      const ayOut = a.top, byOut = b.top;
      const ayIn = a.rim ? terrainTop(axIn, azIn) + .06 : 0;
      const byIn = b.rim ? terrainTop(bxIn, bzIn) + .06 : 0;
      const s = rimVerts.length / 3;
      rimVerts.push(
        a.x, ayOut, a.z,
        b.x, byOut, b.z,
        axIn, ayIn, azIn,
        bxIn, byIn, bzIn
      );
      if (a.rim) rimIdx.push(s, s + 2, s + 1);
      if (b.rim) rimIdx.push(s + 1, s + 2, s + 3);
    }
    if (rimIdx.length) {
      const rimGeo = trackGeo(new THREE.BufferGeometry());
      rimGeo.setAttribute('position', new THREE.Float32BufferAttribute(rimVerts, 3));
      rimGeo.setIndex(rimIdx);
      rimGeo.computeVertexNormals();
      const rimMat = trackMat(inkMat(.22, true, ['#5e5f57', '#c5beac']));
      const rimMesh = muteRaycast(new THREE.Mesh(rimGeo, rimMat));
      rimMesh.name = '沙盘顶缘压边';
      group.add(rimMesh);
    }

    // 岩层与水体共享河床边界。沿垂直方向传递同一列的水深，供层理和水色顺弧收笔。
    function cutMaterial(mat) {
      mat.vertexShader = 'attribute float bedDepth; varying float vBed;\n' +
        mat.vertexShader.replace('vW = w.xyz;', 'vBed = bedDepth; vW = w.xyz;');
      mat.fragmentShader = 'varying float vBed;\n' + mat.fragmentShader;
      return trackMat(mat);
    }

    // 2. 沙盘岩层侧壁
    const wallVerts = [], wallDepth = [], wallIdx = [];
    for (let i = 0; i < N; i++) {
      const j = (i + 1) % N;
      const a = ring[i], b = ring[j];
      const s = wallVerts.length / 3;
      wallVerts.push(
        a.x, a.top, a.z,
        b.x, b.top, b.z,
        a.x, BASE_Y, a.z,
        b.x, BASE_Y, b.z
      );
      wallDepth.push(a.depth, b.depth, a.depth, b.depth);
      wallIdx.push(s, s + 1, s + 2, s + 1, s + 3, s + 2);
    }
    const wallGeo = trackGeo(new THREE.BufferGeometry());
    wallGeo.setAttribute('position', new THREE.Float32BufferAttribute(wallVerts, 3));
    wallGeo.setAttribute('bedDepth', new THREE.Float32BufferAttribute(wallDepth, 1));
    wallGeo.setIndex(wallIdx);
    wallGeo.computeVertexNormals();
    const strataMat = cutMaterial(inkMat(.16, true, ['#484b47', '#b7ae9c']));
    const strataAnchor = 'vec3 col = kmMix(uPaper, uInk, 1. - tone);';
    if (strataMat.fragmentShader && strataMat.fragmentShader.includes(strataAnchor)) {
      strataMat.fragmentShader = strataMat.fragmentShader.replace(strataAnchor, strataAnchor + `
        {
          float wave = sin(vW.x * .017 + vW.z * .013) * 1.15 + sin(vW.x * .053 - vW.z * .041) * .42;
          float belowBed = max(0., -vW.y - vBed);
          float drape = 1. - smoothstep(.0, 23., belowBed);
          float sy = vW.y + wave + .62 * vBed * drape;
          vec3 ochreSoil = vec3(.72, .64, .52);
          vec3 shaleBand = vec3(.56, .54, .49);
          vec3 bedrock   = vec3(.34, .37, .36);
          float tMid = smoothstep(-10.2, -7.8, sy);
          float tBot = smoothstep(-26.4, -23.6, sy);
          vec3 geoCol = mix(bedrock, shaleBand, tBot);
          geoCol = mix(geoCol, ochreSoil, tMid);
          float ripple = sin(sy * 1.85 + fbm(vW.xz * .045) * 3.4) * .5 + .5;
          float fineStrata = smoothstep(.78, .96, sin(sy * 4.2 + wave * 1.6) * .5 + .5);
          geoCol *= .96 + .09 * ripple - .07 * fineStrata;
          float sand = smoothstep(0., 1.2, vBed) * (1. - smoothstep(.1, 1.6, belowBed));
          geoCol = mix(geoCol, vec3(.86, .80, .68), sand * .65);
          float seamA = 1. - smoothstep(.0, .42, abs(sy + 9.0));
          float seamB = 1. - smoothstep(.0, .48, abs(sy + 25.0));
          float baseSeam = 1. - smoothstep(-44.0, -42.2, vW.y);
          geoCol = kmMix(geoCol, uInk, clamp(.22 * seamA + .26 * seamB + .18 * baseSeam, 0., .55));
          col = mix(col, kmMix(geoCol, uInk, (1. - tone) * .38), .84);
        }`);
    }
    const wallMesh = muteRaycast(new THREE.Mesh(wallGeo, strataMat));
    wallMesh.name = '沙盘岩层侧壁';
    group.add(wallMesh);

    // 3. 沙盘江河水体。两端收至水面，省去零面积三角；水线用随岸淡出的薄染。
    const watVerts = [], watDepth = [], watIdx = [];
    for (let i = 0; i < N; i++) {
      const a = ring[i], b = ring[(i + 1) % N];
      if (!a.water) continue;
      const s = watVerts.length / 3;
      watVerts.push(a.x, 0, a.z, b.x, 0, b.z, a.x, a.top, a.z, b.x, b.top, b.z);
      watDepth.push(a.depth, b.depth, a.depth, b.depth);
      if (a.depth > 0) watIdx.push(s, s + 1, s + 2);
      if (b.depth > 0) watIdx.push(s + 1, s + 3, s + 2);
    }
    if (watIdx.length) {
      const watGeo = trackGeo(new THREE.BufferGeometry());
      watGeo.setAttribute('position', new THREE.Float32BufferAttribute(watVerts, 3));
      watGeo.setAttribute('bedDepth', new THREE.Float32BufferAttribute(watDepth, 1));
      watGeo.setIndex(watIdx);
      watGeo.computeVertexNormals();
      const watMat = cutMaterial(inkMat(.45, true, ['#496b78', '#c9d5d1']));
      watMat.fragmentShader = watMat.fragmentShader.replace(strataAnchor, strataAnchor + `
        {
          float depth = clamp(-vW.y / max(.001, vBed), 0., 1.);
          float body = smoothstep(.0, 5.5, vBed);
          float wash = fbm(vec2((vW.x + vW.z) * .065, vW.y * 1.2 + vBed * .44));
          float pigment = .15 + .42 * depth + .23 * body + .14 * (wash - .5);
          float pool = smoothstep(.48, .97, depth + .09 * (wash - .5));
          vec3 water = mix(vec3(.76, .83, .82), vec3(.28, .53, .63), pigment + .12 * pool);
          float glint = (1. - smoothstep(.0, .48, -vW.y)) * (.35 + .65 * wash);
          float ripple = 1. - smoothstep(.0, .28, abs(vW.y + .38 * vBed + .44 * (wash - .5)));
          col = mix(water, uPaper, glint * .64 + ripple * wash * .21);
          col = mix(vec3(.73, .70, .62), col, smoothstep(.0, 1.2, vBed));
        }`);
      const watMesh = muteRaycast(new THREE.Mesh(watGeo, watMat));
      watMesh.name = '沙盘江河水体';
      group.add(watMesh);
    }

    // 4a. 沙盘底座台脚
    const p0 = corners, p1 = offsetCorners(3.5), p2 = offsetCorners(6);
    const plinthVerts = [], plinthIdx = [];
    const pushRingQuad = (a, ya, b, yb) => {
      for (let i = 0; i < count; i++) {
        const j = (i + 1) % count;
        const s = plinthVerts.length / 3;
        plinthVerts.push(
          a[i][0], ya, a[i][1],
          a[j][0], ya, a[j][1],
          b[i][0], yb, b[i][1],
          b[j][0], yb, b[j][1]
        );
        plinthIdx.push(s, s + 1, s + 2, s + 1, s + 3, s + 2);
      }
    };
    pushRingQuad(p0, BASE_Y, p1, BASE_Y);
    pushRingQuad(p1, BASE_Y, p1, PLINTH_MID_Y);
    pushRingQuad(p1, PLINTH_MID_Y, p2, PLINTH_MID_Y);
    pushRingQuad(p2, PLINTH_MID_Y, p2, PLINTH_BOT_Y);
    const plinthGeo = trackGeo(new THREE.BufferGeometry());
    plinthGeo.setAttribute('position', new THREE.Float32BufferAttribute(plinthVerts, 3));
    plinthGeo.setIndex(plinthIdx);
    plinthGeo.computeVertexNormals();
    const plinthMat = trackMat(inkMat(.18, true, ['#343532', '#68645c']));
    const plinthMesh = muteRaycast(new THREE.Mesh(plinthGeo, plinthMat));
    plinthMesh.name = '沙盘底座台脚';
    group.add(plinthMesh);

    const seamVerts = [];
    const addRingLine = (pts, y, dOff) => {
      const exp = dOff ? pts.map((p, i) => [p[0] + cornerMiters[i][0] * dOff, p[1] + cornerMiters[i][1] * dOff]) : pts;
      for (let i = 0; i < count; i++) {
        const j = (i + 1) % count;
        seamVerts.push(exp[i][0], y, exp[i][1], exp[j][0], y, exp[j][1]);
      }
    };
    addRingLine(p1, BASE_Y, .08);
    addRingLine(p2, PLINTH_MID_Y, .08);
    addRingLine(p2, PLINTH_BOT_Y, .08);
    const seamGeo = trackGeo(new THREE.BufferGeometry());
    seamGeo.setAttribute('position', new THREE.Float32BufferAttribute(seamVerts, 3));
    const seamMat = trackPlain(new THREE.LineBasicMaterial({ color: 0x2c302c, transparent: true, opacity: .48 }));
    const seamLine = muteRaycast(new THREE.LineSegments(seamGeo, seamMat));
    seamLine.name = '沙盘折缝墨线';
    group.add(seamLine);

    // 4b. 按同一市界柔化底影，凹处留白。
    const rect = pedestalU.uEdgeRect.value;
    const shGeo = trackGeo(new THREE.PlaneGeometry(rect.z, rect.w));
    shGeo.rotateX(-Math.PI/2);
    shGeo.translate(rect.x + rect.z/2, SHADOW_Y, rect.y + rect.w/2);
    const shMat = trackPlain(new THREE.ShaderMaterial({
      uniforms: { uCityEdge: pedestalU.uCityEdge },
      vertexShader: 'varying vec2 vUV; void main(){ vUV = vec2(uv.x, 1.-uv.y); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: `uniform sampler2D uCityEdge; varying vec2 vUV;
        void main(){
          float shade = texture2D(uCityEdge, vUV - vec2(.002,.003)).r;
          gl_FragColor = vec4(.14,.15,.13, .26*smoothstep(.01,.58,shade));
        }`,
      transparent: true, depthWrite: false
    }));
    const shMesh = muteRaycast(new THREE.Mesh(shGeo, shMat));
    shMesh.name = '沙盘案几底影';
    group.add(shMesh);

    app.cleanups.push(() => {
      for (const item of disposables) item.dispose();
    });
    return group;
  }
  const pedestalGroup = buildPedestal();
  scene.add(pedestalGroup);

  // 市域的树丛和镜头共用山体三角面的落点。平地沿用三镇的地表，避免全域重复铺网。
  function buildCountryside({width, height, x, z, step}, pixels) {
    const bins = new Map(), vertices = [], positions = [], indices = [];
    const grid = new Map(), stride = 3;
    const cols = Math.ceil(width/stride), rows = Math.ceil(height/stride), pitch = step*stride;
    const heights = new Float32Array(cols*rows);
    const raw = k => Math.max(0,pixels[k*4]-6)*.60;
    // 沙盘外围的山网比城区稀疏。先在原有山脚范围内用 3×3 二项核滤去单点高值，
    // 湖面和市界零值固定，再限制坡升，最后削圆山脊。林冠随整形后的三角面落地。
    for (let j=1; j<rows-1; j++) for (let i=1; i<cols-1; i++) {
      const k = (j*width+i)*stride;
      if (!raw(k)) continue;
      const tap = p => raw(p-stride)+2*raw(p)+raw(p+stride);
      heights[j*cols+i] = (tap(k-width*stride)+2*tap(k)+tap(k+width*stride))/16;
    }
    limitRelief(heights, cols, rows, pitch*.83, pitch*.83);
    const summit = k => heights[k] && Math.min(heights[k],
      (8*heights[k]+heights[k-1]+heights[k+1]+heights[k-cols]+heights[k+cols])/12);
    function vertex(k) {
      if (!grid.has(k)) {
        const point = [x+(k%cols)*pitch+step*.5, LAND_Y-.08+summit(k),
                       z+Math.floor(k/cols)*pitch+step*.5];
        grid.set(k, vertices.length);
        vertices.push(point);
        positions.push(...point);
      }
      return grid.get(k);
    }
    function face(i,j,k) {
      const a = vertex(i), b = vertex(j), c = vertex(k);
      groundTriangle(bins, vertices[a], vertices[b], vertices[c]);
      indices.push(a,b,c);
    }
    for (let j=0; j<rows-1; j++) for (let i=0; i<cols-1; i++) {
      const a = j*cols+i, b = a+1, c = a+cols, d = c+1;
      if (!(heights[a] || heights[b] || heights[c] || heights[d])) continue;
      if (Math.abs(summit(a)-summit(d)) < Math.abs(summit(b)-summit(c))) {
        face(a,c,d); face(a,d,b);
      } else {
        face(a,c,b); face(b,c,d);
      }
    }
    const hills = new THREE.BufferGeometry();
    hills.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    hills.setIndex(indices);
    hills.computeVertexNormals();
    const ridges = new THREE.Mesh(hills, M.land);
    ridges.name = '市域山岭';
    ridges.raycast = () => {};

    // WorldCover 树木覆盖率决定点苔疏密。单独的种子不影响三镇树木与房屋。
    const crowns = [], tones = [], rect = pedestalU.uEdgeRect.value;
    const mask = pedestalU.uCityEdge.value.image;
    let seed = 420100;
    const rand = () => (seed = (Math.imul(seed,1664525)+1013904223) >>> 0) / 4294967296;
    for (let k = 0; k < width*height; k++) {
      const density = pixels[4*k+2]/255;
      if (density < .25 || pixels[4*k+1] > 20 || rand() > .51*density*density*density) continue;
      const u = x+(k%width+rand())*step, v = z+(Math.floor(k/width)+rand())*step;
      const col = Math.floor((u-rect.x)/rect.z*mask.width), row = Math.floor((v-rect.y)/rect.w*mask.height);
      if (mask.data[row*mask.width+col] < 158) continue;
      const tone = rand();
      crowns.push(u, Math.max(LAND_Y,groundSampler(bins,u,v))+3+tone*4, v);
      tones.push(tone);
    }
    const grove = new THREE.BufferGeometry();
    grove.setAttribute('position', new THREE.Float32BufferAttribute(crowns,3));
    grove.setAttribute('tone', new THREE.Float32BufferAttribute(tones,1));
    const ink = new THREE.ShaderMaterial({
      uniforms: { ...seasonU, ...fogU, uRasterHeight: { value: 1 } },
      transparent: true, depthWrite: false,
      vertexShader: `
        uniform float uRasterHeight;
        attribute float tone;
        varying float vTone, vMist;
        uniform float uNear, uFar;
        void main(){
          vTone = tone;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.);
          float scale = .5 * projectionMatrix[1][1] * uRasterHeight / max(gl_Position.w,1.);
          vMist = smoothstep(uNear,uFar,gl_Position.w);
          gl_PointSize = clamp((10.+14.*tone)*scale,1.,64.);
        }`,
      fragmentShader: `
        varying float vTone, vMist;
        uniform float uAutumn, uSnow, uSpring;
        void main(){
          vec2 p = gl_PointCoord*2.-1.;
          float pine = smoothstep(.44,.78,fract(vTone*9.));
          p.x += .09*sin(vTone*52.)*(1.-p.y);
          float tooth = .055*sin(23.*p.y+vTone*12.)+.065*cos(17.*p.x);
          float roundTop = min(length(p*vec2(1.18,1.45)+vec2(0.,.21)),
            length(vec2(abs(p.x)*1.35-.42,p.y*1.85))+.26);
          float firTop = max(1.1*abs(p.x)-.4*p.y+.47,p.y+.35);
          float r = mix(roundTop,firTop,pine)+tooth;
          float trunk = (1.-smoothstep(.01,.095,abs(p.x)))*smoothstep(.08,.32,p.y)*(1.-smoothstep(.64,.85,p.y));
          float opacity = max(1.-smoothstep(.62,.91,r),trunk);
          vec3 leaf = mix(vec3(.21,.29,.25),vec3(.56,.55,.35),.38+.21*sin(28.*vTone)-.48*p.y-.2*p.x);
          leaf = mix(leaf,vec3(.65,.36,.18),uAutumn*(.22+.65*vTone));
          leaf += uSpring*vec3(.07,.12,.02);
          leaf = mix(leaf,vec3(.87,.88,.86),uSnow*(.55-.48*p.y));
          gl_FragColor = vec4(mix(leaf,vec3(.23,.20,.16),trunk),.68*opacity*(1.-vMist));
        }`
    });
    const woods = new THREE.Points(grove,ink);
    woods.name = '市域林丛';
    woods.raycast = () => {};
    woods.onBeforeRender = r => { ink.uniforms.uRasterHeight.value = r.getRenderTarget()?.height || r.domElement.height; };
    pedestalGroup.add(ridges,woods);
    app.cleanups.push(() => { hills.dispose(); grove.dispose(); ink.dispose(); });
    return bins;
  }
