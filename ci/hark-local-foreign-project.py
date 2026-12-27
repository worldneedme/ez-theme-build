from pathlib import Path
import json,sys,re
from collections import Counter
p,q=map(Path,sys.argv[1:3]);rc=int(sys.argv[3]);assert 0<=rc<=255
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
r=rows(q,'HARK_CANDIDATE_RELAY_SUMMARY');assert len(r)==1;r=r[0]
assert r.get('accepted')==r.get('sni_h1')==0 and not any(k.startswith('bytes_') or k=='phase_upstream' or k=='phase_dns' for k in r)
target=counters({k:v for k,v in r.items() if k.startswith('target_')},'target_'+categories)
phase=counters({k:v for k,v in r.items() if k.startswith('phase_')},r'phase_[a-z_]{1,48}')
assert numeric(r['denied'])==sum(phase.values());print('HARK_LOCAL_FOREIGN_RELAY '+json.dumps({'target':target,'phase':phase,'denied':r['denied'],'would_forward_exact':numeric(r.get('would_forward_exact',0)),'accepted':0,'upstream':0,'raw':0},separators=(',',':')))
page=rows(p,'HARK_LOCAL_FOREIGN_PAGE');assert len(page)<=2
for x in page:
 assert set(x)=={'kind','counts','initiators','raw'} and x['kind']=='candidate' and x['raw']==0
 print('HARK_LOCAL_FOREIGN_PAGE '+json.dumps({'counts':counters(x['counts'],categories+r'_(?:document|stylesheet|image|media|font|script|xhr|fetch|websocket|other)|invalid'),'initiators':counters(x['initiators'],categories+r'_(?:parser|script|preload|preflight|other|SignedExchange)|invalid'),'raw':0},separators=(',',':')))
net=rows(p,'HARK_LOCAL_FOREIGN_NETLOG');ev=rows(p,'HARK_LOCAL_FOREIGN_NETLOG_EVENT');assert len(net)<=1 and len(ev)<=240
cats=set(('candidate','fixed_demo','production_api','loopback','ipwho','crisp','google_public','other','missing','chrome_internal','chrome_extension','about','none'))
types=set(('URL_REQUEST','HTTP_STREAM_JOB_CONTROLLER','HTTP_STREAM_JOB','HTTP_STREAM_REQUEST','HTTP_PROXY_CONNECT_JOB','CONNECT_JOB','SOCKET','SOCKET_POOL','HTTP_TRANSACTION','HTTP_STREAM_POOL_JOB_CONTROLLER','HTTP_STREAM_POOL_JOB','HTTP_STREAM_POOL_GROUP','TCP_CONNECT','SSL_CONNECT','HOST_RESOLVER_IMPL_JOB','HOST_RESOLVER_MANAGER_JOB','PROXY_RESOLUTION_SERVICE','HTTP_STREAM_POOL_ATTEMPT_MANAGER','TRANSPORT_CONNECT_JOB','SSL_CONNECT_JOB','other'))
events=set(('URL_REQUEST_START_JOB','REQUEST_ALIVE','HTTP_STREAM_JOB_CONTROLLER','HTTP_STREAM_JOB_CONTROLLER_BOUND','HTTP_STREAM_JOB_CONTROLLER_PROXY_SERVER_RESOLVED','HTTP_STREAM_JOB','HTTP_STREAM_JOB_BOUND_TO_REQUEST','HTTP_STREAM_REQUEST','HTTP_STREAM_REQUEST_BOUND_TO_JOB','HTTP_STREAM_JOB_INIT_CONNECTION','HTTP_TRANSACTION_TUNNEL_SEND_REQUEST','HTTP_TRANSACTION_SEND_TUNNEL_HEADERS','HTTP_TRANSACTION_READ_TUNNEL_RESPONSE_HEADERS','HTTP_PROXY_CONNECT_JOB_CONNECT','HTTP_PROXY_CONNECT_JOB','CONNECT_JOB','CONNECT_JOB_SET_SOCKET','SOCKET_POOL_BOUND_TO_CONNECT_JOB','SOCKET_POOL_BOUND_TO_SOCKET','SOCKET_POOL_CONNECT_JOB_CREATED','SOCKET_ALIVE','TCP_CONNECT','SSL_CONNECT','HTTP_STREAM_POOL_JOB_CONTROLLER_ALIVE','HTTP_STREAM_POOL_JOB_CONTROLLER_JOB_BOUND','HTTP_STREAM_POOL_JOB_CONTROLLER_PRECONNECT_BOUND','HTTP_STREAM_POOL_JOB_ALIVE','PROXY_RESOLUTION_SERVICE','PROXY_RESOLUTION_SERVICE_RESOLVED_PROXY_LIST','HTTP_TRANSACTION_SEND_REQUEST','HTTP_TRANSACTION_SEND_REQUEST_HEADERS','other'))
def uint(x,nullable=False):assert (nullable and x is None) or type(x) is int and 0<=x<=4294967295
def sint(x):assert x is None or type(x) is int and -2147483648<=x<=2147483647
def en(x,vals):assert x in vals
for q in ev:
 assert set(q)=={'ordinal','source','sourceTypeId','sourceKind','event','eventId','phase','seed','dependency','dependencyTypeId','dependencyKind','url','destination','logicalDestination','originDestination','initiator','requestType','annotation','tunnel','jobType','preconnect','netError'}
 for k in ('ordinal','source','sourceTypeId'):uint(q[k])
 for k in ('eventId','dependency','dependencyTypeId'):uint(q[k],True)
 assert (q['dependency'] is None)==(q['dependencyTypeId'] is None) and type(q['seed']) is bool
 en(q['sourceKind'],types);en(q['dependencyKind'],types);en(q['event'],events)
 en(q['phase'],('PHASE_BEGIN','PHASE_END','PHASE_NONE','BEGIN','END','NONE','other'))
 for k in ('url','destination','logicalDestination','originDestination','initiator','tunnel'):en(q[k],cats)
 en(q['requestType'],('main frame','subframe','other','missing'));en(q['jobType'],('main','preconnect','alternative','dns_alpn_h3','missing'))
 assert q['preconnect'] is None or type(q['preconnect']) is bool;sint(q['annotation']);sint(q['netError'])
 assert q['annotation'] is None or q['event']=='REQUEST_ALIVE' and q['sourceKind']=='URL_REQUEST'
 assert q['preconnect'] is None or q['event']=='HTTP_STREAM_JOB_CONTROLLER'
 assert q['jobType']=='missing' or q['event']=='HTTP_STREAM_JOB'
 print('HARK_LOCAL_FOREIGN_NETLOG_EVENT '+json.dumps(q,separators=(',',':')))
