"""Testata del braccio con capsula, sospensione elastica e filtro antipop."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static
from braccio import pivot, WRIST


def pop_filter(m, dark, gold, steel):
    # Il telo traslucido è un disco indipendente in Unreal. Il bordo entra
    # per 0,7 mm nella scanalatura del telaio (raggio interno 61,7 mm).
    def rim(slot, profile):
        m.loft(slot, [[(-30+r*cos(i*tau/96), -10-y, 86+r*sin(i*tau/96))
                       for i in range(96)] for r, y in profile], closed=True)

    rim(dark, [(6.70, -.54), (6.81, -.44), (6.84, -.32), (6.84, .32),
               (6.81, .44), (6.70, .54), (6.32, .54), (6.21, .46),
               (6.17, .35), (6.17, -.35), (6.21, -.46), (6.32, -.54)])
    rim(gold, [(6.83, -.12), (6.88, -.07), (6.88, .07), (6.83, .12)])
    for sign in (-1, 1):
        m.collar("MI_Tela", (-30, -10+sign*.17, 86), (0, 1, 0), 6.29, 6.12, .23, 96)
        m.collar(steel, (-30, -10+sign*.54, 86), (0, 1, 0), 6.67, 6.36, .088, 96)
    # Bordi torniti e sei viti incassate. I tagli seguono il serraggio di ciascuna vite.
    for i in range(6):
        a = i*tau/6
        x, z = -30+6.51*cos(a), 86+6.51*sin(a)
        m.rod(dark, (x, -10.52, z), (x, -10.59, z), .228, 16)
        m.tube(gold, [(x, y, z, r) for y, r in (
            (-10.58,.184), (-10.63,.184), (-10.675,.146))], 16)
        dx, dz = .118*cos(7*a+.54), .118*sin(7*a+.54)
        m.rod(dark, (x-dx, -10.675, z-dz), (x+dx, -10.675, z+dz), .031, 6)
    # Snodo laterale a ore quattro e mezza. Il flessibile passa a destra
    # dell'attenuatore e termina nel manicotto al di sotto del telaio.
    cable(m, [(-25, -2.63, 72), (-25, -5.23, 72), (-25.46, -8.67, 73.96),
              (-25.56, -9.73, 76.54), (-25.56, -9.75, 78.98)], .41)
    m.rod(steel, (-25, -2.71, 72), (-25, -4.18, 72), .68, 20)
    m.rod(gold, (-25, -4.1, 72), (-25, -4.32, 72), .71, 20)
    m.tube(dark, [(-25.56, -9.75, h, r) for h, r in (
        (77.32, .51), (77.54, .69), (79.88, .69), (80.77, .97))], 24)
    for i in range(4):
        h = 77.63+.29*i
        m.rod(steel, (-25.56, -9.75, h), (-25.56, -9.75, h+.12), .715, 18)
    m.rod(gold, (-25.56, -9.75, 79.21), (-25.56, -9.75, 79.52), .72, 24)
    m.rod(dark, (-25.56, -10.6, 80.79), (-25.56, -9.24, 80.79), 1.09, 28)
    m.rod(gold, (-25.56, -10.68, 80.79), (-25.56, -10.58, 80.79), .84, 28)
    m.collar(steel, (-25.56, -10.69, 80.79), (0, 1, 0), .54, .27, .12, 6)
    # L'insegna in basso porta la stessa onda del leggio.
    m.box(steel, (-30, -10.42, 79.82), (4.38, 1.78, .44), .82, .11, 6, (90, 0, 0))
    m.box(dark, (-30, -10.52, 79.82), (4.12, 1.56, .38), .71, .12, 6, (90, 0, 0))
    for i, size in enumerate((.29, .63, 1.01, .54, 1.19, .74, .31)):
        m.box(gold, (-30+(i-3)*.41, -10.72, 79.82), (.21, size, .08), .09, 0, 3, (90, 0, 0))


def diaphragm(m, dark, gold, steel):
    # Capsula a doppia faccia su un piede isolato, dietro il cestello aperto.
    z = 87.62
    m.tube(dark, [(-30, 0, h, r) for h, r in (
        (83.76, 1.07), (84.28, 1.07), (84.51, .65), (85.62, .65))], 32)
    m.rod(steel, (-30, 0, 84.61), (-30, 0, 84.92), .76, 32)
    m.rod(dark, (-30, -.52, z), (-30, .52, z), 2.19, 64)
    for sign in (-1, 1):
        def at(y, x=0, h=0):
            return -30+x, y*sign, z+h

        m.collar(steel, at(.48), (0,1,0), 2.18, 1.66, .32, 64)
        m.collar(gold, at(.65), (0,1,0), 2.06, 1.61, .095, 64)
        m.rod("MI_Ocra", at(.515), at(.592), 1.7, 64)
        m.collar(dark, at(.612), (0,1,0), 1.65, 1.54, .086, 64)
        for i in range(12):
            a = (i+.5)*tau/12
            x, h = 1.85*cos(a), 1.85*sin(a)
            m.rod(dark, at(.666,x,h), at(.716,x,h), .117, 10)
            m.rod(steel, at(.709,x,h), at(.735,x,h), .073, 6)
        # Il cavetto scavalca la ghiera prima di rientrare nel piede.
        m.rod(gold, at(.58), at(.73), .28, 24)
        m.rod(steel, at(.71), at(.81), .137, 12)
        m.tube("MI_Tela", [(*at(y,x,h), .052) for y,x,h in (
            (.76,0,0), (.95,.1,-.38), (1.04,.28,-1.62), (.97,.31,-2.14),
            (.82,.22,-2.57), (.44,.09,-2.83))], 8)


def grille(m, dark, gold, steel):
    diaphragm(m, dark, gold, steel)
    # Due famiglie di eliche. Ad ogni incrocio una passa sopra e l'altra
    # sotto. I fili si alternano anche lungo la cupola, fino al fermo.
    count = 30
    for sign in (-1, 1):
        for wire in range(count):
            path = []
            for step in range(73):
                t = step*.5
                angle = tau*(wire + sign*t*.5)/count
                bend = max(t-26, 0)*.119
                radius = 2.79 - 1.94*(1-cos(bend))
                z = 83.72 + min(t, 26)*.30 + 1.94*sin(bend)
                lift = sign*.065*cos(t*tau/2)
                r = radius+lift*cos(bend)
                path.append((-30+r*cos(angle), r*sin(angle), z+lift*sin(bend), .052))
            m.tube(steel, path, 6)
    # Il bordo risvolta all'interno e racchiude le ultime due file di intrecci.
    m.tube(dark, [(-30, 0, z, r) for z, r in (
        (92.94, 2.12), (93.00, 2.21), (93.13, 2.20), (93.35, 1.98),
        (93.52, 1.64), (93.63, 1.12), (93.68, .56))], 48)
    m.rod(gold, (-30, 0, 93.62), (-30, 0, 93.76), .63, 36)
    # Archetto di protezione in due parti.
    for sign in (-1, 1):
        path = [(-30+sign*2.85, 0, 83.5, .19), (-30+sign*2.85, 0, 91.52, .19)]
        for i in range(1, 9):
            a = i*tau/32
            path.append((-30+sign*(.67+2.18*cos(a)), 0, 91.52+2.18*sin(a), .19))
        m.tube(dark, path, 12)
        m.box(dark, (-30+sign*2.90, 0, 87.6), (.27, .56, 7.68), .12, .09, 4)
        m.box(gold, (-30+sign*3.029, 0, 87.6), (.10, .28, 6.92), .045, .032, 4)
    # La fascetta blocca i fili alla base della cupola.
    m.collar(dark, (-30, 0, 91.37), (0, 0, 1), 2.98, 2.77, .35, 48)
    m.collar(steel, (-30, 0, 91.41), (0, 0, 1), 3, 2.96, .21, 48)
    m.collar(dark, (-30, 0, 83.64), (0, 0, 1), 2.98, 2.48, .57, 48)
    m.collar(gold, (-30, 0, 83.66), (0, 0, 1), 3.01, 2.95, .18, 48)


def capsule(m, dark, gold, steel):
    # La sospensione incrocia gli elastici intorno al fusto. La presa inferiore
    # è più stretta e termina nel serracavo nero.
    m.collar(dark, (-30, 0, 79), (0, 0, 1), 5.5, 5.02, 1.2, 64)
    m.collar(gold, (-30, 0, 79), (0, 0, 1), 5.54, 5.48, .34, 64)
    # Quattro staffe arcuate proteggono gli elastici. I capi rientrano
    # nei profili portanti, senza irrigidire la sospensione della capsula.
    for i in range(4):
        a = (i+.5)*tau/4
        rings = []
        for dz, radius, span in ((-2.22,4.81,.051), (-2.13,5.08,.087), (-1.69,5.3,.114),
                                 (-.49,5.34,.14), (.49,5.34,.14), (1.69,5.3,.114),
                                 (2.13,5.08,.087), (2.22,4.81,.051)):
            rings.append([(-30+(radius+dr)*cos(a+k*span), (radius+dr)*sin(a+k*span), 79+dz)
                          for k,dr in ((-1,.08),(-.81,.18),(0,.22),(.81,.18),(1,.08),
                                       (1,-.12),(.83,-.27),(-.83,-.27),(-1,-.12))])
        m.loft(dark, rings)
    # Due corde chiuse. Su ogni rocchetto il cordino avvolge la gola
    # prima di tornare in trazione verso il perno successivo.
    for i in range(8):
        a = (i+.5)*tau/8
        x, y = -30+5.23*cos(a), 5.23*sin(a)
        m.rod(steel, (x, y, 77.95), (x, y, 80.05), .183, 12)
        for sign in (-1, 1):
            h = 79+sign*.82
            m.rod(gold, (x,y,h+sign*.16), (x,y,h+sign*.29), .334, 16)
            m.rod(dark, (x,y,h+sign*.27), (x,y,h+sign*.32), .159, 6)
            path = []
            for k in (-1, 1):
                b = a+k*tau/16
                # Due capi distinti sotto la testa del nottolino.
                u, v = 2.64*cos(b)+k*.16*sin(b), 2.64*sin(b)-k*.16*cos(b)
                if k > 0:
                    for j in range(-4, 5):
                        angle = a+j*tau/16
                        path.append((x+.274*cos(angle), y+.274*sin(angle), h, .113))
                path.append((-30+u, v, 79+sign*3.1, .113))
            m.tube("MI_Tela", path, 8)
    # Nottolini che serrano la coppia di tiranti sulle ghiere del fusto.
    for i in range(8):
        a = i*tau/8
        for z in (75.91, 82.13):
            m.rod(dark, (-30+2.36*cos(a), 2.36*sin(a), z),
                  (-30+2.84*cos(a), 2.84*sin(a), z), .32, 10)
            m.rod(gold, (-30+2.79*cos(a), 2.79*sin(a), z),
                  (-30+2.91*cos(a), 2.91*sin(a), z), .19, 6)
    # Connettore XLR con manicotto conico, presa zigrinata e linguetta di blocco.
    m.tube("MI_Tela", [(-30, 0, z, r) for z, r in (
        (69.55,.42), (69.63,.48), (70.42,.65), (70.89,.76), (71.12,.76))], 32)
    for k in range(4):
        h = 69.73+.23*k
        m.rod("MI_Tela", (-30,0,h), (-30,0,h+.106), .55+.051*k, 24)
    m.tube(steel, [(-30,0,h,r) for h,r in (
        (70.72,.72), (70.93,.89), (71.21,.96), (72.33,.96), (72.57,1.05), (73.14,1.05))], 36)
    for i in range(24):
        a = i*tau/24
        x, y = -30+.949*cos(a), .949*sin(a)
        m.rod(dark, (x,y,71.19), (x,y,72.19), .063, 6)
    m.box(dark, (-30,-1.,72.24), (.69,.23,1.24), .095,.052,3)
    m.box(steel, (-30,-1.15,71.95), (.55,.14,.56), .065,.032,3)
    m.rod(dark, (-30,0,72.68), (-30,0,73.08), 1.31, 40)
    m.tube("MI_Petrolio", [(-30, 0, z, r) for z, r in (
        (72.94,1.86), (73,2.06), (73.22,2.31), (73.5,2.4),
        (81.8,2.4), (83,2.62), (83.9,2.62))], 48)
    for z, r in ((72.3,1.14), (75.74,2.58), (82,2.63)):
        m.tube(gold, [(-30,0,z+dz,r-dr) for dz,dr in (
            (0,.08), (.067,0), (.293,0), (.36,.08))], 48)
    m.rod(gold, (-30, -2.31, 78.8), (-30, -2.54, 78.8), .86, 32)
    m.rod(dark, (-30, -2.51, 78.8), (-30, -2.59, 78.8), .71, 32)
    for sign in (-1, 1):
        m.rod(gold, (-30, -2.6, 78.47), (-30+sign*.36, -2.6, 79.1), .08, 8)
    # Selettore dell'attenuatore sul fusto, sotto gli elastici.
    m.box(steel, (-30, -2.33, 74.4), (2.24, 1.17, .41), .42, .15, 4, (90, 0, 0))
    m.box(dark, (-30, -2.55, 74.4), (1.84, .78, .23), .32, .08, 4, (90, 0, 0))
    m.box(gold, (-30.42, -2.74, 74.4), (.68, .55, .28), .15, .076, 4, (90, 0, 0))
    for sign in (-1, 1):
        m.rod(steel, (-30+sign*1.53, -1.65, 74.4), (-30+sign*1.53, -2.02, 74.4), .18, 10)
    # Filtro passa-alto sul retro, con targa curva a filo del fusto.
    # Le due serigrafie mostrano il percorso piatto e il taglio dei bassi.
    def back(u, z, r):
        return -30+r*sin(u/2.4), r*cos(u/2.4), z

    m.loft(steel, [[back((i-12)*.19, z, r) for z, r in (
        (73.59, 2.35), (73.59, 2.45), (75.33, 2.45), (75.33, 2.35))]
        for i in range(25)], smooth=False)
    m.box(dark, (-30, 2.45, 74.46), (1.72, .87, .28), .37, .1, 4, (90, 0, 0))
    m.box(gold, (-29.66, 2.65, 74.46), (.74, .66, .32), .19, .09, 4, (90, 0, 0))
    for x in (-29.79, -29.53):
        m.rod(dark, (x, 2.81, 74.29), (x, 2.81, 74.63), .037, 6)
    for points in (((1.13,74.51),(1.54,74.51),(1.95,74.51)),
                   ((-1.11,74.17),(-1.5,74.63),(-1.92,74.63))):
        m.tube(dark, [(*back(u,z,2.47), .068) for u, z in points], 8)
    grille(m, dark, gold, steel)




def cable(m, points, radius):
    # Interpolazione Catmull-Rom fra i punti di ancoraggio del cavo.
    knots = [points[0], *points, points[-1]]
    path = []
    for i in range(len(points)-1):
        for step in range(6):
            t = step/6
            coords = [.5*(2*b + (c-a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b-a-3*c+d)*t**3)
                      for a, b, c, d in zip(*knots[i:i+4])]
            path.append((*coords, radius))
    path.append((*points[-1], radius))
    m.tube("MI_Tela", path, 12)


def build(name):
    m = Model()
    dark, gold, steel = "MI_Metallo", "MI_Ottone", "MI_Alluminio"
    pivot(m, WRIST)
    m.rod(dark, (-25, 0, 72), (-25, 0, 79), 1, 24)
    capsule(m, dark, gold, steel)
    pop_filter(m, dark, gold, steel)
    for v in m.vertices:
        v.x += .9
        v.y += 2.5
    # Testata in quattro volumi. Lascia libero lo spazio fra il connettore
    # e il fulcro di regolazione e mantiene la presa sulla capsula.
    m.collision((-29.1,2.5,88.8), (6.1,6.1,10.6))
    m.collision((-29.1,2.5,79.8), (11.4,11.4,7.6))
    m.collision((-29.1,2.5,73.1), (4.9,4.9,5.8))
    m.collision((-29.1,-7.5,86), (13.7,1.3,13.7))
    return m.finish(name, 125000)


if __name__ == "__main__":
    export_static(__file__, build)
