import shapely
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
from shapely.prepared import prep
from shapely import affinity
_src=open('build2.py').read()
exec(_src[:_src.index('# ---------- ciudades')])
from shapely.geometry import MultiPoint,MultiLineString
rng=random.Random(2026)
rn=lambda p:(round(float(p[0]),1),round(float(p[1]),1))
def warp(c):
    x=c[:,0];y=c[:,1]
    return np.c_[x+20*np.sin(y/97)+8*np.sin((x+y)/41+1),y+20*np.sin(x/113+2)+8*np.sin((x-y)/53)]
# ---- parcelas reservadas ----
OCC=(WM>0).astype(np.uint8);STRICT=((SM>0)|(FM>0)).astype(np.uint8)
LOTS=[];areas=[];places=[]
def integral(m):return cv2.integral(m)
def rsum(I,x0,y0,x1,y1):
    i0,j0,i1,j1=int(x0-bx0),int(y0-by0),int(x1-bx0),int(y1-by0)
    return I[j1,i1]-I[j0,i1]-I[j1,i0]+I[j0,i0]
def find(poly,pos,w,h,strict=False,gap=5,ok=lambda x,y:True,maxr=420):
    m=OCC|STRICT if strict else OCC
    I=integral(m);pp=prep(poly)
    for r in range(0,maxr,3):
        n=max(1,int(6.28*r/3))
        for k in range(n):
            x=pos[0]+r*math.cos(k/n*6.283);y=pos[1]+r*math.sin(k/n*6.283)
            a,b,c,d=x-w/2-gap,y-h/2-gap,x+w/2+gap,y+h/2+gap
            if rsum(I,a,b,c,d)==0 and ok(x,y) and pp.contains(box(a,b,c,d)):return (round(x,1),round(y,1))
    return None
def rect(c,w,h):return [rn(p) for p in [(c[0]-w/2,c[1]-h/2),(c[0]+w/2,c[1]-h/2),(c[0]+w/2,c[1]+h/2),(c[0]-w/2,c[1]+h/2)]]
def occupy(q,m=2):
    cv2.fillPoly(OCC,[pix(Polygon(q).buffer(m,join_style=2).exterior.coords)],1)
PARCELS=[]
def parcel(q):PARCELS.append(Polygon(q));occupy(q,3)
def add(name,poly,pos,w,h,t,kind=None,strict=False,pin=True,k='',ok=lambda x,y:True):
    c=find(poly,pos,w,h,strict,ok=ok)
    if not c:raise SystemExit('sin parcela: '+name)
    q=rect(c,w,h);parcel(q)
    if pin:places.append({'n':name,'x':c[0],'y':c[1],'k':k})
    areas.append({'n':name,'t':t,'x':c[0],'y':c[1],'p':[list(p) for p in q]})
    if kind:LOTS.append([v for p in q for v in p]+[kind])
    return c
old={p['n']:(p['x'],p['y']) for p in D['places']};oa={a['n']:(a['x'],a['y']) for a in D['areas']}
CA=city
ia=add('Aeropuerto Internacional',CA,old['Aeropuerto Internacional'],140,80,'air',strict=True,k=15) if False else None
# aeropuertos: sin agua ni arroyos; el bosque no bloquea
STRICT0=STRICT;STRICT=(SM>0).astype(np.uint8)
for nm,w,h,k in [('Aeropuerto Internacional',128,72,15),('Aeropuerto Ejecutivo de Anegodra',68,34,3)]:
    add(nm,CA,old[nm],w,h,'air',strict=True,k=k)
STRICT=STRICT0
ia=(places[0]['x'],places[0]['y']);ea=(places[1]['x'],places[1]['y'])
# puerto
def bank(x,y):
    while x>-800 and not at(WM,x,y):x-=1
    return x
def wide(x,y):   # primera orilla de un cauce ancho (no una laguna)
    while x>-800 and not all(at(WM,x-d,y) for d in range(0,13,2)):x-=1
    return x
best=None
for y in range(560,1000,4):
    bs=[wide(520,y+d) for d in range(-22,23,4)]
    if min(bs)<=-800 or max(bs)-min(bs)>12:continue
    x=max(bs)
    if not OCC[pix([(x+2,y-22),(x+19,y+22)])[0][1]:pix([(x+2,y-22),(x+19,y+22)])[1][1],pix([(x+2,y-22),(x+19,y+22)])[0][0]:pix([(x+2,y-22),(x+19,y+22)])[1][0]].any():
        sc=abs(y-745)
        if not best or sc<best[0]:best=(sc,x,y)
