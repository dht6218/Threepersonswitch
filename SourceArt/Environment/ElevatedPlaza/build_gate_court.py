"""Native mesh sources for the school gallery and the estate vehicle entrance. UE units are cm."""
from pathlib import Path
import math
import unreal as u

directory=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/"SourceArt/Environment/ElevatedPlaza"
g={"__name__":"plaza_geometry"}
source=directory/"build_plaza_landscape.py"
exec(compile(source.read_text(encoding="utf-8-sig"),str(source),"exec"),g)
Model, plan, transform, primitives, options=(g[k] for k in ("Model","plan","transform","PRIM","OPT"))
root=g["ROOT"]


def box(m,mat,x,y,z,dx,dy,h):
    m.box(mat,x,y,z,dx,dy,h)


def cylinder(m,mat,x,y,z,r,h,segments=16):
    primitives.append_cylinder(m.part(mat),options,transform(x,y,z),r,h,segments)


def hip_roof(m,x,y,z,length,width,rise):
    # Hipped terracotta roof over a projecting cream fascia. Ridge parallels X.
    a,b=length/2,width/2
    ridge=max(2,a-b*.75)
    m.box("Limestone",x,y,z-12,length,width,12)
    verts=[(-a,-b,0),(-a,b,0),(a,b,0),(a,-b,0),(-ridge,0,rise),(ridge,0,rise)]
    faces=[(0,1,4),(1,2,5),(1,5,4),(2,3,5),(3,0,4),(3,4,5)]
    buf=u.GeometryScriptSimpleMeshBuffers(vertices=[u.Vector(x+i,y+j,z+k) for i,j,k in verts],
                                         triangles=[u.IntVector(*f) for f in faces])
    part=m.part("RoofTerracotta")
    u.GeometryScript_MeshEdits.append_buffers_to_mesh(part,buf)
    u.GeometryScript_Normals.set_per_face_normals(part)
    m.box("StuccoCoral",x,y,z+rise-4,ridge*2+10,12,10)


def balustrade(m,side_y,x0,x1,z):
    x=(x0+x1)/2
    m.box("StuccoCream",x,side_y,z,x1-x0,14,15)
    m.box("TealTank",x,side_y,z+88,x1-x0,12,10)
    count=math.ceil((x1-x0)/38)
    for i in range(count+1):
        m.box("TealTank",x0+(x1-x0)*i/count,side_y,z+15,5,6,73)


def bridge():
    m=Model()
    # Clear span between two second-floor landings; no posts in the yard below.
    m.box("StuccoCoral",0,0,-44,1140,360,32)
    m.box("Limestone",0,0,-12,1140,370,12)
    for y in (-168,168):
        balustrade(m,y,-566,566,0)
        for x in (-550,-275,0,275,550):
            m.box("StuccoYellow",x,y,0,23,23,260)
            m.box("Limestone",x,y,0,31,30,26)
            m.box("Limestone",x,y,232,38,33,22)
        for x in (-412.5,-137.5,137.5,412.5):
            arch=[(x-127,257),(x-127,197)]
            arch += [(x+122*math.cos(t*math.pi/16),195+50*math.sin(t*math.pi/16))
                     for t in range(16,-1,-1)]
            arch += [(x+127,197),(x+127,257)]
            m.profile("StuccoCream",arch,y,21)
        m.box("TealTank",0,y,255,1160,28,20)
    hip_roof(m,0,0,298,1210,438,101)
    return m


def pavilion():
    m=Model()
    # Long axis east-west in world; open loggia on the upper floor.
    m.box("StuccoPeach",0,0,0,680,1370,368)
    m.box("PlazaSandstone",0,0,0,696,1386,42)
    m.box("Limestone",0,0,363,710,1390,42)
    for y in (-640,-330,0,330,640):
        for x in (-313,313):
            m.box("StuccoYellow",x,y,405,32,32,288)
            m.box("Limestone",x,y,657,53,46,34)
    for y in (-450,140,440):
        # Frames on the south facade of the lower annex, directly below the gallery.
        m.box("Limestone",-343,y,68,14,150,184)
        m.box("WindowGlass",-354,y,82,9,126,153)
        m.box("StuccoCream",-361,y,80,5,5,156)
    m.box("StuccoCoral",0,0,688,716,1400,26)
    # Two roof hips break up the silhouette of the larger north landing.
    for y in (-337,337):
        hip_roof(m,0,y,730,790,684,106)
    return m


def booth():
    m=Model()
    m.box("PlazaSandstone",0,0,0,242,278,17)
    m.box("StuccoCream",0,0,17,221,251,85)
    m.box("TealTank",0,0,100,238,266,14)
    m.box("WindowGlass",0,0,114,209,238,111)
    for x in (-104,0,104):
        for y in (-119,119):
            m.box("StuccoCream",x,y,112,7,9,118)
    for x in (-106,106):
        for y in (-44,47):
            m.box("StuccoCream",x,y,112,8,6,115)
    m.box("TealTank",0,0,227,243,278,28)
    m.box("Limestone",0,0,254,260,296,12)
    hip_roof(m,0,0,278,286,308,58)
    for y in (-140,140):
        m.box("BrassTank",0,y,230,62,5,18)
    return m


