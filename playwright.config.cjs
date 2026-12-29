const { defineConfig } = require('@playwright/test');
module.exports = defineConfig({
  testDir: './tests/browser',
  outputDir: 'output/playwright/results',
  timeout: 60000,
  expect: { timeout: 7000 },
  // Two workers cut the full run to about 21 minutes with all 314 cases passing. More workers
  // are untested; the paint-timing and WebGL assertions are sensitive to a loaded machine.
  workers: 2,
  reporter: [['list'], ['html', { outputFolder: 'output/playwright/report', open: 'never' }]],
  use: { baseURL: 'http://127.0.0.1:8765', viewport: { width: 1440, height: 900 }, screenshot: 'only-on-failure', trace: 'retain-on-failure' },
  projects: [
    // On macOS, SwiftShader can block the first WebGL readback past the startup deadline.
    { name: 'chromium', use: { browserName: 'chromium', launchOptions: { args: process.platform === 'darwin' ? ['--enable-gpu'] : [] } } },
    { name: 'webkit', use: { browserName: 'webkit' } }
  ],
  webServer: { command: 'npm run build && node tests/server.cjs', url: 'http://127.0.0.1:8765', reuseExistingServer: false }
});
