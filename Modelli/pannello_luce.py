"""Regolatore della sala. Quote in centimetri, asse ottico +X, destra di chi guarda +Y."""
from math import cos, sin, tau, radians
from mathutils import Vector

from nicchia import PALETTE, LENS, plate, screw
from regia import Rack, WOOD, DARK, RUBBER, GOLD, STEEL, TEAL, PAPER

BODY = "SM_PannelloLuce"
DIAL = "SM_ManopolaLuce"
AXIS = -.5
# Profondità, posizione orizzontale, quota, altezza nominale e larghezza massima.
LEGENDS = (
    ("L U C E",3.628,0,13.50,1.31,11.),
    ("Tramonto",3.628,0,11.04,2.50,17.4),
    ("50%",6.032,0,AXIS,2.15,6.45),
    ("E",3.941,-5.27,-12.62,1.86,5.),
    ("ATMOSFERA",3.941,-5.27,-14.53,1.16,8.35),
    ("C",3.941,5.27,-12.62,1.86,5.),
    ("COLORE",3.941,5.27,-14.53,1.16,8.35),
    ("Rotella   ·   Intensità",3.297,0,-17.35,1.36,16.9)
)


class Control(Rack):
    def complete(self,name):
        obj = self.coat(name,PALETTE,95000)
        data = obj.data
        uv = data.uv_layers.active.data
        for p in data.polygons:
            slot = data.materials[p.material_index].name
            side = max(range(3),key=lambda j:abs(p.normal[j]))
            for k in p.loop_indices:
                d,u,z = self.vertices[data.loops[k].vertex_index]
                a,b = ((u,z),(d,z),(u,d))[side]
                if slot == WOOD:
                    # Noce a vena verticale con ritorno sui fianchi.
                    a = .16+(z if side!=2 else d)/62.
                    b = .51+(u if side!=1 else (.87*d+10.2)*(1 if u>0 else -1))/40.
                else:
                    a,b = a/13.24,b/13.24
                uv[k].uv = (a,b)
        return obj


