"""087 · Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.
Centimetri. Origine al pavimento, asse del colletto.
"""
import sys
from pathlib import Path
from math import sin, cos, pi, tau, exp, floor
from random import Random
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

UP=Vector((0,0,1))
GOLD,WOOD,CUP,DARK,TEAL="MI_Ottone","MI_Noce","MI_Ceramica","MI_Metallo","MI_Smalto"
BARK,PEAT,COIR="MI_Corteccia","MI_Torba","MI_FibraSecca"
LEAF,DEEP,LIME,STEM="MI_Foglia","MI_Lamina","MI_Germoglio","MI_Stelo"


def radial(a):
    return Vector((cos(a),sin(a),0))


def wheel(m,slot,profile,n=144,flutes=0,closed=False):
    # Filetti della stessa superficie. La vena del noce gira senza cambiare asse.
    rings=[]
    start=len(m.faces)
    for row in profile:
        z,r=row[:2]
        amplitude=row[2] if len(row)>2 else 0
        ring=[]
        for i in range(n):
            a=tau*i/n
            rib=1-2*(.5+.5*cos(flutes*a))**1.65
            ring.append(radial(a)*(r+amplitude*rib)+UP*z)
        rings.append(ring)
    m.loft(slot,rings,closed=closed)
    for j,row in enumerate(profile[1:]):
        if len(row)>3:
            for k in range(n):
                m.surface[start+j*n+k]=(row[3],True)
    if slot==WOOD:
        m.logs.append((start,profile,n))


def mark(m,key,parent=''):
    m.parts.append((key,len(m.vertices),parent))


