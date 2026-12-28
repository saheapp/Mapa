import json,math,numpy as np
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
LAT,LON=38.6249516,-90.1800812;K=math.cos(LAT*math.pi/180);U=111320/25
ll=lambda x,y:(LON+(x-345)/(K*U),LAT-(y-975)/U)
d=json.load(open('../data5.json'))
prev=unary_union([Polygon([ll(*p) for p in d[k]]).buffer(0) for k in ['ca','terr']+[f'terr{i}' for i in range(2,15)]]).buffer(.012).buffer(-.008)
f=next(f for f in json.load(open('/home/claude/dl/adm1.geojson'))['features'] if f['properties'].get('iso_3166_2')=='US-MO')['geometry']
MO=unary_union([Polygon(q[0]) for q in (f['coordinates'] if f['type']=='MultiPolygon' else [f['coordinates']])])
tierra=MO.difference(prev)
tierra=max(getattr(tierra,'geoms',[tierra]),key=lambda z:z.area)
C=json.load(open('crudo.json'))
AS={'Kalar':'1','Volsin':'5','Tarlam':'3','Dorev':'0','Lemar':'10','Nesvik':'16','Sorvad':'11','Zilvar':'17'}
D={n:Polygon([(x,y) for y,x in C['D'][i]]).buffer(0).intersection(tierra) for n,i in AS.items()}
# Tarlam llega hasta la C.A.
cuna=Polygon([(-90.95,38.45),(-89.9,38.45),(-89.9,38.95),(-90.95,38.95)]).intersection(tierra)
D={n:(q.union(cuna) if n=='Tarlam' else q.difference(cuna)) for n,q in D.items()}
def crecer(piezas,zona,pasos=(.01,.02,.04,.07,.11,.16,.22,.3,.38,.46,.6,.8,1.1)):
    P=dict(piezas)
    nombres=list(P)
    for n in nombres:   # sin solapes
        otros=unary_union([P[m] for m in nombres[:nombres.index(n)]]) if nombres.index(n) else None
        if otros is not None:P[n]=P[n].difference(otros)
    base=dict(P)
    for r in pasos:
        for n in nombres:
            otros=unary_union([q for m,q in P.items() if m!=n])
            P[n]=unary_union([P[n],base[n].buffer(r,4).intersection(zona).difference(otros)])
    return {n:max(getattr(q,'geoms',[q]),key=lambda z:z.area).buffer(0) for n,q in P.items()}
D=crecer(D,tierra)
REG={'Kalar':['Zaal','Sveit','Draal','Zorf','Morgant'],'Volsin':['Kriv','Kevro','Bruul','Klarv','Butte'],'Tarlam':['Holk','Zvaas','Driis','Mëlsuell'],'Dorev':['Foen','Kord','Vraan','Hölbruell'],'Lemar':['Golm','Firsat','Verst','Dëlsell'],'Nesvik':['Maalt','Ostin','Kliin','Tärmell'],'Sorvad':['Traav','Kelfa','Peskl','Pöluell'],'Zilvar':['Naav','Firdas','Spriil','Lufzincreek']}
R={}
for n,i in AS.items():
    ps=[Polygon([(x,y) for y,x in q]).buffer(0) for q in C['R'][i]]
    w,s,e,nn=D[n].bounds
    ps.sort(key=(lambda p:p.centroid.x) if (e-w)*K>nn-s else (lambda p:-p.centroid.y))
    assert len(ps)==len(REG[n])
    R[n]=crecer({r:p.intersection(D[n]) for r,p in zip(REG[n],ps)},D[n])
km=lambda q:round(q.area*111.32**2*K)
print({n:km(q) for n,q in D.items()},sum(km(q) for q in D.values()),km(tierra))
for n in R:print(n,{r:km(q) for r,q in R[n].items()})
ring=lambda q:[[y,x] for x,y in q.simplify(.004).exterior.coords]
json.dump({'D':{n:ring(q) for n,q in D.items()},'R':{n:{r:ring(q) for r,q in v.items()} for n,v in R.items()}},open('contornos.json','w'))
fig,ax=plt.subplots(figsize=(9,8))
for k,(n,q) in enumerate(D.items()):
    ax.fill(*q.exterior.xy,color=plt.cm.Set3(k),ec='k',lw=1.4)
    for r,p in R[n].items():
        ax.plot(*p.exterior.xy,color='0.35',lw=.5);c=p.representative_point();ax.text(c.x,c.y,r,fontsize=7,ha='center',color='0.25')
    c=q.representative_point();ax.text(c.x,c.y+.17,n,fontsize=14,weight='bold',ha='center')
ax.plot(-90.18,38.625,'r*',ms=16);ax.text(-90.1,38.62,'C.A.',fontsize=11,weight='bold')
ax.set_aspect(1/K);ax.axis('off');plt.tight_layout();plt.savefig('distritos.png',dpi=130)
