# red de rutas reconstruida sobre las vias dibujadas; velocidades del Reglamento de Transito, Sec. 3.2
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
from shapely.strtree import STRtree
_R=[r for r in d['roads'] if len(r['p'])>1]
_L=[LineString(r['p']) for r in _R];_T=STRtree(_L)
_urbR=prep(_urb);_wat=prep(_wa);_pkP=_PKS.buffer(-1)
def _ext(a,b,e=.08):
    dx,dy=b[0]-a[0],b[1]-a[1];h=math.hypot(dx,dy) or 1
    return LineString([(a[0]-dx/h*e,a[1]-dy/h*e),(b[0]+dx/h*e,b[1]+dy/h*e)])
_ex=[]
for i,l in enumerate(_L):                      # empalmes de extremos casi tocando
    for end in (l.coords[0],l.coords[-1]):
        q=Point(end);best=None
        for j in _T.query(q.buffer(7)):
            if j==i:continue
            dd=_L[j].distance(q)
            if best is None or dd<best[0]:best=(dd,j)
        if best and 1e-6<best[0]<7:
            pr=_L[best[1]].interpolate(_L[best[1]].project(q));_ex.append(_ext(end,(pr.x,pr.y)))
_seg=_ln(unary_union(_L+_ex))
def _cls(m):
    cand=[(_L[j].distance(m),_R[j]['c']) for j in _T.query(m.buffer(2))]
    near=[c for dd,c in cand if dd<.35]
    return 0 if 0 in near else 4 if 4 in near else (min(cand)[1] if cand else 3)
N=[];ID={};ED=[]
def _nid(p):
    k=(round(p[0],1),round(p[1],1))
    if k not in ID:ID[k]=len(N);N.append(k)
    return ID[k]
def _add(a,b,c):
    i,j=_nid(a),_nid(b)
    if i!=j:ED.append((i,j,c))
def _poly(cs,c):
    for a,b in zip(cs,cs[1:]):
        n=int(math.dist(a,b)//8);pts=[a]+[(a[0]+(b[0]-a[0])*k/(n+1),a[1]+(b[1]-a[1])*k/(n+1)) for k in range(1,n+1)]+[b]
        for x,y in zip(pts,pts[1:]):_add(x,y,c)
for s in _seg:
    _poly(list(s.coords),_cls(s.interpolate(.5,normalized=True)))
def _km(i,j):return math.dist(N[i],N[j])*.025
def _M():
    r=[];c=[];v=[]
    for i,j,_ in ED:
        l=_km(i,j) or 1e-6;r+=[i,j];c+=[j,i];v+=[l,l]
    return csr_matrix((v,(r,c)),shape=(len(N),len(N)))
def _ok(a,b):
    l=LineString([a,b])
    return l.intersection(_wa).length<45 and l.intersection(_pkP).length<8
_con=[]
def _conecta(i,j,c=1):
    a,b=N[i],N[j];_poly([a,b],c)
    if math.dist(a,b)>4:_con.append((a,b,c))
def _componentes(walk):
    for _ in range(8):
        r=[];c=[]
        for i,j,k in ED:
            if walk and k==0:continue
            r+=[i,j];c+=[j,i]
        _,lab=connected_components(csr_matrix((np.ones(len(r)),(r,c)),shape=(len(N),len(N))),directed=False)
        used=np.unique(np.array(r));cnt=np.bincount(lab[used]);main=cnt.argmax()
        mi=used[lab[used]==main];tree=cKDTree(np.array([N[i] for i in mi]));ad=0
        for comp in np.unique(lab[used]):
            if comp==main:continue
            ni=used[lab[used]==comp];dd,q=tree.query(np.array([N[i] for i in ni]));k=int(dd.argmin())
            _conecta(int(ni[k]),int(mi[q[k]]),4 if dd[k]>60 else 3);ad+=1
        if not ad:break
_componentes(False);_componentes(True)
for paso in range(7):                           # sin rodeos: extremos cercanos deben quedar enlazados
    m=_M();deg=np.diff(m.indptr);P=np.array(N);tree=cKDTree(P)
    cand={int(i) for i in np.where(deg==1)[0]}
    for r in _R:
        for e in (r['p'][0],r['p'][-1]):
            dd,i=tree.query(e)
            if dd<3:cand.add(int(i))
    gaps=[]
    for i in sorted(cand):
        near=[j for j in tree.query_ball_point(P[i],160) if j!=i]
        if not near:continue
        D_=dijkstra(m,indices=i,limit=17)
        bad=[(math.dist(N[i],N[j]),j) for j in near if D_[j]>2.2*_km(i,j)+3]
        for dd,j in sorted(bad):
            if _ok(N[i],N[j]):gaps.append((dd,i,j));break
    hechos=[];n=0
    for dd,i,j in sorted(gaps):
        if any(math.dist(N[i],h)<70 for h in hechos):continue
        hechos.append(N[i]);_conecta(i,j,1);n+=1
    print('paso',paso,'enlaces',n)
    if not n:break
_componentes(False)
# poblados vecinos: carretera directa si el camino actual es un rodeo
_tw=d['towns'];_tn=0
_pts=cKDTree(np.array(N))
for x,p in enumerate(_tw):
    for q in _tw[x+1:]:
        s=math.dist((p['x'],p['y']),(q['x'],q['y']))*.025
        if s>30:continue
        i=int(_pts.query((p['x'],p['y']))[1]);j=int(_pts.query((q['x'],q['y']))[1])
        if dijkstra(_M(),indices=i)[j]<=1.7*s+2:continue
        a_,b_=N[i],N[j];dx,dy=b_[0]-a_[0],b_[1]-a_[1];h=math.hypot(dx,dy)
        pts=[(a_[0]+dx*k/10-dy/h*math.sin(k/10*math.pi)*h*.07,a_[1]+dy*k/10+dx/h*math.sin(k/10*math.pi)*h*.07) for k in range(11)]
        pts=[(round(u,1),round(v,1)) for u,v in pts];pts[0]=a_;pts[-1]=b_
        _poly(pts,4);_pts=cKDTree(np.array(N));_tn+=1
        d['roads'].append({'n':f"Carretera {p['n']} - {q['n']}",'w':1.4,'c':4,'p':[list(v) for v in pts]})
print('carreteras entre poblados',_tn)
# accesos visibles
for a,b,c in _con:
    q=Point((a[0]+b[0])/2,(a[1]+b[1])/2)
    if c==4:
        ex=[min(d['towns'],key=lambda t:math.dist(v,(t['x'],t['y'])))['n'] for v in (a,b)]
        d['roads'].append({'n':f'Carretera {ex[0]} - {ex[1]}' if ex[0]!=ex[1] else f'Carretera de {ex[0]}','w':1.4,'c':4,'p':[list(a),list(b)]});continue
    lug=next((z['n'] for z in d['zones'] if Polygon(z['p']).contains(q)),None) or min(d['towns'],key=lambda t:math.dist((q.x,q.y),(t['x'],t['y'])))['n']
    d['roads'].append({'n':f'Acceso a {lug}','w':1.2,'c':1,'p':[list(a),list(b)]})
_city2=prep(_city)
def _vel(i,j,c):
    if c==0:return 120
    if c==4:return 90
    return 40 if _urbR.contains(Point((N[i][0]+N[j][0])/2,(N[i][1]+N[j][1])/2)) else 60
d['g']=[[[list(N[i]),list(N[j])],1 if c==0 else 0,_vel(i,j,c)] for i,j,c in ED]
print('red: nodos',len(N),'tramos',len(ED),'accesos',len(_con))
