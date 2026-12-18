"""Comandi della catena voce del rack. Quote in centimetri, lato operatore verso −Y."""

from math import cos, sin, tau, pi, radians
from regia import (STEEL,DARK,RUBBER,GOLD,PAPER,TEAL,COPPER,BLUE,AMBER,RED,
                   PRINT,GAUGE,FRONT)

Y=-22.475
AX=(0,-1,0)


def plate(m,slot,x,y,z,w,h,d,r,b=0,n=3):
    m.box(slot,(x,y,z),(w,h,d),r,b,n,FRONT)


def turned(m,slot,x,z,profile,n=28):
    m.tube(slot,[(x,y,z,r) for y,r in profile],n)


def annulus(m,slot,x,z,profile,n=36):
    m.loft(slot,[[(x+r*cos(a),y,z+r*sin(a)) for a in (i*tau/n for i in range(n))]
                 for y,r in profile],closed=True)


def screw(m,x,y,z,r,tilt=0,large=False):
    if large:
        m.collar(RUBBER,(x,y-r*.124,z),AX,r*1.28,r*.83,r*.39,28)
    turned(m,STEEL,x,z,[(y+.062,r*.78),(y-.11*r,r),(y-.361*r,r),
                         (y-.52*r,.88*r),(y-.596*r,.723*r)],20 if large else 12)
    for deg in (tilt,tilt+90):
        m.box(RUBBER,(x,y-.591*r,z),(r*1.16,r*.253,r*.07),rotation=(90,deg,0))


def lamp(m,x,z,slot,r=.225):
    turned(m,DARK,x,z,[(Y+.031,r*1.52),(Y-r*.39,r*1.57),(Y-r*.62,r*1.33)],16)
    m.collar(STEEL,(x,Y-.61*r,z),AX,r*1.301,r*.93,r*.24,20)
    turned(m,slot,x,z,[(Y-.54*r,r),(Y-.765*r,r),(Y-.98*r,.765*r),(Y-1.11*r,.387*r)],16)


def chassis(m):
    # Le guide ricevono le viti dei moduli da 19 pollici. Gli arretramenti
    # fra i frontali fanno leggere lo spessore dell'alluminio.
    m.box(RUBBER,(0,-1.55,63),(53.54,38.9,105.97),.257,.13,4)
    for side in (-1,1):
        plate(m,DARK,side*24.765,-21.42,63,3.994,105.99,1.56,.331,.13)
        plate(m,STEEL,side*25.839,-22.172,63,.18,105.683,.188,.064,.043)
        plate(m,DARK,side*26.362,-22.1,63,.81,105.8,.59,.19,.076)
        for k in range(24):
            center=10+(k+.5)*106/24
            plate(m,RUBBER,side*24.97,-22.21,center,.504,.908,.119,.099)
            for dz in (-1.562,0,1.562):
                plate(m,GOLD if k%4==0 and not dz else STEEL,side*25.476,-22.21,center+dz,
                      .41 if not dz else .187,.067,.068,.017)
    for z,h in ((108,16),(92,12),(80,12),(65,18),(49,14),(35,14),(19,18)):
        plate(m,DARK,0,-21.565,z,44.636,h-.216,1.37,.35,.08)
        plate(m,PRINT,0,Y+.158,z,48.26,h-.124,.316,.257,.062,5)
        for sign in (-1,1):
            for dz in (-1,1):
                screw(m,23.217*sign,Y,z+(h*.5-1.11)*dz,.482,(z*7+dz*17)*sign,True)
    plate(m,DARK,0,-21.818,99,48.236,1.856,1.271,.226,.069)
    for side in (-1,1):
        screw(m,23.21*side,-22.455,99,.434,side*17,True)
        for i in range(7):
            x=(2.76+i*2.995)*side
            plate(m,RUBBER,x,-22.462,99,2.482,.613,.091,.302)
            plate(m,STEEL,x,-22.479,99-.267,2.132,.059,.084,.025)
    # Strisce intercambiabili in un profilato con due labbri ripiegati.
    for z in (104.97,109.97,114.97):
        for x in (-16.8,-5.6,5.6,16.8):
            plate(m,DARK,x,-22.526,z,11.169,1.276,.152,.108,.036)
            plate(m,PRINT,x,-22.603,z,11.041,1.102,.074,.067,.017)
            for sign in (-1,1):
                plate(m,STEEL,x,-22.641,z+.562*sign,11.025,.064,.076,.028)
    # Piastrina del costruttore sul retro.
    plate(m,GAUGE,12.6,19.147,19,13.,6.,.052,.199,.012)
    # Pittogramma intarsiato sul bordo in corrispondenza della presa 13.
    x=12.6
    m.tube(GOLD,[(x+.826*cos(i*pi/30),-25.033,117.971+.826*sin(i*pi/30),.093)
                 for i in range(31)],10)
    for side in (-1,1):
        plate(m,GOLD,x+.762*side,-25.041,117.745,.388,.856,.159,.177,.045,4)
        plate(m,DARK,x+.558*side,-25.043,117.705,.128,.537,.173,.06,.021)
    for i,k in enumerate((.29,.63,1.01,.54,1.19,.74,.31)):
        plate(m,GOLD,(i-3)*.361,-22.49,99,.212,1.078*k,.16,.095,.037)


