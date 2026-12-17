"""Consolle di proiezione. Banco, ritorno 16:9 e strumenti. Misure in centimetri."""

from pathlib import Path
from math import cos, sin, tau, pi, radians
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

black, iron, silver, brass = "MI_Tela","MI_Metallo","MI_Alluminio","MI_Ottone"
teal, grey, oak, walnut, light = "MI_Petrolio","MI_Parete","MI_Legno","MI_Noce","MI_Opale"
paper, led, red, glass = "MI_Avorio","MI_Schermo","MI_InOnda","MI_Smalto"
front = (90,0,0)


class Desk(Model):
    def plate(self,slot,x,y,z,w,h,d,r=0,b=0,n=2):
        self.box(slot,(x,y,z),(w,h,d),r,b,n,front)

    def lathe(self,x,y,z,profile,n=24,*,flat=False,closed=False):
        """Sezione in raggio e avanzamento. L'asse positivo esce verso la sala
        di controllo oppure verso l'alto. Sulle battute la normale si interrompe."""
        def at(r,t,a):
            u,v = r*cos(a),r*sin(a)
            if flat:
                return x+u,y+v,z+t
            return x+u,y-t,z+v
        base = len(self.faces)
        rings = [[at(r,t,tau*i/n) for i in range(n)] for r,t,_ in profile]
        self.loft(profile[0][2],rings,closed=closed)
        for k,(_,t,mat) in enumerate(profile if closed else profile[:-1]):
            smooth = abs(t-profile[(k+1)%len(profile)][1])>.001
            for j in range(n):
                self.surface[base+k*n+j] = mat,smooth
        if not closed:
            self.surface[-1] = profile[-1][2],False

    def frame(self,x,y,z,w,h,r,profile,n=4):
        # Profilo referenziato all'ingombro esterno. Le sezioni hanno tutte lo
        # stesso centro dei raggi e percorrono il labbro di ritorno sul retro.
        rings = []
        for off,d,_ in profile:
            ring = []
            for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                for j in range(n+1):
                    a = (i+j/n)*pi/2
                    ring.append((x+sx*(w/2-r)+(r-off)*cos(a),y-d,
                                 z+sz*(h/2-r)+(r-off)*sin(a)))
            rings.append(ring)
        base = len(self.faces)
        self.loft(iron,rings,closed=True)
        for k,(_,d,slot) in enumerate(profile):
            for j in range(len(ring)):
                self.surface[base+k*len(ring)+j] = slot,d!=profile[(k+1)%len(profile)][1]

    def screw(self,x,y,z,r=.47,flat=False):
        self.lathe(x,y,z,[(r,-.15,iron),(r,.07,silver),(.81*r,.17,silver)],10,flat=flat)
        end = (x,y,z+.21) if flat else (x,y-.21,z)
        self.rod(black,(x,y,z),end,r*.41,6)

    def rack(self):
        # Mobile con piede disaccoppiato, due telai da cinque moduli
        # e angolari di protezione sul bordo del piano di lavoro.
        self.box(iron,(0,3,5),(132,56,10),4,1.8,4)
        self.box(walnut,(0,2,47),(137,61,79),5,1.5,4)
        for s in (-1,1):
            x = 32.4*s
            self.plate(iron,x,-28,46,63.4,69,2.1,2.8,.47)
            self.plate(teal,s*65.64,-28.11,46,2.43,71,2.59,.77,.29)
            for k in range(5):
                z = 19.6+k*13.42
                self.plate(teal if k<3 else grey,x,-29.3,z,60.9,12.88,2.91,1.16,.41)
                for side in (-1,1):
                    u = x+side*25.5
                    for a in (-1,1):
                        self.screw(x+side*28.6,-30.73,z+4.2*a,.59)
                        self.rod(iron,(u,-30.5,z+a*2.83),(u,-33.16,z+a*2.83),.87,10)
                    self.tube(silver,[(u,-32.8,z-2.83,.77),(u,-33.81,z-2.53,.81),
                                      (u,-34.04,z-1.97,.85),(u,-34.04,z+1.97,.85),
                                      (u,-33.81,z+2.53,.81),(u,-32.8,z+2.83,.77)],10)
                if k<3:
                    self.plate(black,x-6,-30.8,z,32,9.12,.46,.91,.16)
                    # Lamelle inclinées avec retour sur le bord.
                    for h in range(-2,3):
                        lip = [(-30.87,-.39),(-31.32,-.58),(-31.69,-.47),
                               (-31.78,-.26),(-31.12,.39),(-30.87,.4)]
                        self.loft(iron,[[(u,y,z+1.64*h+v) for y,v in reversed(lip)]
                                        for u in (x-21.42,x+9.42)])
                    self.lathe(x+17,-30.73,z,[(4,-.23,black),(4,.43,iron),(3.69,.75,silver),
                                                (3.36,.75,black),(3.36,.92,iron),(3.12,2.45,silver),
                                                (2.91,2.67,grey)],24)
                    self.rod(led if k else red,(x+17,-33.29,z+2),(x+17,-33.49,z+2),.38,10)
                    for i in range(13):
                        a = (i-6)*.344
                        p = x+17+4.63*sin(a)
                        q = z+4.63*cos(a)
                        self.box(paper,(p,-30.81,q),(.19,.62 if i%3==0 else .31,.16),
                                 rotation=(90,a*360/tau,0))
                else:
                    self.plate(iron,x,-30.87,z,43,9.73,.65,.82,.22)
                    for h in (-1,1):
                        self.plate(black,x,-31.17,z+1.87*h,40.5,3.06,.47,.71,.18)
                        for j in range(17):
                            slot = (led if j<12 else red) if j<11+int(3*sin(x+k+h)) else glass
                            self.plate(slot,x+(j-8)*2.26,-31.44,z+1.87*h,1.54,1.91,.37)
                            if h>0 and j%2==0:
                                self.plate(paper,x+(j-8)*2.26,-31.23,z+3.99,.23,.7,.15)
        self.box(oak,(0,0,87),(149,68,6),4,1.21,5)
        self.plate(walnut,0,-33.95,86.84,140,1.92,.47,.74,.18)
        self.plate(brass,0,-34.16,87.29,138,.27,.15)
        self.box(iron,(0,1,92),(142,60,6),4,1.43,4)
        self.box(grey,(0,1,95),(138,55,1.29),3.7,.52,4)
        for s in (-1,1):
            self.box(walnut,(s*70.43,.42,92.88),(4.77,59.86,6.17),2.21,1.17,4)
            self.box(silver,(s*68.2,.09,95.46),(.82,51.57,.63),.39,.19)
        self.plate(black,0,-28.91,92.1,130,2.7,.7,.94,.28)
        self.plate(teal,0,-29.17,92.1,129.5,2.19,.67,.91,.22)

    def meter(self,s):
        # Le lancette e le due spie accanto agli strumenti sono nel gioco.
        # Perno (x,6.82,111.8), corsa di 108 gradi, indice lungo 13.2 cm.
        x = 18.5*s
        self.plate(black,x,8.46,117.26,35.88,24.49,2.4,2.14,.43,4)
        self.plate(paper,x,7.81,117.26,33.65,22.17,1.2,1.56,.31,4)
        self.frame(x,8.2,117.26,35.42,24.14,2.37,[
            (0,0,iron),(0,1.49,silver),(.22,1.88,silver),(.59,1.98,iron),
            (.95,1.98,black),(1.38,1.52,black),(1.62,.8,black),(1.62,0,iron)])
        # Due archi graduati concentrici e zona rossa a partire dallo zero.
        def arc(r0,r1,start,end,slot):
            rings = []
            for k in range(25):
                a = radians(start+(end-start)*k/24)
                rings.append([(x+r*sin(a),d,111.8+r*cos(a))
                              for r,d in [(r0,7.24),(r1,7.24),(r1,7.09),(r0,7.09)]])
            self.loft(slot,rings,False)
        arc(11.98,12.23,-54,27,iron)
        arc(11.98,12.96,27.23,54,red)
        arc(9.71,9.91,-54,54,grey)
        for i in range(37):
            a = radians(-54+3*i)
            long = i%3==0
            length = 1.26 if long else .63
            r = 11.99-length/2
            self.box(black if i<=27 else red,(x+r*sin(a),7.14,111.8+r*cos(a)),
                     (.23 if long else .132,length,.17),rotation=(90,-54+3*i,0))
        # Numerazione lungo la parte alta della scala graduata.
        for value,deg in (('-20',-52),('-10',-34),('-5',-15),('0',27),('+3',51)):
            a = radians(deg)
            u,v = x+14.34*sin(a),111.8+14.34*cos(a)
            bars = [(0,.75,.9,.18),(.45,.38,.17,.63),(.45,-.38,.17,.63),
                    (0,-.75,.9,.18),(-.45,-.38,.17,.63),(-.45,.38,.17,.63),
                    (0,0,.9,.17),(0,0,.17,.83)]
            for i,c in enumerate(value):
                ids = {'-':[6],'+':[6,7],'2':[0,1,6,4,3],'0':[0,1,2,3,4,5],
                       '1':[1,2],'5':[0,5,6,2,3],'3':[0,1,2,3,6]}[c]
                for j in ids:
                    dx,dz,w,h = bars[j]
                    self.plate(iron if deg<50 else red,u+dx+1.41*(i-(len(value)-1)/2),
                               7.16-(.034 if j==7 else 0),v+dz,w,h,.14)
        self.lathe(x,7.19,111.8,[(1.21,-.08,black),(1.21,.15,brass),(1.05,.51,iron),
                                  (.96,.69,iron),(.57,.69,brass),(.57,.81,brass)],28)
        self.plate(iron,s*42,8.07,117.43,12.8,23.79,.49,1.34,.19)
        self.lathe(s*42,7.89,121.5,[(2.28,-.05,black),(2.28,.84,silver),
                                     (2.01,1.12,silver),(1.54,1.12,black),
                                     (1.39,.64,glass),(1.13,.53,glass)],28)
        for i in range(5):
            self.plate(black,s*42,7.71,107.93+1.73*i,9.51,1.09,.49,.52,0,3)
            self.plate(grey,s*42,7.49,108.23+1.73*i,9.09,.26,.18)
        for h in (105.19,129.13):
            self.screw(s*49.87,8.36,h,.63)

    def channel(self,i):
        x = -38+6.05*i
        y = -8.1+8.96*sin(i*1.73)
        # Ogni canale è estraibile. La corsa di 24 cm rimane indipendente
        # dai due rotori e dal cartellino sul bordo vicino al fonico.
        self.box(teal if i==9 else grey,(x,.39,95.74),(5.89,52.46,.36),.84,.14)
        self.box(iron,(x,-24,96.12),(5.39,3.06,.62),.65,.18)
        self.box(iron,(x-.51,-8,95.98),(1.58,25.61,.3),.73,.11)
        self.box(black,(x-.51,-8,96.13),(.93,25.07,.21),.44)
        for j in range(13):
            w = 1.57 if j in (0,9,12) else (1.14 if j%3==0 else .69)
            self.box(paper if j==9 or i==9 else black,(x+1.62,-20+j*2,95.94),
                     (w,.24 if j%3==0 else .16,.13))
        # Slittino a sella con presa concava, inserto di gomma e indice largo.
        self.box(black,(x-.51,y,96.48),(3.86,2.77,.71),.61,.26)
        profile = [(-1.91,.54),(1.91,.54),(2.14,.91),(2.14,1.92),
                   (1.94,2.24),(1.52,2.3),(.91,2.02),(.46,1.92),
                   (-.46,1.92),(-.91,2.02),(-1.52,2.3),(-1.94,2.24),
                   (-2.14,1.92),(-2.14,.91)]
        first = len(self.faces)
        self.loft(teal if i!=9 else iron,
                  [[(x-.51+dx,y+v,95.94+d) for v,d in profile] for dx in (-2.08,2.08)])
        for j in (0,2,12):
            self.surface[first+j] = black,False
        self.box(red if i==9 else paper,(x-.51,y,97.883),(4.2,.39,.19),.14,.07,1)
        for side in (-1,1):
            self.rod(iron,(x-2.36,y+1.55*side,98.23),(x+1.34,y+1.55*side,98.23),.104,6)
        self.box(iron,(x,6.63,96.07),(4.56,2.57,.58),.57,.23,1)
        self.box(led if i in (0,1,2,5) else paper,(x,6.53,96.48),(3.8,1.69,.55),.49,.18,1)
        self.box(black,(x,6.15,96.773),(2.49,.21,.11))
        for j in (0,1):
            yc = 11.83+j*8.46
            mark = brass if j else silver
            self.lathe(x,yc,95.89,[(2.29,-.13,black),(2.29,.29,iron),(2.11,.48,iron),
                                    (2,.48,iron),(2,2.91,mark),(1.96,3.58,mark),
                                    (1.8,3.73,black),(1.67,3.73,iron),(1.61,3.94,iron)],16,flat=True)
            a = 1.57+1.95*cos(5*i+2*j)
            u,v = cos(a),sin(a)
            self.box(light,(x+.86*u,yc+.86*v,99.86),(1.29,.28,.13),
                     rotation=(0,0,a*360/tau))
            for k in range(-4,5):
                b = k*.54
                self.box(paper if not k else iron,(x+2.55*sin(b),yc+2.55*cos(b),95.96),
                         (.18,.52 if not k else .34,.14),rotation=(0,0,-b*360/tau))
            # Costole stampate sul collare del potenziometro.
            for k in range(10):
                b = a+k*tau/10
                self.box(black,(x+1.99*cos(b),yc+1.99*sin(b),97.68),(.18,.32,1.9),
                         rotation=(0,0,b*360/tau))
        self.box(iron,(x,24.49,95.94),(4.02,1.39,.24),.53)
        self.box(red if i==9 else led,(x,24.49,96.09),(2.31,.53,.19),.23)

    def wheel(self,x,y,r):
        # Corona a due diametri con indice fisso esterno. Il piattello
        # interno ha un invito ricavato nel disco, in posizione eccentrica.
        self.lathe(x,y,95.8,[(r,-.21,black),(r,.43,iron),(r-.21,.64,iron),
                              (r-.43,.64,teal),(r-.52,.81,teal),(r-.61,1.09,brass),
                              (r-.85,1.19,silver),(r-1.11,1.19,black),
                              (r-1.11,1.37,iron),(r-1.17,3.39,iron),(r-1.39,3.7,silver),
                              (r-1.57,3.84,silver),(r-2,3.84,black),
                              (r-2.43,3.54,black)],48,flat=True)
        for k in range(40):
            a = k*tau/40
            u,v = cos(a),sin(a)
            self.box(iron,(x+(r-1.13)*u,y+(r-1.13)*v,98.18),(.34,.55,1.87),
                     .13,.09,1,(0,0,9*k))
            self.box(paper if k%5==0 else black,(x+(r+.86)*u,y+(r+.86)*v,95.93),
                     (1.25 if k%5==0 else .59,.22,.21),rotation=(0,0,9*k))
        # La gola tocca il fondo nero. Quattro profili eccentrici chiudono
        # il foro senza inserire un disco opaco sopra alla cavità.
        shift = .51*(r-2.5)
        rings = []
        for off,rad,h in [(0,r-2.24,99.32),(0,r-2.24,99.78),(0,r-2.56,100.02),
                          (shift,r*.154,100.02),(shift,r*.131,99.86),
                          (shift,r*.119,99.32)]:
            rings.append([(x+rad*cos(tau*j/36),y-off+rad*sin(tau*j/36),h)
                          for j in range(36)])
        first = len(self.faces)
        self.loft(teal,rings,closed=True)
        for i,slot in enumerate((iron,teal,teal,silver,iron,black)):
            for j in range(36):
                self.surface[first+i*36+j] = slot,i not in (2,5)
        self.collar(silver,(x,y,100.01),(0,0,1),r-2.82,r-3.1,.19,48)
        self.rod(black,(x,y,99.97),(x,y,100.15),1.31,24)
        self.box(paper,(x,y+r-3.81,100.09),(.31,1.17,.16))

    def keypad(self):
        # Tastiera di selezione. Le scritte vengono applicate nel gioco a Z=98.31.
        self.box(iron,(36.79,-.67,95.78),(32.42,44.41,.63),1.36,.27)
        for i in range(4):
            x = 25+7.86*i
            for j in range(5):
                y = -18+8.7*j
                self.box(black,(x,y,96.36),(7.49,7.53,1.1),1.15,.42,2)
                self.box(silver if j==0 else grey,(x,y,96.88),(6.93,6.91,.72),.97,.28,2)
                self.box(paper if j==0 else teal,(x,y,97.57),(6.5,6.5,1.29),.91,.46,3)
                if j:
                    self.box(black,(x,y+2.13,98.21),(3.32,.68,.18),.3)
                    self.box((led if j==2 else red) if i==(j%4) else grey,
                             (x,y+2.13,98.313),(2.74,.34,.15),.14)
                    self.box(iron,(x,y-1.89,98.21),(4.48,.21,.13))
                elif i==0:
                    self.box(black,(x,y,98.224),(2.77,2.77,.14),.26)
                elif i==2:
                    for side in (-1,1):
                        self.box(black,(x+side*.86,y,98.224),(1,3.09,.14),.21)
                else:
                    for u in ((0,) if i==1 else (-1.13,1.13)):
                        size = 1.65 if i==1 else .91
                        self.loft(black,[[(x+u-size,y-1.63,h),(x+u+size,y,h),
                                         (x+u-size,y+1.63,h)] for h in (98.18,98.31)],False)
        # Uscite cuffia con controllo di livello sul fianco destro.
        self.box(teal,(60.3,-8.19,95.77),(13.37,33.52,.62),1.82,.24)
        self.lathe(60.3,-.88,96.06,[(4.56,-.11,black),(4.56,.36,silver),
                                    (4.11,.71,black),(3.86,.71,iron),(3.72,3.99,silver),
                                    (3.53,4.27,grey),(2.91,4.27,teal),(2.68,4.4,teal)],36,flat=True)
        self.box(paper,(60.3,1.05,100.51),(.46,2,.19),.16)
        for i in range(-12,13):
            a = i*.196
            self.box(paper,(60.3+5.33*sin(a),-.88+5.33*cos(a),96.13),
                     (.18,1.01 if i%4==0 else .55,.15),rotation=(0,0,-a*360/tau))
        for dx in (-2.93,2.93):
            x = 60.3+dx
            self.rod(black,(x,-12,96.03),(x,-12,96.4),2.39,24)
            self.lathe(x,-12,96.29,[(1.94,0,silver),(1.94,.76,silver),
                                    (1.62,1.05,brass),(.95,1.05,iron),
                                    (.74,.91,black),(.74,0,black)],24,flat=True,closed=True)
            self.box(iron,(x,-19.49,96.2),(4.84,6.85,.94),.81,.27)
            self.box(paper,(x,-19.49,97.06),(3.46,5.69,1.42),.72,.41,2,(11,0,0))
            self.box(red if dx>0 else led,(x,-18.48,97.97),(1.89,.62,.2),.24)

    def transport(self):
        # Selettore della velocità di scorrimento. Due pulsanti a scatto
        # ai lati del pomello zigrinato richiamano i punti di montaggio.
        x,y = -54,7.63
        self.box(teal,(x,-5.82,95.67),(25.41,40.31,.45),1.83,.21,4)
        self.wheel(x,-11.06,11.06)
        self.lathe(x,y,95.88,[(5.07,-.14,iron),(5.07,.23,iron),(4.58,.44,grey),
                              (4.11,.44,black),(3.96,.79,black),(3.96,2.88,silver),
                              (3.77,3.8,silver),(3.49,4.27,brass),(3.14,4.27,black),
                              (3.14,4.51,grey),(2.81,4.73,teal)],36,flat=True)
        for k in range(24):
            a = k*tau/24
            self.box(iron,(x+3.99*cos(a),y+3.99*sin(a),97.79),(.34,.49,2.47),
                     .13,.09,1,(0,0,k*15))
        self.box(paper,(x,y+1.6,100.63),(.43,2.01,.22),.19,.07)
        for k in range(-8,9):
            a = k*.27
            self.box(red if k==0 else paper,(x+5.73*sin(a),y+5.73*cos(a),95.93),
                     (.24,1.22 if k%4==0 else .57,.19),rotation=(0,0,-a*360/tau))
        for s in (-1,1):
            u = x+9.32*s
            self.box(black,(u,y,96.17),(4.97,10.61,.91),1.16,.41,3)
            for k in (-1,1):
                v = y+k*2.52
                self.box(grey,(u,v,96.65),(4.16,4.58,1.04),.86,.31,3)
                self.box(iron if k>0 else paper,(u,v,97.3),(3.87,4.16,1.29),.91,.54,3)
                if k>0:
                    self.rod(led,(u,v,97.87),(u,v,98.05),.78,20)
                else:
                    self.box(black,(u,v,97.96),(2.18,.44,.17))
                    if s>0:
                        self.box(black,(u,v,97.99),(.44,2.18,.21))
        # Indici di canale sul frontale. Le strisce sono ribassate per
        # lasciare libera la corsa della mano sulle maniglie degli apparati.
        for i in range(10):
            u = -38+6.05*i
            self.plate(iron,u,-29.53,92.11,4.93,1.64,.54,.43,.19)
            for k in range(3):
                self.plate((led if i<9 else red) if k==0 else grey,
                           u-1.42+1.42*k,-29.83,92.11,.98,.79,.27,.25)
        for u,v in ((-50.14,24.51),(65.11,-25.34),(-43.82,-23.14),(-64.43,-23.15),
                    (-64.41,13.16),(-43.77,13.16),(20.53,24.46),(50.84,24.46)):
            self.screw(u,v,95.75 if v>20 or u>0 else 95.92,.52,True)

    def speaker(self,s):
        x = s*63
        # Piede disaccoppiato. La feritoia verticale nel noce riceve
        # la copertura del passa-cavo e prosegue dietro lo zoccolo.
        self.box(iron,(x,23.7,97.32),(19.43,18.42,4.41),2.42,.74,4)
        self.box(silver,(x,23.7,99.13),(19.57,18.62,.76),2.44,.27,4)
        self.plate(walnut,x,23.6,117,18.55,36.73,17.92,2.63,1.12,4)
        self.plate(teal,x,14.42,116.86,14.79,31.54,1.7,2.47,.65,4)
        self.frame(x,13.8,116.86,12.99,29.88,2.27,
                   [(0,0,iron),(0,.64,brass),(.21,.89,brass),(.57,.89,iron),
                    (.83,.71,black),(.83,0,black)],3)
        self.plate(black,x,13.42,116.86,11.56,28.64,1.16,1.82,.38)
        for k in range(-3,4):
            self.plate(grey if k%2 else iron,x+k*1.41,12.83,116.86,.75,25.9,
                       1.15,.36,.19)
        for dx in (-6.14,6.14):
            for dz in (-14.1,14.1):
                self.screw(x+dx,13.67,116.86+dz,.36)
        self.plate(black,x,22.26,135.02,19.77,2.31,18.94,.97,.47)
        self.plate(walnut,x,21.99,163.58,21.41,56.92,21.22,3.98,1.87,5)
        self.plate(black,x,11.42,163.58,20.57,56.14,3.76,3.57,1.24,5)
        self.plate(iron,x,10.06,163.58,19.96,55.48,2.8,3.48,.93,6)
        self.frame(x,9.21,163.58,19.58,55.14,3.47,[
            (0,-.8,iron),(0,.61,grey),(.23,.94,silver),(.5,.94,grey),
            (.68,.79,black),(.68,-.8,black)])
        for k,(z,r) in enumerate(((148.64,8.31),(166.12,7.88),(180.76,5.25))):
            # Anello di fissaggio, membrana, sospensione e cupola parapolvere.
            # Il profilo ricade dentro al cestello senza tappare il cono.
            field = [(1,0,black),(1,.67,black),(.958,.95,silver),(.923,.95,iron),
                     (.893,.78,iron),(.823,.78,black),(.792,1.01,black),(.79,1.45,black),
                     (.764,1.81,black),(.71,2.04,black),(.663,1.95,black),(.62,1.54,black),
                     (.606,1.29,grey),(.549,1.12,grey),(.418,.85,grey),(.378,.74,grey),
                     (.35,.69,iron),(.317,1.48,iron),(.264,2.04,iron),(.17,2.35,iron),
                     (.095,2.46,iron)]
            if k==2:
                field = [(1,0,iron),(1,.62,grey),(.94,.88,silver),(.87,.88,black),
                         (.81,.57,black),(.76,.49,grey),(.67,.44,grey),(.54,.39,iron),
                         (.43,.61,iron),(.37,.95,silver),(.29,1.29,silver),(.17,1.44,silver)]
            self.lathe(x,8.78,z,[(r*q,h,mat) for q,h,mat in field],40)
            for i in range(6):
                a = tau*(i+.5)/6
                self.screw(x+.862*r*cos(a),8.04,z+.862*r*sin(a),.258)
            if k==2:
                # Protezione del tweeter. Archi distanziati dalla cupola.
                for i in range(-4,5):
                    w = (3.53**2-(.77*i)**2)**.5
                    self.tube(black,[(x+w*t,6.72+1.63*(.046*i*i+(w*t/3.53)**2),
                                      z+i*.77,.083) for t in (-1,-.66,-.33,0,.33,.66,1)],6)
        # Condotto di accordo svasato, quattro viti agli angoli e
        # due traversine che separano le tre luci inferiori.
        self.plate(black,x,8.51,138.8,11.23,2.77,.68,1.3,.19)
        self.frame(x,8.52,138.8,11.81,3.14,1.49,
                   [(0,0,iron),(0,1.23,grey),(.26,1.49,grey),(.49,1.49,iron),
                    (.69,1.23,black),(.83,0,black)],4)
        for dx in (-1.71,1.71):
            self.plate(iron,x+dx,7.64,138.8,.31,1.93,1.32,.14)
        for dx in (-7.81,7.81):
            for dz in (-24.18,24.18):
                self.screw(x+dx,8.63,163.58+dz,.43)

    def display(self):
        # I due montanti ricevono monitor, strumenti e targhetta superiore.
        for s in (-1,1):
            x = 44*s
            self.box(iron,(x,29.91,152),(6,6,131),2,.5)
            self.box(grey,(x,29.91,214.21),(6.48,6.48,2.86),2,.39)
            for h in (118,144,184,207):
                self.box(black,(x,25,h),(9,6.48,6),1.12,.46)
            self.speaker(s)
        # Il monitor viene applicato a Y=10.93. L'apertura rettilinea è
        # più larga di 6 mm per lasciare visibili tutti i pixel ai lati.
        self.plate(iron,0,19,164,103,63,12,4,1.38,6)
        self.plate(black,0,12.6,164,96,55,2,1.71,.44,5)
        self.plate(black,0,11.52,164,92.63,52.4,.51,1.12,.15,4)
        self.frame(0,12.79,164,102.55,62.1,5.34,[
            (0,-1.23,iron),(0,.55,grey),(.34,1.18,grey),(.87,1.63,grey),
            (1.42,1.71,black),(1.72,1.46,black),(1.93,1.71,iron),
            (2.31,2.16,iron),(3.1,2.42,iron),(4.04,2.42,black),
            (4.38,2.18,black),(4.85,1.68,black),(4.85,-1.12,iron)],6)
        for side in (-1,1):
            for h in (138.4,164,189.6):
                self.screw(side*49.81,11.11,h,.41)
            # Feritoie laterali del carter e copertura sopra il display.
            for j in range(18):
                self.box(black,(side*51.41,19.61,150.16+1.59*j),(.47,6.12,.78),.2,.09,1)
        self.plate(black,30.5,10.6,134.89,30.07,2.48,1.39,1.12,.32)
        for j in range(6):
            x = 20.86+3.46*j
            self.lathe(x,9.96,134.89,[(.92,-.31,black),(.92,.24,silver),(.79,.42,grey)],14)
        self.lathe(42.43,9.96,134.89,[(.93,-.31,iron),(.93,.19,silver),(.69,.31,led),
                                     (.54,.48,led)],16)
        # Portata del segnale rappresentata da tacche corte sotto il ritorno.
        for i in range(27):
            self.plate(black,-43+i*1.24,10.29,134.99,.53,1.28,.65,.24,.1,1)
        # Ponte di ascolto. La faccia grigia è sul piano Y=8.36.
        self.plate(iron,0,18.06,117.18,103.47,29.52,17.94,2.72,1.19,5)
        self.plate(grey,0,9.86,117.18,102.4,28.94,3,2.31,.86,5)
        for s in (-1,1):
            self.meter(s)
        # Targhetta superiore. Il campo fra i fanali rimane libero
        # per la scritta CONTROLLO SALA in corrispondenza di Y=13.75.
        self.plate(walnut,0,20.46,207,136,16,10.68,2.31,.91,4)
        self.plate(iron,0,15.46,207,135.21,15.27,2.23,1.91,.54,4)
        self.plate(teal,0,14.63,207,133.7,14.12,1.31,1.76,.41,4)
        self.frame(0,14.16,207,132.39,13.12,1.46,[
            (0,0,iron),(0,.37,brass),(.19,.56,brass),(.4,.56,iron),
            (.57,.36,black),(.57,0,black)],4)
        for s in (-1,1):
            x = 56*s
            slot = red if s<0 else led
            self.lathe(x,14.21,207,[(5.21,0,black),(5.21,.87,iron),(4.97,1.19,grey),
                                    (4.54,1.19,black),(4.34,1.61,silver),(4.09,2.08,silver),
                                    (3.71,2.08,black),(3.53,1.52,black),(3.23,1.52,slot),
                                    (3.13,2.28,slot),(2.81,2.99,slot),(2.1,3.49,slot),
                                    (1.27,3.69,slot)],36)
            for j in range(20):
                a = j*tau/20
                self.rod(iron,(x+4.57*cos(a),13.11,207+4.57*sin(a)),
                         (x+4.57*cos(a),12.65,207+4.57*sin(a)),.19,6)
            for u in (46.6,63.17):
                for h in (203.32,210.68):
                    self.screw(s*u,13.92,h,.52)
            for j in range(7):
                self.plate(iron,s*48.64,13.84,203.37+1.21*j,1.73,.34,.51,.15,0,2)


def build(name):
    m = Desk()
    m.rack()
    m.transport()
    for i in range(10):
        m.channel(i)
    m.keypad()
    m.display()
    m.collision((0,0,48),(141,64,96))
    m.collision((0,20,155),(145,27,118))
    return m.finish(name,160000)


if __name__ == "__main__":
    export_static(__file__,build)
