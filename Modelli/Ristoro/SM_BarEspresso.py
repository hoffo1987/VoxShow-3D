"""Macchina da bar a tre gruppi e leve, scaldatazze e macinacaffè."""

from math import sin, cos, tau, radians, degrees
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bar import (Bar, export_static, NUT, DARK, BLACK, SILVER, GOLD, TEAL, SEA, IVORY,
                 RED, GLOW)
from loose import mark


def boiler(m):
    # Scocca a doppia parete. I due piedi posteriori sono più arretrati
    # della vasca di raccolta, come nei modelli a leva da banco.
    for x in (22,130):
        for y in (407,449):
            m.post(BLACK,x,y,[(95,3.8),(96.2,3.94),(98,3.42)],16)
            m.post(SILVER,x,y,[(97.7,3.47),(100,3.47)],16)
    m.box(DARK,(76,428,101.26),(133,66,4.52),2.18,.71,4)
    m.box(SEA,(76,442,129.21),(132,38,53.42),6.31,1.76,6)
    m.front(SILVER,76,424,121,122,34,3,3.21,.43)
    m.box(TEAL,(76,436,149),(135,52,25),7.26,2.38,6)
    m.box(GOLD,(76,436,158.94),(135.5,52.67,1.31),7.44,.44,6)
    m.box(SILVER,(76,436,161.57),(130,47,1.91),4.4,.51,5)
    for s in (-1,1):
        m.front(TEAL,76+s*62,423,123,8.8,43,9.7,3.17,.71)
        for k in range(7):
            m.box(DARK,(76+s*66,444,113+k*2.7),(1,23,1.43),.36,.18)
    # Griglia inossidabile a righe su vaschetta estraibile.
    m.box(SILVER,(76,409,103.61),(127,27,2.44),2.37,.37)
    m.box(BLACK,(76,409,104.74),(122,23,.81),1.3,.24)
    for k in range(62):
        m.box(SILVER,(17+1.93*k,409,105.13),(1.2,23,.74),.54,.18)
    m.front(BLACK,76,395,101.39,55,2.51,.76,.76)
    for i in range(-4,5):
        m.front(GLOW if i<2 else RED,76+i*4.77,394.63,101.39,2.91,1.03,.21,.21)
    # Fermatazze su tre lati della piastra calda.
    for x in (15,137):
        for y in (421,454):
            m.rod(GOLD,(x,y,162),(x,y,170),.94)
    for z in (165,169.43):
        m.pipe(GOLD,.61,[(15,420,z),(15,451,z),(17,456,z),(21,458,z),
                         (131,458,z),(135,456,z),(137,451,z),(137,420,z)])
    # Lascia un varco fra i gruppi per le tazzine più vicine alle leve.
    for i,x in enumerate((21,33,56.2,65.8,86.2,95.8,119,131)):
        start = len(m.vertices)
        m.mug(x,444,162.52,IVORY,71 if i%2 else -62,n=16)
        mark(m, start, "la tazzina", "Ceramic", .135, "cylinder", radius=4.18, pull=(0, 39, 18))


