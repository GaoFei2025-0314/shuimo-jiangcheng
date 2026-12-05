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

  // Step through all 5 scenic walks and verify camera stays clear above ground.
  for (const key of ['wuda-arch', 'lake-dyke', 'moshan-steps', 'qintai-lake', 'baotong-steps']) {
    await walk.selectOption(key);
    await expect(page).toHaveURL(new RegExp(`#walk=${key}&season=spring$`));
    const clearance = await page.evaluate(() => {
      const { camera, terrainTop } = window.__dbg;
      return camera.position.y - terrainTop(camera.position.x, camera.position.z);
    });
    expect(clearance, key).toBeGreaterThan(2);
  }

  // Escape exits scenic walk back to Wuda and preserves season=spring.
  await page.keyboard.press('Escape');
  await expect(walk).toBeHidden();
  await expect(page).toHaveURL(/#view=wuda&season=spring$/);

  // Switching landmark views preserves season=spring.
  await page.locator('#b-tower').click();
  await expect(page).toHaveURL(/#view=tower&season=spring$/);

  // Prototype keys sanitize safely without breaking view or season.
  await page.evaluate(() => { location.hash = 'view=constructor&season=snow'; });
  await expect.poll(() => page.evaluate(() => window.__dbg.season.current)).toBe('snow');
  await expect(page).toHaveURL(/#season=snow$/);
});

for (const [width, height] of [[390, 844], [360, 640], [844, 390]]) {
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

    await page.locator('#more-toggle').click();
    await page.locator('.season-opt[data-season="snow"]').click();
    await expect(page).toHaveURL(/#walk=hy-in&season=snow$/);
  });
}
