"""089 · Inventario e totali, una voce per sessione, foto reali e brief prima della costruzione.
Sempre Blender MCP, comprese varianti e controlli. Tutto da primo piano. Prove UE e partita
solo a foyer completo su richiesta esplicita. Quote in cm, D positiva verso chi guarda.
"""
import sys
from math import cos, sin, tau, radians
from pathlib import Path
from random import Random

from mathutils import Vector
from mathutils.geometry import intersect_line_line_2d

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

WOOD, GOLD = "MI_Noce", "MI_Ottone"
INK, BLUE, PINE, LAKE = "MI_Schermo", "MI_Parete", "MI_Petrolio", "MI_Smalto"
CLAY, ORANGE, AMBER, CREAM = "MI_Argilla", "MI_Miele", "MI_Ocra", "MI_Avorio"
CENTERS = (-67, 0, 67)
W, H = 28.5, 47.5
BASE = 2.4


def loop(points):
    return zip(points, points[1:]+points[:1])


def rectangle(x, z, w, h):
    return [(x+u*w/2, z+v*h/2) for u, v in ((-1,-1),(1,-1),(1,1),(-1,1))]


def arc(x, z, r, a=0, b=360, n=48):
    return [(x+r*cos(t),z+r*sin(t)) for i in range(n+(b-a!=360))
            for t in (radians(a+(b-a)*i/n),)]


def inside(p, path):
    return sum((a.y>p.y)!=(b.y>p.y) and p.x<a.x+(b.x-a.x)*(p.y-a.y)/(b.y-a.y)
               for a,b in loop(path)) % 2


def overlaps(a, b):
    return (inside(a[0],b) or inside(b[0],a) or
            any(intersect_line_line_2d(u,v,s,t) is not None
                for u,v in loop(a) for s,t in loop(b)))


