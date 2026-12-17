"""Distributore a bottiglie a rendere, con quattro ripiani e sportello di ritiro."""
import sys
from pathlib import Path
from math import cos, sin, pi, tau

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Ali"))
from banco_ala import Joinery
from comune import export_static
from loose import mark

W, O, B, K, S = 'MI_Noce','MI_Legno','MI_Ottone','MI_Metallo','MI_Alluminio'
T, L, C, R = 'MI_Petrolio','MI_Smalto','MI_Ceramica','MI_Argilla'
P, D, A, E = 'MI_Avorio','MI_Schermo','MI_Miele','MI_Opale'
F, H, J = 'MI_Parete','MI_Tela','MI_Risvolto'


# Ripiani dal basso verso l'alto, due colonne di tasti per ogni coppia.
SHELVES = ((0,5),(1,6),(2,3),(4,7))
FLAVORS = ("aranciata", "cedrata", "chinotto", "spuma", "gassosa", "amarena", "limone", "acqua")
LABEL = "MI_Toppa"
GREEN, BLUE, AMBER = "MI_Lamina", "MI_Indaco", "MI_Sepalo"
CHERRY, BROWN = "MI_Labbra", "MI_Terra"

# Vetro, smalto della capsula, raggio, altezza, attacco spalla, profilo e coste.
# L'ordine segue l'atlante a partire dalla cella in alto a sinistra.
DRINKS = (
    (AMBER, R,  3.98,22.26,12.67,(1.02,.97,.76,.53), 8),  # Aranciata
    (GREEN, A,  3.74,23.51,13.43,(.94,.76,.62,.47),16),   # Cedrata
    (BROWN, B,  4.12,21.39,12.31,(1.02,.98,.85,.58), 8),  # Chinotto
    (AMBER, T,  3.81,23.18,13.64,(1.04,.94,.66,.48), 0),  # Spuma
    (GREEN, C,  3.72,22.92,12.52,(.96,.79,.64,.54), 8),   # Gassosa
    (CHERRY,'MI_InOnda',3.92,21.75,12.57,(1,.94,.69,.43),16),  # Amarena
    (GREEN, L,  3.67,23.67,13.07,(.92,.88,.71,.52), 0),   # Limone
    (BLUE,  S,  3.54,23.56,14.31,(1.01,.92,.72,.56), 8),  # Acqua
)


def paper(m,x,y,z,r,cell,yaw,steps):
    """Etichetta fustellata sul solo fronte. Carta e adesivo hanno spessore."""
    outer = r+.064
    half = .93
    h = half*outer
    def section(a):
        return [(x+radius*sin(a),y-radius*cos(a),z+v)
                for radius,v in ((r-.09,h),(outer,h),(outer,-h),(r-.09,-h))]
    start = len(m.faces)
    m.loft(P,[section(yaw+half*(2*i/steps-1)) for i in range(steps+1)],False)
    for i in range(steps):
        m.surface[start+i*4+1] = LABEL,True
    m.soda_labels.append((start,steps,cell))


def finish_drinks(m,name):
    obj = m.finish(name,100000)
    uv = obj.data.uv_layers.active.data
    for start,n,cell in m.soda_labels:
        row,col = divmod(cell,4)
        for i in range(n):
            # Alto a sinistra, basso a sinistra, basso a destra, alto a destra.
            quad = obj.data.polygons[start+4*i+1]
            for loop,(t,v) in zip(quad.loop_indices,
                                  ((i/n,1),(i/n,0),((i+1)/n,0),((i+1)/n,1))):
                uv[loop].uv = ((col+.02+.96*t)/4,1-(row+.02+.96*(1-v))/4)
    return obj


def crown(m,x,y,z,ink,detail):
    """I ventuno denti serrano il labbro di vetro. Il piattello è infossato."""
    n = 84 if detail else 42
    shape = [(-.98,1.66,.135,S),(-.86,1.7,.139,ink),(-.41,1.593,.072,ink),
             (-.21,1.594,0,ink),(-.06,1.516,0,ink),(0,1.427,0,S),
             (-.011,1.235,0,ink),(-.066,1.203,0,ink)]
    start = len(m.faces)
    rings = []
    for h,r,k,_ in shape:
        rings.append([(x+b*cos(a),y+b*sin(a),z+h)
                      for a in (i*tau/n for i in range(n)) for b in [r+k*cos(21*a)]])
    m.loft(ink,rings)
    for i,(_,_,_,slot) in enumerate(shape[:-1]):
        first = start+i*n
        m.surface[first:first+n] = [(slot,True)]*n


