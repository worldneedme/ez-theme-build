import hashlib,json,os,re,subprocess,sys,urllib.request,urllib.parse
from pathlib import Path
W=Path(os.environ['GITHUB_WORKSPACE'])
T=Path(os.environ['RUNNER_TEMP'])
scope=T/'date-live-private.json'
def git(*args):
    return subprocess.check_output(['git','-C',str(W/'date-control'),*args],text=True,stderr=subprocess.DEVNULL).strip()
def sha(s,n=40): return isinstance(s,str) and re.fullmatch('[0-9a-f]{%d}'%n,s)
def mask(v):
    if isinstance(v,str):
        if v: print('::add-mask::'+v.replace('%','%25').replace('\r','%0D').replace('\n','%0A'),flush=True)
    elif isinstance(v,dict):
        for x in v.values(): mask(x)
    elif isinstance(v,list):
        for x in v: mask(x)
def guard():
 raw=os.environ['SCOPE'];assert 0<len(raw.encode())<=4096
 def unique(items):
  d={}
  for k,v in items:assert k not in d;d[k]=v
  return d
 s=json.loads(raw,object_pairs_hook=unique);assert set(s)=={'source_repository','candidate_source','proof_ref','historical_ref','deployment','index_sha1','index_sha256','control','trigger'}
 assert re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',s['source_repository']) and s['source_repository']!=os.environ['GITHUB_REPOSITORY'] and s['source_repository'].split('/')[0]==os.environ['GITHUB_REPOSITORY_OWNER']
 for k,v in s.items():
  if k in ('candidate_source','proof_ref','historical_ref','index_sha1','control','trigger'):assert re.fullmatch('[0-9a-f]{40}',v)
  elif k=='index_sha256':assert re.fullmatch('[0-9a-f]{64}',v)
  elif k=='deployment':assert re.fullmatch('dpl_[A-Za-z0-9]+',v)
  print('::add-mask::'+v,flush=True)
 assert os.environ['GITHUB_RUN_ATTEMPT']=='1' and re.fullmatch('[1-9][0-9]*',os.environ['GITHUB_RUN_NUMBER'])
 assert os.environ['RUNNER_ENVIRONMENT']=='github-hosted' and os.environ['GITHUB_EVENT_NAME']=='push' and os.environ['GITHUB_REF']=='refs/heads/ci/ez-demo-live-date-20261228-r3'
 assert os.environ['GITHUB_ACTOR']==os.environ['GITHUB_REPOSITORY_OWNER']==os.environ['GITHUB_TRIGGERING_ACTOR']
 ev=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
 assert ev['before']==s['control'] and ev['after']==s['trigger'] and not ev['created'] and not ev['forced'] and not ev['deleted']
 assert os.environ['GITHUB_SHA']==git('rev-parse','HEAD')==s['trigger'] and git('show','-s','--format=%P','HEAD')==s['control']
 m='ci/ez-demo-live-date-20261228-r3.request';assert git('diff','--name-status','--no-renames','HEAD^','HEAD')=='A\t'+m and (W/'date-control'/m).read_bytes()==b'run\n'
 # GitHub can reuse a workflow run number allocator. Bind to authoritative run ID
 # and a single exact workflow/branch/head execution instead of assuming number 1.
 repo=os.environ['GITHUB_REPOSITORY'];assert re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo)
 rid=os.environ['GITHUB_RUN_ID'];assert re.fullmatch('[1-9][0-9]*',rid)
 branch=os.environ['GITHUB_REF'].removeprefix('refs/heads/')
 wf='.github/workflows/ez-demo-live-date-20261228-r3.yml'
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args,**kwargs):return None
 opener=urllib.request.build_opener(NoRedirect())
 def api(suffix):
  req=urllib.request.Request('https://api.github.com/repos/'+repo+'/actions/runs'+suffix,headers={'Authorization':'Bearer '+os.environ['RUN_METADATA_TOKEN'],'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ez-date-final-ci'})
  with opener.open(req,timeout=15) as resp:
   assert resp.status==200
   raw=resp.read(2097153);assert len(raw)<=2097152
   return json.loads(raw)
 r=api('/'+rid)
 assert r['id']==int(rid) and r['head_sha']==s['trigger'] and r['head_branch']==branch and r['event']=='push' and r['run_attempt']==1 and r['run_number']==int(os.environ['GITHUB_RUN_NUMBER'])
 assert r['path']==wf and r['repository']['full_name'].lower()==repo.lower()
 x=api('?'+urllib.parse.urlencode({'head_sha':s['trigger'],'event':'push','per_page':100}))
 assert x['total_count']<=100
 same=[v for v in x['workflow_runs'] if v['path']==wf and v['head_branch']==branch and v['head_sha']==s['trigger']]
 assert len(same)==1 and same[0]['id']==int(rid) and same[0]['run_attempt']==1
 with open(os.environ['GITHUB_ENV'],'a') as f:
  for k,v in s.items():f.write('PREVIEW_'+k.upper()+'='+v+'\n')
 with scope.open('x') as f:os.fchmod(f.fileno(),0o600);json.dump(s,f)
 print('DATE_FINAL_ADMIT exact=1 no_values=1')
