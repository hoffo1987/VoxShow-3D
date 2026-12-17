"""Finiture e postazioni per la produzione audio e video. Origine sul pavimento in asse alla porta, cm."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


OAK, WOOD, GOLD, BRONZE = "MI_Noce", "MI_Legno", "MI_Ottone", "MI_Metallo"
BLACK, TEAL, PAPER, GLOW = "MI_Schermo", "MI_Petrolio", "MI_Avorio", "MI_Opale"
LIGHT, RED, BLUE, YELLOW = "MI_LED", "MI_Argilla", "MI_Smalto", "MI_Ocra"
FELT, FABRIC = "MI_Parete", "MI_Tela"
METAL, LINEN = "MI_Alluminio", "MI_Ceramica"


def panel(m, mat, x, y, z, width, height, depth, radius=0, roll=0, steps=3):
    m.box(mat, (x, y, z), (width, height, depth), radius, roll, steps, (90, 0, 0))


def pad(m, slot, x, side, z, width, height, thickness, depth, radius=1.3):
    """Profondità misurata dalla faccia finita del muro verso chi guarda."""
    panel(m,slot,x,side*(180-depth+thickness/2),z,width,height,thickness,radius,
          min(radius*.52,thickness*.31),4 if radius>2 else 2)


def louvres(m, x, s, w, z, h, count, reverse=False):
    # Diffusore a resti quadratici. Lunghezze diverse attenuano la periodicità.
    step = w/count
    pad(m,BLACK,x,s,z,w,h,3,3.8,.47)
    for i in range(count):
        u = x-w*.5+step*(i+.5)
        index = (i if not reverse else count-1-i)
        d = 2.8+.51*((index*index+3)%11)
        mat = (OAK,WOOD,WOOD,OAK,WOOD,"MI_Miele")[i%6]
        m.box(mat,(u,s*(176.5-d/2),z),(step-1.42,d,h-.91),.53,.22,2)


def batten(m,x,s,z,h,tilt):
    # Applique a lama inclinata come i bagliori nelle nicchie della platea.
    def p(level,d):
        return (x+level*math.sin(tilt),s*(180-d),z+level*math.cos(tilt))
    for sign in (-1,1):
        m.rod(BRONZE,p(sign*(h/2-9),2.1),p(sign*(h/2-9),13.1),1.75,16)
    for mat,d,l,w in ((BLACK,12,h+3,2.52),(GLOW,13.8,h,1.34)):
        m.rod(mat,p(-l*.5,d),p(l*.5,d),w,24)
    for t in (-1,1):
        m.rod(METAL,p(t*h/2,12),p(t*(h/2+2.4),12),2.61,24)


SCREEN="MI_Risvolto"


def lead(m,mat,r,*points):
    """Guaina senza spigoli. Le due estremità rientrano nei connettori."""
    from mathutils import Vector
    a,b,c,d=map(Vector,points)
    path=[]
    for j in range(25):
        t=j/24
        v=1.-t
        p=v**3*a+3*v*v*t*b+3*v*t*t*c+t**3*d
        path.append((*p,r))
    m.tube(mat,path,9)


def monitor(m,x,z,right,blue):
    # La coppia per il vinile è in impiallacciato curvo. Quella di regia è coassiale.
    def lathe(mat,h,profile,n=40,closed=False):
        m.loft(mat,[[(x+math.cos(math.tau*j/n)*r,y,h+math.sin(math.tau*j/n)*r)
                    for j in range(n)] for r,y in profile],closed=closed)
    pad(m,BRONZE,x,1,z,24,44,9,12.41,1.81)
    w,h=(44,59) if blue else (46,72)
    pad(m,BRONZE if blue else OAK,x,1,z,w,h,26,37,8.74 if blue else 3.42)
    pad(m,BLACK,x,1,z,w-1.6,h-1.51,2,38.32,7.85 if blue else 2.46)
    pad(m,TEAL if blue else SCREEN,x,1,z,w-3,h-3,1.28,39.36,7.27 if blue else 2.07)
    for di in (-1,1):
        for dj in (-1,1):
            a=x+di*(w/2-5.31)
            b=z+dj*(h/2-6.1)
            m.rod(METAL,(a,140.75,b),(a,140.19,b),.76,10)
            m.rod(BLACK,(a-.33,140.14,b),(a+.33,140.14,b),.16,6)
    for level,radius in ([(z+3,18.3)] if blue else [(z+18,10.17),(z-9.17,18.25)]):
        r=radius
        lathe(BRONZE,level,[(r,140.89),(r,139.26),(.97*r,138.9),(.7*r,138.9)],48)
        lathe(METAL if blue else GOLD,level,[(r*.88,139),(.878*r,138.33),(.845*r,138.33),(.838*r,139.1)],48,True)
        lathe(BLACK,level,[(.85*r,138.85),(.83*r,137.4),(.77*r,136.72),(.72*r,136.71),
                          (.66*r,137.22),(.64*r,138.81),(.62*r,138.94)],56,True)
        lathe(SCREEN if not blue else LINEN,level,[(.64*r,138.91),(.61*r,138.26),(.5*r,138.35),(.21*r,138.8)],48)
        if blue:
            lathe(BLACK,level,[(7,138.34),(6.1,137.36),(4.5,137.62),(2.8,138.3)],40)
            lathe(GOLD,level,[(3,138.3),(2.67,137),(2,136.1),(.48,135.36)],36)
        else:
            lathe(TEAL if r>15 else METAL,level,[(.29*r,138.72),(.25*r,137.5),(.17*r,136.91),(.06*r,136.74)],36)
        for i in range(6):
            a=math.tau*i/6
            b,c=x+math.cos(a)*r*.94,level+math.sin(a)*r*.94
            m.rod(BLACK,(b,139.34,c),(b,138.46,c),.61,8)
    pad(m,BLACK,x,1,z-h*.5+7,24 if blue else 29,3.8,1.47,40.46,1.81)
    pad(m,SCREEN,x,1,z-h*.5+7,21 if blue else 27,2.1,1.33,40.76,.94)
    pad(m,LIGHT,x+right*12.7,1,z-h*.5+3,3.67,.67,.71,39.82,.31)
    # Cavo di segnale schermato, morsetti e scatola di uscita.
    pad(m,BRONZE,x+right*9,1,107,9,11,2.82,6.12,1.12)
    lead(m,BLACK,.74,(x,157,z-h*.5+1),(x,157,118),(x+right*28,152,91),(x+right*9,174.59,107))
    m.rod(METAL,(x+right*9,175,107),(x+right*9,171,107),1.81,12)


def rack(m,x,blue):
    """Materie e organi di regolazione leggibili avvicinandosi al ripiano."""
    pad(m,BLACK,x,1,86,212,7,43,46,.86)
    pad(m,WOOD if blue else OAK,x,1,86.5,214,5.81,43.32,46.6,1.29)
    pad(m,BRONZE,x,1,83.17,208,1.06,38,44,.44)
    pad(m,GLOW,x,1,82.51,186,1.06,1.91,42,.49)
    for s in (-1,1):
        u=x+s*(79 if blue else 82)
        pad(m,BRONZE,u,1,51,5,63,38,42,.88)
        pad(m,OAK if blue else WOOD,u,1,51,4,62.66,35,43,.81)
        pad(m,BLACK,u,1,19.5,8,2.63,33,39,.63)
        for y in (144,168):
            m.rod(BRONZE,(u,y,2.4),(u,y,18.43),2.01,16)
            m.rod(BLACK,(u,y,.51),(u,y,2.94),3.12,16)
        for h in (24,78):
            m.rod(METAL,(u,137.12,h),(u,136.55,h),.75,10)
    if blue:
        # Processori di segnale con strumenti di livello e pannelli di connessione.
        for j in range(2):
            u=x+(-47 if j==0 else 21)
            pad(m,BLACK,u,1,64.7,60,32,34,41,1.56)
            for i in range(3):
                z=55.2+9.62*i
                pad(m,(TEAL,BRONZE,METAL)[(i+j)%3],u,1,z,56.26,9.21,2.01,42.4,.42)
                for q in range(8):
                    a=u-22.43+q*4.11
                    if i==2:
                        for level in (-1,1):
                            m.rod(BLACK,(a,137.85,z+level*1.77),(a,136.5,z+level*1.77),1.47,12)
                            m.collar(METAL,(a,136.21,z+level*1.77),(0,1,0),1.21,.82,.6,12)
                    else:
                        m.rod(BLACK,(a,138.1,z),(a,135.8,z),1.54)
                        m.rod(PAPER,(a,136.,z),(a,135.54,z),1.27)
                        pad(m,BLACK,a+.41,1,z+.71,.33,1.1,.19,44.59,.13)
                pad(m,BLACK,u+16.71,1,z,15.2,6.24,.62,42.86,.51)
                for t in range(7):
                    level=1+3.46*abs(math.cos(i*.94+t*.62+j))
                    pad(m,LIGHT if t<5 else RED,u+11.2+t*1.82,1,z-2.37+.5*level,1.02,level,.31,43.1,.24)
            for q in range(2):
                start=u-22.43+4.11*q
                end=u-22.43+4.11*(q+4+j)
                lead(m,(RED,TEAL)[q],.54,(start,136,72.67),(start-3,118,49-q*9),
                     (end+5,118,52-q*9),(end,136,76.21))
    else:
        # Scomparti verticali per le buste dei dischi con bordi in carta.
        pad(m,WOOD,x,1,23,163,3.57,39,43,.7)
        for i in (-1,0,1):
            pad(m,WOOD,x+40*i,1,53.42,3.3,57.33,39,43,.76)
        for i in range(4):
            u=x-60.22+40*i
            for j in range((9,7,6,9)[i]):
                a=u-15.56+3.71*j
                h=35.2+math.cos(3.64*i+j)
                d=38.33+2.42*math.sin(1.71*j+i)
                pad(m,(RED,BLACK,PAPER,TEAL,BLUE,OAK,BRONZE,TEAL)[(3*i+j)%8],a,1,24.87+h*.5,3.49,h,33,d,.48)
                pad(m,BLACK if (3*i+j)%8==2 else PAPER,a,1,h+19,1.86,5,.3,d+.21,.16)
            pad(m,BRONZE,u,1,71,35,14.4,34,42,.58)
            pad(m,OAK,u,1,71,33.65,13.07,1.93,43.37,.67)
            pad(m,METAL,u,1,71,12.33,2.16,2.76,45.42,.87)


def library(m,x,blue):
    # Le scatole e i nastri hanno dimensioni e collocazioni proprie su ogni ripiano.
    import random
    rng=random.Random(703+int(blue))
    pad(m,SCREEN,x,1,161,263,151,3,7,1.5)
    for s in (-1,1):
        a=x+132*s
        pad(m,TEAL if blue else OAK,a,1,153,5,183,37,41,1.8)
        m.rod(BRONZE,(a,147,61.51),(a,147,241.71),1.31)
    for j in range(4 if blue else 3):
        a=x+(j-(1.5 if blue else 1))*252/(4 if blue else 3)
        w=252/(4 if blue else 3)
        pad(m,BLACK,a,1,74,w-.2,24,33,38,.68)
        pad(m,WOOD if blue else BRONZE,a,1,74,w-1.42,22,3.31,41.01,.47)
        pad(m,PAPER,a,1,75,15,7,1.1,42,.49)
        pad(m,BRONZE,a,1,75,10,1.38,.49,42.34,.45)
        for t in (-12,12):
            m.rod(BRONZE,(a+t,140,68),(a+t,136,68),1.22)
        m.rod(METAL,(a-12,136,68),(a+12,136,68),.94)
    for i in range(-1,2):
        pad(m,BRONZE,x+i*126,1,161,3.8,155,25.9,30.2,.82)
    for i in range(4):
        z=88+i*49
        pad(m,WOOD,x,1,z,259,3.6,36.8,41,.65)
        if i==3:
            break
        for sign in (-1,1):
            u=x+sign*62
            if (sign<0)==(i==int(blue)):
                for dx in (-29,18):
                    for j in range((5 if dx<0 else 3)+i%2):
                        v=u+dx+rng.uniform(-1.3,1.3)
                        h=z+1.9+j*6.6
                        mat=(METAL,BRONZE,TEAL)[(i+j)%3]
                        m.rod(mat,(v,159,h),(v,159,h+6.39),16.7,32)
                        m.rod(BRONZE,(v,159,h+4.3),(v,159,h+5.25),17.04,32)
                        pad(m,PAPER,v,1,h+2.62,8,2.82,.38,37.97,.27)
                continue
            start=u-54
            for j in range(11):
                w=rng.choice([6.7,8,8,9.5,12])
                if start+w>u+57:
                    break
                mat=rng.choice((OAK,BLACK,TEAL,TEAL,RED,BRONZE,BLUE,LINEN))
                h=rng.uniform(29,40)
                d=rng.uniform(32,39)
                a=start+w/2
                pad(m,mat,a,1,z+1.86+h/2,w,h,d-6,d,.66)
                pad(m,PAPER,a,1,z+h-7,w*.69,7,.38,d+.3,.24)
                for k in range(3):
                    pad(m,BRONZE,a,1,z+h-5-1.3*k,w*(.48-.08*k),.56,.21,d+.57,.16)
                m.rod(BLACK,(a,180-d,z+7),(a,179.6-d,z+7),1.53,12)
                start+=w+.47
    pad(m,BLACK,x,1,240,265,6.69,38,41,1.67)
    pad(m,OAK,x,1,240,264,4.71,2.1,42.94,.39)
    pad(m,GLOW,x,1,237,239,.91,2.24,41.76,.43)


def listening_desk(m,x,blue):
    """Il piano è a 89,5 cm. La parte centrale libera l'onda in rilievo."""
    rack(m,x,blue)
    # La zona anteriore e i fianchi si raccordano ai piedini in gomma.
    def chassis(a,w,top,face):
        for s in (-1,1):
            for y in (144,168):
                m.rod(BLACK,(a+s*(w/2-4),y,89.5),(a+s*(w/2-4),y,91.1),2.3)
            m.box(WOOD,(a+s*(w/2-.87),156,(91+top)/2),(1.74,33,top-90.6),.61,.24)
        m.box(face,(a,156,(91+top)/2),(w-3,32,top-91),.81,.22)
        m.box(BLACK,(a,156,91.16),(w-3.1,32.28,.45),.21)
        for t in (-1,1):
            m.rod(METAL,(a+t*(w*.5-3),140.4,92.17),(a+t*(w*.5-3),139.52,92.17),.54,10)
            m.box(RED if t==1 else BRONZE,(a+t*(w*.5-5),143,top+.035),(2.21,1.05,.17),.31)
        for t in (-1,1):
            b=a+t*7
            m.rod(BRONZE,(b,171.9,93),(b,174.59,93),.94,12)
            jack=b+t*6
            pad(m,BRONZE,jack,1,106,5.84,6.43,2.1,5.44,.78)
            m.rod(METAL,(jack,174.67,106),(jack,171.85,106),1.22,16)
            m.rod(BLACK,(jack,172.01,106),(jack,169.69,106),.97,16)
            lead(m,BLACK,.44,(b,174.5,93),(b,179,102),(jack,163,105),(jack,169.95,106))
    if blue:
        # Quattro ottave e il do acuto, con i gruppi di due e tre tasti neri.
        u=x-28
        chassis(u,105,95,BLACK)
        m.box(TEAL,(u,164.4,96.2),(101.79,15.2,2.7),.76,.22)
        for i in range(29):
            a=u-35+2.5*i
            m.box(PAPER,(a,148.56,95.74),(2.38,15.72,1.59),.2)
            if i%7 not in (2,6) and i<28:
                m.box(BLACK,(a+1.25,151.23,97.29),(1.57,10.48,1.6),.23)
        for s in (-1,1):
            a=u+s*43.62
            m.box(BRONZE,(a,148.33,96.25),(14.6,16.9,2.66),.48)
            for i in range(2):
                for j in range(3):
                    m.box((RED if i==1 and j==1 else BLACK),(a-3.1+6.2*i,143.84+4.58*j,98.05),
                          (5.76,3.87,1.14),.52)
        for i in range(12):
            a=u-44+i*4.86
            m.rod(METAL,(a,166,97.5),(a,166,99.9),1.5,16)
            m.box(BLACK,(a,165.2,99.97),(.34,1.19,.18))
            for q in range(7):
                angle=math.radians(30*q)
                m.box(LIGHT if q==3 else PAPER,(a+1.94*math.cos(angle),166+1.94*math.sin(angle),97.61),(.27,.56,.14),.12)
            m.rod(BLACK,(a,166,97.49),(a,166,98),1.69,16)
            m.box((BLACK,PAPER,RED)[i%3],(a,160.4,97.82),(3.44,2.61,.85),.31)
        m.box(BLACK,(u+30,164.5,97.92),(29,10.4,.87),.59)
        for j in range(9):
            h=6.9-abs(j-4)*1.21
            m.box(LIGHT,(u+19+2.75*j,164.5,98.39),(1.4,h,.12))
        # Mixer a otto canali con cursori a diverse altezze e spie di livello.
        a=x+58
        chassis(a,56,95.6,BRONZE)
        for i in range(8):
            b=a-20+5.73*i
            m.rod((TEAL,RED,PAPER)[i%3],(b,162,95.54),(b,162,98),1.52)
            m.box(BLACK,(b,150.5,95.68),(.84,14,.32))
            m.box(TEAL,(b,141.62,95.69),(4.18,1.37,.32),.34)
            for q in range(8):
                m.box(PAPER,(b+1.68,144.1+1.82*q,95.66),(1.83 if q==4 else 1.04,.24,.14))
            y=150.5+4*math.cos(i*1.72)
            m.box(PAPER,(b,y,96.38),(3.29,1.95,1.45),.35)
            m.box(BLACK,(b,y,97.13),(3.25,.25,.12))
            for j in range(4):
                m.box(RED if j==3 else LIGHT,(b,165.6+1.5*j,95.75),(2.64,.8,.41))
    else:
        # Piatto, etichetta, solchi concentrici e braccio con contrappeso.
        a=x-55
        chassis(a,56,95.8,TEAL)
        p=a-5
        for mat,r,z,h in ((BLACK,15.74,95.68,1.41),(METAL,15.43,97,1.18),(BLACK,15.01,98.14,.28),
                          (RED,5.21,98.41,.11),(PAPER,2.73,98.51,.1),(METAL,.49,98.6,1.15)):
            m.rod(mat,(p,156,z),(p,156,z+h),r,48)
        for r in (6.6,9.54,12,14.4):
            m.collar(BRONZE,(p,156,98.445),(0,0,1),r,r-.12,.084,48)
        for i in range(72):
            t=math.tau*i/72
            m.rod(METAL,(p+15.48*math.cos(t),156+15.48*math.sin(t),96.61),
                  (p+15.82*math.cos(t),156+15.82*math.sin(t),96.61),.22,7)
        for i in range(3):
            m.collar(METAL,(a+17,166,96.71+i*1.1),(0,0,1),3.64,3.18,.44,28)
        m.rod(BRONZE,(a+17,166,95.7),(a+17,166,100.8),3.29,24)
        m.rod(BLACK,(a+17,166,100.79),(a+17,166,101.7),2.52,28)
        m.rod(GOLD,(a+17,166,101.65),(a+17,166,101.99),1.39,22)
        m.rod(BRONZE,(a+17,154,95.51),(a+17,154,98.64),1.28,24)
        m.rod(METAL,(a+17,154,98.64),(a+13.17,154,98.64),.44,12)
        m.rod(METAL,(a+13.17,154,98.64),(a+13.17,154,100.51),.44,12)
        m.rod(METAL,(a+19,170,100.65),(a+11.5,151,100.65),.56)
        lead(m,METAL,.56,(a+11.59,151.05,100.65),(a+10,147,100.65),
             (a+7,148.2,100.65),(a+4,147,100.65))
        m.box(BLACK,(a+22.23,156,95.89),(1.08,14,.29),.39)
        for j in range(9):
            m.box(PAPER,(a+23.5,150+j*1.5,95.89),(.96,.27,.25))
        m.box(BRONZE,(a+22.21,154.21,96.52),(3.38,1.69,1.34),.28)
        m.box(LIGHT,(a+22.21,154.21,97.23),(2.76,.29,.12))
        m.rod(BLACK,(a+18,168.23,100.65),(a+19.2,171.61,100.65),1.95,20)
        m.box(PAPER,(a+4,147,99.81),(3.2,2.29,1.83),.35,rotation=(0,0,26))
        m.box(RED,(a+3.1,146.47,98.7),(1.54,1.41,.5),.19)
        m.rod(METAL,(a-24,143,95.7),(a-24,143,96.9),1.45)
        for i in range(3):
            m.box(RED if not i else BLACK,(a+14+i*4,144,96.19),(3.65,4.6,.89),.37)
        # Ampli con due strumenti a lancetta e una fila di controlli sul frontale.
        a=x+53
        chassis(a,66,106,METAL)
        for j in (-1,1):
            b=a+j*10
            pad(m,BLACK,b,1,100.83,18,8.26,1.03,40.93,.84)
            pad(m,PAPER,b,1,100.83,16.21,6.65,.31,41.17,.39)
            for k in range(-4,5):
                m.box(BLACK,(b+1.61*k,138.79,102.5-.06*k*k),(.33,.16,.99))
            m.rod(RED,(b,138.6,97.63),(b+j*3,138.6,102.74),.22,8)
            m.rod(BLACK,(b,138.81,98.28),(b,138.39,98.28),.75)
            b=a+j*24.65
            m.rod(BLACK,(b,140.2,99.42),(b,139.45,99.42),4.37,24)
            m.rod(BRONZE,(b,139.66,99.42),(b,137.46,99.42),3.86,24)
            m.rod(METAL,(b,137.56,99.42),(b,137.21,99.42),3.41,24)
            for k in range(28):
                t=math.tau*k/28
                dx,dz=math.cos(t),math.sin(t)
                m.rod(BLACK,(b+3.89*dx,139.43,99.42+3.89*dz),(b+3.89*dx,137.51,99.42+3.89*dz),.12,6)
            m.rod(BLACK,(b,137.12,100.95),(b+j*1.01,137.12,102.31),.21,8)
        for i in range(12):
            m.box(BLACK,(a-16.5+3*i,157,106.06),(.94,21,.24))
            m.box(RED if i==11 else BRONZE,(a-16.5+3*i,139.42,94.25),(2.44,1.48,1.87),.25)
        # Poche custodie di dischi in orizzontale sotto l'onda di legno.
        for j,mat in enumerate((BLACK,RED,PAPER,BLUE)):
            m.box(mat,(x-4,155,89.97+j*.94),(31,31,.94),.25,rotation=(0,0,3-j*2))


