"""Apply the hand-sketch road, estate terraces and horizon to the existing Elevated Plaza."""
from functools import lru_cache
from pathlib import Path
import math
import unreal as u

project = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
source = project / "SourceArt/Environment/ElevatedPlaza/build_plaza_landscape.py"
geometry = {"__name__": "plaza_landscape"}
exec(compile(source.read_text(encoding="utf-8-sig"), str(source), "exec"), geometry)
geometry["build"]()
level = "/Game/map/L_StreetArena_ElevatedPlaza"
world = u.EditorLoadingAndSavingUtils.load_map(level)
sub = u.get_editor_subsystem(u.EditorActorSubsystem)
actors = {a.get_actor_label(): a for a in sub.get_all_level_actors()}
root = geometry["ROOT"]
street = "01_Ground_Street_Z0"
school = "02_Kindergarten_West_Z0"
garden = "03_Estate_Lower_And_Stairs/ResidentialGarden"
cafe = "04_Elevated_Plaza_Plus4m/CafeTerrace"
quarter = "08_OuterQuarter"
skyline = "09_Skyline"
cube = "/Engine/BasicShapes/Cube"


@lru_cache(None)
def asset(path):
    obj = u.load_asset(path)
    if not obj:
        raise RuntimeError(path)
    return obj


def material(name):
    return asset(f"{root}/Materials/MI_Hav_{name}")


def place(name, folder, mesh, n, e, z, scale=(1,1,1), yaw=0, solid=False, mat=None):
    obj = sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(100*n,100*e,100*z),u.Rotator(yaw=yaw))
    obj.set_actor_label(name)
    obj.set_folder_path(folder)
    obj.set_actor_scale3d(u.Vector(*scale))
    comp = obj.static_mesh_component
    comp.set_static_mesh(asset(mesh if mesh.startswith("/") else f"{root}/Meshes/SM_{mesh}"))
    comp.set_collision_profile_name("BlockAll" if solid else "NoCollision")
    if mat:
        comp.set_material(0,material(mat))
    return obj


def slab(name,folder,n,e,z,dn,de,height,mat,solid=False,yaw=0):
    return place(name,folder,cube,n,e,z+height/2,(dn,de,height),yaw,solid,mat)


def move_group(names,old,new,yaw=0,dz=0):
    angle=math.radians(yaw)
    for name in names:
        a=actors[name]
        p=a.get_actor_location()
        x,y=p.x/100-old[0],p.y/100-old[1]
        pos=u.Vector(100*(new[0]+x*math.cos(angle)-y*math.sin(angle)),
                     100*(new[1]+x*math.sin(angle)+y*math.cos(angle)),p.z+100*dz)
        rot=a.get_actor_rotation()
        rot.yaw+=yaw
        a.set_actor_location_and_rotation(pos,rot,False,False)


def matching(*prefixes):
    return [name for name in actors if name.startswith(prefixes)]


def remove(names):
    for name in names:
        if not sub.destroy_actor(actors[name]):
            raise RuntimeError(name)


def station(distance,side=0):
    n,e=geometry["cross_section"](distance,side)
    return 11.5+n,-2.45+e


def rail(name,folder,n,e,z,length,yaw):
    slab(name+"_Base",folder,n,e,z,length,.34,.28,"PlazaSandstone",True,yaw)
    slab(name+"_Cap",folder,n,e,z+.88,length+.1,.29,.10,"Limestone",True,yaw)
    count=max(1,round(length/1.22))
    angle=math.radians(yaw)
    for i in range(count+1):
        off=length*(i/count-.5)
        slab(name+f"_Post_{i}",folder,n+off*math.cos(angle),e+off*math.sin(angle),
             z+.26,.16,.17,.64,"TealTank",True,yaw)


def tree(name,folder,n,e,z,height,yaw=0,solid=False):
    place(name+"_Trunk",folder,"/Game/LevelPrototyping/Meshes/SM_Cylinder",n,e,z,
          (height*.074,height*.074,height*.63),yaw,solid,"TreeBark")
    place(name+"_Canopy",folder,"TreeCrown",n,e,z+height*.67,
          (height*.75,height*.65,height*.66),yaw)


