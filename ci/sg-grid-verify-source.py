import hashlib,json,re,subprocess,sys
from pathlib import Path
root,pinfile=map(Path,sys.argv[1:])
def git(*args):return subprocess.check_output(['git','-C',root,*args])
def digest(b):return hashlib.sha256(b).hexdigest()
p=json.loads(pinfile.read_bytes());base=p['approved_demo'];after=p['candidate']
assert base=='e576d9ebaa8473ed5166ff199e1a25415aa2b616' and after=='304eed04dfa6ab646cf27b639011cab85539c996'
chain=[base,*p['chain']]
assert chain==[base,'8e1f146d9b57118a8bbca5e95768280f9fb65c94','c623a454c01098c08d490ee5ffceb8ec4f533ac0',after]
candidate='54f55ad9146dbf16a9d2552875ab79fd7452670a'
path='src/views/shop/Shop.vue'
assert git('rev-parse','HEAD').decode().strip()==candidate
assert git('rev-list','--parents','-1',candidate).decode().strip()==f'{candidate} {after}'
assert git('diff-tree','--no-commit-id','--name-status','--no-renames','-r',after,candidate).decode().strip()=='M\t'+path
assert git('diff','--numstat',after,candidate,'--',path).decode().strip()=='4\t5\t'+path
old=git('show',f'{after}:{path}');new=git('show',f'{candidate}:{path}')
assert git('rev-parse',f'{after}:{path}').decode().strip()=='3f064f1801b0c6bd5478c9069f17f02ec42c9144'
assert git('rev-parse',f'{candidate}:{path}').decode().strip()=='f4343d0ae904de773f96124fe54a4cc62b7af9dd'
rs=old.splitlines(keepends=True);hits=[i for i,l in enumerate(rs) if b'<IconCheck ' in l and b'tag-icon check' in l]
assert len(hits)==1
i=hits[0];assert b'v-if="price !== null"' in rs[i] and b'<IconX ' in rs[i+1] and b'v-else ' in rs[i+1]
rs[i]=rs[i].replace(b'v-if="price !== null"',b'v-if="price !== null && getDisplayPriceType(plan) === type"',1)
rs[i+1]=rs[i+1].replace(b'v-else ',b'v-else-if="price === null" ',1)
e=b''.join(rs);old_grid=b'        .period-labels {\n          display: flex;\n          justify-content: center;\n          flex-wrap: wrap;\n          gap: 6px;'
new_grid=b'        .period-labels {\n          display: grid;\n          grid-template-columns: repeat(3, minmax(64px, 1fr));\n          gap: 6px;'
assert e.count(old_grid)==1 and e.replace(old_grid,new_grid,1)==new and (root/path).read_bytes()==new

for old,new in zip(chain,chain[1:]):assert git('rev-list','--parents','-1',new).decode().strip()==f'{new} {old}'
assert not git('status','--porcelain=v1','--untracked-files=all')
rows=git('diff-tree','--no-commit-id','--raw','--no-abbrev','--no-renames','-r','-z',base,after).split(b'\0')
assert rows[-1]==b'' and len(rows[:-1])==18
expected={r['path']:r for r in p['paths']}; seen=set()
for meta,k in zip(rows[:-1:2],rows[1:-1:2]):
 path=k.decode(); mode0,mode1,blob0,blob1,status=meta.decode().split()
 assert path in expected and path not in seen and not Path(path).is_absolute() and '..' not in Path(path).parts
 seen.add(path);q=expected[path]
 assert q['before']==(None if mode0==':000000' else blob0) and q['after']==(None if mode1=='000000' else blob1)
 assert (mode0,mode1,status) in ((':100644','100644','M'),(':100644','000000','D'),(':000000','100644','A'))
 if q['before']: assert digest(git('show',f'{base}:{path}'))==q['before_sha256']
 if q['after']:
  b=git('show',f'{after}:{path}');assert (root/path).read_bytes()==b and digest(b)==q['after_sha256']
 else:assert not (root/path).exists()
assert seen==set(expected)
for fixed in ('src/config/index.js','src/utils/baseConfig.js','src/utils/validateRegistrationForm.js','src/api/auth.js','src/router/index.js','public/css/hark-ios-fade.css','public/theme','server-only','vite.config.js','package.json','package-lock.json','.env.production','.github'):
 assert git('rev-parse',f'{base}:{fixed}')==git('rev-parse',f'{after}:{fixed}')
for path in ('src/views/auth/center/Register.vue','src/views/auth/split/Register.vue'):
 s=(root/path).read_text()
 assert 'agreeTerms: AUTH_CONFIG.autoAgreeTerms' in s and ':disabled="loading || !formData.agreeTerms"' in s and 'if (!validateForm()) return;' in s
 assert ':href="config.tos_url || \'#\'"' in s and 'registrationCodePlaceholder' in s and 'PasswordEye' in s
 assert not any(x in s for x in ('!termsUrl','termsUnavailable','registrationTermsUnavailable','resolveRegistrationTermsUrl'))
for path in ('index.html','public/landing01.html'):
 s=(root/path).read_text();assert 'seasonal-pointer-20261210-sg-tilt-r9.js' in s and 'demo-overlap' not in s
assert 'HARK_DEMO_HOST' not in (root/'public/seasonal-pointer.js').read_text()
print('HARK_SG_SOURCE scope=verified exact_demo_delta=9 grid_delta_paths=1 grid_added=4 grid_deleted=5 production_registration=legacy_config production_runtime_unchanged=1')
