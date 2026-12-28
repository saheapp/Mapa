const PRADO=new Path2D(D.prado);
const $=i=>document.getElementById(i),svg=$('m'),NS='http://www.w3.org/2000/svg';
function el(t,a,p=svg){const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);p.appendChild(e);return e}
const d=(p,z)=>'M'+p.map(q=>q.join(' ')).join('L')+(z?'Z':'');
const G=(p=svg)=>el('g',{},p),path=(p,s,dd,extra={})=>el('path',{d:dd,style:s,...extra},p);
const items=[];
const cvm=document.createElement('canvas');cvm.style.cssText='position:fixed;inset:0;width:100%;height:100%';document.body.insertBefore(cvm,svg);const main_=cvm.getContext('2d');
const P2=s=>new Path2D(s),poly=(p,z=1)=>{const q=new Path2D();p.forEach((v,i)=>i?q.lineTo(v[0],v[1]):q.moveTo(v[0],v[1]));if(z)q.closePath();return q};
const bbox=p=>{let a=1e9,b=1e9,c=-1e9,e=-1e9;for(const[x,y]of p){a=Math.min(a,x);b=Math.min(b,y);c=Math.max(c,x);e=Math.max(e,y)}return[a,b,c,e]};
const hit=(b,v)=>b[0]<v[2]&&b[2]>v[0]&&b[1]<v[3]&&b[3]>v[1];
let TRAIL;const NAT={west:P2(D.nat.west),terr:(()=>{const q=poly(D.terr);if(D.terr2)q.addPath(poly(D.terr2));if(D.terr3)q.addPath(poly(D.terr3));if(D.terr4)q.addPath(poly(D.terr4));if(D.terr5)q.addPath(poly(D.terr5));if(D.terr6)q.addPath(poly(D.terr6));if(D.terr7)q.addPath(poly(D.terr7));if(D.terr8)q.addPath(poly(D.terr8));for(let i=9;i<23;i++)if(D['terr'+i])q.addPath(poly(D['terr'+i]));return q})(),city:poly(D.ca),water:P2(D.nat.water),wood:P2(D.nat.wood),park:P2(D.nat.park),lago:P2(D.nat.lago),mal:P2(D.nat.mal),river:P2(D.nat.river),stream:P2(D.nat.stream),open:P2(D.nat.open||'')};
const relief=new Image();relief.src='data:image/jpeg;base64,'+D.nat.relief;
const SEC=D.sec.map((s,i)=>({...s,i,path:P2(s.d)}));
const EU=D.eu.map((e,i)=>{const pts=f=>[...Array(f.length/2)].map((_,j)=>[f[2*j],f[2*j+1]]),o=pts(e[0]),n=pts(e[1]),op=poly(o),ring=poly(o);if(n.length)ring.addPath(poly(n));return{i,o,op,ring,b:bbox(o)}});
const ROADS=D.roads.map(r=>({...r,path:poly(r.p,0),b:bbox(r.p)}));
const FC={hyb:'#e1ded5',mix:'#e1ded5',pris:'#e1ded5',am:'#e1ded5',sub:'#e1ded5',garden:'#e1ded5',sky:'#e1ded5',ind:'#e1ded5'};
const bil=(q,s,t)=>{const a=[q[0][0]+(q[1][0]-q[0][0])*s,q[0][1]+(q[1][1]-q[0][1])*s],b=[q[3][0]+(q[2][0]-q[3][0])*s,q[3][1]+(q[2][1]-q[3][1])*s];return[+(a[0]+(b[0]-a[0])*t).toFixed(1),+(a[1]+(b[1]-a[1])*t).toFixed(1)]};
const rc=(q,s0,t0,s1,t1)=>[bil(q,s0,t0),bil(q,s1,t0),bil(q,s1,t1),bil(q,s0,t1)];
const curve=(q,pts)=>pts.map(p=>bil(q,p[0],p[1]));
const oval=(q,cx,cy,rx,ry,a0=0,a1=6.29,n=28)=>curve(q,[...Array(n+1)].map((_,i)=>{const a=a0+(a1-a0)*i/n;return[cx+rx*Math.cos(a),cy+ry*Math.sin(a)]}));
// ---- manzanas: cada celda de la reticula se calcula al vuelo
const hsh=(a,b,c)=>((Math.imul(a+9001,73856093)^Math.imul(b+7001,19349663)^Math.imul(c+1,83492791))>>>0);
const isPark=(s,i,j)=>hsh(i,j,s.i>>3)%(s.k=='pris'?9:s.k=='sub'||s.k=='garden'?11:s.k=='ind'?40:17)==0;
const inPoly=(x,y,p)=>{let c=false;for(let i=0,j=p.length-1;i<p.length;j=i++){const[a,b]=p[i],[d,e]=p[j];if((b>y)!=(e>y)&&x<(d-a)*(y-b)/(e-b)+a)c=!c}return c};
const HX=document.createElement('canvas').getContext('2d'),WR=D.nat.wood.split('Z').filter(Boolean).map(r=>{const v=r.slice(1).split('L').map(q=>q.split(' ').map(Number));return{v,b:bbox(v)}}),inWood=(x,y)=>{let c=false;for(const{v,b}of WR)if(x>=b[0]&&x<=b[2]&&y>=b[1]&&y<=b[3]&&inPoly(x,y,v))c=!c;return c},WC=new Map();
function wooded(s,i,j){return false;const key=s.i*4e8+(i+9999)*2e4+j+9999;let v=WC.get(key);if(v===undefined){v=inWood(...unrot(s,(i+.5)*s.w,(j+.5)*s.h))||[[.15,.15],[.85,.15],[.85,.85],[.15,.85]].filter(([p,q])=>inWood(...unrot(s,(i+p)*s.w,(j+q)*s.h))).length>=3;WC.set(key,v)}return v}
const inDip=(s,i,j)=>inPoly(...unrot(s,(i+.5)*s.w,(j+.5)*s.h),D.dip);
function villas(s,i,j){const x0=i*s.w+.55,y0=j*s.h+.55,w=s.w-1.1,h=s.h-1.1,v=hsh(i,j,3),two=h>w?[[x0,y0,w,h/2-.1],[x0,y0+h/2+.1,w,h/2-.1]]:[[x0,y0,w/2-.1,h],[x0+w/2+.1,y0,w/2-.1,h]];
return two.map(([x,y,a,b],n)=>{const f=(v>>(n*3))&1;return{lot:[x,y,a,b],house:[x+a*(f?.08:.3),y+b*.12,a*.62,b*.56],pool:[x+a*(f?.66:.1),y+b*.73,a*.24,b*.19]}})}
const HS=64,RS=4,HM=new Map(),MK=new Map();
function hAdd(o,x0,y0,x1,y1){for(let i=Math.floor(x0/HS);i<=Math.floor(x1/HS);i++)for(let j=Math.floor(y0/HS);j<=Math.floor(y1/HS);j++){const k=i*1e5+j;let l=HM.get(k);if(!l)HM.set(k,l=[]);l.push(o)}}
const hSeg=(p,hw,hr)=>{for(let n=1;n<p.length;n++){const[a,b]=p[n-1],[c,d]=p[n];hAdd({s:[a,b,c,d],hw,hr},Math.min(a,c)-hw,Math.min(b,d)-hw,Math.max(a,c)+hw,Math.max(b,d)+hw)}},hPoly=(v,eu)=>{const b=bbox(v);hAdd({v,b,eu},...b)};
let hReady=false;
function hBuild(){hReady=true;
for(const r of D.roads)hSeg(r.p,r.w/2+.2,r.w/2+.1);hSeg(D.maglev,1.1,1.1);for(const[p,w]of D.fr)hSeg(p,w/2+1.2,w/2+.1);
for(const[str,hw]of[[D.nat.stream,.6],[D.nat.river,1.4]])for(const part of str.split('M'))if(part.includes('L'))hSeg(part.split('L').map(q=>q.trim().split(' ').map(Number)),hw,hw);
for(const r of D.nat.water.split('Z'))if(r.length>2)hPoly(r.slice(1).split('L').map(q=>q.split(' ').map(Number)));
for(const r of D.nat.block.split('Z'))if(r.length>2)hPoly(r.slice(1).split('L').map(q=>q.split(' ').map(Number)));
for(const a of D.areas)hPoly(a.p);for(const[x,y,r]of D.plazas)hPoly([...Array(12)].map((_,k)=>[x+r*Math.cos(k/2),y+r*Math.sin(k/2)]));
for(const v of D.svc)hPoly(v[4]);for(const v of D.ed)hPoly(v[0]);for(const v of D.poi)hPoly(v[4]);
{const seen=new Set();for(const{b}of WR)for(let i=Math.floor(b[0]/HS);i<=Math.floor(b[2]/HS);i++)for(let j=Math.floor(b[1]/HS);j<=Math.floor(b[3]/HS);j++){const k=i*1e5+j;if(!seen.has(k)){seen.add(k);let l=HM.get(k);if(!l)HM.set(k,l=[]);l.push({p:NAT.wood,eo:1})}}}
for(const e of D.eu){const f=e[0];hPoly([...Array(f.length/2)].map((_,j)=>[f[2*j],f[2*j+1]]),true)}}
// mascara de obstaculos por tesela: canal rojo = manzanas, canal verde = frentes de bulevar
const MC=document.createElement('canvas');MC.width=MC.height=HS*RS;const mx=MC.getContext('2d',{willReadFrequently:true});
function mask(i,j){const k=i*1e5+j;let m=MK.get(k);if(m!==undefined)return m;const l=HM.get(k);if(!l){MK.set(k,null);return null}
mx.setTransform(1,0,0,1,0,0);mx.globalCompositeOperation='source-over';mx.fillStyle='#000';mx.fillRect(0,0,MC.width,MC.height);mx.setTransform(RS,0,0,RS,-i*HS*RS,-j*HS*RS);mx.globalCompositeOperation='lighter';mx.lineCap='round';
for(const[col,front]of[['#f00',false],['#0f0',true]]){mx.strokeStyle=mx.fillStyle=col;const by=new Map();for(const o of l){if(o.s){const h=front?o.hr:o.hw;let p=by.get(h);if(!p)by.set(h,p=new Path2D());p.moveTo(o.s[0],o.s[1]);p.lineTo(o.s[2],o.s[3])}else mx.fill(o.p||(o.p=poly(o.v)),o.eo?'evenodd':'nonzero')}
for(const[h,p]of by){mx.lineWidth=h*2;mx.stroke(p)}}
m=mx.getImageData(0,0,MC.width,MC.height).data;MK.set(k,m);return m}
function hit_(x,y,ch){const i=Math.floor(x/HS),j=Math.floor(y/HS),m=mask(i,j);return!!m&&m[(Math.floor((y-j*HS)*RS)*HS*RS+Math.floor((x-i*HS)*RS))*4+ch]>110}
function free(q,front){if(!hReady)hBuild();const ch=front?1:0,[a,b,c,d]=q,nu=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/.6)),nv=Math.max(1,Math.ceil(Math.hypot(d[0]-a[0],d[1]-a[1])/.6));
for(let u=0;u<=nu;u++)for(let v=0;v<=nv;v++){const s=u/nu,t=v/nv,x=(a[0]+(b[0]-a[0])*s)*(1-t)+(d[0]+(c[0]-d[0])*s)*t,y=(a[1]+(b[1]-a[1])*s)*(1-t)+(d[1]+(c[1]-d[1])*s)*t;if(hit_(x,y,ch))return false}return true}
const SR=new Map(),inSec=(s,x,y)=>{let r=SR.get(s.i);if(!r)SR.set(s.i,r=s.d.split('Z').filter(Boolean).map(t=>t.slice(1).split('L').map(p=>p.split(' ').map(Number))));let c=false;for(const v of r)if(inPoly(x,y,v))c=!c;return c};
const quad=(s,x,y,w,h)=>[unrot(s,x,y),unrot(s,x+w,y),unrot(s,x+w,y+h),unrot(s,x,y+h)];
const whole=(s,q)=>q.every(([x,y])=>inSec(s,x,y));
const CC=new Map();
function cellC(s,i,j){const key=s.i*4e8+(i+9999)*2e4+j+9999;let v=CC.get(key);if(!v){const c=cell(s,i,j),all=whole(s,quad(s,i*s.w+.55,j*s.h+.55,s.w-1.1,s.h-1.1)),ok=r=>{const q=quad(s,...r);return(all||whole(s,q))&&free(q)};v={b:c.b.filter(ok),t:c.t.filter(ok)};CC.set(key,v)}return v}
const PC=new Map();
function parkOk(s,i,j){const key=s.i*4e8+(i+9999)*2e4+j+9999;let v=PC.get(key);if(v===undefined){if(!hReady)hBuild();const q=quad(s,i*s.w+.55,j*s.h+.55,s.w-1.1,s.h-1.1);v=whole(s,q)&&!q.some(([x,y])=>inWood(x,y))&&!D.areas.some(a=>{const b=bbox(a.p),c=bbox(q);return b[0]<c[2]&&b[2]>c[0]&&b[1]<c[3]&&b[3]>c[1]&&(q.some(([x,y])=>inPoly(x,y,a.p))||a.p.some(([x,y])=>inPoly(x,y,q)))});PC.set(key,v)}return v}
function cell(s,i,j){const u=i*s.w,v=j*s.h,x0=u+.55,y0=v+.55,x1=u+s.w-.55,y1=v+s.h-.55;let n=hsh(i,j,7)%2147483646+1;const r=()=>(n=(n*16807)%2147483647)/2147483647;
const b=[],t=[];if(s.k=='sky'){const u_=r();b.push([x0,y0,x1-x0,y1-y0]);if(u_<.45){const w=(x1-x0)*(.4+r()*.2),h=(y1-y0)*(.4+r()*.2);t.push([x0+r()*(x1-x0-w),y0+r()*(y1-y0-h),w,h])}else{const h=(y1-y0)*.34;t.push([x0+.6,y0+.5,(x1-x0)*.5,h],[x1-.6-(x1-x0)*.5,y1-.5-h,(x1-x0)*.5,h])}}
else if(s.k=='ind'){const m=(y1-y0)*(.45+r()*.2);b.push([x0+.3,y0+.3,x1-x0-.6,m-.4]);const nb=2+(r()*2|0),w=(x1-x0-.6)/nb;for(let a=0;a<nb;a++)b.push([x0+.3+a*w,y0+m+.4,w-.5,y1-y0-m-.8])}
else if(s.k=='mix'){const e=.85;for(let x=x0;x<x1-.4;x+=1.25){b.push([x,y0,1.1,e],[x,y1-e,1.1,e])}for(let y=y0+e+.15;y<y1-e-.5;y+=1.35){b.push([x0,y,e,Math.min(1.2,y1-e-.1-y)],[x1-e,y,e,Math.min(1.2,y1-e-.1-y)])}}
else if(s.k=='pris'&&r()<.3){const w=x1-x0,h=y1-y0;b.push([x0+.2,y0+.3,w-.4,.9],[x0+.2,y0+.3,.9,h*.6],[x1-1.1,y0+.3,.9,h*.6],[x0+.6,y1-1.3,w-1.2,.9])}
else{const sp=s.k=='sub'?.55:s.k=='garden'?.45:.2,dp=s.k=='sub'?.75:.95;for(const side of[0,1]){let y=y0+r()*.3;while(y<y1-.5){const l=.55+r()*(s.k=='sub'?.35:.7);if(y+l>y1)break;const d_=dp*(.8+r()*.3);b.push([side?x1-d_:x0,y,d_,l]);y+=l+sp*(.5+r())}}}
return{b,t}}
const warp=(x,y)=>[x,y],iwarp=warp;
const rot=(s,x,y)=>{const c=Math.cos(s.a),n=Math.sin(s.a),[X,Y]=iwarp(x,y);return[X*c+Y*n,-X*n+Y*c]},unrot=(s,u,v)=>{const c=Math.cos(s.a),n=Math.sin(s.a);return warp(u*c-v*n,u*n+v*c)};
const addQ=(p,q)=>{p.moveTo(...q[0]);p.lineTo(...q[1]);p.lineTo(...q[2]);p.lineTo(...q[3]);p.closePath()};
const curved=(s,p,u,v,w,h)=>{const n=3,pts=[];for(let k=0;k<n;k++)pts.push([u+w*k/n,v]);for(let k=0;k<n;k++)pts.push([u+w,v+h*k/n]);for(let k=0;k<n;k++)pts.push([u+w-w*k/n,v+h]);for(let k=0;k<n;k++)pts.push([u,v+h-h*k/n]);pts.forEach(([a,b],k)=>{const q=unrot(s,a,b);k?p.lineTo(...q):p.moveTo(...q)});p.closePath()};
const BC={sky:'#c6bfb3',ind:'#c6bfb3',mix:'#c6bfb3',pris:'#c6bfb3'};
function sector(g,s,view,z){const q=[Math.max(view[0],s.b[0]),Math.max(view[1],s.b[1]),Math.min(view[2],s.b[2]),Math.min(view[3],s.b[3])];g.fillStyle=FC[s.k];g.fill(s.path,'evenodd');if(z<.9)return;
g.save();g.clip(s.path,'evenodd');const c=[rot(s,q[0],q[1]),rot(s,q[2],q[1]),rot(s,q[2],q[3]),rot(s,q[0],q[3])],bb=bbox(c);bb[0]-=s.w;bb[1]-=s.h;bb[2]+=s.w;bb[3]+=s.h;
const i0=Math.floor(bb[0]/s.w),i1=Math.floor(bb[2]/s.w),j0=Math.floor(bb[1]/s.h),j1=Math.floor(bb[3]/s.h);
const B=new Path2D(),Tw=new Path2D(),Sh=new Path2D(),Pk=new Path2D(),Tr=new Path2D(),Lo=new Path2D(),Vg=new Path2D(),Vh=new Path2D(),Vp=new Path2D();
const Fo=new Path2D();
if(z>=2.5){urbano(g,s,i0,i1,j0,j1,view,z);g.restore();return}
for(let i=i0;i<=i1;i++)for(let j=j0;j<=j1;j++){if(z<2){if(isPark(s,i,j)&&!inDip(s,i,j))curved(s,Pk,i*s.w,j*s.h,s.w,s.h);continue}if(wooded(s,i,j)){const l=wooded(s,i-1,j)?0:.55,r=wooded(s,i+1,j)?0:.55,t=wooded(s,i,j-1)?0:.55,b_=wooded(s,i,j+1)?0:.55;curved(s,Fo,i*s.w+l,j*s.h+t,s.w-l-r,s.h-t-b_);continue}
if(isPark(s,i,j)&&!inDip(s,i,j)){if(!parkOk(s,i,j))continue;curved(s,Pk,i*s.w,j*s.h,s.w,s.h);if(z>=2.5)for(let a=0;a<14;a++){const x=i*s.w+.8+hsh(i,j,a)%997/997*(s.w-1.6),y=j*s.h+.8+hsh(j,i,a+31)%991/991*(s.h-1.6);const[X,Y]=unrot(s,x,y);Tr.moveTo(X+.38,Y);Tr.arc(X,Y,.38,0,7)}continue}
if(inDip(s,i,j)){for(const v of villas(s,i,j)){const q=quad(s,...v.lot);if(!whole(s,q)||!free(q))continue;addQ(Vg,q);if(z>=1.3){addQ(Vh,quad(s,...v.house));addQ(Vp,quad(s,...v.pool))}}continue}
if(z<1.3){const q=quad(s,i*s.w+.55,j*s.h+.55,s.w-1.1,s.h-1.1);if(free(q))addQ(Lo,q);continue}
const k_=cellC(s,i,j);for(const r of k_.b)addQ(B,quad(s,...r));for(const[x,y,w,h]of k_.t){addQ(Sh,quad(s,x+.45,y+.45,w,h));addQ(Tw,quad(s,x,y,w,h))}}
g.fillStyle='#d3cec3';if(z<2)g.fill(s.path,'evenodd');g.fill(Lo);g.fillStyle='#bfe0aa';if((s.k=='sky'||s.k=='ind')&&z>=3.5){g.save();g.strokeStyle='#efebe3';g.lineWidth=.35;g.setLineDash([1.1,.5]);g.stroke(B);g.restore()}g.fill(Pk);g.fillStyle='#d5e7c6';g.fill(Vg);g.fillStyle='#c8b89c';g.fill(Vh);g.fillStyle='#9fd0ee';g.fill(Vp);g.fillStyle='#98c286';g.fill(Tr);
g.fillStyle=BC[s.k]||'#c6bfb3';g.fill(B);if(z>=4){g.strokeStyle='#bab3a8';g.lineWidth=.8/z;g.stroke(B)}
g.fillStyle='rgba(80,72,60,.28)';g.fill(Sh);g.fillStyle='#aca598';g.fill(Tw);
g.strokeStyle='#fff';g.lineWidth=z<2?1.1:Math.max(.55,.8/z);g.lineCap='butt';g.beginPath();if(z<2){for(let i=i0;i<=i1+1;i++){g.moveTo(...unrot(s,i*s.w,j0*s.h));g.lineTo(...unrot(s,i*s.w,(j1+1)*s.h))}for(let j=j0;j<=j1+1;j++){g.moveTo(...unrot(s,i0*s.w,j*s.h));g.lineTo(...unrot(s,(i1+1)*s.w,j*s.h))}}else{for(let i=i0;i<=i1+1;i++)for(let j=j0*3;j<=(j1+1)*3;j++){const p=unrot(s,i*s.w,j*s.h/3);j==j0*3?g.moveTo(...p):g.lineTo(...p)}for(let j=j0;j<=j1+1;j++)for(let i=i0*3;i<=(i1+1)*3;i++){const p=unrot(s,i*s.w/3,j*s.h);i==i0*3?g.moveTo(...p):g.lineTo(...p)}}g.stroke();g.lineCap='round';g.fillStyle='#b4d39b';g.fill(Fo);if(z>=.9){const pt=g.createPattern(TREES,'repeat');pt.setTransform(new DOMMatrix().scale(1/14));g.fillStyle=pt;g.fill(Fo)}g.restore()}
// ---- diseño urbano: manzanas completas, edificios separados con jardín, emblemas y torres
const LMI={};for(const n in LMS){const im=new Image();im.onload=()=>{cache.clear();paint()};im.src=LMS[n];LMI[n]=im}
const BK=new Map(),NUC=[708,996];
// índice por celdas de 16 para preguntar si un punto cae en agua o terreno abierto
function indice(L){const M=new Map();for(const v of L){const b=bbox(v),o={v,b};for(let i=Math.floor(b[0]/16);i<=Math.floor(b[2]/16);i++)for(let j=Math.floor(b[1]/16);j<=Math.floor(b[3]/16);j++){const k=i*65536+j;let l=M.get(k);if(!l)M.set(k,l=[]);l.push(o)}}
return(x,y)=>{const l=M.get(Math.floor(x/16)*65536+Math.floor(y/16));if(!l)return false;for(const{v,b}of l)if(x>=b[0]&&x<=b[2]&&y>=b[1]&&y<=b[3]&&inPoly(x,y,v))return true;return false}}
let IW=null,IA=null;const enAgua=(x,y)=>(IW||(IW=indice(WAT)))(x,y);
const enAbierto=(x,y)=>(IA||(IA=indice(((D.nat.open||'')+D.nat.park).split('Z').filter(r=>r.length>8).map(r=>r.replace('M','').split('L').map(q=>q.trim().split(' ').map(Number))))))(x,y);
function blk(s,i,j){const key=s.i*4e8+(i+9999)*2e4+j+9999;let v=BK.get(key);if(v!==undefined)return v;if(!hReady)hBuild();
const sw=s.sw||1.72,x=i*s.w+sw/2,y=j*s.h+sw/2,w=s.w-sw,h=s.h-sw,m=[];
for(const p of[0,.5,1])for(const q of[0,.5,1])m.push(unrot(s,x+w*p,y+h*q));
if(!m.some(([X,Y])=>inSec(s,X,Y))){BK.set(key,null);return null}
v={x,y,w,h,t:'b',l:[],n:hsh(i,j,s.i+5)};
if(isPark(s,i,j)||m.some(([X,Y])=>inWood(X,Y)||enAgua(X,Y))||m.filter(([X,Y])=>enAbierto(X,Y)).length>2)v.t='g';
else if(s.k=='sky'&&Math.hypot(m[4][0]-NUC[0],(m[4][1]-NUC[1])*1.2)<30&&m.every(([X,Y])=>inSec(s,X,Y))&&free(quad(s,x+.2,y+.2,w-.4,h-.4)))v.t='t';
else{const n=Math.max(2,Math.round(h/2.1)),cw=[.5,.5],cut=[0];for(let k=1;k<n;k++)cut.push((k+((hsh(i,k,j)%100)/100-.5)*.35)/n);cut.push(1);
for(let c=0;c<2;c++)for(let k=0;k<n;k++){const lx=x+.12+c*(w-.24)/2+(c?.03:0),lw=(w-.24)/2-.03,ly=y+.12+cut[k]*(h-.24)+.025,lh=(cut[k+1]-cut[k])*(h-.24)-.05;
if(lw<.6||lh<.6)continue;const q=quad(s,lx,ly,lw,lh);if(q.every(([X,Y])=>inSec(s,X,Y))&&free(q))v.l.push([lx,ly,lw,lh,c,hsh(c,k,v.n)])}}
BK.set(key,v);return v}
const rr=(p,x,y,w,h,r)=>{r=Math.min(r,w/2,h/2);p.moveTo(x+r,y);p.arcTo(x+w,y,x+w,y+h,r);p.arcTo(x+w,y+h,x,y+h,r);p.arcTo(x,y+h,x,y,r);p.arcTo(x,y,x+w,y,r);p.closePath()};
function casa(p,q,x,y,w,h,c,n,ox,oy){const f=(n&3)!=0,d=.09,a=y+h*.3,b=y+h*.68;p.moveTo(x+ox,y+oy);p.lineTo(x+w+ox,y+oy);
if(f&&c){p.lineTo(x+w+ox,a+oy);p.lineTo(x+w-d+ox,a+d+oy);p.lineTo(x+w-d+ox,b-d+oy);p.lineTo(x+w+ox,b+oy)}p.lineTo(x+w+ox,y+h+oy);p.lineTo(x+ox,y+h+oy);
if(f&&!c){p.lineTo(x+ox,b+oy);p.lineTo(x+d+ox,b-d+oy);p.lineTo(x+d+ox,a+d+oy);p.lineTo(x+ox,a+oy)}p.closePath();
const m=Math.min(w,h)*.27;p.rect(x+m+ox,y+m+oy,w-2*m,h-2*m);if(q)q.rect(x+m,y+m,w-2*m,h-2*m)}
function urbano(g,s,i0,i1,j0,j1,view,z){const c=Math.cos(s.a),n=Math.sin(s.a),dx=-.08,dy=-.2,ox=dx*c+dy*n,oy=-dx*n+dy*c;
g.fillStyle='#fff';g.fill(s.path,'evenodd');g.save();g.clip(s.path,'evenodd');g.rotate(s.a);
const Si=new Path2D(),Ve=new Path2D(),Ya=new Path2D(),Mu=new Path2D(),Te=new Path2D(),Ar=new Path2D(),Vg=new Path2D(),Vh=new Path2D(),Vp=new Path2D();
const hoja=(x,y,r)=>{Ar.moveTo(x+r,y);Ar.arc(x,y,r,0,7)};
for(let i=i0;i<=i1;i++)for(let j=j0;j<=j1;j++){const b=blk(s,i,j);if(!b)continue;rr(Si,b.x,b.y,b.w,b.h,.55);
if(inDip(s,i,j)){g.restore();for(const v of villas(s,i,j)){const q=quad(s,...v.lot);if(!whole(s,q)||!free(q))continue;addQ(Vg,q);addQ(Vh,quad(s,...v.house));addQ(Vp,quad(s,...v.pool))}g.save();g.clip(s.path,'evenodd');g.rotate(s.a);continue}
if(b.t=='g'){rr(Ve,b.x+.12,b.y+.12,b.w-.24,b.h-.24,.45);if(z>=3.5)for(let k=0;k<26;k++)hoja(b.x+.5+(hsh(b.n,k,1)%997)/997*(b.w-1),b.y+.5+(hsh(b.n,k,2)%991)/991*(b.h-1),.2+(k%3)*.05)}
else if(b.t=='t'){rr(Ya,b.x+.15,b.y+.15,b.w-.3,b.h-.3,.4);if(z>=4)for(let k=0;k<10;k++)hoja(b.x+.35+(k%2)*(b.w-.7),b.y+.6+(k>>1)*(b.h-1.2)/4,.2)}
else{for(const[x,y,w,h,co,m]of b.l){casa(Mu,Ya,x,y,w,h,co,m,0,0);casa(Te,null,x,y,w,h,co,m,ox,oy);if(z>=5)hoja(x+w/2,y+h/2,.16)}}
if(z>=6&&b.t!='g'){for(let t=.7;t<b.h-.5;t+=1.05){hoja(b.x+.06,b.y+t,.09);hoja(b.x+b.w-.06,b.y+t,.09)}for(let t=.7;t<b.w-.5;t+=1.05){hoja(b.x+t,b.y+.06,.09);hoja(b.x+t,b.y+b.h-.06,.09)}}}
g.fillStyle='#dcd8ce';g.fill(Si);g.fillStyle='#c6dfb2';g.fill(Ve);g.fillStyle='#c4dbae';g.fill(Ya);
g.fillStyle='#aaa599';g.fill(Mu,'evenodd');g.fillStyle='#d8d5cd';g.fill(Te,'evenodd');if(z>=4.5){g.strokeStyle='#a39e92';g.lineWidth=.7/z;g.stroke(Te)}
g.fillStyle='#86b274';g.fill(Ar);g.restore();g.fillStyle='#d5e7c6';g.fill(Vg);g.fillStyle='#c8b89c';g.fill(Vh);g.fillStyle='#9fd0ee';g.fill(Vp)}
// calle que bordea agua, bosque, parques y terreno abierto: ninguna calle queda cortada
function bordes(g,view,z){if(z<2.5)return;const U_=new Path2D();let hay=false;for(const s of SEC)if(hit(s.b,view)){U_.addPath(s.path);hay=true}if(!hay)return;
g.save();g.clip(U_,'nonzero');g.strokeStyle='#fff';g.lineWidth=1.9;for(const q of[NAT.water,NAT.wood,NAT.park,NAT.open,NAT.lago])g.stroke(q);g.restore();
for(const s of SEC)if(hit(s.b,view)){g.strokeStyle='#fff';g.lineWidth=(s.sw||1.72)*.8;g.stroke(s.path)}
for(const a of AREAS){if(a.t=='park'||a.t=='port'||a.t=='air'||!hit(a.b,view))continue;if(a.urb===undefined){const X=(a.b[0]+a.b[2])/2,Y=(a.b[1]+a.b[3])/2;a.urb=SEC.some(s=>X>=s.b[0]&&X<=s.b[2]&&Y>=s.b[1]&&Y<=s.b[3]&&inSec(s,X,Y))}if(a.urb){g.strokeStyle='#fff';g.lineWidth=1.72;g.stroke(a.path)}}}
// extremos que entran en la trama: la vía sigue hasta la siguiente calle y se une sin remate
function remate(r){if(r.rem!==undefined)return r.rem;r.rem=[];const p=r.p,n=p.length;if(n<2)return r.rem;
for(const[e,q]of[[p[0],p[1]],[p[n-1],p[n-2]]]){const[x,y]=e;if(ROADS.some(o=>o!==r&&x>o.b[0]-3&&x<o.b[2]+3&&y>o.b[1]-3&&y<o.b[3]+3&&o.p.some((a,i)=>{if(!i)return false;const b=o.p[i-1],vx=a[0]-b[0],vy=a[1]-b[1],t=Math.max(0,Math.min(1,((x-b[0])*vx+(y-b[1])*vy)/(vx*vx+vy*vy||1)));return Math.hypot(x-b[0]-vx*t,y-b[1]-vy*t)<o.w/2+.9})))continue;
if(D.plazas.some(([px_,py_,pr])=>Math.hypot(x-px_,y-py_)<pr+1))continue;
const s=SEC.find(s=>x>=s.b[0]&&x<=s.b[2]&&y>=s.b[1]&&y<=s.b[3]&&inSec(s,x,y));if(!s)continue;const l=Math.hypot(x-q[0],y-q[1])||1,dx=(x-q[0])/l,dy=(y-q[1])/l,[u,v]=rot(s,x,y),[du,dv]=rot(s,dx,dy);
const hasta=(c,d,m)=>Math.abs(d)<.2?99:((d>0?Math.floor(c/m)+1:Math.ceil(c/m)-1)*m-c)/d;const t=Math.min(hasta(u,du,s.w),hasta(v,dv,s.h),9);r.rem.push([x,y,x+dx*t,y+dy*t])}
return r.rem}
function remates(g,vis,view,z){if(z<2.5)return;g.strokeStyle='#fff';g.lineCap='butt';for(const r of vis){if(r.c!=1&&r.c!=2&&r.c!=3)continue;for(const[x,y,X,Y]of remate(r)){const w=r.c==3?r.w:Math.max(r.w,(r.c==1?2:1.2)/z);
g.lineWidth=w+.35;g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke();g.fillStyle='#fff';g.beginPath();g.arc(x,y,w/2+.18,0,7);g.fill()}}g.lineCap='round'}
// flechas de sentido (se circula por la derecha) y eje central de las vías grandes
function sentidos(g,vis,view,z){if(z<5)return;const F=new Path2D(),E=new Path2D();
for(const r of vis){if(r.c==3)continue;const w=r.c==0?Math.min(6,Math.max(1.6,z*1.6))/z:r.c==4?2.4/z:Math.max(r.w,(r.c==1?2:1.2)/z),p=r.p;let t0=3;
if(r.c==1||r.c==2){p.forEach((q,i)=>i?E.lineTo(...q):E.moveTo(...q))}
for(let i=1;i<p.length;i++){const[a,b]=p[i-1],[x,y]=p[i],l=Math.hypot(x-a,y-b);if(!l)continue;const ux=(x-a)/l,uy=(y-b)/l;
for(;t0<l;t0+=9){const mx=a+ux*t0,my=b+uy*t0;if(mx<view[0]-2||mx>view[2]+2||my<view[1]-2||my>view[3]+2)continue;
if(D.plazas.some(([px_,py_,pr])=>Math.hypot(mx-px_,my-py_)<pr+1.5))continue;
for(const sd of[1,-1]){const o=r.c==4?.55:w*.25,cx=mx-uy*sd*o,cy=my+ux*sd*o,dx=ux*sd,dy=uy*sd,L=r.c==4?.45:.6,K=L*.45;
F.moveTo(cx+dx*L,cy+dy*L);F.lineTo(cx-dy*K,cy+dx*K);F.lineTo(cx-dy*K*.35,cy+dx*K*.35);F.lineTo(cx-dx*L-dy*K*.35,cy-dy*L+dx*K*.35);F.lineTo(cx-dx*L+dy*K*.35,cy-dy*L-dx*K*.35);F.lineTo(cx+dy*K*.35,cy-dx*K*.35);F.lineTo(cx+dy*K,cy-dx*K);F.closePath()}}t0-=l}}
g.strokeStyle='#9cbd8e';g.lineWidth=.12;g.lineCap='butt';g.stroke(E);g.lineCap='round';g.fillStyle='#8d8a98';g.fill(F);
for(const[x,y,r]of D.plazas){g.beginPath();g.arc(x,y,r,0,7);g.fillStyle='#fff';g.fill();g.beginPath();g.arc(x,y,r*.72,0,7);g.fillStyle='#eeeadd';g.fill();g.beginPath();g.arc(x,y,r*.46,0,7);g.fillStyle='#c6e3b4';g.fill();g.beginPath();g.arc(x,y,r*.15,0,7);g.fillStyle='#a5d3ee';g.fill()}}
// torres de Poribel: manzana entera, formas distintas, sin cúpulas ni pirámides
let TW=null;
function forma(t,w,h){const P=[],E=(cx,cy,rx,ry,n)=>[...Array(n)].map((_,k)=>[cx+rx*Math.cos(k*6.283/n),cy+ry*Math.sin(k*6.283/n)]);
if(t==0)return[E(0,0,w,h,28)];if(t==1)return[[[-w*.5,-h],[w*.5,-h],[w,-h*.6],[w,h*.6],[w*.5,h],[-w*.5,h],[-w,h*.6],[-w,-h*.6]]];
if(t==2)return[[[0,-h*.2],[-w,-h],[-w*.55,h*.7],[0,h*.3],[w*.55,h*.7],[w,-h]]];
if(t==3){const A=[...Array(13)].map((_,k)=>[-w*Math.sin(k*Math.PI/12),-h+2*h*k/12]);return[A.concat(A.slice(1,-1).reverse().map(([x,y])=>[-x,y]))]}
if(t==4){const a=w*.42,b=h*.24;return[[[-a,-h],[a,-h],[a,-b],[w,-b],[w,b],[a,b],[a,h],[-a,h],[-a,b],[-w,b],[-w,-b],[-a,-b]]]}
if(t==5)return[[[-w,-h],[w,-h],[w,h],[-w,h]],[[-w*.42,-h*.6],[-w*.42,h*.6],[w*.42,h*.6],[w*.42,-h*.6]]];
if(t==6)return[E(0,-h*.52,w*.8,h*.44,8),E(0,h*.52,w*.8,h*.44,24)];
if(t==7){const L=[...Array(21)].map((_,k)=>{const y=-h+2*h*k/20;return[-w*.62+w*.34*Math.sin(y*1.9),y]}),Rr=[...Array(21)].map((_,k)=>{const y=h-2*h*k/20;return[w*.62+w*.34*Math.sin(y*1.9+1),y]});return[L.concat(Rr)]}
return[[...Array(12)].map((_,k)=>{const r=k%2?.55:1;return[w*r*Math.cos(k*Math.PI/6),h*r*Math.sin(k*Math.PI/6)]})]}
function torres(){TW=[];for(const s of SEC){if(s.k!='sky')continue;const q=[[s.b[0],s.b[1]],[s.b[2],s.b[1]],[s.b[2],s.b[3]],[s.b[0],s.b[3]]].map(p=>rot(s,...p)),bb=bbox(q);
if(s.b[0]>NUC[0]+32||s.b[2]<NUC[0]-32||s.b[1]>NUC[1]+32||s.b[3]<NUC[1]-32)continue;
const L_=[[NUC[0]-32,NUC[1]-32],[NUC[0]+32,NUC[1]-32],[NUC[0]+32,NUC[1]+32],[NUC[0]-32,NUC[1]+32]].map(p=>rot(s,...p)),nb=bbox(L_);
for(let i=Math.floor(Math.max(bb[0],nb[0])/s.w);i<=Math.floor(Math.min(bb[2],nb[2])/s.w);i++)for(let j=Math.floor(Math.max(bb[1],nb[1])/s.h);j<=Math.floor(Math.min(bb[3],nb[3])/s.h);j++){const b=blk(s,i,j);if(!b||b.t!='t')continue;
const[X,Y]=unrot(s,b.x+b.w/2,b.y+b.h/2),c=Math.cos(s.a),n=Math.sin(s.a),f=forma(b.n%9,b.w/2-.35,(b.h/2-.55)*(.6+(b.n>>8)%40/100));
TW.push({X,Y,H:3+((b.n>>4)%100)/100*(Math.hypot(X-NUC[0],Y-NUC[1])<18?7:4),f:f.map(r=>r.map(([x,y])=>[X+x*c-y*n,Y+x*n+y*c]))})}}
TW.sort((a,b)=>a.Y-b.Y)}
function rascacielos(g,view,z){return;if(!TW){if(!hReady)hBuild();torres()}
const V=TW.filter(t=>t.X>view[0]-6&&t.X<view[2]+6&&t.Y>view[1]-6&&t.Y<view[3]+6);
const P=(f,dx,dy)=>{const p=new Path2D();for(const r of f){r.forEach(([x,y],i)=>i?p.lineTo(x+dx,y+dy):p.moveTo(x+dx,y+dy));p.closePath()}return p};
for(const t of V){g.fillStyle='rgba(40,44,70,.15)';g.fill(P(t.f,t.H*.55,t.H*.3),'evenodd')}
for(const t of V){const n=Math.max(16,Math.round(t.H*(z>=8?7:4)));for(let k=0;k<=n;k++){const d=t.H*k/n;g.fillStyle=k%2?'#b4b0a6':'#cdc9c0';g.fill(P(t.f,-d*.3,-d*.82),'evenodd')}
const top=P(t.f,-t.H*.3,-t.H*.82);g.fillStyle='#e6e3dc';g.fill(top,'evenodd');g.strokeStyle='#918d83';g.lineWidth=.9/z;g.stroke(top)}}
// ---- Poribel: manzanas y edificios explícitos
let PB=null,PBq=false,PBU=null,PBP=null;
function pbCarga(){if(PB||PBq)return;PBq=true;fetch('datos/poribel.json').then(r=>r.json()).then(j=>{const cel=new Map();
for(const[t,p,e]of j){const b=bbox(pp(p)),o={t,p,e,b};const k=Math.floor((b[0]+b[2])/24)*65536+Math.floor((b[1]+b[3])/24);let l=cel.get(k);if(!l)cel.set(k,l=[]);l.push(o)}PB=cel;cache.clear();paint()}).catch(()=>{PBq=false})}
const pp=f=>{const v=[];for(let i=0;i<f.length;i+=2)v.push([f[i],f[i+1]]);return v};
const anillo=(P,f,dx,dy)=>{P.moveTo(f[0]+dx,f[1]+dy);for(let i=2;i<f.length;i+=2)P.lineTo(f[i]+dx,f[i+1]+dy);P.closePath()};
function poribelDraw(g,view,z){const I=D.pb;if(!I||view[2]<I.bbox[0]||view[0]>I.bbox[2]||view[3]<I.bbox[1]||view[1]>I.bbox[3])return;
if(!PBU)PBU=new Path2D(I.urb);g.fillStyle='#d6e5c4';g.fill(PBU,'evenodd');
if(z<.6){g.fillStyle='#e9e6de';g.fill(PBU,'evenodd');return}pbCarga();if(!PB)return;
const V=[];for(let i=Math.floor((view[0]-8)/12);i<=Math.floor((view[2]+8)/12);i++)for(let j=Math.floor((view[1]-8)/12);j<=Math.floor((view[3]+8)/12);j++){const l=PB.get(i*65536+j);if(l)for(const o of l)if(hit(o.b,view))V.push(o)}
const B=new Path2D(),Ve=new Path2D(),Pa=new Path2D();for(const o of V){anillo(B,o.p,0,0);anillo(o.t==1?Ve:Pa,o.p,0,0)}
g.lineJoin='round';g.strokeStyle='#fff';g.lineWidth=3.44;g.stroke(B);g.fillStyle='#dcd8ce';g.fill(Pa);g.fillStyle='#c6dfb2';g.fill(Ve);
if(z>=1.6){g.strokeStyle='#cfcabd';g.lineWidth=.22;g.stroke(B)}
if(z<2){const F=new Path2D();for(const o of V)for(const[h,f]of o.e)anillo(F,f,0,0);g.fillStyle='#bdb8ad';g.fill(F);return}
const E=[];for(const o of V)for(const e of o.e)E.push(e);E.sort((a,b)=>a[1][1]-b[1][1]);
const vx=-.12*U_M,vy=-.3*U_M;
if(z<4){const F=new Path2D(),T=new Path2D();for(const[h,...rs]of E){for(const f of rs){anillo(F,f,0,0);anillo(T,f,vx*h,vy*h)}}g.fillStyle='#aaa599';g.fill(F,'evenodd');g.fillStyle='#e0ddd6';g.fill(T,'evenodd');return}
const So=new Path2D();for(const[h,f]of E){anillo(So,f,0,0);anillo(So,f,h*U_M*.32,h*U_M*.18)}g.fillStyle='rgba(32,36,58,.12)';g.fill(So,'nonzero');
for(const[h,...rs]of E){const dx=vx*h,dy=vy*h,L=new Path2D(),O=new Path2D();
for(const f of rs){const n=f.length;for(let i=0;i<n;i+=2){const ax=f[i],ay=f[i+1],bx=f[(i+2)%n],by=f[(i+3)%n],c=Math.abs(bx-ax)/(Math.hypot(bx-ax,by-ay)||1),P=c>.6?L:O;P.moveTo(ax,ay);P.lineTo(bx,by);P.lineTo(bx+dx,by+dy);P.lineTo(ax+dx,ay+dy);P.closePath()}}
g.fillStyle=h>30?'#c4c1ba':'#c9c5bd';g.fill(L);g.fillStyle=h>30?'#a9a69e':'#aeaaa1';g.fill(O);
if(z>=6){const W=new Path2D(),k=Math.max(2,Math.round(h/(h<30?3.4:10)));for(let i=1;i<k;i++)for(const f of rs)anillo(W,f,dx*i/k,dy*i/k);g.strokeStyle='rgba(255,255,255,.55)';g.lineWidth=.028;g.stroke(W)}
const T=new Path2D();for(const f of rs)anillo(T,f,dx,dy);g.fillStyle='#e4e2dc';g.fill(T,'evenodd');g.strokeStyle='#8f8a7f';g.lineWidth=.04;g.stroke(T)}
if(z>=5){const A=new Path2D();for(const o of V){const f=o.p,n=f.length;for(let i=0;i<n;i+=2){const ax=f[i],ay=f[i+1],bx=f[(i+2)%n],by=f[(i+3)%n],l=Math.hypot(bx-ax,by-ay);for(let t=.5;t<l;t+=1.1){const x=ax+(bx-ax)*t/l,y=ay+(by-ay)*t/l;A.moveTo(x+.11,y);A.arc(x,y,.11,0,7)}}}g.fillStyle='#86b274';g.fill(A)}}
const U_M=1/25;
// ---- recintos
const AF={park:'#c6e3b4',uni:'#e8dfcb',air:'#dedcd7',ind:'#dedbd3',corp:'#dedbd3',lm:'#ead9b4',pal:'#c6e3b4',port:'#d8d5cf',stad:'#c9e3b8',track:'#c9e3b8',arena:'#e8dfcb',pool:'#e8dfcb'};
function content(c){if(c.g)return c.g;let s=c.i*9301+49297;const r=()=>(s=(s*16807)%2147483647)/2147483647;
const q=c.q,b=[],lanes=[],parking=[],grass=[],lots=parking,gold=[],blue=[],green=[];const R=(s0,t0,s1,t1)=>b.push(rc(q,s0,t0,s1,t1));
const G_=(s0,t0,s1,t1)=>gold.push(rc(q,s0,t0,s1,t1)),ov=(rx,ry,cy=.5)=>oval(q,.5,cy,rx,ry,0,6.29,36);
if(c.t=='uni'){grass.push(rc(q,.03,.03,.97,.97));lanes.push(ov(.36,.34),curve(q,[[0,.5],[.14,.5]]),curve(q,[[.86,.5],[1,.5]]),curve(q,[[.5,0],[.5,.16]]));
for(const[x,y,w,h]of[[.12,.1,.22,.09],[.66,.1,.2,.1],[.4,.3,.2,.12],[.22,.44,.1,.2],[.68,.44,.1,.2],[.4,.6,.2,.08],[.14,.82,.2,.08],[.44,.86,.14,.08],[.66,.8,.2,.1]])G_(x,y,x+w,y+h)}
else if(c.t=='pal'){gold.push([[.12,.2],[.88,.2],[.88,.82],[.68,.82],[.68,.45],[.32,.45],[.32,.82],[.12,.82]].map(p=>bil(q,p[0],p[1])));blue.push(oval(q,.5,.7,.1,.09));for(const x of[.05,.95])for(let y=.1;y<.95;y+=.13)green.push(oval(q,x,y,.035,.045,0,6.29,8))}
else if(c.t=='park'){lanes.push(curve(q,[[0,.2],[.3,.4],[.55,.5],[.8,.75],[1,.8]]),curve(q,[[.2,1],[.4,.6],[.55,.5],[.7,.2],[.75,0]]));for(let i=0;i<60;i++)green.push(oval(q,.05+r()*.9,.05+r()*.9,.025,.03,0,6.29,7));if(r()<.6)blue.push(ov(.14,.1,.3))}
else if(c.t=='stad'){gold.push(ov(.42,.4));grass.push(ov(.26,.22))}
else if(c.t=='track'){gold.push(ov(.45,.44));lots.push(ov(.34,.31));grass.push(ov(.24,.21))}
else if(c.t=='arena'){gold.push(ov(.38,.4));lanes.push(ov(.24,.25))}
else if(c.t=='pool'){G_(.08,.12,.92,.88);for(let i=0;i<3;i++)blue.push(rc(q,.16,.2+i*.22,.68,.34+i*.22));blue.push(rc(q,.74,.3,.86,.7))}
else if(c.t=='port'){for(let i=0;i<4;i++)R(.35,.08+i*.23,.85,.24+i*.23)}
else if(c.t=='air'){lanes.length=0;parking.push(rc(q,.3,.42,.7,.58));R(.36,.45,.64,.5);for(let i=0;i<7;i++)R(.38+i*.035,.5,.39+i*.035,.57)}
else if(c.t=='ind'){grass.push(rc(q,.02,.02,.98,.06),rc(q,.02,.94,.45,.98));const m=.36+r()*.26;
lanes.push(curve(q,[[.5,1],[.5,.92],[.07,.92],[.07,.08],[.93,.08],[.93,.92],[.5,.92]]),curve(q,[[.07,m],[.93,m]]),curve(q,[[m,.08],[m,m]]),curve(q,[[1-m,m],[1-m,.92]]));
const fill=(x0,y0,x1,y1)=>{const w=x1-x0,h=y1-y0;if(w<.05||h<.05)return;const u=r();if(u<.34){R(x0,y0,x1,y0+h*.62);lots.push(rc(q,x0,y0+h*.7,x1,y1))}else if(u<.67){const n=3;for(let i=0;i<n;i++)R(x0+i*w/n,y0,x0+(i+.72)*w/n,y1)}else{R(x0,y0,x0+w*.55,y1);R(x0+w*.62,y0,x1,y0+h*.45);for(let i=0;i<3;i++)b.push(oval(q,x0+w*(.67+i*.13),y0+h*.75,w*.05,h*.11,0,6.29,10))}};
fill(.11,.12,m-.04,m-.04);fill(m+.04,.12,.89,m-.04);fill(.11,m+.04,.96-m,.88);fill(1.04-m,m+.04,.89,.88)}
else if(c.t=='corp'){grass.push(rc(q,.12,.14,.88,.86));const ph=r()*6,wav=(rx,ry)=>curve(q,[...Array(41)].map((_,i)=>{const a=i/40*6.283,f=1+.09*Math.sin(3*a+ph);return[.5+rx*f*Math.cos(a),.5+ry*f*Math.sin(a)]}));
lanes.push(wav(.41,.4),curve(q,[[.5,.91],[.5,1]]),curve(q,[[.09,.5],[0,.5]]));const v=c.i%3;
if(v==0){b.push(oval(q,.46,.46,.21,.25).concat(oval(q,.46,.46,.14,.17,6.283,0)));R(.7,.3,.78,.66);lots.push(rc(q,.18,.72,.4,.82),rc(q,.55,.72,.78,.82))}
else if(v==1){for(const[x,y,a]of[[.24,.24,0],[.56,.2,1],[.66,.56,0],[.3,.6,1]]){const o=oval(q,x+.08,y+.09,.1,.11,a*3.14,a*3.14+4.2,12),n=oval(q,x+.08,y+.09,.055,.06,a*3.14+4.2,a*3.14,12);b.push(o.concat(n))}lots.push(rc(q,.44,.42,.58,.56))}
else{for(let i=0;i<4;i++){const x=.2+i*.16,y=.22+(i%2)*.07;b.push(curve(q,[[x,y],[x+.09,y+.02],[x+.11,y+.4],[x+.02,y+.38]]))}lots.push(rc(q,.2,.72,.8,.82))}
lanes.push(wav(.33,.32).slice(22,36))}
else if(c.t=='lm'){lots.push(rc(q,.06,.06,.94,.94));const o=rc(q,.2,.22,.8,.72),n=rc(q,.36,.36,.64,.58);b.push([...o,o[0],n[0],n[3],n[2],n[1],n[0]]);grass.push(rc(q,.2,.77,.8,.9))}
return c.g={b,lanes,lots:parking,grass,gold,blue,green}}
const AREAS=D.areas.map((a,i)=>{const bb=bbox(a.p);return{...a,i,t_:a.t,t:a.t,b:bb,path:poly(a.p),cb:[],q:a.q||[a.p[0],a.p[1],a.p[2],a.p[3]]}}).map((a,i)=>{if(!D.areas[i].q&&a.p.length>4){const[x0,y0,x1,y1]=a.b;a.q=[[x0,y0],[x1,y0],[x1,y1],[x0,y1]]}return a});
const many=(g,l,col)=>{if(!l.length)return;g.fillStyle=col;const p=new Path2D();l.forEach(o=>p.addPath(poly(o)));g.fill(p,'evenodd')};
function areaDraw(g,a,z){if(LMI[a.n]){const[x0,y0,x1,y1]=a.b,im=LMI[a.n];if(z>=1.2&&im.complete&&im.naturalWidth){g.drawImage(im,x0,y0,x1-x0,(x1-x0)*im.naturalHeight/im.naturalWidth)}else{g.fillStyle='#e6e3db';g.fill(a.path)}return}if(a.t=='lm'&&a.q&&z>=2){bld(g,a.q,hsh(a.x|0,a.y|0,17),z);return}if(a.bl){a.bl.forEach((q,n)=>{const b=poly(q);g.fillStyle=AF[a.t];g.fill(b);if(z<.9)return;
const c=a.t=='uni'?(()=>{const R=(u,v,w,h)=>rc(q,u,v,u+w,v+h),v=(n*7+3)%3;return{b:[],gold:v==0?[R(.08,.1,.84,.24),R(.08,.62,.36,.28),R(.56,.62,.36,.28)]:v==1?[R(.1,.1,.3,.8),R(.6,.1,.3,.8)]:[R(.1,.12,.8,.2),R(.1,.12,.22,.62),R(.68,.12,.22,.62)],grass:[R(.04,.04,.92,.92)],lanes:[],lots:[],blue:[],green:[]}})():content(a.cb[n]||(a.cb[n]={t:a.t,q,i:a.i*5+n}));
g.save();g.clip(b);many(g,c.grass,'#cfe6c0');many(g,c.lots,'#d8d5cf');many(g,c.b,'#d6d1c8');many(g,c.gold,'#d9bd8a');many(g,c.blue,'#a5d3ee');many(g,c.green,'#98c286');g.strokeStyle='#fff';g.lineWidth=Math.max(.3,.8/z);c.lanes.forEach(l=>g.stroke(poly(l,0)));g.restore()});return}g.fillStyle=AF[a.t]||'#e8dfcb';g.fill(a.path);if(z<.9)return;const k_=content(a);g.save();g.clip(a.path);
many(g,k_.grass,'#cfe6c0');many(g,k_.lots,'#d8d5cf');many(g,k_.b,'#d6d1c8');many(g,k_.gold,'#d9bd8a');many(g,k_.blue,'#a5d3ee');many(g,k_.green,'#98c286');
g.strokeStyle='#fff';g.lineWidth=Math.max(.3,.8/z);k_.lanes.forEach(l=>g.stroke(poly(l,0)));
if(a.t=='air'){const[x0,y0,x1,y1]=a.b,w=x1-x0,h=y1-y0;for(const[f,m]of[[.18,0],[.82,0]]){g.strokeStyle='#8d8b95';g.lineWidth=h*.075;g.setLineDash([]);g.beginPath();g.moveTo(x0+w*.06,y0+h*f);g.lineTo(x1-w*.06,y0+h*f);g.stroke();g.strokeStyle='#fff';g.lineWidth=h*.008;g.setLineDash([2,2]);g.stroke();g.setLineDash([])}}g.restore()}
// ---- dibujo de una tesela
let showMetro=false;
const sm=p=>{const q=new Path2D();q.moveTo(...p[0]);for(let i=0;i<p.length-1;i++){const a=p[i-1]||p[i],b=p[i],c=p[i+1],d=p[i+2]||c,l=Math.hypot(c[0]-b[0],c[1]-b[1]),t=(u,v)=>{const x=(v[0]-u[0])/6,y=(v[1]-u[1])/6,m=Math.hypot(x,y),f=m>l/3?l/3/m:1;return[x*f,y*f]},m=t(a,c),n=t(b,d);q.bezierCurveTo(b[0]+m[0],b[1]+m[1],c[0]-n[0],c[1]-n[1],c[0],c[1])}return q};
const METRO=D.metro.l.map((l,j)=>({c:D.metro.c[j],path:sm(l.map(n=>D.metro.s[n])),b:bbox(l.map(n=>D.metro.s[n]))}));
const STS=Object.entries(D.metro.s).map(([n,p])=>({n:n.split('|')[0],k:n,x:p[0],y:p[1]}));
const MAG=poly(D.maglev,0);
const PREC=D.places.filter(p=>p.n.startsWith('Palacio'));
const SV={h:['H','#c62f3d','Hospital'],p:['C','#2456a8','Comisaría'],b:['B','#d9660f','Bomberos'],e:['I','#6a4a9c','Instituto']};
const SVC=D.svc.map(([t,n,x,y,q])=>({t,n,x,y,q}));
const ED=D.ed.map(([q,[[lv,n]]])=>({lv,n,x:(q[0][0]+q[2][0])/2,y:(q[0][1]+q[2][1])/2,q,blk:q}));
const EDL=['PE','EB','EP','ES','EU'];
const PT={'Restaurante':['#d9730d','R'],'Café':['#8a5a2b','C'],'Bar':['#8e3b6b','Ba'],'Tienda':['#1f7fbf','T'],'Mercado':['#2e8b57','M'],'Centro comercial':['#1d5fa8','CC'],'Banco':['#44546a','$'],'Iglesia':['#6d5b7b','Ig'],'Hotel':['#b0386a','Ho'],'Cine':['#6b3fa0','Ci'],'Teatro':['#a0306b','Te'],'Museo':['#7a5c3e','Mu'],'Biblioteca':['#3d6b8c','Bi'],'Gimnasio':['#c4492f','G'],'Cancha deportiva':['#3f8f3f','Ca'],'Piscina':['#2a9bd0','Pi'],'Campo de tiro':['#8a6d3b','Ti'],'Armería de la SGKR':['#4b4b4b','Ar'],'Estación de tren':['#333333','Tr'],'Terminal de autobuses':['#2f6f6f','Bu'],'Gasolinera':['#c23b22','Ga'],'Estacionamiento':['#2563c9','P'],'Tribunal':['#5b4a2f','J'],'Registro Civil':['#566573','RC'],'Oficina de correos':['#b58a00','Co'],'Edificio de oficinas':['#7d8894','Of'],'Prisión':['#555555','Pr'],'Base militar':['#5d6b35','BM'],'Centro de adopción animal':['#9a6a4f','An'],'Cementerio':['#6f8068','Ce'],'Planta de agua':['#2f7fa8','Ag'],'Planta de energía':['#a67c00','En'],'Parque de atracciones':['#d9467a','At'],'Zoológico':['#4d8a3a','Zo'],'Acuario':['#1b8a9e','Ac']};
const POI=D.poi.map(([t,n,x,y,q])=>{const l=Math.hypot(q[1][0]-q[0][0],q[1][1]-q[0][1]),h=Math.hypot(q[3][0]-q[0][0],q[3][1]-q[0][1]),m=(a,b,k)=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k],P=(u,v)=>m(m(q[0],q[1],u),m(q[3],q[2],u),v);return{t,n,x,y,q,P,big:l*h>110}});
function poiDraw(g,view,z){if(z<1.3)return;const px=v=>v/z;g.textAlign='center';g.textBaseline='middle';
for(const e of POI){if(e.x<view[0]-40||e.x>view[2]+40||e.y<view[1]-40||e.y>view[3]+40)continue;if(!e.big&&z<2.2)continue;const P=e.P,
R=(u,v,w,h,f)=>{g.fillStyle=f;g.fill(poly([P(u,v),P(u+w,v),P(u+w,v+h),P(u,v+h)]))},L=(a,b,col,w)=>{g.strokeStyle=col;g.lineWidth=w;g.beginPath();g.moveTo(...P(...a));g.lineTo(...P(...b));g.stroke()},O=(u,v,r,f)=>{g.fillStyle=f;g.beginPath();g.arc(...P(u,v),r,0,7);g.fill()};
if(e.big){const t=e.t;R(0,0,1,1,t=='Parque de atracciones'?'#f3dce6':t=='Zoológico'||t=='Cementerio'?'#cfe0c2':t=='Base militar'?'#d5d9bf':t=='Campo de tiro'?'#e6d7b8':'#dedcd6');
if(t=='Centro comercial'){R(.05,.06,.9,.5,'#c7d3e6');for(let i=1;i<14;i++)L([i/15,.62],[i/15,.94],'#fff',px(1))}
else if(t=='Parque de atracciones'){[[.25,.3,3],[.7,.35,2.2],[.45,.72,2.6],[.8,.75,1.6]].forEach(([u,v,r])=>{g.strokeStyle='#d9467a';g.lineWidth=px(1.5);g.beginPath();g.arc(...P(u,v),r,0,7);g.stroke()});L([.05,.9],[.95,.1],'#fff',.7)}
else if(t=='Zoológico'){for(let i=0;i<3;i++)for(let j=0;j<3;j++)R(.06+i*.32,.06+j*.32,.25,.25,(i+j)%3==1?'#a5d3ee':'#b4d39b')}
else if(t=='Cementerio'){for(let i=1;i<12;i++)for(let j=1;j<9;j++)O(i/12,j/9,.28,'#8d9b86')}
else if(t=='Prisión'){g.strokeStyle='#555';g.lineWidth=.8;g.stroke(poly(e.q));R(.12,.15,.2,.7,'#b9b6ae');R(.4,.15,.2,.7,'#b9b6ae');R(.68,.15,.2,.7,'#b9b6ae')}
else if(t=='Base militar'){for(let i=0;i<4;i++)R(.07+i*.23,.08,.16,.22,'#a3ab86');L([.05,.55],[.95,.55],'#fff',1.4);R(.1,.68,.35,.22,'#a3ab86');R(.55,.68,.35,.22,'#a3ab86')}
else if(t=='Campo de tiro'){R(.06,.1,.18,.8,'#c9b48a');for(let i=1;i<6;i++)L([.28,i/6],[.93,i/6],'#fff',px(1));R(.93,.1,.04,.8,'#8a6d3b')}
else if(t=='Estación de tren'){R(.3,.08,.4,.42,'#c9c4ba');for(const v of[.62,.74,.86])L([0,v],[1,v],'#6b6b66',px(1.2))}
else if(t=='Terminal de autobuses'){R(.08,.08,.84,.25,'#c9c4ba');for(let i=1;i<8;i++)R(i/9,.45,.06,.45,'#f4f2ee')}
else if(t.startsWith('Planta')){[[.25,.35],[.55,.35],[.25,.7],[.55,.7]].forEach(([u,v])=>O(u,v,1.4,t=='Planta de agua'?'#a5d3ee':'#c9c4ba'));R(.72,.15,.2,.7,'#b9b6ae')}
else if(t=='Acuario'){R(.1,.12,.8,.76,'#a9d8e0')}
g.strokeStyle='#a9a49a';g.lineWidth=px(1);g.stroke(poly(e.q))}
else if(e.t=='Cancha deportiva'){R(.04,.04,.92,.92,'#cfe6c0');R(.12,.1,.76,.8,'#b4d39b');L([.12,.5],[.88,.5],'#fff',px(1));O(.5,.5,.5,'#e8f2e0')}
else if(e.t=='Estacionamiento'){R(.04,.04,.92,.92,'#d8d5cf');for(let i=1;i<7;i++){L([.1,i/7],[.4,i/7],'#fff',px(1));L([.6,i/7],[.9,i/7],'#fff',px(1))}}
else if(e.t=='Gasolinera'){R(.04,.04,.92,.92,'#d8d5cf');R(.12,.15,.76,.3,'#f2eee6');R(.2,.55,.6,.3,'#c9c1b3');[.3,.5,.7].forEach(u=>O(u,.3,.3,'#8d877d'))}
else{bld(g,e.q,hsh(e.x|0,e.y|0,5),z);if(e.t=='Piscina'){R(.22,.55,.56,.3,'#7cc4ea')}}}
g.textBaseline='alphabetic'}
// huellas variadas: L, U, H, peine, claustro, pabellones y torre escalonada
const BLD=[[[.1,.08,.8,.3],[.1,.38,.32,.54]],[[.08,.08,.26,.84],[.66,.08,.26,.84],[.34,.08,.32,.28]],[[.08,.08,.26,.84],[.66,.08,.26,.84],[.34,.4,.32,.2]],[[.08,.08,.24,.84],[.32,.1,.6,.18],[.32,.41,.6,.18],[.32,.72,.6,.18]],[[.08,.08,.84,.22],[.08,.7,.84,.22],[.08,.3,.22,.4],[.7,.3,.22,.4]],[[.08,.08,.84,.34],[.08,.58,.38,.34],[.54,.58,.38,.34],[.44,.42,.12,.16]],[[.12,.14,.76,.72],[.26,.26,.48,.48],[.38,.36,.24,.28]]];
function bld(g,q,h,z){const m=(a,b,k)=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k],P=(u,v)=>m(m(q[0],q[1],u),m(q[3],q[2],u),v),R=(u,v,w,t,f,dx=0,dy=0)=>{g.fillStyle=f;g.beginPath();[[u,v],[u+w,v],[u+w,v+t],[u,v+t]].forEach(([a,b],n)=>{const[x,y]=P(a,b);n?g.lineTo(x+dx,y+dy):g.moveTo(x+dx,y+dy)});g.fill()};
R(.02,.02,.96,.96,'#e9e6de');const k=h%BLD.length,parts=BLD[k],turn=h>>4&3,T_=([u,v,w,t])=>turn==0?[u,v,w,t]:turn==1?[1-v-t,u,t,w]:turn==2?[1-u-w,1-v-t,w,t]:[v,1-u-w,t,w];
for(const r of parts)R(...T_(r),'rgba(70,60,45,.18)',.28,.28);
parts.forEach((r,n)=>{const[u,v,w,t]=T_(r);R(u,v,w,t,k==6?['#cfc8bb','#dcd6ca','#e9e4da'][n]:'#cbc3b5');if(z>=3.5&&k!=6){R(u+.025,v+.025,w-.05,t-.05,'#ddd7cc');if(w>t)R(u+.05,v+t/2-.008,w-.1,.016,'#bdb4a4');else R(u+w/2-.008,v+.05,.016,t-.1,'#bdb4a4')}});
if(z>=4){for(let n=0;n<3;n++){const a=hsh(h,n,9)%parts.length,[u,v,w,t]=T_(parts[a]);R(u+w*(.15+.2*n),v+t*.3,Math.min(.07,w*.3),Math.min(.07,t*.3),'#aba293')}
g.fillStyle='#98c286';for(const[u,v]of[[.045,.045],[.955,.045],[.045,.955],[.955,.955]]){g.beginPath();g.arc(...P(u,v),.3,0,7);g.fill()}}}
function edDraw(g,view,z){if(z<2)return;for(const e of ED){if(e.x<view[0]-20||e.x>view[2]+20||e.y<view[1]-20||e.y>view[3]+20)continue;bld(g,e.q,hsh(e.x|0,e.y|0,11),z)}}
function svcDraw(g,view,z){if(z<2)return;for(const s of SVC){if(s.x<view[0]-20||s.x>view[2]+20||s.y<view[1]-20||s.y>view[3]+20)continue;bld(g,s.q,hsh(s.x|0,s.y|0,13),z)}}
const TREES=(()=>{const c=document.createElement('canvas'),S=112;c.width=c.height=S;const x=c.getContext('2d');let n=11;const r=()=>(n=(n*16807)%2147483647)/2147483647;
for(let i=0;i<8;i++)for(let j=0;j<8;j++){const px=(i+.2+r()*.6)*14,py=(j+.2+r()*.6)*14,R=4.5+r()*3;for(const dx of[-S,0,S])for(const dy of[-S,0,S]){x.beginPath();x.arc(px+dx+1.5,py+dy+2,R,0,7);x.fillStyle='rgba(60,95,45,.35)';x.fill();x.beginPath();x.arc(px+dx,py+dy,R,0,7);x.fillStyle=['#8fbd76','#83b36b','#9cc783'][(i+j*2)%3];x.fill()}}return c})();
const WAT=(D.nat.water+D.nat.block).split('Z').filter(r=>r.length>2).map(r=>r.slice(1).split('L').map(q=>q.split(' ').map(Number))),EO=new Map(),euOk=e=>{let v=EO.get(e.i);if(v===undefined){v=!inWood((e.b[0]+e.b[2])/2,(e.b[1]+e.b[3])/2)&&!WAT.some(r=>r.some(([x,y])=>x>e.b[0]&&x<e.b[2]&&y>e.b[1]&&y<e.b[3]&&inPoly(x,y,e.o)));EO.set(e.i,v)}return v};
const CASAS=(D.casas||[]).map(([p,t])=>({t,path:poly(p),x:p[0][0],y:p[0][1]})),SENDAS=(D.sendas||[]).map(([p,w])=>({w,path:poly(p,0),x:p[0][0],y:p[0][1]}));
const CCOL={pl:'#efe6cf',po:'#b7a084',li:'#a48a72',ca:'#cbb9a0',cr:'#c6a797',hu:'#cfe0ae',co:'#dbe3bd',mo:'#8d8577'};
function etnicas(g,view,z){if(z<.8)return;const cerca=o=>o.x>view[0]-60&&o.x<view[2]+60&&o.y>view[1]-60&&o.y<view[3]+60;
for(const s of SENDAS)if(cerca(s)){g.strokeStyle='#fbf8ef';g.lineWidth=Math.max(s.w,.8/z);g.stroke(s.path)}
for(const c of CASAS)if(cerca(c)){g.fillStyle=CCOL[c.t];g.fill(c.path);if(c.t=='co'){g.strokeStyle='#9c8a63';g.lineWidth=Math.max(.2,.8/z);g.stroke(c.path)}}}
let DIVS;
function tileDraw(g,view,z){const px=v=>v/z;g.fillStyle='#e2e0d9';g.fillRect(view[0],view[1],view[2]-view[0],view[3]-view[1]);
g.lineJoin=g.lineCap='round';g.fillStyle='#e2e0d9';g.fill(NAT.west);g.fillStyle='#efeee9';g.fill(NAT.terr);g.fillStyle='#f3f2ee';g.fill(NAT.city);
g.fillStyle='#dfe9cb';g.fill(PRADO,'evenodd');g.fillStyle='#f3f2ee';for(let n=0;n<3;n++){const P=new Path2D();for(const[x,y,w,h,t]of D.campos)if(t==n&&x<view[2]&&x+w>view[0]&&y<view[3]&&y+h>view[1])P.rect(x,y,w,h);g.fillStyle=['#e6dc93','#c9da93','#ecd9a6'][n];g.fill(P)}
if(z>=2){g.strokeStyle='#8a7a3a33';g.lineWidth=.25;g.beginPath();for(const[x,y,w,h,t]of D.campos)if(x<view[2]&&x+w>view[0]&&y<view[3]&&y+h>view[1])for(let v=y+1.2;v<y+h;v+=1.6){g.moveTo(x+.5,v);g.lineTo(x+w-.5,v)}g.stroke()}
g.fillStyle='#b4d39b';g.fill(NAT.wood,'evenodd');
if(z>=.55){const pt=g.createPattern(TREES,'repeat');pt.setTransform(new DOMMatrix().scale(1/14));g.fillStyle=pt;g.fill(NAT.wood,'evenodd')}
if(z>=.12){g.strokeStyle='#8fc4e4';g.lineWidth=Math.max(.5,px(.7));g.stroke(NAT.stream)}
for(const s of SEC)if(hit(s.b,view))sector(g,s,view,z);
bordes(g,view,z);poribelDraw(g,view,z);g.fillStyle='#e3e8d4';if(D.pb){const C=new Path2D();C.rect(-3e4,-4e4,8e4,8e4);C.addPath(PBP||(PBP=new Path2D(D.pb.p)));g.save();g.clip(C,'evenodd');g.fill(NAT.open,'evenodd');g.restore()}else g.fill(NAT.open,'evenodd');
g.fillStyle='#e9dfc6';g.fill(NAT.mal,'evenodd');g.fillStyle='#c4dfa8';g.fill(NAT.park,'evenodd');
if(z>=.55){const pt=g.createPattern(TREES,'repeat');pt.setTransform(new DOMMatrix().scale(1/10));g.save();g.globalAlpha=.6;g.fillStyle=pt;g.fill(NAT.park,'evenodd');g.restore()}
if(z<2)for(const e of EU)if(hit(e.b,view)){g.fillStyle='#e4e0d9';g.fill(e.op);if(z>=.9){g.fillStyle='#d0c7b9';g.fill(e.ring,'evenodd')}}
{g.fillStyle='#b4d39b';g.fill(NAT.wood,'evenodd'); if(z>=.55){const pt=g.createPattern(TREES,'repeat');pt.setTransform(new DOMMatrix().scale(1/14));g.fillStyle=pt;g.fill(NAT.wood,'evenodd')}
if(z>=1.5&&D.nat.trail){TRAIL=TRAIL||P2(D.nat.trail);g.strokeStyle='#f1ece0';g.lineWidth=Math.max(.3,1.6/z);g.setLineDash([6/z,3/z]);g.stroke(TRAIL);g.setLineDash([])}
g.strokeStyle='#8fc4e4';g.lineWidth=Math.max(.5,px(.7));if(z>=.12)g.stroke(NAT.stream)}
if(EU.length&&z>=2){for(const e of EU)if(hit(e.b,view)&&euOk(e)){g.fillStyle='#e4e0d9';g.fill(e.op);if(z>=.9){g.fillStyle='#d0c7b9';g.fill(e.ring,'evenodd');if(z>=4){g.strokeStyle='#b4ab9c';g.lineWidth=.8/z;g.stroke(e.ring)}}}}
if(z>=2){const F=new Path2D();for(const[p,w]of []){for(let i=1;i<p.length;i++){const[a,b]=p[i-1],[c,e]=p[i],l=Math.hypot(c-a,e-b);if(!l||Math.max(a,c)<view[0]-3||Math.min(a,c)>view[2]+3||Math.max(b,e)<view[1]-3||Math.min(b,e)>view[3]+3)continue;const ux=(c-a)/l,uy=(e-b)/l,o=w/2+.3;
for(let t=.2;t+1<l;t+=1.25)for(const sd of[-1,1]){const P=(du,dv)=>[a+ux*(t+du)-uy*sd*(o+dv),b+uy*(t+du)+ux*sd*(o+dv)];const fq=[P(0,0),P(1.05,0),P(1.05,.85),P(0,.85)];if(inWood(...P(.5,.4))||inPoly(...P(.5,.4),D.dip)||!free(fq,true))continue;F.moveTo(...P(0,0));F.lineTo(...P(1.05,0));F.lineTo(...P(1.05,.85));F.lineTo(...P(0,.85));F.closePath()}}}g.fillStyle='#c1b6a5';g.fill(F)}
if(relief.complete){g.save();g.globalCompositeOperation='multiply';const[x,y,w,h]=D.nat.box;g.globalAlpha=z<1?1:.45;g.drawImage(relief,x,y,w,h);g.restore()}

g.strokeStyle='#a5d3ee';g.lineWidth=Math.max(1.6,px(1.5));g.stroke(NAT.river);g.fillStyle='#a5d3ee';g.fill(NAT.water,'evenodd');g.fill(NAT.lago,'evenodd');
if(z>=1.5){g.strokeStyle='#a08f76';g.lineWidth=Math.max(.45,px(1.2));g.lineCap='butt';for(const p of D.muelles)g.stroke(poly(p,0));g.lineCap='round'}
for(const a of AREAS)if(hit(a.b,view))areaDraw(g,a,z);
g.strokeStyle='#77737f';g.lineWidth=Math.max(1.6,px(1.5));g.stroke(poly(D.quay,0));D.piers.forEach(p=>g.stroke(poly(p,0)));
const vis=ROADS.filter(r=>hit([r.b[0]-3,r.b[1]-3,r.b[2]+3,r.b[3]+3],view));
const line=(r,col,w)=>{g.strokeStyle=col;g.lineWidth=w;g.stroke(r.path)};
for(const r of vis)if(r.c==4&&z>=.15){line(r,'#8f8e96',px(2.4));line(r,'#fff',px(1.2))}
for(const r of vis)if(r.c==3&&z>=1)line(r,'#fff',Math.max(r.w,px(1)));
if(z>=1){DIVS=DIVS||(D.divs||[]).map(p=>({path:poly(p,0),b:bbox(p)}));for(const v of DIVS)if(hit(v.b,view))line(v,'#fff',Math.max(1.3,px(1.1)))}
for(const r of vis)if((r.c==1&&z>=.2)||(r.c==2&&z>=.45))line(r,'#c4c2c9',Math.max(r.w,px(r.c==1?2:1.2))+px(1.4));
for(const r of vis)if((r.c==1&&z>=.2)||(r.c==2&&z>=.45))line(r,'#fff',Math.max(r.w,px(r.c==1?2:1.2)));
if(z>=3){const T_=new Path2D();for(const r of vis)if(r.c==1||r.c==2){const p=r.p;let c=0;for(let i=1;i<p.length;i++){const[a,b]=p[i-1],[x,y]=p[i],l=Math.hypot(x-a,y-b);if(!l)continue;for(;c<l;c+=1.1){const ux=(x-a)/l,uy=(y-b)/l;for(const sd of[-1,1]){const tx=a+ux*c-uy*sd*r.w*.36,ty=b+uy*c+ux*sd*r.w*.36;if(tx<view[0]||tx>view[2]||ty<view[1]||ty>view[3])continue;T_.moveTo(tx+.17,ty);T_.arc(tx,ty,.17,0,7)}}c-=l}}g.fillStyle='#98c286';g.fill(T_)}
for(const[x,y,r]of D.plazas){if(z<.45)break;g.beginPath();g.arc(x,y,r,0,7);g.fillStyle='#fff';g.fill();g.beginPath();g.arc(x,y,r*.72,0,7);g.fillStyle='#eeeadd';g.fill();g.beginPath();g.arc(x,y,r*.46,0,7);g.fillStyle='#c6e3b4';g.fill();g.beginPath();g.arc(x,y,r*.15,0,7);g.fillStyle='#a5d3ee';g.fill()}
for(const r of vis)if(r.c==0){const w=px(Math.min(6,Math.max(1.6,z*1.6)));line(r,'#fff',w+px(2));line(r,'#1f1835',w)}
remates(g,vis,view,z);sentidos(g,vis,view,z);etnicas(g,view,z);edDraw(g,view,z);poiDraw(g,view,z);svcDraw(g,view,z);rascacielos(g,view,z);
if(showMetro&&z>=.3){g.setLineDash([px(7),px(5)]);g.strokeStyle='#514a68';g.lineWidth=px(2);g.stroke(MAG);g.setLineDash([])}
if(showMetro&&z>=.45){g.globalAlpha=z>=3?.75:.9;for(const m of METRO){g.strokeStyle=m.c;g.lineWidth=px(z<.8?1.1:z<2?1.8:2.6);g.stroke(m.path)}g.globalAlpha=1;
if(z>=.9)for(const s of STS){if(s.x<view[0]-40/z||s.x>view[2]+40/z||s.y<view[1]-20/z||s.y>view[3]+20/z)continue;g.beginPath();g.arc(s.x,s.y,px(z<2?2:3.6),0,7);g.fillStyle='#fff';g.fill();g.strokeStyle='#1d1d1b';g.lineWidth=px(1.3);g.stroke()
if(z>=2.8){g.font=`600 ${px(9.5)}px system-ui`;g.textAlign='center';g.lineWidth=px(3);g.strokeStyle='#fff';g.strokeText(s.n,s.x,s.y-px(7));g.fillStyle='#35333c';g.fillText(s.n,s.x,s.y-px(7))}}}
g.lineWidth=px(1);g.strokeStyle='#aaa6b4';g.setLineDash([px(3),px(5)]);D.zt.forEach(q=>g.stroke(poly(q.p)));g.strokeStyle='#6d6485';g.setLineDash([px(6),px(5)]);D.regl.forEach(q=>g.stroke(poly(q,0)));
g.strokeStyle='#4a4458';g.lineWidth=px(2);g.setLineDash([px(12),px(6)]);g.stroke(NAT.terr);g.lineWidth=px(1.6);g.stroke(NAT.city);g.setLineDash([]);
if(z>=1.6){g.textAlign='center';g.font=`600 ${px(10)}px system-ui`;for(const r of vis){if(r.c==4||(r.c>1&&z<4))continue;const p=r.p,i=p.length>>1;if(i<1)continue;const[a,b]=p[i-1],[c,e]=p[i];if(PREC.some(q=>Math.abs((a+c)/2-q.x)<22&&Math.abs((b+e)/2-q.y)<22))continue;let an=Math.atan2(e-b,c-a);if(an>Math.PI/2)an-=Math.PI;if(an<-Math.PI/2)an+=Math.PI;if(r.c>2&&tapa((a+c)/2,(b+e)/2,an,px(r.n.length*2.8)))continue;g.save();g.translate((a+c)/2,(b+e)/2);g.rotate(an);g.lineWidth=px(3);g.strokeStyle='#fff';g.strokeText(r.n,0,px(3.5));g.fillStyle='#55535c';g.fillText(r.n,0,px(3.5));g.restore()}}}
// ---- teselas en memoria
const TS=384,cache=new Map(),DPR=Math.min(2,devicePixelRatio||1);let queue=[],busy=0;
function render(t){const c=document.createElement('canvas');c.width=c.height=TS*DPR;const g=c.getContext('2d'),z=2**t.l,W=TS/z,f=z*DPR;g.setTransform(f,0,0,f,-t.i*W*f,-t.j*W*f);tileDraw(g,[t.i*W,t.j*W,(t.i+1)*W,(t.j+1)*W],z);return c}
function work(){busy=0;if(typeof PEND=='number'&&PEND&&!cache.size)return;const t=queue.shift();if(!t)return;cache.set(t.key,{c:render(t),l:t.l,i:t.i,j:t.j});while(cache.size>48)cache.delete(cache.keys().next().value);composite();if(queue.length&&!busy){busy=1;setTimeout(work,0)}}
function composite(){const W=svg.clientWidth,H=svg.clientHeight,s=base*k;if(cvm.width!=Math.round(W*DPR)||cvm.height!=Math.round(H*DPR)){cvm.width=Math.round(W*DPR);cvm.height=Math.round(H*DPR)}
const g=main_;g.setTransform(1,0,0,1,0,0);g.fillStyle='#e2e0d9';g.fillRect(0,0,cvm.width,cvm.height);
const l=Math.round(Math.log2(s)*2)/2,x0=cx-W/2/s,y0=cy-H/2/s,x1=cx+W/2/s,y1=cy+H/2/s;
const put=t=>{const w=TS/2**t.l,X=(t.i*w-x0)*s*DPR,Y=(t.j*w-y0)*s*DPR,S_=w*s*DPR;if(X<cvm.width&&Y<cvm.height&&X+S_>0&&Y+S_>0)g.drawImage(t.c,X,Y,S_+.6,S_+.6)};
const w=TS/2**l,need=[];for(let i=Math.floor(x0/w);i<=Math.floor(x1/w);i++)for(let j=Math.floor(y0/w);j<=Math.floor(y1/w);j++){const key=`${l},${i},${j},${+showMetro}`;if(!cache.has(key))need.push({key,l,i,j})}
if(need.length)[...cache.entries()].filter(([key,t])=>t.l!=l&&key.endsWith(','+ +showMetro)).map(e=>e[1]).sort((a,b)=>Math.abs(b.l-l)-Math.abs(a.l-l)).forEach(put);
for(let i=Math.floor(x0/w);i<=Math.floor(x1/w);i++)for(let j=Math.floor(y0/w);j<=Math.floor(y1/w);j++){const key=`${l},${i},${j},${+showMetro}`,t=cache.get(key);if(t){cache.delete(key);cache.set(key,t);put(t)}}
queue=need;if(queue.length&&!busy){busy=1;setTimeout(work,0)}
gridLabels(g,W,H,s);drawPins(g,W,H,s)}
relief.onload=()=>{cache.clear();draw()};
const inP=(x,y,q)=>{let c=false;for(let i=0,j=q.length-1;i<q.length;j=i++){const[a,b]=q[i],[e,f]=q[j];if((b>y)!=(f>y)&&x<(e-a)*(y-b)/(f-b)+a)c=!c}return c};
const PIT=['Salvora','Torent','Karsin','Veltis','Morkala','Ronzal'],MIR=['Tarlam','Kalar','Volsin','Dorev','Lemar','Nesvik','Sorvad','Zilvar'];
const zoneAt=(x,y)=>inP(x,y,D.ca)?D.zt.find(z=>inP(x,y,z.p))||D.zt[0]:undefined;
const where=(x,y)=>{const z=zoneAt(x,y);if(z)return`Subd. ${z.n} · C.A. de Or`;const dv=D.terr2&&inP(x,y,D.terr2)?'Voran':D.terr3&&inP(x,y,D.terr3)?'Seldas':D.terr4&&inP(x,y,D.terr4)?'Koral':D.terr5&&inP(x,y,D.terr5)?'Tivand':D.terr6&&inP(x,y,D.terr6)?'Nostra':D.terr7&&inP(x,y,D.terr7)?'Dervin':D.terr8&&inP(x,y,D.terr8)?'Lora':PIT.find((n,i)=>D['terr'+(i+9)]&&inP(x,y,D['terr'+(i+9)]))||MIR.find((n,i)=>D['terr'+(i+15)]&&inP(x,y,D['terr'+(i+15)]))||null;if(!dv&&!inP(x,y,D.terr))return'Fuera de los distritos del mapa';const g=D.regs.find(r=>inP(x,y,r.p));return(g?g.n+' · ':'')+'Distrito de '+(dv||'Orma')};
// ---- lugares
const IC={15:'✈',3:'✈',16:'⚓',7:'U',22:'♣'};
const places=D.places.map(p=>({type:'Lugar',n:p.n,x:p.x,y:p.y,i:IC[p.k]||'●',area:AREAS.find(a=>a.n==p.n)}));
const areas=AREAS.filter(a=>!places.some(p=>p.n==a.n)).map(a=>({type:a.n.startsWith('Parque')?'Parque':'Lugar',n:a.n,x:a.x,y:a.y,area:a}));
items.push(...places,...areas);
const TN={city:'Ciudad',reg:'Cabecera de región',pob:'Poblado',col:'Colonia étnica'};
D.towns.forEach(t=>items.unshift({type:TN[t.t],n:t.n,x:t.x,y:t.y}));
D.sites.forEach(s=>items.push({type:'Sitio',n:s[2],x:s[0],y:s[1]}));
SVC.forEach(s=>items.push({type:SV[s.t][2],n:s.n,x:s.x,y:s.y,q:s.q}));
ED.forEach(e=>items.push({type:'Instituto',n:e.n,x:e.x,y:e.y,q:e.q}));
POI.forEach(e=>items.push({type:e.t,n:e.n,x:e.x,y:e.y,q:e.q}));
STS.forEach(s=>items.push({type:'Estación'+({O:' · Metro de Orma',sv:' · Metro de Salvora',sm:' · Metro de Solmira',kl:' · Metro de Kalar',pn:' · Tren Ponun – C.A.'}[s.k.split('|')[1]]||' · Tren de la C.A.'),n:'Estación '+s.n,x:s.x,y:s.y}));
const TY_={0:'Autopista',1:'Avenida',2:'Bulevar',3:'Calle',4:'Carretera'};
ROADS.forEach(r=>items.push({type:TY_[r.c],n:r.n,p:r.p}));
const mid=p=>p[p.length>>1];
function nearest(x,y,list){let best,bd=1e9;for(const s of list)for(let i=1;i<s.p.length;i++){const[a,b]=s.p[i-1],[c,e]=s.p[i],dx=c-a,dy=e-b,t=Math.max(0,Math.min(1,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy||1))),q=Math.hypot(x-a-t*dx,y-b-t*dy);if(q<bd){bd=q;best=s}}return[best,bd]}
const streets=items.filter(i=>['Calle','Avenida','Bulevar','Carretera'].includes(i.type)),ways=items.filter(i=>i.type=='Autopista');
// calles interiores de las residenciales: numeradas desde 1 en cada zona
const RES=['sub','hyb','pris','garden','am'],hc=document.createElement('canvas').getContext('2d'),NUMZ={};
const inRes=(s,x,y)=>hc.isPointInPath(s.path,x,y,'evenodd');
const zonaDe=(x,y)=>zoneAt(x,y)?.n||D.towns.reduce((a,t)=>Math.hypot(t.x-x,t.y-y)<Math.hypot(a.x-x,a.y-y)?t:a).n;
// nombre de la calle de la cuadricula en el punto: eje 0 o 1, indice i
const gName=(s,ax,i,x,y)=>D.gn[s.a+'|'+s.w+'|'+s.h+'|'+ax+'|'+i+'|'+zonaDe(x,y)+(RES.includes(s.k)?'|r':'')];
function stOf(x,y){const[road,dr]=nearest(x,y,streets);const s=SEC.find(s=>inRes(s,x,y));if(!s)return road.n;
const c=Math.cos(s.a),q=Math.sin(s.a),u=x*c+y*q,v=-x*q+y*c,iu=Math.round(u/s.w),iv=Math.round(v/s.h),du=Math.abs(u-iu*s.w),dv=Math.abs(v-iv*s.h);
if(dr<=Math.min(du,dv))return road.n;const n=gName(s,du<dv?0:1,du<dv?iu:iv,x,y);return n||road.n}
// direccion y codigo postal: Estado-localidad-calle (C.A. de Or = 00; Estado de Or = 08)
const LOCS=['Orma',...D.towns.filter(t=>!t.v).map(t=>t.n).filter(n=>n!='Orma').sort((a,b)=>a.localeCompare(b,'es')),...[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21].flatMap(k=>D.towns.filter(t=>t.v==k).map(t=>t.n).sort((a,b)=>a.localeCompare(b,'es')))];
const locDe=(x,y)=>{if(zoneAt(x,y))return{cp:'00-1',z:D.zones.map(z=>z.n)};const n=zonaDe(x,y);const t=D.towns.find(t=>t.n==n);const ini=t&&t.v>=14?14:t&&t.v>=8?8:0;return{cp:(ini==14?'07-':ini==8?'10-':'08-')+(LOCS.indexOf(n)+1-(ini?LOCS.findIndex(m=>(D.towns.find(t=>t.n==m).v||0)>=ini):0)),z:[n]}};
const CPM=new Map();
function cpDe(st,x,y){const L=locDe(x,y);let m=CPM.get(L.cp);if(!m){const names=new Set(streets.concat(ways).map(r=>r.n));for(const k_ in D.gn)if(L.z.includes(k_.split('|')[5]))names.add(D.gn[k_]);
let seed=[...L.cp].reduce((a,c)=>a*31+c.charCodeAt(0)|0,7);const rnd=()=>{seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t^=t+Math.imul(t^t>>>7,61|t);return((t^t>>>14)>>>0)/4294967296};
const c=[];for(let i=1000;i<10000;i++)c.push(i);for(let i=c.length-1;i>0;i--){const j=rnd()*(i+1)|0;[c[i],c[j]]=[c[j],c[i]]}
CPM.set(L.cp,m=new Map([...names].sort().map((n,i)=>[n,c[i%c.length]])))}
return m.has(st)?L.cp+'-'+m.get(st):null}
function dirDe(o){const{x,y}=o,P=o.q||o.area?.p||[[x,y]];const s=SEC.find(s=>inRes(s,x,y));
if(s){const c=Math.cos(s.a),q=Math.sin(s.a),U=P.map(([a,b])=>a*c+b*q),V=P.map(([a,b])=>-a*q+b*c),rng=(W,d)=>{const lo=Math.floor(Math.min(...W)/d),hi=Math.ceil(Math.max(...W)/d);return[lo,hi>lo?hi:lo+1]},
I=rng(U,s.w),J=rng(V,s.h),tall=(J[1]-J[0])*s.h>=(I[1]-I[0])*s.w,ax=tall?0:1,u=tall?x*c+y*q:-x*q+y*c,d=tall?s.w:s.h,F=tall?I:J,C=tall?J:I,
ord=Math.abs(u-F[0]*d)<=Math.abs(u-F[1]*d)?F:[F[1],F[0]],front=gName(s,ax,ord[0],x,y)||gName(s,ax,ord[1],x,y),cr=[...new Set(C.map(i=>gName(s,1-ax,i,x,y)).filter(n=>n&&n!=front))];
if(front)return{st:front,txt:front+(cr.length>1?`, entre ${cr[0]} y ${cr[1]}`:cr.length?`, esquina ${cr[0]}`:'')}}
const near=[];for(const r of streets){const[,dd]=nearest(x,y,[r]);if(dd<30)near.push([dd,r.n])}near.sort((a,b)=>a[0]-b[0]);const N=[...new Set(near.map(e=>e[1]))];
if(!N.length){const[r]=nearest(x,y,streets);return{st:r.n,txt:'Cerca de '+r.n}}
return{st:N[0],txt:N[0]+(N.length>2?`, cerca de ${N[1]} y ${N[2]}`:N.length>1?`, cerca de ${N[1]}`:'')}}
// sin rotulos de calle sobre parques, bosques ni recintos
const HIT=document.createElement('canvas').getContext('2d');
const TAPAS=[NAT.park,NAT.wood,NAT.water,NAT.lago,NAT.mal,P2(D.nat.block),P2(D.nat.open||'')];
const verde=(x,y)=>TAPAS.some(p=>HIT.isPointInPath(p,x,y,'evenodd'))||AREAS.some(a=>x>=a.b[0]&&x<=a.b[2]&&y>=a.b[1]&&y<=a.b[3]&&HIT.isPointInPath(a.path,x,y));
const tapa=(x,y,ang,m)=>[-1,-.5,0,.5,1].some(t=>verde(x+Math.cos(ang)*m*t,y+Math.sin(ang)*m*t));
// tampoco encima de avenidas, bulevares o autopistas
const MAYOR=ROADS.filter(r=>r.c<3);
const enVia=(x,y,ang,m)=>[-1,0,1].some(t=>{const u=x+Math.cos(ang)*m*t,v=y+Math.sin(ang)*m*t;return MAYOR.some(r=>{const d=r.w/2+1;if(u<r.b[0]-d||u>r.b[2]+d||v<r.b[1]-d||v>r.b[3]+d)return false;return r.p.some((p,i)=>{if(!i)return false;const[a,b]=r.p[i-1],dx=p[0]-a,dy=p[1]-b,k=Math.max(0,Math.min(1,((u-a)*dx+(v-b)*dy)/(dx*dx+dy*dy||1)));return Math.hypot(u-a-dx*k,v-b-dy*k)<d})})});
// rotulos de la cuadricula, solo de muy cerca
function gridLabels(g,W,H,s){if(s<9)return;const X0=cx-W/2/s,Y0=cy-H/2/s,X1=cx+W/2/s,Y1=cy+H/2/s,hechos=[];
g.save();g.setTransform(DPR,0,0,DPR,0,0);g.font='600 11px system-ui,sans-serif';g.textAlign='center';g.textBaseline='middle';g.lineWidth=3;g.strokeStyle='#fff';g.fillStyle='#5c5866';
for(const S of SEC){const[a,b,e,f]=S.b;if(e<X0||a>X1||f<Y0||b>Y1)continue;const c=Math.cos(S.a),q=Math.sin(S.a),P=[[X0,Y0],[X1,Y0],[X1,Y1],[X0,Y1]];
for(const ax of[0,1]){const rot=P.map(([x,y])=>ax?-x*q+y*c:x*c+y*q),oth=P.map(([x,y])=>ax?x*c+y*q:-x*q+y*c),d=ax?S.h:S.w,paso=170/s;
for(let i=Math.ceil(Math.min(...rot)/d);i<=Math.floor(Math.max(...rot)/d);i++){for(let t=Math.floor(Math.min(...oth)/paso)*paso+(ax?paso/2:paso/4);t<Math.max(...oth);t+=paso){
const u=ax?t:i*d,v=ax?i*d:t,x=u*c-v*q,y=u*q+v*c;if(x<X0||x>X1||y<Y0||y>Y1||!inRes(S,x,y))continue;const n=gName(S,ax,i,x,y);if(!n)continue;
const px=(x-X0)*s,py=(y-Y0)*s;if(hechos.some(h=>Math.hypot(h[0]-px,h[1]-py)<60))continue;hechos.push([px,py]);
let ang=S.a+(ax?0:Math.PI/2);if(ang>Math.PI/2)ang-=Math.PI;if(ang<=-Math.PI/2)ang+=Math.PI;
if(tapa(x,y,ang,g.measureText(n).width/2/s)||enVia(x,y,ang,g.measureText(n).width/2/s))continue;
g.save();g.translate(px,py);g.rotate(ang);g.strokeText(n,0,0);g.fillText(n,0,0);g.restore()}}}}g.restore()}
const selG=G();const bsel=path(selG,'fill:url(#cris);stroke:rgba(139,0,0,.7);stroke-width:2;pointer-events:none','');
const hl=path(svg,'stroke:var(--sel);stroke-opacity:.38;stroke-width:10',''),ml=path(svg,'stroke:var(--sel);stroke-width:3;stroke-dasharray:7 7','');
// ---- marcas de sitios y rotulos
const labels=[];
function lab(x,y,t,px,min,w=600,col='#444'){const e=el('text',{x,y,fill:col,'font-weight':w});e.textContent=t;const l={e,px,min};labels.push(l);return l}
const townDots=D.towns.map(t=>{const c=el('circle',{cx:t.x,cy:t.y,fill:'#fff',stroke:'#4a4458','stroke-width':2,'vector-effect':'non-scaling-stroke'});const big=t.t=='city',l=lab(t.x,t.y,big?t.n.toUpperCase():t.n,big?14:12,big?0:t.t=='reg'?.2:.4,big?800:700,'#1d1d1b');l.pr=big?6:t.t=='reg'?4:2;l.city=big;l.dy=big?18:15;l.max=3;return{c,t}});
const siteM=D.sites.map(s=>{const g=el('g',{});el('path',{d:'M0 -6l6 6l-6 6l-6 -6z',style:'fill:#9a5b2e;stroke:#fff;stroke-width:1.5'},g);const l=lab(s[0],s[1],s[2],11,.45,700,'#7a431c');l.dy=16;l.pr=1.5;return{g,s}});
lab(D.dip.reduce((a,p)=>a+p[0],0)/D.dip.length,D.dip.reduce((a,p)=>a+p[1],0)/D.dip.length-14,'ZONA DIPLOMÁTICA',12,1,700,'#7a6a3a').pr=4;
D.nl.forEach(([x,y,n,m,t])=>lab(x,y,n,12,m,600,'#2a6d96').pr=3);
{const M_={};for(const r of D.regs){const p=r.p;let A=0,X=0,Y=0;for(let k=0;k<p.length;k++){const[x0,y0]=p[k],[x1,y1]=p[(k+1)%p.length],c=x0*y1-x1*y0;A+=c;X+=(x0+x1)*c;Y+=(y0+y1)*c}if(A&&(!M_[r.n]||Math.abs(A)>M_[r.n][0]))M_[r.n]=[Math.abs(A),X/(3*A),Y/(3*A)]}
for(const[n,[,x,y]]of Object.entries(M_)){const l=lab(x,y,n.toUpperCase(),11,n.startsWith('Ciudad')?.18:.03,700,'#6d6485');l.max=1;l.pr=2.5}}
D.zones.forEach(z=>{const l=lab(z.l[0],z.l[1],z.n.toUpperCase(),12,.6,700,'#8a8696');l.pr=3;l.max=6});
lab(345,975,'C.A. DE OR',13,0,800,'#4a4458').pr=5;labels[labels.length-1].max=.6;labels[labels.length-1].capital=true;
lab(-300,1900,'MIRAVIA',13,0,600,'#77756e').pr=1;
AREAS.forEach(a=>{if(a.n.startsWith('Parque empresarial')||a.n.startsWith('Parque industrial'))return void lab(a.x,a.y,a.n,11,2,700,'#4f4a63');if(a.n.startsWith('Parque'))lab(a.x,a.y,a.n,11,3,600,'#3f6b33')});
D.plazas.forEach(p=>{if(p[3])lab(p[0],p[1]-p[2]-2,p[3],11,3,700,'#3b3846')});
const sede=n=>/^(Embajada|Ministerio|Secretaría|Congreso|Presidencia|ONP|ONS|Secord|Organización|Instituto Nacional|Comité|Corte)/.test(n);
const pins=places.map(p=>{const a=el('g',{});a.p=p;const pal=p.n.startsWith('Palacio'),big=p.area&&p.i!='●';if(!pal){const l=lab(p.x,p.y,p.n,12,big?1.5:2.8,700,'#3b3846');l.dy=13;l.pr=big?2.5:1}if(sede(p.n)){a.min=99;if(!pal&&labels.length&&labels[labels.length-1].e.textContent==p.n)labels.pop().e.remove()}else a.min=pal?99:p.n.startsWith('Embajada')?5:big?1.3:2.2;return a});
const palT=places.filter(p=>p.n.startsWith('Palacio')).map(p=>{const e=el('text',{x:0,y:0,fill:'#3b3846','font-weight':800,'text-anchor':'middle',style:'font-size:9px'});['Palacio de',p.n.replace('Palacio de ','')].forEach((t,i)=>el('tspan',{x:0,dy:i?11:-2},e).textContent=t);return{e,p}});
const me={x:880,y:920},meG=el('g',{});el('circle',{r:18,fill:'#2f6fe0',opacity:.2},meG);el('circle',{r:8,fill:'#2f6fe0',stroke:'#fff','stroke-width':3},meG);
const dotSel=el('circle',{r:0,fill:'var(--sel)',stroke:'#fff','stroke-width':2,'vector-effect':'non-scaling-stroke'});
const LAT=38.6249516,LON=-90.1800812,M=25,K=Math.cos(LAT*Math.PI/180);
const geo=(x,y)=>[LAT-(y-975)*M/111320,LON+(x-345)*M/(111320*K)];
const coord=(x,y)=>geo(x,y).map(v=>v.toFixed(5)).join(', ');
const temp=(x,y)=>zoneAt(x,y)?2:1;
const fmt=m=>m<1000?Math.round(m/10)*10+' m':(m/1000).toFixed(1).replace('.',',')+' km';
let cx=880,cy=960,k=4.6,base=1,sel=null,measure=false,pts=[];
let pending=0;function draw(){if(!pending)pending=requestAnimationFrame(()=>{pending=0;paint()})}
function paint(){const W=svg.clientWidth,H=svg.clientHeight,s=base*k;
svg.setAttribute('viewBox',`${cx-W/2/s} ${cy-H/2/s} ${W/s} ${H/s}`);composite();
const used=[];[...labels].sort((a,b)=>(b.pr||0)-(a.pr||0)).forEach(l=>{let on=k>=l.min&&k<(l.max||99)&&(s>=.07||l.capital||(l.city&&s>=.04));if(on){const x=(+l.e.getAttribute('x')-cx)*s,y=(+l.e.getAttribute('y')-cy)*s+(l.dy||0),w=l.e.textContent.length*l.px*.32+4,h=l.px*.65,r=[x-w,y-h,x+w,y+h*.6];on=Math.abs(x)<W&&Math.abs(y)<H&&!used.some(u=>r[0]<u[2]&&r[2]>u[0]&&r[1]<u[3]&&r[3]>u[1]);if(on)used.push(r)}l.e.style.display=on?'':'none';if(on){l.e.style.fontSize=l.px/s+'px';l.e.setAttribute('transform',`translate(0 ${(l.dy||0)/s})`)}});
pins.forEach(a=>{a.style.display=k>=a.min?'':'none';a.setAttribute('transform',`translate(${a.p.x} ${a.p.y}) scale(${1/s})`)});
townDots.forEach(({c,t})=>{c.style.display=k<2&&(t.t!='col'||k>=.2)?'':'none';c.setAttribute('r',(t.t=='city'?6:t.t=='reg'?4.5:3)*(s<.04?.7:1)/s)});
siteM.forEach(({g,s:q})=>{g.style.display=k>=.3?'':'none';g.setAttribute('transform',`translate(${q[0]} ${q[1]}) scale(${1/s})`)});
palT.forEach(({e,p})=>{e.style.display=k>=15?'':'none';e.setAttribute('transform',`translate(${p.x} ${p.y}) scale(${1/s})`)});
meG.setAttribute('transform',`translate(${me.x} ${me.y}) scale(${1/s})`);
if(sel&&sel.type=='Punto')dotSel.setAttribute('r',7/s);
drawStops(s);
const m=[100,200,500,1000,2000,5000,10000,20000,50000].find(v=>v/M*s>50)||50000,sc=$('sc');sc.style.width=m/M*s+'px';sc.textContent=fmt(m)}
function panel(){const o=sel||me,x=o.x,y=o.y;const top=$('top');top.textContent='';
const add=(tag,t)=>{const e=document.createElement(tag);e.textContent=t;top.append(e)};
const street=sel&&(['Calle','Avenida','Bulevar','Carretera','Autopista'].includes(sel.type))?sel.n:stOf(x,y);
const via=sel&&sel.n==street,dir=via?{st:street,txt:sel.type}:dirDe(o),cp=cpDe(dir.st,x,y);
add('b',sel?(sel.n||'Punto del mapa'):'Tu ubicación');add('div',dir.txt);add('div',where(x,y));add('small',(cp?'C.P. '+cp+' · ':'')+coord(x,y));
clima(x,y);$('sh').hidden=!sel;dial()}
function dial(){if($('dial').hidden)return;let a=0,t='Norte arriba';if(sel){a=(Math.atan2(sel.x-me.x,me.y-sel.y)*180/Math.PI+360)%360;t=`${Math.round(a)}° · ${['N','NE','E','SE','S','SO','O','NO'][Math.round(a/45)%8]} · ${fmt(Math.hypot(sel.x-me.x,sel.y-me.y)*M)}`}
$('dial').innerHTML=`<svg width="74" height="74" viewBox="-37 -37 74 74"><circle r="34" fill="#fff8" stroke="#1f1835" stroke-width="2"/><text y="-21" text-anchor="middle" font-size="12" font-weight="700">N</text><path transform="rotate(${a})" d="M0-18L7 12L0 7L-7 12Z" fill="#8b0000"/></svg><br>${t}`}
function select(it){closeRoute();hl.setAttribute('d','');bsel.setAttribute('d','');dotSel.setAttribute('r',0);sel=it;
if(it){if(it.area)hl.setAttribute('d',d(it.area.p,1));
if(it.q)bsel.setAttribute('d',d(it.q,1));else if(it.area){}else if(it.p)hl.setAttribute('d',d(it.p));else{dotSel.setAttribute('cx',it.x);dotSel.setAttribute('cy',it.y)}}
paint();panel()}
function flash(t){const m=$('msg');m.textContent=t;m.hidden=false;clearTimeout(flash.t);flash.t=setTimeout(()=>m.hidden=true,3000)}
function fit(){base=Math.min(svg.clientWidth/1700,svg.clientHeight/1650);paint()}
const world=(px,py)=>{const s=base*k;return[cx+(px-svg.clientWidth/2)/s,cy+(py-svg.clientHeight/2)/s]};
function zoom(f,px=svg.clientWidth/2,py=svg.clientHeight/2){const a=world(px,py);k=Math.min(150,Math.max(.12,k*f));const b=world(px,py);cx+=a[0]-b[0];cy+=a[1]-b[1];draw()}
function buildingAt(x,y){const z=zoneAt(x,y),t=z?null:D.towns.find(t=>Math.hypot(t.x-x,t.y-y)<t.r*1.3),mk=(q,id)=>({type:'Edificio',n:z?`Edificio ${z.code}-${id}`:`Edificio ${id}${t?', '+t.n:''}`,x,y,q});
for(const e of EU)if(hit(e.b,[x,y,x,y])&&inP(x,y,e.o))return mk(e.o,`C${e.i+1}`);
for(const s of SEC){if(!hit(s.b,[x,y,x,y])||!main_.isPointInPath(s.path,x*1,y*1,'evenodd'))continue;const[u,v]=rot(s,x,y),i=Math.floor(u/s.w),j=Math.floor(v/s.h);if(wooded(s,i,j)||(isPark(s,i,j)&&!inDip(s,i,j)))return;if(inDip(s,i,j)){const v=villas(s,i,j).find(({lot:[a,b,w,h]})=>u>=a&&u<=a+w&&v>=b&&v<=b+h);if(!v)return;const[a,b,w,h]=v.house;return mk([unrot(s,a,b),unrot(s,a+w,b),unrot(s,a+w,b+h),unrot(s,a,b+h)],`R${s.i}-${Math.abs(i)}${Math.abs(j)}`)}const c_=cellC(s,i,j),all=[...c_.t,...c_.b],n=all.findIndex(([a,b,w,h])=>u>=a&&u<=a+w&&v>=b&&v<=b+h);if(n<0)return;const[a,b,w,h]=all[n];return mk([unrot(s,a,b),unrot(s,a+w,b),unrot(s,a+w,b+h),unrot(s,a,b+h)],`${s.i}-${Math.abs(i)}${Math.abs(j)}-${n+1}`)}}
function tap(px,py){const[x,y]=world(px,py),s=base*k;$('res').hidden=true;
if(picking){picking=false;me.x=x;me.y=y;me.name=stOf(x,y);paint();openRoute();return}
if(measure){if(pts.length==2)pts=[];pts.push([x,y]);ml.setAttribute('d',d(pts.length>1?pts:[pts[0],pts[0]]));flash(pts.length<2?'Toca el segundo punto':'Distancia: '+fmt(Math.hypot(pts[1][0]-pts[0][0],pts[1][1]-pts[0][1])*M));return}
const ic=drawn.find(d=>Math.hypot(d.X-px,d.Y-14-py)<15);if(ic){select({...ic.it,x:ic.x,y:ic.y});return}
let it=places.find(p=>k>=1.3&&!sede(p.n)&&Math.hypot(p.x-x,p.y-y)*s<24);
if(!it&&showMetro&&k>=2.5){const q=STS.find(q=>Math.hypot(q.x-x,q.y-y)*s<14);if(q)it=items.find(i=>i.n=='Estación '+q.n&&i.x==q.x)}
if(!it){const t=k<2&&D.towns.find(t=>Math.hypot(t.x-x,t.y-y)*s<22);if(t)it=items.find(i=>i.n==t.n)}
if(!it){const q=D.sites.find(q=>Math.hypot(q[0]-x,q[1]-y)*s<18);if(q)it=items.find(i=>i.type=='Sitio'&&i.n==q[2])}
if(!it&&k>=3.5){const q=SVC.find(q=>Math.hypot(q.x-x,q.y-y)*s<14||inPoly(x,y,q.q));if(q)it=items.find(i=>i.n==q.n)}
if(!it&&k>=3){const p=POI.find(e=>inPoly(x,y,e.q));if(p)it=items.find(i=>i.n==p.n)}
if(!it&&k>=4){const e=ED.find(e=>inPoly(x,y,e.q));if(e)it=items.find(i=>i.n==e.n)}
if(!it&&k>=4){const a=AREAS.find(a=>inP(x,y,a.p)&&a.t!='air');if(a)it=items.find(i=>i.area==a);else it=buildingAt(x,y)}
if(!it){const[w,q]=nearest(x,y,ways);if(q*s<10)it=w}
if(!it&&k>=.8){const f=D.campos.find(([a,b,w,h])=>x>=a&&x<=a+w&&y>=b&&y<=b+h);if(f)it={type:'Campo de cultivo',n:`Campo de ${['maíz','soja','cereal'][f[4]]}, ${Math.round(f[2]*f[3]*.0625)} ha`,x,y,q:[[f[0],f[1]],[f[0]+f[2],f[1]],[f[0]+f[2],f[1]+f[3]],[f[0],f[1]+f[3]]]}}
if(!it&&k>=1.3){const[w,q]=nearest(x,y,streets);if(q*s<10)it=w}
if(!it){const a=AREAS.find(a=>inP(x,y,a.p));if(a)it=items.find(i=>i.area==a)}
if(!it)it={type:'Punto',x,y};else if(!it.q)it={...it,x,y};
select(it)}

