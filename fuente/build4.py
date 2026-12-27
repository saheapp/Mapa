from shapely.geometry import MultiPoint
from shapely.ops import unary_union,nearest_points
from shapely.prepared import prep
_src=open('build2.py').read()
exec(_src[:_src.index('# ---------- ciudades')])
_snap={k:globals()[k] for k in ['g','GX','GY','nx','ny','own','chains','cha','mis','il','west','N','terr'] if k in globals()}
rng=random.Random(2026)
rn=lambda p:[round(float(p[0]),1),round(float(p[1]),1)]
L=LineString
def curva(p,n=10):
    p=[tuple(v) for v in p];q=[p[0]]+p+[p[-1]];o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for j in range(n):
            t=j/n;o.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in(0,1)))
    return o+[p[-1]]
def pl(g,t='Polygon'):
    if g.is_empty:return []
    if g.geom_type==t:return [g]
    return [q for h in getattr(g,'geoms',[]) for q in pl(h,t)]
ring=lambda p:[rn(c) for c in p.exterior.coords][:-1]
rings=lambda p:[ring(p)]+[[rn(c) for c in i.coords][:-1] for i in p.interiors]
ST=D['metro']['s'];old={p['n']:(p['x'],p['y']) for p in D['places']};oa={a['n']:(a['x'],a['y']) for a in D['areas']}
zones=D['zones'];Z={z['n']:Polygon(z['p']).buffer(0) for z in zones}
# ---------- expansion organica (usuario, 27.12) ----------
from organico import crecer
caT=Polygon([A2(p) for p in _O['ca']]).buffer(0)
vias_=[L([A2(p) for p in q]) for q in list(minor)+list(maj)+[route((1,0),C[n]) for n in C]]
ORG=(bx0,by0)
city0=city
# nucleo que se conserva: lineas de metro y sitios ya ubicados; el borde vuelve a crecer disparejo
_fijo=[L([D['metro']['s'][n] for n in ln]).buffer(45) for ln in D['metro']['l']]+[Point(p['x'],p['y']).buffer(70) for p in D['places']+D['areas']]
_nuc=unary_union([city0.buffer(-170),unary_union(_fijo).intersection(city0)])
_nuc=max(getattr(_nuc,'geoms',[_nuc]),key=lambda p:p.area)
city=crecer(_nuc,city0.area*1.04,vias_,WM,FM,ORG,71,limite=caT.buffer(-22).union(_nuc),s=8.0)
city=max(getattr(city,'geoms',[city]),key=lambda p:p.area)
D['city']=[rn(c) for c in city.exterior.coords][:-1]
# las zonas nuevas se asignan al subdistrito mas cercano
def repartir(total,paso):
    g=dict(Z);resto=total.difference(unary_union(list(g.values())))
    k=paso
    for _ in range(60):
        for n in g:
            a=g[n].buffer(k).intersection(total).difference(unary_union([g[m] for m in g if m!=n]))
            g[n]=unary_union([g[n],a]).buffer(0)
        if total.difference(unary_union(list(g.values()))).area<200:break
        k*=1.25
    return {n:max(getattr(v,'geoms',[v]),key=lambda p:p.area) for n,v in g.items()}
Z=repartir(city,12)
for z in zones:z['p']=[rn(c) for c in Z[z['n']].simplify(.5).exterior.coords][:-1]
Zt=repartir(caT.union(city),20)
ZT=[dict(z,p=[rn(c) for c in Zt[z['n']].simplify(2).exterior.coords][:-1]) for z in zones]
print('C.A. urbana',round(city0.area),'->',round(city.area),'territorio',round(caT.area))
def semilla(c,r):return Polygon([(c[0]+math.cos(i/12*6.283)*r,c[1]+math.sin(i/12*6.283)*r) for i in range(12)])
def mancha(base_,c,vias,seed,extra=()):
    nucleo=unary_union([semilla(c,math.sqrt(base_.area/math.pi)*.38),*extra])
    otros=unary_union([t[1].buffer(6) for t in TOWNS]+[caT.union(city).buffer(12)]) if True else None
    return crecer(nucleo,base_.area*1.08,vias_+vias,WM,FM,ORG,seed,veto=otros)
waterU=unary_union(water).buffer(0);WB=waterU.buffer(.6)
HARD=[];ROADS=[];PARCELS=[];AREAS=[];PLACES=[];PLAZAS=[];EU=[];SEC=[]
def road(pts,w,c,name=None):ROADS.append([L(pts),w,c,name])
def plaza(p,r,n=None):PLAZAS.append([round(p[0],1),round(p[1],1),r,n])
def area(name,poly,t,pin=False,k=''):
    c=poly.representative_point() if not poly.contains(poly.centroid) else poly.centroid
    AREAS.append({'n':name,'t':t,'x':round(c.x,1),'y':round(c.y,1),'p':ring(poly)});PARCELS.append(poly)
    if t in('pal','air','port','stad','track','arena','pool') or name.startswith(('Casa de Gobierno','Jardín de los')):HARD.append(poly)
    if pin:PLACES.append({'n':name,'x':round(c.x,1),'y':round(c.y,1),'k':k})
