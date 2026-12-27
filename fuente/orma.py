import json,math,random,subprocess,pickle,gzip,heapq,base64,io
import numpy as np,cv2
LAT,LON=38.6249516,-90.1800812;K=math.cos(LAT*math.pi/180)
LON0=LON+(1100-345)*25/(111320*K); LAT0=LAT-(960-975)*25/111320
KX=111.32*K;KY=111.32
ll=lambda lon,lat:((lon-LON0)*KX,(lat-LAT0)*KY)
app=lambda q:((q[0]-1100)*.025,(960-q[1])*.025)
CITY=json.load(open('city.json'))
N=pickle.load(open('/tmp/osm/nat.pkl','rb'))
conv=lambda cs:[ll(*c) for c in cs]
_O=json.load(open('georef/orma_nuevo.json'))
_tx=[p[0] for p in _O['terr']];_ty=[p[1] for p in _O['terr']]
X0,X1,BOT,TOP=int(min(_tx))-20,int(max(_tx))+20,int(min(_ty))-20,int(max(_ty))+16
S=11.4
X=lambda x:(x-X0)*S+40;Y=lambda y:(TOP+4-y)*S+170
W=int((X1-X0)*S+80);MW=int((X1-X0)*S);MH=int((TOP+4-BOT)*S);H=MH+170+240
P=lambda p,z=False:'M'+' L'.join(f'{X(a):.1f},{Y(b):.1f}' for a,b in p)+('Z' if z else '')
def cha(p):
    o=[p[0]]
    for u,v in zip(p,p[1:]):o+=[(u[0]*.75+v[0]*.25,u[1]*.75+v[1]*.25),(u[0]*.25+v[0]*.75,u[1]*.25+v[1]*.75)]
    return o+[p[-1]]
def area(c):return abs(sum(a*d-e*b for (a,b),(e,d) in zip(c,c[1:]+c[:1])))/2
waters=[(n,[(conv(o),[conv(i) for i in ins]) for o,ins in ps]) for n,t,ps in N['water']]
waters=[w for w in waters if sum(area(o) for o,_ in w[1])>.012]
woods=[(n,[(conv(o),[conv(i) for i in ins]) for o,ins in ps]) for n,t,ps in N['wood']]
woods=[w for w in woods if sum(area(o) for o,_ in w[1])>.04]
rivers=[(n,conv(c)) for n,c in N['river']]
streams=[(n,conv(c)) for n,c in N['stream'] if n]
named=lambda nm:[c for n,c in rivers if n==nm]
MAJOR=['Mississippi River','Missouri River','Illinois River','Kaskaskia River','Meramec River','Big Muddy River','Big River','Sangamon River','Rock River']
def centerline(nm,a,b):
    G={}
    for c in named(nm):
        k=[(round(x,3),round(y,3)) for x,y in c]
        for u,v in zip(k,k[1:]):
            d=math.dist(u,v);G.setdefault(u,{})[v]=d;G.setdefault(v,{})[u]=d
    s=min(G,key=lambda q:math.dist(q,a));t=min(G,key=lambda q:math.dist(q,b))
    D={s:0};pr={};h=[(0,s)]
    while h:
        d,u=heapq.heappop(h)
        if u==t:break
        if d>D[u]:continue
        for v,w in G[u].items():
            if d+w<D.get(v,1e18):D[v]=d+w;pr[v]=u;heapq.heappush(h,(d+w,v))
    if t not in pr: raise SystemExit('rio cortado '+nm)
    p=[t]
    while p[-1]!=s:p.append(pr[p[-1]])
    return p[::-1]
conf=ll(-90.4416,38.9700)
_norte=centerline('Mississippi River',ll(-91.42,40.38),conf)
il=centerline('Illinois River',ll(-90.60,39.33),conf)
mis=centerline('Mississippi River',il[-1],ll(-89.83,37.80))
# territorio
def frac(p,q,r,k):
    L=math.dist(p,q)
    if L<1.6:return [p,q]
    n=(-(q[1]-p[1])/L,(q[0]-p[0])/L);t=r.uniform(-k,k)*L
    m=((p[0]+q[0])/2+n[0]*t,(p[1]+q[1])/2+n[1]*t)
    return frac(p,m,r,k)[:-1]+frac(m,q,r,k)
