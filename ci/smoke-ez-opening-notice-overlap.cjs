const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const crypto = require('node:crypto');
const { chromium, webkit } = require(process.env.NOTICE_PLAYWRIGHT ||
  path.join(process.env.RUNNER_TEMP, 'ez-faq-playwright/node_modules/playwright'));

const STACK = 'dialog[open].notice-stack-layer .notice-stack--tactile';
const DETAILS = 'dialog[open].notice-modal-layer .popup-title';
const A = { id: 71001, title: '第一条公告信息标题必须完整显示：包括使用说明、更新提醒、账户与帮助中心入口', content: '<p>Fixture A</p>', created_at: 1797000000, tags: ['弹窗'], sort: 2 };
const B = { id: 71002, title: '第二条公告信息标题不被遮挡：请先阅读迁移操作以及服务更新说明后再继续', content: '<p>Fixture B</p>', created_at: 1797000001, tags: ['弹窗'], sort: 1 };
const online = process.env.NOTICE_ONLINE === '1';
const SUB = 'https://subscription-fixture.example.test/example-config';

// Use the already-public browser transport codec defined by the existing DEMO
// smoke harness, not deployment secrets or real credentials. Never emit it.
const workflow = fs.readFileSync(process.env.NOTICE_DEPLOY_WORKFLOW, 'utf8');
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

// Gives Chromium/WebKit a fresh loopback origin; same-origin static bytes and all
// API requests above are served by route.fulfill, never by an external service.
async function serve() {
  const server=http.createServer((req,res)=>res.writeHead(404).end());
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  return {base:`http://127.0.0.1:${server.address().port}`,close:()=>new Promise(r=>server.close(r))};
}
async function open(browser, base, opts, imports = false) {
  const { fixtureEntrySearch, fixtureDetailsArticle, fixtureInitialTheme, fixtureVoucherCredits=0, ...browserOptions } = opts;
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale:'zh-CN', serviceWorkers:'block', ...browserOptions });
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
      if (u.origin !== base || req.method() !== 'GET') return route.abort();
      const disk=path.resolve('dist');
      const f=path.resolve(disk,'.'+(u.pathname==='/'?'/index.html':u.pathname));
      if(!f.startsWith(disk+path.sep)||!fs.existsSync(f)||!fs.statSync(f).isFile())return route.fulfill({status:404});
      const mime={'.html':'text/html','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.json':'application/json','.woff2':'font/woff2'};
      return route.fulfill({status:200,path:f,contentType:mime[path.extname(f)]||'application/octet-stream'});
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
    // Seed anonymous synthetic app state, not a real account. The inherited
    // sg-prod-notice-verified fixture retains the actual synthetic login flow.
    await page.addInitScript(()=>{
      localStorage.setItem('token','notice-fixture');
      localStorage.setItem('auth_data','Bearer notice-fixture-not-a-real-secret');
    });
    await page.goto(base+'/?'+fixtureEntrySearch+'#/dashboard',{waitUntil:'domcontentloaded',timeout:25000});
    await page.waitForURL(/#\/dashboard(?:\?|$)/,{timeout:20000});
    assert.equal(new URL(page.url()).search,'?'+fixtureEntrySearch);
    if (!imports) {
      await page.locator(STACK+' .notice-stack-card-1').waitFor({state:'visible'});
      assert(servedNotices > 0, 'actual app must get both notices from its normal endpoint');
    }
    assert.deepEqual(errors,[]);
    return [ctx,page];
  } catch (e) { await ctx.close(); throw e; }
}

