const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require(path.join(process.env.RUNNER_TEMP, 'ez-faq-playwright/node_modules/playwright'));

const dist = path.resolve('dist');
const entry = fs.readFileSync(path.join(dist, 'index.html'), 'utf8');
const cssLinks = Array.from(entry.matchAll(/<link\b[^>]*href=["']([^"']+\.css)["'][^>]*>/gi), m => m[1]);
const assets = cssLinks.filter(p => !p.includes('://') && !p.startsWith('//')).map(p => path.join(dist, p.replace(/^\.?\//, '')));
const themeCss = fs.readdirSync(path.join(dist, 'static/css')).filter(p => p.endsWith('.css')).map(p => path.join(dist, 'static/css', p)).filter(p => fs.readFileSync(p, 'utf8').includes('.ez-tut-faq'));
const css = Array.from(new Set([...assets, ...themeCss])).map(p => fs.readFileSync(p, 'utf8')).join('\n').replace(/<\/style/gi, '<\\/style');
assert(css.includes('.ez-tut-faq'), 'compiled FAQ rules absent');

function near(a, b, label) { assert(Math.abs(a-b) <= 1.2, label + ': ' + a + ' vs ' + b); }
function gaps(column) {
  const cards = column.slice().sort((a,b) => a.y-b.y);
  for (let i=1; i<cards.length; ++i) near(cards[i].y - (cards[i-1].y + cards[i-1].h), 20, 'vertical gap');
}
(async () => {
  const browser = await chromium.launch();
  try {
    for (let round=1; round<=3; ++round) {
      for (const [root, item] of [['faq','faq-item'],['ez-tut-faq','ez-tut-faq-item']]) {
        for (const width of [1200, 769, 768, 390]) {
          const page = await browser.newPage({viewport:{width,height:1000}});
          try {
            await page.route('**/*', route => route.abort());
            const count = round === 2 ? 5 : 6;
            const cards = [65,142,205,112,172,94].slice(0,count).map(h => '<article class="' + item + '"><div style="height:' + h + 'px">FAQ fixture</div></article>').join('');
            await page.setContent('<!doctype html><html><head><style>' + css + '</style><style>.faq{display:flex;gap:3px}.faq-item{margin-bottom:4px}</style></head><body><div id="app"><main class="main-board"><div class="legacy-knowledge-base"><div class="' + root + '">' + cards + '</div></div></main></div></body></html>', {waitUntil:'domcontentloaded'});
            const info = await page.locator('.'+root).evaluate(el => {
              const style=getComputedStyle(el);
              return {display:style.display, count:style.columnCount, gap:style.columnGap, width:el.getBoundingClientRect().width, cards:Array.from(el.children, c=>{const r=c.getBoundingClientRect(), st=getComputedStyle(c);return {x:r.x,y:r.y,w:r.width,h:r.height,avoid:st.breakInside,rects:c.getClientRects().length};})};
            });
            const two=width>768;
            assert.equal(info.display,'block'); assert.equal(info.count,two?'2':'1'); assert.equal(info.gap,'20px');
            assert.equal(info.cards.length,count);
            assert(new Set(info.cards.map(x=>Math.round(x.h))).size>=3, 'cards must keep natural heights');
            assert(info.cards.every(x=>x.avoid==='avoid'&&x.rects===1&&x.w>0),'cards must remain intact');
            const xs=Array.from(new Set(info.cards.map(a=>Math.round(a.x)))).sort((a,b)=>a-b);
            assert.equal(xs.length,two?2:1);
            const cols=xs.map(x=>info.cards.filter(c=>Math.round(c.x)===x).sort((a,b)=>a.y-b.y));
            cols.forEach(gaps);
            if(two) {
              near(xs[1]-xs[0]-cols[0][0].w,20,'horizontal gap');
              assert(cols[0].every(c=>Math.abs(c.w-cols[1][0].w)<=1.2),'equal column widths');
              assert(cols[0].length>1 && cols[1].length>1 && Math.abs(cols[0][1].y-cols[1][1].y)>1.2,'second cards must stack independently, not snap to a common grid row');
            }
            assert(info.cards.every(x=>x.w<=info.width+1.2),'card must fit FAQ container');
          } finally { await page.close(); }
        }
      }
      console.log('[FAQ MASONRY PASS] round='+round+' variants=2 widths=1200,769,768,390 gap=20');
    }
  } finally { await browser.close(); }
})().catch(err => { console.error(err); process.exitCode=1; });
