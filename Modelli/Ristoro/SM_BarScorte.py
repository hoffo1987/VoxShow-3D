"""Bottiglieria, scatole della miscela e sala di preparazione."""

from math import sin, cos, pi, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bar import (Bar, export_static, NUT, DARK, BLACK, SILVER, GOLD, TEAL, SEA, IVORY,
                 RUST, PAPER, RED, HONEY, WEAVE, FELT)


def syrup(m,x,y,h,s,color,band):
    # Bottiglia con spalle arrotondate, collarino, capsula e fascetta.
    m.post(color,x,y,[(h+s*z,s*r) for z,r in ((0,3.54),(.36,4.27),(1.2,4.47),
        (16.21,4.47),(17.92,4.21),(19.14,3.28),(20.47,2.1),(21.72,1.56),
        (27.17,1.56),(27.41,1.87),(28.51,1.87))],20)
    m.post(band,x,y,[(h+5.23*s,4.56*s),(h+14.41*s,4.56*s)])
    m.post(GOLD,x,y,[(h+25.67*s,1.69*s),(h+28.75*s,1.96*s)])
    m.wrap(TEAL if band==IVORY else GOLD,x,y,h+6*s,4.61*s,4.47*s,.39*s,16)
    m.wrap(TEAL if band==IVORY else GOLD,x,y,h+13.67*s,4.61*s,4.47*s,.39*s,16)
    m.wheel(TEAL if band==IVORY else IVORY,x,y-4.11*s,h+9.84*s,2.24*s,.74*s,12)
    m.front(band,x,y-4.89*s,h+9.84*s,1.53*s,2.45*s,.21,.53,a=-31)


def jar(m,x,y,z,h,slot,r):
    m.post(slot,x,y,[(z,r-.73),(z+.74,r),(z+h-5.73,r),
                     (z+h-3.81,r-1.11),(z+h-2,r-1.11)])
    m.post(NUT,x,y,[(z+h-3.41,r),(z+h-1.87,r),(z+h-1.53,r-1)])
    m.wrap(GOLD,x,y,z+h-3.24,r+.11,r-.46,.36)
    m.post(GOLD,x,y,[(z+h-1.77,1.64),(z+h,1.43)],12)
    m.front(PAPER,x,y-r+.61,z+h*.43,1.24*r,h*.31,1.61,.62,.18)
    m.front(DARK,x,y-r-.3,z+h*.45,r*.63,.58,.41)
    m.front(DARK,x,y-r-.3,z+h*.4,r*.83,.36,.41)


def tins(m):
    # La raccolta dei caffè occupa il pensile sopra il macinino.
    for i,slot in enumerate((TEAL,RUST,TEAL,IVORY)):
        x=-121+i*25
        jar(m,x,446,174,31+i%2*4.11,slot,10.43)
        m.front(DARK,x,436.11,198,2.61,6.51,1.97,.64)
        m.front(GOLD,x,435,198,1.27,5.41,.84,.57)
    for k in range(6):
        x=-124+16.44*k
        slot=(RUST,PAPER,TEAL)[k%3]
        # Le buste piegate sono prismi a sezione variabile con saldatura.
        h=219
        loops=[]
        for z,w,d in ((0,12,8),(2,13,9),(16,13.4,8),(22,12,2.81),(24,13.7,.76)):
            loops.append([(x+a*w,446+b*d,h+z) for a,b in
                          ((-.5,-.4),(-.38,-.5),(.38,-.5),(.5,-.4),
                           (.5,.4),(.38,.5),(-.38,.5),(-.5,.4))])
        m.loft(slot,loops,False)
        m.box(DARK,(x,446,243),(14,1.11,1.23))
        m.front(IVORY,x,441.82,230,8.71,7.16,1.11,.61)
        m.front(GOLD,x,441.17,231,6.21,1.36,.41)
        m.front(DARK,x,441.17,229,4.36,.47,.41)
    # La seconda fila delle bottiglie arretra per lasciar passare il bordino.
    palette=(TEAL,RED,RUST,HONEY,SEA,TEAL,HONEY,NUT,RED,SEA,RUST)
    for j,c in enumerate(palette):
        x=194+13.41*j
        syrup(m,x,441+4.41*(j%3),144,(1.13,1.27,1.07,.97)[j%4],c,
              IVORY if j%3!=1 else TEAL)
    for j,c in enumerate((RED,TEAL,RUST,TEAL)):
        x=208+34*j
        jar(m,x,448,228,19+3*(j%2),c,11.44)


