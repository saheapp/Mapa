# nombres de calles (lo ejecuta svc.py): residenciales con numero por zona; el resto, con nombre
from shapely.geometry import LineString,Point,Polygon
import json
RES=('sub','hyb','pris','garden','am')
SG=[(s['k'],evenodd(s['d']).buffer(2)) for s in d['sec']]
ZP=[(z['n'],Polygon(z['p']).buffer(0)) for z in d['zones']]
def zona(p):
    if city.contains(p):return next((n for n,g in ZP if g.contains(p)),'C.A.')
    return min(d['towns'],key=lambda t:math.dist((p.x,p.y),(t['x'],t['y'])))['n']
P1=['Rashov','Plitzen','Berthold','Drina','Carlo Quintana','Anselm Bürkner','Arvid Sten','Karel Voss','Lyve Miyu Kruger',
'Otto Gozul','Sigfrid Bürkner','Yoris des Meer','Gerlinde Woltemade','Cordelia Bosa Doma','Gunnar Guderian','Elfriede Mussert','Leonor Salvatierra',
'Dacian Orlov','Arkady Markov','Torben Toren','Vaino Uur','Sorina Fulga','Lorenz Willmerck','Meinrad Blaues','Sigrid Sat','Aurelien Overt','Helga Holl',
'Oliver Lunio','Hilde Tonningern','Ottoline Marcellis','Idris Hadri',
'29 de febrero','27 de febrero','9 de abril','2 de julio','19 de septiembre','4 de julio','8 de agosto','11 de noviembre',
'Brifeca','Wiskonda','Vormirel']
P2=['Or','Belovik','Catela','Luzien','Magnolia','Markot','Merkat','Miravia','Ortak','Pitas','Raqqa','Sensivo','Soko','Stalgor','Torfeld','Tratis',
'Valdovia','Valkor','Valleska','Vorenia','Vostok','Xopa',
'Ulmætrun','Wolmerst','Nolvareth','Rondavel','Bælgoruh','Tamliu','Silmorán','Orvelán','Calbiren','Ostrelva','Mirvaltan','Bournelac','Tarkavén',
'Ismaren','Felimor','Idurel','Gild','Hobrenil','Zalpudi','México','Canadá','Alemania','Japón','Francia','Noruega','Islandia']
largo=lambda r:LineString(r['p']).length
def entero(r):return LineString(r['p']).interpolate(.5,normalized=True)
resid,otras,carr=[],[],[]
for r in d['roads']:
    if len(r['p'])<2 or r['c']<3 or not (r['n'].startswith('Calle ') or r['n'].startswith('Carretera')):continue
    if r['c']==4:carr.append(r);continue
    m=entero(r);k=next((k for k,g in SG if g.contains(m)),None)
    (resid if k in RES else otras).append(r)
num={}
for r in sorted(resid,key=lambda r:(zona(entero(r)),round(entero(r).y/40),entero(r).x)):
    z=zona(entero(r));num[z]=num.get(z,0)+1;r['n']=f'Calle {num[z]} · {z}'
otras.sort(key=lambda r:-largo(r));carr.sort(key=lambda r:-largo(r))
libres=P1+P2
assert len(otras)+len(carr)<=len(libres)
n1=min(len(P1),len(otras))
ca=P2[:]; R1=random.Random(11)
for r,n in zip(otras[:n1],P1):r['n']='Calle '+n
for r,n in zip(carr,[x for x in P2 if x in('Ulmætrun','Wolmerst','Nolvareth','México','Canadá','Or','Xopa','Vostok','Torfeld','Luzien','Magnolia','Soko','Belovik','Catela')]):r['n']='Carretera '+n;ca.remove(n)
for r,n in zip(otras[n1:],ca):r['n']='Calle '+n
d['num']=num

