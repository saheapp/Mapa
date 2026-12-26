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
# orillas: malecon en los lagos y rios grandes
_big=unary_union([p for p in _pl(_wa) if p.area>=150 and _urb.intersects(p)]).buffer(1.3).buffer(-1.3).simplify(.25)
BAND=_big.buffer(2.6).intersection(_urb)
MAL=BAND.difference(_wa).difference(_fix).difference(PARK)
_OFF=unary_union([PARK,BAND])
_P=prep(_OFF)
# sin calles menores ni fachadas en parque y orilla
_new=[]
for r in d['roads']:
    if len(r['p'])>1 and r['c']==3 and _P.intersects(LineString(r['p'])):
        for l in _ln(LineString(r['p']).difference(_OFF)):
            if l.length>4:_new.append(dict(r,p=[[round(x,1),round(y,1)] for x,y in l.coords]))
    else:_new.append(r)
d['roads']=_new
_fr=[]
for p,w in d['fr']:
    if len(p)>1 and _P.intersects(LineString(p)):
        _fr+=[[[[round(x,2),round(y,2)] for x,y in l.coords],w] for l in _ln(LineString(p).difference(_OFF)) if l.length>2]
    else:_fr.append([p,w])
d['fr']=_fr
# paseo del malecon y muelles
_rd=unary_union([LineString(r['p']).buffer(r['w']/2+.2) for r in d['roads'] if len(r['p'])>1 and r['c']<3])
_paseo=_big.buffer(1.7).boundary.intersection(_urb.difference(unary_union([_fix,_wa.buffer(.4),_big,PARK.buffer(2)])))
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
d['nat']['lago']=_path(_big.intersection(_urb.buffer(5)));d['nat']['park']=_path(PARK);d['nat']['mal']=_path(MAL)
d['nat']['block']=''.join('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in p.exterior.coords)+'Z' for p in _pl(_OFF))
if d['eu'] if 'eu' in d else False:pass
for i,p in enumerate(sorted(_pl(PARK),key=lambda p:-p.area)):
    if p.area<900:continue
    q=p.representative_point()
    z=next((z['n'] for z in d['zones'] if Polygon(z['p']).contains(q)),None) if _city.contains(q) else min(d['towns'],key=lambda t:math.dist((q.x,q.y),(t['x'],t['y'])))['n']
    nom=f'Parque Estatal de las Lagunas de {z}'
    if not any(x['n']==nom for x in d['places']):d['places'].append({'n':nom,'x':round(q.x,1),'y':round(q.y,1),'k':22})
print('parques',[round(p.area) for p in _pl(PARK)],'malecones',nm,'muelles',muelles)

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
