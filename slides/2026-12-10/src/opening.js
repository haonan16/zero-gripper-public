const movie=document.querySelector('#short'),steps=[...document.querySelectorAll('#chapters [data-at]')];
const params=new URLSearchParams(location.search);
let cn=params.has('lang')?params.get('lang')==='zh':navigator.language.startsWith('zh');
function language(){
  let t=movie.currentTime,resume=!movie.paused||!movie.src;
  movie.src='assets/dual-'+(cn?'zh':'en')+'.mp4';
  movie.onloadedmetadata=()=>{movie.currentTime=t;if(resume&&i===0)movie.play().catch(()=>{})};
  const labels=cn?['开场','夹空','优化过程','夹针','切菜','抓法','复测']:['Start','Miss','Search','Needle','Knife','Grip','Results'];
  steps.forEach((el,k)=>el.textContent=labels[k]);
  document.querySelector('#lang').textContent=cn?'English':'中文';
  document.querySelector('#technical').textContent=cn?'3D 抓取 →':'3D replay →';
}
movie.ontimeupdate=()=>{
 const active=steps.filter(el=>+el.dataset.at<=movie.currentTime).pop();
 steps.forEach(el=>el.classList.toggle('active',el===active));
};
steps.forEach(el=>el.onclick=()=>{movie.currentTime=+el.dataset.at;movie.play().catch(()=>{})});
document.querySelector('#lang').onclick=()=>{cn=!cn;language()};
document.querySelector('#technical').onclick=()=>show(1);
document.querySelector('#home').onclick=()=>show(0);
language();
