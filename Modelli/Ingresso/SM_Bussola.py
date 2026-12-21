"""098 · Inventario e totali prima della costruzione. Una voce alla volta, foto e brief
prima di modellare. Sempre Blender tramite MCP per modelli, varianti e controlli.
Finitura da primo piano per tutte le parti. UE e gioco solo a foyer finito e a richiesta.

Alba sui tetti. Profilo in cm, D = -Y verso il vestibolo, dorso sul muro a Y = 0,1.
Il cartone è un grafo piano. Il vetro e le due ali del piombo condividono i bordi.
"""
import sys
from pathlib import Path
from collections import Counter
from math import cos, sin, pi, hypot

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from comune import Model, export_static
from SM_Accordo import Relief, area, screw

LEAD, WOOD, GOLD = "MI_Metallo", "MI_Noce", "MI_Ottone"
BLUE, GREEN, AQUA = "MI_Schermo", "MI_Petrolio", "MI_Smalto"
SKY, RED, PEACH = "MI_Parete", "MI_Argilla", "MI_Miele"
AMBER, CREAM, SUN = "MI_Ocra", "MI_Avorio", "MI_Opale"
FOCUS = 9.60


def rect(x0,z0,x1,z1):
    return [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]


def arc(x,z,r,h,n=12):
    return [(x+r*cos(k*pi/n),z+h*sin(k*pi/n)) for k in range(n+1)]


def arch(x,z,r,h):
    return [(x-r,z),(x+r,z),*arc(x,z+h,r,r,14)]


def fan(draw,x,z,r,h,width,count,palette):
    a=arc(x,z,r,h,count)
    b=arc(x,z,r+width,h+width,count)
    for i in range(count):
        draw(palette[i%len(palette)], [a[i],b[i],b[i+1],a[i+1]])
    return a,b


def border(draw):
    # Fascia a losanghe e bordatura più larga sul perimetro.
    for s in (-1,1):
        for a,b,n,vertical in ((-180,180,18,False),(20,282,11,True)):
            def station(t,q):
                return (s*(180+q),t) if vertical else (t,151+s*(131+q))
            def point(i,q):
                return station(a+(b-a)*i/n,q)
            for i in range(n):
                palette=(GREEN,BLUE,AQUA,BLUE)
                draw(AMBER if i%2 else PEACH,[point(i+.32,2.5),point(i+.5,0),point(i+.68,2.5),point(i+.5,5)])
                for side in (-1,1):
                    j=i if side<0 else i+1
                    draw(palette[(i+j)%4],[point(j,0),point(i+.5,0),point(i+.5+.18*side,2.5),
                                          point(i+.5,5),point(j,5)])
            for j in (a,b):
                if vertical:
                    draw(AMBER,rect(s*180,j,s*185,j+(5 if j==b else -5)))


def sky(draw):
    # Raggi di ampiezza variabile, un doppio alone sottile e un arco di luce.
    center=145
    n=21
    edge=[(72,145),(72,161),(72,179),(72,199),(72,224),(72,251),(72,282),
          (55,282),(39,282),(23,282),(7,282)]
    edge+=[(-x,z) for x,z in reversed(edge)]
    def ray(i,r):
        x,z=edge[i]
        scale=r/hypot(x,z-center)
        return x*scale,center+(z-center)*scale
    def band(i,r):
        return [ray(i,r),ray(i+1,r)]
    sun=[]
    for i in range(n):
        low,high=band(i,38)
        sun.append(low)
        if i==n-1:
            sun.append(high)
        outer=[low,high]
        shades=((AMBER,PEACH,RED),(CREAM,AMBER,PEACH),(AMBER,PEACH,SKY),
                (AMBER,CREAM,AMBER),(PEACH,AMBER,AQUA))
        for r,tint in zip((42,47,58,70,None),(AMBER,PEACH,*shades[i%5])):
            next_pair=band(i,r) if r else edge[i:i+2]
            draw(tint,[*outer,*reversed(next_pair)])
            outer=next_pair
    draw(SUN,sun)
    # Tre rondoni in volo sulle fasce del cielo.
    for side in (-1,1):
        x0,x1=72*side,180*side
        for z0,z1,tint in ((237,251,CREAM),(251,261,PEACH),(261,282,SKY)):
            apertures=[]
            if tint==SKY:
                for x,w in ([(94,12),(151,18)] if side==1 else [(123,19)]):
                    def wing(s):
                        return [(side*x+s*u*w,267+v*w) for u,v in
                                ((0,0),(.38,.32),(.68,.4),(1,.35),(.55,.20),(0,-.17))]
                    draw(BLUE,wing(-1))
                    draw(BLUE,wing(1))
                    apertures.append(wing(1)[:-1]+wing(-1)[1:][::-1])
            draw(tint,rect(x0,z0,x1,z1),apertures)


