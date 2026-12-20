import os,json,sys,re
def obj(pairs):
    d=dict(pairs)
    if len(d)!=len(pairs):raise ValueError()
    return d
def require(ok):
    if not ok: raise ValueError()
def verdict(e):
    require(all(e.get(k)=='success' for k in ('ADMIT_RESULT','CHROMIUM_RESULT','WEBKIT_RESULT')))
    require(bool(re.fullmatch('[a-f0-9]{40}',e['GITHUB_SHA'])))
    s,t=int(e['GATE_START']),int(e['GATE_END'])
    require(t-s==1140 and int(e['GITHUB_RUN_ATTEMPT'])==1)
    for engine in ('chromium','webkit'):
        raw=e[engine.upper()+'_PROOF']; require(len(raw)<2048)
        d=json.loads(raw,object_pairs_hook=obj)
        began,ended=d.pop('began'),d.pop('ended')
        require(type(began) is int and type(ended) is int and s<=began<=ended<=t)
        require(type(d.get('run')) is int and type(d.get('attempt')) is int and type(d.get('start')) is int and type(d.get('end')) is int)
        require(d=={'repo':'worldneedme/ez-theme-build','run':int(e['GITHUB_RUN_ID']),'attempt':1,'sha':e['GITHUB_SHA'],
          'start':s,'end':t,'input':'c3f7cdf13e6921867ebf55c4c3610bd3af82c997','source':'badf95133ef8003c10396c4da36592aaf2a38b36',
          'engine':engine,'mode':'compiled_no_deploy','phases':['latency','route','notices','eight_width','calendar','micro'],'build_manifest':'aa2f781166878efcb2e5ed341554354ec9fd822cc9f331e69804ffa91ca2698d'})
if __name__=='__main__':
    try: verdict(os.environ)
    except (ValueError,TypeError,KeyError,AttributeError): print('HARK_PARITY result=fail scope=compiled_no_deploy');sys.exit(1)
    print('HARK_FULL result=pass scope=compiled_no_deploy fixed_host_untested=1 release_approved=0')
