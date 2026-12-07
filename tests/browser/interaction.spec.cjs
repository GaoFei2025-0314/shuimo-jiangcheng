const { test, expect, ready, STARTUP } = require('./fixtures.cjs');

async function motion(page) {
  return page.evaluate(() => {
    const times = [];
    window.__testScene.traverse(o => {
      if (o.material && o.material.uniforms && o.material.uniforms.uTime) times.push(o.material.uniforms.uTime.value);
    });
    return { times, frames: window.__testMapPaints, camera: window.__testCamera.position.toArray(), target: window.__testControls.target.toArray(),
      tweens: gsap.getTweensOf([window.__testCamera.position, window.__testControls.target]).length };
  });
}

test('reduced motion switches instantly and freezes automatic scenery', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await ready(page);
  await page.evaluate(() => {
    // Idle shadow baking has its own scene. Count paints of the map itself.
    window.__testMapPaints = 0;
    window.__testScene.onAfterRender = () => { window.__testMapPaints++; };
  });
  await page.getByRole('button', { name: '黄鹤楼', exact: true }).click();
  await expect(page.locator('#cardTitle')).toHaveText('黄鹤楼');
  await expect.poll(() => page.evaluate(() => window.__testMapPaints)).toBeGreaterThan(0);
  const underline = await page.locator('#nav [aria-pressed="true"]').evaluate(button =>
    getComputedStyle(button, '::after').transitionDuration);
  expect(underline).toBe('0s');
  // The new card text resizes the panel; its ResizeObserver re-measures the layout and the map
  // repaints once more some hundreds of milliseconds later. Sample after that legitimate repaint.
  await expect.poll(async () => {
    const before = await page.evaluate(() => window.__testMapPaints);
    await page.waitForTimeout(300);
    return await page.evaluate(() => window.__testMapPaints) === before;
  }, { timeout: 5000 }).toBe(true);
  const first = await motion(page);
  expect(first.tweens).toBe(0);
  await page.waitForTimeout(150);
  const next = await motion(page);
  next.camera.forEach((value, i) => expect(value).toBeCloseTo(first.camera[i], 8));
  expect(next.times).toEqual(first.times);
  expect(next.frames).toBe(first.frames);
});

