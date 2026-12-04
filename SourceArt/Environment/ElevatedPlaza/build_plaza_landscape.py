"""Author the street bend, terraces and skyline meshes for the Elevated Plaza map in UE."""
import math
from pathlib import Path
import unreal as ue

# Share the existing area's mesh assembly and material-slot conventions.
source = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
source /= "SourceArt/Environment/ElevatedPlaza/build_street_meshes.py"
base = {"__name__": "street_meshes"}
exec(compile(source.read_text(encoding="utf-8-sig"), str(source), "exec"), base)
Model, transform = base["Model"], base["transform"]
PRIM, OPT, ROOT = base["PRIMITIVES"], base["OPTIONS"], base["ROOT"]
BEND = math.radians(22)
HINGE = (11.5, -2.45)  # UE north, east in metres, relative to the two gates


def plan(model, mat, polygon, bottom, top):
    """Extrude an XY footprint given in metres."""
    pairs = list(zip(polygon, polygon[1:] + polygon[:1]))
    if sum(x*v-u*y for (x,y),(u,v) in pairs) < 0:
        polygon = polygon[::-1]
    PRIM.append_simple_extrude_polygon(
        model.part(mat), OPT, transform(z=100*bottom),
        [ue.Vector2D(100*x, 100*y) for x,y in polygon], height=100*(top-bottom))


def cross_section(distance, sideways):
    # At the hinge the offset lines meet on their angle bisector.
    if distance == 0:
        return -math.tan(BEND/2)*sideways, sideways
    angle = BEND if distance > 0 else 0
    return (distance*math.cos(angle)-sideways*math.sin(angle),
            distance*math.sin(angle)+sideways*math.cos(angle))


def road():
    m = Model()
    def ribbon(mat, left, right, bottom, top):
        stations = (-87, 0, 70)
        poly = [cross_section(s,left) for s in stations]
        poly += [cross_section(s,right) for s in reversed(stations)]
        plan(m, mat, poly, bottom, top)
    ribbon("Asphalt", -6.1, 6.1, -.16, .02)
    for sign in (-1,1):
        ribbon("Sidewalk", sign*6.28, sign*8.75, -.15, .16)
        ribbon("Limestone", sign*6.1, sign*6.28, -.15, .16)
    return m


def courtyard():
    m = Model()
    # Footprint originates at N=11.7 E=19.8. Set the retaining wall back at the bend.
    p = [(0,0),(8.3,0),(34.8,8.9),(34.8,46),(0,46)]
    plan(m, "PlazaSandstone", p, -.04, 2.20)
    plan(m, "Limestone", p, 2.20, 2.33)
    plan(m, "Sidewalk", p, 2.33, 2.4)
    return m


def stair(rise, run, width, steps):
    m = Model()
    for i in range(steps):
        x = (i+.5)*run/steps
        z = rise*(i+1)/steps
        m.box("Limestone", x, 0, 0, run/steps, width, z)
    for side in (-1,1):
        y = side*(width/2+12)
        edge = [(0,0),(run,0),(run,rise+26),(0,26)]
        m.profile("PlazaSandstone",edge,y,24)
        cap = [(0,25),(run,rise+25),(run,rise+34),(0,34)]
        m.profile("Limestone",cap,y,31)
    return m


def house(tall=False):
    m = Model()
    width, depth = (1270,790) if tall else (1110,740)
    floors = 4 if tall else 3
    h = 270*floors
    stucco = "StuccoPeach" if tall else "StuccoYellow"
    m.box(stucco,0,0,0,width,depth,h)
    m.box("PlazaSandstone",0,0,0,width+18,depth+18,52)
    for z in (280,h-32):
        m.box("Limestone",0,0,z,width+27,depth+27,19)
    # Gabled tile roof with the ridge along Y.
    w = width/2+29
    roof = [(-w,h),(-w,h+19),(0,h+170),(w,h+19),(w,h)]
    m.profile("RoofTerracotta",roof,0,depth+71)
    m.box("StuccoCream",width*.27,depth*.21,h+49,75,92,131)
    m.box("RoofTerracotta",width*.27,depth*.21,h+179,93,111,17)
    for side in (-1,1):
        y = side*(depth/2+5)
        for floor in range(floors):
            for column in range(4):
                x = (column-1.5)*width/4.4
                z = floor*270+52
                door = floor==0 and column==1
                if door: z=12
                m.box("Limestone",x,y,z,139,15,201 if door else 156)
                m.box("WindowGlass",x,y+side*9,z+10,113,9,181 if door else 135)
                if floor>0 and column in (0,3):
                    m.box("TealTank",x-77,y,z+6,24,19,145)
                    m.box("TealTank",x+77,y,z+6,24,19,145)
                m.box("Limestone",x,y,z-4,154,31,10)
        # The flank stays visible at a street corner.
        for floor in range(floors):
            for col in (-1,0,1):
                m.box("WindowGlass",side*(width/2+3),col*199,floor*270+70,12,89,127)
    return m


