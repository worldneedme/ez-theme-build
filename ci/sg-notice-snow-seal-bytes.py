import hashlib,re,sys
from pathlib import Path
out,manifest=map(Path,sys.argv[1:3]);expected_manifest,expected_index=sys.argv[3:5]
with manifest.open('rb') as f:
 if hashlib.file_digest(f,'sha256').hexdigest()!='aa2f781166878efcb2e5ed341554354ec9fd822cc9f331e69804ffa91ca2698d':raise SystemExit(1)
expect={}
for line in manifest.read_text().splitlines():
 m=re.fullmatch(r'([a-f0-9]{64})  \./(.+)',line)
 if not m:raise SystemExit(1)
 expect[m[2]]=m[1]
assert len(expect)==413
assert expect.pop('seasonal-pointer-20261210-demo-overlap-r7.js')=='d0a4dc644a451cd16ea823f7781d57bacfe88042528c80c8b0be3dc97f5947f7'
assert expect.pop('seasonal-pointer-20261210-demo-overlap.js')=='873ff30b3184765456e12ba009658ff4e618c4a4da1014558f014ed648a6cadc'
assert 'seasonal-pointer-20261210-sg-tilt-r9.js' not in expect
expect['seasonal-pointer-20261210-sg-tilt-r9.js']='d0a4dc644a451cd16ea823f7781d57bacfe88042528c80c8b0be3dc97f5947f7'
assert expect['seasonal-pointer.js']=='6dc757610f128de336775657db35be4bb02fb5d07c9007240df3c94a67e14620'
expect['seasonal-pointer.js']='0491f52e532f9e8175c84c480534bea29f0938f2e201ca3854684064c3d7c308'
assert expect['landing01.html']=='c726b6f177b91357d1263b54abeb8048d500c71b16666ab91bff5071104d5b1e'
expect['landing01.html']='930e898a7d2deed79413da54ccc512ee11fe5133c9e7af9518b84e3a0e4ac4e5'
assert len(expect)==412
print('HARK_SG_IDENTITY_MAP demo=413 removed_demo_only=2 restored_prod=1 expected=412')
entries=list(out.rglob('*'))
if any(x.is_symlink() or not(x.is_dir() or x.is_file()) for x in entries):raise SystemExit(1)
have={x.relative_to(out).as_posix():x for x in entries if x.is_file()}
# Vite chunk hashes and their import graph may change for Vue/SCSS, but
# number, logical chunk identities, and all copied or binary assets cannot.
from collections import Counter
pat=re.compile(r'(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)')
def logical(k):
 match=pat.fullmatch(k)
 return ('compiled',match.group(1),match.group(2)) if match else ('stable',k)
if len(expect)!=412 or Counter(logical(k) for k in have)!=Counter(logical(k) for k in expect):
 missing=Counter(logical(k) for k in expect)-Counter(logical(k) for k in have)
 extra=Counter(logical(k) for k in have)-Counter(logical(k) for k in expect)
 print('HARK_HEADER_SLEIGH_BUILD files_expected=412 actual='+str(len(have)))
 for label,entries in [('missing',missing),('extra',extra)]:
  print('HARK_LOGICAL_MISMATCH side='+label+' count='+str(sum(entries.values())))
  for key,n in sorted(entries.items())[:16]:
   print('HARK_LOGICAL_DIGEST side='+label+' kind='+key[0]+' count='+str(n)+' sha256='+hashlib.sha256(repr(key).encode()).hexdigest())
 raise SystemExit(1)
actual={}
for key,x in have.items():
 with x.open('rb') as f: actual[key]=hashlib.file_digest(f,'sha256').hexdigest()
patch='css/hark-ios-fade.css'
if actual.get(patch)!='1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c':
 print('HARK_HEADER_SLEIGH_BUILD bad_header_css');raise SystemExit(1)
copied=[k for k in expect if logical(k)[0]=='stable' and k not in {patch,'index.html'}]
if any(actual.get(k)!=expect[k] for k in copied):
 print('HARK_HEADER_SLEIGH_BUILD unrelated_stable_asset_changed');raise SystemExit(1)
global_styles=[f for f in have if f.startswith('static/css/appInit.') and f.endswith('.css')]
if len(global_styles)!=1:
 print('HARK_HEADER_SLEIGH_BUILD missing_global_styles');raise SystemExit(1)
styles=have[global_styles[0]].read_text()
if 'wxPaperSleighWestToEast' in styles or 'winter-paper-scene' not in styles or 'winter-paper-art' not in styles:
 print('HARK_HEADER_SLEIGH_BUILD static_scene_css_invalid');raise SystemExit(1)
assert 'seasonal-pointer-20261210-sg-tilt-r9.js' in have['index.html'].read_text() and 'demo-overlap' not in have['index.html'].read_text()
assert 'HARK_DEMO_HOST' not in have['seasonal-pointer.js'].read_text()
print('HARK_HEADER_SLEIGH_BUILD unchanged_copied='+str(len(copied)))
lines=[digest+'  ./'+key+'\n' for key,digest in sorted(actual.items())]
actual_manifest=hashlib.sha256(''.join(lines).encode()).hexdigest()
if expected_manifest=='derive' and expected_index=='derive':
 print('HARK_SG_DERIVED_BYTES manifest='+actual_manifest+' index='+actual['index.html'])
else:
 assert actual_manifest==expected_manifest and actual['index.html']==expected_index
print('HARK_SG_SEAL_EXACT_BYTES result=pass files=412 manifest='+actual_manifest+' index='+actual['index.html'])

