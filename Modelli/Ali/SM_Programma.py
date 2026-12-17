"""Controluce. Stampa a colori in rilievo e orologio da botteghino a dischi numerati."""
from math import cos, sin, tau, pi, hypot, radians, atan2
from random import Random
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))

from banco_film import (Model, export_static, plate, turn, ring, disc, screw, marking,
                        rounded, knurl, faceted, tilt, slope, NUT, DARK,
                        BLACK, LAMP, ENAMEL, TEAL, PAPER, RED, YELLOW, WINE,
                        LACQUER, FELT, SILVER)


class Print:
    """Matrici solide, con ascisse riferite al centro del foglio."""

    def __init__(self,m):
        self.m=m

    def shape(self,slot,k,*points):
        faceted(self.m,slot,10+.053*k,[(x-44,z) for x,z in points],.44+.053*k)

    def stripe(self,slot,k,x,z,w,h,angle=0):
        plate(self.m,slot,x-44,9.78+.0265*k,z,w,h,.44+.053*k,angle=angle)

    def circle(self,slot,k,x,z,r,n=24):
        turn(self.m,slot,x-44,z,[(9.56,r),(10+.053*k,r)],n)

    def line(self,slot,k,a,b,r):
        x,z=a
        u,v=b
        f=r*.5/hypot(u-x,v-z)
        dx,dz=(v-z)*f,(x-u)*f
        self.shape(slot,k,(x-dx,z-dz),(u-dx,v-dz),(u+dx,v+dz),(x+dx,z+dz))

    def arc(self,slot,k,x,z,r,i,j,w,n=16):
        ts=[radians(i+(j-i)*l/n) for l in range(n+1)]
        outside=[(x+r*cos(a),z+r*sin(a)) for a in ts]
        inside=[(x+(r-w)*cos(a),z+(r-w)*sin(a)) for a in ts[::-1]]
        self.shape(slot,k,*outside,*inside)


def sky(p):
    # Degradé stampato a campiture oblique e mezzatinta. Il cielo si
    # interrompe prima delle due aree tipografiche, lasciate in blu notte.
    p.stripe(BLACK,0,0,148,136,164)
    p.shape(FELT,1,(-68,171),(-24,178),(37,194),(68,189),(68,108),(-68,108))
    p.shape(WINE,2,(-68,152),(68,183),(68,106),(-68,106))
    p.shape(RED,3,(-68,148),(68,164),(68,109),(-68,109))
    p.shape(YELLOW,4,(-68,126),(68,149),(68,107),(-68,107))
    rng=Random(8306)
    for k in range(90):
        x,z=rng.uniform(-66,66),rng.uniform(176,228)
        if z>194 and z<216 or z>216 and abs(x)<26:
            continue
        p.circle(PAPER,5,x,z,rng.uniform(.11,.34),7)
    for j in range(4):
        for i in range(42):
            x=-66+3.16*i+(j%2)*1.58
            p.circle(WINE,5,x,169+x*.228+j*1.41,.2+.118*(3-j),6)
    # Sole riflesso nel lago. Il disco è intagliato da cirri sottili.
    p.circle(YELLOW,6,-23,151,35.6,100)
    p.circle(PAPER,7,-23,151,33.5,100)
    p.circle(LAMP,8,-23,151,31.9,100)
    p.arc(PAPER,9,-23,151,36.57,25,156,.54,46)
    for k,(x,z,w) in enumerate(((-47,163,36),(-54,160,20),(34,176,57),(52,174,27),
                                (-38,137,45),(-25,182,32),(-11,184,23))):
        p.shape(RED if k%2 else WINE,10,(x-w/2,z-.38),(x+w/2,z+2),
                (x+w*.21,z+.28),(x-w*.44,z-1))