def planter(m,name):
    # Feltro anulare, fondo avvitato e firma a onda incassata.
    wheel(m,DARK,[(0,13.43),(.05,13.51),(.28,13.51),(.28,11.86),(.05,11.86),(0,11.93)],closed=True)
    mark(m,'felt')
    wheel(m,WOOD,[(.28,13.9),(.33,14.24),(.48,14.57),(.7,14.79),(.96,14.89),
          (1.11,14.89),(1.15,14.93,0,GOLD),(1.64,14.93,0,GOLD),(1.68,14.89,0,GOLD),
          (1.93,14.89),(2.32,14.68),(2.89,13.98),(3.23,13.34),(3.37,12.58),
          (3.4,12.41),(3.36,12.24),(3.28,12.15),(3.28,11.99,0,GOLD),
          (3.37,11.86),(3.47,11.26),(3.58,10.53),(3.81,10.09),(4.16,9.58),
          (4.39,9.4),(4.43,9.25)],192)
    mark(m,'base','felt')
    wheel(m,DARK,[(.074,9.57),(.094,9.7,0,GOLD),(.16,9.79,0,GOLD),(.28,9.79)],128)
    mark(m,'plate','base')
    for j in range(6):
        a=tau*j/6
        start=len(m.vertices)
        m.tube(GOLD,[(0,0,z,r) for z,r in ((.034,.23),(.047,.285),(.074,.31))],24)
        for v in m.vertices[start:]:
            v+=radial(a)*8.71
        mark(m,f'screw{j}','plate')
        m.box(DARK,(*((radial(a)*8.71).xy),.032),(.427,.047,.012),.019,.005,3,rotation=(0,0,j*47))
        mark(m,f'cut{j}',f'screw{j}')
    for j,h in enumerate((.47,1.27,2.38,1.15,3.11,4.14,2.74,1.11,2.1,1.19,.47)):
        m.box(GOLD,((j-5)*.49,0,.056),(.249,h,.036),.11,.013,4)
        mark(m,f'sign{j}','plate')
    wheel(m,WOOD,[(4.43,8.94),(4.49,9.13),(4.6,9.21),(4.73,9.21),(4.89,9.14),
         (5.11,8.74),(5.31,8.64),(5.48,8.64),(5.6,8.72,0,GOLD),(6.1,8.72,0,GOLD),
         (6.2,8.65,0,GOLD),(6.32,8.55),(6.51,8.37),(6.8,8.29),(7.13,8.25),
         (7.94,8.21,.06),(10,8.03,.115),(16,7.49,.18),(23,6.98,.16),
         (28,6.71,.078),(29.27,6.69),(30.15,6.75),(30.83,6.91),(31.45,7.15),
         (31.7,7.39),(31.79,7.61),(31.95,7.72,0,GOLD),(32.27,7.72,0,GOLD),
         (32.39,7.59,0,GOLD),(32.49,7.46),(32.68,7.37),(32.9,7.44),
         (33.18,7.84),(33.79,8.48),(34.41,9.45),(34.92,10.52),(35.08,11.41),
         (35.21,11.72),(35.44,11.89),(35.55,11.89),(35.66,11.77),(35.8,11.77),
         (35.92,11.91,0,GOLD),(36.62,11.91,0,GOLD),(36.81,11.82,0,GOLD),
         (36.94,11.61),(37,11.36)],192,24)
    mark(m,'column','base')
    # Coppa cava, parete interna, fondo e labbro risvoltato.
    wheel(m,CUP,[(37,10.91),(37.065,11.18),(37.26,11.43),(37.5,11.45),
          (37.59,11.52,0,GOLD),(37.81,11.52,0,GOLD),(37.9,11.46),
          (38.11,11.56),(38.53,12.43,.064),(39.51,13.96,.29),
          (40.8,15.17,.54),(43.24,16.58,.67),(46.74,17.92,.76),
          (50.47,18.86,.785),(54.68,19.52,.766),(57.52,19.87,.63),
          (59.14,20.082,.41),(59.87,20.19,.235),(60.29,20.28,.071),
          (60.56,20.34),(60.71,20.41),(60.81,20.55,0,GOLD),(61.07,20.55,0,GOLD),
          (61.17,20.43,0,GOLD),(61.29,20.43,0,TEAL),(62.56,20.43,0,TEAL),
          (62.67,20.43,0,TEAL),(62.74,20.62,0,GOLD),(63.03,20.62,0,GOLD),
          (63.13,20.51,0,GOLD),(63.25,20.58),(63.43,20.77),(63.73,20.8),
          (63.98,20.72),(64.19,20.5),(64.3,20.21),(64.3,19.63),
          (64.19,19.36),(64.02,19.24),(63.74,19.19),(60,19.05),
          (57.2,18.81),(52,18.14),(47,16.95),(43.78,15.5),
          (41.24,13.89),(39.85,12.35),(39.41,10.87),(39.4,9.97)],288,24)
    mark(m,'vase','column')
    # Losanghe a sbalzo sulla fascia, ciascuna ritorna sotto lo smalto.
    for j in range(96):
        a=tau*j/96
        width=.56 if j%2==0 else .19
        height=.52 if j%2==0 else .205
        t=UP.cross(radial(a))
        rings=[]
        for r,q in ((20.395,1),(20.468,.923),(20.502,.67),(20.533,.23)):
            o=radial(a)*r+UP*61.92
            rings.append([o+t*(width*q*u)+UP*(height*q*v) for u,v in
                          ((1,0),(.07,.96),(0,1),(-.07,.96),(-1,0),(-.07,-.96),(0,-1),(.07,-.96))])
        m.loft(GOLD,rings,False)
        mark(m,f'inlay{j}','vase')
    for i,profile in enumerate(([(0,14.8),(36.7,8.7)],[(36.7,11.5),(43,17.2),(52,20.1),(64,20.8)])):
        hull=Model()
        wheel(hull,CUP,profile,18)
        hull.finish(f"UCX_{name}_{i:02}",160).data.materials.clear()


