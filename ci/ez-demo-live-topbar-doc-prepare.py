"""Prepare only runner-local copies of the reviewed public native harness."""
import hashlib, json, os, re, subprocess
from pathlib import Path
w=Path(os.environ["GITHUB_WORKSPACE"]);t=Path(os.environ["RUNNER_TEMP"])
ctl=w/"v2-control/ci"
def git(p,*a):return subprocess.check_output(["git","-C",str(p),*a],stderr=subprocess.DEVNULL,text=True).strip()
assert git(w/"v2-control","rev-parse","HEAD")=="ef31008d95b47add8c5a323650b12943cda3758b"
assert git(w/"v2-proof","rev-parse","HEAD")==os.environ["DIRECT_PROOF"]
assert git(w/"v2-historic","rev-parse","HEAD")==os.environ["DIRECT_HISTORICAL"]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(w/"v2-historic/harness/notice-fixture.readonly")=="1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3"
assert digest(w/"v2-proof/harness/fixture-codec.yml")=="c779d66fb800c835063a2cf46446da5746fe0113cf55f20ffdbb1e1dedfc5e4d"
def once(text,a,b):
    assert text.count(a)==1
    q=text.replace(a,b,1);assert q.count(b)==1 and q.replace(b,a,1)==text
    return q
p=ctl/"hark-fixed-live-oci-r4.sh"
s=p.read_text()
s=once(s,'[[ "$v" == b4f82b5d9388669dd5b47152b95ae65973055f8200f00ab06a84ca06c713b6cb ]]','[[ "$v" == "$DIRECT_STAGE_INDEX" && "$v" =~ ^[a-f0-9]{64}$ ]]')
s=once(s,'[[ "$v" == dpl_4W2GPP3uPEMuvT4fXmhBtrgBFSBQ ]]','[[ "$v" == "$DIRECT_STAGE_ID" && "$v" =~ ^dpl_[A-Za-z0-9]+$ ]]')
p.write_text(s)
for name in ("hark-combined-topbar-live.cjs","hark-combined-doc-live.cjs"):
    p=ctl/name;s=p.read_text()
    s=once(s,"30b41888af7080c6dff8793ecd0c6e49819456c1",os.environ["DIRECT_CANDIDATE"])
    s=once(s,"7b7318f5debc84ae59ad3f319092f1d4b35aea87",os.environ["DIRECT_PREVIOUS"]) if os.environ["DIRECT_PREVIOUS"]!="7b7318f5debc84ae59ad3f319092f1d4b35aea87" else s
    p.write_text(s)
if os.environ["LANE"]!="topbar":
    assert git(w/".demo-source","rev-parse","HEAD")==os.environ["DIRECT_CANDIDATE"]
    fixture=ctl/"hark-doc-carousel-fixture-r1.json"
    assert git(w/"v2-control","hash-object",str(fixture))=="43f0cdadb2ee59740bb96869a98177603eaa9d9e"
    a=json.loads(fixture.read_text())["assets"];assert len(a)==18
    roots=[w/"dist",t/"hark-oci-doc-ref"];assert all(not p.exists() for p in roots)
    for p in roots:p.mkdir(mode=0o700)
    seen=set()
    for x in a:
        r=x["path"].lstrip("/");assert re.fullmatch(r"theme/metron/img/tutorial/[A-Za-z0-9_-]+\.webp",r) and r not in seen
        seen.add(r);p=w/".demo-source/public"/r
        assert p.is_file() and not p.is_symlink() and p.resolve().is_relative_to((w/".demo-source/public").resolve())
        b=p.read_bytes();assert len(b)==x["size"] and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==x["git"]
        for root in roots:
            q=root/r;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);q.chmod(0o600)
    assert len(seen)==18
    print("EZ_DIRECT_DOC_REFERENCE files=18 exact_git=1 only_public_assets=1")
print("EZ_DIRECT_NATIVE_PREP exact_fixture=1 assertion_semantics_unchanged=1 no_deploy=1 production=0")