def patch():
    s=json.loads(scope.read_text())
    for nm,key in [('v2-proof','proof_ref'),('v2-historic','historical_ref')]:
        assert subprocess.check_output(['git','-C',str(W/nm),'rev-parse','HEAD'],text=True).strip()==s[key]
    for nm,files in [('v2-proof',{'harness/smoke-demo-oldlayout-calendar.cjs','harness/fixture-codec.yml'}),('v2-historic',{'harness/notice-fixture.readonly'})]:
        root=W/nm;actual=set()
        for directory,dirs,names in os.walk(root):
            if Path(directory)==root and '.git' in dirs:dirs.remove('.git')
            for name in names:
                p=Path(directory)/name
                assert not p.is_symlink();actual.add(str(p.relative_to(root)))
        assert actual==files
    src=W/'v2-proof/harness/smoke-demo-oldlayout-calendar.cjs'
    assert subprocess.check_output(['git','-C',str(W/'v2-proof'),'hash-object',str(src)],text=True).strip()==subprocess.check_output(['git','-C',str(W/'v2-proof'),'rev-parse','HEAD:harness/smoke-demo-oldlayout-calendar.cjs'],text=True).strip()
    dst=T/'v2-online-harness';dst.mkdir(mode=0o700)
    p=dst/src.name;p.write_bytes(src.read_bytes());p.chmod(0o600)
    for name in ('hark-adapt-combined-calendar-r2.py','hark-adapt-date-only-natural-landing-r1.py'):
        subprocess.run([sys.executable,str(W/'date-control/ci'/name),str(dst)],check=True)
    t=p.read_text()
    def once(a,b):
        nonlocal t
        assert t.count(a)==1
        t=t.replace(a,b,1)
    once("await page.goto(base + (fixtureEntrySearch ? '/?'+fixtureEntrySearch+'#/dashboard' : '/#/login'), {waitUntil:'domcontentloaded'});","const entry=await page.goto(base + (fixtureEntrySearch ? '/?'+fixtureEntrySearch+'#/dashboard' : '/#/login'), {waitUntil:'domcontentloaded'}); assert(entry?.ok()); assert.equal(crypto.createHash('sha256').update(await entry.body()).digest('hex'),process.env.EXPECTED_COMBINED_INDEX_SHA);")
    once("await page.goto(base+'/'+hash,{waitUntil:'domcontentloaded'});","const direct=await page.goto(base+'/'+hash,{waitUntil:'domcontentloaded'}); assert(direct?.ok()); assert.equal(crypto.createHash('sha256').update(await direct.body()).digest('hex'),process.env.EXPECTED_COMBINED_INDEX_SHA);")
    once("const probe=async", """let capturesDate=0;
async function dateCapture(page,engine,label){
 const d=path.join(process.env.RUNNER_TEMP,'hark-date-live-'+engine);
 fs.mkdirSync(d,{recursive:true,mode:0o700});
 await page.screenshot({path:path.join(d,String(++capturesDate).padStart(2,'0')+'-'+label+'.png'),timeout:10000});
}
const probe=async""")
    once("   let nav='';","   await dateCapture(page,engine,[width,theme,state.month,day,route].join('-'));\n   let nav='';")
    once("   console.log(JSON.stringify({pass:true,engine,width,theme,route,...state,effects:list,nav}));","   console.log(JSON.stringify({pass:true,engine,width,theme,route,...state,effects:list,nav,extra:options.evidenceOnly===true}));")
    once("  console.log('HARK_DATE_NATURAL_LANDING '","  await dateCapture(page,engine,'landing-'+day);\n  console.log('HARK_DATE_NATURAL_LANDING '")
    once("     if(engine==='chromium'){","     for(const [w,t] of [[1440,'light'],[1440,'dark'],[390,'light']])await probe(b,site.base,engine,w,t,30,{evidenceOnly:true});\n     if(engine==='chromium'){")
    p.write_text(t)
    wrapper=W/'v2-control/ci/hark-fixed-live-oci-r4.sh'
    t=wrapper.read_text()
    once('[[ "$v" == b4f82b5d9388669dd5b47152b95ae65973055f8200f00ab06a84ca06c713b6cb ]]','[[ "$v" =~ ^[0-9a-f]{64}$ && "$v" == "$EXPECTED_COMBINED_INDEX_SHA" ]]')
    once(' *) exportdirs="" ;;',' smoke-demo-oldlayout-calendar.cjs) exportdirs="hark-date-live-$HARK_MORE_ENGINE" ;;\n *) exportdirs="" ;;')
    wrapper.write_text(t)
    sanitizer=W/'v2-control/ci/hark-live-oci-output-r4.py'
    t=sanitizer.read_text()
    once("'hark-doc-carousel-live-webkit'}","'hark-doc-carousel-live-webkit','hark-date-live-chromium','hark-date-live-webkit'}")
    sanitizer.write_text(t)
    subprocess.run(['node','--check',str(p)],check=True)
    print('DATE_STAGE exact_fixtures=1 exact_adapters=2 sparse_paths=3 private_only=1')
