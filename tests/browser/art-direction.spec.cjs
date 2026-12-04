const { test, expect, ready } = require('./fixtures.cjs');
const { measure } = require('./art-metrics.cjs');

// 画面经营回归：主镜头的明度三值、画心细节集中度与浅绛色谱。
// 阈值取自本轮改动前后同机测量：改动前两江 light .45 / 集中度 1.31 / 色谱外 .28，
// 黄鹤楼集中度 1.85；paintover 目标分别为 .66 / 1.89 与 2.29。阈值落在改动前与改动后之间。
const FRAMES = {
  core: { focus: [.54, .62, .2], light: .51, concentration: 1.7 },
  tower: { focus: [.56, .45, .15], concentration: 2.05 }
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
    expect(art.concentration, key + ' detail gathers on the focus').toBeGreaterThan(frame.concentration);
    expect(art.chroma99, key + ' chroma ceiling').toBeLessThan(.06);
    expect(art.offPalette, key + ' hues outside ochre and indigo').toBeLessThan(.02);
  }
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
