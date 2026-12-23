import * as T from '../../../vendor/three.module.js';
const el=id=>document.getElementById(id),section=el('inspect'),view=el('viewport'),scrub=el('scrub');
const L=(en,zh)=>document.getElementById('lang').textContent==='English'?zh:en;
let enabled=false,booted=false,paint;
const watch=new MutationObserver(()=>{
 enabled=section.classList.contains('on');
 if(enabled&&!booted){booted=true;start().catch(()=>{el('hint').textContent=L('3D view unavailable. Return to the film for the replay.','无法加载 3D 视图，请返回短片查看回放。')})}
 if(enabled&&paint)paint()
});
addEventListener('languagechange-grip',()=>{if(enabled&&paint)paint()});
watch.observe(section,{attributes:true,attributeFilter:['class']});
async function start(){
 const tracks=await fetch(new URL('replay-501.json',import.meta.url)).then(r=>r.json());
 const data=tracks,info=tracks.info;
 const scene=new T.Scene(),camera=new T.OrthographicCamera(-158,158,100,-100,1,2000);
 const renderer=new T.WebGLRenderer({antialias:true,alpha:true});
 renderer.setSize(1180,746);view.appendChild(renderer.domElement);
 scene.add(new T.HemisphereLight(0xe7f7ff,0xa5b4c0,1.8));
 for(const [x,y,z,q] of [[80,-140,220,2.25],[-100,80,30,1.7]]){
  const light=new T.DirectionalLight(0xe2f6ff,q);light.position.set(x,y,z);scene.add(light)
 }
 function piece(parent,geo,col){
  const ob=new T.Mesh(geo,new T.MeshStandardMaterial({color:col,roughness:.55,metalness:.15}));
  ob.add(new T.LineSegments(new T.EdgesGeometry(geo,25),new T.LineBasicMaterial({color:0xcfeeff,transparent:true,opacity:.27})));
  parent.add(ob);return ob
 }
 const jaws=[new T.Group(),new T.Group()],obj=new T.Group();
 scene.add(...jaws,obj);
 data.mesh.forEach(([v,f],j)=>{
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setIndex(f);
  const geo=g.toNonIndexed();geo.computeVertexNormals();
  piece(jaws[j%2],geo,[0x899bad,0x576c84,0xd8a03d,0xd8a03d][j]);
 });
 const pin=piece(obj,new T.CylinderGeometry(.4,.4,40,48),0xffc043);pin.rotation.z=Math.PI/2;
 const profile=new T.Shape();profile.moveTo(-6,-6.5);profile.absarc(0,-6.5,6,Math.PI,Math.PI*2,false);profile.lineTo(6,6.5);profile.absarc(0,6.5,6,0,Math.PI,false);
 const handle=piece(obj,new T.ExtrudeGeometry(profile,{bevelEnabled:false,depth:100}),0xffa83c);
 handle.quaternion.set(.5,.5,.5,.5);handle.position.x=-50;
 const blade=piece(obj,new T.BoxGeometry(160,1.6,50),0xb4c9dd);blade.position.set(130,0,-30);
 const floor=piece(scene,new T.BoxGeometry(550,420,3),0xe7ebee);floor.position.z=-1.5;
 const grid=new T.GridHelper(500,50,0xb0bdc8,0xd0dae0);grid.rotation.x=Math.PI/2;grid.position.z=.02;scene.add(grid);
 const force=new T.ArrowHelper(new T.Vector3(0,0,1),new T.Vector3(),18,0xa3242a,6,4);scene.add(force);
 const other=jaws.map(j=>{const g=j.clone();scene.add(g);return g});
 const textile=new T.Group();scene.add(textile);
 for(const s of [-1,1]){
  piece(textile,new T.BoxGeometry(24.5,60,.4),0xa3b5c5).position.x=12.75*s;
  const line=piece(textile,new T.BoxGeometry(.38,60,.08),0xa3242a);line.position.set(s*Math.sqrt(108),0,.24)
 }
 const arc=new T.CatmullRomCurve3(Array.from({length:61},(_,j)=>{
  const a=-Math.PI*.75*j/60;return new T.Vector3(28*Math.sin(a),0,-28*Math.cos(a))
 }));
 const wire=piece(obj,new T.TubeGeometry(arc,72,.4,12,false),0xad6a1d);
 wire.children[0].visible=false;
 const thread=new T.Line(new T.BufferGeometry(),new T.LineBasicMaterial({color:0x7e3575}));
 textile.add(thread);
 const eye=arc.getPoint(1),tailZ=tracks.cloth.map(q=>eye.clone().applyQuaternion(new T.Quaternion(q[32],q[33],q[34],q[31])).z+q[30]);
 const contact=tailZ.findIndex(z=>z<=0),emerges=tailZ.findIndex((z,j)=>j>contact&&z>0);
 let mode=new URLSearchParams(location.search).get('task')==='cloth'?'cloth':'knife',preview=false,close=false,playing=false,theta,phi,zoom,frame=0,prev=0;
 function reset(){theta=mode==='pin'?-1.39:mode==='cloth'?.15:-.68;phi=mode==='pin'?.055:mode==='cloth'?.23:.3;zoom=1}
 function draw(){
  const small=mode==='pin',fabric=mode==='cloth';
  const j=Math.floor(frame),r=tracks[mode][j];
  const bodies=fabric?[...jaws,...other,obj]:[...jaws,obj];
  bodies.forEach((o,i)=>{
   const q=7*i;o.position.fromArray(r,q);o.quaternion.set(r[q+4],r[q+5],r[q+6],r[q+3])
  });
  pin.visible=small;blade.visible=handle.visible=mode==='knife';
  wire.visible=textile.visible=fabric;grid.visible=floor.visible=!fabric;other.forEach(o=>o.visible=fabric);
  if(fabric){
   const points=[new T.Vector3(-40,0,40)];
   if(j>=contact)points.push(new T.Vector3(-Math.sqrt(108),0,0));
   if(j>=emerges)points.push(new T.Vector3(0,0,-2),new T.Vector3(Math.sqrt(108),0,0));
   points.push(eye.clone().applyQuaternion(obj.quaternion).add(obj.position));
   thread.geometry.dispose();thread.geometry=new T.BufferGeometry().setFromPoints(points)
  }
  const c=new T.Vector3(...(fabric?(close?[0,0,18]:[0,0,42]):small?(close?[0,0,obj.position.z+3]:[0,0,51]):(close?[0,0,73]:[60,-12,65])));
  camera.up.set(0,0,1);camera.position.set(Math.sin(theta)*Math.cos(phi),-Math.cos(theta)*Math.cos(phi),Math.sin(phi)).multiplyScalar(550).add(c);camera.lookAt(c);
  camera.zoom=zoom*(fabric?(close?2.58:1.22):small?(close?6.1:1.35):(close?1.76:.91));camera.updateProjectionMatrix();
  const f=Math.max(0,Math.min(15,(j-300)*.05+.005));force.visible=mode==='knife'&&f>.01;
  force.position.set(100,0,-55).applyQuaternion(obj.quaternion).add(obj.position);force.position.z-=18;force.setLength(18,5,4);
  renderer.render(scene,camera);scrub.value=j;
  const stage=j<145?L('Drive the needle','送针'):j<435?L('Take hold','接针'):j<570?L('Release','松开第一副夹爪'):L('Draw through','拉出针尾');
  el('readout').textContent=(j/100).toFixed(2)+' s    /    '+(fabric?stage:small?L('Height','离桌高度')+'  '+Math.max(0,obj.position.z-.4).toFixed(1)+' mm':L('Blade load','刀刃受力')+'  '+f.toFixed(1)+' N');
  el('replay').textContent=playing?'Ⅱ':'▶';
  el('zoom').textContent=close?L('Full view','看全貌'):L('Inspect contact','放大接触处');
 }
 function change(k){
  mode=k;close=k!=='knife';reset();playing=false;
  scrub.max=tracks[k].length-1;preview=k==='cloth';frame=preview?390:+scrub.max;
  for(const name of ['knife','pin','cloth'])el(name+'Tab').setAttribute('aria-pressed',String(k===name));
  const detail={
   pin:[L('Fingertip clearance','合拢时指尖离桌高度'),'0.15 mm',
    L('Pinch a 0.8 mm shaft at 2 N per jaw. Lift 30 mm and hold for one second.','横夹直径 0.8 毫米的针杆，每侧用力 2 N。抬升 30 毫米，保持一秒。'),
    L('The straight shaft has no point or eye. All 54 placements passed in simulation.','这里用直钢杆模拟针身，未建模针眼和针尖。改变直径、高度、偏移和角度后，54 次试抓均成功。')],
   knife:[L('Peak blade-tip error','刀尖最大三维偏移'),info.knife.tip.toFixed(2)+' mm',
    L('Approach from the side. Clamp the 12 × 25 mm handle from above and below at 40 N per jaw. Load the blade to 15 N.','从侧面靠近，从上下两侧夹紧 12 × 25 毫米刀柄。每侧夹力 40 N，刀刃反力逐渐增加到 15 N。'),
    L('The knife starts between open jaws. Gravity acts after closing. The arrow is 100 mm from the handle centre. No food is cut.','刀预先放在打开的夹爪间，夹紧后开启重力。箭头表示距柄中心 100 毫米处的反力。未模拟食材断裂。')],
   cloth:[L('Needle tail exit error','针尾离目标出口的距离'),info.cloth.tail_out.toFixed(2)+' mm',
    L('Two D501 grippers share the curved needle briefly. The first releases only after the second has taken hold.','两副 D501 短暂同时握住弯针。第二副夹紧后，第一副松开，第二副接着转动并带出针尾。'),
    L('The red lines mark the targets. Resistance and thread tension are prescribed. The purple thread is schematic. No knots or cloth damage are simulated.','红线是目标位置。布面阻力和线张力为设定值，紫线是走向示意。未模拟布料损伤、收线和打结。')]
  };
  ['poseName','poseValue','method','caution'].forEach((id,i)=>el(id).textContent=detail[k][i]);
  draw()
 }
 paint=()=>{
  el('replayTitle').textContent=L('Inspect D501 in 3D','旋转查看 D501 怎么抓');
  el('knifeTab').textContent=L('Knife','刀柄');el('pinTab').textContent=L('Shaft','针杆');el('clothTab').textContent=L('Cloth','穿布');
  el('hint').textContent=L('Drag to rotate  ·  Scroll to zoom','拖动旋转，滚轮缩放');
  change(mode)
 };
 for(const k of ['knife','pin','cloth'])el(k+'Tab').onclick=()=>change(k);
 el('zoom').onclick=()=>{close=!close;reset();if(mode==='knife'&&close){theta=-1.32;phi=.10}draw()};
 el('replay').onclick=()=>{if(frame>=+scrub.max||preview)frame=0;preview=false;playing=!playing;prev=performance.now();draw()};
 scrub.oninput=()=>{preview=false;playing=false;frame=+scrub.value;draw()};
 view.onpointerdown=e=>view.setPointerCapture(e.pointerId);
 view.onpointermove=e=>{if(view.hasPointerCapture(e.pointerId)){theta-=e.movementX*.01;phi=Math.max(-1.45,Math.min(1.45,phi+e.movementY*.01));draw()}};
 view.onwheel=e=>{e.preventDefault();zoom=Math.max(.35,Math.min(4,zoom*Math.exp(-e.deltaY*.001)));draw()};
 paint();
 requestAnimationFrame(function loop(now){
  if(playing&&enabled){frame=Math.min(+scrub.max,frame+Math.min(80,now-prev)/10);if(frame===+scrub.max)playing=false;draw()}
  prev=now;requestAnimationFrame(loop)
 })
}
if(section.classList.contains('on')){enabled=booted=true;start().catch(()=>{el('hint').textContent='3D view unavailable'})}
