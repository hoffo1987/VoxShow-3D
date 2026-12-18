"""Telaio acustico a U. Il centro dell'apertura resta libero a pavimento."""

import sys
from math import cos, sin, tau

from mathutils import Vector
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import BOTTOM_GAP, PANEL_DEPTH, door_dimensions, export_model
from cerniera_porta import BRASS, DARK, EDGE, INLAY, IRON, LINER, RUBBER, STEEL, Door, hinge, screw


def jambs(m,w,h,d,jamb,head):
    # Quote del profilo dal filo della muratura. Il dormiente è più
    # sottile dei due stipiti, con taglio comune agli angoli interni.
    def arch(slot,section,ratio=head/jamb):
        m.loft(slot,[
            [(-w/2+x,y,0) for x,y in section],
            [(-w/2+x,y,h-x*ratio) for x,y in section],
            [( w/2-x,y,h-x*ratio) for x,y in section],
            [( w/2-x,y,0) for x,y in section],
        ],False)

    # La piega centrale arretra la sede delle piastre sui due montanti.
    a,d2 = jamb,d/2
    lip = [(0,-d2+.189),(.074,-d2+.041),(.185,-d2),(.85,-d2),
           (.921,-d2+.046),(.977,-d2+.208),(1.139,-d2+.208),
           (1.202,-d2+.046),(1.281,-d2),(a-.156,-d2),(a-.048,-d2+.063),
           (a,-d2+.176),(a,-d2+.769),(a-.063,-d2+.861),
           (a-.268,-d2+1.123),(a-.268,-d2+1.312),(a-.362,-d2+1.414),
           (a-.362,-d2+1.972),(a-.274,-d2+2.058),
           (a-.274,-3.572),(a-.447,-3.401),(a-.447,-3.253),(a-.296,-3.081),
           (a-.296,-2.87),(a-.411,-2.71)]
    arch(IRON,lip+[(x,-y) for x,y in reversed(lip)])
    for s in (-1,1):
        def trim(slot,points):
            arch(slot,[(x,s*(d2-t)) for x,t in points[::-s]])
        trim(INLAY,[(.972,.215),(.951,.045),(.987,-.021),(1.126,-.021),(1.156,.042),(1.144,.215)])
        trim(LINER,[(a-.381,1.399),(a-.302,1.459),(a-.257,1.574),(a-.241,1.788),
                    (a-.268,1.919),(a-.331,1.974),(a-.381,1.974)])
        trim(BRASS,[(a-.453,d2-3.441),(a-.328,d2-3.40),(a-.307,d2-3.32),
                    (a-.328,d2-3.243),(a-.453,d2-3.221)])
    # Profilo di battuta asimmetrico verso il corridoio. Il labbro
    # in elastomero sporge solo davanti allo spigolo dell'anta chiusa.
    arch(DARK,[(a-.37,-3.05),(a+.362,-3.05),(a+.501,-2.928),(a+.512,-2.738),
               (a+.462,-2.652),(a+.359,-2.611),(a-.37,-2.611)],.272)
    arch(BRASS,[(a+.156,-3.083),(a+.344,-3.083),(a+.411,-3.011),(a+.211,-3.)],.272)
    arch(RUBBER,[(a-.442,-2.663),(a+.423,-2.663),(a+.479,-2.565),(a+.491,-2.373),
                 (a+.551,-2.224),(a+.70,-2.123),(a+.774,-2.091),(a+.764,-2.023),
                 (a+.576,-2.041),(a+.417,-2.117),(a+.325,-2.231),(a+.211,-2.131),
                 (a+.151,-2.093),(a+.027,-2.134),(a+.056,-2.348),(a-.442,-2.437)],.272)


def strike(m,x):
    """Piastra di incontro. Gli assi corrispondono alla serratura a filo."""
    def pad(slot,t,z,b,h,width,r,roll):
        m.box(slot,(x+t,0,z),(h,b,width),r,roll,5,EDGE)
    pad(RUBBER,.634,101.19,3.719,20.911,.313,.428,.059)
    pad(BRASS,.376,101.19,3.567,20.761,.279,.388,.059)
    # Dividiamo in due il fronte della piastra. Ogni metà corre lungo il
    # bordo delle due aperture, poi le pareti interne scendono nella lamiera.
    outer = list(reversed(m.faces.pop(-2)))
    m.surface.pop(-2)
    holes = []
    for z,b,h in ((96.28,1.811,3.852),(103.5,2.001,4.234)):
        previous = None
        for t,offset,slot in ((.2365,.171,BRASS),(.198,.13,IRON),(.19,.084,STEEL),
                              (.227,.023,STEEL),(.414,0,IRON),(.459,-.046,DARK)):
            edge = []
            for k,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                for j in range(6):
                    a = (k+j/5)*tau/4
                    r = .167+offset
                    edge.append(len(m.vertices))
                    m.vertices.append(Vector((x+t,v*(b/2-.167)+r*sin(a),
                                               z-u*(h/2-.167)-r*cos(a))))
            if previous is None:
                holes.append(edge)
            else:
                for i in range(24):
                    j = (i+1)%24
                    m.face((previous[j],previous[i],edge[i],edge[j]),slot)
            previous = edge
        m.face(reversed(edge),DARK)
    for k in (0,1):
        def half(ring):
            return [ring[i%24] for i in range(12*k,12*(k+1)+1)]
        m.face(half(outer)[::-1]+half(holes[k])+half(holes[1-k]),BRASS)
    # La linguetta risale nel verso di apertura.
    m.box(BRASS,(x+.487,2.346,103.5),(5.539,1.622,.248),.316,.064,5,(0,90,-18))
    for z in (92.34,99.449,110.03):
        screw(m,(x+.141,0,z),(-1,0,0),.391,z*.348,STEEL)


def build(name):
    width,height,depth,panel_width,panel_height = door_dimensions()
    w,h,d = width*100,height*100,depth*100
    jamb = (width-panel_width)*50-.35
    head = (height-panel_height-BOTTOM_GAP)*100-.2
    m = Door()
    jambs(m,w,h,d,jamb,head)
    for k in (.12,.52,.88):
        hinge(m,(-50*panel_width,50*PANEL_DEPTH),h*k,False)
    strike(m,50*panel_width)
    # Tre volumi distinti. Giochi originali di 3,5 mm di lato e 2 mm in alto.
    for side in (-1,1):
        m.collision((side*(w-jamb)/2,0,(h-head)/2),(jamb,d,h-head))
    m.collision((0,0,h-head/2),(w,d,head))
    return m.complete(name,51000)


def assemble(name,fabric_folder):
    from finiture_porta import finish
    finish(fabric_folder)
    return build(name)


if __name__=="__main__":
    export_model(__file__,assemble,with_textures=True)
