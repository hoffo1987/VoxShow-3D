"""Banco di mescita a penisola. Rivestimento curvo e poggiapiedi."""

from math import sin, cos, pi, degrees, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bar import (Bar, export_static, NUT, OAK, TEAL, DARK, BLACK, GOLD, IVORY, GLOW,
                 SILVER, HONEY, PAPER, RED, FELT)
from SM_Spuma import AMBER, GREEN, beverage, finish_drinks
from loose import mark

PULP, PEEL = 'MI_Costa', 'MI_FibraSecca'


def path(inset):
    # Il raggio è continuo fra il naso della penisola e il ritorno a destra.
    points=[]
    for i in range(17):
        t=-pi/2+i*pi/32
        points.append((305+(43-inset)*cos(t),279+(43-inset)*sin(t)))
    points.extend([(348-inset,396),(274+inset,396)])
    for i in range(9):
        t=-pi*i/16
        points.append((264+(10+inset)*cos(t),320+(10+inset)*sin(t)))
    for i in range(25):
        t=pi/2+i*pi/24
        points.append((-10+(37-inset)*cos(t),273+(37-inset)*sin(t)))
    return points


def trim(m,slot,profile):
    m.loft(slot,[[(x,y,z) for x,y in path(inset)] for z,inset in profile])


def reeding(m):
    # Listelli scanalati posati sulla tangente di ciascuna curva.
    positions=[]
    for k in range(65):
        positions.append((-10+(k+.5)*315/65,243,0))
    for k in range(19):
        a=(k+.5)*pi/38
        positions.append((-10-30*sin(a),273-30*cos(a),-degrees(a)))
    for k in range(12):
        a=(k+.5)*pi/24
        positions.append((305+36*sin(a),279-36*cos(a),degrees(a)))
    for k in range(23):
        positions.append((341,281.5+k*4.92,90))
    for i,(x,y,a) in enumerate(positions):
        # Listelli in noce su fondo in smalto.
        slot=OAK if i%15 in (6,7,8) else NUT
        m.box(slot,(x,y,54),(4.1,3.8,73.6),1.78,.41,3,(0,0,a))
        # Il profilo di ogni fascio è chiuso con una costa di smalto e
        # due bicchieri d'ottone, distanziati dal bordo in pietra.
        if i%15 in (5,9):
            u,v=x+1.66*sin(a*pi/180),y-1.66*cos(a*pi/180)
            m.post(TEAL,u,v,[(19,1.58),(89.1,1.58)],12)
            for h in (20,88):
                m.post(GOLD,u,v,[(h-1,1.71),(h+1,1.71)],12)
        elif i%15==7:
            u,v=x+1.81*sin(a*pi/180),y-1.81*cos(a*pi/180)
            m.post(GOLD,u,v,[(19,.49),(89,.49)],8)


def rail(m):
    # Poggiapiedi in tubo curvato su staffe di ottone.
    curve=[(x,229,22) for x in (-5,65,136,208,296)]
    for j in range(1,13):
        t=pi*j/24
        curve.append((296+55*sin(t),284-55*cos(t),22))
    curve.extend([(351,334,22),(351,389,22)])
    m.pipe(GOLD,2.14,curve,16)
    for x in (-5,65,136,208,296):
        m.wheel(DARK,x,246,22,4.52,5.87)
        m.wheel(GOLD,x,241,22,3.71,2.37)
        m.wheel(GOLD,x,239,22,1.56,10.43)
        m.rod(DARK,(x-1.11,229,22),(x+1.11,229,22),2.44,14)
    for y in (297,381):
        m.rod(GOLD,(340,y,22),(351,y,22),1.54)
        m.rod(DARK,(342,y,22),(344,y,22),3.41)