def bell_tower(draw):
    # Campanile, bifora e profondità della loggia.
    for a,b,palette in ((-180,-129,(AQUA,SKY,RED,PEACH)),
                        (-85,-72,(RED,PEACH,CREAM,AMBER))):
        for i in range(4):
            draw(palette[i],rect(a,145+i*23,b,168+i*23))
    for x,y,tint in ((-129,-123,SKY),(-123,-114,RED),(-114,-91,AMBER),(-91,-85,PEACH)):
        draw(tint,rect(x,145,y,160))
    for z,col in ((160,GREEN),(164,CREAM),(191,CREAM),(194,GREEN)):
        draw(col,rect(-129,z,-85,z+(4 if z in (160,194) else 3)))
    for a,b,tint in ((-129,-123,SKY),(-123,-115,RED),(-115,-91,PEACH),(-91,-85,AMBER)):
        openings=[]
        if tint==PEACH:
            for x in (-109,-97):
                shape=arch(x,169,4.4,13)
                draw(BLUE,shape)
                openings.append(shape)
        draw(tint,rect(a,167,b,191),openings)
    for s,col in ((-1,BLUE),(1,GREEN)):
        x=-107
        draw(col,[(x+s*22,198),(x,198),(x,228),(x+s*2,228)])
        draw(SKY if s<0 else AMBER,[(x+s*22,198),(x+s*2,228),(x+s*22,228)])
        draw(PEACH,rect(x+s*2,228,x+s*22,237))
    draw(AMBER,rect(-109,228,-105,237))


def dome(draw):
    # Tamburo finestrato, otto nervature, lanterna.
    for a,b,tint in ((72,77,AMBER),(77,85,PEACH),(85,149,CREAM),
                     (149,156,AMBER),(156,161,GREEN),(161,180,SKY)):
        openings=[]
        if tint==CREAM:
            for k in range(6):
                shape=arch(90.5+10.6*k,148,3.55,9)
                draw((GREEN,BLUE,BLUE)[k%3],shape)
                openings.append(shape)
        draw(tint,rect(a,145,b,164),openings)
    for z,tint in ((164,GREEN),(167,AMBER)):
        draw(tint,rect(72,z,161,z+3))
    draw(AQUA,rect(161,164,180,170))
    def rib(i):
        return [(116.5+(i-4)*(10.5*cos(t)+.25),170+39*sin(t))
                for t in (k*1.35/12 for k in range(13))]
    for j in range(8):
        draw((AMBER,AQUA,AQUA,GREEN,GREEN,GREEN,BLUE,BLUE)[j],rib(j)+rib(j+1)[::-1])
    top=rib(0)[-1][1]
    left,right=rib(0)[-1][0],rib(8)[-1][0]
    for j,x,a,tint in ((0,72,left,AMBER),(8,180,right,SKY)):
        draw(tint,[(x,170),*rib(j),(x,top)])
        draw(PEACH if j==0 else AQUA,rect(x,top,a,220))
        draw(CREAM,rect(x,220,a,225))
        draw(SKY,rect(x,225,a,237))
    draw(GREEN,rect(left,top,right,top+3))
    window=arch(116.5,top+4.5,3.5,5)
    draw(BLUE,window)
    draw(AMBER,rect(left,top+3,right,225),[window])
    draw(GREEN,[(left,225),(right,225),(116.5,237)])
    for a,tint in ((left,AMBER),(right,PEACH)):
        draw(tint,[(a,225),(a,237),(116.5,237)])


