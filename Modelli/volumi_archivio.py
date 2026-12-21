"""Copioni rilegati, raccoglitori, scatole telate e custodie dei nastri."""

from math import cos,sin,tau
from mathutils.geometry import tessellate_polygon

from archivio import CLOTH
from catalogo_archivio import BOOKS
from regia import DARK, GOLD, PAPER, STEEL, TEAL, FRONT


def eyelet(m,slot,x,y,z,w,h):
    """Il foro di presa attraversa cartone e tela. La ghiera ne copre il risvolto."""
    caps=[[],[]]
    def sidewall(rings):
        n=len(rings[0])
        a=len(m.vertices)
        m.loft(slot,rings)
        for k,b in enumerate((a,len(m.vertices)-n)):
            caps[k].append(list(range(b,b+n)))
        del m.faces[-2:],m.surface[-2:]
    def rim(d,inset):
        for j,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for i in range(6):
                a=tau*(j+i/5)/4
                yield (x+sx*(w/2-.395)+(.395-inset)*cos(a),y+d,
                       z+h/2+sz*(h/2-.395)+(.395-inset)*sin(a))
    sidewall([list(rim(d,r)) for d,r in
              ((.633,.102),(.486,0),(.241,0),(.063,.075),(0,.224))])
    sidewall([[(x+1.219*cos(a),y+d,z+5.25-1.219*sin(a))
               for a in (k*tau/44 for k in range(44))] for d in (.633,0)])
    for front,loops in enumerate(caps):
        indices=[i for ring in loops for i in ring]
        for tri in tessellate_polygon([[m.vertices[j] for j in ring] for ring in loops]):
            a,b,c=(indices[j] for j in tri)
            p,q,r=(m.vertices[j] for j in (a,b,c))
            if ((q-p).cross(r-p).y<0)!=bool(front):
                b,c=c,b
            m.face((a,b,c),slot)
    p=(x,y-.011,z+5.25)
    m.collar(STEEL,p,(0,1,0),1.481,1.128,.162,44)
    m.collar(GOLD,(x,y-.097,z+5.25),(0,1,0),1.319,1.199,.045,44)
    m.collar(STEEL,(x,y+.39,z+5.25),(0,1,0),1.205,1.123,.832,44)
    m.rod(DARK,(x,y+.929,z+5.25),(x,y+1.058,z+5.25),1.382,36)


