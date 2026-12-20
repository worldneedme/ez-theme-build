from hashlib import sha256
from pathlib import Path
import sys

(root,) = map(Path, sys.argv[1:])
fixture = root / 'smoke-hark-winter-composition.cjs'
assert root.is_dir() and not root.is_symlink()
assert fixture.is_file() and not fixture.is_symlink()
data = fixture.read_bytes()
# Accept original offline harness for future FULL, or exact post-timing
# fixed-host online harness only. Never alter the product or time gates.
assert sha256(data).hexdigest() in {
    '4d3cac5712c4de6d99cce3a5c0ac0ef77fc6a62aded2802d05122f804bc07c98',
    'd41423a19c9006e245708d659fae964162860a72109f90bee2e534ed50aff89d',
}

def replace_once(old, new):
    global data
    a, b = old.encode(), new.encode()
    assert data.count(a) == 1, old[:80]
    data = data.replace(a, b, 1)

replace_once("const c=rect('cabin'),s=rect('sleigh'),m=rect('snowman'),t=rect('tree');",
             "const c=rect('cabin'),m=rect('snowman'),t=rect('tree');")
replace_once('...[c,t,s,m].filter(Boolean)', '...[c,t,m].filter(Boolean)')
replace_once('    const gapX=(t.right+s.left)*.5;',
             '''    if(!t||!m||m.left-t.right<16)throw Error('stationary scenery gap is missing');
    const gapX=(t.right+m.left)*.5;''')
replace_once("cabin:within(c,'cabin'),sleigh:within(s,'sleigh'),snowman:",
             "cabin:within(c,'cabin'),snowman:")
replace_once('        const state=window.__winterPointerProof;\n        window.__winterPointerTapEvents=',
             '''        const state=window.__winterPointerProof;
        // Test the dynamic sleigh only during its separately measured, visibly
        // clipped pass. Take a second measurement at actual trusted pointerdown.
        const excluded='a,button,input,select,textarea,header,nav,dialog,.toast,[role="banner"],[role="alert"],[role="button"],[data-winter-ignore]';
        function visibleSleighBox(){
          const root=document.querySelector('.winter-snow-origin.is-active.is-christmas');
          const sprite=root?.querySelector('img.winter-scene-sleigh');
          const track=sprite?.closest('.winter-paper-sleigh-track');
          const viewport=track?.closest('.winter-paper-sleigh-viewport');
          const strip=root?.querySelector('.winter-snow-scenery');
          const card=document.querySelector('.dashboard-container .welcome-card');
          if(!sprite?.complete||!sprite.naturalWidth||!viewport||!strip||!card
            ||Number(getComputedStyle(track).opacity)<.99||Number(getComputedStyle(sprite).opacity)<.99)return null;
          const r=sprite.getBoundingClientRect(),v=viewport.getBoundingClientRect(),cs=card.getBoundingClientRect(),ss=strip.getBoundingClientRect();
          const box={left:Math.max(0,r.left,v.left,ss.left+2),right:Math.min(innerWidth,r.right,v.right,ss.right-2),
            top:Math.max(0,r.top,v.top,cs.top-42),bottom:Math.min(innerHeight,r.bottom,v.bottom,cs.top+3,ss.top+6)};
          return box.right-box.left>=20&&box.bottom-box.top>=6?box:null;
        }
        window.__harkArmSleighPhysical=()=>{
          const box=visibleSleighBox();
          if(!box)return false;
          for(const y of [.50,.67,.33])for(const x of [.50,.65,.35]){
            const p=[box.left+(box.right-box.left)*x,box.top+(box.bottom-box.top)*y];
            const target=document.elementFromPoint(...p);
            if(!target||target.closest(excluded))continue;
            state.sleighHit={armed:true,point:p,actual:false};
            return p;
          }
          return false;
        };
        document.addEventListener('pointerdown',e=>{
          const hit=state.sleighHit;
          if(!hit?.armed||!e.isTrusted)return;
          hit.armed=false;
          const b=visibleSleighBox(),x=e.clientX,y=e.clientY;
          const target=document.elementFromPoint(x,y);
          hit.actual=Boolean(b&&target&&!target.closest(excluded)&&Math.abs(x-hit.point[0])<=2&&Math.abs(y-hit.point[1])<=2
            &&x>=b.left&&x<=b.right&&y>=b.top&&y<=b.bottom);
        },{capture:true,passive:true});
        window.__winterPointerTapEvents=''')
replace_once("'ridge','edge','content'].filter(id=>points[id])",
             "'ridge','edge','content'].filter(id=>id==='sleigh'||points[id])")
replace_once("        const [x,y]=points[id];",
             '''        const point=id==='sleigh' ? await page.waitForFunction(()=>window.__harkArmSleighPhysical(),null,{timeout:10000})
          .then(x=>x.jsonValue()) : points[id];
        const [x,y]=point;''')
replace_once('        await click(points[id]);',
             '''        await click(point);
        if(id==='sleigh')assert(await page.evaluate(()=>window.__winterPointerProof.sleighHit?.actual===true),
          'trusted pointerdown must hit the actual visible clipped sleigh');''')
fixture.write_bytes(data)
print('HARK_EDGE_INPUT_ADAPTER anchor=physical_sleigh_at_pointerdown timed_gap=stationary measured=1')
