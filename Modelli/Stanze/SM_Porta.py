"""Porta dello studio. Perno sinistro a pavimento, corridoio verso −Y."""

import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import BOTTOM_GAP, PANEL_DEPTH, door_dimensions, export_model
from cerniera_porta import (BRASS, DARK, EDGE, INLAY, IRON, OAK, RUBBER, VENEER,
                            WALNUT, Door, hinge, screw)
from maniglia_porta import handle, lock
from regia import FRONT


def slab(m,w,h,depth,gap):
    # Due facce in rovere, bordi pieni e una fresatura a V sottile lungo
    # il perimetro. Il profilo continua anche sul retro dell'anta.
    profile = [(6.51,.059),(6.26,0),(3.38,0),(3.08,.14),(2.9,.14),
               (2.62,0),(.91,0),(.30,0),(.12,.09),(0,.34)]
    rings = []
    for side, values in ((1, profile), (-1, reversed(profile))):
        for inset, d in values:
            y = -d if side == 1 else -depth+d
            a = inset
            if side==1 and inset<=.91:
                # Il perno resta sull’angolo originale. Uno smusso libera il barilotto da 11 mm.
                a,y = { .91:(.91,0),.30:(.665,-.218),.12:(.199,-.677),0:(0,-.911)}[inset]
            rings.append([(a,y,gap+inset),(w-inset,-d if side==1 else y,gap+inset),
                          (w-inset,-d if side==1 else y,gap+h-inset),(a,y,gap+h-inset)])
    m.loft(OAK, rings, False)
    # Il taglio destro ha una piccola mortasa per la piastra. Arretriamo
    # il legno sotto il metallo per lasciare la serratura a filo.
    right = (len(profile)-1)*4+1
    outer = m.faces[right]
    del m.faces[right]
    del m.surface[right]
    # L'ordine segue l'estrusione: basso interno, alto interno, alto esterno,
    # basso esterno. Le quattro pareti circondano l'incavo senza tappi.
    for x in (w, w-.32):
        start = len(m.vertices)
        m.vertices.extend(Vector((x, y, z)) for y, z in
                          [(-.51, 90.84), (-.51, 111.54),
                           (.51-depth, 111.54), (.51-depth, 90.84)])
        inner = list(range(start, start+4))
        for i in range(4):
            j = (i+1) % 4
            m.face((outer[i], outer[j], inner[j], inner[i]), OAK)
        outer = inner
    m.face(outer, OAK)

    # Scasso inferiore passante fra le due cartelle di chiusura.
    outer = m.faces.pop(right-1)
    m.surface.pop(right-1)
    for z in (gap,gap+.247):
        start = len(m.vertices)
        m.vertices.extend(Vector((x,-depth/2+y,z)) for x,y in
                          ((.219,1.036),(w-.219,1.036),(w-.219,-1.036),(.219,-1.036)))
        inner = list(range(start,start+4))
        for i in range(4):
            j = (i+1)%4
            m.face((outer[i],outer[j],inner[j],inner[i]),OAK)
        outer = inner
    m.face(outer,IRON)

def border(m,slot,w,h,gap,plane,s,a,b,t):
    """Quattro cornici a filo, con taglio a 45° e una doppia molatura."""
    section = [(a,.002),(a+.039,t-.009),(a+.063,t),(b-.063,t),
               (b-.032,t-.009),(b,.002),(b-.01,-.014),(a+.01,-.014)]
    rings = []
    for i,d in section[::-s]:
        y = plane+s*d
        rings.append([(i,y,gap+i),(w-i,y,gap+i),(w-i,y,gap+h-i),(i,y,gap+h-i)])
    m.loft(slot,rings,False,closed=True)


def panels(m,w,h,gap,plane,s):
    step = (w-13.28)/4
    for i in range(4):
        # I piallacci speculari lasciano una fuga da due decimi di mm.
        start = len(m.vertices)
        x = w/2+(i-1.5)*step
        m.box(VENEER,(x,plane-s*.009,gap+h/2),(step-.021,h-13.294,.134),
              .156,.046,4,FRONT)
        direction = 1 if i%2==0 else -1
        m.sheets.append((range(start,len(m.vertices)),x-direction*step/2,direction,
                         (.037,.041,.336,.332)[i],(.008,.012,.029,.019)[i]+.012*(s>0)))
    border(m,WALNUT,w,h,gap,plane,s,3.396,4.783,.046)
    border(m,BRASS,w,h,gap,plane,s,4.797,5.013,.079)
    border(m,WALNUT,w,h,gap,plane,s,5.027,6.303,.046)
    border(m,IRON,w,h,gap,plane,s,6.311,6.628,.019)


