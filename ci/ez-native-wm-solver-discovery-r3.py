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
root=Path('/tmp/ez-solver')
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
def main():
 check(key.is_file() and not key.is_symlink())
 root.mkdir(mode=0o700)
 sources.write_text('deb [signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] https://archive.ubuntu.com/ubuntu noble main universe\n'
 'deb [signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] https://archive.ubuntu.com/ubuntu noble-updates main universe\n'
 'deb [signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] https://security.ubuntu.com/ubuntu noble-security main universe\n')
 before=packages();browser=browser_hash();oldcache=cache()
 apt=['apt-get','-o','Dir::Etc::sourcelist='+str(sources),'-o','Dir::Etc::sourceparts=-','-o','Acquire::AllowInsecureRepositories=false','-o','APT::Get::AllowUnauthenticated=false']
 rc=1
 try:
  update=run(apt+['update'],180)
  emit('UPDATE',{'rc':update.returncode,'signed_sources':1})
  if update.returncode!=0:diagnostics(update,'signed_update');return 78
  exact=[k+'='+v for k,v in TOP.items()]
  simargs=apt+['-s','--no-install-recommends','--no-upgrade','install']
  first=run(simargs+exact)
  if first.returncode!=0:diagnostics(first,'top_exact_simulation');return 78
  rows,rem=plan(first.stdout,'top_exact');up=[q for q in rows if q['installed'] is not None]
  emit('FIRST_PLAN',{'installs':len(rows),'existing_upgrades':len(up),'removals':len(rem),'top_exact':top_exact(rows)})
  for q in up[:12]:emit('EXISTING_PROPOSED',q)
  observed={q['package'].split(':')[0]:(q['installed'],q['proposed']) for q in up}
  expect={q:(PANGO_OLD,PANGO_NEW) for q in PANGO_EXISTING}
  check(len(up)==3 and observed==expect and not rem and top_exact(rows))
  check(all(installed(q)==PANGO_OLD for q in PANGO_EXISTING) and is_new(PANGO_NEW_DEP))
  pins=[q+'='+PANGO_OLD for q in sorted(PANGO_EXISTING)]
  for q in sorted(PANGO_EXISTING):emit('EXPLICIT_PIN',{'package':q,'installed_version':PANGO_OLD})
  second=run(simargs+exact+pins)
  if second.returncode!=0:
   reasons=diagnostics(second,'installed_version_pins')
   emit('PIN_PLAN',{'rc':second.returncode,'solved':False,'install_performed':False})
   # Only the precise prior dependency conflict permits the new-dependency pin.
   required={q['dependency'].split(':')[0] for q in reasons if q['relation']=='Depends' and q['op']=='=' and q['required']==PANGO_NEW and q['selected']==PANGO_OLD}
   check(second.returncode==100 and required=={'libpango-1.0-0','libpangoft2-1.0-0'} and all(q['package'] is None or q['package'].split(':')[0]==PANGO_NEW_DEP for q in reasons))
  else:
   rows2,rem2=plan(second.stdout,'installed_pins')
   top2=top_exact(rows2)
   pins2=all(next((v['proposed'] for v in rows2 if v['package'].split(':')[0]==q),installed(q))==PANGO_OLD for q in PANGO_EXISTING)
   up2=[q for q in rows2 if q['installed'] is not None]
   emit('PIN_PLAN',{'rc':0,'installs':len(rows2),'existing_upgrades':len(up2),'removals':len(rem2),'top_exact':top2,'pin_exact':pins2,'solved':not up2 and not rem2 and top2 and pins2,'install_performed':False})
   check(not up2 and not rem2 and top2 and pins2)
  # This is a NEW package only, not a downgrade of an existing package.
  check(is_new(PANGO_NEW_DEP))
  emit('NEW_DEP_PIN',{'package':PANGO_NEW_DEP,'installed':None,'requested':PANGO_OLD,'simulation_only':True})
  third=run(simargs+exact+pins+[PANGO_NEW_DEP+'='+PANGO_OLD])
  if third.returncode!=0:
   diagnostics(third,'new_dependency_pin')
   emit('NEW_DEP_PLAN',{'rc':third.returncode,'solved':False,'install_performed':False})
   return 78
  rows3,rem3=plan(third.stdout,'new_dependency_pin')
  up3=[q for q in rows3 if q['installed'] is not None or not is_new(q['package'])]
  pin_exact=all(next((v['proposed'] for v in rows3 if v['package'].split(':')[0]==q),installed(q))==PANGO_OLD for q in PANGO_EXISTING)
  new_rows=[v for v in rows3 if v['package'].split(':')[0]==PANGO_NEW_DEP]
  new_exact=len(new_rows)==1 and new_rows[0]['installed'] is None and new_rows[0]['proposed']==PANGO_OLD
  top=top_exact(rows3)
  solved=not up3 and not rem3 and pin_exact and new_exact and top
  emit('NEW_DEP_PLAN',{'rc':0,'installs':len(rows3),'existing_upgrades':len(up3),'removals':len(rem3),'top_exact':top,'pin_exact':pin_exact,'new_pin_exact':new_exact,'solved':solved,'install_performed':False})
  for q in up3[:12]:emit('PIN_REMAINING_UPGRADE',q)
  rc=0 if solved else 78
  return rc
 finally:
  pkg_equal=packages()==before;browser_equal=browser_hash()==browser;cache_equal=cache()==oldcache
  emit('READONLY',{'packages_exact':pkg_equal,'browser_tree_exact':browser_equal,'deb_cache_exact':cache_equal,'actual_deb_download':0,'install_performed':False,'product_pass':0})
  check(pkg_equal and browser_equal and cache_equal)
if __name__=='__main__':
 try:sys.exit(main())
 except Exception as e:emit('FAIL',{'class':type(e).__name__,'product_pass':0});sys.exit(78)
