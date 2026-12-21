# SIBERIAN FISHING — procedural winter lake generator for UE 5.9
# Creates a NEW level only: /Game/SF/Maps/L_SiberianLake_Procedural
# It never edits or deletes existing maps.
# Requires the built-in Procedural Mesh Component plugin (enabled in the project file).

import unreal, math, random

random.seed(7319)
LEVEL = "/Game/SF/Maps/L_SiberianLake_Procedural_V2"
ROOT = "/Game/SF"
PROC = unreal.ProceduralMeshComponent

def log(s):
    unreal.log("[SIBERIAN FISHING] " + str(s))

def make_material(name, color, roughness, metallic=0.0, noise_scale=1.0, noise_strength=0.0):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
    path = ROOT + "/Materials/" + name
    # Avoid noisy LoadAsset failed errors for assets that do not exist yet.
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        m = assets.load_asset(path)
        if m:
            return m
        raise RuntimeError("Material exists but could not be loaded: " + path)
    log("Creating material: " + name)
    m = tools.create_asset(name, ROOT + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    if not m:
        raise RuntimeError("Cannot create material " + name + " in " + ROOT + "/Materials")
    base = unreal.MaterialEditingLibrary.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, 0)
    base.set_editor_property("parameter_name", "Tint")
    base.set_editor_property("default_value", color)
    rough = unreal.MaterialEditingLibrary.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 180)
    rough.set_editor_property("parameter_name", "Roughness")
    rough.set_editor_property("default_value", roughness)
    unreal.MaterialEditingLibrary.connect_material_property(base, "", unreal.MaterialProperty.MP_BASE_COLOR)
    unreal.MaterialEditingLibrary.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    if noise_strength > 0:
        tc = unreal.MaterialEditingLibrary.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 400)
        mul = unreal.MaterialEditingLibrary.create_material_expression(m, unreal.MaterialExpressionMultiply, -700, 400)
        mul.set_editor_property("const_b", noise_scale)
        unreal.MaterialEditingLibrary.connect_material_expressions(mul, "A", tc, "")
        noise = unreal.MaterialEditingLibrary.create_material_expression(m, unreal.MaterialExpressionNoise, -500, 400)
        noise.set_editor_property("scale", 4.0)
        unreal.MaterialEditingLibrary.connect_material_expressions(noise, "Position", mul, "")
        nscale = unreal.MaterialEditingLibrary.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 300)
        nscale.set_editor_property("const_b", noise_strength)
        unreal.MaterialEditingLibrary.connect_material_expressions(nscale, "A", noise, "")
        add = unreal.MaterialEditingLibrary.create_material_expression(m, unreal.MaterialExpressionAdd, 0, 0)
        unreal.MaterialEditingLibrary.connect_material_expressions(add, "A", base, "")
        unreal.MaterialEditingLibrary.connect_material_expressions(add, "B", nscale, "")
        unreal.MaterialEditingLibrary.connect_material_property(add, "", unreal.MaterialProperty.MP_BASE_COLOR)
    unreal.MaterialEditingLibrary.recompile_material(m)
    assets.save_loaded_asset(m)
    return m

def spawn_proc(label, location, material, collision=False):
    # UE Python does not expose Actor.add_component_by_class on every Actor wrapper.
    # Construct the component with the actor as its Outer and make it the root.
    a = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.Actor, location, unreal.Rotator(0,0,0))
    if not a:
        raise RuntimeError("Could not spawn actor for " + label)
    a.set_actor_label(label)
    c = unreal.new_object(PROC, outer=a, name="GeneratedProceduralMesh")
    if not c:
        raise RuntimeError("Could not create ProceduralMeshComponent for " + label)
    a.set_editor_property("root_component", c)
    c.set_editor_property("mobility", unreal.ComponentMobility.STATIC)
    c.register_component()
    c.set_material(0, material)
    c.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS if collision else unreal.CollisionEnabled.NO_COLLISION)
    return a, c

def mesh_section(comp, idx, verts, tris, uvs=None, collision=False):
    normals = []
    uv = uvs if uvs else [unreal.Vector2D(0,0) for _ in verts]
    cols = [unreal.LinearColor(1,1,1,1) for _ in verts]
    tangents = []
    comp.create_mesh_section_linear_color(idx, verts, tris, normals, uv, [], [], [], cols, tangents, collision, False)