def nat(pts,seed,k):
    r=random.Random(seed);p=[]
    for u,v in zip(pts,pts[1:]):p+=frac(u,v,r,k)[:-1]
    return cha(cha(p+[pts[-1]]))
west=_norte+mis
terr=[tuple(p) for p in _O['terr']]
# rejilla de .25 km
g=.25;GX,GY=X0-6,BOT-4;nx,ny=int((X1-X0+12)/g),int((TOP-BOT+8)/g)
G=lambda p:(int((p[0]-GX)/g),int((p[1]-GY)/g))
def raster(polys,val=1,m=None):
    m=np.zeros((ny,nx),np.uint8) if m is None else m
    for p in polys:cv2.fillPoly(m,[np.array([G(q) for q in p],np.int32)],val)
    return m
def lines(ls,th=1):
    m=np.zeros((ny,nx),np.uint8)
    for p in ls:cv2.polylines(m,[np.array([G(q) for q in p],np.int32)],False,1,th)
    return m
wat=raster([o for n,ps in waters for o,_ in ps])
big=lines([c for n,c in rivers if n in MAJOR],2)
small=lines([c for n,c in rivers if n not in MAJOR]+[c for n,c in streams])
wet=(wat|big).astype(np.uint8)
dist=cv2.distanceTransform(1-wet,cv2.DIST_L2,5)*g
inT=raster([terr]);ca=[app(q) for q in CITY['city']]
right=mis+[(400,mis[-1][1]),(400,mis[0][1])]
cab=raster([ca])&raster([right])
caT=[tuple(p) for p in _O['ca']]
cabT=raster([caT])
# colocar localidades fuera del agua
def place(p,rad):
    best=None
    for r in np.arange(0,14,.25):
        for a in range(0,360,6):
            q=(p[0]+r*math.cos(a*math.pi/180),p[1]+r*math.sin(a*math.pi/180));i,j=G(q)
            if inT[j,i] and not cabT[j,i] and dist[j,i]>=rad:return (float(q[0]),float(q[1]))
    print('sin sitio',p);return p
rad={'Orma':6.5,'Gormeros':4,'Seneca':4.2}
C0={n:tuple(_O['C0'][n]) for n in('Orma','Gormeros','Seneca')}
R0={n:(tuple(v[0]),ps,[tuple(q) for q in v[1]]) for (n,v),ps in zip(_O['R0'].items(),[['Dunor','Tlemorchal'],['Nyav','Aurven'],['Belmar','Särmell'],['Karsin','Lenomallo']])}
assert list(R0)==['Kravi','Ormavostokan','Tlomebris','Sälbell']
R0={n:R0[n] for n in('Ormavostokan','Kravi','Tlomebris','Sälbell')}
C={n:place(p,rad[n]*.3) for n,p in C0.items()}
R={n:(place(c,1.8),ps,[place(q,1.2) for q in xy]) for n,(c,ps,xy) in R0.items()}
for n in C:print(n,[round(v,1) for v in C[n]],round(math.dist(C[n],C0[n]),1))
for n,(c,ps,xy) in R.items():print(n,[round(math.dist(a,b),1) for a,b in zip([c]+xy,[R0[n][0]]+R0[n][2])])
# relieve
DEM_=np.zeros((5401,4501),np.int16)
for r,la in enumerate(range(42,36,-1)):
    for c,lo in enumerate(range(92,87,-1)):
        a=np.frombuffer(gzip.open(f'/home/claude/dem2/N{la}W{lo:03d}.hgt.gz').read(),'>i2').reshape(3601,3601)
        DEM_[r*900:r*900+901,c*900:c*900+901]=a[::4,::4]
DEM_=np.maximum(DEM_,0).astype(np.float32)
def elev(xs,ys):
    mx=((LON0+xs/KX)+92)*900;my=(43-(LAT0+ys/KY))*900
    return cv2.remap(DEM_,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR)
