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
test "$(git hash-object "$file")" = 152175611f882070b1bd86510bddf4e1ba96fefd || fail exact_r1_blob
python3 - "$file" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1]);old=p.read_bytes();data=old
replacements=[
(b'''    const adaptLightNoticeInk = root => {''',b'''    const harkLightInkOwned = new WeakSet();
    const adaptLightNoticeInk = root => {'''),
(b'''        el.style.setProperty('color', '#1f2937', 'important');''',b'''        el.style.setProperty('color', '#1f2937', 'important');
        harkLightInkOwned.add(el);'''),
(b'''    const adaptNoticeTheme = () => {
      nextTick(() => setTimeout(() => {
        const root = document.querySelector('.notice-modal .notice-content');
        if (!root) return;
        root.querySelectorAll('[data-hark-orig]').forEach(el => {
          const o = el.getAttribute('data-hark-orig');
          if (o) el.setAttribute('style', o); else el.removeAttribute('style');
          el.removeAttribute('data-hark-orig');
        });
        if (!document.documentElement.classList.contains('dark-theme')) {
          adaptLightNoticeInk(root);
          return;
        }
''',b'''    let harkNoticeThemeGeneration = 0;
    let harkNoticeThemeTimer = null;
    const cancelNoticeTheme = () => {
      harkNoticeThemeGeneration++;
      if (harkNoticeThemeTimer !== null) clearTimeout(harkNoticeThemeTimer);
      harkNoticeThemeTimer = null;
    };
    const adaptNoticeTheme = () => {
      cancelNoticeTheme();
      const generation = harkNoticeThemeGeneration;
      nextTick(() => {
        if (generation !== harkNoticeThemeGeneration || !showNoticeDetails.value) return;
        let retries = 0;
        const apply = () => {
          harkNoticeThemeTimer = null;
          if (generation !== harkNoticeThemeGeneration || !showNoticeDetails.value) return;
          const root = document.querySelector('dialog.notice-modal-layer[open] .notice-content');
          if (!root) {
            if (retries++ < 4) harkNoticeThemeTimer = setTimeout(apply, 16);
            return;
          }
          const dark = document.documentElement.classList.contains('dark-theme');
          root.querySelectorAll('[data-hark-orig]').forEach(el => {
            // Reopening the same light article must not restore unreadable white ink.
            // A real theme change restores our original authored styles before adapting.
            if (!dark && harkLightInkOwned.has(el)) return;
            const o = el.getAttribute('data-hark-orig');
            if (o) el.setAttribute('style', o); else el.removeAttribute('style');
            el.removeAttribute('data-hark-orig');
            harkLightInkOwned.delete(el);
          });
          if (!dark) {
            adaptLightNoticeInk(root);
            return;
          }
'''),
(b'''      }, 30));
    };
    watch([showNoticeDetails, currentNoticeIndex, processedNoticeContent], ([open]) => { if (open) adaptNoticeTheme(); });''',b'''        };
        harkNoticeThemeTimer = setTimeout(apply, 30);
      });
    };
    watch([showNoticeDetails, currentNoticeIndex, processedNoticeContent], ([open]) => {
      if (open) adaptNoticeTheme(); else cancelNoticeTheme();
    });'''),
(b'''    onBeforeUnmount(() => { if (harkThemeObserver) harkThemeObserver.disconnect(); });''',b'''    onBeforeUnmount(() => { cancelNoticeTheme(); if (harkThemeObserver) harkThemeObserver.disconnect(); });'''),
]
for a,b in replacements:
 assert data.count(a)==1
 data=data.replace(a,b,1)
