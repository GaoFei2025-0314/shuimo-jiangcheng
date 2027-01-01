const { test, expect, ready, STARTUP } = require('./fixtures.cjs');
const { measure } = require('./art-metrics.cjs');

const angle = page => page.evaluate(() => window.__testControls.getAzimuthalAngle());
const zoom = page => page.evaluate(() => window.__testControls.object.zoom);

async function expectGallery(page, key, title) {
  await expect(page).toHaveURL(new RegExp('\\?gallery#' + key + '$'));
  await expect.poll(() => page.evaluate(() => window.__ready), STARTUP).toBe(true);
  await expect(page.locator('#gallery-title')).toContainText(title);
  await expect(page.locator('#stage canvas')).toBeVisible();
  await expect(page.locator('#dock')).toBeHidden();
}

test('the map and atlas open their selected model and the lakeside pavilion returns to its map view', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await ready(page);
  await page.locator('#b-qc').click();
  await page.locator('#gallery-open').click();
  await expectGallery(page, 'qc', '晴川阁');
  await expect(page.locator('#gallery-title')).toContainText('铁门关');
  await page.locator('#gallery-back').click();
  await expect(page.locator('#cardTitle')).toHaveText('晴川阁', STARTUP);
  await page.locator('#atlas-open').click();
  await page.locator('#atlas-site').selectOption('lake');
  await page.locator('#atlas-gallery').click();
  await expectGallery(page, 'lake', '行吟阁');
  await page.locator('#gallery-back').click();
  await expect(page).toHaveURL(/#view=xingyin$/);
  await expect(page.locator('#cardTitle')).toContainText('行吟阁', STARTUP);
});

test('a courtyard detail opens its own model and links to the same map location', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await ready(page);
  await page.locator('#atlas-open').click();
  await page.locator('#atlas-site').selectOption('tower');
  await page.locator('#atlas-craft').click();
  await page.locator('#atlas-craft').click();
  await expect(page.locator('#atlas-plate')).toHaveAttribute('alt', /塔座与覆莲/);
  await page.locator('#atlas-gallery').click();
  await expectGallery(page, 'park_stupa', '胜像宝塔');
  await expect(page.locator('#gallery-back')).toHaveAttribute('href', /#view=tower$/);
  await page.locator('#study-open').click();
  await page.locator('#study-views [data-view="park_stupa-lotus"]').click();
  await expect(page.locator('#study-plate')).toHaveAttribute('alt', /塔座与覆莲/);
});

test('a ridge plate opens its own gallery model and returns to that gateway on the hill', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await ready(page);
  await page.locator('#atlas-open').click();
  await page.locator('#atlas-site').selectOption('baiyun');
  for (let i = 0; i < 4; i++) await page.locator('#atlas-craft').click();
  await expect(page.locator('#atlas-plate')).toHaveAttribute('alt', /春坊/);
  await page.locator('#atlas-gallery').click();
  await expectGallery(page, 'park_spring', '春坊');
  await expect(page.locator('#gallery-back')).toHaveAttribute('href', /#view=park_spring$/);
  await page.locator('#gallery-back').click();
  await expect(page).toHaveURL(/#view=park_spring$/);
  await expect(page.locator('#cardTitle')).toContainText('春坊', STARTUP);
  await page.locator('#atlas-open').click();
  await expect(page.locator('#atlas-site')).toHaveValue('baiyun');
  await expect(page.locator('#atlas-plate')).toHaveAttribute('alt', /春坊/);
});

test('the First Bridge gallery switches between the full span, a pier and the Wuchang gate', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?gallery#bridge');
  await expectGallery(page, 'bridge', '武汉长江大桥');
  const shots = page.locator('#bridge-views');
  for (const [width, height] of [[1440, 900], [390, 844], [568, 320]]) {
    await page.setViewportSize({ width, height });
    for (const name of ['钢桁梁', '桥头堡', '全桥']) {
      const button = shots.getByRole('button', { name });
      await button.click();
      await expect(button).toHaveAttribute('aria-pressed', 'true');
      await expect(shots.locator('[aria-pressed="true"]')).toHaveCount(1);
      if (name === '全桥') expect(await zoom(page)).toBe(1);
      else expect(await zoom(page)).toBeGreaterThan(6);
    }
  }
  await shots.getByRole('button', { name: '桥头堡' }).click();
  await page.locator('#gallery-reset').click();
  await expect(shots.getByRole('button', { name: '全桥' })).toHaveAttribute('aria-pressed', 'true');
  expect(await zoom(page)).toBe(1);
  await page.locator('#gallery-next').click();
  await expect(shots).toBeHidden();
  expect(await page.evaluate(() => window.__testControls.maxZoom)).toBe(6);
});

