"""Prova di movimento in Blender, con un telo a bassa risoluzione per il cardigan."""

import math
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector


def mannequin(scene, person, strips):
    """Torace, bacino e braccia sotto la maglia. I tre volumi seguono il rig."""
    import bmesh

    mesh = bpy.data.meshes.new("Manichino")
    vertices, faces, source = [], [], []
    for part, rings in enumerate(strips):
        width = len(rings[0])
        start = len(vertices)
        for j, row in enumerate(rings):
            points = np.array([person.data.vertices[i].co[:] for i in row])
            center = points.mean(axis=0)
            # Attenua le pieghe della superficie esterna sulla sagoma interna.
            radial = .66*points+.17*(np.roll(points, 1, 0)+np.roll(points, -1, 0))-center
            inset = .014 if not part else .016
            skin = center+radial-inset*radial/np.maximum(np.linalg.norm(radial, axis=1, keepdims=True), .001)
            if not part and not j:
                # Il bacino prosegue sotto l'orlo anche in flessione.
                skin[:, 2] -= .055
            for i, index in enumerate(row):
                if j:
                    a = start+(j-1)*width+i
                    b = start+(j-1)*width+(i+1) % width
                    faces.append((a, b, b+width, a+width))
                vertices.append(skin[i])
                source.append(index)
        faces.extend([tuple(range(start, start+width)), tuple(range(len(vertices)-width, len(vertices)))])
    mesh.from_pydata(vertices, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    body = animated_surface(scene, person, "Corpo sotto la lana", mesh, source)
    body.modifiers.new("Contatto", "COLLISION")
    body.collision.thickness_outer = .004
    body.collision.thickness_inner = .006
    body.collision.cloth_friction = 4
    return body


def animated_surface(scene, person, name, mesh, source):
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.parent = person.parent
    obj.display_type = "WIRE"
    obj.hide_render = True
    for j, index in enumerate(source):
        for w in person.data.vertices[index].groups:
            name = person.vertex_groups[w.group].name
            if name in obj.parent.data.bones:
                group = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
                group.add([j], w.weight, "REPLACE")
    arm = obj.modifiers.new("Posa", "ARMATURE")
    arm.object = obj.parent
    arm.use_deform_preserve_volume = True
    return obj


def cloth_surface(scene, person, panels):
    """Campiona gli stessi anelli della maglia. I polsi e il torace sono vincolati."""
    base = person.data
    source, faces, pins, strips = [], [], [], []

    def strip(rings, weights, step):
        strips.append([row[::step] for row in rings])
        start = len(source)
        width = len(rings[0][::step])
        for j, (row, pin) in enumerate(zip(rings, weights, strict=True)):
            for i, index in enumerate(row[::step]):
                if j:
                    a = start+(j-1)*width+i
                    b = start+(j-1)*width+(i+1) % width
                    faces.append((a, b, b+width, a+width))
                source.append(index)
                pins.append(pin)

    hem = next(grid for grid, _, _, rib, _ in panels if rib == "hem")
    rings = [hem[0], hem[2], hem[-1]]
    # Fino allo scalfo ogni riga ha tutti i 64 vertici del girovita.
    rings.extend([list(range(hem[-1][0]+j*64, hem[-1][0]+(j+1)*64)) for j in range(1, 9)])
    strip(rings, [.29, .3, .32, .34, .41, .47, .54, .64, .79, .94, 1], 4)
    for grid, _, _, rib, _ in panels:
        if rib == "sleeve":
            strip([grid[i] for i in [3, 5, 7, 10, 14, 18, 22, 26, 30, 34, 38, 41]],
                  [1, 1, .95, .78, .66, .57, .73, .63, .51, .69, .94, 1], 2)
    mesh = bpy.data.meshes.new("Cartamodello")
    mesh.from_pydata([base.vertices[i].co[:] for i in source], [], faces)
    mesh.update()
    mesh.attributes.new("Taglio", "FLOAT_VECTOR", "POINT").data.foreach_set(
        "vector", np.array([base.vertices[i].co[:] for i in source], dtype="f").ravel())
    body = mannequin(scene, person, strips)
    obj = animated_surface(scene, person, "Caduta della lana", mesh, source)
    fixed = obj.vertex_groups.new(name="Ancoraggio")
    for j, pin in enumerate(pins):
        fixed.add([j], pin, "REPLACE")
    # Memorizza per ogni vertice dov'è il tessuto prima dell'inerzia.
    tree = geometry("Posizione di riposo")
    node = tree.nodes.new
    link = tree.links.new
    capture = node("GeometryNodeStoreNamedAttribute")
    capture.data_type = "FLOAT_VECTOR"
    capture.domain = "POINT"
    capture.inputs["Name"].default_value = "Posa"
    link(node("NodeGroupInput").outputs[0], capture.inputs["Geometry"])
    link(node("GeometryNodeInputPosition").outputs[0], capture.inputs["Value"])
    link(capture.outputs[0], node("NodeGroupOutput").inputs[0])
    obj.modifiers.new("Posizione di riposo", "NODES").node_group = tree
    physics = obj.modifiers.new("Lana pesante", "CLOTH")
    physics.point_cache.frame_start = 2
    physics.point_cache.frame_end = scene.frame_end
    physics.point_cache.use_disk_cache = False
    s = physics.settings
    s.quality = 7
    s.mass = .17
    s.air_damping = 3.2
    s.tension_stiffness = 19
    s.compression_stiffness = 13
    s.shear_stiffness = 8
    s.bending_stiffness = .29
    s.tension_damping = 6
    s.compression_damping = 6
    s.bending_damping = .86
    s.vertex_group_mass = fixed.name
    s.pin_stiffness = 8
    s.effector_weights.gravity = .46
    contact = physics.collision_settings
    contact.use_collision = True
    contact.distance_min = .003
    contact.collision_quality = 5
    return obj, body


def geometry(name):
    tree = bpy.data.node_groups.new(name, "GeometryNodeTree")
    for direction in ("INPUT", "OUTPUT"):
        tree.interface.new_socket(name="Geometria", in_out=direction, socket_type="NodeSocketGeometry")
    return tree


def transfer(obj):
    """Applica soltanto lo scarto prodotto da Cloth, in coordinate di taglio."""
    tree = geometry("Caduta del cardigan")
    link = tree.links.new

    def node(kind, x, y):
        n = tree.nodes.new(kind)
        n.location = x, y
        return n

    def attr(name, x, y, kind="FLOAT_VECTOR"):
        n = node("GeometryNodeInputNamedAttribute", x, y)
        n.data_type = kind
        n.inputs["Name"].default_value = name
        return n.outputs[0]

    def vector(op, a, b, x, y):
        n = node("ShaderNodeVectorMath", x, y)
        n.operation = op
        link(a, n.inputs[0])
        if b is not None:
            link(b, n.inputs["Scale" if op == "SCALE" else 1])
        return n.outputs["Value" if op == "LENGTH" else "Vector"]

    info = node("GeometryNodeObjectInfo", -1250, 490)
    info.inputs["Object"].default_value = obj
    info.transform_space = "ORIGINAL"
    diff = vector("SUBTRACT", node("GeometryNodeInputPosition", -1260, 120).outputs[0],
                  attr("Posa", -1260, 0), -1030, 120)
    # Limite locale alla corsa della lana per contenere le pieghe sul bacino.
    length = vector("LENGTH", diff, None, -820, 180)
    limit = node("ShaderNodeMath", -630, 150)
    limit.operation = "MINIMUM"
    limit.inputs[1].default_value = .023
    link(length, limit.inputs[0])
    offset = vector("SCALE", vector("NORMALIZE", diff, None, -820, -60), limit.outputs[0], -420, 120)
    store = node("GeometryNodeStoreNamedAttribute", -200, 470)
    store.data_type = "FLOAT_VECTOR"
    store.domain = "POINT"
    store.inputs["Name"].default_value = "Scarto"
    link(info.outputs["Geometry"], store.inputs["Geometry"])
    link(offset, store.inputs["Value"])
    rest = node("GeometryNodeSetPosition", 25, 470)
    link(store.outputs[0], rest.inputs[0])
    link(attr("Taglio", -220, -60), rest.inputs["Position"])
    sample = node("GeometryNodeSampleNearestSurface", 266, 440)
    sample.data_type = "FLOAT_VECTOR"
    link(rest.outputs[0], sample.inputs["Mesh"])
    link(attr("Scarto", 20, 200), sample.inputs["Value"])
    link(attr("Tintura", 20, -40), sample.inputs["Sample Position"])
    move = node("GeometryNodeSetPosition", 716, 620)
    link(node("NodeGroupInput", 465, 645).outputs[0], move.inputs[0])
    link(attr("Cardigan", 477, 190, "FLOAT"), move.inputs["Selection"])
    link(sample.outputs["Value"], move.inputs["Offset"])
    link(move.outputs[0], node("NodeGroupOutput", 940, 620).inputs[0])
    return tree


def grip(rig, suffix, value, spread=0, frame=None):
    """Presa fra 0 e 1. Sulla destra usare con Saluto a zero."""
    side = 1 if suffix == "_l" else -1
    angles = {"index": (29, 42, 19), "middle": (31, 42, 18), "ring": (31, 39, 14),
              "pinky": (31, 35, 11), "thumb": (12, 7, 5)}
    for index, (name, chain) in enumerate(angles.items()):
        for i, angle in enumerate(chain, 1):
            joint = rig.pose.bones[f"{name}_{i:02d}{suffix}"]
            fan = side*(1.5-index)*spread if i == 1 and index < 4 else 0
            joint.rotation_quaternion = (Quaternion((0, 0, 1), math.radians(fan))
                                         @ Quaternion((1, 0, 0), math.radians(angle*value)))
            if frame is not None:
                joint.keyframe_insert("rotation_quaternion", frame=frame)


def performance(scene, person):
    """Breve prova di recitazione a 24 fps. Le due foto restano ai fotogrammi 1 e 2."""
    scene.render.fps = 24
    scene.frame_end = 74
    rig = person.parent
    scene.frame_set(2)
    bones = rig.pose.bones
    neutral = {b.name: b.matrix_basis.copy() for b in bones}
    for frame, label in [(3, "Prova di movimento"), (16, "Appoggio"), (31, "Saluto a mano aperta"),
                         (48, "Presa"), (64, "Assestamento")]:
        scene.timeline_markers.new(label, frame=frame)

    # La piega delle ginocchia è calcolata dalla distanza anca-caviglia.
    # Campiona ad ogni fotogramma per mantenere ferme entrambe le suole.
    def crouch(amount, frame):
        hips = bones["pelvis"]
        depth = .014*amount
        hips.location = Vector((0, -depth, 0))
        hips.keyframe_insert("location", frame=frame)
        for side in ("_l", "_r"):
            thigh, shin, foot = (bones[name+side] for name in ("thigh", "calf", "foot"))
            a = thigh.bone.head_local.copy()
            a.z -= depth
            b = foot.bone.head_local
            delta = b-a
            d = delta.length
            x = (d*d+thigh.length**2-shin.length**2)/(2*d)
            pole = shin.bone.head_local-a
            # La rotula rimane allineata alla punta anziché allargarsi di lato.
            pole.x *= 1-.62*min(1, amount*5)
            knee = a+delta.normalized()*x+(pole-pole.project(delta)).normalized()*math.sqrt(
                max(0, thigh.length**2-x*x))
            pivot = Quaternion()
            for joint, direction in [(thigh, knee-a), (shin, b-knee), (foot, (foot.bone.tail_local-foot.bone.head_local))]:
                q = (joint.bone.tail_local-joint.bone.head_local).rotation_difference(direction)
                basis = joint.bone.matrix_local.to_quaternion()
                joint.rotation_quaternion = basis.inverted() @ pivot.inverted() @ q @ basis
                joint.keyframe_insert("rotation_quaternion", frame=frame)
                pivot = q

    for frame in range(2, scene.frame_end+1):
        a = min(1., max(0., 1-abs(frame-16)/11))
        b = min(1., max(0., 1-abs(frame-53)/10))
        crouch((a*a*(3-2*a)+.52*b*b*(3-2*b))**2, frame)

    def set_direction(name, target, twist):
        bone = bones[name]
        bpy.context.view_layer.update()
        direction = Vector(target).normalized()
        q = Quaternion(direction, math.radians(twist)) @ bone.vector.rotation_difference(direction)
        bone.matrix = Matrix.Translation(bone.head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-bone.head) @ bone.matrix

    set_direction("upperarm_r", (-.66, -.36, -.72), 7)
    set_direction("lowerarm_r", (-.221, -.646, .812), 8)
    set_direction("hand_r", (-.31, -.14, .96), 1)
    wave = {name: bones[name].rotation_quaternion.copy() for name in ("upperarm_r", "lowerarm_r", "hand_r")}
    for name in wave:
        bones[name].matrix_basis = neutral[name]
    # La rotazione si distribuisce fra le vertebre. La mano segue il gomito.
    for frame, yaw, lean, reach, wrist, fingers in [
            (2, 0, 0, 0, 0, 0), (7, 0, 0, 0, 0, .03), (15, -12, -6, .16, -8, .37),
            (23, 12, 4, .85, -12, .08), (27, 16, 5, 1, 13, 0), (33, 6, 3, 1, -15, 0),
            (39, -5, .5, .98, 12, .08), (47, -16, -4, .8, -9, .92),
            (53, -9, -5, .46, -6, .52), (61, 3, 1, .05, 2, .08),
            (66, 0, 0, 0, 0, 0), (74, 0, 0, 0, 0, 0)]:
        def key(name, q):
            bone = bones[name]
            bone.rotation_quaternion = q
            bone.keyframe_insert("rotation_quaternion", frame=frame)

        def rot(axis, degrees):
            return Quaternion(axis, math.radians(degrees))

        for name, gain in [("spine_01", .32), ("spine_02", .3), ("spine_03", .24), ("spine_04", .14)]:
            key(name, rot((0, 1, 0), yaw*gain) @ rot((0, 0, 1), lean*gain))
        key("neck_01", rot((0, 1, 0), -.6*yaw) @ rot((1, 0, 0), -lean))
        key("head", rot((0, 0, 1), 6*reach-lean*.7) @ rot((0, 1, 0), -.32*yaw))
        key("clavicle_r", rot((0, 0, 1), -5*reach))
        key("upperarm_l", neutral["upperarm_l"].to_quaternion() @ rot((1, 0, 0), -yaw*.41))
        key("lowerarm_l", neutral["lowerarm_l"].to_quaternion() @ rot((1, 0, 0), lean))
        for name in wave:
            q = neutral[name].to_quaternion().slerp(wave[name], reach)
            if name == "hand_r":
                q = q @ rot((0, 0, 1), wrist)
            key(name, q)
        grip(rig, "_r", fingers, 4*reach*(1-fingers), frame)
        grip(rig, "_l", fingers*.44, 0, frame)

    keys = person.data.shape_keys.key_blocks
    for name, track in {
            "OcchiChiusi": [(10, 0), (12, 1), (15, 0), (50, 0), (52, 1), (55, 0)],
            "SopracciglioAlto_L": [(16, .43), (26, .88), (41, .15)],
            "SopracciglioAlto_R": [(17, .2), (25, .48), (44, .45)],
            "Sguardo_R": [(4, 0), (11, .38), (22, .13), (31, 0)],
            "Sorriso_L": [(8, 0), (31, .75), (50, .47)],
            "Sorriso_R": [(11, 0), (32, .56), (54, .23)],
            "Zigomo_L": [(14, 0), (33, .71), (54, .37)],
            "VisemaI": [(13, 0), (17, .67), (21, 0)],
            "BoccaAperta": [(21, 0), (25, .64), (30, 0)],
            "VisemaO": [(30, 0), (34, .78), (40, 0)],
            "VisemaMBP": [(40, 0), (42, .62), (46, 0)],
            "VisemaE": [(46, 0), (49, .63), (55, 0)]}.items():
        for frame, value in [(2, 0), *track, (66, 0)]:
            keys[name].value = value
            keys[name].keyframe_insert("value", frame=frame)
    scene.frame_set(2)


def simulate(scene, person, panels):
    performance(scene, person)
    obj, body = cloth_surface(scene, person, panels)
    scene.frame_set(2)
    cache = obj.modifiers[-1].point_cache
    with bpy.context.temp_override(scene=scene, active_object=obj, object=obj, point_cache=cache):
        if "FINISHED" not in bpy.ops.ptcache.bake(bake=True):
            raise RuntimeError("Simulazione della lana incompleta")
    print("03 Cloth", cache.info)
    obj.hide_set(True)
    body.hide_set(True)
    return obj, transfer(obj), body


def dress(obj, tree):
    modifier = obj.modifiers.new("Effetto lana", "NODES")
    modifier.node_group = tree
    obj.modifiers.move(len(obj.modifiers)-1, 1)


def verify_motion(scene):
    """Verifica il file riaperto in una sessione di prova, senza salvare le modifiche."""
    from mathutils.bvhtree import BVHTree

    person = scene.objects["SK_Persona"]
    rig = person.parent
    cloth = scene.objects["Caduta della lana"]
    body = scene.objects["Corpo sotto la lana"]
    physics = cloth.modifiers["Lana pesante"]
    assert physics.collision_settings.use_collision and body.collision.use
    cache = physics.point_cache
    assert cache.is_baked and (cache.frame_start, cache.frame_end) == (2, 74)
    for side in ("_l", "_r"):
        for digit in ("thumb", "index", "middle", "ring", "pinky"):
            parent = "hand"+side
            for i in range(1, 4):
                name = f"{digit}_{i:02d}{side}"
                assert rig.data.bones[name].parent.name == parent
                assert name in person.vertex_groups
                parent = name
    keys = person.data.shape_keys.key_blocks
    assert len(keys) == 34  # Basis, 32 forme facciali e Saluto.
    # Per confrontare vertici omologhi si misura prima della suddivisione.
    person.modifiers["Finitura"].show_viewport = False
    for name in ("Girocollo", "Coste", "Lana"):
        obj = scene.objects[name]
        for modifier in obj.modifiers:
            modifier.show_viewport = False

    def mask(name):
        index = person.vertex_groups[name].index
        return np.array([any(g.group == index for g in v.groups) for v in person.data.vertices])

    def positions():
        mesh = person.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        array = np.empty(3*len(mesh.vertices), dtype="f")
        mesh.vertices.foreach_get("co", array)
        return array.reshape(-1, 3)

    jacket = mask("Cardigan")
    sole = mask("Scarpe") & np.array([v.co.z < .004 for v in person.data.vertices])
    assert sole.any() and jacket.any()
    motion = person.modifiers["Effetto lana"]
    scene.frame_set(2)
    contact = positions()[sole]
    assert contact[:, 0].min() < 0 < contact[:, 0].max()
    slip, peak = 0., 0.
    clearance = math.inf
    for frame in range(1, 75):
        scene.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        skin = BVHTree.FromObject(body, graph)
        surface = BVHTree.FromObject(cloth, graph)
        assert not surface.overlap(skin), f"Intersezione con il manichino al fotogramma {frame}"
        for vertex in cloth.evaluated_get(graph).data.vertices:
            clearance = min(clearance, skin.find_nearest(vertex.co)[3])
        if frame == 1:  # Il saluto in posa ha un appoggio diverso dall'animazione.
            continue
        dressed = positions()
        assert np.isfinite(dressed).all(), frame
        slip = max(slip, np.linalg.norm(dressed[sole]-contact, axis=1).max())
        if frame in (2, 16, 24, 30, 42, 53, 74):
            motion.show_viewport = False
            delta = np.linalg.norm(dressed-positions(), axis=1)
            motion.show_viewport = True
            assert delta[~jacket].max() < .00001, frame
            peak = max(peak, delta.max())
            if frame == 74:
                assert delta.max() < .003, "La lana non si è assestata"
    print(f"03 Nessun incrocio nei 74 fotogrammi. Distanza minima ai vertici del telo {clearance*1000:.2f} mm.")
    assert slip < .0001, slip
    assert .001 < peak < .0231, peak
    print(f"03 Appoggio, scarto massimo {slip*1000:.5f} mm. Spostamento della lana fino a {peak*1000:.2f} mm.")


if __name__ == "__main__":
    from pathlib import Path
    import sys

    if not bpy.app.background:
        raise RuntimeError("Verificare il file con Blender senza finestra")
    folder = Path(__file__).resolve().parents[1] / "Saved/ProveAstra"
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    path = Path(args[0]) if args else folder / "Doppiatore-03.blend"
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    verify_motion(bpy.context.scene)
