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
const A = { id: 71001, title: '节日快乐·神秘礼物', content: '<p>演示正文，只验证详情滚动及关闭。</p>', created_at: Date.UTC(2026,11,24,4)/1000, tags: ['弹窗'], sort: 2 };
const B = { id: 71002, title: '特殊时期说明&对应措施', content: '<p>演示正文，只验证详情滚动及关闭。</p>', created_at: Date.UTC(2026,6,25,4)/1000, tags: ['弹窗'], sort: 1 };
const seenKey = n => `hark_notice_seen_${n.id}_${n.created_at}`;
const online = process.env.NOTICE_ONLINE === '1';
const side=process.env.EZ_TILT_SIDE;
assert(['baseline','candidate'].includes(side));
const spec=side==='baseline'?{scale:.99,deg:6,glow:.24}:{scale:1.028,deg:7,glow:.18};
assert(/^[a-f0-9]{64}$/.test(process.env.EZ_TILT_INDEX_SHA256));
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

async function serve() {
  if (online) {
    assert.equal(process.env.NOTICE_BASE_URL, demourl);
    return { base: demourl, close: () => {} };
  }
  assert(!process.env.NOTICE_BASE_URL, 'offline is local dist only');
  const root = path.resolve(process.env.EZ_TILT_LOCAL_DIST || 'dist');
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
  const { fixtureEntrySearch, fixtureDetailsArticle, fixtureInitialTheme, fixtureVoucherCredits=0, ...browserOptions } = opts;
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', timezoneId:'Asia/Shanghai', ...browserOptions });
  let servedNotices = 0;
  const errors = [];
  if (fixtureInitialTheme) await ctx.addInitScript(theme=>localStorage.setItem('theme',theme),fixtureInitialTheme);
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
    if (endpoint === '/user/traffic-reset/use') { errors.push('fixture may not consume reset credits'); return route.abort(); }
    if (endpoint === '/passport/auth/login') data = { auth_data:'Bearer notice-fixture-not-a-real-secret', token:'notice-fixture', is_admin:0 };
    if (endpoint === '/user/getSubscribe') data = imports ?
      {plan_id:7, plan:{id:7,name:'Fixture Test Plan'}, u:fixtureVoucherCredits?1073741824:0,d:0,transfer_enable:1073741824000,expired_at:0,subscribe_url:SUB,allow_new_period:0} :
      {plan_id:null, u:0, d:0, transfer_enable:0, expired_at:0};
    if (endpoint === '/user/info') data = { id:42, email:'notice-fixture@example.test', plan_id:imports?7:null, balance:0, commission_balance:0, is_admin:0, traffic_reset:{available_credits:fixtureVoucherCredits} };
    if (endpoint === '/user/getStat') data = [0,0,0];
    if (endpoint === '/user/checkLogin') data = { is_login:true,is_admin:false };
    if (endpoint === '/guest/comm/config' || endpoint === '/user/comm/config') data = {
      currency: 'CNY', currency_symbol: '¥', is_email_verify: 0, is_invite_force: 0,
      email_whitelist_suffix: 0, is_recaptcha: 0, tos_url: ''
    };
    if (endpoint === '/user/notice/fetch') {
      data = imports ? [] : [A,B].map(n => fixtureDetailsArticle ? { ...n, content: fixtureDetailsArticle } : n);
      servedNotices++;
    }
    return route.fulfill({status:200,headers,body:JSON.stringify({data,total:data.length||0})});
  });
  const docs=[];ctx.on('response',r=>{const u=new URL(r.url());if(u.origin===base&&u.pathname==='/'&&r.request().resourceType()==='document')docs.push(r.body().then(b=>({status:r.status(),sha:crypto.createHash('sha256').update(b).digest('hex')})));});
  const page = await ctx.newPage();
  page.verifyTiltDocument=async()=>{assert(docs.length>0,'document request required');assert((await Promise.all(docs)).every(x=>x.status===200&&x.sha===process.env.EZ_TILT_INDEX_SHA256),'exact selected document');};
  try {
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
    assert.deepEqual(errors,[]);await page.verifyTiltDocument();
    return [ctx,page];
  } catch (e) { await ctx.close(); throw e; }
}




