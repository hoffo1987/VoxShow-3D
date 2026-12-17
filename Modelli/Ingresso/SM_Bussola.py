"""Alba sui tetti. Vetrata della bussola con legature in piombo e telaio di noce.

Origine al centro del bordo inferiore, sul muro. X da −200 a 200, Z da 0 a 302 cm.
Tutte le profondità dei pezzi si misurano verso l'osservatore, lungo −Y.
"""

import sys
from math import cos, hypot, pi, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


LEAD, WOOD, GOLD = "MI_Metallo", "MI_Noce", "MI_Ottone"
BLUE, GREEN, AQUA = "MI_Schermo", "MI_Petrolio", "MI_Smalto"
SKY, RED, PEACH = "MI_Parete", "MI_Argilla", "MI_Miele"
AMBER, CREAM, SUN = "MI_Ocra", "MI_Avorio", "MI_Opale"


def pane(m, tone, depth, points, rim=.61):
    """Tessera chiusa. Il labbro di piombo è in rilievo, il vetro è molato sul bordo."""
    n = len(points)
    if sum(u*z-v*x for (u,v),(x,z) in zip(points[-1:]+points[:-1],points)) < 0:
        points = points[::-1]
    normals = []
    for (x,z),(u,v) in zip(points[-1:]+points[:-1],points):
        length = hypot(u-x,v-z)
        normals.append(((z-v)/length,(u-x)/length))
    # Intersezione delle rette parallele interne. Limita la mitria
    # sulle cuspidi delle guglie e sulle penne dei rondoni.
    offsets = []
    for (a,b),(c,d) in zip(normals,normals[1:]+normals[:1]):
        k = max(.26,1+a*c+b*d)
        offsets.append(((a+c)/k,(b+d)/k))

    def ring(inset, relief):
        return [(x+inset*u, -depth-relief, z+inset*v) for (x,z),(u,v) in zip(points,offsets)]

    start = len(m.faces)
    m.loft(LEAD, [ring(.015,-.55),ring(.015,.05),ring(.52*rim,.24),
                  ring(rim,.12),ring(rim+.16,0)], False)
    m.surface[start+3*n:start+4*n] = [(tone,False)]*n
    m.surface[-1] = (tone,False)


def block(m, tone, depth, x, z, width, height, rim=.55):
    pane(m,tone,depth,[(x,z),(x+width,z),(x+width,z+height),(x,z+height)],rim)


def arc(x,z,radius,steps=12):
    return [(x+radius*cos(a),z+radius*sin(a)) for a in (pi*i/steps for i in range(steps+1))]


def arch(m,tone,depth,x,foot,crown,r):
    pane(m,tone,depth,[(x-r,foot),(x+r,foot),*arc(x,crown-r,r,8)],.4)


def sunrise(m):
    # I raggi si aprono dal disco e terminano esattamente sul telaio.
    # Il cambio di colore segue due poligoni concentrici.
    edge = [(190,118),(190,166),(190,202),(190,245),(190,292),
            (144,292),(109,292),(76,292),(43,292),(16,292)]
    edge += [(-x,z) for x,z in reversed(edge)]
    for i, ((x,z),(u,v)) in enumerate(zip(edge,edge[1:])):
        def point(a,b,r):
            k = r/hypot(a,b-164)
            return a*k,164+(b-164)*k

        tones = ((AMBER,PEACH,RED), (CREAM,AMBER,SKY),
                 (AMBER,PEACH,AQUA), (PEACH,AMBER,SKY))[i%4]
        inner = point(x,z,38),point(u,v,38)
        for tone, radius in zip(tones,(65,101,None)):
            outer = (point(x,z,radius),point(u,v,radius)) if radius else ((x,z),(u,v))
            pane(m,tone,3.8,[inner[0],outer[0],outer[1],inner[1]])
            inner = outer
    for radius, tone, depth in ((41,AMBER,4.27),(37,SUN,4.72)):
        pane(m,tone,depth,[(radius*cos(a),164+radius*sin(a)) for a in
                           (i*tau/64 for i in range(64))], .85)
    # Lembi di nubi a gradini e tre rondoni con ali a falce.
    for s in (-1,1):
        for j,w in enumerate((48,72,55)):
            x = s*(139+7*j)
            block(m,CREAM if j==1 else AMBER,4.2,x-w/2,234+5*j+(s+1)*8,w,5,.36)
    for x,z,w in ((-49,230,18),(-18,247,11),(46,219,14)):
        for s in (-1,1):
            pane(m,BLUE,4.63,[(x,z),(x+s*w*.41,z+w*.38),(x+s*w,z+w*.55),
                              (x+s*w*.46,z+w*.19),(x,z-w*.17)],.24)


