# SIBERIAN FISHING — first winter lake blockout
# Run inside Unreal Editor after enabling:
# Edit > Plugins > Python Editor Script Plugin, then restart.
# Window > Developer Tools > Output Log, enter:
# py "FULL_PATH_TO_THIS_FILE"
#
# This creates a simple greybox level, not final art or gameplay.

import unreal

LEVEL_PATH = "/Game/Maps/L_WinterLake_Blockout"

def load_mesh(path):
    asset_subsystem = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
    mesh = asset_subsystem.load_asset(path)
    if not mesh:
        raise RuntimeError("Could not load engine mesh: " + path)
    return mesh

def spawn_mesh(mesh, name, location, scale, rotation=None):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.StaticMeshActor,
        unreal.Vector(location[0], location[1], location[2]),
        rotation or unreal.Rotator(0, 0, 0)
    )
    actor.set_actor_label(name)
    component = actor.static_mesh_component
    component.set_static_mesh(mesh)
    actor.set_actor_scale3d(unreal.Vector(scale[0], scale[1], scale[2]))
    return actor

def main():
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    unreal.EditorLevelLibrary.new_level(LEVEL_PATH)

    cube = load_mesh("/Engine/BasicShapes/Cube.Cube")
    cylinder = load_mesh("/Engine/BasicShapes/Cylinder.Cylinder")
    cone = load_mesh("/Engine/BasicShapes/Cone.Cone")
    sphere = load_mesh("/Engine/BasicShapes/Sphere.Sphere")

    # Large snowy ground and a clearly raised oval frozen-lake surface.
    # The sphere is flattened to create a rounded shoreline silhouette.
    spawn_mesh(cube, "Snow Ground", (0, 0, -80), (180, 180, 1))
    spawn_mesh(sphere, "Frozen Lake", (0, 0, -12), (95, 70, 0.22))

    # Shoreline snow banks around the lake.
    for i, x in enumerate([-10500, 10500]):
        spawn_mesh(cube, "Snow Bank %02d" % i, (x, 0, 30), (18, 180, 1.5))
    for i, y in enumerate([-7800, 7800]):
        spawn_mesh(cube, "Snow Bank %02d" % (i + 2), (0, y, 30), (95, 18, 1.5))

    # Simple low-poly pine silhouettes around the perimeter.
    tree_positions = []
    for x in range(-15000, 15001, 2500):
        tree_positions.extend([(x, -11500), (x, 11500)])
    for y in range(-9000, 9001, 2500):
        tree_positions.extend([(-14500, y), (14500, y)])

    for i, (x, y) in enumerate(tree_positions):
        spawn_mesh(cylinder, "Pine Trunk %02d" % i, (x, y, 100), (0.7, 0.7, 2.2))
        spawn_mesh(cone, "Pine Crown Lower %02d" % i, (x, y, 650), (4.5, 4.5, 5.5))
        spawn_mesh(cone, "Pine Crown Upper %02d" % i, (x, y, 1150), (3.2, 3.2, 4.5))

    # Lighting and fog for a cold overcast winter mood.
    sun = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.DirectionalLight,
        unreal.Vector(0, 0, 5000),
        unreal.Rotator(-35, -35, 0)
    )
    sun.set_actor_label("Winter Sun")
    sun_component = sun.get_component_by_class(unreal.DirectionalLightComponent)
    if sun_component:
        sun_component.set_editor_property("intensity", 3.0)

    sky = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.SkyLight, unreal.Vector(0, 0, 3000), unreal.Rotator(0, 0, 0)
    )
    sky.set_actor_label("Winter Sky Light")

    fog = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)
    )
    fog.set_actor_label("Winter Atmospheric Fog")

    unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.PlayerStart, unreal.Vector(0, -2500, 150), unreal.Rotator(0, 90, 0)
    )

    unreal.EditorLevelLibrary.save_current_level()
    unreal.log("SIBERIAN FISHING: blockout level created at " + LEVEL_PATH)

main()
