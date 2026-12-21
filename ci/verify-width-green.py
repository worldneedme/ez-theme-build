#!/usr/bin/env python3
"""Validate exact Width Cascade run receipts downloaded from the authenticated official API.
The calling release admission must fetch run, attempt=1 jobs, and this specific verdict job log anew.
Never use locally authored receipt files as release authorization.
"""
import argparse, json, re
from pathlib import Path

RUN=50821510813
REPO='worldneedme/ez-theme-build'
SOURCE='c41f409b8063bf94eeba313bdee44f09edebe913'
T='71d3197b74403e81a2699292abcc51e22def2412'
C='fab9531774faf88517c421ebe43493bbc7607962'
BRANCH='ci/hark-width-cascade-retry-20261221'
WORKFLOW='.github/workflows/validate-hark-width-cascade-retry.yml'
OLD_INDEX='b671cd74736f71d0b63ed4463993a10274bc9aa09083a7168cd345ba1126ad16'
FIXED={'admission':156844992839,'chromium / arm':156845087256,'webkit / arm':156845087452,
       'chromium_width / arm':156845087391,'webkit_width / arm':156845087368}
RECEIPT=re.compile(r'HARK_WIDTH_ARTIFACT manifest=([a-f0-9]{64}) index=([a-f0-9]{64}) outputs=413 arms=4 scope=verified')
PASS='HARK_WIDTH result=pass rows_per_engine=208 classic_arms=2 fixed_candidate_untested=1 release_approved=0'
TIMESTAMP=re.compile(r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z ')
COLOR=re.compile(r'\x1b\[[0-9;]*m')
def required(ok,code):
    if not ok: raise ValueError(code)
def verified(r,j,verdict,verdict_log):
    required(r['id']==RUN and r['workflow_id']==462595557 and r['run_attempt']==1 and r['run_number']==1 and
      r['status']=='completed' and r['conclusion']=='success' and r['event']=='push','run_not_green')
    required(r['head_sha']==T and r['head_branch']==BRANCH and r['path'].split('@')[0]==WORKFLOW,'run_scope')
    required(r['repository']['full_name']==r['head_repository']['full_name']==REPO,'run_repo')
    required(r['actor']['login']==r['triggering_actor']['login']=='worldneedme','run_actor')
    required(j['total_count']==len(j['jobs'])==6 and len({x['name'] for x in j['jobs']})==6 and len({x['id'] for x in j['jobs']})==6,'job_count')
    ids={x['name']:x['id'] for x in j['jobs']}
    required(type(verdict) is int and verdict>0 and ids==dict(FIXED,verdict=verdict),'job_identity')
    for job in j['jobs']:
        required(job['status']=='completed' and job['conclusion']=='success' and job['run_id']==RUN and job['run_attempt']==1 and job['head_sha']==T and job['head_branch']==BRANCH,'job_failed')
        steps={x['name']:x['conclusion'] for x in job['steps']}
        if job['name'] in FIXED and job['name']!='admission':
            required(steps.get('Build exact source on Actions and verify all compiled bytes')=='success' and steps.get('Validate trusted input and real notices on exact compiled bytes, no deployment')=='success','worker_steps')
            required(steps.get('Archive only allowlisted inert PNG evidence')==('success' if '_width / arm' in job['name'] else 'skipped'),'picture_step')
    required(len(verdict_log)<=2_000_000,'log_limit')
    lines=[TIMESTAMP.sub('',COLOR.sub('',l)).strip() for l in verdict_log.splitlines()]
    rows=[RECEIPT.fullmatch(l) for l in lines if l.startswith('HARK_WIDTH_ARTIFACT ')]
    required(len(rows)==1 and rows[0] is not None and lines.count(PASS)==1,'verdict_log')
    manifest,index=rows[0].groups()
    required(manifest!=index and index!=OLD_INDEX and manifest!='0'*64 and index!='0'*64,'bad_digests')
    return {'full_run':RUN,'full_workflow_id':462595557,'full_attempt':1,'full_control':C,'full_trigger':T,'source':SOURCE,'manifest':manifest,'index':index,'verdict_job_id':verdict,'jobs':ids,'rows_per_engine':208,'compiled_files':413,'scope':'validation_only'}
def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('run',type=Path);cli.add_argument('first_attempt_jobs',type=Path);cli.add_argument('verdict_job_id',type=int);cli.add_argument('verdict_log',type=Path)
    a=cli.parse_args()
    try:
        print(json.dumps(verified(json.loads(a.run.read_bytes()),json.loads(a.first_attempt_jobs.read_bytes()),a.verdict_job_id,a.verdict_log.read_text()),sort_keys=True,separators=(',',':')))
    except (OSError,KeyError,TypeError,ValueError) as exc:
        print('HARK_WIDTH_RELEASE_RECEIPT result=fail phase=official_validation')
        raise SystemExit(78) from exc
if __name__=='__main__': main()
