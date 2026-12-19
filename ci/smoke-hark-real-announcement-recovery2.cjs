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
const A = { id: 71001, title: '感恩节·感恩有你', content: '<p>演示正文，只验证详情滚动及关闭。</p>', created_at: Date.UTC(2026,10,26,4)/1000, tags: ['弹窗'], sort: 2 };
const B = { id: 71002, title: '特殊时期说明&对应措施', content: '<p>演示正文，只验证详情滚动及关闭。</p>', created_at: Date.UTC(2026,6,25,4)/1000, tags: ['弹窗'], sort: 1 };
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

async function serve() {
  if (online) {
    assert.equal(process.env.NOTICE_BASE_URL, demourl);
    return { base: demourl, close: () => {} };
  }
  assert(!process.env.NOTICE_BASE_URL, 'offline is local dist only');
  const root = path.resolve('dist');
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
  const page = await ctx.newPage();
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
    assert.deepEqual(errors,[]);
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
    const chars=[];let miss=0,points=0;
    for(const node of nodes)for(let n=0;n<node.textContent.length;n++){
      const r=new Range(); r.setStart(node,n);r.setEnd(node,n+1);
      const box=r.getBoundingClientRect();
      if(!box.width||!box.height||node.textContent[n].trim()==='')continue;
      let hits=0;
      for(const [px,py] of [[.5,.5],[.22,.5],[.78,.5],[.5,.24],[.5,.76]]){
        const t=document.elementFromPoint(box.x+box.width*px,box.y+box.height*py);
        if (t?.closest('.'+part.className)===part&&t.closest('.notice-stack-card')===c)hits++;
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
    return {text:part.textContent.trim(),bounds:round(b),chars,points,miss,rectHit,lines:range.length,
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
  for(const [width,height] of [[320,700],[390,844],[430,932],[820,1180],[1440,900]])for(const theme of ['dark','light']){
   const touch=width<=640;
   const [ctx,p]=await open(b,site.base,{fixtureInitialTheme:theme,fixtureEntrySearch:'christmas=1',fixtureDetailsArticle:article,
     viewport:{width,height},colorScheme:theme,hasTouch:touch,isMobile:touch,reducedMotion:'no-preference'});
   try{
    console.log('HARK_RECOVERY_REBOUND '+JSON.stringify({engine:by,width,height,theme,phase:'start-case'}));
    const stack=p.locator(STACK);
    await p.waitForFunction(t=>document.documentElement.dataset.theme===t&&!document.body.classList.contains('theme-switching'),theme);
    await p.waitForTimeout(400);
    const idle=await stack.evaluate(snapshot);
    console.log(JSON.stringify({by,width,height,theme,phase:'idle',...idle}));
    if(process.env.IMAGE_OUTPUT&&(width===390||width===1440||width===430))await p.screenshot({path:path.join(screenshotDir,`real-notice-${by}-${width}x${height}-${theme}.png`)});
    assert(safe(idle),JSON.stringify({badIdle:idle}));
    const legacy=await stack.evaluate(el=>[...el.querySelectorAll('.notice-stack-card')].map(c=>{
      const css=getComputedStyle(c),m=c.querySelector('.notice-stack-media'),meta=c.querySelector('.notice-stack-meta');
      return {height:c.offsetHeight,media:m.offsetHeight,metaWidth:meta.offsetWidth,parentWidth:c.clientWidth,
        metaLeft:meta.offsetLeft,cardPad:parseFloat(css.paddingLeft),titleFont:getComputedStyle(c.querySelector('.notice-stack-title')).fontSize};
    }));
    assert(legacy.every(x=>x.media===(width<=768?100:130)&&x.cardPad===8&&x.titleFont==='14px'&&x.metaWidth>=x.parentWidth-16&&x.height-x.media<100),JSON.stringify({wrongLegacy:legacy}));
    if(width>=390)assert(idle.cards.every(c=>c.title.lines===1),'historical real titles fit on one line at this viewport');
    assert.deepEqual(idle.cards.map(c=>c.z),[2,1],'old front/back layers');

    assert.deepEqual(idle.cards.map(c=>c.title.text),[A.title,B.title]);
    assert.deepEqual(idle.cards.map(c=>c.date.text),['2026/11/26','2026/7/25']);
    assert(idle.intersection.every(x=>x>0)&&idle.cards[0].tilt<0&&idle.cards[1].tilt>0&&idle.cards[0].z>idle.cards[1].z);
    const selected=theme==='dark'?1:0, card=stack.locator('.notice-stack-card').nth(selected), title=card.locator('.notice-stack-title');
    const x=await title.evaluate(e=>{const r=e.getBoundingClientRect();return {x:r.x+r.width*.56,y:r.y+r.height*.6}});
    if(!touch){
      await p.mouse.move(x.x,x.y);
      await p.waitForTimeout(260);
      const hover=await stack.evaluate(snapshot);
      assert(safe(hover),JSON.stringify({badHover:hover}));
      console.log(JSON.stringify({by,width,height,theme,phase:'hover',...hover}));
      await p.mouse.down();
    }else if(by==='chromium'){
      const sess=await ctx.newCDPSession(p);
      await sess.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:x.x,y:x.y}]});
      p._realFixtureTouch=sess;
    }
    if(!touch||by==='chromium'){
      await card.waitFor({state:'visible'});
      const id=selected;
      await p.waitForFunction(i=>{
        const c=document.querySelector('dialog[open] .notice-stack-card-'+i);
        if(!c?.hasAttribute('data-notice-pressed'))return false;
        const m=new DOMMatrixReadOnly(getComputedStyle(c).transform);return Math.hypot(m.m11,m.m12,m.m13)<.995&&m.m42>0&&Math.abs(m.m13)+Math.abs(m.m23)>0.001;
      },id,{timeout:2500});
      const held=await stack.evaluate(snapshot);
      assert(safe(held),JSON.stringify({badHeld:held}));
      console.log(JSON.stringify({by,width,height,theme,phase:'pressed',...held}));
      if(process.env.IMAGE_OUTPUT&&width===390&&theme==='dark')await p.screenshot({path:path.join(screenshotDir,`real-notice-${by}-390x844-dark-pressed.png`)});

      const optics=()=>card.evaluate(e=>{
        const css=getComputedStyle(e), matrix=new DOMMatrixReadOnly(css.transform), glow=getComputedStyle(e,'::after');
        return {layout:[e.offsetLeft,e.offsetTop,e.offsetWidth,e.offsetHeight,+css.zIndex],
          depth:Math.abs(matrix.m13)+Math.abs(matrix.m23),matrix:css.transform,
          light:glow.backgroundImage,shadow:glow.boxShadow,active:e.hasAttribute('data-notice-press-optics')};
      });
      const atPress=await optics();
      assert(atPress.active&&atPress.depth>.001&&atPress.light.includes('radial-gradient'),'press needs real depth and point light');
      const shift=await title.evaluate((e,start)=>start.x>e.getBoundingClientRect().left+e.getBoundingClientRect().width/2?-1:1,x);
      const move=async delta=>{if(!touch) await p.mouse.move(x.x+shift*delta,x.y,{steps:2});else
        await p._realFixtureTouch.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x.x+shift*delta,y:x.y}]});};
      for(const d of [6,18]){
        const before=await optics();
        await move(d);
        await p.waitForFunction(({i,before})=>{
          const e=document.querySelector('dialog[open] .notice-stack-card-'+i),css=e&&getComputedStyle(e),glow=e&&getComputedStyle(e,'::after');
          return !!e?.hasAttribute('data-notice-press-optics')&&css.transform!==before.matrix&&glow.backgroundImage!==before.light&&glow.boxShadow!==before.shadow;
        },{i:id,before},{timeout:2500});
        const a=await optics();
        assert(a.depth>.001,'moving card must stay in 3D');
        assert.deepEqual(a.layout,atPress.layout,'follow must not alter the old layout');
      }
      if(!touch)await p.mouse.up();else await p._realFixtureTouch.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
      await p.waitForFunction(i=>{
        const e=document.querySelector('dialog[open] .notice-stack-card-'+i);
        if(!e||e.hasAttribute('data-notice-press-optics'))return false;
        return new DOMMatrixReadOnly(getComputedStyle(e).transform).is2D;
      },id,{timeout:2500});
      assert.deepEqual((await optics()).layout,atPress.layout);
      console.log(JSON.stringify({by,width,height,theme,phase:'press-follow-release',motion:[6,18],layout:atPress.layout}));
      assert.equal(await p.locator(DETAILS).count(),0);
    }
    console.log('HARK_RECOVERY_REBOUND '+JSON.stringify({engine:by,width,height,theme,phase:'armed-tap-release-observer'}));
    await p.evaluate(s=>{
      const f=Function('return ('+s+')')(), arr=[];window.__noticeVisibilityFrames=arr;
      const stats=window.__harkReboundProof={down:0,up:0,click:0,attr:0,raf:0,visible:0};
      let queued=0,finished=false;
      const get=()=>document.querySelector('dialog[open] .notice-stack--tactile');
      function next(){
        queued=0;stats.raf++;
        const stack=get();
        if(!stack){if(stats.click)finished=true;return;}
        const active=stack.querySelector('[data-notice-releasing]');
        if(active){arr.push({phase:active.dataset.noticeReleasing,value:f(stack)});stats.visible++;}
        schedule();
      }
      function schedule(){if(!queued&&!finished)queued=requestAnimationFrame(next);}
      for(const ty of ['pointerdown','pointerup','click'])document.addEventListener(ty,event=>{
        if(!event.isTrusted||!event.target.closest('.notice-stack-card'))return;
        if(ty==='pointerdown')stats.down=performance.now();
        if(ty==='pointerup')stats.up=performance.now();
        if(ty==='click')stats.click=performance.now();
        schedule();
      },true);
      new MutationObserver(records=>{
        if(records.some(r=>r.target.matches('.notice-stack-card'))){stats.attr++;schedule();}
      }).observe(document.body,{subtree:true,attributes:true,attributeFilter:['data-notice-releasing']});
      schedule();
    },snapshot.toString());
    if(touch)await title.tap();else await title.click();
    const details=p.locator(DETAILS);await details.waitFor({state:'visible',timeout:7000});
    assert.equal(await details.innerText(),selected?B.title:A.title);
    const frames=await p.evaluate(()=>window.__noticeVisibilityFrames||[]);
    const proof=await p.evaluate(()=>window.__harkReboundProof);
    console.log('HARK_RECOVERY_REBOUND '+JSON.stringify({engine:by,width,height,theme,proof,frames:frames.length,result:frames.length?'observed':'missing'}));
    assert(proof.down>0&&proof.up>=proof.down,'no trusted input for notice detail');
    assert(frames.length>0,'no actual release frame');
    const nonSafe=frames.find(f=>!safe(f.value));assert(!nonSafe,JSON.stringify({badRebound:nonSafe}));
    const pane=p.locator('dialog[open].notice-modal-layer .notice-modal-content');
    const scroll=await pane.evaluate(e=>{e.scrollTop=500;return e.scrollTop});assert(scroll>0);
    const close=p.locator('dialog[open].notice-modal-layer .popup-action-btn');
    if(touch)await close.tap();else await close.click();await details.waitFor({state:'hidden'});
    console.log(JSON.stringify({by,width,height,theme,phase:'done',rebound:[frames.filter(x=>x.phase==='peak').length,frames.filter(x=>x.phase==='settle').length],details: true,scroll,close:true}));
   }catch(error){console.error(JSON.stringify({by,width,height,theme,error:error.message}));process.exitCode=1;}
   finally{await ctx.close()}
  }
  }finally{await b.close()}
 }finally{await site.close()}
};
main().catch(e=>{console.error(e);process.exitCode=1});
