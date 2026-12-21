"""086 · Inventario con totali, una sola voce per sottosessione, fotografie e brief prima
di modellare, Blender sempre tramite MCP, qualità da primo piano per ogni parte. Unreal e partita
solo a foyer ultimato su richiesta esplicita. Tavolino a calice, quote in centimetri."""
from math import asin, atan2, cos, hypot, pi, radians, sin, tau
from pathlib import Path
from random import Random
import sys

from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

WOOD, WALNUT, BRASS = "MI_Legno", "MI_Noce", "MI_Ottone"
PAPER, INK, RUST = "MI_Avorio", "MI_Smalto", "MI_Argilla"
BONE, DARK, FELT = "MI_Ceramica", "MI_Metallo", "MI_Tela"
HONEY, COFFEE = "MI_Miele", "MI_Terra"
TOP = 47.50
Z = Vector((0,0,1))
BOOK = (-8.45,-2.,-11.)
CUP = (11.8,8.35,TOP)
CAKE = (-1.55,16.91,TOP)
SPOON = (21.9,5.6,TOP)


class Table:
    """Ogni volume dichiara gli innesti che devono restare a contatto anche dopo l'FBX."""
    def __init__(self):
        self.model = Model()
        self.parts = []
        self.uv = []
        self.group = "desk"

    def mark(self, label, supports):
        self.parts.append((label, len(self.model.vertices), supports.split(), self.group))

    def finish(self, name):
        obj = self.model.finish(name, 245000)
        uv = obj.data.uv_layers.active
        for start, n, scale, distances in self.uv:
            for j, (v, end) in enumerate(zip(distances, distances[1:])):
                for i in range(n):
                    poly = obj.data.polygons[start+j*n+i]
                    span = ((i,v), (i+1,v), (i+1,end), (i,end))
                    for corner, (k, length) in zip(poly.loop_indices, span):
                        uv.data[corner].uv = (k*scale/100, length/100)
        # La corona è un'impiallacciatura di 32 settori con vena a spina di pesce.
        faces = obj.data.polygons
        for f in faces[self.rim_start:self.rim_end]:
            c=f.center
            if (abs(c.z-.475)>.00001 or hypot(c.x,c.y)<.2595 or
                    self.model.surface[f.index][0]!=WALNUT):
                continue
            sector=int(((atan2(c.y,c.x)-pi/2)%tau)*32/tau)
            a=tau*(sector+.5)/32+(.72 if sector%2 else -.72)
            for loop in f.loop_indices:
                p=obj.data.vertices[obj.data.loops[loop].vertex_index].co
                uv.data[loop].uv=(p.x*cos(a)+p.y*sin(a)+sector*.372,p.y*cos(a)-p.x*sin(a))
        return obj

    def turn(self, label, seats, slot, profile, n=80, *, at=(0,0,0), axis=Z, closed=False,
             ribs=0, depth=None, bands=None):
        """Profilo (quota, raggio), eventualmente con raccordo interno e nervature integrate."""
        model = self.model
        origin = Vector(at)
        rot = Z.rotation_difference(Vector(axis))
        def point(i, j, radius, height):
            a = i*tau/n
            if depth:
                radius -= depth[j]*(1-cos(ribs*a))*.5
            return origin + rot @ Vector((-radius*sin(a), radius*cos(a), height))
        rings = [[point(i, j, r, h) for i in range(n)] for j,(h,r) in enumerate(profile)]
        first = len(model.faces)
        model.loft(slot, rings, closed=closed)
        distances = [0.]
        pairs = list(zip(profile, profile[1:] + (profile[:1] if closed else [])))
        for j, ((z,r),(h,s)) in enumerate(pairs):
            distances.append(distances[-1]+hypot(z-h,r-s))
            flat = abs(h-z)<1e-6
            band = (bands or {}).get(j,slot)
            for i in range(n):
                model.surface[first+j*n+i] = (band, not flat)
        if label in {"stem", "foot", "boss"}:
            self.uv.append((first,n,tau*max(r for z,r in profile)/n,distances))
        self.mark(label, seats)

    def screw(self, label, seats, at, radius, angle, axis=Z):
        """Testa bombata con taglio scavato. Fianchi e fondo della cava condividono il bordo."""
        m = self.model
        rot = Z.rotation_difference(Vector(axis)).to_matrix() @ Matrix.Rotation(angle,3,"Z")
        def vertex(x,y,z):
            idx = len(m.vertices)
            m.vertices.append(Vector(at)+rot @ Vector((x*radius,y*radius,z*radius)))
            return idx
        def arc(sign, r, width, height):
            a = asin(width/r)
            angles = [a + (pi-2*a)*i/16 for i in range(17)]
            return [vertex(sign*r*cos(t),sign*r*sin(t),height) for t in angles]
        def bridge(left, right, smooth):
            for i in range(len(left)-1):
                m.face((left[i],left[i+1],right[i+1],right[i]),BRASS,smooth)
        base = []
        slot = []
        for s in (-1,1):
            lo = arc(s,.94,.13,-.27)
            mid = arc(s,1,.13,.06)
            tip = arc(s,.98,.13,.24)
            crown = arc(s,.88,.18,.33)
            base.extend(lo)
            slot.extend(mid)
            bridge(lo,mid,True)
            bridge(mid,tip,True)
            bridge(tip,crown,True)
            m.face((mid[-1],mid[0],tip[0],tip[-1]),DARK)
            m.face((tip[-1],tip[0],crown[0],crown[-1]),BRASS)
            m.face(crown,BRASS)
        m.face(reversed(base),BRASS)
        for i,j in ((16,17),(33,0)):
            m.face((base[i],base[j],slot[j],slot[i]),BRASS)
        m.face((slot[0],slot[16],slot[17],slot[33]),DARK)
        self.mark(label,seats)



    def move(self, start, x,y,z=TOP, angle=0):
        """Passaggio dal riferimento dell'accessorio al tavolo."""
        turn = Matrix.Rotation(radians(angle),3,'Z')
        shift = Vector((x,y,z))
        for i in range(start,len(self.model.vertices)):
            self.model.vertices[i] = shift+turn @ self.model.vertices[i]


