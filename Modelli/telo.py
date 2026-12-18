"""Telo, fune intrecciata, linguette, contrappeso e impugnatura."""

from math import cos, sin, tau

from proiezione import BAND, BLACK, FILM, THREAD, front, knob, screw
from regia import DARK, GOLD, RUBBER, STEEL, TEAL


def fabric(m):
    # La sola faccia ricevente occupa esattamente il quadro previsto da VoxDubStation.
    m.box(FILM,(0,-3.546,70),(240,135,.048),rotation=(90,0,0))
    m.box(BLACK,(0,-3.493,70.59),(240.109,137.929,.061),rotation=(90,0,0))
    for z,h in ((138.731,2.462),(2.131,.738)):
        m.box(BAND,(0,-3.547,z),(240.042,h,.051),rotation=(90,0,0))


def cord_x(z):
    return 123.384+1.412*((z-70)/69)**2


def edge_x(z):
    return 121.911+1.07*((z-70)/69)**2


def borders(m):
    for side in (-1,1):
        # Radice delle alette ritagliata nel bordo a parabola.
        rings = []
        for j in range(83):
            z = 1.89+138.28*j/82
            a,b = sorted((120.007*side,side*edge_x(z)))
            rings.append([(a,-3.573,z),(b,-3.573,z),(b,-3.461,z),(a,-3.461,z)])
        m.loft(BAND,rings,False)
        m.rod(BLACK,(side*120.131,-3.562,1.951),(side*120.131,-3.562,140),.027,8)
        m.tube(BLACK,[(side*(edge_x(z)-.087),-3.553,z,.042)
                      for z in [2+138*j/72 for j in range(73)]],10)
        for k in range(8):
            z = 9.635+17.248*k
            x = side*cord_x(z)
            cx = side*edge_x(z)
            # Piegatura a U. Il cordino scorre all'interno del passante.
            rings = []
            for t,h in ((-.06,2.78),(.025,2.435),(.099,1.872),(.185,1.291),(.295,.932),
                        (.462,.687),(.654,.594),(.809,.567),(.971,.567)):
                u = cx+(x-cx)*t
                rings.append([(u,-3.585,z-h),(u,-3.439,z-h),
                              (u,-3.439,z+h),(u,-3.585,z+h)])
            if side<0:
                rings.reverse()
            m.loft(BAND,rings,False)
            m.collar(BLACK,(x,-3.513,z),(0,0,1),.166,.115,1.135,24)
            for s in (-1,1):
                m.collar(THREAD,(x,-3.513,z+s*.517),(0,0,1),.17,.108,.073,20)
            # Quattro punti di fermatura in rilievo e una pezza posteriore.
            for j in range(4):
                u = cx+side*.378
                m.rod(THREAD,(u,-3.585,z-.645+.37*j),(u,-3.585,z-.395+.37*j),.027,8)
            front(m,BLACK,cx+.49*side,-3.434,z,.846,1.175,.041,.14,.012)
        points = [1.874+137.21*j/120 for j in range(121)]
        m.tube(RUBBER,[(side*cord_x(z),-3.513,z,.086) for z in points],12)
        # Due trefoli seguono la curvatura della fune in tensione.
        for phase in (0,.5):
            spiral=[]
            for j in range(1441):
                z = 1.874+137.21*j/1440
                t = tau*(phase+j/10)
                spiral.append((side*cord_x(z)+.082*cos(t),-3.513+.082*sin(t),z,.024))
            m.tube(THREAD,spiral,5)
        for z,d in ((1.912,1),(138.791,-1)):
            x=side*cord_x(z)
            m.tube(DARK,[(x,-3.513,z+d*h,r) for h,r in
                   ((0,.45),(.74,.422),(.877,.349),(1.6,.245),(1.724,.164))],24)
            for h,r in ((.632,.429),(1.359,.302)):
                m.collar(GOLD,(x,-3.513,z+d*h),(0,0,1),r,.155,.087,24)
            m.tube(GOLD,[(x,-3.513,z+d*h,.466) for h in (.185,.476)],6,smooth=False)


