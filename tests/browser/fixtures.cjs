const { test: base, expect } = require('@playwright/test');
const test = base.extend({
  page: async ({ page }, use) => {
    // Instrument the real inline libraries when they publish their constructors.
    await page.addInitScript(() => {
      const replaceOnSet = (object, key, replace) => Object.defineProperty(object, key, {
        configurable: true,
        set(value) {
          Object.defineProperty(object, key, {
            configurable: true, enumerable: true, writable: true, value: replace(value)
          });
        }
      });
      replaceOnSet(window, 'THREE', three => {
        replaceOnSet(three, 'WebGLRenderer', OriginalRenderer => class extends OriginalRenderer {
          constructor(...args) {
            super(...args);
            const render = this.render;
            this.render = (scene, camera) => {
              if (camera.isPerspectiveCamera) {
                window.__testScene = scene; window.__testCamera = camera; window.__testRenderer = this;
              } else {
                const material = scene.children[0]?.material;
                if (material?.uniforms?.drawing && material.uniforms.depthMap) window.__testInkPrint = material;
              }
              return render.call(this, scene, camera);
            };
          }
        });
        replaceOnSet(three, 'OrbitControls', OriginalControls => class extends OriginalControls {
          constructor(...args) {
            super(...args);
            window.__testControls = this;
          }
        });
        return three;
      });
    });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
    await use(page);
    if (errors.length) await test.info().attach('browser-errors', { body: errors.join('\n'), contentType: 'text/plain' });
  }
});
// The city is built in the first frames; on a loaded machine that takes several seconds.
const STARTUP = { timeout: 20000 };
// Inject faults on the first navigation only, so the retry uses the original artifact.
async function beforeMap(page, install, arg) {
  await page.route('**/', async route => {
    const response = await route.fetch();
    const html = await response.text(), marker = '<script id="map-app">';
    if (!html.includes(marker)) throw new Error('Missing map application script');
    const body = html.replace(marker, () => `<script>(${install})(${JSON.stringify(arg)})</script>\n${marker}`);
    await route.fulfill({ response, body });
  }, { times: 1 });
}
async function ready(page) {
  await page.goto('/');
  await expect.poll(() => page.evaluate(() => window.__ready === true), STARTUP).toBe(true);
}
module.exports = { test, expect, ready, beforeMap, STARTUP };
