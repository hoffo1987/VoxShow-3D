"""Marchio classico in rilievo, ricavato da src/renderer/assets/logo-classico.svg di VoxShow 2D.

Le coordinate del disegno restano quelle del viewBox. L'origine è sulla parete,
al centro della cornice. I bordi metallici trattengono le facce in resina.
"""
import sys
from pathlib import Path
from math import asin, cos, sin, tau

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from insegna import Model, curve, export_static, plate


def xy(point):
    return ((point[0]-500)*.23, (347-point[1])*.23)


def line(path, half=7.25):
    """I bordi del tratto si incontrano lungo la bisettrice anche nella W."""
    v = [Vector(p) for p in path]
    t = [(b-a).normalized() for a, b in zip(v, v[1:])]
    n = [Vector((-d.y, d.x)) for d in t]
    w = [(a+b)*half/(1.+a.dot(b)) for a, b in zip(n[:1]+n, n+n[-1:])]
    return [p+d for p,d in zip(v,w)] + [p-d for p,d in reversed(list(zip(v,w)))]


def ellipse(x, y, rx, ry=None, steps=96):
    return [(x+rx*cos(i*tau/steps), y+(ry or rx)*sin(i*tau/steps)) for i in range(steps)]


def bezel():
    # Le tacche del mirino sono scavate nell'orlo esterno della spia.
    a = asin(10/110)
    for k in range(4):
        turn = k*tau/4
        for i in range(25):
            t = turn+a+(tau/4-2*a)*i/24
            yield 501+110*cos(t), 300+110*sin(t)
        rot = turn+tau/4
        for i in range(17):
            t = tau*i/32
            u, v = 102-10*sin(t), -10*cos(t)
            yield 501+u*cos(rot)-v*sin(rot), 300+u*sin(rot)+v*cos(rot)


def lettering(m, corners=True):
    """Lo stesso disegno vettoriale per il fondale e i caratteri del sopraluce."""
    def sign(points, slot="MI_Ocra", holes=(), lip=.23):
        start = len(m.faces)
        plate(m, list(map(xy, points)), [list(map(xy, h)) for h in holes], bevel=lip, slot=slot)
        # Bordo in ottone spazzolato, faccia a filo.
        for i in range(start,len(m.faces)):
            f = m.faces[i]
            if len(f)==4 and max(m.vertices[n].y for n in f)>-3.1:
                m.surface[i] = ("MI_Ottone", True)

    sign([(159,192.5),(217.5,192.5),(272.5,338),(327.5,192.5),(385,192.5),
          (297.5,410),(245,410)], "MI_Avorio", lip=.52)
    sign([(618.5,192.5),(682.5,192.5),(727.5,256.5),(770,192.5),(833.5,192.5),
          (760,299),(837.5,410),(774,410),(727.5,341.5),(681,410),(618.5,410),
          (695,299)], "MI_Avorio", lip=.52)
    sign(bezel(), "MI_InOnda", [ellipse(501,300,69)], .34)
    # Gemma convessa sopra una ghiera satinata.
    cx, cz = xy((501,300))
    m.tube("MI_InOnda", [(cx,-y,cz,r) for y,r in
           ((.15,5.6),(1.,6.66),(3.1,6.66),(3.8,6.3),(4.36,5.1),(4.8,3.),(4.9,1.))],64)
    m.collar("MI_Ottone",(cx,-1.45,cz),(0,-1,0),7.2,6.48,2.4,64)
    for i in range(4):
        a = i*tau/4
        m.box("MI_InOnda",(cx+28.75*cos(a),-1.6,cz+28.75*sin(a)),(3.54,1.,2.85),
              .44,.10,5,(90,-90*i,0))
    s = [(303,463),(296,455),(286,452),(277,452),(263,452),(256,460),(256,470),
         (256,495),(306,484),(306,507),(306,519),(296,526),(281,526),(268,526),(258,520),(253,512)]
    sign(line([p for i in range(0,15,3) for p in curve(*s[i:i+4])] + [s[-1]]))
    sign([(377.75,452),(392.25,452),(392.25,481.75),(425.75,481.75),(425.75,452),
          (440.25,452),(440.25,526),(425.75,526),(425.75,496.25),(392.25,496.25),
          (392.25,526),(377.75,526)])
    sign(ellipse(548,489,38.75,38.25),holes=[ellipse(548,489,24.25,23.75)])
    sign(line([(649,452),(673,526),(698,466),(723,526),(747,452)]))
    if corners:
        for x,dx in ((118.5,1),(881.5,-1)):
            for y,dy in ((136,1),(557.5,-1)):
                sign(line([(x+59.5*dx,y),(x,y),(x,y+59*dy)],1.9),"MI_Ceramica",lip=.12)
    for p in ((207,224),(272,380),(331,240),(675,383),(728,300),(779,227),(501,210),
              (501,390),(410,300),(592,300),(260,470),(387,490),(548,458),(673,522)):
        x,z = xy(p)
        m.rod("MI_Metallo",(x,0,z),(x,-.85,z),.94,12)


def build(name):
    m = Model()
    lettering(m)
    return m.finish(name,22000)


if __name__ == "__main__":
    export_static(__file__, build)
