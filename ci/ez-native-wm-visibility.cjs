'use strict';
const {chromium,webkit}=require('/hark/playwright/node_modules/playwright');
const fs=require('node:fs/promises'),path=require('node:path');
const engine=process.env.HARK_DOC_ENGINE,root='/hark/ipc';
if(!['chromium','webkit'].includes(engine))process.exit(78);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));let seq=0;
async function native(op){
 const n=++seq,tmp=path.join(root,'request.tmp'),request=path.join(root,'request.json'),reply=path.join(root,'reply.json');
 await fs.writeFile(tmp,JSON.stringify({seq:n,op}),{flag:'wx',mode:0o600});await fs.rename(tmp,request);
 if(op==='quit')return null;
 const end=Date.now()+7500;
 do{
  try{const d=JSON.parse(await fs.readFile(reply,'utf8'));await fs.unlink(reply);if(d.seq!==n||!d.ok)throw Error('native_action_failed');return d.native;}
  catch(e){if(e.code!=='ENOENT')throw e;}
  await sleep(50);
 }while(Date.now()<end);
 throw Error('native_action_deadline');
}
async function state(p){
 return p.evaluate(()=>({hidden:document.hidden,visibility:document.visibilityState,focus:document.hasFocus(),time:performance.now(),events:window.__ezNativeVis??[]}));
}
async function watch(p,key){
 await p.goto('about:blank');
 await p.evaluate(key=>{
  document.title='EZ_NATIVE_WINDOW_'+key+'_CAPABILITY';
  window.__ezNativeVis=[];
  document.addEventListener('visibilitychange',e=>{
   if(window.__ezNativeVis.length<24)window.__ezNativeVis.push({trusted:e.isTrusted,hidden:document.hidden,visibility:document.visibilityState,time:performance.now()});
  },{capture:true,passive:true});
 },key);
}
function valid(q){
 const vis=['visible','hidden','prerender'];
 return typeof q.hidden==='boolean'&&vis.includes(q.visibility)&&typeof q.focus==='boolean'&&Number.isFinite(q.time)&&q.time>=0&&Array.isArray(q.events)&&q.events.length<=24&&q.events.every(e=>typeof e.trusted==='boolean'&&typeof e.hidden==='boolean'&&vis.includes(e.visibility)&&Number.isFinite(e.time)&&e.time>=0);
}
async function poll(a,b,stage,op,goal){
 const initial=await native(op);
 const start=Date.now();let sample=null;
 do{
  const n=await native('state'),A=await state(a),B=await state(b);
  if(!valid(A)||!valid(B))throw Error('invalid_actual_state');
  sample={engine,stage,elapsed:Date.now()-start,native:n,A,B,qualified:goal(n,A,B)};
  if(sample.qualified)break;
  await sleep(100);
 }while(Date.now()-start<3000);
 console.log('EZ_NATIVE_WM_VISIBILITY '+JSON.stringify(sample));
 return sample;
}
(async()=>{
 let browser,ca,cb;
 try{
  browser=await {chromium,webkit}[engine].launch({headless:false,timeout:15000});
  await native('baseline');
  const bind=async key=>{const end=Date.now()+3000;let z;do{z=await native('bind'+key);if(z['bound'+key])return z;await sleep(100);}while(Date.now()<end);throw Error('native_windows_unavailable');};
  ca=await browser.newContext({viewport:{width:1440,height:900}});const a=await ca.newPage();await watch(a,'A');await bind('A');
  cb=await browser.newContext({viewport:{width:1440,height:900}});const b=await cb.newPage();await watch(b,'B');const win=await bind('B');
  console.log('EZ_NATIVE_WM_WINDOWS '+JSON.stringify({engine,unique:win?.unique===true,wm:win?.wm===true,titleA:win?.titleA===true,titleB:win?.titleB===true,differentialBinding:true}));
  if(!win?.unique||!win.wm)throw Error('native_windows_unavailable');
  const first=await poll(a,b,'first_front','frontA',(n,A)=>n.unique&&n.wm&&n.active==='A'&&!n.A.hidden&&n.A.map==='IsViewable'&&!A.hidden&&A.visibility==='visible');
  const bg=await poll(a,b,'minimized','minimizeA',(n,A,B)=>n.unique&&n.wm&&n.active==='B'&&n.A.hidden&&n.A.map!=='IsViewable'&&n.B.map==='IsViewable'&&A.hidden&&A.visibility==='hidden'&&!B.hidden&&B.visibility==='visible');
  const restored=await poll(a,b,'restored','restoreA',(n,A)=>n.unique&&n.wm&&n.active==='A'&&!n.A.hidden&&n.A.map==='IsViewable'&&!A.hidden&&A.visibility==='visible');
  const hidden=restored.A.events.findIndex(e=>e.trusted&&e.hidden&&e.visibility==='hidden'),visible=restored.A.events.findIndex((e,i)=>i>hidden&&e.trusted&&!e.hidden&&e.visibility==='visible');
  const events=hidden>=0&&visible>hidden;
  const pass=first.qualified&&bg.qualified&&restored.qualified&&events;
  console.log('EZ_NATIVE_WM_CAPABILITY '+JSON.stringify({engine,headful:true,actualTwoWindows:true,actualMinimize:true,first:first.qualified,hidden:bg.qualified,restored:restored.qualified,trustedEventOrder:events,pass,product_pass:0,site_access:0}));
  if(!pass)process.exitCode=1;
 }catch(e){const code=['native_action_failed','native_action_deadline','native_windows_unavailable','invalid_actual_state'].includes(e?.message)?e.message:'other';console.log('EZ_NATIVE_WM_ERROR '+JSON.stringify({engine,code,product_pass:0,site_access:0}));process.exitCode=1;}
 finally{await ca?.close();await cb?.close();await browser?.close();await native('quit').catch(()=>{});}
})();
