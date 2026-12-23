import * as T from '../../../vendor/three.module.js';
const el=id=>document.getElementById(id),section=el('inspect'),view=el('viewport'),scrub=el('scrub');
const L=(en,zh)=>document.getElementById('lang').textContent==='English'?zh:en;
let enabled=false,booted=false,paint;
const watch=new MutationObserver(()=>{
 enabled=section.classList.contains('on');
 if(enabled&&!booted){booted=true;start().catch(()=>{el('hint').textContent=L('3D view unavailable. Return to the film for the replay.','无法加载 3D 视图，请返回短片查看回放。')})}
 if(enabled&&paint)paint()
});
watch.observe(section,{attributes:true,attributeFilter:['class']});
async function start(){
 const [data,tracks]=await Promise.all(['dual','grasp'].map(k=>fetch(new URL(k+'.json',import.meta.url)).then(r=>r.json())));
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
 const pin=piece(obj,new T.CylinderGeometry(.5,.5,40,48),0xffc043);pin.rotation.z=Math.PI/2;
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
  el('readout').textContent=(j/100).toFixed(2)+' s    /    '+(small?L('Height','离桌高度')+'  '+Math.max(0,obj.position.z-.5).toFixed(1)+' mm':L('Blade load','刀刃受力')+'  '+f.toFixed(1)+' N');
  el('replay').textContent=playing?'Ⅱ':'▶';
  el('zoom').textContent=close?L('Full view','看全貌'):L('Inspect contact','放大接触处');
 }
 function change(isPin){
  small=isPin;close=small;reset();playing=false;
  scrub.max=tracks[small?'pin':'knife'].length-1;frame=+scrub.max;
  el('pinTab').setAttribute('aria-pressed',String(small));el('knifeTab').setAttribute('aria-pressed',String(!small));
  el('poseName').textContent=small?L('Tip clearance above the table','合拢时指尖离桌高度'):L('Handle centre from finger base','合拢前刀柄中心距指根');
  el('poseValue').textContent=small?'0.10 mm':'36.27 mm';
  el('method').textContent=small?L('Close across a 1 mm shaft at 2 N per jaw. Raise it 30 mm and hold for one second.','指尖横夹直径 1 毫米的针杆，每侧用力 2 N。抬升 30 毫米，保持一秒。'):L('Start 2 mm toward the base from the cradle centre. At 40 N per jaw, a 15 N upward blade load turns the knife by at most 0.66°.','刀柄从凹槽中心向指根偏 2 毫米。每侧夹力 40 N，刀刃受 15 N 向上力，最大转角 0.66°。');
  el('caution').textContent=small?L('Height matters. At 0.25 mm clearance the 0.8 mm shaft slipped away in all three poses.','离桌高度很关键。指尖离桌 0.25 毫米时，0.8 毫米针杆在三种姿态下都没能提起。'):L('The knife starts between the jaws. Gravity acts after closure. The arrow shows the load, applied 100 mm from the handle centre.','刀柄预先放在夹爪之间，闭合后开启重力。箭头所示的施力点距刀柄中心 100 毫米。');
  draw()
 }
 paint=()=>{
  el('replayTitle').textContent=L('Inspect the grasp in 3D','旋转查看夹爪怎么抓');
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
