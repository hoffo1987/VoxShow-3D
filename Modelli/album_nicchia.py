"""Solo fotografia. Il riferimento del modello è quello della sala di registrazione."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from nicchia_blender import OUT, AT, BODY, DIGITS, aim, area, choose

VIEWS = [
    ("nicchia","La prima sala",1,(272,-104,21),(5,0,0),54,1276,1520),
    ("otto","Le otto sale",1,(631,0,0),(7,0,0),42,1936,1302),
    ("profilo","Bordo delle cifre",8,(53,-43,32),(8.44,-5,13),54,1360,964),
    ("capitali","Sala prove",3,(87,58,-25),(8.11,4,-33),36,1600,751),
    ("mitra","Incastro in alto",5,(44,80,81),(7.22,51.58,70.78),56,1300,1064),
    ("luce","Barra e terminale",6,(28,25,-40),(8.76,37.34,-47),67,1306,976),
    ("retro","Supporti e cablaggio",2,(-261,104,27),(3,0,0),52,1200,1480),
    ("piastra","Pannello di servizio",7,(-103,-42,-27),(3,0,-17.5),39,1240,996),
]


def wall(args):
    if "solo" in args:
        return None
    source = HERE.parents[2]/"muri069"/HERE.parent.name/"Saved"/"069"/"pareti.blend"
    if "pareti" in args:
        source = (HERE.parent/args[args.index("pareti")+1]).resolve()
    with bpy.data.libraries.load(str(source),link=False) as (src,dst):
        dst.objects = ["SM_ParetiStudio"]
    obj = dst.objects[0]
    bpy.context.scene.collection.objects.link(obj)
    return obj


def grid(scene):
    group = bpy.data.collections.new("Otto esemplari")
    scene.collection.children.link(group)
    for i,name in enumerate(DIGITS):
        at = Vector(AT)+Vector((0,(i%4-1.5)*1.219,(.5-i//4)*1.61))
        for key in (BODY,name):
            obj = bpy.data.objects.new(key+" in tavola",bpy.data.objects[key].data)
            group.objects.link(obj)
            obj.location = at
    group.hide_viewport = True
    return group


def shots(args):
    bpy.ops.wm.open_mainfile(filepath=str(OUT/"nicchia.blend"),load_ui=False)
    scene = bpy.context.scene
    scene.render.use_persistent_data = True
    scene.world.color = (.047,.056,.067)
    cam = scene.camera
    root = bpy.data.objects[BODY]
    panel = wall(args)
    layout = grid(scene)
    scene.view_settings.exposure = -.16
    if "hip" in args:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        try:
            prefs.compute_device_type = "HIP"
            prefs.refresh_devices()
            if any(d.type=="HIP" for d in prefs.devices):
                for device in prefs.devices:
                    device.use = device.type=="HIP"
                scene.cycles.device = "GPU"
                print("Calcolo",[(d.type,d.name) for d in prefs.devices if d.use],flush=True)
        except (ValueError,TypeError,RuntimeError) as err:
            print(err)
    back = area("Controcampo",(-5.892,1.278,2.532),146,1.95,1.98,(1.,.844,.761),AT)
    fill = area("Riflettore",(-5.329,-.796,.979),44,.627,1.39,(.679,.803,1.),AT)
    wash = area("Risalto",(-4.113,-.84,2.506),18,.611,.497,(1.,.681,.402),(-4.3,0.,1.31))
    top = area("Bagno di luce",(-4.2884,0.,2.34),1.643,.914,.005,(1.,.667,.427),(-4.3,0.,1.834))
    broad = area("Tavola",(-.49,0.,1.76),680,6.311,4.614,(1.,.944,.854),AT)
    draft = "provini" in args
    target = OUT/"Provini" if draft else OUT
    target.mkdir(exist_ok=True,parents=True)
    for name,title,n,eye,at,lens,width,height in VIEWS:
        saving = name=="nicchia" and ("tutte" in args or "scena" in args)
        if not (saving or "tutte" in args or name in args):
            continue
        root["Luce"] = {"profilo":2,"luce":1,"capitali":2}.get(name,0)
        choose(root,n)
        cam.location = Vector(AT)+Vector(eye)/100
        cam.data.lens = lens
        aim(cam,Vector(AT)+Vector(at)/100)
        table = name=="otto"
        reverse = eye[0]<0
        if panel:
            panel.hide_render = reverse or table
        for item in (back,fill):
            item.hide_render = not reverse
        for item in (wash,top):
            item.hide_render = reverse or table
        layout.hide_render = not table
        broad.hide_render = not table
        for key in ("Pannello","Riflesso"):
            bpy.data.objects[key].hide_render = table or reverse
        root.hide_render = table
        if table:
            # La cifra centrale è già compresa nella tavola.
            bpy.data.objects[DIGITS[0]].location.z = -9.
        else:
            bpy.data.objects[DIGITS[0]].location.z = 0.
        scene.cycles.samples = 4 if draft else 16
        scene.render.resolution_percentage = 35 if draft else 100
        scene.render.resolution_x = width
        scene.render.resolution_y = height
        scene.render.filepath = str(target/(name+".png"))
        bpy.context.view_layer.update()
        if saving and not draft:
            bpy.context.preferences.filepaths.save_version = 0
            bpy.ops.file.pack_all()
            bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"studio.blend"))
        if "tutte" in args or name in args:
            bpy.ops.render.render(write_still=True)
    if not draft and ("tutte" in args or "scena" in args):
        bpy.ops.wm.open_mainfile(filepath=str(OUT/"studio.blend"),load_ui=False)
        files = [im for im in bpy.data.images if im.source=="FILE" and im.users]
        assert all(im.packed_file for im in files)
        print("Mappe incorporate nel set",len(files),flush=True)


def gallery():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    images = []
    for i,(name,title,*_) in enumerate(VIEWS,1):
        item = bpy.data.images.load(str(OUT/(name+".png")))
        item.name = f"{i:02}   {title}"
        item.use_fake_user = True
        item.pack()
        images.append(item)
    bpy.context.scene.name = "Nicchia · 071"
    ws = bpy.context.window.workspace
    ws.name = "Nicchia · Render Cycles"
    for screen in ws.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.type = "IMAGE_EDITOR"
                space = area.spaces.active
                space.image = images[0]
                space.mode = "VIEW"
                space.show_region_ui = False
                space.show_region_toolbar = False
                try:
                    region = next(r for r in area.regions if r.type=="WINDOW")
                    with bpy.context.temp_override(area=area,region=region):
                        bpy.ops.image.view_all(fit_view=True)
                except RuntimeError as err:
                    print(err)
            elif area.type=="OUTLINER":
                area.spaces.active.display_mode = "LIBRARIES"
    bpy.context.preferences.filepaths.save_version = 0
    path = str(OUT/"galleria.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path,load_ui=True)
    assert any(a.type=="IMAGE_EDITOR" and a.spaces.active.image for a in bpy.context.screen.areas)
    items = [im for im in bpy.data.images if im.name[0].isdigit()]
    assert len(items)==len(VIEWS) and all(im.packed_file for im in items)
    print("Viste incorporate",len(items))


if __name__=="__main__":
    if not bpy.app.background:
        raise RuntimeError("Usare Blender in background")
    bpy.context.preferences.filepaths.save_version = 0
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["tutte"]
    if set(args)-{"hip","galleria"}:
        shots(args)
    if "galleria" in args or ("tutte" in args and "provini" not in args):
        gallery()
