"""Finiture e sviluppo delle superfici morbide della cuffia, quote in centimetri."""

from math import dist

BLACK = "MI_Metallo"
BRASS = "MI_Ottone"
WOOD = "MI_Legno"
FELT = "MI_Tela"
LEATHER = "MI_Suola"
STEEL = "MI_Alluminio"
CENTER = 15.15


def leather_cover(m, rings, closed):
    # Sviluppo della pelle seguendo le lunghezze della cucitura e del risvolto.
    # Sulle pieghe una proiezione assiale spezzerebbe la continuità del rilievo.
    def distances(points, repeat):
        steps = [0.]
        for a, b in zip(points, points[1:]):
            steps.append(steps[-1]+dist(a, b))
        return [s*repeat/steps[-1] for s in steps]

    section = rings[5 if closed else len(rings)//2]
    profile = [ring[0] for ring in rings]
    u = distances(section+section[:1], 3 if closed else 1)
    v = distances(profile+profile[:1] if closed else profile, 1 if closed else 3)
    start = len(m.faces)
    m.loft(LEATHER, rings, closed=closed)
    return start, u, v
