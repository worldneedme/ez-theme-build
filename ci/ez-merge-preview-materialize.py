import sys,re
from pathlib import Path
doc,guide,suffix,out=map(Path,sys.argv[1:])
s=doc.read_text();a="const selectedEngine=process.env.HARK_DOC_ENGINE;"
assert s.count(a)==1;s=s.split(a)[0]
def once(x,y):
 global s
 assert s.count(x)==1;s=s.replace(x,y,1)
once("fixtureVoucherCredits=0, fixtureGuestRoute","fixtureVoucherCredits=0, fixtureClock, fixtureGuestRoute")
once("  const page = await ctx.newPage();","  const page = await ctx.newPage();\n  if(fixtureClock)await page.clock.setFixedTime(new Date(fixtureClock));")
ls=s.splitlines(keepends=True);idx=[i for i,x in enumerate(ls) if "data=[{...data,id:7,name:'Air（演示数据）'" in x];assert len(idx)==1
i=idx[0];assert ls[i].rstrip().endswith('];')
ls[i]='      { '+ls[i].strip()+" data[1].capacity_limit=null; data.push({...data[0],id:9,name:'Pro（演示数据）',capacity_limit:1},{...data[0],id:10,name:'Max（演示数据）',capacity_limit:0}); }\n"
g=guide.read_text();assert g.count('const fixtureArticle=[')==1
article=g.split('const fixtureArticle=[')[1].split("].join('');")[0]
assert 'id="fixture-guide"' in article and len(article)<32000
assert not out.exists();out.write_text(''.join(ls)+'\nconst fixtureArticle=['+article+"].join('');\n"+suffix.read_text())
