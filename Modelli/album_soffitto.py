"""Tavole Cycles incorporate nella galleria del soffitto e della nicchia."""
from pathlib import Path
import sys
import bpy

if not bpy.app.background:
    raise RuntimeError("Usare Blender in background")
out=Path(__file__).resolve().parents[1]/"Saved"/"070"
mode=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []

if __name__=="__main__":
    views=[
        ('lavanda','Lavanda','Dal lato della regia.'),
        ('laguna','Laguna','Stessa inquadratura e luce perimetrale verde.'),
        ('tramonto','Tramonto','La cornice si scalda sul noce.'),
        ('nicchia','Sala 01','La nicchia numerata fra i due diffusori.'),
        ('verticale','Fra le due luci','Il colore della barra segue la cornice.'),
        ('salotto','Il divano','La finestra, la porta e il telo.'),
        ('accensione','Ingresso','Raccordo con la spia di registrazione.'),
        ('soffitto_sala','Sopra la sala','Isole sospese e bordo luminoso.'),
        ('pattino','Il faro','Innesto del 061 nel binario.'),
        ('attacchi','Sotto la lastra','Rosone e distanziale.'),
        ('sospensione','Fascia tecnica','Distanza fra isole e binari.'),
        ('soffitto','Soffitto','Le due file di fari prima della posa.'),
        ('pianta','Dal basso','Campi, raccordi e attacchi delle sospensioni.'),
        ('taglio','Lavanda sul gesso','Raccordo fra i correnti.'),
        ('gola','Luce indiretta','Rimbalzo sulla lastra.'),
        ('angolo','Ad angolo','Incontro delle due sezioni in noce.'),
        ('radente','Tramonto sul noce','Battuta e filetto in ottone.'),
        ('fori','Il bordo','Foratura tonda e gesso verniciato.'),
        ('binario','Testata di alimentazione','Fissaggi e asole della testata.'),
        ('contatti','Conduttori','Isolatori e contatti nel binario.'),
        ('spenta','A luce spenta','Il bianco opale nel profilo.'),
        ('aperta','Luce aperta','Il coperchio è sfilato verso il basso.'),
        ('nastro','Sotto il diffusore','Piazzole e componenti del modulo ispezionabile.')
    ]
    if 'solo' in mode:
        views=views[11:]
    gallery=next((Path(a) for a in mode if a.endswith('galleria.blend')),out/'nessuna')
    book=out/('studio.blend' if gallery.is_file() else 'galleria.blend')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.name='Parquet  •  070'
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
            raise ValueError('Nessuna tavola numerata nella galleria della nicchia')
        for im in dest.images:
            title=im.name[2:].strip()
            im.name=f"{len(images)+1:02d}   Nicchia  ·  {title}"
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
