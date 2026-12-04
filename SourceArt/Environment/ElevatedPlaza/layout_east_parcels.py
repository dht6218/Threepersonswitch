"""Install the three annotated east-edge sites on the completed traffic layout."""
from pathlib import Path
import runpy
import unreal as u

project=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
source=project/"SourceArt/Environment/ElevatedPlaza"
previous=runpy.run_path(str(source/"layout_gate_court.py"))
previous["apply"]()
actors={a.get_actor_label():a for a in previous["sub"].get_all_level_actors()}
place,rail,tree,sub,world=(previous[k] for k in ("place","rail","tree","sub","world"))
folder="03_Estate_Lower_And_Stairs/EastNeighborhood"

def apply():
    runpy.run_path(str(source/"build_east_parcels.py"))["build"]()
    if "EastNeighborhood_Market" in actors:
        return
    place("EastNeighborhood_GroundAndWalks",folder,"EastParcelPaths",0,0,0,solid=True)
    place("EastNeighborhood_Market",folder+"/Market","EastMarketHall",25.8,103,.14,solid=True)
    place("EastNeighborhood_CycleStation",folder+"/CycleStation","EastCycleStation",-6.9,116.15,.15,
          (1.14,1,1),solid=True)
    place("EastNeighborhood_CommunityHouse",folder+"/CommunityHouse","EastCommunityHouse",-47.05,102.4,.15,solid=True)
    place("EastNeighborhood_SeatsAndBeds",folder,"EastParcelFurniture",0,0,0,solid=True)
    # Split the existing boundary run around the new pedestrian link.
    for name,actor in actors.items():
        if name.startswith("Estate_EastBoundary_"):
            sub.destroy_actor(actor)
    for label,lo,hi in (("South",-25.3,-1.94),("North",.94,17.7)):
        rail("EastNeighborhood_Rail"+label,previous["east"],(lo+hi)/2,98.46,.16,hi-lo,0)
    # Move whole clumps once, keeping trunks and crowns together around the new roofline.
    offsets={"TreeBelt_10":(1,6),"TreeBelt_11":(1,7.8),"TreeBelt_12":(.6,4.2),
             "TreeBelt_13":(1.25,9.2),"TreeBelt_14":(-.8,7.8),"TreeBelt_16":(-.8,8.4),
             "Outer_Tree_19_Trunk":(5.75,-10.3),"Outer_Tree_19_Canopy":(5.75,-10.3),
             "Estate_EastBoundaryTree_3_Trunk":(3.7,-9.4),"Estate_EastBoundaryTree_3_Canopy":(3.7,-9.4),
             "Skyline_Foothill_3":(0,32)}
    for name,(dn,de) in offsets.items():
        a=actors[name]
        p=a.get_actor_location()
        a.set_actor_location(u.Vector(p.x+100*dn,p.y+100*de,p.z),False,False)
    for i,(n,e,h) in enumerate(((30.5,117.3,5.5),(13.1,103.2,4.45),(-17.7,115.4,4.4),
                                  (-35.4,93.45,5.65),(-42.65,94.6,4.15),(-57.7,88.9,6.0))):
        tree(f"EastNeighborhood_Shade_{i}",folder,n,e,.15 if i==4 else -.045,h,i*43,True)
    volume=actors["NavMeshBoundsVolume"]
    volume.set_actor_location(u.Vector(0,3300,400),False,False)
    volume.set_actor_scale3d(u.Vector(65,100,10))
    if not u.EditorLoadingAndSavingUtils.save_map(world,previous["previous"]["level"]):
        raise RuntimeError("Could not save east parcels")

if __name__=="__main__":
    apply()
