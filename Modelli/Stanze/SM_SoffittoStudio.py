"""Soffitto dello studio. Quote in cm, asse Y invertito rispetto a BuildStudio."""
from math import dist
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from comune import export_model
from regia import Rack, FINISHES, GOLD, DARK, RUBBER, STEEL, WOOD, PAPER, TEAL, BLUE

GYPSUM='MI_ForiStudio'
BORDER='MI_GessoStudio'
CORONA='MI_GolaStudio'
COATS={**FINISHES, GYPSUM:((.291,.306,.316),.82,0.),
       BORDER:((.273,.287,.296),.84,0.), BLUE:((.446,.292,1.),.42,0.),
       CORONA:((.446,.292,1.),.54,0.)}
PALETTE=((.446,.292,1.),(.04,.88,.68),(1.,.21,.08))
ROWS=(374,86,-56,-198)
TRACKS=(191,-298)
SPOTS=(-371,-174,13,175,371)
COLUMNS=(-232,0,232)
WIDTHS=(8.67,15.275)
LENGTHS=(438,448)
SIDES=('Ingresso','Schermo','Regia','Nicchia')


def rectangle(a,b,c,d,chamfer=0):
    if not chamfer:
        return [(a,b),(c,b),(c,d),(a,d)]
    k=chamfer
    return [(a+k,b),(c-k,b),(c,b+k),(c,d-k),(c-k,d),(a+k,d),(a,d-k),(a,b+k)]


class Ceiling(Rack):
    def __init__(self):
        super().__init__()
        self.parts={}
        self.veneers=[]
        self.center={}
        self.first=0

    def end(self,name):
        assert self.first<len(self.vertices) and name not in self.parts
        self.parts[name]=range(self.first,len(self.vertices))
        self.first=len(self.vertices)

    def complete(self,name):
        obj=self.coat(name,COATS,115000)
        data=obj.data
        uv=data.uv_layers.active.data
        for face in data.polygons:
            slot=data.materials[face.material_index].name
            for i in face.loop_indices:
                idx=data.loops[i].vertex_index
                x,y,z=data.vertices[idx].co
                if slot==GYPSUM and abs(face.normal.z)>.999:
                    cx,cy=self.center[idx]
                    uv[i].uv=((x-cx/100)/.18+3,(y-cy/100)/.18+3)
                elif slot!=WOOD:
                    uv[i].uv*=5.
        for start,count,profile,values,offset in self.veneers:
            # Sviluppo continuo delle fibre lungo tutto il risvolto della cornice.
            perimeter=[0.]
            for a,b in zip(profile,profile[1:]+profile[:1]):
                perimeter.append(perimeter[-1]+dist(a,b))
            for k in range(count):
                f=data.polygons[start+k]
                for i,u,v in zip(f.loop_indices,(0,0,1,1),(k,k+1,k+1,k)):
                    uv[i].uv=(offset[0]+values[u][v%count]/294,offset[1]+perimeter[v]/77)
        return obj


def tiles(m):
    m.box(RUBBER,(0,60,318.64),(875.9,895.9,1.72))
    m.end('Solaio · velo acustico')
    for row in range(8):
        for col in range(8):
            x=(col-3.5)*108
            y=(row-3.5)*108+60
            a=len(m.vertices)
            m.box(GYPSUM,(x,y,317.125),(104.4,104.4,1.25))
            for i in range(a,len(m.vertices)):
                m.center[i]=x,y
            for side in (-1,1):
                m.box(BORDER,(x+side*53.027,y,317.125),(1.644,107.7,1.25))
                m.box(BORDER,(x,y+side*53.027,317.125),(104.39,1.644,1.25))
        m.end(f'Gesso · campo {row+1}')
    for side in (-1,1):
        m.box(BORDER,(435*side,60,317.125),(5.89,895.9,1.25))
        m.box(BORDER,(0,60+441*side,317.125),(863.89,13.89,1.25))
    m.end('Compensazioni perimetrali')
    for cx in COLUMNS:
        for cy in ROWS:
            m.rod(RUBBER,(cx+74,cy-31,316),(cx+74,cy-31,316.497),3.08,32)
            for x in (cx-87,cx+87):
                for y in (cy-42,cy+42):
                    m.rod(DARK,(x,y,316),(x,y,316.34),3.22,32)
                    m.rod(RUBBER,(x,y,316.345),(x,y,316.497),3.28,32)
        m.end(f'Distanziali · asse {cx}')