def substrate(m,roots):
    # Il nucleo della zolla chiude la cavità. Granuli appoggiati alla superficie reale.
    rng=Random(87)
    f=len(m.faces)
    rings=[]
    for j,(z,r,d) in enumerate([(39.4,9.52,0),(39.65,11,.05),(41,13.42,.09),
          (44,15.53,.1),(47,16.97,.1),(52,18.16,.11),(57.2,18.83,.11),
          (60,19.07,.08),(61.83,19.16,.125)]+[(62.02+.039*i,18-i,.273) for i in range(18)]):
        row=[]
        for i in range(96):
            a=tau*i/96
            dz=d*(.43*cos(7*a+j*.8)+.3*sin(13*a-j)+rng.uniform(-.51,.51))
            row.append(radial(a)*r+UP*(z+dz))
        rings.append(row)
    m.loft(PEAT,rings)
    # Separare la calotta prima di aggiungere triangoli ai fianchi.
    inner=m.faces.pop()
    m.surface.pop()
    assert len(inner)==96
    for j in reversed(range(f,len(m.faces)-1)):
        a,b,c,d=m.faces[j]
        m.faces[j]=(a,b,c)
        m.face((c,d,a),PEAT,True)
    # La corona interna non è piana. Il ventaglio esplicito assicura
    # che il letto di posa conservi la sua forma sul ritorno FBX.
    hub=len(m.vertices)
    m.vertices.append(UP*62.73)
    for i,idx in enumerate(inner):
        m.face((idx,inner[(i+1)%len(inner)],hub),PEAT,True)
    mark(m,'earth','vase')
    tree=BVHTree.FromPolygons(m.vertices,m.faces[f:])
    rocks=[]
    for j in range(2360):
        a=rng.uniform(0,tau)
        c=radial(a)*(18.42*rng.random()**.5)
        r=rng.uniform(.36,1.1) if j<176 else rng.uniform(.113,.365)
        if c.length+r*1.04>18.91 or any((c-p.xy.to_3d()).length<r+.51 for p in roots):
            continue
        if any((c-q).length<r+w+.02 for q,w in rocks):
            continue
        rocks.append((c,r))
        q=tree.ray_cast(c+70*UP,-UP)[0]
        u=radial(rng.random()*tau)
        v=UP.cross(u)
        w=r*rng.uniform(.385,.808)
        h=w*rng.uniform(.41,.961)
        k=rng.randrange(8)
        slot=(BARK if j<130 else (COIR if k==1 else CUP if k==2 else BARK if k<6 else PEAT))
        band=[]
        for z,scale in ((-.95,.41),(-.44,.89),(.19,1),(.76,.815),(1,.49)):
            rim=[]
            for l in range(7):
                t=tau*l/7
                rim.append(q+(u*(r*cos(t))+v*(w*sin(t)))*scale*rng.uniform(.76,1.02)+UP*h*(z+rng.uniform(-.105,.105)))
            band.append(rim)
        start=len(m.faces),len(m.vertices)
        m.loft(slot,band,slot==CUP)
        tris=[[v-start[1] for v in poly] for poly in m.faces[start[0]:]]
        if not tree.overlap(BVHTree.FromPolygons(m.vertices[start[1]:],tris)):
            undo(m,start)
            continue
        mark(m,'grit'+str(j),'earth')
    return tree


class Canopy:
    """Prova gli innesti contro i triangoli già posati, senza tranciare i lembi."""
    def __init__(self):
        self.bins={}

    @staticmethod
    def cells(points):
        bounds=[range(floor(min(c)/8),floor(max(c)/8)+1) for c in zip(*points)]
        return [(i,j,k) for i in bounds[0] for j in bounds[1] for k in bounds[2]]

    def place(self,m,start,owner=None,keep=False):
        f,v=start
        pts=m.vertices[v:]
        if not keep and max(.573576*p.x+.819152*p.y for p in pts)>41.15:
            return False
        polys=[[k-v for k in face] for face in m.faces[f:]]
        tree=BVHTree.FromPolygons(pts,polys,epsilon=.002)
        cells=self.cells(pts)
        near={key:other for cell in cells for key,other in self.bins.get(cell,())}
        if not keep and (owner not in near or not tree.overlap(near[owner])):
            return False
        if not keep and any(key!=owner and tree.overlap(other) for key,other in near.items()):
            return False
        for cell in cells:
            self.bins.setdefault(cell,[]).append((v,tree))
        return True


