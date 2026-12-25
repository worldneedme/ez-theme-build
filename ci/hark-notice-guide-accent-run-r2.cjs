const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const crypto = require('node:crypto');
assert(process.env.RUNNER_TEMP && path.isAbsolute(process.env.RUNNER_TEMP), 'require runner temp');
const runner = fs.realpathSync(process.env.RUNNER_TEMP);
const { chromium, webkit } = require(path.join(runner, 'ez-faq-playwright/node_modules/playwright'));
const screenshotDir = path.join(runner, 'hark-real-notice-screenshots');
if (process.env.IMAGE_OUTPUT) {
  assert.equal(path.resolve(process.env.IMAGE_OUTPUT), screenshotDir, 'screenshots must remain in runner temp');
  fs.mkdirSync(screenshotDir, { recursive: true, mode: 0o700 });
  assert.equal(fs.realpathSync(screenshotDir), screenshotDir, 'no screenshot symlink');
}

const STACK = 'dialog[open].notice-stack-layer .notice-stack--tactile';
const DETAILS = 'dialog[open].notice-modal-layer .popup-title';
// Exact titles and calendar dates supplied with the user's decoded DEMO screenshot (2026-12-13).
// Article bodies are synthetic and no live account/session access is used.
const A = { id: 71001, title: '公告样式演示（合成数据）', content: '<p>演示正文，只验证详情滚动及关闭。</p>', created_at: Date.UTC(2026,10,26,4)/1000, tags: ['弹窗'], sort: 2 };
const B = { id: 71002, title: '第二条公告（合成数据）', content: '<p>演示正文，只验证详情滚动及关闭。</p>', created_at: Date.UTC(2026,6,25,4)/1000, tags: ['弹窗'], sort: 1 };
const seenKey = n => `hark_notice_seen_${n.id}_${n.created_at}`;
const online = process.env.NOTICE_ONLINE === '1';
assert.notEqual(process.env.NOTICE_BASELINE, '1', 'no baseline override');
const SUB = 'https://subscription-fixture.example.test/example-config';
const demourl = 'https://ez1105-hark-demo.vercel.app';

// Use the already-public browser transport codec defined by the existing DEMO
// smoke harness, not deployment secrets or real credentials. Never emit it.
const workflow = fs.readFileSync(path.join(runner, 'notice-deploy-workflow.yml'), 'utf8');
assert.equal(crypto.createHash('sha256').update(workflow).digest('hex'),
  '1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3', 'fixed DEMO fixture transport source');
const codec = workflow.match(/const EZ_KEY = Buffer\.from\('([^']+)', '([^']+)'\);/);
assert(codec, 'expected existing browser codec declaration');
const key = Buffer.from(codec[1], codec[2]);

function apiPath(req) {
  const u = new URL(req.url());
  const marker = '/ez/ez/';
  if (u.pathname.includes(marker)) {
    if (req.method() === 'OPTIONS') return '/fixture-options';
    const payload = Buffer.from(decodeURIComponent(u.pathname.split(marker)[1]), 'base64').toString('utf8');
    const iv = req.headers()['x-iv'] || '';
    if (iv.length !== 16) throw Error('unexpected fixture API encoding');
    const d = crypto.createDecipheriv('aes-128-cbc', key, Buffer.from(iv, 'utf8'));
    return (d.update(Buffer.from(payload, 'base64'), undefined, 'utf8') + d.final('utf8')).split('?')[0];
  }
  const direct=u.pathname.match(/\/(?:api\/v[0-9]+\/)?((?:guest|passport|user)\/[^?]+)$/);
  if (direct && ['xhr','fetch'].includes(req.resourceType())) return '/' + direct[1];
  return '';
}