def fixtures(m):
    # Il lato interno ospita i cassetti del banco e la griglia del frigo.
    for i in range(4):
        x=24.51+i*67
        m.front(DARK,x,303.14,54.1,65.41,66.11,2.61,1.61,.41)
        m.front(NUT,x,304.51,54.1,64.14,63.41,2.37,1.41,.4)
        m.front(TEAL,x,305.8,74.14,63.51,22.17,1.61,1.22,.31)
        for z in (73.41,54):
            for s in (-1,1):
                m.rod(GOLD,(x+14*s,305,z),(x+14*s,309,z),.94)
            m.rod(GOLD,(x-15,309,z),(x+15,309,z),1.21)
        if i in (0,3):
            m.front(DARK,x,305.51,34,53,16.3,1.21,1.71,.31)
            for k in range(6):
                m.front(SILVER,x,306.17,27.5+2.61*k,48,1.11,.76,.41,.13)
    # I finali del corrimano e gli innesti sul rettilineo.
    for x in (-5,65,136,208,296):
        for s in (-1,1):
            m.rod(DARK,(x+s*1.01,229,22),(x+s*2.14,229,22),2.37,16)
        m.rod(GOLD,(x-1.04,229,22),(x+1.04,229,22),2.59,16)
    m.rod(GOLD,(351,388,22),(351,390.13,22),2.51,16)
    for x in (11,102,192,282):
        for s in (-1,1):
            m.front(GOLD,x+6*s,235.94,101.26,.57,1.93,.36,.19)


def orange(m,r,slit):
    """Ruota di agrume con un taglio radiale per l'innesto sul bicchiere."""
    gap=.17 if slit else 0
    span=tau-2*gap
    start=-pi/2+gap
    # Albedo, buccia e risvolto sul retro in un solo solido.
    profile=[(.096,.89),(.886,.89),(.91,.855),(.958,.855),(1,.75),
             (1,.13),(.96,0),(.91,0),(.89,.035),(.096,.035)]
    n=56
    first=len(m.faces)
    sections=[]
    for i in range(n+int(slit)):
        a=start+span*i/n
        sections.append([(r*b*cos(a),r*b*sin(a),h) for b,h in profile])
    m.loft(PAPER,sections,closed=not slit)
    for i in range(n):
        k=first+i*len(profile)
        m.surface[k]=(PAPER,False)
        m.surface[k+2:k+7]=[(PEEL,True)]*5
        m.surface[k+8]=(PAPER,False)
    m.post(PAPER,0,0,[(.032,r*.129),(.91,r*.129)],14)
    # Spicchi convessi con bordo sottile di albedo lasciato in luce.
    for i in range(10):
        a=start+(i+.5)*span/10
        end=span/20-.019
        rings=[]
        for h,w in ((.846,.97),(.939,1),(.984,.947),(.995,.87)):
            rings.append([(r*b*cos(a+d),r*b*sin(a+d),h) for d,b in (
                (-.103,.14),(-end*w,.702),(-.83*end*w,.813*w),(-.42*end*w,.86*w),
                (0,.872*w),(.42*end*w,.86*w),(.83*end*w,.813*w),
                (end*w,.702),(.103,.14))])
        m.loft(PULP,rings)
        if slit:
            m.loft(PULP,[[(x,y,.93-h) for x,y,h in ring] for ring in reversed(rings)])
        for k in range(3):
            t=a+.136*(k-1)
            lo=.17+.061*cos(i+k)
            hi=.691+.068*cos(3*i-k)
            m.tube(HONEY,[(r*f*cos(t),r*f*sin(t),.993,b) for f,b in (
                (lo,.021),(.52,.073),(hi,.018))],6)
    for i in (0,4,7):
        a=start+(i+.57)*span/10
        m.tube(PAPER,[(r*f*cos(a),r*f*sin(a),1.01,b) for f,b in
                      ((.29,.032),(.36,.097),(.42,.067),(.463,.018))],8)


def straw(m,x,y,sign,color):
    # Cannuccia cava. Le spire di carta proseguono senza interruzioni sul retro.
    dx,dy,dz=-sign*2.7,2.77,11.38
    length=(dx**2+dy**2+dz**2)**.5
    width=(dx**2+dy**2)**.5
    ux,uy=-dy/width,dx/width
    vx,vy,vz=-dz*uy/length,dz*ux/length,width/length
    steps=54
    def circle(t,r):
        return [(x+dx*t+r*(ux*cos(a)+vx*sin(a)),y+dy*t+r*(uy*cos(a)+vy*sin(a)),
                 122.11+dz*t+r*vz*sin(a))
                for a in (i*tau/20+t*tau*4 for i in range(20))]
    first=len(m.faces)
    rings=[circle(i/steps,.39) for i in range(steps+1)]
    m.loft(PAPER,rings+[circle(1,.294),circle(0,.294)],closed=True)
    for i in range(steps):
        for j in range(8):
            m.surface[first+20*i+j]=(color,True)
    k=first+20*steps
    m.surface[k:k+20]=[(PAPER,False)]*20
    m.surface[k+20:k+40]=[(DARK,True)]*20