def showcase(m,x,k):
    """Nicchia di noce con fondale scanalato, mensola a sbalzo e luce schermata."""
    from cinepresa_storica import exhibit as camera
    from microfono_storico import exhibit as microphone
    from faro_scena import exhibit as spotlight
    from sassofono import exhibit as sax
    w=(202,148,174,157)[k]
    z=(88,90,90,92)[k]
    height=154
    edge=(BRONZE,OAK,BLACK,TEAL)[k]
    back=(TEAL,FELT,RED,FABRIC)[k]
    trim=(GOLD,METAL,METAL,GOLD)[k]
    # La veletta è solidale alle due spalle. Ogni retro ha un passo diverso.
    pad(m,OAK,x,1,z+71,w+7,height+12,6.1,7.44,6.15)
    pad(m,BLACK,x,1,z+72,w+3,height+7,2.4,8.19,5.17)
    pad(m,back,x,1,z+72,w,height,1.94,8.55,4)
    count=(23,19,17,21)[k]
    for j in range(count):
        u=(j+.5)/count-.5
        a=x+u*(w-9)
        width=(w-9)/count-.43
        # Le coste bombate sotto la luce radente si diradano al centro.
        depth=1.36+.44*math.cos(7.5*u+k)
        pad(m,back,a,1,z+72,width,145,depth+.34,8.55+depth,min(2.81,width*.46))
    for side in (-1,1):
        a=x+side*(w*.5-.07)
        m.box(edge,(a,165,z+72),(6.13,23.61,150.5),2.42,.83,4)
        m.box(trim,(a,153.22,z+72),(1.32,1.16,149.17),.52,.23)
        for t in (2,137):
            m.box(trim,(a,165,z+t),(6.4,24,2.18),1.92,.47)
        # Staffa e viti sul risvolto del ripiano.
        b=x+side*(w*.5-16)
        m.rod(BRONZE,(b,175,z-17),(b,143,z-4.8),2.74,16)
        m.rod(trim,(b,175,z-17),(b,168,z-14.33),3.2,16)
        pad(m,edge,b,1,z-14,11,11,4.14,9.13,3.8)
        m.rod(trim,(b,172,z-16),(b,169.89,z-16),1.57,16)
    m.box(OAK,(x,156.54,z-4.42),(w+10,42.84,8.24),3.84,1.24,5)
    m.box(BLACK,(x,155.7,z-.68),(w+6,40.5,1.36),3.24,.5,5)
    pad(m,trim,x,1,z-3.04,w+1,1.14,1.09,45,.51)
    pad(m,edge,x,1,z-5.67,w-8,3.61,.91,44.88,1.63)
    # Tre sezioni per la visiera con diffusore incassato.
    m.box(OAK,(x,159.4,z+148.41),(w+9.4,38.52,6.6),4.13,1.7,4)
    m.box(trim,(x,158.72,z+145.51),(w+8,37.88,2.26),3.87,.63,4)
    m.box(edge,(x,143.8,z+143.54),(w+5.88,6.85,8.32),2.71,1.03)
    span=w-19
    m.box(BRONZE,(x,154.84,z+143),(w-4,17.21,4.61),1.61,.69)
    m.box(GLOW,(x,154.84,z+140.81),(span,11.27,2.09),1.56,.84)
    for i in range(-9,10):
        m.box(edge,(x+i*span/19,154.84,z+140.44),(.82,14.23,2.73),.32,.19)
    start=len(m.vertices)
    (camera,microphone,spotlight,sax)[k](m)
    # Lo stesso riferimento serve per i piedini, il fondo e il ripiano.
    for p in m.vertices[start:]:
        if not (-w/2+3.1 < p.x < w/2-3.1 and -32.1<=p.y<=.1 and -.1<=p.z<=124.1):
            raise ValueError(f"Vetrina {k}, oggetto oltre il vano in {p}")
        p.x+=x
        p.y+=169.8
        p.z+=z


