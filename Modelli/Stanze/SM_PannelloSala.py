"""Rivestimento della platea in feltro teso su vele sagomate a tutta altezza."""

from math import cos, sin, pi, dist
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


twill, felt = "MI_Petrolio", "MI_Parete"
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

    def __init__(self):
        super().__init__()
        self.cloth_uv = {}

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
        # La piega maggiore proietta ombra sulla piccola contropiega.
        # La linea di colmo cambia inclinazione tra pavimento e soffitto.
        left = joint(k,h)+(6.38 if k == 2 else 1.24)+tuck
        right = joint(k+1,h)-(6.38 if k == 1 else 1.24)-tuck
        peak = .309+.106*sin(.0137*h+k*.91)
        crest = (19.8+3.45*cos(.0139*h+k*1.38))*compression
        width = right-left
        tension = .81+.19*cos(.022*h+.95*k)
        def at(t, depth):
            return point(left+t*width,depth,h)
        def rise(t, f):
            return at(peak*t,11.44+crest*f)
        def fall(t, f):
            return at(peak+(1-peak)*t,11.44+crest*f)

        # Doppia vela. Al centro della campata la contropiega si allarga
        # mentre il colmo vicino si chiude. Una nervatura sul fianco
        # dell'onda arresta la luce prima del risvolto nel canale scuro.
        fullness = .77+.23*sin(.021*h+.72*k)
        def shoulder(t,f):
            return fall(t,.08+fullness*f)
        return [at(.019,3.54),at(.003,5.6),at(0,8.52),at(.004,10.38),
                rise(.112,.032),rise(.232,.058),rise(.409,.128),rise(.544,.287),
                rise(.651,.63),rise(.716,.798),rise(.803,.922),
                rise(.904,.988),rise(1,1),fall(.04,.987),fall(.105,.907),
                fall(.193,.747),fall(.262,.582),fall(.274,.539),fall(.287,.531),
                fall(.298,.554),fall(.316,.516),fall(.349,.402),fall(.399,.177),
                fall(.432,.079),fall(.453,.048),fall(.472,.034),fall(.496,.062),
                shoulder(.527,.097),shoulder(.563,.281),shoulder(.596,.489),
                shoulder(.628,.59),shoulder(.667,.629),shoulder(.698,.619),
                shoulder(.735,.565),shoulder(.774,.436),shoulder(.804,.249),
                fall(.832,.157*tension),fall(.854,.098*tension),fall(.87,.076),
                fall(.88,.039),fall(.891,.013),fall(.905,.039),fall(.917,.069),
                fall(.943,.078),fall(.972,.034),at(.993,10.89),
                at(.999,9.79),at(1,7.63),at(.995,5.08),at(.978,3.48)]

    def drape(self,rings,k):
        # Sviluppo della stoffa lungo le sezioni, in centimetri. Con una
        # proiezione piana il disegno si interromperebbe sulla costa stretta.
        # Conserviamo il verso della trama anche dove la vela cambia sezione.
        def lengths(row):
            u = [0.]
            for a,b in zip(row,row[1:]):
                u.append(u[-1]+dist(a,b))
            return u
        mid = lengths(rings[len(rings)//2])
        v = rings[0][12][2]
        for j,row in enumerate(rings):
            if j:
                v += dist(row[12],rings[j-1][12])
            for i,u in enumerate(lengths(row)):
                # Si distribuisce lo scarto fra lunghezza di posa e taglio
                # centrale per non concentrare la deformazione sulle cimose.
                self.cloth_uv[len(self.vertices)+j*len(row)+i] = (
                    (.65*u+.35*mid[i])/24+k*.317, v/24+.163*k)

    def finish(self,name,limit):
        obj = super().finish(name,limit)
        data = obj.data
        uv = data.uv_layers.active.data
        for face in data.polygons:
            if len(face.vertices) != 4 or face.vertices[0] not in self.cloth_uv:
                continue
            # La giunta di chiusura resta sul rovescio appoggiato al fondo.
            coords = [self.cloth_uv[i] for i in face.vertices]
            if abs(coords[0][0]-coords[1][0]) > 1:
                continue
            for index,st in zip(face.loop_indices,coords):
                uv[index].uv = st
        return obj

    def sail(self, k, lower, upper, fabric):
        # La tela viene tirata alle estremità e fissata dietro le traverse.
        selvedge = [(0,.45,2.4),(.7,.74,1.05),(1.89,.903,.39),
                    (4.38,.988,.07),(7.35,1,0)]
        count = round((upper-lower)/13.6)
        # La cucitura trasversale ferma il ripiego subito sopra e sotto
        # la griglia. Il risvolto arretra di cinque millimetri sulla costa.
        sewn = selvedge[:-1]+[(5.16,.956,.18),(5.84,.994,.035),selvedge[-1]]
        levels = [(lower+t,c,s) for t,c,s in (sewn if lower>95 else selvedge)]
        levels += [(lower+7.35+(upper-lower-14.7)*i/count,1,0) for i in range(1,count)]
        levels += [(upper-t,c,s) for t,c,s in reversed(sewn if upper<95 else selvedge)]
        rings = [self.profile(k,*level) for level in levels]
        start = len(self.surface)
        self.drape(rings,k)
        self.loft(fabric,rings)
        for i in range(len(rings)-1):
            j = start+i*len(rings[0])
            # Il cambio di tessuto avviene nel fondo dei due canali.
            reverse = felt if fabric==twill else twill
            for p in range(25,40):
                self.surface[j+p] = (reverse,True)
            for p in (24,25,39,48):
                self.surface[j+p] = (shadow,True)
        self.tube(fabric,[(*ring[42],.262) for ring in rings],6)
        # Cordoncino in tinta sotto la nervatura sulla faccia del cuscino.
        self.tube(fabric,[(*ring[19],.223) for ring in rings],6)
        edge = rings[4 if lower>95 else -5]
        for a,b in zip(edge[10:20:2],edge[11:21:2]):
            if dist(a,b) > 1.05:
                # Estremità del filo nascoste nella cucitura a ogni punto.
                self.rod(fabric,tuple(.86*u+.14*v for u,v in zip(a,b)),
                         tuple(.14*u+.86*v for u,v in zip(a,b)),.094,4)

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
        for i in range(-4,5):
            u = x+i*5.42
            start = len(self.surface)
            self.loft(steel,[rounded(u,14.42,2.654,1.28,.19),
                             rounded(u,14.84,2.677,1.32,.19),
                             rounded(u,14.84,1.91,.62,.56),
                             rounded(u,14.42,1.81,.53,.49)],False,closed=True)
            for j in range(12):
                self.surface[start+24+j] = (shadow,True)

    def trunk(self):
        # Copricavo a sezione ripiegata. La stessa guida riceve la lampada
        # o rimane chiusa nelle campate senza punto luce.
        half = [(-6.07,3.21),(-6.14,8.94),(-5.71,10.48),(-5.09,10.96),
                (-4.65,10.91),(-4.42,10.59),(-4.14,9.78),(-3.41,9.18)]
        profile = half+[(0,8.92)]+[(-x,d) for x,d in half[::-1]]
        for a,b,count in ((6.17,87.58,8),(102.42,399.07,26)):
            rings = []
            for i in range(count+1):
                h = a+(b-a)*i/count
                rings.append([point(joint(2,h)+x,d,h) for x,d in profile])
            self.loft(steel,rings)

    def spine(self):
        # Il coperchio della guida a secco è in tre pezzi, con fondo in
        # gomma e costola in noce fresato fissata nelle due battute laterali.
        outline = [(-3.8,8.88),(-3.77,10.08),(-3.32,10.57),(-2.87,10.39),
                   (-2.32,10.21),(-1.85,10.81),(-1.41,12.86),(-.98,13.61),
                   (0,13.92),(.98,13.61),(1.41,12.86),(1.85,10.81),
                   (2.32,10.21),(2.87,10.39),(3.32,10.57),(3.77,10.08),(3.8,8.88)]
        for a,b,n in ((8.1,86.72,8),(103.62,248.11,14),(248.83,397.2,14)):
            rings = []
            for i in range(n+1):
                h = a+(b-a)*i/n
                rings.append([point(joint(2,h)+x,d,h) for x,d in outline])
            base = len(self.surface)
            self.loft(shadow,rings)
            for j in range(n):
                for p in range(5,11):
                    self.surface[base+j*len(outline)+p] = ("MI_Noce",True)

    def reveal(self,k):
        # Due nervature del telaio affiorano sul fondo delle pieghe.
        for s in (-1,1):
            for a,b in [(6.2,89.6),(100.4,399.8)]:
                rings = []
                count = 8 if a < 10 else 22
                for i in range(count+1):
                    h = a+(b-a)*i/count
                    x = joint(k,h)
                    section = [(-.39,3.32),(-.49,8.82),(-.32,9.49),(.13,9.68),
                               (.39,9.36),(.47,8.79),(.34,3.26)]
                    rings.append([point(x+s*.59+w,d,h) for w,d in section])
                self.loft(steel,rings)

    def upholstery(self):
        self.back()
        self.plinth()
        self.trunk()
        for k in range(4):
            self.sail(k,7.69,87.89,twill)
            self.sail(k,102.13,398.12,(felt,twill,felt,twill)[k])
        for k in (1,3):
            self.reveal(k)


def build(name):
    wall = Bay()
    wall.upholstery()
    wall.spine()
    return wall.finish(name, 41000)


if __name__ == "__main__":
    export_static(__file__, build)