def bridge(draw):
    # Le linee di fuga convergono sull'arcata. Le ultime case chiudono la vista.
    for i in range(10):
        a,b=-50+i*10,-40+i*10
        eave=118+(i*7%11)
        tip=(a+4,eave+5)
        draw((PEACH,RED,CREAM)[i%3],rect(a,110,b,eave))
        draw((RED,BLUE)[i%2],[(a,eave),(b,eave),tip])
        draw((AQUA,SKY,GREEN)[i%3],[(a,eave),tip,(b,eave),(b,145),(a,145)])
    for i in range(19):
        a,b=-50+i*100/19,-50+(i+1)*100/19
        draw((GREEN,AMBER,BLUE,AMBER)[i%4],rect(a,102,b,107))
    draw(GREEN,rect(-50,107,50,110))
    draw(PEACH,rect(-50,99,50,102))
    inner,outer=fan(draw,0,66,34,21,8,15,(CREAM,AMBER))
    draw(GREEN,[(-50,66),*outer[::-1],(50,66),(50,99),(-50,99)])
    draw(BLUE,inner)


def water(draw):
    # Il canale si allarga per tutta la larghezza della vetrata.
    for side in (-1,1):
        for i in range(3):
            lower=20+i*46/3
            upper=20+(i+1)*46/3
            u,v=50+130*(1-i/3),50+130*(1-(i+1)/3)
            row=[(50*side,lower),(u*side,lower),(v*side,upper)]
            if i<2:
                row.append((50*side,upper))
            draw((GREEN,AQUA,SKY)[i],row)
    # La scia in controluce e il battello col tendalino.
    for j in range(4):
        z=20+j*4
        a,b=29-j*4,25-j*4
        for s in (-1,1):
            draw((GREEN,AQUA,BLUE,AQUA)[j],[(s*a,z),(s*50,z),(s*50,z+4),(s*b,z+4)])
        draw((AMBER,PEACH,CREAM,AMBER)[j],[(-a,z),(a,z),(b,z+4),(-b,z+4)])
    draw(AQUA,[(-50,36),(50,36),(50,47),(37,47),(20,38),(-26,38),(-38,47),(-50,47)])
    draw(BLUE,[(-38,47),(-26,38),(20,38),(37,47),(19,43),(-26,43)])
    draw(RED,[(-38,47),(-26,43),(19,43),(37,47),(20,47),(-25,47)])
    sections=[(-50,-25,AQUA),(-25,-22,BLUE),(-22,6,AMBER),(6,9,BLUE),(9,50,GREEN)]
    for a,b,col in sections:
        draw(col,rect(a,47,b,56))
    draw(RED,[(-30,56),(14,56),(6,62),(-23,62)])
    draw(AQUA,[(-50,56),(-30,56),(-23,62),(6,62),(14,56),(50,56),(50,66),(-50,66)])


def houses(draw):
    # La sponda di ciascuna casa coincide con il taglio inferiore del vetro.
    for side in (-1,1):
        def put(tint,outline,holes=()):
            draw(tint,[((x*side),z) for x,z in outline],
                 [[(x*side,z) for x,z in ring] for ring in holes])
        for i,(a,b) in enumerate(((50,72),(72,101),(101,135),(135,180))):
            def base(x):
                return 66-(x-50)*46/130
            bench=base(a)+6
            middle=(a+b)/2
            eave=((99,117,129,120) if side==1 else (106,128,116,132))[i]
            wall=(RED,AMBER,CREAM,PEACH)[(i+side)%4]
            count=2 if i<2 else 3
            pitch=(b-a)/count
            tie=base(b)
            rim=[(a,base(a))]
            if i>=1:
                left,right=b-9,b-4
                top=bench-1.6
                low=base(left)+2.4
                put(CREAM,[(left,base(left)),(right,base(right)),(right,low),(left,low)])
                for k in range(4):
                    def band(j):
                        return low+(top-low)*j/4
                    put(RED if k%2==0 else CREAM,rect(left,band(k),right,band(k+1)))
                rim.extend([(left,base(left)),(left,top),(right,top),(right,base(right))])
            put(BLUE,[*rim,(b,tie),(b,bench),(a,bench)])
            put(GREEN,rect(a,bench,b,bench+3))
            # Le logge cambiano ampiezza lungo la riva.
            low=bench+3
            levels=(1,2,3,4)[i]
            for floor in range(levels):
                bottom=low+(eave-low)*floor/levels
                top=low+(eave-low)*(floor+1)/levels
                if floor>0:
                    put(GREEN,rect(a,bottom,b,bottom+1.85))
                    bottom+=1.85
                apertures=[]
                for k in range(count):
                    cx=a+(k+.5)*pitch
                    y=bottom+2.25
                    r=.301*pitch
                    pane=arch(cx,y,r,top-y-r-2.4)
                    apertures.append(pane)
                    tint=(BLUE,GREEN,AMBER,BLUE)[(k+floor+i)%4]
                    if wall==AMBER and tint==AMBER:
                        tint=CREAM
                    if i>=1 and (k+floor)%2==0:
                        cap=pane[2:]
                        put(tint,[(cx,y),pane[1],*cap[:8]])
                        put(BLUE if tint!=BLUE else AQUA,[pane[0],(cx,y),*cap[7:]])
                    else:
                        put(tint,pane)
                put(wall,rect(a,bottom,b,top),apertures)
            put(GREEN,rect(a,eave,b,eave+3))
            gable=(middle+2,eave+10)
            put(RED if wall!=RED else PEACH,[(a,eave+3),(b,eave+3),gable])
            rim=[(a,eave+3)]
            if i>0 and eave<130:
                def on_roof(t):
                    return a+t,eave+3+7*t/(middle+2-a)
                x0,x1=on_roof(3),on_roof(8)
                put(RED,[x0,x1,(a+8,eave+13),(a+3,eave+13)])
                put(AMBER,rect(a+3,eave+13,a+8,eave+15))
                rim.extend([x0,(a+3,eave+15),(a+8,eave+15),x1])
            put((SKY,AQUA)[i%2],[*rim,gable,(b,eave+3),(b,145),(a,145)])


