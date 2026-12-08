const { test, expect } = require('@playwright/test');

const runnerOrigin = 'http://127.0.0.1:4173';
const origin = process.env.QA_APP_ORIGIN;
const serveSource = process.env.QA_SERVE_SOURCE === '1';
const target = process.env.QA_TARGET;
const fixedSource = target === 'isolated-source';
const theme = process.env.QA_THEME;
const email = 'preview@example.test';
const password = 'fixture-password-2026';
const session = { token: 'fixture-token', auth_data: 'fixture-auth' };
const commonConfig = {
  is_email_verify: 0, is_invite_force: 0, is_recaptcha: 0, email_whitelist_suffix: [],
  currency: 'USD', currency_symbol: '$'
};
const user = { email, plan_id: 101, balance: 0, commission_balance: 0 };
const plan = {
  id: 101, name: 'Fixture Ultra',
  content: [
    '<p id="fixture-plan-id" style="padding: 2px"><strong>Fixture feature</strong></p>',
    '<p><span class="fixture-route" style="background: linear-gradient(95deg, rgb(0, 98, 176), #8c245e); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font: 700 16px Georgia, serif; display: inline-block; padding: 7px">高速线路 · Premium routes</span></p>',
    '<p><span class="fixture-fallback" style="background-image: url(/fixture-assets/texture.png); background-clip: text; color: transparent; -webkit-text-fill-color: transparent; font-weight: 600; position: relative">备用线路 · Backup routes</span></p>',
    '<p>推荐</p>'
  ].join(''),
  transfer_enable: 100, month_price: 1000, quarter_price: 2500,
  half_year_price: null, year_price: null, two_year_price: null, three_year_price: null,
  onetime_price: null, reset_price: null, capacity_limit: null
};
const oneTimePlan = {
  ...plan, id: 102, name: 'Fixture One-time', month_price: null, quarter_price: null, onetime_price: 500
};
const notices = [{
  id: 201, title: 'Fixture announcement', content: '<p>Fixture announcement details</p>',
  created_at: 1788220800, updated_at: 1788220800, tags: []
}];

function installChatwootFixture() {
  window.chatwootSDK = {
    run() {
      const holder = document.createElement('div');
      holder.id = 'cw-bubble-holder';
      holder.className = 'woot--bubble-holder';
      holder.innerHTML = `
        <button type="button" class="woot-widget-bubble woot-elements--right woot-widget-bubble-color--lighter"
          aria-label="Open chat window" style="position:fixed;right:20px;bottom:20px;z-index:2147483000;border:0;border-radius:50%;background:#fcee0a">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="M12 3a9 9 0 0 0-9 9v7a2 2 0 0 0 2 2h7a9 9 0 0 0 0-18Z"/></svg>
        </button>
        <div class="woot-widget-holder" role="dialog" aria-label="Fixture chat" hidden
          style="position:fixed;right:20px;bottom:84px;z-index:2147483000">
          <button type="button">Close chat</button>
        </div>`;
      const [launcher, panel] = holder.children;
      launcher.addEventListener('click', () => { panel.hidden = false; });
      panel.firstElementChild.addEventListener('click', () => { panel.hidden = true; });
      document.body.appendChild(holder);
      window.$chatwoot = {
        toggleBubbleVisibility(visibility) { holder.hidden = visibility === 'hide'; },
        setUser() {},
        setCustomAttributes() {}
      };
    }
  };
}

