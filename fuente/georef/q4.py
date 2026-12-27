import math
src=open('georef/fit.py').read().split('out={}')[0]
exec(src)
m4=np.array(Image.open('/mnt/user-data/uploads/6702d19f-image.jpg').convert('RGB').resize(a.size)).astype(int)
R_,G_,B_=m4[...,0],m4[...,1],m4[...,2]
cs={'amarillo':(R_>220)&(G_>150)&(G_<215)&(B_<90),'azul':(B_>160)&(R_<90)&(G_<170),'rojo':(R_>160)&(R_<235)&(G_>30)&(G_<80)&(B_<80)}
pos={}
for n,c in cs.items():
    ys,xs=np.where(c&ndimage.binary_opening(c,np.ones((3,3))));pos[n]=(int(np.median(xs)),int(np.median(ys)))
pos['negro']=(770,715)
sx,sy=a.size[0]/2030,None
import json as J
from shapely.geometry import Polygon
d=J.load(open('data5.json'))
LAT,LON=38.6249516,-90.1800812;k2=math.cos(math.radians(LAT));U=111320/25
P=lambda ll_:Polygon([(345+(lo-LON)*k2*U,975-(la-LAT)*U) for la,lo in ll_]).buffer(0)
built={k:P2 for k,P2 in ((k,Polygon(d[v]).buffer(0)) for k,v in (('Orma','terr'),('Voran','terr2'),('Seldas','terr3'),('Koral','terr4'),('CA','ca')))}
for n,(x,y) in pos.items():
    # punto junto a la marca que no sea linea
    ids=lab[y-14:y+15,x-14:x+15];ids=ids[ids>0];i=np.bincount(ids).argmax()
    mk=ndimage.binary_fill_holes(lab==i);pol,mk=dist(mk);G=P(pol)
    print(n,(x,y),'km2',round(G.area/1600),'centro',[round(float(v),2) for v in np.mean(pol,axis=0)],{k:round(G.intersection(b).area/G.area*100) for k,b in built.items() if G.intersection(b).area/G.area>.02})