def dial(m,x,z,angle,big,slot):
    # Due diametri sullo stesso asse. La tacca sulla gonna e quella in testa
    # condividono lo stesso angolo anche alle estremità della corsa.
    r=2.36 if big else 1.167
    length=2.791 if big else 1.912
    def y(p):
        return Y-length*p
    def shape(material,profile,n):
        turned(m,material,x,z,[(y(a),b*r) for a,b in profile],n)
    n=64 if big else 36
    shape(RUBBER,[(-.042,1.338),(.064,1.37),(.149,1.356),(.186,1.26)],n)
    shape(STEEL,[(.154,1.36),(.174,1.377),(.193,1.365),(.214,1.329)],n)
    shape(DARK,[(.182,1.34),(.23,1.347),(.302,1.225),(.359,.95)],n)
    # Le scanalature seguono la rastrematura e rientrano sotto il labbro.
    flutes=53 if big else 29
    rings=[]
    for p,radius,depth in ((.33,.969,0),(.38,1.,.017),(.425,1.,.061),(.853,.946,.061),
                           (.918,.924,.032),(.95,.894,0)):
        ring=[]
        for i in range(3*flutes):
            a=angle+i*tau/(flutes*3)
            d=r*(radius-(depth if i%3==1 else 0))
            ring.append((x+d*cos(a),y(p),z+d*sin(a)))
        rings.append(ring)
    m.loft(RUBBER,rings)
    shape(GOLD,[(.923,.86),(.944,.895),(.968,.882),(.98,.842)],n)
    shape(slot,[(.959,.799),(.981,.833),(.996,.814),(1.004,.747),(1.011,.169)],n)
    if big:
        for i in (.735,.701,.242):
            m.collar(slot,(x,y(1.005 if i>.3 else 1.011),z),AX,(i+.008)*r,i*r,.016,n)
        turned(m,STEEL,x,z,[(y(1.009),.334),(y(1.018),.313)],40)
    def mark(a,b,d,width,finish):
        m.box(finish,(x+r*(b+a)*.5*sin(angle),y(d),z+r*(b+a)*.5*cos(angle)),
              (r*width,(b-a)*r,.042),rotation=(90,angle*180/pi,0))
    mark(1.06,1.356,.312,.093,PAPER)
    mark(.194,.771,1.009,.075,RUBBER if slot!=TEAL else PAPER)
    m.rod(PAPER,(x+1.228*r*sin(angle),y(.313),z+1.228*r*cos(angle)),
          (x+1.228*r*sin(angle),y(.327),z+1.228*r*cos(angle)),.052*r,10)


