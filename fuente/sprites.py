# emblemas dibujados segun las imagenes de la enciclopedia; salen como lm.js (webp en base64)
import math,random,base64,io,json,cairocffi as cairo
from shapely.geometry import Polygon
from shapely import affinity
from PIL import Image
R=random.Random(7);U=1/25
def shade(h,f):return '#%02x%02x%02x'%tuple(min(255,int(int(h[i:i+2],16)*f)) for i in(1,3,5))
def col(h,a=1):c.set_source_rgba(*(int(h[i:i+2],16)/255 for i in(1,3,5)),a)
def path(p):
    c.move_to(*p[0])
    for q in p[1:]:c.line_to(*q)
    c.close_path()
def geo(g,fill,line=None,lw=.05,a=1):
    for p in getattr(g,'geoms',[g]):
        c.new_path();path(list(p.exterior.coords));col(fill,a);c.fill()
def tree(x,y,r=.14):
    c.arc(x+.06,y+.06,r,0,7);col('#000000',.15);c.fill();c.arc(x,y,r,0,7);col(R.choice(['#6d9c55','#5b8a4a','#7aa862']));c.fill()
src=open('komit.py').read().replace("def T(x,y):\n    a=math.radians(-9);return (CX+x*math.cos(a)-y*math.sin(a),CY+x*math.sin(a)+y*math.cos(a))","def T(x,y):return (x,y)")
obj=[];parque=None;VX,VY=-.22,-.55
def lienzo(y0,y1):
    global su,c
    S=64;su=cairo.ImageSurface(cairo.FORMAT_ARGB32,int(11*S),int((y1-y0)*S));c=cairo.Context(su)
    c.scale(S,S);c.translate(5.5,-y0);c.set_line_join(1);c.set_line_cap(1)
out={}
def guarda(n):
    b=io.BytesIO();su.write_to_png(b);b.seek(0);o=io.BytesIO()
    Image.open(b).save(o,'WEBP',quality=82,method=6);out[n]='data:image/webp;base64,'+base64.b64encode(o.getvalue()).decode()
    su.write_to_png('lm_'+n.split()[-1]+'.png');print(n,len(out[n])//1000,'KB')
exec(src.replace("obj.append((1e9,parque,0,sede,(0,0)))",""));lienzo(-5.8,5.8);sede();guarda('Comité Interestatal')
dou=open('douttin.py').read().replace("exec(open('komit.py').read().split('def sede():')[0])","").replace("obj.append((1e9,parque,0,sede,(0,0)))","")
VX,VY=-.22,-.55;exec(dou);lienzo(-4.6,4.4);sede();guarda('Casa Douttin')
exec(open('nats.py').read());lienzo(-4.2,4.4);banco();guarda('Natsionbank')
open('lm.js','w').write('const LMS='+json.dumps(out,ensure_ascii=False)+';\n')