def cove(m,side):
    # La sezione è definita dal filo esterno verso la parete. Profondità
    # differente sui due lati, con raccordo obliquo comune alle due bisettrici.
    i=side%2
    sign=1 if side<2 else -1
    half=LENGTHS[i]
    depth=WIDTHS[1]
    across=WIDTHS[1-i]
    def point(t,d,h):
        r=LENGTHS[1-i]-WIDTHS[i]*(1-d/depth)
        return (sign*r,60+sign*t,h) if i else (sign*t,60-sign*r,h)

    def profile(mat,shape,left=None,right=None,slit=.018,seed=0):
        # Ordinamento antiorario nel piano (verso il centro, alto).
        shape=shape[::-1]
        lengths=[]
        rings=[]
        for edge,x in ((-1,left),(1,right)):
            values=[edge*(half-across*(1-d/depth)-slit) if x is None else x-edge*slit for d,h in shape]
            rings.append([point(t,d,h) for t,(d,h) in zip(values,shape)])
            lengths.append(values)
        if mat==WOOD:
            origin=min(lengths[0])
            lengths=[[v-origin for v in group] for group in lengths]
            m.veneers.append((len(m.faces),len(shape),shape,lengths,
                              (.018+.043*(seed%4),.021+.075*((seed*3)%5))))
        m.loft(mat,rings,False)

    # Canalino posteriore, zoccolo d'ombra e filetto di ottone da 2 mm.
    label=SIDES[side]+' · '
    profile(DARK,rectangle(depth-1.6,294.32,depth-.08,309.94,.09))
    profile(RUBBER,rectangle(2.28,294.22,depth-1.64,294.54,.07))
    profile(GOLD,rectangle(1.05,295.81,1.58,296.03,.044))
    profile(DARK,rectangle(1.61,295.744,depth-1.65,296.09,.037))
    m.end(label+'battute e filetto')
    limits=[None,-220,0,220,None]
    for k,(a,b) in enumerate(zip(limits,limits[1:])):
        for shape in (
            rectangle(1.15,294,2.25,295.71,.105),
            [(1.37,296.12),(depth-1.64,296.12),(depth-1.64,309.97),
             (1.21,309.97),(1.09,309.85),(1.09,309.08),(3.04,309.08),
             (3.04,304.92),(1.09,304.92),(1.09,296.4),(1.16,296.22)],
            rectangle(2.28,294.57,depth-1.64,295.70,.052)):
            profile(WOOD,shape,a,b,.065,side*5+k)
    m.end(label+'noce')
    # Una sola barra luminosa continua anche in prossimità delle giunzioni.
    profile(DARK,rectangle(2.67,305.08,3.01,308.92,.048))
    for upper in (False,True):
        lip=[(.11,305.02),(2.63,305.02),(2.63,305.28),(1.07,305.28),
             (1.07,305.51),(.78,305.51),(.78,305.73),(.059,305.73),
             (0,305.671),(0,305.13)]
        profile(DARK,[(d,614-h) for d,h in lip[::-1]] if upper else lip)
        profile(GOLD,rectangle(-.039,308.58,-.005,308.70,.012) if upper
                else rectangle(-.039,305.30,-.005,305.42,.012))
    for level in (305.68,308.32):
        profile(RUBBER,rectangle(.804,level-.143,1.012,level+.143,.027))
    m.end(label+'canale')
    # Elemento estraibile. La battuta interna copre il bordo della guarnizione.
    lens=[(.593,305.754),(.747,305.754),(.747,305.859),(1.174,305.859),
          (1.174,305.446),(1.301,305.446),(1.301,306.006),(.744,306.006),
          (.689,306.171),(.645,306.527),(.632,307)]
    lens=lens+[(d,614-h) for d,h in lens[-2::-1]]+[(.505,308.159),
          (.468,307.855),(.443,307.39),(.443,306.61),(.468,306.145),(.505,305.841)]
    for k,(a,b) in enumerate(((None,-38),(-38,38),(38,None))):
        profile(BLUE,lens,a,b,.009)
        m.end(label+('diffusore sinistro','sportello opale','diffusore destro')[k])
    profile(TEAL,rectangle(2.535,306.31,2.645,307.69,.019))
    for a,b in ((None,-38),(38,None)):
        profile(PAPER,rectangle(2.288,306.69,2.516,307.31,.062),a,b)
    # Tratto ispezionabile, piazzole di taglio, resistenze e capsule ceramiche.
    for k in range(45):
        t=(k-22)*1.66667
        def component(mat,z,w,h,d1,d2):
            profile(mat,rectangle(d1,z-h/2,d2,z+h/2,.016),t-w/2,t+w/2,.002)
        component(PAPER,307,.52,.52,2.359,2.525)
        component(GOLD,307,.375,.367,2.301,2.352)
        if k%3==0:
            t+=.718
            for offset in (-.43,-.14,.14,.43):
                component(GOLD,307+offset,.332,.192,2.458,2.524)
        else:
            t+=.768
            component(DARK,307,.31,.198,2.401,2.522)
            for offset in (-.204,.204):
                component(STEEL,307+offset,.31,.187,2.395,2.522)
    m.end(label+'circuito')
    # Seconda linea indiretta. Il guscio esterno nasconde il nastro da terra.
    profile(DARK,rectangle(1.41,310.01,5.25,310.23,.036))
    profile(DARK,rectangle(4.971,310.263,5.24,311.174,.043))
    profile(CORONA,[(1.77,310.26),(3.96,310.26),(3.96,310.43),
                    (3.793,310.68),(3.48,310.79),(2.18,310.79),(1.856,310.67)])
    m.end(label+'luce indiretta')


