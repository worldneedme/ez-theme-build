import json,os,re,sys,hashlib,subprocess
from pathlib import Path
P=Path(os.environ['RUNNER_TEMP']); W=Path(os.environ['GITHUB_WORKSPACE']); C=W/'control'; D=P/'ez-v3-source-only'; cfg=D/'config.json'
FIELDS='source_repository candidate_source snowbank_source v3_initial_source v3_css_source v3_initial_accum_blob v3_style_blob v3_hop_numstat_sha256 v3_union_numstat_sha256 v3_shorttap_hop_numstat_sha256 v3_final_union_numstat_sha256 v3_css_pointer_blob v3_pointer_blob v3_snow_blob v3_accum_blob v3_scene_blob a4_source a4_scene_blob a4_snow_blob a4_style_blob final_scene_blob final_style_blob a1_source merged_source a1_blob candidate_parent merge_base prior_source previous_source approved_control approved_trigger'.split()
MARKER='ci/ez-demo-direct-geometry-snowcap-v3-b3-source-20261229-r1.request'
BRANCH='refs/heads/ci/ez-demo-direct-geometry-snowcap-v3-b3-source-20261229-r1'
CHANGES=sorted(['index.html','public/landing01.html','public/seasonal-pointer-20261210-demo-overlap-r7.js','src/assets/winter-paper/B-cabin.webp','src/components/common/WinterCardSnow.vue','src/components/common/winterPaperScene.js','src/views/dashboard/Dashboard.vue','src/views/dashboard/noticeTactileRelease.js','src/views/docs/DocDetail.vue','src/views/layout/MainBoard.vue','src/views/shop/Shop.vue'])
FINAL=['src/components/common/WinterCardSnow.vue','src/views/dashboard/Dashboard.vue','src/views/dashboard/noticeTactileRelease.js','src/views/layout/MainBoard.vue','src/views/shop/Shop.vue']
SEASONAL=['src/assets/winter-paper/B-cabin.webp','src/components/common/winterPaperScene.js']
MERGED=sorted(FINAL+SEASONAL)
SCSS='src/assets/styles/components/_winter-snow.scss'; SCENE='src/components/common/winterPaperScene.js'; SNOW='src/components/common/WinterCardSnow.vue'
A4_DELTA=sorted([SCSS,SCENE,SNOW]); SNOWBANK_DELTA=sorted([SCSS,SCENE])
POINTER='public/seasonal-pointer-20261210-demo-overlap-r7.js'; ACCUM='src/components/common/WinterSnowAccumulation.vue'; V3_INITIAL_DELTA=sorted([POINTER,SNOW,ACCUM,SCENE]); V3_DELTA=sorted(V3_INITIAL_DELTA+[SCSS]); V3_HOP=sorted([SCSS,ACCUM])

PHASES=set(["config","v3-final-parent","v3-css-parent","v3-initial-parent","snowbank-parent","a4-ancestor","a4-commit-count","a4-no-merges","a1-parent","merged-parent","seasonal-parent","base-parent","initial-stats","css-hop-stats","css-hop-digest","v3-union-stats","v3-union-digest","shorttap-hop-stats","shorttap-hop-digest","final-union-stats","final-union-digest","css-pointer","css-snow","css-accum","css-scene","css-style","final-pointer","final-snow","final-accum","final-scene","final-style","initial-pointer","initial-snow","initial-accum","initial-scene","initial-style","accum-raw","style-block-count","template-script-prefix","no-style-block","stylesheet-raw","initial-style-prefix","global-style-prefix","style-declarations","snowbank-stats","snowbank-style","snowbank-scene","snowbank-snow","a4-stats","a4-style","a4-scene","a4-snow","a1-scene","a1-stats","node-version","npm-version","preflight-complete","initial-delta-ancestor","initial-delta-paths","css-hop-ancestor","css-hop-paths","v3-union-ancestor","v3-union-paths","shorttap-hop-ancestor","shorttap-hop-paths","final-union-ancestor","final-union-paths","snowbank-delta-ancestor","snowbank-delta-paths","a4-delta-ancestor","a4-delta-paths","a1-delta-ancestor","a1-delta-paths","merged-delta-ancestor","merged-delta-paths","seasonal-delta-ancestor","seasonal-delta-paths","base-final-ancestor","base-final-paths","prior-final-ancestor","prior-final-paths","previous-final-ancestor","previous-final-paths","candidate-path","candidate-head","candidate-clean","candidate-ssh","candidate-headers","history-depth","history-boundary"])
PF='outside'
def req(x):
 if not x:
  f=sys._getframe(1);p=f.f_back
  if PF!='outside':print('EZ_PREFLIGHT_ASSERT_FAIL phase='+PF+' line='+str(f.f_lineno)+' caller='+str(p.f_lineno if p and p.f_code.co_filename==f.f_code.co_filename else 0)+' no_values=1',flush=True)
  raise RuntimeError()