async function useFixtures(page, layout = 'split', chatwoot = false) {
  const writes = [];
  const pageErrors = [];
  page.on('pageerror', error => pageErrors.push(error.message));
  await page.addInitScript(({ origin, theme, layout, chatwoot }) => {
    if (location.origin !== origin) return;
    if (!localStorage.getItem('theme')) localStorage.setItem('theme', theme);
    localStorage.setItem('language', 'en-US');
    // The browser uses an in-memory API fixture; the checked-out dist stays byte-identical.
    let fixtureConfig;
    Object.defineProperty(window, 'EZ_CONFIG', {
      configurable: true,
      get: () => fixtureConfig,
      set: (value) => {
        fixtureConfig = {
          ...value,
          API_MIDDLEWARE_ENABLED: false,
          API_BASE_URLS: [],
          API_CONFIG: {
            ...value.API_CONFIG, urlMode: 'static',
            staticBaseUrl: [origin + '/fixture-api'], showCheckBackend: false
          },
          PANEL_TYPE: 'Xiao-V2board',
          DASHBOARD_CONFIG: { ...value.DASHBOARD_CONFIG, showOnlineDevicesLimit: true },
          AUTH_LAYOUT_CONFIG: { ...value.AUTH_LAYOUT_CONFIG, layoutType: layout },
          AUTH_CONFIG: { ...value.AUTH_CONFIG, autoAgreeTerms: false, popup: { enabled: false } },
          ...(chatwoot && { CUSTOMER_SERVICE_CONFIG: {
            enabled: true, type: 'chatwoot', embedMode: 'embed',
            customHtml: `const BASE_URL = '${origin}/fixture-chatwoot'; const inbox = { websiteToken: 'fixture-chat' };`
          } })
        };
      }
    });
  }, { origin, theme, layout, chatwoot });

  await page.context().route('**/*', async route => {
    const request = route.request();
    const url = new URL(request.url());
    // The next step never sends login, registration, orders, or telemetry to network hosts.
    if (url.origin !== origin) {
      await route.fulfill({ status: 204 });
      return;
    }
    if (chatwoot && url.pathname === '/fixture-chatwoot/packs/js/sdk.js') {
      await route.fulfill({
        contentType: 'application/javascript',
        body: `(${installChatwootFixture.toString()})();`
      });
      return;
    }
    if (!url.pathname.startsWith('/fixture-api/')) {
      if (serveSource) {
        await route.continue();
      } else {
        // Resolve the designated preview origin entirely on the runner, even for navigations.
        const localUrl = new URL(runnerOrigin);
        localUrl.pathname = url.pathname;
        localUrl.search = url.search;
        try {
          const response = await route.fetch({ url: localUrl.href, maxRedirects: 0 });
          await route.fulfill({ response });
        } catch (error) {
          // A lazy asset can finish after Playwright has started closing the test context.
          if (!page.isClosed() && !/Test ended|Target page, context or browser has been closed/.test(error.message)) {
            throw error;
          }
        }
      }
      return;
    }

    const endpoint = url.pathname.slice('/fixture-api'.length);
    if (request.method() !== 'GET') writes.push(endpoint);
    let data;
    switch (endpoint) {
      case '/passport/auth/login':
      case '/passport/auth/register':
        data = session;
        break;
      case '/user/checkLogin':
        data = { is_login: true };
        break;
      case '/guest/comm/config':
      case '/user/comm/config':
        data = commonConfig;
        break;
      case '/user/info':
        data = user;
        break;
      case '/user/getSubscribe':
        data = { ...user, plan, u: 128, d: 256, transfer_enable: 107374182400, reset_day: 12, alive_ip: 1, device_limit: 8 };
        break;
      case '/user/getStat':
        data = [0, 0, 0];
        break;
      case '/user/stat/getTrafficLog':
        data = [
          { record_at: 1788220800, u: 100 * 1024 ** 2, d: 600 * 1024 ** 2 },
          { record_at: 1788307200, u: 150 * 1024 ** 2, d: 800 * 1024 ** 2 }
        ];
        break;
      case '/user/notice/fetch':
        data = notices;
        break;
      case '/user/plan/fetch':
        data = url.searchParams.has('id') ? plan : [plan, oneTimePlan];
        break;
      default:
        data = {};
    }
    await route.fulfill({ json: { data } });
  });
  return { writes, pageErrors };
}

async function reach(page, hash) {
  await page.goto('/#/' + hash, { waitUntil: 'domcontentloaded' });
  await expect(page.locator('#app')).not.toBeEmpty();
  const body = page.locator('body');
  if (theme === 'dark') await expect(body).toHaveClass(/\bdark-theme\b/);
  else await expect(body).not.toHaveClass(/\bdark-theme\b/);
}

async function saveScreenshot(page, testInfo, name) {
  await page.screenshot({ path: testInfo.outputPath(name + '.jpg'), quality: 55, animations: 'disabled' });
}

