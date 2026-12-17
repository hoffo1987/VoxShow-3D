"""Parquet su disegno per i due percorsi. Origine sulla soglia del foyer, quote in cm."""
import math
import random

from galleria import Model, export_static, BLACK, WOOD, FABRIC, OAK, BRONZE, RED, TEAL


def inset(polygon,amount):
    def normal(a,b):
        x,y=a[1]-b[1],b[0]-a[0]
        d=math.hypot(x,y)
        return x/d,y/d
    ring=[]
    for i,(x,y) in enumerate(polygon):
        a,b=normal(polygon[i-1],polygon[i])
        c,d=normal(polygon[i],polygon[(i+1)%len(polygon)])
        s=amount/(1+a*c+b*d)
        ring.append((x+(a+c)*s,y+(b+d)*s))
    return ring


def layout(blue):
    """I vertici delle tavole sulla stessa linea di giunzione condividono la misura."""
    rng=random.Random(2748+blue)
    rows=((-180,-91),(-91,38),(38,180)) if blue else ((-180,-60),(-60,60),(60,180))
    area=0
    for i,(a,b) in enumerate(rows):
        if blue:
            # La posa obliqua a correre è sfalsata su tre fasce di profondità diversa.
            lean=.292
            step=(19.85,17.4,21.32)[i]
            phase=(6.3,1.9,13.3)[i]
        else:
            # Spina ungherese a 30 gradi, due tagli esterni ridotti sul posto.
            lean=.57735026919*(1 if i%2 else -1)
            step=20.6
            phase=2.7
        first=lean*a if blue else (b-a)*max(0,-lean)
        last=first+(b-a)*lean
        def strip(left,right):
            poly=[(left+first,a),(right+first,a),(right+last,b),(left+last,b)]
            for limit,sgn in ((2,1),(3698,-1)):
                clipped=[]
                for j,q in enumerate(poly):
                    p=poly[j-1]
                    if ((q[0]-limit)*sgn>=0)!=((p[0]-limit)*sgn>=0):
                        t=(limit-p[0])/(q[0]-p[0])
                        clipped.append((limit,p[1]+(q[1]-p[1])*t))
                    if (q[0]-limit)*sgn>=0:
                        clipped.append(q)
                poly=clipped
            return poly
        left=phase-6*step
        while left+min(first,last)<3698:
            right=left+step
            if blue and left+min(first,last)>80 and left+max(first,last)<3600:
                right+=rng.choice((-1.3,0,.8))
            # Lascio legno sufficiente per il bisello anche alle estremità.
            for edge in (2-first,2-last,3698-first,3698-last):
                if abs(right-edge)<1.9:
                    right=edge+2.35
            outline=strip(left,right)
            if outline:
                area+=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(outline,outline[1:]+outline[:1]))*.5
                yield outline,lean,rng.randrange(16),rng.random(),rng.randrange(2)
            left=right
    if abs(area-3696*360)>.001:
        raise ValueError(f"Il parquet non copre il vano, area {area}")


def boards(m,blue):
    m.box(BLACK,(1850,0,.116),(3699.98,359.98,.22))
    mapping=[]
    for points,slope,grain,shift,flip in layout(blue):
        axis=math.hypot(1,slope)
        lo=min((y+slope*x)/axis for x,y in points)
        hi=max((y+slope*x)/axis for x,y in points)
        left=min((x-slope*y)/axis for x,y in points)
        right=max((x-slope*y)/axis for x,y in points)
        start=len(m.faces)
        m.loft(WOOD,[[(x,y,h) for x,y in inset(points,off)]
                    for h,off in ((.215,.024),(.433,.024),(.51,.119))],False)
        offset=.026+shift*(.947-(hi-lo)/187.5)
        mapping.append((start,len(m.faces),axis,slope,lo,left,right-left,grain,offset,flip))
    for x in (1,3699):
        m.box(BRONZE,(x,0,.369),(1.96,359.9,.314),.12,.05)
        for t in (-.43,.43):
            m.box(OAK,(x+t,0,.531),(.38,359.72,.055))
    return mapping


def floor_uv(obj,mapping):
    uv=obj.data.uv_layers.active
    for start,end,axis,k,lo,left,w,index,off,flip in mapping:
        for j in range(start,end):
            for l in obj.data.polygons[j].loop_indices:
                p=obj.data.vertices[obj.data.loops[l].vertex_index].co
                x,y=p.x*100,p.y*100
                u=off+((y+k*x)/axis-lo)/187.5
                v=.065+.87*((x-k*y)/axis-left)/w
                uv.data[l].uv=(1-u if flip else u,(index+v)/16)


def rug(m,blue,second):
    # Quattro sagome con bordatura intrecciata che segue il profilo.
    k=2*blue+second
    cx=500+(2 if second else 0)*900+900*(not blue)-166
    cy=(59,62,54,38)[k]
    rx,ry=((164,83),(138,78),(149,78),(145,68))[k]
    power=(.76,.54,.88,.69)[k]
    def perimeter(dx,z):
        for i in range(128):
            a=math.tau*i/128
            c,s=math.cos(a),math.sin(a)
            x=math.copysign(abs(c)**power,c)
            y=math.copysign(abs(s)**power,s)
            # L'ovale dell'interfono e quello del passaggio libero hanno un taglio asimmetrico.
            f=(1-.156*max(0,-x)**2) if k==2 else (1+.126*c if k==3 else 1)
            yield (cx+(rx+dx)*x,cy+(ry+dx)*y*f,z)
    m.loft(BLACK,[list(perimeter(-.3,z)) for z in (.509,.69)])
    start=len(m.faces)
    m.loft(FABRIC,[list(perimeter(d,z)) for d,z in ((-.52,.67),(-.32,1.13),(-.61,1.32),(-.86,1.38))])
    end=len(m.faces)
    for d,h,r,mat in ((0,1.04,.46,TEAL if k%2 else RED),(-.78,1.23,.21,OAK)):
        m.loft(mat,[[*perimeter(d+r*math.cos(i*math.tau/8),h+r*math.sin(i*math.tau/8))] for i in range(8)],
               closed=True)
    return start,end,cx,cy,rx,ry,second


def build(name):
    m=Model()
    blue=name.endswith("Notte")
    boards_uv=boards(m,blue)
    cuts=[rug(m,blue,j) for j in (0,1)]
    obj=m.finish(name,40000)
    if hasattr(obj,"data"):
        floor_uv(obj,boards_uv)
        uv=obj.data.uv_layers.active
        for start,end,cx,cy,rx,ry,second in cuts:
            for j in range(start,end):
                for i in obj.data.polygons[j].loop_indices:
                    p=obj.data.vertices[obj.data.loops[i].vertex_index].co
                    u=.5+(p.x*100-cx)*.48/rx
                    v=.5+(p.y*100-cy)*.45/ry
                    uv.data[i].uv=(u,(1-second+v)*.5)
    return obj