def undo(m,start):
    f,v=start
    del m.faces[f:],m.surface[f:],m.vertices[v:]


def laminate(m,slot,rings):
    # Triangolazione speculare sulle due pagine. La stessa diagonale impedisce
    # a un bordo molto sottile di attraversare la pagina opposta in torsione.
    first=len(m.vertices)
    m.vertices.extend(v for ring in rings for v in ring)
    for k in range(len(rings)-1):
        for j in range(8):
            a=first+8*k+j
            b=first+8*k+(j+1)%8
            if j<4:
                m.face((a,b,b+8),slot,True)
                m.face((b+8,a+8,a),slot,True)
            else:
                m.face((a,b,a+8),slot,True)
                m.face((b,b+8,a+8),slot,True)
    for i,step in ((first,-1),(first+8*(len(rings)-1),1)):
        for f in ((0,1,7),(1,2,6),(6,7,1),(2,3,5),(5,6,2),(3,4,5)):
            m.face(tuple(i+v for v in f[::step]),slot,False)


def pinnule(m,grid,key,owner,at,tan,across,side,length,width,angle,seed,slot,tip=False):
    # Costa e due pagine unite. La base allargata è asimmetrica sul lato apicale.
    origin=(len(m.faces),len(m.vertices))
    u=across*side
    normal=tan.cross(across).normalized()
    wave=sin(seed*2.7)
    bladed=((0,.082),(.042,.425),(.103,.926),(.165,1.02),(.293,.89),
            (.406,.87),(.496,.909),(.587,.786),(.664,.751),(.742,.629),(.807,.599),
            (.889,.412),(.954,.21),(1,.028))
    # Inclina prima il lembo. Solo in corrispondenza di un ostacolo si riduce la lunghezza.
    for scale,tilt,narrow in ((1,0,1),(1,.19,.93),(.95,-.225,.94),(.88,.04,.78),
                              (.81,-.36,.79),(.735,.375,.68),(.55,.12,.6),(.29,-.19,.47)):
        forward=(tan if tip else (u+tan*angle+normal*tilt).normalized())
        y=forward.cross(tan if not tip else across).normalized()
        if not tip:
            y*=-side
        x=y.cross(forward).normalized()
        if tip:
            y=normal
            x=across
        rings=[]
        for t,w in bladed:
            ell=length*scale
            h=w*width*narrow
            ripple=sin(seed+t*19.4)
            mid=at+forward*(ell*t)+y*(ell*t*(.144+.084*wave-(.227+.099*wave)*t)
                +.033*ripple*t)+tan*(0 if tip else ell*.132*t*t)
            bend=(.1*wave+.245*sin(seed*.9+4*t))*h
            ridge=.014+.052*w*narrow
            row=[]
            for b,d in ((1,0),(.162,.632),(0,1.12),(-.162,.632),(-1,0),
                        (-.162,-.52),(0,-.689),(.162,-.52)):
                q=b*h*(1+(.168*exp(-((t-.129)/.075)**2) if b*side<0 else -.029))
                curl=abs(b)**1.72*h*(.13+.147*sin(t*16+seed+b))
                row.append(mid+x*q+y*(ridge*d+b*bend+curl))
            rings.append(row)
        laminate(m,slot,rings)
        if grid.place(m,origin,owner):
            mark(m,key)
            m.blades.append((origin[0],bladed,slot,seed))
            return True
        undo(m,origin)
    return False