def height(x, y):
    # World is 42 km across. Asymmetric glacial basin, rolling forest ridges.
    u, v = x/21000.0, y/21000.0
    ang = math.atan2(v, u)
    rad = math.sqrt((u/0.79)**2 + (v/0.62)**2)
    warp = 0.045*math.sin(3*ang+0.7) + 0.025*math.sin(7*ang-1.1)
    d = rad - (1.0 + warp)
    n = (math.sin(x*.00043+math.sin(y*.00019))*0.48 +
         math.sin(y*.00031+x*.00013)*0.27 +
         math.sin(x*.0011-y*.0009)*0.12)
    if d < 0:
        t = min(1.0, max(0.0, -d/0.72))
        dep = 240 + 2500*(t**0.82)
        dep += 180*math.exp(-(((u+0.14)/0.18)**2 + ((v-.02)/.30)**2))
        return -dep + n*24
    return 40 + d*1500 + max(0,d-.2)*700 + n*240

def grid_mesh(xmin, xmax, ymin, ymax, nx, ny, fn, clip=None):
    verts, uvs, tris = [], [], []
    for j in range(ny+1):
        y = ymin + (ymax-ymin)*j/ny
        for i in range(nx+1):
            x = xmin + (xmax-xmin)*i/nx
            z = fn(x,y)
            verts.append(unreal.Vector(x,y,z))
            uvs.append(unreal.Vector2D(i/nx*18,j/ny*18))
    for j in range(ny):
        for i in range(nx):
            x = xmin + (xmax-xmin)*(i+.5)/nx
            y = ymin + (ymax-ymin)*(j+.5)/ny
            if clip and not clip(x,y):
                continue
            a=j*(nx+1)+i; b=a+1; c=a+nx+1; d=c+1
            tris.extend([a,c,b,b,c,d])
    return verts,tris,uvs

def add_cylinder(v,t, p0,p1,r0,r1,sides=7):
    dx=p1[0]-p0[0]; dy=p1[1]-p0[1]; dz=p1[2]-p0[2]
    length=math.sqrt(dx*dx+dy*dy+dz*dz) or 1
    ux,uy,uz=dx/length,dy/length,dz/length
    ax,ay,az=(0,0,1) if abs(uz)<.92 else (0,1,0)
    px=uy*az-uz*ay; py=uz*ax-ux*az; pz=ux*ay-uy*ax
    pl=math.sqrt(px*px+py*py+pz*pz) or 1
    px,py,pz=px/pl,py/pl,pz/pl
    qx=uy*pz-uz*py; qy=uz*px-ux*pz; qz=ux*py-uy*px
    base=len(v)
    for center,r in [(p0,r0),(p1,r1)]:
        for k in range(sides):
            a=2*math.pi*k/sides
            v.append(unreal.Vector(center[0]+r*(px*math.cos(a)+qx*math.sin(a)),
                                   center[1]+r*(py*math.cos(a)+qy*math.sin(a)),
                                   center[2]+r*(pz*math.cos(a)+qz*math.sin(a))))
    for k in range(sides):
        n=(k+1)%sides
        t.extend([base+k,base+n,base+sides+k,base+n,base+sides+n,base+sides+k])