def belvedere():
    m = Model()
    m.box("StuccoPeach",0,0,0,490,490,1430)
    for h,w in [(18,522),(995,508),(1412,565),(1434,531),(1845,570)]:
        m.box("Limestone",0,0,h,w,w,28)
    for x in (-190,190):
        for y in (-190,190):
            m.box("StuccoCream",x,y,1460,67,67,385)
    for sign in (-1,1):
        for z in (480,880):
            m.box("WindowGlass",0,sign*246,z,74,8,189)
            m.box("WindowGlass",sign*246,0,z,8,74,189)
        m.disc("BrassTank",0,sign*250,1203,94,94,17)
        m.disc("Limestone",0,sign*262,1203,79,79,9)
        m.box("DarkSteel",0,sign*269,1199,7,7,61)
        m.box("DarkSteel",20,sign*269,1199,43,7,7)
    PRIM.append_cone(m.part("RoofTerracotta"), OPT, transform(z=1873), 408, 26, 296, 4, 0)
    PRIM.append_cylinder(m.part("BrassTank"), OPT, transform(z=2168), 9, 96, 8)
    return m


def tower_bay():
    # Place an entire two-floor bay in one draw section per material.
    m = Model()
    for z in (42,342):
        for x in (-132,132):
            m.box("WindowGlass",x,0,z,122,10,142)
            m.box("Limestone",x,-7,z-7,150,24,11)
            m.box("StuccoCream",x,-6,z,5,6,141)
    m.box("PlazaSandstone",0,0,582,558,17,12)
    return m


def tower_facade():
    panel = tower_bay()
    m = Model()
    for mat, part in panel.parts.items():
        for x in (-559, 0, 559):
            for z in (0, 600, 1200, 1800):
                ue.GeometryScript_MeshEdits.append_mesh(m.part(mat), part, transform(x=x,z=z))
    return m


def ridge():
    # A continuous terrain strip, with different near and far silhouettes.
    m = Model()
    verts, tris = [], []
    for i in range(81):
        x = (i-40)*250
        t = i/80
        h = (17+11*math.sin(2.9*t)+4*math.sin(14*t+1)+2.7*math.sin(26*t))
        spine = 500*math.sin(12*t)+270*math.sin(26*t+.6)
        for j in range(13):
            s = (j-6)/6
            cross = (.5+.5*math.cos(s*math.pi))**.77
            verts.append(ue.Vector(x,spine+s*3680,(h+2*math.sin(9*t+3*s))*100*cross-380))
    for i in range(80):
        for j in range(12):
            a = i*13+j
            tris.extend([ue.IntVector(a,a+1,a+14),ue.IntVector(a,a+14,a+13)])
    buffers=ue.GeometryScriptSimpleMeshBuffers(vertices=verts,triangles=tris)
    part=m.part("DistantRidge")
    ue.GeometryScript_MeshEdits.append_buffers_to_mesh(part,buffers)
    ue.GeometryScript_Normals.set_per_vertex_normals(part)
    return m


