"""Exact private compilation mapping diagnostic; no browser or deploy."""
import inspect,math,hashlib,importlib.util,json,os,re,shutil,subprocess,sys,tempfile,urllib.error,urllib.parse,urllib.request,time
from pathlib import Path
spec=importlib.util.spec_from_file_location('hidden',Path(__file__).with_name('ez-demo-toast-hidden-exit-r1.py'))
t=importlib.util.module_from_spec(spec);spec.loader.exec_module(t)
q=t.q;p=t.p;d=t.d;n=t.n;b=t.b;req=b.req;engine=n.engine
MARKER='ci/ez-demo-b12-compiled-map-diagnostic-20261229-r1.request'
b.MARKER=n.MARKER=d.MARKER=p.MARKER=q.MARKER=t.MARKER=MARKER
scope=b.P/'b12-map-diagnostic-extra.json';oldwire=t.oldwire;private_ids=b.P/'b12-map-scope-private.json'
def admit_actual_run(x,ev):
 e=os.environ;repo=e['GITHUB_REPOSITORY'];owner=e['GITHUB_REPOSITORY_OWNER'].lower();branch='ci/ez-demo-b12-compiled-map-diagnostic-20261229-r1';ref='refs/heads/'+branch;path='.github/workflows/ez-demo-b12-compiled-map-diagnostic-20261229-r1.yml';run_id=int(e['GITHUB_RUN_ID']);trigger=x['approved_trigger'];control=x['approved_control']
 b.req(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo) and run_id>0 and trigger!=control)
 b.req(e['GITHUB_EVENT_NAME']=='push' and e['GITHUB_RUN_ATTEMPT']=='1' and e['GITHUB_SHA']==trigger and e['GITHUB_REF']==ref and e['GITHUB_WORKFLOW_REF']==repo+'/'+path+'@'+ref)
 b.req(e['RUNNER_ENVIRONMENT']=='github-hosted' and e['GITHUB_ACTOR'].lower()==owner and e['GITHUB_TRIGGERING_ACTOR'].lower()==owner)
 b.req(x['source_repository'].split('/')[0].lower()==owner and x['source_repository'].lower()!=repo.lower())
 b.req(ev['before']==control and ev['after']==trigger and ev['ref']==ref and ev['created'] is False and ev['forced'] is False and ev['deleted'] is False)
 b.req(ev['sender']['login'].lower()==owner and ev['repository']['full_name'].lower()==repo.lower() and len(ev['commits'])==1 and ev['commits'][0]['id']==trigger)
 event_commit=ev['commits'][0]
 if {'added','modified','removed'} <= event_commit.keys():b.req(event_commit['added']==[MARKER] and not event_commit['modified'] and not event_commit['removed'])
 token=e['GH_ADMISSION_TOKEN'];b.req(bool(token.strip()))
 class NoAdmissionRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):raise RuntimeError()
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoAdmissionRedirect())
 def get(resource,params=None):
  url='https://api.github.com/repos/'+repo+resource
  if params:url+='?'+urllib.parse.urlencode(params)
  q=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-direct-admission'},method='GET')
  with op.open(q,timeout=12) as r:
   b.req(r.status==200);raw=r.read(2*1024*1024+1);b.req(len(raw)<=2*1024*1024);return json.loads(raw)
 def exact(r):
  b.req(r['id']==run_id and r['run_attempt']==1 and r['head_sha']==trigger and r['head_branch']==branch and r['event']=='push')
  b.req(r['path'] in (path,path+'@'+ref) and r['repository']['full_name'].lower()==repo.lower() and r['head_repository']['full_name'].lower()==repo.lower())
  b.req(r['actor']['login'].lower()==owner and r['triggering_actor']['login'].lower()==owner and type(r['workflow_id']) is int and r['workflow_id']>0)
  b.req(r['status'] in ('queued','requested','pending','in_progress') and r['conclusion'] is None)
 for tries in range(6):
  try:
   r=get('/actions/runs/'+str(run_id));exact(r)
   z=get('/actions/runs',{'head_sha':trigger,'per_page':100});count=z['total_count'];runs=z['workflow_runs'];b.req(type(count) is int and 0<=count<=1 and len(runs)==count)
   if count==1:
    exact(runs[0]);b.req(runs[0]['workflow_id']==r['workflow_id']);wf=get('/actions/workflows/'+str(r['workflow_id']));b.req(wf['id']==r['workflow_id'] and wf['path']==path)
    if r['status']=='in_progress' and runs[0]['status']=='in_progress':
     print('EZ_DIRECT_RUN_ADMISSION pass attempt=1 exact_run=1 unique_head=1 owner=1 readonly=1',flush=True);return
  except urllib.error.HTTPError as ex:
   if ex.code not in (404,500,502,503,504):raise RuntimeError()
  except (TimeoutError,urllib.error.URLError):pass
  if tries<5:time.sleep(3*(tries+1))
 raise RuntimeError()

