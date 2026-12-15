"""Ritratto del doppiatore 03 in Blender. I fili si generano dalle sezioni del costume."""

import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Modelli/Personaggi"))
sys.path.insert(0, str(ROOT / "Tools"))
from SK_Persona import COAT, build, wrist_frame
from movimento import dress, simulate


def norm(v):
    return np.linalg.norm(v, axis=-1)


def unit(v):
    return v / np.maximum(norm(v)[..., None], 1e-8)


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


def sample(coords, weights, panel, course):
    indices, columns, rows, rib, cyclic = panel
    grid = coords[indices]
    u, v, depth, width, distance = course
    x = u.ravel()*(grid.shape[1]-int(not cyclic))
    y = np.interp(v.ravel()*distance[-1], distance, np.arange(len(distance)))
    if rib == "sleeve":
        # Rispetto al colmo, la cucitura sotto il braccio è molto corta.
        # Distribuisci i primi corsi secondo la lunghezza locale della costa.
        stop = 9
        path = np.cumsum(norm(np.diff(grid[:stop+1], axis=0)), axis=0)
        path = np.vstack((np.zeros((1, len(grid[0]))), path))
        path = (np.roll(path, 1, 1)+path*2+np.roll(path, -1, 1))*.25
        arc = path/path[-1].clip(min=.001)
        # Alla sommità le maglie si aprono a ventaglio. Compensa la
        # diversa larghezza di ciascun quadrilatero fra cucitura e deltoide.
        cap = grid[1:4].mean(axis=0)
        lengths = norm(np.roll(cap, -1, 0)-cap)
        knots = np.r_[0, np.cumsum(lengths)]*len(cap)/sum(lengths)
        knots -= knots[18]-18
        # Ripeti il primo e l'ultimo tratto per mantenere la continuità
        # del filo che scavalca la cucitura longitudinale.
        coords_u = np.r_[knots[:-1]-len(cap), knots, knots[1:]+len(cap)]
        target_u = np.interp(x, coords_u, np.arange(-len(cap), 2*len(cap)+1))
        x += .81*(target_u-x)*np.clip((stop-y)/5, 0, 1)
        edge = np.floor(x).astype(int)
        t = x-edge
        d = v.ravel()*distance[-1]/distance[stop]
        target = np.zeros_like(y)
        prev = 0.
        for k in range(1, stop+1):
            row = arc[k]
            curr = row[edge % len(row)]*(1-t)+row[(edge+1) % len(row)]*t
            target += np.clip((d-prev)/np.maximum(curr-prev, 1e-5), 0, 1)
            prev = curr
        y += .72*(target-y)*np.clip((1-d)*4, 0, 1)
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)

    def basis(t):
        t = t[:, None]
        return ((1-t)**3/6, (3*t**3-6*t**2+4)/6, (-3*t**3+3*t**2+3*t+1)/6, t**3/6)

    # La stessa superficie B-spline cubica del modificatore di suddivisione.
    bx, by = basis(x-i), basis(y-j)
    p = np.zeros((len(i), 3))
    skin = np.zeros((len(i), weights.shape[1]), dtype=np.float32)
    cols = np.asarray(indices)

    def derivative(t):
        t = t[:, None]
        return (-.5*(1-t)**2, 1.5*t**2-2*t, -1.5*t**2+t+.5, .5*t**2)

    sx, sy = derivative(x-i), derivative(y-j)
    du, dv = np.zeros_like(p), np.zeros_like(p)
    for dx in range(4):
        a = i+dx-1
        a = a % grid.shape[1] if cyclic else np.clip(a, 0, grid.shape[1]-1)
        for dy in range(4):
            b = np.clip(j+dy-1, 0, grid.shape[0]-1)
            w = bx[dx]*by[dy]
            local = grid[b, a]
            p += local*w
            du += local*sx[dx]*by[dy]
            dv += local*bx[dx]*sy[dy]
            skin += weights[cols[b, a]]*w
    # Le normali sono continue anche tra due sezioni di curvatura diversa.
    normal = unit(np.cross(du, dv))
    seam = np.exp(-((np.abs(p[:, 0])-14.1)/3.45)**2 - ((p[:, 2]-117.1)/3.85)**2)
    if rib == "sleeve":
        # Lo scalfo è concavo. All'interno i punti si comprimono prima di girare.
        seam *= np.clip(1-v.ravel()*3, 0, 1)
        width = np.asarray(width)*(1+.43*np.clip(1-v*4, 0, 1))
        cap = np.exp(-((p[:, 2]-131.7)/3.3)**2)*np.clip(1-v.ravel()*6, 0, 1)
        width = width*(1+.21*cap.reshape(u.shape))
        p[:, 0] -= np.sign(p[:, 0])*seam*.85
        p[:, 2] += seam*.54
        # La gomitiera è cucita sul diritto. Nei limiti dell'ovale lo
        # spessore del punto si comprime, anche quando si piega il braccio.
        side = np.sign(grid[10, 0, 0])
        angle = tau*(u.ravel()+3/28) + (math.pi if side < 0 else 0)
        across = np.arctan2(np.sin(angle-math.pi-.19*side),
                            np.cos(angle-math.pi-.19*side))*5.15
        along = (22-y)*2.44/3
        r = (across/4.51)**2+(along/6.36)**2
        depth = depth.ravel()-.96*np.clip((1.22-r)*3.6, 0, 1)
    if rib == "cross":
        # I punti girano a coppie sui bordi delle due asole rimaste libere.
        for center_x, center_z in ((3.60, 78.20), (2.24, 88.28)):
            d = p[:, 2]-center_z-.092*(p[:, 0]-center_x)
            edge = np.exp(-((p[:, 0]-center_x)/1.13)**4-(d/.55)**2)
            p[:, 2] += .28*np.tanh(d/.12)*edge
            depth = depth.ravel()-.31*edge
    p += normal*(depth.ravel()-.36*seam)[:, None]
    edges = np.arange(len(p)).reshape(u.shape)
    line = np.stack((edges[:, :-1], edges[:, 1:]), -1).reshape(-1, 2)
    if np.ndim(width):
        line = line[np.all(width.ravel()[line] > .20*(.78 if rib == "sleeve" else 1), axis=1)]
    if rib in ("body", "hem", "vest"):
        # Ritaglia il motivo lungo la scollatura, senza spezzare la maglia in fasce.
        z, _, _, opening = np.asarray(COAT).T
        neck = np.clip((p[:, 2]-121)/8.5, 0, 1)
        level = p[:, 2]+4.75*neck**2*(3-2*neck)
        gap = np.interp(level-1.22, z, opening)
        keep = (p[:, 1] > 0) | (np.abs(p[:, 0]) > gap-.46)
        if rib == "vest":
            keep = (np.abs(p[:, 0]) < gap*1.02+.11) & (level < 136.89+.014*p[:, 0]**2)
        line = line[np.all(keep[line], axis=1)]
    radius = np.broadcast_to(width, u.shape).ravel()*(1-.28*seam)
    if rib is True and not cyclic and rows == 3:
        # La mano nel saluto tende il bordo della tasca sinistra.
        radius *= 1+.17*(p[:, 0] > 0)
    return p/100, line, radius/100, skin, normal


