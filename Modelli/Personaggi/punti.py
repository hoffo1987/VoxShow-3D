"""Punti e trecce comuni al ritratto di Blender e al rilievo del personaggio in Unreal."""
import math

import numpy as np


def norm(v):
    return np.linalg.norm(v, axis=-1)


def courses(grid, columns, rows, rib, cyclic):
    """Filo continuo per ogni corso. Le anse passano sopra e sotto al corso precedente."""
    step = norm(np.diff(grid, axis=0)).mean(axis=1)
    distance = np.r_[0, np.cumsum(step)]
    if cyclic:
        circumference = norm(grid-np.roll(grid, 1, axis=1)).sum(axis=1).mean()
    else:
        circumference = norm(np.diff(grid, axis=1)).sum(axis=1).mean()
    if rib == "cord":
        # Costine sottili di velluto parallele, interrotte dalle toppe.
        u, v = np.meshgrid(np.linspace(0, 1, columns, endpoint=not cyclic), np.linspace(0, 1, rows), indexing="ij")
        size = np.clip(.465*circumference/columns, .084, .18)
        # Il pelo si abbassa lungo le coste con l'usura.
        ripple = np.sin(u*columns*3.47+v*7.9)*.047+.038*np.cos(u*columns*.83-v*38)
        return u, v, size*(.091+ripple), size, distance
    shape = np.array([
        (0, -.14, -.67), (.19, -.11, -.23), (.34, .04, .58), (.375, .21, .94),
        (.28, .53, .88), (.155, .87, .62), (.158, 1.06, -.06), (.316, 1.16, -.64),
        (.5, 1.18, -.82), (.684, 1.16, -.64), (.842, 1.06, -.06), (.845, .87, .62),
        (.72, .53, .88), (.625, .21, .94), (.66, .04, .58), (.81, -.11, -.23), (1, -.14, -.67)])
    cross = rib == "cross"
    if cross:
        columns, rows = rows, columns
    pitch = min(circumference/(rows if cross else columns), distance[-1]/(columns if cross else rows))
    size = min(.394, max(.108, .349*pitch))
    k = len(shape)-1
    u, v, h = shape[np.arange(k*columns+1) % k].T
    j, i = np.meshgrid(np.arange(k*columns+1), np.arange(rows))
    rise = .034*np.sin(i*1.35+j*.081)+.028*np.cos(.21*i+j*.237)
    side = .025*np.cos(i*1.11+j*.131)+.024*np.sin(.26*i-.135*j)
    u = (u+j//k+side)/columns
    v = (v+i+.11+rise)/(rows+.25)
    h = (h+.59+rise+.132*np.sin(i*.65+j*.031))*size
    if rib == "sleeve":
        v = 1-v
        size *= 1.055
    if rib in (True, "ivory", "cross", "hem"):
        h += .52*size*np.cos(tau*(u*columns+.04)*.5)
    if cross:
        # Il filato diventa più pieno dove il bordo si allarga sulla nuca.
        # Ogni coppia di coste è separata da un solco sul rovescio.
        lapel = np.clip((.245-np.abs(u-.5))*6, 0, 1)
        h += size*(.22+.54*lapel)*np.cos(tau*columns*(u+.11/columns)/2)
        return v, 1-u, h, size*(1.05+.14*lapel), distance
    return u, v, h, size, distance


tau = math.tau


CABLES = {"body": [7.22, 25.78], "back": [7.25, 16.5, 25.75], "sleeve": [21.91]}


def cables(grid, columns, rows, rib):
    """Tre fasce di maglia si scambiano di posto sullo stesso cartamodello."""
    # Gli anelli del filo seguono la diagonale di ogni passaggio.
    sleeve = rib == "sleeve"
    u, v, h, _, distance = courses(grid, 3, int(rows*1.26), False, False)
    start, end = {"body": (.24, .966), "back": (.009, .992), "sleeve": (.153, .916)}[rib]
    f = np.clip(np.minimum(v-start, end-v)*16, 0, 1)
    f = f*f*(3-2*f)
    span = .674 if sleeve else 1.
    scale = 34 if sleeve else 33
    cross = (u-.5)*2
    for center in CABLES[rib]:
        for phase in (0, tau/3, -tau/3):
            a = v*tau*rows/13.7+phase
            # Proietta la larghezza di ogni fascia sulla normale al suo percorso.
            slope = .98*np.cos(a)
            normal = 1/np.sqrt(1+slope**2)
            x = 1.65*np.sin(a)+1.18*cross*normal
            y = v-.76*cross*slope*normal/rows
            # Solo il bordo del punto inferiore sparisce nel solco. Il punto
            # superiore si arrotonda e resta continuo per tutto l'incrocio.
            lift = .595+.592*np.sin(2*a)+.443*(1-cross**2)+.85*(h-.17)
            depth = span*lift*f-.46*(1-f)
            radius = .331*span*(.61+.39*f)
            yield (center+span*x)/scale, y, depth, radius, distance


def armhole(grid):
    """Cucitura a maglia sul bordo superiore dello scalfo."""
    # Il punto di ripresa disegna il giro della spalla sulla manica.
    distance = np.r_[0, np.cumsum(norm(np.diff(grid, axis=0)).mean(axis=1))]
    a = np.linspace(.235, 1.045, 434)
    t = (a-.235)/.81
    phase = tau*t*36
    offset = np.sin(phase)
    u = a + .009*np.cos(phase)
    v = (distance[4]+4.42+offset*.30-2.93*np.sin(t*np.pi))/distance[-1]
    ease = np.clip(np.minimum(t, 1-t)*9, 0, 1)
    return u[None, :], v[None, :], ((.72+.098*np.sin(phase*2))*ease)[None, :], .277, distance


def yarn_paths(grid, columns, rows, rib, cyclic):
    paths = [courses(grid, columns, rows, rib, cyclic)]
    if rib in CABLES:
        # Sotto gli incroci il fondo a rovescio rientra tra le due coste.
        u, v, depth, _, _ = paths[0]
        if rib != "sleeve":
            start = .25 if rib == "body" else .01
            for center in CABLES[rib]:
                edge = np.abs(u*33-center)
                valley = -.543*np.exp(-(edge/2.95)**8)+.145*np.exp(-((edge-3.51)/.354)**2)
                depth += valley*np.clip((v-start)*16, 0, 1)
        paths.extend(cables(grid, columns, rows, rib))
    if rib == "sleeve":
        paths.append(armhole(grid))
    return paths