def valley(p):
    rng=Random(1908)
    # Crinali sovrapposti, neve sul versante in luce, boschi di conifere.
    peaks=[(-68,149),(-56,142),(-49,147),(-41,138),(-37,139),(-24,129),
           (-14,136),(-8,132),(4,143),(15,131),(25,135),(32,133),(46,147),
           (51,144),(60,157),(68,149)]
    p.shape(WINE,11,(-68,100),*peaks,(68,100))
    for j in range(2,len(peaks)-1,2):
        x,z=peaks[j]
        a,b=peaks[j-1]
        q,h=peaks[j+1]
        p.shape(PAPER,12,(a,b),(x,z),(x-.24*(x-a),z-.24*(z-b)-3.4),
                (x-.52*(x-a),z-.52*(z-b)-1.51),(a+.36,b-2.7))
        p.shape(FELT,13,(x,z),(q,h),(q-1,h-8),(x+1,z-8))
    p.shape(FELT,14,(-68,98),(-68,136),(-57,133),(-54,134),(-49,129),
            (-44,131),(-35,124),(-29,129),(-17,121),(-3,131),(6,122),(16,129),
            (19,127),(29,135),(42,122),(53,135),(59,134),(68,141),(68,98))
    for x,z,a,b in ((-49,129,-44,131),(-35,124,-29,129),(-17,121,-3,131),
                    (6,122,16,129),(19,127,29,135),(42,122,53,135),(59,134,68,141)):
        p.shape(TEAL,15,(x,z),(a,b),(a-2,b-8),(x+1,z-4))
    p.shape(ENAMEL,16,(-68,100),(-68,124),(-57,119),(-47,124),(-29,115),
            (-12,119),(9,116),(32,126),(43,122),(68,134),(68,100))
    p.stripe(TEAL,17,0,99.9,136,28.2)
    p.shape(ENAMEL,18,(-68,85.6),(-68,104),(-40,101),(-19,104),(68,106),(68,85.6))
    p.shape(BLACK,19,(-68,85),(-68,96),(-7,91),(40,96),(68,101),(68,85))
    # Riflessi interrotti dalle increspature e finestre dell'altra riva.
    for i in range(69):
        z=rng.uniform(90,113)
        x=-23+rng.uniform(-1,1)*(121-z)*.61
        p.stripe(PAPER if i%4==0 else YELLOW,21 if i%4==0 else 20,
                 x,z,rng.uniform(.84,7.23),rng.uniform(.24,.62))
    for i in range(36):
        x=rng.uniform(-61,56)
        if abs(x+23)>15:
            p.stripe(TEAL,20,x,rng.uniform(91,103),rng.uniform(.78,7.3),.4)
    for x,n in ((-58,8),(-34,4),(-16,7),(0,11),(21,8)):
        for i in range(n):
            u=x+i*1.41
            z=rng.uniform(114.9,116.7)
            p.stripe(LAMP if i%5 else YELLOW,22,u,z,.81,.76)
            if i%3==0:
                p.stripe(PAPER,23,u,z-4.1,.56,1.31)
    # Faro emerso dal promontorio, parapetto e spicchio del fascio.
    p.shape(BLACK,24,(-68,93),(-68,112),(-54,118),(-44,115),(-37,108),(-15,104))
    p.shape(PAPER,25,(-57,111),(-53,131),(-49,131),(-44,111))
    p.shape(RED,26,(-53,131),(-51,131),(-51,111),(-57,111))
    p.shape(BLACK,27,(-68,107),(-68,116),(-57,117),(-45,112),(-32,107))
    p.stripe(BLACK,27,-51,131,12,1.62)
    p.stripe(BLACK,28,-51,134,8,5)
    p.stripe(LAMP,29,-51,134,6.53,3.8)
    p.shape(BLACK,29,(-57,137),(-51,141),(-45,137))
    p.stripe(BLACK,30,-51,140,.67,4.38)
    for z in range(118,130,5):
        p.stripe(BLACK,30,-49.67,z,1.24,2.41)
    for x in (-55,-52,-49,-47):
        p.stripe(BLACK,31,x,134,.43,5)
    p.shape(PAPER,32,(-47,134),(-17,132),(-21,129),(-47,133))
    p.stripe(BLACK,28,-61,116,11.31,9)
    p.shape(BLACK,29,(-68,120),(-66,124),(-61,124),(-54,120))
    for x in range(-65,-57,3):
        p.stripe(LAMP,30,x,117,1.39,1.91)
    # Il sentiero sul primo piano si chiude sul profilo di una viaggiatrice.
    p.shape(BLACK,33,(-3,85),(2,93),(12,96),(15,101),(31,105),(41,112),
            (47,113),(62,122),(68,123),(68,85))
    for i in range(17):
        x=45+i*1.34
        z=106+(x-45)*.49
        h=rng.uniform(5,20)
        p.shape(BLACK,34,(x-1.6,z),(x,z+h),(x+1.6,z))
    p.line(RED,34,(14,101),(29,105.16),.69)
    p.line(PAPER,35,(29,105.16),(38,111.26),.64)
    p.circle(BLACK,36,22,121.31,1.83,16)
    p.shape(BLACK,36,(17,109),(20,119.7),(23,120),(25,118),(26,108))
    p.line(BLACK,37,(19,111),(17,100),1.46)
    p.line(BLACK,37,(22,111),(24,102),1.47)
    p.line(BLACK,37,(22,118),(16,117),1.31)
    p.line(BLACK,37,(16,117),(20,122),1.29)
    p.shape(LACQUER,38,(21,119),(30,118),(37,121),(33,117),(25,116))


