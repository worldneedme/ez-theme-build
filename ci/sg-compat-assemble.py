#!/usr/bin/env python3
import sys,re,hashlib,json,os,ssl,urllib.request,urllib.error,urllib.parse,shutil,base64
from pathlib import Path,PurePosixPath
from concurrent.futures import ThreadPoolExecutor
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):return sha(p.read_bytes())
def require(q):
 if not q:raise ValueError('compat_scope')
FILE=re.compile(r'^static/(?:js|css|img)/[^/]+\.[A-Za-z0-9_-]{8,}\.(?:js|css|webp|png|jpg|jpeg|svg|ico|woff2?|ttf|eot)$')
name=Path(sys.argv[2]);scope=json.loads(name.read_text())
require(digest(name)=='5b6257d876b3c07b6d0259f27508d66b3c4c21f5185648e1b16727bcd55b03fa')
require(scope['source']=='304eed04dfa6ab646cf27b639011cab85539c996')
rows=scope['old_hashed'];require(len(rows)==124 and len({r['path'] for r in rows})==124)
require(all(FILE.fullmatch(r['path']) and re.fullmatch('[a-f0-9]{64}',r['sha256']) and type(r['bytes']) is int and 0<r['bytes']<=2000000 and r['kind'] in ('old_only','common') for r in rows))
old={r['path']:(r['sha256'],r['bytes']) for r in rows if r['kind']=='old_only'}
common={r['path']:(r['sha256'],r['bytes']) for r in rows if r['kind']=='common'}
def canonical(d):return sha(''.join(v[0]+'  '+p+'\n' for p,v in sorted(d.items())).encode())
def fullcanon(d):return sha(''.join(v[0]+'  ./'+p+'\n' for p,v in sorted(d.items())).encode())
require(len(old)==91 and len(common)==33 and sum(x[1] for x in old.values())==2498626)
require(canonical(old)=='d28f2aa1a00da1e3dc8d75e23416a9f1e573baf80248142b043d3366fda0e526')
require(sum(p.endswith('.css') for p in old)==20 and sum(p.endswith('.js') for p in old)==71)
# Historical public snapshots. The two unhashed names can appear ONLY in test
# views; neither is added to the opposite deployment root.
OLD_ENTRY='f65c5abb7bf52a43c84fc8d37d3d478df2eb7731f27982b3b121f4528487e3cf'
NEW_ENTRY='22919f788608784afca7dd71f81f8a5808b3d8f58949a9ea4baf0164e8bcfbd6'
OLD_CSS='0e583f496c07f2d6af3dcc748738f34918294ad13c9a03b5099bb8b3544a094e'
NEW_CSS='1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c'
OLD_INDEX_SIZE=6391
OLD_CSS_SIZE=1670
def info(p):
 require(p.is_file() and not p.is_symlink())
 return digest(p),p.stat().st_size
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,hdrs,newurl):return None
def fetch(fixture):
 require(not fixture.exists());fixture.mkdir(mode=0o700)
 # Exact original public document is passed as one-time protected fixture,
 # because Cloudflare may transform HTML. Never upload or deploy its content.
 value=os.environ.get('EZ_SG_COMPAT_OLD_INDEX_B64','')
 require(len(value)==8524 and re.fullmatch(r'[A-Za-z0-9+/]+={0,2}',value))
 try:entry=base64.b64decode(value,validate=True)
 except Exception:raise ValueError('old_index_fixture') from None
 require(len(entry)==6391 and sha(entry)==OLD_ENTRY)
 (fixture/'index.html').write_bytes(entry);os.chmod(fixture/'index.html',0o600)
 print('HARK_SG_COMPAT_OLD_INDEX protected_fixture=1 exact_sha=1 bytes=6391 production=0')
 targets=dict(old,**{'css/hark-ios-fade.css':(OLD_CSS,OLD_CSS_SIZE)})
 run=os.environ['GITHUB_RUN_ID'];require(re.fullmatch('[1-9][0-9]{5,}',run))
 opener=urllib.request.build_opener(NoRedirect,urllib.request.HTTPSHandler(context=ssl.create_default_context()))
 def one(pair):
  n,(expected,size)=pair
  try:
   url='https://v1.wonderx.link/'+urllib.parse.quote(n,safe='/.-_')+'?sg_compat_ci='+run
   request=urllib.request.Request(url,headers={'User-Agent':'WonderX authorized static compatibility acceptance','Accept-Encoding':'identity','Cache-Control':'no-cache'})
   with opener.open(request,timeout=25) as r:
    if r.status!=200 or urllib.parse.urlsplit(r.url).netloc!='v1.wonderx.link':return n,'status'
    data=r.read(size+1)
    if len(data)!=size or sha(data)!=expected:return n,'digest_or_size'
    target=fixture/n;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data);os.chmod(target,0o600)
    return n,'pass'
  except urllib.error.HTTPError as e:return n,'http_'+str(e.code)
  except Exception:return n,'network_or_read'
 # Low concurrency, no repeated retries. All targets are existing public files.
 with ThreadPoolExecutor(max_workers=3) as ex: results=list(ex.map(one,targets.items()))
 failures=[(n,s) for n,s in results if s!='pass']
 for n,s in failures[:10]:
  print('HARK_SG_COMPAT_FETCH result=fail status='+s+' path_sha='+sha(n.encode()))
 require(not failures)
 print('HARK_SG_COMPAT_FETCH result=pass old_hashed=91 public_assets=92 protected_old_index=1 old_css=1 bytes='+str(sum(v[1] for v in targets.values())))