test('river strokes drift gently while planting sways at a fixed city camera', async ({ page }) => {
  await page.setViewportSize({ width: 1080, height: 720 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await ready(page);
  const changed = await page.evaluate(() => {
    const scene = window.__testScene, renderer = window.__testRenderer, camera = window.__testCamera;
    const water = scene.children.find(node => node.material?.uniforms?.uBoats).material;
    const planting = new Set();
    scene.traverse(node => { if (node.material?.userData?.windVegetation) planting.add(node.material); });
    // At a fixed camera, compare a brief glance with a longer look at the water.
    const target = new THREE.WebGLRenderTarget(540, 360);
    const previous = renderer.getRenderTarget();
    function frame() {
      const pixels = new Uint8Array(target.width * target.height * 4);
      renderer.render(scene, camera);
      renderer.readRenderTargetPixels(target, 0, 0, target.width, target.height, pixels);
      return pixels;
    }
    function changedPixels(materials, seconds) {
      const saved = materials.map(m => m.uniforms.uTime);
      try {
        for (const m of materials) m.uniforms.uTime = { value: 0 };
        const start = frame();
        for (const m of materials) m.uniforms.uTime.value = seconds;
        const end = frame();
        let count = 0;
        for (let i = 0; i < end.length; i += 4) {
          if (Math.abs(start[i + 1] - end[i + 1]) >= 12) count++;
        }
        return count;
      } finally {
        materials.forEach((m, i) => { m.uniforms.uTime = saved[i]; });
      }
    }
    try {
      renderer.setRenderTarget(target);
      return {
        riverGlance: changedPixels([water], 1.6),
        riverDrift: changedPixels([water], 9.6),
        planting: changedPixels([...planting], 1.6)
      };
    } finally {
      renderer.setRenderTarget(previous);
      target.dispose();
    }
  });
  expect(changed.riverGlance).toBeGreaterThan(80);
  expect(changed.riverDrift).toBeGreaterThan(changed.riverGlance);
  expect(changed.riverDrift).toBeGreaterThan(300);
  expect(changed.planting).toBeGreaterThan(60);
});

test('changing the system motion preference stops a running flight', async ({ page }) => {
  await ready(page);
  await page.getByRole('button', { name: '东湖', exact: true }).click();
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await expect.poll(async () => (await motion(page)).tweens).toBe(0);
  const first = await motion(page);
  await page.waitForTimeout(150);
  expect((await motion(page)).times).toEqual(first.times);
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await expect.poll(async () => (await motion(page)).times[0]).toBeGreaterThan(first.times[0]);
});

test('rapid navigation keeps the last title and selected button', async ({ page }) => {
  await ready(page);
  for (const id of ['tower', 'lake', 'bridge', 'customs']) await page.locator(`#b-${id}`).click();
  await expect(page.locator('#cardTitle')).toHaveText('江汉关');
  await expect(page.locator('#b-customs')).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('#nav [aria-pressed="true"]')).toHaveCount(1);
  await expect.poll(async () => (await motion(page)).tweens).toBe(0);
  await expect(page.locator('#card')).toHaveCSS('opacity', '1');
  await expect(page.locator('#cardTitle')).toHaveText('江汉关');
});

test('dragging interrupts the camera flight', async ({ page }) => {
  await ready(page);
  await page.getByRole('button', { name: '东湖', exact: true }).click();
  await page.mouse.move(800, 500);
  await page.mouse.down();
  await page.mouse.move(930, 540, { steps: 5 });
  await page.mouse.up();
  expect((await motion(page)).tweens).toBe(0);
  await expect(page.locator('#card')).toHaveCSS('opacity', '1');
});

test('a disappearing focused landmark moves focus to its navigation button', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await ready(page);
  const mark = page.getByRole('button', { name: '移至黄鹤楼', exact: true });
  await mark.focus();
  await page.keyboard.press('Enter');
  await expect(page.locator('#b-tower')).toBeFocused();
  await expect(mark).toBeHidden();
});

test('invisible landmark buttons cannot enter the tab order', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await ready(page);
  await page.getByRole('button', { name: '黄鹤楼', exact: true }).click();
  const invisibleFocusable = await page.locator('.mark').evaluateAll(marks => marks.filter(m =>
    (getComputedStyle(m).opacity < .35 || getComputedStyle(m).visibility === 'hidden') && !m.disabled && m.tabIndex >= 0
  ).length);
  expect(invisibleFocusable).toBe(0);
});

test('all sixteen navigation destinations and music toggle remain usable', async ({ page }) => {
  // 与其他逐个走遍景点的用例一样放宽到 60 秒：无 GPU 的 Chromium 用软件光栅，每帧约 0.2 秒
  test.setTimeout(60000);
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await ready(page);
  const titles = { home: '两江四岸', core: '龟蛇锁大江', tower: '黄鹤楼', bridge: '武汉长江大桥', qc: '晴川阁', tv: '龟山电视塔', customs: '江汉关', wuda: '武大 · 老斋舍', lake: '东湖',
    yingwuzhou: '鹦鹉洲长江大桥', honglou: '红楼', hongshan: '洪山宝塔 · 宝通禅寺', museum: '湖北省博物馆', guiyuan: '归元禅寺', qintai: '古琴台', watertower: '汉口水塔' };
  await expect(page.locator('#nav button')).toHaveCount(Object.keys(titles).length);
  for (const [id, title] of Object.entries(titles)) {
    await page.locator(`#b-${id}`).click();
    await expect(page.locator('#cardTitle')).toHaveText(title);
  }
  await page.locator('#sound').click();
  await expect(page.locator('#sound')).toHaveAttribute('aria-pressed', 'true');
  await page.locator('#sound').click();
  await expect(page.locator('#sound')).toHaveAttribute('aria-pressed', 'false');
});

