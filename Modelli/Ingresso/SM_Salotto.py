"""085 · Prima inventario e totali. Una voce per sessione, foto reali e brief prima
di modellare, Blender sempre tramite MCP, qualità da primo piano per tutte le parti.
UE e gioco solo a foyer finito su richiesta esplicita. Centimetri, fronte verso -Y.
"""
from pathlib import Path
import sys
from math import cos, sin, tau, pi, exp, radians, asin
from mathutils import Vector, Euler
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

NUT,WOOD,BRASS = "MI_Noce","MI_Legno","MI_Ottone"
PILE,THREAD,TWILL = "MI_Ocra","MI_Tela","MI_Petrolio"
DARK = "MI_Metallo"
BAYS = (-65.6,0.,65.6)
DECK = 25.1
ARM = 104.65


def outline(w,d,r,n=8):
    return [((w/2-r)*sx+r*cos(a),(d/2-r)*sy+r*sin(a))
            for k,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
            for a in ((k+j/n)*pi/2 for j in range(n+1))]


def shift(m,first,where,angles):
    rot=Euler(tuple(map(radians,angles))).to_matrix()
    origin=Vector(where)
    for i in range(first,len(m.vertices)):
        m.vertices[i]=origin+rot@m.vertices[i]


def mark(m,name):
    m.parts.append((name,len(m.vertices)))


def end_faces(m,slot):
    # Le calotte non planari si chiudono verso il polo, senza diagonali sulla fodera.
    caps=m.faces[-2:]
    del m.faces[-2:],m.surface[-2:]
    for ring in caps:
        center=len(m.vertices)
        m.vertices.append(sum((m.vertices[i] for i in ring),Vector())/len(ring))
        for i,j in zip(ring,ring[1:]+ring[:1]):
            m.face((i,j,center),slot,True)


def surface(m,start):
    return BVHTree.FromPolygons(m.vertices,m.faces[start:])


def groove(m,pos,angles=(0,0,0),radius=.38):
    # Intaglio con due labbri e fondo scuro al centro della testa.
    first=len(m.vertices)
    rings=[]
    for z,r,w in ((-.18,.86,.116),(.036,1,.116),(.174,.977,.116),(.298,.821,.17)):
        a=asin(w/r)
        row=[]
        for side in (-1,1):
            for j in range(13):
                t=a+(pi-2*a)*j/12
                row.append(len(m.vertices))
                m.vertices.append(Vector((r*side*cos(t),r*side*sin(t),z))*radius)
        rings.append(row)
    for k,(lo,hi) in enumerate(zip(rings,rings[1:])):
        for i in range(26):
            if k and i in (12,25):
                continue
            j=(i+1)%26
            m.face((lo[i],lo[j],hi[j],hi[i]),BRASS,True)
        if k:
            for j in (0,13):
                m.face((lo[j+12],lo[j],hi[j],hi[j+12]),DARK)
    m.face(reversed(rings[0]),BRASS)
    m.face([rings[1][k] for k in (0,12,13,25)],DARK)
    m.face(rings[-1][:13],BRASS)
    m.face(rings[-1][13:],BRASS)
    shift(m,first,pos,angles)