def skyline(m):
    # Costoni di collina dietro la città. L'acqua chiude i piedi delle case.
    ridges = [(-190,172),(-145,156),(-115,162),(-49,139),(-31,147),(8,130),
              (47,150),(74,147),(147,178),(190,165)]
    for i, (a,b) in enumerate(zip(ridges,ridges[1:])):
        pane(m,AQUA if i%3 else SKY,5.25,[(a[0],105),(b[0],105),b,a])
    for i in range(18):
        x = -189+i*21
        top = 117.+abs(x+10)*.17+8.*sin(i*2.35)
        block(m,(RED,PEACH,AMBER)[i%3],5.69,x,102,21,top-102)
        pane(m,GREEN,5.85,[(x,top),(x+21,top),(x+9,top+7)])
    # Campanile con bifora, cornici dentellate e guglia di rame.
    block(m,AMBER,6.35,-111,85,31,104)
    block(m,RED,6.67,-111,85,7,104)
    for x in (-97,-87):
        arch(m,BLUE,6.78,x,162,183,4.19)
        block(m,PEACH,6.78,x-1.6,141,3.2,15,.31)
    for z in (157,187):
        block(m,GREEN,7.,-114,z,37,4,.39)
        block(m,CREAM,7.23,-113,z+.12,35,1.32,.19)
    for x,t in ((-114,BLUE),(-95,GREEN)):
        pane(m,t,6.49,[(x,190),(x+19,190),(-95,226)])
    m.rod(GOLD,(-95,-6.5,222),(-95,-6.5,231.5),.67)
    m.rod(GOLD,(-95,-6.34,231),(-95,-7.55,231),1.85,18)
    # Cupola a otto spicchi con tamburo finestrato e lanterna.
    block(m,PEACH,6.31,72,105,66,44)
    for k in range(6):
        arch(m,BLUE,6.67,78+10.8*k,125,144,3.45)
    block(m,AMBER,6.35,98,181,14,13)
    arch(m,GREEN,6.7,105,191,201,8.5)
    arch(m,BLUE,6.86,105,183,192,3.)
    m.rod(GOLD,(105,-6.68,200),(105,-6.68,207),.72)
    m.rod(GOLD,(105,-6.45,206.8),(105,-7.75,206.8),2.16,18)
    def rib(i):
        return [(105+(i-4)*9.4*cos(t),149+36*sin(t)) for t in (k*1.14/8 for k in range(9))]
    for j in range(8):
        pane(m,(AMBER,AQUA,AQUA,GREEN,GREEN,GREEN,BLUE,BLUE)[j],6.68,rib(j)+rib(j+1)[::-1],.41)
    pane(m,GREEN,6.95,[(89,181),(121,181),(112,185),(98,185)],.34)
    block(m,AMBER,7.23,89,181,32,1.77,.25)
    block(m,GREEN,7.12,66,146,78,5)
    block(m,CREAM,7.26,67,149,76,1.74,.22)


def canal(m):
    # Le fasce orizzontali si allargano verso il visitatore. Nel mezzo
    # la scia di luce calda attraversa l'ombra del ponte.
    for j in range(8):
        z = 10+j*12.5
        a,b = 34.-j*2.,32.-j*2.
        for s in (-1,1):
            pane(m,(GREEN,AQUA,GREEN,SKY)[j%4],6.68,
                 [(s*a,z),(s*190,z),(s*190,z+12.5),(s*b,z+12.5)])
        pane(m,(AMBER,PEACH,CREAM)[j%3],6.68,[(-a,z),(a,z),(b,z+12.5),(-b,z+12.5)])
        x = 5.*sin(j*3.68)
        block(m,CREAM if j%2 else AQUA,7.,x-a*.81,z+4,a*1.52,2.4,.28)
        for s in (-1,1):
            block(m,SKY if j%2 else GREEN,7.,s*(a+13)-11,z+6,21,2.3,.33)
    # Arcata in pietra a conci radiali e parapetto di ferro.
    def vault(i,r):
        a = pi*i/12
        return 34*r*cos(a),76+19*r*sin(a)
    for i in range(12):
        pane(m,AMBER if i%2 else CREAM,7.77,[vault(i,1),vault(i,1.34),
                                             vault(i+1,1.34),vault(i+1,1)],.41)
    for i in range(-9,10):
        x,z = vault(i/2+6,1.36)
        block(m,BLUE,7.87,x-.75,z-1,1.5,8,.21)
    for i in range(18):
        x,z = vault(i/2+1.5,1.36)
        u,v = vault(i/2+2,1.36)
        m.rod(GOLD,(x,-8.,z+6.6),(u,-8.,v+6.6),.86,8)
    # Barca, tendalino e riflesso spezzato fra le onde.
    pane(m,BLUE,8.03,[(-42,52),(-33,42),(8,42),(21,54),(1,50),(-26,50)])
    pane(m,RED,8.32,[(-38,49),(-35,46),(12,46),(16,50),(5,47.9),(-26,47.9)],.18)
    block(m,BLUE,8.46,-30,49,1.78,10,.26)
    block(m,BLUE,8.46,-4,49,1.78,10,.26)
    pane(m,RED,8.57,[(-34,58),(1,58),(-6,63),(-29,63)],.38)
    for x,z,w in ((-31,38,33),(-17,34,27),(-23,29,14)):
        block(m,GREEN,8.5,x,z,w,1.8,.22)