def find(poly,pos,w,h,avoid,maxr=300):
    pp=prep(poly)
    for r in range(0,maxr,4):
        for i in range(max(1,int(r*1.6))):
            a=i/max(1,int(r*1.6))*6.283;x,y=pos[0]+r*math.cos(a),pos[1]+r*math.sin(a)
            b=box(x-w/2,y-h/2,x+w/2,y+h/2)
            if pp.contains(b) and not avoid.intersects(b) and not any(b.distance(p)<3 for p in PARCELS):return (x,y)
    return None
def add(name,pos,w,h,t,pin=True,k='',poly=None,avoid=None):
    c=find(poly or city,pos,w,h,avoid if avoid is not None else WB)
    if not c:print('sin sitio',name);return None
    area(name,box(c[0]-w/2,c[1]-h/2,c[0]+w/2,c[1]+h/2),t,pin,k);return c
# ================= casco antiguo de Anegodra (maqueta aprobada) =================
best=None
for dx in range(-30,121,6):
    for dy in range(-120,31,6):
        cx_,cy_=535+dx,667+dy
        env=box(cx_-62,cy_-20,cx_+66,cy_+130)
        if not Z['Anegodra'].contains(Point(cx_,cy_)) or not city.contains(env):continue
        if env.intersection(Z['Anegodra']).area<env.area*.75:continue
        sc=env.intersection(WB).area*1.0+box(cx_-13,cy_-13,cx_+13,cy_+13).intersection(WB).area*60+math.hypot(dx,dy)*3
        if not best or sc<best[0]:best=(sc,cx_,cy_)
_,PX,PY=best
T=lambda x,y:(PX+(x-2050)/25,PY+(y-1250)/25)
TL=lambda p:[T(*v) for v in p]
print('palacios',PX,PY,'agua en casco',round(box(PX-62,PY-20,PX+66,PY+130).intersection(WB).area))
core=Polygon(TL(curva([(690,1800),(1150,1780),(1800,1850),(2500,1880),(3050,2200),(3150,2800),(2950,3400),(2300,3700),(1500,3650),(950,3300),(620,2900),(690,1800)]))).buffer(0)
for nm,x,y in [('Palacio de Primavera',1875,1075),('Palacio de Verano',2225,1075),('Palacio de Otoño',1875,1425),('Palacio de Invierno',2225,1425)]:
    cx_,cy_=T(x,y);area(nm,box(cx_-6,cy_-6,cx_+6,cy_+6),'pal',True,2)
x,y=T(2050,3060);area('Casa de Gobierno',box(x-6,y-4.3,x+6,y+4.3),'lm',True)
for s in (-1,1):
    cx_,cy_=T(2050+s*150,1715);area('Jardín de los palacios',box(cx_-4.6,cy_-3.6,cx_+4.6,cy_+3.6),'park')
for a,w in [(([(2050,1600),(2050,2600)]),2.1),([(2050,300),(2050,900)],1.5),([(2050,3200),(2050,4100)],1.5),([(500,2750),(3500,2750)],1.5),
    ([(600,1250),(1700,1250)],1.3),([(2400,1250),(3500,1250)],1.3),([(2050,2750),(800,1630)],1.3),([(2050,2750),(3400,1690)],1.3),([(2050,2750),(900,3840)],1.2),([(2050,2750),(3350,3870)],1.2)]:
    road(TL(a),w,1)
road(list(core.exterior.coords),1.8,1,'Ronda de Anegodra')
box_=box(*T(1700,900),*T(2400,1600));road(list(box_.exterior.coords),1.2,3);road(TL([(2050,900),(2050,1600)]),.9,3);road(TL([(1700,1250),(2400,1250)]),.9,3)
for p,r in [((2050,2750),6.8),((2050,1850),3.8),((2050,3690),3.4),((3120,2750),3.2),((1160,3480),2.6),((1020,1830),2.6)]:
    plaza(T(*p),r,'Plaza de Gobierno' if p==(2050,2750) else None)
# ================= arterias de la Ciudad Autonoma =================
core_b=core.buffer(-.4)
def clipr(pts,w,c,name=None):
    for g in pl(L(pts).intersection(city).difference(core_b).difference(box_.buffer(-.3)),'LineString'):
        if g.length>8:ROADS.append([g,w,c,name])
for p in [[T(2050,300),(560,470),(596,366)],[T(2050,4100),(560,900),ST['Plaz Orsolt'],ST['Poribel']],
 [T(3500,2750),ST['Maarhuus'],ST['Banco Nacional'],(1070,900),ST['Or Univers'],ST['Campus Morgant'],(1900,1000)],
 [T(3500,1250),(760,615),(940,560),(1130,470),ST['Pristik'],ST['Blunkam Pristik'],(1900,420)],
 [ST['Poribel'],(1000,1150),ST['Nolvareth'],(1500,1300),(1880,1290)],[ST['Poribel'],(820,1300),ST['Hegopalat'],(960,1690)],
 [ST['Banco Nacional'],ST['Institut Kultuurt'],ST['Pristik'],(1550,500),(1750,520)],
 [ST['Nolvareth'],(1290,1050),ST['Or Univers'],(1330,720),ST['Pristik'],ST['Ismaren Port'],(1100,240)],
 [ST['Hegopalat'],(1080,1400),ST['Nolvareth']],[T(3350,3870),(700,900),ST['Banco Nacional']],
 [ST['Banco Nacional'],(930,700),(950,520),(930,230)],[(580,330),(470,520),(430,800),(450,1050),(540,1300),(700,1580)],
 [ST['Nolvareth'],(1420,1480),(1420,1660)],[(1750,520),(1770,760),ST['Campus Morgant'],(1600,1200),(1500,1300)]]:
    clipr(curva(p),2.0,1)