def base(m):
    # I filetti sono fasce del profilo stesso. Nessuna lamina libera sugli angoli.
    profile=[(14,1.10),(14.12,.64),(14.43,.2),(14.92,.025),(15.11,0),
             (15.25,0),(15.43,0),(15.55,.09),(15.69,.09),(15.85,0),
             (19.16,0),(19.39,0),(19.59,.05),(19.72,.05),(19.81,0),
             (20.36,0),(20.68,.125),(20.85,.45)]
    rings=[[(x,y,z) for x,y in outline(222.8-2*r,72.4-2*r,7.5-r,12)] for z,r in profile]
    f=len(m.faces)
    m.loft(NUT,rings)
    m.wood.append((f,rings))
    for k in (5,10,12):
        for j in range(len(rings[0])):
            m.surface[f+k*len(rings[0])+j]=(BRASS,True)
    mark(m,"frame")
    # Piano della seduta. Le pareti laterali lasciano le sedi per la piega dei braccioli.
    m.box(WOOD,(0,-5.95,21.41),(196.12,59.86,1.12),3.7,.45,8)
    mark(m,"support")
    m.box(PILE,(0,-5.95,23.535),(196.26,60.27,3.13),3.6,1.41,8)
    mark(m,"deck")
    # Pannelli inferiori bordati da un nastro. Le traverse lasciano libere le piastre.
    for j,x in enumerate(BAYS):
        m.box(TWILL,(x,0,13.775),(59.8,42.4,.45),3.64,.18,7)
        for k in (-1,1):
            m.box(THREAD,(x,k*19.86,13.541),(56.4,.24,.051),.11,.02)
        mark(m,f"lining{j}")
    for x in (-32.8,32.8):
        m.box(NUT,(x,0,12.95),(4.86,66.4,2.1),1.25,.55,5)
        for side in (-1,1):
            for y in (16.4,30.7):
                groove(m,(x,side*y,11.9),(180,0,x+y),.426)
        mark(m,f"beam{x}")
    m.box(NUT,(0,0,13.415),(22.5,6.6,.27),1.6,.084,6)
    m.box(BRASS,(0,0,13.24),(21.72,5.82,.11),1.39,.047,6)
    for x in (-9.49,9.49):
        groove(m,(x,0,13.17),(180,0,x*2),.36)
    for i,h in enumerate((.8,1.85,1.16,3.25,2.29,3.74,2.71,1.35,2.29,1.18,.77)):
        m.box(NUT,((i-5)*.81,0,13.166),(.428,h,.065),.201,.016,4)
    mark(m,"signature")
    for j,x in enumerate((-94.,0.,94.)):
        for s in (-1,1):
            tag=f"{j}_{s}"
            def center(z):
                return x*(1+(14-z)*.0024), s*(26.15+(14-z)*.18)
            def leg_piece(name,slot,levels):
                m.loft(slot,[[(center(z)[0]+r*cos(a),center(z)[1]+r*sin(a),z)
                              for a in [tau*i/40 for i in range(40)]] for z,r in levels])
                mark(m,name+tag)
            leg_piece("felt",DARK,((0,1.78),(.04,1.855),(.22,1.855),(.29,1.8)))
            leg_piece("shoe",BRASS,((.29,1.925),(.36,2.025),(.54,2.091),(3.36,2.31),
                                    (3.47,2.26),(3.59,2.28),(3.65,2.36),(3.92,2.37),(4,2.31)))
            leg_piece("wood",WOOD,((4,2.31),(4.07,2.37),(5,2.46),(11.41,3.046),(12.48,3.12)))
            leg_piece("socket",BRASS,((12.48,3.12),(12.55,3.23),(12.98,3.24),(13.14,3.16),
                                      (13.22,3.13),(13.31,3.23),(13.37,3.26)))
            leg_piece("plate",DARK,((13.37,4.59),(13.5,4.72),(13.85,4.72),(14,4.58)))
            for i in range(4):
                a=tau*(i+.5)/4
                u,v=center(13.37)
                groove(m,(u+3.99*cos(a),v+3.99*sin(a),13.37),(180,0,27*i+x),.326)
            mark(m,"bolts"+tag)


def lean(z):
    return 24.05+.175*(z-21)


def grille(m):
    def bar(x,z0,z1,w,d,rounding,label,slot=NUT,offset=0):
        k=len(m.vertices)
        roll=.28 if label in ("lower","upper") else min(rounding*.56,.42)
        m.box(slot,(x,offset+d/2,(z0+z1)/2),(w,d,z1-z0),rounding,roll,5)
        for p in m.vertices[k:]:
            p.y+=lean(p.z)
        mark(m,label)
    bar(0,20.85,26.8,196.45,3.34,.83,"lower")
    bar(0,73.75,78.75,196.45,3.34,.81,"upper")
    bar(0,75.44,75.71,193.9,.18,.066,"rail_inlay",BRASS,3.31)
    for j,x in enumerate((-95.77,-32.8,32.8,95.77)):
        bar(x,26.8,73.75,4.64,3.26,.65,f"post{j}",WOOD)
        for z in (24.07,76.94):
            groove(m,(x,lean(z)+3.345,z),(-99.926,0,0),.492)
            mark(m,f"cap{j}_{z}")
    for j,x in enumerate(BAYS):
        for k in range(-2,3):
            bar(x+k*10.08,26.8,73.75,3.16,2.36,.74,f"slat{j}_{k}",WOOD)


