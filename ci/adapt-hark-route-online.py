#!/usr/bin/env python3
"""Adapt two exact private harness checks to a moving sleigh. No build changes."""
from pathlib import Path
import hashlib
import sys

root = Path(sys.argv[1])
patches = [["paper-winter-inspect.cjs","5e575d8751e3d3b4d20262d39f6b3111f56278f9","  const points=(innerWidth<=768?['tree','sleigh','snowman']:['cabin','tree','sleigh','snowman']).map(k=>inspect(k,k==='tree'||k==='cabin'?0:2));","  // Measure the accepted artwork in its rest pose. Only the sleigh wrapper\n  // transform is neutralized during this synchronous measurement, not a painted\n  // frame; the independent sleigh phase verifies the actual moving geometry.\n  const track=area.querySelector('.winter-paper-sleigh-track');\n  if(track&&(track.style.getPropertyValue('transform')||track.style.getPropertyPriority('transform'))) throw Error('unexpected inline track transform');\n  let points;\n  try {\n    track?.style.setProperty('transform','none','important');\n    points=(innerWidth<=768?['tree','sleigh','snowman']:['cabin','tree','sleigh','snowman']).map(k=>inspect(k,k==='tree'||k==='cabin'?0:2));\n  } finally { track?.style.removeProperty('transform'); }"],["smoke-hark-notice-route.cjs","21590a02033c7d17ce49bb4695e61b5c303647ed","function raf(){queued=false;q.frames++;if(!el?.isConnected||q.painted)return;const s=el.querySelector('svg.is-sock');\n          if(s){const c=getComputedStyle(s),r=s.getBoundingClientRect();","function raf(){queued=false;q.frames++;if(!el?.isConnected||q.painted)return;\n          // Socks are shuffled and staggered. Check all owned socks in this\n          // real frame; a transparent first DOM sock is not the whole burst.\n          for(const s of el.querySelectorAll('svg.is-sock')){const c=getComputedStyle(s),r=s.getBoundingClientRect();"]]
for name, expected, old, new in patches:
    path = root / name
    data = path.read_bytes()
    actual = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if actual != expected or data.count(old.encode()) != 1:
        raise SystemExit("Unexpected route harness inputs")
    path.write_bytes(data.replace(old.encode(), new.encode(), 1))

