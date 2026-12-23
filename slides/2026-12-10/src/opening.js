let movie={currentTime:0,paused:matchMedia('(prefers-reduced-motion: reduce)').matches,
  pause(){this.paused=true},play(){if(this.currentTime>=45.99)this.currentTime=0;this.paused=false;return Promise.resolve()}};
const steps=[...document.querySelectorAll('#chapters [data-at]')];
const params=new URLSearchParams(location.search);
let cn=params.has('lang')?params.get('lang')==='zh':navigator.language.startsWith('zh');
function language(){
  document.getElementById('downloadFilm').href='assets/dual-'+(cn?'zh':'en')+'.mp4';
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

const toggle=()=>movie.paused?movie.play():movie.pause();
document.querySelector('#pauseFilm').onclick=toggle;
document.querySelector('#film').onclick=toggle;
import('./src/dual.js').then(({drawFilm})=>{
 let last=performance.now();
 function tick(now){
  if(i===0){
   if(!movie.paused)movie.currentTime=Math.min(45.999,movie.currentTime+Math.min(.15,(now-last)/1000));
   if(movie.currentTime>=45.999)movie.pause();
   document.getElementById('pauseFilm').textContent=movie.paused?'▶':'Ⅱ';
   drawFilm(movie.currentTime,cn);
   movie.ontimeupdate()
  }
  last=now;requestAnimationFrame(tick)
 }
 requestAnimationFrame(tick)
});
