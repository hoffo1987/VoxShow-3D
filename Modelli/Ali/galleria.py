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
METAL, BLUEPRINT, LINEN = "MI_Alluminio", "MI_Indaco", "MI_Ceramica"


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


def flutes(m,x,s,z,w,h,n,mat):
    # Pannello di lana pressata, piegato secondo un'onda a passo variabile.
    step=w/n
    for i in range(n):
        u=x-w/2+step*(i+.5)
        d=4+3.1*math.sin(math.pi*i/(n-1))**2
        pad(m,mat,u,s,z,step-.23,h,d,d+2,3.82 if step>9 else 2.6)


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


def wall(m, blue):
    # Sagoma del serramento originale 110 x 220 e vetro 262 x 122.
    s=-1
    for a,b in ((-450,-55.72),(55.72,450)):
        for mat,z,h,d in ((BLACK,5.95,11,5.55),(OAK,6.83,8.48,6.15)):
            m.box(mat,((a+b)*.5,-180+d/2,z),(b-a-.1,d,h))
    def field(a,b,low,top,n,mat=FELT):
        dx=(b-a)/n
        for i in range(n):
            pad(m,mat,a+(i+.5)*dx,s,(low+top)*.5,dx-.68,top-low,2.7,2.96,1.42)
    field(-450,-188,11,313,4)
    field(-188,-65,11,313,1,FABRIC)
    field(-64,71,233,313,2)
    field(71,355,11,109,4)
    field(71,355,247,313,4)
    field(355,450,11,313,1)
    # Ombra di giunzione verso il controsoffitto.
    m.box(BLACK,(0,-177.86,316.37),(899.9,4.6,7.15))
    # Imbotte a tutta altezza sfalsata rispetto alla luce netta.
    for sign in (-1,1):
        for slot,dx,w,d in ((BRONZE,60.9,9.79,4.3),(OAK,63.8,4.6,6.2),(WOOD,62.2,1.8,6.56)):
            m.box(slot,(sign*dx,-180+d/2,112.3),(w,d,224.5),.44)
        pad(m,BLACK,sign*60.96,s,12.6,10.12,24.26,2.72,6.93,.74)
    for slot,z,w,h,d in ((BRONZE,225.4,132.5,7.8,4.7),(OAK,230,132.8,4.4,6.1)):
        pad(m,slot,0,s,z,w,h,d,d,.63)
    for sign in (-1,1):
        pad(m,BRONZE,213+138.64*sign,s,178,6.3,136,4.9,4.9,.95)
        pad(m,BRONZE,213,s,178+65.5*sign,274,6.3,4.9,4.9,.84)
    m.box(WOOD,(213,-173.7,108.28),(289,12.8,3.72),1.4,.7)
    # Cassa assorbente sotto la finestra, distinta dalla tenda interna.
    if blue:
        flutes(m,213,s,58,224,79,16,FABRIC)
        louvres(m,-321,s,117,166,246,15,True)
        batten(m,-209,s,165,148,-.094)
    else:
        louvres(m,201,s,226,60,74,32,True)
        flutes(m,-286,s,159,156,246,10,FABRIC)
        batten(m,-390,s,183,131,.11)
    # Banco di ventilazione opaco con canaline svasate.
    pad(m,BRONZE,213,s,263,211,16,2.3,5.3,.96)
    for i in range(5):
        pad(m,BLACK,213,s,257.6+i*2.7,204,1.36,.42,5.6,.38)
    for i in range(6):
        pad(m,BRONZE,115+39.2*i,s,263,.96,14,.62,5.88,.21)
    # Pulsantiera, spia e interruttore sono leggibili dal lato del maniglione.
    pad(m,METAL,-84,s,104,10,16,2.2,5.8,1.01)
    pad(m,BLACK,-84,s,104,8.45,14.4,1.22,6.6,.65)
    for z in (101.6,107.8):
        pad(m,BRONZE,-84,s,z,7.2,5.6,.9,7.22,.55)
    pad(m,LIGHT,-84,s,108.2,3,.6,.35,7.4,.17)
    # Fascia laterale a tutta altezza, mai trasversale al passaggio.
    if not blue:
        louvres(m,402,s,69,161,296,8)
    else:
        flutes(m,406,s,161,68,295,5,FABRIC)


