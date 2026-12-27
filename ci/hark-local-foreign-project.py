from pathlib import Path
import json,sys,re
from collections import Counter
p,q=map(Path,sys.argv[1:3]);rc=int(sys.argv[3]);assert 0<=rc<=255
for f in (p,q):assert f.is_file() and not f.is_symlink() and f.stat().st_size<=16*1024*1024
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
net=rows(p,'HARK_LOCAL_FOREIGN_NETLOG');assert len(net)<=1
for x in net:
 assert set(x)=={'rawExport','deleted','bytes','events','tunnelRows','initiatorRows','clipped'} and x['rawExport']==0 and x['deleted'] is True and x['clipped'] is False
 print('HARK_LOCAL_FOREIGN_NETLOG '+json.dumps({'bytes':numeric(x['bytes']),'events':numeric(x['events']),'tunnelRows':counters(x['tunnelRows'],categories),'initiatorRows':counters(x['initiatorRows'],r'(?:url_request|preconnect|stream)_'+categories),'rawExport':0,'deleted':True},separators=(',',':')))
f=rows(p,'HARK_LOCAL_FOREIGN_FIXTURE');assert len(f)<=1
for x in f:
 assert set(x)=={'served','missed','upstream','oidc','raw'} and x['upstream']==x['oidc']==x['raw']==0
 print('HARK_LOCAL_FOREIGN_FIXTURE '+json.dumps({'served':numeric(x['served']),'missed':numeric(x['missed']),'upstream':0,'oidc':0,'raw':0},separators=(',',':')))
atomic=rows(p,'HARK_STATIC_ATOMIC_READY');modes=['cold-reduced','normal','live-reduced','live-normal'];assert all(x['engine']=='chromium' and x['width']==320 and x['theme']=='light' and x['mode'] in modes for x in atomic)
pol=rows(p,'HARK_CANDIDATE_CHROMIUM_POLICY');flags=rows(p,'HARK_CANDIDATE_CHROMIUM_LAUNCH_FLAGS');controls=rows(p,'HARK_CANDIDATE_CONTEXT_PROXY_CONTROL')
assert all(x['policyValue'] is False and x['fullChrome']==x['machine']==x['mandatory']==x['platform']==x['ok']==1 for x in pol)
assert all(x['defaultsExact'] and x['networkFlags'] and x['disabledFeaturesCount']==15 for x in flags)
assert all(x['directCandidate']==x['unknownDenied']==x['tokenUsed']==x['productRead']==0 and len(x['cases'])==7 for x in controls)
complete=rc==0 and [x['mode'] for x in atomic]==modes and len(page)==2 and len(net)==len(f)==len(controls)==1 and f[0]['served']>0 and f[0]['missed']==0 and [x['kind'] for x in pol]==['direct','formal_after'] and [x['kind'] for x in flags]==['direct','proxy_control','formal']
print('HARK_LOCAL_FOREIGN_DIAGNOSTIC '+json.dumps({'browser_rc':rc,'local_modes':[x['mode'] for x in atomic],'controls':len(controls),'policy':len(pol),'launch_flags':len(flags),'complete':bool(complete),'reproduced_foreign_target':r.get('phase_connect_target',0)>0,'upstream':0,'oidc':0,'alias_write':0,'product_acceptance':0,'local_http_headers_differ':1,'raw_export':0},separators=(',',':')))
assert complete
