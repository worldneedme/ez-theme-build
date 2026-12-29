self.addEventListener('install',e=>e.waitUntil(self.skipWaiting()));
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
 const r=e.request,u=new URL(r.url);
 if(u.origin===self.location.origin)return;
 e.respondWith((async()=>{
   if(r.url==='https://fixture.invalid/__ordinary_probe__'&&r.method==='GET'&&r.headers.get('x-fixture-probe')==='1')return new Response('ordinary-fixture-ok',{status:200});
   if(r.destination!==''||!['GET','POST','OPTIONS'].includes(r.method)||!['http:','https:'].includes(u.protocol))return Response.error();
   const meta={url:r.url,method:r.method,iv:r.headers.get('x-iv')||'',acr:r.headers.get('access-control-request-headers')||''};
   const out=await fetch('/__fixture_rpc',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(meta),credentials:'omit'});
   if(!out.ok)return Response.error();
   const v=await out.json();if(!v||!Number.isInteger(v.status))return Response.error();
   return new Response(v.status===204?null:v.body,{status:v.status,headers:v.headers});
 })().catch(()=>Response.error()));
});