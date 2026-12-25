from pathlib import Path,PurePosixPath
from hashlib import sha256
import subprocess,re,sys,shutil,os,json
from html.parser import HTMLParser
def digest(x):return sha256(Path(x).read_bytes()).hexdigest()
def must(ok):
 if not ok:raise SystemExit('SG production artifact guard failed')
ROOT={'index.html','landing01.html','seasonal-pointer.js','seasonal-pointer-20261210-sg-tilt-r9.js','seasonal-pointer.css','favicon.ico','favicon-32x32.png','apple-touch-icon.png'}
POINTER='seasonal-pointer-20261210-sg-tilt-r9.js'
def allowed(n):
    p=PurePosixPath(n)
    must(not p.is_absolute() and re.fullmatch(r'[A-Za-z0-9_./-]+',n) and not any(i.startswith('.') for i in p.parts))
    if p.parts[0] in ('theme','Wxqq123') or n=='SMOKE_RESULT.txt': return False
    must(p.name!='sup.json' and p.suffix.lower() not in ('.php','.phtml','.phar','.cgi','.sh','.pem','.key'))
    if len(p.parts)==1:
        must(n in ROOT)
        return True
    if n=='public/sw.jpg': return True
    must(p.parts[0] in {'static','images','css','anniversary'} and p.suffix.lower() in {'.css','.js','.json','.mjs','.png','.jpg','.jpeg','.gif','.webp','.ico','.svg','.mp4','.webm','.avif','.woff','.woff2','.ttf','.otf'})
    return True


class EntryScripts(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.sources=[]
 def handle_starttag(self,t,attrs):
  if t=='script':
   self.sources.extend(v for k,v in attrs if k=='src' and v)
def html_guard(path):
 p=EntryScripts();p.feed(path.read_text());p.close()
 must([x for x in p.sources if 'seasonal-pointer' in x]==['./'+POINTER])
root,out,scope_path,tutorial_path=map(Path,sys.argv[1:5])
source,manifest,index=sys.argv[5:8]
compat,candidate_view,grid_receipt,compat_receipt=map(Path,sys.argv[8:12])
must(source=='2afa1e2e92ea78de552cabcb848e5b036c9f4680')
must(re.fullmatch('[a-f0-9]{64}',manifest) and re.fullmatch('[a-f0-9]{64}',index))
must(digest(root/'index.html')==index)
must(digest(scope_path)=='6e4d669969403cb9e58e3ae202be289121960c063aa5a199566ed7b2ac701be5')
must(digest(tutorial_path)=='f10742652b86ed3b19a2bec1a8c3cdb2a1715d91b83282229949aa07d4ede634')
tutorial=tutorial_path.read_text().splitlines();must(len(tutorial)==107)
# The tutorial subtree is carried from the verified old SG root, NOT from this package.
# Its original Git path/blob manifest is checked against the exact source here.
gitrows=subprocess.check_output(['git','ls-tree','-r',source,'--','public/theme/metron/img/tutorial']).decode().splitlines()
got=[]
for line in gitrows:
 meta,path=line.split('\t',1)
 if path.lower().endswith('.webp'):
  mode,kind,blob=meta.split();must(mode=='100644' and kind=='blob')
  got.append(blob+'  '+path[len('public/'):])
must(set(got)==set(tutorial) and len(set(got))==107)
staged=out/'dist';staged.mkdir(exist_ok=False)
picked=[]
for f in sorted(root.rglob('*')):
 must(not f.is_symlink() and (f.is_file() or f.is_dir()))
 if f.is_file():
  n=f.relative_to(root).as_posix()
  if allowed(n):
   dest=staged/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dest);picked.append(n)
must(len(picked)==159 and set(ROOT)<=set(picked))
# Carry only exact verified hashed predecessor files from the tested candidate union.
c=json.loads(compat.read_text())
must(c['source']==source and c['current_source']=='54f55ad9146dbf16a9d2552875ab79fd7452670a' and c['previous_source']=='304eed04dfa6ab646cf27b639011cab85539c996' and c['index']['new']==index and c['production']==0)
must(c['candidate_original_files']==266 and c['predecessor_only_for_candidate']==len(c['candidate_extra']) and c['root_files']==266+len(c['candidate_extra']))
hashed=re.compile(r'^static/(?:js|css|img)/[^/]+\.[A-Za-z0-9_-]{8,}\.(?:js|css|webp|png|jpg|jpeg|svg|ico|woff2?|ttf|eot)$')
for n,v in sorted(c['candidate_extra'].items()):
 must(hashed.fullmatch(n) and n not in picked and allowed(n))
 f=candidate_view/n
 must(f.is_file() and not f.is_symlink() and digest(f)==v['sha256'] and f.stat().st_size==v['bytes'])
 dest=staged/n;dest.parent.mkdir(parents=True,exist_ok=True);must(not dest.exists());shutil.copyfile(f,dest);picked.append(n)
