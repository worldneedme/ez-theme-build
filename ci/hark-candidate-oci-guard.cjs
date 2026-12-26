'use strict';
const a=require('node:assert/strict'),os=require('node:os'),fs=require('node:fs');
a(Object.entries(os.networkInterfaces()).every(([k,v])=>k==='lo'&&v.every(x=>x.internal)));
for(const k of ['ACTIONS_ID_TOKEN_REQUEST_URL','ACTIONS_ID_TOKEN_REQUEST_TOKEN','VERCEL_TOKEN','SOURCE_READ_KEY','SOURCE_WRITE_KEY'])a(!process.env[k]);
for(const s of ['/hark-auth/relay.sock','/hark-auth/token.sock'])a(fs.statSync(s).isSocket());
a(Number.isSafeInteger(Number(process.env.HARK_OIDC_EXPIRES_UTC_MS))&&Date.now()<Number(process.env.HARK_OIDC_EXPIRES_UTC_MS));
console.log('HARK_CANDIDATE_OCI_ISOLATION network_none=1 external_interfaces=0 issuer_env=0 sockets_only=1');
