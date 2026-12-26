import json,math,random,pickle,gzip,heapq,base64,numpy as np,cv2
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
exec(open('orma.py').read())        # distrito: terr, C, R, rad, minor, maj, chains, own, naturaleza
LAT,LON=38.6249516,-90.1800812;U=111320/25
ax=lambda lon,lat:(345+(lon-LON)*K*U, 975-(lat-LAT)*U)
A2=lambda p:ax(LON0+p[0]/KX,LAT0+p[1]/KY)     # km -> app
base=open('base.html').read();i0=base.index('const D=')+8
D,_=json.JSONDecoder().raw_decode(base[i0:])
city=Polygon(D['city']).buffer(0)
terrA=Polygon([A2(p) for p in terr]).buffer(0)
bx0,by0,bx1,by1=[int(v) for v in terrA.union(city).bounds];bx0-=500;by0-=400;bx1+=500;by1+=400
BOX=box(bx0,by0,bx1,by1);RW,RH=bx1-bx0,by1-by0
pix=lambda cs:np.array([(x-bx0,y-by0) for x,y in cs],np.int32)
def parts(g,t='Polygon'):
    if g.is_empty:return []
    if g.geom_type==t:return [g]
    return [q for x in getattr(g,'geoms',[]) for q in parts(x,t)]
cbox=city.envelope.buffer(100)
def polys(kind,mi,mo):
    out=[]
    for rec in N[kind]:
        for o,ins in rec[-1]:
            p=Polygon([ax(*c) for c in o],[[ax(*c) for c in i] for i in ins if len(i)>3])
            if not p.is_valid:p=p.buffer(0)
            if not p.intersects(BOX):continue
            near=p.intersects(cbox)
            for q in parts(p.intersection(BOX).simplify(1.5 if near else 5)):
                if q.area>(mi if near else mo):out.append(q)
    return out
water=polys('water',20,300);wood=polys('wood',150,900)
def mask(ps):
    m=np.zeros((RH,RW),np.uint8)
    for p in ps:
        rings=[pix(p.exterior.coords)]+[pix(i.coords) for i in p.interiors]
        cv2.fillPoly(m,rings,1)
    return m
WM=mask(water);FM=mask(wood)
def lines(kind,named):
    out=[]
    for n,c in N[kind]:
        l=LineString([ax(*p) for p in c])
        if l.intersects(BOX) and (n or not named or l.intersects(cbox)):out+=[q for q in parts(l.intersection(BOX).simplify(1.5 if l.intersects(cbox) else 5),'LineString')]
    return out
rl_=lines('river',False);sl_=lines('stream',True)
SM=WM.copy()
for l in rl_+sl_:cv2.polylines(SM,[pix(l.coords)],False,1,3)
def at(m,x,y):
    i,j=int(x-bx0),int(y-by0);return int(m[j,i]) if 0<=i<RW and 0<=j<RH else 1
