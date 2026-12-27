from pathlib import Path
import json,sys,re,os
from collections import Counter
p,q=map(Path,sys.argv[1:3]);rc=int(sys.argv[3]);assert 0<=rc<=255
arm=os.environ['HARK_LOCAL_FOREIGN_ARM'];assert arm in ('A','B')
for f in (p,q):assert f.is_file() and not f.is_symlink() and f.stat().st_size<=16*1024*1024
# Classify local Docker startup error without emitting raw stderr, arguments, paths or values.
if rc in (125,126,127,124,137):
 b=p.read_bytes().lower()
 has=lambda *xs:any(x.encode() in b for x in xs)
 if rc==125:
  flags={
   'readonly_nested_mount':has('read-only file system','read-only filesystem') and has('mount','mkdir'),
   'missing_mount_source':has('bind source path does not exist','invalid mount config') and has('source','not exist'),
   'tmpfs_config':has('tmpfs') and has('invalid','mount failed','operation not permitted'),
   'mount_target_type':has('not a directory','are you trying to mount a directory onto a file','mount target'),
   'permission':has('permission denied','operation not permitted'),
   'runtime_init':has('oci runtime create failed','failed to create shim task','error during container init','runc create failed'),
   'entrypoint':has('executable file not found','exec format error','no such file or directory') and has('exec','entrypoint'),
   'daemon':has('cannot connect to the docker daemon','error during connect'),
   'name_conflict':has('container name') and has('already in use','conflict')
  }
  classification=next((k for k,v in flags.items() if v),'unclassified_125')
 elif rc==126:flags={};classification='entrypoint_not_invokable'
 elif rc==127:flags={};classification='entrypoint_not_found'
 else:flags={};classification='timeout_or_killed'
 print('HARK_LOCAL_FOREIGN_DOCKER_FAILURE '+json.dumps({'rc':rc,'classification':classification,'flags':flags,'raw_export':0},separators=(',',':')))
def rows(f,tag):return [json.loads(l[len(tag)+1:]) for l in f.read_text().splitlines() if l.startswith(tag+' ')]
def numeric(x):assert type(x) is int and x>=0;return x
def counters(d,pat):
 assert type(d) is dict and len(d)<=200 and all(re.fullmatch(pat,k) for k in d);return {k:numeric(v) for k,v in d.items()}
categories='(?:candidate|candidate_exact|candidate_wrong_port|fixed_demo|production_api|loopback|ipwho|crisp|google_public|other|malformed)'
selftest=rows(q,'HARK_CANDIDATE_CONNECT_PROFILE_SELFTEST');assert len(selftest)==1 and selftest[0]=={'engine':'chromium','negative':17,'positive':1,'old_form_preserved':1,'webkit_exact_only':1,'mixed_reject':1,'network':0};print('HARK_LOCAL_FOREIGN_CONNECT_SELFTEST negative=17 positive=1 network=0')
r=rows(q,'HARK_CANDIDATE_RELAY_SUMMARY');assert len(r)==1;r=r[0];relay=r.copy()
assert r.get('accepted')==r.get('sni_h1')==0 and not any(k.startswith('bytes_') or k=='phase_upstream' or k=='phase_dns' for k in r)
target=counters({k:v for k,v in r.items() if k.startswith('target_')},'target_'+categories)
phase=counters({k:v for k,v in r.items() if k.startswith('phase_')},r'phase_[a-z_]{1,48}')
assert numeric(r['denied'])==sum(phase.values());print('HARK_LOCAL_FOREIGN_RELAY '+json.dumps({'target':target,'phase':phase,'denied':r['denied'],'would_forward_exact':numeric(r.get('would_forward_exact',0)),'accepted':0,'upstream':0,'raw':0},separators=(',',':')))
page=rows(p,'HARK_LOCAL_FOREIGN_PAGE');assert len(page)<=2
for x in page:
 assert set(x)=={'kind','counts','initiators','raw'} and x['kind']=='candidate' and x['raw']==0
 print('HARK_LOCAL_FOREIGN_PAGE '+json.dumps({'counts':counters(x['counts'],categories+r'_(?:document|stylesheet|image|media|font|script|xhr|fetch|websocket|other)|invalid'),'initiators':counters(x['initiators'],categories+r'_(?:parser|script|preload|preflight|other|SignedExchange)|invalid'),'raw':0},separators=(',',':')))