def arms(m,side):
    x=side*ARM
    # Legno piegato con lo stesso raggio neutro ai due gomiti.
    path=[(-27.8,20.85,0,1),(-27.8,22,0,1),(-27.8,48.8,0,1)]
    for cy,start in ((-18.4,0),(15.6,pi/2)):
        for i in range(1 if start==0 else 0,25):
            a=start+i*pi/48
            path.append((cy-9.4*cos(a),48.8+9.4*sin(a),sin(a),cos(a)))
    path.extend([(25.,22.,0,-1),(25.,20.85,0,-1)])
    cross=outline(11.9,4.4,1.05,6)
    # Sul fianco esterno della piega si apre una gola centrale per l'ottone.
    section=[]
    for i,(u,v) in enumerate(cross):
        section.append((u,v))
        if i in (13,27):
            section.extend([(u,h*(1 if i==27 else -1)) for h in (-.26,-.174,.174,.26)])
    rings=[[(x+u,y+dz*v,z-dy*v) for u,v in section] for y,z,dy,dz in path]
    start=len(m.faces)
    m.loft(NUT,rings)
    m.grain.append((start,rings))
    for k in range(len(rings)-1):
        m.surface[start+len(section)*k+(15 if side<0 else 33)]=(BRASS,True)
    mark(m,"arm"+str(side))
    for y in (-27.8,25):
        for z in (26.1,46.6):
            # La rosetta si ferma prima dei raccordi della sezione.
            a=len(m.vertices)
            m.tube(BRASS,[(0,0,h,r) for h,r in ((-.045,1.018),(.064,1.064),(.15,.952),(.184,.768))],36)
            m.tube(DARK,[(0,0,.18,.68),(0,0,.223,.702)],24)
            groove(m,(0,0,.218),(0,0,32+side*z),.548)
            shift(m,a,(x+side*5.95,y,z),(0,90*side,0))
            mark(m,f"boss{side}_{y}_{z}")
    # Inserto a sella su un tratto piano, con orlo realmente sagomato.
    prof=[(60.4,.88),(60.49,.62),(60.66,.3),(60.88,.12),(61.14,.075),
          (61.3,.136),(61.38,.025),(61.48,0),(61.56,.058),(61.61,.124),
          (61.96,.14),(62.56,.32),(63.14,.78),(63.55,1.37),(63.81,2.1),(63.94,3.3)]
    rings=[[(x+u,-1.4+v,z) for u,v in outline(10.24-2*r,32.1-2*r,4.4-r,9)] for z,r in prof]
    start=len(m.faces)
    m.loft(PILE,rings)
    for k in range(5,9):
        for i in range(len(rings[0])):
            m.surface[start+k*len(rings[0])+i]=(THREAD,True)
    mark(m,"pad"+str(side))


