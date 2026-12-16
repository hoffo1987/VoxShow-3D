"""Vano acustico 262 × 122 cm. Il vetro appartiene alla stanza, l'origine è sulla soglia."""

import sys
from math import cos, pi, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


NUT = "MI_Noce"
GOLD = "MI_Ottone"
DARK = "MI_Metallo"
LINEN = "MI_Petrolio"
HALF, HEIGHT = 131., 122.


def surround(m, slot, section):
    """Un'unica modanatura chiusa con quattro tagli a 45°, senza coprire il vano."""
    m.loft(slot, [[(sx*(HALF-inset), y, HEIGHT-inset if top else inset)
                   for inset, y in section]
                  for sx, top in ((-1, False), (-1, True), (1, True), (1, False))],
           smooth=False, closed=True)


def frame(m):
    # Sezione del coprifilo e del telaio in noce, simmetrica sui due lati.
    # Il filetto e il giunto d'ombra sono separati dalla battuta del vetro.
    half = [(-.16, -9.83), (-4.96, -9.83), (-5.14, -10.14), (-5.14, -10.94),
            (-5.06, -11.22), (-4.83, -11.42), (-4.54, -11.51), (-3.82, -11.51),
            (-3.7, -11.37), (-3.26, -11.37), (-3.14, -11.51), (-.34, -11.51),
            (.04, -11.42), (.27, -11.14), (.39, -10.87), (.39, -10.54),
            (.74, -10.54), (.74, -11.04), (.93, -11.51), (1.34, -11.8),
            (2.31, -11.8), (2.96, -11.61), (3.45, -11.13), (3.68, -10.52),
            (3.68, -4.46), (3.56, -4.11), (3.56, -1.6), (3.26, -1.22)]
    surround(m, NUT, half + [(r, -y) for r, y in reversed(half)])
    for sign in (-1, 1):
        def trim(slot, profile):
            section = [(r, sign*y) for r, y in profile]
            surround(m, slot, section if sign < 0 else section[::-1])

        trim(GOLD, [(-3.76, 11.34), (-3.68, 11.56), (-3.3, 11.56), (-3.21, 11.34)])
        trim(DARK, [(.27, 10.44), (.31, 10.8), (.78, 10.8), (.81, 10.44)])
        # Fermavetro sporgente e guarnizione elastica, arretrati rispetto alla cornice.
        trim(NUT, [(3.42, 4.18), (3.76, 4.18), (4.17, 4.03), (4.91, 3.06),
                   (5.03, 2.67), (5.03, 1.3), (3.42, 1.3)])
        trim(GOLD, [(4.91, 2.35), (5.08, 2.3), (5.08, 2.04), (4.91, 2.)])
        trim(DARK, [(3.09, 1.44), (5.19, 1.44), (5.48, 1.28), (5.62, 1.05),
                    (5.62, .68), (5.43, .48), (3.09, .48)])

    # Davanzale aggettante con un sottosquadro e una gola d'ottone.
    m.box(NUT, (0, -3.12, 1.43), (273.46, 39.66, 3.72), 2.23, .79, 10)
    m.box(NUT, (0, -4.32, -.7), (269.4, 33.25, 1.37), 1.73, .55, 8)
    m.box(GOLD, (0, -22.94, 1.13), (268.4, .16, .37), .069, .05, 5)
    m.box(GOLD, (0, 16.71, 1.13), (268.4, .17, .37), .07, .05, 5)
    for side in (-1, 1):
        for z in (8, 61, 114):
            x = side*132.64
            for face in (-1, 1):
                m.rod(GOLD, (x, face*11.44, z), (x, face*11.62, z), .47, 20)
                m.rod(DARK, (x, face*11.57, z), (x, face*11.68, z), .21, 6)


