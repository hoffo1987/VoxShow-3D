"""Vano acustico 262 × 122 cm. Il vetro appartiene alla stanza, l'origine è sulla soglia."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


NUT = "MI_Noce"
GOLD = "MI_Ottone"
DARK = "MI_Metallo"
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
    # Battuta arretrata per il telo. Chiude la linea di luce visibile dal
    # corridoio senza attraversare l'orlo che si posa davanti alla battuta.
    m.box(NUT, (0, -10.52, 4.65), (256.4, 3.6, 3.12), .71, .34, 6)
    m.box(DARK, (0, -11.85, 6.26), (255.5, .76, .52), .27, .16, 5)
    for side in (-1, 1):
        for z in (8, 61, 114):
            x = side*132.64
            for face in (-1, 1):
                m.rod(GOLD, (x, face*11.44, z), (x, face*11.62, z), .47, 20)
                m.rod(DARK, (x, face*11.57, z), (x, face*11.68, z), .21, 6)


def hardware(m):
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
    # Maniglia di presa a goccia, fissata al terminale. Si distingue
    # dalla ferramenta del telaio anche guardando la tenda da seduti.
    m.rod(DARK, (133.24,-15.56,66.38), (133.24,-15.56,64.57), .47, 16)
    m.collar(GOLD, (133.24,-15.56,64.69), (0,1,0), .96, .53, 1.23, 24)
    # Il cappio resta esterno al telo da 263 cm per tutta la corsa.
    m.tube(GOLD, [(x,-15.56,z,r) for x,z,r in (
        (133.24,64.75,.34), (132.38,62.12,.36), (132.16,59.42,.39),
        (132.23,57.51,.43), (132.64,56.74,.44), (133.52,56.45,.46),
        (134.41,56.56,.46), (135.14,57.04,.44), (135.42,58.17,.43),
        (135.28,59.6,.39), (134.49,62.12,.36), (133.24,64.75,.34))], 14)
    m.rod(NUT, (132.55,-15.56,56.69), (134.78,-15.56,56.69), .65, 18)
    for z in (67.5, 68.1, 68.7):
        radius = 1.17 - .136*(z-66.6)
        m.rod(DARK, (133.24, -15.56, z), (133.24, -15.56, z+.105), radius, 24)
    # Passacorda e perline di arresto sul cordino che resta a lato del telo.
    # La guida tiene la coppia di corde nel foro centrale lasciando libero il tirante.
    m.box(NUT, (133.24, -11.71, 84), (3.68, 9.8, .78), .88, .29, 5, (90, 0, 0))
    for z in (80.53, 87.47):
        m.rod(GOLD, (133.24, -12, z), (133.24, -12.38, z), .51, 18)
        m.rod(DARK, (133.24, -12.36, z), (133.24, -12.44, z), .23, 6)
    m.tube(DARK, [(133.24, y, 84, r) for y, r in (
        (-11.96, 1.08), (-12.54, 1.09), (-13.18, .62), (-14.32, .62))], 24)
    m.collar(GOLD, (133.24, -15.47, 84), (0,0,1), 1.53, 1.05, 1.35, 28)
    m.collar(DARK, (133.24, -15.47, 84), (0,0,1), 1.12, .89, 1.62, 28)
    for dx in (-.68, .68):
        for z in (117.5, 119.):
            x = 133.24 + dx*.98
            m.tube(GOLD, [(x, -15.47, z+h, r) for h, r in (
                (-.49,.18), (-.38,.36), (0,.46), (.38,.36), (.49,.18))], 12)


def build(name):
    m = Model()
    frame(m)
    hardware(m)
    return m.finish(name, 75000)


if __name__ == "__main__":
    export_static(__file__, build)
