"""Cinepresa a manovella su testa panoramica. Misure in centimetri."""

from math import atan2, cos, degrees, hypot, pi, sin, tau

from banco_film import (
    plate, disc, turn, ring, screw, knurl,
    BLACK, DARK, NUT, OAK, SILVER, GOLD, TEAL, ENAMEL, LACQUER,
)


def foot(m):
    # Tre piedi con suole in gomma, due gambe anteriori divaricate in
    # rovere e un appoggio corto posteriore. Asse della testa a X -11.
    for s in (-1, 1):
        x = -11+28*s
        m.box(BLACK, (x, -21, .71), (11, 10, 1.42), 1.33, .24)
        m.box(DARK, (x, -21, 2.01), (10.6, 9.41, 2.17), 1.14, .29)
        for d in (18.2, 23.8):
            m.box(OAK, (-11+18*s, -d, 8.44), (25.5, 3.14, 4.68),
                  .57, .33, 2, (0, 29*s, 0))
        plate(m,DARK,x,21,4.21,8.71,4.62,9.21,1.31,.27,angle=-29*s)
        screw(m,x,25.61,4.21,1.12,-29*s)
        plate(m,DARK,-11+s*9,20.33,13.33,8,7.23,11,2.1,.42)
        disc(m,GOLD,-11+s*9,25.57,13.33,2.11,1.17,16)
        screw(m,-11+s*9,26.77,13.33,1.26,19*s)
    m.box(BLACK,(-11,-5,.81),(14,9,1.62),1.31,.31)
    m.box(NUT,(-11,-6.8,8.08),(10,7,13.2),.83,.21,2,(-17,0,0))
    m.box(DARK,(-11,-15,14.61),(24,21,5),2.34,.57)
    for slot,z0,z1,r in ((BLACK,16,18.42,11.3),(GOLD,18.29,19.41,11.5),
                         (DARK,19.31,22.72,10.64),(SILVER,22.67,23.31,10.43)):
        m.rod(slot,(-11,-15,z0),(-11,-15,z1),r,32)
    for j in range(19):
        t = pi*(.08+.84*j/18)
        x,y = -11+10.62*cos(t),-15-10.62*sin(t)
        m.rod(SILVER,(x,y,19.93),(x,y,22.34 if j%3==0 else 21.41),.17,5)
    # Culla basculante e blocco di serraggio sul lato dell'operatore.
    plate(m,DARK,-11,15,24.51,30,7.51,18,3,.54)
    disc(m,BLACK,-11,23.51,24.81,5.91,2.31)
    knurl(m,GOLD,-11,24.81,25.77,4.51,2.31,18)
    disc(m,DARK,-11,28,24.81,3.12,1.51,8)
    screw(m,-11,29.52,24.81,1.4)
    m.box(SILVER,(-11,-14,28.5),(49,24,2.4),1.41,.4)
    # Barra di manovra in due pezzi, con impugnatura sagomata in noce.
    def along(x):
        return 24+(x+24)*.29
    m.rod(DARK,(-68,-16,along(-68)),(-21,-16,along(-21)),1.28)
    for slot,shape in ((GOLD,[(-57,2.11),(-54,2.11),(-53,1.59)]),
                       (NUT,[(-77,.81),(-76,2.61),(-73,2.82),(-70,2.52),
                             (-62,2.51),(-59,2.91),(-56,2.18)]),
                       (GOLD,[(-76,2.69),(-74.91,2.78)])):
        m.tube(slot,[(x,-16,along(x),r) for x,r in shape],16)


