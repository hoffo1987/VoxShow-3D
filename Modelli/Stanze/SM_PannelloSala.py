"""Rivestimento della platea in feltro teso su vele sagomate a tutta altezza."""

from math import cos, sin, pi
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


graphite, indigo = "MI_Petrolio", "MI_Parete"
steel, shadow = "MI_Metallo", "MI_Tela"


def joint(k, h):
    """Traccia delle fughe sul fondo. I bordi di due campate restano a piombo."""
    t = (h-243)/198
    if k == 0:
        return -145
    if k == 1:
        return -79+19*sin(t*2.33+.54)
    if k == 2:
        return 21*sin(t*2.02)
    if k == 3:
        return 77+15*sin(t*2.42-.69)
    return 145


def point(x, depth, h):
    # La giunta di servizio è in pendenza. La torsione si azzera al pavimento
    # e in sommità. H è la quota prima della posa, Z quella del pezzo finito.
    rise = max(0, min((h-7)/88, (399-h)/304))
    return x, -depth, h+.196*rise*x


class Bay(Model):
    """Una campata da 297 × 404 cm. L'origine è sull'asse del dorso, sotto la veletta."""

    def back(self):
        self.box(shadow,(0,-.8,203),(297,404,6),2.16,.52,3,(90,0,0))
        for s in (-1,1):
            # Spigolo risvoltato e battuta del tessuto dietro il filo del pilastro.
            self.box(steel,(s*146.28,-6.14,203),(3.36,5.47,401),.84,.49)
            self.box(shadow,(s*145.36,-8.92,203),(.85,1.28,400.1),.37,.16)
            # Il noce si vede soltanto nel bordo arretrato sotto il battiscopa
            # e nel sottile risvolto alto, all'innesto della veletta.
            z = 203+s*199.47
            self.box("MI_Noce",(0,-7.95,z),(286.48,10.06,4.78),1.35,.67,3)
            self.box("MI_Legno",(0,-12.87,z-s*1.07),(285.9,.61,.88),.28,.17)
        self.collision((0,-7.5,203),(297,19,404))

    @staticmethod
    def profile(k,h,compression,tuck):
        # La piega si sposta fra piede e testa. Il lato corto risale fino alla
        # costa arrotondata, quello lungo si distende fino alla piega seguente.
        left = joint(k,h)+(5.65 if k == 2 else 1.24)+tuck
        right = joint(k+1,h)-(5.65 if k == 1 else 1.24)-tuck
        peak = .32+.102*sin(.0128*h+k*.55)
        crest = (19.8+3.45*cos(.0139*h+k*1.38))*compression
        width = right-left
        def at(t, depth):
            x = left+t*width
            return point(x,depth,h)
        def rise(t, f):
            return at(peak*t,11.44+crest*f)
        def fall(t, f):
            return at(peak+(1-peak)*t,11.44+crest*f)
        # Due pieghe fini nel risvolto mantengono la cucitura arretrata.
        return [at(.019,3.54),at(.003,5.6),at(0,8.52),at(.004,10.38),
                rise(.115,.038),rise(.235,.107),rise(.44,.301),
                rise(.677,.724),rise(.788,.881),rise(.86,.953),
                rise(.94,.992),rise(1,1),
                fall(.046,.992),fall(.116,.941),fall(.228,.796),
                fall(.408,.451),fall(.592,.192),fall(.736,.079),
                fall(.818,.046),fall(.848,.041),fall(.858,.018),
                fall(.872,.011),fall(.886,.034),fall(.91,.028),
                fall(.962,.007),at(.993,10.85),at(.999,9.79),at(1,7.63),
                at(.995,5.08),at(.978,3.48)]

    def sail(self, k, lower, upper, fabric):
        # Il tessuto si stringe all'aggancio delle traverse e si gonfia a metà campata.
        selvedge = [(.0,.54,1.97),(.47,.67,1.08),(1.41,.84,.48),
                    (2.94,.949,.08),(5.42,.992,.02),(8.2,1,0)]
        count = round((upper-lower)/13.6)
        levels = [(lower+t,c,s) for t,c,s in selvedge]
        levels += [(lower+8.2+(upper-lower-16.4)*i/count,1,0) for i in range(1,count)]
        levels += [(upper-t,c,s) for t,c,s in selvedge[::-1]]
        rings = [self.profile(k,*level) for level in levels]
        start = len(self.surface)
        self.loft(fabric,rings)
        for i in range(len(rings)-1):
            # Il sottosquadro della cucitura assorbe la luce anche al livello più basso.
            j = start+i*len(rings[0])
            self.surface[j+20] = (shadow,True)
            self.surface[j+28] = (shadow,True)
        # Bordino riportato nella fuga. Il capo del cordone segue il risvolto del telo.
        self.tube(fabric,[(*ring[22],.27) for ring in rings],7)

    def plinth(self):
        # Canale d'ispezione in lamiera piegata. La nervatura e le due gole
        # strombate corrono sullo stesso piano inclinato delle teste imbottite.
        x0,x1 = -144,144
        section = [(3.38,88.82),(3.38,101.24),(13.28,101.24),
                   (14.2,100.96),(14.6,100.31),(14.66,99.63),
                   (14.31,99.16),(13.62,98.78),(13.58,97.82),
                   (14.05,97.31),(14.35,97.01),(14.36,93.04),
                   (14.05,92.61),(13.57,92.25),(13.62,91.19),
                   (14.28,90.88),(14.62,90.4),(14.54,89.71),
                   (14.08,89.07),(13.25,88.82)]
        self.loft(steel,[[point(x,d,h) for d,h in section] for x in (x0,x1)],False)
        for h in (91.74,98.34):
            self.rod(shadow,point(x0+.46,13.69,h),point(x1-.46,13.69,h),.33,8)
        # Quattro gruppi di feritoie fra gli attacchi. Il foro attraversa
        # la lamiera e lascia intravedere il feltro nero del sottostrato.
        for x in (-104,-36,36,104):
            self.vents(x)
        # Fissaggi della fascia di servizio con brugola incassata.
        for x in (-136,-72,0,72,136):
            self.tube(steel,[(*point(x,d,95),r) for d,r in
                            [(13.91,1.18),(14.6,1.18),(14.96,.97),(15.13,.77)]],12)
            self.rod(shadow,point(x,14.95,95),point(x,15.2,95),.39,6)

    def vents(self, x):
        def rounded(u, d, w, h, r):
            ring = []
            for k,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                for j in range(3):
                    a = (k+j*.5)*pi*.5
                    xx = u+sx*(w-r)+r*cos(a)
                    ring.append((xx,-d,95+.196*xx+sz*(h-r)+r*sin(a)))
            return ring
        self.loft(shadow,[rounded(x,d,24.53,1.43,.57) for d in (14.21,14.53)],False)
        for i in range(-5,6):
            u = x+i*4.44
            start = len(self.surface)
            self.loft(steel,[rounded(u,14.42,2.185,1.32,.19),
                             rounded(u,14.84,2.185,1.32,.19),
                             rounded(u,14.84,1.52,.62,.56),
                             rounded(u,14.73,1.43,.53,.49),
                             rounded(u,14.42,1.43,.53,.49)],False,closed=True)
            for j in range(12):
                self.surface[start+36+j] = (shadow,True)

    def reveal(self,k):
        # Due nervature del telaio affiorano sul fondo delle pieghe.
        for s in (-1,1):
            for a,b in [(6.2,89.6),(100.4,399.8)]:
                rings = []
                for i in range(24):
                    h = a+(b-a)*i/23
                    x = joint(k,h)
                    section = [(-.39,3.32),(-.49,8.82),(-.32,9.49),(.13,9.68),
                               (.39,9.36),(.47,8.79),(.34,3.26)]
                    rings.append([point(x+s*.59+w,d,h) for w,d in section])
                self.loft(steel,rings)

    def upholstery(self):
        self.back()
        self.plinth()
        for k in range(4):
            self.sail(k,7.69,87.89,graphite)
            self.sail(k,102.13,398.12,(indigo,graphite,indigo,graphite)[k])
        for k in (1,3):
            self.reveal(k)


def build(name):
    wall = Bay()
    wall.upholstery()
    wall.reveal(2)
    return wall.finish(name, 34000)


if __name__ == "__main__":
    export_static(__file__, build)
