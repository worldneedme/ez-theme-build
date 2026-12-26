const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {createRequire}=require('node:module');
assert.equal(process.version,'v22.24.0');
assert(process.env.GITHUB_ACTIONS==='true');
assert.equal(process.env.PLAYWRIGHT_BROWSERS_PATH,'/ms-playwright');
const roots=[
 ['/tmp/pw-hark-e2e/node_modules','notice-playwright'],
 ['/hark-in/node_modules','esm-loyalty'],
 ['/hark-out/ez-faq-playwright/node_modules','runner-temp']
];
let native;
for(const [root,label] of roots){
 const entry=require.resolve(path.join(root,'playwright'));
 assert(entry.startsWith(root+'/playwright/'));
 const req=createRequire(entry);
 const core=req.resolve('playwright-core');
 assert(core.startsWith(root+'/playwright-core/'));
 assert.equal(require(path.join(root,'playwright/package.json')).version,'1.56.1');
 assert.equal(require(path.join(root,'playwright-core/package.json')).version,'1.56.1');
 const browsers=require(path.join(root,'playwright-core/browsers.json')).browsers;
 assert.equal(browsers.find(x=>x.name==='chromium').revision,'1194');
 assert.equal(browsers.find(x=>x.name==='webkit').revision,'2215');
 const pw=require(entry);assert.equal(typeof pw.chromium.launch,'function');assert.equal(typeof pw.webkit.launch,'function');
 native??=pw;
 console.log('HARK_FIXED_OCI_RESOLVER '+JSON.stringify({label,playwright:'1.56.1',core:'1.56.1',chromiumRevision:'1194',webkitRevision:'2215',siblingResolution:true}));
}
(async()=>{
 const imported=await import('playwright');
 assert.equal(typeof imported.chromium.launch,'function');assert.equal(typeof imported.webkit.launch,'function');
 console.log('HARK_FIXED_OCI_ESM result=pass sibling_node_modules=1');
 for(const [engine,expected] of [['chromium','141.0.7390.37'],['webkit','26.0']]){
  const browser=await native[engine].launch();
  try{
   assert.equal(browser.version(),expected);
   const page=await browser.newPage();await page.goto('about:blank');assert.equal(page.url(),'about:blank');
   console.log('HARK_FIXED_OCI_NATIVE engine='+engine+' version='+expected+' about_blank=1');
  }finally{await browser.close()}
 }
 console.log('HARK_FIXED_OCI_RESOLVER_PREFLIGHT result=pass mounts=3 modules=6 esm=1 engines=2 deployment=0');
})().catch(e=>{console.error('HARK_FIXED_OCI_RESOLVER_PREFLIGHT result=fail kind='+(e?.name==='AssertionError'?'assertion':e?.code==='MODULE_NOT_FOUND'?'module-not-found':'other'));process.exit(1)});
