# une Voran al mapa de Orma y la C.A.
import json,math,gzip,base64,re,numpy as np,cv2
from scipy.spatial import cKDTree
d=json.load(open('data4s.json'));v=json.load(open('data_voran.json'));E=json.load(open('voran_ext.json'))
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
for a,b,pts in E['ext']:
    fuera=[p for p in pts if not any(math.dist(p,(x,y))<r for x,y,r in urbano)]
    if len(fuera)<2:continue
    # con Orma y con Gormeros: carretera (transitable); el resto, autopista
    car=(a,tuple(b)) in [(x,tuple(q)) for x,q,_ in (E['ext'][0],E['ext'][2],E['ext'][4])]
    if car:
        fuera=pts
        vias.append({'n':'Carretera '+a.replace('Ciudad de ','')+(' - Gormeros' if a!='Mirasol' else ' - Orma' if list(b)==list(E['ext'][0][1]) else ' - C.A. de Or'),'w':1.4,'c':4,'p':pts})
    else:n_+=1;vias.append({'n':f'Autopista {n_}','w':1.8,'c':0,'p':fuera})
    dens=[fuera[0]]
    for p,q in zip(fuera,fuera[1:]):
        m=int(math.dist(p,q)//8)
        dens+=[[round(p[0]+(q[0]-p[0])*k/(m+1),1),round(p[1]+(q[1]-p[1])*k/(m+1),1)] for k in range(1,m+1)]+[q]
    links+=[[[p,q],0 if car else 1,90 if car else 120] for p,q in zip(dens,dens[1:]) if p!=q]
    for p in (dens[0],dens[-1]):
        dd,i=tree.query(p)
        if dd>0:links.append([[p,list(nodos[i])],0,60])
for t in v['towns']:t['v']=1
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
    if s_>110:break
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
d['num'].update(v['num']);d['gn'].update(v['gn']);d['prado']+=v['prado'];d['terr2']=v['terr']
for k in('water','wood','river','stream'):d['nat'][k]+=v['nat'][k]
# relieve de todo el mapa
x0,y0,w,h=d['nat']['box'];a,b,c,e=E['box']
X0,Y0,X1,Y1=min(x0,a),min(y0,b),max(x0+w,c),max(y0+h,e)
p=5;MW,MH=int((X1-X0)/p),int((Y1-Y0)/p)
DEM=np.zeros((5401,4501),np.int16)
for r,la in enumerate(range(42,36,-1)):
    for q,lo in enumerate(range(92,87,-1)):
        z=np.frombuffer(gzip.open(f'/home/claude/dem2/N{la}W{lo:03d}.hgt.gz').read(),'>i2').reshape(3601,3601)
        DEM[r*900:r*900+901,q*900:q*900+901]=z[::4,::4]
DEM=np.maximum(DEM,0).astype(np.float32)
LAT,LON=38.6249516,-90.1800812;K=math.cos(LAT*math.pi/180);U=111320/25
mx,my=np.meshgrid(X0+(np.arange(MW)+.5)*p,Y0+(np.arange(MH)+.5)*p)
lo=LON+(mx-345)/(K*U);la=LAT-(my-975)/U
Z=cv2.GaussianBlur(cv2.remap(DEM,((lo+92)*900).astype(np.float32),((43-la)*900).astype(np.float32),cv2.INTER_LINEAR),(0,0),1)
dy,dx=np.gradient(Z);k_=8/(25*p);dx*=k_;dy*=k_
sh=np.clip((.5*dx+.5*dy+.707)/np.sqrt(dx**2+dy**2+1),0,1)
img=(np.clip(1+(sh-.707)*.45,.76,1)*255).astype(np.uint8)
d['nat']['relief']=base64.b64encode(cv2.imencode('.jpg',img,[1,60])[1]).decode()
d['nat']['box']=[X0,Y0,MW*p,MH*p]
json.dump(d,open('data5.json','w'),ensure_ascii=False,separators=(',',':'))
print('unido; relieve',MW,MH,'autopistas entre distritos',len(vias))