def street_pass():
    remove(["Street_AsphaltCarriageway","Street_Sidewalk_West","Street_Sidewalk_East"]
           +matching("Street_CenterDash_"))
    place("Street_HandDrawnElbow",street,"StreetElbow",11.5,-2.45,0,solid=True)
    move_group(matching("Street_Crosswalk_"),(-2.16,-1.82),(-2.16,-2.45),-8.5)
    for s in range(-83,69,5):
        if -17<=s<=-9:
            continue
        n,e=station(s)
        slab(f"Street_Dash_{s+90:03}",street,n,e,.034,2.1,.15,.009,
             "MarkYellow",yaw=22 if s>0 else 0)
    move_group(matching("Kinder_Gate_"),(-2.2,-10),(-2.2,-11.07),-8.5)
    move_group(["Kinder_FrontWall_N"],(11.5,-8.8),(10.1,-11.16),-8.5)
    move_group(["Kinder_FrontWall_S"],(-23,-11.8),(-20.8,-11.16),-8.5)
    for i,n in enumerate((6.5,2.8,-7.2,-11)):
        a=actors[f"Kinder_Bollard_{i}"]
        a.set_actor_location(u.Vector(100*n,-924,a.get_actor_location().z),False,False)
    move_group(["EstateGate_StoneArch"],(-1.8,4.2),(-1.8,5.12),-8.5)
    move_group(matching("EstateGate_GuardBooth","EstateGate_BoothRoof","GuardBooth_"),
               (-9.2,4.2),(-9.2,6.35),-8.5)
    move_group(matching("NW_StreetBlock4F_"),(33,-8.5),(33,-11.3),-6)
    for car,s,side,old in [("Turq",3.9,-4.55,(10.5,-4.8)),
                          ("Yellow",-25.4,4.25,(-13.5,1.6)),
                          ("Red",26.5,4.48,(25.5,4.2))]:
        move_group(matching("Car_Havana_"+car+"_","Car_"+car+"_Trim"),
                   old,station(s,side),(22 if s>0 else 0)-8.5)
    # A row of street trees turns with the west curb, making the bend legible at eye level.
    for i,s in enumerate((8,29,46,61)):
        n,e=station(s,-8.15)
        tree("Elbow_Tree_"+str(i),street,n,e,.16,5.9+i%2,27*i,True)


def estate_pass():
    place("Residential_GardenPodium",garden,"ResidentialTerrace",11.7,19.8,0,solid=True)
    place("Residential_GardenSteps",garden,"GardenSteps",15.6,14.22,0,yaw=90,solid=True)
    move_group(matching("Estate_NorthStreetBldg_3F_"),(28,22.5),(29.2,30.5),13,2.4)
    for name,n,h in [("Estate_Tower1_20F",39.5,56),("Estate_Tower2_12F",23.5,36)]:
        move_group(matching(name+"_"),(n,50),(n,50),dz=2.4)
    rail("Court_South",garden,11.95,34,2.4,26,90)
    rail("Court_StairLeft",garden,18.78,20,2.4,.92,0)
    tree("Court_Olive",garden,14.6,33,2.4,5.2,47,True)
    tree("Court_Linden",garden,17.5,61.3,2.4,6.9,141,True)
    for i,e in enumerate((26.6,36.4)):
        slab(f"Court_Bench{i}_Stone",garden,13.1,e,2.4,.63,2.65,.39,"PlazaSandstone",True)
        slab(f"Court_Bench{i}_Seat",garden,13.1,e,2.79,.77,2.8,.11,"TealTank",True)
    slab("Cafe_RetainingWall",cafe,-27.25,56.2,4,12.5,12.8,1.62,"PlazaSandstone",True)
    slab("Cafe_TerraceCap",cafe,-27.25,56.2,5.62,12.5,12.8,.18,"Limestone",True)
    place("Cafe_ShortStair",cafe,"CafeSteps",-17.21,55.35,4,yaw=180,solid=True)
    move_group(matching("Prop_Table_","Prop_Umbrella"),(0,0),(0,0),dz=1.8)
    rail("Cafe_West",cafe,-27.25,50.04,5.8,12.0,0)
    rail("Cafe_East",cafe,-27.25,62.37,5.8,12.0,0)
    for side,e,length in [("L",50.95,1.85),("R",60.55,3.65)]:
        rail("Cafe_Entry_"+side,cafe,-21.2,e,5.8,length,90)
    # The towers frame the upper courtyard. Stack facade panels at each tower's real floor spacing.
    blocks=[("N1",39.5,50,2.4,11.5,24,56),("N2",23.5,50,2.4,11.5,24,36),
            ("S3",-40.5,34,0,9.5,20.5,42),("S4",-40.5,55,0,9.5,16,40)]
    for label,n,e,z,dn,de,h in blocks:
        for face,x,y,yaw,span in [("W",n,e-de/2-.09,0,dn),("E",n,e+de/2+.09,180,dn),
                                  ("N",n+dn/2+.09,e,90,de),("S",n-dn/2-.09,e,270,de)]:
            for half in range(2):
                place(f"Tower_{label}_{face}_{half}",garden,"TowerFacade",x,y,z+half*h/2,
                      (span/17.1,1,h/48.0),yaw)
    place("Property_UpperWindowsEast","04_Elevated_Plaza_Plus4m","TowerBay",
          -19.69,45.7,7.28,(1,.9,.65),90)