def reel(m,x,z,phase,fill):
    # La pellicola si avvolge fra due piatti. Le aperture lasciano
    # intravedere il bordo delle spire e la diversa quantità di negativo.
    turn(m,DARK,x,z,[(4,8),(6,9),(9,9),(12,7)],28)
    disc(m,BLACK,x,8.61,z,fill,7.71,56)
    for k in range(4):
        r=fill-.5-k*1.11
        ring(m,NUT,x,16.33,z,r,r-.16,.19,44)
    for d in (8.47,17.04):
        # Le razze sul retro riprendono quelle frontali. Il tratto
        # arrotondato all'attacco degli anelli segue il raggio della ruota.
        ring(m,SILVER if d>10 else DARK,x,d,z,23.73,20.21,1.41,64)
        ring(m,DARK,x,d+.69,z,23.51,22.93,.36,64)
        ring(m,SILVER,x,d,z,7.84,2.21,1.53,32)
        for k in range(5):
            a=phase+tau*k/5
            edge=[(7.23,.59),(8.2,.47),(10.1,.31),(14.6,.18),
                  (17.3,.148),(18.93,.21),(19.9,.31),(20.77,.39)]
            shape=[(r,-t) for r,t in edge]+[(20.84,0)]+edge[::-1]
            m.loft(SILVER if d>10 else DARK,[[(x+r*cos(a+t),-d-u,z+r*sin(a+t)) for r,t in shape]
                         for u in (-.64,.64)],False)
            if d>10:
                plate(m,DARK,x+14.1*cos(a),d+.73,z+14.1*sin(a),
                      10.1,1.13,.53,.54,n=2,angle=degrees(a))
                screw(m,x+21.91*cos(a),d+.7,z+21.91*sin(a),.73,29*k)
    # Bordo ripiegato e chiavetta di bloccaggio del mozzo.
    ring(m,GOLD,x,17.76,z,21.32,20.31,.34,64)
    turn(m,GOLD,x,z,[(17.1,7.51),(18.21,7.51),(18.81,6.51),(19.33,5.83)],28)
    disc(m,DARK,x,19.14,z,4.93,2.4,8)
    disc(m,SILVER,x,21.37,z,3.42,.91,18)
    plate(m,BLACK,x,22.64,z,4.11,1.37,1.41,.61,.27,angle=degrees(phase))
    # Le due culle scaricano il peso sul carter e proteggono la pellicola.
    m.box(DARK,(x,-12.51,76.61),(18,15,7.81),1.21,.47)
    m.box(GOLD,(x,-12.51,75.61),(18.4,15.51,1.11),1.21,.21)
    m.box(BLACK,(x,-12.51,78.72),(14.31,15.36,2.41),.81,.38)
    plate(m,DARK,x,5.12,88,10,22,4.51,2.48,.41)


def spur(m,x,z,r,n,angle,slot):
    # Dentatura e quattro finestre di scarico.
    def contour(d,inner):
        points=[]
        for i in range(n):
            for t,h in ((-.46,-.57),(-.28,-.56),(-.14,.58),(.14,.58),(.28,-.56)):
                a=angle+(i+t)*tau/n
                radius=r-2.27 if inner else r+h
                points.append((x+radius*cos(a),-d,z+radius*sin(a)))
        return points
    m.loft(slot,[contour(22,False),contour(24.61,False),
                 contour(24.61,True),contour(22,True)],False,closed=True)
    for k in range(4):
        a=angle+tau*k/4
        rho=(r-1.6)*.5
        plate(m,slot,x+rho*cos(a),23.31,z+rho*sin(a),
              2*rho-.41,2.11,2.31,.71,n=2,angle=degrees(a))
    disc(m,slot,x,21.84,z,3.46,3.18)


def winding(m):
    # Due ruote dello stesso modulo. Manovella calettata sull'albero piccolo.
    x,z=-26,45
    a=.17
    u,v=x+18*cos(a),z+18*sin(a)
    for xx,h in ((x,z),(u,v)):
        disc(m,BLACK,xx,20.36,h,5.81,2.11)
    spur(m,x,z,10,20,a,GOLD)
    spur(m,u,v,8,16,a+pi+pi/16,SILVER)
    disc(m,DARK,x,24.82,z,2.42,1.27,6)
    screw(m,x,26.16,z,1.14)
    disc(m,DARK,u,24.81,v,3.13,3.24)
    end=(9,36)
    plate(m,GOLD,(u+end[0])*.5,26.41,(v+end[1])*.5,hypot(end[0]-u,end[1]-v)+3.71,
          3.84,2.2,1.87,.41,4,angle=degrees(atan2(end[1]-v,end[0]-u)))
    disc(m,BLACK,u,27.23,v,2.46,1.92,8)
    screw(m,u,29.12,v,1.21,9)
    turn(m,NUT,*end,[(25.11,1.76),(26,2.37),(27,2.52),(29,2.11),(30,2.46),(31,2.16)],16)
    disc(m,GOLD,end[0],30.81,end[1],1.67,.76,16)


