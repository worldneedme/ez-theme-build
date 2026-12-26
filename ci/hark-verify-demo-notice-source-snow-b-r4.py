import subprocess,sys
from pathlib import Path
src=Path(sys.argv[1])
def git(*a): return subprocess.check_output(['git','-C',src,*a])
base='7b7318f5debc84ae59ad3f319092f1d4b35aea87'
candidate='dab8256f0402ef71d8c7e6f498f5d8901d7b1b0f'
assert git('rev-parse','HEAD').decode().strip()==candidate
assert git('rev-list','--parents','-1','HEAD').decode().strip()==candidate+' 30b41888af7080c6dff8793ecd0c6e49819456c1'
assert git('rev-list','--parents','-1','30b41888af7080c6dff8793ecd0c6e49819456c1').decode().strip()=='30b41888af7080c6dff8793ecd0c6e49819456c1 ee1bc542bbf825f4166ef8c40175b803b3b95829'
assert git('rev-list','--parents','-1','ee1bc542bbf825f4166ef8c40175b803b3b95829').decode().strip()=='ee1bc542bbf825f4166ef8c40175b803b3b95829 '+base
assert git('diff-tree','--no-commit-id','--name-only','--no-renames','-r','30b41888af7080c6dff8793ecd0c6e49819456c1',candidate).decode().splitlines()==['src/components/common/WinterCardSnow.vue']
assert git('rev-parse','30b41888af7080c6dff8793ecd0c6e49819456c1:src/components/common/WinterCardSnow.vue').decode().strip()=='e104098be2a325a5d4f1f589fec930a2c95f12a3'
assert not git('status','--porcelain=v1','--untracked-files=all')
expected={
 'src/views/layout/MainBoard.vue':('8903e245ce15539e8f175cdf0e88ccf82ba5d0d4','8d688b2989eff9ba411aecf31a9dbcbc4023971e'),
 'src/views/docs/DocDetail.vue':('cac9da67fd10b11ecea295a364eecb310ebeb3df','83729e80c17e7334b22cca803fe7d958295c0a83'),
 'src/components/common/WinterCardSnow.vue':('bda72ea048b064ce2dcd4d2eb4dca06f23c0fc6f','57a80b8616620b5c2b8bf12baf41aae2a7483e60'),
 'public/seasonal-pointer-20261210-demo-overlap-r7.js':('cb8ecbb102dd1ed4622b47abe766538d029ed4cb','81aa976bd446cfa91efe5fa87a3d2b5543ce89e4'),
 'index.html':('bfba9a34695577d63ccd38bcc0e9390a33236564','6f0ab529df67c2018a6666a2445de3ac011df6d0'),
 'public/landing01.html':('916243faed42f39a3b7e011f2528f7c6ca05dc7f','d5a9befcad13eff43c6b67dfe19bc301e12e7048')}
rows=git('diff-tree','--raw','--no-abbrev','--no-renames','-r','-z',base,candidate).split(b'\x00')
assert rows[-1]==b'' and len(rows)==13
seen=set()
for a,p in zip(rows[:-1:2],rows[1:-1:2]):
 path=p.decode();m,n,b,c,status=a.decode().split()
 assert (m,n,status)==(':100644','100644','M') and path in expected and (b,c)==expected[path] and path not in seen
 assert git('hash-object',path).decode().strip()==c
 seen.add(path)
assert seen==set(expected)
for path in ('.env.production','src/config/index.js','src/utils/registrationPresentation.js','src/composables/useTheme.js','package.json','package-lock.json','vite.config.js','public/css/hark-ios-fade.css','src/views/dashboard/Dashboard.vue','src/views/shop/Shop.vue','.github','theme','server-only','src/assets/styles/components/_winter-snow.scss'):
 assert git('rev-parse',base+':'+path)==git('rev-parse',candidate+':'+path)
assert git('rev-parse',candidate+':src/utils/registrationPresentation.js').decode().strip()=='a5a125254f148e3e8ea0fc7d455b340640499e13'
assert git('rev-parse',candidate+':src/views/dashboard/Dashboard.vue').decode().strip()=='eba25b4cf1553d0ee0c4502839a8243804fe1394'
print('HARK_DEMO_SOURCE base='+base+' candidate='+candidate+' changed=6 theme_snow_notice_shop_registration_exact=1')
