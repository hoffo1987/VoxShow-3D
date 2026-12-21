"""Leggio da sala. Piano in noce, appoggio cucito, battuta, guida e luce di lettura."""

import sys
from math import cos, radians, sin, tau, pi
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model
from fascicolo import reserves
from leggio import HINGE, export_lectern, finish, local, rect


IRON, STEEL, GOLD = "MI_Ghisa", "MI_Cromo", "MI_Tornito"
RUBBER, SEA, RUST = "MI_Gomma", "MI_SmaltoPetrolio", "MI_LaccaRame"
WOOD, SKIN, WHITE = "MI_NoceLeggio", "MI_PelleLeggio", "MI_Tampografia"
GLASS = "MI_Opale"


def plate(m, slot, x,y,z, w,d,h, r=0, roll=0, tilt=0):
    steps = 12 if w>26 else (6 if w>2.3 else 3)
    m.box(slot,(x,y,z),(w,d,h),r,roll,steps,(0,0,tilt))


def turn(m, slot, x,y, sections, count=36):
    m.tube(slot,[(x,y,z,r) for z,r in sections],count)


def screw(m,x,y,h,r=.34,side=1,slot=STEEL):
    # La corona avvolge un incavo a brugola. Il fondo rimane in ombra.
    m.collar(IRON,(x,y,h),(0,0,1),r*1.35,r*.77,.09,28)
    turn(m,slot,x,y,[(h+side*r*z,r*k) for z,k in
                     ((-.19,.94),(.1,1.),(.24,.89),(.33,.66))],28)
    turn(m,RUBBER,x,y,[(h+side*r*.324,r*.416),(h+side*r*.339,r*.42)],6)


def bead(m,slot,width,depth,r,z,wire):
    path = []
    for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(17):
            a = (i+j/16)*pi/2
            path.append((sx*(width/2-r)+r*cos(a),sy*(depth/2-r)+r*sin(a),z,wire))
    # Raccordo sul tratto rettilineo, con lo stesso raggio in testa e in coda.
    m.tube(slot,path+[path[0]],8)


def panel(m):
    # Profilo del legno a spalla doppia con filetto in ottone sulla costa.
    plate(m,WOOD,0,0,4.104,61,43,1.818,2.95,.584)
    bead(m,IRON,61.,43.,2.95,4.016,.063)
    bead(m,GOLD,61.,43.,2.95,4.143,.047)
    plate(m,GOLD,0,0,4.997,59.86,41.83,.257,2.45,.117)
    plate(m,SEA,0,0,5.156,59.47,41.44,.365,2.34,.14)
    plate(m,SKIN,0,0,5.318,57.85,39.82,.164,1.86,.079)
    bead(m,IRON,57.92,39.89,1.898,5.321,.065)
    # Cucitura a punto sella inclinato, anche sui quattro raccordi.
    for sign in (-1,1):
        for i in range(114):
            x = (i-56.5)*.466
            m.rod(WHITE,(x-.156,sign*19.393,5.396),(x+.153,sign*19.431,5.406),.022,5)
        for i in range(75):
            y=(i-37)*.47
            m.rod(WHITE,(sign*28.415,y-.16,5.394),(sign*28.455,y+.157,5.401),.022,5)
        for other in (-1,1):
            for i in range(6):
                a = .063+i*pi/12
                m.rod(WHITE,(sign*(26.9+1.52*cos(a)),other*(17.89+1.52*sin(a)),5.399),
                      (sign*(26.9+1.54*cos(a+.182)),other*(17.89+1.54*sin(a+.182)),5.402),.022,5)
    for x in (-26.68,26.68):
        for y in (-15.46,16.35):
            m.collar(GOLD,(x,y,5.421),(0,0,1),.794,.46,.102,40)
            screw(m,x,y,5.466,.463)
            screw(m,x,y,3.179,.327,-1,GOLD)
    # La battuta è rivestita sul lato che riceve il taglio dei fogli.
    plate(m,IRON,0,-19.5,7.19,58.,2.5,4.43,1.014,.46)
    plate(m,SKIN,0,-18.281,7.22,55.8,.153,3.76,.062,.032)
    plate(m,GOLD,0,-19.5,9.359,57.74,2.338,.193,1.082,.071)
    plate(m,WOOD,0,-19.5,9.591,57.45,2.156,.51,1.005,.217)
    plate(m,SEA,0,-19.5,9.852,6.35,1.77,.138,.81,.062)
    for sign in (-1,1):
        for y in (-19.33,-19.68):
            plate(m,GOLD,sign*15.3,y,9.847,23.54,.063,.029,.03)
        for u in (3.03,27.56):
            turn(m,GOLD,sign*u,-19.5,[(9.824,.14),(9.878,.116)],18)
    for i, size in enumerate((.31,.67,1.17,.71,1.04,.61,.32)):
        plate(m,GOLD,(i-3)*.505,-19.5,9.947,.22,size,.082,.101,.034)
    # Il segno della sala si legge anche dal lato del microfono.
    plate(m,GOLD,0,15.77,3.166,10.64,3.908,.154,.72,.066)
    plate(m,SEA,0,15.77,3.068,10.28,3.56,.082,.57,.036)
    for i, size in enumerate((.31,.67,1.17,.71,1.04,.61,.32)):
        plate(m,GOLD,(i-3)*.708,15.77,3.017,.362,size*1.82,.063,.174,.02)
    for sign in (-1,1):
        screw(m,sign*4.292,15.77,3.03,.22,-1,GOLD)
        for j in range(3):
            plate(m,GOLD,sign*3.23,15.77+(j-1)*.31,3.015,1.1-.29*abs(j-1),.099,.042,.04)