def highball(m,x,y,sign):
    glass=GREEN if sign<0 else AMBER
    # Sottobicchiere a doppio filetto e fondo spesso del bicchiere.
    m.post(PAPER,x,y,[(108.735,6.21),(108.851,6.44),(109.08,6.44),(109.18,6.3)],40)
    for radius in (5.66,6.06):
        m.wrap(TEAL,x,y,109.18,radius,radius-.16,.052,40)
    glass_start = len(m.vertices)
    sections=[]
    for h,r,k in ((109.64,2.64,0),(109.18,3.54,0),(109.18,4,0),(109.36,4.23,0),
                  (109.84,4.41,0),(110.4,4.28,0),(110.81,4.23,0),(111.42,4.18,.18),
                  (119.4,4.92,.17),(120.11,5.08,0),(121.44,5.16,0),(123.82,5.32,0),
                  (124.11,5.34,0),(124.23,5.28,0),(124.27,5.12,0),(124.23,5.02,0),
                  (124.11,4.96,0),(121.27,4.81,0),(111.23,3.73,0),(110.81,3.46,0)):
        sections.append([(x+b*cos(t),y+b*sin(t),h) for t in (tau*i/64 for i in range(64))
                         for b in [r+k*cos(16*t)]])
    m.loft(glass,sections)
    m.wrap(GOLD,x,y,110.41,4.34,4.19,.26,48)
    m.wrap(GOLD,x,y,120.48,5.17,4.96,.29,48)
    m.wrap(GOLD,x,y,123.53,5.35,5.18,.147,48)
    # Superficie a menisco, perlage presso il bordo e quattro cubetti.
    m.post(HONEY,x,y,[(110.71,3.66),(121.3,4.83),(123.04,4.93),
               (123.12,4.77),(122.94,4.43),(122.91,2.8)],48)
    for i in range(19):
        t=tau*i/19+.078*sin(i*3)
        b=.079+.109*cos(i)**2
        u,v=x+4.41*cos(t),y+4.41*sin(t)
        m.post(PAPER,u,v,[(122.9,b),(123.03,b*.89),(123.03+b*.53,b*.37)],8)
    for i in range(4):
        t=pi/2+(i+.5)*pi/2
        m.box(IVORY,(x+2.93*cos(t),y+2.47*sin(t),123.29+.14*cos(i)),
              (1.98,2.1,1.98),.59,.48,3,(11,-12,14+23*i))
    straw(m,x,y+1.6,sign,RED if sign<0 else TEAL)
    # La fenditura abbraccia il labbro. Le due facce della fetta sono lavorate.
    start=len(m.vertices)
    orange(m,3.36,True)
    a=.241*sign
    for v in m.vertices[start:]:
        radial=v.x+sign*5.15
        d=v.z-.465
        v.x,v.y,v.z=x+radial*cos(a)+d*sin(a),y+radial*sin(a)-d*cos(a),125.38+v.y
    return glass_start


def opener(m,x,y,z):
    # Levacapsule in acciaio con guancette e due rivetti.
    m.post(DARK,x+7.61,y,[(z,.87),(z+.38,.87)],16)
    m.wrap(SILVER,x,y,z+.38,2.04,1.52,.76,40)
    m.box(SILVER,(x+.83,y,z+.38),(1.13,2.81,.68),.31,.14)
    m.box(SILVER,(x+5.73,y,z+.41),(8.54,1.46,.63),.64,.18)
    m.box(TEAL,(x+7.37,y,z+.63),(9.9,1.92,1.26),.87,.39,4)
    for d in (3.61,11.01):
        m.post(GOLD,x+d,y,[(z+1.17,.31),(z+1.28,.31),(z+1.34,.22)],14)


