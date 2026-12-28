"""Private scope validation for direct fixed DEMO gate; no deployment rights."""
import json, os, re, subprocess, sys
from pathlib import Path

def check(ok):
    if not ok: raise ValueError()
def unique(pairs):
    d={}
    for k,v in pairs:
        check(k not in d);d[k]=v
    return d
def exact(x,keys):
    check(type(x) is dict and set(x)==set(keys.split()))
def sha(v,n):
    check(type(v) is str and re.fullmatch(r"[a-f0-9]{"+str(n)+"}",v))
def git(*args):
    return subprocess.check_output(["git","-C",str(Path(os.environ["GITHUB_WORKSPACE"])/"control"),*args],stderr=subprocess.DEVNULL,text=True).strip()
def main():
    raw=os.environ["DIRECT_INPUT"];check(0<len(raw.encode())<=8192)
    d=json.loads(raw,object_pairs_hook=unique)
    exact(d,"source_repository candidate_source candidate_parent merge_base prior_source proof_ref historical_ref previous_source deployment index_sha1 index_sha256 prior_manifest prior_index prior_wire pins")
    check(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",d["source_repository"]) is not None)
    check(d["source_repository"] != os.environ["GITHUB_REPOSITORY"])
    check(d["source_repository"].split("/")[0]==os.environ["GITHUB_REPOSITORY_OWNER"])
    for k in ("candidate_source","candidate_parent","merge_base","prior_source","proof_ref","historical_ref","previous_source","index_sha1"):sha(d[k],40)
    for k in ("index_sha256","prior_manifest","prior_index","prior_wire"):sha(d[k],64)
    check(re.fullmatch(r"dpl_[A-Za-z0-9]+",d["deployment"]) is not None)
    exact(d["pins"],"topbar_doc guide date")
    for p in d["pins"].values():
        exact(p,"control trigger");sha(p["control"],40);sha(p["trigger"],40);check(p["control"]!=p["trigger"])
    for v in sorted(set([v for k,v in d.items() if k!="pins"]+[v for p in d["pins"].values() for v in p.values()]),key=len,reverse=True):
        check(isinstance(v,str) and "\n" not in v and "\r" not in v and "%" not in v)
        print("::add-mask::"+v,flush=True)
    check(os.environ["RUNNER_ENVIRONMENT"]=="github-hosted" and os.environ["GITHUB_ACTIONS"]=="true")
    check(os.environ["GITHUB_RUN_ATTEMPT"]=="1" and re.fullmatch(r"[1-9][0-9]*",os.environ["GITHUB_RUN_ID"]) and os.environ["GITHUB_EVENT_NAME"]=="push")
    check(os.environ["GITHUB_REF"]=="refs/heads/ci/ez-demo-live-topbar-doc-20261228-merged-r4")
    check(os.environ["GITHUB_ACTOR"]==os.environ["GITHUB_REPOSITORY_OWNER"] and os.environ["GITHUB_TRIGGERING_ACTOR"]==os.environ["GITHUB_ACTOR"])
    ev=json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    p=d["pins"]["topbar_doc"];check(ev["before"]==p["control"] and ev["after"]==p["trigger"] and ev["forced"] is False and ev["created"] is False and ev["deleted"] is False)
    check(os.environ["GITHUB_SHA"]==p["trigger"] and git("rev-parse","HEAD")==p["trigger"])
    check(git("show","-s","--format=%P","HEAD")==p["control"])
    marker="ci/ez-demo-live-topbar-doc-20261228-merged-r4.request"
    check(git("diff","--name-status","--no-renames",p["control"],p["trigger"])=="A\t"+marker)
    path=Path(os.environ["GITHUB_WORKSPACE"])/"control"/marker
    check(path.is_file() and not path.is_symlink() and path.read_bytes()==b"operation=one-shot-live-topbar-doc\n")
    check(os.environ["LANE"] in ("topbar","doc-chromium","doc-webkit"))
    pairs={"DIRECT_CANDIDATE":d["candidate_source"],"DIRECT_PREVIOUS":d["previous_source"],"DIRECT_PROOF":d["proof_ref"],"DIRECT_HISTORICAL":d["historical_ref"],"DIRECT_STAGE_ID":d["deployment"],"DIRECT_STAGE_INDEX_SHA1":d["index_sha1"],"DIRECT_STAGE_INDEX":d["index_sha256"]}
    with open(os.environ["GITHUB_ENV"],"a") as f:
        for k,v in pairs.items():f.write(k+"="+v+"\n")
    print("EZ_DIRECT_LIVE_ADMISSION lane="+os.environ["LANE"]+" exact_parent=1 no_deploy=1 production=0")
if __name__=="__main__":
    try:main()
    except Exception:print("EZ_DIRECT_LIVE_ADMISSION_REJECTED no_values=1");sys.exit(78)
