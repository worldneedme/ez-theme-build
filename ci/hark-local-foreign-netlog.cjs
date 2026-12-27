'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const file='/tmp/hark-local-foreign-netlog.json';
function consume(HOST){
 let summary={rawExport:0,deleted:false,bytes:0,events:0,tunnelRows:{},initiatorRows:{},clipped:false};
 try{
  const s=fs.statSync(file);summary.bytes=s.size;assert(s.isFile()&&s.size>0&&s.size<=16*1024*1024);
  const d=JSON.parse(fs.readFileSync(file,'utf8'));assert(Array.isArray(d.events)&&d.events.length<=300000);
  summary.events=d.events.length;
  const eventNames=Object.fromEntries(Object.entries(d.constants.logEventTypes).map(([k,v])=>[v,k]));
  const category=(h)=>{
   if(h===HOST)return 'candidate';if(h==='ez1105-hark-demo.vercel.app')return 'fixed_demo';if(h==='v1.wonderx.link')return 'production_api';if(['127.0.0.1','localhost','[::1]'].includes(h))return 'loopback';if(h==='ipwho.is')return 'ipwho';if(h==='crisp.chat'||h.endsWith('.crisp.chat'))return 'crisp';if(['google.com','gstatic.com','googleapis.com','recaptcha.net'].some(x=>h===x||h.endsWith('.'+x)))return 'google_public';return 'other';
  };
  function add(o,k){o[k]=(o[k]||0)+1}
  const strings=(x,out)=>{if(typeof x==='string'){out.push(x);return}if(Array.isArray(x))for(const y of x)strings(y,out);else if(x&&typeof x==='object')for(const y of Object.values(x))strings(y,out)};
  for(const e of d.events){
   const n=eventNames[e.type],p=e.params||{};let h=[];
   if(n==='HTTP_TRANSACTION_TUNNEL_SEND_REQUEST'||n==='HTTP_TRANSACTION_SEND_TUNNEL_HEADERS'){
    const vals=[];strings(p,vals);for(const v of vals){const m=v.match(/\bCONNECT ([a-z0-9.\-:\[\]]+):([0-9]+) HTTP\/1\.[01]/i);if(m)h.push(category(m[1].toLowerCase()));}for(const k of new Set(h))add(summary.tunnelRows,k);
   }
   if(['URL_REQUEST_START_JOB','HTTP_STREAM_JOB_CONTROLLER','HTTP_STREAM_JOB','PRECONNECT','HTTP_STREAM_REQUEST'].includes(n)){
    const vals=[];strings(p,vals);let found=new Set;for(const v of vals){try{const u=new URL(v);if(u.protocol==='http:'||u.protocol==='https:')found.add(category(u.hostname));}catch{}}
    const key=n==='URL_REQUEST_START_JOB'?'url_request':n==='PRECONNECT'?'preconnect':'stream';for(const k of found)add(summary.initiatorRows,key+'_'+k);
   }
  }
 }finally{if(fs.existsSync(file))fs.unlinkSync(file);summary.deleted=!fs.existsSync(file);console.log('HARK_LOCAL_FOREIGN_NETLOG '+JSON.stringify(summary))}
}
module.exports={consume};
