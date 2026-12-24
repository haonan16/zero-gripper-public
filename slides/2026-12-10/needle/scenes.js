import {geometry,rad,boundary,height,pose,point,toWorld,width,surfaces,clamp} from './engine.mjs';
export const $=id=>document.getElementById(id);
let ctx=$('film').getContext('2d'),cn=true;
export const L=(en,zh)=>cn?zh:en,lang=b=>{cn=b};
const ink='#191c1e',red='#a3242a',muted='#59636c',blue='#486579',line='#d9dddf',amber='#cb8e24',gold='#9b5c0c',paper='#f6f6f5',green='#315f60';
const pi=Math.PI,sat=t=>clamp(t,0,1),smooth=t=>sat(t)**2*(3-2*sat(t));
function txt(s,x,y,z=26,c=ink,b=500,a='left',m=1504){
 ctx.fillStyle=c;ctx.font=b+' '+z+'px Arial,"Noto Sans CJK SC",sans-serif';ctx.textAlign=a;ctx.textBaseline='middle';ctx.fillText(s,x,y,m)
}
function path(p,c,w=2,d=[]){
 ctx.beginPath();for(const [x,y] of p)ctx.lineTo(x,y);ctx.strokeStyle=c;ctx.lineWidth=w;ctx.lineCap='round';ctx.lineJoin='round';ctx.setLineDash(d);ctx.stroke();ctx.setLineDash([])
}
function poly(p,c,edge,w=1.3){ctx.beginPath();for(const q of p)ctx.lineTo(...q);ctx.closePath();ctx.fillStyle=c;ctx.fill();if(edge)path([...p,p[0]],edge,w)}
function rect(x,y,w,h,c=paper,r=6,e){ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fillStyle=c;ctx.fill();if(e){ctx.strokeStyle=e;ctx.lineWidth=1.5;ctx.stroke()}}
function dot(x,y,r,c,fill=true,w=3){ctx.beginPath();ctx.arc(x,y,r,0,2*pi);if(fill){ctx.fillStyle=c;ctx.fill()}else{ctx.strokeStyle=c;ctx.lineWidth=w;ctx.stroke()}}
function seq(n,fn){return Array.from({length:n},(_,i)=>fn(i/(n-1),i))}
function cut(x,y,w,h){ctx.save();ctx.beginPath();ctx.rect(x,y,w,h);ctx.clip()}
function arrow(x,y,a,b,c=red,w=3){const t=Math.atan2(b-y,a-x);path([[x,y],[a,b]],c,w);path([[a-12*Math.cos(t-.53),b-12*Math.sin(t-.53)],[a,b],[a-12*Math.cos(t+.53),b-12*Math.sin(t+.53)]],c,w)}
const url=name=>new URL('../assets/needle/'+name+'.json',import.meta.url);
async function json(name){const r=await fetch(url(name));if(!r.ok)throw Error(name);return r.json()}
const tracks=new Map();
export function track(i,rigid=false){
 const name='replay/'+(rigid===2?'revised':rigid?'rigid':'passive')+'-'+i;
 if(!tracks.has(name))tracks.set(name,json(name));
 return tracks.get(name)
}
export const [data,old,slim,full,aligned,checks,sites,uncut,cutback]=await Promise.all(['lineage','D501','parallel','full','aligned','checks','stations','uncut','cutback'].map(json));
export const design=data.archive[data.winner].d;
const gallery=[0,7,14,21,28,35],films=await Promise.all([...gallery,17].map(i=>track(i))),locked=await track(17,true);
export const durations=[6,9,9,8,10,10,10,9,11];
export const titles=()=>[
 L('Can one gripper follow the curve of every needle?','换一根弯针，同一副夹爪还能穿过去吗？'),
 L('The tip clears the fabric. The jaw catches it.','针尖穿过去了，夹爪却撞上了布。'),
 L('A small tilt can send the tip off course.','夹面歪了一点，针尖就偏了。'),
 L('Let the pad tilt as the jaws close.','让指垫在夹紧时，自己贴合针身。'),
 L('Which changes helped the gripper?','哪些改动让夹爪更稳？'),
 L('Same jaws, six different passes.','同一套指尖，换针，也换接缝。'),
 L('The first design missed all six small-needle cases.','初选方案遇到最小的弯针，六次都没穿过。'),
 L('Does the same needle work along a seam?','沿同一条缝换三个位置，结果一样吗？'),
 L('Can we clear the smallest needle by trimming the support?','给小针腾出 2.4 mm，能穿过去吗？')
];
const domainLabel=c=>c.domain==='cloth'?L('Garment','衣料'):L('Phantom','仿体');
export const surfaceLabel=s=>cn?surfaces[s].name:surfaces[s].en;
function frame(i){
 ctx.fillStyle='#fff';ctx.fillRect(0,0,1600,900);
 txt('ZERO GRIPPER',48,40,22,red,700);path([[244,40],[1130,40]],line,1.5);
 txt([L('TASK','任务'),L('BASELINE','基线'),L('HANDOFF','换手'),L('MECHANISM','机构示意'),L('DESIGN SEARCH','设计搜索'),L('REPLAYS','动力学回放'),L('RESULTS','仿真结果'),L('THREE POSITIONS','三点复查'),L('REVISION','改版复测')][i]+'     /     0'+(i+1)+'   —   09',1552,40,21,muted,600,'right');
 txt(titles()[i],48,109,50,ink,700)
}
function foot(a,b){
 txt(a,800,786,35,ink,650,'center',1490);txt(b,800,848,25,muted,400,'center',1490)
}
function panel(x,name,tag){
 rect(x,171,740,552,paper,7,line);txt(name,x+25,211,29,ink,650,'left',470);txt(tag,x+715,211,22,red,600,'right',248);
 path([[x+25,247],[x+715,247]],line,1.4)
}
function wire(p,s=6){
 path(p,'#533e25',s+3);path(p,'#e6b34e',s);path(p.map(([x,y])=>[x,y-1]),'#ffe9aa',s*.25);
 dot(...p.at(-1),s*.82,'#754b73');dot(...p[0],s*.9,red)
}
function garment(x,y,k,active){
 ctx.save();ctx.translate(x,y);
 const dark=active?'#46657a':'#8798a6',light=active?'#c0d3dd':'#e2e7eb',stitch=active?red:'#8a959e';
 if(k===0){
  const shape=[[-31,-78],[-92,-53],[-120,1],[-74,25],[-61,7],[-61,90],[61,90],[61,7],[74,25],[120,1],[92,-53],[31,-78],...seq(17,t=>[31*Math.cos(t*pi),-78+22*Math.sin(t*pi)])];
  poly(shape,light,dark,3);path(seq(17,t=>[39*Math.cos(t*pi),-75+29*Math.sin(t*pi)]),dark,2);
  path([[-61,79],[61,79]],dark,2,[5,5]);path([[-106,-13],[-70,6]],dark,2);path([[106,-13],[70,6]],dark,2);
  path([[-40,23],[40,23]],stitch,5,[8,6]);dot(0,23,15,stitch,false,2.5)
 }else if(k===1){
  ctx.rotate(.27);
  poly([[-65,-85],[65,-85],[49,36],[-49,36]],light,dark,3);
  path([[-52,-72],[-39,27]],dark,2,[5,5]);rect(-55,24,110,48,light,4,dark);
  path([[-49,34],[49,34]],stitch,4,[6,5]);dot(34,54,7,dark);dot(-17,34,15,stitch,false,2)
 }else{
  poly([[-54,-82],[54,-82],[102,78],[-102,78]],light,dark,3);
  rect(-56,-86,112,23,light,1,dark);path([[-21,-63],[-45,60]],dark,2);path([[24,-63],[49,60]],dark,2);
  path([[-96,61],[96,61]],stitch,4,[6,6]);dot(51,61,15,stitch,false,2)
 }
 ctx.restore()
}
function task(u){
 const n=Math.min(2,Math.floor(u*3));
 for(const [i,name] of [L('Needle geometry','针形'),L('Garment seam','衣服上的接缝'),L('Phantom slit','伤口仿体的裂口')].entries()){
  const y=178+i*186;rect(48,y,1504,174,i===1?'#f2f4f5':'#f8f8f7',6);txt(name,77,y+84,29,ink,650,'left',272);
  path([[351,y+30],[351,y+144]],line,2)
 }
 for(let j=0;j<3;j++){
  const x=546+j*400,on=j===n,col=on?red:muted;
  const r=[50,62,79][j],a=[135,150,180][j],p=seq(65,t=>[x+r*Math.sin((.5-t)*a*rad),219+r*Math.cos((.5-t)*a*rad)-r*Math.cos(a*rad/2)*.6]);
  wire(p,4+j*1.6);txt(['R12 · 135°','R16 · 150°','R18 · 180°'][j],x,323,23,col,650,'center');
  ctx.save();ctx.translate(x-45,449);ctx.scale(.78,.78);garment(0,0,j,on);ctx.restore();
  txt([L('Front','衣身'),L('Cuff','袖口'),L('Hem','裙摆折边')][j],x+95,449,24,col,600,'center',140);
  rect(x-140,576,280,85,on?'#f3ded5':'#ece5df',11,'#d7c7bd');
  const seam=seq(51,t=>[x+222*(t-.5),618+[0,20*(1-6*(t-.5)**2),16*Math.sin(2*pi*t)][j]]);
  path(seam,'#cdafa7',12);path(seam,on?red:'#85665e',4);
  txt([L('Straight','直线'),L('Curved','弧形'),L('S-shaped','S 形')][j],x,697,24,col,600,'center');
  if(on)rect(x-133,169,266,5,red,0)
 }
 foot(L('Drive the tip in, take it from the other side, then pull the eye through.','第一只手送针，第二只手接住，再把针尾带出来。'),L('One local pass per trial. Two identical grippers. Needle radius in mm.','每次只看一针。两只手使用同一款夹爪，R 表示针的曲率半径，单位为毫米。'))
}
function matrix(row,k){
 const [X,Y,Z,w,x,y,z]=row.slice(k,k+7);
 return (a,b,c)=>[X+(1-2*(y*y+z*z))*a+2*(x*y-w*z)*b+2*(x*z+w*y)*c,Y+2*(x*y+w*z)*a+(1-2*(x*x+z*z))*b+2*(y*z-w*x)*c,Z+2*(x*z-w*y)*a+2*(y*z+w*x)*b+(1-2*(x*x+y*y))*c]
}
const colors=['#536c82','#8ba1b3','#b4c3ce','#70899e'];
function prism(xform,stations,y0,y1,pad=false,second=false){
 const vs=stations.flatMap(([s,w])=>[[-w/2,y0],[w/2,y0],[w/2,y1],[-w/2,y1]].map(([x,y])=>xform(x,y,s)));
 const faces=[[0,1,2,3],[vs.length-4,vs.length-3,vs.length-2,vs.length-1]];
 for(let j=0;j<stations.length-1;j++)for(let k=0;k<4;k++){const a=4*j+k,b=4*j+(k+1)%4;faces.push([a,b,b+4,a+4])}
 return faces.map((ids,j)=>[ids.map(i=>vs[i]),pad?['#f2c76e','#b57619','#d8982b','#edbc5c'][j%4]:colors[(j+(second?1:0))%4],pad?'#a77418':'#587086'])
}
function recordedParts(row,d){
 const faces=[];
 for(let j=0;j<4;j++){
  const sign=j%2?-1:1;
  const beam=matrix(row,j*7),shoe=matrix(row,35+7*j);
  faces.push(...prism(beam,[[83.198-(d.trim||0),d.w],[83.198-d.neck,d.w],[37.198,d.root],[0,d.root]],sign*(1.314-d.thick),sign*(1.314-d.t-1.25),false,j>1));
  faces.push(...prism(shoe,[[d.pivot-d.setback,d.w-.6],[d.pivot-d.length,d.w-.6]],-d.t/2,d.t/2,true,j>1))
 }
 return faces
}
function baseParts(row,shapes){
 const faces=[];
 for(const who of [0,14])for(let j=0;j<4;j++){
  const fn=matrix(row,who+(j%2)*7),[v,f]=shapes[j],points=[];
  for(let k=0;k<v.length;k+=3)points.push(fn(...v.slice(k,k+3)));
  for(let k=0;k<f.length;k+=3)faces.push([f.slice(k,k+3).map(i=>points[i]),j>=2?'#d9a23e':(who?'#657e93':'#90a4b5'),null])
 }
 return faces
}
function projection(x,y,scale,yaw,pitch){
 const a=Math.cos(yaw),b=Math.sin(yaw),c=Math.cos(pitch),d=Math.sin(pitch);
 return {map:([u,v,z])=>[x+scale*(a*u-b*v),y-scale*(z*c+d*(b*u+a*v))],dep:([u,v,z])=>c*(b*u+a*v)-d*z}
}
function solids(faces,map,dep){
 const sorted=faces.map(([ps,col,ed])=>[ps.reduce((n,p)=>n+dep(p),0)/ps.length,ps,col,ed]).sort((a,b)=>b[0]-a[0]);
 for(const [,ps,col,ed]of sorted){const p=ps.map(map);poly(p,col,ed||col,ed?1.1:.85)}
}
function surface(g,map,small=false){
 const s=g.s,cloth=s.domain==='cloth',edge=cloth?'#8099aa':'#c49988';
 const at=(x,y)=>map([x,y,height(s,x,y)]);
 for(const side of [-1,1]){
  const edgeX=y=>boundary(s,y)+side*s.gap/2;
  const rows=seq(33,t=>36*(t-.5));
  const border=rows.map(y=>at(edgeX(y),y));
  const outside=rows.map(y=>at(26*side,y));
  poly([...border,...outside.reverse()],cloth?'#d4e0e6':'#efddd4',edge);
  if(cloth&&!small){
   for(const y of rows)path([at(edgeX(y),y),at(26*side,y)],'#bdcdd6',1);
   for(let k=1;k<=18;k++)path(rows.map(y=>at(edgeX(y)+(side*26-edgeX(y))*k/18,y)),'#bcced9',1)
  }
  path(border,cloth?'#587b95':'#a56456',small?2:3);
  const x=side*g.half,P=at(x,0);
  dot(...P,small?4:6,'white');dot(...P,small?4:6,red,false,2.4)
 }
}
function passScene({c,faces,needle,contact,x,y,w,h,yaw=.33,pitch=.29,zoom=1,small=false,stage,trace}){
 cut(x,y,w,h);
 const g=geometry(c);
 const high=Math.max(...needle.map(([a,b,z])=>z*Math.cos(pitch)+(a*Math.sin(yaw)+b*Math.cos(yaw))*Math.sin(pitch)));
 const scale=Math.min(w/(2*Math.max(33,c.r*1.14)),h/(c.r*1.67+9),h*.666/Math.max(high+2,10))*zoom;
 const {map,dep}=projection(x+w/2,y+h*.735,scale,yaw,pitch);
 surface(g,map,small);
 const ideal=seq(81,t=>{const [a,b]=point(g,(t-.5)*2.6);return map([a,0,b])});
 path(ideal,'#b76a69',1.8,[5,6]);
 solids(faces,map,dep);
 const p=needle.map(map),eye=p.at(-1);
 if(stage!=null){
  const trail=[map([-41,0,33])];
  if(stage>0)trail.push(map([-g.half,0,height(g.s,-g.half,0)]));
  if(stage>1)trail.push(map([0,0,g.oz-g.R]),map([g.half,0,height(g.s,g.half,0)]));
  path([...trail,eye],'#80527a',small?1.7:2.7)
 }
 wire(p,Math.max(3,Math.min(9,c.dia*scale)));
 if(trace){path(trace.map(map),red,small?2:3);if(!small&&trace.length>1)dot(...p[0],19,red,false,3)}
 if(contact){const a=map(contact);dot(...a,small?16:25,red,false,4);dot(...a,5,red);if(!small)arrow(a[0]+63,a[1]-64,a[0]+21,a[1]-21)}
 ctx.restore()
}
function real(t,c,u,box,extras={}){
 const f=t.frames,i=Math.min(f.length-1,Math.floor(sat(u)*(f.length-1))),row=f[i],op=matrix(row,28),g=geometry(c);
 const pts=seq(73,v=>op(-c.r*Math.sin(g.span*v),0,-c.r*Math.cos(g.span*v)));
 const stage=pts.at(-1)[0]>g.half&&pts.at(-1)[2]>g.oz-c.r+2?2:pts.at(-1)[2]<g.oz-c.r+2?1:0;
 const faces=t.shapes?baseParts(row,t.shapes):recordedParts(row,{...design,trim:t.r.trim||0});
 const contact=u>=.99?t.r.contact:null;
 const trace=!t.r.success&&t.r.reason==='tip off path'?f.slice(0,i+1).map(a=>matrix(a,28)(0,0,-c.r)):null;
 passScene({c,needle:pts,faces,contact,...box,...extras,stage,trace})
}
function pairScene(u,first){
 const c=first?{r:22,dia:.6,arc:135,surface:0}:data.test[17];
 const cases=first?[old,slim]:[locked,films.at(-1)];
 const captions=first?[L('Old fork','原来的宽叉指'),L('Mirrored fingers','换成两根窄指')]:[L('Pad locked','锁住指垫'),L('Pad free to tilt','指垫可以被动转动')];
 const clock=sat(u/.88)*7.3;
 for(const [j,r] of cases.entries()){
  const x=48+764*j,v=sat(clock*1000/Math.max(1,r.r.at));
  panel(x,captions[j],first?L('Flat seam','平布直缝'):L('S-shaped slit','S 形裂口'));
  real(r,c,v,{x:x+2,y:250,w:736,h:388},{yaw:first?.39:.27,pitch:first?.35:.32,zoom:1.07});
  const done=v>=1,fail=!r.r.success;
  const msg=done?(fail?(first?L('Contact at 1.19 s','1.19 秒，叉指撞到布边'):L('Tip error exceeds 3 mm','针尖偏离轨迹超过 3 mm')):L('The eye cleared both targets','针尾通过两个目标点')):clock<1.4?L('Driving the tip','送针'):clock<5.7?L('Passing the needle','接针、松开第一只手'):L('Pulling the eye out','带出针尾');
  txt(msg,x+370,674,27,done?(fail?red:green):muted,630,'center',690)
 }
 if(first)foot(L('The narrower jaws cleared all 16 flat-panel trials. The fork cleared 6.','同样的抓法，宽叉指通过 6 / 16，窄指通过 16 / 16。'),L('MuJoCo replay  ·  R22 mm, Ø0.60 mm, 135°  ·  4 N per jaw  ·  Red dots mark the targets.','MuJoCo 回放　·　R22 mm，直径 0.60 mm，弧角 135°　·　每侧 4 N　·　红圈为进出针目标。'));
 else foot(L('Only the joint changes. Peak tip error with a free pad was 0.51 mm.','只改变转轴能否活动。放开转轴后，这一针的最大偏差是 0.51 mm。'),L('MuJoCo  ·  R22 mm, Ø0.90 mm  ·  Each pad tilted 1.5° in opposite directions. The left replay stops at failure.','MuJoCo　·　R22 mm，直径 0.90 mm　·　两块垫各向相反方向偏 1.5°，左侧在失败时停住。'))
}
function mechanism(u){
 panel(48,L('One command closes both jaws','一个输入，带动两侧合拢'),L('Side view','侧面示意'));
 panel(812,L('The pivot balances the load','接触力推动指垫转动'),L('Enlarged detail','局部放大'));
 const a=smooth(u*3.2),b=smooth((u-.32)*3.4);
 for(const j of [0,1]){
  const center=418+j*764;
  for(const k of [-1,1]){
   const x=center+k*((j?70:59)+63*(1-a));
   const p=x-k*(j?48:33);
   rect(x+(k<0?-54:0),271,54,292,'#8da2b4',4,'#516b80');
   rect(x+(k<0?-11:-52),412,63,42,'#617d92',4);
   ctx.save();ctx.translate(p,433);ctx.rotate(-k*(j?1-b:1)*.118);
   rect(-14,-120,28,229,'#e1a740',5,'#ac741a');
   for(let l=-105;l<95;l+=14)path([[-10,l+8],[10,l]],'#f1c66d',2);
   ctx.restore();dot(p,433,11,'#fcfaf4');dot(p,433,11,'#445d73',false,4);dot(p,433,3,'#445d73');
   if(!j)arrow(center+k*225,357,x+k*70,357,red,4);
   if(j){const len=90-43*b;for(const y of [377,487])arrow(center+k*(y<400?len+66:64+42*b),y,center+k*27,y,red,3)}
  }
  rect(center-8,305,16,271,'#bfc5c9',8,'#576675');path([[center-3,313],[center-3,563]],'#fff',3);
  txt(j?L('A spring returns the pad to center','弹簧回中，转角限制在 ±2.07°'):L('PLA backing  ·  TPU contact pad','蓝灰色 PLA 支撑，金色 TPU 贴针'),center,625,27,ink,600,'center',687);
  txt(j?L('Travel ±2.07°  ·  no extra motor','无需增加电机'):L('3.84 mm tip  ·  0.74 mm pad','指尖宽 3.84 mm，垫厚 0.74 mm'),center,674,23,muted,450,'center',690);
 }
 foot(L('The needle needs no special fitting. The joint sits in the gripper.','针身不加卡扣，活动结构都在夹爪上。'),L('Concept sketch with exaggerated angles. The dynamic model treats the pad as a rigid shoe on a spring.','角度为示意而放大。动力学中，指垫按刚性块加弹簧铰链处理，尚未标定 TPU 材料。'))
}
function tree(u){
 const cards=[[0,52,368],[1,308,368],[2,603,178],[3,603,311],[4,603,444],[5,603,577],[104,889,577],[119,1175,577]];
 const names=[L('Flat','平指'),L('Taper','收窄'),L('Split pad','分段垫'),L('Pivot','加转轴'),L('Split + pivot','分段加转轴'),L('Long pivot pad','长垫加转轴'),L('Tune pivot','微调转轴'),L('Thin pad','减薄指垫')];
 const sizes=[206,211,240,240,240,238,238,366];
 for(const [i,[id,x,y]] of cards.entries()){
  const r=data.archive[id],on=u*1.3>i/9,w=sizes[i],active=[0,1,5,104,119].includes(id)&&on;
  if(i){
   const par=cards.findIndex(a=>a[0]===r.parent),[,px,py]=cards[par],front=px+sizes[par],m=(front+x)/2;
   path([[front,py+58],[m,py+58],[m,y+58],[x,y+58]],active?red:line,active?3:2)
  }
  ctx.save();ctx.globalAlpha=on?1:.32;rect(x,y,w,115,id===119?'#fbf0ed':paper,6,active?'#c17a75':line);
  const t=x+32,D=r.d,wt=1.45*D.w;
  poly([[t-16,y+17],[t+16,y+17],[t+wt,y+56],[t+wt,y+98],[t-wt,y+98],[t-wt,y+56]],'#91a5b7','#637c91');
  rect(t-wt+1,y+98-D.length*2.7,2*wt-2,D.length*2.7,'#dfaa4b',1);
  if(D.cut)rect(t-wt,y+77,2*wt,6,'#91a5b7',0);
  if(D.limit)dot(t,y+98-D.pivot*2.7,4,ink);
  txt(names[i],x+63,y+37,24,ink,650,'left',w-75);txt(r.pass+' / 16',x+63,y+80,27,active?red:muted,650);
  if(id===119)txt(L('Selected','入选'),x+w-19,y+80,23,red,650,'right');
  ctx.restore()
 }
 txt(L('Outer loop','外层选结构'),930,222,29,red,650);txt(L('Keep promising branches and vary their dimensions.','保留各分支的优胜者，再调整尺寸。'),930,271,26,ink,500,'left',597);
 txt(L('Inner loop','内层选抓法'),930,367,29,red,650);txt(L('Try grip positions, wrist angles and handoff timing.','逐个试夹持点、腕角和交接时机。'),930,416,26,ink,500,'left',597);
 txt(L('Each node shows passes on the same 16 development cases.','每个节点下方是初筛通过数。'),930,492,23,muted,500,'left',596);
 foot(L('The long moving pad passed 15 of 16 screening cases.','长指垫加转轴，调好尺寸后通过了 16 组初筛中的 15 组。'),L('Selected branches only. An LLM proposed concepts. Code varied dimensions and scored each grasp in a simplified model.','这里只画关键分支。LLM 提出结构，程序变异尺寸，用简化模型筛选抓法，再做动力学复查。'))
}
function montage(u){
 for(let j=0;j<6;j++){
  const x=48+506*(j%3),y=165+288*Math.floor(j/3),r=films[j],i=gallery[j],c=data.test[i];
  rect(x,y,490,275,paper,6,line);txt(surfaceLabel(c.surface),x+16,y+27,24,ink,650,'left',250);txt('R'+c.r+'   ·   '+c.arc+'°',x+472,y+27,21,muted,550,'right');
  const k=sat((u-.017*j)/.76),a=sat(k*7300/r.r.at);
  real(r,c,a,{x:x+2,y:y+49,w:486,h:183},{small:true,zoom:1.13,pitch:.39,yaw:.28});
  const msg=a<1?L('In progress','进行中'):r.r.success?L('Passed','通过')+'   '+r.r.peak.toFixed(2)+' mm':r.r.contact?L('Jaw hit the surface','指尖碰到表面'):L('Tip left the path','针尖偏离轨迹');
  txt(msg,x+245,y+251,22,a<1?muted:r.r.success?green:red,620,'center',450)
 }
 foot(L('One local pass on each seam or slit. Two of these six examples fail.','这六个例子里，有两针没能完成。'),L('MuJoCo replays  ·  The red point is the tip. The purple line illustrates the thread. Values show peak tip error.','MuJoCo 回放　·　红点是针尖，紫线示意牵线，数值为针尖最大偏差。失败时画面停住。'))
}
const count=(rows,key)=>rows.filter(r=>r.variant===key&&r.success).length;
function results(u){
 rect(48,172,875,557,paper,6,line);
 txt(L('One cell per local pass','一格代表一次局部穿针'),76,209,25,ink,650);
 txt(L('Cloth','衣料'),456,209,22,blue,650,'center');txt(L('Phantom','伤口仿体'),742,209,22,blue,650,'center');
 for(let j=0;j<6;j++)txt([L('Body','衣身'),L('Cuff','袖口'),L('Hem','折边'),L('Line','直线'),L('Arc','弧形'),L('S','S 形')][j],362+94*j,258,22,muted,550,'center');
 path([[595,235],[595,646]],line,2);
 for(let i=0;i<6;i++){
  const c=data.test[i*6],y=312+59*i;
  txt('R'+c.r+'  ·  '+c.arc+'°',77,y,24,i===0?red:ink,650);
  txt('Ø'+c.dia.toFixed(2),221,y,21,muted,450);
  for(let j=0;j<6;j++){
   const x=362+94*j,r=full.find(r=>r.case===i*6+j&&r.variant==='winner'),ok=r.success;
   const a=u>.38*(i*6+j)/36;
   rect(x-36,y-21,72,42,a?(ok?'#dbe8e8':'#f2dcd8'):'#e7e7e7',5);
   if(a){if(ok)path([[x-10,y],[x-3,y+7],[x+10,y-8]],green,3.6);else{path([[x-7,y-7],[x+7,y+7]],red,3.5);path([[x+7,y-7],[x-7,y+7]],red,3.5)}}
  }
 }
 txt(L('6 collisions  ·  4 path errors  ·  1 excessive contact penetration','6 次碰撞　·　4 次针尖偏移　·　1 次接触穿透超限'),76,686,23,muted,550,'left',819);
 txt(L('Passes with 1.5° pad errors','夹面各偏 1.5° 时'),975,210,31,ink,680);
 const bars=[[L('Locked, matched motion','锁轴，同轨迹'),count(full,'samePath')],[L('Pivot, fixed grasp','转轴，固定抓法'),count(checks.record,'fixed')],[L('Pivot, chosen grasp','转轴，逐例选抓法'),count(full,'winner')]];
 for(const [j,[name,n]]of bars.entries()){
  const y=279+92*j;txt(name,975,y,25,ink,540,'left',389);txt(n+' / 36',1530,y,28,j===2?red:ink,650,'right');
  rect(975,y+25,555,13,'#e9ebec',2);rect(975,y+25,555*n/36*smooth((u-.1*j)*4),13,j===2?red:'#617e92',2)
 }
 path([[975,534],[1530,534]],line,2);
 txt(L('With aligned pads','夹面完全对齐时'),975,585,29,ink,650);
 txt(L('Locked 29 / 36    ·    Pivot 25 / 36','同轨迹锁轴 29 / 36，转轴 25 / 36'),975,646,27,red,650,'left',557);
 txt(L('Same commanded paths in both conditions.','保持相同的腕部运动和交接时机。'),975,697,22,muted,500,'left',550);
 foot(L('The pivot helped with misalignment. Perfect alignment favored locked pads.','有偏角时，转轴有帮助。对齐时，锁住指垫表现更好。'),L('Prescribed loads and surface geometry only. No fabric tearing, tissue mechanics, knot tying or hardware trials.','只模拟局部表面和预设阻力，未模拟织物撕裂、组织力学或打结，也未做实物验证。'))
}
export function renderScene(i,u,z){
 cn=z;ctx=$('film').getContext('2d');frame(i);
 [task,t=>pairScene(t,true),t=>pairScene(t,false),mechanism,tree,montage,results,siteScene,revision][i](u)
}
export function drawLab(state){
 const {record,c,t,trace,design:d,trial,zoom,yaw,pitch}=state;
 ctx=$('view').getContext('2d');rect(0,0,1140,790,'#f8f8f7',0);
 const box={x:0,y:85,w:1140,h:605,yaw,pitch,zoom};
 if(record&&trace)real(trace,c,t,box);
 if(!record){
  const g=geometry(c),h=trial.h,join=h.mid*rad;
  const phi=g.start+(join-g.start)*smooth(t/.315)+(g.end-join)*smooth((t-.66)/.34);
  const faces=[];
  for(const [j,grip]of [h.left,h.right].entries()){
   const p=pose(g,grip,j?Math.max(phi,join):Math.min(phi,join));
   const retreat=100*(j?1-smooth((t-.29)/.12):smooth((t-.55)/.11));p.d-=retreat;
   const gap=c.dia/2+7*(j?1-smooth((t-.4)/.085):smooth((t-.5)/.06));
   for(const sign of [-1,1]){
    const tf=(x,y,s)=>{const [a,b]=toWorld(p,x,s);return [a,sign*(y+gap),b]};
    faces.push(...prism(tf,[[0,d.w],[d.neck,d.w],[46,d.root],[83.198,d.root]],d.t+1.25,d.thick,false,j>0));
    const q=j?trial.b:trial.a;
    const pad=(x,y,s)=>tf(x,y+((q?.beta||0)-c.env.skew)*rad*(s-d.pivot),s);
    faces.push(...prism(pad,[[d.setback,d.w-.6],[d.length,d.w-.6]],0,d.t,true,j>0))
   }
  }
  const pts=seq(85,v=>{const [a,b]=point(g,phi-v*g.span);return [a,0,b]});
  passScene({...box,c,needle:pts,faces,stage:phi>g.span+g.cross?2:phi>g.span-g.cross?1:0})
 }
 txt((record?L('RECORDED','动力学记录'):L('PLANNED PATH','规划轨迹'))+'    /    '+domainLabel(surfaces[c.surface])+' · '+surfaceLabel(c.surface),32,42,27,red,650,'left',668);
 txt('R'+c.r+'    Ø'+c.dia+'    '+c.arc+'°',1104,42,27,ink,600,'right');
 const s=record?(trace?(t*trace.r.at/1000).toFixed(2)+' s':'…'):L('Ideal motion','理想运动');
 txt(s,32,742,28,ink,650);txt(L('Drag to rotate  ·  Scroll to zoom  ·  Jaws shown transparent to the wire','拖动旋转　·　滚轮缩放　·　针身透视显示'),1104,742,24,muted,500,'right',831)
}
function siteScene(u){
 const resultsBySurface=surfaces.map((s,i)=>sites.filter(r=>r.surface===i));
 for(let k=0;k<6;k++){
  const x=48+(k%3)*505,y=169+Math.floor(k/3)*282,s=surfaces[k],cloth=k<3,rows=resultsBySurface[k];
  const good=rows.filter(r=>r.success).length;
  rect(x,y,491,267,paper,6,line);
  txt(surfaceLabel(k),x+19,y+34,26,ink,660);txt(good+' / 18',x+470,y+34,26,k===2?red:green,650,'right');
  const mount=(a,b)=>[x+246+14*b,y+147+10*(a-1.5)];
  cut(x+18,y+67,456,132);
  for(const q of [-1,1]){
   const edge=seq(120,t=>{const b=32*(t-.5);return mount(boundary(s,b)+q*s.gap/2,b)});
   poly([...edge,mount(q*12+1.5,16),mount(q*12+1.5,-16)],cloth?'#d5e1e7':'#efddd6');
   path(edge,cloth?'#638296':'#ad7565',2.5);
   if(cloth)path(edge.map(([a,b])=>[a,b+q*8]),'#99aeba',1.5,[5,4])
  }
  for(let j=0;j<3;j++){
   const station=(j-1)*6,across=boundary(s,station),v=smooth(5*u-j);
   const p=mount(across-s.gap/2-1.4,station),q=mount(across+s.gap/2+1.4,station);
   dot(...p,5,red);dot(...q,5,red);
   if(v>0)path([p,[q[0],p[1]+(q[1]-p[1])*v]],red,3,[4,4])
  }
  ctx.restore();
  txt(L('Needle radius','针半径'),x+18,y+233,20,muted,500,'left',112);
  for(let j=0;j<6;j++){
   const ok=rows.slice(j*3,j*3+3).every(r=>r.success),a=x+159+56*j;
   rect(a-24,y+214,49,36,ok?'#dbe8e8':'#f4deda',4);
   txt('R'+data.test[j*6].r,a,y+233,19,ok?green:red,640,'center');
  }
 }
 const triples=sites.filter((q,i)=>i%3===0&&sites.slice(i,i+3).every(r=>r.success)).length;
 foot(L('All three positions passed in '+triples+' of 36 combinations. The other seven hit the surface.','36 种组合中，'+triples+' 种在三个位置都通过，另 7 种都发生碰撞。'),L('Fixed 0.15 N load and 1.5° pad bias. Red lines mark three separate attempts, 6 mm apart. Each starts from a new grasp.','固定阻力 0.15 N，夹面各偏 1.5°。图中红线标记三个相隔 6 mm 的位置，每次独立起针。'))
}
function revision(u){
 const c={...data.test[0],station:0};
 for(const [j,t]of [uncut,cutback].entries()){
  const x=48+j*764,v=sat(u/.82*7300/t.r.at);
  panel(x,j?L('Shorter PLA support','PLA 支撑后退 2.4 mm'):L('Original PLA support','原长 PLA 支撑'),L('Same grip','相同抓法'));
  real(t,c,v,{x:x+2,y:249,w:736,h:390},{yaw:.36,pitch:.31,zoom:1.02});
  const m=x+570;
  rect(m-22,264,168,135,'#ffffff',6,'#d8dbde');
  rect(m+24,277,42,j?65:98,'#879eb0',2);
  rect(m+73,277,12,94,'#dba13d',2);dot(m+78,320,4,ink);
  if(j){
   path([[m+23,375],[m+70,375]],muted,1.5,[4,3]);path([[m+26,343],[m+67,343]],red,2);
   path([[m+45,343],[m+45,375]],red,2);
   txt('2.4',m+18,360,17,red,650,'right')
  }
  path([[m-6,386],[m+128,386]],blue,4);
  const caption=v===1?(j?L('The pass clears. Peak error 0.85 mm.','通过，针尖最大偏差 0.85 mm'):L('The support hits the fabric.','硬支撑先碰到了布。')):L('R12 mm  ·  135°  ·  Ø0.55 mm','R12 mm　·　135°　·　直径 0.55 mm');
  txt(caption,x+370,677,26,v===1?(j?green:red):muted,650,'center',690)
 }
 foot(L('The revision passed 27 of the original 36 cases. Five small-needle cases still failed.','改版重跑原来的 36 组，通过 27 组。小针仍有 5 组失败。'),L('Post-hoc revision. We tuned the R12 grasp on a flat seam at 0.15 N. The matched replay above uses that same load and grip.','这是看到失败后的改版。先在平布上调整小针抓法，上图两侧都用这一抓法和 0.15 N 阻力。'))
}
