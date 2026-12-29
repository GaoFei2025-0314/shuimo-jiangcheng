  // 楚城北侧是水门。前坪和通向楚市的石路跟随沙盘岸线，避开实景模型的门洞与台阶。
  function buildChuGrounds(sites) {
    const gate = sites.get('chugate').base, shops = sites.get('chumarket').base;
    const court = new THREE.Group(), path = new Acc(), edge = new Acc(), lawn = new Acc();
    court.name = '磨山 · 楚城门前坪与楚市石巷';
    court.userData.atlasGround = 'chu';
    const at = (base, u, v) => V(u, 0, v).applyMatrix4(base.matrixWorld);
    const surface = p => plantingSurface(p.x, p.z) ?? LAND_Y;
    function walk(points, widths, lift = .06) {
      // Sample the terrain across the width as well as along the centreline.
      const strip = new THREE.PlaneGeometry(1, 1, 4, points.length - 1);
      const pos = strip.attributes.position;
      points.forEach((p, i) => {
        const vector = points[Math.min(points.length-1, i+1)].clone().sub(points[Math.max(0, i-1)]);
        const across = V(vector.z, 0, -vector.x).normalize();
        for (let j = 0; j <= 4; j++) {
          const q = p.clone().addScaledVector(across, (j / 4 - .5) * widths[i]);
          pos.setXYZ(i * 5 + j, q.x, Math.max(p.y + .018, surface(q) + lift), q.z);
        }
      });
      strip.computeVertexNormals();
      path.geo(strip, 0, 0, 0);
    }
    walk([31, 24, 16, 10, 5.73].map(v => at(gate, 0, v)), [1.4, 2.6, 3.6, 3.92, 3.66]);
    const a = at(gate, 0, -5.56), b = at(shops, 0, 100);
    const mid = a.clone().lerp(b, .56);
    mid.z -= .30;
    walk([a, at(gate, 0, -10), mid, at(shops, 0, 105), b], [2.45, 2.16, 1.5, 1.27, .85]);
    // The bank walk follows the wall's concave face to the short stone landing.
    const bank = [[-12,15],[-20,13],[-27,11],[-36,8],[-44,6],[-49,4]].map(([u,v]) => at(gate,u,v));
    walk(bank, [1.1, .87, .78, .78, .83, 1.04]);
    const quay = bank.at(-1), toward = V(.26, 0, -.97);
    const yaw = Math.atan2(toward.x, toward.z);
    for (let i = 0; i < 8; i++) {
      const p = quay.clone().addScaledVector(toward, .17 + .27 * i);
      const y = Math.max(surface(p) + .066, quay.y - .088 * i);
      edge.box(1.08, .27, .29, p.x, y - .135, p.z, yaw);
    }
    // Low planted strips beside the back walls. Leave the lane and its framed views open.
    const stone = new THREE.IcosahedronGeometry(1), random = seeded(0x1b4515);
    const shrub = (base, u, v, radius) => {
      const p = at(base, u, v), y = surface(p);
      if (y > 2.1 || !onLand(p.x, p.z)) return;
      for (let i = 0; i < 3; i++) lawn.place(stone, p.x + (random()-.5) * radius,
        y + radius * .14, p.z + (random()-.5) * radius, radius * (.43 + random()*.39),
        radius * (.35 + random()*.54), radius * .64, random() * 3);
    };
    for (const side of [-1, 1]) {
      for (let j = 0; j < 21; j++) {
        if (j === 10 || j === 11) continue;
        shrub(shops, side * (16.8 + random()*2), j * 8.73 - 85, .23 + random() * .23);
      }
      for (let j = 0; j < 7; j++) {
        const p = at(gate, side * 13.18, 7 + j * 2);
        const y = surface(p);
        edge.cyl(.061, .19, p.x, y + .084, p.z);
      }
    }
    for (let i = 0; i < 18; i++) shrub(gate, 17 + i * 2.55, 8 - i * .46, .43 + random() * .51);
    for (const [acc, mat, key] of [[path, M.bankPath, 'Path'], [edge, M.bankStone, 'BankStone'], [lawn, M.bankGrass, 'BankGrass']]) {
      const mesh = acc.mesh(mat, false);
      mesh.userData.materialKey = key;
      court.add(mesh);
    }
    scene.add(court);
  }