def pattern():
    cells=[]
    def add(tint,outline,holes=()):
        paths=[]
        for i,loop in enumerate([outline,*holes]):
            points=[(round(x,6),round(z,6)) for x,z in loop]
            paths.append(points[::-1] if (area(points)<0)!=(i>0) else points)
        cells.append((tint,paths))

    for draw in (border,sky,bell_tower,dome,bridge,water,houses):
        draw(add)
    # Suddividere entrambi i lati di ogni giunto a T con gli stessi vertici.
    points=np.array(sorted({p for _,loops in cells for ring in loops for p in ring}))
    def split(loop):
        pieces=[]
        for (x,z),(u,v) in zip(loop,loop[1:]+loop[:1]):
            dx,dz=u-x,v-z
            a,b=points[:,0]-x,points[:,1]-z
            t=(a*dx+b*dz)/(dx*dx+dz*dz)
            ids=np.flatnonzero((t>1.e-6)&(t<.999999)&(abs(a*dz-b*dx)<.00015))
            pieces.append((x,z))
            pieces.extend(tuple(points[k]) for k in ids[np.argsort(t[ids])])
        return pieces

    cells=[(tint,[split(loop) for loop in loops]) for tint,loops in cells]
    border_loop=split(rect(-185,15,185,287))
    edges=Counter()
    for loop in [border_loop[::-1],*(loop for _,loops in cells for loop in loops)]:
        edges.update(zip(loop,loop[1:]+loop[:1]))
    wrong=[(u,v,n) for (u,v),n in edges.items() if n!=1 or edges[v,u]!=1]
    assert not wrong,wrong[:12]
    return cells,border_loop,Counter(a for a,_ in edges)


def inward(loop):
    normals=[]
    for (x,z),(u,v) in zip(loop[-1:]+loop[:-1],loop):
        w=hypot(u-x,v-z)
        normals.append(((z-v)/w,(u-x)/w))
    offsets=[]
    for (a,b),(c,d) in zip(normals,normals[1:]+normals[:1]):
        k=max(.00001,1+a*c+b*d)
        offsets.append(((a+c)/k,(b+d)/k))
    return offsets