test('tower photographs leave room for the model in portrait and landscape', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?gallery#tower');
  await expectGallery(page, 'tower', '黄鹤楼');
  await page.locator('#study-open').click();
  const dialog = page.locator('#gallery-study');
  await expect(dialog.locator('#study-views button')).toHaveCount(14);
  for (const viewport of [{ width: 320, height: 568 }, { width: 640, height: 320 }]) {
    await page.setViewportSize(viewport);
    for (const label of ['黄鹤归来', '龟蛇底座']) {
      await dialog.getByRole('button', { name: label, exact: true }).click();
      const image = dialog.locator('#study-plate');
      await expect(image).toHaveAttribute('alt', '黄鹤楼 · ' + label);
      await image.evaluate(image => image.decode());
      expect((await image.boundingBox()).height).toBeGreaterThan(220);
    }
    expect(await dialog.evaluate(el => el.scrollWidth <= el.clientWidth && el.scrollHeight <= el.clientHeight)).toBe(true);
  }
});

test('the last of the twenty-one ridge views remains accessible on compact screens', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?gallery#baiyun');
  await expectGallery(page, 'baiyun', '白云阁');
  await page.locator('#study-open').click();
  const dialog = page.locator('#gallery-study');
  await expect(dialog.locator('#study-views button')).toHaveCount(21);
  for (const viewport of [{ width: 320, height: 568 }, { width: 640, height: 320 }]) {
    await page.setViewportSize(viewport);
    const last = dialog.locator('[data-view="park_yuefei-relief"]');
    await last.click();
    await expect(last).toBeInViewport();
    const image = dialog.locator('#study-plate');
    await image.evaluate(image => image.decode());
    await expect(image).toHaveAttribute('alt', '白云阁 · 青石浮雕');
    expect((await image.boundingBox()).height).toBeGreaterThan(220);
    expect(await dialog.evaluate(el => el.scrollWidth <= el.clientWidth && el.scrollHeight <= el.clientHeight)).toBe(true);
  }
});

test('the narrow gallery renders a fallback tower, respects reduced motion and cycles through all 124 models', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?gallery#unknown');
  await expect.poll(() => page.evaluate(() => window.__ready), STARTUP).toBe(true);
  await expect(page.locator('#gallery-title')).toContainText('黄鹤楼', STARTUP);
  await expect(page.locator('#gallery-spin')).toHaveAttribute('aria-pressed', 'false');
  const initial = await angle(page);
  const art = await measure(page, await page.screenshot({ animations: 'disabled' }), {
    region: [.2, .32, .8, .65], exclude: [], focus: [.5, .5, .18]
  });
  expect(art.focusDetail, 'tower edges visible in the centre of the stage').toBeGreaterThan(.001);
  expect(await angle(page)).toBeCloseTo(initial, 5);

  await page.locator('#gallery-grid').click();
  await expect(page.locator('#gallery-index')).toBeVisible();
  const options = page.locator('#gallery-list button[data-key]');
  await expect(options).toHaveCount(124);
  const keys = await options.evaluateAll(buttons => buttons.map(b => b.dataset.key));
  await page.locator('#gallery-list button[data-key="bridge"]').click();
  await expect(page.locator('#gallery-index')).toBeHidden();
  await expectGallery(page, 'bridge', '长江大桥');
  const visited = new Set();
  for (let i = 0; i < keys.length; i++) {
    const previous = page.url();
    visited.add(new URL(previous).hash.slice(1));
    await page.locator('#gallery-next').click();
    await expect(page).not.toHaveURL(previous);
  }
  expect(visited.size).toBe(124);
  expect([...visited].sort()).toEqual(keys.sort());
  await expectGallery(page, 'bridge', '长江大桥');
  await page.locator('#gallery-prev').click();
  await expect(page).not.toHaveURL(/#bridge$/);
  await expect(page.locator('#stage canvas')).toHaveCount(1);
  await expect(page.locator('#gallery-spin')).toHaveAttribute('aria-pressed', 'false');
});

