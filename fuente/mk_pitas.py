# genera pitas_gen.py (un distrito de Pitas por llamada) y merge_p.py a partir de los de Lora
s=open('lora.py').read()
def R(a,b,n=1):
    global s
    assert a in s,a;s=s.replace(a,b,n)
def T(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
R("d0=json.load(open('data5_de.json'))","""import sys
IDX=int(sys.argv[1]);d0=json.load(open(f'data5_p{IDX}.json'))
#          distrito, ciudades (la primera es cabecera), regiones (con sus poblados), ciudad->region, estadio por ciudad
DIST=[('Salvora',['Salvora','Solmira','Skroomnaha'],{'Vundol':['Kira'],'Voldana':['Mantago']},{'Salvora':'Vundol','Solmira':'Vundol','Skroomnaha':'Voldana'},{'Solmira':'Spardt Solmira'}),
('Torent',['Noresto','Ertsfelnaha'],{'Brenadris':['Ronda','Kalmar'],'Ertsfelnaha':['Conde','Tolven'],'Eikbwi':['Nairn']},{'Noresto':'Brenadris','Ertsfelnaha':'Ertsfelnaha'},{'Ertsfelnaha':'Pisokma Nowsta'}),
('Karsin',['Tlomachur','Mitin'],{'Siorzvaas':['Amelye','Arroyo'],'Noresto':['Lund','Merisa'],'Greenveld':['Cadinte']},{'Tlomachur':'Siorzvaas','Mitin':'Greenveld'},{'Tlomachur':'Spardt Colty','Mitin':'Hlebilion fon Tru'}),
('Veltis',['Veluno','Wapanaki'],{'Tougelsch':['Tougelsch','Tarbes'],'Veluno':['Halvy']},{'Veluno':'Veluno','Wapanaki':'Tougelsch'},{'Veluno':'Spardt Rokk'}),
('Morkala',['Loreto','Kaluno'],{'Tamliu':['Corsod'],'Loreto':['Salcedo','Ostrava']},{'Loreto':'Loreto','Kaluno':'Tamliu'},{'Loreto':'Spardt Morkala'}),
('Ronzal',['Chelbrisa','Pladomur'],{'Ruvtan':['Kira'],'Belsar':['Durango','Velde']},{'Chelbrisa':'Ruvtan','Pladomur':'Belsar'},{'Chelbrisa':'Spardt Staat fon Pitas'})]
DN,CIUS,POB0,CREG,EST=DIST[IDX]
usados_n={t['n'] for t in d0['towns']}
def unico(n):
    while n in usados_n:n+='\\u200b'
    usados_n.add(n);return n""")
# territorio y regiones
T("C_=json.load(","# ---------- naturaleza ----------","""AP=lambda pts:Polygon([ax(lo,la) for la,lo in pts]).buffer(0)
previos=[Polygon(d0[k_]).buffer(0) for k_ in ['ca','terr']+[f'terr{i}' for i in range(2,9+IDX)]]
ya=unary_union(previos).buffer(1)
terr=big_(AP(json.load(open('pitas/contornos.json'))[DN]).difference(ya)).simplify(6)
NOM=list(POB0)
# regiones: reparto por cercania, nombradas de oeste a este o de norte a sur segun la forma
xs_,ys_=np.arange(*terr.bounds[::2],25),np.arange(*terr.bounds[1::2],25);pr_=prep(terr)
pts_=np.array([(x,y) for x in xs_ for y in ys_ if pr_.contains(Point(x,y))])
rs_=np.random.RandomState(3);C_=pts_[rs_.choice(len(pts_),len(NOM),replace=False)]
for _ in range(60):
    lab_=((pts_[:,None]-C_[None])**2).sum(2).argmin(1);C_=np.array([pts_[lab_==i].mean(0) for i in range(len(NOM))])
eje=0 if terr.bounds[2]-terr.bounds[0]>terr.bounds[3]-terr.bounds[1] else 1
C_=C_[np.argsort(C_[:,eje])]
from shapely.ops import voronoi_diagram
from shapely.geometry import MultiPoint
celdas=pl(voronoi_diagram(MultiPoint([tuple(c) for c in C_]),envelope=terr.envelope.buffer(2000)))
REG={n:big_(next(c_ for c_ in celdas if c_.contains(Point(tuple(C_[i])))).intersection(terr)) for i,n in enumerate(NOM)}
print(DN,'km2',round(terr.area/1600),{n:round(p.area/1600) for n,p in REG.items()})
""")
R("/tmp/osm/nat_l.pkl","/tmp/osm/nat_pi.pkl")
# relieve: filas hasta 35 N
R("DEM=np.zeros((5401,4501),np.int16)","DEM=np.zeros((7201,4501),np.int16)")
R("range(42,36,-1)","range(42,34,-1)")
# localidades
T("CZ,CG='Nalbiros'","# ---------- vias entre localidades","""NOMBRE={n:unico(n) for n in CIUS}
def reparto(reg,k,lejos):
    return semillas(reg,k,lejos)
CIU={}
for rg in NOM:
    cs_=[c for c in CIUS if CREG[c]==rg]
    if not cs_:continue
    if len(cs_)==1:CIU[NOMBRE[cs_[0]]]=(REG[rg].representative_point().x,REG[rg].representative_point().y)
    else:
        for c,p_ in zip(cs_,reparto(REG[rg],len(cs_),[])):CIU[NOMBRE[c]]=p_
CIU={NOMBRE[c]:CIU[NOMBRE[c]] for c in CIUS}
CZ=NOMBRE[CIUS[0]];CG=NOMBRE[CIUS[1]]
specs=[(n,'city',libre(p,60),80000,None) for n,p in CIU.items()]
lej=[s[2] for s in specs]
POB={rg:[] for rg in NOM};SEDE={}
for rg,ps in POB0.items():
    ciud=rg in CIUS and CREG[rg]==rg
    base=[p for p in ps if p==rg]
    k_=len(ps) if (base or ciud) else len(ps)+1
    cs=semillas(REG[rg],k_,[s[2] for s in specs]) if k_>1 else semillas(REG[rg],1,[s[2] for s in specs])
    c_=REG[rg].representative_point();cs.sort(key=lambda c:math.dist(c,(c_.x,c_.y)))
    if ciud:SEDE[rg]=NOMBRE[rg];resto=ps
    elif base:
        n_=unico(rg);SEDE[rg]=n_;POB[rg].append(n_);specs.append((n_,'pob',libre(cs[0],40),36000,rg));cs=cs[1:];resto=[p for p in ps if p!=rg]
    else:
        n_=unico(rg);SEDE[rg]=n_;specs.append((n_,'reg',libre(cs[0],40),27000,rg));cs=cs[1:];resto=ps
    for p,c in zip(resto,cs):
        n_=unico(p);POB[rg].append(n_);specs.append((n_,'pob',libre(c,40),22000,rg))
CEN={s[0]:s[2] for s in specs}
""")
R("def semillas(reg,k,lejos):","""def semillas(reg,k,lejos):
    lejos_=lejos""")
R("pr=prep(reg.buffer(-150))","pr=prep(reg.buffer(-100))")
R("all(math.dist((x,y),c)>500 for c in lejos)])","all(math.dist((x,y),c)>380 for c in lejos)])")
# vias: red del distrito y enlaces con lo ya construido
R("UN=unary_union([terr,orma,cat,vor]);","T0_={t['n']:(t['x'],t['y']) for t in d0['towns']}\ncerca_=sorted(T0_,key=lambda n:min(math.dist(T0_[n],p) for p in CEN.values()))\nUN=unary_union([terr]+[Point(T0_[n]).buffer(200) for n in cerca_[:40]]+[Point(p).buffer(200) for p in CEN.values()]).envelope;")
T("T0_={t['n']:(t['x'],t['y']) for t in d0['towns']}\nfrom shapely.ops","INTR=[(a,b,c,route","""from shapely.ops import nearest_points
EXT=[];
for n in sorted(T0_,key=lambda n:math.dist(T0_[n],CEN[CZ])):
    a_=min(CIU,key=lambda c:math.dist(CEN[c],T0_[n]))
    if all(math.dist(T0_[n],b)>700 for _,b in EXT):EXT.append((a_,T0_[n]))
    if len(EXT)==3:break
INT=[(CZ,CG,0)]+[(CZ,c,4) for c in list(CIU)[2:]]+[(CG,c,4) for c in list(CIU)[2:]]
for rg in NOM:
    s_=CEN[SEDE[rg]]
    if SEDE[rg] not in CIU:INT.append((SEDE[rg],min(CIU,key=lambda c:math.dist(s_,CEN[c])),4))
    INT+=[(p,SEDE[rg],4) for p in POB[rg] if p!=SEDE[rg]]
for i_,a in enumerate(NOM):
    for b in NOM[i_+1:]:
        if REG[a].distance(REG[b])<5:INT.append((SEDE[a],SEDE[b],4))
""")
# recintos: estadio segun catalogo, sin parques extra
T("    if t=='city':\n        if n==CZ:recinto","    # manzanas","""    if t=='city':
        e_=EST.get(n.rstrip('\\u200b'))
        if e_:recinto(e_,'track',28,20,(c[0]+rr*.5,c[1]-rr*.3))
        recinto('Parque de '+lug,'park',26,22,(c[0]-rr*.25,c[1]+rr*.2),False)
        recinto('Parque industrial de '+lug,'ind',34,24,(c[0]+rr*.7,c[1]+rr*.2),False)
        recinto('Parque empresarial de '+lug,'corp',30,22,(c[0]-rr*.6,c[1]-rr*.3),False)
    else:recinto('Parque de '+n,'park',14,11,(c[0]-rr*.2,c[1]+rr*.3),False)
""")
R("sede('Presidencia del Distrito de Lora',CZ)","""sede('Presidencia del Distrito de '+DN,CZ)
if DN=='Salvora':
    for n_ in ['Secretaría Estatal de Pitas','Congreso Estatal de Pitas','ONP Estatal de Pitas','ONS Estatal de Pitas']:sede(n_,CZ)""")
R("quota={n:(46,20,8,0) for n in CIU}","quota={n:(46,20,8,0) for n in CIU}")
R("NUM['principal']=NUM['reg']=NUM['pob']\n","")
R('''.replace("col={'C.A.':0,'Orma':1,'Gormeros':2,'Seneca':2}","col={'C.A.':0,'Orma':1,'Nalbiros':2,'Vortelas':2}").replace("(140,50,8,0,0)","(140,50,110,25,8)").replace("(60,30,6,2,1)","(60,30,14,4,1)")''',
 '''.replace("col={'C.A.':0,'Orma':1,'Gormeros':2,'Seneca':2}","col="+repr({n:2 for n in CIU}))''')
T("exec(poi_)\n","exec(open('calles.py').read())","exec(poi_)\n")
T("d['regs']=[{'n':'Región de '+n","HA_=int","""d['regs']=[{'n':'Región de '+n,'p':ring(p)} for n,p in REG.items()]
d['regs']+=[{'n':'Ciudad de '+c,'p':ring(big_(Point(CEN[c]).buffer(300,8).intersection(terr)))} for c in CIU]
regl=[]
ps_=list(REG.values())
for i in range(len(ps_)):
    for j in range(i+1,len(ps_)):
        l=ps_[i].boundary.intersection(ps_[j].buffer(3))
        for q in pl(linemerge(pl(l,'LineString')) if len(pl(l,'LineString'))>1 else l,'LineString'):
            if q.length>80:regl.append([[round(a),round(b)] for a,b in q.simplify(8).coords])
for c in CIU:
    q=Point(CEN[c]).buffer(300,8).exterior.intersection(terr)
    if q.geom_type=='LineString':regl.append([[round(a),round(b)] for a,b in q.coords])
d['regl']=regl
""")
R("data_lora.json","data_pitas.json");R("lora_ext.json","pitas_ext.json");R("Lora listo","Pitas listo")
open('pitas_gen.py','w').write(s)

m=open('merge_l.py').read()
def M(a,b):
    global m
    assert a in m,a;m=m.replace(a,b,1)
M("d=json.load(open('data5_de.json'));v=json.load(open('data_lora.json'));E=json.load(open('lora_ext.json'))",
  "import sys\nIDX=int(sys.argv[1]);d=json.load(open(f'data5_p{IDX}.json'));v=json.load(open('data_pitas.json'));E=json.load(open('pitas_ext.json'))")
i=m.index("for a,b,pts in E['ext']:");j=m.index("    dens=[fuera[0]]",i)
m=m[:i]+"""NB={(t['x'],t['y']):t['n'] for t in d['towns']}
for ne,(a,b,pts) in enumerate(E['ext']):
    destino=min(NB,key=lambda p:math.dist(p,b))
    car=ne>0;fuera=pts if car else [p for p in pts if not any(math.dist(p,(x,y))<r for x,y,r in urbano)]
    if len(fuera)<2:continue
    if car:vias.append({'n':'Carretera '+a.rstrip('\\u200b')+' - '+NB[destino].rstrip('\\u200b'),'w':1.4,'c':4,'p':pts})
    else:n_+=1;vias.append({'n':f'Autopista {n_}','w':1.8,'c':0,'p':fuera})
"""+m[j:]
M("for t in v['towns']:t['v']=7","for t in v['towns']:t['v']=8+IDX")
M("d['terr8']=v['terr']","d[f'terr{9+IDX}']=v['terr']")
M("DEM=np.zeros((5401,4501),np.int16)","DEM=np.zeros((7201,4501),np.int16)")
M("range(42,36,-1)","range(42,34,-1)")
M("json.dump(d,open('data5.json','w')","json.dump(d,open(f'data5_p{IDX+1}.json','w')")
open('merge_p.py','w').write(m)
s=open('pitas_gen.py').read()
a_="if terr.buffer(-r).contains(Point(q)) and "
assert a_ in s
s=s.replace(a_,a_+"all(math.dist(q,z[2])>320 for z in globals().get('specs',[])) and ",1)
open('pitas_gen.py','w').write(s)
