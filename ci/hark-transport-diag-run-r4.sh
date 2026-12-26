#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $# == 1 && "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_RUN_ATTEMPT" == 1 ]]
engine=$1; [[ "$engine" == webkit ]]
for k in VERCEL_TOKEN SOURCE_READ_KEY SOURCE_WRITE_KEY GH_READ_TOKEN GITHUB_TOKEN ACTIONS_ID_TOKEN_REQUEST_URL ACTIONS_ID_TOKEN_REQUEST_TOKEN; do [[ -z "${!k:-}" ]]; done
ctl="$GITHUB_WORKSPACE/ci"; tmp=$(mktemp -d "$RUNNER_TEMP/hark-transport-diag.XXXXXXXX"); chmod 700 "$tmp"; name=hark-transport-$GITHUB_RUN_ID-$engine; rp=
cleanup(){ [[ -z "$rp" ]] || { kill -TERM "$rp" 2>/dev/null || true;wait "$rp" 2>/dev/null || true; };docker rm -f "$name" >/dev/null 2>&1 || true;[[ "$tmp" == "$RUNNER_TEMP"/hark-transport-diag.* && -d "$tmp" && ! -L "$tmp" ]] && rm -rf -- "$tmp"; }
trap cleanup EXIT
mkdir -m 700 "$tmp/in" "$tmp/auth"; install -m 0400 "$ctl/hark-candidate-net.cjs" "$tmp/in/hark-candidate-net.cjs";install -m 0400 "$ctl/hark-transport-diag-browser-r4.cjs" "$tmp/in/probe.cjs"
[[ "$(sha256sum "$ctl/hark-candidate-net.cjs" | cut -d' ' -f1)" == 231dab54ea20d5d8876425f184af95c1036f14d12887387a97b1bbd770c9517c ]]
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
nodebin=$(readlink -f "$(command -v node)"); [[ "$("$nodebin" --version)" == v22.24.0 ]]
# Local diagnostic deadline only; no OIDC issuer, token, rule or authentication.
export HARK_OIDC_EXPIRES_UTC_MS=$(( $(date +%s%3N) + 180000 ))
env -i PATH="$PATH" HARK_OIDC_EXPIRES_UTC_MS="$HARK_OIDC_EXPIRES_UTC_MS" python3 "$ctl/hark-transport-diag-relay-r4.py" "$tmp/auth/relay.sock" 120 >"$tmp/relay.log" 2>&1 & rp=$!
for i in {1..50}; do kill -0 "$rp" || exit 78; [[ -S "$tmp/auth/relay.sock" ]] && break;sleep .1;done
[[ -S "$tmp/auth/relay.sock" && "$(stat -c %a "$tmp/auth/relay.sock")" == 600 && ! -e "$tmp/auth/token.sock" ]]
rc=0
timeout --signal=TERM --kill-after=2 90 docker run --rm --name "$name" --log-driver none --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none --workdir /hark-in --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright --env HARK_OIDC_EXPIRES_UTC_MS --mount "type=bind,src=$tmp/in,dst=/hark-in,readonly" --mount "type=bind,src=$tmp/auth/relay.sock,dst=/hark-auth/relay.sock,readonly" --mount "type=bind,src=$nodebin,dst=/hark/node,readonly" --mount "type=bind,src=/tmp/pw-hark-e2e/node_modules,dst=/tmp/pw-hark-e2e/node_modules,readonly" --entrypoint /usr/bin/timeout "$image" --signal=KILL 85 /hark/node /hark-in/probe.cjs "$engine" >"$tmp/browser.log" 2>&1 || rc=$?
kill -TERM "$rp" 2>/dev/null || true;wait "$rp" || rc=78;rp=
# Only safe schema-shaped JSON is printed; do not cat raw logs/URLs.
python3 - "$tmp" "$engine" "$rc" <<'PY'
import json,sys,re
from pathlib import Path
p=Path(sys.argv[1]);engine=sys.argv[2];rc=int(sys.argv[3])
def rows(name,tag):
 x=[json.loads(l[len(tag)+1:]) for l in (p/name).read_text().splitlines() if l.startswith(tag+' ')];assert len(x)<=1;return x
