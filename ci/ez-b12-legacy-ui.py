"""Original strict legacy gate, bound to a shared exact fresh build; no deployment."""
import json,hashlib,os,re,shutil,subprocess,sys,time
from pathlib import Path
ui=b.W/'ui-control';historic=b.W/'ui-historic';old=b.W/'width-old';release=b.W/'width-release-control';oldwire=b.P/'width-old-wire';extra=b.P/'width-extra.json'
def prepare():
 z=n.read(n.extra)
 req(b.git(ui,'rev-parse','HEAD')=='19196be69afe45a50d4dea4368b036d94fda72fa' and not b.git(ui,'status','--porcelain'))
 for path,blob in (('ci/hark-demo-width-matrix-snow-b-r4.cjs','99b2cb64a0482c4f4fc52dd1932c2ba95d4d9dd2'),('ci/hark-ui-gates.cjs','f9d41943000b222cbc8cf367cc937a32650c0956')):
  req(b.git(ui,'rev-parse','HEAD:'+path)==blob and b.git(ui,'hash-object',path)==blob)
 req(b.git(historic,'rev-parse','HEAD')==z['historical_ref'] and not b.git(historic,'status','--porcelain'))
 f=historic/'harness/notice-fixture.readonly';req(f.is_file() and not f.is_symlink() and b.h(f.read_bytes())==z['historical_fixture_sha256'])
 print('EZ_UI_FIXTURE exact_original_control=1 exact_original_codec=1 no_values=1 production=0',flush=True)


def run():
 req(engine in ('chromium','webkit'));ext=wire();z=n.read(n.extra)
 image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
 req(subprocess.check_output(['docker','image','inspect','--format','{{.Id}} {{.Os}}/{{.Architecture}}',image],text=True).strip()=='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64')
 node=Path(shutil.which('node')).resolve();req(subprocess.check_output([str(node),'--version'],text=True).strip()=='v22.24.0')
 play=b.P/'ez-faq-playwright';codec=historic/'harness/notice-fixture.readonly';script=ui/'ci/hark-demo-width-matrix-snow-b-r4.cjs';helper=ui/'ci/hark-ui-gates.cjs'
 io=b.P/'legacy-ui-io';io.mkdir(mode=0o700);(io/'dist').mkdir();(io/'ez-faq-playwright').mkdir();(io/'notice-deploy-workflow.yml').touch(mode=0o600)
 for src in (io,script,helper,codec,play,node,b.wire):req(src.exists() and not src.is_symlink() and ',' not in str(src))
 cmd=['docker','run','--rm','--platform','linux/amd64','--pull','never','--init','--read-only','--user',str(os.getuid())+':'+str(os.getgid()),'--cap-drop','ALL','--security-opt','no-new-privileges','--ipc','private','--shm-size','1g','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777,size=1g','--network','none','--workdir','/hark-run']
 env={'HOME':'/tmp','PATH':'/hark:/usr/bin:/bin','TZ':'UTC','LANG':'C.UTF-8','GITHUB_ACTIONS':'true','CI':'true','RUNNER_ENVIRONMENT':'github-hosted','RUNNER_TEMP':'/hark-run','PLAYWRIGHT_BROWSERS_PATH':'/ms-playwright','NOTICE_ONLINE':'0','HARK_UI_ONLY':'1','HARK_PARITY_ENGINE':engine,'HARK_WIDTH_EXPECTED_INDEX':ext['index2']}
 for k,v in env.items():cmd+=['--env',k+'='+v]
 for src,dst,ro in ((io,'/hark-run',False),(b.wire,'/hark-run/dist',True),(script,'/hark/width.cjs',True),(helper,'/hark/hark-ui-gates.cjs',True),(codec,'/hark-run/notice-deploy-workflow.yml',True),(play,'/hark-run/ez-faq-playwright',True),(node,'/hark/node',True)):
  cmd+=['--mount','type=bind,src='+str(src)+',dst='+dst+(',readonly' if ro else '')]
 cmd+=['--entrypoint','/usr/bin/timeout',image,'--signal=KILL','270','/hark/node','/hark/width.cjs']
 logfile=b.P/'legacy-ui-native.log'
 with logfile.open('xb') as f:
  os.fchmod(f.fileno(),0o600);rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=300).returncode
 req(logfile.stat().st_size<=8388608)
 if rc!=0:
  safe=[x for x in logfile.read_text(errors='replace').splitlines() if re.fullmatch(r'HARK_UI_BLOCKED (init|dashboard|menu-focus|menu-open|menu-tab-first|menu-tab-next|menu-esc|menu-restore|shop-mount|shop-notice-open|shop-notice-dismiss|shop-notice-settle|shop-targets|shop-tab|shop-activate|shop-scroll|shop-hit|shop-input|shop-events|shop-state|shop-price|billing|max-direct|max-ornament|contrast|register-opt-in|register-missing|auth-eye) (stage|timeout|assert|type|other)',x)]
  if len(safe)==1:print(safe[0],flush=True)
 req(rc==0)
 lines=[x[15:] for x in logfile.read_text().splitlines() if x.startswith('HARK_UI_RESULT ')];req(len(lines)==1 and len(lines[0])<5000)
 r=json.loads(lines[0]);rows=r.pop('rows')
 req(r==dict(engine=engine,index=ext['index2'],registration=8,otherAuth=4,screenshots=16))
 req(len(rows)==4 and {(x['w'],x['h'],x['theme']) for x in rows}=={(w,h,t) for w,h in ((1440,900),(390,1000)) for t in ('light','dark')})
 for row in rows:
  req(set(row)=={'w','h','theme','hits','cycles','shopCycles','focus','ratios'})
  req(3<=len(row['hits'])<=5 and all(43.85<=v<=85 for hit in row['hits'] for v in hit))
  req(len(row['cycles'])==2 and row['cycles'][0]>=63.85 and row['cycles'][1]>=43.85)
  req(len(row['shopCycles'])==2 and row['shopCycles'][0]>=63.85 and row['shopCycles'][1]>=43.85)
  req(row['focus'][0]>=2 and row['focus'][1]>0 and len(row['ratios'])==4 and all(4.5<=x<=21 for x in row['ratios']))
 out=io/'hark-ui-evidence';req(out.is_dir() and not out.is_symlink())
 names=[engine+'-'+sz+'-'+dest+'.png' for sz in ('1440x900','390x1000') for dest in ('account-menu','shop','checkout','register','max-direct-light','max-direct-dark','max-ornament-light','max-ornament-dark')]
 req({x.name for x in out.iterdir()}==set(names))
 for x in out.iterdir():req(x.is_file() and not x.is_symlink() and 500<x.stat().st_size<=8388608 and x.open('rb').read(8)==b'\x89PNG\r\n\x1a\n')
 wire();print('EZ_B12_UI_STRICT engine='+engine+' rows4=1 registration8=1 otherAuth4=1 png16_in_runner=1 original_max=1 focus=1 contrast=1 expected_new_wire=1 paired_width=0 synthetic=1 no_upload=1 production=0',flush=True)
