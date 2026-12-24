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
        index=d.pop('index'); require(bool(re.fullmatch('[a-f0-9]{64}',index))); indices.append(index)
        if suite=='width': require(type(d.get('rows')) is int and d.pop('rows')==208)
        began,ended=d.pop('began'),d.pop('ended')
        require(type(began) is int and type(ended) is int and s<=began<=ended<=t)
        require(type(d.get('run')) is int and type(d.get('attempt')) is int and type(d.get('start')) is int and type(d.get('end')) is int)
        require(d=={'repo':'worldneedme/ez-theme-build','run':int(e['GITHUB_RUN_ID']),'attempt':1,'sha':e['GITHUB_SHA'],
          'start':s,'end':t,'input':'c3f7cdf13e6921867ebf55c4c3610bd3af82c997','source':'323323c2a62addc12972ace3f5c255cb063d95de',
          'engine':engine,'mode':'paired_width_no_deploy' if suite=='width' else 'compiled_no_deploy','phases':['fixed_baseline','loopback_candidate','width_geometry','inert_screenshots'] if suite=='width' else ['latency','route','notices','eight_width','calendar','micro','header_seam','static_sleigh_pose'],'build_manifest':digest})
    for engine in ('chromium','webkit'):
        k=engine.upper()+'_UI'
        require(e.get(k+'_RESULT')=='success')
        raw=e[k+'_PROOF']; require(len(raw)<2048)
        d=json.loads(raw,object_pairs_hook=obj)
        idx=d.pop('index'); digest=d.pop('build_manifest')
        require(d==dict(source='323323c2a62addc12972ace3f5c255cb063d95de',sha=e['GITHUB_SHA'],
             run=int(e['GITHUB_RUN_ID']),attempt=1,core=4,engine=engine,registration=8,otherAuth=4,screenshots=16))
        require(bool(re.fullmatch('[a-f0-9]{64}',idx)) and bool(re.fullmatch('[a-f0-9]{64}',digest)))
        digests.append(digest); indices.append(idx)
    require(e['NOTICE_RESULT']=='success' and e['GRID_RESULT']=='success')
    require(e['GRID_MANIFEST']==digests[0] and e['GRID_INDEX']==indices[0])
    require(bool(re.fullmatch('[a-f0-9]{64}',e['NOTICE_WIRE'])) and e['GRID_WIRE']==e['NOTICE_WIRE'])
    print('HARK_DEMO_WIRE files=409 sha='+e['NOTICE_WIRE'])
    require(e['NOTICE_MANIFEST']==digests[0] and e['NOTICE_INDEX']==indices[0])
    require(len(set(digests))==len(set(indices))==1)
    require(digests[0]=='f074ddcc9a5d2c2117f4251c9a2f24429acdff5f26a8d77080e5f2e7920db0ca' and indices[0]=='df81d449137c8f278a86cf5146a3dad576707a3aa10839a085bf1215a05dfeda' and e['NOTICE_WIRE']=='ed5576d6c983412ca52341160b3f709f4ab93e7160e96380aa9807f5e0e47fb3')
    print('HARK_WIDTH_ARTIFACT manifest='+digests[0]+' index='+indices[0]+' outputs=413 arms=8 scope=verified')
if __name__=='__main__':
    try: verdict(os.environ)
    except (ValueError,TypeError,KeyError,AttributeError): print('HARK_PARITY result=fail scope=compiled_no_deploy');sys.exit(1)
    print('HARK_WIDTH result=pass rows_per_engine=208 classic_arms=2 ui_arms=2 fixed_candidate_untested=1 release_approved=0')
