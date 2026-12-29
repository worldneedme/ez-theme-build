'use strict';
const assert=require('node:assert/strict');
const {webkit}=require('/hark-run/ez-faq-playwright/node_modules/playwright');
const profiles={A:{width:320,height:700,motion:'reduce'},B:{width:1440,height:900,motion:'no-preference'},C:{width:320,height:700,motion:'no-preference'},D:{width:1440,height:900,motion:'reduce'}};
const orders={ABDC:['A','B','D','C'],BCAD:['B','C','A','D'],CDBA:['C','D','B','A'],DACB:['D','A','C','B']};
(async()=>{
 const order=process.env.WK_BLANK_ORDER;assert(Object.hasOwn(orders,order));
 const browser=await webkit.launch();let errors=0;
 try{
  assert.equal(browser.version(),'26.0');
  for(const [index,code] of orders[order].entries()){
   const q={...profiles[code],theme:'light'};
   console.log('EZ_WK_BLANK_BEGIN '+JSON.stringify({order,index,code}));
   let result='pass';
   try{await harkSterileFrameReady(browser,'webkit','same-profile-sterile-before-fresh-context',q)}
   catch(e){result=e?.code==='ERR_ASSERTION'&&e.message==='sterile foreground native rAF readiness failed'?'predicate-fail':'runtime-fail';errors++}
   console.log('EZ_WK_BLANK_END '+JSON.stringify({order,index,code,result}));
  }
 }finally{await browser.close()}
 console.log('EZ_WK_BLANK_DONE '+JSON.stringify({order,samples:4,errors,strict_vote:0,product_vote:0}));
 if(errors)process.exitCode=1;
})().catch(()=>{console.log('EZ_WK_BLANK_FATAL');process.exitCode=1});