def bearings(m):
    # Perno sullo stelo, con mezzo millimetro di luce alle boccole.
    for sign in (-1,1):
        x = sign*9.6
        m.collar(IRON,(x,0,0),(1,0,0),3.12,1.94,4.56,64)
        for side in (-1,1):
            m.collar(GOLD,(x+side*2.293,0,0),(1,0,0),2.946,1.932,.154,56)
            m.collar(SEA,(x+side*1.89,0,0),(1,0,0),3.17,3.03,.294,56)
        plate(m,RUBBER,x,0,3.124,5.54,25.61,.273,1.718,.111)
        plate(m,IRON,x,0,2.753,5.15,25.12,.84,1.672,.356)
        for side in (-1,1):
            for v in (-1,1):
                # Due nervature raccordano ogni lato alla piastra.
                path = [(x+v*1.854,side*y,z,r) for y,z,r in
                        ((1.38,-1.92,.309),(2.871,-.62,.354),(3.796,.652,.342),
                         (4.842,1.55,.309),(7.667,2.46,.278))]
                m.tube(IRON,path,12)
            y = side*10.183
            m.collar(GOLD,(x,y,2.303),(0,0,1),.842,.373,.192,32)
            screw(m,x,y,2.182,.458,-1)
            plate(m,SEA,x,side*6.92,2.322,1.89,3.89,.104,.757,.045)
            for i in range(4):
                plate(m,IRON,x,side*(6.157+i*.521),2.255,1.15,.201,.102,.09,.04)
    # Il foro della cerniera coincide con quello delle pinze mobili.
    y0,z0 = HINGE
    for x in (-11,11):
        m.rod(STEEL,(x-3.54,y0,z0),(x+3.54,y0,z0),.237,32)
        plate(m,IRON,x,13.823,5.589,6.53,1.53,.486,.534,.207)
        plate(m,SEA,x,13.881,5.841,4.274,.833,.099,.399,.034)
        for s in (-1,1):
            a = x+s*2.901
            plate(m,IRON,a,12.891,5.831,.764,1.963,.906,.315,.203)
            m.collar(IRON,(a,y0,z0),(1,0,0),.542,.242,.844,36)
            m.collar(GOLD,(x+s*3.343,y0,z0),(1,0,0),.47,.226,.221,32)
            m.rod(STEEL,(x+s*3.4,y0,z0),(x+s*3.67,y0,z0),.313,8)
            m.rod(RUBBER,(x+s*3.654,y0,z0),(x+s*3.681,y0,z0),.154,6)
            screw(m,x+s*2.587,13.868,5.842,.273,1,GOLD)
    # I ritegni lavorano sulle cartelle, fuori dalla traiettoria delle pagine.
    for s,y in ((-1,6),(1,-3)):
        plate(m,IRON,s*22.688,y,5.446,1.116,4.31,.183,.47,.074)
        plate(m,GOLD,s*22.453,y,5.567,1.314,3.907,.14,.476,.053)
        plate(m,SEA,s*22.503,y,5.638,.701,2.248,.118,.313,.048)
        for j in (-1,1):
            turn(m,STEEL,s*22.553,y+1.516*j,[(5.613,.213),(5.683,.178)],20)

