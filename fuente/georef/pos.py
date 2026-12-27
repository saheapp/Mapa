import json,math,numpy as np
from shapely.geometry import Polygon,Point,MultiPolygon
from shapely.ops import unary_union
c=json.load(open('georef/contornos.json'))
g=json.load(open('/home/claude/dl/adm1.geojson'))
il=next(f for f in g['features'] if f['properties'].get('iso_3166_2')=='US-IL')['geometry']
rings=[il['coordinates']] if il['type']=='Polygon' else il['coordinates']
IL=Polygon(max((r[0] for r in rings),key=len)).buffer(0)
LAT,LON=38.6249516,-90.1800812;K=math.cos(LAT*math.pi/180)
LON0=LON+(1100-345)*25/(111320*K); LAT0=LAT-(960-975)*25/111320
KX=111.32*K;KY=111.32
km=lambda lat,lon:((lon-LON0)*KX,(lat-LAT0)*KY)
IL=Polygon([km(y,x) for x,y in IL.exterior.coords])
T=Polygon([km(*p) for p in c['orma']['terr']]).buffer(0)
ca=json.load(open('city.json'))['city']
CA=Polygon([((x-1100)*.025,(960-y)*.025) for x,y in ca]).buffer(0)
punta=T.intersection(CA.centroid.buffer(30))
T=unary_union([T,CA.union(punta).convex_hull.buffer(1.5)])
from shapely.geometry import box
T=unary_union([T,T.buffer(12).intersection(IL.exterior.buffer(12)).intersection(box(-500,-5,500,500))]).intersection(IL.union(CA)).buffer(.3).buffer(-.3)
T=max(getattr(T,'geoms',[T]),key=lambda p:p.area)
T=Polygon(T.exterior).simplify(.4)
# C.A. de Or: toda la punta sur (usuario, 27.12)
_yl=km(38.822,-90.18)[1];_q=np.random.RandomState(11)
_x0,_,_x1,_=T.bounds;_xs=np.arange(_x0-5,_x1+6,3.5)
_lim=Polygon([(x,_yl+1.6*math.sin(x/6.3)+_q.uniform(-1,1)) for x in _xs]+[(_x1+6,-500),(_x0-5,-500)])
CAT=unary_union([T.intersection(_lim),CA.buffer(1)]);CAT=max(getattr(CAT,'geoms',[CAT]),key=lambda p:p.area)
CAT=Polygon(CAT.exterior).simplify(.3);T=unary_union([T,CAT]);T=Polygon(max(getattr(T,'geoms',[T]),key=lambda p:p.area).exterior).simplify(.3)
print('CA territorio km2',round(CAT.area))
regs=[Polygon([km(*p) for p in r]).buffer(0) for r in c['orma']['regs']]
# nombres por posicion: N, NE, O, S
names=['Kravi','Ormavostokan','Tlomebris','Sälbell']
grow=[r for r in regs]
grow=[r.difference(CAT) for r in grow]
rest=T.difference(unary_union(grow+[CAT]))
# repartir huecos a la region mas cercana
for step in (1,2,4,8,16,40):
    for i in range(4):
        add=grow[i].buffer(step).intersection(T).difference(CAT).difference(unary_union([grow[j] for j in range(4) if j!=i]))
        grow[i]=unary_union([grow[i],add]).intersection(T)
P={}
for n,r in zip(names,grow):
    xs=np.arange(*r.bounds[::2],1.0);ys=np.arange(*r.bounds[1::2],1.0)
    pts=np.array([(x,y) for x in xs for y in ys if r.buffer(-6).contains(Point(x,y)) and CAT.distance(Point(x,y))>5])
    rng=np.random.RandomState(5);C=pts[rng.choice(len(pts),3,replace=False)]
    for _ in range(40):
        lab=((pts[:,None]-C[None])**2).sum(2).argmin(1);C=np.array([pts[lab==k].mean(0) for k in range(3)])
    cen=np.array(r.centroid.coords[0]);h=int(((C-cen)**2).sum(1).argmin())
    near=lambda q:tuple(round(float(v),1) for v in pts[((pts-q)**2).sum(1).argmin()])
    P[n]=[near(C[h]),[near(C[k]) for k in range(3) if k!=h]]
    print(n,round(r.area),P[n])
ciud={'Orma':(39.82,-89.66),'Gormeros':(40.66,-89.30),'Seneca':(39.45,-89.95)}
C0={n:tuple(round(v,1) for v in km(*p)) for n,p in ciud.items()}
for n,p in C0.items():print(n,p,T.contains(Point(p)),min(T.exterior.distance(Point(p)),999))
print('T',round(T.area),[round(v) for v in T.bounds],CA.difference(T).area)
json.dump({'ca':[list(p) for p in CAT.exterior.coords][:-1],'terr':[list(p) for p in T.exterior.coords][:-1],'regs':{n:[list(map(list,p.exterior.coords)) for p in getattr(r,'geoms',[r]) if p.area>5] for n,r in zip(names,grow)},'R0':P,'C0':C0},open('georef/orma_nuevo.json','w'))