assert [q['ordinal'] for q in ev]==sorted(set(q['ordinal'] for q in ev))
net_ok=False
for x in net:
 assert set(x)=={'status','rawExport','deleted','bytes','events','seedCount','tunnelRows','initiatorRows','clipped','rows'} and x['rawExport']==0 and type(x['deleted']) is bool and type(x['clipped']) is bool
 en(x['status'],('parsed','near_cap','graph_cap','missing','empty','invalid'));assert numeric(x['rows'])==len(ev)
 z={'status':x['status'],'bytes':numeric(x['bytes']),'events':numeric(x['events']),'seedCount':numeric(x['seedCount']),'rows':numeric(x['rows']),'tunnelRows':counters(x['tunnelRows'],categories),'initiatorRows':counters(x['initiatorRows'],r'(?:request_alive|url_request)_'+categories),'rawExport':0,'deleted':x['deleted'],'clipped':x['clipped']}
 print('HARK_LOCAL_FOREIGN_NETLOG '+json.dumps(z,separators=(',',':')))
 net_ok=z['status']=='parsed' and z['deleted'] and not z['clipped'] and 0<z['bytes']<7*1024*1024
f=rows(p,'HARK_LOCAL_FOREIGN_FIXTURE');assert len(f)<=1
for x in f:
 assert set(x)=={'served','missed','upstream','oidc','raw'} and x['upstream']==x['oidc']==x['raw']==0
 print('HARK_LOCAL_FOREIGN_FIXTURE '+json.dumps({'served':numeric(x['served']),'missed':numeric(x['missed']),'upstream':0,'oidc':0,'raw':0},separators=(',',':')))
atomic=rows(p,'HARK_STATIC_ATOMIC_READY');modes=['cold-reduced','normal','live-reduced','live-normal'];assert all(x['engine']=='chromium' and x['width']==320 and x['theme']=='light' and x['mode'] in modes for x in atomic)
pol=rows(p,'HARK_CANDIDATE_CHROMIUM_POLICY');flags=rows(p,'HARK_CANDIDATE_CHROMIUM_LAUNCH_FLAGS');controls=rows(p,'HARK_CANDIDATE_CONTEXT_PROXY_CONTROL')
assert all(x['policyValue'] is False and x['fullChrome']==x['machine']==x['mandatory']==x['platform']==x['ok']==1 for x in pol)
assert all(x['defaultsExact'] and x['networkFlags'] and x['disabledFeaturesCount']==15 for x in flags)
assert all(x['directCandidate']==x['unknownDenied']==x['tokenUsed']==x['productRead']==0 and len(x['cases'])==7 for x in controls)
complete=rc==0 and [x['mode'] for x in atomic]==modes and len(page)==2 and net_ok and len(net)==len(f)==len(controls)==1 and f[0]['served']>0 and f[0]['missed']==0 and [x['kind'] for x in pol]==['direct','formal_after'] and [x['kind'] for x in flags]==['direct','proxy_control','formal']
print('HARK_LOCAL_FOREIGN_DIAGNOSTIC '+json.dumps({'browser_rc':rc,'local_modes':[x['mode'] for x in atomic],'controls':len(controls),'policy':len(pol),'launch_flags':len(flags),'complete':bool(complete),'reproduced_foreign_target':r.get('phase_connect_target',0)>0,'upstream':0,'oidc':0,'alias_write':0,'product_acceptance':0,'local_http_headers_differ':1,'raw_export':0},separators=(',',':')))
assert complete
