"""Avvolgimento da un pollice. Coordinate in cm attorno all'asse Y del mozzo."""

from math import cos, sin, tau

from regia import COPPER, TEAL


TAPE = "MI_Nastro"
LEADER = "MI_Guida"

HUB = 5.72
HALF = 1.27
PITCH = .0052  # 52 µm, spessore totale del supporto SM 900
TURNS = 1491
DIVISIONS = 192
WRAPS = 5
START = 32
END = 69


def point(step,layer,y,dr=0):
    """Piccola deriva laterale del bordo al variare della spira."""
    a = step*tau/DIVISIONS
    offset = .0041*sin(1.34*layer)+.0023*cos(.51*layer+a)+.0012*sin(.72*layer+3*a)
    r = HUB+PITCH*layer+dr
    return -r*cos(a),y+offset,16+r*sin(a)


def pack(m):
    # Le spire interne si distinguono sulla mappa radiale dell'ossido.
    # Ai cambi di quota del bordo si conserva la sezione fisica di entrambi
    # i fianchi. Il campionamento irregolare evita una seconda rigatura.
    levels = [0]
    for i in range(1,39):
        k = round(TURNS*i/39+12.6*sin(i*1.377))
        levels.extend((k,k+1+i%4))
    levels.extend((TURNS-5,TURNS-3,TURNS-1,TURNS))
    rings = []
    for side in (-1,1):
        for layer in levels if side<0 else reversed(levels):
            rings.append([point(j,layer,side*HALF) for j in range(DIVISIONS)])
    m.loft(TAPE,rings,closed=True)


def section(step,layer,half=HALF,offset=0,thickness=.005):
    # Raccordo sul taglio del poliestere. La faccia larga segue il verso
    # di avvolgimento dal retro del rotolo verso la testa del nastro.
    d = .00094
    return [point(step,layer,y,offset+r) for r,y in (
        (0,-half+d),(0,half-d),(d,half),(thickness-d,half),
        (thickness,half-d),(thickness,-half+d),(thickness-d,-half),(d,-half))]


def ribbon(m):
    # Le ultime cinque spire sono un unico nastro a spirale. Le sezioni
    # coincidono in angolo a ogni giro, anche alla giunta con la guida.
    first = len(m.faces)
    end = END+WRAPS*DIVISIONS
    m.loft(TAPE,[section(j,TURNS+(j-START)/DIVISIONS) for j in range(START,end+1)])
    # Due bande di testa stampate direttamente sulla guida. Nessuna
    # seconda superficie sovrapposta sul lato visibile fra le flange.
    for j in range(START,END):
        slot = TEAL if j in (46,48) else LEADER
        start = first+8*(WRAPS*DIVISIONS+j-START)
        for k in range(start,start+8):
            m.surface[k] = (slot,True)
    m.surface[-1] = (LEADER,False)


def tab(m):
    """Fermo adesivo più stretto della guida, con la presa appena sollevata."""
    rings = []
    for i in range(33):
        step = END+(i-16)*.1875
        layer = TURNS+WRAPS+(step-START)/DIVISIONS
        # La prima metà aderisce alla guida, l'altra scende di una spira
        # e segue il dorso dell'ossido. All'estremità si alza il lembo.
        drop = PITCH*max(0,min(1,(i-16)/2))
        lift = .067*max(0,(i-25)/7)**2
        corner = (.114,.032,.006,0)[min(i,32-i,3)]
        rings.append(section(step,layer,.483-corner,.0032-drop+lift,.0126))
    m.loft(COPPER,rings)


def winding(m):
    pack(m)
    ribbon(m)
    tab(m)
