const { test, expect, ready, beforeMap, STARTUP } = require('./fixtures.cjs');

for (const library of ['THREE', 'OrbitControls', 'BufferGeometryUtils', 'gsap']) {
  test(`a missing inline ${library} shows a recoverable error`, async ({ page }) => {
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await beforeMap(page, name => {
      if (name === 'THREE' || name === 'gsap') delete window[name];
      else delete THREE[name];
    }, library);
    await page.goto('/');
    await expect(page.getByRole('button', { name: '重新加载' })).toBeVisible();
    await expect(page.locator('#loadMessage')).toContainText('内置场景资源不完整');
    await expect(page.locator('#nav button:enabled')).toHaveCount(0);
    expect(await page.evaluate(() => window.__ready)).toBe(false);
    await expect(page.locator('canvas')).toHaveCount(0);
    expect(errors).toEqual([]);
    await page.getByRole('button', { name: '重新加载' }).click();
    await expect.poll(() => page.evaluate(() => window.__ready === true), STARTUP).toBe(true);
    await expect(page.locator('canvas')).toHaveCount(1);
  });
}

test('navigation stays disabled while the scene is being built', async ({ page }) => {
  await beforeMap(page, () => {
    const load = THREE.TextureLoader.prototype.loadAsync;
    const gate = new Promise(resolve => { window.__resumeScene = resolve; });
    THREE.TextureLoader.prototype.loadAsync = function (...args) {
      return gate.then(() => load.apply(this, args));
    };
  });
  await page.goto('/', { waitUntil: 'domcontentloaded' });
  await expect(page.locator('#nav button:disabled')).toHaveCount(16);
  await expect(page.locator('#more-toggle')).toBeDisabled();
  expect(await page.evaluate(() => window.__ready)).toBe(false);
  await page.evaluate(() => window.__resumeScene());
  await expect.poll(() => page.evaluate(() => window.__ready === true), STARTUP).toBe(true);
  await expect(page.locator('#nav button:enabled')).toHaveCount(16);
});

test('WebGL creation failure is explained', async ({ page }) => {
  await page.addInitScript(() => {
    const getContext = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (kind, ...args) {
      return /webgl/i.test(kind) ? null : getContext.call(this, kind, ...args);
    };
  });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.goto('/');
  await expect(page.getByRole('button', { name: '重新加载' })).toBeVisible();
  await expect(page.locator('#loadMessage')).toContainText('三维');
  expect(errors).toEqual([]);
});

test('context loss disables interaction and clears readiness', async ({ page }) => {
  await ready(page);
  await page.locator('canvas').dispatchEvent('webglcontextlost');
  await expect(page.getByRole('button', { name: '重新加载' })).toBeVisible();
  await expect(page.locator('#nav button:enabled')).toHaveCount(0);
  expect(await page.evaluate(() => window.__ready)).toBe(false);
});

test('system fonts are used if embedded fonts are unavailable', async ({ page }) => {
  await beforeMap(page, () => {
    const sheet = document.querySelector('style').sheet;
    for (let i = sheet.cssRules.length - 1; i >= 0; i--) {
      if (sheet.cssRules[i].type === CSSRule.FONT_FACE_RULE) sheet.deleteRule(i);
    }
  });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await ready(page);
  await expect(page.locator('#err')).toBeHidden();
  await expect(page.locator('#nav button:enabled')).toHaveCount(16);
  expect(errors).toEqual([]);
});
