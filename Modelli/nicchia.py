"""Falegnameria e montaggio della nicchia illuminata. Centimetri, fronte +X."""

from math import cos, sin, tau

from mathutils import Vector

from cifre_nicchia import FACE, LENS, caption, numerals
from regia import DARK, GOLD, RUBBER, STEEL, WOOD, FINISHES, Rack

FELT = "MI_FeltroNicchia"
RADII = (90,0,90)
PALETTE = {
    **FINISHES,
    FELT:((.044,.078,.091),.884,0.),
    FACE:((.874,.773,.565),.312,.176),
    LENS:((.938,.731,.491),.27,.0),
}
BODY = "SM_NicchiaStudio"
DIGITS = tuple(f"SM_NumeroStudio{i:02}" for i in range(1,9))


class Enclosure(Rack):
    def __init__(self):
        super().__init__()
        self.timber = {}

    def grain(self,start,column):
        self.timber.update(dict.fromkeys(range(start,len(self.vertices)),column))

    def complete(self,name):
        obj = self.coat(name,PALETTE,260000)
        data = obj.data
        uv = data.uv_layers.active.data
        for p in data.polygons:
            slot = data.materials[p.material_index].name
            side = max(range(3),key=lambda j:abs(p.normal[j]))
            for k in p.loop_indices:
                idx = data.loops[k].vertex_index
                d,u,z = self.vertices[idx]
                a,b = ((u,z),(d,z),(u,d))[side]
                if slot==WOOD:
                    part = self.timber[idx]
                    if part%2==0:
                        a,b = z if side!=2 else d,u if side!=1 else d
                    a = .504+a/(164 if part%2==0 else 126)
                    b = .122+.231*part+(b-(0 if abs(b)<18 else (53 if part%2==0 else 72)*(1 if b>0 else -1)))/83
                elif slot==FELT:
                    a,b = a/25.6,b/25.6
                else:
                    a,b = a/19.73,b/19.73
                uv[k].uv = (a,b)
        return obj


def plate(m,slot,x,z,width,height,back,front,r=.137,b=.038,n=5):
    m.box(slot,((back+front)/2,x,z),(width,height,front-back),r,b,n,RADII)


def screw(m,x,z,depth,r,angle,sign=1,slot=GOLD):
    m.collar(DARK,(depth-sign*.19*r,x,z),(sign,0,0),1.183*r,.839*r,.132*r,32)
    rings = []
    for h,rad in ((-.576,.519),(-.239,.976),(-.134,1.),(-.044,.925),(0,.825)):
        rings.append([(depth+sign*r*h,x+r*rad*cos(a),z+sign*r*rad*sin(a))
                      for a in (angle+tau*(i-.5)/28 for i in range(28))])
    m.loft(slot,rings)
    cap = m.faces.pop()
    m.surface.pop()
    m.face(cap[1:15],slot)
    m.face((*cap[15:],cap[0]),slot)
    gap = [cap[j] for j in (0,1,14,15)]
    base = len(m.vertices)
    m.vertices.extend(m.vertices[i]-Vector((sign*.163*r,0,0)) for i in gap)
    for i in range(4):
        j = (i+1)%4
        m.face((gap[i],gap[j],base+j,base+i),slot)
    m.face(range(base,base+4),DARK)


def surround(m,slot,section):
    edges = [(-1,-1),(-1,1),(1,1),(1,-1)]
    for i,(start,end) in enumerate(zip(edges,edges[1:]+edges[:1])):
        first = len(m.vertices)
        strips = []
        for sx,sz in (start,end):
            strips.append([(d,sx*(56-t-(.018 if i%2 else 0)),sz*(75-t-(0 if i%2 else .018)))
                           for t,d in section])
        # Orienta anche i profili incassati verso il centro della traversa.
        axis = Vector(strips[1][0])-Vector(strips[0][0])
        cross = sum(Vector(strips[0][j-1]).cross(Vector(p)).dot(axis)
                    for j,p in enumerate(strips[0]))
        if cross<0:
            strips = [row[::-1] for row in strips]
        m.loft(slot,strips,False)
        if slot==WOOD:
            m.grain(first,i)