for i,ln in enumerate(D['metro']['l']):
    base_=L([ST[n] for n in ln]).simplify(38)
    clipr(curva(list(base_.coords),8),1.2,2)
for n in ['Poribel','Banco Nacional','Or Univers','Institut Kultuurt','Pristik','Plaz Orsolt','Maarhuus','Nolvareth','Hegopalat','Ismaren Port','Campus Morgant','Douttinmuseum']:
    if not core.contains(Point(ST[n])):plaza(ST[n],5.2)
# plazas de barrio unidas por bulevares curvos (hibrido aprobado)
hubs=[tuple(ST[n]) for n in ['Poribel','Banco Nacional','Or Univers','Institut Kultuurt','Pristik','Plaz Orsolt','Maarhuus','Nolvareth','Hegopalat','Ismaren Port','Campus Morgant','Douttinmuseum','Vliegport Anegodra','Blunkam Pristik']]
q_=random.Random(31);nbh=[]
for _ in range(6000):
    p=(q_.uniform(*city.bounds[::2]),q_.uniform(*city.bounds[1::2]))
    if city.buffer(-45).contains(Point(p)) and core.distance(Point(p))>55 and WB.distance(Point(p))>9 and all(math.dist(p,o)>155 for o in hubs+nbh):nbh.append(p)
done=set()
for p in nbh:
    plaza(p,4.2)
    near_=sorted([o for o in hubs+nbh if o!=p],key=lambda o:math.dist(o,p));k_=0;angs=[]
    for o in near_:
        a=math.atan2(o[1]-p[1],o[0]-p[0])
        if math.dist(o,p)>290 or k_>=3:break
        if any(abs(math.remainder(a-b,6.283))<1.1 for b in angs):continue
        angs.append(a);k_+=1
        key=frozenset((p,o))
        if key in done:continue
        done.add(key);b_=q_.uniform(-.13,.13)
        m=((p[0]+o[0])/2-(o[1]-p[1])*b_,(p[1]+o[1])/2+(o[0]-p[0])*b_)
        clipr(curva([p,m,o]),1.2,2)
print('plazas de barrio',len(nbh))
# ---- edificios y recintos segun el subdistrito
add('Bolsa Nacional',old['Bolsa Nacional'],9,8,'lm');add('Natsionbank',old['Natsionbank'],9,8,'lm')
add('Instituto Literario Sten',old['Instituto Literario Sten'],11,9,'lm');add('Instituto Cultural Universal',old['Instituto Cultural Universal'],11,9,'lm')
add('Museo Douttin',old['Museo Douttin'],10,8,'lm');add('Dansblau',old['Dansblau'],9,8,'lm');add('Dansrot',old['Dansrot'],9,8,'lm')
add('Universidad de Or',old['Universidad de Or'],52,40,'uni',k=7)
add('Spardt Haelas',old['Spardt Haelas'],22,18,'stad');add('Spardt fon Ogsyn',old['Spardt fon Ogsyn'],24,20,'track');add('Pisokma Oor',old['Pisokma Oor'],15,13,'arena')
SMB=(SM>0)
def airport(name,pos,w,h,poly,k=15):
    pp=prep(poly)
    for r in range(0,400,5):
        for i in range(max(1,r)):
            a=i/max(1,r)*6.283;x,y=pos[0]+r*math.cos(a),pos[1]+r*math.sin(a);b=box(x-w/2,y-h/2,x+w/2,y+h/2)
            if pp.contains(b) and not any(b.distance(p)<4 for p in PARCELS) and not SMB[int(y-h/2-by0):int(y+h/2-by0),int(x-w/2-bx0):int(x+w/2-bx0)].any():
                area(name,b,'air',True,k);return (x,y)
    print('sin aeropuerto',name)
ia=airport('Aeropuerto Internacional',old['Aeropuerto Internacional'],120,66,city)
ea=airport('Aeropuerto Ejecutivo de Anegodra',old['Aeropuerto Ejecutivo de Anegodra'],60,30,city,3)
# puerto sobre el Ulmaetrun
def wide(x,y):
    while x>-800 and not all(at(WM,x-d,y) for d in range(0,13,2)):x-=1
    return x
cand=[]
for y in range(620,1000,4):
    bs=[wide(520,y+d) for d in range(-22,23,4)]
    if min(bs)>-800 and max(bs)-min(bs)<=12:cand.append((abs(y-745),max(bs),y))
_,px0,py0=min(cand)
area('Puerto fluvial',box(px0+2,py0-22,px0+19,py0+22),'port',True,16)
piers=[[[round(px0+2,1),y],[round(wide(px0,y)-6,1),y]] for y in (py0-16,py0-5,py0+5,py0+16)];quay=[[px0+1,py0-20],[px0+1,py0+20]]
for i,(p,w,h) in enumerate([((1700,1100),14,11),((640,1030),16,12),((1050,330),18,14),((1500,720),13,11),((1150,1500),20,15),((620,480),12,10),((1780,650),12,10),((1300,1350),14,11),((860,780),12,9),((1500,1100),13,10),((420,900),14,30)]):
    add(f'Parque {i+1}',p,w*1.6,h*1.6,'park',False)