def bollard():
    m=Model()
    cylinder(m,"PlazaSlate",0,0,0,23,10)
    cylinder(m,"PlazaSandstone",0,0,10,16,68)
    cylinder(m,"MarkYellow",0,0,63,16.6,9)
    cylinder(m,"Limestone",0,0,78,17,8)
    return m


def arrow():
    m=Model()
    plan(m,"MarkWhite",[(-1.5,-.11),(.46,-.11),(.37,-.53),(1.5,0),(.37,.53),(.46,.11),(-1.5,.11)],0,.009)
    return m


def main_street():
    m=Model()
    cs=g["cross_section"]
    def ribbon(stations,left,right,mat,top):
        p=[cs(s,left) for s in stations]+[cs(s,right) for s in reversed(stations)]
        plan(m,mat,p,-.16,top)
    ribbon([-87,0,70],-6.1,6.1,"Asphalt",.02)
    for a,b,mat in [(-8.75,-6.27,"Sidewalk"),(-6.27,-6.1,"Limestone"),
                    (6.1,6.27,"Limestone"),(6.27,8.75,"Sidewalk")]:
        segments=[[-87,0,70]] if a<0 else [[-87,-8.2],[10.5,70]]
        for stations in segments:
            ribbon(stations,a,b,mat,.16)
    ribbon([-8.2,0,10.5],6.1,8.75,"Asphalt",.02)
    return m


def drive():
    m=Model()
    # World-coordinate construction. Two regular lanes feed a turning court at the east end.
    low=[(3.3,3.62),(6.7,9.5),(7.6,15.5),(10.05,24),(10.05,63.5),
         (9.1,65.7),(-24.5,65.7),(-28.4,69.6),(-28.4,91.7),(-24,96.1)]
    high=[(19,6.9),(17.1,10),(16.9,16),(18.75,24),(18.75,91.6),(14.3,96.1)]
    plan(m,"Asphalt",low+high[::-1],-.14,.028)
    # Perimeter curb at the edge behind the stalls and on the two rounded corners.
    island=[(-17.8,77),(-15.8,74.9),(5.8,74.9),(8.4,77.5),(8.4,81.2),
            (5.8,83.8),(-15.8,83.8),(-17.8,81.6)]
    plan(m,"Limestone",island,.028,.23)
    inner=[(-4.7+(x+4.7)*.962,79.35+(y-79.35)*.915) for x,y in island]
    plan(m,"CourtGreen",inner,.23,.25)
    return m


def passenger_car():
    m=g["base"]["motor_trim"]()
    # Chamfered lower body, slanted rear and windscreen; wheel planes match the original car kit.
    silhouette=[(-208,45),(-201,77),(-97,87),(112,90),(209,77),(214,49),(196,32),(-190,32)]
    m.profile("CarTurquoise",silhouette,0,183)
    m.profile("WindowGlass",[(-128,88),(-90,144),(58,144),(100,88)],0,155)
    m.box("StuccoCream",-15,0,140,157,158,9)
    return m


def arrival_court():
    m=Model()
    outline=[(-15.2,-11.16),(-9.0,-16.9),(-7.4,-17.25),(3.4,-17.25),
             (8.8,-11.16),(8.8,-10.35),(-15.2,-10.35)]
    plan(m,"Sidewalk",outline,-.035,.158)
    for x in (-6.05,-3.50,-.95,1.6):
        plan(m,"PlazaSandstone",[(x,-16.7),(x+.09,-16.7),(x+.09,-11),(x,-11)],.158,.163)
    return m


def build():
    import runpy
    for name,archive in [('EstateVehicleGate','estate_portal'),('EstateSecurityBooth','estate_booth')]:
        path=f"{root}/Meshes/SM_{name}"
        if not u.EditorAssetLibrary.does_asset_exist(path):
            runpy.run_path(str(directory/"EstatePortal/bake_portal.py"))["build"](archive,path)
    models=[("SchoolCoveredBridge",bridge),("SchoolGalleryPavilion",pavilion),
            ("SchoolGallerySteps",lambda:g["stair"](405,870,255,24)),
            ("GateWatchHouse",booth),("SchoolBollard",bollard),
            ("EstateLaneArrow",arrow),("StreetGateOpening",main_street),("EstateCourtDrive",drive),
            ("SchoolArrivalCourt",arrival_court),("EstateTouringCar",passenger_car)]
    for name,create in models:
        path=f"{root}/Meshes/SM_{name}"
        if not u.EditorAssetLibrary.does_asset_exist(path):
            create().save(path)


if __name__=="__main__":
    build()