def moulding(m):
    # Noce massello, un listello per lato. Scuretto fra la costa lucidata e
    # la fascia di testa. Il filetto riflette la luce sul bordo della nicchia.
    surround(m,WOOD,[
        (.532,3.54),(.253,3.629),(.114,3.789),(.038,3.956),(0,4.173),
        (0,5.636),(.054,5.816),(.128,5.939),(.189,5.976),(.189,6.18),
        (.046,6.254),(0,6.423),(0,8.615),(.041,8.777),(.128,8.914),(.265,9.036),
        (.432,9.121),(.641,9.152),(1.188,9.152),(1.311,9.095),(1.411,8.99),
        (1.498,8.798),(1.556,8.738),(1.767,8.738),(1.818,8.882),(1.966,8.943),
        (3.984,8.943),(4.117,8.89),(4.181,8.721),(4.428,8.721),(4.49,8.882),
        (4.545,8.938),(4.666,8.938),(4.783,8.857),(4.902,8.616),(5.,8.239),
        (5.,6.05),(4.91,5.998),(4.75,5.949),(4.75,3.641),(4.62,3.54)])
    surround(m,GOLD,[(1.476,8.709),(1.793,8.709),(1.786,8.92),(1.742,8.973),
                     (1.522,8.973),(1.488,8.937)])
    surround(m,DARK,[(4.108,8.684),(4.471,8.684),(4.403,8.793),(4.167,8.794)])
    surround(m,DARK,[(.128,5.951),(.26,5.93),(.26,6.243),(.12,6.245),(.073,6.166),(.073,6.025)])
    surround(m,GOLD,[(4.959,7.886),(5.205,7.886),(5.205,8.179),(5.173,8.269),
                     (5.078,8.333),(4.979,8.29)])
    surround(m,RUBBER,[(5.121,7.747),(5.494,7.747),(5.479,8.035),(5.417,8.089),(5.199,8.092)])
    for sx in (-1,1):
        for sz in (-1,1):
            screw(m,52.963*sx,67.774*sz,9.055,.416,1.983*sx+sz*.883)
            screw(m,48.766*sx,71.992*sz,9.055,.416,.937*sx+sz*.766)
    plate(m,DARK,0,0,102.91,140.94,3.73,6.093,.816,.247)
    plate(m,DARK,0,0,102.281,140.346,6.025,7.728,.667,.18)
    plate(m,FELT,0,0,101.41,139.41,7.662,8.,.637,.136,9)


def lighting(m):
    # Diffusore incastrato fra due labbri di alluminio. Il labbro a gradino
    # protegge la parte traslucida, i tappi si chiudono con una vite ciascuno.
    z = -47.
    plate(m,RUBBER,0,z,80.43,2.139,7.93,8.147,.583,.094,6)
    plate(m,DARK,0,z,80.132,1.944,8.073,8.446,.545,.103,6)
    plate(m,GOLD,0,z,79.892,1.784,8.392,8.555,.476,.051,6)
    plate(m,DARK,0,z,76.54,1.485,8.536,8.793,.485,.057,6)
    for sign in (-1,1):
        plate(m,STEEL,0,z+.596*sign,75.683,.111,8.691,8.858,.05,.024,4)
        plate(m,GOLD,39.117*sign,z,1.436,1.676,8.518,8.975,.42,.074,6)
        screw(m,39.117*sign,z,9.034,.289,.478*sign,slot=STEEL)
    plate(m,LENS,0,z,76.,.9,8.687,9.108,.397,.179,10)
    # Piccola barra nascosta nella traversa superiore.
    plate(m,DARK,0,69.223,95.832,.981,7.955,8.905,.238,.068)
    plate(m,GOLD,0,68.689,95.129,.119,8.758,8.928,.057,.024)
    plate(m,LENS,0,68.711,93.49,.199,8.117,8.718,.083,.045)