test('the architectural atlas opens shareable riverbank walks and district overlooks and restores navigation', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await ready(page);
  const walk = page.getByRole('combobox', { name: '选择江岸街巷视角' });
  await expect(walk).toBeHidden();
  await page.locator('#atlas-open').click();
  await page.locator('#atlas-walk').click();
  await expect(walk).toBeFocused();
  await expect(walk.locator('optgroup[label="街巷近景"] option')).toHaveCount(8);
  await expect(walk.locator('optgroup[label="小城沙盘斜俯视"] option')).toHaveCount(2);
  await expect(page).toHaveURL(/#walk=hy-in$/);
  await walk.selectOption('wc-above');
  await expect.poll(() => page.evaluate(() => window.__testCamera.position.y)).toBeGreaterThan(40);
  await walk.selectOption('wc-out');
  await expect(page).toHaveURL(/#walk=wc-out$/);
  await expect(page.locator('#dock')).toBeHidden();
  const position = () => page.evaluate(() => window.__testCamera.position.toArray());
  const before = await position();
  await page.setViewportSize({ width: 390, height: 844 });
  await expect.poll(position).toEqual(before);
  const bounds = await walk.boundingBox();
  expect(bounds.x).toBeGreaterThanOrEqual(0);
  expect(bounds.x + bounds.width).toBeLessThanOrEqual(390);
  await page.keyboard.press('Escape');
  await expect(walk).toBeHidden();
  await expect(page.locator('#dock')).toBeVisible();
  await expect(page).not.toHaveURL(/#walk=/);
  await expect.poll(() => page.evaluate(() => window.__testCamera.position.y)).toBeGreaterThan(30);
});

test('a shared walk opens at street height and an unknown hash leaves the map usable', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/#walk=hy-out');
  const selector = page.locator('#walk-view');
  await expect(selector).toHaveValue('hy-out');
  await expect(selector).toBeVisible();
  await expect.poll(() => page.evaluate(() => window.__testCamera?.position.y)).toBeLessThan(6);
  await page.evaluate(() => { location.hash = 'walk=unknown'; });
  await expect(selector).toBeHidden();
  await expect(page.locator('#nav')).toBeVisible();
});

test('shareable #view URLs, compass north reset, bridge close-up return and top-bar street walk controls work end-to-end', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  // Prototype keys and unknown view names safely fall back to the default view on cold start and hashchange.
  for (const [i, bad] of ['constructor', 'unknown'].entries()) {
    await page.goto(`/?c=${i}#view=${bad}`);
    await expect.poll(() => page.evaluate(() => window.__ready === true), STARTUP).toBe(true);
    await expect(page.locator('#cardTitle')).toHaveText('龟蛇锁大江');
    await expect(page).not.toHaveURL(/#view=/);
  }

  await page.goto('/#view=museum');
  await expect.poll(() => page.evaluate(() => window.__ready === true), STARTUP).toBe(true);
  await expect(page.locator('#cardTitle')).toHaveText('湖北省博物馆');
  await expect(page.locator('#b-museum')).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('#b-hongshan')).toHaveText('洪山');

  await page.locator('#b-home').click();
  await expect(page.locator('#reset-view')).toHaveAttribute('aria-disabled', 'true');
  await expect(page.locator('#reset-view')).toBeHidden();

  await page.locator('#b-bridge').click();
  await expect(page.locator('#reset-view')).toBeVisible();
  await expect(page).toHaveURL(/#view=bridge$/);
  await expect(page.locator('#compass')).toHaveAttribute('aria-disabled', 'false');
  const beforeNorth = await page.evaluate(() => {
    const c = window.__testCamera.position, t = window.__testControls.target;
    return { target: t.toArray(), y: c.y, horiz: Math.hypot(c.x - t.x, c.z - t.z) };
  });
  await page.locator('#compass').click();
  const afterNorth = await page.evaluate(() => {
    const c = window.__testCamera.position, t = window.__testControls.target;
    return {
      az: Math.abs(Math.atan2(c.x - t.x, c.z - t.z) * 180 / Math.PI),
      target: t.toArray(), y: c.y, horiz: Math.hypot(c.x - t.x, c.z - t.z)
    };
  });
  expect(afterNorth.az).toBeLessThan(.5);
  afterNorth.target.forEach((v, i) => expect(v).toBeCloseTo(beforeNorth.target[i], 6));
  expect(afterNorth.y).toBeCloseTo(beforeNorth.y, 6);
  expect(afterNorth.horiz).toBeCloseTo(beforeNorth.horiz, 6);
  await expect(page.locator('#compass')).toHaveAttribute('aria-disabled', 'true');

  // Bridge craft close-up: manual zoom-out past 50 clears #bridge-whole and restores minDistance.
  await page.locator('#atlas-open').click();
  // Verify multi-touch (including second finger outside stage) and vertical swipes do not turn atlas pages.
  const startSite = await page.locator('#atlas-site').inputValue();
  await page.evaluate(() => {
    const stage = document.querySelector('#atlas .atlas-stage');
    const caption = document.getElementById('atlas-caption');
    const fire = (el, type, id, x, y) => el.dispatchEvent(new PointerEvent(type, { bubbles: true, pointerType: 'touch', pointerId: id, clientX: x, clientY: y }));
    fire(stage, 'pointerdown', 1, 240, 200);
    fire(caption, 'pointerdown', 2, 120, 320);
    fire(stage, 'pointerup', 1, 120, 200);
    fire(caption, 'pointerup', 2, 120, 320);
    fire(stage, 'pointerdown', 3, 200, 180);
    fire(stage, 'pointerup', 3, 210, 290);
  });
  await expect(page.locator('#atlas-site')).toHaveValue(startSite);
  await page.evaluate(() => {
    const stage = document.querySelector('#atlas .atlas-stage');
    stage.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerType: 'touch', pointerId: 4, clientX: 260, clientY: 200 }));
    stage.dispatchEvent(new PointerEvent('pointerup', { bubbles: true, pointerType: 'touch', pointerId: 4, clientX: 160, clientY: 205 }));
  });
  await expect(page.locator('#atlas-site')).not.toHaveValue(startSite);
  await page.locator('#atlas-site').selectOption('bridge');
  await page.locator('#atlas-craft').click();
  await page.locator('#atlas-locate').click();
  await expect(page.locator('#bridge-whole')).toBeVisible();
  await page.evaluate(() => {
    const c = window.__testCamera.position, t = window.__testControls.target;
    window.__testControls.dispatchEvent({ type: 'start' });
    c.sub(t).setLength(65).add(t);
    window.__testControls.update();
    window.__testControls.dispatchEvent({ type: 'end' });
  });
  await expect(page.locator('#bridge-whole')).toBeHidden();
  expect(await page.evaluate(() => window.__testControls.minDistance)).toBe(22);

  // Re-enter craft close-up and exit via Escape.
  await page.locator('#atlas-open').click();
  await page.locator('#atlas-craft').click();
  await page.locator('#atlas-locate').click();
  await expect(page.locator('#bridge-whole')).toBeVisible();
  await expect(page.locator('#title')).toBeHidden();
  await page.keyboard.press('Escape');
  await expect(page.locator('#bridge-whole')).toBeHidden();
  await expect(page.locator('#title')).toBeVisible();

  await page.locator('#walk-open').click();
  await expect(page.locator('#painting-toggle')).toHaveText('退出街巷');
  await expect(page.locator('#walk-hint')).toBeVisible();
  await expect(page.locator('#walk-view')).toBeFocused();
  expect(await page.locator('#walk-view').evaluate(el => getComputedStyle(el).outlineStyle)).toBe('none');
  await page.locator('#walk-next').click();
  await expect(page).toHaveURL(/#walk=hy-door$/);
  // Navigating to a #view= hash while in walk mode must land on that view without clobbering it.
  await page.evaluate(() => { location.hash = '#view=museum'; });
  await expect(page.locator('#walk-view')).toBeHidden();
  await expect(page.locator('#cardTitle')).toHaveText('湖北省博物馆');
  await expect(page).toHaveURL(/#view=museum$/);
  // Opening an unknown #view= hash during active browsing falls back to the default two-rivers view.
  await page.evaluate(() => { location.hash = '#view=unknown'; });
  await expect(page.locator('#cardTitle')).toHaveText('龟蛇锁大江');
  await expect(page).not.toHaveURL(/#view=/);
});
