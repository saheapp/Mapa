import numpy as np,cv2,json
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
Z=np.load('seg.npz');ld=Z['ld'];D=Z['D'];lr=Z['lr'];R=Z['R'];S=4;x0,y0=480,680
g=json.load(open('/home/claude/dl/adm1.geojson'))
f=next(f for f in g['features'] if f['properties'].get('iso_3166_2')=='US-MO')['geometry']
MO=unary_union([Polygon(q[0]) for q in (f['coordinates'] if f['type']=='MultiPolygon' else [f['coordinates']])])
def grow(m,it=14):
    return cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8),iterations=it)
ids=[0,1,3,5,10,11,16,17,23,25]
M=sum(grow(ld==D[i]) for i in ids)>0
M=cv2.morphologyEx(M.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((31,31),np.uint8))
c,_=cv2.findContours(M,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);O=max(c,key=len)[:,0,:].astype(float)/S+[x0,y0]
K=np.cos(np.radians(38.4))
def dens(P,step):
    out=[]
    for a,b in zip(P,np.roll(P,-1,axis=0)):
        n=max(1,int(np.linalg.norm(b-a)/step));out+=[a+(b-a)*k/n for k in range(n)]
    return np.array(out)
T=dens(np.array([(x*K,-y) for x,y in MO.exterior.coords]),.015)
O=dens(O,1);tt=cKDTree(T)
s0=np.ptp(T,axis=0)/np.ptp(O,axis=0)
p0=[s0[0],0,T[:,0].min()-O[:,0].min()*s0[0],0,s0[1],T[:,1].min()-O[:,1].min()*s0[1]]
A=lambda p,X:np.c_[np.asarray(X,float)@[p[0],p[1]]+p[2],np.asarray(X,float)@[p[3],p[4]]+p[5]]
def res(p):
    Q=A(p,O);d1=tt.query(Q)[0];d2=cKDTree(Q).query(T)[0]
    return np.r_[d1,d2*len(d1)/len(d2)]
r=least_squares(res,p0,loss='soft_l1',f_scale=.05,x_scale=[1e-3,1e-3,1,1e-3,1e-3,1])
d=tt.query(A(r.x,O))[0];print('error km mediana',round(float(np.median(d))*111,1),'p90',round(float(np.percentile(d,90))*111,1))
def ll(X):
    Q=A(r.x,np.asarray(X,float));return [(float(x/K),float(-y)) for x,y in Q]
def poly(l,i):
    m=ndimg=grow(l==i,6)
    c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    q=cv2.approxPolyDP(max(c,key=cv2.contourArea),3,True)[:,0,:]/S+[x0,y0]
    return Polygon(ll(q)).buffer(0)
DP={i:poly(ld,D[i]) for i in [0,1,3,5,10,11,16,17]}
km=lambda q:round(q.area*111.32**2*np.cos(np.radians(38.4)))
for i,p in DP.items():
    c_=p.representative_point();print(i,km(p),'km2 centro',round(c_.x,2),round(c_.y,2))
ca=(-90.18,38.625)
for i,p in DP.items():print(i,'dist C.A. km',round(p.distance(Point(ca))*95))
print('azul',[i for i,p in DP.items() if p.buffer(.05).contains(Point(ll([(815,865)])[0]))],ll([(815,865)]))
RG={}
for i,p in DP.items():
    cs=[]
    for j in R:
        m=lr==j
        inter=np.count_nonzero(m&(ld==D[i]))
        if inter>.6*np.count_nonzero(m):cs.append(int(j))
    RG[i]=[poly(lr,j) for j in cs];print(i,'regiones',[km(q) for q in RG[i]])
ring=lambda q:[[y,x] for x,y in max(getattr(q,'geoms',[q]),key=lambda z:z.area).exterior.coords]
json.dump({'aff':list(r.x),'D':{i:ring(p) for i,p in DP.items()},'R':{i:[ring(q) for q in v] for i,v in RG.items()}},open('crudo.json','w'))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(9,8))
ax.plot(*MO.exterior.xy,color='0.4')
for k,(i,p) in enumerate(DP.items()):
    ax.fill(*p.exterior.xy,color=plt.cm.tab10(k),alpha=.45,ec='k')
    for q in RG[i]:ax.plot(*q.exterior.xy,color='0.3',lw=.5)
    c_=p.representative_point();ax.text(c_.x,c_.y,str(i),fontsize=14,weight='bold',ha='center')
ax.plot(*ca,'r*',ms=18);ax.set_aspect(1/K);ax.axis('off');plt.tight_layout();plt.savefig('geo.png',dpi=120)