def lever(m,x,k):
    # Gruppo a molla, snodo in acciaio e impugnatura tornita in noce.
    m.front(DARK,x,415.4,147.2,22,18,14.4,2.21,.71)
    m.post(SILVER,x,411,[(128,8.51),(129,8.73),(131,8.73),(132,7.77),
                        (151,7.77),(152,8.27),(154,8.27),(155,6.81)],28)
    for z in (132,149):
        m.wrap(GOLD,x,411,z,8.17,7.43,1.11,24)
    m.post(TEAL,x,411,[(133,7.84),(148.21,7.84)],28)
    m.front(BLACK,x,403.13,141,7.73,10.64,1.61,1.81,.43)
    for j in range(3):
        m.front(IVORY if j<k else RED,x+2.01*(j-1),402.11,141,1.11,6.71,.84,.52)
    m.post(GOLD,x,411,[(154,5.51),(156,5.12),(157,4.53)])
    m.post(SILVER,x,411,[(156.61,3.61),(163.71,3.61)])
    m.rod(DARK,(x-6.1,411,163.6),(x+6.1,411,163.6),3.41,16)
    for s in (-1,1):
        u=x+s*4.37
        m.rod(GOLD,(u,413,162),(u,407,171),1.51,12)
        m.rod(SILVER,(u,407,171),(x+s*1.53,402,181),1.41,12)
    m.rod(SILVER,(x-6,407,171),(x+6,407,171),1.4)
    m.rod(DARK,(x,403,179),(x,398,187),2.12)
    m.tube(NUT,[(x,y,z,r) for y,z,r in ((401,182,2.14),(399,185,3.21),
                                        (396,190,3.52),(395,192,2.83),(394.54,193,1.67))],18)
    # Portafiltro, bocchette e impugnatura con ghiera.
    m.post(DARK,x,411,[(121.21,4.32),(122,5.66),(125,7.43),(127.81,7.43),(128.1,6.8)])
    m.wrap(GOLD,x,411,127.6,7.74,7.14,.91)
    for s in (-1,1):
        m.pipe(SILVER,.77,[(x,411,122),(x+s*2.14,409,120.46),
                          (x+s*2.14,409,118.31)])
    for mat,start,end,r in ((SILVER,4,10,1.67),(GOLD,9,11.1,2.17),(BLACK,11,26,2.41)):
        m.rod(mat,(x+.51*start,411-.81*start,125),
                   (x+.51*end,411-.81*end,125),r,16)
    # Bracci torniti, ghiera di chiusura e terminale in noce lucidato.
    for d,length,r,slot in ((10,.96,2.41,GOLD),(12,.46,2.71,SILVER),
                            (22,.66,2.61,GOLD),(24,1.44,2.61,NUT),(25.41,1.71,2.37,NUT),
                            (27,.46,1.47,SILVER)):
        m.rod(slot,(x+.51*d,411-.81*d,125),
                   (x+.51*(d+length),411-.81*(d+length),125),r,16)
    for h in (123.41,126.41,130.71):
        m.rim(SILVER,x,411,h,8.61 if h>128 else (7.41 if h>125 else 6.61),.3,24)
    for j in range(12):
        t=tau*j/12
        u,v=x+7.61*cos(t),411+7.61*sin(t)
        m.post(DARK,u,v,[(127.9,.61),(129.41,.61)],6)
    for s in (-1,1):
        m.rod(SILVER,(x+s*5.61,411,163.6),(x+s*6.67,411,163.6),2.51)
        m.rod(GOLD,(x+s*6.61,411,163.6),(x+s*7.31,411,163.6),1.71,6)
        m.post(GOLD,x+s*2.14,409,[(118,1.01),(119.21,1.01)],12)
        m.rod(SILVER,(x+s*4.11,407,171),(x+s*5.81,407,171),1.96,12)
        for h in (140.11,154.41):
            m.pin(x+s*9.41,408.17,h,.83,26*k)
    m.rod(GOLD,(x,401.11,182),(x,400.43,183.17),2.71,16)
    m.rod(GOLD,(x,396.77,188.71),(x,396.44,189.24),3.58,20)
    # Erogazione conclusa. La crema viaggia nella tazzina e non resta un getto
    # sospeso sotto il portafiltro quando qualcuno porta via il caffè.
    start = len(m.vertices)
    m.mug(x,409,105.49,IVORY if k!=2 else SEA,184 if k==1 else 156,k==1)
    mark(m, start, "il caffè" if k == 1 else "la tazzina", "Ceramic",
         .17 if k == 1 else .135, "cylinder", radius=4.18, pull=(0, 26, 0))