def mounting(m):
    # Listelli a incastro sul retro. Il taglio obliquo scarica il peso
    # sulle piastre a muro. Due tamponi elastici tengono verticale la cassa.
    for sign in (-1,1):
        for z in (-58,55):
            x = sign*41.7
            plate(m,RUBBER,x,z,12.37,11.23,.131,.379,.728,.092)
            plate(m,STEEL,x,z,11.986,10.825,.10,.197,.543,.036)
            for u in (-4.571,4.571):
                for v in (-4.,4.):
                    screw(m,x+u,z+v,.018,.438,u*.337+v,-1)
            for v in (-2.46,0.,2.46):
                plate(m,RUBBER,x,z+v,9.3,1.732,0,.166,.514,.064)
            plate(m,DARK,x,z,12.09,10.98,.319,1.02,.654,.208)
            plate(m,GOLD,x,z,11.68,10.604,1.,1.198,.536,.071)
            for u in (-4.571,4.571):
                for v in (-4.,4.):
                    screw(m,x+u,z+v,1.312,.412,u*.359+v,slot=STEEL)
            if z<0:
                plate(m,RUBBER,x,z,7.743,6.472,1.125,3.588,.865,.314)
                plate(m,DARK,x,z,8.361,7.284,3.182,3.896,.681,.188)
    for slot,shape in (
            (DARK,((1.18,51.61),(2.57,51.61),(2.57,57.112),(1.21,58.472))),
            (STEEL,((2.29,57.54),(3.376,56.454),(3.376,60.381),(2.29,60.381))),
            (GOLD,((2.532,57.311),(3.179,56.664),(3.179,57.041),(2.532,57.687)))):
        m.loft(slot,[[(d,u,z) for d,z in shape] for u in (45.09,-45.09)],False)
    plate(m,DARK,0,58.,91.286,11.516,3.214,3.817,.536,.104)
    for x in (-43.27,-21,0,21,43.27):
        screw(m,x,62.433,3.121,.422,x*.35,-1,STEEL)
    # Pannello d'ispezione del driver, pressacavo e coppia di conduttori.
    plate(m,RUBBER,0,-13,28.145,48.878,3.416,3.776,1.821,.103)
    plate(m,DARK,0,-13,27.761,48.433,3.171,3.532,1.681,.121)
    plate(m,STEEL,0,-13,27.147,47.841,3.084,3.214,1.492,.042)
    plate(m,DARK,0,-13,26.688,47.356,3.017,3.176,1.453,.047)
    for s in (-1,1):
        for z in (-34.,8.):
            screw(m,11.357*s,z,2.921,.438,.718*s+.278*z,-1,STEEL)
        for k in range(9):
            plate(m,RUBBER,6.42*s,1.08+.91*k,6.92,.563,2.962,3.08,.241,.052)
        for i in range(2):
            x,z = ((7.82*s,-9),(23.43*s,-47))[i]
            if i:
                m.collar(DARK,(3.397,x,z),(1,0,0),1.308,.452,.831,32)
            m.collar(RUBBER,(2.86,x,z),(1,0,0),.576,.20,.423,24)
            m.collar(STEEL,(2.978,x,z),(1,0,0),1.283,.67,.193,32)
            m.collar(RUBBER,(2.794,x,z),(1,0,0),.884,.373,.717,32)
    for s in (-1,1):
        controls = [Vector(v) for v in ((3.158,7.82*s,-9),(1.174,7.82*s,-9),
                    (1.219,19.5*s,-9.6),(1.41,23.43*s,-14),(1.41,23.43*s,-41.187),
                    (1.531,23.43*s,-47),(3.798,23.43*s,-47))]
        path = []
        for j in range(len(controls)-1):
            p,q = controls[j:j+2]
            before,after = controls[max(0,j-1)],controls[min(len(controls)-1,j+2)]
            for i in range(10):
                t = i/10
                v = p+(q-before)*(.5*t*(1-t)**2)+(q-p)*(3-2*t)*t*t-(after-p)*(.5*(1-t)*t*t)
                path.append((*v,.208))
        path.append((*controls[-1],.208))
        m.tube(RUBBER,path,10)
        for z in (-21,-37):
            x = 23.43*s
            plate(m,DARK,x,z,2.38,1.436,1.613,3.79,.391,.142)
            m.collar(GOLD,(1.41,x,z),(0,0,1),.394,.223,1.173,24)
            for u in (-.731,.731):
                screw(m,x+u,z,1.564,.256,x*.129+u,-1,STEEL)


def build(name):
    m = Enclosure()
    if name==BODY:
        moulding(m)
        lighting(m)
        mounting(m)
        caption(m)
        m.collision((6.331,0,0),(5.642,112,150))
    else:
        numerals(m,DIGITS.index(name)+1)
    return m.complete(name)
