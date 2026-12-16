import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import assert from 'node:assert/strict';

const distDir = path.resolve('dist');
const mime = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
  '.woff2': 'font/woff2',
  '.ico': 'image/x-icon',
};

function collectFiles(dir, out = []) {
  for (const ent of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, ent.name);
    if (ent.isDirectory()) collectFiles(p, out);
    else out.push(p);
  }
  return out;
}

function fetchLocal(port, reqPath) {
  return new Promise((resolve, reject) => {
    http.get({ hostname: '127.0.0.1', port, path: reqPath }, (res) => {
      const chunks = [];
      res.on('data', (c) => chunks.push(c));
      res.on('end', () => resolve({ status: res.statusCode, body: Buffer.concat(chunks).toString('utf8') }));
    }).on('error', reject);
  });
}

const smokeLines = [];
for (let round = 1; round <= 3; round++) {
  const server = http.createServer((req, res) => {
    const clean = (req.url || '/').split('?')[0];
    const rel = clean === '/' ? 'index.html' : clean.replace(/^\/+/, '');
    const target = path.resolve(distDir, rel);
    if (!target.startsWith(distDir) || !fs.existsSync(target) || fs.statSync(target).isDirectory()) {
      res.writeHead(404);
      res.end('Not found');
      return;
    }
    const ext = path.extname(target).toLowerCase();
    res.writeHead(200, { 'Content-Type': mime[ext] || 'application/octet-stream' });
    fs.createReadStream(target).pipe(res);
  });

  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  try {
    const port = server.address().port;

    // Check 1: GET / -> HTTP 200, viewport-fit=cover, id="app"
    const rootRes = await fetchLocal(port, '/');
    assert.equal(rootRes.status, 200, 'GET / status != 200');
    assert.ok(rootRes.body.includes('viewport-fit=cover'), 'Missing viewport-fit=cover');
    assert.ok(rootRes.body.includes('id="app"'), 'Missing id="app"');

    // Check 2: All ./static/... JS/CSS references in index.html return HTTP 200
    const refs = [...new Set(rootRes.body.match(/\.\/static\/[^"'\s>]+/g) || [])];
    assert.ok(refs.length >= 2, `Expected static refs in index.html, got ${refs.length}`);
    for (const ref of refs) {
      const r = await fetchLocal(port, '/' + ref.replace(/^\.\//, ''));
      assert.equal(r.status, 200, `Asset ${ref} returned ${r.status}`);
      assert.ok(r.body.length > 0, `Asset ${ref} empty`);
    }

    // Check 3 & 4: Minified CSS checks for Twin-V Loader + light/dark + reduced motion
    const allFiles = collectFiles(distDir);
    const cssFiles = allFiles.filter((f) => f.endsWith('.css'));
    const allCss = cssFiles.map((f) => fs.readFileSync(f, 'utf8')).join('\n');
    assert.ok(allCss.includes('.wx-twin-loader'), 'CSS missing .wx-twin-loader');
    assert.ok(allCss.includes('.dark-theme .wx-twin-loader'), 'CSS missing .dark-theme .wx-twin-loader');
    assert.ok(allCss.includes('#3f6fa6'), 'CSS missing light fill #3f6fa6');
    assert.ok(/#fff(?:fff)?/i.test(allCss), 'CSS missing dark fill #fff/#ffffff');
    assert.ok(allCss.includes('wxLeftClap') && allCss.includes('wxRightClap'), 'CSS missing twin-V keyframes');
    assert.ok(allCss.includes('prefers-reduced-motion'), 'CSS missing prefers-reduced-motion');

    // Check 5: Built JS contains intact Twin-V SVG paths
    const jsFiles = allFiles.filter((f) => f.endsWith('.js'));
    const allJs = jsFiles.map((f) => fs.readFileSync(f, 'utf8')).join('\n');
    assert.ok(allJs.includes('M 83.80 171.20'), 'JS missing LEFT_V_PATH');
    assert.ok(allJs.includes('M 176.20 171.20'), 'JS missing RIGHT_V_PATH');

    // Check 6: landing01.html returns 200 without cloudflareinsights beacon
    const landRes = await fetchLocal(port, '/landing01.html');
    assert.equal(landRes.status, 200, 'GET /landing01.html status != 200');
    assert.ok(!landRes.body.includes('cloudflareinsights.com/beacon'), 'cloudflareinsights beacon found');

    // Check 7: No .env or credential-bearing password.php/pass.php leaked in dist/ (only 0-secret redirect stubs allowed at exact legacy paths)
    const allowedRedirectStubs = new Set(['theme/Wxqq123/password.php', 'Wxqq123/pass.php']);
    for (const f of allFiles) {
      const bn = path.basename(f);
      const relPosix = path.relative(distDir, f).split(path.sep).join('/');
      assert.ok(!/^\.env(?:\..*)?$/i.test(bn), `Forbidden env file in dist: ${relPosix}`);
      if (/^(?:password|pass)\.php$/i.test(bn)) {
        assert.ok(allowedRedirectStubs.has(relPosix), `Forbidden PHP file path in dist: ${relPosix}`);
        const stubTxt = fs.readFileSync(f, 'utf8');
        assert.ok(Buffer.byteLength(stubTxt, 'utf8') <= 256, `Redirect stub too large (${relPosix})`);
        assert.ok(stubTxt.includes("window.location.replace('/#/ios-account')"), `Redirect stub missing /#/ios-account target (${relPosix})`);
        assert.ok(!/(?:<\?php|REAL_PASSWORD|@|API_MIDDLEWARE_KEY)/i.test(stubTxt), `Redirect stub contains forbidden token (${relPosix})`);
        const stubHttp = await fetchLocal(port, '/' + relPosix);
        assert.equal(stubHttp.status, 200, `GET /${relPosix} status != 200`);
      }
    }

    // Check 8: Payment QR modal & sibling backdrop regression guards
    const payJsFiles = jsFiles.filter((f) => path.basename(f).startsWith('Payment.'));
    assert.ok(payJsFiles.length >= 1, 'Missing Payment.*.js chunk');
    for (const pf of payJsFiles) {
      const ptxt = fs.readFileSync(pf, 'utf8');
      assert.ok(!ptxt.includes('modal-backdrop'), `${path.basename(pf)} still contains modal-backdrop`);
    }
    assert.ok(allCss.includes('payment-modal-frame'), 'CSS missing payment-modal-frame');
    assert.ok(allCss.includes('qrcode-container'), 'CSS missing qrcode-container');
    const badZRules = allCss.match(/[^{}]+\{[^{}]*z-index\s*:\s*var\(--hark-z-modal\)\s*!important[^{}]*\}/g) || [];
    for (const rule of badZRules) {
      const sel = rule.split('{')[0];
      assert.ok(!/\.(?:modal-backdrop|modal-overlay|captcha-modal-overlay)\b/.test(sel), `Sibling backdrop in --hark-z-modal rule: ${sel.slice(0, 120)}`);
    }

    // Check 9: Same-origin encrypted middleware regression guard (mainland direct login lifeline)
    const cfgJsFiles = jsFiles.filter((f) => path.basename(f).startsWith('config.'));
    assert.ok(cfgJsFiles.length >= 1, 'Missing config.*.js chunk');
    for (const cf of cfgJsFiles) {
      const ctxt = fs.readFileSync(cf, 'utf8');
      assert.ok(/API_MIDDLEWARE_ENABLED\s*:\s*(?:!0|true)\b/.test(ctxt), `${path.basename(cf)} has API_MIDDLEWARE_ENABLED disabled`);
      assert.ok(/API_MIDDLEWARE_URL\s*:\s*["']https:\/\/v1\.wonderx\.link["']/.test(ctxt), `${path.basename(cf)} missing API_MIDDLEWARE_URL="https://v1.wonderx.link"`);
      assert.ok(/API_MIDDLEWARE_PATH\s*:\s*["']\/ez\/ez["']/.test(ctxt), `${path.basename(cf)} missing API_MIDDLEWARE_PATH="/ez/ez"`);
      assert.ok(!ctxt.includes('g27y.wonderx.link'), `${path.basename(cf)} contains forbidden bare-IP host g27y.wonderx.link`);
    }

    // Check 10: Favicon / iOS apple-touch icons + hark-spacing-unify regression guard
    assert.ok(rootRes.body.includes('favicon.ico?v=20261125'), 'index.html missing favicon.ico?v=20261125');
    assert.ok(rootRes.body.includes('apple-touch-icon-20261125.png'), 'index.html missing apple-touch-icon-20261125.png');
    assert.ok(landRes.body.includes('favicon.ico?v=20261125'), 'landing01.html missing favicon.ico?v=20261125');
    assert.ok(landRes.body.includes('apple-touch-icon-20261125.png'), 'landing01.html missing apple-touch-icon-20261125.png');
    for (const iconPath of ['/favicon.ico', '/favicon-32x32.png', '/apple-touch-icon.png', '/images/apple-touch-icon-20261125.png']) {
      const icRes = await fetchLocal(port, iconPath);
      assert.equal(icRes.status, 200, `GET ${iconPath} status != 200`);
    }
    assert.ok(allCss.includes('filter-toggle-container'), 'CSS missing hark-spacing-unify (.filter-toggle-container)');
    assert.ok(allCss.includes('doc-detail-container'), 'CSS missing hark-spacing-unify (.doc-detail-container)');
    assert.ok(allCss.includes('invite-cards-container'), 'CSS missing hark-spacing-unify (.invite-cards-container)');

    // Check 11: Block Vue 3 scoped :global() & bare dark-theme global leaks in both src/ and compiled CSS
    const srcFiles = collectFiles(path.resolve('src')).filter((f) => /\.(?:vue|scss|css)$/i.test(f));
    for (const sf of srcFiles) {
      const stxt = fs.readFileSync(sf, 'utf8');
      assert.ok(!/:global\s*\(/.test(stxt), `Source contains forbidden :global() selector: ${path.relative(process.cwd(), sf)}`);
    }
    for (const cf of cssFiles) {
      const cname = path.basename(cf);
      const ctxt = fs.readFileSync(cf, 'utf8');
      assert.ok(!/(?:^|\})html\.dark-theme,body\.dark-theme\{/.test(ctxt), `${cname} leaked bare html.dark-theme,body.dark-theme global rule`);
      assert.ok(!/(?:^|\})\.dark-theme\{background-color:var\(--hk-sheet/.test(ctxt), `${cname} leaked bare .dark-theme background rule`);
      if (!/^(?:appInit|MainBoard)\./.test(cname)) {
        const bareRules = (ctxt.match(/(?:^|\})(?:[^{}]*,)?(?:html|body)?\.dark-theme(?:,[^{}]*)?\{[^}]*\}/g) || [])
          .filter((r) => !r.includes('--primary-text-color: rgba(255, 255, 255, .92)'));
        assert.equal(bareRules.length, 0, `${cname} leaked bare dark-theme rule(s): ${bareRules.slice(0, 2).join(' | ').slice(0, 160)}`);
      }
    }

    const line = `[SMOKE PASS] round=${round} checks=11 assets=${refs.length}`;
    console.log(line);
    smokeLines.push(line);
  } finally {
    await new Promise((r) => server.close(r));
  }
}
fs.writeFileSync(path.join(distDir, 'SMOKE_RESULT.txt'), smokeLines.join('\n') + '\n', 'utf8');