def cut(loops,rim):
    # Le punte strette chiedono un filo più sottile. Validare l'intera impronta
    # prima di congiungere le due facce della vetrata.
    vectors=[inward(ring) for ring in loops]
    for _ in range(10):
        paths=[]
        valid=True
        for ring,normals in zip(loops,vectors):
            pts=[Vector((x+rim*u,z+rim*v)) for (x,z),(u,v) in zip(ring,normals)]
            for i,(x,z) in enumerate(ring):
                u,v=ring[i-1]
                if (pts[i]-pts[i-1]).dot(Vector((x-u,z-v)))<.10*((x-u)**2+(z-v)**2):
                    valid=False
            paths.append(pts)
        if valid:
            vertices=sum(paths,[])
            tris=[]
            faces=[]
            for loop in paths:
                start=sum(map(len,faces))
                faces.append(list(range(start,start+len(loop))))
            _,_,triangles,idx,_,owners=delaunay_2d_cdt(vertices,[],[faces[0],*(f[::-1] for f in faces[1:])],1,.000001)
            if len(idx)!=len(vertices) or not all(len(k)==1 for k in idx):
                rim*=.79
                continue
            for tri,owners0 in zip(triangles,owners):
                if owners0!=[0]:
                    continue
                a,b,c=(idx[v][0] for v in tri)
                sign=(vertices[b]-vertices[a]).cross(vertices[c]-vertices[a])
                tris.append((a,b,c) if sign>0 else (c,b,a))
            total=sum((vertices[b]-vertices[a]).cross(vertices[c]-vertices[a])
                      for a,b,c in tris)*.5
            size=sum(area(poly) for poly in paths)
            if (abs(size-total)<.003 and len(tris)==len(vertices)+2*len(paths)-4
                    and min((vertices[b]-vertices[a]).cross(vertices[c]-vertices[a])
                            for a,b,c in tris)>.00001):
                return vectors,rim,tris
        rim*=.79
    raise ValueError(loops)


def glazing(m):
    cells,contour,count=pattern()
    def vertex(pt,d):
        m.vertices.append(Vector((pt[0],-d,pt[1])))
        return len(m.vertices)-1

    def strip(first,last,tint,sign,smooth=True):
        for i in range(len(first)):
            corners=(first[i-1],first[i],last[i],last[i-1])
            m.face(corners[::sign],tint,smooth)

    # La saldatura sulle intersezioni sporge di meno di un millimetro.
    uv_turn={}
    for sign in (-1,1):
        wire={p:vertex(p,FOCUS+sign*(.469+.078*(n>2))) for p,n in count.items()}
        for index,(tone,paths) in enumerate(cells):
            vectors,rim,tris=cut(paths,.462)
            face=[]
            for loop,offsets in zip(paths,vectors):
                prev=[wire[p] for p in loop]
                for edge,d,col in ((.38,.466,LEAD),(.59,.433,LEAD),(.75,.361,LEAD),
                                   (.8,.260,LEAD),(1,.226,tone)):
                    row=[vertex((x+u*edge*rim,z+v*edge*rim),FOCUS+sign*d)
                         for (x,z),(u,v) in zip(loop,offsets)]
                    strip(prev,row,col,sign)
                    if col==tone:
                        for i in prev:
                            uv_turn[i]=index
                    prev=row
                face.extend(prev)
            for i in face:
                uv_turn[i]=index
            for tri in tris:
                m.face([face[i] for i in tri[::sign]],tone)
        # Sezione del fermavetro e del telaio di noce fino al bordo esterno.
        front=[(0.52,10.18,LEAD),(.91,10.18,LEAD),(1.04,10.21,GOLD),
               (1.14,10.39,GOLD),(1.14,11.31,GOLD),(1.26,11.54,GOLD),
               (1.50,11.68,GOLD),(1.79,11.68,GOLD),(1.94,11.56,GOLD),
               (2.01,11.34,GOLD),(2.18,11.29,LEAD),(2.46,11.29,LEAD),
               (2.57,11.49,WOOD),(2.67,11.78,WOOD),(2.92,12.08,WOOD),
               (3.17,12.22,WOOD),(3.48,12.29,WOOD),(3.68,12.31,GOLD),
               (3.83,12.63,GOLD),(3.96,12.80,GOLD),(4.20,12.84,GOLD),
               (4.40,12.72,GOLD),(4.45,12.47,LEAD),(4.88,12.47,LEAD),
               (5.03,13.01,WOOD),(5.23,13.19,WOOD),(5.44,13.22,WOOD),
               (11.94,13.22,WOOD),(12.17,13.13,WOOD),(12.30,12.91,WOOD),
               (12.52,12.91,LEAD),(12.69,13.04,GOLD),(12.76,13.12,GOLD),
               (13.11,13.12,GOLD),(13.23,12.98,GOLD),(13.4,12.95,WOOD),
               (14.33,12.95,WOOD),(14.6,12.91,WOOD),(14.85,12.73,WOOD),
               (15,12.42,WOOD)]
        rear=[(.62,9.0,LEAD),(1.17,9.,LEAD),(1.31,8.85,GOLD),(1.42,8.31,GOLD),
              (1.63,8.05,GOLD),(2.14,8.05,GOLD),(2.27,8.21,LEAD),(2.53,8.21,LEAD),
              (2.69,7.88,WOOD),(3.78,2.1,WOOD),(4.05,1.66,WOOD),(4.44,1.46,WOOD),
              (4.65,1.42,WOOD),(4.87,1.42,LEAD),(5.12,.14,LEAD),(5.42,-.10,LEAD),
              (12.52,-.10,LEAD),(12.82,.14,LEAD),(13.,1.,LEAD),(14.54,1.,WOOD),
              (14.84,1.1,WOOD),(15,1.38,WOOD)]
        prev=[wire[p] for p in contour]
        for margin,depth,tone in front if sign==1 else rear:
            row=[vertex((x*(185+margin)/185,151+(z-151)*(136+margin)/136),depth)
                 for x,z in contour]
            strip(row,prev,tone,sign,False)
            prev=row
        if sign==-1:
            back=prev
    strip(back,prev,WOOD,1,False)
    return len(cells),uv_turn


