"""Credenza porta dischi, giradischi a cinghia e ricevitore analogico."""
import sys
from pathlib import Path
from math import cos, sin, pi, tau

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Ali"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from banco_ala import Joinery
from comune import export_static
from loose import mark

W, O, B, K, S = 'MI_Noce','MI_Legno','MI_Ottone','MI_Metallo','MI_Alluminio'
T, L, C, R = 'MI_Petrolio','MI_Smalto','MI_Ceramica','MI_Argilla'
P, D, A, E = 'MI_Avorio','MI_Schermo','MI_Miele','MI_Opale'
F, H, J = 'MI_Parete','MI_Tela','MI_Risvolto'


def player(m):
    m.slab(K,-108,38,64.56,79,51,2,3.3,.73)
    m.slab(W,-108,38,68.47,82,55,6.21,4.12,1,5)
    m.slab(S,-108,38,71.8,80,54,.58,3.64,.18)
    m.turn(K,-117,37,[(72,22),(73,23),(74.2,23),(74.31,22.4)],64)
    m.turn(S,-117,37,[(74,22.6),(74.34,22.8),(75.3,22.5)],64)
    record = len(m.vertices)
    m.turn("MI_Suola",-117,37,[(75.3,21),(75.73,21)],96)
    for i in range(9):
        r=9+i*1.18
        m.collar(K,(-117,-37,75.73),(0,0,1),r+.065,r,.09,72)
    m.turn("MI_Toppa",-117,37,[(75.71,6.2),(75.84,6.2)],48)
    # Il perno di centratura resta invece sul giradischi.
    mark(m, record, 'il vinile', 'Plastic', .226, 'cylinder', group='vinile', pull=(0, 0, 9))
    m.turn(B,-117,37,[(75.81,.59),(76.7,.58),(76.91,.37)],20)
    m.turn(K,-81,23,[(72.08,5),(75.47,5.23),(77.16,4.83)],28)
    m.turn(B,-81,23,[(77,3),(79.61,3.4)],24)
    m.wire(S,[(-77,16,80),(-81,23,80),(-92,44,80),(-96,48,79),(-102,49,78)],.78,12)
    m.rail(K,(-77,16,80),(-79,19.5,80),2.71,24)
    m.slab(K,-102,49,77.94,6,2.61,2.52,.62,.44,3,-12)
    m.rail(B,(-103,49,77.24),(-103,49,75.76),.2,8)
    # Disco strobo, levetta di sollevamento, contrappeso e bilancia della testina.
    for i in range(64):
        a=tau*i/64
        m.rod(S,(-117+21.48*cos(a),-37+21.48*sin(a),75.31),
               (-117+22.34*cos(a),-37+22.34*sin(a),75.33),.17,6)
    m.turn(K,-78,40,[(72.09,2.41),(73,2.12),(76,.78),(77,.71)],16)
    m.rail(S,(-78,40,77),(-82,44,79),.39)
    m.rail(D,(-82,44,79),(-83,45,79.8),.61)
    m.slab(D,-89,29,72.34,2,12,.76,.87,.29)
    m.slab(O,-89,32,73.07,4,2.11,1.23,.56,.26)
    # Matrici incise nei solchi vuoti e anello di centratura dell'etichetta.
    label = len(m.vertices)
    m.collar(P,(-117,-37,75.86),(0,0,1),5.28,5.12,.08,48)
    for r in (1.14,3.83,6.41,7.36,8.12,12.77,17.42,20.56):
        m.collar(C if r<6 else D,(-117,-37,75.848 if r<6 else 75.736),
                 (0,0,1),r+.065,r,.037,64)
    for i in range(-4,5):
        h=.19+.58*cos(i*1.74)**2
        m.slab(C,-117+i*.37,34.49,75.868,.21,h,.082)
    for k in range(2):
        m.slab(P,-117,39.16+k*.54,75.871,3.91-1.11*k,.23,.082)
    mark(m, label, 'il vinile', 'Plastic', .226, 'cylinder', group='vinile', pull=(0, 0, 9))
    for i in range(4):
        t=tau*(.125+.25*i)
        m.turn(S,-108+50.24*cos(t),38+31.14*sin(t),[(72,1.19),(72.37,1.37),(72.58,1.2)],12)
        m.slab(K,-108+50.24*cos(t),38+31.14*sin(t),72.617,1.63,.32,.13,.11,.041,2,31*i)
    m.turn(K,-74,49,[(72,1.39),(72.93,1.38)],14)
    m.turn("MI_LED",-74,49,[(72.77,1.08),(73.23,.87)],14)
    for x in (-77,-84):
        m.turn(T,x,58,[(72,2.5),(74,2.5),(74.31,2.02)],20)
        m.slab(C,x,58,74.31,.42 if x==-84 else 1.21,1.87,.23,.15,.06,2)
        m.collar(B,(x,-58,72.21),(0,0,1),3.12,2.51,.29,24)


