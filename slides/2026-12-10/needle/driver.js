import {render} from './paired.js?v=4';
import {surfaces} from './engine.mjs';
const $=id=>document.getElementById(id),v=$('v'),qs=new URLSearchParams(location.search);
let zh=qs.get('lang')!=='en',id=48,mode=false,current=0,playing=true,rows,d,pair,seq=0,last=0;
const starts=[0,7,12,19,26,30,35,40,47,53,58,65,70,76,82,89,97,102,110,117,124,130,136,142];
const chapters=[0,7,12,19,30,40,47,58,76,89,102,110,117,130],clamp=(x,a,b)=>Math.max(a,Math.min(x,b));
const L=(z,e)=>zh?z:e,fmt=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0');
const opts={yaw:.32,pitch:.25,zoom:1};
const get=async path=>{const r=await fetch('./assets/driver/'+path+'.json');if(!r.ok)throw Error(r.status);return r.json()};
function setPosition(s,play){
 const url=new URL(location.href);
 url.hash='film/'+s;url.searchParams.set('v','needle148');
 if(play)url.searchParams.delete('pause');else url.searchParams.set('pause','1');
 history.replaceState(null,'',url);
 v.currentTime=clamp(s,0,147.98);
 if(play)v.play().catch(()=>{});else v.pause();
 update()
}
const jump=s=>setPosition(s,true);
$('compare').onclick=()=>setPosition(45,false);
$('tail').onclick=()=>setPosition(63,false);
document.addEventListener('click',e=>{if(!e.target.closest('#downloads summary'))$('downloads').open=false});
const reason=r=>({passed:L('通过','Passed'),'tip off path':L('针尖偏离轨迹','Tip off path'),'cloth contact':L('夹爪碰到表面','Surface collision'),'off target':L('落点超差','Outside tolerance'),'excess penetration':L('接触穿透超限','Contact limit'),'lost grip':L('脱手','Grip lost')})[r]||r;
function localize(){
 document.title=L('Zero Gripper · 弯针为什么会滑？','Zero Gripper · Why does the needle slip?');
 document.documentElement.lang=zh?'zh':'en';$('lang').textContent=L('EN','中文');
 const titles=L(['失误','打滑','抓法','结构','转轴','出针','交接','针尾','筛选','复测','改型','新针','抗扭','应用'],['Miss','Slip','Grasps','Jaws','Pivot','Exit','Handoff','Tail','Search','Retest','Revision','New set','Torque','Uses']);
 $('compare').textContent=L('定格看针尖','Freeze tip');
 $('tail').textContent=L('定格看针尾','Freeze tail');
 $('outcomes').textContent=L('384 + 96 组结果 ↗','384 + 96 results ↗');
 $('outcomes').href='results.html?lang='+L('zh','en');
 $('dl').textContent=L('下载','Downloads');
 $('mp4').textContent=L('完整短片 MP4 ↓','Full film MP4 ↓');
 $('compare').parentElement.hidden=mode;
 $('apps').textContent=L('应用短片 ↓','Uses ↓');
 $('apps').href='./assets/driver/applications-'+L('zh','en')+'.mp4?v=needle148';
 $('chapters').replaceChildren();
 titles.forEach((name,i)=>{const b=document.createElement('button');b.textContent=name;b.title=fmt(chapters[i])+' · '+name;b.onclick=()=>jump(chapters[i]);$('chapters').append(b)});
 $('old').textContent=L('早期实验与模拟器','Earlier trials & simulator');$('old').href='archive.html?lang='+L('zh','en')+'#1';
 $('zip').textContent=L('数据与 CAD ↓','Data + CAD ↓');$('mp4').href='./assets/driver/driver-'+L('zh','en')+'.mp4?v=needle148';
 $('labname').textContent=L('配对复测  /  144 组','MATCHED TRIALS  /  144');
 $('heading').textContent=L('同一根针，同一抓法，两种指垫。','Same needle, same grasp, two contact surfaces.');
 $('different').textContent=L('下一组有差异的结果 →','Next different outcome →');
 $('view').textContent=L('视角复位','Reset view');$('expand').title=L('全屏','Fullscreen');
 $('toggle').textContent=mode?L('返回短片','Back to film'):L('对比 144 组回放','Compare 144 paired trials');
 update()
}
const notes=[
 ['针尖穿过红圈了吗？','Does the tip reach the target?','看红点。活动平垫夹持的针沿着布底滑过了目标。0.852 秒时轨迹偏差达到 3.01 mm，仿真停止。','Follow the red dot. With pivoting flat pads the tip slid past the target under the fabric. At 0.852 s, the tip was 3.01 mm off its path.'],
 ['夹住了，还会转','Held, but still rotating','针沿针身只滑动 0.018 mm，却在夹面内转了 3.20°。','The needle slid just 0.018 mm along its length but rotated 3.20° against the pads.'],
 ['先找抓法','Choose the grasp','以避碰、接触和误差综合评分。袖口任务中，5 号得分最高，但 12 种抓法都有打滑风险。','Grasp 05 ranked highest for clearance, contact and error. All 12 candidate poses carried a slip warning.'],
 ['22 款指尖','Screen 22 designs','每个任务固定抓法，再逐一改变指尖结构。窄指通过 15 / 18 组开发任务。','With a common grasp for each task, the narrow jaws led the initial screen at 15 of 18.'],
 ['支撑退后 2.4 mm','Trim the backing by 2.4 mm','小针贴近布面。保留指垫长度，缩短硬支撑可以避开这次碰撞。','The smaller needle brought the jaws close to the cloth. Shortening the hard backing cleared the collision.'],
 ['一个闭合输入，两个被动转轴','One drive, two pivots','每只夹爪的两块指垫各有一个弹簧回中转轴。±2.07° 是限位。图中槽深已放大。','Each pad has a spring-return pivot. Travel is limited to ±2.07°. The diagram exaggerates the 0.08 mm grooves.'],
 ['3.20° → 0.06°','3.20° → 0.06°','同一根针、同一抓法、相同的前 0.85 秒。浅槽指垫减小了进针时的相对转角。','Same needle, same grasp and first 0.85 seconds. The grooves limited rotation during insertion.'],
 ['针尖有没有穿出布面？','Where did the tip emerge?','左侧平垫组没能出针。右侧浅槽组出针点距目标 0.13 mm，之后完成了交接。','Left, the flat-pad run stopped below the cloth. Right, the grooved pads brought the tip out 0.13 mm from target.'],
 ['两只手接力','Pass the needle between hands','第 99 例。第二手先夹住针身，第一手再释放。红线为示意，仿真预设针尖阻力。','Case 99. The second hand closes before the first releases. The thread is illustrative and the resistance is prescribed.'],
 ['同一副夹爪，改变交接','Change the handoff','将前指隐藏后能看到计划夹入深度从 1.80 降到 1.50 mm。第二手腕角、夹持位置和交接角也改变了。','With the front finger hidden, planned depth drops from 1.80 to 1.50 mm. The second grip location, wrist tilt and exchange angle also change.'],
 ['针尾误差从 1.86 降到 0.83 mm','Tail error fell from 1.86 to 0.83 mm','目标容差为 1 mm。两种抓法都让针尖穿对了，只有新抓法让针尾也在范围内。','The tolerance is 1 mm. Both tips exited on target, but only the new grasp kept the tail inside the limit.'],
 ['第二手的转角','Rotation in the second hand','同一根半径 17.5 mm 的弯针，第二手的峰值转角从 4.26° 降到 2.36°。','With the same R17.5 mm needle, peak rotation in the second grasp fell from 4.26° to 2.36°.'],
 ['换一种形状','Change the geometry','半圆针穿过 S 形裂口。仿体只表示局部几何，没有模拟穿刺与组织形变。','A semicircle through an S-shaped slit. The phantom models local geometry. Tissue deformation and puncture are untested.'],
 ['浅槽和转轴一起用','Grooves and pivots together','144 组条件下，锁轴浅槽通过 9 组，可转动浅槽通过 115 组。','On 144 cases, grooved pads passed 9 with locked pivots and 115 with free pivots.'],
 ['181 款结构，6 种交接策略','181 designs, six handoffs','每档针半径各选一套交接策略。前十款进入验证，入选款 G025_0 通过 54 / 72 组。','Choose one handoff per radius band. Of ten finalists, G025_0 was selected with 54 of 72 validation passes.'],
 ['改变抓法，多通过 41 组','A net gain of 41 passes','384 组条件中，原方案通过 259 组，联合改型通过 285 组。保留原夹爪只改交接，通过 300 组。','Out of 384 cases the original passed 259 and the joint redesign passed 285. Changing only the handoff passed 300.'],
 ['唯一丢失的那一针','The one lost pass','第 190 例。2.401 秒时，接针的指垫撞上仿体的外边缘。原抓法通过。','Case 190. The receiving pad hit the outer edge of the specimen at 2.401 s. The original grasp cleared it.'],
 ['优先改进小针','Prioritize small needles','新测 36 组小针。3.40 mm 宽的改型通过 25 组，原浅槽配新抓法通过 22 组。','On 36 new small-needle cases, the 3.40 mm revision passed 25. The original jaws with revised grasp passed 22.'],
 ['排名随仿真设置改变','The ranking changes','96 组新样本中，单改抓法在标准模型多通过 10 组。针身分段加倍后持平，接触时间减半后少通过 6 组。','Across 96 fresh cases, changing only the grasp gained 10 passes by default, tied with 72 wire segments and lost six with a shorter contact time.'],
 ['抗扭能力取决于方向','Torque depends on the axis','与原方案相比，联合改型在 64 对中有 45 对更抗夹面内打转，绕针身切向扭转时有 40 对退步。','The joint redesign improved in-plane resistance in 45 of 64 pairs. Twisting around the wire got worse in 40 of 64.'],
 ['下一步做实物对照','What to test on hardware','用原浅槽夹爪对比两种抓法。真实穿刺、布料形变和连续缝制都还没有验证。','Compare both grasps on the original grooved hardware. Physical puncture, fabric deformation and continuous sewing remain unverified.'],
 ['双脚引线插孔','Formed lead insertion','概念动画。下一步要测两个引脚的对孔误差和插入力。','Scripted concept. Measure alignment and insertion force at both leads.'],
 ['汽车线束入扣','Automotive cable clips','概念动画。需要验证卡扣保持力和绝缘层损伤。','Scripted concept. Retention and insulation damage still need testing.'],
 ['弹簧卡环装配','Spring clip assembly','概念动画。需要验证卡环的变形、入槽情况与面外翻转。','Scripted concept. Test deformation, groove seating and out-of-plane twist.']
];

