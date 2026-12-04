"""Architecture and paving of the three east motor-court parcels. Dimensions in metres."""
from pathlib import Path
import math
import runpy
import unreal as u

source = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / "SourceArt/Environment/ElevatedPlaza"
kit = runpy.run_path(str(source / "build_gate_court.py"))
Model, plan = kit["Model"], kit["plan"]


def box(m, mat, x, y, z, dx, dy, h):
    m.box(mat, x*100, y*100, z*100, dx*100, dy*100, h*100)


def section(m, mat, outline, y, depth):
    m.profile(mat, [(100*x, 100*z) for x,z in outline], 100*y, 100*depth)


def slope(m, mat, x1, z1, x2, z2, y, width, thickness):
    section(m, mat, [(x1,z1),(x2,z2),(x2,z2+thickness),(x1,z1+thickness)], y, width)


def window(m, x, y, z, width, height, face):
    # Glazing and divided lights on a wall parallel to local X.
    box(m,"Limestone",x,y,z,width,.10,height)
    box(m,"WindowGlass",x,y+face*.064,z+.09,width-.16,.06,height-.18)
    box(m,"TealTank",x,y+face*.102,z+.09,.065,.05,height-.18)
    box(m,"Limestone",x,y+face*.09,z-.05,width+.16,.27,.09)


def market():
    m=Model()
    # An open-sided market hall. The raised ridge admits light above the two tiled sheds.
    for y in (-9.6,-4.8,0,4.8,9.6):
        for x in (-3.35,3.35):
            box(m,"PlazaSandstone",x,y,0,.60,.60,.44)
            box(m,"StuccoCream",x,y,.44,.36,.36,3.10)
            box(m,"TealTank",x,y,3.25,.58,.60,.24)
        section(m,"TreeBark",[(-3.6,3.40),(3.6,3.40),(3.6,3.59),(-3.6,3.59)],y,.22)
        for sign in (-1,1):
            slope(m,"TreeBark",sign*1.23,3.54,sign*3.46,3.05,y,.16,.16)
    for sign in (-1,1):
        box(m,"TreeBark",sign*3.35,0,3.44,.25,20.5,.22)
        slope(m,"RoofTerracotta",sign*4.45,3.52,sign*1.08,4.39,0,20.9,.18)
        box(m,"Limestone",sign*4.43,0,3.46,.12,20.92,.13)
        box(m,"WindowGlass",sign*1.13,0,4.39,.12,20.0,.64)
        for y in range(-10,11):
            box(m,"StuccoCream",sign*1.21,y,4.39,.08,.075,.64)
        slope(m,"TealTank",sign*1.51,5.00,0,5.47,0,20.8,.13)
    for y in (-10.05,10.05):
        section(m,"StuccoCream",[(-1.14,4.39),(-1.14,5.05),(0,5.48),(1.14,5.05),(1.14,4.39)],y,.12)
    # Each produce counter sits under a striped valance, leaving a through aisle behind.
    for i,y in enumerate((-7.2,-2.4,2.4,7.2)):
        color=("StuccoCoral","CanopySage")[i%2]
        for j in range(7):
            stripe="StuccoCream" if j%2 else color
            yy=y+(j-3)*.60
            slope(m,stripe,-5.03,2.60,-3.10,3.34,yy,.60,.075)
            box(m,stripe,-5.0,yy,2.42,.08,.60,.20)
        box(m,"TreeBark",-2.58,y,0,1.1,3.35,.78)
        box(m,"Limestone",-2.58,y,.78,1.22,3.49,.12)
        for j,tint in enumerate(("StuccoCoral","Foliage","StuccoYellow")):
            yy=y+(j-1)*1.04
            box(m,"PlazaSandstone",-2.58,yy,.9,.83,.94,.17)
            for xx in (-2.78,-2.37):
                for offset in (-.23,.23):
                    kit["cylinder"](m,tint,xx*100,(yy+offset)*100,107,15,14,8)
    return m


