"""Condensatore a doppia membrana, sospensione e filtro della sala di doppiaggio."""

import sys
from math import cos, sin, tau, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model
from braccio import pivot, WRIST
from antipop import pop_filter
from microfonia import finish_audio, export_audio

CAST, STEEL, BRASS = "MI_Ghisa", "MI_Cromo", "MI_Tornito"
RUBBER, TEAL, RED, INK = "MI_Gomma", "MI_SmaltoPetrolio", "MI_LaccaRame", "MI_Tampografia"
UP = (0, 0, 1)
BARS = (.29, .63, 1.01, .54, 1.19, .74, .31)


def radial(r, a, z, t=0):
    return -30+r*cos(a)-t*sin(a), r*sin(a)+t*cos(a), z


def shell(m, slot, profile, n=64, x=-30, y=0):
    m.tube(slot, [(x, y, z, r) for z, r in profile], n)


def rolled(m, slot, z, inner, outer, height, bevel, n=72):
    h = height/2
    b = bevel
    profile = ((outer-b,-h), (outer-.22*b,b*.3-h), (outer,b-h),
               (outer,h-b), (outer-.22*b,h-.3*b), (outer-b,h), (inner,h), (inner,-h))
    m.loft(slot, [[radial(r, tau*i/n, z+dz) for i in range(n)]
                  for r, dz in profile], closed=True)


def diaphragm(m):
    # Le due membrane sono serrate da corone indipendenti. La luce radente
    # deve rivelare la foratura sotto la doratura e la saldatura del contatto.
    h = 87.62
    shell(m, CAST, [(83.89,2.52),(84.01,2.58),(84.07,2.42),(84.09,2.19)])
    shell(m, STEEL, [(84.08,1.19),(84.16,1.19),(84.24,1.10),(84.29,.81)])
    shell(m, RUBBER, [(84.25,.84),(84.41,.84),(84.48,.57),(85.31,.57),(85.48,.81),(85.72,.81)], 36)
    for i in range(4):
        rolled(m, CAST, 84.59+.157*i, .53, .654, .103, .034, 32)
    m.box(CAST, (-30,0,85.57), (1.93,1.16,.5), .33,.15,4)
    m.rod(CAST, (-30,-.46,h), (-30,.46,h), 2.094, 80)
    m.collar(STEEL, (-30,0,h), (0,1,0), 2.129,1.97,.127,80)
    for side in (-1, 1):
        def p(y, x=0, z=0):
            return -30+x, side*y, h+z

        def ring(slot, y, out_r, in_r, height):
            m.collar(slot, p(y), (0,1,0), out_r,in_r,height,72)

        ring(INK,.421,2.118,1.5,.242)
        ring(BRASS,.537,2.102,1.59,.131)
        ring(STEEL,.599,2.071,2.022,.034)
        ring(CAST,.54,1.62,1.469,.075)
        m.rod(BRASS, p(.441), p(.532), 1.523, 80)
        ring("MI_Ottone",.534,1.425,.17,.014)
        # L'impronta circolare della piastra forata resta sotto il film.
        for j, (r, count) in enumerate(((.412,9),(.712,15),(1.016,21),(1.31,27))):
            for i in range(count):
                a = tau*(i+j*.5)/count
                x, z = r*cos(a), r*sin(a)
                m.collar(BRASS, p(.541,x,z), (0,1,0), .104,.088,.009,10)
        for i in range(12):
            a = (i+.5)*tau/12
            x, z = 1.827*cos(a), 1.827*sin(a)
            m.rod(CAST,p(.597,x,z),p(.622,x,z),.161,16)
            m.tube(STEEL, [(*p(d,x,z),r) for d,r in ((.615,.134),(.673,.134),(.702,.105))],14)
            dx, dz = .101*cos(5.3*a), .101*sin(5.3*a)
            m.rod(CAST,p(.702,x-dx,z-dz),p(.702,x+dx,z+dz),.019,6)
        m.rod(CAST,p(.516),p(.591),.237,24)
        m.rod(BRASS,p(.567),p(.647),.19,24)
        m.rod(STEEL,p(.633),p(.736),.123,16)
        m.rod(CAST,p(.735,-.069,-.066),p(.735,.069,.066),.024,6)
        # Ciascun terminale rientra in un passacavo separato.
        m.tube(RED if side < 0 else INK, [(*p(y,x*side,z),.046) for y,x,z in (
            (.645,.04,-.08),(.81,.106,-.25),(.924,.17,-.53),(.995,.21,-.91),
            (1.042,.21,-1.34),(1.054,.155,-1.87),(1.03,.026,-2.27),
            (.941,-.197,-2.61),(.729,-.529,-2.89),(.53,-.94,-3.04),
            (.394,-1.221,-3.15),(.37,-1.28,-3.32),(.37,-1.28,-3.48))], 9)
        m.rod(RUBBER,p(.37,-1.28*side,-3.545),p(.37,-1.28*side,-3.371),.154,16)
        m.rod(STEEL,p(.37,-1.28*side,-3.431),p(.37,-1.28*side,-3.345),.104,14)