def lathe(m,slot,z,d,profile,n=32,hollow=False):
    """Profilo assiale delle ottiche. Il risvolto chiuso lascia il foro centrale."""
    start=len(m.faces)
    sections=[[(x,-d+r*cos(t),z+r*sin(t)) for t in (tau*j/n for j in range(n))]
              for x,r in profile]
    m.loft(slot,sections,True,closed=hollow)
    for k,item in enumerate(profile if hollow else profile[:-1]):
        if item[0]==profile[(k+1)%len(profile)][0]:
            m.surface[start+k*n:start+(k+1)*n]=[(slot,False)]*n


def focus_ring(m,slot,z,d,x,width,r,n):
    # Le creste hanno testa piana e fianchi inclinati. I due smussi
    # impediscono al bordo delle scanalature di apparire tagliente.
    sections=[]
    for u,inset in ((x,.53),(x+.46,0),(x+width-.46,0),(x+width,.53)):
        loop=[]
        for k in range(n):
            for f,h in ((-.37,-.43),(-.21,0),(.21,0),(.37,-.43)):
                a=tau*(k+f)/n
                loop.append((u,-d+(r+h-inset)*cos(a),z+(r+h-inset)*sin(a)))
        sections.append(loop)
    m.loft(slot,sections,False)


def lens(m):
    # Ottica su slitta orientata leggermente verso l'osservatore.
    z,d=52.71,13.71
    first=len(m.vertices)
    lathe(m,DARK,z,d,[(21,11.1),(24,12.41),(26,12.41),(27,11.33),(30,10.3)])
    lathe(m,GOLD,z,d,[(26.81,10.81),(28,11.72),(31,11.72),(32,10.72)])
    lathe(m,BLACK,z,d,[(30,10.33),(33,11.27),(38,11.27),(41,9.33),
                        (47,9.33),(49,8.1),(62,8.1),(63,8.9)])
    focus_ring(m,DARK,z,d,32.51,6.11,12.21,38)
    lathe(m,SILVER,z,d,[(38.51,10.41),(39,10.91),(40,10.91),(40.53,10.37)])
    lathe(m,GOLD,z,d,[(40,9.34),(40.35,9.93),(48.56,9.93),(49,9.41)])
    # Tacche di riscontro sulla scala della messa a fuoco.
    for i in range(-10,11):
        t=i*.143
        y,h=-d-9.92*cos(t),z+9.92*sin(t)
        m.rod(BLACK,(44.1 if i%5==0 else 45.92,y,h),(48.12,y,h),.18,6)
    lathe(m,BLACK,z,d,[(49,8.7),(49.51,9.41),(51.41,9.41),(51.81,8.63)])
    focus_ring(m,DARK,z,d,52.13,4.81,9.57,32)
    lathe(m,SILVER,z,d,[(57,8.42),(57.53,9.33),(59.17,9.33),(59.34,8.81)])
    lathe(m,GOLD,z,d,[(59.17,8.51),(59.62,8.89),(63.41,8.89),(64.61,9.72)])
    # Lente convessa, tre diaframmi interni e paraluce svasato cavo.
    lathe(m,DARK,z,d,[(61.42,8.51),(63.22,10.1),(75.31,14.74),(77.,14.96),
            (77.76,14.41),(77.76,13.43),(77,13.06),(64.71,8.54),(61.42,7.78)],
            48,True)
    lathe(m,GOLD,z,d,[(75.22,14.77),(75.62,14.98),(76.47,15.11),
                       (76.47,14.63),(75.22,14.44)],48,True)
    for j in range(3):
        x,r=68.51+2.53*j,10.12+.94*j
        lathe(m,BLACK,z,d,[(x,r+.14),(x+.61,r+.41),(x+.61,r-.38),(x,r-.53)],36,True)
    lathe(m,BLACK,z,d,[(62.,7.86),(64.91,8.84),(67.62,9.81),
                        (67.62,7.12),(62.,6.21)],36,True)
    lathe(m,ENAMEL,z,d,[(61.,7.41),(66.11,7.41),(67.61,7.14),(68.32,6.51)],36)
    lathe(m,TEAL,z,d,[(68.12,6.5),(68.81,5.51),(69.44,4.31),(69.71,1.31)],36)
    # Perno sulla ghiera del diaframma e tacca di riscontro.
    disc(m,DARK,54.1,21.82,z,1.73,3.54,16)
    disc(m,SILVER,54.1,25.13,z,1.41,.84,14)
    disc(m,LACQUER,50.43,22.17,z,.66,.48,10)
    a=-.056
    for v in m.vertices[first:]:
        u,w=v.x-24,v.y+d
        v.x,v.y=24+u*cos(a)-w*sin(a),-d+u*sin(a)+w*cos(a)

    # La battuta si sposta sulle guide d'acciaio sotto il tubo.
    m.box(DARK,(23,-14,36.73),(12,21,6.4),1.16,.41)
    for y in (-7.81,-20.71):
        m.rod(SILVER,(24,y,36.81),(57,y,36.81),1.04,14)
        m.rod(GOLD,(56,y,36.81),(58,y,36.81),1.61,14)
    m.box(DARK,(44.24,-14,36.81),(7.81,19,4.81),.84,.33)
    m.box(SILVER,(44.24,-14,40.93),(4.34,12,5.91),.73,.27)
    disc(m,BLACK,44.24,23.27,36.81,2.38,1.31,16)
    knurl(m,GOLD,44.24,36.81,24.51,2.16,2.61,12)