def plane(p):
    # Il velivolo attraversa il disco in virata. L'ala destra si avvicina
    # al punto di vista, quella sinistra entra nel controluce del manifesto.
    def stroke(slot,k,a,b,r):
        p.line(slot,k+40,a,b,r)
    def form(slot,k,*v):
        p.shape(slot,k+40,*v)
    def dot(slot,k,x,z,r,n=32):
        p.circle(slot,k+40,x,z,r,n)
    # Impennaggio, scarponi sfalsati e tiranti.
    form(BLACK,1,(4,153),(20,156),(29,168),(34,167),(35,150),(18,148))
    form(YELLOW,2,(11,154),(30,167),(33,166),(34,151),(21,150))
    stroke(LACQUER,3,(26,163),(33,162),1.71)
    form(BLACK,3,(11,151),(46,157),(43,154.6),(18,149))
    stroke(YELLOW,4,(23,152.77),(42,155.51),.83)
    for dx,dz,r in ((0,0,1),(13,5,1.2)):
        for t in (0,10):
            stroke(BLACK,3,(t-9,151),(t-18+dx,132+dz),1.42)
            stroke(BLACK,3,(t,151),(t-18+dx,132+dz),.69)
        form(BLACK,4,(-30+dx,139+dz),(-25+dx,137+dz),(4+dx,132+dz),
             (10+dx,130+dz),(-18+dx,130+dz),(-26+dx,133+dz))
        stroke(YELLOW,5,(-28+dx,137+dz),(-3+dx,132.5+dz),1.1*r)
        stroke(RED,6,(-26+dx,134.5+dz),(-20+dx,131.71+dz),.71)
    # Bordi d'attacco e montanti del piano più lontano.
    form(BLACK,7,(-54,148),(-22,151),(8,160),(6,151),(-49,142),(-56,145))
    form(YELLOW,8,(-54,147),(-8,154),(-9,151),(-50,144),(-54,145))
    for k in range(5):
        stroke(LACQUER,9,(-51+k*7,145+k*1.03),(-47+k*7,145+k*1.03),.47)
    for x,z,w in ((-49,145,12),(-33,148,15),(-20,149,16)):
        stroke(BLACK,9,(x,z),(x-2,z+w),1.42)
        stroke(BLACK,9,(x+7,z+1),(x-2,z+w),.75)
        stroke(BLACK,9,(x,z),(x+8,z+w),.4)
    # Fusoliera arancio, linea rossa di corsa e abitacolo a doppio posto.
    form(BLACK,10,(-17,163),(-4,164),(6,158),(25,153),(23,150),(9,147),
         (-16,144),(-22,148))
    form(YELLOW,11,(-17,162),(-4,163),(5,157.41),(24,152.61),(23,151),
         (8,148.61),(-15,146),(-20,149))
    form(LACQUER,12,(-15,153),(23,152),(-8,146))
    stroke(PAPER,13,(-11,155),(23,152.31),1.12)
    form(BLACK,13,(-14,163),(-9,169),(-3,170),(7,167),(9,159))
    form(TEAL,14,(-12,163),(-8,168),(-4,168.83),(-6,162))
    form(TEAL,14,(-5,162),(-2.31,168.36),(4,166.78),(2,160))
    stroke(PAPER,15,(-8.1,167.45),(-6.64,168.04),.67)
    dot(BLACK,15,-.53,164.31,1.76,16)
    stroke(PAPER,16,(-1.83,164.67),(-.7,164.43),.52)
    # Le due ali in primo piano e la trama della tela sul bordo d'uscita.
    form(BLACK,17,(-7,151),(54,166),(62,166),(58,161),(6,144),(-5,144))
    form(LACQUER,18,(-6,150),(60,165),(56,161),(5,145),(-4,145))
    form(YELLOW,19,(-6,150.51),(54,165.48),(60.5,165.3),(0,148.4))
    stroke(PAPER,20,(14,155),(54,165),.71)
    for x,z in ((6,149),(21,154),(44,160)):
        stroke(BLACK,21,(x,z),(x+1,174+x*.23),1.92)
        stroke(BLACK,21,(x+8,z+2),(x+1,174+x*.23),1.44)
        stroke(BLACK,21,(x-3,z),(x+10,174+x*.23),.57)
        stroke(BLACK,21,(x+14,z+4),(x-3,172+x*.23),.41)
    form(BLACK,22,(-63,160),(-58,163),(49,190),(60,189),(64,187),
         (57,182),(-52,154),(-62,156))
    form(LACQUER,23,(-61,159),(-53,162),(61,187),(56,183),(-52,155),(-61,157))
    form(YELLOW,24,(-62,160),(-57,162),(50,189),(59,188),(62,186.81),
         (-51,157),(-61,158))
    stroke(PAPER,25,(-57,161.66),(50,188.66),1.04)
    for i in range(14):
        x=-51+7.61*i
        z=155.87+i*1.94
        stroke(RED,25,(x,z),(x+3.1,z+2.14),.66)
    stroke(BLACK,26,(50,183),(53,188),1.13)
    stroke(BLACK,26,(-50,155),(-51,163),1.13)
    # Calandra a stella, capottatura chiara, elica e segmenti di rotazione.
    x,z=-15,154
    for i,(r,slot) in enumerate(((11.64,BLACK),(10.69,YELLOW),(9.08,LACQUER),
                                 (8.41,BLACK),(7.81,FELT))):
        dot(slot,27+i,x,z,r,52)
    for i in range(9):
        a=tau*i/9
        stroke(BLACK,32,(x+3*cos(a),z+3*sin(a)),(x+7.72*cos(a),z+7.72*sin(a)),3.16)
        stroke(SILVER,33,(x+5*cos(a),z+5*sin(a)),(x+6.6*cos(a),z+6.6*sin(a)),.52)
    for s in (-1,1):
        a=radians(55)+pi*(s<0)
        def local(u,v):
            return x+u*cos(a)-v*sin(a),z+u*sin(a)+v*cos(a)
        form(BLACK,34,local(0,.64),local(10,2.4),local(19.2,1.61),local(20,0),
             local(18,-1.46),local(7,-1.71),local(0,-.7))
        stroke(PAPER,35,local(17,-1.37),local(17,1.71),1.1)
    for a in (0,180):
        p.arc(BLACK,76,x,z,20.33,a+7,a+54,.87)
        p.arc(YELLOW,77,x,z,21.36,a+14,a+52,.58)
        p.arc(BLACK,78,x,z,17.92,a+104,a+125,.54)
    dot(YELLOW,39,x,z,3.54)
    dot(LACQUER,40,x-.45,z+.26,2.77)
    dot(PAPER,41,x-1.11,z+1.12,.66,12)