def bicycle(m, x, y, color):
    for xx in (x-.56,x+.56):
        for i in range(16):
            a,b=math.tau*i/16,math.tau*(i+1)/16
            quad=[(xx+r*math.cos(t),.37+r*math.sin(t)) for r,t in ((.34,a),(.34,b),(.287,b),(.287,a))]
            section(m,"DarkSteel",quad,y,.068)
    for a,b in [((-.56,.37),(-.13,.84)),((-.13,.84),(.09,.38)),((.09,.38),(-.56,.37)),
                ((-.13,.84),(.38,.89)),((.38,.89),(.09,.38)),((.32,1.04),(.56,.37))]:
        slope(m,color,x+a[0],a[1],x+b[0],b[1],y,.055,.052)
    box(m,"DarkSteel",x-.15,y,.91,.28,.15,.065)
    box(m,"TreeBark",x+.31,y,1.04,.075,.37,.06)


def cycle_station():
    m=Model()
    # A shallow butterfly roof and a locker wall leave the west forecourt open.
    for side in (-1,1):
        slope(m,"TealTank",0,3.17,side*4.43,3.86,0,6.90,.16)
        for x in (.82,1.9,2.98,4.06):
            z=3.17+x*.69/4.43
            box(m,"CanopySage",side*x,0,z+.155,.075,6.89,.04)
    for x in (-3.55,3.55):
        for y in (-2.52,2.52):
            box(m,"PlazaSandstone",x,y,0,.42,.42,.30)
            box(m,"TreeBark",x,y,.30,.23,.23,3.39)
    for y in (-2.57,2.57):
        for side in (-1,1):
            slope(m,"StuccoYellow",0,3.00,side*4.3,3.67,y,.18,.15)
    for xx in (-4.34,4.34):
        for i in range(6):
            box(m,"TreeBark",xx,.65+i*.43,0,.10,.095,3.64)
    for x in (-2.38,.05,2.48):
        for y in (.38,1.2):
            bicycle(m,x,y,"StuccoCoral" if y<1 else "TealTank")
        for xx in (x-.4,x+.4):
            box(m,"BrassTank",xx,1.83,0,.07,.07,.75)
        box(m,"BrassTank",x,1.83,.73,.86,.08,.08)
    # The repair / parcel kiosk gets its own lower roof and an end wall of numbered-size doors.
    box(m,"StuccoBlue",6.36,.55,0,3.76,4.8,2.83)
    box(m,"Limestone",6.36,.55,2.83,4.08,5.08,.20)
    for i in range(6):
        for j in range(3):
            x=4.83+i*.61
            z=.27+j*.68
            box(m,"TealTank",x,-1.89,z,.56,.10,.64)
            box(m,"BrassTank",x+.17,-1.95,z+.33,.065,.035,.075)
    box(m,"TreeBark",6.39,-2.17,2.57,3.93,1.14,.12)
    return m


