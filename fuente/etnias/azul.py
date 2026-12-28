# mancha azul (Gotales) del mapa de dispersion del usuario, llevada a lon/lat
import cv2,json,numpy as np
im=cv2.imread('dispersion.png',cv2.IMREAD_UNCHANGED)
if im.shape[2]==4:
    a=im[:,:,3:]/255.0;im=(im[:,:,:3]*a+255*(1-a)).astype(np.uint8)
b,g,r=[im[:,:,i].astype(int) for i in range(3)]
al=np.clip((b-r)/150,0,1);m=((b-r>35)&(b-g>30)&(b>90))
al=np.where(m,al,0).astype(np.float32)
al=cv2.morphologyEx(al,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))
al=cv2.GaussianBlur(al,(15,15),0)
np.save('azul.npy',al)
px=lambda lon,lat:(590+(lon+94.62)*60,1033-(lat-36.5)*76)
# comprobacion: contorno real de Misuri sobre la imagen
f=next(f for f in json.load(open('/home/claude/dl/adm1.geojson'))['features'] if f['properties'].get('iso_3166_2')=='US-MO')['geometry']
for q in (f['coordinates'] if f['type']=='MultiPolygon' else [f['coordinates']]):
    cv2.polylines(im,[np.int32([px(x,y) for x,y in q[0]])],True,(0,160,255),3)
cv2.imwrite('ajuste.png',im[600:1090,420:940])
