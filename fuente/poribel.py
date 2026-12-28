# Poribel rehecho desde cero con el método de la maqueta: manzanas completas, calles cerradas, edificios explícitos
import re,math,random,json,collections
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely.strtree import STRtree
from shapely import affinity
U=1/25;ST=43*U;BW,BH=82*U,170*U;NUC=(708,996)
def rings(s):return [[tuple(map(float,q.split())) for q in r.strip('MZ ').split('L')] for r in re.findall(r'M[^M]+',s) if r.count('L')>1]
def polys(g):return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and not p.is_empty]
def path(g):return ''.join('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in list(r.coords)[:-1])+'Z' for p in polys(g) for r in [p.exterior,*p.interiors])
def pl(p):return [round(v,2) for xy in list(p.exterior.coords)[:-1] for v in xy]
def poribel(d):
    R=random.Random(12)
    P=unary_union([Polygon(next(z for z in d[k] if z['n']=='Poribel')['p']).buffer(0) for k in('zones','zt')]);PP=prep(P)
    # --- la trama vieja sale de Poribel
    viejos=[];sec=[]
    for s in d['sec']:
        g=unary_union([Polygon(r).buffer(0) for r in rings(s['d'])])
        if not PP.intersects(g):sec.append(s);continue
        viejos.append(g.intersection(P))
        r=g.difference(P)
        if r.area>8:sec.append(dict(s,d=path(r),b=[round(v,1) for v in r.bounds]))
    d['sec']=sec
    urb=unary_union([g.buffer(2) for g in viejos]).buffer(-2).intersection(P).intersection(Polygon(d['city']).buffer(0))
    d['divs']=[l for l in d.get('divs',[]) if len(l)<2 or not PP.contains(LineString(l).interpolate(.5,normalized=True))]
    # --- naturaleza (no se toca)
    nat=[]
    for k in('water','lago','wood','park'):
        for r in rings(d['nat'][k]):
            q=Polygon(r).buffer(0)
            if PP.intersects(q):nat.append(q)
    N=unary_union(nat)
    d['nat']['open']=''.join('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in r)+'Z' for r in rings(d['nat']['open']) if not PP.contains(Polygon(r).buffer(0).representative_point()))
    from diseno import orla
    orla(d,[Polygon(r).buffer(.3) for r in rings(d['nat']['mal']) if PP.intersects(Polygon(r).buffer(0))])
    d['nat']['mal']=''.join('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in r)+'Z' for r in rings(d['nat']['mal']) if not PP.intersects(Polygon(r).buffer(0)))
    # --- vías: fuera las calles viejas; quedan las grandes
    roads=[]
    for r in d['roads']:
        if len(r['p'])<2:roads.append(r);continue
        l=LineString(r['p'])
        if (r['c']!=3 and not r['n'].startswith('Acceso a')) or not PP.intersects(l):roads.append(r);continue
        o=l.difference(P)
        for s in getattr(o,'geoms',[o]):
            if s.geom_type=='LineString' and s.length>3:roads.append(dict(r,p=[[round(x,1),round(y,1)] for x,y in s.coords]))
    d['roads']=roads
    grandes=[r for r in roads if r['c']!=3 and len(r['p'])>1 and PP.intersects(LineString(r['p']))]
    V=unary_union([LineString(r['p']).buffer((2.4 if r['c']==0 else 1.4 if r['c']==4 else 2.24)/2+.15,resolution=4) for r in grandes]
                  +[LineString(m).buffer(.5) for m in [] ])
    # --- recintos que se quedan y emblemas con solar propio
    emb={'Natsionbank':(11,8.6),'Secord':None}
    recintos=[]
    for a in d['areas']:
        if len(a['p'])<3 or not PP.contains(Point(a['x'],a['y'])):continue
        q=Polygon(a['p']).buffer(0);x0,y0,x1,y1=q.bounds
        if a['n']=='Natsionbank' or x1-x0>4.5 or y1-y0>8.5:recintos.append(q.buffer(ST+.1,join_style=2))
    libre=urb.difference(unary_union([V,N.buffer(ST,resolution=3),*recintos]))
    # --- manzanas: cada barrio (cara entre vías grandes) con su rumbo y medidas
    blocks=[];resto=[]
    for f in polys(libre):
        if f.area<11:continue
        rc=list(f.minimum_rotated_rectangle.exterior.coords)
        a,b=max(zip(rc,rc[1:]),key=lambda s:math.dist(*s))
        ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))+90+R.uniform(-6,6)
        o=f.centroid;g=affinity.rotate(f,-ang,origin=o);PG=prep(g)
        bw=BW*R.uniform(.95,1.08);bh=BH*R.uniform(.82,1.12)
        x0,y0,x1,y1=g.bounds;i=0;x=x0
        while x<x1:
            y=y0-(i%3)*bh/3
            while y<y1:
                c=box(x,y,x+bw,y+bh)
                if PG.intersects(c):
                    for q in ([c] if PG.contains(c) else polys(g.intersection(c))):
                        m=q.minimum_rotated_rectangle
                        e=list(m.exterior.coords);lado=min(math.dist(e[0],e[1]),math.dist(e[1],e[2]))
                        if q.area>=10.5 and q.area/m.area>.62 and lado>=2.3:
                            blocks.append((affinity.rotate(Polygon(q.exterior),ang,origin=o),ang))
                y+=bh+ST
            x+=bw+ST;i+=1
    # --- ningún grupo de manzanas queda aislado: su calle debe llegar a una vía grande o salir del subdistrito
    U_=unary_union([b.buffer(ST/2+.2,resolution=2) for b,_ in blocks])
    Vv=unary_union([LineString(r['p']).buffer(r['w']/2+.3) for r in roads if len(r['p'])>1 and r['c']!=3 and P.buffer(30).intersects(LineString(r['p']))])
    borde=P.exterior.buffer(3)
    buenos=[prep(c) for c in polys(U_) if c.intersects(Vv) or c.intersects(borde)]
    TB=STRtree([b for b,_ in blocks]);ok=set()
    for c in [c for c in polys(U_) if c.intersects(Vv) or c.intersects(borde)]:
        for i in TB.query(c,predicate='intersects'):ok.add(int(i))
    aislados=len(blocks)-len(ok)
    blocks=[blocks[i] for i in sorted(ok)]
    # --- las vías grandes no terminan en el aire
    TB=STRtree([b for b,_ in blocks]);pls=[Point(p[0],p[1]).buffer(p[2]+1) for p in d['plazas']]
    cortes=0
    for _ in range(5):
        rs=d['roads'];L=[LineString(r['p']) if len(r['p'])>1 else Point(r['p'][0]) for r in rs];T=STRtree(L)
        def unido(k,x,y):
            q=Point(x,y)
            if not PP.contains(q):return True
            if any(o.contains(q) for o in pls):return True
            if len(TB.query(q,predicate='dwithin',distance=ST+.4)):return True
            return any(i!=k and L[i].distance(q)<rs[i]['w']/2+.9 for i in T.query(q,predicate='dwithin',distance=3))
        out=[];n=0
        for k,r in enumerate(rs):
            p=r['p']
            if r['c'] in(0,3) or len(p)<2 or math.dist(p[0],p[-1])<.5 or not PP.intersects(L[k]):out.append(r);continue
            a,b=unido(k,*p[0]),unido(k,*p[-1])
            if a and b:out.append(r);continue
            l=L[k];ss=[l.length*i/max(1,int(l.length/.8)) for i in range(max(1,int(l.length/.8))+1)]
            si=[s for s in ss if unido(k,*l.interpolate(s).coords[0])]
            n+=1
            if not si:continue
            s0=0 if a else si[0];s1=l.length if b else si[-1]
            if s1-s0<1.5:continue
            v=[l.interpolate(s0).coords[0]];ac=0
            for i in range(1,len(p)):
                ac+=math.dist(p[i-1],p[i])
                if s0+.1<ac<s1-.1:v.append(p[i])
            v.append(l.interpolate(s1).coords[0])
            out.append(dict(r,p=[[round(x,1),round(y,1)] for x,y in v]))
        d['roads']=out;cortes+=n
        if not n:break
    # --- edificios especiales: cada uno en una manzana
    cen=[b.representative_point() for b,_ in blocks];TC=STRtree(cen);usada={}
    def coloca(x,y):
        P0=Point(x,y)
        for rad in (6,14,30,80):
            c=sorted((int(i) for i in TC.query(P0.buffer(rad)) if int(i) not in usada),key=lambda i:P0.distance(cen[i]))
            for i in c:
                b,ang=blocks[i];o=b.centroid;g=affinity.rotate(b,-ang,origin=o);x0,y0,x1,y1=g.bounds
                for fw,fh in((.8,.7),(.65,.55),(.5,.4),(.4,.3)):
                    q=box(o.x-(x1-x0)*fw/2,o.y-(y1-y0)*fh/2,o.x+(x1-x0)*fw/2,o.y+(y1-y0)*fh/2)
                    if g.contains(q):
                        usada[i]=True
                        return [[round(u,2),round(v,2)] for u,v in list(affinity.rotate(q,ang,origin=o).exterior.coords)[:-1]]
        return None
    st=collections.Counter()
    for e in d['ed']:
        x=sum(p[0] for p in e[0])/4;y=sum(p[1] for p in e[0])/4
        if PP.contains(Point(x,y)):
            q=coloca(x,y);st['ed' if q else 'sin']+=1
            if q:e[0]=q
    for k in('poi','svc'):
        for e in d[k]:
            if PP.contains(Point(e[2],e[3])) and max(math.dist(e[4][0],e[4][1]),math.dist(e[4][1],e[4][2]))<=8:
                q=coloca(e[2],e[3]);st[k if q else 'sin']+=1
                if q:e[4]=q;e[2]=round(sum(p[0] for p in q)/4,1);e[3]=round(sum(p[1] for p in q)/4,1)
    for a in d['areas']:
        if a['n']=='Natsionbank' or len(a['p'])!=4 or not PP.contains(Point(a['x'],a['y'])):continue
        xs=[p[0] for p in a['p']];ys=[p[1] for p in a['p']]
        if max(xs)-min(xs)>4.5 or max(ys)-min(ys)>8.5:continue
        q=coloca(a['x'],a['y'])
        if q:
            a['p']=q;a.pop('q',None);a['x']=round(sum(p[0] for p in q)/4,1);a['y']=round(sum(p[1] for p in q)/4,1)
            for p in d['places']:
                if p['n']==a['n']:p['x'],p['y']=a['x'],a['y']
    # --- edificios y torres (igual que la maqueta)
    bl=[]
    def vol(g,h):
        for p in polys(g):bl.append([h,pl(p)]+[[round(v,2) for xy in list(r.coords)[:-1] for v in xy] for r in p.interiors])
    out=[];ntor=0
    for i,(b,ang) in enumerate(blocks):
        o=b.centroid;r=math.hypot(o.x-NUC[0],(o.y-NUC[1])*1.2)+4*math.sin(o.x/3.1)*math.cos(o.y/4.3)
        ini=len(bl)
        if i in usada:t=0
        elif r<30 and b.area>16.5 and R.random()<(.95 if r<20 else .7):
            t=2;ntor+=1;cx,cy=o.x,o.y
            g0=affinity.rotate(b,-ang,origin=o);x0,y0,x1,y1=g0.bounds;w=min(1.35,(x1-x0)*.36);hh=min(2.4,(y1-y0)*.36)
            base=box(cx-w,cy-hh,cx+w,cy+hh)
            tipo=R.choice(['oval','octo','ala','hoja','cruz','patio','gemelas','onda','estrella','patio'])
            if tipo=='oval':g=[affinity.scale(Point(cx,cy).buffer(1,resolution=8),w,hh)]
            elif tipo=='octo':g=[base.buffer(-.7).buffer(.7,resolution=1)]
            elif tipo=='ala':g=[unary_union([Polygon([(cx,cy-.25*hh),(cx-w,cy-hh),(cx-.55*w,cy+.7*hh),(cx,cy+.3*hh)]),Polygon([(cx,cy-.25*hh),(cx+w,cy-hh),(cx+.55*w,cy+.7*hh),(cx,cy+.3*hh)])])]
            elif tipo=='hoja':g=[affinity.scale(Point(-1.3,0).buffer(2.6,resolution=12).intersection(Point(1.3,0).buffer(2.6,resolution=12)),w/1.3,hh/2.25,origin=(0,0)),];g=[affinity.translate(g[0],cx,cy)]
            elif tipo=='cruz':g=[unary_union([box(cx-w*.45,cy-hh,cx+w*.45,cy+hh),box(cx-w,cy-hh*.3,cx+w,cy+hh*.3)])]
            elif tipo=='patio':g=[base.difference(base.buffer(-w*.45,join_style=2))]
            elif tipo=='gemelas':g=[Point(cx,cy-hh*.55).buffer(min(w,hh*.45),resolution=2),Point(cx,cy+hh*.55).buffer(min(w,hh*.45),resolution=4)]
            elif tipo=='onda':
                ts=[a/10 for a in range(-10,11)]
                g=[Polygon([(cx-w*.65+w*.3*math.sin(t*4),cy+t*hh) for t in ts]+[(cx+w*.65+w*.3*math.sin(t*4+1),cy+t*hh) for t in ts[::-1]])]
            else:g=[Polygon([(cx+w*(1 if k%2==0 else .55)*math.cos(k*math.pi/6),cy+hh*(1 if k%2==0 else .55)*math.sin(k*math.pi/6)) for k in range(12)])]
            H=R.uniform(90,270) if r<22 else R.uniform(60,150)
            for p in g:vol(affinity.rotate(p,ang,origin=(cx,cy)),round(H))
        elif R.random()<.035:t=1
        else:
            t=0;q0=affinity.rotate(b,-ang,origin=o);x0,y0,x1,y1=q0.bounds
            mx=(x0+x1)/2+R.uniform(-.15,.15)
            cs=sorted([y0,y0+(y1-y0)*R.uniform(.28,.4),y0+(y1-y0)*R.uniform(.62,.72),y1])
            q0i=q0.buffer(-.1,join_style=2)
            for a_,b_ in((x0,mx),(mx,x1)):
                for ya,yb in zip(cs,cs[1:]):
                    q=box(a_+.04,ya+.04,b_-.04,yb-.04).intersection(q0i)
                    if q.area<.8 or q.geom_type!='Polygon':continue
                    m=min(b_-a_,yb-ya)*.26
                    pat=box(a_+m,ya+m,b_-m,yb-m).intersection(q.buffer(-.2,join_style=2))
                    v=q.difference(pat)
                    if v.geom_type=='Polygon':vol(affinity.rotate(v,ang,origin=o),R.choice([10,10,13.6]))
        out.append([t,pl(b),bl[ini:]]);del bl[ini:]
    d['pb']={'urb':path(urb.simplify(.3)),'p':path(P.simplify(.3)),'bbox':[round(v) for v in urb.bounds]}
    json.dump(out,open('datos/poribel.json','w'),separators=(',',':'))
    print('PORIBEL manzanas',len(out),'aisladas quitadas',aislados,'torres',ntor,'vias recortadas',cortes,dict(st),flush=True)
