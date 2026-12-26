import json,math,random,re
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
from shapely.prepared import prep
d=json.load(open('data4.json'))
def rings(s):return [[tuple(map(float,q.split())) for q in re.split('L',r.strip('MZ'))] for r in re.findall(r'M[^Z]*Z',s)]
def evenodd(s):
    g=Polygon()
    for r in rings(s):
        if len(r)>2:g=g.symmetric_difference(Polygon(r).buffer(0))
    return g
wood=evenodd(d['nat']['wood']);water=evenodd(d['nat']['water'])
rivers=unary_union([LineString([tuple(map(float,q.split())) for q in r.strip('M').split('L')]) for k in('river','stream') for r in re.findall(r'M[^M]+',d['nat'][k]) if 'L' in r])
# zona diplomatica: contorno marcado por el usuario sobre la captura (px -> unidades)
st=d['metro']['s']['Douttinmuseum']
DIP=Polygon([(st[0]+(x-830)*.1015,st[1]+(y-2100)*.1015) for x,y in [(95,870),(280,705),(520,900),(700,935),(1060,1070),(950,1500),(800,1910),(500,1660),(20,1215)]])
dc=DIP.centroid
used=[Polygon(a['p']).buffer(1) for a in d['areas']]+[Point(x,y).buffer(r+1) for x,y,r,_ in d['plazas']]
used=unary_union(used)
roads=unary_union([LineString(r['p']).buffer(r['w']/2+.3) for r in d['roads'] if len(r['p'])>1])
bad=prep(unary_union([used,wood,water,rivers.buffer(1.5),roads]))
cells=[]
for si,s in enumerate(d['sec']):
    if s['k']=='ind':pass
    sp=prep(evenodd(s['d']));c,n=math.cos(s['a']),math.sin(s['a']);w,h=s['w'],s['h']
    rot=lambda x,y:(x*c+y*n,-x*n+y*c);un=lambda u,v:(u*c-v*n,u*n+v*c)
    x0,y0,x1,y1=s['b'];pts=[rot(*p) for p in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]
    us=[p[0] for p in pts];vs=[p[1] for p in pts]
    for i in range(math.floor(min(us)/w),math.floor(max(us)/w)+1):
        for j in range(math.floor(min(vs)/h),math.floor(max(vs)/h)+1):
            q=[un(i*w+.55,j*h+.55),un((i+1)*w-.55,j*h+.55),un((i+1)*w-.55,(j+1)*h-.55),un(i*w+.55,(j+1)*h-.55)]
            ctr=un((i+.5)*w,(j+.5)*h)
            if not sp.contains(Point(ctr)):continue
            P=Polygon(q)
            if bad.intersects(P):continue
            cells.append((ctr,[[round(a,2),round(b,2)] for a,b in q],w*h))
print('manzanas libres',len(cells))
R=random.Random(7);taken=set()
def spread(pool,n,others=()):
    pool=[i for i in pool if i not in taken]
    if not pool or n<1:return []
    import numpy as np
    X=np.array([cells[i][0] for i in pool]);rng=np.random.default_rng(R.randrange(10**6));k=min(n,len(pool))
    C=X[rng.choice(len(X),1)]
    while len(C)<k:
        d2=((X[:,None]-C[None])**2).sum(2).min(1);C=np.vstack([C,X[rng.choice(len(X),p=d2/d2.sum())]])
    for _ in range(12):
        lab=((X[:,None]-C[None])**2).sum(2).argmin(1)
        C=np.array([X[lab==t].mean(0) if (lab==t).any() else C[t] for t in range(k)])
    out=[]
    for c in C:
        o=((X-c)**2).sum(1).argsort()
        m=next(pool[t] for t in o if pool[t] not in out);out.append(m)
    taken.update(out);return out
def near(pt,n=1,pool=None):
    r=sorted((i for i in (pool or range(len(cells))) if i not in taken),key=lambda i:math.dist(cells[i][0],pt))[:n];taken.update(r);return r