test('the campus collection keeps its own sequence and links to the same map location', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?gallery&campus#scuec');
  await expect.poll(() => page.evaluate(() => window.__ready), STARTUP).toBe(true);
  await expect(page.locator('#gallery-title')).toContainText('双子塔');
  await expect(page.locator('#gallery-total')).toHaveText('30');
  await page.locator('#study-open').click();
  const shots = page.locator('#study-views button');
  await expect(shots).toHaveCount(5);
  expect(await shots.evaluateAll(buttons => {
    const boxes = buttons.map(b => b.getBoundingClientRect());
    return boxes.slice(1).every((b, i) => b.top >= boxes[i].bottom || b.left - boxes[i].right >= 12);
  })).toBe(true);
  await shots.last().click();
  await expect(page.locator('#study-plate')).toHaveAttribute('alt', /西侧立面与连桥/);
  await page.locator('#study-close').click();
  await page.locator('#gallery-grid').click();
  await expect(page.locator('#gallery-regions [aria-pressed=true]')).toHaveText('高校');
  await page.setViewportSize({ width: 320, height: 568 });
  const tabs = page.locator('#gallery-regions button, #gallery-close');
  await expect(tabs).toHaveCount(8);
  expect(await tabs.evaluateAll(buttons => buttons.every(button => {
    const r = button.getBoundingClientRect();
    const centre = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    return r.width >= 44 && r.height >= 44 && button.contains(centre);
  }))).toBe(true);
  await page.setViewportSize({ width: 390, height: 844 });
  const list = page.locator('#gallery-list button[data-key]:visible');
  await expect(list).toHaveCount(30);
  const keys = await list.evaluateAll(rows => rows.map(row => row.dataset.key));
  await list.last().click();
  await expect(page).toHaveURL(new RegExp('campus#' + keys.at(-1) + '$'));
  await page.locator('#gallery-next').click();
  await expect(page.locator('#gallery-count')).toHaveText('01');
  await expect(page).toHaveURL(new RegExp('campus#' + keys[0] + '$'));
  await page.locator('#gallery-grid').click();
  await page.locator('#gallery-list [data-key=wbu]').click();
  await expect(page.locator('#gallery-back')).toHaveAttribute('href', /\/#view=wbu$/);
  await page.locator('#gallery-grid').click();
  await page.locator('#gallery-regions').getByText('汉阳', { exact: true }).click();
  await page.locator('#gallery-list [data-key=wbu]').click();
  await expectGallery(page, 'wbu', '武汉商学院');
  await expect(page.locator('#gallery-total')).toHaveText('124');
  await page.goto('/#view=wbu');
  await expect.poll(() => page.evaluate(() => window.__ready), STARTUP).toBe(true);
  await expect(page.locator('#atlas-site optgroup[label="高校建筑"] option')).toHaveCount(30);
  await page.locator('#atlas-open').click();
  await page.locator('#atlas-gallery').click();
  await expect(page).toHaveURL(/\?gallery&campus#wbu$/);
  await expect(page.locator('#gallery-total')).toHaveText('30');
});

test('drag interrupts the idle orbit, which resumes after a rest, and reset restores wheel zoom', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await page.goto('/?gallery#tower');
  await expectGallery(page, 'tower', '黄鹤楼');
  const spin = page.locator('#gallery-spin');
  await expect(spin).toHaveAttribute('aria-pressed', 'true');
  const initial = await angle(page), initialZoom = await zoom(page);
  await expect.poll(async () => Math.abs(await angle(page) - initial)).toBeGreaterThan(.015);
  const canvas = await page.locator('#stage canvas').boundingBox();
  const x = canvas.x + canvas.width / 2, y = canvas.y + canvas.height / 2;
  await page.mouse.move(x, y);
  await page.mouse.down();
  const before = await angle(page);
  await page.mouse.move(x + 150, y + 30, { steps: 6 });
  await expect.poll(async () => Math.abs(await angle(page) - before)).toBeGreaterThan(.1);
  // A wheel event ends its own gesture while the pointer is still held down.
  await page.mouse.wheel(0, -160);
  await expect.poll(() => zoom(page)).toBeGreaterThan(initialZoom);
  const resting = await angle(page);
  await page.waitForTimeout(3500);
  expect(await angle(page)).toBeCloseTo(resting, 5);
  await page.mouse.up();
  await page.waitForTimeout(500);
  expect(await angle(page)).toBeCloseTo(resting, 5);
  await expect.poll(async () => Math.abs(await angle(page) - resting)).toBeGreaterThan(.015);
  await spin.click();
  await expect(spin).toHaveAttribute('aria-pressed', 'false');
  await page.locator('#gallery-reset').click();
  await expect.poll(() => zoom(page)).toBeCloseTo(initialZoom, 5);
});

test('new sites can be filtered, inspected up close and found again on the map', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/?gallery#gude');
  await expectGallery(page, 'gude', '古德寺');
  await page.locator('#gallery-grid').click();
  await page.locator('#gallery-regions').getByRole('button', { name: '桥梁' }).click();
  const options = page.locator('#gallery-list button:visible');
  await expect(options).toHaveCount(13);
  await page.locator('#gallery-list [data-key="erqi"]').click();
  await expectGallery(page, 'erqi', '二七长江大桥');
  await page.locator('#bridge-views [data-shot="pier"]').click();
  expect(await zoom(page)).toBeGreaterThan(1);
  await page.locator('#study-open').click();
  const print = page.locator('#study-plate');
  await expect(print).toHaveAttribute('alt', /全貌/);
  await page.keyboard.press('ArrowRight');
  await expect(print).not.toHaveAttribute('alt', /全貌/);
  await print.evaluate(img => img.decode());
  await page.keyboard.press('Escape');
  await page.locator('#gallery-back').click();
  await expect(page).toHaveURL(/#view=erqi$/);
  await expect.poll(() => page.evaluate(() => window.__ready), STARTUP).toBe(true);
  await expect(page.locator('#cardTitle')).toHaveText('二七长江大桥');
  await page.locator('#gallery-open').click();
  await expectGallery(page, 'erqi', '二七长江大桥');
});

test('only the latest request can mount a gallery model', async ({ page }) => {
  await page.goto('/?gallery#gude');
  await expectGallery(page, 'gude', '古德寺');
  await page.evaluate(() => {
    const next = document.querySelector('#gallery-next');
    for (let i = 0; i < 4; i++) next.click();
  });
  await expectGallery(page, 'yokohama', '横滨正金银行');
  await expect(page.locator('#stage')).toHaveAttribute('aria-busy', 'false');
  await expect(page.locator('#gallery-back')).toHaveAttribute('href', /#view=yokohama$/);
});