def stand(t):
    m = t.model
    spin = t.turn
    # Feltro anulare e sportello della zavorra sotto il piede.
    spin("felt","",FELT,[(0,17.92),(.025,18.02),(.12,18.05),(.265,18.01),
                          (.265,15.91),(.19,15.8),(.05,15.8),(0,15.89)],144,closed=True)
    spin("cover","",DARK,[(.18,7.5),(.18,7.66),(.18,8),(.18,8.05),(.18,15.29),
                           (.225,15.46),(.27,15.48)],128,bands={0:BRASS,2:BRASS})
    for i,peak in enumerate((.59,1.63,.88,2.52,3.34,1.64,4.30,2.23,1.10,1.86,.68)):
        m.box(BRASS,((i-5)*.81,0,.172),(.34,1.74*peak,.046),.153,.014,steps=5)
        t.mark(f"meter{i}","cover")
    spin("foot","felt cover",WALNUT,[(.24,18.37),(.29,18.68),(.48,19.01),(.69,19.25),
                              (.91,19.35),(.95,19.26),(1.,19.26),(1.05,19.44),(1.1,19.48),
                              (1.45,19.48),(1.55,19.41),(1.6,19.28),(1.69,19.32),
                              (1.8,19.28),(2.14,18.66),(2.35,17.98),(2.38,17.83),
                              (2.43,17.52),(2.59,16.1),(2.73,15.54),(3.04,13.43),
                              (3.45,11.67),(4.05,9.78),(4.28,9.12),(4.34,8.77)],160,
         bands={4:DARK,5:DARK,6:BRASS,7:BRASS,8:BRASS,9:BRASS,10:DARK,16:BRASS})
    for i in range(6):
        a = i*tau/6+.19
        t.screw(f"bottom{i}","cover",(13.83*cos(a),13.83*sin(a),.168),.247,.89*i,-Z)
    # Filetti ricavati nello stesso profilo. La scanalatura esce in dolcezza dai collari.
    shaft = [(4.31,8.67),(4.39,8.72),(4.49,8.67),(4.52,8.54),(4.71,8.08),
             (5.24,7.28),(6.1,6.43),(7.13,5.91),(7.3,5.82),(7.4,6.03),(7.5,6.08),
             (7.81,6.08),(7.91,6.02),(7.98,5.72),(8.2,5.61),(8.81,5.51),(8.91,5.51),
             (9.16,5.45),(9.23,5.39),(9.6,5.27),(10.17,5.11),(11.58,4.76),
             (15.8,4.08),(19.6,3.8),(23.1,3.71),(27,3.78),(31.1,4.15),
             (34.5,4.83),(37.58,5.84),(38.16,6.11),(38.32,6.13),(38.52,6.49),
             (38.71,6.56),(39.11,6.56),(39.22,6.48),(39.26,6.27)]
    spin("stem","foot",WALNUT,shaft,180,ribs=18,depth=[0]*19+[.047,.096]+[.134]*7+
         [.092,.036]+[0]*6,bands={0:BRASS,1:BRASS,2:DARK,8:DARK,9:BRASS,10:BRASS,
                                   11:BRASS,12:DARK,16:BRASS,30:DARK,31:BRASS,32:BRASS,33:BRASS})
    spin("boss","stem",WALNUT,[(39.23,6.28),(39.43,6.49),(40,6.89),(40.53,7.54),
                                (41.12,8.89),(41.53,10.15),(41.83,11.51),(41.96,12.15),
                                (42.12,12.22)],128)
    spin("plate","boss",DARK,[(42.09,12.31),(42.09,12.58),(42.09,14.87),
                                (42.09,15.11),(42.15,15.21),(42.24,15.28),(42.5,15.28),
                                (42.54,15.23),(42.6,15.02),(42.69,15.16),(43.32,15.16)],
         128,bands={0:BRASS,2:BRASS,3:BRASS,4:BRASS,5:BRASS,6:BRASS,8:BRASS})
    for i in range(8):
        a = (i+.5)*tau/8
        pos = (13.81*cos(a),13.81*sin(a),0)
        spin(f"washer{i}","plate",BRASS,[(41.98,.431),(42.012,.464),(42.111,.464)],36,at=pos)
        t.screw(f"seat{i}",f"washer{i}",(*pos[:2],41.971),.356,.46+i*1.22,-Z)
    # Sottopiano inclinato. I rombi e i filetti condividono la superficie della corona.
    rim = [(43.3,19.8),(43.3,20.02),(43.3,24.76),(43.35,25.29),(43.52,25.88),
           (44.62,28.6),(44.92,29.03),(45.06,29.15),(45.18,29.29),(45.32,29.59),
           (45.54,29.83),(45.88,29.97),(46.02,30),(46.1,29.95),(46.18,30.06),
           (46.49,30.06),(46.56,29.97),(46.63,30),(47.13,30),(47.44,29.91),
           (47.74,29.7),(47.92,29.42),(47.98,29.17),(47.98,28.91),(47.93,28.76),
           (47.83,28.53),(47.62,28.21),(47.5,27.88),(47.5,27.56),(47.5,27.46),
           (47.5,26.67),(47.5,25.97),(47.5,25.90)]
    first = len(m.faces)
    t.rim_start=first
    spin("rim","plate",WALNUT,rim,256,bands={0:BRASS,1:WOOD,4:WOOD,6:DARK,7:BRASS,12:DARK,
         13:BRASS,14:BRASS,15:BRASS,16:DARK,22:BRASS,28:BRASS,31:BRASS})
    m.surface[-1]=(WOOD,False)
    for i in range(256):
        for j in (29,30):
            k = first+j*256+i
            color = WALNUT
            m.surface[k]=(color,False)
            if i%16 in (0,15):
                a,b,c,d = m.faces[k]
                left = i%16==0
                if left==(j==29):
                    m.faces[k]=(a,b,c)
                    m.face((a,c,d),BRASS if j==29 else color)
                else:
                    m.faces[k]=(a,b,d)
                    m.face((b,c,d),BRASS if j==29 else color)
                m.surface[k]=(color if j==29 else BRASS,False)
    t.rim_end=len(m.faces)
    for i in range(32):
        a = i*tau/32
        u,v = cos(a),sin(a)
        r = .157 if i%2 else .21
        spin(f"pin{i}","rim",BRASS,[(29.94,r),(30.005,r),(30.029,r*.84),(30.041,r*.59)],
             24,at=(0,0,46.86),axis=(u,v,0))


