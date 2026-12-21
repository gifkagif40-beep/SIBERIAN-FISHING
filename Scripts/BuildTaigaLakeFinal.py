# SIBERIAN FISHING — Taiga Lake map generator for Unreal Engine 5.9
# Creates a fresh level and static-mesh assets. Does not modify or delete existing maps.
import unreal, math, random, time
random.seed(7319)

STAMP = time.strftime("%Y%m%d_%H%M%S")
LEVEL = "/Game/SF/Maps/L_TaigaLake_" + STAMP
ROOT = "/Game/SF"
ASSET_FOLDER = ROOT + "/Generated/TaigaLake_" + STAMP

def log(s):
    message = "[SIBERIAN FISHING] " + str(s)
    unreal.log(message)
    print(message)

def make_material(name, color, roughness, metallic=0.0, noise_strength=0.0):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    path = ROOT + "/Materials/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        m = unreal.EditorAssetLibrary.load_asset(path)
        if m: return m
    unreal.EditorAssetLibrary.make_directory(ROOT + "/Materials")
    m = tools.create_asset(name, ROOT + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    if not m: raise RuntimeError("Cannot create material: " + name)
    base = unreal.MaterialEditingLibrary.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, 0)
    base.set_editor_property("parameter_name", "Tint")
    base.set_editor_property("default_value", color)
    rough = unreal.MaterialEditingLibrary.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 180)
    rough.set_editor_property("parameter_name", "Roughness")
    rough.set_editor_property("default_value", roughness)
    unreal.MaterialEditingLibrary.connect_material_property(base, "", unreal.MaterialProperty.MP_BASE_COLOR)
    unreal.MaterialEditingLibrary.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    if noise_strength:
        tc = unreal.MaterialEditingLibrary.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 400)
        noise = unreal.MaterialEditingLibrary.create_material_expression(m, unreal.MaterialExpressionNoise, -500, 400)
        noise.set_editor_property("scale", 3.0)
        mul = unreal.MaterialEditingLibrary.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 300)
        mul.set_editor_property("const_b", noise_strength)
        unreal.MaterialEditingLibrary.connect_material_expressions(noise, "Position", tc, "")
        unreal.MaterialEditingLibrary.connect_material_expressions(mul, "A", noise, "")
        add = unreal.MaterialEditingLibrary.create_material_expression(m, unreal.MaterialExpressionAdd, 0, 0)
        unreal.MaterialEditingLibrary.connect_material_expressions(add, "A", base, "")
        unreal.MaterialEditingLibrary.connect_material_expressions(add, "B", mul, "")
        unreal.MaterialEditingLibrary.connect_material_property(add, "", unreal.MaterialProperty.MP_BASE_COLOR)
    unreal.MaterialEditingLibrary.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m

def height(x, y):
    u, v = x/20500.0, y/20500.0
    ang = math.atan2(v, u)
    rad = math.sqrt((u/0.80)**2 + (v/0.62)**2)
    edge = 1.0 + 0.045*math.sin(3*ang+0.7) + 0.025*math.sin(7*ang-1.1)
    d = rad-edge
    n = (math.sin(x*.00043+math.sin(y*.00019))*.48 +
         math.sin(y*.00031+x*.00013)*.27 + math.sin(x*.0011-y*.0009)*.12)
    if d < 0:
        t = min(1.0, max(0.0, -d/.72))
        return -(240 + 2500*(t**.82)) + n*24
    return 40 + d*1500 + max(0,d-.2)*700 + n*240

def mesh_asset(name, verts, faces, material, collision=False):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    unreal.EditorAssetLibrary.make_directory(ASSET_FOLDER)
    asset = tools.create_asset(name, ASSET_FOLDER, unreal.StaticMesh, unreal.StaticMeshFactoryNew())
    if not asset: raise RuntimeError("StaticMesh asset creation failed: " + name)
    desc = asset.create_static_mesh_description(outer=asset)
    group = desc.create_polygon_group()
    desc.set_polygon_group_material_slot_name(group, "Surface")
    vertex_ids = []
    for p in verts:
        vid = desc.create_vertex()
        desc.set_vertex_position(vid, unreal.Vector(float(p[0]), float(p[1]), float(p[2])))
        vertex_ids.append(vid)
    for face in faces:
        vis = []
        for corner, index in enumerate(face):
            vi = desc.create_vertex_instance(vertex_ids[index])
            desc.set_vertex_instance_uv(vi, unreal.Vector2D(float(verts[index][0])/1000.0, float(verts[index][1])/1000.0), 0)
            vis.append(vi)
        desc.create_triangle(group, vis)
    asset.add_material(material)
    asset.build_from_static_mesh_descriptions([desc], collision, True)
    try:
        asset.set_editor_property("light_map_resolution", 64)
    except Exception: pass
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    return asset

def place_mesh(label, mesh, location=unreal.Vector(0,0,0)):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, location, unreal.Rotator(0,0,0))
    if not actor: raise RuntimeError("Could not spawn StaticMeshActor: " + label)
    actor.set_actor_label(label)
    comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    comp.set_static_mesh(mesh)
    comp.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
    return actor

