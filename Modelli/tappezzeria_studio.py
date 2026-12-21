"""Riferimento locale dei quattro lati e profili della tappezzeria tesa."""

from math import cos, sin, tau

from mathutils import Vector

from regia import DARK, GOLD, RUBBER, STEEL, FINISHES, FRONT, Rack

FABRIC, WALNUT, EBONY = "MI_TramaPareti","MI_NocePareti","MI_CostaPareti"
PAINTS = (
    (.043,.084,.112),(.026,.101,.095),(.114,.048,.049),
    (.178,.132,.084),(.08,.057,.115)
)
COATS = {
    **FINISHES,
    FABRIC:(PAINTS[0],.87,0.),
    WALNUT:((1.,1.,1.),.401,0.),
    EBONY:((.493,.541,.596),.427,0.),
}
# Lato della porta, destro, fondo e sinistro. Profondità dal muro grezzo.
RUN = (440,450,440,450)
FOOT = (8.5,10,6,10)


class Walls(Rack):
    """Ogni lato si costruisce in (ascissa, aggetto, quota), in cm."""
    def __init__(self):
        super().__init__()
        self.vertical = set()
        self.shifts = {}
        self.wraps = {}
        self.sides = []
        self.local = []

    def grain(self,start,seed):
        self.shifts.update(dict.fromkeys(range(start,len(self.vertices)),seed))

    def vertical_grain(self,start):
        self.vertical.update(range(start,len(self.vertices)))

    def finish_side(self,side):
        start = len(self.local)
        self.sides.append(range(start,len(self.vertices)))
        for v in self.vertices[start:]:
            u,d,z = v
            self.local.append((u,d,z))
            x,y = ((u,-390+d),(440-d,60+u),(-u,510-d),(-440+d,60-u))[side]
            v.x,v.y = x,y

    def complete(self,name):
        obj = self.coat(name,COATS,295000)
        data = obj.data
        uv = data.uv_layers.active.data
        for p in data.polygons:
            mat = data.materials[p.material_index].name
            side = next(i for i,ids in enumerate(self.sides) if p.vertices[0] in ids)
            normal = p.normal
            axis = max(range(3),key=lambda j:abs(normal[j]))
            if side%2 and axis!=2:
                axis = 1-axis
            for loop in p.loop_indices:
                idx = data.loops[loop].vertex_index
                x,y,z = self.local[idx]
                a,b = ((y,z),(x,z),(x,y))[axis]
                if mat==FABRIC:
                    left,right,bottom,top,seed = self.wraps[idx]
                    # Sviluppa la stoffa sulle coste prima di entrare nella cava.
                    depth = max(0,1.816-y)
                    if axis!=2:
                        a = x+depth*(int(x>right-.725)-int(x<left+.725))
                        b = z+depth*(int(z>top-.725)-int(z<bottom+.725))
                    u,v = a/32+seed,b/32+seed*.63
                elif mat in (WALNUT,EBONY):
                    if idx in self.vertical and axis!=2:
                        a,b = z,a
                    seed = self.shifts.get(idx,0.)
                    u,v = a/143.7+.17*side+seed,b/37.45+.313*side+.52*seed
                else:
                    u,v = a/21.51,b/21.51
                uv[loop].uv = u,v
        return obj


def fastener(m,u,d,z,r,alpha,metal=GOLD):
    """Vite a testa svasata. Il fondo del taglio resta sotto le due guance."""
    rings = []
    m.collar(DARK,(u,d-r*.178,z),(0,1,0),1.091*r,.809*r,.114*r,24)
    for distance,rad in ((-.486,.646),(-.203,.996),(-.096,1.),(-.028,.938),(0,.842)):
        rings.append([(u+r*rad*cos(alpha+tau*(i-.5)/24),d+distance*r,
                       z-r*rad*sin(alpha+tau*(i-.5)/24)) for i in range(24)])
    m.loft(metal,rings)
    cap = m.faces.pop()
    m.surface.pop()
    m.face(cap[1:13],metal)
    m.face((*cap[13:],cap[0]),metal)
    seam = [cap[j] for j in (0,1,12,13)]
    start = len(m.vertices)
    m.vertices.extend(m.vertices[i]-Vector((0,.149*r,0)) for i in seam)
    for i in range(4):
        j = (i+1)%4
        m.face((seam[i],seam[j],start+j,start+i),metal)
    m.face(range(start,start+4),DARK)


