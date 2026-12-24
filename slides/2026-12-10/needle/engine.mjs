// Reduced-order needle driver. All distances in mm, forces in N, stresses in MPa.
// No named design or task has a bonus. This module runs unchanged in node and on the web.
export const rad=Math.PI/180, clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
export const surfaces=[
 {name:"直缝",en:"Flat seam",domain:"cloth",gap:1,curve:0,fold:0,bow:0,slope:0},
 {name:"袖口",en:"Cuff",domain:"cloth",gap:1.4,curve:1,fold:-.014,bow:0,slope:0},
 {name:"折边",en:"Fold",domain:"cloth",gap:2,curve:2,fold:0,bow:.085,slope:.08},
 {name:"直线裂口",en:"Straight slit",domain:"phantom",gap:3,curve:0,fold:-.004,bow:0,slope:0},
 {name:"弧形裂口",en:"Curved slit",domain:"phantom",gap:4,curve:3,fold:-.008,bow:.025,slope:-.06},
 {name:"S 形裂口",en:"S-shaped slit",domain:"phantom",gap:5,curve:4,fold:-.004,bow:.045,slope:.14}
];
function raw(s,y){
 return [0,.010*y*y,.16*Math.abs(y),.017*y*y,3.6*Math.sin(y/6)][s.curve];
}
export function boundary(s,y){
 const u=s.station||0;
 return raw(s,y+u)-raw(s,u)
}
export function height(s,x,y){
 return s.fold*y*(y+2*(s.station||0))+s.bow*Math.abs(x-boundary(s,y))+s.slope*y;
}
export function geometry(c){
 const s={...surfaces[c.surface],station:c.station||0},R=c.r,span=c.arc*rad;
 const half=Math.sqrt(4*R-4),cross=Math.asin(half/R),oz=R-2+height(s,half,0);
 return {s,R,span,half,cross,oz,start:-cross-10*rad,end:span+cross+10*rad};
}
export function point(g,a){return [g.R*Math.sin(a),g.oz-g.R*Math.cos(a)]}
export function pose(g,grip,phi){
 const a=phi-grip.back*rad,b=a+grip.tilt*rad,[x,z]=point(g,a);
 return {x,z,b,d:grip.depth,co:Math.cos(b),si:Math.sin(b)}
}
export function toWorld(p,x,s){
 const t=p.d-s;return [p.x+p.co*x+p.si*t,p.z+p.si*x-p.co*t]
}
export function width(d,s){
 return d.w+(d.root-d.w)*clamp((s-d.neck)/(46-d.neck),0,1);
}
// Solve the distributed, unilateral normal contact on one face, with a passive
// rocking shoe. Positive pitch error puts extra load on the rear of the shoe.
export function compress(samples,d,force,angle){
 const pivot=d.pivot??(d.length+d.setback)/2, K=d.spring;
 if(!samples.length||force<=0)return null;
 let beta=0,p=0,loads=[];
 const slope=d.E/d.t;
 function seat(b){
   // Exact piecewise-linear foundation equilibrium for a fixed hinge angle.
   let aa=0,ab=0;
   for(const q of samples){q.h=q.relief+(b-angle)*(q.s-pivot);aa+=q.area;ab+=q.area*q.h}
   let h=(force/slope+ab)/aa;
   for(let it=0;it<30;it++){
     let a=0,v=0;
     for(const q of samples)if(h>q.h){a+=q.area;v+=q.area*q.h}
     const next=(force/slope+v)/a;
     if(Math.abs(next-h)<1e-11){h=next;break}h=next
   }
   let m=0;
   for(const q of samples)m+=slope*q.area*Math.max(0,h-q.h)*(q.s-pivot);
   p=h;return m-K*b
 }
 if(d.limit>0){
  let lo=-d.limit*rad,hi=d.limit*rad;
  if(seat(lo)<=0)beta=lo;
  else if(seat(hi)>=0)beta=hi;
  else{for(let i=0;i<18;i++){const b=(hi+lo)/2;if(seat(b)>0)lo=b;else hi=b}beta=(lo+hi)/2}
 }
 const reaction=seat(beta);
 let max=0,fx=0,fy=0,total=0,area=0;
 for(const q of samples){
  const u=Math.max(0,p-q.h),f=slope*q.area*u;
  if(f<1e-9)continue;
  loads.push({...q,f,u});max=Math.max(max,u);
  fx+=q.x*f;fy+=q.s*f;total+=f;area+=q.area;
 }
 if(!(total>0))return null;
 return {beta:beta/rad,reaction,loads,max,total,area,cx:fx/total,cy:fy/total,
  stopped:d.limit>0&&Math.abs(beta/rad)>=d.limit-1e-5};
}
function contact(g,c,d,h,env){
 const a=h.back*rad,b=h.tilt*rad,n=Math.ceil(g.R*g.span/.27),ds=g.R*g.span/n;
 const samples=[];
 for(let j=0;j<n;j++){
  const rel=a-g.span*(j+.5)/n;
  const x=g.R*(Math.sin(rel-b)+Math.sin(b)),s=h.depth-g.R*(Math.cos(rel-b)-Math.cos(b));
  if(s<d.setback||s>d.length||Math.abs(x)>(width(d,s)-.6)/2)continue;
  if(d.cut&&Math.abs(s-d.length*.48)<d.cut/2)continue;
  samples.push({x,s,area:ds*c.dia,relief:0});
 }
 const nrm=compress(samples,d,env.force,env.skew*rad);
 if(!nrm)return null;
 const {cx,cy}=nrm;
 let spin=0,kt=0,kr=0;
 for(const q of nrm.loads){
  const r=Math.hypot(q.x-cx,q.s-cy);
  spin+=q.f*r;
  // Effective tangential patch narrows at low normal pressure.
  const k=d.E/(2*1.45)*q.area/d.t*Math.min(1,2*Math.sqrt(q.u/c.dia));
  kt+=k;kr+=k*r*r
 }
 const local=rel=>[g.R*(Math.sin(rel-b)+Math.sin(b))-cx,h.depth-g.R*(Math.cos(rel-b)-Math.cos(b))-cy];
 const tip=local(a),tail=local(a-g.span),lever=Math.max(Math.hypot(...tip),Math.hypot(...tail));
 // External resistance at the tip, equivalent drag along the wire and a
 // conservative bound on the torque of a trailing thread.
 const F=env.drag,thread=env.thread;
 const M=Math.abs(tip[0]*Math.sin(a-b)-tip[1]*Math.cos(a-b))*F+thread*Math.hypot(...tail);
 const U=(F+thread)/(2*env.mu*env.force)+M/(2*env.mu*Math.max(spin,1e-8));
 const err=(F+thread)/(2*kt)+lever*M/(2*Math.max(kr,1e-8));
 return {...nrm,err,U,spin,lever,M,kt,kr}
}
// Sample the swept surfaces of both jaw backs, up to and following
// exchange. The problem frame is local to a stitch across the two surface edges.
function clearance(g,c,d,h,from,to,n=16){
 let mm=Infinity;
 const stations=[0,d.neck,Math.max(d.neck,18),32,46,68,83];
 for(let i=0;i<=n;i++){
  const p=pose(g,h,from+(to-from)*i/n);
  for(const s of stations){
   const w=width(d,s)*.5;
   for(const sign of [-1,0,1]){
    const [x,z]=toWorld(p,sign*w,s);
    if(Math.abs(x)>26)continue;
    for(const y of [-d.thick-c.dia/2,-d.thick/2,-c.dia/2,c.dia/2,d.thick/2,d.thick+c.dia/2]){
     if(Math.abs(x-boundary(g.s,y))<g.s.gap/2)continue;
     mm=Math.min(mm,z-height(g.s,x,y)-.2)
    }
   }
  }
 }
 return Math.min(mm,40)
}
export const standard={force:4,mu:.5,drag:.16,thread:.01,skew:1.5};
export const blank={w:11.46,root:15.58,neck:0,length:26,setback:.17,thick:15.85,t:1.314,E:26,cut:0,limit:0,spring:200,pivot:4};
export function strategies(c){
 // Fixed library in normalized arc coordinates. Both jaws use the same hardware.
 return [ [.815,.09,95,-95,.452,1], [.86,.075,91,-93,.46,1.8],
 [.79,.105,102,-101,.44,1.2],[.88,.12,95,-90,.49,1.6],
 [.82,.075,88,-87,.47,2.8],[.86,.11,100,-98,.465,2.3],
 [.84,.08,92,-97,.49,1.1],[.91,.07,99,-100,.5,1.5],
 [.80,.14,88,-90,.45,1.9],[.88,.06,105,-97,.485,1.2],
 [.855,.095,94,-94,.485,2.6],[.90,.08,97,-102,.475,1.8]
 ].map(([a,b,t,s,m,h])=>({left:{back:a*c.arc,tilt:t,depth:h},right:{back:b*c.arc,tilt:s,depth:h},mid:m*c.arc}))
}
export function evaluate(d,c,h,env=standard){
 const g=geometry(c),join=h.mid*rad;
 const a=contact(g,c,d,h.left,env),b=contact(g,c,d,h.right,{...env,drag:env.drag*.25});
 if(!a||!b)return {pass:false,reason:'miss',score:-10,error:10,clear:-10,util:10};
 const clear=Math.min(clearance(g,c,d,h.left,g.start,join),clearance(g,c,d,h.right,join,g.end));
 const strain=Math.max(a.max,b.max)/d.t,util=Math.max(a.U,b.U),error=Math.max(a.err,b.err);
 const reason=clear<0?'collision':strain>.20?'strain':util>1?'slip':error>1?'error':'pass';
 const safety=Math.min(clear/2,1-strain/.2,1-util,1-error);
 return {pass:reason==='pass',reason,clear,util,error,strain,safety,a,b,
  score:(reason==='pass'?1:0)+.3*clamp(safety,-2,1)+.035*clamp(clear,-3,4)-.05*Math.min(3,error)}
}
export function optimize(d,c,env=standard){
 return strategies(c).map((h,i)=>({...evaluate(d,c,h,env),h,i})).sort((a,b)=>b.score-a.score)[0]
}
