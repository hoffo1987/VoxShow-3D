"""Verifiche geometriche sulla mesh triangolata in Blender via MCP."""
from math import sin, pi
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def check_support(mesh, rooted=None, *, vine=False, palm=None):
    """Isole geometriche della mesh triangolata, in cm, dal piatto alla cima."""
    from collections import defaultdict
    root = list(range(len(mesh.vertices)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    for edge in mesh.edges:
        a,b = edge.vertices
        root[find(a)] = find(b)

    pieces = defaultdict(list)
    for tri in mesh.loop_triangles:
        a,b,c = tri.vertices
        pieces[find(a)].append((a,b,c))

    trees, low, high, vertices = [], [], [], []
    for faces in pieces.values():
        idx = dict.fromkeys(i for face in faces for i in face)
        lookup = {i:j for j,i in enumerate(idx)}
        points = [mesh.vertices[i].co*100 for i in idx]
        triangles = [tuple(lookup[i] for i in face) for face in faces]
        # La diagonale di un fianco non planare può cambiare quando Blender
        # triangola per l'esportazione. Controllare le facce effettive.
        if (vine and len(trees)<27) or (palm and len(trees)<len(palm)):
            surface = BVHTree.FromPolygons(points,triangles,all_triangles=True)
            for a,b in surface.overlap(surface):
                if a<b and set(triangles[a]).isdisjoint(triangles[b]):
                    raise ValueError(f"Ripiegamento nella parte {len(trees)}, triangoli {a} e {b}")
        trees.append(BVHTree.FromPolygons(points,triangles,all_triangles=True,epsilon=1e-5))
        low.append(tuple(map(min,zip(*points))))
        high.append(tuple(map(max,zip(*points))))
        vertices.append(points)

    # La pianta deve scaricare il proprio peso sul piano del sottovaso.
    base = min(range(len(low)),key=lambda i: low[i][2])
    if abs(low[base][2]) > .0001:
        raise ValueError(f"Sottovaso a quota {low[base][2]}")
    links = [set() for _ in low]
    for i,tree in enumerate(trees):
        for j in range(i):
            if any(low[i][d]>high[j][d]+.0001 or high[i][d]<low[j][d]-.0001 for d in (2,0,1)):
                continue
            if tree.overlap(trees[j]):
                links[i].add(j)
                links[j].add(i)

    # Due superfici piane coincidenti possono sfuggire al test di intersezione.
    for i in range(len(trees)):
        if i!=base and low[i][2]<high[base][2] and i not in links[base]:
            if any(trees[base].find_nearest(p)[3] < .0001 for p in vertices[i]):
                links[base].add(i)
                links[i].add(base)
    reached = {base}
    pending = [base]
    while pending:
        i = pending.pop()
        pending.extend(links[i]-reached)
        reached.update(links[i])
    # Un granulo del tutto interrato può non tagliare il profilo della
    # terra. Per questi volumi verificare tutti i vertici contro la superficie.
    buried = 0
    for i in set(range(len(trees)))-reached:
        def inside(j):
            if any(low[i][d]<low[j][d] or high[i][d]>high[j][d] for d in range(3)):
                return False
            for p in vertices[i]:
                point,normal,_,_ = trees[j].find_nearest(p)
                if (p-point).dot(normal)>0:
                    return False
            return True

        if not any(inside(j) for j in reached):
            raise ValueError(f"Parte sospesa {i} fra {low[i]} e {high[i]}")
        buried += 1
    stats = dict(volumi=len(trees),collegati=len(reached),interni=buried)
    if rooted or vine or palm:
        if rooted and base!=len(rooted):
            raise ValueError(f"Attese {len(rooted)} lamine intere, trovati {base} pezzi")
        # Il suolo è il disco sopra la conca che attraversa il centro del vaso.
        soil = next(j for j in range(base+1,len(trees)) if low[j][2]>29 and
                    low[j][0]<-16 and high[j][0]>16 and high[j][2]<35)
        pot = base+1
        if pot not in links[base] or pot not in links[soil]:
            raise ValueError("Sottovaso, vaso e terreno non sono in contatto")
        loose = [j for j in range(soil+1,len(trees)) if soil not in links[j]]
        deco = [j for j in range(pot+1,soil) if pot not in links[j]]
        if loose or deco:
            raise ValueError(f"Granuli sospesi {loose}, decori separati {deco}")
        stats.update(granuli=len(trees)-soil-1,rilievi=soil-pot-1)
        if palm:
            if base!=len(palm):
                raise ValueError(f"Palma in {base} parti, attese {len(palm)}")
            for j,parent in enumerate(palm):
                contact=links[j].intersection(range(j))
                if parent is None:
                    if soil not in links[j] or pot in links[j] or contact:
                        raise ValueError(f"Colletto da riposizionare {j}")
                elif parent not in contact:
                    raise ValueError(f"Innesto separato {j} da {parent}")
                elif contact!={parent}:
                    raise ValueError(f"Contatto inatteso {j} con {contact}")
            return stats
        if vine:
            # Tre tralci, ciascuno seguito dalle sue due radici, poi 18 foglie.
            if base!=27:
                raise ValueError(f"Trovati {base} pezzi per la Monstera")
            for j in range(9):
                if soil not in links[j] or pot in links[j]:
                    raise ValueError(f"Controllare l'innesto nel terriccio {j}")
                if j%3 and (j-j%3) not in links[j]:
                    raise ValueError(f"Radice aerea separata {j}")
            for j in range(9,base):
                support = links[j].intersection(range(base))
                if len(support)!=1 or not support.issubset({0,3,6}):
                    raise ValueError(f"Contatto inatteso nella foglia {j-8} con {support}")
            return stats
        for i,crown in enumerate(rooted):
            if soil not in links[i] or pot in links[i]:
                raise ValueError(f"Lamina {i+1} da riposizionare")
            # Riproduce il peso e la torsione di FVoxFoliage::FSample::Position.
            # Il contatto deve persistere sui sei versi di flessione massima.
            m = crown.model
            fixed = [face for face in m.faces if all(crown.flex[v][1]==0 for v in face)]
            if not trees[soil].overlap(BVHTree.FromPolygons(m.vertices,fixed)):
                raise ValueError(f"Colletto mobile sotto la terra {i+1}")
            for axis in range(3):
                for amplitude in (-23.,23.):
                    offset = Vector()
                    offset[axis] = amplitude
                    points = []
                    for p,(_,weight,t,side) in zip(m.vertices,crown.flex):
                        motion = offset*float(weight)
                        motion.z += side*sin(pi*t)*(.15*motion.x-.13*motion.y)
                        points.append(p+motion)
                    if not trees[soil].overlap(BVHTree.FromPolygons(points,m.faces)):
                        raise ValueError(f"Foglia sollevata {i+1} asse {axis} con {amplitude} cm")
        stats.update(flessioni=6*base)
    return stats
