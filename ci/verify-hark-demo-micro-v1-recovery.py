import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import tarfile

pins = {
    "SHA256SUMS": "c63fc995e56bd872fbe09330093a8dc75ddfb41fea5e1dedb4d4baab121c9bce",
    "ez-theme-dist.tar.gz": "3e55bf66834cfebe315353ed4b758e64e0048b7486a3a0dee95ce9e289a81e55",
    "dist/index.html": "59fb90aac992345534256c4521a04f610a6c4b6b3a06c2be5f017e7f088ee2c1",
    "dist/SMOKE_RESULT.txt": "43069cf382df98854d633df7fb08e97023b54a3767b4d0953d159a8e84fa21f7",
}
def verify_tree():
    for path, digest in pins.items():
        with Path(path).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == digest, f"Original byte pin differs: {path}"
    assert Path("dist/SOURCE_COMMIT").read_text().strip() == "062d741bb4ef1127dfc75df01e55941fd84ea440", "source pin"
    assert Path("dist/BUILD_RUN_ID").read_text().strip() == "50491591928", "build id"
    entries={}
    with tarfile.open("ez-theme-dist.tar.gz", "r:gz") as archive:
        for member in archive:
            posix=PurePosixPath(member.name)
            assert not posix.is_absolute() and ".." not in posix.parts, "unsafe archive path"
            if member.isdir():
                continue
            assert member.isfile() and posix.parts and posix not in entries, "unsafe or duplicate archive entry"
            with archive.extractfile(member) as r:
                entries[posix]=hashlib.file_digest(r, "sha256").hexdigest()
    files=set()
    root=Path("dist")
    for p in root.rglob("*"):
        assert not p.is_symlink() and (p.is_dir() or p.is_file()), "unsafe checked out entry"
        if p.is_file():
            rel=PurePosixPath(p.relative_to(root).as_posix())
            assert rel in entries, "extra checked out entry"
            with p.open("rb") as r:
                assert hashlib.file_digest(r, "sha256").hexdigest()==entries[rel], "archive/tree file differs"
            files.add(rel)
    assert files and files==set(entries), "archive/tree scope differs"
    print(f"HARK_MICRO_RECOVERY_TREE_OK files={len(files)}")

def verify_receipts(run, wrapper):
    assert all(run.get(k)==v for k,v in {
        "id": 50491591928, "run_attempt": 1, "event": "push", "status": "completed", "conclusion": "failure",
        "head_branch": "ci/hark-demo-micro-v1-20261219",
        "head_sha": "4154bc364e473eefcdc15cc71dd1ca4d6a703e68",
        "path": ".github/workflows/build-hark-demo-micro-v1.yml",
    }.items()), "original run receipt differs"
    assert run["repository"]["full_name"]=="worldneedme/ez-theme-build", "original repository differs"
    assert wrapper["total_count"]==2, "unexpected historical job count"
    jobs={j["id"]:j for j in wrapper["jobs"]}
    assert set(jobs)=={155795193702,155803061188}, "unexpected historical job IDs"
    build,deploy=jobs[155795193702],jobs[155803061188]
    assert build["conclusion"]=="success" and deploy["conclusion"]=="failure", "unexpected historical conclusion"
    stages={s["name"]:s["conclusion"] for s in build["steps"]}
    for name in ("Run 3-round dist HTTP & bundle smoke tests", "Verify both original announcements and dates under old overlap and press", "Verify DEMO standalone landing and native calendar route boundaries", "Verify private desktop/mobile micro action contract", "Publish privately to EZ-Theme-Private distribution branch"):
        assert stages.get(name)=="success",f"historical gate not green: {name}"
    failed=[s for s in deploy["steps"] if s["conclusion"]=="failure"]
    assert len(failed)==1 and failed[0]["number"]==12 and failed[0]["name"]=="Stage immutable Hark candidate and verify its exact files before switching the fixed alias", "unexpected historical failure"
    assert all(s["conclusion"]=="skipped" for s in deploy["steps"] if 13<=s["number"]<=19), "unexpected historical live step"
    print("HARK_MICRO_RECOVERY_RECEIPTS_OK original_run=50491591928 attempt=1")
if __name__=="__main__":
    if sys.argv[1:] == ["tree"]:
        verify_tree()
    elif len(sys.argv)==4 and sys.argv[1]=="receipts":
        verify_receipts(*[json.loads(Path(p).read_text()) for p in sys.argv[2:]])
    else:
        sys.exit("mode required")