async function serve(dir) {
  if (online) {
    assert.equal(process.env.NOTICE_BASE_URL, demourl);
    return { base: demourl, close: () => {} };
  }
  assert(!process.env.NOTICE_BASE_URL, 'offline is local dist only');
  const root = path.resolve(dir);
  const mime = { '.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.json':'application/json', '.svg':'image/svg+xml', '.png':'image/png', '.webp':'image/webp' };
  const server = http.createServer((req,res)=>{
    const p = path.resolve(root, '.' + (new URL(req.url, 'http://fixture').pathname === '/' ? '/index.html' : new URL(req.url, 'http://fixture').pathname));
    if (!p.startsWith(root + path.sep) || !fs.existsSync(p) || !fs.statSync(p).isFile()) { res.writeHead(404).end(); return; }
    res.writeHead(200, {'content-type':mime[path.extname(p)] || 'application/octet-stream'});
    fs.createReadStream(p).pipe(res);
  });
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  return { base: `http://127.0.0.1:${server.address().port}`, close: () => new Promise(r=>server.close(r)) };
}
async function open(browser, base, opts, imports = false) {
  const { fixtureEntrySearch, fixtureDetailsArticle, fixtureInitialTheme, fixtureVoucherCredits=0, fixtureGuestRoute, fixtureTosUrl, fixtureUiAuth=false, onResponse, ...browserOptions } = opts;
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', timezoneId:'Asia/Shanghai', ...browserOptions });
  if(onResponse) ctx.on('response',onResponse);
  let servedNotices = 0;
  const errors = [];
  if (fixtureInitialTheme) await ctx.addInitScript(theme=>{if(location.protocol==='http:'&&location.pathname!=='/__hark-notice-theme-peer.html')localStorage.setItem('theme',theme)},fixtureInitialTheme);
  await ctx.addInitScript(() => {
    window.__noticeWrites = [];
    const orig = Storage.prototype.setItem;
    Storage.prototype.setItem = function(k,v) {
      if (this === localStorage && /^hark_notice_seen_7100[12]_/.test(k)) window.__noticeWrites.push([k,v]);
      return orig.call(this,k,v);
    };
  });
  await ctx.route('**/*', async route => {
    const req = route.request();
    const u = new URL(req.url());
    let endpoint;
    try { endpoint = apiPath(req); }
    catch { errors.push('invalid fixture transport'); return route.abort(); }
    if (!endpoint) {
      const kind=req.resourceType();
      const asset=/^\/(?:static|assets|images|theme|css)\//.test(u.pathname);
      const safeRead = ['GET','HEAD'].includes(req.method()) &&
        (![ 'xhr', 'fetch', 'websocket', 'eventsource' ].includes(kind) || asset);
      return u.origin === base && safeRead ? route.continue() : route.abort();
    }
    const headers = { 'access-control-allow-origin':base, 'access-control-allow-methods':'GET, POST, OPTIONS',
      'access-control-allow-credentials':'true',
      'access-control-allow-headers':req.headers()['access-control-request-headers'] || 'authorization, content-type, x-iv, x-ez',
      'content-type':'application/json' };
    if (req.method() === 'OPTIONS') return route.fulfill({status:204,headers});
    let data = [];
    if (process.env.HARK_UI_ONLY==='1' && /^\/passport\/(?:auth\/register|comm\/sendEmailVerify)(?:\/|$)/.test(endpoint)) {
      errors.push('fixture prohibited auth mutation'); return route.abort();
    }
    if (process.env.HARK_UI_ONLY==='1' && endpoint==='/user/coupon/check' && req.method()==='POST')
      data={type:1,value:80,name:'UI fixture discount'};
    // No request below escapes the synthetic handler. Never exercise mutations.
    if (/^\/user\/(?:order\/(?:save|checkout|cancel)|traffic-reset\/use)(?:\/|$)/.test(endpoint)) {
      errors.push('fixture prohibited mutation'); return route.abort();
    }
    if (endpoint === '/user/knowledge/fetch') data = {
      id:71003,title:'Width fixture documentation',category:'Fixture',body:'<p>Rendered fixture article; no network write.</p>',
      updated_at:1797552000
    };
    if (endpoint === '/user/plan/fetch') data = {
      id:7,name:'Width Fixture Plan',month_price:1000,year_price:9600,transfer_enable:1000,device_limit:5,content:'Width fixture only'
    };
    if (process.env.HARK_UI_ONLY==='1' && endpoint==='/user/plan/fetch' && new URL(req.frame().url()).hash.split('?')[0]==='#/shop')
      data=[{...data,id:7,name:'Air（演示数据）',capacity_limit:30,month_price:5400,quarter_price:16200,half_year_price:32400,year_price:61560,two_year_price:116640,three_year_price:165240,onetime_price:null,transfer_enable:90,device_limit:2,content:'<p>演示数据 / 90 GB · 2 台设备</p><p>月付・季度・半年・一年・两年・三年</p>'},{...data,id:8,name:'Plus（演示数据）',capacity_limit:30,month_price:6900,quarter_price:20700,half_year_price:41400,year_price:78660,two_year_price:null,three_year_price:211140,onetime_price:null,transfer_enable:160,device_limit:3,content:'<p>演示数据 / 160 GB · 3 台设备</p><p>两年周期不可用（X 校验）</p>'}];
    // Synthetic Max receipt and ornamental regression. This exists only in Actions:
    // all outgoing API requests remain routed here and order mutations are blocked.
    if (process.env.HARK_UI_ONLY==='1' && endpoint==='/user/plan/fetch') {
      const r=new URL(req.frame().url()).hash;
      const q=new URLSearchParams(r.split('?')[1]||'');
      const variant=q.get('order_max_visual_fixture');
      if (r.split('?')[0]==='#/order-confirm' && q.get('id')==='5' && ['1','2'].includes(variant)) {
        const badge=variant==='2'
          ? '<div class="synthetic-badge-ornament" style="background-image:linear-gradient(red,red)"><span style="color:white">推荐</span><span class="synthetic-empty-box" style="background-image:linear-gradient(white,white)"></span></div>'
          : '<span style="color:white;font-size:0.9rem;font-weight:bold">推荐</span>';
        data={id:5,name:'𝑴𝒂𝒙（演示数据）',capacity_limit:30,month_price:9400,quarter_price:28200,half_year_price:56400,year_price:107160,two_year_price:203040,three_year_price:287820,onetime_price:null,transfer_enable:380,device_limit:4,content:'<div style="line-height:1.5">'+badge+'<span style="font-size:1rem">✅ RMB 3.13 /天</span><br><span>💦 流量: 380 GB</span><br><span>📱 同时在线: 4个设备</span><br><span>🌟 尊享线路使用权限</span><br><span>🎮 包含游戏线路，适合上传/下载视频（演示数据）</span></div>'};
      }
    }
    if (endpoint === '/user/order/detail') data = {
      trade_no:'width-render-only',status:0,type:1,period:'month_price',total_amount:1000,created_at:1797552000,
      plan:{id:7,name:'Width Fixture Plan',transfer_enable:1000}
    };
    if (endpoint === '/passport/auth/login') data = { auth_data:'Bearer notice-fixture-not-a-real-secret', token:'notice-fixture', is_admin:0 };
    if (endpoint === '/user/getSubscribe') data = imports ?
      {plan_id:7, plan:{id:7,name:'Fixture Test Plan'}, u:fixtureVoucherCredits?1073741824:0,d:0,transfer_enable:1073741824000,expired_at:0,subscribe_url:SUB,allow_new_period:0} :
      {plan_id:null, u:0, d:0, transfer_enable:0, expired_at:0};
    if (endpoint === '/user/info') data = { id:42, email:'notice-fixture@example.test', plan_id:imports?7:null, balance:0, commission_balance:0, is_admin:0, traffic_reset:{available_credits:fixtureVoucherCredits} };
    if (endpoint === '/user/getStat') data = [0,0,0];
    if (endpoint === '/user/checkLogin') data = { is_login:true,is_admin:false };
    if (endpoint === '/guest/comm/config' || endpoint === '/user/comm/config') data = {
      currency: 'CNY', currency_symbol: '¥', is_email_verify: fixtureUiAuth?1:0, is_invite_force: 0,
      email_whitelist_suffix: 0, is_recaptcha: 0, tos_url: fixtureTosUrl??''
    };
    if (endpoint === '/user/notice/fetch') {
      data = imports ? [] : [A,B].map(n => fixtureDetailsArticle ? { ...n, content: fixtureDetailsArticle } : n);
      servedNotices++;
    }
    return route.fulfill({status:200,headers,body:JSON.stringify({data,total:data.length||0})});
  });
  const page = await ctx.newPage();
  try {
    if(fixtureGuestRoute){
      assert.equal(process.env.HARK_UI_ONLY,'1');
      assert(['/register','/login','/forgot-password'].includes(fixtureGuestRoute));
      await page.goto(base+'/#'+fixtureGuestRoute,{waitUntil:'domcontentloaded'});
      assert.deepEqual(errors,[]);
      return [ctx,page,errors];
    }
    await page.goto(base + (fixtureEntrySearch ? '/?'+fixtureEntrySearch+'#/dashboard' : '/#/login'), {waitUntil:'domcontentloaded'});
    if (fixtureEntrySearch) {
      await page.waitForURL(/#\/login(?:\?|$)/);
      assert.equal(new URL(page.url()).search,'?'+fixtureEntrySearch);
    }
    await page.locator('#email').fill('notice-fixture@example.test');
    await page.locator('#password').fill('FixtureOnlyNoServicePassword!1');
    await page.locator('button[type=submit]').click();
    await page.waitForURL(/#\/dashboard(?:\?|$)/,{timeout:60000,waitUntil:"domcontentloaded"});
    if (fixtureEntrySearch) assert.equal(new URL(page.url()).search,'?'+fixtureEntrySearch);
    if (!imports) {
      await page.locator(STACK+' .notice-stack-card-1').waitFor({state:'visible'});
      assert(servedNotices > 0, 'actual app must get both notices from its normal endpoint');
    }
    assert.deepEqual(errors,[]);
    return [ctx,page,errors];
  } catch (e) { await ctx.close(); throw e; }
}







const OUT=path.join(runner,'hark-notice-ink-evidence');
assert(process.env.GITHUB_ACTIONS==='true' && process.env.HARK_UI_ONLY==='1');
assert(!online && !process.env.NOTICE_BASE_URL && !process.env.IMAGE_OUTPUT);
const source='2afa1e2e92ea78de552cabcb848e5b036c9f4680';
const defs=[[1440,900],[390,1000]], themes=['light','dark'];
const sampleIds=['fixture-inherited','fixture-inline','fixture-normal','fixture-dark-panel','fixture-link'];
const authoredStyles=[null,'color:#fff','color:#1f2937','color:white','color:#075985'];
const fixtureArticle=[
 '<div class="wxa wxa-bg fixture-guide-actual"><style>.wxa.fixture-guide-actual{--wxa-panel:#f7f8fa;--wxa-panel-line:#eceef2;--wxa-strong:#111827;--wxa-ink:#4b5563;--wxa-muted:#646b78;--wxa-accent:#e8382f;--wxa-accent-ink:#c8281f}.dark-theme .wxa.fixture-guide-actual{--wxa-panel:rgba(255,255,255,.035);--wxa-panel-line:#2d323c;--wxa-strong:#f3f4f6;--wxa-ink:#b4bcc8;--wxa-muted:#9aa3b0;--wxa-accent:#ff6b61;--wxa-accent-ink:#ff7a70}.wxa.fixture-guide-actual .wxa-tip{display:block;margin:24px 0;padding:14px 14px 14px 15px;background:var(--wxa-panel);border:1px solid var(--wxa-panel-line);border-radius:12px}.wxa.fixture-guide-actual .wxa-h{position:relative;margin:24px 0 8px;padding:0 0 0 11px;font-size:15px;font-weight:600;line-height:1.5;letter-spacing:.01em}.wxa.fixture-guide-actual .wxa-h::before{content:"";position:absolute;left:0;top:.32em;width:3px;height:.9em;border-radius:2px;background:var(--wxa-accent)}.wxa.fixture-guide-actual .wxa-tip .wxa-h{margin:0 0 8px;padding:0}.wxa.fixture-guide-actual .wxa-tip .wxa-h::before{content:none}.wxa.fixture-guide-actual .wxa-tip .wxa-ol{margin:0}@media(max-width:360px){.wxa.fixture-guide-actual .wxa-tip{padding:12px 13px}}</style><style>.wxa.wxa-bg.fixture-guide-actual,.dark-theme .wxa.wxa-bg.fixture-guide-actual,:root .wxa.wxa-bg.fixture-guide-actual{--wxa-ink:#e8ebf0;--wxa-strong:#ffffff;--wxa-soft:#d6dbe3;--wxa-muted:#c3cad4;--wxa-accent:#ff7a70;--wxa-accent-ink:#ff8a80;--wxa-intro-bg:rgba(255,255,255,.10);--wxa-hr:rgba(255,255,255,.28);--wxa-line:rgba(255,255,255,.22);--wxa-panel:rgba(255,255,255,.08);--wxa-panel-line:rgba(255,255,255,.18);--wxa-chip-line:rgba(255,255,255,.3);--wxa-btn-bg:rgba(255,122,112,.2);--wxa-btn-ink:#ffffff;--wxa-btn-line:rgba(255,122,112,.6);padding:16px 16px 14px;border-radius:12px;background:linear-gradient(#34485e,#203041);color:var(--wxa-ink)}</style><p class="wxa-h" style="color:var(--wxa-strong)" id="fixture-guide-neighbor"><b style="color:var(--wxa-strong)">服务保障（合成）</b></p><p style="color:var(--wxa-ink)" id="fixture-guide-outside">公告其他正文保持原样（演示）</p><section class="wxa-tip" id="fixture-guide"><p class="wxa-h" style="color:var(--wxa-strong)"><b class="wxa-b" style="color:var(--wxa-strong)" id="fixture-guide-title">💡 使用建议与指南（合成）</b></p><ol class="wxa-ol"><li class="wxa-li" style="color:var(--wxa-ink)" id="fixture-guide-text">演示条目 · 遵循使用指南</li><li><span style="color:var(--wxa-muted)" id="fixture-guide-muted">2.</span> <a style="color:var(--wxa-accent-ink)" id="fixture-guide-link" href="#/dashboard">隐私提示（演示）</a></li></ol></section></div>',
 '<div class="wxa fixture-with-authored-style"><style>.wxa.fixture-with-authored-style{--wxa-panel:#f7f8fa;--wxa-panel-line:#eceef2;--wxa-strong:#111827;--wxa-ink:#4b5563;--wxa-muted:#646b78;--wxa-accent-ink:#c8281f}.dark-theme .wxa.fixture-with-authored-style{--wxa-panel:rgba(255,255,255,.035);--wxa-panel-line:#2d323c;--wxa-strong:#f3f4f6;--wxa-ink:#b4bcc8;--wxa-muted:#9aa3b0;--wxa-accent-ink:#ff7a70}.wxa.fixture-with-authored-style .wxa-tip{display:block;margin:24px 0;padding:14px 14px 14px 15px;background:var(--wxa-panel);border:1px solid var(--wxa-panel-line);border-radius:12px}.wxa.fixture-with-authored-style .wxa-tip .wxa-h{margin:0 0 8px;padding:0}.wxa.fixture-with-authored-style .wxa-tip .wxa-h::before{content:none}.wxa.fixture-with-authored-style .wxa-tip .wxa-ol{margin:0}@media(max-width:360px){.wxa.fixture-with-authored-style .wxa-tip{padding:12px 13px}}</style><section class="wxa-tip" id="fixture-authored-guide"><p class="wxa-h" style="color:var(--wxa-strong)"><b style="color:var(--wxa-strong)" id="fixture-authored-guide-title">原底色控制（合成）</b></p><ol class="wxa-ol"><li style="color:var(--wxa-ink)" id="fixture-authored-guide-text">没有覆盖时不能改色</li></ol></section></div>',
 '<div class="wxa fixture-without-style"><section class="wxa-tip" id="fixture-missing-guide"><p class="wxa-h" style="color:var(--wxa-strong)"><b style="color:var(--wxa-strong)" id="fixture-missing-guide-title">无样式负控（合成）</b></p><ol class="wxa-ol"><li style="color:white" id="fixture-missing-guide-text">浅底白字仍须清晰</li></ol></section></div>',
 '<div style="background:#1f2937;color:white"><div><p>样式案例 1 · 外层深色背景被弹窗去除</p><p id="fixture-inherited">需保持清晰的继承文字</p></div></div>',
 '<p>样式案例 2 · 明确设置的浅色文字</p><p id="fixture-inline" style="color:#fff">需保持清晰的独立白字</p>',
 '<p id="fixture-normal" style="color:#1f2937">普通正文：保留原有文字颜色</p>',
 '<section style="background:#1f2937;padding:12px;border-radius:12px"><strong id="fixture-dark-panel" style="color:white">深色提示：保留合法白字</strong></section>',
 '<p><a id="fixture-link" href="#/dashboard" style="color:#075985">演示链接（不跳转）</a></p>',
 '<p><img id="fixture-image" alt="演示图标" width="24" height="24" src="data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%27%20width%3D%2724%27%20height%3D%2724%27%20viewBox%3D%270%200%2024%2024%27%3E%3Crect%20width%3D%2724%27%20height%3D%2724%27%20fill%3D%27%23075985%27%2F%3E%3C%2Fsvg%3E"> 图标与链接不变</p>'
].join('');
let stage='init',where={};
function checkPNG(p,w,h){
 const b=fs.readFileSync(p),s=fs.lstatSync(p);assert(s.isFile()&&!s.isSymbolicLink()&&b.length>500&&b.length<=8388608);
 assert.equal(b.subarray(0,8).toString('hex'),'89504e470d0a1a0a');assert.deepEqual([b.readUInt32BE(16),b.readUInt32BE(20)],[w,h]);return b;
}
async function take(p,name,w,h){const f=path.join(OUT,name+'.png');assert(!fs.existsSync(f));await p.screenshot({path:f,animations:'disabled',caret:'hide',scale:'css',timeout:15000});return checkPNG(f,w,h)}
const dialog='dialog.notice-modal-layer[open]', stack='dialog.notice-stack-layer[open]';
async function waitOpen(p){const m=p.locator(dialog);await m.locator('#fixture-inline').waitFor({state:'visible',timeout:12000});await p.waitForFunction(()=>{const e=document.querySelector('dialog.notice-modal-layer[open]');return !!e&&e.matches(':modal')},undefined,{timeout:4000});await p.evaluate(()=>document.fonts.ready);return m}
async function finishDialog(p,selector){await p.waitForFunction(cls=>[...document.querySelectorAll('dialog.'+cls)].every(e=>{const s=getComputedStyle(e),o=s.getPropertyValue('overlay').trim();return !e.open&&!e.matches(':modal')&&s.display==='none'&&(!o||o==='none')}),selector,{timeout:9000,polling:'raf'})}
async function settleInk(p){
 await p.waitForFunction(ids=>new Promise(resolve=>{
  let last='',stable=0,frames=0;
  function frame(){
   const es=ids.map(id=>document.getElementById(id));if(es.some(x=>!x)){resolve(false);return}
   const state=es.map(x=>{const s=getComputedStyle(x);return [s.color,s.backgroundColor,s.backgroundImage,x.getAttribute('data-hark-orig')===null?0:1].join('|')}).join(';');
   stable=state===last?stable+1:0;last=state;
   if(stable>=8)resolve(true);else if(++frames>=24)resolve(false);else requestAnimationFrame(frame);
  }requestAnimationFrame(frame);
 }),sampleIds,{timeout:4000,polling:100});
}
async function snapshot(p,theme){
 stage='snapshot';
 const row=await p.evaluate(({ids,authored})=>{
  const modal=document.querySelector('dialog.notice-modal-layer[open] .notice-modal'),root=modal?.querySelector('.notice-content');
  if(!modal||!root) throw Error('no active fixture');
  function parse(c){const m=String(c).match(/^rgba?\(([^)]+)\)$/);if(!m)throw Error('unsupported color');const p=m[1].split(/[\s,\/]+/).filter(Boolean).map(Number);if(![3,4].includes(p.length)||p.some(n=>!Number.isFinite(n)))throw Error('invalid color');return [p[0],p[1],p[2],p[3]??1]}
  function composite(fg,bg){return fg.slice(0,3).map((v,i)=>v*fg[3]+bg[i]*(1-fg[3])).concat(1)}
  function lum(c){return c.slice(0,3).map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((s,x,i)=>s+x*[.2126,.7152,.0722][i],0)}
  function contrast(a,b){const x=lum(a),y=lum(b);return +( (Math.max(x,y)+.05)/(Math.min(x,y)+.05) ).toFixed(2)}
  const dark=document.documentElement.classList.contains('dark-theme');
  function sample(e){
   if(!e||!modal.contains(e))throw Error('missing sample');
   const fg=parse(getComputedStyle(e).color), paints=[];let x=e;
   while(x){const s=getComputedStyle(x);if(s.backgroundImage!=='none'&&s.backgroundColor)throw Error('fixture image background');const p=parse(s.backgroundColor);paints.push(p);if(p[3]>=.999||x===modal)break;x=x.parentElement}
   const bg=paints.reverse().reduce((base,paint)=>composite(paint,base),dark?[18,26,40,1]:[255,255,255,1]), ink=composite(fg,bg);
   const r=e.getBoundingClientRect();
   return {fg:fg.slice(0,3),bg:bg.slice(0,3).map(v=>+v.toFixed(2)),contrast:contrast(ink,bg),visible:r.width>0&&r.height>0&&getComputedStyle(e).visibility==='visible',styled:e.hasAttribute('data-hark-orig')};
  }
  const head=modal.querySelector('.popup-title'),close=modal.querySelector('.popup-close-btn'),action=modal.querySelector('.popup-action-btn'),body=modal.querySelector('.notice-modal-content'),link=root.querySelector('#fixture-link'),image=root.querySelector('#fixture-image'),r=modal.getBoundingClientRect();
  function guide(id){
   const e=root.querySelector('#'+id),c=getComputedStyle(e),read=n=>Number.parseFloat(c[n]);
   const title=sample(root.querySelector('#'+id+'-title')),text=sample(root.querySelector('#'+id+'-text'));
   const h=e.querySelector('.wxa-h'),ol=e.querySelector('.wxa-ol');
   return {paint:parse(c.backgroundColor),border:parse(c.borderTopColor),width:read('borderTopWidth'),radius:read('borderTopLeftRadius'),padding:['paddingTop','paddingRight','paddingBottom','paddingLeft'].map(read),margin:['marginTop','marginBottom'].map(read),titleGap:Number.parseFloat(getComputedStyle(h).marginBottom),listMargin:Number.parseFloat(getComputedStyle(ol).marginTop),title:visibleGuideInk(title),text:visibleGuideInk(text)};
  }
  function visibleGuideInk(s){return {fg:s.fg,bg:s.bg,contrast:s.contrast,visible:s.visible}}
  const actual = root.querySelector('#fixture-guide'),wrap=actual.parentElement,ws=getComputedStyle(wrap),wsPanel=getComputedStyle(actual);
  function headingBar(h){
   const b=h.querySelector('b'),hc=getComputedStyle(h),pc=getComputedStyle(h,'::before'),r=h.getBoundingClientRect(),br=b.getBoundingClientRect();
   const number=n=>{const v=parseFloat(n);return Number.isFinite(v)?+v.toFixed(3):null};
   const visible=pc.content!=='none'&&pc.content!=='normal'&&pc.display!=='none'&&pc.visibility==='visible'&&Number(pc.opacity)>0;
   const titleBg=sample(b).bg.concat(1),paint=parse(pc.backgroundColor);
   return {visible,contentEmpty:pc.content==='""'||pc.content==="''",relative:hc.position==='relative',absolute:pc.position==='absolute',paddingLeft:number(hc.paddingLeft),font:number(pc.fontSize),left:number(pc.left),top:number(pc.top),width:number(pc.width),height:number(pc.height),radius:number(pc.borderTopLeftRadius),paint,opacity:number(pc.opacity),titleGap:number(br.left-r.left),fits:number(r.height)-(number(pc.top)||0)-(number(pc.height)||0)>=-.1,contrast:contrast(composite(paint,titleBg),titleBg)};
  }
  const actualBar=headingBar(actual.querySelector('.wxa-h')),neighborBar=headingBar(root.querySelector('#fixture-guide-neighbor')),authoredBar=headingBar(root.querySelector('#fixture-authored-guide .wxa-h')),missingBar=headingBar(root.querySelector('#fixture-missing-guide .wxa-h'));
  const actualExtra={actualBar,neighborBar,authoredBar,missingBar,muted:visibleGuideInk(sample(root.querySelector('#fixture-guide-muted'))),link:visibleGuideInk(sample(root.querySelector('#fixture-guide-link'))),outside:visibleGuideInk(sample(root.querySelector('#fixture-guide-outside'))),outer:parse(ws.backgroundColor),outerImageAbsent:ws.backgroundImage==='none',rootPanel:ws.getPropertyValue('--wxa-panel').replace(/\s+/g,''),panelToken:wsPanel.getPropertyValue('--wxa-panel').replace(/\s+/g,''),rootStrong:ws.getPropertyValue('--wxa-strong').trim(),panelStrong:wsPanel.getPropertyValue('--wxa-strong').trim()};
  return {guide:guide('fixture-guide'),authoredGuide:guide('fixture-authored-guide'),missingGuide:guide('fixture-missing-guide'),actualExtra,dark,themeState:{bodyDark:document.body.classList.contains('dark-theme'),htmlData:document.documentElement.dataset.theme,bodyData:document.body.dataset.theme,scheme:document.documentElement.style.colorScheme,switching:document.body.classList.contains('theme-switching'),controlCount:document.querySelectorAll('button.theme-toggle').length,controlsMatch:[...document.querySelectorAll('button.theme-toggle')].every(e=>e.getAttribute('aria-pressed')===String(dark)),modalColor:parse(getComputedStyle(modal).backgroundColor).slice(0,3)},lifecycle:{roots:document.querySelectorAll('.notice-modal .notice-content').length,openRoots:document.querySelectorAll('dialog.notice-modal-layer[open] .notice-content').length,activeSelected:document.querySelector('.notice-modal .notice-content')===root,measuringClass:+root.classList.contains('hark-notice-ink-measuring'),originals:root.querySelectorAll('[data-hark-orig]').length,targets:ids.map((id,i)=>{const e=document.getElementById(id),s=getComputedStyle(e),orig=e.getAttribute('data-hark-orig'),authoredValue=authored[i];return {orig:+e.hasAttribute('data-hark-orig'),important:+(e.style.getPropertyPriority('color')==='important'),authorMarkerExact:+(orig===null||orig===(authoredValue||'')),inlineAuthoredExact:+(e.getAttribute('style')===authoredValue),transitionColor:+s.transitionProperty.split(',').map(x=>x.trim()).some(x=>x==='all'||x==='color'),durationMs:Math.max(...s.transitionDuration.split(',').map(x=>x.trim()).map(x=>Math.min(10000,Math.max(0,parseFloat(x)*(x.endsWith('ms')?1:1000)))))};})},samples:ids.map(id=>sample(document.getElementById(id))),
   headerInk:[head,modal.querySelector('.notice-modal-kicker'),modal.querySelector('.notice-modal-date')].map(e=>sample(e).contrast),headerColor:parse(getComputedStyle(head).color),closeColor:parse(getComputedStyle(close).color),buttonColor:parse(getComputedStyle(action).color),
   closeBox:[close.getBoundingClientRect().width,close.getBoundingClientRect().height].map(v=>+v.toFixed(2)),
   actionBox:[action.getBoundingClientRect().width,action.getBoundingClientRect().height].map(v=>+v.toFixed(2)),
   modalBox:[r.width,r.height].map(v=>+v.toFixed(2)),overflow:root.scrollWidth>root.clientWidth+1||document.documentElement.scrollWidth>document.documentElement.clientWidth+1||r.left<-.5||r.right>innerWidth+.5,
   linkUnchanged:link.getAttribute('href')==='#/dashboard',imageLoaded:image.complete&&image.naturalWidth===24&&image.naturalHeight===24,
   structure:root.children.length,bodyScroll:body.scrollHeight>=body.clientHeight};
 },{ids:sampleIds,authored:authoredStyles});
 assert.equal(row.dark,theme==='dark');assert.equal(row.themeState.bodyDark,row.dark);assert.equal(row.themeState.htmlData,theme);assert.equal(row.themeState.bodyData,theme);assert.equal(row.themeState.scheme,theme);assert(!row.themeState.switching&&row.themeState.controlCount>0&&row.themeState.controlsMatch);assert.deepEqual(row.themeState.modalColor,row.dark?[31,35,43]:[255,255,255]);assert.equal(row.samples.length,5);assert(row.headerInk.every(n=>Number.isFinite(n)&&n>=1&&n<=21));assert(row.samples.every(x=>x.visible));
 assert(row.linkUnchanged&&row.imageLoaded&&row.bodyScroll&&!row.overflow);assert(row.closeBox.every(x=>x>=43.85));assert(row.actionBox[1]>=43.85);
 return row;
}
function check(row,side,theme){
 stage='contrast-check';
 const s=row.samples;
 console.log('HARK_NOTICE_CONTRAST '+JSON.stringify({...where,theme,side,contrasts:s.map(x=>x.contrast),foreground:s.map(x=>x.fg),background:s.map(x=>x.bg),authored:row.lifecycle.targets.map(t=>t.authorMarkerExact),inlineAuthored:row.lifecycle.targets.map(t=>t.inlineAuthoredExact)}));
 if(side==='after'){assert(row.lifecycle.activeSelected&&row.lifecycle.openRoots===1&&!row.lifecycle.measuringClass&&row.lifecycle.targets.every(t=>t.authorMarkerExact));if(theme==='light')assert(row.lifecycle.targets.slice(2).every(t=>!t.orig&&t.inlineAuthoredExact));}
 if(theme==='light'){
  assert(s[0].contrast>=4.5&&s[1].contrast>=4.5);
  assert.deepEqual(s[0].fg,[31,41,55]);assert.deepEqual(s[1].fg,[31,41,55]);
  assert(s[2].contrast>=4.5&&s[3].contrast>=4.5&&s[4].contrast>=4.5);
  assert.deepEqual(s[2].fg,[31,41,55]);assert.deepEqual(s[3].fg,[255,255,255]);assert.deepEqual(s[4].fg,[7,89,133]);
 }
 function panel(p,expectedPaint,expectedBorder){
  assert(p.paint.every((v,i)=>Math.abs(v-expectedPaint[i])<.005));
  assert(p.border.every((v,i)=>Math.abs(v-expectedBorder[i])<.005));
  assert.equal(p.width,1);assert.equal(p.radius,12);
  assert.deepEqual(p.padding,[14,14,14,15]);assert.deepEqual(p.margin,[24,24]);
 }
 const dark=theme==='dark',paint=dark?[255,255,255,.035]:[247,248,250,1],border=dark?[45,50,60,1]:[236,238,242,1];
 const extra=row.actualExtra;
 console.log('HARK_WXA_GUIDE '+JSON.stringify({...where,theme,side,guide:row.guide,authored:row.authoredGuide,missing:row.missingGuide,extra}));
 const bar=extra.actualBar,near=extra.neighborBar;
 function shown(b,paint){
  assert(b.visible&&b.contentEmpty&&b.relative&&b.absolute&&b.fits);
  assert.equal(b.paddingLeft,11);assert.equal(b.left,0);assert.equal(b.width,3);assert.equal(b.radius,2);assert.equal(b.opacity,1);
  assert(Math.abs(b.top-b.font*.32)<=.03&&Math.abs(b.height-b.font*.9)<=.03);
  assert.deepEqual(b.paint,paint);assert(b.titleGap>=b.width+6);
 }
 shown(near,[255,122,112,1]);assert(!extra.authoredBar.visible&&!extra.missingBar.visible);
 if(side==='after'){shown(bar,dark?[255,107,97,1]:[232,56,47,1]);assert(bar.contrast>=3);}else {assert(!bar.visible);assert.equal(bar.paddingLeft,0);}
 assert.equal(extra.rootPanel,'rgba(255,255,255,.08)');assert.equal(extra.rootStrong,'#ffffff');
 assert(extra.outerImageAbsent&&extra.outer[3]===0);
 panel(row.authoredGuide,paint,border);
 assert(row.authoredGuide.title.contrast>=4.5&&row.authoredGuide.text.contrast>=4.5);
 assert.equal(row.missingGuide.paint[3],0);
 assert(row.missingGuide.title.contrast>=4.5&&row.missingGuide.text.contrast>=4.5);
 if(side==='after'){
  panel(row.guide,paint,border);
  assert.equal(extra.panelStrong,dark?'#f3f4f6':'#111827');
  if(dark){
   const m=extra.panelToken.match(/^rgba\((\d+),(\d+),(\d+),((?:0?\.\d+)|\d+)\)$/);
   assert(m,'numeric RGBA custom property');
   assert.deepEqual(m.slice(1).map(Number),[255,255,255,.035]);
  }else assert.equal(extra.panelToken,'#f7f8fa');
  assert([row.guide.title,row.guide.text,extra.muted,extra.link].every(x=>x.visible&&x.contrast>=4.5));
  assert.deepEqual(row.guide.title.fg,dark?[243,244,246]:[17,24,39]);
  assert.deepEqual(row.guide.text.fg,dark?[180,188,200]:[75,85,99]);
  assert.deepEqual(extra.muted.fg,dark?[154,163,176]:[100,107,120]);
  assert.deepEqual(extra.link.fg,dark?[255,122,112]:[200,40,31]);
 }else {
  panel(row.guide,[255,255,255,.08],dark?[255,255,255,.12]:[255,255,255,.18]);
  assert.equal(extra.panelStrong,'#ffffff');
 }

}
async function instrumentInk(p){
 await p.evaluate(ids=>{
  const valid=new Set(ids),events=[],started=performance.now();
  const classify=v=>{const s=String(v).trim().toLowerCase();if(!s)return 0;if(['white','#fff','#ffffff','rgb(255, 255, 255)'].includes(s))return 1;if(['#1f2937','rgb(31, 41, 55)'].includes(s))return 2;return 3};
  window.__noticeInkTrace=events;
  const watch=new MutationObserver(records=>{
   for(const m of records){
    if(events.length>=96)break;
    const e=m.target,a=m.attributeName;
    if(e.matches?.('dialog.notice-modal-layer')&&a==='open'){
     events.push({ms:Math.round(performance.now()-started),kind:1,open:+e.open});continue;
    }
    if(!valid.has(e.id)||!['style','data-hark-orig','data-hark-light-ink'].includes(a))continue;
    events.push({ms:Math.round(performance.now()-started),kind:2,id:ids.indexOf(e.id),attr:a==='style'?1:a==='data-hark-orig'?2:3,
      inline:classify(e.style.color),computed:classify(getComputedStyle(e).color),orig:+e.hasAttribute('data-hark-orig'),open:+Boolean(e.closest('dialog[open].notice-modal-layer'))});
   }
  });
  watch.observe(document.documentElement,{subtree:true,attributes:true,attributeFilter:['style','open','data-hark-orig','data-hark-light-ink']});
 },sampleIds);
}
async function checkWithTrace(p,row,side,theme,phase){
 where={...where,phase};
 try{check(row,side,theme)}catch(e){
  const trace=await p.evaluate(()=>Array.isArray(window.__noticeInkTrace)?window.__noticeInkTrace.slice(-40):[]);
  console.log('HARK_NOTICE_LIFECYCLE '+JSON.stringify({...where,diagnostic:row.lifecycle,events:trace}));
  // The original assertion stays failed even if subsequent samples recover.
  await p.evaluate(()=>new Promise(r=>setTimeout(r,300)));
  try{const late=await snapshot(p,theme);console.log('HARK_NOTICE_LATE '+JSON.stringify({...where,contrasts:late.samples.map(x=>x.contrast),diagnostic:late.lifecycle}));}catch{}
  stage='contrast-check';throw e;
 }
}
async function themePeer(ctx,p,base,theme){
 const peerUrl=base+'/__hark-notice-theme-peer.html';
 await p.evaluate(()=>{
  window.__noticeThemeEvents=[];
  window.addEventListener('storage',e=>{
   if(e.key==='theme'&&window.__noticeThemeEvents.length<8)window.__noticeThemeEvents.push({
    trusted:+e.isTrusted,area:+(e.storageArea===localStorage),
    value:e.newValue==='light'?1:e.newValue==='dark'?2:e.newValue===null?0:-1,
    sameOrigin:+(new URL(e.url).origin===location.origin)
   });
  });
 });
 await ctx.route(peerUrl,route=>{
  const q=route.request();
  if(q.method()!=='GET'||q.url()!==peerUrl)return route.abort();
  return route.fulfill({status:200,contentType:'text/html; charset=utf-8',headers:{'content-security-policy':"default-src 'none'",'cache-control':'no-store'},body:'<!doctype html><meta charset=utf-8><title>Isolated preference peer</title>'});
 });
 const peer=await ctx.newPage();
 await peer.goto(peerUrl,{waitUntil:'domcontentloaded'});
 assert.equal(new URL(peer.url()).origin,base);
 assert.equal(await peer.evaluate(t=>{const saved=localStorage.getItem('theme'),sys=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';return saved===t||(saved===null&&sys===t)},theme),true);
 assert.equal(await p.evaluate(()=>window.__noticeThemeEvents.length),0);
 await p.bringToFront();
 return peer;
}
async function switchThemeViaPeer(p,peer,theme,ordinal){
 stage='runtime-theme-switch';
 assert(['light','dark'].includes(theme)&&[1,2].includes(ordinal));
 // Mirror the app's SET_THEME preference contract: opposite system saves;
 // matching system removes the override. The real browser sends the storage
 // event to our still-open announcement, where app code applies the theme.
 const pref=await peer.evaluate(t=>{
  const sys=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';
  const wanted=t===sys?null:t,old=localStorage.getItem('theme');
  if(old===wanted)throw Error('peer did not change preference');
  if(wanted===null)localStorage.removeItem('theme');else localStorage.setItem('theme',wanted);
  return wanted;
 },theme);
 await p.bringToFront();
 try{await p.waitForFunction(({theme,pref,ordinal})=>{
  const dark=theme==='dark',html=document.documentElement,body=document.body;
  const d=document.querySelector('dialog.notice-modal-layer[open]'),m=d?.querySelector('.notice-modal');
  const events=window.__noticeThemeEvents||[],last=events[ordinal-1];
  const bg=getComputedStyle(m||body).backgroundColor.replace(/\s+/g,'');
  const buttons=[...document.querySelectorAll('button.theme-toggle')];
  return events.length===ordinal&&last?.trusted===1&&last.area===1&&last.sameOrigin===1&&last.value===(pref===null?0:pref==='light'?1:2)
   &&localStorage.getItem('theme')===pref
   &&html.classList.contains('dark-theme')===dark&&body.classList.contains('dark-theme')===dark
   &&html.dataset.theme===theme&&body.dataset.theme===theme&&html.style.colorScheme===theme
   &&!body.classList.contains('theme-switching')&&buttons.length>0&&buttons.every(e=>e.getAttribute('aria-pressed')===String(dark))
   &&!!d&&d.matches(':modal')&&m?.getBoundingClientRect().width>0&&bg===(dark?'rgb(31,35,43)':'rgb(255,255,255)');
 },{theme,pref,ordinal},{timeout:8000,polling:'raf'});}catch(e){
  const runtime=await p.evaluate(()=>{
   const mode=v=>v==='light'?1:v==='dark'?2:v===null?0:-1;
   const html=document.documentElement,body=document.body,d=document.querySelector('dialog.notice-modal-layer[open]'),m=d?.querySelector('.notice-modal'),bg=getComputedStyle(m||body).backgroundColor.replace(/\s+/g,'');
   const controls=[...document.querySelectorAll('button.theme-toggle')];
   return {events:(window.__noticeThemeEvents||[]).slice(-8),storage:mode(localStorage.getItem('theme')),htmlDark:+html.classList.contains('dark-theme'),bodyDark:+body.classList.contains('dark-theme'),
    htmlData:mode(html.dataset.theme),bodyData:mode(body.dataset.theme),scheme:mode(html.style.colorScheme),switching:+body.classList.contains('theme-switching'),controlCount:controls.length,
    controls:controls.map(e=>e.getAttribute('aria-pressed')==='true'?2:e.getAttribute('aria-pressed')==='false'?1:-1),open:+Boolean(d?.matches(':modal')),paint:bg==='rgb(255,255,255)'?1:bg==='rgb(31,35,43)'?2:-1};
  });
  console.log('HARK_NOTICE_RUNTIME_THEME_BLOCKED '+JSON.stringify({...where,desired:theme,ordinal,runtime}));throw e;
 }
 console.log('HARK_NOTICE_RUNTIME_THEME '+JSON.stringify({...where,desired:theme,ordinal,storageEventTrusted:1,htmlBodyAndDatasets:1,storeControl:1,modalPaint:1,openDialog:1}));
}
async function selectStack(browser,base,side,engine,w,h,theme){
 const opts={viewport:{width:w,height:h},locale:'zh-CN',colorScheme:theme,fixtureInitialTheme:theme,fixtureDetailsArticle:fixtureArticle,hasTouch:w<=390,isMobile:w<=390,deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce'};
 let ctx,p,errors;where={engine,w,h,theme,side};stage='login';
 try{
  [ctx,p,errors]=await open(browser,base,opts,false);p.setDefaultTimeout(12000);await instrumentInk(p);
  stage='stack-open';const top=p.locator(stack+' .notice-stack-card-0');await top.waitFor({state:'visible'});
  if(w<=390)await top.tap();else await top.click();
  const m=await waitOpen(p);await finishDialog(p,'notice-stack-layer');
  stage='stack-ink';await settleInk(p);const first=await snapshot(p,theme);await checkWithTrace(p,first,side,theme,'stack');
  stage='stack-close';await m.locator('.popup-close-btn').click();await finishDialog(p,'notice-modal-layer');
  stage='dashboard-open';const view=p.locator('.notice-card .btn-notice').nth(1);await view.scrollIntoViewIfNeeded();
  if(w<=390)await view.tap();else await view.click();await waitOpen(p);await settleInk(p);
  const manual=await snapshot(p,theme);await checkWithTrace(p,manual,side,theme,'manual-reopen');assert.deepEqual(manual.samples,first.samples);assert.deepEqual(manual.guide,first.guide);assert.deepEqual(manual.authoredGuide,first.authoredGuide);assert.deepEqual(manual.missingGuide,first.missingGuide);assert.deepEqual(manual.actualExtra,first.actualExtra);
  stage='shot';await p.locator(dialog+' .notice-modal-content').evaluate(e=>{e.scrollTop=0});const image=await take(p,[engine,w+'x'+h,theme,side].join('-'),w,h);
  stage='guide-crop';const crop=await p.locator(dialog+' #fixture-guide').screenshot({animations:'disabled',caret:'hide',scale:'css',timeout:15000});
  const cropSize=pngDimensions(crop);assert(cropSize[0]>=220&&cropSize[0]<=w&&cropSize[1]>=60&&cropSize[1]<=h);
  stage='theme-flip';const opposite=theme==='dark'?'light':'dark';
  const peer=await themePeer(ctx,p,base,theme);
  await switchThemeViaPeer(p,peer,opposite,1);
  await settleInk(p);const flipped=await snapshot(p,opposite);await checkWithTrace(p,flipped,side,opposite,'theme-flip');
  await switchThemeViaPeer(p,peer,theme,2);
  await settleInk(p);const returned=await snapshot(p,theme);await checkWithTrace(p,returned,side,theme,'theme-return');assert.deepEqual(returned.samples,manual.samples);assert.deepEqual(returned.guide,manual.guide);assert.deepEqual(returned.authoredGuide,manual.authoredGuide);assert.deepEqual(returned.missingGuide,manual.missingGuide);assert.deepEqual(returned.actualExtra,manual.actualExtra);
  await peer.close();
  stage='footer-close';await p.locator(dialog+' .popup-action-btn').click();await finishDialog(p,'notice-modal-layer');assert.deepEqual(errors,[]);
  return {image,crop,cropSize,manual,flipped,returned};
 }finally{if(ctx)await ctx.close()}
}
function visibleInk(s){return {fg:s.fg,bg:s.bg,contrast:s.contrast,visible:s.visible}}
function comparePhase(x,y,theme,phase){
 stage='before-after-'+phase;
 const equal=(field,a,b)=>{
  try{assert.deepEqual(a,b)}catch(e){console.log('HARK_NOTICE_COMPARE '+JSON.stringify({...where,theme,comparePhase:phase,field,before:a,after:b}));throw e;}
 };
 for(const k of ['headerInk','headerColor','closeColor','buttonColor','closeBox','actionBox','structure'])equal(k,x[k],y[k]);
 if(!(Math.abs(x.modalBox[0]-y.modalBox[0])<=1&&Math.abs(x.modalBox[1]-y.modalBox[1])<=1)){
  console.log('HARK_NOTICE_COMPARE '+JSON.stringify({...where,theme,comparePhase:phase,field:'modalBox',before:x.modalBox,after:y.modalBox}));assert.fail('modal geometry');
 }
 // The existing white ink repair, dark ink behavior and intact authored panel must remain identical.
 equal('oldInk',x.samples.map(visibleInk),y.samples.map(visibleInk));
 equal('authoredGuide',x.authoredGuide,y.authoredGuide);
 equal('missingGuide',x.missingGuide,y.missingGuide);
 equal('outsideGuide',x.actualExtra.outside,y.actualExtra.outside);
 equal('outerPaint',x.actualExtra.outer,y.actualExtra.outer);
 for(const key of ['neighborBar','authoredBar','missingBar'])equal(key,x.actualExtra[key],y.actualExtra[key]);
 for(const key of ['width','radius','padding','margin','titleGap','listMargin'])equal('guideLayout'+key,x.guide[key],y.guide[key]);
 equal('authorMarkers',y.lifecycle.targets.map(t=>t.authorMarkerExact),[1,1,1,1,1]);
 if(theme==='dark')equal('candidateDarkOriginalNormal',y.lifecycle.targets[2].inlineAuthoredExact,1);

}
function relation(a,b,theme){
 comparePhase(a.manual,b.manual,theme,'manual');
 comparePhase(a.flipped,b.flipped,theme==='dark'?'light':'dark','theme-flip');
 comparePhase(a.returned,b.returned,theme,'theme-return');
}
function pngDimensions(b){
 assert(b.length>500&&b.length<=8388608&&b.subarray(0,8).toString('hex')==='89504e470d0a1a0a');
 return [b.readUInt32BE(16),b.readUInt32BE(20)];
}
async function pairCrop(browser,engine,w,h,theme,a,b){
 const [aw,ah]=a.cropSize,[bw,bh]=b.cropSize,wide=aw+bw+24,tall=Math.max(ah,bh)+80;
 assert(Math.abs(aw-bw)<=1&&Math.abs(ah-bh)<=1);
 const ctx=await browser.newContext({viewport:{width:wide,height:tall},deviceScaleFactor:1,serviceWorkers:'block'});
 try{
  await ctx.route('**/*',r=>r.abort());const p=await ctx.newPage(),data=x=>'data:image/png;base64,'+x.toString('base64');
  await p.setContent('<!doctype html><meta charset=utf-8><style>body{margin:0;background:#e9edf3;font:14px sans-serif;color:#172b4a}.title{height:40px;padding-left:10px;line-height:40px;font-weight:600}.row{display:flex;gap:24px}.label{height:40px;line-height:40px;font-size:15px;padding-left:10px}img{display:block}</style><div class=title>Guide close-up | unscaled browser crops | '+engine+' '+w+'x'+h+' '+theme+'</div><div class=row><section><div class=label>BEFORE: production source</div><img width="'+aw+'" height="'+ah+'" src="'+data(a.crop)+'"></section><section><div class=label>AFTER: guide + heading accent</div><img width="'+bw+'" height="'+bh+'" src="'+data(b.crop)+'"></section></div>',{waitUntil:'load'});
  await p.evaluate(()=>Promise.all([...document.images].map(x=>x.decode())));
  await take(p,[engine,w+'x'+h,theme,'guide-closeup'].join('-'),wide,tall);
  return {before:[aw,ah],after:[bw,bh],comparison:[wide,tall]};
 }finally{await ctx.close()}
}
async function pair(browser,engine,w,h,theme,pre,post){
 const wide=2*w+24,tall=h+80,c=await browser.newContext({viewport:{width:wide,height:tall},deviceScaleFactor:1,serviceWorkers:'block'});
 try{
  await c.route('**/*',r=>r.abort());const p=await c.newPage(),data=x=>'data:image/png;base64,'+x.toString('base64');
  await p.setContent('<!doctype html><meta charset=utf-8><style>body{margin:0;background:#e9edf3;font:22px sans-serif;color:#172b4a}.title{height:40px;padding-left:10px;line-height:40px;font-weight:600}.row{display:flex;gap:24px}.label{height:40px;line-height:40px;font-size:20px;padding-left:10px}img{display:block;width:'+w+'px;height:'+h+'px}</style><div class=title>EZ Announcement | synthetic historical two-style cascade | '+engine+' '+w+'x'+h+' '+theme+'</div><div class=row><section><div class=label>BEFORE: production source</div><img src="'+data(pre)+'"></section><section><div class=label>AFTER: guide panel + heading accent</div><img src="'+data(post)+'"></section></div>',{waitUntil:'load'});
  await p.evaluate(()=>Promise.all([...document.images].map(x=>x.decode())));await take(p,[engine,w+'x'+h,theme,'comparison'].join('-'),wide,tall);
 }finally{await c.close()}
}
(async()=>{
 assert(!fs.existsSync(OUT));fs.mkdirSync(OUT,{mode:0o700});
 const before=await serve(path.join(runner,'shop-period-before')),after=await serve(path.join(runner,'shop-period-after')),rows=[];
 try{for(const engine of ['chromium','webkit']){
   stage='browser';const browser=await ({chromium,webkit}[engine]).launch();
   try{for(const [w,h] of defs)for(const theme of themes){
    const a=await selectStack(browser,before.base,'before',engine,w,h,theme),b=await selectStack(browser,after.base,'after',engine,w,h,theme);
    relation(a,b,theme);stage='pair';await pair(browser,engine,w,h,theme,a.image,b.image);stage='guide-pair';const cropDimensions=await pairCrop(browser,engine,w,h,theme,a,b);
    const row={engine,w,h,theme,before:a.manual.samples.map(s=>({fg:s.fg,bg:s.bg,contrast:s.contrast})),after:b.manual.samples.map(s=>({fg:s.fg,bg:s.bg,contrast:s.contrast})),stackPath:1,dashboardPath:1,themeRoundtrip:1,closePaths:2,linkImage:1,noOverflow:1,modalBox:a.manual.modalBox,headerContrast:a.manual.headerInk,darkVisualExact:1,authoredIntegrity:1,normalDarkInlineExact:1,runtimeThemeEvents:2,runtimeThemeComplete:1,guideBefore:a.manual.guide,guideAfter:b.manual.guide,authoredBefore:a.manual.authoredGuide,authoredAfter:b.manual.authoredGuide,missingBefore:a.manual.missingGuide,missingAfter:b.manual.missingGuide,extraBefore:a.manual.actualExtra,extraAfter:b.manual.actualExtra,cropDimensions};
    console.log('HARK_NOTICE_CASE '+JSON.stringify(row));rows.push(row);
   }}finally{await browser.close()}
  }}finally{await before.close();await after.close()}
 assert.equal(rows.length,8);
 const names=[];for(const e of ['chromium','webkit'])for(const [w,h] of defs)for(const t of themes)for(const side of ['before','after','comparison','guide-closeup'])names.push([e,w+'x'+h,t,side].join('-')+'.png');names.sort();
 assert.deepEqual(fs.readdirSync(OUT).sort(),names);
 fs.writeFileSync(path.join(OUT,'receipt.json'),JSON.stringify({source,rows,screenshots:names.length,synthetic:true,sourceDiffPaths:1,deployed:false,production:false},null,2)+'\n',{mode:0o600});
 console.log('HARK_NOTICE_INK_PREVIEW rows=8 screenshots=32 synthetic=1 deployed=0 production=0');
})().catch(e=>{const kind=e?.name==='TimeoutError'?'timeout':e?.code==='ERR_ASSERTION'?'assert':e instanceof TypeError?'type':'other';console.error('HARK_NOTICE_BLOCKED '+stage+' '+kind+' '+JSON.stringify(where));process.exitCode=1;});
