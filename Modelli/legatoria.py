"""Legatoria dello studio. Misure in cm, testa del volume verso +Y."""

from math import cos, exp, pi, sin, sqrt, tanh

import bpy
from mathutils import Vector

from comune import Model, material


PAPER = "MI_Carta"
TEAL = "MI_Petrolio"
IVORY = "MI_Avorio"
RUST = "MI_Labbra"
BRASS = "MI_Ottone"


class Binding(Model):
    """Un'unica stampa avvolge quarta, costa e prima di copertina."""

    def __init__(self, hard):
        super().__init__()
        self.hard = hard
        self.printed = "MI_Libro" if hard else "MI_Rivista"
        self.lining = TEAL if hard else PAPER
        self.uv = {}
        self.height = 12 if hard else 14.5
        self.left = -8.88 if hard else -10.5
        self.right = 9.45 if hard else 11
        self.middle = 1.5 if hard else .54
        self.arc = .62 if hard else .433
        self.skin = .27 if hard else .052
        self.margin = .044 if hard else .0

    def finish(self, name, limit):
        for slot in (self.printed, PAPER):
            if slot not in bpy.data.materials:
                mat = material("MI_Avorio").copy()
                mat.name = slot
        obj = super().finish(name, limit)
        surface = obj.data.uv_layers.active.data
        for index, coords in self.uv.items():
            for i, uv in zip(obj.data.polygons[index].loop_indices, coords):
                surface[i].uv = uv
        return obj

    def lift(self, x, y):
        # La punta del fascicolo si arriccia per pochi millimetri.
        if self.hard:
            return 0
        return (.115*exp(-((x-11)/2.6)**2-((y+14.5)/3.3)**2)
                + .06*exp(-((x-9)/4)**2-((y-14.5)/4.3)**2))

    def section(self, y, inner, bevel):
        """Linea di piega del rivestimento, dall'unghia posteriore fino all'anteriore."""
        r = .265 if self.hard else .094
        f = max(0, 1-(self.height-abs(y))/r)
        right = self.right-r*(1-sqrt(1-f*f))
        groove = [.0,.29,.45,.57,.67,.76,.855,.94,1.05,1.22,1.54] if self.hard else [
            .0,.14,.27,.39,.61,.92,1.35]
        lip = .06 if self.hard else .012
        cuts = [self.left+t for t in groove]+[-5,-2,1.5,right-4,right-2.6,right-1.6,
                                               right-.72,right-.33,right-lip,right-.25*lip,right]
        depth = self.skin-bevel if inner else bevel
        radius = self.middle-self.margin-depth

        def board(x, sign):
            # Compressione della tela in corrispondenza del canaletto.
            crease = (.087*exp(-((x+8.13)/.187)**2) if self.hard else
                      .017*exp(-((x+10.16)/.151)**2))
            roll = max(0, (x-right+lip)/lip)**2
            edge = lip*(1-2*depth/self.skin)*roll
            z = self.middle+sign*(radius-crease*(.14 if inner else 1)-edge)
            z += self.lift(x,y)*(.88 if inner else 1) if sign > 0 else 0
            return x,z,.5+sign*(.04+.46*(x-self.left)/(self.right-self.left))

        points = [board(x,-1) for x in reversed(cuts)]
        for i in range(1,28):
            a = pi*i/28
            points.append((self.left-(self.arc-depth)*sin(a), self.middle-radius*cos(a),
                           .46+.08*i/28))
        return points+[board(x,1) for x in cuts]

    def cover(self):
        # Ogni stazione contiene il lato stampato e il suo risvolto interno.
        e = self.height
        b = .048 if self.hard else .009
        ticks = [0,b*.25,b,.09,.16,.22,.29,.54,1.,1.72,2.54,3.98,5.63,8.19,10.31]
        stations = [-e+t for t in ticks]+[0]+[e-t for t in reversed(ticks)]
        last = None
        for y in stations:
            edge = max(0,1-(e-abs(y))/b)
            row = []
            for inner in (False,True):
                part = self.section(y,inner,b*edge**2)
                row.append([(len(self.vertices)+i,(u,.5+.5*y/e)) for i,(_,_,u) in enumerate(part)])
                self.vertices.extend(Vector((x,y,z)) for x,z,_ in part)
            front, back = row
            if last:
                a,bottom = last
                for j in range(len(front)-1):
                    face = (a[j],a[j+1],front[j+1],front[j])
                    self.uv[len(self.faces)] = [uv for _,uv in face]
                    self.face([k for k,_ in face], self.printed, True)
                    self.face((bottom[j+1][0],bottom[j][0],back[j][0],back[j+1][0]),
                              self.lining, True)
                for i in (0,-1):
                    rim = (bottom[i][0],a[i][0],front[i][0],back[i][0])
                    self.face(rim if i==0 else rim[::-1], self.lining)
            if abs(y)==e:
                for j in range(len(front)-1):
                    rim = (front[j+1][0],front[j][0],back[j][0],back[j+1][0])
                    self.face(rim if y<0 else rim[::-1], self.lining)
            last = row

    def pages(self):
        """Fascicoli raccolti in un blocco. Le carte arretrano al centro del taglio concavo."""
        cuts, group = (84,7) if self.hard else (46,4)
        half = self.middle-self.margin-self.skin+.005
        height = self.height-(.452 if self.hard else .12)
        right = self.right-(.41 if self.hard else .139)
        rings = []

        def edge(v, tuck, wobble, overhang):
            z = self.middle+half*v
            bow = sqrt(max(0,1-v*v))
            x0 = self.left+.012-(self.arc-self.skin+.021)*bow
            x1 = right-tuck+wobble-(.124 if self.hard else -.026)*bow
            h = height-tuck+overhang
            # Le facciate lucide seguono appena il lembo della copertina.
            points = []
            for sign in (1,-1):
                line = [(x1,h-.075),(x1-.024,h-.024),(x1-.086,h),
                        (x1-1.12,h+.0018),(x1-3.32,h+.0038),(x0+.092,h),
                        (x0+.026,h-.021),(x0,h-.084)]
                if sign < 0:
                    line.reverse()
                for x,y in line:
                    # La carta interna è trattenuta dalle segnature. La sua diagonale
                    # triangolata deve restare sotto la copertina anche lontano dal lembo.
                    curl = .034*tanh(self.lift(x,sign*y)/.045)
                    points.append((x,sign*y,z+curl*(.5+.5*v)**3))
            return points

        rings.append(edge(-1,.03,0,0))
        for i in range(cuts):
            # Incavo più pronunciato dove finisce ciascuna segnatura.
            jitter = .024*sin(i*1.453)+.016*cos(i*4.73)+.017*sin(i//group*4.95)
            step = .032 if (i+1)%group == 0 else .014
            for t, inset in ((.22,0),(.78,0),(1,step)):
                rings.append(edge(2*(i+t)/cuts-1,inset,jitter,.017*cos(i*2.83)))
        start = len(self.faces)
        self.loft(PAPER,rings,False)
        n = len(rings[0])
        for i in range(cuts):
            if i%group == group-1:
                k = start+(i*3+2)*n
                self.surface[k:k+n] = [(IVORY,False)]*n
