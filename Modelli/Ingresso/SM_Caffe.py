"""094 · Inventario e totali prima della costruzione. Una voce alla volta, foto e brief
prima di modellare. Sempre Blender tramite MCP per modelli, varianti e controlli.
Finitura da primo piano per tutte le parti. UE e gioco solo a foyer finito e a richiesta.
Tazza col piattino e freccia verso il ristoro. Quote in centimetri, D = -Y verso la sala.
"""
import sys
from pathlib import Path
from math import cos,sin,pi,tau
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from insegna import Model, curve, export_static
from SM_Accordo import BRASS, INK, AMBER, ENAMEL, Relief, turn, sector
from SM_Partitura import nib
from rilievi_setto import surface, locator, channel

WALL=-.19/.571
IVORY='MI_Avorio'
BODY=3.48
CROWN=4.34


def face(a,key,section,dots,slot,lip):
    pins=[locator(a,f'{key}.post.{i}',x,z,1.52,WALL,.91)
          for i,(x,z) in enumerate(dots)]
    channel(a,key,section,pins,slot,.91,BODY,lip)


def arrow(a):
    # Sagoma originale, con raccordi concentrici agli angoli interni ed esterni.
    outline=[(40,-3.4),(79.6,-3.4),(67.1,-16.3),(71.9,-21.1),(92,0),
             (71.9,21.1),(67.1,16.3),(79.6,3.4),(40,3.4)]
    p=[Vector((-x,z)) for x,z in outline]
    contour=[]
    for prev,v,nxt in zip(p[-1:]+p[:-1],p,p[1:]+p[:1]):
        d,f=(prev-v).normalized(),(nxt-v).normalized()
        bisector=(d+f).normalized()
        center=v+bisector*(1.1/abs(d.cross(bisector)))
        u,w=v+d*(center-v).dot(d),v+f*(center-v).dot(f)
        contour.extend(center+1.1*(u.lerp(w,i/12)-center).normalized() for i in range(13))
    shift=-92-min(v.x for v in contour)
    section=surface([(v.x+shift,v.y) for v in contour])
    face(a,'arrow',section,[(-46,0),(-78,0),(-73,-15),(-73,15)],BRASS,.26)


def band(a,key,mat,x,z,levels,parent,closed=False):
    rings=[[(x+w*cos(i*tau/144),-d,z+h*sin(i*tau/144)) for i in range(144)]
           for d,w,h in levels]
    a.m.loft(mat,rings,closed=closed)
    return a.mark(key,parent)


def trim(a):
    # Le tre battute ellittiche sul bordo permettono di leggere il caffè
    # anche da una vista frontale, alla quota dell'occhio.
    x,z=28.45,40.31
    band(a,'lip',BRASS,x,z,[(BODY,43.32,4.46),(3.68,43.54,4.55),
        (4.11,43.45,4.39),(4.33,43.18,4.17),(4.39,42.71,3.96),
        (4.29,42.12,3.74),(4.11,41.49,3.56),(BODY,41.31,3.47)],'cup.face',True)
    base=band(a,'espresso',INK,x,z,[(BODY,40.72,3.29),(3.91,40.72,3.29),
               (4.01,40.39,3.18)],'cup.face')
    band(a,'crema',AMBER,x,z,[(4.01,39.88,3.04),(4.09,39.76,3.02),
            (4.17,38.93,2.95),(4.17,36.8,2.49),(4.01,36.57,2.45)],base,True)
    # La crema disegna un arco asimmetrico, con una fila rada di bolle
    # lungo il menisco, tutta sulla faccia dell'inserto scuro.
    froth=nib([(x-30,z+.06,.086),
        ((x-24,z+1.94,.37),(x+3.1,z+2.25,.51),(x+16.42,z+1.45,.083),64)])
    line=surface(froth)
    a.pierced(AMBER,[(4.01,line(.008)),(4.05,line(0)),(4.107,line(.051))])
    a.mark('froth',base)
    for i,(u,v,r) in enumerate(((17.8,1.26,.224),(19,1.07,.137),(20.3,1.21,.337),
                 (21.5,.85,.247),(23.73,.764,.352),(24.65,.53,.105),(25.24,.39,.166),
                 (26.45,.7,.222),(27.87,.32,.182),(28.52,.23,.102),(29.7,.1,.132))):
        a.lathe(AMBER,x+u,z+v,[(4.01,.92*r),(4.06,r),(4.118,.84*r),
                (4.121,.74*r),(4.063,.61*r),(4.01,.58*r)],24,True)
        a.mark('bubble.'+str(i),base)
    for k,(u,v,w,h,d,parent) in enumerate([
            (28.13,33.97,86,.74,.34,'cup.face'),
            (28.13,32.28,85,.33,.23,'cup.face'),
            (30,-36.79,105.22,.92,.41,'saucer.face'),
            (30,-38.7,99,.36,.25,'saucer.face'),
            (30,-44.3,77,.61,.32,'saucer.face')]):
        a.block(BRASS,u,v,BODY,BODY+d,w,h,.49*h,.386*d,9)
        a.mark('gold.'+str(k),parent)
    # La fascia dorata segue il profilo dell’ansa.
    grip=nib([(76.7,32.76,1.56),((84.73,32.81,1.31),(87.62,28,1.53),(87.62,19.37,1.55),27),
           ((87.62,6.17,1.49),(76.48,-4.75,1.63),(62.46,-6.82,1.84),39)])
    rim=surface(grip)
    a.pierced(BRASS,[(d,rim(q)) for d,q in [(BODY,.14),(3.65,0),(3.83,.07),
               (4.1,.26),(4.27,.53),(4.36,.96)]])
    a.mark('handle','cup.face')
    # Piattino con tesa ribattuta.
    band(a,'saucer.ridge',IVORY,30,-41.37,[(BODY,46.84,1.92),(3.79,45,1.86),
            (4.04,43.31,1.68),(4.18,40.31,1.22),(4.22,38.06,.83)],'saucer.face')