def rail(m,y):
    # Le quote del pattino 061 sono riferite a Z=312, a 5 mm dal labbro.
    label=('Regia' if y>0 else 'Ingresso')+' · binario'
    def bar(slot,shape):
        m.loft(slot,[[(x,y+w,312+h) for w,h in shape] for x in (-406,415.94)],False)
    bar(DARK,rectangle(-2.499,4.03,2.499,4.49,.068))
    bar(STEEL,rectangle(-.588,3.664,.588,4.022,.038))
    for sign in (-1,1):
        def rib(slot,shape):
            bar(slot,[(sign*w,h) for w,h in shape[::sign]])
        rib(DARK,[(1.049,-.5),(2.414,-.5),(2.5,-.415),(2.5,4.019),
                  (1.907,4.019),(1.907,.073),(1.831,-.003),(1.049,-.003),
                  (1.004,-.048),(1.004,-.455)])
        rib(RUBBER,rectangle(1.09,3.389,1.897,4.018,.04))
        rib(DARK,rectangle(1.775,.432,1.896,3.381,.031))
        for j in range(3):
            h=1.238+.79*j
            rib(RUBBER,rectangle(1.396,h-.306,1.762,h+.306,.044))
            rib(GOLD,rectangle(1.232,h-.141,1.388,h+.141,.036))
    bar(STEEL,rectangle(-1.478,-.55,-1.364,-.506,.015))
    m.end(label)
    # Testa di alimentazione, giunto isolante e terminale cieco.
    m.box(RUBBER,(-406.18,y,313.993),(.324,4.89,4.92),.121,.06)
    m.box(DARK,(-411.689,y,313.982),(10.656,4.99,4.998),.26,.11,4)
    m.box(DARK,(416.49,y,313.988),(1.024,4.997,4.99),.19,.084,4)
    m.box(RUBBER,(-411.66,y,311.439),(8.945,3.923,.074),.337,.028,5)
    m.box(DARK,(-411.66,y,311.331),(8.711,3.674,.121),.286,.054,5)
    for k in range(6):
        x=-413.26+.64*k
        m.box(RUBBER,(x,y,311.24),(.238,2.475,.045),.092,.014,3)
    for x in (-415.027,-408.25):
        m.rod(STEEL,(x,y,311.126),(x,y,311.263),.363,24)
        m.rod(RUBBER,(x,y,311.096),(x,y,311.119),.191,6)
    m.end(label+' · testate')


def build(name='SM_SoffittoStudio',sections=None):
    m=Ceiling()
    tiles(m)
    for side in range(4):
        cove(m,side)
    for y in TRACKS:
        rail(m,y)
    m.collision((0,60,318),(878,898,3))
    if sections is not None:
        sections.update(m.parts)
    return m.complete(name)


def bake(name,fabric_folder):
    from finiture_soffitto import textures
    build(name)
    textures(fabric_folder)


if __name__=='__main__':
    export_model(__file__,bake,with_textures=True)