def make_grid(xmin,xmax,ymin,ymax,nx,ny,zfn,clip=None):
    verts=[]; faces=[]
    for j in range(ny+1):
        y=ymin+(ymax-ymin)*j/ny
        for i in range(nx+1):
            x=xmin+(xmax-xmin)*i/nx
            verts.append((x,y,zfn(x,y)))
    for j in range(ny):
        for i in range(nx):
            x=xmin+(xmax-xmin)*(i+.5)/nx
            y=ymin+(ymax-ymin)*(j+.5)/ny
            if clip and not clip(x,y): continue
            a=j*(nx+1)+i; b=a+1; c=a+nx+1; d=c+1
            faces.append((a,b,c)); faces.append((b,d,c))
    return verts,faces

def add_cone(verts,faces,cx,cy,z0,z1,radius,sides=7):
    base=len(verts)
    for z,r in ((z0,radius),(z1,2.0)):
        for k in range(sides):
            a=2*math.pi*k/sides
            verts.append((cx+math.cos(a)*r,cy+math.sin(a)*r,z))
    for k in range(sides):
        n=(k+1)%sides
        faces.append((base+k,base+n,base+sides+n))
        faces.append((base+k,base+sides+n,base+sides+k))

def build_forest(material):
    verts=[]; faces=[]; count=0
    # Broad ring of irregular spruce trees around the shoreline.
    for row in range(3):
        for col in range(32):
            a=2*math.pi*col/32 + random.uniform(-.10,.10)
            r=random.uniform(14800,19800)+row*650
            x=math.cos(a)*r+random.uniform(-450,450)
            y=math.sin(a)*r*.76+random.uniform(-400,400)
            if y < -14500 and abs(x)<5200: continue
            if math.sqrt((x/16800)**2+(y/13000)**2)<1.02: continue
            z=max(0,height(x,y))+10
            h=random.uniform(1050,1750)
            add_cone(verts,faces,x,y,z,z+h,random.uniform(28,42),8)
            # Three layered evergreen crowns with uneven radii.
            for tier in range(4):
                bottom=z+h*(.22+tier*.17)
                top=bottom+h*.34
                radius=h*(.25-tier*.045)*random.uniform(.88,1.12)
                add_cone(verts,faces,x+random.uniform(-18,18),y+random.uniform(-18,18),bottom,top,radius,9)
            count+=1
    mesh=mesh_asset("SM_Taiga_SpruceForest",verts,faces,material,False)
    place_mesh("Taiga | dense spruce forest",mesh)
    log("Spruce trees generated: "+str(count))

def build_rocks(material):
    verts=[]; faces=[]
    for i in range(115):
        a=random.uniform(0,2*math.pi); r=random.uniform(12000,16500)
        x=math.cos(a)*r; y=math.sin(a)*r*.74
        if math.sqrt((x/16800)**2+(y/13000)**2)<1.01: continue
        z=max(0,height(x,y))+8
        rx,ry,rz=[random.uniform(45,170) for _ in range(3)]
        base=len(verts)
        pts=[(0,0,rz),(rx,0,rz*.25),(0,ry,rz*.3),(-rx,0,rz*.2),(0,-ry,rz*.28),
             (rx*.55,ry*.6,0),(-rx*.6,ry*.55,0),(-rx*.5,-ry*.6,0),(rx*.6,-ry*.5,0)]
        for px,py,pz in pts: verts.append((x+px,y+py,z+pz))
        for f in [(0,1,2),(0,2,3),(0,3,4),(0,4,1),(1,5,2),(2,6,3),(3,7,4),(4,8,1),
                  (1,8,5),(2,5,6),(3,6,7),(4,7,8),(5,8,6),(6,8,7)]:
            faces.append(tuple(base+k for k in f))
    mesh=mesh_asset("SM_Shore_GlacialBoulders",verts,faces,material,False)
    place_mesh("Shore | glacial boulders",mesh)