b.admit_actual_run=admit_actual_run

def admit():
 x=json.loads(os.environ['INPUT_JSON'],object_pairs_hook=b.unique);fields={'prior_b12_map_failed_run','prior_b12_map_failed_trigger'}
 z={k:x.pop(k) for k in fields}
 for k,v in z.items():
  req(type(v)is str and re.fullmatch(r'[0-9]{6,20}' if k.endswith('_run') else r'[a-f0-9]{40}',v));print('::add-mask::'+v,flush=True)
 token=os.environ['GH_ADMISSION_TOKEN'];op=urllib.request.build_opener(urllib.request.ProxyHandler({}),b.NoRedirect())
 def get(s):
  url='https://api.github.com/repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/runs/'+z['prior_b12_map_failed_run']+s
  request=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'ez-b12-map'},method='GET')
  with op.open(request,timeout=15) as f:
   raw=f.read(2097153);req(f.status==200 and len(raw)<=2097152);return json.loads(raw)
 r=get('');path='.github/workflows/ez-demo-snowcap-toast-hidden-exit-20261229-r1.yml'
 req(r['head_sha']==z['prior_b12_map_failed_trigger'] and r['event']=='push' and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='failure' and r['path'] in (path,path+'@refs/heads/ci/ez-demo-snowcap-toast-hidden-exit-20261229-r1'))
 j=get('/jobs?filter=latest&per_page=100');req(j['total_count']==3 and {v['name']:v['conclusion'] for v in j['jobs']}=={'native_ch':'failure','native_wk':'failure','verdict':'failure'})
 req(all(v['status']=='completed' and v['run_id']==int(z['prior_b12_map_failed_run']) and any(s['name']=='Compile corrected exact private source and record local wire commitment' and s['conclusion']=='failure' for s in v['steps']) for v in j['jobs'] if v['name']!='verdict'))
 os.environ['INPUT_JSON']=b.canon(x);t.admit();n.put(scope,z)
 print('EZ_B12_MAP_PRIOR exact_failed_compile2=1 old_native_not_run=1 no_values=1',flush=True)

def mark(label,v):
 print('EZ_B12_MAP_GUARD '+label+' ok='+str(int(bool(v)))+' no_values=1',flush=True);req(v)