def xlr(m,x,z):
    # Serie D. Flangia, gola, fermo, ghiere e isolante dei tre contatti.
    plate(m,RUBBER,x,-22.503,z,2.856,3.387,.139,.362,.048)
    plate(m,STEEL,x,-22.601,z,2.644,3.179,.174,.342,.053)
    for sign in (-1,1):
        screw(m,x+.989*sign,-22.678,z-1.224*sign,.214,37*sign)
    annulus(m,STEEL,x,z,[(-22.676,1.278),(-22.741,1.322),(-23.083,1.318),
                           (-23.152,1.249),(-23.148,1.174),(-23.088,1.131),
                           (-22.691,1.12)],32)
    turned(m,RUBBER,x,z,[(-22.659,1.14),(-22.78,1.14)],24)
    m.collar(DARK,(x,-22.867,z),AX,.815,.698,.257,24)
    turned(m,RUBBER,x,z,[(-22.74,.705),(-22.979,.705)],22)
    for dx,dz in ((-.36,.187),(.36,.187),(0,-.415)):
        m.collar(DARK,(x+dx,-22.994,z+dz),AX,.182,.123,.082,14)
        m.collar(GOLD,(x+dx,-22.995,z+dz),AX,.129,.101,.046,14)
    plate(m,STEEL,x,-22.988,z+.775,.182,.419,.171,.033)
    plate(m,DARK,x,-22.95,z+1.179,.967,.572,.673,.118,.053)
    plate(m,STEEL,x,-23.143,z+1.311,.874,.436,.644,.094,.047)
    for h in (-1,0,1):
        plate(m,DARK,x,-23.468,z+1.318+h*.094,.551,.042,.016,.018)


def preamps(m):
    for row,z in enumerate((92,80)):
        for i in range(6):
            x=(i-2.5)*7.08
            xlr(m,x,z+2.059)
            dial(m,x,z-2.23,.99*sin(i*3.571+z),False,STEEL if row else GOLD)
            lamp(m,x-2.386,z+1.577,BLUE if (i+row)%3 else AMBER,.204)
            for j in (0,1):
                a=x+2.406
                b=z+3.038-j*1.667
                plate(m,RUBBER,a,-22.538,b,1.089,.822,.217,.151,.078)
                active=i in (0,2,3) and not j
                tint=COPPER if active else (DARK if j else TEAL)
                y=-22.717 if active else -22.855
                plate(m,tint,a,y,b,.878,.619,.461,.107,.041)
                plate(m,AMBER if active else PAPER,a,y-.223,b,.429,.073,.026,.031)


def equalizer(m):
    for i in range(21):
        x=(i-10)*2.
        plate(m,RUBBER,x,Y-.013,65,.477,11.862,.087,.234,.024)
        plate(m,DARK,x,Y-.05,65,.236,11.483,.049,.112)
        z=65+1.81*sin(i*.83)+1.4*cos(i*.37)
        plate(m,STEEL,x,-22.861,z,.251,.71,.957,.054)
        # Pattino con due coppie di nervature ai lati della finestra luminosa.
        plate(m,DARK,x,-23.581,z,1.321,1.776,.812,.19,.139,3)
        plate(m,RUBBER,x,-23.942,z,1.297,1.49,.182,.093,.069)
        for j in (-2,-1,1,2):
            h=j*.279
            m.rod(DARK,(x-.508,-24.032,z+h),(x+.508,-24.032,z+h),.049,8)
        plate(m,AMBER if i%7==0 else BLUE,x,-24.039,z,1.167,.174,.099,.063,.029)

