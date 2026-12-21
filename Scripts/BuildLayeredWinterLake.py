# SIBERIAN FISHING — layered frozen lake for Unreal Engine 5.9
# Run in Unreal Editor: Window -> Developer Tools -> Output Log, then:
# py import urllib.request; exec(urllib.request.urlopen("https://raw.githubusercontent.com/gifkagif40-beep/SIBERIAN-FISHING/main/Scripts/BuildLayeredWinterLake.py").read().decode("utf-8"))
#
# Creates a NEW level. The existing blockout level is not overwritten.
# Uses only engine primitive meshes and procedural materials; no paid assets.

import unreal

LEVEL_PATH = "/Game/Maps/L_WinterLake_Layered"
MATERIAL_PATH = "/Game/Materials"

def get_or_create_material(name):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    subsystem = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
    path = MATERIAL_PATH + "/" + name
    material = subsystem.load_asset(path)
    if material:
        return material
    material = tools.create_asset(name, MATERIAL_PATH, unreal.Material, unreal.MaterialFactoryNew())
    if not material:
        raise RuntimeError("Не удалось создать материал: " + name)
    return material

def add_expression(material, cls, x, y):
    return unreal.MaterialEditingLibrary.create_material_expression(material, cls, x, y)

def connect(node, output_name, material, prop):
    unreal.MaterialEditingLibrary.connect_material_property(node, output_name, prop)

def make_ice_material():
    material = get_or_create_material("M_Layered_Ice_Procedural")
    material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    material.set_editor_property("two_sided", True)

    noise = add_expression(material, unreal.MaterialExpressionNoise, -700, 0)
    try:
        noise.set_editor_property("scale", 3.5)
    except Exception:
        pass

    dark = add_expression(material, unreal.MaterialExpressionVectorParameter, -700, 220)
    dark.set_editor_property("parameter_name", "DeepIce")
    dark.set_editor_property("default_value", unreal.LinearColor(0.025, 0.12, 0.19, 1))

    light = add_expression(material, unreal.MaterialExpressionVectorParameter, -700, 400)
    light.set_editor_property("parameter_name", "FrostVariation")
    light.set_editor_property("default_value", unreal.LinearColor(0.22, 0.48, 0.58, 1))

    blend = add_expression(material, unreal.MaterialExpressionLinearInterpolate, -250, 100)
    unreal.MaterialEditingLibrary.connect_material_expressions(blend, "A", dark, "")
    unreal.MaterialEditingLibrary.connect_material_expressions(blend, "B", light, "")
    unreal.MaterialEditingLibrary.connect_material_expressions(blend, "Alpha", noise, "")
    connect(blend, "", material, unreal.MaterialProperty.MP_BASE_COLOR)

    rough = add_expression(material, unreal.MaterialExpressionScalarParameter, -250, 360)
    rough.set_editor_property("parameter_name", "IceRoughness")
    rough.set_editor_property("default_value", 0.24)
    connect(rough, "", material, unreal.MaterialProperty.MP_ROUGHNESS)

    opacity = add_expression(material, unreal.MaterialExpressionScalarParameter, -250, 520)
    opacity.set_editor_property("parameter_name", "IceOpacity")
    opacity.set_editor_property("default_value", 0.48)
    connect(opacity, "", material, unreal.MaterialProperty.MP_OPACITY)

    unreal.MaterialEditingLibrary.recompile_material(material)
    unreal.get_editor_subsystem(unreal.EditorAssetSubsystem).save_loaded_asset(material)
    return material