def proof(s,x):
 global build_phase
 original_prove(s,x);build_phase='candidate_b12'
 z=n.read(t.scope);prev=n.read(q.scope)['b11_source'];path='src/components/common/Toast.vue'
 old=q.raw_at(s,prev,path);new=(s/path).read_bytes();prefix=path.encode('utf-8')
 # Deterministic plugin-vue production component id generation, both conventions checked as paired rules.
 lock=json.loads((s/'package-lock.json').read_text());pkg=lock['packages']
 mark('01_component_id_contract',pkg['node_modules/@vitejs/plugin-vue']['version']=='6.0.11' and pkg['node_modules/@vue/compiler-sfc']['version']=='3.5.18')
 req(old.startswith(bytes([239,187,191])) and new.startswith(bytes([239,187,191])))
 variants=[]
 for a,c in ((old,new),(old[3:],new[3:])):
  a.decode('utf-8');c.decode('utf-8')
  variants.append([hashlib.sha256(prefix+a).hexdigest()[:8],hashlib.sha256(prefix+c).hexdigest()[:8]])
 n.put(private_ids,variants)
 print('EZ_B12_MAP_SCOPE_CANDIDATES paired_production_hash=1 private_only=1 no_values=1',flush=True)

def q_req(value):
 # Fixed exact q.build_b11 lines from pinned generic source. Never inspect locals except closed npm command labels.
 f=inspect.currentframe().f_back;name=f.f_code.co_name;line=f.f_lineno
 label={112:'02_no_checkout_credentials',113:'03_node_npm_pin',123:'05_calendar_fixture',126:'07_canonical413_exclusions4',128:'08_tutorial107_count',130:'09_tutorial_exact',133:'10_excluded_exact4',136:'11_wire409'}.get(line) if name=='build_b11' else None
 if name=='run' and line==119:
  label={'log0':'04_npm_ci','log1':'06_npm_build','datefixture0':'05a_calendar','datefixture1':'05b_calendar','datefixture2':'05c_calendar'}.get(f.f_locals.get('label'))
 if label and (not value or (build_phase,label) not in emitted):
  print('EZ_B12_MAP_GUARD '+label+' phase='+build_phase+' ok='+str(int(bool(value)))+' no_values=1',flush=True);emitted.add((build_phase,label))
 original_q_req(value)

def legacy_req(value):
 if not value:
  f=inspect.currentframe().f_back;name=f.f_code.co_name;line=f.f_lineno
  print('EZ_B12_MAP_LEGACY_ASSERT function='+name+' line='+str(line)+' no_values=1',flush=True)
 original_t_req(value)

