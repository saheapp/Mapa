# un solo mapa: index.html lleva lo general; el detalle de cada distrito va en datos/*.json y se descarga al acercarse
import json,re,os,hashlib
from shapely.geometry import Polygon,Point,box
d=json.load(open('data5.json'))
from relleno import relleno;relleno(d)
from nativos import nativos;nativos(d)
from colonias import colonias;colonias(d)
from sitios_pitas import sitios;sitios(d)
from sitios_mir import sitios as sitios_mir;sitios_mir(d)
from barrios import barrios;barrios(d)
from islas import islas;islas(d)
from diseno import diseno,sin_cortes;sin_cortes(d);diseno(d)
import os;os.makedirs('datos',exist_ok=True)
from poribel import poribel;poribel(d)
Z={k:Polygon(d[v]).buffer(0) for k,v in (('ca','ca'),('orma','terr'),('voran','terr2'),('seldas','terr3'),('koral','terr4'),('tivand','terr5'),('nostra','terr6'),('dervin','terr7'),('lora','terr8'),('salvora','terr9'),('torent','terr10'),('karsin','terr11'),('veltis','terr12'),('morkala','terr13'),('ronzal','terr14'),('tarlam','terr15'),('kalar','terr16'),('volsin','terr17'),('dorev','terr18'),('lemar','terr19'),('nesvik','terr20'),('sorvad','terr21'),('zilvar','terr22'))}
def de(x,y):
    p=Point(x,y)
    for k,g in Z.items():
        if g.contains(p):return k
    return min(Z,key=lambda k:Z[k].distance(p))
C={k:dict(ed=[],poi=[],svc=[],gn={},water=[],wood=[],stream=[]) for k in Z};pts={k:[] for k in Z}
def pon(campo,o,x,y):
    k=de(x,y);C[k][campo].append(o);pts[k].append((x,y))
for e in d['ed']:pon('ed',e,*e[0][0])
for e in d['poi']:pon('poi',e,e[2],e[3])
for e in d['svc']:pon('svc',e,e[2],e[3])
TW={t['n']:de(t['x'],t['y']) for t in d['towns']}
for key,v in d['gn'].items():C[TW.get(key.split('|')[5],'ca')]['gn'][key]=v
def anillos(s):return re.findall(r'M[^M]+',s)
def coords(r):return [tuple(map(float,q.split())) for q in r.strip('MZ ').split('L')]
natb={}
for campo in('water','wood','stream'):
    simple=[]
    for r in anillos(d['nat'][campo]):
        c=coords(r);x=sum(p[0] for p in c)/len(c);y=sum(p[1] for p in c)/len(c)
        pon(campo,r,x,y)
        if campo!='stream' and len(c)>3:
            P=Polygon(c)
            if P.area>(3000 if campo=='water' else 6000):
                q=P.simplify(25)
                if q.geom_type=='Polygon' and not q.is_empty:simple.append('M'+'L'.join(f'{a:.0f} {b:.0f}' for a,b in list(q.exterior.coords)[:-1])+'Z')
    if campo!='stream':natb[campo]=''.join(simple)
if 'wood_lejos' in d:   # de lejos se dibuja el bosque sin trocear
    natb['wood']=''.join('M'+'L'.join(f'{x:.0f} {y:.0f}' for x,y in list(q.exterior.coords)[:-1])+'Z' for r in anillos(d.pop('wood_lejos')) if len(coords(r))>3 and Polygon(coords(r)).area>6000 for q in [Polygon(coords(r)).simplify(25)] if q.geom_type=='Polygon' and not q.is_empty)
os.makedirs('datos',exist_ok=True)
man=[];idx=[]
SV={'h':'Hospital','p':'Comisaría','b':'Bomberos','e':'Instituto'}
for k,c in C.items():
    for campo in('water','wood','stream'):c[campo]=''.join(c[campo])
    t=json.dumps(c,ensure_ascii=False,separators=(',',':'))
    open(f'datos/{k}.json','w').write(t)
    xs=[p[0] for p in pts[k]];ys=[p[1] for p in pts[k]]
    man.append([k,hashlib.md5(t.encode()).hexdigest()[:8],[round(v+s_) for v,s_ in zip(Z[k].bounds,(-100,-100,100,100))]])
    for q,[[lv,n]] in c['ed']:idx.append([n,'Instituto',round((q[0][0]+q[2][0])/2),round((q[0][1]+q[2][1])/2),k])
    for t_,n,x,y,q in c['poi']:idx.append([n,t_,round(x),round(y),k])
    for t_,n,x,y,q in c['svc']:idx.append([n,SV[t_],round(x),round(y),k])
