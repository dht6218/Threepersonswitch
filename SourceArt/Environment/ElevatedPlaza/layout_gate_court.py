"""Apply the annotated campus and motor-court pass to the existing UE 5.8 level."""
from pathlib import Path
import math
import runpy
import unreal as u

project=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
scripts=project/"SourceArt/Environment/ElevatedPlaza"
models=runpy.run_path(str(scripts/"build_gate_court.py"))
models["build"]()
previous=runpy.run_path(str(scripts/"layout_plaza_landscape.py"))
world,sub,actors,place,slab,move,remove,matching,rail,tree,asset,material,root=(
    previous[k] for k in ("world","sub","actors","place","slab","move_group","remove","matching",
                          "rail","tree","asset","material","root"))
campus="02_Kindergarten_West_Z0/ArrivalCourt"
gallery="02_Kindergarten_West_Z0/SecondFloorGallery"
drive="03_Estate_Lower_And_Stairs/VehicleEntrance"
east="03_Estate_Lower_And_Stairs/EastMotorCourt"
street=previous["street"]
V=lambda x,y,z:u.Vector(x*100,y*100,z*100)


def wall(name,p,q,height):
    n,e=(p[0]+q[0])/2,(p[1]+q[1])/2
    length=math.dist(p,q)
    yaw=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
    slab(name+"_Sockle",campus,n,e,0,length,.52,.35,"PlazaSandstone",True,yaw)
    slab(name+"_Wall",campus,n,e,.35,length,.42,height-.35,"StuccoCoral",True,yaw)
    slab(name+"_Coping",campus,n,e,height,length+.03,.56,.12,"StuccoCream",True,yaw)


def school_gate():
    move(matching("Kinder_Gate_"),(-2.2,-11.07),(-2.2,-17.25))
    remove(["Kinder_FrontWall_N","Kinder_FrontWall_S"]+matching("Kinder_Bollard_"))
    place("School_SetbackCourt",campus,"SchoolArrivalCourt",0,0,0,solid=True)
    sections=[((-37.3,-11.18),(-15.2,-11.18),2.09),
              ((-15.2,-11.18),(-8.95,-17.25),1.68),
              ((-8.95,-17.25),(-6.32,-17.25),1.68),
              ((1.92,-17.25),(3.45,-17.25),1.68),
              ((3.45,-17.25),(8.85,-11.18),1.68),
              ((8.85,-11.18),(15.4,-9.9),2.09)]
    for i,(p,q,h) in enumerate(sections):
        wall(f"Kinder_FoldedWall_{i}",p,q,h)
    for i,n in enumerate((-5.3,-3.75,-2.2,-.65,.9)):
        place(f"Kinder_EntryBollard_{i}",campus,"SchoolBollard",n,-14.7,.16,solid=True)
    for i,(n,e) in enumerate([(-10.15,-13.7),(5.15,-14.0)]):
        place(f"Kinder_ShoulderBollard_{i}",campus,"SchoolBollard",n,e,.16,solid=True)
    booth=place("Kinder_SecurityBooth",campus,"GateWatchHouse",5.95,-18.65,.03,
                (1,1,1),-12,True)
    # Coral and cream identify the campus booth from across the street.
    comp=booth.static_mesh_component
    for i in range(comp.get_num_materials()):
        if comp.get_material(i).get_name()=="MI_Hav_TealTank":
            comp.set_material(i,material("StuccoCoral"))


def school_gallery():
    place("Kinder_NorthGalleryPavilion",gallery,"SchoolGalleryPavilion",8.1,-27.25,0,solid=True)
    place("Kinder_SecondFloorBridge",gallery,"SchoolCoveredBridge",-.94,-25.4,4.05,solid=True)
    place("Kinder_NorthGalleryStair",gallery,"SchoolGallerySteps",7.9,-42.78,0,yaw=90,solid=True)
    place("Kinder_SouthGalleryStair",gallery,"SchoolGallerySteps",-7.27,-40.35,0,yaw=90,solid=True)
    slab("Kinder_SouthLanding",gallery,-7.53,-27.42,3.71,2.18,8.54,.34,"Limestone",True)
    for e in (-30.95,-24.0):
        slab("Kinder_LandingPost_"+str(e),gallery,-7.45,e,0,.43,.45,3.71,"StuccoCoral",True)
    rail("Kinder_LandingEdge",gallery,-6.53,-29.45,4.05,4.18,90)
    rail("Kinder_LandingEnd",gallery,-7.53,-23.28,4.05,1.83,0)
    # Upper portal on the old south facade, behind the gallery landing.
    slab("Kinder_SouthDoorTrim",gallery,-8.47,-25.46,4.05,.14,2.42,2.61,"StuccoCream")
    slab("Kinder_SouthGalleryDoor",gallery,-8.37,-25.46,4.09,.06,2.10,2.37,"TealTank")
    slab("Kinder_SouthDoorMullion",gallery,-8.31,-25.46,4.09,.055,.065,2.37,"BrassTank")
    rail("Kinder_AnnexFrontWest",gallery,4.83,-30.74,4.05,6.34,90)
    rail("Kinder_AnnexFrontEast",gallery,4.83,-22.03,4.05,2.94,90)
    rail("Kinder_AnnexEastEnd",gallery,8.1,-20.52,4.05,6.28,0)
    for i,n in enumerate((5.52,10.44)):
        rail(f"Kinder_AnnexStairReturn_{i}",gallery,n,-34.0,4.05,1.15,0)


