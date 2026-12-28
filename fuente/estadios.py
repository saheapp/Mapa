# repone estadios quitados por fix.py: hueco libre mas cercano (sin vias, agua ni construcciones)
import json,math,re
from shapely.geometry import Polygon,LineString,box
from shapely.strtree import STRtree
a=json.load(open('data5_p6.json'));d=json.load(open('data5.json'))
hay={x['n'] for x in d['areas']}
an=[[tuple(map(float,q.split())) for q in r.strip('MZ ').split('L')] for r in re.findall(r'M[^MZ]+Z',d['nat']['water'])]
ocup=[Polygon(r).buffer(0) for r in an if len(r)>2]+[LineString(r['p']).buffer(r['w']/2+1) for r in d['roads'] if len(r['p'])>1]
ocup+=[Polygon(x['p']) for x in d['areas']]+[Polygon(e[0]) for e in d['ed']]+[Polygon(s[4]) for s in d['poi']+d['svc'] if len(s)>4]
T=STRtree(ocup)
for x in a['areas']:
    if x['t']!='track' or x['n'] in hay:continue
    for r in range(0,600,4):
        ok=None
        for i in range(max(1,r)):
            t=i/max(1,r)*6.283;cx,cy=x['x']+r*math.cos(t),x['y']+r*math.sin(t);b=box(cx-14,cy-10,cx+14,cy+10)
            if not any(b.intersects(ocup[k]) for k in T.query(b)):ok=(round(cx,1),round(cy,1));break
        if ok:break
    cx,cy=ok;q=[[cx+14,cy-10],[cx+14,cy+10],[cx-14,cy+10],[cx-14,cy-10]]
    d['areas'].append(dict(x,x=cx,y=cy,p=q));d['places']=[p for p in d['places'] if p['n']!=x['n']]+[{'n':x['n'],'x':cx,'y':cy,'k':''}]
    print(x['n'],'repuesto a',round(math.dist((cx,cy),(x['x'],x['y']))*.025,1),'km')
json.dump(d,open('data5.json','w'),ensure_ascii=False,separators=(',',':'))
