# Distrito de Tivand: se genera aparte, en el formato del mapa, y se une a Orma y la C.A.
import json,math,random,pickle,gzip,heapq,base64,re,zlib,numpy as np,cv2,shapely.affinity
from shapely.geometry import Polygon,LineString,Point,box,MultiPolygon
from shapely.ops import unary_union,linemerge
from shapely.prepared import prep
from organico import crecer
LAT,LON=38.6249516,-90.1800812;K=math.cos(LAT*math.pi/180);U=111320/25
ax=lambda lon,lat:(345+(lon-LON)*K*U,975-(lat-LAT)*U)
d0=json.load(open('data5_de.json'))
def pl(g,t='Polygon'):
    if g.is_empty:return []
    if g.geom_type==t:return [g]
    return [q for h in getattr(g,'geoms',[]) for q in pl(h,t)]
big_=lambda g:max(pl(g),key=lambda p:p.area)
rn=lambda p:[round(float(p[0]),1),round(float(p[1]),1)]
ring=lambda p:[rn(c) for c in p.exterior.coords][:-1]
sd=lambda n:zlib.crc32(str(n).encode())
# ---------- territorio y regiones (mapa del usuario) ----------
C_=json.load(open('georef/contornos_l.json'))['lora']
AP=lambda pts:Polygon([ax(lo,la) for la,lo in pts]).buffer(0)
orma=Polygon(d0['terr']).buffer(0);cat=Polygon(d0['ca']).buffer(0);vor=unary_union([Polygon(d0[k_]) for k_ in ('terr2','terr3','terr4','terr5','terr6','terr7')]).buffer(0);ya=unary_union([orma,cat,vor]).buffer(1)
g_=json.load(open('/home/claude/dl/adm1.geojson'))
il=next(f for f in g_['features'] if f['properties'].get('iso_3166_2')=='US-IL')['geometry']
rings_=[il['coordinates']] if il['type']=='Polygon' else il['coordinates']
IL=Polygon([ax(x,y) for x,y in max((r[0] for r in rings_),key=len)]).buffer(0)
T0=big_(AP(C_['terr']))
terr=unary_union([T0,T0.buffer(480).intersection(unary_union([orma,vor]).buffer(480))]).intersection(IL).difference(ya)
terr=Polygon(big_(terr.buffer(-4).buffer(4)).exterior).simplify(8).difference(ya);terr=big_(terr)
regs_=sorted((big_(AP(r)) for r in C_['regs']),key=lambda p:p.centroid.y)     # de norte a sur
NOM=['Peltram','Demtibwaki','Trukan']
G_=[r.intersection(terr) for r in regs_]
for k in (10,20,40,80,160,320,640):
    for i in range(len(NOM)):
        a=G_[i].buffer(k).intersection(terr).difference(unary_union([G_[j] for j in range(len(NOM)) if j!=i]))
        G_[i]=unary_union([G_[i],a]).buffer(0)
REG={n:big_(g) for n,g in zip(NOM,G_)}
print('Lora km2',round(terr.area/1600),{n:round(p.area/1600) for n,p in REG.items()})
# ---------- naturaleza ----------
N=pickle.load(open('/tmp/osm/nat_l.pkl','rb'))
x0,y0,x1,y1=terr.bounds;BOX=box(x0-400,y0-400,x1+400,y1+400)
bx0,by0,bx1,by1=[int(v) for v in BOX.bounds];RW,RH=bx1-bx0,by1-by0
pix=lambda cs:np.array([(x-bx0,y-by0) for x,y in cs],np.int32)
def polys(kind,mi):
    out=[]
    for rec in N[kind]:
        for o,ins in rec[-1]:
            p=Polygon([ax(*c) for c in o],[[ax(*c) for c in i] for i in ins if len(i)>3])
            if not p.is_valid:p=p.buffer(0)
            if not p.intersects(BOX):continue
            out+=[q for q in pl(p.intersection(BOX).simplify(5)) if q.area>mi]
    return out
