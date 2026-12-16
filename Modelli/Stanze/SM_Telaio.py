"""Telaio acustico con tagli a 45°. Il centro a terra lascia libera l'apertura."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import BOTTOM_GAP, Model, door_dimensions, export_static


METAL = "MI_Metallo"


def build(name):
    width, height, depth, panel_width, panel_height = door_dimensions()
    # Restano 3,5 mm per lato e 2 mm in alto. Nessuna traversa a pavimento.
    w, h, d = width*100, height*100, depth*100
    jamb = (width-panel_width)*50-.35
    head = (height-panel_height-BOTTOM_GAP)*100-.2
    m = Model()

    # Il profilo estruso ricava il labbro delle due facce, il solco d'ombra
    # e la sede centrale dell'anta. La battuta non invade la luce del vano.
    # Ogni coppia è (rientro dal bordo esterno, profondità rispetto al muro).
    front = [(0, -d/2+.24), (.18, -d/2), (.86, -d/2), (.98, -d/2+.12),
             (1.13, -d/2+.12), (1.26, -d/2), (jamb-.18, -d/2), (jamb, -d/2+.18),
             (jamb, -d/2+.73), (jamb-.27, -d/2+.97),
             (jamb-.27, -2.91), (jamb-.12, -2.76), (jamb-.12, -2.51),
             (jamb-.37, -2.37)]
    profile = front + [(x, -y) for x, y in reversed(front)]
    # Una sola sezione a U. Il bisello del traverso incontra i montanti
    # all'angolo del vano, senza facce coincidenti alle giunzioni.
    m.loft(METAL, [
        [(-w/2+x, y, 0) for x, y in profile],
        [(-w/2+x, y, h-x*head/jamb) for x, y in profile],
        [(w/2-x, y, h-x*head/jamb) for x, y in profile],
        [(w/2-x, y, 0) for x, y in profile],
    ], False)

    # Tre cerniere incassate e una contropiastra sul montante opposto.
    # I piccoli rilievi restano più indietro del bordo del profilo.
    for z in (h*.12, h*.52, h*.88):
        for a, b in ((-5.3, -2.6), (-2.47, 2.47), (2.6, 5.3)):
            m.tube(METAL, [(-w/2+jamb-.55, 3.32, z+t, r) for t, r in (
                (a, .37), (a+.12, .49), (b-.12, .49), (b, .37))], 12)
    m.box(METAL, (w/2-jamb+.29, 0, 101), (17.9, 3.3, .46),
          .54, .11, 3, (0, -90, 0))
    for z in (93.76, 108.24):
        m.rod(METAL, (w/2-jamb+.1, 0, z), (w/2-jamb+.02, 0, z), .31, 10)
    # Tre volumi distinti mantengono libero il passaggio.
    for side in (-1, 1):
        # Guarnizione e filetto sulle due facce, in sede nel solco di battuta.
        for x in (-1,1):
            m.box("MI_Ottone",(x*(w/2-1.057),side*(d/2-.04),h/2),(.155,.12,h-.31))
            m.box("MI_Tela",(x*(w/2-jamb+.18),side*(d*.5-1.76),h/2),(.27,.53,h-.8),.11)
        m.box("MI_Ottone",(0,side*(d/2-.04),h-1.057*head/jamb),(w-2.37,.12,.15))
        m.collision((side*(w-jamb)/2, 0, (h-head)/2), (jamb, d, h-head))
    m.collision((0, 0, h-head/2), (w, d, head))
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