_,px0,py0=best;print('puerto',px0,py0)
q=[rn(p) for p in [(px0+2,py0-22),(px0+18,py0-22),(px0+18,py0+22),(px0+2,py0+22)]];parcel(q)
pc=(px0+10,py0);places.append({'n':'Puerto fluvial','x':pc[0],'y':py0,'k':16});areas.append({'n':'Puerto fluvial','t':'gov','x':pc[0],'y':py0,'p':[list(p) for p in q]})
piers=[[[round(px0+2,1),y],[round(wide(px0,y)-6,1),y]] for y in (py0-16,py0-5,py0+5,py0+16)]
quay=[[px0+1,py0-20],[px0+1,py0+20]]
# sitios nativos
def circle(c,r):return [rn((c[0]+r*math.cos(i/24*6.283),c[1]+r*math.sin(i/24*6.283))) for i in range(24)]
c=ax(-90.0644,38.6539);q=circle(c,44);parcel(q);areas.append({'n':'Túmulos de Cahokia','t':'park','x':round(c[0]),'y':round(c[1]),'p':[list(p) for p in q]})
add('Túmulo Esmeralda',CA,ax(-89.7858,38.6306),10,9,'park',pin=False)
pass
# cuatro palacios: cuatro manzanas juntas, separadas por calles
W4,H4,G4=13,11,3.4
c=find(CA,old['Los cuatro palacios'],2*W4+G4,2*H4+G4,True)
for nm,dx,dy in [('Palacio de Primavera',-1,-1),('Palacio de Verano',1,-1),('Palacio de Otoño',-1,1),('Palacio de Invierno',1,1)]:
    cc=(round(c[0]+dx*(W4+G4)/2,1),round(c[1]+dy*(H4+G4)/2,1));q=rect(cc,W4,H4);PARCELS.append(Polygon(q))
    places.append({'n':nm,'x':cc[0],'y':cc[1],'k':2});areas.append({'n':nm,'t':'gov','x':cc[0],'y':cc[1],'p':[list(p) for p in q]});LOTS.append([v for p in q for v in p]+['lm'])
occupy(rect(c,2*W4+G4,2*H4+G4),4);four=c
for nm in ['Casa de Gobierno','Bolsa Nacional','Natsionbank','Instituto Literario Sten','Instituto Cultural Universal','Museo Douttin','Dansblau','Dansrot']:
    add(nm,CA,old[nm],9,8,'gov','lm')
add('Universidad de Or',CA,oa['Universidad de Or'],58,44,'uni',k=7)
for nm,w,h in [('Spardt Haelas',28,20),('Spardt fon Ogsyn',26,20),('Pisokma Oor',20,16)]:add(nm,CA,old[nm],w,h,'park')
for n in range(1,12):add(f'Parque {n}',CA,oa[f'Parque {n}'],rng.randint(9,14),rng.randint(8,11),'park',pin=False)
pos={p['n']:(p['x'],p['y']) for p in places}
center=pos['Casa de Gobierno']
civic=[pos[n] for n in ['Casa de Gobierno','Bolsa Nacional','Natsionbank']]+[four]
far=lambda d:(lambda x,y:all(math.dist((x,y),p)>d for p in civic))
ZONE=[]   # (tipo,x,y,radio)
cnt={}
def campus(poly,pos_,kind,w,h,town='CA',ok=lambda x,y:True):
    c=find(poly,pos_,w,h,False,gap=3,ok=ok,maxr=260)
    if not c:return print('sin recinto',town,kind)
    q=rect(c,w,h);parcel(q);LOTS.append([v for p in q for v in p]+[kind])
    cnt[kind,town]=cnt.get((kind,town),0)+1
    nm=('Parque empresarial ' if kind=='corp' else 'Parque industrial ')+(str(cnt[kind,town]) if town=='CA' else 'de '+town)
    areas.append({'n':nm,'t':'park' if kind=='corp' else 'ind','x':c[0],'y':c[1],'p':[list(p) for p in q]})
    ZONE.append((kind,c[0],c[1],max(w,h)*(1.25 if kind=='ind' else .8)))
