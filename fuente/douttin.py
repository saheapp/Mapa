# Sede de la casa Douttin (según img/102459.jpg de la enciclopedia), en tono neutro
exec(open('komit.py').read().split('def sede():')[0])
PIZ,PIE,PIED='#8f8e93','#e6e3dc','#f6f4ee'
def F(y):return lambda x,z:up(T(x,y),z)
def arco(q,x,w,z0,zi,k,line=PIED,lw=.03):
    pts=[q(x-w/2,z0),q(x+w/2,z0),q(x+w/2,zi)]+[q(x+w/2*math.cos(t*math.pi/10),zi+w*25*.5*math.sin(t*math.pi/10)*.9) for t in range(1,10)]+[q(x-w/2,zi)]
    fill(pts,k,line,lw)
def ln(a,b,k,w):c.move_to(*a);c.line_to(*b);col(k);c.set_line_width(w);c.stroke()
def fachada(x0,x1,y,n):
    q=F(y);p=(x1-x0)/n
    fill([q(x0,0),q(x1,0),q(x1,19),q(x0,19)],'#ece9e2','#8d897e',.015)
    for i in range(n):
        x=x0+p*(i+.5)
        arco(q,x,p*.66,0,4,'#6f6e75')
        for z in (8,13.4):
            fill([q(x-p*.2,z),q(x+p*.2,z),q(x+p*.2,z+3.7),q(x-p*.2,z+3.7)],'#77767d',PIED,.025)
            ln(q(x,z),q(x,z+3.7),PIED,.012)
        ln(q(x-p*.3,8),q(x+p*.3,8),'#55545b',.04)
    for i in range(n+1):
        x=x0+p*i
        ln(q(x,7),q(x,18),'#b3afa4',.085);ln(q(x,7),q(x,18),PIED,.05)
    for z,w in ((6.6,.07),(12.4,.03),(18.4,.08),(19,.05)):ln(q(x0,z),q(x1,z),'#a5a196',w+.02);ln(q(x0,z),q(x1,z),PIED,w)
def tronco(x0,y0,x1,y1,z0,z1,ix,iy,k=PIZ):
    a=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];b=[(x0+ix,y0+iy),(x1-ix,y0+iy),(x1-ix,y1-iy),(x0+ix,y1-iy)]
    for i,f in ((1,.86),(2,1.0)):
        fill([up(T(*a[i]),z0),up(T(*a[(i+1)%4]),z0),up(T(*b[(i+1)%4]),z1),up(T(*b[i]),z1)],shade(k,f),'#6c6b71',.015)
    fill([up(T(*p),z1) for p in b],shade(k,1.1),'#6c6b71',.015)
def buhardilla(x,y,z,s=1.0):
    q=F(y);w=.2*s
    fill([q(x-w,z),q(x+w,z),q(x+w,z+3.2*s),q(x,z+4.6*s),q(x-w,z+3.2*s)],PIED,'#8d897e',.02)
    arco(q,x,w*1.1,z+.5*s,z+2*s,'#6f6e75',None)
def chimenea(x,y,z0,z1):
    prisma(rect(x-.09,y-.09,x+.09,y+.09),z0,z1,'#c9c6bd');prisma(rect(x-.12,y-.12,x+.12,y+.12),z1,z1+1,PIED)