# I caratteri sono sagome chiuse. Gli occhielli ritagliano il colore sottostante.
GLYPHS = {
    'B': ('000959686655646150','25274745','21234341'),
    'E': ('000969672725555323226260',),
    'H': ('000929254549696040442420',),
    'I': ('00092920',),
    'L': ('000929226260',),
    'O': ('1001081959686150','22274742'),
    'R': ('000959686655446040332320','25274745'),
    'T': ('2027070969674740',),
    'V': ('20092932496940',),
}


# Spalle e occhielli dei glifi stretti.
GLYPHS.update({
    'A': ([(0,0),(1.6,9),(4.4,9),(6,0),(4.2,0),(3.9,2),(2.1,2),(1.8,0)],
          [(2.36,3.8),(3,7.58),(3.64,3.8)]),
    'G': ([(0,1.3),(0,7.7),(1.3,9),(4.7,9),(6,7.7),(6,6),(4.25,6),(4.25,7.32),
           (1.75,7.32),(1.75,1.66),(4.25,1.66),(4.25,3.44),(3.02,3.44),(3.02,5),
           (6,5),(6,1.3),(4.7,0),(1.3,0)],),
    'S': ([(0,0),(0,1.7),(4.25,1.7),(4.25,3.61),(0,4.35),(0,7.7),(1.25,9),(6,9),
           (6,7.3),(1.75,7.3),(1.75,5.7),(6,4.92),(6,1.25),(4.75,0)],),
    'W': ([(0,9),(1.25,9),(1.65,3.1),(2.47,6.52),(3.53,6.52),(4.35,3.1),(4.75,9),
           (6,9),(5.16,0),(3.88,0),(3,3.4),(2.12,0),(.84,0)],),
    'X': ([(0,0),(2.13,4.52),(0,9),(1.91,9),(3,6.28),(4.09,9),(6,9),(3.87,4.52),
           (6,0),(4.09,0),(3,2.7),(1.91,0)],),
})


def circle(x,y,r,n=48):
    return [(x+r*cos(a*tau/n),y+r*sin(a*tau/n)) for a in range(n)]


