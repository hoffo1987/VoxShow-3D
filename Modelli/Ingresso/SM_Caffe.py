"""Tazza col piattino e freccia verso il ristoro. Origine al centro del segno, a muro."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from insegna import Model, arrow, curve, export_static, mounts, plate


def build(name):
    m = Model()
    # L'ansa fa parte del profilo della tazza. La superficie resta continua
    # anche dove la curva interna del manico si raccorda alla pancia.
    cup = [
        (-16, 46), (73, 46),
        *curve((73, 46), (74.7, 46), (75, 45.4), (75, 44), 4)[1:],
        (75, 44), (74.9, 37),
        *curve((78, 37), (88.5, 37), (92, 30), (92, 19)),
        *curve((92, 19), (92, 6), (81, -11), (60, -11.8)),
        *curve((60, -11.8), (57.4, -17.5), (54.4, -23.2), (50.6, -26.7), 6),
        *curve((50.6, -26.7), (49.3, -28), (48, -28), (46, -28), 4),
        *curve((5, -28), (2, -28), (1, -27.6), (-.6, -25.6), 4),
        *curve((-.6, -25.6), (-14, -8), (-18, 19), (-18, 44), 17),
        *curve((-18, 44), (-18, 45.6), (-17.5, 46), (-16, 46), 4),
    ]
    handle = [
        *curve((73.8, 28.5), (72.8, 18.7), (69.9, 7.4), (64.5, -2)),
        *curve((64.5, -2), (77.4, 1.1), (83.5, 11), (83.5, 20)),
        *curve((83.5, 20), (83.5, 27.1), (81.1, 28.5), (77, 28.5), 7),
    ]
    plate(m, cup, (handle,), bevel=.47)
    saucer = [
        (-26, -35),
        *curve((-26, -35), (-24.1, -40), (-16.4, -46), (-9.8, -46), 10)[1:],
        (-9.8, -46),
        *curve((69.8, -46), (76.4, -46), (84.1, -40), (86, -35), 10),
        (86, -35),
    ]
    plate(m, saucer, bevel=.45)
    mounts(m, ((-10, 36), (64, 36), (23, -19), (-10, -40), (71, -40)))
    arrow(m, -1)
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
