# genera mir_gen.py y mir_merge.py (Miravia, un distrito por llamada) a partir de los de Pitas
s=open('pitas_gen.py').read()
def R(a,b,n=1):
    global s
    assert a in s,a;s=s.replace(a,b,n)
def T(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
R("IDX=int(sys.argv[1]);d0=json.load(open(f'data5_p{IDX}.json'))","IDX=int(sys.argv[1]);d0=json.load(open(f'data5_m{IDX}.json'))")
T("#          distrito, ciudades","DN,CIUS,POB0,CREG,EST=DIST[IDX]","exec(open('miravia/datos.py').read())\n")
T("AP=lambda pts:","# ---------- naturaleza ----------","""AP=lambda pts:Polygon([ax(lo,la) for la,lo in pts]).buffer(0)
CT=json.load(open('miravia/contornos.json'))
previos=[Polygon(d0[k_]).buffer(0) for k_ in ['ca','terr']+[f'terr{i}' for i in range(2,15+IDX)]]
terr=big_(AP(CT['D'][DN]).difference(unary_union(previos).buffer(1))).simplify(6)
NOM=list(POB0)
REG={n:big_(AP(CT['R'][DN][n]).intersection(terr)) for n in NOM}
from shapely.ops import voronoi_diagram
from shapely.geometry import MultiPoint
print(DN,'km2',round(terr.area/1600),{n:round(p.area/1600) for n,p in REG.items()})
""")
R("/tmp/osm/nat_pi.pkl","/tmp/osm/nat_mi.pkl")
# ciudades en su sitio; la region de cada una se deduce
T("CIU={}\nfor rg in NOM:","CZ=NOMBRE[CIUS[0]]","""CIU={}
for c in CIUS:
    lo_,la_=SITIO[c];p_=Point(ax(lo_,la_))
    if not terr.buffer(-90).contains(p_):p_=nearest_points(terr.buffer(-90),p_)[0]
    CIU[NOMBRE[c]]=(p_.x,p_.y)
CREG={c:min(NOM,key=lambda r:REG[r].distance(Point(CIU[NOMBRE[c]]))) for c in CIUS}
""")
R("NOMBRE={n:unico(n) for n in CIUS}","from shapely.ops import nearest_points\nNOMBRE={n:unico(n) for n in CIUS}")
R("specs=[(n,'city',libre(p,60),80000,None) for n,p in CIU.items()]","specs=[(n,'city',libre(p,60),AREA.get(n.rstrip('\\u200b'),80000),None) for n,p in CIU.items()]")
R("len(reg)","len(reg)") if "len(reg)" in s else None
# relieve: de 96 a 87 O (sin datos al oeste de 92: se prolonga el borde, sin sombreado)
R("DEM=np.zeros((7201,4501),np.int16)","DEM=np.zeros((7201,8101),np.int16)")
R("range(92,87,-1)","range(92,87,-1)")
R("DEM[r*900:r*900+901,c*900:c*900+901]=a[::4,::4]","DEM[r*900:r*900+901,(c+4)*900:(c+4)*900+901]=a[::4,::4]\nDEM[:,:3600]=DEM[:,3600:3601]")
R("((lo+92)*900)","((lo+96)*900)")
R("SEDE={}","SEDE={}",1)
# actividad economica de cada ciudad
R("        recinto('Parque de '+lug,'park',26,22,(c[0]-rr*.25,c[1]+rr*.2),False)\n",
"""        recinto('Parque de '+lug,'park',26,22,(c[0]-rr*.25,c[1]+rr*.2),False)
        for i_,(nom_,tp_,w_2,h_2,puerto_) in enumerate(ACT.get(lug.rstrip('\\u200b'),[])):
            a_=2.1*i_+.6;pos_=(c[0]+rr*.6*math.cos(a_),c[1]+rr*.6*math.sin(a_))
            if puerto_ and not watU.is_empty:
                q_=nearest_points(watU,Point(c))[0]
                if math.dist((q_.x,q_.y),c)<rr*2.5:pos_=(q_.x,q_.y)
            recinto(nom_,tp_,w_2,h_2,pos_)
""")
R("if DN=='Salvora':\n    for n_ in ['Secretaría Estatal de Pitas','Congreso Estatal de Pitas','ONP Estatal de Pitas','ONS Estatal de Pitas']:sede(n_,CZ)",
  "if DN=='Kalar':\n    for n_ in ['Secretaría Estatal de Miravia','Congreso Estatal de Miravia','ONP Estatal de Miravia','ONS Estatal de Miravia']:sede(n_,CZ)")
R("    assert len(pool)>=nb,(g_,len(pool),nb)\n","""    if len(pool)<nb:   # region pequena: usa manzanas vecinas
        x_=[i for i in range(len(cells)) if i not in taken and i not in pool]
        x_.sort(key=lambda i:math.dist(cells[i][0],(t['x'],t['y'])));pool=sorted(pool+x_[:nb-len(pool)],key=morton);print('manzanas vecinas',g_)
    assert len(pool)>=nb,(g_,len(pool),nb)
""")
R("tubo=unary_union(TOWNS)\n","tubo=unary_union(TOWNS)\n_fuera=prep(tubo.difference(_wd));_dif=tubo.difference(_wd)\n")
R("pl(l.difference(tubo.difference(_wd)),'LineString')","pl(l.difference(_dif) if _fuera.intersects(l) else l,'LineString')")
R("data_pitas.json","data_mir.json");R("pitas_ext.json","mir_ext.json");R("Pitas listo","Miravia listo")
open('mir_gen.py','w').write(s)

m=open('merge_p.py').read()
def M(a,b):
    global m
    assert a in m,a;m=m.replace(a,b,1)
M("d=json.load(open(f'data5_p{IDX}.json'));v=json.load(open('data_pitas.json'));E=json.load(open('pitas_ext.json'))",
  "d=json.load(open(f'data5_m{IDX}.json'));v=json.load(open('data_mir.json'));E=json.load(open('mir_ext.json'))")
M("for t in v['towns']:t['v']=8+IDX","for t in v['towns']:t['v']=14+IDX")
M("d[f'terr{9+IDX}']=v['terr']","d[f'terr{15+IDX}']=v['terr']")
M("if s_>160:break","if s_>55:break")
M("DEM=np.zeros((7201,4501),np.int16)","DEM=np.zeros((7201,8101),np.int16)")
M("DEM[r*900:r*900+901,q*900:q*900+901]=z[::4,::4]","DEM[r*900:r*900+901,(q+4)*900:(q+4)*900+901]=z[::4,::4]\nDEM[:,:3600]=DEM[:,3600:3601]")
M("((lo+92)*900)","((lo+96)*900)")
M("img=(np.clip(","sh[lo<-92]=.707\nimg=(np.clip(")
M("json.dump(d,open(f'data5_p{IDX+1}.json','w')","json.dump(d,open(f'data5_m{IDX+1}.json','w')")
open('mir_merge.py','w').write(m)
