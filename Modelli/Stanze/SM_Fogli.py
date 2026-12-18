"""Copione mobile con carta, pinze in ottone, gommini e molle di torsione."""

import sys
from math import cos, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model
from fascicolo import top_sheet
from leggio import HINGE, PITCH, board_part, export_lectern, finish, local, rect


BRASS, STEEL = "MI_Tornito", "MI_Cromo"
RUBBER, DARK, BLUE = "MI_Gomma", "MI_Ghisa", "MI_SmaltoPetrolio"


def pressure_clip(m, x):
    """Il tondino lavora sui due piedini in gomma. La linguetta libera il foglio."""
    box = board_part(m)
    y0,z0 = HINGE

    def sleeve(slot, dx, radius, length, bore=.261):
        m.collar(slot,local(x+dx,y0,z0),(1,0,0),radius,bore,length,36)

    # La boccola scorre sul perno fisso. I due rasamenti si fermano prima delle spalle.
    sleeve(DARK,0,.395,4.81)
    sleeve(BRASS,0,.435,1.96,.381)
    for sign in (-1,1):
        sleeve(STEEL,sign*2.39,.458,.106,.267)
        sleeve(BRASS,sign*2.126,.475,.416,.374)
        sleeve(DARK,sign*2.196,.478,.043,.461)
        sleeve(STEEL,sign*.969,.445,.087,.385)
        sleeve(BRASS,sign*1.847,.443,.078,.385)

    # La barra anteriore e i fianchi si raccordano con una piega a raggio costante.
    def path(sign):
        arm = [(2.099,12.25,6.12),(2.099,11.38,5.906),(2.099,10.93,5.815)]
        for k in range(1,10):
            a = radians(10*k)
            arm.append((1.745+.354*cos(a),10.93-.354*sin(a),5.813-.022*sin(a)))
        return [(*local(x+sign*u,y,z),.106) for u,y,z in arm]

    m.tube(BRASS,path(-1)+path(1)[::-1],14)
    m.collar(BRASS,local(x,10.576,5.791),(1,0,0),.147,.105,1.12,28)
    for sign in (-1,1):
        # I gommini si appoggiano alla carta a quota 5,63. La bocca del fermaglio
        # si restringe un poco vicino agli orli di acciaio.
        def grip(slot, profile):
            m.tube(slot,[(*local(x+sign*u,10.576,5.791),radius) for u,radius in profile],22)
        grip(RUBBER,((.896,.112),(.918,.148),(.951,.161),(1.682,.161),(1.73,.14),(1.748,.112)))
        for dx in (.956,1.676):
            grip(STEEL,((dx-.03,.145),(dx-.022,.164),(dx+.022,.164),(dx+.03,.145)))
        for dx in (1.072,1.158,1.244,1.33,1.416,1.502,1.588):
            grip(DARK,((dx-.014,.156),(dx,.163),(dx+.014,.156)))

        # Cinque spire, con filo da 1 mm e passo da 1,27 mm. Il terminale lungo
        # si posa sulla barra, quello corto rientra sotto la boccola.
        spring = [(*local(x+sign*1.22,10.61,5.912),.052),
                  (*local(x+sign*1.135,10.82,6.021),.052)]
        for k in range(112):
            a = radians(116.-18*k)
            spring.append((*local(x+sign*(1.072+.00635*k),y0+.49*cos(a),z0+.49*sin(a)),.052))
        spring.append((*local(x+sign*1.927,12.34,5.793),.052))
        m.tube(STEEL,spring,9)

    # Leva in lamiera stampata. La sezione si incurva fino a fasciare il corpo
    # della cerniera. L'impronta sulla presa segue la pendenza del dorso.
    sections = ((10.344,5.893,.463),(10.372,5.925,.57),(10.429,5.967,.636),
                (10.538,5.991,.669),(10.77,6.021,.651),(11.152,6.085,.613),
                (11.558,6.18,.603),(11.801,6.264,.66),(12.04,6.402,.78),
                (12.252,6.494,.804),(12.457,6.49,.79))
    rings = []
    for y,z,w in sections:
        rings.append([local(x+u,y,z+t) for u,t in (
            (-w,.008),(-w+.012,.041),(-w+.041,.055),(0,.074),(w-.041,.055),
            (w-.012,.041),(w,.008),(w,-.033),(w-.02,-.067),(w-.068,-.089),
            (-w+.068,-.089),(-w+.02,-.067),(-w,-.033))])
    m.loft(BRASS,rings)
    # Inserto smaltato di presa con sottili nervature trasversali e ribattino.
    m.box(BLUE,local(x,11.117,6.151),(1.087,1.11,.115),.207,.035,6,(PITCH+11.5,0,0))
    for j in range(5):
        y = 10.798+j*.152
        z = 6.22+.204*(y-11.117)
        m.rod(BRASS,local(x-.379,y,z),local(x+.379,y,z),.027,10)
    m.tube(STEEL,[(*local(x,11.893,h),r) for h,r in
                   ((6.338,.151),(6.449,.145),(6.47,.128),(6.491,.085))],22)
    box(DARK,x,11.893,6.488,(.171,.038,.023),.012)


def build(name):
    m = Model()
    for side in (-1,1):
        top_sheet(m,side)
        pressure_clip(m,11*side)
    hulls = [rect((x,-3.2,5.60),(21,29.7,.12)) for x in (-11,11)]
    return finish(m,name,hulls,45000)


if __name__ == "__main__":
    export_lectern(__file__, build)
