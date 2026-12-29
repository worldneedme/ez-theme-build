"""Original strict legacy gate, bound to a shared exact fresh build; no deployment."""
import json,hashlib,os,re,shutil,subprocess,sys,time
from pathlib import Path
ui=b.W/'ui-control';historic=b.W/'ui-historic';old=b.W/'width-old';release=b.W/'width-release-control';oldwire=b.P/'width-old-wire';extra=b.P/'width-extra.json'
def prepare():
 import tarfile
 z=n.read(extra);pr=n.read(n.extra)
 req(b.git(old,'rev-parse','HEAD')==z['width_old_ref'] and not b.git(old,'status','--porcelain'))
 req(b.git(old,'rev-parse','HEAD:dist')==z['width_old_tree'])
 for path,k in (('INFO.txt','width_old_info_blob'),('SHA256SUMS','width_old_sums_blob'),('dist/index.html','width_old_index_blob'),('ez-theme-dist.tar.gz','width_old_archive_blob')):
  f=old/path;req(f.is_file() and not f.is_symlink() and b.git(old,'rev-parse','HEAD:'+path)==z[k] and b.git(old,'hash-object',path)==z[k])
 req((old/'INFO.txt').read_text().splitlines()==['run='+z['width_old_build_run'],'source_commit='+z['width_old_source'],'full_run='+z['width_old_full_run']])
 sums=dict((v.split('  ',1)[1],v.split('  ',1)[0]) for v in (old/'SHA256SUMS').read_text().splitlines())
 req(sums=={'ez-theme-dist.tar.gz':z['width_old_archive_sha256'],'dist/index.html':z['width_old_index_sha256'],'dist/SMOKE_RESULT.txt':z['width_old_smoke_sha256']})
 for name,digest in sums.items():
  with (old/name).open('rb') as f:req(hashlib.file_digest(f,'sha256').hexdigest()==digest)
 archive=old/'ez-theme-dist.tar.gz';req(archive.stat().st_size==65610219)
 data=b.mapfiles(old/'dist');req(len(data)==416 and sum(f.stat().st_size for f in data.values())==72600376)
 with tarfile.open(archive,'r:gz') as t:
  seen=set()
  for member in t:
   path=member.name
   if path in ('.','./'):req(member.isdir());continue
   if path.startswith('./'):path=path[2:]
   req(path and not path.startswith('/') and not any(k in ('','.','..') for k in path.split('/')))
   if member.isdir():continue
   req(member.isfile() and path in data and path not in seen and member.size==data[path].stat().st_size);seen.add(path)
   with t.extractfile(member) as f, data[path].open('rb') as a:req(hashlib.file_digest(f,'sha256').hexdigest()==hashlib.file_digest(a,'sha256').hexdigest())
  req(seen==set(data))
 req(data['BUILD_RUN_ID'].read_text().strip()==z['width_old_build_run'] and data['SOURCE_COMMIT'].read_text().strip()==z['width_old_source'])
 p=b.W/'proof';manifest=p/'FILE_SHA256SUMS';req(b.git(p,'rev-parse','HEAD')==pr['proof_ref'] and b.h(manifest.read_bytes())==z['width_old_proof_sha256'])
 req(b.git(release,'rev-parse','HEAD')=='b78747aa1547f0618574177256402d177044a029' and not b.git(release,'status','--porcelain'))
 verifier=release/'ci/hark-snow-b-release-files.py';req(b.git(release,'hash-object',str(verifier))=='0057aea55a4abdc475429115a8b1634093e14d7f')
 req(subprocess.check_output([sys.executable,'-I','-B',str(verifier),str(old/'dist'),str(manifest),'stamped','--wire'],stderr=subprocess.DEVNULL,text=True).strip()==z['width_old_wire_sha256'])
 stamped={'BUILD_RUN_ID','SOURCE_COMMIT','SMOKE_RESULT.txt'}
 actual={k:b.h(f.read_bytes()) for k,f in data.items() if k not in stamped}
 req(len(actual)==413 and b.h(''.join(digest+'  ./'+name+'\n' for name,digest in sorted(actual.items())).encode())==z['width_old_manifest_sha256'])
 req({k for k in actual if b.blocked(k)}==b.EXCLUDED and not oldwire.exists())
 oldwire.mkdir(mode=0o700)
 for k,f in data.items():
  if k in stamped or k in b.EXCLUDED:continue
  dest=oldwire/k;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dest)
 files=b.mapfiles(oldwire);rows=[[k,b.h(f.read_bytes()),f.stat().st_size] for k,f in sorted(files.items())]
 req(len(files)==409 and b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==z['width_old_wire_sha256'] and b.h(files['index.html'].read_bytes())==z['width_old_index_sha256'])
 req(b.git(ui,'rev-parse','HEAD')=='19196be69afe45a50d4dea4368b036d94fda72fa' and not b.git(ui,'status','--porcelain'))
 original=ui/'ci/hark-demo-width-matrix-snow-b-r4.cjs';req(b.git(ui,'hash-object',str(original))=='99b2cb64a0482c4f4fc52dd1932c2ba95d4d9dd2')
 s=original.read_text();req(re.search(r"const BASELINE='([a-f0-9]{64})';",s).group(1)==z['width_old_index_sha256'])
 # Only transport is adapted: two verified loopback servers instead of the historic fixed alias.
 for before,after in (('async function serve() {',"async function serve(rootPath='dist') {"),("const root = path.resolve('dist');","const root = path.resolve(rootPath);"),('let local;','let local,oldLocal;'),("pre=await capture(browser,demourl,BASELINE,'before');","oldLocal=await serve('old-dist');\n   pre=await capture(browser,oldLocal.base,BASELINE,'before');"),("await local.close();","await local.close();\n   if(oldLocal)await oldLocal.close();")):
  req(s.count(before)==1);s=s.replace(before,after,1)
 script=b.P/'width-local-pair.cjs';script.write_text(s);script.chmod(0o600)
 req(b.git(historic,'rev-parse','HEAD')==pr['historical_ref'] and not b.git(historic,'status','--porcelain'))
 f=historic/'harness/notice-fixture.readonly';req(f.is_file() and not f.is_symlink() and b.h(f.read_bytes())==pr['historical_fixture_sha256'])
 shutil.rmtree(old)
 print('EZ_WIDTH_ARCHIVE verified_archive=1 manifest413=1 wire409=1 stamp3=1 tar_equal416=1 exact_old_index=1 two_local_origins=1 original_comparator=1 no_values=1 production=0',flush=True)
