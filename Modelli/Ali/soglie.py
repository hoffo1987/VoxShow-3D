"""Due raccordi di 50 cm per ala, con serramenti di diversa luce netta."""
from galleria import Model, export_static, BLACK, OAK, WOOD, TEAL, BRONZE, LIGHT, FABRIC, FELT, METAL


def build(name):
    m = Model()
    cabin = name.endswith("Cabina")
    clear, high = (55,220) if cabin else (140,260)
    for x in (25,3675):
        # Pozzetto tecnico opaco e due corsi di testa della pavimentazione.
        m.box(BLACK,(x,0,.108),(49.99,359.97,.214))
        for i in (-1,1):
            m.box(WOOD if i==1 else OAK,(x+i*12.98,0,.318),(23.83,359.97,.385),.17,.096)
        m.box(BRONZE,(x,0,.38),(2,359.9,.55))
        m.box(METAL,(x,0,.663),(.45,359.9,.033))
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
            for i in range(-4,5):
                face(FELT,s*(124+10.14*i),160,9.83,248,6.4+1.6*(i%3),2.71)
            face(BRONZE,s*110,174,4.8,142,11,1.56)
            face(LIGHT,s*110,174,2.3,136,11.66,.92)
        else:
            face(BRONZE,s*164,154,5.9,204,6.1,1.21)
            face(LIGHT,s*164,154,2.7,201,7.1,1.14)
    face(BRONZE,0,high+5.8,2*clear+24,10.6,6.68)
    face(OAK,0,high+10,2*clear+24.5,4.38,7.17,.88)
    return m.finish(name,18000)