def grille(m):
    # Due famiglie di fili, passo angolare dimezzato ad ogni incrocio.
    # Il sollevamento cambia segno ad ogni nodo anche sul risvolto in alto.
    count = 64
    for sign in (-1, 1):
        for i in range(count):
            path = []
            for j in range(153):
                t = j/2
                a = (i+sign*t*.5)*tau/count
                bend = max(0,t-56)*.067
                lift = sign*.029*cos(pi*t)
                r = .785+(1.974+lift)*cos(bend)
                z = 83.72+.138*min(t,56)+(1.974+lift)*sin(bend)
                path.append((*radial(r,a,z), .023))
            m.tube("MI_Alluminio",path,5)
    # Seconda schermatura, più fine e scura, disposta a novanta gradi.
    for i in range(133):
        a = i*tau/133
        m.rod(CAST,radial(2.614,a,83.8),radial(2.614,a,91.46),.014,5)
    for i in range(62):
        z = 83.901+i*.122
        m.loft(CAST, [[radial(2.639+.014*cos(b),tau*j/76,z+.014*sin(b))
                       for j in range(76)] for b in (0,pi/2,pi,3*pi/2)], closed=True)
    shell(m, CAST, [(93.245,1.39),(93.361,1.39),(93.458,1.102),(93.504,.44)])
    rolled(m, STEEL,93.356,.912,1.397,.156,.041)
    # Due guance riportano l'archetto fino alla fascia fra calotta e fusto.
    for sign in (-1,1):
        def rail(slot, inset, width, thick):
            rings = []
            for j in range(-1,23):
                a = max(j,0)*pi/44
                h = 83.79 if j<0 else 91.448
                profile = ((0,-.87),(thick*.28,-1),(thick*.72,-1),(thick,-.84),
                           (thick,.84),(thick*.72,1),(thick*.28,1),(0,.87))
                rings.append([(-30+sign*(.785+(1.974+inset+d)*cos(a)),
                                sign*y*width/2,h+(1.974+inset+d)*sin(a)) for d,y in profile])
            m.loft(slot,rings)
        rail(CAST,-.109,.604,.273)
        rail(STEEL,.135,.362,.068)
    m.box(CAST,(-30,0,93.46),(1.72,.59,.254),.093,.072,4)
    m.box(STEEL,(-30,0,93.576),(1.651,.363,.096),.046,.028,4)
    rolled(m, CAST,91.41,2.549,2.882,.249,.061)
    rolled(m, STEEL,91.41,2.865,2.915,.133,.035)
    rolled(m, CAST,83.776,2.40,2.894,.359,.061)
    rolled(m, BRASS,83.714,2.868,2.917,.115,.029)

