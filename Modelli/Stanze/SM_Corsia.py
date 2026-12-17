"""Pedata e alzata della sala. Lo spigolo a Y negativo è rivolto verso il palco."""

from math import cos, sin, pi
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


runner, binding, felt = "MI_Petrolio", "MI_Ocra", "MI_Parete"
steel, rubber, shade, lens = "MI_Ottone", "MI_Metallo", "MI_Tela", "MI_Opale"


class Face:
    """Coordinate sulla pedata o sull'alzata. La profondità è negativa sotto il piano finito."""

    def __init__(self, mesh, front):
        self.mesh = mesh
        self.front = front
        self.bottom, self.top = (-16.78, -3.64) if front else (-29.17, 38.39)
        self.light = -9.93 if front else -18.3

    def point(self, x, u, d):
        return (x,-38.5-d,u) if self.front else (x,u,d)

    def slab(self, mat, x, u, w, h, back, surface, radius=0, roll=0, steps=2):
        self.mesh.box(mat, self.point(x,u,(back+surface)*.5), (w,h,surface-back),
                      radius,roll,steps,(90,0,0) if self.front else (0,0,0))

    def ring(self, x, u, w, h, r, depth, steps):
        # Quattro archi centrati sulle tangenti, in senso antiorario.
        result = []
        for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for i in range(steps+1):
                a = (j+i/steps)*pi*.5
                dx = sx*(w*.5-r)+r*cos(a)
                du = sy*(h*.5-r)+r*sin(a)
                result.append(self.point(x+dx,u+du,depth))
        return result

    def surround(self, mat, x, u, levels):
        start = len(self.mesh.surface)
        self.mesh.loft(mat, [self.ring(x,u,*row,4) for row in levels],closed=True)
        for k in (3,len(levels)-1):
            for i in range(20):
                self.mesh.surface[start+20*k+i] = (mat,False)

    def carpet(self):
        # I due tagli della moquette laterale abbracciano le cassette. La
        # sede passante lascia la lente libera anche se la si guarda di sbieco.
        u = (self.top+self.bottom)*.5
        h = self.top-self.bottom
        self.slab(runner,0,u,93.76,h,-2.46,-.106,.38,.28,4)
        for side in (-1,1):
            x = side*67.38
            outer = [(40.41,h-.46,.36,-2.44),(40.71,h,.34,-1.89),
                     (40.68,h-.07,.42,-.49),(40.39,h-.32,.58,-.16)]
            inner = [(28.98,7.24,2.48,-.16),(28.57,6.83,2.22,-.37),
                     (28.43,6.69,2.18,-.78),(28.55,6.79,2.15,-2.44)]
            rings = [self.ring(x,u,*p,4) for p in outer]
            rings += [self.ring(63*side,self.light,*p,4) for p in inner]
            self.mesh.loft(felt,rings,False,closed=True)
            self.slab(shade,side*46.99,u,.59,h-.82,-2.37,-.43,.22)
            self.mesh.rod(runner,self.point(46.91*side,self.bottom+.51,-.29),
                          self.point(46.91*side,self.top-.51,-.29),.17,8)
            # La giunta fra la fascia centrale e i due fianchi è cucita a filo.
            for n in range(int((h-1.1)/3.03)):
                a = self.bottom+.82+3.03*n
                self.mesh.rod(felt,self.point(46.14*side,a,-.112),
                              self.point(46.14*side,a+1.93,-.112),.084,5)
            # Nastro di bordatura ripreso sotto il paragradino e al piede dell'alzata.
            self.slab(rubber,side*86.29,u,3.30,h-.08,-2.21,-.055,.44,.28)
            self.slab(binding,side*81.24,u,5.19,h-.47,-.28,-.087,.34,.077)
            for x1 in (79.03,83.45):
                self.mesh.rod(binding,self.point(side*x1,self.bottom+.54,-.093),
                              self.point(side*x1,self.top-.54,-.093),.089,7)
            for n in range(int((h-1.42)/2.43)):
                a = self.bottom+1.01+2.43*n
                for x1 in (79.61,82.87):
                    self.mesh.rod(felt,self.point(side*x1,a,-.086),
                                  self.point(side*x1,a+1.48,-.086),.069,5)

    def screw(self, x, u):
        m = self.mesh
        # Rondella brunita, testa svasata e incavo esagonale.
        m.rod(shade,self.point(x,u,-.35),self.point(x,u,-.057),.922,16)
        m.collar(steel,self.point(x,u,-.136),(0,-1,0) if self.front else (0,0,1),
                 .794,.524,.203,14)
        m.tube(rubber,[(*self.point(x,u,d),r) for d,r in
                       [(-.46,.48),(-.049,.51),(-.023,.419)]],12)
        m.rod(shade,self.point(x,u,-.15),self.point(x,u,-.009),.218,6)

    def diffuser(self, x, u, glass):
        # Profilo del vetro pressato. La faccia superiore ha nervature lenticolari
        # sotto la griglia. La superficie di passaggio resta sempre sopra la lente.
        path = [(-9.825, .38, 0), (-9.69, .66, .32), (-9.37, .88, .61), (-8.91, .978, .86)]
        for j in range(53):
            path.append(((j-26)*.332, 1, .41 if not j % 2 else 1))
        path.extend([(8.91, .978, .86), (9.37, .88, .61), (9.69, .66, .32), (9.825, .38, 0)])
        sections = []
        for dx, width, rise in path:
            surface = glass+.084*(rise-1)
            sections.append([self.point(x+dx, u+v*width, d) for v, d in
                             [(-1.28, -.88), (1.28, -.88), (1.475, surface-.162),
                              (1.37, surface-.051), (1.14, surface),
                              (-1.14, surface), (-1.37, surface-.051), (-1.475, surface-.162)]])
        self.mesh.loft(lens, sections)

    def marker(self, side):
        x,u = side*63,self.light
        m = self.mesh
        self.slab(shade,x,u,28.71,6.94,-2.67,-1.47,2.14)
        # Giunto elastico tra profilo e ritaglio del tessuto.
        self.surround(rubber,x,u,[(29.02,7.19,2.34,-1.79),(29.41,7.63,2.48,-.41),
                                  (29.32,7.55,2.46,-.22),(29.14,7.38,2.41,-.144),
                                  (27.07,5.46,1.56,-.144),(26.87,5.24,1.54,-1.79)])
        # Dalla faccia piana il bordo rientra con uno smusso fino al vetro.
        self.surround(steel,x,u,[(27.72,6.07,1.84,-1.57),(27.97,6.41,1.91,-.223),
                                 (27.89,6.29,1.86,-.139),(27.55,6.04,1.78,-.083),
                                 (21.39,4.52,1.44,-.083),(21.03,4.21,1.32,-.231),
                                 (20.72,3.92,1.21,-.64),(20.59,3.81,1.14,-1.57)])
        for end in (-1,1):
            self.screw(x+end*12.18,u)
        # Il vetro non arriva a filo del bordo esterno. Le lamelle scaricano
        # il peso sul telaio nella pedata e schermano la luce sull'alzata.
        self.slab(shade,x,u,21.12,4.09,-1.76,-.77,1.26)
        glass = -.43 if self.front else -.244
        self.diffuser(x, u-.13, glass)
        for i in (-2,-1,1,2):
            dx = x+(i-.5*(1 if i>0 else -1))*4.84
            # Tampone svasato, corto sul lato del vetro e più ampio in corrispondenza del telaio.
            levels = [(-2.16, .37, -.26), (-1.91, .326, -.152),
                      (-1.44, .237, -.118), (1.44, .237, -.118),
                      (1.91, .326, -.152), (2.16, .37, -.26)]
            m.loft(rubber, [[self.point(dx+w*radius, u+v, d) for w, d in
                             [(-1, -.82), (-1, h-.11), (-.68, h), (.68, h),
                              (1, h-.11), (1, -.82)]] for v, radius, h in levels])
        if self.front:
            # Visiera inclinata, ricavata nella costa alta della bocca.
            hood = [(.95,-1.04),(2.12,-.79),(2.04,-.126),
                    (1.05,-.095),(.81,-.19),(.54,-.67)]
            m.loft(rubber,[[self.point(x+dx,u+v,d) for v,d in hood]
                           for dx in (-9.98,9.98)],False)
        else:
            for end in (-1,1):
                self.slab(rubber,x,u+end*1.61,19.56,.36,-.79,-.172,.153,.08,1)


