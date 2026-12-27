s=open('voran.py').read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,a;s=s.replace(a,b) if n==0 else s.replace(a,b,n)
R("# Distrito de Voran:","# Distrito de Seldas:")
R("d0=json.load(open('data4s.json'))","d0=json.load(open('data5_ov.json'))")
R("['azul']","['amarillo']");R("georef/contornos.json","georef/contornos_s.json")
R("ya=unary_union([orma,cat]).buffer(1)","vor=Polygon(d0['terr2']).buffer(0);ya=unary_union([orma,cat,vor]).buffer(1)")
R("T0.buffer(480).intersection(orma.buffer(480))","T0.buffer(480).intersection(unary_union([orma,vor]).buffer(480))")
R("NOM=['Siriuros','Charomul','Möbrell','Eries']","NOM=['Mirasol','Plesadur','Hëluell','Imuris']")
R("print('Voran km2'","print('Seldas km2'")
R("/tmp/osm/nat.pkl","/tmp/osm/nat_s.pkl")
R("CIU={'Ciudad de Siriuros':ax(-88.25,40.11),'Mirasol':ax(-88.54,39.14)}","CIU={'Ciudad de Eries':ax(-87.90,41.12),'Ciudad de Imuris':ax(-87.95,40.42)}")
R("POB={'Siriuros':['Siriuros','Sarvodris'],'Charomul':['Vespasiani','Elsar'],'Möbrell':['Dëmruell','Etowah'],'Eries':['Eries','Harakfris']}",
  "POB={'Mirasol':['Mirasol','Memphis'],'Plesadur':['Halvy','Rapidish'],'Hëluell':['Tlorachen','Velde'],'Imuris':['Imuris','Voolinur']}")
R("UN=unary_union([terr,orma,cat])","UN=unary_union([terr,orma,cat,vor])")
a=s.index("EXT=[('Mirasol'");b=s.index("INTR=[(a,b,c,route")
s=s[:a]+"""EXT=[('Ciudad de Eries',T0_['Orma']),('Ciudad de Imuris',T0_['Ciudad de Siriuros']),('Ciudad de Imuris',T0_['Mirasol'])]
INT=[('Ciudad de Eries','Ciudad de Imuris',0)]
for rg in NOM:
    s_=CEN[SEDE[rg]]
    INT.append((SEDE[rg],min(CIU,key=lambda c:math.dist(s_,CEN[c])),4))
    INT+=[(p,SEDE[rg],4) for p in POB[rg] if p!=SEDE[rg]]
INT+=[('Plesadur','Ciudad de Eries',4),('Plesadur','Ciudad de Imuris',4),('Hëluell','Ciudad de Eries',4),('Hëluell','Ciudad de Imuris',4),('Plesadur','Hëluell',4)]
"""+s[b:]
a=s.index("from shapely.ops import nearest_points\n_q");b=s.index("EXTR=[(a,b,route")
s=s[:a]+s[b:]
R("sede('Presidencia del Distrito de Voran','Mirasol')","sede('Presidencia del Distrito de Seldas','Ciudad de Eries')")
R("col={'C.A.':0,'Orma':1,'Mirasol':2,'Ciudad de Siriuros':2}","col={'C.A.':0,'Orma':1,'Ciudad de Eries':2,'Ciudad de Imuris':2}")
R("185000/.0625","115000/.0625")
a=s.index("json.dump(d,open('data_voran.json'")
s=s[:a]+"""# los dos Mirasol (Voran y Seldas) se distinguen por dentro, sin cambiar lo que se ve
json.loads(json.dumps(d))
open('data_seldas.json','w').write(json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('Mirasol','Mirasol\\u200b'))
json.dump({'ext':[[a,b if isinstance(b,str) else list(b),[rn(v) for v in p]] for a,b,p in EXTR],'box':[bx0,by0,bx1,by1]},open('seldas_ext.json','w'))
print('Seldas listo: sec',len(d['sec']),'vias',len(d['roads']),'sitios',len(d['poi']),'institutos',len(d['ed']))
"""
s=s.replace("c.replace('Ciudad de ','')","c.replace('Ciudad de ','')")
open('seldas.py','w').write(s)
m=open('merge.py').read()
def M(a,b):
    global m
    assert a in m,a;m=m.replace(a,b,1)
M("# une Voran","# une Seldas")
M("d=json.load(open('data4s.json'));v=json.load(open('data_voran.json'));E=json.load(open('voran_ext.json'))",
  "d=json.load(open('data5_ov.json'));v=json.load(open('data_seldas.json'));E=json.load(open('seldas_ext.json'))")
a=m.index("    # con Orma y con Gormeros");b=m.index("    dens=[fuera[0]]")
m=m[:a]+"""    # hacia Orma y la ciudad de Siriuros: carretera (transitable); a Mirasol, autopista
    car=b!=list(E['ext'][2][1])
    if car:
        fuera=pts
        vias.append({'n':'Carretera '+a.replace('Ciudad de ','')+(' - Orma' if b==E['ext'][0][1] else ' - Siriuros'),'w':1.4,'c':4,'p':pts})
    else:n_+=1;vias.append({'n':f'Autopista {n_}','w':1.8,'c':0,'p':fuera})
"""+m[b:]
M("for t in v['towns']:t['v']=1","for t in v['towns']:t['v']=2")
M("d['terr2']=v['terr']","d['terr3']=v['terr']")
open('merge_s.py','w').write(m)
a=open('app4.js').read()
def A(x,y):
    global a
    if y in a:return
    assert x in a,x;a=a.replace(x,y,1)
A("if(D.terr2)q.addPath(poly(D.terr2));","if(D.terr2)q.addPath(poly(D.terr2));if(D.terr3)q.addPath(poly(D.terr3));")
A("const dv=D.terr2&&inP(x,y,D.terr2);if(!dv&&!inP(x,y,D.terr))","const dv=D.terr2&&inP(x,y,D.terr2)?'Voran':D.terr3&&inP(x,y,D.terr3)?'Seldas':null;if(!dv&&!inP(x,y,D.terr))")
A("(dv?'Distrito de Voran':'Distrito de Orma')","'Distrito de '+(dv||'Orma')")
A("...D.towns.filter(t=>t.v).map(t=>t.n).sort((a,b)=>a.localeCompare(b,'es'))]","...[1,2].flatMap(k=>D.towns.filter(t=>t.v==k).map(t=>t.n).sort((a,b)=>a.localeCompare(b,'es')))]")
open('app4.js','w').write(a)
