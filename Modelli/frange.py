"""Ordito del tappeto. Misure in cm, dal margine tessuto alla punta delle nappe."""

from math import cos, sin, tau, tanh
from random import Random


COTTON = "MI_Ordito"
LINEN = "MI_OrditoScuro"
HONEY = "MI_OrditoMiele"
COUNT = 161
HEM = 155.


def _tassel(m, side, index, rng):
    # Il pettine regola le partenze. Alle estremità la torsione rientra verso il telo.
    center = (index-(COUNT-1)/2)*(238/COUNT)
    margin = (COUNT-1)/2-abs(index-(COUNT-1)/2)
    drift = (.21*sin(.31*index+side)+.17*cos(.119*index)+rng.uniform(-.135,.135))
    drift -= .42*tanh(center)*max(0.,1-margin/2.5)
    sweep = rng.uniform(-.14,.14)
    reach = 4.57+.18*sin(index*.37+side)+.115*cos(index*.91)+rng.uniform(-.13,.13)
    root = 1.11+rng.uniform(-.084,.092)
    hand = rng.choice((-1,1))
    phase = rng.uniform(0,tau)
    shade = HONEY if index%16 in (3,12) else LINEN if index%13 == 4 else COTTON

    def spin(slot, points, sides):
        m.tube(slot, [(side*(HEM+x),center+y,z,r) for x,y,z,r in points],sides)

    # Nodo semplice aperto. Il filo avvolge due volte il centro e passa sopra
    # e sotto nei tre incroci. La prima e l'ultima ansa proseguono nei capi liberi.
    knot = []
    for j in range(31):
        a = .409+(tau-.818)*j/30
        tight = 1+.386*cos(3*a)
        u = -.48*tight*sin(2*a)
        v = .409*tight*cos(2*a)-.119
        z = .28+.133*sin(3*a)
        knot.append((root+u,hand*v+.043*sin(phase),z,.134+.012*cos(6*a)))
    spin(shade,knot,6)

    # Tre mazzetti emergono da sotto la cimosa. Il filo più scuro si intravede
    # tra i due esterni, le punte affondano nella prima curva del nodo.
    x,y,z,_ = knot[0]
    for strand in (-1,0,1):
        tone = LINEN if strand == 0 and index%3 == 0 else shade
        spin(tone, [(-.4,.455*strand,.223,.142),
                    (.062,.371*strand+.014*sin(phase),.243+.035*strand,.142),
                    (x*.68,.191*strand+.066*hand,.246+.045*strand,.126),
                    (x+.11,y+.063*strand,z-.057,.102)],5)

    # I capi della nappa escono a coppie. Una mezza torsione, poi la gravità
    # li apre e li appoggia sul pavimento. Le lunghezze non seguono una riga di taglio.
    x,y,z,_ = knot[-1]
    # Un giro di filo raccoglie i quattro capi e copre la chiusura del nodo.
    coil = []
    for k in range(13):
        a = tau*k/12
        coil.append((x+.036+.158*k/12,y*.70+.211*cos(a),.234+.156*sin(a),.075))
    spin(shade,coil,5)
    for j in range(4):
        pair = 1 if j >= 2 else -1
        strand = 1 if j%2 else -1
        tone = LINEN if shade == COTTON and j == index%5 else shade
        end = reach+rng.uniform(-.31,.16)
        spread = (j-1.5)*.266+rng.uniform(-.061,.066)
        lift = rng.uniform(.0,.046)
        phi = rng.uniform(0,tau)
        fibers = [(x-.102,y*.68+.061*pair,.209+.049*strand,.094)]
        for t,r in ((.058,.11),(.19,.132),(.404,.122),(.638,.114),(.861,.105),(1.,.064)):
            angle = phase+5.23*t
            twist = (1-t)**2
            bend = .128*pair+.107*strand*cos(angle)
            v = y*.68*twist+drift*t+(sweep+.062*sin(phi+t*7))*sin(t*3.14)
            v += bend*twist+spread*(1-twist)+.056*sin(phi+t*9)*t
            h = r+.011+lift*t*t+.115*twist*(1+strand*sin(angle))
            fibers.append((x+(end-x)*t,v,h,r))
        spin(tone,fibers,6)

        # Sfioccatura del filo ritorto. Le due punte hanno tagli diversi.
        a,b,c,_ = fibers[-2]
        _,v,h,r = fibers[-1]
        for sign in (-1,1):
            delta = rng.uniform(.103,.264)
            s = rng.uniform(.055,.182)*sign
            spin(tone,[(a,b+.055*sign,c+.009,.05),
                       (end-.026,v+s*.48,h+.027,.045),
                       (end+delta,v+s,.038+lift,.014)],3)
        if j in (0,3):
            a,b,c,_ = fibers[-3]
            d,e,g,_ = fibers[-2]
            spin(COTTON if shade!=HONEY else LINEN,
                 [(a,b+.066*strand,c+.04,.031),
                  (d,e+.136*strand,g+.093,.025),
                  (end-.058,v+.236*strand,h+.089,.018),
                  (end+.198,v+.263*strand,.054,.009)],3)


def fringe(m):
    """I bordi condividono il passo dell'ordito, ma il verso e il pettine sono indipendenti."""
    for side in (-1,1):
        first = len(m.vertices)
        rng = Random(4600+side)
        for i in range(COUNT):
            _tassel(m,side,i,rng)
        # Cinque centimetri alla fibra più lunga. Le radici rimangono nel tessuto.
        vertices = m.vertices[first:]
        scale = 5/(max(abs(v.x) for v in vertices)-HEM)
        for v in vertices:
            if abs(v.x)>HEM:
                v.x = side*(HEM+scale*(abs(v.x)-HEM))