# ---------- ciudades por manzanas ----------
TYPES=['res','sub','com','ind','corp','park','lm','air','port','site']
CAMP=[]
CELLS=[];STREETS=[];GR={}
rn=lambda p:(round(p[0],1),round(p[1],1))
class Town:
    def __init__(s,name,poly,sx,sy,ang,amp,seed):
        s.name=name;s.poly=poly;s.r=random.Random(seed);s.res={};s.block={}
        cx,cy=poly.centroid.coords[0];ca,sa=math.cos(ang),math.sin(ang)
        def node(i,j):
            u,v=i*sx,j*sy;x,y=cx+u*ca-v*sa,cy+u*sa+v*ca
            return rn((x+amp*math.sin(y/97+seed)+amp*.5*math.sin((x+y)/41),y+amp*math.sin(x/113+seed*2)+amp*.5*math.sin((x-y)/53)))
        s.P=node
        x0,y0,x1,y1=poly.bounds;n=int(max(x1-x0,y1-y0)/min(sx,sy)*.8)+4
        from shapely.prepared import prep
        pp=prep(poly.buffer(-3))
        s.cell={}
        for i in range(-n,n):
            for j in range(-n,n):
                q=[node(i,j),node(i+1,j),node(i+1,j+1),node(i,j+1)]
                if not all(pp.contains(Point(p)) for p in q):continue
                sm=[bil(q,(a+.5)/6,(b+.5)/6) for a in range(6) for b in range(6)]
                w=sum(at(WM,*p) for p in sm)/36;f=sum(at(FM,*p) for p in sm)/36
                if w>.35 or f>.55:continue
                s.cell[i,j]=(q,sum(at(SM,*p) for p in sm)/36,w)
    def center(s,i,j,w,h):
        a=s.P(i,j);b=s.P(i+w,j+h);return ((a[0]+b[0])/2,(a[1]+b[1])/2)
    def fits(s,i,j,w,h,strict):
        for a in range(i,i+w):
            for b in range(j,j+h):
                c=s.cell.get((a,b))
                if c is None or (a,b) in s.res or c[2]>0:return False
                if strict and c[1]>0:return False
        return True
    def reserve(s,pos,w,h,name,kind,strict=False,cells=None):
        if cells is None:
            best=None
            for (i,j) in s.cell:
                if s.fits(i,j,w,h,strict):
                    d=math.dist(s.center(i,j,w,h),pos)
                    if best is None or d<best[0]:best=(d,i,j)
            if not best:raise SystemExit('sin manzana libre: '+name)
            _,i,j=best;cells=[(a,b) for a in range(i,i+w) for b in range(j,j+h)]
        for c in cells:s.res[c]=name;s.block[c]=kind
        xs=[p for c in cells for p in s.cell[c][0]]
        hull=unary_union([Polygon(s.cell[c][0]) for c in cells]).buffer(.3)
        g=max(parts(hull),key=lambda q:q.area)
        c=g.centroid if g.contains(g.centroid) else g.representative_point()
        return (round(c.x,1),round(c.y,1)),[rn(p) for p in g.exterior.coords][:-1]
    def campus(s,pos,kind,w=4,h=3):
        for W_,H_ in [(w,h),(3,3),(3,2),(2,2)]:
            ok=[(math.dist(s.center(i,j,W_,H_),pos),i,j) for i,j in s.cell if s.fits(i,j,W_,H_,False)]
            if ok and min(ok)[0]<130:break
        else:return print('sin recinto',s.name,kind)
        _,i,j=min(ok)
        cells=[(a,b) for a in range(i,i+W_) for b in range(j,j+H_)]
        c,poly=s.reserve(None,W_,H_,f'{kind}{len(CAMP)}','campus',cells=cells)
        q=[s.P(i,j),s.P(i+W_,j),s.P(i+W_,j+H_),s.P(i,j+H_)]
        CELLS.append([v for p in q for v in p]+[TYPES.index(kind)])
        CAMP.append((kind,s.name,c,poly))
    def build(s,hubs):
        for c,(q,st,w) in s.cell.items():
            x=sum(p[0] for p in q)/4;y=sum(p[1] for p in q)/4
            kind=s.block.get(c)
            if kind is None:
                kind=None
                for t,hx,hy,hr in hubs:
                    if math.dist((x,y),(hx,hy))<hr:kind=t;break
                if kind is None:kind='sub' if math.sin(x/170+1)*math.sin(y/140+2)>.25 else 'res'
                CELLS.append([v for p in q for v in p]+[TYPES.index(kind)])
            elif kind=='lm':CELLS.append([v for p in q for v in p]+[TYPES.index('lm')])
        # calles: bordes de manzana, salvo interiores de supermanzanas
        E_={}
        for (i,j) in s.cell:
            for key,nb in [(('h',i,j),(i,j-1)),(('h',i,j+1),(i,j+1)),(('v',i,j),(i-1,j)),(('v',i+1,j),(i+1,j))]:
                if nb in s.res and s.res.get((i,j))==s.res[nb]:continue
                E_[key]=1
        lines_={}
        for t,i,j in E_:
            a,b=s.P(i,j),s.P(i+1,j) if t=='h' else s.P(i,j+1)
            wet=sum(at(WM,a[0]+(b[0]-a[0])*k/10,a[1]+(b[1]-a[1])*k/10) for k in range(11))/11
            if wet*math.dist(a,b)>11:continue
            lines_.setdefault((t,j if t=='h' else i),[]).append((i if t=='h' else j,a,b))
        s.out=[]
        for key in sorted(lines_):
            cur=[]
            for _,a,b in sorted(lines_[key]):
                if cur and cur[-1]!=a:s.out.append((key,cur));cur=[]
                if not cur:cur=[a]
                cur.append(b)
            s.out.append((key,cur))
        G={}
        for key,l in s.out:
            for a,b in zip(l,l[1:]):G.setdefault(a,set()).add(b);G.setdefault(b,set()).add(a)
        seen=set();best=set()
        for n0 in G:
            if n0 in seen:continue
            comp={n0};st=[n0]
            while st:
                for v in G[st.pop()]:
                    if v not in comp:comp.add(v);st.append(v)
            seen|=comp
            if len(comp)>len(best):best=comp
        s.G={n:G[n] for n in best}
        s.out=[(k,l) for k,l in s.out if l[0] in best]
        names={}
        for key,l in s.out:
            nm=names.setdefault(key,len(names)+1)
            STREETS.append(([list(p) for p in l],f'Calle {nm:02d}'+('' if s.name=='CA' else f', {s.name}')))
    def near(s,p):return min(s.G,key=lambda q:math.dist(q,p))
    used=None
    def path(s,a,b):
        a,b=s.near(a),s.near(b);h=[(0,0,a,None)];best={};pr={}
        while h:
            d,_,u,p=heapq.heappop(h)
            if (u,p) in best and best[u,p]<d:continue
            if u==b:
                out=[u]
                st=(u,p)
                while st[1] is not None:out.append(st[1]);st=pr[st]
                if s.used is not None:s.used.update(frozenset(e) for e in zip(out,out[1:]))
                return [list(x) for x in out[::-1]]
            for v in s.G[u]:
                if v==p:continue
                turn=0
                if p is not None:
                    a1=math.atan2(u[1]-p[1],u[0]-p[0]);a2=math.atan2(v[1]-u[1],v[0]-u[0])
                    turn=abs(math.atan2(math.sin(a2-a1),math.cos(a2-a1)))*14
                nd=d+math.dist(u,v)*(.35 if s.used and frozenset((u,v)) in s.used else 1)+turn
                if nd<best.get((v,u),1e18):best[v,u]=nd;pr[v,u]=(u,p);heapq.heappush(h,(nd,random.random(),v,u))
        return []