assert(!online, 'this popup test accepts anonymous fixture state only');
const ARTICLE=('<p>'+('公告滚动内容，关闭按钮保持可见。'.repeat(9))+'</p>').repeat(32);
const sample=deck=>{
 const cards=[...deck.querySelectorAll('.notice-stack-card')];
 const boxes=cards.map(c=>c.getBoundingClientRect());
 const clip=deck.getBoundingClientRect();
 const xlo=Math.max(clip.left,0,...boxes.map(r=>r.left));
 const xhi=Math.min(clip.right,innerWidth,...boxes.map(r=>r.right));
 const ylo=Math.max(clip.top,0,...boxes.map(r=>r.top));
 const yhi=Math.min(clip.bottom,innerHeight,...boxes.map(r=>r.bottom));
 let paintedOverlap=0, overlapRows=0;
 for(let y=ylo+3;y<yhi-2;y+=4){
   const xs=[];
   for(let x=xlo+3;x<xhi-2;x+=3){
    const at=[...new Set(document.elementsFromPoint(x,y).map(e=>e.closest('.notice-stack-card')).filter(Boolean))];
    if(at[0]===cards[0]&&at.includes(cards[1]))xs.push(x);
   }
   if(xs.length>=2){paintedOverlap=Math.max(paintedOverlap,xs.at(-1)-xs[0]);overlapRows++;}
 }
 const titles=cards.map(card=>{
   const title=card.querySelector('.notice-stack-title');
   const cta=card.querySelector('.notice-stack-read');
   const range=new Range();range.selectNodeContents(title);
   const lines=[...range.getClientRects()].filter(r=>r.width>2);
   const at=(x,y,el)=>document.elementFromPoint(x,y)?.closest(el===title?'.notice-stack-title':'.notice-stack-read')===el;
   // A whole rotated line gives an axis-aligned bounding box whose corner
   // can be outside the projected text. Probe each real grapheme's center,
   // not those false corner points. This still fails any covered glyph.
   const chars=[];
   const walker=document.createTreeWalker(title,NodeFilter.SHOW_TEXT);
   const segmenter=new Intl.Segmenter('zh-CN',{granularity:'grapheme'});
   for(let node; (node=walker.nextNode());){
    for(const {segment,index} of segmenter.segment(node.data)){
     if(!segment.trim())continue;
     const g=new Range();g.setStart(node,index);g.setEnd(node,index+segment.length);
     for(const r of g.getClientRects()){
      if(r.width>1&&r.height>1)chars.push({hit:at(r.left+r.width*.5,r.top+r.height*.5,title),segment});
     }
    }
   }
   const misses=chars.filter(g=>!g.hit).map(g=>g.segment);
   const ctaRect=cta.getBoundingClientRect();
   const ctaMisses=[.28,.5,.72].filter(f=>!at(ctaRect.left+ctaRect.width*f,ctaRect.top+ctaRect.height*.53,cta)).length;
   const css=getComputedStyle(title), cs=getComputedStyle(card);
   return {title:title.textContent,lines:lines.length,titleChecks:chars.length,
     misses,ctaMisses,visibleHeight:title.clientHeight,scrollHeight:title.scrollHeight,
     clamp:css.webkitLineClamp,filter:cs.filter,opacity:Number(cs.opacity)};
 });
 return {paintedOverlap,overlapRows,frontLeft:boxes[0].left<boxes[1].left,
   frontHigher:boxes[0].top<boxes[1].top, titles};
};
function readable(s){
 assert.equal(s.titles.length,2);
 assert.deepEqual(s.titles.map(t=>t.title),[A.title,B.title]);
 assert(s.titles.every(t=>t.lines>=2&&t.titleChecks>=Array.from(t.title.replace(/\s/g,'')).length&&t.misses.length===0&&t.ctaMisses===0&&
   t.scrollHeight<=t.visibleHeight+1&&t.clamp==='none'&&t.filter==='none'&&t.opacity>=.40),
  'long title or CTA not fully readable and topmost '+JSON.stringify(s.titles));
}
function overlap(s){
 assert(s.paintedOverlap>=12&&s.overlapRows>=3&&s.frontLeft&&s.frontHigher,
  'old front-left cards need real painted overlap '+JSON.stringify(s));
}
const FINITE=el=>Promise.all(el.getAnimations({subtree:true}).filter(a=>
 a.effect?.getTiming().iterations!==Infinity).map(a=>a.finished.catch(()=>{})));
