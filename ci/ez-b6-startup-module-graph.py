"""Runner-only module graph pairing; diagnostic identity, not product bytes."""
from collections import Counter
import json,hashlib
from pathlib import Path
OBSERVER='$ROOT/src/utils/ezStartupObservation.js'
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def check(v,label):
 if not v:
  print('EZ_STARTUP_GRAPH_REJECT stage='+label,flush=True)
  raise RuntimeError()
def read_graph(path):
 check(path.is_file() and not path.is_symlink() and 0<path.stat().st_size<=32*1024*1024,'receipt')
 g=json.loads(path.read_text())
 check(set(g)=={'schema','vite','chunks','assets','modules','scopeQueries'} and g['schema']==1 and g['vite']=='7.3.8' and isinstance(g['modules'],dict),'schema')
 return g
def pairing(a,c,base,diag,changed):
 def index(items,key,stage):
  out={}
  for item in items:
   k=key(item)
   check(k not in out,stage)
   out[k]=item
  return out
 def chunk_key(x):
  return canonical([x['name'],x['facade'],x['entry'],x['dynamicEntry'],x['implicitEntry'],[m for m in x['modules'] if m!=OBSERVER]])
 def changed_module(m):return any(m==path or m.startswith(path+'?') for path in changed)
 am,cm=a['modules'],c['modules']
 check(type(a['scopeQueries']) is int and a['scopeQueries']>0 and a['scopeQueries']==c['scopeQueries'],'scoped_query_count')
 check(OBSERVER not in am and set(cm)==set(am)|{OBSERVER},'module_set')
 check(all(not cm[OBSERVER][key] for key in ('imports','dynamic','implicitlyBefore','implicitlyAfter')),'observer_leaf')
 added_module_edges=0
 for mod,v in am.items():
  z=cm[mod]
  extra=z['imports'].count(OBSERVER)
  check(extra<=1 and (extra==0 or changed_module(mod)),'module_observer_edge')
  check(v['imports']==[x for x in z['imports'] if x!=OBSERVER] and all(v[k]==z[k] for k in ('dynamic','implicitlyBefore','implicitlyAfter')),'module_edges')
  added_module_edges+=extra
 check(added_module_edges>0,'observer_referenced')
 ai=index(a['chunks'],chunk_key,'baseline_chunk_ambiguous');ci=index(c['chunks'],chunk_key,'diagnostic_chunk_ambiguous')
 check(set(ai)==set(ci) and all(ai[k]['modules'] for k in ai),'chunk_keyset')
 owner=[k for k,v in ci.items() if OBSERVER in v['modules']]
 check(len(owner)==1,'observer_chunk')
 check(sum(OBSERVER in v['modules'] for v in ai.values())==0,'baseline_observer')
 check(Counter(m for v in ai.values() for m in v['modules'])==Counter(m for v in ci.values() for m in v['modules'] if m!=OBSERVER),'module_multiplicity')
 af={v['file']:k for k,v in ai.items()};cf={v['file']:k for k,v in ci.items()}
 check(len(af)==len(ai) and len(cf)==len(ci),'chunk_path_unique')
 def mapped(xs,lookup,stage):
  check(all(x in lookup for x in xs),stage)
  return [lookup[x] for x in xs]
 added_chunk_edges=0
 for k,av in ai.items():
  cv=ci[k]
  aa=mapped(av['imports'],af,'baseline_import');cc=mapped(cv['imports'],cf,'diagnostic_import')
  if aa!=cc:
   check(owner[0] not in aa and cc.count(owner[0])==1 and [z for z in cc if z!=owner[0]]==aa and any(changed_module(m) for m in cv['modules']),'chunk_observer_edge')
   added_chunk_edges+=1
  for role in ('dynamic','implicit'):
   check(mapped(av[role],af,'baseline_chunk_edge')==mapped(cv[role],cf,'diagnostic_chunk_edge'),'chunk_edge')
 def css_key(x,chunks,byfile):
  owners=sorted(digest(json.loads(k)) for k,v in chunks.items() if x['file'] in v['css'])
  check(bool(owners or x['originals']),'css_owner_unknown')
  return canonical([x['names'],x['originals'],owners])
 aa=index(a['assets'],lambda x:x['file'],'baseline_asset_path');ca=index(c['assets'],lambda x:x['file'],'diagnostic_asset_path')
 acss=index([v for p,v in aa.items() if p.endswith('.css')],lambda x:css_key(x,ai,af),'baseline_css_ambiguous')
 ccss=index([v for p,v in ca.items() if p.endswith('.css')],lambda x:css_key(x,ci,cf),'diagnostic_css_ambiguous')
 check(set(acss)==set(ccss),'css_keyset')
 ap={v['file']:('compiled',digest(json.loads(k)),'js') for k,v in ai.items()}
 cp={v['file']:('compiled',digest(json.loads(k)),'js') for k,v in ci.items()}
 for k,v in acss.items():ap[v['file']]=('compiled',digest(json.loads(k)),'css')
 for k,v in ccss.items():cp[v['file']]=('compiled',digest(json.loads(k)),'css')
 check(len(ap)==len(ai)+len(acss) and len(cp)==len(ci)+len(ccss),'compiled_path_overlap')
 check(set(ap)<=set(base) and set(cp)<=set(diag),'compiled_on_disk')
 stable_a=set(base)-set(ap);stable_c=set(diag)-set(cp)
 check(stable_a==stable_c,'stable_paths')
 for p in stable_a:ap[p]=('stable',p);cp[p]=('stable',p)
 check(len(ap)==len(base) and len(cp)==len(diag) and len(set(ap.values()))==len(base) and len(set(cp.values()))==len(diag) and set(ap.values())==set(cp.values()),'complete_bijection')
 def asset_role(p,a,b):
  check(p in a and p in b,'stable_asset_missing')
  return a[p]['names']==b[p]['names'] and a[p]['originals']==b[p]['originals']
 other_a=set(aa)-{v['file'] for v in acss.values()};other_c=set(ca)-{v['file'] for v in ccss.values()}
 check(set(aa)<=set(base) and set(ca)<=set(diag),'asset_on_disk')
 check(other_a==other_c and all(asset_role(p,aa,ca) for p in other_a),'other_asset_roles')
 for k,av in ai.items():
  cv=ci[k]
  for role in ('referenced','css','assets'):
   check(mapped(av[role],ap,'baseline_asset_edge')==mapped(cv[role],cp,'diagnostic_asset_edge'),'asset_edge')
 outa={key:base[p] for p,key in ap.items()};outc={key:diag[p] for p,key in cp.items()}
 print('EZ_STARTUP_GRAPH_BIJECTION '+json.dumps({'modules_base':len(am),'modules_diag':len(cm),'observer_module':1,'scoped_query_count':a['scopeQueries'],'observer_module_edges':added_module_edges,'observer_chunk_edges':added_chunk_edges,'js_chunks':len(ai),'css_assets':len(acss),'stable_files':len(stable_a),'complete_paths':len(ap),'graph_identity_sha256':digest(sorted([list(v) for v in ap.values()])),'compiled_js_byte_equality_claimed':False,'pass':True},separators=(',',':')),flush=True)
 return outa,outc,ap,cp
def mapped_index(files,ids):
 raw=files['index.html'].read_bytes()
 for p in sorted(ids,key=len,reverse=True):
  k=ids[p]
  if k[0]=='compiled':raw=raw.replace(p.encode(),('DIAGNOSTIC/'+k[1]+'.'+k[2]).encode())
 return raw
