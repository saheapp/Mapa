const $=i=>document.getElementById(i),svg=$('m'),NS='http://www.w3.org/2000/svg';
function el(t,a,p=svg){const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);p.appendChild(e);return e}
const d=(p,z)=>'M'+p.map(q=>q.join(' ')).join('L')+(z?'Z':'');
const G=(p=svg)=>el('g',{},p),path=(p,s,dd,extra={})=>el('path',{d:dd,style:s,...extra},p);
const items=[];
// ---- fondo y naturaleza
path(svg,'fill:#e2e0d9',D.nat.west);
const [bx,by,bw,bh]=D.nat.box;
path(svg,'fill:#efeee9',d(D.terr,1));
path(svg,'fill:#f3f2ee',d(D.city,1));
const under=G();under.style.pointerEvents='none';
path(under,'fill:#bcdaa8;opacity:.65',D.nat.wood,{'fill-rule':'evenodd'});
el('image',{href:'data:image/jpeg;base64,'+D.nat.relief,x:bx,y:by,width:bw,height:bh,preserveAspectRatio:'none',style:'mix-blend-mode:multiply'},under);
// ---- areas
const AF={park:'#cbe4bd',uni:'#e8dfcb',air:'#dcdbe0',ind:'#e2dfe8',gov:'#e8dfcb'};
const areaG=G();
const areas=D.areas.map(a=>{const node=path(areaG,`fill:${AF[a.t]}`,d(a.p,1),{class:'ar'});return{...a,type:a.n.startsWith('Parque ')?'Parque':'Lugar',area:node,poly:a.p}});
// ---- barrios, recintos y edificios (se generan solo en lo visible)
const TILE=120,PAD=12,RES=2,tiles=new Map();
const bil=(q,s,t)=>{const a=[q[0][0]+(q[1][0]-q[0][0])*s,q[0][1]+(q[1][1]-q[0][1])*s],b=[q[3][0]+(q[2][0]-q[3][0])*s,q[3][1]+(q[2][1]-q[3][1])*s];return[+(a[0]+(b[0]-a[0])*t).toFixed(1),+(a[1]+(b[1]-a[1])*t).toFixed(1)]};
const rc=(q,s0,t0,s1,t1)=>[bil(q,s0,t0),bil(q,s1,t0),bil(q,s1,t1),bil(q,s0,t1)];
const curve=(q,pts)=>pts.map(p=>bil(q,p[0],p[1]));
const oval=(q,cx,cy,rx,ry,a0=0,a1=6.29,n=28)=>curve(q,[...Array(n+1)].map((_,i)=>{const a=a0+(a1-a0)*i/n;return[cx+rx*Math.cos(a),cy+ry*Math.sin(a)]}));
const lots=D.lots.concat(D.areas.filter(a=>a.t=='uni').map(a=>[...a.p.flat(),'uni'])).map((c,i)=>({i,q:[[c[0],c[1]],[c[2],c[3]],[c[4],c[5]],[c[6],c[7]]],t:c[8],x:(c[0]+c[4])/2,y:(c[1]+c[5])/2}));
function content(c){if(c.g)return c.g;let s=c.i*9301+49297;const r=()=>(s=(s*16807)%2147483647)/2147483647;
const q=c.q,b=[],lanes=[],parking=[],grass=[],lots=parking;const R=(s0,t0,s1,t1)=>b.push(rc(q,s0,t0,s1,t1));
if(c.t=='uni'){grass.push(rc(q,.03,.03,.97,.97));lanes.push(oval(q,.5,.5,.36,.34),curve(q,[[0,.5],[.14,.5]]),curve(q,[[.86,.5],[1,.5]]),curve(q,[[.5,0],[.5,.16]]));
for(const[x,y,w,h]of[[.12,.1,.22,.09],[.66,.1,.2,.1],[.4,.3,.2,.12],[.22,.44,.1,.2],[.68,.44,.1,.2],[.4,.6,.2,.08],[.14,.82,.2,.08],[.44,.86,.14,.08],[.66,.8,.2,.1]])R(x,y,x+w,y+h)}
else if(c.t=='ind'){grass.push(rc(q,.02,.02,.98,.06),rc(q,.02,.94,.45,.98));const m=.36+r()*.26;
lanes.push(curve(q,[[.5,1],[.5,.92],[.07,.92],[.07,.08],[.93,.08],[.93,.92],[.5,.92]]),curve(q,[[.07,m],[.93,m]]),curve(q,[[m,.08],[m,m]]),curve(q,[[1-m,m],[1-m,.92]]));
const fill=(x0,y0,x1,y1)=>{const w=x1-x0,h=y1-y0;if(w<.05||h<.05)return;const u=r();if(u<.34){R(x0,y0,x1,y0+h*.62);lots.push(rc(q,x0,y0+h*.7,x1,y1))}else if(u<.67){const n=3;for(let i=0;i<n;i++)R(x0+i*w/n,y0,x0+(i+.72)*w/n,y1)}else{R(x0,y0,x0+w*.55,y1);R(x0+w*.62,y0,x1,y0+h*.45);for(let i=0;i<3;i++)b.push(oval(q,x0+w*(.67+i*.13),y0+h*.75,w*.05,h*.11,0,6.29,10))}};
fill(.11,.12,m-.04,m-.04);fill(m+.04,.12,.89,m-.04);fill(.11,m+.04,.96-m,.88);fill(1.04-m,m+.04,.89,.88)}
else if(c.t=='corp'){grass.push(rc(q,.02,.02,.98,.98));const ph=r()*6,wav=(rx,ry)=>curve(q,[...Array(41)].map((_,i)=>{const a=i/40*6.283,f=1+.09*Math.sin(3*a+ph);return[.5+rx*f*Math.cos(a),.5+ry*f*Math.sin(a)]}));
lanes.push(wav(.41,.4),curve(q,[[.5,.91],[.5,1]]),curve(q,[[.09,.5],[0,.5]]));const v=c.i%3;
if(v==0){b.push(oval(q,.46,.46,.21,.25).concat(oval(q,.46,.46,.14,.17,6.283,0)));R(.7,.3,.78,.66);lots.push(rc(q,.18,.72,.4,.82),rc(q,.55,.72,.78,.82))}
else if(v==1){for(const[x,y,a]of[[.24,.24,0],[.56,.2,1],[.66,.56,0],[.3,.6,1]]){const o=oval(q,x+.08,y+.09,.1,.11,a*3.14,a*3.14+4.2,12),n=oval(q,x+.08,y+.09,.055,.06,a*3.14+4.2,a*3.14,12);b.push(o.concat(n))}lots.push(rc(q,.44,.42,.58,.56))}
else{for(let i=0;i<4;i++){const x=.2+i*.16,y=.22+(i%2)*.07;b.push(curve(q,[[x,y],[x+.09,y+.02],[x+.11,y+.4],[x+.02,y+.38]]))}lots.push(rc(q,.2,.72,.8,.82))}
lanes.push(wav(.33,.32).slice(22,36))}
else if(c.t=='lm'){lots.push(rc(q,.06,.06,.94,.94));const o=rc(q,.2,.22,.8,.72),n=rc(q,.36,.36,.64,.58);b.push([...o,o[0],n[0],n[3],n[2],n[1],n[0]]);grass.push(rc(q,.2,.77,.8,.9))}
return c.g={b,lanes,lots:parking,grass}}
const fillG=G(),landG=G(),bldG=G(),laneG=G();[fillG,landG,bldG,laneG].forEach(g=>g.style.pointerEvents='none');
const FC={centro:'#ebe4d8',grid:'#e9e7e2',curvo:'#e9e7e2',radial:'#e9e7e2',cerrada:'#e6e9df',ind:'#e2dfe8',corp:'#dcead2',verde:'#d7e7cb'};
for(const t in D.hoods)if(FC[t])path(fillG,`fill:${FC[t]}`,D.hoods[t]);
const lotFill=lots.filter(l=>l.t=='ind'||l.t=='corp').map(l=>[l.t,d(l.q,1)]);
for(const t of['ind','corp'])path(fillG,`fill:${FC[t]}`,lotFill.filter(l=>l[0]==t).map(l=>l[1]).join(''));
const segs=new Map(),key=(i,j)=>i+','+j;
D.st.forEach((p,si)=>{for(let j=1;j<p.length;j++){const[a,b]=p[j-1],[c,e]=p[j],k_=key((a+c)/2/TILE|0,(b+e)/2/TILE|0);if(!segs.has(k_))segs.set(k_,[]);segs.get(k_).push([a,b,c,e,D.stk[si]])}});
const wP=new Path2D(D.nat.water),rP=new Path2D(D.nat.river+D.nat.stream);
const cv=document.createElement('canvas');cv.width=cv.height=(TILE+2*PAD)*RES;const cg=cv.getContext('2d',{willReadFrequently:true});
// ancho, fondo, separacion, retiro
const SZ={centro:[1.1,2.1,1,1.6,.18,.8],grid:[.8,1.4,.8,1.3,.3,.85],curvo:[.7,1.1,.7,1,.45,.9],radial:[.7,1.2,.7,1.1,.35,.85],cerrada:[.55,.8,.55,.75,.65,.9],ind:[2.6,5,1.8,3.4,1.1,1.3],corp:[2,3.4,1.4,2.4,1.6,1.8]};
function occupancy(I,J){const x0=I*TILE-PAD,y0=J*TILE-PAD;cg.setTransform(1,0,0,1,0,0);cg.clearRect(0,0,cv.width,cv.height);cg.setTransform(RES,0,0,RES,-x0*RES,-y0*RES);
cg.fillStyle=cg.strokeStyle='#000';cg.fill(wP,'evenodd');cg.lineWidth=2.4;cg.stroke(rP);
for(const a of D.areas){cg.beginPath();a.p.forEach((q,i)=>i?cg.lineTo(...q):cg.moveTo(...q));cg.closePath();cg.fill();cg.lineWidth=1.6;cg.stroke()}
for(const s of D.sites){cg.beginPath();cg.arc(s[0],s[1],6,0,7);cg.fill()}
cg.lineCap='round';
for(let i=I-1;i<=I+1;i++)for(let j=J-1;j<=J+1;j++){const l=segs.get(key(i,j));if(!l)continue;for(const[a,b,c,e,t]of l){cg.lineWidth=t=='art'?2:1.3;cg.beginPath();cg.moveTo(a,b);cg.lineTo(c,e);cg.stroke()}}
cg.lineWidth=2.6;for(const p of D.av){cg.beginPath();p.forEach((q,i)=>i?cg.lineTo(...q):cg.moveTo(...q));cg.stroke()}
const px=cg.getImageData(0,0,cv.width,cv.height).data,m=new Uint8Array(cv.width*cv.height);for(let i=0;i<m.length;i++)m[i]=px[i*4+3]>90;return{m,x0,y0,W:cv.width}}
function gen(I,J){const k_=key(I,J);let T=tiles.get(k_);if(T)return T;T={b:[],I,J};tiles.set(k_,T);const l=segs.get(k_);if(!l)return T;
const O=occupancy(I,J);let s=((I+500)*7919+(J+500)*104729)%2147483646+1;const r=()=>(s=(s*16807)%2147483647)/2147483647;
const at=(x,y)=>{const u=Math.round((x-O.x0)*RES),v=Math.round((y-O.y0)*RES);return u<0||v<0||u>=O.W||v>=O.W?-1:v*O.W+u};
for(const[a,b,c,e,t]of l){const z=SZ[t];if(!z)continue;const L=Math.hypot(c-a,e-b);if(L<.8)continue;const ux=(c-a)/L,uy=(e-b)/L;
for(const side of[-1,1]){let u=.2+r()*.4;while(u<L){const w=z[0]+r()*(z[1]-z[0]),h=z[2]+r()*(z[3]-z[2]);if(u+w>L+.5)break;
const P=(du,dv)=>[a+ux*(u+du)-uy*side*(z[5]+dv),b+uy*(u+du)+ux*side*(z[5]+dv)],cells_=[];let ok=true;
const nu=Math.ceil(w/.4),nv=Math.ceil(h/.4);for(let i=0;ok&&i<=nu;i++)for(let j=0;j<=nv;j++){const q=at(...P(w*i/nu,h*j/nv));if(q<0||O.m[q]){ok=false;break}cells_.push(q)}
if(ok){cells_.forEach(q=>O.m[q]=1);T.b.push([P(0,0),P(w,0),P(w,h),P(0,h)].map(p=>[+p[0].toFixed(1),+p[1].toFixed(1)]));u+=w+z[4]*(.5+r())}else u+=.6}}}
return T}
const joined=(l,z)=>l.map(p=>d(p,z)).join('');
function showT(T){if(!T.n){T.n=G(bldG);path(T.n,'fill:#d9d5ce;stroke:#bbb6ad;stroke-width:1',joined(T.b,1),{class:'bl'})}return T.n}
const lotN=new Map();
function lotShow(c){let n=lotN.get(c);if(n)return n;const k=content(c);n={a:G(landG),b:G(bldG),l:G(laneG)};path(n.a,'fill:#cfe3c0',joined(k.grass,1));path(n.a,'fill:#d8d5cf',joined(k.lots,1));
path(n.b,c.t=='lm'?'fill:#cdbf9f;stroke:#8f7f5d;stroke-width:1.2':'fill:#d9d5ce;stroke:#bbb6ad;stroke-width:1',joined(k.b,1),{class:'bl','fill-rule':'evenodd'});path(n.l,'stroke:#fff;stroke-width:1.6',joined(k.lanes));lotN.set(c,n);return n}
// ---- agua por encima de las manzanas (lo natural no se mueve)
const water=G();water.style.pointerEvents='none';
path(water,'stroke:#8fc4e4;stroke-width:1',D.nat.stream);path(water,'stroke:#9fd0ee;stroke-width:2.5',D.nat.river);path(water,'fill:#9fd0ee',D.nat.water,{'fill-rule':'evenodd'});
// puerto y pistas
path(water,'stroke:#77737f;stroke-width:5;vector-effect:none',d(D.quay));D.piers.forEach(p=>path(water,'stroke:#77737f;stroke-width:4;vector-effect:none',d(p)));
const run=G();run.style.pointerEvents='none';
D.areas.forEach(a=>{if(a.t!='air')return;const xs=a.p.map(p=>p[0]),ys=a.p.map(p=>p[1]),w=(Math.max(...xs)-Math.min(...xs))*.38,h=(Math.max(...ys)-Math.min(...ys)),x=a.x,y=a.y;
[[-.2,3],[.18,-3]].forEach(([o,m])=>{path(run,'stroke:#8d8b95;stroke-width:7;vector-effect:none',`M${x-w} ${y+o*h+m}L${x+w} ${y+o*h-m}`);path(run,'stroke:#fff;stroke-width:.8;stroke-dasharray:5 5;vector-effect:none',`M${x-w} ${y+o*h+m}L${x+w} ${y+o*h-m}`)});
path(run,'fill:#c9c5cf',`M${x-w*.4} ${y-4}h${w*.8}v9h${-w*.8}Z`)});
// ---- limites
const lim=G();lim.style.pointerEvents='none';
D.zones.forEach(z=>path(lim,'stroke:#aaa6b4;stroke-width:1;stroke-dasharray:3 5',d(z.p,1)));
D.regl.forEach(p=>path(lim,'stroke:#6d6485;stroke-width:1.2;stroke-dasharray:6 5',d(p)));
path(lim,'stroke:#4a4458;stroke-width:2;stroke-dasharray:12 6',d(D.terr,1));
path(lim,'stroke:#6c6779;stroke-width:1.8;stroke-dasharray:9 5',d(D.city,1));
// ---- vias
const minor=G(),mains=G();
const rural=[],urban=[],arts=[];D.st.forEach((p,i)=>{const n=D.stn[i];const t=n.startsWith('Carretera')?'Carretera':n.startsWith('Avenida')?'Avenida':'Calle';items.push({type:t,n,p});(t=='Carretera'?rural:t=='Avenida'?arts:urban).push(d(p))});
const stBase=path(minor,'stroke:#c2c0c6;pointer-events:none',urban.join('')),avC=path(minor,'stroke:#b9b7bf;pointer-events:none',arts.join('')),avI=path(minor,'stroke:#fff;pointer-events:none',arts.join(''));
path(minor,'stroke:#fff;stroke-width:4;pointer-events:none',rural.join(''));path(minor,'stroke:#8f8e96;stroke-width:2;pointer-events:none',rural.join(''));
const hwAll=D.av.map(p=>d(p)).join('');
const hwC=path(mains,'stroke:#fff;pointer-events:none',hwAll),hwL=path(mains,'stroke:var(--hw);pointer-events:none',hwAll);
D.av.forEach((p,i)=>items.push({type:'Autopista',n:'Autopista '+(i+1),p}));
const mid=p=>p[p.length>>1];
function nearest(x,y,list){let best,bd=1e9;for(const s of list)for(let i=1;i<s.p.length;i++){const[a,b]=s.p[i-1],[c,e]=s.p[i],dx=c-a,dy=e-b,t=Math.max(0,Math.min(1,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy||1))),q=Math.hypot(x-a-t*dx,y-b-t*dy);if(q<bd){bd=q;best=s}}return[best,bd]}
const streets=items.filter(i=>i.type=='Calle'||i.type=='Avenida'||i.type=='Carretera'),ways=items.filter(i=>i.type=='Autopista');
const inP=(x,y,q)=>{let c=false;for(let i=0,j=q.length-1;i<q.length;j=i++){const[a,b]=q[i],[e,f]=q[j];if((b>y)!=(f>y)&&x<(e-a)*(y-b)/(f-b)+a)c=!c}return c};
const zoneAt=(x,y)=>inP(x,y,D.city)?D.zones.find(z=>inP(x,y,z.p))||D.zones[0]:undefined;
const where=(x,y)=>{const z=zoneAt(x,y);if(z)return`Subd. ${z.n} · C.A. de Or`;if(!inP(x,y,D.terr))return'Fuera del Distrito de Orma';const g=D.regs.find(r=>inP(x,y,r.p));return(g?g.n+' · ':'')+'Distrito de Orma'};
// ---- lugares
const IC={15:'✈',3:'✈',16:'⚓',7:'U'};
const places=D.places.map(p=>({type:'Lugar',n:p.n,x:p.x,y:p.y,i:IC[p.k]||'●',area:(areas.find(a=>a.n==p.n)||{}).area}));
places.forEach(p=>items.unshift(p));
areas.forEach(a=>{if(!places.some(p=>p.n==a.n))items.unshift(a)});
const TN={city:'Ciudad',reg:'Cabecera de región',pob:'Poblado'};
D.towns.forEach(t=>items.unshift({type:TN[t.t],n:t.n,x:t.x,y:t.y}));
D.sites.forEach(s=>items.push({type:'Sitio',n:s[2],x:s[0],y:s[1]}));
const stOf=(x,y)=>nearest(x,y,streets)[0].n;
const selG=G();const bsel=path(selG,'fill:var(--sel);stroke:#4d0000;stroke-width:1;pointer-events:none','');
const hl=path(svg,'stroke:var(--sel);stroke-width:8',''),ml=path(svg,'stroke:var(--sel);stroke-width:3;stroke-dasharray:7 7','');
// ---- marcas de sitios y rotulos
const labels=[];
function lab(x,y,t,px,min,w=600,col='#444'){const e=el('text',{x,y,fill:col,'font-weight':w});e.textContent=t;const l={e,px,min};labels.push(l);return l}
const townDots=D.towns.map(t=>{const c=el('circle',{cx:t.x,cy:t.y,fill:'#fff',stroke:'#4a4458','stroke-width':2,'vector-effect':'non-scaling-stroke'});const big=t.t=='city',l=lab(t.x,t.y,big?t.n.toUpperCase():t.n,big?14:12,big?0:t.t=='reg'?.2:.4,big?800:700,'#1d1d1b');l.pr=big?6:t.t=='reg'?4:2;l.dy=big?18:15;l.max=3;return{c,t}});
const siteM=D.sites.map(s=>{const g=el('g',{});el('path',{d:'M0 -6l6 6l-6 6l-6 -6z',style:'fill:#9a5b2e;stroke:#fff;stroke-width:1.5'},g);const l=lab(s[0],s[1],s[2],11,.45,700,'#7a431c');l.dy=16;l.pr=1.5;return{g,s}});
D.nl.forEach(([x,y,n,m,t])=>lab(x,y,n,12,m,600,'#2a6d96').pr=3);
[['Región de Kravi',-4,48],['Región de Ormavostokan',66,17],['Región de Tlomebris',66,-22],['Región de Sälbell',38,-62],['Ciudad de Orma',18,22],['Ciudad de Gormeros',29,8],['Ciudad de Seneca',24,-30]].forEach(([n,a,b])=>{const lonK=Math.cos(38.6249516*Math.PI/180),x=(1100+a*40),y=(960-b*40);const l=lab(x,y,n.toUpperCase(),11,.18,700,'#6d6485');l.max=1;l.pr=2.5});
D.zones.forEach(z=>{const l=lab(z.l[0],z.l[1],z.n.toUpperCase(),12,.6,700,'#8a8696');l.pr=3;l.max=6});
lab(345,975,'C.A. DE OR',13,0,800,'#4a4458').pr=5;labels[labels.length-1].max=.6;
lab(-300,1900,'MIRAVIA',13,0,600,'#77756e').pr=1;
areas.forEach(a=>{if(a.n.startsWith('Parque empresarial')||a.n.startsWith('Parque industrial'))return void lab(a.x,a.y,a.n,11,2,700,'#4f4a63');if(a.n.startsWith('Túmulo'))return;if(a.type=='Parque')lab(a.x,a.y,a.n,11,5,600,'#3f6b33')});
const pins=places.map(p=>{const a=el('g',{});p.dot=el('circle',{r:9,fill:'#5b5766',stroke:'#fff','stroke-width':2},a);el('text',{y:4,fill:'#fff',style:'stroke:none;font-size:10px;font-weight:700'},a).textContent=p.i;a.p=p;const pal=p.n.startsWith('Palacio'),big=p.area||p.i!='●';if(!pal){const l=lab(p.x,p.y,p.n,12,big?1.5:2.8,700,'#3b3846');l.dy=23;l.pr=big?2.5:1}a.min=pal?99:big?1.3:2.2;return a});
const palT=places.filter(p=>p.n.startsWith('Palacio')).map(p=>{const e=el('text',{x:0,y:0,fill:'#3b3846','font-weight':800,'text-anchor':'middle',style:'font-size:9px'});['Palacio de',p.n.replace('Palacio de ','')].forEach((t,i)=>el('tspan',{x:0,dy:i?11:-2},e).textContent=t);return{e,p}});
// nombres de calle a lo largo de su trazo
const names=G(),anchors=[];
D.st.forEach((p,i)=>{let acc=60;for(let j=1;j<p.length;j++){const[a,b]=p[j-1],[c,e]=p[j],L=Math.hypot(c-a,e-b);acc+=L;if(acc>110&&L>6){let g=Math.atan2(e-b,c-a)*180/Math.PI;if(g>90)g-=180;if(g<-90)g+=180;anchors.push([(a+c)/2,(b+e)/2,g,D.stn[i].split(',')[0]]);acc=0}}});
function streetNames(s){names.textContent='';if(k<7)return;const W=svg.clientWidth,H=svg.clientHeight,used=places.map(p=>[(p.x-cx)*s,(p.y-cy)*s+14]);for(const[x,y,g,t]of anchors){const px=(x-cx)*s,py=(y-cy)*s;if(Math.abs(px)>W/2||Math.abs(py)>H/2||used.some(u=>Math.hypot(u[0]-px,u[1]-py)<85))continue;used.push([px,py]);el('text',{x:0,y:3.5,fill:'#55535c','font-weight':600,transform:`translate(${x} ${y}) rotate(${g}) scale(${1/s})`,style:'font-size:10px'},names).textContent=t}}
const me={x:880,y:1120},meG=el('g',{});el('circle',{r:18,fill:'#2f6fe0',opacity:.2},meG);el('circle',{r:8,fill:'#2f6fe0',stroke:'#fff','stroke-width':3},meG);
const dotSel=el('circle',{r:0,fill:'var(--sel)',stroke:'#fff','stroke-width':2,'vector-effect':'non-scaling-stroke'});
const LAT=38.6249516,LON=-90.1800812,M=25,K=Math.cos(LAT*Math.PI/180);
const geo=(x,y)=>[LAT-(y-975)*M/111320,LON+(x-345)*M/(111320*K)];
const coord=(x,y)=>geo(x,y).map(v=>v.toFixed(5)).join(', ');
const temp=(x,y)=>zoneAt(x,y)?2:1;
const fmt=m=>m<1000?Math.round(m/10)*10+' m':(m/1000).toFixed(1).replace('.',',')+' km';
let cx=880,cy=1070,k=4.6,base=1,sel=null,measure=false,pts=[];
let pending=0;function draw(){if(!pending)pending=requestAnimationFrame(()=>{pending=0;paint()})}
function paint(){const W=svg.clientWidth,H=svg.clientHeight,s=base*k;
svg.setAttribute('viewBox',`${cx-W/2/s} ${cy-H/2/s} ${W/s} ${H/s}`);
const x0=cx-W/2/s,x1=cx+W/2/s,y0=cy-H/2/s,y1=cy+H/2/s;
for(const T of tiles.values())if(T.n)T.n.style.display='none';
if(k>=5)for(let i=Math.floor(x0/TILE);i<=Math.floor(x1/TILE);i++)for(let j=Math.floor(y0/TILE);j<=Math.floor(y1/TILE);j++){const T=gen(i,j);if(T.b.length)showT(T).style.display=''}
for(const c of lots){const vis=k>=2.2&&c.x<x1+60&&c.x>x0-60&&c.y<y1+60&&c.y>y0-60;if(vis)lotShow(c);const n=lotN.get(c);if(n)for(const g in n)n[g].style.display=vis&&(g=='a'||k>=3)?'':'none'}
const used=[];[...labels].sort((a,b)=>(b.pr||0)-(a.pr||0)).forEach(l=>{let on=k>=l.min&&k<(l.max||99);if(on){const x=(+l.e.getAttribute('x')-cx)*s,y=(+l.e.getAttribute('y')-cy)*s+(l.dy||0),w=l.e.textContent.length*l.px*.32+4,h=l.px*.65,r=[x-w,y-h,x+w,y+h*.6];on=Math.abs(x)<W&&Math.abs(y)<H&&!used.some(u=>r[0]<u[2]&&r[2]>u[0]&&r[1]<u[3]&&r[3]>u[1]);if(on)used.push(r)}l.e.style.display=on?'':'none';if(on){l.e.style.fontSize=l.px/s+'px';l.e.setAttribute('transform',`translate(0 ${(l.dy||0)/s})`)}});
pins.forEach(a=>{a.style.display=k>=a.min?'':'none';a.setAttribute('transform',`translate(${a.p.x} ${a.p.y}) scale(${1/s})`)});
townDots.forEach(({c,t})=>{c.style.display=k<2?'':'none';c.setAttribute('r',(t.t=='city'?6:t.t=='reg'?4.5:3)/s)});
siteM.forEach(({g,s:q})=>{g.style.display=k>=.3?'':'none';g.setAttribute('transform',`translate(${q[0]} ${q[1]}) scale(${1/s})`)});
const hw=k<1?3:Math.min(7,Math.max(2.2,(k-1.2)*.75));hwL.style.strokeWidth=hw;hwC.style.strokeWidth=hw+2.5;
stBase.style.strokeWidth=Math.min(6,Math.max(.6,k*.36));stBase.style.display=k>=2.2?'':'none';avC.style.strokeWidth=Math.min(10,Math.max(1,k*.62));avI.style.strokeWidth=Math.min(8,Math.max(0,k*.62-1.6));avC.style.display=k>=.8?'':'none';avI.style.display=k>=2.6?'':'none';
fillG.style.display=k>=.15?'':'none';lim.style.opacity=k>8?.4:1;streetNames(s);
palT.forEach(({e,p})=>{e.style.display=k>=12?'':'none';e.setAttribute('transform',`translate(${p.x} ${p.y}) scale(${1/s})`)});
meG.setAttribute('transform',`translate(${me.x} ${me.y}) scale(${1/s})`);
if(sel&&sel.type=='Punto')dotSel.setAttribute('r',7/s);
drawStops(s);
const m=[100,200,500,1000,2000,5000,10000,20000,50000].find(v=>v/M*s>50)||50000,sc=$('sc');sc.style.width=m/M*s+'px';sc.textContent=fmt(m)}
function panel(){const o=sel||me,x=o.x,y=o.y;const top=$('top');top.textContent='';
const add=(tag,t)=>{const e=document.createElement(tag);e.textContent=t;top.append(e)};
const street=sel&&(sel.type=='Calle'||sel.type=='Avenida'||sel.type=='Carretera'||sel.type=='Autopista')?sel.n:stOf(x,y);
add('b',sel?(sel.n||'Punto del mapa'):'Tu ubicación');add('div',sel&&sel.n==street?sel.type:street);add('div',where(x,y));add('small',coord(x,y));
$('temp').innerHTML=`${temp(x,y)} °C<small>${sel?'del sitio':'aquí'}</small>`;$('sh').hidden=!sel;dial()}
function dial(){if($('dial').hidden)return;let a=0,t='Norte arriba';if(sel){a=(Math.atan2(sel.x-me.x,me.y-sel.y)*180/Math.PI+360)%360;t=`${Math.round(a)}° · ${['N','NE','E','SE','S','SO','O','NO'][Math.round(a/45)%8]} · ${fmt(Math.hypot(sel.x-me.x,sel.y-me.y)*M)}`}
$('dial').innerHTML=`<svg width="74" height="74" viewBox="-37 -37 74 74"><circle r="34" fill="#fff8" stroke="#1f1835" stroke-width="2"/><text y="-21" text-anchor="middle" font-size="12" font-weight="700">N</text><path transform="rotate(${a})" d="M0-18L7 12L0 7L-7 12Z" fill="#8b0000"/></svg><br>${t}`}
function select(it){closeRoute();places.forEach(p=>p.dot.setAttribute('fill','#5b5766'));areas.forEach(a=>a.area.style.stroke='');hl.setAttribute('d','');bsel.setAttribute('d','');dotSel.setAttribute('r',0);sel=it;
if(it){if(it.area){it.area.style.stroke='var(--sel)';it.area.style.strokeWidth=3}
if(it.q)bsel.setAttribute('d',d(it.q,1));else if(it.dot)it.dot.setAttribute('fill','var(--sel)');else if(it.area){}else if(it.p)hl.setAttribute('d',d(it.p));else{dotSel.setAttribute('cx',it.x);dotSel.setAttribute('cy',it.y)}}
paint();panel()}
function flash(t){const m=$('msg');m.textContent=t;m.hidden=false;clearTimeout(flash.t);flash.t=setTimeout(()=>m.hidden=true,3000)}
function fit(){base=Math.min(svg.clientWidth/1700,svg.clientHeight/1650);paint()}
const world=(px,py)=>{const s=base*k;return[cx+(px-svg.clientWidth/2)/s,cy+(py-svg.clientHeight/2)/s]};
function zoom(f,px=svg.clientWidth/2,py=svg.clientHeight/2){const a=world(px,py);k=Math.min(30,Math.max(.12,k*f));const b=world(px,py);cx+=a[0]-b[0];cy+=a[1]-b[1];draw()}
function buildingAt(x,y){const mk=(q,id)=>{const z=zoneAt(x,y),t=z?null:D.towns.find(t=>Math.hypot(t.x-x,t.y-y)<t.r*1.3);return{type:'Edificio',n:z?`Edificio ${z.code}-${id}`:`Edificio ${id}${t?', '+t.n:''}`,x,y,q}};
for(const c of lots){if(!inP(x,y,c.q))continue;const j=content(c).b.findIndex(q=>inP(x,y,q));return j<0?undefined:mk(content(c).b[j],`R${c.i}-${j+1}`)}
const I=Math.floor(x/TILE),J=Math.floor(y/TILE);for(let i=I-1;i<=I+1;i++)for(let j=J-1;j<=J+1;j++){const T=tiles.get(key(i,j));if(!T)continue;const n=T.b.findIndex(q=>inP(x,y,q));if(n>=0)return mk(T.b[n],`${Math.abs(i)}${Math.abs(j)}-${n+1}`)}}
function tap(px,py){const[x,y]=world(px,py),s=base*k;$('res').hidden=true;
if(picking){picking=false;me.x=x;me.y=y;me.name=stOf(x,y);paint();openRoute();return}
if(measure){if(pts.length==2)pts=[];pts.push([x,y]);ml.setAttribute('d',d(pts.length>1?pts:[pts[0],pts[0]]));flash(pts.length<2?'Toca el segundo punto':'Distancia: '+fmt(Math.hypot(pts[1][0]-pts[0][0],pts[1][1]-pts[0][1])*M));return}
let it=places.find(p=>k>=1.3&&Math.hypot(p.x-x,p.y-y)*s<24);
if(!it){const t=k<2&&D.towns.find(t=>Math.hypot(t.x-x,t.y-y)*s<22);if(t)it=items.find(i=>i.n==t.n)}
if(!it){const q=D.sites.find(q=>Math.hypot(q[0]-x,q[1]-y)*s<18);if(q)it=items.find(i=>i.type=='Sitio'&&i.n==q[2])}
if(!it&&k>=4){const p=places.find(p=>p.n.startsWith('Palacio')&&Math.abs(p.x-x)<6.5&&Math.abs(p.y-y)<5.5);if(p)it=p}
if(!it&&k>=4){const a=areas.find(a=>a.t=='gov'&&inP(x,y,a.poly));const b=buildingAt(x,y);it=b&&a?{...a,x,y}:b}
if(!it){const[w,q]=nearest(x,y,ways);if(q*s<10)it=w}
if(!it&&k>=1.3){const[w,q]=nearest(x,y,streets);if(q*s<10)it=w}
if(!it)it=areas.find(a=>inP(x,y,a.poly));
if(!it)it={type:'Punto',x,y};else if(!it.q)it={...it,x,y};
select(it)}