def sede():
    global VX,VY
    VX,VY=-.14,-1.75
    poly(rect(-5.3,-3.3,5.3,4.1),'#e6e3db','#bdb8ac',.03)
    for k in range(1,9):
        a,b=T(-5.3,.5+k*.4),T(5.3,.5+k*.4);ln(a,b,'#dcd9d0',.02)
    for x in [i*.55 for i in range(-9,10)]:tree(*T(x,-2.9),.2)
    a=Polygon([T(*p) for p in rect(-4.7,-.8,4.7,1.1)])
    geo(a.union(affinity.translate(a,.6,.35)).convex_hull,'#20243a',a=.11)
    for x0,x1 in ((-4.7,-1.45),(1.45,4.7)):
        prisma(rect(x0,-.55,x1,.6),0,19,pisos=3,paso=.45)
        fachada(x0,x1,.6,6)
        chimenea(x0+.25,-.35,19,32);chimenea(x1-.25,-.35,19,32)
        tronco(x0,-.55,x1,.6,19.2,28,.2,.34)
        p=(x1-x0)/6
        for i in (0,1,2,3,4,5):
            buhardilla(x0+p*(i+.5),.6,19.3,1.15 if i in(1,4) else .9)
        for i in (1,3,5):buhardilla(x0+p*i,.38,23,.55)
        chimenea(x0+.3,.05,26,34);chimenea(x1-.3,.05,26,34)
    # pabellón central
    prisma(rect(-1.45,-.8,1.45,1.0),0,22,pisos=3,paso=.45)
    q=F(1.0)
    fill([q(-1.45,0),q(1.45,0),q(1.45,22),q(-1.45,22)],'#eeebe4','#8d897e',.02)
    for z in (2,4,6):ln(q(-1.45,z),q(1.45,z),'#c3bfb4',.02)
    arco(q,0,1.0,0,6.5,'#eeebe4','#a5a196',.04);arco(q,0,.78,0,6,'#55545b')
    for sx in (-1,1):
        fill([q(sx*.95-.16,0),q(sx*.95+.16,0),q(sx*.95+.16,5),q(sx*.95-.16,5)],'#6f6e75',PIED,.03)
        arco(q,sx*.95,.36,9,13,'#c9c5bb');estatua(sx*.95,1.02,9.3,.75)
        for x in (sx*.62,sx*1.3):
            ln(q(x,8),q(x,19),'#a5a196',.11);ln(q(x,8),q(x,19),PIED,.07)
    fill([q(-.45,9),q(.45,9),q(.45,18),q(-.45,18)],'#77767d',PIED,.045)
    for x in (-.15,.15):ln(q(x,9),q(x,18),PIED,.018)
    for z in (12,15):ln(q(-.45,z),q(.45,z),PIED,.018)
    prisma(rect(-.75,1.0,.75,1.18),7.6,8.3,PIED)
    for i in range(13):ln(F(1.18)(-.72+i*.12,8.3),F(1.18)(-.72+i*.12,9.8),'#a29e93',.025)
    ln(F(1.18)(-.75,9.8),F(1.18)(.75,9.8),PIED,.05)
    prisma(rect(-1.55,-.85,1.55,1.08),19,21,PIED)
    # cúpula de base cuadrada y coronamiento
    N=7
    for i in range(N):
        t0,t1=i/N*1.35,(i+1)/N*1.35
        w0,w1=1.35*math.cos(t0),1.35*math.cos(t1)
        tronco(-w0,.05-w0*.55,w0,.05+w0*.55,22+21*math.sin(t0),22+21*math.sin(t1),w0-w1,(w0-w1)*.55,shade(PIZ,.95+i*.015))
    for sx in (-1,1):
        for z,d in ((28,1.13),(35,.82)):
            px,py=F(.05+d*.5)(sx*d*.55,z);c.arc(px,py,.09,0,7);col(PIED);c.fill_preserve();col('#6c6b71');c.set_line_width(.025);c.stroke()
    prisma(circ(0,.05,.34,8),42.5,47,PIED,pisos=1,paso=.2)
    px,py=up(T(0,.39),45);c.arc(px,py,.14,0,7);col('#ffffff');c.fill_preserve();col('#55545b');c.set_line_width(.03);c.stroke()
    ln((px,py),(px,py-.09),'#55545b',.025);ln((px,py),(px+.06,py),'#55545b',.025)
    cupula(0,.05,.32,47,5,8,'#b9b6ae')
    prisma(circ(0,.05,.12,8),51.5,56,PIED)
    cupula(0,.05,.12,56,2.5,6,'#b9b6ae');estatua(0,.05,58,1.1)
    # frontón delantero sobre el pabellón
    for sx in (-1,1):chimenea(sx*1.25,.55,21,35)
    fill([q(-.85,21),q(.85,21),q(.85,27),q(-.85,27)],'#eeebe4','#8d897e',.02)
    for x in (-.45,0,.45):fill([q(x-.12,22),q(x+.12,22),q(x+.12,25.8),q(x-.12,25.8)],'#77767d',PIED,.025)
    fill([q(-1.0,27),q(1.0,27),q(0,33.5)],PIED,'#8d897e',.03)
    fill([q(-.7,27.7),q(.7,27.7),q(0,32)],'#d5d1c8','#a5a196',.015)
    estatua(0,1.0,33.5,1.2);estatua(-1.0,1.0,27,.7);estatua(1.0,1.0,27,.7)
    # plaza
    for sx in (-1,1):
        for x in (2.1,3.4,4.7):
            tx,ty=T(sx*x,2.1);ln((tx,ty),(tx-.04,ty-.3),'#6f6a5e',.07);tree(tx-.05,ty-.45,.3)
        for x in (1.0,2.75,4.05):
            tx,ty=T(sx*x,3.2);ln((tx,ty),(tx-.08,ty-.75),'#55545b',.05);c.arc(tx-.08,ty-.78,.08,0,7);col('#55545b');c.fill()
    for i in range(-10,11):
        tx,ty=T(i*.45,3.85);ln((tx,ty),(tx,ty-.14),'#6f6e75',.07)
obj.append((1e9,parque,0,sede,(0,0)))
