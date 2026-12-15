"""Ritratto del doppiatore 03 in Blender. I fili si generano dalle sezioni del costume."""

import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Modelli/Personaggi"))
from SK_Persona import COAT, build, wrist_frame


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
        size = np.clip(.47*circumference/columns, .09, .18)
        return u, v, np.full_like(u, size*.22), size, distance
    shape = np.array([
        (0, -.16, -.41), (.213, -.07, .061), (.35, .26, .37), (.291, .55, .50),
        (.175, .84, .37), (.191, 1.04, -.12), (.36, 1.16, -.38), (.5, 1.18, -.44),
        (.64, 1.16, -.38), (.809, 1.04, -.12), (.825, .84, .37), (.709, .55, .50),
        (.65, .26, .37), (.787, -.07, .061), (1, -.16, -.41)])
    cross = rib == "cross"
    if cross:
        columns, rows = rows, columns
    pitch = min(circumference/(rows if cross else columns), distance[-1]/(columns if cross else rows))
    size = min(.394, max(.108, .347*pitch))
    k = len(shape)-1
    u, v, h = shape[np.arange(k*columns+1) % k].T
    j, i = np.meshgrid(np.arange(k*columns+1), np.arange(rows))
    rise = .075*np.sin(i*1.35+j*.081)+.043*np.cos(.21*i+j*.237)
    side = .041*np.cos(i*1.11+j*.131)
    u = (u+j//k+side)/columns
    v = (v+i+.11+rise)/(rows+.25)
    h = (h+.66+rise)*size
    if rib in (True, "ivory", "cross", "hem"):
        h += .52*size*np.cos(tau*(u*columns+.04)*.5)
    if cross:
        # Il filato diventa più pieno dove il bordo si allarga sulla nuca.
        # Ogni coppia di coste è separata da un solco sul rovescio.
        lapel = np.clip((.245-np.abs(u-.5))*6, 0, 1)
        h += size*(.22+.54*lapel)*np.cos(tau*columns*(u+.11/columns)/2)
        return v, 1-u, h, size*(1.07+.19*lapel), distance
    return u, v, h, size, distance


tau = math.tau


CABLES = {"body": [7.6, 25.4], "back": [8, 16.5, 25], "sleeve": [21.91]}


def cables(grid, columns, rows, rib):
    """Tre fasce di maglia si scambiano di posto sullo stesso cartamodello."""
    # Gli anelli del filo seguono la diagonale di ogni passaggio.
    u, v, h, _, distance = courses(grid, 3, int(rows*1.27), False, False)
    start, end = {"body": (.24, .963), "back": (.011, .995), "sleeve": (.143, .926)}[rib]
    f = np.clip(np.minimum(v-start, end-v)*17, 0, 1)
    f = f*f*(3-2*f)
    sleeve = rib == "sleeve"
    t = v*rows*tau/14.56
    span = .753 if sleeve else 1.
    for center in CABLES[rib]:
        center *= columns/(34 if sleeve else 33)
        for phase in (0, tau/3, -tau/3):
            a = t+phase
            cross = (u-.5)*2
            x = (1.62*np.sin(a)+cross*1.06)*columns/(34 if sleeve else 33)
            y = v-.59*cross*np.cos(a)/rows
            # Ad ogni incrocio una fascia sprofonda e l'altra passa sul diritto.
            arch = .495*(1-cross**2)
            lift = .356+.67*np.sin(2*a)+arch+.63*(h-.184)
            depth = span*lift*f-.46*(1-f)
            radius = .337*span*(.61+.39*f)
            yield (center+span*x)/columns, y, depth, radius, distance


def sample(coords, weights, panel, course):
    indices, columns, rows, rib, cyclic = panel
    grid = coords[indices]
    u, v, depth, width, distance = course
    x = u.ravel()*(grid.shape[1]-int(not cyclic))
    y = np.interp(v.ravel()*distance[-1], distance, np.arange(len(distance)))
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
        p[:, 0] -= np.sign(p[:, 0])*seam*.85
        p[:, 2] += seam*.54
        # La gomitiera è cucita sul diritto. Nei limiti dell'ovale lo
        # spessore del punto si comprime, anche quando si piega il braccio.
        side = np.sign(grid[10, 0, 0])
        angle = tau*(u.ravel()+3/28) + (math.pi if side < 0 else 0)
        across = np.arctan2(np.sin(angle-math.pi-.19*side),
                            np.cos(angle-math.pi-.19*side))*5.15
        along = (12-y)*2.44
        r = (across/4.51)**2+(along/6.36)**2
        depth = depth.ravel()-.70*np.clip((1.04-r)*3.2, 0, 1)
    if rib == "cross":
        # I punti girano a coppie sui bordi delle due asole rimaste libere.
        for center_x, center_z in ((3.28, 74.7), (2.01, 85.61)):
            d = p[:, 2]-center_z-.092*(p[:, 0]-center_x)
            edge = np.exp(-((p[:, 0]-center_x)/1.13)**4-(d/.55)**2)
            p[:, 2] += .28*np.tanh(d/.12)*edge
            depth = depth.ravel()-.31*edge
    p += normal*(depth.ravel()-.36*seam)[:, None]
    edges = np.arange(len(p)).reshape(u.shape)
    line = np.stack((edges[:, :-1], edges[:, 1:]), -1).reshape(-1, 2)
    if np.ndim(width):
        line = line[np.all(width.ravel()[line] > .20*(.78 if rib == "sleeve" else 1), axis=1)]
    if rib in ("body", "hem"):
        # Ritaglia il motivo lungo la scollatura, senza spezzare la maglia in fasce.
        z, _, _, opening = np.asarray(COAT).T
        gap = np.interp(p[:, 2]+.75, z, opening)
        keep = (p[:, 1] > 0) | (np.abs(p[:, 0]) > gap-.46)
        line = line[np.all(keep[line], axis=1)]
    radius = np.broadcast_to(width, u.shape).ravel()*(1-.28*seam)
    return p/100, line, radius/100, skin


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
    skin = np.zeros((len(coords), len(person.vertex_groups)), dtype=np.float32)
    for v in data.vertices:
        for g in v.groups:
            skin[v.index, g.group] = g.weight
    vertices, links, radii, masks = [], [], [], []
    offset = 0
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
                    valley = -.445*np.exp(-(edge/2.83)**6)+.132*np.exp(-((edge-3.23)/.325)**2)
                    depth += valley*np.clip((v-start)*16, 0, 1)
            paths.extend(cables(grid, columns, rows, rib))
        for path in paths:
            p, e, r, w = sample(coords, skin, panel, path)
            vertices.append(p)
            links.append(e+offset)
            offset += len(p)
            radii.append(r)
            masks.append(w)
    data = bpy.data.meshes.new(name)
    data.vertices.add(offset)
    data.vertices.foreach_set("co", np.concatenate(vertices).astype("f").ravel())
    edges = np.concatenate(links).astype("i")
    data.edges.add(len(edges))
    data.edges.foreach_set("vertices", edges.ravel())
    data.attributes.new("Raggio", "FLOAT", "POINT").data.foreach_set("value", np.concatenate(radii).astype("f"))
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = person.parent
    weights = np.concatenate(masks)
    for i, g in enumerate(person.vertex_groups):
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
    xyz = np.asarray([v.co[:] for v in person.data.vertices])*100
    x, y, z = np.abs(xyz[:, 0]), xyz[:, 1], xyz[:, 2]

    def glaze(x0, y0, z0, a, b, c):
        return np.exp(-((x-x0)/a)**2-((y-y0)/b)**2-((z-z0)/c)**2)

    blush = (.68*glaze(6.6, -8.5, 155.29, 2.95, 4, 2.32)
             + .72*glaze(.1, -14.9, 152.9, 3.78, 3.2, 2.37)
             + .55*glaze(11, -.83, 157, 2.7, 3.88, 4.12))
    shade = (.42*glaze(4.5, -10.21, 157.38, 2.74, 3.76, 1)
             + .49*glaze(4.33, -10.68, 161.21, 3.41, 4.17, 1.64)
             + .18*glaze(0, -9.83, 146.35, 7.4, 6, 2.44))
    colors = np.ones((len(x), 4))
    colors[:, :3] = [.65, .322, .188] - blush[:, None]*[.073, .207, .119] - shade[:, None]*[.43, .28, .167]
    skin.data.foreach_set("color", colors.astype("f").ravel())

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
        link(base, shader.inputs["Base Color"])

    mats = bpy.data.materials
    yarn = mats["MI_Ocra"].copy()
    cord = mats["MI_Tela"].copy()
    texture(mats["MI_Pelle"], (.65, .322, .188), 324, .00074, .66)
    texture(mats["MI_Capelli"], (.061, .029, .021), 224, .00174, .69, .31)
    texture(mats["MI_Ocra"], (.217, .076, .012), 910, .00121, .94, .36, .12)
    texture(mats["MI_Tela"], (.018, .019, .025), 1160, .00108, .93, .26, .09)
    texture(mats["MI_Suola"], (.101, .061, .044), 387, .00109, .84, .29, .06)
    texture(mats["MI_Legno"], (.38, .165, .05), 709, .0011, .9, .34, .12)
    texture(mats["MI_Toppa"], (.073, .065, .061), 601, .00127, .93, .38, .11)
    texture(mats["MI_Risvolto"], (.082, .079, .091), 921, .00107, .88, .29, .1)
    texture(mats["MI_Noce"], (.132, .058, .026), 171, .00083, .57, .41)
    texture(mats["MI_Camoscio"], (.311, .173, .079), 880, .0011, .9, .28, .12)
    texture(mats["MI_Avorio"], (.715, .608, .443), 780, .00056, .8)
    yarn.name = "Lana merino"
    texture(yarn, (.488, .25, .059), 809, .00153, .93, .48, .105)
    cord.name = "Velluto a coste"
    texture(cord, (.046, .046, .054), 926, .00085, .91, .21, .1)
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
        turn("upperarm"+suffix, (.122*s, .104, -.96))
        turn("lowerarm"+suffix, (.13*s, -.347, -1))
        orient(s, (-.084*s, -.13, -1), (-.83*s, .567, .084))
    rest = {b.name: b.matrix_basis.copy() for b in rig.pose.bones}
    for b in rig.pose.bones:
        b.matrix_basis = Matrix.Identity(4)
    turn("upperarm_r", (.032, -.409, -.914))
    turn("lowerarm_r", (-.363, -.687, .628), 7)
    orient(-1, (-.431, -.076, .917), (.22, -1, .19))
    turn("upperarm_l", (.018, .576, -.817))
    turn("lowerarm_l", (-.109, -.928, -.351), -27)
    orient(1, (-.293, .434, -.873), (-.652, .78, .28))
    for name, angle in [("foot_r", -.385), ("foot_l", .104)]:
        foot = rig.pose.bones[name]
        p = Matrix.Translation(foot.head)
        foot.matrix = p @ Matrix.Rotation(angle, 4, "Z") @ p.inverted() @ foot.matrix
    turn("neck_01", (-.21, -.18, 1))
    turn("neck_02", (-.39, -.22, 1))
    turn("head", (-.214, -.081, 1), 8)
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


def arrange(scene, collection, angles):
    # Le copie condividono la geometria del modello già in posa.
    scene.collection.children.unlink(collection)
    for angle, x in angles:
        ref = bpy.data.objects.new("Vista " + str(angle), None)
        ref.instance_type = "COLLECTION"
        ref.instance_collection = collection
        scene.collection.objects.link(ref)
        ref.location.x = x
        ref.rotation_euler.z = math.radians(angle)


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
    scene.world.color = (.249, .254, .275)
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

    light((1.37, -1.18, 3.51), (0, 0, 1.3), 169, 1.29, (1, .9, .8))
    light((-1.89, -1.21, 2.53), (0, 0, 1.5), 50, 1.64, (.96, .97, 1))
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
    sub = person.modifiers.new("Finitura", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 1
    yarn, cord = finishes(person)
    wool = knit(person, [p for p in panels if p[3] not in ("cord", "ivory")], "Lana", yarn, 6)
    ribs = knit(person, [p for p in panels if p[3] == "cord"], "Coste", cord, 5)
    neck = knit(person, [p for p in panels if p[3] == "ivory"], "Girocollo", bpy.data.materials["MI_Avorio"], 6)
    group(scene, [person.parent, person, wool, ribs, neck])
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
    elif kind == "Cardigan":
        arrange(scene, figures, [(0, -.972), (48, -.284), (100, .248), (180, .92)])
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
    parser.add_argument("--foto", choices=("Saluto", "Viste", "Cardigan", "Pantaloni", "Scarpe"))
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
