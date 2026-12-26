from pathlib import Path
import sys
p=Path(sys.argv[1])/'smoke-demo-oldlayout-calendar.cjs'
s=p.read_text()
def once(a,b):
 global s
 assert s.count(a)==1
 s=s.replace(a,b,1)
once("fixtureDate:`2026-12-${String(day).padStart(2,'0')}T14:00:00+08:00`", "fixtureDate:`${options.january?'2027-01':'2026-12'}-${String(day).padStart(2,'0')}T14:00:00+08:00`")
once("date:new Date().getDate(),holiday:","date:new Date().getDate(),month:new Date().getMonth()+1,holiday:")
once("assert.equal(state.date,day);","assert.equal(state.date,day);assert.equal(state.month,options.january?1:12);")
once("      for(const day of [9,27])await probe(b,site.base,engine,390,'dark',day,{active:false});\n      await probe(b,site.base,engine,390,'dark',26);","      // End-of-season dates are independently exercised on both engines below.")
once("     if(engine==='chromium'){","     for(const day of [9,31])await probe(b,site.base,engine,390,'dark',day,{active:false});\n     for(const day of [26,27,30])await probe(b,site.base,engine,390,'dark',day);\n     await probe(b,site.base,engine,390,'dark',1,{active:false,january:true});\n     if(engine==='chromium'){")
once("page.__particleAssets.push(u.pathname);","page.__particleAssets.push(u.pathname+u.search);")
once("'/seasonal-pointer-20261210-demo-overlap-r7.js'\n  ]","'/seasonal-pointer-20261210-demo-overlap-r7.js?v=20261230'\n  ]")
once("requests.push(u.pathname);","requests.push(u.pathname+u.search);")
once("['/seasonal-pointer-20261210-demo-overlap-r7.js'],'standalone landing","['/seasonal-pointer-20261210-demo-overlap-r7.js?v=20261230'],'standalone landing")
once("  await page.goto(base+'/landing01.html?christmas=1',{waitUntil:'domcontentloaded'});","  await page.goto(base+'/landing01.html?christmas=1',{waitUntil:'domcontentloaded'});\n  const ordinary=await ctx.request.get(base+'/seasonal-pointer-20261210-demo-overlap-r7.js');\n  const versioned=await ctx.request.get(base+'/seasonal-pointer-20261210-demo-overlap-r7.js?v=20261230');\n  assert(ordinary.ok()&&versioned.ok());assert.deepEqual(await ordinary.body(),await versioned.body());")
p.write_text(s)