def make_water_material():
    material = get_or_create_material("M_Layered_Lake_Water")
    material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    material.set_editor_property("two_sided", True)

    color = add_expression(material, unreal.MaterialExpressionVectorParameter, -300, 0)
    color.set_editor_property("parameter_name", "WaterTint")
    color.set_editor_property("default_value", unreal.LinearColor(0.025, 0.16, 0.23, 1))
    connect(color, "", material, unreal.MaterialProperty.MP_BASE_COLOR)

    rough = add_expression(material, unreal.MaterialExpressionScalarParameter, -300, 180)
    rough.set_editor_property("parameter_name", "WaterRoughness")
    rough.set_editor_property("default_value", 0.16)
    connect(rough, "", material, unreal.MaterialProperty.MP_ROUGHNESS)

    opacity = add_expression(material, unreal.MaterialExpressionScalarParameter, -300, 360)
    opacity.set_editor_property("parameter_name", "WaterOpacity")
    opacity.set_editor_property("default_value", 0.20)
    connect(opacity, "", material, unreal.MaterialProperty.MP_OPACITY)

    unreal.MaterialEditingLibrary.recompile_material(material)
    unreal.get_editor_subsystem(unreal.EditorAssetSubsystem).save_loaded_asset(material)
    return material

def make_opaque_material(name, color, roughness):
    material = get_or_create_material(name)
    base = add_expression(material, unreal.MaterialExpressionVectorParameter, -300, 0)
    base.set_editor_property("parameter_name", "BaseColor")
    base.set_editor_property("default_value", color)
    connect(base, "", material, unreal.MaterialProperty.MP_BASE_COLOR)
    rough = add_expression(material, unreal.MaterialExpressionScalarParameter, -300, 180)
    rough.set_editor_property("parameter_name", "Roughness")
    rough.set_editor_property("default_value", roughness)
    connect(rough, "", material, unreal.MaterialProperty.MP_ROUGHNESS)
    unreal.MaterialEditingLibrary.recompile_material(material)
    unreal.get_editor_subsystem(unreal.EditorAssetSubsystem).save_loaded_asset(material)
    return material

def mesh(path):
    asset = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem).load_asset(path)
    if not asset:
        raise RuntimeError("Не найден встроенный меш: " + path)
    return asset

def spawn(static_mesh, label, location, scale, material=None, rotation=None):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.StaticMeshActor, unreal.Vector(*location), rotation or unreal.Rotator(0, 0, 0))
    actor.set_actor_label(label)
    component = actor.static_mesh_component
    component.set_static_mesh(static_mesh)
    if material:
        component.set_material(0, material)
    actor.set_actor_scale3d(unreal.Vector(*scale))
    return actor

