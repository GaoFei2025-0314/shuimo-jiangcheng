const { join } = require('node:path');
const { pathToFileURL } = require('node:url');
const { test, expect, ready, beforeMap, STARTUP } = require('./fixtures.cjs');

test('the single file opens offline and all three font faces load without network requests', async ({ page, context }) => {
  const requests = [], errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await context.route('**/*', route => {
    const url = route.request().url();
    if (url.startsWith('file:') || url.startsWith('blob:') || url.startsWith('data:')) return route.continue();
    requests.push(url);
    return route.abort();
  });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto(pathToFileURL(join(__dirname, '../../dist/index.html')).href, { waitUntil: 'domcontentloaded' });
  await expect.poll(() => page.evaluate(() => window.__ready === true), STARTUP).toBe(true);
  await expect(page.locator('#nav button:enabled')).toHaveCount(16);
  const loaded = await page.evaluate(async () => {
    const styles = ['400 18px "Ma Shan Zheng"', '400 18px "Noto Serif SC"', '600 18px "Noto Serif SC"'];
    return Promise.all(styles.map(async style => (await document.fonts.load(style, '水墨江城'))
      .some(face => face.status === 'loaded')));
  });
  expect(loaded).toEqual([true, true, true]);
  expect(requests).toEqual([]);
  expect(errors).toEqual([]);
});

test('an initialization exception leaves navigation disabled and offers recovery', async ({ page }) => {
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await beforeMap(page, () => {
    THREE.BufferGeometryUtils.mergeBufferGeometries = () => { throw new Error('Injected initialization failure'); };
  });
  await page.goto('/');
  await expect(page.locator('#retry')).toBeVisible();
  await expect(page.locator('#loadMessage')).toContainText('三维场景未能初始化');
  await expect(page.locator('#nav button:enabled')).toHaveCount(0);
  expect(await page.evaluate(() => window.__ready)).toBe(false);
  expect(errors).toEqual([]);
});

test('failure during the first frame never reports ready', async ({ page }) => {
  await page.addInitScript(() => {
    const original = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (type, ...args) {
      const context = original.call(this, type, ...args);
      if (context && /webgl/i.test(type)) context.drawElements = () => { throw new Error('Injected first-frame failure'); };
      return context;
    };
  });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.goto('/');
  await expect(page.locator('#retry')).toBeVisible();
  await expect(page.locator('#loadMessage')).toContainText('画面已中断');
  expect(await page.evaluate(() => window.__ready)).toBe(false);
  expect(errors).toEqual([]);
});

test('wheel zoom cancels flight and panel gestures do not reach map controls', async ({ page }) => {
  await ready(page);
  await page.locator('#b-lake').click();
  await page.mouse.move(750, 500);
  await page.mouse.wheel(0, -200);
  await expect.poll(() => page.evaluate(() => gsap.getTweensOf([window.__testCamera.position, window.__testControls.target]).length)).toBe(0);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.evaluate(() => { window.__gestureStarts = 0; window.__testControls.addEventListener('start', () => window.__gestureStarts++); });
  await page.locator('#more-toggle').click();
  await page.locator('#poem-toggle').click();
  await page.locator('#poem').hover();
  await page.mouse.wheel(0, 120);
  expect(await page.evaluate(() => window.__gestureStarts)).toBe(0);
});

test('Tab visits only visible controls and Enter activates the focused destination', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await ready(page);
  await page.locator('#b-tower').click();
  for (let i = 0; i < 15; i++) {
    await page.keyboard.press('Tab');
    expect(await page.evaluate(() => {
      const el = document.activeElement;
      return !el.classList.contains('mark') || (!el.disabled && el.getAttribute('aria-hidden') === 'false' && getComputedStyle(el).visibility === 'visible');
    })).toBe(true);
  }
  await page.locator('#b-wuda').focus();
  await page.keyboard.press('Enter');
  await expect(page.locator('#cardTitle')).toHaveText('武大 · 老斋舍');
});

async function controlPaintTiming(page, animate = true, viewport = { width: 480, height: 360 }) {
  await page.setViewportSize(viewport);
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?debug');
  await page.waitForFunction(() => window.__dbg && window.__ready);
  await page.evaluate(async animate => {
    if (animate) window.motionChanged = new Promise(done => {
      matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change', done, { once: true });
    });
    await document.fonts.ready;
    const nativeFrame = window.requestAnimationFrame.bind(window);
    const nativeCancel = window.cancelAnimationFrame.bind(window);
    const queued = new Map();
    let nextId = -1;
    window.requestAnimationFrame = callback => {
      const id = nextId--;
      queued.set(id, callback);
      return id;
    };
    window.cancelAnimationFrame = id => {
      if (id < 0) queued.delete(id);
      else nativeCancel(id);
    };
    // 接住应用已经排队的真实帧，从下一次回调起只推进指定的时间。
    await new Promise(done => nativeFrame(() => nativeFrame(done)));
    let now = Math.ceil(performance.now()), painted = false, multisample;
    window.__dbg.scene.onAfterRender = renderer => {
      painted = true;
      multisample = Boolean(renderer.getRenderTarget()?.isWebGLMultisampleRenderTarget);
    };
    function tick(ms) {
      now += ms;
      painted = false;
      const callbacks = [...queued.keys()];
      for (const id of callbacks) {
        const callback = queued.get(id);
        queued.delete(id);
        callback?.(now);
      }
      return painted;
    }
    window.tickPaint = tick;
    window.samplePaint = ms => {
      tick(ms);
      // 慢帧后的节流可跳过若干 rAF，记录下一次真正绘到的印版。
      for (let i = 0; !painted && i < 100; i++) tick(16);
      if (!painted) throw Error('No scene paint after the injected frame');
      return { multisample, slow: window.__dbg.slowRaster };
    };
  }, animate);
  if (animate) {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    await page.evaluate(() => window.motionChanged.then(() => true));
  }
}

