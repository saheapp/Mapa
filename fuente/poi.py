# comercio, ocio, deporte, transporte y servicios, por zonas (lo ejecuta svc.py)
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import unary_union
from shapely.prepared import prep
ave=prep(unary_union([LineString(r['p']).buffer(r['w']/2+7) for r in d['roads'] if r['c'] in(1,2) and len(r['p'])>1]))
BORDE=Polygon(d['city']).buffer(0).exterior
KSEC={k:d['sec'][v[0]]['k'] for v,k in KEY.items()}
def grupo(c):
    if city.contains(Point(c)):return 'C.A.'
    t=min(towns,key=lambda t:math.dist(c,(t['x'],t['y'])))
    return t['n'] if math.dist(c,(t['x'],t['y']))<t['r']*1.7 else None
G={}
for i,c in enumerate(cells):
    if i in taken or DIP.contains(Point(c[0])):continue
    g=grupo(c[0])
    if g:G.setdefault(g,[]).append(i)
TW={t['n']:t for t in towns}
def afuera(i,g):
    c=cells[i][0]
    if g=='C.A.':return KSEC[i]=='ind' or BORDE.distance(Point(c))<55
    return math.dist(c,(TW[g]['x'],TW[g]['y']))>TW[g]['r']*.62
EN={i:ave.contains(Point(cells[i][0])) for g in G for i in G[g]}
def centro(i,g):
    c=cells[i][0];o=(gob['x'],gob['y']) if g=='C.A.' else (TW[g]['x'],TW[g]['y'])
    return math.dist(c,o)<(330 if g=='C.A.' else TW[g]['r']*.7)
ZONA={'av':lambda i,g:EN[i],'barrio':lambda i,g:True,'centro':lambda i,g:centro(i,g),
      'periferia':lambda i,g:afuera(i,g) and KSEC[i]!='sky','centro_av':lambda i,g:EN[i] and centro(i,g)}
# nombre, zona, (nx,ny), cantidades C.A., Orma, Gormeros/Seneca, region, poblado
T=[('Base militar','periferia',(5,4),(2,1,0,0,0)),('Parque de atracciones','periferia',(5,4),(2,1,0,0,0)),
('Zoológico','periferia',(4,4),(1,1,0,0,0)),('Prisión','periferia',(4,3),(2,1,0,0,0)),('Cementerio','periferia',(4,3),(4,2,1,1,0)),
('Planta de agua','periferia',(3,2),(2,1,1,0,0)),('Planta de energía','periferia',(3,2),(2,1,1,0,0)),('Campo de tiro','periferia',(3,2),(3,2,1,0,0)),
('Estación de tren','av',(3,1),(2,1,1,0,0)),('Terminal de autobuses','av',(2,2),(4,2,1,1,0)),('Centro comercial','av',(2,2),(30,14,3,1,0)),
('Acuario','av',(2,1),(1,0,0,0,0)),
('Tribunal','centro',(1,1),(8,4,1,0,0)),('Registro Civil','centro',(1,1),(10,5,1,1,0)),('Museo','centro',(1,1),(20,8,2,0,0)),
('Teatro','centro',(1,1),(12,6,1,0,0)),('Edificio de oficinas','centro_av',(1,1),(140,50,8,0,0)),
('Hotel','av',(1,1),(70,30,5,1,0)),('Banco','av',(1,1),(60,30,6,2,1)),('Armería de la SGKR','av',(1,1),(8,4,1,0,0)),
('Restaurante','av',(1,1),(300,140,25,6,3)),('Café','av',(1,1),(180,80,15,3,2)),('Bar','av',(1,1),(90,40,8,2,1)),
('Tienda','av',(1,1),(200,90,16,4,2)),('Mercado','av',(1,1),(20,10,3,1,1)),('Cine','av',(1,1),(30,14,3,1,0)),
('Gasolinera','av',(1,1),(90,45,8,2,1)),('Estacionamiento','av',(1,1),(60,25,5,0,0)),
('Iglesia','barrio',(1,1),(36,18,4,2,1)),
('Biblioteca','barrio',(1,1),(30,12,3,1,1)),('Gimnasio','barrio',(1,1),(80,35,7,2,1)),('Cancha deportiva','barrio',(1,1),(90,40,8,3,2)),
('Piscina','barrio',(1,1),(30,14,3,1,0)),('Oficina de correos','barrio',(1,1),(25,12,2,1,1)),('Centro de adopción animal','barrio',(1,1),(8,4,1,1,0))]
INVK={v:k for k,v in KEY.items()};vecino=set();poi=[];faltan=[]
def marca(blk):
    for b in blk:
        si,i,j=INVK[b]
        for p,q in((0,0),(1,0),(-1,0),(0,1),(0,-1)):
                v=KEY.get((si,i+p,j+q))
                if v is not None:vecino.add(v)
def bloque(i,nx,ny):
    si,ci,cj=INVK[i];blk=[KEY.get((si,ci+p,cj+q)) for p in range(nx) for q in range(ny)]
    if any(b is None or b in taken or b in vecino for b in blk):return None
    return blk
