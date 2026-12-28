// One actual WebKit/390/light layout diagnosis only; not a product verdict.
const S='.winter-paper-accumulation';
const Q='.winter-snow-origin.is-active.is-christmas';
const IDS=['card','bank','cabin','tree','sleigh','snowman','accumulation','upper','lower','anchor','board','cardParent'];
const GATED=IDS.slice(0,6);
function install(){
 // Observe actual DOM mutation + actual pointer events. Never write product
 // state, invoke handlers, alter clocks or set/debug accumulation.
 const E=window.__snowAccumEvidence={phases:[],inputs:[],mount:null,last:null};
 let previous=null;
 const sample=()=>{
  const el=document.querySelector('.winter-paper-accumulation');
  if(!el){previous=null;return;}
  const phase=el.getAttribute('data-snow-phase'),upper=el.querySelector('.snowcap-upper');
  if(!phase||!upper)return;
  const tr=getComputedStyle(upper).transform;
  if(tr==='none')return;
  const thickness=new DOMMatrixReadOnly(tr).m22*5.2,level=(thickness-1.4)/3.8,time=performance.now();
  if(!Number.isFinite(level))return;
  if(!E.mount)E.mount={phase,level,time};
  if(phase!==previous){previous=phase;if(E.phases.length<80)E.phases.push({phase,level,time});}
  E.last={phase,level,time};
 };
 new MutationObserver(sample).observe(document,{subtree:true,childList:true,attributes:true,attributeFilter:['data-snow-phase','data-snow-paused']});
 for(const k of ['pointerdown','pointerup','pointercancel']){
  document.addEventListener(k,e=>{
   if(E.inputs.length<100)E.inputs.push({kind:k,trusted:e.isTrusted,ptype:e.pointerType,time:performance.now(),x:e.clientX,y:e.clientY});
  },{capture:true,passive:true});
 }
}

