import subprocess,sys
from pathlib import Path
src=Path(sys.argv[1])
def git(*a): return subprocess.check_output(['git','-C',src,*a])
base='7b7318f5debc84ae59ad3f319092f1d4b35aea87'
candidate='ee1bc542bbf825f4166ef8c40175b803b3b95829'
assert git('rev-parse','HEAD').decode().strip()==candidate
assert git('rev-list','--parents','-1','HEAD').decode().strip()==candidate+' '+base
assert not git('status','--porcelain=v1','--untracked-files=all')
expected={
 'src/views/layout/MainBoard.vue':('8903e245ce15539e8f175cdf0e88ccf82ba5d0d4','8d688b2989eff9ba411aecf31a9dbcbc4023971e'),
 'src/views/docs/DocDetail.vue':('cac9da67fd10b11ecea295a364eecb310ebeb3df','83729e80c17e7334b22cca803fe7d958295c0a83')}
rows=git('diff-tree','--raw','--no-abbrev','--no-renames','-r','-z',base,candidate).split(b'\x00')
assert rows[-1]==b'' and len(rows)==5
seen=set()
for a,p in zip(rows[:-1:2],rows[1:-1:2]):
 path=p.decode();m,n,b,c,status=a.decode().split()
 assert (m,n,status)==(':100644','100644','M') and path in expected and (b,c)==expected[path] and path not in seen
 assert git('hash-object',path).decode().strip()==c
 seen.add(path)
assert seen==set(expected)
for path in ('index.html','.env.production','src/config/index.js','src/utils/registrationPresentation.js','src/composables/useTheme.js','package.json','package-lock.json','vite.config.js','public/css/hark-ios-fade.css','src/views/dashboard/Dashboard.vue','src/views/shop/Shop.vue','.github','theme','server-only','src/components/common/WinterCardSnow.vue','src/assets/styles/components/_winter-snow.scss'):
 assert git('rev-parse',base+':'+path)==git('rev-parse',candidate+':'+path)
assert git('rev-parse',candidate+':src/utils/registrationPresentation.js').decode().strip()=='a5a125254f148e3e8ea0fc7d455b340640499e13'
assert git('rev-parse',candidate+':src/views/dashboard/Dashboard.vue').decode().strip()=='eba25b4cf1553d0ee0c4502839a8243804fe1394'
print('HARK_DEMO_SOURCE base='+base+' candidate='+candidate+' changed=2 theme_snow_notice_shop_registration_exact=1')
