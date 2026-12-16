'use strict';
const fs=require('node:fs');
const {constants:C}=fs;
const fields=['stage','engine','width','theme','target_ms','previous_ms','actual_ms','deadline_ms','attempt','exception','cause'];
const list={
 stage:new Set(['setup','browser_launch','geometry','geometry_rescan','auth_initial','auth_submit','auth_dashboard_url','auth_dashboard_dom','auth_notice','star_snow','breakpoints','real_input','timed_sample','wide_press','popup_scope','popup_scroll','done']),
 engine:new Set(['chromium','webkit']),
 theme:new Set(['light','dark']),
 exception:new Set(['none','Error','TimeoutError','AssertionError','TypeError','ReferenceError','unknown']),
 cause:new Set(['none','renderer_crash','target_closed','deadline','frame_deadline','frame_sampling','assertion','unknown'])
};
const numberBounds={width:[240,4096],target_ms:[0,10000],previous_ms:[0,10000],actual_ms:[0,10000],deadline_ms:[0,60000],attempt:[1,3]};
const missing=Object.freeze({stage:'setup',exception:'unknown',cause:'unknown'});
function normalize(x){
 const out={};
 if(!x||typeof x!=='object'||Array.isArray(x))return out;
 for(const k of fields){
   if(!Object.hasOwn(x,k))continue;
   const v=x[k];
   if(list[k]?.has(v)){out[k]=v;continue;}
   const bound=numberBounds[k];
   if(bound&&typeof v==='number'&&Number.isFinite(v)&&v>=bound[0]&&v<=bound[1])out[k]=Math.round(v);
 }
 return out;
}
const line=x=>'HARK_WINTER_DIAG '+JSON.stringify(normalize(x));
let state={stage:'setup'}, scope=state, parent={engine:null,width:null,theme:null};
function stage(name,detail={}){
 scope={stage:name,engine:detail.engine??parent.engine,width:detail.width,theme:detail.theme,deadline_ms:detail.deadline_ms};
 state=normalize(scope); parent=state;
}
function substage(name,deadline){
 state=normalize({...scope,stage:name,deadline_ms:deadline});
}
function restore(){state=normalize(scope);}
function frame(target,attempt,miss){
 let observation={};
 if(typeof miss==='string'&&miss.length<=160&&miss.startsWith('{')){
   try{const x=JSON.parse(miss);if(x&&typeof x==='object'&&!Array.isArray(x))observation={previous_ms:x.previous,actual_ms:x.actual};}catch{}
 }
 state=normalize({...scope,stage:'timed_sample',target_ms:target,deadline_ms:2500,attempt,...observation,
    cause:miss==='frame deadline'?'frame_deadline':(miss?'frame_sampling':'none')});
}
function classify(error){
 const n=error?.name, m=typeof error?.message==='string'?error.message:'';
 const exception=list.exception.has(n)&&n!=='none'?n:'unknown';
 const cause=m.includes('Navigation failed because page crashed!')?'renderer_crash':
   m.includes('Target page, context or browser has been closed')?'target_closed':
   state.cause==='frame_deadline'||state.cause==='frame_sampling'?state.cause:
   exception==='TimeoutError'?'deadline':exception==='AssertionError'?'assertion':'unknown';
 return {exception,cause};
}
function capture(error){
 const file=process.env.HARK_WINTER_DIAGNOSTIC_FILE;
 if(!file)return;
 try{fs.writeFileSync(file,line({...state,...classify(error)})+'\n',{mode:0o600,flag:'wx'});}catch{}
}
function validatedFile(file){
 let fd;
 try {
   fd=fs.openSync(file,C.O_RDONLY|C.O_NOFOLLOW);
   const st=fs.fstatSync(fd);
   if(!st.isFile()||st.size>512||st.size<=0)return line(missing);
   const b=Buffer.alloc(513), n=fs.readSync(fd,b,0,513,0);
   if(n!==st.size||n>512)return line(missing);
   const raw=b.subarray(0,n).toString('utf8');
   if(!raw.startsWith('HARK_WINTER_DIAG ')||!raw.endsWith('\n'))return line(missing);
   const decoded=JSON.parse(raw.slice('HARK_WINTER_DIAG '.length,-1));
   const safe=normalize(decoded);
   if(!safe.stage||!safe.exception||!safe.cause||line(safe)+'\n'!==raw)return line(missing);
   return line(safe);
 } catch{return line(missing);} finally{if(fd!==undefined)try{fs.closeSync(fd)}catch{}}
}
if(require.main===module)process.stdout.write(validatedFile(process.argv[2])+'\n');
module.exports={stage,substage,restore,frame,capture,validatedFile,normalize,line};