def frame(m,slot,y,z,w,h,r,front,depth,band,bevel,steps=9):
    """Cornice vuota con battuta e due spigoli smussati sul lato in vista."""
    rings=[]
    for d,trim in ((front-depth,0),(front-bevel,0),(front,bevel),
                   (front,band-bevel),(front-bevel,band),(front-depth,band)):
        ring=[]
        for i,(sy,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(steps+1):
                a=tau*(i+j/steps)/4
                ring.append((d,y+sy*(w/2-r)+(r-trim)*cos(a),z+sz*(h/2-r)+(r-trim)*sin(a)))
        rings.append(ring)
    m.loft(slot,rings,False,closed=True)


def turn(m,slot,z,profile,*,y=0,n=96,closed=False):
    """Tornitura attorno all'asse X, profilo esterno dal fondo al fronte."""
    first=len(m.surface)
    rings=[[(d,y+r*cos(tau*i/n),z+r*sin(tau*i/n)) for i in range(n)] for d,r in profile]
    m.loft(slot,rings,True,closed=closed)
    # Piani, smussi e sottili filetti di luce conservano lo spigolo vivo.
    for j in range(len(rings) if closed else len(rings)-1):
        a,b=profile[j],profile[(j+1)%len(rings)]
        if abs(b[1]-a[1])>=abs(a[0]-b[0]):
            m.surface[first+j*n:first+(j+1)*n]=[(slot,False)]*n


def grip(m):
    """Zigrinatura incrociata vera. I fondi di due rombi contigui condividono lo spigolo."""
    around,rows=192,8
    first=len(m.vertices)
    for j in range(rows+1):
        for i in range(around):
            a=tau*i/around
            d=4.46+1.184*j/rows
            r=5.003 if (i+j)%2 and j not in (0,rows) else 4.914
            m.vertices.append(Vector((d,r*cos(a),r*sin(a))))
    for j in range(rows):
        for i in range(around):
            p=first+j*around+i
            q=first+j*around+(i+1)%around
            if (i+j)%2:
                m.face((p,q,p+around),GOLD)
                m.face((q,q+around,p+around),GOLD)
            else:
                m.face((p,q,q+around),GOLD)
                m.face((p,q+around,p+around),GOLD)
    m.face(reversed(range(first,first+around)),GOLD)
    last=first+rows*around
    m.face(range(last,last+around),GOLD)


def wheel(m):
    # Il mozzo e la presa si muovono insieme. La cifra resta diritta sul disco liscio.
    turn(m,DARK,0,[(3.63,3.8),(3.75,4.27),(4.13,4.27),(4.17,4.46)])
    turn(m,GOLD,0,[(4.12,4.77),(4.19,4.985),(4.32,5.014),(4.39,4.957),(4.47,4.928)])
    grip(m)
    turn(m,GOLD,0,[(5.636,4.936),(5.67,5.008),(5.773,5.008),(5.86,4.934),(5.923,4.78)])
    turn(m,DARK,0,[(5.91,4.76),(5.946,4.699),(5.963,4.639)])
    turn(m,TEAL,0,[(5.952,4.54),(5.991,4.47),(6.004,4.324)])
    # Gola diamantata e bordo dell'inserto centrale in lamiera brunita.
    m.collar(GOLD,(6.008,0,0),(1,0,0),3.64,3.566,.018,112)
    m.collar(DARK,(6.007,0,0),(1,0,0),3.535,3.466,.015,112)
    turn(m,DARK,0,[(6.001,3.446),(6.012,3.402)])
    # Indice d'avorio su due battute e lente circolare a filo con la ghiera.
    plate(m,DARK,0,4.082,.481,1.09,5.984,6.028,.208,.011,5)
    plate(m,LENS,0,4.082,.242,.908,6.016,6.052,.107,.012,6)
    turn(m,LENS,4.683,[(5.92,.109),(5.984,.112),(6.01,.102)],n=20)
    m.collision((4.84,0,0),(2.42,9.98,9.98))


def mounting(m):
    # Piastra posteriore disaccoppiata, impronta delle viti, prese d'aria e invito del connettore.
    plate(m,RUBBER,0,0,24.5,38.44,-.058,.214,1.82,.094,8)
    plate(m,DARK,0,0,25.084,38.97,.153,.617,2.,.148,8)
    frame(m,GOLD,0,0,24.1,38.,1.61,.024,.094,.096,.019)
    for s in (-1,1):
        for t in (-1,1):
            turn(m,STEEL,t*16.43,[(-.102,.634),(-.044,.69)],y=s*9.841,n=32)
            screw(m,s*9.841,t*16.43,-.158,.478,(s+2*t)*.34,-1,DARK)
        for k in range(13):
            plate(m,DARK,(k-6)*1.322,12*s,.506,3.76,-.105,-.044,.24,.021,4)
        plate(m,STEEL,s*6.62,0,1.48,6.13,-.116,-.037,.42,.019,6)
        for k in (-1,1):
            turn(m,RUBBER,k*2.15,[(-.147,.49),(-.103,.49)],y=s*6.62,n=24)
        plate(m,RUBBER,6.62*s,0,.574,4.55,-.15,-.106,.266,.018,4)
    plate(m,DARK,0,0,8.6,6.13,-.151,-.025,.85,.047,6)
    frame(m,STEEL,0,0,6.9,3.68,.58,-.128,.104,.167,.026)
    plate(m,RUBBER,0,0,6.58,3.26,-.182,-.132,.456,.013,6)
    for i in range(8):
        plate(m,GOLD,(i-3.5)*.746,0,.335,1.938,-.227,-.163,.151,.02,3)


def housing(m):
    mounting(m)
    # Cornice esterna in noce, ombra sotto la piastra e doppio filetto d'ottone.
    plate(m,WOOD,0,0,26.8,40.44,.491,3.09,2.607,.514,12)
    frame(m,GOLD,0,0,26.817,40.457,2.618,1.32,.132,.102,.018)
    frame(m,RUBBER,0,0,24.95,38.55,1.88,3.173,.243,.334,.043)
    frame(m,GOLD,0,0,24.67,38.27,1.77,3.254,.198,.208,.047)
    plate(m,TEAL,0,0,24.252,37.85,3.004,3.228,1.584,.079,10)
    frame(m,GOLD,0,0,23.735,37.34,1.413,3.249,.055,.064,.012)
    for s in (-1,1):
        for t in (-1,1):
            turn(m,DARK,t*17.53,[(3.208,.598),(3.252,.599),(3.28,.558)],y=s*10.67,n=32)
            screw(m,10.67*s,17.53*t,3.356,.445,.48*s+.173*t)
        for j in (-1,1):
            plate(m,GOLD,5.49*s,17.008+j*.149,5.84,.069,3.218,3.258,.032,.009,3)
        # Discreti tagli di ventilazione sui due fianchi.
        for j in range(8):
            m.box(RUBBER,(1.93,13.393*s,7.23-j*2.06),(1.05,.281,.057),.129,.017,4,(90,0,0))
    for j,h in enumerate((.683,1.23,1.864,1.23,.683)):
        plate(m,LENS,.658*(j-2),17.,.343,h,3.19,3.31,.157,.033,6)
    # Finestra fumé con labbro in ottone, guarnizione e due riflessi sul bisello.
    plate(m,RUBBER,0,12.261,21.5,6.942,3.18,3.403,1.263,.084,8)
    frame(m,GOLD,0,12.261,21.17,6.615,1.175,3.624,.309,.184,.038)
    frame(m,DARK,0,12.261,20.78,6.235,1.03,3.575,.221,.131,.034)
    plate(m,DARK,0,12.261,20.498,5.975,3.34,3.563,.881,.085,9)
    for s in (-1,1):
        plate(m,GOLD,5.832*s,13.55,4.572,.065,3.54,3.59,.03,.008,3)


def scale(m):
    turn(m,RUBBER,AXIS,[(3.186,7.933),(3.274,7.94),(3.359,7.82)])
    turn(m,GOLD,AXIS,[(3.341,7.762),(3.406,7.764),(3.47,7.652)])
    turn(m,DARK,AXIS,[(3.456,7.565),(3.559,7.435)])
    turn(m,TEAL,AXIS,[(3.554,6.08),(3.601,6.008)])
    m.collar(GOLD,(3.625,0,AXIS),(1,0,0),5.949,5.778,.106,112)
    turn(m,RUBBER,AXIS,[(3.588,5.777),(3.732,5.71)])
    turn(m,LENS,AXIS,[(3.715,5.645),(3.811,5.58),(3.868,5.46),(3.873,5.227),(3.775,5.125),(3.715,5.125)],closed=True)
    turn(m,DARK,AXIS,[(3.699,5.174),(3.894,5.136),(3.979,4.96)])
    # 10 divisioni principali, ciascuna con tre suddivisioni.
    for i in range(37):
        a=radians(-135.+i*7.5)
        major=i%4==0
        length=.943 if major else (.532 if i%2==0 else .307)
        r=7.231-length/2
        start=len(m.vertices)
        plate(m,PAPER if major else GOLD,0,r,.182 if major else .088,length,
              3.542,3.602,.077 if major else .039,.009,3)
        for p in m.vertices[start:]:
            p.y,p.z=p.y*cos(a)+p.z*sin(a),AXIS-p.y*sin(a)+p.z*cos(a)
    for s in (-1,1):
        plate(m,PAPER,2.72*s,-6.369,1.04,.179,3.548,3.619,.082,.021,4)
        plate(m,PAPER,2.72,-6.369+s*.289,.179,.462,3.548,3.617,.082,.021,4)
    # Un piccolo sole in ottone fra i due estremi della scala.
    turn(m,GOLD,-7.123,[(3.55,.424),(3.619,.384)],n=28)
    for i in range(8):
        a=tau*i/8
        m.rod(GOLD,(3.602,.572*cos(a),-7.123+.572*sin(a)),(3.602,.789*cos(a),-7.123+.789*sin(a)),.044,8)


def switches(m):
    # Il diffusore degli scalini scorre dietro a un pettine di separatori.
    plate(m,DARK,0,-9.484,20.2,1.47,3.196,3.332,.51,.049,8)
    frame(m,GOLD,0,-9.484,20.,1.36,.442,3.424,.17,.118,.023,6)
    plate(m,RUBBER,0,-9.484,19.65,1.054,3.30,3.37,.282,.02,5)
    for i in range(11):
        plate(m,DARK,1.92*(i-5),-9.484,.167,1.002,3.332,3.485,.078,.024,4)
    for s in (-1,1):
        u=s*5.27
        plate(m,RUBBER,u,-13.541,10.411,5.494,3.205,3.407,.932,.073,7)
        frame(m,GOLD,u,-13.541,10.18,5.269,.847,3.531,.24,.134,.037,6)
        plate(m,DARK,u,-13.541,9.664,4.794,3.312,3.881,.588,.212,8)
        frame(m,TEAL,u,-13.541,9.2,4.332,.505,3.897,.084,.173,.027,6)
        for t in (-1,1):
            plate(m,GOLD,u+2.60*t,-12.628,1.96,.089,3.846,3.913,.04,.019,4)
    for s in (-1,1):
        plate(m,GOLD,8.17*s,-17.348,1.684,.072,3.215,3.267,.034,.015,4)


def export_part(name,fabric_folder):
    from banco_ottico import walnut,metal
    from tempfile import TemporaryDirectory
    from pathlib import Path
    with TemporaryDirectory(dir=fabric_folder) as tmp:
        for label,make in (("Officina",metal),("NoceLeggio",walnut)):
            if name==DIAL and label=="NoceLeggio":
                continue
            if all((fabric_folder/f"T_{label}_{k}.png").exists() for k in ("Ruvido","Rilievo","Tinta")):
                continue
            make(Path(tmp))
            for path in Path(tmp).glob("*.png"):
                path.replace(fabric_folder/path.name)
    return build(name)


def build(name):
    m=Control()
    if name==DIAL:
        wheel(m)
    elif name==BODY:
        housing(m)
        scale(m)
        switches(m)
        m.collision((1.91,0,0),(3.92,26.8,40.44))
    else:
        raise ValueError(name)
    return m.complete(name)