def back(m,j,x):
    # Sezione del dorso. Le quattro gole aprono cinque coste più piene al centro.
    def row(z,w,d):
        line=[]
        top=min(1.,max(0.,(z-72)/13))
        crown=top*top
        for i in range(129):
            u=(i-64)/64
            t=28*u
            v=t/7
            dx=(v%2-1)*7
            dy=z-55
            channel=(.5-.5*cos(v*pi))**3.25
            pull=exp(-(dx/3)**2-(dy/3.5)**2)
            fold=exp(-((abs(dy)-abs(dx)*(.93+.19*sin(j+v)))/.695)**2-(dx*dx+dy*dy)/59)
            crease=exp(-((abs(dx)-.34*abs(dy)+.22*sin(v*9+j))/.395)**2-(dx*dx+dy*dy)/52)
            channel*=2.38+.11*sin(z*.158+j)-.32*crown
            ripple=.075*sin(z*.5+v+j)*sin(v*4.1-z*.15)
            bulge=15.15+.52*(1-u*u)-channel-1.42*pull-1.1*fold-.57*crease+ripple
            zz=z+crown*(2.42*(1-u*u)-.48*channel)
            line.append((x+w*t,lean(zz)-7.56+(7.56-bulge)*d,zz))
        # Il lato posteriore resta piano dove appoggia sulla griglia.
        for k,(sx,sy) in enumerate(((1,-1),(1,1),(-1,1),(-1,-1))):
            for i in range(1 if k==0 else 0,10 if k==3 else 11):
                a=(k-1+i/10)*pi/2
                line.append((x+w*(28*sx+4.49*cos(a)),lean(z)-7.56+d*(3.14*sy+4.49*sin(a)),z))
            if k==1:
                for i in range(1,128):
                    u=1-i/64
                    zz=z+2.42*crown*(1-u*u)
                    line.append((x+w*28*u,lean(zz)-7.56+d*7.63,zz))
        return line
    levels=[(25.1,.906,.69),(25.44,.95,.8),(26.42,.98,.92),
            (28,.993,.98),(30,.997,1.)]
    levels+=[(z,1,1.) for z in (33,37,41,44,46,47,48,49,50,51,52,53,54,54.5,55,
                                  55.5,56,57,58,59,60,61,62,63,64,66,69,72,74)]
    levels+=[(76,.998,.998),(77,.995,.99),(78,.992,.976),(79,.987,.952),
             (80,.978,.917),(81,.963,.851),(82,.946,.766),(83,.922,.65),
             (83.77,.893,.53),(84.42,.861,.365),(84.78,.818,.216),(84.93,.79,.091)]
    rows=[row(*level) for level in levels]
    start=len(m.faces)
    m.loft(PILE,rows)
    # Ponti corti fra le due facce del colmo, al posto del ventaglio verso il centro.
    bottom,top=m.faces[-2:]
    del m.faces[-2:],m.surface[-2:]
    for rim,sign in ((bottom[::-1],-1),(top,1)):
        for i in range(128):
            m.face((rim[i],rim[i+1],rim[276-i],rim[277-i])[::sign],PILE,sign>0)
        m.face(rim[128:150][::sign],PILE,True)
        m.face((rim[277:]+rim[:1])[::sign],PILE,True)
    mark(m,f"back{j}")
    mesh=surface(m,start)
    for k,i in enumerate((16,48,80,112)):
        # Le due asole si chiudono nella testa rivestita. Il filo entra nella fodera.
        u,v,h=rows[levels.index((55,1,1.))][i]
        first=len(m.vertices)
        m.tube(PILE,[(0,0,t,r) for t,r in
               ((-.71,.72),(.32,1.01),(.65,1.06),(.85,.96),(.97,.71),(1.05,.26))],32)
        m.collar(THREAD,(0,0,.544),(0,0,1),1.073,.984,.115,32)
        for side in (-1,1):
            m.tube(THREAD,[(t,side*t,z,.061) for t,z in
                 ((-.33,.88),(-.28,1.043),(-.12,1.087),(.12,1.087),(.28,1.043),(.33,.88))],6)
        shift(m,first,(u,v,h),(80.07,0,0))
        mark(m,f"button{j}_{k}")
    return mesh


def soft_shape(m,key,w,d,phase,seat=False):
    # Profilo in scala reale. I due cordoni sono parte della fodera, anche sugli spigoli.
    n=160
    power=7.8 if seat else 4.25
    def point(a,r,z):
        u,v=cos(a),sin(a)
        scale=r/(abs(u)**power+abs(v)**power)**(1/power)
        x,y=u*w*.5*scale,v*d*.5*scale
        ridge=exp(-((r-.873)/.115)**2)
        f=a*17+.82*sin(3*a+phase)+.47*sin(a*7-phase)+7*r+phase
        crease=(.5+.5*cos(f))**7
        side=.15*sin(11*a+phase)+.12*sin(17*a-phase)
        if seat:
            press=max(0,z-14)*.224
            z+=press*(ridge*(.155*sin(3*f)-(.74+1.46*abs(u*v))*crease)
                      -.63*exp(-(r/.52)**2)+.066*sin(5*a+phase)*r-.014*y)
            y+=max(0,v*scale)**2*.175*(z-8.9)
            x+=side*.54*r**5
        else:
            body=max(0,z)*.128
            z+=body*(ridge*(.32*sin(f)-1.12*crease)-2.34*exp(-(r/.212)**2)
                     -.72*exp(-((r-.28)/.247)**2)*(.5+.5*sin(a*8+phase+r*5))**6)
            y+=r**4*(side+.246*sin(a*5+phase))
            x+=r**4*.22*sin(9*a+phase)
        return x,y,z
    if seat:
        levels=[(.78,0),(.873,0),(.933,.24),(.958,.72),(.979,1.73),(.988,2.77),
                (.987,3.54),(.994,3.62),(.999,3.79),(.998,3.98),(.993,4.12),(.987,4.16),
                (.993,5.63),(.996,8.48),(.994,10.7),(.989,12.84),(.985,13.43),
                (.991,13.51),(.995,13.68),(.995,13.85),(.991,14.01),(.984,14.08),
                (.979,14.56),(.971,15.08),(.963,15.51),(.949,16.06),(.928,16.54),
                (.902,16.94),(.878,17.26),(.847,17.53),(.81,17.75),(.768,17.97),
                (.703,18.19),(.634,18.36),(.557,18.52),(.476,18.66),(.364,18.79),
                (.257,18.92),(.137,18.99),(.05,19)]
        bands=(*range(6,11),*range(16,21))
        seam=22
    else:
        levels=[(.11,-7.72),(.39,-7.29),(.64,-6.43),(.79,-5.34),(.89,-4.06),
                (.946,-2.83),(.97,-1.98),(.983,-1.17),(.987,-.47),(.984,-.285),
                (.995,-.22),(1.003,-.07),(1.003,.07),(.995,.22),(.984,.285),
                (.987,.47),(.983,1.17),(.97,1.98),(.946,2.83),(.92,3.57),
                (.89,4.06),(.85,4.68),(.817,5.12),(.79,5.34),(.741,5.8),(.69,6.17),
                (.64,6.43),(.589,6.71),(.534,6.9),(.45,7.16),(.39,7.29),(.345,7.42),
                (.298,7.53),(.26,7.61),(.215,7.68),(.17,7.72),(.13,7.75),
                (.09,7.79),(.06,7.82),(.025,7.83)]
        bands=range(9,14)
        seam=16
    rings=[[point(tau*i/n,r,z) for i in range(n)] for r,z in levels]
    start=len(m.faces)
    m.loft(PILE if seat else TWILL,rings)
    end_faces(m,PILE if seat else TWILL)
    for k in bands:
        for i in range(n):
            m.surface[start+k*n+i]=(THREAD,True)
    mark(m,key)
    return rings[seam]