def condensation(m,x,y,z,r,shoulder,yaw,cell,glass):
    """Gocce sul vetro ai lati della carta. Ogni piede segue il cilindro."""
    for side in (-1,1):
        for j in range(14):
            a = yaw+side*(1.027+.165*((j+cell)%4)+.036*sin(j*3.1+cell))
            h = z+4.49+(shoulder-5.45)*((j*5)%14)/13+.072*sin(j*2.7+cell)
            radius = .072+.052*cos(j*2.94+cell)**2+.057*(j%5==1)
            stretch = 1.16+.86*sin(j+side*cell)**4
            rings = []
            for d,f in ((-.36,.72),(.035,1),(.41,.818),(.65,.46),(.716,.21)):
                circle = []
                for i in range(10):
                    t = tau*i/10
                    u = radius*f*cos(t)*(1-.18*sin(t))
                    b = a+u/r
                    v = radius*(stretch*f*sin(t)-.23*d)
                    circle.append((x+(r+radius*d)*sin(b),y-(r+radius*d)*cos(b),h+v))
                rings.append(circle)
            m.loft(glass,rings)


def beverage(m,x,y,z,cell,yaw=0,detail=False):
    """Bottiglia verticale in coordinate Blender. La quota z è il piano di posa."""
    glass,ink,r,height,start,shoulder,flutes = DRINKS[cell]
    n = 64 if detail else 32
    # Fondello rientrante, anello di appoggio, zoccolo scanalato e regolo
    # dell'etichetta. Le coste non passano sotto la superficie della carta.
    foot = [
        (.78,.29,0),(.38,.57,0),(.035,.715,0),(0,.793,0),(.07,.88,0),
        (.26,.954,0),(.57,.987,0),(.87,1.006,0),(1.05,.997,0),
        (1.29,.964,.033),(3.39,.964,.033),(3.61,.993,0),(3.78,1.011,0),
        (3.99,1,0),(start-.37,1,0),(start-.27,1.016,0),(start,1,0)]
    profile = [(h,r*w,k) for h,w,k in foot]
    end = height-4.98
    cut = (.108,.36,.594,.831)
    for i,b in enumerate(shoulder):
        profile.append((start+(end-start)*cut[i],r*b,(.012,.037,.039,.017)[i]))
    profile.extend([(end,1.5,0),(height-3.87,1.413,0),(height-2.37,1.367,0),
                    (height-2.19,1.53,0),(height-1.94,1.53,0),(height-1.78,1.39,0),
                    (height-1.32,1.406,0),(height-1.23,1.58,0),(height-.77,1.57,0)])
    rings = []
    for h,w,k in profile:
        rings.append([(x+b*sin(a),y-b*cos(a),z+h) for i in range(n)
                      for a in [yaw+i*tau/n]
                      for b in [w*(1+k*cos(flutes*(a-yaw)) if flutes else 1)]])
    m.loft(glass,rings)
    paper(m,x,y,z+(start+3.7)*.5,r,cell,yaw,28 if detail else 14)

    # La fascetta a V si chiude sul davanti sotto il tappo.
    top = z+height
    sleeve = [(-4.28,1.516,.53,B),(-4.09,1.5,.45,ink),
              (-3.82,1.478,.31,P),(-3.01,1.454,.09,B),
              (-2.85,1.449,.07,ink),(-2.51,1.438,0,ink),
              (-2.51,1.301,0,P),(-4.28,1.37,.53,P)]
    n = 40 if detail else 16
    first = len(m.faces)
    m.loft(ink,[[(x+width*sin(a),y-width*cos(a),top+h-drop)
                 for i in range(n) for a in [yaw+i*tau/n]
                 for drop in [k*max(0,1-min(i,n-i)*5/n)]
                 for width in [w+drop*.08]] for h,w,k,_ in sleeve],closed=True)
    for i,(_,_,_,slot) in enumerate(sleeve):
        j = first+i*n
        m.surface[j:j+n] = [(slot,True)]*n
    # Sigillo a rilievo applicato sulla saldatura del collarino.
    stamp = [(1.37,.51),(1.54,.56),(1.64,.473),(1.64,.351),(1.69,.303)]
    first = len(m.faces)
    n = 22 if detail else 11
    m.tube(B,[(x+d*sin(yaw),y-d*cos(yaw),top-3.68,r) for d,r in stamp],n)
    for j in range(2*n,3*n):
        m.surface[first+j] = B,False
    m.surface[-1] = ink,False
    crown(m,x,y,top,ink,detail)
    if detail:
        # Bordino a rullo e solco di chiusura sul disco della capsula.
        for radius,metal in ((1.046,S),(.919,B)):
            m.loft(metal,[[(x+(radius+.038*cos(a))*cos(b),y+(radius+.038*cos(a))*sin(b),
                            top-.058+.041*sin(a)) for b in (j*tau/44 for j in range(44))]
                          for a in (i*tau/6 for i in range(6))],closed=True)
        for h in (1.11,3.83,start-.215):
            m.collar(glass,(x,y,z+h),(0,0,1),r+.098,r-.189,.11,56)
        condensation(m,x,y,z,r,start,yaw,cell,glass)


