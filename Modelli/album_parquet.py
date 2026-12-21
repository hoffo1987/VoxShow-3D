"""Tavole Cycles incorporate nella galleria del parquet e degli studi."""
from pathlib import Path
import sys
import bpy

if not bpy.app.background:
    raise RuntimeError("Usare Blender in background")
out=Path(__file__).resolve().parents[1]/"Saved"/"068"
mode=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []

if __name__=="__main__":
    views=[
        ('sala','La sala','Parquet e pareti 069 nella zona del divano.'),
        ('sera','Luce della piantana','Luce calda in registrazione.'),
        ('pavimento','Di scorcio','A ridosso del tappeto.'),
        ('parquet','Il rovere','Luce radente sulla superficie.'),
        ('pianta','Intero pavimento','Le trentanove file, dal fondo della regia alla soglia.'),
        ('posa','I corsi','Sfalsamento e variazione fra i tagli.'),
        ('olio','Spazzolatura','Il riflesso si perde lungo la fibra.'),
        ('vena','La fiammatura','Lettura del taglio tangenziale.'),
        ('nodi','Un nodo','Stuccatura e fasci deviati.'),
        ('biselli','Il bisello','Raccordo continuo su tutti i bordi.'),
        ('campioni','Tre doghe','Tre pezzi estratti dal pavimento.'),
        ('incastro','Linguetta e canale','Accoppiamento fra corsi.'),
        ('sezione','Tre strati','Due cartelle di rovere su anima di conifera.'),
        ('tappeto','Il tappeto','Dove si appoggiano le frange.'),
        ('angolo','La strelitzia','Chiusura fra due tratti di zoccolo.'),
        ('zoccolo','Battiscopa','Il taglio di fine posa resta coperto.'),
        ('piede','Fine della corsa','Il puntale in ottone al piede della spalla.'),
        ('incontro','A porta chiusa','La soglia è nascosta sotto il battente.'),
        ('giunto','A porta aperta','Il traverso in rovere e i due profili a filo.'),
        ('profilo','Ottone','La fascia elastica fra i due angolari.'),
        ('passaggio','Dal corridoio','Entrando in sala.')
    ]
    if 'solo' in mode:
        views=views[3:13]
    gallery=next((Path(a) for a in mode if a.endswith('galleria.blend')),out/'nessuna')
    book=out/('studio.blend' if gallery.is_file() else 'galleria.blend')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.name='Parquet  •  068'
    images=[]
    for index,(stem,title,caption) in enumerate(views,1):
        image=bpy.data.images.load(str(out/(stem+'.png')))
        image.name=f"{index:02}   {title}"
        image.use_fake_user=True
        image["Descrizione"]=caption
        image.pack()
        if not image.packed_file:
            raise ValueError(stem)
        images.append(image)
    if gallery.is_file():
        with bpy.data.libraries.load(str(gallery),link=False) as (source,dest):
            dest.images=sorted(k for k in source.images if k[0].isdigit())
        if not dest.images:
            raise ValueError('Nessuna tavola numerata nella galleria delle pareti')
        for im in dest.images:
            title=im.name[2:].strip()
            im.name=f"{len(images)+1:02d}   Pareti  ·  {title}"
            im.use_fake_user=True
            assert im.packed_file
            images.append(im)
            views.append(('',title,''))
    print("Tavole incorporate",len(images),flush=True)
    ws=bpy.context.window.workspace
    ws.name="Studio 01  •  Cycles"
    for screen in ws.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.type='IMAGE_EDITOR'
                space=area.spaces.active
                space.image=images[0]
                space.mode='VIEW'
                space.show_region_ui=False
                space.show_region_toolbar=False
                try:
                    region=next(r for r in area.regions if r.type=='WINDOW')
                    with bpy.context.temp_override(area=area,region=region):
                        bpy.ops.image.view_all(fit_view=True)
                except RuntimeError as err:
                    print(err)
            elif area.type=='OUTLINER':
                area.spaces.active.display_mode='LIBRARIES'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(book))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.open_mainfile(filepath=str(book),load_ui=True)
    print([(a.type,a.spaces.active.image.name) for a in bpy.context.screen.areas if a.type=="IMAGE_EDITOR"],flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.temp_data() as data:
        with data.libraries.load(str(book),link=False) as (source,dest):
            dest.images=[k for k in source.images if k[0].isdigit()]
        assert len(dest.images)==len(views) and all(im.packed_file for im in dest.images)
        print("Rilette",len(dest.images),"immagini dalla libreria",flush=True)
