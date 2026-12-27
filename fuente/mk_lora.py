s=open('nostra.py').read()
def R(a,b):
    global s
    assert a in s,a;s=s.replace(a,b,1)
def linea(ini,nuevo):
    global s
    a=s.index(ini);b=s.index("\n",a);s=s[:a]+nuevo+s[b:]
R("json.load(open('data5_ti.json'))","json.load(open('data5_de.json'))")
linea("C_=json.load(","C_=json.load(open('georef/contornos_l.json'))['lora']")
R("('terr2','terr3','terr4','terr5')","('terr2','terr3','terr4','terr5','terr6','terr7')")
linea("NOM=[","NOM=['Peltram','Demtibwaki','Trukan']")
R("print('Nostra km2'","print('Lora km2'")
R("/tmp/osm/nat_n.pkl","/tmp/osm/nat_l.pkl")
a=s.index("CZ,CG='Ciudad de Ziltros'");b=s.index("\n",a)
s=s[:a]+"CZ,CG='Nalbiros','Vortelas';CIU={CZ:(REG['Peltram'].centroid.x,REG['Peltram'].centroid.y),CG:(REG['Trukan'].centroid.x,REG['Trukan'].centroid.y)}"+s[b:]
linea("POB={","POB={'Peltram':['Peltram\\u200b','Trupelt'],'Demtibwaki':['Demtibwaki','Bwakidem'],'Trukan':['Trukan\\u200b','Dosttrukan']}")
a=s.index("EXT=[(");b=s.index("INTR=[(a,b,c,route")
s=s[:a]+"""EXT=[(CZ,T0_['Tlomebris']),(CG,T0_['Belmar']),(CZ,T0_['Orma']),(CZ,T0_['Ciudad de Ziltros'])]
INT=[(CZ,CG,0)]
for rg in NOM:
    s_=CEN[SEDE[rg]]
    INT.append((SEDE[rg],min(CIU,key=lambda c:math.dist(s_,CEN[c])),4))
    INT+=[(p,SEDE[rg],4) for p in POB[rg] if p!=SEDE[rg]]
INT+=[('Demtibwaki',CZ,4),('Demtibwaki',CG,4),(SEDE['Peltram'],'Demtibwaki',4),(SEDE['Trukan'],'Demtibwaki',4),('Trupelt',CZ,4),('Dosttrukan',CG,4)]
"""+s[b:]
# mas empresas: varios parques empresariales e industriales
linea("        if n==CZ:recinto(","""        if n==CZ:recinto('Spardt AuSis','track',28,20,(c[0]+rr*.5,c[1]-rr*.3))
        for m_,(dx_,dy_) in enumerate([(.75,-.6),(-.7,.6)],2):recinto(f'Parque empresarial de {lug}, n.º {m_}','corp',30,22,(c[0]+rr*dx_,c[1]+rr*dy_),False)
        recinto(f'Parque industrial de {lug}, n.º 2','ind',34,24,(c[0]-rr*.8,c[1]+rr*.1),False)""")
R("    else:recinto('Parque de '+n,","    elif n.rstrip('\\u200b') in NOM:recinto('Parque empresarial de '+n,'corp',16,12,(c[0]+rr*.4,c[1]-rr*.2),False);recinto('Parque de '+n,'park',14,11,(c[0]-rr*.2,c[1]+rr*.3),False)\n    else:recinto('Parque de '+n,")
R("sede('Presidencia del Distrito de Nostra',CZ)","sede('Presidencia del Distrito de Lora',CZ)")
# institutos: minimo legal (art. 13) tambien en las ciudades
R("""exec(def_("NUM={'C.A.'",'region={}'))""","""exec(def_("NUM={'C.A.'",'region={}'))
NUM['principal']=NUM['reg']=NUM['pob']""")
R('''col={'C.A.':0,'Orma':1,'Ciudad de Ziltros':2,'Glemvud':2}")''','''col={'C.A.':0,'Orma':1,'Nalbiros':2,'Vortelas':2}").replace("(140,50,8,0,0)","(140,50,110,25,8)").replace("(60,30,6,2,1)","(60,30,14,4,1)")''')
R("exec(poi_)","""exec(poi_)
# sede central del BON (familia Gozul d'Abaria): un edificio de oficinas del centro de Nalbiros
of_=[x for x in d['poi'] if x[0]=='Edificio de oficinas']
b_=min(of_,key=lambda x:math.dist((x[2],x[3]),CEN[CZ]));b_[0]='Banco';b_[1]='Bank Or Natsion (BON), sede central'""")
s=s.replace("data_nostra.json","data_lora.json").replace("nostra_ext.json","lora_ext.json").replace("Nostra listo","Lora listo")
s=s.replace("libre(p,60),80000,None)","libre(p,60),120000,None)")
open("lora.py","w").write(s)
m=open('merge_n.py').read()
def M(a,b):
    global m
    assert a in m,a;m=m.replace(a,b,1)
M("# une Nostra","# une Lora")
M("d=json.load(open('data5_ti.json'));v=json.load(open('data_nostra.json'));E=json.load(open('nostra_ext.json'))",
  "d=json.load(open('data5_de.json'));v=json.load(open('data_lora.json'));E=json.load(open('lora_ext.json'))")
a=m.index("        dest={str(");b=m.index("\n",a)
m=m[:a]+"        dest={str(E['ext'][0][1]):'Tlomebris',str(E['ext'][1][1]):'Belmar',str(E['ext'][3][1]):'Ziltros'}[str(b)]"+m[b:]
M("for t in v['towns']:t['v']=5","for t in v['towns']:t['v']=7")
M("d['terr6']=v['terr']","d['terr8']=v['terr']")
open('merge_l.py','w').write(m)
a=open('app4.js').read()
for x,y in [("if(D.terr7)q.addPath(poly(D.terr7));","if(D.terr7)q.addPath(poly(D.terr7));if(D.terr8)q.addPath(poly(D.terr8));"),
 ("D.terr7&&inP(x,y,D.terr7)?'Dervin':null","D.terr7&&inP(x,y,D.terr7)?'Dervin':D.terr8&&inP(x,y,D.terr8)?'Lora':null"),
 ("...[1,2,3,4,5,6].flatMap(","...[1,2,3,4,5,6,7].flatMap(")]:
    assert x in a,x;a=a.replace(x,y,1)
open('app4.js','w').write(a)
z=open('lazy.py').read();x="('dervin','terr7'))}";assert x in z
open('lazy.py','w').write(z.replace(x,"('dervin','terr7'),('lora','terr8'))}"))