def build(name):
    m=Joinery()
    m.soda_labels=[]
    m.slab(K,0,38,5.5,138,66,11,6,1.43)
    m.panel(R,0,21,107,150,41,202,15,4,11)
    for x,w in ((-67,12),(52,38)):
        m.panel(R,x,55,107,w,35,162,5,2.36,5)
    m.panel(R,0,61,186,149,24,44,12,3,7)
    m.panel(R,0,61,31,149,24,47.26,12,3,7)
    m.panel(K,-14,41,110,97,3,115,5,.67)
    m.rim(S,0,72,108,143,194,12,2.11,2,11)
    m.panel(T,0,73.31,184,134,3,34,10,1.3,8)
    m.rim(B,0,74.74,184,132,32,9.5,.87,.8)
    # Distanziali, guarnizioni e griglia di ricircolo nel vano illuminato.
    for sign in (-1,1):
        for k in range(3):
            x=sign*(47+5.23*k)
            m.panel(C,x,74.98,184,1.72,.84,20-k*4,.81,.19,2,-18*sign)
        for z in (31,78,119,166):
            m.screw(sign*69.21,74,z)
    m.rim(D,-14,72.19,109,102,117,6.4,1.63,1.55)
    m.rim(C,-14,73,109,99,114,5.5,3.1,2.73)
    m.panel(D,-14,44,109,98,8,113,6)
    for s in (-1,1):
        m.panel(K,-14+s*47,60,109,3.4,29,111,1)
        m.panel('MI_LED',-14+s*45.4,63,109,1.6,4,106,.69,.32)
    for j in range(4):
        z=55+j*27
        m.slab(K,-14,60,z,91,23,2,.63,.24)
        m.panel(S,-14,70,z-.43,91,3,2.85,.94)
        if j==3:
            # La plafoniera dell'ultimo ripiano si fissa al cassonetto.
            m.panel(K,-14,67,z+27.39,90,8,2.52,1.03,.37)
        m.panel(E,-14,68,z+25.62,88,5,1.51,.64)
        for i in range(7):
            x=-50+12*i
            cell=SHELVES[j][0 if i<4 else 1]
            if (j,i) not in ((0,1),(3,3),(1,5)):
                start = len(m.vertices)
                beverage(m,x,-58-.61*sin(i*4.9+j),z+1,cell,.091*sin(i*1.94-j))
                mark(m, start, "la bottiglia di " + FLAVORS[cell], "Glass",
                     .53, "bottle", radius=DRINKS[cell][2], pull=(0, 27, 0))
            m.panel(C,x,71.64,z,8.35,.49,2,.67)
            m.panel(DRINKS[cell][1],x,71.95,z,5.66,.22,.78)
            m.rail(K,(x-6,49,z+1.42),(x-6,69,z+1.42),.49,6)
        # Le guide sono laterali. Il vano frontale rimane libero per sfilare le bibite.
        for h,r in ((3.6,.61),(16.3,.41)):
            for s in (-1,1):
                m.rail(K,(-14+46*s,64,z+h),(-14+43.61*s,64,z+h),r+.51,12)
                m.rail(S,(-14+43.61*s,64,z+h),(-14+43.61*s,49,z+h),r)
    m.rim(B,51,74.63,109,25.15,111,3.87,.88,.62)
    m.panel(T,51,73,109,26,4,112,4,1.16)
    m.panel(K,51,75,148,19,3,22,4,.67)
    m.panel(S,51,76.68,151,15,1,9,2,.38)
    m.panel(D,51,77.24,151,10,.5,1.76,.74)
    m.dial(B,51,76.36,142,3.54,2.51)
    m.panel(D,51,78.91,142,4.17,.54,.73,tilt=-31)
    for j in range(4):
        z=68+j*18
        for k,cell in enumerate(SHELVES[j]):
            x=45.4+11.2*k
            m.dial(K,x,74.92,z,5.03,1.72,20)
            m.dial(S,x,76.59,z,4.52,1,20)
            m.dial(DRINKS[cell][1],x,77.46,z,3.92,1.56,24)
            m.collar(B,(x,-78.97,z),(0,1,0),3.68,3.33,.38,24)
            # La lente bombata del pulsante ha la tinta del vetro della bibita.
            m.bezel(DRINKS[cell][0],x,z,[(78.91,2.87),(79.11,2.88),
                    (79.31,2.62),(79.51,1.96),(79.62,.76)],24)
            m.dial(K,x,74.83,z+6.53,1.14,1.31,12)
            m.dial(E,x,76.07,z+6.53,.75,.36,12)
    for q in (-1,1):
        m.dial(K,-14+q*29,75.81,39,1.7,1.16,16)
        m.screw(-14+q*29,76.89,39)
    m.panel(K,-14,73.17,33,81,3.18,26,6,1.49)
    m.rim(S,-14,74.34,33,79,24,5.21,1.21,1)
    m.panel(D,-14,74.8,33,75,1,19,3.58)
    m.panel(S,-14,75.61,39,65,2.1,6,2.72,.88)
    m.slab(C,-14,77,22,69,11,2.11,2,.52)
    for x in (-61,44):
        for j in range(6):
            m.panel(K,x,73.14,25+j*3,11 if x<0 else 31,1.12,1.2,.53)
    for j in range(19):
        m.slab(K,-42+j*3.13,78.7,23.21,1.07,5.14,.36,.48)
    return finish_drinks(m,name)


if __name__ == "__main__":
    export_static(__file__, build)
