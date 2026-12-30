  /* ═════════ 核心区街块：范围、步行保护圈与遮罩 ═════════ */
  // 三处核心区的经纬框（西, 南, 东, 北）。框内的 district() 网格屋舍被遮罩，
  // 由 OpenStreetMap 街块替换；步行保护圈内保留原有街坊。
  const CORE_AREAS = {
    hankou: [114.278, 30.571, 114.300, 30.590],
    wuchang: [114.290, 30.538, 114.312, 30.562],
    hanyang: [114.247, 30.540, 114.272, 30.562]
  };
  const CORE_BOXES = Object.fromEntries(Object.entries(CORE_AREAS).map(([key, [w, s, e, n]]) => {
    const a = geo(w, s), b = geo(e, n);
    return [key, { x0: Math.min(a.x, b.x), z0: Math.min(a.z, b.z), x1: Math.max(a.x, b.x), z1: Math.max(a.z, b.z) }];
  }));
  function coreAreaAt(x, z) {
    for (const [key, box] of Object.entries(CORE_BOXES))
      if (x >= box.x0 && x <= box.x1 && z >= box.z0 && z <= box.z1) return key;
    return null;
  }
  // 8 个 walk 视角（同 05-runtime.js 的 walkViews）：镜头位置，加上距镜头 30 以内的目标点。
  const CORE_WALK_VIEWS = [
    [[-211, 34], [-222, 31.3]],          // hy-in
    [[-226.45, 28.45], [-224, 24]],      // hy-door
    [[-238.1, 39.15], [-230.4, 44.5]],   // hy-court
    [[-205.3, 35.1], [-81, -20]],        // hy-out
    [[-68.2, 85], [-57.8, 76.6]],        // wc-in
    [[-46.45, 79.75], [-40.7, 76.4]],    // wc-door
    [[-29, 53], [-37, 58.9]],            // wc-court
    [[-66, 84.4], [-159, 121]]           // wc-out
  ];
  const CORE_WALK_POINTS = CORE_WALK_VIEWS.flatMap(([eye, target]) =>
    Math.hypot(eye[0] - target[0], eye[1] - target[1]) <= 30 ? [eye, target] : [eye])
    .map(([x, z]) => ({ x, z }));
  const CORE_GUARD_RADIUS = 18;
  function coreGuards(walkPoints, fittedRoofs) {
    return [...walkPoints.map(p => Array.isArray(p) ? { x: p[0], z: p[1] } : p),
      ...fittedRoofs.map(([x, z]) => ({ x, z }))]
      .map(({ x, z }) => ({ x, z, r: CORE_GUARD_RADIUS }));
  }
  function inGuard(guards, x, z, pad = 0) {
    return guards.some(g => Math.hypot(x - g.x, z - g.z) < g.r + pad);
  }
  const coreMaskedAt = (guards, x, z) => coreAreaAt(x, z) !== null && !inGuard(guards, x, z);

  // 紧排检查用的纯几何：矩形 {x, z, c, s, hw, hd}，局部轴 u=(c,-s)、v=(s,c)，与 occupiedIn 一致。
  function rectsOverlap(a, b, gap = 0) {
    const dx = b.x - a.x, dz = b.z - a.z;
    for (const [nx, nz] of [[a.c, -a.s], [a.s, a.c], [b.c, -b.s], [b.s, b.c]]) {
      const ra = a.hw * Math.abs(a.c * nx - a.s * nz) + a.hd * Math.abs(a.s * nx + a.c * nz);
      const rb = b.hw * Math.abs(b.c * nx - b.s * nz) + b.hd * Math.abs(b.s * nx + b.c * nz);
      if (Math.abs(dx * nx + dz * nz) >= ra + rb + gap) return false;
    }
    return true;
  }
  function rectToSegment(r, a, b) {
    const local = p => {
      const dx = p.x - r.x, dz = p.z - r.z;
      return [r.c * dx - r.s * dz, r.s * dx + r.c * dz];
    };
    const [au, av] = local(a), [bu, bv] = local(b);
    // 段与矩形相交时距离为 0（Liang–Barsky 裁剪）。
    let enter = 0, leave = 1, crosses = true;
    for (const [start, end, bound] of [[au, bu, r.hw], [av, bv, r.hd]]) {
      const d = end - start;
      if (Math.abs(d) < 1e-9) { if (Math.abs(start) > bound) crosses = false; continue; }
      const low = (-bound - start) / d, high = (bound - start) / d;
      enter = Math.max(enter, Math.min(low, high));
      leave = Math.min(leave, Math.max(low, high));
    }
    if (crosses && enter <= leave) return 0;
    const toRect = (u, v) => Math.hypot(Math.max(0, Math.abs(u) - r.hw), Math.max(0, Math.abs(v) - r.hd));
    const toSegment = (u, v) => {
      const du = bu - au, dv = bv - av;
      const t = Math.min(1, Math.max(0, ((u - au) * du + (v - av) * dv) / (du * du + dv * dv || 1)));
      return Math.hypot(u - au - du * t, v - av - dv * t);
    };
    let best = Math.min(toRect(au, av), toRect(bu, bv));
    for (const [i, j] of [[-1, -1], [-1, 1], [1, -1], [1, 1]]) best = Math.min(best, toSegment(i * r.hw, j * r.hd));
    return best;
  }

  /* ═════════ 核心区街块：新布局占用的地面 ═════════ */
  // 旧网格屋舍和旧街只在新布局（STREETS）落屋或铺路的地方让位，其余空地照旧保留（用户决定 2026-11-29）。
  // 屋：矩形与任一 STREETS 屋（外扩 1.0）相交；旧屋压着的新路由网页端按占地切开（控制方裁定 2026-11-29）。
  // 路点：离 STREETS 路中线不到 两半路宽 + .3，或离 STREETS 屋矩形 1.0 以内。
  const CORE_ROUTE_WIDTH = { main: 3.3, street: 2.4, lane: 1.5, walk: 1.8 };
  const CORE_CLAIM = (() => {
    const CELL = 16, lots = new Map(), routes = new Map();
    const add = (index, item, x0, z0, x1, z1) => {
      for (let i = Math.floor(x0 / CELL); i <= Math.floor(x1 / CELL); i++)
        for (let j = Math.floor(z0 / CELL); j <= Math.floor(z1 / CELL); j++) {
          const key = i + ',' + j;
          if (!index.has(key)) index.set(key, []);
          index.get(key).push(item);
        }
    };
    for (const layout of Object.values(STREETS)) {
      if (!layout) continue;
      for (const [, x, z, yaw, scale] of layout.lots) {
        const rect = { x, z, c: Math.cos(yaw), s: Math.sin(yaw), hw: 5.25 * scale, hd: 3.95 * scale };
        const r = Math.hypot(rect.hw, rect.hd) + 1;
        add(lots, rect, x - r, z - r, x + r, z + r);
      }
      for (const { cls, points } of layout.routes) {
        const width = CORE_ROUTE_WIDTH[cls], r = width / 2 + .3;
        for (let i = 0; i < points.length - 1; i++) {
          const [ax, az] = points[i], [bx, bz] = points[i + 1];
          add(routes, { a: { x: ax, z: az }, b: { x: bx, z: bz }, width },
            Math.min(ax, bx) - r, Math.min(az, bz) - r, Math.max(ax, bx) + r, Math.max(az, bz) + r);
        }
      }
    }
    // Every indexed item whose cell lies within `reach` of (x, z), once.
    const near = (index, x, z, reach) => {
      const found = new Set();
      for (let i = Math.floor((x - reach) / CELL); i <= Math.floor((x + reach) / CELL); i++)
        for (let j = Math.floor((z - reach) / CELL); j <= Math.floor((z + reach) / CELL); j++)
          for (const item of index.get(i + ',' + j) ?? []) found.add(item);
      return found;
    };
    return { lots, routes, near };
  })();
  function coreLotClaimed(rect) {
    const reach = Math.hypot(rect.hw, rect.hd);
    for (const o of CORE_CLAIM.near(CORE_CLAIM.lots, rect.x, rect.z, reach))
      if (rectsOverlap(rect, { ...o, hw: o.hw + 1, hd: o.hd + 1 })) return true;
    return false;
  }
  function corePointClaimed(x, z, width) {
    const point = { x, z, c: 1, s: 0, hw: 0, hd: 0 };
    for (const o of CORE_CLAIM.near(CORE_CLAIM.lots, x, z, 0)) {
      const dx = x - o.x, dz = z - o.z;
      if (Math.hypot(Math.max(0, Math.abs(o.c * dx - o.s * dz) - o.hw), Math.max(0, Math.abs(o.s * dx + o.c * dz) - o.hd)) <= 1) return true;
    }
    for (const r of CORE_CLAIM.near(CORE_CLAIM.routes, x, z, width / 2))
      if (rectToSegment(point, r.a, r.b) < width / 2 + r.width / 2 + .3) return true;
    return false;
  }
  // A grid lot is masked only inside a core box, outside the guards, on claimed ground.
  const coreClaimedAt = (guards, rect) => coreMaskedAt(guards, rect.x, rect.z) && coreLotClaimed(rect);
  // A grid street point gives way on the same terms (pavedLine and plan()).
  const corePointClaimedAt = (guards, x, z, width) => coreMaskedAt(guards, x, z) && corePointClaimed(x, z, width);

  /* ═════════ 核心区街块：落位道路、沿街屋舍与行道树 ═════════ */
  const CORE_NAMES = { hankou: '汉口', wuchang: '武昌', hanyang: '汉阳' };
  const CORE_ROUTE_STYLE = {
    main: { label: '干道', plain: true, edged: true },
    street: { label: '街道', plain: true, edged: true },
    lane: { label: '里巷', earthy: true, edged: true },
    walk: { label: '步行街', material: 'BankStone', edged: true }
  };
  const CORE_PIECE_MIN = 3;
  // A drawn core road piece shorter than this needs a house (any City / instance) by its centre
  // within half its width + CORE_BARE_REACH of its centreline, or it is taken back.
  const CORE_BARE_LENGTH = 15, CORE_BARE_REACH = 7;
  const CORE_PARALLEL_COS = Math.cos(Math.PI / 6);   // under 30 degrees counts as running alongside
  // 黄鹤楼前后坡石径的坡脚（04-landmark-grounds.js 在城市之后才铺），核心区屋舍提前避让。
  const CORE_LATE_PATHS = [
    [[-5.06, -27.79], [-5.85, -28.94], [-6.67, -29.6], [-7.6, -30.24]],
    [[4.9, 26.94], [5.69, 28.1], [6.52, 28.75], [7.45, 29.39]]
  ].flatMap(points => points.slice(1).map(([x, z], i) =>
    ({ a: { x: points[i][0], z: points[i][1] }, b: { x, z }, width: 1.69 })));
  // 四处引道收口望向桥头堡的视线（与 visual-study 的桥头视线测试同一组测点）：核心区行道树不进这条走廊。
  const CORE_SIGHT_LINES = [
    [[[7.85, 40.56], [8.15, 35.44]], [-60.561, -19.678]],          // 武昌引道 → 长江大桥桥头堡
    [[[-264.91, -24.42], [-265.09, -19.58]], [-147.981, -67.468]], // 汉阳引道
    [[[-45.84, 162.84], [-41.88, 153.22]], [-97.819, 131.607]],    // 鹦鹉洲武昌引道
    [[[-259.41, 68.85], [-263.37, 78.47]], [-208.224, 102.028]]    // 鹦鹉洲汉阳引道
  ].flatMap(([ends, [tx, tz]]) => ends.map(([x, z]) => ({ a: { x, z }, b: { x: tx, z: tz } })));
  const CORE_SIGHT_CLEAR = 3;
  // 先铺路（按 1 单位取样，避开屋舍、引道和保护圈），然后紧排屋舍，收回附近没有屋舍的短路段，
  // 再把等待的旧路口接到留下的街上（接口路段为手绘路收口，不收回），最后种行道树。
  function buildCoreStreets({ route, unroute, lastPaving, houseCentres, lot, occupied, roadAt, approachHalfWidth, guards, streets, landmarkAt, explain }) {
    let coreRoutes = cityGround.coreRoutes = [];
    const rejects = cityGround.coreRejects = {};
    const nearApproach = (x, z, pad = 0) => (roadAt(x, z)?.distance ?? Infinity) < approachHalfWidth + .85 + pad;
    // Every drawn piece (one route() call): the paths it reserved and its paving, for the bare-road rule.
    const pieces = [];
    const draw = (spec, extra = null) => {
      const start = streets.length;
      route(spec);
      const paths = streets.slice(start);
      if (!paths.length) return null;
      const area = extra?.area ?? coreAreaAt(paths[0].a.x, paths[0].a.z) ?? 'outside';
      const piece = { id: pieces.length, width: spec.width, paths, paving: lastPaving(), area, connector: !extra };
      pieces.push(piece);
      for (const { a, b, width } of paths)
        if (extra) coreRoutes.push({ a: { x: a.x, z: a.z }, b: { x: b.x, z: b.z }, width, ...extra, piece: piece.id });
      return piece;
    };
    // Protected routes: every street already laid (hand routes, old grid, landmark paths) and the
    // riverfront walks. A core sample running alongside one (closer than both half widths, under
    // 30 degrees apart) is dropped; crossings stay, so junctions survive.
    const protectedIndex = new Map(), PROTECT_CELL = 8;
    for (const path of new Set([...streets, ...cityGround.riverfrontPaths])) {
      const { a, b } = path, reach = path.width / 2 + 2;
      for (let i = Math.floor((Math.min(a.x, b.x) - reach) / PROTECT_CELL); i <= Math.floor((Math.max(a.x, b.x) + reach) / PROTECT_CELL); i++)
        for (let j = Math.floor((Math.min(a.z, b.z) - reach) / PROTECT_CELL); j <= Math.floor((Math.max(a.z, b.z) + reach) / PROTECT_CELL); j++) {
          const key = i + ',' + j;
          if (!protectedIndex.has(key)) protectedIndex.set(key, []);
          protectedIndex.get(key).push(path);
        }
    }
    const alongProtected = (x, z, ux, uz, width) =>
      (protectedIndex.get(Math.floor(x / PROTECT_CELL) + ',' + Math.floor(z / PROTECT_CELL)) ?? []).some(({ a, b, width: other }) => {
        const dx = b.x - a.x, dz = b.z - a.z, length = Math.hypot(dx, dz);
        if (length < 1e-6 || Math.abs(ux * dx + uz * dz) / length < CORE_PARALLEL_COS) return false;
        const t = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / (length * length)));
        return Math.hypot(x - a.x - dx * t, z - a.z - dz * t) < width / 2 + other / 2;
      });
    for (const [area, layout] of Object.entries(STREETS)) {
      if (!layout) continue;
      const group = CORE_NAMES[area] + '真实街区';
      for (const { cls, points } of layout.routes) {
        const width = CORE_ROUTE_WIDTH[cls], { label, ...style } = CORE_ROUTE_STYLE[cls];
        const clear = ({ x, z, ux, uz }) => !occupied(x, z, width / 2 + .3) && !inGuard(guards, x, z, width / 2) &&
          !nearApproach(x, z, width / 2) && !alongProtected(x, z, ux, uz, width);
        // Dense samples along the polyline, keeping the original corners; each carries its segment's direction.
        const samples = [];
        for (let i = 0; i < points.length - 1; i++) {
          const [ax, az] = points[i], [bx, bz] = points[i + 1];
          const length = Math.hypot(bx - ax, bz - az) || 1, steps = Math.max(1, Math.ceil(length));
          for (let j = 0; j <= steps; j++) {
            if (j === steps && i < points.length - 2) break;
            samples.push({ x: ax + (bx - ax) * j / steps, z: az + (bz - az) * j / steps, ux: (bx - ax) / length, uz: (bz - az) / length });
          }
        }
        let piece = [];
        const flush = () => {
          let length = 0;
          for (let i = 1; i < piece.length; i++) length += Math.hypot(piece[i].x - piece[i - 1].x, piece[i].z - piece[i - 1].z);
          if (length >= CORE_PIECE_MIN) draw({ name: group + label, group, points: piece, width, ...style }, { cls, area });
          piece = [];
        };
        for (const p of samples) {
          if (clear(p)) piece.push({ x: p.x, z: p.z });
          else flush();
        }
        flush();
      }
    }
    // Houses after the roads, so the tight check sees every core street.
    function nearStreet(rect, reach, pad) {
      // Reject distant segments by bounds before measuring their exact clearance.
      // Keep the live array: bare roads and connectors change it before tree placement.
      const close = ({ a, b, width }) => {
        const gap = width / 2 + pad, r = reach + gap;
        return Math.min(a.x, b.x) - r <= rect.x && rect.x <= Math.max(a.x, b.x) + r &&
          Math.min(a.z, b.z) - r <= rect.z && rect.z <= Math.max(a.z, b.z) + r &&
          rectToSegment(rect, a, b) < gap;
      };
      return streets.some(close) || CORE_LATE_PATHS.some(close);
    }
    // Spare frontages must still face their street after protected road cuts.
    // One end of a cut piece can be behind a building even on a parallel road.
    function facesStreet({ x, z, c, s, hd }, area) {
      const front = { x: x + s * hd, z: z + c * hd, c, s, hw: 0, hd: 0 };
      return coreRoutes.some(route => {
        if (route.area !== area) return false;
        const { a, b, width } = route;
        const dx = b.x - a.x, dz = b.z - a.z;
        return (a.x - x) * s + (a.z - z) * c > hd &&
          Math.abs(s * dx + c * dz) < .259 * Math.hypot(dx, dz) &&
          rectToSegment(front, a, b) <= width / 2 + 1.2;
      });
    }
    for (const [area, layout] of Object.entries(STREETS)) {
      if (!layout) continue;
      const counts = rejects[area] = { offline: layout.lots.length, placed: 0 };
      function place([kind, x, z, yaw, scale, height], reserved = false) {
        const c = Math.cos(yaw), s = Math.sin(yaw);
        const rect = { x, z, c, s, hw: 5.25 * scale, hd: 3.95 * scale };
        const reach = Math.hypot(rect.hw, rect.hd);
        // Streets that never reserve ground (the old grid kept by the guards) are checked here.
        // Walk views keep exactly their base houses: no core lot reaches into a guard.
        if (inGuard(guards, x, z, reach)) return 'guard';
        if (reserved && cityGround.landmarkBoxes.some(({ min, max }) => rectsOverlap(rect, {
          x: (min.x + max.x) / 2, z: (min.z + max.z) / 2, c: 1, s: 0,
          hw: (max.x - min.x) / 2, hd: (max.z - min.z) / 2
        }))) return 'landmark';
        if (reserved && !facesStreet(rect, area)) return 'street';
        if (nearStreet(rect, reach, reserved ? .5 : .15)) return 'street';
        if (!lot(kind, { x, z }, yaw, scale, height, { tight: true })) return explain(x, z, yaw, scale);
        counts.placed++;
        cityGround.coreLots.push({ x, z, c, s, scale, kind, area });
        return null;
      }
      const displaced = [];
      for (const parcel of layout.lots) {
        const reason = place(parcel);
        if (reason === 'landmark') displaced.push(parcel);
        else if (reason) counts[reason] = (counts[reason] ?? 0) + 1;
      }
      // Retain primary lots, old streets and their variant order. Only a site
      // lost to a landmark can use a spare, once and within the same district.
      let missing = displaced.length;
      if (missing && layout.reserveLots) {
        const ranked = layout.reserveLots.map(parcel => {
          const [, x, z] = parcel;
          const distance = Math.min(...displaced.map(([, u, v]) => (u - x) ** 2 + (v - z) ** 2));
          return { parcel, distance };
        }).sort((a, b) => a.distance - b.distance);
        for (const { parcel } of ranked) {
          if (!place(parcel, true)) missing--;
          if (!missing) break;
        }
      }
      if (missing) counts.landmark = missing;
    }
    // Short pieces with no house beside them read as stray strips: take them back.
    const houses = houseCentres(), toSegment = (p, a, b) => {
      const dx = b.x - a.x, dz = b.z - a.z;
      const t = Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.z - a.z) * dz) / (dx * dx + dz * dz || 1)));
      return Math.hypot(p.x - a.x - dx * t, p.z - a.z - dz * t);
    };
    const isBare = ({ width, paths }) => {
      const length = paths.reduce((sum, { a, b }) => sum + Math.hypot(b.x - a.x, b.z - a.z), 0);
      if (length >= CORE_BARE_LENGTH) return false;
      const reach = width / 2 + CORE_BARE_REACH, { x, z } = paths[0].a;
      return !houses.some(h => Math.abs(h.x - x) < reach + length && Math.abs(h.z - z) < reach + length &&
        paths.some(({ a, b }) => toSegment(h, a, b) < reach));
    };
    const bare = pieces.filter(isBare);
    if (bare.length) {
      unroute(bare);
      const gone = new Set(bare.map(piece => piece.id));
      coreRoutes = cityGround.coreRoutes = coreRoutes.filter(r => !gone.has(r.piece));
    }
    // Old route ends left open in the masked boxes join the nearest clear core street that survived.
    cityGround.coreConnectors = [];
    const connectorPieces = [];
    for (const { point, ...end } of cityGround.coreRouteEnds) {
      let target = null, nearest = 30;
      for (const { a, b } of coreRoutes) {
        const dx = b.x - a.x, dz = b.z - a.z;
        const t = Math.max(0, Math.min(1, ((point.x - a.x) * dx + (point.z - a.z) * dz) / (dx * dx + dz * dz || 1)));
        const p = { x: a.x + dx * t, z: a.z + dz * t }, distance = Math.hypot(point.x - p.x, point.z - p.z);
        if (distance >= nearest) continue;
        const steps = Math.max(1, Math.ceil(distance / 1.5));
        let ok = true;
        for (let i = 0; i <= steps && ok; i++) {
          const x = point.x + (p.x - point.x) * i / steps, z = point.z + (p.z - point.z) * i / steps;
          ok = onLand(x, z) && !occupied(x, z, end.width * .5 + .3) && !landmarkAt(x, z) &&
            !inGuard(guards, x, z) && !nearApproach(x, z);
        }
        if (ok) { target = p; nearest = distance; }
      }
      if (!target || nearest < .15) continue;
      const { name, group, width, material, earthy } = end;
      const piece = draw({ name, group, width, material, earthy, points: [point, target] });
      if (!piece) continue;
      connectorPieces.push(piece);
      cityGround.coreConnectors.push({ name, from: point, to: target, piece: piece.id });
    }
    // Pieces taken back, per area. A houseless connector is kept: it closes its hand route's open end.
    cityGround.coreBare = {};
    for (const { area } of bare) (cityGround.coreBare[area] ??= { pieces: 0, keptConnectors: 0 }).pieces++;
    for (const piece of connectorPieces.filter(isBare))
      (cityGround.coreBare[piece.area] ??= { pieces: 0, keptConnectors: 0 }).keptConnectors++;
    for (const layout of Object.values(STREETS)) {
      for (const [x, z] of layout?.verges ?? []) {
        const point = { x, z, c: 1, s: 0, hw: 0, hd: 0 };
        if (CORE_SIGHT_LINES.some(({ a, b }) => rectToSegment(point, a, b) < CORE_SIGHT_CLEAR)) continue;
        if (!onLand(x, z) || inGuard(guards, x, z, 2) || nearApproach(x, z, .5) || occupied(x, z, .8) ||
          nearStreet({ x, z, c: 1, s: 0, hw: 0, hd: 0 }, 0, .4)) continue;
        cityGround.verges.push({ x, z });
      }
    }
  }

  /* ═════════ 核心区街具：院墙、门头、路灯与广场 ═════════ */
  // 塔园与地标石径铺完后才落位，所以能看见最终的屋舍、道路和保护圈；冲突的路灯和门头不放，院墙逐段裁开。
  const CORE_WALL = { height: .55, thick: .12, step: .25, min: .5, gateGap: .85 };
  function coreFurnitureGeometry(parts) {
    const pieces = parts.map(([geometry, x, y, z]) => {
      const piece = geometry.translate(x, y, z);
      piece.deleteAttribute('uv');
      return piece;
    });
    return BGU.mergeBufferGeometries(pieces, false);
  }
  function buildCoreFurniture({ roadAt, approachHalfWidth, guards }) {
    const occupied = cityGround.occupied;
    const paths = [...new Set([...cityGround.streets, ...cityGround.riverfrontPaths, ...cityGround.courtyardPaths, ...CORE_LATE_PATHS])];
    const index = new Map(), CELL = 8;
    for (const path of paths) {
      const { a, b } = path, reach = path.width / 2 + 1;
      for (let i = Math.floor((Math.min(a.x, b.x) - reach) / CELL); i <= Math.floor((Math.max(a.x, b.x) + reach) / CELL); i++)
        for (let j = Math.floor((Math.min(a.z, b.z) - reach) / CELL); j <= Math.floor((Math.max(a.z, b.z) + reach) / CELL); j++) {
          const key = i + ',' + j;
          if (!index.has(key)) index.set(key, []);
          index.get(key).push(path);
        }
    }
    const onPath = (x, z, pad) => (index.get(Math.floor(x / CELL) + ',' + Math.floor(z / CELL)) ?? []).some(({ a, b, width }) => {
      const dx = b.x - a.x, dz = b.z - a.z;
      const t = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / (dx * dx + dz * dz || 1)));
      return Math.hypot(x - a.x - dx * t, z - a.z - dz * t) < width / 2 + pad;
    });
    const fenced = [...(cityGround.landmarkBoxes ?? []), towerPark.bounds].filter(box => !box.isEmpty());
    const blocked = (x, z, pad = 0) => {
      if (!onLand(x, z) || terrainTop(x, z) > LAND_Y + .48) return 'land';
      if (fenced.some(box => x > box.min.x - pad && x < box.max.x + pad && z > box.min.z - pad && z < box.max.z + pad)) return 'landmark';
      if (inGuard(guards, x, z, pad)) return 'guard';
      if ((roadAt(x, z)?.distance ?? Infinity) < approachHalfWidth + .85 + pad) return 'approach';
      if (occupied(x, z, pad)) return 'house';
      if (onPath(x, z, pad)) return 'street';
      return null;
    };
    const ground = (x, z) => plantingSurface(x, z) ?? LAND_Y;
    const furniture = cityGround.coreFurniture = { lamps: [], gates: [], walls: [], plazas: [], rejects: {} };
    const matrix = new THREE.Matrix4(), turn = new THREE.Quaternion(), at = new THREE.Vector3(), size = new THREE.Vector3();
    const place = (x, y, z, yaw, sx = 1, sy = 1, sz = 1) =>
      matrix.compose(at.set(x, y, z), turn.setFromAxisAngle(UP, yaw), size.set(sx, sy, sz)).clone();
    const lampMatrices = [], gateMatrices = [], wallMatrices = [];
    for (const [area, layout] of Object.entries(STREETS)) {
      if (!layout) continue;
      const counts = furniture.rejects[area] = {
        lamps: { offline: layout.lamps.length, placed: 0 }, gates: { offline: layout.gates.length, placed: 0 },
        walls: { offline: layout.walls.length, segments: 0, clipped: 0 }, plazas: { offline: layout.plazas.length, placed: 0 }
      };
      for (const [kind, list, out, matrices] of [['lamps', layout.lamps, furniture.lamps, lampMatrices],
        ['gates', layout.gates, furniture.gates, gateMatrices]]) {
        for (const [x, z, yaw] of list) {
          // A gate's posts stand .7 to either side, so its whole frame keeps off houses and roads.
          const reason = blocked(x, z, kind === 'gates' ? .2 : .05);
          if (reason) { counts[kind][reason] = (counts[kind][reason] ?? 0) + 1; continue; }
          counts[kind].placed++;
          out.push({ x, z, yaw, area });
          matrices.push(place(x, ground(x, z) - .02, z, yaw));
        }
      }
      // Walls: every straight piece is sampled every .25 and split where a sample is blocked or at a gate.
      const gates = furniture.gates.filter(gate => gate.area === area);
      for (const line of layout.walls) {
        for (let i = 0; i < line.length - 1; i++) {
          const [ax, az] = line[i], [bx, bz] = line[i + 1];
          const length = Math.hypot(bx - ax, bz - az), steps = Math.max(1, Math.ceil(length / CORE_WALL.step));
          let run = [];
          const flush = () => {
            if (run.length > 1) {
              const [p, q] = [run[0], run[run.length - 1]], span = Math.hypot(q.x - p.x, q.z - p.z);
              if (span >= CORE_WALL.min) {
                const mx = (p.x + q.x) / 2, mz = (p.z + q.z) / 2;
                wallMatrices.push(place(mx, ground(mx, mz) + CORE_WALL.height / 2 - .02, mz, Math.atan2(-(q.z - p.z), q.x - p.x),
                  span, CORE_WALL.height, CORE_WALL.thick));
                furniture.walls.push({ a: p, b: q, area });
                counts.walls.segments++;
              }
            }
            run = [];
          };
          for (let j = 0; j <= steps; j++) {
            const x = ax + (bx - ax) * j / steps, z = az + (bz - az) * j / steps;
            const reason = gates.some(g => Math.hypot(g.x - x, g.z - z) < CORE_WALL.gateGap) ? 'gate'
              : blocked(x, z, CORE_WALL.thick / 2);
            if (reason) { counts.walls.clipped++; counts.walls[reason] = (counts.walls[reason] ?? 0) + 1; flush(); }
            else run.push({ x, z });
          }
          flush();
        }
      }
      // Plazas: one pale paving mesh per area with an ink rim; a plaza is kept whole or not at all.
      const positions = [], rim = [];
      for (const ring of layout.plazas) {
        let cx = 0, cz = 0;
        for (const [x, z] of ring) { cx += x / ring.length; cz += z / ring.length; }
        const reason = ring.map(([x, z]) => blocked(x, z)).find(r => r && r !== 'house' && r !== 'street') ??
          (occupied(cx, cz, .3) ? 'house' : null);
        if (reason) { counts.plazas[reason] = (counts.plazas[reason] ?? 0) + 1; continue; }
        counts.plazas.placed++;
        furniture.plazas.push({ area, points: ring.map(([x, z]) => ({ x, z })) });
        const contour = ring.map(([x, z]) => new THREE.Vector2(x, z));
        if (THREE.ShapeUtils.isClockWise(contour)) contour.reverse();
        const lift = (p, y) => [p.x, ground(p.x, p.y) + y, p.y];
        for (const [a, b, c] of THREE.ShapeUtils.triangulateShape(contour, []))
          // Paving faces up: three.js triangulates counter-clockwise in (x, z), which is clockwise seen from above.
          positions.push(...lift(contour[a], .052), ...lift(contour[c], .052), ...lift(contour[b], .052));
        for (let k = 0; k < contour.length; k++)
          rim.push(...lift(contour[k], .06), ...lift(contour[(k + 1) % contour.length], .06));
      }
      if (!positions.length) continue;
      const group = CORE_NAMES[area] + '真实街区', name = CORE_NAMES[area] + '街区广场铺地';
      const geometry = new THREE.BufferGeometry();
      geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
      geometry.computeVertexNormals();
      const paving = new THREE.Mesh(geometry, M.bankPath);
      const rimGeometry = new THREE.BufferGeometry();
      rimGeometry.setAttribute('position', new THREE.Float32BufferAttribute(rim, 3));
      const outline = new THREE.LineSegments(rimGeometry, lineSoft);
      paving.name = 'City furniture / plazas';
      outline.name = name + '墨边';
      paving.userData.landscapeSurface = { group, name, material: 'Path' };
      paving.raycast = outline.raycast = function () {};
      paving.add(outline);
      scene.add(paving);
    }
    const stone = inkMat(.40, false, ['#797668', '#b7a992']);
    const timber = inkMat(.43, false, ['#655749', '#a58b68']);
    const iron = inkMat(.38, false, ['#687773', '#a1a395']);
    const kinds = [
      ['walls', new THREE.BoxGeometry(1, 1, 1).deleteAttribute('uv'), stone, wallMatrices],
      // Two posts and a lintel, 1.1 high, posts .7 either side of the centre.
      ['gates', coreFurnitureGeometry([[new THREE.BoxGeometry(.16, .96, .16), -.7, .48, 0],
        [new THREE.BoxGeometry(.16, .96, .16), .7, .48, 0], [new THREE.BoxGeometry(1.72, .14, .24), 0, 1.03, 0]]), timber, gateMatrices],
      // A 1.4 pole (open six-sided, 12 triangles) under a .18 lantern (12 triangles).
      ['lamps', coreFurnitureGeometry([[new THREE.CylinderGeometry(.035, .045, 1.4, 6, 1, true), 0, .7, 0],
        [new THREE.BoxGeometry(.18, .18, .18), 0, 1.49, 0]]), iron, lampMatrices]
    ];
    for (const [kind, geometry, material, matrices] of kinds) {
      const mesh = new THREE.InstancedMesh(geometry, material, Math.max(1, matrices.length));
      mesh.count = matrices.length;
      matrices.forEach((m, i) => mesh.setMatrixAt(i, m));
      mesh.instanceMatrix.needsUpdate = true;
      mesh.name = 'City furniture / ' + kind;
      // r128 culls an InstancedMesh by its single base geometry, so the city-wide batch stays drawn.
      mesh.frustumCulled = false;
      mesh.raycast = function () {};
      scene.add(mesh);
    }
  }
