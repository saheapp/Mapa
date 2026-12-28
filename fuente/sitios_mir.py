import json
from shapely.geometry import LineString
from shapely.strtree import STRtree
# lugares de Miravia (lo llama lazy.py): enciclopedia, sitios nativos reales y aldeas Gotales del Anexo II
import json,math,random,re
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from colonias import anillos
from etnicas import gotales
LAT,LON=38.6249516,-90.1800812;K=math.cos(LAT*math.pi/180);U=111320/25
ax=lambda lon,lat:(345+(lon-LON)*K*U,975-(lat-LAT)*U)
DIST=['Tarlam','Kalar','Volsin','Dorev','Lemar','Nesvik','Sorvad','Zilvar']
NOM="""Albandell Ambrötell Anthöell Aspuiell Babuuell Bälgoell Bandölell Bëndruell Berlundell Bestuell Bogrëtell Bollaell Boomelell Borattuell Brëndaell Brenuuell Brëttell Çottoell Danduell Dargunell Dasmell Dëgtilell Dermatell Dörfaell Dormeniell Dorsaell Dräfoell Dumeläell Edmäsell Efgniell Ëlfroell Elmondell Elsimbell Erbaldell Eslabell Falmerell Fargolell Fëlmaell Fenlörell Fiblöell Fliptäell Folbrinell Forboell Frelliell Gäldoell Galtimell Gantorell Gërdiell Grëmpell Grödaell Gunträell Hanspäell Häntiell Hasbuell Heldoniell Hildaberell Himböell Hiruunell Hörnaell Hubräell Ibrunell Ilmöell Ilmuntell Imbralell Inberiell Insträell Isbörell Lanstumell Lärbaell Lastoniell Lëfroell Lëmboorell Lerfonell Lintuell Lisfundell Llabottell* Llubaell Lömbell Lurtell Maldöell Mërtuell Mespiell Moldanell Mondriell Mooltäell Mortelell Mutaell Napsorell Nasbell Nëldaell Nirbadell Norgalell Nuspäell Obräell Oltäbell Orbliell Ordumiell Orsnöell Orthänell Pärdoell Parnëtell Pelgonell Pelmoriell Pëlnuell Pendumell Pilgedell Pistaell Plisell Prudiell Rädmell Ralfoniell Rindell Risdolell Rölfaell Rubäell* Rumolell Sältoell Sëndruell Soorunell Stidaell Tälfuell Tälliell Tëmbraell Tërloell* Tilmäraell* Tindäsell Tontaell Torfildell Trapaell Ulgermell Ulmëdell Ulstöell Umpredell Urmöell""".split()
ORD=['bälun','dumbä','tellun','ńarbo','çimbä','sotul']
# densidad Gotales segun el mapa de dispersion del usuario (etnias/azul.py)
AZ=np.load('etnias/azul.npy')
def azul(x,y):
    lon,lat=LON+(x-345)/(K*U),LAT-(y-975)/U
    i,j=int(1033-(lat-36.5)*76),int(590+(lon+94.62)*60)
    return float(AZ[i,j]) if 0<=i<AZ.shape[0] and 0<=j<AZ.shape[1] else 0.0