test('the still map paints at about 30 fps and returns to full cadence on input', async ({ page }) => {
  await controlPaintTiming(page);
  const report = await page.evaluate(() => {
    function paints(count, ms = 1000 / 60) {
      let total = 0;
      for (let i = 0; i < count; i++) total += Number(window.tickPaint(ms));
      return total;
    }
    const active = paints(8);
    paints(14, 79);
    const idle = paints(16);
    document.dispatchEvent(new PointerEvent('pointermove'));
    const resumed = paints(8);
    window.__dbg.controls.dispatchEvent({ type: 'start' });
    paints(14, 79);
    const held = paints(8);
    window.__dbg.controls.dispatchEvent({ type: 'end' });
    return { active, idle, resumed, held };
  });
  expect(report.active).toBe(8);
  expect(report.idle).toBeGreaterThanOrEqual(7);
  expect(report.idle).toBeLessThanOrEqual(9);
  expect(report.resumed).toBe(8);
  expect(report.held).toBe(8);
});

test('a hidden page stops painting and reduced motion repaints only on changes', async ({ page }) => {
  await controlPaintTiming(page, false);
  const report = await page.evaluate(() => {
    let hidden = false;
    Object.defineProperty(document, 'hidden', { configurable: true, get: () => hidden });
    function visibility(next) {
      hidden = next;
      document.dispatchEvent(new Event('visibilitychange'));
    }
    const paints = () => Array.from({ length: 6 }, () => window.tickPaint(16)).filter(Boolean).length;
    paints(); // Settle any layout invalidation from startup.
    const before = paints();
    visibility(true);
    window.__dbg.controls.dispatchEvent({ type: 'change' });
    const background = paints();
    visibility(false);
    const returned = paints();
    const still = paints();
    delete document.hidden;
    return { before, background, returned, still };
  });
  expect(report).toEqual({ before: 0, background: 0, returned: 1, still: 0 });
});

test('three consecutive fast full-size still paints restore multisampling', async ({ page }) => {
  await controlPaintTiming(page);
  const report = await page.evaluate(() => {
    window.samplePaint(16);
    window.samplePaint(650); // Let startup paints settle before sampling still frames.
    const samples = [180, 180, 79, 79, 80, 79, 79, 79].map(window.samplePaint);
    [180, 180, 79].forEach(window.samplePaint);
    window.__dbg.camera.position.x += 5;
    window.samplePaint(79); // 上一帧是第二次快静景，本次绘制包含镜头变化。
    const afterMotion = Array.from({ length: 12 }, () => window.samplePaint(79));
    const state = Object.getOwnPropertyDescriptor(window.__dbg, 'slowRaster');
    return { samples, afterMotion, readOnly: Boolean(state?.get && !state.set) };
  });
  expect(report.samples.map(s => s.multisample)).toEqual([true, false, false, false, false, false, false, true]);
  expect(report.samples.map(s => s.slow)).toEqual([false, true, true, true, true, true, true, false]);
  expect(report.afterMotion.map(s => s.slow)).toEqual([...Array(11).fill(true), false]);
  expect(report.afterMotion.map(s => s.multisample)).toEqual([...Array(11).fill(false), true]);
  expect(report.readOnly).toBe(true);
});

