#!/usr/bin/env bash
set -euo pipefail
umask 077
fail(){ printf 'HARK_NOTICE_BUILD result=fail stage=%s\n' "$1"; exit 1; }
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; src="$w/.ez-period-source"; historic="$w/.ez-period-historic"
[[ "$(git -C "$src" rev-parse HEAD)" == 304eed04dfa6ab646cf27b639011cab85539c996 ]] || fail source
[[ "$(git -C "$historic" rev-parse HEAD)" == 87c74b3dcb92dfbcd281ad6d81f67236f0ec4256 ]] || fail historic
for x in "$src" "$historic"; do
 [[ -z "$(git -C "$x" status --porcelain)" ]] || fail dirty_source
 if git -C "$x" config --local --get core.sshCommand >/dev/null 2>&1 ||
    git -C "$x" config --local --get-regexp '^http\..*\.extraheader$' >/dev/null 2>&1; then fail auth_persistence; fi
done
f="$historic/harness/notice-fixture.readonly"
[[ -f "$f" && ! -L "$f" ]] || fail fixture
printf '%s  %s\n' 1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3 "$f"|sha256sum --strict --status -c || fail fixture_hash
install -m 600 -T "$f" "$t/notice-deploy-workflow.yml"
[[ "$(node --version)" = v20.20.2 && "$(npm --version)" = 10.8.2 ]] || fail toolchain
cd "$src"
file=src/views/dashboard/Dashboard.vue
test "$(git hash-object "$file")" = b9c80dfb244cc0afafa88286845efd948e6c4115 || fail exact_before_blob
timeout 480 npm ci --ignore-scripts --no-audit --no-fund >"$t/period-npm-private.log" 2>&1 || fail npm
timeout 420 npm run build -- --outDir "$t/shop-period-before" >"$t/period-before-private.log" 2>&1 || fail before
python3 - "$file" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1]);old=p.read_bytes()
helper=b'''    const harkBlendOpaque = (top, bottom) => ({
      r: top.r * top.a + bottom.r * (1 - top.a),
      g: top.g * top.a + bottom.g * (1 - top.a),
      b: top.b * top.a + bottom.b * (1 - top.a),
      a: 1
    });
    const harkRelativeLuminance = ({ r, g, b }) => {
      const linear = v => {
        const c = v / 255;
        return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
      };
      return 0.2126 * linear(r) + 0.7152 * linear(g) + 0.0722 * linear(b);
    };
    const harkSolidNoticeBackground = (el, modal) => {
      const layers = [];
      for (let cur = el; cur && modal.contains(cur); cur = cur.parentElement) {
        const cs = getComputedStyle(cur);
        // Unknown image/gradient pixels are not a safe basis for changing authored ink.
        if (cs.backgroundImage !== 'none') return null;
        const bg = harkParseColor(cs.backgroundColor);
        if (!bg || ![bg.r, bg.g, bg.b, bg.a].every(Number.isFinite)) return null;
        if (bg.a > 0) layers.push(bg);
        if (bg.a >= 1 || cur === modal) break;
      }
      // A black backdrop is the conservative lower bound behind the translucent white sheet.
      return layers.reverse().reduce((bottom, top) => harkBlendOpaque(top, bottom), { r: 0, g: 0, b: 0, a: 1 });
    };
    const adaptLightNoticeInk = root => {
      const modal = root.closest('.notice-modal');
      if (!modal) return;
      const plan = [];
      root.querySelectorAll('*').forEach(el => {
        if (el.closest('svg, img, canvas, video, picture, button, input, textarea, select, [contenteditable]')) return;
        if (![...el.childNodes].some(node => node.nodeType === 3 && node.textContent.trim())) return;
        const fg = harkParseColor(getComputedStyle(el).color);
        if (!fg || ![fg.r, fg.g, fg.b, fg.a, fg.l, fg.sat].every(Number.isFinite) || fg.l < 0.8 || fg.sat > 0.2) return;
        const bg = harkSolidNoticeBackground(el, modal);
        if (!bg) return;
        const bgL = harkRelativeLuminance(bg);
        const fgL = harkRelativeLuminance(harkBlendOpaque(fg, bg));
        const contrast = (Math.max(bgL, fgL) + 0.05) / (Math.min(bgL, fgL) + 0.05);
        if (bgL >= 0.65 && contrast < 4.5) plan.push(el);
      });
      plan.forEach(el => {
        el.setAttribute('data-hark-orig', el.getAttribute('style') || '');
        el.style.setProperty('color', '#1f2937', 'important');
      });
    };
'''
marker=b'    const adaptNoticeTheme = () => {\n'
before=b"        if (!document.documentElement.classList.contains('dark-theme')) return;\n"
after=b"""        if (!document.documentElement.classList.contains('dark-theme')) {
          adaptLightNoticeInk(root);
          return;
        }
"""
assert old.count(marker)==old.count(before)==1
new=old.replace(marker,helper+marker,1).replace(before,after,1)
assert len(new)==188264 and len(new.splitlines())==len(old.splitlines())+51
p.write_bytes(new)
PY
test "$(git hash-object "$file")" = 152175611f882070b1bd86510bddf4e1ba96fefd || fail exact_after_blob
[[ "$(git diff --name-only)" == "$file" ]] || fail diff_paths
[[ "$(git diff --numstat -- "$file" | cut -f1,2)" == $'52\t1' ]] || fail diff_lines
git diff --check || fail whitespace
timeout 420 npm run build -- --outDir "$t/shop-period-after" >"$t/period-after-private.log" 2>&1 || fail after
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
assert any(k.startswith('static/js/Dashboard.') for k in a) and any(k.startswith('static/js/Dashboard.') for k in b)
assert a['index.html']!=b['index.html'] or set(a)!=set(b)
print('HARK_NOTICE_BUILD result=pass both=412 source_diff_paths=1 source_diff_added=52 source_diff_deleted=1 light_ink_only=1 stable_assets_match=1 production=0')
PY
