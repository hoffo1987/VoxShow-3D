"""Una parete esterna e una interna diverse per ciascuna porta. Misure in cm."""
import math
import random

from galleria import (BLACK, BLUE, BRONZE, FABRIC, FELT, GLOW, GOLD, LIGHT, METAL, OAK,
                      PAPER, RED, TEAL, WOOD, Model, export_static, pad)
from mathutils import Vector

MESH, AMBER = "MI_Risvolto", "MI_Miele"


def rib(m,x,side,bottom,top,w,segments,color,depth=7.6):
    """Lama fresata a spessore variabile. Una faccia piana per il fissaggio a muro."""
    def section(t):
        z=bottom+(top-bottom)*t
        d=depth(t) if callable(depth) else depth
        r=min(.59,w*.15)
        u=w*.5
        points=[(-u,2.77),(u,2.77),(u,d-r),(u-.28*r,d-.25*r),(u-r,d),
                (-u+r,d),(-u+.28*r,d-.25*r),(-u,d-r)]
        return [(x+dx,side*(180-distance),z) for dx,distance in points[::-side]]
    m.loft(color,[section(j/segments) for j in range(segments+1)],False)


def relief(m,x,s,w,bottom,top,n,k,style):
    # La profondità, il passo e l'inviluppo cambiano da una porta alla successiva.
    dx=w/n
    for j in range(n):
        u=(j+.5)/n
        t=u*math.tau
        a=x+dx*(j-(n-1)*.5)
        pulse=.5+.5*math.cos(t*(1 if k%2 else 1.5)+k)
        if style==0:
            low=bottom+(.16+.14*math.sin(1.3*t+k))*(top-bottom)
            high=top-.18*(1-pulse)*(top-bottom)
            mat=WOOD if j%5 else AMBER
        elif style==1:
            low,high=bottom,top
            mat=(FABRIC,FABRIC,FELT,OAK)[(j+k)%4]
        elif style==2:
            low=bottom+.07*(1-pulse)*(top-bottom)
            high=top-(top-bottom)*.38*math.sin(t*.5)**2
            mat=TEAL if j%7 in (1,2) else WOOD
        else:
            low,high=bottom,top
            mat=OAK if j%4 else AMBER
        def depth(v):
            return 6.4+1.9*pulse+2.86*math.cos((1.1+k*.11)*math.pi*v+t*.53+k)**2
        rib(m,a,s,low,high,dx*(.82 if style!=1 else .955),13,mat,depth)


def quiet_wall(m,k):
    # Il tratto davanti a 06 e 07 rimane libero.
    # Le lamelle sono sostenute dagli assorbitori sul fondo.
    x=-185
    if k==6:
        # Sole in ceramica, orizzonte di frassino a più profondità.
        for mat,y,r,h in ((BLACK,177,73,4),(WOOD,173.1,71.8,1.52),(RED,171.7,69,2.7)):
            m.rod(mat,(x+43,y,180),(x+43,y-h,180),r,84)
        m.collar(GLOW,(x+43,171.33,180),(0,1,0),71.4,70.22,.71,96)
        for i in range(42):
            u=(i+.5)/42
            a=x-143+286*u
            z=157+34*math.cos(4.86*u+.8)+24*math.sin(6.7*u-.48)
            # Pannello di base e profilo anteriore a incastro.
            pad(m,(FABRIC,TEAL,TEAL)[i%3],a,1,(z+27)*.5,6.37,z-27,9.23,13.1,.89)
            z2=90+26*math.sin(u*5.7)+17*math.sin(u*9.1)
            pad(m,(OAK,WOOD,AMBER,WOOD)[i%4],a,1,(z2+26)*.5,6.43,z2-26,3.54,16.47,.85)
        for p in (0,1,2):
            pad(m,(WOOD,AMBER,WOOD)[p],x-82+7*p,1,224-9*p,82-17*p,3.4,4.7,6.91,1.55)
    else:
        # Falde di feltro modellate su due ventagli, con costole in frassino e tagli di luce.
        def crease(u):
            return 158+63*math.cos(4.88*u-.4)
        for j in range(34):
            u=(j+.5)/34
            a=x-142+284*u
            lo=47+47*math.sin(u*math.pi)**2
            hi=268-38*math.sin((u-.17)*math.pi)**2
            # Le coste terminano sullo stesso tracciato della luce, con due fughe
            # da 32 mm. Il punto di appoggio del bordo esterno resta fisso.
            for s,limit,slot,d in ((-1,lo,WOOD if j%5==1 else FELT,9.43),
                                   (1,hi,OAK if j%3 else AMBER,7.13)):
                z=crease(u)+s*3.2
                first=len(m.vertices)
                pad(m,slot,a,1,(limit+z)*.5,7.77,abs(limit-z),d-2.13,d,1.08)
                for p in m.vertices[first:]:
                    t=(p.x-x+142)/284
                    p.z+=(crease(t)-crease(u))*(p.z-limit)/(z-limit)
        # Profilo interamente portato dal feltro e guaina opalina più avanzata.
        for d,r,mat in ((4.35,2.28,BRONZE),(6.67,1.38,GLOW)):
            m.tube(mat,[(x-142+j*284/128,180-d,crease(j/128),r) for j in range(129)],12)
    pad(m,OAK,x,1,6.2,297,9,6.3,6.3,.52)