cnt={}
def campus(kind,pos,w,h,poly,town=None):
    c=find(poly,pos,w,h,WB)
    if not c:return
    cnt[kind]=cnt.get(kind,0)+1
    nm=('Parque empresarial ' if kind=='corp' else 'Parque industrial ')+(town or str(cnt[kind]))
    area(nm,box(c[0]-w/2,c[1]-h/2,c[0]+w/2,c[1]+h/2),kind)
# Nunvett: manufactura y logistica; Kollebona: ensamblaje, aeroespacial, farmaceutica y centros de datos
for p in [(ia[0]-20,ia[1]+80),(1550,650),(1820,620)]:campus('ind',p,44,30,Z['Nunvett'].intersection(city))
for k_,p in [('ind',(1550,1450)),('corp',(1200,1350)),('ind',(700,1420)),('corp',(1700,1200)),('corp',(1050,1620))]:campus(k_,p,44,30,Z['Kollebona'].intersection(city))
campus('corp',(860,1150),24,18,Z['Poribel'])
# ================= Distrito de Orma =================
import zlib
def _sd(n):return zlib.crc32(str(n).encode())
def blob(c,rx,ry,seed,ang=0):
    q=random.Random(seed)
    p=Polygon([(c[0]+math.cos(i/22*6.283)*rx*q.uniform(.85,1.15),c[1]+math.sin(i/22*6.283)*ry*q.uniform(.85,1.15)) for i in range(22)])
    return shapely.affinity.rotate(p,ang,origin=c)
def circ(c,r,a0=0,a1=360):return [(c[0]+r*math.cos(math.radians(a)),c[1]+r*math.sin(math.radians(a))) for a in range(a0,a1+1,6)]
def ray(c,a,r):return [c,(c[0]+r*math.cos(math.radians(a)),c[1]+r*math.sin(math.radians(a)))]
import shapely.affinity
TOWNS=[];TINFO=[]
def town(name,t,poly,c,kind,ang,bw,bh):
    TOWNS.append((name,poly,c,kind,ang,bw,bh));TINFO.append({'n':name,'t':t,'x':round(c[0]),'y':round(c[1]),'r':round(math.sqrt(poly.area/math.pi))})
def troad(poly,pts,w,c,name=None):
    for g in pl(L(pts).intersection(poly),'LineString'):
        if g.length>4:ROADS.append([g,w,c,name])
def eu_blocks(free,size,seed):
    q=random.Random(seed)
    def obb(p):
        c=list(p.minimum_rotated_rectangle.exterior.coords)
        e=max([(math.dist(c[i],c[i+1]),c[i],c[i+1]) for i in range(2)]);return math.atan2(e[2][1]-e[1][1],e[2][0]-e[1][0])
    def rec(p,d):
        a=obb(p);o=p.minimum_rotated_rectangle.centroid
        r=shapely.affinity.rotate(p,-a,origin=o,use_radians=True);x0,y0,x1,y1=r.bounds
        if p.area<q.uniform(*size) or x1-x0<4.6:
            inner=p.buffer(-.9,join_style=2)
            EU.append([ring(p),ring(max(pl(inner),key=lambda g:g.area)) if pl(inner) else []]);return
        x=x0+(x1-x0)*q.uniform(.38,.62);t=(y1-y0)*math.tan(q.uniform(-.09,.09))
        cut=shapely.affinity.rotate(L([(x-t,y0-9),(x+t,y1+9)]),a,origin=o,use_radians=True)
        for g in pl(p.difference(cut.buffer((.7 if d<2 else .45)/2,cap_style=2))):
            if g.area>2:rec(g,d+1)
    for s in pl(free):
        for g in pl(s.simplify(.3)):
            if g.area>4:rec(g,0)
ARENA=lambda n,pos,poly,t,w,h:add(n,pos,w,h,t,t!='park','',poly)
# Orma: capital estatal (Plaz 19 Janah, metro propio)
oc=A2(C['Orma']);orma=blob(oc,250,190,'orma').difference(city.buffer(10))
sc=.28;M_=lambda x,y:(oc[0]+(x-1023)*sc,oc[1]+(y-867)*sc)
OL=[['Fraujgain:145,1164','Bideir:258,1052','Fiorela:370,939','Hegyag:488,834','Alderar:624,752','Erdibai:762,675','Astrum:918,647','Fagerpiala Fascoga:1076,625','Plaz 19 Janah:1233,605','Nornhaims:1388,636','Limenel:1544,667','Loreut:1696,707','Pyrel:1802,824','Thralern:1902,946'],
['Nahtseth:1233,215','Hlebilion Nort:1233,345','Orserd:1233,475','Plaz 19 Janah:1233,605','Mendiag:1225,705','Gainar:1218,806','Urrais:1210,907','Eldut:1202,1010','Stainum:1195,1137','Orbanet:1187,1265','Oihaneth:1179,1393','Aiwul:1171,1521'],
['Harriel:192,1506','Haimsors:365,1435','Wuncet:539,1363','Sunusora:709,1283','Stainond:874,1191','Hergenfen:1037,1100','Eldut:1202,1010','Landen:1389,975','Petrair:1576,968','Retnahts:1739,1065','Argiul:1902,1164']]
MS={};MLN=[]
for ln in OL:
    ids=[]
    for s in ln:
        n,xy=s.split(':');x,y=map(float,xy.split(','));MS[n+'|O']=[round(v,1) for v in M_(x,y)];ids.append(n+'|O')
    MLN.append(ids)