const ctaCenter=async cta=>cta.evaluate(e=>{
 const r=e.getBoundingClientRect(), q={x:r.left+r.width*.57,y:r.top+r.height*.58};
 if(document.elementFromPoint(q.x,q.y)?.closest('.notice-stack-read')!==e)throw Error('CTA not topmost');
 return q;
});
async function waitTilt(page,card,mode){
 const check=await page.waitForFunction(({sel,m})=>{
   const el=document.querySelector(sel);if(!el)return false;
   const st=getComputedStyle(el), matrix=new DOMMatrixReadOnly(st.transform);
   const att=m==='press'?'data-notice-pressed':m==='touch'?'data-notice-touch-tilt':'data-notice-hover';
   if(!el.hasAttribute(att))return false;
   const scale=Math.hypot(matrix.m11,matrix.m12,matrix.m13);
   if(m==='press'&&matchMedia('(pointer:coarse)').matches&&scale<.97&&matrix.m42>3)
      return [scale,matrix.m42];
   const gloss=getComputedStyle(el,'::before');
   if(!matrix.is2D&&Math.max(Math.abs(matrix.m13),Math.abs(matrix.m23))>.008&&
      (m==='press'||(Number(gloss.opacity)>.4&&gloss.pointerEvents==='none')))
       return [matrix.m13,matrix.m23,Number(gloss.opacity)];
   return false;
 },{sel:card,m:mode},{timeout:5000});
 return check.jsonValue();
}
(async()=>{
 const site=await serve(), only=process.env.EZ_NOTICE_OVERLAP_ENGINE;
 let count=0;
 try{
  assert(!only||['chromium','webkit'].includes(only),'bad local test selector');
  for(const [engine,pw] of [['chromium',chromium],['webkit',webkit]]){
   if(only&&only!==engine)continue;
   const b=await pw.launch(engine==='chromium'?{
     args:['--no-proxy-server','--disable-dev-shm-usage']}:{});
   try{
    for(const [width,height] of [[320,380],[390,844],[1440,900]]){
     const touch=width<=640;
     for(const theme of ['light','dark']){
      const [ctx,page]=await open(b,site.base,{fixtureInitialTheme:theme,fixtureEntrySearch:'christmas=1',
       fixtureDetailsArticle:ARTICLE,viewport:{width,height},hasTouch:touch,isMobile:touch,reducedMotion:'no-preference'});
      try{
       await page.waitForFunction(t=>document.documentElement.dataset.theme===t&&!document.body.classList.contains('theme-switching'),theme);
       const deck=page.locator(STACK), index=theme==='light'?0:1;
       const cardSel=STACK+' .notice-stack-card-'+index;
       const card=page.locator(cardSel), cta=card.locator('.notice-stack-read');
       await deck.evaluate(FINITE);
       const rest=await deck.evaluate(sample); overlap(rest);readable(rest);
       await cta.scrollIntoViewIfNeeded();
       let hover=[],pressed=[],moved=[],otherHoverOpacity=null;
       const center=await ctaCenter(cta);
       if(!touch){
        await page.mouse.move(center.x,center.y);
        hover=await waitTilt(page,cardSel,'hover');
        const active=await deck.evaluate(sample); overlap(active); readable(active);
        otherHoverOpacity=active.titles[1-index].opacity;
        await page.mouse.down();
        pressed=await waitTilt(page,cardSel,'press');
        readable(await deck.evaluate(sample));
        try{await page.mouse.move(center.x-22,center.y-18,{steps:6});}
        finally{await page.mouse.up();}
        assert.equal(await page.locator(DETAILS).count(),0,'mouse drag opened detail');
       }else if(engine==='chromium'&&width===390){
        const cdp=await ctx.newCDPSession(page);
        const send=(type,p)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:p?[{...p,id:1}]:[]});
        try{
         await send('touchStart',center);
         pressed=await waitTilt(page,cardSel,'press');
         readable(await deck.evaluate(sample));
         await send('touchMove',{x:center.x-28,y:center.y-4});
         moved=await waitTilt(page,cardSel,'touch');
         readable(await deck.evaluate(sample));
         await send('touchCancel');
        }finally{await cdp.detach();}
        assert.equal(await page.locator(DETAILS).count(),0,'touch drag/cancel opened detail');
       }
       await cta.scrollIntoViewIfNeeded();
       const ready=await ctaCenter(cta);
       if(touch)await page.touchscreen.tap(ready.x,ready.y);
       else await page.mouse.click(ready.x,ready.y);
       const detail=page.locator(DETAILS);await detail.waitFor({state:'visible',timeout:7000});
       assert.equal(await detail.innerText(),index?B.title:A.title);
       const pane=page.locator('dialog[open].notice-modal-layer .notice-modal-content');
       assert(await pane.evaluate(e=>{e.scrollTop=500;return e.scrollTop})>0,'long detail body no longer scrolls');
       const close=page.locator('dialog[open].notice-modal-layer .popup-action-btn');
       const pair=await close.evaluate(el=>{const s=document.createElement('span');s.style.backgroundColor='var(--theme-color)';el.append(s);const out=[getComputedStyle(s).backgroundColor,getComputedStyle(el).backgroundColor];s.remove();return out;});
       assert.equal(pair[0],pair[1]);
       if(touch)await close.tap();else await close.click();
       await detail.waitFor({state:'hidden'});
       assert(await page.locator('.dashboard-card.notice-card').isVisible(),'permanent card changed');
       count++;
       console.log(JSON.stringify({pass:true,engine,width,height,theme,overlapPx:rest.paintedOverlap,
        overlapRows:rest.overlapRows,lines:rest.titles.map(t=>t.lines),titleChecks:rest.titles.map(t=>t.titleChecks),
        hover,pressed,moved,otherHoverOpacity,notice:index+1,detail:'native open+scroll+themed close'}));
      }finally{await ctx.close();}
     }
    }
   }finally{await b.close();}
  }
  assert.equal(count,only?6:12);
 }finally{await site.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
