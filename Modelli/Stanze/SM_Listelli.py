"""Modulo da 92 cm. Sedici doghe in rovere, prime e ultime due in noce scuro."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from serramenti import (Joinery, finish_maps, OAK, NUT, CUT, FELT, LINER, BRASS, STEEL, DARK,
                        RUBBER, FRONT, CORD, GOLD, TEAL, STITCH, FACE, BORDER, STRIPE, TAPE)


def stave(m,i):
    x=(i-7.5)*5.75
    edge=min(i,15-i)
    depth=(.62,.8,.91,1.)[min(3,edge)]-.027*(i%3)
    front=1.34+3.57*depth
    # Fresata laterale, labbro smussato e raccordo della faccia a vista.
    half=[(-1.74,1.42),(-1.81,1.47),(-1.85,1.59),(-1.85,2.77),(-1.794,2.89),
          (-1.63,2.97),(-1.59,3.04),(-1.59,3.16),(-1.65,3.23),(-1.81,3.31),
          (-1.86,3.39),(-1.86,4.41),(-1.835,4.56),(-1.74,4.717),(-1.622,4.84),
          (-1.524,4.892),(-1.42,4.91)]
    profile=half+[(-a,b) for a,b in reversed(half)]
    start=len(m.faces)
    slot=OAK if edge>1 else NUT
    rings=[]
    for z,shrink in ((.09,.135),(.141,.059),(.238,.0),(269.762,0),(269.859,.059),(269.91,.135)):
        rings.append([(x+a*(1-shrink/1.86),-1.34-(b-1.34)*depth+shrink*(b-2.7)/2.21,z)
                      for a,b in profile])
    m.loft(slot,rings,False)
    for k in range(start,len(m.faces)-2):
        section=(k-start)%len(profile)
        if section in (5,6,26,27):
            m.surface[k]=(LINER,False)
    for k in (-1,-2):
        m.surface[k]=(CUT,False)
    m.grain(start,2,(i*.317)%1,1.281+.028*(i%7))
    m.mark(f'Doga {i+1:02d}  ·  '+('rovere' if edge>1 else 'noce'))
    return front


def build(name,fabric_folder=None,sections=None):
    if fabric_folder:
        finish_maps(fabric_folder,name)
    m=Joinery(sections)
    m.box(LINER,(0,.243,135),(91.98,269.94,2.414),.386,.114,4,FRONT)
    m.box(FELT,(0,-1.23,135),(91.865,269.85,.54),.332,.115,4,FRONT)
    for i in range(15):
        x=(i-7)*5.75
        # Dorso arrotondato della nervatura in tessuto arretrata.
        m.box(LINER,(x,-1.868,135),(1.54,1.139,266.4),.52,.153,4)
        m.box(FELT,(x,-2.36,135),(.468,.244,265.62),.109,.061,3)
    m.mark('Fondo e coste in feltro')
    depth=[stave(m,i) for i in range(16)]
    for side in (-1,1):
        z=135+side*131
        # Uno spessore per ogni doga arretrata mantiene il contatto col corrente.
        for i,d in enumerate(depth):
            m.box(DARK,((i-7.5)*5.75,-(d+4.945)*.5,z),(2.18,1.68,4.969-d),.17,0,3,FRONT)
        start=len(m.faces)
        m.box(NUT,(0,-5.205,z),(91.94,2.704,.536),.393,.148,7,FRONT)
        m.grain(start,0,.343*side)
        m.box(DARK,(0,-5.47,z),(91.71,.684,.092),.176,.04,4,FRONT)
        m.box(BRASS,(0,-5.516,z),(91.526,.419,.146),.167,.057,4,FRONT)
        for t in (-1,1):
            m.box(BRASS,(0,-5.477,z+t*.986),(91.375,.084,.052),.037,.018,2,FRONT)
            x=t*43.125
            m.collar(BRASS,(x,-5.571,z),(0,1,0),1.025,.738,.176,36)
            m.bolt(x,-5.638,z,.643,-1,22*side+38*t)
        m.mark('Corrente '+('superiore' if side>0 else 'inferiore'))
    # Quattro sedi posteriori e piastre di ripartizione.
    for sign in (-1,1):
        for x in (-30.,30.):
            z=135+sign*114
            m.box(DARK,(x,1.415,z),(4.1,7.36,.102),.642,.034,5,FRONT)
            m.rod(RUBBER,(x,1.465,z-.52),(x,1.493,z-.52),.798,28)
            m.box(RUBBER,(x,1.482,z+.256),(.804,1.77,.035),.391,.012,6,FRONT)
            for h in (-2.616,2.616):
                m.bolt(x,1.467,z+h,.336,1,h*24,STEEL)
    m.mark('Piastre di posa')
    m.collision((0,-1.7,135),(92,6.5,270))
    return m.done(name,38000)


if __name__=="__main__":
    export_model(__file__,build,with_textures=True)
