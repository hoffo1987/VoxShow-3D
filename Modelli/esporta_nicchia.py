"""Esportazione in un'unica sessione e prova di rilettura dei nove FBX."""

import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from comune import export_model
from nicchia_blender import BODY, DIGITS, MAPS, build
from finiture_nicchia import generate


def export_batch():
    MAPS.mkdir(exist_ok=True,parents=True)
    generate(MAPS,True)
    sys.argv = [sys.argv[0],"--","--esporta",str(MAPS)]
    for name in (BODY,*DIGITS):
        export_model(HERE/"Stanze"/(name+".py"),build)
        obj = bpy.data.objects[name]
        count = len(obj.data.loop_triangles)
        slots = {m.name for m in obj.data.materials}
        box = obj.dimensions.copy()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.wm.fbx_import(filepath=str(MAPS/(name+".fbx")))
        obj = bpy.data.objects[name]
        assert len(obj.data.uv_layers)>0 and obj.location.length<.000001
        assert {m.name for m in obj.data.materials}==slots
        assert len(obj.data.loop_triangles)==count and (obj.dimensions-box).length<.0001
        shapes = [m for m in bpy.data.objects if m.name.startswith("UCX_"+name)]
        assert len(shapes)==int(name==BODY) and len(bpy.data.objects)==1+len(shapes)
        assert all(len(m.data.vertices)==8 for m in shapes)
        print("Verificato",name,count,len(slots),len(shapes),[round(v*100,3) for v in box],flush=True)


if __name__=="__main__":
    if not bpy.app.background:
        raise RuntimeError("Usare Blender in background")
    export_batch()
