from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
def once(a,b):
 global s
 assert s.count(a)==1,(a[:80],s.count(a))
 s=s.replace(a,b,1)
once('  const page = await ctx.newPage();',"""  await ctx.addInitScript(()=>{
    window.__harkHeroPassive=[];
    document.addEventListener('load',e=>{const n=e.target;if(n instanceof HTMLImageElement&&n.classList.contains('winter-scene-sleigh')&&window.__harkHeroPassive.length<16)window.__harkHeroPassive.push({event:'load',ms:performance.now(),complete:n.complete,natural:[n.naturalWidth,n.naturalHeight]});},true);
    document.addEventListener('error',e=>{const n=e.target;if(n instanceof HTMLImageElement&&n.classList.contains('winter-scene-sleigh')&&window.__harkHeroPassive.length<16)window.__harkHeroPassive.push({event:'error',ms:performance.now(),complete:n.complete,natural:[n.naturalWidth,n.naturalHeight]});},true);
  });
  const page = await ctx.newPage();
  const hero=q=>{try{const u=new URL(q.url());return u.origin===base&&/^B-hero(?:[.-][a-zA-Z0-9_-]+)?\\.webp$/i.test(u.pathname.split('/').at(-1));}catch{return false}};
  const heroTiming=q=>{const t=q.timing();return Object.fromEntries(['startTime','requestStart','responseStart','responseEnd'].filter(k=>Number.isFinite(t[k])).map(k=>[k,t[k]]));};
  const heroLog=(kind,data)=>console.log('HARK_STATIC_HERO_NETWORK '+JSON.stringify({kind,...data}));
  page.on('request',q=>{if(hero(q))heroLog('request',{timing:heroTiming(q)});});
  page.on('response',r=>{if(hero(r.request())){const c=String(r.headers()['x-vercel-cache']||'').toUpperCase();heroLog('response',{status:r.status(),cache:['HIT','MISS','STALE','BYPASS','PRERENDER','REVALIDATED'].includes(c)?c:'unknown',timing:heroTiming(r.request())});}});
  page.on('requestfinished',q=>{if(hero(q))heroLog('finished',{timing:heroTiming(q)});});
  page.on('requestfailed',q=>{if(hero(q))heroLog('failed',{timing:heroTiming(q)});});
""")
once('frameStates.push({ms:Math.round(performance.now()-readyStart),count,eligible,cardOK:cardOK(card)});',
"""frameStates.push({ms:Math.round(performance.now()-readyStart),count,eligible,cardOK:cardOK(card),art:n?{complete:n.complete,natural:[n.naturalWidth,n.naturalHeight],connected:n.isConnected}:null});""")
once('resourceSummary:resourceSummary(),dom:independentDOM()',"""resourceSummary:resourceSummary(),heroPassive:window.__harkHeroPassive||[],heroResources:performance.getEntriesByType('resource').filter(r=>{try{return /^B-hero(?:[.-][a-zA-Z0-9_-]+)?\\.webp$/i.test(new URL(r.name).pathname.split('/').at(-1));}catch{return false}}).map(r=>({start:r.startTime,request:r.requestStart,response:r.responseStart,end:r.responseEnd,duration:r.duration,transfer:r.transferSize,decodedBody:r.decodedBodySize})),dom:independentDOM()""")
once('ready.frameStates=frameStates;','ready.frameStates=frameStates;ready.heroPassive=window.__harkHeroPassive||[];')
p.write_text(s)
