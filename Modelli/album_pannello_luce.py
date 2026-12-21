"""Rilettura degli FBX usati da Unreal e raccolta dei sei scatti del regolatore."""
from pathlib import Path
import sys
import bpy

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from pannello_luce import BODY,DIAL,build
from pannello_luce_blender import OUT


def verify(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj=build(name)
    bpy.context.view_layer.update()
    slots={slot.name for slot in obj.data.materials}
    size=obj.dimensions.copy()
    count=len(obj.data.loop_triangles)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path=HERE.parent/"Saved"/"Modelli"/"fbx"/(name+".fbx")
    bpy.ops.wm.fbx_import(filepath=str(path))
    obj=bpy.data.objects[name]
    assert len(obj.data.uv_layers)>0 and obj.location.length<.000001
    assert {m.name for m in obj.data.materials}==slots
    assert len(obj.data.loop_triangles)==count and (obj.dimensions-size).length<.0001
    shapes=[m for m in bpy.data.objects if m.name.startswith("UCX_"+name)]
    assert len(shapes)==1 and len(bpy.data.objects)==2
    assert len(shapes[0].data.vertices)==8
    print(name,count,len(slots),[round(v*100,3) for v in size],flush=True)


def gallery():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    images=[]
    for path in sorted(OUT.glob("0[1-6]-*.png")):
        img=bpy.data.images.load(str(path))
        img.name=path.stem
        img.use_fake_user=True
        img.pack()
        images.append(img)
    assert len(images)==6
    bpy.context.scene.name="Pannello della luce"
    ws=bpy.context.window.workspace
    ws.name="Regolatore · Cycles"
    for screen in ws.screens:
        for area in screen.areas:
            if area.type!="VIEW_3D":
                continue
            area.type="IMAGE_EDITOR"
            space=area.spaces.active
            space.image=images[0]
            space.mode="VIEW"
            space.show_region_ui=False
            space.show_region_toolbar=False
            region=next(r for r in area.regions if r.type=="WINDOW")
            with bpy.context.temp_override(area=area,region=region):
                bpy.ops.image.view_all(fit_view=True)
    path=str(OUT/"galleria.blend")
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path)
    assert sum(1 for i in bpy.data.images if i.packed_file)==6
    print("GALLERIA OK",flush=True)


if __name__=="__main__":
    if not bpy.app.background:
        raise RuntimeError("Usare Blender in background")
    for item in (BODY,DIAL):
        verify(item)
    gallery()
