'use strict';
// Only the exact original sterile JS callback executes in its native document.
const mode=new URL(location.href).searchParams.get('mode');
const report=async row=>{const r=await fetch('/__report',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(row)});if(!r.ok)throw Error('report')};
const view=()=>({kind:'sterile-view',mode,viewport:[innerWidth,innerHeight,devicePixelRatio],focused:document.hasFocus(),visible:document.visibilityState==='visible'&&!document.hidden,language:navigator.language,timezone:Intl.DateTimeFormat().resolvedOptions().timeZone,reduced:matchMedia('(prefers-reduced-motion: reduce)').matches,webdriver:navigator.webdriver===true});
const reportView=()=>report(view()).catch(()=>{});
(async()=>{
 if(!['global','profile'].includes(mode))return;
 const exact=await (await fetch('/__sterile_bundle')).json();const sterile=Function('return ('+exact.sterile+')')();
 addEventListener('resize',reportView,{passive:true});reportView();
 const button=document.getElementById('start');
 button.addEventListener('click',async e=>{
  removeEventListener('resize',reportView);
  const v=view(),global=mode==='global',target=global?[320,700,1]:[1440,900,1];
  if(!e.isTrusted||e.button!==0||v.webdriver||!v.focused||!v.visible||v.language!=='zh-CN'||v.timezone!=='Asia/Shanghai'||v.reduced!==global||v.viewport.join(',')!==target.join(',')){
   await report({kind:'sterile',mode,q:{count:0,elapsed:0,gaps:[],visible:false,focused:false}});return;
  }
  const q=await sterile(!global);await report({kind:'sterile',mode,q});
 },{once:true,passive:true});
})();