def main():
    unreal.EditorLevelLibrary.new_level(LEVEL_PATH)
    cube = mesh("/Engine/BasicShapes/Cube.Cube")
    sphere = mesh("/Engine/BasicShapes/Sphere.Sphere")
    cone = mesh("/Engine/BasicShapes/Cone.Cone")
    cylinder = mesh("/Engine/BasicShapes/Cylinder.Cylinder")

    snow = make_opaque_material("M_Layered_Snow", unreal.LinearColor(0.78, 0.86, 0.93, 1), 0.92)
    bed = make_opaque_material("M_Lake_Bed_Sand", unreal.LinearColor(0.19, 0.17, 0.12, 1), 0.95)
    rock = make_opaque_material("M_Lake_Bed_Rock", unreal.LinearColor(0.10, 0.13, 0.14, 1), 0.88)
    ice = make_ice_material()
    water = make_water_material()

    # Snowy land around the lake; top surface at approximately Z=0.
    spawn(cube, "Snowfield", (0, 0, -120), (180, 180, 1.2), snow)

    # Uneven lake bed, about 2–3 metres below the ice.
    spawn(cube, "Lake bed foundation", (0, 0, -285), (91, 67, 0.55), bed)
    bed_mounds = [
        (-6200,-3600,-220,15,12,1.1), (-4200,1800,-230,18,13,0.9),
        (-1500,-4700,-235,20,14,1.0), (1700,-2500,-215,17,12,1.2),
        (4200,2400,-230,19,14,0.9), (6500,-900,-225,14,11,1.0),
        (1000,4700,-235,16,12,0.8), (-5200,4300,-225,13,10,1.0)
    ]
    for i, (x,y,z,sx,sy,sz) in enumerate(bed_mounds):
        spawn(sphere, "Lake bed slope %02d" % i, (x,y,z), (sx,sy,sz), bed)

    # Rocks and gravel silhouettes visible through the clear water and ice.
    rock_positions = [
        (-5200,-2600,-220,170), (-3800,900,-220,120), (-900,-3800,-220,190),
        (1300,-1700,-220,130), (3600,1700,-220,210), (5600,-500,-220,150),
        (-2500,3800,-220,140), (2500,4300,-220,110), (7000,2600,-220,170),
        (-6800,1500,-220,130), (500,-5200,-220,100), (4400,-4200,-220,160)
    ]
    for i,(x,y,z,s) in enumerate(rock_positions):
        spawn(sphere, "Underwater stone %02d" % i, (x,y,z), (s/75, s/80, s/100), rock)

    # Water body between bed and ice. A flattened volume, not a surface plane.
    spawn(cube, "Clear water volume", (0,0,-120), (90,66,1.10), water)

    # Thin translucent ice sheet above water. Separate from the water volume.
    spawn(cube, "Transparent blue ice sheet", (0,0,-4), (91,67,0.075), ice)

    # Natural fracture lines and cloudy frost patches on the ice surface.
    frost = make_opaque_material("M_Ice_Frost_Patch", unreal.LinearColor(0.48,0.66,0.72,1), 0.42)
    crack = make_opaque_material("M_Ice_Crack_Detail", unreal.LinearColor(0.32,0.52,0.60,1), 0.34)
    cracks = [
        (-4200,-1800,26,0.045,18), (-1800,-500,19,0.035,-32),
        (900,1500,31,0.04,42), (3400,-2100,24,0.035,-15),
        (-2800,3200,22,0.03,57), (5100,900,28,0.035,12),
        (1200,-3900,18,0.03,-48), (-6000,700,25,0.03,28)
    ]
    for i,(x,y,length,width,yaw) in enumerate(cracks):
        spawn(cube, "Ice fracture %02d" % i, (x,y,1.8), (length,width,0.012), crack,
              unreal.Rotator(0,yaw,0))

    frost_patches = [(-5100,1200,12,8),(-2100,-2900,10,7),(1800,3300,13,8),
                     (4700,-3000,11,7),(6000,1800,9,6),(-4000,4600,10,7)]
    for i,(x,y,sx,sy) in enumerate(frost_patches):
        spawn(sphere, "Frost haze patch %02d" % i, (x,y,2.1), (sx,sy,0.018), frost)

    # Tree ring around the lake.
    bark = make_opaque_material("M_Layered_Pine_Bark", unreal.LinearColor(0.12,0.075,0.045,1), 0.95)
    pine = make_opaque_material("M_Layered_Pine_Needles", unreal.LinearColor(0.025,0.10,0.075,1), 0.9)
    trees = []
    for x in range(-16000,16001,2200):
        trees.extend([(x,-12500),(x,12500)])
    for y in range(-11000,11001,2200):
        trees.extend([(-15500,y),(15500,y)])
    for i,(x,y) in enumerate(trees):
        h = 1.0 + ((i*13)%4)*0.13
        spawn(cylinder, "Pine trunk %02d" % i, (x,y,260), (0.55,0.55,3.0*h), bark)
        spawn(cone, "Pine crown lower %02d" % i, (x,y,850*h), (4.0,4.0,5.0*h), pine)
        spawn(cone, "Pine crown upper %02d" % i, (x,y,1370*h), (2.8,2.8,4.0*h), pine)

    sun = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.DirectionalLight, unreal.Vector(0,0,6000), unreal.Rotator(-32,-35,0))
    sun.set_actor_label("Winter daylight")
    try:
        sun.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property("intensity", 8.0)
    except Exception:
        pass
    sky = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.SkyLight, unreal.Vector(0,0,3000), unreal.Rotator(0,0,0))
    sky.set_actor_label("Winter ambient sky")
    fog = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.ExponentialHeightFog, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
    fog.set_actor_label("Distant winter haze")
    unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.PlayerStart, unreal.Vector(0,-2500,180), unreal.Rotator(0,90,0))

    unreal.EditorLevelLibrary.save_current_level()
    unreal.log("SIBERIAN FISHING: layered lake level created. Check ice transparency and adjust material opacity if needed.")

main()
