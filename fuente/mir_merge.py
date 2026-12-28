# une Lora al mapa de Orma y la C.A.
import json,math,gzip,base64,re,numpy as np,cv2
from scipy.spatial import cKDTree
import sys
IDX=int(sys.argv[1]);d=json.load(open(f'data5_m{IDX}.json'));v=json.load(open('data_mir.json'));E=json.load(open('mir_ext.json'))
def dentro(x,y,p):
    c=False
    for (a,b),(e,f) in zip(p,p[1:]+p[:1]):
        if (b>y)!=(f>y) and x<(e-a)*(y-b)/(f-b)+a:c=not c
    return c
# autopistas entre distritos, unidas a las dos redes de rutas
nodos=list({tuple(p) for s,h,vel in d['g']+v['g'] if not h for p in s});tree=cKDTree(np.array(nodos))
urbano=[(t['x'],t['y'],t['r']*.8) for t in d['towns']+v['towns']]
n_=max(int(r['n'].split()[1]) for r in d['roads']+v['roads'] if re.fullmatch(r'Autopista \d+',r['n']))
links=[];vias=[]
NB={(t['x'],t['y']):t['n'] for t in d['towns']}
for ne,(a,b,pts) in enumerate(E['ext']):
    destino=min(NB,key=lambda p:math.dist(p,b))
    car=ne>0;fuera=pts if car else [p for p in pts if not any(math.dist(p,(x,y))<r for x,y,r in urbano)]
    if len(fuera)<2:continue
    if car:vias.append({'n':'Carretera '+a.rstrip('\u200b')+' - '+NB[destino].rstrip('\u200b'),'w':1.4,'c':4,'p':pts})
    else:n_+=1;vias.append({'n':f'Autopista {n_}','w':1.8,'c':0,'p':fuera})
    dens=[fuera[0]]
    for p,q in zip(fuera,fuera[1:]):
        m=int(math.dist(p,q)//8)
        dens+=[[round(p[0]+(q[0]-p[0])*k/(m+1),1),round(p[1]+(q[1]-p[1])*k/(m+1),1)] for k in range(1,m+1)]+[q]
    links+=[[[p,q],0 if car else 1,90 if car else 120] for p,q in zip(dens,dens[1:]) if p!=q]
    for p in (dens[0],dens[-1]):
        dd,i=tree.query(p)
        if dd>0:links.append([[p,list(nodos[i])],0,60])
for t in v['towns']:t['v']=14+IDX
# poblados vecinos de distintos distritos: carretera directa si el camino actual es un rodeo
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
ID={};N=[];EA=[]
def nid(p):
    k=(round(p[0],1),round(p[1],1))
    if k not in ID:ID[k]=len(N);N.append(k)
    return ID[k]
def mete(segs):
    for s_,h,vel in segs:
        i,j=nid(s_[0]),nid(s_[1])
        if i!=j:EA.append((i,j,h))
mete(d['g']+v['g']+links)
def cerca(t):
    idx=sorted({x for i,j,h in EA if not h for x in (i,j)});P=np.array([N[x] for x in idx])
    return idx[int(((P-(t['x'],t['y']))**2).sum(1).argmin())]
pares=sorted((math.dist((p['x'],p['y']),(q['x'],q['y']))*.025,p['n'],q['n'],p,q) for p in d['towns'] for q in v['towns'])
n_c=0
for s_,pn,qn,p,q in pares:
    if s_>55:break
    i,j=cerca(p),cerca(q)
    r=[x for a_,b_,h in EA for x in (a_,b_)];c=[x for a_,b_,h in EA for x in (b_,a_)]
    w=[math.dist(N[a_],N[b_])*.025 or 1e-6 for a_,b_,h in EA for _ in (0,1)]
    if dijkstra(csr_matrix((w,(r,c)),shape=(len(N),len(N))),indices=i)[j]<=1.45*s_+3:continue
    a_,b_=N[i],N[j];dx,dy=b_[0]-a_[0],b_[1]-a_[1];h=math.hypot(dx,dy);m=max(10,int(h//8))
    pts=[[round(a_[0]+dx*k/m-dy/h*math.sin(k/m*math.pi)*h*.06,1),round(a_[1]+dy*k/m+dx/h*math.sin(k/m*math.pi)*h*.06,1)] for k in range(m+1)]
    pts[0]=list(a_);pts[-1]=list(b_)
    nuevo=[[[x,y],0,90] for x,y in zip(pts,pts[1:])];links+=nuevo;mete(nuevo);n_c+=1
    vias.append({'n':f"Carretera {pn} - {qn.replace('Ciudad de ','')}",'w':1.4,'c':4,'p':pts})
print('carreteras entre distritos',n_c)
for k in('towns','roads','areas','places','plazas','sec','fr','regs','regl','poi','svc','ed','campos','granjas','g'):d[k]=d[k]+v[k]
d['roads']+=vias;d['g']+=links
d['num'].update(v['num']);d['gn'].update(v['gn']);d['prado']+=v['prado'];d[f'terr{15+IDX}']=v['terr']
for k in('water','wood','river','stream'):d['nat'][k]+=v['nat'][k]
# relieve de todo el mapa
x0,y0,w,h=d['nat']['box'];a,b,c,e=E['box']
X0,Y0,X1,Y1=min(x0,a),min(y0,b),max(x0+w,c),max(y0+h,e)
p=5;MW,MH=int((X1-X0)/p),int((Y1-Y0)/p)
DEM=np.zeros((7201,8101),np.int16)
for r,la in enumerate(range(42,34,-1)):
    for q,lo in enumerate(range(92,87,-1)):
        z=np.frombuffer(gzip.open(f'/home/claude/dem2/N{la}W{lo:03d}.hgt.gz').read(),'>i2').reshape(3601,3601)
        DEM[r*900:r*900+901,(q+4)*900:(q+4)*900+901]=z[::4,::4]
DEM[:,:3600]=DEM[:,3600:3601]
DEM=np.maximum(DEM,0).astype(np.float32)
LAT,LON=38.6249516,-90.1800812;K=math.cos(LAT*math.pi/180);U=111320/25
mx,my=np.meshgrid(X0+(np.arange(MW)+.5)*p,Y0+(np.arange(MH)+.5)*p)
lo=LON+(mx-345)/(K*U);la=LAT-(my-975)/U
Z=cv2.GaussianBlur(cv2.remap(DEM,((lo+96)*900).astype(np.float32),((43-la)*900).astype(np.float32),cv2.INTER_LINEAR),(0,0),1)
dy,dx=np.gradient(Z);k_=8/(25*p);dx*=k_;dy*=k_
sh=np.clip((.5*dx+.5*dy+.707)/np.sqrt(dx**2+dy**2+1),0,1)
sh[lo<-92]=.707
img=(np.clip(1+(sh-.707)*.45,.76,1)*255).astype(np.uint8)
d['nat']['relief']=base64.b64encode(cv2.imencode('.jpg',img,[1,60])[1]).decode()
d['nat']['box']=[X0,Y0,MW*p,MH*p]
json.dump(d,open(f'data5_m{IDX+1}.json','w'),ensure_ascii=False,separators=(',',':'))
print('unido; relieve',MW,MH,'autopistas entre distritos',len(vias))