def headphones(m):
    # Cuffia chiusa su supporto in massello, con filo a spirale.
    x,d=38,44
    m.slab(W,x,d,65.11,24,17,3.07,5,.79,5)
    m.slab(K,x,d,66.94,21,14,.77,4,.24,4)
    m.turn(B,x,d,[(67,3),(68,2.67),(69,1.25),(94,1.25),(95,2.5)],16)
    m.slab(O,x,d,96,12,5,3.28,2.21,.82,4)
    phones = len(m.vertices)
    for u in (-2.41,2.41):
        m.wire(B,[(x+14*cos(i*pi/26),d+u,84+15.93*sin(i*pi/26)) for i in range(27)],.55)
    m.wire(K,[(x+14*cos(i*pi/26),d,84+15.93*sin(i*pi/26)) for i in range(5,22)],2.41,12)
    for s in (-1,1):
        # Gusci laccati e imbottitura toroidale.
        m.tube(T,[(x+s*u,-d,80.8,r) for u,r in [(8,6.41),(9,7.41),(12,7.44),(14,6.1),(14.6,4)]],24)
        m.rail(B,(x+s*14.53,d,80.8),(x+s*15,d,80.8),4.09,24)
        m.rail(K,(x+s*14.99,d,80.8),(x+s*15.25,d,80.8),3.37,24)
        m.piping(D,[(x+s*7,d+5.42*cos(i*tau/32),80.8+5.42*sin(i*tau/32)) for i in range(32)],2.12,10)
        for q in (-1,1):
            m.wire(S,[(x+14*s,d+q*2.41,85),(x+14*s,d+q*3.1,88.36),
                      (x+11*s,d+q*7.61,85),(x+11*s,d+q*7.61,81)],.61)
            m.dial(B,x+11*s,d+q*7.41-.72,81,1.18,1.44)
    lead=[(27,46,74),(24,49,68),(23,52,65)]
    lead.extend((22-i*.34,55+1.23*cos(i*pi/5),65.07+1.14*sin(i*pi/5)) for i in range(111))
    lead.extend([(-19,55,64.07),(-24,57,64.07),(-26,61,64.07)])
    m.wire(D,lead,.29,6)
    m.rail(K,lead[-1],(-27.7,64,64.67),.83)
    m.rail(B,(-27.7,64,64.67),(-29,66.41,64.67),.34)
    # Lascia il vuoto fra i due padiglioni e sotto l'archetto sul portacuffie.
    # Il cavo avvolto segue i padiglioni senza trascinare il mobile.
    bodies = [((x, -d, 99.87), (15.8, 5, 4.46))]
    for s in (-1, 1):
        bodies.append(((x+s*10.83, -d, 80.8), (8.75, 14.6, 14.6)))
        bodies.append(((x+s*11.31, -d, 92.4), (7.51, 5.19, 11.23)))
    mark(m, phones, 'le cuffie dello stereo', 'Plastic', .394, 'hull',
         boxes=bodies, pull=(0, 0, 32))


