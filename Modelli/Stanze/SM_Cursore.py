"""Cursore della coppia stereo. L'origine è sulla guida del banco."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    x, py = 0., 0.
    cap, RUBBER = "MI_Ottone", "MI_Tela"
    # Il dito appoggia sulla concavità, il riferimento attraversa tutta la slitta.
    m.box(RUBBER, (x, py, .72), (2.31, 3.13, .91), .28, .17, 3)
    m.box(cap, (x, py, 1.14), (2.19, 3.04, .69), .21, .16, 3)
    m.box(RUBBER, (x, py, 1.49), (2.18, .32, .056))
    for sign in (-1, 1):
        # L'indice continua sulla costa ed è leggibile di sbieco dalla sedia.
        m.loft(RUBBER, [[(sign*u, sign*.31, 1.468), (sign*u, -sign*.31, 1.468),
                         (sign*u, 0, 1.12)] for u in (.94, 1.114)], False)
        m.box(cap, (x, py+sign*.94, 1.48), (2.14, 1.13, .33), .22, .13, 3, (sign*15, 0, 0))
        for i in range(3):
            # Inserto antiscivolo nero a filo della presa dorata.
            m.box(RUBBER if i == 1 else cap, (x, py+sign*(.56+i*.32), 1.54+i*.086),
                  (1.81, .19 if i == 1 else .093, .082),
                  rotation=(sign*15, 0, 0))
    return m.finish(name, 3000)


if __name__ == "__main__":
    export_static(__file__, build)
