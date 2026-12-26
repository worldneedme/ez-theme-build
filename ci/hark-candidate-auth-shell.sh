# shellcheck shell=bash
hark_auth_start(){
  [[ $# == 2 && ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted && ${GITHUB_RUN_ATTEMPT:-} == 1 ]] || return 78
  HARK_AUTH_MODE=$1; [[ "$HARK_AUTH_MODE" == browser || "$HARK_AUTH_MODE" == http ]] || return 78
  local ttl; ttl=$(python3 - "$2" <<'PY'
import os,sys,time
cap=int(sys.argv[1]);remaining=(int(os.environ['HARK_OIDC_EXPIRES_UTC_MS'])-time.time_ns()//1000000)//1000
assert 1<=cap<=5400 and remaining>60
print(min(cap,remaining-2))
PY
  ) || return 78
  [[ "$ttl" =~ ^[1-9][0-9]*$ ]] || return 78
  HARK_AUTH_DIR=$(mktemp -d "$RUNNER_TEMP/hark-candidate-auth.XXXXXXXX"); chmod 700 "$HARK_AUTH_DIR"
  HARK_AUTH_BP=; HARK_AUTH_RP=
  env -u VERCEL_TOKEN python3 "$ctl/hark-candidate-oidc-broker.py" "$HARK_AUTH_DIR/token.sock" "$ttl" >"$HARK_AUTH_DIR/broker.log" 2>&1 & HARK_AUTH_BP=$!
  if [[ "$HARK_AUTH_MODE" == browser ]]; then
    env -u ACTIONS_ID_TOKEN_REQUEST_URL -u ACTIONS_ID_TOKEN_REQUEST_TOKEN -u VERCEL_TOKEN python3 "$ctl/hark-candidate-connect-relay.py" "$HARK_AUTH_DIR/relay.sock" "$ttl" >"$HARK_AUTH_DIR/relay.log" 2>&1 & HARK_AUTH_RP=$!
  fi
  local i; for i in {1..50}; do
    kill -0 "$HARK_AUTH_BP" 2>/dev/null || return 78
    if [[ "$HARK_AUTH_MODE" == browser ]];then kill -0 "$HARK_AUTH_RP" 2>/dev/null || return 78;fi
    if [[ -S "$HARK_AUTH_DIR/token.sock" && $(stat -c '%a' "$HARK_AUTH_DIR/token.sock") == 600 ]] && { [[ "$HARK_AUTH_MODE" == http ]] || [[ -S "$HARK_AUTH_DIR/relay.sock" && $(stat -c '%a' "$HARK_AUTH_DIR/relay.sock") == 600 ]]; }; then
      export HARK_OIDC_BROKER_SOCKET="$HARK_AUTH_DIR/token.sock"
      printf 'HARK_CANDIDATE_AUTH_READY mode=%s no_product_read=1 unix_only=1\n' "$HARK_AUTH_MODE";return 0
    fi
    sleep .1
  done
  return 78
}
hark_auth_abort(){
  local p; for p in "${HARK_AUTH_RP:-}" "${HARK_AUTH_BP:-}"; do [[ -z "$p" ]] || { kill -TERM "$p" 2>/dev/null || true; wait "$p" 2>/dev/null || true; }; done
  if [[ ${HARK_AUTH_DIR:-} == "$RUNNER_TEMP"/hark-candidate-auth.* && -d "$HARK_AUTH_DIR" && ! -L "$HARK_AUTH_DIR" ]];then rm -rf -- "$HARK_AUTH_DIR";fi
  unset HARK_AUTH_BP HARK_AUTH_RP HARK_AUTH_DIR HARK_AUTH_MODE HARK_OIDC_BROKER_SOCKET
}
hark_auth_finish(){
  [[ $# == 1 && $1 =~ ^[0-9]{1,3}$ ]] || return 78
  local original_rc=$1 p cleanup_rc=0 proof_rc=0
  for p in "${HARK_AUTH_RP:-}" "${HARK_AUTH_BP:-}"; do [[ -z "$p" ]] || { kill -TERM "$p" 2>/dev/null || true; wait "$p" || cleanup_rc=78; }; done
  HARK_AUTH_RP=; HARK_AUTH_BP=
  python3 - "$HARK_AUTH_DIR" "$HARK_AUTH_MODE" "$original_rc" "$cleanup_rc" <<'PY' || proof_rc=78
import json,sys,time,os
from pathlib import Path
p=Path(sys.argv[1]);mode=sys.argv[2];rc=int(sys.argv[3]);cleanup=int(sys.argv[4]);assert mode in ('browser','http') and cleanup==0
def read(name,tag,keys):
 f=p/name;assert f.is_file() and not f.is_symlink() and f.stat().st_size<=1024*1024
 lines=[json.loads(l[len(tag)+1:]) for l in f.read_text().splitlines() if l.startswith(tag+' ')];assert len(lines)==1 and set(lines[0])==set(keys) and all(type(v) is int and v>=0 for v in lines[0].values());return lines[0]
b=read('broker.log','HARK_CANDIDATE_OIDC_BROKER_SUMMARY',('issued','served','denied'));r={'accepted':0,'sni_h1':0,'denied':0}
if mode=='browser':r=read('relay.log','HARK_CANDIDATE_RELAY_SUMMARY',('accepted','sni_h1','denied'))
print('HARK_CANDIDATE_AUTH_CLEANUP '+json.dumps({'mode':mode,'formal_rc':rc,'broker':b,'relay':r,'window_live':int(time.time_ns()//1000000<int(os.environ['HARK_OIDC_EXPIRES_UTC_MS']))},separators=(',',':')),flush=True)
assert b['denied']==0 and r['denied']==0 and r['accepted']==r['sni_h1'];assert not (p/'token.sock').exists() and not (p/'relay.sock').exists()
if rc==0:assert b['issued']>=1 and b['served']>=1 and (mode!='browser' or r['accepted']>=1) and time.time_ns()//1000000<int(os.environ['HARK_OIDC_EXPIRES_UTC_MS'])
PY
  hark_auth_abort
  (( original_rc==0 && cleanup_rc==0 && proof_rc==0 )) || return 78
}
