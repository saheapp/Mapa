# traza propia de los poblados etnicos (usuario, 28.12): nada de la cuadricula de las urbes
import math,random,re
from shapely.geometry import LineString,Point
def _capa(d,k):return d.setdefault(k,[])
def _r(x,y,w,h,a):
    c,s=math.cos(a),math.sin(a)
    return [[round(x+u*c-v*s,1),round(y+u*s+v*c,1)] for u,v in ((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))]
def _ov(x,y,rx,ry,a,n=14,R=None):
    c,s=math.cos(a),math.sin(a);out=[]
    for i in range(n):
        t=2*math.pi*i/n;m=1+(R.uniform(-.1,.1) if R else 0)
        u,v=rx*m*math.cos(t),ry*m*math.sin(t);out.append([round(x+u*c-v*s,1),round(y+u*s+v*c,1)])
    return out
def _bil(q,s,t):
    a=[q[0][k]+(q[1][k]-q[0][k])*s for k in (0,1)];b=[q[3][k]+(q[2][k]-q[3][k])*s for k in (0,1)]
    return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
def _q(q):return [[round(x,1),round(y,1)] for x,y in q]
TIPOS_G=('radial','anillos','lineal','abanico','racimos')
def gotales(d,x,y,R,esc=1.0):
    # enciclopedia: plaza extensa con mercado, rodeada de los edificios del poder; detras, casa del lider y escuela
    C,S=_capa(d,'casas'),_capa(d,'sendas')
    tipo=R.choice(TIPOS_G)
    g=R.uniform(0,6.28);rx=R.uniform(3.8,6.2)*esc;ry=rx*(R.uniform(.45,.6) if tipo=='lineal' else R.uniform(.68,1))
    C.append([_ov(x,y,rx,ry,g,R.choice([4,6,8,14,14]) if tipo!='lineal' else 14,R),'pl'])
    def borde(t,k):
        u,v=(rx+k)*math.cos(t),(ry+k)*math.sin(t);return x+u*math.cos(g)-v*math.sin(g),y+u*math.sin(g)+v*math.cos(g)
    for i in range(12):
        t=2*math.pi*(i+.5)/12;px,py=borde(t,1.5*esc)
        C.append([_r(px,py,R.uniform(1.2,1.8)*esc,R.uniform(1.6,2.2)*esc,math.atan2(py-y,px-x)),'po'])
    t0=R.uniform(0,6.28);puestas_li=[]
    for dt,w,h in ((-.17,2.6,2.0),(.3,3.6,2.3)):
        px,py=borde(t0+dt,5*esc);C.append([_r(px,py,w*esc,h*esc,math.atan2(py-y,px-x)+1.57),'li']);puestas_li.append((px,py,(w+1.6)/2*esc+.6))
    puestas=[(x,y,rx+4*esc)]+puestas_li
    cauces=[LineString(c) for r in re.findall(r'M[^M]+',d['nat']['stream']) for c in [[tuple(map(float,q.split())) for q in r.strip('MZ ').split('L')]]
            if len(c)>1 and min(math.dist((x,y),p) for p in c)<120]
    def casa(cx,cy,a):
        if any(math.dist((cx,cy),(u,v))<r for u,v,r in puestas):return
        if any(l.distance(Point(cx,cy))<1.8 for l in cauces):return
        puestas.append((cx,cy,R.uniform(1.8,2.3)*esc))
        C.append([_r(cx,cy,R.uniform(1.0,2.3)*esc,R.uniform(.7,1.4)*esc,a+R.uniform(-.25,.25)),'ca'])
        if R.random()<.2:C.insert(0,[_ov(cx+R.uniform(-2.4,2.4)*esc,cy+R.uniform(-2.4,2.4)*esc,1.3*esc,1.0*esc,a,9,R),'hu'])
    def senda(px,py,a,pasos,cur,salto=2.3,hueco=.45,ramas=0):
        pts=[[round(px,1),round(py,1)]]
        for n in range(pasos):
            a+=cur+R.uniform(-.14,.14);px+=salto*esc*math.cos(a);py+=salto*esc*math.sin(a);pts.append([round(px,1),round(py,1)])
            for lado in (-1,1):
                if R.random()<hueco:continue
                o=R.uniform(1.4,2.8)*esc;casa(px-lado*o*math.sin(a),py+lado*o*math.cos(a),a)
            if ramas and n>1 and R.random()<ramas:senda(px,py,a+R.choice([-1,1])*R.uniform(.9,1.6),R.randint(2,5),R.uniform(-.12,.12))
        S.append([pts,.7]);return pts
    def desde(t):px,py=borde(t,.2);return px,py
    if tipo=='radial':
        n=R.randint(3,7);a0=R.uniform(0,6.28)
        for k in range(n):
            a=a0+2*math.pi*k/n+R.uniform(-.35,.35);senda(*desde(a-g),a,R.randint(4,11),R.uniform(-.09,.09))
    elif tipo=='anillos':
        for j,rad in enumerate([rx+5*esc]+([rx+10*esc] if R.random()<.65 else [])):
            a0=R.uniform(0,6.28);arco=R.uniform(3.6,6.28);n=int(arco*rad/(2.4*esc));m=R.uniform(.75,1)
            pts=[]
            for i in range(n+1):
                t=a0+arco*i/n;r_=rad*(1+R.uniform(-.05,.05));u,v=r_*math.cos(t),r_*m*math.sin(t)
                px,py=x+u*math.cos(g)-v*math.sin(g),y+u*math.sin(g)+v*math.cos(g);pts.append([round(px,1),round(py,1)])
                for lado in (-1,1):
                    if R.random()<.4:continue
                    f=1+lado*1.9*esc/rad;casa(x+(px-x)*f,y+(py-y)*f,math.atan2(py-y,px-x)+1.57)
            S.append([pts,.7])
        for k in range(R.randint(2,4)):
            t=R.uniform(0,6.28);px,py=desde(t);senda(px,py,math.atan2(py-y,px-x),R.randint(3,6),0,2.3,.85)
    elif tipo=='lineal':
        for a in (g,g+math.pi):
            cur=R.uniform(-.05,.05);p=senda(*desde(a-g),a,R.randint(8,14),cur,2.3,.25,.18)
    elif tipo=='abanico':
        base=R.uniform(0,6.28);n=R.randint(3,5)
        for k in range(n):
            a=base+(k-(n-1)/2)*R.uniform(.4,.6);senda(*desde(a-g),a,R.randint(5,12),R.uniform(-.06,.06),2.3,.4,.12)
    else:   # racimos: grupos de casas separados, unidos a la plaza por veredas
        a0=R.uniform(0,6.28);n=R.randint(3,5)
        for k in range(n):
            a=a0+2*math.pi*k/n+R.uniform(-.4,.4);q=R.uniform(12,21)*esc;cx,cy=x+q*math.cos(a),y+q*math.sin(a)
            px,py=desde(a-g);mx,my=(px+cx)/2+R.uniform(-3,3),(py+cy)/2+R.uniform(-3,3)
            S.append([[[round(px,1),round(py,1)],[round(mx,1),round(my,1)],[round(cx,1),round(cy,1)]],.6])
            for _ in range(R.randint(4,11)):
                t=R.uniform(0,6.28);r_=R.uniform(1,5)*esc;casa(cx+r_*math.cos(t),cy+r_*math.sin(t),t+1.57)
    if R.random()<.55:   # corrales de caballos en las afueras
        for _ in range(R.randint(1,3)):
            a=R.uniform(0,6.28);q=R.uniform(17,23)*esc;cx,cy=x+q*math.cos(a),y+q*math.sin(a)
            if any(math.dist((cx,cy),(u,v))<r+2 for u,v,r in puestas):continue
            puestas.append((cx,cy,4*esc));C.append([_ov(cx,cy,R.uniform(2.6,4)*esc,R.uniform(1.8,2.8)*esc,R.uniform(0,3),11,R),'co'])