def binder(m,i,x,y,z):
    # Dorso, piatti e rinforzi indipendenti. Raccoglitore A4 da 81 × 318 × 285 mm.
    w,h=8.1,31.8
    slot=CLOTH[(3,0,0,1,3,1,4,0,5,3)[i]]
    eyelet(m,slot,x,y,z,w,h)
    for sign in (-1,1):
        a=x+sign*(w/2-.167)
        m.box(slot,(a,y+14.484,z+h/2),(.334,28.024,h),.142,.091,3)
        m.box(STEEL,(a,y+14.546,z+.214),(.375,27.977,.428),.112,.049,2)
        m.box(DARK,(x+sign*3.539,y+.021,z+16.051),(.081,30.744,.103),.039,steps=2,rotation=FRONT)
        for b in (8.42,16.42):
            m.rod(STEEL,(a,y+b,z+2.25),(a+sign*.199,y+b,z+2.25),.184,14)
    # Carta pressata con separatori sfalsati e linguette di colore.
    for j in range(5):
        a=x-2.427+j*1.204
        dx=.061*sin(1.256*(i+j))
        m.box(PAPER,(a,y+15.937+dx,z+15.802),(1.142,21.445,29.578+dx),.088,.041,2)
        if j<4:
            m.box(CLOTH[(i+j)%6],(a+.612,y+15.784,z+15.717),(.081,22.377,29.934),.032,steps=2)
            m.box(CLOTH[(i+j)%6],(a+.614,y+10.946+j*4.043,z+30.937),(.092,3.719,.727),.037,steps=2)
    # Base della leva e due anelli in acciaio fra il dorso e il margine dei fogli.
    m.box(STEEL,(x-3.602,y+3.89,z+15.777),(.321,4.848,13.858),.138,.061,4)
    for h1 in (11.788,19.788):
        m.tube(STEEL,[(x+dx,y+dy,z+h1,.161) for dx,dy in (
            (-3.601,4.086),(-3.321,2.939),(-2.831,2.183),(-1.997,1.873),
            (1.884,1.873),(2.683,2.222),(3.133,3.257),(3.12,5.63))],10)
        m.rod(GOLD,(x-3.763,y+2.873,z+h1),(x-3.272,y+2.873,z+h1),.341,16)
    m.rod(STEEL,(x-3.51,y+3.411,z+15.218),(x-1.947,y+3.482,z+21.877),.181,12)
    m.box(DARK,(x-1.915,y+3.482,z+21.88),(1.428,1.572,1.383),.512,.282,4)
    for height in (.291,31.495):
        m.box(STEEL,(x,y+.137,z+height),(7.996,.523,.506),.234,.091,3)
    m.box(DARK,(x,y-.021,z+19.21),(6.592,15.552,.156),.382,.056,4,FRONT)
    m.box(STEEL,(x,y-.098,z+19.21),(6.394,15.395,.092),.311,.038,4,FRONT)
    m.label('file'+str(i),x,y-.154,z+19.21,6.12,15.025)
    for dx in (-2.34,2.34):
        for h in (9.365,29.185):
            m.rod(GOLD,(x+dx,y+.022,z+h),(x+dx,y-.067,z+h),.198,18)
            m.rod(DARK,(x+dx,y-.063,z+h),(x+dx,y-.076,z+h),.084,14)
    m.box(GOLD,(x,y-.007,z+1.668),(6.15,.122,.062),.052,steps=2,rotation=FRONT)


def book(m,i,x,y,z,w,h,d,flat=False):
    first=len(m.vertices)
    slot=CLOTH[BOOKS[i][1]]
    # Due piatti in tela, risguardi e dorso bombato.
    for s in (-1,1):
        a=x+s*(w/2-.121)
        m.box(slot,(a,y+d/2+.198,z+h/2),(.242,d-.396,h),.11,.069,3)
        m.box(CLOTH[4],(a-s*.147,y+d/2+.208,z+h/2),(.064,d-.734,h-.183),.027,steps=2)
    m.box(slot,(x,y+.471,z+h/2),(w-.019,.928,h),.425,.139,5)
    def crown(u):
        return .105*(u/(.5*w))**2
    for v in m.vertices[first:]:
        if v.y<y+.5:
            v.y+=crown(v.x-x)
    m.box(PAPER,(x,y+d/2+.373,z+h/2),(w-.648,d-1.344,h-.579),.193,.137,4)
    for k in range(7):
        a=x+(w-.891)*(k/6-.5)
        m.box(CLOTH[4],(a,y+d/2+.46,z+h-.291),(.026,d-1.811,.027))
        m.box(CLOTH[4],(a,y+d-.298,z+h/2),(.032,.026,h-.931))
    # Capitello bicolore con segnalibro su alcuni esemplari.
    for j in range(9):
        a=x+(w-.8)*(j-4)/8
        m.rod(GOLD if j%2 else slot,(a,y+.962,z+h-.339),(a,y+1.167,z+h-.339),.119,8)
    if i%3==1:
        m.box(CLOTH[1],(x+.378,y+4.828,z+h-.235),(.724,7.383,.114),.096,.039,3)
    for b in (1.304,1.738,h-1.306,h-1.728):
        m.box(GOLD,(x,y+.211,z+b),(w-.157,.494,.098),.232,.039,3)
    # Il titolo stampato segue la curvatura del dorso.
    start=len(m.vertices)
    m.label('book'+str(i),x,y-.013,z+h*.5,w-.824,h-4.348,.054)
    for v in m.vertices[start:]:
        v.y+=crown(v.x-x)
    if flat:
        for v in m.vertices[first:]:
            v.x,v.z=x+h/2-(v.z-z),z+w/2+(v.x-x)


