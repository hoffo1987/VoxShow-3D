"""Tazza vuota. Bordo smaltato, scanalature sul ventre e marchio sotto il piede."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


IVORY = "MI_Avorio"
TEAL = "MI_Petrolio"
HONEY = "MI_Ocra"
# Il centro della scatola d'ingombro comprende il manico.
AXIS = -1.5


def spin(model, profile, n):
    model.loft(IVORY, [[(AXIS+r*cos(a),r*sin(a),z) for a in (i*tau/n for i in range(n))]
                       for z,r in profile])


def build(name):
    m = Model()
    # Il profilo risale lungo la parete esterna e rientra fino al fondo interno.
    spin(m, [(.27,2.38), (.22,2.54), (.04,2.62), (0,2.75), (0,2.92),
             (.11,3.04), (.42,3.08), (.6,3.24), (1.14,3.78), (1.8,4.14),
             (3.4,4.57), (5.16,4.81), (6.28,4.87), (8.18,4.96), (8.36,5),
             (8.46,4.94), (8.50,4.82), (8.46,4.70), (8.35,4.65), (8.1,4.64),
             (6.28,4.53), (5.18,4.45), (3.4,4.2), (1.95,3.76),
             (1.24,3.29), (.98,2.78), (.86,2.13)], 80)
    for slot,z,r,h in ((TEAL,7.99,4.99,.29), (TEAL,7.59,4.96,.102), (HONEY,5.62,4.88,.18),
                       (TEAL,.35,3.11,.16), (TEAL,.26,1.56,.061)):
        m.collar(slot, (AXIS,0,z), (0,0,1), r,r-.17,h,80)
    # Coste smaltate a ritmo di quattro, interrotte alla radice del manico.
    for i in range(2,31):
        a = i*tau/32
        glaze = TEAL if i % 4 == 0 else IVORY
        m.tube(glaze, [(AXIS+r*cos(a),r*sin(a),h,w) for r,h,w in (
            (3.51,1.04,.105), (3.97,1.88,.24), (4.39,3.52,.27),
            (4.55,4.33,.24), (4.71,5.02,.16), (4.75,5.22,.05))], 8)
    for s in (-1,1):
        m.tube(TEAL, [(AXIS+4.885*cos(a), 4.885*sin(a), 6.56+s*.40*cos(12*a), .098)
                      for a in (tau*i/192 for i in range(8,185))], 8)
    for i in range(1,12):
        a = tau*i/12
        m.rod(HONEY, (AXIS+4.8*cos(a),4.8*sin(a),6.56), (AXIS+4.94*cos(a),4.94*sin(a),6.56), .154, 12)
    # L'ansa immersa nello stesso smalto del labbro termina con due filetti ocra.
    handle = len(m.surface)
    m.tube(TEAL, [(AXIS+x,0,z,r) for x,z,r in (
        (4.77,6.58,.78), (5.19,6.64,.63), (5.86,6.93,.55), (6.56,6.99,.51),
        (7.10,6.78,.5), (7.43,6.32,.48), (7.56,5.69,.44), (7.48,5.04,.44),
        (7.16,4.37,.44), (6.72,3.86,.45), (6.09,3.36,.47), (5.32,2.91,.54),
        (4.76,2.71,.66), (4.23,2.61,.71))], 24)
    for band in (1,11):
        begin = handle+band*24
        m.surface[begin:begin+24] = [(HONEY,True)]*24
    for k in (-1,0,1):
        m.box(TEAL, (AXIS+k*.41,0,.256), (.215,1.91-.82*abs(k),.073), .096)

    # Il tramonto del piattino si riflette sul fondo della tazza.
    m.rod(HONEY, (AXIS,.74,.83), (AXIS,.74,.89), .676, 40)
    for i, width in enumerate((3.72,2.88,1.56,1.07)):
        m.box(TEAL, (AXIS+.14*sin(i*3.54),-.12-.319*i,.86), (width,.16,.056), .075)
    m.collar(TEAL, (AXIS,0,7.88), (0,0,1), 4.66, 4.591, .106, 64)

    # La massa principale resta decentrata rispetto al manico e rotola sul fianco.
    body = Model()
    spin(body, [(0,2.98), (1.32,4), (3.4,4.65), (5.15,4.91), (8.5,4.99)], 24)
    body.finish(f"UCX_{name}_01", 250).data.materials.clear()
    m.collision((4.8,0,4.87), (3.18,1.1,4.28))
    return m.finish(name, 18000)


if __name__ == "__main__":
    export_static(__file__, build)
