const assert=require('node:assert/strict');
const {spawnSync}=require('node:child_process');
const path=require('node:path');
const fs=require('node:fs');
const mod=require('node:module');
if(process.env.HARK_BOOTSTRAP_CHILD==='1'){
  const load=mod._load;
  mod._load=function(id,parent,main){
    if(id==='playwright'||path.basename(id)==='playwright'){
      const make=engine=>({launch(){process.stdout.write('HARK_BOOTSTRAP_REACHED '+engine+'\n',()=>process.exit(73));}});
      return {chromium:make('chromium'),webkit:make('webkit')};
    }
    return load.apply(this,arguments);
  };
} else {
  const [harness,repo]=process.argv.slice(2);
  assert.equal(process.env.NOTICE_BASE_URL,'https://ez1105-hark-demo.vercel.app');
  assert.equal(process.env.NOTICE_ONLINE,'1');
  const one={
    latency:[path.join(harness,'smoke-hark-notice-route.cjs'),{HARK_ROUTE_LATENCY_ONLY:'1'}],
    route:[path.join(harness,'smoke-hark-notice-route.cjs'),{}],
    notices:[path.join(harness,'smoke-hark-real-announcement-recovery4.cjs'),{}],
    width:[path.join(harness,'smoke-hark-winter-composition.cjs'),{}],
    calendar:[path.join(harness,'smoke-demo-oldlayout-calendar.cjs'),{}],
    micro:[path.join(repo,'v2-control/ci/hark-full-micro.cjs'),{}],
    qr:[path.join(repo,'notice-ci/ci/smoke-hark-qr-focus-pressure.cjs'),{
      NOTICE_DEPLOY_WORKFLOW:path.join(repo,'v2-historic/harness/notice-fixture.readonly'), QR_LOCAL_ROUNDS:'12', QR_LOCAL_EXPECT_PATCH:'1'}],
  };
  const stub=(file,engine,env,override={})=>{
    assert(fs.statSync(file).isFile());
    return spawnSync(process.execPath,['--require',__filename,file],{encoding:'utf8',timeout:5000,
      env:{...process.env,HARK_BOOTSTRAP_CHILD:'1',ENGINE:engine,HARK_PARITY_ENGINE:engine,HARK_MORE_ENGINE:engine,WINTER_ONLINE:'true',...env,...override}});
  };
  let total=0;
  for(const [label,[file,env]] of Object.entries(one)){
    for(const engine of label==='qr'?['webkit']:['chromium','webkit']){
      const r=stub(file,engine,env);
      assert(r.status===73&&r.stdout.includes('HARK_BOOTSTRAP_REACHED '+engine),'bootstrap failed '+label+' '+engine+' status='+r.status);
      total++;
    }
  }
  for(const phase of ['latency','width']){
    const [file,env]=one[phase];
    for(const override of [{NOTICE_BASE_URL:'https://example.invalid'},{NOTICE_ONLINE:'0'},{NOTICE_BASELINE:'1'}]){
      const r=stub(file,'chromium',env,override);
      assert(r.status===1&&!r.stdout.includes('HARK_BOOTSTRAP_REACHED'), 'bootstrap isolation regression '+phase);
    }
  }
  console.log('HARK_LIVE_BOOTSTRAP positive='+total+' negatives=6 scope=startup_only_no_browser');
}

