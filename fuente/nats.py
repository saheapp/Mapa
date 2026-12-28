# Natsionbank (img/55.jpg): palacio de tres plantas, pabellones laterales, columnas, balaustrada y estatuas
def banco():
    global VX,VY
    VX,VY=-.14,-1.6
    poly(rect(-5.3,-3.4,5.3,4.2),'#e6e3db','#bdb8ac',.03)
    for x in [i*.55 for i in range(-9,10)]:tree(*T(x,-3.0),.2)
    a=Polygon([T(*p) for p in rect(-4.4,-.8,4.4,1.1)]);geo(a.union(affinity.translate(a,.6,.35)).convex_hull,'#20243a',a=.11)
    F_=lambda y:lambda x,z:up(T(x,y),z)
    def ln(a,b,k,w):c.move_to(*a);c.line_to(*b);col(k);c.set_line_width(w);c.stroke()
    def vano(q,x,w,z0,z1,arco_=True,k='#77767d'):
        pts=[q(x-w,z0),q(x+w,z0),q(x+w,z1)]
        if arco_:pts+=[q(x+w*math.cos(t*math.pi/8),z1+w*14*math.sin(t*math.pi/8)) for t in range(1,8)]
        fill(pts+[q(x-w,z1)],k,'#f6f4ee',.03)
    def cuerpo(x0,x1,y0,y1,alto,vanos,colu):
        prisma(rect(x0,y0,x1,y1),0,alto,pisos=3,paso=.45)
        q=F_(y1);p=(x1-x0)/vanos
        fill([q(x0,0),q(x1,0),q(x1,alto),q(x0,alto)],'#ece9e2','#8d897e',.015)
        for i in range(vanos):
            x=x0+p*(i+.5)
            vano(q,x,p*.25,0,4.2,False,'#6f6e75');vano(q,x,p*.24,7.5,11.5);vano(q,x,p*.2,15,18,False)
        if colu:
            for i in range(vanos+1):
                x=x0+p*i;ln(q(x,6.6),q(x,14),'#b3afa4',.11);ln(q(x,6.6),q(x,14),'#f6f4ee',.07)
        for z,w in ((6,.1),(14.2,.08),(alto,.11)):ln(q(x0,z),q(x1,z),'#a5a196',w+.02);ln(q(x0,z),q(x1,z),'#f6f4ee',w)
        balaustre(x0+.05,y0+.05,x1-.05,y1-.02,alto)
    for x0,x1 in ((-3.0,-.1),(.1,3.0)):cuerpo(x0,x1,-.6,.55,20,5,True)
    cuerpo(-.35,.35,-.6,.62,20,1,True)
    for sx in (-1,1):
        x0,x1=sorted((sx*2.9,sx*4.4));cuerpo(x0,x1,-.75,.9,21,2,True)
        prisma(rect(x0+.3,-.5,x1-.3,.65),21,27,'#d9d6cf',pisos=1,paso=.3)
        prisma(rect(x0+.22,-.56,x1-.22,.72),27,28.5,'#f4f2ec')
        for x in (x0+.1,x1-.1):estatua(x,.88,22.6,.7)
        estatua((x0+x1)/2,.65,28.5,1.0)
    for x in [-2.4,-1.2,0,1.2,2.4]:estatua(x,.55,21.6,.55)
    q=F_(.62)
    for sx in (-1,0,1):fill([q(sx*.85-.24,0),q(sx*.85+.24,0),q(sx*.85+.24,4.6),q(sx*.85,5.4),q(sx*.85-.24,4.6)],'#55545b','#f6f4ee',.04)
    for x in [-4.2+i*.7 for i in range(13)]:
        tx,ty=T(x,2.0);ln((tx,ty),(tx,ty-.7),'#55545b',.05);c.arc(tx,ty-.74,.08,0,7);col('#55545b');c.fill()
    for x in [i*.55 for i in range(-9,10)]:tree(*T(x,3.6),.2)