def stitches(m,key,ring,front):
    # Le estremità affondano nella stoffa. Il passo segue i segmenti della cucitura.
    path=[Vector(p) for p in ring]
    path.append(path[0])
    step=1.11 if front else 1.24
    perimeter=sum((b-a).length for a,b in zip(path,path[1:]))
    step=perimeter/round(perimeter/step)
    offset=step/2
    for p,q in zip(path,path[1:]):
        edge=q-p
        t=edge.normalized()
        out=t.cross(Vector((0,0,1))).normalized()
        while offset<edge.length:
            at=p+t*offset
            m.tube(THREAD,[(*(at+t*(k*step)+out*h),r) for k,h,r in
                   ((-.36,-.105,.036),(-.205,.038,.057),(.205,.038,.057),(.36,-.105,.036))],5)
            offset+=step
        offset-=edge.length
    mark(m,key)


def seat(m,j,x):
    first=len(m.vertices)
    start=len(m.faces)
    ring=soft_shape(m,f"seat{j}",65.12,48.1,j*2.013,True)
    end=len(m.faces)
    stitches(m,f"seam{j}",ring,True)
    shift(m,first,(x,-13.45,DECK),(0,0,0))
    return BVHTree.FromPolygons(m.vertices,m.faces[start:end])


def embroidery(m,key,tree):
    # Riportare ogni punto sui triangoli reali prima di posare il guanciale.
    def face(x,y):
        hit=tree.ray_cast(Vector((x,y,14)),Vector((0,0,-1)))[0]
        if hit is None:
            raise ValueError((x,y))
        return hit.z
    def thread(xy,r):
        path=[]
        for i,(x,y) in enumerate(xy):
            z=face(x,y)+r*(-.61 if i in (0,len(xy)-1) else .51)
            path.append((x,y,z,r))
        m.tube(THREAD,path,6)
    # Quattro ventagli attorno al bottone, radiali a doppio contorno.
    for quadrant in range(4):
        a=quadrant*pi/2
        def local(u,v):
            return u*cos(a)-v*sin(a),u*sin(a)+v*cos(a)
        for radius in (9.74,10.48,10.99):
            angles=[-.806+1.612*i/36 for i in range(37)]
            thread([local(radius*sin(t),1.85+radius*cos(t)) for t in angles],.115 if radius==10.48 else .078)
        for i in range(-4,5):
            angle=.193*i
            thread([local(r*sin(angle),1.85+r*cos(angle))
                    for r in (1.43+j*.365 for j in range(23))],.078 if i%2 else .098)
        for i in range(3):
            r=5.28+.57*i
            thread([local(10.98-r*cos(a),10.98-r*sin(a)) for a in
                    (.16+1.25*j/17 for j in range(18))],.081)
    mark(m,key)
    z=face(0,0)
    m.tube(THREAD,[(0,0,z+t,r) for t,r in
           ((-.47,1.08),(.44,1.24),(.64,1.28),(.788,1.14),(.926,.86),(.994,.35))],36)
    for s in (-1,1):
        m.tube(TWILL,[(t,t*s,z+h,.076) for t,h in
               ((-.457,.78),(-.39,.966),(-.25,1.045),(.25,1.045),(.39,.966),(.457,.78))],7)
    mark(m,"knot"+key[-1])


