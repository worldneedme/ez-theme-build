"""Copy deterministic representative ORIGINAL evidence, plus full native receipt."""
import hashlib,json,os,re,shutil,struct,sys
from pathlib import Path
w=Path(os.environ["GITHUB_WORKSPACE"]);t=Path(os.environ["RUNNER_TEMP"])
lane=os.environ["LANE"]
name="hark-topbar-live-evidence" if lane=="topbar" else "hark-doc-carousel-live-"+lane.removeprefix("doc-")
src=t/name;dst=w/"evidence-private/evidence";assert src.is_dir() and not src.is_symlink() and not dst.exists()
allfiles=list(src.iterdir());assert 1<len(allfiles)<=240 and all(p.is_file() and not p.is_symlink() for p in allfiles)
receipt=src/"receipt.json";q=json.loads(receipt.read_text());assert type(q)is dict
assert q["source"]==os.environ["DIRECT_PREVIOUS"] and q["candidate"]==os.environ["DIRECT_CANDIDATE"] and q["liveIndex"]==os.environ["DIRECT_STAGE_INDEX"] and q["host"]=="https://ez1105-hark-demo.vercel.app" and q["physicalIPhone"] is False and q["production"] is False
png=sorted(p for p in allfiles if p.suffix==".png")
assert len(png)+1==len(allfiles)==q["screenshots"]+1
if lane=="topbar":
    selected=[p for p in png if re.fullmatch(r"(chromium|webkit)-(1440x900-normal|390x1000-normal|390x1000-ios47)-(light|dark)-(top|scrolled)-live(?:-top)?\.png",p.name)]
    assert len(png)==80 and len(selected)==48 and len(q["rows"])==40
else:
    assert q["actualWebP"]==18 and len(q["rows"])==4
    assert lane in ("doc-chromium","doc-webkit")
    selected=[]
    for theme in ("light","dark"):
        options=[p for p in png if re.fullmatch(r"(chromium|webkit)-390x1000-"+theme+r"-[A-Za-z0-9_-]+-after-slide[0-9]+\.png",p.name)]
        assert options
        selected.extend(options[:3]+options[-3:])
    selected=sorted(set(selected))
assert 1<=len(selected)<=48
dst.mkdir(mode=0o700);rows=[]
for p in sorted([receipt,*selected],key=lambda x:x.name):
    assert re.fullmatch(r"[A-Za-z0-9_.-]{1,120}",p.name)
    data=p.read_bytes();assert 0<len(data)<=8388608
    if p.suffix==".png":
        assert data[:8]==b"\x89PNG\r\n\x1a\n" and len(data)>=24
        width,height=struct.unpack(">II",data[16:24]);assert 1<=width<=4096 and 1<=height<=4096
    elif p.name=="receipt.json":assert p==receipt
    else:raise ValueError()
    out=dst/p.name;out.write_bytes(data);out.chmod(0o600)
    rows.append(dict(path=p.name,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data)))
assert sum(r["bytes"] for r in rows)<=100*1024*1024
manifest=dict(run=int(os.environ["GITHUB_RUN_ID"]),attempt=1,lane=lane,source=os.environ["DIRECT_CANDIDATE"],deployment=os.environ["DIRECT_STAGE_ID"],index=os.environ["DIRECT_STAGE_INDEX"],full_png_count=len(png),selected_png_count=len(selected),sampling="deterministic original PNG subset after unchanged gate",physical_iphone=False,production=False,files=rows)
p=dst/"manifest.json";p.write_text(json.dumps(manifest,sort_keys=True,separators=(",",":"))+"\n");p.chmod(0o600)
print("EZ_DIRECT_PRIVATE_EVIDENCE_PREP lane="+lane+" selected_png="+str(len(selected))+" full_png="+str(len(png)))
