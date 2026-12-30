import sys
from pathlib import Path
doc,suffix,out=map(Path,sys.argv[1:])
s=doc.read_text();a="const selectedEngine=process.env.HARK_DOC_ENGINE;"
assert s.count(a)==1
s=s.split(a)[0]
needle="      assert.deepEqual(errors,[]);\n      return [ctx,page,errors];"
insert="      assert.deepEqual(errors,[]);\n      assert(liveDocs.length>=1,'fixed host document response missing');for(const r of await Promise.all(liveDocs)){assert.equal(r.status,200);assert.equal(r.sha,expectedIndex,'fixed host wrong document index');}\n      return [ctx,page,errors];"
assert s.count(needle)==1
s=s.replace(needle,insert,1)
assert s.count("assert(liveDocs.length>=1,'fixed host document response missing')")==2
oldroute="      return u.origin === base && safeRead ? route.continue() : route.abort();"
newroute="      if (!(u.origin === base && safeRead)) return route.abort();\n      let live;try{live=await route.fetch({maxRedirects:0,maxRetries:0});}catch{visualRoute.fetch=Math.min(9999,visualRoute.fetch+1);errors.push('fixed fetch rejected');return route.abort();}\n      if (live.status()>=300&&live.status()<400){visualRoute.redirect=Math.min(9999,visualRoute.redirect+1);errors.push('fixed redirect prohibited');return route.abort();}\n      try{return await route.fulfill({response:live});}catch{visualRoute.fulfill=Math.min(9999,visualRoute.fulfill+1);errors.push('fixed fulfill rejected');return route.abort();}"
assert s.count(oldroute)==1
s=s.replace(oldroute,newroute,1)
page="  const page = await ctx.newPage();"
assert s.count(page)==1
s=s.replace(page,"  await ctx.routeWebSocket('**/*',ws=>ws.close());\n"+page,1)
assert s.count("route.fetch({maxRedirects:0,maxRetries:0})")==1 and s.count("ctx.routeWebSocket('**/*',ws=>ws.close())")==1
def once(old,new):
 global s
 assert s.count(old)==1
 s=s.replace(old,new,1)
once("  const ctx = await browser.newContext(", "  visualPhase=fixtureGuestRoute?'guest_context':'dashboard_context';\n  const ctx = await browser.newContext(")
once("  await ctx.route('**/*', async route => {", "  visualPhase=fixtureGuestRoute?'guest_route':'dashboard_route';\n  await ctx.route('**/*', async route => {")
once("      await page.goto(base+'/#'+fixtureGuestRoute", "      visualPhase='guest_goto';\n      await page.goto(base+'/#'+fixtureGuestRoute")
once("      assert(liveDocs.length>=1,", "      visualPhase='guest_doc_proof';\n      assert(liveDocs.length>=1,")
once("    await page.goto(base + (fixtureEntrySearch", "    visualPhase='dashboard_goto';\n    await page.goto(base + (fixtureEntrySearch")
once("    await page.locator('#email').fill(", "    visualPhase='dashboard_login';\n    await page.locator('#email').fill(")
once("\n    assert(liveDocs.length>=1,", "\n    visualPhase='dashboard_doc_proof';\n    assert(liveDocs.length>=1,")
assert not out.exists()
out.write_text(s+'\n'+suffix.read_text())