assert len(data)==189518 and len(data.splitlines())==len(old.splitlines())+28
p.write_bytes(data)
PY
test "$(git hash-object "$file")" = 44e34711927b950a3f06712bb9009900644f8e5d || fail exact_r2_blob
python3 - "$file" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1]);old=p.read_bytes();data=old
replacements=[
(b'''    const harkLightInkOwned = new WeakSet();''',b'''    const harkLightInkOwned = new WeakSet();
    const harkNoticeOriginalStyles = new WeakMap();
    const harkRememberNoticeStyle = el => {
      if (harkNoticeOriginalStyles.has(el)) return;
      const original = { style: el.getAttribute('style'), marker: el.getAttribute('data-hark-orig') };
      harkNoticeOriginalStyles.set(el, original);
      el.setAttribute('data-hark-orig', original.style || '');
    };
    const harkRestoreNoticeStyle = el => {
      const original = harkNoticeOriginalStyles.get(el);
      if (!original) return;
      if (original.style !== null) el.setAttribute('style', original.style); else el.removeAttribute('style');
      if (original.marker !== null) el.setAttribute('data-hark-orig', original.marker); else el.removeAttribute('data-hark-orig');
      harkNoticeOriginalStyles.delete(el);
      harkLightInkOwned.delete(el);
    };'''),
(b'''        if (el.closest('svg, img, canvas, video, picture, button, input, textarea, select, [contenteditable]')) return;''',b'''        // A computed color may briefly be the former frame's ink. Never re-own our write.
        if (harkLightInkOwned.has(el)) return;
        if (el.closest('svg, img, canvas, video, picture, button, input, textarea, select, [contenteditable]')) return;'''),
(b'''        el.setAttribute('data-hark-orig', el.getAttribute('style') || '');
        el.style.setProperty('color', '#1f2937', 'important');''',b'''        harkRememberNoticeStyle(el);
        el.style.setProperty('color', '#1f2937', 'important');'''),
(b'''          const dark = document.documentElement.classList.contains('dark-theme');
          root.querySelectorAll('[data-hark-orig]').forEach(el => {
            // Reopening the same light article must not restore unreadable white ink.
            // A real theme change restores our original authored styles before adapting.
            if (!dark && harkLightInkOwned.has(el)) return;
            const o = el.getAttribute('data-hark-orig');
            if (o) el.setAttribute('style', o); else el.removeAttribute('style');
            el.removeAttribute('data-hark-orig');
            harkLightInkOwned.delete(el);
          });
          if (!dark) {
            adaptLightNoticeInk(root);
            return;
          }
''',b'''          const dark = document.documentElement.classList.contains('dark-theme');
          // Restore, measure and commit as one local transaction. CSS color/
          // background transitions must not leak the previous theme into the contrast test.
          root.classList.add('hark-notice-ink-measuring');
          try {
            void root.offsetHeight;
            root.querySelectorAll('[data-hark-orig]').forEach(el => {
              if (!dark && harkLightInkOwned.has(el)) return;
              harkRestoreNoticeStyle(el);
            });
            void root.offsetHeight;
            if (!dark) {
              adaptLightNoticeInk(root);
              return;
            }
'''),
(b'''          el.setAttribute('data-hark-orig', el.getAttribute('style') || '');
          Object.entries(set).forEach(([k, v]) => el.style.setProperty(k, v, 'important'));
        });
        };''',b'''          harkRememberNoticeStyle(el);
          Object.entries(set).forEach(([k, v]) => el.style.setProperty(k, v, 'important'));
        });
          } finally {
            // Commit the final computed frame before restoring ordinary transitions.
            void root.offsetHeight;
            root.classList.remove('hark-notice-ink-measuring');
          }
        };'''),
(b'''  .notice-modal-content :deep(.notice-content) {
    font-size: 15px;''',b'''  .notice-modal-content :deep(.notice-content.hark-notice-ink-measuring),
  .notice-modal-content :deep(.notice-content.hark-notice-ink-measuring *) {
    transition: none !important;
  }
  .notice-modal-content :deep(.notice-content) {
    font-size: 15px;'''),
]
for a,b in replacements:
 assert data.count(a)==1
 data=data.replace(a,b,1)
assert len(data)==190782 and len(data.splitlines())==len(old.splitlines())+27
p.write_bytes(data)
PY
test "$(git hash-object "$file")" = eba25b4cf1553d0ee0c4502839a8243804fe1394 || fail exact_after_blob
[[ "$(git diff --name-only)" == "$file" ]] || fail diff_paths
read -r added removed changed < <(git diff --numstat -- "$file")
[[ "$added" =~ ^[0-9]+$ && "$removed" =~ ^[0-9]+$ && "$changed" == "$file" ]] || fail diff_lines
((added-removed==106)) || fail diff_net
printf 'HARK_NOTICE_R3_DIFF added=%s removed=%s net=106 paths=1\n' "$added" "$removed"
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
print('HARK_NOTICE_BUILD result=pass both=412 source_diff_paths=1 source_net_added=106 light_ink_only=1 lifecycle=1 immutable_authored=1 stable_assets_match=1 production=0')
PY
