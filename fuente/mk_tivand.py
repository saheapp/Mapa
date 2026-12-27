import json
s=open('koral.py').read()
def R(a,b):
    global s
    assert a in s,a;s=s.replace(a,b,1)
def linea(ini,nuevo):
    global s
    a=s.index(ini);b=s.index("\n",a);s=s[:a]+nuevo+s[b:]
R("# Distrito de Koral:","# Distrito de Tivand:")
R("json.load(open('data5_se.json'))","json.load(open('data5_ko.json'))")
R("['rojo']","['tivand']");R("georef/contornos_k.json","georef/contornos_t.json")
linea("vor=unary_union(","vor=unary_union([Polygon(d0[k_]) for k_ in ('terr2','terr3','terr4')]).buffer(0);ya=unary_union([orma,cat,vor]).buffer(1)")
linea("NOM=[","NOM=['Tivand','Arlingtaron','Sarbomis']")
R("print('Koral km2'","print('Tivand km2'")
R("/tmp/osm/nat_k.pkl","/tmp/osm/nat_t.pkl")
linea("CIU={","x0_,y0_,x1_,y1_=terr.bounds;CIU={'Havrenzo':(terr.centroid.x,y0_+(y1_-y0_)*.3),'Rosvilt':(terr.centroid.x,y0_+(y1_-y0_)*.72)}")
linea("POB={","POB={'Tivand':['Tivand','Olenna'],'Arlingtaron':['Arlingtaron','Möruell'],'Sarbomis':['Nostrakán','Bälnell']}")
s=s.replace("range(4)","range(len(NOM))").replace("range(i+1,4)","range(i+1,len(NOM))")
a=s.index("_q=nearest_points(Point");b=s.index("INTR=[(a,b,c,route")
s=s[:a]+"""EXT=[('Havrenzo',T0_['Ciudad de Imuris']),('Rosvilt',T0_['Narevol']),('Havrenzo',T0_['Mirasol']),('Rosvilt',T0_['Mirasol'])]
INT=[('Havrenzo','Rosvilt',0)]
for rg in NOM:
    s_=CEN[SEDE[rg]]
    INT.append((SEDE[rg],min(CIU,key=lambda c:math.dist(s_,CEN[c])),4))
    INT+=[(p,SEDE[rg],4) for p in POB[rg] if p!=SEDE[rg]]
INT+=[('Tivand','Havrenzo',4),('Arlingtaron','Havrenzo',4),('Arlingtaron','Rosvilt',4),('Sarbomis','Rosvilt',4),('Tivand','Arlingtaron',4),('Arlingtaron','Sarbomis',4)]
"""+s[b:]
linea("if n=='Teldrim':recinto(","if n=='Havrenzo':recinto('Spardt Graes','stad',22,18,(c[0]+rr*.5,c[1]-rr*.3))")
R("sede('Presidencia del Distrito de Koral','Teldrim')","sede('Presidencia del Distrito de Tivand','Havrenzo')")
R("'Teldrim':2,'Narevol':2}","'Havrenzo':2,'Rosvilt':2}")
R("165000/.0625","HA_/.0625")
R("f_=open('farm.py').read()","HA_=int(round(terr.area/1600*8.8,-3))\nf_=open('farm.py').read()")
s=s.replace("replace('400000/.0625','HA_/.0625')","replace('400000/.0625',str(HA_)+'/.0625')")
s=s.replace("data_koral.json","data_tivand.json").replace("koral_ext.json","tivand_ext.json").replace("Koral listo","Tivand listo")
open('tivand.py','w').write(s)
m=open('merge_k.py').read()
def M(a,b):
    global m
    assert a in m,a;m=m.replace(a,b,1)
M("# une Koral","# une Tivand")
M("d=json.load(open('data5_se.json'));v=json.load(open('data_koral.json'));E=json.load(open('koral_ext.json'))",
  "d=json.load(open('data5_ko.json'));v=json.load(open('data_tivand.json'));E=json.load(open('tivand_ext.json'))")
a=m.index("    # hacia la C.A. y Mirasol");b=m.index("    dens=[fuera[0]]")
m=m[:a]+"""    car=b!=list(E['ext'][2][1])
    if car:
        fuera=pts
        dest={str(E['ext'][0][1]):'Imuris',str(E['ext'][1][1]):'Narevol',str(E['ext'][3][1]):'Mirasol'}[str(b)]
        vias.append({'n':'Carretera '+a+' - '+dest,'w':1.4,'c':4,'p':pts})
    else:n_+=1;vias.append({'n':f'Autopista {n_}','w':1.8,'c':0,'p':fuera})
"""+m[b:]
M("for t in v['towns']:t['v']=3","for t in v['towns']:t['v']=4")
M("d['terr4']=v['terr']","d['terr5']=v['terr']")
open('merge_t.py','w').write(m)
a=open('app4.js').read()
for x,y in [("if(D.terr4)q.addPath(poly(D.terr4));","if(D.terr4)q.addPath(poly(D.terr4));if(D.terr5)q.addPath(poly(D.terr5));"),
 ("D.terr4&&inP(x,y,D.terr4)?'Koral':null","D.terr4&&inP(x,y,D.terr4)?'Koral':D.terr5&&inP(x,y,D.terr5)?'Tivand':null"),
 ("...[1,2,3].flatMap(","...[1,2,3,4].flatMap(")]:
    assert x in a,x;a=a.replace(x,y,1)
open('app4.js','w').write(a)
