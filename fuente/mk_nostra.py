s=open('tivand.py').read()
def R(a,b):
    global s
    assert a in s,a;s=s.replace(a,b,1)
def linea(ini,nuevo):
    global s
    a=s.index(ini);b=s.index("\n",a);s=s[:a]+nuevo+s[b:]
R("json.load(open('data5_ko.json'))","json.load(open('data5_ti.json'))")
linea("C_=json.load(","C_=json.load(open('georef/contornos_n.json'))['nostra']")
R("('terr2','terr3','terr4')","('terr2','terr3','terr4','terr5')")
linea("NOM=[","NOM=['Rosvilt','Rijgmont','Ziltros']")
R("print('Tivand km2'","print('Nostra km2'")
R("/tmp/osm/nat_t.pkl","/tmp/osm/nat_n.pkl")
linea("x0_,y0_,x1_,y1_=terr.bounds;CIU=","CZ,CG='Ciudad de Ziltros','Glemvud';CIU={CZ:(REG['Ziltros'].centroid.x,REG['Ziltros'].centroid.y),CG:(REG['Rosvilt'].centroid.x,REG['Rosvilt'].centroid.y)}")
linea("POB={","POB={'Rosvilt':['Rosvilt\\u200b','Asnisirt'],'Rijgmont':['Rijgmont','Corsel'],'Ziltros':['Ziltros','Fosikzilt']}")
a=s.index("    if rg in ps:");b=s.index("    else:\n        cs=semillas(REG[rg],3",a)
s=s[:a]+"""    base=[p for p in ps if p.rstrip('\\u200b')==rg]
    if base:
        cs=semillas(REG[rg],2,lej);c_=REG[rg].centroid;cs.sort(key=lambda c:math.dist(c,(c_.x,c_.y)))
        SEDE[rg]=base[0]
        specs.append((base[0],'pob',libre(cs[0],40),36000,rg));specs.append(([p for p in ps if p!=base[0]][0],'pob',libre(cs[1],40),22000,rg))
"""+s[b:]
a=s.index("EXT=[(");b=s.index("INTR=[(a,b,c,route")
s=s[:a]+"""EXT=[(CG,T0_['Gormeros']),(CZ,T0_['Gormeros']),(CZ,T0_['Orma']),(CG,T0_['Kravi'])]
INT=[(CZ,CG,0)]
for rg in NOM:
    s_=CEN[SEDE[rg]]
    INT.append((SEDE[rg],min(CIU,key=lambda c:math.dist(s_,CEN[c])),4))
    INT+=[(p,SEDE[rg],4) for p in POB[rg] if p!=SEDE[rg]]
INT+=[('Rijgmont',CZ,4),('Rijgmont',CG,4),(SEDE['Rosvilt'],'Rijgmont',4),(SEDE['Ziltros'],'Rijgmont',4),('Asnisirt',CG,4),('Fosikzilt',CZ,4)]
"""+s[b:]
linea("        if n=='Havrenzo':recinto(","        if n==CZ:recinto('Spardt Cuuv','track',28,20,(c[0]+rr*.5,c[1]-rr*.3))")
R("sede('Presidencia del Distrito de Tivand','Havrenzo')","sede('Presidencia del Distrito de Nostra',CZ)")
R("'Havrenzo':2,'Rosvilt':2}","CZ:2,CG:2}")
R('''col={'C.A.':0,'Orma':1,CZ:2,CG:2}")''','''col={'C.A.':0,'Orma':1,'Ciudad de Ziltros':2,'Glemvud':2}")''')
R("if rg!=g_ else 'el Poblado de '+g_","if rg!=g_.rstrip('\\u200b') else 'el Poblado de '+g_.rstrip('\\u200b')")
R("if g_ in ps","if g_ in ps") if False else None
s=s.replace("data_tivand.json","data_nostra.json").replace("tivand_ext.json","nostra_ext.json").replace("Tivand listo","Nostra listo")
open('nostra.py','w').write(s)
m=open('merge_t.py').read()
def M(a,b):
    global m
    assert a in m,a;m=m.replace(a,b,1)
M("# une Tivand","# une Nostra")
M("d=json.load(open('data5_ko.json'));v=json.load(open('data_tivand.json'));E=json.load(open('tivand_ext.json'))",
  "d=json.load(open('data5_ti.json'));v=json.load(open('data_nostra.json'));E=json.load(open('nostra_ext.json'))")
a=m.index("        dest={str(");b=m.index("\n",a)
m=m[:a]+"        dest={str(E['ext'][0][1]):'Gormeros',str(E['ext'][1][1]):'Gormeros',str(E['ext'][3][1]):'Kravi'}[str(b)]"+m[b:]
M("for t in v['towns']:t['v']=4","for t in v['towns']:t['v']=5")
M("d['terr5']=v['terr']","d['terr6']=v['terr']")
open('merge_n.py','w').write(m)
a=open('app4.js').read()
for x,y in [("if(D.terr5)q.addPath(poly(D.terr5));","if(D.terr5)q.addPath(poly(D.terr5));if(D.terr6)q.addPath(poly(D.terr6));"),
 ("D.terr5&&inP(x,y,D.terr5)?'Tivand':null","D.terr5&&inP(x,y,D.terr5)?'Tivand':D.terr6&&inP(x,y,D.terr6)?'Nostra':null"),
 ("...[1,2,3,4].flatMap(","...[1,2,3,4,5].flatMap(")]:
    assert x in a,x;a=a.replace(x,y,1)
open('app4.js','w').write(a)
z=open('lazy.py').read();x="('tivand','terr5'))}";assert x in z
open('lazy.py','w').write(z.replace(x,"('tivand','terr5'),('nostra','terr6'))}"))