pj=MS['Plaz 19 Janah|O']
_rad=[L(curva([pj,ray(tuple(pj),a,120)[1],ray(tuple(pj),a,290)[1]])) for a in range(0,360,45)]
_met=[L([MS[n] for n in ln]) for ln in MLN]
orma=mancha(orma,oc,_rad,_sd('orma'),[l.buffer(20) for l in _met]+[semilla(tuple(pj),60)])
ocore=Polygon(circ(tuple(pj),52))
for a in range(0,360,45):troad(orma,curva([pj,ray(tuple(pj),a+rng.uniform(-6,6),120)[1],ray(tuple(pj),a+rng.uniform(-14,14),330)[1]]),1.6 if a%90==0 else 1.2,1 if a%90==0 else 2)
troad(orma,circ(tuple(pj),52),1.6,1,'Ronda de Orma');troad(orma,circ(tuple(pj),118,10,200),1.1,2)
for ln in MLN[::2]:troad(orma,curva(list(L([MS[n] for n in ln]).simplify(14).coords)),1.1,2)
plaza(pj,6,'Plaz 19 Janah')
ARENA('Instituto Gubernamental Universal de Or',(oc[0]-140,oc[1]-110),orma,'uni',34,26)
ARENA('Pisokma Mitropolit fon Orma',(oc[0]-90,oc[1]+80),orma,'arena',17,15)
ARENA('Or Toonhuis',(pj[0]+28,pj[1]+26),orma,'lm',11,9)
ARENA('Museo Nacional Rodimesk',(oc[0]+150,oc[1]+90),orma,'lm',14,9)
ARENA('Parque de Orma',(oc[0]-120,oc[1]-50),orma,'park',30,24)
campus('corp',(oc[0]+120,oc[1]+30),30,22,orma,'de Orma');campus('ind',(oc[0]-160,oc[1]+40),34,24,orma,'de Orma')
airport('Aeropuerto de Orma',(oc[0]+340,oc[1]+90),64,34,box(*[oc[0]+150,oc[1]-300,oc[0]+700,oc[1]+400]).difference(orma.buffer(10)).difference(city),3)
town('Orma','city',orma,oc,'hyb',0,4.2,7.4)
eu_blocks(orma.intersection(ocore).difference(unary_union([l.buffer(w/2+.3) for l,w,c,n in ROADS if l.distance(Point(pj))<60]+PARCELS+[Point(pj).buffer(6.5)])),(14,28),5)
ocore_=orma.intersection(ocore)
# Gormeros: reticula americana girada, industria y complejo acuatico
gc=A2(C['Gormeros']);g_=mancha(blob(gc,170,130,'gormeros',20),gc,[L(ray(gc,a,230)) for a in(20,200,115,285)],_sd('gormeros'))
a=20
for d in (-60,0,60):troad(g_,[(gc[0]-260*math.cos(math.radians(a))-d*math.sin(math.radians(a)),gc[1]-260*math.sin(math.radians(a))+d*math.cos(math.radians(a))),(gc[0]+260*math.cos(math.radians(a))-d*math.sin(math.radians(a)),gc[1]+260*math.sin(math.radians(a))+d*math.cos(math.radians(a)))],1.6 if d==0 else 1.1,1 if d==0 else 2)
troad(g_,[(gc[0]+95,gc[1]-200),(gc[0]-75,gc[1]+200)],1.3,2);troad(g_,[(gc[0]-90,gc[1]-200),(gc[0]-20,gc[1]+200)],1.3,2)
ARENA('Spardt Krolm',(gc[0]-50,gc[1]-45),g_,'pool',20,16);ARENA('Parque de Gormeros',(gc[0]+40,gc[1]+30),g_,'park',26,20)
campus('ind',(gc[0]+100,gc[1]+40),44,30,g_,'de Gormeros');campus('ind',(gc[0]+70,gc[1]-50),34,24,g_,'de Gormeros II')
plaza(gc,5);town('Gormeros','city',g_,gc,'hyb',math.radians(a),4,8)
# Seneca: ciudad jardin concentrica, parque empresarial y estadio de futbol
sc_=A2(C['Seneca']);s_=mancha(blob(sc_,165,150,'seneca'),sc_,[L(ray(sc_,a,230)) for a in range(15,375,60)],_sd('seneca'))
for r,w,c in [(34,1.5,1),(70,1.1,2),(112,1.1,2)]:troad(s_,circ(sc_,r),w,c)
for a in range(15,375,60):troad(s_,ray(sc_,a,240),1.5,1)
plaza(sc_,9)
ARENA('Spardt Broon',(sc_[0]+80,sc_[1]-55),s_,'stad',22,18);ARENA('Parque de Seneca',(sc_[0]-30,sc_[1]+40),s_,'park',24,22)
campus('corp',(sc_[0]-90,sc_[1]-30),40,28,s_,'de Seneca')
town('Seneca','city',s_,sc_,'garden',0,5.4,9)
# cabeceras de region y poblados: cada uno distinto
for i,(n,(c,ps,xy)) in enumerate(R.items()):
    cc=A2(c)
    if i==0:
        p=mancha(blob(cc,100,80,n),cc,[],_sd(n));troad(p,[(cc[0]-200,cc[1]),(cc[0]+200,cc[1])],1.4,1);troad(p,[(cc[0],cc[1]-200),(cc[0],cc[1]+200)],1.4,1);k_,an,w,h='hyb',0,5,5
    elif i==1:
        p=mancha(blob(cc,90,90,n),cc,[],_sd(n))
        for a in range(0,360,60):troad(p,ray(cc,a,150),1.1,2)
        troad(p,circ(cc,30),1,2);troad(p,circ(cc,58),1,2);k_,an,w,h='garden',.5,4.5,7
    elif i==2:
        p=mancha(blob(cc,135,52,n,-18),cc,[],_sd(n));ux,uy=math.cos(math.radians(-18)),math.sin(math.radians(-18))
        troad(p,curva([(cc[0]-180*ux,cc[1]-180*uy),(cc[0],cc[1]+8),(cc[0]+180*ux,cc[1]+180*uy)]),1.8,1);k_,an,w,h='am',math.radians(-18),3.6,8
    else:
        p=mancha(blob(cc,100,85,n),cc,[],_sd(n))
        for r,a0,a1 in [(30,0,360),(55,180,360),(62,0,150)]:troad(p,circ(cc,r,a0,a1),1.1,2)
        troad(p,curva([(cc[0]-170,cc[1]+30),(cc[0]-30,cc[1]+5),(cc[0]+40,cc[1]-20),(cc[0]+170,cc[1]-10)]),1.4,1);k_,an,w,h='garden',-.3,5,8
    plaza(cc,4.5);q=find(p,(cc[0]-20,cc[1]+22),13,10,WB)
    if q:area('Parque de '+n,box(q[0]-6.5,q[1]-5,q[0]+6.5,q[1]+5),'park')
    town(n,'reg',p,cc,k_,an,w,h)
    for j,(pn,pq) in enumerate(zip(ps,xy)):
        pc_=A2(pq);v=(i*2+j)%4;_f=2.3 if pn=='Tlemorchal' else 1.7
        if v==0:p=mancha(shapely.affinity.scale(blob(pc_,70,26,pn,25),_f,_f,origin=tuple(pc_)),pc_,[],_sd(pn));troad(p,[(pc_[0]-90,pc_[1]-42),(pc_[0]+90,pc_[1]+42)],1.3,1);k_,an,w,h='sub',.44,4,7
        elif v==1:p=mancha(shapely.affinity.scale(blob(pc_,48,48,pn),_f,_f,origin=tuple(pc_)),pc_,[],_sd(pn));troad(p,[(pc_[0]-90,pc_[1]),(pc_[0]+90,pc_[1])],1.2,1);troad(p,[(pc_[0],pc_[1]-90),(pc_[0],pc_[1]+90)],1.2,1);k_,an,w,h='sub',0,5,5
        elif v==2:p=mancha(shapely.affinity.scale(blob(pc_,55,45,pn),_f,_f,origin=tuple(pc_)),pc_,[],_sd(pn));troad(p,circ(pc_,16),1,2);troad(p,[(pc_[0]-90,pc_[1]+16),(pc_[0]+90,pc_[1]+16)],1.2,1);plaza(pc_,7);k_,an,w,h='sub',-.2,6,6
        else:p=mancha(shapely.affinity.scale(blob(pc_,52,40,pn,-35),_f,_f,origin=tuple(pc_)),pc_,[],_sd(pn));troad(p,curva([(pc_[0]-80,pc_[1]-25),(pc_[0],pc_[1]+6),(pc_[0]+80,pc_[1]+2)]),1.2,1);k_,an,w,h='sub',-.6,4.5,9
        print('poblado',pn,round(p.area))
        town(pn,'pob',p,pc_,k_,an,w,h)