const article=('<p>'+('演示正文，只验证文章滚动与关闭。'.repeat(12))+'</p>').repeat(26);
const snapshot=e=>{
  const rgb=s=>String(s).match(/[0-9.]+/g)?.map(Number).slice(0,3);
  const lum=xs=>xs.reduce((n,v,i)=>n+[.2126,.7152,.0722][i]*(v/255<=.04045?v/255/12.92:((v/255+.055)/1.055)**2.4),0);
  const contrast=(fg,bg,alpha)=>{
    const a=lum(fg.map((v,i)=>v*alpha+bg[i]*(1-alpha))),b=lum(bg);
    return +(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
  };
  const measure=(part,c,bg)=>{
    const nodes=[...part.childNodes].filter(x=>x.nodeType===Node.TEXT_NODE);
    const round=s=>[s.x,s.y,s.width,s.height].map(x=>+x.toFixed(2));
    const chars=[];let miss=0,points=0,firstMiss=null;
    for(const node of nodes)for(let n=0;n<node.textContent.length;n++){
      const r=new Range(); r.setStart(node,n);r.setEnd(node,n+1);
      const box=r.getBoundingClientRect();
      if(!box.width||!box.height||node.textContent[n].trim()==='')continue;
      let hits=0,sample=0;
      for(const [px,py] of [[.5,.5],[.22,.5],[.78,.5],[.5,.24],[.5,.76]]){
        const t=document.elementFromPoint(box.x+box.width*px,box.y+box.height*py);
        if (t?.closest('.'+part.className)===part&&t.closest('.notice-stack-card')===c)hits++;
        else if(firstMiss===null){const hit=t?.closest('.notice-stack-card');const idx=hit?.classList.contains('notice-stack-card-0')?0:hit?.classList.contains('notice-stack-card-1')?1:-1;firstMiss=[+(box.x+box.width*px).toFixed(3),+(box.y+box.height*py).toFixed(3),idx,sample];}sample++;
      }
      chars.push({c:node.textContent[n],hits});
      points+=5;miss+=5-hits;
    }
    const b=part.getBoundingClientRect(), rectRange=new Range();rectRange.selectNodeContents(part);
    const range=[...rectRange.getClientRects()].filter(x=>x.width>2&&x.height>2);
    const rectHit=range.map(r=>[.1,.25,.5,.75,.9].map(px =>[.2,.5,.8].map(py=>{
      const t=document.elementFromPoint(r.x+r.width*px,r.y+r.height*py);
      return t?.closest('.'+part.className)===part&&t.closest('.notice-stack-card')===c;
    }).every(Boolean)).every(Boolean));
    const cs=getComputedStyle(part), cc=getComputedStyle(c);
    const at=rgb(cs.color), ratio=at&&bg?contrast(at,bg,Number(cs.opacity)*Number(cc.opacity)):null;
    return {text:part.textContent.trim(),bounds:round(b),chars,points,miss,firstMiss,rectHit,lines:range.length,
      borderWithin:range.every(x=>x.left>=0&&x.top>=0&&x.right<=innerWidth&&x.bottom<=innerHeight),
      unclipped:part.clientHeight+1>=part.scrollHeight,contrast:ratio?+ratio.toFixed(2):null};
  };
  const cards=[...e.querySelectorAll('.notice-stack-card')].map(c=>{
    const style=getComputedStyle(c),a=c.getBoundingClientRect(), bg=rgb(style.backgroundColor);
    const m=new DOMMatrixReadOnly(style.transform);
    return {bounds:[a.x,a.y,a.width,a.height].map(x=>+x.toFixed(2)),z:+style.zIndex,tilt:+(Math.atan2(m.b,m.a)*180/Math.PI).toFixed(2),
      title:measure(c.querySelector('.notice-stack-title'),c,bg),date:measure(c.querySelector('.notice-stack-date'),c,bg)};
  });
  const [a,b]=cards.map(x=>x.bounds);
  const intersection=[Math.max(0,Math.min(a[0]+a[2],b[0]+b[2])-Math.max(a[0],b[0])),Math.max(0,Math.min(a[1]+a[3],b[1]+b[3])-Math.max(a[1],b[1]))].map(x=>+x.toFixed(2));
  return {cards,intersection};
};
const safe=m=>m.cards.every(c=>[c.title,c.date].every(x=>x.miss===0&&x.points>0&&x.borderWithin&&x.unclipped&&x.contrast>=3.2));
const main=async()=>{
 const site=await serve(), by=process.env.ENGINE||'chromium';
 assert(['chromium','webkit'].includes(by), 'invalid engine');
 try{
  const b=await (by==='webkit'?webkit:chromium).launch();
  try{
  const rows=[],failures=[];
  const report=(width,height,theme,phase,id,metrics={})=>{failures.push({width,height,theme,phase,id,metrics});fs.writeFileSync(path.join(runner,'tilt-failure.json'),JSON.stringify({side,engine:by,failures}),{mode:0o600});};
  const num=x=>Number.isFinite(x)&&Math.abs(x)<=4096?+x.toFixed(3):null;
  const clearState=async el=>el.evaluate(e=>{const c=getComputedStyle(e),m=new DOMMatrixReadOnly(c.transform);const extra=axis=>c.boxSizing==='border-box'?0:axis.reduce((n,k)=>n+parseFloat(c[k]),0),bw=parseFloat(c.width)+extra(['paddingLeft','paddingRight','borderLeftWidth','borderRightWidth']),bh=parseFloat(c.height)+extra(['paddingTop','paddingBottom','borderTopWidth','borderBottomWidth']),o=c.transformOrigin.trim().split(/\s+/).slice(0,2).map((q,i)=>q.endsWith('%')?parseFloat(q)*(i?bh:bw)/100:parseFloat(q)),v=m.transformPoint(new DOMPoint(bw/2-o[0],bh/2-o[1],0,1)),orig={originX:o[0],originY:o[1],boxW:bw,boxH:bh,centerDx:o[0]+v.x/v.w-bw/2,centerDy:o[1]+v.y/v.w-bh/2};return {m41:m.m41,m42:m.m42,away:c.getPropertyValue('--hark-notice-press-away-x').trim(),...orig};});
  const clearMetric=v=>({m41:num(v.m41),m42:num(v.m42),awaySet:v.away!=='',awayPx:num(parseFloat(v.away)),originX:num(v.originX),originY:num(v.originY),boxW:num(v.boxW),boxH:num(v.boxH),centerDx:num(v.centerDx),centerDy:num(v.centerDy)});
  const clearExact=(v,x)=>Math.abs(v.m41-x)<.01&&v.away===(x===-4?'-4px':'');
  const originExact=(v,x)=>[v.originX,v.originY,v.boxW,v.boxH,v.centerDx,v.centerDy].every(Number.isFinite)&&v.boxW>0&&v.boxH>0&&Math.abs(v.originX-v.boxW*(x===-4?.25:.5))<.06&&Math.abs(v.originY-v.boxH*(x===-4?1:.5))<.06;
  const health=v=>Object.fromEntries(v.cards.flatMap((c,i)=>['title','date'].map(k=>[`${i}_${k}`,{miss:num(c[k].miss),points:num(c[k].points),border:c[k].borderWithin===true,clip:c[k].unclipped===true,contrast:num(c[k].contrast),firstMiss:Array.isArray(c[k].firstMiss)?c[k].firstMiss.map(num):null}])));
  for(const [width,height] of [[320,700],[390,844],[430,932],[820,1180],[1440,900]])for(const theme of ['dark','light']){
   const touch=width<=640;
   let ctx,p;try{[ctx,p]=await open(b,site.base,{fixtureInitialTheme:theme,fixtureEntrySearch:'christmas=1',fixtureDetailsArticle:article,
     viewport:{width,height},colorScheme:theme,hasTouch:touch,isMobile:touch,reducedMotion:'no-preference'});}catch(e){report(width,height,theme,'idle',101);throw e;}
   let phase='idle',step=102,metrics={};const mark=(id,data={})=>{step=id;metrics=data;};try{
    const stack=p.locator(STACK);
    mark(102);await p.waitForFunction(t=>document.documentElement.dataset.theme===t&&!document.body.classList.contains('theme-switching'),theme);
    await p.waitForTimeout(400);mark(103);
    const idle=await stack.evaluate(snapshot);
    console.log(JSON.stringify({by,width,height,theme,phase:'idle',...idle}));
    if(process.env.IMAGE_OUTPUT&&[390,430,1440].includes(width))await p.screenshot({path:path.join(screenshotDir,`${side}-${by}-${width}x${height}-${theme}-idle.png`)});
    mark(104,health(idle));assert(safe(idle),JSON.stringify({badIdle:idle}));
    mark(105);const legacy=await stack.evaluate(el=>[...el.querySelectorAll('.notice-stack-card')].map(c=>{
      const css=getComputedStyle(c),m=c.querySelector('.notice-stack-media'),meta=c.querySelector('.notice-stack-meta');
      return {height:c.offsetHeight,media:m.offsetHeight,metaWidth:meta.offsetWidth,parentWidth:c.clientWidth,
        metaLeft:meta.offsetLeft,cardPad:parseFloat(css.paddingLeft),titleFont:getComputedStyle(c.querySelector('.notice-stack-title')).fontSize};
    }));
    mark(106);assert(legacy.every(x=>x.media===(width<=768?100:130)&&x.cardPad===8&&x.titleFont==='14px'&&x.metaWidth>=x.parentWidth-16&&x.height-x.media<100),JSON.stringify({wrongLegacy:legacy}));
    mark(107);if(width>=390)assert(idle.cards.every(c=>c.title.lines===1),'historical real titles fit on one line at this viewport');
    mark(108);assert.deepEqual(idle.cards.map(c=>c.z),[2,1],'old front/back layers');

    mark(109);assert.deepEqual(idle.cards.map(c=>c.title.text),[A.title,B.title]);
    mark(110);assert.deepEqual(idle.cards.map(c=>c.date.text),['2026/12/24','2026/7/25']);
    mark(111);assert(idle.intersection.every(x=>x>0)&&idle.cards[0].tilt<0&&idle.cards[1].tilt>0&&idle.cards[0].z>idle.cards[1].z);
    for(const n of [0,1]){const v=await clearState(stack.locator('.notice-stack-card').nth(n));mark(112,{card:n,...clearMetric(v)});assert(clearExact(v,0),'idle clearance must not persist');assert(originExact(v,0),'idle origin must remain centered');}
    phase='native-hold';mark(201);const selected=theme==='dark'?1:0, card=stack.locator('.notice-stack-card').nth(selected), title=card.locator('.notice-stack-title');
    const capture=async phase=>{if(process.env.IMAGE_OUTPUT && [390,430,1440].includes(width))await p.screenshot({path:path.join(screenshotDir,`${side}-${by}-${width}x${height}-${theme}-${phase}.png`)});};
    const x=await title.evaluate(e=>{const r=e.getBoundingClientRect();return {x:r.x+r.width*.56,y:r.y+r.height*.6}});
    const peer=()=>stack.locator('.notice-stack-card').nth(1-selected).evaluate(e=>({matrix:getComputedStyle(e).transform,z:getComputedStyle(e).zIndex,layout:[e.offsetLeft,e.offsetTop,e.offsetWidth,e.offsetHeight]}));
    mark(202);const peerIdle=await peer();let hitBounds;
    const hit=()=>card.evaluate(e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.width,r.height]});
    const awayExpected=width<=768&&selected===0?-4:0,clearanceHold=[],originHold=[];
    const originRow=v=>[v.originX,v.originY,v.boxW,v.boxH,v.centerDx,v.centerDy];
    const expected=(xx,yy)=>{const [l,t,w,h]=hitBounds;return [-Math.max(-1,Math.min(1,(yy-t)/h*2-1))*spec.deg,Math.max(-1,Math.min(1,(xx-l)/w*2-1))*spec.deg]};
    if(!touch||by==='chromium')await p.evaluate(i=>{window.__holdWitness=null;document.addEventListener('pointerdown',e=>{const card=e.target.closest?.('.notice-stack-card-'+i);if(card&&!window.__holdWitness){const r=card.getBoundingClientRect();window.__holdWitness={trusted:e.isTrusted,touch:e.pointerType==='touch',mouse:e.pointerType==='mouse',xy:[e.clientX,e.clientY],bounds:[r.left,r.top,r.width,r.height]}}},{capture:true,passive:true});},selected);
    const actualWitness=async()=>{try{const q=await p.evaluate(()=>window.__holdWitness);if(!q||!Array.isArray(q.xy)||q.xy.length!==2||!Array.isArray(q.bounds)||q.bounds.length!==4)return {};return {trusted:q.trusted===true,touch:q.touch===true,mouse:q.mouse===true,actualX:num(q.xy[0]),actualY:num(q.xy[1]),actualBounds:q.bounds.map(num),plannedX:num(x.x),plannedY:num(x.y),plannedBounds:(hitBounds||[]).map(num)};}catch{return {};}};
    if(!touch){
      mark(203);await p.mouse.move(x.x,x.y);
      await p.waitForTimeout(260);
      const hover=await stack.evaluate(snapshot);
      mark(204,health(hover));assert(safe(hover),JSON.stringify({badHover:hover}));
      console.log(JSON.stringify({by,width,height,theme,phase:'hover',...hover}));
      mark(205);hitBounds=await hit();await p.mouse.down();
    }else if(by==='chromium'){
      mark(206);const sess=await ctx.newCDPSession(p);
      hitBounds=await hit();await sess.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:x.x,y:x.y}]});
      p._realFixtureTouch=sess;
    }
    if(!touch||by==='chromium'){
      mark(207);await card.waitFor({state:'visible'});
      const id=selected;
      mark(208);try{await p.waitForFunction(({i,scale})=>{
        const c=document.querySelector('dialog[open] .notice-stack-card-'+i);
        if(!c?.hasAttribute('data-notice-pressed'))return false;
        const m=new DOMMatrixReadOnly(getComputedStyle(c).transform);return Math.abs(Math.hypot(m.m11,m.m12,m.m13)-scale)<.004&&m.m42>0&&Math.abs(m.m13)+Math.abs(m.m23)>0.001;
      },{i:id,scale:spec.scale},{timeout:2500});}catch(e){try{const o=await card.evaluate(c=>{const m=new DOMMatrixReadOnly(getComputedStyle(c).transform);return {pressed:c.hasAttribute('data-notice-pressed'),scale:Math.hypot(m.m11,m.m12,m.m13),m42:m.m42,depth:Math.abs(m.m13)+Math.abs(m.m23)}});metrics={pressed:o.pressed,scale:num(o.scale),m42:num(o.m42),depth:num(o.depth),...await actualWitness()};}catch{}throw e;}
      mark(209);const held=await stack.evaluate(snapshot);
      mark(210,{...health(held),...await actualWitness()});assert(safe(held),JSON.stringify({badHeld:held}));
      console.log(JSON.stringify({by,width,height,theme,phase:'pressed',...held}));
      mark(211);await capture('pressed');

      const optics=()=>card.evaluate(e=>{
        const css=getComputedStyle(e), matrix=new DOMMatrixReadOnly(css.transform), glow=getComputedStyle(e,'::after'),c=css,m=matrix;const extra=axis=>c.boxSizing==='border-box'?0:axis.reduce((n,k)=>n+parseFloat(c[k]),0),bw=parseFloat(c.width)+extra(['paddingLeft','paddingRight','borderLeftWidth','borderRightWidth']),bh=parseFloat(c.height)+extra(['paddingTop','paddingBottom','borderTopWidth','borderBottomWidth']),o=c.transformOrigin.trim().split(/\s+/).slice(0,2).map((q,i)=>q.endsWith('%')?parseFloat(q)*(i?bh:bw)/100:parseFloat(q)),v=m.transformPoint(new DOMPoint(bw/2-o[0],bh/2-o[1],0,1)),orig={originX:o[0],originY:o[1],boxW:bw,boxH:bh,centerDx:o[0]+v.x/v.w-bw/2,centerDy:o[1]+v.y/v.w-bh/2};
        return {layout:[e.offsetLeft,e.offsetTop,e.offsetWidth,e.offsetHeight,+css.zIndex],
          depth:Math.abs(matrix.m13)+Math.abs(matrix.m23),scale:Math.hypot(matrix.m11,matrix.m12,matrix.m13),matrix:css.transform,
          rx:parseFloat(css.getPropertyValue('--notice-press-rx')),ry:parseFloat(css.getPropertyValue('--notice-press-ry')),m41:matrix.m41,m42:matrix.m42,away:css.getPropertyValue('--hark-notice-press-away-x').trim(),
          light:glow.backgroundImage,shadow:glow.boxShadow,active:e.hasAttribute('data-notice-press-optics'),...orig};
      });
      phase='hold-optics';mark(212);const atPress=await optics();
      const glowExact=a=>a.light.includes('radial-gradient')&&new RegExp('rgba\\(210,\\s*238,\\s*255,\\s*0?\\.'+Math.round(spec.glow*100)+'\\)').test(a.light);
      mark(213,{active:atPress.active,depth:num(atPress.depth),scale:num(atPress.scale),glow:glowExact(atPress)});assert(atPress.active&&atPress.depth>.001&&Math.abs(atPress.scale-spec.scale)<.004&&glowExact(atPress),'press needs exact approved depth/scale/point light');
      const [rx,ry]=expected(x.x,x.y);let actual=null;try{actual=await p.evaluate(()=>window.__holdWitness);}catch{}const am={plannedX:num(x.x),plannedY:num(x.y),plannedBounds:hitBounds.map(num),plannedErrX:num(atPress.rx-rx),plannedErrY:num(atPress.ry-ry),rx:num(atPress.rx),ry:num(atPress.ry)};if(actual&&actual.xy.length===2&&actual.bounds.length===4){const [ax,ay]=actual.xy,[al,at,aw,ah]=actual.bounds,clamp=q=>Math.max(-1,Math.min(1,q));Object.assign(am,{trusted:actual.trusted===true,touch:actual.touch===true,mouse:actual.mouse===true,actualX:num(ax),actualY:num(ay),actualBounds:actual.bounds.map(num),actualErrX:num(atPress.rx+clamp((ay-at)/ah*2-1)*spec.deg),actualErrY:num(atPress.ry-clamp((ax-al)/aw*2-1)*spec.deg)});}mark(214,am);assert(Math.abs(atPress.rx-rx)<.08&&Math.abs(atPress.ry-ry)<.08,'approved normalized press angle');mark(215);assert.deepEqual(await peer(),peerIdle,'peer unchanged during press');
      mark(228,{card:selected,...clearMetric(atPress)});assert(clearExact(atPress,awayExpected)&&Math.abs(atPress.m42-2)<.01,'exact held front clearance and unchanged vertical translation');assert(originExact(atPress,awayExpected),'exact active front pivot only');clearanceHold.push(atPress.m41);originHold.push(originRow(atPress));
      const peerClear=await clearState(stack.locator('.notice-stack-card').nth(1-selected));mark(231,{card:1-selected,...clearMetric(peerClear)});assert(clearExact(peerClear,0),'peer must not gain clearance displacement');assert(originExact(peerClear,0),'peer origin remains centered');
      const shift=await title.evaluate((e,start)=>start.x>e.getBoundingClientRect().left+e.getBoundingClientRect().width/2?-1:1,x);
      const move=async delta=>{if(!touch) await p.mouse.move(x.x+shift*delta,x.y,{steps:2});else
        await p._realFixtureTouch.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x.x+shift*delta,y:x.y}]});};
      phase='native-follow';for(const d of [6,18]){mark(216,{delta:d});
        const before=await optics();
        await move(d);
        mark(217,{delta:d});await p.waitForFunction(({i,before})=>{
          const e=document.querySelector('dialog[open] .notice-stack-card-'+i),css=e&&getComputedStyle(e),glow=e&&getComputedStyle(e,'::after');
          return !!e?.hasAttribute('data-notice-press-optics')&&css.transform!==before.matrix&&glow.backgroundImage!==before.light&&glow.boxShadow!==before.shadow;
        },{i:id,before},{timeout:2500});
        mark(218,{delta:d});const a=await optics();
        mark(219,{delta:d,depth:num(a.depth),scale:num(a.scale),glow:glowExact(a)});assert(a.depth>.001&&Math.abs(a.scale-spec.scale)<.004&&glowExact(a),'moving card must stay in exact 3D');
        const [rx,ry]=expected(x.x+shift*d,x.y);mark(220,{delta:d,plannedErrX:num(a.rx-rx),plannedErrY:num(a.ry-ry)});assert(Math.abs(a.rx-rx)<.08&&Math.abs(a.ry-ry)<.08,'approved normalized follow angle');mark(221,{delta:d});assert.deepEqual(await peer(),peerIdle,'peer unchanged during follow');mark(222,{delta:d});assert.deepEqual(a.layout,atPress.layout,'follow must not alter the old layout');mark(229,{delta:d,card:selected,...clearMetric(a)});assert(clearExact(a,awayExpected)&&Math.abs(a.m42-2)<.01,'exact clearance retained during native follow');assert(originExact(a,awayExpected),'active origin retained during native follow');clearanceHold.push(a.m41);originHold.push(originRow(a));mark(223,{delta:d});await capture('follow'+d);
      }
      phase='drag-reset';mark(224);if(!touch)await p.mouse.up();else await p._realFixtureTouch.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
      mark(225);await p.waitForFunction(i=>{
        const e=document.querySelector('dialog[open] .notice-stack-card-'+i);
        if(!e||e.hasAttribute('data-notice-press-optics'))return false;
        return new DOMMatrixReadOnly(getComputedStyle(e).transform).is2D;
      },id,{timeout:2500});
      mark(226);assert.deepEqual((await optics()).layout,atPress.layout);
      const afterClear=await clearState(card);mark(230,{card:selected,...clearMetric(afterClear)});assert(clearExact(afterClear,0),'clearance removed after reset');assert(originExact(afterClear,0),'origin recenters after reset');clearanceHold.push(afterClear.m41);originHold.push(originRow(afterClear));
      console.log(JSON.stringify({by,width,height,theme,phase:'press-follow-release',motion:[6,18],layout:atPress.layout}));
      mark(227);assert.equal(await p.locator(DETAILS).count(),0);
    }
    phase='tap-rebound';mark(301);await p.evaluate(s=>{
      const f=Function('return ('+s+')')(), arr=[];window.__noticeVisibilityFrames=arr;
      function next(){const stack=document.querySelector('dialog[open] .notice-stack--tactile');if(!stack)return;const active=stack.querySelector('[data-notice-releasing]');if(active)arr.push({phase:active.dataset.noticeReleasing,value:f(stack)});requestAnimationFrame(next)}
      requestAnimationFrame(next);
    },snapshot.toString());
    await p.evaluate(({i})=>{
      const record=[];window.__tiltNative=record;let initial;
      document.addEventListener('pointerdown',e=>{const card=e.target.closest?.('.notice-stack-card-'+i);if(card){const r=card.getBoundingClientRect();initial=[e.clientX,e.clientY,r.left,r.top,r.width,r.height]}},{capture:true,passive:true});
      for(const t of ['pointerdown','pointerup','pointercancel','click','animationend']) document.addEventListener(t,e=>{
        const card=e.target.closest?.('.notice-stack-card-'+i);if(!card||record.length>=64)return;
        const css=getComputedStyle(card),m=new DOMMatrixReadOnly(css.transform),g=getComputedStyle(card,'::after'),c=css;const extra=axis=>c.boxSizing==='border-box'?0:axis.reduce((n,k)=>n+parseFloat(c[k]),0),bw=parseFloat(c.width)+extra(['paddingLeft','paddingRight','borderLeftWidth','borderRightWidth']),bh=parseFloat(c.height)+extra(['paddingTop','paddingBottom','borderTopWidth','borderBottomWidth']),o=c.transformOrigin.trim().split(/\s+/).slice(0,2).map((q,i)=>q.endsWith('%')?parseFloat(q)*(i?bh:bw)/100:parseFloat(q)),v=m.transformPoint(new DOMPoint(bw/2-o[0],bh/2-o[1],0,1)),orig={originX:o[0],originY:o[1],boxW:bw,boxH:bh,centerDx:o[0]+v.x/v.w-bw/2,centerDy:o[1]+v.y/v.w-bh/2};
        record.push({initial,type:t,trusted:e.isTrusted,pointerType:e.pointerType||'',pressed:card.hasAttribute('data-notice-press-optics'),release:card.getAttribute('data-notice-releasing')||'',anim:e.animationName||'',scale:Math.hypot(m.m11,m.m12,m.m13),depth:Math.abs(m.m13)+Math.abs(m.m23),rx:parseFloat(css.getPropertyValue('--notice-press-rx')),ry:parseFloat(css.getPropertyValue('--notice-press-ry')),m41:m.m41,m42:m.m42,away:css.getPropertyValue('--hark-notice-press-away-x').trim(),glow:g.backgroundImage,...orig});
      },{passive:true});
    },{i:selected});
    mark(302);if(touch)await title.tap();else await title.click();
    mark(303);const details=p.locator(DETAILS);await details.waitFor({state:'visible',timeout:7000});
    mark(304);assert.equal(await details.innerText(),selected?B.title:A.title);mark(305);await p.verifyTiltDocument();mark(306);await capture('detail');
    phase='trusted-tap-optics';mark(307);const native=await p.evaluate(()=>window.__tiltNative||[]);
    const down=native.find(e=>e.type==='pointerdown'&&e.trusted&&e.pointerType===(touch?'touch':'mouse'));
    const up=native.find(e=>e.type==='pointerup'&&e.trusted&&e.pointerType===(touch?'touch':'mouse'));
    mark(308,{down:!!down,up:!!up,pressed:!!down?.pressed,depth:num(down?.depth),scale:num(down?.scale)});assert(down&&up&&down.pressed&&down.depth>.001&&Math.abs(down.scale-spec.scale)<.004,'trusted native press and optical response');
    mark(309);assert(Array.isArray(down.initial)&&down.initial.length===6);const [dx,dy,dl,dt,dw,dh]=down.initial;const clamp=x=>Math.max(-1,Math.min(1,x));assert(Math.abs(down.rx+clamp((dy-dt)/dh*2-1)*spec.deg)<.08&&Math.abs(down.ry-clamp((dx-dl)/dw*2-1)*spec.deg)<.08,'trusted touch uses approved angle, not merely an attribute');
    mark(310);assert(new RegExp('rgba\\(210,\\s*238,\\s*255,\\s*0?\\.'+Math.round(spec.glow*100)+'\\)').test(down.glow));
    mark(311);assert(!up.pressed&&up.release==='peak','native release clears optics and starts rebound');
    mark(319,{card:selected,...clearMetric(down)});assert(clearExact(down,awayExpected)&&Math.abs(down.m42-2)<.01,'trusted native tap has exact held clearance and vertical translation');assert(originExact(down,awayExpected),'trusted native tap exact active origin');
    mark(320,{card:selected,...clearMetric(up)});assert(clearExact(up,0),'trusted native release removed clearance');assert(originExact(up,0),'trusted release recenters origin');
    mark(312);assert(native.some(e=>e.type==='animationend'&&e.anim==='hark-notice-rebound-peak')&&native.some(e=>e.type==='animationend'&&e.anim==='hark-notice-rebound-settle'),'actual CSS peak and settle');
    const proof={side,engine:by,width,height,theme,expected:spec,native:touch?'trusted-touchscreen-tap':'trusted-mouse',drag:touch&&by==='webkit'?'not_available_in_playwright_webkit':'native-tested',downScale:down.scale,downDepth:down.depth,rx:down.rx,ry:down.ry,clearance:{expected:awayExpected,down:down.m41,downY:down.m42,up:up.m41,hold:clearanceHold},origin:{down:originRow(down),up:originRow(up),hold:originHold},peakAndSettle:true,exactDocument:true,peerUnchanged:!(touch&&by==='webkit'),layoutPreserved:true,trustedDown:true,trustedUp:true};
    rows.push(proof);
    phase='rebound-visibility';mark(313);const frames=await p.evaluate(()=>window.__noticeVisibilityFrames||[]);
    mark(314,{frames:num(frames.length)});assert(frames.length>0,'no actual release frame');
    const nonSafe=frames.find(f=>!safe(f.value));mark(315,nonSafe?health(nonSafe.value):{});assert(!nonSafe,JSON.stringify({badRebound:nonSafe}));proof.reboundFrames=[frames.filter(f=>f.phase==='peak').length,frames.filter(f=>f.phase==='settle').length];
    phase='detail-scroll-close';mark(316);const pane=p.locator('dialog[open].notice-modal-layer .notice-modal-content');
    mark(317);const scroll=await pane.evaluate(e=>{e.scrollTop=500;return e.scrollTop});assert(scroll>0);
    mark(318);const close=p.locator('dialog[open].notice-modal-layer .popup-action-btn');
    if(touch)await close.tap();else await close.click();await details.waitFor({state:'hidden'});
    console.log(JSON.stringify({by,width,height,theme,phase:'done',rebound:[frames.filter(x=>x.phase==='peak').length,frames.filter(x=>x.phase==='settle').length],details: true,scroll,close:true}));
   }catch(error){report(width,height,theme,phase,step,metrics);console.error(JSON.stringify({by,width,height,theme,error:error.message}));process.exitCode=1;}
   finally{await ctx.close()}
  }
  assert.equal(rows.length,10);const reduced=[];
  for(const [width,height] of [[390,844],[1440,900]])for(const theme of ['dark','light']){
    const touch=width<=640;let ctx,p;try{[ctx,p]=await open(b,site.base,{fixtureInitialTheme:theme,fixtureEntrySearch:'christmas=1',fixtureDetailsArticle:article,viewport:{width,height},colorScheme:theme,hasTouch:touch,isMobile:touch,reducedMotion:'reduce'});}catch(e){report(width,height,theme,'reduced',401);throw e;}
    let reducedStep=402,reducedMetrics={};try{
      const stack=p.locator(STACK),selected=theme==='dark'?1:0,title=stack.locator('.notice-stack-card').nth(selected).locator('.notice-stack-title');
      reducedStep=402;await p.waitForFunction(t=>document.documentElement.dataset.theme===t&&!document.body.classList.contains('theme-switching'),theme);
      reducedStep=403;await p.evaluate(i=>{
        window.__reducedTilt=[];window.__reducedCaptureCount=0;
        const captures=new WeakMap(),selector='.notice-stack-card-'+i;
        const getCard=e=>e.target.closest?.(selector);
        const read=(card,e,dialog)=>{
          const c=getComputedStyle(card),m=new DOMMatrixReadOnly(c.transform);const extra=axis=>c.boxSizing==='border-box'?0:axis.reduce((n,k)=>n+parseFloat(c[k]),0),bw=parseFloat(c.width)+extra(['paddingLeft','paddingRight','borderLeftWidth','borderRightWidth']),bh=parseFloat(c.height)+extra(['paddingTop','paddingBottom','borderTopWidth','borderBottomWidth']),o=c.transformOrigin.trim().split(/\s+/).slice(0,2).map((q,i)=>q.endsWith('%')?parseFloat(q)*(i?bh:bw)/100:parseFloat(q)),v=m.transformPoint(new DOMPoint(bw/2-o[0],bh/2-o[1],0,1)),orig={originX:o[0],originY:o[1],boxW:bw,boxH:bh,centerDx:o[0]+v.x/v.w-bw/2,centerDy:o[1]+v.y/v.w-bh/2};
          const rect=card.getBoundingClientRect(),rectCount=card.getClientRects().length;
          return {type:e.type,trusted:e.isTrusted,pointerType:e.pointerType||'',optics:card.hasAttribute('data-notice-press-optics'),release:card.hasAttribute('data-notice-releasing'),matrix:c.transform,m41:m.m41,away:c.getPropertyValue('--hark-notice-press-away-x').trim(),connected:card.isConnected,displayed:c.display!=='none',dialogOpen:dialog?.open===true,rectCount,rectW:rect.width,rectH:rect.height,...orig};
        };
        document.addEventListener('click',e=>{
          const card=getCard(e);if(!card)return;
          const dialog=card.closest('dialog.notice-stack-layer');
          captures.set(e,{card,dialog,value:read(card,e,dialog)});
          window.__reducedCaptureCount++;
        },{capture:true,passive:true});
        for(const t of ['pointerdown','pointerup','click'])document.addEventListener(t,e=>{
          const card=getCard(e);if(!card)return;
          const dialog=card.closest('dialog.notice-stack-layer'),value=read(card,e,dialog);
          const pre=t==='click'?captures.get(e):null;
          if(t==='click'){
            value.sameEventCard=!!pre&&pre.card===card&&pre.dialog===dialog&&!!dialog;
            value.capture=pre?.value||null;
            captures.delete(e);
          }
          window.__reducedTilt.push(value);
        },{passive:true});
      },selected);
      reducedStep=404;assert(safe(await stack.evaluate(snapshot)));
      reducedStep=405;if(touch)await title.tap();else await title.click();
      reducedStep=406;const details=p.locator(DETAILS);await details.waitFor({state:'visible',timeout:7000});await p.verifyTiltDocument();
      reducedStep=407;assert.equal(await details.innerText(),selected?B.title:A.title);
      reducedStep=408;const {events,captureCount}=await p.evaluate(()=>({events:window.__reducedTilt||[],captureCount:window.__reducedCaptureCount}));
      assert(events.some(e=>e.trusted&&e.type==='pointerdown'&&e.pointerType===(touch?'touch':'mouse'))&&events.every(e=>!e.optics&&!e.release),'reduced motion must suppress depth and rebound for trusted input');
      const reducedWitness=e=>e?{eventCode:{pointerdown:1,pointerup:2,click:3}[e.type]||0,connected:e.connected===true,displayed:e.displayed===true,trusted:e.trusted===true,touch:e.pointerType==='touch',mouse:e.pointerType==='mouse',...clearMetric(e)}:{};
      reducedStep=409;reducedMetrics=reducedWitness(events.find(e=>!clearExact(e,0)));assert(events.every(e=>clearExact(e,0)),'reduced motion has no clearance displacement');
      const visible=e=>e.connected===true&&e.displayed===true&&e.dialogOpen===true&&e.rectCount>0&&Number.isFinite(e.rectW)&&Number.isFinite(e.rectH)&&e.rectW>0&&e.rectH>0;
      const closed=e=>e.connected===true&&e.dialogOpen===false&&e.rectCount===0&&e.rectW===0&&e.rectH===0;
      const clicks=events.filter(e=>e.type==='click'),pointers=events.filter(e=>e.type==='pointerdown'||e.type==='pointerup');
      const captureOK=e=>e.sameEventCard===true&&e.trusted===true&&e.capture?.trusted===true&&e.capture.type==='click'&&visible(e.capture)&&!e.capture.optics&&!e.capture.release&&clearExact(e.capture,0)&&originExact(e.capture,0);
      const clickStateOK=e=>captureOK(e)&&(visible(e)||closed(e));
      reducedStep=411;reducedMetrics={captureCount:num(captureCount),clickCount:num(clicks.length),pointerCount:num(pointers.length),sameEventCard:clicks.every(e=>e.sameEventCard===true),captureVisible:clicks.every(e=>!!e.capture&&visible(e.capture)),captureCentered:clicks.every(e=>!!e.capture&&originExact(e.capture,0)),bubbleLifecycle:clicks.every(e=>visible(e)||closed(e))};
      assert(captureCount===1&&clicks.length===1&&pointers.some(e=>e.trusted&&e.type==='pointerdown')&&pointers.some(e=>e.trusted&&e.type==='pointerup')&&pointers.every(visible)&&clicks.every(clickStateOK),'reduced motion trusted same-click visible capture and strict rendered or closed-empty bubble lifecycle');
      const originWitness=e=>e.type==='click'&&closed(e)?e.capture:e;
      reducedStep=410;reducedMetrics=reducedWitness(events.find(e=>!originExact(originWitness(e),0)));assert(events.every(e=>originExact(originWitness(e),0)),'reduced motion origin remains centered');
      reduced.push({width,height,theme,trusted:true,noOptics:true,noRelease:true,noClearance:true,centeredOrigin:true,detail:true,clickLifecycle:{captureCount,clickCount:clicks.length,pointerCount:pointers.length,sameEventCard:true,visibleCapture:true,closedEmptyBubble:closed(clicks[0]),visibleBubble:visible(clicks[0]),captureOrigin:['originX','originY','boxW','boxH','centerDx','centerDy'].map(k=>clicks[0].capture[k]),bubbleOrigin:visible(clicks[0])?['originX','originY','boxW','boxH','centerDx','centerDy'].map(k=>clicks[0][k]):null}});
    }catch(e){report(width,height,theme,'reduced',reducedStep,reducedMetrics);throw e;}finally{await ctx.close()}
  }
  assert.equal(reduced.length,4);fs.writeFileSync(path.join(screenshotDir,'receipt.json'),JSON.stringify({side,engine:by,rows,reduced,syntheticFixture:true,physicalPhone:false,productWrites:0}),{mode:0o600});
  }finally{await b.close()}
 }finally{await site.close()}
};
main().catch(e=>{console.error(e);process.exitCode=1});