water=polys('water',300);wood=polys('wood',900)
def lines(kind,named):
    out=[]
    for n,c in N[kind]:
        l=LineString([ax(*p) for p in c])
        if l.intersects(BOX) and (n or not named):out+=pl(l.intersection(BOX).simplify(4),'LineString')
    return out
rl_=lines('river',False);sl_=lines('stream',True)
def mask(ps):
    m=np.zeros((RH,RW),np.uint8)
    for p in ps:cv2.fillPoly(m,[pix(p.exterior.coords)]+[pix(i.coords) for i in p.interiors],1)
    return m
WM=mask(water);FM=mask(wood)
for l in rl_+sl_:cv2.polylines(WM,[pix(l.coords)],False,1,2)
def at(m,x,y):
    i,j=int(x-bx0),int(y-by0);return int(m[j,i]) if 0<=i<RW and 0<=j<RH else 1
# ---------- localidades ----------
def libre(p,r):
    for rr in range(0,600,6):
        for a in range(0,360,15):
            q=(p[0]+rr*math.cos(math.radians(a)),p[1]+rr*math.sin(math.radians(a)))
            if terr.buffer(-r).contains(Point(q)) and not any(at(WM,q[0]+dx,q[1]+dy) for dx in range(-r,r+1,12) for dy in range(-r,r+1,12)) and sum(at(FM,q[0]+dx,q[1]+dy) for dx in range(-150,151,15) for dy in range(-150,151,15))<80:return q
    return p
def semillas(reg,k,lejos):
    xs,ys=np.arange(*reg.bounds[::2],40),np.arange(*reg.bounds[1::2],40);pr=prep(reg.buffer(-150))
    pts=np.array([(x,y) for x in xs for y in ys if pr.contains(Point(x,y)) and all(math.dist((x,y),c)>500 for c in lejos)])
    R_=np.random.RandomState(9);C=pts[R_.choice(len(pts),k,replace=False)]
    for _ in range(40):
        lab=((pts[:,None]-C[None])**2).sum(2).argmin(1);C=np.array([pts[lab==i].mean(0) for i in range(k)])
    return [tuple(c) for c in C]
# nombre, tipo, centro, area urbana (unidades2), region
CZ,CG='Nalbiros','Vortelas';CIU={CZ:(REG['Peltram'].centroid.x,REG['Peltram'].centroid.y),CG:(REG['Trukan'].centroid.x,REG['Trukan'].centroid.y)}
specs=[(n,'city',libre(p,60),120000,None) for n,p in CIU.items()]
lej=[s[2] for s in specs]
POB={'Peltram':['Peltram\u200b','Trupelt'],'Demtibwaki':['Demtibwaki','Bwakidem'],'Trukan':['Trukan\u200b','Dosttrukan']}
SEDE={}
for rg,ps in POB.items():
    base=[p for p in ps if p.rstrip('\u200b')==rg]
    if base:
        cs=semillas(REG[rg],2,lej);c_=REG[rg].centroid;cs.sort(key=lambda c:math.dist(c,(c_.x,c_.y)))
        SEDE[rg]=base[0]
        specs.append((base[0],'pob',libre(cs[0],40),36000,rg));specs.append(([p for p in ps if p!=base[0]][0],'pob',libre(cs[1],40),22000,rg))
    else:
        cs=semillas(REG[rg],3,lej);c_=REG[rg].centroid;cs.sort(key=lambda c:math.dist(c,(c_.x,c_.y)))
        SEDE[rg]=rg
        specs.append((rg,'reg',libre(cs[0],40),27000,rg))
        for p,c in zip(ps,cs[1:]):specs.append((p,'pob',libre(c,40),22000,rg))