def emblems(m,w,h,gap,plane,s):
    """Il marchio a tre barre e la piccola forma d'onda in ottone."""
    x = w/2
    z = h*.803
    if s<0:
        m.rod(WALNUT,(x,plane-.021,z),(x,plane-.091,z),7.686,96)
        for mat,r,inner,d in ((BRASS,7.752,7.444,.103),(INLAY,6.976,6.864,.099),
                             (DARK,6.816,6.614,.11)):
            m.collar(mat,(x,plane-.077,z),(0,1,0),r,inner,d,96)
        for j in (-1,0,1):
            # L'asse della barra centrale resta quello del vecchio intarsio.
            for mat,r,extra,width in ((DARK,.794,.062,1.671),(BRASS,.632,.121,1.367)):
                m.box(mat,(x+3.3*j,plane-extra,z),(width,5.52+1.861*(j==0),.086),
                      r,.027,9,FRONT)
    # A quota 18,5 la fodera della cabina copre tutte le barre, anche la più alta.
    for i in range(-4,5):
        a = (6.6,2.2,4.6,2.8,1.4)[abs(i)]
        for mat,dx,d in ((WALNUT,.19,.076),(INLAY,0,.112)):
            m.box(mat,(x+i*1.52,plane+s*d,gap+18),(.68+dx,a+dx,.062),
                  .32,.021,6,FRONT)


def sill(m,w,d,gap):
    # Soglia automatica in posizione di riposo. Il labbro in gomma
    # rientra nel canale, anche ad anta aperta, senza solcare il suolo.
    for s in (-1,1):
        for slot,y,z,b,h,t,r,roll in (
                (IRON,.029,1.416,w-2.28,1.824,.165,.271,.061),
                (BRASS,.097,1.419,w-2.714,1.572,.105,.214,.032),
                (DARK,.135,1.396,w-5.283,.211,.051,.092,.019)):
            m.box(slot,(w/2,-d/2+s*(d/2+y),gap+z),(b,h,t),r,roll,3,FRONT)
        for x in (2.076,w-2.076):
            screw(m,(x,-d/2+s*(d/2+.214),gap+1.415),(0,s,0),.269,x)
        m.box(IRON,(w/2,-d/2+s*.878,gap+.136),(w-.498,.326,.261),.092,.049)
        m.box(RUBBER,(w/2,-d/2+s*.515,gap+.136),(w-.793,.331,.272),.133,.046)
    for mat,t,b,h,r in ((DARK,.026,2.518,2.678,.302),(BRASS,.013,2.274,2.455,.277)):
        m.box(mat,(w-t,-d/2,gap+1.678),(h,b,.087),r,.034,3,EDGE)
    screw(m,(w+.115,-d/2,gap+1.677),(1,0,0),.342,.917,IRON)


def build(name):
    _,frame_h,_,width,height = door_dimensions()
    if width<.65 or height<1.46:
        raise ValueError("Anta troppo piccola per la serratura")
    w,h,d,gap = width*100,height*100,PANEL_DEPTH*100,BOTTOM_GAP*100
    m = Door()
    slab(m,w,h,d,gap)
    for side in (-1,1):
        plane = -d if side<0 else 0
        panels(m,w,h,gap,plane,side)
        emblems(m,w,h,gap,plane,side)
        handle(m,w-8.5,plane,side)
    lock(m,w,d)
    sill(m,w,d,gap)
    for k in (.12,.52,.88):
        hinge(m,(0,0),100*frame_h*k,True)
    m.collision((w/2,-d/2,gap+h/2),(w,d,h))
    return m.complete(name,108000)


def assemble(name,fabric_folder):
    from finiture_porta import finish
    finish(fabric_folder,leaf=True)
    return build(name)


if __name__=="__main__":
    export_model(__file__,assemble,with_textures=True)