def main():
    log("Creating new independent map: "+LEVEL)
    unreal.EditorAssetLibrary.make_directory(ROOT+"/Maps")
    unreal.EditorLevelLibrary.new_level(LEVEL)
    snow=make_material("M_Taiga_Snow",unreal.LinearColor(.66,.75,.81,1),.96,0,.035)
    ice=make_material("M_Taiga_BlueIce",unreal.LinearColor(.025,.105,.17,1),.22,.04,.018)
    trees=make_material("M_Taiga_Spruce",unreal.LinearColor(.012,.055,.041,1),.9,0,.025)
    stone=make_material("M_Taiga_Granite",unreal.LinearColor(.19,.23,.25,1),.93,0,.025)

    log("Building glacial terrain mesh...")
    tv,tf=make_grid(-21000,21000,-21000,21000,64,64,height)
    terrain=mesh_asset("SM_GlacialBasin_Terrain",tv,tf,snow,True)
    place_mesh("Landscape | snowy Siberian glacial basin",terrain)

    log("Building frozen lake...")
    def inside(x,y):
        u,v=x/16800.0,y/13000.0
        a=math.atan2(v,u); r=math.sqrt(u*u+v*v)
        edge=1+.035*math.sin(3*a+.4)+.022*math.sin(7*a-1)
        return r<edge
    def ice_z(x,y):
        return 34+8*math.sin(x*.0007)*math.sin(y*.0006)+2.5*math.sin(x*.002+y*.001)
    iv,iff=make_grid(-17000,17000,-13200,13200,72,56,ice_z,inside)
    lake=mesh_asset("SM_FrozenLake_Ice",iv,iff,ice,True)
    place_mesh("Lake | frozen blue ice",lake)

    log("Building taiga forest...")
    build_forest(trees)
    log("Building rocky shoreline...")
    build_rocks(stone)

    log("Setting cinematic winter lighting...")
    sun=unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.DirectionalLight,unreal.Vector(0,0,12000),unreal.Rotator(-18,-32,0))
    sun.set_actor_label("SUN | soft golden winter morning")
    sun_comp=sun.get_component_by_class(unreal.DirectionalLightComponent)
    sun_comp.set_editor_property("intensity",5.0)
    try:
        sun_comp.set_editor_property("light_color",unreal.Color(255,235,210,255))
        sun_comp.set_editor_property("temperature",5200.0)
        sun_comp.set_editor_property("use_temperature",True)
        sun_comp.set_editor_property("cast_shadows",True)
    except Exception as e: log("Some sun settings skipped: "+str(e))
    sky=unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkyLight,unreal.Vector(0,0,9000),unreal.Rotator(0,0,0))
    sky.set_actor_label("SKY | blue snow bounce")
    sky_comp=sky.get_component_by_class(unreal.SkyLightComponent)
    sky_comp.set_editor_property("intensity",1.4)
    try:
        sky_comp.set_editor_property("real_time_capture",True)
        sky_comp.set_editor_property("lower_hemisphere_is_solid_color",True)
        sky_comp.set_editor_property("lower_hemisphere_color",unreal.LinearColor(.035,.055,.085,1))
    except Exception as e: log("Some skylight settings skipped: "+str(e))
    try:
        atmo=unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkyAtmosphere,unreal.Vector(0,0,0),unreal.Rotator(0,0,0))
        atmo.set_actor_label("ATMOSPHERE | crisp arctic air")
    except Exception as e: log("SkyAtmosphere skipped: "+str(e))
    fog=unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.ExponentialHeightFog,unreal.Vector(0,0,0),unreal.Rotator(0,0,0))
    fog.set_actor_label("FOG | distant Siberian haze")
    fc=fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    fc.set_editor_property("fog_density",.0035)
    fc.set_editor_property("fog_height_falloff",.18)
    try:
        fc.set_editor_property("volumetric_fog",True)
        fc.set_editor_property("volumetric_fog_scattering_distribution",.25)
        fc.set_editor_property("volumetric_fog_albedo",unreal.Color(190,210,235,255))
        fc.set_editor_property("volumetric_fog_extinction_scale",.12)
    except Exception as e: log("Some volumetric fog settings skipped: "+str(e))
    pp=unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PostProcessVolume,unreal.Vector(0,0,0),unreal.Rotator(0,0,0))
    pp.set_actor_label("POST PROCESS | cinematic winter grade")
    pp.set_actor_enable_collision(False)
    pp.set_editor_property("b_unbound",True)
    settings=pp.get_editor_property("settings")
    try:
        settings.set_editor_property("override_auto_exposure_min_brightness",True)
        settings.set_editor_property("override_auto_exposure_max_brightness",True)
        settings.set_editor_property("auto_exposure_min_brightness",.8)
        settings.set_editor_property("auto_exposure_max_brightness",1.15)
        settings.set_editor_property("override_bloom_intensity",True)
        settings.set_editor_property("bloom_intensity",.22)
        settings.set_editor_property("override_vignette_intensity",True)
        settings.set_editor_property("vignette_intensity",.22)
        settings.set_editor_property("override_temperature",True)
        settings.set_editor_property("temperature",6500.0)
        pp.set_editor_property("settings",settings)
    except Exception as e: log("Post process settings partially skipped: "+str(e))
    unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(0,-17400,900),unreal.Rotator(0,90,0))
    unreal.EditorLevelLibrary.save_current_level()
    unreal.EditorAssetLibrary.save_directory(ASSET_FOLDER,only_if_is_dirty=False,recursive=True)
    log("SUCCESS: new taiga lake level saved at "+LEVEL)
    log("Generated meshes are static assets; previous maps and backups were not touched.")

log("SCRIPT STARTED — Unreal Python is executing the taiga lake generator.")
try:
    main()
except Exception as e:
    unreal.log_error("[SIBERIAN FISHING] BUILD FAILED: "+repr(e))
    raise