def copse():
    m = Model()
    for x,y,r,h in [(-640,80,280,510),(-420,-230,325,550),(-110,100,400,705),
                    (125,-170,260,430),(290,160,345,620),(590,-40,290,490),
                    (380,-290,260,435),(-360,330,260,470)]:
        PRIM.append_cylinder(m.part("TreeBark"),OPT,transform(x,y,0),r*.12,h*.80,7)
        pose=transform(x,y,h*.72)
        pose.scale3d=ue.Vector(1,.88,1.04)
        PRIM.append_sphere_box(m.part("CanopyDeep"),OPT,pose,r,4,4,4)
        PRIM.append_sphere_box(m.part("CanopySage"),OPT,
                               transform(x-r*.25,y-r*.08,h*.72+r*.39),r*.72,4,4,4)
    return m


def terrace_furniture():
    m = Model()
    for mat,r,z,h in [("DarkSteel",30,0,6),("TealTank",8,5,68),
                      ("Limestone",66,72,8),("BrassTank",4,80,179)]:
        PRIM.append_cylinder(m.part(mat),OPT,transform(z=z),r,h,16)
    # Eight cloth panels with a shallow dip between ribs and a scalloped valance.
    for i in range(8):
        a = i*math.tau/8
        b = (i+1)*math.tau/8
        center = (a+b)/2
        outline=[(0,0,280),(119*math.cos(a),119*math.sin(a),247),
                 (121*math.cos(center),121*math.sin(center),241),
                 (119*math.cos(b),119*math.sin(b),247)]
        verts=[ue.Vector(*p) for p in outline]
        verts += [ue.Vector(x,y,z-9) for x,y,z in outline[1:]]
        faces=[(0,2,1),(0,3,2),(1,2,5),(1,5,4),(2,3,6),(2,6,5)]
        # The fabric is visible from both the courtyard and the terrace below.
        triangles=[ue.IntVector(*f) for f in faces]
        back=[ue.IntVector(c+len(verts),b+len(verts),a+len(verts)) for a,b,c in faces]
        bufs=ue.GeometryScriptSimpleMeshBuffers(vertices=verts+verts,triangles=triangles+back)
        cloth=m.part("StuccoCoral" if i%2==0 else "StuccoCream")
        ue.GeometryScript_MeshEdits.append_buffers_to_mesh(cloth,bufs)
    for x in (-91,91):
        m.box("TealTank",x,0,42,38,42,6)
        m.box("TealTank",x+math.copysign(17,x),0,47,5,42,31)
        for dx in (-14,14):
            for dy in (-16,16):
                m.box("DarkSteel",x+dx,dy,0,4,4,43)
    for part in m.parts.values():
        ue.GeometryScript_Normals.set_per_face_normals(part)
    return m


def material(name, rgb):
    lib = ue.EditorAssetLibrary
    path = f"{ROOT}/Materials/MI_Hav_{name}"
    if lib.does_asset_exist(path):
        return
    mi = lib.duplicate_asset(f"{ROOT}/Materials/MI_Hav_StuccoBlue",path)
    linear = [(c/255/12.92 if c/255<=.04045 else ((c/255+.055)/1.055)**2.4) for c in rgb]
    ue.MaterialEditingLibrary.set_material_instance_vector_parameter_value(
        mi, "Base Color", ue.LinearColor(*linear,1.0))
    lib.save_loaded_asset(mi,False)


def build():
    for name,rgb in [("DistantRidge",(120,156,170)),("Foothill",(113,153,143)),
                     ("DistantGround",(124,147,123)),("CanopyDeep",(77,111,99)),
                     ("CanopySage",(103,135,109))]:
        material(name,rgb)
    models = [("StreetElbow", road),("ResidentialTerrace", courtyard),
              ("GardenSteps",lambda:stair(240,560,540,15)),
              ("CafeSteps",lambda:stair(180,380,610,11)),
              ("QuarterHouse",house),("QuarterApartments",lambda:house(True)),
              ("Belvedere",belvedere),("TowerBay",tower_bay),("TowerFacade",tower_facade),
              ("HorizonRidge",ridge),("WoodedCopse",copse),("CafeParasolSet",terrace_furniture)]
    for name,make in models:
        asset=f"{ROOT}/Meshes/SM_{name}"
        if not ue.EditorAssetLibrary.does_asset_exist(asset):
            make().save(asset)


if __name__ == "__main__":
    build()
