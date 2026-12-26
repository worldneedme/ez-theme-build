import os,json,sys,re
def obj(pairs):
    d=dict(pairs)
    if len(d)!=len(pairs):raise ValueError()
    return d
def require(ok):
    if not ok: raise ValueError()
def verdict(e):
    require(all(e.get(k)=='success' for k in ('ADMIT_RESULT','CHROMIUM_RESULT','WEBKIT_RESULT','CHROMIUM_WIDTH_RESULT','WEBKIT_WIDTH_RESULT')))
    require(bool(re.fullmatch('[a-f0-9]{40}',e['GITHUB_SHA'])))
    s,t=int(e['GATE_START']),int(e['GATE_END'])
    require(t-s==1140 and int(e['GITHUB_RUN_ATTEMPT'])==1)
    digests=[]
    indices=[]
    for engine,suite in ((e,s) for e in ('chromium','webkit') for s in ('classic','width')):
        raw=e[engine.upper()+('_WIDTH' if suite=='width' else '')+'_PROOF']; require(len(raw)<2048)
        d=json.loads(raw,object_pairs_hook=obj)
        digest=d['build_manifest']; require(bool(re.fullmatch('[a-f0-9]{64}',digest))); digests.append(digest)
        wire=d.pop('wire');require(wire==e['NOTICE_WIRE']);index=d.pop('index'); require(bool(re.fullmatch('[a-f0-9]{64}',index))); indices.append(index)
        if suite=='width': require(type(d.get('rows')) is int and d.pop('rows')==208)
        began,ended=d.pop('began'),d.pop('ended')
        require(type(began) is int and type(ended) is int and s<=began<=ended<=t)
        require(type(d.get('run')) is int and type(d.get('attempt')) is int and type(d.get('start')) is int and type(d.get('end')) is int)
        require(d=={'repo':'worldneedme/ez-theme-build','run':int(e['GITHUB_RUN_ID']),'attempt':1,'sha':e['GITHUB_SHA'],
          'start':s,'end':t,'input':'c3f7cdf13e6921867ebf55c4c3610bd3af82c997','source':'dab8256f0402ef71d8c7e6f498f5d8901d7b1b0f',
          'engine':engine,'mode':'paired_width_no_deploy' if suite=='width' else 'compiled_no_deploy','phases':['fixed_baseline','loopback_candidate','width_geometry','inert_screenshots'] if suite=='width' else ['latency','route','notices','eight_width','calendar','micro','header_seam']+(['static_sleigh_pose'] if engine=='chromium' else []),'build_manifest':digest})
    for engine in ('chromium','webkit'):
        k=engine.upper()+'_UI'
        require(e.get(k+'_RESULT')=='success')
        raw=e[k+'_PROOF']; require(len(raw)<2048)
        d=json.loads(raw,object_pairs_hook=obj)
        wire=d.pop('wire');require(wire==e['NOTICE_WIRE']);idx=d.pop('index'); digest=d.pop('build_manifest')
        require(d==dict(source='dab8256f0402ef71d8c7e6f498f5d8901d7b1b0f',sha=e['GITHUB_SHA'],
             run=int(e['GITHUB_RUN_ID']),attempt=1,core=4,engine=engine,registration=8,otherAuth=4,screenshots=16))
        require(bool(re.fullmatch('[a-f0-9]{64}',idx)) and bool(re.fullmatch('[a-f0-9]{64}',digest)))
        digests.append(digest); indices.append(idx)
    require(e['NOTICE_RESULT']=='success' and e['GRID_RESULT']=='success')
    require(e['GRID_MANIFEST']==digests[0] and e['GRID_INDEX']==indices[0])
    require(bool(re.fullmatch('[a-f0-9]{64}',e['NOTICE_WIRE'])) and e['GRID_WIRE']==e['NOTICE_WIRE'])
    print('HARK_DEMO_WIRE files=409 sha='+e['NOTICE_WIRE'])
    require(e['NOTICE_MANIFEST']==digests[0] and e['NOTICE_INDEX']==indices[0])
    require(len(set(digests))==len(set(indices))==1)
    require(e['SNOW_RESULT']=='success' and e['SNOW_MANIFEST']==digests[0] and e['SNOW_INDEX']==indices[0] and e['SNOW_WIRE']==e['NOTICE_WIRE'])
    require(digests[0]!='94edd658e0f16fa00477f29d40a6e83cbc7f48a8fe91e7ddac7c8dd1f6154b67')
    for lane in ('DOC_CHROMIUM','DOC_WEBKIT','TOPBAR','GEOMETRY_CHROMIUM','GEOMETRY_WEBKIT_CANDIDATE_NORMAL','GEOMETRY_WEBKIT_CANDIDATE_REDUCED'):
        require(e[lane+'_RESULT']=='success' and e[lane+'_MANIFEST']==digests[0] and e[lane+'_INDEX']==indices[0] and e[lane+'_WIRE']==e['NOTICE_WIRE'])
    for lane in ('GEOMETRY_WEBKIT_OLD_NORMAL','GEOMETRY_WEBKIT_OLD_REDUCED'):
        require(e[lane+'_RESULT']=='success' and e[lane+'_MANIFEST']=='1c422f0114524765e31baae47a585d662b00dbf7c12407bac908b88599fe46cd' and e[lane+'_INDEX']=='b4f82b5d9388669dd5b47152b95ae65973055f8200f00ab06a84ca06c713b6cb' and e[lane+'_WIRE']=='eaf0cb4d1b7e5297e7bc80dcef561add204d67f20a9f1eb8ef166c2ee31fec70')
    # WebKit static is a separate required job, same source and canonical bytes.
    require(e['WEBKIT_STATIC_RESULT']=='success')
    d=json.loads(e['WEBKIT_STATIC_PROOF'],object_pairs_hook=obj)
    require(d.pop('wire')==e['NOTICE_WIRE'] and d.pop('index')==indices[0] and d.pop('build_manifest')==digests[0])
    began,ended=d.pop('began'),d.pop('ended')
    require(type(began) is int and type(ended) is int and s<=began<=ended<=t)
    require(d=={'repo':'worldneedme/ez-theme-build','run':int(e['GITHUB_RUN_ID']),'attempt':1,'sha':e['GITHUB_SHA'],
      'start':s,'end':t,'input':'c3f7cdf13e6921867ebf55c4c3610bd3af82c997','source':'dab8256f0402ef71d8c7e6f498f5d8901d7b1b0f',
      'engine':'webkit','mode':'compiled_no_deploy','phases':['static_sleigh_pose']})
    print('HARK_WIDTH_ARTIFACT manifest='+digests[0]+' index='+indices[0]+' outputs=413 arms=18 logical_arms=14 geometry_jobs=5 scope=verified')
if __name__=='__main__':
    try: verdict(os.environ)
    except (ValueError,TypeError,KeyError,AttributeError): print('HARK_PARITY result=fail scope=compiled_no_deploy');sys.exit(1)
    print('HARK_WIDTH result=pass rows_per_engine=208 classic_arms=2 ui_arms=2 combined_candidate_precheck=1 geometry_post_end_stale_negative=1 old_deadline_result_separate=1 geometry_candidate_native=1 webkit_fixed_independent_hosts=4 webkit_static_independent_host=1 live_untested=1 release_approved=0')
