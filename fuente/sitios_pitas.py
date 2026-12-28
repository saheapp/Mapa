# lugares de Pitas que nombra la enciclopedia (lo llama lazy.py despues de colonias); posiciones de Claude
import math,random,re
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from colonias import anillos
def sitios(d):
    T={i:Polygon(d[f'terr{9+i}']).buffer(0) for i in range(6)};pit=unary_union(list(T.values()));c=pit.centroid
    agua=[Polygon(r).buffer(0) for r in anillos(d['nat']['water']) if len(r)>2]
    bosq=[Polygon(r).buffer(0) for r in anillos(d['nat']['wood']) if len(r)>2]
    town={t['n']:(t['x'],t['y']) for t in d['towns'] if t.get('v',0)>=8}
    ocup=agua+[LineString(r['p']).buffer(r['w']/2+1) for r in d['roads'] if len(r['p'])>1]+[Polygon(a['p']).buffer(2) for a in d['areas']]
    ocup+=[Polygon(e[0]).buffer(1) for e in d['ed']]+[Polygon(s[4]).buffer(1) for s in d['poi']+d['svc'] if len(s)>4]
    ocup+=[Polygon(r).buffer(0) for s in d['sec'] for r in anillos(s['d']) if len(r)>2 and s['b'][3]>7000]
    def libre(cx,cy,w,h,r0,terr=pit,paso=None):
        A=STRtree(ocup)
        for r in range(r0,r0+900,paso or 8):
            for a in range(0,360,12):
                x,y=cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a));b=box(x-w/2,y-h/2,x+w/2,y+h/2)
                if terr.contains(b) and not any(b.intersects(ocup[k]) for k in A.query(b)):return round(x),round(y),b
        raise SystemExit(f'sin sitio cerca de {cx},{cy}')
    def quita_campos(b):d['campos']=[f for f in d['campos'] if not b.intersects(box(f[0],f[1],f[0]+f[2],f[1]+f[3]))]
    nodos=[p for s,h,v in d['g'] if not h for p in s]
    def camino(n,x,y):
        a=min(nodos,key=lambda q:math.dist(q,(x,y)));m=max(2,int(math.dist(a,(x,y))//8))
        pts=[[round(a[0]+(x-a[0])*k/m,1),round(a[1]+(y-a[1])*k/m,1)] for k in range(m+1)];pts[0]=list(a)
        d['roads'].append({'n':n,'w':1.2,'c':3,'p':pts});d['g']+=[[[u,v],0,40] for u,v in zip(pts,pts[1:])]
    # aeropuertos
    for nom,ciu,w,h in (('Aeropuerto Internacional de Salvora','Salvora',96,56),('Aeropuerto de Solmira','Solmira',64,34)):
        x,y,b=libre(*town[ciu],w+10,h+10,190);b=box(x-w/2,y-h/2,x+w/2,y+h/2);quita_campos(b);ocup.append(b)
        d['areas'].append({'n':nom,'t':'air','x':x,'y':y,'p':[[x+w/2,y-h/2],[x+w/2,y+h/2],[x-w/2,y+h/2],[x-w/2,y-h/2]]})
        d['places'].append({'n':nom,'x':x,'y':y,'k':3});camino(f'Acceso al {nom}',x-w/2,y)
    # central nuclear (Durango)
    x,y,b=libre(*town['Durango'],30,24,100);quita_campos(b);ocup.append(b)
    d['poi'].append(['Planta de energía','Central nuclear de Durango',x,y,[[x-11,y-8],[x+11,y-8],[x+11,y+8],[x-11,y+8]]]);camino('Camino de la Central',x-11,y)
    # monumentos: un edificio existente de su tipo, cercano, toma el nombre
    usados=set()
    def nombra(tipo,nuevo,cerca):
        k=min((i for i,p in enumerate(d['poi']) if p[0]==tipo and i not in usados),key=lambda i:math.dist(cerca,(d['poi'][i][2],d['poi'][i][3])))
        usados.add(k);d['poi'][k][1]=nuevo;print(nuevo,round(math.dist(cerca,(d['poi'][k][2],d['poi'][k][3]))*.025,1),'km')
    nombra('Iglesia','Iglesia de Idoleg',(T[2].centroid.x,T[2].centroid.y))
    nombra('Museo','Museo Distrital Tavudel',town['Veluno'])
    nombra('Teatro','Sala de música Nofrask',town['Loreto'])
    nombra('Mercado','Mercado de Praluz',town['Salvora'])
    nombra('Tienda','Taller de Trevanost',town['Salvora'])
    s=next(p for p in d['places'] if p['n']=='Presidencia del Distrito de Veltis')
    d['places'].append({'n':'Palacio Kodrenis','x':s['x']+14,'y':s['y'],'k':2})
    # naturaleza: rasgos reales en el rumbo que da la enciclopedia
    def rumbo(p,r):return ('N' not in r or p.y<c.y) and ('S' not in r or p.y>c.y) and ('E' not in r or p.x>c.x) and ('O' not in r or p.x<c.x)
    W=STRtree(agua);tomados=[]
    def marca(nom,x,y):tomados.append((x,y));d['sites'].append([round(x),round(y),nom]);print(nom,round(x),round(y))
    def elige(nom,L,r,nota):
        cand=[]
        for g in L:
            p=g.representative_point()
            if pit.contains(p) and rumbo(p,r) and all(math.dist((p.x,p.y),u)>200 for u in tomados):cand.append((nota(g,p),p.x,p.y))
        _,x,y=max(cand);marca(nom,x,y)
    g=min((g for g in agua if not g.is_empty),key=lambda g:abs(g.centroid.x-2518)+abs(g.centroid.y-10647));q=g.representative_point();marca('Lago Fiol',q.x,q.y)   # unico con forma de herradura en el sur
    elige('Parque Nacional Fumorad',bosq,'SE',lambda g,p:g.area)
    elige('Humedal Beek',[g for g in agua if g.area>80],'SE',lambda g,p:g.area)
    elige('Bosque Dupe',bosq,'NE',lambda g,p:g.area/(1+agua[W.nearest(p)].distance(p)/50))
    elige('Zepuladiko',bosq,'SO',lambda g,p:g.area)
    elige('Acantilados Korsunde',[g for g in bosq if g.area>400 and agua[W.nearest(g)].distance(g)<30],'E',lambda g,p:p.x)
    f=min(d['campos'],key=lambda f:math.dist((f[0],f[1]),town['Noresto']) if math.dist((f[0],f[1]),town['Noresto'])>200 else 1e9);marca('Campos de cebada Sunafe',f[0],f[1])
    av=min((p for r in d['roads'] if r['c']==1 for p in r['p']),key=lambda p:abs(math.dist(p,town['Salvora'])-60));marca('Paan, avenida de balcones',*av)
    # pueblos magicos: lugar turistico con caserio; no son nivel administrativo
    R=random.Random(5)
    for nom,cx,cy,terr in (('Ronzalen',*town['Chelbrisa'],T[5]),('Torentil',*town['Noresto'],T[1]),('Tamliu',*town['Corsod'],T[4]),
                           ('Chelpomur',*town['Mitin'],T[2]),('Gorlipfo',*town['Wapanaki'],T[3])):
        x,y,b=libre(cx,cy,56,44,260,terr.buffer(-20));quita_campos(b);ocup.append(b)
        forma=[[x-20,y-14],[x+2,y-17],[x+21,y-8],[x+18,y+14],[x-5,y+16],[x-21,y+9]]
        d['sec'].append({'d':'M'+'L'.join(f'{a} {b_}' for a,b_ in forma)+'Z','b':[x-23,y-17,x+21,y+16],'k':'sub','a':round(R.uniform(-.7,.7),3),'w':5,'h':7})
        marca(f'Pueblo mágico de {nom}',x,y);camino(f'Camino de {nom}',x,y)
    # metros (lineas y estaciones de la enciclopedia; trazo segun su plano)
    M=d['metro']
    def metro(ciu,km,lineas,pos,colores,tag):
        L=[[pos[n] for n in l] for l in lineas];px=sum(math.dist(a,b) for l in L for a,b in zip(l,l[1:]));k=km*40/px
        xs=[p[0] for p in pos.values()];ys=[p[1] for p in pos.values()];mx,my=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2;cx,cy=town[ciu]
        key={n:n+'|'+tag for n in pos}
        for n,(a,b) in pos.items():M['s'][key[n]]=[round(cx+(a-mx)*k,1),round(cy+(b-my)*k,1)]
        for i,l in enumerate(lineas):M['l'].append([key[n] for n in l]);M['c'].append(colores[i]);M['n'].append(f'Metro de {ciu}, línea {i+1}')
    P={'Garderd':(143,423),'Aiwar':(313,370),'Pyranemo':(473,386),'Erdir':(590,520),'Tirondo':(658,680),'Lithoir':(696,856),'Perlund':(877,925),'Tolgag':(1061,947),'Hegysunu':(1234,856),'Dagsing':(1386,948),'Chitsapelits':(1531,1049),'Orsen':(1608,1209),'Echum':(1730,1322),'Brunir':(1904,1362),
       'Gnistul':(233,1303),'Nahtsum':(386,1235),'Dosarits':(524,1144),'Holdar':(610,1000),'Liutweih':(808,717),'Mamafonits':(889,563),'Haimsern':(910,389),'Pyrir':(1062,299),'Gorrior':(1223,223),'Teorin':(1400,245),'Tirhodei':(1576,273),
       'Harrietxe':(979,1512),'Terbatein':(1058,1354),'Liuttopo':(1125,1192),'Guneag':(1178,1024),'Lorbec':(1363,734),'Irigorri':(1509,637),'Tolgoihan':(1684,605),'Brondel':(1859,572)}
    metro('Salvora',44,[['Garderd','Aiwar','Pyranemo','Erdir','Tirondo','Lithoir','Perlund','Tolgag','Hegysunu','Dagsing','Chitsapelits','Orsen','Echum','Brunir'],
        ['Gnistul','Nahtsum','Dosarits','Holdar','Lithoir','Liutweih','Mamafonits','Haimsern','Pyrir','Gorrior','Teorin','Tirhodei'],
        ['Harrietxe','Terbatein','Liuttopo','Guneag','Hegysunu','Lorbec','Irigorri','Tolgoihan','Brondel']],P,['#d62f2f','#1f6fd0','#3e9a2a'],'sv')
    S={'Thifimits':(146,844),'Clornandits':(338,727),'Hasmenits':(539,638),'Dopelmits':(752,710),'Shipuldits':(949,668),'Prandunits':(1108,509),'Bretalits':(1281,367),'Grolmordits':(1478,260),'Plaz 26 Janah':(1690,265),'Chalmulits':(1902,342)}
    metro('Solmira',12,[list(S)],S,['#d62f2f'],'sm')
    # poligonos repetidos se anulan entre si al pintar (relleno par-impar)
    for k in ('water','wood'):
        d['nat'][k]=''.join(dict.fromkeys(r.strip() for r in re.findall(r'M[^M]+',d['nat'][k])))
    ampliar(d,T[0],town)
# mancha urbana de Salvora y Solmira: crece alrededor del metro, irregular, con la misma traza
def ampliar(d,distrito,town):
    R=random.Random(33);M=d['metro']
    agua=unary_union([Polygon(r).buffer(0) for r in anillos(d['nat']['water']) if len(r)>2])
    bosq=unary_union([Polygon(r).buffer(0) for r in anillos(d['nat']['wood']) if len(r)>2])
    areas=unary_union([Polygon(a['p']).buffer(7) for a in d['areas']])
    viejo=[Polygon(r).buffer(0) for s in d['sec'] for r in anillos(s['d']) if len(r)>2 and s['b'][3]>7000]
    hecho=unary_union(viejo)
    for ciu,tag in (('Salvora','|sv'),('Solmira','|sm')):
        cx,cy=town[ciu];L=[[M['s'][n] for n in l] for l in M['l'] if l[0].endswith(tag)]
        partes=[LineString(l).buffer(R.uniform(24,34),quad_segs=3) for l in L]
        for l in L:
            for x,y in l:
                for _ in range(3):partes.append(Point(x+R.uniform(-30,30),y+R.uniform(-30,30)).buffer(R.uniform(16,44),quad_segs=2))
        U=unary_union(partes).buffer(45).buffer(-45).intersection(distrito.buffer(-10))
        U=U.difference(hecho.buffer(1.5)).difference(agua.buffer(4)).difference(bosq).difference(areas)
        ref=min((s for s in d['sec'] if s['k']=='hyb'),key=lambda s:math.dist((cx,cy),((s['b'][0]+s['b'][2])/2,(s['b'][1]+s['b'][3])/2)))
        n=0;km2=0
        for g in getattr(U,'geoms',[U]):
            g=g.buffer(-1).buffer(1).simplify(2)
            for q in getattr(g,'geoms',[g]):
                if q.area<300:continue
                x0,y0,x1,y1=q.bounds
                d['sec'].append({'d':''.join('M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in list(r.coords)[:-1])+'Z' for r in [q.exterior,*q.interiors]),
                    'b':[x0,y0,x1,y1],'k':'hyb','a':ref['a'],'w':ref['w'],'h':ref['h']});n+=1;km2+=q.area/1600
        P=STRtree([U])
        d['campos']=[f for f in d['campos'] if not len(P.query(box(f[0],f[1],f[0]+f[2],f[1]+f[3]),predicate='intersects'))]
        fuera=[p for p in d['poi'] if p[0].startswith(('Granja','Establo')) and len(P.query(Point(p[2],p[3]),predicate='intersects'))]
        d['poi']=[p for p in d['poi'] if p not in fuera]
        d['granjas']=[g for g in d['granjas'] if not len(P.query(Point(g),predicate='intersects'))]
        reparte(d,ciu,town,U,hecho,n,km2)
        dentro=unary_union([hecho,U]).buffer(8);pts=[p for l in L for p in l]
        print(ciu,'ampliada',n,'sectores',round(km2,1),'km2; granjas retiradas',len(fuera),'; estaciones fuera',sum(not dentro.contains(Point(p)) for p in pts),'de',len(pts))
# reparte (sin crear) institutos, servicios, comercios y sedes de la ciudad vieja a las zonas nuevas
def _hsh(a,b,c):return (((a+9001)*73856093)^((b+7001)*19349663)^((c+1)*83492791))&0xffffffff
def _manzanas(d,indices,libres):
    vias=[LineString(r['p']).buffer(r['w']/2+.4) for r in d['roads'] if len(r['p'])>1];A=STRtree(vias);out=[]
    for k in indices:
        s=d['sec'][k];g=unary_union([Polygon(r).buffer(0) for r in anillos(s['d']) if len(r)>2 and Polygon(r).area>0]) if False else None
        R_=[Polygon(r).buffer(0) for r in anillos(s['d']) if len(r)>2];g=R_[0].difference(unary_union(R_[1:])) if len(R_)>1 else R_[0]
        c,n=math.cos(s['a']),math.sin(s['a']);w,h=s['w'],s['h'];x0,y0,x1,y1=s['b']
        U=[(x*c+y*n,-x*n+y*c) for x in(x0,x1) for y in(y0,y1)]
        for i in range(int(min(u for u,v in U)//w),int(max(u for u,v in U)//w)+1):
            for j in range(int(min(v for u,v in U)//h),int(max(v for u,v in U)//h)+1):
                if _hsh(i,j,k>>3)%17==0:continue
                Q=Polygon([(u*c-v*n,u*n+v*c) for u,v in ((i*w+.3,j*h+.3),((i+1)*w-.3,j*h+.3),((i+1)*w-.3,(j+1)*h-.3),(i*w+.3,(j+1)*h-.3))])
                if g.contains(Q) and not any(Q.intersects(vias[m]) for m in A.query(Q)) and libres(Q):out.append((Q.centroid.x,Q.centroid.y))
    return out
def reparte(d,ciu,town,U,hecho,nsec,km2):
    cx,cy=town[ciu];R=random.Random(7)
    nuevos=range(len(d['sec'])-nsec,len(d['sec']))
    viejos=[k for k,s in enumerate(d['sec'][:len(d['sec'])-nsec]) if s['k']=='hyb' and math.dist((cx,cy),((s['b'][0]+s['b'][2])/2,(s['b'][1]+s['b'][3])/2))<260]
    zona=unary_union([Polygon(r).buffer(0) for k in viejos for r in anillos(d['sec'][k]['d']) if len(r)>2])
    ocup=[Polygon(e[0]) for e in d['ed']]+[Polygon(s[4]) for s in d['poi']+d['svc'] if len(s)>4]+[Polygon(a['p']).buffer(1) for a in d['areas']]
    T_=STRtree(ocup)
    libres=lambda Q:not any(Q.intersects(ocup[m]) for m in T_.query(Q))
    N=_manzanas(d,nuevos,libres);V=_manzanas(d,viejos,libres);R.shuffle(N);R.shuffle(V)
    f=U.area/(U.area+zona.area)
    # cada elemento: (grupo, centro, funcion que lo mueve)
    items=[];P=STRtree([zona.buffer(3)])
    def dentro(x,y):return len(P.query(Point(x,y),predicate='intersects'))>0
    def mueve_q(q,dx,dy):return [[round(a+dx,2),round(b+dy,2)] for a,b in q]
    for e in d['ed']:
        x=sum(p[0] for p in e[0])/4;y=sum(p[1] for p in e[0])/4
        if dentro(x,y):
            def m(nx,ny,e=e,x=x,y=y):e[0]=mueve_q(e[0],nx-x,ny-y)
            items.append((f'ed{e[1][0][0]}',(x,y),m))
    for L in (d['svc'],d['poi']):
        for e in L:
            if dentro(e[2],e[3]) and not e[0].startswith(('Granja','Establo')) and len(e)>4 and not any(t in e[1] for t in ('Idoleg','Tavudel','Nofrask','Praluz','Trevanost','Centro de visitantes')):
                def m(nx,ny,e=e):e[4]=mueve_q(e[4],nx-e[2],ny-e[3]);e[2],e[3]=round(nx,1),round(ny,1)
                items.append((e[0],(e[2],e[3]),m))
    grupos={}
    for it in items:grupos.setdefault(it[0],[]).append(it)
    puestos=[];mov=0;quedan={}
    def lejos(c,mismos):return min([math.dist(c,p) for p in mismos] or [1e3])
    for g,L in sorted(grupos.items(),key=lambda kv:-len(kv[1])):
        k=round(f*len(L));resto=list(L)
        for _ in range(k):      # sale el mas amontonado de los que quedan
            a=min(resto,key=lambda it:lejos(it[1],[o[1] for o in resto if o is not it]));resto.remove(a)
        fuera=[it for it in L if it not in resto];mios=[]
        for it in fuera:
            if not N:break
            c=max(R.sample(N,min(500,len(N))),key=lambda c:min(lejos(c,mios),90)+3*min(lejos(c,puestos),14))
            N.remove(c);mios.append(c);puestos.append(c);it[2](*c);mov+=1
    print(ciu,'repartidos',mov,'de',len(items),'; parte nueva',round(f,2))
    # sedes de gobierno: separadas entre si
    sedes=[a for a in d['areas'] if a['t']=='lm' and a['n'].startswith(('Secretaría','Congreso','ONP Estatal','ONS Estatal')) and math.dist((a['x'],a['y']),(cx,cy))<260]
    tomadas=[(a['x'],a['y']) for a in d['areas'] if a['n']==f'Presidencia del Distrito de {ciu}'] or [(cx,cy)]
    cand=[c for c in V+N if math.dist(c,(cx,cy))<230 and c not in puestos]
    for a in sedes:
        c=max(cand,key=lambda c:min(min(math.dist(c,t) for t in tomadas),130)+R.random()*8);cand.remove(c);tomadas.append(c)
        dx,dy=c[0]-a['x'],c[1]-a['y'];a['p']=[[round(x+dx,2),round(y+dy,2)] for x,y in a['p']];a['x'],a['y']=round(c[0],1),round(c[1],1)
        for pl in d['places']:
            if pl['n']==a['n']:pl['x'],pl['y']=a['x'],a['y']
        print(a['n'],'a',round(math.dist(c,(cx,cy))*.025,1),'km del centro')
