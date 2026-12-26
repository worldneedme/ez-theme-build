#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $# == 1 && "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_RUN_ATTEMPT" == 1 ]]
engine=$1; [[ "$engine" == chromium ]]
for k in VERCEL_TOKEN SOURCE_READ_KEY SOURCE_WRITE_KEY GH_READ_TOKEN GITHUB_TOKEN ACTIONS_ID_TOKEN_REQUEST_URL ACTIONS_ID_TOKEN_REQUEST_TOKEN; do [[ -z "${!k:-}" ]]; done
ctl="$GITHUB_WORKSPACE/ci"; tmp=$(mktemp -d "$RUNNER_TEMP/hark-transport-diag.XXXXXXXX"); chmod 700 "$tmp"; name=hark-transport-$GITHUB_RUN_ID-$engine; rp=
cleanup(){ [[ -z "$rp" ]] || { kill -TERM "$rp" 2>/dev/null || true;wait "$rp" 2>/dev/null || true; };docker rm -f "$name" >/dev/null 2>&1 || true;[[ "$tmp" == "$RUNNER_TEMP"/hark-transport-diag.* && -d "$tmp" && ! -L "$tmp" ]] && rm -rf -- "$tmp"; }
trap cleanup EXIT
mkdir -m 700 "$tmp/in" "$tmp/auth"; printf '%s\n' '{"EncryptedClientHelloEnabled":false}' >"$tmp/policy.json"; chmod 0444 "$tmp/policy.json"; install -m 0400 "$ctl/hark-candidate-net.cjs" "$tmp/in/hark-candidate-net.cjs";install -m 0400 "$ctl/hark-chromium-policy-diag-browser-r10.cjs" "$tmp/in/probe.cjs";install -m 0400 "$ctl/hark-chromium-netlog-r10.cjs" "$tmp/in/hark-chromium-netlog-r10.cjs"
[[ "$(sha256sum "$ctl/hark-candidate-net.cjs" | cut -d' ' -f1)" == 231dab54ea20d5d8876425f184af95c1036f14d12887387a97b1bbd770c9517c ]]
python3 "$ctl/hark-chromium-policy-diag-instrument-r6.py" "$tmp/in/hark-candidate-net.cjs"
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
nodebin=$(readlink -f "$(command -v node)"); [[ "$("$nodebin" --version)" == v22.24.0 ]]
# Local diagnostic deadline only; no OIDC issuer, token, rule or authentication.
export HARK_OIDC_EXPIRES_UTC_MS=$(( $(date +%s%3N) + 180000 ))
env -i PATH="$PATH" HARK_OIDC_EXPIRES_UTC_MS="$HARK_OIDC_EXPIRES_UTC_MS" python3 "$ctl/hark-transport-diag-relay-r1.py" "$tmp/auth/relay.sock" 120 >"$tmp/relay.log" 2>&1 & rp=$!
for i in {1..50}; do kill -0 "$rp" || exit 78; [[ -S "$tmp/auth/relay.sock" ]] && break;sleep .1;done
[[ -S "$tmp/auth/relay.sock" && "$(stat -c %a "$tmp/auth/relay.sock")" == 600 && ! -e "$tmp/auth/token.sock" ]]
rc=0
timeout --signal=TERM --kill-after=2 90 docker run --rm --name "$name" --log-driver none --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --tmpfs /hark-netlog:rw,nosuid,nodev,noexec,mode=0700,uid=$(id -u),gid=$(id -g),size=16m --network none --workdir /hark-in --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright --env HARK_OIDC_EXPIRES_UTC_MS --mount "type=bind,src=$tmp/in,dst=/hark-in,readonly" --mount "type=bind,src=$tmp/policy.json,dst=/etc/chromium/policies/managed/hark-ech.json,readonly" --mount "type=bind,src=$tmp/policy.json,dst=/etc/opt/chrome_for_testing/policies/managed/hark-ech.json,readonly" --mount "type=bind,src=$tmp/auth/relay.sock,dst=/hark-auth/relay.sock,readonly" --mount "type=bind,src=$nodebin,dst=/hark/node,readonly" --mount "type=bind,src=/tmp/pw-hark-e2e/node_modules,dst=/tmp/pw-hark-e2e/node_modules,readonly" --entrypoint /usr/bin/timeout "$image" --signal=KILL 85 /hark/node /hark-in/probe.cjs "$engine" >"$tmp/browser.log" 2>&1 || rc=$?
kill -TERM "$rp" 2>/dev/null || true;wait "$rp" || rc=78;rp=
# Only safe schema-shaped JSON is printed; do not cat raw logs/URLs.
python3 - "$tmp" "$engine" "$rc" <<'PY'
import json,sys,re
from pathlib import Path
p=Path(sys.argv[1]);engine=sys.argv[2];rc=int(sys.argv[3])
def rows(name,tag):
 x=[json.loads(l[len(tag)+1:]) for l in (p/name).read_text().splitlines() if l.startswith(tag+' ')];assert len(x)<=1;return x