class Inlay:
    """Ogni ritaglio siede sulla faccia più alta già posata sotto la sua impronta."""

    def __init__(self):
        self.m = Model()
        self.layers = []
        self.parts = []
        self.title = 'telaio'

    def mark(self, angle=0):
        self.parts.append((len(self.m.vertices),self.title,radians(angle)))

    def cut(self, mat, points, t=.102, angle=0, bevel=.032, depth=None):
        p = [Vector(v) for v in points]
        if sum(a.x*b.y-b.x*a.y for a,b in loop(p)) < 0:
            p.reverse()
        if depth is None:
            x,z = map(min,zip(*p))
            X,Z = map(max,zip(*p))
            assert any(c-W<=x and X<=c+W for c in CENTERS) and -H<=z<Z<=H, (self.title,x,z,X,Z)
            depth = BASE
            for u,v,U,V,d,other in reversed(self.layers):
                if d>depth and u<X and x<U and v<Z and z<V and overlaps(p,other):
                    depth = d
            # Appoggi arretrati nei vuoti sotto i rilievi a ponte.
            # Il rettangolo di prova lascia margine anche al bisello.
            if depth>BASE and (X-x)*(Z-z)>.067:
                self.packing(p,x,z,X,Z,depth)
            self.layers.append((x,z,X,Z,depth+t,p))
        # La bisettrice arretra meno agli apici molto acuti, per non
        # ribaltare il bisello sulle punte dei cipressi e delle stelle.
        self.mark(angle)
        d = depth+t
        b = min(bevel,.38*t)
        offsets = []
        for i,v in enumerate(p):
            a,c = v-p[i-1],p[(i+1)%len(p)]-v
            limit = .19*min(a.length,c.length)
            assert limit>.0001, (self.title,i,points)
            a.normalize()
            c.normalize()
            n = Vector((-a.y-c.y,a.x+c.x))
            offsets.append(n.normalized()*min(limit,2.4*b,2*b/max(n.length,.001)))
        sections = ((depth,0),(d-b,0),(d-.2929*b,.2929),(d,1))
        self.m.loft(mat,[[(r.x,-y,r.y) for v,off in zip(p,offsets)
                          for r in (v+off*f,)] for y,f in sections],False)

    def packing(self,p,x,z,X,Z,depth):
        def distance(q,path):
            def edge(a,b):
                u=b-a
                f=max(0,min(1,(q-a).dot(u)/u.length_squared))
                return (q-(a+f*u)).length
            return min(edge(a,b) for a,b in loop(path))
        prior=[]
        for u,v,U,V,d,other in reversed(self.layers):
            if u<X and x<U and v<Z and z<V:
                prior.append((d,other))
        w,h=X-x,Z-z
        spots=[(.5,.5)]
        if max(w,h)>3:
            spots+=([(.21,.5),(.79,.5)] if w>h else [(.5,.21),(.5,.79)])
        if min(w,h)>4:
            spots+=[(.24,.25),(.76,.25),(.24,.75),(.76,.75)]
        for fx,fz in spots:
            q=Vector((x+w*fx,z+h*fz))
            if not inside(q,p):
                continue
            r=min(.65,.092*max(w,h),distance(q,p)*.59)
            floor=BASE
            for d,path in prior:
                if d<=floor:
                    continue
                if inside(q,path):
                    floor=d
                r=min(r,(distance(q,path)-.042)*.66)
                if floor>=depth or r<.031:
                    break
            if floor<depth-.001 and r>=.031:
                prev=self.title
                self.title='tassello'
                self.bar(INK,q.x,q.y,r*2,r*2,t=depth-floor,depth=floor,bevel=.004)
                self.title=prev

    def bar(self, mat, x,z,w,h, **kw):
        self.cut(mat,rectangle(x,z,w,h),**kw)

    def dot(self, mat, x,z,r, n=20, **kw):
        self.cut(mat,arc(x,z,r,n=n),**kw)

    def line(self, mat, a,b,w, **kw):
        u,v = Vector(a),Vector(b)
        s = (v-u).normalized()
        n = Vector((-s.y,s.x))*(w/2)
        self.cut(mat,[u-n,v-n,v+n,u+n],**kw)

    def streak(self, mat,x,z,w,h, **kw):
        self.cut(mat,[(x+w*u,z+h*v) for u,v in
                      ((-.5,0),(-.27,-.44),(.34,-.32),(.5,.08),(.21,.5),(-.39,.38))],**kw)

    def finish(self, name):
        obj = self.m.finish(name, 225000)
        # Orientare la vena secondo il taglio di ciascuna tessera.
        uv = obj.data.uv_layers.active.data
        mapping = []
        for i,(start,label,angle) in enumerate(self.parts):
            end = self.parts[i+1][0] if i+1<len(self.parts) else len(self.m.vertices)
            mapping.extend([(cos(angle),sin(angle),i*.173,i*.073)]*(end-start))
        for i,l in enumerate(obj.data.loops):
            c,s,du,dv = mapping[l.vertex_index]
            u,v = uv[i].uv
            uv[i].uv = (u*c+v*s+du,v*c-u*s+dv)
        return obj


