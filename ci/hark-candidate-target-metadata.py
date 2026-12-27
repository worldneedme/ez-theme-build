import hashlib,json,os,pathlib,re,subprocess
assert os.environ["EXPECTED_SOURCE_COMMIT"]=="de8a5faba80e11a6c713b44f7e5b1cfab2129603" and os.environ["EXPECTED_DIST_COMMIT"]=="332022b3858d8c9b37f6ff85443a95e5d227ca7a" and os.environ["EXPECTED_DIST_WIRE_SHA"]=="b92d63cbb93eac700b6615e9ca9a7ae6cb482155502e46fa39712386ced77f05"
dist_dir = pathlib.Path("dist").resolve()

skip_root = {"BUILD_RUN_ID", "SOURCE_COMMIT", "SMOKE_RESULT.txt", "theme/Wxqq123/password.php", "Wxqq123/pass.php"}
skip_exts = (".zip", ".rar", ".7z", ".tar.gz")

entries = []
css_target = None
js_target = None
lucky_css_target = None
for p in sorted(dist_dir.rglob("*")):
    if not p.is_file():
        continue
    rel = p.relative_to(dist_dir).as_posix()
    bn = p.name
    if bn.lower() == ".env" or bn.lower().startswith(".env."):
        raise RuntimeError(f"Forbidden env file in dist: {rel}")
    if bn.lower().endswith(".php") and rel not in ("theme/Wxqq123/password.php", "Wxqq123/pass.php"):
        raise RuntimeError(f"Forbidden PHP file in dist: {rel}")
    if rel in skip_root:
        continue
    if any(rel.lower().endswith(ext) for ext in skip_exts):
        continue
    data = p.read_bytes()
    sha1 = hashlib.sha1(data).hexdigest()
    entries.append((rel, data, sha1, len(data)))
    if rel.endswith(".css"):
        txt = data.decode("utf-8", errors="replace")
        if ".wx-twin-loader" in txt and css_target is None:
            css_target = rel
        if pathlib.PurePosixPath(rel).name.startswith("LuckyDraw."):
            lucky_css_target = rel
    elif rel.endswith(".js"):
        txt = data.decode("utf-8", errors="replace")
        if "M 83.80 171.20" in txt and "M 176.20 171.20" in txt and js_target is None:
            js_target = rel

assert css_target, "Could not find Twin-V CSS in dist/"
assert js_target, "Could not find Twin-V JS in dist/"
assert lucky_css_target, "Could not find LuckyDraw CSS in dist/"

index_html = (dist_dir / "index.html").read_text(encoding="utf-8", errors="replace")
index_refs = sorted(set(re.findall(r'\./static/[^"\'\s>]+', index_html)))
source_commit = (dist_dir / "SOURCE_COMMIT").read_text(encoding="utf-8", errors="replace").strip()

dist_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
assert re.fullmatch(r"[0-9a-f]{40}", source_commit) and source_commit == os.environ["EXPECTED_SOURCE_COMMIT"], "Private dist source mismatch"
assert re.fullmatch(r"[0-9a-f]{40}", dist_commit) and dist_commit == os.environ["EXPECTED_DIST_COMMIT"], "Private dist SHA mismatch"
manifest_sha = hashlib.sha256(json.dumps([
    [rel, hashlib.sha256(data).hexdigest(), sz] for rel, data, _, sz in entries
], ensure_ascii=True, separators=(",", ":")).encode("ascii")).hexdigest()
expected_wire = os.environ["EXPECTED_DIST_WIRE_SHA"].strip()
assert re.fullmatch(r"[0-9a-f]{64}", expected_wire)
assert len(entries)==409 and manifest_sha==expected_wire, "Fixed host upload scope or bytes changed" 
assert hashlib.sha256(index_html.encode('utf-8')).hexdigest()=='a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47'
p=pathlib.Path('/tmp/demo_targets.json');assert not p.exists() and not p.is_symlink()
p.write_text(json.dumps({'deploy_id':'dpl_4C4B6MqFG5nG5nJ6y9cbY4DdJR2j','source_commit':source_commit,'css_target':css_target,'lucky_css_target':lucky_css_target,'js_target':js_target,'index_refs':index_refs,'expected_index_sha':hashlib.sha256(index_html.encode('utf-8')).hexdigest()}));p.chmod(0o600)
print('HARK_CANDIDATE_TARGET_METADATA source_exact=1 wire409=1 index_exact=1 alias_write=0')