r=rows('relay.log','HARK_TRANSPORT_DIAG_RELAY_SUMMARY');assert len(r)==1
keys={'accepted','sni_h1','denied','phase_sem','phase_peer','phase_connect_read','phase_connect_target','phase_connect_headers','phase_connect_host','phase_connect_reply','phase_tls_hello','phase_tls_extension_length','phase_tls_sni_missing','phase_tls_alpn_missing','phase_tls_ech','phase_tls_early_data','phase_tls_sni_mismatch','phase_tls_alpn_h2_or_multi','phase_tls_alpn_other','phase_dns','phase_upstream','phase_traffic','traffic_error','eof_client_to_server','eof_server_to_client','bytes_client_to_server','bytes_server_to_client'}
z=r[0];assert set(z)<=keys and {'accepted','sni_h1','denied'}<=set(z) and all(type(v) is int and 0<=v<=100000000 for v in z.values())
print('HARK_TRANSPORT_DIAG_RELAY_SUMMARY '+json.dumps({'engine':engine,**z},separators=(',',':')),flush=True)
phases=[json.loads(l[len('HARK_TRANSPORT_DIAG_PHASE '):]) for l in (p/'browser.log').read_text().splitlines() if l.startswith('HARK_TRANSPORT_DIAG_PHASE ')]
allowed_phase={'proxy_control_cdp','policy_mounts','direct_launch','direct_launch_ok','direct_cdp','direct_policy_context','direct_policy_page','direct_policy_row','direct_policy_ok','direct_closed','proxy_control_launch','formal_launch','formal_cdp','formal_policy_context','formal_policy_page','formal_policy_row','formal_policy_ok','init','launch','launch_ok','context','context_ok','route_setup','route_setup_ok','route_enter','route_continue','route_continue_ok','route_error','new_page','new_page_ok','foreground_ok','goto','goto_ok','goto_error','native_meta','native_meta_ok','setup_error','meta_error','cleanup','cleanup_ok'}
allowed_error={'AssertionError','TypeError','ReferenceError','RangeError','SyntaxError','TimeoutError','connection_terminated','target_closed','expected_redirect_rejected','context_scope','window_expired','other'}
assert len(phases)<=64 and all(set(x)=={'engine','phase'} and x['engine']==engine and x['phase'] in allowed_phase for x in phases)
print('HARK_TRANSPORT_DIAG_PHASES '+json.dumps({'engine':engine,'phases':[x['phase'] for x in phases]},separators=(',',':')),flush=True)
fatal=rows('browser.log','HARK_TRANSPORT_DIAG_BROWSER_FATAL')
if fatal:
 q=fatal[0];assert set(q)=={'engine','phase','error'} and q['engine']==engine and q['phase'] in allowed_phase and q['error'] in allowed_error
 print('HARK_TRANSPORT_DIAG_BROWSER_FATAL '+json.dumps(q,separators=(',',':')),flush=True)
