"""Materiali generati dal 007. Colori lineari e parametri fisici per slot."""
from pathlib import Path

import unreal as ue

ROOT = "/Game/VoxShow/Materiali"
LIB = ue.MaterialEditingLibrary
ASSETS = ue.EditorAssetLibrary
BOOTH_FINISHES = ("PannoCabina", "FrassinoCabina", "BinarioCabina", "VinileCabina",
                  "LinoleumCabina", "FibraCabina", "LaccaCabina")
# Colore lineare, ruvidità, metallicità, emissione. I parametri sono modificabili per istanza.
SURFACES = {
    "MI_Foglia": ((0.082, 0.37, 0.147), 0.46, 0, 0),
    "MI_Lamina": ((0.035, 0.199, 0.092), 0.5, 0, 0),
    "MI_Germoglio": ((0.236, 0.476, 0.084), 0.438, 0, 0),
    "MI_Stelo": ((0.099, 0.28, 0.058), 0.49, 0, 0),
    "MI_Costa": ((0.283, 0.48, 0.104), 0.49, 0, 0),
    "MI_Sepalo": ((0.96, 0.233, 0.02), 0.42, 0, 0),
    "MI_Indaco": ((0.115, 0.049, 0.46), 0.39, 0, 0),
    "MI_Ceramica": ((0.853, 0.704, 0.492), 0.4, 0, 0),
    "MI_Smalto": ((0.02, 0.178, 0.188), 0.23, 0, 0),
    "MI_Miele": ((0.87, 0.337, 0.044), 0.32, 0, 0),
    "MI_Argilla": ((0.411, 0.118, 0.043), 0.6, 0, 0),
    "MI_Terra": ((0.106, 0.037, 0.012), 0.97, 0, 0),
    "MI_Torba": ((.041, .018, .009), .78, 0, 0),
    "MI_FibraSecca": ((.405, .199, .078), .88, 0, 0),
    "MI_Corteccia": ((0.301, 0.116, 0.032), 0.88, 0, 0),
    "MI_Fono": ((0.052, 0.124, 0.144), 0.87, 0, 0),
    "MI_Cielo": ((0.234, 0.21, 0.184), 0.9, 0, 0),
    "MI_Parquet": ((0.254, 0.111, 0.048), 0.53, 0, 0),
    "MI_Passatoia": ((0.186, 0.161, 0.141), 0.87, 0, 0),
    "MI_Legno": ((.39, .186, .072), .57, 0, 0),
    "MI_Metallo": ((.065, .065, .073), .39, .78, 0),
    "MI_Alluminio": ((.51, .52, .55), .32, .94, 0),
    "MI_Ottone": ((.62, .315, .069), .36, .86, 0),
    "MI_Petrolio": ((.028, .114, .121), .9, 0, 0),
    "MI_Parete": ((.061, .091, .184), .88, 0, 0),
    "MI_Opale": ((.82, .652, .41), .58, 0, .35),
    "MI_GessoStudio": ((.273, .287, .296), .84, 0, 0),
    "MI_GolaStudio": ((.446, .292, 1.), .54, 0, 3.2),
    "MI_LED": ((.446, .292, 1.), .42, 0, 1.8),
    "MI_InOnda": ((.74, .023, .010), .4, 0, 2.4),
    "MI_Schermo": ((.018, .026, .035), .46, 0, 0),
    "MI_Pelle": ((.53, .252, .146), .71, 0, 0),
    "MI_Labbra": ((.393, .131, .076), .62, 0, 0),
    "MI_Bocca": ((.044, .011, .009), .78, 0, 0),
    "MI_Capelli": ((.064, .029, .019), .775, 0, 0),
    "MI_Ocra": ((.463, .219, .046), .91, 0, 0),
    "MI_Avorio": ((.715, .608, .443), .8, 0, 0),
    "MI_Tela": ((.038, .037, .042), .95, 0, 0),
    "MI_Risvolto": ((.103, .096, .105), .89, 0, 0),
    "MI_Toppa": ((.078, .071, .063), .89, 0, 0),
    "MI_Noce": ((.114, .047, .020), .55, 0, 0),
    "MI_Camoscio": ((.30, .161, .076), .9, 0, 0),
    "MI_Suola": ((.105, .062, .045), .83, 0, 0),
}
WEAVE = {"MI_Ocra", "MI_Avorio", "MI_Tela", "MI_Risvolto"}


def instance_name(name, model):
    # Sui due rilievi del bivio l'ocra indica lo smalto ambra, non il panno della seduta.
    if model in {"SM_Caffe", "SM_Pellicola"} and name == "MI_Ocra":
        return "MI_Miele"
    # UV0 della chioma 088. Il terreno, i granuli e il vaso conservano le proprie finiture.
    if model == "SM_Ficus" and name in {
        "MI_Corteccia", "MI_Sepalo", "MI_Stelo", "MI_Foglia", "MI_Lamina", "MI_Germoglio", "MI_Costa"
    }:
        return "MI_FicusIngresso"
    if model == "SM_Cuffie":
        return name+"_Cuffie"
    return name+"_03" if model == "SK_Persona" and name in WEAVE else name


def save(asset):
    if not ASSETS.save_loaded_asset(asset, only_if_is_dirty=False):
        raise RuntimeError(f"salvataggio fallito per {asset.get_name()}")


def get_or_create(name, cls, factory):
    path = f"{ROOT}/{name}"
    if ASSETS.does_asset_exist(path):
        obj = ue.load_asset(path)
    else:
        obj = ue.AssetToolsHelpers.get_asset_tools().create_asset(name, ROOT, cls, factory)
    if not isinstance(obj, cls):
        raise RuntimeError(f"tipo di asset inatteso per {path}")
    return obj


