"""Materiali generati dal 007. Colori lineari e parametri fisici per slot."""
from pathlib import Path

import unreal as ue

ROOT = "/Game/VoxShow/Materiali"
LIB = ue.MaterialEditingLibrary
ASSETS = ue.EditorAssetLibrary
# Colore lineare, ruvidità, metallicità, emissione. I parametri sono modificabili per istanza.
SURFACES = {
    "MI_Legno": ((.39, .186, .072), .57, 0, 0),
    "MI_Metallo": ((.065, .065, .073), .39, .78, 0),
    "MI_Alluminio": ((.51, .52, .55), .32, .94, 0),
    "MI_Ottone": ((.62, .315, .069), .36, .86, 0),
    "MI_Petrolio": ((.028, .114, .121), .9, 0, 0),
    "MI_Parete": ((.061, .091, .184), .88, 0, 0),
    "MI_Opale": ((.82, .652, .41), .58, 0, .35),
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
    tex.set_editor_property("compression_settings", mode.TC_NORMALMAP if normal else mode.TC_DEFAULT)
    tex.set_editor_property("srgb", not normal)
    if normal:
        tex.set_editor_property("flip_green_channel", False)
    save(tex)
    return tex


def master(name, maps=None, tiling=False):
    base = get_or_create(name, ue.Material, ue.MaterialFactoryNew())
    LIB.delete_all_material_expressions(base)
    for flag in ("used_with_skeletal_mesh", "used_with_morph_targets"):
        base.set_editor_property(flag, True)
    # L'importazione senza renderer non può dedurre gli usi dalle mesh.
    # Salviamoli sul materiale padre anche per le istanze create in gioco.
    if name not in ("M_VoxVetro", "M_VoxTessuto", "M_VoxFodera"):
        base.set_editor_property("used_with_nanite", True)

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
        color = expr(ue.MaterialExpressionTextureSample, -820, -175, texture=maps[0],
                     sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_COLOR)
        relief = expr(ue.MaterialExpressionTextureSample, -340, 580, texture=maps[1],
                      sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        if tiling:
            coord = expr(ue.MaterialExpressionTextureCoordinate, -1540, -180)
            scale = expr(ue.MaterialExpressionVectorParameter, -1540, 50, parameter_name="RepeatUV",
                         default_value=ue.LinearColor(1., 1., 0., 0.))
            mask = expr(ue.MaterialExpressionComponentMask, -1280, 50, r=True, g=True, b=False, a=False)
            if not LIB.connect_material_expressions(scale, "", mask, ""):
                raise RuntimeError(f"manca la scala di {name}")
            product = multiply(coord, mask, -175, -1070)
            for node in (color, relief):
                if not LIB.connect_material_expressions(product, "", node, "UVs"):
                    raise RuntimeError(f"coordinate mancanti per {name}")
        albedo = multiply(tint, color, -160)
        if name in {"M_VoxPanno", "M_VoxFodera"}:
            # Peluria illuminata di taglio sulle parti bombate, con il colore del filato.
            rim = expr(ue.MaterialExpressionFresnel, -430, -590, exponent=3.5, base_reflect_fraction=.0)
            gain = expr(ue.MaterialExpressionMultiply, -210, -600, const_b=.54)
            add = expr(ue.MaterialExpressionAdd, -10, -580, const_b=1.)
            if not (LIB.connect_material_expressions(rim, "", gain, "A") and
                    LIB.connect_material_expressions(gain, "", add, "A")):
                raise RuntimeError("profilo del tessuto mancante")
            albedo = multiply(albedo, add, -220, 210)
        if name == "M_VoxFodera":
            # UV0 resta alla trama. Gli altri canali contengono i due scarti dal punto
            # medio fra le pose, in centimetri mondo. La matrice del componente
            # fornisce già al renderer traslazione e rotazione della parte rigida.
            current_xy, both_z, previous_xy = [
                expr(ue.MaterialExpressionTextureCoordinate, -1540, 800+i*180, coordinate_index=i+1)
                for i in range(3)]
            switch = expr(ue.MaterialExpressionPreviousFrameSwitch, -565, 950)

            def connect(source, target, pin):
                if not LIB.connect_material_expressions(source, "", target, pin):
                    raise RuntimeError(f"manca {pin} in {name}")

            for xy, previous, y in ((current_xy, False, 800), (previous_xy, True, 1150)):
                z = expr(ue.MaterialExpressionComponentMask, -1200, y, r=not previous, g=previous, b=False, a=False)
                offset = expr(ue.MaterialExpressionAppendVector, -890, y)
                connect(both_z, z, "")
                connect(xy, offset, "A")
                connect(z, offset, "B")
                connect(offset, switch, "Previous Frame" if previous else "Current Frame")
            link(switch, prop.MP_WORLD_POSITION_OFFSET)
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
        node = expr(ue.MaterialExpressionScalarParameter, -530, y, parameter_name=param, default_value=value)
        if tiling and param == "Roughness":
            # La finitura cambia anche il riflesso. Riutilizza la mappa di tinta già campionata.
            blend = expr(ue.MaterialExpressionLinearInterpolate, -640, -36, const_b=1., const_alpha=.46)
            if not LIB.connect_material_expressions(color, "R", blend, "A"):
                raise RuntimeError(f"mappa di ruvidità mancante per {name}")
            node = multiply(node, blend, 130)
        link(node, target)
    # La generazione usa -nullrhi. La prima foto compila gli shader col renderer attivo.
    save(base)
    return base


def prepare(items):
    plain = master("M_VoxSuperficie")
    folder = Path(items[0]["fbx"]).parent
    master("M_VoxVetro")
    master("M_VoxFotogramma", (texture(folder, "T_Studio_Porto", False),))
    master("M_VoxRegia", (texture(folder, "T_Studio_Regia", False),))
    master("M_VoxStampa", (texture(folder, "T_Studio_Stampa", False),))
    finishes = {}
    for kind, prefix, slots in (("Legno", "Vena", ("MI_Legno", "MI_Noce")),
                                ("Satinato", "Studio_Satinato", ("MI_Metallo", "MI_Alluminio", "MI_Ottone")),
                                ("Panno", "Fibra", ("MI_Ocra", "MI_Petrolio", "MI_Parete", "MI_Tela"))):
        maps = (texture(folder, f"T_{prefix}_Tinta", False), texture(folder, f"T_{prefix}_Rilievo", True))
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
            if slot == "MI_Tela" and not woven:
                LIB.set_material_instance_vector_parameter_value(mi, "RepeatUV", ue.LinearColor(4.,4.,0.,0.))
            for key, value in values.items():
                if not LIB.set_material_instance_scalar_parameter_value(mi, key, value):
                    raise RuntimeError(f"{key} assente in {name}")
            LIB.update_material_instance(mi)
            save(mi)
