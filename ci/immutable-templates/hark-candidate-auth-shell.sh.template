# shellcheck shell=bash
hark_auth_start(){
  [[ ( $# == 2 || $# == 3 ) && ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted && ${GITHUB_RUN_ATTEMPT:-} == 1 ]] || return 78
  HARK_AUTH_MODE=$1; [[ "$HARK_AUTH_MODE" == browser || "$HARK_AUTH_MODE" == http ]] || return 78
  HARK_AUTH_ENGINES=${3:-}; if [[ "$HARK_AUTH_MODE" == browser ]];then [[ "$HARK_AUTH_ENGINES" == chromium || "$HARK_AUTH_ENGINES" == webkit || "$HARK_AUTH_ENGINES" == chromium,webkit ]] || return 78;else [[ -z "$HARK_AUTH_ENGINES" ]] || return 78;fi
  local ttl; ttl=$(python3 - "$2" <<'PY'
import os,sys,time
cap=int(sys.argv[1]);remaining=(int(os.environ['HARK_OIDC_EXPIRES_UTC_MS'])-time.time_ns()//1000000)//1000
assert 1<=cap<=5400 and remaining>60
print(min(cap,remaining-2))
PY
  ) || return 78
  [[ "$ttl" =~ ^[1-9][0-9]*$ ]] || return 78
  HARK_AUTH_DIR=$(mktemp -d "$RUNNER_TEMP/hark-candidate-auth.XXXXXXXX"); chmod 700 "$HARK_AUTH_DIR"
  HARK_AUTH_BP=; HARK_AUTH_RP_CH=; HARK_AUTH_RP_WK=
  env -u VERCEL_TOKEN python3 "$ctl/hark-candidate-oidc-broker.py" "$HARK_AUTH_DIR/token.sock" "$ttl" >"$HARK_AUTH_DIR/broker.log" 2>&1 & HARK_AUTH_BP=$!
  if [[ "$HARK_AUTH_MODE" == browser ]]; then
    if [[ "$HARK_AUTH_ENGINES" == *chromium* ]]; then
      env -i PATH="$PATH" HARK_OIDC_EXPIRES_UTC_MS="$HARK_OIDC_EXPIRES_UTC_MS" python3 "$ctl/hark-candidate-connect-relay.py" "$HARK_AUTH_DIR/relay-chromium.sock" "$ttl" chromium >"$HARK_AUTH_DIR/relay-chromium.log" 2>&1 & HARK_AUTH_RP_CH=$!
    fi
    if [[ "$HARK_AUTH_ENGINES" == *webkit* ]]; then
      env -i PATH="$PATH" HARK_OIDC_EXPIRES_UTC_MS="$HARK_OIDC_EXPIRES_UTC_MS" python3 "$ctl/hark-candidate-connect-relay.py" "$HARK_AUTH_DIR/relay-webkit.sock" "$ttl" webkit >"$HARK_AUTH_DIR/relay-webkit.log" 2>&1 & HARK_AUTH_RP_WK=$!
    fi
  fi
  local i ready; for i in {1..50}; do
    kill -0 "$HARK_AUTH_BP" 2>/dev/null || return 78
    ready=1
    if [[ -n "$HARK_AUTH_RP_CH" ]];then kill -0 "$HARK_AUTH_RP_CH" 2>/dev/null || return 78; [[ -S "$HARK_AUTH_DIR/relay-chromium.sock" && $(stat -c '%a' "$HARK_AUTH_DIR/relay-chromium.sock") == 600 ]] || ready=0;fi
    if [[ -n "$HARK_AUTH_RP_WK" ]];then kill -0 "$HARK_AUTH_RP_WK" 2>/dev/null || return 78; [[ -S "$HARK_AUTH_DIR/relay-webkit.sock" && $(stat -c '%a' "$HARK_AUTH_DIR/relay-webkit.sock") == 600 ]] || ready=0;fi
    if [[ -S "$HARK_AUTH_DIR/token.sock" && $(stat -c '%a' "$HARK_AUTH_DIR/token.sock") == 600 && "$ready" == 1 ]]; then
      export HARK_OIDC_BROKER_SOCKET="$HARK_AUTH_DIR/token.sock"
      printf 'HARK_CANDIDATE_AUTH_READY mode=%s no_product_read=1 unix_only=1\n' "$HARK_AUTH_MODE";return 0
    fi
    sleep .1
  done
  return 78
}
hark_auth_abort(){
  local p; for p in "${HARK_AUTH_RP_CH:-}" "${HARK_AUTH_RP_WK:-}" "${HARK_AUTH_BP:-}"; do [[ -z "$p" ]] || { kill -TERM "$p" 2>/dev/null || true; wait "$p" 2>/dev/null || true; }; done
  if [[ ${HARK_AUTH_DIR:-} == "$RUNNER_TEMP"/hark-candidate-auth.* && -d "$HARK_AUTH_DIR" && ! -L "$HARK_AUTH_DIR" ]];then rm -rf -- "$HARK_AUTH_DIR";fi
  unset HARK_AUTH_BP HARK_AUTH_RP_CH HARK_AUTH_RP_WK HARK_AUTH_DIR HARK_AUTH_MODE HARK_AUTH_ENGINES HARK_OIDC_BROKER_SOCKET
}
hark_auth_finish(){
  [[ $# == 1 && $1 =~ ^[0-9]{1,3}$ ]] || return 78
  local original_rc=$1 p cleanup_rc=0 proof_rc=0
  for p in "${HARK_AUTH_RP_CH:-}" "${HARK_AUTH_RP_WK:-}" "${HARK_AUTH_BP:-}"; do [[ -z "$p" ]] || { kill -TERM "$p" 2>/dev/null || true; wait "$p" || cleanup_rc=78; }; done
  HARK_AUTH_RP_CH=; HARK_AUTH_RP_WK=; HARK_AUTH_BP=
  python3 - "$HARK_AUTH_DIR" "$HARK_AUTH_MODE" "$original_rc" "$cleanup_rc" "$HARK_AUTH_ENGINES" <<'PY' || proof_rc=78
import json,sys,time,os
from pathlib import Path
p=Path(sys.argv[1]);mode=sys.argv[2];rc=int(sys.argv[3]);cleanup=int(sys.argv[4]);engines=sys.argv[5].split(',') if sys.argv[5] else [];assert mode in ('browser','http') and cleanup==0
assert (mode=='browser' and engines in (['chromium'],['webkit'],['chromium','webkit'])) or (mode=='http' and not engines)
def read(name,tag,keys):
 f=p/name;assert f.is_file() and not f.is_symlink() and f.stat().st_size<=1024*1024
 lines=[json.loads(l[len(tag)+1:]) for l in f.read_text().splitlines() if l.startswith(tag+' ')];assert len(lines)==1 and set(lines[0])==set(keys) and all(type(v) is int and v>=0 for v in lines[0].values());return lines[0]
b=read('broker.log','HARK_CANDIDATE_OIDC_BROKER_SUMMARY',('issued','served','denied'));r={'accepted':0,'sni_h1':0,'denied':0};details={}
keys={'accepted','sni_h1','denied','phase_sem','phase_peer','phase_connect_read','phase_connect_target','phase_connect_headers','phase_connect_host','phase_connect_reply','phase_tls_hello','phase_tls_extension_length','phase_tls_sni_missing','phase_tls_alpn_missing','phase_tls_ech','phase_tls_early_data','phase_tls_sni_mismatch','phase_tls_alpn_h2_or_multi','phase_tls_alpn_other','phase_dns','phase_upstream','phase_traffic','traffic_error','eof_client_to_server','eof_server_to_client','bytes_client_to_server','bytes_server_to_client','connect_observed','host_exact','host_no_port','host_other','host_missing','content_length_zero','content_length_other','accept_encoding_known','accept_encoding_other','accept_language_bounded_tags','accept_language_other','accept_wildcard','accept_other','conn_keep_alive','conn_close','conn_other','user_agent_nonempty','user_agent_empty','tls_hello_observed','ech_seen','ech_length_min','ech_length_max','ech_type_outer','ech_type_inner','ech_type_other','ech_sni_exact','ech_sni_other','ech_sni_invalid','ech_alpn_h1_only','ech_alpn_h2_present','ech_alpn_other','ech_alpn_invalid','header_host','header_proxy_connection','header_connection','header_user_agent','header_content_length','header_transfer_encoding','header_accept','header_accept_encoding','header_accept_language','header_cache_control','header_pragma','header_authorization','header_proxy_authorization','header_cookie','header_expect','header_upgrade','header_oidc','header_other','header_malformed','header_duplicate','connect_profile_old','connect_profile_webkit','profile_accepted_old','profile_accepted_webkit'}
for e in engines:
 f=p/('relay-'+e+'.log');assert f.is_file() and not f.is_symlink() and f.stat().st_size<=1024*1024
 lines=[json.loads(l[len('HARK_CANDIDATE_RELAY_SUMMARY '):]) for l in f.read_text().splitlines() if l.startswith('HARK_CANDIDATE_RELAY_SUMMARY ')]
 assert len(lines)==1;z=lines[0];assert set(z)<=keys and set(r)<=set(z) and all(type(v) is int and 0<=v<=100000000 for v in z.values())
 ps=[json.loads(l[len('HARK_CANDIDATE_CONNECT_PROFILE_SELFTEST '):]) for l in f.read_text().splitlines() if l.startswith('HARK_CANDIDATE_CONNECT_PROFILE_SELFTEST ')]
 assert ps==[{'engine':e,'negative':17 if e=='chromium' else 16,'positive':1 if e=='chromium' else 2,'old_form_preserved':1,'webkit_exact_only':1,'mixed_reject':1,'network':0}]
 assert z.get('profile_accepted_old',0)+z.get('profile_accepted_webkit',0)==z['accepted'] and (e=='webkit' or z.get('profile_accepted_webkit',0)==0)
 if e=='webkit':
  selftests=[json.loads(l[len('HARK_TRANSPORT_DIAG_COMPAT_SELFTEST '):]) for l in f.read_text().splitlines() if l.startswith('HARK_TRANSPORT_DIAG_COMPAT_SELFTEST ')]
  assert selftests==[{'negative_connect':16,'negative_tls':4,'positive_connect':2,'positive_tls':1,'body_reject':1,'auth_reject':1,'unknown_reject':1,'duplicate_reject':1,'wrong_host_reject':1,'wrong_sni_reject':1,'ech_reject':1,'network':0}]
 details[e]=z
 for k in r:r[k]+=z[k]
print('HARK_CANDIDATE_AUTH_CLEANUP '+json.dumps({'mode':mode,'formal_rc':rc,'broker':b,'relay':r,'engine_relay':details,'window_live':int(time.time_ns()//1000000<int(os.environ['HARK_OIDC_EXPIRES_UTC_MS']))},separators=(',',':')),flush=True)
assert b['denied']==0 and r['denied']==0 and r['accepted']==r['sni_h1'];assert not (p/'token.sock').exists() and all(not (p/('relay-'+e+'.sock')).exists() for e in ('chromium','webkit'))
assert all(z['denied']==0 and z['accepted']==z['sni_h1'] and z.get('ech_seen',0)==0 for z in details.values())
if rc==0:assert b['issued']>=1 and b['served']>=1 and all(z['accepted']>=1 and z.get('profile_accepted_'+('webkit' if e=='webkit' else 'old'),0)>=1 for e,z in details.items()) and time.time_ns()//1000000<int(os.environ['HARK_OIDC_EXPIRES_UTC_MS'])
PY
  hark_auth_abort
  (( original_rc==0 && cleanup_rc==0 && proof_rc==0 )) || return 78
}
