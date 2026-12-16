"""Ricontrolla labbra, arcata e lingua sul doppiatore 03 reimportato in Blender."""

import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


def mouth_surfaces(mesh):
    """Selezione per materiale e continuità, indipendente dall'ordine dei vertici FBX."""
    adjacent = {}
    for edge in mesh.edges:
        a, b = edge.vertices
        adjacent.setdefault(a, []).append(b)
        adjacent.setdefault(b, []).append(a)

    def connected(seed):
        found = {seed}
        pending = [seed]
        while pending:
            for other in adjacent[pending.pop()]:
                if other not in found:
                    found.add(other)
                    pending.append(other)
        return found

    # La cavità e la lingua attraversano il piano mediano sotto il naso.
    # Le pupille e le pieghe delle orecchie condividono alcuni materiali.
    def center(slot, exclude):
        index = mesh.materials.find(slot)
        for face in mesh.polygons:
            if face.material_index != index or face.vertices[0] in exclude:
                continue
            x, _, z = face.center
            if abs(x) < 1.2 and 145 < z < 151:
                return face.vertices[0]
        raise ValueError(f"Nessuna superficie centrale per {slot}")

    head = connected(center("MI_Bocca", set()))
    tongue = connected(center("MI_Labbra", head))
    slots = {mesh.materials[f.material_index].name for f in mesh.polygons if f.vertices[0] in head}
    assert {"MI_Pelle", "MI_Labbra", "MI_Bocca", "MI_Avorio"} <= slots, "Arcata o labbra staccate"
    ids = sorted(head | tongue)
    local = {v: i for i, v in enumerate(ids)}
    skin, muscle = [], []
    for tri in mesh.loop_triangles:
        if tri.vertices[0] in local:
            target = skin if tri.vertices[0] in head else muscle
            target.append(tuple(local[i] for i in tri.vertices))
    return ids, skin, muscle


def verify(mesh):
    # _bones_in_centimetres applica la scala anche alle chiavi. Le coordinate
    # locali reimportate sono già in cm, a prescindere dalla scala dell'armatura.
    height = max(v.co.z for v in mesh.vertices) - min(v.co.z for v in mesh.vertices)
    if not 170 < height < 190:
        raise ValueError(f"Altezza locale di SK_Persona inattesa ({height:g}). Attesi circa 180 cm.")
    ids, skin, tongue = mouth_surfaces(mesh)

    def coordinates(key):
        return np.array([key.data[i].co[:] for i in ids])

    keys = mesh.shape_keys.key_blocks
    rest = coordinates(keys[0])
    delta = {key.name: coordinates(key)-rest for key in list(keys)[1:]}
    sounds = ["BoccaAperta", "VisemaE", "VisemaI", "VisemaO", "VisemaU", "VisemaFV", "VisemaMBP"]
    for channel in ("HairFringe", "HairCrest", "HairNape", "HairSide"):
        assert np.max(np.abs(delta.pop(channel))) < .0001, f"{channel} muove anche il volto"
    assert len(delta) == 32 and set(sounds) <= delta.keys()

    # Il bordo di contatto è compreso fra due strisce di vermiglio. Escludere
    # i vertici in comune con la pelle, il palato o i denti e quelli della lingua.
    head = {i for tri in skin for i in tri}
    rim = {ids[i]: i for i in head if abs(rest[i, 0]) < 3.6 and 148 < rest[i, 2] < 151 and rest[i, 1] < -10}
    lip = mesh.materials.find("MI_Labbra")
    for face in mesh.polygons:
        if face.material_index != lip:
            for v in face.vertices:
                rim.pop(v, None)
    pairs = sorted(rim.values(), key=lambda i: (rest[i, 0], rest[i, 2]))
    assert len(pairs) >= 6 and len(pairs) % 2 == 0, "Margini delle labbra incompleti"
    closed = rest+delta["VisemaMBP"]
    gap = closed[pairs[1::2]]-closed[pairs[::2]]
    assert np.all(gap[:, 2] > 0) and np.linalg.norm(gap, axis=1).max() < .015, "Chiusura di M, B e P"

    def check(label, pos):
        points = pos.tolist()
        face = BVHTree.FromPolygons(points, skin, all_triangles=True)
        for i, j in face.overlap(face):
            if i < j and set(skin[i]).isdisjoint(skin[j]):
                raise ValueError(f"{label} — incrocio fra triangoli {i} e {j} sulla testa")
        inner = BVHTree.FromPolygons(points, tongue, all_triangles=True)
        if face.overlap(inner):
            raise ValueError(f"{label} — la lingua attraversa la cavità")

    check("Riposo", rest)
    count = 1
    for name, shift in delta.items():
        for t in (.25, .5, .75, 1):
            check(f"{name} {t}", rest+t*shift)
            count += 1
    for i, name in enumerate(sounds):
        for other in ("Triste_R", "Sorriso_L", "Sorriso_R", "GuanceGonfie", "Zigomo_L", "SguardoSu"):
            check(f"{name} con {other}", rest+.9*delta[name]+.65*delta[other])
            count += 1
        for other in sounds[:i]:
            for t in (.25, .5, .75):
                check(f"{name} verso {other} a {t}", rest+(1-t)*delta[name]+t*delta[other])
                count += 1
    print(f"03 Verificate {count} configurazioni di testa, collo e lingua.")


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Verificare il file con Blender senza finestra")
    default = Path(__file__).resolve().parents[1] / "Saved/Modelli/fbx/SK_Persona.fbx"
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    path = Path(args[0]) if args else default
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path.resolve()))
    verify(bpy.data.objects["SK_Persona"].data)
