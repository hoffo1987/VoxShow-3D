"""Scala della cabina di proiezione. In Blender si scende da Y −240 a Y +240.

Origine nel pavimento della cabina, rotazione nulla. La pedata inferiore
copre la quota della platea fra Y 216 e 240. Sotto quel tratto il supporto
visibile deve rimanere almeno 1,62 cm sotto il piano finito.
"""

from math import cos, sin, pi
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


runner, felt = "MI_Petrolio", "MI_Parete"
iron, rubber = "MI_Metallo", "MI_Tela"
brass, satin = "MI_Ottone", "MI_Alluminio"
walnut, grip, lens = "MI_Noce", "MI_Legno", "MI_Opale"
axis = 228
sides = (-1,1)


def slope(y):
    return -180-.75*y


def beam(m, mat, x, width, y, z, profile, roll=0):
    """Estruso lungo X con profilo YZ e smusso opzionale sui tagli di testa."""
    sections = [(-width/2,1),(width/2,1)]
    if roll:
        sections = [(-width/2,.84),(-width/2+roll,1),
                    (width/2-roll,1),(width/2,.84)]
    yc = sum(a for a,b in profile)/len(profile)
    zc = sum(b for a,b in profile)/len(profile)
    m.loft(mat,[[(x+dx,y+yc+(a-yc)*s,z+zc+(b-zc)*s) for a,b in profile]
                for dx,s in sections],bool(roll))


def guide(m,x,y,z,landing):
    # La cartuccia è arretrata nella gola superiore del paragradino.
    # Il vetro inclinato è visibile sia scendendo che risalendo.
    if landing:
        y += .82
    beam(m,iron,x,16.9,y,z,[(-.33,-2.61),(.89,-2.69),(1.24,-2.52),
          (1.29,-1.82),(.92,-1.12),(.08,-.29),(-.64,-.14),(-.82,-.41)],.13)
    beam(m,lens,x,14.18,y,z,[(.06,-1.35),(.78,-1.97),(1.19,-1.71),
          (1.26,-1.32),(1.06,-.81),(.55,-.33),(.04,-.19),(-.21,-.47)],.29)
    for dx in (-4.65,0,4.65):
        beam(m,rubber,x+dx,.41,y,z,[(-.18,-.56),(1.11,-1.85),(1.33,-1.74),
             (1.22,-1.24),(.48,-.41),(-.15,-.21)])
    for s in sides:
        m.rod(satin,(x+s*7.8,y+.41,z-1.6),(x+s*7.8,y+.99,z-1.02),.37,10)
        m.rod(rubber,(x+s*7.8,y+.89,z-1.12),(x+s*7.8,y+1.02,z-.99),.15,6)
    if not landing:
        # Seconda finestra caricabile dall'alto. L'apertura sulla pedata
        # resta leggibile in discesa, quando il fronte non è più visibile.
        m.box(satin,(x,y-2.42,z-.208),(16.65,2.156,.234),.49,steps=2)
        m.box(rubber,(x,y-2.42,z-.16),(14.84,1.92,.201),.63,steps=1)
        m.box(lens,(x,y-2.42,z-.134),(14.24,1.36,.196),.56,steps=2)
        for dx in (-4.65,0,4.65):
            m.box(iron,(x+dx,y-2.42,z-.116),(.31,1.87,.21))