def meter(m,x,z,angle):
    # Le tre battute lasciano circa 4 mm fra il fondo stampato e il vetro.
    plate(m,RUBBER,x,-22.588,z,11.38,7.27,.409,.697,.156,5)
    plate(m,GOLD,x,-22.84,z,11.068,7.039,.475,.577,.107,6)
    plate(m,DARK,x,-23.001,z,10.837,6.794,.449,.501,.124,5)
    plate(m,GAUGE,x,-23.209,z,10.022,6.041,.124,.331,.033,6)
    # Quattro lati di una cornice unica, aperta anche sul lato interno.
    profiles=[]
    for y,w,h,r in ((-23.061,5.369,3.376,.539),(-23.656,5.381,3.353,.539),
                    (-23.717,5.29,3.299,.495),(-23.716,4.935,2.973,.331),
                    (-23.65,4.866,2.899,.293),(-23.235,4.979,2.997,.288)):
        ring=[]
        for i,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(7):
                a=(i+j/6)*pi/2.
                ring.append((x+u*(w-r)+r*cos(a),y,z+v*(h-r)+r*sin(a)))
        profiles.append(ring)
    m.loft(DARK,profiles,closed=True)
    for sign in (-1,1):
        for d in (-1,1):
            screw(m,x+5.057*sign,-23.718,z+3.031*d,.147,d*24)
    # Perno, contrappeso e ago rastremato.
    t=z-2.36
    m.tube(DARK,[(x+d*sin(angle),-23.365,t+d*cos(angle),r)
                 for d,r in ((-.36,.076),(0,.064),(2.72,.035),(4.692,.016))],8)
    plate(m,RUBBER,x,-23.381,t-.059,2.204,.867,.178,.371,.073,5)
    turned(m,GOLD,x,t,[(-23.429,.349),(-23.51,.347),(-23.55,.29)],28)
    screw(m,x,-23.542,t,.178,angle*118)


def dynamics(m):
    for row,z in enumerate((49,35)):
        for side in (-1,1):
            x=side*6.034
            meter(m,x,z+.57,((.221,-.172),(.351,.457))[row][int(side>0)])
            dial(m,16.98*side,z+.234,(.85*side+.216)*(1 if row else -.57),
                 True,STEEL if not row else GOLD)
            lamp(m,side*20.959,z-4.751,AMBER if row else BLUE,.289)
            plate(m,RUBBER,x,Y-.078,z-4.935,9.24,1.357,.294,.167,.063)
            for i in range(8):
                center=x+(i-3.5)*1.084
                tint=(BLUE if i<4 else AMBER if i<=5 else RED) if i<(5+row+(side>0)) else DARK
                plate(m,tint,center,-22.727,z-4.935,.895,.956,.287,.086,.057,2)


def power(m):
    for side in (-1,1):
        for j in range(2):
            x=side*(8.331+j*8.985)
            plate(m,RUBBER,x,-22.527,19.812,8.52,12.338,.186,.661,.068,5)
            for k in range(9):
                a=x+(k-4)*.917
                plate(m,DARK,a,-22.708,19.86,.493,11.768,.613,.235,.092,3)
                plate(m,STEEL,a-.156,-23.009,19.861,.059,10.74,.036,.023)
            for col in (-1,1):
                screw(m,x+3.653*col,Y,12.972,.248,47*col)
    annulus(m,GOLD,0,20.511,[(Y+.1,2.37),(-22.68,2.381),(-22.887,2.16),
                               (-22.89,2.07),(-22.839,1.993),(Y+.1,1.986)],52)
    turned(m,RUBBER,0,20.511,[(Y+.04,2.),(-22.761,2.)],48)
    turned(m,DARK,0,20.511,[(-22.721,1.874),(-23.006,1.871),
                             (-23.112,1.767),(-23.157,1.543)],48)
    plate(m,AMBER,0,-23.164,21.392,.228,1.29,.043,.106)
    m.tube(AMBER,[(1.197*sin(a),-23.151,20.511+1.197*cos(a),.108)
                  for a in (.584+(tau-1.168)*i/40 for i in range(41))],10)
    lamp(m,0,15.431,RED,.384)


def controls(m):
    chassis(m)
    power(m)
    dynamics(m)
    equalizer(m)
    preamps(m)