def selector(m, side):
    # Le legende seguono il cilindro, i due cursori hanno tre nervature.
    def p(x, z, r=2.414):
        return -30+r*sin(x/2.4), side*r*cos(x/2.4), z

    def trace(*points):
        m.tube(INK, [(*p(x, z+74.35),.022) for x,z in points],6)

    for slot, y, w, h, depth, b in ((BRASS,2.284,1.96,.97,.275,.429),
                                    (CAST,2.415,1.852,.848,.164,.388),
                                    (RUBBER,2.477,1.535,.604,.095,.284)):
        m.box(slot,(-30,side*y,74.35),(w,h,depth),b,.041,6,(90,0,0))
    x = -30+.406*side
    m.box(STEEL,(x,side*2.554,74.35),(.641,.558,.27),.18,.087,4,(90,0,0))
    for j in (-1,0,1):
        m.rod(CAST,(x+.131*j,side*2.684,74.203),(x+.131*j,side*2.684,74.497),.028,7)
    if side==1:
        trace((-2.,0),(-1.16,0))
        trace((1.13,-.199),(1.43,.133),(1.98,.133))
    else:
        def zero(x):
            trace(*[(x+.129*sin(j*pi/8),.213*cos(j*pi/8)) for j in range(17)])
        zero(-1.42)
        trace((1.076,0),(1.342,0))
        trace((1.45,.107),(1.57,.207),(1.57,-.2))
        zero(1.908)


def barrel(m):
    shell(m, CAST, [(72.69,1.29),(72.81,1.324),(72.94,1.68),(73.11,1.985),(73.3,1.986)])
    shell(m, TEAL, [(73.,1.915),(73.042,2.054),(73.21,2.28),(73.358,2.371),
                   (73.515,2.408),(80.9,2.408),(81.976,2.507),(83.31,2.739),(83.59,2.754),(83.66,2.71)],88)
    rolled(m, BRASS,73.375,2.284,2.402,.102,.026)
    rolled(m, CAST,83.418,2.66,2.822,.411,.052)
    rolled(m, STEEL,83.463,2.791,2.844,.131,.031)
    for side in (-1,1):
        selector(m,side)
        for i in range(-2,3):
            a = side*pi/2+i*.182
            m.rod(CAST,radial(2.694,a,82.988),radial(2.767,a,82.988),.072,10)
    # Lo stemma dello studio è incassato su un fondello con doppio filetto.
    h = 79.29
    for slot,y,r,depth in ((BRASS,2.216,1.075,.245),(CAST,2.423,1.005,.071),
                            (TEAL,2.468,.91,.059)):
        m.rod(slot,(-30,-y,h),(-30,-y-depth,h),r,56)
    m.collar(BRASS,(-30,-2.523,h),(0,1,0),.873,.844,.027,48)
    for i, size in enumerate(BARS):
        m.box(BRASS,(-30+(i-3)*.199,-2.536,h),(.107,.854*size,.047),.048,.013,3,(90,0,0))
    m.rod(RED,(-30,2.338,79.8),(-30,2.461,79.8),.158,24)
    m.collar(BRASS,(-30,2.427,79.8),(0,1,0),.206,.148,.098,24)
    # Simbolo cardioide sul lato della voce.
    m.tube(INK,[(-30+.3*(1-cos(a))*sin(a),-2.407,77.624-.3*(1-cos(a))*cos(a),.024)
                for a in [(j+.24)*tau/28 for j in range(29)]],6)


