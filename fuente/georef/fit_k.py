import json,numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
import cv2
src=open('/tmp/q/f.py').read().split('# distritos')[0]
exec(src)
thick=ndimage.binary_opening(dark,np.ones((3,3)))
sl,_=ndimage.label(~ndimage.binary_dilation(thick,iterations=2))
S=np.bincount(sl[dm&(sl>0)]).argmax()
st=ndimage.binary_fill_holes(ndimage.binary_dilation(sl==S,iterations=4))
def outline(m):
    c,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);return max(c,key=len)[:,0,:].astype(float)
O=outline(st)
g=json.load(open('/home/claude/dl/adm1.geojson'))
il=next(f for f in g['features'] if f['properties'].get('iso_3166_2')=='US-IL')['geometry']
rings=[il['coordinates']] if il['type']=='Polygon' else il['coordinates']
R=max((r[0] for r in rings),key=len)
K=np.cos(np.radians(40))
def dens(P,step):
    out=[]
    for a,b in zip(P,np.roll(P,-1,axis=0)):
        n=max(1,int(np.linalg.norm(b-a)/step))
        out+=[a+(b-a)*k/n for k in range(n)]
    return np.array(out)
T=dens(np.array([(x*K,-y) for x,y in R]),.02)     # grados, y hacia el sur
O=dens(O,3);tt=cKDTree(T)
# inicial: cajas
s0=(np.ptp(T,axis=0)/np.ptp(O,axis=0))
p0=[s0[0],0,T[:,0].min()-O[:,0].min()*s0[0],0,s0[1],T[:,1].min()-O[:,1].min()*s0[1]]
A=lambda p,X:np.c_[np.asarray(X,float)@[p[0],p[1]]+p[2],np.asarray(X,float)@[p[3],p[4]]+p[5]]
def res(p):
    Q=A(p,O);d1=tt.query(Q)[0];d2=cKDTree(Q).query(T)[0]
    return np.r_[d1,d2*len(d1)/len(d2)]
r=least_squares(res,p0,loss='soft_l1',f_scale=.08,x_scale=[1e-3,1e-3,1,1e-3,1e-3,1])
Q=A(r.x,O);d=tt.query(Q)[0]
print('error km: mediana',np.median(d)*111,'p90',np.percentile(d,90)*111)
def ll(X):
    Q=A(r.x,np.asarray(X,float));return [[float(-y),float(x/K)] for x,y in Q]
yy,xx=np.mgrid[800:900,790:900];G=np.c_[xx.ravel(),yy.ravel()]
q=np.array([-90.1800812*K,-38.6249516]);i=((A(r.x,G)-q)**2).sum(1).argmin();ca=G[i]
print('C.A. en el dibujo',ca,'dentro de Orma',bool(dm[ca[1],ca[0]]),'dist px',float(ndimage.distance_transform_edt(~dm)[ca[1],ca[0]]))
def regiones(mk):
    l2,n=ndimage.label(mk&~ndimage.binary_dilation(pink,iterations=2))
    s=ndimage.sum(np.ones_like(l2),l2,range(1,n+1));big=[i+1 for i in range(n) if s[i]>150]
    # repartir los pixeles de las lineas entre las regiones
    seed=np.where(np.isin(l2,big),l2,0)
    idx=ndimage.distance_transform_edt(seed==0,return_distances=False,return_indices=True)
    full=seed[idx[0],idx[1]]*mk
    return [ll(cv2.approxPolyDP(outline(full==i).astype(np.float32),.7,True)[:,0,:]) for i in big]
def dist(mk):
    mk=ndimage.binary_fill_holes(ndimage.binary_dilation(mk,iterations=2))
    return ll(cv2.approxPolyDP(outline(mk).astype(np.float32),.7,True)[:,0,:]),mk
exec(open('/tmp/q/g.py').read().split("ys,xs=np.where(dm)")[0].replace("exec(open('f.py').read().split('# distritos')[0])","").replace("print(","(lambda *a:None)("))
out={}
for n in('orma','azul','amarillo','rojo'):
    pol,mk=dist(masks[n]);out[n]={'terr':pol,'regs':regiones(mk)}
    P=np.array(pol);x=P[:,1]*K*111.32;y=P[:,0]*111.32
    print(n,'km2',int(abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))/2),'regiones',len(out[n]['regs']),'centros',[[round(float(v),2) for v in np.mean(q,axis=0)] for q in out[n]['regs']])
out['estado']=ll(cv2.approxPolyDP(O.astype(np.float32),1,True)[:,0,:])
json.dump(out,open('georef/contornos_k.json','w'))
