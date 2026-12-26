const $=i=>document.getElementById(i),svg=$('m'),NS='http://www.w3.org/2000/svg';
function el(t,a,p=svg){const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);p.appendChild(e);return e}
const d=(p,z)=>'M'+p.map(q=>q.join(' ')).join('L')+(z?'Z':'');
const G=(p=svg)=>el('g',{},p),path=(p,s,dd,extra={})=>el('path',{d:dd,style:s,...extra},p);
const items=[];
const cvm=document.createElement('canvas');cvm.style.cssText='position:fixed;inset:0;width:100%;height:100%';document.body.insertBefore(cvm,svg);const main_=cvm.getContext('2d');
const P2=s=>new Path2D(s),poly=(p,z=1)=>{const q=new Path2D();p.forEach((v,i)=>i?q.lineTo(v[0],v[1]):q.moveTo(v[0],v[1]));if(z)q.closePath();return q};
const bbox=p=>{let a=1e9,b=1e9,c=-1e9,e=-1e9;for(const[x,y]of p){a=Math.min(a,x);b=Math.min(b,y);c=Math.max(c,x);e=Math.max(e,y)}return[a,b,c,e]};
const hit=(b,v)=>b[0]<v[2]&&b[2]>v[0]&&b[1]<v[3]&&b[3]>v[1];
let TRAIL;const NAT={west:P2(D.nat.west),terr:poly(D.terr),city:poly(D.city),water:P2(D.nat.water),wood:P2(D.nat.wood),river:P2(D.nat.river),stream:P2(D.nat.stream)};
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
function villas(s,i,j){const x0=i*s.w+.55,y0=j*s.h+.55,w=s.w-1.1,h=s.h-1.1,v=hsh(i,j,3),two=h>w*1.3?[[x0,y0,w,h/2-.1],[x0,y0+h/2+.1,w,h/2-.1]]:w>h*1.3?[[x0,y0,w/2-.1,h],[x0+w/2+.1,y0,w/2-.1,h]]:[[x0,y0,w,h]];
return two.map(([x,y,a,b],n)=>{const f=(v>>(n*3))&1;return{lot:[x,y,a,b],house:[x+a*(f?.12:.4),y+b*.18,a*.46,b*.42],pool:[x+a*(f?.62:.14),y+b*.68,a*.22,b*.18]}})}
const HS=64,RS=4,HM=new Map(),MK=new Map();
function hAdd(o,x0,y0,x1,y1){for(let i=Math.floor(x0/HS);i<=Math.floor(x1/HS);i++)for(let j=Math.floor(y0/HS);j<=Math.floor(y1/HS);j++){const k=i*1e5+j;let l=HM.get(k);if(!l)HM.set(k,l=[]);l.push(o)}}
const hSeg=(p,hw,hr)=>{for(let n=1;n<p.length;n++){const[a,b]=p[n-1],[c,d]=p[n];hAdd({s:[a,b,c,d],hw,hr},Math.min(a,c)-hw,Math.min(b,d)-hw,Math.max(a,c)+hw,Math.max(b,d)+hw)}},hPoly=(v,eu)=>{const b=bbox(v);hAdd({v,b,eu},...b)};
let hReady=false;
function hBuild(){hReady=true;
for(const r of D.roads)hSeg(r.p,r.w/2+.2,r.w/2+.1);for(const[p,w]of D.fr)hSeg(p,w/2+1.2,w/2+.1);
for(const[str,hw]of[[D.nat.stream,.6],[D.nat.river,1.4]])for(const part of str.split('M'))if(part.includes('L'))hSeg(part.split('L').map(q=>q.trim().split(' ').map(Number)),hw,hw);
for(const r of D.nat.water.split('Z'))if(r.length>2)hPoly(r.slice(1).split('L').map(q=>q.split(' ').map(Number)));
for(const a of D.areas)hPoly(a.p);for(const[x,y,r]of D.plazas)hPoly([...Array(12)].map((_,k)=>[x+r*Math.cos(k/2),y+r*Math.sin(k/2)]));
for(const v of D.svc)hPoly(v[4]);for(const v of D.ed)hPoly(v[0]);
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
for(let i=i0;i<=i1;i++)for(let j=j0;j<=j1;j++){if(wooded(s,i,j)){const l=wooded(s,i-1,j)?0:.55,r=wooded(s,i+1,j)?0:.55,t=wooded(s,i,j-1)?0:.55,b_=wooded(s,i,j+1)?0:.55;curved(s,Fo,i*s.w+l,j*s.h+t,s.w-l-r,s.h-t-b_);continue}
if(isPark(s,i,j)){if(!parkOk(s,i,j))continue;curved(s,Pk,i*s.w,j*s.h,s.w,s.h);if(z>=2.5)for(let a=0;a<14;a++){const x=i*s.w+.8+hsh(i,j,a)%997/997*(s.w-1.6),y=j*s.h+.8+hsh(j,i,a+31)%991/991*(s.h-1.6);const[X,Y]=unrot(s,x,y);Tr.moveTo(X+.38,Y);Tr.arc(X,Y,.38,0,7)}continue}
if(inDip(s,i,j)){for(const v of villas(s,i,j)){const q=quad(s,...v.lot);if(!whole(s,q)||!free(q))continue;addQ(Vg,q);if(z>=1.3){addQ(Vh,quad(s,...v.house));addQ(Vp,quad(s,...v.pool))}}continue}
if(z<1.3){const q=quad(s,i*s.w+.55,j*s.h+.55,s.w-1.1,s.h-1.1);if(free(q))addQ(Lo,q);continue}
const k_=cellC(s,i,j);for(const r of k_.b)addQ(B,quad(s,...r));for(const[x,y,w,h]of k_.t){addQ(Sh,quad(s,x+.45,y+.45,w,h));addQ(Tw,quad(s,x,y,w,h))}}
g.fillStyle='#d3cec3';g.fill(Lo);g.fillStyle='#bfe0aa';g.fill(Pk);g.strokeStyle='#8fc4e4';g.lineWidth=Math.max(.5,.7/z);g.stroke(NAT.stream);g.fillStyle='#d5e7c6';g.fill(Vg);g.fillStyle='#c8b89c';g.fill(Vh);g.fillStyle='#9fd0ee';g.fill(Vp);g.fillStyle='#98c286';g.fill(Tr);
g.fillStyle=BC[s.k]||'#c6bfb3';g.fill(B);if(z>=4){g.strokeStyle='#bab3a8';g.lineWidth=.8/z;g.stroke(B)}
g.fillStyle='rgba(80,72,60,.28)';g.fill(Sh);g.fillStyle='#aca598';g.fill(Tw);
g.strokeStyle='#fff';g.lineWidth=Math.max(.55,.8/z);g.beginPath();for(let i=i0;i<=i1+1;i++)for(let j=j0*3;j<=(j1+1)*3;j++){const p=unrot(s,i*s.w,j*s.h/3);j==j0*3?g.moveTo(...p):g.lineTo(...p)}for(let j=j0;j<=j1+1;j++)for(let i=i0*3;i<=(i1+1)*3;i++){const p=unrot(s,i*s.w/3,j*s.h);i==i0*3?g.moveTo(...p):g.lineTo(...p)}g.stroke();g.fillStyle='#b4d39b';g.fill(Fo);if(z>=.9){const pt=g.createPattern(TREES,'repeat');pt.setTransform(new DOMMatrix().scale(1/14));g.fillStyle=pt;g.fill(Fo)}g.restore()}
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
function areaDraw(g,a,z){if(a.bl){a.bl.forEach((q,n)=>{const b=poly(q);g.fillStyle=AF[a.t];g.fill(b);if(z<.9)return;
const c=a.t=='uni'?(()=>{const R=(u,v,w,h)=>rc(q,u,v,u+w,v+h),v=(n*7+3)%3;return{b:[],gold:v==0?[R(.08,.1,.84,.24),R(.08,.62,.36,.28),R(.56,.62,.36,.28)]:v==1?[R(.1,.1,.3,.8),R(.6,.1,.3,.8)]:[R(.1,.12,.8,.2),R(.1,.12,.22,.62),R(.68,.12,.22,.62)],grass:[R(.04,.04,.92,.92)],lanes:[],lots:[],blue:[],green:[]}})():content(a.cb[n]||(a.cb[n]={t:a.t,q,i:a.i*5+n}));
g.save();g.clip(b);many(g,c.grass,'#cfe6c0');many(g,c.lots,'#d8d5cf');many(g,c.b,'#d6d1c8');many(g,c.gold,'#d9bd8a');many(g,c.blue,'#a5d3ee');many(g,c.green,'#98c286');g.strokeStyle='#fff';g.lineWidth=Math.max(.3,.8/z);c.lanes.forEach(l=>g.stroke(poly(l,0)));g.restore()});return}g.fillStyle=AF[a.t]||'#e8dfcb';g.fill(a.path);if(z<.9)return;const k_=content(a);g.save();g.clip(a.path);
many(g,k_.grass,'#cfe6c0');many(g,k_.lots,'#d8d5cf');many(g,k_.b,'#d6d1c8');many(g,k_.gold,'#d9bd8a');many(g,k_.blue,'#a5d3ee');many(g,k_.green,'#98c286');
g.strokeStyle='#fff';g.lineWidth=Math.max(.3,.8/z);k_.lanes.forEach(l=>g.stroke(poly(l,0)));
if(a.t=='air'){const[x0,y0,x1,y1]=a.b,w=x1-x0,h=y1-y0;for(const[f,m]of[[.18,0],[.82,0]]){g.strokeStyle='#8d8b95';g.lineWidth=h*.075;g.setLineDash([]);g.beginPath();g.moveTo(x0+w*.06,y0+h*f);g.lineTo(x1-w*.06,y0+h*f);g.stroke();g.strokeStyle='#fff';g.lineWidth=h*.008;g.setLineDash([2,2]);g.stroke();g.setLineDash([])}}g.restore()}
// ---- dibujo de una tesela
let showMetro=true;
const sm=p=>{const q=new Path2D();q.moveTo(...p[0]);for(let i=0;i<p.length-1;i++){const a=p[i-1]||p[i],b=p[i],c=p[i+1],d=p[i+2]||c,l=Math.hypot(c[0]-b[0],c[1]-b[1]),t=(u,v)=>{const x=(v[0]-u[0])/6,y=(v[1]-u[1])/6,m=Math.hypot(x,y),f=m>l/3?l/3/m:1;return[x*f,y*f]},m=t(a,c),n=t(b,d);q.bezierCurveTo(b[0]+m[0],b[1]+m[1],c[0]-n[0],c[1]-n[1],c[0],c[1])}return q};
const METRO=D.metro.l.map((l,j)=>({c:D.metro.c[j],path:sm(l.map(n=>D.metro.s[n])),b:bbox(l.map(n=>D.metro.s[n]))}));
const STS=Object.entries(D.metro.s).map(([n,p])=>({n:n.split('|')[0],k:n,x:p[0],y:p[1]}));
const MAG=poly(D.maglev,0);
const PREC=D.places.filter(p=>p.n.startsWith('Palacio'));
const SV={h:['H','#c62f3d','Hospital'],p:['C','#2456a8','Comisaría'],b:['B','#d9660f','Bomberos'],e:['I','#6a4a9c','Instituto']};
const SVC=D.svc.map(([t,n,x,y,q])=>({t,n,x,y,q}));
const ED=D.ed.flatMap(([q,l])=>l.map(([lv,n],k)=>{const m=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t],P=(u,v)=>m(m(q[0],q[1],u),m(q[3],q[2],u),v),u=k%2*.5,v=(k>>1)*.5,c=P(u+.25,v+.25);return{lv,n,x:c[0],y:c[1],q:[P(u+.03,v+.03),P(u+.47,v+.03),P(u+.47,v+.47),P(u+.03,v+.47)],blk:q}}));
const EDL=['PE','EB','EP','ES','EU'];
function edDraw(g,view,z){if(z<1.6)return;const px=v=>v/z;g.textAlign='center';g.textBaseline='middle';for(const e of ED){if(e.x<view[0]-20||e.x>view[2]+20||e.y<view[1]-20||e.y>view[3]+20)continue;const p=poly(e.q);g.fillStyle='#d9cfe8';g.fill(p);g.strokeStyle='#6a4a9c';g.lineWidth=px(.8);g.stroke(p);if(z>=4){g.fillStyle='#4b2f7a';g.font=`700 ${px(8)}px system-ui`;g.fillText(EDL[e.lv],e.x,e.y)}}g.textBaseline='alphabetic'}
function svcDraw(g,view,z){if(z<.8)return;const px=v=>v/z;g.textAlign='center';g.textBaseline='middle';for(const s of SVC){if(s.x<view[0]-60/z||s.x>view[2]+60/z||s.y<view[1]-30/z||s.y>view[3]+30/z)continue;const[l,col]=SV[s.t];
if(z>=1.6){g.fillStyle='#f4efe8';const p=poly(s.q);g.fill(p);g.strokeStyle=col;g.lineWidth=px(1.4);g.stroke(p)}
const r=px(z<1.6?2.6:6.5);g.beginPath();g.arc(s.x,s.y,r,0,7);g.fillStyle=col;g.fill();if(z>=1.6){g.strokeStyle='#fff';g.lineWidth=px(1.2);g.stroke();g.fillStyle='#fff';g.font=`800 ${px(8.5)}px system-ui`;g.fillText(l,s.x,s.y+px(.5))}
if(z>=3.2){g.font=`600 ${px(9.5)}px system-ui`;g.lineWidth=px(3);g.strokeStyle='#fff';g.strokeText(s.n,s.x,s.y+px(14));g.fillStyle=col;g.fillText(s.n,s.x,s.y+px(14))}}g.textBaseline='alphabetic'}
const TREES=(()=>{const c=document.createElement('canvas'),S=112;c.width=c.height=S;const x=c.getContext('2d');let n=11;const r=()=>(n=(n*16807)%2147483647)/2147483647;
for(let i=0;i<8;i++)for(let j=0;j<8;j++){const px=(i+.2+r()*.6)*14,py=(j+.2+r()*.6)*14,R=4.5+r()*3;for(const dx of[-S,0,S])for(const dy of[-S,0,S]){x.beginPath();x.arc(px+dx+1.5,py+dy+2,R,0,7);x.fillStyle='rgba(60,95,45,.35)';x.fill();x.beginPath();x.arc(px+dx,py+dy,R,0,7);x.fillStyle=['#8fbd76','#83b36b','#9cc783'][(i+j*2)%3];x.fill()}}return c})();
const WAT=D.nat.water.split('Z').filter(r=>r.length>2).map(r=>r.slice(1).split('L').map(q=>q.split(' ').map(Number))),EO=new Map(),euOk=e=>{let v=EO.get(e.i);if(v===undefined){v=!inWood((e.b[0]+e.b[2])/2,(e.b[1]+e.b[3])/2)&&!WAT.some(r=>r.some(([x,y])=>x>e.b[0]&&x<e.b[2]&&y>e.b[1]&&y<e.b[3]&&inPoly(x,y,e.o)));EO.set(e.i,v)}return v};
function tileDraw(g,view,z){const px=v=>v/z;g.fillStyle='#e2e0d9';g.fillRect(view[0],view[1],view[2]-view[0],view[3]-view[1]);
g.lineJoin=g.lineCap='round';g.fillStyle='#e2e0d9';g.fill(NAT.west);g.fillStyle='#efeee9';g.fill(NAT.terr);g.fillStyle='#f3f2ee';g.fill(NAT.city);
g.fillStyle='#b4d39b';g.fill(NAT.wood,'evenodd');
if(z>=.55){const pt=g.createPattern(TREES,'repeat');pt.setTransform(new DOMMatrix().scale(1/14));g.fillStyle=pt;g.fill(NAT.wood,'evenodd')}
if(z>=.12){g.strokeStyle='#8fc4e4';g.lineWidth=Math.max(.5,px(.7));g.stroke(NAT.stream)}
for(const s of SEC)if(hit(s.b,view))sector(g,s,view,z);
{g.fillStyle='#b4d39b';g.fill(NAT.wood,'evenodd'); if(z>=.55){const pt=g.createPattern(TREES,'repeat');pt.setTransform(new DOMMatrix().scale(1/14));g.fillStyle=pt;g.fill(NAT.wood,'evenodd')}
if(z>=1.5&&D.nat.trail){TRAIL=TRAIL||P2(D.nat.trail);g.strokeStyle='#f1ece0';g.lineWidth=Math.max(.3,1.6/z);g.setLineDash([6/z,3/z]);g.stroke(TRAIL);g.setLineDash([])}
g.strokeStyle='#8fc4e4';g.lineWidth=Math.max(.5,px(.7));if(z>=.12)g.stroke(NAT.stream)}
if(EU.length){for(const e of EU)if(hit(e.b,view)&&euOk(e)){g.fillStyle='#e4e0d9';g.fill(e.op);if(z>=.9){g.fillStyle='#d0c7b9';g.fill(e.ring,'evenodd');if(z>=4){g.strokeStyle='#b4ab9c';g.lineWidth=.8/z;g.stroke(e.ring)}}}}
if(z>=2){const F=new Path2D();for(const[p,w]of D.fr){for(let i=1;i<p.length;i++){const[a,b]=p[i-1],[c,e]=p[i],l=Math.hypot(c-a,e-b);if(!l||Math.max(a,c)<view[0]-3||Math.min(a,c)>view[2]+3||Math.max(b,e)<view[1]-3||Math.min(b,e)>view[3]+3)continue;const ux=(c-a)/l,uy=(e-b)/l,o=w/2+.3;
for(let t=.2;t+1<l;t+=1.25)for(const sd of[-1,1]){const P=(du,dv)=>[a+ux*(t+du)-uy*sd*(o+dv),b+uy*(t+du)+ux*sd*(o+dv)];const fq=[P(0,0),P(1.05,0),P(1.05,.85),P(0,.85)];if(inWood(...P(.5,.4))||inPoly(...P(.5,.4),D.dip)||!free(fq,true))continue;F.moveTo(...P(0,0));F.lineTo(...P(1.05,0));F.lineTo(...P(1.05,.85));F.lineTo(...P(0,.85));F.closePath()}}}g.fillStyle='#c1b6a5';g.fill(F)}
if(relief.complete){g.save();g.globalCompositeOperation='multiply';const[x,y,w,h]=D.nat.box;g.globalAlpha=z<1?1:.45;g.drawImage(relief,x,y,w,h);g.restore()}

g.strokeStyle='#a5d3ee';g.lineWidth=Math.max(1.6,px(1.5));g.stroke(NAT.river);g.fillStyle='#a5d3ee';g.fill(NAT.water,'evenodd');
for(const a of AREAS)if(hit(a.b,view))areaDraw(g,a,z);
g.strokeStyle='#77737f';g.lineWidth=Math.max(1.6,px(1.5));g.stroke(poly(D.quay,0));D.piers.forEach(p=>g.stroke(poly(p,0)));
const vis=ROADS.filter(r=>hit([r.b[0]-3,r.b[1]-3,r.b[2]+3,r.b[3]+3],view));
const line=(r,col,w)=>{g.strokeStyle=col;g.lineWidth=w;g.stroke(r.path)};
for(const r of vis)if(r.c==4&&z>=.15){line(r,'#8f8e96',px(2.4));line(r,'#fff',px(1.2))}
for(const r of vis)if(r.c==3&&z>=1)line(r,'#fff',Math.max(r.w,px(1)));
for(const r of vis)if((r.c==1&&z>=.2)||(r.c==2&&z>=.45))line(r,'#c4c2c9',Math.max(r.w,px(r.c==1?2:1.2))+px(1.4));
for(const r of vis)if((r.c==1&&z>=.2)||(r.c==2&&z>=.45))line(r,'#fff',Math.max(r.w,px(r.c==1?2:1.2)));
if(z>=3){const T_=new Path2D();for(const r of vis)if(r.c==1||r.c==2){const p=r.p;let c=0;for(let i=1;i<p.length;i++){const[a,b]=p[i-1],[x,y]=p[i],l=Math.hypot(x-a,y-b);if(!l)continue;for(;c<l;c+=1.1){const ux=(x-a)/l,uy=(y-b)/l;for(const sd of[-1,1]){const tx=a+ux*c-uy*sd*r.w*.36,ty=b+uy*c+ux*sd*r.w*.36;if(tx<view[0]||tx>view[2]||ty<view[1]||ty>view[3])continue;T_.moveTo(tx+.17,ty);T_.arc(tx,ty,.17,0,7)}}c-=l}}g.fillStyle='#98c286';g.fill(T_)}
for(const[x,y,r]of D.plazas){if(z<.45)break;g.beginPath();g.arc(x,y,r,0,7);g.fillStyle='#fff';g.fill();g.beginPath();g.arc(x,y,r*.72,0,7);g.fillStyle='#eeeadd';g.fill();g.beginPath();g.arc(x,y,r*.46,0,7);g.fillStyle='#c6e3b4';g.fill();g.beginPath();g.arc(x,y,r*.15,0,7);g.fillStyle='#a5d3ee';g.fill()}
for(const r of vis)if(r.c==0){const w=px(Math.min(6,Math.max(1.6,z*1.6)));line(r,'#fff',w+px(2));line(r,'#1f1835',w)}
edDraw(g,view,z);svcDraw(g,view,z);
if(z>=.3){g.setLineDash([px(7),px(5)]);g.strokeStyle='#514a68';g.lineWidth=px(2);g.stroke(MAG);g.setLineDash([])}
if(showMetro&&z>=.45){g.globalAlpha=z>=3?.75:.9;for(const m of METRO){g.strokeStyle=m.c;g.lineWidth=px(z<.8?1.1:z<2?1.8:2.6);g.stroke(m.path)}g.globalAlpha=1;
if(z>=.9)for(const s of STS){if(s.x<view[0]-40/z||s.x>view[2]+40/z||s.y<view[1]-20/z||s.y>view[3]+20/z)continue;g.beginPath();g.arc(s.x,s.y,px(z<2?2:3.6),0,7);g.fillStyle='#fff';g.fill();g.strokeStyle='#1d1d1b';g.lineWidth=px(1.3);g.stroke()
if(z>=2.8){g.font=`600 ${px(9.5)}px system-ui`;g.textAlign='center';g.lineWidth=px(3);g.strokeStyle='#fff';g.strokeText(s.n,s.x,s.y-px(7));g.fillStyle='#35333c';g.fillText(s.n,s.x,s.y-px(7))}}}
g.lineWidth=px(1);g.strokeStyle='#aaa6b4';g.setLineDash([px(3),px(5)]);D.zones.forEach(q=>g.stroke(poly(q.p)));g.strokeStyle='#6d6485';g.setLineDash([px(6),px(5)]);D.regl.forEach(q=>g.stroke(poly(q,0)));
g.strokeStyle='#4a4458';g.lineWidth=px(2);g.setLineDash([px(12),px(6)]);g.stroke(NAT.terr);g.lineWidth=px(1.6);g.stroke(NAT.city);g.setLineDash([]);
if(z>=1.6){g.textAlign='center';g.font=`600 ${px(10)}px system-ui`;for(const r of vis){if(r.c==4||(r.c>1&&z<4))continue;const p=r.p,i=p.length>>1;if(i<1)continue;const[a,b]=p[i-1],[c,e]=p[i];if(PREC.some(q=>Math.abs((a+c)/2-q.x)<22&&Math.abs((b+e)/2-q.y)<22))continue;let an=Math.atan2(e-b,c-a);if(an>Math.PI/2)an-=Math.PI;if(an<-Math.PI/2)an+=Math.PI;g.save();g.translate((a+c)/2,(b+e)/2);g.rotate(an);g.lineWidth=px(3);g.strokeStyle='#fff';g.strokeText(r.n,0,px(3.5));g.fillStyle='#55535c';g.fillText(r.n,0,px(3.5));g.restore()}}}
// ---- teselas en memoria
const TS=384,cache=new Map(),DPR=Math.min(2,devicePixelRatio||1);let queue=[],busy=0;
function render(t){const c=document.createElement('canvas');c.width=c.height=TS*DPR;const g=c.getContext('2d'),z=2**t.l,W=TS/z,f=z*DPR;g.setTransform(f,0,0,f,-t.i*W*f,-t.j*W*f);tileDraw(g,[t.i*W,t.j*W,(t.i+1)*W,(t.j+1)*W],z);return c}
function work(){busy=0;const t=queue.shift();if(!t)return;cache.set(t.key,{c:render(t),l:t.l,i:t.i,j:t.j});while(cache.size>48)cache.delete(cache.keys().next().value);composite();if(queue.length&&!busy){busy=1;setTimeout(work,0)}}
function composite(){const W=svg.clientWidth,H=svg.clientHeight,s=base*k;if(cvm.width!=Math.round(W*DPR)||cvm.height!=Math.round(H*DPR)){cvm.width=Math.round(W*DPR);cvm.height=Math.round(H*DPR)}
const g=main_;g.setTransform(1,0,0,1,0,0);g.fillStyle='#e2e0d9';g.fillRect(0,0,cvm.width,cvm.height);
const l=Math.round(Math.log2(s)*2)/2,x0=cx-W/2/s,y0=cy-H/2/s,x1=cx+W/2/s,y1=cy+H/2/s;
const put=t=>{const w=TS/2**t.l,X=(t.i*w-x0)*s*DPR,Y=(t.j*w-y0)*s*DPR,S_=w*s*DPR;if(X<cvm.width&&Y<cvm.height&&X+S_>0&&Y+S_>0)g.drawImage(t.c,X,Y,S_+.6,S_+.6)};
const w=TS/2**l,need=[];for(let i=Math.floor(x0/w);i<=Math.floor(x1/w);i++)for(let j=Math.floor(y0/w);j<=Math.floor(y1/w);j++){const key=`${l},${i},${j},${+showMetro}`;if(!cache.has(key))need.push({key,l,i,j})}
if(need.length)[...cache.entries()].filter(([key,t])=>t.l!=l&&key.endsWith(','+ +showMetro)).map(e=>e[1]).sort((a,b)=>Math.abs(b.l-l)-Math.abs(a.l-l)).forEach(put);
for(let i=Math.floor(x0/w);i<=Math.floor(x1/w);i++)for(let j=Math.floor(y0/w);j<=Math.floor(y1/w);j++){const key=`${l},${i},${j},${+showMetro}`,t=cache.get(key);if(t){cache.delete(key);cache.set(key,t);put(t)}}
queue=need;if(queue.length&&!busy){busy=1;setTimeout(work,0)}}
relief.onload=()=>{cache.clear();draw()};
const inP=(x,y,q)=>{let c=false;for(let i=0,j=q.length-1;i<q.length;j=i++){const[a,b]=q[i],[e,f]=q[j];if((b>y)!=(f>y)&&x<(e-a)*(y-b)/(f-b)+a)c=!c}return c};
const zoneAt=(x,y)=>inP(x,y,D.city)?D.zones.find(z=>inP(x,y,z.p))||D.zones[0]:undefined;
const where=(x,y)=>{const z=zoneAt(x,y);if(z)return`Subd. ${z.n} · C.A. de Or`;if(!inP(x,y,D.terr))return'Fuera del Distrito de Orma';const g=D.regs.find(r=>inP(x,y,r.p));return(g?g.n+' · ':'')+'Distrito de Orma'};
// ---- lugares
const IC={15:'✈',3:'✈',16:'⚓',7:'U'};
const places=D.places.map(p=>({type:'Lugar',n:p.n,x:p.x,y:p.y,i:IC[p.k]||'●',area:AREAS.find(a=>a.n==p.n)}));
const areas=AREAS.filter(a=>!places.some(p=>p.n==a.n)).map(a=>({type:a.n.startsWith('Parque')?'Parque':'Lugar',n:a.n,x:a.x,y:a.y,area:a}));
items.push(...places,...areas);
const TN={city:'Ciudad',reg:'Cabecera de región',pob:'Poblado'};
D.towns.forEach(t=>items.unshift({type:TN[t.t],n:t.n,x:t.x,y:t.y}));
D.sites.forEach(s=>items.push({type:'Sitio',n:s[2],x:s[0],y:s[1]}));
SVC.forEach(s=>items.push({type:SV[s.t][2],n:s.n,x:s.x,y:s.y,q:s.q}));
ED.forEach(e=>items.push({type:'Instituto',n:e.n,x:e.x,y:e.y,q:e.q}));
STS.forEach(s=>items.push({type:'Estación'+(s.k.endsWith('|O')?' · Metro de Orma':' · Tren de la C.A.'),n:'Estación '+s.n,x:s.x,y:s.y}));
const TY_={0:'Autopista',1:'Avenida',2:'Bulevar',3:'Calle',4:'Carretera'};
ROADS.forEach(r=>items.push({type:TY_[r.c],n:r.n,p:r.p}));
const mid=p=>p[p.length>>1];
function nearest(x,y,list){let best,bd=1e9;for(const s of list)for(let i=1;i<s.p.length;i++){const[a,b]=s.p[i-1],[c,e]=s.p[i],dx=c-a,dy=e-b,t=Math.max(0,Math.min(1,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy||1))),q=Math.hypot(x-a-t*dx,y-b-t*dy);if(q<bd){bd=q;best=s}}return[best,bd]}
const streets=items.filter(i=>['Calle','Avenida','Bulevar','Carretera'].includes(i.type)),ways=items.filter(i=>i.type=='Autopista');
const stOf=(x,y)=>nearest(x,y,streets)[0].n;
const selG=G();const bsel=path(selG,'fill:var(--sel);stroke:#4d0000;stroke-width:1;pointer-events:none','');
const hl=path(svg,'stroke:var(--sel);stroke-width:8',''),ml=path(svg,'stroke:var(--sel);stroke-width:3;stroke-dasharray:7 7','');
// ---- marcas de sitios y rotulos
const labels=[];
function lab(x,y,t,px,min,w=600,col='#444'){const e=el('text',{x,y,fill:col,'font-weight':w});e.textContent=t;const l={e,px,min};labels.push(l);return l}
const townDots=D.towns.map(t=>{const c=el('circle',{cx:t.x,cy:t.y,fill:'#fff',stroke:'#4a4458','stroke-width':2,'vector-effect':'non-scaling-stroke'});const big=t.t=='city',l=lab(t.x,t.y,big?t.n.toUpperCase():t.n,big?14:12,big?0:t.t=='reg'?.2:.4,big?800:700,'#1d1d1b');l.pr=big?6:t.t=='reg'?4:2;l.dy=big?18:15;l.max=3;return{c,t}});
const siteM=D.sites.map(s=>{const g=el('g',{});el('path',{d:'M0 -6l6 6l-6 6l-6 -6z',style:'fill:#9a5b2e;stroke:#fff;stroke-width:1.5'},g);const l=lab(s[0],s[1],s[2],11,.45,700,'#7a431c');l.dy=16;l.pr=1.5;return{g,s}});
lab(D.dip.reduce((a,p)=>a+p[0],0)/D.dip.length,D.dip.reduce((a,p)=>a+p[1],0)/D.dip.length-14,'ZONA DIPLOMÁTICA',12,1,700,'#7a6a3a').pr=4;
D.nl.forEach(([x,y,n,m,t])=>lab(x,y,n,12,m,600,'#2a6d96').pr=3);
[['Región de Kravi',-4,48],['Región de Ormavostokan',66,17],['Región de Tlomebris',66,-22],['Región de Sälbell',38,-62],['Ciudad de Orma',18,22],['Ciudad de Gormeros',29,8],['Ciudad de Seneca',24,-30]].forEach(([n,a,b])=>{const lonK=Math.cos(38.6249516*Math.PI/180),x=(1100+a*40),y=(960-b*40);const l=lab(x,y,n.toUpperCase(),11,.18,700,'#6d6485');l.max=1;l.pr=2.5});
D.zones.forEach(z=>{const l=lab(z.l[0],z.l[1],z.n.toUpperCase(),12,.6,700,'#8a8696');l.pr=3;l.max=6});
lab(345,975,'C.A. DE OR',13,0,800,'#4a4458').pr=5;labels[labels.length-1].max=.6;
lab(-300,1900,'MIRAVIA',13,0,600,'#77756e').pr=1;
AREAS.forEach(a=>{if(a.n.startsWith('Parque empresarial')||a.n.startsWith('Parque industrial'))return void lab(a.x,a.y,a.n,11,2,700,'#4f4a63');if(a.n.startsWith('Parque'))lab(a.x,a.y,a.n,11,3,600,'#3f6b33')});
D.plazas.forEach(p=>{if(p[3])lab(p[0],p[1]-p[2]-2,p[3],11,3,700,'#3b3846')});
const pins=places.map(p=>{const a=el('g',{});p.dot=el('circle',{r:9,fill:'#5b5766',stroke:'#fff','stroke-width':2},a);el('text',{y:4,fill:'#fff',style:'stroke:none;font-size:10px;font-weight:700'},a).textContent=p.i;a.p=p;const pal=p.n.startsWith('Palacio'),big=p.area&&p.i!='●';if(!pal){const l=lab(p.x,p.y,p.n,12,big?1.5:2.8,700,'#3b3846');l.dy=23;l.pr=big?2.5:1}a.min=pal?99:p.n.startsWith('Embajada')?5:big?1.3:2.2;return a});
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
const used=[];[...labels].sort((a,b)=>(b.pr||0)-(a.pr||0)).forEach(l=>{let on=k>=l.min&&k<(l.max||99);if(on){const x=(+l.e.getAttribute('x')-cx)*s,y=(+l.e.getAttribute('y')-cy)*s+(l.dy||0),w=l.e.textContent.length*l.px*.32+4,h=l.px*.65,r=[x-w,y-h,x+w,y+h*.6];on=Math.abs(x)<W&&Math.abs(y)<H&&!used.some(u=>r[0]<u[2]&&r[2]>u[0]&&r[1]<u[3]&&r[3]>u[1]);if(on)used.push(r)}l.e.style.display=on?'':'none';if(on){l.e.style.fontSize=l.px/s+'px';l.e.setAttribute('transform',`translate(0 ${(l.dy||0)/s})`)}});
pins.forEach(a=>{a.style.display=k>=a.min?'':'none';a.setAttribute('transform',`translate(${a.p.x} ${a.p.y}) scale(${1/s})`)});
townDots.forEach(({c,t})=>{c.style.display=k<2?'':'none';c.setAttribute('r',(t.t=='city'?6:t.t=='reg'?4.5:3)/s)});
siteM.forEach(({g,s:q})=>{g.style.display=k>=.3?'':'none';g.setAttribute('transform',`translate(${q[0]} ${q[1]}) scale(${1/s})`)});
palT.forEach(({e,p})=>{e.style.display=k>=15?'':'none';e.setAttribute('transform',`translate(${p.x} ${p.y}) scale(${1/s})`)});
meG.setAttribute('transform',`translate(${me.x} ${me.y}) scale(${1/s})`);
if(sel&&sel.type=='Punto')dotSel.setAttribute('r',7/s);
drawStops(s);
const m=[100,200,500,1000,2000,5000,10000,20000,50000].find(v=>v/M*s>50)||50000,sc=$('sc');sc.style.width=m/M*s+'px';sc.textContent=fmt(m)}
function panel(){const o=sel||me,x=o.x,y=o.y;const top=$('top');top.textContent='';
const add=(tag,t)=>{const e=document.createElement(tag);e.textContent=t;top.append(e)};
const street=sel&&(['Calle','Avenida','Bulevar','Carretera','Autopista'].includes(sel.type))?sel.n:stOf(x,y);
add('b',sel?(sel.n||'Punto del mapa'):'Tu ubicación');add('div',sel&&sel.n==street?sel.type:street);add('div',where(x,y));add('small',coord(x,y));
$('temp').innerHTML=`${temp(x,y)} °C<small>${sel?'del sitio':'aquí'}</small>`;$('sh').hidden=!sel;dial()}
function dial(){if($('dial').hidden)return;let a=0,t='Norte arriba';if(sel){a=(Math.atan2(sel.x-me.x,me.y-sel.y)*180/Math.PI+360)%360;t=`${Math.round(a)}° · ${['N','NE','E','SE','S','SO','O','NO'][Math.round(a/45)%8]} · ${fmt(Math.hypot(sel.x-me.x,sel.y-me.y)*M)}`}
$('dial').innerHTML=`<svg width="74" height="74" viewBox="-37 -37 74 74"><circle r="34" fill="#fff8" stroke="#1f1835" stroke-width="2"/><text y="-21" text-anchor="middle" font-size="12" font-weight="700">N</text><path transform="rotate(${a})" d="M0-18L7 12L0 7L-7 12Z" fill="#8b0000"/></svg><br>${t}`}
function select(it){closeRoute();places.forEach(p=>p.dot.setAttribute('fill','#5b5766'));hl.setAttribute('d','');bsel.setAttribute('d','');dotSel.setAttribute('r',0);sel=it;
if(it){if(it.area)hl.setAttribute('d',d(it.area.p,1));
if(it.q)bsel.setAttribute('d',d(it.q,1));else if(it.dot)it.dot.setAttribute('fill','var(--sel)');else if(it.area){}else if(it.p)hl.setAttribute('d',d(it.p));else{dotSel.setAttribute('cx',it.x);dotSel.setAttribute('cy',it.y)}}
paint();panel()}
function flash(t){const m=$('msg');m.textContent=t;m.hidden=false;clearTimeout(flash.t);flash.t=setTimeout(()=>m.hidden=true,3000)}
function fit(){base=Math.min(svg.clientWidth/1700,svg.clientHeight/1650);paint()}
const world=(px,py)=>{const s=base*k;return[cx+(px-svg.clientWidth/2)/s,cy+(py-svg.clientHeight/2)/s]};
function zoom(f,px=svg.clientWidth/2,py=svg.clientHeight/2){const a=world(px,py);k=Math.min(30,Math.max(.12,k*f));const b=world(px,py);cx+=a[0]-b[0];cy+=a[1]-b[1];draw()}
function buildingAt(x,y){const z=zoneAt(x,y),t=z?null:D.towns.find(t=>Math.hypot(t.x-x,t.y-y)<t.r*1.3),mk=(q,id)=>({type:'Edificio',n:z?`Edificio ${z.code}-${id}`:`Edificio ${id}${t?', '+t.n:''}`,x,y,q});
for(const e of EU)if(hit(e.b,[x,y,x,y])&&inP(x,y,e.o))return mk(e.o,`C${e.i+1}`);
for(const s of SEC){if(!hit(s.b,[x,y,x,y])||!main_.isPointInPath(s.path,x*1,y*1,'evenodd'))continue;const[u,v]=rot(s,x,y),i=Math.floor(u/s.w),j=Math.floor(v/s.h);if(wooded(s,i,j)||isPark(s,i,j))return;if(inDip(s,i,j)){const v=villas(s,i,j).find(({lot:[a,b,w,h]})=>u>=a&&u<=a+w&&v>=b&&v<=b+h);if(!v)return;const[a,b,w,h]=v.house;return mk([unrot(s,a,b),unrot(s,a+w,b),unrot(s,a+w,b+h),unrot(s,a,b+h)],`R${s.i}-${Math.abs(i)}${Math.abs(j)}`)}const c_=cellC(s,i,j),all=[...c_.t,...c_.b],n=all.findIndex(([a,b,w,h])=>u>=a&&u<=a+w&&v>=b&&v<=b+h);if(n<0)return;const[a,b,w,h]=all[n];return mk([unrot(s,a,b),unrot(s,a+w,b),unrot(s,a+w,b+h),unrot(s,a,b+h)],`${s.i}-${Math.abs(i)}${Math.abs(j)}-${n+1}`)}}
function tap(px,py){const[x,y]=world(px,py),s=base*k;$('res').hidden=true;
if(picking){picking=false;me.x=x;me.y=y;me.name=stOf(x,y);paint();openRoute();return}
if(measure){if(pts.length==2)pts=[];pts.push([x,y]);ml.setAttribute('d',d(pts.length>1?pts:[pts[0],pts[0]]));flash(pts.length<2?'Toca el segundo punto':'Distancia: '+fmt(Math.hypot(pts[1][0]-pts[0][0],pts[1][1]-pts[0][1])*M));return}
let it=places.find(p=>k>=1.3&&Math.hypot(p.x-x,p.y-y)*s<24);
if(!it&&showMetro&&k>=2.5){const q=STS.find(q=>Math.hypot(q.x-x,q.y-y)*s<14);if(q)it=items.find(i=>i.n=='Estación '+q.n&&i.x==q.x)}
if(!it){const t=k<2&&D.towns.find(t=>Math.hypot(t.x-x,t.y-y)*s<22);if(t)it=items.find(i=>i.n==t.n)}
if(!it){const q=D.sites.find(q=>Math.hypot(q[0]-x,q[1]-y)*s<18);if(q)it=items.find(i=>i.type=='Sitio'&&i.n==q[2])}
if(!it&&k>=3.5){const q=SVC.find(q=>Math.hypot(q.x-x,q.y-y)*s<14||inPoly(x,y,q.q));if(q)it=items.find(i=>i.n==q.n)}
if(!it&&k>=4){const e=ED.find(e=>inPoly(x,y,e.q));if(e)it=items.find(i=>i.n==e.n)}
if(!it&&k>=4){const a=AREAS.find(a=>inP(x,y,a.p)&&a.t!='air');if(a)it=items.find(i=>i.area==a);else it=buildingAt(x,y)}
if(!it){const[w,q]=nearest(x,y,ways);if(q*s<10)it=w}
if(!it&&k>=1.3){const[w,q]=nearest(x,y,streets);if(q*s<10)it=w}
if(!it){const a=AREAS.find(a=>inP(x,y,a.p));if(a)it=items.find(i=>i.area==a)}
if(!it)it={type:'Punto',x,y};else if(!it.q)it={...it,x,y};
select(it)}