mounts=[json.loads(l[len('HARK_CHROMIUM_POLICY_MOUNT '):]) for l in (p/'browser.log').read_text().splitlines() if l.startswith('HARK_CHROMIUM_POLICY_MOUNT ')]
import hashlib
policy_bytes=b'{"EncryptedClientHelloEnabled":false}\n'
assert len(mounts)<=2
for i,q in enumerate(mounts):
 assert q=={'kind':('chromium','cft')[i],'mode':444,'bytes':len(policy_bytes),'sha256':hashlib.sha256(policy_bytes).hexdigest(),'exact':1}
 print('HARK_CHROMIUM_POLICY_MOUNT '+json.dumps(q,separators=(',',':')),flush=True)
pr=[json.loads(l[len('HARK_CHROMIUM_POLICY_ROW '):]) for l in (p/'browser.log').read_text().splitlines() if l.startswith('HARK_CHROMIUM_POLICY_ROW ')]
assert len(pr)<=2
for i,q in enumerate(pr):
 assert set(q)=={'kind','tables','normalTables','legacyChromeTables','matchingRows','value','level','scope','source','domSource','domValue','domStatus','issues','visible','extension','pass'} and q['kind']==('direct','formal')[i]
 assert all(type(q[k]) is int and 0<=q[k]<=10000 for k in ('tables','normalTables','legacyChromeTables','matchingRows'))
 enums={'value':('false','true','unset','other'),'level':('mandatory','recommended','missing','other'),'scope':('machine','user','missing','other'),'source':('platform','legacy_key','missing','other'),'domSource':('platform','missing','empty','other'),'domValue':('false','true','missing','empty','other'),'domStatus':('ok','missing','empty','other')}
 assert all(q[k] in vals for k,vals in enums.items()) and all(type(q[k]) is bool for k in ('issues','visible','extension','pass'))
 assert q['pass']==(q['matchingRows']==1 and q['value']=='false' and q['level']=='mandatory' and q['scope']=='machine' and q['source']=='platform' and q['domSource']=='platform' and q['domValue']=='false' and q['domStatus']=='ok' and not q['issues'] and q['visible'] and not q['extension'])
 print('HARK_CHROMIUM_POLICY_ROW '+json.dumps(q,separators=(',',':')),flush=True)
rej=[json.loads(l[len('HARK_CHROMIUM_PROXY_REJECT '):]) for l in (p/'browser.log').read_text().splitlines() if l.startswith('HARK_CHROMIUM_PROXY_REJECT ')]
assert len(rej)<=100
for q in rej:
 assert set(q)=={'method','kind','family','service'} and q['method'] in ('GET','CONNECT','unknown') and q['kind'] in ('exact_sentinel_favicon','same_sentinel_other','reserved_foreign','other_authority','malformed','oversize') and q['family'] in ('v4','localhost','v6','foreign','other')
 assert q['service'] in ('none','unlisted','google_www','google_root','gaia','gaia_capabilities','oauth2','oauth_manager','google_apis','clients2_update','clients3_probe','clients4_variations','component_update','component_redirector','component_download','safe_browsing_api','safe_browsing','optimization_guide','translate_api','translate','connectivity_check','gstatic_www','lens','lens_api','webstore_api','webstore','client_services','autofill','content_autofill','suggest','google_dns','play','youtube_accounts','youtube_www','fonts_api','fonts_static','gaia_http')
 if q['kind']=='exact_sentinel_favicon':assert q['method']=='GET' and q['family'] in ('v4','localhost','v6')
 print('HARK_CHROMIUM_PROXY_REJECT '+json.dumps(q,separators=(',',':')),flush=True)