def nap(p, edges, radius, weights, normal, rng, rest=None):
    """Fibre sciolte ancorate al diritto della maglia. Ogni filo segue le ossa del punto."""
    # Un ricciolo sottile parte dal filato e si assottiglia verso la punta.
    # Distribuzione in funzione della lunghezza, anche sulle trecce.
    a, b = edges.T
    base = p if rest is None else rest
    steps = norm(base[b]-base[a])
    run = np.cumsum(steps)
    n = int(run[-1]*239)
    idx = np.searchsorted(run, rng.random(n)*run[-1])
    i, j = a[idx], b[idx]
    t = rng.random((n, 1))
    w = weights[i]*(1-t)+weights[j]*t
    axis = unit(normal[i]*(1-t)+normal[j]*t)
    direction = unit(np.cross(axis, rng.normal(size=(n, 3))))
    across = np.cross(direction, axis)
    start = p[i]*(1-t)+p[j]*t+axis*(.84*radius[i, None])
    end = direction*rng.uniform(.0024, .0081, (n, 1))
    curve = axis*rng.uniform(.0007, .0042, (n, 1))+across*rng.normal(0, .0011, (n, 1))
    points = np.stack((start, start+end*.47+curve, start+end+curve*.81), axis=1)
    links = (np.arange(n)[:, None, None]*3+np.array([[0, 1], [1, 2]])).reshape(-1, 2)
    return points.reshape(-1, 3), links, np.tile([.000174, .000124, .000028], n), np.repeat(w, 3, 0)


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