def backdrop():
    # Keep the residential foreground warm, then reduce contrast across the two relief layers.
    actors["World_BaseGround"].static_mesh_component.set_material(0,material("DistantGround"))
    slab("Horizon_Land",skyline,0,0,-5.2,760,760,4.8,"DistantGround")
    rows=[
        # north, east, yaw, facade width, building height, facade material
        (46,-10,22,.94,.83,"StuccoCoral"),(55,-4,25,.98,1.03,"StuccoCream"),
        (65.8,-4.5,22,1.0,.9,"StuccoBlue"),(72,3,30,1.04,1.06,"StuccoPeach"),
        (67,41,21,1.22,.86,"StuccoCream"),(81,29,7,1.16,1.04,"StuccoPeach"),
        (83,12,22,1.12,.95,"StuccoCoral"),(84,52,18,1.1,.9,"StuccoBlue"),
        (47,-30,2,1.17,.88,"StuccoPeach"),(50,-47,-4,1.1,1.10,"StuccoCream"),
        (44,-64,12,1.18,.88,"StuccoYellow"),(23,-71,84,1.26,.87,"StuccoBlue"),
        (6,-75,87,1.18,1.15,"StuccoPeach"),(-9,-73,90,1,1.03,"StuccoCream"),
        (-24,-76,95,1.13,.83,"StuccoCoral"),(-41,-68,80,1.1,1.09,"StuccoBlue"),
        (-50,-45,174,1.06,.81,"StuccoCream"),(-50,-25,176,1.10,.95,"StuccoPeach"),
        (-61,-14,6,1.06,1.16,"StuccoCoral"),(-65,12,176,1.25,.89,"StuccoYellow"),
        (-76,-5,180,1.2,1.04,"StuccoCream"),(-79,12,178,1.1,.91,"StuccoPeach"),
        (-54,75,90,1.18,.96,"StuccoYellow"),(-15,84,82,1.4,1.0,"StuccoPeach"),
        (10,86,106,1.26,.85,"StuccoCream"),(39,83,82,1.27,1.16,"StuccoBlue")]
    for i,(n,e,yaw,w,h,col) in enumerate(rows):
        place(f"Quarter_House_{i:02}",quarter,"QuarterApartments" if i%4==1 else "QuarterHouse",
              n,e,-.36,(w,1,h),yaw,solid=abs(n)<80 and abs(e)<80,mat=col)
    place("Hillside_BellTower",quarter,"Belvedere",76.5,-4,-.38,(1.15,1.15,.96),12,True)
    # Plane edge cannot be seen through the road exits.
    for i,(n,e,h) in enumerate([(42,-21,8),(52,2.1,6.8),(62,6,7.1),(75,14,8.4),
             (79,37,9),(49,-36,9),(43,-55,8),(35,-67,9),(15,-74,9),
             (-1,-74,7),(-17,-73,8),(-34,-70,9),(-48,-56,9),(-58,-38,8),(-57,-17,8),
             (-69,-10,8),(-73,3.5,8.6),(-64,22,9),(-50,65,9),(27,76,8.6)]):
        tree(f"Outer_Tree_{i:02}",quarter,n,e,-.36,h,i*29)
    ridges=[(168,-11,89,1.62,1.27,1.14),(91,-168,41,1.28,1.12,1.03),
            (-83,-178,142,1.68,1.3,1.18),(-179,6,88,1.62,1.12,.98),
            (40,184,2,2.08,1.46,1.09),(-117,142,38,1.36,1.22,.98)]
    for i,(n,e,yaw,sx,sy,sz) in enumerate(ridges):
        place(f"Skyline_Ridge_{i}",skyline,"HorizonRidge",n,e,-1.7,(sx,sy,sz),yaw)
    for i,(n,e,yaw,sx,sz) in enumerate([(112,-25,83,1.5,.50),(22,-120,2,1.34,.62),
                                         (-115,2,88,1.57,.49),(4,125,2,1.42,.55)]):
        place(f"Skyline_Foothill_{i}",skyline,"HorizonRidge",n,e,-1.1,(sx,.83,sz),yaw,mat="Foothill")