def edge(m,y,z,landing):
    # Risvolto metallico e rompigoccia. Si interrompe per le due cassette
    # laterali, il fondo in gomma resta continuo dietro ai vetri.
    m.box(rubber,(axis,y+.22,z-2.79),(138.1,.43,2.25),.19)
    lower = [(.24,-4.04),(1.17,-4.06),(1.39,-3.91),(1.41,-3.42),
             (1.25,-3.21),(1.24,-3.04),(1.42,-2.88),(1.4,-2.59),(.29,-2.54)]
    beam(m,satin,axis,138.3,y,z,lower,.18)
    profile = [(.03,-2.7),(1.35,-2.64),(1.46,-2.43),(1.47,-1.74),
               (1.4,-1.19),(1.18,-.78),(.88,-.43),(.49,-.19),(.03,-.078)]
    for x,w in [(-66.75,4.68),(0,94.82),(66.75,4.68)]:
        beam(m,satin,axis+x,w,y,z,profile,.17)
    for s in sides:
        guide(m,axis+56*s,y,z,landing)
    m.rod(brass,(159.18,y+1.288,z-3.13),(296.82,y+1.288,z-3.13),.125,7)
    if landing:
        return
    # Cassero arretrato di cinque centimetri con quattro coste antiscivolo
    # in elastomero. Le sommità sono allo stesso livello del tappeto.
    m.box(iron,(axis,y-2.46,z-.87),(138.35,5.55,1.43),.34)
    for i in range(4):
        width = 94.84 if i in (1,2) else 133.7
        beam(m,rubber,axis,width,y-.68-1.16*i,z,
             [(-.47,-.47),(.47,-.47),(.44,-.18),(.31,-.046),
              (.13,0),(-.13,0),(-.31,-.046),(-.44,-.18)],.26)
    for s in sides:
        x = axis+s*68
        m.box(satin,(x,y-2.51,z-.28),(1.83,5.15,.45),.41)
        m.rod(iron,(x,y-2.51,z-.24),(x,y-2.51,z-.027),.48,10)


def step(m,index):
    # L'alzata è dietro la pedata relativa, verso la cabina. Il primo
    # risvolto chiude la soglia del pianerottolo, l'ultimo è a quota −360.
    y = -240+24*index
    z = -18*(index+1)
    if index < 19:
        m.box(iron,(axis,y+12,z-10.08),(139.3,23.96,17.92))
    else:
        m.box(iron,(axis,y+11.96,z-1.35),(139.25,24.02,.52))
    m.box(walnut,(axis,y+.49,z+7.86),(138.18,.92,15.92),.27)
    m.box(felt,(axis,y+1.016,z+7.35),(117.58,12.94,.39),.72,rotation=(90,0,0))
    m.box(rubber,(axis,y+1.21,z+.49),(138.37,.96,1.18),.35)
    center = y+9.87 if index < 19 else y+11.97
    length = 18.39 if index < 19 else 22.58
    m.box(runner,(axis,center,z-.72),(119.26,length,1.44),.59,.23,2)
    for s in sides:
        m.box(walnut,(axis+s*64.48,center,z-.75),(9.82,length+.08,1.45),.34,.16,1)
        m.box(iron,(axis+s*59.56,center,z-.28),(1.17,length-.13,.5),.24)
        m.box(brass,(axis+s*59.56,center,z-.16),(.38,length-.15,.283),.14)
        m.rod(satin,(axis+s*59.22,y+1,z+1.04),(axis+s*59.22,y+1,z+14.02),.23,7)
        # La cimosa risale sul fronte. Un doppio filetto e il risvolto
        # più scuro del tappeto accompagnano la salita nei due sensi.
        for mat,dx,w,top in ((felt,53,6.91,.083),(rubber,48.48,1.18,.065),
                             (grip,47.08,.48,.052)):
            m.box(mat,(axis+s*dx,center,z+top-.12),(w,length-.37,.24),.21,0,1)
            m.box(mat if mat!=felt else runner,(axis+s*dx,y+1.198,z+7.61),
                  (w,12.46,.21),.19,0,1,(90,0,0))
        # Rosette di fissaggio sulle testate a taglio radiale.
        for h in (3.4,11.86):
            x = axis+s*64.04
            m.rod(iron,(x,y+.83,z+h),(x,y+1.13,z+h),1.01,12)
            m.rod(brass,(x,y+1.08,z+h),(x,y+1.19,z+h),.69,10)
            m.rod(rubber,(x,y+1.16,z+h),(x,y+1.23,z+h),.285,6)
    m.rod(iron,(168.5,y+1.26,z+13.23),(287.5,y+1.26,z+13.23),.46,10)
    # Barra fermatappeto alla base dell'alzata.
    m.rod(satin,(170,y+1.92,z+1.44),(286,y+1.92,z+1.44),.76,12)
    for s in sides:
        x = axis+55.56*s
        m.collar(brass,(x,y+1.92,z+1.44),(1,0,0),1.13,.69,2.38,14)
        m.box(iron,(x,y+2.1,z+.41),(3.45,3.98,.8),.54,.18)
    edge(m,y,z+18,index==0)
    if index == 19:
        m.box(satin,(axis,239.36,z-.47),(138.31,1.28,.94),.41,.2,2)


