# cultivos y ganaderia del Distrito de Orma (Enciclopedia, Estado de Or: maiz, soja, cereales y ganaderia)
_rng=random.Random(2147)
_terr=Polygon(d['terr']).buffer(0)
_no=prep(unary_union([Polygon(d['ca']).buffer(8),_city.buffer(8),_wa.buffer(3),_wd.buffer(3),_PKS]
  +[Point(t['x'],t['y']).buffer(t['r']*1.25) for t in d['towns']]
  +[LineString(r['p']).buffer(r['w']/2+2) for r in d['roads'] if len(r['p'])>1]
  +[Polygon(a['p']).buffer(3) for a in d['areas']]
  +[LineString([tuple(map(float,q.split())) for q in r.strip('M').split('L')]).buffer(2) for k in('river','stream') for r in re.findall(r'M[^M]+',d['nat'][k]) if 'L' in r]))
_T=prep(_terr)
_x0,_y0,_x1,_y1=_terr.bounds;P_=30
_ag=prep(unary_union([_wa.buffer(45)]+[LineString([tuple(map(float,q.split())) for q in r.strip('M').split('L')]).buffer(45) for k in('river','stream') for r in re.findall(r'M[^M]+',d['nat'][k]) if 'L' in r]))
_F=[(_rng.uniform(.012,.03),_rng.uniform(0,6.283),_rng.uniform(0,6.283)) for _ in range(9)]
def _ruido(x,y):return sum(math.sin(f*(x*math.cos(a)+y*math.sin(a))+h) for f,a,h in _F)/4.5
cand=[]
for gx in range(int(_x0),int(_x1),P_):
    for gy in range(int(_y0),int(_y1),P_):
        cell=box(gx+.4,gy+.4,gx+P_-.4,gy+P_-.4)
        if not _T.contains(cell):continue
        u=_rng.random()
        parts=[cell] if u<.45 else [box(gx+.4,gy+.4,gx+P_/2-.3,gy+P_-.4),box(gx+P_/2+.3,gy+.4,gx+P_-.4,gy+P_-.4)] if u<.7 else [box(gx+.4,gy+.4,gx+P_-.4,gy+P_/2-.3),box(gx+.4,gy+P_/2+.3,gx+P_-.4,gy+P_-.4)]
        score=_ruido(gx+15,gy+15)+(.35 if _ag.intersects(cell) else 0)
        for p in parts:
            if not _no.intersects(p):cand.append((score+_rng.random()*.06,p))
cand.sort(key=lambda c:-c[0])
fields=[];area=0;k_=0
while k_<len(cand) and area<400000/.0625:          # 400 000 ha (usuario, 27.12)
    b=cand[k_][1].bounds;k_+=1
    f=[round(b[0]),round(b[1]),round(b[2]-b[0]),round(b[3]-b[1]),_rng.choices([0,1,2],[45,35,20])[0]]
    fields.append(f);area+=f[2]*f[3]
_fc=prep(unary_union([box(f[0],f[1],f[0]+f[2],f[1]+f[3]).buffer(40,join_style=2) for f in fields]))
free=[p for _,p in cand[k_:] if _fc.intersects(p.centroid)]
_urbano=[evenodd(s['d']) for s in d['sec'] if not Point((s['b'][0]+s['b'][2])/2,(s['b'][1]+s['b'][3])/2).within(_city)]
_pr=_terr.difference(unary_union([_city]+[g.buffer(7).buffer(-5) for g in _urbano])).simplify(1.5)
d['prado']=''.join('M'+'L'.join(f'{x:.0f} {y:.0f}' for x,y in r.coords)+'Z' for g in getattr(_pr,'geoms',[_pr]) for r in [g.exterior,*g.interiors])
d['campos']=fields
# granjas: repartidas, lejos unas de otras
farms=[];_rng.shuffle(free)
for p in free:
    c=p.centroid
    if all(math.dist((c.x,c.y),f)>190 for f in farms):farms.append((c.x,c.y))
_tipos=['Granja bovina','Granja porcina','Granja avícola','Establo lechero'];_num={}
for k,(x,y) in enumerate(sorted(farms)):
    t=min(d['towns'],key=lambda t:math.dist((x,y),(t['x'],t['y'])))
    g=next((r['n'] for r in d['regs'] if Polygon(r['p']).contains(Point(x,y))),None)
    lug=('la '+g if g.startswith(('Región','Ciudad')) else g) if g else t['n']
    tp=_rng.choices(_tipos,[40,25,20,15])[0];key=(tp,lug);_num[key]=_num.get(key,0)+1
    q=[[round(x+a,1),round(y+b,1)] for a,b in((-6,-5),(6,-5),(6,5),(-6,5))]
    d['poi'].append([tp,f'{tp} de {lug}, n.º {_num[key]}',round(x,1),round(y,1),q])
d['granjas']=[[round(x),round(y)] for x,y in farms]
print('campos',len(fields),'granjas',len(farms),'hectáreas',round(sum(f[2]*f[3] for f in fields)*.0625))