MIN=.25
def sitios(d):
    assert len(NOM)==134
    T=[Polygon(d[f'terr{15+i}']).buffer(0) for i in range(8)];mir=unary_union(T)
    agua=[Polygon(r).buffer(0) for r in anillos(d['nat']['water']) if len(r)>2]
    AG=STRtree(agua)
    town={t['n'].rstrip('\u200b'):(t['x'],t['y']) for t in d['towns'] if t.get('v',0)>=14}
    ocup=agua+[LineString(r['p']).buffer(r['w']/2+1) for r in d['roads'] if len(r['p'])>1]+[Polygon(a['p']).buffer(2) for a in d['areas']]
    ocup+=[Polygon(e[0]).buffer(1) for e in d['ed']]+[Polygon(s[4]).buffer(1) for s in d['poi']+d['svc'] if len(s)>4]
    ocup+=[box(c[0],c[1],c[0]+c[2],c[1]+c[3]) for c in d['campos']]
    OC=STRtree(ocup);nuevos=[]
    def vacio(b):return not any(b.intersects(ocup[k]) for k in OC.query(b)) and not any(b.intersects(q) for q in nuevos)
    def libre(cx,cy,w,h,r0=0,dentro=mir):
        for r in range(r0,r0+1600,8):
            for a in range(0,360,15):
                x,y=cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a));b=box(x-w/2,y-h/2,x+w/2,y+h/2)
                if dentro.contains(b) and vacio(b):nuevos.append(b);return round(x),round(y),b
        raise SystemExit(f'sin sitio cerca de {cx},{cy}')
    nodos=list({tuple(p) for s,h,v in d['g'] if not h for p in s});KD=cKDTree(np.array(nodos))
    def camino(n,x,y,w=1.0,cur=.06):
        a=list(nodos[KD.query((x,y))[1]]);L=math.dist(a,(x,y))
        if L<2:return
        m=max(2,int(L//8));dx,dy=x-a[0],y-a[1]
        pts=[[round(a[0]+dx*k/m-dy*cur*math.sin(k/m*math.pi),1),round(a[1]+dy*k/m+dx*cur*math.sin(k/m*math.pi),1)] for k in range(m+1)]
        pts[0]=a;pts[-1]=[x,y];d['roads'].append({'n':n,'w':w,'c':3,'p':pts});d['g']+=[[[u,v],0,40] for u,v in zip(pts,pts[1:])]
    def caserio(x,y,R,esc=1.0,plaza=False):
        f=[(-22,-16),(4,-18),(23,-9),(20,15),(-6,17),(-23,10)]
        forma=[[round(x+a*esc+R.randint(-3,3)),round(y+b*esc+R.randint(-2,2))] for a,b in f]
        d['sec'].append({'d':'M'+'L'.join(f'{a} {b}' for a,b in forma)+'Z','b':[round(x-26*esc),round(y-21*esc),round(x+26*esc),round(y+20*esc)],'k':'sub','a':round(R.uniform(-.7,.7),3),'w':5,'h':7})
        if plaza:d['plazas'].append([x,y,6,None])
    def marca(nom,x,y):d['sites'].append([round(x),round(y),nom])
    def sitio(nom,lon,lat,w=30,h=22):
        x,y,b=libre(*ax(lon,lat),w,h);marca(nom,x,y);camino(f'Camino de {nom}',x,y);return x,y
    # sitios nativos reales (nombres provisionales, traducidos)
    sitio('Aldea de los Missouria',-93.268,39.265);sitio('Cueva de los Primeros Cazadores',-91.578,38.905);sitio('Petroglifos del Wolmerst',-90.69,38.085)
    # naturaleza y monumentos de la enciclopedia
    for nom,lo,la in (('Haas',-91.45,37.12),('Ruvineta',-91.0,36.96),('Ranigobelu',-92.75,38.14),('Gelm',-90.69,37.66),('Ilzabo',-90.84,37.54),
                      ('Pirandu',-92.83,37.97),('Gunemi, campos de lino',-91.15,39.12),('Seltro',-93.45,36.70),('Lonipas',-90.17,38.80)):sitio(nom,lo,la,24,18)
    R=random.Random(7)
    # aeropuertos y centrales nucleares de poblado
    for nom,ciu,w,h in (('Aeropuerto Internacional de Kalar','Kalar',110,64),('Aeropuerto de Dorelo','Dorelo',64,36)):
        x,y,b=libre(*town[ciu],w,h,330);d['areas'].append({'n':nom,'t':'air','x':x,'y':y,'p':[[x+w/2-5,y-h/2+5],[x+w/2-5,y+h/2-5],[x-w/2+5,y+h/2-5],[x-w/2+5,y-h/2+5]]})
        d['places'].append({'n':nom,'x':x,'y':y,'k':3});camino(f'Acceso al {nom}',x,y,1.4)
    for pob in ('Lämoell','Vadmal'):
        x,y,b=libre(*town[pob],34,26,90);d['poi'].append(['Planta de energía',f'Central nuclear de {pob}',x,y,[[x-11,y-8],[x+11,y-8],[x+11,y+8],[x-11,y+8]]]);camino('Camino de la Central',x-11,y)
    # pueblos magicos
    for nom,cx,cy,i in (('Dorevan',*town['Nora'],3),('Sorvadis',*town['Imral'],6),('Lemaren',*town['Ceral'],4)):
        x,y,b=libre(cx,cy,56,44,220,T[i]);caserio(x,y,R);marca(f'Pueblo mágico de {nom}',x,y);camino(f'Camino de {nom}',x,y)
    # aldeas Gotales: 349 en Miravia, donde el mapa de dispersion las ubica; ningun nombre se repite dentro de un distrito
    def peso(t):
        x0,y0,x1,y1=t.bounds;tot=0
        for x in np.arange(x0,x1,120):
            for y in np.arange(y0,y1,120):
                z=azul(x,y)
                if z>=MIN and t.contains(Point(x,y)):tot+=z
        return tot
    W=np.array([peso(t) for t in T]);lleno=np.zeros(8,bool)
    while True:   # tope de 134 por distrito: un nombre no se repite dentro de un distrito (art. 14)
        parte=np.where(lleno,0,W);resto=349-134*lleno.sum();q=resto*parte/parte.sum()
        if q.max()<=134:break
        lleno|=q>134
    cuota=np.floor(q).astype(int)
    for i in np.argsort(-(q-cuota))[:resto-cuota.sum()]:cuota[i]+=1
    cuota[lleno]=134
    tope={n.rstrip('*'):5 if n.endswith('*') else 6 for n in NOM};usado={n:0 for n in tope};cola=sorted(tope,key=lambda n:R.random())
    puestos=[(t['x'],t['y']) for t in d['towns']];cur=0;total=0
    magicos={'Zvaas':0}
    PUB=json.load(open('pos_gotales.json'))
    cauces=[LineString(c) for c in [[tuple(map(float,q.split())) for q in r.strip('MZ ').split('L')] for r in re.findall(r'M[^M]+',d['nat']['stream'])] if len(c)>1]
    CT=STRtree(cauces)
    def fuera_rio(x,y):   # art. 13: nunca sobre agua; se corre al punto libre mas cercano
        for rad in range(0,90,3):
            for k in range(1 if not rad else 16):
                p=Point(x+rad*math.cos(k*math.pi/8),y+rad*math.sin(k*math.pi/8))
                if not len(CT.query(p.buffer(13),predicate='intersects')):return int(round(p.x)),int(round(p.y))
        return x,y
    for i,n_ in enumerate(cuota):
        if not n_:continue
        x0,y0,x1,y1=T[i].bounds;inner=T[i].buffer(-45)
        cand=[]
        while len(cand)<int(n_)*14:
            p=(R.uniform(x0,x1),R.uniform(y0,y1))
            if azul(*p)>=MIN and inner.contains(Point(p)) and vacio(box(p[0]-30,p[1]-24,p[0]+30,p[1]+24)):cand.append(p)
        C=np.array(cand);dist=cKDTree(np.array(puestos)).query(C)[0]
        Z=np.sqrt([azul(*p) for p in C])
        noms=[]
        while len(noms)<n_:
            n=cola[cur%len(cola)];cur+=1
            if n not in noms and usado[n]<tope[n]:noms.append(n)
        for n in noms:
            k=int(np.argmax(np.minimum(dist,900)*Z));p=C[k];x,y=int(round(p[0])),int(round(p[1]))
            dist=np.minimum(dist,np.hypot(*(C-p).T));puestos.append((x,y))
            nom=f'{n} {ORD[usado[n]]}';usado[n]+=1;total+=1
            if nom in PUB:x,y=PUB[nom]   # se respeta el sitio ya publicado
            x,y=fuera_rio(x,y)
            d['towns'].append({'n':nom,'t':'col','x':x,'y':y,'r':22,'v':14+i});gotales(d,x,y,R);camino(f'Camino de {nom}',x,y)
    # los tres pueblos magicos gotales de la enciclopedia: aldeas con plaza
    centros=[]
    for nom in ('Dormuunell','Pömbrulell','Frëpuunell'):
        opc=[(azul(*p),p,i) for t,p in town.items() for i in range(8) if T[i].contains(Point(p)) and azul(*p)>.55]
        _,p,i=max(opc,key=lambda o:min([math.dist(o[1],q) for q in centros],default=o[0]*1000));centros.append(p)
        x,y,b=libre(*p,74,58,300,T[i]);gotales(d,x,y,R,1.35);marca(f'Pueblo mágico de {nom}',x,y);camino(f'Camino de {nom}',x,y)
        print(nom,'junto a',next(t for t,q in town.items() if q==p),DIST[i])
    cols=[t for t in d['towns'] if t['t']=='col' and t.get('v',0)>=14]
    print('fuera de la mancha',sum(azul(t['x'],t['y'])<MIN for t in cols),'de',len(cols))
    print('aldeas gotales',total,'por distrito',dict(zip(DIST,map(int,cuota))))
    for k in ('water','wood'):d['nat'][k]=''.join(dict.fromkeys(r.strip() for r in re.findall(r'M[^M]+',d['nat'][k])))
    conurbacion(d,town,T[0],mir)
    metro(d,town)
# Ponun y la C.A.: una sola mancha urbana a los dos lados del Ulmætrun, con puentes y tren
def conurbacion(d,town,tarlam,mir):
    ca=Polygon(d['ca']).buffer(0);cx,cy=town['Ponun']
    agua=unary_union([Polygon(r).buffer(0) for r in anillos(d['nat']['water']) if len(r)>2 and max(p[0] for p in r)>cx-200 and min(p[0] for p in r)<900 and max(p[1] for p in r)>cy-400 and min(p[1] for p in r)<cy+400]).buffer(3)
    areas=unary_union([Polygon(a['p']).buffer(6) for a in d['areas']])
    hechos=unary_union([Polygon(r).buffer(0) for s in d['sec'] if s['b'][2]>cx-500 and s['b'][0]<700 and abs((s['b'][1]+s['b'][3])/2-cy)<600 for r in anillos(s['d']) if len(r)>2])
    orilla=ca.buffer(70).difference(ca)   # ribera oeste, frente a la C.A.
    R=random.Random(8)
    partes=[Point(cx,cy).buffer(240,6)]
    for y in range(int(cy)-230,int(cy)+231,46):
        xe=next((x for x in range(int(cx)+120,700,4) if agua.contains(Point(x,y))),340)
        partes.append(LineString([(cx,y+R.uniform(-20,20)),(xe,y+R.uniform(-15,15))]).buffer(R.uniform(34,58),quad_segs=3))
    franja=unary_union(partes[1:]).intersection(ca.buffer(150)).difference(ca)
    T15=unary_union([tarlam,franja]).buffer(3).buffer(-3).difference(ca)
    T15=max(getattr(T15,'geoms',[T15]),key=lambda z:z.area);d['terr15']=[[round(a,1),round(b,1)] for a,b in T15.exterior.coords][:-1]
    zona=unary_union(partes).difference(agua).difference(unary_union([Point(x,y).buffer(16) for x,y,_ in d['sites']])).difference(hechos.buffer(1.5)).difference(areas)
    ref=next((s for s in d['sec'] if s['k']=='hyb' and math.dist((cx,cy),((s['b'][0]+s['b'][2])/2,(s['b'][1]+s['b'][3])/2))<300),{'a':.2,'w':4.2,'h':7.6})
    n=0;km2=0
    for g in getattr(zona,'geoms',[zona]):
        g=g.buffer(-1).buffer(1).simplify(2)
        for q in getattr(g,'geoms',[g]):
            if q.area<300:continue
            x0,y0,x1,y1=q.bounds
            d['sec'].append({'d':''.join('M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in list(r.coords)[:-1])+'Z' for r in [q.exterior,*q.interiors]),'b':[x0,y0,x1,y1],'k':'hyb','a':ref['a'],'w':ref['w'],'h':ref['h']});n+=1;km2+=q.area/1600
    P=STRtree([zona])
    d['campos']=[f for f in d['campos'] if not len(P.query(box(f[0],f[1],f[0]+f[2],f[1]+f[3]),predicate='intersects'))]
    d['granjas']=[g for g in d['granjas'] if not len(P.query(Point(g),predicate='intersects'))]
    d['poi']=[p for p in d['poi'] if not(p[0].startswith(('Granja','Establo')) and len(P.query(Point(p[2],p[3]),predicate='intersects')))]
    # puentes: del nodo de la C.A. al de Ponun, a la misma altura
    V=np.array(sorted({tuple(p) for s,h,v in d['g'] if not h for p in s}))
    E=V[[ca.contains(Point(*p)) for p in V]] if len(V)<20000 else np.array([p for p in V if 0<p[0]<900 and cy-500<p[1]<cy+500 and ca.contains(Point(*p))])
    O=np.array([p for p in V if cx-100<p[0]<700 and cy-500<p[1]<cy+500 and not ca.contains(Point(*p)) and tarlam.buffer(30).contains(Point(*p))])
    hechos_=0
    for k,dy in enumerate((-130,-20,90,190)):
        cand=E[np.abs(E[:,1]-(cy+dy))<25]
        if not len(cand):continue
        a=cand[cand[:,0].argmin()];o=O[np.abs(O[:,1]-a[1])<60];o=o[o[:,0]<a[0]-8]
        if not len(o):continue
        b=o[np.hypot(*(o-a).T).argmin()]
        m=max(2,int(math.dist(a,b)//8));pts=[[round(float(a[0]+(b[0]-a[0])*i/m),1),round(float(a[1]+(b[1]-a[1])*i/m),1)] for i in range(m+1)]
        pts[0]=[float(a[0]),float(a[1])];pts[-1]=[float(b[0]),float(b[1])]
        hechos_+=1;d['roads'].append({'n':f'Puente Ponun {hechos_}','w':1.6,'c':1,'p':pts});d['g']+=[[[u,v],0,50] for u,v in zip(pts,pts[1:])]
    # tren urbano Ponun - C.A.
    M=d['metro'];ests=[(n,p) for n,p in M['s'].items() if ca.contains(Point(*p))]
    n0,p0=min(ests,key=lambda e:e[1][0]+abs(e[1][1]-cy)*.6)
    ribera=next((x for x in range(int(p0[0]),int(cx),-6) if not ca.contains(Point(x,p0[1])) and not agua.contains(Point(x,p0[1]))),p0[0]-60)
    pts=[('Plaz Ponun',(cx,cy)),('Ponun Ost',((cx+ribera)/2,(cy+p0[1])/2)),('Kaie Ulmætrun',(ribera-6,p0[1]))]
    for n,p in pts:M['s'][n+'|pn']=[round(p[0],1),round(p[1],1)]
    M['l'].append([n+'|pn' for n,p in pts]+[n0]);M['c'].append('#7a3fa0');M['n'].append('Tren Ponun – C.A.')
    print('conurbación Ponun',n,'sectores',round(km2,1),'km2; puentes',hechos_,'; enlaza con',n0)
# Metro de Kalar: lineas y estaciones de la enciclopedia, trazo segun su plano
def metro(d,town):
    P={'Nahtsost':(1071,1267),'Babuuell':(1014,1161),'Argilore':(957,1056),'Gnistia':(900,950),'Limenor':(832,853),'Anthöell':(728,793),'Uharost':(623,736),'Fraujia':(517,679),'Liuten':(422,608),'Heliothal':(353,511),'Maestriin Von Donnersmarck':(284,412),'Anemoul':(215,314),'Bralor':(146,216),
       'Museum fon Madrera':(1158,1171),'Dagsgain':(1245,1074),'Agoraing':(1333,978),'Retliutir':(1407,872),'Bälgoell':(1461,754),'Gnistut':(1515,636),'Ammosaur':(1594,535),'Retuharel':(1697,455),'Aspuiell':(1799,375),'Waldut':(1902,295)}
    L=[list(P)[:13],['Nahtsost']+list(P)[13:]]
    px=sum(math.dist(P[a],P[b]) for l in L for a,b in zip(l,l[1:]));k=30*40/px;cx,cy=town['Kalar'];M=d['metro']
    mx=sum(p[0] for p in P.values())/len(P);my=sum(p[1] for p in P.values())/len(P)
    for n,(a,b) in P.items():M['s'][n+'|kl']=[round(cx+(a-mx)*k,1),round(cy+(b-my)*k,1)]
    for i,l in enumerate(L):M['l'].append([n+'|kl' for n in l]);M['c'].append(['#d62f2f','#1f6fd0'][i]);M['n'].append(f'Metro de Kalar, línea {i+1}')
    # la ciudad cubre todas las estaciones
    R=random.Random(3);partes=[]
    for l in L:
        pts=[M['s'][n+'|kl'] for n in l];partes.append(LineString(pts).buffer(R.uniform(34,46),quad_segs=3))
        partes+=[Point(x+R.uniform(-25,25),y+R.uniform(-25,25)).buffer(R.uniform(30,52),quad_segs=2) for x,y in pts]
    def cerca(p,m):return abs(p[0]-cx)<m and abs(p[1]-cy)<m
    hechos=unary_union([Polygon(r).buffer(0) for s in d['sec'] for r in anillos(s['d']) if len(r)>2 and cerca(r[0],700)])
    agua=unary_union([Polygon(r).buffer(0) for r in anillos(d['nat']['water']) if len(r)>2 and cerca(r[0],900)]).buffer(3)
    areas=unary_union([Polygon(a['p']).buffer(6) for a in d['areas']])
    zona=unary_union(partes).difference(hechos.buffer(1.5)).difference(agua).difference(areas)
    ref=next(s for s in d['sec'] if s['k']=='hyb' and cerca(((s['b'][0]+s['b'][2])/2,(s['b'][1]+s['b'][3])/2),250))
    for g in getattr(zona,'geoms',[zona]):
        g=g.buffer(-1).buffer(1).simplify(2)
        for q in getattr(g,'geoms',[g]):
            if q.area<300:continue
            d['sec'].append({'d':''.join('M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in list(r.coords)[:-1])+'Z' for r in [q.exterior,*q.interiors]),'b':list(q.bounds),'k':'hyb','a':ref['a'],'w':ref['w'],'h':ref['h']})
    P_=STRtree([zona])
    d['campos']=[f for f in d['campos'] if not len(P_.query(box(f[0],f[1],f[0]+f[2],f[1]+f[3]),predicate='intersects'))]
    d['granjas']=[g for g in d['granjas'] if not len(P_.query(Point(g),predicate='intersects'))]
    d['poi']=[p for p in d['poi'] if not(p[0].startswith(('Granja','Establo')) and len(P_.query(Point(p[2],p[3]),predicate='intersects')))]
    dentro=unary_union([hechos,zona]).buffer(10)
    print('metro Kalar: estaciones fuera de la ciudad',sum(not dentro.contains(Point(*M['s'][n+'|kl'])) for n in P),'de',len(P))
