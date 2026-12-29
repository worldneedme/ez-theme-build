'use strict';
const fs=require('node:fs');const crypto=require('node:crypto');
const [op,aadPath,inPath,outPath]=process.argv.slice(2);
const fail=()=>{console.error('EZ_WK_SPLIT_CRYPTO_FAIL no_values=1');process.exitCode=78};
let key,input,plain,out;
try{
 if(!['encrypt','decrypt'].includes(op)||!/^([a-f0-9]{64})$/.test(process.env.TRANSFER_KEY||''))throw Error();
 key=Buffer.from(process.env.TRANSFER_KEY,'hex');delete process.env.TRANSFER_KEY;
 const read=(path,max)=>{const s=fs.lstatSync(path);if(!s.isFile()||s.isSymbolicLink()||s.size<1||s.size>max)throw Error();return fs.readFileSync(path)};
 const aad=read(aadPath,4096);input=read(inPath,128*1024*1024+28);
 if(op==='encrypt'){
  if(input.length>128*1024*1024)throw Error();
  const nonce=crypto.randomBytes(12),cipher=crypto.createCipheriv('aes-256-gcm',key,nonce);cipher.setAAD(aad);
  const content=Buffer.concat([cipher.update(input),cipher.final()]);out=Buffer.concat([nonce,cipher.getAuthTag(),content]);fs.writeFileSync(outPath,out,{mode:0o600,flag:'wx'});
 }else{
  if(input.length<=28)throw Error();
  const decipher=crypto.createDecipheriv('aes-256-gcm',key,input.subarray(0,12));decipher.setAAD(aad);decipher.setAuthTag(input.subarray(12,28));
  // Nothing written until authentication succeeds.
  plain=Buffer.concat([decipher.update(input.subarray(28)),decipher.final()]);if(plain.length>128*1024*1024)throw Error();fs.writeFileSync(outPath,plain,{mode:0o600,flag:'wx'});
 }
 console.log('EZ_WK_SPLIT_CRYPTO_OK mode='+op+' authenticated=1 no_values=1');
}catch{fail()}finally{for(const b of [key,input,plain,out])if(Buffer.isBuffer(b))b.fill(0);}