async function frozen(page,label){
 return await page.evaluate(label=>{
  const origin=document.querySelector('.winter-snow-origin.is-active.is-christmas');
  const card=document.querySelector('.dashboard-container .welcome-card');
  const bank=origin?.querySelector('.winter-snow-ridge');
  const layer=origin?.querySelector('.winter-paper-accumulation');
  const board=origin?.closest('.main-board')||document.querySelector('.main-board');
  if(!origin||!card||!bank||!layer||!board)throw Error('layout diagnostic nodes missing');
  const nodes={card,bank,cabin:origin.querySelector('img.winter-paper-art.winter-scene-cabin'),
   tree:origin.querySelector('img.winter-paper-art.winter-scene-tree'),sleigh:origin.querySelector('img.winter-paper-art.winter-scene-sleigh'),
   snowman:origin.querySelector('img.winter-paper-art.winter-scene-snowman'),accumulation:layer,upper:layer.querySelector('.snowcap-upper'),
   lower:layer.querySelector('.snowcap-lower'),anchor:origin.closest('.winter-snow-anchor')||origin,board,cardParent:card.parentElement};
  const rect=n=>{const r=n.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};
  const c=rect(card);
  const finite=(v)=>Number.isFinite(v)?v:null;
  const transform=style=>{
   const m=new DOMMatrixReadOnly(style.transform==='none'?'matrix(1,0,0,1,0,0)':style.transform);
   return [m.m11,m.m12,m.m21,m.m22,m.m41,m.m42].map(finite);
  };
  const individual=raw=>typeof raw!=='string'||raw==='none'?[]:(raw.match(/-?(?:\d*\.)?\d+(?:e[+-]?\d+)?/gi)||[]).slice(0,3).map(v=>finite(Number(v)));
  const rs={};
  for(const [k,n] of Object.entries(nodes)){
   if(!n)throw Error('layout diagnostic named node missing');
   const cs=getComputedStyle(n),r=rect(n);
   const anim=n.getAnimations().slice(0,8).map(a=>({play:a.playState,time:finite(Number(a.currentTime)),duration:finite(Number(a.effect?.getTiming().duration))}));
   rs[k]={rect:r,relative:[r[0]-c[0],r[1]-c[1],r[2],r[3]],matrix:transform(cs),
     translate:individual(cs.translate),scale:individual(cs.scale),opacity:Number(cs.opacity),
     enterClass:/(?:^|\s)[^\s]*(?:enter|initial|appear|mount|transition)[^\s]*/i.test(n.className?.baseVal??n.className??''),
     running:anim.filter(a=>a.play==='running'||a.play==='pending').length,animations:anim};
  }
  return {label,engine:'webkit',width:innerWidth,height:innerHeight,theme:document.documentElement.classList.contains('dark-theme')?'dark':'light',
   t:performance.now(),scrollY:window.scrollY,visibility:document.visibilityState,hidden:document.hidden,
   themeSwitch:document.body.classList.contains('theme-switching'),routeEnter:board.classList.contains('page-transition-enter-active'),
   phase:layer.getAttribute('data-snow-phase'),paused:layer.getAttribute('data-snow-paused'),
   thickness:new DOMMatrixReadOnly(getComputedStyle(nodes.upper).transform).m22*5.2,alpha:Number(getComputedStyle(layer.querySelector('.snowcap-alpha')).opacity),nodes:rs};
 },label);
}
function differences(a,b){
 const nodes={};
 for(const id of IDS){
  const p=a.nodes[id],q=b.nodes[id];
  nodes[id]={absolute:q.rect.map((v,i)=>v-p.rect[i]),relative:q.relative.map((v,i)=>v-p.relative[i])};
 }
 const maxAbs=Math.max(...GATED.flatMap(k=>nodes[k].absolute.map(Math.abs)));
 const maxRelative=Math.max(...GATED.flatMap(k=>nodes[k].relative.map(Math.abs)));
 return {from:a.label,to:b.label,originalMaxAbsolute:maxAbs,maxRelative,originalThresholdPass:maxAbs<=.25,nodes};
}
async function run(br,base,engine,open,winterDiag,paperGeometrySettled){
 if(engine!=='webkit')throw Error('expected exact single WebKit diagnostic');
 winterDiag.stage('accumulation',{engine,width:390,theme:'light'});
 const [ctx,page]=await open(br,base,{fixtureEntrySearch:'christmas=1',fixtureInitialTheme:'light',fixtureAccumulationObserver:true,viewport:{width:390,height:844},hasTouch:true,isMobile:true,deviceScaleFactor:1,colorScheme:'light',reducedMotion:'no-preference'},true);
 let point='initial';
 try{
  await page.locator(S).waitFor({state:'visible',timeout:10000});
  await page.waitForFunction(()=>window.__snowAccumEvidence?.mount&&window.__snowAccumEvidence?.last);
  const init=await frozen(page,'initial');console.log('HARK_LAYOUT_FRAME '+JSON.stringify(init));
  const cr=init.nodes.card.rect,x=Math.ceil(cr[0]+cr[2]*.4),endX=Math.floor(cr[0]+cr[2]*.6),y=Math.floor(cr[1]-8);
  await page.screenshot({clip:{x,y,width:endX-x,height:15},animations:'allow'});
  // No forced route rescan or synthetic time; use the pre-existing natural
  // paper pose check, then require actual entrance animation settled.
  point='natural_pose';await page.waitForFunction(paperGeometrySettled,undefined,{timeout:7000});
  point='entrance_settled';await page.waitForFunction(()=>{
   const c=document.querySelector('.dashboard-container .welcome-card');
   const b=document.querySelector('.main-board');
   return c&&b&&!b.classList.contains('page-transition-enter-active')&&!document.body.classList.contains('theme-switching')&&
     [c,b].every(el=>!el.getAnimations().some(a=>a.playState==='running'||a.playState==='pending'));
  },undefined,{timeout:7000});
  const settled=await frozen(page,'settled');console.log('HARK_LAYOUT_FRAME '+JSON.stringify(settled));
  point='middle';await page.waitForFunction(s=>{const u=document.querySelector(s+' .snowcap-upper');return u&&new DOMMatrixReadOnly(getComputedStyle(u).transform).m22*5.2>=3.10},S,{timeout:18000});
  const middle=await frozen(page,'middle');console.log('HARK_LAYOUT_FRAME '+JSON.stringify(middle));
  point='full';await page.waitForFunction(s=>{const e=document.querySelector(s),u=e?.querySelector('.snowcap-upper');return e?.getAttribute('data-snow-phase')==='full'&&u&&new DOMMatrixReadOnly(getComputedStyle(u).transform).m22*5.2>=5.15},S,{timeout:30000});
  const full=await frozen(page,'full');console.log('HARK_LAYOUT_FRAME '+JSON.stringify(full));
  const checks=[differences(init,settled),differences(init,middle),differences(settled,middle),differences(init,full),differences(settled,full)];
  for(const c of checks)console.log('HARK_LAYOUT_DELTA '+JSON.stringify(c));
  // Original comparator remains unchanged. The stable comparator is
  // evidence to interpret it, not permission to discard initial failure.
  console.log('HARK_LAYOUT_RESULT '+JSON.stringify({originalMiddlePass:checks[1].originalThresholdPass,originalFullPass:checks[3].originalThresholdPass,settledMiddlePass:checks[2].originalThresholdPass,settledFullPass:checks[4].originalThresholdPass,growthMs:full.t-(await page.evaluate(()=>window.__snowAccumEvidence.mount.time)),diagnosticOnly:true}));
  point='original_threshold';if(!checks[1].originalThresholdPass||!checks[3].originalThresholdPass){const e=Error('original_layout_moved');e.name='AssertionError';throw e;}
 }catch(e){console.log('HARK_LAYOUT_FAILURE '+JSON.stringify({point,exception:['Error','TimeoutError','AssertionError','TypeError','ReferenceError'].includes(e?.name)?e.name:'other'}));throw e;}
 finally{await ctx.close();}
}
module.exports={install,run};