def aperitif(m):
    # Il vassoio si apre verso chi entra. Sul lato corto restano le due prese.
    start=len(m.vertices)
    m.box(NUT,(-17,273,107.1),(44.4,31.4,2.2),8.43,.67,6)
    m.box(GOLD,(-17,273,108.1),(43.73,30.73,.61),8.09,.24,6)
    m.box(FELT,(-17,273,108.33),(42.41,29.41,.81),7.51,.31,6)
    for sign in (-1,1):
        x=-17+sign*20.85
        for y in (267,279):
            m.post(DARK,x,y,[(108.04,1.07),(108.93,1.07),(109.28,.73)],16)
            m.post(GOLD,x,y,[(109,.64),(111.62,.64)],16)
        # Unico profilo per tubolare, ghiere e impugnatura sagomata in noce.
        grip=[(266.4,.51,GOLD),(266.47,.66,GOLD),(268.19,.66,GOLD),
              (268.28,.97,GOLD),(268.59,.97,DARK),(268.71,.89,NUT),
              (270,.96,NUT),(273,1.03,NUT),(276,.96,NUT),(277.29,.89,DARK),
              (277.41,.97,GOLD),(277.72,.97,GOLD),(277.81,.66,GOLD),
              (279.53,.66,GOLD),(279.6,.51,GOLD)]
        face=len(m.faces)
        m.tube(GOLD,[(x,y,111.42,r) for y,r,_ in grip],20)
        for i,(_,_,slot) in enumerate(grip[:-1]):
            offset=face+20*i
            m.surface[offset:offset+20]=[(slot,True)]*20
    m.yaw(start,-17,273,-9)
    mark(m, start, "il vassoio delle bibite", "Wood", .64, "tray", surface=108.735)

    # Ogni elemento conserva l'orientamento del vassoio. Ghiaccio, agrume
    # sul bordo e cannuccia seguono il bicchiere, il sottobicchiere è libero.
    for sign in (-1,1):
        start = len(m.vertices)
        glass_start = highball(m,-17+sign*7.61,278.23,sign)
        m.yaw(start,-17,273,-9)
        mark(m, start, "il sottobicchiere", "Wood", .032, "cylinder",
             end=glass_start, surface=109.18, radius=6.36)
        mark(m, glass_start, "il bicchiere con ghiaccio", "Glass", .46, "cylinder",
             surface=124.27, radius=5.13)
        start = len(m.vertices)
        beverage(m,-17+sign*15,266.11,108.735,0 if sign<0 else 1,
                 yaw=pi/20,detail=True)
        m.yaw(start,-17,273,-9)
        mark(m, start, "la bottiglia di aranciata" if sign < 0 else "la bottiglia di cedrata",
             "Glass", .53, "bottle", radius=3.98 if sign < 0 else 3.74)

    # La guarnizione è appoggiata sulla piccola coppetta tra le due bottiglie.
    start = len(m.vertices)
    m.post(IVORY,-17,267.32,[(108.735,3.64),(109.07,4.32),(109.81,5.2),
                             (110.02,5.19),(110.09,4.88),(109.38,4.11),(109.32,3.33)],40)
    m.rim(GOLD,-17,267.32,109.95,5.16,.104,40)
    m.yaw(start,-17,273,-9)
    mark(m, start, "la coppetta", "Ceramic", .078, "plate", surface=109.352)
    cut=len(m.vertices)
    orange(m,4.06,False)
    for v in m.vertices[cut:]:
        v.x,v.y,v.z=v.x-17,v.y+267.32,v.z+109.352
    m.yaw(cut,-17,273,-9)
    mark(m, cut, "la fetta d'arancia", "Food", .027, "cylinder", radius=4.03)
    start = len(m.vertices)
    opener(m,-23.28,260.62,108.735)
    m.yaw(start,-17,273,-9)
    mark(m, start, "l'apribottiglie", "Metal", .081, "hull")


def build(name):
    m=Bar()
    m.soda_labels=[]
    trim(m,BLACK,[(0,13),(15,13)])
    trim(m,GOLD,[(11.81,10.41),(14.31,10.41)])
    trim(m,TEAL,[(14,9.81),(16,7.36),(95,7.36),(99,5.31)])
    reeding(m)
    trim(m,NUT,[(14,8),(15,4.6),(18,4.6),(19,5.21)])
    trim(m,NUT,[(89,5.26),(91,4.21),(96,4.21)])
    trim(m,GLOW,[(95.81,4.08),(97,4.08)])
    trim(m,DARK,[(96.87,4),(99.8,1.84)])
    trim(m,GOLD,[(91.21,4.08),(92.31,4.08)])
    trim(m,GLOW,[(94.41,3.87),(96.61,3.87)])
    trim(m,IVORY,[(99,1.34),(100,0),(104.71,0),(105.63,.37),(106,1.23)])
    trim(m,GOLD,[(100.21,-.19),(101.06,-.19)])
    rail(m)
    fixtures(m)
    aperitif(m)
    return finish_drinks(m,name)


if __name__ == "__main__":
    export_static(__file__,build)
