"""Due raccordi di 50 cm per ala, con serramenti di diversa luce netta."""
from galleria import Model, export_static, BLACK, OAK, WOOD, TEAL, BRONZE, LIGHT, FABRIC, FELT, GLOW, GOLD
import math


def build(name):
    m = Model()
    cabin = name.endswith("Cabina")
    clear, high = (55,220) if cabin else (140,260)
    for x in (25,3675):
        # La fascia di testa rimane sopra il coronamento del parquet.
        m.box(BLACK,(x,0,318.8),(49.93,359.91,2.4))
        for s in (-1,1):
            m.box(FELT,(x,178.32*s,160),(49.58,3.55,296.5),1.01,.35)
            m.box(OAK,(x,177*s,6),(49.93,6.1,10.8),.6,.24)
            m.box(BLACK,(x,177.7*s,313),(49.94,4.7,9.3))
    def face(mat,y,z,w,h,d,r=.84):
        m.box(mat,(3700-d/2,y,z),(w,h,d),r,min(.31,r*.37),3,(90,0,90))
    face(FABRIC,0,(high+317)/2,352,317-high,2)
    for s in (-1,1):
        a,b = clear,176
        center = s*(a+b)/2
        face(FABRIC,center,159,b-a,317,3.52)
        face(BRONZE,s*(a+5.7),high/2,10.44,high,6.71,.85)
        face(OAK,s*(a+9),high/2,5.69,high,7.2,.73)
        face(OAK,s*(a+(b-a+12)/2),6,b-a-12,10.7,5.2,.59)
        if cabin:
            for i in range(-5,6):
                a=121+8.84*i
                step=math.sin(.79*i+s*.32)
                face((FELT,OAK,WOOD,FABRIC)[i%4],s*a,156+15*step,8.35,230+25*step,7.8+1.6*step,2.1)
            face(BRONZE,s*80,168,4.7,155,11,1.56)
            face(GLOW,s*80,168,2.2,144,11.66,.92)
        else:
            for j in range(4):
                face((WOOD,OAK)[j%2],s*(154+6*j),154,5.51,275-14*j,6.43+.4*j,1.47)
            face(BRONZE,s*156,154,5.9,204,8.1,1.21)
            face(GLOW,s*156,154,2.7,201,9.1,1.14)
    # Targa a filo nella fascia dell'imbotte, diversa per taglio e per finitura.
    z=259 if cabin else 292
    span=170 if cabin else 212
    face(BRONZE,0,z,span+4,35,7,10)
    face(WOOD,0,z,span+2,33,8,9)
    face(TEAL if cabin else FABRIC,0,z,span,31,9.33,8)
    for j in (-1,1):
        for r,d,slot in ((2.34,9.76,GOLD),(1.72,10.05,LIGHT)):
            y=j*(span*.5-10)
            m.rod(slot,(3691,y,z),(3700-d,y,z),r,16)
    if cabin:
        for i in range(21):
            y=(i-10)*8
            face(WOOD if i%3 else OAK,y,295,5.76,26+7*math.sin(i*.6),6.86,1.36)
    else:
        face(GLOW,0,310,172,1.19,7.42,.51)
    face(BRONZE,0,high+5.8,2*clear+24,10.6,6.68)
    face(OAK,0,high+10,2*clear+24.5,4.38,7.17,.88)
    return m.finish(name,18000)
