# reparte entre los distritos la tierra del Estado que quedo sin ninguno (lo aplica lazy.py sobre d)
import json,math
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union,linemerge
def partes(g,t='Polygon'):
    return [g] if g.geom_type==t else [p for q in getattr(g,'geoms',[]) for p in partes(q,t)]
def relleno(d):
    K=math.cos(math.radians(38.6249516));U=111320/25
    ax=lambda lo,la:(345+(lo+90.1800812)*K*U,975-(la-38.6249516)*U)
    f=next(f for f in json.load(open('/home/claude/dl/adm1.geojson'))['features'] if f['properties'].get('iso_3166_2')=='US-IL')
    il=f['geometry'];il=[il['coordinates']] if il['type']=='Polygon' else il['coordinates']
    IL=Polygon([ax(*c) for c in max((r[0] for r in il),key=len)]).buffer(0)
    for f in json.load(open('/home/claude/dl/ne/lakes.geojson'))['features']:
        if f['properties'].get('name')=='Lake Michigan':
            g=f['geometry'];IL=IL.difference(unary_union([Polygon([ax(*c) for c in p[0]]) for p in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']])]).buffer(0))
    ks=['ca','terr']+[f'terr{i}' for i in range(2,9)]
    T={k:Polygon(d[k]).buffer(0) for k in ks}
    huecos=[p for p in partes(IL.difference(unary_union(list(T.values())).buffer(.5))) if p.area>50]
    R=[[r,Polygon(r['p']).buffer(0)] for r in d['regs'] if r['n'].startswith('Regi')]
    DR=[max(ks,key=lambda k:T[k].intersection(g).area) for r,g in R]
    total={};nuevo=[]
    for h in sorted(huecos,key=lambda p:-p.area):
        borde={k:T[k].boundary.intersection(h.buffer(3)).length for k in ks}
        k=max(borde,key=borde.get)
        if borde[k]<1: continue
        T[k]=unary_union([T[k],h.buffer(1.5)]).intersection(unary_union([IL,T[k]]))
        nuevo.append(h.buffer(3))
        total[k]=total.get(k,0)+h.area*625/1e6
        c=[(R[i][1].boundary.intersection(h.buffer(3)).length,i) for i in range(len(R)) if DR[i]==k]
        if c and max(c)[0]>0:
            i=max(c)[1];R[i][1]=unary_union([R[i][1],h.buffer(1.5)]).intersection(T[k])
    ring=lambda p:[[round(a),round(b)] for a,b in max(partes(p),key=lambda q:q.area).exterior.simplify(3).coords]
    for k in ks: d[k]=ring(T[k])
    for r,g in R: r['p']=ring(g)
    lineas=[]
    for i in range(len(R)):
        for j in range(i+1,len(R)):
            if DR[i]!=DR[j]:continue
            x=R[i][1].boundary.intersection(R[j][1].buffer(4))
            ls=partes(x,'LineString')
            if ls:
                m=linemerge(ls) if len(ls)>1 else ls[0]
                lineas+=[[[round(a),round(b)] for a,b in l.simplify(8).coords] for l in partes(m,'LineString') if l.length>80]
    Z=unary_union(nuevo)
    for l in lineas:
        d['regl']+=[[[round(a),round(b)] for a,b in q.coords] for q in partes(LineString(l).intersection(Z),'LineString') if q.length>15]
    print('huecos',len(huecos),'km2 por distrito',{k:round(v) for k,v in total.items()})