def cursor(m):
    # Cursore con asta in acciaio, fermi di fine corsa e nonio sul lato sinistro.
    x,y = -25.49,-6.27
    plate(m,IRON,x-.599,0,5.439,4.474,27.861,.157,.96,.073)
    plate(m,SEA,x-.599,0,5.53,4.262,27.532,.136,.91,.061)
    m.rod(STEEL,(x,-12.756,6.11),(x,12.756,6.11),.219,28)
    for k in (-1,1):
        plate(m,WOOD,x,k*12.704,5.935,2.526,1.66,1.044,.627,.273)
        m.collar(GOLD,(x,k*11.839,6.11),(0,1,0),.398,.217,.34,28)
        screw(m,x,k*12.73,6.44,.351,1,GOLD)
        for t in range(5):
            m.collar(IRON,(x,k*(11.49-t*.117),6.11),(0,1,0),.266,.215,.055,20)
    for i in range(-23,24):
        w = (1.143 if i%5==0 else .719 if i%2==0 else .426)
        plate(m,WHITE if i%5 else GOLD,-27.72+w*.5,i*.503,5.603,w,.06,.025,.022)
    plate(m,RUBBER,x,y,6.071,2.608,2.889,1.123,.733,.417)
    plate(m,SEA,x,y,6.523,2.399,2.602,.596,.711,.278)
    for side in (-1,1):
        m.collar(GOLD,(x,y+side*1.41,6.11),(0,1,0),.449,.23,.309,28)
    m.loft(GOLD,[[(u,y+v,z) for u,v in
            ((-25.49,-.511),(-22.556,-.511),(-21.754,0),(-22.556,.511),(-25.49,.511))]
                 for z in (5.904,6.105)],False)
    plate(m,RUST,-23.587,y,6.114,2.609,.104,.03,.046)
    turn(m,GOLD,x,y,[(6.71,.827),(6.81,.934),(7.086,.934),(7.163,.856)])
    for i in range(36):
        a=i*tau/36
        turn(m,GOLD,x+.929*cos(a),y+.929*sin(a),[(6.83,.042),(7.064,.042)],7)
    turn(m,IRON,x,y,[(7.151,.607),(7.199,.548)])
    plate(m,WHITE,x+.281,y,7.201,.471,.106,.022,.048)


