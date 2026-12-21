"""Piano e cerniere del leggio. Coordinate in cm rispetto al centro del piede."""

from math import cos, radians, sin

import bpy
from comune import Model, export_model, material


PITCH = 42
C, S = cos(radians(PITCH)), sin(radians(PITCH))
AXLE_HEIGHT = 113
HINGE = (12.4, 6.18)


def local(x, y, z):
    """X a destra, Y verso il diffusore, Z normale alle pagine."""
    return x, y*C-z*S, AXLE_HEIGHT+y*S+z*C


def board_part(m):
    def board(slot, x, y, z, size, radius, roll=0):
        steps = 8 if size[0] > 28 else (5 if size[0] > 5 else 3)
        m.box(slot, local(x, y, z), size, radius, roll, steps, (PITCH, 0, 0))

    return board


def rect(center, size, tilted=True):
    hull = Model()
    if tilted:
        hull.box("MI_Metallo", local(*center), size, rotation=(PITCH, 0, 0))
    else:
        hull.box("MI_Metallo", center, size)
    return hull


def cylinder(start, end, radius):
    hull = Model()
    hull.rod("MI_Metallo", start, end, radius, 20)
    return hull


# Tinta lineare, ruvidità e metallicità per il provino di Blender.
WHITE = (1.,1.,1.)
SURFACES = {
    "MI_Ghisa": ((.022,.029,.035),.39,.40),
    "MI_Cromo": ((.52,.56,.59),.29,.94),
    "MI_Tornito": ((.69,.39,.135),.29,.92),
    "MI_Gomma": ((.012,.016,.018),.69,0.),
    "MI_SmaltoPetrolio": ((.013,.119,.13),.31,.16),
    "MI_LaccaRame": ((.58,.107,.035),.33,.15),
    "MI_Tampografia": ((.90,.74,.50),.56,0.),
    "MI_CartaLeggio": ((.85,.753,.56),.86,0.),
    "MI_Grafite": ((.04,.034,.03),.53,.32),
    "MI_GommaRosa": ((.62,.225,.153),.77,0.),
    "MI_Cedro": ((.75,.442,.196),.69,0.),
    "MI_NoceLeggio": (WHITE,.36,0.),
    "MI_PelleLeggio": (WHITE,.61,0.),
    "MI_CopioneSx": (WHITE,.83,0.),
    "MI_CopioneDx": (WHITE,.83,0.),
}


def finish(m, name, hulls, limit):
    for i, part in enumerate(hulls):
        part.finish(f"UCX_{name}_{i:02}", 96).data.materials.clear()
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
    slots = [mat.name for mat in data.materials]
    uv = data.uv_layers.active.data
    for face in data.polygons:
        slot = slots[face.material_index]
        if slot in {"MI_CopioneSx","MI_CopioneDx","MI_NoceLeggio","MI_PelleLeggio"}:
            n = face.normal
            axis = max(range(3),key=lambda j: abs((n.x,n.y*C+n.z*S,-n.y*S+n.z*C)[j]))
            for i in face.loop_indices:
                p = data.vertices[data.loops[i].vertex_index].co
                x,y,z = p.x*100,p.y*100,p.z*100-AXLE_HEIGHT
                v,w = y*C+z*S,z*C-y*S
                if slot.startswith("MI_Copione"):
                    # Mezzo atlante a foglio, nel sistema solidale alla cerniera.
                    side = 1 if slot.endswith("Dx") else -1
                    u = max(.001,min(.999,(x-side*11)/21+.5))
                    uv[i].uv = (.5*u+(.5 if side>0 else 0),.5+(v+3.2)/29.7)
                elif name in {"SM_BaseLeggio","SM_SteloLeggio"}:
                    uv[i].uv = (.5+x/65,.5+((z+17)%48-24)/50)
                else:
                    a,b = ((v,w),(x,w),(x,v))[axis]
                    uv[i].uv = ((a/20,b/20) if slot=="MI_PelleLeggio" else (.5+a/64,.5+b/46))
        elif slot in SURFACES:
            for i in face.loop_indices:
                uv[i].uv *= 5.
    return obj


def export_lectern(script, build):
    from banco_ottico import generate

    def assemble(name, fabric_folder):
        generate(fabric_folder, name in {"SM_Leggio","SM_Fogli"})
        return build(name)

    export_model(script, assemble, with_textures=True)