def frame(a,c,index):
    # Le quattro aste hanno tagli radiali al vertice. La modanatura
    # comprende una gola scura, un filo di ottone e un listello chiaro.
    a.title='dorso'
    a.mark()
    a.m.box(WOOD,(c,-.575,0),(61.94,99.94,1.15),.19,.084,4,(90,0,0))
    a.title='cassa'
    a.bar(WOOD,c,0,57,95,t=BASE-1.15,depth=1.15,bevel=.014)
    a.title='cornice'
    for k in range(4):
        def rail(mat,profile):
            def corner(r,j):
                return rectangle(c,0,62-2*r,100-2*r)[j%4]
            a.mark(90*(k%2))
            rings=[]
            for j in (k,k+1):
                rings.append([(x,-d,z) for r,d in reversed(profile) for x,z in (corner(r,j),)])
            a.m.loft(mat,rings,False)
        rail(WOOD,[(.09,1.15),(0,1.24),(0,4.27),(.04,4.4),(.12,4.52),(.24,4.6),
                   (.36,4.64),(.94,4.64),(1.05,4.6),(1.16,4.47),(1.27,4.23),
                   (1.42,4.12),(1.56,4.09),(1.56,1.15)])
        rail(GOLD,[(.46,4.64),(.46,4.683),(.49,4.71),(.68,4.71),(.71,4.683),(.71,4.64)])
        rail(INK,[(1.56,1.15),(1.56,4.09),(1.65,4.09),(1.72,4.03),(1.75,3.98),(1.75,1.15)])
        rail(CREAM,[(1.75,1.15),(1.75,4.01),(1.82,4.08),(2.09,4.08),(2.16,4.01),(2.16,1.15)])
        rail(GOLD,[(2.16,1.15),(2.16,4.13),(2.19,4.22),(2.25,4.27),(2.34,4.29),
                   (2.43,4.27),(2.48,4.21),(2.5,4.13),(2.5,1.15)])
    # Le viti a taglio hanno due semiteste intorno a un incavo scuro.
    def screw(x,y,z,sign,angle):
        a.mark()
        a.m.rod(INK,(x,y,z),(x,y+.055*sign,z),.396,32)
        for side in (0,180):
            p = arc(x,z,.37,angle+side+6,angle+side+174,16)
            if sign<0:
                a.cut(GOLD,p,depth=-y+.055,t=.104)
            else:
                start=len(a.m.vertices)
                a.cut(GOLD,p,depth=y+.055,t=.104)
                for v in a.m.vertices[start:]:
                    v.y=-v.y
                    v.x=2*x-v.x
    for s,off in enumerate((-12,11)):
        x=c+off
        # Sezione YZ. Battuta larga 4 mm, con il risvolto a 0,8 mm
        # dal labbro opposto. Le teste rimangono fuori dalla guida.
        for label,profile in (
            ('parete',[(2,33),(2,36.64),(1.91,36.73),(1.62,36.73),(1.62,36.5),
                        (.92,36.5),(.92,37.5),(.52,37.5),(.52,36.17),
                        (.61,36.08),(1.62,36.08),(1.62,33)]),
            ('tavola',[(0,37.5),(1,37.5),(1,36.5),(1.4,36.5),(1.4,37.8),
                       (1.3,37.9),(.38,37.9),(.38,40.5),(0,40.5)])):
            a.title='staffa '+label
            a.mark()
            a.m.loft(GOLD,[[(u,y,z) for y,z in profile] for u in (x-4.4,x+4.4)],False)
        for side in (-1,1):
            a.title='viti'
            screw(x+side*3,.38,39.37,1,24+side*14+s*41)
            screw(x+side*3,1.62,33.94,-1,-48+side*22+s*32)
    for x in (c-22,c+22):
        a.title='distanziale'
        a.mark()
        a.m.tube(GOLD,[(x,y,-40,r) for y,r in ((0,1.34),(.08,1.4),(.22,1.4),(.29,1.32),
                    (.36,1.13),(.47,1.07),(1.26,1.07),(1.35,1.2),(1.46,1.2),(1.53,1.13))],40)
        a.title='feltro'
        a.mark()
        a.m.tube(INK,[(x,y,-40,r) for y,r in ((1.53,1.07),(1.94,1.07),(2,1.01))],40)
    a.title='ordine'
    a.mark()
    a.m.box(GOLD,(c,.081,-37),(7.2,3.7,.162),.52,.065,5,(90,0,0))
    a.mark()
    a.m.box(INK,(c,.187,-37),(5.15,3.17,.05),.37,.019,5,(90,0,0))
    for k in range(index):
        a.mark()
        a.m.box(GOLD,(c+.93*(k-(index-1)/2),.249,-37),(.29,1.85,.074),.12,.025,4,(90,0,0))
    for s in (-1,1):
        screw(c+3.03*s,.162,-37,1,36*s)


