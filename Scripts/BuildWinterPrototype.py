# SIBERIAN FISHING — winter lake visual prototype for Unreal Engine 5.9
# Run in the Unreal Editor Output Log:
# py import urllib.request; exec(urllib.request.urlopen("https://raw.githubusercontent.com/gifkagif40-beep/SIBERIAN-FISHING/main/Scripts/BuildWinterPrototype.py").read().decode("utf-8"))
# Prototype materials and primitive geometry only; final photorealism needs custom texture assets.

import unreal

LEVEL_PATH = "/Game/Maps/L_WinterLake_Blockout"
MATERIAL_PATH = "/Game/Materials"

def load_mesh(path):
    subsystem = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
    mesh = subsystem.load_asset(path)
    if not mesh:
        raise RuntimeError("Не удалось загрузить меш: " + path)
    return mesh

def make_material(name, color, roughness, metallic, specular):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    subsystem = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
    material = subsystem.load_asset(MATERIAL_PATH + "/" + name)
    if material:
        return material
    material = tools.create_asset(name, MATERIAL_PATH, unreal.Material, unreal.MaterialFactoryNew())
    if not material:
        raise RuntimeError("Не удалось создать материал: " + name)
    nodes = [
        (unreal.MaterialExpressionVectorParameter, "BaseColor", color, unreal.MaterialProperty.MP_BASE_COLOR, 0),
        (unreal.MaterialExpressionScalarParameter, "Roughness", roughness, unreal.MaterialProperty.MP_ROUGHNESS, 180),
        (unreal.MaterialExpressionScalarParameter, "Metallic", metallic, unreal.MaterialProperty.MP_METALLIC, 360),
        (unreal.MaterialExpressionScalarParameter, "Specular", specular, unreal.MaterialProperty.MP_SPECULAR, 540)
    ]
    for cls, param, value, prop, y in nodes:
        node = unreal.MaterialEditingLibrary.create_material_expression(material, cls, -400, y)
        node.set_editor_property("parameter_name", param)
        node.set_editor_property("default_value", value)
        unreal.MaterialEditingLibrary.connect_material_property(node, "", prop)
    unreal.MaterialEditingLibrary.recompile_material(material)
    subsystem.save_loaded_asset(material)
    return material

def spawn_mesh(mesh, name, location, scale, material=None, rotation=None):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.StaticMeshActor, unreal.Vector(*location), rotation or unreal.Rotator(0, 0, 0))
    actor.set_actor_label(name)
    actor.static_mesh_component.set_static_mesh(mesh)
    if material:
        actor.static_mesh_component.set_material(0, material)
    actor.set_actor_scale3d(unreal.Vector(*scale))
    return actor

def main():
    unreal.EditorLevelLibrary.new_level(LEVEL_PATH)
    cube = load_mesh("/Engine/BasicShapes/Cube.Cube")
    cylinder = load_mesh("/Engine/BasicShapes/Cylinder.Cylinder")
    cone = load_mesh("/Engine/BasicShapes/Cone.Cone")
    sphere = load_mesh("/Engine/BasicShapes/Sphere.Sphere")

    snow = make_material("M_Snow_Prototype", unreal.LinearColor(0.78, 0.86, 0.92, 1), 0.88, 0, 0.25)
    ice = make_material("M_ClearBlueIce_Prototype", unreal.LinearColor(0.12, 0.32, 0.43, 1), 0.16, 0.08, 0.9)
    crack = make_material("M_IceCrack_Prototype", unreal.LinearColor(0.48, 0.72, 0.79, 1), 0.28, 0, 0.65)
    bark = make_material("M_PineBark_Prototype", unreal.LinearColor(0.12, 0.075, 0.045, 1), 0.92, 0, 0.15)
    pine = make_material("M_PineNeedles_Prototype", unreal.LinearColor(0.025, 0.105, 0.085, 1), 0.82, 0, 0.2)

    spawn_mesh(cube, "Snowfield", (0, 0, -100), (180, 180, 1), snow)
    spawn_mesh(sphere, "Frozen Lake - blue ice", (0, 0, -7), (92, 68, 0.20), ice)

    bank_points = [(-9300,-1500,1600),(-8200,5000,1800),(-5200,7200,1500),(1200,7000,1700),(6500,5200,1900),(9300,1200,1600),(9000,-4200,1800),(4800,-7000,1500),(-1800,-7100,1800),(-6500,-5600,1500)]
    for i, (x, y, size) in enumerate(bank_points):
        spawn_mesh(sphere, "Snow bank mound %02d" % i, (x,y,-10), (size/100,size/130,0.10), snow)

    cracks = [((-3600,-1800,5),(42,0.035,0.012),12),((-900,-900,5),(30,0.028,0.012),-18),((1700,900,5),(38,0.030,0.012),24),((3200,-2200,5),(26,0.025,0.012),-32),((-2500,2600,5),(28,0.025,0.012),38),((800,3000,5),(22,0.022,0.012),-12)]
    for i, (loc, scale, yaw) in enumerate(cracks):
        spawn_mesh(cube, "Ice fracture %02d" % i, loc, scale, crack, unreal.Rotator(0,yaw,0))

    trees = []
    for x in range(-16000,16001,1800):
        trees.extend([(x,-12500),(x,12500)])
    for y in range(-11000,11001,1800):
        trees.extend([(-15500,y),(15500,y)])
    for i,(x,y) in enumerate(trees):
        h = 1.0 + ((i*17)%5)*0.12
        spawn_mesh(cylinder,"Pine trunk %02d"%i,(x,y,250),(0.55,0.55,3*h),bark)
        spawn_mesh(cone,"Pine lower %02d"%i,(x,y,900*h),(4.1,4.1,5*h),pine)
        spawn_mesh(cone,"Pine upper %02d"%i,(x,y,1450*h),(3,3,4.2*h),pine)

    sun = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0,0,6000), unreal.Rotator(-32,-35,0))
    sun.set_actor_label("Winter daylight")
    sun_component = sun.get_component_by_class(unreal.DirectionalLightComponent)
    if sun_component:
        try:
            sun_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
            sun_component.set_editor_property("intensity", 8.0)
            sun_component.set_editor_property("light_color", unreal.LinearColor(0.78,0.86,1,1))
        except Exception:
            pass
    sky = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0,0,3000), unreal.Rotator(0,0,0))
    sky.set_actor_label("Winter ambient sky")
    try:
        sky.get_component_by_class(unreal.SkyLightComponent).set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    except Exception:
        pass
    try:
        atmosphere = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
        atmosphere.set_actor_label("Winter sky atmosphere")
    except Exception as error:
        unreal.log_warning("SkyAtmosphere skipped: " + str(error))
    fog = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
    fog.set_actor_label("Distant winter haze")
    unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0,-2500,180), unreal.Rotator(0,90,0))
    unreal.EditorLevelLibrary.save_current_level()
    unreal.log("SIBERIAN FISHING: upgraded winter lake prototype created.")

main()