def strands(obj, mat, sides):
    # Il modificatore mantiene editabile il tracciato del filo anche dopo la posa.
    tree = bpy.data.node_groups.new(obj.name, "GeometryNodeTree")
    for direction in ("INPUT", "OUTPUT"):
        tree.interface.new_socket(name="Geometria", in_out=direction, socket_type="NodeSocketGeometry")

    def node(kind, x, y=0):
        n = tree.nodes.new(kind)
        n.location = (x, y)
        return n

    link = tree.links.new
    line = node("GeometryNodeMeshToCurve", 190)
    link(node("NodeGroupInput", 0).outputs[0], line.inputs[0])
    radius = node("GeometryNodeInputNamedAttribute", 190, -200)
    radius.data_type = "FLOAT"
    radius.inputs["Name"].default_value = "Raggio"
    circle = node("GeometryNodeCurvePrimitiveCircle", 385, -240)
    circle.inputs["Resolution"].default_value = sides
    circle.inputs["Radius"].default_value = 1
    mesh = node("GeometryNodeCurveToMesh", 590)
    link(line.outputs[0], mesh.inputs[0])
    link(radius.outputs[0], mesh.inputs["Scale"])
    link(circle.outputs[0], mesh.inputs[1])
    shade = node("GeometryNodeSetShadeSmooth", 790)
    link(mesh.outputs[0], shade.inputs[0])
    material = node("GeometryNodeSetMaterial", 990)
    material.inputs["Material"].default_value = mat
    link(shade.outputs[0], material.inputs[0])
    link(material.outputs[0], node("NodeGroupOutput", 1190).inputs[0])
    obj.modifiers.new("Spessore del filo", "NODES").node_group = tree


