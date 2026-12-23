const el=id=>document.getElementById(id);
const query=new URLSearchParams(location.search);
let cn=query.has('lang')?query.get('lang')==='zh':navigator.language.startsWith('zh');
const L=(en,zh)=>cn?zh:en;
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
let page=0, elapsed=0, playing=!reduced, through=!location.hash||location.hash==='#1', engine, last=0;
const chapters=Array.from({length:10},(_,j)=>{
 const b=document.createElement('button');b.onclick=()=>show(j);el('chapters').append(b);return b
});
function fit(){el('stage').style.transform='scale('+Math.min(innerWidth/1920,innerHeight/1080)+') translate(-50%,-50%)'}
function language(){
 document.documentElement.lang=cn?'zh':'en';
 document.title=L('One gripper, two jobs','同一种夹爪，能穿针缝布，也能握稳菜刀吗？')+' · Zero Gripper';
 const names=cn?['问题','滑针','松刀','撞布','双层优化','选形状','复测','自由握刀','穿针','3D 回放']:['Start','Drop','Slip','Cloth','Loops','Designs','Retest','Blade tip','Pass','3D replay'];
 chapters.forEach((b,j)=>b.textContent=names[j]);
 el('lang').textContent=cn?'English':'中文';
 el('downloadFilm').href='assets/dual-'+(cn?'zh':'en')+'.mp4?v=cloth2';
 el('details').textContent=L('Search methods','方法对比');
 el('again').title=L('Replay this scene','重播本页');
 el('prev').title=L('Previous slide','上一页');el('next-slide').title=L('Next slide','下一页');
 el('methodTable').innerHTML=L(
  '<h2>How we found the starting shapes</h2><p>The first search used fixed grasps. All three strategies started with the same 24 designs and added 12 variants per round for two rounds. The screening score used twisting resistance after a shaft retention check.</p>',
  '<h2>第一批形状是怎么来的？</h2><p>早期实验固定抓法。三种方法从相同的 24 个形状出发，各做两轮，每轮再试 12 个。先检查能否夹住预先放好的针杆，通过后按抗扭转能力筛选。</p>')+
  '<table><thead><tr>'+L('<th>How to generate variants</th><th>Best</th><th>Shaft held</th><th>Mean prying torque</th>','<th>如何生成新形状</th><th>入选</th><th>夹针通过</th><th>平均抗撬力矩</th>')+'</tr></thead><tbody>'+
  [[L('Mutate the top six','从前六名中随机选一个来改'),'107','8/8','1.39'],[L('Four variants per top-three design','前三名各改出四个版本'),'209','6/8','1.77'],[L('CEM fitted to the top six','用前六名拟合分布，再采样（CEM）'),'313','8/8','1.10']].map(([s,i,n,v])=>'<tr><td>'+s+'</td><td>D'+i+'</td><td>'+n+'</td><td>'+v+' N·m</td></tr>').join('')+'</tbody></table>'+
  L('<p>We retested each winner at eight shaft placements and 14 handle placements. D209 resisted the most prying torque but missed two shafts. We manually extended its pads by 0.76 mm to make D400. Those four shapes plus E197 seeded the two-loop search.</p><br><p>One seed per method. One top-three and one CEM proposal timed out and scored zero. The table measures pre-positioned grips. The film tests pickup from a table and applies a force to the blade.</p>',
    '<p>换位置复测时，每种设计夹针 8 次、测刀柄 14 次。D209 最能抗撬，却漏夹了两次针。我们手动把它的接触垫延长 0.76 毫米，得到 D400。这四款加上原来的 E197，就是双层优化的五个起点。</p><br><p>每种方法仅跑了一个随机种子，前三名变异和 CEM 各有一个候选超时，计零分。表中物体预先放好。正片改用桌面拾针和刀刃加载来检验抓法。</p>')+
  '<details><summary>'+L('Two-loop search and retest conditions','双层优化和复测的具体条件')+'</summary>'+
  L('<p>For each of 17 rigid shapes, we tried three heights for the shaft and five offsets for the handle. Each height had four trials. Each offset was tested at its target and at ±0.5 mm. We ranked shapes by successful lifts, then successful knife holds, then the smallest worst turn. We changed six dimensions of the two leading designs in each round.</p><p>Retest included 54 pickups per design. We combined two diameters, three tip heights, three lateral offsets and three yaw angles. The knife was tested at nine positions within ±1 mm of each design’s chosen depth. Both held 15 N. The shift is measured at the end relative to the jaws. The simulation step was 25 µs for pickup and 125 µs for the knife. Halving the knife step preserved the ranking.</p>',
    '<p>每个形状试 3 个离桌高度，每个高度抓针 4 次。刀柄试 5 个深度，每个深度再加上正负 0.5 毫米的偏差，共测 3 次。先比提针成功次数，再比握刀成功次数，最后选最大转角更小的夹爪。每轮对前两名的指尖和凹槽共 6 个尺寸做小幅随机改动。</p><p>复测把 2 种针径、3 个离桌高度、3 个横向偏差和 3 个偏航角组合起来，每款夹爪抓针 54 次。刀柄在各自选定的深度附近偏移 ±1 毫米，取 9 个位置。两款都承受了 15 N。位移取加载结束时刀柄相对夹爪的移动距离。抓针仿真步长为 25 微秒，握刀为 125 微秒。握刀步长减半后，两款的排序不变。</p>')+'</details>'+
  '<details><summary>'+L('Free knife grasp and cloth transfer','自由握刀和双夹爪穿布')+'</summary>'+
  L('<p>We sampled 1,737 six-dimensional hand poses, including the previous grasp and aligned seeds, and retested the finalists with offsets. We varied all three translations and rotations. The best grasp was a side approach. We checked 7 handles at 3 positions each. Blade-tip displacement is the largest 3D movement of the far end of the edge after closure. The simulated knife is presented to the gripper.</p><p>Both hands use D501. A 135° curved wire has radius 28 mm and diameter 0.8 mm. Its tip and tail must cross within 1 mm of both targets without a collision or grip loss. A 0.15 N surface resistance, additional drag and 0.01 N thread tension are assumed. At 0.25 N the tip deviates by over 3 mm. This geometric test does not establish fabric puncture or stitch strength.</p>',
    '<p>握刀放开三个平移和三个旋转自由度，共筛选 1,737 个姿态，包含原抓法和轴向对齐的起点。先在标准柄上加偏差选姿态，再换 7 种刀柄，各测 3 个位置。刀尖偏移取夹紧后刃口最远端的最大三维位移。刀具由外部呈递。</p><p>两只夹爪都是 D501。弯针圆弧为 135°，半径 28 毫米，直径 0.8 毫米。针尖和针尾都要从两个目标 1 毫米内穿过，期间不能失握或碰布。设定布面阻力 0.15 N，另加拖曳阻力和 0.01 N 线张力。布面阻力升至 0.25 N 时，针尖偏离路径超过 3 毫米。本测试无法判断真布能否被刺穿或缝牢。</p>')+'</details>'+
  '<br><p><a target="_blank" rel="noopener" href="https://github.com/noclipepe/poseidons-kiss/blob/main/part-1-bowls/search.py">'+L('Source of the top-three idea ↗','前三名变异的参考代码 ↗')+'</a></p>';
}
function duration(){return engine.times[page+1]-engine.times[page]}
function show(n,all=false){
 page=Math.min(9,Math.max(0,n));through=all;
 elapsed=0;playing=page<9&&(all||!reduced);
 el('opening').classList.toggle('on',page!==9);el('inspect').classList.toggle('on',page===9);
 chapters.forEach((b,k)=>{if(k===page)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')});
 el('prev').disabled=!page;el('next-slide').disabled=page===9;
 if(location.hash!=='#'+(page+1))history.replaceState(null,'','#'+(page+1));
 if(!playing&&page<9&&engine)elapsed=duration();
 last=performance.now();paint()
}
function paint(){
 if(page===9||!engine)return;
 const d=duration(),t=engine.times[page]+Math.min(elapsed,d-.001);
 engine.drawFilm(t,cn);
 el('film').setAttribute('aria-label',engine.description(page,cn));
 el('timeBar').value=Math.round(elapsed/d*1000);
 el('pauseFilm').textContent=playing?'Ⅱ':'▶';
 el('playAll').textContent=through&&playing?L('Stop after this slide','播完本页暂停'):L('Play all','从头连播');
}
function toggle(){
 if(page===9){el('replay').click();return}
 if(engine&&elapsed>=duration())elapsed=0;
 playing=!playing;paint()
}
function tick(now){
 if(page<9&&playing&&!document.hidden&&!el('methods').open){
  elapsed+=Math.min(.12,(now-last)/1000);
  if(elapsed>=duration()){
   if(through&&page<8)show(page+1,true);
   else{elapsed=duration();playing=false}
  }
  paint()
 }
 last=now;requestAnimationFrame(tick)
}
el('details').onclick=()=>el('methods').showModal();el('dismiss').onclick=()=>el('methods').close();
el('methods').onclick=e=>{if(e.target===el('methods'))el('methods').close()};
el('lang').onclick=()=>{
 cn=!cn;const url=new URL(location.href);url.searchParams.set('lang',cn?'zh':'en');history.replaceState(null,'',url);
 language();paint();dispatchEvent(new Event('languagechange-grip'))
};
el('playAll').onclick=()=>{if(through&&playing){through=false;paint()}else show(0,true)};
el('pauseFilm').onclick=el('film').onclick=toggle;
el('again').onclick=()=>{through=false;elapsed=0;playing=true;paint()};
el('timeBar').oninput=()=>{if(!engine)return;through=playing=false;elapsed=duration()*el('timeBar').value/1000;paint()};
el('prev').onclick=()=>show(page-1);el('next-slide').onclick=()=>show(page+1);
addEventListener('hashchange',()=>show((parseInt(location.hash.slice(1))||1)-1));
addEventListener('keydown',e=>{
 if(el('methods').open||e.target.closest('input')||e.ctrlKey||e.metaKey||e.altKey)return;
 if(e.key===' '&&!e.target.closest('button')){e.preventDefault();toggle()}
 if(['ArrowRight','PageDown'].includes(e.key)&&page<9)show(page+1);
 if(['ArrowLeft','PageUp'].includes(e.key)&&page>0)show(page-1);
 if(e.key==='Home')show(0);if(e.key==='End')show(9)
});
let x0=null;
addEventListener('touchstart',e=>x0=e.target.closest('#viewport,input,dialog')?null:e.touches[0].clientX);
addEventListener('touchend',e=>{if(x0===null)return;const dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>45)show(page+(dx<0?1:-1));x0=null});
addEventListener('resize',fit);fit();language();show((parseInt(location.hash.slice(1))||1)-1,through&&!reduced);
import('./src/dual.js?v=cloth2').then(mod=>{
 engine=mod;if(!playing&&page<9)elapsed=duration();last=performance.now();paint();requestAnimationFrame(tick)
}).catch(e=>{console.error(e);el('film').replaceWith(L('Reload to try the film again.','短片加载失败，请刷新页面。'))});
