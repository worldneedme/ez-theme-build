const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium, webkit } = require(path.join(process.env.RUNNER_TEMP, 'ez-faq-playwright/node_modules/playwright'));

const dist = path.resolve('dist');
const entry = fs.readFileSync(path.join(dist, 'index.html'), 'utf8');
const cssLinks = Array.from(entry.matchAll(/<link\b[^>]*href=["']([^"']+\.css)["'][^>]*>/gi), m => m[1]);
const assets = cssLinks.filter(p => !p.includes('://') && !p.startsWith('//')).map(p => path.join(dist, p.replace(/^\.?\//, '')));
const themeCss = fs.readdirSync(path.join(dist, 'static/css')).filter(p => p.endsWith('.css')).map(p => path.join(dist, 'static/css', p)).filter(p => fs.readFileSync(p, 'utf8').includes('.ez-tut-faq'));
const css = Array.from(new Set([...assets, ...themeCss])).map(p => fs.readFileSync(p, 'utf8')).join('\n').replace(/<\/style/gi, '<\\/style');
assert(css.includes('.ez-tut-faq'), 'compiled FAQ rules absent');

const moduleSource = fs.readFileSync('src/utils/faqMasonry.js','utf8');
const chunks = [];
function findJS(dir) {
  for (const e of fs.readdirSync(dir,{withFileTypes:true})) {
    const file = path.join(dir,e.name);
    if(e.isDirectory()) findJS(file);
    else if (/\.js$/.test(file)) chunks.push(file);
  }
}
findJS(dist);
assert(chunks.some(f => /DocDetail/i.test(path.basename(f)) && fs.readFileSync(f,'utf8').includes('data-ez-faq-masonry')),
  'Deployed DocDetail bundle must contain the real FAQ placement logic');

function near(a,b,label) {
  assert(Math.abs(a-b) <= 1.25, label+': '+a+' vs '+b);
}

const titles = ['Apple ID', 'App update', 'Connection', 'Shadowrocket', 'Website access', 'Mobile network'];
const lengths = [37,14,24,110,75,45];
const widths = [1200,1024,846,769,768,390];
async function snapshot(page,root,item) {
  return page.locator('.'+root).evaluate((el,itemClass)=>{
    const rect=el.getBoundingClientRect(), st=getComputedStyle(el);
    return {x:rect.x,y:rect.y,w:rect.width,h:rect.height,display:st.display,
      painted:el.hasAttribute('data-ez-faq-masonry'),
      columns:st.columnCount,
      cards:[...el.querySelectorAll(':scope > .'+itemClass)].map(c=>{
        const r=c.getBoundingClientRect(), s=getComputedStyle(c);
        const title=c.querySelector('p.font-bold'), last=c.lastElementChild;
        const contentBottom=last.getBoundingClientRect().bottom;
        const bottomEdge=parseFloat(s.paddingBottom)+parseFloat(s.borderBottomWidth);
        const topEdge=parseFloat(s.paddingTop)+parseFloat(s.borderTopWidth);
        const natural=c.lastElementChild.getBoundingClientRect().bottom-title.getBoundingClientRect().top+bottomEdge+topEdge;
        return {name:title.textContent,x:r.x,y:r.y,w:r.width,h:r.height,contentBottom,bottomEdge,natural,
          lane:c.getAttribute('data-ez-faq-lane'),avoid:s.breakInside,rects:c.getClientRects().length,
          scroll:c.scrollHeight,client:c.clientHeight};
      })};
  },item);
}
function check(g,two) {
  assert.deepEqual(g.cards.map(x=>x.name),titles,'all 6 titles in source order, including Shadowrocket at slot 4');
  assert.equal(g.painted,two);
  assert.equal(g.display,two?'block':'grid');
  assert.equal(g.columns,'auto');
  assert(g.cards.every(c=>c.avoid==='avoid'&&c.rects===1&&c.w>0&&c.h>0&&c.scroll<=c.client+1),'cards must not split or clip');
  assert(new Set(g.cards.map(c=>Math.round(c.h))).size>=3,'the cards must not be equal height');
  g.cards.forEach((c,i)=>{
    near(c.h,c.natural,'card height equals its own content and padding, slot '+i);
    near(c.y+c.h-c.contentBottom,c.bottomEdge,'no extra empty space inside slot '+i);
    assert.equal(c.lane,two?String(i%2):null);
    near(c.x,i%2&&two?g.x+(g.w+20)/2:g.x,'left/right reading order '+i);
    near(c.w,two?(g.w-20)/2:g.w,'column width '+i);
    const stride=two?2:1;
    if(i<stride) near(c.y,g.y,'columns start level '+i);
    else near(c.y-g.cards[i-stride].y-g.cards[i-stride].h,20,'vertical gap '+i);
  });
  if(two){
    near(g.cards[1].x-g.cards[0].x-g.cards[0].w,20,'horizontal gap');
    assert(Math.abs(g.cards[2].y-g.cards[3].y)>8,'short column must not wait for the taller row mate');
  }
  near(g.y+g.h,Math.max(...g.cards.map(c=>c.y+c.h)),'container ends at tallest stack without swallowing later content');
}
async function test(browser,root,item,w,round) {
  const page=await browser.newPage({viewport:{width:w,height:w>768?768:844}});
  try {
    await page.route('**/*',route=>route.abort());
    const heights = lengths.map((n,i)=> n+((i+round)%3)*4);
    const cards=titles.map((label,i)=>'<article class="'+item+'"><p class="font-bold">'+label
      +'</p><p class="ez-tut-text">'+('多一段正文，换行后卡片自然变高。'.repeat(heights[i]/5))+'</p></article>');
    const legacy='.faq,.ez-tut-faq{display:block;columns:2;column-gap:3px}.faq-item,.ez-tut-faq-item{display:inline-block;margin:0 0 4px;width:48%}';
    await page.setContent('<!doctype html><html><head><style>'+css+'</style><style>'+legacy
      +'</style></head><body><div id="app"><main class="main-board"><div class="legacy-knowledge-base"><h3>常见问题</h3><div class="'
      +root+'">'+cards.join('<br><p> <br> </p>')+'</div></div></main></div></body></html>',{waitUntil:'domcontentloaded'});
    await page.addScriptTag({type:'module',content:moduleSource+'\nwindow.__faqOff = mountFaqMasonry(document.querySelector(".legacy-knowledge-base"));'});
    await page.waitForFunction(()=>typeof window.__faqOff==='function');
    const start = await snapshot(page,root,item);
    check(start,w>768);
    if(w===1024){
      await page.locator('.'+item).nth(1).evaluate(el=>{el.lastElementChild.textContent+=' 加长这一张。'.repeat(50);});
      await page.waitForFunction(({sel,y})=>document.querySelectorAll(sel)[3].getBoundingClientRect().y>y+50,
        {sel:'.'+item,y:start.cards[3].y});
      check(await snapshot(page,root,item),true);
      await page.setViewportSize({width:390,height:844});
      await page.waitForFunction(()=>!document.querySelector('[data-ez-faq-masonry]'));
      check(await snapshot(page,root,item),false);
      await page.setViewportSize({width:w,height:768});
      await page.waitForFunction(()=>!!document.querySelector('[data-ez-faq-masonry]'));
      check(await snapshot(page,root,item),true);
      await page.evaluate(()=>window.__faqOff());
      assert.equal(await page.locator('[data-ez-faq-masonry],[data-ez-faq-lane],[data-ez-faq-separator]').count(),0);
    }
  } finally {await page.close();}
}
(async()=>{
  for (const [engine,type] of [['chromium',chromium],['webkit',webkit]]) {
    const browser=await type.launch();
    try {
      for(let round=1;round<=3;round++){
        for(const [root,item] of [['faq','faq-item'],['ez-tut-faq','ez-tut-faq-item']]){
          for(const w of widths) await test(browser,root,item,w,round);
        }
        console.log('[FAQ NATURAL HEIGHT PASS] engine='+engine+' round='+round+' cards=6 gap=20 widths='+widths.join(',')+' intrinsic-height=pass resize=pass');
      }
    }finally{await browser.close();}
  }
})().catch(err=>{console.error(err);process.exitCode=1;});