def texture(folder, name, normal):
    task = ue.AssetImportTask()
    for key, value in dict(filename=str(folder/(name+".png")), destination_path=ROOT, destination_name=name,
                           automated=True, save=False, replace_existing=True, replace_existing_settings=True).items():
        task.set_editor_property(key, value)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex = ue.load_asset(f"{ROOT}/{name}")
    if not isinstance(tex, ue.Texture2D) or not task.get_editor_property("imported_object_paths"):
        raise RuntimeError(f"importazione di {name} fallita")
    mode = ue.TextureCompressionSettings
    rough = name.endswith("_Ruvido")
    compression = mode.TC_NORMALMAP if normal else mode.TC_MASKS if rough else mode.TC_DEFAULT
    tex.set_editor_property("compression_settings", compression)
    tex.set_editor_property("srgb", not normal and not rough)
    # Solo i rivestimenti estesi ad alta risoluzione beneficiano delle pagine
    # SVT. Le piccole mappe ripetute restano nel normale streaming delle mip.
    if name.startswith(("T_Passatoia_", "T_Parquet_", "T_Fono_", "T_Cielo_")):
        width, height = tex.blueprint_get_size_x(), tex.blueprint_get_size_y()
        use_svt = (max(width, height) >= 4096 and min(width, height) > 0
                   and not (width & (width-1) or height & (height-1)))
        tex.set_editor_property("virtual_texture_streaming", use_svt)
    if normal:
        tex.set_editor_property("flip_green_channel", False)
    if name.startswith(("T_TestaTasselli_", "T_VenaTasselli_")):
        tex.set_editor_property("virtual_texture_streaming", False)
    if name in {"T_Studio_Stampa", "T_NoceCornice_Tinta", "T_NoceCornice_Rilievo", "T_NoceCornice_Ruvido"}:
        tex.set_editor_property("virtual_texture_streaming", False)
    if name.startswith(("T_Edizione_", "T_NoceCornice_", "T_Studio_Stampa", "T_TestaDoghe_",
                        "T_TestaTasselli_", "T_VenaTasselli_", "T_TargaDiffusore_", "T_PiumaNoce_", "T_RovereStudio_",
                        "T_Plaid_", "T_Tappeto_", "T_Rivista_", "T_Libro_", "T_Copione_", "T_NoceLeggio_",
                        "T_LinoDiffusore_", "T_PiastraDiffusore_", "T_TargaTelo_", "T_TargaSpia_",
                        "T_TarghettaPannello_",
                        "T_Nastro_", "T_Flangia_", "T_Cartellino_",
                        "T_TargaFaro_",
                        "T_MarcaNuvola_",
                        "T_RoverePorta_",
                        "T_Calotta_", "T_Serigrafia_", "T_Quadrante_", "T_Canali_", "T_Ingressi_",
                        "T_Terminale_", "T_Tasti_", "T_Canaletto_", "T_Ascolto_", "T_Acetato_",
                        "T_Catalogo_", "T_Ficus_", "T_FicusIngresso_", "T_GresFicus_", "T_Sansevieria_", "T_GresSansevieria_",
                        "T_Monstera_", "T_GresMonstera_", "T_Palma_", "T_GresPalma_")):
        # Atlanti senza ripetizioni. Non filtrare il bordo opposto nelle mip.
        tex.set_editor_property("address_x", ue.TextureAddress.TA_CLAMP)
        tex.set_editor_property("address_y", ue.TextureAddress.TA_CLAMP)
    save(tex)
    return tex


def _leaf_offset(base, expr, connect, multiply):
    """Spostamento in cm mondo di ogni stelo e della sua lamina. UV0 resta alla tinta."""
    limit = "max_world_position_offset_displacement"
    try:
        base.get_editor_property(limit)
    except Exception:
        ue.log_warning("M_VoxLamina: limite di spostamento Nanite non esposto in Python")
    else:
        base.set_editor_property(limit, 28.)

    def components(index, x, y):
        coords = expr(ue.MaterialExpressionTextureCoordinate, x, y, coordinate_index=index)
        parts = []
        for i in range(2):
            part = expr(ue.MaterialExpressionComponentMask, x+250, y+i*170,
                        r=i == 0, g=i == 1, b=False, a=False)
            connect(coords, part, "")
            parts.append(part)
        return parts

    # UV1 in Unreal contiene il numero dello stelo e il peso della flessione.
    # L'arrotondamento evita che la quantizzazione delle UV muova anche il vicino.
    index, weight = components(1, -3860, 900)
    identity = expr(ue.MaterialExpressionRound, -3380, 900)
    connect(index, identity, "")
    offsets = []
    for leaf in range(1, 19):
        y = 1380 + (leaf-1)*520
        # saturate(1 - abs(ID - numero)) seleziona un solo vettore, zero per ID 0.
        delta = expr(ue.MaterialExpressionSubtract, -3100, y, const_b=float(leaf))
        distance = expr(ue.MaterialExpressionAbs, -2860, y)
        inverse = expr(ue.MaterialExpressionOneMinus, -2640, y)
        mask = expr(ue.MaterialExpressionSaturate, -2440, y)
        connect(identity, delta, "A")
        connect(delta, distance, "")
        connect(distance, inverse, "")
        connect(inverse, mask, "")
        # La stessa selezione alimenta il passaggio colore e quello delle velocità.
        switch = expr(ue.MaterialExpressionPreviousFrameSwitch, -2560, y+175)
        for prefix, pin, dy in (("Leaf", "Current Frame", 110), ("PrevLeaf", "Previous Frame", 305)):
            vector = expr(ue.MaterialExpressionVectorParameter, -3080, y+dy,
                          parameter_name=f"{prefix}{leaf:02d}", default_value=ue.LinearColor(0., 0., 0., 0.))
            connect(vector, switch, pin)
        offsets.append((multiply(switch, mask, y+50, -2180), y+50))

    # Somma ad albero per contenere la profondità del grafo.
    x = -1970
    while len(offsets) > 1:
        pairs = []
        for (left, top), (right, bottom) in zip(offsets[::2], offsets[1::2]):
            y = (top+bottom)//2
            total = expr(ue.MaterialExpressionAdd, x, y)
            connect(left, total, "A")
            connect(right, total, "B")
            pairs.append((total, y))
        offsets = pairs + (offsets[-1:] if len(offsets) % 2 else [])
        x += 205
    motion = multiply(offsets[0][0], weight, 1380, -900)

    # UV2 contiene distanza dalla base e scarto laterale con segno. Il seno
    # si annulla alle due estremità, la costa e lo stelo non si torcono.
    length, side = components(2, -1740, 1740)
    wave = expr(ue.MaterialExpressionSine, -1230, 1740, period=2.)
    connect(length, wave, "")
    edge = multiply(side, wave, 1810, -1010)
    direction = expr(ue.MaterialExpressionConstant3Vector, -960, 1550,
                     constant=ue.LinearColor(.15, -.13, 0., 0.))
    torque = expr(ue.MaterialExpressionDotProduct, -690, 1520)
    connect(motion, torque, "A")
    connect(direction, torque, "B")
    twist = multiply(torque, edge, 1710, -475)
    up = expr(ue.MaterialExpressionConstant3Vector, -510, 1890, constant=ue.LinearColor(0., 0., 1., 0.))
    displacement = expr(ue.MaterialExpressionAdd, -80, 1400)
    connect(motion, displacement, "A")
    connect(multiply(twist, up, 1790, -260), displacement, "B")
    return displacement


