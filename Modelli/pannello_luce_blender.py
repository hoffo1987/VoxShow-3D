"""Pannello di studio. Scena autonoma, collaudo dei componenti e fotografie in Cycles."""
import math
from pathlib import Path
import sys
import bpy
from mathutils import Matrix

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from pannello_luce import BODY,DIAL,AXIS,LEGENDS,LENS,GOLD,DARK,WOOD,TEAL,plate,Control,build
import nicchia_blender as studio
from nicchia import FELT
from banco_ottico import walnut,metal
from finiture_nicchia import felt

OUT=HERE.parent/"Saved"/"074"
AMBER=(1.,.376,.125)
ROSE=(1.,.066,.544)
OCEAN=(.011,.437,1.)
JADE=(.04,1.,.662)


def drive(item,key,root,prop,expr,index=None):
    f=item.driver_add(key) if index is None else item.driver_add(key,index)
    var=f.driver.variables.new()
    var.name="val"
    var.targets[0].id=root
    var.targets[0].data_path='["'+prop+'"]'
    f.driver.expression=expr


def enamel(name,col,power=0.):
    mat=bpy.data.materials.new(name)
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*col,1.)
    bs.inputs['Emission Color'].default_value=(*col,1.)
    bs.inputs['Emission Strength'].default_value=power
    bs.inputs['Roughness'].default_value=.31
    return mat


def legend(root,row,text,mat):
    _,d,u,z,h,w=LEGENDS[row]
    data=bpy.data.curves.new(text,"FONT")
    data.body=text
    data.align_x=data.align_y="CENTER"
    data.size=.01*h*(1.17 if row in (1,2) else 1.07)
    data.space_character=1.095 if row not in (1,2) else 1.
    data.extrude=.000045
    data.bevel_depth=.00001
    data.bevel_resolution=1
    data.materials.append(mat)
    ob=bpy.data.objects.new(text,data)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent=root
    ob.location=(d/100,u/100,z/100)
    ob.rotation_euler=Matrix(((0,0,1),(1,0,0),(0,1,0))).to_euler()
    bpy.context.view_layer.update()
    ob.scale*=min(1,w*.01/ob.dimensions.x)
    return ob


def assembly():
    body=build(BODY)
    knob=build(DIAL)
    for ob in (body,knob):
        studio.check(ob)
    for ob in list(bpy.data.objects):
        if ob.name.startswith("UCX_"):
            bpy.data.objects.remove(ob,do_unlink=True)
    body["Livello"]=5
    body.id_properties_ui("Livello").update(min=1,max=10,description="Intensità in decimi")
    knob.parent=body
    knob.location.z=AXIS*.01
    drive(knob,"rotation_euler",body,"Livello","(165-30*val)*pi/180",0)
    marks=Control()
    plate(marks,LENS,0,0,1.92,.687,-.023,.023,.092,.012,4)
    meter=marks.complete("SM_LetturaLivello")
    meter.parent=body
    meter.location=(.03415,0,-.09484)
    drive(meter,"location",body,"Livello","-.096+.0096*val",1)
    drive(meter,"scale",body,"Livello","val",1)
    screen=enamel("Scritte sul vetro",(.986,.863,.69),1.23)
    keys=enamel("Scritte sui tasti",(.996,.873,.68),.655)
    legend(body,0,LEGENDS[0][0],keys)
    mode=legend(body,1,"Tramonto",screen)
    for j in range(1,11):
        text=legend(body,2,f"{10*j}%",screen)
        for key in ("hide_render","hide_viewport"):
            drive(text,key,body,"Livello",f"val!={j}")
    for i in range(3,len(LEGENDS)):
        legend(body,i,LEGENDS[i][0],keys)
    return body,mode


def wall():
    m=Control()
    plate(m,FELT,0,0,120,112,-4.24,-.24,.6,.23,4)
    for j in range(5):
        x=-19.76-4.9*j
        plate(m,WOOD,x,0,3.98,109,-.30,1.96,.237,.136,4)
    plate(m,WOOD,22.72,0,7.89,103,-.58,4.87,.34,.155,6)
    plate(m,GOLD,19.37,0,.148,101,4.85,4.94,.063,.029,4)
    return m.complete("SM_PareteDelSet")