# industria: junto a puerto, aeropuertos y salida sureste; lejos del centro civico
campus(CA,(pc[0]+70,pc[1]+140),'ind',50,36,ok=far(170))
campus(CA,(ia[0]-10,ia[1]+85),'ind',56,38,ok=far(230))
campus(CA,(1560,1430),'ind',60,42,ok=far(300))
for p_ in [((center[0]+ia[0])/2,(center[1]+ia[1])/2),(ea[0]+120,ea[1]+30),(1420,780)]:campus(CA,p_,'corp',44,32,ok=far(150))
# ---- barrios ----
def vor(poly,sp,seed):
    q=random.Random(seed);x0,y0,x1,y1=poly.bounds;pts=[]
    j=0;y=y0-sp
    while y<y1+sp:
        x=x0-sp+(j%2)*sp/2
        while x<x1+sp:
            pts.append((x+q.uniform(-.55,.55)*sp,y+q.uniform(-.55,.55)*sp));x+=sp*.82
        y+=sp*.72;j+=1
    cells=list(shapely.voronoi_polygons(MultiPoint(pts)).geoms)
    tr=STRtree(cells);used_=set();merged=[]
    for i,c in enumerate(cells):
        if i in used_:continue
        used_.add(i);size=q.choice([1,1,2,2,2,3,4]);cur=c
        while size>1:
            nb=[j for j in tr.query(cur,predicate='intersects') if j not in used_ and cur.intersection(cells[j]).length>6]
            if not nb:break
            j=q.choice(nb);used_.add(j);cur=cur.union(cells[j]);size-=1
        merged.append(cur)
    cells=merged
    out=[]
    for c in cells:
        if not c.intersects(poly):continue
        w=shapely.transform(shapely.segmentize(c,5),warp).buffer(0)
        for g in parts(w.intersection(poly)):
            if g.area>60:out.append(g)
    return out
def noise(x,y,a):return math.sin(x/230+a)*math.cos(y/190-a*2)+math.sin((x+y)/310+a*3)*.6
def lines_in(g,kind,ang,seed):
    q=random.Random(seed);cx,cy=g.centroid.coords[0]
    R=max(g.bounds[2]-g.bounds[0],g.bounds[3]-g.bounds[1])*.75+4
    out=[]
    def fam(sp,vert,amp=0,wl=18,ph=0,jit=.15):
        t=-R+q.uniform(1,sp)
        while t<R:
            pts=[]
            for i in range(int(2*R/3)+2):
                u=-R+i*3;v=t+amp*math.sin(u/wl+ph+t*.04)
                pts.append((v,u) if vert else (u,v))
            out.append(LineString(pts));t+=sp*q.uniform(1-jit,1+jit)
    if kind=='grid':fam(5.6,False);fam(11,True,jit=.3)
    elif kind=='centro':fam(5,False,.7,9);fam(6.5,True,.7,11,2,.35);out.append(LineString([(-R,-R*q.uniform(.4,.9)),(R,R*q.uniform(.4,.9))]))
    elif kind=='curvo':ph=q.uniform(0,6);fam(6.4,False,4.5,13,ph,.1);fam(17,True,3,11,ph+1,.25)
    elif kind=='radial':
        r=6
        while r<R:
            out.append(LineString([(r*math.cos(i/36*6.2832),r*math.sin(i/36*6.2832)) for i in range(37)]));r+=6
        n=q.randint(6,8)
        for i in range(n):
            a=i/n*6.283;out.append(LineString([(3*math.cos(a),3*math.sin(a)),(R*math.cos(a),R*math.sin(a))]))
        out.append(LineString([(6*math.cos(i/36*6.2832),6*math.sin(i/36*6.2832)) for i in range(37)]))
    elif kind=='cerrada':
        ph=q.uniform(0,6);spine=[(u,4*math.sin(u/14+ph)) for u in np.arange(-R,R+1,3)]
        out.append(LineString(spine))
        for u,v in spine[2::3]:
            for s in(-1,1):
                if q.random()<.15:continue
                L=q.uniform(9,R*.85);bend=q.uniform(-5,5)
                ex,ey=u+bend,v+s*L
                out.append(LineString([(u,v),(u+bend*.3,v+s*L*.55),(ex,ey)]))
                out.append(LineString([(ex+1.4*math.cos(i/10*6.283),ey+s*1.4+1.4*math.sin(i/10*6.283)) for i in range(11)]))
    elif kind=='ind':fam(17,False,jit=.2);fam(24,True,jit=.2)
    elif kind=='corp':
        inner=g.buffer(-8)
        for p in parts(inner):out.append(None) if False else None
        loops=[LineString(shapely.segmentize(p,4).exterior.coords) for p in parts(inner)]
        rot=[affinity.rotate(LineString([(cx-R,cy),(cx+R,cy)]),ang,origin=(cx,cy),use_radians=True)]
        return loops+rot
    else:return []
    out=[o for o in out if o is not None]
    return [affinity.translate(affinity.rotate(l,ang,origin=(0,0),use_radians=True),cx,cy) for l in out]