selftest=rows('relay.log','HARK_TRANSPORT_DIAG_COMPAT_SELFTEST')
assert selftest==[{'negative_connect':16,'negative_tls':4,'positive_connect':2,'positive_tls':1,'body_reject':1,'auth_reject':1,'unknown_reject':1,'duplicate_reject':1,'wrong_host_reject':1,'wrong_sni_reject':1,'ech_reject':1,'network':0}]
print('HARK_TRANSPORT_DIAG_COMPAT_SELFTEST '+json.dumps(selftest[0],separators=(',',':')),flush=True)
r=rows('relay.log','HARK_TRANSPORT_DIAG_RELAY_SUMMARY');assert len(r)==1
keys={'accepted','sni_h1','denied','phase_sem','phase_peer','phase_connect_read','phase_connect_target','phase_connect_headers','phase_connect_host','phase_connect_reply','phase_tls_hello','phase_tls_extension_length','phase_tls_sni_missing','phase_tls_alpn_missing','phase_tls_ech','phase_tls_early_data','phase_tls_sni_mismatch','phase_tls_alpn_h2_or_multi','phase_tls_alpn_other','phase_dns','phase_upstream','phase_traffic','traffic_error','eof_client_to_server','eof_server_to_client','bytes_client_to_server','bytes_server_to_client','connect_observed','host_exact','host_no_port','host_other','host_missing','content_length_zero','content_length_other','accept_encoding_known','accept_encoding_other','accept_language_bounded_tags','accept_language_other','accept_wildcard','accept_other','conn_keep_alive','conn_close','conn_other','user_agent_nonempty','user_agent_empty','tls_hello_observed','ech_seen','ech_length_min','ech_length_max','ech_type_outer','ech_type_inner','ech_type_other','ech_sni_exact','ech_sni_other','ech_sni_invalid','ech_alpn_h1_only','ech_alpn_h2_present','ech_alpn_other','ech_alpn_invalid','header_host','header_proxy_connection','header_connection','header_user_agent','header_content_length','header_transfer_encoding','header_accept','header_accept_encoding','header_accept_language','header_cache_control','header_pragma','header_authorization','header_proxy_authorization','header_cookie','header_expect','header_upgrade','header_oidc','header_other','header_malformed','header_duplicate'}
z=r[0];assert set(z)<=keys and {'accepted','sni_h1','denied'}<=set(z) and all(type(v) is int and 0<=v<=100000000 for v in z.values())
print('HARK_TRANSPORT_DIAG_RELAY_SUMMARY '+json.dumps({'engine':engine,**z},separators=(',',':')),flush=True)
phases=[json.loads(l[len('HARK_TRANSPORT_DIAG_PHASE '):]) for l in (p/'browser.log').read_text().splitlines() if l.startswith('HARK_TRANSPORT_DIAG_PHASE ')]
allowed_phase={'init','launch','launch_ok','context','context_ok','route_setup','route_setup_ok','route_enter','route_continue','route_continue_ok','route_error','new_page','new_page_ok','foreground_ok','goto','goto_ok','goto_error','native_meta','native_meta_ok','setup_error','meta_error','cleanup','cleanup_ok'}
allowed_error={'AssertionError','TypeError','ReferenceError','RangeError','SyntaxError','TimeoutError','connection_terminated','target_closed','expected_redirect_rejected','context_scope','window_expired','other'}
assert len(phases)<=64 and all(set(x)=={'engine','phase'} and x['engine']==engine and x['phase'] in allowed_phase for x in phases)
print('HARK_TRANSPORT_DIAG_PHASES '+json.dumps({'engine':engine,'phases':[x['phase'] for x in phases]},separators=(',',':')),flush=True)
fatal=rows('browser.log','HARK_TRANSPORT_DIAG_BROWSER_FATAL')
if fatal:
 q=fatal[0];assert set(q)=={'engine','phase','error'} and q['engine']==engine and q['phase'] in allowed_phase and q['error'] in allowed_error
 print('HARK_TRANSPORT_DIAG_BROWSER_FATAL '+json.dumps(q,separators=(',',':')),flush=True)
