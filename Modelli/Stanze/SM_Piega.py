"""Una falda della tenda a pacchetto. Il perno è il centro del bordo inferiore."""

import sys
from math import hypot, pi, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    # Passo 29,5 cm in VoxStudioWindow. Il piccolo sormonto resta nascosto
    # dietro la piega superiore anche quando le due falde hanno altezze diverse.
    m = Model()
    profile = [(30.65, .21), (29.5, .47), (28, .85), (25, 1.15), (22, 1.47),
               (19, 1.81), (16, 2.26), (13, 2.96), (10, 4.12), (7.5, 5.85),
               (7.12, 6.15), (6.97, 6.15), (6.82, 6.07), (6.67, 6.34), (6.52, 6.48),
               (5.4, 7.07), (3.8, 7.55), (2.65, 7.53), (2.18, 7.38),
               (2.02, 7.12), (1.83, 7.09), (1.65, 7.19), (1.14, 6.96),
               (.57, 6.29), (.21, 5.52), (.0, 4.26), (.19, 2.88),
               (.67, 1.48), (1.32, .62), (2.3, .11), (4.8, .01), (9., .18),
               (16., .44), (22., .29), (28., -.11), (30.65, -.37)]

    def cloth(x, height, depth):
        t = (x + 131.5) / 263.
        # Le fettucce riprendono il telo in cinque campate. Pieghe più morbide
        # e minute tra i punti di tensione, cimosa rigirata sui due bordi.
        span = sin(5*pi*t + .15*sin(3*tau*t))**2
        free = 1 - height/30.65
        z = height - free * (.59*span + .51*sin(pi*t)**2 + .12*sin(7*tau*t))
        ripple = (.94*sin(4*tau*t + .07*height) + .36*sin(11*tau*t + .27*height)
                  + .24*sin(19*tau*t - .14*height))
        y = depth + (.46 + .08*depth)*ripple + .42*span
        edge = abs(x)
        if edge > 129.5:
            y += .18 * (edge-129.5)
        return x, -y, z

    # Un solo tessuto, con un filetto ocra dentro il nastro di bordatura. Le
    # strisce condividono i vertici così non si staccano durante la raccolta.
    # Fettuccia a due righe di larghezza diversa, come la cimosa del plaid.
    edge = [119.35, 120.68, 121.26, 124.62, 126.06, 127.6, 128.55, 129.52, 130.36, 131.12, 131.5]
    columns = [-x for x in reversed(edge)] + [i*1.5 for i in range(-79,80)] + edge
    m.loft("MI_Petrolio", [[cloth(x, h, d) for h, d in profile] for x in columns])
    for i, x in enumerate(columns[:-1]):
        border = abs((x + columns[i+1])*.5)
        if border < edge[0]:
            continue
        stripe = edge[1] < border < edge[2] or edge[3] < border < edge[4]
        for j in range(len(profile)):
            m.surface[i*len(profile)+j] = ("MI_Ocra" if stripe else "MI_Parete", True)
    m.surface[-1] = m.surface[-2] = ("MI_Parete", False)
    obj = m.finish(name, 14000)
    # Drittofilo lungo la pezza, anche dove il tessuto gira sotto il bordino.
    # Qui la proiezione automatica su tre piani spezzerebbe la trama.
    data = obj.data
    uv = data.uv_layers.active
    # Sviluppo della pezza in piano, compresa la gola della cucitura.
    # La trama mantiene il passo anche sul risvolto inferiore.
    lengths = [profile[0][0]]
    for (h, d), (next_h, next_d) in zip(profile, profile[1:]):
        lengths.append(lengths[-1]-hypot(next_h-h, next_d-d))
    closing = lengths[-1] - hypot(profile[-1][0]-profile[0][0], profile[-1][1]-profile[0][1])
    for face in data.polygons[:-2]:
        for i in face.loop_indices:
            vertex = data.loops[i].vertex_index
            x = data.vertices[vertex].co.x
            index = vertex % len(profile)
            # La chiusura, nascosta dal sormonto, assorbe la discontinuità UV.
            end = (face.index % len(profile)) == len(profile)-1
            along = closing if index == 0 and end else lengths[index]
            uv.data[i].uv = (x/.24, along/24)
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
