"""Seminato a filo. Un'unica pelle chiusa, con i giunti del posatore in ottone."""
import sys
from math import cos, hypot, pi, sin, tau
from pathlib import Path

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


GREEN, RUST, OCHRE, CREAM, BRASS = "MI_Petrolio", "MI_Argilla", "MI_Ocra", "MI_Avorio", "MI_Ottone"
STONE, METAL = .09, .114


def pairs(loop):
    return zip(loop, loop[1:]+loop[:1])


class Mosaic(Model):
    """I bordi fra i getti hanno gli stessi indici. Le UV sono indipendenti per faccia."""
    def __init__(self):
        super().__init__()
        self.coordinates = {}

    def point(self, x, y, z=STONE):
        self.vertices.append(Vector((x, y, z)))
        return len(self.vertices)-1

    def patch(self, slot, ids, uv=None, shift=(0, 0)):
        if uv is None:
            uv = [self.vertices[i].xy for i in ids]
        self.coordinates[len(self.faces)] = [(u*.01+shift[0], v*.01+shift[1]) for u, v in uv]
        self.face(ids, slot)

    def finish_floor(self, name):
        obj = self.finish(name, 24000)
        data = obj.data
        uv = data.uv_layers.active
        for index, coords in self.coordinates.items():
            for i, pair in zip(data.polygons[index].loop_indices, coords):
                uv.data[i].uv = pair
        return obj


def field(m, outline, cutouts):
    """Triangola solo la graniglia esterna al nastro e ai dischi."""
    # Il contorno e le sedi sono antiorari. I vincoli conservano anche i punti
    # intermedi collineari dove più getti finiscono sulla stessa testata.
    rings = [outline] + cutouts
    indices = [i for ring in rings for i in ring]
    local = {v: i for i, v in enumerate(indices)}
    edges = [(local[a], local[b]) for ring in rings for a, b in pairs(ring)]
    points = [m.vertices[i].xy for i in indices]
    _, _, triangles, sources, _, _ = delaunay_2d_cdt(points, edges, [], 0, .00015)
    if len(sources) != len(indices) or any(len(s) != 1 for s in sources):
        raise ValueError("Il disegno del seminato ha incroci o vertici coincidenti")
    lookup = [indices[s[0]] for s in sources]
    neighbors = {}
    for tri in triangles:
        a, b, c = (lookup[i] for i in tri)
        u, v = m.vertices[b]-m.vertices[a], m.vertices[c]-m.vertices[a]
        face = (a, b, c) if u.cross(v).z > 0 else (a, c, b)
        for edge in pairs(face):
            neighbors[edge] = face
    # A partire dall'interno del bordo raggiungiamo la prima sede in ogni
    # direzione. Non servono test di inclusione su punti quasi tangenti.
    barriers = {edge for ring in rings for edge in pairs(ring)}
    barriers |= {(b, a) for a, b in barriers}
    stack = [neighbors[outline[0], outline[1]]]
    done = set()
    while stack:
        face = stack.pop()
        if face in done:
            continue
        done.add(face)
        m.patch(GREEN, face)
        stack.extend(neighbors[b, a] for a, b in pairs(face) if (a, b) not in barriers)
    if len(done) != len(indices)+2*len(cutouts)-2:
        raise ValueError("Una delle sedi nel campo verde non è chiusa")


def profile(bands):
    # Le lame hanno una spalla da 0,6 mm, alla stessa quota della pietra.
    # Il colmo piano emerge di appena 0,24 mm. Nessuna faccia sotto i giunti.
    result = [(bands[0][0], STONE, None)]
    for low, high, slot in bands:
        if slot == BRASS:
            result.extend(((low+.06, METAL, slot), (high-.06, METAL, slot)))
        result.append((high, STONE, slot))
    return result


def border(m):
    # Sagoma del seminato, con raccordi concentrici attorno agli stessi quattro centri.
    rows = []
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for j in range(25):
            a = (i+j/24)*pi/2
            rows.append((277*sx, 95*sy, cos(a), sin(a)))
    bands = profile([(37, 37.58, BRASS), (37.58, 43.82, GREEN), (43.82, 45.12, BRASS),
                     (45.12, 53.12, RUST), (53.12, 54.08, BRASS)])
    rings = [[m.point(x+dx*r, y+dy*r, z) for x, y, dx, dy in rows] for r, z, _ in bands]
    for k in range(1, len(rings)):
        r0, r1 = bands[k-1][0], bands[k][0]
        slot = bands[k][2]
        u = 0.
        for (a, d), (b, c) in zip(pairs(rings[k-1]), pairs(rings[k])):
            step = ((m.vertices[d]-m.vertices[a]).length+(m.vertices[c]-m.vertices[b]).length)*.5
            if slot == GREEN:
                m.patch(slot, (a, b, c, d))
            else:
                m.patch(slot, (a, b, c, d), [(u, -r0), (u, -r1), (u+step, -r1), (u+step, -r0)],
                        (.31, .76))
            u += step
    # Il fianco esterno della sola lama perimetrale chiude sulla soletta,
    # appena 0,1 mm sotto il piano crema a quota zero.
    bottom = [m.point(m.vertices[i].x, m.vertices[i].y, -.01) for i in rings[-1]]
    for (a, b), (d, c) in zip(pairs(bottom), pairs(rings[-1])):
        m.face((a, b, c, d), BRASS)
    m.patch(GREEN, bottom[::-1])
    return rings[0]


