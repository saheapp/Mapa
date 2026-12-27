s=open('nostra.py').read()
def R(a,b):
    global s
    assert a in s,a;s=s.replace(a,b,1)
def linea(ini,nuevo):
    global s
    a=s.index(ini);b=s.index("\n",a);s=s[:a]+nuevo+s[b:]
R("json.load(open('data5_ti.json'))","json.load(open('data5_no.json'))")
linea("C_=json.load(","C_=json.load(open('georef/contornos_d.json'))['dervin']")
R("('terr2','terr3','terr4','terr5')","('terr2','terr3','terr4','terr5','terr6')")
# el lago Michigan queda fuera del territorio y se dibuja como agua
R("T0=big_(AP(C_['terr']))","""LAGO=unary_union([Polygon([ax(*c) for c in (pg[0])]) for f in json.load(open('/home/claude/dl/ne/lakes.geojson'))['features'] if f['properties'].get('name')=='Lake Michigan' for pg in (f['geometry']['coordinates'] if f['geometry']['type']=='MultiPolygon' else [f['geometry']['coordinates']])]).buffer(0)
IL=IL.difference(LAGO);T0=big_(AP(C_['terr']).difference(LAGO))""")
linea("NOM=[","NOM=['Gëlmell','Lora','Hulchepar']")
R("print('Nostra km2'","print('Dervin km2'")
R("/tmp/osm/nat_n.pkl","/tmp/osm/nat_d.pkl")
R("water=polys('water',300);","water=polys('water',300)+[q.simplify(4) for q in pl(LAGO.intersection(BOX))];")
linea("CZ,CG='Ciudad de Ziltros','Glemvud';CIU=","CZ,CG='Trukan','Peltram';CIU={CZ:libre((REG['Gëlmell'].centroid.x,REG['Gëlmell'].centroid.y),120),CG:libre((REG['Lora'].centroid.x,REG['Lora'].centroid.y),120)}") if False else None
a=s.index("CZ,CG='Ciudad de Ziltros'");b=s.index("\n",a)
s=s[:a]+"CZ,CG='Trukan','Peltram';CIU={CZ:(REG['Gëlmell'].centroid.x,REG['Gëlmell'].centroid.y),CG:(REG['Lora'].centroid.x,REG['Lora'].centroid.y)}"+s[b:]
linea("POB={","POB={'Gëlmell':['Hälbruell','Plestiem'],'Lora':['Lora','Lubomlor'],'Hulchepar':['Vrenatsol','Meerkán']}")
a=s.index("EXT=[(");b=s.index("INTR=[(a,b,c,route")
s=s[:a]+"""EXT=[(CZ,T0_['Glemvud']),(CG,T0_['Rapidish']),(CG,T0_['Ciudad de Eries']),(CZ,T0_['Memphis'])]
INT=[(CZ,CG,0)]
for rg in NOM:
    s_=CEN[SEDE[rg]]
    INT.append((SEDE[rg],min(CIU,key=lambda c:math.dist(s_,CEN[c])),4))
    INT+=[(p,SEDE[rg],4) for p in POB[rg] if p!=SEDE[rg]]
INT+=[('Hulchepar','Lora',4),('Hulchepar',CG,4),('Vrenatsol','Lora',4),('Gëlmell',CZ,4),('Plestiem',CZ,4)]
"""+s[b:]
linea("        if n==CZ:recinto(","        if n==CZ:recinto('Spardt Kart','arena',22,18,(c[0]+rr*.5,c[1]-rr*.3))")
R("sede('Presidencia del Distrito de Nostra',CZ)","sede('Presidencia del Distrito de Dervin',CZ)")
R('''col={'C.A.':0,'Orma':1,'Ciudad de Ziltros':2,'Glemvud':2}")''','''col={'C.A.':0,'Orma':1,'Trukan':2,'Peltram':2}")''')
s=s.replace("data_nostra.json","data_dervin.json").replace("nostra_ext.json","dervin_ext.json").replace("Nostra listo","Dervin listo")
open('dervin.py','w').write(s)
m=open('merge_n.py').read()
def M(a,b):
    global m
    assert a in m,a;m=m.replace(a,b,1)
M("# une Nostra","# une Dervin")
M("d=json.load(open('data5_ti.json'));v=json.load(open('data_nostra.json'));E=json.load(open('nostra_ext.json'))",
  "d=json.load(open('data5_no.json'));v=json.load(open('data_dervin.json'));E=json.load(open('dervin_ext.json'))")
a=m.index("        dest={str(");b=m.index("\n",a)
m=m[:a]+"        dest={str(E['ext'][0][1]):'Glemvud',str(E['ext'][1][1]):'Rapidish',str(E['ext'][3][1]):'Memphis'}[str(b)]"+m[b:]
M("for t in v['towns']:t['v']=5","for t in v['towns']:t['v']=6")
M("d['terr6']=v['terr']","d['terr7']=v['terr']")
open('merge_d.py','w').write(m)
a=open('app4.js').read()
for x,y in [("if(D.terr6)q.addPath(poly(D.terr6));","if(D.terr6)q.addPath(poly(D.terr6));if(D.terr7)q.addPath(poly(D.terr7));"),
 ("D.terr6&&inP(x,y,D.terr6)?'Nostra':null","D.terr6&&inP(x,y,D.terr6)?'Nostra':D.terr7&&inP(x,y,D.terr7)?'Dervin':null"),
 ("...[1,2,3,4,5].flatMap(","...[1,2,3,4,5,6].flatMap(")]:
    assert x in a,x;a=a.replace(x,y,1)
open('app4.js','w').write(a)
z=open('lazy.py').read();x="('nostra','terr6'))}";assert x in z
open('lazy.py','w').write(z.replace(x,"('nostra','terr6'),('dervin','terr7'))}"))
