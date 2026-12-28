import numpy as np,cv2,json
from PIL import Image
from scipy import ndimage
a=Image.open('/mnt/user-data/uploads/86d5dd91-image.png').convert('RGBA');bg=Image.new('RGBA',a.size,'white');bg.alpha_composite(a)
a=np.array(bg.convert('RGB'))
x0,y0=480,680;S=4
c=cv2.resize(a[y0:1075,x0:1000],None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC).astype(int)
r,g,b=c[...,0],c[...,1],c[...,2]
dark=(c.sum(2)<400)&(r<150)
pink=(r>90)&(g<130)&(r-g>50)&~dark
thick=ndimage.binary_opening(dark,np.ones((11,11)))
sl,_=ndimage.label(~ndimage.binary_dilation(thick,iterations=3))
st=sl[(860-y0)*S,(700-x0)*S]
# estado = componente que contiene el centro
EST=ndimage.binary_fill_holes(ndimage.binary_dilation(sl==st,iterations=8))
def comps(lines,mi):
    l,n=ndimage.label(EST&~ndimage.binary_dilation(lines,iterations=2))
    out=[i for i,s in enumerate(np.bincount(l.ravel())) if i and s>mi]
    return l,out
ld,D=comps(dark,3000);lr,R=comps(dark|pink,1500)
print('estado px',EST.sum()//16,'distritos',len(D),'regiones',len(R))
def col(l,ids,f):
    img=np.full(c.shape,255,np.uint8);P=[(230,159,0),(86,180,233),(0,158,115),(240,228,66),(0,114,178),(213,94,0),(204,121,167),(150,150,150)]
    for k,i in enumerate(ids):
        img[l==i]=P[k%8]
    img[dark]=0
    for k,i in enumerate(ids):
        ys,xs=np.nonzero(l==i);cv2.putText(img,str(k),(int(np.median(xs))-15,int(np.median(ys))),0,1.6,(0,0,0),3)
    cv2.imwrite(f,cv2.resize(img[...,::-1],None,fx=.5,fy=.5))
col(ld,D,'d.png');col(lr,R,'r.png')
np.savez_compressed('seg.npz',ld=ld,D=np.array(D),lr=lr,R=np.array(R),EST=EST)
