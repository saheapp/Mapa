# sitios arqueologicos nativos de Nostra, Dervin y Lora, con centro de visitantes (lo aplica lazy.py sobre d)
import math,re
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union,nearest_points
def nativos(d):
    LAT,LON=38.6249516,-90.1800812;K=math.cos(math.radians(LAT));U=111320/25
    ag=unary_union([Polygon([tuple(map(float,q.split())) for q in r[1:-1].split('L')]).buffer(0) for r in re.findall(r'M[^MZ]+Z',d['nat']['water'])])
    vias=unary_union([__import__('shapely').LineString(r['p']).buffer(r['w']/2+.5) for r in d['roads'] if len(r['p'])>1])
    ocup=unary_union([ag,vias]+[Polygon(e[0]).buffer(1) for e in d['ed']]+[Polygon(s[4]).buffer(1) for s in d['poi']+d['svc'] if len(s)>4])
    for nom,la,lo,dist in (('Aldea del Profeta',41.6706,-89.9358,'terr6'),('Gran Aldea Illiniwek',41.3214,-88.9678,'terr7'),('Saukenuk',41.479,-90.588,'terr8'),('Gran Aldea Kickapoo',40.4019,-88.6698,'terr2'),('Sitio Collins',40.20,-87.74,'terr3'),('Túmulos de la Confluencia',36.971,-89.0929,None),('Towosahgy',36.6924,-89.2336,None)):
        p=Point(345+(lo-LON)*K*U,975-(la-LAT)*U)
        if dist is None:dist=min((f'terr{i}' for i in range(9,15)),key=lambda k:Polygon(d[k]).buffer(0).distance(p))
        T=Polygon(d[dist]).buffer(0).buffer(-40)
        if not T.contains(p):p=nearest_points(T,p)[0]
        def libre():
            for r in range(0,400,4):
                for a in range(0,360,20):
                    x,y=p.x+r*math.cos(math.radians(a)),p.y+r*math.sin(math.radians(a))
                    if T.contains(Point(x,y)) and not ocup.intersects(box(x-8,y-8,x+8,y+8)):return x,y
        x,y=libre()
        d['sites'].append([round(x),round(y),nom])
        q=[[round(x+4,1),round(y+1,1)],[round(x+7,1),round(y+1,1)],[round(x+7,1),round(y+3,1)],[round(x+4,1),round(y+3,1)]]
        d['poi'].append(['Museo',f'Centro de visitantes de {nom}',round(x+5.5,1),round(y+2,1),q])
        print(nom,round(x),round(y),round(Point(x,y).distance(Point(345+(lo-LON)*K*U,975-(la-LAT)*U))*.025,1),'km del punto real')
