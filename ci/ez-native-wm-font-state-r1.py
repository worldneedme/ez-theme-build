"""Exact read-only classification of fonts-urw-base35 on pinned browser base."""
import hashlib,json,re,subprocess,sys
from pathlib import Path
PKG='fonts-urw-base35'
def emit(kind,row):print('EZ_WM_FONT_STATE_'+kind+' '+json.dumps(row,sort_keys=True,separators=(',',':')),flush=True)
def read(args):
 q=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,errors='strict',timeout=120)
 assert len(q.stdout)<=2*1024*1024 and len(q.stderr)<=2*1024*1024
 return q
def proof():
 q=read(['dpkg-query','-W','-f=${binary:Package}\t${Version}\t${db:Status-Abbrev}\n'])
 assert q.returncode==0
 b=read(['bash','-o','pipefail','-c',"(find /ms-playwright -type f -print0 | sort -z | xargs -0 -r sha256sum && find /ms-playwright -type l -printf '%p\\t%l\\n' | sort && find /ms-playwright -type d -print | sort) | sha256sum"])
 assert b.returncode==0
 return (hashlib.sha256(q.stdout.encode()).hexdigest(),b.stdout,hashlib.sha256(Path('/var/lib/dpkg/status').read_bytes()).hexdigest(),sorted((p.name,p.stat().st_size) for p in Path('/var/cache/apt/archives').glob('*.deb') if p.is_file() and not p.is_symlink()))
def main():
 before=proof()
 try:
  q=read(['dpkg-query','-W','-f=${binary:Package}\t${Version}\t${Architecture}\t${db:Status-Abbrev}\t${Status}\n',PKG])
  rows=[]
  for line in q.stdout.splitlines():
   fields=line.split('\t');assert len(fields)==5
   name,version,arch,abbrev,status=fields
   assert re.fullmatch(PKG+r'(?::[a-z0-9-]+)?',name) and (version=='' or re.fullmatch(r'[0-9][A-Za-z0-9.+:~\-]*',version)) and (arch=='' or re.fullmatch(r'[a-z0-9][a-z0-9-]*',arch)) and re.fullmatch(r'[a-z?][a-z?][A-Z ]?',abbrev) and re.fullmatch(r'[a-z-]+ [a-z-]+ [a-z-]+',status)
   rows.append({'name':name,'version':version,'architecture':arch,'status_abbrev':abbrev,'status':status})
  assert q.returncode in (0,1) and len(rows)<=1
  entries=[]
  for block in Path('/var/lib/dpkg/status').read_text().split('\n\n'):
   data=dict(re.findall(r'^(Package|Status|Version|Architecture): (.+)$',block,re.M))
   if data.get('Package')==PKG:
    assert re.fullmatch(r'[a-z-]+ [a-z-]+ [a-z-]+',data['Status']) and (not data.get('Version') or re.fullmatch(r'[0-9][A-Za-z0-9.+:~\-]*',data['Version'])) and (not data.get('Architecture') or re.fullmatch(r'[a-z0-9][a-z0-9-]*',data['Architecture']))
    entries.append(data)
  assert len(entries)<=1
  state=rows[0]['status'].split()[-1] if rows else 'absent'
  allowed={'not-installed','config-files','half-installed','unpacked','half-configured','triggers-awaited','triggers-pending','installed','absent'}
  assert state in allowed
  exact=bool(rows)==bool(entries) and (not rows or rows[0]['version']==entries[0].get('Version','') and rows[0]['architecture']==entries[0].get('Architecture','') and rows[0]['status']==entries[0]['Status'])
  # Absence is confirmed only by both query and status database.
  new=(q.returncode==1 and not q.stdout.strip() and not entries)
  emit('CLASSIFY',{'package':PKG,'query_rc':q.returncode,'rows':rows,'status_database':entries,'query_database_exact':exact,'prior_is_new':q.returncode==1 and not q.stdout.strip(),'state':state,'actual_installed':state=='installed','residual_config':state=='config-files','absent':new,'product_pass':0})
  # A query-only not-installed selection is distinguishable from a residual config stanza.
  assert exact or (state=='not-installed' and not entries and bool(rows))
  return 0
 finally:
  after=proof();equal=[a==b for a,b in zip(before,after)]
  emit('READONLY',{'packages_exact':equal[0],'browser_tree_exact':equal[1],'status_database_exact':equal[2],'deb_cache_exact':equal[3],'apt_update':0,'actual_deb_download':0,'install_performed':False,'product_pass':0})
  assert all(equal)
if __name__=='__main__':
 try:sys.exit(main())
 except Exception as e:emit('FAIL',{'class':type(e).__name__,'product_pass':0});sys.exit(78)