def community_house():
    m=Model()
    # The taller reading rooms line the east edge. A lower, chamfered hall turns into the south wing.
    box(m,"StuccoCream",0,5.85,0,19.1,7.6,7.18)
    box(m,"PlazaSandstone",0,5.85,0,19.21,7.73,.43)
    for x in (-7.85,-4.75,-1.6,1.6,4.75,7.85):
        window(m,x,9.68,.84,2.03,2.02,1)
        window(m,x,9.68,4.39,1.92,1.86,1)
        if x!=-4.75:
            window(m,x,2.01,4.34,2.09,1.96,-1)
    box(m,"Limestone",-4.75,2.0,3.83,1.62,.15,2.51)
    box(m,"TealTank",-4.75,1.90,3.84,1.42,.07,2.36)
    box(m,"WindowGlass",-4.75,1.845,4.64,1.13,.06,1.35)
    for y in (4.08,7.48):
        for z in (.83,4.39):
            box(m,"Limestone",9.58,y,z,.14,1.73,1.88)
            box(m,"WindowGlass",9.68,y,z+.09,.09,1.52,1.64)
            box(m,"TealTank",9.74,y,z+.09,.04,.07,1.64)
    for x in (-.55,2.70,5.95,8.32):
        window(m,x,2.01,.48,1.74,2.45,-1)
    box(m,"StuccoCoral",0,5.85,3.55,19.27,7.77,.21)
    kit["hip_roof"](m,0,585,730,2015,843,187)
    for x in (-4.8,3.9):
        section(m,"StuccoCream",[(x-1,8.02),(x-1,8.66),(x,9.13),(x+1,8.66),(x+1,8.02)],4.33,1.35)
        window(m,x,3.64,8.07,1.39,.52,-1)
        for side in (-1,1):
            slope(m,"TealTank",x,9.13,x+side*1.20,8.59,4.24,1.80,.13)
    front=[(-9.55,-9.95),(-4.15,-9.95),(-2.62,-8.42),(-2.62,2.11),(-9.55,2.11)]
    plan(m,"StuccoPeach",front,0,3.63)
    plan(m,"Limestone",front,3.63,3.83)
    for y in (-7.3,-4.55,-1.8,.95):
        x=-2.57
        box(m,"Limestone",x,y,.53,.12,1.77,2.13)
        box(m,"WindowGlass",x+.083,y,.65,.075,1.52,1.87)
        box(m,"TreeBark",x+.14,y,.65,.055,.08,1.87)
    # Terrace garden with a timber pergola at its far end.
    def parapet(a,b):
        x,y=a
        xx,yy=b
        length=math.dist(a,b)
        for mat,w,lo,hi in (("StuccoCream",.095,3.83,4.57),("Limestone",.13,4.57,4.67)):
            dn,de=w*(yy-y)/length,w*(x-xx)/length
            corners=[(x-dn,y-de),(xx-dn,yy-de),(xx+dn,yy+de),(x+dn,y+de)]
            plan(m,mat,corners,lo,hi)
    for a,b in [((-9.42,2.01),(-9.42,-9.82)),((-9.42,-9.82),(-8.98,-9.82)),
                ((-7.04,-9.82),(-4.20,-9.82)),((-4.20,-9.82),(-2.75,-8.37)),
                ((-2.75,-8.37),(-2.75,2.01))]:
        parapet(a,b)
    # The exterior stair rises from the public courtyard to a landing through the terrace parapet.
    run,rise,count=7.45,3.83,23
    foot,landing=0.41,-7.04
    for i in range(count):
        x=foot-(i+.5)*run/count
        box(m,"Limestone",x,-11.05,0,run/count+.005,2.0,rise*(i+1)/count)
    box(m,"PlazaSandstone",-8.01,-10.95,0,1.94,2.32,rise)
    for y in (-12.02,-10.09):
        slope(m,"StuccoPeach",foot,0,landing,rise,y,.14,.52)
        slope(m,"TreeBark",foot,.80,landing,rise+.80,y,.095,.09)
        for i in range(9):
            box(m,"TealTank",foot-run*i/8,y,rise*i/8+.46,.07,.075,.39)
    parapet((-7.04,-12.03),(-8.98,-12.03))
    parapet((-8.98,-12.03),(-8.98,-9.82))
    for x in (-8.87,-4.06):
        for y in (-8.64,-4.07):
            box(m,"TreeBark",x,y,3.83,.16,.16,2.42)
        box(m,"TreeBark",x,-6.36,6.20,.19,5.33,.19)
    for i in range(9):
        box(m,"TreeBark",-6.46,-8.91+i*.64,6.39,5.60,.18,.17)
    for y in (-1.8,.42):
        box(m,"TreeBark",-8.5,y,3.83,.91,1.84,.41)
        box(m,"CanopySage",-8.5,y,4.24,.79,1.72,.29)
    # A sheltered, walkable colonnade faces the courtyard. A stepping cornice marks the front door.
    for x in (-1.89,1.78,5.46,9.12):
        box(m,"PlazaSandstone",x,-.52,0,.49,.49,.38)
        box(m,"StuccoPeach",x,-.52,.38,.32,.32,2.77)
    box(m,"Limestone",3.55,.70,3.14,12.35,3.00,.24)
    box(m,"TealTank",3.55,.70,3.38,12.40,3.09,.11)
    box(m,"TreeBark",3.48,1.93,0,2.29,.14,2.75)
    for x in (2.95,4.01):
        box(m,"WindowGlass",x,1.84,.35,.91,.08,2.05)
    return m