def pressure(m,x,angle):
    m.knob(DARK,x,147,[(411,8.7),(409,8.7),(407.76,8.16)],32)
    m.collar(GOLD,(x,407.67,147),(0,1,0),7.91,6.96,1.31,32)
    m.wheel(IVORY,x,408,147,7.21,.68)
    for j in range(-11,12):
        t=j*.197
        m.front(RED if j>6 else BLACK,x+5.73*sin(t),407.21,147+5.73*cos(t),
                .28,1.64 if j%3==0 else .9,.27,a=-degrees(t))
    m.collar(BLACK,(x,407.16,147),(0,1,0),7.26,6.74,.51,40)
    for j in range(3):
        start=(-1.93,-.7,.9)[j]
        end=(-.76,.84,2.09)[j]
        m.pipe((DARK,SEA,RED)[j],.19,[(x+4.41*sin(t),407.07,147+4.41*cos(t))
                  for t in (start+(end-start)*i/9 for i in range(10))],6)
    m.front(TEAL,x,407.17,142.67,5.61,1.87,.41,.41,.13)
    # La scala in bar è stampata in gioco sul cartiglio verde.
    a=radians(angle)
    m.front(DARK,x+1.71*sin(a),406.97,147+1.71*cos(a),.46,7.77,.41,a=-angle)
    m.wheel(GOLD,x,406.82,147,1.16,.52)
    m.pin(x,406.34,147,.67,angle)


def steam(m,s):
    x=76+s*51
    m.knob(SILVER,x,132,[(423,4.17),(416,4.17),(413,3.3),(411,3.3)])
    m.knob(BLACK,x,132,[(413,4.76),(410,5.),(409,4.52)])
    for j in range(12):
        t=tau*j/12
        m.wheel(DARK,x+4.96*cos(t),412.11,132+4.96*sin(t),.67,3,8)
    m.wheel(RED if s<0 else SEA,x,409.31,132,2.61,.71)
    m.pipe(SILVER,1.03,[(x,415,131),(x,415,126),(x+3*s,412,124),
               (x+8*s,401,121),(x+9*s,397,118),(x+9*s,397,110)],12)
    m.rod(BLACK,(x+3*s,412,124),(x+7*s,403.2,121.6),1.47,12)


    # Dado esagonale, collare isolante e terminale filettato della lancia.
    m.collar(GOLD,(x,409,132),(0,1,0),3.51,2.61,1.21,20)
    m.wheel(IVORY,x,408.67,132,.83,.33)
    m.post(DARK,x,415,[(125,2.17),(128.74,2.17)],6)
    x+=s*9
    m.post(GOLD,x,397,[(109.67,.84),(110,1.26),(111.31,1.31),(111.91,.91)],14)
    for h in (113.71,116.41):
        m.rim(DARK,x,397,h,1.01,.31,12)


def plumbing(m):
    # Mandata e ritorno in rame al collettore, sotto la carenatura.
    m.front(DARK,76,422.21,117,73,18.3,.87,2.31,.27)
    for k in range(5):
        m.front(SILVER,76,421.53,111.31+k*2.81,70,1.61,.91,.74,.24)
    for s in (-1,1):
        for k in range(2):
            x=76+s*(14+3.46*k)
            h=117.41+4.41*k
            m.pipe(GOLD,1.11,[(x,416,140),(x,416,h+2),(x+s*1.73,416,h),
                (x+s*8.74,416,h),(x+s*10,417,h),(x+s*10,422,h)],12)
            m.post(SILVER,x,416,[(131.71,1.47),(136.71,1.47)],6)
            m.post(DARK,x,416,[(125,1.37),(127.37,1.37)],12)
            m.wheel(SILVER,x+s*10,422,h,1.91,2.17,6)
        x=76+s*52
        m.front(DARK,x,422,114.81,5.17,14.31,1.21,1.87,.51)
        m.front(SEA,x,421.31,113.41,2.83,10.97,.41,1.31)
        for j in range(5):
            m.front(IVORY,x+1,421.11,109.61+2.21*j,1.61,.39,.33)
        for z in (138.26,157.11):
            m.front(GOLD,76+s*56,409.86,z,11.31,1.14,1.03,.48,.21)
    # Interruttore generale e spie di servizio, a fianco del livello.
    for s in (-1,1):
        x=76+s*15
        m.front(SEA,x,409.81,147,6.51,16,1.41,1.31,.54)
        for j in range(3):
            m.wheel(GOLD,x,409.61,142+5*j,1.93,1.44)
            m.wheel((RED,BLACK,GLOW)[(j+int(s))%3],x,408.31,142+5*j,1.36,.71,12)
    for x in (24,128):
        m.front(NUT,x,394.96,101.41,16.61,2.83,1.14,1.31,.43)
        for s in (-1,1):
            m.pin(x+s*6.21,394.46,101.41,.61,42)
    m.front(GOLD,76,395,103.11,123,.56,.47,.21,.11)