def carton(m,i,x,y,z):
    slot=CLOTH[(0,1,3,5)[i]]
    m.box(slot,(x,y+12.971,z+4.783),(31.259,25.681,9.566),.361,.183,5)
    for h in (.245,7.146):
        m.box(PAPER,(x,y+12.971,z+h),(31.35,25.773,.394),.46,.079,4)
    m.box(slot,(x,y+13,z+8.681),(31.5,26,2.638),.393,.184,5)
    for h in (7.534,9.788):
        m.box(PAPER,(x,y+13,z+h),(31.529,26.037,.338),.431,.065,4)
    for s in (-1,1):
        a=x+s*15.274
        m.box(PAPER,(a,y+.155,z+3.696),(.317,.144,7.203),.064,.043,3)
        m.box(PAPER,(a,y+13,z+9.986),(.314,25.766,.052),.128,.016,3)
    m.box(GOLD,(x,y+.041,z+3.922),(14.243,4.592,.29),.493,.1,5,FRONT)
    m.box(DARK,(x,y-.109,z+3.922),(12.48,4.1,.143),.239,.054,3,FRONT)
    m.label('case'+str(i),x,y-.194,z+3.922,11.917,3.776)
    for sign in (-1,1):
        a=x+sign*6.643
        m.rod(GOLD,(a,y-.074,z+3.92),(a,y-.187,z+3.92),.237,20)
        m.rod(DARK,(a,y-.173,z+3.92),(a,y-.199,z+3.92),.108,6)
    m.box(slot,(x,y-.026,z+6.938),(1.91,1.39,.257),.295,.093,4,FRONT)
    m.rod(GOLD,(x,y-.146,z+6.843),(x,y-.241,z+6.843),.252,20)


def sleeve(m,i,x,y,z,face=False):
    # Custodie a conchiglia da 28,7 cm, dorso rivolto verso il corridoio o in mostra.
    slot=CLOTH[(3,1,0,2,0,3)[i%6]]
    w,d,h=(28.7,4.28,28.7) if face else (4.28,28.7,28.7)
    if face:
        for offset in (.179,d-.179):
            m.box(slot,(x,y+offset,z+h/2),(w,h,.358),.389,.107,5,FRONT)
        m.box(CLOTH[4],(x,y+d/2,z+h/2),(w-.478,d-.61,h-.541),.387,.128,3)
        m.label('art'+str(i),x,y-.013,z+h/2,28.157,28.157,.054)
        # Tela ripiegata di lato e filetto del piatto.
        m.box(slot,(x-w/2+.114,y+d/2,z+h/2),(.228,d-.327,h-.241),.106,.037,3)
        for s in (-1,1):
            m.box(GOLD,(x+s*(w/2-.166),y-.003,z+h/2),(.068,.063,h-.476),.029,steps=2)
        # Piedi e cavalletti sul retro della custodia.
        for s in (-1,1):
            a=x+s*9.68
            m.box(DARK,(a,y+7.128,z+.33),(.662,5.846,.66),.257,.13,4)
            m.tube(GOLD,[(a,y+b,z+c,.224) for b,c in
                   ((9.67,.51),(9.624,1.648),(5.67,15.462),(4.663,16.689),(4.509,16.875))],14)
        return
    m.box(CLOTH[4],(x,y+d*.5,z+h/2),(w-.51,d-.341,h-.382),.419,.128,3)
    for s in (-1,1):
        m.box(slot,(x+s*(w/2-.15),y+d*.5,z+h/2),(.3,d,h),.139,.061,3)
    m.box(slot,(x,y+.411,z+h/2),(w,.822,h),.373,.088,5)
    m.label('tape'+str(i),x,y-.014,z+h/2,3.638,h-.809,.049)
    for h1 in (.278,h-.278):
        m.box(GOLD,(x,y-.008,z+h1),(w-.752,.083,.05),.038,steps=2,rotation=FRONT)