def studio_id(m):
    # Tutto sul piano della parete. Riferimento nell'asse della porta.
    pad(m,BLACK,-115,-1,159,82.6,94,1.7,4.26,2.36)
    pad(m,TEAL,-115,-1,159,81.7,93,1.4,5.39,2.2)
    pad(m,BRONZE,-115,-1,121.5,81,17.4,.87,5.82,.8)
    for i in range(9):
        h=(2,4,8,11,5,7,10,6,3)[i]
        pad(m,BLUE,-145+i*1.94,-1,121,1.1,h,.5,6.28,.33)
    pad(m,LIGHT,-115,-1,204.1,70,1.22,.57,5.94,.37)
    for x in (-151.5,-78.5):
        for z in (117,200):
            m.rod(METAL,(x,-174.36,z),(x,-173.78,z),.75,12)


def gallery(m):
    # Le quinte arretrate di 2 cm consentono la posa a filo dei mobili.
    s=1
    pad(m,BLACK,0,s,316.5,899.94,6.96,4.42,4.5,.56)
    pad(m,FABRIC,-185,s,156.61,297,312,2.29,2.31,.91)
    for a,b,n in ((-450,-334,2),(-36,450,6)):
        dx=(b-a)/n
        for i in range(n):
            pad(m,FELT,a+dx*(i+.5),s,161.88,dx-.58,301.7,3.22,3.51,1.4)
        pad(m,BLACK,(a+b)*.5,s,5.88,b-a-.2,10.9,5,5,.36)
        pad(m,OAK,(a+b)*.5,s,6.62,b-a-.25,8.3,6.2,6.2,.53)
    # Binario con due faretti orientati verso il piano di lavoro.
    m.box(BRONZE,(-185,151,284),(228,6.5,4.75),1.06,.42)
    for x in (-275,-95):
        m.rod(BLACK,(x,151,285),(x,151,319),1.13)
    for x in (-251,-119):
        m.rod(METAL,(x,151,284),(x,151,276),2.7)
        m.rod(BLACK,(x,150,277),(x,156,265),6.73,24)
        m.rod(GLOW,(x,155.8,265.4),(x,156.2,264.6),5.41,24)
    # Piano di ribattuta fra un campo tessile e il successivo.
    flutes(m,-388,s,167,84,252,6,FABRIC)


def parquet(m):
    # Ogni coppia di file ha giunti sfalsati. Il bisello è geometrico.
    m.box(BLACK,(0,0,.115),(899.98,359.98,.22))
    for i in range(48):
        start=-180
        while start<180:
            end=min(180,start+(64,132,88,157,116)[i%5] if start==-180 else start+180)
            cx=-450+(i+.5)*18.75
            a,b=cx-9.339,cx+9.339
            m.loft(WOOD,[[(a+t,start+t+.034,z),(b-t,start+t+.034,z),
                          (b-t,end-t-.034,z),(a+t,end-t-.034,z)]
                         for z,t in ((.215,0),(.408,0),(.51,.109))],False)
            start=end