def mark(x):
 global PF
 req(x in PHASES);PF=x
 print('EZ_PREFLIGHT_PHASE phase='+x+' result=enter no_values=1',flush=True)
def uniq(p):
 d={}
 for k,v in p:req(k not in d);d[k]=v
 return d
def J(x):return json.dumps(x,separators=(',',':'),ensure_ascii=True,sort_keys=True)
def H(b):return hashlib.sha256(b).hexdigest()
def git(p,*args):return subprocess.check_output(['git','-C',str(p),*args],stderr=subprocess.DEVNULL,text=True).strip()
def read(p):return json.loads(p.read_text(),object_pairs_hook=uniq)
def put(p,x):
 fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'w') as f:f.write(J(x))
def cfgread():return read(cfg)
def checkrepo(p,ref,label):
 mark(label+'-path');req(p.is_dir() and not p.is_symlink())
 mark(label+'-head');req(git(p,'rev-parse','HEAD')==ref)
 mark(label+'-clean');req(not git(p,'status','--porcelain'))
 for name,a in [('ssh',('--get','core.sshCommand')),('headers',('--get-regexp',r'^http\\..*\\.extraheader$'))]:
  mark(label+'-'+name)
  q=subprocess.run(['git','-C',str(p),'config','--local',*a],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);req(q.returncode==1 and not q.stdout)

def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=uniq);req(set(x)==set(FIELDS) and all(type(v)is str for v in x.values()))
 for k,v in x.items():
  pat=r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+' if k=='source_repository' else r'[a-f0-9]{64}' if k.endswith('_numstat_sha256') else r'[a-f0-9]{40}'
  req(re.fullmatch(pat,v))
 for v in x.values():print('::add-mask::'+v,flush=True)
 e=read(Path(os.environ['GITHUB_EVENT_PATH']))
 req(os.environ['GITHUB_RUN_ATTEMPT']==os.environ['GITHUB_RUN_NUMBER']=='1' and os.environ['GITHUB_EVENT_NAME']=='push' and os.environ['RUNNER_ENVIRONMENT']=='github-hosted')
 req(os.environ['GITHUB_ACTOR']==os.environ['GITHUB_REPOSITORY_OWNER'] and os.environ['GITHUB_TRIGGERING_ACTOR']==os.environ['GITHUB_REPOSITORY_OWNER'])
 req(e['repository']['full_name']==os.environ['GITHUB_REPOSITORY'] and os.environ['GITHUB_REF']==BRANCH and e['before']==x['approved_control']==os.environ['APPROVED_CONTROL'] and not e['created'] and not e['forced'] and e['after']==x['approved_trigger']==os.environ['APPROVED_TRIGGER']==os.environ['GITHUB_SHA'])
 req(git(C,'rev-parse','HEAD')==x['approved_trigger'] and git(C,'show','-s','--format=%P','HEAD')==x['approved_control'])
 req(git(C,'diff','--name-status',x['approved_control'],'HEAD')=='A\t'+MARKER and (C/MARKER).read_bytes()==b'operation=one-shot-demo-geometry-readonly\n')
 D.mkdir(mode=0o700);put(cfg,x)
 print('EZ_SOURCE_ONLY_ADMIT pass first_attempt=1 no_values=1 oldproof=0 production=0',flush=True)