def porcelain(m):
    # Quattro pile di piattini con il piede ad anello. Le tazze da tè
    # sono separate dalle tazzine da caffè.
    for k in range(4):
        x=196+20*k
        for j in range(5+k%2):
            z=190+.54*j
            m.post(IVORY,x,444,[(z,4.21),(z+.47,6.34),(z+1.87,8.77),
                        (z+2.01,8.63),(z+.71,5.82),(z+.46,4.)],16)
        m.mug(x,444,z+.46,TEAL if k%2 else IVORY,17*k)
    for i in range(2):
        for j in range(3):
            x=286+19.81*j
            y=436+17*i
            m.post(IVORY,x,y,[(190,4.31),(192,4.61),(196,6.47),(201,6.71),
                (207,3.21),(211,2.61),(213,3.41),(213.34,2.84),
                (208.41,2.21),(206,2.67)],18)
            m.wrap(TEAL if j%2 else RUST,x,y,198.43,6.83,6.48,2.17,16)
            m.pipe(IVORY,.67,[(x+5,y,195),(x+8.41,y,196),(x+9,y,200),
                (x+8.14,y,203.11),(x+5,y,204)])


def sink(m):
    # Lavello con gocciolatoio a coste e rubinetto a collo di cigno.
    x=249
    m.box(SILVER,(x,430,95.67),(95,47,1.47),3.41,.46,4)
    m.box(DARK,(x-15,430,96.37),(57,41,.86),5.41,.27,5)
    m.box(BLACK,(x-15,430,96.91),(51,36,.44),4.21,.17,4)
    m.post(SILVER,x-15,430,[(97.01,4.81),(97.33,4.81)],18)
    for k in range(7):
        a=k*tau/7
        m.post(BLACK,x-15+2.84*cos(a),430+2.84*sin(a),[(97.18,.83),(97.46,.83)],8)
    for k in range(7):
        m.box(SILVER,(x+18+k*4,430,96.36),(1.67,35,1.26),.81,.31)
    for dx in (-29,-15,-1):
        m.post(SILVER,x+dx,458,[(95,4.21),(96,4.31),(97.42,3.45),(102.36,2.41)])
        if dx!=-15:
            m.rod(GOLD,(x+dx-4,458,102.4),(x+dx+4,458,102.4),1.31)
            m.rod(GOLD,(x+dx,454,102.4),(x+dx,462,102.4),1.31)
            m.post(RED if dx==-29 else SEA,x+dx,458,[(103.41,1.53),(104.04,1.32)],12)
    m.pipe(SILVER,1.41,[(234,458,102),(234,458,120)]+
           [(234,447+11*cos(a),121+11*sin(a)) for a in (pi*k/16 for k in range(17))]
           +[(234,436,115)],14)
    m.post(GOLD,234,436,[(113.87,2.41),(117,2.14)])
    for i in range(4):
        m.box(FELT if i%2 else WEAVE,(316,437,96.54+i*3),(25,32,3.11),2.71,1.26,4)
        m.box(IVORY,(310,436.81,96.54+i*3),(1.87,32.31,3.21),.82,.51,2)


def press(m):
    # Spremiagrumi a leva con bicchiere e vaschetta di raccolta.
    x=-114
    m.box(DARK,(x,432,97.33),(31,39,4.64),3.61,.81)
    m.box(RED,(x,432,99.81),(30,37,2.51),3.61,.81)
    for s in (-1,1):
        m.rod(SILVER,(x+s*8,444,100),(x+s*8,444,151),1.86,16)
    m.box(RED,(x,442,147),(23,11,8),2.44,.61)
    m.box(DARK,(x,444,118),(20,6.14,4.27),1.16,.41)
    m.box(DARK,(x,434,118),(15,24,3),1.16,.41)
    m.post(SILVER,x,426,[(117,4),(118,5),(122,11),(123.51,11.41),
                        (123.61,10.64),(119.51,5.73)])
    m.post(HONEY,x,426,[(119,5.6),(122,5.3),(126,4.21),(128,2.74),(129,.92)])
    m.rod(SILVER,(x-6,426,143.41),(x+6,426,143.41),1.51)
    m.post(RED,x,426,[(134,10.77),(136,10.51),(141,7.33),(143,3.8),(144,2)])
    m.rod(GOLD,(x-11,445,149),(x+11,445,149),2.41,18)
    for s in (-1,1):
        m.rod(SILVER,(x+s*5,445,149),(x+s*5,418,141),1.26)
    m.rod(BLACK,(x-8,418,141),(x+8,418,141),2.14,16)
    m.rod(GOLD,(x,426,142),(x,426,144),2.11)
    m.post(IVORY,x,426,[(101,4.61),(112,5.61),(112.31,5.31),(102,4.21)])
    for k in range(3):
        m.post(HONEY,-90,417+10.41*k,[(95,2.81),(97,4.14),(99.21,4.87),
               (102.41,4.41),(104.81,2.41),(105,1.4)],14)


def build(name):
    m=Bar()
    tins(m)
    porcelain(m)
    sink(m)
    press(m)
    return m.finish(name,70000)


if __name__ == "__main__":
    export_static(__file__,build)