def spread(j):
    # La fronda si raddrizza, si distende e ricade.
    tier=0 if j<10 else 1 if j<19 else 2 if j<26 else 3
    k=j-(0,10,19,26)[tier]
    n=(10,9,7,5)[tier]
    a=tau*k/n+(.247,.491,.909,1.53)[tier]+.095*sin(4.5*j)
    R=radial(a)
    A=UP.cross(R)
    r=(12.9,9.3,6.45,3.98)[tier]+.53*cos(j*2.3)
    end=(39,37,29.3,16.9)[tier]+3.48*cos(j*3.49)
    fall=(57,80,103,123)[tier]+8*cos(4.16*j)
    height=(100,115,128,134)[tier]+3.33*sin(j*6.9)
    lean=sin(j*3.48)*4.1
    # Quarto giro di fronde brevi sulla spalla. Lascia libero il retro verso la parete.
    if j>=31:
        tier=0
        a=tau*(j-31)/8+.514+.055*sin(j*2.7)
        R=radial(a)
        A=UP.cross(R)
        r=15.18+.319*sin(j)
        end=29.3+2.7*cos(j*3.1)
        height=85+3*sin(j*5.4)
        fall=53.4+5.8*sin(j*3.8)
    elif tier<3:
        facing=R.x*.573576+R.y*.819152
        end+=(1-max(0,facing))*(7.2+3.475*sin(5.54*j))
        end=min(end,38.94/max(.01,facing))
        fall+=4.24*sin(j*9.67)
        lean*=1.472
    def pos(t):
        a,b,c,d=(1-t)**3,3*(1-t)**2*t,3*t*t*(1-t),t**3
        out=a*r+b*(r+3.12)+c*(end-(.5,2,7,10)[tier])+d*end
        z=a*61.47+b*(height-11)+c*height+d*fall
        return R*out+UP*z+A*(lean*t*t+.864*t*sin(5*t+j))
    pts=[pos(i/96) for i in range(97)]
    arc=[0.]
    for p,q in zip(pts,pts[1:]):
        arc.append(arc[-1]+(p-q).length)
    def sample(t):
        s=t*arc[-1]
        k=next((k for k in range(96) if arc[k+1]>=s),95)
        return pts[k].lerp(pts[k+1],(s-arc[k])/(arc[k+1]-arc[k]))
    path=[sample(i/48) for i in range(49)]
    return path,arc[-1],tier,A