function update(){
 if(mode)return;
 const s=v.currentTime;
 $('time').value=s;$('clock').textContent=fmt(s)+' / 2:28';
 $('play').textContent=v.ended?L('重播','Replay'):v.paused?L('播放','Play'):L('暂停','Pause');
 const ch=chapters.findLastIndex(x=>x<=s);
 const row=notes[starts.findLastIndex(x=>x<=s)]||notes[0];
 const title=L(row[0],row[1]);
 if($('point').textContent!==title){$('point').textContent=title;$('note').textContent=L(row[2],row[3])}
 [...$('chapters').children].forEach((b,i)=>b.classList.toggle('on',i===ch))
}
function source(s=0,autoplay=true){
 v.pause();v.poster='./assets/driver/opening-'+L('zh','en')+'.jpg';v.src=$('mp4').getAttribute('href');
 v.autoplay=autoplay;v.muted=true;
 v.onloadedmetadata=()=>{v.currentTime=clamp(s,0,147.98);if(autoplay&&!mode)v.play().catch(()=>{});else v.pause();update()}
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
 if(tag==='film'&&qs.get('v')==='needle120')sec=({52:47,62:70,68:76,74:76,81:82,88:58,94:117,102:130,108:136,114:142})[sec]??sec;
 if(mode)toggleMode(false);
 if(!v.src)source(sec,qs.get('pause')!=='1');else setPosition(sec,new URLSearchParams(location.search).get('pause')!=='1')
}
$('toggle').onclick=()=>toggleMode(!mode);
$('lang').onclick=()=>{
 const s=v.currentTime,auto=!v.paused;
 zh=!zh;
 const url=new URL(location.href);url.searchParams.set('lang',L('zh','en'));if(!mode){url.hash='film/'+s.toFixed(2);url.searchParams.set('v','needle148');}history.replaceState(null,'',url);localize();source(s,auto);if(mode)reload()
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
$('time').oninput=e=>{setPosition(+e.target.value,false)};
$('expand').onclick=async()=>{if(v.requestFullscreen){v.controls=true;await v.requestFullscreen().catch(()=>v.controls=false)}else v.webkitEnterFullscreen?.()};
document.onfullscreenchange=()=>{if(!document.fullscreenElement)v.controls=false};
document.addEventListener('keydown',e=>{
 if(/INPUT|SELECT|SUMMARY/.test(e.target.tagName)||e.altKey||e.ctrlKey||e.metaKey)return;
 if(e.key===' '&&e.target.tagName!=='BUTTON'){e.preventDefault();$(mode?'again':'play').click()}
 const n=['ArrowLeft','k'].includes(e.key)?-1:['ArrowRight','j'].includes(e.key)?1:0;
 if(!n)return;
 if(mode){id=clamp(id+n,0,143);reload()}else jump(chapters[clamp(chapters.findLastIndex(x=>x<=v.currentTime+.03)+n,0,chapters.length-1)])
});
window.onhashchange=hash;localize();hash();requestAnimationFrame(tick);
