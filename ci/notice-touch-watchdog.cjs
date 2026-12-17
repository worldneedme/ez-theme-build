'use strict';
const fs=require('node:fs');
function runNoticeWatchdog(source, expectFixed) {
  const api = new Function(source.replace(/^export /gm, '') + '\nreturn {trackNoticePointer,afterNoticeTactileRelease,NOTICE_RELEASE_FALLBACK_MS};')();
  const eq=(got,want,msg)=>{if(got!==want)throw Error(msg+': expected '+want+' got '+got);};
  const make = (pointerType='touch',reduced=false) => {
    let now=0, sequence=1, openAt=null, opens=0;
    const timers=new Map(), rafs=new Map(), evs=new Map(), prefs=new Set(), attrs=new Map();
    const preference={matches:reduced,addEventListener:(n,cb)=>prefs.add(cb),removeEventListener:(n,cb)=>prefs.delete(cb)};
    const view={performance:{now:()=>now},setTimeout:(cb,n)=>{const id=sequence++;timers.set(id,[now+n,cb]);return id;},clearTimeout:id=>timers.delete(id),
      requestAnimationFrame:cb=>{const id=sequence++;rafs.set(id,cb);return id;},cancelAnimationFrame:id=>rafs.delete(id),
      matchMedia:q=>q.includes('reduced')?preference:{matches:false}};
    const windowEvents=new Map();
    view.addEventListener=(type,cb)=>{if(!windowEvents.has(type))windowEvents.set(type,new Set());windowEvents.get(type).add(cb);};
    view.removeEventListener=(type,cb)=>windowEvents.get(type)?.delete(cb);
    const properties=new Map();
    const card={ownerDocument:{defaultView:view},closest:()=>stack,disabled:false,isConnected:true,
      getBoundingClientRect:()=>({left:40,top:40,right:160,bottom:160,width:120,height:120}),
      style:{setProperty:(k,v)=>properties.set(k,v),getPropertyValue:k=>properties.get(k)||''},
      hasAttribute:k=>attrs.has(k),getAttribute:k=>attrs.get(k)??null,
      setAttribute:(k,v)=>attrs.set(k,v),removeAttribute:k=>attrs.delete(k),addEventListener:(n,cb)=>{if(!evs.has(n))evs.set(n,new Set());evs.get(n).add(cb);},removeEventListener:(n,cb)=>evs.get(n)?.delete(cb)};
    const stack={};
    const dispatchWindow=(type,pointerId=1)=>{for(const fn of [...(windowEvents.get(type)??[])])fn({type,pointerId});};
    const ev={currentTarget:card,isPrimary:true,button:0,pointerType,pointerId:1,clientX:100,clientY:100,detail:1};
    const open=()=>{openAt=now;opens++;};
    const advance=t=>{for(;;){const due=[...timers].filter(([,v])=>v[0]<=t).sort((a,b)=>a[1][0]-b[1][0])[0];if(!due)break;now=due[1][0];timers.delete(due[0]);due[1][1]();}now=t;};
    const anim=(name,t)=>{advance(t);for(const fn of [...(evs.get('animationend')??[])])fn({target:card,animationName:'hark-notice-rebound-'+name});};
    const frame=t=>{advance(t);const f=[...rafs.values()];rafs.clear();for(const cb of f)cb(t);};
    return {advance,anim,frame,getOpen:()=>openAt,count:()=>opens,attr:()=>card.getAttribute('data-notice-releasing'),
      down:()=>api.trackNoticePointer(ev,'down'),up:()=>api.trackNoticePointer(ev,'up'),
      cancelPointer:()=>api.trackNoticePointer(ev,'cancel'),
      dispatchWindow, listenerCount:()=>[...windowEvents.values()].reduce((count,set)=>count+set.size,0),
      reset:()=>card.hasAttribute('data-notice-optics-reset'),
      highlight:()=>card.style.getPropertyValue('--notice-press-x'),
      shadow:()=>card.style.getPropertyValue('--notice-shadow-x'),
      tilt:()=>card.hasAttribute('data-notice-press-optics'),
      tiltY:()=>parseFloat(card.style.getPropertyValue('--notice-press-ry')),
      drag:()=>api.trackNoticePointer({...ev,clientX:134},'move'),
      tap:()=>{api.trackNoticePointer(ev,'down');api.trackNoticePointer(ev,'up');return api.afterNoticeTactileRelease(ev,open);},
      click:()=>api.afterNoticeTactileRelease(ev,open),keyboard:()=>api.afterNoticeTactileRelease({...ev,detail:0},open),
      reduce:()=>{preference.matches=true;for(const cb of [...prefs])cb(preference);}};
  };
  let s=make();s.tap();s.anim('peak',779);s.frame(789);s.frame(816);s.advance(1150);
  eq(s.getOpen(),expectFixed?null:1150,'old fallback versus genuine late settle');s.anim('settle',1200);eq(s.getOpen(),expectFixed?1200:1150,'late CSS settle receipt');
  if(!expectFixed)return ['reproduced prior failure'];
  const passed=['late-touch-peak-preserves-two-frames-and-settle'];
  s=make();s.tap();s.anim('peak',90);s.frame(105);eq(s.attr(),'peak','peak retained for a paint');s.frame(120);eq(s.attr(),'settle','settle starts on second frame');s.anim('settle',240);eq(s.getOpen(),240,'normal touch unchanged');passed.push('normal-touch');
  s=make('mouse');s.tap();s.anim('peak',689);s.frame(847);s.frame(1035);s.advance(1150);s.click();eq(s.getOpen(),null,'real mouse rebound must finish despite delayed frames');s.anim('settle',1206);eq(s.getOpen(),1206,'late mouse settle receipt');eq(s.count(),1,'single open after duplicate mouse');passed.push('mouse-rebound-late-frame');
  s=make('mouse');s.tap();s.advance(1150);eq(s.getOpen(),1150,'mouse without actual CSS progress retains original fallback');passed.push('mouse-no-progress-fallback');
  s=make('mouse');s.tap();s.anim('peak',1149);s.frame(1190);s.frame(1210);s.advance(2299);eq(s.getOpen(),null,'late mouse not before bounded deadline');s.advance(2300);eq(s.getOpen(),2300,'mouse absolute bounded fallback');s.anim('settle',2410);eq(s.count(),1,'late mouse callback cannot reopen');passed.push('mouse-bounded-no-settle');
  s=make();s.tap();s.advance(1150);eq(s.getOpen(),1150,'no CSS progress does not extend');passed.push('no-progress-fallback');
  s=make();s.tap();s.anim('peak',1149);s.frame(1190);s.frame(1210);s.advance(2299);eq(s.getOpen(),null,'not before bounded deadline');s.advance(2300);eq(s.getOpen(),2300,'absolute bounded fallback');s.anim('settle',2410);eq(s.count(),1,'late callback must not reopen');passed.push('bounded-no-settle');
  s=make();s.tap();s.advance(70);s.click();eq(s.count(),0,'duplicate touch must not skip motion');s.anim('peak',90);s.frame(105);s.frame(120);s.anim('settle',240);eq(s.count(),1,'single open');passed.push('duplicate-touch');
  s=make();s.down();s.drag();s.up();s.click();s.advance(2500);eq(s.count(),0,'drag not open');passed.push('drag');
  s=make();s.down();s.drag();s.frame(16);eq(s.tilt(),true,'finger drag sets tilt on a rendered frame');
  eq(s.tiltY()>0,true,'finger takes the correct Y-rotation sign');
  s.cancelPointer();eq(s.tilt(),false,'native handoff cancels tilt before release');
  s.up();s.click();s.advance(2500);eq(s.count(),0,'cancelled tilt cannot open details');
  passed.push('touch-tilt-frame-and-cancel-do-not-open');
  for (const pointerType of ['touch','mouse']) {
    s=make(pointerType);s.down();eq(s.listenerCount(),3,'window monitors release, cancel and blur');
    s.drag();s.frame(16);eq(s.highlight(),'78.3%','press highlight tracks on painted frame');eq(s.shadow(),'-4.5px','shadow tracks in opposing direction');
    s.dispatchWindow('pointerup',2);eq(s.tilt(),true,'unrelated pointer must not end optics');
    s.dispatchWindow('pointerup');eq(s.tilt(),false,'outer release clears optics');eq(s.reset(),true,'outer release transitions to rest');eq(s.listenerCount(),0,'outer release removes all window listeners');
    s.up();s.click();s.advance(2499);eq(s.reset(),false,'rest transition flag is bounded');eq(s.count(),0,'outer release cannot open details');
    s=make(pointerType);s.down();s.dispatchWindow('pointercancel');eq(s.tilt(),false,'window pointer cancel clears optics');eq(s.listenerCount(),0,'window pointer cancel removes listeners');
    s=make(pointerType);s.down();s.dispatchWindow('blur');eq(s.tilt(),false,'window blur clears optics');eq(s.listenerCount(),0,'window blur removes listeners');
    passed.push(pointerType+'-window-release-cancel-blur-optics-and-cleanup');
  }
  s=make();s.keyboard();eq(s.getOpen(),0,'keyboard not delayed');s=make('touch',true);s.tap();eq(s.getOpen(),0,'reduced motion not delayed');s=make();s.tap();s.advance(60);s.reduce();eq(s.getOpen(),60,'mid-release reduce stops immediately');passed.push('keyboard-and-reduced-motion');
  s=make();const cancel=s.tap();s.anim('peak',300);cancel();s.advance(2500);eq(s.count(),0,'cleanup cancels pending timers');passed.push('cleanup');
  return passed;
}
const source=fs.readFileSync('src/views/dashboard/noticeTactileRelease.js','utf8');
for(const item of runNoticeWatchdog(source,true)) console.log('[NOTICE WATCHDOG PASS] '+item);
