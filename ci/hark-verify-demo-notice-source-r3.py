import subprocess,sys
from pathlib import Path
src=Path(sys.argv[1])
def git(*a): return subprocess.check_output(['git','-C',src,*a])
base='e576d9ebaa8473ed5166ff199e1a25415aa2b616'
candidate='323323c2a62addc12972ace3f5c255cb063d95de'
assert git('rev-parse','HEAD').decode().strip()==candidate
assert git('rev-list','--parents','-1','HEAD').decode().strip()==candidate+' '+base
assert not git('status','--porcelain=v1','--untracked-files=all')
expected={
 'src/views/dashboard/Dashboard.vue':('b9c80dfb244cc0afafa88286845efd948e6c4115','eba25b4cf1553d0ee0c4502839a8243804fe1394'),
 'src/views/shop/Shop.vue':('3f064f1801b0c6bd5478c9069f17f02ec42c9144','f4343d0ae904de773f96124fe54a4cc62b7af9dd')}
rows=git('diff-tree','--raw','--no-abbrev','--no-renames','-r','-z',base,candidate).split(b'\x00')
assert rows[-1]==b'' and len(rows)==5
seen=set()
for a,p in zip(rows[:-1:2],rows[1:-1:2]):
 path=p.decode();m,n,b,c,s=a.decode().split()
 assert (m,n,s)==(':100644','100644','M') and path in expected and (b,c)==expected[path] and path not in seen
 assert git('hash-object',path).decode().strip()==c
 seen.add(path)
assert seen==set(expected)
for path in ('index.html','.env.production','src/config/index.js','src/utils/registrationPresentation.js','src/composables/useTheme.js','package.json','package-lock.json','vite.config.js','public/css/hark-ios-fade.css','src/assets/styles/components/_winter-snow.scss','.github','theme','server-only'):
 assert git('rev-parse',base+':'+path)==git('rev-parse',candidate+':'+path)
print('HARK_DEMO_SOURCE base='+base+' candidate='+candidate+' changed=2 theme_and_registration_exact=1')