def planting_and_cafe():
    # A planted belt behind the roofs gives the near hills a scale cue at street level.
    # The asymmetric clumps leave gaps for the school lab, the campanile and the distant ridge.
    for i in range(51):
        a = math.tau*i/51
        wave = math.sin(i*1.81)
        n = (93+5*wave)*math.cos(a)
        e = (90+6*math.cos(i*1.3))*math.sin(a)
        if abs(n)>83 and -9<e<5:continue
        size = .89+.12*wave
        place(f"TreeBelt_{i:02}",quarter,"WoodedCopse",n,e,-.38,
              (size*1.08,size,size*(.91+.12*math.sin(i*.81))),math.degrees(a)+90+wave*17)
    for i,(n,e,ang) in enumerate([(55,-66,-28),(43,-78,18),(31,-84,89),(9,-85,89),(-22,-83,90),
            (-40,-79,58),(-53,-64,16),(-52,-40,10),(-72,24,-41),(90,42,-24),(83,-37,10)]):
        place(f"InnerGrove_{i:02}",quarter,"WoodedCopse",n,e,-.38,(.95,.9,1.08),ang)
    # Sighted down the gate approach, on the inside of the bend.
    tower=actors["Hillside_BellTower"]
    tower.set_actor_location(u.Vector(6570,465,-37),False,False)
    tower.set_actor_scale3d(u.Vector(1.12,1.12,1.19))
    for name in matching("Skyline_Ridge_","Skyline_Foothill_"):
        a=actors[name]
        p=a.get_actor_location()
        a.set_actor_location(u.Vector(p.x*1.17,p.y*1.17,p.z),False,False)
        s=a.get_actor_scale3d()
        a.set_actor_scale3d(u.Vector(s.x*1.17,s.y*1.21,s.z*.82))
    remove(matching("Prop_Table_","Prop_Umbrella"))
    for i,(n,e,angle,col) in enumerate([(-24.2,52,19,"StuccoCoral"),(-24.3,59.9,55,"TealTank"),
            (-28.7,53.5,-30,"StuccoBlue"),(-29.4,59.2,17,"StuccoCoral")]):
        obj=place(f"Cafe_ParasolSet_{i}",cafe,"CafeParasolSet",n,e,5.80,yaw=angle)
        comp=obj.static_mesh_component
        for slot in range(comp.get_num_materials()):
            if comp.get_material(slot).get_name()=="MI_Hav_StuccoCoral":
                comp.set_material(slot,material(col))


changed = False
if "Street_HandDrawnElbow" not in actors:
    if "Street_Sidewalk_East" not in actors:
        raise RuntimeError("Expected the two-gate plaza layout.")
    street_pass()
    estate_pass()
    backdrop()
    changed=True
    actors={a.get_actor_label():a for a in sub.get_all_level_actors()}
if "Cafe_ParasolSet_0" not in actors:
    planting_and_cafe()
    changed=True
if changed:
    if not u.EditorLoadingAndSavingUtils.save_map(world,level):
        raise RuntimeError(level)