def finder(m):
    # Mirino laterale su due staffe. L'oculare morbido sporge a sinistra,
    # mentre dal lato dell'obiettivo è visibile il vetro azzurro.
    z,d=65.33,25.67
    for x in (-44,-19):
        plate(m,DARK,x,21.16,z,8.27,13.47,4.34,1.74,.61)
        lathe(m,GOLD,z,d,[(x-1.6,4.11),(x-1.22,4.62),(x+1.22,4.62),
                            (x+1.6,4.11)],20)
        plate(m,DARK,x,24,60.68,3.76,4.14,5.71,.86,.27)
        screw(m,x,26.83,60.31,.86)
    lathe(m,BLACK,z,d,[(-69,3.51),(-60,3.81),(-57,3.66),(-13,3.66),(-10,3.3)],24)
    lathe(m,DARK,z,d,[(-78.11,5.41),(-77.42,5.91),(-75.17,5.91),(-72,4.62),
              (-68.11,3.72),(-68.11,2.24),(-74,3.49),(-78.11,4.12)],24,True)
    lathe(m,ENAMEL,z,d,[(-74.,3.44),(-73.,3.44),(-68.,2.81)],20)
    focus_ring(m,SILVER,z,d,-67,6,4.21,20)
    lathe(m,GOLD,z,d,[(-60,4.),(-59.7,4.11),(-56,4.11),(-55.72,3.67)],24)
    lathe(m,SILVER,z,d,[(-15,3.76),(-14.63,4.1),(-9.75,4.1),(-9.75,3.17),(-15,3.)],24,True)
    lathe(m,TEAL,z,d,[(-11,3.33),(-9.71,3.12),(-9.36,2.31)],20)
    m.rod(GOLD,(-32,-25.67,68.31),(-32,-25.67,70.73),1.34)
    m.rod(DARK,(-32,-25.67,70.36),(-32,-25.67,71.94),2.71,16)