picked.sort()
must(len(picked)==159+len(c['candidate_extra'])==c['root_files']-107)
# All 107 tutorial files remain outside the package; every packaged byte must
# match the exact tested candidate compatibility root.
must(all(digest(staged/n)==digest(candidate_view/n) for n in picked))
g=json.loads(grid_receipt.read_text())
must(g['source']==source and g['layoutGrid']=='3+3' and len(g['rows'])==20 and g['screenshots']==24 and g['production'] is False and g['deployed'] is False)
must(compat_receipt.is_file() and compat_receipt.stat().st_size<=16000)
must(sum(l.startswith('HARK_SG_COMPAT_EVIDENCE ') for l in compat_receipt.read_text().splitlines())==32)
must(sum(l.startswith('HARK_SG_GRID_ROLLBACK_EVIDENCE ') for l in compat_receipt.read_text().splitlines())==4)
must(c['live_preflight']['files_per_root']==424 and c['live_preflight']['hashed_count']==282 and c['root_files']==424+c['new_only_for_rollback'])

must(not any(x.startswith(('theme/','Wxqq123/')) or 'demo-overlap' in x for x in picked))
for p in (staged/'index.html',staged/'landing01.html'):html_guard(p)
for name in ('seasonal-pointer.js',POINTER,'seasonal-pointer.css'):
 must(digest(staged/name)==digest(Path('public')/name))
for p in ['filelist.txt','FILE_SHA256SUMS','INFO.txt']:must(not (out/p).exists())
(out/'filelist.txt').write_text(''.join(n+'\n' for n in picked),encoding='ascii')
(out/'FILE_SHA256SUMS').write_text(''.join(f'{digest(staged/n)}  {n}\n' for n in picked),encoding='ascii')
shutil.copyfile(root/'SMOKE_RESULT.txt',out/'SMOKE_RESULT.txt')
scope=json.loads(scope_path.read_text())
must(scope['candidate']=='304eed04dfa6ab646cf27b639011cab85539c996')
scope['baseline_candidate']=scope['candidate'];scope['baseline_scope_sha256']=digest(scope_path)
scope['candidate']=source;scope['chain'].extend(['54f55ad9146dbf16a9d2552875ab79fd7452670a',source])
scope['approved_demo']='7b7318f5debc84ae59ad3f319092f1d4b35aea87'
scope['notice_snow']={'live_demo_run':51652698295,'changed_paths':['src/views/dashboard/Dashboard.vue','src/components/common/WinterCardSnow.vue','src/assets/styles/components/_winter-snow.scss'],'production_registration_preserved':True,'period_grid_preserved':True}
scope['shop_period']={'changed_path':'src/views/shop/Shop.vue','before_blob':'3f064f1801b0c6bd5478c9069f17f02ec42c9144','after_blob':'f4343d0ae904de773f96124fe54a4cc62b7af9dd','additions':4,'deletions':5,'grid':'3+3','selected_check_only':True,'disabled_x_retained':True,'prior_preview_run':51516325772}
(out/'FEATURE_SCOPE.json').write_text(json.dumps(scope,sort_keys=True)+'\n')
shutil.copyfile(compat,out/'CACHE_COMPAT.json')
shutil.copyfile(grid_receipt,out/'GRID_RECEIPT.json')
shutil.copyfile(compat_receipt,out/'COMPAT_RECEIPT.txt')
shutil.copyfile(tutorial_path,out/'TUTORIAL_GIT_BLOBS.txt')
(out/'INFO.txt').write_text(f'source_commit={source}\napproved_demo=7b7318f5debc84ae59ad3f319092f1d4b35aea87\nrun={os.environ["GITHUB_RUN_ID"]}\ncontrol={os.environ["GITHUB_SHA"]}\nmanifest_sha256={manifest}\nindex_sha256={index}\ncompiled_files=412\nfiles={len(picked)}\nproduction=0\n',encoding='ascii')
(out/'TUTORIAL_POLICY.json').write_text(json.dumps({'files':107,'source_git_blob_manifest_sha256':'f10742652b86ed3b19a2bec1a8c3cdb2a1715d91b83282229949aa07d4ede634','sg_existing_sha256_manifest':'357d020c7324dce9858993d1801bb35f4bf0c53f59d953c13e2b665edce6d411','copy_old_root_only':True,'packaged':False},sort_keys=True)+'\n')
print('HARK_SG_STATIC_ALLOWLIST result=pass base_files=159 packaged_files='+str(len(picked))+' theme_writes=0 tutorial_verified_git_blobs=107 quadruple_hash_union=1')
