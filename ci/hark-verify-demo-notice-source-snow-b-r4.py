import subprocess,sys
from pathlib import Path
src=Path(sys.argv[1])
def git(*a): return subprocess.check_output(['git','-C',src,*a])
base='7b7318f5debc84ae59ad3f319092f1d4b35aea87'
candidate='de8a5faba80e11a6c713b44f7e5b1cfab2129603'
assert git('rev-parse','HEAD').decode().strip()==candidate
assert git('rev-list','--parents','-1','HEAD').decode().strip()==candidate+' 9ba382d6830a255d796a7c0bf8d8f745c6d6b0f7'
assert git('rev-list','--parents','-1','9ba382d6830a255d796a7c0bf8d8f745c6d6b0f7').decode().strip()=='9ba382d6830a255d796a7c0bf8d8f745c6d6b0f7 '+base
assert git('diff-tree','--no-commit-id','--name-only','--no-renames','-r','9ba382d6830a255d796a7c0bf8d8f745c6d6b0f7',candidate).decode().splitlines()==['src/components/common/WinterCardSnow.vue']
assert git('rev-parse','9ba382d6830a255d796a7c0bf8d8f745c6d6b0f7:src/components/common/WinterCardSnow.vue').decode().strip()=='e104098be2a325a5d4f1f589fec930a2c95f12a3'
assert not git('status','--porcelain=v1','--untracked-files=all')
expected={
 'src/components/common/WinterCardSnow.vue':('bda72ea048b064ce2dcd4d2eb4dca06f23c0fc6f','57a80b8616620b5c2b8bf12baf41aae2a7483e60'),
 'public/seasonal-pointer-20261210-demo-overlap-r7.js':('cb8ecbb102dd1ed4622b47abe766538d029ed4cb','81aa976bd446cfa91efe5fa87a3d2b5543ce89e4'),
 'index.html':('bfba9a34695577d63ccd38bcc0e9390a33236564','6f0ab529df67c2018a6666a2445de3ac011df6d0'),
 'public/landing01.html':('916243faed42f39a3b7e011f2528f7c6ca05dc7f','d5a9befcad13eff43c6b67dfe19bc301e12e7048')}
rows=git('diff-tree','--raw','--no-abbrev','--no-renames','-r','-z',base,candidate).split(b'\x00')
assert rows[-1]==b'' and len(rows)==9
seen=set()
for a,p in zip(rows[:-1:2],rows[1:-1:2]):
 path=p.decode();m,n,b,c,status=a.decode().split()
 assert (m,n,status)==(':100644','100644','M') and path in expected and (b,c)==expected[path] and path not in seen
 assert git('hash-object',path).decode().strip()==c
 seen.add(path)
assert seen==set(expected)
assert set(git('diff','--numstat','--no-renames',base,candidate).decode().splitlines())=={'1\t1\tindex.html','1\t1\tpublic/landing01.html','1\t1\tpublic/seasonal-pointer-20261210-demo-overlap-r7.js','41\t2\tsrc/components/common/WinterCardSnow.vue'}
assert git('diff','--numstat','--no-renames','9ba382d6830a255d796a7c0bf8d8f745c6d6b0f7',candidate).decode().splitlines()==['39\t0\tsrc/components/common/WinterCardSnow.vue']
for path in ('.env.production','src/config/index.js','src/utils/registrationPresentation.js','src/composables/useTheme.js','package.json','package-lock.json','vite.config.js','public/css/hark-ios-fade.css','src/views/dashboard/Dashboard.vue','src/views/shop/Shop.vue','src/views/layout/MainBoard.vue','src/views/docs/DocDetail.vue','.github','theme','server-only','src/assets/styles/components/_winter-snow.scss'):
 assert git('rev-parse',base+':'+path)==git('rev-parse',candidate+':'+path)
assert git('rev-parse',candidate+':src/utils/registrationPresentation.js').decode().strip()=='a5a125254f148e3e8ea0fc7d455b340640499e13'
assert git('rev-parse',candidate+':src/views/dashboard/Dashboard.vue').decode().strip()=='eba25b4cf1553d0ee0c4502839a8243804fe1394'
print('HARK_DEMO_SOURCE base='+base+' candidate='+candidate+' changed=4 date_geometry_only=1 theme_snow_notice_shop_registration_exact=1')