b=rows('browser.log','HARK_TRANSPORT_DIAG_BROWSER');control=rows('browser.log','HARK_CANDIDATE_CONTEXT_PROXY_CONTROL')
if control:
 q=control[0];assert q['engine']==engine and q['tokenUsed']==q['productRead']==q['directCandidate']==0 and q['historicalDirect']==1 and q['crossContextCookie']==q['unknownDenied']==0 and len(q['cases'])==7
 assert all(x['family'] in ('v4','v6','localhost','foreign') and x['scheme'] in ('http','https') and type(x['proxyDenied']) is int and x['proxyDenied']>=1 and x['direct']==0 for x in q['cases'])
 print('HARK_TRANSPORT_DIAG_PROXY_CONTROL '+json.dumps({'engine':engine,'cases':len(q['cases']),'directCandidate':0,'tokenUsed':0},separators=(',',':')),flush=True)
if b:
 q=b[0];assert set(q)=={'engine','response','knownProtected','routeContinue','documentFailures','foreignRequests','navResult','closeRejected','routeErrors','error','meta','tokenUsed','ruleWrite','aliasWrite','production'} and q['engine']==engine
 for k in ('knownProtected','routeContinue','documentFailures','foreignRequests','closeRejected','routeErrors','tokenUsed','ruleWrite','aliasWrite','production'):assert type(q[k]) is int and 0<=q[k]<=10000
 assert q['tokenUsed']==q['ruleWrite']==q['aliasWrite']==q['production']==0 and q['navResult'] in ('not_started','resolved','rejected','setup_rejected') and (q['error'] is None or q['error'] in allowed_error)
 if q['response'] is not None:assert set(q['response'])=={'status','location'} and type(q['response']['status']) is int and 0<=q['response']['status']<=599 and q['response']['location'] in ('none','other','invalid','vercel_sso_or_login')
 m=q['meta'];assert set(m)=={'libsoupPackageVersions','networkProcesses','forceH1Env','libsoupMapped','chromiumProcesses','chromiumNetworkProcesses','disableFeatureArgs','lastDisableEch','anyDisableEch','disableH2','disableQuic'} and len(m['libsoupPackageVersions'])<=2 and all(re.fullmatch(r'[0-9][A-Za-z0-9.+:~\-]{0,79}',v) for v in m['libsoupPackageVersions'])
 assert all(type(m[k]) is int and 0<=m[k]<=100 for k in ('networkProcesses','forceH1Env','libsoupMapped','chromiumProcesses','chromiumNetworkProcesses','disableFeatureArgs','lastDisableEch','anyDisableEch','disableH2','disableQuic'))
 print('HARK_TRANSPORT_DIAG_BROWSER '+json.dumps(q,separators=(',',':')),flush=True)
print('HARK_TRANSPORT_DIAG_RESULT '+json.dumps({'engine':engine,'rc':rc,'browser_receipt':len(b),'proxy_control':len(control),'fatal_receipt':len(fatal),'phase_receipt':len(phases),'accepted':z['accepted'],'sni_h1':z['sni_h1'],'denied':z['denied'],'token_used':0,'rule_write':0,'alias_write':0,'production':0},separators=(',',':')),flush=True)
assert rc==0 and len(b)==len(control)==1 and b[0]['knownProtected']==1 and b[0]['routeContinue']==1 and b[0]['routeErrors']==0 and z['accepted']==z['sni_h1']>=1
assert z['denied']==z.get('phase_connect_target',0) and z.get('ech_seen',0)==0
n=z['accepted'];assert z.get('connect_observed')==n and all(z.get(k)==n for k in ('header_host','header_connection','header_accept_encoding','header_accept_language','conn_keep_alive','accept_encoding_known','accept_language_bounded_tags')) and z.get('host_exact',0)+z.get('host_no_port',0)==n
assert all(z.get(k,0)==0 for k in ('header_other','header_malformed','header_duplicate','header_authorization','header_proxy_authorization','header_oidc','header_cookie','header_content_length','header_transfer_encoding','host_other','host_missing'))
print('HARK_WEBKIT_COMPAT_ANONYMOUS result=pass strict_h1_sni=1 ech=0 header_values_scoped=1 credentials=0 alias_write=0 production=0',flush=True)
PY
[[ ! -e "$tmp/auth/relay.sock" ]]