def nosing(m):
    # Sezione del profilato in un solo pezzo. Il labbro verticale copre il
    # bordo tagliato dell'alzata. La gola sul dorso accoglie il battistrada.
    section = [(-38.49,-3.69),(-38.41,-3.96),(-38.15,-4.12),(-37.69,-4.11),
               (-37.54,-3.92),(-37.49,-3.36),(-36.83,-3.14),(-35.77,-2.14),
               (-29.17,-2.09),(-28.93,-1.89),(-28.96,-.38),(-29.16,-.16),
               (-29.36,-.09),(-29.89,-.11),(-30.1,-.28),(-30.26,-.64),
               (-36.47,-.67),(-36.61,-.32),(-36.86,-.11),(-37.21,-.055),
               (-37.72,-.16),(-38.11,-.39),(-38.38,-.74),(-38.5,-1.18),
               (-38.48,-1.71),(-38.32,-1.91),(-38.26,-2.26),(-38.41,-2.51)]
    rings = [[(x,-34+(y+34)*s,-2+(z+2)*s) for y,z in section]
             for x,s in [(-87.97,.91),(-87.61,1),(87.61,1),(87.97,.91)]]
    m.loft(steel,rings)
    # Scanalatura scura sotto il naso e giunto elastico contro la moquette.
    m.rod(shade,(-87.41,-38.27,-2.14),(87.41,-38.27,-2.14),.129,8)
    m.box(shade,(0,-33.38,-.605),(174.94,6.52,.46),.63,.19,2)
    m.box(rubber,(0,-29.06,-.44),(174.63,.51,.73),.22,.13)
    # Sei inserti indipendenti in gomma scanalata con giunti
    # di dilatazione e nervature che si assottigliano ai capi.
    for i in range(-3,3):
        x = (i+.5)*27.9
        m.box(rubber,(x,-33.39,-.391),(27.62,5.98,.32),.39,.11,2)
        for j in range(5):
            y = -35.69+1.15*j
            profile = [(-.45,-.04),(.45,-.04),(.41,.084),(.27,.191),
                       (.12,.23),(-.12,.23),(-.27,.191),(-.41,.084)]
            # Intagli sfalsati nel battistrada. Il fondo continuo resta nella sede.
            shift = .84*(j % 2)-.42
            contour = [(-13.57, .58), (-13.27, 1)]
            for center in (-4.65+shift, 4.65+shift):
                contour += [(center-.32, 1), (center, .39), (center+.32, 1)]
            contour += [(13.27, 1), (13.57, .58)]
            m.loft(rubber, [[(x+dx, y+v*s, -.23+h*s) for v,h in profile]
                            for dx, s in contour])
    # Due terminali smontabili trattengono gli inserti nella gola.
    for s in (-1,1):
        m.box(steel,(s*85.65,-33.37,-.379),(3.23,6.47,.62),.56,.18)
        Face(m,False).screw(s*85.65,-33.37)


def build(name):
    step = Model()
    # Nucleo strutturale arretrato. I vani delle cassette non interferiscono
    # con la superficie del gradino precedente.
    step.box(felt,(0,1.1,-9.6),(176,74.8,14.8),.47,.19,3)
    step.box(shade,(0,-36.93,-16.53),(175.7,2.88,.94),.34,.19,3)
    # Battuta elastica fra il risvolto inferiore dell'alzata e il passo precedente.
    foot = [(-38.46,-16.88),(-37.96,-16.92),(-37.92,-16.04),
            (-38.17,-15.88),(-38.36,-15.96),(-38.45,-16.18)]
    step.loft(rubber,[[(x,y,z) for y,z in foot] for x in (-87.89,87.89)])
    step.box(shade,(0,37.95,-1.37),(175.76,1.08,2.44),.36,.18,2)
    for front in (False,True):
        face = Face(step,front)
        face.carpet()
        for side in (-1,1):
            face.marker(side)
    nosing(step)
    step.collision((0,0,-8.5),(176,77,17))
    return step.finish(name,24900)


if __name__ == "__main__":
    export_static(__file__, build)
