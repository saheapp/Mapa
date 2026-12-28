import json,math,numpy as np,cv2
from scipy import ndimage
from PIL import Image
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
a=np.array(Image.open('/mnt/user-data/uploads/28be79bd-image.jpg').convert('RGB')).astype(int)
x0,y0=840,930;c=a[y0:1080,x0:1010];big=cv2.resize(c.astype(np.uint8),None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC).astype(int)
linea=(big.sum(2)<420)|((big[...,0]>60)&(big[...,1]<60)&(big[...,2]<60))
lab,n=ndimage.label(~ndimage.binary_dilation(linea,iterations=2))
# ajuste local con puntos del contorno: talon de Misuri y linea de 36.5
CP=[((861,1027),(-90.15,36.50)),((853,1063),(-90.37,36.00)),((885,1063),(-89.73,36.00)),((894,1021),(-89.54,36.50)),((977,1018),(-88.05,36.50)),((979,1003),(-88.05,36.68))]
A=np.array([[x,y,1] for (x,y),_ in CP]);M=[np.linalg.lstsq(A,np.array([q[i] for _,q in CP]),rcond=None)[0] for i in (0,1)]
res=np.array([[(A@M[0])[i]-CP[i][1][0],(A@M[1])[i]-CP[i][1][1]] for i in range(len(CP))])
print('error km max',round(float(np.hypot(res[:,0]*89,res[:,1]*111).max()),1))
def ll(x,y):return (float(M[0]@[x,y,1]),float(M[1]@[x,y,1]))
# semillas (x,y del mapa del usuario) para las 6 piezas
S={'Karsin':(874,1015),'Torent':(968,985),'Salvora':(900,1012),'Veltis':(933,998),'Morkala':(940,1016),'Ronzal':(875,1055)}
D={}
for nom,(x,y) in S.items():
    i=lab[(y-y0)*4,(x-x0)*4];X,Y=(x-x0)*4,(y-y0)*4
    if not i:
        w=lab[Y-30:Y+31,X-30:X+31];w=w[w>0];i=np.bincount(w).argmax()
    m=ndimage.binary_fill_holes(ndimage.binary_dilation(lab==i,iterations=5))
    cs,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    q=cv2.approxPolyDP(max(cs,key=len),2,True)[:,0,:]
    D[nom]=Polygon([ll(u/4+x0,v/4+y0) for u,v in q]).buffer(0)
    print(nom,'label',i,'px',int(m.sum()/16))
g=json.load(open('/home/claude/dl/adm1.geojson'))
def est(k):
    f=next(f for f in g['features'] if f['properties'].get('iso_3166_2')==k)['geometry']
    return unary_union([Polygon(q[0]) for q in (f['coordinates'] if f['type']=='MultiPolygon' else [f['coordinates']])])
E={k:est('US-'+k) for k in ('MO','KY','IL','TN','AR')}
# recorte a tierra real (Misuri y Kentucky) y huecos al distrito con mas borde comun
limite=unary_union(list(D.values())).buffer(.12).buffer(-.12)
tierra=unary_union([E['MO'],E['KY']]).intersection(limite.buffer(.06))
D={n:q.intersection(tierra) for n,q in D.items()}
from shapely.geometry import box
tierra=unary_union([tierra,E['KY'].intersection(box(-89.25,36.5,-88.03,37.45))])   # hasta el Ohio
D0=dict(D)
for r in (.01,.02,.04,.07,.11,.16,.22,.3,.38,.46):   # crecen a la vez
    for n in D:
        otros=unary_union([q for m,q in D.items() if m!=n])
        D[n]=unary_union([D[n],D0[n].buffer(r).intersection(tierra).difference(otros)])
D={n:max(getattr(q,'geoms',[q]),key=lambda z:z.area) for n,q in D.items()}
json.dump({n:[[y,x] for x,y in q.exterior.coords] for n,q in D.items()},open('pitas/contornos.json','w'))
print({n:round(q.area*111.32**2*.8) for n,q in D.items()})
T=unary_union(list(D.values()))
km2=lambda q:q.area*111.32**2*math.cos(math.radians(36.8))
print('total km2',round(km2(T)),{k:round(km2(T.intersection(e))) for k,e in E.items()})
fig,ax=plt.subplots(figsize=(8,7))
for k,e in E.items():
    for q in getattr(e,'geoms',[e]):ax.plot(*q.exterior.xy,color='0.5',lw=.8)
for i,(n,q) in enumerate(D.items()):
    for z in getattr(q,'geoms',[q]):ax.fill(*z.exterior.xy,color=plt.cm.tab10(i),alpha=.55,ec='k')
    c_=q.representative_point();ax.text(c_.x,c_.y,n,ha='center',fontsize=10,weight='bold')
ax.set_xlim(-90.8,-87.3);ax.set_ylim(35.6,37.9);ax.set_aspect(1.25);ax.axis('off');plt.tight_layout();plt.savefig('pitas/pitas.png',dpi=130)