# ================= carreteras y autopistas =================
towns_u=unary_union([t[1] for t in TOWNS]);urban=unary_union([city,towns_u])
def netpts(poly):
    out=[]
    for l,w,c,n in ROADS:
        if c<=2 and l.intersects(poly):
            out+=[l.interpolate(d) for d in np.arange(0,l.length,6)]+[Point(l.coords[-1])]
    return [p for p in out if poly.buffer(1).contains(p)]
polys=[city]+[t[1] for t in TOWNS];nets=[netpts(p) for p in polys]
def extern(pts,c,w):
    l=L([A2(p) for p in pts])
    for g in pl(l.difference(urban),'LineString'):
        if g.length<4:continue
        cs=list(g.simplify(1.5).coords)
        for end in (0,-1):
            p=Point(cs[end])
            for poly,net in zip(polys,nets):
                if net and poly.distance(p)<2:
                    q=min(net,key=p.distance)
                    if end==0:cs=[(q.x,q.y)]+cs
                    else:cs=cs+[(q.x,q.y)]
                    break
        ROADS.append([L(cs),w,c,None])
for p in minor:extern(p,4,.9)
for p in maj+[route((1,0),C[n]) for n in C]:extern(p,0,1.8)
pt=(px0+19,py0);road([pt,min(nets[0],key=Point(pt).distance).coords[0]],1.2,2)
for p in [ia,ea,(AREAS[[a['n'] for a in AREAS].index('Aeropuerto de Orma')]['x'],AREAS[[a['n'] for a in AREAS].index('Aeropuerto de Orma')]['y'])]:
    net=nets[0] if city.contains(Point(p)) else nets[1];q=min(net,key=Point(p).distance);road([p,q.coords[0]],1.5,1)