# Validate finite numeric and fixed enum projection only. Raw file was never mounted or exported.
nl=rows('browser.log','HARK_CHROMIUM_NETLOG_SUMMARY')
nr=[json.loads(l[len('HARK_CHROMIUM_NETLOG_EVENT '):]) for l in (p/'browser.log').read_text().splitlines() if l.startswith('HARK_CHROMIUM_NETLOG_EVENT ')]
assert len(nl)<=1 and len(nr)<=240
if nl:
 q=nl[0];assert set(q)=={'status','bytes','events','seedCount','aimAnnotationRows','clipped','rows','annotationRows','googleTunnelRows','deleted','tokenUsed','rawExport'} and q['status'] in ('missing','oversize','empty','invalid','parsed')
 assert q['tokenUsed']==q['rawExport']==0 and q['deleted'] is True and type(q['clipped']) is bool
 assert all(type(q[k]) is int and 0<=q[k]<=16777216 for k in ('bytes','events','seedCount','aimAnnotationRows','rows','annotationRows','googleTunnelRows')) and q['rows']==len(nr)
 types=["URL_REQUEST","HTTP_STREAM_JOB_CONTROLLER","HTTP_STREAM_JOB","HTTP_STREAM_REQUEST","HTTP_PROXY_CONNECT_JOB","CONNECT_JOB","SOCKET","SOCKET_POOL","HTTP_TRANSACTION","HTTP_STREAM_POOL_JOB_CONTROLLER","HTTP_STREAM_POOL_JOB","HTTP_STREAM_POOL_GROUP","TCP_CONNECT","SSL_CONNECT","HOST_RESOLVER_IMPL_JOB","HOST_RESOLVER_MANAGER_JOB","PROXY_RESOLUTION_SERVICE","HTTP_STREAM_POOL_ATTEMPT_MANAGER","TRANSPORT_CONNECT_JOB","SSL_CONNECT_JOB"]+['other']
 kinds=["URL_REQUEST_START_JOB","REQUEST_ALIVE","HTTP_STREAM_JOB_CONTROLLER","HTTP_STREAM_JOB_CONTROLLER_BOUND","HTTP_STREAM_JOB_CONTROLLER_PROXY_SERVER_RESOLVED","HTTP_STREAM_JOB","HTTP_STREAM_JOB_BOUND_TO_REQUEST","HTTP_STREAM_REQUEST","HTTP_STREAM_REQUEST_BOUND_TO_JOB","HTTP_STREAM_JOB_INIT_CONNECTION","HTTP_TRANSACTION_TUNNEL_SEND_REQUEST","HTTP_TRANSACTION_SEND_TUNNEL_HEADERS","HTTP_TRANSACTION_READ_TUNNEL_RESPONSE_HEADERS","HTTP_PROXY_CONNECT_JOB_CONNECT","HTTP_PROXY_CONNECT_JOB","CONNECT_JOB","CONNECT_JOB_SET_SOCKET","SOCKET_POOL_BOUND_TO_CONNECT_JOB","SOCKET_POOL_BOUND_TO_SOCKET","SOCKET_POOL_CONNECT_JOB_CREATED","SOCKET_ALIVE","TCP_CONNECT","SSL_CONNECT","HTTP_STREAM_POOL_JOB_CONTROLLER_ALIVE","HTTP_STREAM_POOL_JOB_CONTROLLER_JOB_BOUND","HTTP_STREAM_POOL_JOB_CONTROLLER_PRECONNECT_BOUND","HTTP_STREAM_POOL_JOB_ALIVE","PROXY_RESOLUTION_SERVICE","PROXY_RESOLUTION_SERVICE_RESOLVED_PROXY_LIST","HTTP_TRANSACTION_SEND_REQUEST","HTTP_TRANSACTION_SEND_REQUEST_HEADERS"]+['other']
 for x in nr:
  assert set(x)=={'ordinal','source','sourceTypeId','sourceKind','event','eventId','phase','seed','dependency','dependencyTypeId','dependencyKind','path','initiator','requestType','annotation','preconnect','netError','tunnelGoogle','googleDestination','jobType'}
  assert x['sourceKind'] in types and x['dependencyKind'] in types and x['event'] in kinds and x['phase'] in ('PHASE_BEGIN','PHASE_END','PHASE_NONE','BEGIN','END','NONE','other')
  assert x['path'] in ('root','generate204','gen204','searchdomaincheck','search','suggest','newtab','aim_folae','favicon','chrome','chrome_newtab','other','missing') and x['initiator'] in ('missing','none','chrome_internal','chrome_extension','google_www','loopback','about','other') and x['requestType'] in ('main frame','subframe','other','missing')
  assert all(type(x[k]) is bool for k in ('seed','tunnelGoogle','googleDestination')) and x['jobType'] in ('main','preconnect','alternative','dns_alpn_h3','missing') and (x['preconnect'] is None or type(x['preconnect']) is bool)
  assert all(type(x[k]) is int and 0<=x[k]<=4294967295 for k in ('ordinal','source','sourceTypeId')) and all(x[k] is None or type(x[k]) is int and 0<=x[k]<=4294967295 for k in ('dependency','dependencyTypeId','eventId'))
  assert all(x[k] is None or type(x[k]) is int and -2147483648<=x[k]<=2147483647 for k in ('annotation','netError'))
  if x['annotation'] is not None:assert x['event']=='REQUEST_ALIVE' and x['sourceKind']=='URL_REQUEST'
  print('HARK_CHROMIUM_NETLOG_EVENT '+json.dumps(x,separators=(',',':')),flush=True)
 assert q['annotationRows']==sum(x['annotation'] is not None and x['seed'] for x in nr) and q['googleTunnelRows']==sum(x['tunnelGoogle'] for x in nr) and q['aimAnnotationRows']>=sum(x['annotation']==109231476 for x in nr)
 print('HARK_CHROMIUM_NETLOG_SUMMARY '+json.dumps(q,separators=(',',':')),flush=True)
