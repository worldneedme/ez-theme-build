from hashlib import sha256
from pathlib import Path
import sys

(root,) = map(Path, sys.argv[1:])
name = 'smoke-hark-real-announcement-recovery4.cjs'
assert root.is_dir() and not root.is_symlink()
fixture = root / name
assert fixture.is_file() and not fixture.is_symlink()
data = fixture.read_bytes()
assert sha256(data).hexdigest() == 'efdae980828c1fa92462da0b1980fe80edf20bcd91c0ad7a8275b7bf12a9b265'

def replace_once(old, new):
    global data
    a, b = old.encode(), new.encode()
    assert data.count(a) == 1, old[:90]
    data = data.replace(a, b, 1)

replace_once("""    await p.evaluate(s=>{
      const f=Function('return ('+s+')')(), arr=[];window.__noticeVisibilityFrames=arr;""",
             """    const dedicatedTap=touch&&by==='chromium';
    if(dedicatedTap){
    console.log('HARK_NOTICE_TOUCH_NEUTRAL '+JSON.stringify({engine:by,width,height,theme,selected,stage:'before',capMs:1800}));
    await card.evaluate(async e=>{
      // The prior CDP drag proved tracking and no accidental detail. Do not
      // start a different physical gesture while that drag is still settling.
      // Wait only for the authored drag optics to be neutral (not any tap).
      let raf=0,timer=0,last=null;
      const read=()=>new Promise((resolve,reject)=>{
        const done=(error)=>{
          clearTimeout(timer);cancelAnimationFrame(raf);
          error?reject(Error(error)):resolve();
        };
        const tick=()=>{
          if(!e.isConnected){done('notice card detached before independent tap');return;}
          const attributes=['data-notice-pressed','data-notice-press-optics','data-notice-optics-reset','data-notice-releasing'];
          const still=!attributes.some(a=>e.hasAttribute(a))&&new DOMMatrixReadOnly(getComputedStyle(e).transform).is2D;
          const r=e.getBoundingClientRect(),box=[r.x,r.y,r.width,r.height];
          if(still&&r.width>0&&r.height>0&&last&&box.every((v,i)=>Math.abs(v-last[i])<.2)){done();return;}
          last=still&&r.width>0&&r.height>0?box:null;
          raf=requestAnimationFrame(tick);
        };
        timer=setTimeout(()=>done('previous drag did not settle to stable notice geometry'),1800);
        raf=requestAnimationFrame(tick);
      });
      await read();
    });
    console.log('HARK_NOTICE_TOUCH_NEUTRAL '+JSON.stringify({engine:by,width,height,theme,selected,stage:'ready',capMs:1800}));
    }
    await p.evaluate(({s,dedicatedTap})=>{
      const f=Function('return ('+s+')')(), arr=[];window.__noticeVisibilityFrames=arr;""")
replace_once("      let queued=0,finished=false;",
             """      if(dedicatedTap){
      const events=window.__harkNoticeTrustedTapTrace=[];
      const cardIndex=target=>target?.closest?.('.notice-stack-card-0')?0:target?.closest?.('.notice-stack-card-1')?1:-1;
      for(const ty of ['pointerdown','pointerup','pointercancel','lostpointercapture','click'])
        document.addEventListener(ty,event=>{
          if(!event.isTrusted||events.length>=16)return;
          const input=['touch','mouse','pen'].includes(event.pointerType)?event.pointerType:'other';
          events.push([ty,cardIndex(event.target),input]);
        },{capture:true,passive:true});
      }
      let queued=0,finished=false;""")
replace_once("""    },snapshot.toString());
    if(touch)await title.tap();else await title.click();
    const details=p.locator(DETAILS);await details.waitFor({state:'visible',timeout:7000});""",
             """    },{s:snapshot.toString(),dedicatedTap});
    const details=p.locator(DETAILS);
    if(dedicatedTap){
      let tapStage='input';
      try {
        await title.tap();
        tapStage='details';
        await details.waitFor({state:'visible',timeout:7000});
        tapStage='trusted-input';
        const events=await p.evaluate(()=>window.__harkNoticeTrustedTapTrace||[]);
        const sequence=['pointerdown','pointerup','click'];
        let next=0;
        for(const [type,card,input] of events){
          if(type===sequence[next]&&card===selected&&input==='touch')next++;
        }
        assert.equal(next,sequence.length,'target case requires trusted touch down/up/click on same selected card');
        console.log('HARK_NOTICE_TOUCH_NATIVE '+JSON.stringify({engine:by,width,height,theme,selected,taps:1,matched:next,events}));
      }catch(error){
      const trace=await p.evaluate(index=>{
        const card=document.querySelector('dialog[open] .notice-stack-card-'+index);
        const release=card?.getAttribute('data-notice-releasing');
        const s=window.__harkReboundProof;
        return {events:window.__harkNoticeTrustedTapTrace||[],
          counts:s?[Number(s.down>0),Number(s.up>0),Number(s.click>0),s.attr,s.raf,s.visible]:[],
          card:!!card,pressed:!!card?.hasAttribute('data-notice-pressed'),
          release:['peak','settle'].includes(release)?release:'none'};
      },selected).catch(()=>null);
      console.log('HARK_NOTICE_TAP_DIAGNOSTIC '+JSON.stringify({engine:by,width,height,theme,selected,tapStage,trace}));
        throw error;
      }
    }else{
      if(touch)await title.tap();else await title.click();
      await details.waitFor({state:'visible',timeout:7000});
    }""")
fixture.write_bytes(data)
print('HARK_NOTICE_INPUT_ADAPTER chromium_all_mobile_drag_neutral_before_native_tap=1 trusted_tap_and_original_rebound=1')