def suspension(m):
    # Il manicotto del polso tocca solo l'anello esterno.
    shell(m, CAST, [(72.,.776),(74.61,.776),(74.91,.714),(75.,.672),
                    (76.421,.672),(76.972,.799),(78.711,.799),(79.157,.573)],36,x=-24.78)
    for z,r,h,slot in ((74.731,.801,.237,BRASS),(76.974,.821,.203,STEEL),
                       (77.152,.845,.154,BRASS)):
        m.collar(slot,(-24.78,0,z),UP,r,r-.173,h,36)
    for i in range(20):
        a = i*tau/20
        x,y = -24.78+.667*cos(a),.667*sin(a)
        m.rod(RUBBER,(x,y,75.16),(x,y,76.32),.041,6)
    rolled(m, CAST,78.882,5.044,5.464,.669,.094,104)
    rolled(m, BRASS,78.766,5.422,5.509,.071,.019,104)
    rolled(m, TEAL,78.96,5.443,5.485,.236,.029,104)
    for sign in (-1,1):
        z = 78.9+sign*3.145
        rolled(m, RUBBER,z,2.384,2.607,.679,.099)
        rolled(m, CAST,z,2.544,2.728,.512,.073)
        rolled(m, BRASS,z-.106*sign,2.691,2.761,.099,.026)
        for i in range(8):
            # Il cordino gira nelle gole sopra e sotto il telaio.
            a = (i+.5)*tau/8
            f = 78.887+sign*.748
            x,y,_ = radial(5.245,a,f)
            m.rod(STEEL,(x,y,78.882),(x,y,f+sign*.276),.175,16)
            m.collar(CAST,(x,y,f-sign*.243),UP,.341,.151,.152,20)
            m.collar(BRASS,(x,y,f+sign*.208),UP,.351,.159,.116,20)
            m.rod(CAST,(x,y,f+sign*.217),(x,y,f+sign*.301),.172,6)
            # Sulla ghiera interna i capi di due tiranti entrano nello stesso fermaglio.
            angle = a-pi/8
            m.rod(CAST,radial(2.61,angle,z),radial(2.934,angle,z),.369,14)
            m.rod(BRASS,radial(2.924,angle,z),radial(2.992,angle,z),.261,16)
            m.rod(CAST,radial(2.96,angle,z),radial(3.008,angle,z),.126,6)
            path = [radial(2.809,angle,z,.19)]
            for j in range(-5,6):
                b = a+j*.2015
                path.append((x+.292*cos(b),y+.292*sin(b),f))
            path.append(radial(2.809,a+pi/8,z,-.19))
            m.tube("MI_Tela",[(*point,.111) for point in path],10)

def connector(m):
    # La guaina da 6,4 mm s'innesta nel passacavo flessibile. Il filetto
    # rosso identifica la linea voce anche guardandola da sotto il braccio.
    shell(m, RUBBER, [(69.551,.398),(69.61,.457),(69.773,.47),(70.533,.719),
                      (70.704,.768),(70.987,.768),(71.201,.721)],36)
    for i in range(5):
        h = 69.687+i*.176
        r = .515+.055*i
        rolled(m, CAST, h,r-.141,r,.104,.026,32)
    rolled(m, RED,70.741,.69,.79,.134,.037,40)
    shell(m, STEEL, [(70.951,.749),(71.012,.845),(71.127,.918),(71.409,.918),
                     (71.817,.851),(71.967,.864),(72.172,.947),
                     (72.408,.947),(72.46,.901),(72.86,.901)],52)
    rolled(m, RUBBER,72.512,.862,1.023,.133,.039,44)
    rolled(m, CAST,72.747,.931,1.365,.298,.05,54)
    for i in range(44):
        a = i*tau/44
        m.rod(RUBBER, radial(1.362,a,72.675), radial(1.362,a+.036,72.826), .031, 5)
    for h in (71.172,71.283,72.28):
        rolled(m, CAST, h,.872,.951 if h>72 else .924,.042,.016,36)
    m.box(RUBBER,(-30,-.887,72.118),(.78,1.241,.244),.338,.065,5,(90,0,0))
    m.box(STEEL,(-30,-1.023,72.101),(.607,1.128,.168),.261,.062,5,(90,0,0))
    for j in range(4):
        m.rod(CAST,(-30.193,-1.107,71.817+j*.133),(-29.807,-1.107,71.817+j*.133),.025,7)


def build(name, sections=None):
    m = Model()
    pivot(m, WRIST)
    for part in (connector, barrel, diaphragm, grille, suspension, pop_filter):
        start = len(m.vertices)
        part(m)
        if sections is not None:
            sections[part.__name__] = range(start, len(m.vertices))
    for v in m.vertices:
        v.x += .9
        v.y += 2.5
    # Testata in quattro volumi. Lascia libero lo spazio fra il connettore
    # e il fulcro di regolazione e mantiene la presa sulla capsula.
    m.collision((-29.1,2.5,88.8), (6.1,6.1,10.6))
    m.collision((-29.1,2.5,79.8), (11.4,11.4,7.6))
    m.collision((-29.1,2.5,73.1), (4.9,4.9,5.8))
    m.collision((-29.1,-7.5,86), (13.7,1.3,13.7))
    return finish_audio(m, name, 490000)


if __name__ == "__main__":
    export_audio(__file__, build)
