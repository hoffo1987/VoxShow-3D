"""Lampada del banco. Vetri opalini, stelo tornito e piede smaltato, quote in cm."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


DARK, BRASS, TEAL, GLASS = "MI_Metallo", "MI_Ottone", "MI_Smalto", "MI_Opale"


def build(name):
    m = Model()

    def turn(slot, profile, sides=32):
        m.tube(slot, [(0, 0, z, r) for z, r in profile], sides)

    # La battuta in ottone rimane a vista sotto lo smalto del piede.
    turn(DARK, [(0, 9.64), (.41, 9.64)])
    turn(BRASS, [(.35, 10.1), (.51, 10.45), (.94, 10.45), (1.11, 10.17)])
    turn(TEAL, [(1.07, 10.17), (1.47, 10.38), (1.94, 10.3), (2.38, 9.96),
                (2.72, 9.22), (2.98, 7.7), (3.17, 4.1), (3.21, 2.85)])
    # Pulsante a scatto sulla falda anteriore e anello di ritenuta.
    m.rod(DARK, (0, -6.94, 2.75), (0, -6.94, 3.19), 1.21, 18)
    m.collar(BRASS, (0, -6.94, 3.24), (0, 0, 1), 1.11, .83, .26, 20)
    m.tube(TEAL, [(0, -6.94, z, r) for z, r in ((3.14, .78), (3.81, .78), (3.94, .68))], 18)
    turn(BRASS, [(3.14, 3.04), (3.42, 3.14), (3.69, 3.02), (4.38, 1.92),
                 (5.26, 1.36), (6.28, 1.21), (26.86, 1.21), (28.49, 1.8), (29.77, 3.12)])
    for z in (5.91, 6.35, 26.48):
        m.rod(DARK, (0, 0, z), (0, 0, z+.15), 1.29, 24)
    turn(TEAL, [(29.26, 2.71), (29.66, 3.57), (30.4, 4.06), (31.7, 4.08)])
    # Fondo convesso, risvolto sopra la ghiera, poi il dorso continuo del fungo.
    # Il bordo non è una lamina, così il diffusore si vede anche da sotto.
    turn(GLASS, [(30.82, 4), (30.97, 8.6), (31.39, 15.8), (31.92, 18.33),
                 (32.37, 19.05), (33.18, 19.47), (34, 19.5), (35.7, 19.24),
                 (37.54, 18.52), (39.51, 17.26), (41.35, 15.63), (43, 13.54),
                 (44.44, 11.07), (45.54, 8.21), (46.29, 4.95), (46.62, 1.44)], 48)
    turn(BRASS, [(32.22, 18.92), (32.41, 19.24), (32.73, 19.43), (32.89, 19.31)], 48)
    turn(BRASS, [(46.56, 1.68), (46.73, 1.84), (46.94, 1.66), (47.16, 1.08)], 24)
    turn(TEAL, [(47.11, 1.12), (47.41, 1.2), (47.82, .91), (48, .53)], 24)
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