def square(m,mat,left,right,low,top,inner,outer,r=.09,roll=.03):
    m.box(mat,((left+right)/2,(inner+outer)/2,(low+top)/2),
          (right-left,top-low,outer-inner),r,roll,3,FRONT)


def surface(m,a,b,low,top):
    """Rivestimento in tensione sul profilo con risvolto nella ganascia."""
    left,right = a+.121,b-.121
    bottom,upper = low+.117,top-.117
    seed = .1769*a+.0457*top
    start = len(m.vertices)
    square(m,FABRIC,left,right,bottom,upper,.407,2.,.897,.637)
    m.wraps.update(dict.fromkeys(range(start,len(m.vertices)),(left,right,bottom,upper,seed)))


def joint(m,x,low,top):
    # Le labbra estruse del binario prendono le due cimose. In fondo
    # rimane il rientro nero, più profondo del tessuto sui due lati.
    square(m,DARK,x-.391,x+.391,low+.11,top-.11,.277,.718,.11,.057)
    for sign in (-1,1):
        m.box(RUBBER,(x+sign*.129,1.02,(low+top)/2),(.116,.699,top-low-.59),.051)


def row(m,cuts,low,top):
    for a,b in zip(cuts,cuts[1:]):
        surface(m,a,b,low,top)
    for x in cuts[1:-1]:
        joint(m,x,low,top)


def field(m,cuts):
    left,right = cuts[0],cuts[-1]
    row(m,cuts,14.18,89.86)
    row(m,cuts,91.74,320)
    chair_rail(m,left,right)


def chair_rail(m,left,right):
    # Bordo in noce inserito nella fuga delle due campiture.
    square(m,DARK,left,right,89.81,91.79,.356,1.416,.153,.102)
    square(m,EBONY,left+.023,right-.023,89.962,91.61,1.264,1.961,.183,.081)
    square(m,GOLD,left+.076,right-.076,90.948,91.147,1.932,1.989,.081,.017)


def lining(m,side):
    limit = RUN[side]-2.046
    if side!=0:
        back = RUN[side] if side%2 else 438
        m.box(DARK,(0,.211,160),(back*2,.412,320))
        field(m,[-limit+i*limit/5 for i in range(11)])
        return

    # Gli incassi seguono i pezzi del 064 e del 067. Si tiene conto dei
    # 5,14 cm di sormonto del coprifilo e della sporgenza del davanzale.
    for a,b,lo,hi in ((-438,-64,0,320),(64,75.92,0,320),(350.08,438,0,320),
                      (-64,64,230,320),(75.92,350.08,0,111.51),(75.92,350.08,244.73,320)):
        m.box(DARK,((a+b)*.5,.211,(lo+hi)*.5),(b-a,.412,hi-lo))
    field(m,[-limit,-345,-252,-159,-65.07])
    row(m,[-65.07,0,65.07],231.04,320)
    cuts = [65.07,161,256,350.08,limit]
    row(m,cuts,14.18,89.86)
    chair_rail(m,65.07,limit)
    row(m,cuts,91.74,110.72)
    row(m,[65.07,75.],110.72,245.51)
    row(m,[351.,limit],110.72,245.51)
    row(m,cuts,245.51,320)
    # Risvolto del tessuto verso il bordo del telaio esistente.
    for x in (75.45,350.55):
        square(m,DARK,x-.48,x+.48,110.692,245.538,.276,1.525,.134,.061)
        square(m,RUBBER,x-.29,x+.29,110.915,245.315,1.412,1.883,.211,.104)
    for z in (111.116,245.109):
        square(m,DARK,75.96,350.04,z-.402,z+.402,.274,1.538,.181,.092)
        square(m,RUBBER,75.89,350.11,z-.241,z+.241,1.362,1.846,.169,.101)
    # Sottotelaio sul fondo dell'incasso. Si ferma a 0,1 mm dal noce
    # del 064, compreso il bordo inferiore dietro il davanzale.
    for a,b,lo,hi in ((75.66,76.85,75.66,76.26),(349.15,350.34,349.74,350.34)):
        # Il davanzale supera il filo di entrambi gli stipiti di 5,9 mm.
        square(m,DARK,a,b,111.874,116.56,.049,.847,.057,.032)
        square(m,DARK,lo,hi,116.568,120.292,.049,.847,.057,.032)
        square(m,DARK,a,b,120.3,244.126,.049,.847,.057,.032)
    for lo,hi in ((111.316,111.85),(244.15,244.951)):
        square(m,DARK,75.685,350.315,lo,hi,.047,.868,.077,.034)