def ribbon(m):
    # Le fasce verdi tra i colori sono parte del getto di fondo, con le
    # stesse UV piane. I nastri misurano U lungo il proprio asse curvilineo.
    bands = profile([(-32, -30, CREAM), (-30, -25, GREEN), (-25, -24, BRASS),
                     (-24, -20, GREEN), (-20, -11, OCHRE), (-11, -9.6, BRASS),
                     (-9.6, 13, RUST), (13, 14.4, BRASS), (14.4, 19, GREEN),
                     (19, 22, CREAM), (22, 27, GREEN), (27, 28, BRASS)])
    lines = []
    # Due riprese nell'ocra e una nella terra rossa, con divisori da circa 2 mm.
    joints = {40: OCHRE, 80: RUST, 120: OCHRE}
    cuts = {}
    for i in range(161):
        if i in joints:
            cuts[len(lines)] = joints[i]
        for offset in ((-.1, .1) if i in joints else (0,)):
            x = (i/160-.5)*474+offset
            y = 63*sin(x*pi/237)
            dy = 63*pi*cos(x*pi/237)/237
            norm = hypot(1, dy)
            lines.append([m.point(x-dy*r/norm, y+r/norm, STONE if i in (0, 160) else z)
                          for r, z, _ in bands])
    for k in range(1, len(bands)):
        r0, r1 = bands[k-1][0], bands[k][0]
        slot = bands[k][2]
        u, shift = 0., (.35*k, .81*k)
        for i, (line, following) in enumerate(zip(lines, lines[1:])):
            a, d = line[k-1:k+1]
            b, c = following[k-1:k+1]
            step = ((m.vertices[b]-m.vertices[a]).length+(m.vertices[c]-m.vertices[d]).length)*.5
            if slot == GREEN:
                m.patch(slot, (a, b, c, d))
            else:
                joint = cuts.get(i) == slot
                m.patch(BRASS if joint else slot, (a, b, c, d),
                        [(u, r0), (u+step, r0), (u+step, r1), (u, r1)], shift)
                if joint:
                    shift = (shift[0]+.43, shift[1]+.37)
            u += step
    return ([row[0] for row in lines] + lines[-1][1:] +
            [row[-1] for row in reversed(lines[:-1])] + lines[0][-2:0:-1])


def medallions(m):
    for sign in (-1, 1):
        # Solo il disco maggiore cambia centro. Così il bordo esterno è
        # separato sia dalla prima goccia sia dal filetto vicino al nastro.
        x, y = 235*sign, 72*sign

        def circle(r, z=STONE):
            return [m.point(x+r*cos(tau*i/64), y+r*sin(tau*i/64), z) for i in range(64)]

        inner = circle(16)
        m.patch(OCHRE, inner, shift=(sign*.38, .77))
        for r, z, slot in ((17.4, STONE, GREEN), (17.46, METAL, BRASS),
                           (18.54, METAL, BRASS), (18.6, STONE, BRASS)):
            outer = circle(r, z)
            for (a, d), (b, c) in zip(pairs(inner), pairs(outer)):
                m.patch(slot, (a, b, c, d))
            inner = outer
        yield inner
        for i, radius in enumerate((9.2, 5.1, 3.2, 1.82), 1):
            x, y = sign*(215-8*i), sign*(63+15*i)
            disk = circle(radius)
            m.patch(CREAM, disk, shift=(i*.47, sign*.89))
            yield disk


def build(name):
    m = Mosaic()
    outline = border(m)
    field(m, outline, [ribbon(m), *medallions(m)])
    # Oltre la soglia la curva di lana si biforca e si ferma prima dei
    # due imbocchi. L'origine è a X -784, il centro dell'imbotte a +366.
    for sign in (-1,1):
        sweep = []
        for i in range(81):
            t = i/80.
            x = 368+354*t
            y = sign*(132+305*t*t*(3-2*t))
            dy = sign*305*6*t*(1-t)/354
            norm = (1+dy*dy)**.5
            sweep.append((x,y,-dy/norm,1/norm))
        for slot,low,high,z in (("MI_Tela",-11,11,.105),("MI_InOnda",-4.5,4.5,.15),
                                ("MI_Ottone",-9.5,-8.4,.18),("MI_Ottone",8.4,9.5,.18)):
            m.loft(slot,[[(x+dx*d,y+dy*d,l) for d,l in ((low,-.02),(high,-.02),(high,z),(low,z))]
                         for x,y,dx,dy in sweep],False)
        for i,r in enumerate((5.5,3.8,2.1)):
            x = 735+13*i
            m.rod("MI_Ottone",(x,sign*437,-.01),(x,sign*437,.17),r,24)
    return m.finish_floor(name)


if __name__ == "__main__":
    export_static(__file__, build)
