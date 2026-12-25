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
def fetch(fixture,historical_css):
 require(not fixture.exists());fixture.mkdir(mode=0o700)
 # Exact original public document is passed as one-time protected fixture,
 # because Cloudflare may transform HTML. Never upload or deploy its content.
 value=os.environ.get('EZ_SG_GRID_OLD_INDEX_B64','')
 require(len(value)==8524 and re.fullmatch(r'[A-Za-z0-9+/]+={0,2}',value))
 try:entry=base64.b64decode(value,validate=True)
 except Exception:raise ValueError('old_index_fixture') from None
 require(len(entry)==6391 and sha(entry)==OLD_ENTRY)
 (fixture/'index.html').write_bytes(entry);os.chmod(fixture/'index.html',0o600)
 print('HARK_SG_COMPAT_OLD_INDEX protected_fixture=1 exact_sha=1 bytes=6391 production=0')
 require(info(historical_css)==(OLD_CSS,OLD_CSS_SIZE)); target_css=fixture/'css/hark-ios-fade.css';target_css.parent.mkdir();shutil.copyfile(historical_css,target_css);os.chmod(target_css,0o600)
 targets=dict(old)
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
 print('HARK_SG_COMPAT_FETCH result=pass old_hashed=91 public_assets=91 protected_old_index=1 verified_historical_css=1 bytes='+str(sum(v[1] for v in targets.values())))
def select_new(dist,tutorial,index):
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
 require(have['index.html'][0]==index and have['css/hark-ios-fade.css'][0]==NEW_CSS)
 require(len(set(have)-t)==159)
 return have

BASE_FULL='27f826c8787e0362d8ab8cc2aa858642fbc61497c3e6fbd692a9b9d3da5455cb'
LEGACY_FULL='9141cc51d3eaf1f8eab690d3c8a9f869149204539825fee0fd88450e9ffa3f80'
BASE_ONLY='db8ce891ffd0a701b3e36a249a51e163d53fc77a684b6b61c14f6c882af76af8'
def unite(d,add):
 for p,v in add.items():
  require(p not in d or d[p]==v);d[p]=v
def write_root(target,label,base,allhash,locations):
 merged=target/label;merged.mkdir(mode=0o700)
 inventory=dict(base);unite(inventory,allhash)
 for p,want in sorted(inventory.items()):
  source=locations.get(p)
  if p=='index.html':source=locations['@'+label+'-index']
  if p=='css/hark-ios-fade.css':source=locations['@'+label+'-css']
  require(source is not None and info(source)==want)
  dest=merged/p;dest.parent.mkdir(parents=True,exist_ok=True);require(not dest.exists())
  shutil.copyfile(source,dest)
 reread={p.relative_to(merged).as_posix():info(p) for p in merged.rglob('*') if p.is_file()}
 require(reread==inventory)
 (target/(label+'-manifest.json')).write_text(json.dumps({p:{'sha256':x[0],'bytes':x[1]} for p,x in sorted(reread.items())},sort_keys=True)+'\n')
 return reread
