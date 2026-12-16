"""Monitor da regia con poggiapolsi e tappetino. Area video da 60 × 33,75 cm."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def desk_mat(m, dark, steel):
    # Poggiapolsi da banco in noce, con piede in gomma e inserto di panno.
    m.box("MI_Tela", (-4, -30.08, .11), (36.14, 6.32, .22), 1.22, steps=4)
    m.box("MI_Legno", (-4, -30.08, .75), (36.53, 6.81, 1.24), 1.45, .49, 5)
    m.box("MI_Petrolio", (-4, -30.08, 1.37), (35.21, 5.66, .89), 1.13, .4, 5)
    for sign in (-1, 1):
        y = -30.08+sign*2.18
        for i in range(-20, 21):
            m.rod("MI_Camoscio", (-4.2+i*.78, y, 1.818), (-3.81+i*.78, y, 1.818), .044, 5)
        # La cucitura svolta e chiude i lati corti del cuscinetto.
        for side in (-1,1):
            for step in range(3):
                points = []
                for t in (step+.06,step+.68):
                    a = t*tau/12
                    points.append((-4+side*(15.88+1.04*cos(a)),
                                   -30.08+sign*(1.14+1.04*sin(a)),1.818))
                m.rod("MI_Camoscio",*points,.044,5)
        for step in (-1,0,1):
            x = -4+sign*16.92
            m.rod("MI_Camoscio",(x,-30.28+.76*step,1.818),(x,-29.88+.76*step,1.818),.044,5)
    m.box(dark, (24.7, -16.3, .11), (16.3, 18.7, .22), 2.45, steps=4)
    m.box(steel, (24.7, -16.3, .23), (16.1, 18.5, .07), 2.35, steps=4)
    m.box("MI_Petrolio", (24.7, -16.3, .27), (15.89, 18.29, .07), 2.24, steps=6)
    for sign in (-1, 1):
        x = 24.7+sign*7.53
        y = -16.3+sign*8.74
        for i in range(-8, 9):
            m.rod("MI_Camoscio", (x, -16.5+i*.78, .315), (x, -16.11+i*.78, .315), .038, 5)
        for i in range(-7, 8):
            m.rod("MI_Camoscio", (24.5+i*.78, y, .315), (24.89+i*.78, y, .315), .038, 5)
    # Il marchio è cucito nell'angolo del tappetino e resta visibile sotto al mouse.
    for i, size in enumerate((.33, .71, 1.65, .92, 1.28, .58, .34)):
        x = 29.07+(i-3)*.43
        m.rod("MI_Avorio", (x, -10.03-size/2, .309), (x, -10.03+size/2, .309), .081, 7)
    m.collision((-4, -30.08, .9), (36.53, 6.81, 1.8))
    m.collision((24.7, -16.3, .1525), (16.3, 18.7, .305))


def controls(m, brass, dark, steel):
    # Selettori torniti sul bordo inferiore. Le tacche della ghiera
    # rimangono in rilievo quando si guarda il terminale dal basso.
    for x, angle in ((13, -.63), (16, .45), (19, 1.08)):
        m.rod(steel, (x, -2.89, 12), (x, -3.32, 12), .66, 32)
        m.collar(dark, (x, -3.05, 12), (0, 1, 0), .78, .62, .29, 32)
        for i in range(18):
            u, h = x+.668*sin(i*tau/18), 12+.668*cos(i*tau/18)
            m.rod(steel, (u, -3.18, h), (u, -3.295, h), .044, 6)
        m.rod("MI_Tela", (x, -3.328, 12),
              (x+.56*sin(angle), -3.328, 12+.56*cos(angle)), .072, 8)
        for i in range(-3, 4):
            u, h = sin(.51*i), cos(.51*i)
            m.rod(brass, (x+.87*u, -2.96, 12+.87*h), (x+1.09*u, -2.96, 12+1.09*h), .041, 6)
    # Asole del dissipatore sul fianco e una piccola presa di servizio.
    for side in (-1, 1):
        x = side*31.49
        for j in range(16):
            m.box("MI_Tela", (x, -.93, 24.2+j*1.19),
                  (2.31, .49, .119), .236, steps=4, rotation=(90, 0, 90))
        for j in range(2):
            h = 16.4+3.18*j
            m.box(steel, (x, -1.03, h), (1.11, 2.47, .18), .28, steps=4, rotation=(90, 0, 90))
            m.box("MI_Tela", (x+side*.073, -1.03, h), (.87, 2.19, .16),
                  .21, steps=4, rotation=(90, 0, 90))
            m.box(brass, (x+side*.149, -1.03, h), (.21, 1.71, .054), rotation=(90, 0, 90))


def build(name):
    m = Model()
    dark, steel, brass = "MI_Metallo", "MI_Alluminio", "MI_Ottone"
    front = (90, 0, 0)
    m.box(dark, (0, 0, .76), (32, 21, 1.52), 4, .45, 3)
    m.box(dark, (0, 4.75, 14), (9, 3.3, 26), 1.6, .44, 2)
    m.box(dark, (0, -1, 30), (63, 39, 3.9), 2.6, .8, 9, front)
    m.box(brass, (0, -.16, 30), (63.09, 39.09, .21), 2.63, .075, 9, front)
    m.box(dark, (0, -2.97, 31), (60.86, 34.58, .34), .86, .14, 3, front)
    m.box("MI_Schermo", (0, -3.1, 31), (60, 33.75, .25), .53, rotation=front)
    m.rod(brass, (26, -2.9, 12.35), (26, -3.35, 12.35), 1.04, 20)
    m.rod(dark, (26, -3.32, 12.35), (26, -3.47, 12.35), .77, 20)
    m.box(steel, (26, -3.48, 12.63), (.14, .64, .06), rotation=front)
    m.tube(steel, [(26+.53*sin(t),-3.49,12.35+.53*cos(t),.056)
                   for t in (.68+(tau-1.36)*i/22 for i in range(23))], 6)
    # Piedistallo, snodo inclinabile e feritoie di raffreddamento.
    m.box(steel, (0, 0, 1.48), (30.4, 19.4, .44), 3.55, .18, 6)
    m.box(dark, (0, 0, 1.7), (29.99, 18.99, .32), 3.45, .12, 6)
    # Attacco girevole, prese sul piede e gommini laterali.
    m.rod(brass, (0, 4.75, 1.78), (0, 4.75, 2.09), 4.69, 48)
    for x in (-11.6, -8.7):
        m.box(steel, (x, -10.47, .77), (1.97, .83, .17), .26, steps=3, rotation=front)
        m.box("MI_Tela", (x, -10.58, .77), (1.64, .54, .12), .17, steps=3, rotation=front)
        m.box(dark, (x, -10.64, .856), (1.43, .22, .051), .079, rotation=front)
        for dx in (-.48, -.16, .16, .48):
            m.box(brass, (x+dx, -10.67, .821), (.132, .19, .035), rotation=front)
    # Rotella di ascolto sul piedistallo, con ghiera smerlata e riferimento
    # fisso sul percorso della scala. Rimane sotto al bordo dello schermo.
    m.collar(steel,(0,-4.18,1.92),(0,0,1),3.18,2.77,.32,48)
    m.rod(dark,(0,-4.18,1.81),(0,-4.18,2.79),2.68,48)
    m.collar(brass,(0,-4.18,2.75),(0,0,1),2.51,2.26,.17,48)
    m.rod(steel,(.82,-3.69,2.807),(1.78,-3.12,2.807),.117,8)
    for i in range(32):
        x,y = 2.67*sin(tau*i/32), -4.18+2.67*cos(tau*i/32)
        m.rod(dark,(x,y,1.94),(x,y,2.69),.096,6)
    for j in range(-8,9):
        a = j*.29
        r = 4.12 if j%4 == 0 else 3.73
        m.rod(brass,(3.36*sin(a),-4.18+3.36*cos(a),1.879),
              (r*sin(a),-4.18+r*cos(a),1.879),.067,6)
    for x in (-11.8, 11.8):
        m.box("MI_Tela", (x, -.9, 1.876), (3.29, 11.5, .15), .63, steps=4)
        for i in range(12):
            m.box(dark, (x, -5.83+i*.88, 1.944), (2.78, .23, .097), .11, steps=2)
    m.box(dark, (0, 4.75, 2.2), (11, 5, 1.3), 2, .4)
    m.box(dark, (0, 2.47, 29), (43, 26, 4.2), 3, 1.2, 1, front)
    m.rod(dark, (-5.35, 5, 26), (5.35, 5, 26), 2.36, 16)
    for side in (-1, 1):
        m.rod(steel, (5.3*side, 5, 26), (5.62*side, 5, 26), 1.63, 16)
        m.box(steel, (side*14, 4.59, 35.5), (10.6, 4, .28), .89, rotation=front)
        for i in range(4):
            m.box(dark, (side*14, 4.72, 34.24+.84*i), (9.74, .56, .17), rotation=front)
    for i in range(36):
        m.box("MI_Tela", (-27+.45*i, -2.96, 12.32), (.24, 1.58, .08), .11, steps=3, rotation=front)
    # Sottile firma ad onda sonora e spia di alimentazione.
    for i, h in enumerate((.39, .84, 1.29, .72, .42, 1.62, .91, .54, .29)):
        m.box(brass, ((i-4)*.43, -2.98, 12.33), (.26, h, .09), .12, steps=3, rotation=front)
    m.rod("MI_Opale", (23.34, -2.88, 12.35), (23.34, -3.08, 12.35), .16, 24)
    # Taglio ramato sotto il vetro e rotelle di regolazione nel bordo inferiore.
    m.box(brass, (0, -2.98, 13.42), (57.6, .09, .12), rotation=front)
    controls(m, brass, dark, steel)
    # Due cavi scendono dalle prese dietro il vetro e spariscono nel passacavi sinistro.
    for i in range(2):
        x = -12.4-3*i
        m.box(dark, (x, 5.61, 20.34), (2.1, 2.84, 3.1), .46, .21, 4)
        # Passacavo conico flessibile orientato come il cavo in uscita.
        def boot(t):
            return (x, 5.26+i*.74+.84*t, 19.52-5.52*t)
        m.tube("MI_Tela", [(*boot(t),r) for t,r in
                           ((.09,.61),(.18,.61),(.39,.412),(.46,.363))], 16)
        for j in range(4):
            t = .16+.063*j
            m.rod(dark, boot(t), boot(t+.022), .681-.061*j, 16)
        m.tube("MI_Tela", [(u, v+i*.74, z, .29) for u, v, z in
                          ((x, 5.26, 19.52), (x, 6.1, 14), (x-.7, 7.3, 7.3),
                           (x-2, 10.1, 3.28), (x-4, 12.51, 1.1), (-23, 14, .36),
                           (-31, 15, .37), (-37, 16, .69), (-40.5, 17.1, 1.54),
                           (-42, 17.4, 1.24), (-42.6, 17.47, .16))], 12)
    desk_mat(m, dark, steel)
    # Il tratto fra la base e il vetro è libero per gli oggetti sul banco.
    m.collision((0, 0, .92), (32, 21, 1.84))
    m.collision((0, 4.75, 12.57), (9, 3.3, 21.46))
    m.collision((0, -1.14, 30), (63, 4.12, 39))
    m.collision((0, 2.78, 29), (43, 3.58, 26))
    return m.finish(name, 28000)


if __name__ == "__main__":
    export_static(__file__, build)
