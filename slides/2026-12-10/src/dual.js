// Short film for the main talk. Each scene can also be stepped through manually.
import * as T from '../../../vendor/three.module.js';
const $=id=>document.getElementById(id), canvas=$('film'),ctx=canvas.getContext('2d');
const data=await (await fetch(new URL('../assets/dual.json',import.meta.url))).json();
const white='#eff8ff',ink='#06121f',muted='#9ab4ca',mint='#57efd1',red='#ff896d',amber='#ffc166',edge='#234057';
let zh=new URLSearchParams(location.search).get('lang')==='zh'||(!location.search && navigator.language.startsWith('zh'));
const L=(en,cn)=>zh?cn:en, sat=x=>Math.max(0,Math.min(1,x)),ease=x=>sat(x)**2*(3-2*sat(x));
const titles=()=>[
 ['One gripper, two jobs','一副夹爪，两件事'],
 ['Why does the needle slip through?','夹爪合上了，为什么没夹住针？'],
 ['How do we change the fingers?','怎样改这对手指？'],
 ['Will the new tips hold the needle?','新指尖夹得住针吗？'],
 ['Will the knife turn in the grip?','切菜时，刀柄会被撬动吗？'],
 ['Where should the handle sit?','刀柄应该放在凹槽的什么位置？'],
 ['What happens at new positions?','换个位置，还能夹住吗？']
].map(t=>L(...t));
const times=[0,5,10,18,24,32,39,46];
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
 text('ZERO GRIPPER',48,55,27,mint,700);
 path([[276,36],[276,74]],edge,2);
 text(titles()[n],310,55,39,white,700,'left',975);
 text(L('SIMULATION','仿真')+'    0'+(n+1)+' / 07',1552,56,22,muted,600,'right');
}
function panel(x,title,tag='',w=742){
 box(x,110,w,608,'#0b1e30',16,edge);
 ctx.save();ctx.beginPath();ctx.rect(x+2,183,w-4,530);ctx.clip();
 const g=ctx.createRadialGradient(x+w/2,448,5,x+w/2,448,400);g.addColorStop(0,'#17354a');g.addColorStop(1,'#0a1b2b');ctx.fillStyle=g;ctx.fillRect(x,183,w,535);
 for(let i=0;i<w;i+=42)path([[x+i,183],[x+i,717]],'#173145',1);
 for(let i=183;i<720;i+=42)path([[x,i],[x+w,i]],'#173145',1);
 ctx.restore();text(title,x+28,147,29,white,650,'left',w*.64);text(tag,x+w-26,148,22,mint,550,'right',w*.32);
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
  const shaft=new T.Mesh(new T.CylinderGeometry(.5,.5,40,32),new T.MeshStandardMaterial({color:0xffca65,emissive:0x996320}));shaft.rotation.z=Math.PI/2;shaft.position.z=82;
  const h=new T.Shape();h.moveTo(-6,-6.5);h.absarc(0,-6.5,6,Math.PI,Math.PI*2,false);h.lineTo(6,6.5);h.absarc(0,6.5,6,0,Math.PI,false);h.closePath();
  const handle=new T.Mesh(new T.ExtrudeGeometry(h,{depth:100,bevelEnabled:false}),new T.MeshStandardMaterial({color:0xf6a440,roughness:.5}));
  handle.quaternion.set(.5,.5,.5,.5);handle.position.set(-50,0,data.p.cradle_at*83.198);
  scene.add(shaft,handle);scene.userData.items={shaft,handle};
 }
 for(const [key,o] of Object.entries(scene.userData.items))o.visible=key===object;
 cam.position.set(-220*Math.cos(spin),-220*Math.sin(spin),95);cam.up.set(0,0,-1);cam.lookAt(0,0,41);
 cam.zoom=object==='handle'?.84:1;cam.updateProjectionMatrix();renderer.render(scene,cam);
 ctx.drawImage(renderer.domElement,x-369,y-260,738,521)
}
function profile(r,x,y,gap){
 ctx.save();ctx.translate(x,y);ctx.scale(5.5,5.5);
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
function tip(x,improved,u){
 const gaps=improved?data.pin:data.old;
 const j=Math.floor(ease(u)*(.9999*(gaps.length-1))),gap=gaps[j];
 const S=46,short=improved?data.p.pad_tip_gap_mm:3,cy=505;
 ctx.save();ctx.beginPath();ctx.rect(x-370,183,740,534);ctx.clip();
 for(const s of [-1,1]){
  ctx.save();ctx.translate(x,cy);ctx.scale(s,1);
  const a=S*(gap/2+1.314),b=(83.198-82)*S;
  box(a,-350,460,350+b,grad(a,0,a+270,0,['#a5bfd5','#587e9c','#34536e']),4);
  box(a-1.314*S,-355,1.314*S,355+b-short*S,grad(a-61,0,a,0,['#79f7da','#219989']),3);
  if(improved && data.spring)box(a-1.314*S-2*S,-6*S,2*S,6*S,amber,3);
  ctx.restore();
 }
 circle(x,cy,23,grad(x-20,cy-20,x+17,cy+18,['#fff7db','#ffc264','#a46319']));
 circle(x-7,cy-8,6,'#fff7cc');
 if(u>.84){
  let ok=improved;
  path([[x,cy+32],[x,612]],ok?mint:red,2,[6,5]);
  text(ok?L('Pinched on both sides','两侧接触，夹住了'):L('No contact','没有碰到针杆'),x,654,32,ok?mint:red,700,'center')
 }
 ctx.restore()
}
function knife(x,y,angle,good,food=false){
 ctx.save();ctx.translate(x,y);
 if(food){
  box(-315,113,632,23,'#ab7450',9);box(-315,109,632,8,'#efbf87',4);
  for(let i=0;i<4;i++){
   const a=100+i*49;circle(a,82,27,'#ec813a');circle(a,82,21,'#ffb05a');circle(a,82,12,'#ff9730');
  }
 }
 if(!food){
  path([[0,0],[353,0]],'#83a6bc',2,[7,7]);
  path([[0,0],[353,-353*Math.tan(Math.PI/18)]],red,4,[11,6]);
  text('10°',325,-95,25,red,650,'center')
 }
 ctx.save();ctx.rotate(-angle*Math.PI/180);
 box(-175,-26,280,52,grad(0,-26,0,26,['#ffd58e','#d88a38','#764112']),14);
 for(let xx of [-154,-115,4])circle(xx,0,6,'#f4ebdb');
 ctx.beginPath();ctx.moveTo(101,-28);ctx.lineTo(181,-28);ctx.quadraticCurveTo(281,-24,342,0);ctx.quadraticCurveTo(293,53,106,56);ctx.closePath();
 ctx.fillStyle=grad(0,-25,0,57,['#a5bed2','#eef8ff','#9cb3c7','#fff']);ctx.fill();
 box(95,-30,19,89,'#7895aa',4);
 if(!food){path([[8,0],[343,0]],'#f9feff',6);circle(342,0,10,good?mint:red)}
 ctx.restore();
 for(let i=-1;i<=1;i+=2){
  let b=i*48;box(b-26,-133,52,184,grad(b-30,-105,b+24,20,['#c9dfed','#7c9fbc','#446988']),8);
  box(b-26,28,52,21,good?mint:'#7f9bb4',4);
 }
 box(-143,-163,286,46,'#456683',6);
 circle(0,0,8,white);
 if(food){arrow(214,148,214,65,amber,6);arrow(0,-230,0,-176,mint,6)}
 ctx.restore()
}
function sample(curve,tau){
 let j=curve.findIndex(q=>q[0]>=tau);
 if(j<0)return curve.at(-1)[1];if(!j)return curve[0][1];
 const a=curve[j-1],b=curve[j];return a[1]+(b[1]-a[1])*(tau-a[0])/(b[0]-a[0])
}
function bars(x,y,label,base,final,max,suffix,u,dec){
 text(label,x,y,28,white,600);
 [base,final].forEach((v,i)=>{
  const Y=y+62+i*83,w=430*v/max*ease(u);
  text(i?L('New','新设计'):L('Previous','原设计'),x,Y,23,muted);
  box(x+124,Y-14,430,28,'#1c3549',5);if(w>1)box(x+124,Y-14,w,28,i?mint:'#86a6c2',5);
  text(v.toFixed(dec)+suffix,x+679,Y,28,i?mint:white,650,'right',115);
 })
}
function draw(time){
 const n=times.slice(1).findIndex(x=>time<x), t=time-times[n],u=t/(times[n+1]-times[n]);
 frame(n);
 if(n===0){
  panel(48,L('Cut a carrot','切胡萝卜'),L('Illustration','示意图'));
  panel(810,L('Hold a needle','夹住细针'),L('1 mm shaft','直径 1 毫米'));
  knife(386,470+40*ease(u*2),0,true,true);
  model(data,1181,448,.68+.3*u,data.pin.at(-1)+23*(1-ease(2*u)),'shaft');
  footer(L('Hold the knife steady. Pinch the needle at the tips.','切菜时刀柄不能翘，夹针时指尖要合紧。'),
         L('Can the same fingers do both?','同一副手指能做到这两件事吗？'));
  }else if(n===3){
  for(let i=0;i<2;i++){
   const x=i?1181:419;
   panel(x-371,i?L('New fingertips','新指尖'):L('Previous fingertips','原指尖'),i?'D400':'E197');
   const k=u<.36?108+Math.floor(16*ease(u/.36)):180+Math.floor(95*ease((u-.36)/.55));
   const [h,gap,_,y,z]=data.lifts[i][k],scale=44-32*ease((u-.3)/.33),base=609;
   ctx.save();ctx.beginPath();ctx.rect(x-370,183,740,534);ctx.clip();
   for(const sign of [-1,1]){
    ctx.save();ctx.translate(x,base-h*scale);ctx.scale(sign,1);
    const pos=(gap/2+1.314)*scale;
    box(pos,-510,15.855*scale,510,grad(pos,0,pos+195,0,['#a5bfd5','#587e9c','#34536e']),3);
    box(gap*scale/2,-515,1.314*scale,515-(i?.25:3)*scale,grad(gap*scale/2,0,pos,0,['#79f7da','#219989']),2);
    ctx.restore()
   }
   circle(x-y*scale,base-z*scale,scale/2,amber);
   box(x-370,base,740,9,'#51728c',0);
   if(u>.71&&i)arrow(x+236,base-9,x+236,base-h*scale,mint,4);
   text(u<.36?L('Closing','闭合'):L('Lift','抬升')+'  '+Math.max(0,z-.5).toFixed(1)+' mm',x,665,31,i?mint:red,700,'center');
   ctx.restore()
  }
  footer(L('The new tips lift the shaft 30 mm and hold it for one second.','新指尖把针杆提起 30 毫米，并保持一秒。'),
         L('Tabletop simulation  ·  1 mm shaft  ·  0.08 mm tip clearance  ·  2 N per jaw','桌面仿真。针杆直径 1 毫米，指尖距桌面 0.08 毫米，每侧夹力 2 N。'));
 }else if(n===1){
  panel(48,L('The last millimetre','指尖最后一毫米'),L('End view','沿针杆看'));
  panel(810,L('Where the pads end','接触垫的位置'),L('Section view','局部放大'));
  tip(419,false,sat(u*1.95));
   box(873,268,612,126,grad(0,268,0,394,['#8bafca','#53728e']),5);
   box(873,394,387,61,'#36c9b2',3);circle(1429,475,24,amber);
   path([[1260,416],[1260,555]],muted,2,[5,5]);path([[1485,398],[1485,555]],muted,2,[5,5]);
   arrow(1372,535,1262,535,white,3);arrow(1372,535,1483,535,white,3);
   text('3 mm',1372,578,30,white,700,'center');
   text(L('Contact pad','接触垫'),1065,425,27,ink,700,'center');
   text(L('Needle shaft','针杆截面'),1432,645,26,amber,550,'center');
  footer(L('The jaws close, but the pads stop short of the needle.','夹爪合上了，接触垫却够不到针。'),
    L('The gold circle is the end of a 1 mm shaft. The green surfaces provide the grip.','金色圆点是直径 1 毫米的针杆截面，绿色是接触垫。'));
 }else if(n===2){
  const idx=Math.min(data.models.length-1,Math.floor(sat(u*1.25)*data.models.length));
  const selected=u>.80,r=selected?data:data.models[idx];
  panel(48,selected?L('Revised fingertips','延长接触垫后'):L('Candidate geometry','候选形状'),'D'+r.id);
  panel(810,L('Search history','优化过程'),L('Best screening score','最高筛选分'));
  model(r,419,446,.25+u*.91,28);
  const c=[mint,amber,'#94afff'],names=['CEM',L('Top 3','前三名变异'),L('Top 6','前六名变异')];
  const keys=['cem','top3','local'],xs=[905,1126,1347],Y=v=>527-(v-.875)*8500;
  for(let i=0;i<3;i++){
   const v=.88+i*.01,y=Y(v);
   path([[906,y],[1357,y]],edge,2,[5,6]);text(v.toFixed(2),890,y,21,muted,400,'right')
  }
  const progress=2*sat((u-.08)/.62);
  keys.forEach((key,k)=>{
   const v=data.history[key];
   text(names[k],865+k*221,244,25,c[k],650);
   let pts=[[xs[0],Y(v[0])]];
   for(let j=1;j<=2;j++){
    const q=sat(progress-j+1);
    if(q>0)pts.push([xs[j-1]+221*q,Y(v[j-1]+(v[j]-v[j-1])*q)])
   }
   path(pts,c[k],4);for(const p of pts)circle(...p,6,c[k]);
   if(progress===2)text(v[2].toFixed(3),1515,325+k*68,26,c[k],700,'right')
  });
  xs.forEach((x,j)=>text([24,36,48][j],x,558,24,white,600,'center'));
  text(L('Designs per method','每种方法评估的设计数'),1126,610,23,muted,500,'center');
  text(L('All three start with the same 24 designs.','三种方法从同一批 24 个设计出发。'),1181,669,25,white,500,'center');
  footer(u<.62?L('Change the tips and ridges. Test each design.','改变指尖和凸棱的形状，逐个测试。'):L('The top-three strategy held the most cutting torque but missed two shafts.','前三名变异法选出的夹爪最能抗撬，但有两次没夹住针。'),
    u<.62?L('First check the pinch and resistance to twisting. Test cutting torque separately.','初筛看夹针和抗扭转能力。切菜方向的力矩要单独复测。'):L('Keep the D209 cradle. Extend the pads by 0.76 mm to make D400.','保留 D209 的凹槽，再把接触垫延长 0.76 毫米，得到 D400。'));
 }else if(n===4){
  const tau=u<.44?.42*ease(u/.44):.42+1.58*ease((u-.44)/.4);
  const a=data.flat,b=data.cut;
  [a,b].forEach((curve,i)=>{
   const x=48+762*i, load=Math.min(tau,curve.at(-1)[0]),degree=sample(curve,load),fail=degree>=10;
   panel(x,i?L('New gripper','新夹爪'):L('Flat parallel jaws','普通平行夹爪'),L('Side view','侧视示意'));
   knife(x+337,439,degree,!!i);
   const c=fail?red:mint;
   text(load.toFixed(2)+' N·m',x+35,600,38,c,700);
   text(degree.toFixed(1)+'°',x+700,600,36,c,700,'right');
   box(x+35,655,665,15,edge,6);box(x+35,655,Math.max(1,665*load/2),15,c,6);
   if(fail)text(L('Limit reached','已越线'),x+370,600,26,red,600,'center')
  });
  footer(u<.47?L('Watch the blade. The red line marks a 10° turn.','看刀尖。红线标出了刀柄转动 10° 的位置。'):
   L('The flat grip slips. The new grip holds to the test limit.','平行夹爪先失稳，新夹爪撑到了测试上限。'),
   L('Measured handle rotation  ·  12 × 25 mm handle  ·  40 N per jaw  ·  Illustrative blade','模拟刀柄受到撬动时的转角。刀柄截面 12 × 25 毫米，每侧夹力 40 N，刀刃为示意。'));
 }else if(n===5){
  panel(48,L('Grip the handle','抓住刀柄'),L('D400  ·  40 N / jaw','D400  ·  每侧 40 N'));
  panel(810,L('Push up on the blade','向上顶刀刃'),L('Load test','载荷测试'));
  model(data,419,450,.65+.4*u,12,'handle');
  const [force,angle,shift]=data.force[Math.floor(499*sat(u*1.23))];
  knife(1135,436,angle,true);
  if(force>.1)arrow(1349,582,1349,508,amber,5);
  text(force.toFixed(1)+' N',1349,614,32,amber,650,'center');
  text(L('Turn','转角')+'  '+angle.toFixed(2)+'°',863,657,27,mint,600);
  text(L('Shift','位移')+'  '+shift.toFixed(2)+' mm',1500,657,27,mint,600,'right');
  footer(L('Start 2 mm closer to the finger base. The knife turns less than 1°.','让刀柄从凹槽中心向指根偏 2 毫米，受力后转角不到 1°。'),
         L('Gravity on after closure  ·  100 g blade  ·  Force applied 100 mm from the handle centre  ·  No food model','闭合后开启重力。刀刃模型重 100 克，施力点距刀柄中心 100 毫米，未模拟食材。'));
 }else{
  panel(48,L('Needle shaft','针杆'),L('Passes','通过数'));
  panel(810,L('Knife handle','刀柄'),L('Mean torque','平均力矩'));
  const a=data.ref,b=data.stats;
  bars(79,305,L('Four pulls per placement','每个位置向四个方向拉'),a.pin_pass,b.pin_pass,6,' / 6',u*3,0);
  bars(840,305,L('Cutting torque held','切菜方向能承受的力矩'),a.cut_mean,b.cut_mean,2,' N·m',u*3,2);
  text(L('2 diameters × 3 positions','2 种直径 × 3 个位置'),419,612,28,muted,500,'center');
  text(L('7 handles × 2 positions','7 种刀柄 × 2 个位置'),1181,612,28,muted,500,'center');
  footer(L('More shafts held. Average cutting torque fell slightly.','夹住的针杆更多，平均抗撬力矩略有下降。'),
   L('E197 vs D400  ·  Pre-positioned objects  ·  Cutting torque capped at 2 N·m','E197 与 D400 在全新位置复测。物体预先放好，切菜方向的测试上限为 2 N·m。'));
 }
}
window.renderFrame=(t,cn)=>{zh=cn;draw(Math.min(45.999,t));return canvas.toDataURL('image/jpeg',.94).split(',')[1]};
let drawn=-1;
export function drawFilm(t,cn){
 const frame=Math.floor(t*30);
 if(drawn!==frame||zh!==cn){zh=cn;draw(t);drawn=frame}
}
draw(0);
