const $=id=>document.getElementById(id),url=new URL(location.href);
let zh=url.searchParams.get('lang')!=='en',set=url.searchParams.get('set')||'test',arm=url.searchParams.get('arm')||'grasp',i=parseInt(url.searchParams.get('case')||'99')-1;
const L=(z,e)=>zh?z:e;
let d;
const reasons=()=>({passed:L('通过','Pass'),'off target':L('超差','Off target'),'cloth contact':L('碰撞','Collision'),'excess penetration':L('接触超限','Contact limit'),'tip off path':L('偏离轨迹','Off path'),'lost grip':L('脱手','Lost grip'),'repeated crossing or outside panel':L('穿越异常','Crossing error')});
function armName(k){return {grasp:L('原浅槽 · 新抓法','Original jaws · new grasp'),joint:L('G025_0 · 新抓法','G025_0 · new grasp'),shape:L('G025_0 · 原抓法','G025_0 · original grasp'),refined:L('小针改型 · 调整抓法','Small-needle revision'),flat:L('活动平垫 · 原抓法','Flat pads · original grasp')}[k]}
const layouts=()=>({test:L('384 组 · 标准模型','384 · default model'),nominal:L('96 组新样本 · 标准模型','96 new · default model'),finewire:L('96 组新样本 · 72 段针身','96 new · 72 segments'),stiff:L('96 组新样本 · 0.2 ms 接触','96 new · 0.2 ms contact'),halfstep:L('384 组 · 时间步长减半','384 · half time step'),wire384:L('384 组 · 72 段针身','384 · 72 segments'),stiff384:L('384 组 · 0.2 ms 接触','384 · 0.2 ms contact')});
const surfaces=()=>L(['直缝','袖口','折边','直裂口','弧裂口','S 裂口'],['Seam','Cuff','Fold','Straight','Arc','S slit']);
const legend=()=>L(['都通过','新增通过','丢失通过','都失败'],['Both pass','Gained','Lost','Both fail']);
const classes=['same','better','worse','neither'];
function fill(box,obj,val){box.replaceChildren(...Object.entries(obj).map(([k,v])=>new Option(v,k,false,k===val)))}
function state(){
 const u=new URL(location.href);u.search='';for(const [k,v]of Object.entries({lang:zh?'zh':'en',set,arm,case:i+1}))u.searchParams.set(k,v);history.replaceState(null,'',u);
}
function caseInfo(k){
 i=k;state();
 const g=d.groups[set],base=g.original,p=g[arm],t=d.cases[base.length===384?'test':'fresh'][i],q=t.env;
 const r=reasons(),a=base[i],b=p[i],val=x=>x===null?'—':x.toFixed(x>.98&&x<1.02?5:2)+' mm';
 const row=(s,f)=>'<tr><td>'+s+'</td>'+[a,b].map(x=>'<td>'+f(x)+'</td>').join('')+'</tr>';
 const result=x=>'<b class="'+(x[0]?'gain':'loss')+'">'+(r[x[1]]||x[1])+'</b>';
 $('case').innerHTML='<h2>'+L('第 '+(i+1)+' 例','Case '+(i+1))+' &nbsp; / &nbsp; '+surfaces()[t.surface]+'</h2><p>R'+t.r+' mm &nbsp; · &nbsp; Ø'+t.dia+' mm &nbsp; · &nbsp; '+t.arc+'°<br>μ '+q.mu+' &nbsp; · &nbsp; '+L('偏角 ','Tilt ')+q.skew+'° &nbsp; · &nbsp; '+q.drag+' N</p><table><thead><tr><th></th><th>'+L('原方案','Original')+'</th><th>'+L('对照方案','Selected')+'</th></tr></thead><tbody>'+row(L('判定','Outcome'),result)+row(L('针尾出口误差','Tail exit'),x=>val(x[2]))+row(L('针尖峰值误差','Peak tip'),x=>x[4]===0?'—':val(x[3]))+row(L('停止时刻','Stop time'),x=>(x[4]/1000).toFixed(3)+' s')+'</tbody></table>'+(set==='test'&&arm==='grasp'&&[98,189].includes(i)?'<a href="./?lang='+L('zh','en')+'&v=needle148#film/'+(i===189?97:53)+'">'+L('看这一针的慢放 →','Watch this exact pass →')+'</a>':'');
 const old=$('matrix').querySelector('[aria-pressed=true]');if(old)old.setAttribute('aria-pressed','false');$('c'+i).setAttribute('aria-pressed','true');
}
function render(){
 document.documentElement.lang=L('zh','en');document.title=L('Zero Gripper · 逐例核对','Zero Gripper · Paired outcomes');
 if(!Object.hasOwn(d.groups,set))set='test';
 const g=d.groups[set],opts=Object.fromEntries(['grasp','joint','refined','shape','flat'].filter(k=>g[k]).map(k=>[k,armName(k)]));
 if(!Object.hasOwn(opts,arm))arm=Object.keys(opts)[0];
 const n=g.original.length,base=d.stats[set].original,chosen=d.stats[set][arm],fresh=n===96,sz=fresh?2:8;
 i=Number.isInteger(i)&&i>=0&&i<n?i:0;
 $('language').textContent=L('EN','中文');
 $('film').href=$('back').href='./?lang='+L('zh','en')+'&v=needle148&pause=1#film/'+(fresh?'115':'94');
 $('back').textContent=L('← 返回短片','← Back to the film');
 $('data').textContent=L('数据、模型和代码 ↓','Data, models & code ↓');
 $('summary').innerHTML='<h1>'+L('哪几针的结果变了？','Which passes changed?')+'</h1><p>'+L('每个方块代表一个仿真条件。基准固定为原浅槽指尖和原抓法。切换结构、抓法或数值设置，查看相同条件下的差异。','Each cell is one simulated condition. The reference uses the original grooved jaws and original grasp. Compare designs and grasp strategies under matching conditions.')+'</p>';
 $('cohort-label').textContent=L('测试与设置','Test set');$('variant-label').textContent=L('对照方案','Compare');
 fill($('cohort'),layouts(),set);fill($('variant'),opts,arm);
 $('numbers').innerHTML=[[base.passed+' / '+n,L('原方案通过','Original passes'),''],[chosen.passed+' / '+n,L('对照方案通过','Selected passes'),''],['+'+chosen.gains,L('新增通过','Gained passes'),'gain'],[chosen.losses?'−'+chosen.losses:'0',L('丢失通过','Lost passes'),'loss']].map(([x,y,c])=>'<div><b class="'+c+'">'+x+'</b><span>'+y+'</span></div>').join('');
 const totals=$('numbers').children;
 for(const [pos,key,sign]of [[2,'gains',1],[3,'losses',-1]]){
   if(!chosen[key])continue;
   const btn=document.createElement('button');
   btn.type='button';btn.className='cycle';
   btn.setAttribute('aria-label',pos===2?L('查看下一组新增通过','Next gained pass'):L('查看下一组由通过变为失败的条件','Next lost pass'));
   btn.title=btn.getAttribute('aria-label');btn.innerHTML=totals[pos].innerHTML;totals[pos].replaceChildren(btn);
   btn.onclick=()=>{
    for(let count=1;count<=n;count++){
      const k=(i+count)%n;
      if(g[arm][k][0]-g.original[k][0]===sign){caseInfo(k);if(innerWidth<900)$('case').scrollIntoView({block:'nearest'});break}
    }
   }
 }
 $('distribution').textContent=L('按针半径和表面查看','Outcomes by radius and surface');
 $('legend').innerHTML=legend().map((l,j)=>'<span><i class="'+classes[j]+'"></i>'+l+'</span>').join('');
 const box=$('matrix');box.replaceChildren();
 const add=(cl,s='')=>{let el=document.createElement('div');el.className=cl;el.textContent=s;box.append(el);return el};
 add('row','R / mm');for(let s of surfaces())add('axis',s);add('fraction',L('通过','Pass'));
 let arr=d.cases[fresh?'fresh':'test'];
 for(let j=0;j<8;j++){
  add('row',arr[j*sz*6].r);
  for(let m=0;m<6;m++){
   const group=add('block'+(fresh?' fresh':''));
   for(let h=0;h<sz;h++){
    const k=(j*6+m)*sz+h,b=document.createElement('button'),a=g.original[k][0],z=g[arm][k][0];
    const type=a?(z?0:2):(z?1:3);
    b.className='cell '+classes[type];b.id='c'+k;
    b.title=L('第 '+(k+1)+' 例','Case '+(k+1))+' · '+legend()[type];
    b.setAttribute('aria-label',b.title);b.setAttribute('aria-pressed','false');
    b.onclick=()=>{caseInfo(k);if(innerWidth<900)$('case').scrollIntoView({block:'nearest'})};group.append(b)
   }
  }
  add('fraction',chosen.byR[j]+'/'+sz*6)
 }
 $('how').textContent=L('点选方块查看单次记录。右栏为对照方案的通过数。R 为针半径，针径和弧角也随行变化。','Select a cell for its record. Row totals refer to the selected design. Wire diameter and arc angle also vary by row.');
 $('methodTitle').textContent=L('判定标准与限制','Pass criteria and limitations');
 $('methodText').innerHTML='<p>'+L('每侧 4 N。针尖和针尾共四次穿越的落点误差及全程针尖最大误差均须小于 1 mm。两手须有同时持针的时段，最后由第二手单独持针。未测得的数据以横线表示。','4 N per jaw. All four crossings and peak tip error must be below 1 mm. Both hands must overlap in contact and only the second may hold at the end. Dashes mean no measurement.')+'</p><p>'+L('标准设置为 36 段针身、50 μs 步长、0.4 ms 接触时间常数。384 组用于初次测试。另用 96 组新条件比较。小针的半径不超过 17.5 mm。仿真只覆盖单次局部穿针，未验证实物、连续缝制或打结。','Defaults are 36 segments, 50 μs time steps and a 0.4 ms contact time constant. The 96 new cases use different needle geometries. Radius ≤17.5 mm defines the small-needle subset. The model covers one local pass. Physical sewing and knots remain untested.')+'</p>';
 caseInfo(i)
}
$('cohort').onchange=e=>{const oldSize=d.groups[set].original.length;set=e.target.value;if(oldSize!==d.groups[set].original.length)i=0;render()};$('variant').onchange=e=>{arm=e.target.value;render()};$('language').onclick=()=>{zh=!zh;render()};
try{const r=await fetch('./assets/driver/evidence.json?v=136');if(!r.ok)throw Error(r.status);d=await r.json();render()}catch(err){$('summary').textContent=L('数据加载失败，请刷新页面。','Could not load results. Reload to retry.');console.error(err)}