def thin_outer_quarter():
    keep={0,1,5,9,16,20,21}
    remove([n for n in matching("Quarter_House_") if int(n.rsplit("_",1)[1]) not in keep])
    # Move the eastern screen of trees behind the expanded estate boundary.
    for name in matching("TreeBelt_","Outer_Tree_","InnerGrove_"):
        p=actors[name].get_actor_location()
        if -38<p.x/100<58 and 65<p.y/100<104:
            move([name],(0,0),(0,28))


def estate_gate():
    # Widen the gap north of the arena into a two-way street and carry the raised garden with its stairs.
    movable=matching("Residential_","Court_","Estate_NorthStreetBldg_3F_","Estate_Tower1_20F_",
                     "Estate_Tower2_12F_","Tower_N1_","Tower_N2_")
    move(movable,(0,0),(10.7,7.6))
    # These two trees are moved as whole trunk/canopy pairs to the new east lawn.
    move(matching("GateTree_N1"),(9.5,9.5),(4.9,93.9))
    move(matching("GateTree_N2"),(14.5,11.2),(-21.8,95.0))
    remove(matching("EstateGate_GuardBooth","EstateGate_BoothRoof","GuardBooth_"))
    place("Estate_VehicleSecurityBooth",drive,"EstateSecurityBooth",4.9,8.8,.16,(1,1,1),0,True)
    place("Estate_MotorGate",drive,"EstateVehicleGate",12.0,10.2,.03,solid=True)
    place("Estate_TwoLaneDrive",drive,"EstateCourtDrive",0,0,0,solid=True)
    actors["Street_HandDrawnElbow"].static_mesh_component.set_static_mesh(asset(f"{root}/Meshes/SM_StreetGateOpening"))
    # An arched pedestrian gate still leads from the crossing to the arena.
    slab("Estate_GuardIsland",drive,4.9,8.8,.04,3.1,3.65,.12,"Sidewalk",True)
    for i,(n,e,yaw) in enumerate([(9.5,12.4,90),(14.65,12.4,-90),(12.15,32.0,90),
            (16.5,40.0,-90),(12.35,57,90),(-7.4,70.45,180),(-22.8,79.3,90),(0,88.45,0)]):
        place(f"Estate_DriveArrow_{i}",drive,"EstateLaneArrow",n,e,.042,yaw=yaw)
    for i,e in enumerate(range(12,66,5)):
        n=12 if e<18 else min(14.35,12+(e-18)*.32)
        slab(f"Estate_LaneDivider_{i}",drive,n,e,.04,.11,2.5,.009,"MarkYellow")
    # Pedestrian crossing between the garden and north edge of the arena.
    for i in range(7):
        slab(f"Estate_GardenCrosswalk_{i}",drive,10.6+i*1.21,24.0,.045,.43,2.8,.01,"MarkWhite")
    # Eight-car lay-by with an end island and estate boundary beyond it.
    for i in range(9):
        slab(f"Estate_ParkingBayLine_{i}",east,-17.5+i*3.42,92.97,.045,.11,5.05,.01,"MarkWhite")
    for i,n in enumerate((-15.79,-12.37,-8.95,-5.53,-2.11,1.31,4.73,8.15)):
        slab(f"Estate_BayStop_{i}",east,n,95.03,.035,1.50,.20,.12,"PlazaSlate",True)
    slab("Estate_EastFoundation",east,2.6,80.9,-.48,85,37.8,.48,"DistantGround",True)
    slab("Estate_EastFootpath",east,-3.6,97.4,0,44.2,2.4,.16,"Sidewalk",True)
    for i,n in enumerate((-19.8,-6,8.4,25.0)):
        tree(f"Estate_EastBoundaryTree_{i}",east,n,99.0,0,5.6+i*.42,i*31,True)
    for i,n in enumerate((-13.1,-4.45,4.2)):
        tree(f"Estate_IslandOlive_{i}",east,n,79.35,.25,4.5+i*.6,i*47,True)
    for i,n in enumerate((-8.9,.15)):
        slab(f"EastGarden_Seat_{i}",east,n,77.3,.25,.60,2.65,.42,"PlazaSandstone",True)
        slab(f"EastGarden_SeatTop_{i}",east,n,77.3,.67,.71,2.8,.085,"TealTank",True)
    rail("Estate_EastBoundary",east,-3.8,98.46,.16,43,0)
    # The existing yellow car occupies a marked space. Chassis and trim share a pivot.
    car=actors["Car_Havana_Yellow_Chassis"]
    p=car.get_actor_location()
    move(matching("Car_Havana_Yellow_","Car_Yellow_Trim"),(p.x/100,p.y/100),(-8.95,92.49),
         90-car.get_actor_rotation().yaw)
    volume=actors["NavMeshBoundsVolume"]
    volume.set_actor_location(V(0,19,4),False,False)
    volume.set_actor_scale3d(u.Vector(65,84,10))


def apply():
    if "Estate_TrafficLoop" in actors:
        return
    school_gate()
    school_gallery()
    thin_outer_quarter()
    estate_gate()
    car=place("Estate_ResidentCar",drive,"EstateTouringCar",-8,.55,.029)
    car.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
    car.tags=["EstateTraffic"]
    traffic=runpy.run_path(str(scripts/"estate_traffic.py"))
    traffic["build_traffic"](u,world,car,drive)
    if not u.EditorLoadingAndSavingUtils.save_map(world,previous["level"]):
        raise RuntimeError("Map save failed")


if __name__=="__main__":
    apply()
