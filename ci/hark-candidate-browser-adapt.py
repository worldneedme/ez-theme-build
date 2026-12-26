from pathlib import Path
import sys,re,hashlib
p=Path(sys.argv[1]);assert p.is_file() and not p.is_symlink() and p.stat().st_size<2*1024*1024
s=p.read_text();old=s;name=p.name
fixed='ez1105-hark-demo.vercel.app';host='ez1105-hark-demo-oplh2rowy-tw02.vercel.app';origin='https://'+host
spec={
 'hark-sleigh-early.cjs':(2,0,'({chromium,webkit})[which].launch()',1,0,0,0,0),
 'hark-sleigh-live.cjs':(2,0,'({chromium,webkit})[which].launch()',1,0,0,0,0),
 'hark-full-micro.cjs':(1,0,'browserType.launch()',1,0,0,0,0),
 'hark-demo-width-matrix-snow-b-r4.cjs':(2,0,'({chromium,webkit}[engine]).launch()',1,0,0,0,0),
 'hark-ui-gates.cjs':(1,0,None,0,0,0,0,0),
 'hark-demo-snow-live-notice-release.cjs':(2,0,'({chromium,webkit}[engine]).launch()',1,0,1,0,0),
 'hark-demo-snow-live-shop-release.cjs':(1,0,'({chromium,webkit}[engine]).launch()',1,0,1,0,0),
 'hark-snow-b-live-run.cjs':(3,0,'engine.launch()',1,0,0,0,0),
 'smoke-hark-notice-route.cjs':(1,1,'engine.launch({headless:true})',2,0,0,0,0),
 'smoke-hark-real-announcement-recovery4.cjs':(1,0,"(by==='webkit'?webkit:chromium).launch()",1,0,0,0,0),
 'smoke-hark-winter-composition.cjs':(1,0,'launch.launch()',1,0,0,0,0),
 'smoke-demo-oldlayout-calendar.cjs':(2,0,'launch.launch()',1,2,0,0,2),
 'paper-winter-inspect.cjs':(0,1,None,0,0,0,2,0),
 'paper-winter-inspect-drain.cjs':(0,1,None,0,0,0,2,0),
 'smoke-hark-qr-focus-pressure.cjs':(1,0,"(engine==='webkit'?webkit:chromium).launch()",1,0,0,0,0),
 'run_hark_loyalty_e2e.mjs':(0,0,'chromium.launch({ headless: true })',0,0,0,0,0),
}
assert name in spec,(name,);full,hostonly,launch,nroute,nr,nfetch,npage,nctx=spec[name]
assert s.count('https://'+fixed)==full and s.count(fixed)==full+hostonly,(name,'origin-count')
s=s.replace(fixed,host)
def edit(a,b,n):
 global s
 assert s.count(a)==n,(name,'anchor-count',n,s.count(a));s=s.replace(a,b)
if launch:
 obj,opts=launch.split('.launch(',1);opts=opts[:-1]
 edit(launch,'__harkCandidateNet.candidateLaunch('+obj+(','+opts if opts else '')+')',1)
common_tz='browser.newContext({ viewport: { width: 1440, height: 900 }, locale:\'zh-CN\', timezoneId:\'Asia/Shanghai\', ...browserOptions })'
common_no='browser.newContext({ viewport: { width: 1440, height: 900 }, locale:\'zh-CN\', ...browserOptions })'
TZ={'hark-sleigh-early.cjs','hark-sleigh-live.cjs','hark-full-micro.cjs','hark-demo-width-matrix-snow-b-r4.cjs','hark-demo-snow-live-notice-release.cjs','hark-demo-snow-live-shop-release.cjs','hark-snow-b-live-run.cjs','smoke-hark-real-announcement-recovery4.cjs'}
NO={'smoke-hark-notice-route.cjs','smoke-hark-winter-composition.cjs','smoke-demo-oldlayout-calendar.cjs','smoke-hark-qr-focus-pressure.cjs'}
for a,selected in ((common_tz,TZ),(common_no,NO)):
 edit(a,a.replace('browser.newContext(','__harkCandidateNet.candidateContext(browser,base,',1),int(name in selected))