def roses(a):
    # Angolari con finitura satinata. La base delle teste appoggia sulla piastra piana.
    for sx in (-1,1):
        for sz in (-1,1):
            x,z=sx*193.6,151+sz*144.6
            tag=f'corner.{sx}.{sz}'
            a.block(GOLD,x,z,13.22,13.64,6.,6.,.84,.17)
            plate=a.mark(tag,'frame')
            a.lathe(LEAD,x,z,[(13.64,2.27),(13.74,2.36),(13.88,2.33),(13.94,2.19)])
            disk=a.mark(tag+'.disk',plate)
            a.lathe(GOLD,x,z,[(13.94,1.99),(14.08,2.11),(14.21,2.08),
                              (14.32,1.96),(14.34,1.79),(14.34,1.58),
                              (14.23,1.47),(13.94,1.47)],48,True)
            a.mark(tag+'.ring',disk)
            a.lathe(GREEN,x,z,[(13.94,1.35),(14.25,1.39),(14.35,1.32),(14.38,1.2)])
            button=a.mark(tag+'.enamel',disk)
            star=[(cos(pi*i/8),sin(pi*i/8)) for i in range(16)]
            rings=[]
            for depth,k in ((14.38,1),(14.49,.95),(14.54,.81)):
                rings.append([(x+k*u*(.48 if i%2 else 1.10),-depth,z+k*v*(.48 if i%2 else 1.10))
                              for i,(u,v) in enumerate(star)])
            a.m.loft(GOLD,rings,False)
            a.mark(tag+'.star',button)
            for h in (-1,1):
                for v in (-1,1):
                    screw(a,f'{tag}.fix.{h}.{v}',x+h*2.35,z+v*2.35,13.64,h*sz+v*.48,plate,r=.375)
        # Viti perimetrali sui quattro lati del telaio.
        for k in range(-4,5):
            screw(a,f'jamb.{sx}.{k}',193.6*sx,151+k*31,13.22,.63*k+sx,'frame',r=.48)
        for k in range(-5,6):
            screw(a,f'rail.{sx}.{k}',k*33,151+sx*144.6,13.22,.71*k+sx,'frame',r=.48)


def build(name,record=None):
    a=Relief(record)
    a.m=Model()
    count,uv_turn=glazing(a.m)
    a.mark('frame')
    roses(a)
    obj=a.m.finish(name,230000)
    obj['panes']=count
    uv=obj.data.uv_layers.active.data
    for face in obj.data.polygons:
        material=a.m.surface[face.index][0]
        if material==WOOD:
            if abs(face.center.x)>abs(face.center.z-1.51)+.49:
                for i in face.loop_indices:
                    u,v=uv[i].uv
                    uv[i].uv=(v,-u)
        elif material not in (GOLD,LEAD):
            for i in face.loop_indices:
                j=obj.data.loops[i].vertex_index
                p=obj.data.vertices[j].co
                index=uv_turn.get(j,0)
                angle=.401*sin(index*3.764)
                uv[i].uv=(p.x*cos(angle)-p.z*sin(angle)+.431*index%1,
                          p.z*cos(angle)+p.x*sin(angle)+.397*index%1)
    return obj


if __name__=="__main__":
    export_static(__file__,build)