def bil(q,s,t):
    a=(q[0][0]+(q[1][0]-q[0][0])*s,q[0][1]+(q[1][1]-q[0][1])*s);b=(q[3][0]+(q[2][0]-q[3][0])*s,q[3][1]+(q[2][1]-q[3][1])*s)
    return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
# ---- Ciudad Autonoma ----
ca=Town('CA',city,26,22,.09,9,5)
old={p['n']:(p['x'],p['y']) for p in D['places']}
oa={a['n']:(a['x'],a['y']) for a in D['areas']}
places=[];areas=[]
def add(name,pos,w,h,kind,t,strict=False,pin=True,area=True,k='',cells=None):
    c,poly=ca.reserve(pos,w,h,name,kind,strict,cells)
    if pin:places.append({'n':name,'x':c[0],'y':c[1],'k':k})
    if area:areas.append({'n':name,'t':t,'x':c[0],'y':c[1],'p':[list(p) for p in poly]})
    return c
add('Aeropuerto Internacional',old['Aeropuerto Internacional'],6,4,'air','air',True,k=15)
add('Aeropuerto Ejecutivo de Anegodra',old['Aeropuerto Ejecutivo de Anegodra'],4,2,'air','air',True,k=3)
# puerto: orilla oriental del Ulmaetrun
def bank(x,y):
    while x>-800 and not at(WM,x,y):x-=1
    return x
cand=[]
for (i,j),(q,st,w) in ca.cell.items():
    c=ca.center(i,j,1,1);b=bank(*c)
    if c[0]-b<55 and ca.fits(i,j,1,2,False):
        c2=ca.center(i,j,1,2);cand.append((abs(c2[1]-745),i,j))
if not cand:raise SystemExit('sin sitio de puerto')
_,pi,pj=min(cand)
pc=add('Puerto fluvial',None,1,2,'port','gov',k=16,cells=[(pi,pj),(pi,pj+1)])
piers=[];py=[pc[1]+d for d in(-18,-6,6,18)]
for y in py:
    b=bank(pc[0],y);piers.append([[round(b+14,1),round(y,1)],[round(b-12,1),round(y,1)]])
quay=[[piers[0][0][0],piers[0][0][1]-4]]+[p[0] for p in piers]+[[piers[-1][0][0],piers[-1][0][1]+4]]
for p in places:
    if p['n']=='Puerto fluvial':p['x'],p['y']=round(bank(pc[0],pc[1])+10,1),pc[1]