def extend(l,e=.7):
    c=list(l.coords)
    def ext(a,b):
        d=math.dist(a,b) or 1;return (a[0]+(a[0]-b[0])/d*e,a[1]+(a[1]-b[1])/d*e)
    return LineString([ext(c[0],c[1])]+c[1:-1]+[ext(c[-1],c[-2])]) if len(c)>1 else l
waterU=unary_union(water);WB=waterU.buffer(1.2)
STREETS=[];HB=[];GRAPHS={}
def build_town(name,poly,sp,types,seed):
    hoods=vor(poly,sp,seed);excl=unary_union([p.buffer(1.7,join_style=2) for p in PARCELS if p.intersects(poly.buffer(20))])
    water_=WB.intersection(poly.buffer(30))
    info=[]
    for i,g in enumerate(hoods):
        x,y=g.centroid.coords[0]
        sm=[(x+a,y+b) for a in(-14,-7,0,7,14) for b in(-14,-7,0,7,14)]
        wood_=sum(at(FM,*p) for p in sm)/25
        kind=types(x,y,wood_)
        info.append(kind)
    allb=unary_union([g.boundary for g,k in zip(hoods,info) if k!='rural'] or [poly.boundary])
    rur=[g.boundary for g,k in zip(hoods,info) if k=='rural']
    if rur:
        extra=unary_union(rur).difference(allb.buffer(.1))
        allb=unary_union([allb]+[l for j,l in enumerate(parts(linemerge(extra) if extra.geom_type!='LineString' else extra,'LineString')) if j%3==0])
    art=[]
    merged=allb if allb.geom_type=='LineString' else linemerge(allb)
    for l in parts(merged,'LineString'):
        for s in parts(l.difference(excl),'LineString'):
            w=s.intersection(water_)
            if w.length>13:art+=[q for q in parts(s.difference(water_),'LineString') if q.length>3]
            elif s.length>2:art.append(s)
    loc=[]
    keep=prep(poly.buffer(1))
    for i,(g,k) in enumerate(zip(hoods,info)):
        if k in('verde','rural'):continue
        x,y=g.centroid.coords[0]
        ang=noise(x,y,1.7)*1.1+random.Random(seed*991+i).uniform(-.25,.25)
        for l in lines_in(g,k,ang,seed*131+i):
            for s in parts(l.intersection(g),'LineString'):
                for t in parts(s.difference(excl).difference(water_),'LineString'):
                    if t.length>3:loc.append((t,k))
        HB.append((g,k))
    for g,k in zip(hoods,info):
        if k in('verde','rural'):HB.append((g,k))
    rings=[]
    for p in PARCELS:
        if poly.contains(p.centroid):
            r=LineString(p.buffer(1.7,join_style=2).simplify(.3).exterior.coords)
            rings+=[q for q in parts(r.difference(water_),'LineString')]
    L=[(extend(l),'art') for l in art]+[(l,'art') for l in rings]+[(extend(l),k) for l,k in loc]
    geoms=[l for l,_ in L]
    tree=STRtree(geoms);I,J=tree.query(geoms,predicate='intersects')
    add_=[dict() for _ in geoms]
    m=I<J;I,J=I[m],J[m]
    inter=shapely.intersection(np.array(geoms,object)[I],np.array(geoms,object)[J])
    for i,j,g in zip(I,J,inter):
        for c in shapely.get_coordinates(g):
            p=rn(c)
            add_[i][p]=geoms[i].project(Point(c));add_[j][p]=geoms[j].project(Point(c))
    out=[]
    for (l,k),ex in zip(L,add_):
        pts={}
        d=0;cs=list(l.coords)
        seq=[]
        for n,c in enumerate(cs):
            if n:d+=math.dist(cs[n-1],c)
            seq.append((d,rn(c)))
        seq+=[(v,p) for p,v in ex.items()]
        seq.sort()
        line=[]
        for _,p in seq:
            if not line or line[-1]!=p:line.append(p)
        if len(line)>1:out.append((line,k))
    # solo la red conectada
    par={}
    def f(a):
        while par.setdefault(a,a)!=a:par[a]=par[par[a]];a=par[a]
        return a
    for l,_ in out:
        for a,b in zip(l,l[1:]):par[f(a)]=f(b)
    from collections import Counter
    main=Counter(f(p) for p in list(par)).most_common(1)[0][0]
    out=[(l,k) for l,k in out if f(l[0])==main]
    G={}
    for l,k in out:
        if k=='art':
            for a,b in zip(l,l[1:]):G.setdefault(a,set()).add(b);G.setdefault(b,set()).add(a)
    # red principal de avenidas
    seen=set();best=set()
    for n0 in G:
        if n0 in seen:continue
        comp={n0};st=[n0]
        while st:
            for v in G[st.pop()]:
                if v not in comp:comp.add(v);st.append(v)
        seen|=comp
        if len(comp)>len(best):best=comp
    GRAPHS[name]={n:G[n] for n in best}
    na=nc=0;suf='' if name=='CA' else f', {name}'
    for l,k in out:
        if k=='art':na+=1;STREETS.append((l,f'Avenida {na}{suf}','art'))
        else:nc+=1;STREETS.append((l,f'Calle {nc}{suf}',k))
    print(name,'barrios',len(hoods),'avenidas',na,'calles',nc)
