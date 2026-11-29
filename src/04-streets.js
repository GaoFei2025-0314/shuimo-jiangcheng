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
