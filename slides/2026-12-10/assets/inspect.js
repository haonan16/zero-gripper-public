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
 const tracks=await fetch(new URL('nested-grasp.json',import.meta.url)).then(r=>r.json());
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
  piece(jaws[j%2],geo,[0x8aadc9,0x6385aa,0x2ed6b0,0x2ed6b0][j]);
 });
 const pin=piece(obj,new T.CylinderGeometry(.4,.4,40,48),0xffc043);pin.rotation.z=Math.PI/2;
 const profile=new T.Shape();profile.moveTo(-6,-6.5);profile.absarc(0,-6.5,6,Math.PI,Math.PI*2,false);profile.lineTo(6,6.5);profile.absarc(0,6.5,6,0,Math.PI,false);
 const handle=piece(obj,new T.ExtrudeGeometry(profile,{bevelEnabled:false,depth:100}),0xffa83c);
 handle.quaternion.set(.5,.5,.5,.5);handle.position.x=-50;
 const blade=piece(obj,new T.BoxGeometry(160,1.6,50),0xb4c9dd);blade.position.set(130,0,-30);
 const floor=piece(scene,new T.BoxGeometry(550,420,3),0x284358);floor.position.z=-1.5;
 const grid=new T.GridHelper(500,50,0x57788f,0x395669);grid.rotation.x=Math.PI/2;grid.position.z=.02;scene.add(grid);
 const force=new T.ArrowHelper(new T.Vector3(0,0,1),new T.Vector3(),18,0xff9666,6,4);scene.add(force);
 let small=false,close=false,playing=false,theta,phi,zoom,frame=0,prev=0;
 function reset(){theta=small?-1.39:.44;phi=small?.055:.26;zoom=1}
 function draw(){
  const j=Math.floor(frame),r=tracks[small?'pin':'knife'][j];
  [...jaws,obj].forEach((o,i)=>{
   const q=7*i;o.position.fromArray(r,q);o.quaternion.set(r[q+4],r[q+5],r[q+6],r[q+3])
  });
  pin.visible=small;blade.visible=handle.visible=!small;
  const c=new T.Vector3(...(small?(close?[0,0,obj.position.z+3]:[0,0,51]):(close?[0,0,70]:[65,0,56])));
  camera.up.set(0,0,1);camera.position.set(Math.sin(theta)*Math.cos(phi),-Math.cos(theta)*Math.cos(phi),Math.sin(phi)).multiplyScalar(550).add(c);camera.lookAt(c);
  camera.zoom=zoom*(small?(close?6.1:1.35):(close?1.76:1.04));camera.updateProjectionMatrix();
  const f=Math.max(0,Math.min(15,(j-300)*.05+.005));force.visible=!small&&f>.01;
  force.position.set(100,0,-55).applyQuaternion(obj.quaternion).add(obj.position);force.position.z-=18;force.setLength(18,5,4);
  renderer.render(scene,camera);scrub.value=j;
  el('readout').textContent=(j/100).toFixed(2)+' s    /    '+(small?L('Height','离桌高度')+'  '+Math.max(0,obj.position.z-.4).toFixed(1)+' mm':L('Blade load','刀刃受力')+'  '+f.toFixed(1)+' N');
  el('replay').textContent=playing?'Ⅱ':'▶';
  el('zoom').textContent=close?L('Full view','看全貌'):L('Inspect contact','放大接触处');
 }
 function change(isPin){
  small=isPin;close=small;reset();playing=false;
  scrub.max=tracks[small?'pin':'knife'].length-1;frame=+scrub.max;
  el('pinTab').setAttribute('aria-pressed',String(small));el('knifeTab').setAttribute('aria-pressed',String(!small));
  el('poseName').textContent=small?L('Tip clearance above the table','合拢时指尖离桌高度'):L('Handle centre from finger base','合拢前刀柄中心距指根');
  el('poseValue').textContent=(small?info.height:info.fromRoot).toFixed(2)+' mm';
  el('method').textContent=small?L('Pinch across the 0.8 mm shaft at 2 N per jaw. Lift 30 mm and hold for one second.','指尖横夹直径 0.8 毫米的针杆，每侧用力 2 N。抬升 30 毫米，保持一秒。'):L('Start 8 mm toward the finger base from the groove centre. Each jaw applies 40 N. The blade load rises to 15 N.','合拢前，把刀柄从凹槽中心往指根移 8 毫米。每侧夹力 40 N，刀刃反力逐渐增加到 15 N。');
  el('caution').textContent=small?L('The simulated steel shaft has no tip or eye. We varied its diameter, position and angle at three fingertip heights. D501 passed all 54 trials.','仿真用钢制圆杆代替针，未建模针尖和针眼。改变针径、摆放位置、角度和指尖高度后，D501 在 54 次试抓中都提起了针杆。'):L('The knife starts between the jaws. The arrow marks the upward force, 100 mm from the handle centre. In this replay the knife turns up to 1.25° and ends 0.72 mm from its starting position.','刀先放在两指之间，夹紧后开启重力。箭头距刀柄中心 100 毫米。这次回放中，最大转角为 1.25°，结束时刀柄相对夹爪移动了 0.72 毫米。');
  draw()
 }
 paint=()=>{
  el('replayTitle').textContent=L('How D501 grasps each object','旋转查看 D501 怎么抓');
  el('knifeTab').textContent=L('Knife','刀柄');el('pinTab').textContent=L('Needle','针杆');
  el('hint').textContent=L('Drag to rotate  ·  Scroll to zoom','拖动旋转，滚轮缩放');
  change(small)
 };
 el('knifeTab').onclick=()=>change(false);el('pinTab').onclick=()=>change(true);
 el('zoom').onclick=()=>{close=!close;reset();if(!small&&close){theta=-1.32;phi=.10}draw()};
 el('replay').onclick=()=>{if(frame>=+scrub.max)frame=0;playing=!playing;prev=performance.now();draw()};
 scrub.oninput=()=>{playing=false;frame=+scrub.value;draw()};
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
