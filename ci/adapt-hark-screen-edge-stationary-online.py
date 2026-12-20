import hashlib
from pathlib import Path
import sys

(root,) = map(Path, sys.argv[1:])
assert root.is_dir() and not root.is_symlink()

def guarded(name, pins, edits):
    path=root/name
    assert path.is_file() and not path.is_symlink()
    data=path.read_bytes()
    assert hashlib.sha256(data).hexdigest() in pins, name
    for old,new in edits:
        a,b=old.encode(),new.encode()
        assert data.count(a)==1,(name,old[:80])
        data=data.replace(a,b,1)
    path.write_bytes(data)
    print('HARK_SCREEN_EDGE_STATIC_PROBE ok fixture='+name)

# Keep exhaustive real protected control, drag, keyboard, snow classification,
# cooldown/reduced motion and timeout assertions. Only replace the drifting
# coordinate used by the input series; real physical sleigh input is separately
# checked in the eight-width fixture.
route_old = '''  await p.waitForFunction(expected=>{
    const a=document.querySelector('.winter-snow-origin.is-christmas img.winter-scene-sleigh');
    if(!a)return false;
    const r=a.getBoundingClientRect();
    const x=r.left+r.width*.52,y=r.top+r.height*.48;
    const hit=document.elementFromPoint(x,y);
    return Math.abs(r.width-expected)<.22 && y>12 && hit &&
      !document.querySelector('dialog[open]') && !hit.closest('button,a,input,[role="button"]');
  },targetWidth,{timeout:10000});
  const r=await sleigh.boundingBox();
  assert(r && Math.abs(r.width-targetWidth)<.22,
    'encoded box scaled to approved painted sleigh width: '+JSON.stringify({actual:r?.width,targetWidth,mobile}));
  const x=r.x+r.width*.52,y=r.y+r.height*.48;
'''
route_new = '''  const point=await p.waitForFunction(expected=>{
    const scene=document.querySelector('.winter-snow-origin.is-active.is-christmas');
    const a=scene?.querySelector('img.winter-scene-sleigh');
    const strip=scene?.querySelector('.winter-snow-scenery')?.getBoundingClientRect();
    const t=scene?.querySelector('.winter-scene-tree')?.getBoundingClientRect();
    const m=scene?.querySelector('.winter-scene-snowman')?.getBoundingClientRect();
    if(!a||!strip||!t||!m||document.querySelector('dialog[open]'))return false;
    if(Math.abs(a.getBoundingClientRect().width-expected)>=.22)return false;
    const left=Math.max(strip.left+3,t.right+3,20),right=Math.min(strip.right-3,m.left-3,innerWidth-20);
    if(right-left<8)return false;
    for(const f of [.5,.4,.6])for(const dy of [2,4,0]){
      const x=left+(right-left)*f,y=strip.top+dy;
      const hit=document.elementFromPoint(x,y);
      if(y>=20 && y<=innerHeight-20 && hit &&
        !hit.closest('button,a,input,select,textarea,label,header,nav,[role="button"],[data-winter-ignore]'))return {x,y};
    }
    return false;
  },targetWidth,{timeout:10000}).then(h=>h.jsonValue());
  const r=await sleigh.boundingBox();
  assert(r && Math.abs(r.width-targetWidth)<.22,
    'encoded box scaled to approved painted sleigh width: '+JSON.stringify({actual:r?.width,targetWidth,mobile}));
  const {x,y}=point;
'''
guarded('smoke-hark-notice-route.cjs',{
    'a0f048dc6ebd11bbd4de901cf50c07991ebb71d3ad8e11bae7e327ac7694e95e',
},[(route_old,route_new)])

# Calendar actually clicks only the gap and content, never points.sleigh.
# Remove the unused assertion on the moving sprite; its presence, decode, and
# ordinary/Christmas lifecycle continue to be tested separately in probe().
guarded('smoke-demo-oldlayout-calendar.cjs',{
    '5acca8013b13704feeaf890daef7e0f14d26449e1434ddab6061f762ae8ce8df',
},[
    ("const c=rect('cabin'),s=rect('sleigh'),m=rect('snowman'),t=rect('tree');",
     "const c=rect('cabin'),m=rect('snowman'),t=rect('tree');"),
    ('...[c,t,s,m].filter(Boolean)', '...[c,t,m].filter(Boolean)'),
    ('    const gapX=(t.right+s.left)*.5;',
     "    if(!t||!m||m.left-t.right<16) throw Error('stationary scenery gap is missing');\n    const gapX=(t.right+m.left)*.5;"),
    ("cabin:within(c,'cabin'),sleigh:within(s,'sleigh'),snowman:",
     "cabin:within(c,'cabin'),snowman:"),
])
