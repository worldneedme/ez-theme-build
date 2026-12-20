from hashlib import sha256
from pathlib import Path
import sys

root, helper_path = map(Path, sys.argv[1:])
fixture = root / 'smoke-hark-winter-composition.cjs'
diagnostic = root / 'hark-winter-diagnostics.cjs'
authority = {
    fixture: 'a32d53b7e3e7cf1cef1e55c281adb6de3e98631a81a9204f846f542a447aaa0c',
    diagnostic: '917a73fa28005a2ba3650477b926823de06d21b54d0a63fa6d2d4366827c556f',
}
assert root.is_dir() and not root.is_symlink()
for f, digest in authority.items():
    assert f.is_file() and not f.is_symlink() and sha256(f.read_bytes()).hexdigest() == digest, f.name
helper = helper_path.read_bytes()
assert sha256(helper).hexdigest() == '16c96a66eb39b593c349ab59cb626740c151a02c90d3f19ebeb9978e8eee86e4'
out_helper = root / 'hark-winter-timed-capture.cjs'
assert not out_helper.exists() and not out_helper.is_symlink()

def unique_replace(data, old, new):
    assert data.count(old) == 1, old[:90]
    return data.replace(old, new, 1)

data = fixture.read_bytes()
require = b"const winterDiag=require('./hark-winter-diagnostics.cjs');\n"
data = unique_replace(data, require, require + b"const {armWinterFrameCapture}=require('./hark-winter-timed-capture.cjs');\n")
stamp = b"            state.total++;state.stamp=performance.now();\n"
data = unique_replace(data, stamp, stamp + b"            state.lastBurst=n;\n")
start = b"            await page.evaluate(({expected,ms})=>{\n"
stop = b"            if(capture.frame){\n"
assert data.count(start) == data.count(stop) == 1
a, b = data.index(start), data.index(stop)
assert 1400 <= b-a <= 3000
new_block = b"""            await page.evaluate(armWinterFrameCapture,{expected:seq+1,ms});
            await click(points.gap);
            // Do not start a second Playwright rAF poll in the sensitive window.
            // Observe the browser-owned promise (not a Node clock or synthetic input).
            const capture=await page.evaluate(()=>window.__winterPointerProof.capture.pending);
"""
data = data[:a] + new_block + data[b:]
diag = unique_replace(diagnostic.read_bytes(), b'previous_ms:x.previous,actual_ms:x.actual',
                      b'previous_ms:x.previousElapsed??x.previous,actual_ms:x.actual')
with out_helper.open('xb') as f:
    f.write(helper)
fixture.write_bytes(data)
diagnostic.write_bytes(diag)
print('HARK_LIVE_TIMING_ADAPTER required_input=online-exact sampler=browser_promise timing_gate=unchanged')