def houses(m):
    # In prospettiva il basamento di ogni casa determina la quota
    # della banchina davanti alla facciata successiva.
    spans = (33,57,91,142,190)
    for s in (-1,1):
        for j,(a,b) in enumerate(zip(spans,spans[1:])):
            x = a if s>0 else -b
            w = b-a
            z = (82,65,41,20)[j]
            eave = ((99,116,119,164) if s<0 else (105,130,110,152))[j]
            ridge = eave+(12 if j%2 else 17)
            mid = x+w*.5
            roof = GREEN if (j+s)%3==0 else RED
            wall = (CREAM,AMBER,PEACH,RED)[(j+s)%4]
            block(m,wall,8.97,x,z,w,eave-z)
            pane(m,roof,9.44,[(x,eave),(x+w,eave),(mid+s*4,ridge)])
            block(m,BLUE,9.36,x,eave-2.8,w,3,.44)
            if j>1:
                block(m,RED,9.05,mid+s*10-3,ridge-8,6,16,.47)
                block(m,BLUE,9.31,mid+s*10-4,ridge+5,8,2.7,.34)
                block(m,AMBER,9.31,x,z+26,w,2.4,.33)
            count = 2 if j<2 else 3
            pitch = w/count
            for k in range(count):
                cx = x+(k+.5)*pitch
                radius = pitch*.307
                arch(m,GREEN if k%2 else BLUE,9.54,cx,z,eave-6 if j==0 else z+25,radius)
                if j>=2:
                    block(m,GOLD,9.83,cx-.45,z+1,.9,16,.12)
                for r in range((0,1,2,4 if s<0 else 3)[j]):
                    sill = eave-20-r*23
                    block(m,BLUE,9.4,cx-radius,sill,2*radius,14,.32)
                    if (k+r+j)%3:
                        block(m,AMBER if j%2 else CREAM,9.61,cx-radius+.95,sill+1,
                              2*radius-1.9,12,.31)
                        block(m,GREEN,9.95,cx-.56,sill+1,1.12,12,.17)
                    block(m,GREEN,9.95,cx-radius-1,sill-1,2*radius+2,2,.29)
            # Ringhiere con correnti in ottone sulle logge dell'ultimo piano.
            if j>=2:
                rail = eave-43
                block(m,GREEN,10.52,x+2,rail-2,w-4,2.3,.28)
                for i in range(11):
                    u = x+3+(w-6)*i/10
                    m.rod(GOLD,(u,-10.65,rail-1),(u,-10.65,rail+5),.44,8)
                m.rod(GOLD,(x+2,-10.65,rail+5),(x+w-2,-10.65,rail+5),.73,10)
            block(m,BLUE,9.81,x,z-3.3,w,4,.37)
        # Banchina, pali di ormeggio dipinti a fasce e borchie di ottone.
        for j,(a,b) in enumerate(zip(spans,spans[1:])):
            z = (80,63,38,17)[j]
            pane(m,BLUE,10.06,[(s*a,z),(s*b,z),(s*b,10),(s*(a+10),10)])
            pane(m,GREEN,10.41,[(s*a,z+1),(s*b,z+1),(s*b,z-2),(s*(a+1),z-2)])
        for k in range(3):
            cx = s*(46+k*27)
            base = 62-k*22
            for j in range(7):
                block(m,CREAM if j%2 else RED,10.87,cx-3.1,base+j*5.2,6.2,5.2,.39)
            m.rod(GOLD,(cx,-10.51,base+36),(cx,-11.54,base+36),3.76,16)


def frame(m):
    # Cornice esterna a gradini. Fermavetro in ottone intervallato
    # da una gola bruna e piastre di giunzione incise a mano.
    for s in (-1,1):
        for mat,x,w,d in ((WOOD,193.5,13,12.7), (GOLD,197.7,1.7,13.4),
                          (LEAD,189,4.4,13.21), (GOLD,187.5,1.65,14.4)):
            m.box(mat,(s*x,-d/2,151),(w,d,302),.49,steps=2)
        for mat,h,d,z in ((WOOD,13,12.9,6.5),(GOLD,1.53,13.45,3),
                          (LEAD,3.8,13.78,11.4),(GOLD,1.2,14.39,13.21)):
            m.box(mat,(0,-d/2,151+s*(151-z)),(374,d,h),.51,steps=2)
        for z in (8,294):
            x = s*192
            m.box(GOLD,(x,-13.85,z),(13,13,1.21),2.1,.4,4,(90,0,0))
            m.rod(LEAD,(x,-14.26,z),(x,-14.62,z),4.36,24)
            m.rod(GOLD,(x,-14.45,z),(x,-14.98,z),3.02,20)
            m.box(LEAD,(x,-15,z),(3.68,.64,.14),.28,steps=2,rotation=(90,s*23,0))


def build(name):
    m = Model()
    m.box(LEAD,(0,-1.62,151),(382,3.24,291))
    m.box(SKY,(0,-3.18,153),(380,.27,281))
    sunrise(m)
    skyline(m)
    canal(m)
    houses(m)
    frame(m)
    return m.finish(name,38000)


if __name__ == "__main__":
    export_static(__file__,build)
