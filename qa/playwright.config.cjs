const { defineConfig, devices } = require('@playwright/test');
const path = require('node:path');

const runnerOrigin = 'http://127.0.0.1:4173';
const serveSource = process.env.QA_SERVE_SOURCE === '1';

module.exports = defineConfig({
  testDir: __dirname,
  outputDir: path.join(__dirname, 'test-results', 'attachments'),
  reporter: [
    ['list'],
    ['json', { outputFile: path.join(__dirname, 'test-results', 'report.json') }]
  ],
  workers: 1,
  retries: 0,
  timeout: 35_000,
  expect: { timeout: 8_000 },
  use: {
    baseURL: process.env.QA_APP_ORIGIN,
    locale: 'en-US',
    timezoneId: 'UTC',
    colorScheme: process.env.QA_THEME,
    serviceWorkers: 'block',
    screenshot: 'only-on-failure',
    trace: 'retain-on-failure',
    actionTimeout: 8_000
  },
  projects: [
    { name: 'webkit', use: { ...devices['iPhone 13'], colorScheme: process.env.QA_THEME } },
    { name: 'chromium', use: { ...devices['Desktop Chrome'], viewport: { width: 1440, height: 900 } } }
  ],
  webServer: {
    command: serveSource
      ? 'npm --prefix site run dev -- --host 127.0.0.1 --port 4173 --strictPort'
      : 'node qa/serve-dist.cjs',
    cwd: path.resolve(__dirname, '..'),
    url: runnerOrigin,
    timeout: 120_000,
    reuseExistingServer: false
  }
});
