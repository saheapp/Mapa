# nada construido bajo una via: se mueve a una manzana libre (pasos de la propia reticula); nombres en calles centrales
import json,math,re
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely.prepared import prep
from shapely import affinity
d=json.load(open('data5.json'))
def rings(s):return [[tuple(map(float,q.split())) for q in r.strip('MZ').split('L')] for r in re.findall(r'M[^Z]*Z',s)]
def evenodd(s):
    g=Polygon()
    for r in rings(s):
        if len(r)>2:g=g.symmetric_difference(Polygon(r).buffer(0))
    return g
lineas=[LineString(r['p']).buffer(r['w']/2+.3) for r in d['roads'] if len(r['p'])>1];lineas.append(LineString(d['maglev']).buffer(1.1));VT=STRtree(lineas)
agua=[Polygon(r).buffer(0) for r in rings(d['nat']['water']) if len(r)>2];AT=STRtree(agua)
bosque=[Polygon(r).buffer(0) for r in rings(d['nat']['wood']) if len(r)>2];BT=STRtree(bosque)
SEC=[(evenodd(s['d']).buffer(.3),s) for s in d['sec']];ST=STRtree([g for g,_ in SEC]);SP=[prep(g) for g,_ in SEC]
def toca(P,T,L):return any(P.intersects(L[i]) for i in T.query(P))
def pisa(P):return toca(P.buffer(-.15),VT,lineas)
items=[]   # (tipo, objeto, poligono)
for e in d['ed']:items.append(('ed',e,e[0]))
for e in d['poi']:items.append(('poi',e,e[4]))
for e in d['svc']:items.append(('svc',e,e[4]))
for a in d['areas']:
    if a['t'] not in('park','pal'):items.append(('area',a,a['p']))
polys=[Polygon(q).buffer(0) for _,_,q in items]
otros=[Polygon(a['p']).buffer(0) for a in d['areas'] if a['t'] in('park','pal')]
mal=[i for i,P in enumerate(polys) if pisa(P)]
print('construcciones bajo una via:',len(mal),'de',len(items))
ocup=[P for i,P in enumerate(polys) if i not in set(mal)]+otros;OT=STRtree(ocup);nuevos=[]
def libre(P):
    q=P.buffer(-.1)
    if pisa(P) or toca(q,AT,agua) or toca(q,BT,bosque) or toca(q,OT,ocup):return False
    return not any(q.intersects(n) for n in nuevos)
def mover(o,tipo,dx,dy):
    T=lambda pts:[[round(x+dx,2),round(y+dy,2)] for x,y in pts]
    if tipo=='ed':o[0]=T(o[0])
    elif tipo in('poi','svc'):o[4]=T(o[4]);o[2]=round(o[2]+dx,1);o[3]=round(o[3]+dy,1)
    else:
        nom=o['n']
        for k in('p','q'):
            if k in o:o[k]=T(o[k])
        if 'bl' in o:o['bl']=[T(b) for b in o['bl']]
        o['x']=round(o['x']+dx,1);o['y']=round(o['y']+dy,1)
        for p in d['places']:
            if p['n']==nom:p.update(x=o['x'],y=o['y'])
pasos=sorted(((i,j) for i in range(-25,26) for j in range(-25,26)),key=lambda t:math.hypot(t[0]*5,t[1]*8))
sin=[]
for i in sorted(mal,key=lambda i:-polys[i].area):
    tipo,o,_=items[i];P=polys[i];c=P.centroid
    ks=[k for k in ST.query(c) if SP[k].contains(c)] or [ST.nearest(c)]
    hecho=False
    for k in [ks[0]]+[m for m in ST.query(c.buffer(150)) if m!=ks[0]]:
        s=SEC[k][1];ca,sa=math.cos(s['a']),math.sin(s['a']);w,h=s['w'],s['h']
        if k==ks[0]:base=c
        else:
            r=SEC[k][0].representative_point();u,v=r.x*ca+r.y*sa,-r.x*sa+r.y*ca
            u=(math.floor(u/w)+.5)*w;v=(math.floor(v/h)+.5)*h;base=Point(u*ca-v*sa,u*sa+v*ca)
        for a,b in pasos:
            dx=base.x-c.x+a*w*ca-b*h*sa;dy=base.y-c.y+a*w*sa+b*h*ca
            if not SP[k].contains(Point(c.x+dx,c.y+dy)):continue
            Q=affinity.translate(P,dx,dy)
            if not SP[k].contains(Q) or not libre(Q):continue
            mover(o,tipo,dx,dy);nuevos.append(Q);hecho=True;break
        if hecho:break
    if not hecho:sin.append((tipo,o))
print('movidas',len(mal)-len(sin),'sin sitio',len(sin),[t for t,_ in sin][:20])
for tipo,o in sin:
    k={'ed':'ed','poi':'poi','svc':'svc','area':'areas'}[tipo];d[k]=[x for x in d[k] if x is not o]
    if tipo=='area':d['places']=[p for p in d['places'] if p['n']!=o['n']]
n0=len(d['eu'])
d['eu']=[e for e in d['eu'] if not pisa(Polygon(list(zip(e[0][::2],e[0][1::2]))).buffer(-.2))]
print('manzanas del casco quitadas',n0-len(d['eu']))
# nombres: las calles que cruzan el centro de cada ciudad y poblado
src=open('calles.py').read()
exec(src[src.index('P1=['):src.index('largo=')])
POOL=list(dict.fromkeys(P1+P2+json.load(open('antiguos.json'))+json.load(open('ciudades.json'))))
TW={t['n']:t for t in d['towns']}
usados={}
for k,v in d['gn'].items():
    z=k.split('|')[5]
    if z in TW:usados.setdefault(z,set()).add(v[6:])
n=0
for k in sorted(d['gn']):
    a,w,h,ax,i,z=k.split('|')[:6]
    if z not in TW or not re.fullmatch(r'Calle \d+',d['gn'][k]):continue
    t=TW[z];a=float(a);u=t['x']*math.cos(a)+t['y']*math.sin(a);v=-t['x']*math.sin(a)+t['y']*math.cos(a)
    if abs((v if ax=='1' else u)-int(i)*float(h if ax=='1' else w))>t['r']*.3:continue
    nom=next((x for x in POOL if x not in usados.setdefault(z,set())),None)
    if nom:usados[z].add(nom);d['gn'][k]='Calle '+nom;n+=1
print('calles con nombre nuevo',n)
CATALOGO={'Spardt de Mirasol':('Spardt Mirasol','stad'),'Spardt de Siriuros':('Spardt Siriuros','track'),'Spardt de Eries':('Spardt Luckran','stad'),'Spardt de Imuris':('Hlebilion Imuris','arena')}
for k_ in('areas','places'):
    for a_ in d[k_]:
        v_=CATALOGO.get(a_['n'].replace('\u200b',''))
        if v_:
            a_['n']=v_[0]
            if k_=='areas':a_['t']=v_[1]
json.dump(d,open('data5.json','w'),ensure_ascii=False,separators=(',',':'))
