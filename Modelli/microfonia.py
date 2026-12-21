"""Finiture per il gruppo microfonico, condivise con il leggio della sala."""

import bpy
from comune import material
from leggio import export_lectern as export_audio, SURFACES


def finish_audio(m, name, limit):
    for slot in set(s for s,_ in m.surface):
        if slot in SURFACES and slot not in bpy.data.materials:
            tint,rough,metal = SURFACES[slot]
            mat = material("MI_Avorio").copy()
            mat.name = slot
            mat.diffuse_color,mat.roughness,mat.metallic = (*tint,1.),rough,metal
            shader = mat.node_tree.nodes.get("Principled BSDF")
            shader.inputs["Base Color"].default_value = mat.diffuse_color
            shader.inputs["Roughness"].default_value = rough
            shader.inputs["Metallic"].default_value = metal
    obj = m.finish(name, limit)
    data = obj.data
    # La micrograna di officina copre 20 cm. Il noce sul piano ha una
    # proiezione unica anche sulle facce curve del bordo fresato.
    layer = data.uv_layers.active.data
    wood = data.materials.find("MI_NoceLeggio")
    for corner in layer:
        corner.uv *= 5.
    if wood >= 0:
        for face in data.polygons:
            if face.material_index != wood:
                continue
            axis = max(range(3), key=lambda k: abs(face.normal[k]))
            for i in face.loop_indices:
                x, y, z = data.vertices[data.loops[i].vertex_index].co
                u, v = ((y,z-.71),(x,z-.71),(x,y))[axis]
                layer[i].uv = (.5+u/.68, .5+v/.52)
    return obj