def gallery(m,k):
    pad(m,BLACK,0,1,316.5,899.94,6.96,4.42,4.5,.56)
    pad(m,FABRIC,-185,1,156.61,297,312,2.29,2.31,.91)
    for a,b,n in ((-450,-334,2),(-36,450,(6,8,7,5,4,7,5,8)[k-1])):
        step=(b-a)/n
        for i in range(n):
            mat=FABRIC if k in (3,7) and i%3==0 else FELT
            pad(m,mat,a+step*(i+.5),1,161.88,step-.57,301.7,3.22,3.51,1.4)
        pad(m,BLACK,(a+b)*.5,1,5.88,b-a-.2,10.9,5,5,.36)
        pad(m,OAK,(a+b)*.5,1,6.62,b-a-.25,8.3,6.2,6.2,.53)
    if k in (6,7):
        quiet_wall(m,k)
    else:
        # Spalle della nicchia e diffusore incassato. La luce di lavoro è nel soffitto.
        for t in (-1,1):
            a=-185+t*150
            pad(m,OAK,a,1,149,3.8,275,4.1,6.32,.81)
            pad(m,BRONZE,a-t*2,1,149,1.36,274,1.79,4.06,.5)
        length=(278,208,238,176,213,0,0,261)[k-1]
        pad(m,BRONZE,-185,1,256,length+8,6.4,3.96,6.17,1.61)
        pad(m,GLOW,-185,1,255.7,length,1.28,1.1,6.55,.51)
    relief(m,-391,1,86,17,299,8+k%5,k,k%4)


def marker(m,k):
    # La targa comprende la spia di registrazione e la numerazione. I testi vengono dal gioco.
    tint=(TEAL,BRONZE,TEAL,RED,BRONZE,TEAL,BLUE,BRONZE)[k-1]
    pad(m,BLACK,-115,-1,173,88,133,2.23,5.14,8.1)
    pad(m,OAK,-115,-1,173,86,131,1.8,6.76,7.6)
    pad(m,BRONZE,-115,-1,173,83,128,.98,7.47,6.95)
    pad(m,tint,-115,-1,165,80,89,.94,8.12,5.7)
    pad(m,BLACK,-115,-1,121,80,18,1.11,8.23,4.27)
    pad(m,"MI_InOnda",-115,-1,225,78,16,1.39,8.8,4.56)
    for t in (-1,1):
        m.rod(METAL,(-115+t*33,-171.3,225),(-115+t*33,-170.96,225),.95,12)
        m.rod(BLACK,(-115+t*33,-170.93,224.33),(-115+t*33,-170.93,225.67),.133,6)
    for i in range(9):
        h=2+7*math.sin(i*.72+k*.58)**2
        pad(m,(RED if k<5 else BLUE),-148+i*1.72,-1,121,1.01,h,.36,8.49,.38)
    pad(m,GLOW,-115,-1,207.29,58,1.04,.49,8.49,.43)
    # Interruttore e segno di stato della spia.
    pad(m,METAL,-84,-1,97,11,15,2.47,5.36,1.35)
    pad(m,BLACK,-84,-1,97,9.31,13.4,1.24,6.38,1.01)
    for sign in (-1,1):
        pad(m,BRONZE,-84,-1,97+sign*2.88,8.24,5.36,1,7.22,.76)
    pad(m,LIGHT,-84,-1,100.72,3.77,.68,.5,7.5,.29)


