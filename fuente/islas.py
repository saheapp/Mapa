# islas y lenguas de tierra entre agua: quedan como vegetacion, sin manzanas ni calles menores (usuario, 28.12)
import re,math
import numpy as np,cv2
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union,polygonize
from shapely.strtree import STRtree
from shapely.prepared import prep
S=2.0          # pixeles por unidad (1 u = 25 m)
RADIO=9        # tierra de menos de ~450 m de ancho entre dos aguas
ISLA=1800      # tierra rodeada de agua de menos de ~1,1 km2
def anillos(s):return re.findall(r'M[^M]+',s)
def coords(r):return np.array([q.split() for q in r.strip('MZ ').split('L')],float)
class Idx:
    def __init__(self,items):
        self.v=items
        self.b=np.array([[*c.min(0),*c.max(0)] for c in items]) if items else np.zeros((0,4))
    def en(self,x0,y0,x1,y1):
        b=self.b;return [self.v[i] for i in np.nonzero((b[:,0]<x1)&(b[:,2]>x0)&(b[:,1]<y1)&(b[:,3]>y0))[0]]
FIJO=.20       # parte de la trama urbana que queda sin construir (propuesta de Claude)
def abrir(d,c,m,px,x0,y0,H,Wd,SC,secs,sal):
    t=np.zeros((H,Wd),np.uint8)
    for j in SC.query(c.buffer(5)):
        for g in getattr(secs[j],'geoms',[secs[j]]):
            if g.is_empty:continue
            cv2.fillPoly(t,[px(np.array(g.exterior.coords))],255)
    if not t.any():return
    bosque=np.zeros_like(m);anil=[px(r) for r in WB.en(x0,y0,x0+Wd/S,y0+H/S) if len(r)>2]
    for q in anil:cv2.fillPoly(bosque,[q],255)   # uno a uno: piezas sin huecos ni solapes
    natural=cv2.bitwise_or(m,bosque)
    libre=cv2.bitwise_and(t,cv2.bitwise_not(natural))
    el=lambda u:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(2*u*S)+1,)*2)
    # retazos: donde no cabe una manzana entera no se construye
    nucleo=cv2.morphologyEx(libre,cv2.MORPH_OPEN,el(12))
    n,lab,st,_=cv2.connectedComponentsWithStats(nucleo,connectivity=4)
    chico=np.zeros(n,bool);chico[1:]=st[1:,4]<2600*S*S      # menos de ~1,6 km2 entre bosque y agua: no es barrio
    nucleo[chico[lab]]=0
    retazo=cv2.bitwise_and(libre,cv2.bitwise_not(nucleo))
    # y manchas sin construir, mas frecuentes hacia la orilla de la mancha urbana
    rng=np.random.default_rng(int(abs(x0*7+y0*13))%2**32)
    def ruido(u):return cv2.resize(rng.random((int(H/S/u)+3,int(Wd/S/u)+3)).astype(np.float32),(Wd,H),interpolation=cv2.INTER_CUBIC)
    borde=cv2.distanceTransform(cv2.morphologyEx(t,cv2.MORPH_CLOSE,el(8)),cv2.DIST_L2,3)/S
    nota=ruido(34)+.45*ruido(11)+.6*np.exp(-borde/45)
    dentro=libre>0
    if dentro.sum()<100:return
    mancha=((nota>np.quantile(nota[dentro],1-FIJO))&dentro).astype(np.uint8)*255
    mancha=cv2.morphologyEx(mancha,cv2.MORPH_OPEN,el(3.5))
    a=cv2.bitwise_or(mancha,retazo)
    obra=np.zeros_like(t)
    caja=(x0,y0,x0+Wd/S,y0+H/S)
    for q in OBRAS.en(*caja):cv2.fillPoly(obra,[px(q)],255)
    a=cv2.bitwise_and(a,cv2.bitwise_not(cv2.dilate(obra,el(2.5))))
    a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    # cada ventana pinta solo lo suyo: si dos se solapan, el relleno par-impar lo anula
    propia=np.zeros_like(t);cv2.fillPoly(propia,[px(np.array(c.exterior.coords))],255)
    for h_ in c.interiors:cv2.fillPoly(propia,[px(np.array(h_.coords))],0)
    a=cv2.bitwise_and(a,propia)
    # holgura de 1 u: el borde del bosque tapa lo que sobre y no quedan rendijas con calle
    a=cv2.bitwise_and(cv2.dilate(a,el(1.2)),cv2.bitwise_and(t,propia))
    a=cv2.bitwise_and(a,cv2.bitwise_not(cv2.dilate(obra,el(2.0))))
    cs,_=cv2.findContours(a,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
    for q in cs:
        if cv2.contourArea(q)<3*S*S:continue
        q=cv2.approxPolyDP(q,1.0,True)[:,0]/S+[x0,y0]
        if len(q)>2:sal.append('M'+'L'.join(f'{a_:.0f} {b_:.0f}' for a_,b_ in q)+'Z')
def trozos(g,L=160):
    # piezas locales y sin huecos: cada anillo se carga con su distrito, asi un claro nunca queda separado de su bosque
    pila=[g]
    while pila:
        g=pila.pop()
        for p in getattr(g,'geoms',[g]):
            if p.geom_type!='Polygon' or p.area<2:continue
            x0,y0,x1,y1=p.bounds
            if p.interiors:
                c=Polygon(p.interiors[0]).representative_point()
                if x1-x0>=y1-y0:cortes=[box(x0,y0,c.x,y1),box(c.x,y0,x1,y1)]
                else:cortes=[box(x0,y0,x1,c.y),box(x0,c.y,x1,y1)]
            elif max(x1-x0,y1-y0)>L:
                if x1-x0>=y1-y0:m=(x0+x1)/2;cortes=[box(x0,y0,m,y1),box(m,y0,x1,y1)]
                else:m=(y0+y1)/2;cortes=[box(x0,y0,x1,m),box(x0,m,x1,y1)]
            else:yield p;continue
            pila+=[p.intersection(q) for q in cortes]
def anillo(x):return 'M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in list(x.coords)[:-1])+'Z'
def limpia(d):
    # los contornos de bosque que se cruzan a si mismos dejaban triangulos vacios (con calles dentro)
    llenos=[]
    for r in dict.fromkeys(x.strip() for x in anillos(d['nat']['wood'])):
        c=coords(r)
        if len(c)<3:continue
        g=unary_union(list(polygonize(unary_union(LineString(np.vstack([c,c[:1]]))))))
        if g.area>2:llenos.append(g)
    llenos.sort(key=lambda g:-g.area);T=STRtree(llenos);nivel=[]
    for i,g in enumerate(llenos):          # un anillo dentro de otro es un claro
        p=g.representative_point()
        nivel.append(sum(1 for j in T.query(p) if j<i and llenos[j].contains(g)))
    U=unary_union([g for g,n in zip(llenos,nivel) if n%2==0])
    huecos=unary_union([g for g,n in zip(llenos,nivel) if n%2==1])
    U=U.difference(huecos)
    d['wood_lejos']=''.join(anillo(x) for p in getattr(U,'geoms',[U]) if p.geom_type=='Polygon' for x in [p.exterior,*p.interiors])
    d['nat']['wood']=''.join(anillo(p.exterior) for p in trozos(U))
def islas(d):
    global WB,OBRAS
    limpia(d)
    WB=Idx([coords(r) for r in anillos(d['nat']['wood'])])
    OBRAS=Idx([np.array(q,float) for q in [e[0] for e in d['ed']]+[s[4] for s in d['poi']+d['svc'] if len(s)>4]+[a['p'] for a in d['areas']]]
        +[np.array([[x-r,y-r],[x+r,y-r],[x+r,y+r],[x-r,y+r]],float) for x,y,r,_ in d['plazas']])
    W=Idx([coords(r) for r in anillos(d['nat']['water'])])
    ST=Idx([coords(r) for r in anillos(d['nat']['stream'])]);RV=Idx([coords(r) for r in anillos(d['nat']['river'])])
    WD=Idx([coords(r) for r in anillos(d['nat']['wood'])])
    # zonas urbanas (no las aldeas), agrupadas en ventanas
    urb=[s['b'] for s in d['sec'] if s['b'][2]-s['b'][0]>70 or s['b'][3]-s['b'][1]>70]
    cajas=unary_union([Polygon([(a-30,b-30),(c+30,b-30),(c+30,e+30),(a-30,e+30)]) for a,b,c,e in urb])
    cajas=list(getattr(cajas,'geoms',[cajas]))
    secs=[unary_union([Polygon(coords(r)).buffer(0) for r in anillos(s['d']) if len(coords(r))>2]) for s in d['sec'] if s['b'][2]-s['b'][0]>70 or s['b'][3]-s['b'][1]>70]
    SC=STRtree(secs)
    obras=[Polygon(a['p']).buffer(1) for a in d['areas']];OB=STRtree(obras)
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(2*RADIO*S)+1,)*2)
    out=[];abierto=[]
    for c in cajas:
        x0,y0,x1,y1=c.bounds;x0-=60;y0-=60;x1+=60;y1+=60
        H,Wd=int((y1-y0)*S)+1,int((x1-x0)*S)+1
        m=np.zeros((H,Wd),np.uint8);px=lambda q:np.int32(np.round((q-[x0,y0])*S))
        for q in W.en(x0,y0,x1,y1):
            if len(q)>2:cv2.fillPoly(m,[px(q)],255)
        for idx,w in ((ST,3),(RV,6)):
            for q in idx.en(x0,y0,x1,y1):
                if len(q)>1:cv2.polylines(m,[px(q)],False,255,w)
        abrir(d,c,m,px,x0,y0,H,Wd,SC,secs,abierto)
        if not m.any():continue
        entre=cv2.bitwise_and(cv2.morphologyEx(m,cv2.MORPH_CLOSE,k),cv2.bitwise_not(m))
        n,lab,st,_=cv2.connectedComponentsWithStats(cv2.bitwise_not(m),connectivity=4)
        for i in range(1,n):
            l,t,w_,h_,a=st[i]
            if a<ISLA*S*S and l>0 and t>0 and l+w_<Wd and t+h_<H:entre[lab==i]=255
        if not entre.any():continue
        # solo dentro de la trama urbana
        t_=np.zeros_like(m)
        for j in SC.query(c.buffer(5)):
            for g in getattr(secs[j],'geoms',[secs[j]]):
                if not g.is_empty:cv2.fillPoly(t_,[px(np.array(g.exterior.coords))],255)
        entre=cv2.bitwise_and(entre,t_)
        entre=cv2.morphologyEx(entre,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
        cs,_=cv2.findContours(entre,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        for q in cs:
            if cv2.contourArea(q)<10*S*S or len(q)<3:continue
            q=cv2.approxPolyDP(q,1.0,True)[:,0]/S+[x0,y0]
            if len(q)<3:continue
            P=Polygon(q).buffer(.6)
            for j in OB.query(P):P=P.difference(obras[j])
            for g in getattr(P,'geoms',[P]):
                if g.geom_type=='Polygon' and g.area>8:out.append(Polygon(g.exterior))
    U=unary_union(out);out=list(getattr(U,'geoms',[U]))
    IS=STRtree(out);PR=[prep(g) for g in out]
    def dentro(x,y):
        p=Point(x,y);return any(PR[j].contains(p) for j in IS.query(p))
    # calles menores: se quitan salvo las que son el unico paso
    padre={}
    def raiz(a):
        while padre.setdefault(a,a)!=a:padre[a]=padre[padre[a]];a=padre[a]
        return a
    en=[]
    for i,(s,h,v) in enumerate(d['g']):
        a,b=tuple(s[0]),tuple(s[-1])
        if h==0 and v<=40 and dentro((a[0]+b[0])/2,(a[1]+b[1])/2):en.append(i)
        else:padre[raiz(a)]=raiz(b)
    fuera=set();paso=set()
    for i in en:
        a,b=tuple(d['g'][i][0][0]),tuple(d['g'][i][0][-1])
        if raiz(a)!=raiz(b):padre[raiz(a)]=raiz(b);paso.add(((a[0]+b[0])/2,(a[1]+b[1])/2))
        else:fuera.add(i)
    d['g']=[e for i,e in enumerate(d['g']) if i not in fuera]
    PS=STRtree([Point(p) for p in paso]) if paso else None
    roads=[];cortadas=0
    for r in d['roads']:
        if r['c']!=3 or len(r['p'])<2:roads.append(r);continue
        L=LineString(r['p']);hit=[out[j] for j in IS.query(L) if L.intersects(out[j])]
        if not hit:roads.append(r);continue
        q=L.difference(unary_union(hit))
        if PS is not None:
            q=unary_union([q]+[L.intersection(Point(p).buffer(3.5)) for p in paso if L.distance(Point(p))<.5])
        cortadas+=1
        for g in getattr(q,'geoms',[q]):
            if g.geom_type=='LineString' and g.length>3:roads.append(dict(r,p=[[round(a,1),round(b,1)] for a,b in g.coords]))
    d['roads']=roads
    # construcciones sobre islas: fuera, sin reponer
    cuenta={}
    def filtra(k,c):
        v=[e for e in d[k] if not dentro(*c(e))];cuenta[k]=len(d[k])-len(v);d[k]=v
    filtra('ed',lambda e:np.mean(e[0],0))
    filtra('poi',lambda e:(e[2],e[3]))
    filtra('svc',lambda e:(e[2],e[3]))
    # vegetacion (sin solapar el bosque que ya hay: el relleno es par-impar)
    nuevo=[]
    for g in out:
        x0,y0,x1,y1=g.bounds
        ya=[Polygon(q).buffer(0) for q in WD.en(x0,y0,x1,y1) if len(q)>2]
        if ya:
            u=None
            for p in ya:u=p if u is None else u.symmetric_difference(p)
            g=g.difference(u)
        for p in getattr(g,'geoms',[g]):
            if p.geom_type=='Polygon' and p.area>4:
                nuevo+=[anillo(t.exterior) for t in trozos(p)]
    d['nat']['wood']+=''.join(nuevo)
    d['nat']['open']=''.join(abierto)
    print('terreno abierto: zonas',len(abierto))
    d['islas']=[[round(g.representative_point().x),round(g.representative_point().y),round(g.area)] for g in out]
    print('islas',len(out),'area km2',round(sum(g.area for g in out)*625/1e6,1),'urbano km2',round(sum(g.area for g in secs)*625/1e6),'calles cortadas',cortadas,'tramos quitados',len(fuera),'de paso',len(paso),'construcciones quitadas',cuenta)