TIPOS_C=('cuadra','irregular','anillos','paseo','curva')
def cronts(d,x,y,R,tipo):
    # enciclopedia: colonias-ciudad; plaza con monumento y teatro, banos de vapor
    C,S=_capa(d,'casas'),_capa(d,'sendas')
    g=R.uniform(0,6.28);c,s=math.cos(g),math.sin(g)
    P=lambda u,v:(x+u*c-v*s,y+u*s+v*c)
    manz=[]   # cada manzana: 4 esquinas (ya en el plano)
    if tipo=='anillos':
        r=[4.2,9.6,15.4,20.8];n=R.choice([6,7,8])
        for k in range(len(r)-1):
            m=n*(1 if k==0 else 2)
            for i in range(m):
                if k==2 and R.random()<.4:continue
                a,b=2*math.pi*i/m,2*math.pi*(i+1)/m
                manz.append([P(r[k]*math.cos(a),r[k]*math.sin(a)),P(r[k]*math.cos(b),r[k]*math.sin(b)),P(r[k+1]*math.cos(b),r[k+1]*math.sin(b)),P(r[k+1]*math.cos(a),r[k+1]*math.sin(a))])
        plaza=_ov(x,y,4.0,4.0,g,n)
    else:
        def ejes(n):
            v=[0]
            for _ in range(n):v.append(v[-1]+(5.8 if tipo=='cuadra' else R.uniform(4.2,8.2)))
            m=v[n//2]+(v[n//2+1]-v[n//2])/2;return [q-m for q in v]
        nx,ny={'cuadra':(5,5),'irregular':(R.choice([5,6]),R.choice([4,5])),'paseo':(R.choice([9,11]),3),'curva':(7,5)}[tipo]
        U,V=ejes(nx),ejes(ny);j_={}
        def nodo(i,j):
            if (i,j) not in j_:
                u,v=U[i],V[j]
                if tipo=='irregular':u+=R.uniform(-1.5,1.5);v+=R.uniform(-1.5,1.5)
                if tipo=='paseo':v+=5.0*math.sin(u/13)
                if tipo=='curva':
                    rad=30;a=u/rad;u,v=(rad+v)*math.sin(a),(rad+v)*math.cos(a)-rad
                j_[(i,j)]=P(u,v)
            return j_[(i,j)]
        cx,cy=nx//2,ny//2
        for i in range(nx):
            for j in range(ny):
                if (i,j)!=(cx,cy) and ((i-cx)/(nx/2+.3))**2+((j-cy)/(ny/2+.3))**2+R.uniform(-.3,.3)>=1:continue
                if tipo=='irregular' and (i,j)!=(cx,cy) and R.random()<.08:continue
                q=[nodo(i,j),nodo(i+1,j),nodo(i+1,j+1),nodo(i,j+1)]
                if (i,j)==(cx,cy):plaza=_q([_bil(q,a,b) for a,b in ((.1,.1),(.9,.1),(.9,.9),(.1,.9))])
                else:manz.append(q)
        manz.insert(0,None)
    C.append([_q(plaza),'pl']);C.append([_ov(x,y,.55,.55,0,8),'mo'])
    manz=[q for q in manz if q]
    cerca=sorted(range(len(manz)),key=lambda i:math.dist((x,y),_bil(manz[i],.5,.5)))
    teatro=R.choice(cerca[:4]);banos=R.choice(cerca[len(cerca)//3:])
    calles=[]
    for n_,q in enumerate(manz):
        calles+=[(q[k],q[(k+1)%4]) for k in range(4)]
        if n_==teatro:C.append([_q([_bil(q,a,b) for a,b in ((.2,.25),(.8,.25),(.8,.75),(.2,.75))]),'li']);continue
        if n_==banos:
            mx,my=_bil(q,.5,.5);C.append([_ov(mx,my,1.7,1.7,0,10),'li']);continue
        for k in range(4):   # casas en torno a un patio, con huecos
            a,b=q[k],q[(k+1)%4];L=math.dist(a,b)
            if L<2.4:continue
            ang=math.atan2(b[1]-a[1],b[0]-a[0]);n=max(1,int((L-1.6)/1.3));mx,my=_bil(q,.5,.5)
            for h in range(n):
                if R.random()<.16:continue
                t=(.8+(L-1.6)*(h+.5)/n)/L;px,py=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
                dd=math.dist((px,py),(mx,my)) or 1;f=min(.45,1.05/dd);px+=(mx-px)*f;py+=(my-py)*f
                C.append([_r(px,py,max(.6,(L-1.6)/n-.25),R.uniform(.7,1.05),ang),'cr'])
    vistas=set()
    for a,b in calles:
        k=tuple(sorted([(round(a[0]),round(a[1])),(round(b[0]),round(b[1]))]))
        if k in vistas:continue
        vistas.add(k);S.append([_q([a,b]),.8])
    return _q([p for seg in calles for p in seg])
