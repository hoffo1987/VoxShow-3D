"""Materiali generati dal 007. Colori lineari e parametri fisici per slot."""
from pathlib import Path

import unreal as ue

ROOT = "/Game/VoxShow/Materiali"
LIB = ue.MaterialEditingLibrary
ASSETS = ue.EditorAssetLibrary
# Colore lineare, ruvidità, metallicità, emissione. I parametri sono modificabili per istanza.
SURFACES = {
    "MI_Legno": ((.356, .157, .050), .64, 0, 0),
    "MI_Metallo": ((.065, .065, .073), .39, .78, 0),
    "MI_Alluminio": ((.51, .52, .55), .32, .94, 0),
    "MI_Ottone": ((.62, .315, .069), .36, .86, 0),
    "MI_Petrolio": ((.028, .114, .121), .9, 0, 0),
    "MI_Parete": ((.061, .091, .184), .88, 0, 0),
    "MI_Opale": ((.82, .652, .41), .58, 0, .35),
    "MI_LED": ((.446, .292, 1.), .42, 0, 1.8),
    "MI_InOnda": ((.74, .023, .010), .4, 0, 2.4),
    "MI_Schermo": ((.018, .026, .035), .46, 0, 0),
    "MI_Pelle": ((.598, .301, .172), .63, 0, 0),
    "MI_Labbra": ((.393, .131, .076), .62, 0, 0),
    "MI_Bocca": ((.044, .011, .009), .78, 0, 0),
    "MI_Capelli": ((.063, .028, .019), .61, 0, 0),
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


def master(name, maps=None):
    base = get_or_create(name, ue.Material, ue.MaterialFactoryNew())
    LIB.delete_all_material_expressions(base)
    for flag in ("used_with_skeletal_mesh", "used_with_morph_targets"):
        base.set_editor_property(flag, True)

    def expr(cls, x, y, **props):
        node = LIB.create_material_expression(base, cls, x, y)
        for key, value in props.items():
            node.set_editor_property(key, value)
        return node

    def link(node, prop):
        if not LIB.connect_material_property(node, "", prop):
            raise RuntimeError(f"collegamento a {prop} fallito per {name}")

    def multiply(left, right, y):
        product = expr(ue.MaterialExpressionMultiply, -275, y)
        for source, pin in ((left, "A"), (right, "B")):
            if not LIB.connect_material_expressions(source, "", product, pin):
                raise RuntimeError(f"collegamento a {pin} fallito per {name}")
        return product

    prop = ue.MaterialProperty
    tint = expr(ue.MaterialExpressionVectorParameter, -820, -450, parameter_name="Tint",
                default_value=ue.LinearColor(1, 1, 1, 1))
    if maps:
        color = expr(ue.MaterialExpressionTextureSample, -820, -175, texture=maps[0],
                     sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_COLOR)
        relief = expr(ue.MaterialExpressionTextureSample, -340, 580, texture=maps[1],
                      sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        link(multiply(tint, color, -160), prop.MP_BASE_COLOR)
        link(relief, prop.MP_NORMAL)
    else:
        link(tint, prop.MP_BASE_COLOR)
        emission = expr(ue.MaterialExpressionScalarParameter, -820, -120, parameter_name="Glow", default_value=0.)
        link(multiply(tint, emission, -90), prop.MP_EMISSIVE_COLOR)
    for y, param, value, target in [(110, "Roughness", .8, prop.MP_ROUGHNESS),
                                    (260, "Metallic", 0., prop.MP_METALLIC),
                                    (410, "Specular", .26, prop.MP_SPECULAR)]:
        link(expr(ue.MaterialExpressionScalarParameter, -530, y, parameter_name=param, default_value=value), target)
    # La generazione usa -nullrhi. La prima foto compila gli shader col renderer attivo.
    save(base)
    return base


def prepare(items):
    plain = master("M_VoxSuperficie")
    model = next((item for item in items if item["nome"] == "SK_Persona"), None)
    if model:
        folder = Path(model["fbx"]).parent
        fabric = master("M_VoxTessuto", (texture(folder, "T_03_Tinta", False), texture(folder, "T_03_Rilievo", True)))
    for slot, (rgb, rough, metal, glow) in SURFACES.items():
        for woven in ([False, True] if model and slot in WEAVE else [False]):
            name = instance_name(slot, "SK_Persona" if woven else "")
            mi = get_or_create(name, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
            LIB.set_material_instance_parent(mi, fabric if woven else plain)
            tint = (1., 1., 1.) if woven else rgb
            values = {"Roughness": rough, "Metallic": metal, "Specular": .17 if woven else .29}
            if not woven:
                values["Glow"] = glow
            if not LIB.set_material_instance_vector_parameter_value(mi, "Tint", ue.LinearColor(*tint, 1.)):
                raise RuntimeError(f"tinta assente in {name}")
            for key, value in values.items():
                if not LIB.set_material_instance_scalar_parameter_value(mi, key, value):
                    raise RuntimeError(f"{key} assente in {name}")
            LIB.update_material_instance(mi)
            save(mi)