def wall(m,k):
    # Le luci effettive della porta e del vetro sono quelle della casa.
    for a,b in ((-450,-55.72),(55.72,450)):
        for mat,z,h,d in ((BLACK,5.95,11,5.55),(OAK,6.83,8.48,6.15)):
            m.box(mat,((a+b)*.5,-180+d/2,z),(b-a-.1,d,h))
    def field(a,b,low,top,n,mat=FELT):
        dx=(b-a)/n
        for i in range(n):
            pad(m,mat,a+(i+.5)*dx,-1,(low+top)*.5,dx-.68,top-low,2.7,2.96,1.42)
    field(-450,-188,11,313,3+k%4)
    field(-188,-65,11,313,1,FABRIC)
    field(-64,71,233,313,2)
    field(71,355,11,109,3+k%3)
    field(71,355,247,313,4,FABRIC)
    field(355,450,11,313,1)
    pad(m,BLACK,0,-1,316.37,899.9,7.15,4.5,4.6,.64)
    for sign in (-1,1):
        for slot,dx,w,d in ((BRONZE,60.9,9.79,4.3),(OAK,63.8,4.6,6.2),(WOOD,62.2,1.8,6.56)):
            m.box(slot,(sign*dx,-180+d/2,112.3),(w,d,224.5),.44)
        pad(m,BLACK,sign*60.96,-1,12.6,10.12,24.26,2.72,6.93,.74)
        pad(m,BRONZE,213+138.64*sign,-1,178,6.3,136,4.9,4.9,.95)
        pad(m,OAK,213+136.18*sign,-1,178,2.56,133.7,1.85,6.04,.53)
        pad(m,BRONZE,213,-1,178+65.5*sign,274,6.3,4.9,4.9,.84)
    pad(m,BRONZE,0,-1,225.4,132.5,7.8,4.7,4.7,.63)
    pad(m,OAK,0,-1,230,132.8,4.4,6.1,6.1,.63)
    m.box(WOOD,(213,-173.7,108.28),(289,12.8,3.72),1.4,.7)
    # Sotto il vetro varia il passo delle lamelle.
    relief(m,213,-1,258,16,104,23+k,k+3,(k+1)%4)
    relief(m,402,-1,74,14,301,7+k%3,k+4,(k+2)%4)
    # La lama di luce segue il diffusore dal foyer verso il fondo.
    x=(-354,-273,-325,-295,-355,-298,-288,-324)[k-1]
    width=(125,134,212,190,154,222,141,137)[k-1]
    relief(m,x,-1,width,17,299,14+k,k,k%4)
    if k in (2,4,6,7):
        a=x-width*.5-5
    else:
        a=x+width*.5+6
    height=(145,169,114,208,127,166,141,192)[k-1]
    for mat,w,d,h in ((BRONZE,5.8,7.67,height+8),(OAK,4.63,9.64,height+5),(GLOW,1.94,10.33,height)):
        pad(m,mat,a,-1,169,w,h,d-2.86,d,min(w*.48,2.6))
    # Griglia di ripresa con spalle imbullonate.
    w=146+23*(k%4)
    pad(m,MESH,213,-1,264,w,17,2.42,5.32,1.7)
    for i in range(4):
        pad(m,BRONZE,213,-1,258.43+i*3.68,w-8,1.28,1.13,6.17,.54)
    for i in (-1,1):
        for h in (260,268):
            m.rod(METAL,(213+i*(w/2-2),-174.76,h),(213+i*(w/2-2),-174.19,h),.74,10)
    marker(m,k)