def finish():
    studio.MAPS=HERE.parent/"Saved"/"Modelli"/"fbx"
    studio.MAPS.mkdir(parents=True,exist_ok=True)
    for name,make in (("NoceLeggio",walnut),("Officina",metal),("FeltroNicchia",felt)):
        if not all((studio.MAPS/f"T_{name}_{k}.png").exists() for k in ("Ruvido","Rilievo","Tinta")):
            make(studio.MAPS)
    studio.finishes()
    for slot in (DARK,TEAL,GOLD):
        bs=bpy.data.materials[slot].node_tree.nodes.get('Principled BSDF')
        bs.inputs["Coat Weight"].default_value=.27 if slot==TEAL else .11
        bs.inputs["Coat Roughness"].default_value=.22
    return bpy.data.materials[LENS].node_tree.nodes.get("Principled BSDF")


def run(args):
    OUT.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    body,mode=assembly()
    stage=wall()
    light=finish()
    scene=bpy.context.scene
    cam=studio.setup(scene,args)
    scene.world=bpy.data.worlds.new("Penombra")
    scene.world.color=(.045,.061,.092)
    scene.unit_settings.system="METRIC"
    scene.render.resolution_percentage=100
    scene.render.image_settings.color_mode="RGB"
    scene.render.image_settings.color_depth="8"
    scene.cycles.samples=6 if "prova" in args else 32
    scene.cycles.max_bounces=5
    scene.cycles.adaptive_threshold=.027
    scene.view_settings.exposure=-.88
    a=studio.area
    key=a("Luce del soffitto",(.34,-.383,.474),6.2,.36,.15,(1.,.786,.549),(0,0,.087))
    a("Riga sul tornio",(.18,.296,.14),2.29,.047,.622,(1.,.881,.66),(0,0,0))
    a("Luce di regia",(.293,-.315,-.167),2.75,.097,.40,(.436,.69,1.),(0,0,0))
    a("Luce radente",(.079,-.4,.016),1.37,.057,.379,(1.,.49,.253),(0,0,0))
    a("Retro",(-.368,.061,.254),5.24,.38,.32,(.95,.824,.671),(0,0,0))
    scene.render.film_transparent=False
    bpy.context.preferences.filepaths.save_version=0

    def pose(eye,aim,lens,size,level,col):
        body["Livello"]=level
        body.update_tag()
        mode.data.body="Tramonto" if col==AMBER else "Personale"
        light.inputs["Emission Color"].default_value=(*col,1.)
        light.inputs["Emission Strength"].default_value=2.85
        cam.location=eye
        studio.aim(cam,aim)
        cam.data.lens=lens
        scene.render.resolution_x,scene.render.resolution_y=size
        scene.frame_set(1)
        bpy.context.view_layer.update()
        assert abs(knob.rotation_euler.x-math.radians(165-30*level))<.0001

    knob=bpy.data.objects[DIAL]
    front=((.91,-.304,.164),(.037,0,0),67,(1440,1800),5,AMBER)
    pose(*front)
    bpy.ops.file.pack_all()
    for view in bpy.context.screen.areas:
        if view.type=="VIEW_3D":
            view.spaces.active.region_3d.view_perspective="CAMERA"
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"pannello.blend"))
    shots={"01-noce":front,
           "02-ghiera":((.217,.264,.098),(.051,.007,.001),77,(1920,1280),7,OCEAN),
           "03-scala":((.361,-.087,.122),(.042,0,-.002),66,(1616,1296),3,JADE),
           "04-tasti":((.328,.088,-.237),(.038,0,-.129),50,(1760,1144),8,ROSE),
           "05-frontale":((.924,0,0),(.033,0,0),72,(1440,1800),10,OCEAN),
           "06-retro":((-.834,-.345,.137),(.028,0,0),63,(1224,1512),5,AMBER)}
    for name,config in shots.items():
        if "prova" in args and name not in ("01-noce","02-ghiera"): continue
        if "solo" in args and name not in args: continue
        stage.hide_render=name=="06-retro"
        pose(*config)
        scene.render.resolution_percentage=55 if "prova" in args else 100
        scene.render.filepath=str(OUT/(name+".png"))
        bpy.ops.render.render(write_still=True)
        print("FOTO",name,flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/"pannello.blend"))
    assert all(im.packed_file for im in bpy.data.images if im.source=="FILE" and im.filepath)
    print("PANNELLO OK",flush=True)


if __name__=="__main__":
    run(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