def near_zone(x,y):
    for t,zx,zy,r in ZONE:
        if math.dist((x,y),(zx,zy))<r:return t
def types_ca(x,y,w):
    if w>.45:return 'verde'
    z=near_zone(x,y)
    if z:return z
    dc=min(math.dist((x,y),p) for p in civic)
    if dc<75:return 'centro'
    n=noise(x,y,.6)
    if dc>430 and noise(x,y,4)>.45:return 'rural'
    if min(math.dist((x,y),p) for p in PLAZAS)<34:return 'radial'
    if dc<230:return 'grid' if n>.2 else 'centro' if dc<130 else 'curvo'
    if dc<480:return 'curvo' if n>-.1 else 'grid'
    return 'cerrada' if n>-.1 else 'curvo'
PLAZAS=[(center[0]-150,center[1]+120),(center[0]+260,center[1]-90),(center[0]+120,center[1]+310)]
build_town('CA',city,44,types_ca,7)
# ---- distrito ----
def blob(c,r,seed):
    q=random.Random(seed)
    return Polygon([(c[0]+math.cos(i/18*6.283)*r*q.uniform(.72,1.28),c[1]+math.sin(i/18*6.283)*r*q.uniform(.72,1.28)) for i in range(18)])
specs=[(n,p,rad[n]*40,'city') for n,p in C.items()]+[(n,c,95,'reg') for n,(c,ps,xy) in R.items()]+[(p,q,60,'pob') for n,(c,ps,xy) in R.items() for p,q in zip(ps,xy)]
tinfo=[];TP=[]
for si,(n,p,r,t) in enumerate(specs):
    c=A2(p);poly=blob(c,r,n).difference(city.buffer(8));poly=max(parts(poly),key=lambda g:g.area)
    ZONE.clear()
    if t=='city':
        campus(poly,(c[0]+r*.6,c[1]+r*.3),'ind',40,28,n);campus(poly,(c[0]-r*.55,c[1]-r*.4),'corp',34,24,n)
    elif t=='reg':campus(poly,(c[0]+r*.55,c[1]+r*.1),'ind',26,18,n)
    if t!='pob':
        q=find(poly,(c[0]-12,c[1]+18),14,11)
        if q:
            qq=rect(q,14,11);parcel(qq);areas.append({'n':'Parque de '+n,'t':'park','x':q[0],'y':q[1],'p':[list(v) for v in qq]})
    def types(x,y,w,c=c,r=r,t=t):
        if w>.45:return 'verde'
        z=near_zone(x,y)
        if z:return z
        d=math.dist((x,y),c)
        if d<r*.3 or (t=='pob' and d<28):return 'centro'
        if d>r*.68:return 'cerrada' if noise(x,y,2)>0 else 'curvo'
        return 'grid' if noise(x,y,3)>.1 else 'curvo'
    build_town(n,poly,42 if r>120 else 34,types,si+11);TP.append((n,poly,c))
    tinfo.append({'n':n,'t':t,'x':round(c[0]),'y':round(c[1]),'r':round(r)})
