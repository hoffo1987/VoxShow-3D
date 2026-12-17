"""Alzata continua di una mezza fila della platea, con terminali protetti verso le corsie."""

from math import cos, sin, pi
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


walnut, cloth, steel = "MI_Noce", "MI_Petrolio", "MI_Ottone"
rubber, lining = "MI_Metallo", "MI_Tela"
front = (90,0,0)


def rounded(x, z, width, height, radius, depth):
    ring = []
    for k,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(6):
            a = (k+j/5)*pi*.5
            u = (width*.5-radius)*sx+radius*cos(a)
            v = (height*.5-radius)*sz+radius*sin(a)
            ring.append((x+u,-depth,z+v))
    return ring


def rail(m, mat, start, end, profile):
    """Estruso lungo X con profilo nel piano YZ e smusso sui due tagli di testa."""
    d0 = sum(d for d,_ in profile)/len(profile)
    z0 = sum(z for _,z in profile)/len(profile)
    rings = [[(x,-d0-(d-d0)*scale,z0+(z-z0)*scale) for d,z in profile]
             for x,scale in ((start,.86),(start+.21,1),(end-.21,1),(end,.86))]
    m.loft(mat,rings)


def trims(m):
    # Battuta superiore ripiegata, con il dorso a filo del piano di calpestio.
    upper = [(.09,-3.04),(.082,-.21),(.16,-.061),(.31,0),(1.54,0),
             (1.84,-.077),(2.09,-.25),(2.24,-.51),(2.30,-.83),
             (2.286,-1.23),(2.215,-1.43),(2.086,-1.55),(2.091,-1.75),
             (2.22,-1.86),(2.26,-2.61),(2.19,-2.83),(2.02,-2.99)]
    # Bordo inferiore arretrato. La scanalatura accoglie il giunto elastico.
    lower = [(.18,-33.95),(.153,-30.88),(.37,-30.52),(1.52,-30.47),
             (1.79,-30.54),(2.04,-30.76),(2.17,-31.06),(2.19,-31.59),
             (2.036,-31.79),(1.99,-32.19),(2.15,-32.38),(2.24,-33.49),
             (2.18,-33.81),(1.85,-34)]
    for left,right in ((-384.72,-129.1),(-128.9,128.9),(129.1,384.72)):
        rail(m,steel,left,right,upper)
        m.rod(lining,(left+.41,-2.105,-1.655),(right-.41,-2.105,-1.655),.081,8)
        rail(m,rubber,left,right,lower)
        m.rod(lining,(left+.46,-2.02,-31.99),(right-.46,-2.02,-31.99),.132,8)
    # Angolare terminale rivolto verso la moquette, interno al filo della corsia.
    for s in (-1,1):
        m.box(steel,(385.92*s,-1.097,-17),(2.16,2.14,33.94),.66,.35,5)
        m.box(rubber,(384.26*s,-1.22,-16.76),(1.02,1.71,26.8),.37,.19,4)
        for z in (-5.85,-28.05):
            screw(m,385.92*s,z,2.14,.445)


def screw(m,x,z,d,r):
    m.rod(lining,(x,.18-d,z),(x,-.027-d,z),r,16)
    m.tube(steel,[(x,-d-h,z,t*r) for h,t in
                  [(-.094,.84),(.051,.84),(.10,.71),(.124,.57)]],16)
    m.rod(rubber,(x,-d-.087,z),(x,-d-.145,z),r*.35,6)


def end_panel(m,x):
    # L'apertura attraversa il pannello. Un bisello raccorda il bordo interno
    # e i quattro angoli esposti al passaggio sono arrotondati.
    outer = [(61.98,26.28,.94,.46),(62.33,26.71,1.03,.82),(62.28,26.63,.98,1.54),
             (62.15,26.49,.94,1.78),(61.89,26.23,.86,1.96),(61.34,25.79,.74,2.015)]
    inner = [(49.82,13.09,2.56,2.015),(49.42,12.69,2.34,1.93),
             (49.05,12.32,2.16,1.73),(48.77,12.04,2.03,1.33),(48.84,12.15,2.08,.46)]
    start = len(m.surface)
    m.loft(walnut,[rounded(x,-16.76,*p) for p in outer+inner],closed=True)
    for k in (5,10):
        for j in range(24):
            m.surface[start+24*k+j] = (walnut,False)


