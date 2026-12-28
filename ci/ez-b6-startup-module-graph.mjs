// Read-only build-output metadata; never mutates bundle or writes inside dist.
import fs from 'node:fs'
import path from 'node:path'
import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'
async function main(){
const root=fs.realpathSync(process.cwd()).replaceAll('\\','/')
const [outDir,receipt,scope]=process.argv.slice(2)
if(!/^[a-f0-9]{8}$/.test(scope||''))throw Error('invalid-scope')
let scopeQueries=0
if (!outDir || !receipt || !path.isAbsolute(outDir) || !path.isAbsolute(receipt) || receipt.startsWith(outDir+path.sep) || fs.existsSync(receipt)) throw Error('invalid-target')
const req=createRequire(path.join(root,'package.json'))
const {build,version}=await import(pathToFileURL(req.resolve('vite')).href)
if(version!=='7.3.8')throw Error('unexpected-version')
function canon(id){
 if(typeof id!=='string'||id.length>8192)throw Error('invalid-id')
 let s=id.replaceAll('\\','/').split(root+'/').join('$ROOT/')
 // Pinned plugin-vue scoped query, not arbitrary hash normalization.
 if(s.startsWith('src/views/dashboard/Dashboard.vue?'))s='$ROOT/'+s
 const isDashboardScoped=/^\$ROOT\/src\/views\/dashboard\/Dashboard\.vue\?vue&type=(?:style|template)(?:&|$)/.test(s)&&s.includes('&scoped=')
 if(isDashboardScoped){
  const value=[...s.matchAll(/&scoped=([^&]+)/g)]
  if(value.length!==1||value[0][1]!==scope)throw Error('unknown-scoped-query')
  s=s.replace('&scoped='+scope,'&scoped=DIAGNOSTIC-SCOPE');scopeQueries++
 }else if(s.includes(scope))throw Error('unexpected-scope-id')
 if(s.includes(root)||/(?:^|\0|file:\/\/|[=:"'])\/(?!\/)/.test(s)||/(?:^|\0)[A-Za-z]:\//.test(s)||/\/(?:home|tmp|Users|runner|workspace)\//.test(s))throw Error('unbound-id')
 return s
}
const ids=x=>Array.from(x||[],canon)
const names=x=>Array.from(x||[],v=>{if(typeof v!=='string'||v.length>1024||v.includes('\\'))throw Error('invalid-name');return v})
const sorted=x=>[...x].sort()
let done=0
const observer={name:'ez-readonly-module-graph-diagnostic',apply:'build',enforce:'post',writeBundle(_opts,bundle){
 if(++done!==1)throw Error('multiple-bundles')
 const chunks=[],assets=[],modules=Object.create(null)
 for(const [file,o] of Object.entries(bundle)){
  if(file!==o.fileName||file.startsWith('/')||file.includes('..')||file.includes('\\'))throw Error('invalid-file')
  if(o.type==='chunk'){
   const ms=sorted(ids(o.moduleIds)); const mk=sorted(ids(Object.keys(o.modules)))
   if(JSON.stringify(ms)!==JSON.stringify(mk)||new Set(ms).size!==ms.length)throw Error('module-set')
   for(const raw of o.moduleIds){
    const info=this.getModuleInfo(raw);if(!info||info.isExternal)throw Error('unknown-module')
    const id=canon(raw),rec={imports:ids(info.importedIds),dynamic:ids(info.dynamicallyImportedIds),implicitlyBefore:ids(info.implicitlyLoadedBefore),implicitlyAfter:ids(info.implicitlyLoadedAfterOneOf)}
    if(modules[id]&&JSON.stringify(modules[id])!==JSON.stringify(rec))throw Error('duplicate-module')
    modules[id]=rec
   }
   chunks.push({file,name:o.name,facade:o.facadeModuleId===null?null:canon(o.facadeModuleId),entry:o.isEntry,dynamicEntry:o.isDynamicEntry,implicitEntry:o.isImplicitEntry,modules:ms,imports:names(o.imports),dynamic:names(o.dynamicImports),implicit:names(o.implicitlyLoadedBefore),referenced:names(o.referencedFiles),css:sorted(names(o.viteMetadata?.importedCss)),assets:sorted(names(o.viteMetadata?.importedAssets))})
  }else if(o.type==='asset')assets.push({file,names:sorted(names(o.names)),originals:sorted(ids(o.originalFileNames))})
  else throw Error('unknown-output')
 }
 const value=JSON.stringify({schema:1,vite:version,chunks,assets,modules,scopeQueries})
 if(value.length>32*1024*1024)throw Error('too-large')
 fs.writeFileSync(receipt,value,{flag:'wx',mode:0o600})
}}
await build({configFile:path.join(root,'vite.config.js'),plugins:[observer],build:{outDir}})
if(done!==1||!fs.existsSync(receipt))throw Error('missing-receipt')
}
try{await main()}catch(e){const known=new Set(['invalid-target','invalid-scope','unknown-scoped-query','unexpected-scope-id','unexpected-version','invalid-id','unbound-id','invalid-name','multiple-bundles','invalid-file','module-set','unknown-module','duplicate-module','unknown-output','too-large','missing-receipt']);console.log('EZ_STARTUP_GRAPH_COLLECTOR_FAIL phase='+(known.has(e?.message)?e.message:'build-or-plugin'));process.exitCode=78}