class Print:
    """Una triangolazione per tutti gli inchiostri, senza decal sospese né superfici doppie."""
    def __init__(self,color,border):
        self.colors,self.paths,self.vertices = [],[],[]
        self.add(color,border)

    def add(self,color,shape):
        loop = list(shape)
        if sum(x*v-y*u for (x,y),(u,v) in zip(loop,loop[1:]+loop[:1]))<0:
            loop.reverse()
        self.paths.append(list(range(len(self.vertices),len(self.vertices)+len(loop))))
        self.colors.append(color)
        self.vertices.extend(Vector(p) for p in loop)

    def rectangle(self,color,x,y,w,h):
        self.add(color,[(x+i*w/2,y+j*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])

    def text(self,color,back,word,x,y,w,h):
        widths = [2 if c=='I' else 3 if c==' ' else 6 for c in word]
        step = w/(sum(widths)+1.55*(len(word)-1))
        left = x-w*.5
        for c,width in zip(word,widths):
            for i,path in enumerate(GLYPHS.get(c,())):
                self.add(back if i else color,[(left+float(a)*step,y+float(b)*h/9)
                         for a,b in (zip(path[::2],path[1::2]) if isinstance(path,str) else path)])
            left += (width+1.55)*step

    def press(self,t,label,seats,level,thickness,*,bend=(),edge=None):
        m = t.model
        edges = []
        for y in bend:
            k = len(self.vertices)
            self.vertices.extend([Vector((x,y)) for x in (-30,30)])
            edges.append((k,k+1))
        vv,_,tris,_,_,ids = delaunay_2d_cdt(self.vertices,edges,self.paths,0,.0013,True)
        pairs, indices = {},{}
        def point(i):
            if i not in indices:
                x,y = vv[i]
                z = level(x,y) if callable(level) else level
                indices[i]=len(m.vertices)
                m.vertices.extend((Vector((x,y,z)),Vector((x,y,z-thickness))))
            return indices[i]
        for face,source in zip(tris,ids):
            if 0 not in source:
                continue
            corners = [point(i) for i in face]
            m.face(corners,self.colors[max(source)])
            m.face([i+1 for i in reversed(corners)],self.colors[0])
            for a,b in zip(corners,corners[1:]+corners[:1]):
                if (b,a) in pairs:
                    del pairs[b,a]
                else:
                    pairs[a,b] = True
        for a,b in pairs:
            m.face((b,a,a+1,b+1),edge or self.colors[0])
        t.mark(label,seats)


def artwork(t):
    # Il traghetto taglia il disco del sole. Il riflesso si chiude nell'onda di VoxShow.
    p = Print(PAPER,[(-8.455,-11.8),(8.58,-11.8),(8.71,-11.68),(8.71,11.67),(8.59,11.8),(-8.455,11.8)])
    rect,draw = p.rectangle,p.add
    rect(INK,.12,-.1,16.18,20.78)
    rect(PAPER,.12,8.64,15.92,3.04)
    rect(RUST,.12,8.65,15.6,2.77)
    p.text(PAPER,RUST,"IL TRAGHETTO",.12,8.,14.99,1.53)
    for s in (-1,1):
        rect(RUST,.12+s*5.79,11.,4.52,.053)
        rect(RUST,.12+s*5.79,-11.07,4.52,.053)
    p.text(INK,PAPER,"VOXSHOW",.12,10.67,5.81,.69)
    for i,level in enumerate((.19,.47,.29,.73,.49,.86,.37,.61,.26,.38,.16)):
        rect(INK,.12+(i-5)*.406,-11.09,.225,level)
    draw(RUST,circle(1.48,1.7,4.63,100))
    for j in range(6):
        rect(INK,1.48,1.38-.752*j,9.99,.084+.039*j)
    for j in range(3):
        x,y = -5.8+1.41*j,5.53-.894*j
        draw(PAPER,[(x+dx,y+dy) for dx,dy in [(-.93,.36),(-.54,.35),(0,.14),(.48,.35),(.92,.36),
                                               (.47,.19),(0,-.17),(-.5,.19)]])
    draw(PAPER,[(-6.75,-1.34),(-1.3,-1.47),(6.65,-.87),(4.1,-3.15),(-4.83,-3.15)])
    draw(RUST,[(-5.84,-2.36),(4.99,-2.36),(4.7,-2.61),(-5.58,-2.61)])
    draw(PAPER,[(-4.7,-1.68),(-4.7,.11),(4.3,.11),(5.16,-1.14)])
    draw(PAPER,[(-2.87,.02),(-2.87,1.34),(1.72,1.34),(2.93,-.02)])
    rect(PAPER,-.42,1.44,5.84,.22)
    draw(PAPER,[(-1.94,1.5),(-2.33,3.45),(-1.43,3.45),(-.97,1.5)])
    draw(INK,[(-2.35,3.52),(-2.23,2.94),(-1.28,2.94),(-1.41,3.52)])
    for i in range(8):
        draw(INK,circle(-3.87+i*1.044,-.497,.259,18))
    for i in range(4):
        rect(INK,-2.21+i*1.108,.73,.733,.636)
    rect(PAPER,.07,-3.27,13.43,.132)
    for i in range(8):
        x,y = .59*sin(i*2.35),-3.86-i*.68
        a = 6.27-i*.61
        draw(RUST if i%2 else PAPER,[(x-a,y+.17),(x+a,y+.1),(x+a-.66,y-.108),(x-a+.81,y-.107)])
    for s in (-1,1):
        for j in range(10):
            draw(PAPER,circle(.12+s*(6.61-j*.354),-9.78,.057,10))
    for i,level in enumerate((.18,.41,.26,.76,.35,.47,.25)):
        rect(PAPER,.12+(i-3)*.51,-9.74,.244,level)
    p.press(t,"front","sheet7 binding",.406,.046,edge=INK)


def paper(t):
    t.group = "book"
    m = t.model
    start = len(m.vertices)
    m.box(RUST,(0,0,.022),(17.36,23.6,.044),.126,.013,steps=4)
    t.mark("back","rim")
    # Otto fogli arrivano alla legatura. Lo spessore fra le due metà accoglie il biglietto.
    for i in range(8):
        z=.044+i*.036+(.028 if i>=4 else 0)
        m.box(PAPER,(-.045+.018*i,.019*i-.06,z+.018),(16.93+.032*sin(1.95*i),23.31,.036),
              .09,.007,steps=3,rotation=(0,0,-.22+.055*i))
        t.mark(f"sheet{i}","back" if not i else "ticket" if i==4 else f"sheet{i-1}")
    m.box(INK,(-8.55,0,.203),(.438,23.6,.374),.154,.095,steps=5)
    t.mark("binding","back "+" ".join(f"sheet{i}" for i in range(8)))
    artwork(t)
    for side in (-1,1):
        y=side*7.31
        m.tube(BRASS,[(-8.695,y-.692,.205,.031),(-8.785,y-.666,.205,.031),
                      (-8.792,y-.596,.205,.031),(-8.792,y+.596,.205,.031),
                      (-8.785,y+.666,.205,.031),(-8.695,y+.692,.205,.031)],12)
        t.mark("staple"+str(side),"binding")
    t.group = "ticket"
    contour = [(2.39,-14.89),(2.5,-15.0)]
    for i in range(14):
        x = 2.71+i*.304
        contour += [(x-.074,-15),(x,-14.925),(x+.071,-15)]
    contour += [(6.99,-15),(7.13,-14.86),(7.13,-7.77),(2.39,-7.77)]
    stub = Print(RUST,contour)
    for i in range(10):
        stub.rectangle(PAPER,2.71+i*.456,-12.34,.274,.067)
    stub.rectangle(PAPER,4.76,-13.21,4.16,1.15)
    stub.text(INK,PAPER,"SALA",4.76,-13.57,3.39,.724)
    for i in range(13):
        stub.rectangle(PAPER,2.97+i*.295,-14.289,.09+.041*sin(i*1.93),.586)
    folds = [(-15,.028),(-14.18,.028),(-13.81,.04),(-13.3,.081),(-12.49,.18),(-12.13,.207),
             (-11.91,.216),(-7.77,.216)]
    def lift(x,y):
        for (u,p),(v,q) in zip(folds,folds[1:]):
            if y<=v+.0001:
                return p+(q-p)*(y-u)/(v-u)
    stub.press(t,"ticket","rim sheet3",lift,.028,bend=[p[0] for p in folds[1:-1]])
    x,y,a=BOOK
    t.move(start,x,y,angle=a)


def espresso(t):
    m = t.model
    start=len(m.vertices)
    t.group="cup"
    # Piede scaricato, gola chiara, campo smaltato e linee dorate che seguono le superfici.
    t.turn("saucer","rim",BONE,[(.155,3.54),(.134,3.7),(.03,3.78),(0,3.84),(0,4.14),
           (.022,4.19),(.217,4.3),(.287,4.39),(.333,4.94),(.59,6.42),(.91,7.36),
           (1.09,7.69),(1.17,7.78),(1.245,7.81),(1.306,7.79),(1.345,7.746),(1.368,7.692),
           (1.363,7.599),(1.337,7.5),(1.301,7.4),(1.215,7.22),(.988,6.62),
           (.711,5.48),(.681,5.291),(.667,5.216),(.596,4.697),(.58,4.59),(.57,3.42),
           (.6,3.31),(.654,3.19),(.666,3.12),(.643,3.043),(.594,2.978),(.57,2.89)],144,
           bands={6:BRASS,8:INK,9:INK,10:INK,11:INK,12:INK,13:BRASS,14:BRASS,15:BRASS,
                  16:BRASS,17:INK,18:INK,19:INK,20:INK,21:INK,22:INK,23:BRASS,
                  24:INK,25:BRASS,29:BRASS,30:BRASS})
    sides=192
    # Parete da 3,5 mm. Le losanghe sono tessere della stessa parete, mai incollate.
    first=len(m.faces)
    cup=[(.758,1.9),(.73,2.03),(.608,2.101),(.57,2.166),(.57,2.411),(.613,2.455),
         (.846,2.485),(.899,2.484),(.95,2.457),(1.05,2.456),(1.173,2.58),
         (1.297,2.799),(1.54,3.099),(1.911,3.46),(2.315,3.74),(2.7,3.913),
         (3.18,4.036),(3.262,4.052),(3.367,4.07),(3.965,4.145),(4.565,4.203),
         (4.651,4.209),(4.723,4.216),(5.784,4.289),(5.84,4.292),(6.13,4.31),
         (6.2,4.313),(6.465,4.323),(6.582,4.339),(6.669,4.314),(6.715,4.267),
         (6.745,4.181),(6.744,4.113),(6.728,4.054),(6.689,4.012),(6.608,3.971),
         (6.531,3.963),(6.416,3.954),(6.372,3.949),(5.88,3.917),(4.2,3.785),
         (3.47,3.708),(2.699,3.492),(2.212,3.228),(1.801,2.75),(1.571,2.195),(1.506,1.69)]
    t.turn("china","saucer",BONE,cup,sides,bands={6:BRASS,7:INK,10:BRASS,
            **{i:INK for i in range(11,28)},16:BRASS,21:BRASS,23:BRASS,25:BRASS,
            28:BRASS,29:BRASS,30:BRASS,37:BRASS})
    for i in range(sides):
        # Il manico interrompe l'ornato nella zona della presa.
        if abs(i-sides*3//4)<8:
            continue
        u=i%8
        color = HONEY if (i//8)%4==0 else BONE
        for j in (18,19):
            k=first+j*sides+i
            if u in (3,4):
                a,b,c,d=m.faces[k]
                if (u==3)==(j==18):
                    m.faces[k]=(a,b,d)
                    m.face((b,c,d),color if j==18 else INK,True)
                else:
                    m.faces[k]=(a,b,c)
                    m.face((a,c,d),color if j==18 else INK,True)
                m.surface[k]=(INK if j==18 else color,True)
    # Ansa in porcellana continua, sezioni ellittiche più larghe in corrispondenza delle radici.
    knots = [(4.129,5.17,.476),(4.33,5.226,.491),(4.614,5.322,.426),
             (5.16,5.564,.393),(5.774,5.657,.37),(6.321,5.525,.367),(6.724,5.191,.377),
             (6.931,4.682,.4),(6.859,4.127,.412),(6.575,3.619,.392),
             (6.145,3.18,.37),(5.397,2.749,.356),(4.812,2.567,.359),
             (4.293,2.497,.416),(4.024,2.476,.441),(3.774,2.419,.497)]
    pts = spline(knots,4)
    rings=[]
    for i,(x,z,r) in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).xy.normalized()
        rings.append([(x-r*d.y*sin(a),r*1.22*cos(a),z+r*d.x*sin(a))
                      for a in (k*tau/32 for k in range(32))])
    # Sagomare le due radici lungo la parete curva, lasciando intatto lo smalto interno.
    for index in (0,-1):
        for j,(x,y,z) in enumerate(rings[index]):
            radius=next(r+(s-r)*(z-a)/(b-a)
                        for (a,r),(b,s) in zip(cup[9:28],cup[10:29]) if a<=z<=b)
            dx=((radius-.127)**2-y*y)**.5-x
            for k in range(10):
                a=index+(k if index==0 else -k)
                u,v,h=rings[a][j]
                rings[a][j]=(u+dx*(.5+.5*cos(pi*k/10)),v,h)
    first=len(m.faces)
    m.loft(BONE,rings)
    for i in range(len(rings)-1):
        for j in (7,8):
            m.surface[first+i*32+j]=(BRASS,True)
    t.mark("handle","china")
    # Superficie di crema con passaggi concentrici e microbolle ai bordi.
    art = Print(COFFEE,circle(0,0,3.938,144))
    for j,(r,color) in enumerate(((3.79,HONEY),(3.672,COFFEE),(3.524,HONEY))):
        art.add(color,[((r+.044*sin(i*.27+j))*cos(i*tau/144),
                        (r+.044*sin(i*.27+j))*sin(i*tau/144)) for i in range(144)])
    for i in range(7):
        a = 1.-i*.076
        art.add(COFFEE if not i%2 else PAPER,
                [(a*3.07*sin(u)**3,.23+.115*i+a*.181*(13*cos(u)-5*cos(2*u)-2*cos(3*u)-cos(4*u)))
                 for u in (j*tau/84 for j in range(84))])
    art.add(PAPER,[(.395*1.08*3.07*sin(u)**3,1.105+.436*.181*(13*cos(u)-5*cos(2*u)-2*cos(3*u)-cos(4*u)))
                for u in (j*tau/64 for j in range(64))])
    art.add(PAPER,[(-.095,1.56),(-.13,-1.15),(-.012,-3.15),(.104,-1.34),(.076,1.64)])
    # Le bollicine si addensano in archi discontinui vicino alla corona.
    rng=Random(86)
    bubbles=[]
    for j in range(10):
        arc=rng.uniform(-pi,pi)
        for i in range(rng.randint(9,24)):
            u=arc+rng.uniform(-.17,.17)
            r=3.12+rng.random()*.316
            x,y=r*cos(u),r*sin(u)
            size=rng.uniform(.012,.049)
            if any(hypot(x-a,y-b)<size+width+.012 for a,b,width in bubbles):
                continue
            bubbles.append((x,y,size))
            art.add(COFFEE,circle(x,y,size,9))
    # Una piccola deviazione del getto rompe la simmetria senza muovere il bordo esterno.
    for p in art.vertices[144:]:
        w=.48 if p.length>3.1 else 1.
        p.x+=w*(.039*sin(p.y*3.1)+.022*cos(p.x*7.7+p.y*.92)+.011*sin(p.x*23.4))
        p.y+=w*(.026*sin(p.x*2.7)+.017*cos(p.y*7.2+p.x*.18))
    art.press(t,"cream","china",5.947,.26)
    t.move(start,*CUP)


def spline(points,steps):
    data=list(map(Vector,points))
    path=[]
    for i,(b,c) in enumerate(zip(data,data[1:])):
        a,d=data[max(0,i-1)],data[min(i+2,len(data)-1)]
        for k in range(steps):
            f=k/steps
            path.append(b+((c-a)+((2*a-5*b+4*c-d)+(3*b-a-3*c+d)*f)*f)*(.5*f))
    return path+[data[-1]]


def pencil(t):
    m = t.model
    start=len(m.vertices)
    t.group="pencil"
    # La matita esagonale poggia sulla sua faccia inferiore. La ghiera ha lo stesso apotema.
    height=.367
    rings=[]
    for stage in range(6):
        ring=[]
        for i in range(72):
            a=tau*i/72
            r=height/cos((i%12-6)*tau/72)
            join=6.28-(r-height)*4.37
            x,rad=((-6.622,r*.971),(-6.51,r),(-6.32,r),(join-.018,r),
                   (join,r),(7.598,.098))[stage]
            ring.append((x,cos(a)*rad,height+sin(a)*rad))
        rings.append(ring)
    first=len(m.faces)
    m.loft(RUST,rings,False)
    end=m.faces.pop()
    m.surface.pop()
    begin=m.faces.pop()
    m.surface.pop()
    for ring,material in ((begin,RUST),(end,WOOD)):
        k=len(m.vertices)
        m.vertices.append(Vector((m.vertices[ring[0]].x,0,height)))
        for a,b in zip(ring,ring[1:]+ring[:1]):
            m.face((k,a,b),material)
    for i in range(72):
        m.surface[first+288+i]=(WOOD,True)
    t.mark("barrel","rim")
    t.turn("graphite","barrel",DARK,[(7.59,.094),(7.61,.098),(8.007,.036),
           (8.025,.027),(8.032,.014)],32,at=(0,0,height),axis=(1,0,0))
    profile=[(-7.79,.335),(-7.769,.362),(-7.728,.367),(-7.665,.367),(-7.637,.346),
             (-7.611,.346),(-7.59,.367),(-7.543,.367),(-7.513,.349),(-7.47,.349),
             (-7.45,.363),(-7.39,.363),(-6.95,.363),(-6.89,.363),(-6.87,.349),(-6.84,.349),
             (-6.82,.367),(-6.77,.367),(-6.75,.349),(-6.72,.349),(-6.69,.367),(-6.62,.367),(-6.594,.349)]
    depth=[.0]*len(profile)
    depth[11:13]=[.019,.019]
    t.turn("ferrule","barrel rim",BRASS,profile,144,at=(0,0,height),axis=(1,0,0),
           depth=depth,ribs=36,bands={4:DARK,8:DARK,14:DARK,18:DARK})
    t.turn("eraser","ferrule",BONE,[(-8.52,.202),(-8.491,.271),(-8.45,.299),
           (-8.38,.323),(-8.21,.327),(-7.754,.327)],48,at=(0,0,height),axis=(1,0,0))
    foil=Print(RUST,[(-5.76,-.18),(-4.44,-.18),(-4.44,.18),(-5.76,.18)])
    foil.text(BRASS,RUST,"HB",-5.1,-.143,.671,.286)
    for s in (-1,1):
        foil.rectangle(BRASS,-5.1+s*.516,0,.066,.247)
    foil.press(t,"foil","barrel",2*height+.004,.009)
    t.move(start,9.23,-11.67,angle=52)


def spoon(t):
    t.group="spoon"
    m=t.model
    start=len(m.vertices)
    profile=[(.115,0),(.216,.009),(.386,.073),(.588,.201),(.735,.355),(.859,.551),
             (.943,.76),(.986,.91),(1,.99),(.993,1.027),(.976,1.048),(.956,1.044),
             (.942,1.026),(.92,.958),(.895,.853),(.804,.61),(.675,.415),(.54,.278),
             (.354,.171),(.196,.118),(.102,.115)]
    rings=[]
    for r,z in profile:
        rings.append([(r*1.424*cos(a)*(1+.183*sin(a)),2.191*r*sin(a),z)
                      for a in (i*tau/72 for i in range(72))])
    m.loft(BRASS,rings)
    t.mark("bowl","rim")
    # Il ventre e la coda hanno due impronte sul piano. Il collo risale alla vasca.
    profile=[(-11.92,.109,.218,.088),(-11.862,.291,.199,.109),(-11.671,.514,.166,.126),
             (-11.411,.602,.141,.138),(-11.072,.624,.14,.14),(-10.68,.584,.14,.14),
             (-10.21,.51,.168,.146),(-9.61,.432,.227,.139),(-8.38,.342,.342,.134),
             (-6.55,.283,.523,.122),(-4.27,.259,.798,.113),(-3.33,.266,.93,.112),
             (-2.72,.29,1.023,.116),(-2.482,.303,1.025,.118),(-2.28,.315,1.01,.119),
             (-2.105,.342,.953,.111)]
    rings=[]
    for y,r,z,h in profile:
        rings.append([(r*cos(a),y,z-h*sin(a)) for a in (i*tau/28 for i in range(28))])
    m.loft(BRASS,rings)
    t.mark("stalk","rim bowl")
    t.turn("badge","stalk",INK,[(.24,.354),(.285,.352),(.309,.321),(.32,.288),
           (.321,.257),(.329,.205),(.334,.09)],48,at=(0,-11.034,0),bands={1:BRASS,2:BRASS})
    for i,h in enumerate((.087,.171,.293,.165,.084)):
        m.box(BRASS,((i-2)*.072,-11.034,.333),(.035,h,.032),.013,.006)
        t.mark(f"bar{i}","badge")
    t.move(start,*SPOON)


def biscuit(t):
    m=t.model
    start=len(m.vertices)
    t.group="napkin"
    for j in range(3):
        m.box(PAPER,(-.012*j,.012*j,.0375+.075*j),(8.86-.081*j,8.48-.086*j,.075),
              .131,.024,steps=4,rotation=(0,0,.15*j))
        t.mark(f"linen{j}","rim" if not j else f"linen{j-1}")
    # Bordo pressato, due diagonali alternate.
    for j in range(4):
        for i in range(28):
            a=j*pi/2
            u,v=(i-13.5)*.255,3.892 if not j%2 else 4.047
            m.box(PAPER,(u*cos(a)-v*sin(a)-.024,u*sin(a)+v*cos(a)+.024,.223),
                  (.126,.149,.032),.057,.011,steps=2,rotation=(0,0,45+j*90))
            t.mark(f"dot{j}_{i}","linen2")
    t.group="cookie"
    begin,faces=len(m.vertices),len(m.faces)
    rings=[]
    path=[(.225,2.53),(.244,2.677),(.293,2.865),(.359,3.01),(.562,3.143),
          (.696,3.201),(.834,3.176),(.995,3.087),(1.116,2.934),(1.247,2.688),
          (1.365,2.441),(1.456,2.173),(1.479,1.891),(1.451,1.669),(1.397,1.48),
          (1.302,1.301),(1.17,1.144),(1.026,1.056),(.891,.979),(.794,.849),(.791,.48)]
    for j,(z,r) in enumerate(path):
        ring=[]
        for i in range(176):
            a=i*tau/176
            wave=11*a+2.64*z-.87*r+.089*sin(6*a)
            fluting=.597*cos(wave)-.153*cos(wave*2)+.113*sin(wave*2)
            blend=min(1.,max(0.,(r-.97)*1.44))
            radius=r*(1+blend*(.127*fluting+.018*sin(7*a)+.006*sin(27*a+j)))
            h=z+blend*max(0.,z-.325)*(.154*fluting+.019*cos(38*a+j)+.024*sin(15*a))
            ring.append((radius*cos(a),radius*sin(a),h))
        rings.append(ring)
    m.loft(HONEY,rings)
    t.mark("dough","linen2")
    surface=BVHTree.FromPolygons(m.vertices[begin:],[[k-begin for k in f] for f in m.faces[faces:-2]])
    t.turn("jam","dough",RUST,[(.872,1.012),(1.035,1.084),(1.163,1.183),(1.216,1.152),
           (1.235,1.098),(1.259,.984),(1.293,.768),(1.329,.489),(1.343,.292),(1.348,.124)],
           88,ribs=7,depth=[0,.006,.02,.018,.026,.027,.02,.013,.008,0])
    rng=Random(830)
    # Ogni cristallo è centrato sulla superficie effettiva del frollino.
    for i in range(51):
        a=(i+rng.random()*.54)*tau/51
        r=rng.uniform(1.644,2.601)
        hit=surface.ray_cast(Vector((r*cos(a),r*sin(a),3)),-Z)[0]
        s=rng.uniform(.064,.12)
        m.box(PAPER,hit,(s,s*.79,s*.93),.012,.004,steps=1,
              rotation=(i*35,i*17,i*65))
        t.mark(f"sugar{i}","dough")
    t.move(start,*CAKE,angle=-6)

def build(name,parts=None):
    t = Table()
    stand(t)
    paper(t)
    espresso(t)
    spoon(t)
    pencil(t)
    biscuit(t)
    # I tre volumi convessi di collisione conservano quote, lati e rotazione originali.
    for i, profile in enumerate(([(43.3,25),(45.8,30),(47.98,30)],
                                 [(5,6.1),(43.3,6.1)],
                                 [(0,19.3),(2.15,19.3),(5,8.1)])):
        hull=Model()
        hull.loft(WALNUT,[[(r*cos(a),r*sin(a),z) for a in (k*tau/20 for k in range(20))]
                          for z,r in profile])
        hull.finish(f"UCX_{name}_{i:02}",128).data.materials.clear()
    if parts is not None:
        parts.extend(t.parts)
    return t.finish(name)


if __name__=="__main__":
    export_static(__file__,build)