def run():
 req(engine in ('chromium','webkit'));ext=wire();z=n.read(n.extra);oldproof=n.read(extra)
 image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
 req(subprocess.check_output(['docker','image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',image],text=True).strip()=='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64')
 node=Path(shutil.which('node')).resolve();req(subprocess.check_output([str(node),'--version'],text=True).strip()=='v22.24.0')
 play=b.P/'ez-faq-playwright';codec=historic/'harness/notice-fixture.readonly';script=b.P/'width-local-pair.cjs'
 io=b.P/'legacy-width-io';io.mkdir(mode=0o700);(io/'dist').mkdir();(io/'old-dist').mkdir();(io/'ez-faq-playwright').mkdir();(io/'notice-deploy-workflow.yml').touch(mode=0o600)
 for src in (io,script,oldwire,codec,play,node,b.wire):req(src.exists() and not src.is_symlink() and ',' not in str(src))
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none','--workdir','/hark-run']
 env={'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','GITHUB_ACTIONS':'true','CI':'true','RUNNER_ENVIRONMENT':'github-hosted','RUNNER_TEMP':'/hark-run','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','NOTICE_ONLINE':'0','HARK_PARITY_ENGINE':engine,'HARK_WIDTH_EXPECTED_INDEX':ext['index2']}
 for k,v in env.items():cmd+=['--env',k+'='+v]
 for src,dst,ro in ((io,'/hark-run',False),(b.wire,'/hark-run/dist',True),(script,'/hark/width.cjs',True),(oldwire,'/hark-run/old-dist',True),(codec,'/hark-run/notice-deploy-workflow.yml',True),(play,'/hark-run/ez-faq-playwright',True),(node,'/hark/node',True)):
  cmd+=['--mount','type=bind,src='+str(src)+',dst='+dst+(',readonly' if ro else '')]
 limit=300 if engine=='chromium' else 600
 cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL',str(limit),'/hark/node','/hark/width.cjs']
 logfile=b.P/'legacy-width-native.log'
 with logfile.open('xb') as f:
  os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=limit+30).returncode
 req(logfile.stat().st_size<=8388608)
 if rc!=0:
  safe=[x for x in logfile.read_text(errors='replace').splitlines() if re.fullmatch(r'HARK_WIDTH_(BLOCKED (route [0-9]{3,4} (light|dark) [a-z0-9-]{1,24}|phase=bootstrap_or_proof)|GEOMETRY width [0-9]{3,4}/[0-9]{3,4}/(light|dark) [a-z0-9-]{1,24})',x)]
  if len(safe)==1:print(safe[0],flush=True)
 req(rc==0)
 lines=logfile.read_text().splitlines();rows=[x[18:] for x in lines if x.startswith('HARK_WIDTH_RESULT ')]
 req(len(rows)==1 and len(rows[0])<700);summary=json.loads(rows[0]);fixes=summary.pop('fixes')
 req(type(fixes)is int and fixes==0 and summary=={'engine':engine,'mode':'prepost','rows':208,'widths':11,'baseline':oldproof['width_old_index_sha256'],'index':ext['index2']})
 data=[x[16:] for x in lines if x.startswith('HARK_WIDTH_RECT ')];req(len(data)==208);seen=set()
 for line in data:
  row=json.loads(line);req(set(row)=={'view','route','old','new','home','overflow'})
  req(re.fullmatch(r'(320/700|390/844|576/900|577/900|768/1024|769/1024|904/900|905/900|1024/850|1440/900|1920/1080)/(light|dark)',row['view']) and re.fullmatch(r'[a-z0-9-]{1,24}',row['route']))
  key=(row['view'],row['route']);req(key not in seen);seen.add(key)
  req(type(row['overflow']) is int and row['overflow']==0)
  for v in (row['old'],row['new'],row['home']):req(isinstance(v,list) and len(v)==3 and all(type(x) in (int,float) and 0<=x<=4096 for x in v))
 out=io/'hark-width-visual';req(out.is_dir() and not out.is_symlink())
 names={'-'.join((side,str(w),route))+'.png' for side in ('before','after') for w in (390,1024,1440) for route in ('dashboard','profile')}
 req({x.name for x in out.iterdir()}==names)
 for x in out.iterdir():req(x.is_file() and not x.is_symlink() and 0<x.stat().st_size<=8388608 and x.open('rb').read(8)==b'\x89PNG\r\n\x1a\n')
 wire();print('EZ_B12_WIDTH_STRICT engine='+engine+' rows208=1 widths11=1 fixes0=1 overflow0=1 png12_in_runner=1 old_exact_archive=1 new_exact_wire=1 paired_local=1 fixed_live=0 no_upload=1 production=0',flush=True)