def shade(m):
    # Profilo del pacchetto in sezione. Il telo unico ricade in quattro
    # pieghe ribattute, con il lembo inferiore leggermente più pesante.
    profile = [(0., -14.8), (1.1, -15.36)]
    for i, amplitude in enumerate((5.48, 6.29, 6.94, 7.41)):
        base = 1.8+i*6.86
        profile.extend((base+h, -14.96-amplitude*k) for h, k in (
            (0., .14), (1.28, .31), (2.79, .64), (4.17, .88),
            (5.23, .984), (5.85, 1.), (6.28, .96), (6.51, .87),
            (6.55, .74), (6.26, .53), (5.88, .33), (5.9, .19)))
    profile.extend(((28.14, -15.81), (29.22, -15.47), (29.34, -14.76),
                    (29.1, -14.16), (28.61, -13.94), (23., -13.77),
                    (14., -13.81), (5., -13.66), (.16, -13.73)))

    def fabric(t, depth, y):
        # Le riprese interne sostengono ogni piega. La freccia fra i cordini
        # cambia lungo il telo.
        k = depth/29.34
        fold = sin(5*pi*t + .15*sin(3*tau*t))**2
        sag = k*(.69*fold + .83*sin(pi*t)**2 + .16*sin(7*tau*t+depth*.17))
        fullness = max(0., (-14.6-y)/8.)
        ripple = (.41*sin(4*tau*t+.21*depth) + .21*sin(11*tau*t+.4*depth)
                  + .17*sin(16*tau*t-.22*depth))
        return ((t-.5)*(263.4-.54*k), y+fullness*(ripple-.35*fold),
                123.27-depth-sag)

    steps = 148
    m.loft(LINEN, [[fabric(i/steps, h, y) for h, y in profile] for i in range(steps+1)])
    # Il filetto riprende la costa esterna delle pieghe e segue la gravità.
    for j in range(4):
        h, y = profile[2+j*12+6]
        m.tube(LINEN, [(x, v-.065, z-.066, .112)
                       for x, v, z in (fabric(i/steps, h, y) for i in range(steps+1))], 7)
    # Profilo di zavorra avvolto nel bordo basso in lino.
    m.tube(LINEN, [(*fabric(i/steps, 29.03, -15.13), .51) for i in range(steps+1)], 12)

    # Cassonetto, fascia in noce e terminali lavorati.
    m.box(DARK, (0, -13.28, 124.42), (270.4, 6.44, 5.2), 1.14, .68, 7)
    m.box(NUT, (0, -16.73, 124.78), (269.48, 4.76, 1.38), .94, .46, 6, (90, 0, 0))
    m.box(GOLD, (0, -17.41, 123.22), (266.55, .27, .14), .107, .052, 4, (90, 0, 0))
    for side in (-1, 1):
        m.box(GOLD, (side*134.81, -13.54, 124.64), (1.02, 7.19, 5.52), .46, .32, 5)
        m.rod(DARK, (side*134.35, -13.74, 124.77), (side*135.61, -13.74, 124.77), 1.33, 24)
        m.rod(GOLD, (side*135.5, -13.74, 124.77), (side*135.71, -13.74, 124.77), .72, 6)

    # Doppio cordino riunito nel tirante tornito, fuori dalla vista sul corridoio.
    for dx in (-.68, .68):
        m.rod(GOLD, (133.24+dx, -15.46, 122.), (133.24+dx, -15.46, 121.26), .52, 16)
        m.tube("MI_Tela", [(133.24+dx*k, y, z, .136) for k, y, z in (
            (1, -15.46, 121.46), (.85, -15.51, 96), (.6, -15.45, 80),
            (.47, -15.54, 73), (.31, -15.56, 71.8))], 8)
    m.tube(NUT, [(133.24, -15.56, z, r) for z, r in (
        (66., .82), (66.19, 1.11), (66.6, 1.16), (69.5, .76),
        (71.31, .75), (71.89, .64), (72.26, .37))], 24)
    for z, radius in ((66.64, 1.18), (71.42, .79)):
        m.rod(GOLD, (133.24, -15.56, z), (133.24, -15.56, z+.28), radius, 24)


def build(name):
    m = Model()
    frame(m)
    shade(m)
    return m.finish(name, 75000)


if __name__ == "__main__":
    export_static(__file__, build)
