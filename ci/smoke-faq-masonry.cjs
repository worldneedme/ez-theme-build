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

function near(a, b, label) {
  assert(Math.abs(a - b) <= 1.2, label + ': ' + a + ' vs ' + b);
}

const cases = [
  [1200, 800, true],
  [1024, 768, true],
  [769, 700, true],
  [768, 700, false],
  [390, 844, false],
];
const titles = ['Apple ID', 'Shadowrocket', 'App update', 'Connection', 'Website access', 'Mobile network'];
const heights = [65, 142, 205, 112, 172, 94];

async function check(browser, root, item, width, height, two, round) {
  const page = await browser.newPage({ viewport: { width, height } });
  try {
    await page.route('**/*', route => route.abort());
    const cards = titles.map((label, i) => '<article class="' + item + '"><h4>' + label
      + '</h4><div style="height:' + (heights[(i + round - 1) % heights.length]) + 'px">FAQ fixture</div></article>');
    const legacy = '.faq,.ez-tut-faq{display:block;columns:2;column-gap:3px}.faq-item,.ez-tut-faq-item{display:inline-block;margin:0 0 4px;width:48%}';
    await page.setContent('<!doctype html><html><head><style>' + css + '</style><style>' + legacy
      + '</style></head><body><div id="app"><main class="main-board"><div class="legacy-knowledge-base"><div class="'
      + root + '">' + cards.join('<br><p></p>') + '</div></div></main></div></body></html>', { waitUntil:'domcontentloaded' });
    const info = await page.locator('.'+root).evaluate((el, itemClass) => {
      const style = getComputedStyle(el);
      const box = el.getBoundingClientRect();
      return {display:style.display, flow:style.gridAutoFlow, gap:[style.columnGap,style.rowGap],
        width:box.width, x:box.x, y:box.y, columns:style.columnCount,
        cards:Array.from(el.querySelectorAll(':scope > .'+itemClass), c => {
          const r=c.getBoundingClientRect(), st=getComputedStyle(c);
          return {name:c.querySelector('h4').textContent,x:r.x,y:r.y,w:r.width,h:r.height,
            avoid:st.breakInside,rects:c.getClientRects().length,scroll:c.scrollHeight,client:c.clientHeight};
        })
      };
    }, item);
    assert.equal(info.display, 'grid');
    assert.equal(info.flow, 'row');
    assert.equal(info.columns, 'auto');
    assert.deepEqual(info.gap, ['20px', '20px']);
    assert.deepEqual(info.cards.map(c => c.name), titles, 'all six cards, including Shadowrocket, keep source order');
    assert(info.cards.every(c => c.avoid === 'avoid' && c.rects === 1 && c.w > 0 && c.h > 0
      && c.scroll <= c.client + 1), 'cards must remain intact and text must not be clipped');
    assert(new Set(info.cards.map(c => Math.round(c.h))).size > 1, 'row heights must adapt to their content');
    near(info.cards[0].y,info.y,'first card at top');
    const stride = two ? 2 : 1;
    for (let i=0; i<info.cards.length; i+=stride) {
      const left=info.cards[i];
      near(left.x, info.x, 'left edge of row ' + i);
      if (two) {
        const right=info.cards[i+1];
        near(right.y,left.y,'pair top alignment ' + i);
        near(right.y + right.h,left.y + left.h,'pair bottom alignment ' + i);
        near(right.x - left.x - left.w,20,'horizontal gap');
        near(left.w,right.w,'paired column widths');
        near(right.x + right.w,info.x + info.width,'right edge of row ' + i);
      } else {
        near(left.w,info.width,'single-column card width');
      }
      if (i>=stride) near(left.y - (info.cards[i-stride].y + info.cards[i-stride].h),20,'vertical gap ' + i);
    }
  } finally { await page.close(); }
}
(async () => {
  for (const [engine, type] of [['chromium',chromium],['webkit',webkit]]) {
    const browser = await type.launch();
    try {
      for (let round=1; round<=3; ++round) {
        for (const [root,item] of [['faq','faq-item'],['ez-tut-faq','ez-tut-faq-item']]) {
          for (const [w,h,two] of cases) await check(browser,root,item,w,h,two,round);
        }
        console.log('[FAQ ROW ORDER PASS] engine='+engine+' round='+round+' variants=2 cards=6 widths=1200,1024,769,768,390 gap=20');
      }
    } finally { await browser.close(); }
  }
})().catch(err => { console.error(err); process.exitCode=1; });