def skirt(m,side):
    # Zoccolo inclinato a tre strati. I tagli alle estremità sono verticali
    # per seguire la rampa senza oltrepassare il filo delle pareti.
    def strip(mat, profile):
        # Un modulo per coppia di pedate e giunto da 1,2 mm a ogni taglio.
        # I bordi sottili non generano più triangoli lunghi oltre cinque metri.
        for i in range(10):
            start = -239.89 if i == 0 else -240 + 48*i + .06
            end = 239.89 if i == 9 else -240 + 48*(i+1) - .06
            rings = []
            for y in ((start,211.8,end) if i == 9 else (start,end)):
                row = [(axis+side*(72-d),y,slope(y)+(max(h,0) if y==239.89 else h))
                       for d,h in profile]
                rings.append(row if side>0 else row[::-1])
            m.loft(mat,rings,False)

    strip(iron,[(0,-21),(2.9,-21.03),(3.06,22.64),(.07,22.61)])
    strip(walnut,[(2.82,-20.3),(3.58,-20.26),(3.67,19.22),
                  (3.53,19.49),(3.19,19.62),(2.76,19.59)])
    strip(satin,[(2.26,20.23),(3.51,20.2),(3.76,20.47),(3.79,22.74),
                 (3.58,23.05),(3.08,23.32),(.21,23.28),(.19,22.39)])
    strip(brass,[(3.66,20.94),(3.86,21.02),(3.85,21.44),(3.67,21.53)])
    strip(rubber,[(3.46,4.4),(3.84,4.46),(3.97,4.72),(3.95,6.11),
                  (3.79,6.28),(3.48,6.31)])
    for i in range(10):
        y = -217.35+i*48
        x = axis+side*(72-3.58)
        h = slope(y)+16.3
        m.rod(iron,(x+.18*side,y,h),(x-.11*side,y,h),.77,12)
        m.rod(satin,(x+.09*side,y,h),(x-.19*side,y,h),.57,10)
        m.rod(rubber,(x-.12*side,y,h),(x-.23*side,y,h),.24,6)


def rail(m,side):
    # La tangente in discesa è (0,.8,-.6), la normale verso l'alto (0,.6,.8).
    # I due gomiti rientrano nella parete senza oltrepassare la soglia.
    wall = 297.5 if side>0 else 156
    x = wall-side*9.1
    height = 91
    tangent = (0,.8,-.6)

    def at(y,d=0,h=0):
        return x, y+.8*d+.6*h, slope(y)+height-.6*d+.8*h

    for start,end in [(-230.2,-79.77),(-79.72,79.77),(79.82,225.2)]:
        m.tube(grip,[(*at(y),2.36) for y in (start,end)],24)
        m.rod(iron,at(start,h=-2.05),at(end,h=-2.05),.48,10)
        # Filetto scuro sul lato interno del corrimano.
        m.rod(walnut,(x-2.27*side,*at(start,h=.29)[1:]),
              (x-2.27*side,*at(end,h=.29)[1:]),.286,9)
    for y in (-79.74,79.79):
        m.collar(satin,at(y),tangent,2.52,2.23,1.58,24)
        m.collar(brass,at(y),tangent,2.58,2.38,.54,24)
        for d in (-1.39,-1.03,1.03,1.39):
            m.collar(iron,at(y,d),tangent,2.428,2.28,.162,20)
    for end in sides:
        y = 225 if end>0 else -230
        bend = []
        for j in range(10):
            a = pi*j/18
            _,u,z = at(y,end*5.7*sin(a))
            bend.append((x+side*5.7*(1-cos(a)),u,z,2.31))
        bend.append((wall-.59*side,u,z,2.29))
        m.tube(satin,bend,18)
        m.collar(brass,at(y,-end*.88),tangent,2.49,2.21,1.93,24)
        m.tube(iron,[(wall-side*d,u,z,r) for d,r in
                     [(0,3.98),(.45,3.98),(.76,3.78),(.95,3.43),(1.2,2.54)]],24)
        m.collar(satin,(wall-side*.94,u,z),(1,0,0),3.37,2.45,.32,20)

    for y in (-206,-122,-38,50,130,214):
        # Contropiastra scura, rosetta tornita, tre brugole e mensola piegata.
        _,uy,uz = at(y,h=-10.64)
        def anchor(d,r):
            return wall-side*d,uy,uz,r
        m.tube(rubber,[anchor(0,4.52),anchor(.37,4.56),anchor(.56,4.41)],20)
        m.tube(satin,[anchor(.44,4.29),anchor(.83,4.26),anchor(1.09,4.03),
                      anchor(1.23,3.77),anchor(1.24,2.35),anchor(1.42,2.04),
                      anchor(1.57,1.66)],24)
        m.collar(iron,(wall-1.6*side,uy,uz),(1,0,0),1.85,1.22,.47,16)
        for j in range(3):
            a = j*2*pi/3
            def screw(d):
                return wall-side*d,uy+3.19*sin(a),uz+3.19*cos(a)
            m.rod(iron,screw(1.02),screw(1.36),.59,12)
            m.rod(rubber,screw(1.28),screw(1.42),.29,6)
        path = [anchor(1.38,1.14),anchor(4.65,1.13)]
        for j in range(7):
            a = j*pi/12
            h = -10.64+3.32*(1-cos(a))
            _,v,w = at(y,h=h)
            path.append((x+side*3.32*(1-sin(a)),v,w,1.14))
        path.append((*at(y,h=-3.27),1.14))
        m.tube(iron,path,14)
        # Sella e fascette di serraggio satinate sotto il corrimano.
        m.tube(satin,[(*at(y,h=h),r) for h,r in
                      [(-4.42,1.29),(-3.92,1.31),(-3.35,1.72),(-2.01,1.77)]],12)
        m.collar(iron,at(y),tangent,2.53,2.21,4.39,20)
        for edge in sides:
            m.collar(satin,at(y,edge*2.08),tangent,2.574,2.29,.35,18)


