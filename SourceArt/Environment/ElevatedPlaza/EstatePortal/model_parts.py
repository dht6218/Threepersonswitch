"""Shared architectural modelling and UE mesh export for the gate and booth."""
from pathlib import Path
import bpy, math, gzip, json
from mathutils import Vector

HERE = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.render.engine = 'CYCLES'
materials = {}
def finish(name, color, rough=.55, metal=0.0):
    rgb = [int(color[i:i+2], 16)/255 for i in (0,2,4)]
    linear = [v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in rgb]
    mat=bpy.data.materials.new(name); mat.diffuse_color=(*linear,1)
    mat.use_nodes=True; bs=mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs['Base Color'].default_value=(*linear,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    materials[name]=(mat,linear,[rough,metal])
for args in [
 ('Limestone','d6cbb1',.77),('Cloud limestone','ded4bd',.75),('Fossil limestone','ccbea1',.75),
 ('Honed granite','817968',.71),('Shadow joint','655b4b',.84),('Roof bronze','34363b',.43,.52),
 ('Oxidized flashing','5a5150',.46,.48),('Pale brass','d4ac68',.39,.55),('Gilt lettering','e9ba61',.32,.58),
 ('Warm soffit','bba381',.64),('Dark silk','941d25',.62),('Vermilion silk','ca2931',.49),
 ('Silk seam','a52b2c',.55),('Vermilion fringe','b13329',.69),('Warm light','fff1ce',.32),
 ('Mineral blue','314e60',.48),('Porcelain','eee8d9',.56),('Iron','343e40',.59,.4)]:
    finish(*args)

def group(name):
    global coll
    coll=bpy.data.collections.new(name);scene.collection.children.link(coll)
    return coll
def assign(o,name,mat):
    o.name=name; o.data.materials.append(materials[mat][0])
    for c in list(o.users_collection):c.objects.unlink(o)
    coll.objects.link(o);return o
def bevel(o,width):
    if width:
        m=o.modifiers.new('Edge radius','BEVEL');m.width=width;m.segments=2
        n=o.modifiers.new('Face normals','WEIGHTED_NORMAL');n.keep_sharp=True
    return o
def box(name,pos,size,mat,edge=.006):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object
    for v in o.data.vertices:
        for i in range(3):v.co[i]*=size[i]
    return bevel(assign(o,name,mat),edge)
def cyl(name,pos,r,depth,mat,axis='Z',n=32,edge=.003):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=depth,location=pos)
    o=assign(bpy.context.object,name,mat)
    if axis=='Y':o.rotation_euler.x=math.pi/2
    for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
    return bevel(o,edge)
def rod(name,a,b,r,mat,n=10):
    a,b=Vector(a),Vector(b);o=cyl(name,(a+b)/2,r,(b-a).length,mat,n=n,edge=0)
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def tube(name,points,r,mat):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=1
    cu.bevel_depth=r;cu.bevel_resolution=1;cu.resolution_u=1
    sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
    for p,co in zip(sp.points,points):p.co=(*co,1)
    ob=bpy.data.objects.new(name,cu);coll.objects.link(ob);cu.materials.append(materials[mat][0]);return ob
kai=bpy.data.fonts.load('C:/Windows/Fonts/STXINGKA.TTF')
sans=bpy.data.fonts.load('C:/Windows/Fonts/simhei.ttf')
def lettering(name,body,pos,height,mat,font,thick=.022,rounding=.003):
    cu=bpy.data.curves.new(name,'FONT');cu.body=body;cu.font=font;cu.align_x='CENTER'
    cu.extrude=thick;cu.bevel_depth=rounding;cu.bevel_resolution=1;cu.resolution_u=4
    obj=bpy.data.objects.new(name,cu);coll.objects.link(obj);cu.materials.append(materials[mat][0])
    bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    bpy.ops.object.convert(target='MESH')
    vs=obj.data.vertices
    low=min(v.co.y for v in vs);high=max(v.co.y for v in vs);scale=height/(high-low)
    cx=(min(v.co.x for v in vs)+max(v.co.x for v in vs))*.5
    for v in vs:v.co=((v.co.x-cx)*scale,(v.co.y-low)*scale,v.co.z*scale)
    obj.rotation_euler.x=math.pi/2;obj.location=pos;obj.select_set(False)
    return obj

def save_model(name,archive,focus_z,distance):
    docs=HERE.parents[3]/'Docs/高台广场/小区大门'
    docs.mkdir(parents=True,exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    # All lettering has been converted; opening the file requires no installed fonts.
    for f in (kai,sans):bpy.data.fonts.remove(f)
    scene.view_settings.view_transform='AgX'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.shading.color_type='MATERIAL'
            focus=Vector((0,0,focus_z));sp.region_3d.view_location=focus
            sp.region_3d.view_distance=distance
            sp.region_3d.view_rotation=(focus-Vector((1.3,-17,2.4))).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(docs/(name+'.blend')),compress=True)
    # Cook compact vertex buffers with split normals. UE looks along +Y; screen right is -X.
    deps=bpy.context.evaluated_depsgraph_get()
    pal=list(materials); vertices=[]; faces=[]; lookup={}
    for ob in scene.objects:
        ev=ob.evaluated_get(deps); mesh=ev.to_mesh()
        if not mesh:continue
        mesh.calc_loop_triangles(); world=ev.matrix_world
        normal_matrix=world.to_3x3().inverted().transposed()
        for tri in mesh.loop_triangles:
            idx=pal.index(mesh.materials[tri.material_index].name); face=[]
            for corner in tri.loops:
                co=world @ mesh.vertices[mesh.loops[corner].vertex_index].co
                norm=(normal_matrix @ mesh.corner_normals[corner].vector).normalized()
                key=(*[round(a,3) for a in (-100*co.x,100*co.y,100*co.z)],
                     *[round(a,5) for a in (-norm.x,norm.y,norm.z)],idx)
                if key not in lookup:
                    lookup[key]=len(vertices);vertices.append(key)
                face.append(lookup[key])
            if len(set(face))==3:faces.append(face)
        ev.to_mesh_clear()
    payload={'palette':[(n,materials[n][1],materials[n][2]) for n in pal],'vertices':vertices,'triangles':faces}
    with gzip.open(HERE/(archive+'.mesh.json.gz'),'wt',encoding='utf-8',compresslevel=7) as f:
        json.dump(payload,f,separators=(',',':'))
    print('ESTATE_PORTAL',len(vertices),len(faces),docs)
