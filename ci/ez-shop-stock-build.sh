#!/usr/bin/env bash
set -euo pipefail
umask 077
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; a="$w/.ez-period-source"; b="$w/.ez-period-candidate"; h="$w/.ez-period-historic"
[[ "$(git -C "$a" rev-parse HEAD)" == "$STOCK_BEFORE" && "$(git -C "$b" rev-parse HEAD)" == "$STOCK_AFTER" && "$(git -C "$h" rev-parse HEAD)" == "$STOCK_HISTORICAL" ]]
[[ "$(git -C "$b" show -s --format=%P HEAD)" == "$STOCK_BEFORE" ]]
for x in "$a" "$b" "$h"; do
 [[ -z "$(git -C "$x" status --porcelain)" ]]
 if git -C "$x" config --local --get core.sshCommand >/dev/null 2>&1 || git -C "$x" config --local --get-regexp '^http\..*\.extraheader$' >/dev/null 2>&1; then exit 78; fi
done
file=src/views/shop/Shop.vue
[[ "$(git -C "$a" hash-object "$file")" == "$STOCK_BEFORE_BLOB" && "$(git -C "$b" hash-object "$file")" == "$STOCK_AFTER_BLOB" ]]
[[ "$(git -C "$b" diff --name-status --no-renames HEAD^ HEAD)" == $'M\t'"$file" ]]
python3 - "$a/$file" "$b/$file" <<'PY'
from pathlib import Path
import sys
a,b=(Path(x).read_bytes() for x in sys.argv[1:])
start=a.index(b'<style');assert a[:start]==b[:b.index(b'<style')]
import difflib
rows=list(difflib.ndiff(a.decode().splitlines(),b.decode().splitlines()))
added=[x for x in rows if x.startswith('+ ')]
assert len(added)==2 and not any(x.startswith('- ') for x in rows)
PY
f="$h/harness/notice-fixture.readonly";[[ -f "$f" && ! -L "$f" ]]
printf '%s  %s\n' 1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3 "$f"|sha256sum --strict --status -c
install -m 600 -T "$f" "$t/notice-deploy-workflow.yml"
[[ "$(node --version)" == v20.20.2 && "$(npm --version)" == 10.8.2 ]]
for side in before after; do
 if [[ "$side" == before ]]; then cd "$a";else cd "$b";fi
 env -i HOME="$HOME" PATH="$PATH" CI=true TZ=UTC LANG=C.UTF-8 timeout 480 npm ci --ignore-scripts --no-audit --no-fund >"$t/stock-$side-npm-private.log" 2>&1
 env -i HOME="$HOME" PATH="$PATH" CI=true TZ=UTC LANG=C.UTF-8 timeout 420 npm run build -- --outDir "$t/shop-period-$side" >"$t/stock-$side-build-private.log" 2>&1
done
python3 - "$t/shop-period-before" "$t/shop-period-after" <<'PY'
from pathlib import Path
from collections import Counter
import hashlib,re,sys
def files(root):
 root=Path(root);assert root.is_dir() and not root.is_symlink()
 e=list(root.rglob('*'));assert not any(x.is_symlink() or not(x.is_dir() or x.is_file()) for x in e)
 return {x.relative_to(root).as_posix():hashlib.file_digest(x.open('rb'),'sha256').hexdigest() for x in e if x.is_file()}
a,b=map(files,sys.argv[1:])
def identity(k):
 m=re.fullmatch(r'(static/(?:js|css)/.+)\.[A-Za-z0-9_-]{8}\.(js|css)',k)
 return ('compiled',m[1],m[2]) if m else ('stable',k)
assert len(a)==len(b)==412 and Counter(map(identity,a))==Counter(map(identity,b))
assert all(a[k]==b[k] for k in a if identity(k)[0]=='stable' and k!='index.html')
assert any(k.startswith('static/js/Shop.') for k in a) and any(k.startswith('static/js/Shop.') for k in b)
assert a['index.html']!=b['index.html'] or set(a)!=set(b)
print('EZ_SHOP_STOCK_BUILD exact_source_one_rule=1 files=412 stable_assets=1 production=0')
PY
cd "$w"
python3 - "$w/v2-control/ci/hark-shop-period-grid-run.cjs" "$w/ci/ez-shop-stock-native-suffix.cjs" "$t/shop-stock-native.cjs" <<'PY'
from pathlib import Path
import sys
src,extra,out=map(Path,sys.argv[1:]);s=src.read_text()
assert s.count("const OUT=path.join(runner,'hark-shop-period-evidence');")==1
prefix=s.split("const OUT=path.join(runner,'hark-shop-period-evidence');")[0]
lines=prefix.splitlines(keepends=True);i=[i for i,x in enumerate(lines) if "data=[{...data,id:7,name:'Air（演示数据）'" in x];assert len(i)==1
n=i[0];assert lines[n].rstrip().endswith('];')
line=lines[n].strip();assert line.startswith('data=[')
array=line[len('data='):-1]
assert lines[n-1].strip()=="if (process.env.HARK_UI_ONLY==='1' && endpoint==='/user/plan/fetch' && new URL(req.frame().url()).hash.split('?')[0]==='#/shop')"
lines[n-1]="    if (process.env.HARK_UI_ONLY==='1' && endpoint==='/user/plan/fetch') {\n"
lines[n]="      const stockPlans="+array+"; stockPlans[1].capacity_limit=null; stockPlans.push({...stockPlans[0],id:9,name:'Pro（演示数据）',capacity_limit:1},{...stockPlans[0],id:10,name:'Max（演示数据）',capacity_limit:0});\n"+"      const hash=new URL(req.frame().url()).hash, routePath=hash.split('?')[0], q=new URLSearchParams(hash.split('?')[1]||'');\n"+"      if(routePath==='#/shop') data=stockPlans;\n"+"      if(routePath==='#/order-confirm'&&['7','8','9','10'].includes(q.get('id'))){let reqId=u.searchParams.get('id');if(u.pathname.includes('/ez/ez/')){let token=Buffer.from(decodeURIComponent(u.pathname.split('/ez/ez/')[1]),'base64').toString('utf8');let d=crypto.createDecipheriv('aes-128-cbc',key,Buffer.from(req.headers()['x-iv']||'','utf8'));let pathStr=d.update(Buffer.from(token,'base64'),undefined,'utf8')+d.final('utf8');reqId=new URL(pathStr,'http://fixture').searchParams.get('id')||reqId;}if(reqId!==q.get('id')){errors.push('fixture order plan id mismatch');return route.abort();}data=stockPlans.find(plan=>String(plan.id)===reqId);if(!data){errors.push('fixture order plan absent');return route.abort();}}\n    }\n"
assert not out.exists();out.write_text(''.join(lines)+extra.read_text())
PY
