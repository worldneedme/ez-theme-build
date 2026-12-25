#!/usr/bin/env bash
# Run only in an admitted Actions runner after exact SG before/after builds.
set -euo pipefail
umask 077
[[ ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted ]]
w=$GITHUB_WORKSPACE; t=$RUNNER_TEMP
src="$w/source"; cur="$w/current"; hist="$w/fixture"
[[ "$(git -C "$src" rev-parse HEAD)" == 2afa1e2e92ea78de552cabcb848e5b036c9f4680 ]]
[[ "$(git -C "$cur" rev-parse HEAD)" == 54f55ad9146dbf16a9d2552875ab79fd7452670a ]]
[[ "$(git -C "$hist" rev-parse HEAD)" == 87c74b3dcb92dfbcd281ad6d81f67236f0ec4256 ]]
for d in "$src" "$cur" "$hist"; do
 if git -C "$d" config --local --get core.sshCommand >/dev/null 2>&1 || git -C "$d" config --local --get-regexp '^http\..*\.extraheader$' >/dev/null 2>&1; then exit 1; fi
done
python3 - "$src" "$cur" "$t" <<'PY'
from pathlib import Path
import sys,hashlib,subprocess,shutil,re,os,collections
src,cur,t=map(Path,sys.argv[1:])
def tree(path):
 rows=subprocess.check_output(['git','-C',str(path),'ls-tree','-r','-z','HEAD']).split(b'\0')
 return {x.split(b'\t',1)[1].decode():x.split(b'\t',1)[0].decode() for x in rows if x}
a,b=tree(cur),tree(src)
paths={'src/assets/styles/components/_winter-snow.scss':'acaf36376ba3d920d5c66ec328fe4e562da11c9a','src/components/common/WinterCardSnow.vue':'bda72ea048b064ce2dcd4d2eb4dca06f23c0fc6f','src/views/dashboard/Dashboard.vue':'eba25b4cf1553d0ee0c4502839a8243804fe1394'}
assert {x for x in a.keys()|b.keys() if a.get(x)!=b.get(x)}==paths.keys()
for x,sha in paths.items():assert b[x]=='100644 blob '+sha
assert b['src/views/shop/Shop.vue']=='100644 blob f4343d0ae904de773f96124fe54a4cc62b7af9dd'
def manifest(path):
 assert path.is_dir() and not path.is_symlink()
 entries=list(path.rglob('*'))
 assert all(not x.is_symlink() and (x.is_file() or x.is_dir()) for x in entries)
 rows={x.relative_to(path).as_posix():hashlib.file_digest(x.open('rb'),'sha256').hexdigest() for x in entries if x.is_file()}
 lines=''.join(v+'  ./'+k+'\n' for k,v in sorted(rows.items()))
 return rows,hashlib.sha256(lines.encode()).hexdigest()
a,ma=manifest(cur/'dist');b,mb=manifest(src/'dist')
assert len(a)==len(b)==412
assert a['css/hark-ios-fade.css']==b['css/hark-ios-fade.css']=='1432c6eae592725a096ce351eb76adee86ed87fd477778463a16384c9fb3e42c'
assert a['index.html']=='000ff4c7c70220e87338210c6c6c58e37086a8f02fe7afe1300ee7d2248f0231' and a['index.html']!=b['index.html']
pat=re.compile(r'(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)')
def logical(k):
 m=pat.fullmatch(k);return ('compiled',m.group(1),m.group(2)) if m else ('stable',k)
assert collections.Counter(map(logical,a))==collections.Counter(map(logical,b))
assert all(b[k]==v for k,v in a.items() if logical(k)[0]=='stable' and k!='index.html')
# Each parallel gate imports the exact runner-built folders and recomputes manifests.
# The merge verdict must compare these receipts to the seal job manifest.
for name,path in [('shop-period-before',cur),('shop-period-after',src)]:
 dest=t/name
 assert not dest.exists() and not dest.is_symlink()
 shutil.copytree(path/'dist',dest)
 assert manifest(dest)==manifest(path/'dist')
print('HARK_SG_PRODUCT_BYTES baseline='+ma+' baseline_index='+a['index.html']+' candidate='+mb+' candidate_index='+b['index.html']+' files=412 source_diff=3')
with open(os.environ['GITHUB_OUTPUT'],'a') as f:
 f.write('manifest='+mb+'\nindex='+b['index.html']+'\nbaseline_manifest='+ma+'\nbaseline_index='+a['index.html']+'\n')
PY
f="$hist/harness/notice-fixture.readonly"
[[ -f "$f" && ! -L "$f" && ! -e "$t/notice-deploy-workflow.yml" ]]
printf '%s  %s\n' 1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3 "$f"|sha256sum --strict --status -c
install -m 0600 -T "$f" "$t/notice-deploy-workflow.yml"
if [[ ${1:-paired} == classic ]]; then
 [[ "$(git -C "$w/proof" rev-parse HEAD)" == c3f7cdf13e6921867ebf55c4c3610bd3af82c997 ]]
 [[ ! -e "$w/.ez-parity-private" ]]
 cp -a -- "$w/proof" "$w/.ez-parity-private"
 bash "$w/ci/hark-verify-parity-bundle.sh"
 p="$t/ez-micro-v2-parity"
 mv -- "$p/dist" "$p/sealed-local-reference"
 cp -a -- "$t/shop-period-after" "$p/dist"
 cp -a -- "$t/shop-period-before" "$p/baseline-dist"
 (cd "$p/dist"; find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum) | sha256sum | cut -d' ' -f1 >"$p/candidate-manifest.sha"
elif [[ ${1:-paired} != paired ]]; then exit 78; fi