def paving():
    m=Model()
    # One grass shoulder extends the existing solid estate land under the paths and buildings.
    boundary=[(35,86),(37,99),(35,116),(28,124),(12,127),(-13,127),
              (-29,121),(-45,124),(-60,120),(-64,105),(-60,87),(-44,81),(-28,80)]
    plan(m,"DistantGround",boundary,-.49,-.045)
    # North market apron returns to the existing north corner of the parking pavement.
    north=[(18.73,83),(18.73,91.55),(16.7,93.55),(16.7,99.6),(18.7,101.6),
           (18.7,112.6),(20,114.0),(31.0,114.0),(31.0,91.6),(26.1,91.6),
           (25.25,92.45),(20.8,92.45),(20.8,83)]
    plan(m,"PlazaSandstone",north,-.05,.14)
    # A narrow public walk curves out from the footpath, past the bicycle station, then to the south court.
    pts=[(18.35,97.5),(19.4,103.8),(14.5,108.6),(7.3,108.6),(.3,112),
         (-14.8,112),(-22.8,109.8),(-28.8,103.3),(-37.6,100.35),(-42.9,100.35)]
    def ribbon(points, half, mat, top):
        normals=[]
        for (x,y),(xx,yy) in zip(points,points[1:]):
            length=math.hypot(xx-x,yy-y)
            normals.append((-(yy-y)/length,(xx-x)/length))
        edges=[[],[]]
        for i,(x,y) in enumerate(points):
            a=normals[max(0,i-1)]
            b=normals[min(i,len(normals)-1)]
            scale=half/(1+a[0]*b[0]+a[1]*b[1])
            for edge,sign in zip(edges,(1,-1)):
                edge.append((x+sign*scale*(a[0]+b[0]),y+sign*scale*(a[1]+b[1])))
        plan(m,mat,edges[0]+edges[1][::-1],-.05,top)
    ribbon(pts,1.24,"Sidewalk",.101)
    ribbon([(-.5,98.02),(-.5,102.1),(-3.2,107.1),(-3.2,112.3)],1.12,"Sidewalk",.109)
    ribbon([(-24.45,97.4),(-27.5,97.4),(-31,95.1),(-37.5,95.1),(-43.8,98.8)],
           1.30,"Sidewalk",.105)
    middle=[(-15.45,111.1),(2.73,111.1),(4.70,113.07),(4.70,119.8),(-14.3,119.8),(-15.45,118.65)]
    plan(m,"PlazaSandstone",middle,-.05,.15)
    south=[(-37,95),(-37,110.6),(-39.2,113.25),(-58.3,113.25),(-58.3,91),
           (-53.5,89.8),(-44.2,89.8),(-41.55,92.45),(-39,92.45)]
    plan(m,"PlazaSandstone",south,-.05,.15)
    plaza=[(-38.15,97.65),(-38.15,103.13),(-48.55,103.13),(-48.55,92.0),
           (-43.54,92.0),(-42.07,93.47),(-42.07,95.05),(-40.03,97.65)]
    plan(m,"Sidewalk",plaza,.149,.168)
    for y in (94.1,97.0,99.9):
        box(m,"PlazaSandstone",-46.42,y,.168,4.20,.074,.01)
    return m


def bench(m,x,y,z,length):
    for off in (-length*.35,length*.35):
        box(m,"PlazaSlate",x+off,y,z,.21,.43,.41)
    for i in (-1,0,1):
        box(m,"TreeBark",x,y+i*.18,z+.41,length,.154,.095)
    for off in (-length*.39,length*.39):
        box(m,"DarkSteel",x+off,y+.27,z+.45,.085,.08,.40)
    box(m,"TreeBark",x,y+.27,z+.71,length,.09,.18)


def furnishings():
    m=Model()
    for x,y in ((22.7,112.95),(-12.2,111.46),(-45.5,92.77),(-40.1,102.5)):
        bench(m,x,y,.17,2.15)
    for x,y,dx,dy in [(-43.70,94.40,1.5,2.7),(-38.40,106.1,1.38,4.0),
                       (20.12,109.90,1.05,3.76),(29.75,93.0,1.20,1.53)]:
        box(m,"Limestone",x,y,.15,dx,dy,.39)
        box(m,"CanopySage",x,y,.54,dx-.16,dy-.16,.24)
    return m


def build():
    for name,make in (("EastMarketHall",market),("EastCycleStation",cycle_station),
                      ("EastCommunityHouse",community_house),("EastParcelPaths",paving),
                      ("EastParcelFurniture",furnishings)):
        path=f'{kit["root"]}/Meshes/SM_{name}'
        if not u.EditorAssetLibrary.does_asset_exist(path):
            make().save(path)


if __name__=="__main__":
    build()
