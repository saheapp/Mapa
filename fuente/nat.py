# parques estatales en zonas de lagunas y malecones en las orillas (lo ejecuta svc.py tras cargar data4.json)
def _pl(g):return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and not p.is_empty]
def _ln(g):return [l for l in getattr(g,'geoms',[g]) if l.geom_type=='LineString' and not l.is_empty]
def _path(g):return ''.join('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in r.coords)+'Z' for p in _pl(g) for r in [p.exterior,*p.interiors])
_wa=evenodd(d['nat']['water']).buffer(0)
_city=Polygon(d['city']).buffer(0)
_urb=unary_union([_city]+[Point(t['x'],t['y']).buffer(t['r']*1.3) for t in d['towns']])
_fix=unary_union([Polygon(a['p']).buffer(1.5) for a in d['areas'] if a['t']!='park']+[Point(x,y).buffer(r+2) for x,y,r,_ in d['plazas']])
# zona marcada por el usuario + otros racimos de lagunas
_rojo=Polygon([(616,775),(645,772),(676,769),(712,774),(743,787),(718,808),(696,829),(684,863),(667,823),(629,793)])
_sm=[p for p in _pl(_wa) if p.area<700 and _urb.intersects(p)]
_cl=unary_union([p.buffer(6) for p in _sm]).buffer(-3)
_par=[_rojo]
for c in _pl(_cl):
    n=sum(1 for p in _sm if c.intersects(p))
    if n>=7 and c.area>1500 and not c.intersects(_rojo):_par.append(c.buffer(2).simplify(2))
PARK=unary_union(_par).difference(_wa.buffer(.2)).difference(_fix)
PARK=unary_union([p for p in _pl(PARK) if p.area>15])
# ampliación: sin recovecos ni manzanas sueltas dentro del parque
from shapely.ops import polygonize
_wd=evenodd(d['nat']['wood']).buffer(0)
_may=[LineString(r['p']) for r in d['roads'] if len(r['p'])>1 and r['c']<=2]
_caras=list(polygonize(unary_union(_may+[_city.exterior])))
_big_p=_pl(PARK)
_out=[]
for p in _big_p:
    b=p.bounds;q=p.representative_point()
    if b[1]<400 and b[2]>860:g=p.convex_hull.buffer(5)          # Anegodra
    elif p.intersects(Point(684,815)):
        g=unary_union([p.buffer(14).buffer(-14)]+[f for f in _caras if f.area<9000 and f.intersection(p).area>.2*f.area]
          +[Polygon([(616,772),(650,790),(690,800),(742,786),(760,780),(715,822),(682,866),(668,862),(645,820)])]
          +[w for w in _pl(_wd) if w.contains(Point(692,748))])
    else:
        g=unary_union([p.buffer(24).buffer(-15)]+[f for f in _caras if f.area<7000 and f.intersection(p).area>.25*f.area])
        if g.area>.6*g.convex_hull.area:g=g.convex_hull
    g=unary_union([Polygon(x.exterior) for x in _pl(g)]).buffer(3).buffer(-3).simplify(1.5)
    _out.append(g.intersection(_urb))
PARK=unary_union(_out).difference(_wa).difference(_fix)
PARK=unary_union([p for p in _pl(PARK) if p.area>60])
# orillas: malecon en los lagos y rios grandes
_big=unary_union([p for p in _pl(_wa) if p.area>=150 and _urb.intersects(p)]).buffer(1.3).buffer(-1.3).simplify(.25)
BAND=_big.buffer(2.6).intersection(_urb)
MAL=BAND.difference(_wa).difference(_fix).difference(PARK)
_OFF=unary_union([PARK,BAND])
_PK=PARK.buffer(1.2).buffer(-1.2)
_PKS=unary_union([Polygon(p.exterior) for p in _pl(unary_union([PARK.buffer(2),_wa.intersection(PARK.buffer(8))]).buffer(1).buffer(-3)) if p.area>800])
_OFF=unary_union([_OFF,_PKS]);_P=prep(_OFF)
# sin calles menores en la orilla; en los parques no entra ninguna vía salvo autopistas y carreteras
def _recorta(l,c):
    # ninguna vía cortada termina dentro del agua: acaba en la orilla
    if c not in(1,2):return l
    from shapely.ops import substring
    a,b,L=0.0,l.length,l.length;w=_wa.buffer(1.4)
    if w.contains(Point(l.coords[0])):
        while a<L and w.contains(l.interpolate(a)):a+=1
    if w.contains(Point(l.coords[-1])):
        while b>a and w.contains(l.interpolate(b)):b-=1
    return substring(l,a,b) if b-a>1 else LineString()
_new=[]
for r in d['roads']:
    cut=_OFF.union(_PKS) if r['c']==3 else _PKS if r['c'] in(1,2) else None
    if len(r['p'])>1 and cut is not None and LineString(r['p']).intersects(cut):
        for l in _ln(LineString(r['p']).difference(cut)):
            l=_recorta(l,r['c'])
            if l.length>4:_new.append(dict(r,p=[[round(x,1),round(y,1)] for x,y in l.coords]))
    else:_new.append(r)
for p in _pl(_PKS):
    q=p.representative_point()
    z=next((z['n'] for z in d['zones'] if Polygon(z['p']).contains(q)),'Or')
    for l in _ln(p.exterior.intersection(_urb).difference(_wa.buffer(1.5))):
        if l.length>6:_new.append({'n':f'Circuito del Parque de {z}','w':1.1,'c':3,'p':[[round(x,1),round(y,1)] for x,y in l.simplify(.5).coords]})
_bq=_wd.buffer(-1.3);_new2=[];_nb=0
for r in _new:
    if len(r['p'])>1 and r['c']==3 and LineString(r['p']).intersection(_bq).length>3:   # avenidas y bulevares cruzan el bosque
        _nb+=1
        for l in _ln(LineString(r['p']).difference(_bq)):
            l=_recorta(l,r['c'])
            if l.length>4:_new2.append(dict(r,p=[[round(x,1),round(y,1)] for x,y in l.coords]))
    else:_new2.append(r)
_new=_new2;print('vias cortadas en bosques',_nb)
d['roads']=_new
_fr=[]
for p,w in d['fr']:
    if len(p)>1 and _P.intersects(LineString(p)):
        _fr+=[[[[round(x,2),round(y,2)] for x,y in l.coords],w] for l in _ln(LineString(p).difference(_OFF)) if l.length>2]
    else:_fr.append([p,w])
d['fr']=_fr
# paseo del malecon y muelles
_rd=unary_union([LineString(r['p']).buffer(r['w']/2+.2) for r in d['roads'] if len(r['p'])>1 and r['c']<3])
_paseo=_big.buffer(1.7).boundary.intersection(_urb.difference(unary_union([_fix,_wa.buffer(.4),_big,PARK.buffer(2),_PKS.buffer(1)])))
nm=0
for l in _ln(_paseo.difference(_rd)):
    if l.length<12:continue
    l=l.simplify(.3);m=l.interpolate(.5,normalized=True);nm+=1
    loc='Or' if _city.contains(m) else min(d['towns'],key=lambda t:math.dist((m.x,m.y),(t['x'],t['y'])))['n']
    d['roads'].append({'n':f'Malecón de {loc}','w':1.0,'c':3,'p':[[round(x,1),round(y,1)] for x,y in l.coords]})
d['muelles']=[];_bd=_big.boundary;muelles=0;t=12.0
for l in _ln(_bd):
    t=12.0
    while t<l.length:
        a=l.interpolate(t);b=l.interpolate(t+1);dx,dy=b.x-a.x,b.y-a.y;h=math.hypot(dx,dy) or 1;t+=45
        if not _urb.contains(a) or PARK.buffer(3).contains(a):continue
        for s in (1,-1):
            e=(a.x-dy/h*3*s,a.y+dx/h*3*s)
            if _big.contains(Point(e)) and _big.contains(Point((a.x+e[0])/2,(a.y+e[1])/2)):
                d['muelles'].append([[round(a.x,1),round(a.y,1)],[round(e[0],1),round(e[1],1)]]);muelles+=1;break
# manzanas: nada se construye en parque ni orilla
for s in d['sec']:
    g=evenodd(s['d']).difference(_OFF);s['d']=_path(g)
d['sec']=[s for s in d['sec'] if s['d']]
d['nat']['lago']=_path(_big.intersection(_urb.buffer(5)));d['nat']['park']=_path(_PKS.difference(_wa));d['nat']['mal']=_path(MAL)
d['nat']['block']=''.join('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in p.exterior.coords)+'Z' for p in _pl(_OFF))
if d['eu'] if 'eu' in d else False:pass
_zp={}
for p in _pl(_PKS):
    if p.area<900:continue
    q=p.representative_point()
    z=next((z['n'] for z in d['zones'] if Polygon(z['p']).contains(q)),None) if _city.contains(q) else min(d['towns'],key=lambda t:math.dist((q.x,q.y),(t['x'],t['y'])))['n']
    _zp.setdefault(z,[]).append(q)
for z,l in _zp.items():
    ns=len(l)>1 and max(q.y for q in l)-min(q.y for q in l)>=max(q.x for q in l)-min(q.x for q in l)
    l.sort(key=lambda q:q.y if ns else q.x)
    suf=[''] if len(l)==1 else (['Norte','Sur'] if ns else ['Oeste','Este']) if len(l)==2 else (['Norte','Centro','Sur'] if ns else ['Oeste','Centro','Este'])
    for q,x in zip(l,suf):d['places'].append({'n':f'Parque Estatal de las Lagunas de {z} {x}'.strip(),'x':round(q.x,1),'y':round(q.y,1),'k':22})
print('parques',[round(p.area) for p in _pl(PARK)],'malecones',nm,'muelles',muelles)

# arroyos entubados en la trama; a cielo abierto en parques y bosques
_verde=unary_union([_PKS,_wd.buffer(2)]);_tapa=_urb.difference(_verde)
_st=unary_union([LineString([tuple(map(float,q.split())) for q in r.strip('M').split('L')]) for r in re.findall(r'M[^M]+',d['nat']['stream']) if 'L' in r])
d['nat']['stream']=''.join('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in l.coords) for l in _ln(_st.difference(_tapa)))
# lo que cae en parque u orilla se elimina (no se repone) y se renumera
def _fuera(q):return _P.intersects(Polygon(q))
_n0=(len(d['svc']),len(d['ed']),len(d['poi']))
d['svc']=[x for x in d['svc'] if not _fuera(x[4])]
d['ed']=[x for x in d['ed'] if not _fuera(x[0])]
d['poi']=[x for x in d['poi'] if not _fuera(x[4])]
def _renum(items,k):
    g={}
    for x in items:
        m=re.match(r'^(.*?)((?:, n\.º)? )(\d+)$',x[k])
        if m:g.setdefault(m[1],[]).append((int(m[3]),m[2],x))
    for stem,l in g.items():
        for i,(_,sep,x) in enumerate(sorted(l,key=lambda t:t[0]),1):x[k]=f'{stem}{sep}{i}'
_renum(d['svc'],1);_renum(d['poi'],1);_renum([y for x in d['ed'] for y in x[1]],1)
print('eliminados svc,ed,poi',[a-len(b) for a,b in zip(_n0,(d['svc'],d['ed'],d['poi']))])

exec(open('rutas.py').read())
exec(open('farm.py').read())