test('motion at 1x keeps full resolution and reuses the two print depth attachments', async ({ page }) => {
  await controlPaintTiming(page);
  const releases = await page.evaluate(() => {
    window.samplePaint(16);
    window.samplePaint(650);
    const renderer = window.__testRenderer, gl = renderer.getContext();
    const setTarget = renderer.setRenderTarget.bind(renderer), remove = gl.deleteTexture.bind(gl);
    const depths = new Map();
    renderer.setRenderTarget = target => {
      setTarget(target);
      if (!target?.depthTexture) return;
      const handle = renderer.properties.get(target.depthTexture).__webglTexture;
      if (!handle) throw Error('The depth attachment has no allocated GPU texture');
      if (!depths.has(handle)) depths.set(handle, { multisample: Boolean(target.isWebGLMultisampleRenderTarget), deleted: 0 });
    };
    gl.deleteTexture = texture => {
      const depth = depths.get(texture);
      if (depth) depth.deleted++;
      remove(texture);
    };
    const still = window.samplePaint(16);
    const sampleQuality = () => ({ ratio: window.__dbg.pixelRatio, multisample: window.__dbg.printMSAA });
    function moveAndSettle() {
      window.__dbg.camera.position.x += 5;
      window.samplePaint(16);
      const start = sampleQuality();
      for (let i = 0; i < 7; i++) window.tickPaint(79);
      window.samplePaint(79); // 632ms since the change, still in motion quality.
      const tail = sampleQuality();
      window.samplePaint(24); // 656ms since the change, full quality again.
      return [start, tail, sampleQuality()];
    }
    const cycles = [moveAndSettle(), moveAndSettle()];
    const beforeReplacement = [...depths.values()].map(d => d.deleted);
    [180, 180, 79, 79, 79].forEach(window.samplePaint);
    const beforeCleanup = [...depths.values()].map(d => d.deleted);
    renderer.domElement.dispatchEvent(new Event('webglcontextlost', { cancelable: true }));
    return { still, cycles, beforeReplacement, beforeCleanup, textures: [...depths.values()] };
  });
  expect(releases.still.multisample).toBe(true);
  const cycle = [false, false, true].map(multisample => ({ ratio: 1, multisample }));
  expect(releases.cycles).toEqual([cycle, cycle]);
  expect(releases.beforeReplacement).toEqual([0, 0]);
  expect(releases.beforeCleanup).toEqual([1, 0, 1, 0]);
  expect(releases.textures).toEqual([
    { multisample: true, deleted: 1 }, { multisample: false, deleted: 1 },
    { multisample: false, deleted: 1 }, { multisample: true, deleted: 1 }
  ]);
});

test('motion quality ends during the damping tail', async ({ page }) => {
  await page.addInitScript(() => Object.defineProperty(window, 'devicePixelRatio', { get: () => 2 }));
  await controlPaintTiming(page, true, { width: 1200, height: 720 });
  const report = await page.evaluate(() => {
    const { camera, controls } = window.__dbg;
    const quality = () => ({ ratio: window.__dbg.pixelRatio, multisample: window.__dbg.printMSAA });
    function move(amount) {
      camera.position.x += amount;
      controls.dispatchEvent({ type: 'change' });
    }
    function tailPaint(ms) {
      move(.001);
      return window.tickPaint(ms);
    }
    window.samplePaint(16);
    window.samplePaint(650);
    move(5);
    window.samplePaint(16);
    const moving = quality();
    for (let i = 0; i < 8; i++) tailPaint(79);
    const before = quality(); // 632ms since the visible movement.
    const recoveredPaint = tailPaint(24); // 656ms, with another change event.
    const recovered = quality();
    const continuedPaint = tailPaint(16);
    return { moving, before, recoveredPaint, recovered, continuedPaint, continued: quality() };
  });
  expect(report.moving.ratio).toBeLessThan(2);
  expect(report.moving.multisample).toBe(false);
  expect(report.before).toEqual(report.moving);
  expect(report.recoveredPaint).toBe(true);
  expect(report.recovered).toEqual({ ratio: 2, multisample: true });
  expect(report.continuedPaint).toBe(true);
  expect(report.continued).toEqual(report.recovered);
});

test('motion budgets drawing pixels on a 2x display and reduced motion restores full quality', async ({ page }) => {
  await page.addInitScript(() => Object.defineProperty(window, 'devicePixelRatio', { get: () => 2 }));
  await controlPaintTiming(page, true, { width: 1200, height: 720 });
  const motion = await page.evaluate(() => {
    window.__dbg.controls.dispatchEvent({ type: 'start' });
    window.samplePaint(16);
    const { pixelRatio, printMSAA } = window.__dbg;
    const { width, height } = window.__testRenderer.domElement;
    const readOnly = ['pixelRatio', 'printMSAA'].every(key => {
      const descriptor = Object.getOwnPropertyDescriptor(window.__dbg, key);
      return descriptor?.get && !descriptor.set;
    });
    window.motionChanged = new Promise(done => {
      matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change', done, { once: true });
    });
    return { pixelRatio, printMSAA, pixels: width * height, readOnly };
  });
  expect(motion.pixelRatio).toBeCloseTo(Math.sqrt(2500000 / (1200 * 720)), 5);
  expect(motion.printMSAA).toBe(false);
  expect(motion.pixels).toBeLessThanOrEqual(2500000);
  expect(motion.readOnly).toBe(true);
  await page.emulateMedia({ reducedMotion: 'reduce' });
  const still = await page.evaluate(async () => {
    await window.motionChanged;
    return { ...window.samplePaint(16), pixelRatio: window.__dbg.pixelRatio, printMSAA: window.__dbg.printMSAA };
  });
  expect(still.pixelRatio).toBe(2);
  expect(still.printMSAA).toBe(true);
  expect(still.multisample).toBe(true);
});