def enamel(a):
    # Una pancia bombata sul piano della tazza, entro il foro dell'ansa.
    bowl=[(-12.72,30.6),(68.03,30.6),
          *curve((68.03,30.6),(70.12,30.6),(70.39,29.52),(70.21,27.23),10)[1:],
          *curve((70.21,27.23),(67.66,5.1),(54.04,-18.48),(48.02,-23.28),35),
          *curve((48.02,-23.28),(46.82,-24.19),(45.49,-24.39),(42,-24.39),8),
          *curve((7.41,-24.39),(5.15,-24.39),(3.92,-24.1),(2.93,-22.79),9),
          *curve((2.93,-22.79),(-8.14,-8.07),(-13.32,9.28),(-15.27,27.54),36),
          *curve((-15.27,27.54),(-15.48,29.42),(-15.18,30.6),(-12.72,30.6),11)]
    section=surface(bowl)
    a.pierced(IVORY,[(d,section(q)) for d,q in
              ((BODY,.123),(3.62,0),(3.83,.136),(4.11,.41),(4.26,.73),(CROWN,1.04))])
    parent=a.mark('belly','cup.face')
    a.block(BRASS,25.86,-20.3,CROWN,4.72,36.88,.75,.361,.17,9)
    a.mark('foot',parent)
    # Smalti a ventaglio, ripresi dai sopraluce del foyer.
    x,z=27.3,-11.2
    for i in range(-6,7):
        angle=pi/2+i*.199
        length=32.4-abs(i)*1.38+1.3*cos(i*pi)
        def contour(offset):
            return turn(sector(6.89,length,.092,angle,.51,offset),x,z,0)
        a.pierced(BRASS,[(d,[contour(q)]) for d,q in ((CROWN,-.08),(4.49,0),(4.63,-.027),(4.73,-.125))])
        key=a.mark('fan.'+str(i),parent)
        a.pierced(ENAMEL,[(d,[contour(q)]) for d,q in
                   ((4.73,-.32),(4.84,-.32),(4.97,-.36),(5.03,-.438))])
        a.mark(key+'.enamel',key)
    a.lathe(BRASS,x,z,[(CROWN,5.53),(4.45,5.74),(4.89,5.73),(5.12,5.52),
                       (5.16,5.32),(5.08,5.01),(CROWN,4.88)],72,True)
    a.mark('sun.rim',parent)
    a.lathe(AMBER,x,z,[(CROWN,4.75),(4.93,4.75),(5.19,4.51),(5.37,3.84),
                      (5.49,2.61),(5.54,1.18),(5.55,.29)],72)
    a.mark('sun',parent)


def build(name,record=None):
    a=Relief(record)
    a.m=Model()
    # L'ansa fa parte del profilo della tazza. La superficie resta continua
    # anche dove la curva interna del manico si raccorda alla pancia.
    cup = [
        (-16, 46), (73, 46),
        *curve((73, 46), (74.7, 46), (75, 45.4), (75, 44), 4)[1:],
        (75, 44), (74.9, 37),
        *curve((78, 37), (88.5, 37), (92, 30), (92, 19)),
        *curve((92, 19), (92, 6), (81, -11), (60, -11.8)),
        *curve((60, -11.8), (57.4, -17.5), (54.4, -23.2), (50.6, -26.7), 6),
        *curve((50.6, -26.7), (49.3, -28), (48, -28), (46, -28), 4),
        *curve((5, -28), (2, -28), (1, -27.6), (-.6, -25.6), 4),
        *curve((-.6, -25.6), (-14, -8), (-18, 19), (-18, 44), 17),
        *curve((-18, 44), (-18, 45.6), (-17.5, 46), (-16, 46), 4),
    ]
    handle = [
        *curve((73.8, 28.5), (72.8, 18.7), (69.9, 7.4), (64.5, -2)),
        *curve((64.5, -2), (77.4, 1.1), (83.5, 11), (83.5, 20)),
        *curve((83.5, 20), (83.5, 27.1), (81.1, 28.5), (77, 28.5), 7),
    ]

    saucer = [
        (-26, -35),
        *curve((-26, -35), (-24.1, -40), (-16.4, -46), (-9.8, -46), 10)[1:],
        (-9.8, -46),
        *curve((69.8, -46), (76.4, -46), (84.1, -40), (86, -35), 10),
        (86, -35),
    ]
    face(a,'cup',surface(cup,[handle]),[(-10,36),(64,36),(87.57,19),
          (17,5),(47,5),(12,-21),(41,-21)],IVORY,.51)
    face(a,'saucer',surface(saucer),[(-10,-40),(16,-40),(43,-40),(71,-40)],IVORY,.43)
    arrow(a)
    trim(a)
    enamel(a)
    return a.finish(name)


if __name__=="__main__":
    export_static(__file__,build)