// ---- categorias, iconos y clima
el('linearGradient',{id:'cris',x1:0,y1:0,x2:1,y2:1},el('defs',{})).innerHTML='<stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".45" stop-color="#8b0000" stop-opacity=".22"/><stop offset="1" stop-color="#8b0000" stop-opacity=".42"/>';
const IP={vaca:'M7 8L4 6c0 3 1 4 3 4M17 8l3-2c0 3-1 4-3 4M7 8h10l-1 8a4 4 0 01-8 0zM9 17h6M10 12v.5M14 12v.5',avion:'M12 3c1 0 1.500 1 1.500 2.500V10l7 4v2l-7-2v4l2 1.500V21l-3.500-1-3.500 1v-1.500l2-1.500v-4l-7 2v-2l7-4V5.500C10.500 4 11 3 12 3z',barco:'M4 15l8-3 8 3-2 5H6zM6 14V8h12v6M12 8V4M3 21h18',palacio:'M3 21h18M5 21v-9h14v9M5 12l7-7 7 7M10 21v-4h4v4M12 5V2',nota:'M9 18V5l10-2v12M9 18a3 2.500 0 11-6 0 3 2.500 0 016 0zM19 15a3 2.500 0 11-6 0 3 2.500 0 016 0z',iglesia:'M12 2v6M9 5h6M5 21v-9l7-4 7 4v9zM10 21v-4a2 2 0 014 0v4',rest:'M7 3v7a2 2 0 004 0V3M9 3v18M17 3c-2 0-3 3-3 7h3v11',cafe:'M5 8h11v6a4 4 0 01-4 4H9a4 4 0 01-4-4zM16 9h2a2 2 0 010 5h-2M6 21h10',bar:'M4 5h16l-8 9zM12 14v6M8 20h8',
tree:'M12 3l5 7h-3l4 6H6l4-6H7zM12 16v5',museo:'M3 9l9-5 9 5zM6 10v8M10 10v8M14 10v8M18 10v8M4 20h16',teatro:'M5 4h14v8a7 7 0 01-14 0zM8 9h2M14 9h2M9 13c2 2 4 2 6 0',cine:'M4 9h16v11H4zM4 9l2-5 14 1-1 4M9 4l2 5M14 5l2 4',libro:'M12 6c-2-2-6-2-8-1v13c2-1 6-1 8 1 2-2 6-2 8-1V5c-2-1-6-1-8 1zM12 6v13',rueda:'M12 4a7 7 0 100 14 7 7 0 000-14zM12 4v14M5 11h14M8 21l4-10 4 10',pata:'M8 9a1.500 2 0 100-.1M16 9a1.500 2 0 100-.1M12 7a1.500 2 0 100-.1M12 12c-4 2-6 7-2 7 1 0 1-1 2-1s1 1 2 1c4 0 2-5-2-7z',pez:'M3 12c4-6 11-6 14 0-3 6-10 6-14 0zM17 12l4-4v8zM7 11h.100',
estadio:'M3 8c0-5 18-5 18 0s-18 5-18 0zM3 8v8c0 5 18 5 18 0V8M8 13v6M16 13v6',pesa:'M4 9v6M7 7v10M17 7v10M20 9v6M7 12h10',balon:'M12 3a9 9 0 100 18 9 9 0 000-18zM12 8l4 3-2 5h-4l-2-5zM12 3v5M16 11l5-1M14 16l3 4M10 16l-3 4M8 11l-5-1',ola:'M3 17c3 3 6-3 9 0s6-3 9 0M9 14V6a2 2 0 014 0M15 14V6a2 2 0 014 0M9 9h6',
cesta:'M4 9h16l-2 11H6zM8 9l4-6 4 6M10 13v4M14 13v4',tienda:'M4 10v10h16V10M3 10l2-6h14l2 6c0 3-4 3-4.500 0 0 3-4 3-4.500 0 0 3-4 3-4.500 0C7 13 3 13 3 10zM9 20v-5h6v5',bolsa:'M5 8h14l-1 13H6zM9 10V6a3 3 0 016 0v4',
cama:'M3 6v14M3 15h18v5M21 15v-3a3 3 0 00-3-3h-8v6M6.500 12a1 1 0 100-.1',cruz:'M4 4h16v16H4zM12 8v8M8 12h8',banco:'M12 3v18M16 7c-2-2-8-2-8 2s8 2 8 6-6 4-8 2',carta:'M3 6h18v12H3zM3 7l9 7 9-7',oficina:'M5 21V3h10v18M15 9h4v12M3 21h18M8 7h1M11 7h1M8 11h1M11 11h1M8 15h1M11 15h1',
tren:'M7 3h10a1 1 0 011 1v11a2 2 0 01-2 2H8a2 2 0 01-2-2V4a1 1 0 011-1zM6 10h12M9 13.500h.100M15 13.500h.100M9 17l-2 4M15 17l2 4',bus:'M5 5h14v12H5zM5 11h14M8 14h.100M16 14h.100M7 17v3M17 17v3',gas:'M5 21V4h9v17M3 21h13M7 7h5v4H7zM14 12h3v5a1.500 1.500 0 003 0V8l-3-3',park:'M8 21V3h5a5 5 0 010 10H8',
birrete:'M2 9l10-5 10 5-10 5zM6 11v5c3 3 9 3 12 0v-5M22 9v6',poli:'M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6zM12 8l1.200 2.500 2.800.4-2 2 .5 2.800-2.500-1.300-2.500 1.300.5-2.800-2-2 2.800-.4z',fuego:'M12 3c1 4 6 6 6 11a6 6 0 01-12 0c0-3 2-4 3-7 1 1 2 2 2 4 1-2 2-4 1-8z',
gob:'M3 10l9-6 9 6zM5 11v7M9.500 11v7M14.500 11v7M19 11v7M3 21h18M12 4V2',balanza:'M12 4v16M7 20h10M5 7h14M5 7l-3 6h6zM19 7l-3 6h6z',id:'M3 5h18v14H3zM8 10a2 2 0 100-.1M5.500 16c1-3 4-3 5 0M13 10h5M13 14h5',mundo:'M12 3a9 9 0 100 18 9 9 0 000-18zM3 12h18M12 3c-6 5-6 13 0 18M12 3c6 5 6 13 0 18',
mira:'M12 5a7 7 0 100 14 7 7 0 000-14zM12 2v6M12 16v6M2 12h6M16 12h6',candado:'M6 11h12v10H6zM8 11V7a4 4 0 018 0v4M12 15v2',estrella:'M12 3l2.600 6 6.400.5-4.900 4.200 1.500 6.300L12 16.600 6.400 20l1.500-6.300L3 9.500 9.400 9z',tumba:'M7 21V9a5 5 0 0110 0v12M5 21h14M12 9v6M10 11h4',rayo:'M13 2L5 14h6l-1 8 9-13h-6z',mas:'M5 12h.100M12 12h.100M19 12h.100'};
const T2=(n,i)=>({n,i,f:p=>p.t==n});
const gobf=r=>p=>p.t=='sede'&&r.test(p.name);
const GRUPOS=[['Comida y bebida',[['Restaurantes','rest',p=>p.t=='Restaurante'],['Cafés','cafe',p=>p.t=='Café'],['Bares','bar',p=>p.t=='Bar']]],
['Qué hacer',[['Parques','tree',p=>p.t=='parque'],['Museos','museo',p=>p.t=='Museo'],['Teatros','teatro',p=>p.t=='Teatro'],['Cines','cine',p=>p.t=='Cine'],['Bibliotecas','libro',p=>p.t=='Biblioteca'],['Atracciones','rueda',p=>p.t=='Parque de atracciones'],['Zoológico','pata',p=>p.t=='Zoológico'],['Acuario','pez',p=>p.t=='Acuario']]],
['Deporte',[['Estadios y arenas','estadio',p=>p.t=='estadio'],['Gimnasios','pesa',p=>p.t=='Gimnasio'],['Danza','nota',p=>p.t=='Danza'],['Canchas','balon',p=>p.t=='Cancha deportiva'],['Piscinas','ola',p=>p.t=='Piscina']]],
['Compras',[['Mercados','cesta',p=>p.t=='Mercado'],['Tiendas','tienda',p=>p.t=='Tienda'],['Centros comerciales','bolsa',p=>p.t=='Centro comercial']]],
['Servicios',[['Hoteles','cama',p=>p.t=='Hotel'],['Hospitales','cruz',p=>p.t=='h'],['Bancos','banco',p=>p.t=='Banco'],['Iglesias','iglesia',p=>p.t=='Iglesia'],['Banco central y Bolsa','banco',p=>p.t=='Central'],['Correos','carta',p=>p.t=='Oficina de correos'],['Oficinas','oficina',p=>p.t=='Edificio de oficinas'],['Adopción animal','pata',p=>p.t=='Centro de adopción animal']]],
['Transporte',[['Trenes','tren',p=>p.t=='Estación de tren'],['Autobuses','bus',p=>p.t=='Terminal de autobuses'],['Aeropuertos','avion',p=>p.t=='Aeropuerto'],['Puertos','barco',p=>p.t=='Puerto'],['Gasolineras','gas',p=>p.t=='Gasolinera'],['Estacionamientos','park',p=>p.t=='Estacionamiento']]],
['Educación',[['Institutos','birrete',p=>p.t=='ed'],['Preparación Escolar','birrete',p=>p.t=='ed'&&p.lv==0],['Educación Básica','birrete',p=>p.t=='ed'&&p.lv==1],['Preparatoria','birrete',p=>p.t=='ed'&&p.lv==2],['Superior','birrete',p=>p.t=='ed'&&p.lv==3],['Universal','birrete',p=>p.t=='ed'&&p.lv==4]]],
['Seguridad',[['Comisarías','poli',p=>p.t=='p'],['Bomberos','fuego',p=>p.t=='b']]],
['Gobierno',[['Casa de Gobierno y palacios','palacio',p=>p.t=='Palacio'],['Secord y ministerios','gob',gobf(/^(Secord|Ministerio)/)],['Comité, Corte y tribunales','balanza',p=>p.t=='Tribunal'||gobf(/^(Comité|Corte)/)(p)],['Registro Civil','id',p=>p.t=='Registro Civil'],['Secretarías y sedes','oficina',gobf(/^(Secretaría|Congreso|Presidencia|ONP|ONS|Organización|Instituto Nacional)/)],['Embajadas','mundo',gobf(/^Embajada/)]]],
['Campo',[['Granjas y establos','vaca',p=>/^(Granja|Establo)/.test(p.t)]]],
['Otros',[['Armerías','mira',p=>p.t=='Armería de la SGKR'],['Campos de tiro','mira',p=>p.t=='Campo de tiro'],['Prisiones','candado',p=>p.t=='Prisión'],['Bases militares','estrella',p=>p.t=='Base militar'],['Cementerios','tumba',p=>p.t=='Cementerio'],['Plantas de agua y energía','rayo',p=>p.t.startsWith('Planta')]]]];
const SUB=GRUPOS.flatMap(g=>g[1]);
const BYN=new Map(items.map(i=>[i.n,i]));
const PINS=[];const addP=(t,n,x,y,extra)=>{const it=BYN.get(n);if(it)PINS.push({t,name:n,x,y,it,...extra})};
for(const s of SVC)addP(s.t,s.n,s.x,s.y);for(const e of ED)addP('ed',e.n,e.x,e.y,{lv:e.lv});for(const e of POI)addP(e.t,e.n,e.x,e.y);
for(const p of places){if(sede(p.n))addP('sede',p.n,p.x,p.y);else if(/^Museo|Toonhuis/.test(p.n))addP('Museo',p.n,p.x,p.y,{fixed:1});else if(/^Instituto/.test(p.n))addP('ed',p.n,p.x,p.y,{lv:p.n.includes('Superior')?3:4,fixed:1})}
for(const a of AREAS){if(a.n.startsWith('Parque '))addP('parque',a.n,a.x,a.y);if(['stad','track','arena','pool'].includes(a.t))addP('estadio',a.n,a.x,a.y,{fixed:1})}
const HAS=new Set(PINS.map(p=>p.name));
for(const p of places){if(HAS.has(p.n))continue;const t=/^(Casa de Gobierno|Palacio)/.test(p.n)?'Palacio':/^Aeropuerto/.test(p.n)?'Aeropuerto':/^Puerto/.test(p.n)?'Puerto':/^(Natsionbank|Bolsa)/.test(p.n)?'Central':/^Dans/.test(p.n)?'Danza':/^Parque Estatal/.test(p.n)?'parque':/^(Spardt|Pisokma)/.test(p.n)?'estadio':null;if(t)addP(t,p.n,p.x,p.y)}
console.log('sin icono: '+places.filter(p=>!PINS.some(q=>q.name==p.n)).map(p=>p.n).join(' | '));
PINS.forEach(p=>p.s=SUB.find(s=>s[2](p)));
const IPP={};for(const k_ in IP)IPP[k_]=new Path2D(IP[k_]);
let cat=null,drawn=[];
function drawPins(g,W,H,s){drawn=[];if(!cat&&s<5)return;const x0=cx-W/2/s,y0=cy-H/2/s,used=new Set();
for(const p of PINS){if(!p.s||(cat?!cat[2](p):p.t=='parque'))continue;const X=(p.x-x0)*s,Y=(p.y-y0)*s;if(X<-20||Y<0||X>W+20||Y>H+40)continue;
const key=(X/26|0)+','+(Y/32|0);if(used.has(key))continue;used.add(key);drawn.push({X,Y,x:p.x,y:p.y,it:p.it,ic:p.s[1]})}
g.save();g.setTransform(DPR,0,0,DPR,0,0);g.lineCap=g.lineJoin='round';
for(const d_ of drawn){const{X,Y}=d_,on=sel&&sel.n==d_.it.n;g.beginPath();g.moveTo(X,Y-1);g.lineTo(X-5,Y-8);g.arc(X,Y-15,11,Math.PI*.65,Math.PI*2.35);g.closePath();g.shadowColor='rgba(0,0,0,.28)';g.shadowBlur=4;g.shadowOffsetY=1.5;g.fillStyle=on?'#4d0000':'#8b0000';g.fill();g.shadowColor='transparent';g.strokeStyle='#fff';g.lineWidth=1.3;g.stroke();
g.save();g.translate(X-7.2,Y-22.2);g.scale(.6,.6);g.lineWidth=2.2;g.stroke(IPP[d_.ic]);g.restore()}g.restore()}
IP.metro='M9 3h6a4 4 0 014 4v7a4 4 0 01-4 4H9a4 4 0 01-4-4V7a4 4 0 014-4zM5 11h14M9 15h.01M15 15h.01M8 21l2-3M16 21l-2-3';
const svgI=i=>`<svg class="i" viewBox="0 0 24 24"><path d="${IP[i]}"/></svg>`;
const bar_=document.createElement('div');bar_.id='cats';$('top').after(bar_);
const sheet=document.createElement('div');sheet.id='sheet';sheet.className='gl';sheet.hidden=true;document.body.append(sheet);
const chip=(s,box)=>{const b=document.createElement('button');b.className='chip'+(cat===s?' on':'');b.innerHTML=svgI(s[1])+'<span>'+s[0]+'</span>';b.onclick=()=>{cat=cat===s?null:s;sheet.hidden=true;chips();paint();if(cat&&!drawn.length)flash('No hay '+cat[0].toLowerCase()+' en esta zona')};box.append(b);return b};
function verMetro(v){showMetro=v;const b=$('met');if(b)b.classList.toggle('on',v);chips();paint()}
function chips(){bar_.textContent='';const q=['Restaurantes','Gasolineras','Hospitales','Centros comerciales','Institutos'].map(n=>SUB.find(s=>s[0]==n));if(cat&&!q.includes(cat))q.unshift(cat);const mt=document.createElement('button');mt.className='chip'+(showMetro?' on':'');mt.id='cmet';mt.innerHTML=svgI('metro')+'<span>Metro</span>';mt.onclick=()=>verMetro(!showMetro);bar_.append(mt);q.forEach(s=>chip(s,bar_));
const m=document.createElement('button');m.className='chip';m.id='mas';m.innerHTML=svgI('mas')+'<span>Más</span>';m.onclick=()=>{sheet.hidden=!sheet.hidden;if(!sheet.hidden){sheet.innerHTML='<header><b>Más categorías</b><button aria-label="Cerrar">✕</button></header>';sheet.querySelector('button').onclick=()=>sheet.hidden=true;for(const[g_,l]of GRUPOS){const h=document.createElement('h4');h.textContent=g_;const d_=document.createElement('div');sheet.append(h,d_);l.forEach(s=>chip(s,d_))}}};bar_.append(m)}
chips();
// clima estimado, con la hora de la C.A.
const WI={sol:'<circle cx="12" cy="12" r="4.500" fill="#f2b01e" stroke="#f2b01e"/><path stroke="#f2b01e" d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2"/>',luna:'<path fill="#5b63a8" stroke="#5b63a8" d="M20 14.500A8.500 8.500 0 019.500 4a8.500 8.500 0 1010.500 10.500z"/>',nube:'<path fill="#c9d2de" stroke="#7d8a9c" d="M7 19a4.500 4.500 0 01-.5-9 6 6 0 0111.500 1.500 3.800 3.800 0 01-.5 7.500z"/>',parcial:'<circle cx="9" cy="8" r="3.500" fill="#f2b01e" stroke="#f2b01e"/><path stroke="#f2b01e" d="M9 1.500v1.500M2.500 8H4M4.500 3.500l1 1M13.500 3.500l-1 1"/><path fill="#c9d2de" stroke="#7d8a9c" d="M10 20a3.800 3.800 0 01-.3-7.600 5 5 0 019.500 1.300 3.200 3.200 0 01-.4 6.300z"/>'};
function clima(x,y){const d_=new Date(),h=+new Intl.DateTimeFormat('en-GB',{hour:'2-digit',hourCycle:'h23',timeZone:'America/Chicago'}).format(d_),night=h<7||h>=17,c=(d_.getDate()*7+(h/3|0)*5)%4,
[ic,txt]=c==0?['nube','Nublado']:c==1&&!night?['parcial','Parcial']:night?['luna','Despejado']:['sol','Despejado'];
$('temp').innerHTML=`<svg class="i" viewBox="0 0 24 24">${WI[ic]}</svg><span>${temp(x,y)} °C<small>${txt}</small></span>`;$('temp').setAttribute('aria-label',`${temp(x,y)} grados, ${txt}. Abrir herramientas`)}
$('temp').onclick=()=>$('open').click();
