# Sede del Comité Interestatal (según img/5.jpg de la enciclopedia), en tono neutro
def T(x,y):
    a=math.radians(-9);return (CX+x*math.cos(a)-y*math.sin(a),CY+x*math.sin(a)+y*math.cos(a))
def up(p,z):return (p[0]+VX*z*U,p[1]+VY*z*U)
def fill(pts,k,line=None,lw=.02,a=1):
    path(pts);col(k,a)
    if line:c.fill_preserve();col(line);c.set_line_width(lw);c.stroke()
    else:c.fill()
def poly(cs,k,line=None,lw=.02):fill([T(*p) for p in cs],k,line,lw)
def rect(x0,y0,x1,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def circ(x,y,r,n=40):return [(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def caras(cs):
    P=[T(*p) for p in cs]
    A=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1]))
    if A<0:P=P[::-1]
    out=[]
    for a,b in zip(P,P[1:]+P[:1]):
        dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy)
        if L<1e-6:continue
        n=(dy/L,-dx/L)
        if n[0]*-VX+n[1]*-VY>.001:out.append(((a[0]+b[0])*-VX+(a[1]+b[1])*-VY,a,b,L,n))
    return sorted(out)
def prisma(cs,z0,z1,techo='#e9e7e2',pisos=0,arco=True,paso=.36,linea='#8d897e'):
    for _,a,b,L,n in caras(cs):
        f=.80+.22*max(0,n[1])
        def q(s,z):return up((a[0]+(b[0]-a[0])*s/L,a[1]+(b[1]-a[1])*s/L),z)
        fill([q(0,z0),q(L,z0),q(L,z1),q(0,z1)],shade('#e6e3dc',f),linea,.012)
        if pisos and L>.4:
            m=max(1,int(L/paso));p=L/m;h=(z1-z0)/pisos
            for k in range(pisos):
                zb=z0+k*h
                fill([q(0,zb+h*.93),q(L,zb+h*.93),q(L,zb+h),q(0,zb+h)],shade('#f4f2ec',f))
                for i in range(m):
                    s=i*p+p*.27;w=p*.46
                    pts=[q(s,zb+h*.18),q(s+w,zb+h*.18),q(s+w,zb+h*.66)]
                    if arco:pts+=[q(s+w/2+w/2*math.cos(t*math.pi/8),zb+h*(.66+.17*math.sin(t*math.pi/8))) for t in range(1,8)]
                    pts+=[q(s,zb+h*.66)]
                    fill(pts,'#77767d','#f7f5f0',.014)
                    if i:fill([q(i*p-.025,zb),q(i*p+.025,zb),q(i*p+.025,zb+h*.93),q(i*p-.025,zb+h*.93)],'#f7f5f0')
    fill([up(T(*p),z1) for p in cs],techo,linea,.016)
def balaustre(x0,y0,x1,y1,z):
    pts=rect(x0,y0,x1,y1)
    for a,b in zip(pts,pts[1:]+pts[:1]):
        n=int(math.dist(a,b)/.14)
        for i in range(n+1):
            p=T(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n);c.move_to(*up(p,z));c.line_to(*up(p,z+1.6));col('#a29e93');c.set_line_width(.022);c.stroke()
        c.move_to(*up(T(*a),z+1.6));c.line_to(*up(T(*b),z+1.6));col('#f4f2ec');c.set_line_width(.05);c.stroke()
def columna(x,y,z0,z1,r=.075):
    prisma(circ(x,y,r*1.35,10),z0,z0+1,'#f4f2ec')
    prisma(circ(x,y,r,12),z0+1,z1-1,'#f4f2ec',linea='#b5b1a6')
    prisma(circ(x,y,r*1.4,10),z1-1,z1,'#f4f2ec')
def estatua(x,y,z,k=1.0):
    p=up(T(x,y),z);c.save();c.translate(*p);c.scale(k,k)
    for pts in ([(-.07,0),(.07,0),(.035,-.22),(-.035,-.22)],[(-.02,-.17),(-.22,-.34),(-.04,-.25)],[(.02,-.17),(.22,-.34),(.04,-.25)]):
        fill(pts,'#8f8a7c','#6f6a5e',.012)
    c.arc(0,-.27,.045,0,7);col('#8f8a7c');c.fill();c.restore()
def cupula(x,y,r,z0,alto,costillas=16,k='#dddad3'):
    cx,cy=T(x,y)
    N=18
    for i in range(N):
        t=i/N*math.pi/2;px,py=up((cx,cy),z0+alto*math.sin(t));rr=r*math.cos(t)
        c.arc(px,py,rr,0,7);col(shade(k,.86+.14*i/N));c.fill()
    for j in range(costillas):
        a=2*math.pi*j/costillas
        if math.cos(a)*-VX+math.sin(a)*-VY<-.25:continue
        for i in range(N+1):
            t=i/N*math.pi/2;rr=r*math.cos(t);p=up((cx+rr*math.cos(a),cy+rr*math.sin(a)),z0+alto*math.sin(t))
            c.move_to(*p) if i==0 else c.line_to(*p)
        col('#a19d92');c.set_line_width(.025);c.stroke()