def furnishings(m,blue):
    for i in range(4):
        x=188+900*i
        reverse = bool(blue) != bool(i%2)
        s=1 if reverse else -1
        if i in (0,2):
            k = (0 if blue else 1)+(2 if i==2 else 0)
            x+=s*14
            showcase(m,x,k)
            louvres(m,x-s*141,1,39,163,216,6,blue)
        elif (i==1)==blue:
            library(m,x,blue)
        else:
            # La forma d'onda nasce da lamelle di feltro e inserti di legno.
            for j in range(-16,17):
                xx = x+6*j
                h = 12+(89 if blue else 78)*math.cos(j*(.57 if blue else .34)+.5)**2*(1-abs(j)*.043)
                h += 21*math.cos(1.7*j+blue)**2
                color=WOOD if j%5==1 else (RED if blue else BLUE)
                if blue:
                    pad(m,color,xx,1,169,4.28,h,5.1,8.52,2.08)
                    pad(m,GLOW if j%3==0 else TEAL,xx,1,177+h*.5,4.28,4.28,4.84,8.32,2.09)
                else:
                    for side in (-1,1):
                        z=166+side*(4+h*.25)+21*math.cos(.23*j)
                        pad(m,color if side==1 else OAK,xx,1,z,4.28,h*.5,5.1,8.52,2.08)
            if not blue:
                m.tube(GLOW,[(x+t*2,171.42,166+21*math.cos(.23*t/3),.77) for t in range(-49,50)],10)
            for a in (-1,1):
                monitor(m,x+a*134,169,a,blue)
            listening_desk(m,x,blue)
        if i!=0 or blue:
            batten(m,x+s*175,1,173,104,.14*s)


def build(name):
    m=Model()
    furnishings(m,name.endswith("Notte"))
    return m.finish(name,215000)