a="browser.newContext({...opts,colorScheme:'light'})"
edit(a,a.replace('browser.newContext(','__harkCandidateNet.candidateContext(browser,base,',1),int(name=='smoke-hark-notice-route.cjs'))
for a in ("b.newContext({viewport:{width:390,height:900},isMobile:true,hasTouch:true})","b.newContext({viewport:{width:390,height:900},isMobile:true,hasTouch:true,timezoneId:'Asia/Shanghai'})"):
 edit(a,a.replace('b.newContext(','__harkCandidateNet.candidateContext(b,base,',1),int(name=='smoke-demo-oldlayout-calendar.cjs'))
a="browser.newContext({viewport:{width:profile?.width||320,height:profile?.height||700},reducedMotion:profile?.motion||'reduce',colorScheme:profile?.theme||'light',serviceWorkers:'block'})"
edit(a,a.replace('browser.newContext(',"__harkCandidateNet.candidateContext(browser,'about:blank',",1),int(name in {'hark-sleigh-early.cjs','hark-sleigh-live.cjs'}))
a="browser.newContext({viewport:{width:wide,height:tall},deviceScaleFactor:1,serviceWorkers:'block'})"
edit(a,a.replace('browser.newContext(',"__harkCandidateNet.candidateContext(browser,'data:',",1),int(name in {'hark-demo-snow-live-notice-release.cjs','hark-demo-snow-live-shop-release.cjs'}))
edit('route.continue()','__harkCandidateNet.candidateContinue(route,base)',nroute)
edit('r.continue()','__harkCandidateNet.candidateContinue(r,base)',nr)
edit('route.fetch({maxRedirects:0})','__harkCandidateNet.candidateFetch(route,{maxRedirects:0},base)',nfetch)
edit("page.request.get(url,{maxRedirects:0,timeout:15000})","__harkCandidateNet.candidateRequestGet(page.request,url,{maxRedirects:0,timeout:15000},base)",npage)
for suffix in ('','?v=20261230'):
 a="ctx.request.get(base+'/seasonal-pointer-20261210-demo-overlap-r7.js"+suffix+"')"
 b="__harkCandidateNet.candidateRequestGet(ctx.request,base+'/seasonal-pointer-20261210-demo-overlap-r7.js"+suffix+"',{maxRedirects:0},base)"
 edit(a,b,int(name=='smoke-demo-oldlayout-calendar.cjs'))
assert not re.search(r'\.continue\(|\.launch\(|\.request\.get\(|route\.fetch\(',s),(name,'unadapted-transport')
if name=='run_hark_loyalty_e2e.mjs':
 for v in ('ctx','ctxDirect','ctxM'):
  pat=r'(const '+v+r' = await browser\.newContext\(\{[^\n]*\}\);)'
  assert len(re.findall(pat,s))==1
  s=re.sub(pat,lambda m:m.group(1).replace('browser.newContext(','__harkCandidateNet.candidateContext(browser,baseUrl,',1)+"\n              await "+v+".route('**/*',r=>__harkCandidateNet.candidateContinue(r,baseUrl));",s,count=1)
 edit("import { chromium } from 'playwright';","const {chromium}=__harkRequire('playwright');",1)
 s="import {createRequire as __harkRequireFn} from 'node:module';\nconst __harkRequire=__harkRequireFn(import.meta.url);\nconst __harkCandidateNet=__harkRequire('./hark-candidate-net.cjs');\n"+s
elif launch or nroute+nr+nfetch+npage+nctx:
 assert '__harkCandidateNet' in s and '__harkCandidateNet' not in old
 s="const __harkCandidateNet=require('./hark-candidate-net.cjs');\n"+s
assert not re.search(r'\.newContext\(',s),(name,'unmapped-context')
assert fixed not in s and s!=old
p.chmod(0o600);p.write_text(s);p.chmod(0o400)
print('HARK_CANDIDATE_HARNESS_ADAPT file='+name+' original_sha='+hashlib.sha256(old.encode()).hexdigest()+' adapted_sha='+hashlib.sha256(s.encode()).hexdigest()+' origin_literals='+str(full+hostonly)+' native_gate_unchanged=1')
