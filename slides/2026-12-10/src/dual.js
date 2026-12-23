// Short film for the main talk. Each scene can also be stepped through manually.
import * as T from '../../../vendor/three.module.js';
const $=id=>document.getElementById(id), canvas=$('film'),ctx=canvas.getContext('2d');
const data=await (await fetch(new URL('../assets/story.json',import.meta.url))).json();
const white='#eff8ff',ink='#06121f',muted='#9ab4ca',mint='#57efd1',red='#ff896d',amber='#ffc166',edge='#234057';
let zh=new URLSearchParams(location.search).get('lang')==='zh'||(!location.search && navigator.language.startsWith('zh'));
const L=(en,cn)=>zh?cn:en, sat=x=>Math.max(0,Math.min(1,x)),ease=x=>sat(x)**2*(3-2*sat(x));
export const times=[0,5,12,19,29,38,46];
const best=data.info, find=id=>data.models.find(r=>r.id===id);
export function description(n,cn){
 return [
 ['Can one gripper pick up a needle and hold a kitchen knife?','同一副夹爪，能捏起针，也能握稳菜刀吗？'],
 ['Lower the fingertips by just 0.10 mm','抓针时，把指尖再降低 0.10 毫米'],
 ['Move the handle 2 mm toward the finger base','握刀时，把刀柄往指根移 2 毫米'],
 ['Try different grasps before judging each shape','每换一种形状，先为它找合适的抓法'],
 ['Which shape keeps the knife steadiest?','都能提起针，哪一款握刀更稳？'],
 ['What if the object is slightly out of place?','最后，故意把针和刀放偏一点']
 ][n][cn?1:0]
}
function text(t,x,y,sz=28,color=white,bold=500,align='left',max=1500){
 ctx.font=bold+' '+sz+'px Arial,"Noto Sans CJK SC",sans-serif';ctx.fillStyle=color;ctx.textAlign=align;ctx.textBaseline='middle';ctx.fillText(t,x,y,max);
}
function path(p,color,w=3,dash=[]){
 ctx.beginPath();p.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.strokeStyle=color;ctx.lineWidth=w;ctx.setLineDash(dash);ctx.stroke();ctx.setLineDash([]);
}
function box(x,y,w,h,fill,r=12,stroke){
 ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fillStyle=fill;ctx.fill();
 if(stroke){ctx.lineWidth=2;ctx.strokeStyle=stroke;ctx.stroke()}
}
function circle(x,y,r,fill){ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fillStyle=fill;ctx.fill()}
function grad(x,y,X,Y,colors){const g=ctx.createLinearGradient(x,y,X,Y);colors.forEach((v,i)=>g.addColorStop(i/(colors.length-1),v));return g}
function arrow(x,y,X,Y,c,w=5){
 const t=Math.atan2(Y-y,X-x);path([[x,y],[X,Y]],c,w);ctx.save();ctx.translate(X,Y);ctx.rotate(t);path([[-15,-10],[0,0],[-15,10]],c,w);ctx.restore()
}
function frame(n){
 ctx.fillStyle=ink;ctx.fillRect(0,0,1600,900);
 text('ZERO GRIPPER',48,39,22,mint,700);
 text((n===0?L('THE TASK','任务示意'):L('MUJOCO SIMULATION','MuJoCo 仿真'))+'     /     0'+(n+1)+'   —   06',1552,39,21,muted,550,'right');
 text(description(n,zh),48,101,49,white,680,'left',1504);
}
function panel(x,title,tag='',w=742){
 box(x,161,w,560,'#0b1e30',16,edge);
 ctx.save();ctx.beginPath();ctx.rect(x+2,233,w-4,484);ctx.clip();
 const g=ctx.createRadialGradient(x+w/2,448,5,x+w/2,448,400);g.addColorStop(0,'#17354a');g.addColorStop(1,'#0a1b2b');ctx.fillStyle=g;ctx.fillRect(x,233,w,484);
 for(let i=0;i<w;i+=42)path([[x+i,233],[x+i,717]],'#173145',1);
 for(let i=233;i<720;i+=42)path([[x,i],[x+w,i]],'#173145',1);
 ctx.restore();text(title,x+28,198,29,white,650,'left',w*.64);text(tag,x+w-26,199,22,mint,550,'right',w*.32);
}
function footer(t,sub,color=white){text(t,800,782,36,color,650,'center',1500);text(sub,800,844,24,muted,400,'center',1500)}
// Scene is in hand coordinates, in millimetres. Faces move symmetrically along y.
let renderer;
try{
 renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});
 renderer.setSize(800,565);
}catch(e){renderer=null}
const scene=new T.Scene(),cam=new T.OrthographicCamera(-80,80,56.5,-56.5,1,900);
scene.add(new T.HemisphereLight(0xedfaff,0x9ab9da,1.8));
for(const [c,s,x,y,z] of [[0xffffff,2.2,-40,-120,-100],[0x87e2ff,2,60,100,20],[0xffeed9,1,0,30,120]]){
 let a=new T.DirectionalLight(c,s);a.position.set(x,y,z);scene.add(a);
}
const meshes=new Map();
function model(r,x,y,spin,gap,object=''){
 const parts=r.mesh;
 if(!renderer){profile(r,x,y,gap);return}
 if(!meshes.has(r.id)){
  let group=new T.Group();scene.add(group);meshes.set(r.id,group);
  parts.forEach(([v,f],i)=>{
   let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setIndex(f);g=g.toNonIndexed();g.computeVertexNormals();
   const m=new T.Mesh(g,new T.MeshStandardMaterial({color:[0x8dabc7,0x567fa2,0x21d6b9,0x21d6b9][i],roughness:.45,metalness:.18,flatShading:true}));
   m.add(new T.LineSegments(new T.EdgesGeometry(g,20),new T.LineBasicMaterial({color:i<2?0xb3d0e3:0x8cffe3,transparent:true,opacity:.5})));
   group.add(m)
  });
  if(r.spring)for(let i=0;i<2;i++){
   let shoe=new T.Mesh(new T.BoxGeometry(7,2,6),new T.MeshStandardMaterial({color:0xffb858}));shoe.position.z=79;group.add(shoe)
  }
 }
 meshes.forEach((g,k)=>g.visible=k===r.id);
 let group=meshes.get(r.id);
 group.children.forEach((m,i)=>m.position.y=(i%2?1:-1)*(gap/2+1.314+(i>=4?2.314:0)));
 if(!scene.userData.items){
  const shaft=new T.Mesh(new T.CylinderGeometry(.4,.4,40,32),new T.MeshStandardMaterial({color:0xffca65,emissive:0x996320}));shaft.rotation.z=Math.PI/2;shaft.position.z=82;
  const h=new T.Shape();h.moveTo(-6,-6.5);h.absarc(0,-6.5,6,Math.PI,Math.PI*2,false);h.lineTo(6,6.5);h.absarc(0,6.5,6,0,Math.PI,false);h.closePath();
  const handle=new T.Mesh(new T.ExtrudeGeometry(h,{depth:100,bevelEnabled:false}),new T.MeshStandardMaterial({color:0xf6a440,roughness:.5}));
  handle.quaternion.set(.5,.5,.5,.5);handle.position.set(-50,0,find(best.id).p.cradle_at*83.198+best.depth);
  scene.add(shaft,handle);scene.userData.items={shaft,handle};
 }
 for(const [key,o] of Object.entries(scene.userData.items))o.visible=key===object;
 cam.position.set(-220*Math.cos(spin),-220*Math.sin(spin),95);cam.up.set(0,0,-1);cam.lookAt(0,0,41);
 cam.zoom=.83;cam.updateProjectionMatrix();renderer.render(scene,cam);
 ctx.drawImage(renderer.domElement,x-369,y-260,738,521)
}
function profile(r,x,y,gap){
 ctx.save();ctx.translate(x,y);ctx.scale(4.5,4.5);
 r.mesh.forEach(([v,f],j)=>{
  ctx.fillStyle=j<2?'#85a9c7':mint;
  ctx.beginPath();
  for(let i=0;i<f.length;i++){
   let k=f[i]*3;ctx[i%3?'lineTo':'moveTo'](v[k+1]+(j%2?1:-1)*(gap/2+1.314),v[k+2]-41);
   if(i%3===2)ctx.closePath()
  }
  ctx.fill()
 });ctx.restore()
}
// Two traces are shown at the same instant and camera scale. Distances in mm.
function pinView(x,trace,u,pad,mode=0){
 const k=u<.36?113+Math.round(13*ease(u/.36)):u<.46?126+Math.round(54*ease((u-.36)/.10)):180+Math.round(112*sat((u-.46)/.42));
 const [h,g,_,lateral,z]=trace[k],zoom=ease((u-.35)/.155),scale=108-98.4*zoom;
 const base=608,cy=base-z*scale,cx=x-lateral*scale;
 const held=trace.at(-1)[4]>20, rise=Math.max(0,z-.4);
 ctx.save();ctx.beginPath();ctx.rect(x-370,234,740,484);ctx.clip();
 for(const sign of [-1,1]){
  ctx.save();ctx.translate(x,base-h*scale);ctx.scale(sign,1);
  const edge=(g/2+1.314)*scale;
  box(edge,-550,15.855*scale,550,grad(edge,0,edge+240,0,['#bed4e5','#6389aa','#30516d']),3);
  box(g*scale/2,-550,1.314*scale,550-pad*scale,grad(g*scale/2,0,edge,0,['#9cfce3','#24bfaa','#148574']),2);
  ctx.restore()
 }
 box(x-370,base,740,12,'#527995',1);path([[x-370,base],[x+370,base]],'#abc6d9',2);
 // The outline follows the shaft when the camera pulls back for the lift.
 circle(cx,cy,.4*scale,grad(cx-.34*scale,cy-.38*scale,cx+.38*scale,cy+.38*scale,['#fff6cd','#ffbe54','#b4611b']));
 if(scale>40){circle(cx-.11*scale,cy-.13*scale,.065*scale,'#fff2c1')}
 if(scale<34){
  ctx.beginPath();ctx.arc(cx,cy,19,0,2*Math.PI);ctx.lineWidth=2.5;ctx.strokeStyle=amber;ctx.stroke();
  if(held&&h>4)arrow(x+225,base-7,x+225,base-h*scale,mint,4)
  path([[cx+21,cy],[cx+75,cy-26]],amber,2);
  text(L('Shaft','针杆'),cx+84,cy-26,24,amber,600)
 }else if(u>.21&&u<.35){
  const Y=base-(h+pad)*scale;
  path([[x-185,Y],[x+185,Y]],'#e0fff9',2,[6,6])
 }
 const complete=k>236;
 const line=complete?(held?L('Held 30 mm above the table','提起 30 毫米，稳稳夹住'):L('The shaft falls back','针杆掉回桌上')):k<181?L('Closing on the shaft','指尖正在合拢'):L('Lift','抬升')+'   '+rise.toFixed(1)+' mm';
 text(line,x,667,31,complete?(held?mint:red):white,650,'center',680);
 ctx.restore()
}
// Introductory drawing. The next scene uses measured shaft trajectories.
function needleTask(x,u){
 const phase=ease((u-.10)/.25),up=ease((u-.35)/.30),drop=ease((u-.66)/.15);
 const top=310+phase*66-up*102;
 ctx.save();ctx.translate(x,top);
 const close=39*(1-phase)+17;
 box(-131,-12,262,43,'#527899',7);
 for(const s of [-1,1]){
  ctx.save();ctx.scale(s,1);
  box(close,31,56,155,grad(close,0,close+56,0,['#bdd6ec','#7797b5','#395b7d']),6);
  box(close-13,126,17,60,grad(close-13,0,close+4,0,['#a4ffeb','#21b496']),4);
  ctx.restore()
 }
 ctx.restore();
 const y=559-102*up+102*drop;
 box(x-307,570,614,21,'#4b6983',5);
 path([[x-305,570],[x+305,570]],'#9abed9',3);
 ctx.save();ctx.translate(x,y);
 ctx.beginPath();ctx.moveTo(-257,0);ctx.lineTo(-139,-8);ctx.lineTo(184,-9);ctx.quadraticCurveTo(259,-22,264,0);ctx.quadraticCurveTo(259,22,184,9);ctx.lineTo(-139,8);ctx.closePath();
 ctx.fillStyle=grad(0,-10,0,10,['#ae6622','#ffdb80','#fff3ce','#ee9f30','#aa580d']);ctx.fill();
 box(204,-5,45,10,'#1b354d',5);
 ctx.restore();
 if(u>.5&&u<.77)arrow(x+182,437,x+182,337,mint,5);
 text(u>.8?L('The needle falls back','针掉回了桌上'):L('Pick it up without touching the table','要捏住针，还不能碰桌面'),x,671,30,u>.8?red:white,600,'center')
}
function knifeView(x,series,u,good,food=false){
 const d=Math.floor(100+399*sat((u-.10)/.68)),stop=d>=series.trace.length-1;
 const [f,a]=series.trace[Math.min(d,series.trace.length-1)],force=stop?series.load:f;
 const col=stop&&!good?red:mint, y=food?476:431;
 ctx.save();ctx.translate(x-78,y);
 if(food){
  box(-236,91,621,24,'#885636',9);box(-236,89,621,9,'#f2ba79',5);
  for(let i=0;i<4;i++){
   const c=140+53*i;circle(c,62,27,'#ed7b2c');circle(c,62,21,'#ffb058');circle(c,62,12,'#ff9632');
   for(let j=0;j<6;j++)circle(c+16*Math.cos(j*Math.PI/3),62+16*Math.sin(j*Math.PI/3),2,'#f68c2a');
  }
 }else{
  path([[-165,0],[393,0]],'#93adc5',2,[9,8])
 }
 ctx.save();ctx.translate(0,good?-13:0);ctx.rotate(-a*Math.PI/180);
 box(-156,-25,259,50,grad(0,-25,0,25,['#ffd282','#e39c46','#80450f']),13);
 for(const n of [-132,-92,71])circle(n,0,6,'#f8e9c3');
 ctx.beginPath();ctx.moveTo(98,-29);ctx.lineTo(194,-29);ctx.quadraticCurveTo(296,-28,382,-1);ctx.quadraticCurveTo(329,53,101,54);ctx.closePath();
 ctx.fillStyle=grad(0,-29,0,56,['#b5cadc','#f4fbff','#8fabbd','#fff']);ctx.fill();
 box(93,-30,18,86,'#7b97b0',4);
 if(!food){path([[4,0],[380,0]],'#effcff',3);circle(380,0,8,col)}
 ctx.restore();
 for(let s of [-1,1]){
  const b=s*47;
  box(b-25,-138,50,185,grad(b-26,-103,b+24,18,['#c8dff1','#7a9ab7','#3b5c7d']),7);
  box(b-25,25,50,23,stop&&!good&&s>0?red:mint,4)
 }
 box(-125,-160,250,39,'#507494',6);
 if(food){arrow(0,-233,0,-174,mint,6);arrow(237,148,237,57,amber,6)}
 else{
  const h=20+force*2.6;
  arrow(212,68+h,212,good?46:62,amber,5);text(force.toFixed(2)+' N',212,98+h,26,amber,650,'center');
  text(L('Blade load','刀刃反力'),212,-81,23,muted,550,'center');
  // Start position shown with respect to the groove centre, not a new load.
  path([[-261,-78],[-143,-78]],'#a0bbce',2,[5,5]);
  const pos=good?-100:-78;
  box(-197,pos-26,23,52,amber,11);
  if(good)arrow(-224,-75,-224,-103,mint,3);
  text(good?L('2 mm up','上移 2 mm'):L('Centre','凹槽中心'),-210,-151,22,white,500,'center');
 }
 ctx.restore();
 if(!food){
  const w=615;box(x-w/2,621,w,9,'#233e55',3);
  if(force>.01)box(x-w/2,621,w*force/15,9,col,3);
  text(stop?(good?L('Held 15 N  ·  Peak turn 0.66°','撑到 15 N，最大转角 0.66°'):L('Lost two-sided contact at 8.85 N','到 8.85 N 时，一侧松开')):L('Loading the blade','逐渐增加刀刃受力'),x,673,30,stop?col:white,650,'center',680)
 }else text(L('Hold against the upward force','刀刃受力，刀柄不能翘'),x,671,30,white,600,'center')
}
function options(values,active,chosen,y,done){
 const span=641/values.length;
 values.forEach((v,j)=>{
  const x=860+span*(j+.5),on=done?j===chosen:j===active;
  box(x-span/2+5,y-33,span-10,66,on?(done?mint:amber):'#102d44',10,on?null:'#31506a');
  text(v,x,y,30,on?ink:muted,on?700:500,'center',span-15)
 })
}
function tune(u){
 const current=u<.49?find(400):find(107),v=sat((u<.49?u:u-.49)/.49);
 panel(48,L('Outer loop  ·  Change the shape','外层循环　换形状'),'D'+current.id);
 panel(810,L('Inner loop  ·  Try the grasps','内层循环　试抓法'),L('Same shape','形状不动'));
 model(current,419,452,.45+.5*v,24);
 text(L('Tip width','指尖宽度')+'  '+current.p.tip_width_mm.toFixed(1)+' mm',419,667,27,muted,600,'center');
 const p=current.needles.findIndex(r=>r.height===current.height),q=current.knives.findIndex(r=>r.depth===current.depth);
 text(L('Needle   /   tip height above table (mm)','抓针　指尖离桌多高（毫米）'),865,288,28,white,600);
 options(current.needles.map(r=>r.height.toFixed(2)),Math.floor(v*10),p,366,v>=.30);
 text(L('Knife   /   offset from groove centre (mm)','握刀　刀柄偏离凹槽中心多少（毫米）'),865,471,28,white,600);
 options(current.knives.map(r=>r.depth>0?'+'+r.depth:String(r.depth)),Math.floor((v-.3)*12),q,548,v>=.72);
 text(L('← Toward the base','← 靠近指根'),862,618,23,muted);
 text(L('Toward the tips →','靠近指尖 →'),1503,618,23,muted,500,'right');
 text(v<.72?L('Try each position with small errors','每个位置都加一点偏差再试'):L('Keep this pair of grasps','保留绿色的两种抓法'),1181,674,26,v<.72?amber:mint,650,'center');
 footer(L('D400 prefers 2 mm toward the base. D107 prefers 4 mm.','刀柄往指根移多少？D400 选了 2 毫米，D107 选了 4 毫米。'),
 L('Choose the most reliable grasps. Break ties by shaft slip and knife rotation.','先看能否提起针、握稳刀。通过次数相同时，选针滑动更少、刀转动更小的抓法。'))
}
function designs(u){
 const group=u<.3?0:u<.65?1:2;
 const next=data.models.filter(r=>r.round===group);
 const f=group===0?u/.3:group===1?(u-.3)/.35:(u-.65)/.35;
 const chosen=group===0?find(107):find(501);
 const candidate=next[Math.min(next.length-1,Math.floor(sat(f*1.32)*next.length))];
 const champ=group===0?find(107):group===1?find(501):find(510);
 const show=u>.91?chosen:f>.74?champ:candidate;
 const title=[L('5 starting shapes','起点　5 种形状'),L('6 new shapes  ·  Round 1','第一轮　6 个新形状'),L('6 new shapes  ·  Round 2','第二轮　6 个新形状')][group];
 panel(48,u>.91?L('Selected shape','最终选中的形状'):title,show.id?'D'+show.id:'E197');
 model(show,419,445,.40+.53*f,25);
 text(u>.91?L('Tip height 0.15 mm  ·  Handle 8 mm toward base','离桌 0.15 毫米　刀柄往指根移 8 毫米'):f>.74?L('Best of this batch','这批中表现最好'):L('Try both grasps','分别试抓针和刀'),419,668,29,f>.74?mint:muted,600,'center');
 panel(810,L('Worst turn in each batch’s best grip','每批优胜者的最大转角'),L('Smaller is better','越小越好'));
 const leaders=[107,501,510];
 leaders.forEach((id,j)=>{
  const y=308+j*123,entry=find(id),active=j<=group;
  const label=[L('Start','起点'),L('Round 1','第 1 轮'),L('Round 2','第 2 轮')][j];
  text(label,862,y,26,active?white:muted,550);
  text(active?'D'+id:'…',1500,y,25,active&&chosen.id===id?mint:muted,600,'right');
  box(862,y+35,475,18,'#203b50',5);
  if(active){
   const color=id===chosen.id?mint:'#8eabc1';
   box(862,y+35,475*entry.angle/1.30,18,color,5);
   text(entry.angle.toFixed(2)+'°',1500,y+46,36,color,680,'right')
  }
 });
 text(L('Three handle positions  ·  15 N at the blade','每款测 3 个刀柄位置，刀刃受力 15 N'),1181,670,24,muted,550,'center');
 footer(u<.82?L('Each round, make three variations of each of the top two shapes.','每轮留下前两名，各改出三个新形状。'):L('D501, a variant of D400, won in the first round.','从 D400 改出来的 D501 最稳，第二轮没能超过它。'),
 L('17 shapes in all. Each had to lift the shaft and hold the knife before we compared rotation.','一共试了 17 种形状。先看能否提起针、握稳刀，再比较表现最差时刀转了多少。'))
}
function outcome(u){
 const [old,newer]=best.retest;
 panel(48,L('Lift the shaft','把针杆提起来'),L('54 trials','54 次试抓'));
 panel(810,L('Hold the knife under load','让菜刀受力'),L('9 positions','9 个位置'));
 for(let j=0;j<2;j++){
  const row=j?newer:old, y=j?503:301;
  const col=j?mint:'#9ab5cb';
  text('D'+row.id,98,y,32,col,700);text(row.lifts+' / 54',738,y,38,col,680,'right');
  // Counts only, sorted by outcome, not a grid of parameter values.
  for(let k=0;k<54;k++){
   const xx=106+35.8*(k%18),yy=y+48+29*Math.floor(k/18);
   const on=k<54*sat(3*u);
   if(k<row.lifts)circle(xx,yy,8,on?col:edge);
   else{const c=on?red:edge;path([[xx-7,yy-7],[xx+7,yy+7]],c,4);path([[xx-7,yy+7],[xx+7,yy-7]],c,4)}
  }
 }
 text(L('A dot means success. A cross means failure.','一个点代表一次提起，叉号代表失败。'),419,670,24,muted,500,'center');
 const summary=(y,label,prop,max,unit)=>{
  text(label,864,y,27,white,600);
  for(let i=0;i<2;i++){
   const c=i?mint:'#9ab5cb',r=i?newer:old,v=r[prop],yy=y+56+i*56;
   text('D'+r.id,864,yy,25,c,600);
   box(967,yy-9,350,18,'#20394d',4);
   const w=350*v/max*ease(2.6*u);
   if(w>1)box(967,yy-9,w,18,c,4);
   text(v.toFixed(2)+unit,1504,yy,30,c,640,'right')
  }
 };
 summary(289,L('Largest turn','最大转角'),'angle',2.25,'°');
 summary(478,L('Largest final shift','结束时刀柄的最大位移'),'shift',.8,' mm');
 text(L('Both held 15 N at all 9 positions.','两款都在 9 个位置撑到了 15 N。'),1181,670,24,muted,500,'center');
 footer(L('D501 picks up more shafts and turns less. The handle shifts farther.','D501 提针更可靠，刀转得更少，但刀柄滑得更远。'),
 L('Tip heights 0.10–0.20 mm  ·  Handle error ±1 mm  ·  Simulation only, no food or hardware test','指尖离桌 0.10 至 0.20 毫米，刀柄位置误差在 ±1 毫米内。结果来自仿真，尚未实机切菜。'))
}
function draw(t){
 const n=Math.max(0,times.findIndex(v=>v>t)-1),u=sat((t-times[n])/(times[n+1]-times[n]));
 frame(n);
 if(n===0){
  panel(48,L('Pick up a needle','从桌上捏起一根针'),L('Illustration','任务示意'));
  panel(810,L('Cut a carrot','握住菜刀切胡萝卜'),L('Illustration','任务示意'));
  needleTask(419,u);
  knifeView(1181,data.cuts[0],u,false,true);
  footer(L('When a grasp fails, should we change the fingers or the grip?','没抓住，该改夹爪的形状，还是改抓法？'),
   L('We test the same gripper twice. First we change only how it grasps.','先用同一副夹爪做两次对照，只改变抓法。'))
 }else if(n===1){
  panel(48,L('Tip height  ·  0.25 mm','指尖离桌 0.25 毫米'),'D400');
  panel(810,L('Tip height  ·  0.15 mm','指尖离桌 0.15 毫米'),'D400');
  for(let i=0;i<2;i++)pinView(419+i*762,data.pins[i],u,.25);
  footer(L('The higher grip slips off. The lower grip lifts the shaft.','左边刚提起来就滑落了，右边一直夹到最后。'),
    L('Gold circle = 0.8 mm shaft, end on  ·  2 N per jaw  ·  Lift 30 mm and hold for one second','金色圆点是直径 0.8 毫米的针杆截面。每侧用力 2 N，抬升 30 毫米并保持一秒。'))
 }else if(n===2){
  panel(48,L('Centred in the groove','对准凹槽中心'),'D400');
  panel(810,L('2 mm closer to the base','往指根移 2 毫米'),'D400');
  for(let i=0;i<2;i++)knifeView(419+i*762,data.cuts[i],u,!!i);
  footer(L('The same knife and the same grip force. Only the starting position changes.','刀和夹力都一样，只改合拢前刀柄的位置。'),
    L('40 N per jaw  ·  Upward force applied 100 mm from the handle centre  ·  No food model','每侧夹力 40 N。在距柄中心 100 毫米的刀刃上向上施力，模拟切菜时的反力。'))
 }else if(n===3)tune(u);
 else if(n===4)designs(u);
 else outcome(u);
}
window.renderFrame=(t,cn)=>{zh=cn;draw(Math.min(45.999,t));return canvas.toDataURL('image/jpeg',.94).split(',')[1]};
let drawn=-1;
export function drawFilm(t,cn){
 const frame=Math.floor(t*30);
 if(drawn!==frame||zh!==cn){zh=cn;draw(t);drawn=frame}
}