else:assert not nr
flags=[json.loads(l[len('HARK_CHROMIUM_LAUNCH_FLAGS '):]) for l in (p/'browser.log').read_text().splitlines() if l.startswith('HARK_CHROMIUM_LAUNCH_FLAGS ')]
assert len(flags)<=3
for i,q in enumerate(flags):
 assert set(q)=={'kind','disableFeaturesCount','disabledFeaturesCount','pwDefaultFeaturesCount','diagnosticFeaturesCount','defaultsExact','preconnectToSearchDisabled','aimEnabledDisabled','networkFlags','obsoleteEchArg','tokenUsed'} and q['kind']==('direct','proxy_control','formal')[i] and q['tokenUsed']==0
 assert all(type(q[k]) is int and 0<=q[k]<=1000 for k in ('disableFeaturesCount','disabledFeaturesCount','pwDefaultFeaturesCount','diagnosticFeaturesCount')) and all(type(q[k]) is bool for k in ('defaultsExact','preconnectToSearchDisabled','aimEnabledDisabled','networkFlags','obsoleteEchArg'))
 print('HARK_CHROMIUM_LAUNCH_FLAGS '+json.dumps(q,separators=(',',':')),flush=True)
policy=[json.loads(l[len('HARK_CHROMIUM_POLICY '):]) for l in (p/'browser.log').read_text().splitlines() if l.startswith('HARK_CHROMIUM_POLICY ')]
assert len(policy)<=2
for i,q in enumerate(policy):
 assert q=={'kind':('direct','formal')[i],'version':'141.0.7390.37','revision':1194,'fullChrome':1,'policyValue':False,'machine':1,'mandatory':1,'platform':1,'ok':1,'productRead':0,'tokenUsed':0}
 print('HARK_CHROMIUM_POLICY '+json.dumps(q,separators=(',',':')),flush=True)
pd=[json.loads(l[len('HARK_CHROMIUM_PROXY_DIAG '):]) for l in (p/'browser.log').read_text().splitlines() if l.startswith('HARK_CHROMIUM_PROXY_DIAG ')]
assert len(pd)<=40
for q in pd:
 assert isinstance(q,dict) and set(q)<= {'stage','family','scheme','directDelta','proxyDelta','unknown'} and q['stage'] in {'sentinel_begin','sentinel_ready','control_launch','control_launch_ok','history_begin','history_response','history_cookie','history_closed','candidate_begin','candidate_cookie','case_begin','case_done','foreign_begin','foreign_done','candidate_closed','control_finalize','control_ok','formal_launch','formal_launch_ok'}
 for k in ('directDelta','proxyDelta','unknown'):
  if k in q:assert type(q[k]) is int and 0<=q[k]<=10000
 if 'family' in q:assert q['family'] in ('v4','v6','localhost','foreign')
 if 'scheme' in q:assert q['scheme'] in ('http','https')
 print('HARK_CHROMIUM_PROXY_DIAG '+json.dumps(q,separators=(',',':')),flush=True)