def grinder(m):
    # Serbatoio conico in metallo smaltato e dosatore a leva.
    x,y=-56,436
    m.box(DARK,(x,y-6,97),(35,46,4),3.27,.78,4)
    m.post(TEAL,x,y,[(99,14),(101,14),(108,11),(126,11),(131,14),(137,14)],28)
    m.wrap(GOLD,x,y,136.41,14.46,13.61,1.41)
    m.post(BLACK,x,y,[(136,11.51),(141,11.51),(142,7.43)])
    for j in range(24):
        t=j*tau/24
        u,v=x+11.52*cos(t),y+11.52*sin(t)
        m.rod(SILVER,(u,v,137),(u,v,140.03),.36,6)
    m.post(SEA,x,y,[(141,6.25),(143,6.42),(153,14.56),(163,14.56)],32)
    m.post(NUT,x,y,[(162,14.41),(163,15),(164.73,14.71),(165.37,12.41)],32)
    m.post(GOLD,x,y,[(165,2.41),(167.27,2.31)])
    m.post(DARK,x,419,[(116,5.51),(123,9.26),(137,9.26),(138,8)],24)
    m.wrap(SILVER,x,419,133,9.61,8.93,6.51)
    m.rod(SILVER,(x,414,127),(x+13,405,127),.94)
    m.rod(NUT,(x+12,406,127),(x+17,402,127),1.81)
    start = len(m.vertices)
    m.post(SILVER,x,416,[(99,5),(100,5.41),(111,6.21),(111.51,5.77),(100,4.74)])
    m.post(NUT,x,416,[(105,5.44),(107,5.62)])
    mark(m, start, "il bicchiere dosatore", "Metal", .18, "cylinder", radius=5.78, pull=(0, 17, 0))


    # Interruttore, indice di macinatura e fermo del dosatore.
    m.rim(GOLD,x,436,153.37,14.47,.36)
    m.rim(GOLD,x,436,161.41,14.47,.41)
    m.front(BLACK,x,421.44,157.46,9.41,5.76,1.53,1.41,.31)
    for i in range(-3,4):
        m.front(IVORY if i else RED,x+i,420.51,157.46,.51,2.74 if i%2 else 4.31,.54)
    m.collar(GOLD,(x,409.67,128),(0,1,0),4.61,3.54,.87,20)
    m.wheel(TEAL,x,410.64,128,3.61,1.37)
    m.front(IVORY,x,409.21,128,.78,5.71,.66,a=34)
    for s in (-1,1):
        m.pipe(SILVER,.64,[(x+s*4.41,428,114),(x+s*7.14,424,114),
                           (x+s*7.14,413,114),(x+s*6.61,411,115)],10)
    m.wheel(DARK,x-9,426,108,2.21,3.71)
    m.wheel(RED,x-9,422.61,108,1.74,1.14)