def landscape(a):
    def ridge(mat, line, floor=-7, angle=0):
        def sample(x):
            return next(l+(r-l)*(x-u)/(v-u) for (u,l),(v,r) in zip(line,line[1:]) if u<=x<=v)
        for c in CENTERS:
            lo,hi = c-W+.04,c+W-.04
            points = [(x,z) for x,z in line if lo+.05<x<hi-.05]
            a.cut(mat,[(lo,floor),(hi,floor),(hi,sample(hi)),*points[::-1],(lo,sample(lo))],
                  t=.098,angle=angle)
    a.title='cielo'
    for c in CENTERS:
        a.bar(CLAY,c,0,56.94,94.94,t=.08)
    ridge(ORANGE,[(-96,34),(-71,28),(-42,26),(-19,27),(24,33),(61,34),(96,31)])
    ridge(AMBER,[(-96,17),(-69,13),(-25,11),(0,14),(52,21),(96,19)])
    a.title='sole'
    for r,w in ((18.3,.28),(20.05,.14),(21.64,.18)):
        for start,end in ((4,51),(54,107),(110,171)):
            a.cut(GOLD,arc(4,15,r,start,end,32)+arc(4,15,r+w,end,start,32),t=.065)
    a.dot(GOLD,4,15,16.91,n=144,t=.102)
    a.dot(CREAM,4,15,16.48,n=144,t=.11)
    a.title='cirri'
    for x,z,w,h in ((-77,37,32,1.1),(-68,35.4,19,.49),(-17,31,20,1.31),
                    (-9,29,25,.5),(18,20,18,.59),(72,39,34,1.22),(53,37,23,.68)):
        a.streak(ORANGE,x,z,w,h,t=.081)
        a.streak(AMBER,x+1,z+.02,w*.76,h*.48,t=.053)
    a.title='rondini'
    for x,z,s in ((-48,34,1),(-44,39,.63),(-57,38,.44),(45,27,.73),(51,25,.49)):
        a.cut(INK,[(x+s*u,z+s*v) for u,v in
            ((-5,1.7),(-3.5,1.85),(-1.9,1.3),(0,.2),(1.8,1.7),(4.1,2.2),
             (2.21,1.18),(0,-1.05),(-2.2,.53))])
    a.title='stelle'
    for x,z,r in ((-88,41,.82),(-22,41,1.29),(-8,37,.58),(43,41,.79),
                  (60,42.33,.68),(88,43,.85),(25,33,1.04),(3,39.86,.97)):
        a.cut(CREAM,[(x+r*u,z+r*v) for u,v in
              ((-1,0),(-.21,-.27),(0,-1.45),(.21,-.27),(1,0),(.21,.27),(0,1.45),(-.21,.27))])
        a.dot(GOLD,x,z,r*.17,12,t=.056)
    a.title='monti'
    ridge(CLAY,[(-96,23),(-75,26),(-58,17),(-47,21),(-39,17),(-21,6),(-12,10),
                (2,.6),(12,4),(24,2.7),(39,11),(55,16),(79,12),(96,28)],angle=29)
    ridge(BLUE,[(-96,31),(-84,20),(-75,17),(-63,10),(-52,14),(-41,9),(-28,12),
                (-12,.1),(-7,1),(3,-3.3),(13,1.7),(21,.6),(42,8),(60,23),
                (74,17),(88,25),(96,30)],angle=-38)
    for path in ([(-95.37,30.23),(-84,20),(-75,17),(-66,11.8),(-82,16.9),(-88,22)],
                 [(47,12.1),(60,23),(68,19.5),(60,20.2),(54,14.4),(55,17.1)],
                 [(77,18.7),(88,25),(95.37,29.52),(95.37,26),(88,23.1),(84,18.8),(84.6,21)],
                 [(-28.19,11.77),(-22,7.53),(-13,.76),(-22.5,5.91),(-21.7,6.12)]):
        a.cut(ORANGE,path,t=.071,angle=33)
    for cx,z,direction,count,size in ((-92,21,1,6,1),(-51,12,1,5,.75),
                                      (-25,7,1,6,.68),(55,12,-1,7,1),(90,19,-1,7,1.21)):
        for i in range(count):
            x = cx+direction*1.72*i
            h = z-.53*i
            run = direction*size*(3.25+.81*sin(1.63*i))
            a.cut(GOLD if i==0 else PINE,[(x,h),(x+run,h-4.9*size),
                  (x+.21*direction,h-1.45*size)],t=.068)
    a.title='abeti'
    rng=Random(87)
    for c in CENTERS:
        path=[(c-W+.05,-7.2)]
        for i in range(34):
            x = c-27.61+i*55.22/33
            z = -6.1+.179*abs(x)+1.02*sin(x*.31)
            h = rng.uniform(.7,3.8)*(.44+.008*abs(x))
            path.extend([(x-.81,z),(x-.39,z+.34*h),(x-.47,z+.31*h),
                         (x,z+h),(x+.48,z+.28*h),(x+.33,z+.35*h),(x+.81,z)])
        a.cut(PINE,path+[(c+W-.05,-7.2)],angle=77)
    a.title='lago'
    for c in CENTERS:
        a.bar(LAKE,c,-26.85,56.94,41.24)
    ridge(PINE,[(-96,-24),(-79,-29),(-53,-32),(-41,-29),(-10,-34),(15,-30),
                (51,-26),(72,-32),(96,-28)],-47.46)
    a.title='onde'
    for cx in CENTERS:
        for i in range(20):
            z=-8-i*1.96
            for j in range(3):
                x=cx-18+18*j+rng.uniform(-1.91,1.91)
                if (cx==0 and z>-29 and x<1) or (cx!=0 and z>-15):
                    continue
                mat = rng.choice((PINE,BLUE,GOLD)) if z>-29 else rng.choice((LAKE,INK,BLUE))
                a.streak(mat,x,z+rng.uniform(-.45,.45),rng.uniform(4.5,15),rng.uniform(.24,.76),t=.069)
    a.title='riverbero'
    for i in range(25):
        x=6+1.86*sin(i*1.47)+i*.18
        z=-7.45-1.56*i
        w=min(rng.uniform(6,14)+i*.39,1.9*(x+1.9)) if -27<z<-13 else rng.uniform(6,14)+i*.39
        a.streak((CREAM,GOLD,AMBER,ORANGE)[i%4],x,z,w,rng.uniform(.51,1.5),t=.079)
        a.streak(CREAM if i%2 else GOLD,x+.32*w,z+.63,w*.63,.22,t=.047)
    for c in (-67.5,77,52):
        for i in range(9 if c!=77 else 13):
            a.streak((CLAY,AMBER,CREAM,GOLD)[i%4],c+rng.uniform(-2,2),-14.74-i*1.49,
                     rng.uniform(1.97,6.1),rng.uniform(.36,1.2),t=.069)


