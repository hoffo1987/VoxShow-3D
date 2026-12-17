"""Seminato dell'ingresso. Un nastro come sulla passatoia in regia, a filo della pietra."""
import sys
from math import cos, sin, pi, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m=Model()
    # Tre getti contigui di graniglia, separati dalle lame del posatore.
    # Il nucleo è la soletta unica del livello. Qui ci sono solo i millimetri di finitura.
    m.box("MI_Petrolio",(0,0,.03),(642,278,.12),44,steps=22)
    def edge(slot,delta,width,level):
        turns = []
        for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(25):
                a=(i+j/24)*pi/2
                turns.append([(277*sx+r*cos(a),95*sy+r*sin(a),h)
                              for r,h in ((44+delta,-.04),(44+delta,level),
                                          (44+delta+width,level),(44+delta+width,-.04))])
        m.loft(slot,turns,False,closed=True)
    edge("MI_Ottone",-.18,1.3,.16)
    edge("MI_Argilla",1.12,8,.09)
    edge("MI_Ottone",9.12,.96,.16)
    edge("MI_Ottone",-7,.58,.135)
    # Larghezze misurate sulla perpendicolare alla curva, anche nei raccordi.
    paths = []
    for i in range(161):
        t=i/160.
        x=(t-.5)*474.
        y=63.*sin((t-.5)*2*pi)
        dy=63.*2*pi*cos((t-.5)*2*pi)/474.
        ux,uy=-dy/(1+dy*dy)**.5, 1/(1+dy*dy)**.5
        paths.append((x,y,ux,uy))
    for lo,hi,mat,level in ((-32,-30,"MI_Avorio",.17),(-25,-24,"MI_Ottone",.21),
                           (-20,-11,"MI_Ocra",.17),(-11,-9.6,"MI_Ottone",.21),
                           (-9.6,13,"MI_Argilla",.17),(13,14.4,"MI_Ottone",.21),
                           (19,22,"MI_Avorio",.17),(27,28,"MI_Ottone",.21)):
        rings=[[(x+dx*d,y+dy*d,z) for d,z in ((lo,.05),(hi,.05),(hi,level),(lo,level))]
               for x,y,dx,dy in paths]
        m.loft(mat,rings,False)
    for s in (-1,1):
        for i,r in enumerate((16.,9.2,5.1,3.2,1.82)):
            x,y=s*(215-8*i),s*(63+15*i)
            m.rod("MI_Ocra" if i==0 else "MI_Avorio",(x,y,.04),(x,y,.16),r,48)
        m.collar("MI_Ottone",(s*215,s*63,.124),(0,0,1),18.6,17.4,.15,64)
    # Oltre la soglia la curva di lana si biforca e si ferma prima dei
    # due imbocchi. L'origine è a X -784, il centro dell'imbotte a +366.
    for sign in (-1,1):
        sweep = []
        for i in range(81):
            t = i/80.
            x = 368+354*t
            y = sign*(132+305*t*t*(3-2*t))
            dy = sign*305*6*t*(1-t)/354
            norm = (1+dy*dy)**.5
            sweep.append((x,y,-dy/norm,1/norm))
        for slot,low,high,z in (("MI_Tela",-11,11,.105),("MI_InOnda",-4.5,4.5,.15),
                                ("MI_Ottone",-9.5,-8.4,.18),("MI_Ottone",8.4,9.5,.18)):
            m.loft(slot,[[(x+dx*d,y+dy*d,l) for d,l in ((low,-.02),(high,-.02),(high,z),(low,z))]
                         for x,y,dx,dy in sweep],False)
        for i,r in enumerate((5.5,3.8,2.1)):
            x = 735+13*i
            m.rod("MI_Ottone",(x,sign*437,-.01),(x,sign*437,.17),r,24)
    return m.finish(name,24000)


if __name__ == "__main__":
    export_static(__file__, build)