def studio_mark(p):
    # Sigillo della produzione: tre picchi nella pupilla di un diaframma.
    p.circle(YELLOW,5,0,222,5.47,44)
    p.circle(BLACK,6,0,222,4.93,44)
    for i in range(6):
        a=tau*i/6
        def at(r,b):
            return r*cos(a+b),222+r*sin(a+b)
        p.shape(PAPER,7,at(4.44,0),at(4.44,.95),at(2.31,.27),at(2.31,-.42))
    for s in (-1,1):
        for k,w in enumerate((7.3,12.71,16.3)):
            p.stripe(YELLOW,6,s*(7+w/2),220+k*1.66,w,.51)
    p.shape(YELLOW,8,(-2,221.3),(-1.25,222.66),(-.64,222.11),(.14,223.4),(2,221.3))
    # Segni di registro e indicatori di fine rullo ai bordi del fotogramma.
    for s in (-1,1):
        for z in (71,225):
            p.stripe(PAPER,7,s*62,z,5.61,.39)
            p.stripe(PAPER,7,s*62,z,.39,5.61)
        for k in range(8):
            p.stripe(PAPER,5,s*(26+k*3.93),80.71,1.68,1.28)
    for s in (-1,1):
        p.stripe(YELLOW,4,s*22,72,37,.58)
    p.shape(PAPER,6,(0,74.3),(2.03,72),(0,69.71),(-2.03,72))


