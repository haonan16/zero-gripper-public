import {geometry,rad,boundary,height,pose,point,toWorld,width,surfaces,clamp} from './engine.mjs';
export const $=id=>document.getElementById(id);
let ctx,cn=true,design;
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
function wire(p,s=6){
 path(p,'#533e25',s+3);path(p,'#e6b34e',s);path(p.map(([x,y])=>[x,y-1]),'#ffe9aa',s*.25);
 dot(...p.at(-1),s*.82,'#754b73');dot(...p[0],s*.9,red)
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
  const sg=j%2?-1:1;
  for(const side of [-1,1]){
   const face=(x,y,z)=>{const a=x+side*(d.w-.6)*.25,dy=(d.valley||0)*(1-2*Math.abs(a)/(d.w-.6))*(.5+y/d.t);return shoe(a,sg*(y-dy),z)};
   faces.push(...prism(face,[[d.pivot-d.setback,(d.w-.6)/2],[d.pivot-d.length,(d.w-.6)/2]],-d.t/2,d.t/2,true,j>1))
  }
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
 const f=t.frames,i=Math.min(f.length-1,u>=1?f.length-1:Math.floor(u*t.r.at/40)),row=f[i],op=matrix(row,28),g=geometry(c);
 const pts=seq(73,v=>op(-c.r*Math.sin(g.span*v),0,-c.r*Math.cos(g.span*v)));
 const stage=u*t.r.at<5700?0:pts.at(-1)[0]>g.half&&pts.at(-1)[2]>g.oz-c.r+2?2:pts.at(-1)[2]<g.oz-c.r+2?1:0;
 const faces=recordedParts(row,design);
 const contact=u>=.99?t.r.contact:null;
 const trace=!t.r.success&&t.r.reason==='tip off path'?f.slice(0,i+1).map(a=>matrix(a,28)(0,0,-c.r)):null;
 passScene({c,needle:pts,faces,contact,...box,...extras,stage,trace})
}

export function render(canvas,data,c,d,ms,opts){
 ctx=canvas.getContext('2d');design=d;ctx.fillStyle='#f6f7f7';ctx.fillRect(0,0,870,455);
 real(data,c,Math.min(1,ms/Math.max(data.r.at,1)),{x:0,y:0,w:870,h:455},opts)
}
