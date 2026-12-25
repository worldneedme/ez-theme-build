import subprocess,sys
from pathlib import Path
root=Path(sys.argv[1])
def git(*args):return subprocess.check_output(['git','-C',str(root),*args]).decode().strip()
base='54f55ad9146dbf16a9d2552875ab79fd7452670a'
head='2afa1e2e92ea78de552cabcb848e5b036c9f4680'
paths={'src/assets/styles/components/_winter-snow.scss':'acaf36376ba3d920d5c66ec328fe4e562da11c9a','src/components/common/WinterCardSnow.vue':'bda72ea048b064ce2dcd4d2eb4dca06f23c0fc6f','src/views/dashboard/Dashboard.vue':'eba25b4cf1553d0ee0c4502839a8243804fe1394'}
assert git('rev-parse','HEAD') == head
assert git('rev-list','--parents','-1',head) == f'{head} {base}'
assert set(git('diff-tree','--no-commit-id','--name-status','--no-renames','-r',base,head).splitlines())=={'M\t'+p for p in paths}
assert set(git('diff','--numstat',base,head).splitlines())=={'27\t27\tsrc/assets/styles/components/_winter-snow.scss','17\t14\tsrc/components/common/WinterCardSnow.vue','119\t13\tsrc/views/dashboard/Dashboard.vue'}
for p,b in paths.items():
 assert git('rev-parse',f'{head}:{p}')==b and git('hash-object',p)==b
assert git('rev-parse',f'{head}:src/views/shop/Shop.vue')=='f4343d0ae904de773f96124fe54a4cc62b7af9dd'
for p in ['src/utils/registrationPresentation.js','src/views/auth/center/Register.vue','src/views/auth/split/Register.vue','index.html','public/landing01.html','src/config/index.js','src/utils/baseConfig.js','src/api/auth.js','src/router/index.js','public/theme','server-only','vite.config.js','package.json','package-lock.json','.env.production','.github']:
 assert git('rev-parse',f'{head}:{p}')==git('rev-parse',f'{base}:{p}')
assert not git('status','--porcelain=v1','--untracked-files=all')
print('HARK_SG_NOTICE_SNOW_SCOPE exact_paths=3 exact_blobs=3 shop_unchanged=1 production_registration_unchanged=1 production=0')
