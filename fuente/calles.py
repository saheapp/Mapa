# nombres de calles (lo ejecuta svc.py): residenciales con numero por zona; el resto, con nombre
from shapely.geometry import LineString,Point,Polygon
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
'29 de febrero de 2044','27 de febrero de 2041','9 de abril de 2043','2 de julio de 2044','19 de septiembre de 2160','4 de Julio','8 de Agosto','11 de Noviembre',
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
print('calles numeradas',len(resid),num,'con nombre',len(otras)+len(carr))