def prepare():
 mark('config');x=cfgread();src=W/'source'
 checkrepo(src,x['candidate_source'],'candidate')
 mark('history-depth');req(git(src,'rev-list','--count',x['previous_source']+'..HEAD')=='15')
 mark('history-boundary');req(re.fullmatch('[a-f0-9]{40}',git(src,'rev-parse',x['previous_source']+'^')))
 mark('v3-final-parent');req(git(src,'show','-s','--format=%P','HEAD')==x['v3_css_source'])
 mark('v3-css-parent');req(git(src,'show','-s','--format=%P',x['v3_css_source'])==x['v3_initial_source'])
 mark('v3-initial-parent');req(git(src,'show','-s','--format=%P',x['v3_initial_source'])==x['snowbank_source'])
 mark('snowbank-parent');req(git(src,'show','-s','--format=%P',x['snowbank_source'])==x['a4_source'])
 mark('a4-ancestor');req(git(src,'merge-base',x['a4_source'],x['a1_source'])==x['a1_source'])
 mark('a4-commit-count');req(git(src,'rev-list','--count',x['a1_source']+'..'+x['a4_source'])=='4')
 mark('a4-no-merges');req(len(git(src,'rev-list','--merges',x['a1_source']+'..'+x['a4_source']))==0)
 mark('a1-parent');req(git(src,'show','-s','--format=%P',x['a1_source'])==x['merged_source'])
 mark('merged-parent');req(git(src,'show','-s','--format=%P',x['merged_source'])==x['candidate_parent'])
 mark('seasonal-parent');req(git(src,'show','-s','--format=%P',x['candidate_parent'])==x['merge_base'])
 mark('base-parent');req(git(src,'show','-s','--format=%P',x['merge_base'])==x['prior_source'])
 def delta(label,a,c,paths,added=()):
  mark(label+'-ancestor');req(git(src,'merge-base',a,c)==git(src,'rev-parse',a))
  mark(label+'-paths');req(git(src,'diff','--name-status','--no-renames',a,c).splitlines()==[('A\t' if k in added else 'M\t')+k for k in paths])
 def stats(a,b):
  return sorted(git(src,'diff','--numstat',a,b).splitlines())
 def blob(label,ref,path,key):
  mark(label);req(git(src,'rev-parse',ref+':'+path)==x[key])
 delta('initial-delta',x['snowbank_source'],x['v3_initial_source'],V3_INITIAL_DELTA,(ACCUM,))
 mark('initial-stats');req(stats(x['snowbank_source'],x['v3_initial_source'])==sorted(['22\t0\t'+POINTER,'21\t2\t'+SNOW,'324\t0\t'+ACCUM,'4\t1\t'+SCENE]))
 delta('css-hop',x['v3_initial_source'],x['v3_css_source'],V3_HOP)
 mark('css-hop-stats');req(stats(x['v3_initial_source'],x['v3_css_source'])==sorted(['41\t0\t'+SCSS,'0\t40\t'+ACCUM]))
 mark('css-hop-digest');req(H(git(src,'diff','--numstat',x['v3_initial_source'],x['v3_css_source']).encode())==x['v3_hop_numstat_sha256'])
 delta('v3-union',x['snowbank_source'],x['v3_css_source'],V3_DELTA,(ACCUM,))
 mark('v3-union-stats');req(stats(x['snowbank_source'],x['v3_css_source'])==sorted(['22\t0\t'+POINTER,'41\t0\t'+SCSS,'21\t2\t'+SNOW,'284\t0\t'+ACCUM,'4\t1\t'+SCENE]))
 mark('v3-union-digest');req(H(git(src,'diff','--numstat',x['snowbank_source'],x['v3_css_source']).encode())==x['v3_union_numstat_sha256'])
 delta('shorttap-hop',x['v3_css_source'],'HEAD',[POINTER])
 mark('shorttap-hop-stats');req(stats(x['v3_css_source'],'HEAD')==['2\t2\t'+POINTER])
 mark('shorttap-hop-digest');req(H(git(src,'diff','--numstat',x['v3_css_source'],'HEAD').encode())==x['v3_shorttap_hop_numstat_sha256'])
 delta('final-union',x['snowbank_source'],'HEAD',V3_DELTA,(ACCUM,))
 mark('final-union-stats');req(stats(x['snowbank_source'],'HEAD')==sorted(['23\t1\t'+POINTER,'41\t0\t'+SCSS,'21\t2\t'+SNOW,'284\t0\t'+ACCUM,'4\t1\t'+SCENE]))
 mark('final-union-digest');req(H(git(src,'diff','--numstat',x['snowbank_source'],'HEAD').encode())==x['v3_final_union_numstat_sha256'])
 blob('css-pointer',x['v3_css_source'],POINTER,'v3_css_pointer_blob')
 blob('css-snow',x['v3_css_source'],SNOW,'v3_snow_blob')
 blob('css-accum',x['v3_css_source'],ACCUM,'v3_accum_blob')
 blob('css-scene',x['v3_css_source'],SCENE,'v3_scene_blob')
 blob('css-style',x['v3_css_source'],SCSS,'v3_style_blob')
 blob('final-pointer','HEAD',POINTER,'v3_pointer_blob')
 blob('final-snow','HEAD',SNOW,'v3_snow_blob')
 blob('final-accum','HEAD',ACCUM,'v3_accum_blob')
 blob('final-scene','HEAD',SCENE,'v3_scene_blob')
 blob('final-style','HEAD',SCSS,'v3_style_blob')
 blob('initial-pointer',x['v3_initial_source'],POINTER,'v3_css_pointer_blob')
 blob('initial-snow',x['v3_initial_source'],SNOW,'v3_snow_blob')
 blob('initial-accum',x['v3_initial_source'],ACCUM,'v3_initial_accum_blob')
 blob('initial-scene',x['v3_initial_source'],SCENE,'v3_scene_blob')
 blob('initial-style',x['v3_initial_source'],SCSS,'final_style_blob')
 def rawblob(ref,path):return subprocess.check_output(['git','-C',str(src),'show',ref+':'+path],stderr=subprocess.DEVNULL)
 mark('accum-raw');first=rawblob(x['v3_initial_source'],ACCUM);last=rawblob('HEAD',ACCUM)
 mark('style-block-count');req(first.count(b'<style scoped>')==1 and first.count(b'</style>')==1)
 mark('template-script-prefix');req(last==first.split(b'<style scoped>',1)[0])
 mark('no-style-block');req(b'<style' not in last)
 mark('stylesheet-raw');basecss=rawblob(x['snowbank_source'],SCSS);firstcss=rawblob(x['v3_initial_source'],SCSS);newcss=rawblob('HEAD',SCSS)
 mark('initial-style-prefix');req(firstcss==basecss)
 mark('global-style-prefix');req(newcss.startswith(basecss) and len(newcss)>len(basecss))
 def declarations(raw):
  return [(k,v.strip()) for k,v in re.findall(rb'([-\\w]+)\\s*:\\s*([^;{}]+);',raw)]
 mark('style-declarations');olddecl=declarations(first.split(b'<style scoped>',1)[1].split(b'</style>',1)[0]);newdecl=declarations(newcss[len(basecss):]);req(bool(olddecl) and olddecl==newdecl)
 delta('snowbank-delta',x['a4_source'],x['snowbank_source'],SNOWBANK_DELTA)
 mark('snowbank-stats');req(stats(x['a4_source'],x['snowbank_source'])==sorted(['3\t0\t'+SCSS,'61\t4\t'+SCENE]))
 blob('snowbank-style',x['snowbank_source'],SCSS,'final_style_blob')
 blob('snowbank-scene',x['snowbank_source'],SCENE,'final_scene_blob')
 blob('snowbank-snow',x['snowbank_source'],SNOW,'a4_snow_blob')
 delta('a4-delta',x['a1_source'],x['a4_source'],A4_DELTA)
 mark('a4-stats');req(stats(x['a1_source'],x['a4_source'])==sorted(['12\t0\t'+SCSS,'1\t1\t'+SNOW,'4\t3\t'+SCENE]))
 blob('a4-style',x['a4_source'],SCSS,'a4_style_blob')
 blob('a4-scene',x['a4_source'],SCENE,'a4_scene_blob')
 blob('a4-snow',x['a4_source'],SNOW,'a4_snow_blob')
 delta('a1-delta',x['merged_source'],x['a1_source'],[SCENE])
 blob('a1-scene',x['a1_source'],SCENE,'a1_blob')
 mark('a1-stats');req(git(src,'diff','--numstat',x['merged_source'],x['a1_source'])=='18\t7\t'+SCENE)
 delta('merged-delta',x['candidate_parent'],x['merged_source'],FINAL)
 delta('seasonal-delta',x['merge_base'],x['candidate_parent'],SEASONAL)
 delta('base-final',x['merge_base'],'HEAD',sorted(set(MERGED+[SCSS,POINTER,ACCUM])),(ACCUM,))
 delta('prior-final',x['prior_source'],'HEAD',sorted(set(MERGED+[SCSS,POINTER,ACCUM])),(ACCUM,))
 delta('previous-final',x['previous_source'],'HEAD',sorted(set(CHANGES+[SCSS,POINTER,ACCUM])),(ACCUM,))
 mark('node-version');req(subprocess.check_output(['node','--version'],text=True).strip()=='v20.20.2')
 mark('npm-version');req(subprocess.check_output(['npm','--version'],text=True).strip()=='10.8.2')
 mark('preflight-complete');print('EZ_B3_SOURCE_PREFLIGHT_COMPLETE source_guards=1 oldproof=0 build=0 native=0 release_eligible=0 production=0',flush=True)

if __name__=='__main__':
 try:
  os.umask(0o077);stage=sys.argv[1];req(stage in ('admit','prepare'));{'admit':admit,'prepare':prepare}[stage]()
 except Exception as ex:
  print('EZ_SOURCE_ONLY_FAIL stage='+stage+' phase='+PF+' class='+type(ex).__name__+' no_values=1 production=0',flush=True);sys.exit(78)