def inset(m,x):
    # Feltro compatto inserito nella battuta e trattenuto dal labbro metallico.
    # Il pannello assorbente ha una finestra reale con fondale arretrato.
    # Fra le cinque stecche imbottite rimane la luce del canale di sfogo.
    z = -16.76
    rim = [(49.3, 12.56, 2.22, .72), (49.3, 12.56, 2.22, 1.26),
           (48.72, 12.03, 2, 1.62), (42.54, 7.64, 1.66, 1.62),
           (42.09, 7.19, 1.41, 1.53), (41.81, 6.91, 1.26, 1.29),
           (41.81, 6.91, 1.26, .72)]
    m.loft(cloth, [rounded(x, z, *p) for p in rim], closed=True)
    m.box(lining, (x, -.913, z), (44.2, 8.53, .59), 1.91, steps=4, rotation=front)
    for i in range(-2, 3):
        h = z+i*1.35
        section = [(1.135, h-.24), (1.135, h+.41), (1.33, h+.47),
                   (1.56, h+.46), (1.71, h+.31), (1.745, h+.08),
                   (1.65, h-.11), (1.37, h-.24)]
        rail(m, cloth, x-20.98, x+20.98, section)
    profile = [(48.96,12.29,2.03,1.15),(48.83,12.13,2.01,1.62),
               (48.52,11.91,1.94,1.785),(48.16,11.53,1.86,1.84),
               (47.63,10.98,1.68,1.836),(47.42,10.74,1.58,1.76),
               (47.31,10.64,1.55,1.42)]
    m.loft(steel,[rounded(x,-16.76,*p) for p in profile],closed=True)
    for s in (-1,1):
        screw(m,x+s*27.84,-16.76,1.99,.64)
        z = -16.76+s*4.74
        m.rod(rubber,(x-21.94,-1.573,z),(x+21.94,-1.573,z),.086,7)
        for j in range(-10,11):
            a = x+j*2.08
            m.rod(cloth,(a-.71,-1.616,z),(a+.71,-1.616,z),.078,5)


def carcass():
    m = Model()
    # Fondo opaco continuo dietro ai giunti da tre millimetri.
    m.box(lining,(0,-.35,-17),(773.16,33.81,.7),.76,.18,4,front)
    trims(m)
    boards = []
    cuts = [-321,-194,-67,66,201,321]
    for left,right in zip(cuts,cuts[1:]):
        x = .5*(left+right)
        boards.append((len(m.vertices),x,(right-left-.32)*.005,False))
        m.box(walnut,(x,-1.25,-16.76),(right-left-.32,26.71,1.53),1.01,.44,5,front)
        # Giunti coperti da sottili piastre di ritegno nelle battute. Il
        # labbro d'acciaio termina prima del bordo smussato delle tavole.
        for edge in (left+3.45, right-3.45):
            screw(m, edge, -16.76, 2.006, .56)
        rail(m, steel, left+1.01, right-1.01,
             [(1.947,-6.02), (1.947,-5.36), (2.12,-5.36),
              (2.235,-5.49), (2.235,-5.86), (2.14,-6.02)])
        rail(m, rubber, left+1.01, right-1.01,
             [(1.942,-28.19), (1.942,-27.57), (2.13,-27.62),
              (2.201,-27.76), (2.201,-28.06), (2.122,-28.19)])
    for x in (-352.37,352.37):
        boards.append((len(m.vertices),x,.31165,True))
        end_panel(m,x)
        inset(m,x)
    m.collision((0,-1.15,-17),(774,2.3,34))
    return m,boards


def build(name):
    m,boards = carcass()
    obj = m.finish(name,12400)
    # Un foglio di impiallacciatura per pannello. La fibra rimane orizzontale,
    # le tavole dello stesso tronco iniziano a quote diverse.
    data = obj.data
    uv = data.uv_layers.active.data
    for polygon in data.polygons:
        if data.materials[polygon.material_index].name != walnut:
            continue
        index = max(k for k,board in enumerate(boards) if board[0] <= polygon.vertices[0])
        _,center,half,end = boards[index]
        for j in polygon.loop_indices:
            p = data.vertices[data.loops[j].vertex_index].co
            u,v = p.x-center*.01,p.z+.1676
            # Sviluppo continuo degli smussi. Il risvolto del vano arretra
            # nel senso opposto a quello dei bordi esterni della tavola.
            depth = p.y+.02015
            if end and abs(u)<.26 and abs(v)<.075:
                u *= 1-depth/.246
                v *= 1-depth/.062
            else:
                u *= 1+depth/half
                v *= 1+depth/.13355
            uv[j].uv = (u*.69+index*.417, v*1.04+index*.293)
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