def pencil(m):
    # Rigola e due clip in ottone ripiegate con ricciolo di invito.
    x,z = 25.329,6.014
    plate(m,IRON,x,-3.124,5.456,2.95,19.96,.21,1.16,.101)
    plate(m,WOOD,x,-3.124,5.593,2.711,19.739,.208,1.186,.088)
    for s in (-1,1):
        plate(m,GOLD,x+s*.882,-3.124,5.776,.338,18.212,.46,.159,.124)
    for y in (-7.854,.307):
        for s in (-1,1):
            plate(m,SEA,x+s*.922,y,5.817,.732,.83,.538,.271,.111)
            screw(m,x+s*1.035,y,6.061,.167)
            path = []
            for j in range(16):
                a = j/15*2.11-.406
                dx = .585*cos(a)+.082
                if j>=12:
                    dx = .585*cos(12/15*2.11-.406)+.082+.017*(j-12)**2
                path.append((x+s*dx,y,z+.57*sin(a)+max(0,j-12)*.038,.066))
            m.tube(GOLD,path,8)
    # Il fusto esagonale termina in sei archi di lacca irregolari, tagliati dal temperino.
    def shaft(slot,sections,n=48):
        m.tube(slot,[(x,y,z,r) for y,r in sections],n)
    for i in range(6):
        a = i*tau/6
        b = a+tau/6
        for j in range(6):
            def point(step,h):
                t = step/6
                dx = .397*((1-t)*cos(a)+t*cos(b))
                dz = .397*((1-t)*sin(a)+t*sin(b))
                return (x+dx,h if h is not None else 3.04+.336*sin(t*pi)+.064*cos(a),z+dz)
            # L'ordine di avvolgimento segue l'asse Y.
            first = len(m.vertices)
            for k in (j,j+1):
                dx,_,dz = point(k,None)
                m.vertices.extend(Vector(v) for v in
                                  (point(k,-10.07),point(k,None),(x+.293*(dx-x),4.969,z+.293*(dz-z))))
            m.face((first,first+1,first+4,first+3), SEA if i%2 else RUST)
            m.face((first+1,first+2,first+5,first+4),"MI_Cedro")
    shaft("MI_Grafite",[(4.951,.117),(5.329,.064),(5.521,.024)],18)
    shaft(STEEL,[(-11.21,.38),(-11.163,.437),(-10.,.437),(-9.958,.4)])
    for j in (0,1,2,6,7,8):
        y = -11.113+j*.126
        shaft(GOLD,[(y,.426),(y+.032,.464),(y+.076,.458),(y+.092,.426)])
    shaft("MI_GommaRosa",[(-11.993,.278),(-11.946,.362),(-11.858,.394),(-11.13,.394)],30)
    for j in range(16):
        a = j*tau/16
        m.rod(IRON,(x+.436*cos(a),-10.681,z+.436*sin(a)),
              (x+.436*cos(a),-10.369,z+.436*sin(a)),.015,6)
    for y in (-9.64,-9.41):
        m.tube(GOLD,[(x,y,z,.405),(x,y+.082,z,.405)],6,smooth=False)
    # Doratura HB sulla faccia superiore.
    for pattern,y in ((("101","101","111","101","101"),-6.948),
                      (("110","101","110","101","110"),-6.609)):
        for row,bits in enumerate(pattern):
            for col,bit in enumerate(bits):
                if bit=="1":
                    plate(m,GOLD,x+(row-2)*.064,y+col*.067,z+.344,.066,.069,.009)


