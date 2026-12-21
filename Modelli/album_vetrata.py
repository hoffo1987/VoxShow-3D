"""Tavole Cycles incorporate nella galleria della vetrata e dei due modelli."""
from pathlib import Path
import sys
import bpy

if not bpy.app.background:
    raise RuntimeError("Usare Blender in background")
out=Path(__file__).resolve().parents[1]/"Saved"/"066"
mode=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []

if __name__=="__main__":
    views=[
        ('regia','Dalla sala','Parete divisoria, arredi già realizzati e riflesso della tenda.'),
        ('sera','Di sera','Accenti a luce calda e riempimento azzurro sulla lastra.'),
        ('visione','Vista centrale','Passaggi aperti a destra e sinistra.'),
        ('incontro','In diagonale','Il leggio e il fonico.'),
        ('oltre','Raggiungere il banco','A quota degli occhi, davanti al leggio.'),
        ('riflessi','Incidenza radente','Sovrapposizione di luce riflessa e trasmessa.'),
        ('dalbanco','Il controcampo','Dalla postazione, con gli oggetti della sala.'),
        ('vetrata','Il divisorio','Larghezza massima 452 cm alle estremità del davanzale.'),
        ('prospetto','Dalla sala','Due fogli di impiallacciatura aperti a libro.'),
        ('fonico','Dal retro','I sei pannelli rivestiti sul lato del banco.'),
        ('angolo','Montante','Giunzioni a 45 gradi e bordo del piano.'),
        ('neoprene','Labbro di tenuta','Due sedi elastiche per lastra e pressore.'),
        ('tegolo','In alto','La luce e il giunto sotto la fascia.'),
        ('scritta','La dicitura','Il numero rimane variabile.'),
        ('filetto','Vite del cartiglio','Smalto petrolio e filo di ottone.'),
        ('appoggio','Risvolto','La luce verticale attraversa la cornice.'),
        ('piede','Attacco a terra','Piastra, isolante e terminale di ottone.'),
        ('canale','Lente opale','Fianchi del canale e tappo avvitato.'),
        ('coppia','A libro','Continuità del disegno fra le due specchiature.'),
        ('intarsio','Fresatura','Listelli di noce a lunghezza decrescente.'),
        ('fibra','Tessuto','Pannelli e profilo riportato.'),
        ('strati','Il montaggio','Separazione delle cornici lungo la normale al vetro.'),
        ('esploso','Il pacchetto','La stessa geometria del modello, separata per lo scatto.'),
        ('serraggio','Fermavetro','La sezione del coprifilo e la guarnizione.'),
        ('costa','Vetro','Lastra di 14 mm a filo molato.')
    ]
    for stem,title in [('dialogo','Attraverso la regia'),('soglia','Verso il corridoio')]:
        if (out/(stem+'.png')).is_file():
            views.insert(1,(stem,title,'Vista con la porta dello studio 067.'))
    gallery=next((Path(a) for a in mode if a.endswith('galleria.blend')),out/'nessuna')
    book=out/('studio.blend' if gallery.is_file() else 'galleria.blend')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.name='Vetrata  •  066'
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
        for im in dest.images:
            title=im.name[2:].strip()
            im.name=f"{len(images)+1:02d}   Porta  ·  {title}"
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