E2_ENTRY='000ff4c7c70220e87338210c6c6c58e37086a8f02fe7afe1300ee7d2248f0231'
E2_LIVE_MANIFEST='916ba1702bee565cadc969e6058e65d743e14725f37d42a7b039b7f5bf6c5ea4'
E2_ROLLBACK_MANIFEST='ec5deeb550ea6911f68b43d18e9510052fb116c467c04e8258882df0bbe34dc2'
E2_NGINX='ccf0db705f56d3980c7cb97f35383e1cab4b00a43ee44118d62653b1721617b7'
CANDIDATE='2afa1e2e92ea78de552cabcb848e5b036c9f4680'
def assemble(previous_dist,current_dist,new_dist,fixture,target,tutorial,new_index):
 require(re.fullmatch('[a-f0-9]{64}',new_index) and new_index not in (OLD_ENTRY,NEW_ENTRY,E2_ENTRY))
 current=select_new(previous_dist,tutorial,NEW_ENTRY);new=select_new(current_dist,tutorial,E2_ENTRY)
 require(fullcanon(current)==BASE_FULL and current['index.html'][1]==6391 and current['css/hark-ios-fade.css'][1]==2365)
 ch={p:v for p,v in current.items() if FILE.fullmatch(p)}
 nh={p:v for p,v in new.items() if FILE.fullmatch(p)}
 require(len(ch)==len(nh)==124 and all(ch.get(p)==v for p,v in common.items()))
 currentonly={p:v for p,v in ch.items() if p not in common}
 require(len(currentonly)==91 and sum(v[1] for v in currentonly.values())==2508814 and canonical(currentonly)==BASE_ONLY)
 require(not set(old)&set(current))
 legacy={p:v for p,v in current.items() if p not in currentonly};unite(legacy,old)
 legacy['index.html']=(OLD_ENTRY,OLD_INDEX_SIZE);legacy['css/hark-ios-fade.css']=(OLD_CSS,OLD_CSS_SIZE)
 require(len(legacy)==266 and fullcanon(legacy)==LEGACY_FULL)
 require({p for p in set(current)&set(legacy) if current[p]!=legacy[p]}=={'index.html','css/hark-ios-fade.css'})
 require(sum(current[p]==legacy[p] for p in set(current)&set(legacy))==173)
 # Independently read live SG roots before this control was pinned; reconstruct
 # both existing 357-file compatible inventories rather than assume old R11.
 live_current=dict(current);unite(live_current,old)
 live_legacy=dict(legacy);unite(live_legacy,currentonly)
 require(len(live_current)==len(live_legacy)==357 and set(live_current)==set(live_legacy))
 require(fullcanon(live_current)=='dc609041956876f91a664e899937dba30f042e1026080e055b0305b148b5903d')
 require(fullcanon(live_legacy)=='4349e1cbd8cad3269db6a51ba8dfbd287affd6ca5b8acead6661596fd4e720ef')
 require({p for p in live_current if live_current[p]!=live_legacy[p]}=={'index.html','css/hark-ios-fade.css'})
 live_hashed={p:v for p,v in live_current.items() if FILE.fullmatch(p)}
 live_tutorial={p:v for p,v in live_current.items() if p.startswith('theme/metron/img/tutorial/') and p.lower().endswith('.webp')}
 require(len(live_hashed)==215 and fullcanon(live_hashed)=='2b6b4293ae0ad15a9306d0356bc476284a40ccfb07c3fd93768583da7c82cf85')
 require(len(live_tutorial)==107 and fullcanon(live_tutorial)=='e89351069bd24fa263dd2fec6c2f65aec92fbbb34872bdb24fd583382f7591f6')
 # Reconstruct the exact E2 active and E1 backward-compatible deployment roots.
 prior=current;ph=ch;current=new;ch=nh
 new=select_new(new_dist,tutorial,new_index)
 nh={p:v for p,v in new.items() if FILE.fullmatch(p)}
 def plain(d,h):return {p:v for p,v in d.items() if p not in h and p!='index.html'}
 require(len(nh)==124 and all(ch.get(p)==v and nh.get(p)==v for p,v in common.items()))
 require(plain(prior,ph)==plain(current,ch)==plain(new,nh))
 livehash=dict(old);unite(livehash,ph);unite(livehash,ch)
 require(len(livehash)==282 and len(set(ch)-set(old)-set(ph))==67)
 e2=dict(current);unite(e2,livehash)
 e1=dict(prior);unite(e1,livehash)
 require(len(e1)==len(e2)==424 and set(e1)==set(e2))
 require(fullcanon(e2)==E2_LIVE_MANIFEST and fullcanon(e1)==E2_ROLLBACK_MANIFEST)
 require({p for p in e2 if e2[p]!=e1[p]}=={'index.html'})
 allhash=dict(livehash);unite(allhash,nh)
 newextra={p:v for p,v in allhash.items() if p not in livehash}
 currentextra={p:v for p,v in allhash.items() if p not in nh}
 require(len(newextra)>0 and len(currentextra)>0 and len(allhash)==len(set(livehash)|set(nh)))
 locations={p:fixture/p for p in old}
 for d,dist in ((prior,previous_dist),(current,current_dist),(new,new_dist)):
  for p in d:
   if p not in locations:locations[p]=dist/p
 for lbl,dist in [('current',current_dist),('new',new_dist)]:
  locations['@'+lbl+'-index']=dist/'index.html';locations['@'+lbl+'-css']=dist/'css/hark-ios-fade.css'
 require(not target.exists());target.mkdir(mode=0o700)
 (target/'old').mkdir(mode=0o700);shutil.copyfile(fixture/'index.html',target/'old/index.html')
 require(info(target/'old/index.html')==legacy['index.html'])
 (target/'previous').mkdir(mode=0o700);shutil.copyfile(previous_dist/'index.html',target/'previous/index.html')
 require(info(target/'previous/index.html')==prior['index.html'])
 views={label:write_root(target,label,base,allhash,locations) for label,base in [('current',current),('new',new)]}
 require(set(views['current'])==set(views['new']) and {k for k in views['new'] if views['new'][k]!=views['current'][k]}=={'index.html'})
 require(len(views['new'])==266+len(currentextra)==424+len(newextra))
 scope={'files':len(views['new']),'index':{'old':OLD_ENTRY,'previous':NEW_ENTRY,'current':E2_ENTRY,'new':new_index},'indexBytes':{'old':OLD_INDEX_SIZE,'previous':prior['index.html'][1],'current':current['index.html'][1],'new':new['index.html'][1]},'css':{'current':NEW_CSS,'new':NEW_CSS}}
 (target/'compat-scope.json').write_text(json.dumps(scope,sort_keys=True)+'\n')
 # Bind the exact candidate Shop chunk, even when it is reused by E2, so the
 # isolated omission negative control always targets an actual E3 module.
 shops={p:{'sha256':v[0],'bytes':v[1]} for p,v in nh.items() if re.fullmatch(r'static/js/Shop\.[A-Za-z0-9_-]{8,}\.js',p)}
 require(len(shops)==1)
 proof={'source':CANDIDATE,'current_source':'54f55ad9146dbf16a9d2552875ab79fd7452670a','previous_source':'304eed04dfa6ab646cf27b639011cab85539c996','legacy_original_manifest_sha256':LEGACY_FULL,'previous_original_manifest_sha256':BASE_FULL,'current_original_manifest_sha256':fullcanon(current),'live_preflight':{'previous_merged_manifest_sha256':E2_ROLLBACK_MANIFEST,'current_merged_manifest_sha256':E2_LIVE_MANIFEST,'files_per_root':424,'hashed_count':282,'hashed_manifest_sha256':fullcanon(livehash),'tutorial_count':107,'tutorial_manifest_sha256':fullcanon(live_tutorial),'origin_8447_8448_index_sha256':E2_ENTRY,'nginx_config_sha256':E2_NGINX},
 'root_files':scope['files'],'candidate_original_files':266,'old_hashed_extra':len(old),'previous_hashed':len(ph),'current_hashed':len(ch),'candidate_hashed':len(nh),'hashed_union':len(allhash),'new_only_for_rollback':len(newextra),'predecessor_only_for_candidate':len(currentextra),
 'index':scope['index'],'index_bytes':scope['indexBytes'],'css':scope['css'],
 'current_rollback_manifest_sha256':fullcanon(views['current']),'candidate_compat_manifest_sha256':fullcanon(views['new']),
 'candidate_shop':shops,'rollback_extra':{p:{'sha256':v[0],'bytes':v[1]} for p,v in sorted(newextra.items())},'candidate_extra':{p:{'sha256':v[0],'bytes':v[1]} for p,v in sorted(currentextra.items())},'production':0}
 (target/'CACHE_COMPAT.json').write_text(json.dumps(proof,sort_keys=True)+'\n')
 print('HARK_SG_GRID_COMPAT_MERGE roots=2 entry_docs=4 root_files='+str(scope['files'])+' new_hashes_for_rollback='+str(len(newextra))+' prior_hashes_for_candidate='+str(len(currentextra))+' old_current_verified=1 same_path_collision_identical=1 production=0')
if sys.argv[1]=='fetch':fetch(Path(sys.argv[3]),Path(sys.argv[4]))
elif sys.argv[1]=='assemble':assemble(*map(Path,sys.argv[3:9]),sys.argv[9])
else:raise SystemExit(78)