def wall_light(m,i):
    # Le quattro luci puntiformi di sala sono allineate a questi segnapasso.
    y = -228+24*i
    z = -18*(i+1)+62
    def plate(mat,d,width,h,length,r):
        m.box(mat,(156+d,y,z),(width,h,length),r,min(length*.24,.28),3,(90,0,90))
    plate(rubber,.54,23.72,9.87,1.08,1.72)
    plate(satin,1.23,22.94,9.14,1.74,1.44)
    plate(iron,1.97,21.82,8.05,1.17,1.1)
    plate(lens,2.71,18.48,5.63,1.12,1.23)
    # La visiera copre la parte alta del vetro per schermarne la luce.
    m.box(iron,(159.1,y,z+2.52),(2.63,21.34,2.57),.92,.55,3)
    m.box(brass,(160.34,y,z+1.93),(.27,20.31,.43),.12,.09)
    m.box(iron,(159.08,y,z-3.1),(1.9,21.24,1.41),.58,.26)
    for j in range(-2,3):
        m.box(iron,(159.33,y+j*3.53,z-.59),(.62,.42,4.1),.18,.085,2)
    for s in sides:
        m.rod(satin,(158.42,y+s*10,z-.41),(158.84,y+s*10,z-.41),.52,14)
        m.rod(rubber,(158.72,y+s*10,z-.41),(158.87,y+s*10,z-.41),.22,6)


def build(name):
    m = Model()
    for i in range(20):
        step(m,i)
        if i%5 == 1:
            wall_light(m,i)
    for s in sides:
        skirt(m,s)
        rail(m,s)
        # Battuta a pettine all'incontro del tappeto con la soglia alta.
        for j in range(6):
            x=axis+s*(7+9*j)
            m.box(satin,(x,-238.65,-8.86),(6.57,.93,6.58),.41,.2,2)
            for dx in (-1.6,0,1.6):
                m.box(iron,(x+dx,-238.23,-8.86),(.52,.39,4.53),.18,.083,2)
    # Le collisioni di gioco sono il piano inclinato e le singole scatole
    # invisibili. Il piccolo UCX resta nel volume della prima pedata.
    m.collision((228,-228,-21),(132,18,4))
    return m.finish(name,125000)


if __name__ == "__main__":
    export_static(__file__, build)