# calles de la cuadricula: numero en las residenciales, nombre en las demas
PAIS='''Afganistán Albania Andorra Angola Argelia Argentina Armenia Austria Azerbaiyán Bahamas Bangladés Barbados Baréin Bélgica Belice Benín Bielorrusia Birmania Bolivia Botsuana Brasil Brunéi Bulgaria Burundi Bután Camboya Camerún Catar Chad Chile China Chipre Colombia Comoras Croacia Cuba Dinamarca Dominica Ecuador Egipto Eritrea Eslovaquia Eslovenia España Estonia Etiopía Filipinas Finlandia Fiyi Gabón Gambia Georgia Ghana Granada Grecia Guatemala Guinea Guyana Haití Honduras Hungría India Indonesia Irak Irán Irlanda Israel Italia Jamaica Jordania Kazajistán Kenia Kirguistán Kiribati Kuwait Laos Lesoto Letonia Líbano Liberia Libia Liechtenstein Lituania Luxemburgo Madagascar Malasia Malaui Maldivas Malí Malta Marruecos Mauricio Mauritania Moldavia Mónaco Mongolia Montenegro Mozambique Namibia Nauru Nepal Nicaragua Níger Nigeria Omán Pakistán Palaos Panamá Paraguay Perú Polonia Portugal Ruanda Rumania Rusia Samoa Senegal Serbia Seychelles Singapur Siria Somalia Sudáfrica Sudán Suecia Suiza Surinam Tailandia Tanzania Tayikistán Togo Tonga Túnez Turkmenistán Turquía Tuvalu Ucrania Uganda Uruguay Uzbekistán Vanuatu Venezuela Vietnam Yemen Yibuti Zambia Zimbabue'''.split()
exec(open('paises.py').read())
PAIS=[p for p in PAIS if en_nomenclator(p)]
usados={r['n'][6:] for r in otras}
POOL=[]
for n in P1+P2+json.load(open('antiguos.json'))+PAIS+json.load(open('ciudades.json')):
    if n not in usados and n not in POOL:POOL.append(n)
from shapely.prepared import prep
PC=prep(Polygon(d['city']).buffer(0));PZ=[(n,prep(g)) for n,g in ZP]
def zona2(x,y):
    p=Point(x,y)
    if PC.contains(p):return next((n for n,g in PZ if g.contains(p)),'C.A.')
    return min(d['towns'],key=lambda t:math.dist((x,y),(t['x'],t['y'])))['n']
gn={};usa={};cnt=dict(num);visto={}
for si,s in enumerate(d['sec']):
    g=prep(evenodd(s['d']));c_,q=math.cos(s['a']),math.sin(s['a']);a,b,e,f=s['b'];P=[(a,b),(e,b),(e,f),(a,f)];res=s['k'] in RES
    for ax in (0,1):
        rot=[-x*q+y*c_ if ax else x*c_+y*q for x,y in P];oth=[x*c_+y*q if ax else -x*q+y*c_ for x,y in P];D_=s['h'] if ax else s['w']
        for i in range(math.ceil(min(rot)/D_),math.floor(max(rot)/D_)+1):
            t=min(oth)
            while t<max(oth):
                u,v=(t,i*D_) if ax else (i*D_,t);x,y=u*c_-v*q,u*q+v*c_;t+=4
                if not g.contains(Point(x,y)):continue
                z=zona2(x,y);key=f"{s['a']}|{s['w']}|{s['h']}|{ax}|{i}|{z}"
                k2=key+('|r' if res else '')
                if k2 in gn:continue
                if res:cnt[z]=cnt.get(z,0)+1;gn[k2]=f'Calle {cnt[z]}'
                else:
                    loc='C.A.' if PC.contains(Point(x,y)) else z
                    usa[loc]=usa.get(loc,0)+1;assert usa[loc]<=len(POOL);gn[k2]='Calle '+POOL[usa[loc]-1]
for r in d['roads']:
    for pre in ('Calle ','Carretera '):
        if r['n'].startswith(pre) and r['n'][len(pre):] in OF:r['n']=pre+OF[r['n'][len(pre):]]
gn={k:(v if k.endswith('|r') else 'Calle '+OF.get(v[6:],v[6:])) for k,v in gn.items()}
d['gn']=gn
print('cuadricula',len(gn),usa,len(POOL))
print('calles numeradas',len(resid),num,'con nombre',len(otras)+len(carr))