def reading_light(m):
    # Colli piegati e passacavi. Il vano batterie si apre dal retro del piano.
    for s in (-1,1):
        x=s*12.
        turn(m,IRON,x,18.65,[(5.304,1.27),(5.452,1.31),(5.646,1.222),(5.767,.985)])
        m.tube(IRON,[(x,y,z,.571) for y,z in
                     ((18.65,5.64),(18.65,8.48),(18.628,8.894),(18.54,9.276),
                      (18.384,9.678),(18.167,10.025),(17.921,10.322),(17.365,10.729))],24)
        for i in range(4):
            h = 5.766+i*.167
            m.collar(GOLD if i==0 else SEA,(x,18.65,h),(0,0,1),.967-i*.087,.555,.183,32)
        m.collar(GOLD,(x,18.65,7.883),(0,0,1),.655,.51,.167,32)
        for j in range(9):
            m.collar(RUBBER,(x,18.65,6.409+j*.148),(0,0,1),.638,.531,.095,28)
    plate(m,IRON,0,17.386,11.02,29.,3.842,2.589,1.666,.894)
    plate(m,GOLD,0,17.366,11.386,29.046,3.892,.129,1.75,.058)
    plate(m,SEA,0,17.35,11.863,28.943,3.849,1.213,1.687,.545)
    plate(m,WOOD,0,17.351,12.451,27.774,2.882,.232,1.362,.094)
    # L'aletta scherma i LED. Dal basso si vede la finestra in opale.
    plate(m,GOLD,0,16.815,9.784,26.723,2.286,.379,.907,.161)
    plate(m,GLASS,0,16.795,9.58,26.338,2.028,.304,.881,.134)
    plate(m,IRON,0,15.662,10.114,25.994,.382,1.265,.188,.139)
    plate(m,GOLD,0,15.454,10.456,25.319,.094,.1,.041,.025)
    # Alette di raffreddamento, due viti e un interruttore a bilanciere.
    plate(m,RUBBER,0,17.323,12.552,12.951,1.935,.126,.812,.058)
    for j in range(27):
        plate(m,IRON,(j-13)*.441,17.323,12.653,.257,1.643-.22*(abs(j-13)/13)**8,.241,.124,.092)
    for s in (-1,1):
        screw(m,s*7.086,17.341,12.589,.249,1,GOLD)
        turn(m,IRON,s*13.006,17.349,[(12.546,.346),(12.641,.321)],32)
        plate(m,STEEL,s*13.006,17.349,12.646,.447,.072,.036,.034)
    plate(m,IRON,-9.961,17.35,12.629,3.365,1.715,.273,.568,.122)
    m.box(RUST,(-9.671,17.35,12.818),(2.194,1.324,.424),.309,.149,6,(0,8,0))
    m.rod(GLASS,(-11.212,17.35,12.737),(-11.212,17.35,12.826),.235,24)
    m.box(WHITE,(-10.177,17.35,13.101),(.09,.499,.021),.031,0,4,(0,8,0))
    # Manopola scanalata con indice rosso e scala a due lunghezze.
    x,y = 9.935,17.348
    turn(m,IRON,x,y,[(12.543,1.407),(12.624,1.412),(12.693,1.336)],64)
    for j in range(21):
        a = radians(-49+j*13.9)
        b = 1.053 if j%5==0 else 1.167
        m.rod(WHITE if j%5 else GOLD,(x+b*cos(a),y+b*sin(a),12.691),
              (x+1.316*cos(a),y+1.316*sin(a),12.691),.037,7)
    turn(m,GOLD,x,y,[(12.669,.973),(12.762,1.003),(13.22,.977),(13.269,.897)],56)
    for i in range(44):
        a=tau*i/44
        turn(m,GOLD,x+.982*cos(a),y+.982*sin(a),[(12.794,.049),(13.201,.049)],7)
    turn(m,SEA,x,y,[(13.239,.794),(13.29,.706)])
    m.rod(RUST,(x+.213,y+.346,13.314),(x+.457,y+.746,13.303),.066,10)
    # Coperchio del vano con nervature per il pollice e presa di ricarica.
    plate(m,IRON,0,-15.217,3.136,15.419,5.768,.252,.807,.114)
    plate(m,SEA,0,-15.217,2.974,14.864,5.236,.221,.657,.1)
    for s in (-1,1):
        screw(m,s*6.625,-15.217,2.831,.236,-1)
    for i in range(7):
        plate(m,IRON,3.777+.249*i,-15.217,2.844,.131,2.127,.074,.061,.029)
    plate(m,STEEL,-4.341,-15.217,2.852,1.463,.763,.128,.323,.061)
    plate(m,RUBBER,-4.341,-15.217,2.769,1.147,.513,.129,.232,.053)
    plate(m,IRON,-4.341,-15.217,2.69,.794,.137,.063,.062,.025)


def build(name):
    m = Model()
    panel(m)
    bearings(m)
    cursor(m)
    pencil(m)
    reading_light(m)
    m.vertices = [Vector(local(*p)) for p in m.vertices]
    reserves(m)
    # I convessi restano distinti, compresi quelli del diffusore e delle due spalle.
    hulls = [rect((0,0,4.31),(60.86,42.89,2.27)),
             rect((0,-19.5,7.59),(58,2.5,4.46)),
             rect((0,17.36,11.04),(29,4,3.08))]
    for side in (-1,1):
        hulls.append(rect((side*9.6,0,2.82),(4.8,24.7,1.25)))
        hulls.append(rect((side*12,18.87,7.67),(1.48,1.94,4.75)))
    return finish(m,name,hulls,165000)


if __name__=="__main__":
    export_lectern(__file__,build)