def wheel(m,x,d,z,outer,teeth,phase):
    # Il dente ha il piede svasato e una piccola testa piatta. Anima
    # aperta, quattro razze di scarico e mozzo infilato sull'albero.
    def rim(inset,y,bore=False):
        points=[]
        step=tau/teeth
        for k in range(teeth):
            for f,h in ((-.48,-.86),(-.28,-.83),(-.14,0),(.14,0),(.28,-.83)):
                t=phase+(k+f)*step
                r=outer-2.27 if bore else outer+h-inset
                points.append((x+r*cos(t),-d-y,z+r*sin(t)))
        return points
    m.loft(SILVER,[rim(0,0),rim(0,1.3),rim(.12,1.51),rim(0,1.51,True),
                    rim(0,0,True)],False,closed=True)
    for k in range(4):
        t=k*pi/2+phase
        r=(outer-1.11)*.5
        plate(m,SILVER,x+r*cos(t),d+.73,z+r*sin(t),
              2*r-1.61,1.57,1.41,.63,.24,2,angle=t*180/pi)
    disc(m,DARK,x,d-.41,z,2.24,2.24,16)
    disc(m,SILVER,x,d+1.63,z,1.71,.91,6)
    screw(m,x,d+2.42,z,.83,phase*275)


def drum(m,z):
    # Quattro tamburi con placchette di bachelite e fermagli elastici.
    rounded(m,BLACK,66,z,[(9.26,65,30,3),(12.48,65,30,3),(14.2,63,29,2.4)],5)
    rounded(m,SILVER,66,z,[(14.1,62,27,1.63),(14.61,62,27,1.63),
            (14.84,61,26.4,1.41),(14.84,58,24,1.36),(13.81,58,24,1.36)],
            3,hollow=True)
    m.rod(DARK,(35,-13,z),(104.71,-13,z),1.37,16)
    for x in (46,58,74,86):
        for s in (-1,1):
            # Bordo delle carte successive, leggermente arretrato.
            for j in range(4):
                plate(m,TEAL if j%2 else ENAMEL,x,14.18+.16*j,z+s*(11.41-.39*j),
                      10.96,.29,.72)
            rounded(m,ENAMEL,x,z+s*5.11,[(14,11.67,10,1.01),
                    (15.36,11.67,10,1.01),(15.71,11.08,9.81,.81)],3)
            for h in (-1,1):
                m.rod(BLACK,(x+4.42*h,-15.71,z+s*.54),
                      (x+5.73*h,-15.71,z+s*.54),.49,10)
            plate(m,SILVER,x+s*5.37,15.77,z,.81,4.41,1.11,.38,.16,2)
            screw(m,x+s*5.37,16.26,z,.43)
    for s in (-1,1):
        turn(m,LAMP,66,z+s*2.52,[(14.11,.87),(15.92,.94),(16.12,.71)],14)
    # Il treno di ingranaggi mostra l'avanzamento delle palette sul lato.
    plate(m,BLACK,110,12.41,z,21,30,6.41,2.01,.57)
    for x,h in ((106,z+6),(113,z-5.7)):
        disc(m,BLACK,x,15.28,h,5.78,1.26)
    axis=atan2(-11.7,7)
    wheel(m,106,16.43,z+6,6.71,16,axis)
    wheel(m,113,16.43,z-5.7,7.63,18,axis+pi+pi/18)
    # Levetta di rinvio e barra di regolazione comune.
    disc(m,DARK,104,15.36,z-6,1.61,5.77,14)
    m.rod(SILVER,(103.94,-20.3,z-6),(105.98,-20.3,z+6),1.13,12)
    disc(m,DARK,106,19.01,z+6,1.88,2.67,12)
    screw(m,106,21.64,z+6,.94)
    knurl(m,LACQUER,104,z-6,20.91,2.34,3.54,16)
    disc(m,DARK,104,24.2,z-6,1.41,.41,12)