def master(name, maps=None, tiling=False):
    base = get_or_create(name, ue.Material, ue.MaterialFactoryNew())
    LIB.delete_all_material_expressions(base)
    for flag in ("used_with_skeletal_mesh", "used_with_morph_targets"):
        base.set_editor_property(flag, True)
    # L'importazione senza renderer non può dedurre gli usi dalle mesh.
    # Salviamoli sul materiale padre anche per le istanze create in gioco.
    # La visita carica anche la fodera dei cuscini degli studi nel passaggio Nanite.
    if name not in ("M_VoxVetro", "M_VoxTessuto"):
        base.set_editor_property("used_with_nanite", True)
    if name in {"M_Vox"+key for key in BOOTH_FINISHES} or name in {
                "M_VoxPiantana", "M_VoxParalume", "M_VoxCiniglia", "M_VoxPlaid",
                "M_VoxTappeto", "M_VoxLana",
                "M_VoxOfficina", "M_VoxNoceLeggio", "M_VoxPelleLeggio", "M_VoxCopione",
                "M_VoxPiumaNoce", "M_VoxRovereStudio", "M_VoxForiStudio",
                "M_VoxEdizione", "M_VoxCartone", "M_VoxNoceCornice",
                "M_VoxTestaTasselli", "M_VoxVenaTasselli", "M_VoxTargaDiffusore",
                "M_VoxTestaDoghe", "M_VoxFeltroCosta", "M_VoxCimosaSala",
                "M_VoxSerigrafia", "M_VoxQuadrante", "M_VoxCalzaRack",
                "M_VoxLinoDiffusore", "M_VoxPiastraDiffusore",
                "M_VoxPelleSedia", "M_VoxTramaTelo", "M_VoxTargaTelo",
                "M_VoxTramaPareti", "M_VoxNocePareti",
                "M_VoxOpalinaSpia", "M_VoxTargaSpia",
                "M_VoxBordoPannello", "M_VoxFibraPannello", "M_VoxTarghettaPannello",
                "M_VoxFeltroNicchia", "M_VoxScrittaNicchia",
                "M_VoxCartellino", "M_VoxFlangia", "M_VoxNastro",
                "M_VoxTargaFaro", "M_VoxTrecciaFaro", "M_VoxGuscioFaro",
                "M_VoxFaldaNuvola", "M_VoxTrecciaNuvola", "M_VoxMarcaNuvola",
                "M_VoxOttonePorta", "M_VoxRoverePorta",
                "M_VoxCanali", "M_VoxIngressi",
                "M_VoxTerminale", "M_VoxTasti", "M_VoxCuoioOttanio",
                "M_VoxCanaletto", "M_VoxAscolto", "M_VoxAcetato",
                "M_VoxCatalogo", "M_VoxTelaArchivio", "M_VoxSughero",
                "M_VoxRadica", "M_VoxFrolla", "M_VoxRivista", "M_VoxLibro",
                "M_VoxSuperficie", "M_VoxSatinato", "M_VoxLegno", "M_VoxPanno", "M_VoxVelluto", "M_VoxDamasco",
                "M_VoxMoquetteCinema", "M_VoxFonoCinema", "M_VoxNoceCinema", "M_VoxSmaltoCinema"}:
        base.set_editor_property("used_with_instanced_static_meshes", True)

    def expr(cls, x, y, **props):
        node = LIB.create_material_expression(base, cls, x, y)
        for key, value in props.items():
            node.set_editor_property(key, value)
        return node

    def link(node, prop):
        if not LIB.connect_material_property(node, "", prop):
            raise RuntimeError(f"collegamento a {prop} fallito per {name}")

    def multiply(left, right, y, x=-275):
        product = expr(ue.MaterialExpressionMultiply, x, y)
        for source, pin in ((left, "A"), (right, "B")):
            if not LIB.connect_material_expressions(source, "", product, pin):
                raise RuntimeError(f"collegamento a {pin} fallito per {name}")
        return product

    def connect(source, target, pin, output=""):
        if not LIB.connect_material_expressions(source, output, target, pin):
            raise RuntimeError(f"manca {pin} in {name}")

    def coordinates():
        # Le scatole della pianta hanno facce assiali di misure diverse. Unità in cm,
        # origine comune anche quando una porta o un vetro dividono la stessa parete.
        size = {"M_VoxFono": 160., "M_VoxCielo": 120., "M_VoxPassatoia": 400., "M_VoxParquet": 320.}.get(name)
        if not size:
            return expr(ue.MaterialExpressionTextureCoordinate, -1540, -180)
        unit = 1. / size
        axes = ((unit, unit, 0.), (0., 0., -unit)) if name == "M_VoxFono" else (
            (unit, 0., 0.), (0., -unit, 0.))
        position = expr(ue.MaterialExpressionWorldPosition, -2340, -460)
        uv = expr(ue.MaterialExpressionAppendVector, -1540, -180)
        for axis, pin, y in zip(axes, ("A", "B"), (-300, -70)):
            vector = expr(ue.MaterialExpressionConstant3Vector, -2150, y, constant=ue.LinearColor(*axis, 1.))
            dot = expr(ue.MaterialExpressionDotProduct, -1810, y)
            connect(position, dot, "A")
            connect(vector, dot, "B")
            connect(dot, uv, pin)
        return uv

    prop = ue.MaterialProperty
    default_tint = (.082, .154, .19) if name == "M_VoxVetro" else (1., 1., 1.)
    tint = expr(ue.MaterialExpressionVectorParameter, -820, -450, parameter_name="Tint",
                default_value=ue.LinearColor(*default_tint, 1.))
    if name in {"M_VoxFotogramma", "M_VoxRegia", "M_VoxStampa"}:
        color = expr(ue.MaterialExpressionTextureSample, -820, -175, texture=maps[0],
                     sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_COLOR)
        if name == "M_VoxStampa":
            link(multiply(tint, color, -160), prop.MP_BASE_COLOR)
        else:
            link(multiply(tint, color, -160), prop.MP_EMISSIVE_COLOR)
            link(expr(ue.MaterialExpressionConstant, -520, -420, r=.009), prop.MP_BASE_COLOR)
    elif name == "M_VoxVetro":
        base.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT)
        base.set_editor_property("translucency_lighting_mode", ue.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        link(tint, prop.MP_BASE_COLOR)
        edge = expr(ue.MaterialExpressionFresnel, -775, -190, exponent=3., base_reflect_fraction=.094)
        link(edge, prop.MP_OPACITY)
    elif maps:
        def sampler(index, kind):
            prefix = "SAMPLERTYPE_VIRTUAL_" if maps[index].get_editor_property("virtual_texture_streaming") else "SAMPLERTYPE_"
            return getattr(ue.MaterialSamplerType, prefix + kind)

        color = expr(ue.MaterialExpressionTextureSample, -820, -175, texture=maps[0],
                     sampler_type=sampler(0, "COLOR"))
        relief = expr(ue.MaterialExpressionTextureSample, -340, 580, texture=maps[1],
                      sampler_type=sampler(1, "NORMAL"))
        if tiling:
            coord = coordinates()
            rough_map = expr(ue.MaterialExpressionTextureSample, -990, 275, texture=maps[2],
                             sampler_type=sampler(2, "MASKS"))
            scale = expr(ue.MaterialExpressionVectorParameter, -1540, 50, parameter_name="RepeatUV",
                         default_value=ue.LinearColor(1., 1., 0., 0.))
            mask = expr(ue.MaterialExpressionComponentMask, -1280, 50, r=True, g=True, b=False, a=False)
            if not LIB.connect_material_expressions(scale, "", mask, ""):
                raise RuntimeError(f"manca la scala di {name}")
            product = multiply(coord, mask, -175, -1070)
            if name in {"M_VoxLegno", "M_VoxNoceCinema", "M_VoxMoquetteCinema", "M_VoxFrassinoCabina"}:
                shift = expr(ue.MaterialExpressionVectorParameter, -1540, -465, parameter_name="OffsetUV",
                             default_value=ue.LinearColor(0., 0., 0., 0.))
                offset = expr(ue.MaterialExpressionComponentMask, -1280, -465, r=True, g=True, b=False, a=False)
                connect(shift, offset, "")
                moved = expr(ue.MaterialExpressionAdd, -1020, -390)
                connect(product, moved, "A")
                connect(offset, moved, "B")
                product = moved
            for node in (color, relief, rough_map):
                if not LIB.connect_material_expressions(product, "", node, "UVs"):
                    raise RuntimeError(f"coordinate mancanti per {name}")
            if name == "M_VoxTappeto":
                # La faccia misura 310 × 260 cm. Il campione di lana si ripete ogni 20 cm.
                repeat = expr(ue.MaterialExpressionConstant2Vector, -1540, 980, r=15.5, g=13.)
                yarn = expr(ue.MaterialExpressionTextureSample, -1020, 950, texture=maps[3],
                            sampler_type=sampler(3, "NORMAL"))
                connect(multiply(coord, repeat, 850, -1260), yarn, "UVs")
                # Sommare solo le pendenze della fibra alla normale del disegno.
                xy = expr(ue.MaterialExpressionConstant3Vector, -1020, 1280,
                          constant=ue.LinearColor(1., 1., 0., 0.))
                combined = expr(ue.MaterialExpressionAdd, -90, 850)
                connect(relief, combined, "A")
                connect(multiply(yarn, xy, 1050, -485), combined, "B")
                relief = expr(ue.MaterialExpressionNormalize, 110, 850)
                connect(combined, relief, "")
        albedo = multiply(tint, color, -160)
        if name == "M_VoxParalume":
            # R governa la ruvidità. G misura la luce filtrata, dal bordo
            # ripiegato fino al vetro della lampadina. Da spenta resta la seta.
            transmission = expr(ue.MaterialExpressionMultiply, -470, -690, const_b=2.)
            connect(rough_map, transmission, "A", "G")
            glow = expr(ue.MaterialExpressionScalarParameter, -435, -515, parameter_name="Glow", default_value=0.)
            light = multiply(transmission, glow, -680, -180)
            link(multiply(albedo, light, -460, 45), prop.MP_EMISSIVE_COLOR)
            albedo = color
        if name in {"M_VoxFoyerOpalina","M_VoxRistoroOpalino","M_VoxScrittaNicchia"}:
            emission = expr(ue.MaterialExpressionScalarParameter, -35, -505, parameter_name="Glow", default_value=0.)
            link(multiply(albedo, emission, -395, 180), prop.MP_EMISSIVE_COLOR)
        if name == "M_VoxRistoroVetreria":
            # Bottiglia Nanite piena. Una luce di bordo tinta simula lo spessore del vetro.
            rim = expr(ue.MaterialExpressionFresnel, -430, -590, exponent=2.7, base_reflect_fraction=.021)
            light = expr(ue.MaterialExpressionAdd, -210, -600, const_b=.65)
            connect(albedo, light, "A")
            gain = expr(ue.MaterialExpressionMultiply, -10, -620, const_b=.36)
            connect(rim, gain, "A")
            link(multiply(light, gain, -455, 205), prop.MP_EMISSIVE_COLOR)
        if name in {"M_VoxPanno", "M_VoxFodera", "M_VoxVelluto", "M_VoxDamasco", "M_VoxMoquetteCinema", "M_VoxPannoCabina",
                    "M_VoxFoyerSaia", "M_VoxRistoroVelluto", "M_VoxRistoroLana", "M_VoxCiniglia", "M_VoxPlaid",
                    "M_VoxTappeto", "M_VoxLana", "M_VoxFeltroNicchia"}:
            # Peluria illuminata di taglio sulle parti bombate, con il colore del filato.
            rim = expr(ue.MaterialExpressionFresnel, -430, -590, exponent=3.5, base_reflect_fraction=.0)
            gain = expr(ue.MaterialExpressionMultiply, -210, -600, const_b=1.42 if name == "M_VoxVelluto" else .54)
            add = expr(ue.MaterialExpressionAdd, -10, -580, const_b=1.)
            if not (LIB.connect_material_expressions(rim, "", gain, "A") and
                    LIB.connect_material_expressions(gain, "", add, "A")):
                raise RuntimeError("profilo del tessuto mancante")
            albedo = multiply(albedo, add, -220, 210)
        if name == "M_VoxFodera":
            # Spostamento di mezzo passo. La simulazione limita la flessione
            # a 6,6 cm prima della correzione di contatto.
            base.set_editor_property("max_world_position_offset_displacement", 9.)
            # UV0 resta alla trama. Gli altri canali contengono i due scarti dal punto
            # medio fra le pose, in centimetri mondo. La matrice del componente
            # fornisce già al renderer traslazione e rotazione della parte rigida.
            current_xy, both_z, previous_xy = [
                expr(ue.MaterialExpressionTextureCoordinate, -1540, 800+i*180, coordinate_index=i+1)
                for i in range(3)]
            switch = expr(ue.MaterialExpressionPreviousFrameSwitch, -565, 950)

            for xy, previous, y in ((current_xy, False, 800), (previous_xy, True, 1150)):
                z = expr(ue.MaterialExpressionComponentMask, -1200, y, r=not previous, g=previous, b=False, a=False)
                offset = expr(ue.MaterialExpressionAppendVector, -890, y)
                connect(both_z, z, "")
                connect(xy, offset, "A")
                connect(z, offset, "B")
                connect(offset, switch, "Previous Frame" if previous else "Current Frame")
            link(switch, prop.MP_WORLD_POSITION_OFFSET)
        elif name in {"M_VoxLamina", "M_VoxStrelitzia", "M_VoxFicus", "M_VoxPalma", "M_VoxMonstera", "M_VoxSansevieria"}:
            link(_leaf_offset(base, expr, connect, multiply), prop.MP_WORLD_POSITION_OFFSET)
        elif name.startswith("M_VoxArchetto_"):
            # L'apertura è limitata a 0,55 cm da FVoxStudioProp.
            base.set_editor_property("max_world_position_offset_displacement", 1.)
            link(_bow(expr, connect), prop.MP_WORLD_POSITION_OFFSET)
        link(albedo, prop.MP_BASE_COLOR)
        link(relief, prop.MP_NORMAL)
    else:
        link(tint, prop.MP_BASE_COLOR)
        emission = expr(ue.MaterialExpressionScalarParameter, -820, -120, parameter_name="Glow", default_value=0.)
        link(multiply(tint, emission, -90), prop.MP_EMISSIVE_COLOR)
    for y, param, value, target in [(110, "Roughness", .8, prop.MP_ROUGHNESS),
                                    (260, "Metallic", 0., prop.MP_METALLIC),
                                    (410, "Specular", .26, prop.MP_SPECULAR)]:
        if name == "M_VoxVetro" and param == "Roughness":
            value = .14
        # La finitura del vetro è nel materiale della stampa per conservare la mesh opaca.
        if name == "M_VoxStampa":
            value = {"Roughness": .233, "Specular": .12}.get(param, value)
        if name == "M_VoxLibro" and param == "Metallic":
            # La lamina è già registrata nel verde della mappa lineare del libro.
            if not LIB.connect_material_property(rough_map, "G", target):
                raise RuntimeError("collegamento della lamina sulla copertina")
            continue
        node = expr(ue.MaterialExpressionScalarParameter, -530, y, parameter_name=param, default_value=value)
        if tiling and param == "Roughness":
            # La mappa lineare varia intorno al valore dell'istanza. 128 è neutro.
            delta = expr(ue.MaterialExpressionSubtract, -685, 16, const_b=128./255.)
            gain = expr(ue.MaterialExpressionMultiply, -467, 16, const_b=.55)
            total = expr(ue.MaterialExpressionAdd, -218, 112)
            connect(rough_map, delta, "A", "R")
            connect(delta, gain, "A")
            connect(node, total, "A")
            connect(gain, total, "B")
            node = total
        link(node, target)
    # La generazione usa -nullrhi. La prima foto compila gli shader col renderer attivo.
    save(base)
    return base


def strelitzia(folder):
    """Un atlante mobile per la chioma, uno statico per gres e terriccio."""
    foliage(folder, "Strelitzia", "Gres")


def foliage(folder, *surfaces):
    # Le specie con un vaso dedicato generano insieme i due atlanti.
    for surface in surfaces:
        maps = [texture(folder, f"T_{surface}_{kind}", kind == "Rilievo")
                for kind in ("Tinta", "Rilievo", "Ruvido")]
        parent = master("M_Vox"+surface, maps, tiling=True)
        mi = get_or_create("MI_"+surface, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        LIB.set_material_instance_parent(mi, parent)
        for key, value in (("Roughness", .48), ("Specular", .33)):
            if not LIB.set_material_instance_scalar_parameter_value(mi, key, value):
                raise RuntimeError(f"manca {key} su {surface}")
        LIB.update_material_instance(mi)
        save(mi)


def piantana(folder):
    """Un atlante comune. Solo la seta e la lampadina rispondono all'interruttore."""
    maps = [texture(folder, f"T_Piantana_{kind}", kind == "Rilievo")
            for kind in ("Tinta", "Rilievo", "Ruvido")]
    body = master("M_VoxPiantana", maps, tiling=True)
    shade = master("M_VoxParalume", maps, tiling=True)
    for slot, parent, params in (
            ("MI_Piantana", body, {"Roughness": .48, "Specular": .34}),
            ("MI_OttoneLettura", body, {"Roughness": .44, "Specular": .49, "Metallic": .84}),
            ("MI_Paralume", shade, {"Roughness": .62, "Specular": .31, "Glow": 2.45})):
        mi = get_or_create(slot, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        LIB.set_material_instance_parent(mi, parent)
        if parent == shade and not LIB.set_material_instance_vector_parameter_value(
                mi, "Tint", ue.LinearColor(1., .675, .39, 1.)):
            raise RuntimeError(f"manca Tint su {slot}")
        for key, value in params.items():
            if not LIB.set_material_instance_scalar_parameter_value(mi, key, value):
                raise RuntimeError(f"manca {key} su {slot}")
        LIB.update_material_instance(mi)
        save(mi)


def upholstery(folder, surface):
    """Il bordino usa la stessa ciniglia del corpo, tinta più scura. UV0 già in scala."""
    rough, specular, slots = {
        "Ciniglia": (.76, .29, ("MI_Ciniglia", "MI_Bordino")),
        "Plaid": (.83, .25, ("MI_Plaid",)),
    }[surface]
    maps = [texture(folder, f"T_{surface}_{kind}", kind == "Rilievo")
            for kind in ("Tinta", "Rilievo", "Ruvido")]
    parent = master("M_Vox"+surface, maps, tiling=True)
    for slot in slots:
        mi = get_or_create(slot, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        LIB.set_material_instance_parent(mi, parent)
        tint = (.71, .55, .44) if slot == "MI_Bordino" else (1., 1., 1.)
        if not LIB.set_material_instance_vector_parameter_value(mi, "Tint", ue.LinearColor(*tint, 1.)):
            raise RuntimeError(f"manca Tint su {slot}")
        for key, value in (("Roughness", rough), ("Specular", specular)):
            if not LIB.set_material_instance_scalar_parameter_value(mi, key, value):
                raise RuntimeError(f"manca {key} su {slot}")
        LIB.update_material_instance(mi)
        save(mi)


def rug(folder):
    """Un atlante per la faccia e un campione di filato per ordito, cimose e rovescio."""
    def maps(surface):
        return [texture(folder, f"T_{surface}_{kind}", kind == "Rilievo")
                for kind in ("Tinta", "Rilievo", "Ruvido")]

    yarn = maps("Lana")
    threads = master("M_VoxLana", yarn, tiling=True)
    colors = {
        "MI_Ordito": (.81, .666, .443),
        "MI_OrditoScuro": (.46, .30, .162),
        "MI_OrditoMiele": (.64, .278, .043),
        "MI_OrditoMare": (.022, .114, .121),
        "MI_OrditoRame": (.509, .114, .038),
        "MI_Rovescio": (.31, .191, .087),
    }
    _surface_instances(threads, ((slot, tint, .84, .22) for slot, tint in colors.items()))
    face = master("M_VoxTappeto", [*maps("Tappeto"), yarn[1]], tiling=True)
    _surface_instances(face, [("MI_Tappeto", (1., 1., 1.), .79, .25)])


def lectern(folder, surface, *, with_pages):
    """UV0 già in scala sul metallo e sulla pelle, in atlante sul noce e sulle due pagine."""
    white = (1., 1., 1.)
    # Tinta lineare, ruvidità e metallicità. Il campione da 20 cm serve anche la matita.
    slots = {
        "Officina": (
            ("MI_Ghisa", (.022, .029, .035), .39, .40),
            ("MI_Cromo", (.52, .56, .59), .29, .94),
            ("MI_Tornito", (.69, .39, .135), .29, .92),
            ("MI_Gomma", (.012, .016, .018), .69, 0.),
            ("MI_SmaltoPetrolio", (.013, .119, .13), .31, .16),
            ("MI_LaccaRame", (.58, .107, .035), .33, .15),
            ("MI_Tampografia", (.90, .74, .50), .56, 0.),
        ),
        "ForiStudio": (("MI_ForiStudio", (.291, .306, .316), .82, 0.),),
        "NoceLeggio": (("MI_NoceLeggio", white, .36, 0.),),
        "NoceCornice": (("MI_NoceCornice", white, .334, 0.),),
        "Edizione": (("MI_Edizione", white, .74, 0.),),
        "Cartone": (
            ("MI_Cotone", (.92, .832, .66), .83, 0.),
            ("MI_Anima", (.992, .947, .818), .87, 0.),
            ("MI_Kraft", (.337, .171, .089), .86, 0.),
            ("MI_NastroCarta", (.526, .326, .168), .73, 0.),
        ),
        "TestaTasselli": (("MI_TestaTasselli", white, .47, 0.),),
        "VenaTasselli": (("MI_VenaTasselli", white, .395, 0.),),
        "TargaDiffusore": (("MI_TargaDiffusore", white, .41, .32),),
        "TestaDoghe": (("MI_TestaDoghe", (.254, .114, .048), .52, 0.),),
        "FeltroCosta": (("MI_FeltroCosta", (.026, .036, .038), .925, 0.),),
        "CimosaSala": (
            ("MI_CimosaSala", (.044, .137, .144), .805, 0.),
            ("MI_FuneSala", (.071, .102, .107), .73, 0.),
            ("MI_PuntoSala", (.73, .421, .172), .69, 0.),
        ),
        "PiumaNoce": (("MI_PiumaNoce", (.807, .817, .825), .341, 0.),),
        "RovereStudio": (("MI_RovereStudio", white, .457, 0.),),
        "TramaPareti": (("MI_TramaPareti", (.043, .084, .112), .87, 0.),),
        "NocePareti": (("MI_NocePareti", white, .401, 0.),
                       ("MI_CostaPareti", (.493, .541, .596), .427, 0.)),
        "FeltroNicchia": (("MI_FeltroNicchia", (.044, .078, .091), .884, 0.),),
        "ScrittaNicchia": (("MI_AvorioNicchia", (.874, .773, .565), .312, .176),
                           ("MI_LuceNicchia", (.938, .731, .491), .27, 0.)),
        "Serigrafia": (("MI_Serigrafia", white, .368, .265),),
        "Quadrante": (("MI_Quadrante", white, .505, .015),),
        "Cartellino": (("MI_Cartellino", white, .719, 0.),
                       ("MI_Guida", white, .486, 0.)),
        "Flangia": (("MI_Flangia", white, .348, .79),),
        "FaldaNuvola": (("MI_FaldaNuvola", (.167, .139, .108), .868, 0.),
                        ("MI_OrloNuvola", (.501, .229, .064), .651, 0.)),
        "TrecciaNuvola": (("MI_TrecciaNuvola", white, .49, 0.),),
        "MarcaNuvola": (("MI_MarcaNuvola", white, .58, 0.),),
        "OttonePorta": (("MI_OttonePorta", (.812, .492, .182), .349, .936),),
        "RoverePorta": (("MI_RoverePorta", white, .401, 0.),),
        "Nastro": (("MI_Nastro", white, .432, .027),),
        "TargaFaro": (("MI_TargaFaro", white, .412, .348),
                      ("MI_FaseFaro", white, .445, .164)),
        "GuscioFaro": (("MI_GuscioFaro", (.012, .107, .116), .335, .29),
                       ("MI_SpecchioFaro", (.834, .825, .81), .129, .975)),
        "TrecciaFaro": (("MI_TrecciaFaro", white, .512, 0.),),
        "PelleSedia": (("MI_PelleSedia", (.009, .088, .103), .431, 0.),
                       ("MI_BordoSedia", (.008, .046, .054), .39, 0.),
                       ("MI_FiloSedia", (.665, .424, .185), .654, 0.)),
        "PiastraDiffusore": (("MI_PiastraDiffusore", white, .399, .31),),
        "LinoDiffusore": (("MI_LinoDiffusore", white, .638, 0.),),
        "Canali": (("MI_Canali", white, .387, .21),),
        "Ingressi": (("MI_Ingressi", white, .44, .34),),
        "Terminale": (("MI_Terminale", white, .39, .27),),
        "Tasti": (("MI_Tasti", white, .515, .025),),
        "TargaTelo": (("MI_TargaTelo", white, .416, .271),),
        "TargaSpia": (("MI_TargaSpia", white, .401, .41),),
        "BordoPannello": (("MI_BordoPannello", (.029, .056, .069), .84, 0.),
                          ("MI_FiloPannello", (.573, .311, .114), .682, 0.)),
        "FibraPannello": (("MI_FibraPannello", (.677, .566, .435), .913, 0.),),
        "TarghettaPannello": (("MI_TarghettaPannello", white, .67, 0.),),
        "OpalinaSpia": (("MI_OpalinaSpia", (.972, .896, .687), .27, 0.),),
        "TramaTelo": (("MI_FondoTelo", (.014, .018, .022), .731, 0.),
                      ("MI_BordoTelo", (.005, .007, .009), .842, 0.),
                      ("MI_FuneTelo", (.086, .072, .054), .68, .083)),
        "CuoioOttanio": (("MI_CuoioOttanio", (.014, .078, .084), .59, 0.),),
        "Canaletto": (("MI_Canaletto", white, .354, 0.),),
        "Catalogo": (("MI_Catalogo", white, .543, .017),),
        "Sughero": (("MI_Sughero", white, .758, 0.),),
        "TelaArchivio": (
            ("MI_TelaLaguna", (.016, .134, .139), .666, 0.),
            ("MI_TelaMattone", (.409, .077, .034), .666, 0.),
            ("MI_TelaMiele", (.661, .325, .061), .666, 0.),
            ("MI_TelaBlu", (.03, .055, .092), .666, 0.),
            ("MI_TelaLino", (.693, .531, .346), .666, 0.),
            ("MI_TelaPino", (.052, .13, .087), .666, 0.),
        ),
        "Ascolto": (("MI_Ascolto", white, .364, .317),),
        "Acetato": (("MI_Acetato", white, .211, 0.),),
        "CalzaRack": (("MI_CavoGrafite", (.019, .022, .025), .56, 0.),
                      ("MI_CavoVerde", (.014, .193, .18), .51, 0.),
                      ("MI_CavoOcra", (.795, .266, .047), .51, 0.)),
        "PelleLeggio": (("MI_PelleLeggio", white, .61, 0.),
                        ("MI_PelleBanco", (.36, .431, .55), .55, 0.)),
        "Copione": (("MI_CopioneSx", white, .83, 0.), ("MI_CopioneDx", white, .83, 0.)),
    }[surface]
    if surface == "Officina" and with_pages:
        slots += (
            ("MI_CartaLeggio", (.85, .753, .56), .86, 0.),
            ("MI_Grafite", (.04, .034, .03), .53, .32),
            ("MI_GommaRosa", (.62, .225, .153), .77, 0.),
            ("MI_Cedro", (.75, .442, .196), .69, 0.),
        )
    # La satinatura della scritta usa le stesse mappe dell'ottone.
    prefix = "Officina" if surface == "ScrittaNicchia" else surface
    maps = [texture(folder, f"T_{prefix}_{kind}", kind == "Rilievo")
            for kind in ("Tinta", "Rilievo", "Ruvido")]
    parent = master("M_Vox"+surface, maps, tiling=True)
    _surface_instances(parent, ((slot, tint, rough, .30, metal) for slot, tint, rough, metal in slots))


def tabletop(folder, surface):
    """Un atlante per pezzo. Gli smalti e la carta usano la superficie comune."""
    white = (1., 1., 1.)
    # Tinta lineare, ruvidità e riflessione speculare per istanza.
    slots = {
        "Radica": (("MI_Radica", white, .36, .34),
                   ("MI_Ebano", (.24,.22,.21), .31, .36),
                   ("MI_Acero", (2.18,2.50,2.82), .37, .34)),
        "Frolla": (("MI_Frolla", white, .78, .21), ("MI_Cacao", white, .46, .32)),
        "Rivista": (("MI_Rivista", white, .39, .33),),
        "Libro": (("MI_Libro", white, .49, .31),),
        "Carta": (("MI_Carta", (.75,.63,.435), .82, .22),),
        "Smalti": (("MI_SmaltoPanna", (.916,.801,.579), .21, .46),
                   ("MI_SmaltoMare", (.014,.131,.142), .196, .46),
                   ("MI_SmaltoAmbra", (.88,.347,.037), .23, .46)),
    }[surface]
    if surface in {"Smalti", "Carta"}:
        path = ROOT+"/M_VoxSuperficie"
        parent = ue.load_asset(path) if ASSETS.does_asset_exist(path) else master("M_VoxSuperficie")
    else:
        maps = [texture(folder, f"T_{surface}_{kind}", kind == "Rilievo")
                for kind in ("Tinta", "Rilievo", "Ruvido")]
        parent = master("M_Vox"+surface, maps, tiling=True)
    _surface_instances(parent, slots)


def _surface_instances(parent, slots):
    for slot, tint, rough, specular, *metallic in slots:
        mi = get_or_create(slot, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        LIB.set_material_instance_parent(mi, parent)
        if not LIB.set_material_instance_vector_parameter_value(mi, "Tint", ue.LinearColor(*tint, 1.)):
            raise RuntimeError(f"manca Tint su {slot}")
        params = {"Roughness": rough, "Specular": specular}
        if metallic:
            params["Metallic"] = metallic[0]
        if slot == "MI_LuceNicchia":
            params["Glow"] = 4.65
        for key, value in params.items():
            if not LIB.set_material_instance_scalar_parameter_value(mi, key, value):
                raise RuntimeError(f"manca {key} su {slot}")
        LIB.update_material_instance(mi)
        save(mi)


def _bow(expr, connect):
    """Sposta rigidamente i padiglioni e piega la lamina in coordinate del modello."""
    local = expr(ue.MaterialExpressionPreSkinnedPosition, -1960, 900)
    pin = ue.CustomInput()
    pin.set_editor_property("input_name", "RestCM")
    weights = expr(ue.MaterialExpressionCustom, -1550, 900, inputs=[pin],
                   output_type=ue.CustomMaterialOutputType.CMOT_FLOAT3,
                   description="Apertura e freccia dell'archetto", code="""
        float h = dot(float2(20.969778,8.400353) - RestCM.yz, float2(.979198,.202907));
        float bend = smoothstep(22.9,29.5,h);
        float u = clamp(RestCM.x/8.46,-1.,1.);
        float sag = .65*bend*(1.-u*u);
        return float3(lerp(sign(RestCM.x),u,bend),.979198*sag,.202907*sag);
    """)
    connect(local, weights, "")
    previous = expr(ue.MaterialExpressionPreviousFrameSwitch, -1360, 1300)
    for i, (name, entry) in enumerate((("Spread", "Current Frame"), ("LastSpread", "Previous Frame"))):
        amount = expr(ue.MaterialExpressionScalarParameter, -1780, 1250+200*i, parameter_name=name, default_value=0.)
        connect(amount, previous, entry)
    shift = expr(ue.MaterialExpressionMultiply, -930, 1000)
    connect(weights, shift, "A")
    connect(previous, shift, "B")
    world = expr(ue.MaterialExpressionTransform, -660, 1000,
                 transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,
                 transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    connect(shift, world, "")
    return world


def headphones(folder):
    """Tutte le istanze seguono l'apertura dell'archetto, anche quelle con mappe proprie."""
    white = (1., 1., 1.)
    finishes = {
        "Studio_Satinato": (
            ("MI_Metallo", (.009, .078, .084), .31, .33),
            ("MI_Alluminio", (.49, .535, .57), .29, .94),
            ("MI_Ottone", (.66, .382, .123), .29, .91),
            ("MI_Opale", *SURFACES["MI_Opale"][:3]),
        ),
        "Calotta": (("MI_Legno", white, .34, 0.),),
        "Nappa": (("MI_Suola", white, .56, 0.),),
        "ReteCuffie": (("MI_Tela", white, .77, 0.),),
    }
    for prefix, slots in finishes.items():
        kinds = ("Tinta", "Rilievo", "Ruvido")
        if prefix == "Studio_Satinato":
            maps = [ue.load_asset(f"{ROOT}/T_{prefix}_{kind}") for kind in kinds]
        else:
            maps = [texture(folder, f"T_{prefix}_{kind}", kind == "Rilievo") for kind in kinds]
        if not all(maps):
            raise RuntimeError(f"mancano le finiture {prefix} per le cuffie")
        parent = master(f"M_VoxArchetto_{prefix}", maps, tiling=True)
        for slot, rgb, rough, metal in slots:
            mi = get_or_create(instance_name(slot, "SM_Cuffie"), ue.MaterialInstanceConstant,
                               ue.MaterialInstanceConstantFactoryNew())
            LIB.set_material_instance_parent(mi, parent)
            for key, value in (("Tint", ue.LinearColor(*rgb, 1.)), ("RepeatUV", ue.LinearColor(1., 1., 0., 0.))):
                if not LIB.set_material_instance_vector_parameter_value(mi, key, value):
                    raise RuntimeError(f"manca {key} per {slot}")
            for key, value in (("Roughness", rough), ("Metallic", metal), ("Specular", .29)):
                if not LIB.set_material_instance_scalar_parameter_value(mi, key, value):
                    raise RuntimeError(f"manca {key} per {slot}")
            LIB.update_material_instance(mi)
            save(mi)


def pop_screen():
    """Telo a trama fitta. La larghezza del pixel determina quanta trama si distingue."""
    base = get_or_create("M_VoxAntipop", ue.Material, ue.MaterialFactoryNew())
    LIB.delete_all_material_expressions(base)
    base.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT)
    base.set_editor_property("two_sided", True)
    base.set_editor_property("translucency_lighting_mode",
                             ue.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    uv = LIB.create_material_expression(base, ue.MaterialExpressionTextureCoordinate, -760, 0)
    fabric = LIB.create_material_expression(base, ue.MaterialExpressionCustom, -440, 0)
    pin = ue.CustomInput()
    pin.set_editor_property("input_name", "WeaveUV")
    fabric.set_editor_property("inputs", [pin])
    fabric.set_editor_property("output_type", ue.CustomMaterialOutputType.CMOT_FLOAT1)
    fabric.set_editor_property("description", "Copertura del tulle")
    # 138 fili sul diametro da 124,8 mm. Oltre il limite di risoluzione si vede
    # la copertura media di ciascun filo. Il bordo è rinforzato sotto la ghiera.
    fabric.set_editor_property("code", """
        float2 p = (WeaveUV - 0.5) * 138;
        p = float2(0.96*p.x + 0.28*p.y, 0.96*p.y - 0.28*p.x);
        float2 w = max(fwidth(p), 0.001);
        float2 d = abs(frac(p) - 0.5);
        float2 strand = saturate((0.102 + 0.5*w - d)/w)
                      - saturate((-0.102 + 0.5*w - d)/w);
        strand = lerp(strand, 0.204, smoothstep(0.28, 0.58, w));
        float edge = smoothstep(66.0, 68.5, length(p));
        return lerp(0.04 + 0.86 * (1.0 - (1.0-strand.x)*(1.0-strand.y)), 0.86, edge);
    """)
    tint = LIB.create_material_expression(base, ue.MaterialExpressionConstant3Vector, -440, -240)
    tint.set_editor_property("constant", ue.LinearColor(.017, .021, .026, 1.))
    rough = LIB.create_material_expression(base, ue.MaterialExpressionConstant, -440, 300)
    rough.set_editor_property("r", .93)
    if not (LIB.connect_material_expressions(uv, "", fabric, "WeaveUV")
            and LIB.connect_material_property(fabric, "", ue.MaterialProperty.MP_OPACITY)
            and LIB.connect_material_property(tint, "", ue.MaterialProperty.MP_BASE_COLOR)
            and LIB.connect_material_property(rough, "", ue.MaterialProperty.MP_ROUGHNESS)):
        raise RuntimeError("collegamenti mancanti nel tessuto dell'antipop")
    save(base)


def booth_finishes(folder):
    for name in BOOTH_FINISHES:
        maps = [texture(folder, f"T_{name}_{key}", key=="Rilievo")
                for key in ("Tinta", "Rilievo", "Ruvido")]
        master("M_Vox"+name, maps, tiling=True)


def cinema_finishes(folder, surfaces_only=False):
    fabrics = () if surfaces_only else ("Velluto","Damasco")
    for name in fabrics+("MoquetteCinema","FonoCinema","NoceCinema","SmaltoCinema"):
        maps = [texture(folder,f"T_{name}_{key}",key=="Rilievo")
                for key in ("Tinta","Rilievo","Ruvido")]
        master("M_Vox"+name, maps, tiling=True)
    if not surfaces_only:
        booth_finishes(folder)
        cinema_screen()


def cinema_screen():
    # Il telo a riposo riceve le luci della sala. In proiezione il lettore
    # sostituisce il campione di tessuto con il fotogramma del video.
    base = get_or_create("M_VoxTelaCinema",ue.Material,ue.MaterialFactoryNew())
    LIB.delete_all_material_expressions(base)
    base.set_editor_property("shading_model",ue.MaterialShadingModel.MSM_UNLIT)
    sample = LIB.create_material_expression(base,ue.MaterialExpressionTextureSampleParameter2D,-620,-250)
    sample.set_editor_property("parameter_name","MediaTexture")
    sample.set_editor_property("texture",ue.load_asset(ROOT+"/T_Velluto_Tinta"))
    sample.set_editor_property("sampler_type",ue.MaterialSamplerType.SAMPLERTYPE_COLOR)
    level = LIB.create_material_expression(base,ue.MaterialExpressionScalarParameter,-600,80)
    level.set_editor_property("parameter_name","Lamp")
    level.set_editor_property("default_value",1.)
    signal = LIB.create_material_expression(base,ue.MaterialExpressionMultiply,-230,-140)
    if not (LIB.connect_material_expressions(sample,"RGB",signal,"A") and
            LIB.connect_material_expressions(level,"",signal,"B") and
            LIB.connect_material_property(signal,"",ue.MaterialProperty.MP_EMISSIVE_COLOR)):
        raise RuntimeError("collegamento del telo del cinema")
    save(base)


def prints(folder):
    master("M_VoxStampa", (texture(folder, "T_Studio_Stampa", False),))


def studio_glass():
    """Stesso Fresnel della finestra, con tinta propria sul vetro della regia."""
    parent = ue.load_asset(f"{ROOT}/M_VoxVetro")
    if not parent:
        raise RuntimeError("Manca il materiale di base del vetro della regia")
    _surface_instances(parent, [("MI_VetroRegia", (.087, .158, .204), .115, .26, 0.)])


def ceiling_finishes():
    """Con il riuso aggiorna solo i due slot nuovi sul materiale comune già installato."""
    plain = ue.load_asset(f"{ROOT}/M_VoxSuperficie")
    if not plain:
        raise RuntimeError("Manca il materiale di base del soffitto")
    for slot in ("MI_GessoStudio", "MI_GolaStudio"):
        tint, rough, metal, glow = SURFACES[slot]
        _surface_instances(plain, [(slot, tint, rough, .29, metal)])
        mi = ue.load_asset(f"{ROOT}/{slot}")
        if not LIB.set_material_instance_scalar_parameter_value(mi, "Glow", glow):
            raise RuntimeError(f"manca Glow su {slot}")
        LIB.update_material_instance(mi)
        save(mi)


def prepare(items, folder=None):
    plain = master("M_VoxSuperficie")
    folder = Path(folder) if folder is not None else Path(items[0]["fbx"]).parent
    master("M_VoxVetro")
    master("M_VoxFotogramma", (texture(folder, "T_Studio_Porto", False),))
    cinema_finishes(folder)
    master("M_VoxRegia", (texture(folder, "T_Studio_Regia", False),))
    prints(folder)
    finishes = {}
    for kind, prefix, slots in (("Legno", "Vena", ("MI_Legno", "MI_Noce")),
                                ("Satinato", "Studio_Satinato", ("MI_Metallo", "MI_Alluminio", "MI_Ottone")),
                                ("Panno", "Fibra", ("MI_Ocra", "MI_Petrolio", "MI_Parete", "MI_Tela")),
                                ("Lamina", "Lamina", ("MI_Foglia", "MI_Lamina", "MI_Germoglio", "MI_Stelo", "MI_Costa",
                                                      "MI_Sepalo", "MI_Indaco")),
                                ("Smalto", "Smalto", ("MI_Ceramica", "MI_Smalto", "MI_Miele", "MI_Argilla")),
                                ("Humus", "Humus", ("MI_Terra", "MI_Corteccia", "MI_Torba", "MI_FibraSecca")),
                                ("Fono", "Fono", ("MI_Fono",)),
                                ("Cielo", "Cielo", ("MI_Cielo",)),
                                ("Parquet", "Parquet", ("MI_Parquet",)),
                                ("Passatoia", "Passatoia", ("MI_Passatoia",))):
        maps = (texture(folder, f"T_{prefix}_Tinta", False), texture(folder, f"T_{prefix}_Rilievo", True),
                texture(folder, f"T_{prefix}_Ruvido", False))
        surface = master(f"M_Vox{kind}", maps, tiling=True)
        if kind == "Panno":
            master("M_VoxFodera", maps, tiling=True)
        for slot in slots:
            finishes[slot] = surface
    model = next((item for item in items if item["nome"] == "SK_Persona"), None)
    if model:
        folder = Path(model["fbx"]).parent
        fabric = master("M_VoxTessuto", (texture(folder, "T_03_Tinta", False), texture(folder, "T_03_Rilievo", True)))
    for slot, (rgb, rough, metal, glow) in SURFACES.items():
        for woven in ([False, True] if model and slot in WEAVE else [False]):
            name = instance_name(slot, "SK_Persona" if woven else "")
            mi = get_or_create(name, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
            LIB.set_material_instance_parent(mi, fabric if woven else finishes.get(slot, plain))
            tint = (1., 1., 1.) if woven else rgb
            values = {"Roughness": rough, "Metallic": metal, "Specular": .17 if woven else .29}
            if not woven and slot not in finishes:
                values["Glow"] = glow
            if not LIB.set_material_instance_vector_parameter_value(mi, "Tint", ue.LinearColor(*tint, 1.)):
                raise RuntimeError(f"tinta assente in {name}")
            if not woven and slot in finishes:
                frequency = {"MI_Tela": 4., "MI_Ceramica": 3., "MI_Smalto": 3., "MI_Miele": 3.,
                             "MI_Argilla": 3., "MI_Terra": 4.1, "MI_Corteccia": 4.1,
                             "MI_Torba": 4.1, "MI_FibraSecca": 4.1}.get(slot, 1.)
                repeat = ue.LinearColor(frequency, frequency, 0., 0.)
                if not LIB.set_material_instance_vector_parameter_value(mi, "RepeatUV", repeat):
                    raise RuntimeError(f"scala assente in {name}")
            for key, value in values.items():
                if not LIB.set_material_instance_scalar_parameter_value(mi, key, value):
                    raise RuntimeError(f"{key} assente in {name}")
            LIB.update_material_instance(mi)
            save(mi)