maglev=[rn(v) for v in curva([ia,(1500,640),(1100,880),ST['Poribel']],12)]
# ================= recortes, sectores, grafo =================
# bosques: contorno suave, calle de borde que lo sigue y senderos dentro
def chaikin(c,n=3):
    c=list(c)[:-1]
    for _ in range(n):
        c=[q for a,b in zip(c,c[1:]+c[:1]) for q in ((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]
    return c
WG=unary_union(list(wood)).buffer(4).buffer(-7).buffer(3)
wood=[]
for p in pl(WG):
    if p.area<150:continue
    p=p.simplify(1.5)
    q=Polygon(chaikin(p.exterior.coords),[chaikin(r.coords) for r in p.interiors if Polygon(r).area>40]).buffer(0)
    wood+=pl(q)
wsolid=unary_union(wood)
borde=wsolid.buffer(.9)
for p in pl(borde):
    for r in [p.exterior]+list(p.interiors):
        g=LineString(r.coords).intersection(urban).difference(unary_union([core.buffer(2),WB.difference(wsolid.buffer(3))]+[h.buffer(1.4) for h in HARD]))
        for l in pl(g,'LineString'):
            if l.length>8:ROADS.append([l.simplify(.15),.9,3,None])
q_=random.Random(31);TR=[]
for p in wood:
    if p.area<1200 or not urban.intersects(p):continue
    ex_=p.exterior
    for n in range(max(1,min(4,int(p.area//6000)))):
        t=q_.random();a=ex_.interpolate(t,normalized=True).coords[0];b=ex_.interpolate((t+q_.uniform(.35,.65))%1,normalized=True).coords[0]
        dx,dy=b[0]-a[0],b[1]-a[1];d_=math.hypot(dx,dy) or 1;m=max(2,int(d_//3));f=q_.uniform(2,6);ph=q_.uniform(0,6.28)
        pts=[(a[0]+dx*k/m-dy/d_*f*math.sin(k/m*9+ph)*math.sin(k/m*3.14),a[1]+dy*k/m+dx/d_*f*math.sin(k/m*9+ph)*math.sin(k/m*3.14)) for k in range(m+1)]
        TR+=pl(LineString(pts).intersection(p),'LineString')
par_u=unary_union([p.buffer(1.4,join_style=2) for p in HARD])
for p in HARD:
    if p.area>20 and not p.within(box_.buffer(1)):
        r=list(p.buffer(1.4,join_style=2).simplify(.2).exterior.coords)
        if urban.intersects(p):road(r,.8,3)
new=[]
for l,w,c,n in ROADS:
    d=unary_union([p.buffer(.9,join_style=2) for p in HARD if p.intersects(l) and p.area>20]) if c<=2 else None
    g=l.difference(d) if d is not None and not d.is_empty else l
    for s in pl(g,'LineString'):
        if s.length>1.5:new.append([s,w,c,n])
ROADS=new
roadU=unary_union([l.buffer(w/2,cap_style=2) for l,w,c,n in ROADS if c<=2]+[Point(x,y).buffer(r) for x,y,r,n in PLAZAS])
cut=unary_union([roadU,par_u,core,box_.buffer(1.5)])
free=city.difference(cut)
def sector(g,kind,ang,bw,bh):
    for p in pl(g.simplify(.4)):
        if p.area>8:SEC.append({'r':rings(p),'k':kind,'a':round(ang,3),'w':bw,'h':bh})
def take(mask,kind,ang,bw,bh):
    global free
    sector(free.intersection(mask),kind,ang,bw,bh);free=free.difference(mask)
disk=lambda p,r:Point(p).buffer(r,24)
near=unary_union([disk(p,135) for p in ST.values()])
take(unary_union([disk(ST['Poribel'],150),disk(ST['Banco Nacional'],110)]).intersection(Z['Poribel']),'sky',0,6,6.5)
take(unary_union([disk(ia,230),disk((1700,700),170)]).intersection(Z['Nunvett']),'ind',.18,9,13)
take(city.difference(near),'sub',.08,5.6,9)
take(Z['Poribel'],'mix',0,4.4,6.4)
take(Z['Pristik'],'pris',-.12,4.6,7.6)
take(Z['Nunvett'],'am',.18,3.8,7)
take(Z['Kollebona'],'hyb',.05,4.2,8)
take(city,'hyb',0,4.2,7.2)
# casco: manzanas irregulares
pre=len(EU)
eu_blocks(core.difference(unary_union([roadU,par_u,box_.buffer(1.5),WB])),(13,27),11)
print('manzanas europeas',len(EU))
for name,poly,c,kind,ang,bw,bh in TOWNS:
    g=poly.difference(unary_union([roadU,par_u]))
    if name=='Orma':g=g.difference(ocore_)
    sector(g,kind,ang,bw,bh)
# fachadas a los bulevares
FR=[[[rn(c) for c in l.simplify(.3).coords],w] for l,w,c,n in ROADS if c in(1,2) and not l.within(core.buffer(3))]
# grafo y nombres
na=nb=nc=0;OUT=[]
for l,w,c,n in ROADS:
    if not n:
        if c==1:na+=1;n=f'Avenida {na}'
        elif c==2:nb+=1;n=f'Bulevar {nb}'
        elif c==3:nc+=1;n=f'Calle {nc}'
        elif c==4:n='Carretera'
        else:n='Autopista'
    OUT.append({'n':n,'w':w,'c':c,'p':[rn(v) for v in l.simplify(.15).coords]})
for c_,base_ in [(4,'Carretera'),(0,'Autopista')]:
    i=0
    for o in OUT:
        if o['c']==c_:i+=1;o['n']=f'{base_} {i}'
hwU=unary_union([L(o['p']) for o in OUT if o['c']==0]).buffer(.4)
othU=unary_union([L(o['p']) for o in OUT if o['c']!=0]).buffer(.3)
noded=unary_union([L(o['p']) for o in OUT])
G_=[]
for s in pl(noded,'LineString'):
    cs=[rn(v) for v in s.coords]
    dens=[cs[0]]
    for a,b in zip(cs,cs[1:]):
        n=int(math.dist(a,b)//8)
        for k_ in range(1,n+1):dens.append(rn((a[0]+(b[0]-a[0])*k_/(n+1),a[1]+(b[1]-a[1])*k_/(n+1))))
        dens.append(b)
    G_.append([dens,1 if hwU.contains(s) and not othU.intersects(s.interpolate(.5,normalized=True)) and urban.contains(s.interpolate(.5,normalized=True)) else 0])
# unir huecos: cada componente se enlaza con la red mayor por su par de nodos mas cercano
from scipy.spatial import cKDTree
for walk in (True,False):
    for vuelta in range(12):
        par={}
        def fd(a):
            while par.setdefault(a,a)!=a:par[a]=par[par[a]];a=par[a]
            return a
        for p_,hw in G_:
            if walk and hw:continue
            for a,b in zip(p_,p_[1:]):par[fd(tuple(a))]=fd(tuple(b))
        comp={}
        for n in list(par):comp.setdefault(fd(n),[]).append(n)
        cs=sorted(comp.values(),key=len,reverse=True)
        if len(cs)<2:break
        main_=np.array(cs[0]);tree=cKDTree(main_);add_=0
        for c_ in cs[1:]:
            d,i=tree.query(np.array(c_));k_=int(d.argmin())
            if d[k_]<250:G_.append([[list(c_[k_]),main_[i[k_]].tolist()],0]);add_+=1
        if not add_:break
# ================= salida =================
_a=_src.index('# ---- regiones ----');_b=_src.index('out=dict(city=')
globals().update(_snap)
exec(_src[_a:_b])
for s in sites:s[2]=s[2].split(' (')[0]
S=dict(ST);S.update(MS)
COL=['#d62f2f','#1f6fd0','#3e9a2a','#d68a00','#7a4fd6','#119a7a','#d64082','#e0561f','#6b6b66','#0d3f8a','#7cb01f','#a87c08','#d62f2f','#1f6fd0','#3e9a2a']
metro={'s':S,'l':D['metro']['l']+MLN,'c':COL,'n':[f'Línea {i+1}' for i in range(12)]+[f'Metro de Orma, línea {i+1}' for i in range(3)]}
def pd(p):return ''.join('M'+'L'.join(f'{x} {y}' for x,y in r)+'Z' for r in p)
out=dict(city=D['city'],zones=zones,ca=[rn(c) for c in caT.union(city).buffer(.5).simplify(2).exterior.coords][:-1],zt=ZT,metro=metro,maglev=maglev,places=PLACES,areas=AREAS,plazas=PLAZAS,
 sec=[dict(d=pd(s['r']),b=[round(v) for v in Polygon(s['r'][0]).bounds],k=s['k'],a=s['a'],w=s['w'],h=s['h']) for s in SEC],
 eu=[[[v for q in o for v in q],[v for q in i for v in q]] for o,i in EU],fr=FR,roads=OUT,g=G_,
 terr=[[round(v) for v in p] for p in terrA.simplify(3).exterior.coords],regl=cr,regs=regs,towns=TINFO,sites=sites,nl=nl,piers=piers,quay=quay,
 nat={'water':''.join(map(path_,water)),'wood':''.join(map(path_,wood)),'river':lp(rl_),'stream':lp(sl_),'trail':lp(TR),'west':''.join(path_(q) for q in parts(westP.simplify(3))),'relief':relief,'box':[bx0,by0,f.shape[1]/S_,f.shape[0]/S_]})
json.dump(out,open('data4.json','w'),ensure_ascii=False,separators=(',',':'))
print('sectores',len(SEC),'vias',len(OUT),'grafo',len(G_),'areas',len(AREAS))
