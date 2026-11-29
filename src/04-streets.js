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

  /* ═════════ 核心区街块：落位道路、沿街屋舍与行道树 ═════════ */
  const CORE_NAMES = { hankou: '汉口', wuchang: '武昌', hanyang: '汉阳' };
  const CORE_ROUTE_WIDTH = { main: 3.3, street: 2.4, lane: 1.5, walk: 1.8 };
  const CORE_ROUTE_STYLE = {
    main: { label: '干道', plain: true, edged: true },
    street: { label: '街道', plain: true, edged: true },
    lane: { label: '里巷', earthy: true },
    walk: { label: '步行街', material: 'BankStone', edged: true }
  };
  const CORE_PIECE_MIN = 3;
  const CORE_PARALLEL_COS = Math.cos(Math.PI / 6);   // under 30 degrees counts as running alongside
  // 黄鹤楼前后坡石径的坡脚（04-landmark-grounds.js 在城市之后才铺），核心区屋舍提前避让。
  const CORE_LATE_PATHS = [
    [[-5.06, -27.79], [-5.85, -28.94], [-6.67, -29.6], [-7.6, -30.24]],
    [[4.9, 26.94], [5.69, 28.1], [6.52, 28.75], [7.45, 29.39]]
  ].flatMap(points => points.slice(1).map(([x, z], i) =>
    ({ a: { x: points[i][0], z: points[i][1] }, b: { x, z }, width: 1.69 })));
  // 先铺路（按 1 单位取样，避开屋舍、引道和保护圈），再接上等待的旧路口，然后紧排屋舍，最后种行道树。
  function buildCoreStreets({ route, lot, occupied, roadAt, approachHalfWidth, guards, streets, landmarkAt, explain }) {
    const coreRoutes = cityGround.coreRoutes = [];
    const rejects = cityGround.coreRejects = {};
    const nearApproach = (x, z, pad = 0) => (roadAt(x, z)?.distance ?? Infinity) < approachHalfWidth + .85 + pad;
    const laid = (start, extra) => {
      for (let i = start; i < streets.length; i++) {
        const { a, b, width } = streets[i];
        coreRoutes.push({ a: { x: a.x, z: a.z }, b: { x: b.x, z: b.z }, width, ...extra });
      }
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
          if (length >= CORE_PIECE_MIN) {
            const start = streets.length;
            route({ name: group + label, group, points: piece, width, ...style });
            laid(start, { cls, area });
          }
          piece = [];
        };
        for (const p of samples) {
          if (clear(p)) piece.push({ x: p.x, z: p.z });
          else flush();
        }
        flush();
      }
    }
    // Old route ends left open in the masked boxes join the nearest clear core street.
    cityGround.coreConnectors = [];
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
          ok = onLand(x, z) && !occupied(x, z, end.width * .5 + .3) && !landmarkAt(x, z);
        }
        if (ok) { target = p; nearest = distance; }
      }
      if (!target || nearest < .15) continue;
      const { name, group, width, material, earthy } = end;
      route({ name, group, width, material, earthy, points: [point, target] });
      cityGround.coreConnectors.push({ name, from: point, to: target });
    }
    // Houses after the roads, so the tight check sees every core street.
    const nearStreet = (rect, reach, pad) => [...streets, ...CORE_LATE_PATHS].some(({ a, b, width }) =>
      Math.min(Math.hypot(a.x - rect.x, a.z - rect.z), Math.hypot(b.x - rect.x, b.z - rect.z)) <
        reach + Math.hypot(b.x - a.x, b.z - a.z) + width &&
      rectToSegment(rect, a, b) < width / 2 + pad);
    for (const [area, layout] of Object.entries(STREETS)) {
      if (!layout) continue;
      const counts = rejects[area] = { offline: layout.lots.length, placed: 0 };
      for (const [kind, x, z, yaw, scale, height] of layout.lots) {
        const c = Math.cos(yaw), s = Math.sin(yaw);
        const rect = { x, z, c, s, hw: 5.25 * scale, hd: 3.95 * scale };
        let reason = null;
        // Streets that never reserve ground (the old grid kept by the guards) are checked here.
        // Walk views keep exactly their base houses: no core lot reaches into a guard.
        if (inGuard(guards, x, z, Math.hypot(rect.hw, rect.hd))) reason = 'guard';
        else if (nearStreet(rect, Math.hypot(rect.hw, rect.hd), .15)) reason = 'street';
        else if (!lot(kind, { x, z }, yaw, scale, height, { tight: true })) reason = explain(x, z, yaw, scale);
        if (reason) { counts[reason] = (counts[reason] ?? 0) + 1; continue; }
        counts.placed++;
        cityGround.coreLots.push({ x, z, c, s, scale, kind, area });
      }
    }
    for (const layout of Object.values(STREETS)) {
      for (const [x, z] of layout?.verges ?? []) {
        if (!onLand(x, z) || inGuard(guards, x, z, 2) || nearApproach(x, z, .5) || occupied(x, z, .8) ||
          nearStreet({ x, z, c: 1, s: 0, hw: 0, hd: 0 }, 0, .4)) continue;
        cityGround.verges.push({ x, z });
      }
    }
  }
