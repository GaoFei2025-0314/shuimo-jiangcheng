const { test, expect, ready, STARTUP } = require('./fixtures.cjs');

test('five seasonal scrolls switch via radiogroup and keyboard without recompiling WebGL programs', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?debug');
  await expect.poll(() => page.evaluate(() => Boolean(window.__ready && window.__dbg?.shaderWarmupState === 'complete')), STARTUP).toBe(true);

  const programsBefore = await page.evaluate(() => window.__testRenderer.info.programs.length);
  const toggle = page.locator('#season-toggle');
  const menu = page.locator('#season-menu');
  await expect(toggle).toHaveAttribute('aria-label', '四时：平居浅绛');
  await expect(page.locator('#season-mark')).toHaveText('平');
  await expect(menu).toBeHidden();

  await toggle.click();
  await expect(menu).toBeVisible();
  await expect(page.locator('.season-opt[data-season="plain"]')).toBeFocused();

  await page.keyboard.press('ArrowRight');
  await expect(page.locator('.season-opt[data-season="spring"]')).toHaveAttribute('aria-checked', 'true');
  await expect(page).toHaveURL(/#season=spring$/);
  await expect(page.locator('#season-mark')).toHaveText('樱');

  // Desktop click keeps popover open for side-by-side comparison across scrolls.
  await page.locator('.season-opt[data-season="rain"]').click();
  await expect(menu).toBeVisible();
  await expect(page).toHaveURL(/#season=rain$/);
  const rainSunOpacity = await page.locator('#sun').evaluate(el => Number(getComputedStyle(el).opacity));
  expect(rainSunOpacity).toBe(0);

  // Reduced motion freezes rain streaks and snow flakes across consecutive frames.
  const rainShotA = await page.screenshot({ animations: 'disabled' });
  await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
  const rainShotB = await page.screenshot({ animations: 'disabled' });
  expect(rainShotA.equals(rainShotB)).toBe(true);

  for (const s of ['autumn', 'snow', 'plain']) {
    await page.locator(`.season-opt[data-season="${s}"]`).click();
  }
  await expect(page).not.toHaveURL(/season=/);

  // Escape closes the season popover first and returns focus to #season-toggle.
  await page.keyboard.press('Escape');
  await expect(menu).toBeHidden();
  await expect(toggle).toBeFocused();

  // S / Shift+S shortcuts work and announce via aria-live; Ctrl/Meta+S is ignored.
  await page.keyboard.press('Control+s');
  expect(await page.evaluate(() => window.__dbg.season.current)).toBe('plain');
  await page.keyboard.press('s');
  expect(await page.evaluate(() => window.__dbg.season.current)).toBe('spring');
  await expect(page.locator('#season-live')).toHaveText('画卷已换作春樱淡绛');
  await page.keyboard.press('Shift+S');
  expect(await page.evaluate(() => window.__dbg.season.current)).toBe('plain');

  const programsAfter = await page.evaluate(() => window.__testRenderer.info.programs.length);
  expect(programsAfter).toBe(programsBefore);
});

test('portrait compositions separate the two hills and frame the dormitory and pavilion with trees', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?debug');
  await expect.poll(() => page.evaluate(() => Boolean(window.__ready && window.__dbg)), STARTUP).toBe(true);
  const positions = await page.evaluate(() => {
    const { camera, AT, terrainTop } = window.__dbg;
    return [AT.tv, AT.tower].map(({x,z}) =>
      new THREE.Vector3(x,terrainTop(x,z),z).project(camera).x);
  });
  expect(positions[0]).toBeLessThan(-.2);
  expect(positions[1]).toBeGreaterThan(.35);

  // Project actual crown centres, counting only trees between the camera and the landmark.
  for (const [walk, species, site] of [['wuda-arch','cherry','wuda'], ['lake-dyke','redwood','lake']]) {
    await page.evaluate(key => { location.hash = 'walk=' + key + '&season=spring'; }, walk);
    await expect(page.locator('#walk-view')).toHaveValue(walk);
    await expect.poll(() => page.evaluate(([species,site]) => {
      const { camera,scene } = window.__dbg;
      const focus = scene.children.find(n => n.userData.modelKey === site);
      const entry = focus.localToWorld(new THREE.Vector3(0, 2.4, site === 'wuda' ? 4.9 : 0)).project(camera);
      let left = 0, right = 0;
      for (const mesh of scene.children) {
        const tree = mesh.userData.vegetation;
        if (tree?.species !== species || tree.part !== 'foliage') continue;
        const poses = mesh.userData.authoredMatrices;
        const center = mesh.geometry.boundingBox.getCenter(new THREE.Vector3());
        for (let i = 0; i < poses.length; i += 16) {
          const p = center.clone().applyMatrix4(new THREE.Matrix4().fromArray(poses,i)).project(camera);
          if (p.z < -1 || p.z >= entry.z || Math.abs(p.y) > 1 || Math.abs(p.x) > 1) continue;
          if (p.x < entry.x - .15) left++;
          if (p.x > entry.x + .15) right++;
        }
      }
      return Math.abs(entry.x) < .6 && Math.abs(entry.y) < .45 &&
        (site === 'wuda' ? left > 0 && right > 0 : left >= 4);
    }, [species,site]), { message: walk }).toBe(true);
  }
});