def slip(m,x,offset,angle,slot):
    # Matrice sinistra, tagliando destro. Ogni ticket ha i due intagli
    # semicircolari e una fila di tratteggi in corrispondenza dello strappo.
    start=len(m.vertices)
    # Sezioni ravvicinate per seguire anche sul fronte la curvatura
    # della carta, senza intersecare le tracce di inchiostro.
    profile=[(12,z) for z in range(-18,-12)]
    profile.extend((12-1.41*sin(t),-11-1.41*cos(t)) for t in (k*pi/12 for k in range(13)))
    profile.extend((12,z) for z in range(-9,1))
    m.loft(PAPER,[[(-w,-.16,z),(w,-.16,z),(w,.2,z),(-w,.2,z)] for w,z in profile],False)
    plate(m,slot,0,.24,-3.36,21.61,4.11,.23)
    for j in range(7):
        plate(m,PAPER,-8.92+j*1.41,.34,-3.36,.74,2.41,.13)
    for k in range(3):
        plate(m,PAPER,5.3,.33,-2.36-k,7.7-1.71*k,.44,.16)
    for k in range(5):
        h=2+cos(2*k)**2
        plate(m,BLACK,-7.41+k*1.81,.21,-7.48,1.31,h,.16)
    marking(m,5.11,.21,-7.46,8.52)
    for k in range(11):
        plate(m,slot,(k-5)*1.71,.21,-11,.81,.21,.21)
    for k in range(18):
        plate(m,BLACK,-9+k*.84,.24,-14.53,.28+.21*(k%3==0),3.54,.21)
    disc(m,slot,8,.14,-14.61,1.92,.21,16)
    disc(m,PAPER,8,.28,-14.61,1.41,.19,16)
    plate(m,slot,8,.48,-14.61,1.43,.57,.17,angle=31)
    slope(m,start,0,0,angle)
    tilt(m,start,x,-17.24,85.21+offset,offset)
    # Modesta curvatura acquisita dalla bobina prima del taglio.
    for i in range(start,len(m.vertices)):
        v=m.vertices[i]
        v.y-=.0087*(v.z-85.2-offset)**2


def printer(m):
    # Corpo del dispositivo, finestra di uscita, due rulli e leva di taglio.
    rounded(m,DARK,79,79,[(4,96,23,2),(11,96,23,2),(15,94,22,1.71)],4)
    plate(m,BLACK,75,15.2,84.67,81,6.71,2.51,.91,.29)
    for x in (49,75,101):
        m.rod(SILVER,(x-12,-16,83.31),(x+12,-16,83.31),1.61,14)
        m.rod(BLACK,(x-12,-16,86.67),(x+12,-16,86.67),1.37,14)
    for k in range(12):
        plate(m,BLACK,38.67+6.46*k,15.37,73.47,4.14,4.81,.84,.71,.26)
    for x,offset,angle,slot in ((49,0,14,LACQUER),(75,-.6,28,ENAMEL),(101,.46,21,YELLOW)):
        slip(m,x,offset,angle,slot)
    plate(m,BLACK,118.4,15.67,76,8.71,12,1.46,1.61,.39)
    plate(m,LACQUER,118.4,17.41,76,7.31,9.61,3.87,1.46,.57)
    for k in range(-1,2):
        plate(m,PAPER,118.4,19.37,76+1.41*k,3.76,.41,.21)