def ferry(a):
    a.title='scia'
    for i in range(5):
        a.streak(CREAM if i%2 else GOLD,-14+i*.6,-24.3-i*1.16,26-i*2.7,.49,t=.061)
    a.title='traghetto'
    a.bar(GOLD,-14,-8.71,.32,10.64)
    a.dot(GOLD,-14,-3.14,.36)
    a.cut(CLAY,[(-13.84,-3.65),(-11.12,-4.01),(-8.99,-3.75),(-6.48,-4.44),
                (-8.98,-6.14),(-11.39,-5.75),(-13.84,-6.44)])
    a.line(CREAM,(-13.22,-4.18),(-13.22,-5.82),.43)
    a.bar(INK,-8.78,-11.02,2.11,4.46)
    a.bar(CLAY,-8.78,-10.07,1.98,1.36)
    a.bar(GOLD,-8.78,-8.77,2.54,.48)
    a.cut(CREAM,[(-20.79,-18.54),(-19.33,-12.11),(-7.23,-12.11),(-5.94,-18.54)])
    a.bar(INK,-13.21,-11.93,14.32,.93)
    a.bar(GOLD,-13.21,-11.67,14.18,.21,t=.06)
    for i in range(5):
        x=-18.01+i*2.4
        a.bar(PINE,x,-14.58,1.88,3.08)
        a.line(LAKE,(x-.69,-14.56),(x+.22,-13.33),.24,t=.053)
    a.title='scafo'
    a.cut(INK,[(-26.84,-16.93),(-20.11,-17.68),(-1.02,-17.68),(-2.93,-21.75),
               (-4.65,-22.92),(-20.57,-22.92),(-22.14,-22.19)])
    a.cut(CLAY,[(-24.68,-18.52),(-20.53,-18.97),(-2.34,-18.97),(-2.89,-20.01),(-23.19,-20.01)])
    a.line(GOLD,(-21.34,-18.11),(-1.92,-18.11),.19,t=.061)
    for i in range(7):
        x=-19.41+i*2.34
        a.dot(GOLD,x,-21.33,.53)
        a.dot(LAKE,x,-21.33,.331,n=16,t=.062)
    for x in (-24.63,-22.95,-21.27,-5.5,-4.07,-2.64):
        a.bar(GOLD,x,-16.97,.16,1.66,t=.071)
    for x,w in ((-22.95,4.21),(-4.07,3.75)):
        a.bar(CREAM,x,-16.12,w,.24,t=.062)
    a.dot(CREAM,-6.57,-17.33,1.23)
    a.dot(INK,-6.57,-17.33,.68)
    for d in range(0,360,90):
        a.cut(CLAY,arc(-6.57,-17.33,1.19,d-14,d+14,6)+arc(-6.57,-17.33,.72,d+14,d-14,6),t=.057)