def live_index():
    s=json.loads(scope.read_text())
    url='https://ez1105-hark-demo.vercel.app/?date-proof='+urllib.parse.quote(os.environ['GITHUB_RUN_ID']+'-'+os.environ['HARK_MORE_ENGINE'])
    req=urllib.request.Request(url,headers={'Cache-Control':'no-cache','User-Agent':'ez-date-final-ci'})
    with urllib.request.urlopen(req,timeout=15) as r:
        assert r.status==200 and r.geturl()==url
        b=r.read(1024*1024+1)
        assert len(b)<=1024*1024 and hashlib.sha1(b).hexdigest()==s['index_sha1'] and hashlib.sha256(b).hexdigest()==s['index_sha256']
    print('DATE_LIVE_INDEX exact_sha1_sha256=1')
def diagnosis():
    log=T/'date-private.log'; assert log.is_file() and log.stat().st_size<8*1024*1024
    s=log.read_text(errors='replace')
    loc=re.findall(r'smoke-demo-oldlayout-calendar\.cjs:(\d{1,5}):(\d{1,4})',s)[:3]
    typ='assertion' if 'AssertionError' in s else ('timeout' if 'TimeoutError' in s else 'other')
    print('DATE_NATIVE_FAILURE category='+typ+' locations='+','.join(a+':'+b for a,b in loc))
def receipt():
    e=os.environ['HARK_MORE_ENGINE'];assert e in ('chromium','webkit')
    log=T/'date-private.log';assert log.is_file() and log.stat().st_size<8*1024*1024
    rows=[]
    for line in log.read_text(errors='strict').splitlines():
        if line.startswith('{'):
            r=json.loads(line)
            if r.get('pass') is True and r.get('engine')==e: rows.append(r)
    probes=[r for r in rows if r.get('route') in ('dashboard','more') and r.get('extra') is False]
    extras=[r for r in rows if r.get('extra') is True]
    assert len(probes)==(17 if e=='chromium' else 15)
    assert len([r for r in rows if r.get('landing') is True])==1
    assert {(r['width'],r['theme'],r['month'],r['date'],r['holiday']) for r in extras}=={(1440,'light',12,30,True),(1440,'dark',12,30,True),(390,'light',12,30,True)} and len(extras)==3
    for day,active,month in [(9,False,12),(26,True,12),(27,True,12),(30,True,12),(31,False,12),(1,False,1)]:
        assert any(r['month']==month and r['date']==day and r['holiday'] is active and r['sleigh'] is active and r['width']==390 for r in probes)
    subprocess.run([sys.executable,str(W/'date-control/ci/hark-date-only-landing-receipt.py'),str(log),e],check=True)
    evidence=T/('hark-date-live-'+e)
    paths=list(evidence.iterdir())
    assert len(paths)==len(probes)+3+7 and all(p.is_file() and not p.is_symlink() and re.fullmatch(r'[0-9]{2}-[A-Za-z0-9-]+\.png',p.name) for p in paths)
    s=json.loads(scope.read_text())
    manifest={'engine':e,'fixed_live':True,'synthetic_clock':True,'candidate':s['candidate_source'],'deployment':s['deployment'],'index_sha256':s['index_sha256'],'native_probes':len(probes),'extra_probes':3,'landing_cases':7,'files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}}
    (evidence/'manifest.json').write_text(json.dumps(manifest,sort_keys=True)+'\n');(evidence/'manifest.json').chmod(0o600)
    print('DATE_RECEIPT engine=%s native=%d landing=7 extras=3 pngs=%d strict=1 synthetic_clock=1'%(e,len(probes),len(paths)))
try:
    {'guard':guard,'patch':patch,'receipt':receipt,'live_index':live_index,'diagnosis':diagnosis}[sys.argv[1]]()
except Exception:
    print('DATE_CONTROL_FAILED stage='+sys.argv[1]);sys.exit(78)