def buds(m,grid,idx):
    # Il riccio emerge dal centro. Lo stelo e la spirale sono un unico tubo.
    r=3.12 if idx==0 else 2.61
    rise=134.98 if idx==0 else 119.25
    direction=radial(.13+pi*idx)
    perp=UP.cross(direction)
    base=direction*1.41+perp*1.35
    offset=direction*3.88+perp*1.99
    center=offset+UP*rise+direction*r
    curve=[(base.lerp(offset,t)+UP*(61.4+(rise-61.4)*t)+perp*.71*sin(t*tau),
            .315-.061*t) for t in (i/27 for i in range(27))]
    def curl(a):
        return center+(UP*sin(a)-direction*cos(a))*(r-a*.268)
    for i in range(90 if idx==0 else 76):
        curve.append((curl(i*.114),(.254-.00122*i)*min(1,(90-i)/6 if idx==0 else (76-i)/6)))
    start=len(m.faces),len(m.vertices)
    m.tube(LIME,[(*p,w) for p,w in curve],14)
    grid.place(m,start,keep=True)
    tag=f'bud{idx}'
    mark(m,tag,'earth')
    # Pinnule serrate sul lato interno del pastorale. Abbassare quelle via via più aperte.
    for j in range(23):
        if j<6:
            z=rise-1.42*(6-j)
            t=(z-61.4)/(rise-61.4)
            root=base.lerp(offset,t)+UP*z+perp*.71*sin(t*tau)
            towards=direction
            size=2.86-.167*j
            angle=-.67+.1*j
        else:
            a=(j-6)*.38+.045
            root=curl(a)
            towards=(center-root).normalized()
            size=min(1.47,(center-root).length*.423)
            angle=.01
        local=towards.cross(perp)
        for side in (-1,1):
            begin=len(m.faces),len(m.vertices)
            for reduce in (1.,.71,.42):
                rings=[]
                for l in range(13):
                    t=l/12
                    radius=(.016+.135*sin(pi*t)**.65)*min(1,size)
                    axis=(towards*cos(angle+t*1.65)+local*sin(angle+t*1.65)).normalized()
                    belly=axis.cross(perp)
                    p=root+size*reduce*((towards*(sin(angle+t*1.65)-sin(angle))+
                       local*(cos(angle)-cos(angle+t*1.65)))/1.65+perp*(side*.32*t))
                    rings.append([p+radius*(perp*(1.71*cos(a))+belly*sin(a)) for a in
                                  (tau*k/8 for k in range(8))])
                # I lembi si piegano ai due lati del rachide.
                for k,row in enumerate(rings):
                    for v in row:
                        v+=perp*side*(.14+.15*sin(pi*k/12))
                m.loft(LIME if (j%3 or idx) else STEM,rings)
                if grid.place(m,begin,start[1]):
                    mark(m,f'fold{idx}_{j}_{side}',tag)
                    break
                undo(m,begin)
    # Brevi squame sull'esterno delle curvature e sui tratti teneri del picciolo.
    rng=Random(731+idx)
    for j in range(209):
        i=rng.randrange(24,len(curve)-8)
        f=rng.random()
        p=curve[i][0].lerp(curve[i+1][0],f)
        r=curve[i][1]
        t=(curve[i+1][0]-curve[i][0]).normalized()
        a=rng.uniform(-1.61,1.61)
        u=perp.cross(t)*(-cos(a))+perp*sin(a)
        h=rng.uniform(.044,.12)
        root=p+u*(r-.031)
        point=p+u*(r+h)+t*(.616*h)
        begin=len(m.faces),len(m.vertices)
        m.tube(STEM if j%4 else COIR,[(*root,.0142),(*point,.0037)],5)
        if grid.place(m,begin,start[1]):
            mark(m,f'hair{idx}_{j}',tag)
        else:
            undo(m,begin)
    return base


def scales(m,grid,branches):
    # Le squame secche risalgono a spirale dalle basi delle fronde.
    rng=Random(388)
    for j,(owner,path,length,tier,across) in enumerate(branches):
        for i in range(13):
            f=(1.61+i*.25+rng.uniform(-.06,.06))/length*48
            k=int(f)
            p=path[k].lerp(path[k+1],f-k)
            t=(path[k+1]-path[k]).normalized()
            u=radial(2.4*i+1.348*j)
            u=t.cross(u).cross(t).normalized()
            v=t.cross(u)
            r=.249-.179*(f/48)**.755
            scale=rng.uniform(.31,.77)*(1.-.031*i)
            w=rng.uniform(.073,.128)
            rings=[]
            for b,d,q in ((0,-.074,.44),(.2,.041,1.),(.6,.11,.73),(1.,.229,.042)):
                center=p+t*(b*scale)+u*(r+d*scale*1.9)+v*b*.036
                rings.append([center+q*w*(v*cos(a)-u*sin(a)*.335) for a in (k*tau/6 for k in range(6))])
            start=(len(m.faces),len(m.vertices))
            m.loft(BARK if rng.random()<.673 else COIR,rings)
            if grid.place(m,start,owner):
                mark(m,f'scale{j}_{i}',f'rachis{j}')
            else:
                undo(m,start)