def compare_wire():
 a=b.mapfiles(oldwire);c=b.mapfiles(b.wire);mark('12_wire_shape409',len(a)==len(c)==409)
 def key(k):return re.sub(r'^(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)$',r'\1.@.\2',k)
 def groups(x):
  g={}
  for k in x:g.setdefault(key(k),[]).append(k)
  return g
 ga,gc=groups(a),groups(c);mark('13_normalized_group_shape',set(ga)==set(gc) and all(len(ga[k])==len(gc[k]) for k in ga))
 # Keep the original failing assertion as an actual witness; its result is not an acceptance vote.
 try:original_compare();print('EZ_B12_MAP_LEGACY_REVERSE pass=1 no_values=1',flush=True)
 except RuntimeError:print('EZ_B12_MAP_LEGACY_REVERSE pass=0 no_values=1',flush=True)
 pattern=re.compile(rb'\.toast-list-leave-active\[data-v-([a-f0-9]{8})\]\s*\{(?P<decl>[^{}]*)\}')
 def contexts(data,offset):
  stack=[];quote=None;paren=0;bracket=0;start=0;i=0
  while i<offset:
   v=data[i]
   if quote is not None:
    if v==92:i+=2;continue
    if v==quote:quote=None
    i+=1;continue
   if data[i:i+2]==b'/*':
    j=data.find(b'*/',i+2);req(j>=0);i=j+2;continue
   if v in (34,39):quote=v;i+=1;continue
   if v==92:i+=2;continue
   if v==40:paren+=1
   elif v==41:paren-=1
   elif v==91:bracket+=1
   elif v==93:bracket-=1
   elif paren==0 and bracket==0:
    if v==123:stack.append(data[start:i].strip());start=i+1
    elif v==125:
     req(bool(stack));stack.pop();start=i+1
    elif v==59:start=i+1
   i+=1
  return stack
 def declarations(raw):
  parts=raw.strip().rstrip(b';').split(b';');out={}
  for v in parts:
   req(b':' in v);k,val=v.split(b':',1);k=k.strip();req(k not in out);out[k]=re.sub(rb'\s+',b'',val)
  return out
 def locate(files,side):
  rows=[]
  for k,v in files.items():
   if k.startswith('static/css/'):
    data=v.read_bytes()
    for m in pattern.finditer(data):
     d0=declarations(m.group('decl'));ctx=contexts(data,m.start());full=not data[:m.start()].rstrip() or data[:m.start()].rstrip().endswith((b'}',b'{'))
     kind='other'
     if full and not ctx and set(d0)=={b'transition',b'position'} and d0[b'position']==b'absolute':kind='base'
     if full and len(ctx)==1 and re.fullmatch(rb'@media\s*\(\s*max-width\s*:\s*576px\s*\)',ctx[0]) and set(d0)=={b'width',b'left',b'right'} and d0[b'width']==b'calc(100%-32px)' and d0[b'left']==d0[b'right']==b'16px':kind='mobile'
     rows.append((k,m.group(1),kind,d0))
  sig={(key(k),v) for k,v,_,_ in rows};counts={v:sum(1 for _,_,k,_ in rows if k==v) for v in ('base','mobile','other')}
  print('EZ_B12_MAP_LOCATE '+side+' original_count='+str(len(rows))+' original_exact_one='+str(int(len(rows)==1))+' unique_scope_group='+str(len(sig))+' base='+str(counts['base'])+' mobile='+str(counts['mobile'])+' other='+str(counts['other'])+' no_values=1',flush=True)
  mark('14_'+side+'_base_mobile_exact',len(rows)==2 and len(sig)==1 and counts=={'base':1,'mobile':1,'other':0} and len({k for k,_,_,_ in rows})==1)
  return rows[0][0],rows[0][1],{k:d0 for _,_,k,d0 in rows}
 ok,oid,od=locate(a,'old');nk,nid,nd=locate(c,'new')
 mark('15_same_group_original_declarations',key(ok)==key(nk) and od==nd)
 variants=n.read(private_ids);actual=[oid.decode('ascii'),nid.decode('ascii')]
 mark('16_expected_component_scope_pair',actual in variants and sum(v==actual for v in variants)==1 and oid!=nid)
 css=c[nk].read_bytes()
 extra=re.compile(rb'\.toast-list-leave-active(?:\[data-v-'+nid+rb'\]:not\(\.toast-show\)|:not\(\.toast-show\)\[data-v-'+nid+rb'\])\s*\{(?P<decl>[^{}]*)\}')
 matches=list(extra.finditer(css));classes=[]
 for m in matches:
  d0=declarations(m.group('decl'))
  classes.append('none' if d0=={b'transition':b'none'} else 'zero_duration' if d0 in ({b'transition':b'0s'},{b'transition':b'0ms'}) else 'other')
 print('EZ_B12_MAP_EXTRA matches='+str(len(matches))+' none='+str(classes.count('none'))+' zero_duration='+str(classes.count('zero_duration'))+' other='+str(classes.count('other'))+' no_values=1',flush=True)
 mark('17_single_exact_hidden_none',len(matches)==1 and classes==['none']);m=matches[0]
 mark('18_extra_standalone_top_level',(not css[:m.start()].rstrip() or css[:m.start()].rstrip().endswith(b'}')) and not contexts(css,m.start()))
 ids={b'data-v-'+nid:b'data-v-'+oid,b'progress-bar-shrink-'+nid:b'progress-bar-shrink-'+oid};stripped={};changed_scope=[]
 for k,v in c.items():
  data=v.read_bytes()
  if k==nk:data=data[:m.start()]+data[m.end():]
  if any(tok in data for tok in ids):
   req(k.startswith(('static/css/','static/js/')));changed_scope.append(k)
   for u,w in ids.items():data=data.replace(u,w)
  stripped[k]=data
 print('EZ_B12_MAP_SCOPE_REFS css='+str(sum(k.startswith('static/css/') for k in changed_scope))+' js='+str(sum(k.startswith('static/js/') for k in changed_scope))+' no_values=1',flush=True)
 mark('19_bounded_exact_scope_tokens',nk in changed_scope and any(k.startswith('static/js/') for k in changed_scope) and len(changed_scope)<=4)
 def normal(raw,mapping):
  if not mapping:return raw
  return re.sub(b'|'.join(re.escape(v) for v in sorted(mapping,key=len,reverse=True)),lambda m:mapping[m.group()],raw)
 def names(g):return {Path(k).name.encode():key(k).encode() for k in g if key(k)!=k}
 na,nc=names(a),names(c);pairs={}
 for k in ga:
  x,y=ga[k],gc[k]
  if len(x)==1:pairs[y[0]]=x[0];continue
  aa={hashlib.sha256(normal(a[v].read_bytes(),na)).hexdigest():v for v in x};cc={hashlib.sha256(normal(stripped[v],nc)).hexdigest():v for v in y};mark('20_duplicate_group_exact',len(aa)==len(x)==len(cc) and set(aa)==set(cc));pairs.update({cc[h]:aa[h] for h in aa})
 mark('21_pair_bijection409',len(pairs)==409 and len(set(pairs.values()))==409)
 repl={Path(k).name.encode():Path(v).name.encode() for k,v in pairs.items() if k!=v};mark('22_deterministic_refs',len(repl)==sum(k!=v for k,v in pairs.items()))
 tuts=refs=0;failed={'css':0,'js':0,'index':0,'other':0}
 for k,v in pairs.items():
  raw=c[k].read_bytes();old=a[v].read_bytes()
  kind='css' if k.startswith('static/css/') else 'js' if k.startswith('static/js/') else 'index' if k=='index.html' else 'other'
  same=normal(stripped[k],repl)==old if kind!='other' else k==v and raw==old
  failed[kind]+=int(not same);refs+=int(k!=v or raw!=old)
  if re.fullmatch(r'theme/metron/img/tutorial/[^/]+\.webp',k):tuts+=1;req(k==v and raw==old)
 print('EZ_B12_MAP_UNMATCHED '+b.canon(failed)+' no_values=1',flush=True)
 mark('23_exact_reverse_all409',sum(failed.values())==0 and tuts==107 and refs>0)
 print('EZ_B12_MAP_PROOF normalized409=1 tutorials107=1 exact_scoped_css_rule_reverse=1 same_scope_base_mobile=1 all_other_explained=1 changed_files='+str(refs)+' no_values=1 production=0',flush=True)

original_prove=t.prove;original_compare=t.compare_wire;original_q_req=q.req;original_t_req=t.req;emitted=set();build_phase='prior_b11'
def prepare():
 t.prove=proof;t.compare_wire=compare_wire;q.req=q_req;t.req=legacy_req
 try:t.prepare()
 finally:q.req=original_q_req;t.req=original_t_req
 print('EZ_B12_MAP_COMPILE_ONLY pass=1 native_vote=0 production=0 no_values=1',flush=True)

if __name__=='__main__':
 try:
  os.umask(0o077);req(len(sys.argv)==2 and sys.argv[1] in ('admit','prepare','remote'));{'admit':admit,'prepare':prepare,'remote':n.remote}[sys.argv[1]]()
 except Exception as e:
  f=__import__('traceback').extract_tb(e.__traceback__)
  for row in f[-5:]:print('EZ_B12_MAP_FAILURE function='+row.name+' line='+str(row.lineno)+' no_values=1')
  print('EZ_B12_MAP_BLOCK class='+type(e).__name__+' stage='+sys.argv[1]+' no_values=1 production=0',flush=True);sys.exit(78)
