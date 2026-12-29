from pathlib import Path
import sys
p=Path(sys.argv[1]);obs=Path(sys.argv[2]).read_text();s=p.read_text()
def edit(a,b):
 global s
 assert s.count(a)==1
 s=s.replace(a,b,1)
# Exact original adapter already applied; add observation without changing its source bytes.
edit('  const page = await ctx.newPage();','  await ctx.addInitScript('+obs+');\n  const page = await ctx.newPage();')
edit('resourceSummary:resourceSummary(),dom:independentDOM()}));','resourceSummary:resourceSummary(),dom:independentDOM(),diagTimeline:initial?window.__ezPassiveColdReceipt?.(readyStart):null}));')
edit('   ready.readyMs=performance.now()-readyStart;','   ready.readyMs=performance.now()-readyStart;\n   if(initial)ready.diagTimeline=window.__ezPassiveColdReceipt?.(readyStart);')
edit('resourceSummary:v.resourceSummary}}catch','resourceSummary:v.resourceSummary,diagTimeline:v.diagTimeline}}catch')
edit('static:r.static,wrappers:r.wrappers});return true','static:r.static,wrappers:r.wrappers,diagTimeline:r.ready.diagTimeline});return true')
p.write_text(s)
