import json,math,random,re
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
from shapely.prepared import prep
d=json.load(open('data4.json'))
def warp(x,y):return (x,y)
def iwarp(x,y):return (x,y)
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
SOFT=('lm','uni','corp','ind','park')
fijo=lambda a:a['t'] not in SOFT or a['n'].startswith(('Casa de Gobierno','Jardín de los'))
used=[Polygon(a['p']).buffer(1) for a in d['areas'] if fijo(a)]+[Point(x,y).buffer(r+1) for x,y,r,_ in d['plazas']]
used=unary_union(used+[wood.buffer(1.8)])
roads=unary_union([LineString(r['p']).buffer(r['w']/2+.3) for r in d['roads'] if len(r['p'])>1])
fronts=unary_union([LineString(p).buffer(w/2+1.25) for p,w in d['fr'] if len(p)>1])
bad=prep(unary_union([used,wood,water,rivers.buffer(1.5),roads,fronts]))
cells=[];KEY={}
for si,s in enumerate(d['sec']):
    if s['k']=='ind':pass
    sp=prep(evenodd(s['d']));c,n=math.cos(s['a']),math.sin(s['a']);w,h=s['w'],s['h']
    rot=lambda x,y:(x*c+y*n,-x*n+y*c);un=lambda u,v:warp(u*c-v*n,u*n+v*c)
    x0,y0,x1,y1=s['b'];pts=[rot(*iwarp(*p)) for p in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]
    us=[p[0] for p in pts];vs=[p[1] for p in pts]
    for i in range(math.floor(min(us)/w)-2,math.floor(max(us)/w)+3):
        for j in range(math.floor(min(vs)/h)-2,math.floor(max(vs)/h)+3):
            q=[un(i*w+.55,j*h+.55),un((i+1)*w-.55,j*h+.55),un((i+1)*w-.55,(j+1)*h-.55),un(i*w+.55,(j+1)*h-.55)]
            ctr=un((i+.5)*w,(j+.5)*h)
            P=Polygon(q)
            if not sp.contains(P):continue
            if bad.intersects(P):continue
            cells.append((ctr,[[round(a,2),round(b,2)] for a,b in q],w*h));KEY[(si,i,j)]=len(cells)-1
print('manzanas libres',len(cells))
R=random.Random(7);taken=set()
# recintos encajados en manzanas de la trama local: no cortan avenidas ni quedan sueltos
INV={v:k for k,v in KEY.items()}
def edge(si,i,j,nx,ny):
    s=d['sec'][si];c,n=math.cos(s['a']),math.sin(s['a']);w,h=s['w'],s['h']
    u0,v0,u1,v1=i*w+.55,j*h+.55,(i+nx)*w-.55,(j+ny)*h-.55
    un=lambda u,v:[round(t,2) for t in warp(u*c-v*n,u*n+v*c)]
    q=[un(u0,v0),un(u1,v0),un(u1,v1),un(u0,v1)];P=[]
    for (a,b),(e,f) in zip([(u0,v0),(u1,v0),(u1,v1),(u0,v1)],[(u1,v0),(u1,v1),(u0,v1),(u0,v0)]):
        m=max(1,int(math.hypot(e-a,f-b)/2))
        P+=[un(a+(e-a)*t/m,b+(f-b)*t/m) for t in range(m)]
    return q,P
GRANDE={'uni':(4,3),'corp':(3,2),'ind':(3,2)}
orden=sorted((a for a in d['areas'] if not fijo(a)),key=lambda a:a['n'].startswith('Parque'))
for a in orden:
    xs=[p[0] for p in a['p']];ys=[p[1] for p in a['p']];W_,H_=max(xs)-min(xs),max(ys)-min(ys);c0=(a['x'],a['y'])
    cerca=sorted(range(len(cells)),key=lambda i:math.dist(cells[i][0],c0))[:1500];done=False
    s0=d['sec'][INV[cerca[0]][0]]
    if a['t']=='lm':nx,ny=1,1
    elif a['t'] in GRANDE:nx,ny=GRANDE[a['t']]
    else:nx,ny=max(1,min(4,round(W_/s0['w']))),max(1,min(3,round(H_/s0['h'])))
    while not done:
        for i in cerca:
            si,ci,cj=INV[i]
            blk=[KEY.get((si,ci+p,cj+q)) for p in range(nx) for q in range(ny)]
            if any(b is None or b in taken for b in blk):continue
            taken.update(blk);q,P=edge(si,ci,cj,nx,ny)
            cx_=sum(cells[b][0][0] for b in blk)/len(blk);cy_=sum(cells[b][0][1] for b in blk)/len(blk)
            a.update(x=round(cx_,1),y=round(cy_,1),p=P,q=q)
            if a['t'] in GRANDE:a['bl']=[cells[b][1] for b in blk]
            for pl_ in d['places']:
                if pl_['n']==a['n']:pl_.update(x=a['x'],y=a['y'])
            done=True;break
        if not done:
            if nx>1 and nx>=ny:nx-=1
            elif ny>1:ny-=1
            else:print('sin encajar',a['n']);break
print('recintos encajados',len(orden))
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
# instituciones de gobierno (Constitucion art. 16, Potestad Publica, Servicios publicos, Sistema Electoral)
def sede(nombre,centro,radio):
    pool=[i for i in range(len(cells)) if i not in taken and math.dist(cells[i][0],centro)<radio and not DIP.contains(Point(cells[i][0]))]
    ya=[(x['x'],x['y']) for x in d['areas'] if x.get('gob')]
    i=max(R.sample(pool,min(60,len(pool))),key=lambda i:min([math.dist(cells[i][0],p) for p in ya] or [0]))
    taken.add(i);pinned(nombre,i,21);d['areas'][-1]['gob']=1