def pillow(m,j,seat_tree,back_tree):
    first=len(m.vertices)
    start=len(m.faces)
    ring=soft_shape(m,f"pillow{j}",34.9 if j==0 else 35.9,36.3 if j==0 else 31.7,1.8*j)
    skin=len(m.vertices)
    tree=surface(m,start)
    stitches(m,f"binding{j}",ring,False)
    embroidery(m,f"fans{j}",tree)
    shift(m,first,(0,0,0),(0,0,8.5 if j==0 else -6.5))
    shift(m,first,(-76.5 if j==0 else 76.8,0,60),(70 if j==0 else 67,0,10 if j==0 else -11))
    pts=m.vertices[first:skin]
    # Scaricare il peso sulle due superfici effettive, comprimendo leggermente la stoffa.
    for axis,mesh,sign in ((2,seat_tree,-1),(1,back_tree,1),(2,seat_tree,-1),(1,back_tree,1)):
        direction=Vector((0,sign if axis==1 else 0,sign if axis==2 else 0))
        def gap(p):
            origin=p-direction*25
            hit=mesh.ray_cast(origin,direction,60)[0]
            return (hit[axis]-p[axis])*sign if hit is not None else 99
        delta=min(map(gap,pts))
        assert abs(delta)<18
        for p in m.vertices[first:]:
            p[axis]+=sign*(delta+(.73 if axis==2 else .16))
    # Il piccolo tratto di stoffa sul sedile si schiaccia adagiandosi sul velluto.
    for p in m.vertices[first:]:
        if p.z<45:
            hit=seat_tree.ray_cast((p.x,p.y,51),(0,0,-1))[0]
            if hit is not None and p.z-hit.z<.71:
                depth=p.z-hit.z+.73
                p.z=hit.z-.072+.08*depth+.3215*depth**2


def bent_uv(obj,m):
    uv=obj.data.uv_layers.active
    # Il listello gira senza cambiare asse di proiezione a metà del raccordo.
    for start,rings in m.wood:
        n=len(rings[0])
        acc=[0.]
        for i,a in enumerate(rings[7]):
            acc.append(acc[-1]+(Vector(a)-Vector(rings[7][(i+1)%n])).length*.01)
        for k in range(len(rings)-1):
            v,w=rings[k][0][2]*.01,rings[k+1][0][2]*.01
            for i in range(n):
                tex=((acc[i],v),(acc[i+1],v),(acc[i+1],w),(acc[i],w))
                for loop,co in zip(obj.data.polygons[start+k*n+i].loop_indices,tex):
                    uv.data[loop].uv=co
    for start,rings in m.grain:
        n=len(rings[0])
        length=[0.]*n
        across=[0.]
        for i in range(n):
            across.append(across[-1]+(Vector(rings[0][i])-Vector(rings[0][(i+1)%n])).length*.01)
        for k,(a,b) in enumerate(zip(rings,rings[1:])):
            new=[l+.01*(Vector(p)-Vector(q)).length for l,p,q in zip(length,a,b)]
            for i in range(n):
                j=(i+1)%n
                span=((length[i],across[i]),(length[j],across[i+1]),(new[j],across[i+1]),(new[i],across[i]))
                for loop,coord in zip(obj.data.polygons[start+k*n+i].loop_indices,span):
                    uv.data[loop].uv=coord
            length=new


def build(name):
    m=Model()
    m.parts=[]
    m.grain=[]
    m.wood=[]
    base(m)
    grille(m)
    for s in (-1,1):
        arms(m,s)
    for j,x in enumerate(BAYS):
        rear=back(m,j,x)
        bottom=seat(m,j,x)
        if j!=1:
            pillow(m,j,bottom,rear)
    # Quattro volumi originali, con la compensazione del perno del primo modello.
    m.collision((0,.369,28.6),(197,74.4,29.2))
    m.collision((0,24.419,63.6),(196,26.4,40.8))
    for sign in (-1,1):
        m.collision((105*sign,.419,38.8),(13,69,49.6))
    obj=m.finish(name,390000)
    bent_uv(obj,m)
    n=0
    for tag,end in m.parts:
        obj.vertex_groups.new(name=tag).add(list(range(n,end)),1.,'REPLACE')
        n=end
    assert n==len(m.vertices)
    return obj


if __name__=="__main__":
    export_static(__file__,build)