def cypress(a,x,z,h,w):
    a.title='cipressi'
    a.cut(INK,[(x+u*w,z+v*h) for u,v in
          ((-.28,0),(-.49,.12),(-.5,.4),(-.35,.76),(-.1,.97),(0,1),(.21,.89),
           (.39,.67),(.49,.29),(.41,.1),(.28,0))],angle=90)
    a.cut(PINE,[(x+u*w,z+v*h) for u,v in ((0,.91),(.27,.58),(.3,.31),
          (0,.12),(-.26,.61),(0,.48))],angle=75,t=.084)
    a.line(GOLD,(x,z+(.83 if 50<x<91 else -.32)),(x,z+h*.38),.127,t=.051)


def shores(a):
    a.title='scogli'
    a.cut(INK,[(-95.44,4),(-80,.5),(-74,1),(-68,-1),(-54,-2),
               (-47,-6.8),(-39,-8.2),(-41,-9.6),(-69,-10.9),(-95.44,-14)])
    for i,(u,v,z,h) in enumerate(((-95.34,-90,-2.16,9.82),(-90,-86,-3.04,7.43),
             (-86,-78,-2.74,7.49),(-78,-74,-2.34,6.12),(-74,-66,-3.61,6.18),
             (-66,-61,-3.61,4.36),(-61,-55,-3.11,4.22))):
        w=v-u
        a.cut((PINE,BLUE,PINE)[i%3],[(u,z),(u+w*.49,z-.36),(v-.29,z-1.42),
              (v+.6,z-h*.8),(v-1.15,z-h*.68),(u+.33*w,z-h),(u+.16*w,z-h*.58)],
              angle=-68,t=.079)
        a.cut(INK,[(u+.19*w,z-.64),(u+.54*w,z-h*.47),(u+.33*w,z-h*.76)],t=.065)
        if i%2==0:
            a.line(GOLD,(u+.49*w,z-.58),(u+.74*w,z-h*.52),.125,t=.058)
    for i in range(4):
        cypress(a,-93+i*4.8,-1+i*.36,15+4*sin(2*i),3.51)
    for i in range(6):
        x,z=-53.9+i*1.74,-3.04-i*.92
        a.bar(ORANGE,x,z,2.1,.65)
        a.bar(GOLD,x,z+.29,2.17,.13,t=.044)
    a.title='faro'
    a.cut(CREAM,[(-73.22,-2.61),(-70.22,19),(-64.78,19),(-61.78,-2.61)],angle=90)
    for i in range(3):
        z,r=1.96+5.88*i,5.08-.817*i
        a.cut(CLAY,[(-67.5-r,z),(-67.5+r,z),(-67.94+r,z+3.16),(-67.06-r,z+3.16)])
    a.cut(AMBER,[(-72.7,-2.35),(-69.74,17.41),(-68.89,17.4),(-70.24,-2.35)],angle=81,t=.072)
    a.bar(BLUE,-67.5,-2.43,12.67,1.44)
    for z,r,h in ((-1.64,1.13,2.1),(5.64,.52,1.1),(11.64,.52,1.1)):
        a.cut(INK,[(-67.5-r,z),(-67.5+r,z)]+arc(-67.5,z+h,r,0,180,12))
        a.bar(GOLD,-67.5,z+h*.68,r*.51,h*.73,t=.065)
    a.dot(GOLD,-66.79,-.67,.164,n=14,t=.069)
    a.title='lanterna'
    a.bar(INK,-67.5,21.94,6.6,6.18)
    a.bar(AMBER,-67.5,22,5.55,4.87)
    a.dot(CREAM,-67.5,22,1.92,n=36)
    for x in (-69.06,-65.94):
        a.bar(GOLD,x,22,.24,4.91)
    a.cut(INK,[(-72.6,24.85),(-69.4,27.18),(-67.5,29.52),(-65.6,27.18),(-62.4,24.85)])
    a.bar(GOLD,-67.5,25,10.43,.37)
    a.bar(GOLD,-67.5,29.45,.42,2.61)
    a.dot(GOLD,-67.5,30.93,.62)
    a.bar(INK,-67.5,18.43,11.67,1.32)
    a.bar(GOLD,-67.5,18.83,11.76,.31)
    for i in range(8):
        a.bar(INK,-72.75+1.5*i,19.83,.18,2.24,t=.102)
    a.bar(GOLD,-67.5,20.91,11.23,.29)
    a.title='banchina'
    a.cut(INK,[(38.56,-8),(55,-4),(70,-1),(83,4),(95.44,5),(95.44,-17),(56,-12)])
    for x,z,h,w in ((42.39,-8,8,2.3),(57,-7.2,19,3.8),(60.7,-6.4,13,2.83),
                    (85,-4.6,21,3.5),(89,-3.1,18,3.5),(93,-2.5,26,3.45)):
        cypress(a,x,z,h,w)
    a.title='campanile'
    a.bar(CREAM,74,6.67,7.14,20)
    a.bar(ORANGE,76.48,6.69,2.14,19.72)
    a.cut(PINE,[(69.73,16.67),(74,27.91),(78.27,16.67)],angle=73)
    a.cut(LAKE,[(74,17.15),(74,26.67),(77.61,17.15)],angle=-76)
    a.dot(GOLD,74,27.97,.64)
    for z in (16.52,10.96):
        a.bar(INK,74,z,8.91,.73)
        a.bar(GOLD,74,z+.34,9.23,.23)
    for x in (72.33,75.67):
        a.cut(INK,[(x-.98,11.74),(x+.98,11.74)]+arc(x,14.4,.98,0,180,12))
        a.cut(GOLD,[(x-.69,12.84),(x-.48,13.64),(x-.25,13.92),(x+.25,13.92),
              (x+.48,13.64),(x+.69,12.84)])
        a.dot(GOLD,x,12.63,.213,n=12,t=.068)
    a.dot(INK,74,7.38,2.65,n=48)
    a.dot(CREAM,74,7.38,2.29,n=48)
    for k in range(12):
        t=tau*k/12
        a.dot(GOLD,74+1.86*cos(t),7.38+1.86*sin(t),.133,10,t=.055)
    a.line(INK,(74,7.38),(74.53,8.94),.19)
    a.line(INK,(74,7.38),(72.96,7.09),.21)
    a.dot(GOLD,74,7.38,.29)
    a.title='borgo'
    for i,(x,z,h) in enumerate(((47.39,-8,5.14),(55.44,-7.56,8.91),(63.53,-6.41,10.97),
                                 (70.42,-7.61,6.98),(78.61,-6.7,8.1),(86.13,-6.52,11.13))):
        y=z+h
        a.bar((CLAY,CREAM,AMBER)[i%3],x,z+h/2,7.69,h)
        a.bar(ORANGE,x+2.89,z+h/2,1.87,h)
        a.bar(BLUE,x,(z-8.42)/2,7.53,z+8.54,t=.064)
        a.bar(GOLD,x,z+.061,7.68,.176,t=.043)
        a.cut(INK,[(x-4.33,y-.41),(x-1.9,y+2.36),(x+1.68,y+2.36),(x+4.33,y-.41)])
        a.cut(CLAY,[(x-3.63,y+.01),(x-1.74,y+2.08),(x+1.63,y+2.08),(x+3.46,y+.01)])
        for k in range(4):
            a.line(ORANGE,(x+(k-1.5)*1.58,y+.12),(x+(k-1.5)*.81,y+1.93),.16,t=.064)
        for u in (-1.71,1.71):
            for j in range(1+int(h>8)):
                v=y-2.37-j*3.47
                a.bar(PINE,x+u,v,1.79,2.49)
                a.bar(CREAM if i%3==0 else GOLD,x+u,v,.85,1.96,t=.068)
                a.bar(INK,x+u,v-.98,2.19,.28,t=.064)
    for i in range(7):
        a.streak(GOLD,45+i*7.52,-9.1-i*.64,2.2+i*.45,.68)
    a.title='rive'
    for sign in (-1,1):
        for mat,edge in ((BLUE,[(39,-47.18),(58,-41),(68,-41.7),(76,-36.9),(95.38,-32.84)]),
                         (INK,[(51,-47.34),(61,-45.4),(84,-40.65),(95.38,-34.17)])):
            a.cut(mat,[(sign*x,z) for x,z in edge]+[(sign*95.38,-47.43)])
        for i in range(14):
            x=sign*(69.4+1.73*i)
            z=-44+.4*i
            h=3.8+7.66*(i/14)+2.58*sin(1.7*i+sign)
            k=sign*(.87+2.28*sin(2.1*i))
            a.cut((INK,PINE,INK,LAKE)[i%4],[(x-.46,z),(x-k*.76,z+h*.72),(x-k,z+h),
                                           (x-k*.76+.74,z+h*.72),(x+.49,z)],t=.075)
        for i in range(3):
            x=sign*(75.3+6.4*i)
            z=-33+3.41*i+sin(i+sign)
            a.line(GOLD,(x,-42+i*1.58),(x-.87*sign,z),.14,t=.064)
            a.streak(AMBER,x-.87*sign,z,.94,3.83,t=.084)


def build(name, record=None):
    a=Inlay()
    for i,c in enumerate(CENTERS,1):
        frame(a,c,i)
    landscape(a)
    ferry(a)
    shores(a)
    if record is not None:
        record.extend(a.parts)
    return a.finish(name)


if __name__ == "__main__":
    export_static(__file__,build)