async function login(page) {
  await reach(page, 'login');
  await page.locator('#email').fill(email);
  const field = page.locator('#password');
  await field.fill(password);
  const toggle = page.locator('.password-toggle').first();
  await toggle.click();
  await expect(field).toHaveAttribute('type', 'text');
  await toggle.click();
  await expect(field).toHaveAttribute('type', 'password');
  await page.locator('.auth-form button[type="submit"]').click();
  await expect(page).toHaveURL(/#\/dashboard$/);
  await expect(page.locator('.subscription-card')).toContainText(plan.name);
}

test('login form submits into a real dashboard and the subscription card responds', async ({ page, isMobile }, testInfo) => {
  // The first source visit in WebKit also loads and initializes the chart module.
  test.setTimeout(60_000);
  const chatwoot = fixedSource || target === 'qa-before';
  const fixture = await useFixtures(page, 'split', chatwoot);
  await login(page);
  expect(fixture.writes).toContain('/passport/auth/login');
  if (isMobile) {
    const subscription = page.locator('.subscription-card .subscription-info');
    await expect(subscription).toHaveClass(/mobile-collapsed/);
    await subscription.locator('.info-item-main').click();
    await expect(subscription).not.toHaveClass(/mobile-collapsed/);
    await subscription.locator('.info-item-main').click();
    await expect(subscription).toHaveClass(/mobile-collapsed/);
  }
  await page.locator('.notice-nav .btn-notice').nth(1).click();
  const notice = page.locator('.notice-modal');
  await expect(notice).toContainText('Fixture announcement details');
  await saveScreenshot(page, testInfo, 'dashboard-notice');
  await notice.locator('.popup-close-btn').click();
  await expect(notice).toBeHidden();
  await saveScreenshot(page, testInfo, 'dashboard');
  if (chatwoot) {
    const bubble = page.getByRole('button', { name: 'Open chat window' });
    await expect(bubble).toBeVisible();
    await expect(bubble).toHaveCSS('position', 'fixed');
    if (fixedSource) {
      const tint = theme === 'dark' ? 'rgba(31, 47, 69, 0.52)' : 'rgba(223, 237, 252, 0.56)';
      await expect(bubble).toHaveCSS('background-color', tint);
      await expect(bubble).toHaveCSS('background-image', /^radial-gradient\(/);
      await expect(bubble).toHaveCSS('border-top-width', '1px');
      const { backdrop, iconColor } = await bubble.evaluate(button => {
        const style = getComputedStyle(button);
        return { backdrop: style.backdropFilter || style.webkitBackdropFilter, iconColor: style.color };
      });
      expect(backdrop).toContain('blur(14px)');
      await expect(bubble.locator('path')).toHaveCSS('fill', iconColor);
    } else {
      await expect(bubble).toHaveCSS('background-image', 'none');
    }
    const { width, height } = page.viewportSize();
    await page.screenshot({
      path: testInfo.outputPath('chatwoot-launcher.jpg'), quality: 80, animations: 'disabled',
      clip: { x: width - 276, y: height - 200, width: 276, height: 200 }
    });
    const panel = page.getByRole('dialog', { name: 'Fixture chat' });
    await bubble.click();
    await expect(panel).toBeVisible();
    await panel.getByRole('button', { name: 'Close chat' }).click();
    await expect(panel).toBeHidden();
  }
  if (!isMobile) {
    const card = page.locator('.subscription-card');
    await expect(card).toHaveAttribute('data-desktop-plan-tier', '6');
    const tiles = card.locator('.subscription-info > .info-item');
    await expect(tiles).toHaveCount(5);
    const device = tiles.filter({ hasText: '1 / 8' });
    await expect(device).toBeVisible();
    const layers = await device.evaluate(tile => {
      const card = tile.closest('.subscription-card');
      const artwork = getComputedStyle(card, '::before');
      const body = getComputedStyle(card.querySelector(':scope > .card-body'));
      const glass = getComputedStyle(tile);
      return {
        image: artwork.backgroundImage,
        artworkLayer: Number(artwork.zIndex),
        bodyLayer: Number(body.zIndex),
        backdrop: glass.backdropFilter || glass.webkitBackdropFilter
      };
    });
    expect(layers.image).toContain('tier-card-4-ultra.svg');
    expect(layers.bodyLayer).toBeGreaterThan(layers.artworkLayer);
    expect(layers.backdrop).toBe(fixedSource ? 'blur(6px)' : 'none');
    if (fixedSource) {
      const adjacent = card.locator('.subscription-info > .info-item-main');
      const expectedBackground = theme === 'dark'
        ? await adjacent.evaluate(tile => getComputedStyle(tile).backgroundColor)
        : 'rgba(242, 248, 255, 0.56)';
      await expect(device).toHaveCSS('background-color', expectedBackground);
    }
    const captureCard = name => card.screenshot({ path: testInfo.outputPath(name + '.jpg'), quality: 95, animations: 'disabled' });
    await captureCard('dashboard-device-glass');
    if (process.env.QA_SUBSCRIPTION_PROBE === '1' && theme === 'dark') {
      const layout = await card.evaluate(card => {
        const origin = card.getBoundingClientRect();
        return {
          background: getComputedStyle(card).backgroundColor,
          tiles: [...card.querySelectorAll('.subscription-info > .info-item')].map(tile => {
            const rect = tile.getBoundingClientRect();
            return { x: rect.x - origin.x, y: rect.y - origin.y, width: rect.width, height: rect.height,
              background: getComputedStyle(tile).backgroundColor };
          })
        };
      });
      console.log('EZ_SUBSCRIPTION_LAYOUT', JSON.stringify(layout));
      const noArt = await page.addStyleTag({ content: '.subscription-card[data-desktop-plan-tier]::before { visibility: hidden !important; }' });
      await captureCard('dashboard-no-silk');
      await noArt.evaluate(style => style.remove());
      const noFrost = await page.addStyleTag({ content: '.subscription-device-limit { -webkit-backdrop-filter: none !important; backdrop-filter: none !important; }' });
      await captureCard('dashboard-no-device-frost');
      await noFrost.evaluate(style => style.remove());
    }
  }
  const chart = page.locator('.traffic-chart');
  await expect(chart.locator('canvas').first()).toBeVisible();
  await chart.scrollIntoViewIfNeeded();
  await saveScreenshot(page, testInfo, 'dashboard-chart');
  expect(fixture.pageErrors).toEqual([]);
});

for (const layout of ['split', 'center']) {
  test('register validates mismatched passwords and keeps the submit control reachable (' + layout + ')', async ({ page }, testInfo) => {
    const fixture = await useFixtures(page, layout);
    await reach(page, 'login');
    await expect(page.locator('.auth-form')).toBeVisible();
    await saveScreenshot(page, testInfo, 'login');
    await page.locator('a[href="#/register"]').first().click();
    await expect(page).toHaveURL(/#\/register$/);
    const form = page.locator('form.auth-form:has(#confirmPassword)');
    await expect(form).toBeVisible();
    await form.locator('#email').fill(email);
    await form.locator('#password').fill(password);
    await form.locator('#confirmPassword').fill(password + '-different');
    const submit = form.locator('button[type="submit"]');
    await expect(submit).toBeDisabled();
    const agreement = form.locator('.agreement-checkbox').getByRole('checkbox');
    await agreement.check();
    await expect(agreement).toBeChecked();
    await expect(submit).toBeEnabled();
    await expect(form.locator('#password')).toHaveValue(password);
    await expect(form.locator('#confirmPassword')).toHaveValue(password + '-different');
    const invalidControls = await form.locator('input:invalid').evaluateAll(inputs =>
      inputs.map(input => ({ id: input.id, reason: input.validationMessage })));
    expect(invalidControls).toEqual([]);
    await submit.click();
    await expect(page).toHaveURL(/#\/register$/);
    expect(fixture.writes).not.toContain('/passport/auth/register');
    await expect(form.getByText('Passwords do not match', { exact: true })).toBeVisible();
    await expect(submit).toBeInViewport();
    await saveScreenshot(page, testInfo, 'register-bottom');
    await form.locator('#confirmPassword').fill(password);
    await submit.click();
    await expect(page).toHaveURL(/#\/dashboard$/);
    await expect(page.locator('.subscription-card')).toContainText(plan.name);
    await expect(page.locator('.traffic-chart canvas').first()).toBeAttached({ timeout: 15_000 });
    expect(fixture.writes.filter(path => path === '/passport/auth/register')).toHaveLength(1);
    expect(fixture.pageErrors).toEqual([]);
  });
}

test('bottom navigation leads to shop, filter changes cards, purchase opens order confirmation', async ({ page }, testInfo) => {
  const fixture = await useFixtures(page);
  await login(page);
  await page.locator('.slide-tabs-nav a[href="#/shop"]').click();
  await expect(page).toHaveURL(/#\/shop$/);
  const shopNotice = page.locator('dialog.shop-popup-layer[open]');
  await expect(shopNotice).toBeVisible();
  await saveScreenshot(page, testInfo, 'shop-notice');
  await shopNotice.locator('.popup-action-btn').click();
  await expect(shopNotice).toBeHidden();
  const cards = page.locator('.plans-wrapper .plan-card');
  await expect(cards).toHaveCount(2);
  await page.locator('.filter-toggle-wrapper .filter-option').nth(1).click();
  await expect(cards).toHaveCount(1);
  await expect(cards.first()).toContainText('Fixture feature');
  await saveScreenshot(page, testInfo, 'shop');
  await cards.first().locator('.btn-purchase').click();
  await expect(page).toHaveURL(/#\/order-confirm\?[^#]*\bid=101\b/);
  await expect(page.locator('.order-confirm-container')).toContainText(plan.name);
  await saveScreenshot(page, testInfo, 'order-confirm');
  expect(fixture.writes).not.toContain('/user/order/save');
  expect(fixture.pageErrors).toEqual([]);
});

async function checkPlanTypography(details) {
  await expect(details.locator('strong')).toHaveText('Fixture feature');
  const gradient = details.locator('.fixture-route');
  await expect(gradient).toBeVisible();

  if (target === 'qa-before') {
    await expect(gradient).toHaveCSS('background-image', 'none');
    await expect(gradient).not.toHaveAttribute('style', /.+/);
  } else {
    await expect(gradient).toHaveCSS('background-image', /^linear-gradient\(/);
    const computedClip = await gradient.evaluate(element => {
      const style = getComputedStyle(element);
      return [style.getPropertyValue('background-clip'), style.getPropertyValue('-webkit-background-clip')];
    });
    expect(computedClip).toContain('text');
    await expect(gradient).toHaveCSS('-webkit-text-fill-color', /^(?:transparent|rgba\(0, 0, 0, 0\))$/);
    await expect(gradient).toHaveCSS('font-family', /Georgia/);
    await expect(gradient).toHaveCSS('font-size', '16px');
    await expect(gradient).toHaveCSS('font-weight', '700');
  }

  if (serveSource) await expect(details.locator('#fixture-plan-id')).toHaveCount(0);
  if (fixedSource) {
    await expect(gradient).not.toHaveAttribute('style', /padding/);
    const fallback = details.locator('.fixture-fallback');
    await expect(fallback).toHaveCSS('background-image', 'none');
    await expect(fallback).toHaveCSS('font-weight', '600');
    await expect(fallback).not.toHaveAttribute('style', /position|background-clip|text-fill-color|transparent/);
  }
}

test('compares plan gradients and typography in both shop and order confirmation', async ({ page }, testInfo) => {
  test.skip(target === 'production-baseline', 'The pre-fix source and prior DEMO serve as the typography comparisons.');
  await useFixtures(page);
  await login(page);
  await page.locator('.slide-tabs-nav a[href="#/shop"]').click();
  const shopNotice = page.locator('dialog.shop-popup-layer[open]');
  await expect(shopNotice).toBeVisible();
  await shopNotice.locator('.popup-action-btn').click();
  await expect(shopNotice).toBeHidden();
  const card = page.locator('.plans-wrapper .plan-card').first();
  const details = card.locator('.html-content');
  await checkPlanTypography(details);
  await expect(card.locator('.shop-recommend-pill')).toHaveText('推荐');
  await saveScreenshot(details, testInfo, 'shop-plan-typography');
  await card.locator('.btn-purchase').click();
  const orderDetails = page.locator('.order-confirm-container .html-content');
  await checkPlanTypography(orderDetails);
  await saveScreenshot(orderDetails, testInfo, 'order-plan-typography');
});

test('snow pauses and resumes when reduced motion changes mid-session', async ({ page }) => {
  test.skip(!serveSource, 'The immutable reference builds predate the motion fix.');
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await useFixtures(page);
  await login(page);
  const snow = page.locator('.winter-snow-origin');
  await expect(snow).toHaveClass(/is-active/);
  await expect(snow).not.toHaveClass(/is-paused/);
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await expect(snow).toHaveClass(/is-paused/);
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await expect(snow).not.toHaveClass(/is-paused/);
});