CEN={s[0]:s[2] for s in specs}
# ---------- vias entre localidades: coste por agua y pendiente ----------
DEM=np.zeros((5401,4501),np.int16)
for r,la in enumerate(range(42,36,-1)):
    for c,lo in enumerate(range(92,87,-1)):
        a=np.frombuffer(gzip.open(f'/home/claude/dem2/N{la}W{lo:03d}.hgt.gz').read(),'>i2').reshape(3601,3601)
        DEM[r*900:r*900+901,c*900:c*900+901]=a[::4,::4]
DEM=np.maximum(DEM,0).astype(np.float32)
def elev(xs,ys):
    lo=LON+(xs-345)/(K*U);la=LAT-(ys-975)/U
    return cv2.remap(DEM,((lo+92)*900).astype(np.float32),((43-la)*900).astype(np.float32),cv2.INTER_LINEAR)
UN=unary_union([terr,orma,cat,vor]);ux0,uy0,ux1,uy1=UN.bounds
g=12;GX,GY=ux0-100,uy0-100;nx,ny=int((ux1-GX+200)/g),int((uy1-GY+200)/g)
mx_,my_=np.meshgrid(GX+(np.arange(nx)+.5)*g,GY+(np.arange(ny)+.5)*g)
EG=elev(mx_,my_);slope=np.hypot(*np.gradient(EG))/(g*25)
WC=np.zeros((ny,nx),np.float32)
for p in water:cv2.fillPoly(WC,[np.array([((x-GX)/g,(y-GY)/g) for x,y in p.exterior.coords],np.int32)],1)
noise=cv2.resize(np.random.RandomState(4).rand(ny//8,nx//8).astype(np.float32),(nx,ny),interpolation=cv2.INTER_CUBIC)
cost=1+slope*18+noise*.7+WC*25
cl=cost.tolist()
def cha(p):
    o=[p[0]]
    for u,v in zip(p,p[1:]):o+=[(u[0]*.75+v[0]*.25,u[1]*.75+v[1]*.25),(u[0]*.25+v[0]*.75,u[1]*.25+v[1]*.75)]
    return o+[p[-1]]
NB=[(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.414),(1,-1,1.414),(-1,1,1.414),(-1,-1,1.414)]
def route(a,b):
    G=lambda p:(int((p[0]-GX)/g),int((p[1]-GY)/g))
    s,t=G(a),G(b);D_={s:0};pr={};h=[(0,0,s)]
    while h:
        _,d_,u=heapq.heappop(h)
        if u==t:break
        if d_>D_[u]:continue
        for dx,dy,w in NB:
            v=(u[0]+dx,u[1]+dy)
            if 0<=v[0]<nx and 0<=v[1]<ny:
                nd=d_+w*cl[v[1]][v[0]]
                if nd<D_.get(v,1e18):D_[v]=nd;pr[v]=u;heapq.heappush(h,(nd+math.dist(v,t),nd,v))
    p=[t]
    while p[-1]!=s:p.append(pr[p[-1]])
    for c in p:cl[c[1]][c[0]]=min(cl[c[1]][c[0]],.75)
    pts=[(GX+(i+.5)*g,GY+(j+.5)*g) for i,j in p[::-1]]
    pts=cha(cha(cha(pts[:-1:5]+[pts[-1]])));pts[0]=tuple(a);pts[-1]=tuple(b);return pts
T0_={t['n']:(t['x'],t['y']) for t in d0['towns']}
from shapely.ops import nearest_points
EXT=[(CZ,T0_['Tlomebris']),(CG,T0_['Belmar']),(CZ,T0_['Orma']),(CZ,T0_['Ciudad de Ziltros'])]
INT=[(CZ,CG,0)]
for rg in NOM:
    s_=CEN[SEDE[rg]]
    INT.append((SEDE[rg],min(CIU,key=lambda c:math.dist(s_,CEN[c])),4))
    INT+=[(p,SEDE[rg],4) for p in POB[rg] if p!=SEDE[rg]]
INT+=[('Demtibwaki',CZ,4),('Demtibwaki',CG,4),(SEDE['Peltram'],'Demtibwaki',4),(SEDE['Trukan'],'Demtibwaki',4),('Trupelt',CZ,4),('Dosttrukan',CG,4)]
INTR=[(a,b,c,route(CEN[a],CEN[b])) for a,b,c in INT]
EXTR=[(a,b,route(CEN[a],b)) for a,b in EXT]
vias_=[LineString(r[3]) for r in INTR]+[LineString(r[2]) for r in EXTR]
print('rutas',len(INTR),len(EXTR))
# ---------- manchas urbanas, avenidas, recintos ----------
def semilla(c,r):return Polygon([(c[0]+math.cos(i/12*6.283)*r,c[1]+math.sin(i/12*6.283)*r) for i in range(12)])
TOWNS=[];towns=[];roads=[];areas=[];places=[];plazas=[];sec=[];fr=[]
watU=unary_union(water).buffer(1)
def find(poly,c,w,h,usados,roadU):
    pp=prep(poly)
    for r in range(0,400,4):
        for i in range(max(1,int(r*1.2))):
            a=i/max(1,int(r*1.2))*6.283;x,y=c[0]+r*math.cos(a),c[1]+r*math.sin(a);b=box(x-w/2,y-h/2,x+w/2,y+h/2)
            if pp.contains(b) and not watU.intersects(b) and not roadU.intersects(b) and not any(b.distance(q)<4 for q in usados):return b
for n,t,c,area,rg in specs:
    R_=random.Random(sd(n));rr=math.sqrt(area/math.pi)
    otros=unary_union([p.buffer(8) for p in TOWNS]) if TOWNS else None
    poly=crecer(semilla(c,rr*.42),area,vias_,WM,FM,(bx0,by0),sd(n),veto=otros,limite=terr)
    TOWNS.append(poly)
    towns.append({'n':n,'t':t,'x':round(c[0]),'y':round(c[1]),'r':round(math.sqrt(poly.area/math.pi))})
    calles=[];a0=R_.uniform(0,6.28);k=8 if t=='city' else R_.choice([3,4,4,5,6]) if t=='reg' else R_.choice([2,3,4])
    for i in range(k):
        a=a0+i*6.283/k+R_.uniform(-.2,.2);b=R_.uniform(-.25,.25)
        calles.append(([c,(c[0]+rr*.9*math.cos(a),c[1]+rr*.9*math.sin(a)),(c[0]+rr*2.6*math.cos(a+b),c[1]+rr*2.6*math.sin(a+b))],1.6 if i%2==0 else 1.2,1 if i%2==0 else 2))
    if t=='city' or R_.random()<.5:
        r_=rr*R_.uniform(.35,.55);a1=R_.uniform(0,6.28);arc=6.283 if t=='city' else R_.uniform(2.5,5)
        calles.append(([(c[0]+r_*math.cos(a1+arc*i/30),c[1]+r_*math.sin(a1+arc*i/30)*.85) for i in range(31)],1.1,2))
    for pts,w,cc in calles:
        for l in pl(LineString(cha(pts) if len(pts)<5 else pts).intersection(poly),'LineString'):
            if l.length>6:
                roads.append({'n':'','w':w,'c':cc,'p':[rn(v) for v in l.simplify(.3).coords]});fr.append([roads[-1]['p'],w])
    plazas.append([round(c[0],1),round(c[1],1),6 if t=='city' else 4.5,None])
    roadU=unary_union([LineString(cha(p) if len(p)<5 else p).buffer(w/2+1) for p,w,_ in calles]+[Point(c).buffer(8)])
    usados=[]
    def recinto(nom,tp,w,h,pos,pin=True,k_=''):
        b=find(poly,pos,w,h,usados,roadU)
        if not b:return print('sin recinto',nom)
        usados.append(b);q=b.centroid
        areas.append({'n':nom,'t':tp,'x':round(q.x,1),'y':round(q.y,1),'p':ring(b)})
        if pin:places.append({'n':nom,'x':round(q.x,1),'y':round(q.y,1),'k':k_})
    lug=n.replace('Ciudad de ','')
    if t=='city':
        if n==CZ:recinto('Spardt AuSis','track',28,20,(c[0]+rr*.5,c[1]-rr*.3))
        for m_,(dx_,dy_) in enumerate([(.75,-.6),(-.7,.6)],2):recinto(f'Parque empresarial de {lug}, n.º {m_}','corp',30,22,(c[0]+rr*dx_,c[1]+rr*dy_),False)
        recinto(f'Parque industrial de {lug}, n.º 2','ind',34,24,(c[0]-rr*.8,c[1]+rr*.1),False)
        recinto('Parque de '+lug,'park',26,22,(c[0]-rr*.25,c[1]+rr*.2),False)
        recinto('Parque industrial de '+lug,'ind',34,24,(c[0]+rr*.7,c[1]+rr*.2),False)
        recinto('Parque empresarial de '+lug,'corp',30,22,(c[0]-rr*.6,c[1]-rr*.3),False)
    elif n.rstrip('\u200b') in NOM:recinto('Parque empresarial de '+n,'corp',16,12,(c[0]+rr*.4,c[1]-rr*.2),False);recinto('Parque de '+n,'park',14,11,(c[0]-rr*.2,c[1]+rr*.3),False)
    else:recinto('Parque de '+n,'park',14,11,(c[0]-rr*.2,c[1]+rr*.3),False)
    # manzanas
    free=poly.difference(unary_union([LineString(r['p']).buffer(r['w']/2+.3) for r in roads if poly.distance(Point(r['p'][0]))<5]+[Point(c).buffer(plazas[-1][2]+.5)]))
    kind,w_,h_=('hyb',4.2,7.6) if t=='city' else R_.choice([('garden',5,8),('am',3.8,7),('sub',5,5),('sub',4.5,9),('hyb',5,6)])
    ang=R_.uniform(-.7,.7)
    for p in pl(free.simplify(.4)):
        if p.area>8:
            rs=[ring(p)]+[[rn(v) for v in i.coords][:-1] for i in p.interiors]
            sec.append({'d':''.join('M'+'L'.join(f'{x} {y}' for x,y in r)+'Z' for r in rs),'b':[round(v) for v in p.bounds],'k':kind,'a':round(ang,3),'w':w_,'h':h_})
    print(n,t,round(poly.area))
# autopista entre ciudades y carreteras
urb=unary_union(TOWNS)
for a,b,c,pts in INTR:
    for l in [LineString(pts)] if c==4 else pl(LineString(pts).difference(urb.buffer(-12)),'LineString'):
        if l.length>8:
            nom='' if c==0 else f"Carretera {a.replace('Ciudad de ','')} - {b.replace('Ciudad de ','')}"
            roads.append({'n':nom,'w':1.8 if c==0 else 1.4,'c':c,'p':[rn(v) for v in l.simplify(.6).coords]})
# numeracion sin repetir la de Orma
base_={1:'Avenida ',2:'Bulevar ',0:'Autopista '}
num_={c:max([int(r['n'].split()[1]) for r in d0['roads'] if r['c']==c and re.fullmatch(pre+r'\d+',r['n'])] or [0]) for c,pre in base_.items()}
for r in roads:
    if not r['n'] and r['c'] in base_:num_[r['c']]+=1;r['n']=base_[r['c']]+str(num_[r['c']])
# ---------- ensamblado en formato del mapa y servicios ----------
def path_(p):return ''.join('M'+'L'.join(f'{x:.0f} {y:.0f}' for x,y in list(r.coords)[:-1])+'Z' for r in [p.exterior]+list(p.interiors))
lp=lambda ls:''.join('M'+'L'.join(f'{x:.0f} {y:.0f}' for x,y in l.coords) for l in ls)
LEJOS=[[-90000,-90000],[-89990,-90000],[-89990,-89990]]
d=dict(city=LEJOS,ca=LEJOS,zones=[],metro={'s':{},'l':[]},terr=[rn(v) for v in terr.exterior.coords][:-1],towns=towns,roads=roads,areas=areas,places=places,plazas=plazas,sec=sec,fr=fr,eu=[],
 nat={'water':''.join(map(path_,water)),'wood':''.join(map(path_,wood)),'river':lp(rl_),'stream':lp(sl_)})
_SVC=open('svc.py').read()
def def_(a,b):return _SVC[_SVC.index(a):_SVC.index(b)]
def warp(x,y):return (x,y)
def iwarp(x,y):return (x,y)
exec(def_('def rings','# zona diplomatica'))
DIP=Polygon(LEJOS)
exec(def_("SOFT=('lm'",'# embajadas'))
def pinned(name,i,k):
    q=cells[i][1];c=cells[i][0]
    d['areas'].append({'n':name,'p':q,'t':'lm','x':round(c[0],1),'y':round(c[1],1)})
    d['places'].append({'n':name,'x':round(c[0],1),'y':round(c[1],1),'k':k})
TW={t['n']:t for t in towns}
def sede(nom,tn):
    t=TW[tn];pinned(nom,near((t['x'],t['y']),1)[0],21)
sede('Presidencia del Distrito de Lora',CZ)
for c_ in CIU:sede('Secretaría Metropolitana de '+c_.replace('Ciudad de ',''),c_)
for rg in NOM:sede('Secretaría Regional de '+rg,SEDE[rg])
city=prep(Polygon(LEJOS))
def where(c):
    t=min(towns,key=lambda t:math.dist(c,(t['x'],t['y'])))
    return t['n'] if math.dist(c,(t['x'],t['y']))<t['r']*2.6 else None
grp={}
for i,c in enumerate(cells):
    g_=where(c[0])
    if g_:grp.setdefault(g_,[]).append(i)
pobs=[t['n'] for t in towns if t['t']!='city']
quota={n:(46,20,8,0) for n in CIU}
for n in pobs:quota[n]=(2,1,1,0) if n in SEDE.values() else (1,1,0,0)
svc=[];num={}
for g_,(h,p,b,e) in quota.items():
    for kind,n_ in (('h',h),('p',p),('b',b)):
        for i in spread(grp.get(g_,[]),n_):
            c=cells[i][0];base={'h':'Hospital Público' if R.random()<.6 else 'Hospital Privado','p':'Comisaría','b':'Estación de Bomberos'}[kind]
            key=(base,g_);num[key]=num.get(key,0)+1
            svc.append([kind,f'{base} de {g_} {num[key]}',round(c[0],1),round(c[1],1),cells[i][1]])
exec(def_("NUM={'C.A.'",'region={}'))
NUM['principal']=NUM['reg']=NUM['pob']
def morton(i):
    x,y=(int((v+20000)/4) for v in cells[i][0]);m=0
    for b in range(15):m|=((x>>b)&1)<<(2*b)|((y>>b)&1)<<(2*b+1)
    return m
NIV=['de Preparación Escolar','de Educación Básica','de Educación Preparatoria','de Educación Superior','de Educación Universal']
ed=[];num={}
for t in towns:
    g_=t['n']
    if t['t']=='city':L_=[(x,g_) for x in lista(NUM['principal'])]
    else:
        L_=[]
        if g_ in SEDE.values():L_+=[(x,g_) for x in lista(NUM['reg'])]
        if t['t']=='pob':
            rg=next(r for r,ps in POB.items() if g_ in ps);L_+=[(x,g_ if rg!=g_.rstrip('\u200b') else 'el Poblado de '+g_.rstrip('\u200b')) for x in lista(NUM['pob'])]
    R.shuffle(L_);nb=len(L_)
    pool=sorted((i for i in grp.get(g_,[]) if i not in taken),key=morton)
    assert len(pool)>=nb,(g_,len(pool),nb)
    step=len(pool)/nb;sel_=[pool[int(k*step+R.random()*step*.8)] for k in range(nb)];taken.update(sel_)
    for ((lv,v),lugar),i in zip(L_,sel_):
        nom=' '.join(x for x in ['Instituto',v,NIV[lv],'de',lugar] if x);num[nom]=num.get(nom,0)+1
        ed.append([cells[i][1],[[lv,f'{nom}, n.º {num[nom]}']]])
    print(g_,nb,'institutos en manzanas de',len(pool))
d['ed']=ed;d['svc']=svc
gob={'x':-90000,'y':-90000}
poi_=open('poi.py').read().replace("col={'C.A.':0,'Orma':1,'Gormeros':2,'Seneca':2}","col={'C.A.':0,'Orma':1,'Nalbiros':2,'Vortelas':2}").replace("(140,50,8,0,0)","(140,50,110,25,8)").replace("(60,30,6,2,1)","(60,30,14,4,1)")
import random
exec(poi_)
# sede central del BON (familia Gozul d'Abaria): un edificio de oficinas del centro de Nalbiros
of_=[x for x in d['poi'] if x[0]=='Edificio de oficinas']
b_=min(of_,key=lambda x:math.dist((x[2],x[3]),CEN[CZ]));b_[0]='Banco';b_[1]='Bank Or Natsion (BON), sede central'
exec(open('calles.py').read())
# ---------- red de rutas y campo ----------
_wa=unary_union(water).buffer(0);_wd=unary_union(wood).buffer(0);_city=Polygon(LEJOS);_PKS=Polygon();_urb=urb
def _ln(g):return pl(g,'LineString')
tubo=unary_union(TOWNS)
rv=[LineString([tuple(map(float,q.split())) for q in r.strip('M').split('L')]) for r in re.findall(r'M[^M]+',d['nat']['stream']) if 'L' in r]
d['nat']['stream']=lp([q for l in rv for q in pl(l.difference(tubo.difference(_wd)),'LineString')])
r_=open('rutas.py').read()
r_=r_[:r_.index('from shapely.ops import nearest_points')]+r_[r_.index('# accesos visibles'):]
exec(r_)
d['regs']=[{'n':'Región de '+n,'p':ring(p.difference(unary_union([Point(CEN[c]).buffer(330) for c in CIU])) if False else p)} for n,p in REG.items()]
d['regs']+=[{'n':c if c.startswith('Ciudad') else 'Ciudad de '+c,'p':ring(big_(Point(CEN[c]).buffer(360,8).intersection(terr)))} for c in CIU]
regl=[]
ps_=list(REG.values())
for i in range(len(ps_)):
    for j in range(i+1,len(ps_)):
        l=ps_[i].boundary.intersection(ps_[j].buffer(3))
        for q in pl(linemerge(pl(l,'LineString')) if pl(l,'LineString') else l,'LineString'):
            if q.length>80:regl.append([[round(a),round(b)] for a,b in q.simplify(8).coords])
d['regl']=regl+[[[round(a),round(b)] for a,b in Point(CEN[c]).buffer(360,8).exterior.intersection(terr).coords] for c in CIU if Point(CEN[c]).buffer(360,8).exterior.intersection(terr).geom_type=='LineString']
HA_=int(round(terr.area/1600*8.8,-3))
f_=open('farm.py').read().replace('400000/.0625',str(HA_)+'/.0625').replace('400 000 ha (usuario, 27.12)','proporcional al territorio')
poi_n=len(d['poi'])
exec(f_)
json.dump(d,open('data_lora.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump({'ext':[[a,b if isinstance(b,str) else list(b),[rn(v) for v in p]] for a,b,p in EXTR],'box':[bx0,by0,bx1,by1]},open('lora_ext.json','w'))
print('Lora listo: sec',len(d['sec']),'vias',len(d['roads']),'sitios',len(d['poi']),'institutos',len(d['ed']))