def parquet_uv(obj):
    uv = obj.data.uv_layers.active
    for p in obj.data.polygons:
        if p.material_index!=1:
            continue
        i = (p.index-6)//10
        plank = (i*7+(i//7)*3)%16
        cx = -4.5+((i//3)+.5)*.1875
        for j in p.loop_indices:
            x,y,_ = obj.data.vertices[obj.data.loops[j].vertex_index].co
            cut = (.64,1.32,.88,1.57,1.16)[(i//3)%5]
            begin = (-1.8,cut-1.8,cut)[i%3]
            u = .019+(y-begin)/1.875
            uv.data[j].uv = (1-u if i%2 else u,(plank+.5+(x-cx)*4.84)/16)


def rug(m):
    m.box(FABRIC,(0,0,.366),(302,157,.71),27.98,.32,14)
    m.box(BRONZE,(0,0,.069),(301.5,156.5,.13),27.72,.05,12)


def rug_uv(obj):
    uv = obj.data.uv_layers.active
    for i,loop in enumerate(obj.data.loops):
        co=obj.data.vertices[loop.vertex_index].co
        uv.data[i].uv = (co.x/3.02+.5,co.y/1.57+.5)


def monitor(m,x,z):
    # Monitor a due vie su supporto orientabile.
    pad(m,BRONZE,x,1,z,21,35,12,15,2)
    pad(m,OAK,x,1,z,42,69,21,34,4.2)
    pad(m,BLACK,x,1,z,39.6,66,2.1,35.9,3.8)
    for h,r in ((z+17.6,8.5),(z-11.2,15.9)):
        m.rod(BRONZE,(x,144.5,h),(x,143.5,h),r,36)
        m.collar(METAL,(x,143.39,h),(0,1,0),r*.92,r*.883,.46,36)
        m.collar(BLACK,(x,142.81,h),(0,1,0),r*.86,r*.68,1.67,36)
        m.rod(TEAL,(x,143.7,h),(x,143.2,h),r*.68,36)
        m.rod(BLACK,(x,143.3,h),(x,142.45,h),r*.29,24)
        for k in range(6):
            a=math.tau*k/6
            px,pz=x+math.cos(a)*r*.96,h+math.sin(a)*r*.96
            m.rod(METAL,(px,143.7,pz),(px,143.1,pz),.45,8)
    pad(m,LIGHT,x,1,z-29.51,4,.9,.61,36.41,.2)


def library(m,x,blue):
    # Le scatole e i nastri hanno dimensioni e collocazioni proprie su ogni ripiano.
    import random
    rng=random.Random(44+int(blue))
    pad(m,FABRIC,x,1,161,263,151,3,7,1.5)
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
    pad(m,GLOW,x,1,241.7,235,1.45,1.5,38,.48)


def listening_desk(m,x,blue):
    """Il piano è a 89,5 cm. La parte centrale libera l'onda in rilievo."""
    pad(m,OAK,x,1,87,206,5,39.7,43,.86)
    pad(m,BRONZE,x,1,83.8,197,1.52,36.64,40,.44)
    for side in (-1,1):
        a=x+side*83
        pad(m,BRONZE,a,1,72.8,5,21,3.8,7.17,.69)
        m.rod(BRONZE,(a,174,64),(a,145,83.8),1.43)
    # La zona anteriore e i fianchi si raccordano ai piedini in gomma.
    def chassis(a,w,top,face):
        for s in (-1,1):
            for y in (144,168):
                m.rod(BLACK,(a+s*(w/2-4),y,89.5),(a+s*(w/2-4),y,91.1),2.3)
            m.box(WOOD,(a+s*(w/2-.87),156,(91+top)/2),(1.74,33,top-90.6),.61,.24)
        m.box(face,(a,156,(91+top)/2),(w-3,32,top-91),.81,.22)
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
        m.rod(BRONZE,(a+17,166,95.7),(a+17,166,100.8),3.29,24)
        m.rod(METAL,(a+19,170,100.65),(a+11.5,151,100.65),.56)
        m.rod(METAL,(a+11.5,151,100.65),(a+4,147,100.65),.56)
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
            m.rod(BLACK,(b,137.12,100.95),(b+j*1.01,137.12,102.31),.21,8)
        for i in range(12):
            m.box(BLACK,(a-16.5+3*i,157,106.06),(.94,21,.24))
            m.box(RED if i==11 else BRONZE,(a-16.5+3*i,139.42,94.25),(2.44,1.48,1.87),.25)
        # Poche custodie di dischi in orizzontale sotto l'onda di legno.
        for j,mat in enumerate((BLACK,RED,PAPER,BLUE)):
            m.box(mat,(x-4,155,89.97+j*.94),(31,31,.94),.25,rotation=(0,0,3-j*2))


def pictures(m,blue):
    # Ogni fregio occupa una sola parete. I tagli verticali condividono la proiezione.
    shots=[]
    for i in range(4):
        x=188+900*i
        reverse = bool(blue) != bool(i%2)
        s=1 if reverse else -1
        if i in (0,2):
            k = (0 if blue else 1)+(2 if i==2 else 0)
            n = 3 if (blue and i==2 or not blue and i==0) else 1
            w = 219 if n==3 else 199
            h = w*2/3
            x+=s*14
            z=161 if n==3 else 167
            for j in range(n):
                u=x+(j-(n-1)/2)*w/n
                pad(m,BLACK,u,1,z,w/n-1.48,h+1.16,4.72,7.99,.66)
                pad(m,OAK,u,1,z,w/n-1.89,h+.3,3.8,10.12,.51)
                pad(m,BLUEPRINT,u,1,z,w/n-3.63,h-1,1.1,10.94,.37)
            shots.append((x,z,w,h,k,blue))
            louvres(m,x-s*(w*.5+36),1,46,163,221,6,blue)
            # Lampada da quadro con aletta antiabbagliamento.
            for edge in (-1,1):
                m.rod(BRONZE,(x+edge*62,176,253),(x+edge*62,152,253),1.34)
            pad(m,BRONZE,x,1,253,172,4.5,8,32,1.1)
            m.box(GLOW,(x,151.8,250.64),(163,4.46,1.3),.52)
        elif (i==1)==blue:
            library(m,x,blue)
        else:
            # La forma d'onda nasce da lamelle di feltro e inserti di legno.
            for j in range(-16,17):
                xx = x+6*j
                h = 11+98*math.cos(j*.46)**2*(1-abs(j)*.047)
                h += 21*math.cos(1.7*j+blue)**2
                pad(m,(WOOD if j%5==1 else (RED if blue else BLUE)),xx,1,162,4.28,h,5.1,8.52,2.08)
            for a in (-1,1):
                monitor(m,x+a*134,169)
            listening_desk(m,x,blue)
        if i!=0 or blue:
            batten(m,x+s*175,1,173,104,.14*s)
    return shots


def image_uv(obj,shots):
    uv = obj.data.uv_layers.active
    for p in obj.data.polygons:
        if obj.data.materials[p.material_index].name!=BLUEPRINT:
            continue
        x,z,w,h,k,blue = min(shots,key=lambda e:abs(e[0]-p.center.x*100))
        for i in p.loop_indices:
            co=obj.data.vertices[obj.data.loops[i].vertex_index].co
            u = .5+(co.x*100-x)/w*(1 if blue else -1)
            v = .5+(co.z*100-z)/h
            uv.data[i].uv = ((u+k%2)*.5,(v+1-k//2)*.5)


def plant(m, fan):
    # Foglie con nervature, bordo ondulato e piega longitudinale.
    import random
    from mathutils import Vector
    rng=random.Random(622+int(fan))
    pot = TEAL if fan else RED
    for mat,r1,r2,z0,z1 in ((BLACK,18,18,0,2),(pot,18,23,2,37),(pot,23,23,37,42),
                           (BRONZE,23.2,23.2,37.4,38.2),("MI_Torba",21.2,21.2,41,42.6)):
        m.loft(mat,[[(r*math.cos(i*math.tau/48),r*math.sin(i*math.tau/48),z)
                     for i in range(48)] for z,r in ((z0,r1),(z1,r2))])
    m.collar(pot,(0,0,42),(0,0,1),23.48,21,4,48)
    count=30 if fan else 22
    for i in range(count):
        a=i*math.pi*(3-math.sqrt(5))
        front=Vector((math.cos(a),math.sin(a),0))
        side=Vector((-math.sin(a),math.cos(a),0))
        up=Vector((0,0,1))
        t=i/count
        base=front*rng.uniform(2,15)+up*42
        joint=front*(15-11*t)+up*(57+(80 if fan else 51)*t+rng.uniform(-5,5))
        mid=base.lerp(joint,.56)-front*3
        m.tube("MI_Stelo",[(*base,.73),(*mid,.56),(*joint,.41)],9)
        span=rng.uniform(5.3,8.7) if fan else rng.uniform(8.7,13.4)
        reach=rng.uniform(23,29)*(1-.5*t)
        rise=(21 if fan else 9)+t*(46 if fan else 32)
        rings=[]
        last=joint
        for q in range(13):
            f=q/12
            breadth = (.09+.91*math.sin(f*math.pi)**(.79 if fan else .5))*span
            p=joint+front*(reach*f)+side*(math.sin(f*3.1)*span*.27)+up*(rise*f-24*f*f+12*math.sin(math.pi*f))
            lateral=side*math.cos(f*.55)+front*math.sin(f*.55)
            tilt=(front*(rise-48*f+math.pi*12*math.cos(f*math.pi))-up*reach).normalized()
            fold=.20+.072*math.cos(18*f+i)
            rings.append([p+lateral*(u*breadth)+tilt*(abs(u)*breadth*fold+d)
                          for u,d in ((-1,-.12),(-.32,-.12),(0,-.12),(.32,-.12),(1,-.12),
                                      (1,.12),(.32,.12),(0,.12),(-.32,.12),(-1,.12))])
            if q>0:
                m.rod("MI_Costa",last,p,.18,6)
            last=p
        leaf=("MI_Lamina","MI_Foglia","MI_Germoglio")[i%3]
        m.loft(leaf,[ring[::-1] for ring in rings])
        # Le estremità della lamina piegata hanno lati allineati.
        # Chiuderle per fasce evita diagonali di area nulla durante l'esportazione.
        caps=m.faces[-2:]
        del m.faces[-2:],m.surface[-2:]
        for cap in caps:
            for j in range(4):
                m.face((cap[j],cap[j+1],cap[8-j],cap[9-j]),leaf)
    # La pianta resta entro 62 cm di profondità anche sotto una finestra.
    for p in m.vertices:
        p.y*=.74


def build(name):
    m = Model()
    part = name.removeprefix("SM_")
    blue = part.endswith("Cabina")
    if part.startswith("Parete"):
        wall(m,blue)
    elif part.startswith("Verde"):
        plant(m,blue)
    elif part=="QuintaMostre":
        gallery(m)
    elif part=="DogaCorsia":
        parquet(m)
    elif part=="IsolaLana":
        rug(m)
    elif part.startswith("Fregio"):
        shots=pictures(m,part.endswith("Notte"))
    elif part=="Segnastudio":
        studio_id(m)
    elif part=="TestataAli":
        m.box(BRONZE,(0,0,0),(6,185,32),1.34,.4)
        m.box(TEAL,(-3,0,0),(177,28,1),1.9,.27,4,(90,0,90))
        m.box(GLOW,(-3.55,0,12.41),(.42,156,.7))
        for s in (-1,1):
            m.rod(METAL,(-3.64,s*85,0),(-3.77,s*85,0),.78,12)
    else:
        raise ValueError(name)
    obj = m.finish(name, 67000)
    if hasattr(obj,"data"):
        if part=="DogaCorsia":
            parquet_uv(obj)
        elif part=="IsolaLana":
            rug_uv(obj)
        elif part.startswith("Fregio"):
            image_uv(obj,shots)
    return obj