def tools(m):
    # Lattiera cava con beccuccio ricavato dalla parete e manico a nastro.
    x,y=-6,418
    start = len(m.vertices)
    rings=[]
    for z,r,f in ((95,5.3,0),(95.6,6.1,0),(97.2,6.3,0),(105,5.4,0),
                  (108,5.3,.27),(111,5.5,1),(111,5.1,1),(108,4.9,.27),
                  (105,5.,0),(97,5.91,0),(95.71,5.11,0)):
        section=[]
        for j in range(32):
            a=tau*j/32
            lip=f*max(0,-cos(a))**15
            section.append((x+r*cos(a)-3.4*lip,y+r*sin(a),z+1.71*lip))
        rings.append(section)
    m.loft(SILVER,rings)
    m.pipe(SILVER,.73,[(x+5,y,109),(x+8.41,y,109),(x+9.54,y,107.91),
                        (x+9.54,y,101.41),(x+8,y,99),(x+5.61,y,99)],12)
    m.post(IVORY,x,y,[(100,5.56),(101.37,5.46)])
    for i in range(6):
        m.front(DARK,-6,412.48-.101*(5-i),100.3+i*1.4,1.31 if i%2 else 2.46,.13,.23)
    mark(m, start, "la lattiera", "Metal", .37, "hull")
    x,y=-8,439
    start = len(m.vertices)
    m.post(BLACK,x,y,[(95,6),(95.81,6)])
    mark(m, start, "la base del pressino", "Plastic", .048, "cylinder", radius=6)
    start = len(m.vertices)
    m.post(SILVER,x,y,[(95.81,4.2),(98.2,4.2),(98.87,2.1),(99.46,2.1)])
    m.post(NUT,x,y,[(99,2.5),(100,2.71),(103,1.81),(106,3.54),(107,3.81),
                    (108.54,3.51),(109.21,2.11)])
    m.wrap(GOLD,x,y,99.81,2.83,2.2,.73)
    mark(m, start, "il pressino", "Metal", .42, "cylinder", radius=4.15)


def coffee(m):
    # Campione della tostatura. La nervatura di ogni chicco separa le due valve.
    first=len(m.vertices)
    x,y=-33.16,408.74
    m.post(GOLD,x,y,[(95,5.76),(95.81,6.17),(99.76,8.94),(100.41,8.91),
                     (100.67,8.54),(99.93,8.31),(96.02,5.48)],36)
    m.rim(DARK,x,y,95.54,5.94,.26,32)
    m.rim(GOLD,x,y,100.51,8.79,.27,32)
    m.post("MI_Terra",x,y,[(96.01,5.16),(99.56,8.13),(100.41,7.23),(101.05,4.31)],32)
    for i in range(59):
        a=2.4*i
        r=7.21*((i+.5)/59)**.5
        u,v=x+r*cos(a),y+r*sin(a)
        z=100.95-.024*r*r+.09*sin(i*8)
        start=len(m.vertices)
        for s in (-1,1):
            rows=[]
            for t,k in ((-.95,.27),(-.66,.84),(-.21,1),(.48,.94),(.86,.61),(.99,.16)):
                rows.append([(u+.99*t,v+s*(.285+.28*cos(b))*k+.062*sin(t*4),
                              z+.51*k*sin(b)+t*.17) for b in (j*tau/8 for j in range(8))])
            m.loft(NUT if i%7==3 else "MI_Terra",rows)
        m.yaw(start,u,v,136*i)
    # Luce di 10,6 cm tra macinino e montante. Il campione ha un diametro di 9,4 cm.
    for p in m.vertices[first:]:
        p.x=x+(p.x-x)*.524
        p.y=y+(p.y-y)*.524
        p.z=95+(p.z-95)*.524
        if not (-38.5<p.x<-27.86 and 400<p.y<482):
            raise ValueError("Campione fuori dal vano del macinino")
    mark(m, first, "la ciotola di chicchi di caffè", "Metal", .14, "cylinder", radius=4.53)
    for s in (-1,1):
        m.pin(76+s*31,394.88,101.26,.89,41*s)
        m.pin(76+s*56,394.88,101.26,.89,13*s)


def build(name):
    m=Bar()
    boiler(m)
    plumbing(m)
    for i,x in enumerate((46,76,106)):
        lever(m,x,i+1)
    for s in (-1,1):
        pressure(m,76+s*52,11+48*s)
        steam(m,s)
    grinder(m)
    tools(m)
    coffee(m)
    return m.finish(name,81000)


if __name__ == "__main__":
    export_static(__file__,build)