def build_forest(bark_mat, needle_mat, snow_mat):
    # Mesh-based procedural spruce silhouettes: tapered trunks, irregular boughs,
    # hundreds of needle-cluster triangles and snow-catching upper branch surfaces.
    bark_actor,bark=spawn_proc("Taiga | spruce trunks and branches",unreal.Vector(0,0,0),bark_mat)
    needle_actor,needles=spawn_proc("Taiga | dense spruce needle clusters",unreal.Vector(0,0,0),needle_mat)
    snow_actor,snow=spawn_proc("Taiga | snow resting on boughs",unreal.Vector(0,0,0),snow_mat)
    bv,bt,nv,nt,sv,st=[],[],[],[],[],[]
    count=0
    # irregular clusters on the far shore; leave an open fishing access corridor.
    for row in range(4):
        for col in range(24):
            ang=2*math.pi*col/24 + random.uniform(-.11,.11)
            radius=random.uniform(14800,20200) + row*850
            x=math.cos(ang)*radius + random.uniform(-700,700)
            y=math.sin(ang)*radius*.76 + random.uniform(-650,650)
            # opening near southern access/starting point
            if y < -14500 and abs(x)<5200: continue
            if math.sqrt((x/16800)**2+(y/13000)**2)<1.02: continue
            h=random.uniform(900,1850)
            z=max(0,height(x,y))+15
            add_cylinder(bv,bt,(x,y,z),(x+random.uniform(-35,35),y+random.uniform(-35,35),z+h),random.uniform(18,34),4,8)
            # 9-13 whorls, each with 5-7 drooping boughs.
            whorls=random.randint(8,11)
            for w in range(whorls):
                wz=z+h*(.25+.68*w/whorls)
                radius_bough=(h*.30)*(1-w/whorls)**.85
                for b in range(random.randint(5,6)):
                    a=2*math.pi*b/6 + w*.41 + random.uniform(-.2,.2)
                    length=radius_bough*random.uniform(.72,1.12)
                    ex=x+math.cos(a)*length
                    ey=y+math.sin(a)*length
                    ez=wz-length*random.uniform(.16,.27)
                    thick=random.uniform(5,10)
                    add_cylinder(bv,bt,(x,y,wz),(ex,ey,ez),thick,2,5)
                    # needle sprays: layered triangular cards following each bough
                    for q in range(5):
                        f=.18+q*.16
                        cx=x+(ex-x)*f; cy=y+(ey-y)*f; cz=wz+(ez-wz)*f
                        spread=length*(.12+.05*random.random())
                        for side in (-1,1):
                            sx=-math.sin(a)*spread*side
                            sy= math.cos(a)*spread*side
                            base=len(nv)
                            nv.extend([unreal.Vector(cx,cy,cz),
                                       unreal.Vector(cx+math.cos(a)*spread*.45+sx,cy+math.sin(a)*spread*.45+sy,cz-12),
                                       unreal.Vector(cx+math.cos(a)*spread*.95,cy+math.sin(a)*spread*.95,cz-22)])
                            nt.extend([base,base+1,base+2])
                    # snow cap strips on upper-facing boughs
                    if w > whorls*.45 and random.random()<.58:
                        base=len(sv)
                        sv.extend([unreal.Vector(x,y,wz+7),unreal.Vector(ex,y+(ey-y)*.8,ez+14),
                                   unreal.Vector(x+(ex-x)*.55-(ey-y)*.05,y+(ey-y)*.55+(ex-x)*.05,wz+11)])
                        st.extend([base,base+1,base+2])
            count+=1
    mesh_section(bark,0,bv,bt,collision=False)
    mesh_section(needles,0,nv,nt,collision=False)
    mesh_section(snow,0,sv,st,collision=False)
    log("Generated spruce trees: "+str(count))

def build_rocks(material):
    actor,comp=spawn_proc("Shore | irregular glacial boulders",unreal.Vector(0,0,0),material)
    v,t=[],[]
    for i in range(110):
        a=random.uniform(0,2*math.pi)
        r=random.uniform(11800,16400)
        x=math.cos(a)*r; y=math.sin(a)*r*.74
        if math.sqrt((x/16800)**2+(y/13000)**2)<1.01: continue
        z=max(0,height(x,y))+random.uniform(5,35)
        rx,ry,rz=[random.uniform(35,180) for _ in range(3)]
        base=len(v)
        # faceted but irregular icosa-like boulder with a flattened base
        pts=[(0,0,rz), (rx,0,rz*.25), (0,ry,rz*.3),(-rx,0,rz*.2),(0,-ry,rz*.28),
             (rx*.55,ry*.6,0),(-rx*.6,ry*.55,0),(-rx*.5,-ry*.6,0),(rx*.6,-ry*.5,0)]
        for px,py,pz in pts: v.append(unreal.Vector(x+px,y+py,z+pz))
        faces=[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(1,5,2),(2,6,3),(3,7,4),(4,8,1),
               (1,8,5),(2,5,6),(3,6,7),(4,7,8),(5,8,6),(6,8,7)]
        for f in faces:t.extend([base+f[0],base+f[1],base+f[2]])
    mesh_section(comp,0,v,t,collision=False)

def build_ice(material, snow_material):
    # Broad irregular lake skin with subtle undulation; separate snow drifts on top.
    def inside(x,y):
        u,v=x/16800.0,y/13000.0
        a=math.atan2(v,u); r=math.sqrt(u*u+v*v)
        edge=1.0 + .035*math.sin(3*a+.4)+.022*math.sin(7*a-1.0)
        return r < edge
    def ice_z(x,y):
        return 34 + 8*math.sin(x*.0007)*math.sin(y*.0006) + 2.5*math.sin(x*.002+y*.001)
    a,c=spawn_proc("Lake | thick clear blue ice surface",unreal.Vector(0,0,0),material,True)
    v,t,uv=grid_mesh(-17000,17000,-13200,13200,128,100,ice_z,inside)
    mesh_section(c,0,v,t,uv,True)
    # Snow drifts are mesh ribbons and patches, not a single flat white disc.
    sv,st=[],[]
    for i in range(95):
        x=random.uniform(-15000,15000); y=random.uniform(-11200,11200)
        if not inside(x,y): continue
        rx=random.uniform(180,850); ry=rx*random.uniform(.3,.85)
        base=len(sv); seg=12
        for ring in range(2):
            for k in range(seg):
                an=2*math.pi*k/seg
                rr=1 if ring==0 else .45
                px=x+math.cos(an)*rx*rr; py=y+math.sin(an)*ry*rr
                pz=ice_z(px,py)+2+(8 if ring else 0)
                sv.append(unreal.Vector(px,py,pz))
        for k in range(seg):
            n=(k+1)%seg
            st.extend([base+k,base+n,base+seg+n,base+k,base+seg+n,base+seg+k])
    mesh_section(c,1,sv,st,collision=False)
    # Use separate snow mesh material on the drifts where supported.
    c.set_material(1,snow_material)