def timetable(m):
    # Le venature del noce si leggono lungo i due fianchi tagliati a misura.
    plate(m,NUT,79,3.62,147,98,159,7.24,2.51,.84)
    plate(m,DARK,79,8.12,147,95,156,3.76,1.83,.41)
    for s in (-1,1):
        x=79+47*s
        m.box(SILVER,(x,-8.47,148),(1.71,5,153),.41,.14)
        for h in (112,159,192):
            plate(m,BLACK,x,10.81,h,2.77,8.47,1.37,.68,.22)
            screw(m,x,11.61,h,.81,47)
    # Scala di lettura in testa, due spie di selezione e tasti di chiamata.
    for z in (202,151,103):
        for x in (38,95):
            plate(m,BLACK,x,10.11,z,1.44,6,.47,.54)
        plate(m,ENAMEL,110,10.7,z,19.61,9.81,2.51,1.71,.67)
        turn(m,DARK,105,z,[(11.71,3.46),(13,3.46),(13.51,2.86)],24)
        turn(m,LAMP if z==103 else YELLOW,105,z,[(13.21,2.21),(14.32,2.11),
                                                 (15.17,1.29)],20)
        for k in (-1,0,1):
            plate(m,BLACK,114,11.98,z+k*1.68,6.71,.74,.43,.29)
    for k in range(17):
        plate(m,BLACK,39+5*k,10.21,217,3.6,7,.54,.91,.19,2)
        plate(m,SILVER,39+5*k,10.56,219.24,2.46,.81,.37,.31)
        plate(m,YELLOW if k in (3,7,13) else ENAMEL,39+5*k,10.61,215.57,2.34,1.91,.54,.36,.19)
    for z in (175,126):
        drum(m,z)
    printer(m)


def lightbox(m):
    # Profili in lega piegata, diffusore continuo e cerniere a barilotto.
    rounded(m,DARK,-44,148,[(0,143,171,1.71),(6,143,171,1.71),(9,141,169,1.11)])
    plate(m,SILVER,-44,8.49,148,139,168,1.48,.67,.23)
    plate(m,PAPER,-44,9.32,148,137,165,.61,.31)
    for s in (-1,1):
        x=-44+69.56*s
        m.box(BLACK,(x,-11,148),(2.14,8,168),.46,.14)
        m.box(SILVER,(x,-14.63,148),(.98,1.41,166),.31,.1)
        for h in (85,149,211):
            m.rod(DARK,(x,-11,h-6),(x,-11,h+6),2.37,14)
            m.rod(SILVER,(x,-11,h-5),(x,-11,h+5),2.53,14)
            for j in range(-1,2):
                m.rod(BLACK,(x,-11,h+3*j-.36),(x,-11,h+3*j+.36),2.59,14)
            plate(m,DARK,x,14.44,h,2.71,8.61,1.34,.73,.32)
            screw(m,x,15.11,h,.89,s*19)
    for z in (64.,231.86):
        m.box(DARK,(-44,-11,z),(142,8,3),.73,.27)
    # Il frangiluce è rivolto sul piano del manifesto.
    for x in (-97,9):
        m.box(DARK,(x,-11.5,234.71),(4.33,22.72,3.51),.61,.17)
    m.box(BLACK,(-44,-22,235.),(145,10,5.14),.88,.41)
    m.box(LAMP,(-44,-22,232.29),(141,7,1),.42,.21)
    for k in range(22):
        m.box(DARK,(-44+(k-10.5)*6.54,-22,231.97),(.53,9.77,1.81))


def build(name):
    m=Model()
    lightbox(m)
    p=Print(m)
    sky(p)
    valley(p)
    plane(p)
    studio_mark(p)
    timetable(m)
    return m.finish(name,95000)


if __name__ == "__main__":
    export_static(__file__,build)
