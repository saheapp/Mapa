# colonias cronts de Pitas (Anexo II, 25): sin instituciones del Estado; caserio y camino (lo llama lazy.py)
import json,math,random,re
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from etnicas import cronts,TIPOS_C
NOM=("Chitsapelits Cutsilintits Dopintits Dosarits Drecusits Fidedits Flatrudisits Gedrugotits Grularustits Hestusaltits Lapantits Leraltits "
"Mamafonits Megademits Natsafulits Nesenolits Nocerits Pradodits Prigrirarits Punisits Stocasits Stocebungits Tenudits Thabistits Tsorosilits").split()
CUOTA=(5,6,5,4,2,3)
def anillos(s):return [[tuple(map(float,q.split())) for q in r.strip('MZ ').split('L')] for r in re.findall(r'M[^MZ]+Z',s)]
def colonias(d):
    agua=[Polygon(r).buffer(0) for r in anillos(d['nat']['water']) if len(r)>2]
    wood=[Polygon(r).buffer(0) for r in anillos(d['nat']['wood']) if len(r)>2]
    ocup=agua+wood+[LineString(r['p']).buffer(r['w']) for r in d['roads'] if len(r['p'])>1]+[Polygon(a['p']).buffer(2) for a in d['areas']]
    for c in d['campos']:x,y,w,h=c[:4];ocup.append(box(x-w/2,y-h/2,x+w/2,y+h/2))
    ocup+=[Polygon(e[0]).buffer(1) for e in d['ed']]+[Polygon(s[4]).buffer(1) for s in d['poi']+d['svc'] if len(s)>4]
    T_=STRtree(ocup);AG=STRtree(agua)
    R2=random.Random(52);R=random.Random(25);nom=iter(NOM);usados=[(t['x'],t['y']) for t in d['towns']]
    nodos=[p for s,h,v in d['g'] if not h for p in s]
    for i,n_ in enumerate(CUOTA):
        terr=Polygon(d[f'terr{9+i}']).buffer(0);x0,y0,x1,y1=terr.bounds;inner=terr.buffer(-40)
        cand=[]
        while len(cand)<500:
            p=Point(R.uniform(x0,x1),R.uniform(y0,y1))
            if inner.contains(p):cand.append(p)
        def libre(p):
            b=box(p.x-24,p.y-18,p.x+24,p.y+18)
            return not any(b.intersects(ocup[k]) for k in T_.query(b))
        cand=[p for p in cand if libre(p)]
        for _ in range(n_):
            # la mas alejada de lo poblado, con preferencia por estar cerca del agua
            def nota(p):
                lejos=min(math.dist((p.x,p.y),u) for u in usados)
                da=agua[AG.nearest(p)].distance(p)
                return min(lejos,420)-min(da,400)*.35
            p=max(cand,key=nota);cand=[q for q in cand if q.distance(p)>200]
            x,y=round(p.x),round(p.y);usados.append((x,y));n=next(nom)
            d['towns'].append({'n':n,'t':'col','x':x,'y':y,'r':22,'v':8+i})
            R.randint(-3,3);R.randint(-2,2);R.uniform(-.7,.7)   # conserva los sitios ya publicados
            esquinas=cronts(d,x,y,R2,TIPOS_C[(len(usados)*2)%5])
            a=min(nodos,key=lambda q:math.dist(q,(x,y)))
            L=math.dist(a,(x,y));m=max(2,int(L//8));dx,dy=x-a[0],y-a[1]
            pts=[[round(a[0]+dx*k/m-dy*.06*math.sin(k/m*math.pi),1),round(a[1]+dy*k/m+dx*.06*math.sin(k/m*math.pi),1)] for k in range(m+1)]
            pts[0]=list(a);pts[-1]=[x,y]
            fuera=[q for q in pts if math.dist(q,(x,y))>30]   # el camino termina en la orilla, no cruza las manzanas
            if fuera:fuera.append(min(esquinas,key=lambda e:math.dist(e,fuera[-1])))
            d['roads'].append({'n':f'Camino de {n}','w':1.0,'c':3,'p':fuera or pts})
            d['g']+=[[[u,v],0,40] for u,v in zip(pts,pts[1:])]