def main():
    if not hasattr(unreal, "ProceduralMeshComponent"):
        raise RuntimeError("Procedural Mesh Component plugin is not loaded. Restart UE after enabling it in the .uproject.")
    unreal.EditorAssetLibrary.make_directory(ROOT + "/Maps")
    unreal.EditorAssetLibrary.make_directory(ROOT + "/Materials")
    log("Creating new level: " + LEVEL + " (previous failed level is left untouched)")
    unreal.EditorLevelLibrary.new_level(LEVEL)
    log("Creating material set...")
    snow=make_material("M_Snow_Powder",unreal.LinearColor(.72,.80,.86,1),.94,0,2.0,.045)
    ice=make_material("M_Ice_Glacial",unreal.LinearColor(.035,.12,.19,1),.19,.04,3.0,.018)
    earth=make_material("M_Tundra_SnowGround",unreal.LinearColor(.31,.37,.38,1),.98,0,2.0,.06)
    bark=make_material("M_Spruce_Bark",unreal.LinearColor(.105,.060,.036,1),.91,0,2.0,.02)
    needles=make_material("M_Spruce_Needles",unreal.LinearColor(.018,.075,.058,1),.88,0,3.0,.035)
    boulder=make_material("M_Granite_SnowStone",unreal.LinearColor(.20,.24,.25,1),.91,0,2.0,.045)
    log("Materials ready. Building terrain mesh...")
    terrain_actor,terrain=spawn_proc("Landscape | glacial basin and rolling taiga",unreal.Vector(0,0,0),earth,True)
    v,t,uv=grid_mesh(-21000,21000,-21000,21000,128,128,height)
    mesh_section(terrain,0,v,t,uv,True)
    log("Terrain mesh created. Building lake ice...")
    build_ice(ice,snow)
    log("Ice created. Building taiga...")
    build_forest(bark,needles,snow)
    log("Taiga created. Building shore rocks...")
    build_rocks(boulder)
    log("Environment geometry complete. Adding lighting...")
    # Winter lighting and atmospheric depth.
    sun=unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.DirectionalLight,unreal.Vector(0,0,8000),unreal.Rotator(-24,-38,0))
    sun.set_actor_label("Winter sun | soft overcast")
    sunc=sun.get_component_by_class(unreal.DirectionalLightComponent)
    sunc.set_editor_property("intensity",3.0)
    sunc.set_editor_property("light_color",unreal.LinearColor(.72,.82,1,1))
    sky=unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkyLight,unreal.Vector(0,0,5000),unreal.Rotator(0,0,0))
    sky.set_actor_label("Cold sky fill")
    skyc=sky.get_component_by_class(unreal.SkyLightComponent)
    skyc.set_editor_property("intensity",1.0)
    try:
        unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkyAtmosphere,unreal.Vector(0,0,0),unreal.Rotator(0,0,0))
    except Exception: pass
    fog=unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.ExponentialHeightFog,unreal.Vector(0,0,0),unreal.Rotator(0,0,0))
    fog.set_actor_label("Siberian winter distance haze")
    fc=fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    fc.set_editor_property("fog_density",0.012)
    fc.set_editor_property("fog_height_falloff",0.22)
    try: fc.set_editor_property("volumetric_fog",True)
    except Exception: pass
    unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(0,-16900,850),unreal.Rotator(0,90,0))
    log("Saving generated level...")
    unreal.EditorLevelLibrary.save_current_level()
    unreal.EditorAssetLibrary.save_directory(ROOT, only_if_is_dirty=False, recursive=True)
    log("New level saved: "+LEVEL)
    log("NOTE: this is a procedural environment foundation. For true photorealism, replace generated spruce geometry with licensed high-detail scanned tree assets and author final PBR ice/snow textures.")

try:
    main()
except Exception as e:
    unreal.log_error("[SIBERIAN FISHING] Build failed: "+repr(e))
    raise