px,py=np.meshgrid(np.arange(MW),np.arange(MH))
E=cv2.GaussianBlur(elev(X0+px/S,TOP+4-py/S),(0,0),1)
dzx=np.gradient(E,axis=1)/(1000/S)*9;dzy=np.gradient(E,axis=0)/(1000/S)*9
# luz desde el noroeste
lx,ly,lz=-.5,-.5,.707
sh=np.clip((-dzx*lx-dzy*ly+lz)/np.sqrt(dzx**2+dzy**2+1),0,1)
f=np.clip(1+(sh-lz)*.55,.62,1.08)-np.clip((E-110)/600,0,.09)
mask=np.zeros((MH,MW),np.uint8)
cv2.fillPoly(mask,[np.array([(X(a)-40,Y(b)-170) for a,b in terr],np.int32)],1)
base=np.where(mask[...,None]==1,np.array([238,243,244],np.float32),np.array([218,226,228],np.float32))
img=np.clip(base*f[...,None],0,255).astype(np.uint8)
relief=base64.b64encode(cv2.imencode('.png',img)[1]).decode()
# coste para vias
EG=elev(*np.meshgrid(GX+(np.arange(nx)+.5)*g,GY+(np.arange(ny)+.5)*g))
slope=np.hypot(*np.gradient(EG))/(g*1000)
noise=cv2.resize(np.random.RandomState(3).rand(ny//8,nx//8).astype(np.float32),(nx,ny),interpolation=cv2.INTER_CUBIC)
cost=1+slope*18+noise*.7+small*.3
cost[big>0]+=14
lakes=raster([o for n,ps in waters if sum(area(o) for o,_ in ps)>.3 and n for o,_ in ps])
cost[(wat>0)&(big==0)]+=60
cost[cab>0]=1.2
NB=[(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.414),(1,-1,1.414),(-1,1,1.414),(-1,-1,1.414)]
cl=cost.tolist()
def route(a,b):
    s=G(a);t=G(b);D={s:0};pr={};h=[(0,0,s)]
    while h:
        _,d,u=heapq.heappop(h)
        if u==t:break
        if d>D[u]:continue
        for dx,dy,w in NB:
            v=(u[0]+dx,u[1]+dy)
            if 0<=v[0]<nx and 0<=v[1]<ny:
                nd=d+w*cl[v[1]][v[0]]
                if nd<D.get(v,1e18):D[v]=nd;pr[v]=u;heapq.heappush(h,(nd+math.dist(v,t),nd,v))
    p=[t]
    while p[-1]!=s:p.append(pr[p[-1]])
    for c in p: cl[c[1]][c[0]]=min(cl[c[1]][c[0]],.75)
    pts=[(GX+(i+.5)*g,GY+(j+.5)*g) for i,j in p[::-1]]
    return cha(cha(cha(pts[:-1:6]+[pts[-1]])))
# regiones: crecen desde sus localidades y los rios frenan
rc=(1+big*9+small*1.6+slope*6).tolist()
inl=inT.tolist();cabl=cab.tolist()
own={}
for n,ps in _O['regs'].items():
    m=raster([[tuple(q) for q in p] for p in ps])
    for j,i in zip(*np.nonzero(m&inT&(1-cabT))):own[int(i),int(j)]=n[:2]
for n,rr in (('Orma',13),('Gormeros',9),('Seneca',9)):
    q=C[n];m=raster([[(q[0]+rr*math.cos(t/36*6.283)*(1+.18*math.sin(t/36*6.283*3+rr)),q[1]+rr*math.sin(t/36*6.283)*(1+.18*math.sin(t/36*6.283*3+rr))) for t in range(36)]])
    for j,i in zip(*np.nonzero(m&inT&(1-cabT))):own[int(i),int(j)]=n
E_={}
def ed(a,b):E_.setdefault(a,[]).append(b);E_.setdefault(b,[]).append(a)
for (i,j),a in own.items():
    b=own.get((i+1,j))
    if b and b!=a:ed((i+1,j),(i+1,j+1))
    b=own.get((i,j+1))
    if b and b!=a:ed((i,j+1),(i+1,j+1))
used=set();chains=[]
def walk(p):
    c=[p]
    while True:
        q=next((q for q in E_[c[-1]] if frozenset((c[-1],q)) not in used),None)
        if q is None:return c
        used.add(frozenset((c[-1],q)));c.append(q)
        if len(E_[q])!=2:return c
for p in sorted(E_,key=lambda p:len(E_[p])==2):
    while any(frozenset((p,q)) not in used for q in E_[p]):chains.append(walk(p))
o=[];A=o.append
def T(x,y,t,sz,w=400,a='middle',c='#1d1d1b',halo='#fff',ex=''):
    A(f'<text x="{x:.0f}" y="{y:.0f}" font-family="Inter" font-size="{sz}" font-weight="{w}" text-anchor="{a}" fill="{c}" stroke="{halo}" stroke-width="{6 if halo!="none" else 0}" stroke-linejoin="round" paint-order="stroke" {ex}>{t}</text>')
A(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="#f6f5f0"/>')
T(40,72,'Distrito de Orma',56,700,'start',halo='none')
T(40,118,'Estado de Or · capital: Orma · 3 ciudades · 4 regiones · 8 poblados · Maqueta',25,400,'start','#5f5e58','none')
A(f'<clipPath id="m"><rect x="40" y="170" width="{MW}" height="{MH}" rx="16"/></clipPath><g clip-path="url(#m)"><image x="40" y="170" width="{MW}" height="{MH}" xlink:href="data:image/png;base64,{relief}"/>')
def polys(ws,fill,op):
    for n,ps in ws:
        d=''.join(P(o,1)+''.join(P(i,1) for i in ins) for o,ins in ps)
        A(f'<path d="{d}" fill="{fill}" fill-rule="evenodd" opacity="{op}"/>')
polys(woods,'#a9cf92',.62)
def line(p,w,c,ex=''):A(f'<path d="{P(p)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {ex}/>')
for n,c in streams:line(c,1.2,'#79b5dc')
for n,c in rivers:line(c,4 if n in MAJOR else 2,'#8cc6ea')
polys(waters,'#8cc6ea',1)
A(f'<path d="{P(terr,1)}" fill="none" stroke="#4a4458" stroke-width="4" stroke-dasharray="18 9" stroke-linejoin="round"/>')
for c in chains:
    pts=[(GX+i*g,GY+j*g) for i,j in c];pts=pts[:-1:6]+[pts[-1]]
    if len(pts)>1:line(cha(cha(cha(pts))),3.5,'#6d6485','stroke-dasharray="9 7"')
right_=P(right,1)
A(f'<clipPath id="e"><path d="{right_}"/></clipPath><path d="{P(ca,1)}" clip-path="url(#e)" fill="#d6d3de" fill-opacity=".8" stroke="#4a4458" stroke-width="3"/>')
# agua sobre la Ciudad Autonoma
A(f'<clipPath id="c"><path d="{P(ca,1)}"/></clipPath><g clip-path="url(#c)">')
for n,c in streams:line(c,1.2,'#79b5dc')
polys(waters,'#8cc6ea',1);A('</g>')
def road(pts,major):
    if major:line(pts,10,'#fff');line(pts,5,'#1f1835')
    else:line(pts,6.5,'#fff');line(pts,3.5,'#8f8e96')
minor=[];maj=[]
def _sal(x,y):
    b=min(terr,key=lambda p:math.dist(p,(x,y)));c=(float(np.mean(_tx)),float(np.mean(_ty)))
    for t in np.arange(.02,.3,.02):
        q=(b[0]+(c[0]-b[0])*t,b[1]+(c[1]-b[1])*t);i,j=G(q)
        if inT[j,i] and dist[j,i]>.4:return q
    return q
for l in [[(1,0),C['Orma']],[(1,0),C['Gormeros']],[(1,0),C['Seneca']],[C['Orma'],C['Gormeros']],[C['Gormeros'],C['Seneca']],[C['Orma'],_sal(-100,150)],[C['Gormeros'],_sal(150,320)],[C['Seneca'],_sal(120,60)],[C['Gormeros'],_sal(-10,352)]]:
    maj+=[route(a,b) for a,b in zip(l,l[1:])]
for n,(c,ps,xy) in R.items():
    for q in xy:minor.append(route(c,q))
for a,b in [(C['Orma'],R['Ormavostokan'][0]),(C['Orma'],R['Kravi'][0]),(C['Gormeros'],R['Tlomebris'][0]),(C['Seneca'],R['Sälbell'][0]),(R['Tlomebris'][0],R['Sälbell'][0])]:minor.append(route(a,b))
for a_,b_ in [(C['Seneca'],(1,0)),(C['Orma'],C['Seneca']),(C['Orma'],C['Gormeros']),(R['Tlomebris'][0],C['Orma']),(R['Kravi'][0],C['Gormeros']),(R['Ormavostokan'][0],C['Gormeros']),(R['Sälbell'][0],(1,0)),(R['Kravi'][0],R['Ormavostokan'][0])]:minor.append(route(a_,b_))
for p in minor:road(p,0)
for p in maj:road(p,1)
def town(x,y,rd,seed):
    r=random.Random(seed);pts=[(x+math.cos(i/14*6.283)*rd*r.uniform(.7,1.25),y+math.sin(i/14*6.283)*rd*r.uniform(.7,1.25)) for i in range(14)]
    d=P(nat(pts+pts[:1],seed,.1),1);i='t'+seed.replace('ä','a')
    A(f'<path d="{d}" fill="#d8d4cc" stroke="#8f897f" stroke-width="2"/><clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">')
    ang=r.uniform(0,3.14);step=max(.5,rd/7)
    for a0 in(ang,ang+1.5708):
        ux,uy=math.cos(a0),math.sin(a0);k=-rd*1.3
        while k<rd*1.3:
            ph=r.uniform(0,6)
            line([(x+ux*t-uy*(k+math.sin(t/rd*3+ph)*rd*.08),y+uy*t+ux*(k+math.sin(t/rd*3+ph)*rd*.08)) for t in[rd*1.4*(j/10-1) for j in range(21)]],2.2,'#fff');k+=step*r.uniform(.8,1.3)
    polys(waters,'#8cc6ea',1);A('</g>')
for n,(x,y) in C.items():town(x,y,rad[n],n)
for n,(c,ps,xy) in R.items():
    town(*c,2.3,n)
    for p,q in zip(ps,xy):town(*q,1.4,p)
for n,(x,y) in C.items():
    cap=n=='Orma';yy=Y(y-rad[n])+40
    T(X(x),yy,n.upper() if cap else n,40 if cap else 33,800)
    if cap:T(X(x),yy+28,'capital del Estado',21,500,c='#3d3c38')
for n,(c,ps,xy) in R.items():
    T(X(c[0]),Y(c[1]-2.3)+30,n,26,700);T(X(c[0]),Y(c[1]-2.3)+52,'Región',18,500,c='#3d3c38')
    for p,q in zip(ps,xy):T(X(q[0]),Y(q[1]-1.4)+24,p,22,500,c='#2d2c28')
def site(lat,lon,n,dx=0,dy=30,a='middle'):
    x,y=ll(lon,lat);u,v=X(x),Y(y)
    A(f'<path d="M{u} {v-11}l10 11l-10 11l-10-11z" fill="#9a5b2e" stroke="#fff" stroke-width="3"/>')
    if n:T(u+dx,v+dy,n,18,700,a,c='#7a431c')
site(38.6539,-90.0644,'Cahokia',16,-6,'start')
site(38.6306,-89.7858,'Túmulo Esmeralda',0,-17)
site(38.5749,-90.231,'Túmulo Sugarloaf',-15,6,'end')
site(38.57,-90.19,'Tamaroa',15,20,'start')
site(37.98,-89.92,'Kaskaskia',16,6,'start')
site(38.0628,-90.0636,'Abrigo de Modoc',15,4,'start')
site(39.2092,-90.5492,'Koster',16,6,'start')
x,y=ll(-90.199,38.8978);A(f'<path d="M{X(x)-14} {Y(y)+9}l14-22l14 22z" fill="#8d8270" stroke="#fff" stroke-width="2"/>');T(X(x),Y(y)-22,'Peñascos de Piasa',19,600,c='#5f5646')
T(X(8),Y(-9),'CIUDAD AUTÓNOMA',24,800,c='#4a4458');T(X(8),Y(-9)+28,'DE OR',24,800,c='#4a4458')
def label(p,ty,text,sz,off=(0,0),byx=False):
    k=0 if byx else 1
    i=min(range(len(p)),key=lambda i:abs(p[i][k]-ty))
    a=b=i
    while a>0 and math.dist(p[a],p[i])<2.5:a-=1
    while b<len(p)-1 and math.dist(p[b],p[i])<2.5:b+=1
    ang=math.degrees(math.atan2(Y(p[b][1])-Y(p[a][1]),X(p[b][0])-X(p[a][0])))
    if ang>90:ang-=180
    if ang<-90:ang+=180
    x,y=X(p[i][0])+off[0],Y(p[i][1])+off[1]
    T(x,y,text,sz,600,c='#1f5f85',ex=f'transform="rotate({ang:.0f} {x:.0f} {y:.0f})"')
label(mis,-48,'Río Ulmætrun',27,(-28,0))
label(il,58,'Río Nolvareth',22,(-24,0))
mo=centerline('Missouri River',ll(-90.6,38.71),ll(-90.12,38.815))
label(mo,-40,'Río Wolmerst',23,(0,-16),True)
def seg(nm,ty,text,sz=20,off=(0,-10)):
    cs=[c for n,c in rivers+streams if n==nm and len(c)>3]
    if not cs:return print('sin',nm)
    c=min(cs,key=lambda c:abs(c[len(c)//2][1]-ty)-len(c)*.01);label(c,c[len(c)//2][1],text,sz,off)
seg('Kaskaskia River',-27,'Río Kaskaskia');seg('Meramec River',-20,'Río Meramec',20,(0,26))
seg('Big Muddy River',-90,'Río Big Muddy');seg('Silver Creek',10,'Arroyo Silver',17);seg('Shoal Creek',5,'Arroyo Shoal',17);seg('Macoupin Creek',65,'Arroyo Macoupin',17)
def lake(nm,text,dy=10,dx=0):
    for n,ps in waters:
        if n==nm:
            p=max((o for o,_ in ps),key=area);return T(X(sum(q[0] for q in p)/len(p))+dx,Y(min(q[1] for q in p))+dy+14,text,19,600,c='#1f5f85')
    print('sin',nm)
lake('Carlyle Reservoir','Lago Carlyle',26,45);lake('Horseshoe Lake','Lago Herradura',-52,-25);lake('Baldwin Lake','Lago Baldwin');lake('Lake Lou Yaeger','Lago Lou Yaeger')
for n,x,y in [('REGIÓN DE KRAVI',-4,48),('REGIÓN DE ORMAVOSTOKAN',66,17),('REGIÓN DE TLOMEBRIS',66,-22),('REGIÓN DE SÄLBELL',38,-62),('CIUDAD DE ORMA',14,21),('CIUDAD DE GORMEROS',29,8),('CIUDAD DE SENECA',24,-32)]:
    T(X(x),Y(y),n,25,700,c='#5b5275',ex='letter-spacing="2"')
T(X(-42),Y(-62),'ESTADO DE MIRAVIA',28,600,c='#5f5e58',ex='letter-spacing="3"')
T(X(76),Y(-78),'Otros distritos de Or',23,500,c='#5f5e58')
x0,y0=X(68),Y(-92)
A(f'<path d="M{x0} {y0-12}v12h{20*S}v-12" fill="none" stroke="#333" stroke-width="3"/>');T(x0+10*S,y0-10,'20 km',21)
T(W-90,215,'N',28,800);A(f'<path d="M{W-90} 227l13 40l-13-9l-13 9z" fill="#8b0000"/></g>')
yl=170+MH+55
def lg(x,y,t,d):A(d);T(x+62,y+8,t,22,500,'start',halo='none')
lg(40,yl,'Autopista',f'<path d="M40 {yl}h46" stroke="#1f1835" stroke-width="6"/>')
lg(270,yl,'Carretera',f'<path d="M270 {yl}h46" stroke="#8f8e96" stroke-width="4"/>')
lg(500,yl,'Localidad',f'<rect x="505" y="{yl-16}" width="38" height="32" rx="11" fill="#d8d4cc" stroke="#8f897f"/>')
lg(730,yl,'Sitio histórico',f'<path d="M753 {yl-13}l12 13l-12 13l-12-13z" fill="#9a5b2e"/>')
lg(1090,yl,'Límite del distrito',f'<path d="M1090 {yl}h46" stroke="#4a4458" stroke-width="4" stroke-dasharray="12 6"/>')
y2=yl+50
lg(40,y2,'Bosque',f'<rect x="40" y="{y2-15}" width="46" height="30" rx="8" fill="#bcd9a9"/>')
lg(270,y2,'Agua',f'<rect x="270" y="{y2-15}" width="46" height="30" rx="8" fill="#8cc6ea"/>')
lg(500,y2,'Límite interno',f'<path d="M500 {y2}h46" stroke="#6d6485" stroke-width="4" stroke-dasharray="9 7"/>')
T(40,yl+108,'Agua y bosques: © colaboradores de OpenStreetMap. Relieve: Terrain Tiles (AWS).',20,400,'start','#5f5e58','none')
T(40,yl+136,'Localidades, límites y vías: propuesta por confirmar.',20,400,'start','#5f5e58','none')
A('</svg>')
