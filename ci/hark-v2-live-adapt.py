from pathlib import Path
import hashlib, shutil, sys

src, dst = map(Path, sys.argv[1:])
expected = {
    'smoke-hark-notice-route.cjs': 'e37de316ecd61e5a107b856b849729815df2d51c4c8900cf63581259655771be',
    'smoke-hark-winter-composition.cjs': '4d3cac5712c4de6d99cce3a5c0ac0ef77fc6a62aded2802d05122f804bc07c98',
}
assert src.is_dir() and all(not x.is_symlink() for x in src.rglob('*'))
assert not dst.exists()
shutil.copytree(src, dst)
old = b"assert(!online&&!baseline, 'parity offline exact candidate only');"
new = b"assert(online&&!baseline&&baseUrlForProof(), 'release requires exact fixed-host online fixture');"
for f, digest in expected.items():
    raw=(src/f).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==digest and raw.count(old)==1
    expr=new.replace(b'baseUrlForProof()', b'base===demourl' if 'notice-route' in f else b'site.base===demourl')
    changed=raw.replace(old,expr)
    assert len(raw.splitlines())==len(changed.splitlines()) and changed.count(expr)==1
    assert changed.replace(expr,old)==raw
    (dst/f).write_bytes(changed)
print('HARK_LIVE_ADAPTER files=2 bootstrap_lines=2 functional_assertions_unchanged=1')