red=json.dumps(d['g'],separators=(',',':'));open('datos/rutas.json','w').write(red)
ix=json.dumps(idx,ensure_ascii=False,separators=(',',':'));open('datos/indice.json','w').write(ix)
V={'rutas':hashlib.md5(red.encode()).hexdigest()[:8],'indice':hashlib.md5(ix.encode()).hexdigest()[:8]}
b=dict(d,ed=[],poi=[],svc=[],gn={},g=[],natb=natb,man=man,ver=V,nat=dict(d['nat'],water='',wood='',stream=''))
# ---------- app ----------
src=open('make5.py').read();ns={}
exec(src[:src.index('html=head+')].replace("open('data5.json').read()","''"),ns)
head,rest=ns["head"],ns["rest"];a="const ESTADO=new Map();let PEND=0;\n"+open("lm.js").read()+open("app4.js").read()
def R(s,x,y,n=1):
    assert x in s,x[:60];return s.replace(x,y) if n==0 else s.replace(x,y,n)
a=R(a,"const relief=new Image();","const NATB={water:P2(D.natb.water),wood:P2(D.natb.wood)};\nconst relief=new Image();")
i=a.index("function tileDraw(");j=a.index("// ---- teselas en memoria");td=a[i:j]
td=R(td,"NAT.wood","(z<.3?NATB.wood:NAT.wood)",0);td=R(td,"g.fill(NAT.water,'evenodd')","g.fill(z<.3?NATB.water:NAT.water,'evenodd')")
a=a[:i]+td+a[j:]
a=R(a,"gridLabels(g,W,H,s);drawPins(g,W,H,s)}","gridLabels(g,W,H,s);drawPins(g,W,H,s);if(typeof pide=='function')pide(x0,y0,x1,y1,s)}")
rest=R(rest,"D.g.forEach(([p,hw,v])=>","let main=[],netOk=false;\nfunction red(g_){g_.forEach(([p,hw,v])=>")
i=rest.index("const main=(()=>{");j=rest.index("const snap=o=>")
m=rest[i:j].replace("const main=(()=>{","main=(()=>{")
rest=rest[:i-1].rstrip().rstrip(';')+";\n"+m.rstrip()+"netOk=true}\nfunction cargaRed(luego){flash('Cargando rutas…');fetch('datos/rutas.json?v='+D.ver.rutas).then(r=>r.json()).then(g_=>{if(!netOk)red(g_);luego&&luego()}).catch(()=>flash('No se pudieron cargar las rutas'))}\n"+rest[j:]
rest=R(rest,"function openRoute(){","function openRoute(){if(!netOk){cargaRed(openRoute);return}")
rest=R(rest,"const f=items.filter(i=>norm(i.n).includes(v)).slice(0,8);","let f=items.filter(i=>norm(i.n).includes(v)).slice(0,8);if(IDX&&f.length<8)f=f.concat(IDX.filter(i=>!BYN.has(i.n)&&norm(i.n).includes(v)).slice(0,8-f.length));else pideIndice();")
rest=R(rest,"b.onclick=()=>{const[x,y]=","b.onclick=()=>{if(i.ch){r.hidden=true;$('q').blur();ir(i);return}const[x,y]=")
x="$('met').onclick=()=>{showMetro=!showMetro;$('met').classList.toggle('on',showMetro);draw()};";rest=R(rest,x,"$('met').onclick=()=>verMetro(!showMetro);$('met').classList.remove('on');")
rest=R(rest,"if(i.ch){r.hidden=true","if(!showMetro&&String(i.type).startsWith('Estación'))verMetro(true);if(i.ch){r.hidden=true")
extra=r"""
// ---- detalle por distrito
let IDX=null,idxP=null;
function pideIndice(){if(!idxP)idxP=fetch('datos/indice.json?v='+D.ver.indice).then(r=>r.json()).then(l=>{IDX=l.map(([n,type,x,y,ch])=>({n,type,x,y,ch}));$('q').oninput()}).catch(()=>{idxP=null})}
$('q').addEventListener('focus',pideIndice);
function suma(c){
for(const e of c.svc){const[t,n,x,y,q]=e,o={t,n,x,y,q};SVC.push(o);const it={type:SV[t][2],n,x,y,q};items.push(it);BYN.set(n,it)}
for(const e of c.ed){const[q,[[lv,n]]]=e,o={lv,n,x:(q[0][0]+q[2][0])/2,y:(q[0][1]+q[2][1])/2,q,blk:q};ED.push(o);const it={type:'Instituto',n,x:o.x,y:o.y,q};items.push(it);BYN.set(n,it)}
const np=POI.length;for(const[t,n,x,y,q]of c.poi){const l=Math.hypot(q[1][0]-q[0][0],q[1][1]-q[0][1]),h=Math.hypot(q[3][0]-q[0][0],q[3][1]-q[0][1]),m=(a,b,k)=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k],P=(u,v)=>m(m(q[0],q[1],u),m(q[3],q[2],u),v);POI.push({t,n,x,y,q,P,big:l*h>110});const it={type:t,n,x,y,q};items.push(it);BYN.set(n,it)}
const pin=(t,n,x,y,x_)=>{addP(t,n,x,y,x_);const p=PINS[PINS.length-1];if(p&&p.name==n)p.s=SUB.find(s=>s[2](p))};
for(const e of c.svc)pin(e[0],e[1],e[2],e[3]);for(let i=ED.length-c.ed.length;i<ED.length;i++)pin('ed',ED[i].n,ED[i].x,ED[i].y,{lv:ED[i].lv});for(let i=np;i<POI.length;i++)pin(POI[i].t,POI[i].n,POI[i].x,POI[i].y);
Object.assign(D.gn,c.gn);
D.nat.water+=c.water;D.nat.wood+=c.wood;D.nat.stream+=c.stream}
function rehace(){NAT.water=P2(D.nat.water);NAT.wood=P2(D.nat.wood);NAT.stream=P2(D.nat.stream);TAPAS[1]=NAT.wood;TAPAS[2]=NAT.water;
WR.length=0;for(const r of D.nat.wood.split('Z').filter(Boolean)){const v=r.slice(1).split('L').map(q=>q.split(' ').map(Number));WR.push({v,b:bbox(v)})}
WAT.length=0;for(const r of (D.nat.water+D.nat.block).split('Z'))if(r.length>2)WAT.push(r.slice(1).split('L').map(q=>q.split(' ').map(Number)));
hReady=false;BK.clear();TW=null;IW=null;HM.clear();MK.clear();CC.clear();PC.clear();WC.clear();EO.clear();CPM.clear();cache.clear();queue=[];paint();panel()}
function baja(k,v){if(ESTADO.has(k))return ESTADO.get(k);PEND++;const p=fetch(`datos/${k}.json?v=${v}`).then(r=>{if(!r.ok)throw 0;return r.json()}).then(c=>{suma(c);PEND--;if(!PEND)rehace()}).catch(()=>{PEND--;ESTADO.delete(k);flash('No se pudo cargar esta zona');if(!PEND)paint()});ESTADO.set(k,p);return p}
function pide(x0,y0,x1,y1,s){if(s<.3&&!cat)return;for(const[k,v,b]of D.man)if(!ESTADO.has(k)&&hit(b,[x0,y0,x1,y1]))baja(k,v)}
function ir(i){cx=i.x;cy=i.y;k=Math.max(k,6);paint();const m=D.man.find(m=>m[0]==i.ch);baja(m[0],m[1]).then(()=>{const it=BYN.get(i.n);if(it)select(it)})}
paint();
"""
# el 'paint' inicial ya paso: pide() se declara antes de usarse gracias a la comprobacion typeof
html=head+'<script>\nconst D='+json.dumps(b,ensure_ascii=False,separators=(',',':'))+';\n'+a+rest+extra+'</script></body></html>'
open('index.html','w').write(html)
open('check.js','w').write(html.split('<script>')[1].split('</script>')[0])
for f in ['index.html']+sorted('datos/'+f for f in os.listdir('datos')):print(f,round(os.path.getsize(f)/1e6,2),'MB')
