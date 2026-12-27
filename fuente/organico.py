# expansion irregular de las manchas urbanas (usuario, 27.12): calles planeadas, crecimiento disparejo
# crece celda a celda desde el nucleo: mas facil junto a vias, mas dificil sobre bosque y agua
import heapq,math,random,numpy as np,cv2
from shapely.geometry import Polygon,MultiPolygon
from shapely.ops import unary_union

def _ruido(w,h,paso,rng):
    a=rng.rand(max(2,h//paso)+2,max(2,w//paso)+2).astype(np.float32)
    return cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)

def crecer(semilla,objetivo,vias,WM,FM,org,seed,veto=None,limite=None,s=4.0):
    """semilla: poligono ya urbanizado; objetivo: area final; vias: lineas que atraen;
    WM/FM: mascaras de agua y bosque con origen org; veto/limite: donde no / hasta donde"""
    rng=np.random.RandomState(seed%(2**31))
    x0,y0,x1,y1=semilla.bounds;m=max(x1-x0,y1-y0)*.9+60
    x0-=m;y0-=m;x1+=m;y1+=m;w=int((x1-x0)/s)+1;h=int((y1-y0)/s)+1
    G=lambda cs:np.array([((x-x0)/s,(y-y0)/s) for x,y in cs],np.int32)
    def raster(g):
        k=np.zeros((h,w),np.uint8)
        for p in getattr(g,'geoms',[g]):
            if p.is_empty or p.geom_type!='Polygon':continue
            cv2.fillPoly(k,[G(p.exterior.coords)],1)
            for i in p.interiors:cv2.fillPoly(k,[G(i.coords)],0)
        return k
    xs=(x0+np.arange(w)*s-org[0]).astype(np.float32);ys=(y0+np.arange(h)*s-org[1]).astype(np.float32)
    mx,my=np.meshgrid(xs,ys)
    agua=cv2.remap(WM,mx,my,cv2.INTER_NEAREST,borderValue=1);bosque=cv2.remap(FM,mx,my,cv2.INTER_NEAREST,borderValue=0)
    via=np.zeros((h,w),np.uint8)
    for l in vias:cv2.polylines(via,[G(l.coords)],False,1,1)
    base=max(math.sqrt(objetivo/math.pi),30)
    # ramales: brazos de crecimiento de largo y direccion desiguales
    cx,cy=semilla.centroid.coords[0];ang=rng.uniform(0,6.283)
    for _k in range(int(rng.randint(3,6))):
        ang+=rng.uniform(.8,2.3);x,y=cx,cy;a=ang;pts=[(x,y)]
        for _j in range(10):
            a+=rng.uniform(-.35,.35);paso=base*rng.uniform(.1,.3);x+=paso*math.cos(a);y+=paso*math.sin(a);pts.append((x,y))
        cv2.polylines(via,[G(pts)],False,1,1)
    dv=cv2.distanceTransform(1-via,cv2.DIST_L2,5)*s
    ruido=np.exp(2.3*(_ruido(w,h,max(3,int(base*.55/s)),rng)-.5)+1.5*(_ruido(w,h,max(2,int(base*.2/s)),rng)-.5))
    coste=ruido*(1-.78*np.exp(-dv/(base*.09)))
    coste[agua>0]*=14;coste[bosque>0]*=5
    bloq=np.zeros((h,w),bool)
    if veto is not None:bloq|=raster(veto)>0
    if limite is not None:bloq|=raster(limite)==0
    sem=raster(semilla)>0
    D=np.full((h,w),np.inf);heap=[]
    for j,i in zip(*np.nonzero(sem)):D[j,i]=0;heap.append((0.0,int(j),int(i)))
    heapq.heapify(heap);tomado=sem.copy();n=int(tomado.sum());meta=int(objetivo/(s*s))
    while heap and n<meta:
        d,j,i=heapq.heappop(heap)
        if d>D[j,i]:continue
        if not tomado[j,i]:tomado[j,i]=True;n+=1
        for dj,di,l in((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.414),(-1,-1,1.414),(1,-1,1.414),(-1,1,1.414)):
            b,a=j+dj,i+di
            if 0<=b<h and 0<=a<w and not bloq[b,a]:
                nd=d+l*coste[b,a]
                if nd<D[b,a]:D[b,a]=nd;heapq.heappush(heap,(nd,b,a))
    k=np.repeat(np.repeat(tomado.astype(np.uint8),3,0),3,1)
    k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    cs,_=cv2.findContours(k,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    ps=[]
    for c in cs:
        c=cv2.approxPolyDP(c,2.2,True)[:,0]
        if len(c)>3:ps.append(Polygon([(x0+(a/3-.33)*s,y0+(b/3-.33)*s) for a,b in c]).buffer(0))
    g=unary_union(ps+[semilla]).buffer(2).buffer(-2)
    if veto is not None:g=g.difference(veto)
    g=max(getattr(g,'geoms',[g]),key=lambda p:p.area)
    return Polygon(g.exterior).simplify(.8)
