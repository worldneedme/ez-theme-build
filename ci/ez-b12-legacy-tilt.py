"""Original strict legacy gate, bound to a shared exact fresh build; no deployment."""
import json,hashlib,os,re,shutil,subprocess,sys,time
from pathlib import Path
def prepare():
 prior=n.read(n.extra);p=b.W/'tilt-control';req(p.is_dir() and not p.is_symlink() and b.git(p,'rev-parse','HEAD')=='1b077d85bc3030da55885efdce4af8bcce923025' and not b.git(p,'status','--porcelain'))
 for path,blob in (('ci/ez-demo-live-tilt-merged-r3.cjs','abd21233442ab5d83e95201d373c96f3c5e08072'),('ci/ez-demo-live-tilt-merged-r3-receipt.py','1de6216118bc295df9f39d0c633489328eddd6d0')):
  f=p/path;req(f.is_file() and not f.is_symlink() and b.git(p,'rev-parse','HEAD:'+path)==blob and b.git(p,'hash-object',str(f))==blob)
 historic=b.W/'ui-historic';codec=historic/'harness/notice-fixture.readonly';req(b.git(historic,'rev-parse','HEAD')==prior['historical_ref'] and not b.git(historic,'status','--porcelain') and codec.is_file() and not codec.is_symlink() and b.h(codec.read_bytes())==prior['historical_fixture_sha256'])
 print('EZ_B12_TILT_FIXTURE original_exact=1 no_values=1 production=0',flush=True)

def transport(io,script,codec,env,limit):
 ext=wire()
 image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
 req(subprocess.check_output(['docker','image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',image],text=True).strip()=='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64')
 node=Path(shutil.which('node')).resolve();req(subprocess.check_output([str(node),'--version'],text=True).strip()=='v22.24.0')
 play=b.P/'ez-faq-playwright'
 io.mkdir(mode=0o700);(io/'dist').mkdir();(io/'ez-faq-playwright').mkdir();(io/'codec').touch(mode=0o600);(io/'notice-deploy-workflow.yml').touch(mode=0o600);(io/'harness.cjs').touch(mode=0o600)
 for src in (io,script,codec,play,node,b.wire):req(src.exists() and not src.is_symlink() and ',' not in str(src))
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none','--workdir','/hark-run']
 e={'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','GITHUB_ACTIONS':'true','CI':'true','RUNNER_ENVIRONMENT':'github-hosted','RUNNER_TEMP':'/hark-run','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','NOTICE_ONLINE':'0',**env}
 for k,v in e.items():cmd+=['--env',k+'='+v]
 for src,dst,ro in ((io,'/hark-run',False),(b.wire,'/hark-run/dist',True),(script,'/hark-run/harness.cjs',True),(codec,'/hark-run/codec',True),(codec,'/hark-run/notice-deploy-workflow.yml',True),(play,'/hark-run/ez-faq-playwright',True),(node,'/hark/node',True)):
  cmd+=['--mount','type=bind,src='+str(src)+',dst='+dst+(',readonly' if ro else '')]
 cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL',str(limit),'/hark/node','/hark-run/harness.cjs']
 logfile=b.P/(io.name+'.log')
 with logfile.open('xb') as f:
  os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=limit+30).returncode
 req(logfile.stat().st_size<=8388608)
 return rc,logfile

def run():
 req(engine in ('chromium','webkit'));ext=wire()
 io=b.P/'legacy-tilt-tilt-io';script=b.W/'tilt-control/ci/ez-demo-live-tilt-merged-r3.cjs'
 rc,logfile=transport(io,script,b.W/'ui-historic/harness/notice-fixture.readonly',{'EZ_TILT_LOCAL_DIST':'/hark-run/dist','EZ_TILT_INDEX_SHA256':ext['index2'],'EZ_TILT_SIDE':'candidate','ENGINE':engine,'IMAGE_OUTPUT':'/hark-run/hark-real-notice-screenshots'},1170)
 if rc!=0:print('EZ_B12_TILT_NATIVE_RED engine='+engine+' no_values=1',flush=True)
 req(rc==0)
 e=dict(os.environ);e['ENGINE']=engine;e['EZ_TILT_SIDE']='candidate'
 with (b.P/'legacy-tilt-tilt-receipt.log').open('xb') as f:
  os.fchmod(f.fileno(),0o600);req(subprocess.run([sys.executable,str(b.W/'tilt-control/ci/ez-demo-live-tilt-merged-r3-receipt.py'),str(io/'hark-real-notice-screenshots')],env=e,stdout=f,stderr=subprocess.STDOUT,timeout=90).returncode==0)
 wire();print('EZ_B12_TILT_STRICT engine='+engine+' normal=10 reduced=4 local_wire=1 physical_phone=0 no_upload=1 production=0',flush=True)
