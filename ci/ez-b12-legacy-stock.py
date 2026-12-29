"""Original strict legacy gate, bound to a shared exact fresh build; no deployment."""
import json,hashlib,os,re,shutil,subprocess,sys,time
from pathlib import Path
scope=b.P/'legacy-stock-extra.json';legacy=b.W/'stock-legacy-control';stock=b.W/'stock-control';oldsource=b.W/'stock-old-source';fixture=b.W/'stock-old-fixture';hide=b.W/'stock-hide-proof'
def prepare():
 z=n.read(scope)
 f='src/views/shop/Shop.vue'
 # The current admitted private B12 carries the exact approved display-only hide blob.
 req(b.git(b.W/'exit-source','rev-parse','HEAD:'+f)==z['stock_hide_blob'])
 req(b.git(legacy,'rev-parse','HEAD')=='a75dac35883a6cb67c7e7fd97b1b5c2c929004e1' and b.git(legacy,'rev-parse','HEAD:ci/hark-shop-period-grid-run.cjs')=='cea033b8b4376183d37556796394cc40c3097047')
 req(b.git(stock,'rev-parse','HEAD')=='d96a91ee53f9ceb22506542adf348dcbae1724e7')
 for path,blob in (('ci/ez-shop-stock-native-suffix.cjs','78eca3a98f091c5ec58da7c8384e2ce9ab08bd4e'),('ci/ez-shop-stock-build.sh','ba79a733afa5b49f136b5719152c80d100cdc71a')):
  req(b.git(stock,'rev-parse','HEAD:'+path)==blob and b.git(stock,'hash-object',path)==blob)
 for p,key in ((oldsource,'stock_baseline_source'),(hide,'stock_hide_source'),(fixture,'stock_fixture_ref')):
  req(p.is_dir() and not p.is_symlink() and b.git(p,'rev-parse','HEAD')==z[key] and not b.git(p,'status','--porcelain'))
  for args in (['--get','core.sshCommand'],['--get-regexp',r'^http\\..*\\.extraheader$']):
   req(subprocess.run(['git','-C',str(p),'config','--local',*args],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==1)
 req(b.git(hide,'show','-s','--format=%P','HEAD')==z['stock_baseline_source'])
 req(b.git(hide,'diff','--name-status','--no-renames','HEAD^','HEAD')=='M\t'+f)
 for p,k in ((oldsource,'stock_baseline_blob'),(hide,'stock_hide_blob')):
  req(b.git(p,'rev-parse','HEAD:'+f)==z[k] and b.git(p,'hash-object',f)==z[k])
 aa,cc=(p.joinpath(f).read_bytes() for p in (oldsource,hide));import difflib
 req(aa[:aa.index(b'<style')]==cc[:cc.index(b'<style')]);diff=list(difflib.ndiff(aa.decode().splitlines(),cc.decode().splitlines()))
 req(len([x for x in diff if x.startswith('+ ')])==2 and not any(x.startswith('- ') for x in diff))
 a=fixture/'harness/notice-fixture.readonly';req(a.is_file() and not a.is_symlink() and b.h(a.read_bytes())==z['stock_fixture_sha256'])
 adapter=(stock/'ci/ez-shop-stock-build.sh').read_text();req(adapter.count("<<'PY'")==3)
 code=adapter.split("<<'PY'\n")[3].split('\nPY\n')[0]
 target=b.P/'legacy-stock-stock-native.cjs';req(not target.exists())
 subprocess.run([sys.executable,'-I','-B','-c',code,str(legacy/'ci/hark-shop-period-grid-run.cjs'),str(stock/'ci/ez-shop-stock-native-suffix.cjs'),str(target)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 target.chmod(0o600);req(target.stat().st_size<=1000000)
 fixture_copy=b.P/'legacy-stock-notice-fixture';req(not fixture_copy.exists());fixture_copy.write_bytes(a.read_bytes());fixture_copy.chmod(0o600)
 req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2' and subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 out=b.P/'legacy-stock-old-dist';req(not out.exists())
 for label,cmd,limit in (('npm',['npm','ci','--ignore-scripts','--no-audit','--no-fund'],480),('build',['npm','run','build','--','--outDir',str(out)],420)):
  with (b.P/('legacy-stock-old-'+label+'.log')).open('xb') as log:
   os.fchmod(log.fileno(),0o600);req(subprocess.run(cmd,cwd=oldsource,stdout=log,stderr=subprocess.STDOUT,timeout=limit).returncode==0)
 files=b.mapfiles(out);req(len(files)==412 and 'index.html' in files and any(k.startswith('static/js/Shop.') for k in files))
 req(not b.git(oldsource,'diff','--name-only'));shutil.rmtree(oldsource);shutil.rmtree(fixture);shutil.rmtree(hide)
 print('EZ_STOCK_OLD_PROOF exact_immutable_source=1 approved_hide_blob=1 fixture=1 old_files412=1 new_wire409=1 no_values=1 production=0',flush=True)

def run():
 z=n.read(scope)
 legacy_file=b.P/'legacy-stock-stock-native.cjs';req(legacy_file.is_file() and not legacy_file.is_symlink())
 # Run the original body byte-for-byte; receipt metadata is legacy source context, not a B12 one-file claim.
 image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
 req(subprocess.check_output(['docker','image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',image],text=True).strip()=='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64')
 node=Path(shutil.which('node')).resolve();req(subprocess.check_output([str(node),'--version'],text=True).strip()=='v22.24.0')
 p=b.P/'legacy-stock-io';p.mkdir(mode=0o700)
 for k in ('shop-period-before','shop-period-after','ez-faq-playwright'):(p/k).mkdir()
 (p/'notice-deploy-workflow.yml').touch(mode=0o600)
 old=b.P/'legacy-stock-old-dist';fixture_path=b.P/'legacy-stock-notice-fixture';play=b.P/'ez-faq-playwright'
 for src in (old,b.wire,play,fixture_path,legacy_file,node,p):req(src.exists() and not src.is_symlink() and ',' not in str(src))
 data=b.mapfiles(b.wire);rows=[[k,b.h(v.read_bytes()),v.stat().st_size] for k,v in sorted(data.items())]
 ext=wire();req(len(data)==409 and b.h(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode('ascii'))==ext['wire'])
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none']
 for k,v in {'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','GITHUB_ACTIONS':'true','CI':'true','RUNNER_TEMP':'/hark-run','HARK_UI_ONLY':'1','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','NOTICE_ONLINE':'0'}.items():cmd+=['--env',k+'='+v]
 for src,dst,ro in ((p,'/hark-run',False),(old,'/hark-run/shop-period-before',True),(b.wire,'/hark-run/shop-period-after',True),(fixture_path,'/hark-run/notice-deploy-workflow.yml',True),(play,'/hark-run/ez-faq-playwright',True),(node,'/hark/node',True),(legacy_file,'/hark/period.cjs',True)):
  cmd+=['--mount','type=bind,src='+str(src)+',dst='+dst+(',readonly' if ro else '')]
 cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL','1020','/hark/node','/hark/period.cjs']
 logfile=b.P/'legacy-stock-native.log'
 with logfile.open('xb') as f:
  os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=1050).returncode
 req(logfile.stat().st_size<=8388608)
 if rc!=0:
  rows=[v for v in logfile.read_text(errors='replace').splitlines() if re.fullmatch(r'EZ_SHOP_STOCK_BLOCKED [a-z-]{1,50} (?:timeout|assert|type|other)',v)]
  if len(rows)==1:print(rows[0],flush=True)
 req(rc==0)
 out=p/'hark-shop-period-evidence';req(out.is_dir() and not out.is_symlink())
 names={f'{e}-{w}x{h}-{t}-{s}.png' for e in ('chromium','webkit') for w,h in ((1440,900),(390,1000)) for t in ('light','dark') for s in ('before','after','comparison')}
 req({x.name for x in out.iterdir()}==names|{'receipt.json'})
 for f in out.iterdir():
  req(f.is_file() and not f.is_symlink() and f.stat().st_size<=8388608)
  if f.suffix=='.png':req(f.open('rb').read(8)==b'\x89PNG\r\n\x1a\n')
 r=json.loads((out/'receipt.json').read_text());req(set(r)=={'rows','screenshots','synthetic','deployed','production'})
 req(r['screenshots']==24 and r['synthetic'] is True and r['deployed'] is False and r['production'] is False)
 req(len(r['rows'])==20 and {(x['engine'],x['w'],x['h'],x['theme']) for x in r['rows']}=={(e,w,h,t) for e in ('chromium','webkit') for w,h in ((1440,900),(390,1000),(320,1000),(768,1024),(769,1024)) for t in ('light','dark')})
 for row in r['rows']:
  req(row['healthy_before']==2 and row['healthy_after']==0 and row['warning']==1 and row['sold_out']==1 and row['purchase_enabled']==3 and row['purchase_disabled']==1 and row['period_3x3']==4 and row['keyboard']==1 and row['no_overflow'] is True)
 print('EZ_B12_STOCK_STRICT paired20=1 png24_in_runner=1 hidden_healthy=1 warning_soldout_retained=1 original_native_purchase_navigation=1 original_geometry=1 expected_new_wire=1 no_values=1 no_upload=1 production=0',flush=True)
