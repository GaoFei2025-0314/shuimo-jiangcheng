const { test, expect, ready } = require('./fixtures.cjs');
const { measure } = require('./art-metrics.cjs');

// 画面经营回归：主镜头的明度三值、画心细节集中度与浅绛色谱。
// 阈值取自本轮改动前后同机测量：改动前两江 light .45 / 集中度 1.31 / 色谱外 .28，
// 黄鹤楼集中度 1.85；paintover 目标分别为 .66 / 1.89 与 2.29。阈值落在改动前与改动后之间。
const FRAMES = {
  core: { focus: [.54, .62, .2], light: .51, dark: .027, concentration: 1.7 },
  tower: { focus: [.56, .45, .15], dark: .068, concentration: 2.05 }
};

test('hero frames keep the notan, focus and qianjiang palette', async ({ page }, info) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await ready(page);
  for (const [key, frame] of Object.entries(FRAMES)) {
    if (key !== 'core') await page.locator('#b-' + key).click();
    await page.evaluate(() => new Promise(done => setTimeout(() =>
      requestAnimationFrame(() => requestAnimationFrame(done)), 400)));
    const png = await page.screenshot({ animations: 'disabled' });
    const art = await measure(page, png, frame);
    await info.attach(key + '-art.json', { body: JSON.stringify(art, null, 2), contentType: 'application/json' });
    if (frame.light) expect(art.light, key + ' paper share').toBeGreaterThan(frame.light);
    if (frame.dark) expect(art.dark, key + ' deep ink accent').toBeGreaterThan(frame.dark);
    expect(art.concentration, key + ' detail gathers on the focus').toBeGreaterThan(frame.concentration);
    expect(art.chroma99, key + ' chroma ceiling').toBeLessThan(.06);
    expect(art.offPalette, key + ' hues outside ochre and indigo').toBeLessThan(.02);
  }
});

// 同机位只看檐下回廊，不让白天、台阶或远山的亮度掩盖窗棂与柱网连成一片的情况。
test('map landmarks keep lit panels between ground-floor ink strokes', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await ready(page);
  for (const [view, region] of [
    ['tower', [.519, .545, .608, .573]],
    ['qc', [.393, .366, .543, .412]]
  ]) {
    await page.locator('#b-' + view).click();
    await expect(page.locator('#b-' + view)).toHaveAttribute('aria-pressed', 'true');
    await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
    const panel = await measure(page, await page.screenshot({ animations: 'disabled' }), {
      region, exclude: [], focus: [.5, .5, 1]
    });
    expect(panel.black, view + ' blocked shadows').toBeLessThan(.45);
    expect(panel.mid, view + ' light filtering through').toBeGreaterThan(.2);
    expect(panel.focusDetail, view + ' lattice strokes').toBeGreaterThan(.045);
  }
});

test('scroll mounting keeps yingwuzhou title single-line, TV tower spire in frame, and soil hues warm', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await ready(page);
  await page.locator('#b-yingwuzhou').click();
  await page.evaluate(() => new Promise(done => setTimeout(() =>
    requestAnimationFrame(() => requestAnimationFrame(done)), 400)));

  const frame1440 = await page.evaluate(() => {
    const title = document.getElementById('cardTitle');
    const rect = title.getBoundingClientRect();
    const lineHeight = parseFloat(getComputedStyle(title).lineHeight);
    const scene = window.__testScene, camera = window.__testCamera, T = window.THREE;
    let maxH = -Infinity, topPt = null;
    const soilHues = [];
    scene.traverse(obj => {
      if (obj.isMesh && obj.geometry) {
        const box = new T.Box3().setFromObject(obj);
        const cx = (box.min.x + box.max.x) / 2, cz = (box.min.z + box.max.z) / 2;
        if (Math.hypot(cx - (-161), cz - (-95)) < 45 && box.max.y > maxH) {
          maxH = box.max.y;
          topPt = new T.Vector3(cx, box.max.y, cz);
        }
      }
      if (obj.name && /土径|薄草地|坡脚露土/.test(obj.name)) {
        const ink = obj.material?.uniforms?.uInk?.value;
        if (ink) {
          const [r, g, b] = [ink.r, ink.g, ink.b];
          const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
          const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
          const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
          const A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s;
          const B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s;
          const h = (Math.atan2(B, A) + 2 * Math.PI) % (2 * Math.PI);
          soilHues.push({ name: obj.name, h });
        }
      }
    });
    topPt.project(camera);
    const tvTopY = (1 - topPt.y) * 0.5 * window.innerHeight;
    return { text: title.textContent, ratio: rect.height / lineHeight, tvTopY, soilHues };
  });
  expect(frame1440.text).toBe('鹦鹉洲长江大桥');
  expect(frame1440.ratio).toBeLessThanOrEqual(1.45);
  expect(frame1440.tvTopY).toBeGreaterThanOrEqual(12);
  expect(frame1440.tvTopY).toBeLessThan(360);
  expect(frame1440.soilHues.length).toBeGreaterThan(0);
  for (const item of frame1440.soilHues) {
    expect(item.h, item.name + ' stays on the ochre side below OKLab h=2.0').toBeLessThan(2.0);
  }

  await page.setViewportSize({ width: 1280, height: 720 });
  await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
  const ratio1280 = await page.evaluate(() => {
    const title = document.getElementById('cardTitle');
    return title.getBoundingClientRect().height / parseFloat(getComputedStyle(title).lineHeight);
  });
  expect(ratio1280).toBeLessThanOrEqual(1.45);
});

test('outer urban transect fills the three towns without breaking the triangle budget', async ({ page }) => {
  await ready(page);
  const fabric = await page.evaluate(() => {
    const seen = new Set();
    let fineHouses = 0, massingHouses = 0;
    for (const mesh of window.__testScene.children) {
      const authored = mesh.userData?.authoredMatrices;
      if (!mesh.isInstancedMesh || !authored || seen.has(authored)) continue;
      if (mesh.name.startsWith('City / ')) {
        seen.add(authored);
        fineHouses += authored.length / 16;
      } else if (mesh.name.startsWith('Massing / ')) {
        seen.add(authored);
        massingHouses += authored.length / 16;
      }
    }
    return { fineHouses, massingHouses, total: fineHouses + massingHouses };
  });
  expect(fabric.fineHouses).toBeGreaterThan(1200);
  expect(fabric.massingHouses).toBeGreaterThan(600);
  expect(fabric.total).toBeGreaterThan(1850);
});
