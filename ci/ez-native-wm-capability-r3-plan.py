"""Read-only apt simulation discovery in a disposable signed Noble base; never install."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
PKG=r'[a-z0-9][a-z0-9+.-]*(?::[a-z0-9][a-z0-9-]*)?'
VER=r'[0-9][A-Za-z0-9.+:~\-]*'
TOP={'openbox':'3.6.1-12build5','xdotool':'1:3.20160805.1-5build1','wmctrl':'1.07-7ubuntu3','x11-utils':'7.7+6build2'}
PANGO_OLD='1.52.1+ds-1build1'
PANGO_NEW='1.52.1+ds-1ubuntu0.24.04.1'
PANGO_EXISTING={'libpangocairo-1.0-0','libpangoft2-1.0-0','libpango-1.0-0'}
PANGO_NEW_DEP='libpangoxft-1.0-0'
sources=Path('/tmp/ez-solver-sources.list')
key=Path('/usr/share/keyrings/ubuntu-archive-keyring.gpg')
root=Path('/tmp/ez-wm-proof')
def emit(kind,record):print('EZ_WM_SOLVER_'+kind+' '+json.dumps(record,sort_keys=True,separators=(',',':')),flush=True)
def check(x):
 if not x:raise RuntimeError('guard')
def run(args,timeout=120):
 p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,errors='replace',timeout=timeout)
 check(len(p.stdout)<=2*1024*1024 and len(p.stderr)<=2*1024*1024)
 return p
def installed(pkg):
 check(re.fullmatch(PKG,pkg))
 p=run(['dpkg-query','-W','-f=${binary:Package}\t${Version}\t${db:Status-Abbrev}\n',pkg],10)
 if p.returncode!=0:return None
 rows=[]
 for line in p.stdout.splitlines():
  bits=line.split('\t')
  if len(bits)!=3 or not re.fullmatch(PKG,bits[0]) or not re.fullmatch(VER,bits[1]) or not re.fullmatch(r'[a-z?][a-z?][A-Z ]?',bits[2]):
   emit('LOOKUP_SHAPE',{'package':pkg,'rc':p.returncode,'fields':len(bits),'length':len(line),'recognized':False});return None
  actual,version,status=bits
  if status[:2]=='ii' and status[2:] in ('',' '):rows.append((actual,version))
 if ':' in pkg:
  name,arch=pkg.rsplit(':',1);rows=[q for q in rows if q[0]==pkg or q[0]==name and arch=='amd64']
 else:rows=[q for q in rows if q[0].split(':')[0]==pkg]
 if len(rows)!=1:
  emit('LOOKUP_SHAPE',{'package':pkg,'rc':p.returncode,'installed_matches':len(rows),'recognized':False});return None
 return rows[0][1]
def packages():
 p=run(['dpkg-query','-W','-f=${binary:Package}\t${Version}\t${db:Status-Abbrev}\n'],20);check(p.returncode==0)
 return hashlib.sha256(p.stdout.encode()).hexdigest()
def is_new(pkg):
 check(re.fullmatch(PKG,pkg))
 q=run(['dpkg-query','-W','-f=${binary:Package}\t${Version}\t${db:Status-Abbrev}\n',pkg],10)
 return q.returncode==1 and not q.stdout.strip()
def browser_hash():
 cmd="(find /ms-playwright -type f -print0 | sort -z | xargs -0 -r sha256sum && find /ms-playwright -type l -printf '%p\\t%l\\n' | sort && find /ms-playwright -type d -print | sort) | sha256sum"
 p=run(['bash','-o','pipefail','-c',cmd],120);check(p.returncode==0)
 h=p.stdout.split()[0];check(re.fullmatch('[a-f0-9]{64}',h));return h
def cache():
 return sorted((str(p.relative_to('/var/cache/apt/archives')),p.stat().st_size) for p in Path('/var/cache/apt/archives').glob('*.deb') if p.is_file() and not p.is_symlink())
def plan(text,stage):
 rows=[];rem=[];legacy_bad=0;tail_count=0;tail_empty=0;tail_dependency=0;tail_shortbreak=0
 token=r'[A-Za-z0-9][A-Za-z0-9._+:~\-]*(?:/[A-Za-z0-9][A-Za-z0-9._+:~\-]*)?'
 metadata=r'\s*(?:'+token+r'(?:, '+token+r')*\s+)?\[[a-z0-9][a-z0-9-]*\]'
 def shape(idx,line,why,pkg=None):
  msg={'stage':stage,'line':idx,'reason':why,'length':len(line),'slash':('/' in line),'square_pairs':line.count('['),'parentheses':line.count('('),'legacy_fullmatch':bool(re.fullmatch(r'Inst ('+PKG+r') (?:\[('+VER+r')\] )?\(('+VER+r')(?:\s.*)?\)',line))}
  if pkg is not None:msg['package']=pkg
  emit('PLAN_SHAPE',msg)
  raise RuntimeError('plan_shape')
 for idx,line in enumerate(text.splitlines(),1):
  if line.startswith('Inst '):
   legacy=bool(re.fullmatch(r'Inst ('+PKG+r') (?:\[('+VER+r')\] )?\(('+VER+r')(?:\s.*)?\)',line))
   if not legacy:legacy_bad+=1
   # apt Describe emits FullName, optional [CurrentVer], (CandidateVer RelStr).
   # RealInstall can append [pkg on pkg]; ShortBreaks can append [pkg ...] or [].
   m=re.match(r'^Inst ('+PKG+r') (?:\[('+VER+r')\] )?\(('+VER+r')(?=\s|\))',line)
   if not m:shape(idx,line,'install_prefix')
   pkg,old,new=m.groups();remaining=line[m.end():]
   if ')' not in remaining:shape(idx,line,'candidate_close',pkg)
   release,tail=remaining.split(')',1)
   if not re.fullmatch(metadata,release):shape(idx,line,'release_arch_shape',pkg)
   brackets=0
   while tail:
    part=re.match(r'^ \[([^\]]*)\]',tail)
    if not part:shape(idx,line,'trailing_unknown',pkg)
    value=part[1].strip();tail=tail[part.end():];brackets+=1
    if not value:tail_empty+=1
    elif re.fullmatch(PKG+r' on '+PKG,value):tail_dependency+=1
    elif re.fullmatch(PKG+r'(?: '+PKG+r')*',value):tail_shortbreak+=1
    else:shape(idx,line,'trailing_bracket_shape',pkg)
    if brackets>16:shape(idx,line,'trailing_bracket_bound',pkg)
   if brackets:tail_count+=1
   if old is not None:
    actual=installed(pkg)
    emit('INSTALLED_LOOKUP',{'stage':stage,'package':pkg,'apt_current':old,'dpkg_current':actual,'match':actual==old})
    if actual!=old:shape(idx,line,'installed_current_mismatch',pkg)
   rows.append({'package':pkg,'installed':old,'proposed':new})
  elif line.startswith('Remv '):
   m=re.match(r'Remv ('+PKG+r')(?:\s|$)',line)
   if not m:shape(idx,line,'remove_prefix')
   rem.append(m[1])
 check(len(rows)<=128 and len(rem)<=128 and len({v['package'] for v in rows})==len(rows) and len(set(rem))==len(rem))
 emit('PLAN_PARSE',{'stage':stage,'inst_rows':len(rows),'rem_rows':len(rem),'legacy_unrecognized':legacy_bad,'trailing_rows':tail_count,'trailing_empty':tail_empty,'trailing_dependency':tail_dependency,'trailing_shortbreak':tail_shortbreak,'unknown':0})
 return rows,rem
def top_exact(rows):
 for pkg,want in TOP.items():
  matches=[v['proposed'] for v in rows if v['package'].split(':')[0]==pkg]
  check(len(matches)<=1)
  if (matches[0] if matches else installed(pkg))!=want:return False
 return True
def diagnostics(p,stage):
 text=p.stdout+'\n'+p.stderr
 categories=[]
 for token,label in [('held broken packages','held_broken'),('Unable to locate package','package_missing'),('was not found','version_missing'),('NO_PUBKEY','signature_key'),('Hash Sum mismatch','hash_mismatch'),('Release file','release'),('certificate verification failed','tls'),('Temporary failure resolving','dns'),('not installable','not_installable'),('not going to be installed','not_selected'),('unmet dependencies','unmet_dependencies'),('Unable to correct problems','solver_unsatisfied')]:
  if token.lower() in text.lower():categories.append(label)
 reasons=[]
 # Extract only grammar-checked public dependency facts, never raw solver logs.
 for line in text.splitlines():
  m=re.fullmatch(r'\s*(?:('+PKG+r')\s*:\s*)?(Depends|PreDepends|Conflicts|Breaks):\s*('+PKG+r')(?:\s*\((=|>=|<=|>>|<<) ('+VER+r')\))?\s+but\s+(?:('+VER+r') is to be installed|it is not installable|it is not going to be installed)\s*',line)
  if m and len(reasons)<20:
   a,b,c,d,e,f=m.groups();reasons.append({'package':a,'relation':b,'dependency':c,'op':d,'required':e,'selected':f})
 emit('DIAGNOSTIC',{'stage':stage,'rc':p.returncode,'categories':categories,'dependency_reasons':reasons})
 return reasons

PLAN=root/'plan.json'
BEFORE=root/'before.json'
def inventory():
 q=run(['dpkg-query','-W','-f=${binary:Package}\t${Version}\t${Architecture}\t${Status}\n'],20)
 check(q.returncode==0)
 rows={}
 for line in q.stdout.splitlines():
  f=line.split('\t');check(len(f)==4)
  name,version,arch,status=f
  check(re.fullmatch(PKG,name) and re.fullmatch(r'[a-z-]+ [a-z-]+ [a-z-]+',status))
  if status.endswith(' installed'):
   check(re.fullmatch(VER,version) and re.fullmatch(r'[a-z0-9][a-z0-9-]*',arch) and name not in rows)
   rows[name]=[version,arch,status]
 return rows
def known_font_absence():
 name='fonts-urw-base35'
 q=run(['dpkg-query','-W','-f=${binary:Package}\t${Version}\t${Architecture}\t${db:Status-Abbrev}\t${Status}\n',name],10)
 exact=q.returncode==0 and q.stdout==name+'\t\t\tun \tunknown ok not-installed\n'
 entries=[x for x in Path('/var/lib/dpkg/status').read_text().split('\n\n') if re.search(r'^Package: '+re.escape(name)+r'$',x,re.M)]
 return exact and not entries
def plan_rows():
 rows,rem=plan(Path('/tmp/ez-apt-plan').read_text(),'locked_exact')
 check(len(rows)==30 and not rem and top_exact(rows))
 check(all(installed(q)==PANGO_OLD for q in PANGO_EXISTING))
 check(len([q for q in rows if q['package'].split(':')[0]==PANGO_NEW_DEP and q['proposed']==PANGO_OLD and q['installed'] is None])==1)
 check(all(q['installed'] is None and (known_font_absence() if q['package']=='fonts-urw-base35' else is_new(q['package'])) for q in rows))
 check(len([q for q in rows if q['package']=='fonts-urw-base35' and q['proposed']=='20200910-8'])==1)
 check(len({q['package'].split(':')[0] for q in rows})==30)
 return {q['package']:q['proposed'] for q in rows}
def expected_map():
 return json.loads(PLAN.read_text())
def before():
 root.mkdir(mode=0o700)
 BEFORE.write_text(json.dumps(inventory(),sort_keys=True))
 check(all(installed(q)==PANGO_OLD for q in PANGO_EXISTING))
 check(is_new(PANGO_NEW_DEP) and known_font_absence())
 print('EZ_WM_APT_BASE_PIN old3_exact=1 font_only_uninstalled=1')
def admit():
 check(inventory()==json.loads(BEFORE.read_text()))
 selected=plan_rows()
 if PLAN.exists():check(selected==expected_map())
 else:PLAN.write_text(json.dumps(selected,sort_keys=True))
 print('EZ_WM_APT_PLAN installs=30 existing_upgrades=0 removals=0')
def exact_args():
 wanted={**TOP,**{q:PANGO_OLD for q in PANGO_EXISTING},PANGO_NEW_DEP:PANGO_OLD}
 for q,v in expected_map().items():
  bare=q.split(':')[0]
  check(q==bare)
  if bare in wanted:check(wanted[bare]==v)
  wanted[bare]=v
 for q,v in sorted(wanted.items()): print(q+'='+v)
def cache_guard():
 wanted=expected_map()
 actual={}
 for f in sorted(Path('/tmp/ez-apt').glob('*.deb')):
  check(f.is_file() and not f.is_symlink())
  fields=[]
  for key in ('Package','Version','Architecture'):
   q=run(['dpkg-deb','-f',str(f),key],10);check(q.returncode==0);fields.append(q.stdout.strip())
  name,version,arch=fields
  check(name not in actual and re.fullmatch(PKG,name) and re.fullmatch(VER,version) and arch in ('amd64','all'))
  actual[name]=version
 check(actual==wanted and inventory()==json.loads(BEFORE.read_text()))
 print('EZ_WM_APT_CACHE debs=30')
def installed_guard():
 prior=json.loads(BEFORE.read_text())
 after=inventory()
 changed=[k for k,v in prior.items() if after.get(k)!=v]
 print('EZ_WM_APT_EXISTING_CHANGED count='+str(len(changed)))
 check(not changed)
 new={k:v[0] for k,v in after.items() if k not in prior}
 # Native dpkg may spell Multi-Arch packages :amd64; bind exact name and every version.
 normalized={k.split(':')[0]:v for k,v in new.items()}
 check(len(normalized)==len(new)==30 and normalized==expected_map())
 print('EZ_WM_APT_NEW_EXACT count=30')
if __name__=='__main__':
 check(len(sys.argv)==2)
 actions={'before':before,'admit':admit,'args':exact_args,'cache':cache_guard,'after':installed_guard}
 check(sys.argv[1] in actions)
 actions[sys.argv[1]]()