def foliage(m):
    grid=Canopy()
    roots=[buds(m,grid,i) for i in range(2)]
    branches=[]
    for j in range(39):
        path,length,tier,across=spread(j)
        start=len(m.faces),len(m.vertices)
        m.tube(STEM if tier<3 else LIME,[(*p,.249-.179*(i/48)**.755) for i,p in enumerate(path)],9)
        grid.place(m,start,keep=True)
        branches.append((start[1],path,length,tier,across))
        roots.append(path[0])
        mark(m,f'rachis{j}','earth')
    for j,(owner,path,length,tier,across) in enumerate(branches):
        slot=(DEEP,LEAF,LEAF,LIME)[tier]
        if j%5==1 and tier==0:
            slot=LEAF
        if j%4==0 and tier==1:
            slot=DEEP
        count=int(length/2.63)
        lo=(.097,.109,.147,.196)[tier]
        for k in range(2*count+1):
            tip=k==count*2
            side=1 if k%2==0 else -1
            q=k/(count*2)
            t=lo+(.986-lo)*q if not tip else .993
            i=int(t*48)
            at=path[i].lerp(path[i+1],t*48-i)
            tan=(path[min(48,i+2)]-path[i-1]).normalized()
            bend=.34*sin(j*.61+t*4.64)+.215*cos(1.31*j+t*8)
            axis=tan.cross(across).cross(tan).normalized()
            axis=axis*cos(bend)+tan.cross(axis)*sin(bend)
            seed=2*j+k*1.6
            scale=(.61+.56*sin(pi*q)**.67-.431*q**2)*(1-.057*tier)
            span=scale*(7.2+.63*sin(seed))
            width=length*(.986-lo)/count*(.456+.026*sin(seed))*(min(1,scale*1.58))
            swing=.184+.50*q*q+.091*cos(j+4*t)
            pinnule(m,grid,f'blade{j}_{k}',owner,at,tan,axis,side,
                    span if not tip else 2.16,width if not tip else .381,swing,seed,slot,tip)
    scales(m,grid,branches)
    return roots


def mapping(obj,m):
    uv=obj.data.uv_layers.active
    for start,profile,n in m.logs:
        for i in range(len(profile)-1):
            z,q=profile[i][0],profile[i+1][0]
            r=profile[i][1]
            if abs(q-z)<.06:
                continue
            for j in range(n):
                scale=7.6 if 4.43<=z<35 else r
                u=j/n*tau*scale*.01
                v=(j+1)/n*tau*scale*.01
                for l,p in zip(obj.data.polygons[start+i*n+j].loop_indices,
                               ((u,z*.01),(v,z*.01),(v,q*.01),(u,q*.01))):
                    uv.data[l].uv=(p[1],p[0]) if 4.43<=z<35 else p
    # Le due metà della tavola di venature seguono superficie e rovescio.
    for start,levels,slot,seed in m.blades:
        section=(1,.162,0,-.162,-1,-.162,0,.162)
        for k in range(len(levels)-1):
            for j in range(8):
                band=.75 if j>=4 else .25
                a,b,c,d=(k,j),(k,j+1),(k+1,j+1),(k+1,j)
                triangles=((a,b,c),(c,d,a)) if j<4 else ((a,b,d),(b,c,d))
                for l,tri in enumerate(triangles):
                    face=obj.data.polygons[start+16*k+j*2+l]
                    for index,(i,p) in zip(face.loop_indices,tri):
                        uv.data[index].uv=(.02+.96*levels[i][0],band+section[p%8]*.235)


def build(name):
    m=Model()
    m.parts=[]
    m.blades=[]
    m.logs=[]
    planter(m,name)
    roots=foliage(m)
    substrate(m,roots)
    obj=m.finish(name,755000)
    mapping(obj,m)
    first=0
    for key,end,parent in m.parts:
        obj.vertex_groups.new(name=key).add(list(range(first,end)),1.,'REPLACE')
        first=end
    assert first==len(m.vertices)
    return obj


if __name__=="__main__":
    export_static(__file__,build)
