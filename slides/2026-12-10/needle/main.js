import {$,L,lang,data,design,track,titles,durations,renderScene,drawLab,surfaceLabel} from './scenes.js?v=1223n';
import {clamp,standard,surfaces,strategies,evaluate,optimize} from './engine.mjs';
const qs=new URLSearchParams(location.search);
let zh=qs.get('lang')!=='en',index=0,seconds=0,play=false;
const total=durations.reduce((x,y)=>x+y,0),fmt=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
const state={record:true,k:17,c:structuredClone(data.test[17]),trace:null,t:0,zoom:1,yaw:.34,pitch:.35,rigid:false,fixed:false,playing:true};
let fetchID=0;
function localize(){
 lang(zh);document.documentElement.lang=zh?'zh':'en';document.title=L('Zero Gripper · One needle pass','Zero Gripper · 一针穿过');
 $('lang').textContent=L('中文','EN');$('movie').href='./assets/needle/needle-'+L('en','zh')+'.mp4';$('data').textContent=L('Data + CAD ↓','数据与模型 ↓');
 $('chapters').replaceChildren();
 const labels=zh?['任务','撞布','偏针','指垫','搜索','换针','结果','三点复查','改版','模拟器']:['Task','Collision','Slip','Pad','Search','Trials','Results','Sites','Revision','Simulator'];
 labels.forEach((label,i)=>{const b=document.createElement('button');b.textContent=label;b.onclick=()=>jump(i,true);b.title=titles()[i]||label;$('chapters').append(b)});
 $('room').textContent=L('NEEDLE LAB  /  10','交互实验室  /  10');$('heading').textContent=L('Choose a needle, a seam and a grasp.','换一根针，换一处接缝。');
 $('recorded').textContent=L('Dynamics replay','动力学回放');$('model').textContent=L('Try a design','简化模型');
 $('reset').textContent=L('Reset view','视角复位');
 $('seek').max=total;
}
function setPlay(){
 $('play').textContent=play?L('Pause','暂停'):L('Play','播放');
 $('start').textContent=state.playing?L('Pause','暂停'):L('Play','播放')
}
function paint(){
 if(index===9){drawLab(state);$('pos').value=state.t;return}
 renderScene(index,seconds/durations[index],zh);
 const t=durations.slice(0,index).reduce((x,y)=>x+y,0)+seconds;
 $('seek').value=t;$('time').textContent=fmt(t)+' / '+fmt(total)
}
const code=()=>index===9?'#10/'+state.k+(state.rigid===2?'/revised':state.rigid?'/locked':''):'#'+(index+1);
function mark(){
 $('story').hidden=index===9;$('lab').hidden=index!==9;
 [...$('chapters').children].forEach((b,i)=>b.classList.toggle('active',i===index));
 $('prev').disabled=!index;$('next').disabled=index===9;
 if(index!==9)$('film').setAttribute('aria-label',titles()[index]);
 history.replaceState(null,'',code());setPlay()
}
function jump(n,auto=false){
 index=clamp(n,0,9);seconds=0;play=auto;
 if(index===9){state.t=0;state.playing=true;options()}
 mark();paint()
}
function readHash(){
 const [n,k,kind]=location.hash.slice(1).split('/');
 if(+n===10){state.k=clamp(Math.trunc(+k||0),0,35);if(k===undefined)state.k=17;state.rigid=kind==='revised'?2:kind==='locked'?1:0}
 jump((parseInt(n)||1)-1,qs.get('pause')!=='1');if(!play&&index<9){seconds=durations[index];paint()}
}
function select(label,id,values,k,fn){
 const row=document.createElement('label');row.append(label);
 const el=document.createElement('select');el.id=id;
 values.forEach((v,i)=>el.add(new Option(v,i)));el.value=k;
 el.onchange=()=>fn(+el.value);row.append(el);$('options').append(row)
}
function slider(label,id,min,max,step,value,unit,fn){
 const row=document.createElement('label'),val=document.createElement('span');row.append(label);
 const el=document.createElement('input');Object.assign(el,{id,type:'range',min,max,step,value});
 val.textContent=value+unit;el.oninput=()=>{val.textContent=el.value+unit;fn(+el.value);model()};
 row.append(el,val);$('options').append(row)
}
const reason=k=>({
 'tip off path':L('Tip left the path','针尖偏离轨迹'),'off target':L('Outside tolerance','出入点超差'),'lost grip':L('Grip lost','失去夹持'),'excess penetration':L('Contact penetration limit','接触穿透超限'),'cloth contact':L('Jaw touched the surface','夹爪碰到表面'),
 collision:L('Collision risk','可能碰撞'),slip:L('Slip risk','可能滑动'),strain:L('High pad compression','指垫压缩过大'),error:L('High deflection','预测偏移过大'),miss:L('No contact','没有接触')
})[k]||k;
const mm=n=>n===null?'—':n.toFixed(2)+' mm';
function read(ok,headline,lines){
 $('readout').innerHTML='<b class="'+(ok?'good':'')+'">'+headline+'</b><br>'+lines.join('<br>')
}
async function load(){
 const id=++fetchID;state.trace=null;state.playing=true;state.t=0;state.c=structuredClone(data.test[state.k]);history.replaceState(null,'',code());setPlay();
 $('readout').textContent=L('Loading replay…','读取回放中…');
 let f;try{f=await track(state.k,state.rigid)}catch(e){if(id===fetchID)$('readout').textContent=L('Reload the page to retry.','请刷新重试。');return}
 if(id!==fetchID)return;
 state.trace=f;const r=f.r;
 read(r.success,r.success?L('Pass completed','完成一次穿针'):reason(r.reason),[
 L('Peak tip error ','最大针尖偏差 ')+mm(r.peak),
 L('Entry / exit ','进针 / 出针 ')+mm(r.entry)+' / '+mm(r.exit),
 L('Grip angles ','夹持点距针尖 ')+r.g1[0].toFixed(1)+'° / '+r.g2[0].toFixed(1)+'°',
 L('Handoff ','交接角 ')+r.mid.toFixed(1)+'°　·　'+L('Pad error ','垫片偏角 ')+r.skew+'°',
 L('4 N per jaw  ·  Load ','每侧 4 N　·　阻力 ')+r.load+' N'
 ]);paint()
}
function model(){
 state.design=state.rigid?{...design,limit:0}:design;
 const {design:d,c}=state,h=strategies(c)[0];
 const q=state.trial=state.fixed?{...evaluate(d,c,h,c.env),h,i:0}:optimize(d,c,c.env);
 read(q.pass,q.pass?L('Screen passed','通过简化筛选'):reason(q.reason),[
 L('Predicted deflection ','预测偏移 ')+mm(q.error)+'　·　'+L('Gap ','净空 ')+mm(q.clear),
 L('Friction demand / capacity ','摩擦需求 / 容量 ')+q.util.toFixed(2)+'　·　'+L('Grip ','抓法 ')+(q.i+1),
 L('Pad rotation ','垫片转角 ')+(q.a?.beta||0).toFixed(2)+'° / '+(q.b?.beta||0).toFixed(2)+'°'
 ]);paint()
}
function options(){
 $('recorded').classList.toggle('active',state.record);$('model').classList.toggle('active',!state.record);$('options').replaceChildren();
 const needles=data.test.filter((c,i)=>i%6===0);
 const change=k=>{state.k=k;if(state.record)load();else{const env=state.c.env;state.c={...data.test[k],env};model()}};
 select(L('Needle','针形'),'needle',needles.map(c=>'R'+c.r+' · '+c.arc+'° · Ø'+c.dia+' mm'),Math.floor(state.k/6),v=>change(6*v+state.k%6));
 select(L('Surface','接缝'),'surface',surfaces.map((s,i)=>(s.domain==='cloth'?L('Cloth','衣料'):L('Phantom','仿体'))+' · '+surfaceLabel(i)),state.k%6,v=>change(6*Math.floor(state.k/6)+v));
 const variants=[L('Pivot','初选 · 被动转轴'),L('Locked','初选 · 锁住转轴')];
 if(state.record)variants.push(L('Cut back 2.4 mm','改版 · 支撑后退 2.4 mm'));
 select(L('Design','结构'),'joint',variants,+state.rigid,v=>{state.rigid=v;state.record?load():model()});
 if(state.record){
  $('limits').textContent=L('Recorded MuJoCo trajectories, including failures. The pivot and locked controls share a path. The revision uses a new R12 grasp. The wire and thread are drawn through the fingers for visibility. Contact surfaces are local approximations.','回放来自 MuJoCo，失败时停住。初选款锁轴前后使用同一轨迹。改版仅对 R12 调整了抓法。针和示意线透视显示。每次只测局部穿针，不代表已完成缝合。');
  load();return
 }
 fetchID++;select(L('Grasp','抓法'),'policy',[L('Choose for this case','逐例优化'),L('Fixed','固定')],+state.fixed,v=>{state.fixed=!!v;model()});
 const env=state.c.env;
 slider(L('Jaw force','单侧夹力'),'force',1,6,.1,env.force,' N',v=>env.force=v);
 slider(L('Load','阻力'),'load',.05,.35,.01,env.drag,' N',v=>env.drag=v);
 slider(L('Pad error','偏角'),'skew',-3,3,.1,env.skew,'°',v=>env.skew=v);
 $('limits').textContent=L('The live screen estimates contact, clearance and bending error. The animation shows the planned path even if the screen fails. No deformation or puncture is simulated.','这里实时估算接触、净空和偏移。动画始终演示规划轨迹，即使筛选失败也会走完。实际滑动与碰撞请看动力学回放。');
 model()
}
$('recorded').onclick=()=>{state.record=true;options()};
$('model').onclick=()=>{state.record=false;if(state.rigid===2)state.rigid=0;state.t=0;state.playing=true;setPlay();options()};
$('pos').oninput=e=>{state.t=+e.target.value;state.playing=false;setPlay();paint()};
$('reset').onclick=()=>{Object.assign(state,{zoom:1,yaw:.34,pitch:.35});paint()};
let down;
$('view').onpointerdown=e=>{down=[e.clientX,e.clientY,state.yaw,state.pitch];$('view').setPointerCapture(e.pointerId)};
$('view').onpointermove=e=>{if(!down)return;state.yaw=down[2]+(e.clientX-down[0])*.008;state.pitch=clamp(down[3]+(e.clientY-down[1])*.008,-.25,1.48);paint()};
$('view').onpointerup=$('view').onpointercancel=()=>down=null;
$('view').onwheel=e=>{e.preventDefault();state.zoom=clamp(state.zoom*Math.exp(-.001*e.deltaY),.45,3.2);paint()};
$('lang').onclick=()=>{zh=!zh;const url=new URL(location.href);url.searchParams.set('lang',L('zh','en'));history.replaceState(null,'',url);localize();if(index===9)options();mark();paint()};
$('prev').onclick=()=>jump(index-1,true);$('next').onclick=()=>jump(index+1,true);
function toggle(){
 if(index===9){if(state.t>=1)state.t=0;state.playing=!state.playing}
 else{if(index===8&&seconds>=durations[8])jump(0);play=!play}
 setPlay()
}
$('play').onclick=$('start').onclick=toggle;
$('film').onclick=e=>{
 const box=e.currentTarget.getBoundingClientRect(),x=(e.clientX-box.left)/box.width*1600,y=(e.clientY-box.top)/box.height*900;
 let k;
 if(index===6&&x>316&&x<879&&y>282&&y<636)k=Math.floor((y-282)/59)*6+Math.floor((x-316)/94);
 if(index===5&&x>=48&&x<=1549&&y>165&&y<728)k=[0,7,14,21,28,35][Math.floor((x-48)/506)+3*Math.floor((y-165)/288)];
 if(index===8){state.record=true;state.rigid=2;state.k=0;jump(9);return}
 if(Number.isInteger(k)){state.record=true;state.rigid=false;state.k=k;jump(9)}else toggle()
};
function seek(t){
 let n=0;while(n<8&&t>=durations[n])t-=durations[n++];index=n;seconds=t;play=false;mark();paint()
}
$('seek').oninput=e=>seek(+e.target.value);
document.addEventListener('keydown',e=>{
 if(/INPUT|SELECT/.test(e.target.tagName)||e.altKey||e.metaKey||e.ctrlKey)return;
 if(e.key==='ArrowRight'||e.key==='j')jump(index+1,true);
 else if(e.key==='ArrowLeft'||e.key==='k')jump(index-1,true);
 else if(e.key===' '){e.preventDefault();toggle()}
});
window.addEventListener('hashchange',readHash);
let last=performance.now();
function animate(now){
 const dt=Math.min(.1,(now-last)*.001);last=now;
 if(index===9){
  if(state.playing&&(!state.record||state.trace)){
   state.t=Math.min(1,state.t+dt/(state.record?Math.max(2,state.trace.r.at/1000):6));
   if(state.t===1){state.playing=false;setPlay()}paint()
  }
 }else if(play){
  seconds+=dt;
  if(seconds>=durations[index]){
   if(index<8){seconds-=durations[index++];mark()}
   else{seconds=durations[8];play=false;setPlay()}
  }
  paint()
 }
 requestAnimationFrame(animate)
}
localize();readHash();
window.renderFrame=(t,z)=>{play=false;zh=z;lang(z);seek(t);return $('film').toDataURL('image/jpeg',.935).split(',')[1]};
window.ready=true;requestAnimationFrame(animate);