def select_new(dist,tutorial):
 root={'index.html','landing01.html','seasonal-pointer.js','seasonal-pointer-20261210-sg-tilt-r9.js','seasonal-pointer.css','favicon.ico','favicon-32x32.png','apple-touch-icon.png'}
 t={x.split('  ',1)[1] for x in tutorial.read_text().splitlines()}
 require(len(t)==107 and all(p.startswith('theme/metron/img/tutorial/') and p.lower().endswith('.webp') for p in t))
 have={}
 for f in sorted(dist.rglob('*')):
  require(not f.is_symlink() and (f.is_dir() or f.is_file()))
  if not f.is_file():continue
  n=f.relative_to(dist).as_posix();p=PurePosixPath(n)
  require(not p.is_absolute() and re.fullmatch(r'[A-Za-z0-9_./-]+',n) and not any(i.startswith('.') for i in p.parts))
  if p.parts[0]=='theme' and n not in t:continue
  if p.parts[0]=='Wxqq123' or n=='SMOKE_RESULT.txt':continue
  require(p.name!='sup.json' and p.suffix.lower() not in ('.php','.phtml','.phar','.cgi','.sh','.pem','.key'))
  require(n in t or n in root or n=='public/sw.jpg' or (p.parts[0] in {'static','images','css','anniversary'} and p.suffix.lower() in {'.css','.js','.json','.mjs','.png','.jpg','.jpeg','.gif','.webp','.ico','.svg','.mp4','.webm','.avif','.woff','.woff2','.ttf','.otf'}))
  have[n]=info(f)
 require(len(have)==266 and set(root)<=set(have) and t<=set(have))
 require(have['index.html'][0]==NEW_ENTRY and have['css/hark-ios-fade.css'][0]==NEW_CSS)
 require(len(set(have)-t)==159)
 return have
def assemble(dist,fixture,target,tutorial):
 new=select_new(dist,tutorial)
 hashed={p:v for p,v in new.items() if FILE.fullmatch(p)}
 require(len(hashed)==124 and all(hashed.get(p)==x for p,x in common.items()))
 require(not set(old)&set(new))
 newonly={p:v for p,v in hashed.items() if p not in common}
 require(len(newonly)==91 and sum(x[1] for x in newonly.values())==2508814)
 require(canonical(newonly)=='db8ce891ffd0a701b3e36a249a51e163d53fc77a684b6b61c14f6c882af76af8')
 oldroot={p:x for p,x in new.items() if p not in newonly}
 oldroot.update(old)
 oldroot['index.html']=(OLD_ENTRY,OLD_INDEX_SIZE)
 oldroot['css/hark-ios-fade.css']=(OLD_CSS,OLD_CSS_SIZE)
 require(len(oldroot)==266 and not set(oldroot)&set(newonly))
 require(sum(new[p]==oldroot[p] for p in set(new)&set(oldroot))==173)
 require({p for p in set(new)&set(oldroot) if new[p]!=oldroot[p]}=={'index.html','css/hark-ios-fade.css'})
 require(set(new)-set(oldroot)==set(newonly) and set(oldroot)-set(new)==set(old))
 print('HARK_SG_COMPAT_ROOTS old266='+canonical(oldroot)+' new266='+canonical(new))
 # Each original root must be retained; create independent disposable merged
 # views with active root's own index and CSS, plus only the opposite 91 hashed.
 require(not target.exists());target.mkdir(mode=0o700)
 for label,base,extras in [('new',new,old),('old',oldroot,newonly)]:
  merged=target/label;merged.mkdir()
  for p,want in sorted({**base,**extras}.items()):
   from_old=(p in old or (label=='old' and p in ('index.html','css/hark-ios-fade.css')))
   src=(fixture if from_old else dist)/p
   require(info(src)==want)
   dst=merged/p;dst.parent.mkdir(parents=True,exist_ok=True);require(not dst.exists());shutil.copyfile(src,dst)
  reread={p.relative_to(merged).as_posix():info(p) for p in merged.rglob('*') if p.is_file()}
  require(reread=={**base,**extras} and len(reread)==357)
  (target/(label+'-manifest.json')).write_text(json.dumps({p:{'sha256':x[0],'bytes':x[1]} for p,x in sorted(reread.items())},sort_keys=True)+'\n')
  print('HARK_SG_COMPAT_MERGE side='+label+' files=357 manifest='+canonical(reread)+' active_index='+reread['index.html'][0]+' active_css='+reread['css/hark-ios-fade.css'][0]+' overwritten=0')
 # Compare both old original inventory and new original inventory to preflight
 # SG observed identity before any deployment use.
 require(fullcanon(oldroot)=='9141cc51d3eaf1f8eab690d3c8a9f869149204539825fee0fd88450e9ffa3f80')
 require(fullcanon(new)=='27f826c8787e0362d8ab8cc2aa858642fbc61497c3e6fbd692a9b9d3da5455cb')
 print('HARK_SG_COMPAT_BASELINES old_manifest=9141cc51d3eaf1f8eab690d3c8a9f869149204539825fee0fd88450e9ffa3f80 new_manifest=27f826c8787e0362d8ab8cc2aa858642fbc61497c3e6fbd692a9b9d3da5455cb both_exact=1')
 # new 266 canonical digest is anchored in exact R3 412 build and the new-only
 # aggregate; SG staged root is separately byte-checked before actual switch.
if sys.argv[1]=='fetch':fetch(Path(sys.argv[3]))
elif sys.argv[1]=='assemble':assemble(*map(Path,sys.argv[3:7]))
else:raise SystemExit(78)