final=[q for q in pd if q['stage']=='control_finalize'];assert len(final)<=1
if final:assert len(rej)==final[0]['unknown']
b=rows('browser.log','HARK_TRANSPORT_DIAG_BROWSER');control=rows('browser.log','HARK_CANDIDATE_CONTEXT_PROXY_CONTROL')
if control:
 q=control[0];assert q['engine']==engine and q['tokenUsed']==q['productRead']==q['directCandidate']==0 and q['historicalDirect']==1 and q['crossContextCookie']==q['unknownDenied']==0 and len(q['cases'])==7
 assert {(x['family'],x['scheme']) for x in q['cases']}=={(f,s) for f in ('v4','v6','localhost') for s in ('http','https')}|{('foreign','https')}
 assert all(x['family'] in ('v4','v6','localhost','foreign') and x['scheme'] in ('http','https') and type(x['proxyDenied']) is int and x['proxyDenied']>=1 and x['direct']==0 for x in q['cases'])
 print('HARK_TRANSPORT_DIAG_PROXY_CONTROL '+json.dumps({'engine':engine,'cases':len(q['cases']),'directCandidate':0,'tokenUsed':0},separators=(',',':')),flush=True)
if b:
 q=b[0];assert set(q)=={'engine','response','knownProtected','routeContinue','documentFailures','foreignRequests','navResult','closeRejected','routeErrors','error','meta','tokenUsed','ruleWrite','aliasWrite','production'} and q['engine']==engine
 for k in ('knownProtected','routeContinue','documentFailures','foreignRequests','closeRejected','routeErrors','tokenUsed','ruleWrite','aliasWrite','production'):assert type(q[k]) is int and 0<=q[k]<=10000
 assert q['tokenUsed']==q['ruleWrite']==q['aliasWrite']==q['production']==0 and q['navResult'] in ('not_started','resolved','rejected','setup_rejected') and (q['error'] is None or q['error'] in allowed_error)
 if q['response'] is not None:assert set(q['response'])=={'status','location'} and type(q['response']['status']) is int and 0<=q['response']['status']<=599 and q['response']['location'] in ('none','other','invalid','vercel_sso_or_login')
 m=q['meta'];assert set(m)=={'libsoupPackageVersions','networkProcesses','forceH1Env','libsoupMapped'} and len(m['libsoupPackageVersions'])<=2 and all(re.fullmatch(r'[0-9][A-Za-z0-9.+:~\-]{0,79}',v) for v in m['libsoupPackageVersions'])
 assert all(type(m[k]) is int and 0<=m[k]<=100 for k in ('networkProcesses','forceH1Env','libsoupMapped'))
 print('HARK_TRANSPORT_DIAG_BROWSER '+json.dumps(q,separators=(',',':')),flush=True)
print('HARK_TRANSPORT_DIAG_RESULT '+json.dumps({'engine':engine,'rc':rc,'browser_receipt':len(b),'proxy_control':len(control),'fatal_receipt':len(fatal),'phase_receipt':len(phases),'accepted':z['accepted'],'sni_h1':z['sni_h1'],'denied':z['denied'],'token_used':0,'rule_write':0,'alias_write':0,'production':0},separators=(',',':')),flush=True)
assert len(nl)==1 and nl[0]['status']=='parsed' and nl[0]['deleted'] is True and not nl[0]['clipped'] and nl[0]['aimAnnotationRows']==0 and nl[0]['googleTunnelRows']==0
assert rc==0 and len(rej)==0 and len(flags)==3 and all(q['defaultsExact'] and q['preconnectToSearchDisabled'] and q['aimEnabledDisabled'] and q['networkFlags'] and not q['obsoleteEchArg'] and q['disableFeaturesCount']==1 and q['disabledFeaturesCount']==15 and q['pwDefaultFeaturesCount']==13 and q['diagnosticFeaturesCount']==2 for q in flags) and len(b)==len(control)==1 and len(policy)==len(mounts)==len(pr)==2 and all(x['pass'] for x in pr) and b[0]['knownProtected']==1 and z['accepted']==z['sni_h1']>=1 and z.get('phase_tls_ech',0)==0 and z['denied']==z.get('phase_connect_target',0)
PY
[[ ! -e "$tmp/auth/relay.sock" ]]
