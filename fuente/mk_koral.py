s=open('seldas.py').read()
def R(a,b):
    global s
    assert a in s,a;s=s.replace(a,b,1)
R("# Distrito de Seldas:","# Distrito de Koral:")
R("json.load(open('data5_ov.json'))","json.load(open('data5_se.json'))")
R("['amarillo']","['rojo']");R("georef/contornos_s.json","georef/contornos_k.json")
R("vor=Polygon(d0['terr2']).buffer(0)","vor=unary_union([Polygon(d0['terr2']),Polygon(d0['terr3'])]).buffer(0)")
R("NOM=['Mirasol','Plesadur','Hëluell','Imuris']","NOM=['Vorenia','Gorchenal','Seldas','Fräsell']")
R("print('Seldas km2'","print('Koral km2'")
R("/tmp/osm/nat_s.pkl","/tmp/osm/nat_k.pkl")
R("CIU={'Ciudad de Eries':ax(-87.90,41.12),'Ciudad de Imuris':ax(-87.95,40.42)}","CIU={'Teldrim':ax(-89.0,37.75),'Narevol':ax(-88.65,38.2)}")
a=s.index("POB={");b=s.index("\n",a)
s=s[:a]+"POB={'Vorenia':['Vorenia','Valsolvor'],'Gorchenal':['Gorchemul','Davorin'],'Fräsell':['Chelbimur','Tëlpuell'],'Seldas':['Seldas','Seldasni']}"+s[b:]
a=s.index("EXT=[(");b=s.index("INTR=[(a,b,c,route")
s=s[:a]+"""_q=nearest_points(Point(CEN_['Narevol']),cat.exterior)[1]
EXT=[('Teldrim',(_q.x,_q.y)),('Narevol',T0_['Mirasol']),('Narevol',T0_['Orma'])]
INT=[('Teldrim','Narevol',0)]
for rg in NOM:
    s_=CEN[SEDE[rg]]
    INT.append((SEDE[rg],min(CIU,key=lambda c:math.dist(s_,CEN[c])),4))
    INT+=[(p,SEDE[rg],4) for p in POB[rg] if p!=SEDE[rg]]
INT+=[('Vorenia','Narevol',4),('Vorenia','Teldrim',4),('Gorchenal','Teldrim',4),('Gorchenal','Narevol',4),('Fräsell','Teldrim',4),('Seldas','Teldrim',4),('Fräsell','Seldas',4),('Vorenia','Gorchenal',4)]
"""+s[b:]
s=s.replace("CEN_['Narevol']","CEN['Narevol']")
R("EXT=[('Teldrim'","from shapely.ops import nearest_points\nEXT=[('Teldrim'") if False else None
s=s.replace("_q=nearest_points(","from shapely.ops import nearest_points\n_q=nearest_points(",1)
# estadios: solo los del Catalogo de estadios de alta capacidad
R("recinto('Spardt de '+lug,'stad',22,18,(c[0]+rr*.5,c[1]-rr*.3))","if n=='Teldrim':recinto('Spardt Teldrim','stad',22,18,(c[0]+rr*.5,c[1]-rr*.3))")
R("sede('Presidencia del Distrito de Seldas','Ciudad de Eries')","sede('Presidencia del Distrito de Koral','Teldrim')")
R("'Ciudad de Eries':2,'Ciudad de Imuris':2}","'Teldrim':2,'Narevol':2}")
R("115000/.0625","165000/.0625")
a=s.index("# los dos Mirasol");b=s.index("json.dump({'ext'")
s=s[:a]+"json.dump(d,open('data_koral.json','w'),ensure_ascii=False,separators=(',',':'))\n"+s[b:]
R("'seldas_ext.json'","'koral_ext.json'");s=s.replace('Seldas listo','Koral listo')
open('koral.py','w').write(s)
m=open('merge_s.py').read()
def M(a,b):
    global m
    assert a in m,a;m=m.replace(a,b,1)
M("# une Seldas","# une Koral")
M("d=json.load(open('data5_ov.json'));v=json.load(open('data_seldas.json'));E=json.load(open('seldas_ext.json'))",
  "d=json.load(open('data5_se.json'));v=json.load(open('data_koral.json'));E=json.load(open('koral_ext.json'))")
a=m.index("    # hacia Orma y la ciudad");b=m.index("    dens=[fuera[0]]")
m=m[:a]+"""    # hacia la C.A. y Mirasol: carretera (transitable); a Orma, autopista
    car=b!=list(E['ext'][2][1])
    if car:
        fuera=pts
        vias.append({'n':'Carretera '+a+(' - C.A. de Or' if b==E['ext'][0][1] else ' - Mirasol'),'w':1.4,'c':4,'p':pts})
    else:n_+=1;vias.append({'n':f'Autopista {n_}','w':1.8,'c':0,'p':fuera})
"""+m[b:]
M("for t in v['towns']:t['v']=2","for t in v['towns']:t['v']=3")
M("d['terr3']=v['terr']","d['terr4']=v['terr']")
open('merge_k.py','w').write(m)
a=open('app4.js').read()
for x,y in [("if(D.terr3)q.addPath(poly(D.terr3));","if(D.terr3)q.addPath(poly(D.terr3));if(D.terr4)q.addPath(poly(D.terr4));"),
 ("D.terr3&&inP(x,y,D.terr3)?'Seldas':null","D.terr3&&inP(x,y,D.terr3)?'Seldas':D.terr4&&inP(x,y,D.terr4)?'Koral':null"),
 ("...[1,2].flatMap(","...[1,2,3].flatMap(")]:
    assert x in a,x;a=a.replace(x,y,1)
open('app4.js','w').write(a)
# estadios segun el Catalogo (Voran y Seldas llevaban nombres genericos)
f=open('fix.py').read()
if 'CATALOGO' not in f:
    f=f.replace("json.dump(d,open('data5.json','w')","""CATALOGO={'Spardt de Mirasol':('Spardt Mirasol','stad'),'Spardt de Siriuros':('Spardt Siriuros','track'),'Spardt de Eries':('Spardt Luckran','stad'),'Spardt de Imuris':('Hlebilion Imuris','arena')}
for k_ in('areas','places'):
    for a_ in d[k_]:
        v_=CATALOGO.get(a_['n'].replace('\\u200b',''))
        if v_:
            a_['n']=v_[0]
            if k_=='areas':a_['t']=v_[1]
json.dump(d,open('data5.json','w')""")
    open('fix.py','w').write(f)