# embajadas: centro de la zona diplomatica (niveles 1 y 2 de la Coalicion; India sin embajada)
indip=[i for i,c in enumerate(cells) if DIP.contains(Point(c[0]))]
print('manzanas en zona diplomatica',len(indip))
EMB=['México','Unión Soviética','Francia','Canadá','China','Brasil','Alemania','Australia','Países Bajos','Noruega','Islandia','Dinamarca','Suecia','Finlandia','Irlanda']
emb=spread(indip,len(EMB))
def pinned(name,i,k):
    q=cells[i][1];c=cells[i][0]
    d['areas'].append({'n':name,'p':q,'t':'lm','x':round(c[0],1),'y':round(c[1],1)})
    d['places'].append({'n':name,'x':round(c[0],1),'y':round(c[1],1),'k':k})
for nm,i in zip(EMB,emb):pinned('Embajada de '+{'Unión Soviética':'la Unión Soviética','Países Bajos':'los Países Bajos'}.get(nm,nm),i,20)
# Comite Interestatal y Corte Legal junto al casco de gobierno
gob=next(p for p in d['places'] if p['n'].startswith('Casa de Gobierno'))
for nm in ['Comité Interestatal','Corte Legal']:
    i=near((gob['x'],gob['y']),1)[0];pinned(nm,i,21);print(nm,round(math.dist(cells[i][0],(gob['x'],gob['y']))*25),'m')
# servicios
city=prep(Polygon(d['city']).buffer(0))
towns=d['towns']
def where(c):
    if city.contains(Point(c)):return 'C.A.'
    t=min(towns,key=lambda t:math.dist(c,(t['x'],t['y'])))
    return t['n'] if math.dist(c,(t['x'],t['y']))<t['r']*1.3 else None
grp={}
for i,c in enumerate(cells):
    if DIP.contains(Point(c[0])):continue
    g=where(c[0])
    if g:grp.setdefault(g,[]).append(i)
print({g:len(v) for g,v in grp.items()})
big={'C.A.':(70,20,8,40),'Orma':(52,20,8,20),'Gormeros':(46,20,8,15),'Seneca':(46,20,8,15)}
pobs=[t['n'] for t in towns if t['t']!='city']
quota=dict(big)
for k,tot in enumerate((16,11,4,12)):
    order=sorted(pobs,key=lambda n:(next(t for t in towns if t['n']==n)['t']!='reg',n))
    for j in range(tot):
        o=order[(j+k*5)%len(order)] if k else order[j%len(order)]
        q=list(quota.get(o,(0,0,0,0)));q[k]+=1;quota[o]=tuple(q)
svc=[];num={}
def zone(c):
    for z in d['zones']:
        if Polygon(z['p']).contains(Point(c)):return z['n']
for g,(h,p,b,e) in quota.items():
    for kind,n in (('h',h),('p',p),('b',b),('e',e)):
        if g=='C.A.' and kind=='b':
            nv=spread([i for i in grp[g] if zone(cells[i][0])=='Nunvett'],1);sel_=nv+spread([i for i in grp[g] if zone(cells[i][0])!='Nunvett'],n-1)
        else:sel_=spread(grp.get(g,[]),n)
        for i in sel_:
            c=cells[i][0];lug=(zone(c) if g=='C.A.' else None) or ('Or' if g=='C.A.' else g)
            base={'h':'Hospital Público' if R.random()<.6 else 'Hospital Privado','p':'Comisaría','b':'Estación de Bomberos','e':'Instituto'}[kind]
            key=(base,lug);num[key]=num.get(key,0)+1
            svc.append([kind,f'{base} de {lug} {num[key]}',round(c[0],1),round(c[1],1),cells[i][1]])
from collections import Counter
cnt=Counter((where((s[2],s[3])),s[0]) for s in svc)
for g in quota:print(g,[cnt[(g,k)] for k in 'hpbe'])
d['svc']=svc
d['dip']=[[round(x,1),round(y,1)] for x,y in DIP.exterior.coords]
json.dump(d,open('data4s.json','w'),ensure_ascii=False,separators=(',',':'))
