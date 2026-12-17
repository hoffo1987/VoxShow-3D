"""Dal rovere alla graniglia. I tagli delle due superfici seguono lo stesso regolo."""
import random
import sys
from pathlib import Path
from math import cos, sin, pi, tau

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Ali"))
from banco_ala import Joinery
from comune import export_static

W, O, B, K, S = 'MI_Noce','MI_Legno','MI_Ottone','MI_Metallo','MI_Alluminio'
T, L, C, R = 'MI_Petrolio','MI_Smalto','MI_Ceramica','MI_Argilla'
P, D, A, E = 'MI_Avorio','MI_Schermo','MI_Miele','MI_Opale'
F, H, J = 'MI_Parete','MI_Tela','MI_Risvolto'

from parquet_ali import inset, floor_uv


def rug(m):
    # Profili decentrati. La bordura in lana segue anche i rientri dietro le sedute.
    def outline(r, z):
        pts = []
        for i in range(160):
            a = tau*i/160
            q = 1 + .057*sin(3*a+.83) - .041*cos(4*a)
            x = 20 + 48*(1-r) + r*309*q*cos(a)
            y = -268 + 24*(1-r) + r*195*q*sin(a)
            pts.append((x,y,z))
        return pts
    wool, wheat = J, "MI_Ocra"
    rows = [(1.,wool),(.988,P),(.982,L),(.95,wool),(.896,wheat),(.883,wool),(.845,L),
            (.795,H),(.615,P),(.602,F),(.537,wool),(.38,A),(.34,L)]
    for i, (radius, slot) in enumerate(rows):
        if i+1 == len(rows):
            m.loft(slot,[outline(radius,h) for h in (.508,1.15)])
            break
        inner = rows[i+1][0]
        m.loft(slot,[outline(radius,.508),outline(radius,1.07),outline(radius-.0006,1.15),
                     outline(inner+.0006,1.15),outline(inner,1.07),outline(inner,.508)],closed=True)
    # Al giro esterno ogni punto del sopraggitto scavalca il bordo della lana.
    outer,inner=outline(.999,1.018),outline(.989,1.167)
    for j in range(160):
        for k in range(3):
            def mix(pts,t):
                return tuple((1-t)*a+t*b for a,b in zip(pts[j],pts[(j+1)%160]))
            u,v=mix(outer,k/3),mix(inner,(k+.54)/3)
            m.rod(P if (3*j+k)%8==0 else L,u,v,.236,5)
    for r in (.985,.89,.608):
        edge=outline(r,1.136)
        m.tube(P,[(*p,.083) for p in edge+[edge[0]]],6)


def build(name):
    m = Joinery()
    rng = random.Random(1837)
    mapping = []
    tiles = []
    m.box(D,(0,0,.112),(899.94,999.94,.221))
    # Ogni doga ha una sola vena dal primo all'ultimo vertice, anche sui biselli.
    def panel(slot,points,edge=.095):
        start = len(m.faces)
        m.loft(slot,[[(x,y,h) for x,y in inset(points,off)]
                     for h,off in ((.21,.016),(.44,.016),(.51,edge))],False)
        if slot == C:
            tiles.append((start,len(m.faces)))
        if slot == O:
            lo,hi = min(y for x,y in points),max(y for x,y in points)
            assert hi-lo < 173
            offset = rng.uniform(.03,.969-(hi-lo)/187.5)
            mapping.append((start,len(m.faces),1,0,lo,points[0][0],18,
                            rng.randrange(16),offset,rng.randrange(2)))
    def cut(x):
        return 95 - 61*cos((x-25)/166) + 22*sin((x+122)/110)
    for i in range(50):
        a,b = -450+18*i,-432+18*i
        c,d = cut(a),cut(b)
        start = -500.
        while min(c,d)-start > 162:
            end = min(start+rng.uniform(105,149),min(c,d)-52)
            panel(O,[(a,start),(b,start),(b,end),(a,end)])
            start = end
        panel(O,[(a,start),(b,start),(b,d),(a,c)])
        for k,r,s in [(B,0,1.61),(T,1.61,12.81),(B,12.81,13.43),(T,13.43,15),(B,15,16),(R,16,24),(B,24,25)]:
            panel(k,[(a,c+r),(b,d+r),(b,d+s),(a,c+s)],.022)
        if i%2==0:
            # Bottoni di ottone con foro incassato e borchia in pietra chiara.
            x=a+9
            y=(c+d)*.5+7.13
            m.collar(B,(x,y,.518),(0,0,1),2.06,1.48,.06,24)
            m.rod('MI_Alluminio',(x,y,.505),(x,y,.552),1.3,24)
    # Graniglia in lastre. Lo sfalsamento separa i giunti del bar da quelli del parquet.
    for i in range(10):
        a,b = -450+90*i,-360+90*i
        points=[(x,cut(x)+25) for x in range(a,b+1,18)]
        # I vertici seguono lo stesso taglio del filetto d'ottone.
        panel(C,points+[(b,227),(a,227)],.118)
        for start,end in ((227,318),(318,409),(409,500)):
            panel(C,[(a,start),(b,start),(b,end),(a,end)],.118)
    rug(m)
    obj=m.finish(name,64000)
    floor_uv(obj,mapping)
    # Ogni lastra ha il suo taglio, continuo anche sul bisello.
    uv=obj.data.uv_layers.active
    for start,end in tiles:
        angle=rng.randrange(4)*pi/2
        a,b=rng.random(),rng.random()
        for j in range(start,end):
            for i in obj.data.polygons[j].loop_indices:
                p=obj.data.vertices[obj.data.loops[i].vertex_index].co
                uv.data[i].uv=(a+p.x*cos(angle)-p.y*sin(angle),b+p.x*sin(angle)+p.y*cos(angle))
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