net=rows(p,'HARK_LOCAL_FOREIGN_NETLOG');links=rows(p,'HARK_LOCAL_FOREIGN_TUNNEL_LINK');assert len(net)<=1 and len(links)<=64
cats=set(('candidate','fixed_demo','production_api','loopback','ipwho','crisp','google_public','other','missing','chrome_internal','chrome_extension','about','none'))
types=set(('URL_REQUEST','HTTP_STREAM_JOB_CONTROLLER','HTTP_STREAM_JOB','HTTP_STREAM_REQUEST','HTTP_PROXY_CONNECT_JOB','CONNECT_JOB','SOCKET','SOCKET_POOL','HTTP_TRANSACTION','HTTP_STREAM_POOL_JOB_CONTROLLER','HTTP_STREAM_POOL_JOB','HTTP_STREAM_POOL_GROUP','TCP_CONNECT','SSL_CONNECT','HOST_RESOLVER_IMPL_JOB','HOST_RESOLVER_MANAGER_JOB','PROXY_RESOLUTION_SERVICE','HTTP_STREAM_POOL_ATTEMPT_MANAGER','TRANSPORT_CONNECT_JOB','SSL_CONNECT_JOB','other'))
def uint(x):assert type(x) is int and 0<=x<=4294967295
def sint(x):assert x is None or type(x) is int and -2147483648<=x<=2147483647
def en(x,vals):assert x in vals
def node(x):
 uint(x['source']);uint(x['sourceTypeId']);en(x['sourceKind'],types);return (x['source'],x['sourceTypeId'])
def checkpath(p,source,end):
 assert type(p) is list and 1<=len(p)<=128
 for i,n in enumerate(p):
  assert set(n)=={'source','sourceTypeId','sourceKind','via'};node(n)
  en(n['via'],('root',) if i==0 else ('source_to_dependency','dependency_to_source','both'))
 assert node(p[0])==source and node(p[-1])==end and len({node(n) for n in p})==len(p)
known_tunnel=Counter();linked_autofill_only=0;linked_network_time_only=0;linked_ambiguous=0;linked_unannotated=0
for q in links:
 assert set(q)=={'ordinal','source','sourceTypeId','sourceKind','category','event','associated','controllers','linkedRequests','interpretation'}
 uint(q['ordinal']);source=node(q);en(q['category'],cats-{'candidate','missing','chrome_internal','chrome_extension','about','none'})
 en(q['event'],('HTTP_TRANSACTION_SEND_TUNNEL_HEADERS','HTTP_TRANSACTION_TUNNEL_SEND_REQUEST'));assert q['interpretation']=='dependency_link_not_causal'
 assert type(q['associated']) is list and len(q['associated'])<=128 and type(q['controllers']) is list and len(q['controllers'])<=128
 for r in q['associated']:
  assert set(r)=={'ordinal','annotation','origin','initiator','event','source','sourceTypeId','sourceKind','dependencyPath'}
  uint(r['ordinal']);assert r['sourceKind']=='URL_REQUEST';end=node(r);checkpath(r['dependencyPath'],source,end);sint(r['annotation']);en(r['origin'],cats);en(r['initiator'],cats);en(r['event'],('REQUEST_ALIVE','URL_REQUEST_START_JOB'));assert (r['annotation'] is not None)==(r['event']=='REQUEST_ALIVE')
 for r in q['controllers']:
  assert set(r)=={'ordinal','event','preconnect','jobType','source','sourceTypeId','sourceKind','dependencyPath'}
  uint(r['ordinal']);end=node(r);checkpath(r['dependencyPath'],source,end)
  en(r['event'],('HTTP_STREAM_JOB_CONTROLLER','HTTP_STREAM_JOB'));assert r['preconnect'] is None or type(r['preconnect']) is bool
  en(r['jobType'],('main','preconnect','alternative','dns_alpn_h3','missing'));assert (r['preconnect'] is not None)==(r['event']=='HTTP_STREAM_JOB_CONTROLLER') and (r['jobType']!='missing')==(r['event']=='HTTP_STREAM_JOB')
 assert numeric(q['linkedRequests'])==sum(x['event']=='REQUEST_ALIVE' for x in q['associated'])
 annotations={x['annotation'] for x in q['associated'] if x['event']=='REQUEST_ALIVE'}
 if annotations=={88863520}:linked_autofill_only+=1
 elif annotations=={46188932}:linked_network_time_only+=1
 elif len(annotations)>1:linked_ambiguous+=1
 elif not annotations:linked_unannotated+=1
 known_tunnel[q['category']]+=1
 print('HARK_LOCAL_FOREIGN_TUNNEL_LINK '+json.dumps({'arm':arm,**q},separators=(',',':')))