def knit(person, panels, name, mat, sides):
    data = person.data
    coords = np.array([v.co[:] for v in data.vertices])*100
    # Le dita e il viso non influenzano il tessuto. Mantieni solo le
    # colonne non nulle per evitare una matrice densa per ogni fibra.
    used = {i for grid, *_ in panels for row in grid for i in row}
    groups = sorted({w.group for i in used for w in data.vertices[i].groups})
    columns_used = {group: j for j, group in enumerate(groups)}
    skin = np.zeros((len(coords), len(groups)), dtype=np.float32)
    for v in data.vertices:
        for g in v.groups:
            if g.group in columns_used:
                skin[v.index, columns_used[g.group]] = g.weight
    # Campiona anche la tasca tesa, sugli stessi punti e con lo stesso seme.
    # Il filo si muove insieme al pannello quando la mano entra nella tasca.
    greeting = person.data.shape_keys.key_blocks["Saluto"]
    posed = np.empty(coords.size, dtype="f")
    greeting.data.foreach_get("co", posed)
    posed = posed.reshape(coords.shape)*100
    changes = []
    vertices, links, radii, masks = [], [], [], []
    offset = 0
    rng = np.random.default_rng(3121)
    for panel in panels:
        indices, columns, rows, rib, cyclic = panel
        grid = coords[indices]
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
        for path in paths:
            p, e, r, w, normal = sample(coords, skin, panel, path)
            shifted = not np.allclose(coords[indices], posed[indices], atol=.0001)
            if shifted:
                raised, _, _, _, tilted = sample(posed, skin, panel, path)
                changes.append((offset, raised-p))
            batches = [(p, e, r, w)]
            if name == "Lana" and len(e):
                if shifted:
                    second = np.random.default_rng()
                    second.bit_generator.state = rng.bit_generator.state
                    lifted = nap(raised, e, r, w, tilted, second, rest=p)[0]
                batches.append(nap(p, e, r, w, normal, rng))
                if shifted:
                    changes.append((offset+len(p), lifted-batches[-1][0]))
            for points, lines, thickness, mask in batches:
                vertices.append(points)
                links.append(lines+offset)
                offset += len(points)
                radii.append(thickness)
                masks.append(mask)
    data = bpy.data.meshes.new(name)
    data.vertices.add(offset)
    coordinates = np.concatenate(vertices).astype("f").ravel()
    data.vertices.foreach_set("co", coordinates)
    data.attributes.new("Tintura", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", coordinates)
    edges = np.concatenate(links).astype("i")
    data.edges.add(len(edges))
    data.edges.foreach_set("vertices", edges.ravel())
    data.attributes.new("Raggio", "FLOAT", "POINT").data.foreach_set("value", np.concatenate(radii).astype("f"))
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = person.parent
    if changes:
        obj.shape_key_add(name="Basis")
        pocket = obj.shape_key_add(name="Tasca", from_mix=False)
        adjusted = coordinates.copy().reshape(-1, 3)
        for start, shift in changes:
            adjusted[start:start+len(shift)] += shift
        pocket.data.foreach_set("co", adjusted.ravel())
        driver = pocket.driver_add("value").driver
        driver.type = "AVERAGE"
        source = driver.variables.new().targets[0]
        source.id_type = "KEY"
        source.id = person.data.shape_keys
        source.data_path = greeting.path_from_id("value")
    weights = np.concatenate(masks)
    for i, group_index in enumerate(groups):
        g = person.vertex_groups[group_index]
        bins = np.rint(weights[:, i]*255).astype(int)
        if not bins.any():
            continue
        group = obj.vertex_groups.new(name=g.name)
        order = np.argsort(bins)
        for level, chunk in enumerate(np.split(order, np.cumsum(np.bincount(bins))[:-1])):
            if level and len(chunk):
                group.add(chunk.tolist(), level/255, "REPLACE")
    pose = obj.modifiers.new("Posa", "ARMATURE")
    pose.object = person.parent
    pose.use_deform_preserve_volume = True
    strands(obj, mat, sides)
    return obj


def finishes(person):
    # Le velature sulla pelle seguono i vertici anche con la bocca e le palpebre animate.
    skin = person.data.color_attributes.new(name="Incarnato", type="FLOAT_COLOR", domain="POINT")
    # La tintura segue i punti del capo anche quando il braccio si piega.
    rest = np.asarray([v.co[:] for v in person.data.vertices], dtype="f")
    person.data.attributes.new("Tintura", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", rest.ravel())
    xyz = rest*100
    # Le velature del viso sono definite sul profilo prima della calzata.
    x, y, z = np.abs(xyz[:, 0])/1.052, xyz[:, 1]+3.14, xyz[:, 2]

    def glaze(x0, y0, z0, a, b, c):
        return np.exp(-((x-x0)/a)**2-((y-y0)/b)**2-((z-z0)/c)**2)

    blush = (.57*glaze(6.18, -8.5, 154.79, 2.52, 4, 2.19)
             + .64*glaze(.1, -14.9, 152.9, 3.78, 3.2, 2.37)
             + .48*glaze(11, -.83, 157, 2.7, 3.88, 4.12))
    shade = (.43*glaze(4.5, -10.06, 156.52, 2.81, 3.9, .92)
             + .30*glaze(5.72, -10.11, 159.22, 3.22, 3.9, 2.36)
             + .44*glaze(2.26, -11.3, 156.43, 1.3, 1.6, 4.1)
             + .42*glaze(1.47, -12.91, 151.84, 1.05, 2.95, .63)
             + .39*glaze(4.33, -10.68, 161.76, 3.39, 3.49, 1.85)
             + .27*glaze(0, -9.83, 147.91, 7.4, 6, 1.03)
             + .22*glaze(1.89, -11.46, 163.73, 1.15, 2.4, 1.73))
    colors = np.ones((len(x), 4))
    colors[:, :3] = [.598, .307, .179] - blush[:, None]*[.073, .207, .119] - shade[:, None]*[.444, .288, .162]
    skin.data.foreach_set("color", colors.clip(.013, 1).astype("f").ravel())

    def texture(mat, color, scale, height, roughness, tint=.13, sheen=0):
        tree = mat.node_tree
        shader = tree.nodes.get("Principled BSDF")
        shader.location = (70, 260)
        tree.nodes.get("Material Output").location = (400, 260)
        shader.inputs["Roughness"].default_value = roughness
        shader.inputs["Sheen Weight"].default_value = sheen
        shader.inputs["Specular IOR Level"].default_value = .29
        mat.diffuse_color = (*color, 1)
        link = tree.links.new

        def node(kind, x, y):
            n = tree.nodes.new("ShaderNode"+kind)
            n.location = (x, y)
            return n

        coords = node("TexCoord", -1140, 60)
        noise = node("TexNoise", -880, 60)
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 3.2
        noise.inputs["Roughness"].default_value = .68
        link(coords.outputs["Object"], noise.inputs["Vector"])
        bump = node("Bump", -260, -150)
        bump.inputs["Strength"].default_value = .64
        bump.inputs["Distance"].default_value = height
        link(noise.outputs["Fac"], bump.inputs["Height"])
        link(bump.outputs["Normal"], shader.inputs["Normal"])
        ramp = node("ValToRGB", -575, 228)
        for i, t in enumerate([-1, 1]):
            e = ramp.color_ramp.elements[i]
            e.position = .5+.21*t
            e.color = (*(c*(1+t*tint) for c in color), 1)
        link(noise.outputs["Fac"], ramp.inputs[0])
        base = ramp.outputs[0]
        if mat.name == "MI_Pelle":
            pigment = node("VertexColor", -562, 438)
            pigment.layer_name = skin.name
            base = pigment.outputs[0]
        # Alle fibre si sovrappongono le leggere differenze di tintura fra
        # zone del capo, più ampie sulle toppe consumate e sui risvolti.
        patina = {
            "MI_Tela": (19, .43), "Velluto a coste": (19, .52), "MI_Toppa": (19, .31),
            "MI_Risvolto": (27, .47), "MI_Suola": (42, .38), "MI_Camoscio": (55, .235),
            "MI_Pelle": (39, .142), "MI_Capelli": (65, .217), "MI_Avorio": (63, .18),
            "Lana merino": (43, .23), "MI_Ocra": (43, .24), "MI_Noce": (77, .44)}
        if mat.name in patina:
            grain, variation = patina[mat.name]
            cloud = node("TexNoise", -870, -280)
            cloud.inputs["Scale"].default_value = grain
            cloud.inputs["Detail"].default_value = 5
            cloud.inputs["Roughness"].default_value = .73
            cut = node("Attribute", -1140, -315)
            cut.attribute_name = "Tintura"
            link(cut.outputs["Vector"], cloud.inputs["Vector"])
            levels = node("MapRange", -570, -300)
            for i, t in enumerate((.27, .73, 1-variation, 1+variation), 1):
                levels.inputs[i].default_value = t
            link(cloud.outputs["Fac"], levels.inputs[0])
            dye = node("MixRGB", -200, 358)
            dye.blend_type = "MULTIPLY"
            dye.inputs[0].default_value = 1
            link(base, dye.inputs[1])
            link(levels.outputs[0], dye.inputs[2])
            base = dye.outputs[0]
        link(base, shader.inputs["Base Color"])

    mats = bpy.data.materials
    yarn = mats["MI_Ocra"].copy()
    cord = mats["MI_Tela"].copy()
    texture(mats["MI_Pelle"], (.65, .322, .188), 279, .00094, .61)
    # Il bordo esterno del labbro prende il colore della guancia. Il
    # vermiglio resta più intenso sul margine interno e si perde agli angoli.
    # Lo stesso slot è usato anche su orecchie e narici.
    slots = person.data.materials
    boundary = np.zeros(len(x), dtype=bool)
    skin_index = slots.find("MI_Pelle")
    for face in person.data.polygons:
        if face.material_index == skin_index:
            boundary[list(face.vertices)] = True
    lip = mats["MI_Labbra"]
    blend = np.maximum(.58*boundary, np.clip((x-3.35)/1.07, 0, 1))
    blend *= (x < 5) & (y < -8) & (z > 147) & (z < 151)
    tint = person.data.color_attributes.new(name="Vermiglio", type="FLOAT_COLOR", domain="POINT")
    color = np.ones_like(colors)
    color[:, :3] = lip.diffuse_color[:3]*(1-blend[:, None])+colors[:, :3]*blend[:, None]
    tint.data.foreach_set("color", color.astype("f").ravel())
    shader = lip.node_tree.nodes.get("Principled BSDF")
    pigment = lip.node_tree.nodes.new("ShaderNodeVertexColor")
    pigment.layer_name = tint.name
    pigment.location = (-500, 300)
    lip.node_tree.links.new(pigment.outputs["Color"], shader.inputs["Base Color"])
    texture(mats["MI_Capelli"], (.059, .027, .018), 207, .00206, .55, .28)
    # Il disco dell'iride usa lo slot dei capelli per l'FBX. Nel ritratto
    # il colore del castano si schiarisce sul bordo inferiore dell'iride.
    eyes = person.data.color_attributes.new(name="Iride", type="FLOAT_COLOR", domain="POINT")
    color = np.zeros((len(x), 4), dtype="f")
    color[:, :3] = [.157, .067, .026]
    color[:, 3] = ((x < 6.4) & (x > 2.9) & (y < -7.1) &
                   (z > 157.82) & (z < 159.53))*np.clip((159.51-z)*.81, 0, .93)
    eyes.data.foreach_set("color", color.ravel())
    tree = mats["MI_Capelli"].node_tree
    iris = tree.nodes.new("ShaderNodeVertexColor")
    iris.layer_name = eyes.name
    iris.location = (-543, 692)
    mix = tree.nodes.new("ShaderNodeMixRGB")
    mix.location = (-145, 630)
    base = tree.nodes.get("Principled BSDF").inputs["Base Color"]
    tree.links.new(iris.outputs["Alpha"], mix.inputs[0])
    tree.links.new(base.links[0].from_socket, mix.inputs[1])
    tree.links.new(iris.outputs["Color"], mix.inputs[2])
    tree.links.new(mix.outputs[0], base)
    # Un minimo di luce diffusa nella cavità mantiene il tono caldo anche
    # dietro ai denti, dove i pochi rimbalzi del ritratto lasciano nero pieno.
    dark = mats["MI_Bocca"]
    dark.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (.023, .009, .006, 1)
    palate = dark.copy()
    palate.name = "Palato"
    slots.append(palate)
    dark_index = slots.find(dark.name)
    for face in person.data.polygons:
        if face.material_index == dark_index and 145 < z[face.vertices[0]] < 152:
            face.material_index = len(slots)-1
    mouth = palate.node_tree.nodes.get("Principled BSDF").inputs
    mouth["Base Color"].default_value = (.074, .015, .012, 1)
    mouth["Emission Color"].default_value = (.089, .016, .012, 1)
    mouth["Emission Strength"].default_value = .139
    texture(mats["MI_Ocra"], (.286, .126, .023), 910, .00121, .94, .36, .12)
    texture(mats["MI_Tela"], (.029, .028, .034), 907, .00118, .96, .53, .22)
    texture(mats["MI_Suola"], (.105, .062, .045), 412, .0016, .84, .44, .145)
    texture(mats["MI_Legno"], (.38, .165, .05), 709, .0011, .9, .34, .12)
    texture(mats["MI_Toppa"], (.082, .076, .071), 569, .00129, .95, .39, .21)
    texture(mats["MI_Risvolto"], (.103, .096, .105), 713, .00139, .87, .56, .19)
    texture(mats["MI_Noce"], (.132, .058, .026), 171, .00083, .57, .41)
    texture(mats["MI_Camoscio"], (.31, .178, .086), 738, .00135, .9, .385, .18)
    texture(mats["MI_Avorio"], (.715, .608, .443), 780, .00056, .8)
    yarn.name = "Lana merino"
    texture(yarn, (.519, .271, .058), 791, .00116, .95, .342, .31)
    cord.name = "Velluto a coste"
    texture(cord, (.056, .055, .061), 773, .0011, .95, .53, .25)
    return yarn, cord


def poses(scene, person):
    """Due pose adiacenti, selezionabili senza ricalcolare la maglia a mano."""
    rig = person.parent
    salute = person.data.shape_keys.key_blocks["Saluto"]

    def turn(name, goal, angle=0):
        bpy.context.view_layer.update()
        bone = rig.pose.bones[name]
        matrix = bone.matrix.copy()
        pivot = Matrix.Translation(matrix.to_translation())
        direction = Vector(goal).normalized()
        rotation = bone.vector.normalized().rotation_difference(direction)
        twist = Quaternion(direction, math.radians(angle))
        bone.matrix = pivot @ (twist @ rotation).to_matrix().to_4x4() @ pivot.inverted() @ matrix
        bpy.context.view_layer.update()

    def orient(s, target, palm):
        bone = rig.pose.bones["hand_r" if s < 0 else "hand_l"]
        _, axis, across, normal = wrist_frame(s)
        up = Vector(target).normalized()
        right = (-s*Vector(palm)).cross(up).normalized()
        basis = Matrix([right, up.cross(right), up]).transposed() @ Matrix([across, normal, axis])
        rest = bone.bone.matrix_local.to_3x3().to_4x4()
        bone.matrix = Matrix.Translation(bone.head) @ basis.to_4x4() @ rest
        bpy.context.view_layer.update()

    scene.frame_start = 1
    scene.frame_end = 2
    scene.timeline_markers.new("Saluto", frame=1)
    scene.timeline_markers.new("Riposo", frame=2)
    for s, suffix in [(-1, "_r"), (1, "_l")]:
        turn("upperarm"+suffix, (.224*s, .166, -.96))
        turn("lowerarm"+suffix, (.122*s, -.304, -1))
        orient(s, (-.124*s, -.15, -1), (-.83*s, .567, .084))
    rest = {b.name: b.matrix_basis.copy() for b in rig.pose.bones}
    for b in rig.pose.bones:
        b.matrix_basis = Matrix.Identity(4)
    turn("upperarm_r", (.039, -.612, -.791))
    turn("lowerarm_r", (-.158, -.737, .665), 7)
    orient(-1, (-.431, -.076, .917), (.22, -1, .19))
    turn("upperarm_l", (.438, .281, -.855))
    turn("lowerarm_l", (-.537, -.811, -.239), -23)
    orient(1, (-.019, .137, -.99), (-.457, .874, .13))
    for name, angle in [("foot_r", -.146), ("foot_l", .051)]:
        foot = rig.pose.bones[name]
        p = Matrix.Translation(foot.head)
        foot.matrix = p @ Matrix.Rotation(angle, 4, "Z") @ p.inverted() @ foot.matrix
    # Nel saluto il peso si sposta verso la mano alzata.
    turn("spine_02", (-.09, -.046, 1))
    turn("spine_04", (-.043, -.061, 1))
    turn("neck_01", (-.27, -.19, 1))
    turn("neck_02", (-.33, -.19, 1))
    turn("head", (-.218, -.073, 1), 7)
    greeting = {b.name: b.matrix_basis.copy() for b in rig.pose.bones}
    for frame, transforms in [(1, greeting), (2, rest)]:
        for name, matrix in transforms.items():
            bone = rig.pose.bones[name]
            bone.matrix_basis = matrix
            bone.keyframe_insert("rotation_quaternion", frame=frame)
        rig.rotation_euler.z = math.radians(-13 if frame == 1 else 0)
        rig.keyframe_insert("rotation_euler", frame=frame)
        salute.value = float(frame == 1)
        salute.keyframe_insert("value", frame=frame)
    scene.frame_set(1)


def arrange(scene, collection, angles, pivot=(0, 0, 0)):
    # Le copie condividono la geometria del modello già in posa.
    scene.collection.children.unlink(collection)
    for angle, x, *pitch in angles:
        ref = bpy.data.objects.new("Vista " + str(angle), None)
        ref.instance_type = "COLLECTION"
        ref.instance_collection = collection
        scene.collection.objects.link(ref)
        ref.matrix_world = (Matrix.Translation((x, 0, pivot[2]))
                            @ Matrix.Rotation(math.radians(pitch[0] if pitch else 0), 4, "X")
                            @ Matrix.Rotation(math.radians(angle), 4, "Z")
                            @ Matrix.Translation(-Vector(pivot)))


def group(scene, objects):
    collection = bpy.data.collections.new("Doppiatore 03")
    scene.collection.children.link(collection)
    for obj in objects:
        collection.objects.link(obj)
        scene.collection.objects.unlink(obj)
    return collection


def studio(scene):
    scene.name = "VoxShow_006_Doppiatore_03"
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 10
    scene.cycles.max_bounces = 4
    scene.cycles.use_denoising = True
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 97
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.color = (.207, .213, .237)
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 2

    def add(data, pos):
        obj = bpy.data.objects.new(data.name, data)
        scene.collection.objects.link(obj)
        obj.location = pos
        return obj

    def light(pos, target, power, size, color):
        lamp = bpy.data.lights.new("Softbox", "AREA")
        obj = add(lamp, pos)
        lamp.energy = power
        lamp.shape = "DISK"
        lamp.size = size
        lamp.color = color
        obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z", "Y").to_euler()

    light((1.42, -1.23, 3.28), (0, 0, 1.3), 159, 1.28, (1, .9, .8))
    light((-1.89, -1.21, 2.53), (0, 0, 1.5), 35, 1.73, (.94, .97, 1))
    light((.66, 1, 2.78), (0, 0, 1.3), 87, 1.24, (1, .89, .78))
    # Fondale continuo, tangente al pavimento.
    path = [(-8, 0), (0, 0), (.6, 0)]
    for i in range(1, 25):
        a = i*math.pi/48
        path.append((.6+.6*math.sin(a), .6-.6*math.cos(a)))
    path.append((1.2, 6))
    mesh = bpy.data.meshes.new("Fondale")
    mesh.from_pydata([(x, y, z-.0005) for y, z in path for x in (-7, 7)], [],
                     [(i, i+1, i+3, i+2) for i in range(0, len(path)*2-2, 2)])
    for f in mesh.polygons:
        f.use_smooth = True
    background = bpy.data.materials.new("Carta avorio")
    shader = background.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (.61, .544, .451, 1)
    mesh.materials.append(background)
    add(mesh, (0, 0, 0))
    scene.camera = add(bpy.data.cameras.new("Astra"), (0, -7, 1.34))
    scene.camera.data.type = "ORTHO"


def camera(scene, position, target, width, x, y):
    cam = scene.camera
    cam.location = position
    cam.rotation_euler = (Vector(target)-cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = width
    scene.render.resolution_x = x
    scene.render.resolution_y = y


def make_studio():
    scene = bpy.context.scene
    studio(scene)
    panels = []
    person = build("SK_Persona", panels)
    poses(scene, person)
    proxy, tree, body = simulate(scene, person, panels)
    scene.frame_set(1)
    # Le bordure con l'intradosso chiuso conservano il profilo dopo la
    # suddivisione. Evita che il grande poligono di fondo risucchi l'orlo.
    hem = next(grid[0] for grid, _, _, rib, _ in panels if rib == "hem")
    edges = {tuple(sorted((a, b))) for a, b in zip(hem, hem[1:]+hem[:1])}
    crease = person.data.attributes.new("crease_edge", "FLOAT", "EDGE")
    for e in person.data.edges:
        if e.key in edges:
            crease.data[e.index].value = .93
    sub = person.modifiers.new("Finitura", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 1
    yarn, cord = finishes(person)
    wool = knit(person, [p for p in panels if p[3] not in ("cord", "ivory", "vest")], "Lana", yarn, 6)
    ribs = knit(person, [p for p in panels if p[3] == "cord"], "Coste", cord, 5)
    neck = knit(person, [p for p in panels if p[3] in ("ivory", "vest")], "Girocollo", bpy.data.materials["MI_Avorio"], 6)
    dress(person, tree)
    dress(wool, tree)
    group(scene, [person.parent, person, wool, ribs, neck, proxy, body])
    body.hide_set(True)
    proxy.hide_set(True)
    camera(scene, (0, -7, 1.56), (-.035, 0, .92), 1.981, 1072, 1720)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = person
    person.select_set(True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.overlay.show_overlays = False
                space.shading.color_type = "MATERIAL"
                space.shading.show_shadows = True
                space.region_3d.view_distance = 2.4
                space.region_3d.view_location = (0, 0, .92)
                space.region_3d.view_perspective = "CAMERA"
    bpy.context.view_layer.update()
    return scene


def photograph(scene, folder, kind):
    figures = bpy.data.collections["Doppiatore 03"]
    person = figures.objects["SK_Persona"]
    if kind != "Saluto":
        scene.cycles.samples = 7
        scene.frame_set(2)
    if kind == "Viste":
        arrange(scene, figures, [(0, -1.096), (44, -.345), (90, .301), (180, 1.046)])
        camera(scene, (0, -7, 1.08), (0, 0, .91), 3.034, 1816, 1162)
    elif kind == "Volto":
        arrange(scene, figures, [(0, -.394), (39, .023), (90, .396)])
        camera(scene, (0, -7, 1.606), (0, 0, 1.566), 1.205, 1872, 876)
    elif kind == "Profilo":
        # Ripete la prova del parlato da sopra, sotto, di lato e di spalle.
        # Isola la posa nella copia per lo scatto. Altrimenti, al render
        # l'azione del fotogramma 2 richiude la bocca e riapre gli occhi.
        keys = person.data.shape_keys
        if keys.animation_data:
            keys.animation_data.action = None
        for label in ("BoccaAperta", "OcchiChiusi"):
            keys.key_blocks[label].value = 1
        arrange(scene, figures, [(-34, -.561, 30), (-17, -.187, -33),
                                 (-88, .187, -12), (-155, .561, 27)], (0, -.038, 1.58))
        camera(scene, (0, -7, 1.58), (0, 0, 1.58), 1.496, 1920, 629)
    elif kind == "Nuca":
        arrange(scene, figures, [(-47, -.461), (-136, -.018), (171, .435)])
        camera(scene, (0, -7, 3.546), (0, 0, 1.58), 1.324, 1616, 720)
    elif kind == "Cardigan":
        arrange(scene, figures, [(0, -.972), (48, -.284), (-96, .248), (180, .92)])
        camera(scene, (0, -7, 1.129), (0, 0, 1.053), 2.667, 2096, 742)
    elif kind in ("Pantaloni", "Scarpe"):
        mask = person.modifiers.new("Isola capo", "MASK")
        mask.vertex_group = kind
        person.modifiers.move(len(person.modifiers)-1, 0)
        for obj in figures.objects:
            if obj.name in ("Lana", "Girocollo") or (obj.name == "Coste" and kind == "Scarpe"):
                obj.hide_render = True
        if kind == "Pantaloni":
            arrange(scene, figures, [(0, -.519), (53, -.173), (116, .146), (180, .516)])
            camera(scene, (0, -7, .67), (0, 0, .54), 1.46, 1600, 938)
        else:
            camera(scene, (3.78, -5, 2.4), (0, -.045, .098), .646, 1232, 624)
    scene.render.filepath = str(folder / f"{kind}-03.jpg")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Usare Blender senza finestra con -b")
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--cartella", type=Path, default=ROOT / "Saved/ProveAstra")
    parser.add_argument("--foto", choices=("Saluto", "Viste", "Volto", "Profilo", "Nuca", "Cardigan", "Pantaloni", "Scarpe"))
    parser.add_argument("--apri", action="store_true", help="Riapri il modello salvato per una fotografia")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    directory = args.cartella.resolve()
    directory.mkdir(parents=True, exist_ok=True)
    file = str(directory / "Doppiatore-03.blend")
    if args.apri:
        bpy.ops.wm.open_mainfile(filepath=file)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        make_studio()
        bpy.ops.wm.save_as_mainfile(filepath=file, compress=True)
    if args.foto:
        photograph(bpy.context.scene, directory, args.foto)
