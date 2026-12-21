"""093 · Inventario e totali prima della costruzione. Una voce alla volta, foto e brief
prima di modellare. Sempre Blender tramite MCP per modelli, varianti e controlli.
Finitura da primo piano per tutte le parti. UE e gioco solo a foyer finito e a richiesta.
Marchio classico in rilievo, ricavato da src/renderer/assets/logo-classico.svg di VoxShow 2D.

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


def lettering(m, corners=True, *, relief=None):
    """Lo stesso disegno vettoriale per il fondale e i caratteri del sopraluce."""
    def sign(points, slot="MI_Ocra", holes=(), lip=.23):
        if relief is not None:
            relief([xy(p) for p in points],slot,[[xy(p) for p in h] for h in holes])
            return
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
    if relief is None:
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
    if relief is not None:
        return
    if corners:
        for x,dx in ((118.5,1),(881.5,-1)):
            for y,dy in ((136,1),(557.5,-1)):
                sign(line([(x+59.5*dx,y),(x,y),(x,y+59*dy)],1.9),"MI_Ceramica",lip=.12)
    for p in ((207,224),(272,380),(331,240),(675,383),(728,300),(779,227),(501,210),
              (501,390),(410,300),(592,300),(260,470),(387,490),(548,458),(673,522)):
        x,z = xy(p)
        m.rod("MI_Metallo",(x,0,z),(x,-.85,z),.94,12)


WALL=-.2/1.03
RED="MI_InOnda"


def lantern(a,locator,brass,ink):
    cx,cz=xy((501,300))
    pins=[locator(a,'lamp.post.'+str(i),cx+4.68*cos(i*tau/3),cz+4.68*sin(i*tau/3),
                  .93,WALL,.83) for i in range(3)]
    def disc(mat,profile,key,*links,closed=False):
        a.lathe(mat,cx,cz,profile,128,closed)
        return a.mark('lamp.'+key,*links)
    base=disc(ink,[(.83,6.99),(.91,7.13),(1.2,7.13),(1.28,7.06)],'back',*pins)
    trim=disc(brass,[(1.28,7.27),(1.37,7.42),(1.48,7.46),(1.56,7.41),
              (1.63,7.27),(1.63,6.87),(1.69,6.85),(1.79,6.85)],'collar',base)
    # La dentatura verticale è ricavata nella superficie della ghiera.
    n=112*4
    rings=[]
    for d,r,h in ((1.79,6.85,0),(1.87,7.03,0),(1.94,7.03,.12),
                  (2.59,7.03,.12),(2.66,7.03,0),(2.75,6.85,0)):
        ring=[]
        for i in range(n):
            radius=r+(h if i%4 in (1,2) else 0)
            ring.append((cx+radius*cos(i*tau/n),-d,cz+radius*sin(i*tau/n)))
        rings.append(ring)
    a.m.loft(brass,rings,False)
    knob=a.mark('lamp.flutes',trim)
    seat=disc(ink,[(2.75,6.84),(2.81,6.86),(2.96,6.86),(3.01,6.79)],'gasket',knob)
    disc(brass,[(3.01,6.95),(3.09,7.06),(3.19,7.07),(3.36,6.99),
         (3.53,6.85),(3.61,6.68),(3.61,6.55),(3.54,6.42),(3.01,6.42)],
         'bezel',seat,closed=True)
    disc(RED,[(3.01,6.32),(3.43,6.32),(3.62,6.26),(3.83,6.06),(4.07,5.61),
          (4.39,4.91),(4.61,3.98),(4.76,3.1),(4.86,2.18),(4.89,1.1),(4.9,.26)],
          'lens',seat)


def build(name,record=None):
    from SM_Accordo import BRASS, INK, Relief, rounded, turn
    from rilievi_setto import channel, locator, surface
    a=Relief(record)
    a.m=Model()
    # I punti del disegno restano in coordinate SVG, come sul sopraluce.
    plan=iter([
        ('V',[(200,217),(273,384),(344,217),(228,291),(318,291)]),
        ('X',[(662,219),(728,300),(789,219),(659,384),(794,384)]),
        ('REC',[(501+89.5*cos((k+.5)*tau/8),300+89.5*sin((k+.5)*tau/8)) for k in range(8)]),
        ('S',[(293,455.8),(258,478),(302,496.5),(277,525.7)]),
        ('H',[(385,462),(433,462),(385,516),(433,516)]),
        ('O',[(548,458),(548,520),(516.5,489),(579.5,489)]),
        ('W',[(654.5,469),(673,515),(698,475),(723,515),(741.5,469)])])
    def make(points,slot,holes):
        key,dots=next(plan)
        lower=slot=='MI_Ocra'
        base=.86 if lower else 1.01
        pegs=[locator(a,key+'.post.'+str(i),*xy(p),.69 if lower else 1.25,WALL,base)
              for i,p in enumerate(dots)]
        channel(a,key,surface(points,holes),pegs,slot,base,
                2.71 if lower else (3.54 if key=='REC' else 3.35),.178 if lower else .376)
    lettering(a.m,relief=make)
    lantern(a,locator,BRASS,INK)
    for k,(u,v,length) in enumerate(((501.25,174.5,15),(501.25,425.5,15),(376,300.25,16),(626,300.25,16))):
        x,z=xy((u,v))
        key='tick.'+str(k)
        path=turn(rounded(length*.23,4.5*.23,.506,10),x,z,tau/4 if k<2 else 0)
        pins=[locator(a,key+'.post.'+str(j),x+(j if k>1 else 0),z+(j if k<2 else 0),
                      .315,WALL,.83) for j in (-1,1)]
        channel(a,key,surface(path),pins,RED,.83,2.36,.096)
    for x,s in [(118.5,1),(881.5,-1)]:
        for y,t in [(136,1),(557.5,-1)]:
            key=f'corner.{s}.{t}'
            v=y+59*t if t==1 else 499
            pts=line([(x+59.5*s,y),(x,y),(x,v)],1.5)
            pins=[locator(a,key+'.post.'+str(j),*xy(p),.218,WALL,.81)
                  for j,p in enumerate(((x+s*53,y),(x,y),(x,y+t*53)))]
            channel(a,key,surface(list(map(xy,pts))),pins,"MI_Ceramica",.81,2.24,.063)
    return a.finish(name)


if __name__=="__main__":
    export_static(__file__,build)
