"""Fasce di partenza e arrivo dell'ala. Gli imbotti rispettano i due fori esistenti."""
from galleria import Model, export_static, BLACK, GOLD, OAK, WOOD, TEAL, BRONZE, LIGHT, FABRIC


def build(name):
    m = Model()
    cabin = name.endswith("Cabina")
    clear, high = (55,220) if cabin else (140,260)
    # Partenza e arrivo del tessuto sotto l'arco. Nastrini trasversali e
    # rombi in bronzo tra due corsi in testa, prima della soglia in legno.
    for x in (25,3675):
        m.box(OAK,(x,0,.203),(49.99,359,.4))
        for i in range(-9,9):
            m.box(WOOD if (i+cabin)%4 else OAK,(x,19.86*(i+.5),.423),(49.94,19.64,.144))
        for u,w,mat in ((0,9,BRONZE),(-5.4,1.6,GOLD),(5.4,1.6,GOLD),
                        (-22,1.35,GOLD),(22,1.35,GOLD)):
            m.box(mat,(x+u,0,.518),(w,351,.141))
        for i in range(-8,9):
            m.box(GOLD,(x,19.86*i,.601),(4.44,4.44,.115),rotation=(0,0,45))
        m.box(TEAL,(x,0,317.77),(50,359,4.4))
        for s in (-1,1):
            m.box(OAK,(x,176.8*s,159),(49.93,6.46,318))
            m.box(GOLD,(x,173.3*s,158),(49.93,1.13,2.1))
            for z,h,d,mat in ((9,17,8,BRONZE),(18,1,8.5,GOLD),(290,7,9,WOOD),
                              (295,1.5,10,GOLD),(305,17,12,BRONZE),(314,3,14,WOOD)):
                m.box(mat,(x,s*(180-d/2),z),(49.9,d,h))
            for u,mat in ((-13,WOOD),(-7,GOLD),(0,WOOD),(7,GOLD),(13,WOOD)):
                m.box(mat,(x+u,s*173.3,154),(1.6,2.5,266),.58)
    # Vista dal corridoio verso +X. Tutti i pezzi rimangono a monte di x=3700.
    def face(mat,y,z,w,h,d,r=0):
        m.box(mat,(3700-d/2,y,z),(w,h,d),r,min(.35,r*.45),5 if r>2 else 2,(90,0,90))
    face(TEAL,0,(high+318)/2,352,318-high,2)
    for s in (-1,1):
        a,b = clear,175
        center = s*(a+b)/2
        face(FABRIC,center,159,b-a,318,2.6)
        for t,w,d,mat in ((5,8,6,OAK),(2.3,2.1,7.3,GOLD),(10,4.2,8,WOOD),(13.7,1.6,7.6,GOLD)):
            face(mat,s*(a+t),high/2,w,high,d,.64)
        for z,h,d,mat in ((8,15.2,7.5,BRONZE),(16.4,1.8,8.35,GOLD),
                          (79,6,6,OAK),(83.1,1.64,6.2,GOLD)):
            face(mat,s*(a+(b-a+15)/2),z,b-a-15,h,d,.6)
        for i in range(13 if cabin else 2):
            u = s*(a+19.5+i*7.7)
            face(OAK if i%2 else WOOD,u,47,5.55,59,5.6,1.26)
        if cabin:
            for i in range(-4,5):
                h = 127-16*abs(i)
                face(GOLD if i%2 else OAK,s*(122+8*i),161,2.2 if i%2 else 4.7,h,4.9,.98)
            face(BRONZE,s*122,161,22,82,6.5,10)
            face(GOLD,s*122,161,19,78,7.41,9)
            face(TEAL,s*122,161,16,75,8.17,7.4)
            for i in (-1,0,1):
                face(LIGHT,s*(122+i*4),161,1.9,45-abs(i)*17,9,.87)
    for dz,w,h,d,mat in ((6,29,9,7,OAK),(3,24,1.4,7.93,GOLD),(12.4,33,4,8.2,WOOD),(15,30,1,8.35,GOLD)):
        face(mat,0,high+dz,2*clear+w,h,d,.42)
    return m.finish(name,18000)