def fronton(x0,x1,y,z,alza):
    m=(x0+x1)/2
    for xa,k in ((x0,'#e4e1da'),(x1,'#d3cfc6')):
        fill([up(T(xa,y),z),up(T(m,y),z+alza),up(T(m,.35),z+alza),up(T(xa,.35),z)],k,'#8d897e',.02)
    fill([up(T(x0,y),z),up(T(x1,y),z),up(T((x0+x1)/2,y),z+alza)],'#eeebe4','#8d897e',.03)
    fill([up(T(x0+.25,y),z+.8),up(T(x1-.25,y),z+.8),up(T((x0+x1)/2,y),z+alza-1.6)],'#d5d1c8','#a5a196',.015)
    for i in range(1,8):
        x=x0+(x1-x0)*i/8;h=(alza-3)*(1-abs(i-4)/4.4)
        c.move_to(*up(T(x,y),z+.9));c.line_to(*up(T(x,y),z+.9+h*.8));col('#8f8a7c');c.set_line_width(.07);c.stroke()
    estatua((x0+x1)/2,y,z+alza,.8);estatua(x0,y,z,.6);estatua(x1,y,z,.6)

def sede():
    global VX,VY
    VX,VY=-.16,-1.25
    # explanada y jardines
    poly(rect(-5.3,-4.5,5.3,5.5),'#cfe0bd','#8fae78',.03)
    poly(rect(-5.0,1.2,5.0,5.2),'#e6e3db')
    poly(rect(-.55,1.2,.55,5.5),'#f1efe9','#bdb8ac',.02)
    for sx in (-1,1):
        for y0,y1 in ((1.9,3.2),(3.55,4.9)):
            x0,x1=sorted((sx*.95,sx*4.6))
            poly(rect(x0,y0,x1,y1),'#bcd6a3','#85a86f',.04)
            poly(rect(x0+.22,y0+.22,x1-.22,y1-.22),'#cfe2ba','#97b781',.02)
            mx,my=(x0+x1)/2,(y0+y1)/2
            poly(circ(mx,my,.42),'#efece5','#bdb8ac');poly(circ(mx,my,.26),'#a7cdea','#7fb0d6')
            for i in range(9):
                for yy in (y0+.11,y1-.11):tree(*T(x0+.25+i*(x1-x0-.5)/8,yy),.09)
    for x in [i*.55 for i in range(-9,10)]:tree(*T(x,-4.15),.2)
    for y in [-3.6+i*.6 for i in range(8)]:tree(*T(-4.95,y),.2);tree(*T(4.95,y),.2)
    # sombra
    for cs,h in ((rect(-4.3,-1.9,4.3,.4),22),(rect(-1.9,-2.3,1.9,1.3),30),(circ(0,-.8,1),55)):
        a=[T(*p) for p in cs];d=(h*U*.7,h*U*.4)
        g=Polygon(a).union(affinity.translate(Polygon(a),*d)).convex_hull
        geo(g,'#20243a',a=.10)
    # alas traseras y laterales
    for sx in (-1,1):
        x0,x1=sorted((sx*3.0,sx*4.0));prisma(rect(x0,-3.4,x1,-1.2),0,19,pisos=3)
    prisma(rect(-3.4,-1.7,3.4,0),0,22,pisos=3);balaustre(-3.3,-1.6,3.3,-.1,22)
    # cuerpo central
    prisma(rect(-1.75,-2.3,1.75,.35),0,27,pisos=3);balaustre(-1.65,-2.2,1.65,.25,27)
    # pabellones extremos
    for sx in (-1,1):
        x0,x1=sorted((sx*3.3,sx*4.45))
        prisma(rect(x0,-1.95,x1,.55),0,25,pisos=3,paso=.34);balaustre(x0+.08,-1.87,x1-.08,.47,25)
        prisma(rect(x0+.22,-1.5,x1-.22,.1),25,29,'#d9d6cf')
        for x in (x0+.12,x1-.12):estatua(x,.45,26.5,.55)
    for x in [-3.1,-2.55,-2.0,2.0,2.55,3.1]:estatua(x,-.05,23.5,.5)
    # tambor y cúpula
    prisma(circ(0,-.95,1.2,8),27,33,'#e0ddd6',pisos=1,arco=False,paso=.3)
    prisma(circ(0,-.95,1.0,28),33,43,'#e6e3dc')
    cx,cy=T(0,-.95)
    for i in range(20):
        a=2*math.pi*i/20
        if math.sin(a)*-VY+math.cos(a)*-VX>-.1:
            x,y=1.1*math.cos(a),-.95+1.1*math.sin(a);columna(x,y,33,43,.05)
    prisma(circ(0,-.95,1.17,32),43,45,'#eeebe4')
    prisma(circ(0,-.95,.95,32),45,48,'#e0ddd6')
    cupula(0,-.95,.93,48,17)
    prisma(circ(0,-.95,.22,12),64,69,'#eeebe4',pisos=1,paso=.12)
    cupula(0,-.95,.2,69,4,8);estatua(0,-.95,73,.9)
    # torres gemelas
    for sx in (-1,1):
        x=sx*1.85
        prisma(rect(x-.42,-.15,x+.42,.7),0,33,pisos=4,paso=.3)
        prisma(rect(x-.48,-.21,x+.48,.76),33,35,'#eeebe4')
        for dx in (-.28,.28):
            for dy in (0,.55):columna(x+dx,dy,35,43,.065)
        prisma(rect(x-.4,-.08,x+.4,.63),43,45,'#eeebe4')
        cupula(x,.27,.34,45,5,8);estatua(x,.27,50,1.35)
    # pórtico y escalinata
    for i in range(5):
        y=1.55-i*.09;w=1.65-i*.04
        prisma(rect(-w,.35,w,y),i*.8,(i+1)*.8,'#eeebe4')
    for i in range(8):columna(-1.33+i*2.66/7,1.0,4,21)
    prisma(rect(-1.48,.35,1.48,1.15),21,24,'#eeebe4')
    fronton(-1.52,1.52,1.15,24,10)
    for sx in (-1,1):
        for y in (2.0,3.4,4.8):estatua(sx*.72,y,0,.55)
obj.append((1e9,parque,0,sede,(0,0)))
