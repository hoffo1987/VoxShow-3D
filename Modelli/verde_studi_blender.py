"""Tavole botaniche. Blender via MCP. runpy.run_path con init_globals={"options":["mappe"]}."""
import sys
import json
from pathlib import Path
from math import radians
import bpy
import bmesh
from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Modelli'))
from chiome import OWN_POTS,SPECIES,build
from vaso import glaze_atlas
from foto_botanica import finish, point, stage, softbox

OUT = ROOT/'Saved'/'075'
MAPS = ROOT/'Saved'/'Modelli'/'fbx'
args = globals().get('options', [])
quick = 'prova' in args
OUT.mkdir(exist_ok=True,parents=True)
MAPS.mkdir(exist_ok=True,parents=True)
if any(name in bpy.data.materials for name in ['MI_Foglia','MI_Ceramica','MI_Gres',*('MI_'+k for k in SPECIES)]):
    raise RuntimeError("Usa una sessione libera dai materiali delle piante")
bpy.ops.scene.new(type='EMPTY')
scene = bpy.context.scene
scene.name = 'VoxShow · Verde degli studi'
scene.render.engine = 'CYCLES'
scene.cycles.samples = 7 if quick else 36
scene.cycles.use_denoising = True
scene.cycles.adaptive_threshold = .021
scene.cycles.max_bounces = 6
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.resolution_percentage = 48 if quick else 100
scene.render.use_persistent_data = False
scene.render.film_transparent = False
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.world = bpy.data.worlds.new("Luce diffusa")
scene.world.color = (.095,.12,.14)
prefs = bpy.context.preferences.addons["cycles"].preferences
if any(d.use and d.type==prefs.compute_device_type for d in prefs.devices):
    scene.cycles.device = "GPU"


def specimen(key):
    # comune.material si aspetta i nomi originali dei nodi, anche con Blender in italiano.
    view = bpy.context.preferences.view
    localize = view.use_translate_new_dataname
    try:
        view.use_translate_new_dataname = False
        obj = build('SM_Pianta'+key,MAPS if 'mappe' in args or not (MAPS/f'T_{key}_Tinta.png').exists()
                    or (key in OWN_POTS and not (MAPS/f'T_Gres{key}_Tinta.png').exists()) else None)
    finally:
        view.use_translate_new_dataname = localize
    if not (MAPS/'T_Gres_Tinta.png').exists():
        glaze_atlas(MAPS)
    data = obj.data
    # Riporta il modello nel verso di lavoro, prima della conversione per FBX.
    data.transform(Matrix.Diagonal((1,-1,1,1)))
    data.flip_normals()
    data.update()
    for part in list(scene.objects):
        if part.name.startswith(f'UCX_SM_Pianta{key}_'):
            bpy.data.objects.remove(part,do_unlink=True)
    for slot in obj.material_slots:
        mat = slot.material
        if mat.name.startswith('MI_Gres.'):
            slot.material = bpy.data.materials['MI_Gres']
        else:
            finish(mat,mat.name[3:],MAPS)
    bm = bmesh.new()
    bm.from_mesh(data)
    broken = sum(not e.is_manifold for e in bm.edges)
    seams = sum(not e.is_contiguous for e in bm.edges)
    bm.free()
    height = max(v.co.z for v in data.vertices)
    radius = max(v.co.xy.length for v in data.vertices)
    data.calc_loop_triangles()
    report = dict(nome=key,triangoli=len(data.loop_triangles),altezza=round(height*100,2),
                  raggio=round(radius*100,2),bordi_aperti=broken,orientamento=seams)
    print(report,flush=True)
    (OUT/(key+'.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
    return obj


def photo(name,pos,target,lens,size,save=False):
    cam.location = pos
    cam.data.lens = lens
    point(cam,target)
    scene.render.resolution_x,scene.render.resolution_y = size
    scene.render.filepath = str(OUT/(name+'.png'))
    bpy.context.view_layer.update()
    if save:
        for obj in seen:
            for mat in obj.data.materials:
                for n in mat.node_tree.nodes:
                    if n.type=='TEX_IMAGE' and not n.image.packed_file:
                        n.image.pack()
        bpy.data.libraries.write(str(OUT/'Verde-studi.blend'),{scene},fake_user=True,compress=True)
    bpy.ops.render.render(write_still=True,scene=scene.name)


lights = stage(scene)
cam = bpy.data.objects.new('Obiettivo',bpy.data.cameras.new('Obiettivo'))
scene.collection.objects.link(cam)
scene.camera = cam
seen = []
keys = [k for k in SPECIES if k in args] or list(SPECIES)

def session():
    for key in keys:
        plant = specimen(key)
        seen.append(plant)
        bpy.context.view_layer.update()
        h = plant.dimensions.z
        span = max(1.17*h,1.43*plant.dimensions.x)
        yield key
        photo(key,(.19,-span*2.08,.96+.23*h),(0,0,h*.50),74,(1280,1600))
        yield key+' intera'
        if not quick:
            photo(key+'-foglia',(.29,-1.13,h*.81+.18),(0,-.08,h*.67),81,(1440,1080))
            yield key+' dettaglio'
            photo(key+'-gres',(-.19,-.87,.69),(0,-.008,.245),58,(1200,1200))
            yield key+' vaso'
        plant.hide_render=True
        plant.hide_viewport=True

    pos = ((-.59,-.23,0),(.32,-.16,0),(-1.43,.21,0),(1.39,.19,0))
    for index,obj in enumerate(seen):
        obj.hide_render=False
        obj.hide_viewport=False
        obj.location=pos[index] if len(seen)==4 else (0,0,0)
    if len(seen)==4:
        # Ridurre il controluce sulle lamine cerose per la foto di gruppo.
        for light,power in zip(lights,(245,142,124,46)):
            light.data.energy = power
        for key,obj in zip(keys,seen):
            obj.rotation_euler.z = radians({'Ficus':14,'Monstera':-18}.get(key,0))
        softbox(scene,'Luce laterale',(-3.1,-.8,2.25),(-1.45,.2,1.1),125,1.55,(1.,.9,.78))
        photo('Quattro-specie-finale',(0,-7.12,1.53),(0,0,.85),61,(2360,1328),not quick)
        yield 'Quattro specie'


def start():
    import traceback
    progress = OUT/'mcp.log'
    progress.write_text(scene.name+' · '+scene.cycles.device+'\n',encoding='utf-8')
    steps = session()

    def advance():
        if bpy.context.scene != scene:
            return 1.
        with progress.open('a',encoding='utf-8') as log:
            try:
                log.write(next(steps)+'\n')
                return .6
            except StopIteration:
                log.write("Fine\n")
            except Exception:
                log.write(traceback.format_exc())
            return None

    bpy.app.timers.register(advance,first_interval=.6)


start()
