# las urbes se parten en barrios con traza distinta: rumbo, tamano de manzana y tipo (usuario, 28.12: variedad)
import re,math,random
import numpy as np
from shapely.geometry import Polygon,Point,MultiPoint,LineString
from shapely.ops import unary_union,voronoi_diagram
from shapely.strtree import STRtree
def anillos(s):return re.findall(r'M[^M]+',s)
def pts(r):return [tuple(map(float,q.split())) for q in r.strip('MZ ').split('L')]
FORMAS=[(4,6.5),(5,9),(3.8,3.8),(6,6),(4.2,11),(8,4.6),(5,5),(7,9)]
TIPOS={'hyb':['hyb','hyb','am','garden','mix','pris'],'sub':['sub','sub','garden','hyb'],'am':['am','hyb','garden'],
       'garden':['garden','sub','hyb'],'pris':['pris','hyb','mix'],'mix':['mix','pris','hyb']}
def barrios(d):
    R=random.Random(311)
    W=[Polygon(pts(r)) for r in anillos(d['nat']['water']) if r.count('L')>1];W=[g.buffer(.8) for g in W];T=STRtree(W) if W else None
    out=[];divs=[];n=0
    for s in d['sec']:
        ancho=max(s['b'][2]-s['b'][0],s['b'][3]-s['b'][1])
        if s['k'] not in TIPOS:out.append(s);continue
        def suelto(s):   # sector pequeno: cambia entero de rumbo, manzana y tipo
            w,h=R.choice(FORMAS)
            return dict(s,a=round(s['a']+R.uniform(-.7,.7),3),w=w,h=h,k=R.choice(TIPOS[s['k']]))
        if ancho<=110:out.append(suelto(s));continue
        g=Polygon()
        for r in anillos(s['d']):
            if r.count('L')>1:g=g.symmetric_difference(Polygon(pts(r)).buffer(0))
        if g.area<5000:out.append(suelto(s));continue
        x0,y0,x1,y1=g.bounds;semillas=[]
        quiero=max(2,int(g.area/R.uniform(3500,8000)))
        for _ in range(quiero*40):
            p=Point(R.uniform(x0,x1),R.uniform(y0,y1))
            if g.contains(p) and all(p.distance(q)>38 for q in semillas):semillas.append(p)
            if len(semillas)>=quiero:break
        if len(semillas)<2:out.append(suelto(s));continue
        for celda in voronoi_diagram(MultiPoint(semillas),envelope=g.envelope.buffer(50)).geoms:
            q=g.intersection(celda)
            piezas=[p for p in getattr(q,'geoms',[q]) if p.geom_type=='Polygon' and p.area>20]
            if not piezas:continue
            w,h=R.choice(FORMAS+[(s['w'],s['h'])]*3)
            out.append(dict(s,d=''.join('M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in list(x.coords)[:-1])+'Z' for p in piezas for x in [p.exterior,*p.interiors]),
                b=[round(v,1) for v in unary_union(piezas).bounds],a=round(s['a']+R.uniform(-.6,.6),3),w=w,h=h,k=R.choice(TIPOS[s['k']])));n+=1
            # la calle que separa barrios
            borde=celda.exterior.intersection(g.buffer(-1.5))
            if T is not None:
                cerca=[W[j] for j in T.query(borde)]
                if cerca:borde=borde.difference(unary_union(cerca))
            for l in getattr(borde,'geoms',[borde]):
                if l.geom_type=='LineString' and l.length>4:divs.append([[round(a,1),round(b,1)] for a,b in l.coords])
    d['sec']=out;d['divs']=divs
    print('barrios',n,'calles entre barrios',len(divs))