def cellsin(pt,r):
    return [c for c in ca.cell if math.dist(ca.center(*c,1,1),pt)<r and c not in ca.res]
for nm,ll_,r in [('Túmulos de Cahokia',(-90.0644,38.6539),62),('Túmulo Esmeralda',(-89.7858,38.6306),22),('Tamaroa (pueblo nativo, 1699)',(-90.19,38.57),24)]:
    cs=cellsin(ax(*ll_),r)
    if cs:add(nm,None,1,1,'site','park',pin=nm.startswith('Tamaroa'),cells=cs,k='nat')
    else:print('sin manzana',nm)
# cuatro palacios: 2x2 manzanas, una por palacio
p0=old['Los cuatro palacios']
best=min(((math.dist(ca.center(i,j,2,2),p0),i,j) for i,j in ca.cell if ca.fits(i,j,2,2,False)))
_,i,j=best
for nm,c in [('Palacio de Primavera',(i,j)),('Palacio de Verano',(i+1,j)),('Palacio de Otoño',(i,j+1)),('Palacio de Invierno',(i+1,j+1))]:
    add(nm,None,1,1,'lm','gov',cells=[c],k=2)
four=ca.center(i,j,2,2)
for nm in ['Universidad de Or']:add(nm,oa[nm],6,5,'park','uni',k=7)
for nm,w,h in [('Spardt Haelas',4,3),('Spardt fon Ogsyn',4,3),('Pisokma Oor',3,3)]:add(nm,old[nm],w,h,'park','park')
for nm in ['Casa de Gobierno','Bolsa Nacional','Natsionbank','Instituto Literario Sten','Instituto Cultural Universal','Museo Douttin','Dansblau','Dansrot']:
    add(nm,old[nm],1,1,'lm','gov')
for n in range(1,12):add(f'Parque {n}',oa[f'Parque {n}'],2,2,'park','park',pin=False)
pos={p['n']:(p['x'],p['y']) for p in places}
def hub(t,x,y,r):return (t,x,y,r)
ia,ea=pos['Aeropuerto Internacional'],pos['Aeropuerto Ejecutivo de Anegodra']
for p_ in [(1420,760),(1080,620),(ea[0]+140,ea[1]+50),(1050,1420)]:ca.campus(p_,'corp')
for p_ in [(ia[0]-20,ia[1]+110),(pc[0]+100,pc[1]+130),(1560,1430)]:ca.campus(p_,'ind')
ca.build([hub('com',*pos['Casa de Gobierno'],70),hub('com',*pos['Bolsa Nacional'],120),hub('com',*four,70)])
# ---- ciudades, regiones y poblados del distrito ----
def blob(c,r,seed):
    q=random.Random(seed)
    return Polygon([(c[0]+math.cos(i/16*6.283)*r*q.uniform(.8,1.2),c[1]+math.sin(i/16*6.283)*r*q.uniform(.8,1.2)) for i in range(16)])
specs=[(n,p,rad[n]*40,'city') for n,p in C.items()]+[(n,c,95,'reg') for n,(c,ps,xy) in R.items()]+[(p,q,60,'pob') for n,(c,ps,xy) in R.items() for p,q in zip(ps,xy)]
towns=[];tinfo=[]
for si,(n,p,r,t) in enumerate(specs):
    c=A2(p);poly=blob(c,r,n)
    T_=Town(n,poly,24,20,random.Random(n).uniform(-.6,.6),5,si+11)
    hubs=[('com',c[0],c[1],r*.3 if t!='pob' else 18)]
    mid=T_.center(0,0,1,1)
    if t=='city':T_.campus((c[0]+r*.55,c[1]+r*.25),'ind');T_.campus((c[0]-r*.45,c[1]-r*.4),'corp')
    elif t=='reg':T_.campus((c[0]+r*.5,c[1]),'ind',2,2)
    if t!='pob':
        pl,poly_=T_.reserve((c[0]-20,c[1]+25),2,2,'Parque de '+n,'park')
    T_.build(hubs);towns.append(T_)
    tinfo.append({'n':n,'t':t,'x':round(c[0]),'y':round(c[1]),'r':round(r)})