# parques de barrio ya reservados antes del trazado
# ---- vias ----
def gpath(G,a,b,used):
    a=min(G,key=lambda q:math.dist(q,a));b=min(G,key=lambda q:math.dist(q,b))
    h=[(0,a)];best={a:0};pr={}
    while h:
        d,u=heapq.heappop(h)
        if u==b:break
        if d>best[u]:continue
        for v in G[u]:
            nd=d+math.dist(u,v)*(.35 if frozenset((u,v)) in used else 1)
            if nd<best.get(v,1e18):best[v]=nd;pr[v]=u;heapq.heappush(h,(nd,v))
    if b!=a and b not in pr:return []
    p=[b]
    while p[-1]!=a:p.append(pr[p[-1]])
    used.update(frozenset(e) for e in zip(p,p[1:]))
    return [list(x) for x in p[::-1]]
used=set()
hubpt=min(GRAPHS['CA'],key=lambda q:math.dist(q,(1000,900)))
polysT=[('CA',city,hubpt)]+TP
allt=unary_union([p for _,p,_ in polysT])
ROADS=[];HW=[]
def clipped(pl,out):
    l=LineString([A2(p) for p in pl])
    for g in parts(l.difference(allt),'LineString'):
        if g.length<2:continue
        cs=[[round(x,1),round(y,1)] for x,y in g.simplify(1.5).coords]
        for ins in(True,False):
            q=cs[0] if ins else cs[-1]
            for n,poly,c in polysT:
                if poly.boundary.distance(Point(q))<1.2:
                    path=gpath(GRAPHS[n],q,c,used)
                    if path:cs=path[::-1]+cs if ins else cs+path
                    break
        out.append(cs)
for pl in minor+[route((1,0),C[n]) for n in C]:clipped(pl,ROADS)
for pl in maj:clipped(pl,HW)
for p in [ia,ea,(pc[0]+30,pc[1]),pos['Universidad de Or']]:
    q=gpath(GRAPHS['CA'],p,hubpt,used)
    if q:HW.append(q)
HW=[[[round(x,1),round(y,1)] for x,y in cha(cha(list(LineString(l).simplify(7).coords)))] for l in HW if len(l)>1]
_a=_src.index('# ---- regiones ----');_b=_src.index('out=dict(city=')
exec(_src[_a:_b])
# barrios para el fondo y arbolado
hoods={}
for g,k in HB:
    for p in parts(g.simplify(1.2)):
        hoods.setdefault(k,[]).append('M'+'L'.join(f'{x:.0f} {y:.0f}' for x,y in list(p.exterior.coords)[:-1])+'Z')
for s in sites:s[2]=s[2].split(' (')[0]
rel=lambda l:[v for p in l for v in p]
out=dict(city=D['city'],zones=zones,metro=D['metro'],places=places,areas=areas,lots=LOTS,
 st=[[list(p) for p in l] for l,n,k in STREETS]+ROADS,stn=[n for l,n,k in STREETS]+[f'Carretera {i+1}' for i in range(len(ROADS))],
 stk=[k for l,n,k in STREETS]+['road']*len(ROADS),av=HW,hoods={k:''.join(v) for k,v in hoods.items()},
 terr=[[round(v) for v in p] for p in terrA.simplify(3).exterior.coords],regl=cr,regs=regs,towns=tinfo,sites=sites,nl=nl,piers=piers,quay=quay,
 nat={'water':''.join(map(path_,water)),'wood':''.join(map(path_,wood)),'river':lp(rl_),'stream':lp(sl_),'west':''.join(path_(q) for q in parts(westP.simplify(3))),'relief':relief,'box':[bx0,by0,f.shape[1]/S_,f.shape[0]/S_]})
json.dump(out,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
for p in places:
    if p['k'] in(3,15):print(p['n'],'agua o arroyos:',int(SM[mask([Polygon(next(a for a in areas if a['n']==p['n'])['p']).buffer(-2)])>0].sum()))
bad=[a['n'] for a in areas if any(LineString(l).intersects(Polygon(a['p']).buffer(-1)) for l,n,k in STREETS)]
print('recintos cruzados por calles:',bad,'| autopistas',len(HW),'carreteras',len(ROADS))
