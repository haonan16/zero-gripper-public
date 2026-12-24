import {render} from './paired.js?v=4';
import {surfaces} from './engine.mjs';
const $=id=>document.getElementById(id),v=$('v'),qs=new URLSearchParams(location.search);
let zh=qs.get('lang')!=='en',id=48,mode=false,current=0,playing=true,rows,d,pair,seq=0,last=0;
const starts=[0,7,12,19,26,30,35,40,47,52,62,68,74,81,88,94,102,108,114];
const chapters=[0,7,12,19,30,40,52,68,74,88,94,102],clamp=(x,a,b)=>Math.max(a,Math.min(x,b));
const L=(z,e)=>zh?z:e,fmt=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0');
const opts={yaw:.32,pitch:.25,zoom:1};
const get=async path=>{const r=await fetch('./assets/driver/'+path+'.json');if(!r.ok)throw Error(r.status);return r.json()};
function setPosition(s,play){
 const url=new URL(location.href);
 url.hash='film/'+s;
 if(play)url.searchParams.delete('pause');else url.searchParams.set('pause','1');
 history.replaceState(null,'',url);
 v.currentTime=clamp(s,0,119.98);
 if(play)v.play().catch(()=>{});else v.pause();
 update()
}
const jump=s=>setPosition(s,true);
$('compare').onclick=()=>setPosition(45,false);
const reason=r=>({passed:L('通过','Passed'),'tip off path':L('针尖偏离轨迹','Tip off path'),'cloth contact':L('夹爪碰到表面','Surface collision'),'off target':L('落点超差','Outside tolerance'),'excess penetration':L('接触穿透超限','Contact limit'),'lost grip':L('脱手','Grip lost')})[r]||r;
function localize(){
 document.title=L('Zero Gripper · 弯针为什么会滑？','Zero Gripper · Why does the needle slip?');
 document.documentElement.lang=zh?'zh':'en';$('lang').textContent=L('EN','中文');
 const titles=L(['未出针','打滑','选抓法','改指尖','欠驱动','同帧对比','换手','换针','复测','仍会失败','抗扭','应用'],['Miss','Slip','Grasps','Designs','Pivot','Compare','Handoff','Needles','Retest','Limits','Torque','Uses']);
 $('compare').textContent=L('定格看差别','Freeze comparison');
 $('compare').hidden=mode;
 $('apps').textContent=L('应用短片 ↓','Uses ↓');
 $('apps').href='./assets/driver/applications-'+L('zh','en')+'.mp4?v=needle120';
 $('chapters').replaceChildren();
 titles.forEach((name,i)=>{const b=document.createElement('button');b.textContent=name;b.onclick=()=>jump(chapters[i]);$('chapters').append(b)});
 $('old').textContent=L('早期实验与模拟器','Earlier trials & simulator');$('old').href='archive.html?lang='+L('zh','en')+'#1';
 $('zip').textContent=L('数据与 CAD ↓','Data + CAD ↓');$('mp4').href='./assets/driver/driver-'+L('zh','en')+'.mp4?v=needle120';
 $('labname').textContent=L('配对复测  /  144 组','MATCHED TRIALS  /  144');
 $('heading').textContent=L('同一根针，同一抓法，两种指垫。','Same needle, same grasp, two contact surfaces.');
 $('different').textContent=L('下一组有差异的结果 →','Next different outcome →');
 $('view').textContent=L('视角复位','Reset view');$('expand').title=L('全屏','Fullscreen');
 $('toggle').textContent=mode?L('返回短片','Back to film'):L('对比 144 组回放','Compare 144 paired trials');
 update()
}
function update(){
 if(mode)return;
 const s=v.currentTime;
 $('time').value=s;$('clock').textContent=fmt(s)+' / 2:00';
 $('play').textContent=v.ended?L('重播','Replay'):v.paused?L('播放','Play'):L('暂停','Pause');
 const ch=chapters.findLastIndex(x=>x<=s);
 [...$('chapters').children].forEach((b,i)=>b.classList.toggle('on',i===ch))
}
function source(s=0,autoplay=true){
 v.pause();v.poster='./assets/driver/opening-'+L('zh','en')+'.jpg';v.src=$('mp4').getAttribute('href');
 v.autoplay=autoplay;v.muted=true;
 v.onloadedmetadata=()=>{v.currentTime=clamp(s,0,119.98);if(autoplay&&!mode)v.play().catch(()=>{});else v.pause();update()}
}
function frame(){
 if(!pair||!mode)return;
 const rec=rows[id];
 pair.forEach((motion,i)=>render($('canvas'+i),motion,rec.c,{...d,valley:i?.08:0},current,opts));
 $('at').value=current;$('ms').textContent=(current/1000).toFixed(2)+' s';
 $('again').textContent=playing?L('暂停','Pause'):current>=7300?L('重播','Replay'):L('播放','Play')
}
function tick(now){
 if(playing&&mode&&pair){
  current=Math.min(7300,current+Math.min(100,now-last));if(current>=7300)playing=false;frame()
 }
 last=now;requestAnimationFrame(tick)
}
function filters(){
 const set=(name,list,i,label)=>{const b=$(name);b.setAttribute('aria-label',label);b.replaceChildren(...list.map((n,j)=>new Option(n,j,false,j===i)))};
 set('needle',rows.filter((r,i)=>i%24===0).map(({c})=>'R'+c.r+' · '+c.arc+'° · Ø'+c.dia+' mm'),Math.floor(id/24),L('针','Needle'));
 set('seam',surfaces.map(s=>(s.domain==='cloth'?L('衣料','Cloth'):L('仿体','Phantom'))+' · '+L(s.name,s.en)),Math.floor(id%24/4),L('表面','Surface'));
 set('condition',[0,1,2,3].map(j=>'μ '+(j%2?.55:.38)+' · '+L('偏角 ','tilt ')+(j>1?'1.25°':'0°')),id%4,L('条件','Conditions'));
}
async function load(){
 const token=++seq;pair=null;current=0;playing=true;
 if(!rows){const result=await get('cases');if(token!==seq)return;rows=result.rows;d=result.d}
 filters();const row=rows[id],c=row.c;
 history.replaceState(null,'','#trial/'+(id+1));
 $('conditions').textContent=L('第 '+(id+1)+' / 144 组　·　每侧 4 N　·　阻力 '+c.env.drag+' N　·　局部位置 '+c.station+' mm　·　两组共同观测至 '+row.v08.ms+' ms','Pair '+(id+1)+' / 144   ·   4 N per jaw   ·   '+c.env.drag+' N load   ·   Station '+c.station+' mm   ·   Matched to '+row.v08.ms+' ms');
 $('explanation').textContent=L('两侧都使用被动转轴。进针转角和轴向移动只比较相同时间段，第二手转角从双面接触算起。失败的一侧停在最后一帧。拖动旋转，滚轮缩放。针身透视显示，红线为规划轨迹，紫线为示意牵线。','Both pads can pivot. Insertion rotation and axial motion use equal time windows. Hand 2 starts at bilateral contact. Failed runs freeze. Drag to rotate, scroll to zoom. Wire shown through fingers, dashed line for the target, purple for illustrative thread.');
 for(const [i,r] of [row.relief,row.v08].entries()){
  const title=i?L('浅槽垫 · 0.08 mm','Groove · 0.08 mm'):L('平垫','Flat pad');
  $('name'+i).innerHTML=title+'<em class="'+(r.ok?'good':'')+'">'+reason(r.why)+'</em>';
  const angle=a=>a===null?'—':a.toFixed(2)+'°';
  $('metrics'+i).innerHTML=[[L('进针转角','Insertion'),angle(r.early)],[L('沿针移动','Axial'),r.axial.toFixed(3)+' mm'],[L('第二手转角','Hand 2'),angle(r.late)],[L('针尾出口误差','Eye exit'),r.tail===null?'—':r.tail.toFixed(2)+' mm']].map(([k,val])=>'<span>'+k+' <strong>'+val+'</strong></span>').join('');
  const ctx=$('canvas'+i).getContext('2d');ctx.clearRect(0,0,870,455)
 }
 const result=await Promise.all(['relief','v08'].map(k=>get('motions/'+id+'-'+k)));
 if(token===seq&&mode){pair=result;frame()}
}
function reload(){load().catch(()=>{$('explanation').textContent=L('载入失败，刷新后重试。','Replay could not load. Refresh to try again.')})}
function toggleMode(value){
 mode=value;
 $('movie').hidden=mode;$('viewer').hidden=!mode;
 localize();
 if(mode){v.pause();reload()}else{seq++;history.replaceState(null,'','#film/'+Math.floor(v.currentTime));v.play().catch(()=>{})}
}
function hash(){
 const [tag,arg]=location.hash.slice(1).split('/');
 if(tag==='10'){location.replace('archive.html'+location.search+location.hash);return}
 if(tag==='trial'){id=clamp((parseInt(arg)||49)-1,0,143);if(!v.src)source(0,false);toggleMode(true);return}
 let sec=tag==='film'?parseFloat(arg)||0:starts[clamp((parseInt(tag)||1)-1,0,starts.length-1)];
 if(mode)toggleMode(false);
 if(!v.src)source(sec,qs.get('pause')!=='1');else setPosition(sec,new URLSearchParams(location.search).get('pause')!=='1')
}
$('toggle').onclick=()=>toggleMode(!mode);
$('lang').onclick=()=>{
 const s=v.currentTime,auto=!v.paused;
 zh=!zh;
 const url=new URL(location.href);url.searchParams.set('lang',L('zh','en'));history.replaceState(null,'',url);localize();source(s,auto);if(mode)reload()
};
for(const f of ['needle','seam','condition'])$(f).onchange=()=>{id=24*Number($('needle').value)+4*Number($('seam').value)+Number($('condition').value);reload()};
$('different').onclick=()=>{if(!rows)return;do{id=(id+1)%144}while(rows[id].v08.ok===rows[id].relief.ok);reload()};
$('again').onclick=()=>{if(current>=7300)current=0;playing=!playing;frame()};
$('at').oninput=e=>{playing=false;current=+e.target.value;frame()};
$('view').onclick=()=>{Object.assign(opts,{yaw:.32,pitch:.25,zoom:1});frame()};
for(const cv of document.querySelectorAll('canvas')){
 let grab;
 cv.onpointerdown=e=>{grab=[e.clientX,e.clientY,opts.yaw,opts.pitch];cv.setPointerCapture(e.pointerId)};
 cv.onpointermove=e=>{if(grab){opts.yaw=grab[2]+(e.clientX-grab[0])*.008;opts.pitch=clamp(grab[3]+(e.clientY-grab[1])*.008,-.28,1.46);frame()}};
 cv.onpointerup=cv.onpointercancel=()=>grab=null;
 cv.onwheel=e=>{e.preventDefault();opts.zoom=clamp(opts.zoom*Math.exp(-.001*e.deltaY),.48,3.2);frame()}
}
$('play').onclick=v.onclick=()=>v.paused?v.play().catch(()=>{}):v.pause();
for(const evt of ['timeupdate','play','pause','ended','seeked'])v.addEventListener(evt,update);
$('time').oninput=e=>{v.pause();v.currentTime=+e.target.value;update()};
$('expand').onclick=async()=>{if(v.requestFullscreen){v.controls=true;await v.requestFullscreen().catch(()=>v.controls=false)}else v.webkitEnterFullscreen?.()};
document.onfullscreenchange=()=>{if(!document.fullscreenElement)v.controls=false};
document.addEventListener('keydown',e=>{
 if(/INPUT|SELECT/.test(e.target.tagName)||e.altKey||e.ctrlKey||e.metaKey)return;
 if(e.key===' '){e.preventDefault();$(mode?'again':'play').click()}
 const n=['ArrowLeft','k'].includes(e.key)?-1:['ArrowRight','j'].includes(e.key)?1:0;
 if(!n)return;
 if(mode){id=clamp(id+n,0,143);reload()}else jump(chapters[clamp(chapters.findLastIndex(x=>x<=v.currentTime+.03)+n,0,chapters.length-1)])
});
window.onhashchange=hash;localize();hash();requestAnimationFrame(tick);