def counter(m):
    # Il disco di avanzamento è protetto da una ghiera sporgente. La
    # lancetta gira intorno al perno centrale, a filo della scala.
    x,z=11.4,57.44
    disc(m,BLACK,x,20.36,z,7.44,2.4,36)
    ring(m,GOLD,x,22.64,z,7.32,6.41,1.27,32)
    disc(m,SILVER,x,22.61,z,6.46,.51,32)
    for k in range(-10,11):
        t=k*.231
        plate(m,BLACK,x+5.23*sin(t),23.17,z+5.23*cos(t),.27,
              1.43 if k%2==0 else .87,.16,angle=-degrees(t))
    plate(m,DARK,x-1.42,23.46,z+1.23,6.81,.61,.41,.29,n=2,angle=-41)
    disc(m,GOLD,x,23.57,z,1.36,.71,16)
    screw(m,x,24.21,z,.67)
    disc(m,LACQUER,x,23.08,z-4.81,.67,.26,12)


def housing(m):
    # Due piastre metalliche stringono il corpo in noce.
    plate(m,NUT,-14.5,12.41,51.57,77,44,14.48,3.14,.91,4)
    for z in (31.22,72.26):
        m.box(DARK,(-14.51,-12.5,z),(78.71,17.21,3.74),2.01,.71,3)
        m.box(GOLD,(-14.51,-12.5,z),(77.73,17.34,.73),1.81,.16)
    plate(m,BLACK,-14.51,19.74,51.57,73,37.51,.94,2.27,.34)
    plate(m,ENAMEL,-14.51,20.11,51.57,71,35.87,.94,2.16,.27)
    # Piastra del treno di ingranaggi. Due bronzine sporgono dalla sede
    # dell'albero e reggono le ruote esterne.
    plate(m,DARK,-18.43,20.97,46.21,44.81,24.64,1.64,5.67,.51,5)
    for x,z in ((-36,37.54),(-1.86,37.54),(-36,54.86),(-1.86,55.47)):
        screw(m,x,21.81,z,.98,x)
    # Serranda per l'ispezione del negativo e chiusure a ginocchiera.
    m.box(DARK,(-51,-12.5,52),(4.86,17.11,35.66),1.41,.4)
    for z in (39.51,54.11):
        plate(m,GOLD,-48,21.23,z,9.41,8.36,2.44,1,.41)
        m.rod(DARK,(-51,-22,z-4.64),(-51,-22,z+4.64),1.76,14)
        for k in (-1,1):
            m.rod(GOLD,(-51,-22,z+k*3.91-.81),(-51,-22,z+k*3.91+.81),1.92,14)
            screw(m,-45,22.51,z+2*k,.83)
    for x in (-5.61,-2.36,.89):
        plate(m,BLACK,x,20.65,63,1.61,9.21,.56,.71)
    for z in (43.,45.31,47.62):
        plate(m,DARK,11.67,20.74,z,12.41,1.34,.74,.64)
    # Vite di bloccaggio sulla slitta di montaggio.
    disc(m,DARK,-41,21,30.21,3.4,2.87)
    knurl(m,GOLD,-41,30.21,23.21,2.83,2.11,16)
    screw(m,-41,25.39,30.21,1.11,18)
    m.box(BLACK,(22.44,-13.,53.),(6.11,22.34,32.51),1.21,.47,3)
    for z in (42,49,56,63):
        plate(m,DARK,22.41,24.33,z,4.17,5.41,.61,.67)
        screw(m,22.41,24.68,z,.92,25)
    counter(m)


def exhibit(m):
    """Cinepresa autonoma appoggiata al ripiano, obiettivo verso destra."""
    foot(m)
    housing(m)
    start=len(m.vertices)
    reel(m,-39,99,.31,19.5)
    reel(m,11,99,-.16,15.7)
    for v in m.vertices[start:]:
        v.y-=2.14
    winding(m)
    lens(m)
    finder(m)