FLEX=('Restaurante','Café','Tienda','Mercado','Cine')
T.sort(key=lambda t:t[0] in FLEX)  # lo que exige avenida se coloca primero
col={'C.A.':0,'Orma':1,'Gormeros':2,'Seneca':2}
for g in G:
    k=col[g] if g in col else 3 if TW[g]['t']=='reg' else 4
    for nom,zn,(nx,ny),n in T:
        n=n[k]
        if not n:continue
        pool=[i for i in G[g] if i not in taken and i not in vecino and ZONA[zn](i,g)]
        pool.sort(key=morton);R_=random.Random(f'{g}{nom}')
        hechos=0;usados=[]
        for vuelta in range(8):
            if hechos>=n or not pool:break
            paso=len(pool)/(n-hechos);ini=R_.random()*paso
            for m in range(n-hechos):
                a=int(ini+m*paso)
                for t_ in range(a,min(len(pool),a+max(1,int(paso)))):
                    blk=bloque(pool[t_],nx,ny)
                    if not blk:continue
                    if (nx,ny)==(1,1):q=cells[blk[0]][1]
                    else:q=edge(*INVK[blk[0]],nx,ny)[0]
                    taken.update(blk);marca(blk)
                    x=sum(cells[b][0][0] for b in blk)/len(blk);y=sum(cells[b][0][1] for b in blk)/len(blk)
                    hechos+=1
                    lug='la C.A. de Or' if g=='C.A.' else g
                    poi.append([nom,f'{nom} de {lug}, n.º {hechos}',round(x,1),round(y,1),q]);break
        # si la zona se llena, se amplia sin juntarlos: la periferia admite anillo mas ancho y los comercios, calles cercanas a la avenida
        # armerias, gasolineras, estacionamientos, bares, etc. solo sobre avenida; los comercios de barrio si pueden entrar entre casas
        if hechos<n and (zn=='periferia' or nom in('Tienda','Café','Restaurante','Mercado','Cine')):
            resto=[i for i in G[g] if i not in taken and i not in vecino and (zn in('periferia','av') and math.dist(cells[i][0],(TW[g]['x'],TW[g]['y']) if g!='C.A.' else (gob['x'],gob['y']))>(TW[g]['r']*.45 if g!='C.A.' else 200) if zn=='periferia' else True)]
            R_.shuffle(resto)
            for i in resto:
                if hechos>=n:break
                blk=bloque(i,nx,ny)
                if not blk:continue
                q=cells[blk[0]][1] if (nx,ny)==(1,1) else edge(*INVK[blk[0]],nx,ny)[0]
                taken.update(blk);marca(blk);hechos+=1
                x=sum(cells[b][0][0] for b in blk)/len(blk);y=sum(cells[b][0][1] for b in blk)/len(blk)
                poi.append([nom,f"{nom} de {'la C.A. de Or' if g=='C.A.' else g}, n.º {hechos}",round(x,1),round(y,1),q])
        while hechos<n and nx>2:  # recinto grande sin hueco: se reduce
            nx,ny=nx-1,max(2,ny-1)
            for i in G[g]:
                if hechos>=n:break
                if i in taken or not ZONA['periferia'](i,g):continue
                blk=bloque(i,nx,ny)
                if not blk:continue
                taken.update(blk);marca(blk);hechos+=1
                x=sum(cells[b][0][0] for b in blk)/len(blk);y=sum(cells[b][0][1] for b in blk)/len(blk)
                poi.append([nom,f"{nom} de {g}, n.º {hechos}",round(x,1),round(y,1),edge(*INVK[blk[0]],nx,ny)[0]])
        if hechos<n:faltan.append((g,nom,n-hechos))
# bancos: reparto entre los nacionales segun su cuota de activos (Estructura de la economia)
BK=[('Bank Wolfenstein',34),('Bank Or Natsion (BON)',25),('Arvekbank',22),('Bank Wast (BAO)',19),('Bank fon Abaria',18)]
RB=random.Random(5);sucs=[x for x in poi if x[0]=='Banco'];N_=len(sucs);tot=sum(w for _,w in BK)
bolsa=[b for b,w in BK for _ in range(round(N_*w/tot))];bolsa+=['Bank Wolfenstein']*(N_-len(bolsa));del bolsa[N_:];RB.shuffle(bolsa)
cnt_={}
for x,b in zip(sucs,bolsa):
    lug=x[1].split(' de ',1)[1].rsplit(', n.º',1)[0];cnt_[(b,lug)]=cnt_.get((b,lug),0)+1
    x[1]=f'{b}, sucursal de {lug}, n.º {cnt_[(b,lug)]}'
print('bancos',{b:bolsa.count(b) for b,_ in BK})
# iglesias: solo cristianas (edificacion permitida desde 02.10.2155), segun el censo 2146
igs=[x for x in poi if x[0]=='Iglesia'];N_=len(igs);RI=random.Random(9)
DN=[('protestante',13.6),('católica',5.8),('ortodoxa',5.0)]
bi=[b for b,w in DN for _ in range(round(N_*w/24.4))];bi+=['protestante']*(N_-len(bi));del bi[N_:];RI.shuffle(bi);cn={}
for x,b in zip(igs,bi):
    lug=x[1].split(' de ',1)[1].rsplit(', n.º',1)[0];cn[(b,lug)]=cn.get((b,lug),0)+1
    x[1]=f'Iglesia {b} de {lug}, n.º {cn[(b,lug)]}'
print('iglesias',{b:bi.count(b) for b,_ in DN})
d['poi']=poi
print('sitios',len(poi),'sin colocar',sum(f[2] for f in faltan),faltan[:30])
