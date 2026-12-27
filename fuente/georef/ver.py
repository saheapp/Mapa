import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
c=json.load(open('georef/contornos.json'))
g=json.load(open('/home/claude/dl/adm1.geojson'))
il=next(f for f in g['features'] if f['properties'].get('iso_3166_2')=='US-IL')['geometry']
rings=[il['coordinates']] if il['type']=='Polygon' else il['coordinates'];R=max((r[0] for r in rings),key=len)
K=np.cos(np.radians(40));S=300
X=lambda lat,lon:((lon+91.9)*K*S,(42.8-lat)*S)
W,H=int(4.7*K*S),int(6.0*S)
im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im,'RGBA')
d.polygon([X(y,x) for x,y in R],fill=(238,238,234),outline=(150,150,150))
for n,col in(('orma',[(120,190,255),(90,165,240),(150,205,255),(70,140,220)]),('azul',[(255,190,90),(240,165,60),(255,210,130),(225,145,40)])):
    for q,cc in zip(c[n]['regs'],col):d.polygon([X(*p) for p in q],fill=cc+(190,),outline=(90,20,60))
    d.line([X(*p) for p in c[n]['terr']+c[n]['terr'][:1]],fill=(30,30,30),width=4)
ns={};exec(open('orma.py').read(),ns)
pub=[(ns['LAT0']+p[1]/ns['KY'],ns['LON0']+p[0]/ns['KX']) for p in ns['terr']]
d.line([X(*p) for p in pub+pub[:1]],fill=(139,0,0),width=5)
P=np.array(pub);x_=P[:,1]*K*111.32;y_=P[:,0]*111.32
print('publicado km2',int(abs(np.dot(x_,np.roll(y_,1))-np.dot(y_,np.roll(x_,1)))/2))
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
def t(p,s,sz=30):d.text(p,s,font=F(sz),fill=(20,20,30),anchor='mm',stroke_width=5,stroke_fill='white')
for n,l in(('orma','ORMA'),('azul','VORAN')):
    t(X(*np.mean(c[n]['terr'],axis=0)),l,40)
x,y=X(38.6249516,-90.1800812);d.ellipse((x-11,y-11,x+11,y+11),fill=(139,0,0),outline='white',width=3);t((x-48,y+8),'C.A.',28)
d.rectangle((24,H-130,62,H-108),outline=(139,0,0),width=5);d.text((76,H-135),'Orma publicado',font=F(28),fill=(20,20,20))
d.rectangle((24,H-80,62,H-58),outline=(30,30,30),width=4);d.text((76,H-85),'Según tu mapa',font=F(28),fill=(20,20,20))
im.save('/mnt/user-data/outputs/Orma y Voran sobre la geografia.png')