test('the cherry avenue frames the three dormitory arches below the roof terrace', async ({ page }) => {
  await page.setViewportSize({ width: 1152, height: 715 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?debug#walk=wuda-arch&season=spring');
  await expect.poll(() => page.evaluate(() => Boolean(window.__ready && window.__dbg)), STARTUP).toBe(true);
  const corridor = await page.evaluate(() => {
    const { camera, scene } = window.__dbg;
    const find = key => scene.children.find(n => n.userData.modelKey === key);
    const dorm = find('wuda'), administration = find('whuadmin');
    const world = (x, y, z) => dorm.localToWorld(new THREE.Vector3(x, y, z));
    const axes = [-12.65, 0, 12.65].map(x => {
      const delta = world(x, 1.45, 5.12).sub(camera.position);
      return new THREE.Raycaster(camera.position, delta.clone().normalize(), 0, delta.length());
    });
    const blocked = axes.some(ray => ray.intersectObject(administration, true).length);
    // The path is at z=13 in dormitory coordinates. Require both banks to extend
    // across both halves of the façade, without overtopping the roof terrace.
    const rows = [0, 0, 0, 0];
    const terrace = world(0, 3.76, 0).y;
    const matrix = new THREE.Matrix4(), box = new THREE.Box3(), foot = new THREE.Vector3();
    let tallest = -Infinity, trunks = 0;
    for (const mesh of scene.children) {
      const { vegetation, authoredMatrices } = mesh.userData;
      if (vegetation?.species !== 'cherry') continue;
      for (let i = 0; i < authoredMatrices.length; i += 16) {
        matrix.fromArray(authoredMatrices, i);
        dorm.worldToLocal(foot.setFromMatrixPosition(matrix));
        if (Math.abs(foot.x) > 25 || foot.z < 8 || foot.z > 19) continue;
        if (vegetation.part === 'foliage') {
          rows[Number(foot.x > 0) + 2 * Number(foot.z > 13)]++;
          box.copy(mesh.geometry.boundingBox).applyMatrix4(matrix);
          tallest = Math.max(tallest, box.max.y);
        } else if (vegetation.part === 'wood') {
          const stem = new THREE.Mesh(mesh.geometry, mesh.material);
          stem.matrixWorld.copy(matrix);
          if (axes.some(ray => ray.intersectObject(stem, false).length)) trunks++;
        }
      }
    }
    return { blocked, rows, underEaves: tallest < terrace, trunks };
  });
  expect(corridor.blocked).toBe(false);
  expect(corridor.trunks).toBe(0);
  expect(corridor.underEaves).toBe(true);
  expect(Math.min(...corridor.rows)).toBeGreaterThanOrEqual(3);
});

test('URL season state normalizes invalid keys and persists across view and scenic walk transitions', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?debug#view=wuda&season=Spring');
  await expect.poll(() => page.evaluate(() => Boolean(window.__ready && window.__dbg)), STARTUP).toBe(true);
  await expect(page).toHaveURL(/#view=wuda&season=spring$/);
  expect(await page.evaluate(() => window.__dbg.season.current)).toBe('spring');

  // Contextual walk entry from Wuda enters wuda-arch while keeping season=spring.
  await page.locator('#walk-open').click();
  await expect(page).toHaveURL(/#walk=wuda-arch&season=spring$/);
  const walk = page.locator('#walk-view');
  await expect(walk.locator('optgroup[label="街巷近景"] option')).toHaveCount(8);
  await expect(walk.locator('optgroup[label="小城沙盘斜俯视"] option')).toHaveCount(2);
  await expect(walk.locator('optgroup[label="名胜步道"] option')).toHaveCount(5);
  expect(await clippedWalkLabels(page)).toEqual([]);

  // Verify all 4 scenic trail meshes stay flush with plantingSurface (including shoulderGround) across triangle interiors.
  const groundFit = await page.evaluate(() => {
    const { scene, plantingSurface, LAND_Y } = window.__dbg;
    const names = ['武大 · 樱道石阶', '楚天台 · 登台石阶', '宝通禅寺 · 山门石阶', '古琴台 · 临月湖曲径'];
    let totalTris = 0;
    const summary = {};
    for (const name of names) {
      const mesh = scene.getObjectByName(name);
      if (!mesh) return { missing: name };
      const pos = mesh.geometry.attributes.position, idx = mesh.geometry.index;
      totalTris += idx.count / 3;
      let minGap = Infinity, maxGap = -Infinity;
      for (let i = 0; i < idx.count; i += 3) {
        const i0 = idx.getX(i), i1 = idx.getX(i + 1), i2 = idx.getX(i + 2);
        for (const [w0, w1, w2] of [[1, 0, 0], [0, 1, 0], [0, 0, 1], [1 / 3, 1 / 3, 1 / 3], [.5, .25, .25], [.25, .5, .25], [.25, .25, .5]]) {
          const x = pos.getX(i0) * w0 + pos.getX(i1) * w1 + pos.getX(i2) * w2;
          const y = pos.getY(i0) * w0 + pos.getY(i1) * w1 + pos.getY(i2) * w2;
          const z = pos.getZ(i0) * w0 + pos.getZ(i1) * w1 + pos.getZ(i2) * w2;
          const g = plantingSurface(x, z) ?? LAND_Y;
          const gap = y - g;
          if (gap < minGap) minGap = gap;
          if (gap > maxGap) maxGap = gap;
        }
      }
      summary[name] = { minGap: +minGap.toFixed(4), maxGap: +maxGap.toFixed(4) };
    }
    return { totalTris, summary };
  });
  expect(groundFit.missing).toBeUndefined();
  expect(groundFit.totalTris).toBeLessThanOrEqual(3000);
  for (const [name, { minGap, maxGap }] of Object.entries(groundFit.summary)) {
    expect(minGap, `${name} minGap`).toBeGreaterThanOrEqual(0.02);
    expect(maxGap, `${name} maxGap`).toBeLessThanOrEqual(0.18);
  }

  // Verify Baotong steps stay strictly within hongshan local z=10..34 and join seamlessly onto 宝通禅寺山门铺地.
  const baotongJoin = await page.evaluate(() => {
    const { scene, cityGround } = window.__dbg;
    const hongshan = scene.children.find(o => o.userData?.focus === 'hongshan');
    const trail = cityGround.streets.filter(s => s.name === '宝通禅寺 · 山门石阶');
    const forecourt = cityGround.streets.filter(s => s.name === '宝通禅寺山门铺地');
    const localZs = trail.flatMap(s => [
      hongshan.worldToLocal(s.a.clone()).z,
      hongshan.worldToLocal(s.b.clone()).z
    ]);
    const end = trail.at(-1).b;
    let seamDist = Infinity;
    for (const seg of forecourt) {
      const dx = seg.b.x - seg.a.x, dz = seg.b.z - seg.a.z, lenSq = dx * dx + dz * dz || 1;
      const t = Math.max(0, Math.min(1, ((end.x - seg.a.x) * dx + (end.z - seg.a.z) * dz) / lenSq));
      seamDist = Math.min(seamDist, Math.hypot(end.x - seg.a.x - dx * t, end.z - seg.a.z - dz * t));
    }
    return { minZ: Math.min(...localZs), maxZ: Math.max(...localZs), seamDist };
  });
  expect(baotongJoin.minZ).toBeGreaterThanOrEqual(10);
  expect(baotongJoin.maxZ).toBeLessThanOrEqual(34);
  expect(baotongJoin.seamDist).toBeLessThan(0.25);

  // The dormitory walk looks through the flowers just above horizontal. The other walks overlook the paths.
  for (const key of ['wuda-arch', 'lake-dyke', 'moshan-steps', 'qintai-lake', 'baotong-steps']) {
    await walk.selectOption(key);
    await expect(page).toHaveURL(new RegExp(`#walk=${key}&season=spring$`));
    const pose = await page.evaluate(() => {
      const { camera, controls, plantingSurface, terrainTop } = window.__dbg;
      const ground = plantingSurface(camera.position.x, camera.position.z) ?? terrainTop(camera.position.x, camera.position.z);
      const dx = camera.position.x - controls.target.x, dz = camera.position.z - controls.target.z;
      const dy = camera.position.y - controls.target.y;
      const horiz = Math.hypot(dx, dz), dist = Math.hypot(horiz, dy);
      const pitchDeg = Math.atan2(dy, horiz) * 180 / Math.PI;
      return { clearance: camera.position.y - ground, dist, pitchDeg };
    });
    expect(pose.clearance, `${key} clearance`).toBeGreaterThan(2);
    const [low, high] = key === 'wuda-arch' ? [5, 6] : [12, 22];
    expect(pose.pitchDeg, `${key} pitch`).toBeGreaterThanOrEqual(low);
    expect(pose.pitchDeg, `${key} pitch`).toBeLessThanOrEqual(high);
    expect(pose.dist, `${key} dist`).toBeGreaterThanOrEqual(35);
    expect(pose.dist, `${key} dist`).toBeLessThanOrEqual(68);
  }

  // Navigating to #season=snow from scenic walk mode exits walk to core (matching cold-start #season=snow).
  await walk.selectOption('wuda-arch');
  await page.evaluate(() => { location.hash = '#season=snow'; });
  await expect(walk).toBeHidden();
  await expect(page.locator('#cardTitle')).toHaveText('龟蛇锁大江');
  await expect(page).toHaveURL(/#season=snow$/);

  // Visiting a non-default riverside lane (hy-door) and returning to an ordinary site still opens hy-in from #walk-open.
  await page.locator('#b-tower').click();
  await expect(page).toHaveURL(/#view=tower&season=snow$/);
  await page.locator('#walk-open').click();
  await expect(page).toHaveURL(/#walk=hy-in&season=snow$/);
  await walk.selectOption('hy-door');
  await expect(page).toHaveURL(/#walk=hy-door&season=snow$/);
  await page.keyboard.press('Escape');
  await expect(walk).toBeHidden();
  await page.locator('#walk-open').click();
  await expect(page).toHaveURL(/#walk=hy-in&season=snow$/);
  await page.keyboard.press('Escape');
  await expect(page).toHaveURL(/#view=tower&season=snow$/);

  // Changing only #season= on the same #view= preserves manually adjusted camera position AND updates open atlas plates.
  const shiftedX = await page.evaluate(() => {
    const { camera, controls } = window.__dbg;
    controls.dispatchEvent({ type: 'start' });
    camera.position.x += 14;
    controls.update();
    controls.dispatchEvent({ type: 'end' });
    return camera.position.x;
  });
  await page.locator('#atlas-open').click();
  await expect(page.locator('#atlas-plate')).toHaveAttribute('data-plate', 'tower:snow');
  await page.evaluate(() => { location.hash = '#view=tower&season=autumn'; });
  await expect(page.locator('#atlas-plate')).toHaveAttribute('data-plate', 'tower:autumn');
  expect(await page.evaluate(() => window.__dbg.camera.position.x)).toBeCloseTo(shiftedX, 3);
  await page.locator('#atlas-close').click();

  // Navigating from #view=tower to #season=rain resolves to core just like a fresh reload of #season=rain.
  await page.evaluate(() => { location.hash = '#season=rain'; });
  await expect(page.locator('#cardTitle')).toHaveText('龟蛇锁大江');
  await expect(page).toHaveURL(/#season=rain$/);

  // Prototype keys sanitize safely without breaking view or season.
  await page.evaluate(() => { location.hash = 'view=constructor&season=snow'; });
  await expect.poll(() => page.evaluate(() => window.__dbg.season.current)).toBe('snow');
  await expect(page).toHaveURL(/#season=snow$/);
});

async function clippedWalkLabels(page) {
  return page.locator('#walk-view').evaluate(async select => {
    await document.fonts.ready;
    // Native selects can ellipsize their text without changing scrollWidth.
    const style = getComputedStyle(select);
    const available = select.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
    const probe = document.createElement('span');
    Object.assign(probe.style, {
      position: 'fixed', visibility: 'hidden', whiteSpace: 'pre',
      font: style.font, letterSpacing: style.letterSpacing
    });
    document.body.append(probe);
    const clipped = Array.from(select.options, option => option.text).filter(label => {
      probe.textContent = label;
      return probe.getBoundingClientRect().width > available;
    });
    probe.remove();
    return clipped;
  });
}

for (const [width, height] of [[320, 568], [390, 844], [360, 640], [844, 390]]) {
  test(`compact ${width}x${height} exposes 44px season controls in both map and walk modes`, async ({ page }) => {
    await page.setViewportSize({ width, height });
    await page.emulateMedia({ reducedMotion: 'reduce' });
    await ready(page);

    await page.locator('#more-toggle').click();
    const boxes = await page.locator('.season-opt').evaluateAll(els =>
      els.map(el => { const r = el.getBoundingClientRect(); return { left: r.left, right: r.right, height: r.height }; }));
    expect(boxes).toHaveLength(5);
    for (const b of boxes) {
      expect(b.height).toBeGreaterThanOrEqual(44);
      expect(b.left).toBeGreaterThanOrEqual(0);
      expect(b.right).toBeLessThanOrEqual(width);
    }
    await page.locator('.season-opt[data-season="autumn"]').click();
    await expect(page.locator('#more-toggle')).toHaveAttribute('aria-expanded', 'false');
    await expect(page).toHaveURL(/#season=autumn$/);

    // Enter walk mode on compact viewport and verify ⋯ still reaches season controls without overflowing.
    await page.locator('#more-toggle').click();
    await page.locator('#walk-open').click();
    await expect(page.locator('#walk-view')).toBeVisible();
    await expect(page.locator('#more-toggle')).toBeVisible();
    const walkBar = await page.locator('#map-actions').boundingBox();
    expect(walkBar.x).toBeGreaterThanOrEqual(0);
    expect(walkBar.x + walkBar.width).toBeLessThanOrEqual(width);
    expect(await clippedWalkLabels(page)).toEqual([]);

    await page.locator('#more-toggle').click();
    await expect(page.locator('#walk-open')).toBeHidden();
    await expect(page.locator('#poem-toggle')).toBeHidden();
    await expect(page.locator('#reset-view')).toBeHidden();
    expect(await clippedWalkLabels(page)).toEqual([]);
    const wrapBox = await page.locator('#season-wrap').boundingBox();
    expect(wrapBox.y).toBeGreaterThanOrEqual(walkBar.y + walkBar.height);
    expect(wrapBox.x).toBeGreaterThanOrEqual(0);
    expect(wrapBox.x + wrapBox.width).toBeLessThanOrEqual(width);
    await page.locator('.season-opt[data-season="snow"]').click();
    await expect(page).toHaveURL(/#walk=hy-in&season=snow$/);
  });
}