assert [q['ordinal'] for q in links]==sorted(set(q['ordinal'] for q in links))
net_ok=False;anno={}
for x in net:
 assert set(x)=={'status','rawExport','deleted','bytes','events','seedCount','tunnelRows','initiatorRows','annotationCounts','clipped','links','graphNodes','graphEdges','graphComplete'} and x['rawExport']==0 and type(x['deleted']) is bool and type(x['clipped']) is bool and type(x['graphComplete']) is bool
 en(x['status'],('parsed','near_cap','graph_cap','missing','empty','invalid'));assert numeric(x['links'])==len(links)
 anno=counters(x['annotationCounts'],r'-?[0-9]{1,10}')
 assert all(-2147483648<=int(k)<=2147483647 and str(int(k))==k and v>0 for k,v in anno.items())
 z={'arm':arm,'status':x['status'],'bytes':numeric(x['bytes']),'events':numeric(x['events']),'seedCount':numeric(x['seedCount']),'links':numeric(x['links']),'graphNodes':numeric(x['graphNodes']),'graphEdges':numeric(x['graphEdges']),'graphComplete':x['graphComplete'],'tunnelRows':counters(x['tunnelRows'],categories),'initiatorRows':counters(x['initiatorRows'],r'(?:request_alive|url_request)_'+categories),'annotationCounts':anno,'rawExport':0,'deleted':x['deleted'],'clipped':x['clipped']}
 assert z['graphComplete']==(z['status']=='parsed' and not z['clipped']) and z['graphNodes']<=4096 and z['graphEdges']<=16384
 print('HARK_LOCAL_FOREIGN_NETLOG '+json.dumps(z,separators=(',',':')))
 # Exact complete raw tunnel counts and strict relay-target counts must agree; no unclassified refusal can be called a clean arm.
 relay_foreign={k[len('target_'):]:v for k,v in target.items() if k!='target_candidate_exact' and v}
 net_ok=z['graphComplete'] and z['deleted'] and 0<z['bytes']<7*1024*1024 and dict(known_tunnel)==z['tunnelRows']==relay_foreign and sum(relay_foreign.values())==relay['denied']==relay.get('phase_connect_target',0)
f=rows(p,'HARK_LOCAL_FOREIGN_FIXTURE');assert len(f)<=1
for x in f:
 assert set(x)=={'served','missed','upstream','oidc','raw'} and x['upstream']==x['oidc']==x['raw']==0
 print('HARK_LOCAL_FOREIGN_FIXTURE '+json.dumps({'served':numeric(x['served']),'missed':numeric(x['missed']),'upstream':0,'oidc':0,'raw':0},separators=(',',':')))
atomic=rows(p,'HARK_STATIC_ATOMIC_READY');modes=['cold-reduced','normal','live-reduced','live-normal'];assert all(x['engine']=='chromium' and x['width']==320 and x['theme']=='light' and x['mode'] in modes for x in atomic)
pol=rows(p,'HARK_CANDIDATE_CHROMIUM_POLICY');flags=rows(p,'HARK_CANDIDATE_CHROMIUM_LAUNCH_FLAGS');controls=rows(p,'HARK_CANDIDATE_CONTEXT_PROXY_CONTROL')
assert all(x['policyValue'] is False and x['fullChrome']==x['machine']==x['mandatory']==x['platform']==x['ok']==1 for x in pol)
assert all(x['defaultsExact'] and x['networkFlags'] and x['disabledFeaturesCount']==(15 if arm=='A' else 16) and x['arm']==arm and x['autofillDisabled']==(arm=='B') and x['pwDefaultFeaturesCount']==13 and x['diagnosticFeaturesCount']==(2 if arm=='A' else 3) for x in flags)
assert all(x['directCandidate']==x['unknownDenied']==x['tokenUsed']==x['productRead']==0 and len(x['cases'])==7 for x in controls)
complete=rc==0 and [x['mode'] for x in atomic]==modes and len(page)==2 and net_ok and len(net)==len(f)==len(controls)==1 and f[0]['served']>0 and f[0]['missed']==0 and [x['kind'] for x in pol]==['direct','formal_after'] and [x['kind'] for x in flags]==['direct','proxy_control','formal']
print('HARK_LOCAL_FOREIGN_DIAGNOSTIC '+json.dumps({'arm':arm,'browser_rc':rc,'local_modes':[x['mode'] for x in atomic],'controls':len(controls),'policy':len(pol),'launch_flags':len(flags),'complete':bool(complete),'reproduced_foreign_target':relay.get('phase_connect_target',0)>0,'upstream':0,'oidc':0,'alias_write':0,'product_acceptance':0,'local_http_headers_differ':1,'raw_export':0},separators=(',',':')))
receipt={'arm':arm,'complete':bool(complete),'foreign':numeric(relay['denied']),'google_public':numeric(target.get('target_google_public',0)),'autofill_requests':numeric(anno.get('88863520',0)),'network_time_requests':numeric(anno.get('46188932',0)),'linked_autofill_only':linked_autofill_only,'linked_network_time_only':linked_network_time_only,'linked_ambiguous':linked_ambiguous,'linked_unannotated':linked_unannotated,'local_modes':len(atomic),'upstream':0,'oidc':0,'product_acceptance':0}
d=Path(os.environ['RUNNER_TEMP'])/('hark-local-foreign-ab-'+os.environ['GITHUB_RUN_ID']);assert d.is_dir() and not d.is_symlink() and d.stat().st_mode&0o777==0o700
out=d/(arm+'.json');assert not out.exists() and not out.is_symlink()
with open(out,'x') as f:os.chmod(out,0o600);json.dump(receipt,f,separators=(',',':'))
print('HARK_LOCAL_FOREIGN_AB_ARM '+json.dumps(receipt,separators=(',',':')))
assert complete