def build(name):
    m=Joinery()
    for x in (-172,-59,59,172):
        for d in (19,58):
            m.turn(B,x,d,[(0,1.8),(3,2.2),(14,3.11)],16)
    m.slab(W,0,37,16,394,65,6,6,.86)
    m.slab(D,0,7,38,383,5,39)
    for x in (-193,-91,-35,35,91,193):
        m.slab(W,x,37,38,5.76,62,40,1.67,.51)
    for s in (-1,1):
        m.panel(T,s*142,66,38,95,4,37.66,2.63,.93)
        for j in range(31):
            m.panel(L,s*(97+j*3),68.61,38,1.44,2.13,33,.67,.29)
        m.panel(B,s*110,70.63,38,2.45,3.35,21,1.2,.61)
        # Affiancare le custodie, con spessori, altezze e bande della costa diversi.
        for j in range(21):
            sleeve = len(m.vertices)
            x=s*(37.91+j*2.39+1.23)
            z=35.48+sin(j*3.71+s)
            d=45.4+sin(2.6*j)*1.44
            m.slab((P,W,O,T,F,K,L,A)[(j+s)%8],x,d,z,2.23,35,(z-19)*2,.66,.28)
            for h in (24,28,40):
                m.panel((W,P,B)[j%3],x,d+17.52,h,1.49,.18,1 if h!=40 else 13)
            mark(m, sleeve, 'il disco nella custodia', 'Paper', .267, 'box', pull=(0, 53, 0))
    m.slab(O,0,37,60.57,399,67,6,8,1.43,6)
    m.rim(B,0,37,57.84,399.25,67.26,8.1,.68,.83,9,True)
    m.panel(K,0,44,37,63.4,39,33,1.21,.38)
    m.panel(S,0,63.93,37,62.76,2,31.24,1.35,.61)
    m.panel(D,0,65,42.91,57,1.13,14,1.24,.49)
    for s in (-1,1):
        x=s*13.9
        m.panel(A,x,65.62,43,23,.44,10,1.21,.18)
        for j in range(17):
            a=.68*(j/8.-1)
            m.panel(D,x+14*sin(a),65.95,33.16+14*cos(a),.28,.3,1.68 if j%4==0 else .76,tilt=a*57)
        m.panel(R,x-1.8*s,66.1,42.2,.41,.38,8.43,tilt=-20*s)
        m.dial(K,x*1.67,65,28,5.37,1.53)
        m.dial(S,x*1.67,66.45,28,4.79,4)
        m.panel(D,x*1.67+s,70.54,30.23,.56,.27,3,tilt=23*s)
    for j in range(8):
        m.dial(B if j==7 else K,-14+j*4,65,28,1.53,2.53)
    for s in (-1,1):
        for h in (23,53):
            m.dial(B,29.8*s,65,h,1.21,.43)
            m.screw(29.8*s,65.49,h)
    m.rim(B,0,65.48,42.91,57.04,14.42,1.66,.47,.42)
    m.panel(E,0,65.72,34.41,43,.41,.69,.32)
    player(m)
    headphones(m)
    # Radio da tavolo con scala a scorrimento e maniglia.
    radio = len(m.vertices)
    m.panel(R,123,36,79.8,55,19,32.46,7,2.87,7)
    m.rim(B,123,45.1,79.8,53,30,6,.8,.83)
    m.panel(J,116,45.46,80,35,.91,25,4,.29)
    for i in range(16):
        m.panel(O,101+i*2,46,80,.86,.87,21,.41,.22)
    m.panel(D,116,46.84,79.88,33,1.02,6.34,1.21,.33)
    m.panel(A,116,47.47,79.88,31,.49,5.22,.84)
    for i in range(31):
        m.panel(K,102.5+i*.9,47.77,80.21,.21,.23,1.24 if i%5 else 3.13)
    m.panel(R,121,47.91,79.87,.56,.29,4.42)
    m.rail(B,(144,32,94),(150.8,32,119),.38)
    m.rail(S,(150.8,32,119),(154.6,32,132),.26)
    m.turn(S,154.6,32,[(131.71,.91),(132.2,.95),(132.76,.51)],12)
    for z in (73,86):
        m.dial(B,141,45.31,z,4.39,1)
        m.dial(C,141,46.25,z,3.57,2.67)
        for i in range(19):
            a=tau*i/19
            m.dial(B,141+3.46*cos(a),46.52,z+3.46*sin(a),.21,2.15,7)
        m.dial(B,141,48.91,z,2.64,.33,24)
        m.panel(K,141,49.29,z,.44,.28,4.24,.17,.07,2,z-57)
    m.wire(O,[(105,36,95),(105,36,102),(107,36,104),(133,36,104),(135,36,102),(135,36,95)],1.26)
    m.rim(B,116,47.78,79.88,33.23,6.57,1.36,.42,.49)
    m.panel("MI_LED",116,47.96,78.36,29,.28,.46,.17)
    m.panel(K,116,47.22,90.23,25.32,1.31,4.81,1.91,.56)
    m.rim(B,116,47.92,90.23,25.51,4.96,1.91,.43,.36)
    for i in (-1,1):
        m.screw(116+i*10.91,48.16,90.23)
        m.panel(K,141,46.19,73 if i<0 else 86,9.43,.44,9.43,4.52,.11)
    mark(m, radio, 'la radio portatile', 'Plastic', 1.75, 'hull')
    for i in range(21):
        a=tau*i/21
        for sign in (-1,1):
            m.dial(K,23.21*sign+4.77*cos(a),66.46,28+4.77*sin(a),.32,3.41,6)
    return m.finish(name,82400)


if __name__ == "__main__":
    export_static(__file__, build)