def end(m,x,y,z,h,side):
    # Fermalibri in lamiera piegata con pattino ripiegato dalla parte esterna.
    m.box(TEAL,(x,y+8,z+h/2),(.447,16,h),.222,.141,5)
    m.box(GOLD,(x,y+.119,z+h/2),(.496,.394,h-.44),.187,.083,4)
    m.box(TEAL,(x+1.546*side,y+8,z+.218),(3.531,16,.436),.993,.186,5)
    for i in range(4):
        m.rod(GOLD,(x+side*.213,y+2.514+i*3.264,z+h-3.86),
              (x+side*.286,y+2.514+i*3.264,z+h-3.86),.435,24)


def scripts(m):
    z=44.5
    for i in range(5):
        binder(m,i,-57.946+i*8.224,-16.356+(0,.216,.04,-.535,-.38)[i],z)
    carton(m,0,-3.499,-15.685,z)
    carton(m,1,-3.937,-15.178,z+10.012)
    book(m,16,-3.663,-13.216,z+20.024,3.514,28.049,20.23,True)
    book(m,17,-4.931,-14.659,z+23.538,3.02,25.193,17.521,True)
    # Due quaderni flessibili con risvolto in carta e fermaglio brunito.
    for j in range(2):
        a,b,h=-4.05+j*.763,-5.578+j*.654,z+26.58+j*1.127
        m.box(PAPER,(a,b,h+.531),(21.529,15.383,.903),.289,.095,4)
        for delta in (.055,1.018):
            m.box(CLOTH[5 if j==0 else 3],(a,b,h+delta),(21.871,15.635,.112),.338,.042,4)
        for k in range(8):
            u=a-9.172+2.189*k
            m.collar(GOLD,(u,b-7.681,h+.55),(1,0,0),.571,.496,.126,18)
        m.box(CLOTH[1 if j==0 else 2],(a+7.771,b,h+1.069),(.783,15.564,.085),.272,.032,5)
        m.box(CLOTH[1 if j==0 else 2],(a+7.771,b-7.808,h+.566),(.772,.084,1.07),.038,.017,3)
        m.box(PAPER,(a-1.187,b-.116,h+1.072),(9.338,5.029,.056),.313,.018,4)
        for k in range(3):
            m.box(TEAL,(a-1.188,b+.897-k*.901,h+1.103),(7.077,.059,.022),.027,steps=2)
    x=14.078
    for i,w in enumerate((4.181,5.2,3.517,4.651,4.182,5.12,3.59,4.676,4.118)):
        book(m,i,x+w/2,-14.269+.919*sin(i*1.65),z,w,(27,29,25.3,28.1,25.2,30,27,30.5,26.7)[i],21.883+sin(i))
        x+=w+.179
    end(m,x+.313,-13.822,z,18.188,1)


def sound(m):
    for i in range(3):
        sleeve(m,i,-59.819+4.433*i,-16.382+.288*i,81.5)
    sleeve(m,0,-33.538,-14.736,81.5,True)
    for i in range(2):
        sleeve(m,3+i,-16.451+4.494*i,-15.426-.549*i,81.5)
    end(m,-9.41,-14.439,81.5,18.55,1)


def takes(m):
    z=118.5
    for i in range(5):
        binder(m,i+5,-10.738+8.303*i,-16.174+.449*sin(i*2.888),z)
    x=27.54
    for i,w in enumerate((3.341,3.432,4.581,3.956,3.158,4.112,3.432)):
        book(m,i+9,x+w/2,-15.295+.468*cos(i*1.759),z,w,(26,26.3,29,28,25,24.3,27)[i],19.6+i*.613)
        x+=w+.154
    end(m,x+.342,-14.595,z,20.093,1)


def originals(m):
    z=155.5
    sleeve(m,1,30.614,-14.234,z,True)
    for i in range(4):
        sleeve(m,i+5,47.42+i*4.386,-15.616+.512*cos(i*1.941),z)