# ---- vias del distrito ----
allt=unary_union([city]+[t.poly for t in towns])
ROADS=[];HW=[]
ca.used=set()
hubpt=ca.near((1000,900))
def connect(q,out):
    if city.buffer(3).contains(Point(q)):
        out.append(ca.path(q,hubpt))
    else:
        for t in towns:
            if t.poly.buffer(3).contains(Point(q)):out.append(t.path(q,(t.poly.centroid.x,t.poly.centroid.y)));return
extra=[route((1,0),C[n]) for n in C]
def clipped(pl,out):
    l=LineString([A2(p) for p in pl])
    for g in parts(l.difference(allt),'LineString'):
        if g.length<2:continue
        g=g.simplify(1.5);cs=[[round(x,1),round(y,1)] for x,y in g.coords]
        for end,ins in [(0,True),(-1,False)]:
            q=cs[end]
            if allt.boundary.distance(Point(q))<1:
                tmp=[];connect(q,tmp)
                if tmp and tmp[0]:
                    path=tmp[0]
                    if ins:cs=path[::-1]+cs
                    else:cs=cs+path
        out.append(cs)
for pl in minor+extra:clipped(pl,ROADS)
for pl in maj:clipped(pl,HW)
def inner(a,b):
    p=ca.path(a,b)
    if p:HW.append(p)
for p in [ia,ea,(pc[0]+30,pc[1]),pos['Universidad de Or']]:inner(p,hubpt)
inner(ea,ia)
cnt={}
for kind,tn,c,poly in CAMP:
    key=(kind,tn);cnt[key]=cnt.get(key,0)+1
    nm=('Parque empresarial ' if kind=='corp' else 'Parque industrial ')+(str(cnt[key]) if tn=='CA' else 'de '+tn)
    areas.append({'n':nm,'t':'park' if kind=='corp' else 'ind','x':c[0],'y':c[1],'p':[list(p) for p in poly]})
# ---- regiones ----
cr=[]
for c in chains:
    pts=[(GX+i*g,GY+j*g) for i,j in c];pts=pts[:-1:6]+[pts[-1]]
    if len(pts)>1:cr.append([[round(v) for v in A2(p)] for p in cha(cha(pts))])