def planter(m,k):
    """Ogni vaso ha una diversa sezione al tornio. Le foglie crescono da piccioli individuali."""
    rng=random.Random(7618+k)
    x=394 if k%2==0 else -298
    y=-129
    pot=(TEAL,RED,0,"MI_Ceramica",OAK,0,BLUE,"MI_Ceramica")[k-1]
    height=(39,48,0,37,42,0,51,43)[k-1]
    waist=(16,18,0,21,17,0,15,20)[k-1]
    ridges=(14,0,0,25,11,0,0,18)[k-1]
    def profile(z,r,flute=0):
        points=[]
        for i in range(108):
            a=math.tau*i/108
            d=r+flute*math.cos(ridges*a)
            points.append((x+d*math.cos(a),y+.85*d*math.sin(a),z+.51))
        return points
    m.loft(BLACK,[profile(.0,waist-1),profile(2.6,waist)])
    h=height
    m.loft(pot,[profile(z,r,f if ridges else 0) for z,r,f in (
        (2.47,waist,0),(3.1,waist+.85,0),(h*.27,waist+1,.45),(h*.66,21+k%3,.53),
        (h-3,22,.45),(h-.71,22.1,0),(h,21.5,0),(h,19.5,0),(h-1,18.9,0),(h-7,18.62,0))])
    m.loft("MI_Torba",[profile(h-6.95,19),profile(h-3.1,19.3)])
    m.loft(GOLD if k%2 else BRONZE,[profile(h-1.42,22.27),profile(h-.76,22.48)])
    for i in range(28):
        a,r=rng.random()*math.tau,rng.uniform(3,17)
        m.box(BRONZE if i%4 else OAK,(x+math.cos(a)*r,y+.85*math.sin(a)*r,h-2.51),
              (1.91,1.22,.81),.36,rotation=(0,12,39*i))
    height=(72,106,0,121,88,0,103,63)[k-1]
    count=(23,21,0,32,28,0,26,19)[k-1]
    for i in range(count):
        a=i*math.pi*(3-math.sqrt(5))+.17*k
        forward=Vector((math.cos(a),math.sin(a),0))
        side=Vector((-math.sin(a),math.cos(a),0))
        up=Vector((0,0,1))
        t=i/count
        base=forward*rng.uniform(2,14)+up*(h-5)
        stem=(.32 if k in (1,5,8) else .58)*height
        joint=forward*(16-12*t)+up*(h+9+stem*t+rng.uniform(-6,4))
        mid=base.lerp(joint,.56)-forward*3
        start=len(m.vertices)
        m.tube("MI_Stelo",[(*base,.57),(*mid,.46),(*joint,.34)],8)
        width=(6.3,12.4,0,4.7,7.3,0,10.6,13.2)[k-1]*rng.uniform(.73,1.12)
        reach=rng.uniform(19,31)*(1-.53*t)
        rise=9+t*(height-stem)
        rings=[]
        last=joint
        for q in range(15):
            f=q/14
            span=(.028+.972*math.sin(f*math.pi)**(.48 if k in (2,7,8) else .95))*width
            if k in (2,8):
                span*=1-.15*math.sin(21*f)**8
            p=joint+forward*(reach*f)+side*(math.sin(f*3.1)*width*.36)+up*(rise*f-17*f*f+11*math.sin(math.pi*f))
            across=side*math.cos(f*.37)+forward*math.sin(f*.37)
            tilt=(forward*(rise-34*f+math.pi*11*math.cos(math.pi*f))-up*reach).normalized()
            fold=.21+.13*math.cos(15*f+i)
            rings.append([p+across*(u*span)+tilt*(abs(u)*span*fold+d)
                          for u,d in ((-1,-.105),(-.32,-.105),(0,-.105),(.32,-.105),(1,-.105),
                                      (1,.105),(.32,.105),(0,.105),(-.32,.105),(-1,.105))])
            if q>0:
                m.rod("MI_Costa",last,p,.153,6)
            last=p
        leaf=("MI_Lamina","MI_Foglia","MI_Germoglio","MI_Foglia")[(i+k)%4]
        m.loft(leaf,[ring[::-1] for ring in rings])
        # Divisione per fasce delle estremità ripiegate della lamina.
        caps=m.faces[-2:]
        del m.faces[-2:],m.surface[-2:]
        for cap in caps:
            for j in range(4):
                m.face((cap[j],cap[j+1],cap[8-j],cap[9-j]),leaf)
        for v in m.vertices[start:]:
            v.x+=x
            v.y=.74*v.y+y
            v.z+=.51


def build(name):
    k=int(name[-2:])
    m=Model()
    wall(m,k)
    gallery(m,k)
    if k not in (3,6):
        planter(m,k)
    return m.finish(name,68000)
