'use strict';
// Review-only opener transport. Never substitute a later product sample.
let A=null,armed=false,completed=false;
const send=async row=>{const r=await fetch('/__report',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(row)});if(!r.ok)throw Error('report')};
const same=()=>!!A&&!A.closed&&A.location.origin===location.origin&&A.opener===window;
let exact=null;
const box=n=>{if(!n)return null;const r=n.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};
function snapshot(){
 if(!same())return {same:false};
 const d=A.document,route=A.location.pathname==='/__entry'?'entry':/^#\/login(?:\?|$)/.test(A.location.hash)?'login':/^#\/dashboard(?:\?|$)/.test(A.location.hash)?'dashboard':'other';
 return {same:true,originMatch:true,openerMatch:true,route,searchExact:A.location.search==='?christmas=1',controlled:!!A.navigator.serviceWorker.controller,webdriver:A.navigator.webdriver===true,viewport:[A.innerWidth,A.innerHeight,A.devicePixelRatio],outer:[A.screenX,A.screenY,A.outerWidth,A.outerHeight],focus:d.hasFocus(),hidden:d.hidden,visibility:d.visibilityState,language:A.navigator.language,timezone:A.Intl.DateTimeFormat().resolvedOptions().timeZone,reduced:A.matchMedia('(prefers-reduced-motion: reduce)').matches,dark:A.matchMedia('(prefers-color-scheme: dark)').matches,entry:box(d.querySelector('#enter')),login:{email:box(d.querySelector('#email')),password:box(d.querySelector('#password')),submit:box(d.querySelector('button[type=submit]')),active:d.activeElement?.id==='email'?'email':d.activeElement?.id==='password'?'password':'other'}};
}
function install(probe,profile,selector,expectedBase,done){
 // Entire function constructed in A's realm; no API modifications or product scripts.
 let clicked=false,clickTime=null,finished=false;
 const button=document.querySelector('button[type=submit]');
 if(!button||!/^#\/login(?:\?|$)/.test(location.hash)||location.search!=='?christmas=1')return false;
 const nativeRoute=window.navigation&&typeof window.navigation.addEventListener==='function'?window.navigation:null;
 const handlers=[['hashchange',window],['popstate',window],...(nativeRoute?[['currententrychange',nativeRoute]]:[])];
 const remove=()=>{for(const [type,target] of handlers)target.removeEventListener(type,onRoute,{capture:true});button.removeEventListener('click',onClick,{capture:true})};
 const onClick=e=>{if(e.isTrusted&&e.button===0&&!clicked){clicked=true;clickTime=performance.now()}};
 const onRoute=e=>{
  if(finished||!e.isTrusted||location.origin!==expectedBase||!/^#\/dashboard(?:\?|$)/.test(location.hash)||location.search!=='?christmas=1')return;
  finished=true;remove();
  if(!clicked||document.hidden||document.visibilityState!=='visible'||!document.hasFocus()||innerWidth!==1440||innerHeight!==900||devicePixelRatio!==1||navigator.webdriver===true||matchMedia('(prefers-reduced-motion: reduce)').matches){done({kind:'cold',available:false,reason:'route_admission'});return}
  const routeTime=performance.now();
  // The original callback starts immediately, with original deadline and rAF loop.
  probe({selector,profile,expectedBase}).then(q=>done({kind:'cold',available:true,event:e.type,clickTime,routeTime,passed:true,q}),err=>{
    const m=String(err?.message||'').match(/static-atomic-ready (\{.*\})/);
    if(!m){done({kind:'cold',available:false,reason:'original_probe_error'});return}
    try{done({kind:'cold',available:true,event:e.type,clickTime,routeTime,passed:false,q:JSON.parse(m[1])})}catch{done({kind:'cold',available:false,reason:'original_probe_error'})}
  });
 };
 button.addEventListener('click',onClick,{capture:true,passive:true,once:true});
 for(const [type,target] of handlers)target.addEventListener(type,onRoute,{capture:true,passive:true});
 return true;
}
function prearm(){
 if(armed||!same()||!exact)return false;
 const q=snapshot();
 if(q.route!=='login'||!q.searchExact||!q.focus||q.hidden||q.visibility!=='visible'||q.webdriver||!q.controlled||q.language!=='zh-CN'||q.timezone!=='Asia/Shanghai'||q.reduced||q.dark||q.viewport.join(',')!=='1440,900,1')return false;
 const profile={engine:'webkit',width:1440,theme:'light',mode:'normal'};
 const callback=A.Function('return ('+exact.probe+')')();
 const attach=A.Function('return ('+install.toString()+')')();
 armed=attach(callback,profile,exact.selector,A.location.origin,row=>{if(completed)return;completed=true;send(row).catch(()=>{})});
 return armed===true;
}
(async()=>{
 try{
  exact=await (await fetch('/__probe_bundle')).json();
  if(!exact||typeof exact.probe!=='string'||typeof exact.selector!=='string')throw Error('probe');
  localStorage.setItem('theme','light');
  await navigator.serviceWorker.register('/__fixture_worker.js',{scope:'/'});
  await navigator.serviceWorker.ready;
  const until=Date.now()+5000;while(!navigator.serviceWorker.controller&&Date.now()<until)await new Promise(r=>setTimeout(r,50));
  if(!navigator.serviceWorker.controller||navigator.webdriver===true)throw Error('worker');
  const p=await fetch('https://fixture.invalid/__ordinary_probe__',{headers:{'x-fixture-probe':'1'},cache:'no-store'});if(!p.ok||await p.text()!=='ordinary-fixture-ok')throw Error('worker');
  const stream=new EventSource('/__event_stream?role=B');
  stream.onmessage=async e=>{
   const q=JSON.parse(e.data);
   try{const value=q.op==='snapshot'?snapshot():q.op==='attach'?prearm():null;await send({kind:'command',role:'B',id:q.id,value})}catch{await send({kind:'command',role:'B',id:q.id,error:true})}
  };
  stream.onopen=()=>{document.getElementById('open').disabled=false;send({kind:'ready',worker:true,controlled:true,webdriver:false})};
  document.getElementById('open').addEventListener('click',e=>{
   if(!e.isTrusted||A||e.button!==0||!e.shiftKey||e.ctrlKey||e.altKey||e.metaKey)return;
   A=window.open('/__entry','ezordinarycold');
   send({kind:'open',trusted:true,opened:!!A,shift:true,normalOpener:true});
  });
 }catch{send({kind:'fail',code:'observer_start'}).catch(()=>{})}
})();