MIN=['Defensa y Guerra','Finanzas y Crédito','Infraestructura','Salud e Investigación','Educación y Cultura','Trabajo','Ambiente y Agricultura','Energía','Justicia','Turismo']
cg=(gob['x'],gob['y'])
for n in ['Secord']+['Ministerio de '+m for m in MIN]+['Instituto Nacional Electoral','Organización Nacional General de Servicios','ONP Nacional','ONP Judicial','ONP Informática']:sede(n,cg,110)
j=spread(indip,1)[0];pinned('Ministerio de Relaciones Exteriores',j,21)
T_={t['n']:(t['x'],t['y']) for t in d['towns']}
for n in ['Secretaría Estatal de Or','Congreso Estatal de Or','Presidencia del Distrito de Orma','Secretaría Metropolitana de Orma','ONP Estatal de Or','ONS Estatal de Or']:sede(n,T_['Orma'],75)
for c_ in ['Gormeros','Seneca']:sede('Secretaría Metropolitana de '+c_,T_[c_],30)
for r_ in ['Ormavostokan','Kravi','Tlomebris','Sälbell']:sede('Secretaría Regional de '+r_,T_[r_],30)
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
big={'C.A.':(70,20,8,0),'Orma':(52,20,8,0),'Gormeros':(46,20,8,0),'Seneca':(46,20,8,0)}
pobs=[t['n'] for t in towns if t['t']!='city']
quota=dict(big)
for k,tot in enumerate((16,11,4)):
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

# institutos: Ley del Sistema Educativo (arts. 12-14) y estimacion del Anexo I
# orden: Prep. Escolar, Basica, Preparatoria, Superior, Universal, Especial
NUM={'C.A.':(1340,520,540,430,60,174),'capital':(410,160,165,135,25,54),'principal':(34,13,25,25,25,15),'reg':(7,5,25,25,25,15),'pob':(5,5,25,25,25,15)}
VAR=['Técnico','Tecnológico','Gubernamental','Privado','Cultural']
def lista(n):
    out=[(0,None)]*n[0]+[(1,None)]*n[1]
    for lv in (2,3,4):out+=[(lv,VAR[i%5]) for i in range(n[lv])]
    out+=[(i%5,'Especial') for i in range(n[5])]
    return out
region={}
for r,ps in {'Ormavostokan':('Nyav','Aurven'),'Kravi':('Dunor','Tlemorchal'),'Tlomebris':('Belmar','Särmell'),'Sälbell':('Karsin','Lenomallo')}.items():
    region[r]=r
    for p in ps:region[p]=r
def morton(i):
    x,y=(int((v+6000)/4) for v in cells[i][0]);m=0
    for b in range(13):m|=((x>>b)&1)<<(2*b)|((y>>b)&1)<<(2*b+1)
    return m
NIV=['de Preparación Escolar','de Educación Básica','de Educación Preparatoria','de Educación Superior','de Educación Universal']
ed=[];num={}
for g in ['C.A.','Orma','Gormeros','Seneca']+pobs:
    t=next((t for t in towns if t['n']==g),None)
    kind=g if g=='C.A.' else 'capital' if g=='Orma' else 'principal' if t['t']=='city' else t['t']
    L_=lista(NUM[kind])
    bloques=[[x] for x in L_];R.shuffle(bloques)  # un instituto por manzana
    lugar='la Ciudad Autónoma de Or' if g=='C.A.' else region.get(g,g)
    pool=sorted((i for i in grp.get(g,[]) if i not in taken),key=morton);nb=len(bloques)
    if len(pool)<nb and t:pool=sorted((i for i in range(len(cells)) if i not in taken and math.dist(cells[i][0],(t['x'],t['y']))<t['r']*2.5),key=morton)
    assert len(pool)>=nb,(g,len(pool),nb)
    step=len(pool)/nb
    sel_=[pool[int(k*step+R.random()*step*.8)] for k in range(nb)];taken.update(sel_)
    for k,i in enumerate(sel_):
        items_=[]
        for lv,v in bloques[k]:
            nom=' '.join(x for x in ['Instituto',v,NIV[lv],'de',lugar] if x)
            num[nom]=num.get(nom,0)+1;items_.append([lv,f'{nom}, n.º {num[nom]}'])
        ed.append([cells[i][1],items_])
    print(g,len(L_),'institutos en',nb,'manzanas de',len(pool))
# Instituto Gubernamental Superior estatal (art. 14), en la capital del Estado
i=near(next((t['x'],t['y']) for t in towns if t['n']=='Orma'),1,grp['Orma'])[0]
pinned('Instituto Gubernamental Superior de Or',i,7)
d['ed']=ed
UNI='Instituto Gubernamental Universal de la Ciudad Autónoma de Or'
for x in d['areas']+d['places']:
    if x['n']=='Universidad de Or':x['n']=UNI
import random
exec(open('poi.py').read())
from collections import Counter
cnt=Counter((where((s[2],s[3])),s[0]) for s in svc)
for g in quota:print(g,[cnt[(g,k)] for k in 'hpbe'])
d['svc']=svc
exec(open('calles.py').read())
d['dip']=[[round(x,1),round(y,1)] for x,y in DIP.exterior.coords]
exec(open('nat.py').read())
json.dump(d,open('data4s.json','w'),ensure_ascii=False,separators=(',',':'))