def weight(m):
    # Profilo a goccia in alluminio, gola del tessuto e pattini di arresto.
    path=[(-124.68,-3.456,1.113,1.025),(124.68,-3.456,1.113,1.025)]
    m.tube(DARK,path,64)
    m.box(RUBBER,(0,-3.531,2.099),(247.987,.732,.336),.291,.075,6)
    m.box(TEAL,(0,-4.439,1.167),(245.961,.191,.97),.079,.051,4)
    for z in (.661,1.636):
        m.rod(GOLD,(-123,-4.448,z),(123,-4.448,z),.061,16)
    m.box(RUBBER,(0,-2.576,1.192),(248.3,.341,1.141),.169,.101,5)
    for s in (-1,1):
        for x,r,w,slot in ((119.012,1.053,.23,GOLD),(119.838,1.072,.819,DARK),
                           (120.371,1.077,.158,GOLD),(122.283,1.074,3.546,TEAL),
                           (124.269,1.081,.452,GOLD),(124.928,1.087,.879,RUBBER)):
            m.collar(slot,(s*x,-3.456,1.113),(1,0,0),r,.949,w,44)
        x=s*124.817
        m.box(DARK,(x,-3.489,1.64),(1.418,1.57,1.342),.404,.209,6)
        m.collar(TEAL,(x,-3.511,2.328),(0,0,1),.592,.312,.202,32)
        m.tube(DARK,[(s*x,-3.456,1.113,r) for x,r in
               ((125.292,1.083),(125.575,1.083),(125.703,1.018),(125.842,.872))],44)
        knob(m,s,125.819,-3.456,1.113,.85,36)
        a = 122.224*s
        front(m,GOLD,a,-4.493,1.144,2.598,1.608,.21,.275,.093)
        front(m,DARK,a,-4.605,1.144,2.442,1.449,.061,.215,.024)
        m.sign('index',a,-4.649,1.144,1.848,1.363)
        for j in range(14):
            z=.891+.075*(j%3==0)
            u=s*(114.129+.312*j)
            m.rod(STEEL,(u,-4.542,z),(u,-4.542,1.397),.022,8)


def handle(m):
    # La maniglia rimane basculata verso chi legge. Il centro a V raccoglie la cima.
    m.box(DARK,(0,-3.979,.504),(12.611,2.247,.769),.713,.196,7)
    front(m,GOLD,0,-4.57,1.154,12.453,1.73,.42,.613,.132)
    front(m,TEAL,0,-4.791,1.154,12.185,1.487,.116,.531,.045)
    m.sign('arrow',0,-4.859,1.143,3.181,1.208)
    for s in (-1,1):
        screw(m,(s*2.489,-4.818,1.117),(0,-1,0),.259,GOLD)
        for j in range(6):
            x=s*(3.28+j*.294)
            m.rod(DARK,(x,-4.86,.844),(x,-4.86,1.452),.052,12)
        for x,r,w,slot in ((5.436,.357,1.28,DARK),(4.746,.349,.184,GOLD),
                           (6.092,.378,.166,GOLD),(5.409,.242,1.79,STEEL)):
            m.collar(slot,(s*x,-4.955,.419),(1,0,0),r,.184,w,32)
        m.rod(GOLD,(s*4.391,-4.955,.419),(s*6.395,-4.955,.419),.192,28)
    half=[(4.642,-4.955,.419),(6.258,-4.955,.419),(6.49,-5.012,.394),
          (6.684,-5.152,.331),(6.799,-5.364,.217),(6.82,-5.596,.117),
          (6.82,-7.171,-.321),(6.763,-7.479,-.403),(6.612,-7.693,-.464),
          (6.352,-7.83,-.501),(6.09,-7.854,-.515),(2.756,-7.854,-.515),
          (2.332,-7.924,-.539),(1.977,-8.094,-.593),(.617,-9.07,-.879),
          (.316,-9.214,-.91)]
    wire=half+[(0,-9.256,-.923)]+[(-x,y,z) for x,y,z in reversed(half)]
    m.tube(STEEL,[(*p,.197) for p in wire],28)
    for s in (-1,1):
        m.tube(DARK,[(s*x,-7.854,-.515,r) for x,r in
               ((2.873,.204),(2.97,.264),(3.067,.282),(5.873,.282),(5.931,.259),(5.98,.208))],28)
        for j in range(17):
            m.collar(GOLD if j in (0,16) else RUBBER,
                     (s*(3.124+j*.166),-7.854,-.515),(1,0,0),.301,.25,.079,20)