lab_={'Or':'Región de Ormavostokan','Kr':'Región de Kravi','Tl':'Región de Tlomebris','Sä':'Región de Sälbell','Orma':'Ciudad de Orma','Gormeros':'Ciudad de Gormeros','Seneca':'Ciudad de Seneca'}
regs=[]
for key,nm in lab_.items():
    m=np.zeros((ny,nx),np.uint8)
    for (i,j),v in own.items():
        if v==key:m[j,i]=1
    cs,_=cv2.findContours(cv2.resize(m,None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    for c in cs:
        c=cv2.approxPolyDP(c,4,True)[:,0]
        if len(c)>3:regs.append({'n':nm,'p':[[round(v) for v in A2((GX+x/3*g,GY+y/3*g))] for x,y in c]})
# ---- natural ----
def path_(p):
    return ''.join('M'+'L'.join(f'{x:.0f} {y:.0f}' for x,y in list(r.coords)[:-1])+'Z' for r in [p.exterior]+list(p.interiors))
lp=lambda ls:''.join('M'+'L'.join(f'{x:.0f} {y:.0f}' for x,y in l.coords) for l in ls)
mis_=LineString([A2(p) for p in mis]);il_=LineString([A2(p) for p in il])
wl=[A2(p) for p in west]
westP=Polygon(wl+[(bx0-3000,wl[-1][1]),(bx0-3000,by1),(bx0-3000,by0),(bx0-3000,wl[0][1])]).buffer(0)
westP=Polygon(wl+[(wl[-1][0],by1),(bx0,by1),(bx0,by0),(wl[0][0],by0)]).buffer(0)
S_=.2
T0=np.zeros((10801,10801),np.int16)
for r,la in enumerate((39,38,37)):
    for c,lo in enumerate((91,90,89)):
        T0[r*3600:r*3600+3601,c*3600:c*3600+3601]=np.frombuffer(gzip.open(f'/tmp/dem/N{la}W{lo:03d}.hgt.gz').read(),'>i2').reshape(3601,3601)
T0=np.maximum(T0,0).astype(np.float32)
gx_,gy_=np.meshgrid(np.arange(bx0,bx1,1/S_),np.arange(by0,by1,1/S_))
mx=((LON+(gx_-345)/(K*U))+91)*3600;my=(40-(LAT-(gy_-975)/U))*3600
E=cv2.GaussianBlur(cv2.remap(T0,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR),(0,0),1)
dy_,dx_=np.gradient(E);s=25/S_;dx_*=8/s;dy_*=8/s
sh=np.clip((.5*dx_+.5*dy_+.707)/np.sqrt(dx_**2+dy_**2+1),0,1)
f=(np.clip(1+(sh-.707)*.45,.76,1)*255).astype(np.uint8)
relief=base64.b64encode(cv2.imencode('.jpg',f,[cv2.IMWRITE_JPEG_QUALITY,60])[1]).decode()
# nombres naturales y sitios
nl=[]
def lbl(n,lon,lat,mn,t='w'):
    x,y=ax(lon,lat);nl.append([round(x),round(y),n,mn,t])
def on(line,y):
    q=line.intersection(LineString([(bx0,y),(bx1,y)]));p=parts(q,'Point');return (min(g.x for g in p),y) if p else None
for n,line,y,mn in [('Río Ulmætrun',mis_,1150,0),('Río Ulmætrun',mis_,3600,0),('Río Nolvareth',il_,il_.centroid.y,0)]:
    p=on(line,y)
    if p:nl.append([round(p[0]),round(p[1]),n,mn,'w'])
lbl('Río Wolmerst',-90.40,38.86,0);lbl('Río Kaskaskia',-89.60,38.40,.25);lbl('Río Meramec',-90.45,38.45,.35);lbl('Río Big Muddy',-89.30,37.85,.35)
for nm,es,mn in [('Horseshoe Lake','Lago Herradura',1),('Carlyle Reservoir','Lago Carlyle',.2),('Baldwin Lake','Lago Baldwin',.6),('Lake Lou Yaeger','Lago Lou Yaeger',.6)]:
    for n,t,ps in N['water']:
        if n==nm:
            c=Polygon(max((o for o,_ in ps),key=len)).representative_point();lbl(es,c.x,c.y,mn);break
sites=[('Cahokia',-90.0644,38.6539),('Túmulo Esmeralda',-89.7858,38.6306),('Túmulo Sugarloaf',-90.231,38.5749),('Tamaroa (1699)',-90.19,38.57),('Kaskaskia (1703)',-89.92,37.98),('Abrigo de Modoc',-90.0636,38.0628),('Koster',-90.5492,39.2092),('Peñascos de Piasa',-90.199,38.8978)]
sites=[[round(v) for v in ax(lo,la)]+[n] for n,lo,la in sites]
# subdistritos y estaciones
zones=D['zones']
def dry(x,y):
    if not at(WM,x,y):return [x,y]
    for r in range(4,300,4):
        for a in range(0,360,15):
            q=(x+r*math.cos(a/57.3),y+r*math.sin(a/57.3))
            if not at(WM,*q) and city.contains(Point(q)):return [round(q[0]),round(q[1])]
    return [x,y]
for n,(x,y) in D['metro']['s'].items():D['metro']['s'][n]=dry(x,y)
out=dict(city=D['city'],zones=zones,metro=D['metro'],places=places,areas=areas,cells=CELLS,
 st=[l for l,n in STREETS]+ROADS,stn=[n for l,n in STREETS]+[f'Carretera {i+1}' for i in range(len(ROADS))],av=HW,
 terr=[[round(v) for v in p] for p in terrA.simplify(3).exterior.coords],regl=cr,regs=regs,towns=tinfo,sites=sites,nl=nl,
 piers=piers,quay=quay,four=[round(v) for v in four],
 nat={'water':''.join(map(path_,water)),'wood':''.join(map(path_,wood)),'river':lp(rl_),'stream':lp(sl_),
      'west':''.join(path_(q) for q in parts(westP.simplify(3))),'relief':relief,'box':[bx0,by0,f.shape[1]/S_,f.shape[0]/S_]})
json.dump(out,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
# comprobaciones
for p in places:
    if p['k'] in(15,3):print(p['n'],'agua/arroyos en la manzana:',int(SM[mask([Polygon(next(a for a in areas if a['n']==p['n'])['p']).buffer(-3)])>0].sum()))
print('manzanas',len(CELLS),'calles',len(STREETS),'carreteras',len(ROADS),'autopistas',len(HW),'pos puerto',pos['Puerto fluvial'],piers[0])
