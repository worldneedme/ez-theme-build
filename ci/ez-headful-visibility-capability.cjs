'use strict';
const {chromium,webkit}=require('/hark/playwright/node_modules/playwright');
const engine=process.env.HARK_DOC_ENGINE;
if(!['chromium','webkit'].includes(engine))process.exit(78);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const states=new Set(['visible','hidden','prerender']);
async function state(page){
 return page.evaluate(()=>({hidden:document.hidden,visibility:document.visibilityState,focus:document.hasFocus(),time:performance.now(),events:window.__headfulVisibilityProof??[]}));
}
async function watch(page){
 await page.evaluate(()=>{
  window.__headfulVisibilityProof=[];
  for(const kind of ['visibilitychange','focus','blur']){
   const target=kind==='visibilitychange'?document:window;
   target.addEventListener(kind,e=>{
    if(window.__headfulVisibilityProof.length<48)window.__headfulVisibilityProof.push({kind,trusted:e.isTrusted,hidden:document.hidden,visibility:document.visibilityState,focus:document.hasFocus(),time:performance.now()});
   },{capture:true,passive:true});
  }
 });
}
function sane(s){
 return typeof s.hidden==='boolean'&&states.has(s.visibility)&&typeof s.focus==='boolean'&&Number.isFinite(s.time)&&s.time>=0&&Array.isArray(s.events)&&s.events.length<=48&&s.events.every(q=>['visibilitychange','focus','blur'].includes(q.kind)&&typeof q.trusted==='boolean'&&typeof q.hidden==='boolean'&&states.has(q.visibility)&&typeof q.focus==='boolean'&&Number.isFinite(q.time)&&q.time>=0);
}
async function activate(a,b,which,stage){
 await (which===1?a:b).bringToFront();
 const start=Date.now();
 let sample=null;
 do{
  const A=await state(a),B=await state(b);
  if(!sane(A)||!sane(B))throw Error('invalid_actual_state');
  sample={stage,active:which,elapsed:Date.now()-start,A,B};
  const front=which===1?A:B,back=which===1?B:A;
  if(!front.hidden&&front.visibility==='visible'&&front.focus&&back.hidden&&back.visibility==='hidden'&&!back.focus)break;
  await sleep(100);
 }while(Date.now()-start<3000);
 console.log('EZ_HEADFUL_VISIBILITY '+JSON.stringify({engine,...sample}));
 return sample;
}
(async()=>{
 let browser,ctx;
 try{
  browser=await {chromium,webkit}[engine].launch({headless:false,timeout:15000});
  ctx=await browser.newContext({viewport:{width:1440,height:900}});
  const a=await ctx.newPage(),b=await ctx.newPage();
  await a.goto('about:blank');await b.goto('about:blank');
  await watch(a);await watch(b);
  const rows=[];
  rows.push(await activate(a,b,1,'first_front'));
  rows.push(await activate(a,b,2,'second_front'));
  rows.push(await activate(a,b,1,'restored_first'));
  const exact=rows.every(q=>{
   const front=q.active===1?q.A:q.B,back=q.active===1?q.B:q.A;
   return !front.hidden&&front.visibility==='visible'&&front.focus&&back.hidden&&back.visibility==='hidden'&&!back.focus;
  });
  const last=rows.at(-1);
  const trustedTransition=last.A.events.some(q=>q.kind==='visibilitychange'&&q.trusted&&q.hidden&&q.visibility==='hidden')&&last.A.events.some(q=>q.kind==='visibilitychange'&&q.trusted&&!q.hidden&&q.visibility==='visible');
  const eventOrder=(()=>{let hidden=-1,visible=-1;last.A.events.forEach((q,i)=>{if(q.kind==='visibilitychange'&&q.trusted&&q.hidden)hidden=i;if(q.kind==='visibilitychange'&&q.trusted&&!q.hidden&&hidden>=0)visible=i;});return hidden>=0&&visible>hidden;})();
  const pass=exact&&trustedTransition&&eventOrder;
  console.log('EZ_HEADFUL_CAPABILITY '+JSON.stringify({engine,headful:true,actualTwoPages:true,steps:rows.length,exact, trustedTransition,eventOrder,pass,product_pass:0,site_access:0}));
  if(!pass)process.exitCode=1;
 }catch(e){console.log('EZ_HEADFUL_CAPABILITY_ERROR '+JSON.stringify({engine,exception:['Error','TimeoutError','TypeError'].includes(e?.name)?e.name:'other',product_pass:0,site_access:0}));process.exitCode=1;}
 finally{await ctx?.close();await browser?.close();}
})();
