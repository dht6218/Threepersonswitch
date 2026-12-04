"""Author the residential entrance in metres; the street faces -Y."""
from pathlib import Path
import sys,math,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from model_parts import box,cyl,rod,tube,group,lettering,kai,sans,materials,save_model

for side,x in enumerate((-5.08,5.08)):
    group(('West','East')[side]+' | stone pier')
    box('Recessed footing',(x,0,.06),(.97,1.24,.12),'Honed granite',.024)
    box('Stone plinth',(x,0,.235),(.93,1.20,.23),'Fossil limestone',.014)
    box('Pier joint bed',(x,0,2.80),(.80,1.075,5.05),'Shadow joint',.012)
    # Two stretcher panels per course, with recessed horizontal and vertical joints.
    for i in range(7):
        h=.702; z=.355+i*.710+h/2
        for j in (-1,1):
            name=['Limestone','Cloud limestone','Limestone','Fossil limestone'][(i+int(j>0)+side)%4]
            box('Front ashlar',(x+j*.209,-.547,z),(.410,.055,h),name,.005)
            box('Back ashlar',(x+j*.209,.547,z),(.410,.055,h),name,.005)
            box('Return ashlar',(x+j*.405,0,z),(.030,1.093,h),name,.005)
    box('Neck shadow',(x,0,5.335),(.87,1.18,.062),'Roof bronze')
    box('Stone capital',(x,0,5.407),(.99,1.31,.092),'Cloud limestone',.012)
    box('Bearing block',(x,0,5.53),(.81,1.08,.19),'Limestone',.012)
    # Small hazard guards sit on the roadway-facing edge of each pier.
    for k in range(3):
        strip=box('Brass corner inlay',(x-math.copysign(.335,x),-.580,.44+k*.125),(.09,.012,.031),'Pale brass',.002)
        strip.rotation_euler.y=math.copysign(.52,x)
group('Canopy | folded fascia and slatted underside')
box('Chamfered limestone fascia',(0,0,5.711),(12.40,2.58,.23),'Cloud limestone',.055)
box('Dark reveal',(0,0,5.851),(12.37,2.53,.069),'Shadow joint',.016)
box('Folded bronze fascia',(0,0,5.955),(12.49,2.66,.18),'Roof bronze',.044)
box('Upper drip',(0,0,6.068),(12.53,2.69,.066),'Oxidized flashing',.025)
for side in (-1,1):
    box('Fine brass arris',(0,side*1.325,5.91),(12.37,.013,.019),'Pale brass',.004)
box('Soffit joint bed',(0,0,5.57),(12.15,2.41,.055),'Shadow joint',.01)
for i in range(14):
    y=(i-6.5)*.167
    box('Soffit board',(0,y,5.539),(12.09,.16,.031),'Warm soffit',.003)
for x in (-4.52,-2.01,0,2.01,4.52):
    for y in (-.86,.86):
        cyl('Recessed brass downlight',(x,y,5.516),.061,.016,'Roof bronze')
        cyl('Opal lens',(x,y,5.506),.043,.009,'Warm light')
group('Roof sign | 区区小区')
for i,char in enumerate('区区小区'):
    x=(i-1.5)*1.67
    box('Sign fixing plate',(x,-.51,6.117),(.35,.24,.03),'Roof bronze')
    for dx in (-.095,.095):
        box('Bronze letter stud',(x+dx,-.51,6.20),(.033,.05,.15),'Oxidized flashing')
    lettering('Gilt | '+char,char,(x,-.54,6.235),.83,'Gilt lettering',kai,.027,.006)

def lantern(x,index):
    coll=group(f'Lantern {index:02d} | ribbed silk and fringe')
    yc=-.11;zc=4.92;rx=.485;rz=.353
    cyl('Ceiling rose',(x,yc,5.51),.088,.037,'Roof bronze')
    cyl('Hanger',(x,yc,5.405),.016,.18,'Pale brass',n=12)
    cyl('Top finial',(x,yc,5.309),.061,.054,'Gilt lettering')
    n=72;rows=20
    def point(phi,theta):
        rad=rx*math.cos(phi)**.63*(1+.018*math.cos(12*theta))
        return (x+rad*math.cos(theta),yc+rad*math.sin(theta),zc+rz*math.sin(phi))
    verts=[]; faces=[]
    for j in range(rows+1):
        phi=-1.343+2.686*j/rows
        for i in range(n):verts.append(point(phi,2*math.pi*i/n))
    for j in range(rows):
        for i in range(n):
            k=j*n+i;v=j*n+(i+1)%n;faces.append((k,v,v+n,k+n))
    mesh=bpy.data.meshes.new('Silk gores');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new('Pleated vermilion silk',mesh);coll.objects.link(ob)
    for m in ('Vermilion silk','Dark silk'):mesh.materials.append(materials[m][0])
    for f in mesh.polygons:f.use_smooth=True;f.material_index=int(f.index%n%6==3)
    for i in range(12):
        theta=2*math.pi*i/12
        tube('Raised silk piping',[point(-1.34+j*2.68/22,theta) for j in range(23)],.005,'Silk seam')
    for s in (-1,1):
        cyl('Lacquered collar',(x,yc,zc+s*.354),.195,.063,'Dark silk')
        cyl('Gold collar rim',(x,yc,zc+s*.372),.199,.015,'Gilt lettering')
    cyl('Fringe clasp',(x,yc,4.516),.052,.064,'Pale brass')
    for i in range(13):
        a=i*math.tau/13;r=.032
        rod('Silk tassel',(x+r*math.cos(a),yc+r*math.sin(a),4.487),
            (x+.047*math.cos(a),yc+.047*math.sin(a),4.233+.014*math.cos(a*3)),.009,
            'Vermilion fringe' if i%3 else 'Dark silk',8)
for i,x in enumerate((-3.12,-1.04,1.04,3.12)):lantern(x,i+1)

group('Wayfinding | entrance side')
# Pier-mounted enamel signs leave the road and the adjacent security booth accessible.
x=5.08
cyl('Speed sign / red rim',(x,-.607,2.14),.204,.043,'Vermilion silk','Y',64)
cyl('Speed sign / porcelain',(x,-.632,2.14),.167,.016,'Porcelain','Y',64)
lettering('Speed limit','5',(x,-.645,2.028),.221,'Iron',sans,.004,.001)
box('Enamel entrance plaque',(x,-.607,1.75),(.48,.051,.24),'Mineral blue',.016)
lettering('Entry','入口',(x,-.639,1.694),.116,'Porcelain',sans,.003,.001)
save_model('区区小区_入口门楼','estate_portal',3.38,17)
