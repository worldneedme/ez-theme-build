import json, os, sys, urllib.error, urllib.request

ROOT = 'https://api.github.com/repos/worldneedme/ez-theme-build/actions/runs'
BRANCH = 'ci/hark-micro-v2-parity-20261220'
FULL = 50589274329
BUILD = 50591917265
FULL_SHA = '8c83da091b045458f303e87bed6e3ecb6b452086'
BUILD_SHA = '39a1a7f255413c90aca96902c4efc8213b806ec6'
HEADERS = {'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28',
           'Authorization':'Bearer '+os.environ.pop('HARK_RECEIPT_TOKEN'), 'User-Agent':'hark-receipts-read-only'}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

OPENER = urllib.request.build_opener(NoRedirect())

def read(label, run, suffix=''):
    req=urllib.request.Request(f'{ROOT}/{run}{suffix}', headers=HEADERS, method='GET')
    try:
        with OPENER.open(req, timeout=15) as response:
            assert response.status == 200
            body=json.load(response)
    except urllib.error.HTTPError as e:
        print(f'HARK_AUTH_RECEIPTS result=fail phase={label} http={e.code}',flush=True)
        sys.exit(78)
    except (OSError,ValueError,AssertionError):
        print(f'HARK_AUTH_RECEIPTS result=fail phase={label} class=transport_or_payload',flush=True)
        sys.exit(78)
    print(f'HARK_AUTH_RECEIPTS phase={label} http=200',flush=True)
    return body

def run_is(label, run_id, sha, path, conclusion):
    r=read(label,run_id)
    assert (r['id'],r['run_attempt'],r['event'],r['status'],r['conclusion'])==(run_id,1,'push','completed',conclusion)
    assert r['head_branch']==BRANCH and r['head_sha']==sha and r['repository']['full_name']=='worldneedme/ez-theme-build'
    assert r['path'].split('@')[0]==path

def jobs(label, run_id, expected):
    r=read(label,run_id,'/attempts/1/jobs')
    assert r['total_count']==len(expected)==len(r['jobs'])
    assert {x['id']:(x['name'],x['conclusion']) for x in r['jobs']}==expected
    return {x['id']:x for x in r['jobs']}

try:
    assert HEADERS['Authorization']!='Bearer '
    run_is('full_run', FULL, FULL_SHA, '.github/workflows/validate-hark-micro-v2-full.yml','success')
    jobs('full_jobs', FULL, {156099370733:('admission','success'),156099418533:('webkit / arm','success'),
      156099418568:('chromium / arm','success'),156103918057:('verdict','success')})
    run_is('build_run', BUILD, BUILD_SHA, '.github/workflows/publish-hark-v2-fixed-demo.yml','failure')
    j=jobs('build_jobs',BUILD,{156107492910:('build','success'),
      156107739318:('deploy-demo / Deploy Dist & 3-Round Live HTTPS Smoke','failure')})
    s={x['number']:x['conclusion'] for x in j[156107739318]['steps']}
    assert [s[n] for n in (7,8,13,15,16,17,20)]==['success','success','success','success','success','failure','success']
    run_is('probe_run', 50595382729, '00c5e1cef7c0d8c25c7d7f395a56ccf31c2f7b20', '.github/workflows/probe-hark-v2-acceptance-receipts.yml','success')
    jobs('probe_jobs', 50595382729, {156118147569:('receipts-read-only','success')})
except (AssertionError,KeyError,TypeError):
    print('HARK_AUTH_RECEIPTS result=fail phase=receipt_identity',flush=True)
    sys.exit(78)
print('HARK_AUTH_RECEIPTS result=pass http_reads=6 probe=50595382729 full_run=50589274329 build_run=50591917265 publish=0')

