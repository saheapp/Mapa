# diseño urbano (usuario, 28.12): manzanas alargadas, avenidas de 56 m, calles de 43 m (25 m en poblados),
# edificios siempre dentro de una manzana y solares propios para los edificios emblemáticos
import re,math,random
from shapely.geometry import Polygon,Point,box,LineString
from shapely.strtree import STRtree
def anillos(s):return re.findall(r'M[^M]+',s)
def pts(r):return [tuple(map(float,q.split())) for q in r.strip('MZ ').split('L')]
def geom(sd):
    g=Polygon()
    for r in anillos(sd):
        if r.count('L')>1:g=g.symmetric_difference(Polygon(pts(r)).buffer(0))
    return g
def diseno(d):
    R=random.Random(2812)
    ciudades=[(t['x'],t['y'],t['r']) for t in d['towns'] if t['t']=='city']
    pueblos=[(t['x'],t['y'],t['r']) for t in d['towns'] if t['t'] in('pob','col')]
    secs=d['sec'];G=[geom(s['d']) for s in secs];T=STRtree(G)
    for s,g in zip(secs,G):
        c=g.centroid
        pob=any(math.hypot(c.x-x,c.y-y)<r*1.2 for x,y,r in pueblos) and not any(math.hypot(c.x-x,c.y-y)<r*1.2 for x,y,r in ciudades)
        sw=1.0 if pob else 1.72
        bw=3.6                                              # 90 m
        bh=R.choice([6.6,7.0,7.4,8.0]) if not pob else R.choice([4.8,5.6,6.6])   # 120-200 m
        s['w']=round(bw+sw,2);s['h']=round(bh+sw,2);s['sw']=sw
    for r in d['roads']:
        if r['c'] in(1,2):r['w']=2.24
    d['fr']=[]                                              # fuera los frentes sueltos de bulevar
    # --- agua y vias que no admiten edificios especiales
    agua=[Polygon(pts(r)).buffer(0) for k in('water','wood') for r in anillos(d['nat'][k]) if r.count('L')>1]
    vias=[LineString(r['p']).buffer(r['w']/2+.15) for r in d['roads'] if len(r['p'])>1]
    OB=agua+vias+[LineString(p).buffer(.7) for p in d.get('divs',[]) if len(p)>1];TO=STRtree(OB)
    libre=lambda q:not any(OB[i].intersects(q) for i in TO.query(q))
    puestos={}
    def choca(q):
        x0,y0,x1,y1=q.bounds
        for i in range(int(x0//20),int(x1//20)+1):
            for j in range(int(y0//20),int(y1//20)+1):
                if any(o.intersects(q) for o in puestos.get((i,j),[])):return True
        return False
    def anota(q):
        x0,y0,x1,y1=q.bounds
        for i in range(int(x0//20),int(x1//20)+1):
            for j in range(int(y0//20),int(y1//20)+1):puestos.setdefault((i,j),[]).append(q.buffer(-.05))
    # --- manzanas sueltas en terreno abierto (cuadriculas solas): se quitan y sus edificios pasan a la trama
    from shapely.ops import unary_union
    from shapely.prepared import prep
    nat=[]
    for k in('water','wood','park','open'):
        rr_=[Polygon(pts(r)).buffer(0) for r in anillos(d['nat'][k]) if r.count('L')>1]
        if k!='open':nat+=rr_;continue
        t_=STRtree(rr_);prof=[0]*len(rr_)
        pr=[o.representative_point() for o in rr_]
        for i,o in zip(*t_.query(pr,predicate='within')):
            if i!=o:prof[i]+=1
        huecos=[[] for _ in rr_]
        for i,o in zip(*t_.query(pr,predicate='within')):
            if i!=o and prof[i]==prof[o]+1:huecos[o].append(rr_[i])
        for o,p in enumerate(rr_):
            if prof[o]%2==0:nat.append(p.difference(unary_union(huecos[o])) if huecos[o] else p)
    TNA=STRtree(nat);urb=[]
    for g in G:
        h=[nat[i] for i in TNA.query(g,predicate='intersects')]
        u=g.difference(unary_union(h)) if h else g
        if not u.is_empty:urb.append(u.buffer(.05))
    U=unary_union(urb);comp=[p for p in getattr(U,'geoms',[U]) if p.geom_type=='Polygon']
    islas_=[p for p in comp if p.area<90];grandes=[p for p in comp if p.area>=90]
    TI=STRtree(islas_);TB=STRtree(grandes)
    d['nat']['open']+=''.join('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in list(p.simplify(.2).exterior.coords)[:-1])+'Z' for p in islas_ if p.area>4)
    en_trama=lambda Q:len(TB.query(Q,predicate='within'))>0
    print('manzanas sueltas cubiertas',len(islas_),'zonas urbanas',len(grandes),flush=True)
    st=dict(mov=0,fuera=0,sin=0)
    def encaja(q):
        cx=sum(p[0] for p in q)/4;cy=sum(p[1] for p in q)/4;P=Point(cx,cy)
        k0=next((i for i in T.query(P) if G[i].contains(P)),None)
        if k0 is None:st['fuera']+=1;return None
        def otros_():
            yield k0
            for r in (8,20,45):
                for k in sorted(T.query(P.buffer(r)),key=lambda i:G[i].distance(P)):
                    if k!=k0:yield k
        hechos_=set()
        for k in otros_():
            if k in hechos_:continue
            hechos_.add(k);s=secs[k];a=s['a'];c,n=math.cos(a),math.sin(a);w,h,sw=s['w'],s['h'],s['sw']
            px,py=(cx,cy) if k==k0 else G[k].representative_point().coords[0]
            u,v=px*c+py*n,-px*n+py*c
            lu=math.dist(q[0],q[1]);lv=math.dist(q[1],q[2])
            bw,bh=w-sw-.24,h-sw-.24;lu,lv=min(lu,bw),min(lv,bh)
            i0,j0=math.floor(u/w),math.floor(v/h);R_=6 if k==k0 else 3
            for di,dj in sorted([(i,j) for i in range(-R_,R_+1) for j in range(-R_,R_+1)],key=lambda t:(t[0]*w)**2+(t[1]*h)**2):
                i,j=i0+di,j0+dj
                x0,x1=i*w+sw/2+.12+lu/2,(i+1)*w-sw/2-.12-lu/2
                y0,y1=j*h+sw/2+.12+lv/2,(j+1)*h-sw/2-.12-lv/2
                nu=min(max(u,x0),x1);nv=min(max(v,y0),y1)
                for mv in (nv,y0,y1,(y0+y1)/2):
                    nq=[(uu*c-vv*n,uu*n+vv*c) for uu,vv in((nu-lu/2,mv-lv/2),(nu+lu/2,mv-lv/2),(nu+lu/2,mv+lv/2),(nu-lu/2,mv+lv/2))]
                    Q=Polygon(nq)
                    if G[k].contains(Q) and libre(Q) and not choca(Q.buffer(-.05)) and en_trama(Q):
                        anota(Q);st['mov']+=1;return [[round(x,2),round(y,2)] for x,y in nq]
        st['sin']+=1;return None
    # --- solares de los emblemas (mismo sitio, lo más cerca posible)
    emb=[('Comité Interestatal',11.0,11.6),('Natsionbank',11.0,8.6),('Casa Douttin',11.0,9.0)]
    museo=next(a for a in d['areas'] if a['n']=='Museo Douttin')
    if not any(a['n']=='Casa Douttin' for a in d['areas']):
        d['areas'].append(dict(museo,n='Casa Douttin'))
        pm=next((p for p in d['places'] if p['n']=='Museo Douttin'),None)
        if pm:d['places'].append(dict(pm,n='Casa Douttin'))
    otros=[Polygon(a['p']).buffer(.6) for a in d['areas'] if a['n'] not in [e[0] for e in emb]]
    otros+=[Polygon(q).buffer(.3) for q,_ in d['ed'] if 300<q[0][0]<1400 and 300<q[0][1]<1200]
    otros+=[Polygon(e[4]).buffer(.3) for k in('poi','svc') for e in d[k] if 300<e[2]<1400 and 300<e[3]<1200]
    TA=STRtree(OB+otros);todos=OB+otros;hechos=[]
    ciudad=Polygon(d['city']).buffer(0)
    for n,W,H in emb:
        a=next(a for a in d['areas'] if a['n']==n)
        x0,y0=a['x'],a['y'];ok=None
        for dx,dy in sorted([(i,j) for i in range(-80,81,2) for j in range(-80,81,2)],key=lambda t:t[0]**2+t[1]**2):
            x,y=x0+dx,y0+dy;Q=box(x-W/2,y-H/2,x+W/2,y+H/2)
            if ciudad.contains(Q) and not any(todos[i].intersects(Q) for i in TA.query(Q)) and not any(Q.buffer(1.8).intersects(o) for o in hechos):ok=(x,y,Q);break
        assert ok,n
        x,y,Q=ok;hechos.append(Q);anota(Q)
        a.update(x=round(x,1),y=round(y,1),t='lm',p=[[round(x-W/2,2),round(y-H/2,2)],[round(x+W/2,2),round(y-H/2,2)],[round(x+W/2,2),round(y+H/2,2)],[round(x-W/2,2),round(y+H/2,2)]])
        a.pop('q',None);a.pop('bl',None)
        for p in d['places']:
            if p['n']==n:p['x'],p['y']=a['x'],a['y']
        print('solar',n,round(x),round(y),'movido',round(math.hypot(x-x0,y-y0)*25),'m')
    # --- recintos pequeños y edificios especiales, dentro de una manzana
    for a in d['areas']:
        if a['n'] in [e[0] for e in emb] or len(a['p'])!=4 or a.get('bl'):continue
        xs=[p[0] for p in a['p']];ys=[p[1] for p in a['p']]
        if max(xs)-min(xs)>4 or max(ys)-min(ys)>8:continue
        q=encaja(a['p'])
        if q:
            a['p']=q;a.pop('q',None);a['x']=round(sum(p[0] for p in q)/4,1);a['y']=round(sum(p[1] for p in q)/4,1)
            for p in d['places']:
                if p['n']==a['n']:p['x'],p['y']=a['x'],a['y']
    for e in d['ed']:
        q=encaja(e[0])
        if q:e[0]=q
    for k in('poi','svc'):
        for e in d[k]:
            if math.dist(e[4][0],e[4][1])>4 or math.dist(e[4][1],e[4][2])>8:continue
            q=encaja(e[4])
            if q:e[4]=q;e[2]=round(sum(p[0] for p in q)/4,1);e[3]=round(sum(p[1] for p in q)/4,1)
    print('diseno: edificios en manzana',st['mov'],'fuera de la trama',st['fuera'],'sin hueco',st['sin'])

def orla(d,zonas):
    # añade vegetacion solo donde el parque no la tiene (el relleno es par-impar: solapar dejaria huecos blancos)
    from shapely.ops import unary_union
    R_=[Polygon(pts(r)).buffer(0) for r in anillos(d['nat']['park']) if r.count('L')>1];T_=STRtree(R_)
    out=''
    for g in getattr(unary_union(zonas),'geoms',[unary_union(zonas)]):
        eo=Polygon()
        for i in sorted(T_.query(g,predicate='intersects'),key=lambda i:-R_[i].area):eo=eo.symmetric_difference(R_[i])
        dif=g.difference(eo.buffer(-.02))
        for p in getattr(dif,'geoms',[dif]):
            if p.geom_type=='Polygon' and p.area>.3:
                for r in [p.exterior,*p.interiors]:out+='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in list(r.coords)[:-1])+'Z'
    d['nat']['park']+=out

def sin_cortes(d):
    from shapely.ops import unary_union
    R=r'M[^M]+'
    # --- lagos menores de 1 km2: zona arbolada, sin malecon
    ag=unary_union([Polygon(pts(r)).buffer(.3) for k in('water','lago') for r in anillos(d['nat'][k]) if r.count('L')>1]);print('agua unida',flush=True)
    partes=list(getattr(ag,'geoms',[ag]))
    grandes=[p for p in partes if p.area>=1600];TG=STRtree(grandes)
    chicos=[p for p in partes if 20<p.area<1600 and not any(grandes[i].distance(p)<6 for i in TG.query(p.buffer(6)))]
    TC=STRtree(chicos)
    cerca=lambda g,m:len(TC.query(g,predicate='dwithin',distance=m))>0
    q=0;quedan=''
    for r in anillos(d['nat']['mal']):
        if r.count('L')>1 and cerca(Polygon(pts(r)).buffer(0),2):q+=1
        else:quedan+=r
    d['nat']['mal']=quedan
    n0=len(d['roads'])
    d['roads']=[r for r in d['roads'] if not(r['n'].startswith('Malecón') and len(r['p'])>1 and cerca(LineString(r['p']),3.5))]
    orla(d,[p.buffer(2.6).simplify(.4) for p in chicos])
    print('lagos chicos',len(chicos),'malecones quitados',q,n0-len(d['roads']))
    # --- ninguna calle termina en el aire
    S=[geom(s['d']) for s in d['sec']]+[Polygon(a['p']).buffer(0) for a in d['areas'] if len(a['p'])>2]
    TS=STRtree(S)
    PL=[Point(p[0],p[1]).buffer(p[2]) for p in d['plazas']];TP=STRtree(PL)
    total=0
    N=[Polygon(pts(r)).buffer(2.5) for k in('water','lago','park','wood','open') for r in anillos(d['nat'][k]) if r.count('L')>1];TN=STRtree(N)
    print('zonas naturales',len(N),flush=True)
    for vuelta in range(4):
        rs=d['roads'];L=[LineString(r['p']) if len(r['p'])>1 else Point(r['p'][0]) for r in rs];T=STRtree(L)
        def unido(k,x,y):
            P=Point(x,y)
            if (not len(TN.query(P,predicate='intersects')) and len(TS.query(P,predicate='dwithin',distance=1.2))) or len(TP.query(P,predicate='dwithin',distance=1.0)):return True
            return any(i!=k and L[i].distance(P)<rs[i]['w']/2+.9 for i in T.query(P,predicate='dwithin',distance=3))
        nuevas=[];camb=0
        for k,r in enumerate(rs):
            p=r['p']
            if r['c'] not in(1,2,3) or len(p)<2 or math.dist(p[0],p[-1])<.5:nuevas.append(r);continue
            a,b=unido(k,*p[0]),unido(k,*p[-1])
            if a and b:nuevas.append(r);continue
            l=L[k];n=max(1,int(l.length/.8));ss=[l.length*i/n for i in range(n+1)]
            ok=[s for s in ss if unido(k,*l.interpolate(s).coords[0])]
            s0=0 if a else (ok[0] if ok else None);s1=l.length if b else (ok[-1] if ok else None)
            camb+=1
            if s0 is None or s1 is None or s1-s0<1.5:continue
            v=[l.interpolate(s0).coords[0]]
            ac=0
            for i in range(1,len(p)):
                ac+=math.dist(p[i-1],p[i])
                if s0+.1<ac<s1-.1:v.append(p[i])
            v.append(l.interpolate(s1).coords[0])
            nuevas.append(dict(r,p=[[round(x,1),round(y,1)] for x,y in v]))
        d['roads']=nuevas;total+=camb
        print('vuelta',vuelta,'calles recortadas o quitadas',camb,flush=True)
        if not camb:break
